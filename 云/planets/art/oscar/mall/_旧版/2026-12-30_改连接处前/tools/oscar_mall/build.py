"""全部画一遍，存到 art/oscar/mall/。--quick 只画不存"""
import json, sys
import numpy as np
from PIL import Image
from . import layout as L, kit, far, tower, west, east, mid, under, near, water, people, front, base
from pathlib import Path
MALL = Path(__file__).resolve().parents[3]
def gild(c, mid, x0, x1, y0, y1, near=(3, 10), up=(2.2, 1.1), reach=1100):
    """大楼的金光：朝着它的那一面。从一块东西朝大楼的边往里数，头几格最亮、再往里一段暖过来"""
    m = c.m[y0:y1, x0:x1] > 0; W = x1 - x0; left = np.arange(x0, x1) < mid; X = np.arange(x0, x1)
    d = np.full(m.shape, 99, np.int16)
    for sg, side in ((1, left), (-1, ~left)):
        run = np.full(m.shape[0], 99, np.int16)
        for x in (range(W - 1, -1, -1) if sg > 0 else range(W)): run = np.where(m[:, x], run + 1, 0); d[:, x] = np.where(side[x], run, d[:, x]); run = np.minimum(run, 99)
    f = np.clip(1.15 - np.abs(X - mid) / reach, 0, 1); ok = m & ~c.e[y0:y1, x0:x1] & (c.m[y0:y1, x0:x1] != kit.M["gold"]) & (f > .1)
    for n, u in zip(near, (up[0] - up[1], up[1])): z = ok & (d > 0) & (d <= n); c.l[y0:y1, x0:x1] += np.where(z, u * f, 0); c.k[y0:y1, x0:x1] |= z

def images():
    fl = far.draw()
    for n, a, b in (("中", 3, .8), ("后", 6, 1.2)): w, h = far.size(n); sx = far.LAYERS[n][0]; gild(fl[n], round(L.MID * sx + 240 * (1 - sx)), 0, w, 0, h, (1 + a // 4, a), (b * 1.7, b), 620)
    i = {k: v.image() for k, v in fl.items()}; i["塔"] = tower.draw().image(); c = kit.Can(L.W, L.H)
    for m in (base, west, east, mid, under): m.draw(c)
    gild(c, L.MID, 1240, 2070, 520, 1186); gild(c, L.MID, 2730, 3560, 520, 1186); kit.LAMPS[:] = sorted({(round(x), round(y)) for x, y in c.lamps} | {(L.MID, 1188), (L.MID, 1036)})
    i["main"] = c.image(); i["near"] = near.draw().image(); i["水"] = water.sheet().image(); i["人"] = people.sheet(); i["律"] = people.lawyers(Image.open(MALL / "art/city/hood_90.png").convert("RGBA"))
    for n, f in front.PIECES.items(): i["前_" + n] = f().image()
    return i
