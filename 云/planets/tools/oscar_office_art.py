"""奥斯卡星法务部 · 见习律师事务所。屋子一层一层画，灯和影子由 oscar_office_kit.py 一起算。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_office_art.py

在 云/ 下跑。只画图，不开 Godot。窗外直接用作者的雨街原图和兜帽人，这里只读。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from oscar_office_kit import AMB, FLOOR, H, LAMP, W, K, Light, curve, form, over, rim, rng, tri  # noqa: E402

DOC = ROOT / "docs/奥斯卡事务所"
FONT = ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), 14)
WIN = (346, 54, 476, 166)      # 玻璃
DOOR = (566, 74, 618, 228)
DESK = (170, 302, 190)         # 左、右、桌面
SHELF = (12, 128)


def facets(seed, cx, cy, amp):
    r = np.random.default_rng(seed)
    return tri(lambda a, b: r.uniform(-amp, amp, np.broadcast(a, b).shape), cx, cy, seed)


PAGES = facets(6, 15, 2, .75)


def pic(p):
    return np.array(Image.open(ROOT / p).convert("RGBA"))


def words(s, flip=False):
    im = Image.new("1", (int(FONT.getlength(s)) + 2, 18)); ImageDraw.Draw(im).text((0, 0), s, font=FONT, fill=1)
    a = np.array(im); y, x = np.nonzero(a); a = a[y.min():y.max() + 1, x.min():x.max() + 1]; return a[:, ::-1] if flip else a


def stamp(k, a, x, y, m, l, n="F", take=1.0):
    z = np.zeros((H, W), bool); z[y:y + a.shape[0], x:x + a.shape[1]] = a; k.put(z, m, l, n, take)


# ---------------------------------------------------------------- 卷宗：摞着的、立着的、装箱的

def slab(k, x0, x1, y, h, m, seed, spine=-1):
    """平放的一册，y 是底。封面包着纸边，书脊朝左或朝右，纸边缩进去一格，有一页没夹好。"""
    r = rng(seed, x0, y); x0, x1, y, h = round(x0), round(x1), round(y), round(h); t = y - h
    k.rect(x0, t, x1, y, m, 0)
    if h >= 4:
        a, b = (x0 + 3, x1 - 1) if spine < 0 else (x0 + 1, x1 - 3)
        k.rect(a, t + 1, b, y - 1, "paper", PAGES - 1.0 + r.uniform(-.3, .3))
        if h >= 6: k.dim(a, t + h // 2, b - r.integers(0, 8), t + h // 2 + 1, -.9)
        k.dim(a, y - 2, b, y - 1, -.7); k.rect(b if spine < 0 else a - 1, t + 1, (b if spine < 0 else a - 1) + 1, y - 1, "dark", .4)
        if r.random() < .45:                                                       # 滑出来的一页
            q = r.integers(2, 6); yy = t + 1 + r.integers(0, max(1, h - 3)); (k.rect(x1 - 1, yy, x1 - 1 + q, yy + 1, "paper", .2) if spine < 0 else k.rect(x0 + 1 - q, yy, x0 + 1, yy + 1, "paper", .2))
    k.rect(x0 + (spine < 0), t, x1 - (spine > 0), t + 1, m, .6, "T")
    k.rect(x0, t + 1, x0 + 1, y, m, .3 if spine < 0 else -.4, "L"); k.rect(x1 - 1, t + 1, x1, y, m, -.5, "R")


def pile(k, cx, y, books, seed=0, tie=None):
    """一摞，从下往上。books: (宽, 厚, 料, 往旁边歪几格)。底下一册被上面压着，顶边留一道影。"""
    r = rng(seed, cx); base = y
    for i, (w, h, m, dx) in enumerate(books):
        x0 = cx - w / 2 + dx; slab(k, x0, x0 + w, y, h, m, seed + i, -1 if r.random() < .55 else 1)
        if i: k.dim(x0 + 1, y, x0 + w - 1, y + 1, -1.3)
        y -= h
    if tie:                                                                         # 捆扎的绳子：竖着一道，顶上打个结
        x = round(cx + tie); k.line([(x, base - 1), (x, y)], "manila", -.8); k.line([(x + 1, base - 1), (x + 1, y)], "dark", .5)
        k.line([(x - 3, y - 2), (x, y - 1), (x + 3, y - 3)], "manila", .2)
    return y


def upright(k, x, y, w, h, m, seed, lean=0):
    """立着的一册，y 是底。书脊中间圆一点，贴一张标签。"""
    r = rng(seed, x); pts = [(x, y - 1), (x + lean, y - h), (x + lean + w - 1, y - h), (x + w - 1, y - 1)]; a = k.poly(pts, m, r.uniform(-.5, .35))
    k.line([pts[0], pts[1]], m, .5, 1, "L"); k.line([pts[3], pts[2]], "dark", .7 if w > 3 else .4, 1, "R"); k.line([(x + lean, y - h), (x + lean + w - 2, y - h)], m, 1.0, 1, "T")
    if w >= 6 and h > 16:
        q = lean * .62; k.rect(x + 1 + q, y - h * .72, x + w - 2 + q, y - h * .72 + r.integers(4, 8), "paper", -1.0); k.rect(x + 2 + q, y - h * .72 + 2, x + w - 3 + q, y - h * .72 + 3, "slate", -.9)
        k.dim(x + 1, y - 4, x + w - 1, y - 3, -.8)
    k.shade(a & k.box(0, y - 2, W, y), -.8)


def carton(k, x, y, w, h, m="manila", seed=0, lid=True):
    """档案盒：盖子压着身子，正面一个手抠的洞、一张歪标签，一角磕瘪。"""
    a = k.poly([(x, y), (x, y - h + 1), (x + w, y - h), (x + w, y), (x + w - 2, y)], m, -.5 + facets(seed + 9, 11, 9, .5)); k.rect(x, y - h, x + 1, y, m, .1, "L"); k.rect(x + w - 1, y - h, x + w, y, m, -1.1, "R")
    if lid: k.rect(x - 1, y - h, x + w + 1, y - h + 5, m, .1); k.rect(x - 1, y - h - 1, x + w + 1, y - h, m, .9, "T"); k.dim(x, y - h + 5, x + w, y - h + 6, -1.5)
    c = x + w // 2; k.rect(c - 3, y - h + 8, c + 3, y - h + 10, "dark", -.4); k.rect(c - 3, y - h + 10, c + 3, y - h + 11, m, .7, "T")
    if h > 20: k.poly([(c - 6, y - h + 13), (c + 5, y - h + 14), (c + 5, y - h + 19), (c - 6, y - h + 18)], "paper", -1.2); k.line([(c - 4, y - h + 15), (c + 2, y - h + 16)], "slate", -.6)
    k.dim(x, y - 2, x + w, y, -.9)


# ---------------------------------------------------------------- 墙

def wall():
    k = K(); x0, y0, x1, y1 = WIN
    k.rect(0, 0, W, FLOOR, "wall", facets(3, 47, 38, .3) + facets(4, 110, 80, .4))
    # 挂钟：停了，指着上班的点
    k.shade(k.disc(523, 63, 13, 13.5), -1.0); k.put(k.disc(521, 60, 12, 12), "wood", .2); k.shade(k.disc(521, 60, 12, 12) & ~k.disc(522, 61.5, 12, 12), 1.0); k.put(k.disc(521, 60, 9.6, 9.6), "paper", -1.3); k.shade(k.disc(521, 60, 9.6, 9.6) & ~k.disc(521.6, 61.8, 9.6, 9.6), -1.6)
    for a, b in ((521, 52), (529, 60), (521, 68), (513, 60)): k.rect(a - 1, b - 1, a + 1, b + 1, "slate", -.6)
    k.line([(521, 60), (516, 57)], "ink", 0, 2); k.line([(521, 60), (521, 53)], "ink", 0)
    # 渗水：从顶上的管子接头淌下来，左边一道深，往下化开
    for x, w, l, d in ((300, 7, 74, .7), (303, 3, 96, .6), (311, 4, 40, .5), (488, 8, 60, .6), (556, 5, 90, .6), (150, 5, 60, .5)):
        k.shade(k.area([(x, 20), (x + w, 20), (x + w - 1, 20 + l * .7), (x + w * .5, 20 + l), (x + 1, 20 + l * .8)]), -d * .55)
    k.line([(214, 24), (217, 37), (213, 48), (219, 60), (217, 70)], "wall", -1.0); k.line([(217, 37), (225, 44), (228, 53)], "wall", -.8); k.line([(218, 38), (226, 45)], "wall", .8)
    # 下半截刷过一道绿漆，漆线手抖，磨白了
    r = rng(77); edge = 153 + np.round(np.interp(np.arange(W), np.arange(0, W + 20, 20), r.uniform(-1, 1.4, W // 20 + 1))).astype(int)
    yy = np.arange(H)[:, None]; a = (yy >= edge) & (yy < FLOOR); k.put(a, "panel", facets(8, 43, 31, .4) - .1); k.shade((yy == edge), .8); k.shade((yy == edge + 1), -.5)
    # 踢脚板
    k.rect(0, 219, W, FLOOR, "wood", facets(12, 40, 9, .5) - .7); k.rect(0, 218, W, 219, "wood", .5, "T"); k.dim(0, 226, W, 228, -1)
    # 顶上：梁、线管、接头
    k.rect(0, 0, W, 17, "dark", facets(15, 44, 9, .6) + .5); k.rect(0, 16, W, 18, "dark", -.6); k.rect(0, 15, W, 16, "wood", -.4, "U")
    for y, t in ((22, 3), (28, 2)):
        k.rect(0, y, W, y + t, "metal", -.7); k.rect(0, y, W, y + 1, "metal", .2, "U"); k.dim(0, y + t, W, y + t + 2, -.8, ("wall",))
    for x in (92, 304, 492, 560): k.rect(x, 20, x + 6, 26, "metal", -.2); k.rect(x, 20, x + 1, 26, "metal", .6, "L"); k.rect(x + 5, 20, x + 6, 26, "metal", -1); k.rect(x + 1, 18, x + 5, 20, "metal", -1.2)
    k.line([(330, 30), (330, 46), (338, 50)], "metal", -.6, 2)
    # 窗框：木头的，朝灯那边亮；窗台伸出来，压着一道影
    k.rect(x0 - 8, y0 - 8, x1 + 8, y1 + 6, "wood", facets(21, 15, 12, .5) - .3)
    k.rect(x0 - 8, y0 - 8, x1 + 8, y0 - 7, "wood", .5, "T"); k.rect(x0 - 8, y0 - 7, x0 - 7, y1, "wood", .4, "L"); k.rect(x1 + 7, y0 - 7, x1 + 8, y1, "wood", -.9, "R")
    k.rect(x0 - 2, y0 - 2, x1 + 2, y1 + 2, "wood", -1.5); k.dim(x1 + 8, y0 - 4, x1 + 11, y1 + 4, -.8, ("wall",)); k.dim(x0 - 6, y0 - 9, x1 + 8, y0 - 8, -.5, ("wall",))
    k.rect(x0 - 12, y1 + 3, x1 + 12, y1 + 5, "wood", .9, "T"); k.rect(x0 - 12, y1 + 5, x1 + 12, y1 + 9, "wood", -.2); k.dim(x0 - 11, y1 + 9, x1 + 11, y1 + 12, -1.1)
    mid = 415; bar = 84
    k.m[y0:y1, x0:x1] = 0
    k.rect(mid - 2, y0, mid + 2, y1, "wood", -.9); k.rect(mid - 2, y0, mid - 1, y1, "wood", .2, "L"); k.rect(x0, bar, x1, bar + 4, "wood", -.9); k.rect(x0, bar, x1, bar + 1, "wood", .2, "T"); k.rect(mid - 3, bar - 1, mid + 3, bar + 5, "wood", -.6)
    k.rect(mid + 3, 128, mid + 5, 134, "brass", -1.2)
    # 门：上半截玻璃，下半截木板，门框比窗框旧
    a, b, c, d = DOOR
    k.rect(a - 9, b - 9, c + 9, d, "wood", facets(31, 13, 17, .5) - .5); k.rect(a - 9, b - 9, c + 9, b - 8, "wood", .4, "T"); k.rect(a - 9, b - 8, a - 8, d, "wood", .5, "L"); k.rect(a - 2, b - 2, c + 2, d, "dark", -.4)
    k.rect(a, b, c, d - 2, "wood", facets(32, 12, 15, .5) - .8); k.rect(a, b, a + 1, d - 2, "wood", .2, "L"); k.rect(a + 7, b + 8, c - 7, b + 74, "wood", -1.8); k.m[b + 10:b + 72, a + 9:c - 9] = 0
    for yy, hh in ((b + 82, 26), (b + 114, 32)): k.rect(a + 8, yy, c - 8, yy + hh, "wood", -1.3); k.rect(a + 10, yy + 2, c - 10, yy + hh - 1, "wood", facets(33, 9, 9, .4) - .6); k.rect(a + 8, yy + hh, c - 8, yy + hh + 1, "wood", .5, "T")
    k.rect(a + 3, b + 78, a + 7, b + 86, "brass", -1.4); k.rect(a + 3, b + 80, a + 10, b + 82, "brass", -.2, "T")
    return k


def door_leaf(open_):
    """门往里开，门轴在右边。open_ 0 关着，1 开到底：门板越来越窄，外头的雨街和路灯光露出来。"""
    k = K(); a, b, c, d = DOOR; w = max(7, round((c - a) * (1 - open_ * .84))); x = c - w; q = lambda v: x + v * w; s = round(open_ * 5)        # 近的那条边往下、往上各长一点
    k.poly([(x, b - 0), (c, b), (c, d - 2), (x, d + min(s, 2) - 2)], "wood", facets(32, 12, 15, .5) - .8 - open_ * .5); k.rect(x, b, x + 2, d - 2 + min(s, 2), "wood", .9, "L"); k.rect(x + 2, b, x + 3, d - 2, "wood", -1.6)
    if w > 14:
        k.rect(q(.13), b + 8, q(.87), b + 74, "wood", -1.8); k.m[b + 10:b + 72, round(q(.17)):round(q(.83))] = 0
        for yy, hh in ((b + 82, 26), (b + 114, 32)): k.rect(q(.15), yy, q(.85), yy + hh, "wood", -1.3); k.rect(q(.19), yy + 2, q(.81), yy + hh - 1, "wood", facets(33, 9, 9, .4) - .6)
        k.rect(q(.06), b + 80, q(.06) + max(2, w * .13), b + 82, "brass", -.2, "T")
    return k


def outside(cam=0.0, t=0.0, lang=1):
    """玻璃外头：作者的雨街，兜帽人从窗前走过去。字是写在玻璃外面的，从屋里看是反的。"""
    o = np.zeros((H, W, 3)) + (9, 12, 13)
    for n, v in (("sky", 0), ("ridge", .06), ("far", .18), ("midfar", .3), ("mid", .45)):
        s = pic(f"art/city/{n}.png"); s = np.concatenate([s, s], 1)[:, 152 + int(cam * v):]; over(o, s[:270, :W], 0, -14)
    glow = tri(lambda a, b: np.exp(-((a - 398) / 46) ** 2 - ((b - 132) / 44) ** 2) + .55 * np.exp(-((a - 592) / 40) ** 2 - ((b - 120) / 50) ** 2), 15, 12, 3)
    q = np.floor(glow * 5 + .5) / 5; o = o * (1 + .5 * q[..., None]) + np.array((58, 74, 72)) * q[..., None] * .75
    def man(sheet, w, h, row, f, x, feet, lo, hi, rim, left=False):
        c = pic(f"art/city/{sheet}.png")[row * h:row * h + h, f * w:f * w + w]; c = c[:, ::-1] if left else c; g = c[..., 0].astype(float); lo, hi, rim = (np.array(v, float) for v in (lo, hi, rim))
        col = np.where((g > 248)[..., None], rim, np.where((g > 190)[..., None], (hi + rim) / 2, lo + (hi - lo) * np.clip((g - 30) / 146, 0, 1)[..., None])); over(o, np.dstack([col, c[..., 3]]).astype(np.uint8), int(x), feet - h)
    for x, row, f in ((334, 1, 2), (372, 5, 5), (408, 0, 1), (446, 7, 3), (580, 3, 2)): man("hood_90", 66, 90, row, f, x, 214, (26, 33, 34), (54, 63, 64), (92, 106, 106))
    for x, row, f, left in ((352, 2, 3, True), (430, 9, 1, False), (560, 0, 6, False)): man("hood_110", 79, 110, row, f, x, 226, (7, 11, 12), (26, 32, 34), (70, 82, 84), left)
    # 雨顺着玻璃往下淌
    x0, y0, x1, y1 = WIN; r = rng(9)
    for i in range(34):
        x, y, n = r.integers(x0, x1), r.integers(y0, y1 - 8), r.integers(3, 13)
        for j in range(n):
            yy = y + j; xx = x + (j > n * .6)
            if yy < y1 and xx < x1: o[yy, xx] = o[yy, xx] * .72 + np.array((150, 176, 172)) * (.30 if j == n - 1 else .13)
    s = words(("Trainee Counsel", "见习律师事务所", "Avocats stagiaires")[lang], True); y = 95; x = (x0 + x1) // 2 - s.shape[1] // 2
    z = np.zeros((H, W), bool); z[y:y + s.shape[0], x:x + s.shape[1]] = s; o[z] = o[z] * .16 + np.array((10, 14, 15)); e = np.roll(z, -1, 0) & ~z; o[e] = o[e] * .7 + np.array((120, 134, 126)) * .16
    # 玻璃上的灰：下沿和角上厚
    yy, xx = np.mgrid[:H, :W]; edge = np.minimum.reduce([xx - x0, x1 - xx, (y1 - yy) * .8, (yy - y0) * 1.6]); o *= np.where(edge < 3, .66, np.where(edge < 8, .84, 1))[..., None]
    return o


# ---------------------------------------------------------------- 左边一整面卷宗

def shelf():
    k = K(); a, b = SHELF
    k.rect(a, 34, b, FLOOR, "dark", facets(41, 23, 21, .4) - .3)
    rows = [66, 98, 136, 176, 224]
    # 最顶上塞到天花板
    pile(k, 34, 38, [(38, 7, "manila", 0), (34, 5, "slate", 2), (36, 6, "moss", -2)], 401, 6); pile(k, 74, 38, [(34, 9, "rust", 0), (30, 6, "manila", -3)], 402); carton(k, 95, 38, 28, 19, "manila", 403)
    M = dict(m="manila", s="slate", r="rust", g="moss", p="plum", c="paper", d="cloth")
    def books(x, y, spec, seed):
        for i, q in enumerate(spec.split()):
            if q[0] == "-": x += int(q[1:]); continue
            lean = 0
            if "/" in q: q, z = q.split("/"); lean = int(z)
            w, h = q[1:].split("x"); upright(k, x, y, int(w), int(h), M[q[0]], seed + i, lean); x += int(w)
    books(17, 66, "s7x25 s7x25 m5x21 r8x26 m4x22 -1 g7x24/3", 500); pile(k, 76, 66, [(28, 6, "manila", 0), (25, 5, "plum", 1), (27, 4, "manila", -2), (22, 6, "slate", 2)], 510); books(95, 66, "m9x23 d6x26 m5x20 r6x24/2", 515)
    carton(k, 17, 98, 33, 24, "manila", 520); books(54, 98, "r6x26 m8x24 m8x24 s5x21 -1 c4x19/2 -3 m7x25/5", 525); pile(k, 110, 98, [(29, 8, "slate", 0), (27, 5, "manila", 1), (24, 7, "rust", -1)], 530, 4)
    pile(k, 34, 136, [(32, 7, "manila", 0), (30, 9, "moss", 1), (31, 5, "manila", -1), (26, 6, "slate", 2)], 540); books(53, 136, "s8x31 s8x31 m6x27 g5x29 m9x32 r5x25/3", 545); carton(k, 100, 136, 24, 26, "slate", 550)
    books(17, 176, "m9x33 r7x30 m5x27 m9x33 -1 s7x31/4", 560); pile(k, 77, 176, [(30, 6, "rust", 0), (32, 8, "manila", 1), (28, 5, "slate", -2), (29, 9, "manila", 0)], 565, -5); books(96, 176, "g8x32 m6x28 m8x34 s6x29/1", 570)
    carton(k, 17, 224, 40, 34, "manila", 580); pile(k, 77, 224, [(34, 10, "slate", 0), (35, 8, "manila", 1), (31, 7, "manila", -1), (33, 9, "rust", 2)], 585, 7); books(97, 224, "m10x38 s7x35 m9x37", 590)
    # 隔板：吃重的地方往下弯，口上磨亮；下面压一道影
    for i, y in enumerate(rows):
        sag = [1, 2, 1, 2, 0][i]; xs = np.arange(a, b); ys = y + np.round(sag * np.sin((xs - a) / (b - a) * np.pi)).astype(int)
        for d, l, n in ((0, .9, "T"), (1, .1, "F"), (2, -.3, "F")): z = np.zeros((H, W), bool); z[ys + d, xs] = True; k.put(z, "wood", l, n)
        for d in (3, 4, 5): z = np.zeros((H, W), bool); z[np.minimum(ys + d, 227), xs] = True; k.shade(z, -1.5 + (d - 3) * .4)
    for x, w in ((a - 4, 5), (b - 1, 5)): k.rect(x, 34, x + w, FLOOR, "wood", facets(47, 9, 19, .5) - .3); k.rect(x, 34, x + 1, FLOOR, "wood", .1, "L"); k.rect(x + w - 1, 34, x + w, FLOOR, "wood", .2, "R")
    k.rect(a - 5, 38, b + 5, 41, "wood", -.1); k.rect(a - 5, 38, b + 5, 39, "wood", .6, "T"); k.dim(a, 41, b, 44, -1.2)
    k.poly([(b, 106), (b + 4, 107), (b + 4, 115), (b, 114)], "paper", -.8); k.dim(b, 109, b + 3, 110, -1.5)
    return k


# ---------------------------------------------------------------- 横在屋里的一根绳：淋湿的案卷夹着晾

ROPE = [(132, 58), (176, 78), (232, 88), (290, 82), (338, 62)]
# 夹在哪、多宽、多长、平时歪几分、什么纸
SHEETS = [(151, 13, 17, .10, "paper"), (172, 11, 15, -.06, "manila"), (190, 14, 19, .05, "paper"), (214, 12, 16, -.09, "paper"), (252, 15, 18, .07, "manila"), (275, 12, 17, -.05, "paper"), (300, 13, 15, .12, "paper"), (320, 10, 13, -.05, "slate")]
_ROPE = curve(ROPE, False, 40)


def rope():
    """麻绳：两格粗，上头那格接到光，底下一格是它自己的影。"""
    k = K(); k.line([(x, y + 1) for x, y in _ROPE], "dark", -.2); k.line(_ROPE, "manila", .9, 1, "U", 1.3); return k


def sheet(i, swing=0.0, k=None):
    """晾着的一张。swing 是被带起来的角度，夹子不动，纸尾巴慢半拍，往外翘。"""
    k = k or K(); x, w, h, lean, m = SHEETS[i]; y = np.interp(x, _ROPE[:, 0], _ROPE[:, 1]); g = lean + swing; bend = swing * .55
    def P(u, v):
        a = g + bend * max(0, v / h) ** 2; return x + u * np.cos(a) - v * np.sin(a), y + 1 + u * np.sin(a) + v * np.cos(a)
    a = k.poly([P(-w / 2, 0), P(w / 2, 0), P(w / 2 - 1, h * .55), P(w / 2, h), P(-w / 2 + 2, h + 1), P(-w / 2, h * .5)], m, (.5, .2, .9, .4, .3, .7, .1, 1.2)[i], "F", 1.75)
    k.shade(a & k.area([P(-w / 2, h * .62), P(w / 2, h * .48), P(w / 2, h + 2), P(-w / 2, h + 2)]), .5); k.shade(a & k.area([P(w * .18, 0), P(w / 2 + 1, 0), P(w / 2 + 1, h), P(w * .34, h)]), -.9)
    k.line([P(-w / 2 + 2, h), P(w / 2 - 1, h - 1)], m, 1.2, 1, "F", 1.75)
    for j, v in enumerate((.26, .42, .58)):                                          # 字：长短不一的几行
        k.shade(a & k.path([P(-w / 2 + 2, h * v), P(w / 2 - 2 - (i * 3 + j * 5) % 5, h * v)]), -1.7)
    if i in (2, 4): k.put(a & k.disc(*P(w * .2, h * .8), 2.2), "rust", .9)
    k.put(k.path([P(0, -2), P(0, 2)], 2), "wood", 2.2, "F", 1.2)
    return k


# ---------------------------------------------------------------- 窗底下和右半间

def back_things(robe=True):
    k = K()
    # 暖气片：一柱一柱鼓出来，漆掉了，顶上烘着手套
    x0, x1 = 372, 452
    k.rect(x0 - 2, 184, x1 + 2, 224, "dark", -.6)
    for i, x in enumerate(range(x0, x1, 8)):
        l = [.2, 0, .3, -.2, .1, .3, 0, -.1, .2, 0][i]
        k.rect(x, 183, x + 7, 222, "metal", l - .3); k.rect(x + 1, 182, x + 6, 183, "metal", 1.0, "T"); k.rect(x, 184, x + 2, 221, "metal", .4 + l, "L"); k.rect(x + 5, 184, x + 7, 222, "metal", -.7, "R"); k.dim(x, 190, x + 7, 191, -.8); k.dim(x, 214, x + 7, 215, -.8)
        if i in (2, 6, 7): k.poly([(x + 1, 222 - (9, 0, 6)[i % 3]), (x + 4, 215 - i), (x + 5, 222)], "rust", -1.2)
    k.rect(x0 + 1, 222, x0 + 5, 228, "metal", -1); k.rect(x1 - 6, 222, x1 - 2, 228, "metal", -1); k.line([(x1, 217), (x1 + 8, 217), (x1 + 8, 228)], "metal", -.6, 2)
    # 窗台：矮的一摞卷宗挡住窗角，水壶，仙人掌（唯一一样不是公司发的）
    pile(k, 461, 169, [(27, 6, "manila", 0), (24, 5, "slate", 1), (25, 7, "manila", -1), (20, 4, "rust", 1)], 610, 3); pile(k, 440, 169, [(20, 5, "slate", 0), (18, 4, "manila", 1)], 611)
    k.poly([(377, 169), (375, 160), (385, 160), (383, 169)], "rust", -.6); k.rect(374, 159, 386, 161, "rust", .3); k.put(k.disc(380, 154, 3.6, 5.6), "moss", -.4); k.put(k.box(377, 150, 379, 158) & k.solid(), "moss", .9, "L"); k.put(k.disc(385.5, 152, 1.7, 2.6), "moss", 0); k.line([(383, 156), (385, 154)], "moss", -.2)
    # 接水的桶，正对着渗水的接头
    k.poly([(495, 228), (492, 210), (510, 210), (507, 228)], "metal", -.2); k.poly([(495, 228), (492, 210), (496, 210), (498, 228)], "metal", .7, "L"); k.poly([(504, 228), (506, 210), (510, 210), (507, 228)], "metal", -1.1); k.rect(491, 209, 511, 211, "metal", .9, "T"); k.rect(493, 211, 509, 212, "slate", -1.4); k.dim(495, 219, 508, 220, -.7)
    # 衣钩：一排钩子，公用的律师袍，湿伞
    k.rect(506, 98, 556, 103, "wood", -.3); k.rect(506, 98, 556, 99, "wood", .6, "T"); k.dim(507, 103, 555, 105, -.8)
    for x in (512, 524, 538, 550): k.line([(x, 102), (x, 106), (x + 2, 107)], "brass", -1.2)
    if robe:                                                                          # 被人穿走以后，钩子空着
        gown = k.blob([(524, 104), (531, 109), (535, 119), (543, 126), (544, 150), (545, 178), (547, 204), (536, 206), (528, 204), (518, 207), (507, 204), (509, 178), (509, 150), (508, 127), (515, 119), (518, 109)])
        k.put(np.roll(np.roll(gown, 2, 1), 1, 0) & ~gown & ~k.solid(), "dark", .3)          # 贴墙一道影子：袍子是挂着的，不是画在墙上的
        k.put(gown, "cloth", facets(61, 9, 40, .25) + .2); k.line([(524, 108), (522, 105), (524, 102), (526, 105), (525, 108)], "manila", -.4)      # 领口的挂环套在钩子上
        k.shade(gown & ~np.roll(gown, 1, 1) & (np.arange(270)[:, None] > 107), 1.0); k.shade(gown & np.roll(~gown, -1, 1) & (np.arange(270)[:, None] > 109), -.9)      # 朝台灯那边的边吃一点光，背灯那边沉下去
        for p in ([(517, 134), (512, 206), (516, 206)], [(526, 138), (524, 205), (529, 205)], [(536, 128), (538, 206), (543, 205)]): k.shade(k.area(p) & gown, -1.2)
        for p in ([(516, 134), (511, 205)], [(530, 136), (530, 204)], [(541, 129), (544, 200)]): k.shade(k.path(p) & gown, .9)
        k.shade(k.blob([(524, 104), (532, 110), (534, 122), (527, 133), (521, 133), (514, 122), (517, 110)]) & gown, .7); k.put(k.blob([(525, 111), (530, 116), (530, 124), (525, 130), (520, 125), (520, 116)]), "dark", -1.0)   # 兜帽朝前耷着，里头是空的
        k.line([(514, 122), (521, 133), (527, 133), (534, 122)], "cloth", -1.4);
        k.poly([(531, 146), (540, 147), (540, 157), (531, 156)], "paper", -.8); k.dim(533, 150, 538, 151, -1.3); k.line([(534, 137), (535, 146)], "manila", 0)
    k.line([(552, 107), (555, 106), (556, 110), (554, 113), (554, 124)], "wood", .8, 1); a = k.poly([(553, 122), (556, 122), (558, 150), (557, 172), (555, 180), (553, 172), (551, 150)], "cloth", -.4); k.shade(k.path([(554, 124), (553, 170)]) & a, 1.0); k.shade(k.path([(556, 124), (556, 172)]) & a, -1.2); k.rect(551, 148, 558, 150, "slate", .4); k.line([(555, 180), (555, 185)], "metal", .6)
    k.rect(548, 227, 562, 228, "slate", .9, "T")
    # 桶和门之间：捆好等人来收的旧案卷
    pile(k, 543, 228, [(30, 9, "manila", 0), (27, 7, "slate", 2), (28, 8, "manila", -1)], 620, -4)
    return k


def blinds(drop=0.0):
    """窗上的百叶：右边那根绳滑了，整副往一边歪。叶片一片压一片，朝屋里的面接一点灯。"""
    k = K(); x0, y0, x1, _ = WIN; k.rect(x0 - 1, y0 - 1, x1 + 1, y0 + 3, "metal", -.2); k.rect(x0 - 1, y0 - 1, x1 + 1, y0, "metal", .8, "T"); k.dim(x0, y0 + 3, x1, y0 + 4, -1)
    n = 7
    for i in range(n + 1):                                                          # 一片搭着一片，缝里不透光；越往下歪得越多
        l, r = y0 + 3 + i * 3, y0 + 3 + round(i * (3 + 1.15 + drop)); last = i == n
        a = k.area([(x0, l), (x1 - 1, r), (x1 - 1, r + 5 + last), (x0, l + 3 + last)]); k.put(a, "metal", -.6 + .8 * last)
        k.line([(x0, l), (x1 - 1, r)], "metal", .75 + .5 * last, 1, "T"); k.line([(x0, l + 3 + last), (x1 - 1, r + 5 + last)], "metal", -1.5)
    for x, yy in ((x0 + 22, 27), (x1 - 24, 32)): k.line([(x, y0 + 3), (x, y0 + yy)], "manila", -1.2)
    k.line([(x1 - 9, y0 + 3), (x1 - 10, y0 + 50), (x1 - 8, y0 + 64)], "manila", -.8); k.rect(x1 - 9, y0 + 64, x1 - 6, y0 + 68, "wood", .6)
    return k


TUBE = (141, 19)               # 左边那根链子钉在梁上的地方，整盏灯绕着它摆


def tube_light(swing=0.0, flick=0):
    """坏了的灯管：白铁灯盘，两头是插座，中间一根白管子。右边的链子断了，管子也从右边的插座里掉出来一头，两端烧黑了。
    所以全屋只剩桌上那盏灯。flick：两头偶尔还闪一下，没点着。"""
    k = K(); g = .155 + swing; px, py = TUBE
    def p(u, v): return px - 8 + 8 * np.cos(swing) + u * np.cos(g) - v * np.sin(g), py + 13 + u * np.sin(g) + v * np.cos(g)
    e = p(4, 0); k.line([(px, 16), (px - .3, py + 5), e], "metal", 1.6); k.line([(px + 1, 16), (px + .7, py + 5), (e[0] + 1, e[1])], "dark", .2)
    f = p(82, 0); k.line([(222, 16), (222, 22), (221, 26)], "metal", 1.4); k.line([(223, 16), (223, 22)], "dark", .2)               # 断在半空的那截链子
    m = k.path([(212, 16), (214, 24), (f[0] - 4, f[1] - 5), (f[0] - 6, f[1] + 1)]); q = np.zeros_like(m); q[1:] = m[:-1]                      # 拐弯的地方多垫一格，上下两截边挨着边，不只碰一个角
    q &= ~m & ((np.roll(m, 1, 1) & ~np.roll(np.roll(m, 1, 0), 1, 1)) | (np.roll(m, -1, 1) & ~np.roll(np.roll(m, 1, 0), -1, 1))); k.put(m | q, "dark", .4)                                             # 电线还连着，把它拽住了
    k.poly([p(5, 0), p(81, 0), p(90, 7), p(-5, 7)], "metal", .7, "F", .8); k.line([p(5, 0), p(81, 0)], "metal", 2.4, 1, "T"); k.poly([p(52, 1), p(81, 1), p(89, 7), p(58, 7)], "metal", 0, "F", .8)
    k.line([p(-5, 7), p(90, 7)], "metal", 2.6, 1, "U"); k.poly([p(-2, 8), p(88, 8), p(84, 10), p(2, 10)], "dark", .2, "U", .5)
    for u in (-1, 81): k.poly([p(u, 7), p(u + 5, 7), p(u + 5, 16), p(u, 16)], "metal", .6); k.line([p(u, 8), p(u, 16)], "metal", 2.0, 1, "L"); k.line([p(u, 16), p(u + 5, 16)], "metal", -1.4)
    t = lambda u, v: p(u, v + max(0, u - 4) / 78 * 6)                                                                                # 管子右头往下掉了六格
    k.poly([t(4, 11), t(82, 11), t(82, 15), t(4, 15)], "paper", 2.0, "U"); k.line([t(4, 11), t(82, 11)], "paper", 1.0, 1, "U"); k.line([t(4, 12), t(82, 12)], "paper", 3.8, 1, "U"); k.line([t(4, 15), t(82, 15)], "paper", -.6, 1, "U")
    for a, b, l in ((4, 9, -5.0), (9, 14, -2.2), (77, 83, -5.0), (71, 77, -2.2)): k.shade(k.area([t(a, 11), t(b, 11), t(b, 15), t(a, 15)]), l + (flick * 7.5 if abs(l) > 3 else flick * 4.4))
    k.line([t(82, 12), t(86, 12)], "brass", 1.6); k.line([t(82, 14), t(86, 14)], "brass", .8)
    return k


# ---------------------------------------------------------------- 桌子

def desk():
    k = K(); a, b, y = DESK
    # 里头是空的，后挡板在影子里
    k.rect(a + 40, y + 6, b - 6, 224, "wood", facets(71, 19, 13, .4) - 1.5, "F", .25)
    # 抽屉柜：三个抽屉，第二个关不严，夹着一角纸
    k.rect(a + 3, y + 5, a + 42, 226, "wood", facets(72, 11, 11, .45) + .3, "F", .3); k.rect(a + 3, y + 5, a + 4, 226, "wood", .3, "L", .4); k.rect(a + 41, y + 5, a + 42, 226, "wood", -1.0, "R", .3)
    for i, (t, h) in enumerate(((197, 8), (206, 8), (215, 10))):
        dx = 1 if i == 1 else 0
        k.rect(a + 6 - dx, t, a + 39 - dx, t + h, "wood", facets(73 + i, 9, 6, .3) + .9, "F", .3); k.rect(a + 6 - dx, t, a + 39 - dx, t + 1, "wood", 1.8, "T", .3); k.rect(a + 6 - dx, t + h - 1, a + 39 - dx, t + h, "wood", -1.5, "F", .2); k.rect(a + 19, t + 3, a + 26, t + 5, "brass", -.8, "F", .4); k.rect(a + 19, t + 3, a + 26, t + 4, "brass", .5, "T", .4)
    k.poly([(a + 28, 213), (a + 36, 213), (a + 35, 218), (a + 31, 217)], "paper", -.6)
    k.rect(a + 5, 226, a + 40, 228, "dark", -.4)
    # 右边那条腿早没了，拿卷宗垫着
    pile(k, b - 14, 228, [(25, 8, "manila", 0), (22, 6, "slate", 1), (23, 7, "rust", -1), (21, 5, "manila", 1), (22, 6, "moss", 0)], 720, 5)
    # 桌面：前沿磕掉几块，手肘常放的地方磨白
    k.rect(a - 2, y, b + 2, y + 2, "wood", facets(75, 13, 5, .5) + .9, "T"); k.rect(a - 2, y + 2, b + 2, y + 5, "wood", facets(76, 17, 5, .5) + .1, "F", .55); k.dim(a - 1, y + 5, b + 1, y + 7, -1.6)
    for x, w in ((a + 9, 3), (a + 71, 2), (b - 22, 4)): k.dim(x, y + 2, x + w, y + 3, -1.4)
    k.dim(a - 2, y + 2, a - 1, y + 5, .5)
    # 正面挂的纸牌：两根绳吊在桌沿的钉子上，底下压着原来的铜牌
    k.rect(222, 205, 274, 210, "brass", -2.4, "F", .3)
    k.line([(226, 194), (230, 201)], "manila", -.4); k.line([(270, 194), (267, 201)], "manila", -.4)
    z = k.poly([(219, 201), (277, 202), (277, 218), (249, 219), (219, 217)], "manila", facets(78, 11, 7, .35) - .2, "F", .5); k.shade(z & k.box(219, 216, 278, 220), -.8); k.line([(219, 201), (277, 202)], "manila", .8, 1, "T", .5); k.poly([(272, 202), (277, 202), (277, 207)], "manila", 1.0, "F", .5)
    return k


def sign(k, lang=1):
    s = words(("Trainee", "见习律师", "Stagiaire")[lang]); stamp(k, s, 248 - s.shape[1] // 2, 204, "ink", -.2, "F", .3)


def desk_things():
    """桌上：电话、公章和印泥。"""
    k = K(); y = DESK[2]
    # 公章
    k.rect(212, y - 2, 221, y, "rust", -.2); k.rect(213, y - 3, 220, y - 2, "rust", 1.0, "T"); k.rect(224, y - 3, 229, y, "wood", 0); k.rect(225, y - 7, 228, y - 3, "wood", .6); k.put(k.disc(226.5, y - 8, 2.3, 2), "wood", .9)
    return k


def heap():
    """客户的东西：一大叠小票，塌下来，一张卡靠在上头。"""
    k = K(); y = DESK[2]
    r = rng(91)
    for i in range(17):
        w = 20 - i * .25; dx = round(2.2 * np.sin(i * .5) + i * .16 + r.uniform(-.8, .8)); k.rect(272 + dx - w / 2, y - 1 - i, 272 + dx + w / 2, y - i, "paper", (.9, -.1, .5)[i % 3] + r.uniform(-.2, .2)); k.rect(272 + dx + w / 2 - 3, y - 1 - i, 272 + dx + w / 2, y - i, "paper", -2.2)
    k.poly([(264, y - 17), (272, y - 19), (283, y - 18), (287, y - 21), (285, y - 17), (274, y - 16)], "paper", .9, "L"); k.line([(272, y - 18), (281, y - 17)], "slate", .6)
    k.poly([(280, y - 2), (289, y - 1), (296, y), (279, y)], "paper", .7, "T"); k.poly([(291, y + 1), (297, y + 1), (299, y + 9), (296, y + 13), (293, y + 8)], "paper", .4, "F", .8); k.line([(294, y + 4), (296, y + 4)], "slate", 0); k.line([(294, y + 6), (297, y + 6)], "slate", 0)
    k.poly([(254, y - 1), (257, y - 9), (268, y - 8), (266, y - 1)], "card", -.6, "F", .8); k.line([(257, y - 9), (268, y - 8)], "card", 1.4, 1, "T"); k.poly([(259, y - 7), (262, y - 7), (262, y - 5), (259, y - 5)], "rust", -.4); k.line([(257, y - 3), (264, y - 3)], "card", -2.4)
    return k


def phone(up=0):
    """电话。up 是听筒拎起来几格，拎起来能看见底下两个叉簧和拉直的线。"""
    k = K(); y = DESK[2]; h = lambda *p: [(a, b - up + (up > 0) * round((a - 198) * .12)) for a, b in p]
    k.poly([(187, y), (189, y - 7), (194, y - 10), (203, y - 10), (208, y - 7), (210, y)], "cloth", -.3); k.put(k.disc(198.5, y - 4.5, 4, 3.4), "metal", .2); k.put(k.disc(198.5, y - 4.5, 1.5, 1.4), "dark", -.2)
    if up: k.rect(192, y - 12, 194, y - 9, "metal", .8); k.rect(203, y - 12, 205, y - 9, "metal", .4); k.line([(187, y - 9 - up), (184, y - 5 - up // 2), (187, y - 3)], "dark", .8)
    k.poly(h((185, y - 11), (187, y - 14), (210, y - 14), (212, y - 11), (212, y - 8), (207, y - 8), (206, y - 11), (191, y - 11), (190, y - 8), (185, y - 8)), "cloth", -.1); k.line(h((187, y - 14), (210, y - 14)), "cloth", 1.4, 1, "T"); k.line(h((210, y - 12), (211, y - 9)), "cloth", 1.0, 1, "R")
    k.take *= .34; return k


def drawer(out=1):
    """第二个抽屉拉出来几分：正面往下、往外大一圈，口上露出一沓见习律师的工牌。"""
    k = K(); a = DESK[0]; g = out; t = 206
    k.rect(a + 5 - g, t - 1, a + 40 + g - 1, t + 4, "dark", -.9, "F", .1)
    for i, m in enumerate(("paper", "manila", "paper", "slate", "paper")):
        x = a + 9 + i * 6; k.poly([(x, t + 3), (x + 1, t - 1 - out + i % 2), (x + 5, t - 1 - out), (x + 5, t + 3)], m, -.2 + (i % 2) * .5, "F", .5)
    k.rect(a + 5 - g, t + 1 + g, a + 40 + g - 1, t + 9 + g, "wood", facets(74, 9, 6, .3) + 1.2, "F", .4); k.rect(a + 5 - g, t + 1 + g, a + 40 + g - 1, t + 2 + g, "wood", 2.4, "T", .5); k.rect(a + 5 - g, t + 8 + g, a + 40 + g - 1, t + 9 + g, "wood", -1.5, "F", .2)
    k.rect(a + 19, t + 4 + g, a + 27, t + 6 + g, "brass", -.6, "F", .5); k.rect(a + 19, t + 4 + g, a + 27, t + 5 + g, "brass", .8, "T", .5); k.dim(a + 5, t + 9 + g, a + 40, t + 11 + g, -1.2); return k


def draped():
    """看完以后的桌子：长纸带松松地卷回一卷，立在灯边上，尾巴甩在桌面上；会员卡靠着它，撕剩的小票堆在旁边。"""
    k = K(); y = DESK[2]
    for cx, w, h, l in ((286, 14, 4, .1), (283, 9, 7, -.3), (289, 8, 6, .5)): k.poly([(cx - w / 2, y), (cx - w / 2 + 2, y - h), (cx + w / 2 - 1, y - h + 2), (cx + w / 2, y)], "paper", l)
    k.rect(256, y - 13, 278, y, "paper", .2); k.rect(256, y - 13, 278, y - 12, "paper", 1.2, "T"); k.rect(258, y - 14, 276, y - 13, "paper", .4, "T"); k.rect(262, y - 14, 272, y - 13, "dark", .3, "T")
    for x, l in ((256, .9), (259, .4), (266, 0), (271, -.6), (275, -1.2)): k.rect(x, y - 12, x + (3 if x > 270 else 1), y, "paper", l)
    k.rect(256, y - 4, 278, y - 2, "rust", .8); k.rect(270, y - 4, 278, y - 2, "rust", -.3)
    k.rect(222, y - 1, 257, y, "paper", 1.0, "T"); k.poly([(222, y), (219, y - 3), (221, y - 4), (226, y - 1)], "paper", .7, "T")
    k.poly([(246, y - 1), (249, y - 10), (258, y - 9), (257, y - 1)], "card", -.4, "F", .8); k.line([(249, y - 10), (258, y - 9)], "card", 1.4, 1, "T"); k.rect(250, y - 6, 256, y - 3, "dark", .2)
    return k


def two_slips(n=2):
    """桌上并排的两张单子：缴费单长，工资条短。"""
    k = K(); y = DESK[2]; k.poly([(268, y), (270, y - 2), (292, y - 2), (293, y)], "paper", .8, "T"); k.line([(272, y - 1), (288, y - 1)], "slate", .2)
    if n > 1: k.poly([(252, y), (253, y - 2), (264, y - 2), (265, y)], "manila", .9, "T"); k.line([(255, y - 1), (262, y - 1)], "slate", .2)
    return k


def lamp_stand():
    """铸铁座，投币盒焊在座上。座不动，颈子和灯罩会晃（lamp_head）。"""
    k = K(); lx, y = int(LAMP[0]), DESK[2]
    k.rect(lx - 9, y - 3, lx + 9, y, "metal", -.9); k.rect(lx - 9, y - 4, lx + 9, y - 3, "metal", .5, "T"); k.rect(lx - 6, y - 5, lx + 6, y - 4, "metal", -.2, "T")
    k.rect(lx + 9, y - 9, lx + 18, y, "metal", -.7); k.rect(lx + 9, y - 10, lx + 18, y - 9, "metal", 1.0, "T"); k.rect(lx + 12, y - 8, lx + 15, y - 7, "dark", -1); k.rect(lx + 10, y - 4, lx + 17, y - 3, "rust", .8); k.rect(lx + 9, y - 9, lx + 10, y, "metal", .5, "L")
    return k


SHADE = [(116, 118, 96), (158, 156, 124), (196, 190, 150), (226, 219, 178), (247, 240, 204)], [(44, 50, 48), (56, 62, 58), (66, 72, 66), (76, 82, 74), (84, 90, 82)]
NECK = [(196, 160, 92), (142, 112, 66)], [(62, 60, 50), (46, 46, 42)]


def lamp_head(on=True, tilt=0.0, pull=0.0, cord=0.0):
    """细颈、搪瓷罩、拉绳。罩子自己发亮，不吃光，直接给颜色。tilt 是底口朝右几度，绕着座子上头那一点晃；
    pull 拉绳往下拽了几格，cord 绳头往旁边荡几格。"""
    a = np.zeros((H, W, 4), np.uint8); lx, ly = LAMP; C, N = SHADE[not on], NECK[not on]; q = np.radians(tilt); base = DESK[2] - 5.0; cs, sn = np.cos(q), np.sin(q)
    top = (lx - (base - ly) * -np.sin(-q * .5), 0)[0]                                 # 颈子只歪一半，罩子歪满
    for y in range(int(ly) + 2, int(base)):
        x = int(round(lx + (top - lx) * (base - y) / (base - ly))); a[y, x - 1] = (*N[0], 255); a[y, x] = (*N[1], 255)
    yy, xx = np.mgrid[:H, :W].astype(float); dx, dy = xx + .5 - top, yy + .5 - (ly + 1); u, v = dx * cs - dy * sn, dx * sn + dy * cs
    f = (v + 15) / 15; half = np.where(f > 0, 5 + 12.5 * np.clip(f, 0, 1) ** .8, 0); inn = (v >= -15) & (v < 1.4) & (np.abs(u) < half)
    r = u / np.maximum(half, 1); i = np.clip(np.round(1.2 + 2.3 * f - 1.1 * np.abs(r + .15) ** 2.2), 0, 4); i = np.where((v < -14) & (np.abs(u) < 4), 4, i); i = np.where(v >= .2, 4 if on else 0, i)
    for n in range(5): a[inn & (i == n)] = (*C[n], 255)
    bulb = (v >= 1.4) & (v < 4) & (np.abs(u) < 4.2 - (v - 1.4) * .4); a[bulb] = (*(C[4] if on else C[1]), 255)
    x0, y0 = top + 10 * cs + 1 * sn, ly + 2 - 10 * sn * .6; n = int(11 + pull)
    for j in range(n + 1): a[int(round(y0 + j)), int(round(x0 + cord * (j / n) ** 1.5))] = (150, 138, 96, 255) if on else (74, 78, 66, 255)
    for j in (1, 2, 3):
        for d in (-1, 0, 1): a[int(round(y0 + n + j)), int(round(x0 + cord)) + d] = (206, 188, 130, 255) if on else (104, 104, 84, 255)
    return a


# ---------------------------------------------------------------- 地

def ground():
    k = K()
    k.rect(0, FLOOR, W, 237, "wood", facets(81, 37, 5, .55) - .1, "T"); k.rect(0, FLOOR, W, FLOOR + 1, "wood", .5, "T")
    for x in (44, 121, 171, 262, 318, 377, 448, 531, 604): k.rect(x, FLOOR + 1, x + 1, 236, "wood", -1.3, "T")
    k.rect(0, 236, W, 239, "wood", facets(82, 29, 4, .4) - 1.0); k.rect(0, 239, W, H, "dark", facets(83, 31, 14, .5) - .8)
    # 地板底下也塞满了：托梁之间一捆一捆的
    for i, (cx, books) in enumerate(((82, [(52, 9, "manila", 0), (47, 8, "slate", 2), (50, 9, "manila", -2)]), (160, [(44, 12, "rust", 0), (46, 9, "manila", 1)]), (226, [(56, 10, "slate", 0), (50, 7, "manila", -3), (53, 9, "manila", 2)]), (304, [(48, 11, "manila", 0), (44, 12, "moss", 2)]), (378, [(54, 8, "manila", 0), (49, 9, "rust", -1), (52, 8, "slate", 1)]), (452, [(46, 13, "manila", 0), (42, 9, "slate", 2)]), (528, [(52, 9, "slate", 0), (54, 10, "manila", 0)]), (600, [(50, 12, "manila", 0), (44, 8, "rust", 2)]))):
        o = K(); pile(o, cx, 272, books, 800 + i * 10, (i % 3 - 1) * 9); o.l = o.l * .42 - .75; o.take[:] = .12; k.over(o)
    for x in (44, 121, 193, 266, 341, 416, 490, 565): k.rect(x, 239, x + 7, H, "wood", -1.9, "F", .15); k.rect(x, 239, x + 1, H, "wood", -.9, "L", .15)
    k.dim(0, 239, W, 243, -.9)
    return k


def stool_hero():
    """主角的椅子：办公转椅，海绵从裂口里挤出来。椅背只剩一根撑子。"""
    k = K(); k.rect(138, 202, 170, 206, "cloth", .3); k.rect(138, 201, 170, 202, "cloth", 1.8, "T"); k.rect(139, 205, 169, 207, "dark", .2);      # 坐垫底下一块托板，压在椅柱顶上
    k.poly([(140, 203), (145, 202), (146, 205), (142, 206)], "manila", 0); k.rect(152, 206, 156, 222, "metal", -.2); k.rect(152, 206, 153, 222, "metal", 1); k.rect(151, 211, 157, 213, "metal", .3)
    k.poly([(140, 227), (152, 220), (156, 220), (168, 227), (163, 227), (154, 223), (145, 227)], "metal", .2)
    for x in (140, 165): k.rect(x, 226, x + 3, 228, "dark", 0)
    k.line([(140, 203), (132, 199), (131, 188)], "metal", .3, 2); k.poly([(128, 190), (126, 168), (132, 166), (135, 189)], "cloth", -.5, "F", .5); k.line([(126, 168), (132, 166)], "cloth", 1.9, 1, "T"); k.line([(132, 167), (134, 188)], "cloth", .4, 1, "R", .5)
    return k


def chair_client(x=0):
    """客户的椅子：折叠铁椅，一条腿短，垫着折起来的小票。"""
    k = K(); q = lambda *p: [(a + x, b) for a, b in p]
    k.line(q((325, 209), (346, 227)), "metal", -.6, 2); k.line(q((354, 178), (347, 208), (326, 227)), "metal", .5, 2); k.line(q((353, 178), (346, 208), (325, 227)), "metal", 1.5, 1, "L")
    k.rect(318 + x, 207, 351 + x, 210, "metal", 0); k.rect(318 + x, 206, 351 + x, 207, "metal", 1.6, "T"); k.poly(q((351, 172), (357, 173), (355, 189), (349, 188)), "metal", .3); k.line(q((357, 173), (355, 188)), "metal", 1.4, 1, "R", 0); k.rect(344 + x, 226, 350 + x, 228, "paper", -1.4)
    return k


# ---------------------------------------------------------------- 贴着镜头的

def bigbook(k, x0, x1, y, h, m, seed, ribbon=None):
    """贴着镜头的一册：看得见封皮的磨损、纸边的层次、压弯的角。正面背着灯，只有顶和右边那条沿接到光。"""
    r = rng(seed); t = y - h; tex = facets(seed, 23, 6, .55)
    a = k.poly([(x0, y - 2), (x0 + 1, t + 3), (x0 + 5, t), (x1 - 3, t + 1), (x1, t + 3), (x1 - 1, y - 1), (x1 - 4, y)], m, tex + .3, "F", .16)
    k.rect(x0 + 6, t + 3, x1 - 3, y - 2, "paper", facets(seed + 1, 37, 3, .6) - 1.5, "F", .18); k.rect(x1 - 4, t + 3, x1 - 2, y - 2, "paper", -1.2, "R", .55)
    for q in r.integers(t + 4, y - 3, 3): n = r.integers(12, 40); x = r.integers(x0 + 8, max(x0 + 9, x1 - n - 4)); k.dim(x, q, x + n, q + 1, -.7)
    k.line([(x0 + 5, t), (x1 - 3, t + 1)], m, .8, 1, "T", .85); k.line([(x0 + 5, t + 1), (x1 - 4, t + 2)], m, .2, 1, "F", .15); k.line([(x1 - 1, t + 3), (x1 - 2, y - 2)], m, .4, 1, "R", .8)
    k.rect(x0 + 4, t + 2, x0 + 6, y - 1, "dark", -.6, "F", 0); k.dim(x0, y - 2, x1, y, -.9)
    if ribbon: k.poly([(ribbon, y - 3), (ribbon + 4, y - 3), (ribbon + 5, y + 7), (ribbon + 2, y + 5), (ribbon, y + 8)], "rust", -.9, "F", .1)
    return a


def near():
    k = K()
    # 左下：半人高的一大摞，绳子勒进去，最上头搭着一册翻开的
    y = 276
    for i, (x0, x1, h, m) in enumerate(((-14, 71, 15, "slate"), (-14, 66, 14, "manila"), (-14, 75, 18, "manila"), (-14, 63, 13, "rust"), (-14, 69, 14, "moss"))): bigbook(k, x0, x1, y, h, m, 901 + i, 48 if i == 2 else None); y -= h
    for pts, l in (([(6, y), (2, y - 7), (57, y - 11), (62, y)], -1.6), ([(12, y), (14, y - 5), (73, y - 4), (76, y + 1)], -.9)):     # 散着没装订的几页，前头那沓滑出去一角
        a = k.poly(pts, "paper", l + facets(931, 19, 7, .4), "F", .2); k.line(pts[1:3], "paper", .7, 1, "T", .9); k.line(pts[2:4], "paper", -.2, 1, "R", .7)
    k.line([(12, y), (76, y + 1)], "dark", -.4, 1, "F", 0)
    for u, z in ((20, 0), (22, 1)): k.line([(u, 270), (u, y + 1)], "manila", (-.6, -2)[z], 1, "F", .3)
    # 右下：矮一头的一摞，顶上一只没盖好的盒子
    y = 276
    for i, (x0, x1, h, m) in enumerate(((404, 494, 14, "manila"), (412, 498, 12, "slate"))): bigbook(k, x0, x1, y, h, m, 911 + i, 470 if i else None); y -= h
    return k


# ---------------------------------------------------------------- 客户：一只鹈鹕。凭据全塞在喉囊里

def pelican(t=0.0, up=0, look=0.0, open_=0.0):
    """坐着，朝左。先画远处的，再往近处叠。喉囊鼓着，里头是小票。look 抬头低头，open_ 张嘴。"""
    k = K(); g = lambda *p: [(x, y - up) for x, y in p]
    # 腿往前伸再垂下来，两只大蹼踩在地上，膝盖比椅面高一点
    for dx, l in ((7, -1.1), (0, 0)):
        form(k, k.tube([(328 + dx, 206), (318 + dx, 205), (313 + dx, 209), (313 + dx, 222)], 2.6, 1.7), "beak", l - .5, .5)
        k.poly([(311 + dx, 221), (315 + dx, 221), (317 + dx, 228), (299 + dx, 228), (298 + dx, 226), (306 + dx, 224)], "beak", l - .3, "F", .5); k.line([(311 + dx, 222), (299 + dx, 227)], "beak", l + .9, 1, "T", .5); k.line([(313 + dx, 223), (308 + dx, 227)], "beak", l - 1.3)
    form(k, k.blob([(349, 196), (358, 201), (366, 211), (361, 213), (353, 210), (346, 206)]), "feather", -1.4)      # 尾巴
    coat = k.blob(g((333, 166), (343, 168), (351, 177), (355, 191), (353, 208), (340, 211), (322, 210), (316, 203), (315, 188), (320, 174)))
    form(k, coat, "coat", facets(301, 9, 11, .3), left=.36, right=.74)
    k.shade(k.area(g((338, 184), (347, 208), (352, 208))) & coat, -.9); k.shade(k.path(g((337, 185), (345, 207))) & coat, .8)
    k.line(g((321, 180), (318, 194), (320, 208)), "coat", -1.6)
    for y in (195, 202): k.rect(316, y - up, 318, y + 2 - up, "brass", -.4, "L")
    # 脖子折成一个 S，往后鼓出去再把头送到前面。整条是一块，不分节
    n = look
    neck = k.blob(g((328, 174), (331, 165), (329, 158), (321 + n * .5, 152 - n), (324 + n * .5, 142 - n), (334, 145 - n * .5), (342, 154), (344, 165), (341, 175)))
    form(k, neck, "feather", .4, left=.5, right=.86, top=.1, low=1.1); k.shade(k.area(g((331, 157), (336, 161), (335, 171), (331, 168))) & neck, -.8)
    # 头
    hx, hy = 323 + n * .6, 146 - n - up
    for q in ([(hx + 4, hy - 7), (hx + 10, hy - 13), (hx + 12, hy - 12), (hx + 9, hy - 5)], [(hx + 6, hy - 6), (hx + 15, hy - 9), (hx + 16, hy - 7), (hx + 10, hy - 2)], [(hx + 8, hy - 3), (hx + 17, hy - 3), (hx + 17, hy - 1), (hx + 10, hy + 2)]): k.poly(q, "feather", .4, "F", .8); k.line(q[:3], "feather", 1.6, 1, "L", .8)
    head = k.blob([(hx - 8, hy + 1), (hx - 6, hy - 5), (hx, hy - 8), (hx + 7, hy - 6), (hx + 10, hy + 1), (hx + 7, hy + 7), (hx - 2, hy + 7), (hx - 7, hy + 5)]); form(k, head, "feather", .9, left=.55, right=.9, top=.14, low=1.1)
    k.l[(k.n == 3) & (head | neck)] += 1.5; k.shade(np.roll(head, 1, 0) & ~head & neck, -1.0)
    # 围巾：绕一圈，头掖在里头，剩一截搭在胸前
    sc = k.blob(g((320, 173), (327, 168), (339, 167), (347, 171), (346, 178), (333, 181), (321, 179))); k.shade(np.roll(sc, 2, 0) & ~sc & coat, -1.1); form(k, sc, "plum", .4, top=.25, low=.8); k.shade(k.path(g((322, 176), (332, 175), (344, 172))) & sc, -1.4)
    # 嘴：上喙一根长刀，下面的喉囊鼓着，透一点光；小票的角从嘴缝里支出来
    tx, ty = hx - 41, hy + 11 + 2 * n
    sack = k.blob([(hx - 5, hy + 4), (hx - 14, hy + 5), (hx - 28, hy + 9), (tx + 5, ty + 1 + open_ * 6), (hx - 31, hy + 17 + open_ * 6), (hx - 22, hy + 25 + open_ * 5), (hx - 11, hy + 25 + open_ * 3), (hx - 3, hy + 18), (hx - 1, hy + 9)])
    form(k, sack, "pouch", facets(303, 8, 8, .25) - .2, left=.5, right=.84, top=.05, low=.80)
    for p in ([(hx - 28, hy + 13), (hx - 24, hy + 21)], [(hx - 7, hy + 10), (hx - 5, hy + 18)]): k.shade(k.path(p) & sack, -.9); k.shade(np.roll(k.path(p), 1, 1) & sack, .6)
    k.shade(k.area([(hx - 23, hy + 16), (hx - 11, hy + 14), (hx - 10, hy + 19), (hx - 21, hy + 22)]) & sack, .6)      # 里头那沓东西顶出来的棱
    for q, l in (([(hx - 22, hy + 7), (hx - 25, hy + 14), (hx - 19, hy + 16), (hx - 16, hy + 7)], .5), ([(hx - 14, hy + 5), (hx - 15, hy + 11), (hx - 10, hy + 12), (hx - 9, hy + 5)], -.2)): k.poly(q, "paper", l, "L"); k.line([q[1], q[2]], "paper", -1.4); k.line([(q[0][0] - 1, q[0][1] + 5), (q[3][0] - 2, q[3][1] + 6)], "slate", .3)
    bill = k.area([(hx - 6, hy - 3), (hx - 16, hy), (hx - 30, hy + 5), (tx, ty - 3), (tx - 1, ty + 3), (tx + 2, ty + 4), (tx + 3, ty), (hx - 28, hy + 9), (hx - 14, hy + 5), (hx - 4, hy + 4)]); k.put(bill, "beak", -.1, "L", .85)
    k.line([(hx - 6, hy - 3), (hx - 16, hy), (hx - 30, hy + 5), (tx, ty - 3)], "beak", 1.3, 1, "T"); k.line([(hx - 5, hy + 3), (hx - 14, hy + 5), (hx - 28, hy + 9), (tx + 4, ty - 1)], "beak", -1.9); k.rect(tx - 1, ty, tx + 1, ty + 4, "rust", .8, "L")
    # 眼睛和眼圈：眉毛往里撇，一看就是没睡好
    k.put(k.blob([(hx - 7, hy), (hx - 4, hy - 4), (hx + 2, hy - 3), (hx + 2, hy + 2), (hx - 4, hy + 3)]), "pouch", .4, "L"); k.rect(hx - 3, hy - 2, hx, hy + 1, "ink", -1, "F", 0); k.rect(hx - 3, hy - 2, hx - 2, hy - 1, "paper", 3, "L"); k.line([(hx - 6, hy - 3), (hx - 2, hy - 5), (hx + 2, hy - 5)], "plum", -.8, 1, "F", .3)
    k.line([(hx - 3, hy + 2), (hx + 1, hy + 2)], "plum", .2)
    # 翅膀当手，搭在桌沿上，三根初级飞羽是手指头
    w = k.blob(g((338, 178), (347, 185), (345, 196), (334, 199), (320, 194), (308, 191), (300, 191), (299, 187), (307, 184), (318, 184), (327, 180))); k.shade(np.roll(w, 2, 0) & ~w & k.solid(), -1.2); form(k, w, "coat", .5, left=.2, right=.8, top=.34, low=.8)
    k.rect(304, 184 - up, 308, 192 - up, "plum", .5, "L")
    k.poly(g((305, 184), (298, 182), (290, 184), (288, 187), (292, 188), (289, 190), (297, 191), (305, 191)), "feather", .6, "L"); k.line(g((292, 187), (303, 187)), "feather", -2.0); k.line(g((295, 189), (303, 189)), "feather", -1.7); k.line(g((298, 182), (304, 183)), "feather", 1.2, 1, "T")
    a = k.solid(); rim(k, a & (np.arange(W) > 328), 1, 0, 1.3); return k


# ---------------------------------------------------------------- 主角：原图，灯按 scripts/hero_light.gdshader 照抄

SKIN = np.array([(74, 34, 52), (107, 47, 60), (140, 64, 64), (169, 85, 63), (194, 109, 75), (215, 138, 94)])
LIGHT = dict(amb=(0x86, 0x90, 0x8c), amb_amt=.9, lamp=(0xf6, 0xe6, 0xbc), gain=.3, fill=.55)


def tentacle(o, pts, r0, r1, far):
    q = curve(pts, False, 12); n = len(q); best = {}
    for i, (a, b) in enumerate(q):
        r = r0 + (r1 - r0) * (i / (n - 1)) ** .9
        for y in range(int(b - r), int(b + r) + 2):
            for x in range(int(a - r), int(a + r) + 2):
                d = np.hypot(x - a, y - b) / r
                if d <= 1 and 0 <= x < W and 0 <= y < H and (x, y) not in best or d < best.get((x, y), (0,))[0]: best[x, y] = (d, i, r)
    for (x, y), (d, i, r) in best.items():
        u, v = (x - q[i][0]) / r, (y - q[i][1]) / r; z = max(0, 1 - u * u - v * v) ** .5; b = -.5 * u - .62 * v + .6 * z; o[y, x] = (*SKIN[int(np.clip(round((b + .55) / 1.5 * (4 if far else 5)), 0, 5))], 255)


def hero_sit(cell=(10, 0), x=155, hands=189, seat=201, arms=None):
    """坐在凳子上。cell 是 planets/art/hero/hero.png 的第几行第几格。触手搭下来，有一条绕着凳腿。"""
    o = np.zeros((H, W, 4), np.uint8); d = seat - 205
    for i, p in enumerate(([(-9, -12), (-17, 1), (-20, 12), (-13, 21), (-18, 26)], [(6, -10), (9, 4), (4, 15), (9, 24), (16, 26)], [(-2, -10), (-4, 3), (-8, 14), (-3, 23), (-9, 26)], [(9, -11), (15, 0), (16, 11), (20, 20), (28, 26)], [(-7, -10), (-12, 3), (-13, 15), (-21, 24), (-29, 25)], [(2, -9), (3, 5), (1, 16), (4, 23), (0, 27)])): tentacle(o, [(x + a, seat + b) for a, b in p], 4.2, 1.1, i < 2)
    c = pic("planets/art/hero/hero.png")[cell[0] * 76:cell[0] * 76 + 76, cell[1] * 80:cell[1] * 80 + 80]; y0, x0 = hands - 50, x - 38; s = o[y0:y0 + 76, x0:x0 + 80]; m = c[..., 3] > 0; s[m] = c[m]
    o[..., 3] = np.where((o[..., 3] > 0) & (np.arange(H)[:, None] > hands + 7), 254, o[..., 3]); return o


def hero_light(a, amt, to=(1, 0)):
    on = a[..., 3] > 127; c = a[..., :3].astype(float) / 255; amb, lamp = (np.array(LIGHT[q]) / 255 for q in ("amb", "lamp")); mul = 1 + (amb - 1) * LIGHT["amb_amt"]; amt = amt[..., None]; mul = mul - (1 - amt) * .26; mul = mul + (lamp - mul) * amt * LIGHT["fill"]
    eye = np.minimum(np.abs(a[..., :3].astype(int) - (220, 150, 50)).max(-1), np.abs(a[..., :3].astype(int) - (245, 201, 92)).max(-1)) < 3
    clear = lambda q: ~np.roll(np.roll(on, -to[0] * q, 1), -to[1] * q, 0); l1, l2, ls = clear(1), clear(2) | clear(3), clear(-1) | clear(-2)
    ll = np.maximum(l1, .5 * l2 * ~ls)[..., None] * amt; col = c * np.where(eye[..., None], 1, mul); col = col + (c * lamp * (1 + LIGHT["gain"]) + lamp * .05 - col) * ll
    o = a.copy(); o[..., :3] = np.clip(col * 255, 0, 255); return o


def tone(lang=1, on=True, near_=True):
    """定调图：灯亮着，主角坐在桌后，客户在对面，凭据摊在灯下。"""
    import copy
    L = Light(1.0 if on else 0.0); d = desk(); sign(d, lang); pel = pelican(); he = hero_sit(); board = np.zeros((H, W), bool); board[DESK[2] + 1:DESK[2] + 4, DESK[0]:DESK[1]] = True
    L.cast(board); B = copy.deepcopy(L); B.cast(pel.solid() | (he[..., 3] > 0), .62)
    o = outside(lang=lang); lay = lambda k, l=L: over(o, k.color(l))
    lay(wall(), B); lay(shelf(), B); lay(tube_light()); lay(blinds()); lay(back_things(), B); lay(rope()); [lay(sheet(i)) for i in range(8)]; lay(ground()); lay(stool_hero()); lay(chair_client()); lay(d); lay(desk_things()); lay(phone()); lay(lamp_stand()); lay(heap()); lay(pel)
    amt = np.floor(np.clip(L.cone * L.shadow * L.att ** .5 * 1.25, 0, 1) * 4 + .5) / 4; amt = np.where(he[..., 3] == 254, .1, np.maximum(amt, .5)); over(o, hero_light(he, amt)); over(o, lamp_head(on))
    if near_: lay(near())
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


def layout():
    """设计图：每样东西占哪一块。"""
    im = tone(near_=False).convert("L").convert("RGB").resize((W * 3, H * 3), 0); im = Image.blend(im, Image.new("RGB", im.size, (18, 22, 24)), .45); d = ImageDraw.Draw(im)
    for n, x0, y0, x1, y1 in (("卷宗架", 8, 20, 132, 228), ("坏灯管", 134, 17, 222, 56), ("晾案卷的绳", 132, 58, 338, 108), ("台灯（投币）", 220, 149, 257, 190), ("桌子", 168, 190, 304, 228), ("垫腿的卷宗", 274, 196, 302, 228), ("主角", 126, 144, 184, 228), ("客户", 281, 132, 368, 228), ("窗·朝雨街", 338, 46, 484, 172), ("百叶", 346, 54, 476, 88), ("暖气片", 370, 182, 462, 228), ("停了的钟", 508, 47, 534, 74), ("公用律师袍", 506, 98, 547, 207), ("接水桶", 491, 209, 511, 228), ("门·通街上", 557, 65, 627, 228), ("前景：卷宗摞", 0, 194, 76, 270), ("前景：矮摞", 404, 250, 498, 270), ("地板下的旧案", 80, 238, 640, 270)):
        d.rectangle((x0 * 3, y0 * 3, x1 * 3, y1 * 3), outline=(208, 178, 120)); d.rectangle((x0 * 3 + 2, y0 * 3 + 2, x0 * 3 + 6 + FONT.getlength(n), y0 * 3 + 18), fill=(18, 22, 24)); d.text((x0 * 3 + 4, y0 * 3 + 2), n, font=FONT, fill=(240, 224, 180))
    return im


if __name__ == "__main__":
    layout().save(DOC / "_design/布局.png"); im = tone(); im.crop((0, 0, 480, 270)).resize((1920, 1080), 0).save(DOC / "定调.png"); im.resize((W * 3, H * 3), 0).save(DOC / "定调_整间.png")
