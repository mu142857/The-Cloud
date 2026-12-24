"""房子里、门前、拉坯铺屋顶上能拿、能变的东西，一件一张 → art/sand_town/小物件/<名字>.png。
宽高照 docs/砂岩星球/槐树下.json（四边裁到刚好，最下面一行 = 脚底）；对不上会报出来。街上其余的东西归 sand-land。"""
from 房库 import *
D = OUT / '小物件'; WANT = {p['id']: (p['w'], p['h']) for p in json.loads((ROOT / 'docs' / '砂岩星球' / '槐树下.json').read_text())['props']}; WANT.update({'大坑的凳子': (12, 10), '二坑的凳子': (12, 10), '小职员的凳子': (12, 10), '瓦匠家靠墙的长梯': (11, 128)}); DONE = {}
c0 = lambda m, **k: m.new(tex=None, **k); IRON_ = Mat(.62, .012, 260, 0); FOAM = Mat(.88, .012, 220, 0); SACK = Mat(.745, .044, 78, .4); GRAIN = Mat(.78, .085, 80, 0); TOP = c0(OLDW, L=.64)
LAND = {'屋顶晾坯架', '屋顶湿罐', '拉坯铺门口的罐', '银行门口的花缸'}      # 这四件归 land/ 画，这里不出
def out(n, spr):
    if n in LAND: return
    im = prop_png(spr)[0]; bb = im.getbbox(); im = im.crop(bb); im.save(D / f'{n}.png'); DONE[n] = im.size
def fitjar(n, m, P, w=None, h=None, post=None, **k):     # 车出来的罐子：半径和高微调到正好那么大
    w, h = w or WANT[n][0], h or WANT[n][1]
    for dh in (0, -.5, .5, -1, 1, -1.5, 1.5, -2):
        for dr in (0, -.25, .25, -.5, .5, -.75, .75, -1):
            s = jar(w / 2 + dr, h + dh, m, P, **k); a = s['i'] >= 0; ys, xs = np.nonzero(a)
            if xs.max() - xs.min() + 1 == w and ys.max() - ys.min() + 1 == h: return s
    raise SystemExit(f'{n} 调不到 {w}×{h}')
def crack(s, pts, staples=(), m=SOOT):                   # 裂缝：一根连着的折线；锔钉：跨在缝上的小铁片
    I, K = s['i'], s['k']; h = I.shape[0]; ys, xs = np.nonzero(I >= 0); x0, y1 = xs.min(), ys.max(); s['mat'] = list(s['mat']) + [IRON_]; j = len(s['mat']) - 1; Q = set()
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = int(max(abs(c - a), abs(d - b)) * 2) + 1
        for t in range(n + 1): Q.add((round(a + (c - a) * t / n), round(b + (d - b) * t / n)))
    for a, b in Q: K[y1 - b, x0 + a] -= 2.2
    for a, b in staples:
        for i in (-1, 0, 1): I[y1 - b, x0 + a + i] = j; K[y1 - b, x0 + a + i] = 1.4 - .9 * i; K[y1 - b + 1, x0 + a + i] -= 1.
    return s
def tabletop(p, x0, x1, y, h=3, m=TOP): p.put((p.X > x0) & (p.X < x1) & (p.Y > y - h) & (p.Y < y), m, .5 * wave(p.X, 8, int(x1)) + .9 * (p.Y > y - 1) - .9 * (p.Y < y - h + 1))
def legs(p, xs, y, w=3): [p.bar(x, 0, x, y, w, OK_, 0., int(x)) for x in xs]
def sack(p, cx, y, w, h, m=SACK, seed=0, tie=0):         # 装满的麻袋：两头圆，压着的地方鼓出来，几道褶；tie=扎口朝哪边
    r = np.random.default_rng(seed); X, Y = (p.X - cx) / (w / 2), (p.Y - y - h / 2) / (h / 2); q = np.abs(X) ** 3.2 + np.abs(Y + .10 * X * X * (r.uniform(-1, 1))) ** 2.6 < 1; k = 1.7 * (-X * .5 + Y * .75) + .9 * wave(p.X + .7 * p.Y, 5, seed) * (np.abs(X) > .35); p.dark((np.abs(X) < 1) & (Y > -1.25) & (Y <= -.9), -1.2); p.put(q, m, np.round(k)); p.put(q & (np.abs(X - .15 - .2 * r.uniform(-1, 1)) < .16) & (np.abs(Y) < .9), m, np.round(k - .8))
    if tie: ex = cx + tie * w / 2; p.put((np.hypot((p.X - ex) / 2.2, (p.Y - y - h * .62) / 2.6) < 1), m, .6 if tie < 0 else -.6)
def straps(s, w, h):                                     # 背带：两条磨亮的布带从筐沿挂下来
    I, K = s['i'], s['k']; ys, xs = np.nonzero(I >= 0); x0, y0 = xs.min(), ys.min(); s['mat'] = list(s['mat']) + [c0(LINEN, L=.68, C=.05, h=60)]; j = len(s['mat']) - 1; yy, xx = np.mgrid[0:I.shape[0], 0:I.shape[1]]; x, y = xx - x0, yy - y0
    for c, sg in ((w * .32, -1), (w * .66, 1)): z = (I >= 0) & (np.abs(x - c - sg * 1.5 * np.sin(np.pi * np.clip(y / (h * .8), 0, 1))) < 1.3) & (y < h * .8) & (y > 1); I[z] = j; K[z] = .9 - 1.2 * (x[z] > c)
    return s
def fitw(n, mk, lo, hi, st=.5):                          # mk(r, h) 调到正好
    w, h = WANT[n]
    for hh in np.arange(h - 6, h + 3, .5):
        for r in np.arange(lo, hi, st / 2):
            s = mk(r, hh); ys, xs = np.nonzero(s['i'] >= 0)
            if (xs.max() - xs.min() + 1, ys.max() - ys.min() + 1) == (w, h): return s
    raise SystemExit(f'{n} 调不到')
def main():
    D.mkdir(exist_ok=True); [q.unlink() for q in D.glob('*.png')]
    # ---- 缸婆家
    out('大缸', crack(fitjar('大缸', c0(CLAY, L=.615, C=.078, h=38), P_VAT, paint=lambda y, t, q: band(.60, .74, T_BURN, -.2, wob=.01)(y, t, q)), [(8, 34), (10, 28), (8, 22), (12, 16), (11, 10), (14, 6)], [(9, 30), (9, 24), (11, 17), (12, 9)]))
    out('小缸', crack(fitjar('小缸', c0(T_BUFF), P_JAR, paint=drip(c0(BISQ, L=.62, C=.07), .72, 5, .1), seed=2), [(14, 22), (13, 17), (16, 13), (14, 8)], [(14, 19), (15, 13)]))
    out('补好的缸', crack(fitjar('补好的缸', c0(CLAY, L=.63), P_VAT, paint=lambda y, t, q: band(.30, .42, T_BUFF, 0, wob=.02)(y, t, q)), [(6, 28), (8, 23), (6, 18), (9, 12), (8, 5)], [(7, 26), (7, 20), (8, 14), (8, 8)]))
    p = Pad(36, 24); legs(p, (5.5, 26.5), 11); tabletop(p, 1, 31, 14); p.bar(6, 4.4, 26, 4.4, 1.8, OK_); p.lathe(22, 14, pr(P_BOWL, 4.4, 5), c0(LINEN, L=.76)); p.bar(9, 14.5, 9, 19.6, 1.6, OLD_); p.bar(5.4, 17, 12.8, 17, 1.4, OK_); p.put((np.abs(p.X - 14.6) < 2.2) & (p.Y > 14) & (p.Y < 15.8), T_BURN, .8); out('缸婆的桌子', p.spr())
    # ---- 面铺
    p = Pad(40, 24); legs(p, (6, 32), 12); p.bar(6, 5, 32, 5, 2, OK_); tabletop(p, 1, 37, 15); p.lathe(27, 15, pr(P_POT, 3, 4.6), CLAY.new(tex=None)); p.lathe(12, 15, pr(P_BOWL, 3.6, 3.2), c0(LINEN, L=.76)); out('面铺桌子', p.spr())
    p = Pad(34, 30); r = np.random.default_rng(4)        # 柴：粗细不一的圆木头，垒三四层，顶上几根细枝
    for x, y, q in ((5, 4, 4.3), (13.4, 4, 4.4), (21.4, 3.6, 3.8), (26, 3, 3), (9, 10.6, 3.8), (16.6, 10.8, 4.1), (23.6, 9.6, 3.6), (4.4, 11, 3.2), (12.6, 17, 3.5), (19.6, 17, 3.6), (25, 15.6, 2.8), (6.6, 16.6, 3)): e = np.hypot(p.X - x - 1, p.Y - y) / q; m = c0(OLDW, L=.60 + r.uniform(-.03, .05), C=.05, h=56); p.put(e < 1, OAK.new(tex=None), .4 - 1.4 * (p.X - x - 1 > p.Y - y + 1)); p.put(e < .74, m, .9 - 1.3 * (e < .28) - .6 * (p.X - x - 1 > q * .2))
    p.bar(3, 21, 26, 23.4, 1.9, OLD_); p.bar(8, 24.9, 27, 21.6, 1.8, OK_); out('柴垛', crop_to(p.spr(), 28, 26))
    out('面缸', fitjar('面缸', c0(LINEN, L=.73, C=.035), P_VAT, paint=lambda y, t, q: band(.90, 1.1, FOAM, -.2)(y, t, q) + [((q > .62) & (wave(t * 5 + 9, 1.1, 4) > .1 + (0.9 - q) * 2.6), FOAM, .1)]))
    p = Pad(34, 24); legs(p, (6, 24), 13); tabletop(p, 1, 29, 16); p.lathe(9, 16, pr(P_POT, 2.6, 4.4), c0(T_BURN)); out('小职员的桌子', crop_to(p.spr(), 28, 20))
    # ---- 拉坯铺
    out('拉坯铺门口的罐', fitjar('拉坯铺门口的罐', c0(CLAY, L=.63), P_JUG, paint=drip(T_BUFF, .66, 3, .1))); out('晒干的大罐', fitjar('晒干的大罐', c0(BISQ, L=.745), P_JAR, seed=5)); out('屋顶湿罐', fitjar('屋顶湿罐', c0(WET, L=.55), P_JAR, seed=3))
    def wheel(r, h): p = Pad(40, 40); p.lathe(20, 0, [(0, 4), (3, 3.4)], OK_); p.put((np.abs(p.X - 20) < r) & (p.Y > 4) & (p.Y < 7.4), OLD_, 1.2 - 2.4 * (p.X - 8) / 25 + .8 * (p.Y > 6)); p.lathe(20, 7.4, [(0, 2.4), (8, 2.1)], OK_, open_=False); p.put((np.abs(p.X - 20) < 9.6) & (p.Y > 15) & (p.Y < 18), OLD_, 1.4 - 2.4 * (p.X - 11) / 19 + .6 * (p.Y > 17)); p.lathe(20, 18, pr([(0, .7), (.35, 1.), (.7, .82), (1, .9)], 6, h - 18), WET.new(L=.55, **NT), amp=.2); return p.spr()
    out('转盘', fitw('转盘', wheel, 12, 14)); out('坯架', trimrack('坯架', (8, 20), 3)); out('屋顶晾坯架', trimrack('屋顶晾坯架', (7,), 8))
    p = Pad(34, 28); legs(p, (5.5, 24), 11, 3.4); p.bar(5, 4.6, 24, 4.6, 2, OK_); tabletop(p, 1, 29, 14, 3.4); q = lambda cx, w, h: (np.abs(p.X - cx) / w) ** 2.6 + (np.maximum(p.Y - 14, 0) / h) ** 2.4 < 1; [p.put(q(cx, w, h) & (p.Y >= 14), WET.new(L=.54, tex=None), np.round(1.6 - 3. * (p.X - cx + w) / (2 * w) + .9 * (p.Y > 14 + h * .7))) for cx, w, h in ((11, 7.4, 9), (23.6, 4, 5))]; p.put((np.abs(p.X - 10.4) < 7.8 - .3 * np.maximum(p.Y - 20, 0)) & q(11, 7.8, 10.1) & (p.Y > 18 + 1.4 * wave(p.X, 3.6, 2)), c0(LINEN, L=.79), np.round(1.2 * wave(p.X, 3.3, 5) - 1.2 * (p.X > 13))); out('揉泥台', p.spr())
    p = Pad(36, 42); CAB = Mat(.60, .055, 44, .5, (6, 10), None); p.put((p.X > 2) & (p.X < 30) & (p.Y < 36), CAB, .6 - .9 * (p.X > 28) + .8 * (p.X < 3) - .8 * (p.Y < 3) + .5 * wave(p.X * 3, 7, 2)); p.put((p.X > 1) & (p.X < 31) & (p.Y >= 35) & (p.Y < 38), TOP, .9 - .9 * (p.Y < 36)); [p.dark((p.X > a) & (p.X < c) & (p.Y > 5) & (p.Y < 32) & ((p.X < a + 1) | (p.Y > 31)), -1.6) for a, c in ((4, 15), (17, 28))]; [p.dark((p.X > a) & (p.X < c) & (p.Y > 5) & (p.Y < 32) & ((p.X > c - 1) | (p.Y < 6)), 1.2) for a, c in ((4, 15), (17, 28))]; [p.put(np.hypot(p.X - x, p.Y - 19) < 1.2, SOOT.new(L=.46), 0) for x in (13, 19)]; p.put((p.X > 23) & (p.X < 29 + .5 * wave(p.Y, 3, 2)) & (p.Y > 24 + wave(p.X, 3, 3)) & (p.Y < 36.6), ROSE.new(L=.70), .9 * wave(p.X, 2.6, 5)); out('楼上的柜子', p.spr())
    # ---- 瓦匠家
    out('没铺的瓦', stackto('没铺的瓦', 4, 14, .5)); out('屋里的瓦', stackto('屋里的瓦', 3, 7, .4))
    p = Pad(34, 26); [p.bar(x0, 0, x1, 10, 2.6, OK_) for x0, x1 in ((3.4, 6), (26.6, 24))]; tabletop(p, 1, 29, 13, 3.2); tilepile(p, 9, 13, 2, [T_NEW, T_BUFF], 10, 4); p.bar(16, 13.9, 24, 13.9, 1.8, OK_); p.put((np.abs(p.X - 16.4) < 1.9) & (p.Y > 13) & (p.Y < 17.4), SOOT.new(L=.50), .8 - 1.2 * (p.X > 17)); out('工具凳', crop_to(p.spr(), 28, 20))
    p = Pad(20, 132); q = c0(OLDW); r = np.random.default_rng(1); y = 6.
    while y < 123: p.bar(2, y, 10, y + r.uniform(-.6, .6), 2.2, q, .3); y += r.uniform(9, 11)
    for x, h in ((2.5, 126), (10.5, 128)): p.bar(x, 0, x, h, 3., q, 0.)
    out('瓦匠家靠墙的长梯', crop_to(p.spr(), 11, 128))
    # ---- 漂姐家
    def tub(w, h, cloth_, foam): p = Pad(w + 8, h + 8); c = p.w / 2; H = h - 4; p.lathe(c, 0, [(0, w * .43), (H, w / 2)], c0(OLDW, L=.63), paint=lambda y, t, q: [((np.abs(q - .2) < .07) | (np.abs(q - .74) < .07), SOOT.new(L=.50), .2), (np.abs(np.mod(t * 2.7 + .2, 1) - .5) < .09, c0(OLDW, L=.63), -1.)]); x = p.X - c; top = H + 3.1 * np.sqrt(np.clip(1 - (x / (w * .43)) ** 2, 0, 1)) + .7 * wave(x, 3, w); p.put((np.abs(x) < w * .43) & (p.Y >= H - .4) & (p.Y < top), foam, 1. - 1.2 * (x > w * .2) - .8 * (p.Y < H + .8)); cx, m = cloth_; p.put((np.abs(x - cx) < 3.6 + .4 * wave(p.Y, 3, 2)) & (p.Y < H + 1.6) & (p.Y > H - 6 + 1.2 * wave(x, 3, 5)), m, np.round(1.4 * wave(x, 2.6, 4))); return p.spr()
    out('洗衣盆', crop_to(tub(30, 18, (6, Mat(.655, .058, 322, 0)), FOAM), 30, 18)); out('木盆', crop_to(tub(28, 18, (-6, c0(LINEN, L=.83)), Mat(.505, .034, 282, 0)), 28, 18))
    def heap(p, cx, y, r_): [p.put((np.hypot((p.X - cx - dx) / a, (p.Y - y - dy) / b_) < 1) & (p.Y > y - 1.5), m, np.round(1.2 * wave(p.X + p.Y, 3.4, int(a * 3)) + .8 * (p.Y > y + dy))) for dx, dy, a, b_, m in ((-3, 0, 6, 4.4, c0(LINEN, L=.80)), (4, 0, 5.4, 5.2, Mat(.505, .034, 282, 0)), (0, 1.6, 4, 4, c0(ROSE, L=.68)))]
    out('脏衣筐', fitw('脏衣筐', lambda r, h: basket(r, h, 3, heap), 10, 12))
    # ---- 银行
    p = Pad(26, 30); G1 = Mat(.60, .075, 124, 0); g = np.random.default_rng(2); p.lathe(12, 0, pr(P_POT, 7.4, 12), Mat(.70, .030, 150, 0), paint=band(.55, .70, c0(LINEN, L=.80)))
    for a, l, w in ((-1.1, 11, 3), (-.65, 13, 3.2), (-.15, 13, 3.4), (.35, 12.6, 3.2), (.8, 12, 3), (1.2, 10.6, 2.8)): u = (p.X - 12) * math.sin(a) + (p.Y - 11) * math.cos(a); v = (p.X - 12) * math.cos(a) - (p.Y - 11) * math.sin(a); p.put((u > 0) & (u < l) & (np.abs(v) < w * np.sin(np.pi * np.clip(u / l, 0, 1)) ** .7), G1, .9 - 1.7 * (v > 0) - .5 * (a > .5))
    [p.put(np.hypot(p.X - x, p.Y - y) < 2, Mat(.80, .06, 30, 0), .9 - 1.2 * (p.X > x + .5)) for x, y in ((8.6, 20.4), (15.4, 22))]; out('银行门口的花缸', crop_to(p.spr(), 20, 24))
    p = Pad(46, 30); CT = Mat(.615, .040, 60, .4, (7, 9)); p.put((p.X > 2) & (p.X < 40) & (p.Y < 23), CT, .4 + .5 * wave(p.X * 2.6, 6, 3) - .9 * (p.Y < 3) + .8 * (p.X < 3) - .9 * (p.X > 39)); p.put((p.X > 1) & (p.X < 41) & (p.Y >= 22) & (p.Y < 26), TOP, .8 - 1.1 * (p.Y < 23.2)); [(p.dark((p.X > a) & (p.X < c) & (p.Y > 6) & (p.Y < 19) & ((p.X < a + 1) | (p.Y > 18)), -1.3), p.dark((p.X > a) & (p.X < c) & (p.Y > 6) & (p.Y < 19) & ((p.X > c - 1) | (p.Y < 7)), 1.1)) for a, c in ((5, 18), (21, 37))]; out('柜台', p.spr())
    # ---- 粮水铺
    def sacks(n, L_): p = Pad(WANT[n][0] + 6, WANT[n][1] + 6); [sack(p, *a, seed=i, m=SACK.new(L=.745 + (.02, -.03, 0, .035)[i % 4], h=(78, 70, 84, 74)[i % 4], tex=None), tie=t) for i, (*a, t) in enumerate(L_)]; return p.spr()
    out('粮袋', crop_to(sacks('粮袋', [(9, 0, 17, 16, 0), (24, 0, 15, 15, 0), (15.6, 14, 20, 13, 1), (15, 26, 12, 9, 0)]), 30, 34)); out('粮袋堆左', crop_to(sacks('粮袋堆左', [(17, 0, 32, 13, 0), (16, 11, 29, 12, 1), (18, 21.6, 28, 12, -1), (16, 32, 24, 12.6, 1)]), 32, 44)); out('粮袋堆中', crop_to(sacks('粮袋堆中', [(17, 0, 32, 13, 0), (18, 11.4, 29, 12, -1), (16, 22, 29, 12, 1), (18, 32.6, 27, 12, -1), (16, 43, 22, 13.4, 1)]), 32, 56))
    def vat(n, m, pm, lid=5):
        w, h = WANT[n]; s = fitjar(n, m, P_VAT, w, h - lid, paint=pm); p = Pad(w + 8, h + 6); I = s['i']; ys, xs = np.nonzero(I >= 0); a = slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1); p.M = list(s['mat']); p.I[p.h - (h - lid):p.h, 4:4 + w] = I[a]; p.K[p.h - (h - lid):p.h, 4:4 + w] = s['k'][a]; c = 4 + w / 2; p.put((np.abs(p.X - c) < w / 2 - .6) & (p.Y >= h - lid) & (p.Y < h - lid + 3), TOP, .9 - 1.8 * (p.X > c + 5) - .7 * (p.Y < h - lid + 1)); p.put((np.abs(p.X - c) < 3) & (p.Y >= h - lid + 3) & (p.Y < h), OK_, .7 - 1.2 * (p.X > c + 1)); return p.spr()
    out('大水缸', vat('大水缸', c0(CLAY, L=.61, C=.07, h=36), lambda y, t, q: band(.64, .80, T_BUFF, 0, wob=.012)(y, t, q))); out('屋里的水缸', vat('屋里的水缸', c0(T_BURN, L=.60, C=.05), lambda y, t, q: band(.30, .40, BISQ, 0, wob=.012)(y, t, q) + drip(c0(T_GREY), .74, 7)(y, t, q)))
    # ---- 驼叔家
    out('旧背筐', straps(fitw('旧背筐', lambda r, h: basket(r, h, 5, m=TWIG.new(L=.62)), 10, 12), 22, 26)); out('小背筐', straps(fitw('小背筐', lambda r, h: basket(r, h, 8, m=TWIG.new(L=.66, C=.07, h=78)), 9, 11), 20, 18)); out('大背筐', straps(fitw('大背筐', lambda r, h: basket(r, h, 2, m=TWIG.new(L=.58, C=.06, h=64)), 11, 13), 24, 30))
    # ---- 赶鸟人家
    p = Pad(28, 24); p.lathe(12, 0, [(0, 7.6), (14, 9.6)], c0(OLDW, L=.64), paint=lambda y, t, q: [((np.abs(q - .24) < .08) | (np.abs(q - .8) < .08), SOOT.new(L=.50), .2)]); x = p.X - 12; p.put((np.abs(x) < 8.6) & (p.Y > 13.4) & (p.Y < 14 + 3.6 * np.sqrt(np.clip(1 - (x / 8.6) ** 2, 0, 1)) + .6 * wave(x, 2.4, 3)), GRAIN, .9 - 1.4 * (x > 2) + .8 * wave(x + p.Y, 1.6, 4)); e = np.hypot(x / 9.4, (p.Y - 13.6) / 6.4); p.put((e < 1) & (e > .82) & (p.Y > 14), OK_, .5 - 1.2 * (x > 0)); out('鸽食桶', crop_to(p.spr(), 20, 20))
    p = Pad(34, 24); legs(p, (5.5, 24.5), 12); tabletop(p, 1, 29, 15); p.bar(5.5, 5, 24.5, 5, 1.8, OK_); p.lathe(10, 15, pr(P_BOWL, 4, 3.4), c0(T_BUFF)); p.put((np.abs(p.X - 21) < 4.2) & (p.Y >= 15) & (p.Y < 18.4 + 1.4 * np.sqrt(np.clip(1 - ((p.X - 21) / 4.2) ** 2, 0, 1))), Mat(.76, .075, 66, 0), .9 - 1.6 * (p.X > 22.4)); out('数哥的桌子', crop_to(p.spr(), 28, 20))
    # ---- 凳子
    for n, k in (('大坑的凳子', 0), ('二坑的凳子', 1), ('小职员的凳子', 2)): p = Pad(18, 14); [p.bar(a, 0, c, 7, 2.4, OK_) for a, c in ((2.4 + .4 * (k == 1), 3.4), (11.4, 10.6))]; p.put((p.X > 1) & (p.X < 13) & (p.Y > 6.8) & (p.Y < 10), c0(OLDW, L=(.62, .60, .66)[k]), .9 - 1.4 * (p.Y < 8) + .5 * wave(p.X, 4, k)); out(n, p.spr())
    bad = {n: (s, WANT[n]) for n, s in DONE.items() if s != WANT[n]}; print(len(DONE), '件；宽高对不上的：', bad or '没有')
def crop_to(s, w, h):                                    # 差一两格时把顶上或两边多出来的裁掉；不够就原样，让上面报出来
    I = s['i']; ys, xs = np.nonzero(I >= 0); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; ex = x1 - x0 - w
    if 0 < ex <= 2: I[:, x0:x0 + ex // 2] = -1; I[:, x1 - (ex - ex // 2):] = -1
    if 0 < y1 - y0 - h <= 2: I[:y1 - h] = -1
    return s
def trimrack(n, sh, seed):
    w, H = WANT[n]
    for sd_ in range(seed, seed + 40):
        for hh in range(H, H - 16, -1):
            if hh - 5 - sh[-1] < 11: break
            s = rack(sd_, w - 4, hh, sh); ys, xs = np.nonzero(s['i'] >= 0)
            if ys.max() - ys.min() + 1 == H and abs(xs.max() - xs.min() + 1 - w) <= 1: return crop_to(s, w, H)
    raise SystemExit(f'{n} 调不到 {xs.max() - xs.min() + 1}')
def stackto(n, k, seed, new):
    w, h = WANT[n]
    for q in np.arange(7, 12, .125):
        for rows in (3, 4, 5, 6):
            for sd_ in range(seed, seed + 12):
                s = tiles_stack(k, rows, sd_, new, q); ys, xs = np.nonzero(s['i'] >= 0)
                if (xs.max() - xs.min() + 1, ys.max() - ys.min() + 1) == (w, h): return s
    raise SystemExit(f'{n} 调不到')
if __name__ == '__main__':
    main(); L_ = sorted(DONE); w = sum(DONE[n][0] + 8 for n in L_) // 2 + 40; im = Image.new('RGBA', (w, 200), (206, 196, 184, 255)); x, y = 6, 64
    for n in L_:
        if x + DONE[n][0] > w - 4: x, y = 6, y + 66 if y < 100 else y
        if n.endswith('长梯'): continue
        im.alpha_composite(Image.open(D / f'{n}.png'), (x, y - DONE[n][1])); x += DONE[n][0] + 8
    im.resize((w * 3, 600), 0).save(PRE / '小物件.png')
