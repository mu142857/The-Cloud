"""偷窃小游戏的摊主立绘（作者 12-23：「分辨率高一点的，像素风格立绘……放在游戏屏幕的上面……要有一定的动画，也就是几帧就可以」）。

    python tools/steal_portrait_art.py

输出 art/steal/（画布是 960×540 的密度，steal.gd 里按 0.5 画，一个像素就是一个像素，不缩放、不抗锯齿）：
  portrait_bg.png    944×152  河流夜市的背景（深蓝石屋、棚子、暖灯），颜色照 art/river_city/market
  portrait_body.png  3 帧 × 300×152  身子 + 篮子：呼吸，肩膀抬 0 / 1 / 2 像素
  portrait_head.png  6 帧 × 300×152  头：0 睁眼 1 半闭 2 闭眼 3 往左瞟 4 起疑（挑眉）5 看玩家
人物照 art/characters/vendor（宽边草帽 + 暗红帽带、棕发络腮胡、灰绿外套、灰围裙、一篮子菜），图里朝右。
光：右上一盏暖灯（主光），左边河面的冷光勾一道边。不描黑边，和游戏里的人一样。只用 PIL。
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "art/steal"
W, H = 300, 152

SKIN = [(66, 38, 46), (104, 60, 58), (150, 94, 76), (190, 130, 96), (224, 170, 122)]
HAIR = [(30, 22, 30), (50, 35, 38), (76, 52, 46), (108, 76, 58), (142, 104, 72)]
HAT = [(54, 44, 50), (88, 72, 62), (126, 106, 78), (166, 142, 96), (206, 182, 124)]
BAND = [(56, 26, 36), (92, 40, 46), (128, 58, 54)]
COAT = [(18, 30, 38), (28, 46, 48), (42, 66, 58), (60, 88, 70), (90, 116, 82)]
APR = [(58, 60, 72), (88, 88, 94), (126, 122, 116), (162, 154, 138), (192, 184, 160)]
BASK = [(44, 30, 32), (78, 52, 42), (116, 82, 54), (158, 118, 72), (196, 156, 96)]
GREEN = [(26, 48, 44), (42, 76, 54), (72, 110, 64), (116, 148, 80)]
COOL = (74, 116, 136)


def spline(pts, closed=True, n=10):
    """Catmull-Rom 过点曲线 → 折线。"""
    out = []
    m = len(pts)
    for i in range(m if closed else m - 1):
        g = (lambda k: pts[k % m]) if closed else (lambda k: pts[max(0, min(m - 1, k))])
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t
                                    + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


class Cv:
    def __init__(self, w=W, h=H, dx=0, dy=0):
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.dx, self.dy = dx, dy

    def _p(self, pts):
        return [(round(x + self.dx), round(y + self.dy)) for x, y in pts]

    def mask(self, pts, smooth=True):
        m = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(m).polygon(self._p(spline(pts) if smooth else pts), fill=255)
        return m

    def fill(self, m, c):
        self.im.paste(tuple(c) + (255,), (0, 0), m)

    def shape(self, pts, c, clip=None, smooth=True):
        m = self.mask(pts, smooth)
        if clip is not None:
            m = ImageChops.multiply(m, clip)
        self.fill(m, c)
        return m

    def line(self, pts, c, clip=None, w=1, smooth=True):
        m = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(m).line(self._p(spline(pts, False) if smooth and len(pts) > 2 else pts), fill=255, width=w)
        if clip is not None:
            m = ImageChops.multiply(m, clip)
        self.fill(m, c)

    def px(self, pts, c):
        for x, y in pts:
            x, y = round(x + self.dx), round(y + self.dy)
            if 0 <= x < self.im.width and 0 <= y < self.im.height:
                self.im.putpixel((x, y), tuple(c) + (255,))

    def rim(self, m, c, ox, oy):
        """沿 (ox, oy) 那一侧的边勾一像素光。"""
        self.fill(ImageChops.subtract(m, ImageChops.offset(m, ox, oy)), c)


# ================================================================ 身子
def body(up: int) -> Image.Image:
    c = Cv(dy=0)
    s = -up
    # 外套大形
    coat = c.shape([(58, 160), (64, 138), (78, 121 + s), (104, 109 + s), (134, 102 + s), (166, 102 + s), (196, 108 + s),
                    (220, 118 + s), (234, 134), (240, 160)], COAT[2])
    c.shape([(50, 165), (56, 128 + s), (84, 112 + s), (98, 116 + s), (90, 136), (92, 165)], COAT[1], coat)     # 背光那条袖子
    c.shape([(50, 165), (56, 128 + s), (74, 118 + s), (72, 138), (74, 165)], COAT[0], coat)
    c.shape([(186, 106 + s), (214, 112 + s), (238, 134), (244, 165), (222, 165), (212, 134), (196, 118 + s)], COAT[3], coat)
    c.shape([(202, 108 + s), (222, 118 + s), (236, 138), (228, 138), (216, 122 + s)], COAT[4], coat)
    # 围裙 + 背带
    ap = c.shape([(116, 165), (120, 132 + s), (128, 126 + s), (184, 126 + s), (192, 132 + s), (198, 165)], APR[2], coat)
    c.shape([(116, 165), (120, 130 + s), (138, 127 + s), (134, 144), (138, 165)], APR[1], ap)
    c.shape([(174, 126 + s), (194, 126 + s), (200, 165), (184, 165), (180, 144)], APR[3], ap)
    c.line([(121, 130 + s), (156, 129 + s), (190, 130 + s)], APR[3], ap)
    for x in range(124, 190, 4):
        c.px([(x, 133 + s), (x + 1, 133 + s)], APR[0] if x < 160 else APR[1])
    c.shape([(118, 106 + s), (127, 104 + s), (133, 128 + s), (124, 129 + s)], APR[1], coat, False)
    c.shape([(184, 104 + s), (192, 107 + s), (189, 129 + s), (180, 128 + s)], APR[3], coat, False)
    for bx, by in [(128, 124), (184, 124)]:                      # 黄铜扣
        c.shape([(bx - 2, by - 2 + s), (bx + 2, by - 2 + s), (bx + 2, by + 2 + s), (bx - 2, by + 2 + s)], (150, 110, 56), None, False)
        c.px([(bx - 1, by - 1 + s), (bx, by - 1 + s)], (232, 196, 118))
    # 褶子
    for pts, k in [([(84, 118 + s), (90, 130), (88, 152)], 0), ([(100, 114 + s), (108, 128), (106, 152)], 0),
                   ([(206, 118 + s), (210, 132), (206, 152)], 1), ([(218, 124 + s), (224, 138), (222, 152)], 2)]:
        c.line(pts, COAT[k], coat, 2)
    for pts in [[(94, 116 + s), (99, 130), (98, 150)], [(212, 116 + s), (217, 130), (215, 150)]]:
        c.line(pts, COAT[3], coat)
    c.line([(150, 138), (146, 146), (148, 154)], APR[1], ap, 2)
    c.line([(168, 134 + s), (171, 146), (168, 154)], APR[1], ap)
    c.line([(170, 134 + s), (173, 146), (170, 154)], APR[4], ap)
    # 领子
    c.shape([(118, 100 + s), (134, 98 + s), (152, 122 + s), (138, 126 + s), (116, 114 + s)], COAT[1])
    c.shape([(188, 98 + s), (198, 106 + s), (190, 120 + s), (170, 126 + s), (160, 120 + s)], COAT[3])
    c.line([(118, 113 + s), (138, 125 + s), (151, 122 + s)], COAT[2])
    c.line([(196, 107 + s), (189, 119 + s), (171, 125 + s)], COAT[4])
    c.shape([(134, 100 + s), (188, 98 + s), (166, 124 + s), (152, 124 + s)], BAND[0], None, False)       # 里面的旧衬衣
    c.shape([(160, 100 + s), (186, 100 + s), (166, 122 + s), (160, 122 + s)], BAND[1], None, False)
    c.rim(coat, COOL, 1, 1)
    basket(c)
    return c.im


def basket(c: Cv) -> None:
    # 菜（先画，篮子盖住下半截）
    for x, y, r, g in [(226, 116, 10, 0), (240, 110, 11, 1), (256, 112, 11, 1), (268, 118, 9, 0)]:
        leaf = [(x + r * math.cos(a / 9 * math.tau) * (1 if a % 2 else 0.78), y + r * math.sin(a / 9 * math.tau) * (1 if a % 2 else 0.78)) for a in range(9)]
        m = c.shape(leaf, GREEN[g])
        c.shape([(x - 2, y - r), (x + r, y - r), (x + r, y + 2), (x + 2, y - 1)], GREEN[g + 1], m)
        c.line([(x - 3, y + r), (x, y), (x + 4, y - r + 3)], GREEN[min(3, g + 2)], m)
        c.line([(x, y), (x + r - 3, y - 2)], GREEN[g + 1 if g else 2], m)
    for x, y in [(233, 121), (247, 119)]:                         # 萝卜
        m = c.shape([(x - 6, y), (x - 4, y - 6), (x + 3, y - 6), (x + 6, y), (x + 3, y + 7), (x - 4, y + 7)], (158, 84, 92))
        c.shape([(x, y - 7), (x + 7, y - 6), (x + 6, y + 3), (x + 2, y)], (200, 124, 114), m)
        c.px([(x + 2, y - 4), (x + 3, y - 4), (x + 3, y - 3)], (238, 192, 164))
    for k in range(3):                                            # 胡萝卜
        x = 258 + k * 5
        c.shape([(x - 2, 114 + k), (x + 3, 113 + k), (x + 4, 130), (x - 1, 130)], [(168, 84, 46), (200, 108, 52), (226, 142, 70)][k], None, False)
        c.line([(x - 1, 117 + k), (x + 1, 117 + k)], (132, 62, 44))
    # 提手 + 篮身
    c.line([(214, 126), (220, 104), (246, 94), (270, 104), (280, 126)], BASK[1], None, 4)
    c.line([(215, 124), (221, 103), (246, 93), (269, 102), (279, 124)], BASK[3])
    for k in range(9):
        a = math.pi * (0.1 + 0.1 * k)
        c.px([(247 + 32 * math.cos(a), 124 - 30 * math.sin(a)), (247 + 32 * math.cos(a), 125 - 30 * math.sin(a))], BASK[0])
    b = c.mask([(210, 125), (284, 125), (276, 160), (218, 160)], False)
    c.fill(b, BASK[1])
    for r in range(6):                                            # 一格压一格的编织
        for q in range(10):
            x = 210 + q * 8 + (4 if r % 2 else 0) - 4
            y = 131 + r * 5
            k = 1 if x < 228 else (2 if x < 262 else 3)
            c.shape([(x, y), (x + 5, y), (x + 6, y + 1), (x + 5, y + 3), (x, y + 3), (x - 1, y + 1)], BASK[k], b, False)
            c.line([(x + 1, y), (x + 4, y)], BASK[k + 1], b)
            c.line([(x + 1, y + 4), (x + 6, y + 4)], BASK[0], b)
    c.shape([(208, 124), (286, 124), (287, 127), (286, 130), (208, 130), (207, 127)], BASK[2], None, False)
    for x in range(208, 286, 5):
        c.line([(x, 129), (x + 3, 125)], BASK[1] if x < 240 else BASK[3])
    c.line([(209, 124), (285, 124)], BASK[4])
    c.line([(208, 131), (285, 131)], BASK[0])
    # 袖口 + 搭在篮沿的手
    sl = c.shape([(190, 140), (204, 126), (218, 122), (224, 134), (212, 146), (200, 160), (186, 160)], COAT[2])
    c.shape([(198, 130), (218, 121), (223, 129), (206, 137)], COAT[3], sl)
    c.line([(217, 122), (224, 134)], COAT[4], None, 2)
    c.line([(214, 123), (221, 136)], COAT[1])
    hd = c.shape([(219, 123), (230, 119), (242, 121), (247, 126), (244, 133), (232, 136), (223, 134)], SKIN[2])
    c.shape([(222, 121), (232, 118), (244, 121), (242, 125), (228, 126)], SKIN[3], hd)
    for k, (x, y) in enumerate([(232, 129), (238, 128), (244, 127)]):
        c.shape([(x - 3, y - 3), (x + 2, y - 3), (x + 3, y + 5), (x, y + 8), (x - 3, y + 5)], SKIN[2] if k == 0 else SKIN[3])
        c.line([(x - 3, y - 1), (x - 3, y + 6)], SKIN[1])
        c.px([(x, y + 5), (x + 1, y + 5), (x, y + 6)], SKIN[4])
    c.line([(224, 122), (231, 119), (239, 120)], SKIN[4])


# ================================================================ 头
def head(expr: str) -> Image.Image:
    dx, dy = {"left": (-3, 0), "sus": (1, -1), "you": (0, -1)}.get(expr, (0, 0))
    c = Cv(dx=dx, dy=dy)
    # 后脑的头发
    hb = c.shape([(110, 46), (106, 62), (108, 80), (114, 96), (124, 100), (130, 84), (130, 46)], HAIR[1])
    for x in (109, 113, 118):
        c.line([(x, 52), (x - 1, 74), (x + 5, 96)], HAIR[2] if x > 110 else HAIR[0], hb)
    # 脖子
    c.shape([(134, 88), (180, 88), (178, 108), (164, 118), (146, 116), (134, 104)], SKIN[0])
    # 脸
    f = c.shape([(122, 44), (120, 66), (123, 86), (136, 102), (154, 109), (172, 104), (184, 90), (187, 72), (188, 56), (186, 44)], SKIN[2])
    c.shape([(118, 40), (134, 40), (134, 66), (139, 84), (146, 106), (118, 100)], SKIN[1], f)       # 背光侧
    c.shape([(170, 66), (190, 62), (190, 88), (180, 92), (172, 84)], SKIN[3], f)                     # 受光的颧骨
    c.shape([(140, 74), (152, 73), (158, 80), (150, 87), (141, 84)], SKIN[3], f)
    c.shape([(143, 75), (151, 75), (153, 79), (146, 81)], SKIN[4], f)
    c.shape([(177, 74), (184, 72), (184, 79), (179, 80)], SKIN[4], f)
    # 帽檐压下来的影子
    c.shape([(112, 36), (194, 36), (192, 58), (176, 61), (150, 62), (128, 65), (116, 68)], SKIN[1], f, False)
    c.shape([(112, 36), (194, 36), (192, 53), (160, 56), (132, 59), (116, 62)], SKIN[0], f, False)
    # 耳朵
    e = c.shape([(118, 64), (123, 61), (128, 65), (128, 75), (124, 81), (120, 78)], SKIN[2])
    c.shape([(118, 62), (122, 62), (122, 82), (118, 80)], SKIN[1], e, False)
    c.line([(124, 65), (126, 70), (124, 76)], SKIN[0])
    # 鬓角接胡子
    bd = c.shape([(126, 58), (133, 60), (134, 76), (141, 87), (150, 90), (160, 87), (170, 86), (178, 90), (187, 80), (187, 96),
                  (180, 110), (168, 119), (154, 121), (140, 115), (129, 100), (125, 80)], HAIR[2])
    c.shape([(124, 56), (131, 60), (131, 80), (140, 96), (148, 122), (134, 116), (122, 96)], HAIR[1], bd)
    c.shape([(168, 90), (188, 80), (188, 100), (178, 114), (166, 118), (172, 104)], HAIR[3], bd)
    rnd = random.Random(7)
    for k in range(46):                                           # 胡子一绺一绺：顺着往下巴尖
        x = rnd.uniform(128, 184)
        y = rnd.uniform(84, 113)
        tx = x + (157 - x) * 0.22
        k2 = 0 if x < 140 else (1 if x < 152 else (3 if x < 172 else 4))
        if k % 3 == 0:
            k2 = max(0, k2 - 2)
        c.line([(x, y), ((x + tx) / 2 + 0.5, y + 3), (tx, y + rnd.uniform(5, 8))], HAIR[k2], bd)
    c.shape([(148, 117), (156, 126), (164, 117)], HAIR[2], None, False)
    c.shape([(156, 116), (157, 125), (163, 117)], HAIR[3], None, False)
    # 嘴 + 上唇胡子
    mus = c.shape([(140, 93), (147, 87), (157, 85), (164, 87), (171, 85), (179, 89), (182, 94), (174, 94), (164, 91), (152, 95)], HAIR[2])
    c.shape([(163, 86), (171, 85), (179, 89), (182, 94), (174, 92)], HAIR[4], mus)
    for x in (145, 149, 153, 157):
        c.line([(x + 3, 87), (x, 93)], HAIR[1], mus)
    for x in (167, 171, 175):
        c.line([(x - 1, 87), (x + 2, 92)], HAIR[2], mus)
    mouth = [(153, 98), (160, 96), (169, 97)] if expr != "sus" else [(155, 98), (162, 97), (170, 94)]
    c.line(mouth, HAIR[0], None, 2)
    c.line([(157, 100), (162, 100), (167, 100)], SKIN[2])
    # 眼睛
    look = {"left": -4, "you": -1}.get(expr, 1)
    lid = {"half": 3, "closed": 6, "left": 1, "sus": 2, "you": 0}.get(expr, 1)
    for ex, w in ((147, 8), (176, 6)):
        ey = 68
        near = ex == 147
        c.shape([(ex - w - 2, ey - 5), (ex + w + 1, ey - 5), (ex + w + 1, ey + 3), (ex, ey + 6), (ex - w - 1, ey + 3)], SKIN[1])   # 眼窝
        L = lid + (2 if expr == "sus" and near else 0) - (2 if expr == "sus" and not near else 0)
        L = max(0, L)
        if L < 6:
            for x in range(-w + 1, w):
                top = -3 + round(3 * (abs(x) / w) ** 2)
                bot = 3 - round(3 * (abs(x) / w) ** 2)
                for y in range(max(top, -3 + L), bot + 1):
                    d = x - look * (0.8 if near else 0.6)
                    iy = 1 if expr not in ("you", "left") else 0
                    if abs(d) <= 2.4 and abs(y - iy) <= 3:
                        col = (20, 16, 24) if abs(d) <= 1.3 and abs(y - iy) <= 1 else (92, 66, 44)
                    else:
                        col = (206, 190, 164) if y > -3 + L else (150, 130, 122)
                    c.px([(ex + x, ey + y)], col)
            g = ex + round(look * (0.8 if near else 0.6))
            if -3 + L <= -1:
                c.px([(g + 1, ey - 1)], (250, 240, 210))
            # 上眼皮
            yy = ey - 4 + L
            c.line([(ex - w, ey + (0 if L < 4 else 1)), (ex - w // 2, yy), (ex + w // 2, yy), (ex + w, ey)], HAIR[0], None, 1)
            if L >= 2:
                c.line([(ex - w + 2, yy - 1), (ex + w - 2, yy - 1)], SKIN[2])
            c.line([(ex - w + 2, ey + 4), (ex, ey + 5), (ex + w - 2, ey + 4)], SKIN[0] if near else SKIN[1])
        else:
            c.shape([(ex - w + 1, ey - 3), (ex + w - 1, ey - 3), (ex + w - 1, ey + 1), (ex - w + 1, ey + 1)], SKIN[2], None, False)
            c.line([(ex - w, ey), (ex - 3, ey + 2), (ex + 3, ey + 2), (ex + w, ey)], HAIR[0])
            c.px([(ex - w + 1, ey + 2), (ex + w - 1, ey + 2)], HAIR[0])
        # 眼袋、鱼尾纹
        c.line([(ex - w + 3, ey + 7), (ex + 1, ey + 8), (ex + w - 2, ey + 6)], SKIN[1])
    c.px([(136, 67), (135, 66), (136, 70), (135, 71), (134, 72)], SKIN[0])
    # 眉毛
    b1, b2 = 0, 0
    if expr == "sus":
        b1, b2 = 2, -4
    elif expr == "you":
        b1, b2 = -2, -2
    elif expr == "left":
        b1 = -1
    for pts, o, k in (([(136, 62), (144, 57), (157, 60), (156, 63), (145, 61), (138, 65)], b1, 1),
                      ([(168, 60), (178, 57), (185, 61), (184, 63), (177, 61), (169, 63)], b2, 2)):
        m = c.shape([(x, y + o) for x, y in pts], HAIR[k])
        c.line([(x + 1, y + o + 1) for x, y in pts[:3]], HAIR[k + 1], m)
    # 鼻子（大，朝右）
    n = c.shape([(161, 60), (167, 60), (171, 70), (177, 78), (177, 84), (170, 87), (161, 86), (157, 82), (161, 76)], SKIN[2])
    c.shape([(165, 60), (168, 61), (172, 71), (178, 79), (176, 84), (170, 82), (167, 72)], SKIN[3], n)
    c.shape([(170, 74), (175, 77), (176, 81), (171, 81)], SKIN[4], n)
    c.shape([(156, 82), (161, 84), (170, 85), (176, 84), (170, 88), (160, 88)], SKIN[1], n)
    c.line([(161, 63), (161, 74), (157, 81), (159, 85)], SKIN[1])
    c.px([(163, 85), (164, 85), (165, 85), (172, 85), (173, 85)], SKIN[0])
    # 鼻头冻得有点红
    c.px([(168, 79), (169, 80), (168, 81), (169, 82)], (176, 104, 86))
    hat(c)
    return c.im


def hat(c: Cv) -> None:
    cr = c.shape([(112, 46), (113, 28), (119, 12), (132, 7), (146, 11), (160, 7), (178, 9), (187, 22), (191, 46), (150, 52)], HAT[2])
    c.shape([(108, 50), (110, 24), (118, 8), (130, 6), (126, 24), (128, 52)], HAT[1], cr)
    c.shape([(110, 50), (110, 26), (118, 12), (117, 30), (118, 52)], HAT[0], cr)
    c.shape([(164, 6), (182, 8), (194, 48), (176, 50), (174, 26)], HAT[3], cr)
    c.shape([(172, 8), (180, 11), (187, 26), (188, 36), (181, 34), (178, 20)], HAT[4], cr)
    c.line([(131, 9), (146, 14), (150, 24), (147, 32)], HAT[1], cr, 3)                 # 帽顶的凹
    c.line([(134, 9), (149, 14), (153, 25)], HAT[3], cr)
    rnd = random.Random(3)
    for k in range(80):                                           # 草编：顺着帽子转的短横
        x, y = rnd.randint(114, 186), rnd.randint(11, 34)
        base = 1 if x < 128 else (2 if x < 170 else 3)
        c.line([(x, y), (x + rnd.randint(2, 4), y + (1 if x > 150 else 0))], HAT[max(0, base + (1 if k % 2 else -1))], cr)
    bn = c.shape([(108, 35), (130, 39), (160, 39), (194, 33), (196, 45), (160, 51), (128, 50), (106, 46)], BAND[1], cr, False)
    c.shape([(106, 34), (128, 38), (126, 52), (106, 48)], BAND[0], bn, False)
    c.shape([(168, 34), (196, 30), (196, 48), (172, 52)], BAND[2], bn, False)
    c.line([(110, 36), (130, 40), (160, 40), (192, 35)], BAND[0], cr)
    # 帽檐：前沿往下弯
    br = c.shape([(76, 50), (92, 43), (112, 42), (150, 47), (190, 41), (212, 41), (228, 47), (222, 53), (196, 57), (152, 62),
                  (112, 60), (86, 56)], HAT[2])
    c.shape([(74, 50), (92, 43), (112, 42), (128, 45), (120, 62), (84, 58)], HAT[1], br)
    c.shape([(184, 42), (212, 40), (230, 47), (214, 52), (186, 54)], HAT[3], br)
    c.shape([(196, 42), (212, 41), (225, 46), (208, 48)], HAT[4], br)
    c.line([(78, 52), (90, 57), (112, 61), (152, 62), (196, 57), (224, 51)], HAT[0], None, 2)   # 檐底的暗边
    rnd = random.Random(5)
    for k in range(70):
        x = rnd.randint(82, 220)
        t = (x - 76) / 152
        y = 48 + 8 * math.sin(t * math.pi) + rnd.randint(-3, 2) - (2 if x > 185 else 0)
        base = 1 if x < 118 else (2 if x < 186 else 3)
        c.line([(x, y), (x + rnd.randint(3, 6), y + (0.6 if x < 150 else -0.6))], HAT[min(4, max(0, base + (1 if k % 2 else -1)))], br)
    c.line([(77, 50), (92, 43), (110, 42)], COOL)
    c.line([(111, 30), (118, 12), (130, 7)], COOL, cr)
    for p in [((74, 52), (78, 55)), ((226, 50), (231, 49)), ((92, 58), (89, 61)), ((206, 56), (209, 60))]:   # 翘出来的草
        c.line(list(p), HAT[2])


# ================================================================ 背景
def bg() -> Image.Image:
    w = 944
    c = Cv(w, H)
    d = ImageDraw.Draw(c.im)
    N = [(9, 16, 28), (12, 24, 38), (16, 34, 50), (22, 46, 62), (32, 62, 78), (50, 86, 98)]
    LAMP = [(74, 44, 36), (128, 72, 38), (196, 122, 54), (244, 186, 96), (255, 230, 160)]
    d.rectangle([0, 0, w, H], fill=N[1])
    for y0, k in ((0, 0), (34, 1), (66, 2), (92, 3)):              # 天：整块色阶，交界处用长短不一的横条咬合
        d.rectangle([0, y0, w, H], fill=N[k])
        rnd = random.Random(y0)
        for _ in range(60 if y0 else 0):
            x, l = rnd.randint(-20, w), rnd.randint(12, 60)
            yy = y0 + rnd.choice((-5, -3, 1, 3))
            d.line([x, yy, x + l, yy], fill=N[k] if yy < y0 else N[k - 1])
    rnd = random.Random(11)
    for _ in range(46):
        c.px([(rnd.randint(0, w), rnd.randint(2, 52))], rnd.choice((N[4], N[5], (150, 176, 176))))
    # 月亮和河面倒影
    d.ellipse([88, 24, 118, 54], fill=(168, 186, 176))
    d.ellipse([91, 26, 118, 52], fill=(204, 212, 190))
    for x, y, r in ((98, 34, 3), (108, 42, 4), (106, 31, 2)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(176, 192, 178))
    # 远处石柱屋
    def rock(x0, x1, top, k, seed):
        r = random.Random(seed)
        pts = [(x0 - 6, H)]
        n = 7
        for i in range(n):
            pts.append((x0 + r.randint(-3, 3) + 4 * (i / n), H - (H - top) * (i + 1) / n))
        pts += [(x0 + (x1 - x0) * 0.3, top - r.randint(2, 6)), (x0 + (x1 - x0) * 0.7, top - r.randint(0, 5))]
        for i in range(n):
            pts.append((x1 + r.randint(-3, 3) - 4 * (1 - i / n), top + (H - top) * (i + 0.4) / n))
        pts.append((x1 + 6, H))
        m = c.shape(pts, N[k])
        c.fill(ImageChops.subtract(m, ImageChops.offset(m, 5, 0)), N[k + 1])
        c.fill(ImageChops.subtract(m, ImageChops.offset(m, 1, 1)), N[k + 2])
        for _ in range(int((x1 - x0) * (H - top) / 90)):
            x, y = r.randint(int(x0), int(x1)), r.randint(int(top), H)
            c.line([(x, y), (x + r.randint(3, 9), y + r.randint(-1, 2))], N[k + 1] if r.random() < 0.5 else N[k - 1], m)
        return m

    def win(x, y, ww=6, hh=8):
        d.rectangle([x - 2, y - 2, x + ww + 1, y + hh + 1], fill=LAMP[0])
        d.rectangle([x, y, x + ww - 1, y + hh - 1], fill=LAMP[2])
        d.rectangle([x + 1, y + 1, x + ww - 2, y + hh // 2 - 1], fill=LAMP[3])
        d.line([x + ww // 2, y, x + ww // 2, y + hh], fill=LAMP[0])

    for a in ((10, 58, 48, 3), (150, 184, 22, 3), (560, 606, 34, 3), (700, 730, 12, 3), (880, 936, 40, 3)):
        rock(*a, seed=a[0])
    for x, y in ((28, 66), (38, 88), (164, 44), (168, 70), (578, 56), (586, 82), (712, 36), (714, 62), (902, 62), (916, 86)):
        win(x, y, 4, 6)
    rock(196, 256, 72, 2, 5)
    rock(610, 690, 78, 2, 9)
    win(214, 92, 12, 12); win(236, 96, 8, 10); win(640, 98, 14, 12); win(668, 104, 7, 9)
    # 桥面 / 河
    d.rectangle([0, 124, w, H], fill=N[1])
    d.line([0, 124, w, 124], fill=N[4])
    d.line([0, 125, w, 125], fill=N[3])
    rnd = random.Random(21)
    for _ in range(150):
        x, y, l = rnd.randint(0, w), rnd.randint(129, H - 1), rnd.randint(4, 20)
        d.line([x, y, x + l, y], fill=rnd.choice((N[0], N[2], N[2], N[3])))
    for y in range(130, H, 3):
        d.line([103 - (y - 124) // 3 - 5, y, 103 + (y - 124) // 3 + 5, y], fill=(110, 140, 140))
    # 左边一个摊：棚子 + 木箱 + 挂着的干货
    def stall(x0, x1, flip):
        d.rectangle([x0 + 5, 44, x0 + 9, H], fill=BASK[0]); d.rectangle([x1 - 9, 44, x1 - 5, H], fill=BASK[0])
        d.line([x0 + 9, 44, x0 + 9, H], fill=BASK[1]); d.line([x1 - 5, 44, x1 - 5, H], fill=BASK[2])
        d.rectangle([x0 + 10, 48, x1 - 10, 112], fill=(20, 24, 34))
        k = 0
        for x in range(x0, x1, 14):                               # 棚布：两色竖条，下沿一溜圆边
            a, b = ((72, 40, 46), (100, 56, 52)) if k % 2 == 0 else ((96, 92, 84), (136, 128, 108))
            d.polygon([(x + 6, 22), (x + 19, 22), (x + 13, 44), (x, 44)], fill=a)
            d.polygon([(x + 13, 22), (x + 19, 22), (x + 13, 44), (x + 8, 44)], fill=b)
            d.pieslice([x, 37, x + 13, 51], 0, 180, fill=a)
            d.arc([x, 37, x + 13, 51], 20, 90, fill=b)
            k += 1
        d.line([x0 + 6, 21, x1 + 4, 21], fill=(150, 136, 112))
        for i, x in enumerate(range(x0 + 20, x1 - 20, 15)):          # 挂着的：蒜辫 / 鱼干 / 草药
            d.line([x, 51, x, 58], fill=BASK[1])
            if i % 3 == 0:
                for q in range(4):
                    d.ellipse([x - 3 + (q % 2) * 2, 58 + q * 5, x + 2 + (q % 2) * 2, 63 + q * 5], fill=(134, 122, 114))
                    c.px([(x + (q % 2) * 2, 59 + q * 5)], (196, 180, 154))
            elif i % 3 == 1:
                d.polygon([(x, 57), (x + 4, 64), (x + 2, 76), (x + 4, 82), (x - 4, 82), (x - 2, 76), (x - 4, 64)], fill=(70, 88, 96))
                d.line([x + 2, 62, x + 1, 74], fill=(118, 138, 138)); c.px([(x, 61)], (12, 16, 24))
            else:
                d.polygon([(x - 1, 57), (x + 1, 57), (x + 6, 78), (x + 2, 74), (x, 81), (x - 3, 74), (x - 6, 77)], fill=GREEN[1])
                d.line([x, 58, x + 3, 74], fill=GREEN[2]); d.line([x, 58, x - 2, 73], fill=GREEN[0])
        d.rectangle([x0 - 2, 108, x1 + 2, 113], fill=BASK[2]); d.line([x0 - 2, 108, x1 + 2, 108], fill=BASK[3])
        d.rectangle([x0 + 2, 114, x1 - 2, H], fill=BASK[1])
        for x in range(x0 + 2, x1 - 2, 17):
            d.line([x, 114, x, H], fill=BASK[0]); d.line([x + 1, 114, x + 1, H], fill=BASK[2])
        r = random.Random(x0)
        x = x0 + 14
        while x < x1 - 18:                                        # 台面上的瓶瓶罐罐
            t = r.randint(0, 2)
            hh = r.randint(12, 22)
            if t == 0:
                d.rectangle([x, 108 - hh, x + 9, 107], fill=(50, 78, 88)); d.line([x + 7, 110 - hh, x + 7, 105], fill=(118, 156, 156))
                d.rectangle([x + 2, 105 - hh, x + 7, 107 - hh], fill=BASK[2]); x += 14
            elif t == 1:
                d.ellipse([x, 106 - hh, x + 14, 107], fill=(98, 58, 46)); d.arc([x + 1, 107 - hh, x + 13, 106], 280, 60, fill=(172, 110, 70))
                d.rectangle([x + 4, 103 - hh, x + 10, 108 - hh], fill=(124, 76, 54)); x += 19
            else:
                for q in range(3):
                    d.ellipse([x + q * 6, 99, x + q * 6 + 7, 107], fill=(140, 72, 52)); c.px([(x + q * 6 + 5, 101)], (226, 150, 92))
                d.ellipse([x + 4, 93, x + 11, 101], fill=(170, 96, 58)); c.px([(x + 9, 95)], (240, 180, 110)); x += 24
    stall(262, 386, False)
    stall(742, 876, True)
    # 灯串
    rope = spline([(0, 6), (120, 20), (300, 12), (470, 5), (640, 14), (800, 10), (944, 2)], False, 40)
    d.line([(round(x), round(y)) for x, y in rope], fill=(8, 10, 18), width=1)
    return c.im


def lamp() -> Image.Image:
    """挂灯（2 帧，火苗高低）：右上那盏主光。"""
    im = Image.new("RGBA", (56, 34), (0, 0, 0, 0))
    for f in range(2):
        d = ImageDraw.Draw(im)
        o = f * 28
        d.line([o + 14, 0, o + 14, 6], fill=(20, 18, 26, 255))
        d.polygon([(o + 9, 10), (o + 14, 5), (o + 19, 10)], fill=(70, 50, 46, 255))
        d.line([o + 14, 6, o + 19, 10], fill=(150, 110, 70, 255))
        d.rectangle([o + 7, 10, o + 21, 28], fill=(150, 86, 42, 255))
        d.rectangle([o + 9, 12, o + 19, 26], fill=(226, 150, 66, 255))
        d.rectangle([o + 11, 14 + f, o + 17, 25], fill=(252, 204, 112, 255))
        d.polygon([(o + 14, 14 + 2 * f), (o + 16, 21), (o + 14, 24), (o + 12, 21)], fill=(255, 244, 200, 255))
        d.line([o + 7, 10, o + 7, 28], fill=(60, 42, 40, 255)); d.line([o + 21, 10, o + 21, 28], fill=(110, 74, 48, 255))
        d.rectangle([o + 6, 28, o + 22, 30], fill=(70, 50, 46, 255)); d.line([o + 6, 28, o + 22, 28], fill=(170, 122, 74, 255))
        d.point((o + 14, 32), fill=(110, 74, 48, 255))
    return im


EXPR = ["open", "half", "closed", "left", "sus", "you"]


def main() -> None:
    bg().save(OUT / "portrait_bg.png")
    lamp().save(OUT / "portrait_lamp.png")
    b = Image.new("RGBA", (W * 3, H))
    for i in range(3):
        b.paste(body(i), (W * i, 0))
    b.save(OUT / "portrait_body.png")
    h = Image.new("RGBA", (W * len(EXPR), H))
    for i, e in enumerate(EXPR):
        h.paste(head(e), (W * i, 0))
    h.save(OUT / "portrait_head.png")


if __name__ == "__main__":
    main()
