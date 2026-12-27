import json
import re
from pathlib import Path

from switch import build

ROOT = Path(__file__).parents[1]
FINDINGS = json.loads((ROOT / "site" / "data" / "findings.json").read_text())


def test_the_page_was_made_from_these_findings():
    assert build.page(FINDINGS) == (ROOT / "site" / "index.html").read_text()


def test_points_have_a_sign_and_zero_has_none():
    assert [build.points(value) for value in (0.0648, -0.0102, -0.0001)] == ["+6.5", "−1.0", "0.0"]


def test_the_abstract_fits_the_format_and_its_numbers_are_the_findings():
    text = (ROOT / "README.md").read_text().split("#### Introduction")[1].split("## Run it")[0]
    assert len(text.split()) <= 300
    place, past = FINDINGS["place"]["box"], FINDINGS["past"]["box"]
    long = FINDINGS["long"]["25 yards or longer"]["box"]
    wanted = [found[side] for found in (place, past, long) for side in ("switch", "other")]
    assert re.findall(r"(\d+)%", text) == [f"{100 * value:.0f}" for value in wanted]


def test_forbidden_words():
    for name in ("page/index.html", "README.md"):
        text = (ROOT / name).read_text().lower()
        assert not re.search(r"leads? to|creates?|boosts?|times more likely|—", text), name


def test_no_positions_are_published():
    for file in (ROOT / "site" / "data").glob("*.json"):
        assert "location" not in file.read_text(), file


def test_what_the_text_calls_clear_and_not_clear():
    def clear(found):
        return found["low"] > 0 or found["high"] < 0

    halves, *others = FINDINGS["contrasts"].values()
    yes = [FINDINGS["place"]["box"], FINDINGS["past"]["box"], FINDINGS["match"]["box"], FINDINGS["attempts"]["net_box"], halves]
    no = [
        FINDINGS["long"]["25 yards or longer"]["box"], FINDINGS["past_long"]["box"], FINDINGS["match_long"]["box"],
        FINDINGS["zones"]["Own half"]["box"], FINDINGS["attempts"]["shot"], FINDINGS["attempts_long"]["shot"], *others,
    ]
    assert all(map(clear, yes)) and not any(map(clear, no))
    assert all(run["box"]["low"] > 0 for run in FINDINGS["stability"].values())
