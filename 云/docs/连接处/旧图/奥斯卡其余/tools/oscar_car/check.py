"""游戏里那套算法（car.gdshaderinc、shine.gdshader 的写法）照着导出的图在 Python 里重算一屏，和 shot.py 直接画的比。
在 云/planets/tools 里跑 python -B -m oscar_car.check [输出图]。不开引擎。"""
import sys, json, numpy as np
from PIL import Image
from .kit import *
from . import shell as S, shot as X, folk as F
from .bake import DIR
J = json.loads((DIR / "car.json").read_text()); pic = lambda n: np.array(Image.open(DIR / f"{n}.png").convert("RGBA")).astype(float)
LUT = pic("lut"); LAB = lab(LUT[:, :12, :3]); HOLES = [(a + 5, b - 5) for a, b in S.WINS] + [(d - 20, d + 20) for d in S.DOORS]
def color(a, b, x, y, lamps, power=1., gain=1., ground=False):
    kind = np.round(a[..., 0] / 15).astype(int); lv = a[..., 1] / 14 - 6 + (a[..., 2] / 19 - 4) * power ** .75; low = LUT[kind, 12, 0] / 50; q = (low > .01) & (lv < low + 1.3); lv = np.where(q, np.maximum(low + 1.3 - (low + 1.3 - lv) * .42, low - .25), lv); lv = lv - (kind == 14) * (1 - power) * 7
    nx, ny = b[..., 0] / 127.5 - 1, b[..., 1] / 127.5 - 1; best = np.zeros(lv.shape); tint = np.full(lv.shape, 17); X_, Y = np.meshgrid(x, y); flat = ground & (Y >= 231)
    for lx, p, row in lamps:
        dx = lx - X_ - .5; e = np.clip(1 - np.abs(dx) / 118, 0, 1) * p * gain; sl = .22 + (Y - 228) * .011; th = np.floor((X_ + sl * lx) / (1 + sl)); gate = np.zeros(lv.shape)
        for u, v in HOLES: gate[(th >= u) & (th < v)] = 1
        f = np.where(flat, gate * np.clip(1.15 - (Y - 228) / 60, 0, 1), np.clip(nx * np.sign(dx) * np.clip(np.abs(dx) / 30, 0, 1) - np.minimum(ny, 0) * .8, 0, 1) + (.1 if row == 17 else 0)); m = e * f > best; best = np.where(m, e * f, best); tint = np.where(m, row, tint)
    best = np.where(b[..., 3] > 230, np.floor(np.minimum(best, 1.3) * 5 + .5) / 5, 0); st = np.clip(np.floor(lv + best * 2.5 + .5), 0, 11).astype(int); c = LAB[kind, st]
    for r, f in ((tint, np.floor(np.minimum(best * .62, .72) * 6 + .5) / 6), (14, np.minimum(np.floor(b[..., 2] / 255 * power * 6 + .5) / 6, .85))): c = c * (1 - f[..., None]) + LAB[r, st] * f[..., None]
    return np.dstack([np.round(rgb(c)), a[..., 3]])
def put(o, img, src, at, cam, lamps, **k):
    """从数据图里取一块，摆到世界 at，画进屏幕"""
    x, y, w, h = map(int, src); H2 = img.shape[0] // 2; q = color(img[y:y + h, x:x + w], img[H2 + y:H2 + y + h, x:x + w], np.arange(w) + at[0], np.arange(h) + at[1], lamps, **k); X.mp.over(o, q, int(at[0] - cam), int(at[1]))
def world(t, cam, a, b, near_on=False):
    """只比车厢、乘客、近景：玻璃后面和主角、拉环、反光两边都不画"""
    _d = X.mp.distance; way = X.mp.heading(a, b); X.mp.distance = lambda q: _d(q) + (cam - 240) * way; bg, past, v, mx, near = X.mp.outside(a, b, t); X.mp.distance = _d; dk = X.mp.D["dark"]; dark = min(1, max(0, (past - dk[0] - 120) / 160)) * min(1, max(0, (dk[1] - past) / 200)); tun = dark > .3
    lamps = [(l[0] + cam, l[1] * (1 if tun else 1.7), 17 if tun else 15) for l in near]; o = np.full((270, 480, 3), 40.); clock = max(0, t - 1); f = way * int(clock * 10) % 16; full = (0, 0, S.W, 270)
    put(o, pic("leaf"), (0, 0, 54, 146), (525, 82), cam, lamps, ground=True); put(o, pic("body"), full, (0, 0), cam, lamps, ground=True); T, L = pic("folk_law"), J["law"]; put(o, T, (0, L["back"], S.W, 104), (0, 128), cam, lamps); NOD = [0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 3, 1, 0, 0]
    for p in L["people"]: x, y, w, h = p["cell"]; put(o, T, (x + f * w, y + (NOD[int(t * 4) % 16] * h if p["nod"] > 1 else 0), w, h), p["at"], cam, lamps)
    p = L["paper"]; pg = (t * .9) % 4.2; put(o, T, (p[2] + (1 + int(pg * 8) if pg < 1 else 0) * p[4], p[3], p[4], p[5]), p[:2], cam, lamps); put(o, T, (0, L["front"], S.W, 104), (0, 128), cam, lamps)
    r = X.frame(t, cam, None, a, b, "", parts=True); q = np.full((270, 480, 3), 40.); X.mp.over(q, r["car"].arr(), -cam, 0); X.mp.over(q, r["folk"].arr(), -cam, 0)
    if near_on: put(o, pic("near_law"), (0, 0, 760, 270), (cam - round((cam - 130) * 1.35), 0), cam, lamps, gain=.8)
    return o, q
def zoo(t, cam, a, b):
    """没有律师的车：动物、箱子、近景，叠在窗外上面看一眼"""
    _d = X.mp.distance; way = X.mp.heading(a, b); X.mp.distance = lambda q: _d(q) + (cam - 240) * way; bg, past, v, mx, near = X.mp.outside(a, b, t); X.mp.distance = _d; dk = X.mp.D["dark"]; tun = dk[0] + 170 < past < dk[1] - 60; row = lambda: 17 if tun else (16 if "visit" == (a if past < 960 else b) else 17)
    lamps = [(l[0] + cam, l[1] * (1 if row() == 17 else 1.7), row()) for l in near]; o = bg.copy(); T, L = pic("folk_zoo"), J["zoo"]; crew = 0 if a == "central" else 1
    put(o, pic("leaf"), (0, 0, 54, 146), (525, 82), cam, lamps, ground=True); put(o, pic("body"), (0, 0, S.W, 270), (0, 0), cam, lamps, ground=True); put(o, T, (0, L["back"], S.W, 104), (0, 128), cam, lamps)
    for p in L["people"]:
        if p["crew"] == crew: put(o, T, p["cell"], p["at"], cam, lamps)
    put(o, T, (0, L["front"], S.W, 104), (0, 128), cam, lamps); X.shine(o, cam, 1., ()); put(o, pic("near_zoo"), (0, 0, 760, 270), (cam - round((cam - 130) * 1.35), 0), cam, lamps, gain=.8); return np.clip(o, 0, 255)
if __name__ == "__main__":
    out = []
    for t, cam in ((10.22, 130), (4.86, 130), (12.6, 240)):
        o, q = world(t, cam, "central", "law"); d = np.abs(o - q).max(-1); print(t, cam, "一样的格子 %.2f%%，差超过 24 的 %d 格，最大 %d" % ((d <= 3).mean() * 100, (d > 24).sum(), d.max())); ys, xs = np.nonzero(d > 24); print("  在哪：", sorted({(int(y // 20 * 20), int(x // 40 * 40)) for y, x in zip(ys, xs)})[:20]); out.append(np.hstack([o, q, np.repeat(np.clip(d * 3, 0, 255)[..., None], 3, 2)]))
    if sys.argv[1:]: Image.fromarray(np.vstack(out).astype(np.uint8)).save(sys.argv[1])
