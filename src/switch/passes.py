"""Open play passes, and what happened in the seconds after each one."""

from math import hypot, inf

from .source import read, team_name

WIDTH = 80  # of StatsBomb's pitch, in yards. It is 120 long and teams always attack towards x = 120.
HALF_WIDTH = WIDTH / 2
SET_PIECES = {"Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"}
WINDOWS = (10, 15, 20)
SHOOT_OUT = 5


def length(row: dict) -> float:
    return hypot(row["end_x"] - row["x"], row["end_y"] - row["y"])


def in_box(spot) -> bool:
    return spot[0] >= 102 and 18 <= spot[1] <= 62


def section(y: float) -> int:
    """Which fifth of the width, 0 to 4."""
    return min(4, int(y // (WIDTH / 5)))


def on_wing(y: float) -> bool:
    return section(y) in (0, 4)


def clock(event: dict) -> float:
    hours, minutes, seconds = event["timestamp"].split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def kind_of_possession(event: dict) -> str:
    pattern = event["play_pattern"]["name"]
    if pattern == "From Counter":
        return "counter"
    return "set piece" if pattern in ("From Corner", "From Free Kick") else "other"


def enters_box(event: dict) -> bool:
    kind = event["type"]["name"]
    if kind == "Pass":
        return "outcome" not in event["pass"] and in_box(event["pass"]["end_location"])
    return kind == "Carry" and in_box(event["carry"]["end_location"])


def is_shot(event: dict) -> bool:
    return event["type"]["name"] == "Shot" and event["shot"]["type"]["name"] != "Penalty"


def first_after(events: list[dict], index: int, start: float) -> dict:
    """Seconds from start to the team's first shot and box entry in this possession, and the opponent's."""
    origin = events[index]
    team, possession = origin["team"]["id"], origin["possession"]
    seconds = {"shot": inf, "box": inf, "their_shot": inf, "their_box": inf}
    for event in events[index + 1 :]:
        wait = clock(event) + (event.get("duration") or 0) * (event["type"]["name"] != "Shot") - start
        if event["period"] != origin["period"] or clock(event) - start > max(WINDOWS):
            break
        ours = event["team"]["id"] == team
        if ours and event["possession"] != possession:
            continue
        for name, happened in (("shot", is_shot(event)), ("box", enters_box(event))):
            key = name if ours else f"their_{name}"
            if happened:
                seconds[key] = min(seconds[key], max(0.0, wait))
    return seconds


def of_match(match: dict) -> list[dict]:
    events = read(f"events/{match['id']}.json")
    began, goals, rows = {}, {}, []
    for index, event in enumerate(events):
        if event["period"] >= SHOOT_OUT:
            break
        now, team = clock(event), team_name(event["team"]["name"])
        began.setdefault((event["period"], event["possession"]), now)
        kind = event["type"]["name"]
        if kind == "Own Goal For" or (kind == "Shot" and event["shot"]["outcome"]["name"] == "Goal"):
            goals[team] = goals.get(team, 0) + 1
        if kind != "Pass" or event["pass"].get("type", {}).get("name") in SET_PIECES:
            continue
        played = event["pass"]
        (x, y), (end_x, end_y) = event["location"][:2], played["end_location"][:2]
        lead = 2 * goals.get(team, 0) - sum(goals.values())
        arrives = now + (event.get("duration") or 0)
        after = first_after(events, index, arrives)
        completed = "outcome" not in played
        if completed and in_box((end_x, end_y)):
            after["box"] = 0.0  # the pass itself put the ball there
        rows.append(
            {
                "match": match["id"],
                "tournament": match["tournament"],
                "id": event["id"],
                "team": team,
                "x": x,
                "y": y,
                "end_x": end_x,
                "end_y": end_y,
                "flight": event.get("duration") or 0,
                "completed": completed,
                "switch": abs(end_y - y) >= HALF_WIDTH,
                "tagged": played.get("switch", False),
                "sections": abs(section(end_y) - section(y)),
                "pressed": event.get("under_pressure", False),
                "score": (lead > 0) - (lead < 0),
                "kind": kind_of_possession(event),
                "age": now - began[event["period"], event["possession"]],
                **after,
            }
        )
    return rows
