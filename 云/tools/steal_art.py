"""偷窃小游戏（scripts/steal.gd）用的图，除了立绘（立绘在 tools/steal_portrait_art.py）。以后改图只改这个文件。

    python tools/steal_art.py

作者 12-23：「所有的内容都需要精致一点，而不是一个普通的低分辨率小游戏……真正的像素」
→ 全部按 960×540 的密度重画（游戏坐标 × 2），steal.gd 里按 0.5 画。只用 PIL，不缩放、不抗锯齿。

输出 art/steal/：
  bag_inside.png   592×360  背包里面。画的就是游戏里的朝向（开口在下边），不用再上下翻。
                   两条皮带挡板也画在上面，位置照 DIVIDERS（和 steal.gd 一样，改一边要改另一边）。
  glove.png        3 帧 × 40×44  卡通手套，朝上：张开 / 半握 / 握拳。转轴 (20, 14)
  sleeve.png       14×32  袖管（steal.gd 切成薄片顺着手臂铺，上下能接上）
  item_*.png       六件东西，是原来图标的两倍大小（碰撞半径不变）
  panel_side.png   168×360  左右两块面板    frame_top.png 944×152 立绘的框（中间透明）
  slot.png 44×44   key.png / key_wide.png 键帽   watch.png 72×80 怀表   gauge.png 32×148 蓄力管
  zip_tooth_a/b.png 6×8   zip_slider.png 22×28
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "art/steal"
AREA = (92, 84, 296, 180)
DIVIDERS = [(312, 84, 5, 89), (104, 153, 64, 5)]

LIN = [(27, 19, 29), (38, 27, 37), (50, 36, 46), (64, 47, 56), (84, 63, 68)]
LEA = [(48, 28, 28), (82, 50, 38), (122, 76, 48), (164, 108, 64), (206, 154, 96)]
BR = [(68, 46, 32), (122, 86, 42), (186, 138, 62), (232, 190, 102), (252, 232, 168)]
TEAL = [(6, 12, 14), (10, 20, 21), (16, 30, 30), (28, 48, 45), (52, 80, 71), (92, 124, 106)]
STEEL = [(38, 38, 52), (72, 74, 90), (116, 120, 134), (164, 170, 178), (220, 226, 226)]


def new(w, h, c=(0, 0, 0, 0)):
    im = Image.new("RGBA", (w, h), c if len(c) == 4 else c + (255,))
    return im, ImageDraw.Draw(im)


def grow_paint(im, art, pal, at=(0, 0)):
    for y, row in enumerate(art):
        for x, ch in enumerate(row):
            if ch in pal:
                im.putpixel((at[0] + x, at[1] + y), pal[ch] + (255,))


def rivet(d, x, y, r=2):
    d.ellipse([x - r, y - r, x + r, y + r], fill=BR[1])
    d.ellipse([x - r, y - r, x + r - 1, y + r - 1], fill=BR[2])
    d.point((x - 1, y - 1), fill=BR[4])


# ================================================================ 背包里面
def bag():
    w, h = AREA[2] * 2, AREA[3] * 2
    im, d = new(w, h, LIN[1])
    px = im.load()
    # 光从下边的开口照进来：一层一层的整块色阶，边缘顺着布纹断开
    for y in range(h):
        for x in range(w):
            r = math.hypot((x - w / 2) / 1.35, (y - h - 10))
            r += 7 * math.sin(x * 0.045 + y * 0.02) + 4 * math.sin(y * 0.11 - x * 0.03)
            r += 5 if ((x + y) // 3) % 2 else 0
            k = 3 if r < 96 else (2 if r < 214 else (1 if r < 330 else 0))
            px[x, y] = LIN[k] + (255,)
    # 绗缝：菱形格的线 + 交点的小针脚（内衬是夹棉的）
    S = 44
    for y in range(h):
        for x in range(w):
            a, b = (x + y) % S, (x - y) % S
            if a == 0 or b == 0:
                if (y // 3) % 3 != 2:
                    c = px[x, y][:3]
                    px[x, y] = LIN[max(0, LIN.index(c) - 1)] + (255,)
            elif a == 1 or b == 1:
                c = px[x, y][:3]
                if (y // 3) % 3 != 2 and LIN.index(c) >= 1:
                    px[x, y] = LIN[min(4, LIN.index(c) + 1)] + (255,)
    # 软褶：几道从上边垂下来的布褶
    for x0, ln, lean in ((70, 90, 14), (188, 66, -10), (268, 104, 8), (420, 74, -12), (560, 120, -18)):
        for y in range(10, 10 + ln):
            x = int(x0 + lean * (y / ln) ** 2 + 3 * math.sin(y * 0.07))
            d.line([x, y, x + max(1, 4 - y * 4 // ln), y], fill=LIN[0])
            px[max(0, x - 1), y] = LIN[2] + (255,)
    # 内袋（左下）：布片 + 松紧口 + 商标
    d.rounded_rectangle([30, 206, 196, 330], 8, fill=LIN[0])
    d.rounded_rectangle([28, 202, 192, 326], 8, fill=LIN[2])
    for x in range(30, 190):
        for y in range(218, 324):
            if (x * 2 + y) % 14 < 1:
                px[x, y] = LIN[1] + (255,)
    d.rectangle([28, 204, 192, 216], fill=LIN[1])
    for x in range(30, 190, 5):
        d.line([x, 205, x, 215], fill=LIN[3]); d.line([x + 1, 206, x + 1, 215], fill=LIN[0])
    d.line([30, 203, 190, 203], fill=LIN[4])
    for x in range(34, 188, 6):
        d.line([x, 320, x + 3, 320], fill=LIN[4])
    for y in range(222, 320, 6):
        d.line([33, y, 33, y + 3], fill=LIN[4]); d.line([187, y, 187, y + 3], fill=LIN[4])
    d.rectangle([146, 290, 178, 306], fill=LEA[1]); d.rectangle([146, 290, 177, 305], outline=LEA[2])
    d.line([151, 296, 171, 296], fill=LEA[3]); d.line([151, 300, 164, 300], fill=LEA[3])
    # 右上角磨破补过一块
    d.polygon([(520, 262), (566, 256), (572, 300), (526, 306)], fill=LIN[3])
    d.line([(520, 262), (566, 256)], fill=LIN[4]); d.line([(526, 306), (572, 300)], fill=LIN[0], width=2)
    for k in range(7):
        d.line([522 + k * 7, 258 - k, 523 + k * 7, 264 - k], fill=LEA[3]); d.line([528 + k * 7, 302 - k, 529 + k * 7, 308 - k], fill=LEA[3])
    # 碎屑
    r = random.Random(4)
    for _ in range(70):
        x, y = r.randint(16, w - 16), r.randint(int(h * 0.55), h - 14)
        px[x, y] = r.choice((LIN[4], LIN[3], LEA[1])) + (255,)
    # 上边、两边往里的影子
    for y in range(8, 20):
        for x in range(8, w - 8):
            if y < 13 or (x // 4 + y) % 2 == 0 and y < 16:
                px[x, y] = LIN[0] + (255,)
    # 皮包边：12 像素宽，双排缝线，四角铜包角
    for i in range(10):
        c = [LEA[0], LEA[2], LEA[3], LEA[2], LEA[2], LEA[2], LEA[1], LEA[1], LEA[0], LIN[0]][i]
        d.rectangle([i, i, w - 1 - i, h - 1 - i], outline=c)
    r = random.Random(8)
    for _ in range(240):                                    # 皮子的磨痕
        side = r.randint(0, 3)
        t, l, o = r.random(), r.randint(3, 9), r.randint(2, 7)
        c = r.choice((LEA[1], LEA[3]))
        if side < 2:
            x, y = int(t * (w - 10)), o if side == 0 else h - 1 - o
            d.line([x, y, x + l, y], fill=c)
        else:
            y, x = int(t * (h - 10)), o if side == 2 else w - 1 - o
            d.line([x, y, x, y + l], fill=c)
    for x in range(14, w - 14, 7):
        for y in (5, h - 6):
            d.line([x, y, x + 3, y], fill=LEA[4]); d.line([x, y + 1, x + 3, y + 1], fill=LEA[0])
    for y in range(14, h - 14, 7):
        for x in (5, w - 6):
            d.line([x, y, x, y + 3], fill=LEA[4]); d.line([x + 1, y, x + 1, y + 3], fill=LEA[0])
    for cx, cy, sx, sy in ((0, 0, 1, 1), (w - 1, 0, -1, 1), (0, h - 1, 1, -1), (w - 1, h - 1, -1, -1)):
        d.polygon([(cx, cy), (cx + 25 * sx, cy), (cx + 25 * sx, cy + 8 * sy), (cx + 8 * sx, cy + 25 * sy), (cx, cy + 25 * sy)], fill=BR[1])
        d.polygon([(cx + sx, cy + sy), (cx + 23 * sx, cy + sy), (cx + 23 * sx, cy + 6 * sy), (cx + 6 * sx, cy + 23 * sy), (cx + sx, cy + 23 * sy)], fill=BR[2])
        d.line([(cx + 2 * sx, cy + 2 * sy), (cx + 21 * sx, cy + 2 * sy)], fill=BR[3])
        d.line([(cx + 2 * sx, cy + 2 * sy), (cx + 2 * sx, cy + 21 * sy)], fill=BR[3])
        rivet(d, cx + 7 * sx, cy + 7 * sy); rivet(d, cx + 18 * sx, cy + 4 * sy, 1); rivet(d, cx + 4 * sx, cy + 18 * sy, 1)
    for k, (rx, ry, rw, rh) in enumerate(DIVIDERS):
        strap(d, (rx - AREA[0]) * 2, (ry - AREA[1]) * 2, rw * 2, rh * 2)
    return im


def strap(d, x, y, w, h):
    """皮带：10 像素宽，边和挡板的碰撞框严格对齐；影子落在右下。"""
    d.rectangle([x + 4, y + 4, x + w + 3, y + h + 3], fill=LIN[0])
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=LEA[2])
    if h > w:
        for i, c in enumerate((LEA[3], LEA[4], LEA[3], LEA[2], LEA[2], LEA[2], LEA[2], LEA[1], LEA[1], LEA[0])):
            d.line([x + i, y, x + i, y + h - 1], fill=c)
        for yy in range(y + 14, y + h - 14, 7):
            d.line([x + 2, yy, x + 2, yy + 3], fill=LEA[0]); d.line([x + 7, yy, x + 7, yy + 3], fill=LEA[4])
        for yy in range(y + 60, y + h - 20, 18):                # 扣眼
            d.rectangle([x + 4, yy, x + 5, yy + 2], fill=LEA[0]); d.point((x + 5, yy + 3), fill=LEA[4])
        d.rectangle([x, y + h - 2, x + w - 1, y + h - 1], fill=LEA[0])
        by = y + 34
        d.rectangle([x - 4, by, x + w + 3, by + 15], fill=BR[1]); d.rectangle([x - 3, by + 1, x + w + 1, by + 13], fill=BR[2])
        d.line([x - 3, by + 1, x + w + 1, by + 1], fill=BR[4]); d.line([x - 3, by + 1, x - 3, by + 13], fill=BR[3])
        d.rectangle([x + 1, by + 4, x + w - 2, by + 11], fill=LEA[1]); d.rectangle([x + 4, by + 3, x + 5, by + 13], fill=BR[3])
        rivet(d, x + 4, y + h - 8); rivet(d, x + 4, y + 14)
    else:
        for i, c in enumerate((LEA[4], LEA[3], LEA[3], LEA[2], LEA[2], LEA[2], LEA[2], LEA[1], LEA[1], LEA[0])):
            d.line([x, y + i, x + w - 1, y + i], fill=c)
        for xx in range(x + 14, x + w - 14, 7):
            d.line([xx, y + 2, xx + 3, y + 2], fill=LEA[1]); d.line([xx, y + 7, xx + 3, y + 7], fill=LEA[4])
        d.rectangle([x, y, x + 1, y + h - 1], fill=LEA[1]); d.rectangle([x + w - 2, y, x + w - 1, y + h - 1], fill=LEA[0])
        rivet(d, x + 7, y + 4); rivet(d, x + w - 8, y + 4)
        bx = x + w // 2 - 8
        d.rectangle([bx, y - 3, bx + 15, y + h + 2], fill=BR[1]); d.rectangle([bx + 1, y - 2, bx + 13, y + h], fill=BR[2])
        d.line([bx + 1, y - 2, bx + 13, y - 2], fill=BR[4]); d.rectangle([bx + 4, y + 1, bx + 11, y + h - 2], fill=LEA[1])
        d.rectangle([bx + 3, y + 4, bx + 13, y + 5], fill=BR[3])


# ================================================================ 手套
G = {"o": (42, 28, 38), "d": (124, 112, 122), "s": (178, 168, 164), "w": (226, 218, 200), "l": (250, 244, 226)}


def blob(im, pts_w, r, c):
    d = ImageDraw.Draw(im)
    for (x0, y0), (x1, y1) in zip(pts_w, pts_w[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) * 2 + 1
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            d.ellipse([round(x - r), round(y - r), round(x + r), round(y + r)], fill=c + (255,))


def limb(im, pts, r):
    """一根手指：深边 → 暗面 → 亮面 → 高光。"""
    blob(im, pts, r + 1, G["o"])
    blob(im, pts, r, G["s"])
    blob(im, [(x - 1, y - 0.5) for x, y in pts], r - 1, G["w"])
    x, y = pts[-1]
    ImageDraw.Draw(im).line([round(x - r + 1), round(y), round(x - r + 1), round(y + 3)], fill=G["l"] + (255,))


def glove(k):
    im, d = new(40, 44)
    if k == 0:
        fingers = [[(13, 20), (9, 5)], [(20, 19), (20, 3)], [(27, 20), (31, 6)]]
        thumb = [(12, 26), (4, 19)]
    elif k == 1:
        fingers = [[(13, 20), (10, 10), (13, 9)], [(20, 19), (20, 8), (21, 9)], [(27, 20), (30, 10), (27, 10)]]
        thumb = [(12, 27), (6, 20), (9, 17)]
    else:
        fingers = [[(12, 20), (12, 14)], [(20, 19), (20, 13)], [(28, 20), (28, 14)]]
        thumb = [(11, 27), (10, 22), (17, 21)]
    for f in fingers:
        limb(im, f, 4)
    d.ellipse([7, 14, 33, 35], fill=G["o"]); d.ellipse([8, 15, 32, 34], fill=G["s"])
    d.ellipse([8, 15, 28, 31], fill=G["w"])
    d.arc([10, 17, 28, 32], 170, 250, fill=G["l"])
    if k == 2:                                             # 握拳：指节压在掌心上
        for x in (12, 20, 28):
            d.ellipse([x - 4, 13, x + 4, 22], fill=G["o"]); d.ellipse([x - 3, 13, x + 3, 20], fill=G["w"])
            d.line([x - 1, 14, x + 1, 14], fill=G["l"]); d.line([x + 2, 16, x + 2, 19], fill=G["s"])
    else:                                                  # 手背三道车线
        for x in (15, 20, 25):
            d.line([x, 20, x + (x - 20) // 5, 26], fill=G["d"]); d.line([x + 1, 20, x + 1 + (x - 20) // 5, 26], fill=G["l"])
    limb(im, thumb, 3)
    d.rounded_rectangle([9, 31, 31, 38], 3, fill=G["o"]); d.rounded_rectangle([10, 32, 30, 37], 2, fill=G["w"])
    d.line([11, 36, 29, 36], fill=G["s"]); d.line([24, 33, 28, 33], fill=G["s"]); d.line([12, 33, 18, 33], fill=G["l"])
    d.rectangle([12, 39, 28, 43], fill=(52, 42, 70)); d.line([12, 39, 12, 43], fill=(26, 20, 38)); d.line([28, 39, 28, 43], fill=(26, 20, 38))
    d.rectangle([14, 39, 18, 43], fill=(84, 70, 104)); d.line([13, 41, 27, 41], fill=(38, 30, 54))
    return im


def sleeve():
    """布袖子的一段：横着看是圆的（亮面偏左），每隔 16 像素一道软褶。steal.gd 一片一片顺着手臂铺。"""
    im, d = new(14, 32)
    for x, c in enumerate(((26, 20, 38), (52, 42, 70), (70, 57, 90), (92, 77, 112), (100, 85, 120), (84, 70, 104), (70, 57, 90), (60, 49, 80),
                           (60, 49, 80), (52, 42, 70), (52, 42, 70), (42, 34, 58), (38, 30, 54), (26, 20, 38))):
        d.line([x, 0, x, 31], fill=c)
    for y0, a, b in ((5, 2, 8), (13, 6, 12), (21, 1, 6), (28, 5, 11)):
        d.line([a, y0, b, y0 + 2], fill=(38, 30, 54)); d.line([a, y0 + 1, b, y0 + 3], fill=(92, 77, 112) if a < 5 else (70, 57, 90))
    return im


# ================================================================ 东西（照原图标的样子和颜色，细节翻倍）
def it_card():
    im, d = new(28, 18)
    d.rounded_rectangle([0, 0, 27, 17], 2, fill=(62, 88, 80)); d.rounded_rectangle([0, 0, 26, 16], 2, fill=(142, 170, 154))
    d.rectangle([1, 0, 25, 1], fill=(196, 214, 198)); d.line([0, 2, 0, 14], fill=(196, 214, 198))
    d.rectangle([1, 9, 26, 11], fill=(198, 124, 58)); d.line([1, 9, 26, 9], fill=(232, 164, 88))
    d.rectangle([3, 3, 8, 7], fill=(232, 182, 90)); d.line([3, 5, 8, 5], fill=(166, 112, 54)); d.line([5, 3, 5, 7], fill=(166, 112, 54)); d.point((3, 3), fill=(255, 236, 176))
    for x, l in ((12, 5), (18, 6)):
        d.line([x, 4, x + l, 4], fill=(78, 108, 98))
    d.line([12, 6, 20, 6], fill=(100, 130, 118)); d.line([4, 13, 12, 13], fill=(100, 130, 118)); d.rectangle([18, 13, 23, 14], fill=(172, 150, 164))
    return im


def it_bottle():
    im, d = new(18, 27)
    d.rectangle([6, 0, 11, 4], fill=(70, 50, 48)); d.rectangle([6, 0, 9, 3], fill=(126, 88, 64)); d.point((7, 1), fill=(170, 126, 88))
    d.rectangle([5, 4, 12, 8], fill=(126, 160, 178)); d.rectangle([6, 4, 8, 8], fill=(216, 234, 234))
    d.rounded_rectangle([0, 8, 17, 26], 3, fill=(82, 116, 144)); d.rounded_rectangle([1, 9, 15, 25], 3, fill=(136, 172, 190))
    d.rectangle([2, 12, 15, 24], fill=(74, 120, 156)); d.line([2, 12, 15, 12], fill=(186, 216, 222)); d.rectangle([12, 13, 15, 24], fill=(52, 88, 124))
    d.line([2, 10, 2, 22], fill=(228, 242, 240)); d.line([3, 10, 4, 10], fill=(228, 242, 240))
    d.rectangle([4, 15, 13, 21], fill=(226, 196, 138)); d.line([4, 15, 13, 15], fill=(250, 228, 178)); d.line([13, 16, 13, 21], fill=(176, 140, 96))
    d.line([6, 18, 8, 17], fill=(74, 78, 104)); d.line([8, 17, 11, 18], fill=(74, 78, 104)); d.line([6, 20, 10, 20], fill=(140, 110, 90))
    return im


def it_box():
    im, d = new(32, 22)
    W = [(56, 32, 30), (96, 58, 40), (138, 88, 56), (184, 126, 74), (222, 170, 108)]
    d.rounded_rectangle([0, 0, 26, 9], 2, fill=W[1]); d.rectangle([2, 1, 24, 6], fill=W[2]); d.line([2, 0, 24, 0], fill=W[4])
    d.rectangle([4, 3, 22, 5], fill=(206, 126, 56)); d.line([4, 3, 22, 3], fill=(240, 172, 90))
    d.rectangle([1, 8, 25, 12], fill=(30, 22, 34))
    for x in range(3, 24, 3):
        d.rectangle([x, 9, x + 1, 11], fill=BR[3]); d.point((x, 9), fill=BR[4])
    d.rectangle([0, 12, 26, 21], fill=W[1]); d.rectangle([1, 12, 24, 20], fill=W[2]); d.line([1, 12, 24, 12], fill=W[3])
    d.rectangle([4, 15, 21, 18], outline=W[3]); d.line([6, 17, 19, 17], fill=W[1]); d.rectangle([12, 14, 14, 17], fill=BR[2]); d.point((13, 15), fill=W[0])
    for x, y in ((1, 1), (25, 1), (1, 20), (25, 20)):
        d.point((x, y), fill=BR[3])
    d.line([27, 16, 30, 16], fill=BR[2]); d.line([30, 16, 30, 19], fill=BR[2]); d.rectangle([29, 19, 31, 21], fill=BR[3]); d.point((29, 19), fill=BR[4])
    return im


def it_stone():
    im, d = new(26, 17)
    S = [(42, 58, 88), (66, 92, 126), (96, 130, 162), (142, 176, 196), (208, 230, 232)]
    d.polygon([(5, 2), (12, 0), (19, 1), (24, 6), (25, 10), (20, 15), (11, 16), (4, 14), (0, 9)], fill=S[1])
    d.polygon([(5, 2), (12, 0), (19, 1), (16, 6), (8, 7)], fill=S[3]); d.polygon([(5, 2), (8, 7), (4, 13), (0, 9)], fill=S[2])
    d.polygon([(8, 7), (16, 6), (20, 10), (12, 13), (4, 13)], fill=S[2]); d.polygon([(4, 14), (12, 13), (20, 10), (25, 10), (20, 15), (11, 16)], fill=S[0])
    d.line([(8, 7), (16, 6), (19, 2)], fill=S[4]); d.line([(6, 3), (11, 1)], fill=S[4]); d.line([(16, 6), (20, 10)], fill=S[1])
    d.line([(9, 10), (13, 9)], fill=S[4]); d.point((10, 4), fill=(255, 255, 250))
    return im


def it_bell():
    im, d = new(30, 30)
    B = [(84, 44, 34), (136, 76, 42), (190, 118, 56), (228, 160, 82), (252, 214, 146)]
    d.arc([8, 0, 16, 8], 180, 0, fill=STEEL[1], width=2)
    d.polygon([(9, 5), (15, 5), (18, 10), (20, 19), (24, 23), (0, 23), (4, 19), (6, 10)], fill=B[2])
    d.polygon([(14, 5), (16, 6), (18, 10), (20, 19), (24, 23), (16, 23), (15, 12)], fill=B[1])
    d.polygon([(9, 7), (11, 6), (10, 16), (7, 20), (6, 19), (7, 11)], fill=B[3]); d.line([(9, 8), (8, 16)], fill=B[4])
    d.line([5, 17, 19, 17], fill=B[1]); d.line([6, 16, 14, 16], fill=B[3])
    d.rectangle([0, 22, 24, 24], fill=B[1]); d.line([0, 22, 15, 22], fill=B[4]); d.line([1, 25, 23, 25], fill=B[0])
    d.ellipse([9, 24, 15, 29], fill=B[0]); d.ellipse([9, 24, 13, 28], fill=B[2])
    d.line([(20, 18), (24, 20)], fill=(200, 186, 160)); d.rectangle([21, 21, 28, 28], fill=(166, 122, 72)); d.rectangle([21, 21, 27, 27], fill=(236, 206, 146))
    d.ellipse([23, 23, 25, 25], fill=(90, 70, 74))
    return im


def it_spring():
    im, d = new(34, 21)
    for r in (10, 7, 4):
        d.ellipse([10 - r, 10 - r, 10 + r, 10 + r], outline=STEEL[1], width=2)
        d.arc([10 - r, 10 - r, 10 + r, 10 + r], 150, 300, fill=STEEL[3], width=2)
        d.arc([10 - r, 10 - r, 10 + r, 10 + r], 200, 240, fill=STEEL[4], width=1)
    d.rectangle([9, 9, 11, 11], fill=STEEL[0]); d.point((10, 9), fill=STEEL[3])
    d.line([(13, 19), (28, 18), (31, 15), (31, 12)], fill=STEEL[1], width=2); d.line([(13, 18), (27, 17), (30, 14)], fill=STEEL[3])
    for p in ((3, 5), (4, 4), (16, 17), (15, 18), (18, 8)):
        d.point(p, fill=(186, 104, 56))
    return im


# ================================================================ 面板
def panel(w, h, hole=False):
    im, d = new(w, h, TEAL[1])
    if not hole:
        r = random.Random(w)
        for y in range(8, h - 8):                          # 旧漆木板：竖纹
            for x in range(8, w - 8):
                if (x // 40) % 2:
                    im.putpixel((x, y), (12, 23, 24, 255))
        for _ in range(w * h // 420):
            x, y, l = r.randint(8, w - 9), r.randint(8, h - 40), r.randint(6, 32)
            d.line([x, y, x, y + l], fill=TEAL[2] if r.random() < 0.6 else TEAL[0])
        for x in range(40, w - 10, 40):
            d.line([x, 8, x, h - 9], fill=TEAL[0]); d.line([x + 1, 8, x + 1, h - 9], fill=TEAL[2])
    for i, c in enumerate((TEAL[0], TEAL[4], TEAL[5], TEAL[4], TEAL[3], TEAL[3], TEAL[0], TEAL[0])):
        d.rectangle([i, i, w - 1 - i, h - 1 - i], outline=c)
    r = random.Random(w + 1)
    for _ in range((w + h) // 7):                          # 边框磕碰
        x, y = r.randint(10, w - 20), r.choice((2, h - 3))
        d.line([x, y, x + r.randint(2, 7), y], fill=TEAL[3])
    for cx, cy, sx, sy in ((0, 0, 1, 1), (w - 1, 0, -1, 1), (0, h - 1, 1, -1), (w - 1, h - 1, -1, -1)):
        d.polygon([(cx, cy), (cx + 17 * sx, cy), (cx + 17 * sx, cy + 6 * sy), (cx + 6 * sx, cy + 17 * sy), (cx, cy + 17 * sy)], fill=BR[1])
        d.polygon([(cx + sx, cy + sy), (cx + 15 * sx, cy + sy), (cx + 15 * sx, cy + 4 * sy), (cx + 4 * sx, cy + 15 * sy), (cx + sx, cy + 15 * sy)], fill=BR[2])
        d.line([(cx + 2 * sx, cy + 2 * sy), (cx + 13 * sx, cy + 2 * sy)], fill=BR[3]); rivet(d, cx + 6 * sx, cy + 6 * sy)
    if hole:
        im.paste((0, 0, 0, 0), (8, 8, w - 8, h - 8))
        for x in range(8, w - 8):                          # 框内沿的投影
            im.putpixel((x, 8), (0, 4, 8, 150)); im.putpixel((x, 9), (0, 4, 8, 90))
        for cx, sx in ((8, 1), (w - 9, -1)):
            for cy, sy in ((8, 1), (h - 9, -1)):
                for k in range(8):
                    for j in range(8 - k):
                        im.putpixel((cx + k * sx, cy + j * sy), (BR[1] if k + j > 5 else BR[2]) + (255,))
    return im


def slot():
    im, d = new(44, 44, TEAL[0])
    d.rectangle([0, 0, 43, 43], outline=TEAL[4]); d.rectangle([1, 1, 42, 42], outline=TEAL[3]); d.line([2, 2, 41, 2], fill=(3, 7, 9)); d.line([2, 3, 41, 3], fill=(3, 7, 9))
    d.rectangle([4, 4, 39, 39], fill=TEAL[1]); d.line([4, 40, 41, 40], fill=TEAL[3])
    for x, y in ((0, 0), (43, 0), (0, 43), (43, 43)):
        d.point((x, y), fill=BR[2])
    for x in range(8, 36, 6):
        d.line([x, 35, x + 2, 35], fill=TEAL[2])
    return im


def key(w):
    im, d = new(w, 30)
    d.rounded_rectangle([0, 2, w - 1, 29], 4, fill=(30, 26, 34)); d.rounded_rectangle([1, 1, w - 2, 26], 4, fill=(120, 110, 106))
    d.rounded_rectangle([3, 1, w - 4, 22], 3, fill=(202, 192, 170)); d.line([6, 1, w - 7, 1], fill=(240, 232, 208)); d.line([3, 5, 3, 18], fill=(228, 218, 194))
    d.line([6, 24, w - 7, 24], fill=(92, 82, 86))
    return im


def watch():
    im, d = new(72, 80)
    d.arc([27, 0, 45, 16], 0, 360, fill=BR[1], width=3); d.arc([28, 1, 43, 14], 170, 280, fill=BR[3], width=2)
    d.rectangle([32, 9, 40, 16], fill=BR[2]); d.line([33, 10, 33, 15], fill=BR[4]); d.line([36, 10, 36, 15], fill=BR[1]); d.line([39, 10, 39, 15], fill=BR[1])
    c = (36, 46)
    for r, k in ((33, BR[0]), (32, BR[1]), (31, BR[2]), (28, BR[1]), (27, TEAL[0])):
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=k)
    d.arc([c[0] - 31, c[1] - 31, c[0] + 31, c[1] + 31], 190, 290, fill=BR[4], width=2)
    d.arc([c[0] - 30, c[1] - 30, c[0] + 30, c[1] + 30], 20, 100, fill=BR[1], width=2)
    d.ellipse([c[0] - 26, c[1] - 26, c[0] + 26, c[1] + 26], fill=TEAL[1])
    for k in range(12):
        a = k * math.tau / 12
        for r in ((21, 22, 23, 24) if k % 3 == 0 else (23, 24)):
            d.point((round(c[0] + r * math.sin(a)), round(c[1] - r * math.cos(a))), fill=BR[3] if k % 3 == 0 else TEAL[5])
    return im


def gauge():
    im, d = new(32, 148)
    d.rounded_rectangle([5, 6, 26, 141], 5, fill=BR[0]); d.rounded_rectangle([6, 7, 24, 140], 5, fill=BR[2]); d.line([7, 12, 7, 134], fill=BR[4]); d.line([24, 12, 24, 134], fill=BR[1])
    d.rectangle([10, 14, 21, 133], fill=(5, 9, 11)); d.line([21, 14, 21, 133], fill=TEAL[3])
    for y0 in (0, 134):
        d.rounded_rectangle([1, y0, 30, y0 + 13], 3, fill=BR[1]); d.rounded_rectangle([2, y0 + 1, 28, y0 + 11], 3, fill=BR[2]); d.line([4, y0 + 1, 26, y0 + 1], fill=BR[4])
        rivet(d, 7, y0 + 7); rivet(d, 24, y0 + 7)
    for k in range(1, 10):
        y = 133 - k * 12
        d.line([27, y, 31 if k == 5 else 29, y], fill=BR[3])
    return im


def tooth(top):
    im, d = new(6, 8)
    d.rectangle([0, 0, 4, 7], fill=BR[1]); d.rectangle([0, 0, 3, 5], fill=BR[2]); d.line([0, 0, 3, 0], fill=BR[4]); d.line([0, 1, 0, 5], fill=BR[3])
    d.rectangle([1, 6 if top else 3, 2, 7 if top else 4], fill=BR[1])
    return im


def slider():
    im, d = new(22, 28)
    d.rounded_rectangle([1, 2, 15, 24], 4, fill=BR[0]); d.rounded_rectangle([2, 3, 14, 22], 4, fill=BR[2])
    d.line([4, 3, 12, 3], fill=BR[4]); d.line([2, 6, 2, 19], fill=BR[3]); d.line([14, 6, 14, 20], fill=BR[1])
    d.rectangle([6, 8, 10, 17], fill=BR[1]); d.rectangle([7, 9, 9, 16], fill=BR[3])
    d.rounded_rectangle([10, 10, 21, 16], 2, fill=BR[1]); d.rounded_rectangle([10, 10, 20, 15], 2, fill=BR[3]); d.rectangle([15, 12, 18, 13], fill=BR[0])
    return im


def pebble():
    im, d = new(18, 14)
    d.ellipse([0, 0, 17, 13], fill=(66, 66, 72)); d.ellipse([0, 0, 15, 11], fill=(112, 112, 112)); d.ellipse([2, 1, 10, 6], fill=(152, 152, 146)); d.line([4, 2, 7, 2], fill=(200, 200, 190))
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    g = Image.new("RGBA", (120, 44))
    for k in range(3):
        g.paste(glove(k), (40 * k, 0))
    for n, im in {"bag_inside": bag(), "glove": g, "sleeve": sleeve(), "item_commute_card": it_card(), "item_river_water": it_bottle(),
                  "item_music_box": it_box(), "item_blue_stone": it_stone(), "item_copper_bell": it_bell(), "item_spring": it_spring(),
                  "panel_side": panel(168, 360), "frame_top": panel(944, 152, True), "slot": slot(), "key": key(32), "key_wide": key(104),
                  "watch": watch(), "gauge": gauge(), "zip_tooth_a": tooth(True), "zip_tooth_b": tooth(False), "zip_slider": slider(),
                  "pebble": pebble()}.items():
        im.save(OUT / (n + ".png"))


if __name__ == "__main__":
    main()
