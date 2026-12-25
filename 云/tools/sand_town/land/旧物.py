"""打磨第二轮第 3 件：埋在实土里、看得出是什么的旧东西。一个地方一种，不重样。
每样先在自己的小坐标里画（u 往右、v 往下，中心是 0,0），歪着摆，再让土咬掉一些边、下半截慢慢化进土里。纯正面。"""
from 埋物 import *; from PIL import ImageDraw
def q_(v, n=4): return np.round(np.clip(v, 0, 1) * n) / n
def 管(u, hw, l):                                        # 圆的东西：左上受光，右下背光，分五档
    t = u / np.maximum(hw, .5); return l + .070 * q_(np.clip(-.15 - t, 0, .8) / .8, 2) - .065 * q_(np.clip(t - .15, 0, .85) / .85, 3)
def 缸(u, v, r, X, Y, w=96, h=118):
    t = v / h + .5; hw = w / 2 * np.interp(t, [0, .05, .09, .17, .36, .55, .80, 1], [.58, .60, .46, .50, .92, 1., .74, .40]); m = (np.abs(u) < hw) & (t > 0) & (t < 1); l = 管(u, hw, .315)
    for a in (.24, .42, .70): l = l + .035 * (np.abs(t - a) < .011) - .045 * (np.abs(t - a - .024) < .011)
    k = np.floor((u / hw * 1.35 + 9) * 4); l = l - .028 * ((np.abs(t - .33) < .035) & (np.mod(u + 40 * np.abs(t - .33) * np.where(np.mod(np.floor(u / 9), 2) > 0, 1, -1), 9) < 1.6)); l = l + .04 * (t < .05) - .05 * ((t > .05) & (t < .09))
    c = 9 * wave(v, 13, 21) + 4 * wave(v, 5, 22) + .22 * v + 6; l = np.where((np.abs(u - c) < 1.0 + .7 * (np.abs(v) < 12)) & (t > .17) & (t < .86), .215, l); g = np.hypot((u + 16 + 5 * wave(v, 11, 23)) / 17, (v - 12 + 4 * wave(u, 9, 24)) / 14) < 1; l = np.where(g, .218, l); l = np.where(g & ~np.roll(np.roll(g, -2, 0), -2, 1), .375, l); return m, l, EARTH
def 碗摞(u, v, r, X, Y):
    m = np.zeros(u.shape, bool); l = np.full(u.shape, .3)
    for cx, n, w, lean, b in ((-30, 6, 46, .10, 40), (22, 8, 38, -.06, 40)):
        for i in range(n)[::-1]:                         # 从上往下画：上头的碗坐在下头的碗里，只露一圈口沿
            y = b - i * 9.5; x = cx + lean * (i * 9.5) ** 1.35 * .4 + r.uniform(-1.2, 1.2); t = (v - y + 18) / 18; hw = w / 2 * np.interp(t, [0, .35, .7, .86, 1], [1, .92, .60, .36, .40]); o = (np.abs(u - x) < hw) & (t >= 0) & (t < 1); L_ = 管(u - x, hw, .325 + r.uniform(-.018, .018)); L_ = np.where(t < .14, L_ + .050, np.where(t < .25, L_ - .055, L_)); m |= o; l = np.where(o, L_, l)
    return m, l, EARTH
def 烟囱(u, v, r, X, Y, n=150, w=46):
    e0 = -n / 2 + 7 * wave(np.floor(v / 7) * 7., 7, 31) + 5; e1 = n / 2 + 9 * wave(np.floor(v / 7) * 7., 7, 32) - 6; hw = w / 2 * (1 - .10 * (u / n + .5)); m = (np.abs(v) < hw) & (u > e0) & (u < e1); j = np.floor(u / 8.); f = u - j * 8; g = np.mod(v + (np.mod(j, 2)) * 8, 16); l = 管(v, hw, .310) + (cellrand(j, np.floor((v + np.mod(j, 2) * 8) / 16), 33) - .5) * .040 - .035 * ((f < 1) | (g < 1)) * (bn(X, Y, 19, 11, 34) > -.3)
    for a in (-38, 30): b = np.abs(u - a) < 3.2; m |= b & (np.abs(v) < hw + 2.4); l = np.where(b & (np.abs(v) < hw + 2.4), 管(v, hw + 2, .345) - .05 * (u - a > 1.8), l)
    return m, l, EARTH
def 船(u, v, r, X, Y, n=196, d=40):
    s = u / (n / 2); top = -d * .42 - d * .62 * np.abs(s) ** 2.6; bot = d * .5 * np.sqrt(np.clip(1 - np.abs(s) ** 3.2, 0, 1)) - d * .55 * np.abs(s) ** 5 - .0 * u; br = np.interp(u, [-98, 8, 22, 40, 60, 78, 98], [0, 0, 13, 24, 19, 30, 30]) + 2 * wave(u, 5, 41); hull = (np.abs(s) < 1) & (v > top + br) & (v < bot); t = (v - top) / np.maximum(bot - top, 1); k = np.floor(t * 4.); f = t * 4 - k; l = .325 - .024 * k + (cellrand(np.floor((u + 31 * k) / 46), k, 42) - .5) * .034 + .045 * (f < .14) - .055 * (f > .88) - .02 * (s > .45); l = np.where((np.mod(u + 31 * k, 46) < 1.2), l - .05, l)
    rib = np.zeros(u.shape, bool)
    for x in (18, 37, 56, 74): rib |= (np.abs(u - x - .10 * v) < 2.0) & (v > top - 5 + 3 * wave(np.array(float(x)), 3, 43)) & (v < bot - 3)
    q = rib & ~hull; l = np.where(q, .275 + .05 * (np.mod(u, 3) < 1.3), l); st = (np.abs(u + 95 - .16 * (v + 34)) < 3.1) & (v > -56) & (v < -6); l = np.where(st, .36 - .06 * (u + 95 - .16 * (v + 34) > .8), l); w = hull & (np.abs(t - .06) < .075); l = np.where(w, .385, l); return hull | q | st, l, WOOD
def 锚(u, v, r, X, Y):
    sh = (np.abs(u) < 3.3 + .02 * (v + 40)) & (v > -40) & (v < 34); bar = (np.abs(v + 31 - .03 * u) < 2.9 - .02 * np.abs(u)) & (np.abs(u) < 27); ring = np.abs(np.hypot(u, v + 47) - 7.4) < 2.0; a = np.hypot(u, v + 12); arm = (np.abs(a - 46) < 4.2 - .055 * np.abs(u)) & (v > 10); m = sh | bar | ring | arm
    for s in (-1, 1): p, q = s * u - 39, v - 8; m |= (p * .5 + q * .86 > -11) & (p * .5 + q * .86 < 8) & (np.abs(p * .86 - q * .5) < 7.5 * np.clip((p * .5 + q * .86 + 11) / 14, 0, 1))
    e = m & ~np.roll(np.roll(m, 1, 0), 1, 1); d = m & ~np.roll(np.roll(m, -2, 0), -2, 1); return m, .315 + .075 * e - .06 * d + .02 * (bn(X, Y, 7, 7, 51) > .2) - .025 * (bn(X, Y, 9, 6, 52) > .3), EARTH
def 车(u, v, r, X, Y):
    m = np.zeros(u.shape, bool); l = np.full(u.shape, .3)
    def add(q, t):
        nonlocal m, l; e = q & ~np.roll(q, 1, 0); l = np.where(q, t + .05 * e, l); m = m | q
    add((np.abs(v + 25 - .02 * u) < 4) & (u > -74) & (u < 52), .315 - .04 * (np.mod(u + 5 * wave(v, 9, 61), 41) < 1.2)); add((np.abs(v + 34 - .02 * u) < 2) & (u > -70) & (u < 48) & (np.mod(u, 60) > 9), .30)
    for x in (-66, -36, -4, 26, 46): add((np.abs(u - x) < 1.9) & (v > -37) & (v < -22), .32)
    add((np.abs(v + 22 + .16 * (u - 52)) < 2.3) & (u >= 50) & (u < 98 + 4 * wave(v, 3, 62)), .33); d = np.hypot(u + 8, v); a = np.arctan2(v, u + 8)
    for i in range(8):
        if i == 2: continue
        t = i * math.pi / 4 + .22; x, y = (u + 8) * math.cos(t) + v * math.sin(t), -(u + 8) * math.sin(t) + v * math.cos(t); add((np.abs(y) < 1.8) & (x > 4) & (x < 30), .30 + .05 * (math.sin(t) < 0))
    q = (np.abs(d - 32) < 3.7) & ~((a > 1.25) & (a < 1.9)); add(q, .315 + .05 * ((u + 8) * -.5 - v > 10) - .035 * ((u + 8) * .5 + v > 14) - .05 * (np.mod(a * 6 / math.pi * 2 + .2, 4) < .12)); add(d < 6.5, .345 - .05 * (d < 2.4)); return m, l, WOOD
def 陶管(u, v, r, X, Y):
    m = np.zeros(u.shape, bool); l = np.full(u.shape, .3)
    for x, dy, n in ((-104, 0, 62), (-40, 0, 62), (32, 7, 58), (92, 9, 54)):
        o = (u > x - 1) & (u < x + n) & (np.abs(v - dy) < 13); c = (u >= x + n - 10) & (u < x + n) & (np.abs(v - dy) < 16.5); l = np.where(o, 管(v - dy, 13, .310 + r.uniform(-.015, .015)), l); l = np.where(c, 管(v - dy, 16.5, .340) - .06 * (u - x - n + 10 < 1.6), l); m |= o | c
    jag = (u > 18 + 5 * wave(v, 5, 71)) & (u < 34 + 4 * wave(v, 6, 72)); m &= ~jag; g = (np.hypot((u - 62) / 12, (v + 1) / 7) + .3 * wave(u, 5, 73) < 1); l = np.where(g & m, .215, l); return m, l, EARTH
def 贝(u, v, r, X, Y, R=54):
    a = np.arctan2(u, -(v - 34)); d = np.hypot(u, v - 34); ed = R * 1.25 * (1 - .20 * np.abs(a) ** 2.2) + 2.6 * np.abs(np.sin(a * 5.6)); m = (np.abs(a) < 1.22) & (d < ed) & (d > 4); f = np.mod(a * 11.2 / math.pi + .5, 1); l = .325 + .045 * (f < .38) - .050 * (f > .74) - .030 * (np.mod(d / ed * 5 + .15 * np.cos(a * 11.2), 1) < .10) * (d > 20) - .03 * (a > .45) + .03 * (d > ed - 3); ear = (np.abs(u) < 19 - .4 * np.abs(v - 32)) & (v > 25) & (v < 38); l = np.where(ear & (d < 22), .335 - .04 * (np.abs(u) < 5), l); return m | ear, l, EARTH
def 水车(u, v, r, X, Y, R=70):
    v = v - 30; d = np.hypot(u, v); a = np.arctan2(v, u); m = np.zeros(u.shape, bool); l = np.full(u.shape, .3)
    def add(q, t):
        nonlocal m, l; l = np.where(q, t + .05 * (q & ~np.roll(q, 1, 0)), l); m = m | q
    for i in range(12):
        t = -math.pi + i * math.pi / 6 + .1; x, y = u * math.cos(t) + v * math.sin(t), -u * math.sin(t) + v * math.cos(t)
        if i % 2 == 0: add((np.abs(y) < 2.1) & (x > 6) & (x < R - 8), .295)
        if i not in (4, 9): add((np.abs(y) < 2.0) & (x > R - 12) & (x < R + 13), .345); add((np.abs(y) < 6.5) & (x > R + 4) & (x < R + 13), .325)
    add((np.abs(d - R + 6) < 3.4) & ~((a > -1.0) & (a < -.72)), .315 + .04 * (u < -10) - .035 * (u > 30)); add((np.abs(d - R + 22) < 2.0) & ~((a > -2.3) & (a < -2.0)), .30); return m, l, WOOD
def 箱(u, v, r, X, Y, w=62, h=46):
    m = (np.abs(u) < w / 2) & (np.abs(v) < h / 2) & ~((u > 6 + 4 * wave(v, 5, 81)) & (v < -9 + 5 * wave(u, 6, 82) - .3 * (u - 20))); k = np.floor((v + h / 2) / 9.3); f = np.mod(v + h / 2, 9.3); l = .325 + (cellrand(k, 1, 83) - .5) * .04 - .055 * (f < 1.2) + .03 * ((f >= 1.2) & (f < 2.4)) - .02 * (bn(X, Y, 15, 3, 84) > .3)
    for a in (-25, 25): b = np.abs(u - a) < 3.2; l = np.where(b, .375 - .06 * (u - a > 2), l)
    q = np.abs(v + .62 * u) < 3; l = np.where(q & (np.abs(u) < 22), .355 - .05 * (v + .62 * u > 1.8), l); return m, l, WOOD
def 埋(B, clip, f, x, y, seed, tilt=0., eat=.5, sink=.045, flip=1, scale=1., up=0., 实=0.):
    """把一样东西埋进土里。eat 边上让土咬掉多少，sink 下半截暗下去多少。实 有多立体：左上受光、右下背光，边上压一圈影子。"""
    r = np.random.default_rng(seed); W, c = win(B, clip, x - 125, y - 100, x + 125, y + 100); X, Y = W.X, W.Y; dx, dy = X - x, Y - y; u, v = (dx * math.cos(tilt) + dy * math.sin(tilt)) * flip / scale, (-dx * math.sin(tilt) + dy * math.cos(tilt)) / scale; m, l, pal = f(u, v, r, X, Y); hh = np.abs(dy[m]).max(); s = np.clip(dy / hh, -1, 1)
    if 实:
        g = np.asarray(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(2.2)), float) / 255; e = np.roll(np.roll(g, -2, 0), -2, 1) - np.roll(np.roll(g, 2, 0), 2, 1); l = .305 + (l - .305) * (1 + .7 * 实) + 实 * np.round(np.clip(e, -.8, .8) * 5) / 5 * .115; q = c & ~m; dim(W, q & grow(m, 5) & (np.roll(np.roll(m, 5, 0), 4, 1) | np.roll(m, 3, 0)), .040 * 实)
    n = bn(X, Y, 25, 13, seed) + .4 * bn(X, Y, 7, 5, seed + 1); m = m & c & ~(n > 1.05 - eat * .75 * np.clip(s + .55, 0, 1.4)); out = c & ~m; near = grow(m, 3) & out; dim(W, near & (np.roll(np.roll(m, 3, 0), 2, 1) | (dy > 0)), .026); soil = soilL(W); l = l + up - sink * np.clip(s, 0, 1) + .010 * (bn(X, Y, 17, 9, seed + 2) > .35); k = np.round(np.clip((s - .25) / .75 + .3 * n, 0, .75) * 4) / 4; l = l + (np.minimum(soil + .012, l) - l) * k; L(W, m, np.maximum(l, .205), pal, 0)
if __name__ == '__main__':
    B = Board(0, 0, 1000, 560); L(B, B.flat | True, .235 + .012 * (bn(B.X, B.Y, 90, 12, 5) > .1), EARTH); c = B.flat | True
    for i, (f, t) in enumerate(((缸, -.5), (碗摞, .1), (烟囱, .12), (船, -.08), (锚, .4), (车, .1), (陶管, .06), (贝, -.35), (水车, 0.), (箱, .3))): 埋(B, c, f, 130 + 245 * (i % 4), 95 + 185 * (i // 4), 900 + i, t)
    Image.fromarray(B.a[..., :3]).resize((2000, 1120), 0).save(sys.argv[1])
