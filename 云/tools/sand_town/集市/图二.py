"""定调图二：桥洞里的后巷，同一天下午。亮的只有左上角斜进来的一片太阳，和桥洞另一头那块口子。"""
from 集库 import *; from 桥 import bridge, weeds, hole, circ, ARCH; from 房库 import bird
P = Pic(8572, 846); A1, A2 = ARCH[1], ARCH[0]; FL, UP, HG = 1098, 968, 952
COOL = shade_(.745, .034, 200, .52); COOL2 = shade_(.60, .034, 205, .56); COOLP = shade_(.86, .030, 200, .26)
def sun(X, Y): return (X - 8572) * .66 + (Y - 846) < 116 + 5 * wave(X - .4 * Y, 19, 4) + 9 * (np.abs(X - 8664 + .5 * (Y - 880)) < 9) - 13 * (np.abs(X - 8716) < 12)      # 斜进来的那片太阳，边上是楼上棚子的影子
def outside():                                            # 桥洞另一头：晒白了的干河，对岸
    Y, X = np.mgrid[0:270, 0:480] + .5; X += P.x0; Y += P.y0; a = np.zeros((270, 480, 4), np.uint8); a[..., 3] = 255; f = lambda m, *c: a.__setitem__((m, slice(0, 3)), from_lch(*c)[:3]); f(Y > 0, .915, .030, 84); f(Y < 925 + 3 * wave(X, 40, 2), .895, .018, 95)
    for i, (y, L, C, h) in enumerate(((968, .865, .038, 70), (986, .845, .044, 64), (1006, .865, .046, 70), (1034, .885, .044, 76), (1064, .870, .048, 72))):
        e = y + 4 * wave(X, 47, 5 + i) + 1.6 * wave(X, 13, 9 + i); m = Y > e; f(m, L, C, h); n = fnoise(X, Y * 2.2, 40, 20, 30 + i); f(m & (n > .42), L + .018, C, h + 4); f(m & (n < -.46), L - .022, C, h - 4); f(m & (Y < e + 1.6), L + .03, C - .01, h + 6)
    g = lambda t, L, C, h: (L * (1 - t) + .87 * t, C, h)
    f((np.abs(X - 8996 - .12 * (1060 - Y)) < 1.1) & (Y < 1061) & (Y > 1044), *g(.55, .55, .04, 50))
    for bx, by, rx, ry in ((8998, 1040, 10, 5.6), (8991, 1044, 6, 3.6), (9005, 1044, 6, 3.4)): q = np.hypot((X - bx) / rx, (Y - by) / ry) + .22 * wave(X * 1.3 + Y, 3, 4); f(q < 1, *g(.55, .60, .05, 108)); f((q < 1) & (X - bx + (Y - by) * 1.6 < -2), *g(.55, .70, .05, 100))
    P.im = Image.fromarray(a)
def rear():                                               # 桥洞里头那一层：退进去的第二圈拱、木板隔墙、草帘、旧布；留一块口子
    s = P.board(); X, Y = s.X, s.Y; cx, cy, r = circ(A1); ins = hole(s, A1, 2); r2 = r - 17; far = (np.hypot(X - cx, Y - cy) < r2) | ((np.abs(X - cx) < r2) & (Y > cy)); stonewall(s, ins & ~far, 0, 17, mats=(ST2, ST1, ST2))
    # 隔墙：一家一家钉的板子，高矮不齐，后头漏光的只有缝大的那几处
    for n, (a, b, y0, y1, M) in enumerate(((8764, 8812, 905, 1100, PLKV), (8806, 8862, 978, 1100, PLKV.new(L=.52)), (8858, 8902, 990, 1100, OLDW), (9010, 9060, 1006, 1100, PLKV), (8764, 8800, 880, 990, OLDW), (9012, 9062, 944, 984, PLKV.new(L=.60)))):
        s.put(-3 + n % 2 * 2., far & (X > a + .6 * wave(Y, 17, n)) & (X < b + .8 * wave(Y, 21, n + 2)) & (Y > y0 + 5 * (cellrand(np.floor((X - a) / 7), n, 3) - .5)) & (Y < y1), M)
    s.put(-5, far & (Y > 1100), DARKI, .4)
    s.put(-3, far & (Y > UP + 2) & (Y < 985 + wave(X, 9, 4)), OAK, -.6); s.post(8762, 985, 9100, 982, 5, OAK, -2, seed=3); s.post(8762, 893, 9100, 896, 5, OAK, -2, seed=4); s.post(8903, 1100, 8905, 896, 5.5, seed=6, z=-1); s.post(9012, 1100, 9008, 896, 5, seed=7, z=-1)
    # 草帘、旧布：从上面那根梁垂下来，长短不一
    for n, (a, b, y, l, M, st) in enumerate(((8938, 8976, 898, 36, STRAWM, 1), (8978, 9004, 898, 47, STRAWM.new(L=.66), 1), (9010, 9060, 898, 41, STRAWM, 1), (8908, 8936, 985, 32, RAW, 0), (8984, 9009, 985, 46, SLATE.new(C=.015), 0), (9016, 9060, 985, 25, STRAWM, 1), (8820, 8850, 988, 38, OCHR, 0))): s.cloth(a, b, y, l, M, 1, n * 5 + 2, stripes=(M.new(L=M.L - .035), lambda u, v: np.mod(v, 5) < 1.4) if st else None, amp=.8 if st else 2.2, sag=.3)
    # 隔墙上：一块搁板，几只碗，挂着的草帽和勺子
    s.slab(8868, 1046, 8899, 1048.6, 6, PLK, -1); [s.rod(x, 1056, x, 1048, 2, POLE, -1) for x in (8872, 8895)]; [s.dome(x, 1046 - h * .5, w, h * .6, 4, M, 0) for x, w, h, M in ((8874, 4, 5, BISQ), (8883, 3.4, 8, GREYW), (8892, 4.2, 5, CLAY))]; s.dome(8824, 1052, 7.6, 7.2, 3, STRAWM, 0); s.dome(8824, 1051, 3.6, 3.4, 3, STRAWM, 3); s.rod(8842, 1044, 8842, 1062, 1.6, POLE, 0); s.dome(8842, 1064, 2.6, 3, 2, CLAY, 0); s.rod(8836, 1043.6, 8850, 1043, 2, POLE, 0)
    s.lift += 1.5 * np.clip(1 - np.hypot((X - 8925) / 105, (Y - 1075) / 75), 0, 1)
    a = remap(s.finish(gain=.8), COOL2); P.lay(a)
def hut(s):                                               # 写信的小屋：木板拼的，撑在拱里
    X, Y = s.X, s.Y; W1 = PLKV.new(L=.60, C=.042); s.put(3, (X > 8797) & (X < 8935) & (Y > 894) & (Y < UP), W1); s.put(4.2, (X > 8850) & (X < 8879) & (Y > 906) & (Y < 951 + 1.5 * wave(X, 6, 3)), OLDW, .3); s.put(4.4, (X > 8911) & (X < 8934) & (Y > 936) & (Y < UP), PLKV.new(L=.54), 0)
    for x, w in ((8798, 4.6), (8851, 4), (8934, 4.6)): s.post(x, UP, x + .8, 893, w, OAK, 5, seed=x)
    s.put(-3, (X > 8807) & (X < 8847) & (Y > 907) & (Y < 939), Mat(.52, .070, 66, .5, (14, 9)), -.3 - .04 * np.hypot(X - 8836, Y - 926) + .3, over=True); [s.slab(*q, 4, POLE, 3) for q in ((8804, 904, 8850, 907.6), (8803, 938.6, 8852, 942.6), (8804, 906, 8807.4, 940), (8846.6, 906, 8850, 940))]
    s.slab(8803, 897, 8851, 905.5, 9, PLKV, 5, .5, seed=5); [s.rod(x, 912, x + 2, 904, 1.8, POLE, 9) for x in (8809, 8843)]
    s.put(4.5, (X > 8876) & (X < 8912) & (Y > 906) & (Y < UP), POLE, -.1); s.put(-4, (X > 8880) & (X < 8908) & (Y > 910) & (Y < UP), DARKI, 0, over=True); 
    # 屋顶：两层旧板，铺一张旧席，压着石头
    s.slab(8790, 890, 8942, 894.6, 9, PLK, 4, .3, seed=11); [s.slab(a, 894, b, 897.6 + n % 2, 7, PLK, 3, -.2, seed=n + 20) for n, (a, b) in enumerate(((8792, 8834), (8836, 8872), (8875, 8909), (8911, 8940)))]; s.cloth(8896, 8926, 890, 11, STRAWM.new(L=.66), 11, 4, amp=.8, sag=0)
    for x, w, h in ((8866, 6, 4.4), (8876, 4.4, 3.4), (8916, 5.6, 4.2)): s.dome(x, 890.5 - h * .55, w, h, 4, ST2, 6, seed=x, rough=.12)
def main():
    s = P.board(); X, Y = s.X, s.Y; d, body = bridge(s); s.I[hole(s, A1)] = -1; s.Z[hole(s, A1)] = EMPTY
    wet = np.clip((Y - 960) / 130, 0, 1); streaks(s, body & (np.abs(X - 8742) < 15), 852, 230, 5, 1.1, dens=.45); streaks(s, body & (np.abs(X - 8700) < 26), 960, 130, 9, .9, dens=.5); streaks(s, body & (X < 8680), 958, 60, 12, .8)
    moss(s, body & (Y > 1010 - .5 * (X - 8690) + 20 * wave(X, 23, 3)) & (X > 8676), 3, .42); moss(s, body & (np.hypot(X - 8975, Y - 1069) < 231) & (X < 8850) & (Y > 930), 6, .55); moss(s, body & (Y > 975) & (X < 8676), 8, .62); moss(s, body & (np.abs(X - 8742) < 12) & (Y > 900), 11, .45)
    # 陶管：楼上的水从这儿淌下来
    y = 840
    while y < 1052: s.rod(8745 + .6 * math.sin(y), y, 8745 + .6 * math.sin(y + 20), y + 21, 6.6, CLAY.new(L=.60, C=.06, tex=None), 7, 0, w1=5.6, seed=y); s.slab(8740.4, y - 1, 8749.8, y + 2.6, 3, CLAY.new(L=.62, C=.06, tex=None), 8, .3); y += 22
    [s.slab(8739, y, 8752, y + 2, 9, IRONJ, 7) for y in (884, 972)]
    # 剃头的小桥洞：里头黑，挂一块布
    stonewall(s, hole(s, A2), -14, 23, mats=(ST2, ST1, ST2)); s.K[hole(s, A2)] -= 1.6 + 1.2 * np.clip((1075 - Y[hole(s, A2)]) / 60, 0, 1); s.slab(8590, 1068, 8628, 1071, 4, PLK, -13); [s.dome(x, 1064.5, 2.6, 3.6, 3, M, -11) for x, M in ((8597, CLAY), (8605, GREYW), (8619, BISQ))]; s.post(8560, 1079, 8656, 1077, 3, seed=31, z=-4); s.post(8650, 1140, 8649, 1076, 3.6, seed=32, z=-5); s.awning(8556, 8651, 1079, 11, (WASH, CREAM), -4, 8, 6, seed=12, w=13, sag=2); s.rope([(8662, 1030), (8662, 1052)], 0, 1.2, z=-6)
    # 下河的台阶，接到木廊
    for i in range(7): x = 8676 + i * 7.4; s.slab(x, 1136 - i * 5.4 - 5, 8734, 1136 - i * 5.4 + 3, 8 - i * .4, (ST2, ST1, ST3)[i % 3], 3, .2, seed=i)
    # 写信层、木廊：板子一块一块，底下的梁头露着
    def deck(x0, x1, y, seed, th=5):
        r = np.random.default_rng(seed); x = x0; s.put(0, (X > x0 + 1) & (X < x1 - 1) & (Y > y - .4) & (Y < y + th + 2), PLK, -1.2); s.rod(x0 + 2, y + th + 2.4, x1 - 2, y + th + 3, 5.6, OAK, 1, -.2, seed=seed)
        while x < x1 - 4: w = min(r.uniform(17, 34), x1 - x); s.slab(x + .4, y + r.uniform(-.2, .2), x + w, y + th + r.uniform(-.8, 1.2), 9 + r.uniform(-1, 1), PLK.new(L=.60 + r.uniform(-.035, .035)), 1, .3, seed=int(x)); x += w
        for q in np.arange(x0 + 7, x1 - 4, 19): s.put(8.5, (np.abs(X - q - 2 * wave(q, 3, seed)) < 2.3) & (np.abs(Y - y - th - 4.4) < 2.2), OAK.new(tex=None), .5)
    for n, (x, g, w) in enumerate(((8792, 2, 5.6), (8874, -3, 5), (8968, 3, 5.6), (9042, -2, 5))): s.post(x, FL + 1, x + g, UP + 3, w, z=1, seed=n + 41, wob=.9); s.post(x + 5, FL + 40, x - 1, FL + 4, w + 1, z=1, seed=n + 51); [s.rod(x + g + q * 1.0, UP + 24, x + g + q * 16, UP + 8, 3, POLE, 1, seed=n) for q in (-1, 1)]
    s.rod(8765, 1012, 8806, 973, 4.4, POLE, 3, seed=9); deck(8784, 9064, UP, 5); deck(8728, 9110, FL, 9, 6); hut(s)
    # 屋顶到拱底撑着的两根，屋后的横杆；晾着的信
    s.rope([(8937, 912), (8988, 908)], 6, 1.2, z=6)
    s.post(8986, UP, 8989, 900, 3.6, seed=61, z=2)
    for x, l, k in ((8942, 11, 1), (8953, 9, -1), (8963, 12, 1), (8976, 10, -1)): yy = 912 + 24 * ((x + 4 - 8937) / 51) * (1 - (x + 4 - 8937) / 51) - .1 * (x - 8937); s.poly([(x, yy), (x + 8, yy + k * .6), (x + 8 + k, yy + l + k), (x + k, yy + l)], 5, PAPER, .3 * k); s.stain((X > x + 2) & (X < x + 7) & (np.abs(Y - yy - 4 - .5 * k) < .6), SLATE, -1); s.stain((X > x + 2) & (X < x + 5) & (np.abs(Y - yy - 7) < .6), SLATE, -1)
    # 糖水铺：吊在桥外面的一块板
    for x, g in ((8580, 2), (8700, -2)): s.rope([(x + g, 800), (x, HG)], 0, 2, z=9)
    s.rod(8590, 975, 8580, 957, 3.6, POLE, 2, seed=3); s.rod(8688, 978, 8700, 957, 3.6, POLE, 2, seed=4); s.rod(8574, HG + 7, 8706, HG + 7, 5, OAK, 5, seed=7); r = np.random.default_rng(3); x = 8574
    while x < 8704: w = min(r.uniform(15, 27), 8706 - x); s.slab(x + .3, HG + r.uniform(-.2, .2), x + w, HG + 5 + r.uniform(-.6, 1), 9, PLK.new(L=.60 + r.uniform(-.03, .03)), 6, .3, seed=int(x)); x += w
    s.post(8585, HG, 8584, 903, 3.4, z=8, seed=71); s.post(8637, HG, 8638, 905, 3.4, z=8, seed=72); s.slab(8587, 931, 8636, 934.4, 7, PLK, 9, .4, seed=77); s.put(12, (X > 8589) & (X < 8634) & (Y > 934) & (Y < HG), PLKV)
    weeds(s, ((8790, 942, -8), (8834, 898, 14), (8850, 888, 10), (8700, 1010, 9), (8722, 1062, -9), (8748, 1066, -10), (8742, 1068, -7), (8757, 1040, 12), (8640, 1020, 10)))
    a = s.finish(gain=1.1); Q = sun(X, Y); a = remap(remap(a, COOL, ~Q), HOT, Q); P.lay(a)
HOT = lambda l, p, q: (.62 + (l - .62) * 1.12 + .055, p + .004, q + .018)
IRONJ = Mat(.44, .015, 60, 0)
def ladders():
    s = P.board(); s.rod(8877, 911, 8911, 910.4, 2.4, POLE, 4); s.cloth(8880, 8901, 911, 48, MUSTD, 1.5, 7, stripes=(RUST, lambda u, v: (v > 38) & (v < 41)), amp=2.8, fold=4.4, sag=0, taper=.12); P.lay(remap(s.finish(), shade_(.93, .03, 100, .06))); s = P.board(); s.ladder(8616, 800, HG + 1, 13, seed=3, z=10); s.ladder(8680, HG + 3, 1137, 13, seed=5, z=6); s.ladder(9000, 800, UP + 1, 13, seed=9, z=8); P.lay(remap(s.finish(), shade_(.88, .03, 200, .25), ~sun(s.X, s.Y)))
def light():                                              # 口子里漏进来的光：地板上一块，柱子边上一道，空气里淡淡一束
    a = np.array(P.im); Y, X = np.mgrid[0:270, 0:480] + .5; X = X + P.x0; Y = Y + P.y0
    a = remap(a, lambda l, p, q: (l + .055, p * .9 + .002, q * .9 + .006), (X > 8906 - .42 * (Y - 1030)) & (X < 8984 - .42 * (Y - 1030)) & (Y > 1030) & (Y < FL + 1) & (a[..., :3].max(-1) < 150)); a = remap(a, lambda l, p, q: (l + .15, p + .004, q + .022), (X > 8872) & (X < 8962) & (Y >= FL - 1) & (Y < FL + 3)); P.im = Image.fromarray(a)
def folkin():
    Q = CLOUD / 'art/sand_town/小物件'; J = lambda *a, x, y, f=COOLP, **k: P.spr(jar(*a, **k), x, y, f); img = lambda n, x, y: P.pic(np.array(Image.open(Q / f'{n}.png').convert('RGBA')), Image.open(Q / f'{n}.png').width // 2, Image.open(Q / f'{n}.png').height - 1, x, y, COOLP)
    # 写信的，从窗口看进去；桌上一摞纸
    q, _, ax = prop_png(folk(3, h=44, robe=RAW, hat='cap', hatm=SLATE, step=1)); a = np.array(q); a = a[:26]; P.pic(a, ax, a.shape[0] - 1, 8830, 938, shade_(.92, .04, 70, .25), -1); P.spr(jar(2.4, 5, GREYW, P_JUG), 8813, 938, COOLP)
    s = P.board(); s.slab(8816, 936, 8826, 938.4, 3, PAPER, 3, .2); s.slab(8803, 938.6, 8852, 942.6, 5, POLE, 3); P.lay(remap(s.finish(), COOLP))
    # 糖水铺
    q, _, ax = prop_png(folk(6, h=41, robe=OCHR, hat='scarf', hatm=CREAM, step=1, skin=1)); a = np.array(q)[:16]; P.pic(a, ax, a.shape[0] - 1, 8600, 931); s = P.board(); s.awning(8578, 8644, 904, 7, (CREAM, SAGE.new(L=.70, C=.060)), 9, 9, 4, seed=5, w=8.4, sag=1.2, lit=.2); b = s.finish(); K = sun(s.X, s.Y); P.lay(remap(remap(b, COOL, ~K), HOT, K))
    TEA = Mat(.60, .115, 58, .2); GL = Mat(.74, .035, 190, .2)
    for x, r, h, m in ((8592, 3.6, 9, GL), (8609, 3.4, 8, BISQ), (8627, 4, 10, TEA)): P.spr(jar(r, h, m, P_JAR, seed=x), x, 931)
    P.spr(jar(9.5, 27, OCHR.new(L=.72, C=.04), P_JAR, drip(SAGE, .62, 3), seed=5), 8651, HG)
    P.ground(8686, HG, 12, .8); P.spr(folk(17, h=30, robe=WASH, hat='hair', step=1, skin=1), 8689, HG, COOLP, -1)
    img('劈好的柴', 8790, FL); P.spr(basket(11, 17, 5, m=TWIG), 8960, UP, COOLP) if False else img('通铺的木箱', 8960, UP); J(9, 24, BISQ, P_VAT, x=9036, y=UP, seed=2)
    P.ground(8838, FL, 50, .8); P.who('sand_yange', 8838, FL, f=COOLP); P.ground(9026, FL, 16, .8); P.spr(folk(12, h=47, robe=RUST, hat='scarf', hatm=RAW, carry='head', cm=RAW, step=3), 9026, FL, COOLP, -1)
    P.spr(folk(14, h=46, robe=SAGE, hat='straw', step=1), 8602, 1137, shade_(.62, .03, 210, .45)); P.spr(bird(flip=-1), 8812, 890, COOLP)
    P.spr(basket(11, 16, 7), 8893, FL, COOLP); P.ground(8938, FL, 40, .78); P.who('octo', 8938, FL, f=shade_(.97, .0, 0, .04))
if __name__ == '__main__':
    outside(); rear(); main(); light(); folkin(); ladders(); P.save('定调二_桥洞后巷')
