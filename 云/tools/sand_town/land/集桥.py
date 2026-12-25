"""集市的老桥：桥身、街面、桥洞后头的河谷、桥底下的木廊和台阶、干河床、水窖。大太阳逆光。
坐标 = docs/砂岩星球/集市.json 的世界坐标，走线、梯子、拱全从那儿读，不在这儿改。
主次：桥是配角。桥身就是两三块深浅，只有几道大石缝；亮的只有街面那一条、拱里透出来的天、河床上晒着的地。最暗留在深暖褐，不到黑。
  集桥.py 画 [x0 x1]    画好存草稿（main、lower、cliff、河谷）
  集桥.py 看 x,y ...     镜头左上角在 (x,y) 的几屏，拼一张"""
import json; from 新土 import *; import 新土; from 渠形 import at, stair
新土.FAULT[:] = []
J = json.loads((CLOUD / 'docs/砂岩星球/集市.json').read_text()); PW = {(p['a'], p['b']): p for p in J['paths']}; SC = Path('/private/tmp/claude-501/s/078176767025/scratchpad/_桥')
def line(*n):
    P = []
    for a, b in zip(n, n[1:]): q = PW[(a, b)]['points']; P += q if not P else q[1:]
    return P
ST = line('桥头岔', '桥头棚梯脚', '棚梯脚', '活板一', '接缝1430_611', '糖铺梯脚', '活板二', '横梁梯脚', '大台阶口', '接缝2455_572', '鼓楼踏脚', '下货口')
SL = line('桥头岔', '坡中台', '接缝1430_1117', '坡脚'); BED = line('坡脚', '牲口市口', '水井', '接缝2455_1251', '墩梯脚', '小井'); CIS = line('窖水路口', '井底', '接缝2455_1480', '小井底')
X0, X1, Y0, Y1 = 8310, 9790, 540, 1808
# 一条颜色：第几档就是多亮（OKLab 的 L 从 .20 到 .92，每档 .02）
STONE = KG.ramp([(.20, .040, 24), (.28, .050, 30), (.36, .056, 36), (.44, .060, 43), (.52, .066, 50), (.60, .072, 56), (.68, .078, 62), (.76, .078, 68), (.84, .066, 76), (.92, .046, 86)], 37)
WOOD = KG.ramp([(.20, .030, 30), (.28, .036, 38), (.36, .042, 46), (.44, .048, 52), (.52, .054, 58), (.60, .060, 62), (.68, .066, 66), (.76, .070, 70), (.84, .062, 78), (.92, .046, 86)], 37)
def L(B, m, l, pal=STONE, c=1): B.idx(m, (np.asarray(l) * np.ones(B.X.shape) - .20) / .72 + .5 / 37, pal, c)
def lift(B, m, lo=.27, k=.45):                          # 太暗的往上托：低于 lo 的差只留 k 成
    q = m & (B.a[..., 3] > 0); lab = KG.rgb2lab(B.a[q][:, :3]); l = lab[:, 0]; lab[:, 0] = np.where(l < lo, lo - (lo - l) * k, l); B.a[q, :3] = KG.lab2rgb(lab)
def soft(a, n): return np.convolve(np.pad(a, n, 'edge'), np.ones(2 * n + 1) / (2 * n + 1), 'valid')
ARCH = [dict(c=(a['x0'] + a['x1']) / 2, r=(a['x1'] - a['x0']) / 2, t=a['top']) for a in J['arches']]
def hole(X, Y):                                         # 离最近的桥洞边多远：洞里是负的
    d = np.full(X.shape, 1e3)
    for i, a in enumerate(ARCH):
        cy = a['t'] + a['r']; up = np.hypot(X - a['c'], np.minimum(Y - cy, 0)) - a['r']; up = up + 1.1 * bn(X, Y, 23, 23, 700 + i) + .7 * bn(X, Y, 7, 7, 720 + i); d = np.minimum(d, up)
    return d
def foot(X, Y, bed):                                    # 桥墩的脚：宽出去一圈，上沿磨圆
    d = np.full(X.shape, 1e3)
    for k, (x, w) in enumerate(J['piers']): t = 1364 + 2 * wave(X, 31, 740 + k); s = np.abs(X - x) - w / 2 - 9 * np.clip((Y - t) / 7, 0, 1) ** .6 - 2 * np.clip((Y - t - 22) / 30, 0, 1); d = np.minimum(d, np.where(Y >= t, s, 1e3))
    return d
def bridge(B):
    X, Y = B.X, B.Y; xs = B.xs; st = np.round(at(ST, xs)); sl = at(SL, xs); bed = at(BED, xs); D = Y - st[None]; h = hole(X, Y); f = foot(X, Y, bed); m = (D >= 0) & ((h > 0) | (f < 0)) & (Y < np.where(xs < 8760, sl, bed)[None] + 6)
    # 大块明暗：上面被街压着最沉，越往下、越挨着桥洞越让天光照亮一点
    low = np.clip((Y - 820) / 420, 0, 1); q = bn(X, Y, 250, 120, 750) + .30 * bn(X, Y, 60, 34, 751) + .12 * bn(X, Y, 13, 9, 752); big = np.where(q > .22, .022, np.where(q < -.30, -.020, 0)); l = .362 + .030 * low + big
    glow = np.exp(-np.maximum(h, 0) / 15); l = l + np.floor(.075 * glow * 5 + .5) / 5
    # 石头：一层一层，绝大多数缝已经磨平，只在几处成堆地露出来
    v = Y - (st - 760)[None] * np.clip(1 - D / 260, 0, 1) + 1.6 * bn(X, Y, 90, 30, 753); r = np.random.default_rng(754); e = np.cumsum(np.r_[772, r.uniform(21, 38, 40)]); i = np.clip(np.searchsorted(e, v) - 1, 0, 39); jw = 58 + 62 * cellrand(i, 3, 755); jx = X + 900 * cellrand(i, 5, 756) + 1.3 * bn(X, Y, 9, 14, 757); j = np.floor(jx / jw); fx = jx - j * jw; fy = v - e[i]; bk = cellrand(j, i, 758)
    see = bn(X, Y, 150, 74, 759) + .35 * bn(X, Y, 37, 21, 760); on = see > .30; l = l + np.where(on, (bk - .5) * .034, 0); hb = (fy < 1) & (bn(X, 9. * i, 19, 9, 761) > -.25) & on; vb = (fx < 1) & (fy > 1) & (bn(9. * j, Y, 9, 13, 762) > -.35) & on; l = l - .042 * (hb | vb) + .026 * ((fy >= 1) & (fy < 2) & on & ~vb & (bn(X, 9. * i, 23, 9, 763) > .05))
    chip = on & (np.minimum(fx, jw - fx) < 3.4) & (np.abs(fy - 1) < 3) & (bk > .72); l = l - .03 * chip
    # 拱圈：一圈大石头，只比墙亮一点；里头退进去一层，是暗的，看得出桥有多厚
    ring = np.zeros(X.shape, bool)
    for k, a in enumerate(ARCH):
        cy = a['t'] + a['r']; th = np.arctan2(X - a['c'], cy - Y); n = 23 if a['r'] > 200 else 13; g = (th / np.pi + .5) * n + .22 * wave(th * 40, 9, 770 + k); s = np.floor(g); R = 19 + 5 * cellrand(s, k, 771); z = (Y < cy + 4) & (h > 0) & (h < R) & (np.abs(np.hypot(X - a['c'], Y - cy) - a['r'] - h) < 6); ring |= z; w = (g - s) * np.pi * a['r'] / n
        l = np.where(z, .383 + .035 * low + (cellrand(s, k, 772) - .5) * .036 + np.floor(.085 * glow * 5 + .5) / 5 * .9, l); l = l - .055 * (z & (w < 1.1) & (cellrand(s, k, 773) > .42)) - .035 * (z & (h > R - 1.2) & (bn(X, Y, 17, 17, 774) > -.3))
    dk = (h > 0) & (h < 8 + 1.6 * bn(X, Y, 29, 29, 775)); up_ = np.clip((Y - 850) / 200, 0, 1); l = np.where(dk, .475 + .035 * up_ + .02 * (bn(X, Y, 41, 41, 776) > .2), l) - .05 * ((h >= 8) & (h < 10))      # 拱肚子：河床的光从底下映上来，比墙亮
    # 几道大裂缝：从街面往下走，粗一段细一段
    for k, (x, y0, y1, s) in enumerate(((8716, 14, 176, .10), (9246, 40, 330, -.06), (9012, 12, 92, .34), (9512, 10, 88, -.30), (8398, 30, 150, .22), (9762, 60, 420, .03))):
        c = x + s * D + 7 * wave(Y, 47, 780 + k) + 2.6 * wave(Y, 13, 790 + k); w = (1.3 + 1.1 * wave(Y, 31, 800 + k)) * np.clip((D - y0) / 12, 0, 1) * np.clip((y1 - D) / 40, 0, 1); z = (np.abs(X - c) < w) & (D > y0) & (D < y1); l = l - .075 * z + .030 * ((X - c >= w) & (X - c < w + 1.2) & (w > .8) & (D > y0) & (D < y1))
    # 从前涨过水：桥墩上一道一道淡淡的水印
    for y, a in ((1218, .020), (1262, .016), (1312, .024)): z = Y - y - 2.5 * wave(X, 60, y); l = l + a * ((z > 0) & (z < 17 + 5 * bn(X, 0 * Y, 30, 9, y + 1))) * (h > 5)
    F = f < 0; t = 1364 + 2 * wave(X, 31, 740); l = np.where(F, .385 + big * .7 + np.floor(.05 * np.exp(-np.maximum(-f, 0) / 8) * 5 + .5) / 5 - .05 * np.clip((Y - bed[None] + 10) / 12, 0, 1), l); up = F & ~np.roll(F, 1, 0); l = l - .05 * (F & (np.abs(Y - 1386 - 3 * wave(X, 50, 742)) < .6) & (bn(X, 0 * Y, 21, 9, 743) > -.1))
    # 街沿：挑出来一层厚石板，底下压一道影子
    lip = 13 + np.round(1.2 * wave(xs, 60, 744) + .8 * wave(xs, 17, 745)); l = l - .040 * ((D >= lip) & (D < lip + 6 + 3.5 * bn(X, 0 * Y, 44, 9, 746))) ; L(B, m, np.maximum(l, .272), STONE, 2)
    e1 = up & (bn(X, 0 * Y, 15, 9, 747) > -.35); B.put(e1, STONE[19]); B.a[..., 3] = np.where(m, 255, B.a[..., 3])
    # 街面：晒着的一条。棚子和房子后头的地方暗一档，空当里最亮
    D = np.where(D >= 0, np.maximum(Y - at(ST, xs)[None] + .5, 0), D); sh = np.zeros(X.shape); XD = X - .9 * np.maximum(D, 0); rm = np.array([any(a['left'] - 2 <= x <= a['right'] + 2 for a in J['rooms'] if a['floor'] < 800) for x in xs])[None]
    for a, b in SHADE: sh = np.maximum(sh, np.minimum(XD - a, b - XD) + 3 * bn(X, D * 3, 17, 9, 748) > 0)
    z = (D >= 0) & (D < lip); sj = np.floor((X + 30 * cellrand(np.floor(X / 400), 1, 749)) / 47 + .3 * wave(X, 90, 764)); q = np.where(sh > .5, np.where(rm, .60, .70), .84) - .016 * D + .035 * bn(X, D * 3, 34, 9, 765) + (cellrand(sj, 2, 766) - .5) * .03
    q = np.where(Y == st[None], np.where(sh > .5, np.where(rm, .78, .86), .92), np.where(D < 2, q + .05, q)); s1 = np.pad(np.diff(sj, axis=1), ((0, 0), (1, 0))) != 0; q = q - .11 * (s1 & (D > 1)); under = D > lip * .70 + 1.2 * bn(X, 0 * Y, 13, 9, 767); q = np.where(under, .43 + .02 * bn(X, Y, 20, 5, 768) - .05 * (s1), q); L(B, z & m, q, STONE, 1)
    return m
SHADE = [(a['x'], a['x'] + a['w']) for a in J['shops'] if a['layer'] == '桥面'] + [(r['left'], r['right']) for r in J['rooms'] if r['floor'] < 800]
PIER = [(x - w / 2 - 9, x + w / 2 + 9) for x, w in J['piers']]
def land(B):
    """岸坡、河床、底下的实土、水窖。"""
    X, Y = B.X, B.Y; xs = B.xs; n = len(SL); st = np.where(xs < 8130, 0, stair(SL, xs, 62, 801)); bed = np.round(at(BED, xs)); g = np.where(xs < 8760, st, bed); D = Y - g[None]; m = D >= 0; room, ct, cf = cave(X, Y); m &= ~room; g_ = np.where(xs < 8760, at(SL, xs), bed)
    lip = np.where(xs < 8742, 11 + 4 * wave(xs, 60, 802) + 2 * wave(xs, 15, 803), 37 + 7 * wave(xs, 160, 804) + 4 * wave(xs, 37, 805) + 1.5 * wave(xs, 9, 806)); lip = soft(lip, 5); KY = B.Y; B.Y = KY - 900; bank(B, np.where(xs < 8760, g_ - 6, g) - 900, lip + np.where(xs < 8742, 6, 0), None, v0=.40, fall=.0011, bands_=SOLID); B.Y = KY; B.a[~m] = 0
    D = np.where(xs[None] < 8760, Y - g_[None] + 4, D); sun_ = m & (D < lip[None]); inn = m & ~sun_
    lab = KG.rgb2lab(B.a[..., :3]); far_ = np.clip((D - lip[None] - 8) / 60, 0, 1); mid = np.median(lab[inn][:, 0]); lab[..., 0] = np.where(inn, lab[..., 0] - (lab[..., 0] - (.325 - .035 * far_)) * (.45 + .25 * far_), lab[..., 0]); lab[..., 1] = np.where(inn, .030 + (lab[..., 1] - .030) * .30, lab[..., 1]); lab[..., 2] = np.where(inn, .032 + (lab[..., 2] - .032) * .45, lab[..., 2]); B.a[inn, :3] = KG.lab2rgb(lab)[inn]; lift(B, m, .285, .4)
    # 河床：桥洞漏下来的太阳一大片一大片，桥墩的影子朝着人斜过来
    d = np.maximum(D, 0); s = np.zeros(X.shape)
    for a, b in PIER: s = np.maximum(s, np.clip((np.minimum(X - a + d * .5 , b + d * .9 - X) + 4 * bn(X, Y, 19, 4, 807)) / 5 + .5, 0, 1))
    for x in (8800, 8918, 9112, 9216, 9302, 9402, 9566, 9668): o = (x - 8980) / 260; s = np.maximum(s, .62 * ((np.abs(X - x - o * d + 1.2 * bn(X, Y, 9, 4, 808)) < 2.6 + .03 * d) & (bn(X, Y, 23, 5, x) > -.4)))      # 木柱的细影子
    s = np.where(X < 8752, np.clip((8700 - X) / 60, 0, 1) * .55, s); k = sun_ & (np.round(s * 3) > 0); shade(B, k, np.round(s * 3) / 3 * .40); lift(B, k, .33, .4); lab = KG.rgb2lab(B.a[k][:, :3]); lab[:, 1] += (.036 - lab[:, 1]) * .8; lab[:, 2] += (.036 - lab[:, 2]) * .8; B.a[k, :3] = KG.lab2rgb(lab)
    q = m & (X < 8760) & (Y < g_[None] + 5); t = np.clip((X - 8400) / 330, 0, 1); L(B, q, np.where(Y == g[None], .66 + .20 * t, .40 + .12 * t + .03 * bn(X, Y, 9, 4, 809)), STONE, 0)      # 台阶：踏面一线亮，下面是土色
    if room.any(): cistern(B, room, ct, cf)
    return m | room
def cave(X, Y):
    x = X[0]; f = np.round(at(CIS, x)); c = 1566 + 7 * wave(x, 120, 820) + 3 * wave(x, 31, 821) + 1.2 * wave(x, 9, 822) - 10 * np.exp(-((x - 9620) / 120) ** 2); lft = 9352 + 5 * wave(Y, 40, 823) + 30 * np.clip((1606 - Y) / 40, 0, 1) ** 2; R = (Y >= c[None]) & (Y < f[None]) & (X > lft)
    for w in (9450, 9900): R |= (np.abs(X - w + 1.2 * wave(Y, 33, 824)) < 13.5) & (Y >= at(BED, x)[None]) & (Y < f[None])
    return R, c, f
def cistern(B, R, ct, cf):
    """水窖：整个集市喝的水。暗青绿，井口下来一柱光，照在水上，水里是倒过来的墙和光柱。"""
    X, Y = B.X, B.Y; G_ = KG.ramp([(.24, .022, 185), (.30, .028, 180), (.37, .034, 172), (.45, .040, 160), (.56, .046, 140), (.70, .056, 112), (.85, .060, 96), (.95, .035, 92)], 32); V = lambda l: (np.asarray(l) - .24) / .71
    def wall(X, Y):
        l = .335 + .02 * (bn(X, Y, 130, 40, 830) > .1) - .02 * (bn(X, Y, 90, 30, 831) > .25) - .03 * np.clip(1 - (Y - ct[None]) / 22, 0, 1)
        for w in (9450, 9900):
            u = (X - w) / (12.5 + .20 * np.maximum(Y - 1500, 0)); core = np.clip(1.15 - np.abs(u) ** 2, 0, 1) * (np.abs(u) < 1.05); a = np.where(Y < ct[None], .36, .20) * core; l = l + np.floor(a * 9) / 9 + np.floor(.10 * np.exp(-((X - w) / 90) ** 2) * 6) / 6 * (Y > ct[None])
        return l
    wl = wall(X, Y); B.idx(R, np.clip(V(wl), 0, .99), G_, 2); up = R & (Y < 1540 + 4 * bn(X, Y, 9, 9, 825)); lab = KG.rgb2lab(B.a[up][:, :3]); w_ = np.round(np.clip((1545 - Y[up]) / 95, 0, 1) * 5) / 5; lab[:, 0] += .03 * w_; lab[:, 1] += (.030 - lab[:, 1]) * w_; lab[:, 2] += (.050 - lab[:, 2]) * w_; B.a[up, :3] = KG.lab2rgb(lab); jo = R & (bn(X, Y, 80, 30, 832) > .3) & ((np.mod(Y + 2 * wave(X, 50, 833), 19) < 1) | (np.mod(X + 37 * np.floor((Y + 2 * wave(X, 50, 833)) / 19), 53) < 1)); B.a[jo, :3] = (B.a[jo, :3] * .86).astype(np.uint8)
    # 左头一个石拱口，往里通暗渠
    y1 = float(at(CIS, 9374)); u = np.hypot(X - 9374, np.minimum(Y - (y1 - 27), 0)) + .5 * bn(X, Y, 7, 7, 839); z = R & (u < 17) & (Y < y1); B.idx(z, np.clip(V(np.where(u < 13, .262, .42 + .06 * (bn(X, Y, 8, 8, 829) > .1))), 0, .99), G_, 0)
    # 地面和水：走的线上是一道湿石沿，水在石沿前头
    f = cf[None]; e = (Y >= f) & (Y < f + 5) & (X > 9352); B.idx(e, np.clip(V(np.where(Y < f + 1, .60, .42) + .16 * np.exp(-((X - 9450) / 34) ** 2) + .16 * np.exp(-((X - 9900) / 34) ** 2)), 0, .99), G_)
    a = np.clip((X[0] - 9382) / 70, 0, 1); top = cf + 5 + np.round(1.5 * wave(X[0], 40, 834)); bot = cf + 5 + np.round(34 * a ** .6 + 2 * wave(X[0], 50, 835)); W = (Y >= top[None]) & (Y < bot[None]) & (X > 9380); z = Y - top[None]; rx = X + np.round(1.8 * bn(X * .2, Y, 9, 3.2, 836) * (1 + z / 12)); l = wall(rx, f - 6 - z * 1.7) - .03 - .0012 * z; l = l + .10 * ((bn(X, Y * 4, 40, 9, 837) > .52) & (z > 2)); B.idx(W, np.clip(V(l), 0, .99), G_, 1); B.put(W & (z < 1) & (bn(X, 0 * Y, 17, 9, 838) > -.2), G_[20]); s = (Y >= bot[None]) & (Y < bot[None] + 3) & (X > 9380); B.put(s, STONE[4]); return W
# ---------------------------------------------------------------- 桥洞后头
def valley(B):
    """近一点的后头（跟着桥走）：对面一道低低的沙岸，几块卧着的大石头，边上淡。"""
    X, Y = B.X, B.Y; xs = B.xs; bed = at(BED, xs); t = bed - 26 - 11 * wave(xs, 210, 840) - 5 * wave(xs, 61, 841) - 1.5 * wave(xs, 13, 842); m = (Y >= t[None]) & (Y < bed[None] + 3); d = Y - t[None]; L(B, m, .70 - .0032 * d + .02 * (bn(X, Y, 90, 9, 843) > .2) + .05 * (d < 1.5), STONE, 2)
    for x, w, h, k in ((8836, 46, 20, 1), (9140, 34, 26, 2), (9372, 62, 24, 3), (9596, 40, 15, 4)):
        y = np.interp(x, xs, bed) - 8; u = (X - x) / w; tp = y - h * np.clip(1 - np.abs(u) ** 2.6, 0, 1) - 2 * wave(X, 21, 850 + k) - wave(X, 6, 860 + k); q = (np.abs(u) < 1) & (Y >= tp) & (Y < y + 9 * (1 - u * u)); L(B, q, .60 - .05 * (u + .3 * bn(X, Y, 20, 12, 870 + k) > .15) + .13 * (Y - tp < 1.6), STONE, 2)
FAR = dict(v=(.55, .82), cam=(8790, 1200))              # 屏幕位置 = 图上位置 - (镜头 - cam) * v；图的左上角在 cam 时屏幕的哪儿由 位置.json 写
def river(w, h, ox, oy):
    """最远的河谷：一层一层的台地，越远越贴着天色。干河弯弯地走远，两三道亮。只留外轮廓，里头几乎没有对比。"""
    B = Board(ox, oy, w, h); X, Y = B.X, B.Y; xs = B.xs; hz = 1322
    def mesa(c, a, b, hgt, base, l, s, step=9):
        u = np.where(xs < c, (c - xs) / a, (xs - c) / b); u = u + .05 * wave(xs, 19, s) + .02 * wave(xs, 6, s + 4); p = np.interp(u, [0, .62, .66, .80, .83, 1.25], [1, .97, .70, .64, .36, 0]); t = base - hgt * p - .035 * hgt * wave(xs, 70, s + 5) * (p > .3) - 1.6 * wave(xs, 17, s + 1) - 1.0 * wave(xs, 5, s + 2); m = (Y >= t[None]) & (Y < base + 40) & (u[None] < 1.25); d = Y - t[None]; rib = .6 * ln(X + .15 * (Y - base) * wave(X, 60, s), 26, s + 3); L(B, m, l - .014 * (rib > .12) + .03 * (d < 1.4) - .012 * (d > hgt * .45), STONE, 2)
    for a in ((ox + 120, 300, 110, 120, hz, .835, 900, 13), (ox + 690, 90, 330, 96, hz, .83, 910, 11), (ox + 1180, 160, 200, 150, hz, .835, 920, 14)): mesa(*a)
    for a in ((ox - 40, 90, 190, 104, hz + 8, .765, 930, 12), (ox + 505, 54, 38, 74, hz + 6, .77, 940, 9), (ox + 960, 200, 92, 112, hz + 8, .76, 950, 12)): mesa(*a)
    g = hz + 4 + 2 * wave(xs, 160, 960); m = Y >= g[None]; d = Y - g[None]; p = 40 * np.log1p(np.maximum(d, 0) / 16); c = ox + 640 + 210 * np.sin(p / 21.) + 60 * wave(p, 30, 961); wd = 5 + d * .55; l = .80 - .0011 * d - .025 * (bn(X, p, 120, 9, 962) > .15); riv = np.abs(X - c) < wd * (1 + .3 * bn(X, p, 30, 5, 963)); l = np.where(riv & (bn(X, p, 90, 3.2, 964) > -.05), .838, l); L(B, m, l, STONE, 2); return B
# ---------------------------------------------------------------- 木头
def timber(B, m, l, seed, along='x'):                   # 一根旧木头：顺着纹有两三道深浅，朝天的边接到光
    X, Y = B.X, B.Y; g = bn(X, Y, 37, 2.2, seed) if along == 'x' else bn(X, Y, 2.2, 37, seed); L(B, m, l + .020 * (g > .25) - .022 * (g < -.35), WOOD, 0)
def post(B, x, y0, y1, w, seed, l=.345):
    c = x + .9 * wave(B.Y, 110, seed) + .4 * wave(B.Y, 23, seed + 1); m = (np.abs(B.X - c + .5) < w / 2 + .5 * (wave(B.Y, 40, seed + 2) > .4)) & (B.Y >= y0) & (B.Y < y1); timber(B, m, l, seed, 'y'); e = m & ~np.roll(m, 1, 1); L(B, e, l + .13, WOOD, 0); r = m & ~np.roll(m, -1, 1); L(B, r, l - .035, WOOD, 0)
def brace(B, x0, y0, x1, y1, w, seed, l=.33):
    n = math.hypot(x1 - x0, y1 - y0); u = ((B.X - x0) * (x1 - x0) + (B.Y - y0) * (y1 - y0)) / n; v = ((B.Y - y0) * (x1 - x0) - (B.X - x0) * (y1 - y0)) / n; m = (u > 0) & (u < n) & (np.abs(v + .7 * wave(u, 30, seed)) < w / 2); L(B, m, l, WOOD, 0); e = m & ~np.roll(m, 1, 0); L(B, e, l + .10, WOOD, 0)
def deck(B, P, seed, l=.37, over=3):
    """一条木板路：P 是走的线。板子一头一头长短不齐，底下一根梁，梁头几个。"""
    X, Y = B.X, B.Y; x0, x1 = P[0][0] - over, P[-1][0] + over; g = np.round(np.interp(X, [p[0] for p in P], [p[1] for p in P])); d = Y - g; i = (X >= x0) & (X <= x1); r = np.random.default_rng(seed); e = [x0]
    while e[-1] < x1: e.append(e[-1] + r.uniform(9, 26))
    e = np.array(e); k = np.searchsorted(e, X, 'right'); jt = np.abs(X - e[np.clip(k - 1, 0, len(e) - 1)]) < 1; th = 4 + (cellrand(k, 1, seed) > .62); m = i & (d >= 0) & (d < th) ; L(B, m, np.where(d < 1, .78, np.where(d < 2, .56, l + .05 * (cellrand(k, 2, seed) - .5))) - .10 * (jt & (d >= 1)), WOOD, 0); b = i & (X > x0 + 4) & (X < x1 - 4) & (d >= 4) & (d < 9); timber(B, b & ~m, l - .07, seed + 1)
    for x in np.arange(x0 + 14, x1 - 8, 1):
        if float(cellrand(int(x) % 61, seed % 61, 990)) > .986: q = (np.abs(X - x) < 2.6) & (d >= 7) & (d < 12); L(B, q, l - .03, WOOD, 0)
def steps(B, P, n, seed, l=.36):
    """木楼梯：一块块踏板，走的线从每级正中过；一根斜梁托着，底下没有踢板，看得穿。"""
    X, Y = B.X, B.Y; a, b = P[0], P[-1]; x0, x1 = min(a[0], b[0]), max(a[0], b[0]); g = np.interp(X, sorted([a[0], b[0]]), [a[1], b[1]] if a[0] < b[0] else [b[1], a[1]]); s = np.broadcast_to(stair(sorted([a, b]), B.xs, n, seed)[None], X.shape); i = (X >= x0) & (X < x1); beam = i & (Y > g + 6) & (Y < g + 15); timber(B, beam, l - .05, seed); e = beam & ~np.roll(beam, 1, 0); L(B, e, l + .02, WOOD, 0)
    k = np.cumsum(np.pad(np.diff(s[0]), (1, 0)) != 0); d = Y - s; w = i & (d >= 0) & (d < 3 + (cellrand(k, 3, seed) > .7)[None]); L(B, w, np.where(d < 1, .76, l + .06), WOOD, 0)
    for q in np.unique(k): c = np.nonzero(k == q)[0]; o = i & (d >= 3) & (Y < g + 8) & (np.abs(X - B.xs[c].mean()) < 2.2) & np.isin(X, B.xs[c]); L(B, o, l - .05, WOOD, 0)
def ladder(B, x, y0, y1, seed, l=.47, w=6):
    X, Y = B.X, B.Y; c = x + .8 * wave(Y, 70, seed); i = (Y >= y0) & (Y < y1); r = np.random.default_rng(seed); y = y0 + 5
    while y < y1 - 3: q = (np.abs(X - c) < w) & (np.abs(Y - y - .06 * (X - c) * r.uniform(-1, 1)) < 1); L(B, q & i, np.where(Y < y, l + .10, l - .03), WOOD, 0); y += r.uniform(7.2, 9.4)
    for s in (-1, 1): m = i & (np.abs(X - c - s * w) < 1.1); L(B, m, l + .015 * s * -1, WOOD, 0); L(B, m & (X - c - s * w < 0), l + .09, WOOD, 0)
def woods(B):
    X, Y = B.X, B.Y; W = lambda *n: line(*n); bd = lambda x: float(at(BED, x)) + 1
    # 后头先画：柱子一直落到河床。间距有松有紧
    for x, y, w, s in ((8800, 1100, 7, 1001), (8918, 1100, 6, 1004), (9112, 1100, 7, 1010), (9402, 1100, 7, 1013), (9668, 1032, 7, 1016), (9566, 1062, 6, 1019)): post(B, x, y, bd(x), w, s)
    for a in ((8800, 1136, 8826, 1105, 4, 1031), (8800, 1140, 8778, 1105, 4, 1032), (9112, 1140, 9142, 1105, 4, 1033), (9402, 1146, 9372, 1105, 4, 1034), (9402, 1136, 9426, 1105, 4, 1035), (9668, 1066, 9642, 1035, 4, 1036), (8918, 1138, 8942, 1105, 4, 1037)): brace(B, *a)
    for x, y, w, s in ((8812, 972, 5, 1040), (8952, 972, 6, 1043), (9044, 972, 5, 1046)): post(B, x, y, 1100, w, s)
    brace(B, 8812, 1000, 8836, 974, 3, 1048); brace(B, 9044, 1002, 9020, 974, 3, 1049)
    for x, s in ((9216, 1051), (9302, 1054)): post(B, x, 1272, bd(x), 7, s)
    brace(B, 9302, 1306, 9276, 1274, 4, 1057)
    steps(B, [(9064, 968), (9196, 1098)], 15, 1060); steps(B, [(8680, 1136), (8730, 1098)], 6, 1061); steps(B, [(9700, 1028), (9760, 1068)], 6, 1062); steps(B, [(9518, 1098), (9600, 1028)], 10, 1063); steps(B, [(9040, 1418.0), (9200, 1268)], 18, 1064); steps(B, [(9320, 1268), (9518, 1098)], 22, 1065); steps(B, [(9330, 751.6), (9600, 1028)], 31, 1066)
    deck(B, [(8534, 1136), (8680, 1136)], 1070); deck(B, [(8490, 1153), (8534, 1136)], 1071, over=0); deck(B, [(8730, 1098), (9518, 1098)], 1072); deck(B, [(8784, 968), (9064, 968)], 1073); deck(B, [(9200, 1268), (9320, 1268)], 1074); deck(B, [(9600, 1028), (9700, 1028)], 1075); deck(B, [(9760, 1068), (10032, 1068)], 1076); deck(B, [(9700, 1248), (9824, 1248)], 1077)
    for x, s in ((9716, 1081), (9812, 1084)): brace(B, x, 1282, x + (12 if x < 9750 else -12), 1254, 4, s)
    # 吊在桥外头的糖水铺：两根绳子，一块板
    for x in (8580, 8700): m = (np.abs(X - x - .8 * wave(Y, 60, x)) < 1) & (Y > at(ST, B.xs)[None] + 12) & (Y < 953); L(B, m, .47, WOOD, 0); q = (np.abs(X - x) < 4) & (np.abs(Y - at(ST, B.xs)[None] - 13) < 3); L(B, q, .30 + .18 * (Y < at(ST, B.xs)[None] + 11), WOOD, 0)
    deck(B, [(8576, 952), (8704, 952)], 1078, l=.40, over=0)
    # 街上三个口子：活板掀着，底下一架梯子
    for x in (8616, 9000): g = float(at(ST, x)); q = (np.abs(X - x) < 10) & (Y >= g + 2) & (Y < g + 13); L(B, q, .25, STONE, 0); q = (np.abs(X - x) < 12) & (Y >= round(g)) & (Y < round(g) + 3); L(B, q, np.where(Y < round(g) + 1, .74, .46), WOOD, 0)
    for x, a, b, s in ((8616, 783, 952, 1091), (8680, 952, 1136, 1092), (9000, 768, 968, 1093), (9784, 1068, 1248, 1094), (9720, 1248, 1415, 1095)): ladder(B, x, a, b, s)
    # 牲口棚、草料包、井架
    post(B, 8862, 1336, bd(8862), 6, 1101); post(B, 8932, 1340, bd(8932), 5, 1104); post(B, 9004, 1336, bd(9004), 6, 1107); deck(B, [(8852, 1336), (9012, 1336)], 1108, l=.40); q = (X > 8850) & (X < 9014) & (Y >= 1340) & (Y < 1350 + 3.5 * bn(X, 0 * Y, 13, 9, 1109) + 2 * wave(X, 5, 1110)); L(B, q, .50 - .012 * (Y - 1340) + .02 * (bn(X, Y, 2.5, 9, 1111) > .2), WOOD, 0); m = (X > 8860) & (X < 9006) & (np.abs(Y - 1386 - .5 * wave(X, 50, 1112)) < 1.6); timber(B, m, .34, 1113)
    for a, b, k in ((8792, 8818, 1), (8816, 8845, 2)): bt = np.round(at(BED, B.xs))[None] + 1; q = (X >= a - 1.2 + 1.2 * wave(Y, 9, k)) & (X < b + 1.3 + 1.2 * wave(Y, 9, k + 5)) & (Y >= 1374) & (Y < bt); L(B, q, .54 - .05 * (X > (a + b) / 2 + 4) + .03 * (bn(X, Y, 9, 2, 1115 + k) > .2) - .04 * (np.abs(Y - 1386 - 7 * k + 8) < 1) + .22 * (Y < 1375), WOOD, 0)
    for x, s in ((9428, 1121), (9474, 1124)): post(B, x, 1398, bd(x), 5, s)
    m = (np.abs(X - 9451) < 31) & (Y >= 1394) & (Y < 1399); L(B, m, np.where(Y < 1395, .74, .36), WOOD, 0); m = (np.abs(X - 9450) < 25 - 5 * np.clip((1424 - Y) / 4, 0, 1)) & (Y >= 1419) & (Y < np.round(at(BED, B.xs))[None] + 1) & (np.abs(X - 9450) > 13); L(B, m, np.where(Y < 1420.5, .74, .47 - .05 * (X > 9450)), STONE, 0); ladder(B, 9450, 1431, 1652, 1096, l=.50)
def trim(B): B.a[(B.Y > np.where(B.xs < 8760, 9e3, np.round(at(BED, B.xs)) + 1)[None]) & ~cave(B.X, B.Y)[0]] = 0      # 木头不扎进地里
def go(x0=X0, x1=X1):
    SC.mkdir(exist_ok=True); w, h = x1 - x0, Y1 - Y0; A = Board(x0, Y0, w, h); bridge(A); C = Board(x0, Y0, w, h); land(C); m = C.a[..., 3] > 0; A.a[m] = C.a[m]; Image.fromarray(A.a).save(SC / 'main.png')
    A = Board(x0, Y0, w, h); woods(A); trim(A); Image.fromarray(A.a).save(SC / 'lower.png'); A = Board(x0, Y0, w, h); valley(A); Image.fromarray(A.a).save(SC / 'cliff.png'); Image.fromarray(river(1360, 330, 8420, 1160).a).save(SC / '河谷.png')
def sky():
    import importlib.util; f = HERE_.parent / '把关/拼屏.py'; sys.path.insert(0, str(f.parent)); av = sys.argv; sys.argv = av[:1]; sp = importlib.util.spec_from_file_location('拼屏_', f); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K); sys.argv = av; return K
_H = {}
def houses(im, cx, cy, names):                          # sand-houses 的样张：只借来看配不配，不拷
    if not _H:
        sys.path.insert(0, str(HERE_.parent / '沙漠房子')); av = sys.argv; sys.argv = av[:1]; import 集市_一屏 as Q; sys.argv = av; _H['Q'] = Q; _H['L'] = Q.层表()
    Q = _H['Q']
    for n, h, air, rim, s in _H['L']:
        if n in names: t = Image.fromarray(Q.图(h, air, rim)); im.paste(t, (h.x0 - cx, h.y0 - cy), t)
def shot(K, cx, cy, ox=None, oy=None, h=0):
    im = Image.new('RGBA', (480, 270)); K.S.ids = np.zeros((270, 480), int); K.S.mode = '露天'; K.backdrop(im, 6830, 181); a = np.array(im)[:, :420]; a = np.pad(a, ((0, 0), (0, 60), (0, 0)), 'reflect'); a[150:] = a[149:150]; im = Image.fromarray(a); p = lambda n: Image.open(SC / f'{n}.png'); put = lambda t, x, y: im.paste(t, (int(x), int(y)), t)
    put(p('河谷'), 8420 - 8790 - round((cx - 8790) * .55), 1160 - 1200 - round((cy - 1200) * .82)); [put(p(n), X0 - cx, Y0 - cy) for n in ('cliff',)]
    if h: houses(im, cx, cy, ('后排', '后摊', '大篷', '糖铺', '布庄', '长布', '晾架'))
    [put(p(n), X0 - cx, Y0 - cy) for n in ('main', 'lower')]
    if h: houses(im, cx, cy, ('棚架', '货', '条纹棚', '小罐', '大罐'))
    if ox: t = K.D.octo_lit(); t = t if hasattr(t, 'getbbox') else Image.fromarray(np.asarray(t).astype(np.uint8)); im.alpha_composite(t, (ox - cx - 48, max(0, round(oy) - cy - 61)))
    return im.convert('RGB')
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == '画': go(*map(int, A[1:3]))
    if A[0] == '看':
        K = sky(); R = []
        for q in A[1:]: v = [int(float(z)) for z in q.split(',')]; v += [None] * (4 - len(v)) if len(v) < 4 else []; R.append(shot(K, *v)); R[-1].save(SC / f'{len(R) - 1}.png')
        n = 2; W = Image.new('RGB', (n * 964, -(-len(R) // n) * 544)); [W.paste(r.resize((960, 540), 0), (i % n * 964, i // n * 544)) for i, r in enumerate(R)]; W.save(SC / '看.png')
    if A[0] == '全': T = Image.new('RGBA', (X1 - X0, Y1 - Y0), (240, 208, 170, 255)); [T.alpha_composite(Image.open(SC / f'{n}.png')) for n in ('cliff', 'main', 'lower')]; T.convert('RGB').save(SC / '看.png')
    if A[0] == '交':
        O = CLOUD / 'art/sand_town/逆光/集市/西半'; O.mkdir(parents=True, exist_ok=True); [(O / f'{n}.png').write_bytes((SC / f'{n}.png').read_bytes()) for n in ('河谷', 'cliff', 'main', 'lower')]
        (O / '位置.json').write_text(json.dumps({'说明': '集市老桥的西半条，样张，等主对话看过；整座画完再切成 sand_ji_ 各块，先别接。坐标 = 集市.json 的世界坐标。从后往前：天、河谷、cliff、（房子）、main、lower、（摊子、人）', 'cliff、main、lower': {'左上角': [X0, Y0], '速': [1, 1]}, '河谷': {'速': FAR['v'], '说明': '屏幕位置 = 屏 - round((镜头 - 镜头0) * 速)', '镜头0': FAR['cam'], '屏': [8420 - 8790, 1160 - 1200]}}, ensure_ascii=False, indent=1))
    if A[0] == '查':                                    # 走的线每一列踩着的那一格是不是实的、上头一格是不是空的；半透明；太黑
        m, w = [np.array(Image.open(SC / f'{n}.png')) for n in ('main', 'lower')]; print('半透明', [int(((q[..., 3] > 0) & (q[..., 3] < 255)).sum()) for q in (m, w)]); L_ = KG.rgb2lab(m[m[..., 3] > 0][:, :3])[:, 0]; print('main 最暗', round(float(L_.min()), 3), '1% 处', round(float(np.percentile(L_, 1)), 3), '中间', round(float(np.median(L_)), 3)); un = (m[..., 3] | w[..., 3]) > 0; bad = 0
        for p in J['paths']:
            q = p['points']; xs = np.arange(math.ceil(max(min(a[0] for a in q), X0)), math.floor(min(max(a[0] for a in q), X1 - 1)) + 1)
            if p['kind'] == 'ladder' or len(xs) < 2 or min(a[1] for a in q) < Y0 or (p['kind'] == 'platform' and max(a[1] for a in q) < 750): continue
            y = np.interp(xs, *zip(*(q if q[0][0] < q[-1][0] else q[::-1]))); tol = 8 if p['kind'] == 'stairs' else 1; off = []
            for x, v in zip(xs, y):
                c = un[:, x - X0] if p['kind'] != 'platform' else w[:, x - X0, 3] > 0; r = [d for d in range(-tol, tol + 1) if 0 <= round(v) + d - Y0 < len(c) and c[round(v) + d - Y0]]; off.append(99 if not r else 0)
            if max(off): bad += 1; print('没踩着', p['a'], p['b'], p['kind'], sum(o > 0 for o in off), '列')
        print('走线不对的', bad)
