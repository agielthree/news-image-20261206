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
2. **Bitcoin below $42,000** — first time in almost three years, with
   about $3.8 billion in leveraged crypto bets liquidated in 24 hours.
3. **F-16 friendly-fire probe** — the US investigates whether its own
   jet brought down an F-16 near the Strait of Hormuz; the pilot was
   rescued safe.
4. **Houthis threaten Riyadh** — Al Faisaliah Tower and Aramco's HQ
   named as targets while the Saudi-led coalition strikes back.
5. **600,000+ Russian troops killed** — MI6 chief Blaise Metreweli puts
   Russian dead in Ukraine past 600,000, with 1.6 million casualties
   in all.
6. **Tunnel fire kills 26** — a truck fire traps a bus in the Jikeng
   tunnel on the Shenyang-Haikou expressway in Fujian, China.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Deterministic: two runs with `PYTHONHASHSEED=0 python3 -P -s main.py`
from different working directories write byte-identical `entry.png`
(28,301 bytes, 1024x1024).

## License

MIT — see [LICENSE](LICENSE).
