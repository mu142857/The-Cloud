"""main：下街的路面（碎瓦、扁石头）、底下一层层的土、地窖的顶和地。地窖和两个竖井挖空，后壁在 cliff 层。"""
from 浮雕 import *
import 地下 as DX
S = Relief(y0=396, h=144, base=400); X, Y = S.X, S.Y; g = np.round(line_at(STREET, X[0])); c = np.round(line_at(CAVE, X[0])); G, C = np.broadcast_to(g, X.shape), np.broadcast_to(c, X.shape); D = Y - G; roof = roofline(X)
from 剖面 import SO
solid = (Y > G) & ((Y < roof) | (Y > C)); shaft = lambda x, w: np.abs(X - x) < w; solid &= ~(shaft(830, 11.2) & (Y > G + 4) & (Y < C)) & ~(shaft(1330, 11.2) & (Y < C))
lv = np.zeros(X.shape, int)
for i, t in enumerate((4, 14, 27, 60)): lv += D > t + 3.2 * wave(X, 81 + 9 * i, 30 + i) + 1.1 * wave(X, 19, 40 + i) + .4 * wave(X, 5, 50 + i)
z = 12 + 1.8 * wn(X, Y, 41, 23, 3) + 1. * wn(X, Y, 15, 11, 4) - 4 * (1 - np.sqrt(np.clip(1 - np.clip(1 - (roof - Y) / 3.5, 0, 1) ** 2, 0, 1))) * (Y < roof)      # 洞顶的边往里圆进去
for i in range(5): S.put(z, solid & (lv == i), SO[i], over=True)
DX.basecoat(S, solid, D); DX.jarpit(S, solid); DX.claypit(S, solid)
r = np.random.default_rng(6)
def rockin(x, y, w, M, k=-.3, seed=0, h=.62): S.dome(x, y, w, w * h, 3, M, k=k, seed=seed, rough=.42)
for i, (x, dy, w) in enumerate(((22, 17, 5), (31, 21, 3), (188, 14, 3.4), (208, 22, 5), (302, 29, 4), (470, 30, 5), (642, 20, 4), (668, 15, 3), (742, 27, 7), (924, 16, 4), (1216, 18, 6), (1290, 26, 4), (1391, 22, 5), (1428, 15, 3))): rockin(x, line_at(STREET, x) + dy, w * (.8 + .5 * (i * 7 % 5) / 4), (ROCKG.new(L=.585 - .004 * dy, C=.042, h=38), ROCKG.new(L=.62 - .004 * dy, C=.050, h=50), ROCKG.new(L=.55 - .004 * dy, C=.036, h=26))[i % 3], seed=i, h=.44 + .3 * (i * 3 % 4) / 3)
def shardbed(x0, x1, dy, n, seed):                      # 埋在土里的一窝碎瓦：以前倒的废瓦，平躺着叠
    q = np.random.default_rng(seed)
    for i in range(n): x = q.uniform(x0, x1); y = line_at(STREET, x) + dy + 3.2 * q.normal(); a = q.uniform(-.22, .22); w = q.uniform(3., 6); S.rod(x - w, y - a * w, x + w, y + a * w, q.uniform(2.2, 3.2), [T_BURN, T_OLD, CLAY.new(C=.066), T_NEW][q.integers(0, 4)].new(L=.625 - .004 * dy), z=12.5, k=q.uniform(-.7, .3), seed=i)
shardbed(690, 716, 30, 7, 3)
for x, y0, L_ in ((548, 404, 34), (560, 404, 27), (574, 404, 31)): S.rod(x, y0, x + (x - 560) * .7, y0 + L_ * .55, 6.4, LOG.new(L=.49, C=.04), z=12, w1=4, wob=.8, seed=x, grain=False); S.rod(x + (x - 560) * .7, y0 + L_ * .55, x + (x - 560) * 1.6 + 3, y0 + L_, 4, LOG.new(L=.47, C=.04), z=12, w1=1.6, wob=.8, seed=x + 1, grain=False)      # 槐树的根
P = T_OLD.new(L=.575, C=.05, tex=lambda u, v, s: -1.2 * (np.mod(u, 19) < 1.1) + .5 * (np.mod(u, 19) > 16)); S.rod(236, 424, 352, 427.5, 7, P, z=12, k=-.2, grain=False); S.dig(np.hypot(X - 236, Y - 424) < 2.6, 4, Mat(.36, .03, 24, 0), -.4)      # 面铺底下的陶水管
# 洞地：踩出来的一条，亮一点；旧水道那段湿
fl = (Y > C) & (Y < C + 4 + 1.2 * wave(X, 23, 81)); wet = bumpx(X, -60, 440, 26); S.put(15, fl, Mat(.555, .046, 44, .5, (17, 3)), over=True); S.stain(fl & (wet > .5), Mat(.475, .030, 10, .4, (21, 3)), .2); S.stain(fl & (Y < C + 1.1), None, .9)
for i, (x, w) in enumerate(((64, 6), (118, 4), (262, 5), (428, 5), (596, 4), (866, 6), (1184, 5), (1236, 4), (1402, 6))): y = line_at(CAVE, x); S.dome(x, y + 3.4, w, w * .7, 3, ROCKG.new(L=.50, C=.028, h=36), z=15, seed=i, rough=.2)
S.I[(Y < C) & (Y > roof) | (Y < G)] = -1; S.Z[S.I < 0] = EMPTY
for x in (830, 1330):                                   # 竖井两边镶的木框
    for a in (-13.4, 13.4): S.rod(x + a, line_at(STREET, x) + (4 if x == 830 else 0), x + a, roofline(np.array([x * 1.]))[0] + 7, 4.6, LOG.new(L=.50), z=13, seed=int(x + a))
S.slab(1312, line_at(STREET, 1330) + .2, 1319.4, line_at(STREET, 1330) + 5, 3, PLANK.new(L=.66), z=14, seed=1); S.slab(1340.6, line_at(STREET, 1330) + .2, 1348, line_at(STREET, 1330) + 5, 3, PLANK.new(L=.66), z=14, seed=2); S.slab(816, line_at(STREET, 830) + .3, 844, line_at(STREET, 830) + 4, 3, PLANK.new(L=.58), z=14, seed=3)
DX.street(S, (S.I >= 0) & (Y < roof), G, 0, 1440, 6, doors=((66, 30), (370, 34), (926, 28), (1386, 26)), bricks=((214, 30), (690, 34), (1262, 26)), puddles=((250, 9), (1016, 10)), bare=((286, 340), (560, 600), (1090, 1190)), skip=((815, 845), (1311, 1349)))
for i, (x, h, n) in enumerate(((4, 8, 7), (180, 9, 9), (197, 6, 5), (214, 7, 6), (442, 5, 5), (536, 9, 8), (584, 8, 8), (604, 5, 4), (874, 7, 6), (906, 5, 5), (1040, 8, 8), (1052, 5, 4), (1166, 6, 6), (1256, 5, 5), (1312, 7, 7), (1352, 6, 5), (1412, 8, 8))): S.grass(x, line_at(STREET, x) + .4, h, n, GR.new(h=96 + (i * 7) % 13, C=.056, L=.585 if i % 3 else .64), i, z=15)
S.light(gain=.8, T=10); y_ = np.clip((Y - 400) / 60, 0, 1); S.k -= .5 * y_ * (Y > C)
im = S.paint(None); full = Image.new('RGBA', (GW, GH)); full.alpha_composite(Image.fromarray(im), (0, 396)); out_png(full, 'main')
