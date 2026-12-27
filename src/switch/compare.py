"""The checks in RULES.md. Every interval comes from resampling whole matches."""

from collections import defaultdict

import numpy as np

from .passes import in_box, length, on_wing

NEAR = 5  # yards
RESAMPLES = 1000


def age_band(seconds: float) -> int:
    return 0 if seconds < 5 else 1 if seconds <= 15 else 2


def is_half_width(row: dict) -> bool:
    return row["switch"]


def crosses_sections(row: dict) -> bool:
    return row["sections"] >= 3


def arrivals(rows: list[dict]) -> list[dict]:
    """Completed passes that reach a wing."""
    return [row for row in rows if row["completed"] and on_wing(row["end_y"]) and not in_box((row["end_x"], row["end_y"]))]


def same_place(row: dict) -> tuple:
    return row["team"], row["score"], row["kind"], age_band(row["age"])


def same_start(row: dict) -> tuple:
    return row["team"], row["score"], row["kind"], row["pressed"]


def mirrored(y: float) -> float:
    return min(y, 80 - y)


def pairs(rows: list[dict], is_switch, group, spot) -> tuple[np.ndarray, np.ndarray, int]:
    """Row numbers of each switch and of every comparison pass near it, and how many switches had none."""
    others = defaultdict(list)
    for number, row in enumerate(rows):
        if not is_switch(row):
            others[group(row)].append(number)
    places = {key: np.array([spot(rows[n]) for n in numbers], float) for key, numbers in others.items()}
    left, right, alone = [], [], 0
    for number, row in enumerate(rows):
        if not is_switch(row):
            continue
        key = group(row)
        close = []
        if key in others:
            gaps = np.linalg.norm(places[key] - np.array(spot(row), float), axis=1)
            close = np.array(others[key])[gaps <= NEAR]
        if len(close) == 0:
            alone += 1
            continue
        left.extend([number] * len(close))
        right.extend(close)
    return np.array(left), np.array(right), alone


def difference(rows, left, right, happened, seed: int = 0) -> dict:
    """Switches against their comparison passes: both rates, the gap, and its 95% interval."""
    outcome = np.array([happened(row) for row in rows], float)
    names = sorted({row["match"] for row in rows})
    match = np.searchsorted(names, [row["match"] for row in rows])
    switches, position = np.unique(left, return_inverse=True)

    def gap(weight):
        theirs = weight[match[right]]
        total = np.bincount(position, theirs, len(switches))
        known = total > 0
        usual = np.bincount(position, theirs * outcome[right], len(switches))[known] / total[known]
        mine = weight[match[switches]][known]
        if mine.sum() == 0:
            return np.nan, np.nan
        return (mine * outcome[switches][known]).sum() / mine.sum(), (mine * usual).sum() / mine.sum()

    generator = np.random.default_rng(seed)
    rate, usual = gap(np.ones(len(names)))
    draws = []
    for _ in range(RESAMPLES):
        weight = np.bincount(generator.integers(0, len(names), len(names)), minlength=len(names)).astype(float)
        a, b = gap(weight)
        draws.append(a - b)
    low, high = np.nanpercentile(draws, [2.5, 97.5])
    return {"n": len(switches), "switch": rate, "other": usual, "gap": rate - usual, "low": low, "high": high}


def within(name: str, seconds: float = 15):
    return lambda row: row[name] <= seconds


def check_place(rows, is_switch=is_half_width, seconds: float = 15, against=lambda row: True, spot=None) -> dict:
    """Check 1. `against` limits the comparison passes, `spot` is what must be within NEAR yards."""
    kept = [row for row in arrivals(rows) if is_switch(row) or against(row)]
    left, right, alone = pairs(kept, is_switch, same_place, spot or (lambda row: (row["end_x"], 0)))
    found = {name: difference(kept, left, right, within(name, seconds)) for name in ("box", "shot")}
    return {**found, "alone": alone}


def is_long(row: dict, yards: float = 25) -> bool:
    return length(row) >= yards


def check_long(rows) -> dict[str, dict]:
    """Added after a review, see RULES.md. Is it the switch, or any long pass?"""
    return {
        f"{yards} yards or longer": check_place(rows, against=lambda row, yards=yards: is_long(row, yards))
        for yards in (20, 25, 30, 40)
    }


def check_split(rows, groups: dict) -> dict:
    """Check 1 for part of the switches at a time. Each group is a test on the switch."""
    kept = arrivals(rows)
    left, right, _ = pairs(kept, is_half_width, same_place, lambda row: (row["end_x"], 0))
    found = {}
    for name, belongs in groups.items():
        inside = np.array([belongs(kept[number]) for number in left])
        found[name] = {
            outcome: difference(kept, left[inside], right[inside], within(outcome)) for outcome in ("box", "shot")
        }
    return found


def check_attempts(rows, against=lambda row: True) -> dict:
    """Check 2."""
    rows = [row for row in rows if is_half_width(row) or against(row)]
    left, right, alone = pairs(rows, is_half_width, same_start, lambda row: (row["x"], mirrored(row["y"])))
    names = ("box", "shot", "their_box", "their_shot")
    found = {name: difference(rows, left, right, within(name)) for name in names}
    found["completed"] = difference(rows, left, right, lambda row: row["completed"])
    found["net_box"] = difference(rows, left, right, lambda row: (row["box"] <= 15) * 1.0 - (row["their_box"] <= 15))
    found["net_shot"] = difference(rows, left, right, lambda row: (row["shot"] <= 15) * 1.0 - (row["their_shot"] <= 15))
    return {**found, "alone": alone}


def check_stability(rows) -> dict[str, dict]:
    """Check 3."""
    count = defaultdict(int)
    for row in rows:
        count[row["team"]] += row["switch"]
    busiest = set(sorted(count, key=count.get)[-4:])
    runs = {
        "A switch crosses 3 of 5 sections": check_place(rows, crosses_sections),
        "Within 10 seconds": check_place(rows, seconds=10),
        "Within 20 seconds": check_place(rows, seconds=20),
        f"Without {', '.join(sorted(busiest))}": check_place([r for r in rows if r["team"] not in busiest]),
    }
    for tournament in sorted({row["tournament"] for row in rows}):
        runs[f"Without {tournament}"] = check_place([r for r in rows if r["tournament"] != tournament])
    return runs
