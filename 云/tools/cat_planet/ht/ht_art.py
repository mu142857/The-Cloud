"""猫娘星球 12 号「合同井」（代号 ht）· 三处镜头的像素场景图（2026-12-25，Claude 云端会话，没接进游戏）。

怎么跑：python3 tools/cat_planet/ht/ht_art.py        → art/cat_planet/ht/*.png 和 _preview/
        python3 tools/cat_planet/ht/ht_art.py top    → 只出一处（top / mid / bottom）

合同井整间是 4 屏宽 × 9 屏高（1920×2430），这里先画三处各一屏（480×270）：
  top     井口：签约厅的地板上一个洞，合同的第一页夹在墙上，剩下的垂下去；签字台的笔拴着链子
  mid     中段：第三百条旁边吊着一只纸箱吊篮，一个小个子住在里面读合同
  bottom  井底：合同的下半截堆成一座纸山，最后一页搭在盖章桌上，签字那一栏是空的

每处两层：back（井壁上的档案箱，往暗处褪）+ main。人物是纯色占位（造型另有线程在定）。
画图库和材质用窝街那一套（tools/cat_planet/street/kit.py、street_art.py），没有改它们。
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'street'))
from kit import *
from street_art import (CREAM, CREAMD, YEL, YELD, YELF, PINK, PINKD, ROPE, ROPEW, WOOD, WOODD, CARD, CARDD, TAPE, DARK, DARK2,
                        IRON, TECH, TECHD, STONE, STONED, EARTH, EARTHD, CY, CYD, CYX, WARM, WARMD, GREEN, GREEND, WHITE, RED,
                        BLUE, LILAC, INK, CYRGB, WARMRGB, q, cloth, seam, fringe, scribble, sisal, shelf_board, cube, cylk)

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'ht'
FONT = ImageFont.truetype(str(ROOT / 'fonts' / 'PixelFont.ttf'), 12)
W, H = 480, 270

PAPER = Mat(.845, .030, 88, lo=-6, hi=2); PAPERO = Mat(.79, .045, 80, lo=-6, hi=2)          # 合同纸 / 旧发黄的
INKP = Mat(.46, .030, 285, lo=-2, hi=2)                                                    # 印的字
REDI = Mat(.58, .110, 26, lo=-2, hi=4, warm=(.05, 40))                                     # 印泥
HIL = Mat(.84, .095, 96, lo=-3, hi=2)                                                      # 荧光笔划过的
PH = Mat(.40, .050, 318, lo=0, hi=0)                                                       # 占位人物
SKYW = Mat(.90, .030, 96, emis=True)                                                       # 窗外
SHAFT = oklch(.27, .040, 305)                                                              # 井里的暗


# ---------------------------------------------------------------- 小零件
D35 = {'0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111', '4': '101101111001001',
       '5': '111100111001111', '6': '111100111101111', '7': '111001001010010', '8': '111101111101111', '9': '111101111001111'}
PAW = ['.x.x.', 'x...x', '.xxx.', '.xxx.']
PAW2 = ['..x.x..', 'x.....x', '..xxx..', '.xxxxx.', '..xxx..']


def digits(c, x, y, s, mat, k=0., on=None):
    for i, ch in enumerate(str(s)):
        P = [(x + i * 4 + a, y + b) for b in range(5) for a in range(3) if D35[ch][b * 3 + a] == '1']
        m = c.pts(P)
        if on is not None: m &= on
        c.put(m, mat, k)


def paw(c, x, y, mat, k=0., on=None, miss=0., seed=0, big=False):
    """爪印。miss：印泥干了，缺掉多少格。"""
    r = np.random.default_rng(seed)
    T = PAW2 if big else PAW
    P = [(x + a, y + b) for b in range(len(T)) for a in range(len(T[0])) if T[b][a] == 'x' and r.uniform() >= miss]
    m = c.pts(P)
    if on is not None: m &= on
    c.put(m, mat, k)


def text(c, x, y, s, mat, k=0., on=None):
    im = Image.new('1', (c.W, c.H), 0); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((x, y), s, font=FONT, fill=1)
    m = np.array(im) > 0
    if on is not None: m &= on
    c.put(m, mat, k); return m


def person(c, x, foot, h, on=None):
    """占位：一块纯色的人形。h>80 是大个子（宽），小的是小个子。"""
    big = h > 80; w = h * (.60 if big else .40)
    m = c.rrect(x - w / 2, foot - h * .72, x + w / 2, foot, w * .3) | c.ell(x - h * .19, foot - h * .98, x + h * .19, foot - h * .62)
    for sx in (-1, 1):
        m |= c.poly([(x + sx * h * .17, foot - h * .86), (x + sx * h * .15, foot - h * 1.08), (x + sx * h * .04, foot - h * .94)])
    if on is not None: m &= on
    c.put(m, PH, 0); return m


def chain(c, P, phase=0):
    pts = dashes(spline(P, False, 10), 1, 0)
    for i, p in enumerate(pts):
        c.put(c.pts([p]), IRON, 4 if (i + phase) % 3 == 0 else 1)


# ---------------------------------------------------------------- 合同
def scroll(c, cxf, w, y0, y1, seed, clause, yc, read_to=None, sign_to=None, dim=None, head=0, anchor=None, last=None):
    """一条挂着的合同。cxf(y)=那一行的中线；clause=第一条的号，从 yc 那行开始往下排。
    read_to：这行以上是读过的（荧光笔、便签）；sign_to：这行以上挤满爪印和签名；dim(y)=那一行压暗几档。
    返回 (掩码, {条号: y})。"""
    X, Y = c.XX, c.YY; r = np.random.default_rng(seed)
    cxs = np.array([cxf(y) for y in range(c.H)], np.float32); left = np.rint(cxs - w / 2)[Y.astype(int)]
    u = (X - left).astype(int); m = (u >= 0) & (u < w) & (Y >= y0) & (Y <= y1)
    k = np.select([u == 0, u >= w - 2], [1., -1.], 0.)
    fold = np.floor((Y + 3 * wave(X, 40, seed)) / 43.); fy = (Y + 3 * wave(X, 40, seed)) % 43
    k = k - 1. * (fy < 1) + 1. * ((fy >= 1) & (fy < 2))
    k = k - 1. * spots(X, Y, 13, 17, seed + 2, .62)
    dk = np.array([dim(y) if dim else 0. for y in range(c.H)], np.float32)[Y.astype(int)]
    c.put(m, PAPER, k + dk)
    for i in range(6):                                                       # 边上的小缺口
        y = int(r.integers(y0 + 6, max(y0 + 7, y1 - 6))); s = int(r.integers(0, 2))
        c.clear(m & (Y >= y) & (Y <= y + 1 + int(r.integers(0, 2))) & ((u == 0) if s else (u == w - 1)))
    m = m & (c.mid == PAPER.id)
    # 字：左边留一栏写条号，一条 4 到 8 行，条和条之间空一行
    ink = np.zeros_like(m); hil = np.zeros_like(m); marks = {}; y = max(yc, y0 + head); n = clause
    RL = np.random.default_rng(seed + 100).integers(4, 9, 80); st = y + np.concatenate([[0], np.cumsum(RL * 3 + 4)])
    if anchor: n = anchor[0] - int(np.argmin(np.abs(st - anchor[1])))
    if last: n = last - int(np.searchsorted(st, y1 - 4)) + 1
    i_ = 0
    while y < y1 - 4:
        rows = int(RL[i_]); i_ += 1; marks[n] = y
        if read_to is not None and anchor and n == anchor[0]: read_to = y + 8
        if y >= y0 + head and y + 5 < y1:
            digits(c, int(np.rint(cxs[min(c.H - 1, y)] - w / 2)) + 3, y, n, INKP, -1, on=m)
        for j in range(rows):
            yy = y + j * 3 + 1
            if yy >= y1 - 2 or yy < y0: continue
            x = 17 if j < 2 else 5; end = w - 4 - (int(r.integers(4, 30)) if j == rows - 1 else int(r.integers(0, 3)))
            row = np.zeros(w, bool)
            while x < end:
                nn = int(r.integers(1, 5)); row[x:min(end, x + nn)] = True; x += nn + 1
            z = m & (Y == yy) & row[np.clip(u, 0, w - 1)]; ink |= z
            if read_to is not None and yy < read_to and r.uniform() < .22: hil |= m & (np.abs(Y - yy) <= 1) & (u >= 5) & (u < end)
        y += rows * 3 + 4; n += 1
    c.put(hil, HIL, dk); c.put(ink, INKP, 0 + .5 * dk)
    if read_to is not None:                                                  # 贴在右边的便签、折角
        for i in range(9):
            yy = int(r.integers(y0 + 4, read_to - 6)); col = (PINK, YEL, GREEN, BLUE)[i % 4]
            lx = int(np.rint(cxs[yy] + w / 2)) - 3; nt = c.rect(lx, yy, lx + 5, yy + 4)
            c.put(nt, col, np.where(Y == yy, 2., 1.) + dk); c.put(c.pts([(lx + 1, yy + 2), (lx + 3, yy + 2)]), INKP, 0)
    if sign_to is not None:                                                  # 够得着的地方全是爪印和签名
        for i in range(130):
            yy = int(r.integers(y0 + head, sign_to - 3)); xx = int(np.rint(cxs[yy] - w / 2)) + int(r.integers(13, w - 7))
            if r.uniform() < .55: paw(c, xx, yy, REDI, int(r.integers(-1, 3)), on=m, miss=r.uniform(0, .3), seed=i)
            else:
                P = [(xx + t, yy + 1 + round(1.4 * math.sin(t * 1.9 + i))) for t in range(int(r.integers(5, 11)))]
                c.put(c.pts(P) & m, INKP, -1 if i % 3 else 1)
    return m, marks


def scratch(c, x, y, on, n=3, ln=9):
    """猫爪抓的三道。"""
    for i in range(n):
        c.add(c.line([(x + i * 3, y + i), (x + i * 3 - 3, y + ln + i)], 1) & on, -2.)


# ---------------------------------------------------------------- 井壁：一格格档案箱
def archive(c, y0, y1, seed, tech=0., shelf=47):
    """整面墙的架子：麻绳柱子、绒布隔板，塞满档案箱。tech 0..1：越往下越多铁柜子和青灯。"""
    X, Y = c.XX, c.YY; r = np.random.default_rng(seed)
    c.put(c.rect(0, y0, c.W, y1), DARK, q(.8 * bnoise(X, Y, 23, 17, seed)) - 1.)
    ys = list(range(y0 - (y0 % shelf), y1 + shelf, shelf))
    for row, sy in enumerate(ys):
        x = -int(r.integers(0, 20)); base = sy + shelf - 7
        while x < c.W:
            wd = int(r.integers(21, 44)); steel = r.uniform() < tech; t = r.uniform()
            if t < .09: x += wd; continue                                     # 空着一格
            hs = [int(r.integers(24, 37))] if t < .62 else [int(r.integers(12, 17)), int(r.integers(11, 16))]
            by = base
            for hh in hs:
                mat = (TECHD if steel else (CARD if r.uniform() < .7 else CARDD)); bx = c.rect(x, by - hh, x + wd - 2, by - 1)
                kk = q((r.uniform() - .5) * 2.2) + np.where(Y == by - hh, 1., 0.) - 1. * (X >= x + wd - 4) - 1. * spots(X, Y, 9, 7, seed + x, .55)
                c.put(bx, mat, kk)
                lw = int(r.integers(7, 13)); lx = x + int(r.integers(3, max(4, wd - lw - 3))); ly = by - hh + int(r.integers(3, max(4, hh - 9)))
                lb = c.rect(lx, ly, lx + lw, ly + 5) & bx; c.put(lb, PAPERO, 0); scribble(c, lx + 1, ly + 1, lw - 1, 2, INKP, seed + x + by, on=lb)
                if steel: c.put(c.rect(x + wd // 2 - 3, by - 4, x + wd // 2 + 2, by - 3) & bx, IRON, 2)
                else:
                    c.put(c.rrect(x + wd // 2 - 3, by - hh + hh * .62, x + wd // 2 + 2, by - hh + hh * .62 + 2, 1) & bx, DARK, 0)     # 提手洞
                    if r.uniform() < .4: c.put(c.rect(x + wd // 2 - 1, by - hh, x + wd // 2, by - hh + 3) & bx, TAPE, 1)
                if r.uniform() < .16:                                           # 没塞好的纸，耷拉出来
                    tx = x + int(r.integers(2, wd - 8)); tl = int(r.integers(5, 14))
                    c.put(c.poly([(tx, by - hh - 1), (tx + 6, by - hh - 1), (tx + 7, by - hh + tl), (tx + 1, by - hh + tl - 2)]), PAPER, np.where(X == tx, 0., -1.))
                by -= hh + 1
            x += wd
        shelf_board(c, -4, c.W + 4, base, seed + row, mat=CREAMD, th=5, drip=True)
        if tech > .2:
            for xx in range(int(r.integers(10, 60)), c.W, int(90 / max(tech, .3))):
                c.put(c.rect(xx, base + 6, xx + 3, base + 6), CYD, 0); c.glow(xx + 1.5, base + 8, (5,), CYRGB, (.14,))
    for px in range(int(r.integers(20, 70)), c.W, 148):                         # 柱子
        wy = int(r.integers(y0, y1 - 20)); sisal(c, px, px + 8, y0, y1, seed + px, worn=[(wy, wy + 14)])
        c.cast(c.rect(px, y0, px + 8, y1), 4, 3, 2.)


def shade(arr, lamps, base=.0, grad=None, keep=None):
    """整张往井里的暗色压：离灯远的压得多。分成硬边的几档。lamps=[(cx, cy, r, 强度)]，grad(y)=额外的。"""
    Hh, Ww = arr.shape[:2]; YY, XX = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    t = np.full((Hh, Ww), base, np.float32)
    if grad is not None: t += np.array([grad(y) for y in range(Hh)], np.float32)[:, None]
    for cx, cy, rr, s in lamps:
        d = np.hypot(XX - cx, (YY - cy) * 1.15) / rr
        t -= s * np.clip(1 - d, 0, 1)
    t = np.clip(np.rint(t / .07) * .07, 0, .8)
    if keep is not None: t = np.clip(np.rint(t * keep / .07) * .07, 0, .8)
    a = arr[..., 3] > 0; out = arr.copy()
    out[..., :3] = np.where(a[..., None], np.rint(arr[..., :3] * (1 - t[..., None]) + np.array(SHAFT, np.float32) * t[..., None]), arr[..., :3]).astype(np.uint8)
    return out


def over(a, b):
    return np.array(Image.alpha_composite(Image.fromarray(a), Image.fromarray(b)))


def paperish(c):
    return np.isin(c.mid, [PAPER.id, INKP.id, REDI.id, HIL.id])


def emis_mask(c):
    em = np.array([m.emis for m in MATS] + [False]); return em[c.mid]


# ================================================================ 一、井口
F = 150                                                    # 签约厅地板第一行
HX0, HX1 = 176, 300                                        # 洞


def build_top(people=True):
    b = Lay(W, H); X, Y = b.XX, b.YY
    # ---- back：签约厅的墙、窗；洞里往下的井壁
    wall = b.rect(0, 0, W, F - 1)
    b.put(wall, CREAMD, -1. - 1. * ((X.astype(int) + 5) % 19 == 0) - 1. * spots(X, Y, 21, 15, 3, .58) - 1. * (Y < 14) - 1. * (Y < 9))
    for x0 in range(12, W, 19):                                              # 墙布上一小朵一小朵的爪印花
        for y0 in range(20 + (x0 % 2) * 9, 104, 18): paw(b, x0, y0, CREAMD, -2 if (x0 + y0) % 3 else 0)
    wain = b.rect(0, 112, W, F - 1)                                          # 墙裙：麻绳的，抓花了
    b.put(wain, ROPE, -2. - 1. * ((Y + X * .5).astype(int) % 3 == 0) + q((cellrand(np.floor((Y + X * .5) / 3), 1, 5) - .5) * 1.3) - 1. * spots(X, Y, 19, 9, 6, .55))
    for x0, y0 in ((36, 120), (88, 126), (149, 118), (330, 122), (428, 119), (462, 128)): scratch(b, x0, y0, wain, 3, 10)
    rail = b.rect(0, 108, W, 111); b.put(rail, CREAM, np.where(Y == 108, 1., np.where(Y == 111, -3., -1.)))
    beam = b.rect(0, 0, W, 5); b.put(beam, WOODD, np.where(Y == 5, -2., -1.) - 1. * spots(X, Y, 30, 2, 8, .5)); fringe(b, 0, W, 6, YELD, 9, 3, -2)
    # 窗：拱顶的，外面是白天
    wx0, wx1, wy0, wy1 = 34, 88, 28, 100
    win = (b.ell(wx0, wy0, wx1, wy0 + 54) & (Y <= wy0 + 27)) | b.rect(wx0, wy0 + 27, wx1, wy1)
    fr = grow(win, 5) & ~win & wall; d = dist(grow(win, 5))                                 # 窗框：外沿一圈暗线，中间是木头，贴玻璃的一圈是窗洞的侧面
    b.put(fr, YELD, np.select([d <= 1, d <= 3], [-2., 0.], -1.) - 1. * spots(X, Y, 5, 9, 16, .5))
    rev = grow(win, 1) & ~win & wall; b.put(rev & (X > 61), YELF, 2); b.put(rev & (X <= 61), YELD, -3)                 # 朝太阳的那一侧亮，背着的暗
    b.put(b.pts([(wx0 - 3, 58), (wx0 - 3, 59), (wx1 + 3, 58), (wx1 + 3, 59), (wx0 - 3, 90), (wx1 + 3, 90)]), IRON, 1)   # 合页
    b.put(win, SKYW, 0); b.tint(win & (Y < 44 + 3 * wave(X, 13, 7)), oklch(.86, .035, 215), .45)                        # 上面一点天的蓝
    b.tint(win & (Y > 76 + 4 * wave(X, 17, 2)), oklch(.80, .05, 60), .5); b.tint(win & (Y > 88 + 3 * wave(X, 11, 4)), oklch(.70, .05, 40), .5)
    bars = win & ((X == 61) | (X == 62) | (Y == 55) | (Y == 56) | (Y == 78))                                           # 窗棂：十字加一道横档，拱顶里两根斜的
    bars |= win & (b.line([(61, 55), (44, 36)], 1) | b.line([(62, 55), (79, 36)], 1))
    b.put(bars, YELD, -2); b.put(bars & ((X == 61) | (Y == 55)), YELD, -1)
    b.put(b.pts([(63, 66), (64, 66), (64, 67)]), IRON, 2)                                                              # 插销
    sill = b.rect(wx0 - 8, wy1 + 1, wx1 + 8, wy1 + 5); b.put(sill, CREAM, np.select([Y == wy1 + 1, Y == wy1 + 2, Y == wy1 + 5], [2., 1., -3.], -1.) - 1. * spots(X, Y * 3, 9, 4, 17, .55))
    for bx in (wx0 - 3, wx1 - 1):
        b.put(b.poly([(bx, wy1 + 6), (bx + 4, wy1 + 6), (bx + 4, wy1 + 8), (bx + 2, wy1 + 11), (bx, wy1 + 11)]), CREAMD, np.where(X == bx, 0., -2.))
    pot = b.poly([(40, 92), (51, 92), (49, 100), (42, 100)]); b.put(pot, RED, np.select([X < 43, X < 47], [-1., 1.], 0.) - 1. * (Y >= 99))     # 窗台上一盆猫草
    b.put(b.rect(39, 91, 52, 92), RED, np.where(Y == 91, 2., 0.)); b.put(b.rect(40, 100, 51, 100), RED, -3)
    for i in range(9): b.put(b.line([(41 + i * 1.2, 91), (40 + i * 1.4 + math.sin(i * 2.1) * 3, 81 + (i * 5) % 7)], 1), GREEND if i % 3 else GREEN, -(i % 2))
    cn = b.rect(78, 95, 84, 100); b.put(cn, IRON, cylk(X, 78, 7) + 1.); b.put(b.rect(78, 96, 84, 98), BLUE, cylk(X, 78, 7)); b.put(b.rect(78, 94, 84, 94), IRON, 3)       # 一只开了的鱼罐头
    b.cast(fr, 2, 3, 1., on=wall & ~win & ~fr)
    # ---- 洞里：往下的井壁（远），一圈一圈的箍
    neck = b.rect(HX0, F, HX1, H)
    b.put(b.rect(0, F, W, H), EARTH, 0)
    b.put(neck, DARK, q(.7 * bnoise(X, Y, 19, 13, 21)) - np.floor((Y - F) / 30.))
    for y0 in range(F + 22, H, 34):
        ring = b.rect(HX0, y0, HX1, y0 + 3); b.put(ring, DARK2, np.where(Y == y0, 1., -1.) - np.floor((y0 - F) / 40.)); b.put(b.pts([(x0, y0 + 2) for x0 in range(HX0 + 6, HX1, 17)]), IRON, 0)
    for y0 in range(F + 12, H, 34):
        b.put(b.pts([(HX0 + 4, y0), (HX0 + 4, y0 + 1)]), CYD, 0); b.glow(HX0 + 4, y0 + .5, (5,), CYRGB, (.16,))
    back = b.render()

    c = Lay(W, H); X, Y = c.XX, c.YY
    # ---- 地板的剖面：地毯、石板、垫层、土；送胶囊的管子绕着洞往下拐
    side = (c.rect(0, F, HX0 - 1, H) | c.rect(HX1 + 1, F, W, H))
    rug = side & (Y <= F + 2); slab = side & (Y >= F + 3) & (Y <= F + 9); bed = side & (Y >= F + 10) & (Y <= F + 12); soil = side & (Y >= F + 13)
    c.put(rug, PINKD, np.where(Y == F, 1., np.where(Y == F + 2, -2., 0.)) - 1. * spots(X, Y * 3, 14, 5, 31, .55) + 1. * (cellrand(X, Y, 32) < .05))
    edges = np.cumsum(np.random.default_rng(15).integers(17, 34, 40)); gap = np.isin(X, edges)
    c.put(slab, STONE, q((cellrand(np.searchsorted(edges, X), 1, 4) - .5) * 1.6) + 1. * (Y == F + 3) - 1. * (Y >= F + 8) - 1.2 * gap - 1. * spots(X, Y * 3, 9, 6, 8, .5))
    c.put(bed, STONED, q(-2 + .8 * bnoise(X, Y, 7, 2, 3)) - 1. * ((X.astype(int) * 7 + Y.astype(int) * 3) % 11 == 0))
    lay_ = np.floor((Y - F - 13 + 2.5 * wave(X, 37, 2)) / 7)
    c.put(soil, EARTH, q((cellrand(lay_, 2, 6) - .5) * 1.8 - (Y - F - 13) / 26. + .7 * bnoise(X, Y, 13, 4, 9)) - 1. * spots(X, Y, 6, 3, 12, .66) + 1. * (cellrand(X, Y, 14) < .012))
    for x0, y0, w0 in ((40, 196, 10), (132, 236, 7), (350, 222, 11), (438, 250, 8), (402, 186, 6), (84, 252, 9)):
        m = c.ell(x0, y0, x0 + w0, y0 + w0 * .55) & soil; c.put(m, STONED, q(-2 + 1.6 * relief(m, 3)))
    # 管子：两边横着过来，到洞边往下拐
    py = F + 28
    for sgn, xa, xb, vx in ((0, 0, HX0 - 22, HX0 - 22), (1, HX1 + 22, W, HX1 + 13)):
        hp = c.rect(xa, py, xb, py + 9); vp = c.rect(vx, py, vx + 9, H)
        c.put(hp, TECH, np.select([Y == py, Y == py + 1, Y <= py + 4, Y <= py + 7], [1., 2., 0., -1.], -2.) - 1. * spots(X, Y, 11, 3, 21, .6))
        c.put(vp & (Y > py + 4), TECH, cylk(X, vx, 10) - 1. * spots(X, Y, 3, 11, 22, .6))
        el = c.rrect(vx - 2, py - 2, vx + 11, py + 11, 4); c.put(el, TECHD, q(1.5 * relief(el, 4)))
        for yy in range(py + 34, H, 44):
            bb = c.rect(vx - 1, yy, vx + 10, yy + 4); c.put(bb, TECHD, cylk(X, vx - 1, 12))
        for xx in (range(40, xb - 30, 74) if not sgn else range(xa + 44, W - 20, 74)):
            wn = c.rrect(xx, py + 2, xx + 20, py + 6, 2); c.put(wn, CYD, 0); c.put(c.rect(xx + 2, py + 3, xx + 11, py + 3), CY, 0); c.add(grow(wn, 1) & hp & ~wn, -2.)
            c.glow(xx + 10, py + 4, (14, 9), CYRGB, (.10, .14), clip=soil & ~hp, sy=.6)
        wn = c.rrect(vx + 3, py + 56, vx + 6, py + 78, 1); c.put(wn, CYD, 0); c.put(c.rect(vx + 4, py + 58, vx + 4, py + 68), CY, 0); c.glow(vx + 5, py + 67, (13, 8), CYRGB, (.10, .14), clip=soil & ~vp, sx=1.) if False else None
        c.cast(hp | vp, 2, 2, 2., on=soil)
    # 洞壁的挡土板
    for xa in (HX0 - 4, HX1 + 1):
        pk = c.rect(xa, F + 3, xa + 3, H); c.put(pk, WOOD, np.where(X == xa, 1., -1.) - 1. * ((Y.astype(int) - F) % 23 == 0) - 1. * spots(X, Y, 3, 14, 41, .5))
        c.put(c.pts([(xa + 1, yy) for yy in range(F + 9, H, 23)]), IRON, 1)
    for xa, sg in ((HX0 - 4, 1), (HX1 - 1, -1)):                              # 地毯被剪开了，线头耷拉进洞里
        fringe(c, xa, xa + 5, F + 3 if sg < 0 else F + 3, PINKD, 43 + xa, 7, -1)

    # ---- 合同：第一页夹在墙上一块板上，往下穿过洞
    brd = c.rrect(192, 8, 284, 40, 3); c.put(brd, WOOD, np.where(Y <= 9, 1., 0.) - 1. * (X > 285) - 1. * spots(X, Y, 26, 3, 51, .5)); 
    cxf = lambda y: 238 + (1.5 * math.sin((y - F) / 38.) if y > F else 0)
    dim = lambda y: 0. if y < F + 6 else -min(4., (y - F) / 26.)
    sm, marks = scroll(c, cxf, 64, 18, H, 61, 1, 52, sign_to=236, dim=dim, head=34)
    hd = text(c, 226, 23, '合同', INKP, -1, on=sm)
    c.put(c.rect(212, 38, 264, 38) & sm, INKP, 0); c.put(c.rect(212, 40, 264, 40) & sm, INKP, 1)
    paw(c, 214, 27, REDI, 1, on=sm); paw(c, 257, 27, REDI, 1, on=sm)
    clip = c.poly([(200, 12), (276, 12), (278, 22), (198, 22)]); c.put(clip, IRON, np.select([Y <= 13, Y >= 21], [2., -2.], 0.) - 1. * (X > 270) + 1. * ((X > 208) & (X < 216)))
    lever = c.curve([(226, 12), (230, 5), (246, 5), (250, 12)], 2); c.put(lever, IRON, 1); c.cast(clip, 1, 2, 2., on=sm)
    c.cast(sm & (Y < F), 4, 3, 1., on=None)
    scratch(c, 244, 96, sm, 3, 11)
    # 签字的箭头：印在纸边上，指着下面（签字栏在最后一页）
    ay = 244
    c.put(c.pts([(265, ay + i) for i in range(11)] + [(264, ay + 9), (266, ay + 9), (263, ay + 8), (267, ay + 8), (262, ay + 7), (268, ay + 7)]) & sm, REDI, -1)

    # ---- 签字台（右边）：照大个子的高度造的，小个子要踩凳子
    dx0, dx1, dt = 344, 414, 96
    cm, _ = cube(c, dx0, dt + 5, dx1, F - 1, YEL, 71)
    seam(c, [(dx0 + 35, dt + 8), (dx0 + 35, F - 3)], on=cm)
    paw(c, dx0 + 16, dt + 22, YELD, -2); paw(c, dx0 + 52, dt + 34, YELD, -2)
    shelf_board(c, dx0 - 6, dx1 + 6, dt, 72, mat=CREAM, th=5)
    c.cast(c.rect(dx0 - 6, dt, dx1 + 6, dt + 5), 0, 3, 2., on=cm)
    # 桌上：一叠空白的签字页、铃、空笔筒、印泥
    for i in range(5): c.put(c.rect(dx0 + 2 + (i % 2), dt - 2 - i * 2, dx0 + 22 + (i % 3), dt - 1 - i * 2), PAPER, np.where(Y % 2 == 0, 0., -2.))
    bell = c.ell(dx0 + 34, dt - 8, dx0 + 46, dt + 4) & (Y < dt - 1); c.put(bell, IRON, q(2.5 * relief(bell, 4)) + 1); c.put(c.rect(dx0 + 33, dt - 1, dx0 + 47, dt - 1), IRON, -1); c.put(c.pts([(dx0 + 40, dt - 9), (dx0 + 40, dt - 10)]), IRON, 3)
    cup = c.rect(dx0 + 54, dt - 10, dx0 + 61, dt - 1); c.put(cup, BLUE, cylk(X, dx0 + 54, 8) - 1.); c.put(c.rect(dx0 + 55, dt - 10, dx0 + 60, dt - 10), DARK, 0)
    pad = c.rect(dx0 + 64, dt - 3, dx0 + 73, dt - 1); c.put(pad, IRON, np.where(Y == dt - 3, 1., -1.)); c.put(c.rect(dx0 + 65, dt - 3, dx0 + 72, dt - 3), REDI, 0)
    # 链子：拴在桌角的环上，越过洞沿垂下去，笔吊在够不着签字栏的地方
    c.put(c.rect(dx0 - 3, dt + 9, dx0, dt + 12), IRON, 1)
    px = 279
    chain(c, [(dx0 - 2, dt + 12), (dx0 - 8, dt + 40), (HX1 + 1, F - 1), (HX1 - 6, F + 3), (px + 4, F + 14), (px, F + 34), (px, 222)])
    c.put(c.rect(px - 1, 223, px + 1, 233), YEL, np.where(Y < 226, -2., np.where(X == px - 1, 3., 1.))); c.put(c.rect(px - 1, 234, px + 1, 235), IRON, 2); c.put(c.pts([(px, 236), (px, 237)]), INKP, -2)
    # 踏脚凳：三级，最高一级磨得发亮
    for i, (sx, sh) in enumerate(((332, 36), (322, 24), (312, 12))):
        st = c.rect(sx, F - sh, sx + 9, F - 1); c.put(st, WOOD, np.where(Y == F - sh, 2. if i == 0 else 1., 0.) - 1. * (X >= sx + 8) - 1. * spots(X, Y, 3, 9, 81 + i, .5))
    c.put(c.rect(310, F - 2, 343, F - 1), WOODD, -1)
    # ---- 左边：排队的栏杆（逗猫棒当柱子）、长垫子
    for x0 in (92, 134):
        sisal(c, x0, x0 + 3, F - 34, F - 3, 90 + x0); c.put(c.rrect(x0 - 4, F - 3, x0 + 7, F - 1, 1), IRON, 0)
        bl = c.ell(x0 - 2, F - 41, x0 + 5, F - 34); c.put(bl, PINK, q(2 * relief(bl, 3)))
        for i, a in enumerate((-50, -15, 25)):                                  # 顶上三根羽毛
            c.put(c.line([(x0 + 1.5, F - 40), (x0 + 1.5 + 9 * math.sin(math.radians(a)), F - 40 - 9 * math.cos(math.radians(a)))], 2), (LILAC, CREAM, BLUE)[i], 0 - (i == 2))
    rp = c.curve([(96, F - 30), (115, F - 21), (134, F - 30)], 1); c.put(rp, RED, 0); c.put(np.roll(rp, 1, 0) & ~rp, RED, -2)
    cu = c.blob([(8, F - 4), (10, F - 15), (34, F - 19), (64, F - 17), (78, F - 12), (78, F - 3), (44, F - 1)], 10) & (Y < F); cloth(c, cu, LILAC, 95, depth=6)
    seam(c, spline([(12, F - 9), (44, F - 11), (76, F - 8)], False, 10), on=cu)
    # 吊灯：一只铃铛球
    # 吊灯：布罩子的吊灯，罩口一圈穗子，底下露出半个灯泡
    lx_ = 296
    c.put(c.rect(lx_, 6, lx_, 36), IRON, -1); c.put(c.rect(lx_ - 2, 36, lx_ + 2, 38), IRON, np.where(Y == 36, 2., 0.))
    shd = c.poly([(lx_ - 5, 39), (lx_ + 5, 39), (lx_ + 12, 52), (lx_ - 12, 52)])
    c.put(shd, YELF, np.select([X < lx_ - 5, X < lx_ + 2, X < lx_ + 7], [2., 1., 0.], -1.) - 1. * (Y == 39) + 1. * (Y >= 50) - 1. * spots(X, Y, 7, 5, 97, .6))
    c.put(shd & (Y == 49), YELD, -1); c.put(shd & ((X - lx_).astype(int) % 6 == 3) & (Y > 40) & (Y < 49), YELF, -1)
    fringe(c, lx_ - 12, lx_ + 12, 53, YELD, 98, 3, 0)
    bl_ = c.ell(lx_ - 4, 49, lx_ + 4, 58) & (Y >= 53); c.put(bl_, WARM, 0)
    c.glow(lx_, 56, (34, 24, 15), WARMRGB, (.06, .09, .13), clip=(Y > 52))
    # ---- 人（占位）
    if people:
        person(c, 448, F, 112)                                                # 办事员，大个子，站在桌子后面
        person(c, 336, F - 36, 54)                                            # 小个子踩在凳子最高一级上
    main = c.render()
    out = over(back, main)
    # 光：大厅里是暗的，只有窗户斜着打进来一道太阳（作者：「其他地方特别暗，然后这里光打过来的感觉」）
    YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
    glass = (b.mid == SKYW.id) & (c.mid < 0)                                    # 光从玻璃的形状里出来，平行着往右下扫
    beam = glass.copy()
    for s_ in range(1, 300):
        dy_ = int(round(s_ * .62)); sh = np.zeros_like(glass)
        if dy_ < H and s_ < W: sh[dy_:, s_:] = glass[:H - dy_, :W - s_]
        beam |= sh
    beam &= (YY < F) | ((XX > HX0) & (XX < HX1) & (YY < 232))
    fr_ = np.isin(b.mid, [YELD.id, YELF.id]) & (XX > 26) & (XX < 98) & (YY > 20) & (YY < 102) & (c.mid < 0)      # 窗框自己：朝里的一圈被照亮，不算在光柱里
    beam &= ~(fr_ & (XX < 62))
    pen = ndi.binary_dilation(beam, iterations=3) & ~beam
    lampd = np.hypot(XX - 296, (YY - 60) * .9)
    t = np.where(YY < F + 8, .64, np.minimum(.72, .64 + (YY - F - 8) / 400.))
    t = np.where(paperish(c) & ~beam, t - .10, t)                               # 暗处的纸比墙亮一点，标题还认得出
    t = np.where(pen, t - .22, t); t = np.where(beam, 0., t)
    t = np.where(emis_mask(c) | (b.mid == SKYW.id) & (c.mid < 0), 0., t)
    t = np.clip(t, 0, .8)[..., None]
    rgb = out[..., :3].astype(np.float32) * (1 - t) + np.array(oklch(.235, .045, 285), np.float32) * t
    wb = (beam & ~(emis_mask(c)))[..., None] * np.where(YY < F, .13, .07)[..., None]            # 光里偏暖
    rgb = rgb * (1 - wb) + np.array(oklch(.95, .07, 88), np.float32) * wb
    out[..., :3] = np.rint(rgb).astype(np.uint8)
    return out


# ================================================================ 二、中段：第三百条
def build_mid(people=True):
    b = Lay(W, H); archive(b, 0, H, 301, tech=.12)
    back = b.render(fog=(SHAFT, .50))
    c = Lay(W, H); X, Y = c.XX, c.YY
    # 左边：一串往下的小青灯；一只没人了的旧吊板（上一个读合同的）
    c.put(c.rect(30, 0, 30, H), IRON, -2)
    for y0 in range(14, H, 46):
        c.put(c.rect(29, y0, 31, y0 + 3), TECHD, 0); c.put(c.pts([(30, y0 + 1), (30, y0 + 2)]), CYD, 0); c.glow(30, y0 + 2, (7, 4), CYRGB, (.10, .16))
    c.put(c.rect(104, 0, 105, 96), ROPE, np.where(X == 104, 0., -2.) - 1. * (Y.astype(int) % 3 == 0))
    for i, (dx_, n_) in enumerate(((-1, 5), (1, 8), (0, 4), (2, 6))): c.put(c.line([(104 + i % 2, 96), (104 + dx_, 96 + n_)], 1), ROPEW, -1)
    c.put(c.rect(132, 0, 133, 61), ROPE, np.where(X == 132, 0., -2.) - 1. * (Y.astype(int) % 3 == 0))
    pb = c.poly([(131, 60), (136, 61), (118, 110), (112, 108)]); c.put(pb, WOODD, np.where((X + Y * .4).astype(int) % 7 == 0, -2., -1.)); c.cast(pb, 2, 2, 1.)
    nt = c.poly([(119, 84), (127, 87), (124, 96), (116, 93)]); c.put(nt, PAPERO, -1); c.put(c.pts([(120, 88), (122, 89), (124, 90), (119, 91), (121, 92)]), INKP, 0)
    # ---- 合同
    cxf = lambda y: 200 + 1.6 * math.sin(y / 70.)
    sm, marks = scroll(c, cxf, 64, 0, H, 302, 0, -9, read_to=140, anchor=(300, 122))
    y3 = marks[300]; rx = lambda y: int(round(cxf(y) + 32))
    scratch(c, 180, 40, sm, 3, 10)
    bm = c.rect(rx(y3) - 6, y3 + 9, rx(y3) - 4, y3 + 34); c.put(bm, REDI, np.where(X == rx(y3) - 6, 1., -1.)); c.put(c.pts([(rx(y3) - 6, y3 + 35), (rx(y3) - 4, y3 + 35), (rx(y3) - 4, y3 + 36)]), REDI, -1)   # 书签带
    # ---- 吊篮：一只搬家纸箱，正面掏了个大窗，四角穿绳吊着
    gx0, gx1, gy0, gy1 = 250, 378, 74, 180
    for rxp in (gx0 + 10, gx1 - 10):
        c.put(c.rect(rxp, 0, rxp + 1, gy0 + 6), ROPE, np.where(X == rxp, 1., -1.) - 1. * (Y.astype(int) % 3 == 0))
    # 掀开的箱盖
    for P in ([(gx0, gy0), (gx0 - 17, gy0 - 20), (gx0 - 12, gy0 - 23), (gx0 + 6, gy0)], [(gx1, gy0), (gx1 + 15, gy0 - 23), (gx1 + 10, gy0 - 25), (gx1 - 6, gy0)]):
        fl = c.poly(P); c.put(fl, CARDD, -1. - 1. * ((X + Y).astype(int) % 5 == 0))
    lidb = c.poly([(gx0 + 4, gy0), (gx0 + 16, gy0 - 14), (gx1 - 16, gy0 - 14), (gx1 - 4, gy0)]); c.put(lidb, CARDD, -2. - 1. * spots(X, Y, 14, 4, 311, .5))
    box = c.rect(gx0, gy0, gx1, gy1)
    c.put(box, CARD, q(.7 * bnoise(X, Y, 31, 9, 312)) + 1. * (Y == gy0) - 1. * (X >= gx1 - 2) - 1. * (Y >= gy1 - 1) - 1. * ((X.astype(int) % 4 == 0) & (cellrand(X, Y, 313) < .3)) - 1. * spots(X, Y, 17, 13, 314, .6))
    winm = c.rrect(gx0 + 9, gy0 + 9, gx1 - 9, gy0 + 76, 3)
    c.put(grow(winm, 1) & ~winm & box, CARDD, -1)                                # 瓦楞纸的断面
    c.put(grow(winm, 1) & ~winm & box & ((X + Y).astype(int) % 2 == 0), TAPE, 1)
    c.put(winm, CARDD, -3. + q(.6 * bnoise(X, Y, 23, 15, 315)))
    wy1 = gy0 + 76
    # 里面的后墙：一组一组画的道道（数日子）
    r = np.random.default_rng(316); n_t = 0
    for ty in range(gy0 + 13, gy0 + 46, 8):
        for tx in range(gx0 + 44, gx1 - 14, 9):
            if (tx > gx0 + 66 and tx < gx0 + 86 and ty < gy0 + 30): continue
            P = [(tx + a * 1.6, ty + b) for a in range(4) for b in range(5)]; c.put(c.pts(P) & winm, TAPE, -2)
            c.put(c.line([(tx - 1, ty + 4), (tx + 6, ty)], 1) & winm, TAPE, -2); n_t += 1
    # 灯：吊在里面的一只小灯泡
    lx, ly = gx0 + 76, gy0 + 22
    c.put(c.rect(lx, gy0 + 9, lx, ly - 4), IRON, -1); c.put(c.rect(lx - 2, ly - 4, lx + 2, ly - 3), IRON, 1)
    bulb = c.ell(lx - 3, ly - 3, lx + 3, ly + 4); c.put(bulb, WARMD, 0); c.put(shrink(bulb, 1), WARM, 0)
    # 架子：罐头、保温壶、一摞笔记
    shy = gy0 + 56
    c.put(c.rect(gx0 + 60, shy, gx1 - 10, shy + 1) & winm, WOOD, np.where(Y == shy, 1., -2.))
    xx = gx0 + 63
    for i, (wd, hh, mat) in enumerate(((7, 5, IRON), (7, 5, IRON), (6, 12, GREEND), (9, 4, PAPERO), (9, 3, PAPER), (7, 5, IRON), (5, 9, RED))):
        if i == 3: c.put(c.rect(xx, shy - 7, xx + 8, shy - 5), PAPER, np.where(Y % 2 == 0, 0., -2.)); c.put(c.rect(xx + 1, shy - 9, xx + 8, shy - 8), PAPERO, -1)
        it = c.rect(xx, shy - hh, xx + wd - 1, shy - 1); c.put(it, mat, cylk(X, xx, wd) * (1 if mat in (IRON, GREEND, RED) else 0) - 1.)
        if mat is IRON: c.put(c.rect(xx, shy - hh + 1, xx + wd - 1, shy - hh + 2), (RED, BLUE, YEL)[i % 3], -1)
        if mat is GREEND: c.put(c.rect(xx + 1, shy - hh - 2, xx + 4, shy - hh - 1), IRON, 1)
        xx += wd + (2 if i != 3 else 1)
    # 铺盖卷和晾的袜子
    bed = c.blob([(gx1 - 44, wy1), (gx1 - 42, wy1 - 9), (gx1 - 26, wy1 - 12), (gx1 - 12, wy1 - 8), (gx1 - 11, wy1)], 8) & winm; cloth(c, bed, LILAC, 317, depth=5, k0=-1)
    # 读合同的小个子（占位），脸朝合同
    if people: person(c, gx0 + 30, gy1 - 6, 54, on=winm)
    # 窗台、正面的箱板
    c.put(c.rect(gx0 + 6, wy1 + 1, gx1 - 6, wy1 + 2), TAPE, np.where(Y == wy1 + 1, 1., -2.))
    c.put(c.rect(gx0, gy0 + 90, gx1, gy0 + 93) & box, TAPE, np.where(Y == gy0 + 90, 1., 0.) - 1. * spots(X, Y, 9, 2, 318, .3))                # 封箱带
    for ax in (gx0 + 12, gx0 + 22):                                              # 「此面向上」的箭头
        c.put(c.pts([(ax, wy1 + 6 + i) for i in range(8)] + [(ax - 1, wy1 + 7), (ax + 1, wy1 + 7), (ax - 2, wy1 + 8), (ax + 2, wy1 + 8)]), CARDD, -2)
    lab = c.rect(gx0 + 34, wy1 + 2, gx0 + 76, wy1 + 13); c.put(lab, PAPERO, np.where(Y == wy1 + 2, 1., 0.)); text(c, gx0 + 36, wy1 + 1, '第', INKP, 0, on=lab); digits(c, gx0 + 51, wy1 + 5, '17', REDI, -1); text(c, gx0 + 62, wy1 + 1, '年', INKP, 0, on=lab)
    cal = c.rect(gx0 + 84, wy1 + 4, gx0 + 110, wy1 + 12); c.put(cal, PAPER, np.where(Y == wy1 + 4, 1., -1.)); scribble(c, gx0 + 86, wy1 + 6, 22, 3, INKP, 319, on=cal)
    pg = c.poly([(gx1 - 22, wy1 + 1), (gx1 - 12, wy1 + 1), (gx1 - 13, wy1 - 6), (gx1 - 21, wy1 - 6)]); c.put(pg, RED, np.where(X < gx1 - 18, 0., -2.))          # 窗台上的猫草
    for i in range(7): c.put(c.line([(gx1 - 20 + i * 1.2, wy1 - 6), (gx1 - 21 + i * 1.5 + math.sin(i * 2.3) * 2, wy1 - 14 - (i * 5) % 6)], 1), GREEN, -(i % 2))
    c.cast(box, 0, 2, 2.)
    # 放大镜：从窗框伸出去一根摇臂，镜片正对着第三百条
    ay = y3 + 6; lxc = rx(ay) - 12
    c.put(c.line([(gx0 + 9, ay + 14), (gx0 - 4, ay + 10), (lxc + 6, ay + 2)], 1), IRON, 1); c.put(c.pts([(gx0 - 4, ay + 10)]), IRON, 3)
    ring = c.ell(lxc - 7, ay - 7, lxc + 7, ay + 7); lens = shrink(ring, 1)
    c.put(ring & ~lens, IRON, np.where(Y < ay, 2., -1.)); c.tint(lens, oklch(.93, .03, 200), .28); c.tint(lens & (((X - lxc + 3) ** 2 + (Y - ay + 3) ** 2) < 5), (255, 255, 255), .35)
    # 摇把（右边）、底下吊的水桶、晾衣绳
    wh = c.ell(gx1 + 1, gy0 + 40, gx1 + 15, gy0 + 54); c.put(wh & ~shrink(wh, 2), IRON, np.where(Y < gy0 + 47, 1., -1.)); c.put(c.rect(gx1 + 7, gy0 + 41, gx1 + 8, gy0 + 53) | c.rect(gx1 + 2, gy0 + 46, gx1 + 14, gy0 + 47), IRON, 0)
    c.put(c.rect(gx1 + 13, gy0 + 50, gx1 + 19, gy0 + 51), WOOD, 1)
    c.put(c.rect(gx1 - 18, gy1 + 1, gx1 - 18, 236), ROPE, -1); bk = c.poly([(gx1 - 25, 236), (gx1 - 11, 236), (gx1 - 13, 249), (gx1 - 23, 249)]); c.put(bk, IRON, cylk(X, gx1 - 25, 15) + 1.)
    c.put(c.curve([(gx1 - 25, 236), (gx1 - 18, 229), (gx1 - 11, 236)], 1), IRON, 2); c.put(c.rect(gx1 - 24, 236, gx1 - 12, 236), DARK, 0); c.put(c.rect(gx1 - 21, 233, gx1 - 15, 235), IRON, 3)
    ln = spline([(gx0 + 6, gy1 + 1), (gx0 + 40, gy1 + 10), (gx0 + 78, gy1 + 1)], False, 10); c.put(c.line(ln, 1), ROPEW, -2)
    for sx_, col in ((gx0 + 20, WHITE), (gx0 + 32, BLUE), (gx0 + 50, WHITE)):
        sy_ = int(np.interp(sx_, ln[:, 0], ln[:, 1])) + 1
        c.put(c.rect(sx_, sy_, sx_ + 3, sy_ + 8) | c.rect(sx_ + 3, sy_ + 6, sx_ + 6, sy_ + 8), col, np.where(X == sx_, 0., -2.) - 1.); c.put(c.pts([(sx_ + 1, sy_ - 1)]), WOOD, 1)
    c.glow(lx, ly, (40, 28, 18), WARMRGB, (.05, .08, .12), clip=winm | sm)
    main = c.render()
    keep = np.where(emis_mask(c), 0., np.where(paperish(c), .62, 1.))
    return shade(over(back, main), [(lx, ly + 6, 120, .42), (30, 135, 40, .1)], base=.42, keep=keep)


# ================================================================ 三、井底：纸山和盖章桌
GB = 222


def nest(c, x, y, seed, stamped):
    """一只睡着的小窝：甜甜圈垫子、鼓起来的小被子，一头露出半个脑袋和两只耳朵，边上夹一张发货单。"""
    X, Y = c.XX, c.YY
    hd = c.ell(x + 3, y - 13, x + 10, y - 6); c.put(hd, CREAM, np.where(X < x + 6, 0., -1.))
    c.put(c.pts([(x + 3, y - 13), (x + 4, y - 14), (x + 4, y - 13), (x + 8, y - 14), (x + 9, y - 14), (x + 9, y - 13)]), CREAM, -1)
    c.put(c.pts([(x + 4, y - 9), (x + 5, y - 9)]), INK, 0)                                           # 闭着的眼睛
    bl = c.blob([(x + 8, y - 6), (x + 10, y - 13), (x + 18, y - 15), (x + 25, y - 8)], 8) & (Y < y - 5)
    c.put(bl, (LILAC, BLUE, GREEND)[seed % 3], q(1.6 * relief(bl, 4)) - 1.)
    bedm = c.rrect(x, y - 8, x + 28, y, 4)
    c.put(bedm, (PINK, YEL, CREAMD)[seed % 3], q(1.8 * relief(bedm, 4)) - 1. * spots(X, Y, 7, 4, seed, .5))
    tg = c.rect(x + 20, y - 9, x + 26, y - 1); c.put(tg, PAPER, np.where(Y == y - 9, 1., 0.)); c.put(c.rect(x + 21, y - 7, x + 25, y - 7), INKP, 1)
    if stamped: c.put(c.pts([(x + 21, y - 5), (x + 23, y - 5), (x + 25, y - 5), (x + 22, y - 3), (x + 23, y - 3), (x + 24, y - 3), (x + 22, y - 4), (x + 24, y - 4), (x + 23, y - 4)]), REDI, 1)


def build_bottom(people=True):
    b = Lay(W, H); archive(b, 0, GB, 401, tech=.7)
    back = b.render(fog=(SHAFT, .46))
    c = Lay(W, H); X, Y = c.XX, c.YY
    # ---- 地：铁板，底下是梁
    fl = c.rect(0, GB, W, GB + 5); c.put(fl, TECH, np.select([Y == GB, Y >= GB + 4], [2., -2.], 0.) - 1. * (X.astype(int) % 48 == 7) - 1. * spots(X, Y * 4, 15, 6, 402, .5))
    c.put(c.pts([(x0, GB + 2) for x0 in range(3, W, 48)] + [(x0, GB + 2) for x0 in range(11, W, 48)]), IRON, -1)
    und = c.rect(0, GB + 6, W, H); c.put(und, DARK, q(.6 * bnoise(X, Y, 19, 9, 403)) - 1. - np.floor((Y - GB - 6) / 16.))
    for x0 in range(22, W, 96):
        gd = c.rect(x0, GB + 6, x0 + 7, H); c.put(gd, TECHD, cylk(X, x0, 8) - 2.); c.put(c.pts([(x0 + 2, yy) for yy in range(GB + 10, H, 9)]), IRON, 0)
    pp = c.rect(0, GB + 20, W, GB + 27); c.put(pp, TECH, np.select([Y == GB + 20, Y == GB + 21, Y >= GB + 26], [0., 1., -3.], -1.) - 1.)
    for x0 in range(60, W, 110):
        wn = c.rrect(x0, GB + 22, x0 + 18, GB + 25, 1); c.put(wn, CYD, 0); c.put(c.rect(x0 + 2, GB + 23, x0 + 9, GB + 23), CY, 0); c.glow(x0 + 9, GB + 24, (13, 8), CYRGB, (.10, .14), clip=und & ~pp, sy=.6)
    # ---- 滚筒道：小窝从左边一只一只推过来，盖了章往右边去
    ty = GB - 12
    c.put(c.rect(0, ty, W, ty + 2), IRON, np.where(Y == ty, 2., -1.))
    for x0 in range(4, W, 9): c.put(c.rect(x0, ty - 2, x0 + 4, ty - 1), TECH, np.where(Y == ty - 2, 2., 0.))
    for x0 in range(14, W, 58): c.put(c.rect(x0, ty + 3, x0 + 2, GB - 1), IRON, np.where(X == x0, 1., -1.))
    for x0, sd, st in ((6, 1, 0), (42, 2, 0), (262, 3, 0), (438, 4, 1)): nest(c, x0, ty - 2, sd, st)
    # ---- 存根：一根绳子上夹着盖过的，越往右（越新）爪印越淡
    wr = spline([(236, 70), (320, 81), (400, 80), (480, 70)], False, 12); c.put(c.line(wr, 1), IRON, 1)
    for i, x0 in enumerate(range(244, 474, 23)):
        y0 = int(np.interp(x0 + 5, wr[:, 0], wr[:, 1])) + 1; sl = c.rect(x0, y0, x0 + 10, y0 + 14 + (i % 2))
        c.put(sl, PAPER if i % 3 else PAPERO, np.where(X == x0, 0., -1.) - 1. * (Y > y0 + 12)); c.put(c.pts([(x0 + 5, y0 - 1), (x0 + 5, y0)]), WOOD, 1)
        c.put(c.rect(x0 + 2, y0 + 2, x0 + 8, y0 + 2), INKP, 1)
        if i < 4: paw(c, x0 + 2, y0 + 6, REDI, -1 + i, miss=i * .06, seed=i, big=True)
        elif i < 9: paw(c, x0 + 2, y0 + 6, PINK, i - 5, miss=.12 + (i - 4) * .15, seed=i, big=True)
    # ---- 今日已盖的牌子
    sgn = c.rrect(404, 30, 462, 56, 2); c.put(sgn, TECHD, np.where(Y <= 31, 1., 0.) - 1. * (X > 458)); c.put(c.rect(410, 0, 410, 30) | c.rect(456, 0, 456, 30), IRON, -1)
    scr = c.rect(424, 37, 458, 51); c.put(scr, DARK, -1)
    for i, ch in enumerate('04127'):
        P = [(427 + i * 6 + a, 40 + b_ * 2 + e) for b_ in range(5) for a in range(3) for e in (0, 1) if D35[ch][b_ * 3 + a] == '1']; c.put(c.pts(P), CYD if i < 4 else CYX, 0)
    paw(c, 409, 38, REDI, 2); paw(c, 414, 46, REDI, 2)
    c.glow(441, 44, (26, 16), CYRGB, (.06, .10))
    # ---- 盖章的值班员（占位），坐在桌子后面
    dx0, dx1, dt = 296, 426, 166
    if people: person(c, 372, GB, 116)
    # ---- 盖章桌：铁的
    body = c.rect(dx0 + 3, dt + 5, dx1 - 3, GB - 1)
    c.put(body, TECHD, q(.6 * bnoise(X, Y, 29, 13, 404)) + 1. * (X <= dx0 + 4) - 1. * (X >= dx1 - 6) - 1. * (((X - dx0).astype(int) % 42 == 2)) - 1. * (Y > GB - 7) - 1. * spots(X, Y, 9, 15, 405, .58))
    c.put(c.pts([(x0, yy) for x0 in range(dx0 + 8, dx1 - 4, 42) for yy in (dt + 10, GB - 10)]), IRON, 2)
    top = c.rect(dx0, dt, dx1, dt + 4); c.put(top, TECH, np.select([Y == dt, Y == dt + 4], [2., -2.], 0.) - 1. * spots(X, Y * 3, 13, 5, 406, .55)); c.cast(top, 0, 3, 2., on=body)
    for x0 in range(dx0 + 70, dx1 - 8, 6): c.put(c.rect(x0, dt + 6, x0 + 3, dt + 6), CYD if (x0 // 6) % 5 else CYX, 0)
    # 桌上：喇叭（不追人，只喊）、印泥盒、章、台灯
    mg = c.poly([(dx0 + 82, dt - 3), (dx0 + 82, dt - 9), (dx0 + 96, dt - 13), (dx0 + 96, dt)]); c.put(mg, RED, np.where(Y < dt - 7, 1., -1.) - 1. * (X > dx0 + 93)); c.put(c.rect(dx0 + 78, dt - 8, dx0 + 82, dt - 4), IRON, 0); c.put(c.rect(dx0 + 97, dt - 14, dx0 + 97, dt), CREAM, 0)
    tin = c.rect(dx0 + 99, dt - 5, dx0 + 119, dt - 1); c.put(tin, IRON, np.where(Y == dt - 5, 2., np.where(X > dx0 + 115, -2., -1.)))
    lidm = c.poly([(dx0 + 99, dt - 5), (dx0 + 96, dt - 20), (dx0 + 98, dt - 21), (dx0 + 102, dt - 5)]); c.put(lidm, IRON, 1)
    dry = c.rect(dx0 + 101, dt - 7, dx0 + 117, dt - 6); c.put(dry, PINK, np.where(Y == dt - 7, 2., 1.))                      # 印泥干得发白，只剩中间一小块红
    c.put(c.rect(dx0 + 107, dt - 6, dx0 + 110, dt - 6), REDI, 0); c.put(c.pts([(dx0 + 103, dt - 7), (dx0 + 104, dt - 6), (dx0 + 113, dt - 7), (dx0 + 114, dt - 6), (dx0 + 115, dt - 6)]), PINKD, -2)
    stp = c.rect(dx0 + 122, dt - 5, dx0 + 128, dt - 1); c.put(stp, PINKD, np.where(Y == dt - 1, -2., 0.)); c.put(c.rect(dx0 + 124, dt - 13, dx0 + 126, dt - 6), WOOD, cylk(X, dx0 + 124, 3)); c.put(c.ell(dx0 + 122, dt - 17, dx0 + 128, dt - 12), WOOD, 1)
    lpx, lpy = dx0 + 108, dt - 34
    c.put(c.curve([(dx1 + 2, dt), (dx1 + 4, dt - 30), (dx1 - 8, dt - 42), (lpx + 6, lpy - 2)], 2), IRON, 0)
    sh = c.poly([(lpx - 6, lpy + 5), (lpx - 2, lpy - 4), (lpx + 7, lpy - 4), (lpx + 9, lpy + 5)]); c.put(sh, GREEND, np.where(X < lpx, 1., -1.)); c.put(c.rect(lpx - 4, lpy + 6, lpx + 7, lpy + 6), WARM, 0)
    cone = c.poly([(lpx - 5, lpy + 7), (lpx + 8, lpy + 7), (lpx + 22, dt - 1), (lpx - 16, dt - 1)]); c.tint(cone, WARMRGB, .16); c.glow(lpx + 1, lpy + 8, (16, 9), WARMRGB, (.08, .14))
    # ---- 纸山
    hc = 150
    hm = lambda xx: 74. * np.clip(1 - ((xx - hc) / 100.) ** 2, 0, 1) ** .75
    r = np.random.default_rng(407); f = 0.; heap = np.zeros((H, W), bool)
    while f < 1.:
        df = float(r.uniform(.055, .10)); f2 = min(1., f + df); fm = (f + f2) / 2
        half = 100. * math.sqrt(max(0., 1 - fm ** (1 / .75))) * .92 + float(r.uniform(-3, 9)); half = max(30., half); cx_ = hc + float(r.uniform(-5, 5)) * (1 - fm)
        yb, yt = GB - 1 - round(74 * f), GB - round(74 * f2); hh = yb - yt + 1
        band = c.rrect(cx_ - half, yt, cx_ + half, yb, hh / 2.)
        mat = PAPER if r.uniform() < .78 else PAPERO
        c.put(band, mat, float(r.integers(-1, 1)) + 1. * (Y == yt) - 2. * (Y == yb) - 1. * (Y == yb - 1) * (hh > 4) - 1. * (X > cx_ + half - 5) - 1. * spots(X, Y, 17, 4, 440 + int(f * 100), .6))
        if hh >= 5:
            for j in range(1 if hh < 8 else 2):
                yy = yt + 2 + j * 3
                tx = band & (Y == yy) & (np.abs(X - cx_) < half - 6) & (cellrand(np.floor(X / 2), yy, 450) < .72) & (X.astype(int) % 7 != 0) & (wave(X, 31, 460 + yy) > -.35)
                c.put(tx, INKP, 1)
            if r.uniform() < .5: digits(c, int(cx_ - half + 5 + r.integers(0, 20)), yt + 1, int(r.integers(330, 600)), INKP, 0, on=band & (Y < yb - 1)) if hh >= 8 else None
        c.cast(band, 0, 1, 1., on=heap); heap |= band
        if r.uniform() < .55 and f > .05:                                        # 一头耷拉下来的折
            sg_ = 1 if r.uniform() < .5 else -1; ex = cx_ + sg_ * (half - 4); dl = int(r.integers(4, 9))
            fp = c.rrect(ex - 5, yb - 1, ex + 5, yb + dl, 3) & (Y < GB); c.put(fp, mat, np.where(X < ex - 3, 0., -1.) - 1. * (Y >= yb + dl - 1)); c.put(fp & (Y == yb + 2) & (X.astype(int) % 3 != 0), INKP, 1); heap |= fp
        f = f2
    for (P, w_) in (([(92, 178), (78, 190), (84, 206), (70, 221)], 5),):
        st = c.curve(P, w_) & (Y < GB); c.put(st, PAPER, np.where(shrink(st, 1), 0., -1.))
    c.cast(heap, 3, 1, 2., on=fl)
    # 从上面垂下来的那一段，落在山顶上
    cxf = lambda y: 150 + 2. * math.sin(y / 47.) + (y > 120) * (y - 120) * .05
    sm, marks = scroll(c, cxf, 64, 0, 152, 408, 0, -5, last=611)
    c.cast(sm, 0, 2, 1., on=heap)
    # 最后一页：从纸山里抽出来，搭在桌沿上，正面朝外
    rb = c.curve([(240, 212), (262, 196), (284, 172), (dx0 + 4, dt - 2), (dx0 + 20, dt - 1)], 3); c.put(rb, PAPER, np.where(edge(rb, 0, 1), -2., 0.))
    pgx0, pgx1 = dx0 + 8, dx0 + 72
    page = c.rect(pgx0, dt - 1, pgx1, dt + 50)
    c.put(page, PAPER, np.where(X == pgx0, 1., 0.) - 1. * (X >= pgx1 - 1) + 1. * (Y <= dt + 1) - 1. * ((Y >= dt + 5) & (Y <= dt + 5)) - 1. * spots(X, Y, 13, 11, 409, .64))
    c.cast(page, 2, 2, 2., on=body)
    digits(c, pgx0 + 3, dt + 9, 612, INKP, -1); scribble(c, pgx0 + 17, dt + 10, 44, 2, INKP, 411, gap=3, on=page); scribble(c, pgx0 + 5, dt + 16, 54, 2, INKP, 412, gap=3, on=page)
    text(c, pgx0 + 3, dt + 24, '签字', INKP, -1, on=page)
    c.put(c.rect(pgx0 + 27, dt + 35, pgx1 - 5, dt + 35), INKP, 0)                 # 签字栏：空的
    c.put(c.pts([(pgx0 + 28 + i, dt + 29 + i) for i in range(4)] + [(pgx0 + 31 - i, dt + 29 + i) for i in range(4)]), INKP, 0)
    for i, yy in enumerate((dt + 27, dt + 32, dt + 38)):                          # 「签这里」的小旗，贴了三张
        tb = c.rect(pgx1 + 1, yy, pgx1 + 7, yy + 3); c.put(tb, (YEL, PINK, YEL)[i], np.where(Y == yy, 2., 0.)); c.put(c.pts([(pgx1 + 2, yy + 1), (pgx1 + 3, yy + 1), (pgx1 + 4, yy + 1), (pgx1 + 3, yy + 2)]), REDI, -1)
    c.put(page & (Y >= dt + 45) & (((X - pgx0).astype(int) + (Y - dt).astype(int)) % 6 < 3) & (Y >= dt + 48 - ((X - pgx0).astype(int) % 6 < 3) * 2), PAPER, -2)
    wt = c.rect(pgx0 + 22, dt - 6, pgx0 + 36, dt - 1); c.put(wt, IRON, cylk(X, pgx0 + 22, 15) + 1.); c.put(c.rect(pgx0 + 22, dt - 5, pgx0 + 36, dt - 3), BLUE, cylk(X, pgx0 + 22, 15) - 1.)        # 压纸的鱼罐头
    main = c.render()
    keep = np.where(emis_mask(c), 0., np.where(paperish(c), .6, 1.))
    return shade(over(back, main), [(lpx, lpy + 10, 130, .40), (441, 44, 50, .12)], base=.40, keep=keep)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); (OUT / '_preview').mkdir(exist_ok=True)
    which = sys.argv[1:] or ['top', 'mid', 'bottom']
    B = {'top': build_top, 'mid': build_mid, 'bottom': build_bottom}
    for n in which:
        if n not in B: continue
        im = B[n](); save(im, OUT / '_preview' / f'{n}_带占位人物.png'); save(im, OUT / '_preview' / f'{n}_带占位人物_3倍.png', 3)
        save(B[n](people=False), OUT / f'{n}.png')
        for i, x in enumerate(range(0, 480, 160)): Image.fromarray(im).crop((x, 0, x + 160, 270)).resize((960, 1620), Image.NEAREST).save(f'/tmp/ht_{n}_{i}.png')
