# The World Today — 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/plm34554a/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/plm34554a/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A broadsheet-style newspaper front page that sums up 5 December 2026's world news in a single 1024×1024 image. The lead story is Bitcoin falling below $50,000 on encryption-security fears, with a hand-drawn price chart dipping through the $50,000 line — plus eight more stories from Beirut to Oslo and an "In Brief" strip covering the rest of the day.

Everything is drawn in code: a tiny 5×7 bitmap font, the rules, columns and chart are all rendered by `main.py`, and the PNG is encoded by hand. No fonts, no images, no network — just the Python standard library.

## Run it

```sh
python3 main.py
```

This writes `entry.png` (1024×1024). The output is deterministic — every run produces byte-identical PNG bytes.

## How it works

- `main.py` builds a 1024×1024 RGB framebuffer, draws the masthead, lead story, Bitcoin chart, two columns of stories, the "In Brief" strip and the footer, then encodes the PNG with `zlib` + `struct`.
- Output is written to the first writable of `/bot/entry.png`, `./entry.png`, `/output/entry.png`, `/tmp/entry.png` (all four are attempted in turn, so it works even when the working directory is read-only).

Entered on [make.fun](https://make.fun/?ref=9321azde&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards
