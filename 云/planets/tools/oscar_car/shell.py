"""车厢本身：棚顶、灯、窗、门、木墙、椅子、地板。世界宽 720，全是正面。窗洞和门洞是空的，后面垫 outside.gd 那几层。
主角脚底还在 y=228，椅面还在 194，青线还在 174，和旧车厢一样。每样东西的位置和用处见 docs/奥斯卡地铁/车厢重画/_设计/设计.md"""
import math, numpy as np
from .kit import K, M, rng, noise, words, Light, light
W, H, FL, SEAT = 720, 270, 228, 194
WINS = [(38, 130), (206, 320), (334, 446), (460, 518), (590, 684)]          # 五扇窗，大小不一：有对座的地方宽
TOP, SILL = 58, 163
DOORS = [168, 552]; HALF = 27; DTOP = 82
POSTS = [(27, 38), (130, 140), (196, 206), (320, 334), (446, 460), (518, 524), (580, 590), (684, 694)]
LAMPS = [(84, 1.0), (263, 1.0), (390, 1.32), (489, .0), (637, 1.0)]          # 第四盏坏了，只剩灯丝
BENCH = (336, 444); HERO = 392

def lamps(k=1.0, only=None):
    """棚顶的暖灯：往下照成一段一段，中间留暗"""
    return [Light(x, 26, 2.55 * p * k, 116, 34, "a", .50, .07) for i, (x, p) in enumerate(LAMPS) if p > 0 and (only is None or i in only)]
def grain(c, b, seed, d=.55, sx=34, sy=2.4):
    """木纹：顺着板子的长条，深一点浅一点，不连成线"""
    n = noise(c.h, c.w, sx, sy, seed); c.shade(b & (n > .38), d); c.shade(b & (n < -.42), -d)
def slope(c, b, ny=0., nx=0.): c.ny[b] = ny; c.nx[b] = nx
def seam(c, b, seed, d=-.8, cut=-.12):
    """板缝：只在凹得深的几段看得见，长短不一，其余靠两边板子深浅不同分开"""
    n = noise(c.h, c.w, 37, 41, seed); c.shade(b & (n > cut), d)
def speck(c, b, seed, d=.45):
    """两三格一团的小色团：木头的结、铁皮的麻点"""
    n = noise(c.h, c.w, 2.6, 2.0, seed); m = noise(c.h, c.w, 21, 17, seed + 1); c.shade(b & (n > .58) & (m > -.1), d); c.shade(b & (n < -.62) & (m < .15), -d)
def rusty(c, b, seed, cut=.5):
    """锈：换材料不换明暗，边上不齐"""
    n = noise(c.h, c.w, 5, 7, seed) * .7 + noise(c.h, c.w, 2, 2, seed + 2) * .3; q = b & (n > cut) & (c.m == M["iron"]); c.m[q] = M["rust"]; c.l[q] -= .5; c.shade(q & ~np.roll(q, 1, 0), .5); return q
def runs(c, x, y, n, seed=0, m="rust"):
    """从钉子往下拖的锈水：一格宽，越往下越淡，到头就没了"""
    r = rng(seed, x, y); X = x
    for i in range(n):
        if r.random() < .12: X += int(r.choice((-1, 1)))
        if c.m[y + i, X] == 0: break
        if i < n * .6: c.m[y + i, X] = M[m]
        c.l[y + i, X] -= .3
def casing(c, o, w=3, seed=0, nails=()):
    """木压条：盖住铁和木墙的接缝。左、上接光，右、下暗一档，钉着铜钉"""
    b = o.copy()
    for _ in range(w): b = b | np.roll(b, 1, 0) | np.roll(b, -1, 0) | np.roll(b, 1, 1) | np.roll(b, -1, 1)
    t = b & ~o; c.shade(np.roll(b, (1, 1), (0, 1)) & ~b, -.7, "wood"); c.put(t, "wood", 5.3); n = noise(c.h, c.w, 9, 13, seed); c.shade(t & (n > .3), .5); c.shade(t & (n < -.35), -.5); speck(c, t, seed + 5, .5)
    q = b & ~(np.roll(b, 1, 1) & np.roll(b, 1, 0)); c.l[q] += .7; c.nx[b & ~np.roll(b, 1, 1)] = -.6; q = b & ~(np.roll(b, -1, 1) & np.roll(b, -1, 0)); c.l[q] -= .8
    for x, y in nails: screw(c, x, y, 5)
def edge(c, x0, y0, x1, y1, up=.9, dn=-1.1, side=0):
    """一块凸出来的板：上沿吃光，下沿压暗"""
    x0, y0, x1, y1 = map(round, (x0, y0, x1, y1)); c.l[y0, x0:x1] += up * .8; c.ny[y0, x0:x1] = -.42; c.l[y1 - 1, x0:x1] += dn; c.ny[y1 - 1, x0:x1] = .8
    if side: c.l[y0:y1, x0] += side; c.nx[y0:y1, x0] = -.8; c.l[y0:y1, x1 - 1] -= side; c.nx[y0:y1, x1 - 1] = .8
def screw(c, x, y, l=6): c.rect(x, y, x + 2, y + 2, "brass", l - 1.6); c.rect(x, y, x + 1, y + 1, "brass", l + 1.6)

def ceiling(c):
    """棚顶：切开的车顶、弯下来的木条棚、肋、通风格、广告板。越往上越朝下，灯从底下照上来"""
    c.rect(0, 0, W, 58, "wood", 3.4)
    ys = [6, 14, 19, 31, 37, 46, 52]; rq = rng(3)
    for i, (y, y1) in enumerate(zip(ys, ys[1:])):                          # 棚板：宽窄不一，一块块长短不同，靠深浅分开，不描缝
        x = -int(rq.integers(0, 80))
        while x < W:
            w = int(rq.integers(58, 170)); b = c.box(x, y, x + w, y1); slope(c, b, .80 - (y - 6) * .017); c.l[b] += rq.uniform(-.55, .5); grain(c, b, int(20 + i * 7 + x + 90), .5, 38, 3.2); speck(c, b, 300 + i + x, .4); seam(c, c.box(x, y1 - 1, x + w, y1), 140 + i, -.8, .05); seam(c, c.box(x, y, x + w, y + 1), 150 + i, .5, .1)
            if 0 < x < W: c.l[y:y1, x] -= .7; screw(c, x + 2, y + (y1 - y) // 2 - 1, 3.4)
            x += w
    c.rect(0, 0, W, 5, "iron", 3.0); c.rect(0, 5, W, 6, "iron", 4.4); r = rng(2); q = c.box(0, 0, W, 6); n = noise(H, W, 17, 5, 41); c.shade(q & (n > .3), .7); c.shade(q & (n < -.35), -.5); speck(c, q, 43, .6); rusty(c, q & (np.min([abs(c.X - (a + b) / 2) for a, b in POSTS], 0) < 15), 44, .34)
    for a, b in POSTS: x = (a + b) // 2 - 5; c.rect(x, 0, x + 11, 5, "iron", 3.8); c.l[0:5, x] += 1.4; c.l[0:5, x + 10] -= 1.4; c.rect(x + 2, 2, x + 4, 4, "iron", 5); c.rect(x + 7, 2, x + 9, 4, "iron", 5)
    c.l[6:16] -= np.linspace(.9, 0, 10)[:, None]
    n = noise(H, W, 30, 9, 4); c.shade((c.m == M["wood"]) & (n > .45) & (c.Y < 34), -.6)                                                      # 灯烟熏的
    for a, b in POSTS:                                                     # 弯肋：接着窗间柱往上收
        x = (a + b) // 2 - 3; q = c.box(x, 5, x + 7, 58); c.put(q, "wood", 4.0); slope(c, q, .25); c.nx[5:58, x:x + 2] = -.8; c.nx[5:58, x + 5:x + 7] = .8; c.l[5:58, x + 6] -= .8; c.l[5:58, x] += .5; grain(c, q, 160 + x, .5, 3, 17); speck(c, q, 170 + x, .5); c.shade(c.box(x + 7, 6, x + 9, 58), -.6); screw(c, x + 3, 14, 5); screw(c, x + 3, 46, 6)
    for x, w in ((58, 30), (300, 22), (424, 22), (604, 26)): vent(c, x, 15, w)
def vent(c, x, y, w):
    """通风格：铜框，一片片斜叶，后头是黑的"""
    c.shade(c.box(x - 1, y + 15, x + w + 3, y + 18), -1.1); c.rect(x - 2, y - 2, x + w + 2, y + 15, "brass", 3.0); edge(c, x - 2, y - 2, x + w + 2, y + 15, 1.2, -1, .6); c.rect(x, y, x + w, y + 13, "iron", 1.8, .5)
    for i in range(4): c.rect(x, y + i * 3 + 1, x + w, y + i * 3 + 2, "brass", 3.6 - i * .3 - (i == 2) * .5, .8)
    c.shade(c.box(x + w * .55, y, x + w * .8, y + 13), -.9, "brass"); screw(c, x - 2, y - 2, 5); screw(c, x + w, y + 13, 4)
def ads(c):
    """棚沿的广告板：插在铜槽里，纸边卷了，一张被撕走一半。只画图，不写字"""
    def card(x, w, m, l, seed):
        r = rng(seed); c.shade(c.box(x + 1, 49, x + w + 2, 52), -1.2); p = [(x, 30), (x + w, 30 + (seed % 2)), (x + w, 49), (x + 1, 49)]; b = c.put(c.area(p), m, l, .75); n = noise(H, W, 9, 5, seed); c.shade(b & (n > .4), .5); c.shade(b & (n < -.4), -.6); c.k[b] = .5; c.ny[b] = .15; c.l[30, x:x + w] += .5; c.l[31:49, x + w - 1] -= .8; return b
    b = card(207, 38, "wine", 4.0, 5); c.put(c.disc(226, 47, 12, 9) & b, "brass", 5.6, .7); c.put(c.blob([(216, 43), (219, 34), (225, 36), (232, 33), (236, 43)]) & b, "iron", 2.4, .7); c.put(c.blob([(211, 43), (226, 40), (241, 43), (226, 46)]) & b, "iron", 3.4, .7); c.put(c.box(218, 40, 235, 42) & b, "paper", 7, .7)     # 帽子
    b = card(340, 34, "paper", 5.2, 8); c.put(c.disc(350, 40, 5, 5) & ~c.disc(350, 40, 2.4, 2.4), "iron", 3.4, .7); c.put(c.box(355, 39, 368, 41), "iron", 3.4, .7); c.put(c.box(363, 41, 365, 44) | c.box(366, 41, 368, 45), "iron", 3, .7)                                     # 钥匙
    b = card(408, 36, "green", 4.2, 7); c.put(c.blob([(412, 44), (415, 36), (423, 33), (431, 36), (434, 44), (429, 42), (423, 44), (417, 42)]) & b, "paper", 7.4, .7); c.rect(423, 43, 424, 48, "paper", 6.6, .7); c.shade(c.path([(423, 34), (418, 42)]) | c.path([(423, 34), (428, 42)]), -1.6)       # 伞
    c.put(c.area([(437, 30), (445, 30), (445, 50), (432, 50), (436, 43), (434, 37)]), "canvas", 4.4, .8); c.l[31:49, 437] -= .5                     # 撕掉的那一角
    b = card(100, 26, "paper", 5.4, 4); [c.put(c.disc(108 + i * 6, 43 - i * 3, 4, 2.4) & b, "brass", 5 + i * .6, .7) for i in range(3)]
    b = card(654, 28, "wine", 4.2, 6); c.put(c.area([(658, 47), (660, 36), (664, 33), (671, 33), (675, 36), (677, 47)]) & b, "brass", 5.2, .7); c.put(c.box(662, 38, 673, 47) & b, "iron", 2.4, .7); c.put(c.disc(667.5, 42, 3, 3) & b, "paper", 7, .7)
    for x0, x1 in ((6, 27), (38, 130), (206, 320), (334, 446), (460, 518), (590, 684)): c.rect(x0, 49, x1, 52, "brass", 4.0); edge(c, x0, 49, x1, 52, 1.5, -1.3)
def wall(c):
    """窗间柱、窗下的墙裙。木板是竖着拼的，墙裙有凹板，青线一路过去"""
    c.rect(0, 52, W, FL, "wood", 5.0); q = c.box(0, 52, W, FL); n = noise(H, W, 3.2, 46, 8); c.shade(q & (n > .4), .5); c.shade(q & (n < -.42), -.55); n = noise(H, W, 40, 26, 9); c.shade(q & (n > .3), .4); c.shade(q & (n < -.3), -.4)
    c.rect(0, 52, W, 58, "wood", 5.4); edge(c, 0, 52, W, 58, .6, -1.4); grain(c, c.box(0, 53, W, 57), 12, .5, 40, 2)
    for a, b in POSTS:                                                     # 柱：左边朝灯亮，右边暗，中间一道凹槽
        c.shade(c.box(a, 58, b, 172), .5); 
        if b - a > 8: m = (a + b) // 2; c.shade(c.box(m - 1, 66, m + 1, 156), -.8); c.shade(c.box(m + 1, 66, m + 2, 156), .7)
    L0 = c.box(0, 170, W, FL); c.l[L0] -= 1.2
    c.rect(0, 171, W, 174, "wood", 5.6); edge(c, 0, 171, W, 174, .9, -1.4)
    c.rect(0, 174, W, 177, "teal", 5.0); c.l[174] += .8; c.l[176] -= .9; n = noise(H, W, 16, 3, 5); c.shade(c.box(0, 174, W, 177) & (n > .5), 1.2); c.rect(0, 177, W, 178, "wood", 3.2); [screw(c, x, 172, 5) for x in (33, 134, 204, 256, 329, 452, 508, 586, 641, 688)]; speck(c, q, 55, .5)
    for x0, x1 in ((6, 27), (40, 82), (86, 128), (208, 262), (266, 318), (336, 388), (392, 444), (462, 516), (592, 636), (640, 682)):   # 凹板：上沿有影，下沿吃光
        b = c.box(x0, 182, x1, 214); c.l[b] -= .4; e = .9 * np.sin(np.linspace(.35, 2.79, x1 - x0)); c.l[182, x0:x1] -= e; c.l[183, x0:x1] -= e * .5; c.l[182:214, x0] -= .5; panel(c, x0, x1); c.l[213, x0:x1] += 1.3; c.ny[213, x0:x1] = -.4; c.l[182:214, x1 - 1] += .8; c.nx[182:214, x1 - 1] = -.8
    c.rect(0, 218, W, FL, "wood", 2.8); edge(c, 0, 218, W, FL, 1.4, -.6); r = rng(6)                                                             # 踢脚：被鞋蹭白的几处
    for x in (52, 108, 214, 305, 350, 420, 470, 600, 668): w = r.integers(7, 17); c.shade(c.blob([(x, 221), (x + w, 220), (x + w + 3, 224), (x + 2, 226)]), 1.2, "wood")
    [stain(c, x, y, n, 3, x) for x, y, n in ((44, 178, 26), (131, 120, 40), (310, 178, 30), (452, 92, 58), (520, 110, 44), (676, 178, 24))]
    b = c.disc(326, 140, 7, 17); c.shade(b, .5, "wood"); b = c.disc(326, 141, 4, 11); c.shade(b, .4, "wood")                                          # 头靠出来的一块油亮
def panel(c, x0, x1):
    """一块凹板各有各的事：换过的颜色浅，裂的一道，磕的一块，其余只有木纹"""
    b = c.box(x0 + 1, 184, x1 - 1, 213); r = rng(61, x0); k = {208: "新", 392: "裂", 592: "新", 86: "裂", 462: "磕", 266: "磕"}.get(x0); n = noise(H, W, 4, 33, 62 + x0); c.shade(b & (n > .3), .5); c.shade(b & (n < -.3), -.5)
    if k == "新": c.shade(b, .8); [screw(c, x, y, 5) for x in (x0 + 2, x1 - 4) for y in (185, 209)]
    if k == "裂": x = (x0 + x1) // 2 + int(r.integers(-9, 9)); q = c.path([(x, 184), (x - 1, 192), (x + 2, 199), (x + 1, 208)]); c.shade(q & b, -1.1); c.shade(np.roll(q, 1, 1) & b & ~q, .8)
    if k == "磕": x = x0 + int(r.integers(8, x1 - x0 - 14)); q = c.blob([(x, 203), (x + 6, 201), (x + 9, 205), (x + 4, 208)]); c.shade(q & b, 1.1); c.shade(np.roll(q, -1, 0) & ~q & b, -.7)
def stain(c, x, y, n, w=3, seed=0, d=-.8):
    r = rng(seed, x, y); a = np.zeros((c.h, c.w), bool); X = float(x)
    for i in range(n): k = max(1, round(w * (1 - i / n) ** .7)); X += r.choice((-.3, 0, 0, .3)); a[int(y + i), max(0, int(X - k / 2)):max(0, int(X - k / 2) + k)] = True
    c.shade(a, d, "wood")
def frame_mask(c, x0, y0, x1, y1, r=5):
    b = c.box(x0, y0, x1, y1)
    for X, Y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): cx, cy = X + sx * r, Y + sy * r; q = ((c.X - X) * sx < r) & ((c.Y - Y) * sy < r); b &= ~(q & ((c.X - cx) ** 2 + (c.Y - cy) ** 2 > r * r))
    return b
def window(c, i):
    """一扇窗：木洞口、深铁框、上半截能扳开的气窗、铜插销、窗台。洞口挖空"""
    x0, x1 = WINS[i]; o = frame_mask(c, x0, TOP, x1, SILL + 3, 6); casing(c, o, 3, 200 + i, [(x0 - 3, y) for y in (88, 131)] + [(x1 + 1, y) for y in (74, 118)]); c.put(o, "iron", 4.6); lf = np.roll(o, 1, 1) & o; c.l[o & ~lf] += .8; c.nx[o & ~lf] = -.8; rt = np.roll(o, -1, 1) & o; c.l[o & ~rt] -= .7; n = noise(H, W, 7, 19, 210 + i); c.shade(o & (n > .3), .6); c.shade(o & (n < -.35), -.5); speck(c, o, 215 + i, .6)
    rusty(c, o & (c.Y > 149) & ((c.X < x0 + 13) | (c.X > x1 - 13)), 220 + i, .22)
    h = frame_mask(c, x0 + 4, TOP + 4, x1 - 4, SILL - 1, 4); g = np.roll(h, (1, 1), (0, 1)) | np.roll(h, (-1, -1), (0, 1)) | np.roll(h, 1, 1) | np.roll(h, -1, 1) | np.roll(h, 1, 0) | np.roll(h, -1, 0)
    c.put(g & ~h, "iron", 2.8); low = np.roll(h, 1, 0) & ~h; c.put(low, "iron", 5.0); c.ny[low] = -.5; rr = np.roll(h, 1, 1) & ~h; c.l[rr] += 1.2; c.nx[rr] = -.8          # 橡皮压条：下边和右边接光
    bar = c.box(x0 + 4, 78, x1 - 4, 81); 
    c.m[h] = 0
    if i != 3: c.put(bar, "iron", 4.0, .6); edge(c, x0 + 4, 78, x1 - 4, 81, .9, -.7); X = (x0 + x1) // 2 + (-14, 22, 0, 0, 9)[i]; c.rect(X - 3, 76, X + 4, 80, "brass", 5); c.l[76, X - 3:X + 4] += 1.6; c.rect(X, 80, X + 1, 84, "brass", 6.4)
    c.rect(x0 - 3, SILL + 2, x1 + 3, SILL + 8, "wood", 6.0); edge(c, x0 - 3, SILL + 2, x1 + 3, SILL + 8, 1.3, -1.6); grain(c, c.box(x0 - 3, SILL + 3, x1 + 3, SILL + 7), 40 + i, .6, 18, 2); c.shade(c.box(x0 - 3, SILL + 8, x1 + 3, SILL + 10), -1.0)
    r = rng(50, i); X = int(r.uniform(x0 + 20, x1 - 30)); c.shade(c.box(X, SILL + 2, X + 15, SILL + 4), .9, "wood")                                       # 胳膊肘磨亮的一段
def blind(c, i, y1, lean=0):
    """帆布卷帘：卷在上头，放下来多少每扇不一样，底边一根木杆、一个拉环"""
    x0, x1 = WINS[i][0] + 5, WINS[i][1] - 5; q = c.area([(x0, 62), (x1 - 1, 62), (x1 - 1, y1 + lean), (x0, y1)]); c.put(q, "canvas", 4.8, .9); n = noise(H, W, 5, 40, 60 + i); c.shade(q & (n > .3), .6); c.shade(q & (n < -.3), -.6); n = noise(H, W, 26, 7, 61 + i); c.shade(q & (n < -.35), -.6)
    c.rect(x0, 62, x1, 66, "canvas", 3.2); edge(c, x0, 62, x1, 66, 1.2, -.5)
    for x in range(x0, x1): y = round(y1 + lean * (x - x0) / (x1 - x0)); c.put(c.box(x, y, x + 1, y + 3), "wood", 5); c.l[y, x] += 1.2; c.l[y + 2, x] -= 1.4
    if y1 < 80: return
    X = (x0 + x1) // 2 + 6; y = round(y1 + lean / 2) + 3; c.rect(X, y, X + 1, y + 7, "canvas", 5); q = c.disc(X + .5, y + 9.5, 3, 3); c.put(q & ~c.disc(X + .5, y + 9.5, 1.6, 1.6), "brass", 5.4)
def door(c, cx, open_=0.0):
    """双扇铁门。门扇在墙后面往两边滑；玻璃高、下半截是压了筋的铁板，推的地方磨亮"""
    a, b = cx - HALF, cx + HALF; f = c.box(a - 5, DTOP - 5, b + 5, FL); casing(c, f, 3, 230 + cx, [(a - 8, y) for y in (98, 151, 203)] + [(b + 6, y) for y in (112, 170, 211)]); c.put(f, "iron", 4.8); c.l[DTOP - 5:FL, a - 5] += .9; c.nx[DTOP - 5:FL, a - 5:a - 3] = -.8; c.l[DTOP - 5:FL, b + 4] -= .7; speck(c, f, 240 + cx, .6); rusty(c, f & (c.Y > 172), 244 + cx, .46); c.l[DTOP - 5, a - 5:b + 5] += 1.2; n = noise(H, W, 5, 20, cx); c.shade(f & (n > .4), .5); c.shade(f & (n < -.4), -.5)
    c.put(c.box(a, DTOP, b, FL), "iron", .3, .2); hole = c.box(a, DTOP, b, FL); c.m[hole] = 0
    w = round(24 * (open_ or 0))                                            # open_ 是 None：只留空门洞，门扇在游戏里另外滑
    for s, x0 in ((-1, a - w), (1, cx + w)) if open_ is not None else ():
        d = K(W, H); leaf(d, x0, s); d.m[~hole] = 0; c.over(d)
    c.shade(c.box(a, DTOP, b, DTOP + 2) & hole, -.9); c.shade(c.box(a, DTOP, a + 1, FL) & hole, -.7)
    c.rect(a - 5, FL - 2, b + 5, FL, "brass", 4.6); c.l[FL - 2, a - 5:b + 5] += 1.2                                                    # 门槛铜条
def leaf(c, x, s):
    X0, X1 = x, x + HALF; b = c.box(X0, DTOP, X1, FL); c.put(b, "iron", 4.9, .7); n = noise(H, W, 9, 34, x); c.shade(b & (n > .35), .5); c.shade(b & (n < -.35), -.5); c.l[DTOP:FL, X0] += 1.1; c.nx[DTOP:FL, X0] = -.8; c.l[DTOP:FL, X1 - 1] -= .8; speck(c, b, 250 + x, .5)
    e = X1 - 1 if s < 0 else X0; c.rect(e, DTOP, e + 1, FL, "iron", 2.2); e = X1 - 2 if s < 0 else X0 + 1; c.l[DTOP:FL, e] += .8 * (1 if s > 0 else -.5)                                                               # 两扇碰头的胶条
    g0, g1 = (X0 + 5, X1 - 6) if s < 0 else (X0 + 6, X1 - 5); o = frame_mask(c, g0 - 2, DTOP + 10, g1 + 2, 161, 4); c.put(o, "iron", 3.4); lf = np.roll(o, -1, 1) & o; c.l[o & ~lf] += 1.4; dn = np.roll(o, -1, 0) & o; c.l[o & ~dn] += 2.2; c.ny[o & ~dn] = -.6; c.m[frame_mask(c, g0, DTOP + 12, g1, 159, 3)] = 0
    for k in (0, 1): u = X0 + 7 + k * 7; c.rect(u, 184, u + 2, 214, "iron", 5.4); c.l[184:214, u + 1] -= 1.6; c.shade(c.box(u, 184, u + 2, 186), .6)
    c.shade(c.box(X0 + 2, 216, X1 - 2, 226), .9); n = noise(H, W, 4, 3, x + 3); c.shade(c.box(X0 + 2, 214, X1 - 2, 227) & (n > .15), .9); c.shade(c.box(X0 + 2, 214, X1 - 2, 227) & (n < -.4), -.8)           # 踢脚板，被鞋尖踢花
    hx = X1 - 9 if s < 0 else X0 + 2; [c.shade(b & c.blob([(hx, 163), (hx + 8, 162), (hx + 9 - k * 2, 178), (hx + 6 - k, 190 - k * 5), (hx + k, 185 - k * 4)]), .55) for k in (0, 1)]      # 手推出来的一片亮
    [runs(c, X0 + dx, y, n_, x) for dx, y, n_ in (((6, 163, 17), (19, 187, 21)) if s < 0 else ((21, 164, 24), (8, 200, 15)))]; rusty(c, c.box(X0 + 1, 206, X1 - 1, FL), 260 + x, .42); q = c.blob([(X0 + 3, 208), (X0 + 8, 206), (X0 + 10, 211), (X0 + 5, 213)]) & b; c.shade(q, 1.0)
    if s > 0:                                                                # 「别靠门」的小牌，只有图：一只手一道杠
        x_ = X0 + 9; c.rect(x_, 167, x_ + 11, 179, "wine", 4.6, .8); edge(c, x_, 167, x_ + 11, 179, .9, -1.2); c.put(c.blob([(x_ + 3, 176), (x_ + 2, 172), (x_ + 4, 169), (x_ + 7, 169), (x_ + 9, 172), (x_ + 8, 176)]), "paper", 6, .7); c.put(c.path([(x_ + 2, 170), (x_ + 8, 176)]), "wine", 2.4, .7)
    h = X1 - 5 if s < 0 else X0 + 3; c.rect(h, 166, h + 2, 182, "brass", 4.6); c.l[168:178, h] += 2.6; screw(c, h, 164, 5); screw(c, h, 182, 4)
def poster_plate(c, x, y):
    """车厢号，照旧车厢那块铁牌"""
    c.shade(c.box(x + 1, y + 13, x + 16, y + 15), -1); c.rect(x, y, x + 15, y + 13, "iron", 4.4); edge(c, x, y, x + 15, y + 13, 1.4, -1.6, .6); words(c, "3", x + 8, y - 1, "iron", 8.6)
def pane(c, x0, y0, x1, y1, seed):
    """灯箱的旧玻璃：上暗下亮，一片斜反光，角上积灰"""
    b = c.rect(x0, y0, x1, y1, "glass", 2.6, .3); c.l[b] += ((c.Y - y0) / (y1 - y0) * .9 - .3)[b]; n = noise(H, W, 17, 8, seed); c.shade(b & (n > .25), .5); c.shade(b & (n < -.4), -.4); u = c.X + (c.Y - y0) * .8; k = x0 + (x1 - x0) * .72; c.shade(b & (u > k) & (u < k + 11), .7); c.shade(b & (u > k + 15) & (u < k + 18), .6)
    d = (np.minimum(c.X - x0, x1 - c.X) / 11) + (y1 - c.Y) / 7; q = b & (d + noise(H, W, 5, 4, seed + 1) * .4 < .9); c.m[q] = M["canvas"]; c.l[q] = 2.4
def board(c, cx, s):
    """「下一站」：吊在门楣上的铁匣，铜边，字是灯箱里透出来的"""
    a, b = cx - 58, cx + 58
    for x in (a + 12, b - 14): c.rect(x, 40, x + 3, 54, "iron", 3.4); c.l[40:54, x] += 1.4; screw(c, x, 42, 6)
    c.shade(c.box(a + 2, 76, b + 4, 80), -1.3); c.rect(a, 52, b, 76, "brass", 3.6); edge(c, a, 52, b, 76, 1.9, -1.3, .9); pane(c, a + 3, 55, b - 3, 73, cx); screw(c, a + 1, 53, 6); screw(c, b - 3, 53, 6); t = words(c, s, cx, 56, "lamp", 9.2, 14, 0); g = c.box(a + 3, 55, b - 3, 73) & ~t; u = ((c.X - cx) / 50) ** 2 + ((c.Y - 65) / 9) ** 2 + noise(H, W, 9, 5, cx + 3) * .16
    for v, a_ in ((1, .14), (.62, .26)): q = g & (u < v); c.a[q] = a_; c.l[q] += .4                                                          # 灯箱里的光从字后头漫出来，中间亮、两头暗
def lamp(c, x, on=True, y=40):
    """棚顶灯：铜座、一截杆、郁金香玻璃罩。亮的那盏底下最白"""
    c.shade(c.box(x - 9, 12, x + 12, 15), -1); c.round(c.area([(x - 9, 6), (x + 9, 6), (x + 6, 12), (x - 6, 12)]), "brass", 4.2, 3, .9); c.rect(x - 1, 12, x + 2, 24, "brass", 4.6); c.l[12:24, x - 1] += 1.6; c.l[12:24, x + 1] -= 1.4; c.round(c.disc(x + .5, 18, 2.8, 2.4), "brass", 5, 2, .9)
    c.round(c.area([(x - 5, 23), (x + 6, 23), (x + 8, 27), (x - 7, 27)]), "brass", 5, 2, .9); p = [(x - 7, 27), (x - 10, 33), (x - 11, 39), (x - 14, 44), (x - 8, 43), (x - 4, 45), (x + 1, 43), (x + 5, 45), (x + 9, 43), (x + 15, 44), (x + 12, 39), (x + 11, 33), (x + 8, 27)]; b = c.area(p)
    if on:
        u = np.hypot((c.X - x - .5) / 13, (c.Y - 40) / 13); c.put(b, "lamp", 11 - np.floor(np.clip(u, 0, 1.2) * 4) * 1.15, 0); c.put(c.area([(x - 5, 36), (x + 6, 36), (x + 7, 44), (x - 6, 44)]) & b, "lamp", 11, 0)
        for d in (-7, 7): c.l[c.path([(x + d * .6, 28), (x + d, 43)]) & b] -= 1.2
    else:
        c.put(b, "paper", 3.6, .7); c.l[b & (c.X < x - 5)] += .9; c.l[b & (c.X > x + 6)] -= 1.1; c.shade(b & (c.Y > 39), -1.0); c.shade(b & c.path([(x + 3, 30), (x + 6, 35), (x + 5, 40), (x + 9, 43)]), -1.6); c.shade(b & (c.Y < 31), -.8); [c.l.__setitem__(c.path([(x + d * .6, 28), (x + d, 43)]) & b, 2.2) for d in (-7, 7)]; c.put(c.path([(x - 2, 41), (x, 36), (x + 2, 41)]), "lamp", 3.4, 0)
RAIL = 86
def rail(c, y=RAIL):
    """拉环横杆：黄铜管，从棚肋吊下来。常抓的几段磨得发亮"""
    for a, b in ((30, 134), (200, 521), (584, 690)):
        c.rect(a, y, b, y + 3, "brass", 4.0); c.l[y, a:b] += 1.3; c.ny[y, a:b] = -.4; c.l[y + 2, a:b] -= .8; c.ny[y + 2, a:b] = .8; n = noise(H, W, 13, 9, 77); c.shade(c.box(a, y, b, y + 2) & (n > .15), 1.1)
        for p, q in POSTS:
            x = (p + q) // 2
            if a - 2 <= x <= b: c.rect(x - 1, 50, x + 2, y, "brass", 3.6); c.l[50:y, x - 1] += 1.4; c.round(c.disc(x + .5, y + 1.5, 3.4, 3.4), "brass", 4.8, 2, .9)
    for x in (30, 134, 690): c.rect(x - 2, y - 2, x + 1, y + 5, "brass", 4.4); edge(c, x - 2, y - 2, x + 1, y + 5, 1.3, -1.4, .7)      # 不接立杆的几头：一只法兰盘，螺在门框上
def pole(c, x, y0=76, y1=FL):
    """立杆：人抓的那一段（y 130–178）磨亮发白，上下发乌"""
    c.shade(c.box(x + 3, y0, x + 5, y1), -.6); c.rect(x, y0, x + 3, y1, "brass", 3.8); c.nx[y0:y1, x] = -.9; c.l[y0:y1, x] += .9; c.nx[y0:y1, x + 2] = .9; c.l[y0:y1, x + 2] -= 1.4
    for i, (a, b) in enumerate(((126, 184), (134, 176), (142, 168))): c.shade(c.box(x, a, x + 2, b), .85)
    for y in (y0, y1 - 5): c.rect(x - 2, y, x + 5, y + 5, "brass", 4.4); edge(c, x - 2, y, x + 5, y + 5, 1.5, -1.5, .7)

def seat(c, x, face=1):
    """对座的一张椅子，侧着看。x 是靠背外沿。靠背木板外包皮垫，皮垫坐凹了，侧板磨掉了漆"""
    f = lambda a: x + face * a; box = lambda a, y0, b, y1: c.box(min(f(a), f(b)), y0, max(f(a), f(b)), y1); poly = lambda p: c.area([(f(a), y) for a, y in p])
    c.shade(box(4, 225, 50, FL), -1.4)
    c.round(poly([(7, 157), (12, 156), (15, 160), (16, 178), (17, 195), (9, 196), (7, 180)]), "leather", 4.6, 3); [c.shade(box(9, y, 17, y + 1), -1.4) for y in (168, 180)]; c.shade(box(12, 162, 14, 176), .8)
    b = c.round(poly([(9, 196), (12, 194), (20, 194), (26, 196), (34, 195), (44, 193), (49, 195), (50, 201), (47, 204), (10, 204)]), "leather", 4.8, 3); c.shade(b & (c.Y < 197), .7); c.shade(b & c.disc(f(27), 196, 9, 3), -.9)                        # 坐凹的那个坑
    c.shade(b & c.path([(f(46), 196), (f(48), 203)]), 1.2)
    p = c.put(poly([(0, 157), (1, 155), (6, 155), (7, 157), (11, 207), (5, 207)]), "wood", 4.6); q = p & ~np.roll(p, face, 1); c.l[q] += .9; c.nx[q] = -face * .7; q = p & ~np.roll(p, -face, 1); c.l[q] -= 1.3; c.shade(p & (c.Y < 164), .7); n = noise(H, W, 7, 30, 70 + int(x)); c.shade(p & (n > .3), .5)
    q = c.put(box(5, 204, 49, 209), "wood", 4.4); c.l[box(5, 204, 49, 205)] += 1.2; c.ny[box(5, 204, 49, 205)] = -.4; c.l[box(5, 208, 49, 209)] -= 1.6; grain(c, q, 71 + int(x), .7, 12, 2)
    for a in (9, 42): c.round(poly([(a - 2, 209), (a + 3, 209), (a + 2, 219), (a + 4, 227), (a - 3, 227), (a - 1, 219)]), "iron", 4.4, 1)
    c.put(box(12, 217, 42, 219), "iron", 3.6); c.l[box(12, 217, 42, 218)] += 1
    c.round(c.disc(f(4), 154, 3, 3), "brass", 5.4, 2)                                                                                             # 靠背顶上的铜把手，站着的人抓它
def bench(c):
    """靠窗的长椅，正面看：一整排皮靠背、皮坐垫、两头木扶手。正中那个坑是空着的，最亮的灯在头顶"""
    a, b = BENCH; c.shade(c.box(a - 2, 224, b + 4, FL), -1.0); c.rect(a, 206, b, 224, "wood", 3.0); grain(c, c.box(a, 208, b, 224), 81, .4, 20, 4)
    for x, w in ((a + 11, 38), (a + 55, 42)):                               # 椅子底下的暖气：两片铁百叶，一片掉了漆
        c.rect(x, 210, x + w, 223, "iron", 2.6); edge(c, x, 210, x + w, 223, 1.0, -1.2, .6); c.rect(x + 2, 212, x + w - 2, 221, "iron", 2.0, .5); rusty(c, c.box(x, 210, x + w, 223), x, .42)
        for y in (213, 216, 219): c.rect(x + 2, y, x + w - 2, y + 1, "iron", 3.2); n = noise(H, W, 11, 9, x + y); c.shade(c.box(x + 2, y, x + w - 2, y + 1) & (n > .2), 1.1)
    cuts = [a + 5, a + 31, a + 56, a + 82, b - 5]
    for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):                      # 靠背四格，每格鼓着，中间一颗扣子
        q = c.round(c.blob([(x0 + 1, 170), (x0 + 6, 167), (x1 - 6, 167), (x1 - 1, 170), (x1, 184), (x1 - 1, 194), (x0 + 1, 194), (x0, 184)], 5), "leather", 3.5 + (i == 2) * .4, 5, contact=False); m = (x0 + x1) // 2; n = noise(H, W, 8, 6, 90 + i); c.shade(q & (n > .3), .5); c.shade(q & (n < -.35), -.5)
        for dx, dy in ((-9, -8), (9, -8), (-9, 9), (9, 9)): c.shade(c.path([(m, 180), (m + dx, 180 + dy)]) & q, -.9)
        c.put(c.box(m - 1, 179, m + 1, 181), "brass", 5)
    c.rect(a + 3, 164, b - 3, 168, "wood", 5.6); edge(c, a + 3, 164, b - 3, 168, 1.3, -1.6); grain(c, c.box(a + 3, 165, b - 3, 167), 83, .6, 16, 2)
    for i, (x0, x1) in enumerate(((a + 5, a + 38), (a + 38, a + 73), (a + 73, b - 5))):          # 坐垫三块，中间那块塌下去
        s = 2 if i == 1 else 0; q = c.round(c.blob([(x0 + 1, 195), (x0 + 8, 193), ((x0 + x1) / 2, 193 + s), (x1 - 8, 193), (x1 - 1, 195), (x1, 203), (x1 - 2, 207), (x0 + 2, 207), (x0, 203)], 5), "leather", 4.0, 4, contact=False); n = noise(H, W, 10, 4, 95 + i); c.shade(q & (n > .3), .5); c.shade(q & (n < -.3), -.6)
        if i == 1: c.shade(q & c.disc((x0 + x1) / 2, 195, 12, 3), -1.1); [c.shade(c.path([((x0 + x1) / 2 + d, 197), ((x0 + x1) / 2 + d * 1.5, 203)]) & q, -.9) for d in (-9, 7)]
        c.shade(q & (c.Y > 204), -.6)
    c.shade(c.box(a + 5, 192, b - 5, 194) & (c.m == M["leather"]), -.7)
    for x in (a, b - 6):                                                     # 扶手：木头，头上磨圆、磨白
        q = c.round(c.area([(x, 186), (x + 6, 186), (x + 6, 226), (x, 226)]), "wood", 4.4, 2); q = c.round(c.blob([(x - 2, 184), (x + 3, 180), (x + 8, 184), (x + 7, 189), (x - 1, 189)]), "wood", 5.6, 2); c.shade(q & (c.Y < 184), 1.2)
def floor(c):
    """地板：长条木板，磨得发亮，门口一条踩白，几串湿脚印。水和反光在 reflect() 里"""
    c.rect(0, FL, W, H, "floor", 3.6); r = rng(31); y = FL + 3; row = 0
    while y < H:
        h = (6, 11, 7, 9, 10)[row % 5]; x = -int(r.integers(0, 90))
        while x < W:
            w = int(r.integers(70, 150)); s = c.box(x, y, x + w, min(H, y + h)); c.l[s] += r.uniform(-.55, .45) - row * .22; c.cy[s] = y + h / 2; grain(c, s, int(x + 200 + row * 40), .5, 30, 2.6)
            if 0 <= x + w - 1 < W: c.l[y:y + h, x + w - 1] -= .8
            if y + h - 1 < H: seam(c, c.box(x, y + h - 1, x + w, y + h), 180 + row, -.8, -.05)
            q = c.box(x, y, x + w, y + 1); seam(c, q, 190 + row, .5, .1); speck(c, s, 195 + row + x, .45); c.ny[q & (noise(H, W, 37, 41, 190 + row) > .1)] = -.4; x += w
        y += h; row += 1
    c.rect(0, FL, W, FL + 3, "floor", 5.4); c.ny[FL, :] = -.6; c.l[FL, :] += .5; c.l[FL + 2, :] -= 2.0
    for d in DOORS:                                                         # 门口：防滑铜条，踩白的一片
        for k, (rx, ry, v) in enumerate(((50, 26, .7), (36, 18, .7), (22, 11, .6))): n = noise(H, W, 11, 4, d + k) * .24; q = (((c.X - d - 6) / rx) ** 2 + ((c.Y - FL) / ry) ** 2 + n < 1) & (c.Y > FL + 2); c.shade(q, v, "floor")
        for i in range(3): y = FL + 6 + i * 4; c.rect(d - 24, y, d + 24, y + 2, "brass", 4.2 - i * .5); c.l[y, d - 24:d + 24] += 1.3; n = noise(H, W, 8, 30, d); c.shade(c.box(d - 24, y, d + 24, y + 2) & (n > .1), .9)
def gangway(c, side):
    """车厢接头：木隔断、橡皮风挡一褶一褶，再过去是下一节的黑"""
    f = (lambda x: x) if side < 0 else (lambda x: W - 1 - x); box = lambda a, y0, b, y1: c.box(min(f(a), f(b - 1)), y0, max(f(a), f(b - 1)) + 1, y1)
    c.put(box(0, 6, 22, FL), "iron", .6); 
    for i, x in enumerate((0, 5, 10, 15)):
        q = box(x, 34, x + 5, FL - 2); c.put(q, "iron", 1.6 + i * .3); n = noise(H, W, 4, 24, 110 + i); c.shade(q & (n > .3), .5); q = box(x + (1 if side < 0 else 2), 34, x + (2 if side < 0 else 3), FL - 2); c.shade(q, 1.5); c.nx[q] = side * -.7; c.shade(box(x + 4, 34, x + 5, FL - 2), -1.4)
    c.put(box(0, 28, 20, 34), "iron", 3); c.shade(box(0, 28, 20, 29), 1.4)
    q = box(20, 6, 27, FL); c.put(q, "wood", 5.2); grain(c, q, 113, .5, 3, 30); c.shade(box(20, 6, 21, FL), -1.3); c.shade(box(25, 6, 26, FL), .8); c.nx[box(25, 6, 27, FL)] = .7 if side < 0 else -.7
    for y in (60, 120, 188): X = min(f(21), f(24)); c.rect(X, y, X + 4, y + 8, "brass", 4.4); edge(c, X, y, X + 4, y + 8, 1.4, -1.4)
def route(c, cx, at=.7):
    """另一扇门上头：线路灯条。从左到右是探监区、金融街、法务街，和线路图一样，走过的亮着，要到的那站在闪；没有字，三语共用。at 0..1 是从金融街往法务街开到哪了，-1 全灭（游戏里另外点亮）"""
    a, b = cx - 50, cx + 50
    for x in (a + 10, b - 12): c.rect(x, 40, x + 3, 54, "iron", 3.4); c.l[40:54, x] += 1.4; screw(c, x, 42, 6)
    c.shade(c.box(a + 2, 74, b + 4, 78), -1.3); c.rect(a, 54, b, 74, "iron", 4.0); edge(c, a, 54, b, 74, 1.8, -1.6, .8); pane(c, a + 3, 57, b - 3, 71, cx); rusty(c, c.box(a, 70, b, 74), cx + 7, .5)
    X = [a + 14, cx, a + 86]; c.rect(X[0], 63, X[2], 65, "brass", 3.4, .5); at_ = max(0, at); go = X[1] + (X[2] - X[1]) * at_; c.rect(X[1], 63, go, 65, "lamp", 6.4, 0) if at_ else 0
    for i, x in enumerate(X): on = at_ > 0 and (i == 1 or (i == 2 and at_ > .8)); c.put(c.disc(x, 64, 4.2, 4.2), "brass", 4.4, .6); c.put(c.disc(x, 64, 2.8, 2.8), "lamp" if on else "glass", 8.6 if on else 2.6, 0); c.l[62, int(x) - 1:int(x) + 1] += 1.4
def build(sign="", open_=(0., 0.), at=.7):
    """没打光的整节车厢"""
    c = K(W, H); ceiling(c); wall(c); ads(c); floor(c); [window(c, i) for i in range(5)]; blind(c, 0, 84, 0); blind(c, 1, 71, 0); blind(c, 3, 98, 0); blind(c, 4, 74, 0)
    [door(c, d, o) for d, o in zip(DOORS, open_)]; gangway(c, -1); gangway(c, 1); poster_plate(c, 145 - 14, 118) if 0 else None; bench(c); rail(c)
    [lamp(c, x, p > 0) for x, p in LAMPS]; route(c, DOORS[0], at); board(c, DOORS[1], sign); [pole(c, x) for x in (199, 583)]; return c
STRAPS = [(47, 33), (68, 31), (113, 34), (216, 32), (240, 34), (304, 31), (345, 33), (368, 31), (430, 34), (470, 32), (506, 33), (603, 31), (626, 34), (671, 32)]
def straps(c, clock, pull, way=1, still=False):
    """拉环：皮带钉在横杆上，越往下甩得越远。每根慢半拍，不齐着晃"""
    for i, (x, n) in enumerate(STRAPS):
        A = 2.6 * math.sin(clock * 5.2 * way + i * .55) + 1.3 * math.sin(clock * 8.3 + i * 1.7) * .6 + pull * 7; A = 0 if still else A; c.rect(x - 2, RAIL - 1, x + 3, RAIL + 4, "leather", 3.6); c.l[RAIL - 1, x - 2:x + 3] += 1.4
        for y in range(n - 11): u = round(x + A * (y / n) ** 1.15); c.rect(u - 1, RAIL + 4 + y, u + 1, RAIL + 5 + y, "leather", 4.6); c.l[RAIL + 4 + y, u - 1] += .9
        Y = RAIL + n - 7; ring = c.area([(u - 1, Y), (u + 1, Y), (u + 5, Y + 8), (u + 4, Y + 10), (u - 4, Y + 10), (u - 5, Y + 8)]); hole = c.area([(u, Y + 3), (u + 2, Y + 7), (u - 2, Y + 7)]); c.round(ring & ~hole, "canvas", 6.0, 1, .9, False); c.l[Y + 10, u - 4:u + 5] -= 1; c.rect(u - 1, Y - 2, u + 1, Y + 1, "brass", 6)
    return c
def seats(c): [seat(c, x, f) for x, f in ((40, 1), (206, 1), (321, -1), (519, -1), (686, -1))]; return c
