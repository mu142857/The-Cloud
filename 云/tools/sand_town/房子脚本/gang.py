import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 房库 import *
"""缸婆家：锔缸补碗的老人。矮矮一间，泥墙是拿碎陶片和着泥糊的，越往下片越密；烟囱是三只没了底的旧缸摞起来的。
128 × 64 + 30，一层。脚踩的两条线：檐 Y64、脊 Y94。补好的缸、桌子、门口两只缸都是小物件。"""
W, WH, RH = 128, 64, 30; b = Home('gang', '缸婆家', W, WH, RH); IR = Mat(.64, .012, 260, 0)
SH = [(CLAY.new(L=.63, **NT)), T_BUFF, T_BURN, Mat(.735, .045, 40, 0), T_GREY, CLAY.new(L=.60, C=.08, **NT)]; MUD = Mat(.725, .046, 64, .6, (17, 12), t_shard(t_lime(.80, 0, 6), SH, .34, 9, 7, 46)); PK_ = Mat(.712, .054, 20, 0); INR = Mat(.70, .044, 58, .7, (15, 11), stain(t_lime(.92, 0, 12), soot(100, 30, 16, 30)))
b.shell_(CUT, INR); b.froof(tile(PK_, fresh=[(36, 11, 9, 6), (112, 22, 10, 7)], row=8.4, old=.12, mudmat=Mat(.62, .055, 50, .5)), seed=6, ridge=T_BURN.new(L=.70), rr=2.4)
# 烟囱：三只旧缸，一只套一只，接缝糊泥，最上面那只口朝上、熏黑
for y, r, h, m, P, s_ in ((80, 9.6, 17, CLAY.new(L=.635, C=.075, h=38, **NT), P_VAT, 1), (94.6, 8.6, 15, T_BUFF, P_JAR, 2), (107.4, 7.4, 13, T_BURN, P_VAT, 3)): b.sprite(100, y, 30 - s_ * .5, jar(r, h, m, P, paint=(lambda y_, t, q: [(q > .66 + .06 * np.sin(t * 4), SOOT.new(L=.50), -.2)]) if s_ == 3 else band(.40, .54, T_BUFF if s_ == 1 else CLAY.new(L=.63, **NT), 0, wob=.02), seed=s_))
for y, r in ((93.6, 8.4), (106.6, 7.)): p = Pad(24, 6); p.put(np.hypot((p.X - 12) / (r + .6 * wave(p.X, 5, int(y))), (p.Y - 1.6) / 1.5) < 1, Mat(.68, .045, 58, 0), .5 - 1.5 * (p.X > 15)); b.sprite(100, y - 1., 27, p.spr())
p = Pad(30, 8); p.put((np.abs(p.X - 15) < 12 + 1.4 * wave(p.X, 6, 2)) & (p.Y < 4.6 + 1.2 * wave(p.X, 7, 4) - .02 * (p.X - 15) ** 2), Mat(.68, .050, 58, 0), .6 - 1.4 * (p.X > 20)); b.sprite(100, 79, 26, p.spr())
with b.on('facade'):
    f = b.wallf(0, W, 0, WH - 3, Z0, Z0 + 7, MUD); b.rafters(WH - 6.8, x0=54, seed=3, r=1.9, lo=12, hi=17)
    b.hole(f, 18, 1.2, 28, 56.8, b=2.4); b.bbox(14, 50, 56.6, 60.4, Z0 - 2, Z0 + 2, OAK.new(L=.51), b=.9); D_ = Mat(.635, .060, 46, .5, (6, 14), t_wood); b.leaf(f, 18, 0, 28, 57, D_, split=14, bands=(.14, .74)); p = Pad(8, 10); p.put((np.hypot((p.X - 4) / 2.4, (p.Y - 4) / 3) < 1) & (np.hypot((p.X - 4) / 1.2, (p.Y - 4) / 1.8) > 1), IR, .5); b.sprite(29.4, 26, Z0 + 1, p.spr())
    # 窗：一扇板子往上支着，窗台上晾着刚补好的碗
    b.hole(f, 78, 35, 27, 15); b.bbox(74, 109, 31.8, 35, Z0 - 5, Z0 + 1, OLD_.new(L=.67), b=.9); b.grille(f, 78, 35, 27, 15, 2, 4, bar=1.7); b.bbox(76, 107, 50, 54, Z0 - 2, Z0 + 1, OK_, b=.9)
    for x, r, h, m, P in ((82.6, 4, 4, T_BUFF, P_BOWL), (91.6, 4, 3.6, CLAY.new(L=.63, **NT), P_BOWL), (101, 3.4, 7, LINEN.new(L=.74, **NT), P_JUG)): b.sprite(x, 35, Z0 - 3, jar(r, h, m, P))
    # 嵌在泥里的几只整盘子，两只锔过
    for x, y, r, m, m2, k in ((58, 42, 5.6, T_BUFF, LINEN.new(L=.79), 1), (68, 48, 4, CLAY.new(L=.64), T_BURN, 0), (65, 35, 3.6, LINEN.new(L=.76), T_BUFF, 0), (117, 46, 5, T_BURN, T_BUFF, 1), (7.6, 44, 3.8, CLAY.new(L=.65), T_NEW, 0)): plate(b, x, y, Z0 - .8, r, m, m2, k)
    # 门边一堆等着配的碎片
    g = np.random.default_rng(8); p = Pad(26, 14)
    for i in range(17): y = 1.4 + 5.2 * (i / 17) ** 1.2; x = 13 + g.uniform(-1, 1) * (10 - 1.25 * y); a = g.uniform(-.5, .5); r1, r2 = g.uniform(2.4, 3.9), g.uniform(1.5, 2.3); X, Y = (p.X - x) * math.cos(a) + (p.Y - y) * math.sin(a), -(p.X - x) * math.sin(a) + (p.Y - y) * math.cos(a); p.put((np.abs(X) / r1 + (np.abs(Y) / r2) ** 1.6 < 1), SH[i % 6], g.uniform(-.8, .8) + .8 * (Y > r2 * .1) - .7 * (X > r1 * .3))
    b.sprite(61, 0, Z0 - 6, p.spr())
with b.on('room'):
    b.light(80, 104, 35, 50); b.skirt(7, W - 7, ZB, 6, 3, INR.new(L=.64, **NT), 5)
    # 两层搁板，全是补好还没人来拿的碗
    for x0, x1, y, L_ in ((9, 76, 35, [(P_BOWL, 5, 5, T_BUFF, 23), (P_BOWL, 4.4, 4, CLAY), (P_BOWL, 4.6, 5, LINEN.new(L=.74))]), (9, 76, 48, [(P_BOWL, 4.4, 5, CLAY), (P_POT, 4, 7, T_BURN), (P_BOWL, 5, 4, LINEN.new(L=.74)), (P_JUG, 3.4, 9, T_BUFF), (P_BOWL, 4.4, 5, T_BURN), (P_POT, 3.6, 6, BISQ)])): shelf(b, x0, x1, y, L_)
    # 弓钻、锤子和一卷铜丝
    p = Pad(18, 26); [p.bar(4 + 3 * math.sin(t * math.pi), 3 + 18 * t, 4 + 3 * math.sin((t + .13) * math.pi), 3 + 18 * (t + .13), 1.7, OK_) for t in np.linspace(0, .87, 7)]; p.bar(4, 3, 4, 21, 1.1, ROPE); p.bar(13, 6, 13, 20, 1.6, OLD_); p.put((np.abs(p.X - 13) < 3.2) & (np.abs(p.Y - 19) < 1.8), IR, .8 - 1.2 * (p.Y < 18.6)); b.sprite(88, 33, ZB - 2, p.spr())
    # 小泥炉坐着水壶，烟往上走到旧缸烟囱里
    b.bbox(94, 107, 38, WH, 48, ZB, Mat(.60, .062, 44, .5, (9, 7), lambda u, v, s: t_brick(u, v, s, 9, 4.6)), b=1.5, sides='lr'); b.bbox(90, 111, 34, 38, 44, ZB, Mat(.71, .038, 66, .5, (8, 6)), b=1.1); b.bbox(97, 104, 38, 47, 47.4, 48.4, SOOT.new(L=.40, **NT), b=.3); b.sprite(100.5, 38, 45, jar(3.6, 7, CLAY.new(L=.62, **NT), P_JUG))
    bed(b, 82, 120, 0, Mat(.655, .050, 40, .3), T_BUFF, z=43, head=16, st=10, foot=10); b.sprite(77, 1.2, 48, jar(4, 8, CLAY.new(L=.60, **NT), P_POT))
if __name__ == '__main__': b.export2()
