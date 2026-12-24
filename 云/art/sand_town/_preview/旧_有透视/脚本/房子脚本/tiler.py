import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 镇库 import *
"""瓦匠的院子：左边矮的一间是作坊，屋顶正翻修到一半；右边是两层的小楼，楼下做饭、楼上睡觉。墙刷过灰，脊上蹲一只瓦猫。
布局、为什么这么放，写在 art/sand_town/_design/设计.md。"""
b = Town('tiler', X=286, Y=236, Z=90, left=26, right=40, front=24)
AX1, AZ0, AZ1, AH = 128, 20, 68, 68                          # 作坊
TX0, TX1, TZ0, TZ1, TH, FY = 124, 208, 12, 74, 148, 76        # 小楼；FY 是二楼楼板
LIME = Mat(.745, .036, 66, .7, (17, 12), t_lime(.62, 14)); LIM2 = Mat(.725, .046, 46, .5, (17, 12), t_lime(.62, 0, 131, 131)); INW = Mat(.70, .036, 74, .6, (15, 11), t_lime(9, 0, 20)); INP = Mat(.66, .052, 44, .6, (15, 11), t_lime(9, 0, 70))
FL = Mat(.55, .066, 44, .8, (13, 6), lambda u, v, s: .7 * (fnoise(u, v * 2.4, 23, 13, s) > .3)); BLU = Mat(.545, .036, 262, .5, (6, 14), t_wood); BOARD = OLDW.new(tex=lambda u, v, s: t_woodh(u, v, s, 5))
# ================ 作坊：土坯墙刷灰，掉皮；屋顶左半是旧瓦，中间揭开了，右边铺上了新瓦
b.box(0, 7, 0, AH, AZ0, AZ1, LIME).R.__dict__.update(lay='room', mat=INW); bk = b.box(0, TX0, 0, AH, AZ1 - 6, AZ1, LIME); b.room_wall(bk.F, INW)
with b.on('facade'): f = b.box(0, TX0, 0, AH, AZ0, AZ0 + 7, LIME)
with b.on('room'): b.quad([(7, 1.2, AZ0 + 7), (TX0, 1.2, AZ0 + 7), (TX0, 1.2, AZ1 - 6), (7, 1.2, AZ1 - 6)], FL); b.box(2, TX0, -1, 1.2, AZ0 + 2, AZ0 + 7.2, FL)
GONE = [(63, 20, 25, 30)]; rf = b.roofx(0, AX1 - 8, AZ0, AZ1, AH, 19, over=(6, 10), wall=LIME, seed=1, ridge=False, gone=GONE, fresh=[(104, 20, 23, 34)], old=.12)
yr = AH + 19 + 3; rz = (AZ0 + AZ1) / 2; b.ridge(-6, 38, yr, rz, seed=3); b.ridge(88, TX0, yr, rz, seed=6, m=T_NEW); b.box(36, 90, yr - 3, yr - .4, rz - 2.6, rz + 2.6, OAK)
sl = 19 / ((AZ1 - AZ0) / 2); ry = lambda z: yr - 1 - sl * (rz - z)      # 前坡上离地多高
b.box(34, 88, ry(30) + 1, ry(30) + 3, 28.6, 32, BOARD)                   # 工匠踩的横板，别踩碎瓦
# ================ 小楼
b.box(TX0, TX0 + 7, 0, TH, TZ0, TZ1, LIM2).R.__dict__.update(lay='room', mat=INP); r = b.box(TX1 - 7, TX1, 0, TH, TZ0, TZ1, LIM2); bt = b.box(TX0, TX1, 0, TH, TZ1 - 6, TZ1, LIM2); b.room_wall(bt.F, INP)
with b.on('facade'): t = b.box(TX0, TX1, 0, TH, TZ0, TZ0 + 7, LIM2); t.R.lay = 'shell'
with b.on('room'):
    b.quad([(TX0 + 7, 1.2, TZ0 + 7), (TX1 - 7, 1.2, TZ0 + 7), (TX1 - 7, 1.2, TZ1 - 6), (TX0 + 7, 1.2, TZ1 - 6)], FL); b.box(TX0 + 2, TX1 - 2, -1, 1.2, TZ0 + 2, TZ0 + 7.2, FL)
    fl = b.box(TX0 + 7, TX1 - 7, FY - 3, FY, TZ0 + 2, TZ1 - 6, OAK, top=BOARD); g = np.random.default_rng(2); x = TX0 + 12
    while x < TX1 - 12: b.box(x, x + 3.4, FY - 7, FY - 3, TZ0 + 3, TZ1 - 6, OAK.new(tex=None)); x += g.uniform(11, 15)
hp = b.hipx(TX0, TX1, TZ0, TZ1, TH, 29, over=9, inset=27, seed=4, fresh=[(20, 12, 10, 8)], old=.05)
g = np.random.default_rng(6); x = TX0 + 3                    # 二楼楼板的梁头伸在墙外
while x < TX1 - 5: b.box(x, x + 3.6, FY - 4, FY - .4, TZ0 - 3, TZ0 + .2, OAK.new(tex=None)); x += g.uniform(12, 17)
# 烟囱：土坯砌的，贴在右墙后半截，一路冒过屋顶
b.box(TX1, TX1 + 11, 0, 40, 50, 66, ADOBE.new(tex=t_brick_adobe)); b.box(TX1 + 1, TX1 + 9, 40, 186, 52, 63, ADOBE.new(tex=t_brick_adobe)); b.box(TX1 - .5, TX1 + 10.5, 184, 188, 50.5, 64.5, T_OLD.new(L=.55), top=T_OLD)
for x in (TX1 + .6, TX1 + 5.6): b.box(x, x + 3.4, 188, 193, 52, 56, T_OLD)
b.box(TX1 - 1, TX1 + 11, 193, 195.4, 50, 65, T_BUFF)
b.sidewin(r.R, 13, 104, 18, 20); b.sidewin(r.R, 12, 34, 16, 14)
# ================ 前墙
with b.on('facade'):
    # 作坊的大门：两扇板门全敞着，贴在墙上
    du, dw, dh = 43, 40, 54; b.hole(f, du, 1.2, dw, dh); b.lintel(f, du, dh + 1.2, dw, h=5.5, over=8)
    for u, w in ((du - 20, 18), (du + dw + 2, 18)):
        b.shutter(f, u, 1.6, w, dh - 1, Mat(.555, .070, 34, .5, (6, 14), t_wood), 2.4)
    b.hole(f, 10, 33, 11, 13); b.lintel(f, 10, 46, 11, 3, 3.6)
    # 小楼的门和窗
    tu, tw, th = 12, 29, 60; b.hole(t, tu, 1.2, tw, th); b.lintel(t, tu, th + 1.2, tw, h=5); b.box(TX0 + tu - 4, TX0 + tu + tw + 4, 0, 1.8, TZ0 - 8, TZ0 + 1, Mat(.60, .035, 60, .8, (9, 6)))
    b.lbox(t.F, tu + 16, tu + tw, 1.4, th + 1, 3.4, 5.4, Mat(.555, .070, 34, .5, (6, 14), t_wood)); b.lbox(t.F, tu + 18, tu + 20, 27, 31, 2.4, 3.4, SOOT)      # 关着的半扇门，留半扇敞着
    b.hole(t, 53, 32, 18, 20, 4); b.grille(t, 53, 32, 18, 21, 2, bar=1.7); b.lbox(t.F, 50, 74, 28.6, 32, -4, 1, OAK)
    b.hole(t, 14, FY + 21, 17, 24, 5); b.shutter(t, 4, FY + 21, 9, 24, BLU); b.shutter(t, 32, FY + 21, 9, 24, BLU); b.lbox(t.F, 11, 34, FY + 18, FY + 21, -3, 1, OAK)
    # 楼上朝前一个小木阳台：两根斜撑，搭着被子，摆两盆花
    b.hole(t, 47, FY + 1, 20, 42); b.lintel(t, 47, FY + 43, 20, 4.4, 4)
    p = Pad(22, 34); cloth(p, 1, 9, 33, 31, MUST, 6, sag=.5); p.bar(0, 32.6, 21, 32.6, 1.8, OAK.new(tex=None)); b.sprite(TX0 + 57, FY + 9, TZ0 + 5, p.spr())
    B0, B1, BZ = TX0 + 41, TX0 + 74, -3; b.box(B0, B1, FY - 2.4, FY + .6, BZ, TZ0 + .5, BOARD, front=OAK); 
    for x in (B0 + 3, B1 - 6): b.quad([(x, FY - 2, BZ + 2), (x + 3, FY - 2, BZ + 2), (x + 3, FY - 17, TZ0), (x, FY - 17, TZ0)], OAK.new(tex=None), (0, -1, -1), cull=False)
    for x in (B0 + 1, B0 + 9.4, B0 + 16, B0 + 23.6, B1 - 1): b.box(x - 1, x + 1, FY, FY + 15, BZ + .4, BZ + 2.2, OAK.new(tex=None))
    b.box(B0 - 1, B1 + 1, FY + 15, FY + 17.4, BZ - .3, BZ + 3, OAK); [b.box(B1 - 2, B1, FY + a, FY + c, BZ + 2, TZ0, OAK.new(tex=None)) for a, c in ((15, 17.4),)]
    p = Pad(20, 24); cloth(p, 1, 18, 22, 20, LINEN, 4, stripe=(INDIGO, 7, 2.4), sag=.3); b.sprite(B0 + 12, FY - 1.6, BZ - .6, p.spr())
    for x, h_, sd_, m in ((B1 - 6, 8, 3, GRASS), (B0 + 27.4 - 7, 6, 8, GRASS)): b.sprite(x, FY + 17.4, BZ + 1, jar(3.6, 5.4, T_OLD, P_BOWL)); b.sprite(x, FY + 22, BZ + 1.4, tuft(h_, sd_, m), cast=False)
# ================ 门上的瓦披檐：自家瓦做的，挑在两根斜撑上
sd_ = 31; b.slope((TX0 - 1, 74, TZ0), (TX0 + 42, 74, TZ0), (TX0 + 42, 65, TZ0 - 14), (TX0 - 1, 65, TZ0 - 14), tile(), cov=0).seed = sd_; b.eave((TX0 - 1, 65, TZ0 - 14.2), (TX0 + 42, 65, TZ0 - 14.2), sd_); b.box(TX0, TX0 + 41, 62.4, 64.6, TZ0 - 13, TZ0 - 10, OAK)
for x in (TX0 + 3, TX0 + 36): b.stay((x, 63, TZ0 - 11), (x, 49, TZ0 - .3), 2.8, OAK.new(tex=None))
b.sprite(hp.ridge[0][0] + 9, hp.ridge[0][1] + 3, hp.ridge[0][2] - 1, tilecat())
# ================ 室内：作坊
Zb = AZ1 - 6
def tilemold(x, z, y=1.2): b.cyl(x, z, 6, y, y + 15, OLDW.new(tex=lambda u, v, s: -1. * (np.mod(u, 5) < 1) - 1.3 * (np.abs(v - 4) < .8) - 1.3 * (np.abs(v - 11) < .8)), 16, r1=5, cap=DARK.new(L=.38))
with b.on('room'):
    b.hole(bk, 86, 36, 17, 17); b.grille(bk, 86, 36, 17, 17, 2, 3); b.box(84, 105, 33.6, 36, Zb - 2, Zb + 1, OAK.new(tex=None))
    for y in (17, 34):                                     # 后墙两层架子：一片片立着阴干的瓦坯
        b.box(10, 47, y - 2.4, y, Zb - 11, Zb, BOARD); g = np.random.default_rng(y); x = 14
        while x < 44: h_ = 11; p = Pad(9, 13); q = np.hypot((p.X - 4.5) / 4.2, p.Y / h_); m = [WET, BISQ, BISQ, CLAY][g.integers(0, 4)].new(tex=None); p.put(q < 1, m, 1. - 1.5 * (p.X > 5.6)); q = np.hypot((p.X - 4.8) / 2.6, p.Y / (h_ - 2.4)); p.put(q < 1, m, -2.6 + .8 * (p.X > 5)); b.sprite(x, y, Zb - 7 + g.uniform(-1, 1), p.spr()); x += g.uniform(6.6, 8.6)
    for x in (11, 44): b.box(x, x + 2.4, 1, 34, Zb - 10, Zb - 7.6, OAK.new(tex=None))
    b.box(52, 83, 18, 21.4, 42, 56, BOARD); [b.box(x, x + 3, 1.2, 18, z, z + 3, OAK.new(tex=None)) for x in (54, 78) for z in (43, 52)]
    b.box(58, 72, 21.4, 23, 44, 52, WET.new(amp=.5)); b.sprite(77, 21.4, 48, jar(4, 7, T_OLD, P_POT)); tilemold(92, 40); tilemold(108, 46); b.mound(66, 34, [(1, 12, 6), (5, 9, 4.6), (8, 5, 3)], n=12, mat=WET.new(amp=.3), top=WET, snow=9, seed=3)
    p = Pad(38, 26)                                        # 墙上挂的家伙：瓦刀、弓锯、草帽
    p.bar(1, 22, 36, 22, 2, OAK.new(tex=None)); p.bar(6, 9, 6, 21, 2, OAK.new(tex=None)); p.put((np.abs(p.X - 6) < 1.2 + .22 * (p.Y - 3)) & (p.Y < 10) & (p.Y > 2), Mat(.52, .012, 40, 0), .9 - 1.6 * (p.X > 6)); q = np.hypot((p.X - 18) / 6.6, (p.Y - 13) / 6.6); p.put(q < 1, STRAW_, .7 - .9 * (p.X + 12 - p.Y > 19) - .8 * (np.abs(q - .56) < .1)); p.bar(29, 8, 29, 21, 1.8, OAK.new(tex=None)); p.bar(34, 7, 34, 21, 1.8, OAK.new(tex=None)); p.bar(29, 9, 34, 9, 1.8, OAK.new(tex=None)); p.bar(29, 14.5, 34, 14.5, 1.5, SOOT); b.sprite(67, 36, Zb - 1, p.spr())
    # 小楼楼下：灶、饭桌、上楼的梯子
    z2 = TZ1 - 6; sv = b.box(TX1 - 36, TX1 - 8, 0, 22, 44, z2, Mat(.62, .055, 52, .8, (8, 7), t_rammed)); sv.F.holes.append(rect_hole(8, 1.5, 11, 9, 4)); b.box(TX1 - 35, TX1 - 9, 0, 20, 48, 50, Mat(.34, .06, 30, 0)); b.sprite(TX1 - 24, 22, 52, jar(8.5, 10, SOOT.new(L=.42), P_POT)); b.sprite(TX1 - 12, 22, 50, jar(3.6, 9, T_BUFF, P_JUG))
    b.box(TX1 - 34, TX1 - 10, 44, 46, z2 - 8, z2, BOARD); x = TX1 - 31
    for P_, rr, hh, m in ((P_BOWL, 4.4, 4, ROSE), (P_JAR, 4, 9, T_OLD), (P_POT, 4, 6, BISQ)): b.sprite(x + rr, 46, z2 - 5, jar(rr, hh, m.new(tex=None), P_)); x += 2 * rr + 1
    b.sprite(TX0 + 27, 1.2, z2 - 9, ladder(76, 13, 6, 3)); b.box(TX0 + 30, TX0 + 54, 17, 20, 26, 38, BOARD); [b.box(x, x + 2.6, 1.2, 17, z, z + 2.6, OAK.new(tex=None)) for x in (TX0 + 31, TX0 + 50) for z in (27, 35)]; b.sprite(TX0 + 38, 20, 31, jar(5, 4.6, BISQ.new(tex=None), P_BOWL)); b.sprite(TX0 + 48, 20, 33, jar(3, 5, CLAY.new(tex=None), P_POT))
    # 楼上：床、箱子、窗台下一排没烧的小瓦猫
    k = b.box(TX0 + 9, TX0 + 44, FY, FY + 12, 40, z2 - 1, BOARD, front=OAK); b.box(TX0 + 9, TX0 + 44, FY + 12, FY + 17, 41, z2 - 2, INDIGO, top=INDIGO.new(tex=lambda u, v, s: (.9 * wave(u + v * .5, 7, s), [(np.mod(u, 12) < 3, LINEN, .6 * wave(u, 7, s))])), front=INDIGO.new(tex=lambda u, v, s: (.9 * wave(u, 6, s), [(np.mod(u, 12) < 3, LINEN, .6 * wave(u, 6, s))]))); b.box(TX0 + 10, TX0 + 19, FY + 17, FY + 21, 45, z2 - 3, LINEN); b.box(TX0 + 7, TX0 + 9, FY, FY + 19, 39, z2, OLDW.new(tex=None))
    b.hole(bt, 38, FY + 29, 17, 18); b.box(TX0 + 36, TX0 + 57, FY + 26.6, FY + 29, z2 - 3, z2 + 1, OAK.new(tex=None)); b.box(TX1 - 26, TX1 - 9, FY, FY + 15, 46, z2, Mat(.52, .07, 30, .5, (6, 10), t_woodh), top=OLDW.new(tex=None)); b.sprite(TX1 - 18, FY + 15, 54, tilecat(BISQ.new(tex=None))); 
    p = Pad(24, 36); p.bar(1, 33, 23, 33, 1.8, OAK.new(tex=None)); cloth(p, 3, 13, 32, 25, ROSE, 2, taper=-.04, sag=.4); cloth(p, 14, 21, 32, 18, LINEN, 5, sag=.3); b.sprite(TX1 - 17, FY + 28, z2 - 2, p.spr())
# ================ 右边院子：花瓦墙（自家的瓦拼的），墙里码着瓦
def lattice(x0, x1, z, y0, h):                          # 瓦花：一片片瓦背对背拼出来的鱼鳞空格
    def cell(u, v): j = np.floor(v / 5.6); x = np.mod(u + (j % 2) * 5.5, 11) - 5.5; f_ = v - j * 5.6; q = np.hypot(x / 5.5, f_ / 5.6); return j, x, q
    b.add(Face((x0, y0, z), (1, 0, 0), (0, 1, 0), [(0, 0), (x1 - x0, 0), (x1 - x0, h), (0, h)], T_OLD.new(tex=lambda u, v, s: (lambda c: 1.1 - 1.7 * (c[1] > .6) + (cellrand(np.floor((u + (c[0] % 2) * 5.5) / 11), c[0], 5) - .5) * 1.8)(cell(u, v))), (0, 0, -1), mask=lambda u, v: (lambda c: (c[2] < 1.02) & (c[2] > .66))(cell(u, v)))); b.add(Face((x0 + .6, y0, z + 3), (1, 0, 0), (0, 1, 0), [(0, 0), (x1 - x0, 0), (x1 - x0, h), (0, h)], T_BURN, (0, 0, -1), dk=-1.6, cast=False, mask=lambda u, v: (lambda c: (c[2] < 1.02) & (c[2] > .66))(cell(u, v))))
b.mudwall(218, 74, 80, [(0, 25), (30, 23), (66, 24)], LIME, 3); b.box(TX1 + 74, TX1 + 81, 0, 45, 71, 83, LIME); b.box(TX1 + 72.6, TX1 + 82.4, 45, 48, 69.6, 84.4, T_OLD); lattice(219, 283, 75, 24.4, 16.8); b.box(217, 284, 41, 43.4, 73, 81, T_BUFF.new(tex=lambda u, v, s: -.9 * (np.mod(u + 3 * wave(u, 9, s), 12) < 1)))
b.sprite(262, 0, 92, tree(92, 5), cast=False).free = True; b.sprite(236, 0, 62, tiles_stack(6, 5, 4, .25)); b.sprite(268, 0, 58, tiles_stack(5, 3, 9, .7))
# ================ 能拿走的小件
yz = lambda x, z: ry(z)
b.prop('屋顶新瓦', 98, 28, tiles_stack(4, 2, 2, 1.), y=ry(28) + 2.2); b.prop('屋顶泥桶', 72, 29.5, jar(5.5, 9, OLDW.new(tex=None), P_BOWL[:0] + [(0, .8), (1, 1.)], paint=lambda y, t, q: band(.2, .3, SOOT)(y, t, q) + band(.75, .84, SOOT)(y, t, q), inner=BISQ.new(tex=None)), y=ry(30) + 3)
b.prop('梯子', 24, 4, ladder(76, 14, 7, 1)); b.prop('瓦垛', 228, 8, tiles_stack(7, 3, 11, .55)); b.prop('瓦垛高', 270, 2, tiles_stack(5, 5, 14, .35)); FB = lambda p, cx, y, r_: (tilepile(p, cx + 4.6, y + .5, 4, [T_OLD, T_NEW], 9, 5), tilepile(p, cx - 4.6, y - 1, 6, [T_NEW, T_NEW, T_BUFF], 10, 3), p.dark(np.abs(p.Y - y + 1.6 - .02 * (p.X - cx) ** 2) < 0, 0))
b.prop('瓦筐左', 100, -6, basket(11, 13, 3, FB)); b.prop('瓦筐右', 196, -7, basket(11, 13, 6, FB)); b.prop('大罐', 8, 6, jar(9, 25, T_BURN.new(L=.52), P_JAR, seed=4))
HORSE = Pad(38, 26); p = HORSE; [p.bar(x0, 0, x1, 15, 2.6, OAK.new(tex=None)) for x0, x1 in ((3, 7), (32, 28))]; p.poly([(1, 14), (33, 14), (37, 17), (5, 17)], OLDW.new(tex=None), 1.); p.put((p.X > 1) & (p.X < 33) & (p.Y > 11.4) & (p.Y <= 14.2), OLDW.new(tex=None), -.5 + .4 * wave(p.X, 7, 1)); tilepile(p, 14, 16.5, 2, [T_NEW, T_BUFF], 12, 4); p.bar(24, 17, 33, 22, 2, OAK.new(tex=None)); p.put(np.hypot((p.X - 25) / 3, (p.Y - 18) / 2.4) < 1, SOOT, .8); b.prop('敲瓦凳', 62, -5, p.spr())
# ================ 门前的地：立着嵌进土里的碎瓦片铺的小道
def shardpath(X, Z): m = (np.abs(X - 151 - 5 * np.sin(Z / 13)) < 16 + 3 * fnoise(X, Z, 7, 9, 3)) & (Z < 4) & (fnoise(X, Z, 13, 17, 5) < .5); j = np.floor((Z + 99) / 13.6); i = np.floor((X + (j % 2) * 6 + .3 * Z) / 11.5); r_ = cellrand(i, j, 5); return m, T_OLD.new(L=.60, C=.078, h=46, amp=.3), (r_ - .5) * 2.4 - 1.5 * ((Z + 99) - j * 13.6 < 4.6)
b.patch.append(lambda X, Z: ((np.hypot((X - 64) / 44, (Z - 6) / 26) + .35 * fnoise(X, Z, 13, 17, 3) < 1) & (Z < 20), Mat(.655, .062, 56, .7, (15, 11)), .2)); b.patch.append(shardpath)
b.stand = {'作坊屋脊': [(-4, yr + 3, rz), (TX0 - 4, yr + 3, rz)], '横板': [(36, ry(30) + 3, 30), (86, ry(30) + 3, 30)], '楼顶': [(hp.ridge[0][0], hp.ridge[0][1] + 3, hp.ridge[0][2]), (hp.ridge[1][0], hp.ridge[1][1] + 3, hp.ridge[1][2])], '阳台': [(B0 + 4, FY + .6, 4), (B1 - 4, FY + .6, 4)]}
if __name__ == '__main__': b.export('瓦匠的院子')
