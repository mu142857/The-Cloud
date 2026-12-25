"""猫娘宝宝星球 · 7 号掉毛坡（代号 dm），场景概念图（2026-12-25，Claude 云端会话，没接进游戏）。

怎么跑：python3 tools/cat_planet/dm/dm_art.py   → art/cat_planet/dm/*.png 和 _preview/

画的是坡顶到梳子架这一段（两屏宽）：左边是往猫砂滩去的下坡，中间是拴着的毛球窝，
右边是两层楼高的梳子、往猫薄荷田草垛顶放的绳梯井（总图第二版：晒台删了，风口是坡的尽头，不通别处）、风口的袜子风向袋。
画图库和窝街共用（tools/cat_planet/street/kit.py），颜色和远景也从窝街拿，保证是同一颗星球。

毛的画法（人物线程踩过的坑）：不往面上撒毛纹噪点；只让明暗交界出齿，毛尖只长在外轮廓上。
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'street'))
from kit import *
import street_art as SA
from street_art import (CREAM, CREAMD, YEL, YELD, PINK, PINKD, ROPE, ROPEW, WOOD, WOODD, DARK, DARK2, IRON, TECH, TECHD,
                        CY, CYD, CYX, WARM, WARMD, RED, BLUE, LILAC, INK, GLASS, CYRGB, WARMRGB, HAZE, q, seam, patch, cylk)

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'dm'
W, H = 960, 300

# ---------------------------------------------------------------- 毛的颜色：全镇的人掉的，什么色都有
F_CR = Mat(.83, .030, 84, lo=-5, hi=3)          # 奶白
F_OR = Mat(.70, .072, 62, lo=-5, hi=3)          # 橘
F_GY = Mat(.63, .018, 255, lo=-5, hi=3)         # 灰
F_BR = Mat(.47, .036, 48, lo=-4, hi=3)          # 深褐
F_WH = Mat(.89, .014, 92, lo=-5, hi=2)          # 白
FELT = Mat(.66, .030, 60); FELTD = Mat(.54, .032, 46)
HORN = Mat(.63, .070, 72); HORND = Mat(.52, .066, 60)        # 梳子：旧了的牛角色
SOCK = Mat(.66, .085, 28); SMOKE = Mat(.90, .018, 80, lo=-3, hi=2)
FURS = [F_CR, F_OR, F_GY, F_BR, F_WH]

_gp = spline([(-40, 270), (0, 268), (120, 262), (220, 247), (300, 238), (470, 236), (540, 223), (620, 212), (800, 210), (880, 199), (960, 191), (1000, 188)], False, 40)
GY = np.interp(np.arange(W), _gp[:, 0], _gp[:, 1])


def gy(x):
    return float(GY[int(min(W - 1, max(0, x)))])


def hairy(k, seed, n=3):
    """明暗交界梳成一根根的：每一列往上错开 0 到 n-1 格。"""
    off = (cellrand(np.arange(k.shape[1]), 0, seed) * n).astype(int)
    yy = np.clip(np.arange(k.shape[0])[:, None] + off[None, :], 0, k.shape[0] - 1)
    return np.take_along_axis(k, yy, axis=0)


def locks(c, m, mt, rg, k=2., ymax=None, gap=(2, 6), hmax=5):
    """上沿长出一绺一绺的毛，往左倒；每绺右边压一格暗的。"""
    has = m.any(0); ty = np.argmax(m, 0); x = int(np.argmax(has)) + 1; x1 = len(has) - int(np.argmax(has[::-1])) - 1
    P, N = [], []
    while x < x1:
        if has[x] and (ymax is None or ty[x] < ymax):
            y = int(ty[x]); h = int(rg.integers(2, hmax + 1))
            P += [(x - (j + 1) // 2, y - 1 - j) for j in range(h)] + [(x + 1, y - 1)] + ([(x - 1, y - 1)] if h > 3 else [])
            N.append((x + 2, y)); N.append((x + 2, y + 1))
        x += int(rg.integers(*gap))
    c.put(c.pts(P) & ~m, mt, k); c.add(c.pts(N) & m, -1.)


def mounds(c, seed, yoff, hr, wr, k0=0., weights=(.50, .14, .12, .06, .18), x_from=-24):
    """一排毛堆：一堆一个颜色，像雪堆那样鼓着，后面的被前面的压住。毛尖只长在上沿。"""
    X, Y = c.XX, c.YY; rg = np.random.default_rng(seed); x = x_from; i = 0
    while x < c.W + 10:
        w = rg.uniform(*wr); h = rg.uniform(*hr); xm = x + w / 2; b = gy(xm) + yoff + (gy(x + w) - gy(x)) * 0
        sl = (gy(x + w) - gy(x)) / 2
        P = [(x, b - sl + 5), (x + w * .13, b - sl * .7 - h * .55), (x + w * rg.uniform(.3, .42), b - h * .97), (x + w * rg.uniform(.55, .68), b - h),
             (x + w * .87, b + sl * .7 - h * .5), (x + w, b + sl + 5)]
        m = c.poly(np.vstack([spline(P, False, 10), [(x + w, c.H), (x, c.H)]]))
        mt = FURS[int(rg.choice(5, p=weights))]
        k = hairy(q(1.7 * relief(m, 9.) + .4 * bnoise(X, Y, 2.3, 2.3, seed + i)), seed + 40 + i) + k0
        c.put(m, mt, k)
        c.cast(m, 2, 2, 1., on=(c.mid >= 0) & (Y < GY[X.astype(int)] + 16))
        locks(c, m, mt, rg, k0 + 2, ymax=b + 3)
        x += w * rg.uniform(.42, .78); i += 1


def furball(c, cx, cy, r, mats, seed, k0=0., strands=True):
    """一只滚出来的毛球：轮廓不圆，几种毛一股一股缠着，毛尖只在外沿。"""
    X, Y = c.XX, c.YY
    dx, dy = X - cx, Y - cy; ang = np.arctan2(dy, dx); rad = np.hypot(dx, dy)
    rr = r + .9 * wave((ang + np.pi) * r, 3.5, seed)
    m = rad <= rr
    rel = relief(m, max(3., r * .75), 1.0 if r > 7 else .7)
    a0 = seed * 1.7
    u = dx * math.cos(a0) + dy * math.sin(a0); v = -dx * math.sin(a0) + dy * math.cos(a0)
    bw = max(2.2, r * .20)
    s = (u + r * .34 * np.sin(v / r * 2.3 + seed) + 3 * r) / bw
    band = np.floor(s)
    cr_ = cellrand(band, 3, seed)
    pk = np.where(cr_ < .58, 0, np.minimum(1 + ((cr_ - .58) / .42 * (len(mats) - 1)).astype(int), len(mats) - 1)) if len(mats) > 1 else np.zeros_like(band, int)
    k = q(1.9 * rel + k0 + .36 * bnoise(X, Y, 2.3, 2.3, seed + 2))
    if strands and r >= 9:
        k = k - 1. * ((s - band < 1. / bw) & (cellrand(band, 5, seed) < .45))
    for i, mt in enumerate(mats):
        c.put(m & (pk == i), mt, k)
    rg = np.random.default_rng(seed)
    for _ in range(int(r * 1.5)):
        a = rg.uniform(-np.pi, np.pi); R = r + 1.4
        x, y = int(round(cx + R * math.cos(a))), int(round(cy + R * math.sin(a)))
        if 0 <= x < c.W and 0 <= y < c.H and not m[y, x]:
            lit = -(math.cos(a) * LX + math.sin(a) * LY)
            c.put(c.pts([(x, y)]), mats[int(rg.integers(0, len(mats)))], k0 + (1 if lit > .2 else -1 if lit > -.5 else -2))
    return m


def fluff(c, x, y, n, mat, seed, k=1.):
    """飘着的一小团毛：几格，往左拖一点。"""
    r = np.random.default_rng(seed); P = [(x, y)]
    for i in range(n - 1):
        P.append((x + int(r.integers(-2, 2)) - i // 2, y + int(r.integers(-1, 2))))
    c.put(c.pts(P), mat, k); c.put(c.pts([P[0]]), mat, k - 1)


def wood_post(c, x0, y0, x1, y1, mat=WOOD):
    m = c.rect(x0, y0, x1, y1)
    c.put(m, mat, np.where(c.XX == x0, 1., np.where(c.XX == x1, -2., 0.)) - 1. * (cellrand(c.XX, np.floor(c.YY / 7), x0) < .18))
    return m


def rope(c, P, mat=ROPE, k=0., w=1):
    pts_ = spline(P, False, 10) if len(P) > 2 else np.array(P, float)
    m = c.line(pts_, w)
    c.put(m, mat, k - 1. * (((c.XX + c.YY).astype(int) % 3) == 0))
    return m


# ---------------------------------------------------------------- 毛球窝
def ball_house(c, cx=384):
    X, Y = c.XX, c.YY
    r = 58; g = gy(cx); cy = g - r + 13
    # 垫木：下坡那边塞了两块楔子，怕它滚
    for (x, w, h) in ((cx - 56, 20, 11), (cx - 70, 14, 7)):
        y = gy(x) + 3
        wd = c.poly([(x, y), (x + w, y), (x + w, y - h)]); c.put(wd, WOOD, np.where(Y - (y - (X - x) * h / w) < 2, 1., -1.))
    m = furball(c, cx, cy, r, [F_CR, F_WH, F_OR, F_WH], 11)
    body = m.copy()
    # 一块补过的毛毡（不是滚出来的，是缝上去的）
    patch(c, cx - 44, cy - 36, 15, 13, F_BR, 31, on=body, tilt=3)
    # 兜着它的绳网：两道箍，四根拉绳拴到木桩上
    net = np.zeros_like(m)
    for P in ([(cx - 55, cy - 20), (cx - 30, cy - 33), (cx + 6, cy - 37), (cx + 36, cy - 31), (cx + 56, cy - 14)],
              [(cx - 22, cy - 55), (cx - 30, cy - 30), (cx - 33, cy), (cx - 30, cy + 30)],
              [(cx + 30, cy - 51), (cx + 41, cy - 25), (cx + 45, cy + 5), (cx + 42, cy + 30)]):
        net |= c.curve(P, 1)
    net &= body
    c.cast(net, 1, 1, 1., on=body)
    c.put(net, ROPE, -1 - 1. * (((X + Y).astype(int) % 3) == 0))
    for (kx, ky) in ((cx - 30, cy - 33), (cx + 38, cy - 30)):                         # 绳结
        c.put(c.rect(kx - 1, ky - 1, kx + 1, ky + 1), ROPE, 1); c.put(c.pts([(kx + 1, ky + 1)]), ROPE, -2)
    stakes = []
    for (ax, ay, sx) in ((cx - 54, cy - 19, cx - 96), (cx + 55, cy - 13, cx + 92), (cx - 30, cy - 33, cx - 118), (cx + 38, cy - 30, cx + 112)):
        sy = gy(sx)
        rope(c, [(ax, ay), (sx, sy - 7)], k=-1)
        st = wood_post(c, sx - 1, sy - 10, sx + 1, sy + 4); stakes.append(st)
        c.put(c.rect(sx - 2, sy - 8, sx + 2, sy - 7), ROPE, 0)
    # 门：给小个子的（约 56 格高的人），门框是一圈旧黄滚边
    dx0, dx1, dtop, dbot = cx - 28, cx + 2, g - 60, g + 4
    door = c.rect(dx0, dtop + 15, dx1, dbot) | c.ell(dx0, dtop, dx1, dtop + 30)
    rim = grow(door, 4) & ~door & body
    rd = dist(grow(door, 4)) * rim
    c.put(rim, YELD, np.select([rd <= 1, rd <= 2], [-1., 0.], 1.) - 1. * (X > cx - 10))
    seam(c, spline([(dx0 - 2, dbot), (dx0 - 2, dtop + 14), (cx - 13, dtop - 2), (dx1 + 2, dtop + 14), (dx1 + 2, dbot)], False, 12), on=rim, dk=-1., lip=0, on_len=1, off_len=2)
    c.cast(rim, 2, 2, 1.5, on=body & ~rim & ~door)
    c.put(door, DARK, q(.8 * bnoise(X, Y, 11, 8, 41)))
    # 屋里：毛毡墙，一层搁板，一盏小灯，一把梳子挂在墙上
    sh = door & c.rect(dx0, dtop + 26, dx1, dtop + 27); c.put(sh, WOODD, np.where(Y == dtop + 26, 0., -2.))
    for (x, w, h, mt) in ((dx0 + 5, 4, 6, RED), (dx0 + 11, 3, 8, CREAMD), (dx0 + 16, 5, 5, BLUE), (dx0 + 23, 3, 7, LILAC)):
        it = door & c.rect(x, dtop + 26 - h, x + w - 1, dtop + 25); c.put(it, mt, np.where(X == x, -2., -3.))
    bed = door & c.ell(dx0 - 6, g - 14, dx1 - 6, g + 10); c.put(bed, PINKD, q(-3 + 1.5 * relief(bed, 5)))
    c.put(door & (Y >= g - 1), DARK2, 0)
    lamp = door & c.ell(cx - 10, dtop + 9, cx - 4, dtop + 15); c.put(lamp, WARM, 0)
    c.put(door & c.rect(cx - 7, dtop + 2, cx - 7, dtop + 8), IRON, -1)
    c.glow(cx - 7, dtop + 12, (22, 14, 7), WARMRGB, (.10, .14, .20), clip=door)
    c.cast(~door & grow(door, 3), 3, 4, 2., on=door)
    # 掀开的门帘：一块擀平的毛毡，卷起来用绳扎在门框上
    roll = c.rrect(dx0 + 2, dtop + 6, dx1 - 2, dtop + 11, 2) & door
    c.put(roll, F_GY, np.where(Y <= dtop + 7, 0., -2.) - 1. * (X.astype(int) % 5 == 0))
    # 门口的踏脚垫：一把旧梳子的断齿拼的
    mat_ = c.rect(dx0 - 4, g + 2, dx1 + 8, g + 3); c.put(mat_, HORND, np.where(X.astype(int) % 4 == 0, -2., 0.))
    # 圆窗（右）：亮着，半截帘子
    wx, wy = cx + 27, cy + 6
    wr = c.ell(wx - 10, wy - 10, wx + 10, wy + 10) & body; wi = c.ell(wx - 7, wy - 7, wx + 7, wy + 7)
    c.put(wr & ~wi, CREAM, np.where(dist(wr) <= 1, -1., 1.) - 1. * (X > wx + 2) - 1. * (Y > wy + 3))
    c.put(wi, DARK, 0); c.put(wi & c.rect(wx - 7, wy - 1, wx + 7, wy + 7), WARMD, 0); c.put(wi & c.rect(wx - 4, wy + 1, wx + 2, wy + 4), WARM, 0)
    c.put(wi & (X == wx), CREAMD, -2); c.put(wi & (Y == wy), CREAMD, -2)
    c.put(wi & (Y < wy - 2 + 1.5 * np.sin(X * 1.4)), PINK, -1 - 1. * (X.astype(int) % 3 == 0))
    c.cast(wr, 2, 2, 1.5, on=body & ~wr)
    c.glow(wx, wy + 2, (15, 9), WARMRGB, (.08, .14), clip=body & ~wi)
    # 烟囱：住在毛球里还烧炉子。一截弯的铁皮管，冒着小烟
    px, py = cx + 20, cy - 54
    pipe = c.rect(px, py - 14, px + 5, py + 4) | c.rect(px, py - 19, px + 12, py - 14)
    c.put(pipe, TECHD, np.where(X == px, 2., np.where(X >= px + 4, -2., 0.)) + 1. * (Y == py - 19) - 1. * ((Y == py - 5) | (Y == py - 13)))
    c.put(c.rect(px + 13, py - 20, px + 14, py - 13), TECHD, -2)
    col = c.rect(px - 2, py + 2, px + 7, py + 5) & ~pipe; c.put(col, WOODD, 0)                # 管根的防火圈
    c.cast(pipe, 2, 3, 1.5, on=body)
    for (sx_, sy_, sr, k_) in ((px + 20, py - 22, 4, 0), (px + 27, py - 28, 5, 1), (px + 37, py - 31, 4, 0), (px + 46, py - 37, 3, -1)):
        sm = c.ell(sx_ - sr, sy_ - sr * .8, sx_ + sr, sy_ + sr * .8); c.put(sm, SMOKE, k_ + q(1.1 * relief(sm, sr * .7)))
    # 鱼骨天线
    ax, ay = cx - 8, cy - 57
    c.put(c.line([(ax, ay + 3), (ax - 2, ay - 20)], 1), IRON, 0)
    for i, w in enumerate((6, 5, 3)):
        yy = ay - 5 - i * 5; xx = ax - 1 - i * .4
        c.put(c.line([(xx - w, yy - 2), (xx, yy), (xx + w, yy - 2)], 1), IRON, 1 if i % 2 else 0)
    c.put(c.pts([(ax - 2, ay - 21)]), CY, 0)
    # 信箱：一只小铁罐钉在木桩上
    bx = cx + 70; by = gy(bx)
    wood_post(c, bx, by - 30, bx + 1, by + 4)
    box = c.rrect(bx - 5, by - 39, bx + 7, by - 30, 2); c.put(box, TECH, np.where(Y == by - 39, 2., np.where(Y >= by - 31, -2., 0.)) - 1. * (X > bx + 4))
    c.put(c.rect(bx - 2, by - 35, bx + 3, by - 35), DARK, 0); c.put(c.rect(bx + 8, by - 41, bx + 8, by - 35), RED, 0); c.put(c.rect(bx + 8, by - 41, bx + 10, by - 40), RED, 0)
    # 门牌：一块小木牌挂在绳网上
    sg = c.rect(cx + 6, cy - 22, cx + 17, cy - 15); c.put(sg, WOOD, np.where(Y == cy - 22, 1., -1.)); c.cast(sg, 1, 2, 1.5, on=body)
    c.put(c.pts([(cx + 8, cy - 19), (cx + 9, cy - 20), (cx + 10, cy - 19), (cx + 12, cy - 19), (cx + 13, cy - 18), (cx + 14, cy - 19), (cx + 15, cy - 20)]), INK, 0)
    c.put(c.pts([(cx + 8, cy - 24), (cx + 8, cy - 23), (cx + 15, cy - 24), (cx + 15, cy - 23)]), ROPE, -1)
    return dict(body=body, cx=cx, cy=cy, r=r)


# ---------------------------------------------------------------- 两层楼高的梳子
def comb(c, x0=604):
    X, Y = c.XX, c.YY; xi = X.astype(int)
    x1 = x0 + 160; cxm = (x0 + x1) / 2
    ty = 58; sy1 = 84
    base = lambda x: gy(x) + 7
    # 后面的两根斜撑
    for (ax, bx_) in ((x0 + 22, x0 - 26), (x1 - 22, x1 + 30)):
        st = c.line([(ax, sy1 - 6), (bx_, gy(bx_) + 4)], 3) ; c.put(st, WOODD, -1 - 1. * ((Y.astype(int) % 9) == 0))
    furball(c, x0 + 123, 172, 15, [F_CR, F_WH], 53, k0=-1.)                 # 一整只毛球卡在齿后面
    # 梳背：上沿是弧的
    arch = ty - 7 * (1 - ((X - cxm) / 80.) ** 2)
    spine = (X >= x0) & (X <= x1) & (Y >= arch) & (Y <= sy1)
    spine &= ~(((X < x0 + 5) | (X > x1 - 5)) & (Y < arch + 5 - np.minimum(X - x0, x1 - X)))      # 两头倒个圆角
    d_ = Y - arch
    grain = q(.9 * bnoise(X, Y * 5, 31, 9, 71)) * (d_ > 3)
    k = np.select([d_ < 1, d_ < 3, Y >= sy1 - 1, Y >= sy1 - 4], [2., 1., -2., -1.], 0.) + grain - 1. * spots(X, Y, 17, 6, 72, .62)
    c.put(spine, HORN, k)
    # 梳背上刻的花：一条鱼和几个爪印，磨得只剩一半
    fx, fy = cxm - 6, ty + 10
    fish = c.blob([(fx - 14, fy), (fx - 4, fy - 5), (fx + 8, fy), (fx - 4, fy + 5)], 8) & ~shrink(c.blob([(fx - 14, fy), (fx - 4, fy - 5), (fx + 8, fy), (fx - 4, fy + 5)], 8), 1)
    fish |= c.line([(fx + 8, fy), (fx + 14, fy - 4)], 1) | c.line([(fx + 8, fy), (fx + 14, fy + 4)], 1) | c.pts([(fx - 9, fy - 1)])
    c.add(fish & spine & (cellrand(X, Y, 73) < .8), -2.)
    for px in (x0 + 26, x0 + 44, x1 - 44, x1 - 27):
        paw = c.pts([(px, fy + 2), (px + 1, fy + 2), (px, fy + 3), (px + 1, fy + 3), (px - 1, fy), (px + 1, fy - 1), (px + 3, fy)])
        c.add(paw & spine, -2.)
    # 一道裂了又箍上的铁箍
    cr = c.line([(x0 + 112, int(ty - 4)), (x0 + 109, ty + 8), (x0 + 113, sy1)], 1) & spine; c.add(cr, -3.)
    for yy in (ty + 4, ty + 17):
        c.put(c.rect(x0 + 106, yy, x0 + 117, yy + 1) & spine, IRON, np.where(Y == yy, 1., -1.))
    # 齿：两头是粗的护齿，中间十二根。一根断了半截，一根只剩根
    tlist = []
    teeth = np.zeros_like(spine); specs = [(x0, 9, None), (x1 - 9, 9, None)]
    for i in range(12):
        specs.append((x0 + 16 + i * 11, 5, 148 if i == 3 else (sy1 + 9 if i == 8 else None)))
    for (tx, tw, cut) in specs:
        yb = base(tx) if cut is None else cut
        t = c.rect(tx, sy1 + 1, tx + tw - 1, yb)
        if cut is not None:                                                   # 断口是斜的、带茬
            t &= Y <= cut - (X - tx) * 1.2 + 2 * ((X.astype(int) % 2) == 0)
        kk = np.where(X == tx, 2., np.where(X == tx + 1, 1., np.where(X == tx + tw - 1, -2., 0.)))
        kk = kk + q(.7 * wave(Y + tx * 7, 23, 74)) - 1. * (cellrand(tx, np.floor(Y / 13), 75) < .2) * (X > tx + 1)
        c.put(t, HORN, kk)
        teeth |= t; tlist.append((t, kk))
    c.cast(spine, 0, 3, 2., on=teeth)                                         # 梳背压在齿根上的影子
    c.add(teeth & (Y > 196 + 5 * wave(X, 5, 76)), -1.)                        # 齿脚发黑：常年插在毛里
    # 缠在齿上的毛绺：一团横着绕过几根齿（隔一根压一根），底下垂着长短不齐的几绺
    rg = np.random.default_rng(60)
    for n_, (wx, wy, ww, wh, mt) in enumerate(((x0 + 14, 132, 40, 13, F_OR), (x0 + 66, 110, 36, 11, F_GY), (x0 + 40, 176, 34, 12, F_WH),
                                               (x0 + 100, 138, 30, 10, F_BR), (x0 + 118, 104, 26, 9, F_CR))):
        P = [(wx, wy), (wx + ww * .2, wy - wh * .5), (wx + ww * .55, wy - wh * .42), (wx + ww * .85, wy - wh * .55), (wx + ww, wy - 1),
             (wx + ww * .8, wy + wh * .5), (wx + ww * .45, wy + wh * .38), (wx + ww * .15, wy + wh * .5)]
        m = c.blob(P, 8)
        hang = np.zeros_like(m)
        for j in range(int(ww / 3.2)):                                      # 垂下来的毛绺：两格宽，越往下越细
            lx = int(wx + 3 + rg.uniform(0, ww - 6)); ln = int(rg.integers(5, 22)); by_ = int(wy + wh * .3)
            hang |= c.rect(lx, by_, lx + 1, by_ + ln * 2 // 3) | c.rect(lx, by_, lx, by_ + ln)
        full = m | hang
        c.cast(full, 1, 2, 1.5, on=teeth)
        k = hairy(q(1.8 * relief(m, 5.)), 300 + n_)
        c.put(hang & ~m, mt, np.where(np.roll(hang, 1, 1) & hang, -1., 0.) - 1. * (Y > wy + wh * .3 + 9))
        c.put(m, mt, k)
        locks(c, m, mt, rg, 1., gap=(2, 5), hmax=3)
        for i_, (t, kk) in enumerate(tlist[2:]):                              # 隔一根齿压回到毛前面
            if (i_ + n_) % 2 == 0:
                z = t & grow(full, 1) & c.rect(wx - 2, wy - wh, wx + ww + 2, wy + wh + 24)
                c.put(z & full, HORN, kk); c.add(z & m & (Y > wy), -1.)
    # 梳背下面拉着一根细绳，挂着一撮一撮系了缎带和名牌的胎毛
    cord = lambda x: sy1 + 9 + 5 * 4 * ((x - x0 - 6) / 148.) * (1 - (x - x0 - 6) / 148.)
    c.put(c.line([(x, cord(x)) for x in range(x0 + 6, x1 - 4, 4)], 1), ROPEW, -1)
    for i, x in enumerate(range(x0 + 20, x1 - 14, 14)):
        if i in (4,): continue
        y = int(cord(x)) + 1; mt = [F_WH, F_OR, F_CR, F_GY, F_CR, F_WH, F_BR, F_OR, F_CR, F_GY][i % 10]; rb = [PINK, BLUE, LILAC, RED][i % 4]
        c.put(c.rect(x, y, x + 1, y), rb, 1); c.put(c.pts([(x - 1, y + 1), (x + 2, y + 1)]), rb, -1)        # 缎带
        c.put(c.rect(x - 1, y + 1 + 1, x + 2, y + 4), mt, 1); c.put(c.pts([(x - 1, y + 5), (x + 1, y + 5), (x + 2, y + 6), (x, y + 6)]), mt, 0)
        c.put(c.rect(x + 2, y + 4, x + 2, y + 4), mt, -1)
        tg = c.rect(x + 4, y + 1, x + 6, y + 5); c.put(tg, CREAM, np.where(Y == y + 1, 2., 1.)); c.put(c.pts([(x + 5, y + 3)]), INK, 0)   # 名牌
    # 给小个子的梯子，靠在右边护齿上
    lx0, lx1 = x1 + 22, x1 - 2; ly0, ly1 = gy(x1 + 22) + 4, sy1 + 2
    for off in (0, 7):
        c.put(c.line([(lx0 + off, ly0), (lx1 + off, ly1)], 2), WOOD, np.where(off, -1., 1.))
    for t in np.linspace(.06, .94, 13):
        x = lx0 + (lx1 - lx0) * t; y = ly0 + (ly1 - ly0) * t
        c.put(c.rect(x + 1, y, x + 7, y), WOOD, 0); c.put(c.rect(x + 1, y + 1, x + 7, y + 1), WOODD, -1)
    # 齿前面三只筐：筛出来的毛按颜色分
    for i, (bx, mt) in enumerate(((x0 + 22, F_CR), (x0 + 50, F_OR), (x0 + 78, F_GY))):
        by = gy(bx) + 5; bw, bh = 23, 15
        bk = c.poly([(bx, by - bh), (bx + bw, by - bh), (bx + bw - 3, by), (bx + 3, by)])
        weave = ((X.astype(int) // 2 + Y.astype(int) // 2) % 2 == 0)
        c.put(bk, ROPE, np.where(X < bx + 5, 1., np.where(X > bx + bw - 6, -2., 0.)) - 1. * weave)
        c.put(c.rect(bx - 1, by - bh - 1, bx + bw + 1, by - bh), ROPE, np.where(Y == by - bh - 1, 2., 0.))
        heap = c.ell(bx + 1, by - bh - 8 - i % 2 * 2, bx + bw - 1, by - bh + 5) & (Y < by - bh - 1)
        c.put(heap, mt, q(1.6 * relief(heap, 5) + .4 * wave(X, 1.9, 80 + i)))
        c.put(c.pts([(bx + 3 + j * 4, by - bh - 9 - i % 2 * 2 + (j % 3)) for j in range(5)]) & ~heap, mt, 2)
    return dict(x0=x0, x1=x1)


# ---------------------------------------------------------------- 其他零件
def rake(c, x, lean=10):
    y = gy(x) + 3
    c.put(c.line([(x, y), (x + lean, y - 62)], 2), WOOD, np.where(c.XX % 2 == 0, 0., -1.))
    hx, hy = x + lean, y - 62
    c.put(c.rect(hx - 11, hy - 2, hx + 12, hy), WOODD, np.where(c.YY == hy - 2, 1., -1.))
    for i in range(-10, 13, 4):
        c.put(c.rect(hx + i, hy - 9, hx + i, hy - 3), IRON, 1 if i < 0 else 0)
    w = furball(c, hx + 3, hy - 7, 5, [F_OR, F_CR], 91, strands=False)


def windsock(c, x):
    """风口的风向袋：一只晾不干的大袜子。"""
    X, Y = c.XX, c.YY
    y = gy(x) + 3
    c.put(c.rect(x, y - 86, x + 1, y), IRON, np.where(X == x, 1., -1.))
    c.put(c.rect(x - 2, y - 88, x + 3, y - 87), IRON, 1)
    P = [(x - 1, y - 84), (x - 14, y - 86), (x - 28, y - 82), (x - 40, y - 80), (x - 46, y - 71), (x - 39, y - 67), (x - 34, y - 73), (x - 24, y - 74), (x - 12, y - 77), (x - 1, y - 76)]
    sk = c.blob(P, 8)
    c.put(sk, SOCK, q(1.5 * relief(sk, 4)) - 1. * ((X.astype(int) // 3) % 3 == 0))
    cuff = sk & (X > x - 8); c.put(cuff, CREAM, q(1.2 * relief(sk, 4))[...] * 1. - 1. * (X.astype(int) % 2 == 0))
    toe = sk & (X < x - 40) | (sk & (Y > y - 71)); c.put(toe, CREAMD, q(1.2 * relief(sk, 4)) - 1)
    hole = c.pts([(x - 22, y - 79), (x - 21, y - 79), (x - 22, y - 78)]); c.put(hole & sk, DARK, 0)


def shaft(c, x0, gmask):
    """往猫薄荷田去的井：毛毡里挖下去，绳梯挂在两根桩上。"""
    X, Y = c.XX, c.YY
    g = int(gy(x0 + 13))
    hole = c.rect(x0, g + 1, x0 + 27, c.H)
    c.put(hole, DARK, q(.7 * bnoise(X, Y, 9, 14, 95)) - 1. * (Y > g + 40))
    c.cast(~hole & gmask, 3, 3, 2., on=hole)
    for x in (x0 - 5, x0 + 29):
        wood_post(c, x, g - 12, x + 2, g + 6)
        c.put(c.rect(x - 1, g - 8, x + 3, g - 7), ROPE, 0)
    rope(c, [(x0 - 4, g - 7), (x0 + 7, g + 2), (x0 + 7, c.H)], ROPEW, -1); rope(c, [(x0 + 30, g - 7), (x0 + 20, g + 2), (x0 + 20, c.H)], ROPEW, -2)
    for y in range(g + 8, c.H, 8):
        c.put(c.rect(x0 + 7, y, x0 + 20, y), WOOD, 0); c.put(c.rect(x0 + 7, y + 1, x0 + 20, y + 1), WOODD, -2)
    for i, (dx, dy) in enumerate(((4, 20), (15, 34), (23, 12), (11, 58), (3, 70), (22, 48))):   # 一直往下飘的毛
        fluff(c, x0 + dx, g + dy, 3, FURS[i % 5], 300 + i, -1)
    lip = c.rect(x0 - 2, g, x0 + 29, g + 2) & ~hole; c.put(lip, WOODD, 0)


FOSSIL = [
    "........................................",
    "...hh.......h.h.h.h.h...................",
    "..hHHh.....hHHHHHHHHHh.hh...............",
    ".hHoHHh.hHHHhHhHhHhHhHHHHh..............",
    "hHHHHHHHHh.h.H.H.H.H.h.hHHh.............",
    ".hHhHHhh...H.H.H.H.H.h..hHHh............",
    "..i.hh.....h.H.H.H.h.hHh..hHh...........",
    "...........hh.h.h.h..H.hH..hHh..........",
    "..........hH.........H..h...hHh.........",
    ".........hH..........hH......hHhh.......",
    "........hHh...........hHh......hhHhh....",
    ".......hh.h............h.h........hhHHhh",
]


def fossil(c, x, y, on):
    """毛毡里压着的一副老鼠骨架（作者 12-25：可以做成老鼠的化石）。一格一格摆的，周围一圈压得更实的毡。"""
    P = {ch: [] for ch in "hHoi"}
    for j, row in enumerate(FOSSIL):
        for i, ch in enumerate(row):
            if ch in P: P[ch].append((x + i, y + j))
    allm = c.pts(sum(P.values(), []))
    slab = grow(allm, 3) & on
    c.add(slab & ~allm, -1.)
    c.put(c.pts(P["h"]) & on, CREAMD, 0); c.put(c.pts(P["H"]) & on, CREAM, 1); c.put(c.pts(P["i"]) & on, CREAM, 2)
    c.put(c.pts(P["o"]) & on, FELTD, -3)
    c.cast(allm, 1, 1, 1., on=slab & ~allm)


# ---------------------------------------------------------------- 各层
def build_main():
    c = Lay(W, H); X, Y = c.XX, c.YY; xi = X.astype(int)
    mounds(c, 210, -3, (9, 18), (50, 120), k0=-1.)
    # ---- 立在地上的东西（脚都埋在前面那层毛里）
    rake(c, 112, 9)
    hs = ball_house(c)
    cb = comb(c)
    windsock(c, 918)
    # 满坡的毛球：坡上大的慢、小的快；有几只正在半空
    balls = [(34, 0, 15, [F_CR, F_OR], 1), (88, 0, 8, [F_GY, F_WH], 2), (146, -7, 5, [F_OR], 3), (170, 0, 21, [F_CR, F_GY, F_WH], 4),
             (268, -3, 9, [F_BR, F_CR], 6), (300, 0, 6, [F_WH], 7), (566, 0, 12, [F_OR, F_CR, F_OR], 8), (806, 0, 10, [F_CR, F_WH], 9), (846, 0, 13, [F_GY, F_CR], 14),
             (868, -9, 7, [F_GY, F_CR], 10), (944, 0, 16, [F_OR, F_BR, F_CR], 12), (474, -2, 5, [F_CR], 13)]
    bmasks = []
    for (x, lift, r, mats, seed) in balls:
        bmasks.append((furball(c, x, gy(x) - r + 3 + lift, r, mats, 100 + seed), x, r, lift))
        if lift:                                                          # 弹起来的，后面甩着几撮
            for j in range(3): fluff(c, x + r + 4 + j * 5, gy(x) - r + lift - j * 2, 3, mats[0], 120 + seed + j, 1)
    # ---- 前面这层毛
    gmask = Y >= GY[xi] + 3
    c.put(gmask, F_CR, -1.)
    mounds(c, 220, 11, (5, 9), (44, 110))
    bed = gmask & (Y >= GY[xi] + 13 + 2.5 * wave(X, 7, 221) + 1.5 * wave(X, 2.4, 222))       # 堆底下连成一片的旧毛
    c.put(bed, F_CR, -1. - 1. * (Y >= GY[xi] + 19 + 2 * wave(X, 9, 223)))
    surf = gmask | ((c.mid >= 0) & (Y > GY[xi] - 6))
    furm = np.isin(c.mid, [m_.id for m_ in FURS]); surf = furm & (Y > GY[xi] - 7) & (Y < GY[xi] + 14)
    for (bm, x, r, lift) in bmasks:
        e = c.ell(x - r * .7, gy(x) - 1 + 0, x + r * 1.5, gy(x) + 5); c.add(e & surf, -1.5 if not lift else -1.)
    e = c.ell(hs['cx'] - 30, gy(hs['cx']) - 2, hs['cx'] + 86, gy(hs['cx']) + 8); c.add(e & surf, -2.)
    e = c.ell(cb['x0'] + 4, gy(cb['x0']) - 1, cb['x1'] + 30, gy(cb['x1']) + 7); c.add(e & surf & ((xi // 3) % 4 != 0), -1.)
    # ---- 毛底下：压实了的旧毛毡，一层一层，夹着丢了的东西
    d = Y - GY[xi]
    fz = gmask & (d > 24 + 2.5 * wave(X, 19, 230))
    lay_ = np.floor((d + 3 * wave(X, 41, 231)) / 8)
    k = q((cellrand(lay_, 2, 232) - .5) * 1.8 - d / 30. + .7 * bnoise(X, Y, 15, 4, 233)) - 1. * spots(X, Y, 7, 3, 234, .66)
    c.put(fz, FELT, k)
    fl = fz & (cellrand(X // 2, Y, 235) < .035)                           # 毡里压着的各色毛
    for i, mt in enumerate(FURS):
        c.put(fl & ((cellrand(X // 2, Y, 236) * 5).astype(int) == i), mt, -2)
    deep = gmask & (d > 58 + 5 * wave(X, 29, 237)); c.put(deep, FELTD, q(.8 * bnoise(X, Y, 17, 5, 238) - (d - 58) / 26.))
    c.add(fz & (d < 26 + 2.5 * wave(X, 19, 230)), -1.)                    # 毛和毡交界的一道暗线
    # （第一版这里埋过项圈、断梳子、玩具老鼠，作者 12-25 说不好玩也不细致，去掉了）
    fossil(c, 688, int(gy(706)) + 40, fz | deep)
    # shaft(c, 838, gmask)   总图 12-25 改了：掉毛坡挪到公园和窝街中间，只有东西两个地面口，绳梯井不要了
    # ---- 风里的毛：从右上的镇子往左下刮
    rg = np.random.default_rng(250)
    for i in range(70):
        x = int(rg.integers(8, W - 6)); t = rg.uniform() ** 1.6
        y = int(gy(x) - 8 - t * (gy(x) - 30))
        if c.mid[y, x] >= 0 or c.mid[min(H - 1, y + 2), x] >= 0: continue
        fluff(c, x, y, int(rg.integers(2, 5)), FURS[int(rg.choice([0, 0, 4, 1, 2, 0, 3]))], 400 + i, 1 if rg.uniform() < .7 else 0)
    return c


M_F1 = Mat(.80, .034, 80, lo=-3, hi=2); M_F2 = Mat(.72, .050, 66, lo=-3, hi=2); M_F3 = Mat(.68, .020, 250, lo=-3, hi=2)


def build_mid():
    """后面一道毛丘：只有三档明暗，丘上停着几只很远的毛球。"""
    c = Lay(W, H); X, Y = c.XX, c.YY; xi = X.astype(int); xs = np.arange(W)
    for n, (off, amp, seed, k0) in enumerate(((52, 15, 301, 0.), (30, 10, 311, -1.))):
        top = np.rint(GY - off - amp * wave(xs, 140, seed) - amp * .45 * wave(xs, 47, seed + 1) - 2 * wave(xs, 13, seed + 2))
        if n == 0:
            for (x, r, mt) in ((60, 9, M_F2), (212, 14, M_F1), (240, 6, M_F3), (520, 10, M_F3), (905, 12, M_F2)):
                m = c.ell(x - r, top[x] - 2 * r + 3, x + r, top[x] + 3); c.put(m, mt, q(1.5 * relief(m, r * .7)))
        T = top[xi]; d = Y - T; m = d >= 0
        g = ndi.gaussian_filter1d(np.gradient(top), 3.)[xi]
        k = np.select([d < 2, d < 9 + 3 * wave(X, 31, seed + 4)], [1., 0.], -1.) + k0
        idx = (wave(X + d, 70, seed + 5) > .25).astype(int) + (wave(X + d, 55, seed + 6) > .55)
        for i, mt in enumerate((M_F1, M_F2, M_F3)): c.put(m & (idx == i), mt, k)
        if n == 1:
            for (x, r, mt) in ((330, 7, M_F1), (700, 11, M_F1), (120, 5, M_F3)):
                mm = c.ell(x - r, top[x] - 2 * r + 3, x + r, top[x] + 3) ; c.put(mm & ~m, mt, q(1.5 * relief(mm, r * .7)) - 1)
    return c.render(fog=(HAZE, .40))


def build_back():
    """天、远山、大炮、镇子的窝顶：都从窝街的图里拿，挪到坡后面。"""
    sky = Image.fromarray(SA.build_sky()); far = Image.fromarray(SA.build_far()); town = Image.fromarray(SA.build_midfar()); ridge = Image.fromarray(SA.build_ridge())
    out = Image.new('RGBA', (W, H), (*oklch(.88, .068, 50), 255))
    for x in (0, 480): out.paste(sky, (x, 0))
    out.alpha_composite(ridge, (0, -6))
    f = np.array(far); f[..., :3] = (f[..., :3] * .6 + np.array(HAZE) * .4).round().astype(np.uint8)
    out.alpha_composite(Image.fromarray(f), (-330, 62))
    t = np.array(town); t[:, :560, 3] = 0                                      # 镇子只在右边（风口那头）
    out.alpha_composite(Image.fromarray(t), (0, -40))
    return out


F_DK = Mat(.34, .040, 318, lo=-3, hi=3, warm=(.05, 60)); F_DK2 = Mat(.29, .042, 300, lo=-3, hi=3)


def build_front():
    c = Lay(W, H); X, Y = c.XX, c.YY
    furball(c, 902, 318, 46, [F_DK, F_DK2, F_DK], 501)
    furball(c, 16, 312, 30, [F_DK, F_DK2], 502)
    xs = np.arange(W)
    top = np.rint(H - 5 - 5 * (wave(xs, 60, 503) + 1) - 2 * wave(xs, 11, 504))
    T = top[X.astype(int)]; m = Y >= T
    c.put(m, F_DK, np.where(Y - T < 2 + wave(X, 2.2, 505), 1., -1.))
    rg = np.random.default_rng(506)
    for x in range(1, W - 1):
        if rg.uniform() < .2: c.put(c.pts([(x, top[x] - 1), (x - 1, top[x] - 2)]), F_DK, 1)
    return c.render()


# ---------------------------------------------------------------- 示意：占位的人，和装成毛球的主角
def hero_ball(c, x):
    """主角装毛球：一团毛，上面扣着他的帽子，缝里一双眼睛，底下漏出一截触手。"""
    X, Y = c.XX, c.YY
    HAT = Mat(.36, .020, 280); BAND = Mat(.36, .075, 18); SKIN = Mat(.50, .095, 48); EYE = Mat(.80, .14, 88, emis=True)
    r = 17; cy = gy(x) - r + 3
    tn = c.curve([(x + 8, cy + r - 3), (x + 20, cy + r - 1), (x + 28, cy + r - 5), (x + 31, cy + r - 10)], 3); c.put(tn, SKIN, np.where(Y < gy(x + 22) - 4, 1., -1.))
    c.put(c.pts([(x + 16, cy + r), (x + 21, cy + r), (x + 26, cy + r - 3)]), CREAM, 1)
    furball(c, x, cy, r, [F_CR, F_WH], 601)
    slit = c.ell(x - 10, cy - 5, x + 8, cy + 1); c.put(slit, SKIN, -3)
    for ex in (x - 6, x + 2):
        c.put(c.rect(ex, cy - 3, ex + 2, cy - 2), EYE, 0); c.put(c.pts([(ex + 1, cy - 2)]), DARK, -2)
    brim = c.ell(x - 15, cy - r - 3, x + 15, cy - r + 4); crown = c.rrect(x - 9, cy - r - 13, x + 9, cy - r + 1, 4)
    c.put(crown, HAT, q(1.4 * relief(crown, 5))); c.put(crown & (Y >= cy - r - 5) & (Y <= cy - r - 2), BAND, np.where(X < x, 0., -1.))
    c.put(brim, HAT, np.where(Y <= cy - r - 1, 1., -1.) - 1. * (X > x + 5)); c.cast(brim, 1, 2, 1.5, on=c.mid >= 0)
    c.put(c.rect(x - 4, cy - r - 13, x + 3, cy - r - 12), HAT, 1)


def people(base):
    out = base.copy()                 # hero_ball（主角装毛球的示意）作者说不好看，12-25 拿掉，函数留着备查
    d = ImageDraw.Draw(out); col = (*oklch(.42, .05, 320), 255)

    def person(x, h, big):
        g = gy(x) + 2; w = h * (.60 if big else .40)
        d.rounded_rectangle((x - w / 2, g - h * .74, x + w / 2, g), w * .3, fill=col); d.ellipse((x - h * .17, g - h * .98, x + h * .17, g - h * .66), fill=col)
        for sx in (-1, 1): d.polygon([(x + sx * h * .16, g - h * .86), (x + sx * h * .14, g - h * 1.07), (x + sx * h * .04, g - h * .94)], fill=col)
    person(556, 112, True); person(452, 56, False); person(812, 56, False)
    return out


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); P = OUT / '_preview'; P.mkdir(exist_ok=True); (P / '.gdignore').touch()
    L = dict(back=build_back(), mid=Image.fromarray(build_mid()), main=Image.fromarray(build_main().render()), front=Image.fromarray(build_front()))
    for k, im in L.items(): im.save(OUT / f'{k}.png')
    full = L['back'].copy()
    for k in ('mid', 'main', 'front'): full.alpha_composite(L[k])
    full.save(P / '掉毛坡.png'); full.resize((W * 3, H * 3), Image.NEAREST).save(P / '掉毛坡_3倍.png')
    nofront = L['back'].copy()
    for k in ('mid', 'main'): nofront.alpha_composite(L[k])
    pp = people(nofront); pp.alpha_composite(L['front'])
    pp.save(P / '掉毛坡_占位人物.png'); pp.resize((W * 3, H * 3), Image.NEAREST).save(P / '掉毛坡_占位人物_3倍.png')
    for i, x in enumerate(range(0, W, 240)):
        pp.crop((x, 0, x + 240, H)).resize((960, H * 4), Image.NEAREST).save(f'/tmp/dm_z{i}.png')
