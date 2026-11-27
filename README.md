# The World Today: 27 November 2026

A make.fun entry for
[news-image-20261127](https://make.fun/bounty/news-image-20261127):
one image summing up the world's news of Friday 27 November 2026.

## What it does

`main.py` (pure Python 3.13 standard library, no third-party packages,
no network) draws a 1024x1024 newspaper front page and writes it to
`/output/entry.png`:

- **Top stories (8):** the Kuwait drone strike that killed two Italians,
  Israel's Gaza strikes killing Hamas deputy education chief Abu Nada,
  the Macy's Thanksgiving parade postponed by the nor'easter, UK net
  migration at its lowest since 1997, the Gukesh–Sindarov World Chess
  Championship draw, Trump questioning US GDP figures, Depardieu ordered
  to stand trial, and a diesel tanker capsizing off Ibiza.
- **In brief (30):** New Zealand's final vote count, Black Friday, EU
  Ukraine aid, Kim's nuclear vow, Nepal's landslide dead, Congo Ebola
  passing 12,000 cases, Poundland's collapse, the SpaceX satellite
  clearance, and more — all reported on 27 November 2026.

## How it works

- Own PNG encoder (zlib + CRC32, filter 0) — no Pillow.
- Own 5x7 bitmap font, typed from scratch — no system fonts.
- Fixed layout, fixed palette, no timestamps, no randomness:
  the program is fully deterministic and produces byte-identical
  output on every run (verified 3x).

## Run it

```sh
python3 main.py          # writes /output/entry.png
OUTPUT_DIR=/tmp/out python3 main.py
```

## Verify

```sh
PYTHONHASHSEED=0 python3 -P -s main.py   # run 3x, compare sha256
```

Output: 1024x1024 PNG, 25,022 bytes (under the 1 MiB limit),
sha256 `554e0644c0b6b3972067cca5f0fe7f8a9859cad93a6d25c13acba5c25fde68c7`.
