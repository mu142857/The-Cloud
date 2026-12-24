"""陶瓦镇其余几块里归这边的 17 件 → art/sand_town/小物件/（和槐树下的放一起）。宽高照 docs/砂岩星球/陶瓦镇其余部分.json。
注意：../小物件.py 重跑会先清空文件夹，所以要排在它后面跑（../全出.sh 已经排好）。"""
import sys; from pathlib import Path; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
import 小物件 as S; from 小物件 import *
T_ = json.loads((ROOT / 'docs/砂岩星球/陶瓦镇其余部分.json').read_text()); S.WANT.update({p['id']: (p['w'], p['h']) for p in T_['props']}); S.WANT['焦叔的小床'] = (44, 9); W_ = S.WANT
HAY = Mat(.75, .080, 86, 0); REDM = Mat(.50, .080, 36, 0)
def fit(n, mk):                                         # mk(w, h) 画在 Pad 上，左右各留 2、上留 4；超出的裁掉，不够就报
    w, h = W_[n]; s = mk(w, h)
    I = s['i']; ys, xs = np.nonzero(I >= 0); a, b_, c = xs.min(), ys.min(), ys.max()
    if xs.max() - a + 1 > w: I[:, a + w:] = -1
    if c - b_ + 1 > h: I[:c - h + 1] = -1
    out(n, s)
def stuff(m, amp=1.1, up=3.): return lambda p, cx, y, r: p.put((np.abs(p.X - cx) < r - .4) & (p.Y > y - 1.6) & (p.Y < y + up * np.sqrt(np.clip(1 - ((p.X - cx) / r) ** 2, 0, 1)) + .8 * wave(p.X, 2.2, 3)), m, np.round(amp * wave(p.X + .7 * p.Y, 2.2, 4) + .6 - 1. * (p.X > cx + r * .5)))
def pail(w, h, fill, m, up=2.6, bail=False):            # 木桶：箍两道铁
    p = Pad(w + 6, h + 6); c = p.w / 2; H = h - up; p.lathe(c, 0, [(0, w * .42), (H, w / 2)], c0(OLDW, L=m), paint=lambda y, t, q: [((np.abs(q - .22) < .07) | (np.abs(q - .76) < .07), SOOT.new(L=.50), .2), (np.abs(np.mod(t * 2.3 + .2, 1) - .5) < .09, c0(OLDW, L=m), -.9)]); fill(p, c, H, w / 2 - 1.2); return p.spr()
def crate(w, h, m, planks=3, straps_=(), lid=True, latch=None, seed=0):      # 木箱：横板、角上的立条、盖沿
    p = Pad(w + 4, h + 4); X, Y = p.X - 2, p.Y; e = .35 * wave(Y, 5, seed); q = (X > e) & (X < w + .35 * wave(Y, 6, seed + 1) * 0 - 0 * e) & (Y < h); ph = h / planks; j = np.floor(Y / ph); r = cellrand(j.astype(int), 3, seed); p.put(q, m, np.round((r - .5) * 1.6 + .7 * wave(X + 17 * j, 9, seed + 2) - 1.2 * (np.mod(Y, ph) < 1) + .5 * (np.mod(Y, ph) > ph - 1.2)))
    for x in (0, w - 4): p.put(q & (X > x) & (X < x + 4), m.new(L=m.L + .035), .8 - 1.7 * (X > x + 3) + .4 * wave(Y, 6, seed + 3))
    for x in straps_: p.put(q & (np.abs(X - x) < 1.6), Mat(.50, .055, 46, 0), .7 - 1.2 * (X > x + .6)); p.put(q & (np.abs(X - x) < 1.6) & (np.abs(Y - h * .62) < 1.2), IRON_, .8)
    if lid: p.put(q & (Y > h - 4), m.new(L=m.L + .05), .9 * (Y > h - 1.2) - .9 * (Y < h - 3) + .4 * wave(X, 8, seed + 4))
    if latch: p.put((np.abs(X - latch) < 2) & (np.abs(Y - h + 5) < 2.2), IRON_, .9 - 1.4 * (X > latch + .5))
    p.dark(q & (Y < 1.4), -.9); p.dark(q & (X > w - 1), -.8); return p, X, Y, q
def stk(n, seed, new):                                  # 码着的瓦：宽要正好，高出一两格的把顶上裁掉
    w, h = W_[n]
    for ex in (0, 1, 2):
        for k in (3, 2):
            for q in np.arange(7, 13, .125):
                for rows in (3, 4, 5, 6, 7):
                    for sd_ in range(seed, seed + 8):
                        s = tiles_stack(k, rows, sd_, new, q); ys, xs = np.nonzero(s['i'] >= 0)
                        if xs.max() - xs.min() + 1 == w and ys.max() - ys.min() + 1 == h + ex: return crop_to(s, w, h)
    raise SystemExit(f'{n} 调不到')
def main():
    out('车马店的水缸', fitjar('车马店的水缸', c0(CLAY, L=.60, C=.066, h=38), P_VAT, paint=lambda y, t, q: drip(c0(T_BURN, L=.56), .60, 6)(y, t, q) + band(.80, .90, T_BUFF, 0, wob=.012)(y, t, q)))
    out('车马店的草料筐', fitw('车马店的草料筐', lambda r, h: basket(r, h, 6, lambda p, cx, y, r_: stuff(HAY, 1.3, 5.5)(p, cx, y, r_)), 11, 14))
    def box1(w, h):                                     # 没人领的货箱：捆着绳，挂一张等人来认的条子
        p, X, Y, q = crate(w, h, c0(OLDW, L=.545, C=.052, h=54), 4, seed=3); p.put(q & (np.abs(X - 11) < 1.2), ROPE.new(L=.66), .5 - 1. * (X > 11.3)); p.put(q & (np.abs(Y - 17 - .05 * (X - 11)) < 1.2), ROPE.new(L=.66), .4); p.put((np.abs(X - 22) < 5.4) & (np.abs(Y - 12) < 3.6), LINEN.new(L=.82, tex=None), .5 * wave(X, 3, 2)); p.dark((np.abs(X - 22) < 3.6) & (np.abs(Y - 13) < .5), -1.6); p.dark((np.abs(X - 21) < 2.4) & (np.abs(Y - 11) < .5), -1.6); return p.spr()
    fit('没人领的货箱', box1); fit('客人的箱子', lambda w, h: crate(w, h, c0(OLDW, L=.545, C=.066, h=38), 2, (6, 18), latch=12, seed=5)[0].spr()); fit('通铺的木箱', lambda w, h: crate(w, h, c0(OLDW, L=.63, C=.044, h=66), 3, latch=15, seed=8)[0].spr())
    fit('车马店的料桶', lambda w, h: pail(w, h, lambda p, c, H, r: stuff(GRAIN, .8)(p, c, H, r), .635)); fit('通铺门口的泥桶', lambda w, h: pail(w, h, lambda p, c, H, r: (stuff(REDM, .7, 3.4)(p, c, H, r), p.put((np.abs(p.X - c - 5 - .3 * wave(p.Y, 5, 2)) < 1.8) & (p.Y > H * .45) & (p.Y < H + 1), REDM, .3)), .60))
    out('通铺门口的水罐', fitjar('通铺门口的水罐', c0(T_BUFF, L=.70), P_JUG, paint=drip(c0(CLAY, L=.60), .70, 4, 0)))
    def rags(p, cx, y, r_): [p.put((np.hypot((p.X - cx - dx) / a, (p.Y - y - dy) / b_) < 1) & (p.Y > y - 1.5), m, np.round(1.2 * wave(p.X + p.Y, 3.4, int(a * 3)) + .8 * (p.Y > y + dy))) for dx, dy, a, b_, m in ((-3.4, 0, 6, 4.6, Mat(.61, .058, 34, 0)), (4, 0, 5.4, 5.4, Mat(.565, .036, 268, 0)), (.6, 1.4, 4, 4, c0(LINEN, L=.72, C=.05, h=58)))]
    out('通铺的脏衣筐', fitw('通铺的脏衣筐', lambda r, h: basket(r, h, 4, rags), 9, 12)); out('坯棚的筐', fitw('坯棚的筐', lambda r, h: basket(r, h, 7, lambda p, cx, y, r_: stuff(STRAW_, 1.1, 2.)(p, cx, y, r_), m=TWIG.new(L=.65, C=.06, h=80)), 8, 11))
    def split_(w, h):                                   # 劈好的：一块块三角的柴，白茬朝外，尖朝上尖朝下咬着码
        p = Pad(w + 6, h + 6); r = np.random.default_rng(5); BK = OAK.new(tex=None, L=.44); y = 0.; row = 0; p.put((p.X > 3.6) & (p.X < w + 1.4) & (p.Y < h - 1.6), BK, -.8)
        while y < h - 4:
            x = 2. + (row % 2) * 3; up_ = row % 2 == 0
            while x < w - 2:
                ww, hh = r.uniform(7.4, 12), 6.4; sk_ = r.uniform(-.45, .45); c = (p.X - x - ww / 2) / (ww / 2); t = (p.Y - y) / hh; half = 1.02 - .86 * (t if up_ else 1 - t); c = c - sk_ * (t if up_ else 1 - t); e = np.abs(c) < half; q = e & (t >= 0) & (t < 1) & (p.X > 2) & (p.X < w + 2); f = c0(OLDW, L=.675 + r.uniform(-.035, .035), C=.060, h=62 + r.uniform(-6, 6)); p.put(q, f, np.round(.9 - 1.5 * (c > .2) + .5 * wave(c * 6 + t, 2., int(x * 3)))); p.put(q & (np.abs(c) > half - .22) & (c > 0), BK, .9); p.put(q & ((t < .16) if up_ else (t > .84)), BK, 1.2 if not up_ else .2); x += ww * .62; up_ = not up_
            y += 6.5; row += 1
        return p.spr()
    fit('劈好的柴', split_)
    def logs(w, h):                                     # 没劈的：粗细不一的圆木，树皮还在，年轮朝外
        p = Pad(w + 8, h + 8); r = np.random.default_rng(3)
        for x, y, q in ((7, 6.6, 6.6), (20.4, 6., 6.2), (28., 4., 3.8), (13.6, 17, 6.), (24.6, 15.4, 5.2), (5.4, 16.4, 3.4), (19.4, 23.6, 3.2)): e = np.hypot(p.X - x - 1, p.Y - y) / q * (1 + .05 * wave(np.arctan2(p.Y - y, p.X - x - 1), .6, int(x))); f = c0(OLDW, L=.64 + r.uniform(-.03, .04), C=.055, h=58); p.put(e < 1, OAK.new(tex=None, L=.47), .7 - 1.8 * (p.X - x - 1 > p.Y - y + 1)); p.put(e < .78, f, .8 - 1.2 * (p.X - x - 1 > p.Y - y + 2)); p.put((e < .5) & (e > .34), f, -.8); p.put(e < .14, f, -1.1); p.dark((np.abs((p.X - x - 1) * .8 + (p.Y - y) * .4) < .5) & (e < .7) & (p.X > x + 1), -1.2)
        return p.spr()
    fit('没劈的柴', logs)
    def cot(w, h): p = Pad(w + 4, h + 3); [p.bar(x, 0, x, h - 3, 3, OK_, 0., int(x)) for x in (7, w - 4)]; tabletop(p, 2, w + 2, h, 3.6, c0(OLDW, L=.62)); return p.spr()
    fit('焦叔的小床', cot); out('坯棚的架子', trimrack('坯棚的架子', (9,), 11))
    out('窑里没搬完的瓦一', stk('窑里没搬完的瓦一', 21, .8)); out('窑里没搬完的瓦二', stk('窑里没搬完的瓦二', 33, .3)); out('窑里没搬完的罐', fitjar('窑里没搬完的罐', c0(CLAY, L=.64, C=.088, h=46), P_JAR, paint=drip(Mat(.60, .046, 84, 0), .62, 8, .1), seed=6))
    mine = {n: s for n, s in S.DONE.items()}; print(len(mine), '件；宽高对不上的：', {n: (s, W_[n]) for n, s in mine.items() if s != W_[n]} or '没有'); im = Image.new('RGBA', (sum(s[0] + 8 for s in mine.values()) + 8, 52), (206, 196, 184, 255)); x = 6
    for n, s in mine.items(): im.alpha_composite(Image.open(D / f'{n}.png'), (x, 48 - s[1])); x += s[0] + 8
    im.resize((im.width * 3, 156), 0).save(PRE / '小物件_窑坡.png')
if __name__ == '__main__': main()
