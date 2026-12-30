"""整城长图：一个镜头位置（站在喷泉前）取整张远景，没有拼缝。远处那几层本来就比街窄，左右两头不够的地方照镜子补，只给人看布局和连接处。
用法：python oscar_mall_long.py 出到哪.png [--box x0,y0,x1,y1] [--old art/oscar/mall/_旧版/哪一份]（拿旧的街面图和数据来比）"""
import sys, json; from pathlib import Path; sys.path[:0] = [str(Path(__file__).parent)]; import numpy as np; from PIL import Image
from oscar_look import replay as RP, depth as D; from oscar_mall import layout as L
W, H = L.W, L.H; CX, CY = D.HOME
def far(g):
    """站在喷泉前看出去的整张远景"""
    o = Image.new("RGBA", (W, H), (9, 14, 17, 255))
    for n in D.BACK:
        a = np.array(g.bk(n)); ox, oy = D.at(n, CX, CY); w = a.shape[1]; u = (np.arange(W) - (CX + ox)) % (2 * w); a = a[:, np.where(u < w, u, 2 * w - 1 - u)]; y = CY + oy
        if y < 0: a = a[-y:]; y = 0
        o.alpha_composite(Image.fromarray(a[:H - y]), (0, y))
    tx, ty = g.d["tower"]["at"]; o.alpha_composite(g.bk("塔"), (L.MID - tx, ty)); return o
def city(old=None):
    g = RP.Game()
    if old:
        old = Path(old); g.d = json.loads(next(p for p in (old / "data/oscar_mall_life.json", old / "oscar_mall_life.json") if p.exists()).read_text()); p0 = g.p; g.p = lambda n: Image.open(old / f"{n}.png").convert("RGBA") if (old / f"{n}.png").exists() else p0(n); g.main = Image.new("RGBA", (W, H)); g.near = g.main.copy()
        for q in (old / "blocks").iterdir():
            if q.is_dir(): c, r = map(int, q.name[6:].split("r")); [getattr(g, n).paste(Image.open(q / f"{n}.png").convert("RGBA"), (c * L.COL, r * L.ROW)) for n in ("main", "near")]
    bg = far(g); blank = Image.new("RGBA", (8, 8)); bk, at, hz = g.bk, D.at, RP.LI.haze_tower; g.bk = lambda n: bg if n == "天" else blank; D.at = lambda n, cx, cy: (-cx, -cy); RP.LI.haze_tower = lambda im, cx: im; o = Image.new("RGB", (W, H)); g.d["front"]["place"] = []
    for y in (0, 270, 540, 810, 1080, 1350, 1590):
        for x in range(0, W, 480): o.paste(g.view(x, y, None, t=3), (x, y))
    g.bk, D.at, RP.LI.haze_tower = bk, at, hz; return o
if __name__ == "__main__":
    a = sys.argv; v = lambda k: a[a.index(k) + 1] if k in a else None; o = city(v("--old")); b = v("--box"); (o.crop(tuple(map(int, b.split(",")))) if b else o).save(a[1])
