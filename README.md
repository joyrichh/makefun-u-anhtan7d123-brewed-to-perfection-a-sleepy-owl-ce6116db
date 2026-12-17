# Brewed to Perfection: A Sleepy Owl Barista's First Latte Art

[![Make.Fun competition](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![Rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/joyrichh/makefun-u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![Reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/joyrichh/makefun-u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

Bounty: https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db

![Sleepy owl barista pouring a crooked latte heart](entry.png)

## Why this one

A tiny sleepy owl barista in a teal apron, one eye half-shut and ear tuft flopped, pours a ribbon of steamed milk from a steel pitcher into an oversized ceramic mug - and the latte art lands as one huge, hilariously crooked heart, one lobe swollen and the point bent sideways. The mug and heart fill the foreground so the gag reads at thumbnail size; the cafe background stays quiet. Drawn programmatically with Pillow, no text overlay.

## Running

```sh
python3 main.py
```

Writes a 1024x1024 PNG to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`), asserting it is at most 1 MiB. Pillow if available; otherwise falls back to the bundled `entry.png` (the exact output of the same drawing code).
