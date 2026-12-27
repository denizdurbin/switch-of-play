"""Run the checks and write the page: python -m switch.build

The page gets our results and StatsBomb's event ids, never their data. Its reader's browser loads the
positions from StatsBomb.
"""

import json
import re
from pathlib import Path

import numpy as np

from . import compare, passes, source

ROOT = Path(__file__).parents[2]
SITE = ROOT / "site" / "data"
FINAL = 3906390  # the 2023 World Cup final, the example at the top of the page
ZONES = {
    "Own half": lambda row: row["end_x"] < 60,
    "First 20 yards past halfway": lambda row: 60 <= row["end_x"] < 80,
    "Final third": lambda row: row["end_x"] >= 80,
}
PAST_HALFWAY = {"Past halfway": lambda row: row["end_x"] >= 60}
CONTRASTS = {
    **PAST_HALFWAY,
    "Passer under pressure": lambda row: row["pressed"],
    "Attack over 15 seconds old": lambda row: row["age"] > 15,
    "2.4 seconds or more in the air": lambda row: row["flight"] >= 2.4,
    "10 or more yards forward": lambda row: row["end_x"] - row["x"] >= 10,
}


def switches(rows: list[dict]) -> dict:
    """Per team, per match: event id, what followed within 15 seconds, and whether there was a shot."""
    teams = {}
    for row in rows:
        teams.setdefault(row["team"], {})
        found = teams[row["team"]].setdefault(row["match"], [])
        if row["switch"]:
            followed = "failed" if not row["completed"] else "box" if row["box"] <= 15 else "none"
            found.append([row["id"], followed, int(row["shot"] <= 15)])
    return dict(sorted(teams.items()))


def rounded(value):
    if isinstance(value, dict):
        return {key: rounded(item) for key, item in value.items()}
    return round(float(value), 6) if isinstance(value, (float, np.floating)) else value


def write(name: str, value, indent: int | None = None) -> None:
    SITE.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, ensure_ascii=False, indent=indent, separators=(",", ": " if indent else ":"))
    (SITE / name).write_text(text + "\n", encoding="utf-8")


def points(value: float) -> str:
    """0.0648 as "+6.5", with a real minus sign."""
    text = f"{100 * value:+.1f}".replace("-", "\u2212")
    return "0.0" if text[1:] == "0.0" else text


def shown(value, how: str) -> str:
    if how == "%":
        return f"{100 * value:.0f}%"
    return points(value) if how == "+" else f"{value:,}" if isinstance(value, int) else str(value)


def line(name: str, found: dict) -> str:
    """A table row: both rates, the gap with its interval, and how many switches."""
    interval = f'<span>{points(found["low"])} to {points(found["high"])}</span>'
    cells = [shown(found["switch"], "%"), shown(found["other"], "%"), points(found["gap"]) + interval, f'{found["n"]:,}']
    return f'<tr><th scope="row">{name}</th>{"".join(f"<td>{cell}</td>" for cell in cells)}</tr>'


def page(findings: dict) -> str:
    """page/index.html with every {name:how} replaced from the findings, so that no result is typed by hand."""
    comparisons = {
        "Reached the wing: usual passes": findings["place"]["box"],
        "Reached the wing: long passes&nbsp;*": findings["long"]["25 yards or longer"]["box"],
        "All attempts: usual passes": findings["attempts"]["box"],
        "All attempts: long passes&nbsp;*": findings["attempts_long"]["box"],
    }
    lengths = {f"Against passes of {name}": run for name, run in findings["long"].items() if "25" not in name}
    matches = {
        "Only passes in the same match": findings["match"],
        "Only passes of 25 yards or longer in the same match": findings["match_long"],
    }
    variations = {**findings["stability"], **lengths, **matches}
    known = {
        **findings,
        "comparison_rows": "\n".join(line(*item) for item in comparisons.items()),
        "zone_rows": "\n".join(line(name, zone["box"]) for name, zone in findings["zones"].items()),
        "variation_rows": "\n".join(line(name, run["box"]) for name, run in variations.items()),
        "halves": findings["contrasts"]["Past halfway"],
    }

    def look_up(match: re.Match) -> str:
        value = known
        for step in match[1].split("."):
            value = value[step]
        return shown(value, match[2] or "")

    return re.sub(r"\{([a-z_0-9.]+)(?::([^}]+))?\}", look_up, (ROOT / "page" / "index.html").read_text(encoding="utf-8"))


def main() -> None:
    matches = source.matches()
    rows = [row for match in source.each_match(passes.of_match) for row in match]
    tried = [row for row in rows if row["switch"]]
    assert all(row["switch"] == row["tagged"] for row in rows), "the page says our definition is StatsBomb's tag"
    findings = {
        "matches": len(matches),
        "passes": len(rows),
        "switches": len(tried),
        "completed": sum(row["completed"] for row in tried),
        "place": compare.check_place(rows),
        "attempts": compare.check_attempts(rows),
        "stability": compare.check_stability(rows),
        "long": compare.check_long(rows),
        "attempts_long": compare.check_attempts(rows, compare.is_long),
        "zones": compare.check_split(rows, ZONES),
        "past": compare.check_split(rows, PAST_HALFWAY)["Past halfway"],
        "past_long": compare.check_split(rows, PAST_HALFWAY, compare.is_long)["Past halfway"],
        "contrasts": {name: compare.check_contrast(rows, belongs) for name, belongs in CONTRASTS.items()},
        "match": compare.check_place(rows, group=compare.same_place_and_match),
        "match_long": compare.check_place(rows, against=compare.is_long, group=compare.same_place_and_match),
    }
    write("findings.json", rounded(findings), indent=1)
    write("matches.json", {match.pop("id"): match for match in matches})
    write("switches.json", {"commit": source.COMMIT, "teams": switches(rows)})
    (ROOT / "site" / "index.html").write_text(page(findings), encoding="utf-8")
    source.read(f"three-sixty/{FINAL}.json")  # for tools/figure.mjs
    print(f"{len(rows)} passes, {len(tried)} switches")


if __name__ == "__main__":
    main()
