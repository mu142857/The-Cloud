"""暗渠东头的 7 号水闸：开闸那 2.4 秒，和开了以后的绿光。一拍 100 毫秒，每样单独一层。
渠闸.py 画      写到草稿 $SC/闸/      渠闸.py 看      拼几拍出来看      渠闸.py 动      连成动图      渠闸.py 交      写进 逆光/暗渠/水闸/，并把闸边平时的水换成新的
先要有底稿：渠铺.py 铺 8 4400 5060 480 1120"""
from 渠铺 import *
X0, Y0, WW, HH = 4400, 600, 660, 250; DST = SC / '闸'; ART = CLOUD / 'art/sand_town/逆光/暗渠'; GL = np.array([.74, .92, .40]); TT = 25; LEN = [0, 20, 46, 60, 62, 58, 52, 44, 36, 28, 21, 15, 9, 4]
SEA = KG.ramp([(.150, .030, 168), (.185, .036, 165), (.235, .044, 158), (.305, .054, 146), (.400, .066, 132), (.520, .076, 120), (.660, .076, 112)], 12); FOAM = KG.ramp([(.44, .040, 128), (.60, .042, 118), (.75, .040, 108), (.87, .032, 102), (.95, .018, 98)], 9)
VX = [14 + 24 * math.exp(-k / 4.5) for k in range(18)]; XF = [round(4800 - sum(VX[:k])) for k in range(18)]      # 浪头前沿每一拍在哪
AMP = [9 + 7 * min(1, k / 2) if k < 3 else 3 + 13 * math.exp(-(k - 2) / 10) for k in range(18)]
UP_ = lambda t: 0 if t < 1 else min(92, round(92 * (1 - (1 - min(t, 9) / 9) ** 1.6)))      # 闸板每一拍提多高
HI = lambda t: 4 if t < 15 else 4 * (1 - (t - 14) / 10)      # 浪过以后水面高多少
g_ = lambda n: np.array(np.load(OUT / f'{n}.npy', mmap_mode='r')[Y0:Y0 + HH, X0:X0 + WW])
class S_:
    def __init__(z):
        z.c = Cell(X0, Y0, WW, HH); z.X, z.Y, z.f = z.c.X.astype(float), z.c.Y.astype(float), z.c.f; z.W = np.broadcast_to(z.f.W, z.X.shape).astype(float); z.F = np.broadcast_to(z.f.F, z.X.shape).astype(float); z.N = np.broadcast_to(z.f.N, z.X.shape); z.west = z.X < 4838
    def B(z): return Board(X0, Y0, WW, HH)
    def light(z):                                       # 开闸光（叠亮，一张）：从门洞斜照进来，墙上一片、路上一条，越往西越淡
        X, Y = z.X, z.Y; c = np.zeros((HH, WW, 3)); 
        for n in ('cliff', 'lower', 'main', '件'): q = g_(n); m = q[..., 3] > 0; c[m] = q[m][:, :3]
        d = 4822 - X; top = 658 + d * .40 + 2.2 * wave(X, 23, 41) + 1.6 * bn(X, Y, 9, 5, 42); g = np.clip(1 - (d + 7 * bn(X, Y, 15, 9, 49)) / 160, 0, 1); e = np.clip((Y - top) / 15, 0, 1); lum = c @ np.array([.3, .59, .11]) / 255; inn = z.f.tun & (d > 0) & (Y < z.F); st = g ** .62 * (.45 + .55 * e) * (Y > top)
        sh = (bn(X + .6 * Y, Y - .5 * X, 13, 6, 43) + .4 * bn(X, Y, 5, 3, 44) > 1.05) & (Y < z.F - 8); st = np.where(sh, st * .45, st); st = np.floor(np.clip(st + .035 * bn(X, Y, 9, 5, 45), 0, 1) * 8) / 8      # 叶子挡掉几块；一档一档淡下去
        A = np.zeros((HH, WW, 3)); A += np.where(inn, st, 0)[..., None] * (GL * (52 + 250 * lum[..., None]))
        k = Y - z.F; fl = (k >= 0) & (k < 10) & (d > 0) & (c.sum(-1) > 0); g2 = np.floor(np.clip(1 - d / 166 + .05 * bn(X, 0 * Y, 11, 9, 46), 0, 1) ** .8 * 8) / 8; A += np.where(fl, g2 * np.where(k < 1, 1.25, np.where(k < 3, .85, .30)) * (bn(X, 0 * Y, 8, 9, 47) > -.9), 0)[..., None] * (GL * (40 + 230 * lum[..., None]))
        q = -d; o_ = (q >= 0) & (z.f.tun | z.f.wm) & (Y < z.N); v = np.exp(-np.maximum(q - 12, 0) / 26.) * np.clip((Y - 650 + .5 * q) / 24, 0, 1); v = np.floor(np.clip(v + .05 * bn(X, Y, 9, 7, 50), 0, 1) * 8) / 8; A += np.where(o_, v * np.where(Y < z.F, 1, .35), 0)[..., None] * (GL * (30 + 230 * lum[..., None]))      # 门洞里和外头一小截，往东很快暗下去
        r = np.random.default_rng(48)
        for _ in range(26): x = 4822 - 140 * r.uniform() ** 1.2; y = 664 + (4822 - x) * .42 + r.uniform(4, 70); q = (X == int(x)) & (Y == int(y)) & (Y < z.F - 2) & z.f.tun; A[q] += GL * 95
        return np.clip(np.round(A / 5) * 5, 0, 190).astype(np.uint8)
    def lpn(z, i, v): a_ = i / NF; nz = 1 / math.hypot(1 - a_, a_); X, Y = z.X, z.Y; return lambda x, y, sx, sy, sd: (bn(x + v * i, y, sx, sy, sd) * (1 - a_) + bn(x + v * (i - NF), y, sx, sy, sd) * a_) * nz
    def shine(z, i):                                    # 开了闸以后水面的一条倒影，8 帧循环
        A = z.B(); X, Y = z.X, z.Y; k = Y - z.W; m = z.f.wm & z.west & (k >= 1); dn = z.lpn(i, 2.); r2 = np.floor(k / (1 + (k > 20)))
        for x, hw, br, hue in ((4790, 30, 1.06, 104), (4752, 34, .74, 110), (4700, 34, .42, 118)):
            fall = br * np.exp(-((X - x + .35 * k) / (hw * (1 + k * .010))) ** 2); n = .8 * dn(X, r2 * 9.1, 13 + .3 * k, 5, 2085 + x) + .5 * dn(X, r2 * 9.1, 5, 5, 2086 + x) + .45 * bn(X, Y, 60, 7, 2089); th = 1.02 - 1.05 * fall; g = m & (n > th) & (fall > .07); lb = np.zeros(X.shape + (3,)); lb[..., 0] = np.round(np.clip(.48 + .46 * fall + .10 * (n - th), .4, .955) * 14) / 14; c = .078; lb[..., 1] = c * math.cos(math.radians(hue)); lb[..., 2] = c * math.sin(math.radians(hue)); A.a[g, :3] = KG.lab2rgb(lb)[g]; A.a[g, 3] = 255
        return A.a
    def swell(z, i, H, p=0., seed=0):                   # 浪过以后的水面：平时的水抬高 H，亮光压掉，水纹走得急；p 从 0 到 1 一条一条退掉
        A = z.B(); X, Y = z.X, z.Y; h_ = round(H); w0 = z.W - h_; k = Y - w0; m = (z.f.wm | (Y < z.W)) & z.west & (k >= 0) & (Y < z.N); dn = z.lpn(i, 6.); row = np.floor(np.sqrt(np.maximum(k, 0) * 5.)); n = .7 * dn(X, row * 7.3, 30, 5, 61) + .45 * dn(X, row * 7.3, 9, 5, 62); near = np.clip(1 - (4838 - X) / 330, 0, 1)
        q = np.roll(g_(f'水_{i}'), -h_, 0); r_ = np.clip(np.arange(HH)[:, None], 0, HH - 1); sx = np.clip(np.arange(WW)[None] + np.round(4 * dn(X, row * 7.3, 15, 5, 68)).astype(int), 0, WW - 1); q = q[np.broadcast_to(r_, X.shape), sx]; ok = m & (q[..., 3] > 0); lab = KG.rgb2lab(q[..., :3]); L = np.minimum(lab[..., 0], .27); L = L * .80 + .035 + .050 * np.clip(n, -1, 1.6) + .06 * np.exp(-k / 3.); lab[..., 0] = np.round(np.clip(L, .15, .5) * 40) / 40; lab[..., 1:] = lab[..., 1:] * .45 + np.array([-.034, .014]) * .75
        A.idx(m, .16 + .085 * n, SEA, 0); A.a[ok, :3] = KG.lab2rgb(lab)[ok]; st = m & (k > 1) & (n > .62) & (np.mod(row, 2) < 1); A.idx(st, .30 + .16 * n, SEA, 0); A.idx(m & (k < 1), .50 + .16 * dn(X, 0 * Y, 19, 9, 63) + .10 * near, SEA, 0)
        fo = .75 * dn(X, row * 9.1, 21, 5, 64) + .55 * dn(X, row * 9.1, 6, 5, 65) + .80 * near - .024 * k - 1.3 * p; g = m & (fo > .80) & (np.mod(row + 1, 3) > .5); g &= (k < 9) | (np.mod(k, 5) < 2); A.idx(g, .16 + .55 * np.clip(fo - .80, 0, 1) + .18 * near, FOAM, 0)      # 断开的泡沫，一条一条往西漂
        if p > 0: q = .5 + .27 * (bn(X, row * 7.7, 37, 5, 66) + .5 * bn(X, row * 7.7, 9, 5, 67)); A.a[(q < p * 1.25) & (k >= 0)] = 0
        return A.a
    def east(z, i, H): A = z.B(); H > 0 and z.c.high(A, i, H); return A.a
    def spray(z, t):                                    # 板底下喷出来的：贴着水面一股白的往左，撞在石槽上溅起来。t = 第几拍
        A = z.B(); X, Y = z.X, z.Y; w = float(W_(4800)); L_ = LEN[t] if t < len(LEN) else 0; pw = L_ / 62
        if L_:
            u = (4830 - X) / L_; flow = X + 13 * t; n = .6 * bn(flow, Y, 15, 2.4, 71) + .5 * bn(flow, Y, 5, 1.8, 72); hf = (3.5 + 6.5 * pw) * np.clip(1 - u, 0, 1) ** .55 + 2.2 * np.exp(-((u - .75) / .2) ** 2) * pw; cy = w - 3 * pw + 2.6 * u ** 2 * pw; d = np.abs(Y + .5 - cy) / np.maximum(hf, .3); m = (X < 4833 + 3.5 * bn(X, Y, 9, 2.4, 99 + t) - .12 * (Y - cy) ** 2) & (u < 1 + .10 * bn(X, Y, 9, 1.7, 73 + t)) & (d < 1 + .28 * n) & (Y > z.F - 6 * pw)
            A.idx(m, .95 - .42 * np.clip(d, 0, 1) ** 2 - .16 * (Y > cy) + .20 * n - .15 * u, FOAM, 0); st_ = bn(flow, Y * 2.2, 26, 2.6, 79) + .5 * bn(flow, Y * 2.2, 8, 2.6, 80); A.idx(m & (st_ < -.35), .56 - .15 * u, FOAM, 0); A.idx(m & (st_ < -.75) & (u > .18), .50, SEA, 0); m2 = m & (u > .55) & (bn(flow, Y, 7, 1.8, 98) < -.1 + 1.2 * (u - .8)); A.a[m2] = 0
            up = pw * np.array([.6, 1.])[min(t // 2, 1)]; hh = 25 * up; xx = (X - 4817 + .16 * (w - Y)) / (5 + 7 * np.clip((w - Y) / 24, 0, 1)); q = (np.abs(xx) < 1 + .35 * bn(X, Y + 9 * t, 4, 7, 74)) & (Y < w) & (Y > w - hh * (1 - .55 * xx ** 2) - 2.5 * bn(X + 5 * t, 0 * Y, 4, 9, 75)); br = bn(X, Y + 7 * t, 4, 5, 76) > -.55 + 1.5 * np.clip((w - Y) / max(hh, 1), 0, 1) ** 1.6; A.idx(q & br, .86 - .30 * np.abs(xx) + .10 * bn(X, Y + 7 * t, 3, 5, 77), FOAM, 0)      # 撞上石槽竖起来的一片，越往上越碎
        r = np.random.default_rng(78)
        for _ in range(110):                            # 水珠：抛起来、落回水面
            t0 = r.uniform(.6, 8) ** 1.0; vx = -r.uniform(.5, 7.5) * (1.15 - t0 / 16); vy = -r.uniform(3.4, 8.2) * (1.1 - t0 / 14); x0 = 4820 - r.uniform(0, 16); big = r.uniform() < .35; a = t - t0
            if a < 0: continue
            x = x0 + vx * a; y = w - 2 + vy * a + .62 * a * a
            if y > w + 1 or a > 12: continue
            p_, q_ = int(x) - X0, int(y) - Y0
            for j in range(1 + big + (abs(vy + 1.24 * a) > 4)): b, c = q_ - (j if vy + 1.24 * a > 0 else -j), p_ + (j % 2 if big else 0); 0 <= b < HH and 0 <= c < WW and A.a.__setitem__((b, c), (*FOAM[8 - min(j * 2, 4)], 255))
        return A.a
    def crest(z, k):                                    # 浪头，一拍一张；前沿在 XF[k]
        A = z.B(); X, Y = z.X, z.Y; u = X - XF[k]; a = AMP[k]; w = float(W_(XF[k] + 8)); base = HI(k + 2); s = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1)); pk = 9.; h = np.where(u < pk, a * s((u + 2) / (pk + 2)) ** .7, base + (a - base) * np.exp(-((u - pk) / 26) ** 2)) + .8 * bn(u, 0 * Y, 9, 9, 81 + k // 2) * s(u / 12); d = Y - (w - h); dep = w + z.N * 0 + (z.N - w)
        rag = 10 + 15 * bn(X, np.floor(Y / 2) * 5.1, 60, 5, 91 + k % 3) + 7 * bn(X, np.floor(Y) * 5.1, 40, 5, 92 + k % 3) - .22 * np.maximum(Y - w, 0)      # 水面底下的前沿参差不齐：盖住「涨水」裁出来的直边
        m = (d >= 0) & (u < 96) & z.west & (Y < z.N) & np.where(Y < w, u > -2, (u > rag) & (u < 40 + 14 * bn(X, np.floor(Y / 2) * 5.1, 40, 5, 93))); m &= (Y < w + 1) | z.f.wm
        dn = lambda sx, sy, sd: bn(u + 5 * k, Y, sx, sy, sd); n = .6 * dn(17, 2.6, 82) + .5 * dn(6, 2, 83); thin = np.exp(-((u - pk - 1) / 13) ** 2) * np.exp(-np.maximum(d, 0) / 6.); v = .27 + .46 * thin + .10 * n + .10 * np.clip((d - 9) / 16, 0, 1) + .10 * np.clip(1 - d / 1.5, 0, 1); A.idx(m, v, SEA, 0)      # 浪尖薄，透着后头的绿光
        rib = m & (u > 3) & (u < 40) & (d > 1) & (Y < w + 4) & (np.abs(np.mod((u - 1.1 * d) + 3 * bn(u, Y, 9, 5, 94), 9) - 4) < 1.1) & (n > -.2); A.idx(rib, v + .14, SEA, 0)      # 浪背上顺着卷上去的几道
        tr = m & (u > 8) & (Y < w + 7) & (.55 * n + 1.0 * np.exp(-(u - 8) / 42.) - .055 * d > .50); A.idx(tr, .34 + .33 * n + .34 * np.exp(-(u - 8) / 26.), FOAM, 0)      # 后头拖着的，断开的
        cr = m & (d < 1.6) & (u > 5) & (u < 44) & (bn(u, 0 * Y, 9, 5, 95 + k // 2) > -.5 + (u - 9) / 40); A.idx(cr, .90, FOAM, 0)
        cx, cy = 5.0, w - a * .80; R = max(2.0, a * .24); ed = 1 + .30 * bn(u, Y, 4, 3, 85 + k); face_ = m & (u < pk) & (d > 1) & (Y < w); A.idx(face_, .13 + .30 * np.clip((u + 2) / 11, 0, 1) + .06 * n, SEA, 0)      # 朝前那面在暗里
        yl = cy + .075 * (u - cx) ** 2 * (u < cx) - .02 * (u - cx) * (u > cx); th = R * np.clip(1 - np.abs(u - cx) / (R * 3.1), 0, 1) ** .5 * ed; lip = (np.abs(Y + .5 - yl) < th) & (Y > z.F - 14); A.idx(lip, 1.0 - .30 * np.clip((Y - yl + R) / (2 * R), 0, 1) - .12 * (u > cx + R) + .08 * bn(u, Y, 3, 2, 86 + k), FOAM, 0)      # 往前耷拉的一条白边，厚薄不匀
        dr = (np.mod(u + .35 * (Y - cy) + 1.7 * k, 4) < 1.4 + .8 * bn(u, Y, 3, 3, 96 + k)) & (u > -3) & (u < 6) & (Y > cy) & (Y < w - 1); A.idx(dr & (bn(u, Y, 3, 3, 97 + k) > -.4), .86, FOAM, 0)      # 白边往下掉的一绺
        fr_ = (np.abs(Y + .5 - w - 1) < 1.8 + .9 * bn(u, Y, 5, 3, 87 + k)) & (u > -11) & (u < 8) & (bn(u, Y, 5, 2, 88 + k) > -.6); A.idx(fr_, .74 + .15 * bn(u, Y, 3, 2, 89), FOAM, 0)      # 前沿砸在水上的一条
        r = np.random.default_rng(90 + k)
        for _ in range(int(4 + a * 1.6)): x, y = int(XF[k] + r.uniform(-13, 16)), int(w - a - r.uniform(-2, 8) * a / 14); 0 <= y - Y0 < HH and 0 <= x - X0 < WW and A.a.__setitem__((y - Y0, x - X0), (*FOAM[7], 255))
        for j, (du, L_, wd) in enumerate(((13, 13, .34), (25, 9, .40), (39, 11, .34))):      # 顶在浪头上一起走的叶子
            x = XF[k] + du + 2 * math.sin(k * .9 + j * 2); hy = base + (a - base) * math.exp(-((du - pk) / 26) ** 2); leaf(A, x, w - hy + 1.5 * math.sin(k * 1.2 + j), L_, .5 * math.sin(k * .8 + j * 1.7) - .15, .80 - .12 * j, wd, .1, flat=1.5)
        return A.a
def frames():
    z = S_(); D = {'开闸光': [z.light()], '开闸水光': [z.shine(i) for i in range(NF)], '喷': [z.spray(t) for t in range(1, 17)], '浪头': [z.crest(k) for k in range(18)], '涨水': [z.swell(i, 4) for i in range(NF)], '退水': [z.swell((14 + j) % NF, HI(15 + j), (j + 1) / 11) for j in range(10)], '沟落': [z.east(j % NF, 7 * (1 - (j + 1) / 10)) for j in range(9)]}
    DST.mkdir(exist_ok=True); [np.save(DST / f'{k}.npy', np.stack(v)) for k, v in D.items()]
def frame(D, t):                                        # t 拍的样子；t < 0 关着，t >= TT 开了
    a = np.zeros((HH, WW, 3), int); over = lambda q: a.__setitem__(q[..., 3] > 0, q[q[..., 3] > 0][:, :3]); [over(g_(n)) for n in ('cliff', 'lower')]; up = 0 if t < 0 else UP_(t); q = np.array(np.load(OUT / '闸.npy', mmap_mode='r')[Y0 + up:Y0 + up + HH, X0:X0 + WW]); over(q); [over(g_(n)) for n in ('main', '影', '件')]; i = t % NF; over(g_(f'灯火_{i}')); a += g_('光柱'); f = 0 if t < 0 else min(1, UP_(t) / 92); a += (D['开闸光'][0] * f).astype(int); a += g_(f'波光_{i}'); a[:] = np.minimum(a, 255); over(g_(f'水_{i}'))
    if t < 0: over(g_(f'漏水_{i}'))
    else:
        if t >= 15: over(D['开闸水光'][i])
        if t < 9: over(D['沟落'][t])
        if t >= 3 and t < 25: q = (D['涨水'][i] if t < 15 else D['退水'][t - 15]).copy(); xf = XF[min(t - 2, 17)] + 22 if t < 20 else X0; q[:, :max(0, xf - X0)] = 0; over(q)
        if 2 <= t < 20: over(D['浪头'][t - 2])
        if 1 <= t < 17: over(D['喷'][t - 1])
    im = OCT.copy(); lab = KG.rgb2lab(im[..., :3]); lab[..., 0] = np.minimum(lab[..., 0], .80) * .92; im[..., :3] = KG.lab2rgb(lab); B = Board(X0, Y0, WW, HH); B.a[..., :3] = a; B.a[..., 3] = 255; B.paste(im, 4776 - 48, 752 - 60); a[:] = B.a[..., :3]; over(g_('近岸')); return a.astype(np.uint8)
if __name__ == '__main__':
    A = sys.argv[1:] or ['画']; D = None
    if A[0] == '画': frames()
    D = {f.stem: np.load(f) for f in DST.glob('*.npy')}; crop = lambda a: a[0:HH, 4560 - X0:5040 - X0]
    if A[0] in ('画', '看'):
        T = list(map(int, A[1:])) or [-3, 1, 3, 5, 8, 11, 15, 19, 22, 30]; W = Image.new('RGB', (964 * 2, (HH * 2 + 4) * ((len(T) + 1) // 2))); [W.paste(Image.fromarray(crop(frame(D, t))).resize((960, HH * 2), 0), (964 * (j % 2), (HH * 2 + 4) * (j // 2))) for j, t in enumerate(T)]; W.save(SC / 'k/六.png')
    if A[0] == '细': T = list(map(int, A[1:])); W = Image.new('RGB', (1920, 404 * ((len(T) + 1) // 2))); [W.paste(Image.fromarray(frame(D, t)[100:200, 210:450]).resize((956, 400), 0), (962 * (j % 2), 404 * (j // 2))) for j, t in enumerate(T)]; W.save(SC / 'k/六.png')
    if A[0] == '动': S = [Image.fromarray(crop(frame(D, t))).resize((960, HH * 2), 0).convert('P', palette=Image.ADAPTIVE, colors=200) for t in [*range(-10, 0), *range(0, TT + 14)]]; S[0].save(SC / 'k/暗渠_水闸打开.gif', save_all=True, append_images=S[1:], duration=100, loop=0)
    if A[0] == '交':
        z = ART / '水闸'; J_ = json.loads((z / '位置.json').read_text()); box = lambda m: (int(np.nonzero(m)[1].min()), int(np.nonzero(m)[0].min()), int(np.nonzero(m)[1].max()) + 1, int(np.nonzero(m)[0].max()) + 1); al = lambda a: a[..., 3] > 0 if a.shape[-1] == 4 else a.sum(-1) > 0
        for k in ('冲', '平', '开闸亮'): J_.pop(k, None); [f.unlink() for f in z.glob(f'{k}*.png')]
        note = dict(开闸光=('叠亮', '闸板提起来时从 0 慢慢加到 1，开着就一直在'), 开闸水光=('循环', '第 15 拍起一直在，开着的时候当平时的水光'), 喷=('只放一遍', '第 1 拍起'), 涨水=('循环', '第 3～14 拍；只画浪头后头那一段：整张暗渠 x 大于 浪头前沿+22 的部分'), 退水=('只放一遍', '第 15 拍起接着涨水放，同样按浪头前沿+22 裁；第 20 拍起不裁'), 沟落=('只放一遍', '第 0 拍起，闸右边高出来的水落回平时；关着时那一截画在 漏水 里。只在人还在闸左边、露着 东头_接长 时放；人钻过闸以后放 凉沟/水道 的水，它自己往下落，别把沟落叠在上头'))
        for k, (how, when) in note.items():
            F = D[k]; b = box(np.any([al(f) for f in F], 0)); one = len(F) == 1; [Image.fromarray(f[b[1]:b[3], b[0]:b[2]]).save(z / (f'{k}.png' if one else f'{k}_{i:02d}.png')) for i, f in enumerate(F)]; J_[k] = dict(x=b[0] + X0, y=b[1] + Y0, 宽=b[2] - b[0], 高=b[3] - b[1], 帧=len(F), 毫秒=100, 放法=how, 什么时候=when)
        C = D['浪头']; wd = (-16, 100, -26, 50); T_ = []
        for i, f in enumerate(C):
            w = int(W_(XF[i] + 8)); q = np.zeros((wd[3] - wd[2], wd[1] - wd[0], 4), np.uint8); sx, sy = XF[i] + wd[0] - X0, w + wd[2] - Y0; h_ = min(q.shape[0], HH - sy); xe = min(q.shape[1], WW - sx); q[:h_, max(0, -sx):xe] = f[sy:sy + h_, max(0, sx):sx + xe]; Image.fromarray(q).save(z / f'浪头_{i:02d}.png'); T_.append([XF[i] + wd[0], w + wd[2]])
        J_['浪头'] = dict(宽=wd[1] - wd[0], 高=wd[3] - wd[2], 帧=len(C), 毫秒=100, 放法='只放一遍', 什么时候='第 2～19 拍，一拍一张', 左上角=T_, 前沿x=XF, 说明='左上角是整张暗渠的坐标，一拍一个；前沿 = 左上角 x + 16。叶子和它一起走，已经画在里头')
        J_['开闸'] = dict(一共=TT, 毫秒=100, 闸板往上提=[UP_(t) for t in range(TT)], 从后往前='水，开闸水光，沟落，涨水或退水，浪头，喷，然后才是人和木盆、近岸', 说明='第 0 拍起漏水整层藏掉。木盆没画在水里，它自己漂：第 10 拍左右动身，跟在浪头后头，第 3～14 拍水面高 4 像素，第 15～24 拍慢慢落回平时')
        (z / '位置.json').write_text(json.dumps(J_, ensure_ascii=False, indent=1))
        x4 = ART / 'sand_qu_x4'; P = json.loads((x4 / '位置.json').read_text()); bx, by = P['块'][:2]      # 平时的水：闸边的强光收成几线，只换 x 4400 往东
        for n in ('水',):
            q = P['动画'][n]; g0 = q['x'] + bx; y0 = q['y'] + by
            for i in range(NF):
                f = x4 / f'{n}_{i}.png'; a = np.array(Image.open(f)); L = np.load(OUT / f'{n}_{i}.npy', mmap_mode='r'); a[:, 4400 - g0:] = L[y0:y0 + q['高'], 4400:g0 + q['宽']]; Image.fromarray(a).save(f)
        e = json.loads((ART / '东头_接长/位置.json').read_text())['水']
        for i in range(NF): f = ART / f'东头_接长/水_{i}.png'; h, w = np.array(Image.open(f)).shape[:2]; Image.fromarray(np.array(np.load(OUT / f'水_{i}.npy', mmap_mode='r')[e[1]:e[1] + h, 4800 + e[0]:4800 + e[0] + w])).save(f)
        import shutil; shutil.copy(SC / 'k/暗渠_水闸打开.gif', CLOUD / 'art/sand_town/地面_新/暗渠_水闸打开.gif'); print('交了', sorted(J_))
