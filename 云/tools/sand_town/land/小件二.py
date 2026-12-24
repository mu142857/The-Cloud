"""「槐树下」以外归地形这边的 29 件小物件 → art/sand_town/陶瓦镇/<块>/props/。宽高照 陶瓦镇其余部分.json，不用改数据。"""
from 镇 import *; import 小件 as P_; from 小件 import *
INFO = {p['id']: p for p in T2['props']}; P_.SZ = SZ = {k: (p['w'], p['h']) for k, p in INFO.items()}; DONE = []
def block(p):
    x = p['x']
    if p['at'] == 'shai' and x < 3400: return 'sand_shaichang'
    return 'sand_zhenxi' if x < 1960 else 'sand_yaopo' if x < 5060 else 'sand_tukeng'
def save(n, spr):
    im = prop_png(spr)[0]; p = INFO[n]
    if im.size != SZ[n]: print(f'{n} 要 {SZ[n]}，画出来 {im.size}')
    d = TOWN / block(p) / 'props'; d.mkdir(parents=True, exist_ok=True); C = dict(under=(.385, .034, 24), dock=(.50, .034, 50), guapeng=(.50, .034, 50), shai=(.60, .046, 46)).get(p['at'], (.545, .048, 44)); im.save(d / f'{n}.png'); foot_shadow(im, C).save(d / f'{n}_影.png'); DONE.append((n, d))
P_.save = save
def shear(spr, f):                                      # 把一件东西按行推歪：f(离地高) = 往右几格
    I, K = spr['i'].copy(), spr['k'].copy(); h = I.shape[0]
    for y in range(h): d = int(round(f(h - 1 - y))); I[y] = np.roll(I[y], d); K[y] = np.roll(K[y], d)
    return dict(spr, i=I, k=K)
def basket(n, M, seed, fill=None, taper=.80, hole=None, rim=2.4):      # 荆条筐：一道一道横着编，立筋隔几根露一下；装的东西堆出口沿
    w, h = SZ[n]; p = Pad(w + 8, h + 6); c = p.w / 2; top = h if fill is None else h - fill[1]; t = np.clip(p.Y / top, 0, 1); r = (w / 2) * (taper + (1 - taper) * t ** .8) + .35 * wave(p.Y, 5, seed); x = p.X - c
    if fill:
        q = (np.abs(x) < w / 2 - 1.2) & (p.Y > top - 2) & (p.Y < h - (fill[1] + .4) * (np.abs(x + fill[2]) / (w / 2)) ** 2.2 - .5 * (1 + wave(p.X, 4, seed + 1))); p.put(q, fill[0], .5 - 1.6 * np.clip(x / (w / 2), 0, 1) + 1. * bnoise(p.X, p.Y, 4, 3, seed + 2)); p.put((np.abs(x + fill[2]) < .8) & (p.Y > h - 3) & (p.Y < h), fill[0], .9)
    b = (np.abs(x) < r) & (p.Y > 0) & (p.Y < top - (.9 * (1 + wave(p.X, 6, seed + 3)) if fill else 0)); j = np.floor(p.Y / 2.6); i = np.floor(p.X / 4.2 + .5 * (j % 2)); p.put(b, M, .9 - 2.3 * np.clip((x / r + .6) / 1.6, 0, 1) + .9 * (cellrand(i, j, seed) - .5) - .9 * (np.mod(p.Y, 2.6) < .9)); p.put(b & (p.Y > top - rim), M.new(L=M.L + .05), .8 - 1.6 * (x > r * .3)); p.dark(b & (np.abs(p.Y - top + rim) < .6), -1.1)
    if hole: hx, hy, hr = hole; q = np.hypot((p.X - c - hx) / hr, (p.Y - hy) / (hr * .8)) + .3 * bnoise(p.X, p.Y, 3, 3, seed + 4) < 1; p.put(q & b, Mat(.38, .034, 34, 0), .2); [p.bar(c + hx + a, hy + hr * .9, c + hx + a + d, hy + hr * e, 1.3, M, .7) for a, d, e in ((-3, 1, .1), (1.4, -.6, .35))]
    save(n, p.spr())
def sack(n, M, seed, neck, slump=0., mark=None, salt=False):      # 麻袋：坐在地上底下鼓出来，扎口的那头歪着
    w, h = SZ[n]
    for dw in (0, .5, -.5, 1, -1, 1.5):
        p = Pad(w + 10, h + 6); c = p.w / 2; y = p.Y / h; a = np.interp(y, [0, .06, .28, .55, .74, .82, .87, .93, 1.], [.86, .97, 1., .90, .60 + slump * .2, neck, neck * .9, neck * 1.7, neck * 1.5]) * (w + dw) / 2; off = slump * 7 * np.clip(y - .4, 0, 1) ** 1.3; x = p.X - c - off + slump * 1.2; b = (np.abs(x) < a + .5 * wave(p.Y, 7, seed)) & (p.Y > 0) & (p.Y < h - .4 * (1 + wave(p.X, 3, seed)) * (y > .9)); u = x / np.maximum(a, 1); p.put(b, M, 1.2 - 2.7 * np.clip((u + .55) / 1.55, 0, 1) + .9 * wave(p.X + .5 * p.Y * np.sign(x), 5.2, seed + 1) * np.clip(y * 1.6, .25, 1)); p.dark(b & (y > .60) & (y < .82) & (np.mod(u * 3.1 + .3, 1) < .26), -1.1); p.put(b & (np.abs(y - .845) < .03), HEMP.new(L=.50), .4 - 1.2 * (u > .3)); p.dark(b & (p.Y < 1.6), -1.1)
        if mark: q = b & (np.hypot((p.X - c + 1) / 6.4, (p.Y - h * .36) / 5.6) < 1) & (np.hypot((p.X - c + 1) / 4.6, (p.Y - h * .36) / 3.8) > 1); p.put(q, mark, .3 - 1.4 * np.clip(u, 0, 1))
        if salt: p.put(b & (bnoise(p.X, p.Y, 5, 4, seed + 7) > .30 + .8 * y), M.new(L=.84, C=.010), .4 - 1.4 * np.clip(u, 0, 1))
        if prop_png(p.spr())[0].size == (w, h): break
    save(n, p.spr())
def melon(n, L_, h_, seed, lump=0., stripe=7.):         # 瓜：条纹顺着瓜弯，着地那面黄一块
    w, h = SZ[n]; p = Pad(w + 8, h + 6); c = p.w / 2; ry = (h - 2) / 2; yc = ry; x = (p.X - c) / (w / 2 + .1); squash = 1 + lump * .22 * np.clip(-x, -1, 1); y = (p.Y - yc * 1.) / (ry * squash) + (1 - squash) * .9; q = x * x + y * y; b = (q < 1) & (p.Y > 0); M = Mat(L_, .070, h_, 0); lat = np.clip(x / np.sqrt(np.clip(1 - y * y, .05, 1)), -1, 1); th = np.arcsin(lat); sh = 2.0 * (.55 - x * .85 + y * .75) - 1.3; p.put(b, M, sh); st = np.abs(np.mod(th * stripe / 3.14 + .25 * wave(p.Y, 3, seed) + .5, 1) - .5) < .17; st &= q < .80; p.put(b & st, Mat(L_ - .11, .062, h_ + 9, 0), sh); p.put(b & (q < .95) & (((x + .12) / .36) ** 2 + ((p.Y - 1) / (h * .20)) ** 2 < 1), Mat(.72, .075, 92, 0), sh + .4); k = c + (3 if lump else 1); p.bar(k, h - 3.4, k + 2.4, h - .5, 1.7, Mat(.52, .06, 110, 0), .3); save(n, p.spr())
def drying(n, seed, wet, gaps, fallen=None):            # 晒着的瓦坯：一片靠一片斜立着，底下垫着薄板。湿的发暗，先干的发白
    w, h = SZ[n]; p = Pad(w + 8, h + 6); r = np.random.default_rng(seed); x0 = 4.; WB = OLDW.new(L=.62, tex=None); p.put((p.X > x0) & (p.X < x0 + w) & (p.Y > 1.2) & (p.Y < 3), WB, .3 + .5 * wave(p.X, 13, seed)); [p.put((p.X > x0 + a) & (p.X < x0 + a + 7) & (p.Y > 0) & (p.Y < 1.6), ROCKG.new(L=.60), .2 - .7 * (p.X > x0 + a + 4)) for a in (5, 38 + seed, 71 - seed, 97)]
    x = x0 + 1.; i = 0; tall = False
    while x < x0 + w - 8:
        if any(a < x - x0 < b for a, b in gaps): x += 2; continue
        t = (x - x0) / w; d = np.clip((t if wet > 0 else 1 - t) + r.normal() * .10, 0, 1); M = Mat(.575 + .12 * d, .050 - .014 * d, 40 + 14 * d, .2, (4, 3)); L_ = r.uniform(9.6, 10.6); lean = r.uniform(3.8, 5.4); hh = h - 3.02 if i == 0 else min(h - 3.05, L_) - (1.4 if r.uniform() < .22 else 0); p.poly([(x, 3), (x + 4.6, 3), (x + 4.6 + lean, 3 + hh), (x + lean, 3 + hh)], M, r.uniform(-.3, .3)); m = p.I >= 0; e = (p.X - x) - (p.Y - 3) * lean / hh; q = (p.Y > 3) & (p.Y < 3 + hh) & (e > 0) & (e < 4.8); p.dark(q & (e < 1.1), .9); p.dark(q & (e > 3.4), -1.); p.dark(q & (p.Y > 2 + hh), .6); x += r.uniform(3.4, 4.5); i += 1
    if fallen: a, l = fallen; p.put((p.X > x0 + a) & (p.X < x0 + a + l) & (p.Y > 3) & (p.Y < 6 - .5 * (np.abs(p.X - x0 - a - l / 2) > l / 2 - 2)), Mat(.66, .044, 48, .2, (4, 3)), .5 - 1.2 * (p.Y < 4)); p.dark((np.abs(p.X - x0 - a - l * .6) < .6) & (p.Y > 3) & (p.Y < 6), -1.8)
    p.I[(p.X > x0 + w) | (p.X < x0)] = -1; save(n, p.spr())
def heap(n, M, seed, tool=None, tilt=.1, drygrain=None):
    w, h = SZ[n]; p = Pad(w + 8, h + 6); c = p.w / 2; x = (p.X - c) / (w / 2 + .2); hh = h - (5 if tool else .3); top = hh * np.clip(1 - np.abs(x + tilt * (1 - x * x)) ** 1.8, 0, 1) ** .85 * (1 - .05 * (1 + wave(p.X, 5, seed)) * (np.abs(x) > .15)) + 0; m = (np.abs(p.X - c) < w / 2) & (p.Y < np.maximum(top, 1.3)) & (p.Y > 0); d = top - p.Y
    if tool: W2 = OLDW.new(tex=None); p.bar(c + 3, 5, c + 8.6, h - .5, 2.3, W2, .3)
    p.put(m, M, 1.1 - 2.3 * np.clip(x + .3, 0, 1) - .06 * d + 1. * (d < 1.6) + 1.2 * np.round(bnoise(p.X, p.Y, 6, 4, seed) * 1.2)); r = np.random.default_rng(seed)
    for _ in range(7): a, b, q = c + r.uniform(-.8, .8) * w / 2, r.uniform(1, hh * .5), r.uniform(1.7, 3.2); z = m & (((p.X - a) / q) ** 2 + ((p.Y - b) / (q * .7)) ** 2 < 1); p.dark(z, .8); p.dark(z & (p.X - a - p.Y + b > q * .4), -1.6)
    save(n, p.spr())
if RUN2 := __name__ == '__main__':
    stack('装车台的瓦垛', [10, 11, 9], ms=[[NW, NW, OL], [NW, BF, NW], [NW, T_BURN, OL]], seed=11)
    J('装车台的罐一', CLAY.new(L=.64, C=.084, h=44), P_JAR, multi(band(.60, .70, SLIP, 0), band(.52, .55, CLAY, -1.)))
    J('装车台的罐二', T_BUFF.new(L=.73, amp=.4), P_POT, multi(band(.0, .30, T_BUFF.new(L=.64, C=.05), 0, wob=.03)))
    J('装车台的罐三', GL_.new(L=.50, C=.05), P_JUG, multi(drip(SLIP.new(L=.70), .88, 9), band(0, .2, CLAY.new(L=.58), 0)))
    sack('装车台的盐袋', LINEN.new(L=.76, C=.016, h=80), 3, .26, .10, salt=True); sack('装车台的面袋', HEMP.new(L=.685, C=.042), 5, .30, -.20, mark=Mat(.55, .075, 32, 0))
    tub_('河边的桶', HEMP.new(L=.56), 21, Mat(.45, .040, 92, .3))
    def lying():                                        # 河边的破罐：口缺了一边，肚子上破个洞，根上长了青苔
        n = '河边的破罐'; M = T_GREY.new(L=.60, C=.040, h=52)
        def mk(r, hh):
            p = Pad(int(2 * r + 8), int(hh + 6)); c = p.w / 2; p.lathe(c, .4, pr(P_VAT, r, hh), M, seed=8, paint=multi(band(0, .30, Mat(.48, .046, 112, .4), 0, wob=.04), band(.62, .67, M, -.9))); q = (p.Y > hh - 7 + 1.1 * (p.X - c - 1) * .9 + 1.2 * wave(p.X, 3, 9)) & (p.X < c + 4); p.I[q & (p.X < c - 1.5) & (p.Y > hh - 5.5 + (p.X - c + 9) * .5)] = -1; z = np.hypot((p.X - c - 3.2) / 3.4, (p.Y - hh * .52) / 3.2) + .25 * bnoise(p.X, p.Y, 3, 3, 10) < 1; p.put(z, Mat(.35, .026, 40, 0), 0); p.put((np.hypot((p.X - c - 3.2) / 4.4, (p.Y - hh * .52) / 4.2) < 1) & ~z & (p.I >= 0) & (p.X > c + 3.2), M.new(L=.66), .5); return p.spr()
        fit(n, mk)
    lying()
    stack('街尾晾着的瓦', [5, 6, 3], ms=[[OL, BF], [NW, OL], [T_BURN, OL]], seed=17)
    basket('街尾的坏筐', TWIG.new(L=.60, C=.044), 4, None, .84, (2.6, 9, 6.2))
    drying('晒着的瓦坯一', 1, 1, ((40, 52),), (44, 8)); drying('晒着的瓦坯二', 2, -1, ((70, 97),), (79, 11)); drying('晒着的瓦坯三', 3, 1, ((8, 20), (62, 68)), None); drying('晒着的瓦坯四', 4, -1, ((50, 62),), (53, 9))
    J('晒场的水罐', CLAY.new(L=.60, C=.074, h=36), P_JUG, multi(band(.0, .36, CLAY.new(L=.54, C=.062), 0, wob=.03), band(.60, .63, SLIP, 0)))
    J('坡顶裂了的大罐', T_BUFF.new(L=.72, C=.060, amp=.5), P_VAT, multi(band(.74, .80, T_BUFF, -.9), crackp(-.30, .22, 1., .05), crackp(.62, .55, .98, .045), lambda y, t, q: [((np.abs(t + .02) < .30 - .3 * abs(q - .45)) & (np.abs(q - .45 - .2 * t) < .02), Mat(.42, .04, 24, 0), 0)]))
    def crooked():                                      # 坡顶的歪罐：烧的时候塌了半边，没人要
        n = '坡顶的歪罐'
        for r in np.arange(6.4, 9, .1):
            for hh in (19, 19.5, 20, 18.5):
                s = shear(jar(r, hh, T_BURN.new(L=.57, C=.05), P_JAR, multi(drip(GREENG.new(L=.52), .70, 11)), 11), lambda y: 4.4 * max(0, y / 20 - .25) ** 1.4); im = prop_png(s)[0]
                if im.size == SZ[n]: return save(n, s)
        save(n, s)
    crooked()
    basket('坑沿的土筐', TWIG.new(L=.575, C=.05), 7, (Mat(.60, .062, 42, .4, (5, 4)), 5, 1.5)); basket('坑底的土筐', TWIG.new(L=.55, C=.044, h=60), 9, (Mat(.62, .030, 66, .4, (5, 4)), 6, -2.), .76); basket('瓜棚上的筐', TWIG.new(L=.635, C=.056), 12, (Mat(.57, .066, 118, 0), 6, .5), .82); basket('牛的草料筐', TWIG.new(L=.52, C=.044), 14, (STRAW_.new(L=.62, C=.054), 8, 2), .86)
    heap('坑里的泥堆', Mat(.605, .032, 66, .4, (7, 5)), 5, tilt=-.15); heap('坑底的红泥', Mat(.555, .078, 34, .4, (7, 5)), 8, True, .2)
    melon('大瓜', .60, 122, 3); melon('更大的瓜', .545, 130, 6, stripe=8); melon('歪瓜', .68, 110, 9, lump=1, stripe=6)
    J('老窑的水罐', GL_.new(L=.42, C=.034), P_JAR, multi(band(.60, .72, T_BURN.new(L=.50), 0, wob=.02), crackp(.5, .75, 1.)))
    tub_('扔在洞里的泥桶', IRON.new(L=.38, C=.022, h=36), 31, WET.new(L=.46, C=.046))
    def oldrack():                                      # 旧坯架：右边一条腿断了，上层板子滑下来，剩两只没人要的坯
        n = '旧坯架'; w, h = SZ[n]; p = Pad(w + 10, h + 8); a, b = 5., 5. + w; W_ = OLDW.new(L=.50, tex=None); LG = OAK.new(tex=None, L=.44)
        p.bar(a + 2, 0, a + 2, h - .6, 3.2, LG, .2); p.bar(b - 6, 0, b - 5, h * .62, 3.2, LG, 0); p.bar(b - 5, h * .58, b - 1.6, h * .72, 2.8, LG, -.4); p.poly([(a, 12), (b - 1, 10.4), (b - 1, 13), (a, 14.8)], W_, .3); p.poly([(a + .2, h - 6), (a + .2, h - 3.2), (b - .1, 15.4), (b - 2, 13.4)], W_.new(L=.53), .4); p.dark((p.I >= 0) & (np.abs(p.Y - (h - 6 - (p.X - a) * (h - 20) / w)) < .8) & (p.X > a + 4), -1)
        p.lathe(a + 11, 14.6, pr(P_POT, 5.2, 8), BISQ.new(L=.58), seed=2, amp=.3); q = p.X > a + 24; p.lathe(b - 13, 0.3, pr(P_JAR, 5.6, 9.6), BISQ.new(L=.54), seed=5, amp=.3); p.put((np.abs(p.X - a - 17) < 7 - (p.Y * 1.7)) & (p.Y > 0) & (p.Y < 3.4), BISQ.new(L=.52), .2); p.put((p.X > a + .5) & (p.X < a + 3.6) & (p.Y > h - 1.2) & (p.Y < h), LG, .8)
        for k in range(4): p.put((p.X >= a - 0) & (p.X < a + 1) & (p.Y > 12) & (p.Y < 14), W_, .2)
        p.put((p.X > b - 1.05) & (p.X < b) & (p.Y > 11) & (p.Y < 13), W_, -.8); save(n, p.spr())
    oldrack()
    miss = [n for n, p in INFO.items() if n not in [d[0] for d in DONE]]; print(len(DONE), '件；归 sand-houses 的：', len(miss))
    im = Image.new('RGBA', (760, 104), (*from_lch(.66, .040, 50)[:3], 255)); x, y = 8, 46
    for n, d in DONE:
        q = Image.open(d / f'{n}.png')
        if x + q.width > 750: x, y = 8, y + 50
        im.alpha_composite(Image.open(d / f'{n}_影.png'), (x, y - q.height)); im.alpha_composite(q, (x, y - q.height)); x += q.width + 11
    im.resize((im.width * 3, im.height * 3), 0).save(TP / '小物件合集.png')
