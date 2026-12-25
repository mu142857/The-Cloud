"""猫娘星球的居民（作者 12-25：「女性是巨大身躯，全身毛毛，类似于半兽人的造型，呆呆的，
然后男性 npc 则是传统猫娘造型」）。都是成年人，衣服穿好。

女性：七十多格高，用形状堆出来再打光；脸只有几格，隔得很开的两个点就是「呆」。
男性：三十出头格高，小到每一格都算数，所以用字母一格一格写。
"""
from catkit import *

ORG = ramp((.36, .07, 22), (.46, .10, 38), (.56, .125, 50), (.66, .135, 60), (.76, .125, 70), (.85, .10, 80))
GRY = ramp((.33, .03, 290), (.42, .035, 280), (.52, .036, 270), (.62, .032, 262), (.72, .028, 255), (.81, .022, 250))
WHT = ramp((.55, .04, 330), (.67, .04, 20), (.78, .04, 60), (.87, .035, 80), (.93, .03, 90), (.97, .018, 95))
PNK = ramp((.48, .10, 8), (.60, .12, 16), (.71, .115, 24), (.81, .085, 34))
SLT = ramp((.24, .03, 270), (.31, .035, 258), (.40, .04, 245), (.52, .04, 232))
CY = ramp((.42, .07, 232), (.55, .09, 218), (.69, .11, 203), (.82, .105, 193), (.92, .065, 188))
INK = oklch(.22, .035, 320)


def tufts(m, cx, cy, n=38, out=2.2, seed=0):
    """给一块形状的边上长一圈毛尖。"""
    r = np.random.default_rng(seed)
    d = ndi.distance_transform_edt(~m)
    ang = np.arctan2(YY - cy, XX - cx)
    ph = r.uniform(0, 1)
    u = (ang / (2 * math.pi) + ph) * n
    amp = r.uniform(.15, 1., n + 2)[(np.floor(u).astype(int)) % n]
    saw = u % 1
    saw = np.where(saw < .7, saw / .7, (1 - saw) / .3)          # 毛尖朝一边倒
    return m | ((d > 0) & (d <= out * saw * amp + .25))


def ticks(c, m, R, seed, n, lv=1, down=True):
    """毛的纹理：零星几撇，比底色暗一档。"""
    r = np.random.default_rng(seed)
    ys, xs = np.nonzero(shrink(m, 2))
    if not len(ys):
        return
    for k in r.choice(len(ys), min(n, len(ys)), replace=False):
        x, y = xs[k], ys[k]
        t = rect(x, y, x, y + 1) | rect(x + 1, y + 1, x + 1, y + 2)
        c.shade(t & m, .87)


def collar(c, pts, light_x, light_y):
    band = curve(pts, 3)
    c.put(band, SLT, 1.5 + edge(band, 0, -1) * 1.5)
    c.flat(rect(light_x, light_y, light_x + 2, light_y + 1), CY[3]); c.flat(rect(light_x, light_y, light_x, light_y), CY[4])
    c.glow(light_x + 1, light_y + .5, (4,), CY[4], (.22,))


def scouter(c, x0, y0, w, h, ear_x, big=True):
    """半透明的单片目镜：一小片青色玻璃，一根支架搭到耳朵边。"""
    g = rect(x0, y0, x0 + w - 1, y0 + h - 1)
    c.lit(g, CY[3], .52)
    c.lit(rect(x0, y0, x0 + w - 1, y0), CY[4], .7); c.lit(rect(x0, y0, x0, y0 + h - 1), CY[4], .5)
    if big:
        c.flat(rect(x0 + w - 3, y0 + h - 2, x0 + w - 2, y0 + h - 2), CY[4])
    arm = line([(x0 + (w if ear_x > x0 else -1), y0 + h // 2), (ear_x, y0 + h // 2 - 1)], 1)
    c.put(arm, SLT, 2)
    c.put(rect(ear_x - 1, y0 + h // 2 - 3, ear_x + 1, y0 + h // 2 + 1), SLT, 1 + (YY < y0 + h // 2 - 1) * 1.5)


def female(c, cx, fy, FUR, seed=0, apron=True, devices=True, bow=None):
    """站着的女性。cx 身体中线，fy 脚底。高约 78。"""
    X = lambda v: cx + v
    Y = lambda v: fy + v
    # 尾巴：从背后甩到右边
    tail = curve([(X(18), Y(-14)), (X(38), Y(-8)), (X(47), Y(-20)), (X(44), Y(-36))], 9)
    tail = tufts(tail, X(40), Y(-30), 9, 2.4, seed + 3)
    c.put(tail, FUR, 2.2 + 1.8 * relief(tail, 5) - (YY > Y(-17)) * 1.)
    c.put(tail & (YY < Y(-31)), WHT, 3 + 1.4 * relief(tail, 5))
    # 腿
    for sx in (-1, 1):
        leg = rrect(X(sx * 12 - 9), Y(-18), X(sx * 12 + 9), Y(0), 6)
        foot = ell(X(sx * 13 - 11), Y(-7), X(sx * 13 + 11), Y(1))
        leg = (leg | foot) & (YY <= fy)
        c.put(leg, FUR, 1.8 + 1.6 * relief(leg, 6) + (sx < 0) * .5)
        c.put(foot & (YY > Y(-3)), WHT, 2.4 + (sx < 0) * .8)
        for tx in (-5, 0, 5):
            c.put(rect(X(sx * 13 + tx), Y(-2), X(sx * 13 + tx), Y(-1)), WHT, 1)
    # 身子：没有脖子，头直接坐在肩膀上
    body = blob([(X(0), Y(-74)), (X(-11), Y(-72)), (X(-17), Y(-63)), (X(-19), Y(-54)), (X(-30), Y(-48)), (X(-32), Y(-32)),
                 (X(-25), Y(-13)), (X(0), Y(-9)), (X(25), Y(-13)), (X(32), Y(-32)), (X(30), Y(-48)), (X(19), Y(-54)), (X(17), Y(-63)), (X(11), Y(-72))])
    ears = poly([(X(-18), Y(-66)), (X(-16), Y(-81)), (X(-6), Y(-72))]) | poly([(X(18), Y(-66)), (X(16), Y(-81)), (X(6), Y(-72))])
    cheeks = poly([(X(-18), Y(-57)), (X(-25), Y(-53)), (X(-19), Y(-51))]) | poly([(X(18), Y(-57)), (X(25), Y(-53)), (X(19), Y(-51))])
    body = tufts(body | ears | cheeks, X(0), Y(-40), 30, 2.6, seed)
    lv = 2.6 + 2.5 * relief(body, 13) + .7 * (patches(13, seed + 20) > .45)
    c.put(body, FUR, lv)
    # 花纹：头顶和肩上几道深色
    st = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in ((-4, -73, -3, -66), (0, -74, 0, -67), (4, -73, 3, -66), (-27, -40, -21, -39), (-28, -34, -22, -33), (27, -40, 21, -39), (28, -34, 22, -33)):
        st |= line([(X(x0), Y(y0)), (X(x1), Y(y1))], 2)
    c.put(st & body, FUR, lv - 1.6)
    for sx in (-1, 1):
        inner = poly([(X(sx * 16), Y(-69)), (X(sx * 15), Y(-77)), (X(sx * 10), Y(-71))])
        c.put(inner, PNK, 2 + (sx < 0) * 1.)
    # 白肚皮、白嘴套
    belly = ell(X(-17), Y(-50), X(17), Y(-12)) & body
    c.put(belly, WHT, 3.2 + 1.8 * relief(belly, 9))
    ticks(c, body & ~belly, FUR, seed + 9, 26)
    muz = ell(X(-9), Y(-61), X(9), Y(-51))
    c.put(muz, WHT, 4 + (YY < Y(-57)) * 1.)
    # 脸：两个点隔得很开，一个小鼻子，嘴是一条短线
    for sx in (-1, 1):
        c.flat(rect(X(sx * 12 - 1), Y(-63), X(sx * 12), Y(-62)), INK)
        c.flat(rect(X(sx * 12 - 1), Y(-63), X(sx * 12 - 1), Y(-63)), oklch(.9, .02, 90))
    c.put(rect(X(-1), Y(-59), X(1), Y(-58)), PNK, 1); c.put(rect(X(0), Y(-57), X(0), Y(-57)), PNK, 0)
    c.flat(rect(X(-3), Y(-55), X(-1), Y(-55)) | rect(X(1), Y(-55), X(3), Y(-55)) | rect(X(0), Y(-56), X(0), Y(-56)), INK)
    for sx in (-1, 1):                                       # 胡子
        c.put(line([(X(sx * 9), Y(-57)), (X(sx * 16), Y(-58))], 1) | line([(X(sx * 9), Y(-55)), (X(sx * 16), Y(-54))], 1), WHT, 5)
    # 围裙：比她小两号，绷在肚子上
    if apron:
        ap = poly([(X(-12), Y(-44)), (X(12), Y(-44)), (X(15), Y(-18)), (X(-15), Y(-18))])
        c.put(ap, CY, 2.2 + 1.4 * relief(ap, 8) - (YY > Y(-21)) * 1.)
        c.put(rect(X(-15), Y(-18), X(15), Y(-17)), WHT, 4)
        for sx in (-1, 1):
            c.put(line([(X(sx * 11), Y(-44)), (X(sx * 15), Y(-52))], 2), CY, 2 + (sx < 0) * 1.)
        pk = rrect(X(-6), Y(-33), X(6), Y(-24), 2)
        c.put(pk, CY, 1); c.put(shrink(pk, 1), CY, 2.4)
        c.put(rect(X(-2), Y(-29), X(1), Y(-27)) | rect(X(-3), Y(-31), X(-3), Y(-31)) | rect(X(-1), Y(-32), X(-1), Y(-32)) | rect(X(1), Y(-32), X(1), Y(-32)) | rect(X(3), Y(-31), X(3), Y(-31)), WHT, 4)
    # 胳膊：长，垂到膝盖，手是一大团
    for sx in (-1, 1):
        arm = curve([(X(sx * 27), Y(-46)), (X(sx * 33), Y(-34)), (X(sx * 34), Y(-22)), (X(sx * 32), Y(-14))], 13)
        paw = ell(X(sx * 32 - 8), Y(-21), X(sx * 32 + 8), Y(-6))
        am = tufts(arm | paw, X(sx * 32), Y(-28), 9, 2.2, seed + 11 + sx)
        c.put(am, FUR, 2.5 + 2.1 * relief(am, 6) + (sx < 0) * .6)
        c.put(paw & (YY > Y(-13)), WHT, 3 + (sx < 0) * .8 + 1. * relief(paw, 4))
        c.shade(grow(am, 1) & ~am & body & (XX * sx < X(sx * 32) * sx) & (YY > Y(-44)), .80)
    if devices:
        collar(c, [(X(-19), Y(-50)), (X(-8), Y(-47)), (X(8), Y(-47)), (X(19), Y(-50))], X(-1), Y(-47))
        scouter(c, X(7), Y(-68), 10, 9, X(19))
        c.flat(rect(X(11), Y(-63), X(12), Y(-62)), INK)       # 隔着镜片还看得见眼睛
    if bow is not None:
        bx, by = X(-15), Y(-74)
        c.put(poly([(bx - 5, by - 3), (bx, by), (bx - 5, by + 3)]) | poly([(bx + 5, by - 3), (bx, by), (bx + 5, by + 3)]), bow, 2 + (XX < bx) * 1.)
        c.put(rect(bx - 1, by - 1, bx, by), bow, 1)
    # 脚下的影子
    c.shade(ell(X(-30), Y(-1), X(34), Y(4)) & (YY >= fy) & ~body, .84)


def female_in_box(c, opening, FUR, seed=0):
    """纸箱屋里那位：不戴设备，把自己整个塞进比她小的箱子里，舒服得眯着眼。"""
    ys, xs = np.nonzero(opening)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    cx = (x0 + x1) // 2 - 2
    X = lambda v: cx + v
    Y = lambda v: y1 + v
    body = blob([(X(-36), Y(4)), (X(-37), Y(-26)), (X(-28), Y(-46)), (X(-14), Y(-60)), (X(8), Y(-62)), (X(26), Y(-52)), (X(36), Y(-30)), (X(37), Y(4))])
    ears = poly([(X(-22), Y(-52)), (X(-21), Y(-66)), (X(-10), Y(-60))]) | poly([(X(14), Y(-60)), (X(22), Y(-67)), (X(25), Y(-53))])
    body = (body | ears) & opening
    lv = 2.4 + 2.2 * relief(grow(body, 3), 14) + .7 * (patches(13, seed + 20) > .45)
    c.put(body, FUR, lv)
    c.shade(body & ((YY < y0 + 5) | (XX < x0 + 4)), .78)           # 箱口的厚度压在她身上的影子
    ticks(c, body, FUR, seed + 1, 30)
    for sx in (-1, 1):
        inner = poly([(X(sx * 18 - 2), Y(-55)), (X(sx * 19 - 1), Y(-63)), (X(sx * 13 - 2), Y(-59))]) & opening
        c.put(inner, PNK, 1.5)
    hx, hy = X(-2), Y(-40)
    muz = ell(hx - 10, hy - 2, hx + 10, hy + 9) & opening
    c.put(muz, WHT, 3.6 + (YY < hy + 3) * 1.)
    for sx in (-1, 1):                                       # 眯着的眼：两道小弧
        c.flat(rect(hx + sx * 13 - 2, hy - 4, hx + sx * 13 + 1, hy - 4) | rect(hx + sx * 13 - 3, hy - 3, hx + sx * 13 - 3, hy - 3) | rect(hx + sx * 13 + 2, hy - 3, hx + sx * 13 + 2, hy - 3), INK)
    c.put(rect(hx - 1, hy, hx + 1, hy + 1), PNK, 1)
    c.flat(rect(hx - 3, hy + 4, hx - 1, hy + 4) | rect(hx + 1, hy + 4, hx + 3, hy + 4) | rect(hx, hy + 3, hx, hy + 3), INK)
    for sx in (-1, 1):
        c.put((line([(hx + sx * 10, hy + 2), (hx + sx * 18, hy + 1)], 1) | line([(hx + sx * 10, hy + 4), (hx + sx * 18, hy + 6)], 1)) & opening, WHT, 5)
    # 肚子上的白毛被箱底挤出一道褶
    belly = ell(X(-22), Y(-24), X(20), Y(10)) & body
    c.put(belly, WHT, 2.8 + 1.6 * relief(belly, 8))
    c.shade(curve([(X(-24), Y(-12)), (X(-8), Y(-8)), (X(10), Y(-9)), (X(24), Y(-14))], 1) & body, .82)
    # 两只爪子搭在箱口外面
    for px in (X(-20), X(14)):
        paw = rrect(px - 8, y1 - 5, px + 8, y1 + 5, 4)
        c.put(paw, WHT, 3.2 + 1.5 * relief(paw, 4))
        for tx in (-3, 2):
            c.put(rect(px + tx, y1 + 2, px + tx, y1 + 4), WHT, 1)
        c.shade(rect(px - 7, y1 + 6, px + 8, y1 + 6), .84)


# ---------------------------------------------------------------- 男性：传统猫娘造型，字母一格一格写
BOY_A = [                                                     # 送货单专员：齐肩发、水手领工作裙、长袜。抬头看人
    "..H..........H....",
    ".HPH........HPH...",
    ".HPHhhhhhhhhHPH...",
    ".HHhhhhhhhhhhHH...",
    ".HhhhhhhhhhhhhH...",
    ".HhhhHhhhhHhhhH...",
    ".HhHHSHhhHSHHhH...",
    ".HHSSSSSSSSSSHH...",
    ".HHSEESSSSEESHH...",
    ".dHSeeSSSSeeSHd...",
    ".dHSSSSSSSSSSHd...",
    ".dHHSSSmmSSSHHd...",
    ".dH.HSSSSSSH.Hd...",
    ".dH..KKKKKK..Hd...",
    "..d.WWNNNNWW.d....",
    "...NWWWNNWWWN.....",
    "..NNNWWRRWWNNN....",
    "..NN.NNRRNN.NN....",
    "..SS.NNNNNN.SS....",
    ".....NNNNNN.......",
    "....NNNNNNNN......",
    "...NNNNNNNNNN.....",
    "...NnNNNNNNnN.....",
    "..nnnnnnnnnnnn....",
    "....SS....SS......",
    "....WW....WW......",
    "....WW....WW......",
    "....Ww....Ww......",
    "....WW....WW......",
    "....BB....BB......",
    "...BBB....BBB.....",
]
BOY_B = [                                                     # 不戴设备的：乱一点的短发、大一号的卫衣、短裙
    "..H..........H....",
    ".HPH........HPH...",
    ".HPHhhhHhhhhHPH...",
    ".HHhhhhhhhhhhHH...",
    ".HhhhhhhhhhhhhHH..",
    ".HhhHhhhHhhhhhH...",
    ".HhHHSHhHHSHhHH...",
    ".HHSSSSSSSSSSH....",
    "..HSEESSSSEESH....",
    "..HSeeSSSSeeSH....",
    "..HSSSSSSSSSSH....",
    "...HSSSmmSSSH.....",
    "....HSSSSSSH......",
    "....OOSSSSOO......",
    "...OOOOOOOOOO.....",
    "..OOOOOOOOOOOO....",
    "..OOoOOOOOOoOO....",
    "..OOoOOOOOOoOO....",
    "..OOoOppppOoOO....",
    "..OOoOppppOoOO....",
    "..SS.OOOOOO.SS....",
    "....oooooooo......",
    "...NNNNNNNNNN.....",
    "..nNNnNNNNnNNn....",
    "....SS....SS......",
    "....SS....SS......",
    "....SS....SS......",
    "....Ss....Ss......",
    "....WW....WW......",
    "....BB....BB......",
    "...BBB....BBB.....",
]
LOAF = [                                                      # 趴在平台上打盹的
    "..H.....H.........",
    ".HPH...HPH........",
    ".HHhhhhhHH........",
    ".HhhhhhhhH.NNNNN..",
    ".HSSSSSShHNNNNNNN.",
    ".HSeSSeSSHNNNNNNNN",
    ".HSSSSSSSHNNNNNNNN",
    "..WWWSSWWWNNNNNNNn",
    "..SS....SSnnnnnnn.",
]


def stamp(c, rows, pal, x, y, flip=False, clip=None):
    G_ = np.array([list(r.ljust(max(map(len, rows)), '.')) for r in rows])
    if flip:
        G_ = G_[:, ::-1]
    h, w = G_.shape
    out = np.zeros((H, W), bool)
    for ch, rgb in pal.items():
        m = np.zeros((H, W), bool)
        m[y:y + h, x:x + w] = G_ == ch
        if clip is not None:
            m &= clip
        c.flat(m, rgb); out |= m
    return out


def pal(hair, dress, trim, skin=((.62, .06, 38), (.80, .05, 55), (.88, .04, 62))):
    hd, hm, hl = hair
    return {'H': oklch(*hm), 'h': oklch(*hl), 'd': oklch(*hd), 'P': oklch(.76, .09, 15),
            'S': oklch(*skin[2]), 's': oklch(*skin[1]), 'm': oklch(.66, .11, 20), 'E': INK, 'e': oklch(*trim),
            'K': tuple(SLT[1]), 'W': oklch(.95, .02, 90), 'w': oklch(.84, .03, 300), 'R': oklch(.66, .13, 22),
            'N': oklch(*dress[1]), 'n': oklch(*dress[0]), 'O': oklch(*dress[1]), 'o': oklch(*dress[0]), 'p': oklch(*dress[2]),
            'B': oklch(.30, .04, 300)}


def boy(c, rows, x, fy, P, flip=False, devices=True, tail_to=1, hair=None):
    h = len(rows)
    y = fy - h + 1
    # 尾巴画在身后
    hx = x + (9 if not flip else 8)
    t = curve([(hx, fy - 9), (hx + tail_to * 8, fy - 8), (hx + tail_to * 12, fy - 14), (hx + tail_to * 10, fy - 20)], 2)
    c.flat(t, P['H']); c.flat(t & (YY < fy - 17), P['h'])
    stamp(c, rows, P, x, y, flip)
    c.shade(rect(x + 2, fy + 1, x + 13, fy + 1), .84)
    if devices:
        ex = x + (9 if not flip else 3)                       # 画面右边那只眼
        g = rect(ex, y + 7, ex + 3, y + 10)
        c.lit(g, CY[3], .5); c.lit(rect(ex, y + 7, ex + 3, y + 7), CY[4], .7)
        c.flat(rect(ex + 4, y + 8, ex + 4, y + 9) if not flip else rect(ex - 1, y + 8, ex - 1, y + 9), tuple(SLT[1]))
        c.flat(rect(x + 7, y + 13, x + 8, y + 13), CY[4])     # 项圈上的小灯


def street_cast(c, G, door, opening):
    # 平台上趴着一个
    P3 = pal(((.40, .05, 300), (.55, .06, 310), (.70, .05, 320)), ((.40, .06, 250), (.52, .07, 245), (.8, .05, 90)), (.6, .1, 150))
    stamp(c, LOAF, P3, 70, 176 - len(LOAF) + 1)
    t = curve([(88, 176), (93, 182), (91, 190), (94, 196)], 2); c.flat(t, P3['H'])
    # 门口：一大一小
    female(c, 222, G + 3, ORG, 1, bow=PNK)
    P1 = pal(((.42, .06, 300), (.60, .08, 305), (.78, .07, 312)), ((.28, .05, 262), (.38, .07, 258), (.8, .05, 90)), (.62, .12, 195))
    boy(c, BOY_A, 266, G - 4, P1, flip=True, tail_to=1)
    # 他手里的发货单夹板
    cb = rect(266, G - 20, 270, G - 13)
    c.put(cb, WHT, 5); c.put(rect(266, G - 20, 270, G - 20), SLT, 2); c.put(rect(267, G - 17, 269, G - 17) | rect(267, G - 15, 268, G - 15), SLT, 3)
    # 纸箱屋
    female_in_box(c, opening, GRY, 4)
    P2 = pal(((.36, .05, 190), (.50, .07, 185), (.66, .07, 180)), ((.50, .10, 14), (.64, .12, 20), (.78, .08, 40)), (.5, .08, 60))
    boy(c, BOY_B, 334, G + 6, P2, devices=False, tail_to=-1)
