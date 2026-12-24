"""天、远处的平原、远镇、街面 → art/sand_town/背景/；再把两栋房子和人摆进去 → _preview/定调图、街景。
拼景.py          全部重画
拼景.py 摆       背景不动，只重新摆（房子改过以后用）"""
import sys; from 镇库 import *; from 看 import put
BG = OUT / '背景'; BG.mkdir(exist_ok=True); W, H, GL = 1000, 270, 218; HZ = 170      # GL：房子和人脚下那条地面线；HZ：地平线
Y, X = np.mgrid[0:H, 0:W].astype(float)
def save(a, n): Image.fromarray(a).save(BG / f'{n}.png')
def fill(im, m, c): im[m] = (*c, 255)
def sky():
    im = np.zeros((H, W, 4), np.uint8); t = Y / HZ + .030 * fnoise(X, Y * 3, 130, 60, 5) + .012 * wave(X, 60, 2); R = [(.800, .042, 236), (.822, .040, 232), (.843, .037, 226), (.864, .028, 222), (.882, .018, 220), (.898, .012, 60), (.910, .026, 72), (.918, .038, 80), (.915, .046, 72)]
    lv = np.clip(np.floor(t * len(R)), 0, len(R) - 1).astype(int)
    for i, c in enumerate(R): fill(im, lv == i, from_lch(*c)[:3])
    r = np.random.default_rng(12)                       # 扁云：底平、顶鼓，左上接光，右下一道淡紫影
    for cx, cy, w, h in ((96, 40, 92, 11), (150, 47, 60, 7), (330, 74, 74, 7), (420, 28, 120, 13), (505, 36, 70, 8), (640, 62, 100, 10), (700, 68, 60, 6), (820, 34, 90, 11), (930, 78, 110, 8), (985, 84, 60, 5), (30, 98, 80, 5), (560, 104, 90, 5), (250, 112, 70, 4)):
        dx = (X - cx) / w; top = h * np.clip(1 - np.abs(dx) ** 2.2, 0, 1) * (.72 + .30 * wave(X + cx, 13, 3) + .18 * wave(X + cx, 5, 4)); bot = 1.8 * np.clip(1 - dx ** 2, 0, 1) + .8 * wave(X, 11, 6); d = cy - Y; m = (np.abs(dx) < 1) & (d < top) & (d > -bot) & (top > 1); far = np.clip((cy - 60) / 60, 0, 1)
        k = (d > top - 2.4 - .8 * wave(X, 6, 9)) * 1. + 0; body = d + 2.2 * wave(X + d * 2, 10, 8) > top * .34; fill(im, m, from_lch(.872 + .012 * far, .022, 330 + 60 * far)[:3]); fill(im, m & body, from_lch(.912, .018, 60)[:3]); fill(im, m & (k > 0) & body, from_lch(.945, .020, 82)[:3])
    save(im, '天')
def haze(c, t): a = np.array(from_lch(*c)[:3], float); b = np.array(from_lch(.862, .034, 58)[:3], float); return tuple((a * (1 - t) + b * t).round().astype(int))
def plain():                                           # 平原：越远越淡、越平；有翻过的地、干草、车辙，没有山
    im = np.zeros((H, W, 4), np.uint8); edge = HZ + .9 * wave(X, 90, 3) + .5 * wave(X, 21, 4); m = Y >= edge; d = np.clip((Y - HZ) / (GL - HZ), .02, 1.6); depth = 1 / d; u = (X - W / 2) / (d + .22) * .62; v = -58 * np.log(d + .10)
    n = bnoise(u + 900, v + 300, 70, 13, 7) + .45 * bnoise(u + 900, v + 300, 22, 6, 8); lv = np.clip(np.round(2 + 1.5 * n ), 0, 4).astype(int); tone = [(.560, .082, 34), (.592, .088, 38), (.622, .088, 42), (.655, .080, 47), (.690, .070, 54)]
    for i in range(5):
        for q in range(9): z = m & (lv == i) & (np.floor(np.clip(d, 0, .999) * 9) == q); fill(im, z, haze(tone[i], .66 * (1 - q / 9) ** 1.1 + .02))
    g = (bnoise(u + 500, v + 300, 19, 6, 21) + .4 * bnoise(u, v + 300, 6, 3, 22) > .60) & m & (d > .09)      # 干草片：上沿亮、底下暗
    for q in range(9): z = g & (np.floor(np.clip(d, 0, .999) * 9) == q); tt = .62 * (1 - q / 9) + .04; fill(im, z, haze((.66, .070, 86), tt)); fill(im, z & ~np.roll(g, -1, 0), haze((.57, .060, 70), tt))
    for a, b, sd_ in ((160, 24, 3), (610, -34, 5), (900, 18, 8)):      # 通向远处的土路
        c = a + b * depth ** .55 * 1.6 + 5 * d * wave(depth * 9, 7, sd_); w_ = 11 * d + .6; r = np.abs(X - c) < w_ * (1 + .15 * fnoise(X, Y, 5, 3, sd_)); z = r & m & (Y < GL + 6)
        for q in range(9): k = z & (np.floor(np.clip(d, 0, .999) * 9) == q); tt = .55 * (1 - q / 9) + .02; fill(im, k, haze((.700, .058, 58), tt)); fill(im, k & (np.abs(np.abs(X - c) - w_ * .48) < max(.5, 0) + .10 * w_), haze((.640, .066, 48), tt))
    save(im, '平原')
def fartown():                                         # 远镇：别人家的屋顶、窑和烟，褪进空气里。不是能走的地方
    r = np.random.default_rng(31); im = np.zeros((H, W, 4), np.uint8); out = Image.fromarray(im)
    def one(seed, w, h, d, kind, wall, t): 
        b = Town(f'far{seed}', X=w + 30, Y=h + 40, Z=60, left=8, right=20, front=4, wob=.6); T_ = T_OLD.new(amp=.9, cell=(5, 4), tex=lambda u, v, s: -.7 * (np.mod(u + wave(v, 5, s), 4) < 1) * (fnoise(u, v, 9, 7, s) > -.1))
        bx = b.box(0, w, 0, h, 6, 6 + d, wall); b.gable(0, w, 6, 6 + d, h, d * .45, T_, 'x' if kind != 'z' else 'z', (3, 3), OAK.new(tex=None), wall, cov=0, lip=False, t=2)
        for u in ((w * .22,) if kind == 'k' else (w * .18, w * .66)): b.lbox(bx.F, u, u + 5, h * .42, h * .42 + 7, -.2, 0, Mat(.42, .035, 20, 0))
        b.lbox(bx.F, w * .42, w * .42 + 6, 0, 13, -.2, 0, Mat(.40, .035, 20, 0))
        if kind == 'k': b.cyl(w + 12, 22, 11, 0, 9, CLAY, 14, r1=9); b.cyl(w + 12, 22, 9, 9, 15, CLAY, 14, r1=3)
        a = b.lit(); q = a[..., 3] > 0; hz = np.array(from_lch(.862, .034, 58)[:3], float); a[q, :3] = (a[q, :3] * (1 - t) + hz * t).round(); return Image.fromarray(a), b
    L1, L2 = Mat(.72, .036, 64, .8, (7, 6)), EARTH.new(tex=None, amp=.9, cell=(8, 6))
    for x, y, w, h, d, k, m, t, s_ in ((348, 180, 24, 15, 14, 'x', L1, .60, 1), (376, 179, 17, 21, 14, 'z', L2, .62, 2), (398, 181, 28, 13, 14, 'k', L1, .58, 3), (18, 181, 22, 15, 13, 'z', L2, .60, 4), (806, 184, 34, 20, 17, 'x', L1, .50, 5), (852, 183, 20, 30, 17, 'z', L1, .53, 6), (884, 186, 36, 18, 17, 'k', L2, .47, 7), (962, 182, 24, 16, 13, 'x', L2, .60, 8), (440, 184, 30, 19, 16, 'z', L2, .50, 9)):
        a, b = one(s_, w, h, d, k, m, t); put(out, a, x, y - (b.H - 4))
        if k == 'k':                                    # 窑烟：一缕，往右飘散
            A = np.array(out); cx, cy = x + w + 23, y - 19
            for i in range(46): yy = int(cy - i); xx = cx + 4 * (i / 20) ** 1.7 + 1.6 * wave(i * 1., 9, s_); ww = .8 + i * .11; z = (np.abs(X - xx) < ww + .5 * wave(X, 3, i % 5)) & (Y == yy) & (A[..., 3] == 0); A[z] = (*from_lch(.885 + .0006 * i, .016, 60)[:3], int(170 - i * 3.2) // 34 * 34)
            out = Image.fromarray(A)
    out.save(BG / '远镇.png')
GND = Mat(.592, .094, 40, .9, (26, 34), hue=5)
def street():                                          # 街面：踩实的红土。车辙、碎石、脚印、几蓬草；地面线以上接着平原
    im = np.zeros((H, W, 4), np.uint8); Z = (GL - Y) / KZ; x = X - KX * Z; e = 14 + 7 * wave(x, 47, 3) + 3 * wave(x, 11, 5); m = Z < e / KZ * .34; lv = .9 + .55 * fnoise(x, Z, 9, 11, 3) + .5 * fnoise(x + 70, Z, 61, 47, 6)
    sm = fnoise(x + 300, Z + 500, 74, 40, 9) + .3 * fnoise(x, Z, 13, 11, 4); lv = lv + .8 * ((Z < -10) & (Z > -92) & (sm > -.28)); band_ = np.clip((-Z - 150) / 90, 0, 1); lv = lv - 1.3 * band_
    for z0, sd_ in ((-58, 3), (-86, 4)):               # 一对车辙：断在踩平的地方，近我们的那边亮
        c = z0 + 7 * wave(x, 120, sd_) + 2 * wave(x, 30, sd_ + 1); on_ = fnoise(x, Z * 0, 40, 9, sd_ + 5) > -.35; lv = lv - 1.2 * (np.abs(Z - c) < 4.5) * on_ + .8 * ((Z - c < -4.5) & (Z - c > -10)) * on_
    k = np.clip(np.round(lv), -3, 4).astype(int); hu = np.round(fnoise(x, Z, 90, 70, 12) * 1.4).astype(int)
    for q in np.unique(k[m]):
        for h_ in (-2, -1, 0, 1, 2): fill(im, m & (k == q) & (hu == h_), color(GND.new(h=40 + 4 * h_), q, 0))
    r = np.random.default_rng(5)
    def stone(cx, cy, w, h, M, d=0.): 
        q = ((X - cx) / w) ** 2 + ((Y - cy) / h) ** 2 + .25 * wave(X * 1. + cy, 2.4, int(cx) % 9); s_ = ((X - cx - w * .75) / w) ** 2 + ((Y - cy - h * .35) / (h * .6)) ** 2 < 1; fill(im, s_ & m, color(GND, -3, 0)); fill(im, q < 1, color(M, d, 0)); fill(im, (q < 1) & (X - cx + (Y - cy) * 1.4 < -w * .25), color(M, d + 2, 0)); fill(im, (q < 1) & (X - cx > w * .45), color(M, d - 2, 0))
    for _ in range(34): c0 = r.integers(0, 9) * 118 + 40; cy = GL + 6 + 44 * r.uniform() ** .7; w = r.uniform(1.2, 1.9) * (1 + (cy - GL) / 45) * (1 + 1. * (r.uniform() < .2)); stone(c0 + r.normal(0, 26), cy, w, w * .62, [CLAY, Mat(.66, .045, 60, 0), T_BURN, T_OLD][r.integers(0, 4)])
    for _ in range(12):                                # 半埋着的碎瓦
        cx, cy = r.uniform(0, W), GL + r.uniform(8, 48); w = r.uniform(3, 5.5); q = np.hypot((X - cx) / w, (cy - Y) / (w * .72)); z = (q < 1) & (Y < cy) & (X - cx + .5 * (cy - Y) < w * .7); fill(im, z, color([T_NEW, T_OLD][r.integers(0, 2)], 1, 0)); fill(im, z & (q < .62), color(T_BURN, -2, 0)); fill(im, z & (X - cx > w * .4), color(T_OLD, -2, 0))
    o = Image.fromarray(im)
    for i in range(15): t = prop_png(tuft(int(r.integers(5, 10)), i, GRASS.new(h=95 + r.uniform(-10, 8), L=.58 + r.uniform(-.04, .05))))[0]; x_, y_ = int(r.uniform(0, W)), GL + int(r.choice([-6, -4, 30, 38, 46])); put(o, shadow(np.array(t)), x_, y_ - 11); put(o, t, x_, y_ - t.height + 1)
    o.save(BG / '街面.png')
CH = ROOT / 'art' / 'characters'; FR = dict(octo=(96, 80, 48, 60))
def folk(n, fr, flip=False):
    w, h, ax, ay = FR.get(n, (80, 68, 36, 63)); a = Image.open(CH / n / f'{n}.png').convert('RGBA'); c = a.width // w; q = a.crop((fr % c * w, fr // c * h, fr % c * w + w, fr // c * h + h)); ax = w - 1 - ax if flip else ax; return (q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q), ax, ay
def person(im, n, x, y, fr=0, flip=False, sh=True):
    q, ax, ay = folk(n, fr, flip); bb = q.getbbox()
    if sh: s = shadow(np.array(q.crop((bb[0], bb[1], bb[2], ay)))); put(im, s, x - ax + bb[0], y - 11)
    put(im, q, x - ax, y - ay)
def scene(houses, people, x0, w, name, walls=True, k=4, inside=()):
    im = Image.new('RGBA', (W, H)); [im.alpha_composite(Image.open(BG / f'{n}.png')) for n in ('天', '平原', '远镇', '街面')]; JJ = {}
    for id, hx in houses:
        J = json.loads((OUT / id / f'{id}.json').read_text()); JJ[id] = (J, hx - J['x0']); [put(im, Image.open(OUT / id / '地面.png'), hx - J['x0'], GL - J['base'])]
    for id, hx in houses:
        J, ox = JJ[id]; oy = GL - J['base']; wl = walls if isinstance(walls, bool) else walls.get(id, True); [put(im, Image.open(OUT / id / f'{n}.png'), ox, oy) for n in ('屋身', '室内') + (('前墙',) if wl else ())]
        if not wl: [person(im, n, hx + x, round(GL - y - KZ * z), fr, fl, False) for h_, n, x, y, z, fr, fl in inside if h_ == id]
        for p in J['props']: put(im, Image.open(OUT / id / '小件' / f"{p['id']}_影.png"), ox + p['x'], oy + p['foot'] - 11); put(im, Image.open(OUT / id / '小件' / f"{p['id']}.png"), ox + p['x'], oy + p['y'])
        if (OUT / id / '前景.png').exists(): put(im, Image.open(OUT / id / '前景.png'), ox, oy)
    for n, x, y, *a in people:
        if isinstance(y, tuple): J, ox = JJ[y[0]]; s = J['stand'][y[1]]; t = y[2]; x = round(ox + s[0][0] + (s[1][0] - s[0][0]) * t); y = round(GL - J['base'] + s[0][1] + (s[1][1] - s[0][1]) * t)
        person(im, n, x, y, *a)
    c = im.crop((x0, 0, x0 + w, H)); c.save(PRE / f'{name}.png'); c.resize((w * k, H * k), 0).save(PRE / f'{name}_{k}倍.png'); return c
if __name__ == '__main__':
    if len(sys.argv) < 2: sky(); plain(); fartown(); street()
    HS = [('potter', 110), ('tiler', 438)]
    scene(HS, [('sand_kid', 318, 226, 0), ('octo', 0, ('potter', '屋脊', .36), 1, False, False), ('sand_pacer', 426, 228, 8), ('sand_porter', 586, 226, 4, True)], 196, 480, '定调图')
    scene(HS, [('sand_kid', 318, 226, 0), ('octo', 0, ('potter', '屋脊', .36), 1, False, False), ('sand_pacer', 426, 228, 8), ('sand_porter', 586, 226, 4, True), ('sand_sentry', 24, 226, 0)], 0, 860, '街景', k=2)
    scene(HS, [], 0, 860, '街景_前墙淡掉', walls=False, k=2, inside=[('potter', 'sand_kid', 134, 1.2, 28, 0, False), ('tiler', 'octo', 176, 76, 30, 1, True), ('tiler', 'sand_porter', 98, 1.2, 32, 0, True)])
