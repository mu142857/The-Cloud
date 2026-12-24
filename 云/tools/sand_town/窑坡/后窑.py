"""窑坡的 lower 整层（1660×950，左上角 = 镇子坐标 (3400, 190)）：正在烧的窑、两根烟囱、窑棚。
分开也各存一张：art/sand_town/窑坡/{后窑,烟囱,窑棚}.png，都和 lower 同一块画布。"""
from 窑库 import *
B = [3846, 3908, 3968, 4031, 4092, 4152, 4211, 4270, 4326]; TAILX = 4320
def hump(i, x): m, w = (B[i] + B[i + 1]) / 2, (B[i + 1] - B[i]) / 2; return KB(m) - 37 - (0, 1, 0, 2, 0, 1, 2, 1)[i] - .375 * .40 * (x - m) + 8.5 * np.abs((x - m) / w) ** 3.4
def rtop(x):
    x = np.asarray(x, float); o = np.full(x.shape, 9999.)
    for i in range(8): o = np.where((x >= B[i]) & (x < B[i + 1]), np.minimum(o, hump(i, x)), o)
    return np.where(x >= TAILX, PATH(x), o)
HOT = {0: 0, 1: 0, 2: .45, 3: .7, 4: 0, 5: .9, 6: 1., 7: 1.}; HX = [m + d for m, d in zip([(a + b) / 2 for a, b in zip(B, B[1:])], (-4, 3, -2, 5, 2, -6, 1, -3))]
def kiln():
    s = Relief(3770, 380, 730, 470, 0); X, Y = s.X, s.Y; T = rtop(X); body = (X > B[0]) & (X < 4478) & (Y >= T) & (Y < np.minimum(G(X) + 2, 9999)); d = Y - T
    n = np.clip(np.searchsorted(B, X, 'right') - 1, 0, 7); a = np.array(B)[n]; b = np.array(B)[np.minimum(n + 1, 8)]; t = np.clip((X - a) / (b - a) * 2 - 1, -1, 1); up = lambda q: np.sqrt(np.clip(1 - np.clip(1 - q, 0, 1) ** 2, 0, 1))
    z = 11 * up(d / 24) * np.sqrt(np.clip(1 - .80 * t ** 4, 0, 1)) + .7 * bnoise(X, d, 17, 11, 6); KK = lambda x: KB(x); REAR.tex = REAR2.tex = sk(t_mud, KK); RB = BRK.new(tex=sk(t_kbrick, KK), L=.53, C=.070, h=38); s.put(z, body, REAR)
    for i in range(8):                                   # 每节的前沿露一圈券砖，压着下面那一节的背
        x0 = B[i]; e = X - x0 - 1.5 * np.clip(d / 20, 0, 1); m = body & (X >= x0) & (e < 6.5) & (X < B[i + 1]); r = cellrand(np.floor(d / 4.6).astype(int), i, 9); s.put(z + 3.2 + r * .8, m, RB.new(tex=None), (r - .5) * 1.8 - .7 * (np.mod(d, 4.6) < .9), over=True)
    for cx, cy, rx, ry, k in ((3880, 15, 12, 6, 0), (3948, 22, 12, 6, 1), (4012, 12, 10, 5, 2), (4126, 20, 13, 7, 3), (4236, 12, 9, 5, 4), (4256, 25, 12, 6, 5), (4306, 22, 11, 6, 6)):
        e = np.hypot((X - cx) / rx, (d - cy) / ry) + .4 * bnoise(X, d, 7, 5, 80 + k); s.put(z - 1, body & (e < 1) & (d > 3), RB, 0, over=True)
    for cx, cy, rx, ry, k in ((3925, 13, 9, 5, 0), (3995, 24, 12, 5, 1), (4056, 21, 10, 7, 2), (4110, 11, 10, 5, 3), (4180, 24, 11, 6, 4)):
        e = np.hypot((X - cx) / rx, (d - cy) / ry) + .22 * bnoise(X, d, 8, 6, 90 + k); s.put(z + 1.2 * np.clip((1 - e) * 5, 0, 1), body & (e < 1) & (d > 2), REAR2, .2, over=True)
    ramp = body & (X > TAILX); s.put(9 - 5.5 * np.clip((TAILX + 9 - X) / 9, 0, 1) + .4 * bnoise(X, d, 9, 6, 7), ramp, BRK.new(tex=sk(t_kbrick, PATH), L=.545), 0, over=True); s.put(12 + .8 * wave(X, 5, 3), ramp & (d < 4.4 + .5 * wave(X, 6, 4)), STN.new(tex=None, L=.60), .3 + .8 * wave(X, 8, 2) - .9 * (np.mod(X + 3 * wave(X, 30, 6), 12) < 1), over=True)
    HY = []
    for i, x in enumerate(HX):                           # 投柴孔，砖框，焦了
        cy = float(hump(i, x)) + (16, 15, 17, 15, 17, 16, 15, 16)[i]; HY.append(cy); zz = s.under(x, cy, 3) + 2; F = RB.new(tex=None, L=.52, amp=.8, cell=(5, 4)); s.slab(x - 7.4, cy - 7, x + 7, cy - 3.4, 0, F, zz, .3, seed=i, rough=1.1); s.slab(x - 6.4, cy - 4, x - 3.4, cy + 4.6, 0, F, zz - .8, -.2, seed=i + 1, rough=.9); s.slab(x + 3.4, cy - 4, x + 6.4, cy + 4.4, 0, F, zz - .8, -.6, seed=i + 2, rough=.9); s.slab(x - 6, cy + 3.4, x + 7, cy + 6, 0, F, zz - .2, .2, seed=i + 3, rough=1.)
        m = (np.abs(X - x) < 3.7) & (np.abs(Y - cy) < 3.7); s.put(0 * X + zz - 8, m, HOLE, 0, over=True); HOT[i] or s.put(0 * X + zz - 1, m & (Y > cy - 2.6 + .6 * wave(X, 2, i)), REAR2.new(tex=None), .2, over=True)
    s.I[~body] = -1; s.light(gain=1., amb=-.1); s.k = s.k + body * (.7 * np.clip(1 - d / 5, 0, 1) - 1.9 * np.clip((d - 14) / 18, 0, 1)) - 1.6 * np.clip(1.1 - (X - 3846) / 130, 0, 1) * body
    for i, x in enumerate(HX): s.soot(x, HY[i] - 6, float(hump(i, x)) - 1, 13, 4.8 if HOT[i] else 3., i + 3); s.soot(x, HY[i] + 12, HY[i] - 8, 7, 1.4, i + 40)
    s.k = np.where(body & (d < 1.5), np.maximum(s.k, -.2) + 1.5, s.k); fr = np.clip((Y - KT(X) + 5) / 5, 0, 1) * ((X > 3796) & (X < 4392)); s.k = s.k - 2.2 * fr      # 贴着前窑背的地方压暗，前后分得开
    img = s.paint(None, hue=5)
    for i, x in enumerate(HX): HOT[i] and glow(img, s.x0, s.y0, x, HY[i], 7.4, 7.4, HOT[i], i, 2.5)
    return img, s
def chimneys():
    s = Relief(3770, 380, 730, 470, 0); X, Y = s.X, s.Y; CH = lambda f, g_=None, **k: (lambda u, v, q: f(u, v, q, **k))
    # 大烟囱：方座、圆身往上收，三道铁箍，口上撑出来一圈
    c = 4467.; g = float(G(c)) + 2; RND = CHIM.new(tex=CH(t_kbrick, bw=10, bh=5)); y0, y1 = 414, 563; hw = 10.6 + 5.2 * np.clip((Y - y0) / (y1 - y0), 0, 1) ** 1.15; hw = hw + np.where(Y < y0 + 12, 2.8 * np.clip((y0 + 12 - Y) / 5, 0, 1), 0) + .25 * wave(Y, 13, 3); u = (X - c - .5 * wave(Y, 90, 4)) / hw; lip = y0 + 1.1 * wave(X, 4, 5); m = (np.abs(u) < 1) & (Y > lip) & (Y < y1 + 2); s.put(hw * .95 * np.sqrt(np.clip(1 - u * u, 0, 1)), m, RND)
    for y in (446, 489, 531): w = 10.8 + 5.2 * ((y - y0) / (y1 - y0)) ** 1.15; k = (np.abs(X - c) < w + .7) & (np.abs(Y - y - .8 * ((X - c) / w) ** 2) < 1.5); uu = np.clip((X - c) / (w + .7), -1, 1); s.put(w * .95 * np.sqrt(1 - uu * uu) + 1.6, k, IRON.new(L=.47), .2)
    for cx, cy, rx, ry, k in ((4461, 512, 6, 9, 0), (4473, 463, 5, 7, 1), (4470, 549, 7, 5, 2)): e = np.hypot((X - cx) / rx, (Y - cy) / ry) + .3 * bnoise(X, Y, 5, 5, 20 + k); q = s.I == s.mi(RND); s.stain(q & (e < 1), MUD2.new(tex=None, L=.65), .1)
    s.slab(4446, 566, 4488, g, 13, STN.new(tex=lambda u, v, q: t_krub(u, v, q)), 0, 0, 2.2, 3, .9); s.slab(4443, 560, 4491, 568, 17, STN.new(tex=None, L=.63), 0, .3, 2., 5, .8); s.put(0 * X - 4, arch_(X, Y, 4467, 598, 12, 17), HOLE, .2, over=True)      # 清灰的小口
    a = (s.I >= 0) & (Y > 580); q = np.maximum(np.abs(X - 4467) / 7.4, 0); s.stain(a & (np.abs(X - 4467) < 9) & (Y > 578) & (s.Z > 5), BRK.new(tex=None), .2)
    # 小烟囱和它的座：石头座、砖身，凉了；座面 588 是能站的
    s.slab(4401, 588, 4443, 620, 12, STN.new(tex=lambda u, v, q: t_krub(u, v, q)), 0, 0, 2., 7, .6); s.put(0 * X + 13.4, (X > 4400) & (X < 4442) & (Y >= 588) & (Y < 592.4 + .5 * wave(X, 7, 3)), STN.new(tex=None, L=.66), .4 + .5 * wave(X, 6, 2) - .8 * (np.mod(X + 3 * wave(X, 40, 2), 13) < 1), over=True)
    c2 = 4421.; hw = 9.4 + 3.4 * np.clip((Y - 506) / 82, 0, 1); m = (np.abs(X - c2) < hw + .4 * wave(Y, 6, 9)) & (Y > 506) & (Y < 588); s.put(8 - 5 * np.clip((np.abs(X - c2) - hw + 3) / 3, 0, 1) ** 1.4, m, CHIM.new(tex=CH(t_kbrick, bw=11, bh=5), L=.585, h=38)); s.slab(4408.4, 502, 4433.6, 508, 11, STN.new(tex=None, L=.61), 0, .2, 1.4, 2, .8); s.slab(4411, 497, 4431, 502.4, 9, CHIM.new(tex=None, L=.56), 0, 0, 1.4, 3, .9)
    for cx, cy, rx, ry, k in ((4416, 566, 7, 9, 0), (4426, 531, 6, 6, 1)): e = np.hypot((X - cx) / rx, (Y - cy) / ry) + .3 * bnoise(X, Y, 5, 5, 30 + k); s.stain(m & (e < 1), MUD2.new(tex=None, L=.655), .2)
    # 口上一只鸟窝，几根干草往外戳
    nest = Mat(.60, .050, 74, 0); e = ((X - 4420) / 9.) ** 2 + ((Y - 496.4) / 4.2) ** 2; s.put(12 * np.sqrt(np.clip(1 - e, 0, 1)) + .8 * wave(X + 2 * Y, 2.3, 4), (e < 1) & (Y < 499), nest, .9 * wave(X - 1.6 * Y, 2.1, 6)); [s.rod(4420 + a, 495, 4420 + b, 491 + h_, 1.2, nest, 9., .4 * (a < 0), grain=False) for a, b, h_ in ((-6, -11, 1), (-3, -7, -2), (5, 11, 0), (3, 8, -3))]
    full = s.I >= 0; s.light(); s.k = s.k - 5.2 * np.clip(1 - (Y - 412) / 46, 0, 1) ** 1.2 * (np.abs(X - 4467) < 20) * (1 + .3 * wave(X, 5, 8)) - 1.9 * np.clip(1 - (Y - 500) / 22, 0, 1) * (np.abs(X - 4421) < 16) * (Y > 499) - 1.2 * (Y > 604) * full
    s.k = np.where(full & (np.abs(Y - 586.5) < 1.6) & (np.abs(X - 4421) < 12), s.k - 1.2, s.k); img = s.paint(None, hue=5); return img
def arch_(X, Y, cx, yb, w, h): return (np.abs(X - cx) < w / 2) & (Y < yb) & ((Y > yb - h + w / 2) | (np.hypot(X - cx, Y - yb + h - w / 2) < w / 2))
def place(img, x0, y0): L = Image.new('RGBA', (BW, BH)); L.paste(Image.fromarray(img) if not isinstance(img, Image.Image) else img, (x0 - BX, y0 - BY)); return L
def main():
    import 窑棚
    k, s = kiln(); a = place(k, s.x0, s.y0); b = place(chimneys(), s.x0, s.y0); c = 窑棚.draw(); save(a, '后窑'); save(b, '烟囱'); save(c, '窑棚'); L = a.copy(); L.alpha_composite(b); L.alpha_composite(c); q = np.array(L); print('lower', L.size, '半透明', ((q[..., 3] > 0) & (q[..., 3] < 255)).sum()); save(L, 'lower'); d = OUTY.parent / '窑坡_窑'; d.mkdir(exist_ok=True); L.save(d / 'lower_窑.png')      # 这一份给 land：叠进 sand_yaopo 的 lower 再交
if __name__ == '__main__': main()
