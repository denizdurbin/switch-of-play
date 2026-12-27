# Rules, written before the checks were run

27 December 2026. A first look had already been seen when this was written: on 126 matches, balls reaching a wing by a switch were followed by an entry into the box within 15 seconds 20.4% of the time, against 13.2% for other balls to a similar area. So this is not a blind test. These rules exist to stop the result being chosen afterwards.

## Words

- **Switch:** an open play pass that travels at least 40 yards sideways, half the width of StatsBomb's 80 yard pitch. This is StatsBomb's own tag.
- **Open play pass:** not a corner, free kick, throw-in, goal kick or kick-off.
- **Wing:** the outer fifth of the width on either side.
- **Arrival:** the moment a completed pass reaches its receiver. The clock starts here.
- **Into the box:** within 15 seconds and in the same possession, the team completes a pass or carry that ends in the opponent's box. This is the main outcome. A shot (penalties left out) is the second.

## Check 1. Same team, same place

Each completed switch that arrives on a wing is compared with the same team's other completed passes that arrive on a wing:

- ending within 5 yards as far up the pitch,
- in the same score state (ahead, level, behind),
- in the same kind of possession (counter-attack, from a corner or free kick, other),
- with the possession in the same age band (under 5 seconds, 5 to 15, over 15).

The result is the average over switches of its own outcome minus the average outcome of its comparison passes. A switch without any comparison pass is left out and counted. Intervals are 95%, from 1,000 resamples of whole matches.

**What kills the claim:** the interval for "into the box" includes zero. If the gap is under 3.6 points, half of the first look, only this number is published and the words "pays off" go.

## Check 2. Counting the failures

Every attempted switch, completed or not, against every other attempted open play pass by the same team that starts within 5 yards of the same spot (left and right mirrored), with the same pressure on the passer, score state and kind of possession. The same outcomes, and also the opponent's: a shot by them, or an entry into the team's box, within 15 seconds after the pass ends.

**What kills the claim:** no advantage per attempt, or the opponent's gain cancels it. Then the text says "when a switch arrives" and gives the failure rate beside it.

## Check 3. Does it hold

Check 1 again with: the sections definition (crossing 3 or more of 5), windows of 10 and 20 seconds, each tournament left out, and the four teams with most switches left out.

**What kills the claim:** the sign flips in any run. All runs are published, not the best one.

## Whatever happens

- "Was followed by", never "leads to" or "creates".
- No ranking of teams. No percentage for a team with fewer than 30 switches.
- What did not matter is published too.

## Added after the first review, 27 December 2026

These were not planned. A reviewer asked for them after the results above were known.

- **Correction.** A pass that itself ended in the box did not count as "into the box", because the count began with the next event. It now does, for switches and comparison passes alike. Check 1 does not change, since a wing is never in the box. In check 2 the difference goes from +3.7 to +4.3 points.
- **Against other long passes.** Comparison passes in check 1 are mostly short, with a median of 15 yards. So check 1 and check 2 are repeated against passes of at least 25 yards. Cut-offs of 20, 30 and 40 yards are shown too.
- **Where the ball arrives.** The three zones, and the other splits in `findings.json`, were also chosen after a first look.

Check 1 stays the main result, because it was fixed in advance. The page shows the long pass check next to it and says it was added later.

## A different interval, 27 December 2026, after seeing the results

Intervals now come from leaving out one match at a time (the jackknife), not from the 1,000 resamples set above. A reviewer found that resampling was off centre where a switch has few comparison passes: against long passes the gap is +4.0 points, but the resamples averaged +3.1.

| In points, "into the box" | Gap | Resampling, the first plan | One match left out, now |
|---|---|---|---|
| Usual passes, the main result | +6.5 | +3.2 to +9.5 | +3.2 to +9.7 |
| Long passes | +4.0 | −0.6 to +6.8 | −0.1 to +8.2 |
| Past halfway, usual passes | +9.7 | +4.6 to +14.5 | +4.7 to +14.7 |
| Past halfway, long passes | +6.2 | −0.9 to +10.0 | −0.1 to +12.5 |

None of these changes sides of zero. Some results for shots do. Against long passes, all attempts went from "−4.1 to 0.0" to "−3.8 to +0.3". Two small splits that the page does not show also moved across it. A third method, the basic bootstrap, was tried as well. It would have put both long pass results clear of zero (about +1.5 to +8.7 and +2.4 to +13.3). It was not chosen, because picking the method that makes a borderline result look certain is what these rules are meant to prevent.

## Same match only, 27 December 2026, after the last review

Most comparison passes come from the team's other matches, against other opponents. So check 1 is repeated with passes from the same match only. Against usual passes the gap holds: +6.0 (+2.6 to +9.4), 634 switches. Against long passes it is gone: −0.8 (−5.6 to +4.0), 338 switches. The second set is smaller and not the same switches, because many had no other long pass in the same match.

The page also says that pressure, age of the attack, time in the air and yards gained made no clear difference. Each is now tested directly, as the gap for one group of switches minus the gap for the rest (`contrasts` in `findings.json`).
