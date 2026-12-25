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
ST = line('桥头岔', '桥头棚梯脚', '棚梯脚', '活板一', '接缝1430_611', '糖铺梯脚', '活板二', '横梁梯脚', '大台阶口', '接缝2455_572', '鼓楼踏脚', '下货口', '活板三', '接缝3540_586', '菜铺梯脚', '茶馆台阶口', '东桥头岔')
SL = line('桥头岔', '坡中台', '接缝1430_1117', '坡脚'); BED = line('坡脚', '牲口市口', '水井', '接缝2455_1251', '墩梯脚', '小井', '药台梯脚', '驴坡脚', '水窖坡顶', '接缝3540_1254', '旧货滩东', '东坡脚'); CIS = line('窖水路口', '井底', '接缝2455_1480', '小井底', '窖坡脚')
SR = line('东桥头岔', '东坡中台', '东坡脚')[::-1]; WB = line('西口', '车棚梯脚', '水铺梯脚', '桥头岔'); EB = line('东桥头岔', '接缝4700_687', '仓棚梯脚', '菜窖口', '东口'); PIT = line('水窖坡顶', '窖坡脚')[::-1]
X0, X1, Y0, Y1 = 7200, 12800, 540, 1808; A0, A1, A2, A3 = 8130, 8760, 11260, 11870      # 西岸 | 西坡 | 河床 | 东坡 | 东岸
def ground(xs, step=False):                             # 每一列地面在哪：岸上走街，坡上走坡，中间是河床
    f = (lambda P, n, sd: stair(P, xs, n, sd)) if step else (lambda P, n, sd: at(P, xs)); return np.where(xs < A0, at(WB, xs), np.where(xs < A1, f(SL, 62, 801), np.where(xs <= A2, at(BED, xs), np.where(xs < A3, f(SR, 47, 1801), at(EB, xs)))))
# 一条颜色：第几档就是多亮（OKLab 的 L 从 .20 到 .92，每档 .02）
STONE = KG.ramp([(.20, .040, 24), (.28, .050, 30), (.36, .056, 36), (.44, .060, 43), (.52, .066, 50), (.60, .072, 56), (.68, .078, 62), (.76, .078, 68), (.84, .066, 76), (.92, .046, 86)], 37)
WOOD = KG.ramp([(.20, .030, 30), (.28, .036, 38), (.36, .042, 46), (.44, .048, 52), (.52, .054, 58), (.60, .060, 62), (.68, .066, 66), (.76, .070, 70), (.84, .062, 78), (.92, .046, 86)], 37)
def L(B, m, l, pal=STONE, c=1): B.idx(m, (np.asarray(l) * np.ones(B.X.shape) - .20) / .72 + .5 / 37, pal, c)
def lift(B, m, lo=.27, k=.45):                          # 太暗的往上托：低于 lo 的差只留 k 成
    q = m & (B.a[..., 3] > 0); lab = KG.rgb2lab(B.a[q][:, :3]); l = lab[:, 0]; lab[:, 0] = np.where(l < lo, lo - (lo - l) * k, l); B.a[q, :3] = KG.lab2rgb(lab)
def soft(a, n): return np.convolve(np.pad(a, n, 'edge'), np.ones(2 * n + 1) / (2 * n + 1), 'valid')
ARCH = [dict(c=(a['x0'] + a['x1']) / 2, r=(a['x1'] - a['x0']) / 2, t=a['top']) for a in J['arches']]
# 东边三个拱不照 json 的一样大：第五个塌过，补成一个小的；第六个最大，一屏装不下；第七个瘦一点
OLD5 = ARCH[4]; ARCH[4] = dict(c=10482, r=116, t=1002); ARCH[5] = dict(c=11052, r=248, t=812); ARCH[6] = dict(c=11458, r=106, t=1004); PIERS = J['piers'][:5] + [[11326, 52]]
def old5(X, Y): return np.hypot(X - OLD5['c'], np.minimum(Y - OLD5['t'] - OLD5['r'], 0)) - OLD5['r'] + 1.1 * bn(X, Y, 23, 23, 704) + .7 * bn(X, Y, 7, 7, 724)      # 从前那个大拱的边
def fill5(X): u = np.floor((X + 5 * wave(X, 40, 1701)) / 21); return np.interp(X, [10400, 10456, 10492, 10530, 10590, 10640, 10720], [832, 840, 862, 890, 926, 958, 972]) + 9 * (cellrand(u, 1, 1702) - .5) + 3 * wave(X, 9, 1703)      # 补的墙没补到顶，斜着塌下去一道
def hole(X, Y):                                         # 离最近的桥洞边多远：洞里是负的
    d = np.full(X.shape, 1e3)
    for i, a in enumerate(ARCH):
        cy = a['t'] + a['r']; up = np.hypot(X - a['c'], np.minimum(Y - cy, 0)) - a['r']; up = up + 1.1 * bn(X, Y, 23, 23, 700 + i) + .7 * bn(X, Y, 7, 7, 720 + i); d = np.minimum(d, up)
    d = np.minimum(d, np.maximum(old5(X, Y), Y - fill5(X)))
    return d
def foot(X, Y, bed):                                    # 桥墩的脚：宽出去一圈，上沿磨圆
    d = np.full(X.shape, 1e3)
    for k, (x, w) in enumerate(PIERS): t = 1364 + 2 * wave(X, 31, 740 + k); s = np.abs(X - x) - w / 2 - 9 * np.clip((Y - t) / 7, 0, 1) ** .6 - 2 * np.clip((Y - t - 22) / 30, 0, 1); d = np.minimum(d, np.where(Y >= t, s, 1e3))
    return d
def bridge(B):
    X, Y = B.X, B.Y; xs = B.xs; st = np.round(at(ST, xs)); bed = ground(xs); on_ = ((xs >= A0) & (xs <= A3))[None]; D = Y - st[None]; h = hole(X, Y); f = foot(X, Y, bed); m = (D >= 0) & ((h > 0) | (f < 0)) & (Y < bed[None] + 6) & on_
    # 大块明暗：上面被街压着最沉，越往下、越挨着桥洞越让天光照亮一点
    low = np.clip((Y - 820) / 420, 0, 1); q = bn(X, Y, 250, 120, 750) + .30 * bn(X, Y, 60, 34, 751) + .12 * bn(X, Y, 13, 9, 752); big = np.where(q > .22, .022, np.where(q < -.30, -.020, 0)); import 集细; l = .356 + .030 * low + 集细.块面(B, D, h)
    glow = np.exp(-np.maximum(h, 0) / 15); l = l + np.floor(.075 * glow * 5 + .5) / 5
    # 石头：一层一层，绝大多数缝已经磨平，只在几处成堆地露出来
    v = Y - (st - 760)[None] * np.clip(1 - D / 260, 0, 1) + 1.6 * bn(X, Y, 90, 30, 753); r = np.random.default_rng(754); e = np.cumsum(np.r_[772, r.uniform(21, 38, 40)]); i = np.clip(np.searchsorted(e, v) - 1, 0, 39); jw = 58 + 62 * cellrand(i, 3, 755); jx = X + 900 * cellrand(i, 5, 756) + 1.3 * bn(X, Y, 9, 14, 757); j = np.floor(jx / jw); fx = jx - j * jw; fy = v - e[i]; bk = cellrand(j, i, 758)
    see = bn(X, Y, 150, 74, 759) + .35 * bn(X, Y, 37, 21, 760); on = see > .30; l = l + np.where(on, (bk - .5) * .034, 0); hb = (fy < 1) & (bn(X, 9. * i, 19, 9, 761) > -.25) & on; vb = (fx < 1) & (fy > 1) & (bn(9. * j, Y, 9, 13, 762) > -.35) & on; l = l - .042 * (hb | vb) + .026 * ((fy >= 1) & (fy < 2) & on & ~vb & (bn(X, 9. * i, 23, 9, 763) > .05))
    chip = on & (np.minimum(fx, jw - fx) < 3.4) & (np.abs(fy - 1) < 3) & (bk > .72); l = l - .03 * chip
    # 拱圈：一圈大石头，只比墙亮一点；里头退进去一层，是暗的，看得出桥有多厚
    ring = np.zeros(X.shape, bool)
    for k, a in enumerate(ARCH):
        cy = a['t'] + a['r']; th = np.arctan2(X - a['c'], cy - Y); n = 27 if a['r'] > 240 else 23 if a['r'] > 200 else 13; g = (th / np.pi + .5) * n + .22 * wave(th * 40, 9, 770 + k); s = np.floor(g); R = 19 + 5 * cellrand(s, k, 771); z = (Y < cy + 4) & (h > 0) & (h < R) & (np.abs(np.hypot(X - a['c'], Y - cy) - a['r'] - h) < 6); ring |= z; w = (g - s) * np.pi * a['r'] / n
        l = np.where(z, .383 + .035 * low + (cellrand(s, k, 772) - .5) * .036 + np.floor(.085 * glow * 5 + .5) / 5 * .9, l); l = l - .055 * (z & (w < 1.1) & (cellrand(s, k, 773) > .42)) - .035 * (z & (h > R - 1.2) & (bn(X, Y, 17, 17, 774) > -.3))
    # 塌过又补的那一段：旧拱圈还留在墙里，圈里头是后来拿小石头填的，颜色浅一点，越靠旧圈越看得出来
    o5 = old5(X, Y) if xs[0] < 10800 and xs[-1] > 10200 else np.full(X.shape, 9e3); F5 = (o5 < 0) & (h > 0); cy = OLD5['t'] + OLD5['r']; th = np.arctan2(X - OLD5['c'], cy - Y); g = (th / np.pi + .5) * 23 + .22 * wave(th * 40, 9, 774); sg = np.floor(g); z = (Y < cy + 4) & (o5 > 0) & (o5 < 19 + 5 * cellrand(sg, 4, 771)) & (cellrand(sg, 4, 1710) > .10); w = (g - sg) * np.pi * OLD5['r'] / 23; l = np.where(z, .392 + .035 * low + (cellrand(sg, 4, 772) - .5) * .05, l) - .055 * (z & (w < 1.1))
    vy = Y + 3 * bn(X, Y, 70, 30, 1711); ry = np.floor(vy / 11.5); jx = X + 60 * cellrand(ry, 2, 1712) + 1.5 * bn(X, Y, 7, 7, 1713); cw = 15 + 13 * cellrand(ry, 4, 1714); rx = np.floor(jx / cw); k5 = cellrand(rx, ry, 1715); near = np.exp(np.minimum(o5, 0) / 26) + .55 * (bn(X, Y, 60, 40, 1716) > .42) + .7 * np.exp(-np.abs(Y - fill5(X)) / 16); sm_ = F5 & (near > .42 + .3 * bn(X, Y, 21, 13, 1717))
    l = np.where(F5, .404 + .030 * low + big * .6 + np.floor(.06 * glow * 5 + .5) / 5, l) + sm_ * (k5 - .5) * .050 - .032 * (sm_ & (((vy - ry * 11.5) < 1.1) | ((jx - rx * cw) < 1.1))) - .050 * (F5 & (o5 > -4 - 2 * bn(X, Y, 17, 17, 1718)))
    top5 = F5 & (Y - fill5(X) < 3 + 1.4 * bn(X, Y, 9, 9, 1719)) & (Y >= fill5(X) - 1); l = np.where(top5, .60 - .05 * (bn(X, 0 * Y, 9, 9, 1720) > .1), l)
    dk = ~top5 & (h > 0) & (h < 8 + 1.6 * bn(X, Y, 29, 29, 775)); up_ = np.clip((Y - 850) / 200, 0, 1); l = np.where(dk, .475 + .035 * up_ + .02 * (bn(X, Y, 41, 41, 776) > .2), l) - .05 * ((h >= 8) & (h < 10))      # 拱肚子：河床的光从底下映上来，比墙亮
    # 几道大裂缝：从街面往下走，粗一段细一段
    for k, (x, y0, y1, s) in enumerate(((8716, 14, 176, .10), (9246, 40, 330, -.06), (9012, 12, 92, .34), (9512, 10, 88, -.30), (8398, 30, 150, .22), (9762, 60, 420, .03), (10574, 9, 92, .20), (10452, 24, 78, -.42), (10338, 40, 210, -.10), (11318, 26, 250, .06), (10898, 14, 40, .30), (11700, 12, 60, -.3), (11604, 30, 170, .12), (8250, 8, 40, .3))):
        c = x + s * D + 7 * wave(Y, 47, 780 + k) + 2.6 * wave(Y, 13, 790 + k); w = np.maximum(1.4 + 1.1 * wave(Y, 31, 800 + k), .75) * np.clip((D - y0) / 12, 0, 1) * np.clip((y1 - D) / 40, 0, 1); z = (np.abs(X - c) < w) & (D > y0) & (D < y1); l = l - .075 * z + .030 * ((X - c >= w) & (X - c < w + 1.2) & (w > .8) & (D > y0) & (D < y1))
    for x, d0, a in ((10583, 34, .18), (10592, 66, .22), (10434, 50, -.36)):      # 裂缝上打的铁扒锔
        q = (np.abs(X - x) < 6.5) & (np.abs(D - d0 - a * (X - x)) < 1.1) | (np.abs(np.abs(X - x) - 6) < 1) & (D - d0 - a * (X - x) > -1) & (D - d0 - a * (X - x) < 4); l = np.where(q, .285, l)
    for k, (x, d0, n) in enumerate(((9868, 24, 120), (10772, 26, 210), (11622, 24, 90), (8330, 22, 70))):      # 街上的水嘴，底下一道旧水渍
        q = (np.abs(X - x - 1.5 * wave(Y, 40, 1730 + k)) < 3.5 + 1.5 * wave(Y, 23, 1735 + k) + (D - d0) * .02) & (D > d0) & (D < d0 + n + 20 * bn(X, 0 * Y, 3, 9, 1740 + k)); l = l - .026 * q; q = (np.abs(X - x) < 5) & (np.abs(D - d0 + 3) < 3.6); l = np.where(q, np.where(D < d0 - 5, .50, .36), l)
    # 从前涨过水：桥墩上一道一道淡淡的水印
    for y, a in ((1218, .020), (1262, .016), (1312, .024)): z = Y - y - 2.5 * wave(X, 60, y); l = l + a * ((z > 0) & (z < 17 + 5 * bn(X, 0 * Y, 30, 9, y + 1))) * (h > 5)
    F = f < 0; t = 1364 + 2 * wave(X, 31, 740); l = np.where(F, .385 + big * .7 + np.floor(.05 * np.exp(-np.maximum(-f, 0) / 8) * 5 + .5) / 5 - .05 * np.clip((Y - bed[None] + 10) / 12, 0, 1), l); up = F & ~np.roll(F, 1, 0); l = l - .05 * (F & (np.abs(Y - 1386 - 3 * wave(X, 50, 742)) < .6) & (bn(X, 0 * Y, 21, 9, 743) > -.1))
    # 街沿：挑出来一层厚石板，底下压一道影子
    lip = 13 + np.round(1.2 * wave(xs, 60, 744) + .8 * wave(xs, 17, 745)); l = l - .040 * ((D >= lip) & (D < lip + 6 + 3.5 * bn(X, 0 * Y, 44, 9, 746))) ; L(B, m, np.maximum(l, .272), STONE, 2)
    e1 = up & (bn(X, 0 * Y, 15, 9, 747) > -.35); B.put(e1, STONE[19]); B.a[..., 3] = np.where(m, 255, B.a[..., 3]); 集细.桥细(B, m, h, D)
    # 街面：晒着的一条。棚子和房子后头的地方暗一档，空当里最亮
    D = np.where(D >= 0, np.maximum(Y - at(ST, xs)[None] + .5, 0), D); sh = np.zeros(X.shape); XD = X - .9 * np.maximum(D, 0); rm = np.array([any(a['left'] - 2 <= x <= a['right'] + 2 for a in J['rooms'] if a['floor'] < 800) for x in xs])[None]
    for a, b in SHADE: sh = np.maximum(sh, np.minimum(XD - a, b - XD) + 3 * bn(X, D * 3, 17, 9, 748) > 0)
    z = (D >= 0) & (D < lip); sj = np.floor((X + 30 * cellrand(np.floor(X / 400), 1, 749)) / 47 + .3 * wave(X, 90, 764)); q = np.where(sh > .5, np.where(rm, .60, .70), .84) - .016 * D + .035 * bn(X, D * 3, 34, 9, 765) + (cellrand(sj, 2, 766) - .5) * .03
    q = np.where(Y == st[None], np.where(sh > .5, np.where(rm, .78, .86), .92), np.where(D < 2, q + .05, q)); s1 = np.pad(np.diff(sj, axis=1), ((0, 0), (1, 0))) != 0; q = q - .11 * (s1 & (D > 1)); under = D > lip * .70 + 1.2 * bn(X, 0 * Y, 13, 9, 767); q = np.where(under, .43 + .02 * bn(X, Y, 20, 5, 768) - .05 * (s1), q); L(B, z & m, q, STONE, 1)
    return m
SHADE = [(a['x'], a['x'] + a['w']) for a in J['shops'] if a['layer'] == '桥面'] + [(r['left'], r['right']) for r in J['rooms'] if r['floor'] < 800]
PIER = [(x - w / 2 - 9, x + w / 2 + 9) for x, w in PIERS] + [(10294, 10366), (10598, 10716)]
def land(B):
    """岸、坡、河床、底下的实土、水窖、菜窖。"""
    X, Y = B.X, B.Y; xs = B.xs; slope = ((xs >= A0) & (xs < A1)) | ((xs > A2) & (xs <= A3)); bank_ = (xs < A0) | (xs > A3); g = np.round(ground(xs, True)); g_ = ground(xs); D = Y - g[None]; m = D >= 0; room, ct, cf = cave(X, Y); pit = cellar(X, Y); m &= ~(room | pit); bedz = ~(slope | bank_)
    lip = np.where((xs < 8742) | (xs > 11278), 11 + 4 * wave(xs, 60, 802) + 2 * wave(xs, 15, 803), 37 + 7 * wave(xs, 160, 804) + 4 * wave(xs, 37, 805) + 1.5 * wave(xs, 9, 806)); lip = soft(lip, 5); KY = B.Y; B.Y = KY - 900; bank(B, np.where(slope, g_ - 6, g) - 900, lip + np.where((xs < 8742) | (xs > 11278), 6, 0), None, v0=.40, fall=.0011, bands_=SOLID); B.Y = KY; B.a[~m] = 0
    D = np.where(slope[None], Y - g_[None] + 4, D); sun_ = m & (D < lip[None]); inn = m & ~sun_
    lab = KG.rgb2lab(B.a[..., :3]); far_ = np.clip((D - lip[None] - 8) / 60, 0, 1); lab[..., 0] = np.where(inn, lab[..., 0] - (lab[..., 0] - (.325 - .035 * far_)) * (.45 + .25 * far_), lab[..., 0]); lab[..., 1] = np.where(inn, .030 + (lab[..., 1] - .030) * .30, lab[..., 1]); lab[..., 2] = np.where(inn, .032 + (lab[..., 2] - .032) * .45, lab[..., 2]); B.a[inn, :3] = KG.lab2rgb(lab)[inn]; lift(B, m, .285, .4)
    k = inn & (X < 7750); w = np.floor(np.clip((7750 - X[k]) / 460 + .12 * bn(X, Y, 60, 14, 1814)[k], 0, 1) * 9) / 9; lab = KG.rgb2lab(B.a[k][:, :3]); lab[:, 0] -= .045 * w; lab[:, 1] += .020 * w; lab[:, 2] -= .016 * w; B.a[k, :3] = KG.lab2rgb(lab)      # 靠赶集路那头的土红一点，和那边一样
    # 河床：桥洞漏下来的太阳一大片一大片，桥墩的影子朝着人斜过来
    d = np.maximum(D, 0); s = np.zeros(X.shape)
    for a, b in PIER: s = np.maximum(s, np.clip((np.minimum(X - a + d * .5 , b + d * .9 - X) + 4 * bn(X, Y, 19, 4, 807)) / 5 + .5, 0, 1))
    for x in (8800, 8918, 9112, 9216, 9302, 9402, 9566, 9668, 9930, 10060, 10420, 10520, 10612, 10888, 10944, 11150): o = (x - 8980) / 260 if x < 9790 else np.clip((x - (9990 if x < 10250 else 10480 if x < 10760 else 11040)) / 170, -1, 1); s = np.maximum(s, .62 * ((np.abs(X - x - o * d + 1.2 * bn(X, Y, 9, 4, 808)) < 2.6 + .03 * d) & (bn(X, Y, 23, 5, x) > -.4)))      # 木柱的细影子
    s = np.where(X < 8752, np.clip((8700 - X) / 60, 0, 1) * .55, np.where(X > 11268, np.clip((X - 11330) / 60, 0, 1) * .5, s)); s = np.where(bank_[None], 0, s); k = sun_ & (np.round(s * 3) > 0); shade(B, k, np.round(s * 3) / 3 * .40); lift(B, k, .33, .4); lab = KG.rgb2lab(B.a[k][:, :3]); lab[:, 1] += (.036 - lab[:, 1]) * .8; lab[:, 2] += (.036 - lab[:, 2]) * .8; B.a[k, :3] = KG.lab2rgb(lab)
    q = m & slope[None] & (Y < g_[None] + 5); t = np.clip(np.where(X < 9000, X - 8400, 11620 - X) / 330, 0, 1); L(B, q, np.where(Y == g[None], .66 + .20 * t, .40 + .12 * t + .03 * bn(X, Y, 9, 4, 809)), STONE, 0)      # 台阶：踏面一线亮，下面是土色
    if ((xs > 9880) & (xs < 10010)).any(): wet(B, sun_, g)
    if bank_.any(): roads(B, m, bank_)
    import 集细; 集细.石脚(B, m & inn, g_)
    if (room & (X < 10330)).any(): import 集细; 集细.窖(B, room, ct, cf)
    if (room & (X >= 10318)).any(): tunnel(B, room, cf)
    if pit.any(): 集细.菜窖(B, pit)
    if bank_.any(): 集细.菜窖外(B, inn, g_)
    for x in (A1, A2):                                   # 坡和河床交界：一行一行错开，不留直缝
        if xs[0] + 40 < x < xs[-1] - 40: i = int(x - xs[0]); c = B.a.copy(); sh = np.round(11 * bn(0 * Y[:, 0], Y[:, 0], 9, 4, 1812) + 5 * bn(0 * Y[:, 0], Y[:, 0], 9, 1.6, 1813)).astype(int); c_ = np.arange(-20, 21); tp = np.clip(1 - np.abs(c_) / 20, 0, 1) ** .5; I = np.clip(i + c_[None] + np.round(sh[:, None] * tp).astype(int), 0, B.a.shape[1] - 1); q = np.take_along_axis(c, I[..., None], 1); k = (q[..., 3] > 0) & m[:, i - 20:i + 21] & (D[:, i - 20:i + 21] > 7); w = B.a[:, i - 20:i + 21]; w[k] = q[k]
    return m | room | pit
def wet(B, sun_, g):
    """小井边上：打水的人洒的，沙子湿了一片，低的地方汪着一点，照得见天和桥洞。"""
    X, Y = B.X, B.Y; d = Y - g[None]; w = sun_ & (d > 3) & (((X - 9968) / 62) ** 2 + ((d - 15) / 12) ** 2 + .55 * bn(X, Y, 23, 5, 1801) + .2 * bn(X, Y, 7, 3, 1806) < 1); lab = KG.rgb2lab(B.a[w][:, :3]); lab[:, 0] = lab[:, 0] * .80 + .05; lab[:, 1] = np.maximum(lab[:, 1], .042); lab[:, 2] = np.minimum(lab[:, 2], .052); B.a[w, :3] = KG.lab2rgb(lab)
    q = np.zeros(X.shape, bool)
    for x, y, a, b, k in ((9958, 13, 25, 3.0, 1), (9990, 16.5, 19, 2.6, 2), (9940, 19, 9, 1.4, 3), (10016, 14, 6, 1.0, 4)): q |= w & (((X - x) / a) ** 2 + ((d - y) / b) ** 2 + .40 * bn(X, Y, 9, 2.4, 1802 + 7 * k) < 1)
    rx = X + np.round(1.6 * bn(X * .3, Y, 7, 2, 1804)); l = np.where((np.abs(rx - 9999) < 4) | (np.abs(rx - 9930) < 4), .56, .80 + .010 * (d - 12)) - .035 * (bn(X, Y, 15, 2, 1808) > .3); L(B, q, l, STONE, 1); lab = KG.rgb2lab(B.a[q][:, :3]); lab[:, 1] += .018; B.a[q, :3] = KG.lab2rgb(lab); e = q & ~KG.shift(q, 0, 1, False); L(B, e, .52, STONE, 0)
def roads(B, m, bank_):
    """两岸的土路：借赶集路的画法（车辙、牛蹄印、晒硬的壳），这样和那边接得上。只要路面和底下一截，再深还是这边的土。"""
    global 新土; keep = (新土.plane, list(新土.FAULT)); import 赶集 as J_
    xs = B.xs; ax = np.r_[[p[0] for p in WB], [8400, 11600], [p[0] for p in EB]]; ay = np.r_[[p[1] for p in WB], [855, 854], [p[1] for p in EB]]; J_.G_ = lambda q: np.round(np.interp(np.asarray(q, float) + 1960, ax, ay) - 460)
    T = Board(B.x0 - 1960, B.y0 - 460, B.w, B.h); J_.soil_(T); d = B.Y - np.round(ground(xs))[None]; k = m & bank_[None] & (d >= 0) & (d < 3 * wave(B.X, 23, 1815) + np.interp(B.X, [7200, 7260, 7400], [46, 48, 58]) * np.clip(np.where(B.X < 9000, A0 - B.X, B.X - A3) / 170, 0, 1) ** .8 + 10 * bn(B.X, B.Y, 60, 20, 1811) + 9) & (T.a[..., 3] > 0); lab = KG.rgb2lab(T.a[k][:, :3]); q = .45 * np.clip(np.where(B.X[k] < 9000, B.X[k] - 7230, 900) / 300, 0, 1) * (d[k] > 2); md = np.where(d[k] < 30, .64, .46); lab[:, 0] += (md - lab[:, 0]) * q; T.a[k, :3] = KG.lab2rgb(lab); B.a[k] = T.a[k]; 新土.plane = keep[0]; 新土.FAULT[:] = keep[1]
def cave(X, Y):
    x = X[0]; f = np.round(np.where(x < 10330, at(CIS, x), stair(PIT, x, 34, 1821))); c = 1566 + 7 * wave(x, 120, 820) + 3 * wave(x, 31, 821) + 1.2 * wave(x, 9, 822) - 10 * np.exp(-((x - 9620) / 120) ** 2); lft = 9352 + 5 * wave(Y, 40, 823) + 30 * np.clip((1606 - Y) / 40, 0, 1) ** 2
    v = np.abs(np.mod(x - 9966, 118) / 118 * 2 - 1); c = np.where(x > 9966, np.minimum(c, 1572 - 26 * np.sqrt(np.clip(1 - v ** 2, 0, 1)) + 1.2 * wave(x, 9, 822)), c)      # 东头是砌过的：一跨一跨的矮拱顶
    c = np.where(x > 10278, c + (1590 - c) * (1 - np.sqrt(np.clip(1 - ((x - 10278) / 54) ** 2, 0, 1))), c)
    import 集细; c = np.where((x > 9340) & (x < 10330), 集细.crown(x), c)      # 拱顶：一跨一跨砌的
    R = (Y >= c[None]) & (Y < f[None]) & (X > lft) & (X < 10330); b_ = at(BED, x); T = (X >= 10320) & (X < 10603) & (Y < f[None]) & (Y >= np.maximum(at(PIT, x) - 66 + 2.5 * wave(x, 40, 1822) + 1.2 * wave(x, 9, 1823), b_ + 9)[None]); R |= T
    for w in (9450, 9900): R |= (np.abs(X - w + 1.2 * wave(Y, 33, 824)) < 13.5) & (Y >= at(BED, x)[None]) & (Y < f[None])
    return R, c, f
def tunnel(B, room, cf):
    """水窖出来的斜道：石台阶一路上去，口子上盖着木板，太阳从板缝里漏下来几道。"""
    X, Y = B.X, B.Y; rf = (at(PIT, B.xs) - 66 + 2.5 * wave(B.xs, 40, 1822) + 1.2 * wave(B.xs, 9, 1823))[None]; z = room & (X >= 10326); up = (X - 10330) / 270; q = bn(X, Y, 60, 26, 1831); l = .33 + .05 * np.exp(-np.maximum(X - 10336, 0) / 40.) + .08 * np.clip(up, 0, 1) ** 1.5 + .016 * (q > .2) - .014 * (q < -.3); sl = (X - 10596) * .9 + (Y - 1424) * .62      # 光斜着往左下落
    for c, w in ((-6, 4), (10, 6), (24, 3), (39, 7)): u = X - (10566 + c) + (Y - 1430) * .42; l = l + np.floor(.30 * np.clip(1 - (Y - 1430) / 150, 0, 1) * (np.abs(u) < w * .5 + (Y - 1430) * .012) * 6) / 6
    dr = Y - rf; l = l - .035 * np.clip(1 - dr / 12, 0, 1) + .022 * ((np.abs(np.mod(X + .4 * Y, 46) - 23) < 4) & (dr < 26) & (bn(X, Y, 30, 30, 1832) > -.3)) - .020 * (bn(X + .8 * Y, Y, 60, 7, 1833) > .35) + np.floor(.07 * np.clip((X - 10440) / 150, 0, 1) * 5) / 5; l = np.where(X < 10337 + 1.5 * bn(X, Y, 9, 7, 1834), .47 - .04 * (np.mod(Y, 15) < 1) - .05 * (X > 10334), l)
    L(B, z, l, STONE, 1); e = (Y >= cf[None]) & (Y < cf[None] + 5) & (X >= 10330) & (X < 10603); L(B, e, np.where(Y < cf[None] + 1, .50 + .34 * np.clip(up, 0, 1), .33 + .10 * np.clip(up, 0, 1)), STONE, 0)
    b = np.round(at(BED, B.xs))[None]; k = (X >= 10548) & (X < 10603) & (Y >= b) & (Y < b + 9); jt = np.isin(np.floor(X), (10560, 10576, 10577, 10590, 10605)); L(B, k, np.where(Y < b + 1, .80, np.where(Y < b + 5, .50, .34)) - .16 * jt, WOOD, 0)
def cellar(X, Y):
    x = X[0]; c = 946 + 3 * wave(x, 60, 1841) + 1.5 * wave(x, 13, 1842) - 7 * np.sqrt(np.clip(1 - ((x - 12555) / 170) ** 2, 0, 1)); s = (X > 12384 + 2.5 * wave(Y, 31, 1843) + 16 * np.clip((966 - Y) / 24, 0, 1) ** 2) & (X < 12727 - 2.5 * wave(Y, 27, 1844) - 14 * np.clip((966 - Y) / 24, 0, 1) ** 2); return s & (Y >= c[None]) & (Y < 1030) | (np.abs(X - 12550 + 1.2 * wave(Y, 33, 1845)) < 13.5) & (Y >= at(EB, x)[None] + 3) & (Y < 1030)
def cellar_(B, m):
    """菜窖：土里挖的一间，几根木头撑着顶，墙上掏了两个放灯的小坑。只有梯子口下来一柱光。"""
    X, Y = B.X, B.Y; q = bn(X, Y, 110, 40, 1851); l = .335 + .018 * (q > .15) - .018 * (q < -.3) - .02 * (X < 12450) - .02 * (X > 12660); u = (X - 12550) / (11.5 + .30 * np.maximum(Y - 946, 0)); l = l + np.floor(np.where(Y < 946, .34, .24) * np.clip(1.15 - u ** 2, 0, 1) * (np.abs(u) < 1.05) * 9) / 9 + np.floor(.09 * np.exp(-((X - 12550) / 70) ** 2) * 6) / 6 * (Y > 946) - .03 * np.clip(1 - (Y - 946) / 16, 0, 1) * (np.abs(X - 12550) > 14)
    pk = (bn(X + Y * .6, Y - X * .6, 5, 15, 1852) > .55) & (bn(X, Y, 50, 30, 1853) > .15); l = l - .022 * pk; L(B, m, l, STONE, 2)
    for x, y in ((12470, 986), (12636, 982)): n = m & (np.hypot((X - x) / 7, np.minimum(Y - y, 0) / 8) < 1) & (Y < y + 5); L(B, n, .27, STONE, 0); L(B, n & (Y >= y + 4), .47, STONE, 0)
    for x, w, s in ((12404, 7, 1861), (12508, 6, 1862), (12600, 6, 1863), (12700, 7, 1864)): c = x + .8 * wave(Y, 40, s); k = m & (np.abs(X - c) < w / 2) & (Y > 950); timber(B, k, .315, s, 'y'); f = k & ~np.roll(k, 1 if x > 12550 else -1, 1); L(B, f, .43, WOOD, 0)
    for a, b, y, s in ((12392, 12534, 952, 1865), (12568, 12718, 951, 1866)): k = m & (X > a) & (X < b) & (np.abs(Y - y - 1.2 * wave(X, 50, s)) < 3.4); timber(B, k, .34, s); L(B, k & ~np.roll(k, -1, 0), .42, WOOD, 0)
    e = (Y >= 1030) & (Y < 1034) & (X > 12382) & (X < 12728); L(B, e, np.where(Y < 1031, .50 + .30 * np.exp(-((X - 12550) / 34) ** 2), .36 + .16 * np.exp(-((X - 12550) / 34) ** 2)), STONE, 0)
def cistern(B, R, ct, cf):
    """水窖：整个集市喝的水。暗青绿，井口下来一柱光，照在水上，水里是倒过来的墙和光柱。"""
    X, Y = B.X, B.Y; G_ = KG.ramp([(.24, .022, 185), (.30, .028, 180), (.37, .034, 172), (.45, .040, 160), (.56, .046, 140), (.70, .056, 112), (.85, .060, 96), (.95, .035, 92)], 32); V = lambda l: (np.asarray(l) - .24) / .71
    def wall(X, Y):
        l = .335 + .02 * (bn(X, Y, 130, 40, 830) > .1) - .02 * (bn(X, Y, 90, 30, 831) > .25) - .03 * np.clip(1 - (Y - ct[None]) / 22, 0, 1)
        for w in (9450, 9900):
            u = (X - w) / (12.5 + .20 * np.maximum(Y - 1500, 0)); core = np.clip(1.15 - np.abs(u) ** 2, 0, 1) * (np.abs(u) < 1.05); a = np.where(Y < ct[None], .36, .20) * core; l = l + np.floor(a * 9) / 9 + np.floor(.10 * np.exp(-((X - w) / 90) ** 2) * 6) / 6 * (Y > ct[None])
        v = np.mod(X - 9966, 118); col = (np.abs(v - 59) > 48) & (X > 9977); l = np.where(col, l + .045 - .05 * (v > 59) * (v < 111), l); l = l + .030 * (col & (np.abs(Y - 1574) < 3)); l = np.where((X > 9966) & (np.abs(np.abs(v - 59) - 47) < 1), l - .035, l)
        u = np.hypot((X - 10334) / 120, (np.minimum(Y, 1650) - 1636) / 74); l = l + np.floor(.13 * np.clip(1 - u, 0, 1) * 40 + .5) / 40 * (X > 10130) ; return l
    R = R & (X < 10336); wl = wall(X, Y); B.idx(R, np.clip(V(wl), 0, .99), G_, 2); up = R & (Y < 1540 + 4 * bn(X, Y, 9, 9, 825)); lab = KG.rgb2lab(B.a[up][:, :3]); w_ = np.round(np.clip((1545 - Y[up]) / 95, 0, 1) * 5) / 5; lab[:, 0] += .03 * w_; lab[:, 1] += (.030 - lab[:, 1]) * w_; lab[:, 2] += (.050 - lab[:, 2]) * w_; B.a[up, :3] = KG.lab2rgb(lab); jo = R & (bn(X, Y, 80, 30, 832) > .3) & ((np.mod(Y + 2 * wave(X, 50, 833), 19) < 1) | (np.mod(X + 37 * np.floor((Y + 2 * wave(X, 50, 833)) / 19), 53) < 1)); B.a[jo, :3] = (B.a[jo, :3] * .86).astype(np.uint8)
    # 左头一个石拱口，往里通暗渠
    y1 = float(at(CIS, 9374)); u = np.hypot(X - 9374, np.minimum(Y - (y1 - 27), 0)) + .5 * bn(X, Y, 7, 7, 839); z = R & (u < 17) & (Y < y1); B.idx(z, np.clip(V(np.where(u < 13, .262, .42 + .06 * (bn(X, Y, 8, 8, 829) > .1))), 0, .99), G_, 0)
    # 地面和水：走的线上是一道湿石沿，水在石沿前头
    f = cf[None]; e = (Y >= f) & (Y < f + 5) & (X > 9352) & (X < 10334); B.idx(e, np.clip(V(np.where(Y < f + 1, .60, .42) + .16 * np.exp(-((X - 9450) / 34) ** 2) + .16 * np.exp(-((X - 9900) / 34) ** 2)), 0, .99), G_)
    a = np.clip((X[0] - 9382) / 70, 0, 1) * np.clip((10318 - X[0]) / 90, 0, 1); top = cf + 5 + np.round(1.5 * wave(X[0], 40, 834)); bot = cf + 5 + np.round(34 * a ** .6 + 2 * wave(X[0], 50, 835)); W = (Y >= top[None]) & (Y < bot[None]) & (X > 9380) & (X < 10316); z = Y - top[None]; rx = X + np.round(1.8 * bn(X * .2, Y, 9, 3.2, 836) * (1 + z / 12)); l = wall(rx, f - 6 - z * 1.7); l = .335 + (l - .335) * 1.35 - .028 - .0012 * z; l = l + .10 * ((bn(X, Y * 4, 40, 9, 837) > .52) & (z > 2)); B.idx(W, np.clip(V(l), 0, .99), G_, 1); B.put(W & (z < 1) & (bn(X, 0 * Y, 17, 9, 838) > -.2), G_[20]); s = (Y >= bot[None]) & (Y < bot[None] + 3) & (X > 9380) & (X < 10316); B.put(s, STONE[4])
    k = (R | e | W) & (X > 10170); lab = KG.rgb2lab(B.a[k][:, :3]); w = np.floor(np.exp(-np.maximum(10326 - X[k], 0) / 50.) * 6 + .5) / 6; lab[:, 1] += (.040 - lab[:, 1]) * w * .9; lab[:, 2] += (.052 - lab[:, 2]) * w * .9; B.a[k, :3] = KG.lab2rgb(lab); return W
# ---------------------------------------------------------------- 桥洞后头
def valley(B):
    """近一点的后头（跟着桥走）：对面一道低低的沙岸，几块卧着的大石头，边上淡。"""
    X, Y = B.X, B.Y; xs = B.xs; bed = np.interp(xs, [p[0] for p in BED], [p[1] for p in BED]); on_ = ((xs > 8600) & (xs < 11480))[None]; t = bed - 26 - 11 * wave(xs, 210, 840) - 5 * wave(xs, 61, 841) - 1.5 * wave(xs, 13, 842); m = on_ & (Y >= t[None]) & (Y < bed[None] + 3); d = Y - t[None]; L(B, m, .70 - .0032 * d + .02 * (bn(X, Y, 90, 9, 843) > .2) + .05 * (d < 1.5), STONE, 2); lab = KG.rgb2lab(B.a[m][:, :3]); lab[:, 1] += .020; lab[:, 2] -= .016; B.a[m, :3] = KG.lab2rgb(lab)
    for x, w, h, k in ((8836, 46, 20, 1), (9140, 34, 26, 2), (9372, 62, 24, 3), (9596, 40, 15, 4), (9846, 30, 17, 5), (10148, 58, 34, 6)):
        y = np.interp(x, xs, bed) - 8; u = (X - x) / w; tp = y - h * np.clip(1 - np.abs(u) ** 2.6, 0, 1) - 2 * wave(X, 21, 850 + k) - wave(X, 6, 860 + k); q = (np.abs(u) < 1) & (Y >= tp) & (Y < y + 9 * (1 - u * u)); L(B, q, .60 - .05 * (u + .3 * bn(X, Y, 20, 12, 870 + k) > .15) + .13 * (Y - tp < 1.6), STONE, 2)
    import 集细; 集细.拆船(B, bed)
FAR = dict(v=(.25, .06), cam=(8790, 857), at=(-420, 36), size=(1800, 290))      # 河谷：屏幕位置 = at - round((镜头 - cam) * v)
def river():
    """最远的河谷：平平地一直铺到远山脚下。干河弯弯地走远，两三道亮，越远越贴着天色。西头往下斜，到了岸上就藏进近坡后头。"""
    w, h = FAR['size']; B = Board(0, 0, w, h); X, Y = B.X, B.Y; xs = B.xs; hz = 78
    g = hz + 1.5 * wave(xs, 160, 960) + 84 * np.clip((310 - xs) / 300, 0, 1) ** 1.5; m = Y >= g[None]; d = Y - g[None]; p = 40 * np.log1p(np.maximum(d, 0) / 16); q = fb(X + 40 * wave(p, 9, 967), p, 330, 7, 962) * 1.25; l = .845 - .0011 * d - .030 * (q > .18) - .022 * (q > .5) + .018 * (bn(X, p, 300, 6, 965) > .35)
    for c0, am, f, s0, wk in ((520, 330, 15., .4, 1.), (1330, 260, 13., 2.2, .8)):      # 两条干河，拐来拐去地走远；背光那边的岸有一道暗边
        c = c0 + am * np.sin(p / f + s0) * np.clip(p / 45, .15, 1.3) + 40 * wave(p, 23, 961 + c0); wd = (3 + d * .30) * wk * (1 + .35 * bn(X, p, 50, 5, 963 + c0)); lo, hi = np.minimum(c, np.roll(c, -1, 0)), np.maximum(c, np.roll(c, -1, 0)); r = np.where(X < lo, X - lo, np.where(X > hi, X - hi, 0)); l = np.where(np.abs(r) < wd, .895 - .0007 * d - .02 * (bn(X, p, 70, 3, 964) > .3) * (d > 60), l); e = (r >= wd) & (r < wd + 1.5 + d * .055) & (d > 3); l = np.where(e, .735 - .0006 * d, l)
    for i in range(120):                                 # 远处一丛一丛的干草，越近越大
        r = lambda k: float(cellrand(i, k, 971)); x, dd = 1780 * r(1), 6 + 175 * r(2) ** 1.6; wd = 1.5 + dd * .030 * (.5 + r(3)); z = (np.abs(X - x) < wd) & (Y <= np.floor(hz + dd)) & (Y > hz + dd - (1 + dd * .022) * np.sqrt(np.clip(1 - ((X - x) / wd) ** 2, 0, 1)) - .6 * bn(X, 0 * Y, 3, 9, i)); l = np.where(z & m, .74 - .0008 * dd, l)
    L(B, m, l, STONE, 2); lab = KG.rgb2lab(B.a[m][:, :3]); k = np.exp(-d[m] / 26.); lab[:, 1] += .016 + .012 * k; lab[:, 2] -= .014; lab[:, 0] += (.87 - lab[:, 0]) * k * .45; B.a[m, :3] = KG.lab2rgb(np.round(lab * 90) / 90); return B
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
    e = np.array(e); k = np.searchsorted(e, X, 'right'); jt = np.abs(X - e[np.clip(k - 1, 0, len(e) - 1)]) < 1; new = cellrand(k, 4, seed); th = 4 + (cellrand(k, 1, seed) > .62); m = i & (d >= 0) & (d < th)
    b = i & (X > x0 + 4) & (X < x1 - 4) & (d >= 4) & (d < 9); timber(B, b & ~m, l - .07, seed + 1); L(B, b & ~m & (d < th + 1.5), l - .13, WOOD, 0); L(B, b & (d >= 8) & (bn(X, 0 * Y, 23, 9, seed + 2) > -.3), l + .03, WOOD, 0)      # 板子压在梁上的影子；梁底接一线河床的反光
    body = l + .13 * (cellrand(k, 2, seed) - .5) + .07 * (new > .86) - .05 * (new < .12); top = np.where(new < .12, .66, .78) - .05 * (cellrand(k, 5, seed) > .7); v = np.where(d < 1, top, np.where(d < 2, body + .17, body)) - .12 * (jt & (d >= 1)); gray = (new > .5) & (new < .72); L(B, m & ~gray, v, WOOD, 0); L(B, m & gray, v, STONE, 0); nail = m & (d >= 1) & (d < 2) & ((np.abs(X - e[np.clip(k - 1, 0, len(e) - 1)] - 3) < .6)); L(B, nail, l - .10, WOOD, 0)
    # 一根根横梁的头，从大梁底下露出来：圆的方的都有，朝天的一边亮
    x = x0 + r.uniform(9, 18)
    while x < x1 - 7:
        w = r.uniform(2.2, 3.4); q = (np.abs(X - x) < w) & (d >= 7) & (d < 7 + 2 * w) & ~((np.abs(X - x) > w - 1) & ((d < 8) | (d >= 6 + 2 * w))); t = r.uniform(-.03, .05); L(B, q, l + t - .05 * (X > x + w * .3) + .10 * (d < 8), WOOD, 0); L(B, q & (np.abs(X - x) < 1) & (np.abs(d - 7 - w) < 1), l + t - .08, WOOD, 0); x += r.choice([r.uniform(13, 20), r.uniform(26, 44)])
    # 大梁是几根接起来的：接口斜着切，缠两道绳
    x = x0 + r.uniform(50, 90)
    while x < x1 - 40: q = b & (d >= 5) & (np.abs(X - x - .5 * (d - 6)) < 5); L(B, q, np.where(np.mod(np.floor(X - x - .5 * (d - 6) + 50), 3) < 2, .52, .36) - .05 * (d > 6.5), STONE, 0); x += r.uniform(80, 150)
def steps(B, P, n, seed, l=.36):
    """木楼梯：一块块踏板，走的线从每级正中过；一根斜梁托着，底下没有踢板，看得穿。"""
    X, Y = B.X, B.Y; a, b = P[0], P[-1]; x0, x1 = min(a[0], b[0]), max(a[0], b[0]); g = np.interp(X, sorted([a[0], b[0]]), [a[1], b[1]] if a[0] < b[0] else [b[1], a[1]]); s = np.broadcast_to(stair(sorted([a, b]), B.xs, n, seed)[None], X.shape); i = (X >= x0) & (X < x1); beam = i & (Y > g + 6) & (Y < g + 15); timber(B, beam, l - .05, seed); e = beam & ~np.roll(beam, 1, 0); L(B, e, l + .02, WOOD, 0)
    k = np.cumsum(np.pad(np.diff(s[0]), (1, 0)) != 0); d = Y - s; w = i & (d >= 0) & (d < 3 + (cellrand(k, 3, seed) > .7)[None]); cr = cellrand(k, 5, seed)[None]; L(B, w, np.where(d < 1, .76 - .10 * (cr < .25), l + .06 + .10 * (cellrand(k, 6, seed)[None] - .5)), WOOD, 0); L(B, e & (bn(X, Y, 19, 19, seed + 3) > 0), l + .08, WOOD, 0)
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
    deck(B, [(8534, 1136), (8680, 1136)], 1070); deck(B, [(8490, 1153), (8534, 1136)], 1071, over=0); deck(B, [(8730, 1098), (9518, 1098)], 1072); deck(B, [(8784, 968), (9064, 968)], 1073); deck(B, [(9200, 1268), (9320, 1268)], 1074); deck(B, [(9600, 1028), (9700, 1028)], 1075); deck(B, [(9760, 1068), (10304, 1068)], 1076); deck(B, [(9700, 1248), (9824, 1248)], 1077)
    for x, s in ((9716, 1081), (9812, 1084)): brace(B, x, 1282, x + (12 if x < 9750 else -12), 1254, 4, s)
    # 吊在桥外头的糖水铺：两根绳子，一块板
    for x in (8580, 8700): m = (np.abs(X - x - .8 * wave(Y, 60, x)) < 1) & (Y > at(ST, B.xs)[None] + 12) & (Y < 953); L(B, m, .47, WOOD, 0); q = (np.abs(X - x) < 4) & (np.abs(Y - at(ST, B.xs)[None] - 13) < 3); L(B, q, .30 + .18 * (Y < at(ST, B.xs)[None] + 11), WOOD, 0)
    deck(B, [(8576, 952), (8704, 952)], 1078, l=.40, over=0)
    # 街上三个口子：活板掀着，底下一架梯子
    for x in (8616, 9000, 10140, 10380, 12550): g = float(at(ST if x < 12000 else EB, x)); q = (np.abs(X - x) < 10) & (Y >= g + 2) & (Y < g + 13); L(B, q, .25, STONE, 0); q = (np.abs(X - x) < 12) & (Y >= round(g)) & (Y < round(g) + 3); L(B, q, np.where(Y < round(g) + 1, .74, .46), WOOD, 0)
    for x, a, b, s in ((8616, 783, 952, 1091), (8680, 952, 1136, 1092), (9000, 768, 968, 1093), (9784, 1068, 1248, 1094), (9720, 1248, 1415, 1095)): ladder(B, x, a, b, s)
    # 牲口棚、草料包、井架
    post(B, 8862, 1336, bd(8862), 6, 1101); post(B, 8932, 1340, bd(8932), 5, 1104); post(B, 9004, 1336, bd(9004), 6, 1107); deck(B, [(8852, 1336), (9012, 1336)], 1108, l=.40); q = (X > 8850) & (X < 9014) & (Y >= 1340) & (Y < 1350 + 3.5 * bn(X, 0 * Y, 13, 9, 1109) + 2 * wave(X, 5, 1110)); L(B, q, .50 - .012 * (Y - 1340) + .02 * (bn(X, Y, 2.5, 9, 1111) > .2), WOOD, 0); m = (X > 8860) & (X < 9006) & (np.abs(Y - 1386 - .5 * wave(X, 50, 1112)) < 1.6); timber(B, m, .34, 1113)
    for a, b, k in ((8792, 8818, 1), (8816, 8845, 2)): bt = np.round(at(BED, B.xs))[None] + 1; q = (X >= a - 1.2 + 1.2 * wave(Y, 9, k)) & (X < b + 1.3 + 1.2 * wave(Y, 9, k + 5)) & (Y >= 1374) & (Y < bt); L(B, q, .54 - .05 * (X > (a + b) / 2 + 4) + .03 * (bn(X, Y, 9, 2, 1115 + k) > .2) - .04 * (np.abs(Y - 1386 - 7 * k + 8) < 1) + .22 * (Y < 1375), WOOD, 0)
    for x, s in ((9428, 1121), (9474, 1124)): post(B, x, 1398, bd(x), 5, s)
    m = (np.abs(X - 9451) < 31) & (Y >= 1394) & (Y < 1399); L(B, m, np.where(Y < 1395, .74, .36), WOOD, 0); m = (np.abs(X - 9450) < 25 - 5 * np.clip((1424 - Y) / 4, 0, 1)) & (Y >= 1419) & (Y < np.round(at(BED, B.xs))[None] + 1) & (np.abs(X - 9450) > 13); L(B, m, np.where(Y < 1420.5, .74, .47 - .05 * (X > 9450)), STONE, 0); ladder(B, 9450, 1431, 1652, 1096, l=.50)
def ramp(B, P, seed, l=.38):
    """驴走的长坡：厚木板一路铺上去，隔一截钉一道防滑的横条。"""
    X, Y = B.X, B.Y; (x0, y0), (x1, y1) = P; g = np.round(y0 + (X - x0) * (y1 - y0) / (x1 - x0)); d = Y - g; i = (X >= x0) & (X <= x1); k = np.floor(X / 31 + .3 * cellrand(np.floor(X / 31), 1, seed)); L(B, i & (d >= 0) & (d < 5), np.where(d < 1, .78, np.where(d < 2, .56, l + .05 * (cellrand(k, 2, seed) - .5))), WOOD, 0); b = i & (d >= 5) & (d < 12); timber(B, b, l - .07, seed + 1); c = i & (d >= -1) & (d < 1) & (np.mod(X + 2 * cellrand(np.floor(X / 15), 3, seed), 15) < 2); L(B, c, np.where(d < 0, .80, .44), WOOD, 0)
def east(B):
    X, Y = B.X, B.Y; W = lambda *n: line(*n); gd = lambda x: float(ground(np.array([float(x)]))[0]) + 1; cx = lambda x0, y0, x1, y1, s: (brace(B, x0, y0, x1, y1, 4, s, .315), brace(B, x1, y0, x0, y1, 4, s + 1, .315))
    # 第四个洞：药铺那条木廊，柱子少，底下空；下货的台子从桥墩上挑出来，再拿绳子吊住一头
    for x, y, w, s in ((9930, 1072, 7, 1901), (10060, 1072, 6, 1902), (9999, 1242, 5, 1903), (10101, 1242, 5, 1904)): post(B, x, y, gd(x), w, s)
    for a in ((9930, 1108, 9960, 1077, 4, 1905), (9930, 1104, 9904, 1077, 4, 1906), (10060, 1108, 10034, 1077, 4, 1907), (10060, 1104, 10088, 1077, 4, 1908), (10212, 1106, 10176, 1077, 4, 1909), (10212, 962, 10158, 914, 5, 1910), (10291, 944, 10262, 914, 4, 1911)): brace(B, *a)
    for x, y, t in ((10106, 905, 0), (10338, 859, 0), (10484, 859, 0), (10604, 959, 0), (10722, 959, 0)): m = (np.abs(X - x - .8 * wave(Y, 60, x)) < 1) & (Y > at(ST, B.xs)[None] + 12) & (Y < y + 1); L(B, m, .47, WOOD, 0); q = (np.abs(X - x) < 4) & (np.abs(Y - at(ST, B.xs)[None] - 13) < 3); L(B, q, .30 + .18 * (Y < at(ST, B.xs)[None] + 11), WOOD, 0)
    deck(B, W('晒药台左', '晒药梯脚', '药台梯顶', '晒药台右'), 1920); deck(B, W('下货台左', '下货台上', '下货台下', '下货台右'), 1921, l=.40)
    steps(B, [(10304, 1068), (10360, 1110)], 7, 1922); steps(B, [(10490, 860), (10600, 960)], 12, 1923)
    # 第五个：塌过的那个。撑墙的两根大斜木一直没拆，驴走的坡从它们中间穿过去
    brace(B, 10312, 1412, 10392, 1000, 9, 1930, .30); brace(B, 10700, 1420, 10618, 1040, 9, 1931, .30); [L(B, (np.abs(X - x) < 11) & (np.abs(Y - y) < 3), np.where(Y < y - 2, .46, .30), WOOD, 0) for x, y in ((10392, 998), (10618, 1038))]; post(B, 10545, 1114, gd(10545), 6, 1932); brace(B, 10545, 1146, 10572, 1119, 4, 1933); brace(B, 10545, 1150, 10518, 1119, 4, 1934)
    for x, s in ((10420, 1935), (10520, 1936), (10612, 1937)): post(B, x, 1416 + (x - 10320) * (1110 - 1416) / 400 + 10, gd(x), 6, s)
    brace(B, 10520, 1400, 10612, 1212, 4, 1938)
    deck(B, W('木廊三西', '挂铺三梯脚', '驴坡顶'), 1940); deck(B, W('挂铺二左', '挂铺二上', '挂铺二右'), 1941, l=.40, over=0); deck(B, W('挂铺三左', '挂铺三梯顶', '挂铺三右'), 1942, l=.40, over=0); ramp(B, [(10320, 1416), (10720, 1110)], 1943); steps(B, [(10720, 1110), (10772, 1130)], 5, 1944)
    # 第六个最大：茶馆架在一排粗柱子上，顶上搭一层露台
    for x, y, w, s in ((10822, 992, 5, 1950), (11150, 992, 5, 1951), (11194, 992, 5, 1952)): post(B, x, y, 1132, w, s)
    for x, y, w, s in ((10888, 1272, 6, 1953), (10944, 1134, 8, 1954), (11150, 1134, 8, 1955), (11258, 1134, 6, 1956)): post(B, x, y, gd(x), w, s)
    for a in ((10944, 1176, 10982, 1139, 5, 1957), (10944, 1172, 10908, 1139, 5, 1958), (11150, 1176, 11112, 1139, 5, 1959), (11150, 1172, 11186, 1139, 5, 1960), (11258, 1166, 11232, 1139, 4, 1961), (10806, 1306, 10836, 1276, 4, 1962)): brace(B, *a)
    m = (X > 10940) & (X < 11154) & (np.abs(Y - 1244 - .8 * wave(X, 60, 1963)) < 2.6); timber(B, m, .32, 1963); L(B, m & ~np.roll(m, 1, 0), .46, WOOD, 0)
    deck(B, W('木廊四西', '墩梯四上', '茶馆台阶脚'), 1965); deck(B, W('茶馆台阶脚', '缝补摊', '东坡中台'), 1966, over=0); deck(B, W('茶馆顶西', '茶馆顶中', '茶馆顶东'), 1967, l=.40); deck(B, W('墩台四左', '墩梯四下', '墩台四右'), 1968)
    steps(B, [(11000, 988), (11210, 772.6)], 24, 1969); steps(B, [(11200, 988), (11330, 1130)], 16, 1970); steps(B, [(10896, 1268), (11050, 1418)], 17, 1971)
    for x, s in ((11404, 1972), (11508, 1973)): post(B, x, float(np.interp(x, [11330, 11520], [1130, 1138])) + 6, gd(x), 6, s)
    for x, a, b, s in ((10140, 737, 906, 1980), (10230, 906, 1068, 1981), (10032, 1068, 1238, 1982), (10088, 1238, 1406, 1983), (10380, 745, 860, 1984), (10680, 960, 1110, 1985), (10804, 1130, 1268, 1986), (12550, 872, 1030, 1987)): ladder(B, x, a, b, s)
    # 破车架：车板一头搁在轮子上，一头搁在石头上
    q = (X >= 10757) & (X < 10843) & (Y >= 1384) & (Y < 1390); L(B, q, np.where(Y < 1385, .76, .40 - .05 * (np.isin(X.astype(int), (10778, 10801, 10823)))), WOOD, 0); r = np.hypot(X - 10822, Y - 1403); L(B, (r < 19) & (r > 15.4) & (Y >= 1390), .36, WOOD, 0); L(B, (r < 19) & (r > 17.8) & (Y >= 1390) & (X < 10822), .50, WOOD, 0); an = np.arctan2(Y - 1403, X - 10822); L(B, (r < 16) & (np.abs(np.mod(an + .4, np.pi / 3) - .5) * r < 1.1) & (Y >= 1390), .38, WOOD, 0); L(B, r < 3.4, .46, WOOD, 0); st = (np.abs(X - 10768 - 1.4 * wave(Y, 9, 1990)) < 7 + (Y - 1390) * .12) & (Y >= 1390) & (Y < gd(10768)); L(B, st, .42 + .12 * (X < 10764), STONE, 0)
    # 小井：矮石圈，盖板掀在一边
    m = (np.abs(X - 9900) < 24 - 4 * np.clip((1403 - Y) / 4, 0, 1)) & (Y >= 1399) & (Y < np.round(at(BED, B.xs))[None] + 1) & (np.abs(X - 9900) > 13); L(B, m, np.where(Y < 1400.5, .74, .47 - .05 * (X > 9900)), STONE, 0); ladder(B, 9900, 1411, 1645, 1991, l=.50); brace(B, 9925, 1411, 9936, 1386, 4, 1992, .40)
def trim(B): xs = B.xs; g = np.where((xs < A1) & (xs > A0) | (xs > A2) & (xs < A3), 9e3, np.round(ground(xs)) + 1); B.a[(B.Y > g[None]) & ~cave(B.X, B.Y)[0] & ~cellar(B.X, B.Y)] = 0      # 木头不扎进地里
def go(x0=X0, x1=X1, step=700, pad=60):                 # 一段一段画，两头多画一点再裁掉，接缝看不出来
    SC.mkdir(exist_ok=True); h = Y1 - Y0; old = {n: Image.open(SC / f'{n}.png').convert('RGBA') if (SC / f'{n}.png').exists() else None for n in ('main', 'lower', 'cliff')}; O = {n: np.array(q) if q and q.size == (X1 - X0, h) else np.zeros((h, X1 - X0, 4), np.uint8) for n, q in old.items()}
    for a in range(x0, x1, step):
        b = min(a + step, x1); n0 = lambda: Board(a - pad, Y0, b - a + 2 * pad, h); put = lambda n, B: O[n].__setitem__((slice(None), slice(a - X0, b - X0)), B.a[:, pad:pad + b - a])
        A = n0(); import 桥石; 桥石.墙(A); 桥石.合(A); put('main', A); A = n0(); woods(A); east(A); trim(A); put('lower', A); A = n0(); valley(A); put('cliff', A); print(a, end=' ', flush=True)
    [Image.fromarray(q).save(SC / f'{n}.png') for n, q in O.items()]; Image.fromarray(river().a).save(SC / '河谷.png'); print()
def sky():
    import importlib.util; av = sys.argv; sys.argv = av[:1]; M = []
    for n, f in (('天_', HERE_.parent / '背景/天.py'), ('拼屏_', HERE_.parent / '把关/拼屏.py')): sys.path.insert(0, str(f.parent)); sp = importlib.util.spec_from_file_location(n, f); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K); M.append(K)
    sys.argv = av; return M
# 近坡、远坡在桥头断开：桥底下是河谷，坡不能横在桥洞后头。k：镜头左边走到哪儿时断口在屏幕右边沿
CUT = {'远坡_集': (.42, 7215, 11050), '近坡_集': (.70, 7760, 11330)}
def cutslope(n, a, x0):
    v, w, e = CUT[n]; h, wd = a.shape[:2]; X = np.arange(wd) + x0; Y = np.arange(h)[:, None]; pos = lambda c: 480 + (c - 1960 + 2060) * v; top = np.argmax(a[..., 3] > 0, 0); a = a.copy(); d = np.maximum(Y - top[None], 0); r = 14 * wave(Y * 1., 37, 1995) + 5 * wave(Y * 1., 11, 1996) + d * .35 - 16 * np.exp(-d / 6.); a[(X[None] > pos(w) - 30 + r) & (X[None] < pos(e) + 30 - r)] = 0; return a
_H, _P = {}, {}
def houses(im, cx, cy, back, prop=True):               # sand-houses 画好的房子和摊子：只借来看配不配，不拷
    F = CLOUD / 'art/sand_town/沙漠房子/成品/集市'
    if not _H: _H.update(json.loads((F / '件.json').read_text()))
    D = _H.get('件', _H); I = [(v.get('先后', 0), k, v) for k, v in (D.items() if isinstance(D, dict) else [(q['名'], q) for q in D]) if isinstance(v, dict) and 'at' in v]
    for z, n, v in sorted(I, key=lambda q: q[0]):
        if (z < 60) != back or n.startswith('前景') or '点着' in n or (v.get('时') or v.get('什么时候') or ['afternoon']).count('afternoon') == 0: continue
        t = np.array(Image.open(F / f'{n}.png').convert('RGBA')); x, y = map(round, v['at'])
        if back: t[np.arange(t.shape[0])[:, None] + y > at(ST, np.arange(t.shape[1]) + x)[None] + 24] = 0      # 后排的剪影一直画到 y 860，会从桥洞顶上露出来：街面往下 24 格就不要了
        t = Image.fromarray(t); im.paste(t, (round(v['at'][0]) - cx, round(v['at'][1]) - cy), t)
def shot(M, cx, cy, ox=None, oy=None, h=1, layers=('河谷', 'cliff', 'main', 'lower')):
    S_, K = M; S_.景(6000, 200)
    if not _P:
        for i, (q, a) in enumerate(S_.景层):
            if q['名'] in CUT: S_.景层[i] = (q, cutslope(q['名'], a, q['x']))
        _P.update({n: Image.open(SC / f'{n}.png').convert('RGBA') for n in ('河谷', 'cliff', 'main', 'lower')})
    P = _P; far = [z for z in S_.景层 if '坡' not in z[0]['名']]; near = [z for z in S_.景层 if '坡' in z[0]['名']]; all_ = list(S_.景层)
    S_.景层[:] = far; im = Image.fromarray(S_.景(cx - 1960, cy - 377)); S_.景层[:] = all_; put = lambda t, x, y: im.paste(t, (int(x), int(y)), t)
    v = FAR['v']; put(P['河谷'], FAR['at'][0] - round((cx - FAR['cam'][0]) * v[0]), FAR['at'][1] - round((min(cy, 857) - FAR['cam'][1]) * v[1])); cy2 = min(max(cy - 377, -290), 480)
    for q, a in near: put(Image.fromarray(a), q['x'] - round((cx + 100) * q['速'][0]), q['y'] - round((cy2 - 181) * q['速'][1]))
    put(P['cliff'], X0 - cx, Y0 - cy); h and houses(im, cx, cy, True); put(P['main'], X0 - cx, Y0 - cy); put(P['lower'], X0 - cx, Y0 - cy); h and houses(im, cx, cy, False)
    if ox: t = K.D.octo_lit(); t = t if hasattr(t, 'getbbox') else Image.fromarray(np.asarray(t).astype(np.uint8)); im.alpha_composite(t, (ox - cx - 48, max(0, round(oy) - cy - 61)))
    return im.convert('RGB')
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == '画': go(*map(int, A[1:3]))
    if A[0] == '河谷': Image.fromarray(river().a).save(SC / '河谷.png')
    if A[0] == '看':
        K = sky(); R = []
        for q in A[1:]: v = [int(float(z)) for z in q.split(',')]; v += [None] * (4 - len(v)) if len(v) < 4 else []; R.append(shot(K, *v)); R[-1].save(SC / f'{len(R) - 1}.png')
        n = 3; W = Image.new('RGB', (n * 484, -(-len(R) // n) * 274)); [W.paste(r, (i % n * 484, i // n * 274)) for i, r in enumerate(R)]; W.save(SC / '看.png')
    if A[0] == '全': T = Image.new('RGBA', (X1 - X0, Y1 - Y0), (240, 208, 170, 255)); [T.alpha_composite(Image.open(SC / f'{n}.png')) for n in ('cliff', 'main', 'lower')]; T.convert('RGB').save(SC / '看.png')
    if A[0] == '交':
        raise SystemExit('老的西半条样张，不再用；现在用 集切.py')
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
