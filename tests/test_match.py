"""One small made-up match, with every row worked out by hand."""

from math import inf

import numpy as np
import pytest

from switch import compare, passes

HOME, AWAY = {"id": 1, "name": "Home Women's"}, {"id": 2, "name": "WNT Away"}


def event(team, clock, kind, possession, pattern="Regular Play", period=1, **more):
    return {
        "id": f"{team['id']}-{period}-{clock}", "team": team, "timestamp": f"00:{clock}.000", "period": period,
        "possession": possession, "type": {"name": kind}, "play_pattern": {"name": pattern}, "location": [50, 70], **more,
    }


def a_pass(team, clock, possession, start, end, outcome=None, **more):
    detail = {"end_location": end, **more.pop("detail", {})}
    if outcome:
        detail["outcome"] = {"name": outcome}
    return event(team, clock, "Pass", possession, location=start, duration=2, **{"pass": detail}, **more)


@pytest.fixture
def rows(monkeypatch):
    events = [
        a_pass(HOME, "01:00", 1, [60, 40], [50, 40], detail={"type": {"name": "Kick Off"}}),
        a_pass(HOME, "01:10", 1, [50, 70], [80, 10], detail={"switch": True}, under_pressure=True),
        event(HOME, "01:20", "Carry", 1, carry={"end_location": [104, 30]}, duration=0),
        event(HOME, "01:25", "Shot", 1, shot={"type": {"name": "Open Play"}, "outcome": {"name": "Goal"}}, duration=1),
        a_pass(AWAY, "03:00", 2, [40, 10], [70, 60], "Incomplete", pattern="From Counter", detail={"switch": True}),
        a_pass(HOME, "03:30", 3, [90, 70], [110, 30], pattern="From Corner", detail={"switch": True}),
        event(HOME, "03:40", "Own Goal Against", 3),
        event(AWAY, "03:40", "Own Goal For", 3),
        a_pass(HOME, "04:00", 4, [30, 20], [45, 5]),
        a_pass(HOME, "10:00", 9, [30, 20], [45, 5], period=5),
    ]
    monkeypatch.setattr(passes, "read", lambda path: events)
    return passes.of_match({"id": 7, "tournament": "Cup"})


def column(rows, name):
    return [row[name] for row in rows]


def test_set_pieces_and_the_shoot_out_are_left_out(rows):
    assert column(rows, "team") == ["Home", "Away", "Home", "Home"]


def test_what_a_switch_is_and_whether_it_arrived(rows):
    assert column(rows, "switch") == column(rows, "tagged") == [True, True, True, False]
    assert column(rows, "completed") == [True, False, True, True]
    assert column(rows, "sections") == [4, 3, 3, 1]


def test_the_situation_of_each_pass(rows):
    assert column(rows, "score") == [0, -1, 1, 0]
    assert column(rows, "kind") == ["other", "counter", "set piece", "other"]
    assert column(rows, "pressed") == [True, False, False, False]
    assert column(rows, "age") == [10, 0, 0, 0]


def test_what_followed(rows):
    assert column(rows, "box") == [8, inf, 0, inf]  # the third pass ends in the box itself
    assert column(rows, "shot") == [13, inf, inf, inf]


def row(match, switch, box, **more):
    return {
        "match": match, "switch": switch, "sections": 4 if switch else 0, "box": 5 if box else inf, "shot": inf,
        "their_box": inf, "their_shot": inf, "x": 60.0, "y": 70.0, "end_x": 90.0, "end_y": 5.0, "team": "A", "score": 0,
        "kind": "other", "age": 10, "completed": True, "pressed": False, **more,
    }


@pytest.mark.parametrize("other", [{"team": "B"}, {"score": 1}, {"kind": "counter"}, {"age": 3}, {"age": 20}, {"end_x": 96.0}])
def test_check_1_compares_only_like_with_like(other):
    rows = [row(1, True, True), row(1, False, False), row(2, False, True, **other), row(2, False, False)]
    assert compare.check_place(rows)["box"]["other"] == 0


@pytest.mark.parametrize("other", [{"team": "B"}, {"score": 1}, {"kind": "counter"}, {"pressed": True}, {"x": 66.0}, {"y": 60.0}])
def test_check_2_compares_only_like_with_like(other):
    rows = [row(1, True, True), row(1, False, False), row(2, False, True, **other), row(2, False, False)]
    assert compare.check_attempts(rows)["box"]["other"] == 0


def test_check_2_counts_failures_and_both_wings():
    rows = [row(1, True, False, completed=False), row(1, True, True), row(1, False, True, y=10.0), row(2, False, False)]
    found = compare.check_attempts(rows)
    assert (found["completed"]["switch"], found["box"]["switch"], found["box"]["other"]) == (0.5, 0.5, 0.5)


def test_check_1_leaves_out_failed_passes_and_the_middle():
    rows = [row(1, True, True), row(1, True, True, completed=False), row(1, True, True, end_y=40.0), row(1, False, False)]
    assert compare.check_place(rows)["box"]["n"] == 1


def test_each_switch_counts_once_however_many_passes_it_is_compared_with():
    rows = [row(1, True, True), row(1, False, True), row(1, True, True, team="B")]
    rows += [row(1, False, False, team="B") for _ in range(9)]
    assert compare.check_place(rows)["box"]["other"] == 0.5


def test_the_interval_by_hand():
    values = np.array([1.0, 2.0, 6.0])  # for a mean, the jackknife error is the standard error, sqrt(7 / 3)
    low, high = compare.leave_one_out(lambda kept: values[kept].mean(), 3)
    reach = (1.96 + 1.2) * np.sqrt(7 / 3)
    assert (low, high) == pytest.approx((3 - reach, 3 + reach))


def test_the_long_pass_check_leaves_out_short_passes():
    rows = [row(1, True, True), row(1, False, True, x=88.0, y=6.0), row(1, False, False, x=60.0, y=5.0)]
    assert compare.check_place(rows)["box"]["other"] == 0.5
    assert compare.check_place(rows, against=compare.is_long)["box"]["other"] == 0


def test_a_switch_with_nothing_to_compare_is_counted():
    rows = [row(1, True, True), row(1, True, True, team="B"), row(1, False, False)]
    assert compare.check_place(rows)["alone"] == 1


def test_the_same_match_check_leaves_out_other_matches():
    rows = [row(1, True, True), row(1, False, False), row(2, False, True), row(2, True, True), row(2, False, False)]
    assert compare.check_place(rows, group=compare.same_place_and_match)["box"]["other"] == 0.25


def test_a_contrast_is_one_gap_minus_the_other():
    far, near = {"end_x": 90.0}, {"end_x": 30.0}
    rows = [row(m, True, m < 3, **far) for m in (1, 2, 3, 4)] + [row(m, False, False, **far) for m in (1, 2)]
    rows += [row(m, True, m == 1, **near) for m in (1, 2, 3, 4)] + [row(m, False, False, **near) for m in (1, 2)]
    assert compare.check_contrast(rows, lambda r: r["end_x"] >= 60)["gap"] == 0.25
