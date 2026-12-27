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
ZONES = {"its own half": (0, 60), "the first 20 yards past halfway": (60, 80), "the final third": (80, 121)}


def by_zone(rows: list[dict]) -> dict:
    kept = compare.arrivals(rows)
    left, right, _ = compare.pairs(kept, compare.is_half_width, compare.same_place, lambda row: (row["end_x"], 0))
    ends = np.array([row["end_x"] for row in kept])[left]
    return {
        name: {
            outcome: compare.difference(kept, left[inside], right[inside], compare.within(outcome))
            for outcome in ("box", "shot")
        }
        for name, (low, high) in ZONES.items()
        for inside in [(ends >= low) & (ends < high)]
    }


def switches(rows: list[dict]) -> dict:
    """Per team, per match: event id, clock, whether it arrived, and what followed within 15 seconds."""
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
    return round(float(value), 4) if isinstance(value, (float, np.floating)) else value


def write(name: str, value) -> None:
    SITE.mkdir(parents=True, exist_ok=True)
    text = json.dumps(rounded(value) if isinstance(value, dict) else value, ensure_ascii=False, separators=(",", ":"))
    (SITE / name).write_text(text + "\n", encoding="utf-8")


def points(value: float) -> str:
    """0.0648 as "+6.5", with a real minus sign."""
    return f"{100 * value:+.1f}".replace("-", "\u2212")


def shown(value, how: str) -> str:
    if how == "%":
        return f"{100 * value:.0f}%"
    if how == ".1%":
        return f"{100 * value:.1f}%"
    return points(value) if how == "+" else f"{value:,}" if isinstance(value, int) else str(value)


def page(findings: dict) -> str:
    """page/index.html with every {name:how} replaced from the findings, so that no number is typed by hand."""
    rows = [
        f'<tr><th scope="row">{name}</th><td class="number">{shown(zone["box"]["switch"], "%")}</td>'
        f'<td class="number">{shown(zone["box"]["other"], "%")}</td><td class="number">{points(zone["box"]["gap"])} '
        f'({points(zone["box"]["low"])} to {points(zone["box"]["high"])})</td><td class="number">{zone["box"]["n"]}</td></tr>'
        for name, zone in findings["zones"].items()
    ]
    known = {**findings, "zone_rows": "\n".join(rows), "runs": len(findings["stability"])}

    def look_up(match: re.Match) -> str:
        value = known
        for step in match[1].split("."):
            value = value[step]
        return shown(value, match[2] or "")

    return re.sub(r"\{([a-z_.]+)(?::([^}]+))?\}", look_up, (ROOT / "page" / "index.html").read_text(encoding="utf-8"))


def main() -> None:
    rows = [row for match in source.each_match(passes.of_match) for row in match]
    tried = [row for row in rows if row["switch"]]
    findings = rounded(
        {
            "commit": source.COMMIT,
            "matches": len(source.matches()),
            "passes": len(rows),
            "switches": len(tried),
            "completed": sum(row["completed"] for row in tried),
            "place": compare.check_place(rows),
            "attempts": compare.check_attempts(rows),
            "stability": compare.check_stability(rows),
            "zones": by_zone(rows),
        }
    )
    write("findings.json", findings)
    (ROOT / "site" / "index.html").write_text(page(findings), encoding="utf-8")
    write("matches.json", {match.pop("id"): match for match in source.matches()})
    write("switches.json", switches(rows))
    print(f"{len(rows)} passes, {len(tried)} switches")


if __name__ == "__main__":
    main()
