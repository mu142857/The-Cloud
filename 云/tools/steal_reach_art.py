"""摊主清醒以后伸进包里摸东西的那只手：输出 art/steal/reach.png（一排 6 帧，每帧 160×480，手从上往下伸）。

作者 12-23：「每次走神清醒了以后，会往包里增加障碍物……比如说他的手，放到包里面摸一摸还是可以的，摸完再抽走也可以」。
手和立绘上空着的那只是同一套画法（steal_portrait_arms.Hand：平涂、一条亮边一条暗边、手指一整根带弧度），放大 1.6 倍。
袖子整条画在一起，高出包口的部分 steal.gd 裁掉。每一帧重新摆、重新画，不转像素图。
帧：0 松着 1 往回抠 2 攥住 3 往左探 4 往右探 5 食指点一点。
"""
import math
from pathlib import Path
from PIL import Image, ImageChops
from steal_portrait_art import COAT, Cv
from steal_portrait_arms import CT, SHADE, Hand, blob

OUT = Path(__file__).resolve().parent.parent / "art" / "steal"
W, H = 160, 480
WRIST = (80, 396)            # steal.gd 的 REACH_WRIST
K = 1.6
#        手的朝向（180 = 直着往下）、四指各自 (张开, 弯, 长)：小指 → 食指，大拇指
POSES = [
    (180, [(-13, -5, 1.0), (-5, -3, 1.0), (1, 2, 1.0), (8, 6, 1.0)], [(5, -5), (10.5, -9.5), (14, -15), (16, -22)]),
    (180, [(-8, 10, 0.78), (-3, 5, 0.76), (1, -3, 0.76), (5, -8, 0.8)], [(5, -5), (10.5, -9.5), (13, -15), (12, -21.5)]),
    (180, None, [(5.5, -4), (10, -9), (10.5, -15), (6, -20)]),
    (194, [(-10, -8, 0.96), (-3, -7, 1.0), (2, -5, 1.0), (8, -2, 0.98)], [(5, -5), (10.5, -9), (14.5, -14), (17, -20.5)]),
    (166, [(-12, 0, 0.98), (-5, 4, 1.0), (1, 7, 1.0), (7, 9, 0.98)], [(5, -5), (10.5, -9.5), (13.5, -15.5), (15, -22.5)]),
    (180, [(-9, 8, 0.72), (-3, 5, 0.7), (1, 0, 0.72), (5, 3, 1.05)], [(5, -5), (10.5, -9.5), (13, -15), (12.5, -21.5)]),
]


def sleeve_long(c):
    """一条直的袖子：上粗下细，边不是笔直的；布堆在袖口上面，褶子长短不一、越往上越少。明暗压平，不画成铁管子。"""
    x, y = WRIST
    body = [([(x + 3, -30), (x + 1, y - 260), (x - 1, y - 170), (x + 1, y - 90), (x - 1, y - 52), (x, y - 26)], [27, 26, 27, 24, 25, 19], 0)]
    m = blob(c, body, [CT[1], CT[2], CT[3], CT[3], CT[3]], 0.72, True, None, 1)
    lit = Image.new("L", c.im.size, 0)                 # 受光的右边：一条宽窄慢慢变的亮边，贯穿整条袖子
    for yy in range(H):
        xs = [xx for xx in range(W - 1, 0, -1) if m.getpixel((xx, yy))][:9]
        for xx in xs[1:5 + round(2 * math.sin(yy * 0.045) + math.sin(yy * 0.11))]:
            lit.putpixel((xx, yy), 255)
    c.fill(lit, CT[4])
    FOLDS = [(-1, 34, 27, 5), (1, 41, 21, 7), (1, 58, 33, 12), (-1, 72, 18, 6), (1, 98, 24, 10), (-1, 126, 34, 15), (1, 176, 27, 12), (-1, 232, 22, 9), (1, 300, 30, 13)]
    for side, up, l, drop in FOLDS:                    # 从一边往里兜过去，中间往下坠
        a, b = (x + side * 26, y - up - drop), (x + side * (26 - l), y - up)
        mid = (x + side * (26 - l * 0.45), y - up - drop * 0.25)
        c.fold([(p[0], p[1] + 2.2) for p in (a, mid, b)], 1.8, CT[4], m)
        c.fold([a, mid, b], 2.6, CT[2], m)
    c.weave(m, CT, 31, 260)
    # 翻起来的袖口
    q = blob(c, [([(x - 16, y - 13), (x + 16, y - 13)], [8.5, 8.5], 6), ([(x - 16, y - 6), (x + 16, y - 6)], [7.5, 7.5], 6)], CT, 0.5, False, None, 3)
    c.rim(q, CT[1], 0, -1)
    c.rim(q, CT[1], 1, 0)
    top = ImageChops.subtract(q, ImageChops.offset(q, 0, 1))
    c.fill(top, CT[5])
    for j in range(-20, 21, 5):                      # 一圈缝线
        c.px([(x + j, y - 2), (x + j + 1, y - 2)], CT[6])
    c.shape([(x + 11, y - 13), (x + 15, y - 13), (x + 15, y - 9), (x + 11, y - 9)], (196, 150, 84), None, False)
    c.px([(x + 11, y - 13), (x + 12, y - 13), (x + 11, y - 12)], (240, 208, 136))
    c.px([(x + 13, y - 11)], (110, 78, 40))


def frame(i):
    deg, fingers, th = POSES[i]
    c = Cv(W, H)
    h = Hand(c, WRIST, deg, "back", K)
    if fingers:
        for f, (sp, cv, ln) in zip((3, 2, 1, 0), fingers):
            h.finger(f, sp, cv, ln)
        h.palm()
        h.thumb(th)
    else:
        h.palm()
        for f in (3, 2, 1, 0):
            h.curled(f)
        h.thumb(th, (4.6, 4.2, 3.6, 3.0))
    sleeve_long(c)
    # 整条外面一圈深色边，和包里别的东西一样，压在棕色的布上才看得清
    c.im.paste((0, 0, 0, 0), (0, H - 4, W, H))        # offset 会从另一头绕回来，底下留空
    a = c.im.getchannel("A")
    ring = a
    for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ring = ImageChops.lighter(ring, ImageChops.offset(a, ox, oy))
    out = Image.new("RGBA", c.im.size, (0, 0, 0, 0))
    out.paste((30, 20, 26, 255), (0, 0), ring)
    out.alpha_composite(c.im)
    out.paste((0, 0, 0, 0), (0, H - 4, W, H))
    return out


def main():
    im = Image.new("RGBA", (W * len(POSES), H))
    for i in range(len(POSES)):
        im.paste(frame(i), (W * i, 0))
    im.save(OUT / "reach.png")


if __name__ == "__main__":
    main()
