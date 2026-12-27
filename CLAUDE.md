# Switch

One page that answers one question: when does switching the play pay off in women's football? Data is StatsBomb's open data for the 2023 World Cup and the 2022 and 2025 Euros. It follows the format of the PySport x SkillCorner Analytics Cup analyst track: a small web app, a 300 word abstract, a 60 second video, code in `src`.

## Commands

```
uv run python -m switch.build     # downloads (about 400 MB once), runs the checks, writes site/
node tools/figure.mjs             # redraws the opening figure
uv run pytest -q                  # Python tests
node --test tests/*.mjs           # drawing tests
python -m http.server -d site     # then open http://localhost:8000
```

## Map

- `RULES.md`: definitions and checks, committed before the checks were run. Never edit the rules to fit a result. Add a dated note instead.
- `DECISIONS.md`: every design decision, with the vote and what was rejected. Add to it in the same commit as the change.
- `src/switch/`: `source` reads the data, `passes` turns events into rows, `compare` runs the checks, `build` writes the site.
- `page/index.html`: the text. `{place.box.switch:%}` is filled in by `build`. **Never type a result by hand.**
- `site/index.html`, `site/data/`: written by `build`. Do not edit.
- `site/pitch.js` draws, `site/app.js` loads and links, `site/style.css` styles.

## Rules that must hold

- **No StatsBomb data in the repository.** Their agreement forbids passing it on. The repo holds event ids and our results. The browser loads positions from their GitHub, pinned to one commit. The only exceptions are the two drawings of the 2023 final at the top.
- StatsBomb's logo and name stay on the page.
- Say "was followed by". Never "leads to", "creates", "boosts" or "X times more likely". The comparison cannot show cause.
- Every rate comes with its comparison, its interval and its n. No team ranking. No percentage for a team with fewer than 30 switches.
- Results that did not work stay on the page.
- A map that is missing matches must say so and name them.

## Design

Minimal: if something can go, it goes. White page, near-black text, Helvetica or Arial, one column of text about 65 characters wide, aligned left. Figures sit directly after the sentence that needs them.

- One accent, `#0057b8`, with one meaning: a switch, and on the map one that was followed by the ball in the box. Everything else is grey or black. Links are underlined ink.
- Colour is never the only signal. Lines also differ in weight and dash, teams in shape and fill.
- The CSS contains no `gradient`, `box-shadow`, `border-radius`, `backdrop-filter`, `animation` or `transition`. No web fonts, no libraries, no framework.
- Real HTML: `table` for numbers, `details` to fold, `select` to choose, links that can be copied. Everything works from the keyboard and on a phone.
- Label the marks or explain them in a sentence. No legend box.
- Copy: short sentences, plain words, no exclamation marks, no em dashes, no "It's not X, it's Y", no lists padded to three.

### Do not (what makes a site look generated)

Purple or indigo accents. Gradients, glows, blur. A coloured stripe on a card. A pill above the headline. A centred hero. One headline word in another colour. A row of big numbers. Cards around things that are not interactive. Emoji as icons. All-caps section labels. Dark mode with grey text. Cream background with a large serif, which is now a tell as well.

Sources: [design-slop-cop](https://github.com/AdrianKrebs/design-slop-cop) and [refero_skill](https://github.com/referodesign/refero_skill), both read. The rest is from search extracts and is mostly opinion.

### Sites to learn from

Borrow the rule, not the look. Only the first was opened (as source code). The others come from search extracts, and the last from memory.

| Site | What to take |
|---|---|
| [Tufte CSS](https://edwardtufte.github.io/tufte-css/) | Text in greys, colour only in figures |
| [The Pudding](https://pudding.cool) | Start from a question, link the data and the code |
| [Datawrapper blog](https://blog.datawrapper.de/text-in-data-visualizations) | Label marks directly |
| [Gwern](https://gwern.net/design) | Write down rejected designs too |
| [Ben Kuhn](https://www.benkuhn.net/colophon) | No web fonts, no libraries |
| [Dan Luu](https://danluu.com) | Plain is fine, but keep lines short |
| [Karun Singh, Expected Threat](https://karun.in/blog/expected-threat.html) | One football idea on one page |
| [FBref](https://fbref.com) | Real tables, numbers aligned right |
| [Hacker News](https://news.ycombinator.com) | Dense is fine, do not pad |
| [Bartosz Ciechanowski](https://ciechanow.ski) | The drawing goes in the middle of the argument |

## Working on it

- A decision with real alternatives goes to an odd number of independent reviewers. Record the vote.
- Look at the page at 1100 px and 375 px before saying a change works.
- Deniz has to be able to defend every choice in an interview. Prefer the option that takes one sentence to explain.
