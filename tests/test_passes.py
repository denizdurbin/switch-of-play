from math import inf

from switch import passes


def event(team, seconds, kind, possession=1, spot=(50, 40), period=1, **more):
    return {
        "team": {"id": team, "name": f"Team {team}"}, "possession": possession, "period": period, "location": list(spot),
        "timestamp": f"00:00:{seconds:06.3f}", "type": {"name": kind}, **more,
    }


def test_sections_and_wings():
    assert [passes.section(y) for y in (0, 15.9, 16, 40, 64, 80)] == [0, 0, 1, 2, 4, 4]
    assert passes.on_wing(3) and passes.on_wing(80) and not passes.on_wing(40)


def test_a_box_entry_and_a_shot_are_timed_from_the_arrival():
    events = [
        event(1, 0, "Pass"),
        event(1, 4, "Carry", carry={"end_location": [105, 40]}, duration=2),
        event(1, 9, "Shot", shot={"type": {"name": "Open Play"}}, duration=1),
    ]
    after = passes.first_after(events, 0, start=1)
    assert after["box"] == 5 and after["shot"] == 8
    assert after["their_box"] == after["their_shot"] == inf


def test_only_the_same_possession_counts_for_the_team():
    events = [event(1, 0, "Pass"), event(1, 5, "Carry", possession=3, carry={"end_location": [110, 40]})]
    assert passes.first_after(events, 0, start=1)["box"] == inf


def test_the_opponents_entry_counts_in_any_possession():
    events = [event(1, 0, "Pass"), event(2, 5, "Carry", possession=2, carry={"end_location": [110, 40]})]
    assert passes.first_after(events, 0, start=1)["their_box"] == 4


def test_a_failed_pass_and_a_penalty_do_not_count():
    events = [
        event(1, 0, "Pass"),
        event(1, 3, "Pass", **{"pass": {"end_location": [110, 40], "outcome": {"name": "Incomplete"}}}),
        event(1, 6, "Shot", shot={"type": {"name": "Penalty"}}),
    ]
    after = passes.first_after(events, 0, start=1)
    assert after["box"] == after["shot"] == inf


def test_nothing_is_counted_across_half_time():
    events = [event(1, 0, "Pass"), event(1, 2, "Carry", period=2, carry={"end_location": [110, 40]})]
    assert passes.first_after(events, 0, start=1)["box"] == inf


def test_a_pass_that_ends_in_the_box_counts_at_once():
    assert passes.in_box((102, 18)) and not passes.in_box((101.9, 40)) and not passes.in_box((110, 63))
