"""摊主空着的那只手（画面左边）：由 steal_portrait_art.py 调用，输出 art/steal/portrait_arm.png。

作者 12-23：「我需要他的身体，特别是那个右手会做一些比划和动作，还是固定的几个帧就可以，但是要有细节，可以有一点夸张，但不能看起来劣质」。
一帧 = 一整条胳膊（肩头 → 胳膊肘 → 袖口 → 手），每帧单独摆骨头、单独画，不是把一张图转来转去（像素一转就碎）。
胳膊是圆柱，按朝向算明暗，光都从右上来。手不这么画（作者 12-23：「阴影太多了，手变成好看的样子，不要是木偶人的感觉」）：
整只手一块平的肤色，亮面、暗面各只有一条边；手指是一整根带弧度的，不画指节、筋、掌纹；手指挨着手指的地方只有一道浅线。
"""
import math
from PIL import Image, ImageChops
from steal_portrait_art import COAT, COOL, HAIR, Cv, sleeve, spline

SHADE, BASE, LITE = (164, 105, 82), (197, 137, 101), (222, 168, 122)      # 手只用这三个颜色
SEAM = (150, 94, 76)                                                     # 手指之间的浅线：比暗面只深一点，不是黑线
NAIL = (232, 190, 156)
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
    # 食指 → 小指：根 x、根 y、长、根粗、尖粗。指根排成一道弧，中指最长，小指明显短一截
    BASE = [(7.0, -18.5, 18, 3.7, 2.7), (2.2, -20, 20, 3.7, 2.7), (-2.7, -19, 18.5, 3.6, 2.6), (-7.2, -16, 14.5, 3.2, 2.3)]

    def __init__(self, c, at, deg, view="palm", k=1.06, mirror=False):
        self.c, self.at, self.k = c, at, k
        self.a = math.radians(deg)
        self.sx = (1 if view == "palm" else -1) * (-1 if mirror else 1)          # mirror：另一只手
        self.view = view
        self.on = Image.new("L", c.im.size, 0)                   # 已经画了手的地方

    def w(self, p):
        x, y = p[0] * self.sx * self.k, p[1] * self.k
        return (self.at[0] + x * math.cos(self.a) - y * math.sin(self.a), self.at[1] + x * math.sin(self.a) + y * math.cos(self.a))

    def soft(self, tubes, root=0.0, lite=0.56, dark=-0.36, seam=True):
        """平涂的一块。tubes = [(点列, 半径列)]；root：开头这一段不勾边，和手掌长在一起。"""
        im, on = self.c.im, self.on
        segs = []
        for pts, rs in tubes:
            P = spline(pts, False, 6) if len(pts) > 2 else pts
            m = len(P) - 1
            for i in range(m):
                def rad(t):
                    q = t * (len(rs) - 1)
                    j = min(int(q), len(rs) - 2)
                    return (rs[j] + (rs[j + 1] - rs[j]) * (q - j)) * self.k
                segs.append((self.w(P[i]), self.w(P[i + 1]), rad(i / m), rad((i + 1) / m), i / m, 1 / m))
        R = max(max(g[2], g[3]) for g in segs) + 1
        xs, ys = [q[0] for g in segs for q in g[:2]], [q[1] for g in segs for q in g[:2]]
        hit = {}
        for y in range(max(0, int(min(ys) - R)), min(im.height, int(max(ys) + R) + 1)):
            for x in range(max(0, int(min(xs) - R)), min(im.width, int(max(xs) + R) + 1)):
                best = None
                for (ax, ay), (bx, by), ra, rb, t0, dt in segs:
                    vx, vy = bx - ax, by - ay
                    t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / ((vx * vx + vy * vy) or 1.0)))
                    rr = ra + (rb - ra) * t
                    dx, dy = x - ax - vx * t, y - ay - vy * t
                    q = math.hypot(dx, dy) / rr
                    if q <= 1 and (best is None or q < best[0]):
                        best = (q, dx / rr, dy / rr, t0 + dt * t)
                if best:
                    hit[(x, y)] = best
        put = {}
        for (x, y), (_, nx, ny, t) in hit.items():
            v = nx * LIGHT[0] + ny * LIGHT[1]
            col = LITE if v > lite else (SHADE if v < dark else BASE)
            if t < root:
                col = BASE
            elif seam:
                for ox, oy in ((-1, 0), (0, 1), (1, 0), (0, -1)):
                    if (x + ox, y + oy) not in hit and 0 <= x + ox < im.width and 0 <= y + oy < im.height and on.getpixel((x + ox, y + oy)):
                        col = SEAM if v < 0.1 else SHADE           # 压在别的手指上：留一道浅线，迎光那边更浅
            put[(x, y)] = col
        for q, col in put.items():
            im.putpixel(q, tuple(col) + (255,))
            on.putpixel(q, 255)

    def palm(self):
        """手掌：上宽下窄的一整块，虎口那边鼓一点。"""
        self.soft([([(-3.2, 2), (-5.6, -7), (-6.4, -15)], [4.6, 5.2, 4.3]), ([(0, 2), (0, -8), (0, -17)], [5.2, 6.4, 5]),
                   ([(3, 1), (5, -8), (6.2, -16)], [4.6, 5.4, 4.4])], 0, 0.66, -0.4, False)
        n = 5                                                     # 袖口在手腕上压出来的一点影子
        self.c.line([self.w((x, -2.2)) for x in (-n, n)], SHADE, self.on)

    def heel(self):
        """掌心朝我们时大拇指根的肉：只用一道弧提一下。"""
        on = self.on
        self.c.line([self.w(p) for p in ((1.2, -2), (1.4, -7), (4.2, -11.5), (8, -12.5))], SHADE, on)

    def finger(self, i, spread=0.0, curve=0.0, ln=1.0):
        """一整根手指：spread 往外张的角度；curve 从根到尖慢慢弯过去的角度（一条弧，不是一节一节折）。"""
        x, y, l, r0, r1 = self.BASE[i]
        a = math.radians(spread)
        pts = [(x * 0.9, y + 6), (x, y)]
        px, py = x, y
        for j in range(4):
            a2 = a + math.radians(curve) * (j + 0.5) / 4
            px += math.sin(a2) * l * ln / 4
            py -= math.cos(a2) * l * ln / 4
            pts.append((px, py))
        self.soft([(pts, [r0, r0, r0 * 0.96, r0 * 0.97, (r0 + r1) / 2, r1])], 0.3)
        self.nail(pts[-1], pts[-2], r1)

    def nail(self, tip, prev, r1):
        if self.view != "back":
            return
        (tx, ty), (bx, by) = self.w(tip), self.w(prev)
        d = math.hypot(tx - bx, ty - by) or 1
        ux, uy = (tx - bx) / d, (ty - by) / d
        for t in (0.2, 1.2):                                      # 指甲：两三个浅像素，不描边
            self.c.px([(tx + ux * t, ty + uy * t), (tx + ux * t + uy * 0.9, ty + uy * t - ux * 0.9)], NAIL)

    def curled(self, i, dy=0.0):
        """收起来的手指：掌心朝我们时是扣在掌心上的一个圆指肚，手背朝我们时是一个圆指节。"""
        x, y, l, r0, r1 = self.BASE[i]
        if self.view == "palm":
            self.soft([([(x, y - 2.2), (x * 0.96, y + 5.5 + dy)], [r0 * 1.02, r0 * 0.94])])
        else:
            self.soft([([(x, y + 4), (x, y - 2)], [r0 * 1.02, r0 * 1.02])], 0.45)

    def thumb(self, pts, rs=(4.6, 4.2, 3.6, 2.7), root=0.3):
        self.soft([(pts, rs)], root)
        self.nail(pts[-1], pts[-2], rs[-1])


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
    h = Hand(c, (228, 143 + dy), -90, "back", 1.04, True)
    for f, sp in ((3, -5), (2, -2), (1, 0), (0, 3)):
        up = f in raised
        h.finger(f, sp + (8 if up else 0), 4 if up else -12, 0.86 if up else 0.92)
    h.palm()
    h.thumb([(5, -5), (10.5, -10), (14.5, -16), (17.5, -23)])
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
    if name in ("open", "open2"):                                 # 摊手：中指无名指挨着，食指小指松松地张开
        g = 5 if name == "open2" else 0
        for f, sp, cv in ((3, -20 - g, -14), (2, -5, -10), (1, 1, -8), (0, 13 + g, -6)):
            h.finger(f, sp, cv, 0.98)
        h.palm()
        h.thumb([(5, -5), (11, -9), (15.5, -14), (18.5, -20.5)])
        h.heel()
    elif name.startswith("beck"):                                 # 招手：四指并着一起往回勾
        l = {"beck": 1.0, "beck2": 0.58, "beck3": 0.0}[name]
        h.thumb([(5, -5), (10.5, -9), (13, -14.5), (12.5 - 3 * (1 - l), -20.5 + 2 * (1 - l))])
        for f, sp in ((3, -9), (2, -3), (1, 1), (0, 5)):
            if l:
                h.finger(f, sp, 5, l)
        h.palm()
        if not l:
            for f in (3, 2, 1, 0):
                h.curled(f)
    elif name.startswith(("point", "two")):
        n = 1 if name.startswith("point") else 2
        for f in range(n):
            h.finger(f, (12 if f == 0 else -5) if n == 2 else 2, (3 if f == 0 else -4), 1.04)
        h.palm()
        for f in (3, 2, 1, 0):
            if f >= n:
                h.curled(f)
        h.thumb([(6, -4), (8.5, -8.5), (4.5, -11.5), (-1 if n == 1 else -3, -11.5)], (4.4, 4, 3.5, 2.8))
    elif name.startswith("ear"):                                  # 拢耳朵：四指并拢，往里兜成一个弧
        for f, sp in ((3, -4), (2, -1), (1, 1), (0, 4)):
            h.finger(f, sp, 26, 0.96)
        h.palm()
        h.thumb([(5, -5), (10.5, -8.5), (13.5, -13), (14, -19)])
        h.heel()
    elif name.startswith("chin"):                                 # 捋胡子：四指并着托在胡子前面，大拇指在上
        for f, sp in ((3, 2), (2, 0), (1, -1), (0, -2)):
            h.finger(f, sp, 22, 0.84 if name == "chin" else 0.7)
        h.palm()
        h.thumb([(5, -6), (10, -11), (11.5, -17), (9.5 if name == "chin" else 7.5, -23.5)])
    elif name == "low":
        h.thumb([(5, -5), (10, -9), (12, -14), (11, -20)])
        for f, sp in ((3, -6), (2, -2), (1, 1), (0, 4)):
            h.finger(f, sp, 16, 0.8)
        h.palm()
    else:                                                         # 甩手：手腕一松，手指自然往下搭
        h.thumb([(4, -8), (9, -11), (11.5, -15.5), (11.5, -21)])
        for f, sp in ((3, -12), (2, -5), (1, 0), (0, 6)):
            h.finger(f, sp, -24, 0.96)
        h.palm()
    cuff(c, at, u)
    return c.im


def sheet():
    im = Image.new("RGBA", (AW * len(POSES), AH))
    for i in range(len(POSES)):
        im.paste(pose(i), (AW * i, 0))
    return im
