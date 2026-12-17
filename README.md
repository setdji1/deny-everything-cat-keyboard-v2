# Deny Everything: The Cat on the Keyboard

[![make.fun · u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/setdji1/deny-everything-cat-keyboard-v2/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/setdji1/deny-everything-cat-keyboard-v2/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

A cat caught sitting on the keyboard, one paw still planted on the glowing
ENTER key, the other raised in denial under a crooked halo — while the mail
full of gibberish (`asdfghjkl;;;;`) has already been SENT TO BOSS.

`main.py` is pure Python standard library: no Pillow, no numpy, no system
fonts. It draws the cartoon at 2x supersample with hand-rolled primitives
(ellipses, polygons, thick lines) and a built-in 5x7 bitmap font,
box-downscales to exactly 1024x1024, and writes the PNG with a hand-rolled
zlib/struct encoder to `/output/entry.png` (well under 1 MiB).

Run it with:

```sh
python3 main.py
```
