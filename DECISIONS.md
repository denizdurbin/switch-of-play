# Decisions

Newest last. "Council" means independent AI reviewers with different roles, always an odd number, who did not see each other's votes. Deniz chose the subject, the women's game and the idea of counting sections of the pitch. The rest was decided this way and is open to change by Deniz.

| # | Decision | Vote | Rejected, and why |
|---|---|---|---|
| 1 | Subject: when does switching the play pay off, in women's football only | Deniz | A men and women comparison. An opponent report (too broad for a cup entry). Playing out of pressure |
| 2 | StatsBomb open data | forced | SkillCorner's open data has no women's matches |
| 3 | A switch is 40 yards or more sideways, half the width | 3 of 3 | Crossing 3 of 5 sections, Deniz's first idea: about as many passes and the same result, but harder to say in a sentence. It is kept as a check. Wing to opposite wing: 183 passes, too few. A toggle: leaves the choice to the reader |
| 4 | Main outcome: ball in the box within 15 seconds. Shots second | 2 of 3 | Leading with shots, closer to "pays off" but rarer and less steady |
| 5 | The rules for the checks are committed before running them | statistician | Checking first and explaining later |
| 6 | Compare within the same team, place, score, kind and age of attack | statistician | All passes to a similar area. Strong teams switch more and also attack more |
| 7 | Static page, plain JavaScript, numbers made by Python | 3 of 3 | Streamlit (a server that sleeps), React (nothing here needs it) |
| 8 | First the finding in one sentence, then the 2023 final | 3 of 3 | The goal first: a picked example must illustrate a finding, not stand in for it |
| 9 | Failed switches are drawn, quietly | 3 of 3 | Hiding them flatters every team |
| 10 | Two states on the map: in the box or not | 2 of 3 | A third state for shots: a team has 3 or 4 on average |
| 11 | The browser loads positions from StatsBomb | 3 of 3 | A copy in the repo, or one drawing per team: the agreement forbids passing the data on |
| 12 | One drawing, the 2023 final, is published as a picture | own call | Loading it live too: the first thing on the page would wait for 1 MB |
| 13 | "When" is answered by three zones, and the page says other splits were tried | 3 of 3 | A table of every split invites picking the best one |
| 14 | The headline is the question | 3 of 3 | "Switch the play once you are past halfway": an order the data cannot give |
| 15 | Black, grey and one blue. System sans, white page | own call, from the research in CLAUDE.md | Cream and serif: now a tell of generated pages too |
| 16 | Every number on the page is filled in by the build | own call | Typing them: they drift from the data |

## Round 1, after three critics (statistics, design, robustness)

| # | Decision | Vote | Rejected, and why |
|---|---|---|---|
| 17 | The first paragraph gives the finding and its limit together: clear against usual passes past halfway, not clear against other long passes | 3 of 3 | Leading with the doubt: buries the fixed result. Leading with the good news only: hides what would change a reader's mind |
| 18 | The comparison table comes before the zones | 2 of 3 | Zones first, since the headline asks "when": the reader first asks "better than what?" |
| 19 | The comparison fixed in advance stays the main one. The long pass check stands next to it, marked as added later, with all four cut-offs in the folded table | 3 of 3 | Making the stricter check the main result: still a change of goal after seeing the data |
| 20 | The map shows where switches ended, as dots, circles and crosses. The arrow appears for the chosen one | design critic, own call | An arrow for every switch: Spain's 197 crossed in the middle and hid the point, which is about arrival |
| 21 | A pass that ends in the box counts as in the box | statistics critic | The old count began with the next event, so 37 switches into the box were labelled "not in the box" |
| 22 | A failed switch says "where it ended", never "arrival", and has no blue | robustness critic | Drawing it like the others |
| 23 | Two matches load at a time, with 60 seconds each | robustness critic | Four at a time with 20 seconds: on a slow phone nothing loaded |
| 24 | The page says the usual pass is short, and gives the completion rate of other long passes | council condition | Leaving it to RULES.md |
| 25 | "The camera rarely shows the far side" is cut | statistics critic | It was true in the first look, but no code in the repository shows it |

## Round 2, after an editor, a coach on a phone, and a cup judge

| # | Decision | Vote | Rejected, and why |
|---|---|---|---|
| 26 | Intervals leave out one match at a time (jackknife) | 3 of 3 | The planned resampling: off centre with few comparison passes. The basic bootstrap: centred, but it made both borderline results look certain, and we had seen them. All three are in RULES.md |
| 27 | "Borderline: the interval just includes zero" | 3 of 3 | "Could be zero" undersells +4.0. "Probably smaller" was not tested |
| 28 | The first paragraph gives the comparison fixed in advance. Past halfway comes second and says it was chosen after a first look. **This replaces 17** | 3 of 3 | Leading with 27% against 18%: a number chosen after seeing the data. The coach took it as "switch more past halfway" |
| 29 | A switch is defined in the first sentence | editor, coach | Defining it at the bottom |
| 30 | A failed switch has one drawing, the pass | coach | A second one: in 48 of 51 cases checked, StatsBomb's next frame was turned around, with the teams swapped |
| 31 | A tap opens the nearest dot, and a whole row can be tapped | coach | Small targets: a tap 8 pixels off opened the wrong switch in 22% of cases |
| 32 | A shared link opens at the moment | coach | Opening at the top, or taking the focus away from someone who has started reading |
| 33 | Match headings say the tournament and stage | coach | Only the score: the final was hard to find |
| 34 | One semi-final has no positions, and the page says the file is damaged | coach | A "Try again" button that can never work |
| 35 | No "copy link" button | own call | The coach asked for one. The address bar already has the link, and the button would need its own message |
| 36 | About a fifth of the words went | editor | Keeping every caveat twice |
| 37 | Tests are checked by breaking the code on purpose. 25 faults, all noticed | cup judge | Counting tests: 15 passed while 14 faults went unseen |

## Round 3, after a fact checker, a designer, and an interviewer. None found anything that had to be fixed

| # | Decision | Vote | Rejected, and why |
|---|---|---|---|
| 38 | Against other long passes: "no clear gap". **This replaces 27** | 3 of 3 | "Borderline": it leaned on the kinder of two results, once the same match check was known. "Disappears": too strong for 338 switches |
| 39 | The same match check is one sentence with its numbers under the table, and two rows in the folded table | 2 of 3 | Two more rows in the main table: six rows cannot be read at a glance. The club analyst voted for them, so that nothing looks hidden |
| 40 | "Did not clearly differ by pressure, age, time in the air or yards" is now tested directly | fact checker | Comparing two intervals by eye |
| 41 | Helvetica or Arial, without "Helvetica Neue" first | designer | On some Linux machines that name brings up Inter, a tell of generated pages |
| 42 | Match headings lose their "into the box" count | designer | It is in the table below, and wrapped badly |
| 43 | The loop stops here | rule set at the start: stop when critics find nothing worth fixing | More rounds: the last changes were wording and small sizes |
