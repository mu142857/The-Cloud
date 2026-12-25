"""猫娘宝宝星球 · 8 号晒台（代号 st）概念图（2026-12-25，Claude 云端会话，没接进游戏）。

怎么跑：python3 tools/cat_planet/st/st_art.py   → art/cat_planet/st/_preview/

主梗：窝顶和窝顶之间没有桥，是躺着晒太阳的大个子把它们接上的。肚皮是软的、会弹，后背是平路，
没人躺的空当就过不去。这张图是 12×4 屏的房间里截的两屏（960×270），不是按口子位置摆的，只为了定画面。

画风照窝街（tools/cat_planet/street/）：同一个画图库、同一套材质、同一片天和远景；人物都是占位。
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'street'))
from kit import *
import street_art as S
from street_art import (CREAM, CREAMD, YEL, YELD, YELF, PINK, PINKD, ROPE, WOOD, WOODD, CARD, CARDD, TAPE, DARK, IRON, TECH, TECHD,
                        CY, CYD, WARM, WHITE, RED, BLUE, LILAC, INK, GREEN, CYRGB, q, cloth, seam, patch, fringe, sisal, shelf_board, scribble, cylk)
import sleepers as SL

OUT = HERE.parents[2] / 'art' / 'cat_planet' / 'st' / '_preview'
W, H, T = 960, 270, 196                                   # T：窝顶那条线
MAT_H = 4
BONE = Mat(.66, .030, 70)


# ---------------------------------------------------------------- 窝顶
def cap_roof(c, x0, x1, mat, seed, ears=True, stripe=None):
    """一只窝的顶：中间一段是平的，两肩塌下去。垫子布，一瓣一瓣缝起来的。"""
    X, Y = c.XX, c.YY
    P = [(x0 - 14, H + 30), (x0 - 6, T + 44), (x0 + 6, T + 14), (x0 + 24, T + 2), (x0 + 50, T), ((x0 + x1) / 2, T - 1),
         (x1 - 50, T), (x1 - 24, T + 2), (x1 - 6, T + 15), (x1 + 5, T + 46), (x1 + 12, H + 30)]
    body = c.poly(spline(P, False, 14))
    if ears:
        for bx, tip, bent in ((x0 + 26, (x0 + 17, T - 25), False), (x1 - 27, (x1 - 15, T - 22), seed % 2 == 0)):
            cut = 8 if bent else 0
            ear = c.poly(spline([(bx - 13, T + 8), (bx - 10, T - 8), (tip[0] - 3, tip[1] + cut + 3), (tip[0], tip[1] + cut), (tip[0] + 3, tip[1] + cut + 3), (bx + 10, T - 7), (bx + 13, T + 8)], False, 8))
            c.put(ear, mat, q(1.8 * relief(ear, 5) + .6) - 1. * spots(X, Y, 7, 6, seed + 30, .5))
            inner = shrink(ear, 3) & (Y < T - 3)
            c.put(inner, PINK, q(1.4 * relief(inner, 3) - .6)); c.add(edge(inner, -1, -1), -1.)
            if bent:
                fold = c.poly([(tip[0] - 4, tip[1] + cut + 2), (tip[0] + 4, tip[1] + cut + 2), (tip[0] + 8, tip[1] + cut + 11), (tip[0] + 2, tip[1] + cut + 7)])
                c.put(fold, YELD, q(1.6 * relief(fold, 3) - 1)); c.cast(fold, 1, 2, 1.5, on=ear)
    cx = (x0 + x1) / 2
    lines = np.zeros_like(body); mer = []
    for t in (-.66, -.24, .2, .62):
        pts = spline([(cx + t * (x1 - x0) * .52, T - 1), (cx + t * (x1 - x0) * .66, T + 22), (cx + t * (x1 - x0) * .78, H + 4)], False, 12)
        mer.append(pts); lines |= c.line(pts, 1)
    lab, n = ndi.label(body & ~lines); r = np.zeros(body.shape)
    for i in range(1, n + 1): r += relief(lab == i, 8)
    k = q(1.7 * r + 2.0 * relief(body, 34, 3.) + .4)
    k = k + 1. * (spots(X, Y, 23, 9, seed + 1, .25) & (Y < T + 16))                 # 顶上晒褪了色
    k = k - 1. * spots(X, Y, 13, 15, seed + 2, .58) + 1. * (cellrand(X, Y, seed + 3) < .016)
    k = k - 1. * ((wave(X, 2.3, seed + 4) > .8) & (Y > T + 20 + 14 * wave(X, 6, seed + 5)) & (Y < T + 52 + 14 * wave(X, 4, seed + 6)))
    c.put(body, mat, k)
    if stripe is not None:
        c.put(body & (((X * .9 + Y * .35).astype(int) % 7) == 0) & ~lines, stripe, k)
    for i, pts in enumerate(mer): seam(c, pts, on=body, dk=-2., phase=i)
    c.add(body & (Y <= T + 1) & (np.roll(body, 1, 0) == False), 1.)                 # 顶沿朝天的一线
    return body


def box_roof(c, x0, x1, seed):
    """纸箱屋的顶：四片盖子合着，胶带封口，边上的瓦楞露着。"""
    X, Y = c.XX, c.YY
    m = c.rect(x0, T, x1, H)
    pan = np.floor((X - x0) / 61.)
    k = q((cellrand(pan, 3, seed) - .5) * 1.4) - 1. * (X > x1 - 4) + 1. * (X < x0 + 2)
    k = k - 1. * spots(X, Y, 17, 9, seed + 1, .55) - 1. * ((Y > T + 44 + 6 * wave(X, 9, seed + 2)))
    c.put(m, CARD, k)
    lid = c.rect(x0 - 3, T, x1 + 3, T + 5)                                           # 盖子的厚边
    c.put(lid, CARD, np.where(Y == T, 2., np.where(Y >= T + 4, -1., 1.)) - 1. * spots(X, Y, 9, 2, seed + 3, .6))
    c.put(lid & (Y >= T + 2) & (Y <= T + 3) & (X.astype(int) % 2 == 0), CARDD, -1)   # 瓦楞
    c.cast(lid, 0, 3, 2., on=m & ~lid)
    for x in (x0 + 78, x0 + 163):                                                    # 盖子的缝，贴着胶带
        tp = c.rect(x - 4, T, x + 4, T + 30 + (x % 7)); c.put(tp & (m | lid), TAPE, np.where(X < x - 2, 1., 0.) - 1. * spots(X, Y, 4, 6, seed + 4, .5))
        c.add(c.rect(x, T + 6, x, H) & m & ~tp, -2.)
    for y in (T + 24, T + 52):                                                       # 横的折痕
        c.add(m & (Y == y + q(wave(X, 30, seed + 5))) & ~lid, -1.); c.add(m & (Y == y + 1 + q(wave(X, 30, seed + 5))) & ~lid, 1.)
    # 箱子上印的：一条鱼，「此面朝上」的两个箭头，一行小字
    fx, fy = x0 + 28, T + 34
    fish = c.ell(fx, fy, fx + 22, fy + 10) | c.poly([(fx + 20, fy + 5), (fx + 29, fy), (fx + 29, fy + 10)])
    c.put(fish & m & ~shrink(fish, 1), CARDD, -2); c.put(c.pts([(fx + 5, fy + 4)]), CARDD, -2)
    for ax in (x1 - 52, x1 - 38):
        c.put(c.rect(ax, T + 34, ax + 2, T + 50) | c.poly([(ax - 4, T + 35), (ax + 1, T + 28), (ax + 6, T + 35)]), CARDD, -2)
    scribble(c, x0 + 100, T + 40, 44, 3, CARDD, seed + 6, k=-2., gap=3, on=m)
    return m | lid


def mat_slab(c, x0, x1, mat, stripe, seed, y=T):
    """晒太阳的垫子：薄薄一条，条纹布，两头翘一点。"""
    X, Y = c.XX, c.YY
    m = c.rrect(x0, y - MAT_H, x1, y - 1, 1)
    k = np.where(Y == y - MAT_H, 2., np.where(Y == y - 1, -1., 0.)) - 1. * spots(X, Y, 8, 2, seed, .5)
    c.put(m, mat, k); c.put(m & ((X.astype(int) + seed) % 6 < 2) & (Y > y - MAT_H), stripe, k)
    fringe(c, x0, x0 + 1, y - 1, mat, seed, 2, -1); c.cast(m, 1, 1, 1.)
    return m


# ---------------------------------------------------------------- 晒垫子的棚
def mat_shed(c, x0=6):
    X, Y = c.XX, c.YY
    for x in (x0, x0 + 62):                                                          # 两根杆子
        c.put(c.rect(x, T - 58, x + 2, T - 1), WOOD, np.where(X == x, 1., np.where(X == x + 2, -2., 0.)) - 1. * spots(X, Y, 2, 9, 3, .5))
    aw = c.poly(spline([(x0 - 6, T - 60), (x0 + 16, T - 55), (x0 + 34, T - 53), (x0 + 52, T - 55), (x0 + 72, T - 61)], False, 10).tolist() + [(x0 + 72, T - 56), (x0 + 34, T - 47), (x0 - 6, T - 55)])
    c.put(aw, PINK, q(.9 * bnoise(X, Y, 9, 4, 5)) + 1. * (np.roll(aw, 1, 0) == False)); c.put(aw & ((X.astype(int)) % 8 < 3), CREAM, q(.9 * bnoise(X, Y, 9, 4, 5)))
    c.add(aw & (np.roll(aw, -1, 0) == False), -2.); fringe(c, x0 - 4, x0 + 70, T - 50, PINK, 6, 3, -1)
    c.cast(aw, 2, 6, 1.)
    # 卷起来的垫子，侧着码了三卷：看得见一圈圈的布边
    for i, (cx, cy, mt, st) in enumerate(((x0 + 16, T - 9, YELF, RED), (x0 + 35, T - 9, CREAM, BLUE), (x0 + 26, T - 25, CREAMD, GREEN))):
        m = c.ell(cx - 9, cy - 9, cx + 9, cy + 8)
        d = np.hypot(X - cx, Y - cy); ang = np.arctan2(Y - cy, X - cx)
        k = q(1.6 * relief(m, 5)) - 1. * (((d - ang * .5).astype(int) % 3) == 0)
        c.put(m, mt, k); c.put(m & (((d - ang * .5).astype(int) % 6) == 1), st, k - 1)
        c.put(c.rect(cx - 1, cy - 9, cx, cy + 8) & m, ROPE, -2)                       # 捆的绳
        c.cast(m, 2, 2, 1.5)
    # 挂在杆上的日头牌：三个钉，木夹子夹在中间那个上——现在是中午
    b = c.rect(x0 + 44, T - 44, x0 + 60, T - 35); c.put(b, CREAM, np.where(Y == T - 44, 1., 0.) - 1. * (X > x0 + 58))
    c.put(c.pts([(x0 + 47, T - 39), (x0 + 52, T - 41), (x0 + 57, T - 39)]), YELD, -1)
    c.put(c.rect(x0 + 52, T - 43, x0 + 52, T - 38), RED, 0); c.put(c.rect(x0 + 52, T - 47, x0 + 52, T - 45), IRON, 0)
    c.cast(b, 1, 2, 1.)


# ---------------------------------------------------------------- 鱼骨天线和底下的小阁楼
def antenna_attic(c, x0=586):
    X, Y = c.XX, c.YY
    y0 = T - 50
    # 阁楼：一只侧放的电缆木箱，正面敞着，斜顶是一块旧抓板
    wall = c.rect(x0, y0, x0 + 58, T - 1)
    c.put(wall, WOOD, q(.8 * bnoise(X, Y, 3, 11, 41)) - 1. * (X.astype(int) % 10 == 0) + 1. * (Y == y0))
    inside = c.rect(x0 + 5, y0 + 6, x0 + 52, T - 1)
    c.put(inside, DARK, q(.9 * bnoise(X, Y, 12, 8, 42)))
    c.cast(~inside & grow(inside, 3), 3, 4, 2., on=inside)
    roof = c.poly([(x0 - 6, y0 + 1), (x0 + 26, y0 - 13), (x0 + 64, y0 + 1), (x0 + 64, y0 + 4), (x0 - 6, y0 + 4)])
    c.put(roof, ROPE, q(1. - (Y - y0 + 13) / 6.) - 1. * ((Y + X * .5).astype(int) % 3 == 0)); c.cast(roof, 1, 3, 2., on=wall)
    # 床：一卷电线。线一圈圈盘着，中间塞个枕头，搭一条毯子
    cx, cy = x0 + 30, T - 9
    coil = (c.ell(cx - 20, cy - 8, cx + 20, cy + 8)) & inside
    d = np.hypot((X - cx) / 20., (Y - cy) / 8.)
    c.put(coil, TECHD, q(1 + 1.4 * relief(coil, 4)) - 2. * ((d * 9).astype(int) % 2 == 0))
    hole = c.ell(cx - 9, cy - 5, cx + 9, cy + 1) & inside; c.put(hole, DARK, -1)
    pil = c.ell(cx - 15, cy - 13, cx - 3, cy - 5) & inside; c.put(pil, CREAM, q(-2 + 1.5 * relief(pil, 3)))
    bl = c.poly([(cx + 2, cy - 9), (cx + 19, cy - 6), (cx + 21, cy + 4), (cx + 4, cy)]) & inside
    c.put(bl, BLUE, q(-2 + .8 * bnoise(X, Y, 4, 5, 43)) - 1. * ((X.astype(int) + Y.astype(int)) % 4 == 0))
    c.put(c.line(spline([(cx + 18, cy + 4), (cx + 26, cy + 7), (cx + 34, T - 2), (cx + 44, T - 3)], False, 8), 1), IRON, -1)      # 线头拖出门外
    c.put(c.pts([(cx + 45, T - 3), (cx + 46, T - 3)]), CY, 0)
    # 屋里墙上：一盏小灯，一张贴着的图
    c.put(c.rect(x0 + 44, y0 + 12, x0 + 48, y0 + 18), CREAMD, -3); c.put(c.pts([(x0 + 45, y0 + 14), (x0 + 46, y0 + 16)]), RED, -2)
    lamp = c.rect(x0 + 12, y0 + 9, x0 + 14, y0 + 11); c.put(lamp, WARM, 0); c.put(c.rect(x0 + 13, y0 + 6, x0 + 13, y0 + 8), IRON, -1)
    c.glow(x0 + 13, y0 + 10, (18, 11, 6), S.WARMRGB, (.10, .14, .20), clip=inside)
    # 门口的小梯凳和工具箱
    tb = c.rect(x0 + 62, T - 9, x0 + 76, T - 1); c.put(tb, RED, np.where(Y == T - 9, 1., np.where(X > x0 + 73, -2., -1.)))
    c.put(c.rect(x0 + 66, T - 12, x0 + 72, T - 11) | c.pts([(x0 + 66, T - 10), (x0 + 72, T - 10)]), IRON, 0); c.put(c.pts([(x0 + 69, T - 5)]), WARM, 0)
    # 桅杆：从屋脊穿出去，三根拉线
    mx = x0 + 26
    mast = c.rect(mx - 1, 26, mx + 1, y0 - 12); c.put(mast, IRON, np.where(X == mx - 1, 2., np.where(X == mx + 1, -2., 0.)))
    for y in (60, 96, 128): c.put(c.rect(mx - 2, y, mx + 2, y + 1), TECH, np.where(Y == y, 1., -1.))
    for (xa, ya) in ((x0 - 60, T - 1), (x0 + 96, T - 1)):
        c.put(c.line([(mx, 62), (xa, ya)], 1) & (c.mid < 0), IRON, 1)
    # 鱼骨：一整条鱼的骨架横在杆顶，头朝右。鱼眼是指示灯
    sy = 30
    c.put(c.rect(mx - 34, sy, mx + 22, sy + 1), BONE, np.where(Y == sy, 0., -2.))
    for i, x in enumerate(range(mx - 27, mx + 20, 6)):
        ln = 5 + int(8 * math.sin((i + 1) / 9. * math.pi))
        c.put(c.line([(x, sy), (x - 3, sy - ln)], 1) | c.line([(x, sy + 1), (x - 3, sy + 1 + ln)], 1), BONE, -1)
        c.put(c.pts([(x - 3, sy - ln), (x - 3, sy + 1 + ln)]), BONE, 0)
    head = c.poly([(mx + 22, sy - 7), (mx + 38, sy), (mx + 38, sy + 1), (mx + 22, sy + 8)]); c.put(head, BONE, np.where(Y <= sy, 0., -2.))
    c.put(c.rect(mx + 26, sy - 2, mx + 28, sy), DARK, 0); c.put(c.pts([(mx + 27, sy - 1)]), CY, 0)
    c.put(c.line([(mx + 30, sy + 4), (mx + 36, sy + 2)], 1), IRON, 0)                  # 嘴
    tailf = c.poly([(mx - 34, sy), (mx - 45, sy - 9), (mx - 42, sy), (mx - 45, sy + 10), (mx - 34, sy + 1)]); c.put(tailf, BONE, np.where(Y <= sy, 0., -2.))
    c.glow(mx + 27, sy - 1, (9, 5), CYRGB, (.10, .18))
    # 鱼骨上晾着的一只袜子和一个项圈（上来睡觉先摘了）
    sk = c.rect(mx - 16, sy + 12, mx - 13, sy + 20) | c.rect(mx - 13, sy + 18, mx - 10, sy + 20); c.put(sk, RED, np.where(X < mx - 14, 0., -1.)); c.put(sk & (Y.astype(int) % 3 == 0), CREAM, 0)
    return mast


def collar_peg(c, x, y):
    """摘下来挂着的项圈：一个环，灯还亮着。"""
    ring = c.ell(x - 4, y, x + 4, y + 9) & ~c.ell(x - 2, y + 2, x + 2, y + 7)
    c.put(ring, IRON, np.where(c.XX < x, 2., 0.)); c.put(c.rect(x, y + 8, x + 1, y + 9), CY, 0)
    c.glow(x, y + 9, (6, 3), CYRGB, (.10, .18))


def lunch(c, x, y):
    """饭盒和保温壶。"""
    X, Y = c.XX, c.YY
    b = c.rrect(x, y - 6, x + 12, y - 1, 1); c.put(b, TECH, np.where(Y == y - 6, 2., np.where(Y >= y - 2, -1., 0.)) - 1. * (X > x + 10))
    c.put(c.rect(x, y - 4, x + 12, y - 4), TECHD, -1); c.put(c.rect(x + 5, y - 5, x + 7, y - 4), IRON, 1)
    c.put(c.line([(x + 2, y - 8), (x + 11, y - 7)], 1), WOOD, 1)                       # 筷子
    t = c.rect(x + 15, y - 11, x + 18, y - 1); c.put(t, RED, np.where(X == x + 15, 1., np.where(X == x + 18, -2., 0.)))
    c.put(c.rect(x + 15, y - 13, x + 18, y - 12), CREAM, np.where(X < x + 17, 1., -1.))


def boots(c, x, y):
    """脱下来的一双大靴子，一只倒了。"""
    X, Y = c.XX, c.YY
    b1 = c.rect(x, y - 14, x + 7, y - 1) | c.rrect(x, y - 6, x + 13, y - 1, 2)
    c.put(b1, WOODD, np.where(X < x + 2, 1., np.where(Y >= y - 2, -2., 0.)) - 1. * spots(X, Y, 3, 4, 71, .5)); c.put(c.rect(x, y - 14, x + 7, y - 13), CREAMD, 0)
    c.put(c.rect(x, y - 1, x + 13, y - 1), DARK, 0)
    b2 = c.rrect(x + 17, y - 8, x + 31, y - 1, 2) | c.rect(x + 27, y - 7, x + 33, y - 1)
    c.put(b2, WOODD, np.where(Y == y - 8, 1., np.where(Y >= y - 2, -2., 0.))); c.put(c.rect(x + 32, y - 7, x + 33, y - 1), DARK, 0)
    c.cast(b1 | b2, 2, 1, 1.)


def lamp_tip(c, x):
    """窝街那盏逗猫棒路灯的梢：从底下伸上来，在窝顶的空当里弯过去。羽毛球吊得太高，够不着（堵着 2）。"""
    X, Y = c.XX, c.YY
    Pm = spline([(x - 6, H + 4), (x - 5, T + 30), (x - 1, T - 8), (x + 10, T - 30), (x + 26, T - 34), (x + 36, T - 24)], False, 16)
    for i in range(len(Pm) - 1):
        w = 2 if i < len(Pm) * .6 else 1
        seg = c.line([Pm[i], Pm[i + 1]], w); c.put(seg, IRON, np.where(X <= Pm[i][0], 1., -1.) if w > 1 else 0.)
    for i in (20, 44): c.put(c.rect(Pm[i][0] - 2, Pm[i][1] - 1, Pm[i][0] + 2, Pm[i][1]), TECH, 1)
    cl = c.rect(Pm[60][0] - 2, Pm[60][1] - 2, Pm[60][0] + 3, Pm[60][1] + 1); c.put(cl, YELD, np.where(Y < Pm[60][1], 1., -1.)); c.put(c.pts([(Pm[60][0], Pm[60][1] - 1)]), IRON, -1)   # 卡子
    tx, ty = Pm[-1]; lx, ly = int(tx), int(ty) + 12
    c.put(c.line([(tx, ty), (lx, ly - 8)], 1), ROPE, -2)
    for i, (dx, dy, m_) in enumerate(((-12, -15, CREAM), (1, -20, PINK), (12, -13, TECH.new(L=.68)))):
        nn = math.hypot(dx, dy); ux, uy = dx / nn, dy / nn
        a_ = (X - lx) * ux + (Y - (ly - 6)) * uy; b_ = -(X - lx) * uy + (Y - (ly - 6)) * ux; t = a_ / nn
        hw = 3.6 * np.abs(np.sin(np.clip(t * 1.08, 0, 1) * np.pi)) ** .6 + .3
        f = (t > .08) & (t < 1) & (np.abs(b_) < hw) & ~((np.abs(t - .55 - .1 * i) < .04) & (b_ > 1))
        c.put(f, m_, np.where(b_ < 0, 1., -1.) - 1. * (((a_ * 1.2 + np.abs(b_)).astype(int) % 4) == 0) + 1. * (t > .8))
        c.put(c.line([(lx, ly - 6), (lx + dx * .95, ly - 6 + dy * .95)], 1), WHITE, 0)
    cap = c.poly([(lx - 5, ly - 4), (lx - 2, ly - 8), (lx + 2, ly - 8), (lx + 5, ly - 4)]); c.put(cap, IRON, np.where(X < lx, 1., -1.))
    c.put(c.rect(lx - 7, ly - 4, lx + 7, ly - 3), TECH, np.where(Y == ly - 4, 2., 0.))
    gl = c.rrect(lx - 6, ly - 2, lx + 6, ly + 10, 2); c.put(gl, WARM, 0); c.put(gl & ((X == lx - 6) | (X == lx + 6) | (Y == ly + 10) | (X == lx - 2) | (X == lx + 2)), S.WARMD, 0)
    c.put(c.rect(lx - 7, ly + 11, lx + 7, ly + 12), IRON, np.where(Y == ly + 11, 1., -1.))


# ---------------------------------------------------------------- 整张
SLEEPERS = [                                                   # (头顶的 x, 躺的那条线, 怎么画)
    (97, T - MAT_H, lambda: SL.back('橘', arm='hang', hat=True, knee=True, seed=1)),
    (286, T - MAT_H, lambda: SL.front('灰蓝', seed=2, arm='chin')),
    (764, T - MAT_H, lambda: SL.back('奶咖', (.60, .10, 22), 'tshirt', arm='belly', hat=False, knee=False, seed=4,
                                    tail_pts=[SL.P(104, 4), SL.P(108, -10), SL.P(105, -24), SL.P(110, -34), SL.P(115, -37)])),
]


def build_main():
    c = Lay(W, H); X, Y = c.XX, c.YY
    roofs = cap_roof(c, -24, 137, YEL, 11, ears=False)
    roofs |= cap_roof(c, 205, 398, CREAM, 12, stripe=LILAC)
    lamp_tip(c, 700)
    roofs |= box_roof(c, 448, 688, 13)
    roofs |= cap_roof(c, 748, 852, YEL, 14, ears=False)
    # 爬架公寓伸过来的绒布台和麻绳柱子
    post = sisal(c, 934, 951, -4, H, 15, worn=((T - 70, T - 30),))
    roofs |= shelf_board(c, 900, 964, T, 16, mat=PINK, th=7) | post
    patch(c, 62, T + 12, 12, 9, CREAMD, 17, on=roofs, tilt=1); patch(c, 792, T + 20, 10, 8, PINK, 18, on=roofs, tilt=-1)
    # 垫子：只铺在窝顶上，空当上头没有——那一段只有人
    mat_slab(c, 86, 134, YELF, RED, 1); mat_slab(c, 208, 252, CREAM, BLUE, 2); mat_slab(c, 270, 394, CREAMD, GREEN, 3)
    mat_slab(c, 450, 470, CREAMD, GREEN, 3); mat_slab(c, 752, 850, YELF, BLUE, 4); mat_slab(c, 902, 932, CREAM, RED, 5)
    mat_shed(c); antenna_attic(c)
    boots(c, 478, T); lunch(c, 520, T); collar_peg(c, 566, T - 30); c.put(c.rect(566, T - 34, 566, T - 1), WOOD, 0)
    c.put(c.rect(563, T - 34, 569, T - 33), WOOD, 1)
    # 窝顶上的小东西：一只翻着的搪瓷杯，几团掉的毛
    for (x, y, m_) in ((228, T - MAT_H - 1, YEL), (664, T - 1, CREAM), (842, T - MAT_H - 1, CREAMD)):
        t = c.ell(x - 3, y - 3, x + 3, y + 1); c.put(t, m_, q(1.5 * relief(t, 2)))
    return c, roofs


def sun(sky):
    """正午的太阳：硬边的一个盘，外面两圈。"""
    a = sky[..., :3].astype(float); YY, XX = np.mgrid[0:H, 0:W]
    d = np.hypot(XX - 196, YY - 34)
    for r, t in ((34, .10), (22, .16), (11, 1.)):
        m = d <= r; a[m] = a[m] * (1 - t) + np.array(oklch(.955, .05, 95), float) * t
    sky[..., :3] = a.round().astype(np.uint8); return sky


def paste(dst, src, x, y):
    t = Image.new('RGBA', dst.size); t.paste(src, (x, y)); return Image.alpha_composite(dst, t)


def build():
    sky = np.tile(S.build_sky(), (1, 2, 1)); out = Image.fromarray(sun(sky))
    for im, dy in ((S.build_ridge(), 34), (S.build_far(), 26), (S.build_midfar(), 44)):
        out = paste(out, Image.fromarray(im), 0, dy)
    c, roofs = build_main()
    figs = []
    for (hx, base, fn) in SLEEPERS:
        im = fn().rgba(); x, y = hx - SL.OX, base - SL.BASE
        a = np.zeros((H, W), bool); arr = np.array(im)[..., 3] > 0
        ys, xs = np.nonzero(arr); ok = (ys + y < H) & (xs + x < W) & (xs + x >= 0); a[ys[ok] + y, xs[ok] + x] = True
        c.cast(a, 3, 4, 2., on=roofs); c.cast(a, 1, 1, 1., on=roofs)          # 人压在窝顶上的影子
        figs.append((im, x, y))
    hero = Image.open(HERE / '_占位_主角.png').crop((0, 7, 40, 61)); boy = Image.open(HERE / '_占位_保养工.png').crop((0, 8, 34, 62))
    # 主角站在肚皮顶上：肚皮被踩出一个坑的影子
    out = Image.alpha_composite(out, Image.fromarray(c.render()))
    for im, x, y in figs: out = paste(out, im, x, y)
    hx, hy = 97 + 74 - 20, T - MAT_H - 60 - 54 + 3
    px = out.load()
    for i, (dx, n) in enumerate(((9, 3), (14, 5), (20, 4), (26, 5), (31, 3))):       # 大衣底下露出来的几条触手尖，踩在肚皮上
        for j in range(n):
            px[hx + dx + (j // 2) * (-1 if i < 2 else 1), hy + 53 + j] = (*oklch(.50 - .04 * (j % 2), .10, 45), 255)
    out = paste(out, hero, hx, hy); out = paste(out, boy, 548 - 17 + 90, T - 54)
    return out


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    im = build()
    im.save(OUT / '晒台_两屏.png'); im.resize((W * 3, H * 3), Image.NEAREST).save(OUT / '晒台_两屏_3倍.png')
    for i, x in enumerate((0, 240, 480)):
        im.crop((x, 0, x + 480, 270)).resize((1440, 810), Image.NEAREST).save(OUT / f'镜头{i + 1}_3倍.png')
    for i, x in enumerate(range(0, 960, 240)): im.crop((x, 30, x + 240, 270)).resize((960, 960), Image.NEAREST).save(f'/tmp/st/z{i}.png')
