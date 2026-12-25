"""第 63～65 遍：上街东头、晒场、坑沿和坑上的桥。"""
from 件库 import *
PIG = Mat(.64, .022, 250, .3, (4, 3)); PIGW = Mat(.86, .014, 90, .2, (4, 3)); HIDE = Mat(.80, .046, 74, .3, (6, 5)); BROOM = Mat(.64, .066, 66, .5, (3, 8)); CHILI = Mat(.55, .135, 28, .4, (3, 3)); EMBER = Mat(.74, .15, 50, 0); COPPER = Mat(.62, .090, 48, .3, (5, 4)); BOOT = Mat(.42, .040, 40, .3, (5, 5)); FELT = Mat(.56, .050, 150, .3, (5, 5))
@item('没扎完的稻草人')
def _(D):
    D.r(0, 0, 0, 40, 2.6, WOODD, 1, seed=3); D.r(-19, 28, 18, 29.4, 2.4, WOODL, 2, seed=5)
    D.p([(-9, 30.4), (-17, 31), (-18, 26), (-9, 24.6), (-10.4, 9), (9, 8.4), (8.4, 24), (13, 25), (13.4, 31), (8, 31.4), (3, 32.4), (-3, 32.4)], 5 + 1.2 * wave(D.U + .1 * D.H, 4, 4) + 2 * np.sqrt(np.clip(1 - (D.U / 12) ** 2, 0, 1)), FELT, 0); [D.stain((np.abs(D.H - h) < .7) & (D.Z > 4) & (np.abs(D.U) < 11), GOLDC, -.4) for h in (14, 21)]; D.p([(-7, 14), (-2, 14.4), (-2.4, 9.6), (-6.8, 9.8)], 10, REDC, .2); [D.dot(0, h, .9, WHITEC, .3) for h in (28, 23.6, 18)]
    for i in range(7): x = -9 + i * 3; D.line([(x, 9.4), (x + 1.4 * math.sin(i * 2), 3.4 + 1.6 * math.sin(i * 3.1))], 1.6, STRAW, 4, .6 * math.sin(i))
    [D.line([(-17.4, 28.4), (-22.4, 28.4 + d)], 1.5, STRAW, 5, d * .1) for d in (-4.6, -1.4, 2, 4.6)]                                                 # 左手有草，右手还是光杆
    D.ball(-.4, 37.6, 6, 6, 4, HIDE, 6); D.dot(-2.8, 38.4, .9, SHADE, 0); D.dot(1.8, 38.4, .9, SHADE, 0); D.line([(-2.6, 35), (-.4, 34.2), (2, 35.2)], 1, SHADE, 11); D.stain((np.abs(D.H - 32.4) < 1) & (np.abs(D.U) < 4.4), REDC, .2)
    D.p([(-11, 41), (10.4, 42.4), (6, 43.6), (4.4, 49), (-3.4, 49.4), (-6, 43)], 11, STRAW.new(L=.68), .4 * wave(D.U, 2.4, 5)); D.stain((np.abs(D.H - 43.8 - D.U * .05) < .8) & (D.Z > 10.6), REDC, 0); D.tuft(12, 6, 5, STRAW, seed=3); D.tuft(-12, 5, 5, STRAW, seed=7)
@item('赶鸟的大鼓')
def _(D):
    D.r(-14, 0, -8, 22, 3, WOODD, 1, seed=2); D.r(14, 0, 8, 22, 3, WOODD, 1, seed=4); D.r(-13, 5, 13, 5, 2.4, WOODL, 2)
    D.ball(0, 24, 16, 15.6, 5, REDC.new(L=.54), 3, sq=2.1); D.ring(0, 24, 12.4, 15.8, WOODD.new(L=.46), 8, d=2); D.put(8.6, np.hypot(D.U, D.H - 24) < 12.8, HIDE, .5); D.stain(np.hypot(D.U + 1, D.H - 23) < 6, HIDE.new(L=.70, C=.055), 0); D.stain(np.hypot(D.U + 1, D.H - 23) < 3.2, HIDE.new(L=.63, C=.058), 0)
    for i in range(12): a = math.radians(i * 30 + 8 + 5 * math.sin(i * 2.7)); D.ball(14.2 * math.cos(a), 24 + 14.2 * math.sin(a), 1.2, 1.2, 1.2, GOLDC, 11)
    D.r(9, 0, 18, 27, 2, WORN, 13); D.ball(18.4, 28.6, 2.8, 2.8, 2.4, REDC, 13); D.r(-10, 36.6, -17, 42, 1.6, WOODL, 9); D.sheet_(-19, -14, 42, 33, REDC, 11, 2, 3, .8)
@item('出远门的鸽笼')
def _(D):
    D.box(-16, 0, 16, 4, 5, WORN, 2, seed=2); D.put(1, (np.abs(D.U) < 14.6) & (D.H > 3.4) & (D.H < 24), Mat(.40, .034, 40, .3, (6, 5)), 0)
    D.ball(-6, 9.4, 6, 4.6, 3, PIG, 3); D.ball(-9.6, 14.4, 2.8, 2.8, 2, PIG.new(L=.55, C=.04, h=180), 5); D.p([(-3, 10), (3.4, 6), (-2, 6.4)], 5, PIG.new(L=.50), 0); D.dot(-10.4, 14.8, .6, EMBER, .4); D.p([(-12.4, 14.4), (-14.4, 13.4), (-12, 13.2)], 7, GOLDC, 0)
    D.ball(7, 9, 5.6, 4.4, 3, PIGW, 3); D.ball(9.6, 14, 2.7, 2.7, 2, PIGW, 5); D.dot(10.4, 14.6, .6, SHADE, 0); D.p([(12, 14), (14, 13), (12, 12.8)], 7, GOLDC, 0)
    for x in (-14.8, -9.6, -4.4, .8, 6, 11, 14.8): D.r(x, 3, x, 24, 1.5, BAMB, 9)
    D.r(-16, 12.4, 16, 12.4, 1.5, BAMB, 9, -.2); D.box(-17, 23, 17, 26, 4, WOODL, 8, seed=6); D.p([(-13, 26), (13, 26), (9, 32), (-9, 32)], 8, WOODL.new(L=.56), .4 * wave(D.U, 3, 2)); D.line([(-5, 32), (-4.4, 36.6), (0, 38), (4.4, 36.6), (5, 32)], 1.9, LEATHER, 9)
    D.p([(16.6, 25), (22, 23), (21, 15), (16, 17)], 12, WHITEC, .2); D.dot(19, 20, 1.4, REDC, 0); D.line([(14, 26), (17, 24.6)], 1.2, HEMP, 13); [D.stain((np.abs(D.H - 2) < .7) & (np.abs(D.U - x) < 4), LIME, .4) for x in (-7, 9)]
@item('靠墙的扫把')
def _(D):
    D.r(4.6, 14, -1, 47, 2.2, BAMB, 3); D.p([(1.4, 18), (8, 18.6), (13, 1), (8.4, 0), (4, .6), (-3, 0), (-5, 2)], 4 + 1.2 * np.sqrt(np.clip(1 - ((D.U - 4.4) / 9) ** 2, 0, 1)), BROOM, 0); u = (D.U - 4.6) / (2.8 + (18 - D.H) * .36); D.stain((D.H < 17) & (D.I >= 0) & (np.abs(u) < 1.1) & (wave(u * 6, 1., 4) > .3), None, -1.2); D.stain((D.H < 17) & (D.I >= 0) & (np.abs(u) < 1.1) & (wave(u * 6 + 9, 1., 6) > .55), None, .9)
    for h in (11.4, 15, 18): D.stain((np.abs(D.H - h) < .9) & (D.U > -5) & (D.U < 12) & (D.Z > 3), REDC, .1)
    D.p([(-21, 0), (-7, 0), (-6.4, 3), (-8, 9), (-20, 9.4)], 5, IRONM.new(L=.62), 0); D.p([(-21, 0), (-7, 0), (-7, 2.4), (-21, 2.4)], 6, IRONM.new(L=.72), .3); D.r(-14, 9, -13.6, 27, 2.2, WOODL, 6); D.ring(-13.6, 28.6, .8, 2.2, HEMP, 6); D.ball(-13, 3, 4, 2, 1.4, WHITEC.new(L=.74), 7, seed=3, rough=.3); D.p([(-17, 4), (-12, 7.6), (-11, 6.4)], 9, PIG, .4)
@item('盖着毯子的摇椅')
def _(D):
    t = np.clip(D.U / 21, -1, 1); q = 1.4 + 7 * np.abs(t) ** 2.4; D.put(3, (np.abs(D.U) < 20.6) & (np.abs(D.H - q) < 1.5), WOODD, .2)
    D.r(-13, 4, -17.6, 41, 3, WOODD, 2, wob=.3, seed=2); D.r(-9, 14, 14, 15.4, 3.4, WORN, 5); D.r(12, 3, 13.4, 24, 2.8, WOODD, 6); D.r(-16, 25, 15.6, 24.6, 2.8, WORN, 7); D.r(-1, 15, -1, 24, 1.8, WOODL, 4); D.r(6, 15, 6, 24, 1.8, WOODL, 4); D.ball(-17.6, 41.6, 2.4, 2, 2, WORN, 4)
    q = D.p([(-20, 40), (-13.6, 42), (-9, 22), (-8.4, 17.6), (12, 17.8), (13, 8), (8, 7), (6.4, 13), (-12, 12), (-15, 22)], 9 + .8 * wave(D.U + D.H, 4.4, 5), GOLDC, 0, over=True)      # 钩出来的毯子，一道一道的颜色
    s_ = np.where(D.U < -9, D.H + 6, 22 - (D.U + 9) * .72 + (D.H - 15) * .6); n = np.floor(s_ / 3.4).astype(int) % 5
    for a, m in enumerate((GOLDC, REDC, WHITEC, TEAL, PLUM)): D.stain(q & (n == a), m, 0)
    [D.line([(x, 7.4), (x + .3, 4.6)], 1.5, WHITEC, 11) for x in (9, 12)]; D.ball(-1, 19.6, 3.4, 2.4, 2, FELT, 12); D.line([(1, 19), (6, 19.4), (8, 16)], 1.2, FELT, 13, .6); D.r(-3, 20, 2.6, 25, 1.3, BAMB, 14)      # 一团毛线，插着针
# ---------------------------------------------------------------- 晒场
@item('推瓦场的石碾')
def _(D):
    D.put(3 + 6 * np.sqrt(np.clip(1 - ((D.H - 8) / 8.4) ** 2, 0, 1)), (np.abs(D.U + 4) < 14 - .5 * wave(D.H, 3, 2)) & (D.H > 0) & (D.H < 16.2), STONEL, 0); D.stain((np.abs(np.mod(D.U + 4 + 30, 4.7) - 2.3) < .8) & (np.abs(D.U + 4) < 13) & (D.H < 16) & (D.H > .6), None, -1.1); D.stain((D.H < 4 + wave(D.U, 4, 3)) & (np.abs(D.U + 4) < 14) & (D.I >= 0), HIDE.new(L=.70), 0)
    D.r(-20, 8, -17, 8, 3.4, WOODD, 3); D.r(9, 8, 12.4, 8, 3.4, WOODD, 3); D.line([(-19.6, 8), (-19, 15), (-12, 19.6)], 2.8, WOODL, 10); D.line([(12, 8), (11.4, 15), (6, 19.6)], 2.8, WOODL, 10); D.r(-13, 19.4, 7, 19.4, 3, WORN, 11); D.r(4, 19.6, 22, 36, 2.6, WOODL, 12); D.r(17.4, 38, 24.6, 32.6, 2.6, WORN, 13)      # 碾子、木框、推杆
    D.sheet_(13.4, 18.4, 31, 18, REDC, 16, 2.4, 3, .8); D.tuft(-17, 5, 4, seed=2)
@item('看风的布鱼')
def _(D):
    D.box(-14, 0, -6, 5, 4, STONE, 1, seed=3, rough=1); D.r(-10, 2, -9.4, 48, 2.2, BAMB, 2); D.ball(-9.4, 48.6, 1.8, 1.8, 1.4, GOLDC, 3)
    u = np.clip((D.U + 9) / 30, 0, 1); mid = 41 - 9 * u ** 1.5 + 1.6 * np.sin(u * 7); r = np.interp(u, [0, .14, .42, .72, .82, 1], [4.6, 6.4, 5.8, 2.4, 2.6, 6.4]); q = (D.U > -9) & (D.U < 21) & (np.abs(D.H - mid) < r); q &= ~((u > .84) & (np.abs(D.H - mid) < (u - .84) * 20)); v = (D.H - mid) / np.maximum(r, 1)
    D.put(5 + 2.4 * np.sqrt(np.clip(1 - v * v, 0, 1)), q, REDC, 0); D.stain(q & (u < .20), WHITEC, 0); D.stain(q & (u > .2) & (u < .74) & (np.mod((D.U + 40 + .28 * (D.H - mid) ** 2 * .3), 6) < 1.7), WHITEC, 0); D.stain(q & (u > .2) & (np.abs(v) > .74) & (u < .78), GOLDC, 0); D.stain(q & (u > .8), GOLDC, 0); D.stain(q & (u < .05), SHADE, 0)
    D.dot(-4.6, 41.4, 1.9, SHADE, 0); D.dot(-5, 41.9, .8, WHITEC, .8); D.p([(2, 34), (6, 28), (8, 33)], 9, GOLDC, 0); D.line([(-9.6, 45), (-8, 42)], 1, HEMP, 9); D.line([(-10, 30), (-4, 26), (-1, 21)], 1.4, TEAL, 5); D.line([(-10, 30), (-5, 23), (-5, 17)], 1.4, WHITEC, 5); D.tuft(-5, 5, 4, seed=3)
@item('翻瓦人的大伞')
def _(D):
    D.r(0, 0, 0, 42, 2.4, WOODL, 1); D.box(-6, 0, 6, 3.6, 5, STONE, 2, seed=2, rough=.8)
    x = np.clip(np.abs(D.U) / 26, 0, 1); top = 47 - 14 * x ** 1.7; hem = 31.4 - 2.2 * np.abs(np.sin(D.U * math.pi / 10.4)) + 1.6 * x; q = (np.abs(D.U) < 26) & (D.H < top) & (D.H > hem); D.put(6 + 7 * np.sqrt(np.clip(1 - x * x, 0, 1)), q, WHITEC, 0); w = np.arctan2(D.U, D.H - 14 + 6); n = np.floor((w / .235) + 40.5).astype(int); D.stain(q & (n % 2 == 0), TERRA.new(L=.68, C=.09), 0); D.stain(q & (np.mod(w / .235 + 40.5, 1) < .12), None, -1); D.stain(q & (D.H < hem + 1.4), None, -1.4)
    D.p([(8, 41), (14, 38), (13, 34), (8.4, 36)], 14, TEAL, 0); D.ball(0, 47.4, 1.8, 2, 1.6, WORN, 13); D.stain((D.H > 27.6) & (D.H < 31) & (np.abs(D.U) < 1.6), None, -1.6)
    D.r(8, 0, 9, 8, 2, WOODD, 3); D.r(19, 0, 18, 8, 2, WOODD, 3); D.box(6, 7.6, 21, 10, 3, WORN, 4, seed=5); D.vase(12, [(10, 2.4), (13, 3), (16, 1.6), (17.4, 1.8)], TEAL, 5); D.sheet_(15.4, 20, 10.4, 3, WHITEC, 8, 2.4, 6, .8)      # 伞下一只小凳、水壶、毛巾
@item('煮茶的小灶')
def _(D):
    D.vase(0, [(0, 11), (3, 11.6), (12, 10.4), (16, 9), (17.4, 9.4)], TERRA, 2); D.stain(spots(D.X, D.Y, 3, 7, 5, .4) & (D.H < 17) & (D.I >= 0), SOOT.new(tex=None, L=.48), 0); D.put(14, (np.abs(D.U) < 5) & (D.H > 1.4) & (D.H < 9.4 - .12 * D.U ** 2), SHADE, 0); D.ball(-1, 3, 3.4, 1.8, 1, EMBER, 15, .5); D.ball(1.4, 4.6, 1.6, 2.6, 1, GOLDC.new(L=.84, C=.12), 16, 1); D.r(3, 2, 14, .8, 2.4, WOODD, 16)
    D.vase(0, [(17, 6), (18, 8.6), (23, 9), (27, 6), (28.4, 4)], COPPER, 5); D.vase(0, [(28, 4.6), (30, 3), (31.4, 1.2), (33, 1.5)], COPPER.new(L=.68), 6); D.p([(7, 20), (12, 24.4), (15, 28.4), (17, 27), (14, 21), (8, 18)], 8, COPPER, .3); D.line([(-6, 27), (-7.4, 34), (-3, 38.6), (3, 38.6), (7.4, 34), (6, 27)], 1.8, WOODD, 9); D.stain((D.H < 20.4) & (D.H > 16.6) & (np.abs(D.U) < 9) & (D.Z > 4), SOOT.new(tex=None, L=.46), 0)
    D.vase(-17, [(0, 2.4), (4, 3.6), (4.8, 3.8)], TEAL, 5); D.vase(-17.6, [(4.8, 2.2), (9, 3.4), (9.6, 3.4)], LIME, 5); D.box(-23, 0, -11, 1.6, 2, WORN, 3); [D.ball(x, h, r, r * .9, 1, m, 4) for x, h, r, m in ((13, 1.4, 2, STONE), (17, 1, 1.6, STONEL))]
@item('一匾红辣椒')
def _(D):
    cx, cy = 0, 17; D.r(10, 0, 5, 26, 2.4, WOODD, 0); D.ring(cx, cy, 14.4, 17.4, BAMB, 5, d=2); q = np.hypot(D.U - cx, D.H - cy); D.put(4, q < 15, REED.new(L=.74), 0); D.weave(q < 15, None, 4, 3, .6)
    r = np.random.default_rng(6)
    for i in range(60):
        a, d = r.uniform(0, 6.283), 12.4 * math.sqrt(r.uniform(0, 1)); x, h, t = cx + d * math.cos(a), cy + d * math.sin(a), r.uniform(-1.4, 1.4); L_ = r.uniform(3.4, 5.4)
        if h > cy + 7 + 2 * math.sin(x): continue
        D.line([(x - L_ / 2 * math.cos(t), h - L_ / 2 * math.sin(t)), (x + L_ / 2 * math.cos(t), h + L_ / 2 * math.sin(t))], 1.9, CHILI.new(L=.50 + .05 * (i % 4), h=24 + 6 * (i % 3)), 6 + .1 * i, .3); D.dot(x + L_ / 2 * math.cos(t), h + L_ / 2 * math.sin(t), .8, LEAF, .4)
    [D.line([(x, 1), (x + 3, 2)], 1.9, CHILI, 6) for x in (-17, 13)]; D.stain((q > 14.4) & (q < 17.6) & (np.abs(np.degrees(np.arctan2(D.H - cy, D.U - cx)) % 72 - 36) < 4), HEMP, -.8)
@item('落在晒场的风筝')
def _(D):
    c, s_ = math.cos(.34), math.sin(.34); f = lambda u, v: (-3 + u * c - v * s_, 29 + u * s_ + v * c); a, b, d, e, o = f(0, 21), f(15, 4), f(0, -21), f(-15, 4), f(0, 4)
    D.p([a, e, o], 4, REDC, .3); D.p([a, b, o], 4.4, GOLDC, 0); D.p([e, d, o], 4.4, TEAL, 0); D.p([b, d, o], 4.2, REDC.new(L=.54), -.2); D.r(*a, *d, 1.6, BAMB, 6); D.r(*e, *b, 1.6, BAMB, 6); D.ball(*f(-5, 8), 2.4, 2.4, .8, WHITEC, 5); D.dot(*f(-4.6, 7.6), 1, SHADE, 0); D.ball(*f(5, 8), 2.4, 2.4, .8, WHITEC, 5); D.dot(*f(4.6, 7.6), 1, SHADE, 0); D.line([f(-3, -2), f(0, -4.4), f(3, -2)], 1.2, WHITEC, 6)
    D.line([d, (7, 6), (4.4, 3), (7, .6)], 1.4, HEMP, 5); [D.p([(x - 3, h + 2), (x, h), (x - 3, h - 2), (x + 3, h - 1.8), (x, h), (x + 3, h + 2.2)], 7, m, .2) for x, h, m in ((6.6, 6, GOLDC), (5.4, 2.2, REDC))]
# ---------------------------------------------------------------- 坑沿、坑上的桥
@item('一架子镐')
def _(D):
    for x in (-17, 16): D.r(x - 4, 0, x, 22, 2.8, WOODD, 1, seed=x + 30); D.r(x + 4, 0, x, 22, 2.8, WOODL, 2, seed=x + 40)
    D.r(-20, 21, 19, 21, 2.8, WORN, 4)
    for i, (x, t, a, m) in enumerate(((-11, 40, -1.6, REDC), (0, 45, .6, TEAL), (10.6, 38, 2., GOLDC))):
        D.r(x - a, 0, x + a * .7, t, 2.4, WOODL, 6, seed=i); xx = x + a * .7; D.p([(xx - 10, t - 6.4), (xx - 6, t - 1.4), (xx, t + 1.4), (xx + 5.4, t), (xx + 9, t - 4), (xx + 5, t - 2.6), (xx, t - 2.2), (xx - 5, t - 4)], 9, IRONM.new(L=.60), .4); D.stain((np.abs(D.H - 26 - i * 1.4) < 2) & (np.abs(D.U - x) < 2.4) & (D.Z > 6), m, .2)
    D.line([(-10, 26), (-13, 22), (-12.6, 18)], 1.5, REDC, 9); D.line([(11, 28), (14, 25), (13.4, 20)], 1.5, GOLDC, 9); D.ball(-6, .6, 6, 2.4, 2, MUDW, 7, seed=4, rough=.2); D.ball(8, .4, 5, 2, 2, MUDL, 7, seed=6, rough=.2)
@item('长了花的旧泥靴')
def _(D):
    RUB = Mat(.50, .045, 178, .4, (5, 6)); SOLE = Mat(.74, .030, 80, .3, (6, 3))
    def boot(x, t, k, z): D.p([(x - 5.4, t), (x + 5.4, t + .8), (x + 4.6, 14), (x + 5.4, 3), (x - 12, 3), (x - 13.4, 6), (x - 11, 10), (x - 5.4, 12.6), (x - 4.6, 16)], z + 2.6 * np.sqrt(np.clip(1 - ((D.U - x) / 13) ** 2, 0, 1)), RUB, k); D.p([(x - 5.8, t - 1), (x + 5.8, t - .2), (x + 5.8, t + 2.6), (x - 5.8, t + 1.8)], z + 4, RUB.new(L=.62), .2); D.ball(x, t + 1.6, 4.4, 1.2, .6, SHADE, z + 5); D.p([(x - 13.4, 0), (x + 6, 0), (x + 5.8, 3.2), (x - 13, 3.6)], z + 4, SOLE, 0); D.stain((np.abs(D.U - x + 1) < .7) & (D.H > 12) & (D.H < t - 2) & (D.Z > z), None, .9)
    boot(12, 30, -.5, 1); boot(-3, 27, 0, 8); D.stain((D.H < 9 + 2.6 * wave(D.U, 4, 5)) & (D.H > 3.4) & (D.I >= 0), Mat(.56, .095, 32, .5, (5, 4)), 0); D.stain(spots(D.X, D.Y, 9, 4, 4, .45) & (D.H < 21) & (D.H > 3.4) & (D.I >= 0), Mat(.60, .085, 34, .4, (4, 4)), 0)      # 红泥糊到脚踝
    D.line([(-3, 28), (-4.4, 36), (-3, 42)], 1.6, LEAF, 14); D.line([(-2, 28), (2, 34)], 1.6, LEAFD, 14); D.p([(-4.4, 33), (-10, 37), (-9, 33)], 14, LEAF, .3); D.p([(1, 33), (7, 37), (5, 32.4)], 14, LEAF, -.2)
    for i in range(6): a = math.radians(i * 60 + 12); D.ball(-3 + 3.2 * math.cos(a), 43 + 3.2 * math.sin(a), 2, 2, 1.4, WHITEC, 15)
    D.ball(-3, 43, 1.7, 1.7, 1.4, GOLDC, 17); D.ball(3.4, 35.6, 1.4, 1.8, 1.2, GOLDC, 15); D.ball(20, .8, 4, 2, 1.6, MUDW.new(C=.09, h=32), 5, seed=2, rough=.2)
@item('吊泥的辘轳')
def _(D):
    for x in (-19, 18): D.r(x - 6, 0, x + 2, 36, 3, WOODD, 2, seed=x + 30); D.r(x + 6, 0, x - 2, 36, 3, WOODL, 4, seed=x + 40); D.line([(x - 2, 28), (x + 2.4, 31)], 2, HEMP, 9)
    D.r(-24, 32, 25, 32, 3, WORN, 6); D.put(8 + .7 * np.sqrt(np.clip(36 - (D.H - 32) ** 2, 0, None)), (np.abs(D.U) < 11) & (np.abs(D.H - 32) < 6), OAK.new(tex=None, L=.54), 0); D.stain((np.abs(D.U) < 7.4) & (np.abs(D.H - 32) < 6.4) & (D.Z > 7), HEMP.new(L=.64), 0); D.stain((np.abs(D.U) < 7.4) & (np.abs(D.H - 32) < 6.4) & (np.mod(D.U + .2 * D.H, 2.6) < 1), None, -1.4)
    D.line([(25, 32), (25.4, 40)], 2.4, WOODL, 8); D.r(24.6, 40.4, 29, 40.4, 3, WORN, 9); D.line([(2, 27), (2, 20)], 1.6, HEMP, 9); D.line([(2, 20), (-4.6, 13)], 1.5, HEMP, 9); D.line([(2, 20), (8.6, 13)], 1.5, HEMP, 9)
    D.p([(-7, 13), (11, 13), (8.6, 1), (-4.6, 1)], 6 + 2 * np.sqrt(np.clip(1 - ((D.U - 2) / 9.4) ** 2, 0, 1)), Mat(.62, .056, 70, .4, (4, 4)), 0); D.weave((D.Z > 5.6) & (D.H < 13) & (D.U > -8) & (D.U < 12), None, 4, 3, .8); D.ball(2, 13, 8, 4.4, 3, MUDW.new(L=.56, C=.09, h=32), 7, seed=3, rough=.16)
@item('一斗红泥车')
def _(D):
    RED_ = Mat(.56, .095, 32, .5, (5, 4)); D.p([(-19, 26), (17, 26), (12, 9), (-13, 9)], 4, WOODL, 0); q = (D.I >= 0); [D.stain(q & (np.abs(D.H - h) < .6), None, -1.4) for h in (14.4, 20)]; D.stain(q & (fnoise(D.X, D.Y, 6, 5, 7) > .5), RED_, 0); D.box(-20.4, 24.4, 18.4, 27, 2.4, WORN, 6, seed=3); [D.p([(a, 25), (a + 3, 25), (b + 3, 9), (b, 9)], 7, WOODD, .2) for a, b in ((-14, -9.4), (9.4, 5.6))]
    D.put(3 + 6 * np.sqrt(np.clip(1 - ((D.U + 1) / 16) ** 2 - ((D.H - 26) / 9.4) ** 2, 0, 1)), ((D.U + 1) / 16) ** 2 + ((D.H - 26) / (8.6 + 1.2 * wave(D.U, 4, 3))) ** 2 + 0 * D.U < 1, RED_, .4 * wave(D.U + D.H, 4, 2)); D.p([(-18, 24.8), (16.4, 24.8), (12, 9), (-13, 9)], 9, WOODL, .1); [D.stain((np.abs(D.H - h) < .6) & (np.abs(D.Z - 9) < .1), None, -1.4) for h in (14.4, 20)]; D.stain((np.abs(D.Z - 9) < .1) & (D.U > 2) & (D.U < 6 + .4 * D.H * .1) & (D.H > 13 + 2 * wave(D.U, 2, 4)), RED_, 0); D.box(-20.4, 24.4, 18.4, 27, 2.4, WORN, 10, seed=3); D.p([(-13, 25), (-10, 25), (-6.4, 9), (-9.4, 9)], 11, WOODD, .2); D.p([(8, 25), (11, 25), (8.4, 9), (5.4, 9)], 11, WOODD, .2); D.p([(-9, 33), (-3, 38), (4, 35), (8, 31)], 8, RED_, .4)
    for x in (-9, 8.4):
        D.ring(x, 6.6, 4.6, 7, WOODD, 13, d=1.6); D.put(12, np.hypot(D.U - x, D.H - 6.6) < 4.8, SHADE, .3)
        for i in range(3): a = math.radians(60 * i + x); D.r(x - 5 * math.cos(a), 6.6 - 5 * math.sin(a), x + 5 * math.cos(a), 6.6 + 5 * math.sin(a), 1.7, WOODL, 13)
        D.ball(x, 6.6, 1.8, 1.8, 1.4, IRONM, 15)
    D.line([(17, 25), (22, 28), (24, 27)], 2.4, WORN, 8); [D.ball(x, .8, r, r * .7, 1.4, RED_, 6, seed=i, rough=.2) for i, (x, r) in enumerate(((-20, 3), (19, 3.6), (24, 1.8)))]
@item('挖泥人的水壶和饭包')
def _(D):
    D.ball(5, 7, 15, 8.4, 5, STONEL, 1, seed=6, rough=.12, sq=2.8); D.stain((D.H < 3) & (D.I >= 0), MUDL, 0)
    D.vase(-14, [(0, 5), (3, 7.4), (9, 8.4), (14, 7.2), (18, 3), (21, 2.4), (22, 3.2)], TERRA, 5); q = (np.abs(D.U + 14) < 9) & (D.Z > 5); c = q & (D.H > 2.6 + wave(D.U, 3, 2)) & (D.H < 13 + 1.4 * wave(D.U, 4, 6)); D.stain(c, TEAL.new(L=.68, C=.035), .7 * wave(D.U + .3 * D.H, 2.2, 5)); D.ball(-14, 23, 2.6, 2, 1.6, WORN, 8); D.line([(-17, 19), (-21, 24), (-14, 29), (-7, 24), (-11, 19)], 1.6, HEMP, 9)      # 裹着湿布的水壶
    D.ball(5, 20, 9.6, 6, 5, REDC, 6, sq=2.4); D.stain((np.hypot(np.mod(D.U + 15 + 2 * np.floor(D.H / 4), 5) - 2.5, np.mod(D.H, 4) - 2) < .9) & (D.Z > 6) & (D.H < 26) & (D.H > 14) & (D.U > -5), WHITEC, .2); D.p([(4, 25), (-2, 31.4), (3, 29.4), (6, 32.4), (7, 29), (12.4, 30), (6.4, 24.8)], 12, REDC, .3)      # 红布饭包打个结
    D.ball(15.4, 15.6, 4.6, 2.6, 2, HIDE.new(L=.74, C=.08), 9); D.stain((np.abs(D.U - 15) < 1) & (np.abs(D.H - 16) < 2) & (D.Z > 9), None, -1.2); D.tuft(20, 7, 5, seed=3)
