"""给主角换上公用律师袍：拿现有的帧换一层，不重画、不碰原图。写进 art/oscar/robe/。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_robe.py [B|C]
robe.png 和 planets/art/hero/hero.png 同一个排法（80×76 一格，上头多四行）。它第一行就是走路那 15 格，所以站着走路也用它，不另出一张：hero_small.png 那种 72 行的格子放不下帽尖。
做法：按色阶认出哪些格是大衣、帽子、皮肤、手套；大衣换成袍子的布，腰带抹平，下摆往下接一截、张开，袖口放宽；兜帽按帽子在哪儿对位再盖上去。
兜帽两种：C 戴上，摘了礼帽，脸缩在兜帽里；B 放下来，堆在脖子后头，礼帽照戴。
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import oscar_office_kit as kit

P = Path(__file__).resolve().parents[1]; ROOT = P.parent; OUT = P / "art/oscar/robe"
RAMP = {m[1]: [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in m[2].split()] for m in re.finditer(r"'(\w+)': hx\('([^']+)'\)", (ROOT / "tools/hero_art.py").read_text())}
NAME = [n for n in ("skin", "coat", "hat", "band", "glove", "brass", "heart", "paper", "eye", "iris", "ink", "line")]; COL = np.array([c for n in NAME for c in RAMP[n]], float); WHO = np.array([i for i, n in enumerate(NAME) for _ in RAMP[n]]); LEV = np.array([j for n in NAME for j in range(len(RAMP[n]))])
ROBE = np.array([(20, 21, 28), (30, 34, 41), (42, 48, 55), (57, 65, 70), (76, 85, 87), (99, 108, 106), (128, 135, 128)], float)      # 墙上那件的灰布，暗处偏冷
CLOTH = 90; G = NAME.index
SMALL, BIG = "art/characters/hero/hero_small.png", "planets/art/hero/hero.png"


def load(f): return np.asarray(Image.open(ROOT / f).convert("RGBA")).copy()


def read(a):
    """每一格是什么：who 是 NAME 里第几样（-1 空的），lev 是那条色阶的第几档。"""
    d = ((a[..., None, :3].astype(float) - COL) ** 2).sum(-1); k = d.argmin(-1); on = a[..., 3] > 127; return np.where(on, WHO[k], -1), LEV[k]


def area(pts, h, w):
    y, x = np.mgrid[0:h, 0:w]; m = np.zeros((h, w), bool); n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        if ay != by: m ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
    return m


def smooth(pts, n=8):
    p = np.array(pts, float); a, b, c, d = np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0); return [tuple(q) for i in range(len(p)) for t in np.arange(n) / n for q in [.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3)]]


def puff(m, base, light=(-.60, -.62, .50), gain=5.0, fat=7.0):
    """一团布：里头鼓、边上弯下去，朝左上的一面亮。返回每格第几档。"""
    h, w = m.shape; q = np.pad(m, 1); d = np.zeros_like(q, float); e = q.copy()
    while e.any(): d += e; e = e & np.roll(e, 1, 0) & np.roll(e, -1, 0) & np.roll(e, 1, 1) & np.roll(e, -1, 1)
    z = np.sqrt(np.clip(1 - (1 - np.minimum(d, fat) / fat) ** 2, 0, 1)) * fat; b = z.copy()
    for _ in range(3): b = (b + np.roll(b, 1, 0) + np.roll(b, -1, 0) + np.roll(b, 1, 1) + np.roll(b, -1, 1)) / 5
    gy, gx = np.gradient(b); n = np.sqrt(gx ** 2 + gy ** 2 + 1); v = (-gx * light[0] - gy * light[1] + light[2]) / n; return np.clip(np.floor(base + (v[1:-1, 1:-1] - .5) * gain + .5), 0, 6).astype(int)


REF = {}
def hats():
    """两顶标准的帽子，拿来对位：平时斜着的、转正脸的。"""
    if REF: return REF
    a = load(BIG); w, _ = read(a)
    for n, r, c in (("side", 0, 0), ("front", 4, 10)): q = w[r * 76:r * 76 + 76, c * 80:c * 80 + 80]; REF[n] = np.isin(q, (G("hat"), G("band"))) & (np.arange(76)[:, None] < 30)
    return REF


def seat_of(hat):
    """这一格的帽子和哪顶标准帽子像、差几格。帽子太少就是没有头。"""
    if hat.sum() < 150: return None
    best = (-1,)
    for n, ref in hats().items():
        ry, rx = np.nonzero(ref); y, x = np.nonzero(hat); cy, cx = round(y.mean() - ry.mean()), round(x.mean() - rx.mean())
        for dy in range(cy - 2, cy + 3):
            for dx in range(cx - 3, cx + 4):
                yy, xx = ry + dy, rx + dx; ok = (yy >= 0) & (yy < hat.shape[0]) & (xx >= 0) & (xx < 80); s = hat[yy[ok], xx[ok]].sum() / len(ry)
                if s > best[0]: best = (s, n, dx, dy)
    return best


OPEN = {(11, c) for c in range(1, 7)} | {(17, 7)}                      # 大衣拉开着：袍子和大衣一起掀开，里子、马甲照原样
SIT = (0, 10, 13, 21, 24)                                              # 坐着时用得到的几行：下摆再长一截，盖过触手根
DOFF = {(r, c) for r in (16, 26) for c in (4, 5)}                      # 举着礼帽打招呼：没礼帽可举，改成把兜帽往后一捋，露出脑袋


def dress(a, hood="C", drop=6, floor=69, opened=False, doff=False):
    """一格 80×76（上头多四行）进来，穿好袍子出去。drop 下摆接长几行，floor 最低到第几行（脚底是第 70 行）。"""
    if doff: a = a.copy(); w_ = read(a)[0]; a[(a[..., 3] == 254) | (a[..., 3] == 253) | np.isin(w_, [G(n) for n in ("hat", "band", "ink", "line", "paper", "heart")]) & (np.arange(80) > 46) & (np.arange(76)[:, None] < 44)] = 0
    if doff:                                                                                                                         # 举着的那只手右边、上边剩下的帽檐碎渣
        y_, x_ = np.nonzero((read(a)[0] == G("glove")) & (np.arange(80) > 52) & (np.arange(80) < 68) & (np.arange(76)[:, None] < 40)); yy_, xx_ = np.mgrid[0:76, 0:80]; m_ = np.median(x_); a[(xx_ > m_ + 3) & (yy_ < y_.max() - 1) | (xx_ > 50) & (yy_ < np.median(y_) - 4)] = 0
    h, w = a.shape[:2]; who, lev = read(a); out = a.copy(); lv = np.full((h, w), -1); is_ = lambda *n: np.isin(who, [G(i) for i in n]); up = lambda m, k=1: np.roll(m, k, 0)
    coat = is_("coat", "brass")
    if opened: coat &= a[..., 1].astype(int) > a[..., 0]                                                                              # 马甲的褐色和大衣的绿分开
    low = np.nonzero(coat.any(1))[0]
    hat = a[..., 3] == 254 if (a[..., 3] == 254).any() else is_("hat", "band") & (np.arange(h)[:, None] < (low[0] + 14 if len(low) else 99)); found = seat_of(hat); known = (a[..., 3] == 254).any()
    if doff:                                                                                                                         # 头还在老地方，帽子没了：照脸对位
        y, x = np.nonzero(is_("iris", "eye") & (np.arange(h)[:, None] < 40)); found = (1, "side", int(round(x.mean())) - 41, int(round(y.mean())) - 23); hood = "B"
    # 腰带抹平：扣子那几行拿上面一行接下来
    b = np.nonzero(is_("brass").any(1))[0]; src = lev.astype(int) + 0; body = coat.copy()
    if len(b) and b[-1] - b[0] < 6:
        for y in range(b[0] - 1, b[-1] + 2):
            for x in np.nonzero(coat[y])[0]:
                for t in (b[0] - 2, b[0] - 3, b[-1] + 2, b[-1] + 3):
                    if 0 <= t < h and who[t, x] == G("coat"): src[y, x] = lev[t, x]; break
    lv[body] = np.clip(np.array([0, 1, 1, 2, 3, 4, 5])[np.clip(src[body], 0, 6)], 0, 6)
    # 袖口：手套后头露出来的一截红腕子包进袍子里，再往外放宽一格
    glove = is_("glove") & (~coat) & ((not opened) | (np.abs(np.arange(w) - 39) > 14)); near = np.arange(h)[:, None] > 0
    face = np.zeros((h, w), bool)
    if found: _, kind, fx, fy = found; face = area([(20 + fx, 14 + fy), (52 + fx, 14 + fy), (51 + fx, 34 + fy), (40 + fx, 42 + fy), (24 + fx, 36 + fy)], h, w)
    wrist = is_("skin", "band", "heart") & near & ~face & ~hat & ((not doff) | (np.arange(h)[:, None] > 34) | (np.arange(w) > 54))
    if opened: wrist[:] = False
    fat = wrist.copy()
    for s, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)): fat |= np.roll(wrist, s, ax)
    fat &= ~glove & ~face & ~hat; lv[wrist] = 2; edge = fat & ~wrist; lv[edge] = np.where(np.roll(wrist, -1, 0)[edge], 4, np.where(np.roll(wrist, 1, 0)[edge], 1, 2))
    # 下摆接一截，越往下越张开，底边长短不齐。每一列都从自己最底下那格接起，中间不漏
    if len(low) and not opened:
        bot = low[-1]; row = np.nonzero(coat[bot - 2:bot + 1].any(0))[0]
        if bot >= 50 and len(row) > 12:
            x0, x1 = row[0], row[-1]; mid = (x0 + x1) / 2; n = min(drop, floor - bot); last = {x: max(y for y in range(bot - 9, bot + 1) if coat[y, x]) for x in range(x0, x1 + 1) if coat[bot - 9:bot + 1, x].any()}
            for y in range(bot - 9, bot + max(n, 0) + 1):
                j = y - bot; g = max(0, (j + 1) // 2) if drop <= 6 else max(0, min(5, (j + 2) // 2))
                for x in range(x0 - g, x1 + g + 1):
                    s = int(np.clip(round(mid + (x - mid) * (x1 - x0) / (x1 - x0 + 2 * g)), x0, x1)); s = min(last, key=lambda q: abs(q - s))
                    if y >= h or y <= last[s] or (j == n and ((x * 7 + 3) % 11 in (0, 1, 2, 5) if drop <= 6 else (x // 3 * 5 + 1) % 4 == 0)): continue
                    fold = (s - x0) % 7; lv[y, x] = np.clip(min(lv[last[s], s], 4 if drop <= 6 else 2) + (1 if fold == 2 and x < mid + 4 else -1 if fold in (4, 5) else 0) - (1 if j == n or drop > 6 and j > n - 4 else 0), 0, 5)
    # 兜帽
    void = np.zeros((h, w), bool); cow = void.copy(); hide = void.copy(); yy = np.arange(h)[:, None]; xx = np.arange(w)
    if found:
        _, kind, fx, fy = found; at = lambda pts: [(x + fx, y + fy) for x, y in pts]; side = kind == "side"; spot = lambda pts, n=8: area(smooth(at(pts), n), h, w)
        tag = a[..., 3] == 253 if (a[..., 3] == 253).any() else area(at([(46.5, 9), (59, 9), (59, 26), (46.5, 26)]), h, w) & is_("paper", "heart", "hat", "band", "glove")
        if (a[..., 3] == 253).any():                                                                                                 # 牌子上头的细绳
            for _ in range(5): tag |= np.roll(tag, -1, 0) & (a[..., 3] > 0) & ~coat & (xx > 46 + fx) & is_("hat", "paper", "glove", "ink")
        if hood == "C":                                                                                                              # 戴上：礼帽摘了，脸缩进去
            hide = hat | tag; m = spot([(39, 2), (32, 6), (25, 13), (19, 22), (17, 31), (20, 38), (28, 43), (38, 44.5), (48, 41), (52, 34), (52, 25), (47, 13)] if side else [(39, 2), (31, 8), (24, 17), (21, 28), (23, 38), (30, 43), (39, 45), (48, 43), (55, 38), (57, 28), (54, 17), (47, 8)])
            void = spot([(43, 14), (36, 18), (32, 26), (34, 35), (41, 40), (47, 35.5), (50, 27), (48, 18)] if side else [(39, 14), (31, 19), (28, 28), (31, 36), (39, 41), (47, 36), (50, 28), (47, 19)])
            cow = m & ~void; lv[m] = puff(m, 2.7, fat=6.0, gain=4.4)[m]
            for p in ([[(37, 9), (27, 17), (22, 27), (27, 24), (34, 15)], [(31, 33), (22, 36), (28, 41), (35, 41)]] if side else [[(37, 7), (29, 16), (25, 27), (29, 23), (34, 14)], [(44, 8), (51, 17), (54, 30), (52, 29), (47, 17)]]): lv[area(at(p), h, w) & cow] -= 1      # 斜着的褶，从尖上兜到下巴
            lip = cow & (np.roll(void, 1, 0) | np.roll(void, -1, 1) | np.roll(void, -1, 0)); lv[lip] = np.where((np.broadcast_to(xx, (h, w)) < 41 + fx)[lip], 5, 2)                                                                                                  # 帽口那道边
            lv[cow] = np.clip(lv[cow], 0, 6)
        else:                                                                                                                        # 放下来：堆在脖子后头，礼帽照戴
            m = spot([(23, 31), (18, 35), (18, 41), (24, 45), (33, 45), (41, 47.5), (49, 43), (53, 36), (50, 34), (45, 40), (40, 42.5), (33, 38), (28, 33)] if side else [(25, 32), (21, 37), (25, 43), (39, 48), (53, 43), (57, 37), (53, 32), (48, 38), (39, 43), (30, 38)]) & ~is_("eye", "iris", "ink") & ~hat
            cow = m; lv[m] = puff(m, 2.9, fat=4.0, gain=4.6)[m]
            for p in ([[(20, 37), (27, 40), (34, 43), (33, 40), (26, 36)]] if side else [[(24, 38), (32, 43), (39, 45), (31, 40)], [(54, 38), (46, 43), (41, 45), (48, 40)]]): lv[area(at(p), h, w) & cow] -= 1
            lv[cow] = np.clip(lv[cow], 0, 6)
    if found:                                                                                                                        # 兜帽压在肩上的一点暗
        for k in (1, 2, 3): m = np.roll(cow, k, 0) & ~cow & (lv >= 0) & ~void; lv[m] = np.maximum(lv[m] - (1 if k > 1 else 2), 0) if k in (1, 3) else lv[m]
    if hood == "C" and found:
        for y, x in np.argwhere(void):
            if (is_("iris", "eye", "glove")[y, x]) and not (opened and y > 28 + fy) and not tag[y, x] and not hat[y, x]: continue
            sk = who[y, x] in (G("skin"), G("band")) and not hat[y, x]; out[y, x] = (*[int(v * .80) for v in RAMP["skin"][max(0, lev[y, x] - (2 if y > 24 + fy else 3))]], 255) if sk else (*((20, 18, 27) if y < 20 + fy else (28, 21, 31)), 255)
        out[hide & ~void & ~cow] = 0
    over = cow | (lv >= 0) & ~void & ~(glove & ~hide) & ~(face & ~coat & ~cow) & ~(hat & ~cow)
    out[over] = np.dstack([ROBE[np.clip(lv, 0, 6)], np.full((h, w), 255)])[over].astype(np.uint8)
    if found:                                                                                                                        # 胸口那块白手绢换成工牌：黄纸片，中间一行字
        _, _, fx, fy = found; m = glove & (xx > 42 + fx) & (xx < 58 + fx) & (yy > 34 + fy) & (yy < 45 + fy); n = [np.roll(glove, d, ax) for d, ax in ((4, 0), (-4, 0), (4, 1), (-4, 1))]
        if m.any() and m.sum() < 14 and not (m & (n[0] | n[1] | n[2] | n[3])).any(): out[m & ~cow] = (206, 178, 120, 255); y = np.nonzero(m)[0]; out[m & ~cow & (yy == (y.min() + y.max()) // 2 + 1)] = (120, 104, 82, 255); glove = glove & ~m
    show = glove & ~hide
    if known and hood == "C" and found:                                                                                              # 手按在帽子上的：改成抓着兜帽，袖子也从兜帽外头绕上来
        _, _, fx, fy = found; high = show & (yy < 33 + fy)
        if high.sum() >= 6:
            grow = high.copy()
            for _ in range(13):
                g = grow.copy()
                for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)): g |= np.roll(grow, d, ax)
                grow |= g & (is_("coat") | wrist) & (np.abs(xx - 38 - fx) > 10)
            sleeve = grow & ~high & cow; k = np.where(wrist | is_("skin", "band"), 3, np.clip(lev, 1, 4)); out[sleeve] = np.dstack([ROBE[k], np.full((h, w), 255)])[sleeve].astype(np.uint8)
            rim = sleeve & (np.roll(~grow, 1, 0) | np.roll(~grow, 1, 1)); out[rim] = (*[int(v) for v in ROBE[5]], 255)
    elif found: show &= ~(cow & (yy < 24 + found[3])) & (~cow | (np.abs(xx - 40 - found[2]) > 13))
    out[show & ~void] = a[show & ~void]; out[out[..., 3] < 128] = 0; out[out[..., 3] > 0, 3] = 255
    left = (out[..., 0] > out[..., 1] * 1.6) & (out[..., 3] > 0) & ~void & (np.arange(h)[:, None] < 62)                              # 还漏在外头的红腕子
    if not opened and not (doff or hood == "B"): out[left] = (*[int(v) for v in ROBE[2]], 255)
    if floor < 70: b = np.nonzero(a[..., 3] > 0)[0].max(); out[max(71, b + 1):] = 0                                                   # 团着的时候兜帽底边别画到地底下去
    return out


def sheet(f, hood, rows=None, **k):
    """整张换。rows 只换这几行，别的空着。"""
    a = load(f); o = np.zeros_like(a)
    for r in range(a.shape[0] // 76) if rows is None else rows:
        for c in range(15):
            q = a[r * 76:r * 76 + 76, c * 80:c * 80 + 80]
            if (q[..., 3] > 127).any(): o[r * 76:r * 76 + 76, c * 80:c * 80 + 80] = dress(q, hood, opened=(r, c) in OPEN, doff=(r, c) in DOFF, **k)
    return o


def ball(hood):
    """缩成一团、变成别的东西那会儿用的三块，和 planets/art/hero/ball.png 一个排法。整个兜帽标成 254：变过去的时候搁在顶上沉下去的就是它。"""
    a = load("planets/art/hero/ball.png"); o = np.zeros_like(a)
    for i in (0, 2):
        q = a[:, i * 96:i * 96 + 96]; q = q[:, ::-1].copy() if i else q.copy(); hat = q.copy(); hat[(q[..., 3] != 254)] = 0; who, _ = read(q); y, x = np.nonzero(hat[..., 3]); cx, low = int(x.mean()), y.max(); yy, xx = np.mgrid[0:72, 0:96]
        h = np.zeros_like(q); h[:, 8:88] = dress(np.pad(hat[:, 8:88], ((4, 0), (0, 0), (0, 0))), hood, drop=0, floor=99)[4:]; h[low + 13:] = 0; h[..., 3] = np.where(h[..., 3] > 0, 254, 0)
        b = q.copy(); c = np.isin(who, (G("coat"), G("brass"))) & (q[..., 3] == 255); b[c] = np.dstack([ROBE[np.clip(read(q)[1], 1, 4)], np.full((72, 96), 255)])[c].astype(np.uint8); b[(q[..., 3] == 254) | (q[..., 3] == 253)] = 0
        coil = (q[..., 3] == 255) & (who == G("skin")) & (np.abs(xx - cx) > 13) & (yy > low + 1); hand = (who == G("glove")) & (q[..., 3] == 255); m = (h[..., 3] > 0) & ~coil & ~hand; b[m] = h[m]
        for e in ((cx - 2, low + 1), (cx + 5, low + 1)): b[e[1], e[0]:e[0] + 3] = (*RAMP["iris"][-1][:3], 254)                          # 兜帽里两道眯着的眼
        o[:, i * 96:i * 96 + 96] = b[:, ::-1] if i else b
        if not i: o[:, 96:192] = h
    return o


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True);
    for hood in [a for a in sys.argv[1:] if a in "BC"] or "CB":          # 两种兜帽都出，游戏里用哪种只看 scripts/oscar_robe.gd 的 HOOD
        put = lambda a, n: Image.fromarray(a).save(OUT / f"{n}_{hood}.png", optimize=True); stand, sit = sheet(BIG, hood), sheet(BIG, hood, rows=SIT, drop=17, floor=75)
        put(stand, "robe"); put(sit, "robe_sit"); put(ball(hood), "robe_ball"); put(np.concatenate([stand[:76], sit[:76]], 0), "robe_small")      # small：平时走路那一行，下面一行是同一格坐着的
