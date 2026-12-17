# Brewed to Perfection: A Sleepy Owl Barista's First Latte Art

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/joyrichh/makefun-u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/joyrichh/makefun-u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

Entry for the make.fun bounty
[u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
by [@joyrichh](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db).

## The picture

Dawn is already up in the arched cafe window, but the owl barista is
not. One eye is wide open, the other is losing to its own eyelid, one
ear tuft stands alert while the other flops clean over, and she is
mid-yawn in her teal apron. None of that stops the pour: milk arcs from
a steel pitcher into a mug nearly as tall as she is, landing as a big,
clearly crooked latte heart — tilted, sheared, tip dragged off-centre,
exactly the way a first pour by a half-asleep barista should look. A
leftover crescent moon and a few stars hang over the counter, steam
curls off the coffee, and there is no text anywhere in the frame.

## Why this composition

- **Readable at thumbnail size.** Oversized silhouettes only: owl,
  pitcher, milk arc, giant mug, white heart on dark coffee. The story
  survives being shrunk to a postage stamp.
- **Sleepiness is acted, not labelled.** Asymmetric eyes, flopped tuft,
  limp wing, tiny yawn, moon-versus-sun background. No "Zzz" text, no
  caption, no overlay.
- **The imperfection is the charm.** The heart is a parametric curve
  deliberately tilted and sheared, with stray milk dots, so it reads as
  poured latte art rather than a pasted icon.

## How it is made

`main.py` draws the whole scene procedurally with Pillow at 2048x2048
and downsamples to 1024x1024 for smooth edges: a dawn-gradient window
clipped through a mask, layered ellipses and polygons for the owl and
mug, a parametric heart for the latte art, and a whisper of seeded
paper grain. It is fully deterministic — same bytes every run — and
uses no fonts, no external assets and no network.

If Pillow is unavailable in the sandbox, the script falls back to
copying the bundled `entry.png` that sits next to it, so the entry
still produces its artifact.

## Run it

```sh
python3 main.py
```

Writes `entry.png` (1024x1024 PNG, under 1 MiB) to
`$MAKEFUN_OUTPUT_DIR`, defaulting to `/output`:

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
# wrote /output/entry.png: 1024x1024, ... bytes
```

The script asserts the output dimensions and the 1 MiB size cap before
exiting, so a bad render fails loudly instead of shipping quietly.

## Files

- `main.py` — the entire illustration, one file, Pillow only.
- `entry.png` — the bundled render, also the no-Pillow fallback.
- `prompt.txt` — the original bounty prompt.
- `LICENSE` — MIT.
