"""猫娘宝宝星球 · 10 号「猫砂荒地」（代号 sd）主梗概念图（2026-12-25，Claude 云端会话，没接进游戏）。

怎么跑：python3 tools/cat_planet/sd/sd_art.py   → art/cat_planet/sd/_preview/*.png
依赖 numpy、PIL、scipy，牌子上的字用文泉驿点阵正黑 12 格。kit.py 是窝街那份
（tools/cat_planet/street/kit.py，PR 16）原样抄过来的，等那边合并了就该改成引用它。

这张是把整间（10×5 屏）压进 720×270 的一张「主梗图」，不是最后的布局：口子的真位置看 docs/猫娘星球/房间表.md。
主梗：全镇唯一「官方」的挖宝办法是一把立在车上的大猫砂铲，筛了多少年，筛出来的只有挖宝的人。
从左到右：横着停死的铲砂车和大猫砂铲（西口，堵着的捷径 11）→ 满地的坑和「这儿没有」→
先插好牌子再开挖的大个子 → 藏宝图摊 → 挖宝的大坑（坑底有灯光，有人趴着听）。
远处：炮口、一直排到天边的牌子。人物全是占位。
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageFont, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'sd' / '_preview'
W, H = 720, 270
G = 216                                                # 地面
FONT = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

# ---------------------------------------------------------------- 颜色
SAND = Mat(.845, .020, 88, cool=(.045, 300)); SANDD = Mat(.74, .026, 70, cool=(.05, 305))   # 猫砂：发白
CLUMP = Mat(.62, .030, 60); SANDW = Mat(.70, .030, 50)                                    # 结块 / 坑壁
WOOD = Mat(.55, .046, 58); WOODD = Mat(.45, .042, 48); BOARD = Mat(.80, .034, 84)
PINK = Mat(.70, .058, 18); YEL = Mat(.745, .088, 88); YELD = Mat(.66, .094, 76); RUST = Mat(.50, .075, 42)
CREAM = Mat(.83, .030, 86); WHITE = Mat(.88, .016, 90)
RED = Mat(.57, .095, 24); BLUE = Mat(.47, .050, 250); LILAC = Mat(.62, .045, 305); GREEN = Mat(.52, .055, 150)
TECH = Mat(.62, .024, 212); TECHD = Mat(.50, .028, 222); IRON = Mat(.40, .022, 262)
DARK = Mat(.29, .034, 332, lo=-3); GLASS = Mat(.50, .040, 222)
CY = Mat(.88, .085, 196, emis=True)
WARM = Mat(.93, .075, 88, emis=True); WARMD = Mat(.82, .110, 70, emis=True)
FUR = Mat(.70, .046, 68); FURD = Mat(.58, .050, 52); SKIN = Mat(.77, .050, 52); HAIR = Mat(.40, .040, 300)
INK = Mat(.36, .030, 300); REDINK = Mat(.55, .11, 26)
WARMRGB = oklch(.92, .09, 80); FOG = (247, 216, 186)


def q(x):
    return np.rint(x)


def solid(c, m, mat, depth=4., k0=0., amp=1.6, seed=None, th=.6):
    k = q(k0 + amp * relief(m, depth))
    if seed is not None: k = k - 1. * spots(c.XX, c.YY, 7, 5, seed, th)
    c.put(m, mat, k)
    return m


def box(c, x0, y0, x1, y1, mat, k0=0.):
    m = c.rect(x0, y0, x1, y1); c.put(m, mat, k0)
    c.add(c.rect(x0, y0, x1, y0), 1.); c.add(c.rect(x1, y0, x1, y1) | c.rect(x0, y1, x1, y1), -1.)
    return m


def hanzi(c, x, y, s, size=12):
    f = ImageFont.truetype(FONT, size, index=1)
    im = Image.new('1', (c.W, c.H), 0); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((x, y), s, fill=1, font=f)
    return np.array(im) > 0


def sign(c, x, gy, s='这儿没有', lean=0, post=14, mat=BOARD, ink=INK, k=0.):
    """一块牌子。x 是杆子，gy 是杆脚。lean：歪几格。"""
    w = len(s) * 12 + 5
    by = gy - post - 16
    x0 = x - w // 2
    P = [(x0, by + lean), (x0 + w, by - lean), (x0 + w, by + 15 - lean), (x0, by + 15 + lean)]
    c.put(c.line([(x, by + 8), (x + (1 if lean else 0), gy + 3)], 3), WOODD, np.where(c.XX <= x - 1, 0., -1.))
    b = c.poly(P)
    c.put(b, mat, q(k + .5 * bnoise(c.XX, c.YY, 14, 3, x)) - 1. * spots(c.XX, c.YY, 9, 4, x + 1, .62))
    c.add(edge(b, 0, -1), 1.); c.add(edge(b, 0, 1) | edge(b, 1, 0), -1.)
    t = hanzi(c, x0 + 3, by + 1, s)
    if lean:                                                              # 字跟着板子歪
        t2 = np.zeros_like(t)
        for xx in range(x0, x0 + w + 1):
            dy = int(round(lean - 2 * lean * (xx - x0) / w))
            if 0 <= xx < c.W: t2[:, xx] = np.roll(t[:, xx], dy)
        t = t2
    c.put(t & b, ink, 0)
    c.put(c.pts([(x, by + 3), (x, by + 12)]), IRON, 0)
    c.cast(b, 2, 3, 1.5, on=(c.mid == WOODD.id))
    return b


def minisign(c, x, gy, r, big=1):
    """远处的牌子：看不清字，只有两道。"""
    h = 5 + 2 * big; w = 3 + 2 * big
    c.put(c.rect(x, gy - h, x, gy), WOODD, 0)
    c.put(c.rect(x - w, gy - h - 3 - big, x + w, gy - h), BOARD, 0)
    if big: c.put(c.rect(x - w + 1, gy - h - 2, x + w - 1, gy - h - 2), INK, 2)


# ---------------------------------------------------------------- 天
def sky():
    rows = [(-9, (141, 176, 188)), (22, (152, 185, 193)), (46, (165, 195, 198)), (68, (180, 203, 201)), (88, (196, 210, 198)),
            (108, (214, 213, 196)), (124, (227, 216, 194)), (140, (238, 217, 194)), (158, (247, 216, 186)), (180, (253, 211, 181))]
    a = np.zeros((H, W, 3), np.uint8)
    X = np.arange(W)
    for y0, col in rows:
        edge_ = y0 + np.rint(2 * wave(X, 90, y0 + 20) + 1 * wave(X, 23, y0 + 21)).astype(int)
        for x in range(W): a[max(0, edge_[x]):, x] = col
    # 几条长云
    YY, XX = np.mgrid[0:H, 0:W]
    for cy, x0, x1, col, s in ((58, 250, 520, (240, 226, 208), 1), (92, 420, 720, (246, 222, 200), 2), (40, 560, 700, (226, 222, 210), 3), (112, 180, 330, (250, 224, 198), 4)):
        th = 3.5 * np.clip(1 - np.abs((XX - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2, 0, 1) * (1 + .6 * wave(XX, 17, s))
        m = (np.abs(YY - cy - 1.5 * wave(XX, 40, s + 5)) < th) & (YY <= cy + 1)
        a[m] = col
        a[m & (YY >= cy)] = tuple(int(v * .94) for v in col)
    return a


# ---------------------------------------------------------------- 远：炮口和一直排到天边的牌子
def far():
    c = Lay(W, H); X, Y = c.XX, c.YY
    ridge = 166 - 9 * np.clip(1 - np.abs(X - 420) / 260., 0, 1) + 4 * wave(X, 120, 1) + 1.5 * wave(X, 31, 2)
    # 炮：从左边的地平线后面斜着伸出来
    D = 196
    barrel = c.poly([(D + 40, 170), (D + 150, 82), (D + 172, 104), (D + 86, 176)])
    c.put(barrel, TECH, np.where((Y - 82) - (D + 150 - X) * .8 < 12, 1., -1.))
    for t in (.25, .55, .85):
        x, y = D + 40 + 110 * t, 170 - 88 * t
        c.put(c.poly([(x - 3, y - 4), (x + 1, y - 8), (x + 26, y + 18), (x + 22, y + 22)]), TECHD, 0)
    mouth = c.poly([(D + 144, 76), (D + 154, 70), (D + 184, 100), (D + 176, 110)]); c.put(mouth, TECHD, 1)
    for x, y, r_ in ((D + 186, 62, 11), (D + 200, 50, 8), (D + 176, 52, 7), (D + 212, 40, 5)):
        m = c.ell(x - r_, y - r_ * .8, x + r_, y + r_ * .8); c.put(m, WHITE, q(.5 + 1.2 * relief(m, 4)))
    m = Y >= ridge
    c.put(m, SAND, q(-.5 + .8 * bnoise(X, Y, 40, 5, 3) - (Y - ridge) / 30.))
    r = np.random.default_rng(5)
    for _ in range(90):
        x = int(r.integers(4, W - 4)); y = int(ridge[0, x] + r.integers(1, 16))
        minisign(c, x, y, r, 0)
        if r.uniform() < .5: c.add(c.rect(x + 2, y, x + 7, y + 1), -1.)            # 旁边的小坑
    return c.render(fog=(FOG, .58))


# ---------------------------------------------------------------- 中：坑、砂堆、牌子、挖的人
def mid():
    c = Lay(W, H); X, Y = c.XX, c.YY
    gy = 186 + 3 * wave(X, 90, 11) + 1.5 * wave(X, 23, 12)
    r = np.random.default_rng(15)
    heaps = [(int(r.integers(10, W - 10)), int(r.integers(5, 12))) for _ in range(16)]
    for hx, hh in heaps:
        gy = gy - hh * .5 * (1 + np.cos(np.pi * np.clip(np.abs(X - hx) / (hh * 2.6), 0, 1)))
    m = Y >= gy
    slope = np.gradient(gy, axis=1)
    c.put(m, SAND, q(-.2 - 1.8 * slope + .5 * bnoise(X, Y, 30, 4, 13)) - 1. * spots(X, Y, 12, 2, 14, .6) - ((Y - gy) > 10))
    for hx, hh in heaps:                                                          # 每个砂堆旁边一个坑、一块牌子
        px = hx + int(hh * 2.8)
        if px + 12 >= W: continue
        y = int(gy[0, min(W - 1, px + 5)])
        pit = c.ell(px, y - 1, px + 14, y + 4); c.put(pit, SANDW, -3)
        c.add(c.rect(px + 1, y + 4, px + 13, y + 4), 1.)
        minisign(c, px + 18, int(gy[0, min(W - 1, px + 18)]) + 1, r, 1)
    for x in (66, 300, 318, 583, 652):                                            # 插着的铲子
        y = int(gy[0, x]); c.put(c.rect(x, y - 13, x, y), WOODD, 0); c.put(c.rect(x - 1, y - 15, x + 1, y - 13), WOODD, 0)
    for x in (238, 470):                                                          # 远处两个还在挖的小个子
        y = int(gy[0, x])
        c.put(c.rect(x, y - 9, x + 3, y), BLUE, 0); c.put(c.rect(x, y - 13, x + 3, y - 10), SKIN, 0)
        c.put(c.pts([(x, y - 14), (x + 3, y - 14)]), HAIR, 0); c.put(c.rect(x, y - 13, x + 3, y - 13), HAIR, 0)
        c.put(c.line([(x + 4, y - 7), (x + 9, y - 1)], 1), WOODD, 0)
    return c.render(fog=(FOG, .30)), gy


# ---------------------------------------------------------------- 主层
def profile(X):
    gy = G + 2.5 * wave(X, 70, 21) + 1. * wave(X, 17, 22)
    for hx, hh, hw in ((258, 11, 34), (346, 8, 26), (470, 13, 36), (20, 8, 30)):     # 砂堆
        gy = gy - hh * .5 * (1 + np.cos(np.pi * np.clip(np.abs(X - hx) / hw, 0, 1)))
    for px, pw, pd in ((302, 20, 8), (392, 36, 12), (680, 48, 30)):                    # 坑：近沿矮下去
        t = np.clip((pw - np.abs(X - px)) / 14., 0, 1); t = t * t * (3 - 2 * t)
        gy = gy + pd * t
    return gy


def pit_back(c, px, pw, top, k0=-2., glow=False):
    """坑的里壁：先画，后面的地面会把下半截挡住。"""
    X, Y = c.XX, c.YY
    m = (np.abs(X - px) < pw + 2) & (Y >= top)
    lay_ = np.floor((Y + 2 * wave(X, 30, px)) / 7)
    c.put(m, SANDW, q(k0 - (Y - top) / 9. + (cellrand(lay_, 1, px) - .5) * 1.6) - 1. * spots(X, Y, 8, 2, px + 1, .6))
    c.add(m & (X < px - pw + 5), -1.)
    return m


def scoop_truck(c):
    X, Y = c.XX, c.YY
    # ---- 大猫砂铲：立着，铲面冲着我们
    x0, x1, y0, y1 = 52, 172, 28, 128
    tray = c.poly([(x0, y0 + 3), (x0 + 3, y0), (x1 - 3, y0), (x1, y0 + 3), (x1 - 3, y0 + 40), (x1 - 12, y1 - 22), (x1 - 22, y1 - 8), (x1 - 34, y1),
                   (x0 + 34, y1), (x0 + 22, y1 - 8), (x0 + 12, y1 - 22), (x0 + 3, y0 + 40)])
    inner = shrink(tray, 6) | (shrink(tray, 6) & False)
    inner |= np.roll(inner, -4, 0) & tray & (Y < y0 + 20) & (X > x0 + 6) & (X < x1 - 6) & (Y > y0 + 1)   # 铲口是敞的，只有一道薄沿
    c.put(tray, YEL, q(.3 + .7 * bnoise(X, Y, 25, 9, 31)) - 1. * spots(X, Y, 11, 8, 32, .52))
    c.add(tray & ~inner & (Y < y0 + 3), 1.); c.add(tray & ~inner & (X > 112) & (Y > y0 + 3), -1.)
    c.put(inner, YELD, q(-1.2 + .6 * bnoise(X, Y, 19, 7, 33)) - 1. * spots(X, Y, 9, 12, 34, .5))
    c.cast(tray & ~inner, 3, 4, 1.5, on=inner)
    rust = tray & spots(X, Y, 6, 9, 35, .66) & (Y > y0 + 30); c.put(rust, RUST, q(.6 * bnoise(X, Y, 4, 4, 36)))
    ok = shrink(tray, 11)
    slots = np.zeros_like(tray)
    for i, sx in enumerate(range(x0 + 13, x1 - 14, 14)):
        slots |= c.rrect(sx, y0 + 14 + (i % 2) * 2, sx + 6, y0 + 52, 3) & ok
        slots |= c.rrect(sx, y0 + 60, sx + 6, y1 - 12, 3) & ok
    c.add((np.roll(slots, 1, 1) | np.roll(slots, 1, 0)) & inner & ~slots, 1.)          # 槽口朝光的厚边
    c.add((np.roll(slots, -1, 1)) & inner & ~slots, -1.)
    c.clear(slots)
    # 卡在槽上的：一只靴子、一根鱼骨、一只旧项圈
    bt = c.poly([(140, 46), (147, 46), (147, 57), (153, 59), (153, 63), (139, 63)]); c.put(bt, WOODD, q(relief(bt, 3)))
    c.put(c.line([(66, 78), (84, 82)], 1) | c.pts([(69, 76), (69, 81), (73, 77), (73, 82), (77, 78), (77, 83)]), WHITE, 0); c.put(c.ell(83, 79, 89, 85), WHITE, 0)
    col = c.ell(138, 94, 152, 101) & ~c.ell(140, 96, 150, 99); c.put(col, TECH, 0); c.put(c.rect(143, 100, 147, 102), IRON, 0); c.put(c.pts([(145, 101)]), CY, 0)
    # 铲底睡着一个挖宝的（占位小个子）：筛了这么多年，筛出来的只有人
    lip = y1 - 6
    boy(c, 106, lip, pose='sit')
    c.put(c.line([(121, lip - 1), (132, lip - 24)], 1), WOODD, 0); c.put(c.poly([(130, lip - 24), (136, lip - 26), (137, lip - 33), (132, lip - 31)]), TECH, 0)
    text5(c, 96, lip - 40, 'z', CREAM); text5(c, 89, lip - 49, 'Z', CREAM)
    # 槽里往下漏的砂帘
    r = np.random.default_rng(37)
    for i, sx in enumerate(range(x0 + 13, x1 - 14, 14)):
        if i in (0, 3, 4, 7): continue
        pts = [(sx + int(r.integers(1, 6)), y) for y in range(y1 - 12, 172) for _ in range(2) if r.uniform() < .42 - (y - y1) / 300.]
        c.put(c.pts(pts) & ~tray, WHITE, 1)
    # ---- 铲柄：就是吊臂
    arm = c.poly([(x0 + 34, y1), (x1 - 34, y1), (121, y1 + 16), (121, 172), (103, 172), (103, y1 + 16)])
    c.put(arm, YEL, np.select([X < 106, X > 117], [1., -2.], -.5) - 1. * spots(X, Y, 5, 9, 44, .55))
    c.add(arm & (Y > y1 + 18) & (Y.astype(int) % 6 == 0), -1.)                          # 柄上防滑的棱
    c.cast(tray, 0, 4, 1.5, on=arm)
    # ---- 车：横着停死了，斗里全是砂
    by0, by1 = 166, 199
    bed = c.poly([(40, by0 + 2), (196, by0 + 2), (190, by1), (48, by1)])
    load = c.poly(spline([(44, by0 + 2), (60, by0 - 10), (88, by0 - 19), (120, by0 - 13), (150, by0 - 18), (180, by0 - 8), (194, by0 + 2)], False, 10)) & (Y <= by0 + 2)
    c.put(load & ~c.rect(103, 0, 121, 172), SAND, q(.3 + 1.4 * relief(load, 8)) - 1. * spots(X, Y, 9, 3, 38, .6))
    c.put(bed, YEL, q(-.3 + .6 * bnoise(X, Y, 22, 6, 39)) - 1. * spots(X, Y, 10, 6, 40, .5) - 1. * (Y > by1 - 6))
    c.add(c.rect(40, by0 + 2, 196, by0 + 3) & bed, 1.5)
    for x in range(58, 190, 22): c.add(c.rect(x, by0 + 5, x, by1) & bed, -1.); c.add(c.rect(x + 1, by0 + 5, x + 1, by1) & bed, 1.)   # 斗的筋
    c.put(bed & spots(X, Y, 5, 7, 41, .64) & (Y > by0 + 12), RUST, 0)
    stripe = c.rect(52, by1 - 9, 186, by1 - 6) & bed; c.put(stripe & ((X + Y).astype(int) % 10 < 5), IRON, 0)
    # 驾驶室：按大个子造的，没人，座上落了砂
    cab = c.rrect(196, 132, 240, by1, 4); c.put(cab, YEL, q(.2 + .5 * bnoise(X, Y, 15, 9, 42)) - 1. * spots(X, Y, 8, 6, 43, .5))
    c.add(c.rect(196, 132, 240, 133) & cab, 1.); c.add(c.rect(238, 132, 240, by1) & cab, -1.)
    win = c.rrect(202, 138, 234, 164, 3); c.put(win, GLASS, np.where(Y - 138 < (X - 202) * .6, 1., -1.)); c.add(grow(win, 1) & cab & ~win, -1.)
    c.put(c.rect(216, 170, 217, 190) | c.rect(196, 168, 240, 168), YELD, -1)             # 门缝
    c.put(c.rect(232, 176, 235, 178), IRON, 0)
    c.put(c.ell(243, 172, 249, 180), WARMD, 0); c.add(c.ell(243, 172, 249, 180) & (Y > 176), -1)   # 车灯，还亮着一只
    c.put(c.rect(200, 128, 212, 131), IRON, 0)
    c.put(c.rect(58, by1, 232, by1 + 10), IRON, -2)                                   # 底盘
    # 轮子：陷在砂里
    for wx in (70, 128, 214):
        wh = c.ell(wx - 17, 188, wx + 17, 222); c.put(wh, DARK, q(1.4 * relief(wh, 5)))
        tr = wh & ~c.ell(wx - 13, 192, wx + 13, 218) & (((np.arctan2(Y - 205, X - wx) * 7).astype(int)) % 2 == 0); c.add(tr, 1.)
        hub = c.ell(wx - 7, 198, wx + 7, 212); c.put(hub, YELD, q(relief(hub, 3))); c.put(c.ell(wx - 2, 203, wx + 2, 207), IRON, 0)
        c.cast(bed, 0, 4, 1.5, on=wh)
    return tray | bed | cab


def text5(c, x, y, s, mat):
    G5 = {'z': '000111010111000', 'Z': '111001010100111'}
    pts = [(x + j * 4 + i % 3, y + i // 3) for j, ch in enumerate(s) for i, b in enumerate(G5[ch]) if b == '1']
    c.put(c.pts(pts), mat, 0)


def boy(c, x, gy, pose='stand', coat=BLUE, flip=False):
    """占位的小个子：成年人，猫耳朵。x 是身子中线，gy 是脚底（坐着就是屁股）。"""
    X, Y = c.XX, c.YY
    s = -1 if flip else 1
    if pose == 'sit':
        legs = c.rect(x - 5, gy - 4, x + 12, gy - 1); c.put(legs, IRON, np.where(Y < gy - 2, 0., -1.))
        c.put(c.rect(x + 11, gy - 6, x + 14, gy - 1), WOODD, 0)
        body = c.rrect(x - 7, gy - 24, x + 5, gy - 2, 3); solid(c, body, coat, 4., 0., 1.4)
        hy = gy - 31; hx = x + 1                                                   # 头歪着
    elif pose == 'lie':
        body = c.rrect(x - 26, gy - 9, x + 2, gy - 1, 3); solid(c, body, coat, 3., 0., 1.4)
        c.put(c.rect(x - 40, gy - 6, x - 26, gy - 2), IRON, np.where(Y < gy - 4, 0., -1.)); c.put(c.rect(x - 44, gy - 8, x - 40, gy - 2), WOODD, 0)
        hy = gy - 8; hx = x + 9
    else:
        c.put(c.rect(x - 5, gy - 20, x - 2, gy - 1) | c.rect(x + 1, gy - 20, x + 4, gy - 1), IRON, np.where(X % 2 == 0, 0., -1.))
        c.put(c.rect(x - 6, gy - 3, x - 2, gy - 1) | c.rect(x + 1, gy - 3, x + 6, gy - 1), WOODD, 0)
        body = c.poly([(x - 7, gy - 42), (x + 7, gy - 42), (x + 9, gy - 17), (x - 9, gy - 17)]); solid(c, body, coat, 4., 0., 1.4)
        c.put(c.rect(x - 1, gy - 41, x, gy - 18), CREAM, -1)
        hy = gy - 50; hx = x
    head = c.ell(hx - 7, hy - 6, hx + 7, hy + 7); solid(c, head, SKIN, 4., .3, 1.3)
    hair = (c.ell(hx - 8, hy - 8, hx + 8, hy + 4) & (Y < hy - 1 + (X - hx) * s * .25)) | c.poly([(hx - 8, hy - 3), (hx - 6, hy - 13), (hx - 1, hy - 6)]) | c.poly([(hx + 8, hy - 3), (hx + 6, hy - 13), (hx + 1, hy - 6)])
    c.put(hair, HAIR, q(1.2 * relief(hair, 3)))
    c.put(c.pts([(hx - 6, hy - 9), (hx + 6, hy - 9)]), PINK, 0)
    if pose in ('sit', 'lie'):
        c.put(c.pts([(hx - 4, hy + 2), (hx - 3, hy + 2), (hx + 2, hy + 2), (hx + 3, hy + 2)]), HAIR, -1)      # 闭着眼
        c.put(c.pts([(hx - 1, hy + 5), (hx, hy + 5)]), DARK, 0)
    else:
        c.put(c.pts([(hx - 3 * 1, hy + 1), (hx - 3, hy + 2), (hx + 3, hy + 1), (hx + 3, hy + 2)]), HAIR, -2)
        c.put(c.pts([(hx - 1, hy + 5), (hx, hy + 5), (hx + 1, hy + 4)]), RED, 0)
    return body | head | hair


def digger(c, cx, sy):
    """先插好牌子再开挖的大个子（占位），腰以下在坑里。sy 是坑沿。"""
    X, Y = c.XX, c.YY
    parts = []
    torso = c.poly(spline([(cx - 34, sy + 12), (cx - 38, sy - 26), (cx - 32, sy - 52), (cx - 14, sy - 64), (cx + 14, sy - 64),
                           (cx + 32, sy - 52), (cx + 38, sy - 26), (cx + 34, sy + 12)], False, 10))
    r = relief(torso, 16, 1.6)
    c.put(torso, RED, q(2.3 * r - .2) - 1. * spots(X, Y, 9, 6, 141, .55))
    stripe = ((Y - sy + 3 * ((X - cx) / 30.) ** 2).astype(int) % 9 < 2)
    c.put(torso & stripe & (Y > sy - 50), CREAM, q(2.3 * r - 1.2))
    belly = torso & (Y > sy - 6 - 2 * np.cos((X - cx) / 12.)); c.put(belly, FUR, q(1.8 * r)); parts.append(belly)
    c.add(torso & ~belly & np.roll(belly, -1, 0), -2.)
    # 铲子：斜着举过肩，刚扬出去一铲
    shaft = c.line([(cx - 44, sy - 14), (cx + 46, sy - 78)], 3); c.put(shaft, WOOD, 0); c.add(shaft & np.roll(shaft, 1, 0) & np.roll(shaft, -1, 0), 1.)
    blade = c.poly([(cx + 42, sy - 84), (cx + 54, sy - 92), (cx + 68, sy - 86), (cx + 62, sy - 70), (cx + 48, sy - 70)]); solid(c, blade, TECH, 4., 0., 1.6)
    # 两只手
    armL = c.poly(spline([(cx - 30, sy - 54), (cx - 46, sy - 44), (cx - 52, sy - 24), (cx - 44, sy - 8), (cx - 32, sy - 10), (cx - 34, sy - 28), (cx - 22, sy - 46)], True, 8))
    solid(c, armL & (Y < sy - 34), RED, 6., -.3, 1.8); a2 = armL & (Y >= sy - 34); solid(c, a2, FUR, 6., 0., 1.8); parts.append(a2)
    armR = c.poly(spline([(cx + 24, sy - 56), (cx + 40, sy - 50), (cx + 44, sy - 66), (cx + 34, sy - 80), (cx + 24, sy - 74), (cx + 28, sy - 64), (cx + 20, sy - 46)], True, 8))
    solid(c, armR & (Y > sy - 62), RED, 6., -.2, 1.8); a3 = armR & (Y <= sy - 62); solid(c, a3, FUR, 5., .3, 1.8); parts.append(a3)
    c.cast(armL, 2, 1, 1.5, on=torso)
    # 头
    hy = sy - 74
    for sx in (-1, 1):
        ear = c.poly([(cx + sx * 8, hy - 9), (cx + sx * 15, hy - 22), (cx + sx * 20, hy - 4)]); solid(c, ear, FUR, 3., 0., 1.4); parts.append(ear)
        c.put(c.poly([(cx + sx * 11, hy - 9), (cx + sx * 15, hy - 17), (cx + sx * 17, hy - 7)]), PINK, -1)
    head = c.poly(spline([(cx - 20, hy + 2), (cx - 17, hy - 11), (cx, hy - 16), (cx + 17, hy - 11), (cx + 20, hy + 2),
                          (cx + 22, hy + 12), (cx + 12, hy + 20), (cx - 12, hy + 20), (cx - 22, hy + 12)], True, 10))
    solid(c, head, FUR, 9., .4, 2.0); parts.append(head)
    c.cast(head, 0, 3, 2., on=torso)
    for dx in (-3, 0, 3): c.put(c.rect(cx + dx, hy - 14, cx + dx, hy - 11 + abs(dx) // 3), FURD, 0)
    mz = c.ell(cx - 9, hy + 4, cx + 9, hy + 16); c.put(mz, CREAM, q(.5 + 1.2 * relief(mz, 4)))
    c.put(c.rect(cx - 1, hy + 5, cx + 1, hy + 5) | c.pts([(cx, hy + 6)]), PINK, -1)
    c.put(c.pts([(cx, hy + 7), (cx, hy + 8)]) | c.rect(cx - 4, hy + 9, cx + 4, hy + 9), HAIR, -1)
    for sx in (-1, 1):                                                               # 呆呆的圆眼睛，看着铲子
        ex = cx + sx * 11
        c.put(c.rect(ex - 2, hy - 1, ex + 2, hy + 2), WHITE, 0); c.put(c.rect(ex, hy - 1, ex + 1, hy), DARK, 0)
        c.put(c.rect(ex - 2, hy - 2, ex + 2, hy - 2), FURD, -1)
        c.put(c.pts([(cx + sx * 12, hy + 8), (cx + sx * 15, hy + 7), (cx + sx * 13, hy + 11), (cx + sx * 16, hy + 12)]), CREAM, 1)
    fur = np.zeros((H, W), bool)
    for p in parts: fur |= p
    body = fur | torso | armL | armR
    out = (np.roll(fur, 1, 1) | np.roll(fur, 1, 0)) & ~body
    c.put(out & (cellrand(X, Y, 150) < .30) & (c.mid < 0), FURD, -1)
    # 扬出去的砂
    r_ = np.random.default_rng(151)
    pts = []
    for t in np.linspace(0, 1, 60):
        x = cx + 66 + 46 * t; y = sy - 88 - 30 * t + 62 * t * t
        for _ in range(int(4 * (1 - t) + 1)): pts.append((x + r_.normal(0, 2 + 5 * t), y + r_.normal(0, 2 + 4 * t)))
    c.put(c.pts(pts) & (c.mid < 0), WHITE, -1)
    return body


def map_stall(c, x0, gy):
    X, Y = c.XX, c.YY
    # 伞
    c.put(c.rect(x0 + 33, gy - 78, x0 + 34, gy), WOODD, 0)
    um = c.poly(spline([(x0 - 4, gy - 64), (x0 + 12, gy - 78), (x0 + 34, gy - 84), (x0 + 56, gy - 78), (x0 + 72, gy - 64)], False, 10)) & (Y <= gy - 64 + 2 * np.sin(X / 3.))
    seg = ((X - x0 + 4) // 13).astype(int) % 2 == 0
    rr = relief(um, 9)
    c.put(um & seg, RED, q(1.6 * rr + .2) - 1. * spots(X, Y, 7, 4, 61, .55)); c.put(um & ~seg, CREAM, q(1.6 * rr) - 1. * spots(X, Y, 7, 4, 62, .5))
    patch_ = c.rect(x0 + 44, gy - 76, x0 + 50, gy - 71) & um; c.put(patch_, BLUE, 0)
    # 一根绳上晾着的藏宝图：每张的叉都在不同的地方
    c.put(c.curve([(x0 - 30, gy - 58), (x0 + 0, gy - 51), (x0 + 30, gy - 56)], 1), IRON, 0)
    c.put(c.rect(x0 - 31, gy - 60, x0 - 30, gy), WOODD, 0)
    for i, (mx, my, ax, ay) in enumerate(((x0 - 26, gy - 55, 2, 3), (x0 - 12, gy - 52, 7, 8), (x0 + 2, gy - 51, 4, 2), (x0 + 16, gy - 53, 8, 5))):
        m = box(c, mx, my, mx + 11, my + 13, BOARD, 0 - (i % 2))
        c.put(c.curve([(mx + 1, my + 10), (mx + 4, my + 6), (mx + 8, my + 9), (mx + 10, my + 4)], 1) & m, INK, 2)
        c.put(c.pts([(mx + ax, my + ay), (mx + ax - 1, my + ay - 1), (mx + ax + 1, my + ay + 1), (mx + ax - 1, my + ay + 1), (mx + ax + 1, my + ay - 1)]) & m, REDINK, 0)
        c.put(c.pts([(mx + 5, my - 1), (mx + 5, my)]), WOODD, 0)
    # 柜台：一只木箱，上面一摞图、一个钱罐
    box(c, x0 + 6, gy - 22, x0 + 60, gy + 1, WOOD, 0)
    for x in range(x0 + 15, x0 + 60, 11): c.add(c.rect(x, gy - 21, x, gy), -1.)
    c.add(c.rect(x0 + 6, gy - 22, x0 + 60, gy - 20), 1.)
    for j in range(4): box(c, x0 + 10 + j % 2, gy - 25 - j * 2, x0 + 24 + j % 2, gy - 24 - j * 2, BOARD, -(j % 2))
    jar = c.rrect(x0 + 48, gy - 33, x0 + 56, gy - 23, 2); c.put(jar, GLASS, q(1.2 * relief(jar, 3))); c.put(c.rect(x0 + 49, gy - 28, x0 + 55, gy - 24), YEL, 1)
    hanz = hanzi(c, x0 + 9, gy - 17, '都是真的')
    c.put(hanz, CREAM, 1)
    # 卖图的（占位）：站在柜台后面的箱子上，只露上半身
    return um


def big_pit(c, px, pw, gy_at):
    """挖宝的大坑：坑底就是纸箱巷的屋顶，有灯光，听得见底下敲天花板。"""
    X, Y = c.XX, c.YY
    top = 204
    m = pit_back(c, px, pw, top, k0=-2.5)
    c.add(m & (Y > top + 18), -1.)
    c.glow(px - 4, 262, (58, 44, 30, 16), WARMRGB, (.10, .16, .22, .30), clip=m)
    # 绳梯
    for x in (px - 30, px - 22):
        c.put(c.rect(x, top - 6, x, 269) & (m | (Y < top)), WOODD, 0)
    for y in range(top - 2, 270, 6): c.put(c.rect(px - 30, y, px - 22, y) & (m | (Y < top)), WOOD, 0)
    c.put(c.rect(px - 33, top - 12, px - 32, top + 2) | c.rect(px - 20, top - 12, px - 19, top + 2), WOODD, -1)
    # 往下漏的砂
    r = np.random.default_rng(71)
    for x in (px + 14, px + 15, px + 31):
        c.put(c.pts([(x, y) for y in range(top + 2, 270) if r.uniform() < .55]), WHITE, 1)
    # 底下敲天花板：三道小震纹
    for i, (x, y) in enumerate(((px - 2, 250), (px + 6, 244), (px - 9, 243))):
        c.put(c.pts([(x, y), (x + 1, y - 1), (x + 2, y)]), WARM, 0)


def ground(c, midgy):
    X, Y = c.XX, c.YY
    gy = profile(X)
    m = Y >= gy
    d = Y - gy
    slope = np.gradient(gy, axis=1)
    k = q(.4 - .9 * np.clip(slope, -.9, .9) + .5 * bnoise(X, Y, 26, 4, 81)) + 1. * (d < 1) - 1. * (d > 16) - 1. * (d > 34)
    k = k - 1. * spots(X, Y, 12, 2, 82, .60) + 1. * (cellrand(X, Y, 83) < .035)
    c.put(m, SAND, k)
    c.put(m & (cellrand(X // 2, Y // 2, 84) < .012) & (d > 2), CLUMP, 0)                  # 结块
    c.add(m & ((d + 2 * wave(X, 15, 85)).astype(int) % 7 == 4) & (d > 2) & (d < 20), -1.)   # 砂纹
    # 脚印：从车那边一路过来，到大坑边上就没了
    for x in range(250, 640, 9):
        y = int(gy[0, x]) + 2 + (x // 9) % 2
        if slope[0, x] ** 2 < .2: c.add(c.rect(x, y, x + 2, y), -2.)
    c.gy = gy
    return m


def build():
    out = sky()
    X1 = np.arange(W, dtype=float)
    fa = far(); a = fa[..., 3] > 0; out[a] = fa[a][:, :3]
    # 刚发射的一个亮点
    out[14:16, 452:454] = (255, 248, 226); out[17:30:2, 451] = (236, 232, 214)
    md, midgy = mid(); a = md[..., 3] > 0; out[a] = md[a][:, :3]

    c = Lay(W, H); X, Y = c.XX, c.YY
    gy = profile(X)
    # 坑的里壁（在地面之前）
    pit_back(c, 302, 20, 208)
    pit_back(c, 392, 36, 206)
    big_pit(c, 680, 48, gy)
    digger(c, 392, 216)
    scoop_truck(c)
    gm = ground(c, midgy)
    gm2 = np.zeros_like(gm)
    # 铲子底下筛出来的一堆
    heap = (Y >= 214 - 16 * np.clip(1 - np.abs(X - 30) / 34., 0, 1)) & (X < 64) & (Y < 230)
    c.put(heap, SAND, q(.6 - .8 * np.sign(X - 30)) - 1. * spots(X, Y, 8, 3, 91, .6))
    # 牌子
    gi = lambda x: int(c.gy[0, x])
    sign(c, 274, gi(274), '这儿没有', lean=1)
    sign(c, 340, gi(340), '也没有', lean=-1, post=9)
    sign(c, 450, gi(450) + 2, '这儿没有', lean=0, post=17, mat=CREAM, k=1.)             # 她的：崭新的，先插上了
    # 图摊和卖图的
    boy(c, 556, gi(556) - 14, coat=GREEN)
    map_stall(c, 508, gi(530) + 1)
    sign(c, 596, gi(596), '快到了', lean=1, post=13)                                    # 大坑边上那块
    # 趴在大坑边上听的人
    boy(c, 628, gi(622) + 1, pose='lie', coat=LILAC)
    # 插着的铲子、一只空桶
    for x in (242,):
        y = gi(x); c.put(c.rect(x, y - 24, x + 1, y + 2), WOOD, np.where(X == x, 0., -1.)); c.put(c.rect(x - 3, y - 27, x + 4, y - 25), WOODD, 0)
    # 影子：傍晚，往右下拖
    obj = (c.mid >= 0) & ~gm & ~gm2
    c.cast(obj & (Y > 150), 6, 3, 1.5, on=gm | gm2, grow=0)
    c.cast(obj & (Y > 190), 3, 1, 1., on=gm | gm2)
    main = c.render()
    a = main[..., 3] > 0; out[a] = main[a][:, :3]

    # 前景：压暗的剪影（一块歪牌子、一把铲子）
    f = Lay(W, H)
    b = f.poly([(-6, 236), (58, 228), (60, 252), (-4, 262)]) | f.line([(24, 250), (20, 270)], 5)
    f.put(b, DARK, 1); f.put(hanzi(f, 4, 236, '没有') & b, DARK, -1)
    dune = f.YY > 262 + 3 * wave(f.XX, 40, 99); f.put(dune, DARK, 1)
    fr = f.render(); a = fr[..., 3] > 0; out[a] = fr[a][:, :3]
    return np.dstack([out, np.full((H, W), 255, np.uint8)])


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    a = build()
    save(a, OUT / '猫砂荒地_主梗.png'); save(a, OUT / '猫砂荒地_主梗_3倍.png', 3)
    for name, (x0, x1) in (('镜头_大猫砂铲', (0, 360)), ('镜头_图摊和大坑', (360, 720))):
        save(np.ascontiguousarray(a[:, x0:x1]), OUT / f'{name}_4倍.png', 4)
    print('ok', a.shape)
