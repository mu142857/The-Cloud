import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 镇库 import *
"""瓦匠家：檐哥一个人住。楼下是料和家伙，楼上睡觉，也堆着没干完的活。112 × 116 + 46，山墙朝前，正面。
布局和理由写在 art/sand_town/_design/设计.md。"""
b = Town('yan', X=112, Y=205, Z=70, left=40, right=60, front=4, wob=.5)
W, FY, WH, PK = 112, 60, 116, 46; Z0, ZB = 24, 60; M = W / 2; KR = PK / M
BRK = Mat(.665, .062, 46, .6, (9, 7), lambda u, v, s: t_brick(u, v, s, 9, 4.6)); LIME = Mat(.800, .026, 78, .6, (17, 12), t_lime(.66, 0)); INW = Mat(.70, .040, 72, .7, (15, 11), t_lime(.52, 0, 9)); INL = Mat(.645, .054, 56, .7, (13, 9), t_rammed)
CUT = ADOBE.new(L=.66, C=.058, h=58, tex=t_brick_adobe, amp=.4); NOTEX = dict(tex=None); OK_ = OAK.new(**NOTEX); OLD_ = OLDW.new(**NOTEX); BLU = Mat(.575, .034, 262, .5, (6, 14), t_wood); DOOR = Mat(.585, .060, 38, .5, (6, 14), t_wood)
# ================ 屋身：侧墙、后墙、楼板
for x0, x1 in ((0, 7), (W - 7, W)): b.box(x0, x1, 0, FY - 4, Z0, ZB, BRK); b.box(x0, x1, FY - 4, WH, Z0, ZB, CUT)
lo = b.box(0, W, 0, FY - 4, ZB, ZB + 6, INL); b.room_wall(lo.F, INL); up = b.wallf(0, W, FY - 4, WH, ZB, ZB + 6, INW, PK, 0, 0); b.room_wall(up.F, INW)
for x0, x1 in ((7, 82), (97, W - 7)):
    b.bbox(x0, x1, FY - 1.8, FY, Z0 + 2, ZB, OLDW.new(L=.66, tex=lambda u, v, s: 2.4 - 1.2 * (np.mod(u + 7 * wave(u, 40, 3), 27) < 1)), b=.7, sides='t', dk=1.4); b.bbox(x0, x1, FY - 6, FY - 1.8, Z0 + 2.6, ZB, OAK.new(L=.53), b=.9, sides='tb', dk=1.7)
b.bbox(-1, W + 1, -1, 1.2, Z0 - 3, ZB, Mat(.68, .040, 60, .9, (9, 4)), sides='lrt')
# ================ 屋顶：正面只看得见瓦的断口。底下一条封檐板，三根檩条头，上面一片压一片的边瓦；右坡缺了一段，露着木条和泥
OV, FZ = 10, Z0 - 11; Y_ = lambda x: WH + PK - abs(x - M) * KR      # 坡面（板子上沿）
for sg in (-1, 1):
    xe = M + sg * (M + OV); b.quad([(M, Y_(M), FZ + 1.5), (xe, Y_(xe), FZ + 1.5), (xe, Y_(xe), ZB + 8), (M, Y_(M), ZB + 8)], OAK, (sg * KR, 1, 0)); b.quad([(M, Y_(M) - 5, FZ), (xe, Y_(xe) - 5, FZ), (xe, Y_(xe), FZ), (M, Y_(M), FZ)], OAK.new(L=.52, tex=t_beam), (0, 0, -1), U=(1, -sg * KR, 0))
    b.quad([(M, Y_(M) - 1.2, FZ - .8), (xe, Y_(xe) - 1.2, FZ - .8), (xe, Y_(xe) + .4, FZ - .8), (M, Y_(M) + .4, FZ - .8)], OLDW.new(L=.62, tex=None), (0, 0, -1), U=(1, -sg * KR, 0))
for x in (M, 22, W - 22, 1, W - 1): b.beamend(x, Y_(x) - 8.2, Z0 - 8, Z0 + 2, 2.7)
g = np.random.default_rng(5); tn = math.hypot(1, KR); n_ = np.array([KR, 1]) / tn      # 边瓦：从檐往脊上一片压一片，每片是个翘起一点的断面
for sg in (-1, 1):
    n = 10; Ls = (M + OV) * tn
    for i in range(n):
        t0, t1 = i / n, (i + 1.22) / n; gone = sg > 0 and i in (4, 5, 6); P = lambda t, h: (M + sg * ((1 - t) * (M + OV) + n_[0] * h * 0) + sg * h * n_[0], WH + PK - (1 - t) * (M + OV) * KR + h * n_[1])
        if gone:                                         # 缺瓦：泥背、木条头
            if i == 4: a, c = P(.40, 0), P(.70, 0); b.quad([(*a, FZ - 1), (*c, FZ - 1), (*P(.70, 1.6), FZ - 1), (*P(.40, 1.6), FZ - 1)], Mat(.66, .050, 62, .8, (5, 3)), (0, 0, -1), U=(1, 0, 0)); [b.beamend(*P(t, 2.4), FZ - 1.6, Z0, 1.7, OLDW) for t in (.44, .52, .60, .67)]
            continue
        m = [T_OLD, T_BUFF, T_OLD, T_BURN, T_OLD, T_NEW][g.integers(0, 6)].new(tex=None, amp=.3); t1 = min(t1, 1.01); a0, a1, c1, c0 = P(t0, -.6), P(t1, -1.4), P(t1, 4.2), P(t0, 6.); z = FZ - 2.2 + i * .02; dk = g.uniform(-.3, .4)
        b.quad([(*a0, z), (*a1, z), (*c1, z), (*c0, z)], m, (0, 0, -1), U=(1, 0, 0), dk=dk); b.quad([(*P(t0, 4.6), z - .2), (*P(t1, 2.8), z - .2), (*c1, z - .2), (*c0, z - .2)], m, (0, 0, -1), U=(1, 0, 0), dk=dk + (1.5 if sg < 0 else .7), cast=False); b.quad([(*P(t0, -.4), z - .3), (*P(t0 + .012, -.4), z - .3), (*P(t0 + .012, 6.), z - .3), (*c0, z - .3)], m, (0, 0, -1), U=(1, 0, 0), dk=dk + (.4 if sg < 0 else -1.6), cast=False)
b.disc(M, WH + PK + 3.4, FZ - 3, 4.4, T_BUFF, lambda u, v, s: 1.2 - 1.8 * (u - v > 1.6) - 2.2 * (np.hypot(u, v + .4) < 1.8)); b.sprite(M, WH + PK + 7, FZ - 1, tilecat(T_OLD.new(L=.66, **NOTEX)))
# ================ 前墙：楼下窑砖，楼上刷得雪白（自家的灰，隔几天刷一遍）
with b.on('facade'):
    f = b.wallf(0, W, 0, FY, Z0, Z0 + 7, BRK); t = b.wallf(0, W, FY, WH, Z0 - 1, Z0 + 7, LIME, PK)
    dx, dw, dh = 13, 26, 46; b.hole(f, dx, 1.2, dw, dh); b.lintel(f, dx, dh + 1.2, dw, over=6, h=5)
    b.bbox(dx, dx + 11, 1.4, dh + 1, Z0 + 3, Z0 + 5, DOOR, b=.8); [b.bbox(dx + .6, dx + 10.4, y, y + 3, Z0 + 1.8, Z0 + 3, DOOR.new(tex=None, L=.54), b=.7) for y in (8, 33)]      # 半扇门关着
    b.hole(f, 58, 20, 24, 21); b.lintel(f, 58, 41, 24, over=5, h=4.4); b.grille(f, 58, 20, 24, 21, 3, 4, bar=1.7); b.bbox(54, 86, 16.4, 20, Z0 - 4, Z0 + 1, OLDW.new(L=.62, tex=None))
    b.skirt(0, W, Z0, 9, 4, BRK.new(L=.63), 3, gaps=((dx - 3, dx + dw + 3),))
    # 楼上：吊瓦的大门洞，两扇窗板敞着；山尖一个圆气窗
    b.hole(t, 40, 1, 32, 42, 5); b.shutter(t, 21, 4, 16, 40, BLU); b.shutter(t, 75, 4, 16, 40, BLU); b.bbox(35, 77, FY - 1, FY + 1.6, Z0 - 7, Z0 + 1, OLDW.new(L=.62, tex=None))
    b.hole(t, 50, 72, 12, .2, 6, b=1.6); b.bbox(M - .9, M + .9, FY + 70.4, FY + 80, Z0 + 3, Z0 + 4.4, OK_, b=.5)
    # 吊架：一根伸出来的方木，滑轮，绳子吊着一筐瓦
    b.bbox(M - 3, M + 3, FY + 60, FY + 66, Z0 - 17, Z0, OAK.new(L=.52), b=1.2); b.disc(M, FY + 57.6, Z0 - 15, 3.4, OLD_.new(L=.60), lambda u, v, s: 1.2 - 2.2 * (u - v > 1.) - 1.4 * (np.hypot(u, v) < 1.2)); b.stay((M + 2.6, FY + 57, Z0 - 15.4), (M + 2.6, FY + 27, Z0 - 15.4), 1.3, Mat(.60, .040, 66, 0))
    FB = lambda p, cx, y, r_: (tilepile(p, cx - 4, y - 1, 3, [T_NEW, T_BUFF], 8, 3), tilepile(p, cx + 4, y - 1, 2, [T_OLD, T_NEW], 8, 5)); q = basket(8.5, 10, 4, FB); b.sprite(M + 2.6, FY + 11, Z0 - 15, q); [b.stay((M + 2.6 + a, FY + 21, Z0 - 15.6), (M + 2.6, FY + 28, Z0 - 15.6), 1.2, Mat(.60, .040, 66, 0)) for a in (-7.4, 7.4)]
    # 披檐：前面看得见一整片瓦的地方。他自己家的，缺了一大块，天天说补
    A0, A1, YT, YE, ZE = -8, W + 8, FY - 1, FY - 15, Z0 - 17; GONE = [(52, 6, 19, 8), (62, 14, 13, 8)]
    q = b.quad([(A0, YT, Z0 - 1), (A1, YT, Z0 - 1), (A1, YE, ZE), (A0, YE, ZE)], tile(gone=GONE, fresh=[(18, 14, 10, 7)], row=7.6, old=.05, mudmat=Mat(.545, .058, 48, 0)), (0, 1, -1)); q.seed = 131; b.eave((A0, YE, ZE - .2), (A1, YE, ZE - .2), 131); b.bbox(A0 + 1, A1 - 1, YE - 3.4, YE - .6, ZE + 1, ZE + 4, OAK, b=.7)
    for x in (4, M - 2, W - 8): b.quad([(x, YE - 2, ZE + 3), (x + 3.6, YE - 2, ZE + 3), (x + 3.6, YE - 13, Z0), (x, YE - 13, Z0)], OK_, (0, -1, -1), cull=False, U=(1, 0, 0))
    b.bbox(A0 + .5, A1 - .5, YT - 1, YT + 1.6, Z0 - 4, Z0, Mat(.76, .036, 70, .7, (7, 3)), b=.9, sides='tb')
# ================ 室内
with b.on('room'):
    b.skirt(7, W - 7, ZB, 6, 3, INL, 5)
    # 楼下：码好的瓦、和泥的盆、一条长凳；墙上挂瓦刀、弓锯、草帽
    b.sprite(28, 1.2, 50, tiles_stack(4, 4, 7, .5)); b.sprite(50, 1.2, 46, jar(8, 7, OLDW.new(L=.55, **NOTEX), [(0, .8), (1, 1.)], paint=lambda y, t, q: band(.35, .5, SOOT)(y, t, q)))
    b.bbox(56, 80, 12, 15, 44, 54, OLDW.new(tex=lambda u, v, s: .6 * wave(u, 9, s))); [b.bbox(x, x + 3, 1.2, 12, 45, 48, OK_) for x in (58, 75)]; b.sprite(67, 15, 47, tiles_stack(2, 1, 3, 1.))
    p = Pad(48, 24); p.bar(1, 21, 46, 21, 2, OK_); p.bar(8, 9, 8, 20, 2, OK_); p.put((np.abs(p.X - 8) < 1.2 + .22 * (p.Y - 3)) & (p.Y < 10) & (p.Y > 2), Mat(.66, .012, 60, 0), .9 - 1.6 * (p.X > 8)); q = np.hypot((p.X - 22) / 6.6, (p.Y - 12) / 6.6); p.put(q < 1, STRAW_, .7 - .9 * (p.X + 8 - p.Y > 19) - .8 * (np.abs(q - .56) < .1)); p.bar(34, 7, 34, 20, 1.8, OK_); p.bar(40, 6, 40, 20, 1.8, OK_); p.bar(34, 8, 40, 8, 1.8, OK_); p.bar(34, 13.5, 40, 13.5, 1.5, SOOT); b.sprite(48, 26, ZB - 1, p.spr())
    b.sprite(89, 1.2, 50, ladder(74, 12, 0, 3))
    # 楼上：床、床脚和墙边堆着的活、窗下的桌子
    x0, x1, z = 11, 50, 42; b.bbox(x0, x0 + 3, FY, FY + 16, z, z + 14, OK_); b.bbox(x1 - 3, x1, FY, FY + 10, z, z + 14, OK_); b.bbox(x0 + 3, x1 - 3, FY + 5, FY + 8.4, z + 1, z + 13, OAK)
    p = Pad(38, 18); X = p.X - 2; top = 8 + 2.6 * np.exp(-((X - 23) / 8) ** 2) + .7 * wave(X, 6, 3); p.put((X > 8) & (X < 33) & (p.Y < top) & (p.Y > .5), MUST.new(L=.68), np.round(1.2 * wave(X + p.Y * .4, 5.4, 2) + .9 * (p.Y > top - 2) - .9 * (p.Y < 3))); p.put(((X - 5) / 5) ** 2 + ((p.Y - 7) / 3.) ** 2 < 1, LINEN, 1.2 - 1.6 * (X - 5 > p.Y - 5)); b.sprite(30, FY + 6, z - .6, p.spr())
    b.sprite(67, FY, 44, tiles_stack(3, 3, 12, .3)); b.sprite(102, FY, 46, jar(4.6, 13, T_BURN.new(**NOTEX), P_JAR)); b.board(17, 50, FY + 33, ZB - 8, ZB)
    [b.sprite(x, FY + 33, ZB - 5, q) for x, q in ((23, jar(4, 9, BISQ.new(**NOTEX), P_JUG)), (33, jar(4.6, 5, T_OLD.new(**NOTEX), P_BOWL)), (43, jar(4, 7, CLAY.new(**NOTEX), P_POT)))]
    p = Pad(20, 40); p.bar(0, 37, 19, 37, 1.8, OK_); cloth(p, 2, 11, 36, 26, Mat(.62, .040, 250, .3), 2, taper=-.04, sag=.4); cloth(p, 12, 18, 36, 18, LINEN, 5, sag=.3); b.sprite(70, FY + 24, ZB - 2, p.spr())
    b.hole(up, 48, 68, 16, 12, b=1.4, dep=3, mat=INW)
    # 屋架：一根大梁，两根斜撑，横梁上晾着一串东西
    b.bbox(6, W - 6, WH - 2, WH + 2.6, 40, 45, OAK, b=1.); b.bbox(M - 2, M + 2, WH + 2, WH + PK - 5, 41, 44, OK_, sides='lr'); [b.stay((M + sg * 2, WH + 5, 40), (M + sg * 25, Y_(M + 25) - 5, 40), 3.2, OK_) for sg in (-1, 1)]
# ================ 能拿走的小件。梯子挡在屋子前面，前墙淡的时候跟着淡
b.prop('长梯', 94, 3, ladder(112, 13, 0, 1, OLDW), fade=True, wall=Z0 - 4)
b.prop('瓦垛', 142, 12, tiles_stack(4, 5, 14, .4)); b.prop('瓦垛矮', 58, 12, tiles_stack(3, 2, 11, .8), fade=True, wall=Z0 - 4)
HORSE = Pad(34, 22); p = HORSE; [p.bar(x0, 0, x1, 11, 2.6, OK_) for x0, x1 in ((4, 7), (30, 27))]; p.put((np.abs(p.X - 17) < 15.5) & (p.Y > 10.6) & (p.Y < 14), OLD_, 1. - 1.3 * (p.Y < 12)); tilepile(p, 11, 14, 2, [T_NEW, T_BUFF], 10, 4); p.bar(20, 14.8, 28, 14.8, 1.8, OK_); p.put((np.abs(p.X - 20) < 1.8) & (p.Y > 13.8) & (p.Y < 18), SOOT.new(L=.48), .8)
b.prop('敲瓦凳', -20, 12, p.spr()); b.prop('泥桶', 74, 11, jar(6, 9, OLDW.new(L=.56, **NOTEX), [(0, .8), (1, 1.)], paint=lambda y, t, q: band(.2, .3, SOOT)(y, t, q) + band(.88, 1.1, BISQ)(y, t, q)), fade=True, wall=Z0 - 4)
b.stand = {'左坡': [(-OV + 1, Y_(-OV) + 6, 30), (M, WH + PK + 7, 30)], '右坡': [(M, WH + PK + 7, 30), (W + OV - 1, Y_(W + OV) + 6, 30)], '披檐': [(A0, YT + 1.6, 14), (A1, YT + 1.6, 14)], '楼上': [(8, FY, 30), (W - 8, FY, 30)], '楼下': [(8, 1.2, 30), (W - 8, 1.2, 30)]}
if __name__ == '__main__': b.export('瓦匠家')
