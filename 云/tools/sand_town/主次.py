#!/usr/bin/env python3
"""一屏有没有主次：python3 tools/sand_town/主次.py 图... [--出 对照.png]
把 480×270 切成 30 像素的格子。相邻像素亮度差超过 28 的占一成以上算「闹」，不到 3% 算「静」。
--出：上面原图，下面去色缩到 60 像素宽，看还认不认得出主角。数只是报警，最后看眼睛。规矩在 art/sand_town/定调一屏/主次.md"""
import sys
import numpy as np
from PIL import Image

args = sys.argv[1:]
out = None
if "--出" in args:
    k = args.index("--出"); out = args[k + 1]; del args[k:k + 2]
if not args: sys.exit(__doc__)
sheet = Image.new("RGB", (484 * len(args), 544)) if out else None
for n, p in enumerate(args):
    im = Image.open(p).convert("RGB")
    if im.width * 9 != im.height * 16: print("不是一整屏，跳过", p); continue
    im = im.resize((480, 270), 0)
    a = np.asarray(im.convert("L")).astype(float)
    g = np.hypot(np.diff(a, axis=1)[:-1], np.diff(a, axis=0)[:, :-1]) > 28
    b = np.array([[g[y:y + 30, x:x + 30].mean() for x in range(0, 480, 30)] for y in range(0, 270, 30)])
    print(f"闹 {(b > .10).mean():.0%}  静 {(b < .03).mean():.0%}  {p}")
    if out:
        sheet.paste(im, (n * 484, 0))
        sheet.paste(im.convert("L").resize((60, 34), Image.BOX).resize((480, 270), 0).convert("RGB"), (n * 484, 273))
if out: sheet.save(out)
