"""奥斯卡星 · 商业城站台、探监区（2026-12-29 重画）。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_station_art.py

合成预览、对照图、开发者地图缩略图用同一文件夹的 oscar_station_preview.py。

作者：「商业城和探监区就是codex做的，非常差，就是画风不符，质感也不好，商业街的那种金融的颜色对了，但是质感完全和之前不同」。
画法跟着作者的兜帽大街（art/city/，tools/city_art.py）和那节车（art/flashback/train_car.png）走：
- 近黑的底，大块平面，硬边。每件东西只有三四档明度：上沿一道受光的唇、面、底下一道暗。
- 雾只在楼腰那一条亮，楼和人在它前面成剪影。真正亮的只有灯、几扇窗、行情板。
- 所有颜色都从几条固定色阶里取（K 冷灰绿、P 紫红到铜、A 车厢里的琥珀），受光 = 往上走几档，不叠半透明、不做渐变。
输出 planets/art/oscar/station/{central,visit}/*.png。旧的 oscar_visit_art.py 写的是上一级文件夹，重跑盖不到这里。
art/city、art/flashback、art/home_train 只读：远处的楼直接在 Godot 里用原图。
人由 oscar_station_people.py 画、oscar_folk.gd 走，这里不画人。前景只放认得出的实物：闸机、栏杆、行李、隔离墩。

坐标都是屏幕坐标（镜头左边缘 = 0 时），脚底 y = 218。city_art 的世界坐标比屏幕多 40（和法务部的镜头一样）。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import city_art as ca  # noqa: E402

OUT = ROOT / "planets/art/oscar/station"
PROTECTED = json.loads((ROOT / "art/手改清单.json").read_text())["files"]
FLOOR = 218
DY = 40
ab, lab = ca._ab, ca.lab_col


# ---------------------------------------------------------------- 色阶：每档明度差 0.028

def ramp(n, l0, dl, c0, c1, h0, h1):
    out = []
    for i in range(n):
        t = i / (n - 1)
        out.append(lab(l0 + dl * i, ab(c0 + (c1 - c0) * t, h0 + (h1 - h0) * t)))
    return out


K = ramp(20, 0.05, 0.028, 0.008, 0.018, 250, 205)          # 冷：混凝土、铁
P = ramp(20, 0.05, 0.028, 0.012, 0.046, 345, 415)          # 商业城：紫红的暗处，铜的亮处
KW = ramp(20, 0.05, 0.028, 0.012, 0.055, 40, 72)           # 被琥珀灯照到的铁和混凝土
A = [(43, 32, 25), (57, 42, 30), (83, 59, 40), (119, 87, 53), (150, 117, 73), (199, 160, 104), (232, 190, 130)]   # 车厢里的那几档
RAMPS = [K, P, KW, A]
WHERE = {tuple(c): (r, i) for r in RAMPS for i, c in enumerate(r)}


class Art:
    def __init__(s, w, h=270):
        s.a = np.zeros((h, w, 4), np.uint8)
        s.h, s.w = h, w
        s.fix = np.zeros((h, w), bool)      # 自己发光的，不再受别的灯影响

    def r(s, x, y, w, h, c, glow=False):
        x0, y0, x1, y1 = max(0, x), max(0, y), min(s.w, x + w), min(s.h, y + h)
        if x0 < x1 and y0 < y1:
            s.a[y0:y1, x0:x1] = tuple(c) + (255,)
            s.fix[y0:y1, x0:x1] = glow

    def cut(s, x, y, w, h):
        s.a[y:y + h, x:x + w] = 0

    def poly(s, pts, c):
        m = ca._poly_mask(s.h, s.w, pts)
        s.a[m] = tuple(c) + (255,)
        s.fix[m] = False

    def line(s, x0, y0, x1, y1, c, n=1):
        k = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(k + 1):
            s.r(round(x0 + (x1 - x0) * i / k), round(y0 + (y1 - y0) * i / k), n, 1, c)

    def rope(s, x0, y0, x1, y1, sag, c):
        """一根垂着的线：每一列把上下两格接上，不断开。"""
        last = None
        for x in range(x0, x1 + 1):
            t = (x - x0) / (x1 - x0)
            y = round(y0 + (y1 - y0) * t + 4 * sag * t * (1 - t))
            a, b = (y, y) if last is None else (min(y, last), max(y, last))
            s.r(x, a + (1 if last is not None and b > a and y > last else 0), 1, max(1, b - a), c)
            last = y

    def shade(s, m, d, to=None):
        """把一块地方整体亮 / 暗 d 档；to = 换到哪条色阶（被暖灯照到的地方换到 KW）。"""
        m = m & (s.a[..., 3] > 0) & ~s.fix
        px = s.a[m][:, :3]
        if not len(px):
            return
        key = px[:, 0].astype(int) << 16 | px[:, 1].astype(int) << 8 | px[:, 2]
        ks, inv = np.unique(key, return_inverse=True)
        new = []
        for k in ks:
            c = (k >> 16, (k >> 8) & 255, k & 255)
            if c in WHERE:
                r, i = WHERE[c]
                q = to if to is not None and r is not A else r
                c = q[int(np.clip(i + d, 0, len(q) - 1))]
            new.append(c)
        s.a[m, :3] = np.array(new, np.uint8)[inv]

    def box(s, x, y, w, h):
        m = np.zeros((s.h, s.w), bool)
        m[max(0, y):y + h, max(0, x):x + w] = True
        return m

    def pm(s, pts):
        return ca._poly_mask(s.h, s.w, pts)

    def stains(s, rng, x, y, w, h, n, lo=5, hi=26, d=-1):
        """水渍：从一道唇往下淌的竖道，长短不一，下头收细。"""
        for _ in range(n):
            sx, ln = x + int(rng.integers(0, w)), int(rng.integers(lo, hi))
            wd = 2 if rng.random() < 0.3 else 1
            s.shade(s.box(sx, y, wd, min(h, ln * 2 // 3)), d)
            s.shade(s.box(sx, y + min(h, ln * 2 // 3), 1, max(0, min(h, ln) - ln * 2 // 3)), d)

    def save(s, name):
        p = OUT / (name + ".png")
        assert str(p.relative_to(ROOT)) not in PROTECTED
        p.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(s.a).save(p)
        return s.a


# ---------------------------------------------------------------- 共用的站台件

def walk(p, x0, x1, R, back=208):
    """人行道：照 city_art.main_layer。墙脚一道唇，一块块往前斜的石板，218 是受光的路沿，下面交给湿地面的镜子。"""
    p.r(x0, back, x1 - x0, 1, R[7])
    p.r(x0, back + 1, x1 - x0, 1, R[1])
    for y in range(back + 2, FLOOR):
        k = (y - back - 2) * 3 // (FLOOR - back - 2)
        p.r(x0, y, x1 - x0, 1, R[6 - k])
        for x in range(x0, x1):
            xx = x + (y - back) // 3
            if xx % 24 == 0:
                p.r(x, y, 1, 1, R[3])
            elif (y - back) % 4 == 1 and xx % 24 in (3, 4, 5, 6, 11, 12):
                p.r(x, y, 1, 1, R[8])
    p.r(x0, FLOOR, x1 - x0, 1, R[10])
    p.r(x0, FLOOR + 1, x1 - x0, 1, R[4])
    p.r(x0, FLOOR + 2, x1 - x0, 3, R[1])
    p.r(x0, FLOOR + 5, x1 - x0, 270 - FLOOR - 5, R[1])


def plinth(p, x0, x1, y, R, step=40, y1=208):
    """站台后面那道矮墙：挑檐、檐下的影子、一块块墙板。"""
    n = x1 - x0
    p.r(x0, y, n, 1, R[6])
    p.r(x0, y + 1, n, 1, R[3])
    p.r(x0, y + 2, n, 1, R[0])
    h = y1 - y - 3
    p.r(x0, y + 3, n, h, R[3])
    p.r(x0, y + 3, n, min(5, h), R[4])
    p.r(x0, y1 - 4, n, 4, R[2])
    for x in range(x0 + step // 2, x1, step):
        p.r(x, y + 3, 1, h, R[2])
        p.r(x + 1, y + 3, 1, h, R[4])


def track(p, x1, R):
    """车开走以后看得到的那条沟：对面的站台墙、两条钢轨、枕木之间的黑。"""
    p.r(0, 186, x1, 22, R[1])
    plinth(p, 0, x1, 168, R, 40, 194)
    p.r(0, 194, x1, 1, R[0])
    p.r(0, 195, x1, 13, R[1])
    p.r(0, 199, x1, 1, R[6]); p.r(0, 200, x1, 2, R[2])
    p.r(0, 205, x1, 1, R[7]); p.r(0, 206, x1, 2, R[2])
    # 站台边：和车底那道旧黄漆同一条线，车走了线还在
    p.r(0, 208, x1, 4, R[2])


def canopy(p, x0, x1, R, bay=60):
    """雨棚的边梁：只见到底下几寸。上面化进黑里，下翼缘接一道光。"""
    n = x1 - x0
    p.r(x0, 0, n, 9, R[1])
    p.r(x0, 9, n, 1, R[3])
    p.r(x0, 10, n, 1, R[7])
    p.r(x0, 11, n, 2, R[2])
    p.r(x0, 13, n, 1, R[0])
    for x in range(x0 + 12, x1, bay):
        p.r(x, 0, 2, 9, R[3])
        p.r(x + 2, 0, 1, 9, R[0])


def post(p, x, R, top=14, warm=None):
    """站台柱：一根工字钢。左边翼缘接光，中间的腹板凹进去，右边翼缘背光。柱头两根斜撑，柱脚一块钢板。"""
    for k in range(3):
        p.line(x - 16 + k, top, x + 1, top + 17 - k, R[4 if k == 0 else 2])
        p.line(x + 27 - k, top, x + 10, top + 17 - k, R[2 if k else 3])
    p.r(x, top, 12, FLOOR - top - 4, R[2])
    p.r(x, top, 3, FLOOR - top - 4, R[4])
    p.r(x, top, 1, FLOOR - top - 4, R[7])
    p.r(x + 3, top, 1, FLOOR - top - 4, R[0])
    p.r(x + 8, top, 1, FLOOR - top - 4, R[1])
    p.r(x + 9, top, 3, FLOOR - top - 4, R[3])
    p.r(x + 11, top, 1, FLOOR - top - 4, R[4])
    for y in (58, 128):                      # 两块拼接板
        p.r(x - 1, y, 14, 9, R[4]); p.r(x - 1, y, 14, 1, R[7]); p.r(x - 1, y + 8, 14, 1, R[1])
        for q in (x + 1, x + 9):
            p.r(q, y + 3, 2, 2, R[6]); p.r(q, y + 5, 2, 1, R[2])
    p.r(x - 3, FLOOR - 6, 18, 3, R[3]); p.r(x - 3, FLOOR - 6, 18, 1, R[8])
    p.r(x - 4, FLOOR - 3, 20, 3, R[2]); p.r(x - 4, FLOOR - 3, 20, 1, R[5])


def lamp(p, x, y0, y, R, lens):
    """吊灯：一根管，一个扁铁罩，下沿一条灯。"""
    p.r(x, y0, 2, y - y0, R[2]); p.r(x + 1, y0, 1, y - y0, R[4])
    p.r(x - 3, y - 3, 8, 3, R[2]); p.r(x - 3, y - 3, 8, 1, R[4])
    p.r(x - 7, y, 16, 3, R[2]); p.r(x - 7, y, 16, 1, R[5])
    p.r(x - 6, y + 3, 14, 1, lens[0], True)
    p.r(x - 5, y + 4, 12, 1, lens[1], True)


def sign(p, x, y, w, h, R, rods, top=14, num=None, tint=None):
    """吊牌：字在 Godot 里写。铁盒子，盒沿比牌面亮一档，牌面整块平。"""
    for q in rods:
        p.r(q, top, 2, y - top, R[2]); p.r(q + 1, top, 1, y - top, R[5])
        p.r(q - 2, y - 3, 6, 3, R[4]); p.r(q - 2, y - 3, 6, 1, R[6])
    p.r(x, y, w, h, R[2])
    p.r(x, y, w, 1, R[8])
    p.r(x, y + 1, 1, h - 2, R[5])
    p.r(x + w - 1, y + 1, 1, h - 2, R[1])
    p.r(x + 3, y + 3, w - 6, h - 6, R[2])
    p.r(x + 3, y + 3, w - 6, 2, R[0])                    # 牌面凹进去：上沿一道影子，下沿接光
    p.r(x + 3, y + h - 9, w - 6, 6, R[1])
    p.r(x + 3, y + h - 3, w - 6, 1, R[5])
    p.r(x, y + h - 1, w, 1, R[0])
    if num:                                              # 站号单独一块牌
        n = tint or A[3]
        p.r(x + 3, y + 3, 22, h - 6, R[3]); p.r(x + 25, y + 3, 1, h - 6, R[0])
        for i, ch in enumerate(num):
            glyph(p, NUM[ch], x + 6 + i * 9, y + 8, n)


def dye(t, lo, hi, rim, glow=(0.38, 0.49, 0.525)):
    """给灰度档的人上明度，按 city_crowd_ramp.gdshader 的算法。"""
    t = t.copy()
    g = t[..., 0].astype(float)
    lo, hi, rim = (np.array(v) for v in (lo, hi, rim))
    c = lo + (hi - lo) * np.clip((g - 30) / 146, 0, 1)[..., None]
    c[g > 190] = (hi + rim) / 2
    c[g > 225] = glow
    c[g > 248] = rim
    t[..., :3] = np.clip(c * 255, 0, 255)
    return t


def put(p, t, x, y):
    h, w = t.shape[:2]
    x0, x1, y0, y1 = max(0, x), min(p.w, x + w), max(0, y), min(p.h, y + h)
    if x0 >= x1:
        return
    q = t[y0 - y:y1 - y, x0 - x:x1 - x]
    m = q[..., 3] > 0
    p.a[y0:y1, x0:x1][m] = q[m]


# ---------------------------------------------------------------- 商业城的远景

class Warm:
    """city_art 的褪雾换成商业城的颜色：同一张明度表，夜是紫红的黑，雾是铜灰。画完换回去。"""
    def __enter__(s):
        s.keep = ca.haze_col, ca.SHADOW, ca.LIT_DIM, ca.haze_L
        ca.haze_L = lambda y: np.interp(y, ca.HAZE_Y, np.array(ca.HAZE_L) * 0.92)

        def col(L):
            t = float(np.clip((L - 0.1) / 0.32, 0, 1))
            return lab(L, ab(0.018, 345) * (1 - t) + ab(0.04, 45) * t)
        ca.haze_col = col
        ca.SHADOW = lab(0.065, ab(0.012, 345))
        ca.LIT_DIM = A[4]
        return s

    def __exit__(s, *a):
        ca.haze_col, ca.SHADOW, ca.LIT_DIM, ca.haze_L = s.keep


def office(lay, rng, x, w, top, bay, fh, L, lit=(), setback=()):
    """金融区的楼：竖着的墩子一直冲上去，窗是墩子之间的窄条，一层一道暗的窗下墙。没有阳台、没有空调外机。"""
    m = ca.mat(L, 0.012, 20, dL=0.036)
    g = ca.mat(L - 0.09, 0.012, 345, dL=0.02)
    H = lay.a.shape[0]
    steps = [(top, 0)] + list(setback)
    for i, (y0, ins) in enumerate(steps):
        y1 = steps[i + 1][0] if i + 1 < len(steps) else H
        xa, xb = x + steps[-1][1] - 0 + (-steps[-1][1]) + ins, x + w - ins
        lay.rect(xa, y0, xb, y1, m[3])
        lay.rect(xa, y0, xb, y0 + 1, m[5])
        n = (xb - xa - 2) // bay
        off = xa + (xb - xa - n * bay) // 2
        for k in range(n):
            bx = off + k * bay
            lay.rect(bx + 1, y0 + 3, bx + bay - 1, y1, g[1])
            lay.rect(bx, y0 + 1, bx + 1, y1, m[4])
            for yy in range(y0 + 3 + fh - 2, y1, fh):
                lay.rect(bx + 1, yy, bx + bay - 1, yy + 2, m[2])
        lay.rect(xa, y0, xa + 1, y1, m[5])
        lay.rect(xb - 1, y0, xb, y1, m[1])
        for (fl, a, b) in lit:
            yy = y0 + 3 + fl * fh
            if y0 < yy < y1 - fh:
                for k in range(a, min(b, n)):
                    lay.rect(off + k * bay + 1, yy, off + (k + 1) * bay - 1, yy + fh - 2, ca.LIT_DIM, em=True)
                    if fh > 10:                              # 窗里一道横档，上头那一小格暗一点
                        lay.rect(off + k * bay + 1, yy, off + (k + 1) * bay - 1, yy + 3, A[3], em=True)
                        lay.rect(off + k * bay + 1, yy + 3, off + (k + 1) * bay - 1, yy + 4, m[2], em=True)


def crop(lay):
    p = Art(lay.a.shape[1])
    p.a = lay.a[DY:DY + 270].copy()
    return p


def central_back():
    with Warm():
        s = ca.sky()
        s.a = np.concatenate([s.a, np.repeat(s.a[-1:], DY, 0)])
        crop(s).save("central/sky")
        rng = np.random.default_rng(5)
        far = ca.Layer(640, 310)
        x = -6
        for i, (w, top) in enumerate(((34, 52), (26, 78), (40, 40), (30, 66), (24, 88), (44, 36), (28, 70), (38, 50), (30, 84), (42, 44), (30, 62), (36, 76), (44, 48), (30, 60), (40, 70))):
            office(far, rng, x, w, top, 4, 7, 0.25, [(int(rng.integers(3, 14)), int(rng.integers(0, 4)), int(rng.integers(4, 7)))] if i % 3 == 1 else (), [(top + 16, 0)] if i % 2 else ())
            x += w + int(rng.integers(3, 9))
        far.yr[:] = np.arange(310)[:, None]
        ca.finish(far, 0.6, 168, 212, 0.85, glow_air=0.3, em_air=0.4, top=(125, 45, 0.55), smooth=True, air_steps=10)
        crop(far).save("central/far")
        mid = ca.Layer(480, 310)
        office(mid, rng, -14, 66, -8, 8, 13, 0.215, [(6, 2, 5), (9, 5, 7)])
        office(mid, rng, 74, 58, 62, 8, 13, 0.215, [(5, 1, 4)], [(76, 0)])
        office(mid, rng, 150, 62, -8, 8, 13, 0.21, [(5, 0, 3), (9, 4, 7)])
        mid.yr[:] = np.arange(310)[:, None]
        ca.finish(mid, 0.2, 170, 208, 0.9, glow_air=0.5, em_air=0.1, top=(125, 35, 0.8), smooth=True, air_steps=10)
        bourse(mid)
        crop(mid).save("central/mid")


def bourse(lay):
    """证券交易所：一排冲出画面顶的凹槽圆柱，柱子之间是深的窗。人只到柱础那么高。"""
    p = Art(480, 310)
    p.r(222, 0, 258, 270, P[3])
    p.r(222, 0, 1, 270, P[6]); p.r(223, 0, 5, 270, P[5]); p.r(228, 0, 2, 270, P[1])
    for i in range(8):
        x = 240 + i * 32
        # 柱间：窗分三段，横档粗，竖棂细
        p.r(x - 10, 0, 10, 226, P[1])
        p.r(x - 8, 0, 7, 214, P[0])
        p.r(x - 5, 0, 1, 214, P[3])
        for y in range(22, 214, 32):
            p.r(x - 9, y, 9, 3, P[4]); p.r(x - 9, y, 9, 1, P[5]); p.r(x - 9, y + 3, 9, 1, P[0])
        for k, v in enumerate((5, 7, 6, 7, 5, 6, 5, 6, 4, 5, 4, 4, 3, 4, 3, 3, 2, 2, 1, 1)):
            p.r(x + k, 0, 1, 212, P[v])
        for y, w, v in ((206, 22, 5), (209, 24, 4), (214, 26, 3)):
            p.r(x + 10 - w // 2, y, w, 5, P[v]); p.r(x + 10 - w // 2, y, w, 1, P[v + 3]); p.r(x + 10 - w // 2, y + 4, w, 1, P[1])
    for k in range(4):
        p.r(222 - k * 4, 219 + k * 4, 270, 4, P[3 - k // 2]); p.r(222 - k * 4, 219 + k * 4, 270, 1, P[6 - k])
    for (i, y) in ((0, 86), (3, 54), (4, 118)):              # 三扇还亮着的
        x = 240 + i * 32
        p.r(x - 8, y + 4, 3, 28, A[3], True); p.r(x - 4, y + 4, 3, 28, A[3], True)
        p.r(x - 8, y + 4, 3, 3, A[4], True); p.r(x - 4, y + 4, 3, 3, A[4], True)
    m = p.a[..., 3] > 0
    q = ca.Layer(480, 310)
    q.a = p.a.copy(); q.em = p.fix.copy(); q.yr[:] = np.arange(310)[:, None]
    ca.finish(q, 0.0, 178, 222, 0.75, glow_air=0.36, em_air=0.0, top=(96, 30, 0.5), smooth=False, air_steps=8)
    lay.a[m] = q.a[m]


# ---------------------------------------------------------------- 行情板

BIG = {"K": ["##....##", "##....##", "##...##.", "##..##..", "##.##...", "####....", "###.....", "####....", "##.##...", "##..##..", "##...##.", "##....##", "##....##"],
       "A": ["...##...", "...##...", "..####..", "..#..#..", "..#..#..", ".##..##.", ".##..##.", ".##..##.", ".######.", "########", "##....##", "##....##", "##....##"]}
TINY = {"0": ("###", "#.#", "#.#", "#.#", "###"), "1": (".#.", "##.", ".#.", ".#.", "###"), "2": ("###", "..#", "###", "#..", "###"),
        "3": ("###", "..#", ".##", "..#", "###"), "4": ("#.#", "#.#", "###", "..#", "..#"), "5": ("###", "#..", "###", "..#", "###"),
        "6": ("###", "#..", "###", "#.#", "###"), "7": ("###", "..#", "..#", ".#.", ".#."), "8": ("###", "#.#", "###", "#.#", "###"),
        "9": ("###", "#.#", "###", "..#", "###"), "-": ("...", "...", "###", "...", "..."), "+": ("...", ".#.", "###", ".#.", "..."),
        "%": ("#.#", "..#", ".#.", "#..", "#.#")}


NUM = {"0": [".####.", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##", ".####."],
       "1": ["..##..", ".###..", "..##..", "..##..", "..##..", "..##..", "..##..", "..##..", "..##..", ".####."],
       "2": [".####.", "##..##", "....##", "....##", "...##.", "..##..", ".##...", "##....", "##....", "######"],
       "3": [".####.", "##..##", "....##", "....##", "..###.", "....##", "....##", "....##", "##..##", ".####."],
       "4": ["...##.", "..###.", "..###.", ".####.", ".#.##.", "##.##.", "######", "...##.", "...##.", "...##."]}


def glyph(p, g, x, y, c):
    for j, row in enumerate(g):
        for i, q in enumerate(row):
            if q == "#":
                p.r(x + i, y + j, 1, 1, c, True)


def board(p):
    """这一屏的主角。一整座翻牌柜从站台顶到雨棚：柜身近黑，亮的只有字。七行对七家公司。"""
    x, w = 392, 86
    p.r(x, 13, w, 195, P[2])
    p.r(x, 13, 1, 195, P[7]); p.r(x + 1, 13, 3, 195, P[4]); p.r(x + 4, 13, 1, 195, P[1])
    p.r(x + w - 4, 13, 1, 195, P[1]); p.r(x + w - 3, 13, 3, 195, P[3])
    p.r(x + 5, 13, w - 9, 18, P[1])
    for k in range(5):
        p.r(x + 9, 17 + k * 3, w - 18, 1, P[3])                      # 散热百叶
    # 牌面凹进去：上沿和左沿在影子里，下沿接光
    p.r(x + 5, 33, w - 9, 124, P[0])
    p.r(x + 5, 31, w - 9, 2, P[4]); p.r(x + 5, 31, w - 9, 1, P[7])
    p.r(x + 5, 157, w - 9, 1, P[9]); p.r(x + 5, 158, w - 9, 2, P[4])
    bx = x + 7
    # KAKA：四片大翻牌
    for i, ch in enumerate("KAKA"):
        cx = bx + i * 18
        p.r(cx, 36, 17, 25, A[5], True)
        p.r(cx, 36, 17, 12, A[6], True)
        glyph(p, BIG[ch], cx + 5, 42, A[0])
        p.r(cx, 48, 17, 1, A[3], True)
        p.r(cx, 60, 17, 1, (22, 14, 16), True)
        p.r(cx, 47, 1, 3, A[4], True); p.r(cx + 16, 47, 1, 3, A[4], True)
    vals = [("1", "-04", 3), ("2", "+04", 6), ("3", "+02", 5), ("4", "-03", 2), ("5", "+03", 6), ("6", "-02", 4), ("7", "000", 4)]
    for j, (n, v, bar) in enumerate(vals):
        y = 65 + j * 10
        p.r(bx, y, 71, 9, P[2])
        p.r(bx, y, 71, 1, P[3])
        p.r(bx, y + 8, 71, 1, P[1])
        up, zero = v[0] == "+", v == "000"
        c = A[6] if up else (A[4] if zero else (176, 84, 56))
        glyph(p, TINY[n], bx + 3, y + 2, A[5])
        # 公司名在这个距离读不出来：一段长短不一的实条
        ln = (22, 27, 19, 24, 15, 29, 18)[j]
        p.r(bx + 10, y + 3, ln, 3, A[3], True)
        p.r(bx + 10, y + 3, ln, 1, A[4], True)
        for k, ch in enumerate(v):
            glyph(p, TINY[ch], bx + 50 + k * 5, y + 2, c)
    # 走势窗：Godot 在这里画五根跳动的柱子（x 429..447，底 148）
    p.r(bx, 137, 71, 17, (20, 13, 15), True)
    p.r(bx, 149, 71, 1, A[2], True)
    for k, h in enumerate((3, 5, 4, 6, 5, 7)):
        p.r(bx + 3 + k * 4, 149 - h, 2, h, A[2], True)
    for k, h in enumerate((8, 6, 9, 7, 10)):
        p.r(bx + 51 + k * 4, 149 - h, 2, h, A[2 + (k == 4)], True)
    # 柜子下半截：检修门、铆钉、踢脚
    p.r(x + 8, 164, w - 16, 36, P[3]); p.r(x + 8, 164, w - 16, 1, P[5]); p.r(x + 8, 199, w - 16, 1, P[0])
    p.r(x + 42, 164, 1, 36, P[1]); p.r(x + 43, 164, 1, 36, P[5])
    p.r(x + 36, 178, 3, 6, P[6]); p.r(x + 36, 184, 3, 1, P[0])
    p.r(x - 3, 202, w + 5, 6, P[2]); p.r(x - 3, 202, w + 5, 1, P[6])


def central_stage():
    p = Art(480)
    rng = np.random.default_rng(12)
    canopy(p, 0, 480, P)
    track(p, 480, P)
    plinth(p, 354, 480, 180, P, 32)
    p.stains(rng, 356, 184, 40, 22, 9)
    walk(p, 0, 480, P)
    # 轨道尽头的挡车器
    p.r(356, 188, 6, 22, P[3]); p.r(356, 188, 6, 1, P[7]); p.r(352, 191, 6, 6, P[5]); p.r(352, 191, 6, 1, P[8])
    sign(p, 70, 41, 144, 27, P, (88, 194), num="02")
    board(p)
    lamp(p, 311, 14, 64, P, (A[6], A[5]))
    # 出站口的光从楼梯底下淌出来一小片
    p.shade(p.pm([(60, 209), (92, 209), (106, 219), (54, 219)]), 2, KW)
    # 灯：门前那盏照出一块梯形，行情板把脚下照成一条；都只抬档，硬边
    p.shade(p.pm([(268, 209), (356, 209), (366, 219), (258, 219)]), 2, KW)
    p.shade(p.pm([(286, 209), (338, 209), (344, 219), (280, 219)]), 2, KW)
    p.shade(p.pm([(394, 208), (476, 208), (480, 219), (376, 219)]), 3, KW)
    p.shade(p.pm([(408, 208), (462, 208), (470, 219), (398, 219)]), 2, KW)
    p.shade(p.box(376, 180, 16, 28), 1, KW)
    p.save("central/stage")


def stairway(p):
    """出站口：靠在左边柱子后面的楼梯间，口朝右，往左上走出画面。斜顶和台阶平行，光从上头那座金楼漏下来。
    最亮的只有左上角一小块，比车门暗两档；越往下越沉，到口上只剩台阶边的一道。"""
    top = lambda x: 124 - (66 - x) * 3 // 4            # 斜顶的底面
    # 里墙：中间一条顺着楼梯斜下去的亮面，边和光柱平行；一根壁柱分成两间，外头那间沉一档
    for x in range(0, 66):
        for y in range(top(x), 208):
            d = y - x * 1.1
            k = (2 if 84 < d < 156 else 1) + (x < 38)
            p.r(x, y, 1, 1, [P[2], P[3], A[0], A[1]][k])
    p.r(38, top(38), 5, 208 - top(38), A[0]); p.r(38, top(38), 1, 208 - top(38), A[2]); p.r(43, top(43), 2, 208 - top(43), P[1])
    for x0, y0, n in ((28, 122, 10), (4, 134, 9), (48, 150, 11)):      # 几道砖缝，只露几处
        p.shade(p.box(x0, y0, n, 1), -1, KW)
    # 台阶：九级，踏面接光，立面背光；下面是实心的墩子
    for i in range(9):
        x1, y = 72 - i * 8, 212 - i * 6
        p.r(0, y, x1, FLOOR - y, P[4 if i < 3 else 5])
        c = A[2] if i < 3 else A[3] if i < 7 else A[4]
        p.r(max(0, x1 - 9), y, 9, 1, c)
        p.r(max(0, x1 - 9), y + 1, 9, 1, P[8])
        p.r(x1 - 1, y + 1, 1, 5, P[2])
    # 墩子侧面：斜着一道梁，梁下面沉下去
    p.poly([(0, 176), (54, 217), (0, 217)], P[3])
    p.line(0, 175, 55, 217, P[7])
    p.poly([(0, 192), (32, 217), (0, 217)], P[2])
    p.r(0, FLOOR - 2, 72, 2, P[1])
    # 斜顶：一块厚板，上沿受站台的光，底面被里头照亮一道
    for x in range(0, 74):
        y = top(x)
        p.r(x, y - 9, 1, 9, P[3]); p.r(x, y - 9, 1, 1, P[8]); p.r(x, y - 8, 1, 2, P[5])
        p.r(x, y - 1, 1, 1, A[3] if x < 24 else A[2] if x < 48 else P[6])
    # 口上的柱子和扶手
    p.r(68, 126, 5, FLOOR - 126, P[3]); p.r(68, 126, 1, FLOOR - 126, A[2]); p.r(72, 126, 1, FLOOR - 126, P[5]); p.r(66, FLOOR - 4, 9, 4, P[4]); p.r(66, FLOOR - 4, 9, 1, P[8])
    for x in (60, 36, 4):
        y = 184 - (60 - x) * 3 // 4
        p.r(x, y, 2, 26, P[2]); p.r(x, y, 1, 26, P[6])
    for x in range(0, 66):
        y = 184 - (60 - min(x, 61)) * 3 // 4
        p.r(x, y, 1, 1, A[4] if x < 34 else A[3]); p.r(x, y + 1, 1, 2, P[3])


def central_near():
    """车前面、主角后面：出站的楼梯间，站台柱。"""
    p = Art(480)
    stairway(p)
    post(p, 14, P)
    post(p, 362, P)
    p.shade(p.box(371, 40, 4, 170), 3, KW)
    p.save("central/near")


def rail(p, x0, x1, y, R, step=30, h=270):
    """最近的一道栏杆：两根圆管，立柱比横杆亮。只露上半截。"""
    n = max(1, round((x1 - x0 - 4) / step))
    p.r(x0, y + 15, x1 - x0, 3, R[1]); p.r(x0, y + 15, x1 - x0, 1, R[6])
    for x in [x0 + round((x1 - x0 - 4) * i / n) for i in range(n + 1)]:
        p.r(x, y + 4, 4, h - y, R[1]); p.r(x, y + 4, 1, h - y, R[4]); p.r(x + 3, y + 4, 1, h - y, R[0])
    p.r(x0, y, x1 - x0, 4, R[2]); p.r(x0 + 1, y, x1 - x0 - 2, 1, R[9]); p.r(x0, y + 3, x1 - x0, 1, R[0])


def gate(p, x, y, R, eye, arm=0):
    """最近处的验票闸机：斜台面接光，正面按一道斜边分成亮暗两块，侧边圆角；arm = 右边伸出去几格挡臂。"""
    for k in range(270 - y):                                  # 机身：上窄下宽，两肩是圆的
        ins = max(0, 4 - k) if k < 4 else 0
        p.r(x + ins, y + k, 34 - 2 * ins, 1, R[2])
    p.poly([(x + 4, y + 1), (x + 30, y + 1), (x + 33, y + 8), (x + 1, y + 8)], R[4])
    p.r(x + 4, y, 26, 1, R[9]); p.r(x + 1, y + 8, 32, 1, R[6]); p.r(x + 1, y + 9, 32, 1, R[0])
    p.poly([(x + 2, y + 10), (x + 19, y + 10), (x + 9, 270), (x + 2, 270)], R[3])
    p.r(x, y + 6, 1, 270 - y, R[5]); p.r(x + 30, y + 10, 4, 270 - y, R[1])
    p.poly([(x + 11, y + 3), (x + 22, y + 3), (x + 23, y + 6), (x + 10, y + 6)], R[0]); p.r(x + 12, y + 4, 10, 1, eye, True)
    p.r(x + 8, y + 15, 16, 2, R[0]); p.r(x + 8, y + 17, 16, 1, R[5])
    p.r(x + 11, y + 23, 10, 12, R[1]); p.r(x + 11, y + 23, 10, 1, R[0]); p.r(x + 20, y + 24, 1, 11, R[4])
    if arm:                                                   # 挡臂：从转轴里平着伸出来，另一头插进对面那台的承口，两头都有着落
        c = x + 34; e = c + arm
        p.r(c, y + 14, 5, 9, R[4]); p.r(c, y + 14, 5, 1, R[8]); p.r(c + 4, y + 15, 1, 8, R[1])
        p.r(c + 5, y + 16, arm - 5, 4, R[4]); p.r(c + 5, y + 16, arm - 5, 1, R[8]); p.r(c + 5, y + 19, arm - 5, 1, R[1])
        p.r(e - 3, y + 14, 3, 8, R[3]); p.r(e - 3, y + 14, 3, 1, R[7]); p.r(e - 3, y + 21, 3, 1, R[0])


def horns(p, x, R):
    """头顶最近处的一对喇叭，吊在一根管子上，一只朝左一只朝右。口沿接一点光。"""
    p.r(x - 1, 0, 5, 12, R[1]); p.r(x - 1, 0, 1, 12, R[5])
    p.r(x - 7, 11, 17, 6, R[2]); p.r(x - 7, 11, 17, 1, R[7]); p.r(x - 7, 16, 17, 1, R[0])
    for s, n in ((-1, 26), (1, 22)):
        for k in range(n):
            h = 5 + int((k / n) ** 1.7 * 21)
            u = x + 1 + s * (7 + k) - (s < 0)
            v = 14 - h // 2 + k // 6
            p.r(u, v, 1, h, R[2]); p.r(u, v, 1, max(1, h // 4), R[4]); p.r(u, v + h - h // 3, 1, h // 3, R[1])
        u = x + 1 + s * (7 + n) - (s < 0)
        p.r(u, 14 - 13 + n // 6 - 1, 2, 28, R[3]); p.r(u, 14 - 13 + n // 6 - 1, 1, 28, R[8] if s < 0 else R[5]); p.r(u, 2, 2, 1, R[9])


def cowls(p, xs, R):
    """头顶最近处几盏没开的大灯罩，高低不一。"""
    for x, y, w in xs:
        p.r(x - 1, 0, 3, y, R[1]); p.r(x - 1, 0, 1, y, R[4])
        p.r(x - 4, y - 5, 9, 5, R[2]); p.r(x - 4, y - 5, 9, 1, R[6])
        for k in range(9):
            h = 5 + int((w / 2 - 5) * (k / 8) ** 0.6)
            p.r(x - h, y + k, 2 * h + 1, 1, R[2]); p.r(x - h, y + k, max(2, h // 2), 1, R[4]); p.r(x + h // 2, y + k, h - h // 2 + 1, 1, R[1])
        h = w // 2
        p.r(x - h - 1, y + 9, 2 * h + 3, 2, R[1]); p.r(x - h - 1, y + 9, h + 4, 1, R[8]); p.r(x + 3, y + 9, h - 2, 1, R[4])


def slab(p, x, y, w, R, r=3):
    """前景的一件硬东西：近黑，比水面实；朝上的边一道亮，左上角圆过去，右半边再沉一档。一直画到画面底下。"""
    for k in range(270 - y):
        i = max(0, r - k)
        p.r(x + i, y + k, w - 2 * i, 1, R[0])
    p.r(x + r, y, w - 2 * r, 1, R[10]); p.r(x + r - 1, y + 1, w - 2 * r + 2, 1, R[4])
    for k in range(1, r):
        p.r(x + r - k, y + k, 1, 1, R[9])
    p.r(x, y + r, 1, 270 - y - r, R[4])


def trunks(p, x, y, R, flip=False):
    """推车上摞着的行李：底下一只大皮箱，上头一只小的，再上头一只圆帽盒。"""
    s = -1 if flip else 1
    at = lambda a, w: x + a if s > 0 else x - a - w
    # 帽盒
    a = at(8, 34)
    slab(p, a, y, 34, R, 2); p.r(a - 1, y + 5, 36, 1, R[5]); p.r(a + 15, y - 4, 1, 4, R[6]); p.r(a + 19, y - 4, 1, 4, R[6]); p.r(a + 15, y - 5, 5, 1, R[8])
    # 小箱子
    a = at(2, 58)
    slab(p, a, y + 14, 58, R, 3); p.r(a + 21, y + 11, 16, 1, R[7]); p.r(a + 21, y + 12, 1, 2, R[5]); p.r(a + 36, y + 12, 1, 2, R[5])
    for u in (10, 44):
        p.r(a + u, y + 15, 4, 16, R[1]); p.r(a + u, y + 15, 1, 16, R[4]); p.r(a + u, y + 19, 4, 2, A[2], True)
    # 大箱子
    a = at(-6, 82)
    slab(p, a, y + 31, 82, R, 4); p.r(a + 4, y + 38, 74, 1, R[3])
    for u in (14, 62):
        p.r(a + u, y + 32, 5, 30, R[1]); p.r(a + u, y + 32, 1, 30, R[5])
    p.r(a + 38, y + 36, 7, 5, R[2]); p.r(a + 38, y + 36, 7, 1, A[4], True)


def bollard(p, x, y, R):
    """一根粗短的隔离墩，顶上一圈反光带。"""
    slab(p, x, y, 26, R, 5); p.r(x, y + 12, 26, 5, R[2]); p.r(x, y + 12, 17, 5, R[5]); p.r(x, y + 12, 10, 1, R[9])


def briefcase(p, x, y, R):
    """靠着栏杆放下的公文包，盖子压着包身，一颗铜扣。"""
    p.poly([(x + 1, y), (x + 41, y + 1), (x + 44, 270), (x - 2, 270)], R[2])
    p.poly([(x + 1, y), (x + 41, y + 1), (x + 37, y + 11), (x + 5, y + 10)], R[4])
    p.r(x + 1, y, 40, 1, R[8]); p.line(x + 5, y + 11, x + 37, y + 12, R[0])
    p.poly([(x + 28, y + 13), (x + 42, y + 13), (x + 44, 270), (x + 24, 270)], R[1])
    p.r(x + 14, y - 5, 14, 2, R[3]); p.r(x + 14, y - 5, 14, 1, R[7]); p.r(x + 13, y - 4, 2, 5, R[3]); p.r(x + 27, y - 4, 2, 5, R[2])
    p.r(x + 19, y + 8, 5, 6, R[5]); p.r(x + 19, y + 8, 5, 1, A[5], True); p.r(x + 20, y + 10, 3, 1, A[3], True)


def umbrella(p, x, y, R):
    """有人挂在栏杆上忘了拿的伞。"""
    p.r(x, y - 5, 7, 2, R[3]); p.r(x, y - 5, 7, 1, R[8]); p.r(x, y - 4, 2, 5, R[3]); p.r(x + 5, y - 4, 2, 9, R[3]); p.r(x + 5, y - 4, 1, 9, R[7])
    p.poly([(x + 2, y + 5), (x + 9, y + 5), (x + 13, y + 14), (x + 11, 270), (x + 1, 270), (x - 1, y + 14)], R[1])
    p.line(x + 2, y + 5, x - 1, y + 14, R[6]); p.line(x + 5, y + 6, x + 4, 269, R[4]); p.line(x + 8, y + 6, x + 9, 269, R[0])


def central_front():
    p = Art(480)
    cowls(p, ((22, 15, 40), (238, 6, 30)), P)
    gate(p, 8, 238, P, A[5], 24); gate(p, 68, 238, P, (176, 84, 56))
    rail(p, 384, 490, 244, P, 34)
    briefcase(p, 436, 243, P)
    trunks(p, 356, 224, P)
    p.save("central/front")


# ---------------------------------------------------------------- 探监区的窗外

def cells(lay, rng, x, w, top, L, lit):
    """监楼：一层一道外廊，一格一扇竖条窗，每扇中间一根铁条。和城里的鸽子笼一个算法，窗更小、墙更多。"""
    m = ca.mat(L, 0.006, 255); g = ca.mat(L - 0.1, 0.006, 255, dL=0.025)
    H = lay.a.shape[0]
    lay.rect(x, top, x + w, H, m[3])
    lay.rect(x - 2, top, x + w + 2, top + 3, m[2]); lay.rect(x - 2, top, x + w + 2, top + 1, m[6])
    for f, y in enumerate(range(top + 8, 190, 17)):
        for k in range((w - 8) // 12):
            u = x + 5 + k * 12
            on = (f, k) in lit
            lay.rect(u, y, u + 6, y + 9, ca.LIT_DIM if on else g[1], em=on)
            lay.rect(u + 2, y, u + 3, y + 9, m[2]); lay.rect(u + 5, y, u + 6, y + 9, m[2])
            if not on:
                lay.rect(u, y, u + 6, y + 1, g[0])
        lay.rect(x, y + 12, x + w, y + 13, m[5]); lay.rect(x, y + 13, x + w, y + 14, m[4]); lay.rect(x, y + 14, x + w, y + 15, m[1])
    for _ in range(w // 3):
        u, v, n = int(rng.integers(x + 1, x + w - 1)), int(rng.integers(top + 4, 170)), int(rng.integers(5, 26))
        for yy in range(v, v + n):
            if tuple(lay.a[yy, u, :3]) in (tuple(m[3]), tuple(m[4]), tuple(m[5])):
                lay.put(u, yy, m[2])
    lay.rect(x, top, x + 1, H, m[4]); lay.rect(x + w - 1, top, x + w, H, m[1])


TOWER = 537


def yard():
    rng = np.random.default_rng(8)
    lay = ca.Layer(960, 310)
    cells(lay, rng, 34, 174, 52, 0.19, {(2, 3), (4, 9)})
    cells(lay, rng, 250, 150, 84, 0.2, {(1, 7)})
    cells(lay, rng, 640, 150, 72, 0.2, {(2, 2), (3, 8)})
    cells(lay, rng, 826, 140, 44, 0.19, {(1, 4)})
    m = ca.mat(0.17, 0.006, 255)
    # 岗楼：筒身按圆柱分面，上面一圈挑台、一间亮着的小屋、一顶铁檐
    t, y0 = TOWER, DY
    for k in range(28):
        lay.rect(t - 14 + k, y0 + 88, t - 13 + k, 200, m[(5, 6, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 1, 1)[k // 2]])
    for y in range(y0 + 106, 196, 16):
        lay.rect(t - 14, y, t + 14, y + 1, m[2])
    for k in range(6):
        lay.rect(t - 15 - k * 3, y0 + 92 - k, t + 15 + k * 3, y0 + 93 - k, m[1])
    lay.rect(t - 34, y0 + 83, t + 34, y0 + 87, m[2]); lay.rect(t - 34, y0 + 83, t + 34, y0 + 84, m[6])
    lay.rect(t - 33, y0 + 73, t + 33, y0 + 74, m[5])
    for x in range(t - 33, t + 34, 11):
        lay.rect(x, y0 + 74, x + 1, y0 + 83, m[4])
    lay.rect(t - 24, y0 + 56, t + 24, y0 + 83, m[2]); lay.rect(t - 24, y0 + 56, t - 23, y0 + 83, m[5])
    for k in range(5):
        lay.rect(t - 21 + k * 9, y0 + 60, t - 14 + k * 9, y0 + 71, ca.lch(0.62, 0.02, 205), em=True)
    lay.rect(t - 21, y0 + 60, t + 24, y0 + 62, ca.lch(0.36, 0.014, 210), em=True)
    lay.rect(t + 2, y0 + 63, t + 6, y0 + 71, m[1]); lay.rect(t + 1, y0 + 65, t + 7, y0 + 71, m[1])      # 里面坐着一个人
    lay.rect(t - 30, y0 + 52, t + 30, y0 + 56, m[1]); lay.rect(t - 30, y0 + 52, t + 30, y0 + 53, m[5])
    lay.rect(t - 18, y0 + 48, t + 18, y0 + 52, m[2]); lay.rect(t - 18, y0 + 48, t + 18, y0 + 49, m[4])
    lay.rect(t + 9, y0 + 24, t + 10, y0 + 48, m[2]); lay.rect(t + 6, y0 + 32, t + 13, y0 + 33, m[2])
    # 围墙和墙前那条放风的路：里面的人就在这条路上走
    lay.rect(0, y0 + 118, 960, y0 + 142, m[3])
    lay.rect(0, y0 + 118, 960, y0 + 119, m[6]); lay.rect(0, y0 + 119, 960, y0 + 121, m[1])
    for x in range(0, 960, 32):
        lay.rect(x, y0 + 121, x + 1, y0 + 142, m[2]); lay.rect(x + 1, y0 + 121, x + 2, y0 + 142, m[4])
    ca.deck(lay, y0 + 146, 0.2, post=960, surf=3, fascia=4)
    lay.rect(0, y0 + 156, 960, 310, m[0])
    lay.yr[:] = np.arange(310)[:, None]
    ca.finish(lay, 0.16, 176, 214, 0.85, glow_air=0.42, em_air=0.1, top=(118, 36, 0.8), smooth=True, air_steps=12)
    crop(lay).save("visit/yard")


def fence():
    """窗外最近的一道铁丝网：立柱顶上往里弯，三道刺线，下面几道拉直的钢丝。"""
    p = Art(1200)
    for y in (126, 139, 152):
        p.r(0, y, 1200, 1, K[3])
    for x in range(26, 1200, 74):
        p.r(x, 116, 2, 90, K[2]); p.r(x, 116, 1, 90, K[5])
        for k in range(9):
            p.r(x - k, 116 - k, 2, 1, K[3])
    for k in range(3):
        p.r(0, 108 + k * 4, 1200, 1, K[4])
    p.r(0, 164, 1200, 106, K[1]); p.r(0, 164, 1200, 1, K[5])
    p.save("visit/fence")


# ---------------------------------------------------------------- 探监区的厅

def pier(p, x, w, R=K, foot=208):
    """混凝土墩子：正面三块面，左边接光，右边进影子；柱脚一圈踢脚。"""
    p.r(x, 12, w, foot - 12, R[4])
    p.r(x, 12, 2, foot - 12, R[6]); p.r(x + 2, 12, max(2, w // 5), foot - 12, R[5])
    p.r(x + w - w // 3, 12, w // 3, foot - 12, R[3]); p.r(x + w - 2, 12, 2, foot - 12, R[1])
    p.shade(p.box(x, 12, w, 22), -1); p.shade(p.box(x, 12, w, 9), -1)
    for y in (66, 122):
        p.r(x, y, w, 1, R[2]); p.r(x, y + 1, w, 1, R[6])
    p.r(x - 2, foot - 14, w + 4, 14, R[3]); p.r(x - 2, foot - 14, w + 4, 1, R[6]); p.r(x + w - 2, foot - 13, 4, 13, R[1])


def office_window(p, rng):
    x0, x1, y0, y1 = 424, 610, 84, 153
    # 屋里：一整面墙的案卷抽屉，灯在左边，越远越暗
    p.r(x0, y0, x1 - x0, y1 - y0, A[0])
    for j, y in enumerate(range(y0 + 1, y1, 11)):
        for i, x in enumerate(range(x0 + 1, x1 - 8, 15)):
            p.r(x, y, 14, 10, A[1]); p.r(x, y, 14, 1, A[2]); p.r(x, y + 9, 14, 1, A[0])
            p.r(x + 5, y + 4, 4, 2, A[2]); p.r(x + 5, y + 6, 4, 1, A[0])
            if (i * 7 + j * 5) % 11 == 0:                       # 没推到底的抽屉，露一截纸
                p.r(x + 1, y - 2, 12, 3, A[3]); p.r(x + 1, y - 2, 12, 1, A[4]); p.r(x, y + 1, 14, 1, A[3])
    p.shade(p.pm([(463, 96), (479, 96), (508, 153), (434, 153)]), 1)
    p.shade(p.pm([(466, 98), (476, 98), (492, 153), (450, 153)]), 1)
    p.r(467, y0 + 3, 8, 2, KW[1]); p.r(470, y0 + 3, 2, 9, KW[1]); p.r(470, y0 + 5, 1, 7, KW[7])      # 灯吊在窗框底下：一块座、一根杆，在抽屉前面看得清
    p.r(467, 91, 8, 1, KW[7]); p.r(465, 92, 12, 2, KW[2]); p.r(465, 92, 12, 1, KW[5]); p.r(462, 94, 18, 1, KW[1]); p.r(463, 95, 16, 2, A[6], True)
    p.r(x0, y0, x1 - x0, 3, KW[1]); p.r(467, y0 + 2, 8, 1, KW[7])
    for x, n, w in ((432, 5, 22), (583, 7, 20)):                # 台面上两摞案卷
        for k in range(n):
            dx = (0, 1, -1, 2, 0, -1, 1)[k]
            p.r(x + dx, y1 - 3 - k * 3, w, 3, A[(3, 4, 3, 2, 4, 3, 2)[k]]); p.r(x + dx, y1 - 3 - k * 3, w, 1, A[(4, 5, 4, 3, 5, 4, 3)[k]])
    # 铁栅：只有登记员面前那一段是开的
    for x in list(range(x0 + 8, 498, 11)) + list(range(582, x1, 11)):
        p.r(x, y0, 2, y1 - y0, KW[2]); p.r(x, y0, 1, y1 - y0, KW[7])
    p.r(x0, 108, 72, 2, KW[2]); p.r(x0, 108, 72, 1, KW[7]); p.r(580, 108, 30, 2, KW[2]); p.r(580, 108, 30, 1, KW[7])
    p.r(496, y0, 3, y1 - y0, KW[3]); p.r(496, y0, 1, y1 - y0, KW[8]); p.r(579, y0, 3, y1 - y0, KW[3]); p.r(579, y0, 1, y1 - y0, KW[8])
    # 窗框：四边都有厚度，下沿是台面
    p.r(x0 - 6, y0 - 6, x1 - x0 + 12, 6, K[3]); p.r(x0 - 6, y0 - 6, x1 - x0 + 12, 1, K[7])
    p.r(x0 - 6, y0, 6, 70, K[4]); p.r(x0 - 6, y0, 1, 70, K[6]); p.r(x0 - 1, y0, 1, 70, KW[8])
    p.r(x1, y0, 6, 70, K[3]); p.r(x1, y0, 1, 70, KW[7]); p.r(x1 + 5, y0, 1, 70, K[1])
    p.r(x0 - 10, y1, x1 - x0 + 20, 5, KW[7]); p.r(x0 - 10, y1, x1 - x0 + 20, 1, A[5]); p.r(x0 - 10, y1 + 1, x1 - x0 + 20, 1, A[3]); p.r(x0 - 10, y1 + 5, x1 - x0 + 20, 2, K[0])
    # 台面下：四块压筋钢板，钉在一整块底板上，底下一道踢脚落地
    p.r(416, 158, 202, 50, K[2]); p.r(416, 158, 202, 3, K[0]); p.r(416, 202, 202, 6, K[3]); p.r(416, 202, 202, 1, K[6]); p.r(416, 206, 202, 2, K[1])
    for k in range(4):
        x = 420 + k * 49
        p.r(x, 162, 47, 40, K[4]); p.r(x, 162, 47, 1, K[7]); p.r(x, 162, 1, 40, K[6]); p.r(x + 46, 162, 1, 40, K[2]); p.r(x, 201, 47, 1, K[1])
        p.r(x + 5, 168, 37, 28, K[3]); p.r(x + 5, 168, 37, 1, K[1]); p.r(x + 5, 195, 37, 1, K[6])
    warm = [(x, 174 - round(abs(x - 471) / 12)) for x in range(414, 621)]      # 灯底下那块暖光：灯的正下方最低，往两边每十来格收上去一级
    p.shade(p.pm([(414, 160)] + warm + [(620, 160)]), 1, KW)
    p.stains(rng, 420, 163, 194, 38, 26)
    p.r(500, 158, 30, 3, K[1]); p.r(500, 160, 30, 1, KW[9])       # 递东西的槽


def ticket(p):
    x, y = 673, 146
    p.r(x, y, 26, 63, K[3]); p.r(x, y, 26, 1, K[8]); p.r(x, y + 1, 2, 62, K[5]); p.r(x + 22, y + 1, 4, 62, K[1])
    p.r(x + 4, y + 6, 16, 14, K[0]); p.r(x + 5, y + 7, 14, 12, ca.lch(0.6, 0.02, 205), True)
    p.r(x + 5, y + 17, 14, 2, ca.lch(0.48, 0.02, 205), True)
    glyph(p, TINY["0"], x + 8, y + 10, K[2]); glyph(p, TINY["3"], x + 13, y + 10, K[2])
    p.r(x + 5, y + 26, 14, 3, K[0]); p.r(x + 5, y + 29, 14, 1, K[7])
    p.poly([(x + 9, y + 28), (x + 15, y + 28), (x + 16, y + 36), (x + 10, y + 37)], K[15]); p.r(x + 11, y + 31, 4, 1, K[9])
    p.r(x + 4, y + 42, 16, 15, K[2]); p.r(x + 4, y + 42, 16, 1, K[5])
    p.r(x - 2, y + 59, 30, 4, K[2]); p.r(x - 2, y + 59, 30, 1, K[6])


def big_window(p, rng):
    x0, x1, y0, y1 = 712, 940, 32, 164
    p.r(x0 - 8, y0 - 6, x1 - x0 + 16, y1 - y0 + 6, K[2]); p.r(x0 - 8, y0 - 6, x1 - x0 + 16, 1, K[5])
    p.r(x0 - 8, y0 - 5, 2, y1 - y0 + 5, K[4]); p.r(x1 + 6, y0 - 5, 2, y1 - y0 + 5, K[1])
    p.cut(x0, y0, x1 - x0, y1 - y0)
    p.r(x0 - 1, y0, 1, y1 - y0, K[8]); p.r(x1, y0, 1, y1 - y0, K[7])
    for k in range(1, 3):
        x = x0 + k * 76
        p.r(x - 3, y0, 6, y1 - y0, K[2]); p.r(x - 3, y0, 1, y1 - y0, K[8]); p.r(x - 2, y0, 1, y1 - y0, K[4]); p.r(x + 2, y0, 1, y1 - y0, K[6])
    for y in (50, 134):
        p.r(x0, y, x1 - x0, 3, K[2]); p.r(x0, y, x1 - x0, 1, K[7]); p.r(x0, y + 2, x1 - x0, 1, K[1])
    for x, y, n in ((766, 60, 26), (774, 60, 15), (928, 66, 34), (936, 74, 14)):       # 玻璃上斜着的反光，和车窗一样
        for k in range(n):
            p.r(x - k, y + k, 2, 1, K[11])
    # 窗台：厚，挑出来，底下一道影子和一排暖气片
    p.r(x0 - 12, y1, x1 - x0 + 24, 6, K[5]); p.r(x0 - 12, y1, x1 - x0 + 24, 1, K[11]); p.r(x0 - 12, y1 + 1, x1 - x0 + 24, 1, K[8]); p.r(x0 - 12, y1 + 6, x1 - x0 + 24, 3, K[1])
    p.stains(rng, x0, y1 + 9, x1 - x0, 30, 22)
    for x in range(722, 782, 7):
        p.r(x, 177, 5, 26, K[4]); p.r(x, 177, 2, 26, K[7]); p.r(x, 176, 4, 1, K[8]); p.r(x + 5, 178, 2, 24, K[1])
    for x in (723, 772): p.r(x, 203, 4, 5, K[3]); p.r(x, 203, 1, 5, K[6]); p.r(x - 1, 206, 6, 2, K[4])
    p.r(720, 198, 61, 2, K[5]); p.r(714, 198, 6, 2, K[5]); p.r(714, 198, 2, 10, K[5]); p.r(713, 206, 4, 2, K[4])


def bench(p):
    p.shade(p.box(788, 157, 118, 22), -2)                       # 靠背后头的墙和窗台沉下去，横条之间不露亮边
    for y in (157, 163, 169):
        p.r(788, y, 118, 4, K[5]); p.r(788, y, 118, 1, K[9]); p.r(788, y + 3, 118, 1, K[2])
    for x in (792, 844, 898):
        p.r(x, 156, 4, 24, K[2]); p.r(x, 156, 1, 24, K[6])
        p.r(x, 183, 4, 26, K[2]); p.r(x, 183, 1, 26, K[6]); p.r(x - 2, 207, 8, 2, K[2]); p.r(x - 2, 207, 8, 1, K[6])
    p.r(786, 179, 122, 5, K[4]); p.r(786, 179, 122, 1, K[11]); p.r(786, 180, 122, 1, K[7]); p.r(786, 183, 122, 1, K[1])
    p.r(790, 184, 114, 3, K[1])


FLOWER = [".cb..", "cbcb.", "bcbba", "abbaa", ".aa.."], [".ccb.", "cbbcb", "bcbba", ".baaa", "..a.."]


def bouquet(p):
    """纸花，横搁在长椅上：一张卷起来的牛皮纸，几朵褪了色的粉。这一屏里只有它有一点红。"""
    q = {"a": (104, 62, 66), "b": (150, 94, 92), "c": (190, 138, 126)}
    p.poly([(847, 170), (862, 167), (886, 174), (886, 178), (849, 178)], K[11])         # 纸筒：上面接窗光，下面压暗
    p.poly([(847, 170), (862, 167), (886, 174), (864, 173), (850, 175)], K[16])
    p.poly([(847, 170), (856, 168), (853, 173), (849, 178)], K[13]); p.r(849, 178, 37, 1, K[4])
    p.r(868, 169, 2, 10, q["a"]); p.r(868, 169, 1, 9, q["b"]); p.r(870, 178, 5, 1, q["a"])
    for y in (175, 177):
        p.r(886, y, 6, 1, K[7])
    for x, y in ((842, 165), (839, 176), (832, 173)):                                    # 叶子
        p.r(x, y, 5, 2, (58, 70, 66)); p.r(x + 1, y, 3, 1, (84, 98, 90))
    for i, (x, y) in enumerate(((835, 174), (843, 173), (830, 169), (844, 166), (837, 167))):
        for j, row in enumerate(FLOWER[i % 2]):
            for k, ch in enumerate(row):
                if ch != ".":
                    p.r(x + k, y + j, 1, 1, q[ch])


def booth(p, i, rng):
    x = 966 + i * 130
    c = x + 65
    on = i == 2
    # 隔间：两片厚隔板，中间凹进去一面平墙
    p.r(x, 52, 130, 156, K[4])
    p.r(x + 9, 58, 112, 150, K[4 + 3 * on]); p.r(x + 9, 150, 112, 58, K[3 + 2 * on])
    p.r(x + 9, 58, 112, 3, K[0])
    p.r(x, 52, 9, 156, K[4]); p.r(x, 52, 1, 156, K[7]); p.r(x + 8, 60, 1, 148, K[1])
    p.r(x + 121, 52, 9, 156, K[3]); p.r(x + 121, 60, 1, 148, K[6]); p.r(x + 129, 52, 1, 156, K[1])
    p.r(x, 50, 130, 3, K[4]); p.r(x, 50, 130, 1, K[8])
    # 号码：直接漆在墙上，大，旧
    d = K[18] if on else K[9]
    glyph(p, NUM["0"], c - 7, 66, d); glyph(p, NUM["123"[i]], c + 1, 66, d)
    p.r(c + 28, 60, 10, 7, K[1]); p.r(c + 28, 60, 10, 1, K[6]); p.r(c + 29, 62, 5, 4, K[0])     # 右上角的留言灯座
    # 灯管
    p.r(c - 34, 80, 68, 3, K[1]); p.r(c - 34, 80, 68, 1, K[5])
    p.r(c - 30, 83, 60, 1, ca.lch(0.88, 0.02, 205) if on else K[7], on); p.r(c - 29, 84, 58, 1, ca.lch(0.72, 0.02, 205) if on else K[4], on)
    # 玻璃：对面是一样的隔间、一样的凳子，没有人
    gx, gw = c - 24, 74
    p.r(gx - 3, 88, gw + 6, 62, K[4]); p.r(gx - 3, 88, gw + 6, 1, K[8]); p.r(gx + gw + 2, 89, 1, 61, K[1])
    b = 5 if on else 2
    p.r(gx, 91, gw, 57, K[1 + b]); p.r(gx, 91, gw, 2, K[0])
    p.r(gx + 7, 95, gw - 14, 40, K[2 + b]); p.r(gx + 7, 95, 1, 40, K[4 + b]); p.r(gx + gw - 8, 95, 1, 40, K[1 + b])
    p.r(gx + 12, 99, gw - 24, 17, K[8 + b]); p.r(gx + 12, 99, gw - 24, 5, K[6 + b]); p.r(gx + 12, 112, gw - 24, 4, K[7 + b])
    for u in range(gx + 21, gx + gw - 14, 10):
        p.r(u, 99, 2, 17, K[2 + b])
    p.r(gx + 11, 116, gw - 22, 2, K[4 + b])
    p.r(gx, 135, gw, 1, K[4 + b]); p.r(gx, 136, gw, 12, K[2 + b])
    p.r(gx + 28, 128, 20, 3, K[4 + b]); p.r(gx + 28, 128, 20, 1, K[7 + b]); p.r(gx + 37, 131, 2, 14, K[3 + b]); p.r(gx + 32, 145, 12, 1, K[4 + b])
    for ox, oy, n in ((60, 93, 26), (66, 96, 17)):
        for k in range(n):
            p.r(gx + ox - k, oy + k, 1, 1, K[10 + b])
    # 台板
    p.r(x + 11, 150, 108, 5, K[5 + 4 * on]); p.r(x + 11, 150, 108, 1, ca.lch(0.62, 0.02, 205) if on else K[10]); p.r(x + 11, 154, 108, 1, K[2]); p.r(x + 11, 155, 108, 3, K[0])
    # 话机：挂在玻璃左边。盒子、听筒、键、一圈垂下来的线
    q = c - 53
    p.r(q, 96, 22, 40, K[5 + 2 * on]); p.r(q, 96, 22, 1, K[11 + 4 * on]); p.r(q, 97, 1, 39, K[8 + 3 * on]); p.r(q + 21, 97, 1, 39, K[1]); p.r(q, 135, 22, 1, K[1])
    p.r(q + 11, 100, 8, 5, K[1]); p.r(q + 12, 101, 6, 2, K[8])
    for a in range(3):
        for e in range(4):
            p.r(q + 11 + a * 3, 109 + e * 4, 2, 2, K[8]); p.r(q + 11 + a * 3, 111 + e * 4, 2, 1, K[2])
    h = ca.lch(0.68, 0.02, 205) if on else K[10]; e = K[12 if on else 6]                         # 听筒：整台话机上最亮的一件，两头大、中间细
    p.r(q + 1, 98, 9, 34, K[2])
    p.r(q + 3, 102, 4, 26, h); p.r(q + 6, 102, 1, 26, e); p.r(q + 7, 103, 1, 24, K[1])
    for y in (98, 125):
        p.r(q, y + 1, 9, 5, h); p.r(q + 1, y, 7, 7, h); p.r(q + 7, y + 1, 2, 5, e); p.r(q + 1, y + 6, 7, 1, e)
    p.r(q + 1, 98, 7, 1, ca.lch(0.84, 0.02, 205) if on else K[13])
    for k in range(17):                                                     # 蛇皮线
        t = k / 16
        p.r(round(q + 4 + 13 * t), round(131 + 4 * 11 * t * (1 - t)), 2, 2, K[12 if on else 7])
    p.r(q + 16, 128, 2, 6, K[5])
    # 台板下：一块踢脚板，一张固定的凳子
    p.r(x + 16, 162, 98, 40, K[3]); p.r(x + 16, 162, 98, 1, K[5]); p.r(x + 16, 201, 98, 1, K[0])
    p.r(x + 64, 162, 1, 40, K[1]); p.r(x + 65, 162, 1, 40, K[4])
    p.stains(rng, x + 18, 158, 94, 40, 12)
    p.r(c - 14, 181, 30, 4, K[6 + 2 * on]); p.r(c - 14, 181, 30, 1, K[12 + 4 * on]); p.r(c - 12, 185, 26, 2, K[1])
    p.r(c - 1, 187, 5, 20, K[4]); p.r(c - 1, 187, 2, 20, K[8]); p.r(c - 8, 206, 18, 3, K[3]); p.r(c - 8, 206, 18, 1, K[7])
    if i == 0:                                                              # 贴在玻璃上的告示，一张翘了角
        for a, e, w, t in ((c + 18, 96, 14, 20), (c + 34, 101, 12, 16)):
            p.r(a, e, w, t, K[10]); p.r(a, e, w, 1, K[13]); p.r(a, e + t - 1, w, 1, K[7])
            for k, n in enumerate((8, 6, 9, 5)):
                if e + 4 + k * 4 < e + t - 2:
                    p.r(a + 2, e + 4 + k * 4, min(n, w - 4), 1, K[5])
        p.poly([(c + 27, 112), (c + 31, 110), (c + 31, 115)], K[14])
    if i == 1:                                                              # 玻璃上的身高线：高低不匀，最高那道最长
        hx = c + 30
        for y, n in ((143, 6), (137, 7), (132, 6), (124, 8), (117, 6), (107, 7), (98, 14)):
            p.r(hx, y, n, 1, K[14 if n == 14 else 11])
        p.r(hx, 95, 1, 4, K[14]); p.r(hx + 13, 95, 1, 4, K[14])


def far_gate(p, rng):
    """隔离墙：一整扇关死的推拉钢门，占满走廊尽头。只有一块牌子。"""
    x = 1372
    p.r(x, 12, 68, 196, K[2])
    p.r(x, 36, 68, 8, K[4]); p.r(x, 36, 68, 1, K[8]); p.r(x, 43, 68, 1, K[0])
    for k in range(4):
        u = x + 3 + k * 18
        p.r(u, 48, 17, 158, K[4 - (k % 2)]); p.r(u, 48, 1, 158, K[7]); p.r(u + 1, 48, 3, 158, K[5]); p.r(u + 16, 48, 1, 158, K[0])
    for k in (1386, 1424):                                      # 吊轮：上头扣着横梁，下头夹住门扇，门的重量挂在它身上
        p.r(k, 33, 8, 21, K[3]); p.r(k, 33, 8, 1, K[7]); p.r(k, 34, 1, 20, K[6]); p.r(k + 7, 34, 1, 20, K[1]); p.r(k, 54, 8, 1, K[0])
        for y in (38, 50): p.r(k + 3, y, 2, 2, K[8])
    for y in (84, 150):
        p.r(x + 2, y, 66, 7, K[4]); p.r(x + 2, y, 66, 1, K[8]); p.r(x + 2, y + 6, 66, 2, K[0])
    p.stains(rng, x + 3, 92, 64, 56, 14, 10, 48); p.stains(rng, x + 3, 158, 64, 46, 14, 8, 40)
    p.r(1377, 106, 27, 27, K[1]); p.r(1377, 106, 27, 1, K[10]); p.r(1378, 107, 25, 25, K[9]); p.r(1378, 131, 25, 1, K[5])
    p.r(1381, 116, 19, 7, (132, 44, 38), True); p.r(1381, 116, 19, 1, (168, 66, 52), True)


def visit_stage():
    p = Art(1440)
    rng = np.random.default_rng(21)
    track(p, 380, K)
    canopy(p, 0, 380, K)
    p.r(380, 0, 1060, 12, K[0])
    p.r(380, 12, 1060, 196, K[3]); p.r(380, 12, 1060, 30, K[2]); p.r(380, 12, 1060, 12, K[1])
    for x in range(404, 1440, 43):
        p.r(x, 14, 1, 194, K[2]); p.r(x + 1, 14, 1, 194, K[4])
    p.shade(p.box(400, 67, 1040, 56), 1); p.shade(p.box(400, 123, 1040, 40), 1)
    for y in (66, 122):
        p.r(380, y, 1060, 1, K[2]); p.r(380, y + 1, 1060, 1, K[6])
    p.stains(rng, 400, 24, 960, 60, 90, 8, 60)
    walk(p, 0, 1440, K)
    p.r(380, 202, 1060, 6, K[2]); p.r(380, 202, 1060, 1, K[5])
    pier(p, 366, 34); pier(p, 634, 28); pier(p, 944, 22); pier(p, 1354, 20)
    office_window(p, rng)
    sign(p, 442, 48, 148, 27, K, (462, 566), top=12)
    big_window(p, rng)
    # 电话上头一条高窗，看得见外面的楼
    p.r(972, 19, 378, 27, K[2]); p.r(972, 19, 378, 1, K[5])
    p.cut(976, 22, 370, 20)
    for k in range(1, 9):
        p.r(976 + k * 41, 22, 3, 20, K[2]); p.r(976 + k * 41, 22, 1, 20, K[7])
    for k, h in enumerate((11, 11, 8, 11, 0, 11, 11, 9, 11)):               # 下半截是毛玻璃，兜着外面的雾光；有一块换过，没贴
        a, b = 976 + k * 41 + (3 if k else 0), min(1346, 976 + (k + 1) * 41)
        if h:
            p.r(a, 42 - h, b - a, h, K[7]); p.r(a, 42 - h, b - a, 1, K[4]); p.r(a, 38, b - a, 4, K[9])
            p.poly([(a + 6, 42), (a + 6 + h, 42 - h), (a + 15 + h, 42 - h), (a + 15, 42)], K[10])
    p.r(972, 42, 378, 4, K[4]); p.r(972, 42, 378, 1, K[9])
    for i in range(3):
        booth(p, i, rng)
    # 探照灯从高窗扫进来，斜着落在前两间的隔板和台板下
    for i, (a, w) in enumerate(((20, 44), (70, 22), (152, 38), (196, 20))):
        x = 966 + a
        p.shade(p.pm([(x + 13, 158), (x + 13 + w, 158), (x + w, 208), (x, 208)]), 3)
        p.shade(p.pm([(x + 34, 53), (x + 34 + w, 53), (x + 27 + w, 80), (x + 27, 80)]), 2)
        p.shade(p.pm([(x, 208), (x + w, 208), (x + w - 5, 219), (x - 5, 219)]), 2)
    far_gate(p, rng)
    # 贴着天花板走的两根管子，过墩子处有卡箍
    for y, h in ((13, 4), (18, 3)):
        p.r(400, y, 1040, h, K[2]); p.r(400, y, 1040, 1, K[5]); p.r(400, y + h - 1, 1040, 1, K[0])
    for x in range(416, 1440, 88):
        p.r(x, 12, 4, 11, K[3]); p.r(x, 12, 1, 11, K[6])
    ticket(p); bench(p); bouquet(p)
    sign(p, 70, 41, 144, 27, K, (88, 194), num="04", tint=K[12])
    p.a[:, 366:400][p.a[:, 366:400, 3] == 0] = tuple(K[3]) + (255,)
    cold = (ca.lch(0.72, 0.02, 205), ca.lch(0.55, 0.02, 205))
    lamp(p, 311, 14, 64, K, cold)
    # 灯照到的地方：硬边、只抬档
    p.shade(p.pm([(268, 209), (356, 209), (366, 219), (258, 219)]), 2)
    p.shade(p.pm([(286, 209), (338, 209), (344, 219), (280, 219)]), 2)
    p.shade(p.pm([(430, 208), (606, 208), (622, 219), (414, 219)]), 2, KW)
    p.shade(p.pm([(462, 208), (580, 208), (590, 219), (452, 219)]), 1)
    for k in range(3):                                       # 大窗落在地上的三块光
        a = 718 + k * 76
        p.shade(p.pm([(a, 209), (a + 64, 209), (a + 58, 219), (a - 6, 219)]), 3)
    p.shade(p.pm([(1238, 85), (1354, 85), (1356, 150), (1226, 150)]) & p.box(1235, 85, 112, 65), 1)
    p.shade(p.pm([(1244, 208), (1338, 208), (1350, 219), (1232, 219)]), 5)      # 三号机的光斑：全屏地上最亮的一块
    p.shade(p.pm([(1262, 208), (1320, 208), (1328, 219), (1254, 219)]), 3)
    p.save("visit/stage")


def visit_near():
    p = Art(1440)
    post(p, 14, K)
    pier(p, 366, 34, K, 215)                   # 站台和候见厅中间的墩子：站台上的人从它后面走进去
    p.save("visit/near")


def visit_front():
    p = Art(1776)
    horns(p, 40, K)
    gate(p, 16, 238, K, ca.lch(0.6, 0.03, 200), 26); gate(p, 76, 238, K, (150, 52, 42))
    rail(p, 392, 536, 245, K, 34); umbrella(p, 470, 247, K)
    horns(p, 604, K)
    gate(p, 700, 240, K, ca.lch(0.6, 0.03, 200))
    rail(p, 734, 812, 247, K, 34)
    briefcase(p, 1118, 245, K)
    trunks(p, 400, 224, K)
    bollard(p, 142, 240, K)
    trunks(p, 1086, 224, K, True)
    bollard(p, 1376, 236, K); bollard(p, 1424, 236, K); p.rope(1401, 246, 1425, 246, 5, K[8])
    rail(p, 1092, 1270, 246, K, 40)
    horns(p, 1236, K)
    rail(p, 1560, 1800, 244, K, 36); umbrella(p, 1690, 246, K)
    p.save("visit/front")


def visit_metro():
    """探监区的售票机和读卡器：照 art/oscar/metro/ 的原图另存一份，按明暗换成这一站的冷灰。原图不动。"""
    for n in ("kiosk", "reader"):
        a = np.asarray(Image.open(OUT.parent / "metro" / (n + ".png")).convert("RGBA")).copy()
        lum = a[..., :3] @ np.array([.3, .59, .11]) / 255
        k = np.interp(lum, (0, .25, .6, 1), (0, 5, 12, 17)).round().astype(int).clip(0, len(K) - 1)
        a[..., :3] = np.array(K)[k]
        Image.fromarray(a).save(OUT / "visit" / (n + ".png"))


def main():
    # 商业城站台 2026-12-29 晚换成红金那版，图层由 oscar_central_tone.py --layers 写，这里的 central_*() 不再跑。
    # 探监区 2026-12-30 换成红砖那版，图层由 oscar_visit_brick.py 写；它还借这里的 yard()、fence()、visit_front() 和零件，旧的 visit_stage() 等不再跑。
    import oscar_visit_brick
    oscar_visit_brick.layers()


if __name__ == "__main__":
    main()
