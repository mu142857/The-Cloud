"""陶瓦镇色块图的画法：颜色、木头和瓦、台阶、梯子、窗、小物件。huaishu_build.py（槐树下）和 taowa_build.py（其余几块）一起用。
全是纯正面，没有侧墙；只有全透明 / 不透明两种像素。"""
import math, random
from PIL import Image, ImageDraw

R = random.Random


def lch(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l, m, s = (L + .3963377774 * a + .2158037573 * b) ** 3, (L - .1055613458 * a - .0638541728 * b) ** 3, (L - .0894841775 * a - 1.291485548 * b) ** 3
    f = lambda v: round(255 * min(1, max(0, 12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)))
    return (f(4.0767416621 * l - 3.3077115913 * m + .2309699292 * s), f(-1.2684380046 * l + 2.6097574011 * m - .3413193965 * s),
            f(-.0041960863 * l - .7034186147 * m + 1.707614701 * s), 255)


def sh(m, k):
    return lch(m[0] + k, m[1], m[2] + (8 if k > 0 else -10 if k < 0 else 0))


NONE = (0, 0, 0, 0)


WOOD, WOOD_D, WOOD_L = lch(.56, .05, 54), lch(.46, .05, 48), lch(.68, .055, 62)


WALL = dict(tu=(.74, .055, 62), hui=(.86, .028, 78), zhuan=(.62, .075, 42), mu=(.60, .05, 58), shi=(.78, .022, 80))


TILE = dict(red=(.56, .105, 38), dark=(.47, .075, 30), ochre=(.66, .09, 66), rose=(.62, .085, 28))


class Pic:
    """一张图，坐标用区域坐标；(ox, oy) = 左上角。盒子一律 [x0, x1)。out = 存在哪；keep 里的名字已经是正式图，不盖。"""
    out, keep = None, set()

    def __init__(s, ox, oy, w, h):
        s.o = (round(ox), round(oy))
        s.im = Image.new("RGBA", (round(w), round(h)))
        s.d = ImageDraw.Draw(s.im)

    def box(s, x0, y0, x1, y1, c):
        if x1 - x0 >= 1 and y1 - y0 >= 1:
            s.d.rectangle([round(x0) - s.o[0], round(y0) - s.o[1], round(x1) - 1 - s.o[0], round(y1) - 1 - s.o[1]], fill=c)

    def poly(s, pts, c):
        s.d.polygon([(round(x) - s.o[0], round(y) - s.o[1]) for x, y in pts], fill=c)

    def save(s, name):
        assert set(s.im.getchannel("A").tobytes()) <= {0, 255}, name
        if name in s.keep:
            return
        p = s.out / (name + ".png")
        p.parent.mkdir(parents=True, exist_ok=True)
        s.im.save(p)


def stairs(p, a, b, n, base, c):
    """正面看的台阶：一级一条，下面填实到 base。"""
    for i in range(n):
        x0, x1 = a[0] + (b[0] - a[0]) * i / n, a[0] + (b[0] - a[0]) * (i + 1) / n
        y = a[1] + (b[1] - a[1]) * (i + .5) / n
        p.box(x0, y, x1, base, lch(c[0] - .10, c[1], c[2] - 14))
        p.box(x0, y, x1, y + 3, lch(c[0] + .10, c[1], c[2] + 6))


def ladder(p, x, y0, y1, c=(.52, .055, 50)):
    for a in (x - 5, x + 4):
        p.box(a, y0, a + 2, y1, lch(*c))
    for y in range(round(y0) + 4, round(y1), 8):
        p.box(x - 5, y, x + 6, y + 2, lch(c[0] + .10, c[1], c[2] + 8))


def window(p, x, y, w=20, h=16):
    p.box(x - 2, y - 2, x + w + 2, y + h + 2, lch(.84, .03, 75))
    p.box(x, y, x + w, y + h, lch(.36, .035, 40))
    p.box(x + w / 2, y, x + w / 2 + 1, y + h, lch(.70, .04, 66))


JAR = [(.50, .075, 38), (.58, .085, 48), (.42, .05, 30), (.66, .06, 68)]


def draw_prop(k, w, h, s):
    p = Pic(0, 0, w, h)
    r = R(s)
    if k in ("jar", "wheel"):
        L, C, a = JAR[s % 4]
        y0 = 0
        if k == "wheel":
            p.box(w * .35, h * .5, w * .65, h, WOOD_D)
            p.box(0, h * .5, w, h * .5 + 4, WOOD_L)
            p.box(2, h - 4, w - 2, h, WOOD)
            h = h * .5
        j = lambda l, x0, x1, c: p.poly([(w * (.22 + .56 * l), y0 + 2), (w * (.22 + .56 * x0), y0 + 2), (w * x0, h * .42), (w * (.2 + .6 * x0), h - 1), (w * (.2 + .6 * l), h - 1), (w * l, h * .42)], c)
        p.poly([(w * .22, 2), (w * .78, 2), (w - 1, h * .42), (w * .8, h - 1), (w * .2, h - 1), (0, h * .42)], lch(L, C, a))
        j(.05, .32, 0, lch(L + .11, C, a + 10))
        j(.74, .99, 0, lch(L - .07, C, a - 8))
        p.box(w * .16, 0, w * .84, 3, lch(L + .06, C, a + 6))
    elif k == "tiles":
        T = TILE["red" if s % 2 else "rose"]
        y = h
        while y > 0:
            for a in range(0, w, 9):
                c = r.choice([0, 0, -.03, .03])
                p.box(a, max(0, y - 5), min(w, a + 9), y, sh(T, c))
                p.box(a, max(0, y - 5), a + 2, y, sh(T, .09))
                p.box(a, y - 1, min(w, a + 9), y, sh(T, -.12))
            y -= 5
    elif k in ("table", "box", "wood"):
        if k == "table":
            p.box(0, 0, w, 4, WOOD_L)
            p.box(3, 4, w - 3, h * .45, WOOD)
            for a in (3, w - 7):
                p.box(a, 4, a + 4, h, WOOD_D)
            p.box(3, h * .75, w - 3, h * .75 + 3, WOOD)
        elif k == "box":
            p.box(0, 0, w, h, WOOD)
            p.box(0, 0, w, 4, WOOD_L)
            p.box(w - 4, 4, w, h, WOOD_D)
            p.box(3, h * .5, w - 6, h * .5 + 2, WOOD_D)
        else:
            for y in range(h, 0, -5):
                for a in range(0, w, 7):
                    p.box(a, max(0, y - 5), min(w, a + 7), y, r.choice([WOOD, WOOD_D, WOOD_L]))
                    p.box(a, y - 1, min(w, a + 7), y, lch(.38, .04, 42))
    elif k == "basket":
        p.poly([(0, 0), (w - 1, 0), (w * .86, h - 1), (w * .14, h - 1)], lch(.62, .06, 66))
        p.poly([(0, 0), (w * .3, 0), (w * .34, h - 1), (w * .14, h - 1)], lch(.73, .06, 74))
        for y in range(6, h, 6):
            p.box(w * .12, y, w * .88, y + 1, lch(.52, .05, 56))
        p.box(0, 0, w, 3, lch(.52, .05, 56))
    elif k == "tub":
        p.poly([(0, 2), (w - 1, 2), (w * .9, h - 1), (w * .1, h - 1)], WOOD)
        p.box(0, 2, w, 5, WOOD_D)
        p.box(2, 0, w - 2, 3, lch(.86, .02, 200))
        p.box(w * .08, h * .6, w * .92, h * .6 + 2, WOOD_D)
    elif k == "sack":
        n = max(1, round(h / 16))
        for q in range(n):
            y0, y1 = h * q / n, h * (q + 1) / n
            p.poly([(1, y1 - 1), (0, y0 + 6), (4, y0), (w - 5, y0), (w - 1, y0 + 6), (w - 2, y1 - 1)], lch(.82 - .03 * (q % 2), .045, 78))
            p.box(2, y1 - 2, w - 2, y1, lch(.70, .045, 70))
    elif k == "mud":
        p.poly([(0, h - 1), (w * .12, h * .45), (w * .4, 0), (w * .66, h * .1), (w * .9, h * .5), (w - 1, h - 1)], lch(.52, .055, 36))
        p.poly([(w * .12, h * .5), (w * .4, 0), (w * .52, h * .06), (w * .34, h * .55)], lch(.62, .05, 44))
    elif k == "clay":
        n = max(1, round(h / 15))
        for q in range(n):
            y0, y1 = h * q / n, h * (q + 1) / n
            p.box(0, y0, w, y1, lch(.55 + .012 * (n - q), .055, 40))
            p.box(0, y0, w, y0 + 2, lch(.66, .05, 52))
            p.box(w - 5, y0 + 2, w, y1, lch(.49, .05, 34))
    elif k == "rack":
        for a in (0, w - 3):
            p.box(a, 0, a + 3, h, WOOD)
        rows = max(2, h // 16)
        for q in range(rows):
            y = h - 6 - q * (h - 6) / rows
            p.box(0, y, w, y + 3, WOOD_L)
            for a in range(6, w - 12, 13):
                hh = min(10, (h - 6) / rows - 4)
                p.box(a, y - hh, a + 9, y, lch(*JAR[r.randint(0, 1)]))
                p.box(a, y - hh, a + 3, y, lch(.66, .07, 52))
    elif k == "melon":
        p.d.ellipse([0, 0, w - 1, h - 1], fill=lch(.55, .08, 130))
        for a in range(3, w - 2, 5):
            p.d.line([(a, h * .2), (a, h * .8)], fill=lch(.44, .07, 135))
        p.d.line([(w * .3, 1), (w * .55, 1)], fill=lch(.70, .08, 125))
    else:
        raise SystemExit(f"没写怎么画 {k}")
    return p
