# When does switching the play pay off?

#### Introduction
A switch of play moves the ball to the far side before the defence can follow. Coaches ask for it, but it is a long pass that often fails. This looks at 1,750 switches in 126 matches from the 2023 Women's World Cup and the 2022 and 2025 Women's Euros. A switch is an open play pass that travels at least half the width of the pitch.

When a completed switch reached the wing, the ball was in the box within 15 seconds 19% of the time, against 12% for the same team's other passes to the same area. The gap is clear past the halfway line and could be zero in a team's own half. Nearly a third of switches fail, but the difference holds when those are counted. For shots it then disappears. The comparison cannot show that the switch is the cause.

#### Use cases
- **Preparing for an opponent:** see every switch by a team on one pitch, from where to where, and what followed.
- **Planning your own attack:** see where on the pitch switches were followed by something, and where they were not.
- **Showing players:** open any switch and see who was where when it was played and when it arrived. Every moment has its own link.

#### Potential audience
Analysts and coaches of women's teams, and anyone who wants to check a common piece of coaching advice.

## Run it

```
uv run python -m switch.build     # downloads about 400 MB once, then writes site/
python -m http.server -d site     # open http://localhost:8000
```

## Read more

- [RULES.md](RULES.md): the definitions and checks, written before running them
- [DECISIONS.md](DECISIONS.md): each design decision and what was rejected

## How it was made

The question is Deniz Durbin's. The code and text were written by AI agents (Claude), and decisions with real alternatives were voted on by AI reviewers. DECISIONS.md says which.

## Data

[StatsBomb open data](https://github.com/statsbomb/open-data), under their Public Data User Agreement. None of it is stored here except in one published drawing. The page loads the positions from StatsBomb.
