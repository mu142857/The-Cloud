"""黑道两头的五张图，和黑道自己的顶、底。跑：python3 -B 洞口.py　写到 凉沟/洞口/。坐标是沟坐标，每张左上角在 洞口/位置.json。
1 崖缝厚边：崖柱是有厚度的石头，从亮的外脸一阶一阶退进去，最里头黑；2 洞口往里的石壁：外头的光一块石头一块石头地暗下去；3 洞外的崖加宽到 x 500；
4 东口门洞厚边；1、5 是同一张从 x 0 切开的（外崖盖在 5 上头淡掉，1 自己淡入，怎么叠都不露缝），底下的沙和土一条条伸进洞里。都从洞外真实的样子（打磨前/洞口/洞外原样.png，左上角 (-150, 1490)）往里暗，所以接得上。"""
from 埋物 import *; import 崖石, 土层, shutil; from 沟土 import 涂, 圆石, 胀; from pathlib import Path; from PIL import ImageFilter
ART = Path(__file__).resolve().parents[3] / 'art/sand_town'; 沟 = ART / '凉沟'; OUT = 沟 / '洞口'; OLD = ART / '地面_新/打磨前/洞口'; M = json.loads((OLD / '轮廓.json').read_text()); 黑 = (10, 5, 2); AT = {}
lab_ = lambda a: KG.rgb2lab(a[..., :3])
def 线(side, i, Y): r = M[side]; return np.interp(Y, [q[0] for q in r], [q[i] for q in r])
def 存(n, a, at): OUT.mkdir(exist_ok=True); Image.fromarray(a).save(OUT / f'{n}.png'); AT[n] = dict(左上=at, 宽高=[a.shape[1], a.shape[0]])
def 阶(Y, sd, 高=(9, 26), 深=5.):
    """石头一层一层的，每层退进去多少不一样：给每一行一个横的错动，层和层之间有茬。"""
    r = np.random.default_rng(sd); e = [1480.]
    while e[-1] < 2060: e.append(e[-1] + r.uniform(*高))
    k = r.uniform(-1, 1, len(e) + 1) * 深; i = np.clip(np.searchsorted(e, Y) - 1, 0, len(e) - 1); t = Y - np.asarray(e)[i]; return k[i], t, i
def 西():
    u = np.array(Image.open(OLD / '洞外原样.png').convert('RGBA')); x0, y0 = -150, 1490; h, w = u.shape[:2]; B = Board(x0, y0, w, h); B.a[...] = u; X, Y = B.X, B.Y; U = lab_(u); a = np.zeros_like(u)
    xm, xr, xo, xl = 线('west', 3, Y), 线('west', 4, Y), 线('west', 6, Y), 线('west', 1, Y); 崖身 = Y < 1911 + 1.5 * wave(X, 9, 9501)
    # 崖柱的断面：亮脸到头是一条折边，折边里头四阶
    s, t, i = 阶(Y + .10 * X + 2 * wave(X, 23, 9502), 9503); p = X - xm - .6 * s - 1.6 * wave(Y, 6, 9504); q = U.copy(); c = U[:, 146:152].mean(1)[:, None, :]      # 岩层的颜色跟着崖走
    q[..., 0] = c[..., 0]; q[..., 1] = c[..., 1]; q[..., 2] = c[..., 2]; L = np.where(p < 1, .275, np.where(p < 5 + .5 * s, .235, np.where(p < 10 + .7 * s, .195, .155))) + .5 * (c[..., 0] - .42) * (p < 9) - .025 * (t < 1.6) + .020 * ((t >= 1.6) & (t < 3) & (p < 9)); q[..., 0] = np.where(p < 14 + s, L, .12); q[..., 1:] *= np.where(p < 14, .85, .5)[..., None]
    右边 = xo - 9 + .9 * 阶(Y - .16 * X, 9505, (7, 22), 7.)[0] + 2 * wave(Y, 9, 9506) + 1.2 * wave(Y, 3.7, 9507); 左边 = xm - 3 + .5 * s + 1.4 * wave(Y, 7, 9508); m = 崖身 & (X >= 左边) & (X < 右边); 涂(B, m, q, .10); k = m & (q[..., 0] <= .13); B.a[k, :3] = 黑
    r = 右边 - X; 边 = m & (r < 3.2) & (Y > 1700) & (bn(X, Y, 9, 13, 9509) > -.05); B.a[边, :3] = (34, 16, 7); 边 = m & (r < 1.3) & (Y > 1760) & (bn(X, Y, 7, 9, 9510) > .12); B.a[边, :3] = (58, 30, 13)      # 里沿让反光蹭着一点
    # 底下的土：亮路面的土往洞里斜着暗，一条土层一条土层地错着走
    y = Y + .10 * X + 1.6 * wave(X, 31, 9511); rr = np.random.default_rng(9517); e = [1880.]
    while e[-1] < 2040: e.append(e[-1] + rr.choice([3.4, 5, 7, 9.5, 13], p=[.22, .28, .24, .16, .10]))
    e = np.array(e); g = np.clip(np.searchsorted(e, y) - 1, 0, len(e) - 2); 长 = rr.uniform(-13, 30, len(e)); 长[1::3] -= 16; f_ = (y - e[g]) / (e[g + 1] - e[g]); 尖 = 9 * (2 * np.abs(f_ - .5)) ** 1.8      # 沙和土一条条伸进去，长短不一，头是圆尖的
    dg = 40 + 1.25 * X + .55 * (Y - 1914) - 长[g] * np.clip((X + 58) / 46., 0, 1) + 尖 + 6 * bn(X, Y * 2.2, 27, 13, 9512) + 2.5 * wave(Y, 5, 9513); 土_ = ~崖身 & (Y < 2024); q = U.copy(); 级 = np.digitize(dg, (-32, -18, -4, 10, 24, 39)); 级 = np.where(Y < 1919 + 1.2 * wave(X, 9, 9515), np.minimum(级, 5), 级); 乘 = np.array([1., .78, .60, .45, .33, .24, 0.])[级]; q[..., 0] = .10 + (U[..., 0] - .10) * 乘; q[..., 1:] *= (.4 + .6 * 乘)[..., None]; z = 土_ & (级 > 0) & (级 < 6) & (X < 40); 涂(B, z, q, .10)
    k = 土_ & (级 == 6) & (X < 0); 地 = np.array(Image.open(沟 / '黑道/8_脚下.png').convert('RGBA')); xs = np.clip(-X * .8 + 5 * bn(X, Y, 13, 7, 9518), 1, 110).astype(int); B.a[k, :3] = 地[np.clip(Y - 1670, 0, 353).astype(int), xs + 20, :3][k]; z |= k; al = m | z      # x 0 往左接着铺黑道自己的土，往右露出黑道原来的地
    a[al] = B.a[al]; a[al, 3] = 255
    a[(a[..., 3] > 0) & (a[..., :3].max(-1) == 0)] = (*黑, 255); 存('1_崖柱厚边_外', a[:534, 10:150].copy(), [-140, 1490]); 存('5_崖柱厚边_里', a[:534, 150:190].copy(), [0, 1490])
def 块号(rgb, cut):
    """一块块石头：不过石缝的连成一片。"""
    h, w = cut.shape; n = np.full((h, w), -1, int); k = 0
    for y in range(h):
        for x in range(w):
            if cut[y, x] or n[y, x] >= 0: continue
            st = [(y, x)]; n[y, x] = k
            while st:
                b, a = st.pop()
                for d, c in ((b + 1, a), (b - 1, a), (b, a + 1), (b, a - 1)):
                    if 0 <= d < h and 0 <= c < w and n[d, c] < 0 and not cut[d, c]: n[d, c] = k; st.append((d, c))
            k += 1
    return n, k
def 石壁():
    b = np.array(Image.open(沟 / '黑道/5_洞壁.png').convert('RGBA')); a = b[0:250, 10:180].copy(); B = Board(-10, 1670, 170, 250); B.a[...] = a; X, Y = B.X, B.Y; L = lab_(a); g = np.array(Image.fromarray(np.clip(L[..., 0] * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9))) / 255.; 地 = np.array(Image.open(沟 / '黑道/8_脚下.png').convert('RGBA'))[0:250, 10:180, 3] > 0
    # 自己摆石头：下半截是垒过的碎石，越往上越大块，最后是整片的岩
    r = np.random.default_rng(9521); P = []; y = 1908.
    while y > 1672:
        k = np.clip((1908 - y) / 200., 0, 1); hh = 13 + 30 * k + r.uniform(-2, 3); x = -26. + r.uniform(0, 20)
        while x < 176: w = hh * r.uniform(1.0, 2.1); P.append((x + w / 2, y - hh / 2 + r.uniform(-.25, .25) * hh, w, hh)); x += w
        y -= hh * .92
    P = np.array(P); u, v = X + 3 * wave(Y, 13, 9522) + 1.2 * wave(Y, 5, 9523) + 9 * bn(X, Y, 21, 15, 9524) + 4 * bn(X, Y, 7, 5, 9534), Y + 2.5 * wave(X, 17, 9525) + 1.2 * wave(X, 6, 9526) + 7 * bn(X, Y, 23, 13, 9527) + 3 * bn(X, Y, 7, 5, 9535)
    dd = np.stack([np.abs((u - px) / pw) ** 1.25 + np.abs((v - py) / ph) ** 1.25 for px, py, pw, ph in P]); o = np.argsort(dd, 0); n = o[0]; gap = np.take_along_axis(dd, o[1:2], 0)[0] - np.take_along_axis(dd, o[:1], 0)[0]; cx, cy, pw, ph = (P[n, j] for j in range(4)); 缝 = gap < .062 + .05 * bn(X, Y, 13, 9, 9533)
    rr = np.random.default_rng(9528); jit = rr.uniform(-1, 1, len(P)); 距 = cx + 2 * jit[n] * 9 + .62 * np.maximum(1836 - cy, 0) ; 光 = np.clip(1 - (距 - 4) / 128., 0, 1); 缩 = (cx < 24) & (jit[n] < -.15); 光 = np.where(cx < 24, 光 * .74, 光) * np.where(缩, .42, 1); 级 = np.round(光 * 6) / 6       # 一块石头一个亮度；贴着黑缝那一列暗一档，有几块缩在黑里
    fx, fy = (u - cx) / pw, (v - cy) / ph; 面 = np.where(-fx * 1.1 - fy * .8 + .18 * bn(X, Y, 9, 7, 9529) > .34, 1, np.where(-fx * 1.1 - fy * .8 + .18 * bn(X, Y, 9, 7, 9529) < -.26, -1, 0)); q = np.zeros(L.shape); q[..., 0] = .185 + .020 * jit[n] + .225 * 级 ** 1.3 + 面 * (.012 + .045 * 级) - np.where(缝, .030 + .065 * 级, 0); q[..., 0] -= .02 * (Y < 1700 + 14 * bn(X, Y, 31, 9, 9530)); q[..., 1] = .020 + .018 * 级 + .006 * jit[n]; q[..., 2] = .018 + .028 * 级
    e = (~缝) & np.roll(缝, 1, 0) & (级 > .3) & (fx < .25) & (bn(X, Y, 9, 9, 9531) > -.15); q[..., 0] += .05 * e
    w1 = np.clip((160 - X - 26 * bn(X, Y, 25, 17, 9532)) / 46, 0, 1); 混 = w1 > .5 + .0 * X; near = np.where(混[..., None], q, L); m = ~地; 涂(B, m, near, .12); 旧 = m & ~混; B.a[旧] = a[旧]; B.a[..., 3] = 255
    B.a[地] = a[地]; B.a[X < 2] = 0; 存('2_洞口石壁', B.a.copy(), [-10, 1670])
def 宽崖():
    D_ = ART / '逆光/暗渠/东头_接长'; f = np.zeros((484, 260, 4), np.uint8)
    for n in ('cliff', 'main'): t = np.array(Image.open(D_ / f'{n}.png').convert('RGBA'))[15:499]; k = t[..., 3] > 0; f[:t.shape[0], :t.shape[1]][k] = t[k]
    W = 500; B = Board(0, 1500, W, 484); B.a[:, :260] = f; X, Y = B.X, B.Y; xi = X.astype(int); yi = Y.astype(int) - 1500; 路 = 1914
    # 三道石棱把新的 240 像素分成几面；每面从原来的崖上另取一段岩层，上下错几格
    棱 = [[(318, 1500), (322, 1560), (306, 1588), (311, 1660), (326, 1700), (298, 1722), (304, 1790), (301, 1850), (309, 1916)], [(408, 1500), (396, 1548), (404, 1610), (378, 1634), (384, 1720), (392, 1768), (371, 1790), (376, 1916)], [(470, 1500), (478, 1580), (455, 1604), (468, 1690), (482, 1760), (489, 1840), (494, 1916)]]
    e = [np.interp(Y, *zip(*[(y, x) for x, y in [c for p, q in zip(P, P[1:]) for c in 崖石.chip(p, q, .10, 13)[:-1]] + [P[-1]]])) + .8 * wave(Y, 5, 9540 + i) for i, P in enumerate(棱)]
    src = f.copy(); 面 = (X >= e[0]).astype(int) + (X >= e[1]) + (X >= e[2]); S = np.zeros_like(X); dy = np.zeros_like(X); 去 = lambda x, a, b: a + np.abs((x - a) % (2 * (b - a)) - (b - a))
    串 = lambda c, r_, sd: c + r_ * np.clip(1.1 * bn(X, Y, 71, 9, sd) + .3 * bn(X, Y, 23, 4, sd + 1), -1, 1); w0 = np.clip((X - 259) / 26., 0, 1)      # 一条条横着错开取，不照镜子
    S = 259 * (1 - w0) + 串(232, 24, 9541) * w0; S = np.where(面 == 1, 串(166, 15, 9543), S); dy = np.where(面 == 1, -7 - .05 * (X - 310), dy); S = np.where(面 == 2, 串(56, 22, 9545), S); dy = np.where(面 == 2, 9 + .04 * (X - 380), dy); S = np.where(面 == 3, 串(228, 22, 9547), S); dy = np.where(面 == 3, -4, dy)
    y2 = Y - 1500 + dy + 3 * wave(X, 61, 9550) + 1.3 * wave(X, 19, 9551); 脚 = 366 + 3 * wave(X, 17, 9552); y2 = np.where(y2 > 脚, 脚 - (y2 - 脚) * .8, y2); y2 = np.where(y2 < 0, -y2, y2); a = src[np.clip(y2, 0, 483).astype(int), np.clip(S, 0, 259).astype(int)]
    新 = (X >= 260) & (Y < 路); B.a[新] = a[新]; lab = lab_(B.a); 脊亮 = (lab[..., 0] > .78) & 新; med = np.array([np.array(Image.fromarray(B.a[..., c]).filter(ImageFilter.MedianFilter(7))) for c in range(3)]).transpose(1, 2, 0); B.a[胀(脊亮, 1) & 新, :3] = med[胀(脊亮, 1) & 新]
    lab = lab_(B.a); v = np.zeros(X.shape); 折 = [(338, 1500, 352, 1916), (425, 1500, 418, 1916)]
    for i, (z, sd) in enumerate(zip(e, (9560, 9563, 9566))):
        d = z - X + 3 * bn(X, Y, 9, 13, sd); 强 = 1. if sd < 9566 else np.where(Y < 1620, 1., .45); v -= 强 * .060 * ((d > 0) & (d < 7)) + .035 * ((d >= 7) & (d < 16)) + .018 * ((d >= 16) & (d < 27)); d = X - z; v += .018 * ((d >= 1) & (d < 15 + 5 * bn(X, Y, 13, 17, sd + 1))) - .030 * (d > [44, 40, 99][i] + 9 * bn(X * .3, Y, 9, 33, sd + 2) + .05 * (Y - 1700)) * (面 == i + 1)
    v -= .022 * (新 & (面 == 0) & (X > 268 + 6 * wave(Y, 40, 9570) + .06 * (Y - 1700)) ); v = np.where(新, v, 0); lab[..., 0] += v; 涂(B, 新 & (v != 0), lab)
    for z, sd in zip(e, (9571, 9572, 9573)): k = 新 & (np.abs(X - np.round(z)) < .6) & (bn(X * 0, Y, 9, 23, sd) > (-.22 if sd == 9571 else -.05)) & ((sd != 9573) | (Y < 1612)); B.a[k, :3] = (246, 206, 150)
    # 路面：原来那条沙接着铺，沙沿高低照旧
    k = (X >= 260) & (Y >= 路); s2 = 259 * (1 - w0) + (135 + 118 * np.clip(1.3 * bn(X, Y, 90, 4, 9574) + .5 * bn(X, Y, 23, 2, 9575), -1, 1)) * w0; y3 = np.clip(yi + np.round(w0 * 1.6 * wave(X, 37, 9576) * (yi > 424)), 0, 483).astype(int); B.a[k] = src[y3, np.clip(s2, 0, 259).astype(int)][k]
    # 崖脚：塌下来的两堆，一大一小，不照抄左边
    for x, w, h, sd in ((338, 78, 27, 9586), (384, 19, 10, 9583), (290, 13, 7, 9582), (456, 27, 22, 9585)):
        k0 = B.a.copy(); 崖石.块(B, (Y < 1916) & (X > 262), x, 1915, w, h, sd, .335, .8, None, 1); z = (B.a != k0).any(-1); up = z & ~np.roll(z, 1, 0) & (bn(X, Y, 9, 9, sd) > -.3) & (Y < 1910); B.a[up, :3] = (238, 190, 136)
    B.a[..., 3] = 255; assert (B.a[:, :260] == np.dstack([f[..., :3], np.full(f.shape[:2], 255, np.uint8)])).all(); 存('3_洞外的崖_宽', B.a, [0, 1500])
def 东():
    k_ = np.array(Image.open(沟 / '沟口/5_崖身.png').convert('RGBA')); B = Board(935, 1490, 90, 540); X, Y = B.X, B.Y; xl, xm, xr, xo = 线('east', 1, Y), 线('east', 3, Y), 线('east', 4, Y), 线('east', 6, Y)
    # 外脸的颜色从沟口那边的岩壁上取
    row = np.zeros((540, 3)); 
    for y in range(540):
        Yk = 1490 + y; c = None
        if 0 <= Yk < 1040: c = k_[Yk, 14:46]
        row[y] = (.315, .022, .030)
    s, t, i = 阶(Y - .10 * X + 2 * wave(X, 23, 9602), 9603, (5, 44), 6.); 深断 = np.isin(i, (3, 8, 13)); s = s - 6 * 深断; 口_ = (Y > 1822) & (Y < 1904); 大 = np.interp(Y, *zip(*[(1490, 1011), (1521, 1013), (1526, 1007), (1540, 1006), (1546, 1012), (1600, 1014), (1611, 1009), (1615, 1003), (1628, 1002), (1633, 1010), (1664, 1012), (1668, 1007), (1700, 1006), (1705, 1012), (1716, 1013), (1722, 1008), (1777, 1005), (1822, 1012)])); 直 = np.maximum(xr, xm); 右边 = np.round(np.where(Y < 1800, 大 + 1.3 * wave(Y, 9, 9613) + .8 * wave(Y, 3.7, 9614), 直)); p = 右边 - X + .6 * s + 1.4 * wave(Y, 6, 9604); r = np.random.default_rng(9605); 色 = r.uniform(-1, 1, 99)[i % 99]; q = np.zeros(X.shape + (3,))
    绿 = np.clip((Y - 1700) / 200., 0, 1); q[..., 0] = np.where(p < 3 + .4 * s, .33, np.where(p < 7 + .6 * s, .265, np.where(p < 12 + .8 * s, .205, np.where(p < 17 + s, .155, .12)))) + .022 * 色 * (p < 12) - (.030 + .02 * 深断) * (t < 1.6 + 2.5 * 深断) * (p < 14) + .020 * ((t >= 1.6) & (t < 3)) * (p < 9) * (bn(X, 0 * Y, 9, 9, 9611) > -.2); q[..., 1] = .030 - .016 * 绿 + .006 * 色; q[..., 2] = .024
    左边 = xl + 7 + .9 * 阶(Y + .16 * X, 9606, (7, 22), 7.)[0] + 2 * wave(Y, 9, 9607) + 1.2 * wave(Y, 3.7, 9608); m = (X >= 左边) & (X < 右边); 涂(B, m, q, .10); k = m & (q[..., 0] <= .135); B.a[k, :3] = 黑
    苔 = m & (bn(X, Y, 11, 7, 9609) > .24) & (p < 11) & (Y > 1660); lb = lab_(B.a); lb[..., 0] += .02; lb[..., 1] = -.030; lb[..., 2] = .040; 涂(B, 苔, lb, .10); al = m
    B.a[..., 3] = np.where(al, 255, 0); B.a[~al] = 0; 存('4_东口厚边', B.a, [935, 1490])
def 黑道():
    """黑道自己的顶和底：原来脚底下一整片平黑，顶上一条平的。底铺上土层，往下越来越暗；顶上垂下来几坨大石头，露着断口。灯和天光照不到，只差一点点。"""
    f = {n: 沟 / f'黑道/{n}.png' for n in ('5_洞壁', '8_脚下')}; A = {}
    for n, p in f.items():
        o = OLD / f'{n}.png'
        if not o.exists(): shutil.copy2(p, o)
        A[n] = np.array(Image.open(o).convert('RGBA'))
    a = A['8_脚下']; h, w = a.shape[:2]; B = Board(-20, 1670, w, h); B.a[...] = a; X, Y = B.X, B.Y; ok = a[..., 3] > 0; 平 = ok & (np.abs(a[..., :3].astype(int) - (22, 9, 3)).sum(-1) < 8); top = np.argmax(ok, 0) + 1670; d = Y - top[None]; 收 = np.clip((1004 - X + 9 * bn(X, Y, 15, 11, 9621)) / 46, 0, 1)
    dv, dh = 土层.层(X * .9, (Y - 1700) * .8 + .05 * X - 9 * wave(X, 310, 9622), 9623); o, w_, dd = 土层.错(X * .9, (Y - 1700) * .8, 9623); big = bn(X - 1.3 * o - .6 * Y, Y, 120, 46, 9624); q = np.zeros(X.shape + (3,)); 深 = np.clip((d - 8) / 95., 0, 1)
    q[..., 0] = .188 + dv * .85 + np.where(big > .24, .016, np.where(big < -.24, -.014, 0)) - .040 * np.floor(深 * 4) / 4; q[..., 0] = .150 + (q[..., 0] - .150) * 收; q[..., 1] = .024 + .004 * (big > .24); q[..., 2] = .024 + .004 * (dh > 1); 涂(B, 平, q, .125)
    for x, yb, ww, hh, sd in ((96, 1954, 46, 25, 9631), (131, 1957, 22, 13, 9632), (318, 1978, 58, 34, 9633), (366, 1974, 21, 13, 9634), (560, 1990, 34, 20, 9635), (742, 1970, 64, 36, 9636), (700, 1976, 24, 15, 9637), (884, 1952, 30, 18, 9638)):
        qd = q.copy(); qd[..., 0] = np.maximum(q[..., 0], .172) + .006; k0 = B.a.copy(); 圆石(B, 平, qd, x, yb, ww, hh, sd, -1.)
    B.a[..., 3] = a[..., 3]; Image.fromarray(B.a).save(f['8_脚下']); 底图 = B.a.copy()
    a = A['5_洞壁']; B = Board(-20, 1670, w, h); B.a[...] = a; g = (np.abs(a[..., :3].astype(int) - (22, 9, 3)).sum(-1) < 8) & ok; B.a[g] = 底图[g]
    # 顶：几坨大石头垂下来，高低、宽窄都不一样；底面最暗，朝洞口的一面亮半档
    L = lab_(a); 根 = np.zeros(ok.shape, bool); med = np.array(Image.fromarray(np.clip(L[..., 0] * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(41))) / 255.; 根 = (L[..., 0] > med + .030) & (L[..., 2] > .040)
    沿 = np.interp(X, [-20, 30, 96, 130, 186, 214, 290, 352, 402, 470, 520, 600, 640, 716, 768, 850, 905, 960, 1020], [1716, 1721, 1737, 1752, 1755, 1731, 1722, 1734, 1758, 1763, 1737, 1727, 1742, 1748, 1725, 1731, 1752, 1744, 1722]) + 7 * bn(X, 0 * Y, 27, 9, 9641) + 2.5 * wave(X, 13, 9642) + 1.3 * wave(X, 5, 9643); 根 &= ~((Y < 沿 - 1) & (X > 225) & (X < 312)); m = (Y < 沿) & ~根 & (X < 1008); t = 沿 - Y
    分 = [96, 206, 296, 372, 498, 610, 700, 776, 880, 972]; i = sum((X + .35 * (Y - 1700) + 5 * wave(Y, 17, 9644) > x).astype(int) for x in 分); e = np.min([np.abs(X + .35 * (Y - 1700) + 5 * wave(Y, 17, 9644) - x) for x in 分], 0); r = np.random.default_rng(9645).choice([-.010, 0, .010, .016], 20)[i]
    c = L.copy(); bb = bn(X - .7 * Y, Y, 38, 15, 9646); c[..., 0] = .196 + r + np.where(bb > .2, .014, np.where(bb < -.2, -.012, 0)) - .034 * (t < 4 + 2 * wave(X, 6, 9647)) - .018 * (t < 11 + 6 * bn(X, Y, 15, 7, 9648)) - .034 * (e < 1.3) + .014 * ((e >= 1.3) & (e < 3.5)); c[..., 0] = .150 + (c[..., 0] - .150) * 收; c[..., 1] = .022; c[..., 2] = .024; 原 = a[0, 0, :3].copy(); 原L = KG.rgb2lab(原[None, None])[0, 0]; 上 = np.clip((Y - 1674 - 9 * bn(X, Y, 37, 7, 9651) - 3 * wave(X, 11, 9652)) / 20., 0, 1); c = 原L + (c - 原L) * (np.ceil(上 * 4) / 4)[..., None]; 涂(B, m, c, .125); k0 = m & (上 <= 0); B.a[k0, :3] = 原; B.a[:2, :, :3] = np.where(根[:2, :, None], B.a[:2, :, :3], 原)      # 再往上是一整片暗色，慢慢收过去，镜头抬高也没有横边
    影 = (Y >= 沿) & (Y < 沿 + 9 + 5 * bn(X, Y, 19, 7, 9649)) & ~根 & ok ^ True; 影 = (Y >= 沿) & (Y < 沿 + 9 + 5 * bn(X, Y, 19, 7, 9649)) & ~根 & (X < 1008) & ~ok; 崖石.调(B, 影, -.022) if False else None; l2 = lab_(B.a); l2[..., 0] -= .020; 涂(B, 影, l2, .125)
    B.a[..., 3] = a[..., 3]; Image.fromarray(B.a).save(f['5_洞壁'])
if __name__ == '__main__':
    黑道(); 西(); 石壁(); 宽崖(); 东(); (OUT / '位置.json').write_text(json.dumps(dict(_说明='黑道两头五张图。左上 = 沟坐标。1、4、5 换掉代码画的纯黑厚边：1 跟着（1-外崖）淡入，5 一直不透明、放在外崖后面，两张从 x 0 切开不重叠；2 盖在 黑道/5_洞壁 后面、8_脚下 前面，有了它 cave_eyes 里那片暖光（l1）关掉；3 换掉 洞外的崖（原来 260 宽那截一个像素没动）', **AT), ensure_ascii=False, indent=1)); print('画了', {k: v['宽高'] for k, v in AT.items()})
