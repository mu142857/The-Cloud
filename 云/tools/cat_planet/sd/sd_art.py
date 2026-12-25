"""猫娘宝宝星球 · 10 号「猫砂荒地」（代号 sd）主梗概念图（2026-12-25，Claude 云端会话，没接进游戏）。

怎么跑：python3 tools/cat_planet/sd/sd_art.py   → art/cat_planet/sd/_preview/*.png
依赖 numpy、PIL、scipy，牌子上的字用文泉驿点阵正黑 12 格。kit.py 是窝街那份
（tools/cat_planet/street/kit.py，PR 16）原样抄过来的，等那边合并了就该改成引用它。

这张是把整间（10×5 屏）压进 720×270 的一张气氛图，不是最后的布局：口子的真位置看 docs/猫娘星球/房间表.md。
方向（Lyu 12-25）：不要人挖掘，不要梗；一片沙漠一样的荒芜，一种荒谬的美。
所以画面里没有人，也没有挖宝的坑和牌子：发白的猫砂沙丘、风从丘脊上吹起来的砂、
一把半埋的两层楼高的猫砂铲、一座只露出眼睛以上的风化石头猫头像、一截露出砂面还冒暖气的旧排气管、
一个砂打着旋往下漏的流砂眼。远处是炮口和很大的月亮。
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
STONE = Mat(.66, .022, 78, cool=(.045, 295)); FUR = Mat(.70, .046, 68); FURD = Mat(.58, .050, 52); SKIN = Mat(.77, .050, 52); HAIR = Mat(.40, .040, 300)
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
    YY, XX = np.mgrid[0:H, 0:W]
    # 很大的月亮，淡得快融进天里
    mx, my, mr = 566, 78, 46
    disc = (XX - mx) ** 2 + (YY - my) ** 2 <= mr * mr
    a[disc] = (a[disc] * .52 + np.array((252, 244, 228)) * .48).astype(np.uint8)
    dark = disc & ((XX - mx - 15) ** 2 + (YY - my + 10) ** 2 > (mr + 6) ** 2)
    a[dark] = (a[dark] * .93).astype(np.uint8)
    for cx_, cy_, r_ in ((548, 66, 7), (582, 92, 10), (560, 100, 4), (590, 60, 5)):
        cr = disc & ((XX - cx_) ** 2 + (YY - cy_) ** 2 <= r_ * r_); a[cr] = (a[cr] * .955).astype(np.uint8)
    # 几条长云
    for cy, x0, x1, col, s in ((58, 180, 430, (240, 226, 208), 1), (104, 470, 720, (246, 222, 200), 2), (40, 560, 700, (226, 222, 210), 3), (112, 180, 330, (250, 224, 198), 4)):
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
    return c.render(fog=(FOG, .58))


# ---------------------------------------------------------------- 中：大沙丘
DUNES = ((226, 30, 230, 60), (392, 22, 170, 52), (640, 46, 230, 84))       # 丘脊 x、高、迎风面宽、背风面宽


def dune_profile(X, base, dunes):
    best = np.broadcast_to(np.asarray(base, float), X.shape).copy(); own = np.full(X.shape, -1)
    for i, (cx, h, lw, rw) in enumerate(dunes):
        t = np.where(X < cx, (cx - X) / lw, (X - cx) / rw)
        y = base - h * .5 * (1 + np.cos(np.pi * np.clip(t, 0, 1)))
        y = np.where(X < cx, base - h * (1 - np.clip(t, 0, 1) ** 1.6), y)       # 迎风面是一道长长的缓弧
        m = y < best; best = np.where(m, y, best); own = np.where(m, i, own)
    return best, own


def mid():
    c = Lay(W, H); X, Y = c.XX, c.YY
    base = 190 + 2 * wave(X, 120, 11)
    gy, own = dune_profile(X, base, DUNES)
    m = Y >= gy
    k = np.full((H, W), 1.)
    for i, (cx, h, lw, rw) in enumerate(DUNES):
        cy = 190 - h
        snake = cx + 9 * np.sin((Y - cy) / 13.) + (Y - cy) * .35               # 明暗交界从丘脊蛇一样拐下来
        foot = cx + rw * .78 + 26 * np.sin(np.clip((Y - cy) / (h + 30.), 0, 1) * np.pi) + 3 * wave(Y, 11, 30 + i)   # 背风面的脚：一道往外鼓的弧
        shade = (X > snake) & (X < foot) & (Y < 190 + 30)
        k = np.where(shade & (X >= foot - 9 - 4 * wave(Y, 17, 40 + i)), -1., np.where(shade, -2., k))            # 影子边上淡一档
        k = np.where((own == i) & (np.abs(X - snake) < 1.2) & (X <= snake), 2., k)   # 脊上一道亮边
    d = Y - gy
    k = k - 1. * ((d + 3 * wave(X, 70, 12)).astype(int) % 9 == 6) * (k > 0) * (d < 30)   # 迎风面上的砂纹
    k = k - (d > 34)
    c.put(m, SAND, q(k))
    r = np.random.default_rng(15)
    for cx, h, lw, rw in DUNES:                                               # 风从脊上吹起来的砂
        cy = 190 - h
        pts = [(cx + t * (30 + h) + r.normal(0, 1), cy - 1 + t * t * 9 + r.normal(0, 1.2 + 2 * t)) for t in r.uniform(0, 1, 70 + 2 * h)]
        c.put(c.pts(pts) & ~m, WHITE, 1)
    return c.render(fog=(FOG, .26)), gy


# ---------------------------------------------------------------- 主层
def profile(X):
    gy = G + 4 * wave(X, 170, 21) + 1.2 * wave(X, 41, 22)
    gy = gy - 9 * .5 * (1 + np.cos(np.pi * np.clip(np.abs(X - 124) / 130., 0, 1)))       # 铲子脚下积起来的砂
    for px, pw, pd in ((630, 70, 7),):                                                   # 流砂眼：一个很浅的碟子
        t = np.clip((pw - np.abs(X - px)) / 16., 0, 1); t = t * t * (3 - 2 * t)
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


def scoop():
    """两层楼高的猫砂铲，歪着半埋在砂里。不转图：每个像素先换算到铲子自己的坐标 (U, V)，
    U 往右、V 往下，V=0 是入土的地方，形状全按 (U, V) 写，所以歪着也是一格一格干净的。"""
    c = Lay(W, H); X, Y = c.XX, c.YY
    th = math.radians(15); cs, sn = math.cos(th), math.sin(th); px, py = 116, 230
    U = (X - px) * cs + (Y - py) * sn; V = -(X - px) * sn + (Y - py) * cs
    sm = lambda t: (lambda z: z * z * (3 - 2 * z))(np.clip(t, 0, 1))
    # ---- 把手：一根圆柱，往上收口张开成铲兜的脖子
    hw = 8 + 24 * sm((-76 - V) / 22.)
    handle = (np.abs(U) < hw) & (V <= 6) & (V > -100)
    cyl = U / hw
    c.put(handle, YEL, np.select([cyl < -.6, cyl < .1, cyl < .55], [1., 0., -1.], -2.) - 1. * spots(U + 300, V + 300, 7, 16, 44, .62))
    grip = handle & (V > -70) & (V < -10)
    c.add(grip & (np.mod(V - 3.2 * (1 - cyl ** 2), 7) < 1.), -1.)                           # 握纹：顺着圆柱往下弯的弧
    c.add(grip & (np.mod(V - 3.2 * (1 - cyl ** 2) - 1, 7) < 1.) & (cyl < .2), 1.)
    ring = handle & (V > -79) & (V < -74); c.add(ring, -1.); c.add(handle & (V > -81) & (V <= -79), 1.)   # 收口的一道箍
    for sg in (-1, 0, 1):                                                                    # 脖子上三道加强筋，扇着张开
        ru = sg * (hw - 5) * sm((-80 - V) / 16.)
        rib = handle & (V < -81) & (np.abs(U - ru) < 1.3)
        c.add(rib, 1.); c.add(handle & (V < -81) & (U - ru >= 1.3) & (U - ru < 2.8), -1.)
    # ---- 铲兜
    t = np.clip((V + 198) / 100., 0, 1)
    w = 60 - 27 * sm((t - .42) / .58) ** 1.3
    tray = (np.abs(U) < w) & (V > -198) & (V <= -98)
    inner = (np.abs(U) < w - 5) & (V > -194) & (V < -104)
    wear = -1. * spots(U + 300, V + 300, 15, 11, 32, .60)
    krim = np.where(V < -194, 2., np.where(V >= -104, -1., np.where(U < 0, 1., -1.)))
    c.put(tray, YEL, krim + wear)
    c.put(inner, YELD, -1. + wear)
    c.add(inner & ((U < -(w - 5) + 4) | (V < -189)), -1.)                                   # 左沿、上沿压在兜底上的影子
    c.add(inner & (U > w - 9), 1.5)                                                         # 右边内壁朝光，看得出兜有多深
    c.add(inner & (V > -109), 1.)                                                           # 底沿内壁

    def slotf(U, V):
        m = np.zeros(U.shape, bool)
        for uc in range(-42, 43, 14):
            for v0, v1 in ((-183, -152), (-141, -115)):
                m |= ((np.abs(U - uc) < 3.3) & (V > v0) & (V < v1)) | ((U - uc) ** 2 + (V - v0) ** 2 < 11) | ((U - uc) ** 2 + (V - v1) ** 2 < 11)
        m |= (U > 16) & (U < 26) & (V > -184) & (V < -168 + 3 * np.abs(np.mod(U, 4) - 2))    # 断了一根栅条：断口是锯齿的
        return m & (np.abs(U) < w - 10)
    slots = slotf(U, V)
    c.add(slotf(U - 2, V) & ~slots & inner, 1.5)                                            # 槽口的厚度：右壁、下壁朝光
    c.add(slotf(U, V - 2) & ~slots & inner, 1.)
    c.add(slotf(U + 2, V) & ~slots & inner, -1.)
    # 锈：顺着边、接缝长，再顺着往下流
    seam = (np.abs(np.abs(U) - (w - 5)) < 2.2) | (np.abs(V + 104) < 2.5) | (np.abs(V + 194) < 1.5)
    rust = tray & seam & spots(U + 300, V + 300, 9, 13, 35, .30)
    col = np.floor(U / 2.)
    drip = (cellrand(col + 200, 3, 36) < .30) & (np.abs(np.mod(U, 14) - 7) > 3.5)
    rust |= inner & drip & (V > -150) & (V < -150 + 3 + 12 * cellrand(col + 200, 5, 37)) & (V < -144 + 0 * U)   # 上排槽底下淌的
    rust |= inner & drip & (V > -113) & (V < -113 + 2 + 7 * cellrand(col + 200, 6, 38))
    rust |= handle & (V > -74) & (V < -74 + 4 + 14 * cellrand(col + 200, 7, 39)) & (cellrand(col + 200, 8, 40) < .35)   # 箍底下淌的
    c.put(rust & ~slots, RUST, np.where(cellrand(X, Y, 41) < .3, -1., 0.))
    c.clear(slots)
    # ---- 兜底积的砂：铲子歪了，砂面还是平的，往低的那边堆
    ys = 122 - 7 * np.exp(-((X - 148) / 30.) ** 2) + .7 * wave(X, 9, 46)
    sd = (np.abs(U) < w - 4.5) & (V < -103) & (V > -160) & (Y > ys)
    dep = Y - ys
    ks = np.select([dep < 1.2, dep < 5, dep < 11], [2., 1., 0.], -1.) - 1. * ((X > 151 + .9 * dep + 2 * wave(Y, 5, 48)) & (dep > 1.2)) + 1. * (cellrand(X, Y, 49) < .04) * (dep > 2)
    c.put(sd, SAND, ks)
    c.add(sd & slots & (dep > 2), -1.)                                                      # 砂从槽里往后陷下去的印子
    c.add(sd & (U > w - 9), -1.)
    # 从槽缝里漏下去的几缕砂
    r = np.random.default_rng(37)
    for uc, dens in ((-14, .42), (16, .58)):
        wx = int(round(px + uc * cs + 100 * sn)); wy = int(round(py + uc * sn - 96 * cs))
        pts = [(wx + (1 if r.uniform() < .12 else 0), y) for y in range(wy, 214) if r.uniform() < dens * (1 - (y - wy) / 120.)]
        c.put(c.pts(pts) & (c.mid < 0), WHITE, 1)
    return c.render()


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


def shovel(c, x, y0, y1, lean=0, blade_up=False):
    """一把看得出是铲子的铲子：D 形把手、细杆、带肩的尖头铲面。(x,y0) 是把手顶，y1 是铲尖；lean 是铲尖比把手偏多少格。"""
    X, Y = c.XX, c.YY
    bl = 13
    fx = lambda y: x + lean * (y - y0) / max(1, (y1 - y0))
    sh = c.line([(fx(y0 + 5), y0 + 5), (fx(y1 - bl), y1 - bl)], 2); c.put(sh, WOOD, 0); c.add(sh & ~np.roll(sh, 1, 1), 1.)
    hx = int(round(fx(y0)))
    grip = c.rect(hx - 3, y0, hx + 4, y0 + 5) & ~c.rect(hx - 1, y0 + 2, hx + 2, y0 + 3); c.put(grip, WOODD, 0); c.add(c.rect(hx - 3, y0, hx + 4, y0), 1.)
    bx = fx(y1 - bl)
    blade = c.poly([(bx - 5, y1 - bl), (bx + 6, y1 - bl), (bx + 6, y1 - 5), (fx(y1) + 1, y1), (fx(y1), y1), (bx - 5, y1 - 5)])
    c.put(blade, TECH, np.where(X < bx - 1, 1., np.where(X > bx + 3, -1., 0.)))
    c.put(c.rect(int(bx) - 5, y1 - bl, int(bx) + 6, y1 - bl), TECHD, -1)                # 踩脚的肩
    c.put(c.rect(int(bx), y1 - bl + 2, int(bx) + 1, y1 - 6), TECHD, 0)                  # 中间的筋
    return blade | sh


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
    k = q(.4 - .9 * np.clip(ndi.gaussian_filter1d(slope, 4, axis=1), -.9, .9) + .4 * bnoise(X, Y, 60, 6, 81)) + 1. * (d < 1) - 1. * (d > 16) - 1. * (d > 34)
    k = k - 1. * spots(X, Y, 22, 3, 82, .66) + 1. * (cellrand(X, Y, 83) < .012)
    c.put(m, SAND, k)
    c.put(m & (cellrand(X // 2, Y // 2, 84) < .004) & (d > 3), CLUMP, 0)                  # 结块
    c.add(m & ((d + 3 * wave(X, 46, 85)).astype(int) % 9 == 5) & (d > 3) & (d < 15) & (wave(X, 31, 86) > -.2), -1.)   # 砂纹
    # 脚印：从车那边一路过来，到大坑边上就没了
    for x in range(250, 640, 9):
        y = int(gy[0, x]) + 2 + (x // 9) % 2
        if slope[0, x] ** 2 < .2: c.add(c.rect(x, y, x + 2, y), -2.)
    c.gy = gy
    return m


def long_shadow(c, m, gm, dx=3.2, n=1.5, ymin=0):
    """傍晚的长影子：把 m 贴着地往右拖出去。"""
    ys, xs = np.nonzero(m & (c.YY > ymin))
    sh = np.zeros_like(m)
    for y, x in zip(ys, xs):
        g = c.gy[0, x]; hgt = g - y
        if hgt <= 0: continue
        xx = int(x + hgt * dx); yy = int(g + 3 + hgt * .10)
        if 0 <= xx < W and 0 <= yy < H: sh[yy, xx] = True
    sh = ndi.binary_closing(sh, iterations=2) & gm & ~m
    c.add(sh, -n); return sh


def build():
    out = sky()
    fa = far(); a = fa[..., 3] > 0; out[a] = fa[a][:, :3]
    out[14:16, 452:454] = (255, 248, 226); out[17:30:2, 451] = (236, 232, 214)        # 刚发射的一个亮点
    md, midgy = mid(); a = md[..., 3] > 0; out[a] = md[a][:, :3]

    sc = scoop(); sca = sc[..., 3] > 0; out[sca] = sc[sca][:, :3]

    c = Lay(W, H); X, Y = c.XX, c.YY
    gy = profile(X)
    gm = Y >= gy; d = Y - gy; c.gy = gy
    k = q(.6 + .22 * bnoise(X, Y, 120, 9, 81)) + 1. * (d < 1) - 1. * (d > 20) - 1. * (d > 38)
    c.put(gm, SAND, k)
    rip = ((d * 1.0 + 5 * wave(X, 60, 85) + 2 * wave(X, 17, 86)).astype(int) % 7 == 3) & (d > 2) & (d < 30)
    c.add(gm & rip & (wave(X + Y * 3, 90, 87) > -.35), -1.)                             # 风吹出来的砂纹，断断续续
    c.put(gm & (cellrand(X // 2, Y // 2, 84) < .003) & (d > 4), CLUMP, 0)
    gi = lambda x: int(gy[0, x])
    # 把手入土的地方堆起来的一圈砂
    hb = 7 * .5 * (1 + np.cos(np.pi * np.clip(np.abs(X - 121) / 24., 0, 1)))
    heap = (Y >= gy - hb) & ~gm & (hb > .4)
    c.put(heap, SAND, np.where(Y - (gy - hb) < 1.2, 2., np.where(X > 124, 0., 1.)))
    # 流砂眼：砂打着旋慢慢往下漏
    ex, ey = 630, gi(630) + 17
    rr = np.hypot((X - ex) / 3.4, (Y - ey)); th = np.arctan2((Y - ey) * 3.4, X - ex)
    eye = gm & (rr < 17) & (d > 1)
    c.add(eye & (((rr * 1.0 + th * 1.9).astype(int)) % 4 == 0), -1.)
    c.add(eye & (rr < 9), -1.); c.add(eye & (rr < 4.5), -1.5); c.add(eye & (rr < 2), -1.5)
    c.add(gm & (rr >= 17) & (rr < 18.2) & (Y < ey), 1.)
    # 半埋的风化石像：一颗巨大的石头猫头，只露出眼睛以上。和猫砂铲一样大，棱角都被风磨圆了
    bx, by, S = 452, gi(452) + 4, 1.6
    P = lambda pts: [(bx + x * S, by + y * S) for x, y in pts]
    earL = c.blob(P([(-48, -28), (-46, -52), (-41, -70), (-36, -68), (-24, -54), (-12, -46)]), 10)
    earR = c.blob(P([(12, -46), (24, -56), (31, -63), (37, -58), (43, -57), (47, -44), (48, -28)]), 10)      # 右耳断了一截，断口也磨圆了
    head = c.poly(spline(P([(-54, 12), (-55, -16), (-47, -38), (-27, -51), (0, -55), (27, -51), (47, -38), (55, -16), (54, 12)]), False, 12))
    full = head | earL | earR
    st = full & ~gm
    rl = relief(full, 30, 2.4)
    side = np.clip((X - bx) / (55. * S), -1, 1)
    kk = q(3.6 * rl + .9 - 1.3 * side - .8 * np.clip((Y - by + 30 * S) / (40. * S), 0, 1))
    kk = kk - 1. * spots(X, Y, 28, 16, 51, .60)                                                   # 大块的旧水渍
    lay_ = ((Y + 3 * wave(X, 50, 52)).astype(int) % 13 == 0) & (wave(X + Y * 2, 60, 59) > .05)
    kk = kk - 1. * lay_                                                                         # 风顺着吹出来的几道横槽，断断续续
    c.put(st, STONE, kk)
    und = st & (Y > by - 7 + 2 * wave(X, 23, 60)) & (Y > gy - 9)                                 # 贴着砂面被掏进去的一圈
    c.add(st & (Y > gy - 8 + 2 * wave(X, 23, 60)), -1.5)
    for sx in (-1, 1):
        inn = shrink(earL if sx < 0 else earR, 6) & ~grow(head, 3) & st                          # 耳朵里的凹
        c.add(inn, -2.); c.add(inn & ~np.roll(inn, 1, 0) & ~np.roll(inn, 1, 1), -1.)
        if inn.any(): c.put(inn & (Y > np.nonzero(inn)[0].max() - 4 + wave(X, 4, 57)), SAND, 0)   # 耳朵里积的砂
        ex = bx + sx * 25 * S                                                                   # 闭着的眼：一道往下弯的浅槽，磨得只剩一半深
        eye_ = c.curve([(ex - 17, by - 22 * S), (ex - 8, by - 16 * S), (ex + 8, by - 16 * S), (ex + 17, by - 22 * S)], 3) & st
        c.add(eye_, -2.); c.add(shrink(eye_, 1), -1.); c.add(np.roll(eye_, 3, 0) & st & ~eye_, 1.)
        brow = c.curve([(ex - 20, by - 31 * S), (ex, by - 36 * S), (ex + 20, by - 30 * S)], 2) & st; c.add(brow, 1.); c.add(np.roll(brow, 2, 0) & st & ~brow, -1.)
    for dx, l in ((-9, 13), (0, 18), (9, 13)):                                                  # 额头三道纹，快磨平了
        c.add(c.rect(bx + dx, by - 52 * S, bx + dx + 1, by - 52 * S + l) & st, -1.)
    nose = c.blob(P([(-7, -9), (7, -9), (2, -1), (-2, -1)]), 8) & st; c.add(nose, -1.); c.add(edge(nose, 0, -1), 1.)
    crack = c.line(P([(31, -60), (27, -46), (31, -37), (26, -28), (29, -20), (24, -10), (27, 2)]), 1) & st; c.add(crack, -3.)   # 一道从断耳裂下来的缝
    c.add(np.roll(crack, -1, 1) & st & ~crack, 1.)
    c.add(c.line(P([(26, -28), (18, -25), (15, -19)]), 1) & st, -2.)
    chip = c.blob(P([(-55, -15), (-47, -21), (-43, -10), (-53, -2)]), 8) & st; c.add(chip, -2.); c.add(edge(chip, 1, 1), 1.)     # 左脸崩掉的一块
    cap = st & (Y < by - 51 * S + 4 * np.abs(X - bx) / 30.) & (np.abs(X - bx) < 34); c.put(cap, SAND, 1)                        # 头顶上落的砂
    tt = np.clip((X - (bx - 185)) / 125., 0, 1); tt = tt * tt * (3 - 2 * tt)                                              # 迎风那边堆上来的砂：从地面缓缓隆起来，靠到石像上
    t2 = np.clip((bx - 34 - X) / 58., 0, 1); t2 = t2 * t2 * (3 - 2 * t2)                                                 # 到石像脸前面又缓缓落回地面
    drift = (Y >= gy + 1 - 46 * tt * t2 + 1.5 * wave(X, 13, 53) * tt * t2) & (tt * t2 > .02) & ~gm
    c.put(drift, SAND, q(.6 + .3 * bnoise(X, Y, 40, 5, 58)) + 1. * (drift & ~np.roll(drift, 1, 0)))
    # 一截露出砂面的旧排气管：管口有暖光
    px = 300; py = gi(px)
    pipe_ = c.poly([(px - 8, py + 4), (px - 3, py - 17), (px + 13, py - 14), (px + 9, py + 4)]) & ~gm
    c.put(pipe_, TECH, np.where(X < px, 1., np.where(X > px + 6, -1., 0.)) - 1. * spots(X, Y, 4, 5, 54, .6))
    mouth = c.ell(px - 4, py - 20, px + 14, py - 12); c.put(mouth, TECHD, -1); c.put(c.ell(px - 1, py - 19, px + 11, py - 14), WARMD, 0); c.put(c.ell(px + 2, py - 18, px + 8, py - 15), WARM, 0)
    c.glow(px + 5, py - 17, (16, 9), WARMRGB, (.10, .18))
    c.put(c.pts([(px + 7, py - 25), (px + 8, py - 26), (px + 10, py - 31), (px + 11, py - 32), (px + 9, py - 38), (px + 13, py - 43)]), WHITE, 0)
    obj = (c.mid >= 0) & ~gm
    long_shadow(c, obj, gm)
    # 铲子的长影子
    sm = np.zeros((H, W), bool); sm[:] = sca
    long_shadow(c, sm, gm, dx=1.5, n=1.5)
    # 贴着地跑的砂
    r = np.random.default_rng(9)
    for x0 in (40, 230, 420, 600):
        pts = [(x0 + t * 90 + r.normal(0, 1), gi(min(W - 1, int(x0 + t * 90))) - 2 - 5 * math.sin(t * 3.1) + r.normal(0, 1.2)) for t in r.uniform(0, 1, 50)]
        c.put(c.pts(pts) & (c.mid < 0), WHITE, 1)
    main = c.render()
    a = main[..., 3] > 0; out[a] = main[a][:, :3]

    f = Lay(W, H)                                                                      # 前景：压暗的砂脊
    dune = f.YY > 263 + 4 * wave(f.XX, 110, 99); f.put(dune, DARK, 1)
    fr = f.render(); a = fr[..., 3] > 0; out[a] = fr[a][:, :3]
    return np.dstack([out, np.full((H, W), 255, np.uint8)])


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    a = build()
    save(a, OUT / '猫砂荒地_荒漠.png'); save(a, OUT / '猫砂荒地_荒漠_3倍.png', 3)
    for name, (x0, x1) in (('镜头_半埋的猫砂铲', (0, 360)), ('镜头_石像和流砂眼', (360, 720))):
        save(np.ascontiguousarray(a[:, x0:x1]), OUT / f'{name}_4倍.png', 4)
    print('ok', a.shape)
