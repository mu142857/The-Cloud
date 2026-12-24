"""街上、屋顶、竹架、地窖里能变的小物件，一件一张 → props/<名字>.png，影子 <名字>_影.png。宽高就是 槐树下.json 里写的，不用改数据。
每只罐子的样子和颜色都不一样，因为是不同的人、不同的窑烧的；坯是没烧的，发灰发潮。"""
from 浮雕 import *
RUN = __name__ == '__main__'      # 小件二.py 借用这里的画法，被借用时不重画
SZ = {p['id']: (p['w'], p['h']) for p in D_['props']}; PROPS.mkdir(exist_ok=True)
def save(n, spr):
    im, sh, _ = prop_png(spr); w, h = SZ[n]
    if im.size != (w, h): print(f'{n} 要 {w}x{h}，画出来 {im.width}x{im.height}')
    at = next(p for p in D_['props'] if p['id'] == n)['at']; im.save(PROPS / f'{n}.png'); foot_shadow(im, dict(under=(.385, .034, 24), roof=(.565, .040, 44)).get(at, (.565, .044, 40))).save(PROPS / f'{n}_影.png')
def foot_shadow(im, C):                                 # 影子：左上角和本体对齐，往下多 2 行、往右多几列。正面看影子只落在脚下那条面上，往右拖；不透明，颜色照脚下的面压暗
    w, h = im.size; feet = np.nonzero(np.array(im)[-4:, :, 3].any(0))[0]; f0, f1 = feet.min(), feet.max() + 1; ex = int(min(h * .34, 11)); d = np.zeros((h + 2, w + ex, 4), np.uint8)
    d[h, f0:min(w + ex, f1 + ex)] = (*from_lch(*C)[:3], 255); d[h + 1, f0 + 2:min(w + ex, f1 + ex // 2)] = (*from_lch(*C)[:3], 255); return Image.fromarray(d)
def fit(n, make, r=None, h=None):                       # 自动试半径和高，正好填满 w×h
    w, H_ = SZ[n]; best = None
    for rr in np.arange(w / 2 - 2.2, w / 2 + .6, .25):
        for hh in np.arange(H_ - 2, H_ + 1.6, .5):
            s = make(rr, hh); im = prop_png(s)[0]; e = abs(im.width - w) + abs(im.height - H_)
            if best is None or e < best[0]: best = (e, s)
            if e == 0: return save(n, s)
    save(n, best[1])
def J(n, m, prof, paint=None, **k): fit(n, lambda r, h: jar(r, h, m, prof, paint, sd(n) % 99, **k))
GL_ = Mat(.44, .040, 46, .3, (5, 6)); SLIP = Mat(.76, .036, 74, .3); GREENG = Mat(.56, .045, 120, .3)
def crackp(th0, q0, q1, w=.06): return lambda y, t, q: [((np.abs(t - th0 - .16 * np.sin(q * 11)) < w) & (q > q0) & (q < q1), Mat(.38, .04, 24, 0), 0.)]
def multi(*fs): return lambda y, t, q: [z for f in fs for z in f(y, t, q)]
if RUN: J('等着补的缸', CLAY.new(L=.60, C=.082), P_VAT, multi(band(.80, .86, CLAY.new(L=.60, C=.082), -1.1), band(.68, .73, CLAY.new(L=.60, C=.082), .8, wob=.01), crackp(.25, .30, 1.), lambda y, t, q: [((np.abs(t - .28) < .09) & ((np.abs(q - .52) < .025) | (np.abs(q - .72) < .025)), IRON.new(L=.45, C=.02, h=40), .6)]))
if RUN: J('拉坯铺门口的罐', BISQ.new(L=.68, C=.062), P_JUG, multi(drip(GL_, .80, 3), band(.50, .55, SLIP, 0)))
def flowers():                                          # 银行门口的花缸：灰陶缸，里头一丛天竺葵，全镇唯一天天有人浇的花
    n = '银行门口的花缸'; w, h = SZ[n]; M = T_GREY.new(L=.62, C=.030, amp=.4); LF, FL = Mat(.53, .062, 128, 0), Mat(.68, .10, 18, 0)
    for r in np.arange(w / 2 - 2.6, w / 2, .15):
        p = Pad(w + 8, h + 6); c = p.w / 2; p.lathe(c, .4, pr(P_VAT, r, 14.5), M, seed=5, paint=multi(band(.52, .58, M, -1.), band(.22, .28, M, -.9)))
        for x, y, q in ((-5, 16, 3.6), (5.4, 16.4, 3.4), (.5, 18.6, 4), (-2.6, 14.8, 3), (3, 14.6, 3)): d = np.hypot(p.X - c - x, (p.Y - y) * 1.15) + .9 * wave(p.X * 1.7 + p.Y, 2.6, 3); p.put(d < q, LF, 1.1 * np.sign(y + .8 - p.Y) * -1 + .9 * (p.X < c + x))
        for x, y in ((-6, 18.6), (-1.6, 22.2), (3, 20.6), (6.6, 18), (.6, 17)): d = np.hypot(p.X - c - x, p.Y - y); p.put((d < 1.75) & (p.Y < h), FL, 1.1 * (p.Y > y) - .6)
        im = prop_png(p.spr())[0]
        if im.size == (w, h): break
    save(n, p.spr())
if RUN: flowers()
if RUN: J('屋顶湿罐', WET.new(L=.52), P_POT, multi(band(.86, 1., WET, .5), band(.44, .48, WET, -.9)))
if RUN: J('竹架上的罐一', CLAY.new(L=.63, C=.085, h=46), P_JAR, band(.62, .74, SLIP, -.2, wob=.015))
if RUN: J('竹架上的罐二', GL_.new(L=.47), P_POT, multi(band(.0, .22, CLAY.new(L=.58), 0, wob=.03)))
if RUN: J('竹架上的罐三', T_BUFF.new(L=.715, amp=.4), P_JUG, multi(drip(GREENG, .84, 5), band(.36, .40, T_BUFF, -.9)))
def broken():                                           # 水洞里的破罐：前面缺了一大块，从豁口看得见里头，暗的；泡过水的下半截发暗
    n = '水洞里的破罐'; M = CLAY.new(L=.555, C=.064)
    def mk(r, hh):
        p = Pad(int(2 * r + 8), int(hh + 6)); c = p.w / 2; p.lathe(c, .4, pr(P_JAR, r, hh), M, seed=4, paint=multi(band(0, .34, M.new(L=.47, C=.045), 0, wob=.02), band(.34, .37, SLIP.new(L=.62), 0, wob=.02))); q = np.array([(-3, 1.1), (-4.4, .80), (-1.2, .70), (-1.8, .52), (2.6, .43), (5.2, .55), (4.4, .68), (7.6, .78), (6, 1.1)]); f = Face((0, 0, 0), (1, 0, 0), (0, 1, 0), [(c + x, y * hh) for x, y in q], M); hole = lambda a, b: f.inside(p.X + a, p.Y + b) & (p.Y < hh - 1.8)
        z = hole(0, 0) & (p.I >= 0); e = (hole(-1.2, 0) | hole(0, 1.2) | hole(1.2, 0)) & ~hole(0, 0) & (p.I >= 0) & (p.Y < hh - 2); p.put(z, Mat(.36, .034, 26, 0), .4 * (p.X > c + 1) - .6 * (p.Y > hh * .8)); p.put(e, M.new(L=.60), .7 - 1.2 * (p.X < c)); return p.spr()
    fit(n, mk)
if RUN: broken()
def pile(p, cx, y, n, m_, w, seed, pitch):               # 和镇库的 tilepile 一样画法，只是每片露多高可以调，好凑到要的高度
    r = np.random.default_rng(seed); p.put((np.abs(p.X - cx) < w / 2) & (p.Y > y - 1) & (p.Y < y + n * pitch - 2), m_[0], .3 - 1.2 * np.clip((p.X - cx) / (w / 2), 0, 1))
    for i in range(n):
        m = m_[r.integers(0, len(m_))]; o = cx + (r.integers(0, 3) - 1) * .5 * (0 < i < n - 1); yy = y + i * pitch; e = yy + w * .40 * np.sqrt(np.clip(1 - ((p.X - o) / (w / 2)) ** 2, 0, 1)); p.put((np.abs(p.X - o) < w / 2) & (p.Y < e) & (p.Y > e - pitch), m, 1.2 - 1.7 * np.clip((p.X - o) / (w / 2), 0, 1) - .8 * (p.Y < e - pitch + 1.))
        if i == 0: p.put((np.abs(p.X - o) < w / 2 - 1.5) & (p.Y <= e - pitch) & (p.Y > yy - 2), m, -1.7)
def stack(n, piles, ms, seed=0):                        # 码好的瓦：一摞摞扣着，高矮不一；piles = 每摞几片
    W_, H_ = SZ[n]; k = len(piles); w = W_ / k + .7; pitch = (H_ + .3 - w * .40) / (max(piles) - 1 + .0)
    for dp in sorted(np.arange(-.5, .51, .04), key=abs):
        for dw in (0, .2, -.2, .4, -.4):
            p = Pad(W_ + 16, H_ + 12); ww = w + dw; st = (W_ - ww) / max(1, k - 1)
            for i in np.argsort(piles): pile(p, 8 + ww / 2 + i * st, 0, piles[i], ms[i % len(ms)], ww, seed * 13 + int(i), pitch + dp)
            im = prop_png(p.spr())[0]
            if im.size == (W_, H_): return save(n, p.spr())
    save(n, p.spr())
NW, OL, BF = T_NEW.new(L=.70, C=.074), T_OLD.new(L=.67, C=.062), T_BUFF.new(L=.74); RAWT, RAWD = WET.new(L=.60, C=.048), BISQ.new(L=.67, C=.044)
if RUN: stack('软瓦坯', [6, 7, 5], ms=[[RAWT, RAWT.new(L=.575)], [RAWT, RAWD]], seed=2); stack('烧好的瓦垛', [9, 11, 10, 8], ms=[[NW, NW, OL], [NW, BF], [NW, T_BURN], [OL, NW]], seed=3); stack('竹架上的瓦坯', [5, 4, 5], ms=[[RAWD, RAWT], [RAWD]], seed=5); stack('横过来的瓦', [4, 3], ms=[[OL, T_BURN], [OL, BF]], seed=7)
def tub_(n, iron, seed, wet=None):                      # 箍桶：一块块木板，两道箍
    w, h = SZ[n]; p = Pad(w + 6, h + 4); c = p.w / 2; t = np.clip(p.Y / h, 0, 1); r = w / 2 - 1.9 + 1.9 * t; x = p.X - c; b = (np.abs(x) < r) & (p.Y < h) & (p.Y > 0); M = OLDW.new(L=.585, C=.046, h=54, tex=None); i = np.floor((x / r + 1) * 3.2 + .2); fx = np.mod((x / r + 1) * 3.2 + .2, 1); p.put(b, M, 1.3 - 2.6 * (x / r + .75) / 1.75 + (cellrand(i, 2, seed) - .5) * 1. - .9 * (fx < .18)); 
    for yy in (h * .26, h * .72): p.put(b & (np.abs(p.Y - yy) < 1.1), iron, .9 - 2.2 * (x / r + .7) / 1.7)
    p.put(b & (p.Y > h - 2), M.new(L=.67), .8 - 1.4 * (x > r * .3))
    if wet: p.put(b & (p.Y < h - 2) & (p.Y > h * .38 + 5 * wave(p.X, 4.6, seed)) & (np.abs(p.Y - h * .72) > 1.1) & (wave(p.X, 5.5, seed + 2) > .1), wet, .8 - 1.8 * (x / r + .7) / 1.7)
    save(n, p.spr())
if RUN: tub_('水桶', IRON.new(L=.45, C=.022, h=40), 3); tub_('泥桶', HEMP.new(L=.58), 8, WET.new(L=.50, C=.050))
def mud():                                              # 一堆和好的泥，插着一把木铲
    w, h = SZ['一堆泥']; p = Pad(w + 6, h + 6); c = p.w / 2; x = (p.X - c) / (w / 2 + .3); top = (h - 5) * np.clip(1 - np.abs(x + .12) ** 1.9, 0, 1) ** .8 + 1.1 * wave(p.X, 5, 2) + .6; M = WET.new(L=.50, C=.050, h=38); m = (np.abs(p.X - c) < w / 2) & (p.Y < np.maximum(top, 1.4)) & (p.Y > 0); d = top - p.Y; W2 = OLDW.new(tex=None); p.bar(c + 5, 6, c + 10.5, h - .6, 2.4, W2, .2); p.bar(c + 7.6, h - 1.4, c + 13, h - 2.2, 2.4, W2, .5)
    p.put(m, M, 1.2 - 2.4 * np.clip(x + .35, 0, 1) - .10 * d + 1.1 * (d < 1.6) + .8 * bnoise(p.X, p.Y, 6, 4, 3)); [p.put(m & (((p.X - a) / r) ** 2 + ((p.Y - b) / (r * .7)) ** 2 < 1), M, k) for a, b, r, k in ((c - 7, 5, 3.6, 1.2), (c + 2, 4, 3, -.8), (c - 1, 9, 2.6, 1.5))]
    save('一堆泥', p.spr())
if RUN: mud()
def ell_(s, x, y, rx, ry, m, k=0.): q = ((s.X - x) / rx) ** 2 + ((s.Y - y) / ry) ** 2 < 1; s.put(q, m, k); return q
Pad.ell = ell_
# 泥块：每一块的样子单独定。kind：码 = 切成方墩码着；整 = 一整坨；球 = 一堆泥球；裂 = 放太久干裂发白；挖 = 被挖走一角
CLAY_ = {1: dict(kind='码', wet=1, cloth='边', ws=(27, 24, 25)), 2: dict(kind='整', wet=2, cloth='包'), 3: dict(kind='裂', wet=-1, cloth=''), 4: dict(kind='码', wet=0, cloth='', board=1, ws=(23, 27, 20)), 5: dict(kind='挖', wet=2, cloth=''),
         6: dict(kind='球', wet=1, cloth=''), 7: dict(kind='整', wet=0, cloth='顶'), 8: dict(kind='码', wet=-1, cloth='', ws=(27, 22, 17)), 9: dict(kind='挖', wet=0, cloth='边'), 10: dict(kind='码', wet=2, cloth='包', ws=(25, 27, 24))}
def clay(i, tall):
    n = f'泥块{i}'; o = CLAY_[i]; w, h = SZ[n]; p = Pad(w + 6, h + 4); g = np.random.default_rng(i * 13); x0, cx = 3., 3 + w / 2; X, Y = p.X, p.Y; wt = o['wet']; M = {-1: Mat(.595, .034, 60, .4, (7, 5)), 0: Mat(.545, .042, 44, .4, (7, 5)), 1: Mat(.510, .046, 34, .4, (7, 5)), 2: Mat(.470, .044, 26, .4, (7, 5))}[wt]; inside = (X > x0) & (X < x0 + w) & (Y < h); body = 0 * X > 1
    def mass(m, u, v, k=0):                              # u 离左右边多远，v 离上下边多远
        p.put(m, M, .1 + k + np.round(bnoise(X, Y, 9, 6, i + 3) * 1.1)); return m
    if o['kind'] == '码':
        ws = o['ws'] if tall else o['ws'][:2]; H_ = h / len(ws)
        for j, wj in enumerate(ws):
            c = cx + (0 if j == 0 else g.uniform(-1, 1) * (w - wj) / 2); a, b = c - wj / 2, c + wj / 2; y0, y1 = j * H_, (j + 1) * H_; tilt = g.uniform(-.05, .05) if j else 0; bite = np.hypot(X - (b if (i + j) % 2 else a), Y - y1) < (5.5 if (i + j) % 3 == 0 else 2.2); u = np.minimum(X - a, b - X) + .5 * wave(Y, 5, i + j); v = np.minimum(Y - y0, y1 - Y + tilt * (X - c) * 2 + .5 * wave(X, 6, i + j)); m = inside & (u > 0) & (v > (0 if j < len(ws) - 1 else -.2)) & (u + v > 1.8) & ~bite; mass(m, u, v, (0, .3, -.3)[j % 3]); p.dark(m & (X - a < 2), 1.1); p.dark(m & (b - X < 2.4), -1.2); p.dark(m & (Y - y0 < 1.4), -1.3); p.dark(m & (y1 - Y < 1.8), 1.); body |= m
            if (i + j) % 2: yy = y0 + H_ * g.uniform(.4, .65); p.dark(m & (np.abs(Y - yy - .12 * (X - c)) < .55) & (X > a + 2) & (X < b - g.uniform(5, 13)), -1.1)      # 钢丝切到一半
    elif o['kind'] in ('整', '裂', '挖'):
        top = h - (1.5 if o['kind'] != '整' else 1) * (np.abs(X - cx) / (w / 2)) ** 4 * 5 - .3 * (1 + wave(X, 7, i)) ; hw = w / 2 - (3.2 * (Y / h) ** 2 if o['kind'] == '整' else 1.4 * Y / h) + .4 * wave(Y, 7, i + 1); u, v = hw - np.abs(X - cx), np.minimum(top - Y, Y + 2); m = inside & (u > 0) & (v > 0) & (u + v > 2)
        if o['kind'] == '挖':                            # 挖走一角，断面是新的，留着手抠的印
            s_ = 1 if i % 2 else -1; cutm = (s_ * (X - cx) > w * .02 + .28 * (h - Y) * -1 + h * .10) & (Y > h * (.42 if tall else .5) + 1.2 * wave(X, 5, i + 4)); face = m & ~cutm & (np.roll(cutm, -s_ * 4, 1) | np.roll(cutm, 3, 0)); m &= ~cutm; mass(m, u, v); p.put(face & m, M.new(L=M.L + .035, C=M.C + .008), .3); p.dark(face & m & (np.mod(X * .8 + Y * .5, 4.2) < 1), -1.)
        else: mass(m, u, v)
        p.dark(m & (cx - X > hw - 2.6), 1.); p.dark(m & (X - cx > hw - 3.4), -1.1); p.dark(m & (top - Y < 2) & (X < cx + w * .3), .9); body = m
        if o['kind'] == '裂':
            for k, (ax, ay, bx, by) in enumerate(((-4, 1., -2, .62), (-2, .62, -7, .38), (-2, .62, 5, .44), (5, .44, 4, .16), (5, .44, 11, .52), (-7, .38, -6, .1))): p.bar(cx + ax, ay * h, cx + bx, by * h, 1.2, M.new(L=.42, C=.03), -.6)
            p.dark(m & (bnoise(X, Y, 6, 5, i + 9) > .4), .9)
            for q in ((cx + 9.5, 1.2, 2.2), (cx - 11, 1, 1.8)): p.ell(q[0], q[1], q[2], q[2] * .7, M, .3)
    else:                                               # 一堆泥球，大小不一
        rows = [(5.2, [(-8.4, 5.4), (2.2, 5.6), (9, 4.6)]), (13., [(-4.2, 5.), (5.4, 4.6)]), (20.4, [(.6, 4.6)])] if not tall else [(5.2, [(-8.4, 5.), (.8, 5.4), (9., 4.4)]), (13.6, [(-7.6, 4.8), (1.6, 4.6), (9, 4.)]), (21.8, [(-4.4, 5.), (4.8, 4.8)]), (30, [(-3.6, 4.6), (4.6, 4.2)]), (41, [(.6, 5.)])]
        for k, (cy, bs) in enumerate(rows):
            for dx, R_ in bs: m = p.ell(cx + dx, cy, R_, R_ * .92, M, 0); q = np.hypot(X - cx - dx, Y - cy) / R_; p.dark(m & (q < .92) & (X - cx - dx - (Y - cy) > R_ * .7), -1.); p.dark(m & (X - cx - dx - (Y - cy) < -R_ * .75), 1.1); body |= m
    C = LINEN.new(L=(.60, .575, .64)[i % 3], C=.030, h=(74, 62, 50)[i % 3])
    if o['cloth'] == '边': bt = h * (.62 if tall else .5) - 2.2 * wave(X, 7, i) + (X - cx) * (.45 if i % 2 else -.4); m = body & (Y > bt); p.put(m, C, .2 + 1.1 * wave(X + .3 * Y, 4.6, i + 6) + .8 * (Y > h - 2) - .9 * (X > x0 + w * .82)); p.dark(body & ~m & (Y > bt - 1.8), -1.1)
    if o['cloth'] == '顶': m = body & (Y > h - 6 - 2 * wave(X, 6, i) - 9 * ((X > cx - 3) & (X < cx + 5))); p.put(m, C, .3 + 1.1 * wave(X, 4.2, i + 6) + .7 * (Y > h - 2)); [p.ell(cx + dx, h - .8 - 1.6, 3, 1.8, ROCKG.new(L=.6), .2) for dx in (-7, 8)]
    if o['cloth'] == '包': p.put(body, C.new(L=C.L - .03), .1 + 1.2 * wave(X - .35 * Y, 5.4, i + 6) + .5 * wave(Y, 9, i) + .9 * (X < cx - w * .36) - 1. * (X > cx + w * .34)); [p.dark(body & (np.abs(q) < .8), -1.6) or p.put(body & (np.abs(q - .9) < .7), HEMP.new(L=.62), .3) for q in (X - cx - 1.5 - .08 * (Y - h / 2), Y - h * .46 - .06 * (X - cx))]      # 整个包着湿布，捆了绳子
    if o.get('board'): p.put(inside & (Y > h - 3) & (Y < h - .2 - .04 * (X - cx)), OLDW.new(L=.64, tex=None), .3 + .6 * (Y > h - 1.4)); p.dark(body & (Y > h - 4.4) & (Y <= h - 3), -1.4)
    save(n, p.spr())
if RUN: [clay(i, SZ[f'泥块{i}'][1] > 40) for i in range(1, 11)]
def rack_():                                            # 屋顶晾坯架：两层板，上面是刚拉好还发暗的，下面是快干的；最上一层露天
    n = '屋顶晾坯架'; w, h = SZ[n]; p = Pad(w + 8, h + 6); A, B = 4., 4. + w; W_ = OLDW.new(tex=None, L=.57); LG = OAK.new(tex=None, L=.50)
    sets = [(3.4, 14.5, [(9.5, 5.2, 9, P_JAR, 0), (21, 5.6, 6.5, P_POT, 0), (33, 6.6, 5.2, P_BOWL, 1), (46.5, 5., 10, P_JUG, 0)]), (17.8, 99, [(8.5, 4.6, 8, P_POT, 2), (19.5, 5., 13, P_JAR, 2), (31.5, 5.6, 7.6, P_POT, 1), (43.5, 4.8, 13.4, P_JUG, 2), (53.6, 3.6, 7, P_JAR, 2)])]
    for x in (A + 2, B - 4): p.bar(x + 1, 0, x + 1, h - 2.2, 3., LG, .2)
    p.put((p.X > A + 2) & (p.X < A + 5) & (p.Y > h - 6) & (p.Y < h), LG, .8); p.put((p.X > B - 5) & (p.X < B - 2) & (p.Y > h - 6) & (p.Y < h - .9), LG, -.2)
    for y, _, js in sets:
        p.put((p.X > A) & (p.X < B) & (p.Y > y - 2.6) & (p.Y <= y), W_, .2 + .5 * wave(p.X, 9, int(y)) + .9 * (p.Y > y - 1) - .9 * (p.Y < y - 1.7))
        for x, r, hh, P, c in js: p.lathe(A + x, y + .1, pr(P, r, min(hh, _ - 1.4)), [BISQ.new(L=.70), T_BUFF.new(L=.71, C=.045), WET.new(L=.545)][c], seed=int(x), amp=.3)
    save(n, p.spr())
if RUN: rack_()
def sheet():                                            # 合集：浅底上排开看边缘，3 倍
    ns = [p['id'] for p in D_['props'] if (PROPS / f"{p['id']}.png").exists()]; rows = [ns[:15], ns[15:]]; W_ = max(sum(SZ[n][0] + 12 for n in r) for r in rows) + 12; im = Image.new('RGBA', (W_, 128), (*from_lch(.66, .040, 50)[:3], 255)); d = np.array(im); d[70:] = (*from_lch(.40, .03, 24)[:3], 255); im = Image.fromarray(d)
    for j, r in enumerate(rows):
        x = 12
        for n in r: q = Image.open(PROPS / f'{n}.png'); y = (62, 122)[j] - q.height; im.alpha_composite(Image.open(PROPS / f'{n}_影.png'), (x, y)); im.alpha_composite(q, (x, y)); x += q.width + 12
    im.resize((im.width * 3, im.height * 3), 0).save(PREV / '小物件合集.png')
if RUN: sheet()
