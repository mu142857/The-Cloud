"""摊主空着的那只手（画面左边）：由 steal_portrait_art.py 调用，输出 art/steal/portrait_arm.png。

作者 12-23：「我需要他的身体，特别是那个右手会做一些比划和动作，还是固定的几个帧就可以，但是要有细节，可以有一点夸张，但不能看起来劣质」。
一帧 = 一整条胳膊（肩头 → 胳膊肘 → 袖口 → 手），每帧单独摆骨头、单独画，不是把一张图转来转去（像素一转就碎）。
手指是一节一节的圆柱：每个像素按圆柱的朝向算明暗，再落到有限的几级颜色上，所以每帧的光都从右上来。
"""
import math
from PIL import Image, ImageChops
from steal_portrait_art import COAT, COOL, HAIR, Cv, sleeve, spline

SK = [(66, 38, 46), (96, 54, 54), (126, 76, 66), (156, 98, 78), (190, 130, 96), (214, 158, 114), (236, 190, 142)]
NAIL = [(206, 152, 128), (240, 204, 172)]
CT = [(14, 23, 31), COAT[0], COAT[1], COAT[2], COAT[3], COAT[4], (112, 140, 94)]
AW, AH = 300, 160            # 比立绘高 8 像素：呼吸时整条往上抬，底下不露缝
LIGHT = (0.52, -0.62, 0.588)


def blob(c, tubes, ramp, flat=1.0, edge=True, rim=None, lo=1, clip=None, gain=1.55):
    """一组圆柱连成一块：重叠的地方取离眼睛近的那根。tubes = [(点列, 半径列, 抬高)]。返回蒙版。
    flat < 1：压扁（手掌、布），明暗没那么圆。edge：背光那侧的边压一级最暗的，手指之间才分得开。"""
    segs = []
    for pts, rs, z in tubes:
        for i in range(len(pts) - 1):
            segs.append((pts[i], pts[i + 1], rs[i], rs[i + 1], z))
    xs = [q[0] + s * max(g[2], g[3]) for g in segs for q in g[:2] for s in (-1, 1)]
    ys = [q[1] + s * max(g[2], g[3]) for g in segs for q in g[:2] for s in (-1, 1)]
    hit = {}
    for y in range(max(0, int(min(ys)) - 1), min(c.im.height, int(max(ys)) + 2)):
        for x in range(max(0, int(min(xs)) - 1), min(c.im.width, int(max(xs)) + 2)):
            best = None
            for (ax, ay), (bx, by), ra, rb, z in segs:
                vx, vy = bx - ax, by - ay
                t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / ((vx * vx + vy * vy) or 1.0)))
                r = ra + (rb - ra) * t
                dx, dy = x - ax - vx * t, y - ay - vy * t
                d2 = dx * dx + dy * dy
                if d2 <= r * r:
                    h = math.sqrt(r * r - d2) + z
                    if best is None or h > best[0]:
                        best = (h, dx / r * flat, dy / r * flat)
            if best and (clip is None or clip.getpixel((x, y))):
                hit[(x, y)] = best
    m = Image.new("L", c.im.size, 0)
    n = len(ramp) - 1
    for (x, y), (_, nx, ny) in hit.items():
        m.putpixel((x, y), 255)
        d = nx * LIGHT[0] + ny * LIGHT[1] + math.sqrt(max(0.0, 1 - nx * nx - ny * ny)) * LIGHT[2]
        k = lo + int(max(0.0, min(0.999, (d + 0.28) / 1.27)) ** gain * (n - lo + 1))
        out = [(ox, oy) for ox, oy in ((-1, 0), (0, 1), (1, 0), (0, -1)) if (x + ox, y + oy) not in hit]
        col = ramp[k]
        if edge and out and nx * LIGHT[0] + ny * LIGHT[1] < 0.12 * flat:
            col = ramp[max(0, lo - 1)]
        if rim and (-1, 0) in out and nx < -0.3:
            col = rim
        c.im.putpixel((x, y), tuple(col) + (255,))
    return m


class Hand:
    """手的本地坐标：手腕在 (0,0)，手指朝上（-y）。view = palm（掌心朝我们，大拇指在右）/ back（手背朝我们，大拇指在左）。"""
    BASE = [(7.6, -19.5, 19, 3.1), (2.6, -21, 21.5, 3.2), (-2.6, -20.3, 19.5, 3.1), (-7.6, -18, 15, 2.7)]       # 食指 → 小指：根、长、粗

    def __init__(self, c, at, deg, view="palm", k=1.12, mirror=False):
        self.c, self.at, self.k = c, at, k
        self.a = math.radians(deg)
        self.sx = (1 if view == "palm" else -1) * (-1 if mirror else 1)          # mirror：另一只手
        self.view = view

    def w(self, p):
        x, y = p[0] * self.sx * self.k, p[1] * self.k
        return (self.at[0] + x * math.cos(self.a) - y * math.sin(self.a), self.at[1] + x * math.sin(self.a) + y * math.cos(self.a))

    def palm(self, wrist=(0, 3)):
        k = self.k
        t = [([(-5.6, -3), (-7.2, -17)], [5.4, 4.2], 0), ([(-2, -2), (-2.4, -19)], [5.6, 4.4], 0.3), ([(3, -2), (2.6, -20)], [5.6, 4.4], 0.3),
             ([(5.6, -4), (7.4, -18)], [5.2, 4.3], 0), ([wrist, (0, -3)], [6.2, 6.6], 0)]
        m = blob(self.c, [([self.w(q) for q in p], [r * k for r in rs], z) for p, rs, z in t], SK, 0.62)
        if self.view == "palm":
            blob(self.c, [([self.w((6.5, -4)), self.w((9.2, -11))], [5 * k, 4 * k], 0)], SK, 0.7, False, None, 2)           # 大鱼际
            for p in ([(3.4, -1), (2.6, -7), (6, -13), (9.5, -14.5)], [(-9, -12.5), (-3, -12.2), (3, -14.6), (6, -17.5)], [(-8, -8.5), (-2, -9), (3, -11.5)]):
                self.c.line([self.w(q) for q in p], SK[2], m)
        else:
            for x in (5, 0, -5):                                  # 手背的筋
                self.c.line([self.w((x, -16)), self.w((x * 0.75, -9))], SK[5 if x * self.sx > 0 else 4], m)
                self.c.line([self.w((x - 1.6 * self.sx, -16)), self.w((x * 0.75 - 1.4 * self.sx, -10))], SK[3], m)
        return m

    def finger(self, i, spread=0.0, bend=0.0, ln=1.0, side=0.0):
        """伸直的手指。spread 往外张的角度；side 指尖往一边弯；ln < 1 是朝里外弯时看着变短。"""
        x, y, l, r = self.BASE[i]
        a = math.radians(spread)
        pts, rs = [(x * 0.97, y + 4)], [r]
        px, py = x, y
        for j, (f, rr) in enumerate(((0.42, 0.98), (0.32, 0.9), (0.26, 0.74))):
            a2 = a + math.radians(side) * j
            pts.append((px, py)) if j == 0 else None
            if j == 0:
                rs.append(r)
            px += math.sin(a2) * l * f * ln
            py -= math.cos(a2) * l * f * ln
            pts.append((px, py))
            rs.append(r * rr)
        W = [self.w(p) for p in pts]
        m = blob(self.c, [(W, [q * self.k for q in rs], 0)], SK)
        for j in (2, 3) if self.view == "palm" else (2,):         # 指节的横纹
            q0, q1 = W[j - 1], W[j]
            d = math.hypot(q1[0] - q0[0], q1[1] - q0[1]) or 1
            nx, ny = -(q1[1] - q0[1]) / d, (q1[0] - q0[0]) / d
            h = r * self.k * 0.7
            self.c.line([(q1[0] - nx * h, q1[1] - ny * h), (q1[0] + nx * h, q1[1] + ny * h)], SK[3] if ln > 0.7 else SK[2], m)
        if self.view == "back" and ln > 0.55:                     # 指甲
            tx, ty = W[-1]
            ux, uy = (W[-1][0] - W[-2][0]), (W[-1][1] - W[-2][1])
            d = math.hypot(ux, uy) or 1
            ux, uy = ux / d, uy / d
            blob(self.c, [([(tx - ux * 1.2, ty - uy * 1.2), (tx + ux * 0.9, ty + uy * 0.9)], [1.6 * self.k, 1.5 * self.k], 0)], [SK[3], NAIL[0], NAIL[1]], 1, False, None, 1, m)
        return m

    def curled(self, i, dy=0.0):
        """攥着的手指。掌心朝我们：指尖扣在掌心上，看得见指甲；手背朝我们：只剩一个指节。"""
        x, y, l, r = self.BASE[i]
        k = self.k
        if self.view == "palm":
            m = blob(self.c, [([self.w((x, y - 2.5)), self.w((x * 0.93, y + 7 + dy))], [r * 1.12 * k, r * 1.0 * k], 1)], SK)
            self.c.line([self.w((x - r * 0.7, y + 1)), self.w((x + r * 0.7, y + 1))], SK[2], m)
            blob(self.c, [([self.w((x * 0.93, y + 6.2 + dy)), self.w((x * 0.93, y + 7.8 + dy))], [1.5 * k, 1.4 * k], 0)], [SK[3], NAIL[0], NAIL[1]], 1, False, None, 1, m)
        else:
            m = blob(self.c, [([self.w((x, y + 2)), self.w((x, y - 2.6))], [r * 1.05 * k, r * 1.12 * k], 0)], SK)
            self.c.line([self.w((x - r * 0.6, y + 0.4)), self.w((x + r * 0.6, y + 0.4))], SK[3], m)

    def thumb(self, pts, rs=(4.2, 3.6, 2.9, 2.4)):
        W = [self.w(p) for p in pts]
        m = blob(self.c, [(W, [r * self.k for r in rs[:len(pts)]], 1)], SK)
        tx, ty = W[-1]
        ux, uy = tx - W[-2][0], ty - W[-2][1]
        d = math.hypot(ux, uy) or 1
        blob(self.c, [([(tx - ux / d * 1.4, ty - uy / d * 1.4), (tx + ux / d * 0.8, ty + uy / d * 0.8)], [1.7 * self.k, 1.5 * self.k], 0)],
             [SK[3], NAIL[0], NAIL[1]], 1, False, None, 1, m)


# ================================================================ 每一帧：胳膊肘、手腕、手的朝向、手势
S = (91, 125)                 # 肩
POSES = [
    ("rest", None, None, 0),
    ("low", (56, 158), (37, 132), -14),          # 抬起来的半路：手还松着
    ("open", (58, 152), (42, 116), -36),         # 摊手：「来看看」
    ("open2", (57, 154), (38, 124), -56),        # 摊得更开
    ("beck", (58, 152), (47, 108), -6),          # 招手：伸 → 勾 → 握
    ("beck2", (58, 152), (47, 107), 0),
    ("beck3", (58, 153), (48, 109), 8),
    ("point", (58, 152), (46, 106), -4),         # 竖一根指头
    ("point2", (58, 152), (48, 107), 12),
    ("two", (58, 152), (45, 106), -8),           # 比二：「买一送一」
    ("two2", (58, 150), (44, 100), -2),
    ("ear", (50, 146), (85, 103), 24),           # 手拢着耳朵听
    ("ear2", (51, 145), (88, 101), 28),
    ("chin", (70, 156), (127, 133), 60),         # 捋胡子：捏住 → 往下捋
    ("chin2", (70, 158), (130, 141), 64),
    ("flick", (57, 154), (44, 116), -70),        # 甩手：「算了」
]


def limb(c, e, w):
    """肩头 → 胳膊肘 → 袖口。"""
    ux, uy = w[0] - e[0], w[1] - e[1]
    d = math.hypot(ux, uy)
    ux, uy = ux / d, uy / d
    cuff = (w[0] - ux * 5, w[1] - uy * 5)
    m = blob(c, [([(98, 122), S, e], [15, 17, 14.5], 0), ([e, cuff], [14.5, 9.5], 2)], CT, 0.92, True, COOL, 1)
    # 胳膊肘弯着挤出来的褶：从肘窝往外兜
    ix, iy = (S[0] + w[0]) / 2 - e[0], (S[1] + w[1]) / 2 - e[1]
    q = math.hypot(ix, iy) or 1
    ix, iy = ix / q, iy / q
    for s0, l, k, hl in ((2, 20, 1, 4), (-4, 15, 1, 4)):
        a = (e[0] + ix * s0 + ux * 7, e[1] + iy * s0 + uy * 7)
        b = (e[0] + ix * (s0 - l * 0.55) + ux * 12, e[1] + iy * (s0 - l * 0.55) + uy * 12)
        mid = ((a[0] + b[0]) / 2 + ux * 3, (a[1] + b[1]) / 2 + uy * 3)
        c.fold([(p[0] + 1.5, p[1] + 1.5) for p in (a, mid, b)], 1.8, CT[hl], m)
        c.fold([a, mid, b], 3, CT[k], m)
    # 上臂：从袖窿拉出来的两道
    for o, k in ((0, 1), (9, 2)):
        a, b = (101 - o * 0.4, 133 - o), ((S[0] + e[0]) / 2 + 2, (S[1] + e[1]) / 2 + 5 - o)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 3)
        c.fold([(p[0], p[1] + 2.4) for p in (a, mid, b)], 1.8, CT[4], m)
        c.fold([a, mid, b], 3, CT[k], m)
    c.weave(m, CT, 31, 130)
    seam = [(108, 107), (107, 118), (104, 130), (103, 139)]
    c.line(seam, CT[1], m, 2)
    cl = spline(seam, False)
    for i in range(3, len(cl) - 1, 5):
        c.px([(cl[i][0] - 3, cl[i][1]), (cl[i][0] - 3, cl[i][1] + 1)], COAT[4])
    return cuff, (ux, uy)


def cuff(c, at, u):
    """翻起来的袖口：比袖子粗一圈，里子颜色浅。"""
    nx, ny = -u[1], u[0]
    a, b = (at[0] - u[0] * 3, at[1] - u[1] * 3), (at[0] + u[0] * 3, at[1] + u[1] * 3)
    m = Image.new("L", c.im.size, 0)
    for j in (-6.6, -3.3, 0, 3.3, 6.6):                           # 一排短圆柱拼成一圈
        p = [(q[0] + nx * j, q[1] + ny * j) for q in (a, b)]
        z = 4 - abs(j) * 0.35
        m = ImageChops.lighter(m, blob(c, [(p, [4.4, 4.6], z)], CT, 0.5, False, None, 3))
    c.rim(m, CT[1], 1, -1)
    c.rim(m, CT[1], -u[0] > 0 and -1 or 1, 0)
    for j in (-7, -4, -1, 2, 5, 8):
        c.px([(at[0] + nx * j + u[0] * 4, at[1] + ny * j + u[1] * 4)], CT[6])
    bx, by = at[0] + nx * 5 * (1 if nx > 0 else -1), at[1] + ny * 5 * (1 if nx > 0 else -1)
    c.px([(bx, by), (bx + 1, by), (bx, by + 1)], (232, 196, 118))
    c.px([(bx + 1, by + 1)], (150, 110, 56))


def basket_hand(c, raised=()):
    """搂篮子的手：手背朝我们，四指往左扣着篮身，大拇指搭在篮沿上。raised 里的手指抬起来（敲篮子）。"""
    dy, c.dy = c.dy, 0                                            # 手自己带着抬高的量，不让 Cv 再加一遍
    h = Hand(c, (225, 143 + dy), -92, "back", 1.04, True)
    for f, sp in ((3, -9), (2, -4), (1, 1), (0, 5)):
        up = f in raised
        h.finger(f, sp + (9 if up else 0), 0, 0.86 if up else 0.94, 3 if up else -7)
    h.palm()
    for f in range(4):
        x, y = Hand.BASE[f][:2]
        c.px([h.w((x + 1, y + 3)), h.w((x + 1, y + 4))], SK[6 if f < 2 else 5])
        c.px([h.w((x - 1, y + 4)), h.w((x - 1, y + 5)), h.w((x, y + 6))], SK[3])
    h.thumb([(8, -6), (13.5, -12), (17.5, -18), (20, -25)])
    cuff(c, (232, 143.5 + dy), (-1, 0.03))
    c.dy = dy


def pose(i):
    name, e, w, deg = POSES[i]
    c = Cv(AW, AH)
    if name == "rest":
        coat = c.mask([(56, 170), (62, 140), (77, 121), (100, 109), (110, 108), (109, 122), (105, 140), (108, 170)])
        sleeve(c, coat, 0)
        c.rim(coat, (46, 74, 88), 1, 1)
        hi = ImageChops.multiply(coat, c.mask([(72, 100), (106, 96), (104, 112), (84, 122), (72, 131)], False))
        c.fill(ImageChops.multiply(ImageChops.subtract(coat, ImageChops.offset(coat, 1, 1)), hi), COOL)
        return c.im
    at, u = limb(c, e, w)
    view = "back" if name.startswith(("beck", "chin", "low", "flick")) else "palm"
    h = Hand(c, w, deg, view)
    if name in ("open", "open2"):
        g = 6 if name == "open2" else 0
        h.palm()
        for f, sp in ((3, -24 - g), (2, -9 - g / 2), (1, 3), (0, 15 + g)):
            h.finger(f, sp, 0, 1.0 if f else 0.97, 4)
        h.thumb([(8, -7), (14.5, -12), (19, -18), (22.5, -23 + g / 3)])
    elif name.startswith("beck"):
        l = {"beck": 1.0, "beck2": 0.62, "beck3": 0.0}[name]
        h.thumb([(7, -7), (13, -13), (15, -20), (15 - 3 * (1 - l), -26 + 3 * (1 - l))])
        for f, sp in ((0, 5), (1, 1), (2, -4), (3, -10)):
            h.finger(f, sp, 0, l) if l else h.curled(f)
        h.palm()
        for f in range(4):                                        # 掌指关节
            x, y = Hand.BASE[f][:2]
            c.px([h.w((x, y + 3)), h.w((x + 1, y + 3))], SK[6 if f < 2 else 5])
            c.px([h.w((x - 1, y + 5)), h.w((x, y + 5)), h.w((x + 1, y + 5))], SK[3])
    elif name.startswith(("point", "two")):
        n = 1 if name.startswith("point") else 2
        h.palm()
        for f in (3, 2, 1, 0):
            if f < n:
                h.finger(f, (13 if f == 0 else -7) if n == 2 else 1)
            else:
                h.curled(f, 0.6 * (f == 1))
        h.thumb([(8.5, -6), (9, -11), (4, -13.5), (-1.5 if n == 1 else -4, -13.8)])
    elif name.startswith("ear"):
        h.palm()
        for f, sp in ((3, -5), (2, -1), (1, 2), (0, 6)):
            h.finger(f, sp, 0, 0.94, 11)
        h.thumb([(8, -6), (13.5, -11), (15.5, -17), (15, -23)])
    elif name.startswith("chin"):
        l = 0.8 if name == "chin" else 0.66
        h.palm()
        for f, sp in ((3, -2), (2, 2), (1, 6), (0, 11)):
            h.finger(f, sp * -1, 0, l, 9)
        h.thumb([(7, -8), (12, -15), (13, -24), (10 if name == "chin" else 8, -31)])
    elif name == "low":
        h.thumb([(7, -7), (12, -12), (13, -19), (11, -25)])
        for f, sp in ((0, 2), (1, 0), (2, -3), (3, -7)):
            h.finger(f, sp, 0, 0.72, -8)
        h.palm()
    else:
        h.thumb([(7, -7), (13, -11), (17, -16), (19, -22)])
        for f, sp in ((0, 10), (1, 2), (2, -6), (3, -15)):
            h.finger(f, sp, 0, 0.96, -14)
        h.palm()
    cuff(c, at, u)
    return c.im


def sheet():
    im = Image.new("RGBA", (AW * len(POSES), AH))
    for i in range(len(POSES)):
        im.paste(pose(i), (AW * i, 0))
    return im
