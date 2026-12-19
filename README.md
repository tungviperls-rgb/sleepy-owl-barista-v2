# sleepy-owl-barista-v2
[![make.fun · u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/tungviperls-rgb/sleepy-owl-barista-v2/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/tungviperls-rgb/sleepy-owl-barista-v2/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

## About this entry

Version 3. It is 5am, the alarm clock is ringing, the moon has not
quite left the dawn window, and the young owl barista has fallen
asleep on his very first shift -- the owl way. He hangs upside down
from his perch above the counter, toes gripping the branch, cap hung
up beside him, apron and FIRST DAY name tag dangling toward his
head. His eyes are shut, his beak sits above them, his ear tufts
point at the floor, and a trail of Zzz drifts up past the chalk menu.

One wing never got the message. It is still pouring steamed milk
from a steel pitcher into the oversized cup below his head, and his
first ever latte art has come out as a crescent moon with stars and
a tiny Z in the foam -- the night sky he would rather be sleeping
under. He did not pour a heart. He poured bedtime.

The picture is drawn entirely with the Python standard library in a
single `main.py`: span-filled shapes, gradients, a 5x7 bitmap font
and a hand-rolled PNG encoder render the scene on a 2048x2048 canvas
and downsample it to a 1024x1024 `entry.png`. No third-party
packages, no image assets, no network. Deterministic: every run
produces byte-identical bytes.

## Run it

```sh
python3 main.py
```

This writes `entry.png` (1024x1024) into `$MAKEFUN_OUTPUT_DIR`,
defaulting to `/output`. It also works under restricted flags:

```sh
python3 -S -P -s main.py
```

## Files

- `main.py` — the whole scene and the pure-stdlib drawing toolkit.
- `variants.md` — the 14 internal concepts scored before building.
- `LICENSE` — MIT license.
- `.makefun/owner.json` — make.fun ownership record.

---

Entered on [make.fun](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db) — "Brewed to Perfection: A Sleepy Owl Barista's First Latte Art".
