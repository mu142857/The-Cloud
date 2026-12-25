#!/usr/bin/env python3
"""吊篮没水时多画的两样：陶管口的水垢和干掉的水草、罐子上退下去的水印。python3 -B tools/lift_dry.py → 云/art/sand_town/凉沟/吊篮/干.png，再抄一份进 art/newlook/lianggou/吊篮/（lianggou_make.py 重出时也会抄）
左边 41×66 罐渍（和 罐 那一格对齐），右边 14×20 管垢。摆在哪写在 data/lift.json 的 dry。"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]; BOX = ROOT.parent / "云/art/sand_town/凉沟/吊篮"; GAME = ROOT / "art/newlook/lianggou/吊篮"
part = json.loads((BOX / "件.json").read_text())["parts"]["罐"]["cell"]; x, y, w, h = part
jar = np.array(Image.open(BOX / "图.png").convert("RGBA"))[y:y + h, x:x + w].astype(int)
out = np.zeros((h, w + 14, 4), np.uint8); solid = jar[..., 3] > 0
top, end = 26, 57                                                    # 罐身从肩到底
def ring(px, base): return base + round(3 * (1 - ((px - 20) / 17) ** 2))      # 水印跟着罐肚子弯
for px in range(4, w - 3):
    for q, k in ((36, 1.0), (41, .55), (45, .8)):                    # 一次比一次退得低
        py = ring(px, q)
        if (px * 7 + q) % 23 in (0, 1, 2) and q != 36: continue      # 磨掉的缺口，只有一两处
        for d, m in ((0, k), (1, k * .4)):
            if py + d < h and solid[py + d, px] and solid[py + d, max(px - 2, 0)] and solid[py + d, min(px + 2, w - 1)]:
                c = jar[py + d, px, :3]; out[py + d, px] = (*(c + (np.array([226, 190, 150]) - c) * .42 * m).round().astype(int), 255)
crust, pale, weed, dark = (214, 184, 146), (238, 216, 182), (178, 148, 92), (128, 98, 62)
def put(a, b, c): out[b, w + a] = (*c, 255)
for a, b in ((2, 1), (3, 2), (4, 3), (5, 3), (6, 3), (7, 2), (8, 1)): put(a, b, crust)
for a, b in ((3, 1), (4, 2), (5, 2), (6, 2)): put(a, b, pale)
for a, b, n, bend in ((3, 3, 8, 5), (5, 4, 13, 7), (7, 3, 6, 4)):      # 三缕干水草，一格挨一格垂下来，拐弯处补一格
    for i in range(n):
        dx = -(i > bend); put(a + dx, b + i, weed if i < n - 2 else dark)
        if i == bend + 1: put(a, b + i, weed)
for d in (BOX, GAME): Image.fromarray(out).save(d / "干.png")
print("干.png", out.shape[1], out.shape[0])
