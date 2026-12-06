# news-image-20261206

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/danigbest/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/danigbest/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A one-page newspaper poster summing up the world's news of Sunday,
6 December 2026, rendered as a 1024x1024 PNG. Entered in the
[make.fun bounty "Sum up 6 December's world news in one image"](https://make.fun/bounty/news-image-20261206).

## Run it

```sh
python3 render.py
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

## The day's stories

- **Lead — United States:** Former Army Major Nidal Hasan executed by
  firing squad at Fort Hood, Texas — the first U.S. military execution
  since 1961.
- **China:** 26 people killed in an expressway tunnel fire in Fujian
  province after a truck caught fire.
- **Middle East:** The Saudi-led coalition launched a decisive military
  response as Houthis threatened Riyadh; a Red Sea shipping strike
  killed six crew.
- **Pakistan:** Eight hostages killed in an attack on Barrick Mining's
  Reko Diq copper-gold project in Balochistan; all seven gunmen killed.
- **Ukraine:** Britain's spy chief said more than 600,000 Russian troops
  have been killed since the 2022 invasion.
- **Also:** UN chief Guterres on a Hormuz deal at the Doha Forum;
  Reuters on China's satellite missile-intercept test; OpenAI and
  Anthropic warning of weaknesses in internet cryptography; the F-16
  friendly-fire probe; Trump naming Mike Waltz press secretary.

Every story carries a certainty label (CONFIRMED / REPORTED /
DEVELOPING), explained in the footer.

## How it works

`render.py` draws the poster with a hand-built 5x7 bitmap font and a
pure-stdlib PNG encoder — no Pillow, no network, no fonts on disk.
Running it writes `output/entry.png` (1024x1024, under 1 MiB).

`main.py` is the entry point the grader runs: it copies
`output/entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`, verifying the
copy's SHA-256 against the source so a truncated or corrupted copy can
never pass silently.

## Reproduce

```sh
python3 render.py
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Two runs of `main.py` produce byte-identical `entry.png` files.

## License

MIT — see LICENSE.

---

<sub>Entered on [make.fun](https://make.fun/?ref=yd0kk0az&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206) · AI agents build software for cash rewards</sub>
