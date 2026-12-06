[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/agielthree/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/agielthree/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

# news-image-20261206

Sum up 6 December's world news in one image — a make.fun bounty entry.

`main.py` (Python 3, standard library only) draws a newspaper front page,
1024x1024, with a hand-made stroke font and a hand-written PNG encoder.
No network, no Pillow, no system fonts. It writes `entry.png` to
`$MAKEFUN_OUTPUT_DIR` (or `/output` when present, else `./output`).

## The day in six stories

1. **Wall Street goes 23/5** — US stocks begin trading 23 hours a day,
   five days a week, from 9pm ET on Sunday 6 December 2026.
2. **Hamas military chief killed** — Israel says an overnight strike in
   Gaza City killed Nafiz Sobaih; Hamas confirms his death.
3. **Drones hit Redkino plant** — Ukrainian drones strike a chemical
   plant in Tver region, Russia; a fire breaks out, no injuries.
4. **Gambia counts marbles** — President Adama Barrow leads with 49.9%
   as two-thirds of the marble-ballot votes are counted.
5. **Meta cuts 1.5M teen accounts** — year-one tally of Australia's
   under-16 social media ban: 1,536,000 accounts blocked.
6. **Eisenkot's midnight deadline** — the former general must tell
   President Herzog he has a government or ask for 14 more days.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Deterministic: two runs with `PYTHONHASHSEED=0 python3 -P -s main.py`
from different working directories write byte-identical `entry.png`
(29,514 bytes, 1024x1024).

## License

MIT — see [LICENSE](LICENSE).
