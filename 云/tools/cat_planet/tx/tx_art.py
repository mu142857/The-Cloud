"""猫娘宝宝星球 · 9 号 天线林（代号 tx），第一张场景图（2026-12-25，Claude 云端会话，没接进游戏）。

    python3 tools/cat_planet/tx/tx_art.py        → art/cat_planet/tx/*.png 和 _preview/

这一张只画两屏宽的「主镜头」，把这间的三个看点放在一起给作者（Lyu）看，不是整间 10×5 屏的地图：
  一、高：站在全星球最高的地方，脚下是云，云底下是整个镇子和炮口；路是猫爬架的板子和一座吊桥。
  二、保安怕高：巡逻走到吊桥正中间就不敢动了，盘在桅杆上，尾巴炸成瓶刷；柱子上一路抓痕，
      饭是别人用鱼竿吊过去的。桥头的牌子写着「别往下看」。
  三、订单：屏幕上滚「还差 0412 只」；控制小屋（猫包）里的小个子接一单叹一口气，纸带从窗口一直垂到云里；
      大碟子背面有人刷了一排排「正」字，最后一个只写了三笔，油漆桶还挂着。

画图库用窝街那一套（tools/cat_planet/street/kit.py 和 street_art.py 里的麻绳柱、绒布板、颜色），
所以和窝街是同一种材质和明暗。时间比窝街晚：天刚擦黑，镇上的灯开始亮（房间表写的是夜里订单最多）。
人物是占位：保安 guard.py；小屋里的小个子是从男性小样「发射站职员」上截的（_占位_职员.png）。
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'street'))
from kit import *
import street_art as S
from street_art import (CREAM, CREAMD, YEL, YELD, PINK, ROPE, ROPEW, WOOD, WOODD, CARD, CARDD, TAPE, DARK, DARK2, IRON, TECH,
                        TECHD, CY, CYD, CYX, WARM, WARMD, WHITE, RED, BLUE, INK, CYRGB, WARMRGB, q, sisal, shelf_board, cylk)
import guard

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'tx'
FONT = ImageFont.truetype(str(ROOT / 'fonts' / 'PixelFont.ttf'), 12)
MW, H, DECK = 960, 270, 188                              # 板面第一行
GX, GSAG = 400, 15                                       # 保安那根桅杆，吊桥在这儿坠下去多少

BONE = Mat(.86, .028, 88); BONED = Mat(.74, .034, 70)
DUSK = oklch(.66, .055, 318)                             # 近处的东西朝这个颜色靠一点：天擦黑
HAZE = oklch(.80, .058, 28)


def text_mask(c, s, x, y):
    im = Image.new('L', (c.W, c.H), 0); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.text((x, y), s, font=FONT, fill=255); return np.array(im) > 127


# ---------------------------------------------------------------- 天
SKY = [(.55, .062, 272), (.585, .062, 280), (.62, .062, 290), (.66, .062, 303), (.70, .062, 320), (.74, .064, 340),
       (.78, .068, 2), (.815, .072, 22), (.85, .075, 40), (.88, .074, 56), (.905, .066, 70)]


def build_sky():
    W = 480
    YY, XX = np.mgrid[0:H, 0:W].astype(float)
    cols = np.array([oklch(*c) for c in SKY], np.uint8)
    t = (YY / 218.) ** .85 * (len(SKY) - 1) + .35 * np.sin(XX / 480 * 2 * np.pi + YY * .02) + .22 * np.sin(XX / 480 * 6 * np.pi + 1.3)
    a = cols[np.clip(t.astype(int), 0, len(SKY) - 1)]
    r = np.random.default_rng(3)
    for i in range(26):                                   # 刚出来的几颗星，只在最上面
        x, y = int(r.integers(0, W)), int(r.integers(2, 70))
        if r.uniform() < 1 - y / 80.: a[y, x] = oklch(.90, .03, 95) if i % 4 else oklch(.95, .02, 190)
    hi, lo = oklch(.90, .05, 50), oklch(.70, .06, 330)     # 高处的长云：下沿被落日照亮，上面是暗的
    for (cx, cy, w, h) in ((110, 40, 130, 6), (360, 62, 150, 7), (230, 100, 170, 5), (440, 128, 100, 4), (50, 142, 120, 4)):
        d = ((XX - cx) / w) ** 2
        top = cy - h * (1 - d) * (.6 + .4 * np.sin(XX * .11 + cy)) - 1.2 * np.sin(XX * .31 + cy)
        bot = cy + h * .45 * (1 - d) + .8 * np.sin(XX * .23)
        m = (d < 1) & (YY > top) & (YY < bot)
        for dx in (-480, 480): m |= (((XX - cx - dx) / w) ** 2 < 1) & (YY > top) & (YY < bot)
        a[m] = lo; a[m & (YY > bot - 2 - (h > 5))] = hi
    for (x0, y0, n) in ((402, 30, 22), (150, 86, 12)):     # 已经发出去的：一个亮点拖一条尾巴，往右上走
        for i in range(n):
            x, y = x0 - i, y0 + int(i * 1.7)
            a[y, x] = (a[y, x].astype(float) * (i / n) + np.array(oklch(.95, .03, 190), float) * (1 - i / n)).round()
        a[y0 - 1:y0 + 1, x0:x0 + 2] = oklch(.955, .035, 190)
    return np.dstack([a, np.full((H, W), 255, np.uint8)])


# ---------------------------------------------------------------- 脚底下：云，云底下的镇子和炮口
F_GND = Mat(.64, .050, 325, lo=-5, hi=3); F_TOWN = Mat(.54, .052, 312, lo=-4, hi=3); F_TOWN2 = Mat(.47, .054, 300, lo=-4, hi=3)
F_CAN = Mat(.62, .034, 240, lo=-4, hi=3, warm=(.05, 60), cool=(.04, 270)); F_CLOUD = Mat(.88, .040, 40, lo=-4, hi=2, cool=(.06, 320))


def build_far():
    c = Lay(MW, H); X, Y = c.XX, c.YY
    hor = 214 + 3 * wave(X, 140, 3) + 1.5 * wave(X, 37, 4)
    c.put(Y >= hor, F_GND, q(1.6 - (Y - hor) / 13.) - 1. * spots(X, Y * 3, 40, 14, 6, .45))
    for x0, w, h in ((80, 190, 11), (420, 260, 15), (760, 200, 9)):        # 地平线上的丘
        m = (Y >= hor - h * np.clip(1 - ((X - x0) / w) ** 2, 0, 1)) & (Y < hor + 1); c.put(m, F_GND, np.where(Y < hor - h * .5, 2., 1.))
    r = np.random.default_rng(11)

    def dome(x, base, w, mat, lit):
        h = w * .62
        m = c.ell(x, base - h, x + w, base + h) & (Y <= base)
        m |= c.poly([(x + w * .12, base - h * .7), (x + w * .16, base - h * 1.25), (x + w * .36, base - h * .93)])
        m |= c.poly([(x + w * .88, base - h * .7), (x + w * .84, base - h * 1.25), (x + w * .64, base - h * .93)])
        c.put(m, mat, np.where((X - x) < w * .45, 1., -1.) + 1. * (Y < base - h * .6))
        if lit: c.put(c.rect(x + w * .42, base - h * .5, x + w * .42 + max(1, w // 7), base - 1), WARMD, 0)

    def tower(x, base, w, hh, mat, lit):
        for i in range(int(hh // (w * .7))):
            y = base - i * w * .7
            c.put(c.rect(x - 1, y - 1, x + w + 1, y - 1), mat, 1); c.put(c.rect(x + 1, y - w * .55, x + w * .55, y - 2), mat, -1)
            if lit and i % 2: c.put(c.pts([(x + 2, y - 3)]), WARMD, 0)
        c.put(c.rect(x, base - hh, x, base) | c.rect(x + w, base - hh, x + w, base), mat, 0)

    for base, w0, w1, mat, gap, p in ((230, 4, 8, F_TOWN, 9, .35), (243, 7, 13, F_TOWN, 12, .55), (259, 11, 22, F_TOWN2, 15, .7)):
        x = int(r.integers(0, 10))
        while x < MW:
            w = int(r.integers(w0, w1 + 1)); lit = r.uniform() < p
            if 210 < x < 312 and base > 235: x += w; continue                 # 炮口广场是空地
            if r.uniform() < .25: tower(x, base, max(4, w // 2), w * r.uniform(1.6, 3.), mat, lit); x += w // 2 + int(r.integers(2, gap))
            else: dome(x, base, w, mat, lit); x += w + int(r.integers(1, gap))
        c.put(c.rect(0, base, MW, base + 1), mat, -1)
        for i in range(60):                                                    # 街灯：一串暖点
            if r.uniform() < p: c.put(c.pts([(int(r.integers(0, MW)), base + 2)]), WARM, 0)
    # 爬架公寓：十一屏高的猫爬架，顶快够到你脚下了。西桥头的缆绳就是从它那儿拉过来的
    for (x, w, top) in ((40, 5, 150), (84, 5, 138)):
        c.put(c.rect(x, top, x + w, H), F_TOWN, np.where(X < x + 2, 1., -1.) - 1. * ((Y.astype(int) % 3) == 0))
    for i, y in enumerate(range(150, H, 17)):
        c.put(c.rect(30 - (i % 2) * 6, y, 100 + (i % 3) * 5, y + 2), F_TOWN, np.where(Y == y, 2., -1.))
        if i % 2: bx_ = 48 + (i % 3) * 9; c.put(c.rect(bx_, y - 11, bx_ + 13, y - 1), F_TOWN, 0); c.put(c.rect(bx_ + 4, y - 8, bx_ + 8, y - 4), WARMD if i % 4 == 1 else F_TOWN2, 0)
    # 炮口：从广场斜着伸上来，口朝右上，刚打完一发，烟一直升到你站的高度
    ax, ay, bx, by = 236., 286., 292., 222.
    L_ = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L_, (by - ay) / L_; nx, ny = -uy, ux
    a_ = (X - ax) * ux + (Y - ay) * uy; b_ = (X - ax) * nx + (Y - ay) * ny
    brl = (a_ > 0) & (a_ < L_) & (np.abs(b_) < 9); t = b_ / 9
    c.put(brl, F_CAN, np.select([t < -.6, t < -.1, t < .5], [1., 2., 0.], -2.))
    for a0, w in ((20, 3), (46, 3), (L_ - 8, 8)):
        ring = (a_ > a0) & (a_ < a0 + w) & (np.abs(b_) < 11); c.put(ring, F_CAN, np.select([t < -.5, t < .2], [3., 1.], -2.))
    c.put((a_ > L_ - 1.5) & (a_ < L_ + 1) & (np.abs(b_) < 8), F_CAN, -4)
    for a0 in range(12, int(L_) - 12, 7): c.put(c.pts([(ax + ux * a0 + nx * 2, ay + uy * a0 + ny * 2)]), CYD, 0)
    sm = Mat(.86, .034, 30, lo=-3, hi=2, cool=(.06, 320))
    for (cx, cy, rr, k0) in ((362, 208, 10, 0), (372, 198, 8, 1), (358, 196, 7, 1), (380, 186, 9, 0), (372, 174, 7, 1), (388, 170, 6, 0), (384, 158, 5, 1), (394, 150, 4, 0), (392, 140, 3, 1), (398, 130, 3, 0), (396, 121, 2, 1), (401, 113, 2, 0)):
        cx -= 60
        m = c.ell(cx - rr, cy - rr * .8, cx + rr, cy + rr * .8); c.put(m, sm, k0 + q(1.3 * relief(m, rr * .7)))
    # 云在你脚下：一长条一长条，上沿亮下沿暗，把镇子遮掉几段
    for (cx, cy, w, h, s) in ((120, 226, 150, 8, 1), (560, 221, 190, 9, 2), (850, 229, 130, 7, 3), (700, 240, 120, 6, 4), (250, 245, 110, 6, 5), (20, 250, 90, 6, 6), (460, 252, 80, 5, 7)):
        d = ((X - cx) / w) ** 2
        top = cy - h * (1 - d) * (.6 + .4 * np.sin(X * .13 + s)) - 1.4 * np.sin(X * .29 + s * 2)
        bot = cy + h * .4 * (1 - d) + .8 * np.sin(X * .21 + s)
        m = (d < 1) & (Y > top) & (Y < bot); c.put(m, F_CLOUD, np.where(Y < top + 2, 2., np.where(Y > bot - 2, -2., 0.)))
    return c.render(fog=(HAZE, .22))


# ---------------------------------------------------------------- 鱼骨天线
def fishbone(c, x, y, L, deg, seed=0, mat=None, lamp=True, th=1.):
    """一根鱼骨：尾巴在 (x,y)，头朝 deg 度的方向（0 = 朝右，往上是正）。L 是脊骨长。"""
    mat = mat or BONE; X, Y = c.XX, c.YY
    ux, uy = math.cos(math.radians(deg)), -math.sin(math.radians(deg)); nx, ny = -uy, ux
    a_ = (X - x) * ux + (Y - y) * uy; b_ = (X - x) * nx + (Y - y) * ny
    up = np.where(b_ * ny + 0 < 0, 1., -1.)                                   # 朝上的那排肋亮
    spine = (a_ > -2) & (a_ < L) & (np.abs(b_) < th); c.put(spine, mat, 0)
    n = max(4, int(L // 7)); r = np.random.default_rng(seed)
    for i in range(n):
        a0 = 5 + i * (L - 10) / (n - 1); ln = L * .30 * (.45 + .55 * math.sin(math.pi * (i + .8) / (n + .6)))
        for sd in (-1, 1):
            if r.uniform() < .08: continue                                    # 断了的肋
            l2 = ln * (r.uniform(.45, .7) if r.uniform() < .12 else 1)
            rib = (np.abs(a_ - a0 + np.abs(b_) * .38) < .75) & (b_ * sd > 0) & (np.abs(b_) < l2)
            c.put(rib, mat, 1. if sd * ny < 0 else -1.)
    tail = (a_ < 0) & (a_ > -L * .22) & (np.abs(b_) < -a_ * .85 + 1) & ~((a_ < -L * .13) & (np.abs(b_) < (-a_ - L * .13) * 1.1))
    c.put(tail, mat, np.where(b_ * ny < 0, 1., -1.))
    hr = max(3.5, L * .11)
    head = (((a_ - L - hr * .7) / (hr * 1.25)) ** 2 + (b_ / hr) ** 2 < 1)
    c.put(head, mat, np.where((b_ * ny + (a_ - L) * .0) < -hr * .2 * abs(ny), 1., 0.) - 1. * (b_ * ny > hr * .45 * abs(ny)))
    jaw = head & (np.abs(b_ * ny - hr * .35 * abs(ny)) < .6) & (a_ > L + hr * .8); c.add(jaw, -3.)
    ex, ey = x + ux * (L + hr * .7) + nx * (-hr * .25) * np.sign(ny), y + uy * (L + hr * .7) + ny * (-hr * .25) * np.sign(ny)
    if lamp:
        c.put(c.pts([(ex, ey)]), CY, 0); c.glow(ex, ey, (4,), CYRGB, (.16,))
    else: c.put(c.pts([(ex, ey)]), DARK, 0)
    return (x + ux * L * .45, y + uy * L * .45)                               # 装在桅杆上的那一点


def mast(c, x, top, seed, w=9, worn=(), bone=None):
    """一根缠麻绳的桅杆，顶上一个铁箍，鱼骨架在箍上。bone=(L, deg)。"""
    m = sisal(c, x - w // 2, x + w // 2, top, H, seed, worn=worn)
    capm = c.rect(x - w // 2 - 1, top - 3, x + w // 2 + 1, top); c.put(capm, IRON, cylk(c.XX, x - w // 2 - 1, w + 2))
    if bone:
        L, deg = bone
        ux, uy = math.cos(math.radians(deg)), -math.sin(math.radians(deg))
        c.put(c.rect(x - 1, top - 9, x, top - 3), IRON, 0)
        fishbone(c, x - ux * L * .45, top - 9 - uy * L * .45, L, deg, seed)
    return m


def cable(c, a, b, sag, mat=None, k=-1, flags=0, seed=0):
    P = spline([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag), b], False, 16)
    c.put(c.line(P, 1), mat or IRON, k)
    r = np.random.default_rng(seed)
    for i in range(flags):                                                    # 系在线上的布条，全往右飘：这儿风大
        px, py = P[int(len(P) * (i + 1) / (flags + 1))]
        n = int(r.integers(4, 9)); mt = (PINK, YEL, BLUE, WHITE)[int(r.integers(0, 4))]
        c.put(c.line([(px, py + 1), (px + n * .6, py + 2), (px + n, py + 1 + int(r.integers(0, 3)))], 1), mt, 0)
        c.put(c.pts([(px, py + 1)]), mt, -2)


# ---------------------------------------------------------------- 中景：远一点的那片鱼骨
M_MAST = Mat(.62, .045, 60, lo=-3, hi=2); M_BONE = Mat(.80, .030, 80, lo=-3, hi=2)


def build_mid():
    c = Lay(MW, H); X, Y = c.XX, c.YY
    r = np.random.default_rng(21)
    tops = []
    for x in (62, 128, 196, 302, 356, 470, 528, 640, 742, 790, 884, 932):
        top = int(r.integers(70, 150)); w = int(r.integers(3, 6))
        m = c.rect(x, top, x + w, H); c.put(m, M_MAST, np.where(X < x + w * .5, 1., -1.) - 1. * ((Y.astype(int) % 3) == 0))
        L = int(r.integers(20, 44)); deg = float(r.integers(8, 40))
        ux, uy = math.cos(math.radians(deg)), -math.sin(math.radians(deg))
        fishbone(c, x + w / 2 - ux * L * .45, top - 4 - uy * L * .45, L, deg, seed=x, mat=M_BONE, lamp=(x % 3 == 0), th=.8)
        c.put(c.rect(x + w // 2, top - 4, x + w // 2, top), M_MAST, -1)
        tops.append((x + w // 2, top))
    for (a, b) in zip(tops, tops[1:]):
        if abs(a[0] - b[0]) < 130: cable(c, a, b, 14, M_MAST, -1)
    return c.render(fog=(HAZE, .60))


# ---------------------------------------------------------------- 主层
def deck_y(x):
    """吊桥的板面：两头挂在 272 和 540 的板沿上，保安坐的地方坠成一个尖。"""
    x = np.asarray(x, float)
    t = np.where(x < GX, (x - 272) / (GX - 272), (540 - x) / (540 - GX))
    return DECK + GSAG * np.clip(t, 0, 1) ** 1.6


def bridge(c):
    X, Y = c.XX, c.YY
    r = np.random.default_rng(8)
    rail = lambda x: deck_y(x) - 20 + 4 * np.sin((np.asarray(x, float) - 272) / 268 * math.pi * 2) ** 2
    xs = np.arange(272, 541)
    c.put(c.line(list(zip(xs, rail(xs))), 1), ROPE, 0); c.put(c.line(list(zip(xs, rail(xs) + 1)), 1), ROPE, -2)
    for x in range(278, 540, 11):                                             # 吊绳
        if abs(x - GX) < 8: continue
        c.put(c.rect(x, rail(x) + 1, x, deck_y(x)), ROPE, -1 - (x % 2))
    x = 273
    while x < 538:                                                            # 一块块板，宽窄不一，缺两块
        w = int(r.integers(6, 10)); y0 = float(deck_y(x)); y1 = float(deck_y(x + w))
        if not (x in range(300, 312) or 470 < x < 480 or abs(x + w / 2 - GX) < 6):
            m = c.poly([(x, y0), (x + w - 1, y1), (x + w - 1, y1 + 2), (x, y0 + 2)])
            c.put(m, WOOD, np.where(Y <= np.minimum(y0, y1) + .5, 2., -1.) + q((r.uniform() - .5) * 1.4))
        x += w + 1
    c.put(c.line(list(zip(xs, deck_y(xs) + 3)), 1), ROPE, -2)                # 兜底的一根绳
    for x in (306, 474):                                                      # 缺板的地方垂着断绳头
        c.put(c.rect(x, deck_y(x) + 3, x, deck_y(x) + 8), ROPEW, -1)


def left_stage(c):
    X, Y = c.XX, c.YY
    mast(c, 36, 78, 31, bone=(44, 24)); mast(c, 118, 40, 32, w=11, bone=(72, 30), worn=((120, 150),)); mast(c, 214, 98, 33, bone=(28, 14))
    cable(c, (-4, 150), (36, 80), 10, ROPE, -1)                              # 西桥头：从爬架公寓拉过来的缆绳
    cable(c, (36, 76), (118, 38), 16, flags=3, seed=1); cable(c, (118, 38), (214, 96), 18, flags=3, seed=2); cable(c, (214, 96), (GX, 30), 30, flags=5, seed=3)
    shelf_board(c, -4, 272, DECK, 41)
    for x in (36, 118, 214):                                                  # 板底下的斜撑
        for sd in (-1, 1): c.put(c.line([(x + sd * 5, DECK + 26), (x + sd * 22, DECK + 8)], 2), WOODD, -1 if sd > 0 else 0)
    # 看风景的投币望远镜，朝下对着镇子
    c.put(c.rect(170, DECK - 22, 171, DECK - 1), IRON, 0); c.put(c.rect(166, DECK - 2, 175, DECK - 1), IRON, -1)
    sc = c.poly([(160, DECK - 31), (178, DECK - 24), (176, DECK - 19), (158, DECK - 26)]); c.put(sc, TECH, np.where(Y < DECK - 26 + (X - 160) * .39, 1., -1.))
    c.put(c.pts([(178, DECK - 23), (178, DECK - 21)]), CYD, 0); c.put(c.rect(168, DECK - 16, 173, DECK - 12), YELD, 0); c.put(c.pts([(170, DECK - 14)]), DARK, 0)
    # 保安的岗：凳子、饭盒、三个空罐头
    c.put(c.rect(226, DECK - 13, 242, DECK - 11), PINK, np.where(Y == DECK - 13, 1., -1.))
    for x in (228, 240): c.put(c.rect(x, DECK - 10, x, DECK - 1), WOOD, -1)
    c.put(c.rect(229, DECK - 18, 237, DECK - 14), BLUE, np.where(Y == DECK - 18, 1., 0.)); c.put(c.rect(232, DECK - 19, 234, DECK - 19), IRON, 0)
    for (x, y) in ((246, DECK - 6), (252, DECK - 6), (249, DECK - 12)):
        c.put(c.rect(x, y, x + 4, y + 5), TECH, np.where(X == x, 1., np.where(X == x + 4, -2., 0.))); c.put(c.rect(x, y + 2, x + 4, y + 3), RED, 0)
    # 桥头的牌子
    c.put(c.rect(262, DECK - 34, 263, DECK - 1), WOOD, 0)
    b = c.rect(236, DECK - 52, 290, DECK - 35); c.put(b, CREAM, np.where(Y == DECK - 52, 1., 0.) - 1. * spots(X, Y, 9, 5, 4, .6) - 1. * (Y == DECK - 35))
    c.put(c.pts([(238, DECK - 50), (288, DECK - 50), (238, DECK - 37), (288, DECK - 37)]), IRON, 0)
    c.put(text_mask(c, '别往下看', 239, DECK - 51) & b, INK, 0)
    c.cast(b, 1, 2, 1., on=c.mid == WOOD.id)
    # 鱼竿：夹在牌子柱上，把一个罐头吊到保安嘴边
    P = spline([(263, DECK - 22), (300, DECK - 62), (344, DECK - 82), (366, DECK - 78)], False, 14)
    c.put(c.line(P, 1), WOODD, 0)                                            # 线和罐头在 people() 里画，要盖在保安前面


def guard_mast(c):
    X, Y = c.XX, c.YY
    m = mast(c, GX, 34, 35, w=13, bone=(56, 26), worn=((66, 104),))
    for x, y0, y1 in ((396, 58, 92), (399, 50, 100), (402, 60, 112), (405, 72, 104)):   # 一路滑下来的爪痕
        c.add(c.rect(x, y0, x, y1) & m, -2.)
    r = np.random.default_rng(5)
    return [(int(r.integers(410, 470)), int(r.integers(96, 170))) for i in range(7)]   # 被风吹走的毛


def hut(c):
    """控制小屋：一只猫包。左边是栅栏门，中间的窗里是接订单的小个子，屋顶上架着屏幕。"""
    X, Y = c.XX, c.YY
    x0, x1, y0 = 584, 678, DECK - 62
    body = c.rrect(x0, y0, x1, DECK - 1, 9)
    k = q(1.5 * relief(body, 7)) - 1. * spots(X, Y, 17, 11, 51, .6) - 1. * (Y > DECK - 9 + 2 * wave(X, 7, 52))
    c.put(body, CREAM, k)
    c.add(body & (np.abs(Y - (y0 + 30)) < .6), -2.); c.add(body & (Y == y0 + 31), 1.)          # 猫包上下两半的合缝
    for x in (x0 + 6, x1 - 9):                                                                   # 卡扣
        c.put(c.rect(x, y0 + 27, x + 3, y0 + 34), YELD, np.where(X == x, 1., -1.))
    hd = c.rrect(x0 + 30, y0 - 7, x1 - 30, y0 + 2, 3) & ~c.rrect(x0 + 34, y0 - 4, x1 - 34, y0 + 4, 2); c.put(hd & ~body, YELD, np.where(Y < y0 - 5, 1., -1.))   # 提手
    for i in range(3):                                                                           # 透气孔
        c.put(c.rect(x1 - 14 + i * 4, y0 + 10, x1 - 13 + i * 4, y0 + 16), DARK, 0)
    door = c.rrect(x0 + 6, y0 + 36, x0 + 26, DECK - 1, 4); c.put(door, DARK, 0)                  # 栅栏门：小个子的门
    c.put(door & (((X - x0).astype(int) % 4) == 0), IRON, 1); c.put(door & (Y == y0 + 46), IRON, 0)
    c.add(grow(door, 1) & body & ~door, -1.)
    win = c.rrect(x0 + 36, y0 + 10, x0 + 76, y0 + 42, 3); c.put(win, DARK2, q(.6 * bnoise(X, Y, 9, 7, 53)))
    c.add(grow(win, 2) & body & ~win, 1.); c.add(grow(win, 1) & body & ~win, -3.)
    sill = c.rect(x0 + 33, y0 + 43, x0 + 79, y0 + 45); c.put(sill, CREAMD, np.where(Y == y0 + 43, 2., -1.))
    # 窗里的桌子：一台小屏幕、一摞订单、茶杯（凉了）
    mon = c.rect(x0 + 62, y0 + 26, x0 + 72, y0 + 35); c.put(mon, TECHD, -1); c.put(c.rect(x0 + 63, y0 + 27, x0 + 70, y0 + 33), CYD, 0)
    c.put(c.rect(x0 + 64, y0 + 28, x0 + 68, y0 + 28) | c.rect(x0 + 64, y0 + 30, x0 + 66, y0 + 30), CY, 0)
    c.put(c.rect(x0 + 38, y0 + 36, x0 + 75, y0 + 42), WOODD, np.where(Y == y0 + 36, 1., -1.))
    for i in range(5): c.put(c.rect(x0 + 39 + (i % 2), y0 + 35 - i, x0 + 46 + (i % 2), y0 + 35 - i), WHITE, -i % 2 - 1)
    c.glow(x0 + 62, y0 + 30, (16, 9), CYRGB, (.10, .16), clip=win)
    # 订单纸带：从窗台下的出纸口出来，堆在板上，再从板沿垂下去，一直垂到云里
    slot = c.rect(x0 + 44, y0 + 48, x0 + 56, y0 + 49); c.put(slot, DARK, 0)
    tp = [(x0 + 50, y0 + 49), (x0 + 49, DECK - 6), (x0 + 40, DECK - 2), (x0 + 30, DECK - 4), (x0 + 18, DECK - 1), (x0 - 8, DECK - 3), (x0 - 28, DECK - 1), (541, DECK - 1),
          (538, DECK + 12), (534, DECK + 30), (538, DECK + 48), (532, DECK + 66), (535, H + 4)]
    P = spline(tp, False, 10); tape = c.line(P, 2)
    c.put(tape, WHITE, 0); c.put(tape & (((X + Y * 2).astype(int) % 5) == 0), WHITE, -3)
    # 屋顶的屏幕：两根支腿，黑底青字
    for x in (x0 + 12, x1 - 13): c.put(c.rect(x, y0 - 16, x + 1, y0 + 1), IRON, 0)
    fr = c.rrect(x0 - 2, y0 - 40, x1 + 2, y0 - 15, 2); c.put(fr, TECHD, q(1.2 * relief(fr, 3)))
    scr = c.rect(x0 + 1, y0 - 37, x1 - 1, y0 - 18); c.put(scr, DARK, -1)
    tm = text_mask(c, '还差 0412 只', x0 + 9, y0 - 35) & scr; c.put(tm, CY, 0)
    c.put(tm & (Y.astype(int) % 2 == 0), CYD, 0)                                               # 扫描线
    c.put(scr & (X == x0 + 71), DARK, 0)                                                         # 坏了一列
    c.glow((x0 + x1) / 2, y0 - 27, (38, 26), CYRGB, (.05, .08), sy=.45)
    c.put(c.pts([(x1 - 3, y0 - 38)]), WARMD, 0)
    c.cast(fr, 2, 3, 1., on=body)
    # 屋顶上两根小鱼骨
    # （屋顶右边空着：叹的气从透气孔往右上飘）
    return (x0 + 56, y0 + 12)


def dish(c):
    """大碟子：背朝着你。铆的一瓣一瓣，背面被人用白漆刷了一排排「正」字。"""
    X, Y = c.XX, c.YY
    cx, cy, R = 826, 96, 60
    mast(c, cx, cy + 20, 71, w=13)
    for sd in (-1, 1): c.put(c.line([(cx + sd * 4, DECK - 20), (cx + sd * 34, cy + 40)], 2), IRON, -1 if sd > 0 else 0)   # 叉架
    d = np.hypot(X - cx, Y - cy); m = d < R
    k = q(2.0 * relief(m, 34, 2.0)) + np.select([d > R - 2, d > R - 4], [1., -1.], 0.)
    ang = np.degrees(np.arctan2(Y - cy, X - cx)) % 360
    seamm = (np.abs(((ang + 11) % 30) - 15) * d * math.pi / 180 < .55) & (d > 9) & (d < R - 4)
    k = k - 1. * seamm - 1. * (np.abs(d - 30) < .7) - 1. * spots(X, Y, 23, 15, 72, .5)
    k = k - 1. * ((Y > cy + 14 + 5 * wave(X, 9, 73)) & spots(X, Y * .4, 5, 9, 74, .35))        # 往下流的锈水印
    c.put(m, TECH, k)
    rv = seamm & (d.astype(int) % 6 == 0); c.put(rv, TECH, 2)
    hub = c.rrect(cx - 9, cy - 8, cx + 9, cy + 8, 3); c.put(hub, TECHD, q(1.4 * relief(hub, 4))); c.put(c.pts([(cx - 5, cy - 4)]), CYD, 0); c.put(c.pts([(cx + 4, cy + 4)]), WARMD, 0)
    c.cast(hub, 2, 3, 1., on=m)
    cable(c, (cx + 6, cy + 8), (cx + 3, cy + 58), 0, DARK2, 0)
    # 正字：7×7 一个，最后一个只写了三笔
    ZHENG = ['#######', '...#...', '...#...', '...####', '.#.#...', '.#.#...', '#######']
    PART = ['#######', '...#...', '...#...', '...####', '...#...', '...#...', '.......']
    rows = ((cy - 44, cx - 30, 7), (cy - 33, cx - 44, 4), (cy - 33, cx + 16, 4), (cy - 22, cx - 52, 4), (cy - 22, cx + 16, 5), (cy + 14, cx - 50, 4), (cy + 14, cx + 16, 5), (cy + 25, cx - 44, 10), (cy + 36, cx - 30, 4))
    r = np.random.default_rng(77); pts = []
    for ri, (y, xs, n) in enumerate(rows):
        for i in range(n):
            g = PART if ri == len(rows) - 1 and i == n - 1 else ZHENG
            jy = int(r.integers(-1, 2))
            for j, row in enumerate(g):
                for i2, ch in enumerate(row):
                    if ch == '#' and r.uniform() > .05: pts.append((xs + i * 9 + i2, y + j + jy))
    pm = c.pts(pts) & m & ~hub & (d < R - 3)
    c.put(pm, WHITE, np.where(c.lev < -1, -3., -1.)[pm] if False else -1.)
    c.add(pm & (c.XX > cx + 10) & (c.YY > cy), -1.)
    # 写字的人的吊板：从碟子上沿垂下两根绳，一块板，一桶白漆，刷子搁在桶上。人不在
    sx = cx - 4 + 4 * 9 - 30 + 6
    for x in (sx - 8, sx + 12): c.put(c.rect(x, cy - R + 6, x, cy + 49), ROPE, -1 - (x % 2))
    c.put(c.rect(sx - 11, cy + 49, sx + 15, cy + 50), WOOD, np.where(Y == cy + 49, 2., -1.))
    c.put(c.rect(sx + 4, cy + 43, sx + 10, cy + 48), IRON, np.where(X == sx + 4, 1., 0.)); c.put(c.rect(sx + 4, cy + 42, sx + 10, cy + 42), WHITE, 0)
    c.put(c.line([(sx + 2, cy + 40), (sx + 9, cy + 42)], 1), WOODD, 0); c.put(c.pts([(sx + 1, cy + 40), (sx + 1, cy + 39)]), WHITE, 0)
    c.put(c.rect(sx + 5, cy + 45, sx + 5, cy + 47), WHITE, 0)
    return m


def right_stage(c):
    X, Y = c.XX, c.YY
    mast(c, 556, 110, 81, bone=(34, 34)); mast(c, 730, 62, 82, w=11, bone=(50, 20), worn=((130, 160),)); mast(c, 930, 84, 83, bone=(38, 32))
    dm = dish(c)
    cable(c, (GX, 30), (556, 108), 30, flags=4, seed=5); cable(c, (556, 108), (730, 60), 6, flags=0); cable(c, (730, 60), (826, 40), 4); cable(c, (886, 96), (930, 82), 6, flags=1, seed=6)
    shelf_board(c, 540, MW + 4, DECK, 42)
    for x in (556, 730, 826, 930):
        for sd in (-1, 1): c.put(c.line([(x + sd * 5, DECK + 26), (x + sd * 22, DECK + 8)], 2), WOODD, -1 if sd > 0 else 0)
    wp = hut(c)
    # 电缆盘（能躲）：侧面是两片木轮夹着一卷黑缆
    cx, cy = 758, DECK - 15
    w = c.ell(cx - 14, cy - 14, cx + 14, cy + 14); c.put(w, WOOD, q(1.4 * relief(w, 5)) - 1. * ((np.hypot(X - cx, Y - cy).astype(int) % 5) == 0))
    w2 = c.ell(cx - 9, cy - 9, cx + 9, cy + 9); c.put(w2, DARK2, q(.8 * relief(w2, 4)) - 1. * ((np.hypot(X - cx, Y - cy).astype(int) % 2) == 0))
    w3 = c.ell(cx - 3, cy - 3, cx + 3, cy + 3); c.put(w3, WOODD, 0); c.put(c.pts([(cx, cy)]), IRON, 0)
    cable(c, (cx + 8, cy + 6), (806, DECK - 1), 5, DARK2, 0); cable(c, (806, DECK - 1), (822, DECK - 2), 1, DARK2, 0)
    # 工具箱（能躲）、一把扳手
    tb = c.rect(782, DECK - 12, 804, DECK - 1); c.put(tb, RED, np.where(Y == DECK - 12, 1., np.where(X > 789, -2., 0.)) - 1. * (Y == DECK - 8))
    c.put(c.rect(790, DECK - 15, 796, DECK - 13) & ~c.rect(791, DECK - 14, 795, DECK - 13), IRON, 0); c.put(c.rect(792, DECK - 8, 794, DECK - 6), YELD, 0)
    # 最右边：往炮口广场下去的梯子口（房间表：脚下，通炮口沿）
    c.put(c.rect(888, DECK - 16, 889, DECK - 1) | c.rect(902, DECK - 16, 903, DECK - 1), YELD, 0)
    c.put(c.rect(888, DECK - 16, 903, DECK - 15), YELD, 1)
    for y in range(DECK + 9, H, 6): c.put(c.rect(889, y, 902, y), WOODD, 0)
    c.put(c.rect(888, DECK + 8, 888, H) | c.rect(903, DECK + 8, 903, H), WOOD, -1)
    return wp


def build_main():
    c = Lay(MW, H)
    left_stage(c)
    fluff = guard_mast(c)
    bridge(c)
    wp = right_stage(c)
    return c, fluff, wp


def people(base, fluff, wp):
    """占位人物单独一层：保安盖在桅杆上；小个子只露在窗里；叹的气飘出窗外。"""
    im = Image.new('RGBA', (MW, H))
    g = guard.build().rgba()
    im.alpha_composite(g, (GX - guard.PX + 1, int(deck_y(GX - 24)) - guard.FLOOR - 1))
    fur = oklch(.66, .03, 262)
    for i, (x, y) in enumerate(fluff):                                        # 掉的毛，一小团一小团往右飘
        for dx, dy in ((0, 0), (1, 0), (0, 1)) if i % 2 else ((0, 0), (1, 0), (1, 1), (2, 0)): im.putpixel((x + dx, y + dy), (*fur, 255))
    line, can, lab, rim = oklch(.86, .02, 90), oklch(.62, .03, 220), oklch(.60, .105, 28), oklch(.78, .02, 220)
    for y in range(DECK - 78, DECK - 57): im.putpixel((366, y), (*line, 255))
    for y in range(DECK - 57, DECK - 51):
        for x in range(364, 370): im.putpixel((x, y), (*(rim if y == DECK - 57 or x == 364 else lab if y in (DECK - 55, DECK - 54) else can), 255))
    boy = Image.open(HERE / '_占位_职员.png').convert('RGBA')
    wx, wy = wp
    b = boy.crop((0, 0, boy.width, 30)); win = Image.new('RGBA', (26, 26)); win.alpha_composite(b, (0, 3))
    a = np.array(win); a[..., :3] = (a[..., :3] * .82 + np.array(oklch(.50, .05, 250)) * .18).round().astype(np.uint8); win = Image.fromarray(a)
    im.alpha_composite(win, (wx - 18, wy))
    d = ImageDraw.Draw(im)
    for (x, y, r, L) in ((686, 147, 2, .95), (693, 131, 3, .92), (702, 111, 4, .885), (708, 88, 5, .85)):      # 叹的气：一口一小团，越飘越大越淡
        col = (*oklch(L, .03, 40), 255); sh = (*oklch(L - .10, .05, 330), 255)
        for (dx, dy, rr) in ((0, 0, r), (r, -1, r - 1), (-r, 1, r - 1), (r * 2 - 1, 1, max(1, r - 2))):
            d.ellipse((x + dx - rr, y + dy - rr * .8 + 1, x + dx + rr, y + dy + rr * .8 + 1), fill=sh)
        for (dx, dy, rr) in ((0, 0, r), (r, -1, r - 1), (-r, 1, r - 1), (r * 2 - 1, 1, max(1, r - 2))):
            d.ellipse((x + dx - rr, y + dy - rr * .8, x + dx + rr, y + dy + rr * .8), fill=col)
    return im


LAYERS = [('sky', 0.), ('far', .12), ('mid', .6), ('main', 1.), ('people', 1.)]


def compose(L, cam, w=480):
    out = Image.new('RGBA', (w, H))
    for name, f in LAYERS:
        im = L[name]; off = int(round(cam * f)) % im.width if name != 'sky' else 0
        t = Image.new('RGBA', (w, H)); x = -off
        while x < w: t.paste(im, (x, 0)); x += im.width
        out = Image.alpha_composite(out, t)
    return out


if __name__ == '__main__':
    (OUT / '_preview').mkdir(parents=True, exist_ok=True)
    c, fluff, wp = build_main()
    L = dict(sky=build_sky(), far=build_far(), mid=build_mid(), main=c.render(fog=(DUSK, .10)))
    L = {k: Image.fromarray(v) for k, v in L.items()}
    L['people'] = people(L['main'], fluff, wp)
    for k, im in L.items(): im.save(OUT / (f'{k}.png' if k != 'people' else '占位人物.png'))
    strip = compose(L, 0, MW); P = OUT / '_preview'
    strip.save(P / '两屏全图.png'); strip.resize((MW * 3, H * 3), Image.NEAREST).save(P / '两屏全图_3倍.png')
    for name, x in (('镜头_保安', 190), ('镜头_小屋和碟子', 480)):
        strip.crop((x, 0, x + 480, H)).resize((1440, 810), Image.NEAREST).save(P / f'{name}_3倍.png')
    for i, x in enumerate(range(0, MW, 240)): strip.crop((x, 0, x + 240, H)).resize((960, 1080), Image.NEAREST).save(f'/tmp/tx_z{i}.png')
