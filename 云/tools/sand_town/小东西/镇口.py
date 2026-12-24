"""第 56 遍：飞船外那段路。从盐湖走白脚印路过来的人，到镇口前最后歇一次脚。"""
from 件库 import *
@item('岔路牌')
def _(D):
    [D.ball(x, h, rx, rh, 3, m, 2, seed=i, rough=.18) for i, (x, h, rx, rh, m) in enumerate(((-6, 2, 5, 3.4, STONE), (5, 2, 6, 3.6, STONEL), (0, 4, 5, 3.6, STONE), (11, 1.4, 3, 2.2, STONE)))]
    D.r(0, 2, 1.5, 47, 4, WOODD, 3, wob=.5, seed=3); D.r(1.4, 46, 1.5, 48.6, 5, WORN, 3)
    def board(x0, x1, h, w, m, tip, sd): e = .7; a, b = (x0, x1) if tip > 0 else (x1, x0); D.p([(a, h - e), (b - 5 * tip, h + .6), (b, h + w / 2 + .5), (b - 5 * tip, h + w + 1), (a, h + w - .4)], 7 + .4 * wave(D.U, 5, sd), m, .35 * wave(D.H, 2.2, sd))
    board(-20, 12, 36, 9, WOODL, -1, 1); board(-9, 23, 25.5, 8.4, WORN, 1, 2); board(-15, 8, 16.6, 7, WOODD.new(L=.56), -1, 3)
    [D.dot(x, h, .9, IRONM, -1) for x, h in ((1.2, 42.6), (1.2, 38), (.8, 31.6), (.6, 28), (.6, 21))]
    D.p([(-11, 38.4), (-6, 38.6), (-5.4, 43), (-10.4, 43.2)], 8, SALT, .4); D.p([(-11, 38.4), (-6, 38.6), (-6.2, 40), (-10.8, 39.8)], 8.1, SALT, -1)      # 白的一块：盐湖
    D.vase(12, [(27, 1.6), (29, 3), (31, 2.6), (32, 1.4), (32.8, 2)], REDC, 7.2, over=True)                                            # 一只红罐：陶瓦镇
    D.line([(-10, 19.4), (-8, 21), (-6, 19.4), (-4, 21)], 1.2, BLUEC, 7.6)                                                            # 两道水纹：河沟
    D.line([(-15, 37), (-15.6, 32), (-15, 29.6)], 1.1, HEMP, 8); D.p([(-17, 24.6), (-13.4, 25), (-14, 30), (-16.4, 29.8)], 8, TERRA, 0); D.tuft(-10, 8, 5, seed=2); D.tuft(9, 6, 4, GR, seed=5)
@item('靠着石头的旧车轮')
def _(D):
    D.ball(14, 9, 12, 12, 9, STONEL, 0, seed=4, rough=.16, sq=2.5); D.ball(22, 3, 6, 5, 4, STONE, 1, seed=8, rough=.2); D.stain((D.U > 12) & (D.H > 14 + 2 * wave(D.U, 4, 3)) & (D.I >= 0), Mat(.62, .05, 118, .4, (4, 3)), 0)
    cx, cy = -3, 18
    for i in range(8):
        a = math.radians(i * 45 + 14); e = 15.5 if i != 6 else 8
        D.r(cx + 2.5 * math.cos(a), cy + 2.5 * math.sin(a), cx + e * math.cos(a), cy + e * math.sin(a), 2.5, WOODL, 9, w1=2)
    q = np.hypot(D.U - cx, D.H - cy); th = np.degrees(np.arctan2(D.H - cy, D.U - cx)) % 360; D.ring(cx, cy, 13.6, 18, WOODD, 10, d=2); D.stain((q > 13.6) & (q < 18) & (np.abs((th - 7) % 60 - 30) < 2.6), IRONM, -.6); D.ring(cx, cy, 17, 18.3, IRONM, 11, d=.8); D.dig((q > 13) & (np.abs(th - 74) < 7), 60)
    D.I[(q > 13) & (np.abs(th - 74) < 7) & (D.H > 30)] = -1; D.ball(cx, cy, 4.2, 4.2, 3, WOODD, 11); D.ball(cx, cy, 1.7, 1.7, 1, SHADE, 13)
    D.tuft(-7, 13, 6, GR, seed=3, z=13); D.tuft(4, 9, 5, DRYG, seed=6, z=13); D.tuft(-17, 7, 4, seed=9, z=13)
@item('盐贩的背架')
def _(D):
    D.r(-10, 0, -5, 47, 3, WOODD, 2, wob=.5, seed=1); D.r(10, 0, 5, 47, 3, WOODD, 2, wob=.5, seed=2); D.r(-8, 30, 8, 30, 2.4, WOODD, 3); D.r(-6, 43, 6, 43, 2.4, WORN, 3); D.r(15, 0, 6, 33, 2.4, WOODL, 1, wob=.4, seed=5)
    D.box(-14, 9, 14, 12, 3, WORN, 3, seed=4)                                       # 托板
    for x0, h0, x1, h1, sd in ((-12, 12, 1, 21, 1), (1.6, 12, 12.6, 20.4, 2), (-7, 21, 7, 30, 3)):
        D.box(x0, h0, x1, h1, 5, SALT, 4, seed=sd, rough=.9, bev=1.8); D.stain((D.U > x0) & (D.U < x1) & (D.H > h0) & (D.H < h1) & (fnoise(D.X, D.Y, 5, 4, sd) > .45), None, -.9)
    D.line([(-12.4, 11), (-8, 21), (-4, 31), (4, 31), (8, 21), (12.6, 11)], 1.5, HEMP, 10); D.line([(-7, 26), (7, 25)], 1.4, HEMP, 10)
    D.line([(-5.4, 41), (-9.6, 36), (-10.4, 29)], 2.2, LEATHER, 6); D.line([(5.4, 41), (9.6, 36), (10, 29)], 2.2, LEATHER, 6)      # 背带
    D.ball(0, 44, 6.6, 3.6, 3, STRAW, 5, seed=3); D.box(-9, 45, 9, 46.4, 2, STRAW, 5, .6); D.stain((np.abs(D.H - 44) < 1) & (np.abs(D.U) < 7) & (D.Z > 6), REDC, 0)      # 挂在顶上的草帽
    D.ball(-8.4, 1, 2.8, 1.8, 1.4, SALT, 6); D.tuft(12, 6, 4, seed=2)
@item('三片瓦搭的小龛')
def _(D):
    D.box(-15, 0, 15, 5, 5, STONEL, 2, seed=2, rough=.8); D.box(-12, 5, 12, 7.6, 4, STONE, 2, seed=5)
    D.p([(-9, 7), (9, 7), (9, 22), (0, 30), (-9, 22)], 2, SHADE, .2)
    D.p([(-12, 7), (-8.4, 7), (-7.6, 23), (-11, 23)], 6, TERRA, .2); D.p([(12, 7), (8.4, 7), (7.6, 23), (11, 23)], 6, TERRA, -.2)
    D.r(-15.5, 21, 1.6, 33.4, 5, TERRA.new(L=.67), 7, seed=3); D.r(15.5, 21, -.6, 33.4, 5, T_BUFF.new(tex=None, amp=.3), 8, seed=4); D.vase(.4, [(31, 3), (33, 3.6), (35, 2), (37, 2.4), (39, .8)], TERRA, 9)
    D.vase(-1, [(7.6, 3.6), (11, 3.4), (15, 2.4), (16, 1.6)], LIME, 4, over=True); D.ball(-1, 18, 2.7, 2.7, 2, LIME, 5); [D.dot(-1 + a, 18, .55, SHADE, 0) for a in (-1.1, 1.1)]; D.stain((np.abs(D.H - 14.6) < .9) & (np.abs(D.U + 1) < 3), REDC, 0)      # 一个捏的小人，围着红布条
    D.vase(5.6, [(7.6, 1.6), (10, 3)], TEAL, 6); D.ball(5.6, 10, 2.2, 1.2, 1, SALT, 8)      # 碗里一撮盐
    D.box(-7.4, 7.6, -5.6, 11.6, 1.4, WHITEC, 6); D.ball(-6.5, 13, .9, 1.6, .8, GOLDC, 8, 2.5)
    D.sheet_(-14.6, -11.4, 21, 11, REDC, 11, 2, 2); D.tuft(13, 7, 5, GR, seed=4); D.tuft(-14, 5, 4, seed=1)
@item('刺梨')
def _(D):
    P = ((0, 8, 7, 8.6, 0), (-9, 19, 6.6, 8, -.35), (6, 20, 6, 8.2, .3), (-15, 30, 5, 6, -.5), (-4, 32, 6, 7, .1), (12, 31, 5.4, 6.6, .45), (2, 42, 4.4, 5.4, .2), (15, 14, 4.6, 5.6, .7))
    for i, (x, h, rx, rh, a) in enumerate(P):
        u, v = (D.U - x) * math.cos(a) - (D.H - h) * math.sin(a), (D.U - x) * math.sin(a) + (D.H - h) * math.cos(a); q = (u / rx) ** 2 + (v / rh) ** 2; z = 3 + (i * 5 % 4); D.put(z + 3 * np.sqrt(np.clip(1 - q, 0, 1)), q < 1, LEAF.new(L=.60 - .02 * (i % 3)), 0); D.stain((q < .97) & (q > .8) & (u - v > 0), None, -.6)
        for du, dv in ((-.4, .3), (.3, .45), (-.1, -.2), (.42, -.2)): xx, hh = x + du * rx * 1.1, h + dv * rh; D.dot(xx, hh, .7, WHITEC, .4)
    for x, h, m in ((-18, 36, REDC), (-13.4, 37, REDC), (-6, 39.4, PLUM.new(C=.09, h=10)), (10.4, 38, REDC), (14.6, 37.4, GOLDC), (1, 48, GOLDC), (4.6, 47, REDC)): D.ball(x, h, 1.9, 2.5, 2, m, 7)
    D.ball(-6, 1.6, 5, 2.4, 2, STONEL, 5, seed=2, rough=.2); D.ball(8, 1.2, 3.6, 2, 2, STONE, 5, seed=4, rough=.2); D.tuft(12, 6, 4, seed=3)
@item('小孩插的风车')
def _(D):
    D.ball(0, 0, 9, 6, 4, MUDL, 2, seed=3, rough=.16); [D.ball(x, h, 1.7, 1.4, 1.4, m, 5) for x, h, m in ((-6, 2, TERRA), (-2.6, 3.4, TEAL), (2, 4, LIME), (5.6, 2.2, TERRA))]
    D.r(0, 3, 1.6, 33, 2, BAMB, 3, wob=.3); [D.stain((np.abs(D.H - h) < .7) & (np.abs(D.U - 1) < 2), None, -1.2) for h in (12, 21)]
    x, h = 1.6, 34
    for i, m in enumerate((REDC, LIME, TEAL, GOLDC)):
        a = math.radians(i * 90 + 20); c, s_ = math.cos(a), math.sin(a); f = lambda u, v: (x + u * c - v * s_, h + u * s_ + v * c); D.p([f(0, 0), f(13, -1), f(12, 6.6), f(5, 6)], 5 + (i % 2), m, .2); D.p([f(0, 0), f(13, -1), f(8, 2)], 5.6 + (i % 2), m, -1.)
    D.ball(x, h, 1.9, 1.9, 1.6, WORN, 9); D.line([(1.4, 27), (5, 24), (4, 19)], 1.2, REDC, 5)
