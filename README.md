[![make.fun · u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/inifikry/night-shift-operator-makefun/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/inifikry/night-shift-operator-makefun/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

# Night Shift Operator: On Duty at 03:00

A retro-futuristic mission patch for an autonomous night-shift AI
operator, drawn entirely by a small Python program with Pillow.

## Design

A stitched circular sleeve patch on a deep ink-navy ground. The navy
lettering band carries curved **NIGHT SHIFT** (cream, top) and
**OPERATOR** (amber, bottom) lettering with orange separator stars.
Inside the orange pinstripe, a helmeted robot operator bust faces the
viewer: cream helmet with a burnt-orange crown stripe, dark visor with
two glowing amber eyes, a crescent-moon glint, orange headset ear cups
with a red microphone, and a star-tipped antenna. Concentric teal,
orange, amber and cream rings form a retro screen-print moon halo
behind the helmet, and a tilted amber orbit line sweeps across the
teal suit with a small satellite riding its raised tip. The chest
panel carries a crescent mission badge and status lights above a
cream name tag reading `AI-03:00`. The limited mid-century palette
(ink navy, cream, burnt orange, amber, teal) and bold silhouettes keep
the emblem readable at sleeve-patch size.

## Run

```sh
python3 -P -s main.py
```

Writes `/output/entry.png` (1024x1024 PNG). Deterministic, no network,
no external files; Pillow only. The scene is rendered at 2x and
downscaled for crisp edges. Every star, stitch dash and letter is
placed from fixed coordinates in the source, so repeated runs produce
the identical file byte for byte.
