"""奥斯卡星地铁：窗外、车门、乘客、售票机、车票、读卡器。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_metro_art.py [out|mall|car|folk|machine|panel|ride]

不写参数就全画。输出 planets/art/oscar/metro/。预览、交付图用同一文件夹的 oscar_metro_preview.py。
art/city、art/home_train、art/flashback、planets/art/oscar/station 只读。

窗外的做法：作者 art/city 的四层楼拆成「结构档」（这一格比同一行的雾亮几档暗几档，红通道）
和「第几扇窗」（绿通道，每扇窗一个固定的数）。颜色不在图里，在每一站的颜色表 lut_*.png 里：
一行一个高度，一列一档。shader 在两张表之间慢慢挪，就能坐着看天色变过去；亮窗的比例也跟着挪，窗是一扇扇亮起来的。
商业城那一整套（天、楼、金楼、站台）是另画的，在 oscar_metro_mall.py。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "planets/tools"))
import city_art as ca  # noqa: E402
import oscar_metro_mall as mall  # noqa: E402

OUT = ROOT / "planets/art/oscar/metro"
CITY = ROOT / "art/city"
ab, lab = ca._ab, ca.lab_col
UP = 28                                   # 作者的雾带在 y 125..140，车顶在 110。整套往上提，雾带露在车顶上面
NLV = 16
LAYERS = ["sky", "ridge", "far", "midfar", "mid", "pole"]


def ramp(n, l0, l1, c0, c1, h0, h1):
    out = []
    for i in range(n):
        t = i / (n - 1)
        out.append(lab(l0 + (l1 - l0) * t, ab(c0 + (c1 - c0) * t, h0 + (h1 - h0) * t)))
    return out


# 淡蓝磨光石、铜（暗、中、亮、奶白，中间补档）、紫红墙、深色玻璃、琥珀灯、冷铁
STONE = ramp(14, 0.17, 0.80, 0.022, 0.030, 262, 222)
BRASS = [lab(l, ab(c, h)) for l, c, h in ((.17, .028, 25), (.27, .05, 38), (.38, .07, 50), (.50, .088, 60), (.62, .10, 70), (.74, .10, 78), (.86, .075, 86), (.94, .04, 92))]
WINE = ramp(12, 0.09, 0.44, 0.022, 0.058, 350, 382)
GLASS = ramp(9, 0.085, 0.34, 0.018, 0.035, 300, 268)
AMBER = ramp(8, 0.24, 0.92, 0.05, 0.085, 42, 88)
PAPER = ramp(8, 0.40, 0.90, 0.045, 0.042, 55, 88)
TUN = ramp(14, 0.08, 0.80, 0.012, 0.085, 30, 80)            # 隧道壁：暗处几乎没颜色，越近灯越琥珀
IRON = ramp(14, 0.06, 0.52, 0.008, 0.016, 250, 205)
MOSS = ramp(14, 0.05, 0.50, 0.010, 0.022, 200, 165)


def lum(rgb):
    return ca.to_lab(rgb.reshape(-1, 3))[:, 0].reshape(rgb.shape[:2])


def rgba(path):
    return np.array(Image.open(path).convert("RGBA"))


def save(a, name):
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(OUT / (name + ".png"))
    return a


# ================================================================ 窗外的楼

def groups(m):
    """四邻连通块，一块一个编号。"""
    lab_ = np.zeros(m.shape, int)
    n = 0
    for y, x in zip(*np.nonzero(m)):
        if lab_[y, x]:
            continue
        n += 1
        todo = [(y, x)]
        lab_[y, x] = n
        while todo:
            b, a = todo.pop()
            for q, p in ((b - 1, a), (b + 1, a), (b, a - 1), (b, a + 1)):
                if 0 <= q < m.shape[0] and 0 <= p < m.shape[1] and m[q, p] and not lab_[q, p]:
                    lab_[q, p] = n
                    todo.append((q, p))
    return lab_, n


# 每层：楼层高、拿来铺满整栋的那一段（作者图里雾最亮、窗最清楚的几层）、栈桥那几行、量一档多少明度
SPEC = {
    "far": dict(fh=6, band=(96, 126), deck=(127, 140), unit=.013),
    "midfar": dict(fh=10, band=(92, 142), deck=(147, 162), unit=.014),
    "mid": dict(fh=16, band=(102, 166), deck=(167, 186), unit=.017),
}


def smooth(v, n):
    k = np.ones(n) / n
    return np.convolve(np.pad(v, (n // 2, n - 1 - n // 2), "edge"), k, "valid")


def structure(name, seed):
    """作者的一层 → (结构档, 窗号, 有没有楼)，y 已经提到屏幕位置。结构从雾里那几层量，再一层层铺到顶上。"""
    c = SPEC[name]
    a = rgba(CITY / f"{name}.png")
    L, on = lum(a[..., :3]), a[..., 3] > 0
    row = np.array([L[y][on[y]].mean() if on[y].any() else 0 for y in range(270)])
    d = np.where(on, L - smooth(row, c["fh"])[:, None], 0)
    y0, y1 = c["band"]
    lit = on & (d > .12)
    d[lit] = -.05                                                     # 作者点亮的窗先关掉，和别的窗一样编号
    lv = np.clip(8 + np.round(d / c["unit"]), 1, 14).astype(np.uint8)
    rng = np.random.default_rng(seed)
    out, win, mask = np.zeros((270, 960), np.uint8), np.zeros((270, 960), np.uint8), np.zeros((270, 960), bool)
    n = y1 - y0
    for y in range(270):                                             # 先铺楼
        src = y0 + (y + UP - y0) % n
        out[y], mask[y] = lv[src], on[src]
    # 窗洞在一层楼里的位置每层都一样：按雾里最清楚的那一层找出每一格玻璃，再铺到每一层，整扇整扇地编号
    fh = c["fh"]
    rows = np.stack([d[y0 + i * fh:y0 + (i + 1) * fh] for i in range(n // fh)])
    one = np.median(rows, 0)
    glass = one < -c["unit"] * 1.3
    glass &= on[y0:y0 + fh]
    g, k = groups(glass)
    lo_, hi_ = {"far": (1, 2), "midfar": (2, 3), "mid": (2, 3)}[name], {"far": (3, 4), "midfar": (5, 5), "mid": (7, 5)}[name]
    pane = np.zeros((fh, 960), int)
    for i in range(1, k + 1):
        yy, xx = np.nonzero(g == i)
        h, w = np.ptp(yy) + 1, np.ptp(xx) + 1
        if lo_[0] <= h <= hi_[0] and lo_[1] - (name == "mid") <= w <= hi_[1] and len(yy) >= .5 * h * w:
            pane[yy.min():yy.max() + 1, xx.min():xx.max() + 1] = i
    # 左右挨着的两格玻璃是一扇
    names, last, now = np.zeros(960, int), -9, 0
    for x in range(960):
        if pane[:, x].any():
            now += x - last > 2
            names[x] = now; last = x
    ids = rng.integers(2, 255, (400, now + 1))
    for y in range(270):
        f = (y + UP - y0) % fh
        at = pane[f] > 0
        win[y, at] = ids[(y + UP - y0) // fh + 40, names[at]]
    q0, q1 = c["deck"]
    return out, win, mask, (lv[q0:q1], on[q0:q1], 159 if name == "mid" else q0 - UP)


def steady(lv, n=11):
    """云缝边上作者留的抖动在这里会成一排点子：横着取多数，点子并进长条里。"""
    v = np.stack([np.roll(lv, i, 1) for i in range(-(n // 2), n // 2 + 1)])
    return np.median(v, 0).astype(np.uint8)


def undot(lv, win, on):
    """隔一格一点的横排（作者画的抖动、最远那层一格宽的窗）缩在这里就是点线。连着三下以上的并成一条实的。"""
    v = lv.astype(int); a, b = np.roll(v, 1, 1), np.roll(v, -1, 1)
    d = (v != a) & (v != b) & (np.abs(a - b) <= 1) & on & (win == 0)
    run = sum(np.roll(d, i, 1).astype(int) for i in range(-3, 4)) >= 4
    near = np.mean([np.roll(v, i, 1) for i in range(-3, 3)], 0)
    out = np.where(run & on & (win == 0), np.clip(np.round(near), 1, 14), v)
    return out.astype(np.uint8)


def city():
    """cage_* 鸽子笼（探监区、法务部）。红 = 档，绿 = 窗号。"""
    def pack(lv, win, on):
        for _ in range(2):
            lv = undot(lv, win, on)
        a = np.zeros(lv.shape + (4,), np.uint8)
        a[..., 0] = lv * 16 + 8; a[..., 1] = win; a[..., 3] = np.where(on, 255, 0)
        a[~on] = 0
        return a
    for i, name in enumerate(("far", "midfar", "mid")):
        lv, win, on, (dl, do, dy) = structure(name, 11 + i)
        n = len(dl)
        lv[dy:dy + n][do] = dl[do]; win[dy:dy + n][do] = 0; on[dy:dy + n] |= do
        if name == "far":                                              # 最远的窗一格高，亮成一排像虚线：往下补一格
            d = np.roll(win, 1, 0); f = (win == 0) & (d > 0) & on & (np.roll(on, 1, 0)); f[0] = False
            win = np.where(f, d, win)
        save(pack(lv, win, on), f"cage_{name}")
    # 天、最远的楼脊：作者的云缝和楼缝
    a = rgba(CITY / "sky.png")
    L = lum(a[..., :3]); L = np.concatenate([L[UP:], np.repeat(L[-1:], UP, 0)])
    lv = np.clip(8 + np.round((L - np.median(L, 1)[:, None]) / .012), 3, 13).astype(np.uint8)
    lv[118:] = 8
    lv = steady(lv)
    save(pack(lv, np.zeros_like(lv), np.ones_like(lv, bool)), "cage_sky")
    a = rgba(CITY / "ridge.png")
    on = a[70, :, 3] > 0
    lv, o = np.full((270, 960), 8, np.uint8), np.zeros((270, 960), bool)
    x = 0
    while x < 960:
        if not on[x]:
            x += 1; continue
        x1 = x
        while x1 < 960 and on[x1]:
            x1 += 1
        o[:, x:x1] = True
        lv[:, x] = 9; lv[:, x1 - 2:x1] = 7
        for f in range(2, 270, 4):
            lv[f, x + 2:x1 - 2] = 7
        x = x1
    save(pack(lv, np.zeros_like(lv), o), "cage_ridge")


# ================================================================ 有档的画布

WETS = ramp(14, 0.07, 0.62, 0.008, 0.015, 225, 180)                # 雨里的石头：冷灰，带一点绿
VERD = ramp(len(BRASS), 0.12, 0.62, 0.012, 0.022, 200, 155)        # 雨里的旧铜：发灰发绿
RAMPS = dict(V=VERD, L=WETS, S=STONE, B=BRASS, W=WINE, G=GLASS, A=AMBER, I=IRON, M=MOSS, T=TUN, N=PAPER)
KEYS = list(RAMPS)


class Pic:
    """每格记「哪条色阶、第几档」。受光、背光就是往上往下走几档，不叠半透明。"""

    def __init__(s, w, h=270):
        s.w, s.h = w, h
        s.k = np.full((h, w), -1)
        s.v = np.zeros((h, w), int)
        s.fix = np.zeros((h, w), bool)
        s.yy, s.xx = np.mgrid[:h, :w]

    def box(s, x, y, w, h):
        return (s.xx >= x) & (s.xx < x + w) & (s.yy >= y) & (s.yy < y + h)

    def put(s, m, k, v, fix=False):
        s.k[m] = KEYS.index(k)
        s.v[m] = v[m] if isinstance(v, np.ndarray) else v
        s.fix[m] = fix

    def r(s, x, y, w, h, k, v, fix=False):
        x0, y0, x1, y1 = max(0, x), max(0, y), min(s.w, x + w), min(s.h, y + h)
        if x0 < x1 and y0 < y1:
            s.k[y0:y1, x0:x1] = KEYS.index(k); s.v[y0:y1, x0:x1] = v; s.fix[y0:y1, x0:x1] = fix

    def cut(s, m):
        s.k[m] = -1

    def poly(s, pts, k, v, fix=False):
        s.put(ca._poly_mask(s.h, s.w, pts), k, v, fix)

    def pm(s, pts):
        return ca._poly_mask(s.h, s.w, pts)

    def disc(s, x, y, rx, ry=None):
        ry = rx if ry is None else ry
        cut = .3 if min(rx, ry) > 3 else 0                           # 不留上下左右各冒出来的那一格
        return ca._ell_mask(s.h, s.w, (x, y), rx - cut, ry - cut)

    def line(s, x0, y0, x1, y1, k, v, n=1, fix=False):
        t = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        for i in range(t + 1):
            s.r(round(x0 + (x1 - x0) * i / t), round(y0 + (y1 - y0) * i / t), n, 1, k, v, fix)

    def rope(s, x0, y0, x1, y1, sag, k, v):
        last = None
        for x in range(x0, x1 + 1):
            t = (x - x0) / (x1 - x0)
            y = round(y0 + (y1 - y0) * t + 4 * sag * t * (1 - t))
            lo, hi = (y, y) if last is None else (min(y, last + (y > last)), max(y, last - (y < last)))
            s.r(x, lo, 1, hi - lo + 1, k, v)
            last = y

    def shade(s, m, d, only=None):
        m = m & (s.k >= 0) & ~s.fix
        if only:
            m &= np.isin(s.k, [KEYS.index(c) for c in only])
        n = np.array([len(RAMPS[c]) for c in KEYS])
        s.v[m] = np.clip(s.v[m] + (d[m] if isinstance(d, np.ndarray) else d), 0, n[s.k[m]] - 1)

    def pool(s, x, y, rx, ry, gain=3, only=None):
        """灯照出来的一团亮：三四圈硬边，圈边带棱角。"""
        q = np.hypot((s.xx + .5 - x) / rx, (s.yy + .5 - y) / ry)
        q = q + .035 * np.sin(np.arctan2(s.yy - y, s.xx - x) * 7)
        s.shade(q < 1, np.where(q < 1, np.ceil((1 - q) * gain).astype(int), 0), only)

    def stains(s, rng, x, y, w, h, n, d=-1):
        for _ in range(n):
            a, ln = x + int(rng.integers(0, w)), int(rng.integers(6, max(7, h)))
            s.shade(s.box(a, y, 2 if rng.random() < .3 else 1, ln * 2 // 3), d)
            s.shade(s.box(a, y + ln * 2 // 3, 1, ln - ln * 2 // 3), d)

    def out(s):
        a = np.zeros((s.h, s.w, 4), np.uint8)
        for i, c in enumerate(KEYS):
            m = s.k == i
            a[m, :3] = np.array(RAMPS[c], np.uint8)[np.clip(s.v[m], 0, len(RAMPS[c]) - 1)]
            a[m, 3] = 255
        return a

    # ---- 几种材料
    def stone(s, m, v, seed=1, tile=(46, 30), k="S", shine=2, slope=.75, seam=True):
        """磨光石：大块反光斜着扫过去，一块板一点深浅，石缝一道暗、下沿一道亮唇，零星几条石纹。"""
        rng = np.random.default_rng(seed)
        tw, th = tile
        row = s.yy // th
        col = (s.xx + (row % 2) * (tw // 2)) // tw
        tone = rng.choice([0, 0, 0, -1, 1], (row.max() + 1, col.max() + 1))[row, col]
        u = s.xx + s.yy * slope
        lv = np.full(s.k.shape, v) + tone
        x = -int(rng.integers(0, 60))
        while x < s.w + s.h:                                       # 反光：一宽一窄两条，隔一段再来
            a = int(rng.integers(16, 34)); b = int(rng.integers(3, 8)); g = int(rng.integers(3, 7))
            lv += ((u >= x) & (u < x + a)) * (shine - 1) + ((u >= x + a + g) & (u < x + a + g + b)) * shine
            x += a + g + b + int(rng.integers(46, 104))
        if seam:
            fy, fx = s.yy % th, (s.xx + (row % 2) * (tw // 2)) % tw
            lv = np.where((fy == 0) | (fx == 0), v - 2, lv)
            lv = np.where((fy == 1) & (fx > 0), lv + 1, lv)
        for _ in range(int(m.sum() // 1500)):                      # 石纹：连着的一条细线，拐两下
            yy, xx = np.nonzero(m); i = int(rng.integers(0, len(yy)))
            x, y = xx[i], yy[i]; dy = 0
            for _ in range(int(rng.integers(8, 22))):
                if 0 <= x < s.w and 0 <= y < s.h:
                    lv[y, x] += 1
                x += 1
                if rng.random() < .35:
                    y += 1 if rng.random() < .8 else -1
        s.put(m, k, np.clip(lv, 0, len(RAMPS[k]) - 1))

    def bar(s, x, y, w, h, up=True, hi=6):
        """一根铜条。横的上亮下暗，竖的左亮右暗：奶白、亮、中、暗。"""
        n = h if up else w
        for i in range(n):
            t = i / max(1, n - 1)
            v = hi if i == 0 else hi - 1 if t < .3 else hi - 2 if t < .6 else hi - 3 if t < .9 else 1
            if n == 1: v = hi - 1
            s.r(*((x, y + i, w, 1) if up else (x + i, y, 1, h)), "B", v)

    def frame(s, x, y, w, h, n=5, hi=6):
        """铜框：四边斜角对接，外圈受光、里圈凹进去。"""
        m = s.box(x, y, w, h) & ~s.box(x + n, y + n, w - 2 * n, h - 2 * n)
        t, b, l, r_ = s.yy - y, y + h - 1 - s.yy, s.xx - x, x + w - 1 - s.xx
        q = np.minimum(np.minimum(t, b), np.minimum(l, r_))
        lit = np.minimum(t, l) <= np.minimum(b, r_)
        prof_lit = [hi - 1, hi, hi - 2, hi - 3, 1, 1, 1][:n]; prof_dark = [2, 3, hi - 3, hi - 2, hi - 1, 5, 5][:n]
        lv = np.where(lit, np.array(prof_lit + [0] * 400)[np.clip(q, 0, 399)], np.array(prof_dark + [0] * 400)[np.clip(q, 0, 399)])
        s.put(m, "B", lv)

    def fan(s, x, y, r, a0, a1, n, k="B", lo=2, hi=6):
        """扇形饰片：一瓣一瓣，每瓣分亮暗两半。"""
        ang = np.degrees(np.arctan2(-(s.yy + .5 - y), s.xx + .5 - x))
        d = np.hypot(s.xx + .5 - x, s.yy + .5 - y)
        t = (ang - a0) / (a1 - a0) * n
        i = np.floor(t); f = t - i
        m = (t >= 0) & (t < n) & (d < r * (1 - .16 * np.abs(f - .5) * 2)) & (d > r * .2)
        lv = np.where(f > .5, hi, hi - 2) - (d < r * .45) * 1 - (np.abs(f) < .5 / np.maximum(d, 1) * 1.6) * 3
        s.put(m, k, np.clip(lv, lo, hi))


# ================================================================ 地标、站台、隧道、路边的杆

def watch():
    """监区的岗楼：混凝土筒身、挑台、一圈玻璃、顶灯。灯光由脚本画。"""
    p = Pic(64, 190)
    p.poly([(24, 44), (40, 44), (43, 190), (21, 190)], "I", 6)
    for y in range(44, 190):
        x0 = 24 - (y - 44) * 3 // 146
        p.r(x0, y, 4, 1, "I", 8); p.r(x0 + 4, y, 3, 1, "I", 7); p.r(40 + (y - 44) * 3 // 146 - 5, y, 5, 1, "I", 4)
    for y in range(62, 190, 22):
        p.r(18, y, 28, 1, "I", 5); p.k[y, :21] = -1; p.k[y, 44:] = -1
        p.r(31, y + 7, 3, 8, "I", 1)
    p.poly([(12, 40), (52, 40), (44, 50), (20, 50)], "I", 5)
    p.r(9, 36, 46, 4, "I", 7); p.r(9, 36, 46, 1, "I", 10); p.r(9, 39, 46, 1, "I", 3)
    for x in range(10, 55, 7):
        p.r(x, 27, 1, 9, "I", 7)
    p.r(9, 27, 46, 1, "I", 9)
    p.r(16, 14, 32, 22, "I", 2)
    for x in (16, 24, 32, 40):                                        # 玻璃
        p.r(x + 1, 16, 7, 13, "A", 4); p.r(x + 1, 16, 7, 2, "A", 5); p.r(x + 1, 25, 7, 4, "A", 2); p.r(x, 14, 1, 22, "I", 8)
    p.r(47, 14, 1, 22, "I", 4)
    p.r(30, 19, 6, 10, "I", 1); p.r(31, 16, 4, 3, "I", 1)              # 里头站着一个
    p.r(16, 29, 32, 7, "I", 5); p.r(16, 29, 32, 1, "I", 8)
    p.poly([(11, 14), (53, 14), (46, 7), (18, 7)], "I", 5); p.r(18, 7, 28, 1, "I", 9); p.r(11, 13, 42, 1, "I", 3)
    p.r(31, 0, 1, 7, "I", 7); p.r(27, 3, 9, 1, "I", 6)
    p.r(5, 40, 8, 5, "I", 3); p.r(5, 40, 8, 1, "I", 8); p.r(4, 41, 2, 4, "A", 7, True)      # 探照灯挂在挑台左下
    save(p.out(), "watch")


def scales():
    """法务部的地标：雾里一杆比楼还高的天平，立在一排石柱的楼顶上。"""
    p = Pic(150, 190)
    c = 75
    p.r(20, 118, 110, 72, "M", 6)
    p.poly([(14, 104), (136, 104), (c, 84)], "M", 7); p.poly([(26, 102), (124, 102), (c, 88)], "M", 5)
    p.line(14, 104, c, 84, "M", 10); p.line(136, 104, c, 84, "M", 8)
    p.r(12, 104, 126, 3, "M", 9); p.r(12, 104, 126, 1, "M", 11); p.r(12, 107, 126, 3, "M", 5); p.r(16, 110, 118, 8, "M", 7)
    for x in range(22, 128, 13):
        p.r(x, 118, 7, 72, "M", 8); p.r(x, 118, 2, 72, "M", 10); p.r(x + 5, 118, 2, 72, "M", 6); p.r(x + 7, 118, 6, 72, "M", 3)
        p.r(x - 1, 118, 9, 2, "M", 9)
    p.r(c - 2, 18, 5, 68, "M", 9); p.r(c - 2, 18, 1, 68, "M", 12); p.r(c + 2, 18, 1, 68, "M", 6)
    p.poly([(c - 8, 86), (c + 9, 86), (c + 4, 76), (c - 3, 76)], "M", 9)
    p.put(p.disc(c + .5, 15, 5), "M", 10); p.put(p.disc(c - .5, 14, 3), "M", 12)
    for i in (0, 1, 2):                                               # 横梁：左低右高，不平
        p.line(c - 48, 33 + i, c + 48, 21 + i, "M", (12, 9, 7)[i])
    for x, y in ((c - 47, 34), (c + 47, 22)):
        for q in (-13, 13):
            p.line(x, y, x + q, y + 27, "M", 9)
        p.poly([(x - 16, y + 27), (x + 17, y + 27), (x + 9, y + 34), (x - 8, y + 34)], "M", 8)
        p.r(x - 16, y + 27, 33, 1, "M", 12)
    p.r(c - 55, 54, 14, 7, "M", 6); p.r(c - 53, 50, 11, 4, "M", 7); p.r(c - 55, 54, 14, 1, "M", 9)       # 重的那头压着一摞案卷
    save(p.out(), "scales")


def crowd_tone(cell, ks, k):
    """站台上等车的人：只要一层暗剪影和一道亮边。"""
    g = cell[..., 0].astype(int)
    lv = np.select([g > 248, g > 190, g > 120, g > 80], [ks[3], ks[2], ks[1], ks[1]], ks[0])
    return lv, cell[..., 3] > 0


WAITING = {"central": [(5, 100, 0), (1, 262, 1), (6, 466, 0), (5, 606, 1), (2, 736, 0), (6, 880, 1)],
           "visit": [(2, 110, 0), (6, 300, 1), (5, 460, 0), (3, 640, 1), (6, 790, 0), (2, 920, 1)],
           "law": [(-1, 90, 0), (-1, 170, 1), (-1, 310, 0), (-1, 455, 1), (-1, 560, 0), (-1, 650, 1), (-1, 800, 0), (-1, 905, 1)]}


def crowd(name, put):
    """站台上等车的：(第几种, 站在哪, 朝哪边)，-1 是律师。put(左沿, 档, 哪几格有人)。"""
    wait, law_ = rgba(ROOT / "planets/art/oscar/station/people/wait.png"), rgba(ROOT / "planets/art/oscar/station/people/lawyer.png")
    ks = {"visit": (0, 3, 6, 10), "law": (0, 2, 5, 9)}[name]
    for row, x, flip in WAITING[name]:
        cell = law_[:, :72] if row < 0 else wait[row * 100:row * 100 + 100, :112]
        lv, on = crowd_tone(cell[:, ::-1] if flip else cell, ks, 0)
        put(x - on.shape[1] // 2, lv, on)


def platform(name):
    """从车里看出去的站台，两个 480 接成 960。车顶以上看得见雨棚、灯、站牌，车窗里看得见矮墙和等车的人，开门时看得见地面。"""
    p = Pic(960)
    rng = np.random.default_rng(8)
    K = {"visit": "I", "law": "M"}[name]
    lo = {"visit": 2, "law": 1}[name]
    # 雨棚边梁
    p.r(0, 0, 960, 15, K, lo); p.r(0, 10, 960, 1, K, lo + 5); p.r(0, 11, 960, 3, K, lo + 2); p.r(0, 14, 960, 1, K, 0)
    for x in range(14, 960, 40):
        p.r(x, 0, 2, 10, K, lo + 2)
    # 矮墙和地面
    p.r(0, 160, 960, 54, K, lo + 1)
    p.r(0, 157, 960, 3, K, lo + 4); p.r(0, 157, 960, 1, K, lo + 7); p.r(0, 160, 960, 2, K, 0)
    for x in range(20, 960, 40):
        p.r(x, 162, 1, 50, K, lo); p.r(x + 1, 162, 1, 50, K, lo + 2)
    p.stains(rng, 0, 162, 960, 40, 60)
    p.r(0, 212, 960, 58, K, lo + 3); p.r(0, 212, 960, 1, K, lo + 7); p.r(0, 213, 960, 1, K, lo)
    for x in range(960):
        for y in range(214, 226):
            if (x + (y - 212) // 2) % 32 == 0:
                p.r(x, y, 1, 1, K, lo + 1)
    p.r(0, 226, 960, 2, K, lo + 6); p.r(0, 228, 960, 42, K, 0)
    for base in (0, 480):
        for i, x in enumerate((30, 190, 350)):
            x += base
            if name == "visit":                                       # 混凝土墩
                p.r(x, 15, 30, 198, "I", 6); p.r(x, 15, 4, 198, "I", 8); p.r(x + 23, 15, 7, 198, "I", 4)
                for y in range(48, 210, 42):
                    p.r(x, y, 30, 1, "I", 4); p.r(x, y + 1, 30, 1, "I", 8)
                p.poly([(x - 8, 15), (x + 38, 15), (x + 30, 28), (x, 28)], "I", 7); p.r(x - 8, 15, 46, 1, "I", 3)
                p.stains(rng, x, 28, 30, 70, 9); p.stains(rng, x, 90, 30, 60, 5)
            else:                                                     # 铸铁灯柱
                p.r(x + 8, 15, 9, 198, "M", 3); p.r(x + 8, 15, 2, 198, "M", 7); p.r(x + 15, 15, 2, 198, "M", 1)
                for y in (15, 40, 128, 196):
                    p.r(x + 5, y, 15, 4, "M", 5); p.r(x + 5, y, 15, 1, "M", 8); p.r(x + 5, y + 4, 15, 1, "M", 0)
                for q in (-1, 1):
                    a = x + 12 if q < 0 else x + 13
                    p.line(a, 48, a + q * 26, 40, "M", 6, 2); p.line(a, 60, a + q * 15, 45, "M", 4, 2)
                    hx = a + q * 28
                    p.poly([(hx - 7, 46), (hx + 8, 46), (hx + 4, 39), (hx - 3, 39)], "M", 5); p.r(hx - 7, 45, 15, 1, "M", 8)
        for i, x in enumerate((70, 230, 390)):                        # 柱间
            x += base
            if name == "visit":                                       # 铁丝网、管灯
                w = 110 if i < 2 else 118
                for a in range(-60, w + 60, 8):
                    for y in range(98, 157):
                        for q in (a + (y - 98), a + 59 - (y - 98)):
                            if 0 <= q < w and p.k[y, min(959, x - 10 + q)] < 0:
                                p.r(x - 10 + q, y, 1, 1, "I", 4)
                p.r(x - 10, 97, w, 1, "I", 7); p.r(x - 10, 98, w, 1, "I", 3)
                for q in range(0, w - 8, 9):                          # 网顶一圈圈的刀片刺网
                    e = p.disc(x - 5 + q, 91, 6.2) & ~p.disc(x - 5 + q, 91, 5)
                    p.put(e, "I", 6)
                p.r(x + 20, 24, 44, 5, "I", 5); p.r(x + 20, 24, 44, 1, "I", 8); p.r(x + 22, 29, 40, 3, "I", 13, True)
                p.r(x + 26, 15, 1, 9, "I", 6); p.r(x + 57, 15, 1, 9, "I", 6)
    # 等车的
    def put(x0, lv, on):
        h, w = on.shape; a, b = max(0, x0), min(960, x0 + w)
        full, m = np.zeros(p.k.shape, int), np.zeros(p.k.shape, bool)
        full[222 - h:222, a:b] = lv[:, a - x0:b - x0]; m[222 - h:222, a:b] = on[:, a - x0:b - x0]
        p.put(m, K, full)
    crowd(name, put)
    if name == "law":
        for base in (0, 480):
            for x in (30, 190, 350):
                for hx in (x + base + 12 - 28, x + base + 13 + 28):
                    p.pool(hx, 62, 40, 70, 3)
                    p.r(hx - 5, 46, 11, 3, "S", 12, True); p.r(hx - 4, 47, 9, 2, "S", 13, True); p.r(hx - 4, 49, 9, 1, "M", 13, True)
    if name == "visit":
        for base in (0, 480):
            for x in (70, 230, 390):
                p.pool(base + x + 42, 32, 62, 80, 2)
    for base in (0, 480):
        # 站牌挂在中间那一跨，字由脚本写
        x = base + 226
        for q in (12, 96):
            p.r(x + q, 15, 2, 25, K, lo + 5)
        p.r(x, 40, 110, 26, K, 1); p.r(x, 40, 110, 1, K, lo + 7); p.r(x, 65, 110, 1, K, lo + 4); p.r(x, 41, 1, 24, K, lo + 6); p.r(x + 109, 41, 1, 24, K, lo + 3); p.r(x + 2, 42, 106, 22, K, 2)
    # 两头：雨棚斜着收掉、包一条檐口，矮墙顺着坡道下去。不收就是一刀切的直角
    yy, xx = np.mgrid[:270, :960]
    for side in (0, 1):
        q = 959 - xx if side else xx
        slope = q - (14 - yy) * 1.3
        roof = (yy < 15) & (p.k >= 0)
        p.put(roof & (slope >= 0) & (slope < 3), K, lo + 6)
        p.cut((yy < 15) & (slope < 0))
        wall = q - (yy - 157) * -.9 - 40
        p.put((yy >= 157) & (yy < 212) & (wall >= 0) & (wall < 2.4), K, lo + 6)
        p.cut((yy >= 15) & (yy < 212) & (wall < 0) & (q < 40))
    save(p.out(), "stop_" + name)


def mall_people(a):
    """商业城站台上的人：定调图里那几身衣服，衣服的明暗原样分五档，朝灯的边是一道金。"""
    wait = rgba(ROOT / "planets/art/oscar/station/people/wait.png")
    suits = [["#1a141f", "#2b2434", "#46394a", "#6f5a5a"], ["#1c1219", "#332029", "#573638", "#7d5748"], ["#1c151b", "#332929", "#554338", "#846648"]]
    for i, (row, x, flip) in enumerate(WAITING["central"]):
        cell = wait[row * 100:row * 100 + 100, :112]
        cell = cell[:, ::-1] if flip else cell
        g = cell[..., 0].astype(float); stops = np.array([[int(q[j:j + 2], 16) for j in (1, 3, 5)] for q in suits[i % 3]], float)
        k = np.round(np.clip((g - 30) / 130, 0, 1) * 6) / 6 * 3; lo = np.minimum(k.astype(int), 2)
        c = stops[lo] + (stops[lo + 1] - stops[lo]) * (k - lo)[..., None]
        c[g > 190] = (178, 134, 92); c[g > 248] = (239, 198, 128)
        for h in range(100):
            for w in range(112):
                if cell[h, w, 3] and 0 <= x - 56 + w < 960: a[122 + h, x - 56 + w] = (*c[h, w].astype(int), 255)


def tunnel():
    """隧道壁 480 一段，每 160 一盏壁灯；两头的洞口另画。"""
    p = Pic(480)
    rng = np.random.default_rng(4)
    p.stone(p.box(0, 0, 480, 270), 3, 6, (60, 34), k="I", shine=0)
    p.shade(p.yy < 44, -1); p.shade(p.yy < 24, -1); p.shade(p.yy > 180, -1)
    p.stains(rng, 0, 30, 480, 70, 46); p.stains(rng, 0, 112, 480, 60, 40)
    p.r(0, 118, 480, 1, "I", 7); p.r(0, 119, 480, 5, "I", 4); p.r(0, 124, 480, 2, "I", 0)
    for y, v in ((56, 1), (61, 6), (62, 3), (68, 1)):                 # 电缆和水管，一路连着
        for x in range(0, 480, 80):
            if v == 1:
                p.rope(x, y, x + 80, y, 4, "I", v); p.rope(x, y - 1, x + 80, y - 1, 4, "I", 6)
    p.r(0, 76, 480, 4, "I", 5); p.r(0, 76, 480, 1, "I", 8); p.r(0, 79, 480, 1, "I", 1)
    for x in range(0, 480, 80):                                       # 钢肋
        p.r(x, 0, 11, 270, "I", 5); p.r(x, 0, 2, 270, "I", 8); p.r(x + 8, 0, 3, 270, "I", 2); p.r(x + 11, 0, 3, 270, "I", 1)
        for y in range(16, 260, 26):
            p.r(x + 4, y, 2, 2, "I", 8); p.r(x + 4, y + 2, 2, 1, "I", 2)
    # 光照在墙上是一块块带棱角的面，不是圆规画的圈：每盏灯、每一档各用一个歪的多边形，过了钢肋再错开一点
    band = np.full(p.k.shape, 5)
    nudge = np.random.default_rng(12).uniform(-.05, .05, 8)[(p.xx // 80) % 6]
    for x in (-115, 45, 205, 365, 525):
        dx, dy = (p.xx + .5 - x) / 78, (p.yy + .5 - 98) / 86
        th, q = np.arctan2(dy, dx), np.hypot(dx, dy) + nudge
        tired = {205: .74, 365: .94, -115: .94}.get(x, 1.0)              # 中间那盏旧了，照不远
        shape = np.random.default_rng(20 + (x + 115) // 160 % 3)        # 左右接得上：头尾两盏同一副样子
        for b, rad in reversed(list(enumerate((.20, .36, .54, .76, 1.0)))):
            n = 7 + b
            a = np.sort((np.arange(n) + shape.uniform(-.3, .3, n)) * 2 * np.pi / n - np.pi)
            v = np.stack([np.cos(a), np.sin(a)], 1) * (tired * rad * shape.uniform(.88, 1.12, n))[:, None]
            inside = np.zeros(p.k.shape, bool)
            px, py = np.cos(th) * q, np.sin(th) * q
            for (x0, y0), (x1, y1) in zip(v, np.roll(v, -1, 0)):
                hit = ((y0 > py) != (y1 > py)) & (px < (x1 - x0) * (py - y0) / (y1 - y0 + 1e-9) + x0)
                inside ^= hit
            band = np.where(inside, np.minimum(band, b), band)
    wall = p.k == KEYS.index("I")
    p.put(wall & (band < 5), "T", np.clip(p.v + np.array([7, 5, 3, 2, 0, 0])[band], 0, 13))
    for x in (45, 205, 365):
        p.r(x - 8, 88, 16, 3, "I", 3); p.r(x - 8, 88, 16, 1, "I", 9)
        old = x == 205
        p.r(x - 7, 91, 14, 12, "A", 4 if old else 6, True); p.r(x - 5, 92, 10, 9, "A", 5 if old else 7, True)
        if old:
            p.r(x, 92, 5, 9, "A", 3, True)                            # 半边灭了
        for a in (x - 7, x - 1, x + 6):
            p.r(a, 91, 1, 13, "I", 2)
        p.r(x - 8, 103, 16, 2, "I", 2)
    save(p.out(), "tunnel")
    q = Pic(72)                                                       # 洞口：一圈大石块，外沿受天光
    q.stone(q.box(0, 0, 72, 270), 6, 9, (36, 27), k="I", shine=1)
    for y in range(0, 270, 27):
        w = 10 if (y // 27) % 2 else 0
        q.cut(q.box(0, y, w, 27))
        q.r(w, y, 2, 27, "I", 10); q.r(w + 2, y + 26, 36, 1, "I", 2)
    q.r(60, 0, 12, 270, "I", 2); q.r(56, 0, 4, 270, "I", 4)
    save(q.out(), "mouth")


def poles():
    """路边：一根接触网的杆、两根线，480 一段。用档，不用定死的颜色，跟着天色走。"""
    lv, on = np.zeros((270, 480), np.uint8), np.zeros((270, 480), bool)
    def r(x, y, w, h, v):
        lv[max(0, y):y + h, max(0, x):x + w] = v; on[max(0, y):y + h, max(0, x):x + w] = True
    def rope(x0, x1, y, sag, v):
        last = None
        for x in range(x0, x1):
            t = (x - x0) / (x1 - x0); q = round(y + 4 * sag * t * (1 - t))
            a = q if last is None else min(q, last)
            r(x % 480, a, 1, abs(q - (last if last is not None else q)) + 1, v); last = q
    X = 90
    rope(X, X + 480, 74, 9, 6); rope(X, X + 480, 97, 0, 7)
    r(X - 3, 52, 6, 218, 6); r(X - 3, 52, 1, 218, 10); r(X + 2, 52, 1, 218, 4)
    for y in range(60, 270, 14):
        r(X - 3, y, 6, 1, 9)
    r(X - 26, 72, 52, 3, 7); r(X - 26, 72, 52, 1, 11)
    for i in range(20):
        r(X - 22 + i, 94 - i, 2, 1, 7); r(X + 22 - i, 94 - i, 2, 1, 7)
    r(X - 26, 94, 52, 2, 7); r(X - 26, 94, 52, 1, 10)
    for x in (X - 24, X + 22):
        r(x, 75, 3, 5, 11); r(x, 96, 3, 2, 11)
    r(0, 163, 480, 3, 8); r(0, 163, 480, 1, 11); r(0, 166, 480, 104, 4)                     # 桥栏
    for x in range(10, 480, 24):
        r(x, 166, 3, 20, 7)
    a = np.zeros((270, 480, 4), np.uint8); a[..., 0] = lv * 16 + 8; a[on, 3] = 255; a[~on] = 0
    save(a, "poles")


# ================================================================ 颜色表

def table(name):
    """一站的颜色表：左半边给鸽子笼那套图用，右半边给商业城那套图用（mall.table）。
    三站头顶是同一片黑天 #090e11，只有楼顶那一截有光。fog = 光在每个高度多亮，air = 每层被光吃掉多少，own = 楼自己多亮。"""
    y = np.arange(270)
    Y = [0, 40, 52, 66, 82, 98, 112, 126, 142, 158, 176, 210, 270]
    ramp_ = ca.to_lab(np.round(mall.light(name)).astype(np.uint8)); dark = ramp_[0, 0]
    ramp_ = ramp_[[0] + [i for i in range(1, 9) if ramp_[i, 0] > dark + .004]]      # 第 1 档比黑天还暗一点，查颜色时跳过
    def tint(l):                                                      # 多亮 → 这一站的光在这个亮度是什么颜色
        return (np.interp(l, ramp_[:, 0], ramp_[:, 1]), np.interp(l, ramp_[:, 0], ramp_[:, 2]))
    if name == "central":      # 红
        fog = [dark, dark, .19, .25, .33, .41, .46, .45, .40, .33, .26, .17, .13]
        own, lit, dim = .15, (.74, .115, 70), (.56, .10, 56)
        step = [.012, .012, .012, .013, .017, .02]
    elif name == "visit":      # 灰
        fog = [dark, dark, .20, .28, .38, .47, .52, .50, .42, .36, .29, .20, .15]
        own, lit, dim = .20, (.70, .022, 215), (.55, .02, 220)
        step = [.012, .012, .013, .015, .018, .02]
    else:                      # 冷灰绿，最暗的一站
        fog = [dark, dark, .18, .235, .31, .38, .415, .395, .335, .28, .21, .14, .10]
        own, lit, dim = .115, (.66, .045, 150), (.45, .035, 165)
        step = [.010, .009, .010, .011, .014, .016]
    F = np.round(np.interp(y, Y, fog) / .012) * .012                  # 光分档，不是渐变
    F[:40] = dark
    high = np.round(np.interp(y, [0, 44, 100], [0, .25, 1]) * 5) / 5  # 楼越往上越沉进黑天里
    out = np.zeros((270, NLV * len(LAYERS), 4), np.uint8)
    air = dict(sky=1, ridge=.82, far=.64, midfar={"central": .40, "visit": .57, "law": .47}[name], mid=.13, pole=0.0)
    for i, ly in enumerate(LAYERS):
        for yy in range(270):
            wall = min(own, .115) + (own - min(own, .115)) * high[yy]
            base = wall * .62 if ly == "pole" else wall + (F[yy] - wall) * air[ly]
            for v in range(NLV):
                if v == 15 or v == 0:                                  # 亮窗；0 = 亮窗里暗一点的那格
                    l, c, h = lit if v == 15 else dim
                    k = air[ly] * .75
                    A, B = np.array([l, *ab(c, h)]), np.array([F[yy], *tint(F[yy])])
                    q = A + (B - A) * k
                    col = lab(q[0], q[1:])
                else:
                    l = max(.035, base + (v - 8) * step[i])
                    col = lab(l, tint(l))
                if ly == "sky" and v == 8 and F[yy] <= dark + .013: col = mall.light(name)[0]      # 三站同一片黑天
                out[yy, i * NLV + v] = (*[int(round(q)) for q in col], 255)
    return np.concatenate([out, mall.table(name)], 1)


def tables():
    for n in ("central", "visit", "law"):
        save(table(n), "lut_" + n)


def paint(idx, lut, layer, dens, kind="cage"):
    """和 out.gdshader 一样的算法，给预览用。"""
    lv = (idx[..., 0] // 16).astype(int)
    lit = (idx[..., 1] > 0) & (idx[..., 1] <= dens * 255)
    lv = np.where(lit, np.where(idx[..., 2] > 127, 0, 15), lv)
    yy = np.arange(idx.shape[0])[:, None]
    out = lut[yy, (LAYERS.index(layer) + 6 * (kind == "mall")) * NLV + lv].copy()
    out[..., 3] = idx[..., 3]
    return out


# ================================================================ 车厢：只裁作者的图，颜色一格不动

DOORS = (34, 328)                        # 两扇门的门洞左沿，洞宽 36，y 132..227
HOLE = (132, 227)


def car():
    c, g = rgba(ROOT / "art/home_train/car.png"), rgba(ROOT / "art/home_train/glass.png")
    y0, y1 = HOLE
    leaf = np.zeros((y1 - y0, 36 * 2, 4), np.uint8)
    for i, x in enumerate(DOORS):
        im = Image.fromarray(c[y0:y1, x:x + 36].copy()); im.alpha_composite(Image.fromarray(g[y0:y1, x:x + 36].copy()))
        leaf[:, i * 36:i * 36 + 36] = np.array(im)
        c[y0:y1, x:x + 36] = 0; g[y0:y1, x:x + 36] = 0
    save(c, "car_open"); save(g, "glass_open"); save(leaf, "leaves")
    # 外面的灯扫过来，哪里会亮：地板、椅面、椅背的边、扶杆、门槛。红 = 多亮
    src = rgba(ROOT / "art/home_train/car.png")
    m = np.zeros((270, 480), np.uint8)
    L = lum(src[..., :3])
    m[227:229] = 230; m[229:235] = 130; m[235] = 200
    seat = np.zeros_like(m, bool)
    for y in range(160, 227):                                         # 椅子比后面的墙暗
        for x in range(90, 480):
            if L[y, x] < {0: .335}.get(0) and src[y, x, 0] > src[y, x, 2] + 8 and not (322 < x < 372):
                seat[y, x] = y < 193 or L[y, x] < .27
    m[seat] = 70
    m[seat & ~np.roll(seat, 1, 0)] = 210
    m[seat & ~np.roll(seat, -1, 1)] = np.maximum(m[seat & ~np.roll(seat, -1, 1)], 120)
    a = np.zeros((270, 480, 4), np.uint8); a[..., 0] = m; a[..., 3] = 255            # 不留透明：导入时会改透明格的颜色
    save(a, "sweep")


# ================================================================ 坐着的动物

def folk():
    """riders.png：每行一种，4 帧（平时、吸气、动作一、动作二），两份光，和站台的人一样上色。
    椅面离地 35。羊和鹭把站着的上半身坐下来，另画大腿小腿；兔子本来就坐着；蛤蟆腿短，整只蹲在椅子上。"""
    sys.path.insert(0, str(ROOT / "planets/tools"))
    import oscar_station_people as op
    W, H = op.W, op.H

    def sit(full, cut, legs):
        out = legs
        top = full[:H - cut]
        y = H - 35 - (H - cut)
        body = np.zeros_like(out)
        if y >= 0:
            body[y:y + H - cut] = top
        else:
            body[:H - cut + y] = top[-y:]
        return np.where(body[..., 3:] > 0, body, out)

    class Cloth(op.Fig):
        """衣服的褶子不用站台那套短楔子，换成几道顺着身体走到底的长褶：一道暗，朝光那侧贴一道亮，和车上律师的袍子一样密。
        drape = [(一串点, 起头多宽)]，坐标和身体一样；只落在大块的衣服上，胳膊、头、手里的东西压在上面。"""
        plan, rise, plain = [], 0, False

        def __init__(s, *a, **k):
            super().__init__(*a, **k)
            s.drape = Cloth.plan.pop(0) if Cloth.plan else []
            s.big = np.zeros((s.h, s.w), bool)

        def lit(s, m, *a, **k):
            m = super().lit(m, *a, **k); s.big[m] = m.sum() > 140 * s.k * s.k; return m

        def flat(s, m, step):
            s.big[m] = False; return super().flat(m, step)

        def fold(s, *a): pass

        def step(s, m, d):
            if not Cloth.plain: super().step(m, d)

        def render(s, L, low):
            g = super().render(L, low); s.up = Cloth.rise
            ok = s.big & (s.own == 0) & (g >= 40) & (g <= 166); add = np.zeros(g.shape, int)
            yy, xx = np.mgrid[:s.h, :s.w] + .5
            for pts, wide in s.drape:
                q = [s.P(c) for c in op.curve(pts, False, 8)]; n = len(q) - 1
                best = np.full(g.shape, 99.); side = np.zeros(g.shape); at = np.zeros(g.shape)
                for i in range(n):
                    (x0, y0), (x1, y1) = q[i], q[i + 1]; dx, dy = x1 - x0, y1 - y0; k = dx * dx + dy * dy + 1e-6
                    t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / k, 0, 1); ex, ey = xx - x0 - t * dx, yy - y0 - t * dy
                    d = np.hypot(ex, ey); m = d < best
                    best[m] = d[m]; side[m] = np.sign(ex[m] * dy - ey[m] * dx) if dy else 0; at[m] = (i + t[m]) / n
                w = wide * (1 - .55 * at)                                 # 往下越来越细
                lee = side * (1 if q[-1][1] > q[0][1] else -1) * -L       # 背光那边是暗槽
                add[ok & (best <= w) & (lee >= 0)] = -3
                add[ok & (best <= 1.0) & (lee < 0) & (at < .9)] = 2
            at = np.clip(np.round((g - 40) / 18.0).astype(int) + add, 0, 7)
            return np.where(ok & (add != 0), op.STEPS[at], g)

    def dressed(fn, plans, up, plain=False):
        """画一只穿着长褶衣服的：plans 按它里头用到的几块画布的先后给。"""
        keep, op.Fig = op.Fig, Cloth
        Cloth.plan, Cloth.rise, Cloth.plain = list(plans), up, plain
        try:
            return fn()
        finally:
            op.Fig = keep; Cloth.plan = []

    SKIRT = [([(-9, 43), (4, 42), (13, 37), (14, 24), (12, 13)], 2.0), ([(-4, 44), (9, 43), (17, 38), (19, 26), (18, 13)], 2.2), ([(-11, 38), (-2, 38), (6, 36)], 1.6)]
    CUT = dict(
        ibex=[[([(-6, 66), (-9, 55), (-8, 40)], 2.4), ([(-3, 64), (-6, 54), (-4, 40)], 2.0), ([(2, 68), (5, 58), (5, 50)], 2.0), ([(-1, 66), (-3, 56), (-1, 48), (3, 45)], 1.8), ([(-9, 60), (-13, 48), (-12, 40)], 1.4), ([(2, 44), (1, 40)], 1.6)]],
        heron=[[([(-6, 66), (-13, 54), (-18, 38)], 2.2), ([(-3, 65), (-8, 52), (-12, 38)], 2.2), ([(1, 60), (-2, 50), (-6, 41)], 1.8), ([(4, 70), (8, 60), (7, 50), (3, 42)], 2.0)]],
        toad=[[([(-7, 35), (-15, 26), (-16, 13)], 2.4), ([(-4, 34), (-10, 26), (-11, 16)], 2.2), ([(-1, 33), (-5, 26), (-5, 19)], 2.0)]],
        mice=[[([(-28, 18), (-30, 10), (-31, 4)], 1.4), ([(-26, 18), (-25, 10), (-25, 4)], 1.4)],
              [([(-4, 40), (-9, 26), (-12, 8)], 2.4), ([(-1, 38), (-4, 24), (-6, 6)], 2.2), ([(3, 38), (3, 24), (1, 6)], 2.2), ([(6, 24), (8, 14), (8, 6)], 1.8)]],
        tortoise=[[([(-8, 51), (-19, 42), (-24, 26), (-23, 14)], 2.2), ([(-4, 50), (-13, 40), (-17, 25), (-15, 11)], 2.4), ([(0, 48), (-6, 37), (-8, 23), (-6, 9)], 2.4), ([(5, 44), (3, 34), (3, 20), (4, 10)], 2.2)]])

    def legs(kind):
        s = Cloth(); s.drape = SKIRT if kind == "ibex" else [([(-10, 43), (-2, 41), (5, 37)], 1.8), ([(-13, 38), (-6, 37), (0, 35)], 1.4)]
        for x, amb in ((4, .2), (0, .45)) if kind == "ibex" else ((8, .2), (0, .45)):
            if kind == "ibex":
                s.lit(s.tube([(-6, 37), (15 + x, 37)], 5.2, 3.6), amb, .6)
                s.lit(s.tube([(15 + x, 36), (13 + x, 20), (15 + x, 5)], 3, 1.7), amb, .5)
                s.lit(s.shape([(12.6 + x, 5), (17 + x, 5), (19.6 + x, -.5), (12.2 + x, -.5)], True), amb, .5, 0)
            else:
                s.lit(s.tube([(-6, 37), (20 + x, 38)], 4.2, 2), amb, .6)
                s.lit(s.tube([(20 + x, 38), (15 + x, 20), (16 + x, 3)], 1.7, 1.3), amb, 0)
                s.lit(s.shape([(13 + x, -.5), (13 + x, 2.4), (18 + x, 2.6), (27 + x, .8), (27 + x, -.5)], True), amb, .3, 0)
        if kind == "ibex":                                            # 大衣盖住大腿，从膝盖垂到小腿
            m = s.shape([(-13, 34), (-12, 44), (6, 45), (16, 43), (21, 37), (22, 24), (23, 11), (16, 10), (10, 11), (10, 24), (7, 31), (-6, 32)])
            s.lit(m, .54, 1.2)
        else:
            m = s.shape([(-15, 33), (-13, 44), (3, 44), (9, 39), (2, 34)])
            s.lit(m, .5, 1.1)
        s.core |= m; s.big[m] = True
        return s.finish(3)

    def hare(pose, up):
        """站台那只兔子是坐在矮凳上的，搬到车里屁股会沉到椅面底下，耳朵贴着背又像马。这里重摆：下摆收在椅面上，
        脸短、腮鼓，一只耳朵半竖着，一只折下来。"""
        s = Cloth(); Cloth.rise = up
        s.drape = SKIRT + [([(-2, 67), (-9, 56), (-10, 38)], 2.4), ([(1, 66), (-5, 54), (-6, 38)], 2.2), ([(3, 62), (-1, 52), (-1, 40)], 1.8), ([(6, 63), (6, 52), (3, 44)], 2.0), ([(8, 58), (9, 50), (8, 46)], 1.6)]
        for x, amb in ((3, .18), (0, .42)):
            s.lit(s.tube([(-4, 39), (17 + x, 39)], 5, 4), amb, .6)
            s.lit(s.tube([(17 + x, 38), (15 + x, 5)], 3.6, 2.2), amb, .5)
            s.lit(s.shape([(11 + x, -.5), (11 + x, 4.2), (18 + x, 4.2), (28 + x, 1.4), (28 + x, -.5)], True), amb, .6, 0)
        s.up = up
        n = {0: 0, 1: 0, 2: 3, 3: -2}[pose]; e = {0: 0, 1: 1, 2: -2, 3: 2}[pose]
        coat = s.shape([(-2, 70), (6, 66), (9, 54), (12, 42), (6, 35), (-13, 35), (-15, 46), (-13, 60)])
        s.lit(s.tube([(1, 76 + n), (-5, 86 + n * .6), (-13, 93 + e), (-19, 94 + e)], 2.2, 2.6), .2, .6)          # 远处那只耳朵半竖着
        s.lit(coat, .56, 1.3)
        lap = s.shape([(-14, 35), (-13, 41), (-2, 44), (13, 44), (21, 39), (22, 26), (23, 13), (16, 12), (10, 13), (10, 25), (8, 34)])
        s.lit(lap, .5, 1.0); s.big[lap] = True
        s.lit(s.shape([(-1, 66), (-2, 73 + n * .6), (3, 80 + n), (10, 80 + n), (15, 75 + n), (17, 70 + n), (14, 66 + n), (7, 63)]), .6, 1.1)
        s.lit(s.oval(8, 69 + n * .8, 5, 4.2), .66, .8)                                                         # 腮
        s.flat(s.oval(10, 75 + n, 1.3, 1.5), 0); s.flat(s.oval(16.4, 71 + n, 1, 1), 1)
        s.lit(s.shape([(-7, 65), (-4, 72), (4, 69), (8, 64), (1, 60)]), .64, .8)                                # 围脖
        ear = s.shape([(3, 79 + n), (-1, 84 + n), (-8, 85 + n * .5), (-15, 79), (-18, 68 + e), (-17, 59 + e), (-13, 58 + e), (-11, 67), (-7, 75), (-2, 75 + n)])
        s.lit(ear, .64, 1.0); s.big[ear] = False
        s.lit(s.tube([(-6, 60), (-3, 48), (13, 45)], 4, 2.6), .6, .9)
        s.flat(s.oval(14, 44.6, 2.8, 2), 5)
        return s.finish(26)

    rows = []
    for name in ("ibex", "heron", "hare", "toad", "mice", "tortoise"):
        fr = []
        for pose, up in ((0, 0), (1 if name != "heron" else 0, 1), (2 if name != "heron" else 3, 0), (3, 0)):
            if name == "ibex":
                a = sit(dressed(lambda: op.ibex(None, 1.0, pose, up), CUT[name], up), 40, legs("ibex"))
            elif name == "heron":
                a = sit(dressed(lambda: op.heron(None, 1.0, pose, up), CUT[name], up), 40, legs("heron"))
            elif name == "hare":
                a = hare(pose, up)
            elif name == "toad":
                b = dressed(lambda: op.toad(None, 1.0, pose, up, True), CUT[name], up)
                a = np.zeros_like(b); a[:H - 34] = b[34:]
            elif name == "mice":
                a = dressed(lambda: op.mice(None, 1.0, pose, up), CUT[name], up)
            else:
                a = dressed(lambda: op.tortoise(None, 1.0, pose, up), CUT[name], up, True)
            fr.append(a[:H, :W])
        rows.append(np.concatenate(fr, 1))
    save(np.concatenate(rows), "riders")


# ================================================================ 站台上的售票机、读卡器

def soak(p, f, runs, ledges):
    """法务部那台：石头换成冷灰绿，铜换成发绿的旧铜，再淋上雨。灯和纸不变。runs：(哪一列, 从哪, 到哪, 差几拍)，水顺着往下爬。"""
    for a, b in (("S", "L"), ("B", "V")): p.k[p.k == KEYS.index(a)] = KEYS.index(b)
    wet = np.isin(p.k, [KEYS.index("L"), KEYS.index("V")]) & ~p.fix
    for x0, x1, y in ledges:                                          # 朝天的边积着水，最亮
        p.shade(wet & p.box(x0, y, x1 - x0, 1), 2)
    wide = np.floor((p.xx * .55 + p.yy) / 9) % 4 == 1                 # 路灯在湿石头上的一片斜反光
    p.shade(wet & wide & (p.k == KEYS.index("L")), 1)
    for x, y0, y1, o in runs:                                         # 一道连着的水痕，头上那滴最亮
        p.shade(wet & p.box(x, y0, 1, y1 - y0), 2)
        h = y0 + (y1 - y0) * ((f + o) % 4 + 1) // 4
        p.shade(wet & p.box(x, max(y0, h - 5), 1, 5), 2); p.shade(wet & p.box(x, h - 1, 1, 1), 3)


def kiosk(rain=False):
    """kiosk.png：14 格 52×80。0..3 待机（屏上一盏一盏走灯），4..7 有人走近（屏全亮，投币口亮），8..13 出票。机身 40×72。"""
    frames = []; tail = "_law" if rain else ""
    for f in range(14):
        p = Pic(52, 80)
        near, out = f >= 4, f >= 8
        x, y = 6, 8
        p.poly([(x + 4, y + 6), (x + 36, y + 6), (x + 38, y + 10), (x + 38, 77), (x + 2, 77), (x + 2, y + 10)], "S", 6)
        body = p.k >= 0
        p.stone(body, 7, 12, (90, 70), shine=1, seam=False)
        for a, w_ in ((20, 9), (33, 3), (58, 12)):                    # 斜着扫过的反光，和整屏那张同一块石头
            p.shade(body & p.pm([(x + a, y + 8), (x + a + w_, y + 8), (x + a + w_ - 40, 78), (x + a - 40, 78)]), 1)
        for q in (33, 48):                                            # 石缝：一道暗，下面一道亮唇
            p.r(x + 2, y + q, 36, 1, "S", 4); p.r(x + 2, y + q + 1, 36, 1, "S", 8)
        p.shade(body & (p.yy > y + 48), -1)
        p.r(x + 2, y + 9, 2, 60, "S", 10); p.r(x + 34, y + 9, 4, 60, "S", 3); p.r(x + 33, y + 9, 1, 60, "S", 4)
        p.poly([(x + 6, y + 6), (x + 34, y + 6), (x + 29, y + 1), (x + 11, y + 1)], "B", 3)       # 顶上一把铜扇
        p.fan(x + 20, y + 7, 12, 0, 180, 7, hi=6)
        p.r(x + 2, y + 6, 36, 2, "B", 5); p.r(x + 2, y + 6, 36, 1, "B", 7); p.r(x + 2, y + 8, 36, 1, "B", 1)
        # 屏
        p.frame(x + 6, y + 11, 28, 21, 2)
        p.r(x + 8, y + 13, 24, 17, "G", 3 if near else 1)
        pts = [(20, 16), (20, 21), (11, 26), (29, 26)]
        for (a, b), (c, d) in (((20, 16), (20, 21)), ((20, 21), (11, 26)), ((20, 21), (29, 26)), ((11, 26), (29, 26))):
            p.line(x + a, y + b, x + c, y + d, "A", 5 if near else 4 if rain else 2, fix=True)
        for i, (a, b) in enumerate(pts):
            on = near or f == i
            p.r(x + a - 1, y + b - 1, 3, 3, "A", 7 if on else 6 if rain else 3, True)
        for q in range(6):                                            # 玻璃反光：两块斜的
            p.shade(p.box(x + 27 - q, y + 13 + q, 3, 1), 2); p.shade(p.box(x + 24 - q, y + 13 + q, 1, 1), 2)
        if near:                                                      # 屏亮了，光落在下面的石头和铜上
            p.shade(p.pm([(x + 6, y + 33), (x + 34, y + 33), (x + 37, y + 40), (x + 3, y + 40)]), 1)
        # 投币口、按键、出票口
        p.r(x + 7, y + 35, 11, 12, "B", 3); p.r(x + 7, y + 35, 11, 1, "B", 6); p.r(x + 7, y + 35, 1, 12, "B", 5); p.r(x + 17, y + 36, 1, 11, "B", 1)
        p.r(x + 12, y + 37, 1, 6, "G", 0, True); p.r(x + 11, y + 44, 3, 1, "A", 7 if near else 3, True)
        p.r(x + 21, y + 35, 12, 5, "B", 4); p.r(x + 21, y + 35, 12, 1, "B", 7); p.r(x + 21, y + 39, 12, 1, "B", 1)
        p.r(x + 21, y + 42, 12, 5, "S", 3); p.r(x + 21, y + 42, 12, 1, "S", 1); p.r(x + 22, y + 44, 10, 1, "A", 6 if near else 2, True)
        p.r(x + 5, y + 50, 30, 12, "B", 3); p.r(x + 5, y + 50, 30, 1, "B", 6); p.r(x + 5, y + 61, 30, 1, "B", 1); p.r(x + 5, y + 50, 1, 12, "B", 5)
        p.r(x + 8, y + 52, 24, 8, "S", 2); p.r(x + 8, y + 52, 24, 2, "S", 0); p.r(x + 26, y + 54, 6, 4, "S", 1)       # 槽里看得见后壁和铜托
        p.shade(p.pm([(x + 8, y + 54), (x + 16, y + 54), (x + 12, y + 58), (x + 8, y + 58)]), 1); p.r(x + 8, y + 58, 24, 2, "B", 2); p.r(x + 8, y + 58, 24, 1, "B", 4)
        if near:
            p.r(x + 8, y + 52, 24, 1, "A", 3, True)
        if out:
            n = [1, 3, 5, 6, 8, 8][f - 8]
            p.r(x + 12, y + 53, 16, n, "N", 7, True); p.r(x + 12, y + 53, 2, n, "B", 4, True); p.r(x + 12, y + 53, 16, 1, "A", 4, True)
            if n > 4: p.r(x + 16, y + 56, 9, 1, "B", 3, True)
        # 底座
        p.r(x, 73, 40, 5, "S", 4); p.r(x, 73, 40, 1, "S", 9); p.r(x, 77, 40, 1, "S", 1); p.r(x + 34, 74, 6, 3, "S", 2)
        p.r(x + 4, 70, 32, 2, "B", 4); p.r(x + 4, 70, 32, 1, "B", 6)
        if rain:
            soak(p, f, [(x + 4, y + 12, y + 47, 0), (x + 19, y + 34, y + 50, 2), (x + 34, y + 20, y + 62, 1), (x + 36, y + 9, y + 40, 3), (x + 29, y + 62, y + 69, 0)],
                 [(x + 2, x + 38, y + 6), (x + 6, x + 34, y + 11), (x + 5, x + 35, y + 50), (x, x + 40, 73)])
            p.r(x + 8, y + 13, 24, 1, "A", 3 if near else 2, True); p.r(x + 8, y + 30, 24, 1, "A", 5 if near else 3, True); p.r(x + 10, y + 32, 20, 1, "A", 3 if near else 1, True)    # 屏的暖光落在下面那道沿上
        frames.append(p.out())
    save(np.concatenate(frames, 1), "kiosk" + tail)
    # 门边的读卡器：10 格 16×30。0 等票，1 有票（灯绿），2..6 票插进去打孔，7..9 灯闪一下
    frames = []
    for f in range(10):
        p = Pic(16, 30)
        p.r(3, 3, 10, 24, "S", 6); p.r(3, 3, 2, 24, "S", 9); p.r(11, 3, 2, 24, "S", 3)
        p.shade(p.pm([(4, 20), (12, 8), (12, 13), (4, 26)]), 2)
        p.r(2, 1, 12, 3, "B", 4); p.r(2, 1, 12, 1, "B", 7); p.r(2, 25, 12, 3, "B", 3); p.r(2, 25, 12, 1, "B", 6)
        p.r(5, 6, 6, 4, "G", 1); p.r(6, 7, 4, 2, "A", 2 if f == 0 else (7 if f != 8 else 4), True)
        p.r(3, 13, 10, 6, "B", 3); p.r(3, 13, 10, 1, "B", 6); p.r(4, 16, 8, 1, "G", 0, True)
        if 2 <= f <= 6:
            n = [7, 5, 3, 5, 8][f - 2]
            p.r(5, 17, 6, n, "N", 7, True); p.r(5, 17 + n - 1, 6, 1, "N", 5, True)
            if f >= 5: p.r(8, 17 + n - 3, 1, 1, "G", 0, True)
        if rain: soak(p, f, [(4, 4, 24, 0), (11, 5, 13, 2)], [(2, 14, 1), (3, 13, 13), (2, 14, 25)])
        frames.append(p.out())
    save(np.concatenate(frames, 1), "reader" + tail)


# ================================================================ 整屏的售票机

NODES = {"terminal": (168, 66), "central": (168, 116), "visit": (78, 164), "law": (258, 164)}
# 六条线，折角 45 度。每条从前一站到后一站
WAYS = {
    "terminal-central": [(168, 66), (168, 116)],
    "terminal-visit": [(168, 66), (54, 66), (38, 82), (38, 148), (54, 164), (78, 164)],
    "terminal-law": [(168, 66), (282, 66), (298, 82), (298, 148), (282, 164), (258, 164)],
    "central-visit": [(168, 116), (94, 116), (78, 132), (78, 164)],
    "central-law": [(168, 116), (242, 116), (258, 132), (258, 164)],
    "visit-law": [(78, 164), (258, 164)],
}
MAP = (20, 47, 296, 149)                 # 线路图的玻璃
LCD = (336, 47, 122, 66)                 # 票价和钱
WHEEL = (366, 153, 27)                   # 看得见齿轮的圆窗
COIN = (411, 125, 47, 55)                # 投币的铜板
KEY = (336, 192, 122, 26)                # 买票的大键
TRAY = (70, 212, 196, 50)                # 出票口


def panel():
    p = Pic(480)
    rng = np.random.default_rng(2)
    # 墙：暗紫红的抛光石板，只在两边和顶上露一点
    p.stone(p.box(0, 0, 480, 270), 4, 3, (74, 54), k="W", shine=2)
    p.shade(p.yy > 200, -1)
    # 机身：淡蓝磨光石，肩膀一级级退上去
    sh = p.pm([(5, 270), (5, 32), (24, 32), (24, 20), (116, 20), (116, 8), (364, 8), (364, 20), (456, 20), (456, 32), (475, 32), (475, 270)])
    around = sh.copy()
    for i in range(3):
        around |= np.roll(around, 1, 0) | np.roll(around, -1, 0) | np.roll(around, 1, 1) | np.roll(around, -1, 1)
    p.shade(around & ~sh, -3)
    p.stone(sh, 7, 21, (112, 62), shine=2)
    p.shade(sh & (p.yy > 206), -1); p.shade(sh & (p.yy > 238), -1)
    inner = sh.copy()
    for i in range(4):                                                # 沿着轮廓一道铜边：左、上受光
        q = inner & np.roll(inner, 1, 0) & np.roll(inner, -1, 0) & np.roll(inner, 1, 1) & np.roll(inner, -1, 1)
        q[-1] = inner[-1]
        e = inner & ~q
        lit = e & (~np.roll(inner, 1, 0) | ~np.roll(inner, 1, 1))
        p.put(e, "B", (3, 2, 4, 1)[i]); p.put(lit, "B", (5, 7, 4, 2)[i])
        inner = q
    e = inner & ~np.roll(inner, 1, 0); p.shade(np.roll(e, 0, 0) & sh, -3)
    # 招牌：深色珐琅，两边铜扇
    x, y, w, h = 146, 14, 188, 22
    p.fan(145, 36, 24, 90, 180, 6); p.fan(335, 36, 24, 0, 90, 6)
    p.frame(x, y, w, h, 3); p.r(x + 3, y + 3, w - 6, h - 6, "W", 1)
    p.shade(p.pm([(x + 18, y + 3), (x + 44, y + 3), (x + 30, y + h - 3), (x + 4, y + h - 3)]), 1)
    # 线路图
    x, y, w, h = MAP
    p.r(x - 7, y - 7, w + 14, h + 14, "S", 3); p.r(x - 7, y + h + 6, w + 14, 1, "S", 10); p.r(x + w + 6, y - 7, 1, h + 14, "S", 9)
    p.frame(x - 6, y - 6, w + 12, h + 12, 6)
    p.r(x, y, w, h, "G", 1)
    for a, b, d in ((8, 40, 1), (52, 9, 1), (178, 58, 1), (246, 14, 1)):  # 玻璃上一块块斜反光
        p.shade(p.box(x, y, w, h) & p.pm([(x + a + 60, y), (x + a + b + 60, y), (x + a + b - 24, y + h), (x + a - 24, y + h)]), d)
    p.shade(p.box(x, y, w, 2), -1); p.shade(p.box(x, y, 2, h), -1)
    m = p.box(x, y, w, h)
    # 底图：玻璃背面浅浅刻着这座城，只比玻璃亮一档，看得见又不抢线路
    for name, dx, dy, d in (("mall_midfar", 120, 18, 1), ("mall_mid", 40, 34, 1)):
        c = rgba(OUT / f"{name}.png")
        on = np.zeros((270, 480), bool); on[dy:] = c[:270 - dy, dx:dx + 480, 3] > 0
        lv = np.zeros((270, 480), int); lv[dy:] = c[:270 - dy, dx:dx + 480, 0] // 16
        on &= m & (p.yy < y + h - 3)
        p.shade(on, d)
        hot = on & (lv >= 12)                                         # 只留成段的亮边，零星的点会连成点线
        run = np.min([np.roll(hot, k, 1) for k in range(4)], 0).astype(bool)
        p.shade(np.max([np.roll(run, -k, 1) for k in range(4)], 0).astype(bool), 1)
    q = np.full((270, 480), 99.0); side = np.zeros((270, 480))        # 线槽：铜的，没亮的灯丝埋在里面。按离线多远上色，转角才接得上
    for pts in WAYS.values():
        for (a, b), (c, d) in zip(pts, pts[1:]):
            n = np.hypot(c - a, d - b); ux, uy = (c - a) / n, (d - b) / n
            t = np.clip((p.xx - a) * ux + (p.yy - b) * uy, 0, n)
            ex, ey = p.xx - a - t * ux, p.yy - b - t * uy
            e = np.hypot(ex, ey)
            k = e < q
            q = np.where(k, e, q); side = np.where(k, ex * .6 + ey, side)
    p.put(q < 4.2, "G", 0)
    p.put(q < 3.2, "B", np.where(side < 0, 4, 1)); p.put(q < 1.6, "B", np.where(side < -.4, 1, 2)); p.put(q < .8, "A", 1)
    for a, b in ((x + 5, y + 5), (x + w - 8, y + 5), (x + 5, y + h - 8), (x + w - 8, y + h - 8)):
        p.r(a, b, 3, 3, "B", 5); p.r(a, b, 2, 1, "B", 7); p.r(a + 2, b + 2, 1, 1, "B", 1)
    # 数字屏
    x, y, w, h = LCD
    p.r(x - 6, y - 6, w + 12, h + 12, "S", 3); p.frame(x - 5, y - 5, w + 10, h + 10, 5)
    p.r(x, y, w, h, "G", 1); p.r(x, y, w, 2, "G", 0)
    p.shade(p.pm([(x + 86, y), (x + 108, y), (x + 74, y + h), (x + 52, y + h)]) & p.box(x, y, w, h), 1)
    for i in (1, 2):
        p.r(x + 5, y + i * 22 - 1, w - 10, 1, "B", 2)
    # 圆窗：里头的齿轮另画
    x, y, r_ = WHEEL
    p.put(p.disc(x + 1, y + 2, r_ + 6), "S", 3)
    for i, v in enumerate((3, 5, 4, 2, 1)):
        d = p.disc(x, y, r_ + 5 - i)
        lit = (p.xx - x) + (p.yy - y) < 0
        p.put(d, "B", np.where(lit, (4, 7, 5, 3, 1)[i], (2, 3, 4, 5, 6)[i]))
    p.put(p.disc(x, y, r_), "G", 0)
    for i in range(8):                                                # 八颗铆钉
        a = np.pi * (i + .5) / 4
        q, t = round(x + np.cos(a) * (r_ + 2.5)), round(y + np.sin(a) * (r_ + 2.5))
        p.r(q - 1, t - 1, 2, 2, "B", 6); p.r(q, t, 1, 1, "B", 1)
    # 投币口
    x, y, w, h = COIN
    p.r(x - 1, y - 1, w + 3, h + 3, "S", 3)
    p.stone(p.box(x, y, w, h), 3, 8, (400, 400), k="B", shine=1, seam=False)
    p.shade(p.pm([(x, y), (x + 34, y), (x + 8, y + 34), (x, y + 34)]), 1)                 # 左上迎着光，右下背着，手摸亮的一圈在投币口边上
    p.shade(p.pm([(x + w, y + 24), (x + w, y + h), (x + 12, y + h)]), -1)
    p.shade(p.disc(x + w // 2, y + 26, 17) & ~p.disc(x + w // 2, y + 26, 15.4), 1)
    p.r(x, y, w, 1, "B", 7); p.r(x, y, 1, h, "B", 5); p.r(x + w - 1, y, 1, h, "B", 1); p.r(x, y + h - 1, w, 1, "B", 1); p.r(x + 2, y + 2, w - 4, 1, "B", 2); p.r(x + 2, y + h - 4, w - 4, 1, "B", 5)
    for a, b in ((x + 4, y + 5), (x + w - 7, y + 5), (x + 4, y + h - 8), (x + w - 7, y + h - 8)):
        p.r(a, b, 3, 3, "B", 5); p.line(a, b + 2, a + 2, b, "B", 1)
    cx = x + w // 2
    p.put(p.disc(cx, y + 26, 13), "B", 2); p.put(p.disc(cx, y + 26, 12), "B", np.where(p.xx + p.yy < cx + y + 24, 5, 4)); p.put(p.disc(cx, y + 26, 9), "B", 3)
    p.r(cx - 3, y + 14, 6, 25, "B", 1); p.r(cx - 3, y + 14, 1, 25, "B", 0); p.r(cx + 2, y + 14, 1, 25, "B", 6)
    p.r(cx - 1, y + 16, 2, 21, "G", 0, True)
    # 键座
    x, y, w, h = KEY
    p.r(x - 5, y - 5, w + 10, h + 10, "S", 3); p.r(x - 4, y - 4, w + 8, h + 8, "S", 1); p.r(x - 4, y + h + 4, w + 8, 1, "S", 9)
    # 出票口：铜嘴，里面黑
    x, y, w, h = TRAY
    p.r(x - 8, y - 6, w + 16, h + 14, "S", 3); p.frame(x - 7, y - 5, w + 14, h + 12, 5)
    p.r(x - 2, y, w + 4, h + 2, "G", 0)
    # 槽里不是一块黑：后壁是压过的深石，上头的唇把光挡住，左边漏进一块斜光，槽底是磨亮的铜托
    p.stone(p.box(x - 2, y + 9, w + 4, h - 13), 2, 21, (66, 60), shine=1, slope=.6)
    p.shade(p.box(x - 2, y + 9, w + 4, 6), -1); p.shade(p.box(x - 2, y + 9, w + 4, 3), -1); p.shade(p.box(x + w - 12, y + 9, 14, h), -1)
    p.shade(p.pm([(x - 2, y + 20), (x + 30, y + 13), (x + 58, y + 13), (x + 12, y + h - 4), (x - 2, y + h - 4)]), 1)
    p.poly([(x - 2, y + h - 11), (x + w + 2, y + h - 11), (x + w + 2, y + h - 4), (x - 2, y + h - 4)], "B", 1)
    p.r(x - 2, y + h - 11, w + 4, 1, "B", 4); p.shade(p.pm([(x + 20, y + h - 11), (x + 74, y + h - 11), (x + 60, y + h - 4), (x + 6, y + h - 4)]), 1)
    p.r(x - 2, y, w + 4, 9, "B", 3); p.r(x - 2, y, w + 4, 1, "B", 6); p.r(x - 2, y + 8, w + 4, 1, "B", 1)
    p.r(x + 20, y + 4, w - 40, 3, "G", 0, True); p.r(x + 20, y + 7, w - 40, 1, "B", 6)
    p.shade(p.pm([(x + 120, y + 9), (x + 150, y + 9), (x + 116, y + h + 2), (x + 86, y + h + 2)]), 1)
    # 铭牌：按键说明写在这上头
    p.r(281, 230, 184, 34, "S", 3); p.frame(282, 230, 182, 33, 2, 5); p.r(284, 232, 178, 29, "W", 1)
    p.shade(p.pm([(380, 232), (410, 232), (392, 261), (362, 261)]), 1)
    p.stains(rng, 12, 40, 6, 160, 3)
    save(p.out(), "panel")
    # 出票口下沿单独一层，票从它后面滑出来
    q = Pic(480)
    q.k[:] = p.k; q.v[:] = p.v; q.fix[:] = p.fix
    x, y, w, h = TRAY
    q.cut(~((q.yy >= y + h - 4) & q.box(x - 7, 0, w + 14, 270)))
    q.r(x - 2, y + h - 4, w + 4, 1, "B", 7); q.r(x - 2, y + h - 3, w + 4, 3, "B", 4); q.r(x - 2, y + h, w + 4, 2, "B", 2)
    save(q.out(), "panel_lip")
    # 大键：松着、按下、暗着
    fr = []
    x, y, w, h = KEY
    for st in range(3):
        k = Pic(w, h)
        dy, hh = (0, h) if st != 1 else (3, h - 3)
        lo = 2 if st == 2 else 0
        k.r(0, 0, w, h, "S", 1)
        k.stone(k.box(0, dy, w, hh), 4 - lo, 31, (900, 900), k="B", shine=1 if lo else 1, seam=False)
        k.r(0, dy, w, 1, "B", 7 - lo); k.r(0, dy + 1, w, 1, "B", 6 - lo); k.r(0, dy, 1, hh, "B", 6 - lo); k.r(w - 1, dy, 1, hh, "B", 1)
        if st != 1:
            k.r(0, h - 4, w, 4, "B", 1); k.r(0, h - 5, w, 1, "B", 2)
        k.r(5, dy + 4, w - 10, hh - 12 if st != 1 else hh - 8, "W", 2 if st != 2 else 1); k.r(5, dy + 4, w - 10, 1, "W", 0)
        fr.append(k.out())
    save(np.concatenate(fr, 1), "key")


def gears():
    """圆窗里的齿轮和纸卷，12 帧转一个齿距的整数倍，首尾接得上。"""
    _, _, R = WHEEL
    n = 2 * R + 1
    fr = []
    for f in range(12):
        p = Pic(n, n)
        c = R + .5
        p.put(p.disc(c, c, R), "G", 1); p.shade(p.pm([(30, 0), (44, 0), (18, n), (4, n)]), 1)
        def gear(x, y, r, teeth, a, v):
            d = np.hypot(p.xx + .5 - x, p.yy + .5 - y); t = np.arctan2(p.yy + .5 - y, p.xx + .5 - x) - a
            tooth = np.cos(t * teeth) > 0
            m = (d < r - 2) | ((d < r) & tooth)
            lit = (p.xx - x) + (p.yy - y) < 0
            p.put(m, "B", np.where(lit, v + 1, v)); p.put(m & (d > r - 3.4) & (d < r - 2), "B", np.where(lit, v + 2, v - 1))
            hole = (d > r * .32) & (d < r * .68) & (np.cos(t * 5) > .15)
            p.put(hole, "G", 0)
            p.put(d < r * .24, "B", v + 2); p.put(d < r * .1, "B", 1)
        a = f / 12 * 2 * np.pi / 14 * 2
        gear(18, 21, 15, 14, a, 3); gear(39, 33, 10.5, 10, -a * 1.4 + .16, 4)
        # 纸带：从上头的纸卷绕下来，穿过两个小滚子往出票口走
        p.put(p.disc(42, 13, 8), "N", 5); p.put(p.disc(42, 13, 6), "N", 6); p.put(p.disc(42, 13, 2.4), "B", 2)
        q = np.hypot(p.xx + .5 - 42, p.yy + .5 - 13); s_ = (np.arctan2(p.yy + .5 - 13, p.xx + .5 - 42) - f * np.pi / 6) % (2 * np.pi)
        p.put((q < 7) & (q > 3) & (s_ < .5), "N", 3)
        p.r(47, 14, 4, 32, "N", 6); p.r(47, 14, 1, 32, "N", 7); p.r(50, 14, 1, 32, "N", 4)
        p.poly([(51, 44), (51, 48), (22, 56), (18, 52)], "N", 5)
        for i in range(4):                                            # 纸带上的孔往下走
            y = 15 + (i * 9 + f * 9 / 12) % 32
            p.r(48, int(y), 2, 2, "B", 1)
        p.put(p.disc(48.5, 46.5, 3.6), "B", 3); p.put(p.disc(48, 46, 2.4), "B", 6)
        p.cut(~p.disc(c, c, R))
        p.shade(p.disc(c, c, R) & ~p.disc(c + 1.5, c + 2, R - 1), -2)
        fr.append(p.out())
    save(np.concatenate(fr, 1), "gears")


ICON = {                                  # 9×9
    "terminal": ["..#####..", ".#.....#.", "#..###..#", "#.#...#.#", "#.#.#.#.#", "#.#...#.#", "#..###..#", ".#.....#.", "..#####.."],
    "central": ["....#....", "....#....", "...###...", "...#.#...", "..#####..", "..#.#.#..", ".#######.", ".#.#.#.#.", "#########"],
    "visit": ["#########", "#.#.#.#.#", "#.#.#.#.#", "#.#.#.#.#", "#########", "#.#.#.#.#", "#.#.#.#.#", "#.#.#.#.#", "#########"],
    "law": ["...###...", ".#######.", ".#..#..#.", "#.#.#.#.#", "###.#.###", "....#....", "....#....", "....#....", "..#####.."],
}


def medals():
    """站点的铜章，每站一行，四格 25×25：平时、本站、选中、停用。"""
    rows = []
    for n in ("terminal", "central", "visit", "law"):
        fr = []
        for st in range(4):
            p = Pic(25, 25)
            c = 12.5
            lit = p.xx + p.yy < 24
            hi = st == 2
            for i, r_ in enumerate((11, 10, 9, 8)):
                p.put(p.disc(c, c, r_), "B", np.where(lit, (4, 7, 5, 2)[i], (1, 3, 5, 4)[i]) - (2 if st == 3 else 0))
            p.put(p.disc(c, c, 7.6), *(("A", 5) if hi else ("S", 5) if st == 1 else ("W", 3) if st == 0 else ("I", 3)))
            p.shade(p.disc(c, c, 7.6) & p.pm([(8, 5), (14, 5), (8, 20), (2, 20)]), 1)
            ic = np.array([[ch == "#" for ch in row] for row in ICON[n]])
            m = np.zeros((25, 25), bool); m[8:17, 8:17] = ic
            p.put(m, *(("B", 0) if hi else ("B", 7) if st == 1 else ("B", 5) if st == 0 else ("I", 7)))
            if st == 3:
                p.line(6, 18, 18, 6, "W", 9, 2)
            fr.append(p.out())
        rows.append(np.concatenate(fr, 1))
    save(np.concatenate(rows), "medals")


def paper():
    """车票 150×52，字由脚本写。ticket_hole 是打过孔的。欠条是同一张票换成红边。硬币 8 帧。"""
    for name, band in (("ticket", "B"), ("ticket_owed", "W")):
        p = Pic(150, 58)
        m = p.box(0, 0, 150, 58)
        for a, b in ((0, 0), (149, 0), (0, 57), (149, 57)):
            m &= ~p.disc(a + .5, b + .5, 4)
        p.put(m, "N", 7)
        p.shade(m & p.pm([(40, 0), (64, 0), (40, 58), (16, 58)]), -1)
        p.shade(m & (p.yy > 54), -1); p.shade(m & (p.xx > 146), -1)
        n = lambda v: v if band == "B" else v + 4
        p.put(m & p.box(0, 0, 150, 16), band, n(3)); p.put(m & p.box(0, 0, 150, 1), band, n(5)); p.put(m & p.box(0, 15, 150, 1), band, n(1))
        p.shade(m & p.box(0, 0, 150, 15) & p.pm([(90, 0), (118, 0), (108, 16), (80, 16)]), 1)
        e = m & p.box(3, 18, 144, 37) & ~p.box(4, 19, 142, 35); p.put(e, "N", 4)
        p.line(110, 19, 110, 53, "N", 4)                              # 副券的折线
        p.fan(130, 51, 13, 0, 180, 7, k="N", lo=4, hi=6)
        p.cut(~m)
        save(p.out(), name)
    fr = []
    for f in range(8):
        p = Pic(17, 17)
        w = abs(np.cos(f / 8 * np.pi)) * 7.5
        if w < 1.2:
            p.r(7, 1, 2, 15, "B", 5); p.r(7, 1, 1, 15, "B", 7)
        else:
            p.put(p.disc(9.3, 8.5, w, 7.5), "B", 2)
            d = p.disc(8.5, 8.5, w, 7.5); p.put(d, "B", 6); p.put(p.disc(8.5, 8.5, max(.6, w - 1.6), 5.9), "B", 4)
            if w > 3.5:
                p.put(p.disc(8.5, 8.5, w * .5, 3.6), "B", 6); p.put(p.disc(8.5, 8.5, w * .22, 1.7), "B", 3)
            p.shade(d & (p.xx + p.yy < 13), 1)
        fr.append(p.out())
    save(np.concatenate(fr, 1), "coin")


# ================================================================ 一程的时间和位置：脚本和预览都读这一份

def ride():
    """位置单位像素，往右是正。车停在起点时是 0，往右坐开到 end，往左坐开到 -end；近处的东西在屏幕上的 x = 位置 - 车的位置。
    row 是三站从左到右的次序，和线路图一样，谁在右边就往哪边开。两边各一套站台和隧道的位置（right、left），图都不翻。
    late：车门不在站台正中，往左开要多走这么远才离开站台，隧道、换楼、变色都跟着晚。改这里，脚本和预览一起变。"""
    V, TA, TB, CRUISE = 320.0, 2.6, 3.0, 7.0
    end = V * (TA / 2 + CRUISE + TB / 2)
    d = dict(
        _note="tools/oscar_metro_art.py 的 ride() 写的，别手改。speed 匀速（像素/秒）；ta 起步、tb 减速各几秒；total 全程几秒；end 开了多远停下。",
        speed=V, ta=TA, tb=TB, total=TA + CRUISE + TB, end=end,
        row=["visit", "central", "law"], stop_a=-420, stop_w=960, mouth_w=72,
        right=dict(late=0, stop_b=end - 420, tunnel=[692, 1540]),
        left=dict(late=360, stop_b=-end - 420, tunnel=[-1420, -572]),
        dark=[140, 1540],                                              # 开出多远（减掉 late）洞口露头、隧道走完
        swap=960,                                                      # 屏幕被隧道盖满时换一套楼
        mix=[[0, 0.0], [620, 0.1], [1000, 0.45], [1540, 0.88], [1960, 1.0]],   # 颜色表从起点往终点挪多少：大头在隧道里换完，出洞就是下一站的光
        lit=dict(sky=0.0, ridge=0.0, far=.45, midfar=.75, mid=1.0, pole=0.0),   # 越远的窗亮得越少
        rates=dict(sky=0.0, ridge=.02, far=.06, midfar=.12, mid=.20, pole=1.0),
        tunnel_lamps=[[45, 1.0], [205, 0.62], [365, 0.9]],
        windows=[[36, 48], [56, 68], [86, 121], [132, 167], [178, 213], [224, 259], [270, 305], [330, 342], [350, 362], [382, 417], [428, 463], [474, 480]],
        # wall：路边的电杆和矮墙画到站台里头多深为止（左头、右头），都收在柱子后面，停下来时不会忽然没了
        stops=dict(
            central=dict(kind="mall", dens=.66, lamps=[[x, .62] for x in mall.SCONCE] + [[x + 1, .5] for x in mall.HANG], tint="#ffc878", sign=[mall.SIGN[0][0] + 29, 26], wall=[16, 16],
                         mark=dict(img="gold", rate=.16, y=25, first=201, last=201, after="far")),
            visit=dict(kind="cage", dens=.05, lamps=[[p + b + 42, .4] for b in (0, 480) for p in (70, 230, 390)], tint="#c9dbe2", sign=[229, 45], wall=[45, 115],
                       mark=dict(img="watch", rate=.26, y=24, first=288, last=288, after="mid")),
            law=dict(kind="cage", dens=.055, lamps=[[p + b + q, .4] for b in (0, 480) for p in (30, 190, 350) for q in (-16, 41) if p + b + q > 14], tint="#b4d3c2", sign=[229, 45], wall=[43, 116],
                     mark=dict(img="scales", rate=.26, y=14, first=118, last=118, after="mid"))))
    # 门口的窗格留给地板用：sweep.png 第 0 行的绿通道
    p = OUT / "sweep.png"
    a = rgba(p); a[0, :, 1] = 0
    for x0, x1 in d["windows"]:
        a[0, x0:x1, 1] = 255
    a[0, :, 3] = 255; a[0, :, 0] = 0
    Image.fromarray(a).save(p)
    (OUT / "ride.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    todo = sys.argv[1:] or ["out", "mall", "car", "folk", "machine", "panel", "ride"]
    if "out" in todo:
        city(); tables()
        watch(); scales(); tunnel(); poles()
        platform("visit"); platform("law")
    if "mall" in todo:
        mall.city(save); mall.gold(save); tables()
        mall.platform(save, mall_people)
    if "car" in todo:
        car()
        ride()
    if "ride" in todo:
        ride()
    if "folk" in todo:
        folk()
    if "machine" in todo:
        kiosk(); kiosk(rain=True)
    if "panel" in todo:
        panel(); gears(); medals(); paper()
