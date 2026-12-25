"""打磨第三轮：集市桥底下的细处。集桥.py 画完大形以后调这里。
窖：砖石砌的水窖，一跨一跨的拱，后头还有一排矮拱；光从两口井下来，落在水上，再晃到拱顶。
坐标 = 集市.json 的世界坐标。走的线、梯子不碰；拱顶比原来高一点。"""
from 集桥 import *; from 埋物 import win
WELL = (9450, 9900); PI_ = [9356, 9534, 9672, 9806, 9994, 10110, 10224, 10352]; YS = 1597      # 井；柱子的中线；拱脚的高
CR = [1553, 1562, 1564, 1551, 1563, 1560, 1562]; HW = [10, 9, 8, 10, 9, 8, 9, 10]      # 每一跨的顶；柱子半宽
ALG = KG.ramp([(.20, .024, 130), (.27, .034, 128), (.34, .040, 122), (.42, .046, 112), (.52, .054, 98), (.64, .062, 86), (.78, .066, 82), (.92, .046, 90)], 37)      # 水：深绿，越亮越黄
def bay(X, off=0, n=None):                               # 这一列在第几跨，离这跨中线几成
    P = np.array(PI_, float) if n is None else np.array(n, float); i = np.clip(np.searchsorted(P, X, 'right') - 1, 0, len(P) - 2); c = (P[i] + P[i + 1]) / 2; h = (P[i + 1] - P[i]) / 2; return i, c, h
def crown(x):                                            # 拱顶在每一列多高（给 集桥.cave 用）
    i, c, h = bay(x); t = np.clip((x - c) / (h - 7), -1, 1); return YS - (YS - np.array(CR, float)[i]) * np.sqrt(np.clip(1 - np.abs(t) ** 2.15, 0, 1))
BP = [9340, 9402, 9492, 9580, 9628, 9716, 9762, 9850, 9946, 10040, 10072, 10160, 10270, 10370]      # 后头那排矮拱：柱子站在前排的空当里，不对齐
def sun_at(X, Y, r=78., fl=1648.):                       # 井底下那一摊光照到这里还剩多少
    a = 0
    for w in WELL: a = a + np.exp(-np.hypot((X - w) / r, (Y - fl) / (r * .72)))
    return a
def grain(X, Y, s): return .5 * bn(X, Y, 17, 9, s) + .35 * bn(X, Y, 7, 4, s + 1) + .15 * bn(X, Y, 3, 3, s + 2)
def step_(v, n, X, Y, s, k=.55): return np.floor(np.maximum(v, 0) * n + k * grain(X, Y, s) + .5) / n * (v > .012)      # 分档，档的边是碎的，不是一圈一圈
def scene(X, Y, f):
    """水窖里头（石沿以上）每一格多亮，和潮不潮。"""
    i, c, h = bay(X); L_ = sun_at(X, Y); day = np.exp(-np.hypot((10336 - X) / 82, (Y - 1632) / 64)) * (X > 10090)
    # 最后头：土墙，一层层的
    l = .245 + .014 * (bn(X, Y, 90, 11, 3001) > .15) + .012 * (bn(X, Y, 40, 7, 3002) > .35)
    # 后一排矮拱
    j, bc, bh = bay(X, n=BP); ys = 1616; u = (X - bc) / np.maximum(bh - 6, 1); yc = ys - 23 - 5 * cellrand(j, 1, 3003); arc = ys - (ys - yc) * np.sqrt(np.clip(1 - np.abs(u) ** 2, 0, 1)); ruin = (j == 9)
    st = (Y < arc) | (np.abs(u) >= 1); st = np.where(ruin, (Y < arc + 8 + 9 * wave(X, 13, 3004)) & (X < 10052 + 4 * wave(Y, 9, 3005)) | (np.abs(u) >= 1) & (Y > 1622 + 5 * wave(X, 5, 3006)), st)
    ry = np.floor((Y - 1540 + 1.2 * wave(X, 70, 3007)) / 11.); rx = np.floor((X + 31 * cellrand(ry, 1, 3008)) / (21 + 9 * cellrand(ry, 2, 3008))); ls = .292 + (cellrand(rx, ry, 3009) - .5) * .026 - .026 * np.clip(1 - (Y - 1556) / 30, 0, 1); edge = st & ~np.roll(st, -2, 0) & (np.abs(u) < 1); l = np.where(st, ls + .030 * edge - .022 * ((np.abs(u) >= 1) & (X > np.array(BP, float)[np.clip(j + (u > 0), 0, len(BP) - 1)] + 1)), l)
    l = l + step_(L_ * .30, 22, X, Y, 3010) * np.where(st, 1, .62) + step_(day * .20, 22, X, Y, 3013) * np.where(st, 1, .8)
    # 拱肚子：前一排拱的厚，朝下的那一面，水光晃在上头
    cr = crown(X); d = Y - cr; belly = (d >= 0) & (d < 9 + 1.5 * cellrand(np.floor((X - c) / 13), i, 3014)); l = np.where(belly, .318 + (cellrand(np.floor((X - c) / 13), i, 3015) - .5) * .024 - .030 * (d < 2) + step_(L_ ** .8 * .26, 20, X, Y, 3016) + step_(day * .16, 20, X, Y, 3017), l)
    net = np.abs(bn(X + 5 * wave(Y, 9, 3018), Y * 1.9, 21, 9, 3019)) < .085 + .05 * bn(X, Y, 40, 20, 3020); r_ = np.exp(-np.min([np.abs(X - w) for w in WELL], 0) / 72.); k = net & (Y < 1612) & (Y > cr + 1) & (r_ + .25 * bn(X, Y, 23, 13, 3021) > .24); l = l + .085 * np.round(np.clip(r_ * 1.5, 0, 1) * 3) / 3 * k * np.where(belly | st, 1, .45)
    # 前一排柱子：样子不一，都是哪儿拆来的旧石头
    P = np.array(PI_, float); q = np.argmin(np.abs(X[..., None] - P), -1); pc = P[q]; hw = np.array(HW, float)[q]; v = X - pc; cap = np.clip((YS + 9 - Y) / 9, 0, 1); foot_ = np.clip((Y - f + 9) / 3, 0, 1); w = hw + 7 * cap ** .8 + 3 * np.floor(foot_) + .5 * wave(Y, 23, 3022); col = (np.abs(v) < w) & (Y > cr)
    t = v / np.maximum(w, 1); lc = .372 - .020 * (t > .15) - .032 * (t > .55) + .018 * (t < -.55); side = np.where(np.isin(q, (1, 4)), 1, np.where(np.isin(q, (3,)), -1, 0)); lc = lc + side * -.045 * t; dr = np.where(q % 3 == 1, 13., np.where(q % 3 == 2, 21., 17.)); sy = np.floor((Y - 1540 + 3 * q) / dr); lc = lc + (cellrand(sy, q, 3023) - .5) * .030 - .050 * (np.mod(Y - 1540 + 3 * q, dr) < 1) * (bn(X, Y, 7, 7, 3024) > -.5) * (Y < f - 9)
    lc = np.where((q == 2) & (Y > YS + 8) & (Y < f - 9), lc + .030 * np.sign(np.sin(v * 1.25)) , lc); lc = lc - .030 * ((Y > YS + 7) & (Y < YS + 10)) + .020 * ((Y > YS + 4) & (Y <= YS + 7)); lc = lc + step_(L_ * .30, 20, X, Y, 3025) * np.clip(1 - side * t * .9, .3, 1.6) + step_(day * .24, 20, X, Y, 3026); l = np.where(col, lc, l)
    # 水退下去留的印：一道浅的盐边，底下一截潮
    wl = 1622 + 2.2 * wave(X, 60, 3027); wet = Y > wl + 2 + 5 * bn(X, Y, 26, 5, 3037) + 2 * bn(X, Y, 7, 3, 3038); l = l + .030 * ((np.abs(Y - wl) < .9) & (bn(X, 0 * Y, 13, 9, 3028) > -.25)) + .018 * ((np.abs(Y - wl + 9) < .7) & (bn(X, 0 * Y, 17, 9, 3029) > .1)) - .016 * wet
    return l, wet, col
def beam(X, Y, ct):                                      # 井口下来的光：上半截在井里，下来散开，边是碎的，里头有浮尘的深浅
    a = np.zeros(X.shape)
    for w in WELL:
        b = np.maximum(Y - 1552, 0); hw = 11.5 + .17 * b + 1.8 * bn(X, Y, 9, 21, 3030); u = (X - w - .05 * b) / hw; k = np.clip(1.25 - np.abs(u) ** 1.7 * 1.25, 0, 1) * np.where(Y < ct, 1, .86 - .0032 * b); k = k * (1 - .24 * (bn(X - .05 * b, Y * .12, 5, 9, 3031) > .25)); a = np.maximum(a, k)
    return np.floor(a * 5 + .35 * bn(X, Y, 7, 15, 3032) + .5) / 5
def 暖(B, m, k): q = m & (B.a[..., 3] > 0) & (k > .002); lab = KG.rgb2lab(B.a[q][:, :3]); k = np.round(k[q] * 250) / 250; lab[:, 1] += k * .45; lab[:, 2] += k; B.a[q, :3] = KG.lab2rgb(lab)
def 窖(B, R, ct, cf):
    X, Y = B.X, B.Y; R = R & (X < 10336); f = cf[None]; ct = ct[None]; l, wet, col = scene(X, Y, f); shaft = Y < ct
    # 井壁：一圈一圈的石头，两边暗、中间接着光
    for w in WELL: u = (X - w) / 13.5; z = shaft & (np.abs(X - w) < 20); sy = np.floor((Y + 2 * wave(X, 9, 3033)) / 9.5); l = np.where(z, .345 + .030 * (cellrand(sy, np.floor((X - w + 40 * cellrand(sy, 1, 3034)) / 14), 3035) - .5) - .055 * np.abs(u) ** 2 + .05 * np.clip((1480 - Y) / 70, 0, 1) - .035 * (np.mod(Y + 2 * wave(X, 9, 3033), 9.5) < 1), l)
    l = l + beam(X, Y, ct) * np.where(shaft, .30, np.where(col, .17, .31)); L(B, R, np.maximum(l, .222), STONE, 1); 暖(B, R, .022 * np.clip(sun_at(X, Y, 95.) * 1.4 + beam(X, Y, ct) * ~shaft, 0, 1))
    g = R & wet & (bn(X, Y, 37, 9, 3036) > .05) & (l > .27); lab = KG.rgb2lab(B.a[g][:, :3]); lab[:, 1] -= .012; B.a[g, :3] = KG.lab2rgb(lab)      # 潮的那一截稍微带一点苔的绿
    # 拱圈：砌在土里的一圈大石头。只在洞外头画
    i, c, h = bay(X); H = YS - np.array(CR, float)[i]; rr = np.hypot((X - c) / h, np.minimum(Y - YS, 0) / H); r2 = np.hypot((X - c) / (h + 7), np.minimum(Y - YS, 0) / (H + 10 + 3 * cellrand(np.floor((np.arctan2(YS - Y, X - c) / np.pi) * 15), i, 3040))); th = np.arctan2((YS - Y) / H, (X - c) / h) / np.pi * 15; s = np.floor(th); z = ~R & (Y < YS + 1) & (Y > 1500) & (r2 < 1) & (X > 9352) & (X < 10330) & (B.a[..., 3] > 0); ls = .352 + (cellrand(s, i, 3041) - .5) * .040 - .045 * ((th - s) * np.pi * h / 15 < 1.1) + step_(sun_at(X, Y, 95.) * .10, 20, X, Y, 3042) - .03 * (r2 > .97); L(B, z, ls, STONE, 1)
    z = ~R & ~z & (Y < YS + 3) & (Y > crown(X) - 26) & (r2 < 1.28) & (X > 9340) & (X < 10330) & (bn(X, Y, 23, 11, 3043) > -.25); lab = KG.rgb2lab(B.a[z][:, :3]); lab[:, 0] -= .022; B.a[z, :3] = KG.lab2rgb(lab)      # 拱背上压着的土暗一点
    # 左头的拱口，往里通暗渠
    y1 = float(at(CIS, 9374)); d = np.hypot(X - 9374, np.minimum(Y - (y1 - 27), 0)) + .5 * bn(X, Y, 7, 7, 839); z = R & (d < 19) & (Y < y1); an = np.floor(np.arctan2(y1 - 27 - Y, X - 9374) * 3.2 + (Y > y1 - 27) * np.floor((Y - y1 + 27) / 9)); L(B, z, np.where(d < 13, .225, .365 + .03 * (cellrand(an, 1, 3044) - .5) + .03 * (X < 9374)), STONE, 0)
    # 石沿：一块一块的旧石板，边磨圆了，湿的地方亮
    e = (Y >= f) & (Y < f + 5) & (X > 9352) & (X < 10334); sx = np.floor((X + 9 * wave(X, 60, 3045)) / 26); jt = np.pad(np.diff(sx, axis=1), ((0, 0), (1, 0))) != 0; a = sun_at(X, 0 * Y + 1648, 46.); L(B, e, np.where(Y < f + 1, .54, .375) + (cellrand(sx, 1, 3046) - .5) * .05 + step_(a * .30, 12, X, Y, 3047) * np.where(Y < f + 1, 1, .6) - .07 * jt * (Y > f), STONE, 0)
    # 水：深绿，倒着照出柱子和光；光底下碎成一道一道
    a = np.clip((X[0] - 9382) / 70, 0, 1) * np.clip((10318 - X[0]) / 90, 0, 1); top = (cf + 5 + np.round(1.2 * wave(X[0], 40, 834)))[None]; bot = (cf + 5 + np.round(34 * a ** .6 + 2 * wave(X[0], 50, 835)))[None]; W = (Y >= top) & (Y < bot) & (X > 9380) & (X < 10316); z = Y - top; rx = X + np.round((1.2 + z * .11) * bn(X * .15, Y, 9, 2.2, 836) * 2.2); ry = f - 2 - z * 1.55; m, _, _ = scene(rx, ry, f); m = m + beam(rx, ry, 0 * ry) * .20; s = sun_at(X, 0 * Y + 1648, 62.); day = np.exp(-np.maximum(10330 - X, 0) / 70.) * (X > 10090)
    lw = .250 + np.clip(m - .24, 0, 1) * .62 - .0011 * z; B.idx(W, (np.round(lw * 60) / 60 - .20) / .72, ALG, 1); dash = bn(X, Y * 1., 15, 1.7, 3048) + .35 * bn(X, Y, 5, 1.5, 3049); gl = W & (z > 1) & (dash > 1.02 - .95 * np.minimum(s + .75 * day, 1)); B.idx(gl, np.where(dash > 1.18 - .95 * np.minimum(s + .75 * day, 1), .86, .60) - .10 * (z > 20) - .16 * (s + day < .4), ALG, 0); B.idx(W & (z < 1) & (bn(X, 0 * Y, 17, 9, 838) > -.2), .34 + .30 * np.minimum(s + day, 1), ALG, 0)
    sh = (Y >= bot) & (Y < bot + 3) & (X > 9380) & (X < 10316); L(B, sh, .262, STONE, 0)
    # 塌下来的那半个拱：几块石头，半泡在水里
    import 崖石
    for x, y, w, hh, k, l_ in ((10032, f_(10032, cf, X) + 1, 26, 15, 3051, .33), (10053, f_(10053, cf, X) + 1, 17, 10, 3052, .35)) * bool((R & (np.abs(X - 10044) < 9)).any() and X[0][-1] > 10110): 崖石.块(B, R, x, y, w, hh, k, l_, .8, STONE)
    for x, dy, w, hh, k in ((10044, 26, 40, 17, 3053), (10074, 31, 24, 12, 3054)) * bool((R & (np.abs(X - 10044) < 9)).any() and X[0][-1] > 10110): 崖石.块(B, W | sh, x, f_(x, cf, X) + dy, w, hh, k, .315, .8, STONE); L(B, W & (np.abs(X - x) < w * .62) & (np.abs(Y - f_(x, cf, X) - dy + 3) < .6) & (bn(X, Y, 7, 3, 3055) > -.3), .50, STONE, 0)
    return W
def f_(x, cf, X): return float(np.interp(x, X[0], cf))
def 石脚(B, m, bed):
    """桥墩埋在河床底下的脚：四层大石头，越往下越宽，边上让土咬掉几块；墩子是站在水窖的拱上的。"""
    X, Y = B.X, B.Y
    for k, (x, w) in enumerate(PIERS[1:4]):
        if not B.xs[0] - 90 < x < B.xs[-1] + 90: continue
        y0 = float(np.interp(x, B.xs, bed)) + 30; e = [0, 25, 54, 78, 109]; d = Y - y0 - 2 * wave(X, 60, 3060 + k); i = np.clip(np.searchsorted(e, d, 'right') - 1, 0, 3); hw = w / 2 + 6 + 7 * i + 6 * (cellrand(i, k, 3061) - .5); o = 34 * cellrand(i, k, 3062); q = np.floor((X - x + o) / 37); fx = np.mod(X - x + o, 37); fy = d - np.array(e)[i]; hh = np.array(e)[i + 1] - np.array(e)[i]; rnd = (np.minimum(fx, 37 - fx) + np.minimum(fy, hh - fy) < 3.5); gone = (cellrand(q, i, 3063 + k) > .84) & (np.abs(X - x) > w / 2 - 8); z = m & (d >= 0) & (d < 109) & (np.abs(X - x) < hw + 1.5 * bn(X, Y, 9, 9, 3064)) & ~rnd & ~gone
        l = .335 + (cellrand(q, i, 3065 + k) - .5) * .040 - .012 * i + .030 * (fy < 2) + .018 * (fx < 3) - .034 * (fx > 34) - .034 * (fy > hh - 3) + .012 * (bn(X, Y, 21, 9, 3066) > .3) - .016 * (bn(X, Y, 13, 7, 3067) > .4); L(B, z, l - .012, STONE, 1); lab = KG.rgb2lab(B.a[z][:, :3]); lab[:, 1] -= .010; lab[:, 2] += .004; B.a[z, :3] = KG.lab2rgb(lab); sh = m & ~z & (np.roll(np.roll(z, 3, 0), 3, 1) | np.roll(z, 2, 0)); lab = KG.rgb2lab(B.a[sh][:, :3]); lab[:, 0] = np.maximum(lab[:, 0] - .035, .20); B.a[sh, :3] = KG.lab2rgb(lab)
# ---------------------------------------------------------------- 桥身和桥墩
草色 = KG.ramp([(.24, .036, 112), (.32, .050, 112), (.40, .062, 108), (.50, .070, 100), (.62, .070, 90)], 12)
def 块面(B, D, h):
    """桥身的大块明暗：每个桥墩往上顺出来一道扶壁，朝左的边接着光，右边落一条影子；中间的墙再分两三大块。"""
    X, Y = B.X, B.Y; l = np.zeros(X.shape); q = bn(X + .5 * Y, Y - .2 * X, 170, 90, 3101) + .22 * bn(X, Y, 31, 19, 3102); l += np.where(q > .24, .026, np.where(q < -.26, -.026, 0))
    for k, (x, w) in enumerate(PIERS):
        hw = w / 2 - 5; c = x + 1.6 * wave(Y, 70, 3103 + k) + .8 * wave(Y, 19, 3123 + k); u = X - c; top = 21 + 6 * np.clip((np.abs(u) - hw + 9) / 9, 0, 1) + wave(X, 9, 3110 + k); z = (np.abs(u) < hw) & (D > top); e = 1.2 * bn(X, Y, 7, 9, 3117 + k)
        l = np.where(z, .024 + .010 * (q > .1) - .030 * (u > hw - 13 + e) + .036 * (u < -hw + 2.4 + 1.6 * e) * (bn(0 * X, Y, 9, 17, 3125 + k) > -.35) + .040 * (D < top + 2), l); sh = (u >= hw) & (u < hw + 5 + np.clip((D - 24) * .35, 0, 11) + e) & (D > 24); l = np.where(sh, -.050, l)
    return l * np.clip((h - 9) / 10, 0, 1)
def 贴(B, ok, x, y, a, b):                               # 只开一小窗；整个在图外头就给一小块废纸
    return win(B, ok, x - a, y - b, x + a, y + b) if B.x0 < x + a - 1 and x - a + 1 < B.x0 + B.w and B.y0 < y + b - 1 and y - b + 1 < B.y0 + B.h else (Board(x, y, 2, 2), np.zeros((2, 2), bool))
def 补砖(B, ok, x, y, w, hh, sd):                         # 后来拿小土砖补的一块：边是碎的，颜色浅一点、黄一点，掉了几块
    W, c = 贴(B, ok, x, y, w, hh); X, Y = W.X, W.Y; v = Y + 1.2 * wave(X, 40, sd); r_ = np.floor(v / 6.5); jx = X + 9 * np.mod(r_, 2) + 3 * cellrand(r_, 1, sd); k = np.floor(jx / 14); fx, fy = np.mod(jx, 14), np.mod(v, 6.5); t = cellrand(k, r_, sd + 1); cx, cy = k * 14 + 7 - 9 * np.mod(r_, 2), r_ * 6.5 + 3; z = c & (np.hypot((cx - x) / (w * .82), (cy - y) / (hh * .82)) + .35 * (cellrand(k, r_, sd + 2) - .5) < 1)
    out = z & (t > .87); l = .405 + (t - .4) * .045 + .022 * (fy < 1.6) - .060 * ((fx < 1.1) | (fy > 5.4)); L(W, z, np.where(out, .285 + .03 * (fy > 4.5), l), STONE, 0)
def 垂草(B, ok, x, y, n, sd, ln_=16):                     # 从石缝里长出来、往下垂的一蓬草
    W, c = 贴(B, ok, x, y + ln_ * .4, ln_ * 1.5, ln_ * 1.6); r = np.random.default_rng(sd)
    for i in range(n):
        s_ = r.uniform(-1, 1); a = ln_ * r.uniform(.5, 1.05); t = np.linspace(0, 1, 40); px = x + s_ * 4 + s_ * a * .75 * t; py = y - a * .30 * np.sin(t * np.pi * .8) + a * (1 - .45 * abs(s_)) * t ** 2.2; d = np.full(W.X.shape, 9.); g = np.zeros(W.X.shape)
        for u, v, e in zip(px, py, t): z = np.hypot(W.X - u, W.Y - v) / (1.25 - .7 * e); k = z < d; d[k] = z[k]; g[k] = e
        W.idx((d < 1) & c, .20 + .30 * (1 - g) + .22 * (s_ < 0) + .08 * (i % 3 - 1), 草色, 0)
def 藤(B, ok, x, y, ln_, sd):                             # 刺山柑：一条老藤贴着墙挂下来，叶子一小撮一小撮
    W, c = 贴(B, ok, x, y + ln_ / 2, 34, ln_ / 2 + 8); r = np.random.default_rng(sd)
    for j, (dx, f) in enumerate(((0, 1.), (-5, .55), (6, .72))):
        yy = np.arange(0, ln_ * f); px = x + dx * np.clip(yy / 30, 0, 1.3) + 2.2 * wave(yy, 26, sd) + 1.2 * wave(yy, 9, sd + 9 + j)
        cx = np.interp(W.Y - y, yy, px); L(W, c & (np.abs(W.X - cx) < .9) & (W.Y >= y) & (W.Y < y + ln_ * f), .30, WOOD, 0)
        for v in np.arange(3, ln_ * f + 2, 4.2):
            for s_ in (-1, 1):
                if r.random() > .80 - .25 * (v / ln_): continue
                a, b = np.interp(v, yy, px) + s_ * r.uniform(2, 5), y + v + r.uniform(-1.5, 1.5); q = np.hypot((W.X - a) / r.uniform(2.2, 3.6), (W.Y - b - .3 * s_ * (W.X - a)) / r.uniform(1.5, 2.3)) < 1; W.idx(q & c, .30 + .34 * (W.Y < b) + r.uniform(-.10, .10) + .10 * (s_ < 0), 草色, 0)
def 架眼(B, ok, x, y, 样):                                # 当年搭架子留的方洞：空的、断了一截木头的、做了鸟窝的
    W, c = 贴(B, ok, x, y, 16, 14); X, Y = W.X, W.Y; z = c & (np.abs(X - x + .4 * wave(Y, 5, 3131)) < 5.5) & (np.abs(Y - y) < 4.6 + .5 * wave(X, 5, 3132)); L(W, z, .245 + .02 * (Y > y + 2), STONE, 0); L(W, c & (np.abs(X - x) < 6) & (Y >= y + 4.6) & (Y < y + 6), .47, STONE, 0)
    if 样 == 1: q = c & (np.abs(X - x - 1) < 3.6) & (np.abs(Y - y - .8) < 3.4); L(W, q, .36 + .08 * (Y < y - 1) - .05 * (X > x + 3) + .02 * (np.hypot(X - x - 1, Y - y - 1) < 1.6), WOOD, 0); L(W, c & (X > x + 4) & (X < x + 9) & (Y > y + 1 + (X - x - 4) * .3) & (Y < y + 9), .29, STONE, 0)
    if 样 == 2: t = np.hypot((X - x) / 8.5, (Y - y - 2.2) / 3.8) + .22 * bn(X, Y, 3, 2, 3133) < 1; L(W, c & t & (Y > y + .5), .40 + .10 * (bn(X, Y, 4, 1.5, 3134) > .1) - .06 * (Y > y + 4), WOOD, 0); L(W, c & (np.hypot((X - x + 1) / 3.0, (Y - y + 1.2) / 2.3) < 1), .33, STONE, 0); L(W, c & (np.hypot(X - x + 3.6, Y - y + 2.6) < 1.7), .37, STONE, 0)
def 铁环(B, ok, x, y, ln_, sd):                           # 拴东西的铁环，断了的绳子还挂着
    W, c = 贴(B, ok, x, y + ln_ / 2, 14, ln_ / 2 + 12); X, Y = W.X, W.Y; r_ = np.hypot(X - x, (Y - y) * .92); L(W, c & (r_ < 5.4) & (r_ > 3.4), .26 + .10 * (X < x - 2), STONE, 0); L(W, c & (np.abs(X - x) < 2) & (np.abs(Y - y + 5) < 2), .25, STONE, 0); cx = x + 1 + 1.6 * wave(Y, 30, sd); q = c & (np.abs(X - cx) < 1.1) & (Y > y + 4) & (Y < y + ln_); L(W, q, .50 - .10 * (np.mod(Y + (X > cx), 3) < 1), WOOD, 0); L(W, c & (np.abs(X - cx) < 2.4) & (np.abs(Y - y - 7) < 2), .46, WOOD, 0); L(W, c & (np.abs(X - cx) < 2.6 * np.clip((Y - y - ln_ + 1) / 5, 0, 1)) & (np.mod(X, 2) < 1) & (Y > y + ln_ - 1) & (Y < y + ln_ + 5), .46, WOOD, 0)
def 渗水(B, ok, x, y, w, ln_, sd):                        # 从缝里渗出来的水：越往下越淡的一片深色，底下散成几条，没有边线
    W, c = 贴(B, ok, x, y + ln_ / 2, w * 1.5 + 6, ln_ / 2 + 12); X, Y = W.X, W.Y; v = np.clip((Y - y) / ln_, -.3, 1.2); u = (X - x - 3 * wave(Y, 40, sd)) / w; k = 1.15 - np.abs(u) ** 1.6 * (1 + .6 * v) - v * .75 - 2.2 * np.clip(-v, 0, 1) * 4 + .55 * bn(X, Y * .22, 6, 9, sd + 1) + .25 * bn(X, Y, 15, 11, sd + 2); k = np.clip(np.floor(k * 3) / 3, 0, 1); q = c & (W.a[..., 3] > 0) & (k > 0); lab = KG.rgb2lab(W.a[q][:, :3]); lab[:, 0] = np.maximum(lab[:, 0] - .042 * k[q], .238); lab[:, 1] -= .005 * k[q]; W.a[q, :3] = KG.lab2rgb(lab)
def 灯龛(B, ok, x, y):                                    # 桥墩上凿的小龛，里头一只罐子
    W, c = 贴(B, ok, x, y, 22, 24); X, Y = W.X, W.Y; d = np.hypot(X - x, np.minimum(Y - y + 3, 0)); z = c & (d < 9) & (Y < y + 10); L(W, c & (d < 12.5) & (Y < y + 10) & ~z, .425 + .03 * (cellrand(np.floor(np.arctan2(Y - y + 3, X - x) * 3), 1, 3141) - .5) - .05 * (X > x + 9), STONE, 0); L(W, z, .245 + .05 * (X > x + 4) * (Y > y - 2), STONE, 0); L(W, c & (np.abs(X - x) < 14) & (Y >= y + 10) & (Y < y + 13), np.where(Y < y + 11, .52, .37), STONE, 0); hw = np.interp(Y, [y - 1, y + 1, y + 2, y + 5, y + 10], [2.6, 2.6, 1.8, 4.6, 2.6]); q = z & (np.abs(X - x + 1) < hw) & (Y >= y - 1); L(W, q, .40 + .08 * (X < x - 2) - .06 * (X > x + 1), STONE, 0)
def 筐绳(B, x, y0, y1, sd):                               # 从街边放下来的一只空筐
    X, Y = B.X, B.Y; cx = x + 1.2 * wave(Y, 60, sd); L(B, (np.abs(X - cx) < 1) & (Y >= y0) & (Y < y1 - 11), .47, WOOD, 0)
    for s_ in (-1, 1): L(B, (np.abs(X - x - s_ * (Y - y1 + 12) * .75) < .8) & (Y >= y1 - 12) & (Y < y1), .47, WOOD, 0)
    hw = 10 - (Y - y1) * .22; q = (np.abs(X - x) < hw) & (Y >= y1) & (Y < y1 + 13); k = np.floor((Y - y1) / 3.2); L(B, q, .43 + .05 * (np.mod(np.floor((X - x) / 4) + k, 2) > 0) - .10 * ((X - x) / hw > .45) - .05 * (np.mod(Y - y1, 3.2) < 1), WOOD, 0); L(B, (np.abs(X - x) < 11) & (Y >= y1 - 1) & (Y < y1 + 2), np.where(Y < y1, .62, .40), WOOD, 0)
def 桥细(B, m, h, D):
    """桥身上的小东西：街上每一屏底下一两样，安静，不发亮。"""
    X, Y = B.X, B.Y; xs = B.xs; ok = m & (h > 11) & (D > 17); on = lambda x: xs[0] - 60 < x < xs[-1] + 60; yy = lambda x, d: float(at(ST, np.array([float(x)]))[0]) + d
    for x, d, w, n, k in ((8925, 24, 15, 52, 1), (9660, 22, 22, 74, 2), (10082, 22, 13, 46, 3), (10905, 24, 26, 60, 4), (11412, 22, 14, 70, 5)):
        if on(x): 渗水(B, ok, x, yy(x, d), w, n, 3150 + 5 * k)
    for x, y, w, n, k in ((9262, 1010, 17, 150, 6), (10738, 890, 20, 170, 7), (10226, 1120, 16, 130, 8), (9716, 1130, 15, 110, 9)):
        if on(x): 渗水(B, ok, x, y, w, n, 3150 + 5 * k)
    for x, d, w, hh, k in ((9118, 44, 44, 19, 1), (9830, 46, 33, 17, 2), (10985, 42, 40, 16, 3), (11560, 48, 36, 18, 4)):
        if on(x): 补砖(B, ok, x, yy(x, d), w, hh, 3190 + 4 * k)
    for x, y, w, hh, k in ((10782, 1035, 34, 27, 5), (9212, 1300, 26, 22, 6), (10800, 965, 24, 17, 7)):
        if on(x): 补砖(B, ok, x, y, w, hh, 3190 + 4 * k)
    for x, d, 样 in ((9322, 38, 0), (9366, 40, 2), (9560, 36, 1), (10168, 40, 0), (10812, 36, 1), (10848, 38, 0), (11190, 40, 2), (8812, 38, 1)):
        if on(x): 架眼(B, ok, x, yy(x, d), 样)
    for x, d, n, k, ln_ in ((8926, 25, 9, 1, 15), (9655, 23, 11, 2, 17), (10912, 25, 10, 3, 16), (11250, 30, 7, 4, 12), (10079, 23, 7, 5, 12)):
        if on(x): 垂草(B, ok, x, yy(x, d), n, 3230 + k, ln_)
    for x, y, n, k, ln_ in ((9262, 1012, 9, 6, 15), (10745, 893, 11, 7, 18), (10228, 1122, 8, 8, 14), (11330, 1080, 8, 9, 14)):
        if on(x): 垂草(B, ok, x, y, n, 3230 + k, ln_)
    if on(10640): 藤(B, m & (h > 3), 10652, float(fill5(np.array([[10652.]]))[0, 0]) + 2, 62, 3251)
    if on(11480): 藤(B, ok, 11474, yy(11474, 18), 46, 3261)
    if on(9478): 铁环(B, ok, 9478, yy(9478, 34), 27, 3271)
    if on(10775): 灯龛(B, ok, 10758, 1080 - 20)
    if on(9230): 灯龛(B, ok, 9246, 1200)
# ---------------------------------------------------------------- 菜窖
def 菜窖(B, m):
    """菜窖：土里挖的一间，几根木头撑着。梁上吊着一串一串的干椒和蒜，墙上是锹印，梯子口下来一柱光。"""
    X, Y = B.X, B.Y; top = 946 + 3 * wave(X, 60, 1841); up = Y < 947; u = np.abs(X - 12550); q = bn(X + .4 * Y, Y, 90, 44, 1851) + .25 * bn(X, Y, 23, 13, 3301); l = .318 + .024 * (q > .18) - .026 * (q < -.22) - .030 * np.clip((u - 70) / 100, 0, 1) - .035 * np.clip(1 - (Y - top) / 20, 0, 1) * (u > 15); a = np.exp(-np.hypot((X - 12550) / 74, (Y - 1030) / 50)); l = l + step_(a * .24, 20, X, Y, 3302) * ~up
    b = np.maximum(Y - 946, 0); k = (X - 12550 - .05 * b) / (11.5 + .20 * b + 1.8 * bn(X, Y, 9, 21, 3303)); be = np.clip(1.25 - 1.25 * np.abs(k) ** 1.7, 0, 1) * np.where(up, 1, .92 - .004 * b) * (1 - .22 * (bn(X - .05 * b, Y * .12, 5, 9, 3304) > .25)); l = l + np.floor(be * 5 + .35 * bn(X, Y, 7, 15, 3305) + .5) / 5 * np.where(up, .32, .29)
    pk = np.mod(X * .8 + Y * .55 + 5 * bn(X, Y, 30, 20, 3306), 21); l = l + (.018 * (pk < 2) - .020 * ((pk >= 2) & (pk < 4))) * (bn(X, Y, 27, 15, 3307) > .12) * ~up      # 锹印
    base = (Y > 1008 + 4 * wave(X, 40, 3308)) & ~up; ry = np.floor((Y - 1003) / 9); rx = np.floor((X + 17 * cellrand(ry, 1, 3309)) / 19); fx = np.mod(X + 17 * cellrand(ry, 1, 3309), 19); l = np.where(base, l + .020 + (cellrand(rx, ry, 3310) - .5) * .040 - .040 * ((np.mod(Y - 1003, 9) < 1) | (fx < 1)), l); L(B, m, np.maximum(l, .235), STONE, 1); 暖(B, m, .022 * np.clip(a * 1.3 * ~up + be * ~up, 0, 1))
    for x, y in ((12470, 984), (12636, 980)): n = m & (np.hypot((X - x) / 7, np.minimum(Y - y, 0) / 8) < 1) & (Y < y + 5); L(B, n, .245, STONE, 0); L(B, n & (Y >= y + 4), .45, STONE, 0)
    for x, w, s in ((12404, 7, 1861), (12508, 6, 1862), (12600, 6, 1863), (12700, 7, 1864)): c = x + .8 * wave(Y, 40, s); k = m & (np.abs(X - c) < w / 2) & (Y > 950); timber(B, k, .305, s, 'y'); f = k & ~np.roll(k, 1 if x > 12550 else -1, 1); L(B, f, np.where(np.abs(x - 12550) < 60, .52, .40), WOOD, 0)
    for a_, b_, y, s in ((12392, 12534, 952, 1865), (12568, 12718, 951, 1866)): k = m & (X > a_) & (X < b_) & (np.abs(Y - y - 1.2 * wave(X, 50, s)) < 3.4); timber(B, k, .325, s); L(B, k & ~np.roll(k, -1, 0), np.where(np.abs(X - 12550) < 60, .50, .40), WOOD, 0)
    椒 = KG.ramp([(.26, .070, 24), (.34, .095, 28), (.42, .115, 32), (.52, .120, 38)], 10); r = np.random.default_rng(3320)
    for x, n, 样 in ((12425, 25, '椒'), (12435, 16, '椒'), (12487, 22, '蒜'), (12586, 20, '椒'), (12664, 27, '蒜')):
        L(B, m & (np.abs(X - x) < .8) & (Y > 954) & (Y < 958 + n), .42, WOOD, 0); near = .16 * np.exp(-abs(x - 12550) / 60)
        for v in np.arange(3, n, 2.7 if 样 == '椒' else 5.4):
            for s_ in (-1, 1):
                if 样 == '椒': dx, dy = X - x - s_ * 1.8, Y - 956 - v; z = m & (np.abs(dx - s_ * dy * .35) < 1.3 - .16 * dy) & (dy > -1.5) & (dy < 5 + r.uniform(-1, 1)); B.idx(z, .25 + near * 2 + .22 * (dx * s_ < 0) + r.uniform(-.1, .1), 椒, 0)
                else: g_ = r.uniform(2.1, 3.2); z = m & (np.hypot((X - x - s_ * 2.4 - r.uniform(-.8, .8)) / g_, (Y - 957 - v - s_ * 1.3) / g_ / .9) < 1); L(B, z, .46 + near + .08 * (X < x + s_ * 2.9 - .6) - .10 * (X > x + s_ * 2.9 + 1.2), STONE, 0)
    e = (Y >= 1030) & (Y < 1034) & (X > 12382) & (X < 12728); g = np.exp(-((X - 12550) / 40) ** 2); L(B, e, np.where(Y < 1031, .47 + .30 * g, .34 + .16 * g), STONE, 0)
def 菜窖外(B, inn, g):
    """菜窖四周的土：上头垂下来几条树根，旁边嵌着几块石头，土里分得出两大块。"""
    from 埋物 import root; import 崖石; X, Y = B.X, B.Y; d = Y - g[None]; q = bn(X, Y, 150, 46, 3330) + .2 * bn(X, Y, 25, 11, 3331); z = inn & (d > 60) & (X > 11880); f = np.round(np.clip((X[z] - 11890) / 170, 0, 1) * np.clip((d[z] - 60) / 24, 0, 1) * 8) / 8; lab = KG.rgb2lab(B.a[z][:, :3]); lab[:, 0] += f * np.where(q[z] > .22, .024, np.where(q[z] < -.25, -.016, 0)); lab[:, 1] += .008 * f; lab[:, 2] += .004 * f; B.a[z, :3] = KG.lab2rgb(lab)
    for x, y, w, hh, k in ((12346, 1012, 40, 24, 3341), (12480, 1078, 54, 25, 3344), (12080, 1000, 46, 27, 3346)):      # 石头半化在土里
        if not B.xs[0] + 60 < x < B.xs[-1] - 60: continue
        c0 = B.a.copy(); 崖石.块(B, inn, x, y, w, hh, k, .285, .55, STONE); t = np.clip((Y - y + hh * .75) / (hh * .7), 0, 1) + .5 * bn(X, Y, 9, 6, k + 9) > .72; W = (np.abs(X - x) < w) & (np.abs(Y - y) < hh * 1.3); B.a[W & t] = c0[W & t]
    for x, y, a, n, w, k in ((12430, 936, 1.75, 34, 2.6, 3351), (12668, 938, 1.35, 30, 2.4, 3352), (12250, 930, 1.2, 70, 3.2, 3353), (12752, 934, 1.9, 64, 3.0, 3354)):
        if B.xs[0] + 80 < x < B.xs[-1] - 80: root(B, inn, x, y, a, n, w, k)
# ---------------------------------------------------------------- 桥洞后头：拆了一半的船
def 拆船(B, bed):
    """第六个桥洞后头搁着一副船架，「船上拆的」那个摊子就是从它身上拆的。下半截还有板，上头只剩肋骨，看得见天。比前头的木柱浅，退在后面。"""
    X, Y = B.X, B.Y; cx, n = 11092., 292.
    if B.xs[-1] < cx - 190 or B.xs[0] > cx + 190: return
    b = float(np.interp(cx, B.xs, bed)) - 9; t = -.045; u = (X - cx) * math.cos(t) + (Y - b) * math.sin(t); v = -(X - cx) * math.sin(t) + (Y - b) * math.cos(t); s_ = u / (n / 2); ed = np.clip(1 - np.abs(s_), 0, 1); low = Y < np.asarray(bed)[None] - 5 + 2 * wave(X, 23, 3401)
    sheer = -66 - 30 * np.abs(s_) ** 2.4 - 8 * (s_ > 0) * s_ ** 2; keel = 8 - 66 * np.clip(np.abs(s_) - .62, 0, 1) ** 1.35 * 2.1
    def rib(x0, bow, w, top): c = x0 + bow * np.clip(-v / 80, 0, 1.2) ** 1.6; return (np.abs(u - c) < w) & (v > top) & (v < keel)
    R = np.random.default_rng(3402); far_ = np.zeros(X.shape, bool); near = far_.copy(); rim = far_.copy()
    for i, x0 in enumerate(np.arange(-128, 132, 18.5)):
        k = x0 / (n / 2); top = np.interp(x0, [-146, 0, 146], [-96, -66, -104]) - 30 * 0 + R.uniform(0, 34) * (R.random() > .45); z = rib(x0 + 7, 19 * k, 1.5, top + 9 + R.uniform(0, 20)); far_ |= z; z = rib(x0, 24 * k, 2.4 + .4 * (i % 3 == 0), top); near |= z; rim |= z & ~np.roll(z, 1, 0) | z & (u - x0 - 24 * k * np.clip(-v / 80, 0, 1.2) ** 1.6 < -1.2)
    L(B, far_ & low & (np.abs(s_) < 1), .665, STONE, 0); L(B, near & low, .545, STONE, 0); L(B, rim & near & low, .66, STONE, 0)
    # 剩下的船板：一长条一长条，头长短不齐，越往上缺得越多
    row = np.floor((v - keel) / 9.); y_ = v - keel - row * 9.; k = np.floor((u + 53 * cellrand(row, 1, 3403)) / 92.); have = cellrand(k, row, 3404) > np.clip((-row - 2.) * .20, -.1, 1.1) + .10 * (np.abs(s_) < .3); z = (v < keel) & (v > sheer) & (np.abs(s_) < .985) & have & low & (row > -9); fx = np.mod(u + 53 * cellrand(row, 1, 3403), 92.)
    L(B, z, .555 + (cellrand(k, row, 3405) - .5) * .040 - .012 * (row + 8) * .5 + .05 * (y_ < 1.4) - .055 * (y_ > 7.6) - .035 * (fx < 1.1) - .03 * (np.isin(np.floor(np.mod(u, 18.5)), (0, 1)) & (bn(X, Y, 5, 5, 3406) > 0)), STONE, 0); top_ = z & ~np.roll(z, 1, 0) & (row < -2); L(B, top_, .74, STONE, 0)
    # 船头那根高木头、船尾的方柱、还横着的一根舷木
    c = 137.5 + 24 * np.clip(-v / 100, 0, 1.3) ** 1.5; z = (np.abs(u - c) < 4.2 - .012 * -v) & (v < keel + 9) & (v > -122) & low; L(B, z, .535 - .03 * (u > c + 1) + .15 * (u < c - 2.2) + .16 * (v < -120), STONE, 0); z = (np.abs(u + 141 + .10 * v) < 3.6) & (v < -14) & (v > -104) & low; L(B, z, .535 + .12 * (u + 141 + .10 * v < -1.8), STONE, 0); z = (np.abs(v - sheer - 6 - wave(u, 60, 3407)) < 2.2) & (u > 8) & (u < 140) & low; L(B, z, .56 + .16 * (v < sheer + 5 + wave(u, 60, 3407)), STONE, 0)
    # 风吹来堆在船边上的沙
    t_ = np.asarray(bed)[None] - 6 - 15 * np.exp(-((X - cx + 96) / 46) ** 2) - 9 * np.exp(-((X - cx - 70) / 60) ** 2) - 1.5 * wave(X, 19, 3408) + 9 * np.clip((np.abs(X - cx) - 140) / 38, 0, 1) ** 1.5; z = (Y > t_) & (Y < np.asarray(bed)[None] + 2) & (np.abs(X - cx) < 176); L(B, z, .67 - .002 * (Y - t_) + .10 * (Y - t_ < 1.4) - .03 * (bn(X, Y, 40, 6, 3409) > .3), STONE, 1); lab = KG.rgb2lab(B.a[z][:, :3]); lab[:, 1] += .014; lab[:, 2] -= .012; B.a[z, :3] = KG.lab2rgb(lab)
