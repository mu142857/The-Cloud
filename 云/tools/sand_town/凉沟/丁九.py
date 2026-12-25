"""丁9：盆码头。镜头左上角在凉沟坐标 (2280,2059)。屏幕 x = 沟 x - 2280，屏幕 y = 沟 y - 2059。
左边是沟底的凉绿，右边敞开，外头直接用镇上那几层背景（天、远山、沙尘、远坡），所以一定是同一颗星球。"""
from 叶 import *; import 定稿 as D
BG = ROOT / 'art/sand_town/背景/逆光'; SX, SY = 372, 116; SLIT = 104; pic = lambda n: np.array(Image.open(BG / f'{n}.png').convert('RGBA'))
ER = curve(np.arange(CH) - MY + 0., [(-35, 196), (30, 200), (90, 184), (150, 170), (203, 160), (305, 146)]) + (line1(CH, 26, 5) - .5) * 16 + (line1(CH, 6, 6) - .5) * 5      # 沟和外头的分界
CEIL = curve(XX[0], [(-60, -60), (120, -34), (170, -6), (222, 30), (282, 50), (350, 56), (420, 66), (540, 74)]) + (line1(CW, 34, 7) - .5) * 14 + (line1(CW, 7, 8) - .5) * 5      # 头顶崖的下沿
def lightmap():
    a = np.clip(np.exp(-(np.clip(np.abs(XX - SLIT - (line1(CH, 50, 3)[:, None] - .5) * 12) - 6, 0, 999) / 62)**.95) * np.interp(YY, [-35, 110, 305], [.86, .74, .44]), 0, 1); d = np.hypot((XX - SX) * .8, YY - SY); b = np.clip(1.08 - d / 300, 0, 1) * np.where(XX > ER[:, None], 1, np.exp(-(ER[:, None] - XX) / 46)); return a, b
LG, LO = lightmap(); LM = np.maximum(LG * .86, LO)
def soft_(im, k, c, sc):
    """掺空气，再把条纹的反差和彩度压下去。"""
    m = im[..., 3] > 0; q = rgb2lab(im[m][:, :3]); u = q.mean(0); q = u + (q - u) * c; q[:, 1:] *= sc; q = q * (1 - k) + rgb2lab(np.array([[246, 212, 178.]])) * k; o = im.copy(); o[~m] = 0; o[m, :3] = lab2rgb(q); return o
def out():
    """外头：四层镇上的背景，按这一屏摆好。"""
    R_ = []; l = Q('0_外_天', .02, .02); a = pic('天'); p = np.pad(a, ((60, 60), (120, 120), (0, 0)), 'edge'); l.paste(p, SX - 327 - 120, SY - 112 - 60); R_.append(l)
    l = Q('0_外_远山', .08, .06); l.paste(pic('远山'), -30, 103); R_.append(l); l = Q('0_外_沙尘', .22, .12); l.paste(pic('沙尘'), -110, 76); R_.append(l)
    l = Q('0_外_远坡', .42, .25); a = pic('远坡'); hz = lambda im, k, c=.5, sc=.78: soft_(im, k, c, sc)          # c：条纹反差留几成
    l.paste(hz(a[:, 2600:][:, ::-1], .56), 60, 8); l.paste(hz(a[:, 1150:1545], .50), 196, 128); l.paste(hz(a[:, 2490:], .44), 40, 44); l.paste(hz(a[:, 2442:], .30, .5, .80), 70, 60)          # 一座山、三道坡，一道比一道近、清楚。码头底下是山坡，不是水
    b = pic('远鸟')
    for i, (x, y) in enumerate(((226, 104), (238, 98), (247, 107), (262, 118), (436, 96))): l.paste(b[:, (i % 6) * 7:(i % 6) * 7 + 7], x, y)
    R_.append(l); return R_
def edge_line(pts, sd, a=6, b=2.5): return curve(np.arange(CH) - MY + 0., pts) + (line1(CH, 26, sd) - .5) * 2 * a + (line1(CH, 6, sd + 1) - .5) * 2 * b
def l1():
    l = Q('1_亮缝', .177, .25); m = XX < 150; v = LG * .84 + (FB(26, 60, 5) - .5) * .10; l.idx(m, clean(tone(np.clip(v, 0, .999), 18), 1), BACK); return l
def wall(l, m, D_, sd, air, k, v0, lit, th, dark=.18, w=16):
    v = v0 + lit * np.exp(-D_ / w) + (FB(40, 34, sd + 5) - .5) * .26 + (NZ(14, 5, sd + 6) - .5) * .11 - np.clip(YY - 120, 0, 200) / 200 * .10; rock(l, m, v, bands(l, sd + 3, th, 3.), air, k, dark, .9)
def l2():
    l = Q('2_远崖', .30, .35); air = lch(.62, .078, 142); e = edge_line([(-35, 84), (60, 90), (130, 82), (305, 94)], 21); f = edge_line([(-35, 122), (60, 114), (140, 124), (305, 112)], 23); wall(l, (XX < e[:, None]), e[:, None] - XX, 24, air, .84, .36, .28, (5, 13)); wall(l, (XX > f[:, None]) & (XX < 150), XX - f[:, None], 27, air, .84, .36, .28, (5, 13))
    sp = [(26, 92, 58, 6, 34), (62, 98, 148, 4, 16), (110, 152, 92, 6, 44), (112, 134, 176, 3, 12)]
    for x0, x1, yy, h, d in sp: shelf(l, x0 - 8, x1 + 8, yy + 1, x0, .06)
    far_bush(l, sp, [lch(*c) for c in ((.42, .060, 160), (.49, .068, 153), (.56, .076, 145), (.70, .082, 130))], 2.5, 41, SLIT); return l
def l3():
    l = Q('3_中崖', .45, .55); air = lch(.42, .066, 153); e = edge_line([(-35, 30), (50, 56), (110, 34), (170, 60), (305, 74)], 25); wall(l, XX < e[:, None], e[:, None] - XX, 28, air, .80, .26, .28, (5, 13)); y = Ye(43)
    sp = [(-40, 44, 104, 9, 44), (8, 66, 166, 7, 26)]
    for x0, x1, yy, h, d in sp: shelf(l, x0 - 8, x1 + 8, yy + 1, x0, .07, 4)
    far_bush(l, sp, [lch(*c) for c in ((.28, .048, 162), (.35, .058, 155), (.43, .068, 146), (.60, .082, 128))], 3.6, 47, SLIT)
    for x, n in ((22, 90), (38, 120), (52, 74), (66, 104), (132, 70), (144, 96)): y.vine(x, -38, n + 20, (2.8, 4.4), 1.25, 5, bud=0.)
    y.out(l, .22 + .46 * LM, sun=SLIT, rim=.07, stem=(.32, .05, 148), air=air, k=.20); return l
def l4():
    """近崖：沟的最后一道石壁，挡在绿和橙中间。左半边凉，右边那条棱被外头照着。"""
    l = Q('4_近崖', .70, .80); f = edge_line([(-35, 140), (70, 132), (120, 142), (203, 128), (305, 118)], 29); m = (XX > f[:, None]) & (XX < ER[:, None]); wall(l, m, np.clip(ER[:, None] - XX + (NZ(9, 5, 33) - .5) * 9, 0, 99), 31, lch(.33, .050, 140), .50, .17, .52, (4, 11), .18, 9); y = Ye(47); y.warm = warm
    for x0, x1, yy, d in ((136, 186, 84, 40), (132, 172, 136, 30)): shelf(l, x0 - 6, x1 + 4, yy, x0, .07, 4); y.mat(x0, x1, yy, 6, (5, d), (3.2, 5), 5)
    y.out(l, .18 + .62 * LM, sun=SX, rim=.12, stem=(.26, .04, 110)); return l
def halo():
    l = Q('5_光晕', .02, .02, True); d = np.hypot(XX - SX, YY - SY)
    for r, c in ((118, (6, 4, 0)), (84, (9, 7, 2))): m = (d + (NZ(40, 30, 7) - .5) * 12 < r) & (XX > ER[:, None] - 26); l.a[m, :3] += np.array(c, np.uint8); l.a[m, 3] = 255
    return l
W1 = noise(CW, CH, 34, 40, 61)
def warm(x, y, f):
    """越靠外头越黄；锈色只在几小团里有。"""
    p = np.clip((x - 110) / 150, 0, 1); q = W1[np.clip(int(y + MY), 0, CH - 1), np.clip(int(x + MX), 0, CW - 1)]; return 3 if p > .5 and q > .80 else 1 if q < p * .72 else 0 if p > .3 else f
def body():
    """崖身：头顶压下来的崖，和脚底下干瀑布的石头。左边带绿气，往右越来越是外头的红土。"""
    l = Q('6_崖身'); top = YY < CEIL[None]; xs = XX[0]; e = edge_line([(200, 132), (225, 122), (262, 110), (305, 94)], 34, 4, 2); low = (YY >= 203) & (XX < e[:, None]); D_ = np.where(top, CEIL[None] - YY, np.clip(e[:, None] - XX, 0, 99)); b = bands(l, 71, (5, 13), 4.); hot = np.clip((XX - 60) / 200, 0, 1); hot = np.where(low, np.clip((XX - 20) / 200, 0, 1), hot)
    ly = np.array([.02, .10, -.03, .13, .05, .08])[b]; v = .10 + np.where(top, hot * (.07 + ly + .20 * np.exp(-D_ / 24)), 0) + (.10 + .30 * hot) * np.exp(-D_ / (4 + 5 * hot)) + (FB(34, 26, 76) - .5) * .34 + (NZ(12, 4, 77) - .5) * .10; q = hot + (NZ(24, 16, 78) - .5) * .45
    for i, (k, c) in enumerate(((.56, (.25, .042, 158)), (.44, (.25, .040, 130)), (.30, (.25, .038, 90)), (.16, (.24, .040, 50)))): rock(l, (top | low) & (q >= (-9, .18, .42, .68)[i]) & (q < (.18, .42, .68, 9)[i]), v, b, lch(*c), k, .17, .8)
    z = top & (CEIL[None] - YY < 1.2); l.put(z & (XX > 214) & (NZ(7, 9, 79) > .34), lch(.84, .085, 66)); return l
WD = [lch(*c) for c in ((.16, .030, 24), (.22, .042, 32), (.30, .052, 40), (.40, .062, 48), (.54, .078, 56), (.72, .092, 66), (.93, .064, 82))]      # 晒旧的木头，背着光
def bar(l, x0, y0, x1, y1, w, c=2, rim=True):
    """一根木头。横的上沿亮，竖的朝太阳那边亮。"""
    d = np.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / d, (x1 - x0) / d; q = P([(x0 + nx * w / 2, y0 + ny * w / 2), (x1 + nx * w / 2, y1 + ny * w / 2), (x1 - nx * w / 2, y1 - ny * w / 2), (x0 - nx * w / 2, y0 - ny * w / 2)]); l.put(q, WD[c]); l.put(q & (NZ(3, 11, int(x0 * 3 + y0)) > .62), WD[c - 1])
    if rim: s = 1 if (x0 + x1) / 2 < SX else -1; l.put(q & (~shift(q, 0, 1, False) if abs(x1 - x0) > abs(y1 - y0) else ~shift(q, -s, 0, False)), WD[5]); return q
def rig():
    """后排：吊架、滑轮、绞盘、绳子。坐标照 凉沟.json：柱子 2606，横梁挑到 2700，筐 2650，秤砣绳 2686，绞盘 2568。"""
    l = Q('7_后排_菜筐架'); rope = lch(.46, .062, 52); bar(l, 327, 203, 326, 78, 6); bar(l, 328, 130, 362, 91, 4); bar(l, 324, 120, 300, 91, 3); bar(l, 284, 88, 420, 86, 6); l.put(line([(326, 72), (412, 84)]), rope); l.put(line([(326, 72), (288, 86)]), rope); bar(l, 326, 84, 326, 70, 4)
    for x in (292, 370, 401): d = np.hypot(XX - x, YY - 95); l.put(line([(x, 90), (x, 95)], 2), WD[1]); l.put(d < 5, WD[1]); l.put((d < 5) & (d > 3.6), WD[3]); l.put((d < 5) & (d > 3.6) & (YY < 94), WD[5]); l.put(d < 1.2, WD[5])
    for q in ([(288, 95), (288, 184)], [(292, 91), (324, 91)], [(330, 91), (366, 91)], [(406, 95), (406, 330)], [(370, 100), (370, 140)], [(370, 140), (350, 164)], [(370, 140), (390, 164)]): l.put(line(q), rope)
    d = np.hypot(XX - 370, YY - 140); l.put((d < 3) & (d > 1.4), WD[5])
    bar(l, 281, 203, 287, 184, 4, 2); bar(l, 295, 203, 289, 184, 4, 2); d = np.hypot(XX - 288, YY - 186)                      # 绞盘架在两条腿上，刹着
    l.put(d < 11, WD[1]); l.put((d < 11) & (d > 9), WD[3]); l.put((d < 11) & (d > 9.6) & ((XX > 288) | (YY < 179)), WD[5])
    for a in range(6): l.put(line([(288, 186), (288 + 12 * np.cos(a * np.pi / 3 + .3), 186 + 12 * np.sin(a * np.pi / 3 + .3))]) & (d < 13), WD[4])
    l.put(d < 4.5, rope); l.put((d < 4.5) & (YY % 2 == 0), WD[2]); bar(l, 305, 203, 299, 182, 3, 3); return l
def weave(l, m, cx, y0, c):
    """编的筐：竖的篾条一根一根，横的一上一下穿过去；筐是圆的，越靠边篾条越密。"""
    a = np.arcsin(np.clip((XX - cx) / 24, -1, 1)) * 9.5 + 60; col = np.floor(a / 1.35).astype(int); row = np.floor((YY - y0) / 2 + 100).astype(int); u = (row + col) % 2; l.put(m, WD[c]); l.put(m & (u == 1), WD[c - 1]); l.put(m & (u == 0) & ((YY - y0) % 2 < 1), WD[c + 1]); l.put(m & (row % 6 == 0), WD[c - 1])
def basket():
    """菜筐。筐口朝码头那边低下去一截，人从那儿跨进去；口沿是一整圈，跟着弯下去。"""
    l = Q('7_后排_菜筐'); cx, y0, y1 = 370, 165, 207; t = np.clip((YY - y0) / (y1 - y0), 0, 1); w = 22 - 4.5 * t**1.6; u = np.clip((377 - XX) / 24, 0, 1); lip = y0 + 9 * u * u * (3 - 2 * u); m = (YY >= lip) & (YY < y1) & (np.abs(XX - cx) < w) & ~((YY > y1 - 2) & (np.abs(XX - cx) > w - 3)); y = Ye(151); r = y.r; y.warm = lambda *a: r.choice([0, 0, 1, 2])
    back = (YY >= y0 + 1) & (YY < lip) & (XX > cx - 21) & (XX < cx); l.put(back, WD[1]); l.put(back & (YY < y0 + 3), WD[3])                      # 低口里头看得见的后壁
    for i in range(34): x = r.uniform(351, 390); y.leaf(x, 166 + 7 * np.clip((372 - x) / 20, 0, 1) - 8 * (1 - ((x - 371) / 21)**2) * r.rand(), r.uniform(4, 6.4), np.pi + r.normal(0, .7) + (x - 376) * -.03, None, LONG if i % 3 else IVY, r.uniform(-.05, .05))
    y.out(l, np.full_like(XX, .66), sun=384, rim=.18, hi=.86)
    for x, yy, q, c in ((357, 168, 4.4, 1), (367, 163, 4.8, 0), (383, 162, 5, 0), (376, 158, 5, 1)): d = np.hypot(XX - x, YY - yy); C_ = [((.36, .13, 32), (.50, .15, 38), (.78, .11, 60)), ((.60, .11, 78), (.74, .11, 84), (.93, .07, 94))][c]; l.put(d < q, lch(*C_[0])); l.put((d < q) & (YY < yy - 1), lch(*C_[1])); l.put((d < q) & (d > q - 1.3) & (YY < yy - 1.5), lch(*C_[2]))
    weave(l, m, cx, y0, 3); l.put(m & ~shift(m, -1, 0, False) & (XX > cx), WD[6]); l.put(m & ~shift(m, 1, 0, False) & (XX < cx), WD[5]); b = (YY >= lip - 2) & (YY < lip + 2) & (np.abs(XX - cx) < 23.5); l.put(b, WD[4]); l.put(b & (YY < lip - 1), WD[6]); l.put(b & (YY >= lip + 1), WD[1]); l.put(m & (XX > 366) & (XX < 374) & (YY > 204), WD[5]); return l
def deck():
    l = Q('9_脚下'); b = bands(l, 92, (4, 9), 3.); g = (YY >= 202) & (YY < 209 + (line1(CW, 9, 97) - .5)[None] * 6) & (XX < 146); v = .20 + .30 * np.clip((XX - 40) / 100, 0, 1) + (NZ(9, 3, 98) - .5) * .4; rock(l, g, v, b, lch(.30, .050, 146), .52, .17, .8); moss = g & (YY < 204.4 + (line1(CW, 7, 99) - .4)[None] * 6) & (NZ(14, 9, 100) > .26); l.put(moss, GR[2, 2]); l.put(moss & (NZ(4, 2, 101) > .5), GR[0, 3]); t = g & ~shift(g, 0, 1, False); l.put(t, GR[0, 4]); l.put(t & (XX > 60) & (NZ(8, 5, 102) > .4), GR[1, 6])
    for x0, y0, x1, y1 in ((112, 268, 196, 218), (104, 312, 306, 218)): bar(l, x0, y0, x1, y1, 5, 2)          # 从石头里撑出来的斜木
    for x, n in ((166, 40), (268, 20)): bar(l, x, 214, x, 214 + n, 5, 2)
    bar(l, 128, 217, 345, 217, 5, 2, False); d = (YY >= 203) & (YY < 215) & (XX >= 126 - (YY - 203) * .4) & (XX < 344 + (YY - 203) * .1); r = np.random.RandomState(93); x = 116; f = np.clip((XX - 110) / 210, 0, 1)
    top = YY < 211; vx = 250 + (XX - 250) / (1 + (YY - 203) * .006)                          # 板缝朝下稍微张开一点点，不做透视
    while x < 352:
        w = r.randint(8, 14); k = d & (vx >= x) & (vx < x + w); o = r.choice([0, 0, 1]); l.put(k & top, WD[4 if x < 186 or o else 5]); l.put(k & top & (NZ(3, 30, x) > .70), WD[3 if x < 186 else 4]); l.put(k & ~top, WD[2 + (o and x > 200)]); l.put(k & (vx >= x + w - 1), WD[1]); l.put(k & (YY == 211), WD[5 if x > 200 else 3]); l.put(k & (YY >= 214), WD[0]); x += w
    l.put(d & (YY == 203), WD[5]); l.put(d & (YY == 203) & (XX > 226), WD[6]); l.put(d & (YY == 204) & (XX > 262), WD[6])
    def cast(x0, x1, y0, y1, taper): t = np.clip((x1 - XX) / (x1 - x0), 0, 1); s = d & (YY >= y0 + t * 1.0) & (YY < y1 - t * taper + (NZ(7, 60, int(x0)) - .5) * 1.6) & (XX > x0) & (XX < x1); l.put(s, WD[2]); l.put(s & (NZ(9, 3, 94) > .62), WD[1])
    cast(112, 252, 204, 210.5, 4.5); cast(238, 298, 205, 210, 2.5); cast(290, 330, 204, 207, 0)                 # 章鱼、绞盘往左拖的长影子
    for x in (75, 86): bar(l, x, 330, x, 189, 3, 2, False); l.put((XX == x + 1) & (YY > 188) & (YY < 305), WD[4])                                       # 往下的梯子
    for yy in range(194, 330, 8): bar(l, 74, yy, 88, yy, 2, 3, False); l.put((YY == yy - 1) & (XX > 76) & (XX < 86), WD[4])
    return l
def things():
    l = Q('7_后排_零碎'); bar(l, 172, 203, 171, 150, 4); bar(l, 170, 152, 186, 152, 3); d = ((XX - 182) / 4.5)**2 + ((YY - 161) / 5.5)**2; l.put(line([(182, 153), (182, 157)]), WD[1]); l.put(d < 1, lch(.52, .075, 50)); l.put((d < 1) & (XX > 183), lch(.80, .085, 66)); l.put((d < 1) & (YY < 158), WD[2])       # 没点着的陶灯
    m = (YY >= 182) & (YY < 203) & (np.abs(XX - 190) < 13 - np.clip(YY - 192, 0, 99) * .28); y = Ye(152); r = y.r; y.warm = lambda *a: r.choice([0, 1, 2])
    for i in range(22): x = r.uniform(180, 200); y.leaf(x, 183 - 6 * r.rand(), r.uniform(3.6, 5.4), np.pi + r.normal(0, .8), None, LONG, r.uniform(-.05, .05))
    y.out(l, np.full_like(XX, .54), sun=SX, rim=.2, hi=.86); weave(l, m, 190, 182, 2); l.put(m & ~shift(m, -1, 0, False), WD[5]); l.put(m & (YY < 184), WD[4]); l.put(m & (YY < 183), WD[6])
    RP = [lch(*c) for c in ((.33, .050, 42), (.52, .068, 54), (.68, .080, 64), (.92, .070, 80))]
    for i, (w, yy) in enumerate(((17, 201), (16, 198), (15.5, 195), (14, 192), (12, 189))): q = ((XX - 260 - (i % 2)) / w)**2 + ((YY - yy) / 2.3)**2 < 1; l.put(q, RP[1]); l.put(q & (((XX + YY * 2) % 5) < 1.5), RP[0]); l.put(q & ~shift(q, 0, 1, False), RP[2 if i < 4 else 3]); l.put(q & ~shift(q, 0, -1, False), RP[0])
    q = ((XX - 260) / 6)**2 + ((YY - 188) / 1.4)**2 < 1; l.put(q, RP[0])
    return l
def leaves():
    l = Q('8_前排_叶'); LT = .30 + .58 * LM; y = Ye(111); y.warm = warm; y.mass(-20, 118, -36, [(-20, 46), (14, 66), (40, 52), (66, 28), (92, 6), (118, -20)], (6, 9), .95)
    for x, n in ((-8, 100), (6, 132), (20, 156), (32, 118), (46, 86), (60, 60), (80, 78), (92, 52)): y.vine(x, -38, n, (5.4, 8.2), 1.35, 7, bud=.06)
    y.out(l, LT, sun=SX, rim=.10); y = Ye(112); y.warm = warm; r = y.r; x = 122                         # 头顶崖沿上垂下来的一排，被外头照透
    while x < 530: c = np.interp(x, XX[0], CEIL); y.leaf(x, c - r.uniform(-1, 5), r.uniform(4, 6.5), r.normal(0, .6)); x += r.uniform(3, 11)          # 贴着崖沿稀稀拉拉一层
    for x, ns_ in ((134, (60, 86, 48)), (170, (44, 74)), (188, (96, 58, 30)), (216, (34, 20)), (246, (52, 26)), (276, (14, 22)), (312, (18, 10)), (344, (12,)), (396, (10, 16)), (432, (26, 44, 18)), (462, (58, 82, 40, 24)), (496, (34, 60)), (524, (76,))):          # 一挂一挂垂下来，长短不一，挂和挂之间空着
        for i, n in enumerate(ns_): q = x + (i - len(ns_) / 2) * 8 + r.uniform(-2, 2); y.vine(q, np.interp(q, XX[0], CEIL) - 5, n, (4.2, 6.6), 1.2, 4, bud=.3)
    y.out(l, LT + .06, sun=SX, rim=.10); y = Ye(114); y.warm = warm                                     # 几片大叶子
    for x, y0, n, zs in ((206, 14, 58, (12, 10, 9)), (238, 30, 40, (10, 11)), (150, -20, 78, (11, 12, 9)), (446, 62, 34, (10, 9)), (56, -36, 100, (11, 10))):
        p = [(x + 5 * np.sin(t / 19 + x), y0 + t) for t in range(0, n + 1, 3)]; y.stem |= line(p)
        for i, z in enumerate(zs): q = p[max(0, len(p) - 1 - i * 5)]; y.leaf(q[0] + (-1)**(i + x // 9) * z * .75, q[1] + 1, z, -(-1)**(i + x // 9) * .55, (1, 0, 1)[i] if x > 100 else 0, GRAPE, 0.)
    y.out(l, LT + .02, ((0, 1), (1, .88), (2, .64), (3, .48)), sun=SX, rim=.10, sh=.07, soft=0., hi=.79); y = Ye(121)          # 梯子边、石头上长的
    for x0, x1, yy, d in ((-30, 66, 208, 60), (92, 126, 210, 40)): y.mat(x0, x1, yy, 6, (8, d), (4, 6.2), 5.5)
    y.bush(6, 203, 46, 20, (4.4, 7), 1.); y.bush(112, 203, 26, 9, (3, 4.6), .9); y.out(l, LT, sun=SX, rim=.10); return l
def front():
    l = Q('10_前景', 1.25, 1.); y = Ye(131)
    for x, yy, z, a in ((-20, 214, 28, -2.4), (6, 240, 34, -2.7), (44, 262, 30, 3.1), (-24, 262, 34, -2.2), (78, 280, 24, 2.8)): y.leaf(x, yy, z, a, 2, GRAPE, 0.)
    y.out(l, .20 + .05 * LM, ((0, 1), (1, 1), (2, .8), (3, .6)), sun=SX, rim=.20, sh=.05, soft=0.); return l
def octo(): l = Q('章鱼'); l.paste(D.octo_lit(1), 216 - 48, 203 - 60); return l
def screen():
    L = [l1(), l2(), l3(), l4(), halo(), body(), rig(), basket(), things(), leaves(), deck(), octo(), front()]
    for l in L:
        if not l.add and l.n not in ('章鱼', '7_后排_菜筐'): rehue(l, lambda h, L_: np.where((h > 144) & (h < 200), h - 7 * np.clip((h - 144) / 7, 0, 1), h))      # 最冷的绿往回拉一点
    return out() + L
if __name__ == '__main__':
    L = screen(); a = flat_(L); nums('丁9', a); save(a, sys.argv[1] if len(sys.argv) > 1 else '/private/tmp/claude-501/s/787021551016/scratchpad/d9.png', 4)
