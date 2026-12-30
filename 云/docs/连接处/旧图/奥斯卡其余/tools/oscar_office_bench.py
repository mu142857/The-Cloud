"""见习律师事务所的桌面近景：从上往下看灯底下那一块桌子。
长纸带是卡费，小票撕下来的一截一截贴在它底下。所有东西都按正灯底下画，暗的部分最后由 pool 整屏盖一层，
所以纸带滚过去、小票飞过去，光一直留在原地。尺寸在最上面，游戏和离线图都从 office.json 读。"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

from oscar_office_kit import IDX, K, form, rng

ROOT = Path(__file__).resolve().parents[2]
FONT = ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), 14)
W, H = 480, 270
UNIT = 16                      # 一截「99」多宽
FEE, SAVE, TIMES = 9999, 99, 99
LONG = UNIT * FEE // SAVE       # 纸带多长：101 截
TAPE_H, STUB_H = 30, 22
FACE_LIT = np.array([.60, .82, .52, .34, .22])


class Flat:
    """桌面近景的灯：正上方照下来，只看朝向。"""

    def __init__(s, w, h, k=1.0): s.f = np.ones((5, h, w)) * FACE_LIT[:, None, None] * k; s.shadow = np.ones((h, w))


def paint(k, lit=1.0): return k.color(Flat(k.w, k.h, lit), amb=np.full((k.h, k.w), .5))


def net(w, h, cx, cy, amp, seed):
    """抖过的三角网上一档一档的明暗，大小随便给。"""
    r = np.random.default_rng(seed); gx, gy = w // cx + 3, h // cy + 3; v = r.uniform(-amp, amp, (gy, gx)); y, x = np.mgrid[:h, :w].astype(float)
    x += 2.2 * np.sin(y / 5 + seed); i, j = (y // cy).astype(int), np.clip(x // cx, 0, gx - 2).astype(int); u, q = x / cx - j, y / cy - i
    a, b, c, d = v[i, j], v[i, j + 1], v[i + 1, j], v[i + 1, j + 1]; return np.where(u + q < 1, a + (b - a) * u + (c - a) * q, d + (c - d) * (1 - u) + (b - d) * (1 - q))


def cast(a, dx, dy):
    """影子：整块挪开几格，出了边就没了。"""
    o = np.zeros_like(a); h, w = a.shape; o[max(0, dy):h, max(0, dx):w] = a[:h - max(0, dy), :w - max(0, dx)]; return o & ~a


def text(k, s, x, y, m="ink", l=0.0, take=.35):
    im = Image.new("1", (k.w, k.h)); ImageDraw.Draw(im).text((x, y), s, font=FONT, fill=1); k.put(np.array(im), m, l, "F", take)


# ---------------------------------------------------------------- 桌面

def table():
    """三块拼起来的旧桌板，漆磨没了，留着杯子印、墨水、改刀划的印子。"""
    k = K(W, H); r = rng(1201); y = 0
    for n, h in enumerate((61, 74, 69, 66)):
        k.rect(0, y, W, y + h, "wood", 0)
        z = np.zeros((H, W)); z[y:y + h] = net(W, h, 83, 17, .5, 1210 + n) - 1.6 + (.1, -.15, .12, -.1)[n]; k.l[y:y + h] = z[y:y + h]
        for _ in range(15):                                                            # 木纹：长长的，绕着节疤弯过去
            y0 = y + r.integers(4, h - 4); x0 = r.integers(-60, W); L = r.integers(60, 260); xs = np.arange(max(0, x0), min(W, x0 + L))
            if len(xs) < 9: continue
            ys = y0 + 2.4 * np.sin(xs / (31 + 9 * n) + y0) + 1.2 * np.sin(xs / 13 + n); a = np.zeros((H, W), bool); a[np.clip(ys.astype(int), y + 1, y + h - 2), xs] = True; k.shade(a, -.62 if _ % 3 else .5)
        k.rect(0, y + h - 1, W, y + h, "dark", .6, "F", .4); k.dim(0, y + h, W, y + h + 1, .9); y += h
    for cx, cy, q in ((397, 34, 13), (72, 118, 11), (300, 236, 14)):                    # 杯子印：缺一截的一圈
        yy, xx = np.mgrid[:H, :W]; d = np.hypot(xx - cx, (yy - cy) * 1.05); g = np.degrees(np.arctan2(yy - cy, xx - cx)); k.shade((abs(d - q) < 1.1) & ((g < 40) | (g > 96)), -.95); k.shade((abs(d - q + 2) < .8) & (g < -20), .4)
    k.shade(k.blob([(20, 220), (34, 214), (44, 222), (40, 236), (27, 240), (16, 232)]), -1.7); k.shade(k.blob([(47, 238), (52, 236), (53, 242), (48, 244)]), -1.5)
    for p in ([(326, 14), (371, 22)], [(330, 19), (360, 24)], [(118, 250), (166, 244)], [(212, 60), (223, 64)]): k.line(p, "wood", .9, 1, "T"); k.shade(np.roll(k.path(p), 1, 0), -1.1)
    return k


def pool():
    """灯照不到的地方盖上去的一层：一圈一圈往外暗，边是折线。"""
    y, x = np.mgrid[:H, :W].astype(float); w = net(W, H, 41, 33, 1.0, 1300); d = np.hypot((x - 240) / 232, (y - 112) / 142) + w * .07
    a = np.zeros((H, W)); C = np.zeros((H, W, 3))
    for t, v in ((.70, .16), (.86, .34), (1.02, .52), (1.18, .67), (1.34, .78), (1.52, .86)): a[d > t] = v
    C[:] = (7, 13, 15); return np.dstack([C, a * 255]).astype(np.uint8)


# ---------------------------------------------------------------- 纸带

def tape(seed=1400, bar="rust", w=LONG):
    """热敏纸长条，下沿一道实心的红：红有多长，钱就有多少。纸自己拱起来几处，两头毛。"""
    k = K(w, TAPE_H + 4); n = net(w, TAPE_H + 4, 57, 40, .5, seed); xs = np.arange(w); wave = 1.1 * np.sin(xs / 37 + seed) + .7 * np.sin(xs / 91)
    k.rect(0, 0, w, TAPE_H, "paper", 0); k.l[:] = n * .7 + np.round(wave)[None] * .28 - .1
    k.rect(0, 0, w, 1, "paper", 1.1, "T"); k.rect(0, TAPE_H - 1, w, TAPE_H, "paper", -1.3)
    k.rect(0, TAPE_H - 9, w, TAPE_H - 1, bar, 0, "F", .8); k.l[TAPE_H - 9:TAPE_H - 1] = net(w, 8, 29, 9, .55, seed + 1) + .9
    k.rect(0, TAPE_H - 9, w, TAPE_H - 8, bar, 1.7, "T"); r = rng(seed)
    for _ in range(w // 46):                                                              # 印得不匀：细长的几道淡印
        x = r.integers(4, w - 30); k.dim(x, TAPE_H - 7 + r.integers(0, 5), x + r.integers(8, 26), TAPE_H - 6 + r.integers(0, 5), .8, bar)
    for x in range(118, w - 60, 173): k.line([(x, 0), (x + 3, TAPE_H - 1)], "paper", .9); k.shade(k.path([(x + 1, 0), (x + 4, TAPE_H - 1)]) & (k.m == IDX["paper"]), -.9)     # 折过的地方
    for y in range(TAPE_H):                                                                # 两头撕口
        q = [2, 1, 0, 1, 3, 2, 1, 0, 0, 2, 3, 2][y % 12]; k.m[y, :q] = 0; k.m[y, w - 1 - (q + 1) % 3:] = 0
    k.rect(3, TAPE_H, w - 1, TAPE_H + 3, "ink", -1, "F", 0); return k


def tape_image(k):
    a = paint(k); s = k.m == IDX["ink"]; s[:TAPE_H] = False; a[s] = (6, 9, 10, 110); return a


def roll(turn=0.0, big=1.0):
    """还没拉开的那一卷，竖着看是一截圆筒，口上看得见一圈一圈。"""
    r = 7 + 8 * big; w = int(r * 2 + 4); k = K(40, TAPE_H + 10); x0 = 20 - r
    a = k.box(x0, 1, x0 + 2 * r, TAPE_H); k.put(a, "paper", 0); y, x = np.mgrid[:k.h, :k.w]; u = (x + .5 - x0) / (2 * r)
    k.l[a] = np.select([u < .14, u < .34, u < .62, u < .84], [-.4, .9, .3, -1.0], -2.2)[a]; k.n[a] = np.where(u < .4, 1, np.where(u < .7, 0, 3))[a]
    k.rect(x0, TAPE_H - 9, x0 + 2 * r, TAPE_H - 1, "rust", 0); b = k.m == IDX["rust"]; k.l[b] = np.select([u < .14, u < .34, u < .62, u < .84], [0, 1.6, .9, -.2], -1.4)[b]
    for i in range(3):
        q = (turn + i / 3) % 1.0; xx = x0 + r - math.cos(q * math.pi) * r; k.shade(k.box(xx, 2, xx + 1, TAPE_H - 1) & a, -.8 if i else 1.0)
    k.rect(x0, 0, x0 + 2 * r, 2, "paper", 1.4, "T"); o = np.zeros((k.h, k.w), bool); o[3:TAPE_H + 6, int(x0) + 3:int(x0 + 2 * r) + 5] = True; o &= k.m == 0; k.put(o, "ink", -1, "F", 0)
    im = paint(k); im[o] = (6, 9, 10, 120); return im


def stub(v=0, w=UNIT, h=STUB_H):
    """小票底下那一截「99」。上沿一道绿，正好顶住纸带的红。四种撕口。"""
    k = K(w, h); k.rect(0, 0, w, h, "paper", (.5, .2, .65, .35)[v]); r = rng(1500 + v)
    k.rect(0, 0, w, 6, "moss", 1.6 + (v % 2) * .3, "F", 1.0); k.rect(0, 0, w, 1, "moss", 2.6, "T"); k.dim(int(r.integers(1, 6)), 3, int(r.integers(9, 15)), 4, .7, "moss")
    k.rect(w - 1, 0, w, h, "paper", -.9, "F", .8); k.dim(w - 1, 0, w, 6, -.6, "moss"); k.rect(0, 6, 1, h, "paper", 1.1, "L")
    k.shade(k.area([(w - 6, h), (w, h - 7), (w, h)]), -.7); text(k, "99", 1, 6, "moss", -1.2)
    for x in range(w): k.m[h - (0, 1, 2, 1, 0, 0, 1, 1, 2, 3, 2, 1, 0, 1, 1, 0)[(x + v * 5) % 16]:, x] = 0
    return k


def bottle(k, x, y, s=1.0):
    """一瓶洗澡水：矮胖瓶子，软木塞，肚子上贴一张标。"""
    a = k.blob([(x - 5, y), (x - 6, y - 8), (x - 3, y - 12), (x + 3, y - 12), (x + 6, y - 8), (x + 5, y)], 4); form(k, a, "glass", .4, top=.1, low=.9); k.rect(x - 2, y - 16, x + 2, y - 12, "glass", .6); k.rect(x - 2, y - 18, x + 2, y - 15, "wood", 1.2); k.rect(x - 4, y - 8, x + 4, y - 3, "paper", .3, "F", .8); k.line([(x - 2, y - 6), (x + 2, y - 6)], "rust", .4); k.line([(x - 4, y - 10), (x - 4, y - 3)], "glass", 2.6)


RECEIPT = (46, 72)             # 一张小票多大（带着底下那截）


def receipt(torn=False, seed=0):
    """洗澡水小票：一瓶画、原价、折后价，右下角是能撕的那一截。"""
    w, h = RECEIPT; k = K(w, h); k.rect(0, 0, w, h, "paper", 0); k.l[:] = net(w, h, 19, 23, .45, 1600 + seed) + .3
    k.rect(0, 0, 1, h, "paper", 1.2, "L"); k.rect(w - 1, 0, w, h, "paper", -1.2, "R"); bottle(k, 11, 25)
    text(k, "9,900", 7, 27, "slate", -1.2); k.line([(6, 35), (39, 33)], "rust", 1.2); text(k, "9,801", 7, 38, "ink", .6)
    for x in range(w): k.m[:(1, 0, 0, 1, 2, 1, 0, 1, 1, 2)[(x + seed * 3) % 10], x] = 0
    y0 = h - STUB_H + 2; k.line([(0, y0 - 1), (w - 1, y0 - 1)], "paper", -1.0); s = stub(0)
    for q in ("m", "l", "n", "take"):
        getattr(k, q)[y0:h, w - UNIT:w] = getattr(s, q)[:h - y0]
    if torn:
        for x in range(w - UNIT - 1, w): k.m[y0 - (0, 1, 2, 1, 0, 1, 2, 3, 2, 1, 1, 0, 1, 2, 1, 0, 0)[x - (w - UNIT - 1)]:, x] = 0
    k.line([(4, h - 8), (24, h - 9)], "slate", -.4); k.line([(4, h - 13), (20, h - 13)], "slate", -.2)
    for x in range(w - UNIT): k.m[h - (0, 0, 1, 2, 1, 0, 1)[(x + seed) % 7]:, x] = 0
    return k


def stack(n):
    """那一叠：n 是还剩几成（0..1）。最上头那张单独画（receipt），这里只画底下垫着的，和它们在桌上的影子。"""
    w, h = RECEIPT[0] + 26, RECEIPT[1] + 26; k = K(w, h); r = rng(1700); m = int(round(n * 15)); sh = np.zeros((h, w), bool)
    for i in range(m):
        dx, dy = r.integers(-5, 6), r.integers(-3, 4); x, y = 13 + dx + (m - i) * .35, 10 + dy + (m - i) * .5; q = r.uniform(-.07, .07); c, s = math.cos(q), math.sin(q)
        P = lambda u, v: (x + u * c - v * s, y + u * s + v * c); a = k.area([P(0, 0), P(RECEIPT[0], 0), P(RECEIPT[0], RECEIPT[1] - 2), P(0, RECEIPT[1] - 2)]); k.shade(np.roll(np.roll(a, 2, 0), 1, 1) & ~a, -1.1); k.put(a, "paper", (-.6, .1, -.3)[i % 3], "F", .9); k.shade(a & ~np.roll(a, -1, 0), -1.2); k.shade(a & ~np.roll(a, 1, 1), .8); k.shade(k.path([P(RECEIPT[0] - 14, RECEIPT[1] - 8), P(RECEIPT[0] - 3, RECEIPT[1] - 8)]) & a, -1.4)
    im = paint(k); a = k.m > 0; s = cast(a, 4, 4) | cast(a, 2, 2); im[s] = (6, 9, 10, 120); return im


def scraps(n):
    """撕剩下的小票：缺了一角的长方纸，扔得横七竖八，有几张对折着翘起来。"""
    k = K(104, 78); r = rng(1753)
    for i in range(n):
        cx, cy = 50 + r.normal(0, 13), 38 + r.normal(0, 6); q = r.uniform(-1.5, 1.5); c, s = math.cos(q), math.sin(q); w, h = 13, 20
        P = lambda u, v: (cx + u * c - v * s, cy + u * s + v * c); a = k.area([P(-w, -h), P(w, -h), P(w, h * .45), P(w * .7, h * .5), P(w * .4, h * .42), P(w * .3, h), P(-w, h)]); k.shade(cast(a, 2, 2), -1.3)
        k.put(a, "paper", (-.5, .1, -.2)[i % 3], "F", .9); k.shade(k.area([P(-w, h * .1), P(w, -h * .3), P(w, h), P(-w, h)]) & a, (-.7, .5)[i % 2]); k.shade(k.path([P(-w, h * .1), P(w, -h * .3)]) & a, 1.0); k.shade(k.path([P(w, -h), P(w, h * .4)]) & a, -.9)
        k.shade(k.path([P(-w * .6, -h * .5), P(w * .5, -h * .5)]) & a, -1.6); k.shade(k.path([P(-w * .6, -h * .3), P(w * .2, -h * .3)]) & a, -1.6)
        if i % 4 == 2: f = k.area([P(-w, -h), P(-w * .1, -h), P(-w, -h * .3)]); k.put(f & a, "paper", 1.1, "T")
    im = paint(k); a = k.m > 0; im[cast(a, 3, 3)] = (6, 9, 10, 110); return im


# ---------------------------------------------------------------- 会员卡、条款、续卡条

CARD = (124, 80)


def card(back=False):
    """金色会员卡。正面一只浴缸的压纹和一条小屏，字由游戏写上去；背面 99 个格子，全打穿了。"""
    w, h = CARD; k = K(w, h); y, x = np.mgrid[:h, :w]; r = 6; c = (np.clip(x, r, w - 1 - r) - x) ** 2 + (np.clip(y, r, h - 1 - r) - y) ** 2 <= r * r
    k.put(c, "card", 0); k.l[c] = (net(w, h, 31, 27, .6, 1800 + back) - .3 + .8 * ((x + y * .7 > 62) & (x + y * .7 < 84)))[c]
    k.shade(c & ~np.roll(c, 1, 0), 1.6); k.shade(c & ~np.roll(c, 1, 1), .9); k.shade(c & ~np.roll(c, -1, 0), -1.9); k.shade(c & ~np.roll(c, -1, 1), -1.4)
    if not back:
        k.rect(8, 38, w - 8, h - 8, "ink", .4, "F", .1); k.rect(8, 38, w - 8, 39, "card", -2.4); k.rect(8, h - 8, w - 8, h - 7, "card", 1.3)          # 小屏
        k.l[39:h - 8, 9:w - 9] += net(w - 18, h - 47, 23, 13, .5, 1810)
        tub = k.blob([(12, 19), (46, 19), (43, 29), (37, 32), (20, 32), (14, 28)]); k.shade(tub, -.9); k.shade(tub & ~np.roll(tub, 1, 0), -1.0); k.shade(np.roll(tub, 1, 0) & ~tub, 1.4); k.line([(10, 18), (48, 18)], "card", 1.6); k.line([(10, 19), (48, 19)], "card", -1.8)
        for p in ([(18, 33), (16, 35)], [(39, 33), (41, 35)], [(44, 17), (44, 11), (39, 11), (39, 13)]): k.line(p, "card", -1.9)
        for cx, cy, q in ((22, 14, 3), (28, 11, 2.2), (33, 14, 2.6)): d = k.disc(cx, cy, q); k.shade(d, .9); k.shade(d & ~np.roll(np.roll(d, 1, 0), 1, 1), .8)
    else:
        for i in range(99):
            cx, cy = 15 + (i % 11) * 9.4, 10 + (i // 11) * 7.6; d = k.disc(cx, cy, 2.7); k.put(d, "dark", -.6, "F", .1); k.shade(np.roll(d, 1, 0) & ~d & c, 1.3); k.shade(np.roll(d, -1, 0) & ~d & c, -.8)
    return k


def card_turn():
    """翻面：六格，横着压窄再放开。"""
    out = []; f, b = paint(card()), paint(card(True))
    for a, q in ((f, 1), (f, .72), (f, .28), (b, .28), (b, .72), (b, 1)):
        w = int(CARD[0] * q); im = np.zeros_like(a); s = a[:, np.clip((np.arange(w) / q).astype(int), 0, CARD[0] - 1)].copy(); s[..., :3] = np.clip(s[..., :3] * (1.12 if q == .28 else 1.04 if q < 1 else 1), 0, 255); x0 = (CARD[0] - w) // 2; im[:, x0:x0 + w] = s; out.append(im)
    return out


TERMS = (134, 116)
TERM_ROWS = (44, 78)           # 两行真话在纸上哪儿


def terms():
    """说明条款：一整页小字，全是一道一道灰的。真起作用的两行字由游戏写。"""
    w, h = TERMS; k = K(w, h); k.rect(0, 0, w, h, "paper", 0); k.l[:] = net(w, h, 37, 31, .5, 1900) - .1; k.rect(0, 0, w, 1, "paper", 1.3, "T"); k.rect(0, 0, 1, h, "paper", 1, "L"); k.rect(w - 1, 0, w, h, "paper", -1.3, "R"); k.rect(0, h - 1, w, h, "paper", -1.4)
    r = rng(1910)
    for y in list(range(25, 41, 5)) + list(range(64, 76, 5)) + list(range(98, 111, 5)):
        q = w - 10 - (int(r.integers(18, 70)) if y in (40, 74, 108) else int(r.integers(0, 5)))
        k.rect(9, y, q, y + 2, "slate", 0, "F", .8); k.l[y:y + 2, 9:q] += np.repeat(np.clip(r.normal(0, .5, (q - 9) // 19 + 1), -.5, .5), 19)[:q - 9]
    k.poly([(w - 15, 0), (w, 0), (w, 15)], "paper", -1.6); k.poly([(w - 15, 0), (w - 13, 13), (w, 15)], "paper", .9); k.line([(w - 15, 0), (w - 13, 13)], "paper", 1.6)
    z = np.zeros((h, w), bool); yy, xx = np.mgrid[:h, :w]; z[(xx - yy) > w - 15] = True; k.m[z] = 0
    k.line([(0, 58), (w - 1, 60)], "paper", .7); k.shade(k.path([(0, 59), (w - 1, 61)]), -.6); return k


COUPON = (96, 26)


def coupon():
    """「立即续卡」：卷了一大半的小纸条，露着头，右边还是一小卷。"""
    w, h = COUPON; k = K(w, h); k.rect(0, 2, w - 12, h - 2, "card", 0); k.l[:] = net(w, h, 23, 17, .5, 1950) + .1; k.rect(0, 2, w - 12, 3, "card", 1.5, "T"); k.rect(0, h - 3, w - 12, h - 2, "card", -1.5); k.poly([(0, 2), (5, h // 2), (0, h - 2)], "card", 0)
    y, x = np.mgrid[:h, :w]; k.m[(x < 5 - abs(y - h / 2) * .42)] = 0
    a = k.box(w - 18, 0, w, h); u = (x - (w - 18)) / 18; k.put(a, "card", 0); k.l[a] = np.select([u < .15, u < .4, u < .7], [-1.4, 1.4, .3], -1.6)[a]; k.rect(w - 18, 0, w, 2, "card", 1.9, "T"); return k


# ---------------------------------------------------------------- 两张单子

BILL, WAGE = (150, 142), (92, 58)


def slip(size, seed, m="paper", stampat=None):
    w, h = size; k = K(w, h); k.rect(0, 0, w, h, m, 0); k.l[:] = net(w, h, 41, 29, .5, seed) + .1
    k.rect(0, 0, w, 1, m, 1.3, "T"); k.rect(0, 0, 1, h, m, 1.0, "L"); k.rect(w - 1, 0, w, h, m, -1.3, "R"); k.rect(0, h - 1, w, h, m, -1.4)
    for x in range(w): k.m[:(0, 1, 1, 2, 1, 0, 0, 1, 2, 2, 1)[(x + seed) % 11], x] = 0
    if stampat:
        cx, cy, q = stampat; d = np.hypot(*np.mgrid[-cy:h - cy, -cx:w - cx]); k.shade((abs(d - q) < 1.6) | (abs(d - q + 5) < .7), 0); a = (abs(d - q) < 1.4) | (abs(d - q + 4) < .6); k.put(a & (k.m > 0), "rust", 1.1, "F", .75)
        for i in range(5): t = math.tau * i / 5 - math.pi / 2; k.put(k.area([(cx, cy), (cx + (q - 7) * math.cos(t), cy + (q - 7) * math.sin(t)), (cx + 4 * math.cos(t + .63), cy + 4 * math.sin(t + .63))]), "rust", 1.1, "F", .75); k.put(k.area([(cx, cy), (cx + (q - 7) * math.cos(t), cy + (q - 7) * math.sin(t)), (cx + 4 * math.cos(t - .63), cy + 4 * math.sin(t - .63))]), "rust", .7, "F", .75)
    return k


def bill():
    """缴费单：长长一张，一格一格的收费项，全是小字。最下面一行大的由游戏写。"""
    k = slip(BILL, 2000, stampat=(119, 34, 17)); w, h = BILL; r = rng(2010)
    k.rect(8, 27, 92, 29, "slate", .2, "F", .8)
    for i, y in enumerate(range(36, 100, 7)): q = int(r.integers(28, 62)); k.rect(9, y, 9 + q, y + 2, "slate", r.uniform(-.2, .3), "F", .8); a = int(r.integers(10, 24)); k.rect(w - 11 - a, y + (16 if y < 54 else 0) * 0, w - 11, y + 2, "slate", 0, "F", .8) if y > 54 else None
    k.rect(8, h - 36, w - 8, h - 34, "ink", .8, "F", .5); return k


def wage():
    """工资条：窄窄一条，一行抬头一行数。左边打过孔。"""
    k = slip(WAGE, 2100, "manila"); w, h = WAGE; k.rect(8, 27, w - 8, 28, "slate", -.4, "F", .8)
    for y in (13, 43): d = k.disc(4.5, y, 2.3); k.m[d] = 0
    return k


# ---------------------------------------------------------------- 手和嘴

HAND = (104, 232)


def hand(pinch=False):
    """主角的手：绿袖子从桌子下沿伸上来，红袖口，白手套。捏着纸或者摊开按着。指尖在 (20, 10)。"""
    k = K(*HAND); sl = k.blob([(31, 52), (52, 44), (64, 62), (73, 92), (83, 138), (96, 188), (106, 236), (60, 236), (54, 186), (44, 128), (38, 84), (31, 62)]); form(k, sl, "moss", -.1, .9, left=.26, right=.72, top=.05, low=1.1)
    for p, l in (([(43, 52), (52, 80), (60, 124), (74, 180), (84, 234)], -1.4), ([(45, 51), (55, 79), (64, 124), (78, 180), (88, 234)], .9), ([(44, 104), (58, 122), (76, 128)], -1.0), ([(45, 107), (59, 125), (77, 131)], .7), ([(55, 172), (68, 186), (92, 184)], -.9), ([(37, 60), (45, 73)], -1.1), ([(58, 66), (50, 76)], -1.0)): k.shade(k.path(p) & sl, l)
    cf = k.blob([(27, 49), (48, 38), (56, 46), (55, 53), (36, 63), (28, 57)]); form(k, cf, "rust", .5, .9, top=.2, low=.85); k.shade(k.path([(32, 52), (51, 43)]) & cf, 1.0)
    g = K(*HAND)
    if pinch: F = [((41, 36), (34, 22), (23, 12), 6.4, 4.6), ((37, 44), (23, 36), (17, 20), 6.2, 4.6), ((44, 34), (43, 22), (33, 18), 6.0, 4.8), ((47, 36), (50, 27), (43, 23), 5.6, 4.6)]
    else: F = [((35, 38), (27, 26), (20, 12), 6.2, 4.7), ((40, 35), (36, 21), (33, 8), 6.4, 4.8), ((46, 35), (47, 23), (47, 12), 6.0, 4.6), ((35, 45), (22, 42), (13, 34), 6.0, 4.6)]
    pm = g.blob([(27, 47), (29, 35), (38, 28), (50, 30), (54, 40), (49, 50), (36, 55)]); form(g, pm, "paper", .2, .95, top=.2, low=.9)
    for a, b, c, r0, r1 in (F if not pinch else [F[3], F[2], F[1], F[0]]): z = g.tube([a, b, c], r0, r1); g.shade(np.roll(np.roll(z, 1, 0), 1, 1) & ~z & (g.m > 0), -1.5); form(g, z, "paper", .5, 1.0, left=.4, right=.72, top=.1, low=.95)
    for p in ([(40, 40), (44, 47)], [(36, 42), (39, 50)], [(45, 39), (48, 45)]): g.shade(g.path(p) & pm, -1.2)
    k.over(g); return k


WING = (300, 104)


def wing():
    """客户的翅膀从右边伸进来放东西：袖口、三根宽飞羽。羽尖在 (6, 36)。"""
    k = K(*WING); a = k.blob([(62, 20), (96, 12), (156, 7), (232, 12), (304, 20), (304, 100), (228, 84), (156, 73), (100, 62), (64, 52)]); form(k, a, "coat", .3, .95, left=.2, right=.95, top=.3, low=.8); k.l[a] += net(*WING, 29, 21, .5, 2200)[a]
    for q, l in (([(74, 30), (110, 34), (164, 30), (238, 40), (299, 42)], -1.3), ([(74, 31), (110, 35), (164, 31), (238, 41), (299, 43)], .8), ([(84, 48), (118, 50), (160, 60)], -1.1), ([(166, 12), (176, 34), (170, 68)], -1.0), ([(169, 12), (179, 34), (173, 68)], .7), ([(236, 18), (250, 52), (240, 82)], -.9)): k.shade(k.path(q) & a, l)
    c = k.area([(56, 18), (68, 15), (70, 56), (58, 54)]); k.put(c, "plum", .6, "F", .9); k.shade(k.path([(57, 19), (59, 53)]) & c, 1.4); k.shade(k.path([(67, 16), (69, 55)]), -1.4)
    for q, l in (([(60, 44), (40, 56), (16, 58), (14, 53), (36, 44), (58, 34)], -.2), ([(60, 27), (34, 20), (18, 14), (16, 18), (32, 30), (58, 38)], .2), ([(62, 24), (34, 27), (6, 33), (5, 38), (32, 44), (62, 46)], .8)):
        z = k.blob(q, 4); k.shade(cast(z, 1, 2) & (k.m > 0), -1.4); form(k, z, "feather", l - .6, .85, left=.1, right=.95, top=.3, low=.75); k.shade(k.path([(q[0][0], (q[0][1] + q[5][1]) / 2), (q[2][0] + 3, (q[2][1] + q[3][1]) / 2)]) & z, -1.5)
    return k


BEAK = (236, 176)


def beak(open_=0.0, fill=.12, suck=0.0, dy=0):
    """客户的嘴从右边探进画面。上喙一根长刀，底下的喉囊瘪着、鼓起来。嘴缝在 (12, 64)，纸带就从那儿吸进去。"""
    w, h = BEAK; k = K(w, h); y0 = 64
    # 喉囊
    bell = lambda u: math.sin(math.pi * min(1, max(0, u)) ** .7) ** .85; N = 13; top = [(22 + i / (N - 1) * 214, y0 + 5 + open_ * (1 - i / (N - 1)) * .95 + i * .9) for i in range(N)]
    low = [(x, y + 5 + bell(i / (N - 1) * .93) * 84 * fill + (3 * math.sin(i * 1.9) if fill < .3 else 0)) for i, (x, y) in enumerate(top)]
    a = k.blob(top + low[::-1], 4); form(k, a, "pouch", 0, .95, left=.40, right=.86, top=.06, low=.80); k.l[a] += (net(w, h, 33, 25, .5, 2300))[a]
    if fill > .7:
        for i, (cx, cy, rx, ry, l) in enumerate(((112, y0 + 42, 46, 17, .7), (104, y0 + 37, 26, 8, .8))): k.shade(k.disc(cx, cy, rx * fill, ry * fill) & a, l)
        for i in range(2, 11, 2): z = k.path([top[i], ((top[i][0] + low[i][0]) / 2 - 7, (top[i][1] + low[i][1]) / 2), low[i]]); k.shade(z & a, -.8); k.shade(np.roll(z, 1, 1) & a, .5)
    else:
        for i in range(2, 12): z = k.path([top[i], (low[i][0] - 5, low[i][1])], 1); k.shade(z & a, -1.3); k.shade(np.roll(z, 1, 1) & a, .7)
    # 嘴里
    if open_ > 4: k.poly([(20, y0 + 2), (236, y0 - 8), (236, y0 + 18), (24, y0 + 6 + open_ * .95)], "dark", -.8, "F", .1); k.poly([(60, y0 + 6), (236, y0 + 3), (236, y0 + 14), (70, y0 + 8 + open_ * .7)], "pouch", -2.6, "F", .25)
    j = k.area([(19, y0 + 3 + open_ * .95), (26, y0 + 2 + open_ * .95), (236, y0 + 11), (236, y0 + 17), (26, y0 + 9 + open_ * .95), (20, y0 + 8 + open_ * .95)]); k.put(j, "beak", -1.1, "F", .9); k.shade(j & ~np.roll(j, 1, 0), 1.5)
    # 上喙：背上亮，中间一道脊，尖上往下勾的钩子
    b = k.area([(10, y0 - 9), (22, y0 - 14), (70, y0 - 20), (150, y0 - 32), (236, y0 - 45), (236, y0 + 5), (150, y0 + 1), (70, y0 + 2), (26, y0 + 3), (21, y0 + 13), (13, y0 + 16), (8, y0 + 6)]); k.put(b, "beak", 0, "F", .95); k.l[b] += net(w, h, 43, 19, .45, 2310)[b]
    k.shade(k.area([(10, y0 - 9), (22, y0 - 14), (70, y0 - 20), (150, y0 - 32), (236, y0 - 45), (236, y0 - 30), (150, y0 - 20), (70, y0 - 12), (24, y0 - 6), (12, y0 - 2)]) & b, 1.2); k.shade(k.area([(26, y0 - 1), (70, y0 - 3), (150, y0 - 6), (236, y0 - 4), (236, y0 + 6), (150, y0 + 2), (26, y0 + 4)]) & b, -1.3)
    k.line([(24, y0 - 5), (70, y0 - 11), (150, y0 - 19), (236, y0 - 29)], "beak", -1.0); k.line([(24, y0 - 6), (70, y0 - 12), (150, y0 - 20), (236, y0 - 30)], "beak", 1.4)
    k.shade(k.area([(16, y0 - 6), (22, y0 + 3), (20, y0 + 14), (13, y0 + 17), (12, y0 + 6)]) & b, -1.1); k.line([(9, y0 + 5), (10, y0 - 8), (22, y0 - 13)], "beak", 1.9); k.shade(k.area([(9, y0 + 6), (14, y0 + 4), (17, y0 + 15), (12, y0 + 16)]) & b, .9); k.line([(176, y0 - 27), (190, y0 - 26)], "ink", .6, 2)
    return k
