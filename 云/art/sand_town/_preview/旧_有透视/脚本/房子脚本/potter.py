import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 镇库 import *
"""做陶的一家（奶奶、两口子、一个小孩），住和干活在一起。夯土墙的长屋，一间睡觉吃饭；左边接一个麻布棚拉坯；右后院一口馒头小窑。
布局、为什么这么放，写在 art/sand_town/_design/设计.md。"""
b = Town('potter', X=306, Y=172, Z=96, left=78, right=40, front=24)
HX0, HX1, HZ0, HZ1, WH = 96, 218, 16, 66, 80                 # 住的那间
W_ = EARTH.new(tex=t_earth); WIN = Mat(.69, .040, 66, .7, (15, 11), t_lime(.70, 0))      # 外面夯土，屋里刷白灰
FL = Mat(.56, .066, 46, .8, (13, 6), lambda u, v, s: .7 * (fnoise(u, v * 2.4, 23, 13, s) > .3) - .7 * (np.abs(fnoise(u, v * 2.4, 31, 19, s + 3)) < .03))
# ================ 屋身
b.box(HX0, HX0 + 7, 0, WH, HZ0, HZ1, W_).R.__dict__.update(lay='room', mat=WIN)
r = b.box(HX1 - 7, HX1, 0, WH, HZ0, HZ1, W_)
bk = b.box(HX0, HX1, 0, WH, HZ1 - 6, HZ1, W_); b.room_wall(bk.F, WIN)
with b.on('facade'):
    f = b.box(HX0, HX1, 0, WH, HZ0, HZ0 + 7, W_); f.R.lay = 'shell'
with b.on('room'): b.quad([(HX0 + 7, 1.2, HZ0 + 7), (HX1 - 7, 1.2, HZ0 + 7), (HX1 - 7, 1.2, HZ1 - 6), (HX0 + 7, 1.2, HZ1 - 6)], FL); b.box(HX0 + 2, HX1 - 2, -1, 1.2, HZ0 + 2, HZ0 + 7.2, FL)
rf = b.roofx(HX0, HX1, HZ0, HZ1, WH, 30, over=(7, 10), wall=W_, seed=1, gone=[(92, 24, 17, 15)], fresh=[(30, 14, 19, 10), (116, 38, 9, 6)], old=.05)
# 陶管接起来的烟囱：三截，口径不一样，接口抹泥
CX, CZ = 194, 47
b.cyl(CX, CZ, 8.5, 96, 106, EARTH, 16, r1=7); 
for y0, y1, r0, r1, m in ((105, 118, 5.6, 5.2, T_OLD), (117, 129, 5.4, 5.0, T_BUFF), (128, 139, 5.6, 5.0, T_OLD.new(L=.52))): b.cyl(CX, CZ, r0, y0, y1, m.new(amp=.5, tex=lambda u, v, s, h=y1 - y0: -.9 * (v > h - 2) + .6 * (v < 1.4)), 16, r1=r1)
b.cyl(CX, CZ, 6.4, 138, 141, SOOT.new(L=.46), 16, cap=DARK)
# ================ 前墙：门、窗、过梁
dw, dh = 31, 62; du, wu = 72, 17
with b.on('facade'):
    b.hole(f, du, 1.2, dw, dh, dk=.2); b.lintel(f, du, 0, dw, h=5.5) if 0 else b.lintel(f, du, dh + 1.2, dw, h=5.5)
    b.hole(f, wu, 31, 30, 27); b.lintel(f, wu, 58, 30, 5, 4.5); b.grille(f, wu, 31, 30, 27, 3, bar=1.7); b.lbox(f.F, wu - 3, wu + 33, 27.6, 31, -4, 1, OAK)
    b.shutter(f, wu - 17, 31, 13.5, 27, OLDW.new(L=.57, C=.066, h=48)); b.shutter(f, wu + 33.5, 31, 13.5, 27, OLDW.new(L=.57, C=.066, h=48))
    # 门：木框，一扇往里开着；麻布门帘撩到一边
    for a, c in ((du, du + 2.6), (du + dw - 2.6, du + dw)): b.lbox(f.F, a, c, 1.2, dh + 1.2, 1.5, 4, OAK.new(tex=None))
    p = Pad(dw + 2, 46); cloth(p, 1, 13, 45, 41, LINEN, 3, stripe=(ROSE, 40, 3), taper=-.03, sag=1); p.bar(0, 44.5, dw, 44.5, 2, OAK.new(tex=None)); b.sprite(HX0 + du + dw / 2 - .5, 18.6, HZ0 + 5, p.spr())
    b.box(HX0 + du - 5, HX0 + du + dw + 5, 0, 1.6, HZ0 - 9, HZ0 + 1, Mat(.60, .035, 60, .8, (9, 6), t_earth and (lambda u, v, s: -.8 * (np.abs(fnoise(u, v, 17, 11, s)) < .05))))
    # 檐下：一串洋葱、一把干草药，挂在椽子上
    for x, n, m, hh in ((59, 5, Mat(.66, .10, 58, 0), 30), (66.5, 4, Mat(.55, .095, 20, 0), 24)):
        p = Pad(12, hh); p.bar(6, 6, 6, hh, 1.4, STRAW_)
        for i in range(n): cx, cy = 6 + (-1.6 if i % 2 else 1.4), 4 + i * 4.4; q = np.hypot((p.X - cx) / 2.5, (p.Y - cy) / 2.4); p.put(q < 1, m, 1.2 - 1.1 * ((p.X - cx) * .6 - (p.Y - cy) * .5 > .3)); 
        b.sprite(HX0 + x, 70 - hh, HZ0 - 3.5, p.spr())
# 右侧墙：小窗、靠墙的柴垛
b.sidewin(r.R, 21, 40, 16, 15)
g = np.random.default_rng(4)
for j in range(5):
    for i in range(6 - j // 2): z = 22 + i * 7.2 + (j % 2) * 3 + g.uniform(-.8, .8); y = .5 + j * 5.4; b.box(HX1, HX1 + g.uniform(9, 14), y, y + 5.2, z, z + 7, Mat(.60 + g.uniform(-.05, .05), .06, 58, 0, tex=None), front=OAK.new(tex=None), side=Mat(.69 + g.uniform(-.05, .04), .06, 66, 0))
# ================ 室内：灶、炕、桌、架子
with b.on('room'):
    ax, az = HX0 + 7, HZ1 - 6
    # 左：炕（土台，铺席子、被子），后墙开一扇小窗
    k = b.box(ax, ax + 45, 0, 18, HZ0 + 18, az, Mat(.64, .055, 58, .7, (9, 7), t_rammed), top=STRAW_.new(L=.68, tex=lambda u, v, s: -.8 * (np.mod(u + (np.floor(v / 3) % 2) * 3, 6) < 1)))
    b.box(ax + 12, ax + 44.4, 18, 22.5, HZ0 + 19, az - 3, ROSE, top=ROSE.new(tex=lambda u, v, s: (1. * wave(u + v * .5, 7, s), [(np.mod(u, 11) < 3, LINEN, .8 * wave(u + v * .5, 7, s))])), front=ROSE.new(tex=lambda u, v, s: (1. * wave(u, 6, s), [(np.mod(u, 11) < 3, LINEN, .6 * wave(u, 6, s))]))); b.box(ax + 1, ax + 11, 18, 24, HZ0 + 24, az - 4, LINEN)
    b.hole(bk, 24, 45, 18, 16); b.box(HX0 + 22, HX0 + 44, 43, 45, az - 2, az + 1, OAK.new(tex=None)); b.grille(bk, 24, 45, 18, 16, 2, 3)
    # 中间后墙：两层搁板，自家的碗罐
    for y, w0, w1, ks in ((46, 55, 100, ((P_JAR, 5.5, 13, CLAY), (P_BOWL, 5.5, 5, BISQ), (P_JUG, 4.5, 12, T_BUFF), (P_POT, 5, 8, ROSE))), (33, 55, 88, ((P_BOWL, 6, 5, T_BUFF), (P_PLATE, 6.5, 2.5, CLAY), (P_POT, 5, 9, WET)))):
        b.box(HX0 + w0, HX0 + w1, y - 2.4, y, az - 9, az, OLDW.new(tex=None)); x = HX0 + w0 + 2
        for P_, rr, hh, m in ks: b.sprite(x + rr + 1, y, az - 6, jar(rr, hh, m.new(tex=None), P_, seed=int(x))); x += 2 * rr + 1.6
    # 桌子、两只凳子、桌上的碗和饼
    t0 = HX0 + 54; b.box(t0, t0 + 32, 19, 22, 32, 49, OLDW.new(tex=lambda u, v, s: t_woodh(u, v, s, 5)))
    for x in (t0 + 2, t0 + 27): [b.box(x, x + 3, 1, 19, z, z + 3, OAK.new(tex=None)) for z in (33, 45)]
    b.sprite(t0 + 9, 22, 38, jar(5.5, 5, BISQ.new(tex=None), P_BOWL)); b.sprite(t0 + 22, 22, 42, jar(3.4, 6, CLAY.new(tex=None), P_POT))
    b.cyl(t0 + 40, 30, 5.5, 1, 12, OAK, 12, cap=OLDW.new(tex=None))
    # 右：泥灶，锅坐在上面，墙熏黑了一片，烟道接上面的陶管
    sx = HX1 - 37; sv = b.box(sx, sx + 30, 0, 22, 34, az, Mat(.60, .062, 50, .8, (8, 7), t_rammed)); sv.F.holes.append(rect_hole(8, 1.5, 13, 9, 4)); b.box(sx + 1, sx + 29, 0, 20, 40, 42, Mat(.36, .07, 32, .5, (3, 3))); b.sprite(sx + 14.5, 1.6, 38, (lambda p: (p.put((p.Y < 7 * (1 - np.abs(p.X - 6) / 6.5) + 1.2 * wave(p.X, 2, 1)), Mat(.70, .15, 50, 0), 1.2 - .3 * p.Y), p.put(p.Y < 3.6 * (1 - np.abs(p.X - 6) / 4), Mat(.84, .12, 80, 0), 1.5), p.spr())[-1])(Pad(12, 9)))
    b.sprite(sx + 14, 22, 44, jar(10, 12, SOOT.new(L=.42), P_POT)); b.box(sx + 9, sx + 24, 40, 80, az - 10, az, Mat(.62, .05, 56, .8, (8, 9), lambda u, v, s: -1.6 * np.clip(1 - v / 17 + .4 * wave(u, 4, s), 0, 1)))
    b.box(sx + 6, sx + 27, 36, 41, az - 13, az, Mat(.58, .05, 50, .6, (8, 6)))
# ================ 左边：拉坯棚。四根柱、两根檩、麻布顶一兜一兜垂下来；后墙矮，搁着干透的坯
wb = b.box(4, HX0, 0, 58, 58, 64, EARTH.new(tex=t_rammed, L=.575)); g = np.random.default_rng(8)
b.box(2, HX0, 58, 60.5, 57, 65, Mat(.66, .06, 62, .7, (7, 5)))
for x in (6, 50, 91): b.post(x, 17, 0, 66 + (x == 50) * 1.5, 4.4)
for x in (7, 50): b.post(x, 56, 58, 88, 4)
b.box(0, HX0 - 1, 64, 67.4, 15, 19, OAK); b.box(1, HX0, 86, 89, 54, 58, OAK)
CLO = Mat(.755, .048, 74, .5, (9, 15)); N = 14
def awn(u, v, s): d = .8 * wave(u, 7, s) + .35 * wave(u * 1. + v * .2, 3.1, s + 1); return d, [((np.mod(u + 1.2 * wave(v, 13, s), 31) < 7), Mat(.63, .078, 36, 0), d), ((np.abs(u - 71 - .8 * wave(v, 6, 2)) < 6.5) & (np.abs(v - 24 - .7 * wave(u, 5, 3)) < 9), Mat(.68, .062, 62, 0), d - .2 - .7 * ((np.abs(u - 71) > 5.4) | (np.abs(v - 24) > 7.6))), ((np.abs(u - 22 - .7 * wave(v, 6, 5)) < 5) & (np.abs(v - 42 - .6 * wave(u, 5, 8)) < 6), Mat(.72, .040, 40, 0), d)]
for i in range(6):                                     # 前后方向分 6 格，中间往下兜
    t0, t1 = i / 6, (i + 1) / 6; y_ = lambda t: 91 - 22 * t - 7 * 4 * t * (1 - t) * .55; z_ = lambda t: 58 - 50 * t; q = b.quad([(-3, y_(t0), z_(t0)), (98, y_(t0), z_(t0)), (98, y_(t1), z_(t1)), (-3, y_(t1), z_(t1))], CLO.new(tex=lambda u, v, s, o=i * 11: awn(u, v + o, 7)), (0, 1, 0), cull=False); q.seed = 77
q = b.add(Face((-3, 69, 7.8), (1, 0, 0), (0, 1, 0), [(0, -13), (101, -13), (101, 1.6), (0, 1.6)], CLO.new(tex=lambda u, v, s: awn(u, v + 90, 7)), (0, 0, -1), mask=lambda u, v: v > -7.5 - 2.6 * np.abs(np.sin(u / 10.2 + .6)) - .8 * wave(u, 5, 3))); q.seed = 77
b.stay((-2, 67, 8), (-14, 3, 2)); b.box(-16, -12, 0, 5, 0, 3, OAK.new(tex=None))
b.box(12, 84, 34, 36.4, 50, 58, OLDW.new(tex=None)); x = 15
for i, (P_, rr, hh, m) in enumerate(((P_JAR, 7, 17, BISQ), (P_BOWL, 7, 6, BISQ), (P_JUG, 5.5, 15, CLAY), (P_JAR, 6, 13, WET), (P_POT, 6.5, 11, BISQ))): b.sprite(x + rr, 36.4, 53, jar(rr, hh, m.new(tex=None), P_, seed=i)); x += 2 * rr + 1.6
for x in (14, 47, 80): b.box(x, x + 3, 27, 34, 52, 58, OAK.new(tex=None))
b.sprite(24, 0, 53, basket(9, 14, 5, lambda p, cx, y, r: [p.put(np.hypot((p.X - cx - a) / 4.4, (p.Y - y - c) / 3.6) < 1, WET.new(tex=None), 1 - .5 * a * .3) for a, c in ((-4, 0), (4, 0), (0, 2.4))]))
# ================ 后院：馒头窑，火口熏黑，窑顶一截短烟筒；旁边矮墙塌了一截
KX0, KZ0 = 274, 64; KB = Mat(.56, .080, 40, .6, (9, 7), lambda u, v, s: t_brick_adobe(u, v, s, 9, 5))
prof = [(0, 27), (14, 27), (26, 25), (36, 20), (43, 13), (47, 7)]
for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
    n0 = len(b.F); b.cyl(KX0, KZ0, r0, y0, y1, KB.new(tex=lambda u, v, s, y0=y0: KB.tex(u, v + y0, 5) - 2.2 * np.clip((v + y0 - 26) / 20, 0, 1) * (wave(u, 7, 9) > -.2)), 24, r1=r1)
    for q in b.F[n0:]: q.seed = 55
b.cyl(KX0, KZ0, 7, 46, 56, KB.new(L=.47), 14, r1=6, cap=DARK)
ky = b.box(KX0 - 11 - 8, KX0 + 11 - 8, 0, 24, KZ0 - 33, KZ0 - 18, KB, top=KB); ky.F.holes.append(rect_hole(5, 0, 12, 13, 5)); b.box(KX0 - 18, KX0 + 2, 0, 22, KZ0 - 27, KZ0 - 26, DARK.new(L=.29)); ky.F.mat = KB.new(tex=lambda u, v, s: KB.tex(u, v, 5) - 2.6 * np.clip(1 - np.hypot((u - 11 - .8 * wave(v, 5, 2)) / 7.5, (v - 17) / 9), 0, 1))
b.mudwall(228, 86, 92, [(0, 34), (30, 31), (52, 27), (66, 29), (80, 25), (92, 21), (101, 17)], seed=4)
# 晒衣绳：从屋檐拉到院里的木杆
b.post(305, 30, 0, 74, 4); b.box(298, 312, 70, 73, 29, 31, OAK.new(tex=None)); b.rope([(HX1 + 3, 72, 22), (305, 71, 29)], sag=5)
WASH = [(Mat(.78, .035, 80, 0), 17, 25, (ROSE, 60, 4), None), (INDIGO, 12, 18, None, None), (MUST, 15, 21, None, LINEN)]; x = 229
for i, (m, w, ln, st, hm) in enumerate(WASH):
    p = Pad(w + 4, ln + 5); t = (x + w / 2 - HX1 - 3) / 84; yy = 72 - t - 5 * 4 * t * (1 - t); cloth(p, 2, w + 2, ln + 3, ln, m, i + 5, st, sag=.6, hem=hm)
    if i == 1: p.I[(p.Y < ln * .62) & (np.abs(p.X - w / 2 - 2) < 1.2)] = -1      # 小孩的裤子
    b.sprite(x + w / 2 + 2, yy - ln - 1.6, 21.6 + 7 * t, p.spr()); x += w + (7, 9, 0)[i]
# ================ 前景：院门口半截矮墙
with b.on('front'):
    b.mudwall(268, -3, 4, [(0, 9), (7, 11), (16, 10), (24, 16), (33, 19), (44, 20), (58, 21)], seed=2)
# ================ 能拿走的小件
b.prop('水缸', 160, 4, jar(12, 31, CLAY.new(L=.54, tex=None), P_VAT, paint=lambda y, t, q: band(.62, .80, T_BUFF, 0, wob=.012)(y, t, q) + drip(WET, .97, 3, -.6)(y, t, q), inner=Mat(.76, .030, 235, 0)))
b.prop('晾坯架', -47, 0, rack(3, 60, 52)); b.prop('大陶罐', 232, 2, jar(11, 30, T_OLD, paint=drip(T_BUFF, .74, 5, .2), seed=2, ears=True)); b.prop('柴筐', 250, 6, basket(11, 15, 2, lambda p, cx, y, r: [p.bar(cx + a, y - 4, cx + a * 1.7, y + h_, 2.4, OAK.new(tex=None)) for a, h_ in ((-6, 9), (-2.4, 13), (1.6, 10), (5.4, 12))]))
# 拉坯的转盘：留在棚里
WHEEL = Pad(46, 40); p = WHEEL
p.lathe(23, 4, [(0, 13), (3, 13)], OLDW.new(tex=None), open_=False); e = np.hypot((p.X - 23) / 13, (p.Y - 7) / 3); p.put(e < 1, OLDW.new(tex=None), 1.1 - .7 * (np.abs(e - .6) < .12)); p.lathe(23, 7, [(0, 2.6), (12, 2.2)], OAK.new(tex=None), open_=False); p.lathe(23, 18, [(0, 9.5), (2.6, 9.5)], OLDW.new(tex=None), open_=False); e = np.hypot((p.X - 23) / 9.5, (p.Y - 20.6) / 2.2); p.put(e < 1, WET.new(tex=None), .9); p.lathe(23, 21, pr([(0, .7), (.35, 1.), (.7, .82), (1, .9)], 6.5, 13), WET.new(tex=None), amp=.2)
b.prop('拉坯转盘', 62, 24, p.spr()); b.prop('小木凳', 84, 20, (lambda p: (p.bar(4, 0, 5, 11, 2.6, OAK.new(tex=None)), p.bar(16, 0, 15, 11, 2.6, OAK.new(tex=None)), p.poly([(1, 10), (17, 10), (20, 13), (4, 13)], OLDW.new(tex=None), 1.1), p.put((p.X > 1) & (p.X < 17) & (p.Y > 8) & (p.Y <= 10.2), OLDW.new(tex=None), -.4), p.spr())[-1])(Pad(24, 16)))
# ================ 门前的地
TR = Mat(.655, .070, 54, .7, (15, 11))
b.patch.append(lambda X, Z: ((np.hypot((X - 184) / 34, (Z + 2) / 24) + .32 * fnoise(X, Z, 13, 17, 3) < 1) & (Z < 16), TR, .3)); b.patch.append(lambda X, Z: ((np.hypot((X - 160) / 19, (Z - 1) / 16) + .4 * fnoise(X, Z, 9, 13, 5) < 1), Mat(.50, .066, 38, .5, (9, 9)), -.2)); b.patch.append(lambda X, Z: ((np.hypot((X - 58) / 40, (Z - 22) / 28) + .4 * fnoise(X, Z, 11, 15, 8) < 1), Mat(.60, .055, 52, .8, (9, 9)), -.3))
b.stand = {'屋脊': [(HX0 - 4, WH + 36, 41), (HX1 + 4, WH + 36, 41)], '门口': [(HX0 + du + 15, 1.6, 10)]}
if __name__ == '__main__': b.export('做陶的一家')
