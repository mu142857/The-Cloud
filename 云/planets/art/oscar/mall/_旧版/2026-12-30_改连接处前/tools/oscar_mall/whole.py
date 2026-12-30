"""出 docs/奥斯卡商业城/整张.png（整座城按 1:1 拼在一起，不含主角和前景）和 壁纸_六屏.png（六屏 2 倍）。python -m oscar_mall.whole"""
import numpy as np
from PIL import Image
from pathlib import Path
from . import build, comp, far, water, people as PP, layout as L
from .tower import TX, TY
OUT = Path(__file__).resolve().parents[3] / "docs/奥斯卡商业城"
SIX = ("喷泉正面", "塔冠", "店街", "天桥", "下层西", "会员街")

def spread(im, x, y):
    """把一层远景铺满整张：左右镜像接着铺，上头拿第一行往上拖"""
    a = np.array(im); h, w = a.shape[:2]; X = (np.arange(L.W) - x) % (2 * w); X = np.where(X < w, X, 2 * w - 1 - X); Y = np.clip(np.arange(L.H) - y, 0, h - 1); return Image.fromarray(a[Y][:, X])

def whole(sc):
    o = Image.new("RGBA", (L.W, L.H), (3, 3, 4, 255)); cx = L.MID - 240
    for n, cy in (("天", 120), ("远", 420), ("中", 700), ("后", 900)): sx, sy = far.LAYERS[n]; o.alpha_composite(spread(sc.i[n], round(cx - cx * sx), round(cy - cy * sy)))
    o.alpha_composite(sc.i["塔"], (L.MID - TX, TY)) if TY >= 0 else o.alpha_composite(sc.i["塔"].crop((0, -TY, sc.i["塔"].width, sc.i["塔"].height)), (L.MID - TX, 0))
    o.alpha_composite(sc.i["main"]); o.alpha_composite(sc.i["水"].crop((0, 0, water.W, water.H)), (water.X0, water.Y0))
    for kind, x, y, dr, g in PP.STAND: im = sc.person(kind, 8, g, dr); o.alpha_composite(im, (x - im.width // 2, y - im.height + 1))
    cab, lid = sc.cabs()
    for x, y, shut in ((4600, 1450, 0), (500, 1250, 1)):
        o.alpha_composite(cab, (x - 20, y - 76)); o.alpha_composite(lid, (x - 20, y - 76))
        if shut: [o.alpha_composite(sc.gate, (x - 23, q - 74)) for q in (1250, 1750)]
    o.alpha_composite(sc.i["near"])
    return o

if __name__ == "__main__":
    sc = comp.Scene(build.images()); whole(sc).convert("RGB").save(OUT / "整张.png")
    o = Image.new("RGB", (960 * 2 + 12, 540 * 3 + 24), (6, 6, 7))
    for i, k in enumerate(SIX): o.paste(comp.shot(sc, k, t=1.3).convert("RGB").resize((960, 540), 0), (i % 2 * 972, i // 2 * 552))
    o.save(OUT / "壁纸_六屏.png"); print("ok")
