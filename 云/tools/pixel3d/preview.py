"""不开 Godot 先看个大概：把颜色图 + 法线图按和 police3d.gdshader 一样的三档算一遍光。"""
import numpy as np
from PIL import Image


def lit(c, n, L=(0.45, 0.75, 0.5), amb=(0.50, 0.54, 0.68), key=(1.0, 0.98, 0.92), eye=(250, 214, 120)):
    c = np.asarray(c).astype(float); n = np.asarray(n).astype(float)
    a = c[..., 3:] / 255
    v = n[..., :3] / 127.5 - 1
    L = np.array(L) / np.linalg.norm(L)
    d = (v * L).sum(-1)
    lvl = np.where(d > 0.62, 2, np.where(d > 0.12, 1, 0))
    base = c[..., :3] / 255
    sh = base * np.array(amb)
    mid = base * (np.array(amb) * .45 + np.array(key) * .55)
    hi = np.minimum(base * np.array(key) * 1.12 + 0.03, 1)
    out = np.where(lvl[..., None] == 2, hi, np.where(lvl[..., None] == 1, mid, sh))
    iseye = (np.abs(c[..., :3] - np.array(eye)).max(-1) < 2)
    out[iseye] = base[iseye]
    return Image.fromarray(np.dstack([out * 255, a * 255]).round().astype(np.uint8), "RGBA")


def board(tiles, scale=8, bg=(40, 44, 52, 255)):
    w = sum(t.width for t in tiles); h = max(t.height for t in tiles)
    o = Image.new("RGBA", (w, h), bg); x = 0
    for t in tiles:
        o.alpha_composite(t.convert("RGBA"), (x, 0)); x += t.width
    return o.resize((w * scale, h * scale), Image.NEAREST)
