"""泉眼的水。5_崖身 上按水面的形状挖了洞，倒影垫在洞后面，所以每一层倒影都能按自己的速度走。从后往前：
  倒影1～4  亮缝、远崖、中崖、近崖倒过来的样子，横速跟原来那层一样，竖速 1，只在镜头 x 1000～1480 放
  倒影5     沟里近处的东西倒过来（横速 1）
  水面      一条条横的亮纹暗纹，慢慢往左漂
  水圈、水珠  单张，滴在哪儿写在 水.json
每样 8 帧、120 毫秒，头尾接得上。倒影每一行左右错开多少写在 错位()：越靠前错得越多。章鱼的倒影也照它错。"""
from 沟底 import *; import 沟底 as D
NF = 8; W0, H0 = 2234, 72; CYW = 2030                                                    # 倒影这几张的上边、高；平时镜头的高度
def 错位(f):
    """每一行往旁边错几个像素。"""
    k = np.arange(H0); t = 2 * np.pi * f / NF; g = line1(H0, 3, 5) * 6.28; A = .4 + 3.8 * np.clip((k - 6) / 50, 0, 1)**1.1; return np.round(A * (.62 * np.sin(k * .85 - t + g * .5) + .38 * np.sin(k * .37 + t + g))).astype(int)
def 压(rgb, k, hi=.90):
    """水里的颜色：往青绿里沉一点，越靠前越深；最亮的不压。"""
    u = rgb2lab(rgb); w = np.clip((hi - u[:, 0]) / .16, 0, 1); d = 1.0 - .30 * np.clip(k / 54, 0, 1)**1.2; u[:, 0] = np.floor(u[:, 0] * (1 - w + w * d) * 30) / 30; a = np.array([-.022, .010]); u[:, 1:] = u[:, 1:] * (1 - .22 * w)[:, None] + a * (w * .5)[:, None]; return lab2rgb(u)
def 远影(l, sq=1.55):
    """一层远景倒过来。第 k 行对着水线上面 k×sq 那一行。"""
    w = int(480 + 480 * l.v + 40); x0 = l.x0; ys = 2243 - CYW; o = []
    for f in range(NF):
        im = np.zeros((H0, l.w, 4), np.uint8); d = 错位(f)
        for k in range(H0):
            r = int(round(l.vy * CYW + ys - (k - 6) * sq)) - l.y0
            if 0 <= r < l.h: im[k] = np.roll(l.a[r], d[k], 0)
        m = im[..., 3] > 0; kk = np.nonzero(m)[0]; im[m, :3] = 压(im[m][:, :3], kk)
        o.append(im)
    return o
def 亮纹(l):
    """亮缝的倒影：一条直直往下的亮，两边碎成一道道横的光，越靠前越宽越碎。画在倒影1上。"""
    o = 远影(l); K0 = np.arange(H0); xc = 329 - l.x0; r = np.random.RandomState(8); N = 150; xs, ks, ls, ph = r.normal(0, 1, N), r.uniform(4, H0, N), r.uniform(3, 15, N), r.rand(N); hot = [lch(*c) for c in ((.985, .022, 104), (.95, .052, 110), (.88, .080, 118), (.76, .086, 128))]
    for f in range(NF):
        im = o[f]; d = 错位(f)
        for k in range(3, H0):
            q = k / H0; w = 12 + 12 * q + 3.5 * np.sin(k * 1.9 + 2 * np.pi * f / NF) + 3 * np.sin(k * .8 - 2 * np.pi * f / NF)
            if (k * 7 + f * 0) % 11 < 1 + 3 * q: w *= .45                                   # 有几行断开
            for c, e in ((3, 12), (2, 7), (1, 3), (0, 0)): a, b = int(round(xc + d[k] * 1.3 - w - e * (.6 + q))), int(round(xc + d[k] * 1.3 + w + e * (.6 + q))); im[k, max(a, 0):max(b, 0), :3] = hot[c]
    return o
def 碎光():
    """亮缝倒影两边散开的碎光，一道一道横的，越靠前散得越宽。跟亮缝一个速度，压在所有倒影上面。"""
    r = np.random.RandomState(8); N = 260; hot = [lch(*c) for c in ((.97, .034, 106), (.88, .076, 116), (.72, .084, 128), (.56, .074, 138))]; P_ = [(r.normal(0, 1), r.uniform(5, H0), r.uniform(4, 17), r.rand()) for _ in range(N)]; o = []
    for f in range(NF):
        im = np.zeros((H0, 480, 4), np.uint8); d = 错位(f)
        for x, k, n, p in P_:
            a = np.sin(2 * np.pi * (f / NF + p)); k = int(k); q = k / H0; n = n * (.45 + .75 * q) * a
            if n > 1.2: c = 330 + d[k] + x * (20 + 66 * q); im[k, max(int(c - n), 0):int(c + n) + 1] = (*hot[min(int(abs(x) * 1.7), 3)], 255)
        o.append(im)
    return o
def 近影(L, 高=0, sq=1.25):
    """石沿、泉石、石柱、叶子、石级倒过来。"""
    x0, w = 940, 560; A = np.zeros((420, w, 4), np.uint8); Y0_ = 1860                    # 沟坐标 1860～2280
    for l in L:
        if l.n == '8c_近岸' or 高 and l.n == '4b_湿沿': continue
        s = l.a[Y0_ - l.y0:Y0_ - l.y0 + 420, x0 - l.x0:x0 - l.x0 + w]; m = s[..., 3] > 0; A[m] = s[m]
    X = np.arange(w) + x0; wl = 水顶(X).astype(int) - 高; o = []
    for f in range(NF):
        d = 错位(f); im = np.zeros((H0, w, 4), np.uint8)
        for k in range(H0):
            kk = W0 - 高 + k - wl; r = np.round(wl - 1 - kk * sq).astype(int) - Y0_; ok = (kk >= 0) & (r >= 0); src = np.clip(np.arange(w) + d[k], 0, w - 1); im[k, ok] = A[np.clip(r[src], 0, 419)[ok], src[ok]]
        m = im[..., 3] > 0; kk = np.nonzero(m)[0]; im[m, :3] = 压(im[m][:, :3], kk, .97); o.append(im)
    return o, x0
def 水面(高=0, w=560, x0=940):
    """水面上横着的纹：靠石沿一条影子，往前是一道道细的亮纹和暗纹。每一道长出来又缩回去，一圈往左漂几格。"""
    X, Y = np.meshgrid(np.arange(w) + x0, np.arange(H0) + W0 - 高); M = 水面处(X, Y, 高); wl = 水顶(X) - 高; C = [lch(*c) for c in ((.15, .026, 156), (.24, .040, 152), (.50, .070, 138), (.70, .084, 126), (.90, .062, 114))]; r = np.random.RandomState(21); o = []
    P_ = [(r.uniform(x0, x0 + w), r.uniform(0, 1)**.8, r.uniform(4, 17), r.rand(), r.choice([0, 1, 1, 2, 2, 3], p=None)) for _ in range(150)]
    for f in range(NF):
        im = np.zeros((H0, w, 4), np.uint8); z = M & (Y < wl + 2); im[z] = (*C[0], 255); z = M & (Y == wl + 2) & (np.sin(X * .21 + 2 * np.pi * f / NF) > -.2); im[z] = (*C[0], 255)
        e = M & ~shift(M, 0, -1, False); im[e & (np.sin(X * .33 + np.sin(X * .11) * 2 - 2 * np.pi * f / NF) > .1) & (np.sin(X * .043 + 1) + .5 * np.sin(X * .017) > .35)] = (*C[3], 255)              # 近岸边上一线
        for x, t, n, p, c in P_:
            a = np.sin(np.pi * ((f / NF + p) % 1)); y = int(4 + t * 44); L_ = n * a * (.5 + .7 * t); xx = x - 7 * ((f / NF + p) % 1)
            if L_ > 1: z = M & (Y - wl == y) & (np.abs(X - xx) < L_); im[z] = (*C[c], 255)
        o.append(im)
    return o
def 圈图():
    """一滴水打出来的圈：12 帧，52×16，圈心在 (26,7)。先溅起一点，再一圈套一圈散开，靠前的一半亮、靠后的一半暗，慢慢断开没了。"""
    hi, mid, lo = lch(.95, .050, 112), lch(.66, .080, 130), lch(.16, .030, 152); o = []; r = np.random.RandomState(5); g = r.rand(90)
    for f in range(12):
        im = np.zeros((16, 52, 4), np.uint8)
        for j, d in enumerate((0, 2.6, 5.4)):
            t = f - d
            if t < 0 or t > 7.5: continue
            R = 3 + t * (2.9 - .5 * j)
            if R < 5: im[7, 23:30] = (*hi, 255); continue
            for i, a in enumerate(np.linspace(0, 2 * np.pi, 720)):
                if t > 3 and g[i // 8] < (t - 3) / 5.5: continue
                x, y = int(round(26 + R * np.cos(a))), int(round(7 + R * .29 * np.sin(a)))
                if 0 <= x < 52 and 0 <= y < 16: im[y, x] = (*(hi if np.sin(a) > .1 and t < 6 else mid if np.sin(a) > -.35 else lo if t > 1.5 else hi), 255)
        if f < 3: im[7 - 2 * (f + 1):7, 26] = (*hi, 255); im[5 - f, (24 - f, 28 + f)] = (*hi, 255)
        o.append(im)
    return o
股 = [([(1126, 2201), (1125, 2208), (1129, 2215), (1127, 2222), (1130, 2230)], 4.6, 1), ([(1148, 2209), (1151, 2215), (1149, 2222), (1152, 2230)], 3.4, 2), ([(1137, 2194), (1140, 2201), (1137, 2208), (1140, 2216), (1138, 2230)], 2.2, 3), ([(1055, 2212), (1053, 2220), (1055, 2230)], 2.6, 4)]
def 泉水(高=0):
    """水从石头缝里冒出来，顺着石头流，漫过石沿，掉进底下的水里。8 帧，132×74，左上角 (1040,2186)。"""
    C = [lch(*c) for c in ((.30, .050, 148), (.46, .068, 138), (.64, .078, 128), (.80, .070, 118), (.96, .036, 108))]; o = []; w, h = 132, 74
    for f in range(NF):
        im = np.zeros((h, w, 4), np.uint8); r = np.random.RandomState(3)
        for pts, wd, sd in 股:
            xs, ys = zip(*pts); y0, y1 = int(ys[0]), 2230; g = np.random.RandomState(sd).rand(16, 32); x_end = xs[-1]; yw = int(水顶(np.array([x_end]))[0]) - 高
            for y in range(y0, yw + 2):
                x = np.interp(y, ys, xs); hw = wd / 2 * np.interp(y, [y0, y0 + 5, y1, y1 + 1, yw], [1.5, .8, 1.25, 1.7, 1.3]) + .3 * np.sin(y * 1.3 + sd)
                for xx in range(int(np.ceil(x - hw)), int(np.floor(x + hw)) + 1):
                    v = g[int((y - y0 - f * 2) // 2) % 8, (xx * 5 + sd) % 32]; e = abs(xx - x) / max(hw, .5); c = 4 if v > .72 and e < .8 else 3 if v > .48 else 2 if v > .2 else 1; c = max(c - (e > .7), 0); im[y - 2186, xx - 1040] = (*C[c], 255)
            for i in range(int(3 + wd * 1.6)):                                              # 落进水里溅起来的
                a, p, s_ = r.uniform(-1, 1), r.rand(), r.uniform(3, 7); t = (f / NF + p) % 1; x = x_end + a * (2 + 9 * t) * wd / 3; y = yw + 1 - s_ * 4 * t * (1 - t); (0 <= x - 1040 < w) and im.__setitem__((int(y - 2186), int(x - 1040)), (*C[4 if t < .6 else 3], 255))
            for i in range(int(4 + wd * 2)):
                p = r.rand(); t = (f / NF + p) % 1; a = r.choice([-1, 1]); x = x_end + a * (2 + t * wd * 3.4); n = 1 + int(3 * (1 - t)); y = yw + 1 + int(r.uniform(0, 4) * (.4 + t)); xx = np.arange(int(x) - n, int(x) + n) - 1040; xx = xx[(xx >= 0) & (xx < w)]; (0 <= y - 2186 < h) and im.__setitem__((y - 2186, xx), (*C[4 if t < .35 else 3 if t < .7 else 2], 255))
        o.append(im)
    return o
滴 = [(1034, 2196, 2.56, 0.), (1158, 2150, 1.92, .3), (1232, 2116, 1.536, .6), (1253, 2150, 2.56, .1), (1284, 2134, 3.84, .45), (1322, 2140, 1.92, .8), (1356, 2168, 2.56, .2), (1212, 2160, 3.84, .7)]      # x、从哪儿掉、几秒一滴、从第几份开始
def 落点(x, i): return int(水顶(np.array([x]))[0]) + (16, 26, 11, 32, 21, 14, 27, 35)[i % 8]
def 波光(L):
    """水面反上来的光，在洞顶和石柱的底下晃。只画在石头上，一圈 8 帧。"""
    c = [l for l in L if l.n == '5_崖身'][0]; x0, y0, w, h = 960, 2060, 640, 180; s = c.a[y0 - c.y0:y0 - c.y0 + h, x0 - c.x0:x0 - c.x0 + w]; m = s[..., 3] > 0; X, Y = np.meshgrid(np.arange(w) + x0, np.arange(h) + y0); o = []; lab = rgb2lab(s[..., :3])
    near = np.clip((Y - 2070) / 66, 0, 1) * np.clip(1.5 - np.abs(X - 1200) / 230., 0, 1) + (noise(w, h, 46, 20, 9) - .5) * .9; gx, gy = 19, 8; nx, ny = w // gx + 3, h // gy + 3; r = np.random.RandomState(31); jx, jy, ph, sg = r.rand(ny, nx), r.rand(ny, nx), r.rand(ny, nx) * 6.28, r.choice([-1, 1], (ny, nx)); I, J = (X - x0) // gx + 1, (Y - y0) // gy + 1; xx, yy = (X - x0) / gx + 1, (Y - y0) / gy + 1
    for f in range(NF):                                                                   # 一格一个点，各绕各的小圈，两格交界的地方亮
        t = 2 * np.pi * f / NF; D = []
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): i, j = np.clip(I + a, 0, nx - 1), np.clip(J + b, 0, ny - 1); D.append(np.hypot(I + a + .08 + .84 * jx[j, i] + .22 * np.cos(ph[j, i] + sg[j, i] * t) - xx, J + b + .08 + .84 * jy[j, i] + .22 * np.sin(ph[j, i] + sg[j, i] * t) - yy))
        D = np.sort(np.stack(D), 0); z = m & (D[1] - D[0] < .03 + .10 * np.clip(near - .3, 0, .8)) & (near > .42) & (lab[..., 0] < .5); q = lab.copy(); k = np.clip((near - .3) * 1.3, .1, 1); q[..., 0] += .04 + .13 * k; q[..., 1] -= .030; q[..., 2] += .024; im = np.zeros((h, w, 4), np.uint8); im[z, :3] = lab2rgb(q[z]); im[z, 3] = 255; o.append(im)
    return o, x0, y0
盆位 = (1200, 2245)                                                                        # 木盆的中间、盆底
def 木盆(露):
    """盆的正面，56×40，盆底在第 30 行。露：盆口到水线（或盆底）几像素。看得见一点盆口里头。"""
    K = 布(0, 0, 56, 40); q = K.Q('盆'); X, Y = K.XX, K.YY; f = 30; t = f - 露; u = (Y - t) / 14.; w = 20 - 4.2 * np.clip(u, 0, 1)**1.5; m = (np.abs(X - 28) <= w) & (Y >= t) & (Y < f); 
    if 露 >= 13: m &= ~((Y >= f - 2) & (np.abs(X - 28) > w - (Y - f + 3) * 1.6))
    k = np.floor((X - 28) / (w / 20) / 4.4 + 50); fr = ((X - 28) / (w / 20) / 4.4 + 50) % 1; q.put(m, W[2]); q.put(m & (k % 2 == 1), W[3]); q.put(m & (X > 34), W[4]); q.put(m & (fr < .24), W[1]); q.put(m & ((Y == t + 4) | (Y == t + 10)), W[0]); q.put(m & ((Y == t + 5) | (Y == t + 11)) & (X > 24), W[5])
    e = ((X - 28) / 20.6)**2 + ((Y - t) / 3.2)**2; q.put(e < 1, W[3]); q.put(((X - 28) / 18.6)**2 + ((Y - t + .3) / 2.1)**2 < 1, W[0]); q.put((e < 1) & (Y > t + 1.2), W[5]); q.put((e < 1) & (Y > t + 1.2) & (X > 30), W[6]); q.put((e < 1) & (Y < t - 1.8), W[4]); return q.a
def 浮盆():
    """闸开了，水满：盆浮着，一上一下，底下是倒影。8 帧，56×40，左上角 (盆位x-28, 盆位y-22)。"""
    a = 木盆(9); o = []; 影 = a[:30][::-1].copy(); m = 影[..., 3] > 0; u = rgb2lab(影[m][:, :3]); u[:, 0] *= .60; u[:, 1:] *= .7; 影[m, :3] = lab2rgb(u); C = [lch(.86, .060, 114), lch(.60, .078, 130), lch(.16, .028, 150)]
    for f in range(NF):
        im = np.zeros((40, 56, 4), np.uint8); d = int(round(.8 * np.sin(2 * np.pi * f / NF))); e = 错位(f)
        for k in range(14): im[22 + k] = np.roll(影[k], e[min(k + 30, H0 - 1)], 0)
        for r in range(12, 30): y = r - 8 + d; k = a[r, :, 3] > 0; im[y, k] = a[r, k]
        for y, w, c in ((22 + d, 17, 2), (23 + d, 19 + f % 3, 1), (24, 22 + (f * 2) % 5, 0)): x = np.arange(28 - w, 28 + w); x = x[np.sin(x * 1.1 + f * .8 + y) > (-.2 if c != 2 else -2)]; im[y, x[(x >= 0) & (x < 56)]] = (*C[c], 255)
        o.append(im)
    return o
def 包(n, fs, v, x0, y0, 只=(1000, 1480)):
    L = 层(n, v, 1, x0, y0, fs[0].shape[1], fs[0].shape[0]); L.fs = fs; L.a = fs[0]; L.只 = 只; return L
def 全(L, F):
    """返回 {0: 闸开了的一组, 7: 闸关着的一组}, 波光。一组 = 倒影1～5、碎光、水面，从后往前。远处四张倒影两组是同一套图，关着时整张往上 7。"""
    远_ = [亮纹(l) if i == 0 else 远影(l) for i, l in enumerate(F)]; 碎 = 碎光(); c, cx, cy = 波光(L); G = {}
    for 高 in (0, 7): 尾 = '_满' if 高 else ''; n, x0 = 近影(L, 高); G[高] = [包(f'倒影{i + 1}', a, l.v, l.x0, W0 - 高) for i, (a, l) in enumerate(zip(远_, F))] + [包('碎光', 碎, .177, 0, W0 - 高), 包('倒影5' + 尾, n, 1, x0, W0 - 高), 包('水面' + 尾, 水面(高), 1, 940, W0 - 高)]
    for 高 in G:
        for l in G[高]: l.罩 = (lambda X, Y, h=高: 水面处(X, Y, h))
    return G, 包('波光', c, 1, cx, cy)
def 排好(F, L, G, 光, 前=(), 高=0):
    """从后往前。人站在 8b 和 8c 之间：画在 '人' 那个位置。"""
    N_ = {l.n: l for l in L}; return F + [N_['4b_湿沿']] + G[高] + [N_['5_崖身'], 光] + [N_[k] for k in ('6_后排', '7_前排', '7b_叶', '6b_气和水', '8_脚下')] + [包('泉水' + ('_满' if 高 else ''), 泉水(高), 1, 1040, 2186), 包('浮盆', 浮盆(), 1, 盆位[0] - 28, 盆位[1] - 22 - 高), N_['8b_小东西'], '人', N_['8c_近岸']] + list(前)
热层 = {'外_远山': 1.0, '外_沙尘': 1.6, '外_远坡': 2.0, '外_集市远': 1.6, '外_集市近': 1.0}                              # 最多挪几像素
def 热浪(l, c, cy, f):
    """外头的热气：一行一行左右挪一像素，波往上走。行按图自己的 y 算，8 帧接得上。"""
    a = 热层[l.n]; y = np.arange(270) + int(l.vy * cy); d = np.round(a * (.62 * np.sin(2 * np.pi * (f / NF + y / 13.)) + .55 * np.sin(2 * np.pi * (f / NF + y / 31. + .3)))).astype(int); return np.stack([c[i][np.clip(np.arange(480) - d[i], 0, 479)] for i in range(270)])
def 帧(S, cx, cy, f=0, at=None, s=0., 圈=None):
    """拼一帧。at：章鱼脚底；s：过了几秒（管水珠）。"""
    import 定稿 as DG
    im = np.zeros((270, 480, 3), np.uint8); X, Y = np.meshgrid(np.arange(480) + cx, np.arange(270) + cy); 高 = 7 if any(not isinstance(l, str) and l.n == '水面_满' for l in S) else 0; M = 水面处(X, Y, 高); 圈 = 圈 or 圈图(); hi = lch(.95, .05, 110)
    for l in S:
        if l == '人':
            if at: im = 章鱼(im, cx, cy, at)
            continue
        if getattr(l, 'fs', None): l.a = l.fs[f % NF]
        if 不放(l, cy, cx): continue
        if getattr(l, '只', None) and not l.只[0] <= cx <= l.只[1]: continue
        c = l.屏(cx, cy)
        if l.n in 热层: c = 热浪(l, c, cy, f)
        m = c[..., 3] > 0
        if getattr(l, '罩', None): m = m & l.罩(X, Y)
        im = np.where(m[..., None], c[..., :3], im)
        if not l.n.startswith('水面'): continue
        if at:                                                                            # 章鱼的倒影：上下翻，每行照 错位 挪，压暗
            a = DG.octo_lit(朝(at[0])); d = 错位(f % NF); wl = int(水顶(np.array([at[0]]))[0]) - 高
            for k in range(H0):
                y = W0 - 高 + k - cy; r = 60 - int(round((W0 - 高 + k - wl) * 1.25)) + (6 if not 高 else 1)
                if W0 - 高 + k >= wl and 0 <= y < 270 and 0 <= r < 61:
                    for i in range(a.shape[1]):
                        x = at[0] - cx - 48 + i + d[k]
                        if a[r, i, 3] > 127 and 0 <= x < 480 and M[y, x]: u = rgb2lab(a[r, i, :3][None].astype(np.uint8))[0]; u[0] = u[0] * (.76 - .20 * k / H0); u[1:] = u[1:] * .56 + np.array([-.016, .010]); im[y, x] = lab2rgb(u[None])[0]
        for i, (x, y0, per, ph) in enumerate(滴):
            yl = 落点(x, i); t = (s / per + ph) % 1 * per; fall = .48
            if fall <= t < fall + 12 * .09: g = 圈[int((t - fall) / .09)]; yy, xx = np.nonzero(g[..., 3]); a, b = xx + x - 26 - cx, yy + yl - 7 - cy; k = (a >= 0) & (a < 480) & (b >= 0) & (b < 270); a, b, yy, xx = a[k], b[k], yy[k], xx[k]; k = M[b, a]; im[b[k], a[k]] = g[yy[k], xx[k], :3]
    for i, (x, y0, per, ph) in enumerate(滴):
        t = (s / per + ph) % 1 * per
        if t < .48: y = int(y0 + (落点(x, i) - y0) * (t / .48)**2) - cy; n = 2 + int(5 * t / .48); 0 <= x - cx < 480 and im.__setitem__((slice(max(y - n, 0), max(y, 0)), x - cx), hi)
    return im
if __name__ == '__main__':
    L = B.读('di.npz'); F = 远.取(); G, 光 = 全(L, F); 前_ = B.读('fg.npz'); 开, 关 = 排好(F, L, G, 光, 前_), 排好(F, L, G, 光, 前_, 7); o = []; T = Path('/private/tmp/claude-501/s/787021551016/scratchpad')
    for cx, cy, at, Z in ((1012, 2028, (1262, 2234), 开), (1012, 2028, (1262, 2234), 关), (1130, 2036, (1370, 2237), 开), (1130, 2036, (1370, 2237), 关)): im = 帧(Z, cx, cy, 3, at, .9); o.append(im); nums(f'{cx},{cy}', im)
    save(np.concatenate([np.concatenate(o[:2], 1), np.concatenate(o[2:], 1)], 0), T / 'di.png', 2)
