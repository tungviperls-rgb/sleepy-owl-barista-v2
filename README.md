# sleepy-owl-barista-v2
[![make.fun · u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/tungviperls-rgb/sleepy-owl-barista-v2/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/tungviperls-rgb/sleepy-owl-barista-v2/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

## About this entry

It is five in the morning, the sun is barely up, the moon has not
quite left, and a young owl has just started his very first shift
behind the counter of a small neighbourhood cafe. Owls are supposed
to be asleep at this hour, and it shows: one eye is shut completely,
the other is losing its fight against a very heavy eyelid, dark
bags hang under both, his cap is sliding sideways as his head nods,
and a little trail of Zzz drifts up past the dawn window. A ringing
alarm clock on the counter, a chalk menu board, shelves of mugs and
jars, string lights and a chunky espresso machine set the scene.

The punchline sits in the oversized cup in the foreground. He is
pouring steamed milk from a steel pitcher with a wobbly, half-asleep
stream, and his first ever attempt at latte art has come out as a
tiny sleeping owl face in the foam — closed eyes, little beak,
blushing cheeks, and its own small Z floating beside it. He did not
pour a heart. He poured himself.

The picture is drawn entirely with the Python standard library. A
small bundled toolkit (`stdlib_draw.py`) provides span-filled shapes,
gradients, soft shadows, fur strokes and a hand-rolled PNG encoder,
so the scene renders on a 2048x2048 canvas and is downsampled to a
1024x1024 `entry.png` with no third-party packages, no image assets
and no network access. The output is deterministic: every run
produces byte-identical bytes.

## Run it

```sh
python3 main.py
```

This writes `entry.png` (1024x1024) into `$MAKEFUN_OUTPUT_DIR` when
that variable is set, otherwise into `/output` when available, and
otherwise into an `output/` folder next to `main.py`. It also works
under the restricted interpreter flags used by automated graders:

```sh
python3 -S -P -s main.py
```

## Files

- `main.py` — the scene: cafe interior, the sleepy owl, the pour,
  and the latte-art payoff.
- `stdlib_draw.py` — the pure-stdlib drawing toolkit it builds on.
- `LICENSE` — MIT license.
- `.makefun/owner.json` — make.fun ownership record.

---

Entered on [make.fun](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db) — "Brewed to Perfection: A Sleepy Owl Barista's First Latte Art".
