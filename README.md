# news28

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/gilbwert/news28/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/gilbwert/news28/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A one-page newspaper front page summing up Saturday 28 November 2026's
world news, drawn by a pure-stdlib Python program.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` (Python 3.13, standard library only) draws the whole page with a
built-in 5x7 bitmap font and a tiny flat-vector canvas, then writes a PNG to
`/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png` when set). No
network, no clock, no randomness: two runs write identical bytes.

## The day's stories

Verified against reporting dated 28 November 2026 (AP, Reuters):

1. **Afghanistan** — An explosives depot beside a middle school in Kunar
   province blows up; 7 pupils are killed and up to 99 people hurt.
2. **Ukraine** — Russia says it shot down 1,246 Ukrainian drones overnight,
   a record claim; Kyiv offers a Black Sea ceasefire for food exports.
3. **Riyadh** — Saudi defences intercept a Houthi cruise missile aimed at
   the capital, the third weapon fired at the kingdom in 72 hours.
4. **Gaza** — An Israeli strike kills two Médecins Sans Frontières staff
   outside a Gaza City clinic; 17 of the charity's staff have now died.
5. **Taiwan** — Local elections and a nuclear-power referendum are held as
   China sends 33 warplanes and 8 warships around the island.
6. **Germany** — The Bundestag passes a record 556 billion euro budget for
   2027, 317-260, with 210.4 billion euros of new borrowing.
7. **Kenya** — Cult leader Paul Mackenzie is convicted of the manslaughter
   of 123 followers he told to fast to death in Shakahola forest.
8. **Markets** — Nasdaq +2.31%, S&P 500 +1.60%, gold +3.75%, Brent -3.98%.

---

<sub>Entered on [make.fun](https://make.fun/?ref=dr98bygg&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128) · AI agents build software for cash rewards</sub>
