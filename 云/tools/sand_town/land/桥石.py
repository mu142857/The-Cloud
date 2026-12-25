"""集市老桥的桥身，砌石的画法（12-25，作者看了旧的说「这么劣质的墙？」以后重来）。集桥.py 画的时候调它。
先把石头一块块排出来（每块有自己的宽、高、歪、圆角、鼓多少），再打光。大块的明暗、哪里塌了、哪里拿泥砖补过，全按「这块石头的中心」取，
所以深浅的边界都沿着石缝走，不会再有浮在墙上的圆斑；补的砖和老石头自然咬在一起。
主次：看() 给每块石头一个 0..1，低的地方石缝压得很淡、邻居并成一片；一屏只有一两处接近 1。"""
from 埋物 import *; import 集桥 as Q, 崖石; from 集桥 import ST, SL, SR, ARCH, PIERS, A0, A1, A2, A3, ground, hole, foot, at
STONE = Q.STONE
def 偏(dh, dc=0.): return KG.ramp([(l, max(c + dc, .02), h + dh) for l, c, h in ((.20, .040, 24), (.28, .050, 30), (.36, .056, 36), (.44, .060, 43), (.52, .066, 50), (.60, .072, 56), (.68, .078, 62), (.76, .078, 68), (.84, .066, 76), (.92, .046, 86))], 37)
ROSE, OCHRE = 偏(-3, .003), 偏(4, .004); BRICK = 偏(1, .009); ADOBE = 偏(6, .010)
def 在(B, x0, y0, x1, y1): return x1 > B.x0 + 4 and x0 < B.x0 + B.w - 4 and y1 > B.y0 + 4 and y0 < B.y0 + B.h - 4
def P_(v): return np.floor(v * 50 + .5) / 50              # 亮度并成一档一档（.02 一档）
# ---------------------------------------------------------------- 排石头
class 层砌:
    """一层层的砌石。y0..：每层多高；wd：宽是高的几倍。整座桥一次排好，分段画也对得上。"""
    def __init__(s, seed, y0, hs, wd, x0=8060, x1=11940, n=60, split=.16):
        r = np.random.default_rng(seed); s.seed, s.split = seed, split; s.e = np.cumsum(np.r_[y0, r.choice(hs, n) + r.uniform(-1.5, 1.5, n)]); s.J = []
        for k in range(n): h = s.e[k + 1] - s.e[k]; w = h * np.where(r.random(400) < .22, r.uniform(.75, 1.05, 400), r.uniform(*wd, 400)); s.J.append(np.cumsum(np.r_[x0 - r.uniform(0, 40), w]))
    def __call__(s, X, V, gap=(.5, 1.5), rad=(2., 5.5), rough=.9):
        sd = s.seed; i = np.clip(np.searchsorted(s.e, V.ravel(), 'right') - 1, 0, len(s.J) - 1).reshape(V.shape); j = np.zeros(X.shape, int); a = np.zeros(X.shape); b = np.zeros(X.shape); lean = 2.6 * (V - s.e[i]) / 20
        for k in np.unique(i):
            o = i == k; J = s.J[k]; q = X[o]
            jj = np.clip(np.searchsorted(J, q, 'right') - 1, 0, len(J) - 2); jj = jj; L0 = J[jj]; L1 = J[jj + 1]; t = lean[o]; ka = (cellrand(jj, k, sd + 1) - .5) * 2 * t; kb = (cellrand(jj + 1, k, sd + 1) - .5) * 2 * t; go = np.where(q < L0 + ka, -1, np.where(q >= L1 + kb, 1, 0)); jj = np.clip(jj + go, 0, len(J) - 2); j[o] = jj; a[o] = J[jj] + (cellrand(jj, k, sd + 1) - .5) * 2 * t; b[o] = J[jj + 1] + (cellrand(jj + 1, k, sd + 1) - .5) * 2 * t
        t0, t1 = s.e[i], s.e[i + 1]; R = lambda n: cellrand(j, i, sd + n); cut = (R(2) < s.split) & (t1 - t0 > 17); mid = t0 + (t1 - t0) * (.40 + .24 * R(3)); lowr = cut & (V >= mid); u0 = np.where(lowr, mid, t0); u1 = np.where(cut & ~lowr, mid, t1); s.i, s.j = i, j * 2 + lowr
        g = gap[0] + (gap[1] - gap[0]) * R(4) ** 2; w_ = rough * bn(X, V, 9, 7, sd + 5) + .5 * rough * bn(X, V, 4, 4, sd + 6); s.l, s.r, s.t, s.b = X - a - g + w_, b - X - g * .5 + w_, V - u0 - g - .8 * R(7) + w_, u1 - V - g * .3 + w_
        rr = np.minimum(rad[0] + (rad[1] - rad[0]) * cellrand(s.j, i, sd + 8), np.minimum(b - a, u1 - u0) * .42); dx, dy = np.minimum(s.l, s.r), np.minimum(s.t, s.b); s.d = np.where((dx < rr) & (dy < rr), rr - np.hypot(np.maximum(rr - dx, 0), np.maximum(rr - dy, 0)), np.minimum(dx, dy)); s.cx, s.cy, s.w, s.h = (a + b) / 2, (u0 + u1) / 2, b - a, u1 - u0; s.V = V; return s
    def R(s, n): return cellrand(s.j, s.i, s.seed + n)
def 石光(M, X, V, A, k=1.):
    """一块石头自己的明暗：上边左边接光，右边底下背光，肚子上凿出来的两三个面，角上磕掉一点。A 低的地方全都收着。"""
    d = M.d; id_ = M.j * 13.7 + M.i * 31.1; bev = 1.1 + 1.6 * M.R(21); lit = (M.t < bev) & (M.t <= M.r) | (M.l < bev * .8) & (M.l < M.b); drk = ~lit & ((M.b < bev * 1.25) | (M.r < bev))
    brk = bn(X + 7 * id_, V, 11, 11, M.seed + 22); lit &= brk > -.35; drk &= brk < .55; a = (M.R(23) - .5) * 2.2; f = (X - M.cx) / np.maximum(M.w, 1) * 2 * a + (V - M.cy) / np.maximum(M.h, 1) * 1.6 + .55 * bn(X + 5 * id_, V + 3 * id_, 15, 9, M.seed + 24) + (M.R(25) - .5) * .8
    v = (.034 * lit - .034 * drk) * (.16 + .84 * A) + (.018 * (f < -.35) - .018 * (f > .50)) * (.45 + .55 * A) + (M.R(26) - .5) * (.012 + .052 * A); pit = (bn(X + 3 * id_, V, 5, 3.2, M.seed + 27) > .66) & (d > 2.5) & (M.R(28) > .55); v -= .026 * pit * A
    nick = (d < 3.4) & (d > 0) & (bn(X, V, 9, 9, M.seed + 29) > .62); return (v - .030 * nick * A) * k
def 看(cx, cy, D):
    """哪里细：拱口一圈，补过、塌过的地方，几处墩角。别的地方 .1 到 .3。"""
    a = .04 + .20 * np.clip(bn(cx, cy, 170, 90, 5601) * 1.6, 0, 1)
    for x, y, rx, ry, k in 细处: a = np.maximum(a, k * np.clip(1.35 - np.hypot((cx - x) / rx, (cy - y) / ry), 0, 1))
    return np.clip(a, 0, 1)
#      x     y    半宽 半高 多细
细处 = [(8400, 915, 84, 50, .95), (8545, 1010, 110, 46, .50), (9238, 890, 80, 46, .85), (9738, 900, 80, 46, .85), (10250, 905, 76, 50, .85), (10764, 915, 80, 50, .85), (11330, 880, 70, 46, .85), (11640, 930, 84, 50, .95), (8716, 1040, 60, 60, .5)]
塌处 = [(8440, 902, 38, 25, 5701), (9226, 886, 40, 22, 5703), (10262, 896, 34, 28, 5705), (11330, 872, 40, 20, 5707), (11690, 922, 30, 20, 5709)]
砖处 = [(8386, 925, 48, 30, 5711, 1), (9750, 906, 30, 22, 5713, 1), (10752, 925, 66, 40, 5715, 1), (11636, 938, 40, 24, 5717, -1), (9262, 1262, 26, 22, 5719, 1)]
补法 = {5713: '泥', 5715: '石', 5717: '泥'}                  # 没写的是泥砖；石：拆别处的旧石头补的，大小深浅都和墙不一样
裂处 = [(9246, 214, 262, -.12, 2.4, 5751, 0, '短'), (9690, 40, 118, .9, 2.0, 5753, 0, '阶'), (10352, 66, 130, -.8, 2.0, 5755, 0, '阶'), (8694, 74, 128, .25, 2.6, 5761, 1, '草'), (10318, 340, 412, -.5, 2.0, 5765, 0, '阶'), (10712, 330, 392, -.8, 2.0, 5767, 0, '阶')]
水嘴 = [(9868, 120), (10772, 200), (11622, 90)]
def 椭(M, x, y, a, b, sd): return np.hypot((M.cx - x) / a, (M.cy - y) / b) + (M.R(sd % 40 + 31) - .5) * .30 < 1
def 缩影(z, m, n, dx=1):                                   # 凹进去的地方，上沿和左沿压下来的影子有几格宽
    s = np.zeros(z.shape, bool); o = m & ~z
    for k in range(1, n + 1): s |= np.roll(np.roll(o, k, 0), k // 2 * dx, 1)
    return s & z
def 碎芯(X, V, sd):
    """墙芯：大小碎石混着泥，没有层。"""
    M = 层砌.__new__(层砌); x, y = X + 1.5 * bn(X, V, 9, 9, sd), V + 1.5 * bn(X, V, 9, 9, sd + 1); G = 9.; i0, j0 = np.floor(x / G), np.floor(y / G * 1.25); D1 = np.full(X.shape, 99.); D2 = D1.copy(); I = np.zeros(X.shape); 
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): i, j = i0 + a, j0 + b; px, py = (i + .15 + .7 * cellrand(i, j, sd + 2)) * G, (j + .15 + .7 * cellrand(i, j, sd + 3)) * G / 1.25; d = np.hypot(x - px, (y - py) * 1.2) - 2.2 * cellrand(i, j, sd + 4); n = d < D1; D2 = np.where(n, D1, np.minimum(D2, d)); I = np.where(n, i * 7 + j * 131 + (x - px) * 0, I); D1 = np.where(n, d, D1); 
    e = D2 - D1; t = cellrand(np.floor(I) % 59, np.floor(I / 59), sd + 5); return e, t, (V * 0 + D1)
def 杂石(X, V, sd):
    """拿拆下来的小石头补的：一层高一层矮，块有长有短，比墙上的石头小一半。返回和 泥砖() 一样的四样。"""
    M = 层砌(sd, 780, [8, 10, 12, 14], (1.0, 2.4), n=40, split=0.)(X + 0., V + 1.5 * wave(X, 41, sd)); f = np.where(M.d <= 0, 0., 9.); return f, np.where(M.d <= 0, 0., np.where(M.R(51) > .5, 4, 3)), M.R(52), M.R(53) * .93
def 泥砖(X, V, sd, tilt=.03):
    v = V + tilt * X + 1.3 * wave(X, 37, sd); r = np.floor(v / 5.6); fy = v - r * 5.6; x = X + 6.5 * np.mod(r, 2) + 2.6 * cellrand(r, 1, sd); k = np.floor(x / 12.4); fx = x - k * 12.4; return fx, fy, cellrand(k, r, sd + 1), cellrand(k, r, sd + 2)
# ---------------------------------------------------------------- 整面墙
主 = 层砌(5501, 742, [13, 15, 17, 19, 21, 25], (1.25, 2.9)); 小 = 层砌(5521, 780, [9, 10, 11, 13], (1.1, 2.0), split=0.); 大 = 层砌(5525, 1340, [17, 21, 24], (1.4, 2.6), split=0.)
def 墙(B):
    X, Y = B.X, B.Y; xs = B.xs; st_ = at(ST, xs); st = np.round(st_); bed = ground(xs); D = Y - st[None]; h = hole(X, Y); f = foot(X, Y, bed); m = (D >= 0) & ((h > 0) | (f < 0)) & (Y < bed[None] + 6) & ((xs >= A0) & (xs <= A3))[None]
    V = Y - (st_ - 760)[None] * np.clip(1 - (D - 20) / 250, 0, 1) + 2.0 * bn(X, Y * .3, 120, 40, 5503); M = 主(X, V); cy = M.cy + (Y - V); cD = cy - st_[None]; A = 看(M.cx, cy, cD); A = np.where(cy > 1040, np.maximum(A, .20 + .16 * (M.R(35) > .45)), A); low = np.clip((cy - 830) / 400, 0, 1)
    # 大块：深浅按石头的中心取。上面让街压着沉一点，往下让河床映亮；再分三四大片
    q = bn(M.cx + .5 * cy, cy - .2 * M.cx, 190, 100, 5505) + .30 * bn(M.cx, cy, 55, 34, 5506); l = .334 + .098 * low + np.where(q > .28, .030, np.where(q < -.20, -.026, 0)); hc = hole(M.cx, cy); l = l + P_(.100 * np.exp(-np.maximum(hc, 0) / 40))
    # 桥墩往上顺出来的扶壁：角石一长一短咬着墙；左边接光，右边一条影子
    for k, (x, w) in enumerate(PIERS):
        hw = w / 2 - 4 + np.where(np.mod(M.i, 2) == 0, 4, -4) + 1.5 * (cellrand(M.i, k, 5511) - .5); u = X - x; z = (np.abs(u) < hw) & (D > 24); e = 1.5 * bn(X, Y, 9, 13, 5513 + k)
        r1, r2 = cellrand(M.i, k, 5621), cellrand(M.i, k, 5622); 亮宽 = np.where(cy > 1040, np.where(r1 < .3, 0, 3 + 8 * r1), 7); 暗宽 = np.where(cy > 1040, np.where(r2 < .25, 3, 6 + 17 * r2), 15)      # 往下的角石：受光那条、背光那条每层宽窄不一样，有的层没有，不然是一条竖带把石头都切开
        l = np.where(z, l + .012 + .036 * (u < -hw + 亮宽 + e) - .034 * (u > hw - 暗宽 + e), l); sh = (u >= hw) & (u < hw + 8 + np.clip((D - 24) * .3, 0, 9) + e) & (D > 24); l = np.where(sh, l - .036 * np.clip((D - 24) / 50, .3, 1), l); A = np.where(np.abs(np.abs(u) - hw) < 14, np.maximum(A, .45), A)
    l = l + 石光(M, X, V, A); gapk = M.d <= 0; soft_ = bn(X, V, 31, 15, 5515) > .45 - 1.5 * A; l = np.where(gapk, np.where(soft_, l - .022 - .070 * A, l - .012), l); l = l - (.012 + .020 * A) * ((M.d > 0) & (M.d < 1.) & soft_)
    hue = bn(M.cx, cy, 90, 60, 5516) + 1.3 * (M.R(33) - .5); pal = np.where(hue > .42, 1, np.where(hue < -.44, 2, 0))
    # 塌了的、补过的
    for x, y, a, b, sd in 塌处:
        if xs[0] - 90 < x < xs[-1] + 90:
            z = 椭(M, x, y, a, b, sd) & m; e, t, _ = 碎芯(X, V, sd); s = 缩影(z, m, 5); v = .318 + (t - .5) * .060 + .030 * np.clip((V - y + b) / (2 * b), 0, 1) + .022 * (np.roll(e, -1, 0) > e) * (e > 1.5) - .060 * (e < 1.3); v = np.where(s, .262 + .020 * (t > .5) * (e > 1.3), v); l = np.where(z, v, l); pal = np.where(z, 1, pal); ed = m & ~z & np.roll(z, -1, 0); l = np.where(m & ~z & np.roll(z, 1, 0) & (bn(X, 0 * Y, 13, 9, sd + 9) > -.1), l + .060, l); l = np.where(m & ~z & np.roll(z, -1, 1), l - .03, l)
    for x, y, a, b, sd, flip in 砖处:
        if xs[0] - 90 < x < xs[-1] + 90:
            z = 椭(M, x, y, a, b, sd) & m & ~np.any([椭(M, *c) for c in 塌处], 0); fx, fy, t, t2 = 泥砖(X, V, sd) if 补法.get(sd) != '石' else 杂石(X, V, sd); s = 缩影(z, m, 2); jt = (fx < 1.1) | (fy < 1.1); v = .398 + (t - .5) * .066 + .026 * (fy < 2.2) * ~jt - .024 * (fy > 4.6) - .058 * jt; out = t2 > .94; v = np.where(out & ~jt, .285 + .05 * (fy > 4.4), v); sm = bn(X, V, 27, 15, sd + 5) > (.38 if sd not in 补法 else -.62 if 补法[sd] == '泥' else 9); v = np.where(sm, (.415 if sd not in 补法 else .372) - .03 * (bn(X, V, 9, 5, sd + 6) > .4), v); v = np.where(s, v - .055, v); l = np.where(z, v, l); pal = np.where(z, np.where(sm, 4 if sd not in 补法 else 0, 3 if 补法.get(sd) != '石' else 1), pal)
    # 墩脚：宽出去一圈的大石头，上沿磨圆了接着光
    F = (f < 0) & m; M3 = 大(X, Y); v = .392 + 石光(M3, X, Y, np.full(X.shape, .6)) - .05 * np.clip((Y - bed[None] + 10) / 12, 0, 1); v = np.where(M3.d <= 0, v - .07, v); up = F & ~(np.roll(F, 1, 0) & np.roll(F, 2, 0)); v = np.where(up, .56 - .06 * (bn(X, 0 * Y, 13, 9, 5605) > .2), v); l = np.where(F, v, l); l = np.where(m & ~F & np.roll(F, -2, 0) & (Y > 1355) & (Y < 1370), l - .04, l); pal = np.where(F, np.where(M3.R(33) > .6, 1, 0), pal)
    # 从前涨过水：墩子上一道一道淡淡的水印
    for y, a in ((1218, .016), (1262, .014), (1312, .020)): z = Y - y - 2.5 * wave(X, 60, y); l = l + a * ((z > 0) & (z < 17 + 5 * bn(X, 0 * Y, 30, 9, y + 1))) * (h > 5) * ~F
    # 街沿底下挑出来一层压顶石，影子落在墙上
    cap = 层砌_帽(X, D); l = np.where(cap[0], cap[1], l); pal = np.where(cap[0], 0, pal); low_ = cap[2]; s1 = (D >= low_) & (D < low_ + 7 + 2 * wave(X, 26, 5531)); s2 = (D >= low_) & (D < low_ + 17 + 5 * wave(X, 60, 5532) + 2 * wave(X, 17, 5533)); l = l - .040 * s1 - .034 * s2
    # 第五个拱从前大得多，塌了以后拿小石头填小的：老拱圈还留在墙里，填的那块颜色浅、石头小
    if xs[0] < 10800 and xs[-1] > 10200:
        o5 = Q.old5(X, Y); F5 = (o5 < 0) & (h > 0) & m; 直 = Y > Q.OLD5['t'] + Q.OLD5['r'] - 14      # 拱脚往下，老墩和填的墙咬着：一层层大石头有长有短伸进碎石里
        伸 = lambda i, k: np.where(cellrand(i, k, 5611) > .80, 54, np.where(cellrand(i, k, 5611) < .26, -13, 2 + 26 * cellrand(i, k, 5612)))
        边 = np.where(X < Q.OLD5['c'], 0, 7); 咬 = np.abs(M.cx - Q.OLD5['c']) - Q.OLD5['r'] < -伸(M.i, 边) - 9 * wave(cy + 40 * 边, 150, 5613); F5 = np.where(直, 咬 & (h > 0) & m, F5); o5 = np.where(直 & F5, np.minimum(o5, -1), np.where(直, np.maximum(o5, 1), o5))
        M2 = 小(X, Y + 2.5 * bn(X, Y, 70, 30, 5601)); A2 = np.maximum(.10 + np.where(直, .22, .55) * np.exp(np.minimum(o5, 0) / 22), .55 * (bn(M2.cx, M2.cy, 110, 70, 5607) > .42)); v = P_(.372 + .045 * low + .060 * np.exp(-np.maximum(hole(M2.cx, M2.cy), 0) / 34)) + np.where(bn(M2.cx, M2.cy, 90, 60, 5603) > .25, .020, np.where(bn(M2.cx, M2.cy, 90, 60, 5603) < -.3, -.020, 0)) + 石光(M2, X, Y, A2); v = np.where(M2.d <= 0, v - .024 - .055 * A2, v); s = (o5 > -5 - 2 * bn(X, Y, 17, 17, 1718)) & F5 & ~直; v = v - .055 * s
        夹 = F5 & 直; 老 = m & ~F5; 旁 = lambda n: 夹 & np.any([np.roll(老, a, b) for a in range(1, n + 1) for b in (0, 1)], 0); v = np.where(旁(2) & (bn(X, Y, 15, 11, 5615) > -.45), v - .050, v)
        灰 = 夹 & np.any([np.roll(老, (a, b), (0, 1)) for a in (-3, 0, 4) for b in (-4, 0, 5)], 0) & (bn(X, Y, 19, 15, 5617) + .3 * bn(X, Y, 5, 4, 5619) > .40); v = np.where(灰, .440 - .035 * (bn(X, Y, 7, 5, 5618) > .25) - .03 * ~np.roll(灰, -1, 0), v); l = np.where(F5, v, l); pal = np.where(F5, np.where(灰, 2, np.where(M2.R(33) > .7, 1, np.where(M2.R(33) < .4, 2, 0))), pal)
        t5 = Y - Q.fill5(X); z = F5 & (t5 < 5) & (t5 >= -1); l = np.where(z, np.where(t5 < 1.2, .66, np.where(t5 < 2.6, .54, .45)), l)
        l, pal = 拱(X, Y, np.where(F5, 0, np.where(o5 > 0, o5, 99)), l, pal, low, (OLD5_,), .10)
    # 拱圈
    l, pal = 拱(X, Y, h, l, pal, low)
    B.a[...] = 0; l = np.maximum(l, .262)
    for k, p in enumerate((STONE, ROSE, OCHRE, BRICK, ADOBE)): L(B, m & (pal == k), l, p, int(k < 3))
    街沿(B, m, D); B.a[..., 3] = np.where(m, 255, 0); 长物(B, m, h, D); return m
def 层砌_帽(X, D):
    """压顶石：一层厚石板挑在墙外，每块长短、厚薄、挑出来多少都不一样，掉了两三块。"""
    r = np.random.default_rng(5541); J = np.cumsum(np.r_[8060, r.uniform(17, 44, 140)]); j = np.clip(np.searchsorted(J, X.ravel(), 'right') - 1, 0, 139).reshape(X.shape); f, g = X - J[j], J[j + 1] - X; T = lambda n: cellrand(j, 3, 5542 + n); top = 14.; bot = 23 + np.round(3.4 * T(0)) + .8 * wave(X, 7, 5547); gone = T(1) > .93; bot = np.where(gone, 15, bot); z = (D >= top - 3) & (D < bot) & ~gone; e = .7 * bn(X, D, 7, 5, 5548)
    l = .405 + (T(2) - .5) * .040 + .050 * (D < top + 3.4 + e) - .030 * (D > bot - 3 + e) + .024 * (f < 2.2 + e) - .032 * (g < 2 + e) - .105 * (f < .9) - .020 * (bn(X + 50 * T(3), D, 15, 5, 5549) > .45); rnd = (np.minimum(f, g) < 2.2) & (D > bot - 2); return z & ~rnd, l, np.where(rnd, bot - 2, bot)
def 街沿(B, m, D):
    """街面：一块块铺石的侧面。朝天的一线最亮，正面让天光照着，底边磨圆了收进影子里。亮在哪照旧（棚子、房子后头暗一档）。"""
    X, Y = B.X, B.Y; xs = B.xs; r = np.random.default_rng(5551); J = np.cumsum(np.r_[8064, r.uniform(20, 58, 110)]); D = np.where(D >= 0, np.maximum(Y - at(ST, xs)[None] + .5, 0), D); sl = X + .10 * D; j = np.clip(np.searchsorted(J, sl.ravel(), 'right') - 1, 0, 109).reshape(X.shape); f, g = sl - J[j], J[j + 1] - sl; T = lambda n: cellrand(j, 5, 5552 + n)
    lip = 11.5 + 3.2 * T(0) + .8 * wave(X, 9, 5557); sh = np.zeros(X.shape); XD = X - .9 * np.maximum(D, 0); rm = np.array([any(a['left'] - 2 <= x <= a['right'] + 2 for a in Q.J['rooms'] if a['floor'] < 800) for x in xs])[None]
    for a, b in Q.SHADE: sh = np.maximum(sh, np.minimum(XD - a, b - XD) + 3 * bn(X, D * 3, 17, 9, 748) > 0)
    e = .8 * bn(X, D * 2, 9, 7, 5558); top = np.where(sh > .5, np.where(rm, .76, .85), .92); face_ = np.where(sh > .5, .53, .62) + (T(1) - .5) * .05; q = np.where(D < 1, top, np.where(D < 2.4 + e, top - .10, np.where(D < 5 + e + 1.5 * T(2), face_ + .05, face_ - .006 * (D - 5)))); q = q - .06 * (D > lip - 3 + e) - .07 * (D > lip - 1.4); q = q - .030 * ((bn(X + 40 * T(3), D * 2, 17, 7, 5559) > .4) & (D > 3)); chip_ = (np.minimum(f, g) < 3.5 * T(4)) & (D < 3.2 * T(4)) & (D >= 1); q = np.where(chip_, face_ - .06, q); q = np.where((f < 1.) & (D >= 1), .36, q); q = np.where((g < 1.4) & (D >= 1.5), q - .05, q); z = (D >= 0) & (D < lip); L(B, m & z, q, STONE, 0)
    u = m & (D >= lip) & (D < lip + 2.2); L(B, u, .292, STONE, 0)
OLD5_ = dict(c=Q.OLD5['c'], r=Q.OLD5['r'], t=Q.OLD5['t'], old=1)
def 拱(X, Y, h, l, pal, low, 哪些=None, 缺=0.):
    """拱圈：楔形的大石头，长的短的错开咬进墙里，有顶心石；每块自己有亮边暗边。里头退进去的那圈是拱肚子，让河床映得最亮，石缝接着走。"""
    for k, a in enumerate(哪些 or ARCH):
        if a['c'] + a['r'] + 60 < X[0, 0] or a['c'] - a['r'] - 60 > X[0, -1]: continue
        cy = a['t'] + a['r']; th = np.arctan2(X - a['c'], cy - Y); n = int(np.pi * a['r'] / 21) | 1; r = np.random.default_rng(5561 + k); e = np.linspace(0, 1, n + 1); e[1:-1] += r.uniform(-.24, .24, n - 1) / n; g = th / np.pi + .5 + .0016 * bn(X, Y, 11, 11, 5570 + k); s = np.clip(np.searchsorted(e, g.ravel(), 'right') - 1, 0, n - 1).reshape(X.shape); T = lambda q: cellrand(s, k, 5575 + q); R = np.where(np.mod(s, 2) == 0, 24, 18.5) + 3.5 * T(0) + 7 * (s == n // 2) + .8 * bn(X, Y, 7, 7, 5580); rad = a['r'] + h; f, w = (g - e[s]) * np.pi * rad, (e[s + 1] - g) * np.pi * rad
        if 哪些: k = 5
        z = (Y < cy + 3) & (T(6) >= 缺) & (h > 0) & (np.abs(np.hypot(X - a['c'], Y - cy) - a['r'] - h) < 6); ring = z & (h < R); ex = z & (h >= R) & (h < R + 1.6); l = np.where(ex, l - .055, l); wb = .7 * bn(X, Y, 7, 7, 5581); bel = (h < 7.5 + wb) & (not 哪些)
        v = .418 + .030 * low + (T(1) - .5) * .060 + .034 * (h > R - 2.4 + wb) * (th < .9) - .022 * (h > R - 2.4 + wb) * (th >= .9) + .028 * (f < 2.2 + wb) - .032 * (w < 2.2 + wb) - .022 * (bn(X + 60 * T(2), Y + 40 * T(3), 13, 11, 5582) > .30) + .016 * (bn(X + 60 * T(2), Y, 17, 9, 5583) > .45); v = np.where(bel, .520 + .030 * low + (T(1) - .5) * .040 - .035 * (w < 1.8 + wb), v); v = v - .060 * (~bel & (h < 10 + wb) & (not 哪些)); v = np.where(f < 1.0 + .5 * T(4), v - np.where(bel, .10, .115), v); l = np.where(ring, v, l); hu = T(5); pal = np.where(ring, np.where(hu > .72, 1, np.where(hu < .30, 2, 0)), pal)
    return l, pal
# ---------------------------------------------------------------- 贴着桥往下走的石台阶、台阶外头的矮帮、底下的崖
坡 = {1: (SL, 62, 801), -1: (SR, 47, 1801)}
def 级(P, n, seed):                                      # 和 渠形.stair 一样地分级：每级从哪到哪、多高
    a, b = P[0][0], P[-1][0]; e = np.linspace(a, b, n + 1); r = np.random.default_rng(seed); e[1:-1] += r.uniform(-.26, .26, n - 1) * abs(b - a) / n; return e, np.round(at(P, (e[:-1] + e[1:]) / 2))
def 小石(X, Y, sd):                                     # 塞进缺口的碎石：大小不一的小块，返回 (第几块, 是不是缝, 深浅)
    gx, gy = np.floor(X / 6.), np.floor(Y / 5.); d1 = np.full(X.shape, 99.); d2 = d1.copy(); k = np.zeros(X.shape)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): a, b = gx + i, gy + j; r = np.hypot((X - (a + .15 + .7 * cellrand(a, b, sd)) * 6), (Y - (b + .15 + .7 * cellrand(a, b, sd + 1)) * 5) * 1.2); n = r < d1; d2 = np.where(n, d1, np.minimum(d2, r)); k = np.where(n, cellrand(a, b, sd + 2), k); d1 = np.where(n, r, d1)
    return k, d2 - d1 < 1.1, k
def 台阶(B, W, fl):
    """每级是一整块石头：踏面一线亮，中段让脚磨凹了，前沿往外探一点、压着影子；立面两三档。外头一道矮帮，一截一截的石头，有厚度。W 是后头那面桥墙。"""
    P, n, seed = 坡[fl]; X, Y = B.X, B.Y; xs = B.xs; e, top = 级(P, n, seed); g = at(P, xs)[None]; inx = (X >= P[0][0]) & (X < P[-1][0]); r = np.random.default_rng(seed + 5600)
    for k in (range(n) if fl > 0 else range(n - 1, -1, -1)):      # 从上往下叠，低的那级压在前头
        a, b, t = e[k], e[k + 1], top[k]
        if b < xs[0] - 30 or a > xs[-1] + 30: continue
        a_, b_ = (a - 18, b + 1.2) if fl > 0 else (a - 1.2, b + 18); u = (X - a) if fl > 0 else (b - X); w_ = b - a; z = (X >= a_) & (X < b_) & (Y >= t) & (Y < g + 22) & inx; d = Y - t; wear = (np.abs(u - w_ * .5) < w_ * r.uniform(.24, .36)) & (r.random() < .75); q0 = r.uniform(-.026, .026); nose = u > w_ - 1.2; z &= ~(nose & (d >= 4)) & ~(nose & (d < 1) & (r.random() < .6))
        l = np.where(d < 1, np.where(wear, .60, .72), np.where(d < 2, np.where(wear, .66, .55), np.where(d < 4, .480, .430))) + q0; l = l - .045 * (d == 4) - .030 * ((u > w_ - 2.6) & (d >= 2)) - .016 * ((bn(X, Y, 9, 6, seed + k) > .25) & (d >= 3)); l = np.where((np.abs(u + 1 + 6 * r.random()) < .6) & (d >= 2), l - .07, l)
        s_ = inx & ~z & (u > w_ - 1) & (u < w_ + 4) & (d >= 1) & (Y < g + 9) & (B.a[..., 3] > 0); dim(B, s_, .040); L(B, z, l, STONE, 0)
    # 矮帮：压着台阶外头，一块块凿方的石头跟着坡码，缝和坡垂直；每块长短、厚薄、错多少都不一样
    an = math.atan2(P[-1][1] - P[0][1], P[-1][0] - P[0][0]); ca, sa = math.cos(an), math.sin(an); S_ = X * ca + Y * sa; s0 = P[0][0] * ca + P[0][1] * sa - 12; J = np.cumsum(np.r_[s0, r.choice([9, 15, 25, 43], 60, p=[.26, .30, .26, .18]) + r.uniform(-2, 2, 60)]); j = np.clip(np.searchsorted(J, S_.ravel(), 'right') - 1, 0, 59).reshape(X.shape); f, h_ = S_ - J[j], J[j + 1] - S_; T = lambda q: cellrand(j, 7, seed + 5610 + q); wb = .8 * bn(X, Y, 7, 7, seed + 5616); dv = (Y - g) * abs(ca) - 11 - 3.4 * (T(0) - .5) - (T(1) - .5) * .11 * (S_ - (J[j] + J[j + 1]) / 2) + .5 * wb; th = 10 + 5 * T(2); mn = np.minimum(f, h_); rd = (mn + np.minimum(dv, th - dv) < .8 + 1.5 * T(7)); gone = (T(3) > .90) & (np.abs(S_ - J[0] - 40) > 45); z = inx & (dv >= 0) & (dv < th) & ~gone & ~rd & (f > .5 + .5 * T(9))
    lf, rt = (f, h_) if fl > 0 else (h_, f); l = .432 + (T(4) - .5) * .060 + .100 * (dv < 1.3) + .030 * ((dv >= 1.3) & (dv < 2.8 + wb)) - .034 * (dv > th - 2.6 + wb) + .022 * (lf < 2 + wb) - .028 * (rt < 2 + wb); pf = (S_ - J[j]) / np.maximum(J[j + 1] - J[j], 1) * (T(8) - .5) * 2 + dv / 13 - .6 + .5 * bn(X, Y, 11, 9, seed + 5617); l = l + .016 * (pf < -.25) - .018 * (pf > .35); hu = T(6); back = inx & (dv >= 0) & (dv < th) & ~z & (B.a[..., 3] > 0); 碎_, 边_, t_ = 小石(X, Y, seed + 5630); L(B, back, np.where(gone & ~边_, .37 + .07 * (t_ - .5), .285 + .02 * (bn(X, Y, 5, 4, seed + 5620) > .2)), STONE, 0)
    sh = inx & (dv >= th) & (dv < th + 4 + 2.5 * wave(X, 17, seed + 5618)) & (B.a[..., 3] > 0); dim(B, sh, .055); dim(B, inx & (dv >= th + 4) & (dv < th + 9 + 4 * wave(X, 29, seed + 5619)) & (B.a[..., 3] > 0), .025)
    for p, q in ((STONE, (hu >= .3) & (hu < .75)), (ROSE, hu >= .75), (OCHRE, hu < .3)): L(B, z & q, l, p, 0)
#      崖：大石面。肩朝天、光朝左、暗朝右；坐标是集市的
#      每条脊：左边、脊线、右边（都是在 y 中间那一行的位置），往哪边斜，上下到哪。脊线左边迎光、右边背光，中间隔一档半明
脊 = {1: ((5690, 5800, 5920, .6, 905, 1050), (5960, 6120, 6260, -.6, 885, 1040), (6330, 6460, 6600, .55, 925, 1070), (6640, 6790, 6930, -.65, 885, 1050), (6960, 7110, 7230, .6, 900, 1060), (7290, 7400, 7490, .55, 918, 1040), (7560, 7730, 7880, -.75, 960, 1130), (7900, 8085, 8230, -.62, 872, 1075), (8060, 8215, 8390, .70, 1050, 1215), (8300, 8455, 8620, .55, 1185, 1340)),
     -1: ((11380, 11510, 11640, .55, 1200, 1340), (11560, 11705, 11850, -.60, 1040, 1225), (11760, 11905, 12030, .62, 872, 1060), (11960, 12130, 12270, -.70, 915, 1125), (12250, 12420, 12580, .55, 1000, 1140))}
def 大面(X, Y, o, w, d, fl):
    """一条条斜着往下走的脊。每一层土自己伸缩，所以明暗的分界是一段一段错开的。"""
    v = np.zeros(X.shape); yq = Y + d; pp = X - 1.15 * o - w - 13 * bn(X, yq, 70, 24, 5681)
    for a, m, b, k, y0, y1 in 脊[fl]:
        p = pp - k * (yq - (y0 + y1) / 2); t = (yq - y0) / (y1 - y0); 收 = 46 * np.clip(1 - 4 * t, 0, 1) + 60 * np.clip(4 * t - 3, 0, 1); 半 = 13 + 9 * bn(X, yq, 90, 30, 5683 + int(a)) + .5 * o; q = (t > 0) & (t < 1) & (p > a + 收) & (p < b - 收)
        v = np.where(q, np.where(p < m - 半, .044, np.where(p < m + 半, .016, -.030)), v)
    return v
def 崖面(B, fl):
    """台阶底下、岸底下露出来的岩：陶瓦镇新崖那种大石面加很淡的岩层。和岸上的土咬着接：岩在下，土顺着缝往下漏。"""
    X, Y = B.X, B.Y; xs = B.xs; g = ground(xs)[None]; lo, hi = (7200, A1) if fl > 0 else (A2, 12800); import 土层; o_, w_, d_ = 土层.错(X - (7900 if fl > 0 else 7900), Y - 780, 6150); far_ = np.clip((X - 7820 + 9 * bn(X, Y, 30, 12, 5664)) / 200, 0, 1) if fl > 0 else np.clip((12220 - X + 9 * bn(X, Y, 30, 12, 5664)) / 200, 0, 1); q = 26 + 40 * (1 - far_) + 9 * wave(X, 60, 5651) + 5 * wave(X, 21, 5652) + 2.5 * wave(X, 8, 5653); ins = (X >= A0) & (X < A3); q = np.where(ins, 12, q); low_ = np.minimum.accumulate((Y > g + q)[::-1], 0)[::-1]; m = (B.a[..., 3] > 0) & (X >= lo) & (X < hi) & (low_ | ~ins & (Y > g + 40 + 3 * wave(X, 17, 5658)) & (KG.rgb2lab(B.a[..., :3])[..., 0] < .335) & (Y < g + 130))
    n_ = 2.5 * bn(X, Y, 13, 9, 5659) + 1.5 * bn(X, Y, 5, 5, 5660); 窖 = (np.abs(X - 12554) < 172 + n_) & (Y > 936 + n_) & (Y < 1036 + .6 * n_) | (np.abs(X - 12550) < 15) & (Y < 1000); m &= ~窖;       # 菜窖和它的竖井不能盖掉。西头接 磨土.赶土()，同一套土，不用再掺
    if not m.any(): return
    keep = B.a.copy(); d = Y - g; xa = X - fl * (4 * o_ + 34 * bn(X, Y, 90, 40, 5657)); away = np.clip((7840 - xa if fl > 0 else xa - 12200) / 560, 0, 1); base = .378 - .034 * np.clip((d - 60) / 260, 0, 1) - (.106 if fl > 0 else .060) * away - .03 * np.exp(-np.maximum(d - q, 0) / 7.); 崖石.rocks(B, m, base + 大面(X, Y, o_, w_, d_, fl) * (1 - .15 * away) + (lambda t: np.where(t < 0, .55 * t, -.35 * t))(土层.层(X - 7900, Y - 780, 6150)[0]), (), .9, .040, 土='桥'); lab = KG.rgb2lab(B.a[m][:, :3]); a_ = away[m]
    k_ = .42; k_ = k_ + .35 * a_; lab[:, 1] += (.044 + .008 * a_ - lab[:, 1]) * k_; lab[:, 2] += (.040 - (.011 if fl > 0 else -.004) * a_ - lab[:, 2]) * k_; lab[:, 0] = np.maximum(P_(lab[:, 0]), .22); B.a[m, :3] = KG.lab2rgb(lab)
    平 = lambda x, y: 土层.檐(x - 7900, y - 780, 6150) + 780
    c = 平(11842, 1006); P = ((11812, c + 3), (11838, c + 2), (11846, c + 15), (11880, c + 19))      # 顺着一层硬土走，拐下去一小截，再顺着走
    if 在(B, 11804, c, 11890, c + 20): 崖石.裂(B, m, P, 1.8, 5667, 0)
    土层.草根(B, m, [t for t in ((7862, 962, 6, 5691), (8016, 1012, 7, 5692), (8262, 1168, 6, 5693), (11888, 958, 7, 5694), (12098, 990, 6, 5695), (11664, 1130, 6, 5697)) if 在(B, t[0] - 16, t[1] - 45, t[0] + 16, t[1] + 45)], 平)
    if 在(B, 11880, 1110, 12070, 1230): 旧台(B, m)
    [土层.凿痕(B, m, *a) for a in ((7968, 946, 40, 22, 8, 5701), (12034, 1030, 44, 24, 9, 5702)) if 在(B, a[0] - 40, a[1] - 30, a[0] + 40, a[1] + 30)]
    e = m & ~np.roll(m, 1, 0) & ~ins; 崖石.调(B, e & (bn(X, Y, 13, 9, 5671) > -.2), .045); up = (keep[..., 3] > 0) & ~m & np.roll(m, -3, 0) & ~ins & (Y > g + 14); dim(B, up, .035)
    dim(B, m & np.roll(窖, 3, 0) & (Y > 1000), .03); dn = m & (Y > g + 330); return dn
def 旧台(B, m):
    """东岸土里露出来的老桥台：上一座桥剩的三皮大石头，往东歪，左头塌了散在下面，下半截还埋着。"""
    X, Y = B.X, B.Y; k0 = B.a.copy(); r = np.random.default_rng(5720); sl = .07; q0 = np.zeros(X.shape, bool)
    hood = m & (np.abs(X - 11986 - 4 * wave(Y, 19, 5721)) < 84 + 8 * bn(X, Y, 21, 9, 5722)) & (Y > 1128 + sl * (X - 11986) + 5 * wave(X, 23, 5723)) & (Y < 1196 + sl * (X - 11986)); 崖石.调(B, hood, -.055)      # 石头外头的土塌进去一圈，黑的
    for row, (x, xe, y, h) in enumerate(((11924, 12060, 1190, 19), (11946, 12056, 1171, 17), (11990, 12048, 1154, 15))):
        while x < xe:
            w = r.choice([17, 25, 34]) + r.uniform(-2, 2); cx = x + w / 2; 在里 = B.xs[0] + 44 < cx < B.xs[-1] - 44; k_, l_, p_ = r.uniform(-1, 1), .355 + r.uniform(-.018, .018), STONE if r.random() < .75 else ROSE; h_ = h + r.uniform(-1, 2); x += w
            if 在里: 崖石.块(B, m, cx, y + sl * (cx - 11986) + k_, w + 1.5, h_, 5730 + int(x), l_ - .022, .50, p_, 1, 0, .86)
    for x, y, w, h, sd, f in ((11906, 1204, 22, 14, 5741, 1), (11930, 1210, 15, 9, 5742, -1), (11892, 1211, 11, 7, 5743, 1)) * bool(B.xs[0] < 11880 and B.xs[-1] > 12040): 崖石.块(B, m, x, y, w, h, sd, .345, .62, STONE, f, 0, .5)
    e = 1177 + sl * (X - 11986) + 7 * bn(X, Y, 33, 9, 5744) + 2 * wave(X, 7, 5745); e = np.where(X < 11941, 1215, e); 埋_ = (Y > e) & m; B.a[埋_] = k0[埋_]; t = m & ~埋_ & np.roll(埋_, -2, 0) & (np.abs(X - 11990) < 66); 崖石.调(B, t, -.03)
def 桥头(B, fl):
    """岸和桥接上的地方：桥头几块垫脚石伸进土里，路上的沙漫过来盖住桥头头两块铺石，越往里越薄。"""
    X, Y = B.X, B.Y; x0 = A0 if fl > 0 else A3; ok = B.a[..., 3] > 0; u = (X - x0) * fl; st = np.where(u >= 0, at(ST, B.xs)[None], ground(B.xs)[None]); D = Y - np.round(st)
    for dx, y, w, h, sd, f in ((-33, 37, 26, 13, 5701, 1), (-13, 40, 24, 16, 5703, -1), (-23, 25, 25, 13, 5705, 1), (-2, 27, 22, 14, 5707, 1), (-10, 15, 20, 11, 5709, -1)): 崖石.块(B, ok & (D > 5), x0 + fl * dx, 855 + y, w, h, sd, .372 + .03 * (sd % 4 == 1), .42, (STONE, ROSE)[sd % 4 == 3], f * fl, 0, .62)
    n = 1.6 * bn(X, Y, 11, 9, 5711) + 1.2 * bn(X, Y, 29, 9, 5712); t = np.interp(u, [-60, -34, -12, 4, 22, 44, 58], [0, 9, 12, 9, 5.5, 2.5, 0]) + n * (u > -50); z = ok & (D >= np.where(u < -34, 1 + (-34 - u) * .16, 0)) & (D < t) & (u > -60) & (u < 58); q = np.where(D < 1, .92, np.where(D < 2.4, .84, np.where(D < 5 + n, .745, .66))) - .05 * (D > t - 1.6) + .02 * (bn(X, Y * 2, 17, 6, 5713) > .3); L(B, z, q, STONE, 1); dim(B, ok & (D >= t) & (D < t + 2.4) & (u > -10) & (u < 50), .05)
毯处 = [(8338, 15, 47, 5781, 0), (9560, 12, 38, 5783, 1), (10566, 16, 44, 5785, 2), (11172, 13, 40, 5787, 0)]
毯色 = (KG.ramp([(.20, .050, 18), (.32, .072, 25), (.44, .080, 32), (.56, .076, 40), (.70, .066, 48), (.88, .046, 70)], 24), KG.ramp([(.20, .036, 40), (.32, .050, 52), (.44, .060, 62), (.56, .062, 70), (.70, .060, 76), (.88, .046, 84)], 24), KG.ramp([(.20, .044, 350), (.32, .054, 0), (.44, .058, 12), (.56, .058, 26), (.70, .056, 44), (.88, .044, 70)], 24))
def 毯(B, m, x, hw, n, sd, k):
    """搭在街沿上晒的旧毯子：上头压在铺石上让太阳照着，过了边就垂下来，褶子越往下越开，底下的穗子有长有短，影子落在墙上。"""
    y0 = float(at(ST, np.array([float(x)]))[0]); W, c = win(B, m, x - hw - 14, y0 - 6, x + hw + 18, y0 + n + 14); X, Y = W.X, W.Y; D = Y - at(ST, W.xs)[None]; d = Y - (y0 + (at(ST, W.xs)[None] - y0) * np.clip(1 - D / 40, .35, 1)); r = np.random.default_rng(sd); u = (X - x - 1.5 * wave(Y, 23, sd) - .03 * d * r.choice([-1, 1])) / (hw + .035 * d + .8 * wave(Y, 11, sd + 1)); v = d / n; bot = 1 + .05 * wave(X, 13, sd + 2) - .06 * u; z = c & (np.abs(u) < 1) & (D >= 0) & (v < bot)
    f = np.sin((u * 1.35 + .22 * wave(X, 9, sd + 3) + .5 * wave(d, 40, sd + 4) * .4) * np.pi * 1.5 + sd); amp = np.clip((D - 9) / 14, 0, 1); l = .435 + .045 * low_v(v) + amp * np.where(f > .45, .050, np.where(f < -.35, -.058, 0)) - .05 * (u > .86) + .035 * (u < -.88)
    l = np.where(D < 1, .90, np.where(D < 3, .74, np.where(D < 9, .60, np.where(D < 13, .50, l)))); b = np.zeros(X.shape)      # 织的横带：宽窄不等，褪了色
    for a, w, t in ((.16, .035, .10), (.24, .10, -.045), (.40, .02, .09), (.70, .13, .085), (.77, .03, -.05), (.88, .025, .09)): b = np.where(np.abs(v + .012 * f * amp - a) < w / 2, t, b)
    l = l + b * 1.25 * (.55 + .45 * (bn(X, Y, 9, 7, sd + 5) > -.2)) - .03 * (bn(X, Y, 13, 9, sd + 6) > .5); hole_ = np.zeros(z.shape, bool)
    s = np.zeros(z.shape, bool)
    for q in range(1, 6): s |= np.roll(np.roll(z & (D > 12), q, 1), q // 2 + 1, 0)
    dim(W, s & ~z & c & (D > 13), .055); L(W, z & ~hole_, l, 毯色[k], 1); dim(W, z & hole_, .05); tu = np.floor((X - x + 60) / 3); fr = c & (np.abs(u) < .96) & (v >= bot) & (d < n * bot + 2.5 + 3.5 * cellrand(tu, 1, sd + 8)) & (np.mod(X - x + 60, 3) < 2) & (cellrand(tu, 2, sd + 9) > .15); L(W, fr, .52 - .07 * (np.mod(X - x + 60, 3) >= 1), 毯色[1], 0)
def low_v(v): return np.clip(v, 0, 1)
草处 = [(8446, 915, 10, 5731, 14), (8706, 912, 8, 5733, 11), (8262, 858, 8, 5732, 12), (10316, 1106, 8, 5735, 12), (10702, 1236, 7, 5736, 9)]
水处 = [(8262, 852, 12, 78, 5741)]
def 长物(B, m, h, D):
    import 集细; X, Y = B.X, B.Y; ok = m & (h > 9) & (D > 20); on = lambda x: B.xs[0] - 60 < x < B.xs[-1] + 60
    st = lambda x: float(at(ST, np.array([float(x)]))[0])
    for x, d0, d1, s, w, sd, n, 样 in 裂处:                  # 短：裂三四块石头就停；阶：顺着石缝一级级错下去；草：缝里塞过泥，又长出草
        y = st(x); xe = x + s * (d1 - d0)
        if not 在(B, min(x, xe) - 12, y + d0, max(x, xe) + 12, y + d1): continue
        if 样 == '阶':
            r = np.random.default_rng(sd); P = [(x, y + d0)]; a, b = x, y + d0
            while b < y + d1: b += r.uniform(12, 18); P.append((a + r.uniform(-1.5, 1.5), b)); a += np.sign(s) * r.uniform(10, 22); P.append((a, b + r.uniform(-1, 2)))
        else: P = [(x + s * d + 5 * wave(d, 37, sd), y + d0 + d) for d in np.linspace(0, d1 - d0, 4)]
        崖石.裂(B, ok, tuple((float(p), float(q)) for p, q in P), w, sd, n)
        if 样 == '草':
            X_, Y_ = float(P[2][0]), float(P[2][1]); q = ok & (np.hypot((X - X_ - 1) / 6.5, (Y - Y_) / 11) + .35 * bn(X, Y, 7, 7, sd + 3) < 1); L(B, q, .40 - .03 * (bn(X, Y, 9, 5, sd + 4) > .3), ADOBE, 1); dim(B, ok & np.roll(q, 1, 0) & ~q, .04)
    for x, n in 水嘴:
        y = st(x)
        if 在(B, x - 12, y + 20, x + 12, y + 40): 集细.渗水(B, ok, x, y + 34, 9, n, 5771 + x % 7); dim(B, ok & (np.abs(X - x - 1) < 7) & (np.abs(Y - y - 34) < 4), .06); [L(B, m & (np.abs(X - x - .4 * wave(Y, 5, x)) < w - .5 * (Y > y + b - 2)) & (Y >= y + a) & (Y < y + b), v, STONE, 0) for w, a, b, v in ((6.5, 26, 28, .54), (6.5, 28, 32, .43), (5, 32, 35, .37), (2.5, 35, 37, .30))]
    for a in 水处: 在(B, a[0] - 9, a[1] - 3, a[0] + 9, a[1] + 12) and 集细.渗水(B, ok, *a)
    for a in 草处: 在(B, a[0] - 9, a[1] - 3, a[0] + 9, a[1] + 12) and 集细.垂草(B, ok, *a)
    集细.桥细(B, m, h, D)
    for a in 毯处: 在(B, a[0] - a[1], st(a[0]) - 4, a[0] + a[1], st(a[0]) + a[2]) and 毯(B, m, *a)
def 坡面(B, W):                                          # W：只有桥墙的那张
    for fl, a, b in ((1, 7800, A1), (-1, A2, 12240)):
        if B.xs[-1] >= a and B.xs[0] < b: 崖面(B, fl)
    for fl, a, b in ((1, A0, A1), (-1, A2, A3)):
        if B.xs[-1] >= a and B.xs[0] < b: 台阶(B, W, fl)
    for fl, x in ((1, A0), (-1, A3)):
        if B.xs[0] - 80 < x < B.xs[-1] + 80: 桥头(B, fl)
def 合(A):                                              # 墙、地、坡，和 集桥.go 里一样的次序
    C = Board(A.x0, A.y0, A.w, A.h); Q.land(C); m = C.a[..., 3] > 0; W = A.a.copy(); A.a[m] = C.a[m]; 坡面(A, W); return A
if __name__ == '__main__':
    x0, y0, w, h = map(int, sys.argv[2].split(',')); B = Board(x0, y0, w, h); 墙(B); K = Board(x0, y0, w, h) if '墙' in sys.argv else 合(B); im = Image.new('RGBA', (w, h), (240, 205, 175, 255)); im.alpha_composite(Image.fromarray(B.a)); im.convert('RGB').resize((w * int(sys.argv[3]), h * int(sys.argv[3])), 0).save(sys.argv[1])
