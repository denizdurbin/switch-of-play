# When does switching the play pay off?

#### Introduction
A switch of play moves the ball from one side of the pitch to the other. Coaches ask for it, but it is a long pass that often fails. This looks at 1,750 switches in 126 matches from the 2023 Women's World Cup and the 2022 and 2025 Women's Euros. A switch is an open play pass that crosses at least half the width of the pitch.

The measure is how often the ball was in the opponent's box within 15 seconds. When a switch reached the wing it was 19%, against 12% for the same team's usual passes to the same area. Past the halfway line, an area chosen after a first look, it was 27% against 18%.

The usual pass to the wing is short. Against a team's other long passes there is no clear gap: 19% to 15% over all matches, and none within the same match. Counting failed passes, there is no clear difference in shots either. None of this shows that the switch is the cause.

#### Use cases
- **Preparing for an opponent:** see every switch by a team on one pitch, from where to where, and what followed.
- **Planning your own attack:** see where on the pitch switches were followed by something, and where they were not.
- **Showing players:** open a switch and see the players on camera when it was played and when it arrived. Each has its own link.

#### Potential audience
Analysts and coaches of women's teams, and anyone who wants to check a common piece of coaching advice.

## Run it

Needs Python 3.12 and [uv](https://docs.astral.sh/uv/).

```
uv run python -m switch.build     # downloads about 400 MB once, then writes site/
python -m http.server -d site     # open http://localhost:8000
```

## Read more

- [RULES.md](RULES.md): the definitions and checks, written before running them
- [DECISIONS.md](DECISIONS.md): each design decision and what was rejected

## How it was made

The question is Deniz Durbin's. The code and text were written by AI agents (Claude), and decisions with real alternatives were voted on by AI reviewers. DECISIONS.md says which. The commit history shows the order.

## Data

[StatsBomb open data](https://github.com/statsbomb/open-data), under their Public Data User Agreement. No events or positions are stored here, except in the two drawings of the 2023 final. The repository holds match details, event ids and our results. The page loads the rest from StatsBomb.
