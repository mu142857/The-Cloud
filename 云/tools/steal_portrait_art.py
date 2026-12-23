"""偷窃小游戏的摊主立绘（作者 12-23：「分辨率高一点的，像素风格立绘……放在游戏屏幕的上面……要有一定的动画，也就是几帧就可以」）。

    python tools/steal_portrait_art.py

输出 art/steal/（画布是 960×540 的密度，steal.gd 里按 0.5 画，一个像素就是一个像素，不缩放、不抗锯齿）：
  portrait_bg.png    944×152  河流夜市的背景（深蓝石屋、棚子、暖灯），颜色照 art/river_city/market
  portrait_body.png  3 帧 × 300×152  身子 + 篮子：呼吸，肩膀抬 0 / 1 / 2 像素
  portrait_eyes.png  56×12  眼白 + 眼珠，单独一层：steal.gd 让眼珠跟着鼠标转（作者 12-23）
  portrait_head.png  6 帧 × 300×152  头（眼眶是透明的洞）：0 睁眼 1 半闭 2 闭眼 3 往左瞟 4 起疑（挑眉）5 看玩家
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
                   ]:
        c.line(pts, COAT[k], coat, 2)
    for pts in [[(94, 116 + s), (99, 130), (98, 150)]]:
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
    arm_basket(c, s)
    return c.im


def arm_basket(c: Cv, s: int) -> None:
    """一只胳膊把篮子搂在胸前：上臂从肩膀往外往下 → 胳膊肘在画面右下 → 小臂从篮子前面绕回来，手扣住篮身。"""
    # 上臂（在篮子后面）：肩膀圆出来，一路连到胳膊肘
    up = c.shape([(186, 103 + s), (208, 101 + s), (232, 103 + s), (256, 110 + s), (278, 123), (292, 138), (297, 154), (292, 168),
                  (250, 168), (226, 146), (196, 130)], COAT[2])
    c.shape([(204, 101 + s), (232, 102 + s), (258, 110 + s), (280, 123), (294, 140), (298, 158), (286, 156), (276, 138), (254, 122), (226, 112 + s)], COAT[3], up)
    c.shape([(222, 102 + s), (244, 105 + s), (266, 115), (284, 128), (292, 140), (285, 139), (268, 124), (244, 111 + s)], COAT[4], up)
    c.line([(203, 106 + s), (209, 116 + s), (208, 130)], COAT[1], up, 2)               # 肩缝
    c.line([(205, 106 + s), (211, 116 + s), (210, 130)], COAT[4], up)
    c.line([(268, 128), (273, 134), (272, 142)], COAT[2], up)
    c.shape([(208, 122), (214, 112), (228, 108), (246, 112), (256, 122)], COAT[0], up)   # 菜落在袖子上的影子
    # 菜
    for x, y, r, g in [(213, 119, 7, 1), (225, 115, 8, 1), (240, 118, 7, 1)]:
        leaf = [(x + r * math.cos(a / 9 * math.tau) * (1 if a % 2 else 0.78), y + r * math.sin(a / 9 * math.tau) * (1 if a % 2 else 0.78)) for a in range(9)]
        m = c.shape(leaf, GREEN[g])
        c.shape([(x - 2, y - r), (x + r, y - r), (x + r, y + 2), (x + 2, y - 1)], GREEN[g + 1], m)
        c.line([(x - 3, y + r), (x, y), (x + 3, y - r + 3)], GREEN[g + 2], m)
        c.line([(x, y), (x + r - 3, y - 2)], GREEN[g + 1 if g else 2], m)
    for x, y in [(217, 122), (230, 121)]:                         # 萝卜
        m = c.shape([(x - 6, y), (x - 4, y - 6), (x + 3, y - 6), (x + 6, y), (x + 3, y + 7), (x - 4, y + 7)], (158, 84, 92))
        c.shape([(x, y - 7), (x + 7, y - 6), (x + 6, y + 3), (x + 2, y)], (200, 124, 114), m)
        c.px([(x + 2, y - 4), (x + 3, y - 4), (x + 3, y - 3)], (238, 192, 164))
    for k in range(3):                                            # 胡萝卜
        x = 241 + k * 5
        c.shape([(x - 2, 116 + k), (x + 3, 115 + k), (x + 4, 128), (x - 1, 128)], [(168, 84, 46), (200, 108, 52), (226, 142, 70)][k], None, False)
        c.line([(x - 1, 119 + k), (x + 1, 119 + k)], (132, 62, 44))
    # 提手 + 篮身
    c.line([(203, 125), (208, 104), (230, 92), (253, 103), (260, 125)], BASK[0], None, 5)
    c.line([(203, 125), (208, 104), (230, 92), (253, 103), (260, 125)], BASK[2], None, 3)
    c.line([(204, 123), (209, 103), (230, 91), (252, 101), (259, 123)], BASK[4])
    b = c.mask([(199, 124), (264, 124), (258, 165), (205, 165)], False)
    c.fill(b, BASK[1])
    for r in range(7):                                            # 一格压一格的编织
        for q in range(9):
            x = 196 + q * 8 + (4 if r % 2 else 0)
            y = 130 + r * 5
            k = 1 if x < 214 else (2 if x < 244 else 3)
            c.shape([(x, y), (x + 5, y), (x + 6, y + 1), (x + 5, y + 3), (x, y + 3), (x - 1, y + 1)], BASK[k], b, False)
            c.line([(x + 1, y), (x + 4, y)], BASK[k + 1], b)
            c.line([(x + 1, y + 4), (x + 6, y + 4)], BASK[0], b)
    c.shape([(198, 123), (265, 123), (266, 126), (265, 129), (198, 129), (197, 126)], BASK[2], None, False)
    for x in range(198, 265, 5):
        c.line([(x, 128), (x + 3, 124)], BASK[1] if x < 226 else BASK[3])
    c.line([(199, 123), (264, 123)], BASK[4])
    c.line([(198, 130), (264, 130)], BASK[0])
    # 小臂（在篮子前面）：胳膊肘 → 袖口，由粗到细
    c.shape([(232, 131), (262, 131), (262, 134), (232, 135)], BASK[0], b, False)
    fo = c.shape([(232, 134), (250, 132), (272, 131), (288, 135), (297, 148), (295, 170), (262, 164), (244, 156), (232, 152)], COAT[2])
    c.shape([(231, 133), (250, 131), (274, 130), (291, 136), (296, 146), (274, 140), (250, 139), (231, 140)], COAT[3], fo)
    c.shape([(242, 131), (272, 130), (289, 135), (284, 138), (264, 134), (242, 135)], COAT[4], fo)
    c.shape([(231, 147), (250, 149), (278, 156), (298, 158), (294, 172), (230, 172)], COAT[1], fo)
    for pts, k in [([(270, 137), (275, 144), (272, 154)], 1), ([(281, 139), (285, 146), (283, 157)], 1), ([(254, 139), (257, 145), (254, 151)], 1),
                   ([(272, 137), (277, 144), (274, 153)], 4)]:
        c.line(pts, COAT[k], fo)
    c.line([(231, 134), (250, 132), (264, 131)], COAT[4], fo)
    cu = c.shape([(226, 131), (235, 130), (238, 142), (235, 154), (226, 152)], COAT[1], None, False)     # 翻起来的袖口
    c.shape([(227, 131), (234, 131), (236, 141), (227, 141)], COAT[3], cu, False)
    c.line([(226, 131), (226, 152)], COAT[0])
    c.px([(231, 147), (232, 147), (231, 148)], (232, 196, 118))
    # 手：手背朝外，四指顺着篮身往前伸、指节微微弯，大拇指搭着篮沿
    c.shape([(186, 150), (206, 154), (226, 154), (226, 158), (190, 156)], BASK[0], b, False)
    hd = c.shape([(207, 132), (216, 129), (227, 131), (227, 151), (216, 153), (207, 151)], SKIN[2])
    c.shape([(207, 131), (216, 128), (228, 131), (227, 138), (214, 137)], SKIN[3], hd)
    c.line([(216, 152), (227, 151)], SKIN[1])
    for k, (tip, y) in enumerate([(194, 149), (189, 144), (188, 139), (192, 134)]):    # 小指 → 食指：指尖、行
        fg = c.shape([(tip, y - 1), (tip + 2, y - 3), (tip + 10, y - 3), (212, y - 3), (213, y + 2), (tip + 9, y + 2), (tip + 2, y + 2), (tip, y + 1)], SKIN[2], None, False)
        c.line([(tip + 2, y - 3), (tip + 9, y - 3), (212, y - 3)], SKIN[3])
        c.line([(tip + 1, y + 2), (212, y + 2)], SKIN[0])
        c.line([(tip + 9, y - 2), (tip + 9, y + 1)], SKIN[1])                            # 指节
        c.px([(tip + 10, y - 2), (tip + 11, y - 2)], SKIN[4])
        c.px([(tip + 1, y - 1), (tip + 1, y), (tip + 2, y - 1)], SKIN[4])                 # 指甲
    for y in (136, 141, 146):                                     # 掌骨之间的浅沟
        c.line([(212, y), (219, y)], SKIN[1])
    th = c.shape([(222, 134), (214, 132), (207, 127), (204, 121), (208, 119), (213, 123), (224, 129)], SKIN[2])
    c.shape([(208, 119), (214, 123), (225, 129), (220, 131), (211, 125)], SKIN[3], th)
    c.px([(206, 121), (207, 121), (206, 122)], SKIN[4])
    c.line([(214, 132), (207, 127)], SKIN[0])


# ================================================================ 头
EYES = ((146, 9), (176, 7))      # 近眼、远眼：中心 x、半宽（和 steal.gd 的 EYE_NEAR / EYE_FAR 一致）
EYE_Y = 68


def eyes() -> Image.Image:
    """0～19 近眼的眼白，20～39 远眼的眼白，40～47 近眼珠，48～55 远眼珠。"""
    im = Image.new("RGBA", (56, 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for o in (0, 20):
        d.rectangle([o, 0, o + 19, 11], fill=(212, 198, 172, 255))
        d.rectangle([o, 0, o + 19, 3], fill=(164, 146, 136, 255))
        d.rectangle([o, 0, o + 3, 11], fill=(164, 146, 136, 255))
        d.point((o + 3, 7), fill=(176, 112, 100, 255)); d.point((o + 17, 8), fill=(176, 112, 100, 255))
    for o, w in ((40, 7), (48, 6)):
        d.ellipse([o, 1, o + w - 1, 7], fill=(44, 28, 30, 255))
        d.ellipse([o + 1, 2, o + w - 2, 6], fill=(104, 72, 44, 255))
        d.line([o + 2, 6, o + w - 3, 6], fill=(156, 112, 62, 255))
        d.rectangle([o + 2, 3, o + w - 3, 5], fill=(16, 12, 20, 255))
        d.rectangle([o + w - 3, 2, o + w - 2, 3], fill=(255, 246, 220, 255))
    return im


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
    bd = c.shape([(126, 58), (133, 60), (134, 78), (139, 89), (148, 94), (160, 92), (172, 91), (181, 92), (187, 85), (187, 98),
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
    # 眼睛
    # 眼白和眼珠不画在这里：眼眶里挖成透明的洞，steal.gd 在头的下面垫眼白、画会动的眼珠，眼皮自然盖住它
    lid = {"half": 4, "closed": 8, "left": 1, "sus": 2, "you": 0}.get(expr, 1)
    for ex, w in EYES:
        ey = EYE_Y
        near = ex == EYES[0][0]
        c.shape([(ex - w - 2, ey - 6), (ex + w + 1, ey - 6), (ex + w + 1, ey + 4), (ex, ey + 7), (ex - w - 1, ey + 4)], SKIN[1])   # 眼窝
        L = max(0, lid + ((2 if near else -2) if expr == "sus" else 0))
        if L < 8:
            for x in range(-w + 1, w):
                cut_ = round(4 * (abs(x) / w) ** 2.4)
                for y in range(max(-4 + cut_, -4 + L), 4 - cut_ + 1):
                    p = (ex + x + c.dx, ey + y + c.dy)
                    c.im.putpixel(p, (30, 18, 30, 120) if y <= max(-4 + cut_, -4 + L) else (0, 0, 0, 0))
            yy = ey - 5 + L
            c.line([(ex - w, ey + (0 if L < 5 else 1)), (ex - w // 2, yy), (ex + w // 2, yy), (ex + w, ey)], HAIR[0], None, 1)
            if L >= 2:
                c.line([(ex - w + 2, yy - 1), (ex + w - 2, yy - 1)], SKIN[2])
            c.line([(ex - w + 2, ey + 5), (ex, ey + 6), (ex + w - 2, ey + 5)], SKIN[0] if near else SKIN[1])
        else:
            c.shape([(ex - w + 1, ey - 4), (ex + w - 1, ey - 4), (ex + w - 1, ey + 1), (ex - w + 1, ey + 1)], SKIN[2], None, False)
            c.line([(ex - w, ey), (ex - 3, ey + 2), (ex + 3, ey + 2), (ex + w, ey)], HAIR[0])
            c.px([(ex - w + 1, ey + 2), (ex + w - 1, ey + 2)], HAIR[0])
        # 眼袋、鱼尾纹
        c.line([(ex - w + 3, ey + 8), (ex + 1, ey + 9), (ex + w - 2, ey + 7)], SKIN[1])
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
    moustache(c)
    hat(c)
    return c.im


def moustache(c: Cv) -> None:
    """上唇胡子（作者 12-23：「鼻子这里的胡子明显不对，而且不需要嘴巴」）：从鼻子正下方往两边分开、
    垂下来的两撇，和络腮胡连成一片，嘴整个盖住。人朝右侧着，所以右边那撇短一点。"""
    c.line([(137, 108), (143, 108), (151, 105), (161, 101), (168, 99), (176, 101), (184, 103)], HAIR[1])      # 压在大胡子上的一道细影子（宽了像张着嘴）
    far = c.shape([(167, 88), (173, 87), (180, 90), (186, 95), (188, 101), (183, 102), (176, 99), (169, 97)], HAIR[3])
    c.shape([(169, 88), (174, 87), (181, 91), (187, 97), (182, 96), (175, 91)], HAIR[4], far)
    for a, b in (((171, 91), (182, 99)), ((170, 94), (177, 98))):
        c.line([a, ((a[0] + b[0]) / 2 + 1, (a[1] + b[1]) / 2 - 1), b], HAIR[2], far)
    near = c.shape([(168, 88), (160, 87), (151, 89), (142, 94), (135, 102), (134, 107), (141, 107), (150, 103), (160, 99), (168, 97)], HAIR[2])
    c.shape([(168, 88), (160, 87), (152, 89), (144, 94), (152, 93), (161, 91), (168, 92)], HAIR[3], near)
    c.line([(166, 88), (158, 88), (150, 91), (143, 96)], HAIR[4], near)
    for pts, k in (([(166, 92), (155, 94), (145, 99), (138, 105)], 1), ([(166, 95), (156, 98), (146, 103)], 1), ([(164, 94), (153, 97), (143, 103)], 3)):
        c.line(pts, HAIR[k], near)
    c.line([(168, 89), (168, 96)], HAIR[1])                          # 中间分开的缝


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
    rock(330, 384, 58, 2, 3); rock(770, 846, 66, 2, 14)
    win(350, 78, 5, 7); win(360, 100, 5, 7); win(796, 88, 7, 9); win(822, 100, 5, 7)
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
    eyes().save(OUT / "portrait_eyes.png")


if __name__ == "__main__":
    main()
