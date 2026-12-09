"""偷窃原型（scripts/steal.gd）用的图。以后改图只改这个文件。

    python3 tools/steal_art.py [--preview 目录]

输出 art/steal/：
  bag_inside.png  296×180：背包里面（深色衬布 + 斜纹 + 上沿往里的阴影 + 一圈缝线 + 皮革包边），
                  隔层皮带也画在上面——位置必须和 steal.gd 的 AREA / DIVIDERS 一致（改一边要改另一边）。
                  12-09 起 steal.gd 把这张图上下翻着画（手从包底伸进来）：steal.gd 的 DIVIDERS 是翻过的 y，
                  换算 y_游戏 = 84 + 264 - y_这里（下面 DIVIDERS 还是没翻的）。
  （钩爪 claw.png 已经不用了：steal.gd 里换成了代码画的卡通手套。）
  zip_tooth_a/b.png  3×4：拉链齿（黄铜，上排 / 下排各一种）。
  zip_slider.png  11×14：拉头。
  claw.png        7×7：钩爪（朝下）。
  pebble.png      9×7：石子图标。
颜色取自背包重画（docs/背包重画预览.png）的帆布 / 皮带 / 黄铜扣。
--preview：另外拼一张 4 倍的整屏示意图（不进游戏，只给人看）。
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "art/steal"

AREA = (92, 84, 296, 180)                      # 和 steal.gd 一致
DIVIDERS = [(312, 175, 5, 89), (104, 190, 64, 5)]

# 衬布（包里面，暗紫褐）
LIN_D = (31, 23, 29)
LIN = (39, 29, 36)
LIN_L = (45, 34, 41)
STITCH = (92, 70, 66)
# 皮革（背包皮带）
LEA_D = (94, 60, 38)
LEA = (138, 90, 54)
LEA_L = (176, 122, 72)
LEA_S = (214, 170, 112)
# 黄铜
BR_D = (122, 92, 40)
BR = (196, 154, 72)
BR_L = (236, 206, 120)
# 金属（钩爪）
ME_D = (86, 90, 98)
ME = (150, 156, 164)
ME_L = (206, 212, 218)


def bag() -> Image.Image:
    w, h = AREA[2], AREA[3]
    im = Image.new("RGBA", (w, h), LIN + (255,))
    px = im.load()
    for y in range(h):
        for x in range(w):
            c = LIN
            if (x + y) % 6 == 0 and y % 2 == 0:   # 斜纹（稀一点，远看是布不是噪点）
                c = LIN_L
            elif (x - y) % 9 == 0 and y % 3 == 0:
                c = LIN_D
            # 上沿往里的阴影（包口那边暗）：有序抖动
            depth = y / 40.0
            if depth < 1.0:
                bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]][y % 4][x % 4] / 16.0
                if bayer > depth:
                    c = LIN_D
            # 四角更暗一点
            if min(x, w - 1 - x) < 10 and min(y, h - 1 - y) < 10 and (x + y) % 2 == 0:
                c = LIN_D
            px[x, y] = c + (255,)
    d = ImageDraw.Draw(im)
    # 皮革包边（3 像素）
    for i, c in enumerate([LEA_D, LEA, LEA_D]):
        d.rectangle([i, i, w - 1 - i, h - 1 - i], outline=c + (255,))
    d.line([(1, 1), (w - 2, 1)], fill=LEA_L + (255,))
    # 缝线：包边往里 5 像素，两点一空
    for x in range(6, w - 6):
        if x % 3 != 2:
            px[x, 5] = STITCH + (255,)
            px[x, h - 6] = STITCH + (255,)
    for y in range(6, h - 6):
        if y % 3 != 2:
            px[5, y] = STITCH + (255,)
            px[w - 6, y] = STITCH + (255,)
    # 隔层皮带
    for (rx, ry, rw, rh) in DIVIDERS:
        x0, y0 = rx - AREA[0], ry - AREA[1]
        x1, y1 = x0 + rw - 1, min(y0 + rh - 1, h - 1)
        d.rectangle([x0 + 1, y0 + 1, x1 + 1, y1 + 1], fill=LIN_D + (255,))   # 落在衬布上的影子
        d.rectangle([x0, y0, x1, y1], fill=LEA + (255,))
        d.line([(x0, y0), (x1, y0)], fill=LEA_L + (255,))
        d.line([(x0, y0), (x0, y1)], fill=LEA_L + (255,))
        d.line([(x1, y0), (x1, y1)], fill=LEA_D + (255,))
        d.line([(x0, y1), (x1, y1)], fill=LEA_D + (255,))
        if rw > rh:     # 横的：中间一排缝线
            yy = y0 + rh // 2
            for x in range(x0 + 2, x1 - 1, 3):
                px[x, yy] = LEA_S + (255,)
        else:
            xx = x0 + rw // 2
            for y in range(y0 + 2, y1 - 1, 3):
                px[xx, y] = LEA_S + (255,)
        # 铆钉
        for (ex, ey) in ([(x0 + 1, y0 + 1)] if rw <= rh else [(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)]):
            px[ex, ey] = BR_L + (255,)
    return im


def tooth(top: bool) -> Image.Image:
    im = Image.new("RGBA", (3, 4), (0, 0, 0, 0))
    px = im.load()
    rows = [BR_L, BR, BR, BR_D] if top else [BR_L, BR, BR, BR_D]
    for y in range(4):
        for x in range(3):
            c = rows[y]
            if x == 2:
                c = BR_D
            px[x, y] = c + (255,)
    if not top:
        px[1, 3] = BR + (255,)
    return im


def slider() -> Image.Image:
    im = Image.new("RGBA", (11, 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([1, 2, 7, 11], fill=BR + (255,))
    d.line([(1, 2), (7, 2)], fill=BR_L + (255,))
    d.line([(1, 2), (1, 11)], fill=BR_L + (255,))
    d.line([(7, 3), (7, 11)], fill=BR_D + (255,))
    d.line([(2, 11), (7, 11)], fill=BR_D + (255,))
    # 拉片
    d.rectangle([7, 5, 10, 8], fill=BR_D + (255,))
    d.line([(8, 6), (9, 6)], fill=BR_L + (255,))
    d.point((4, 6), fill=BR_D + (255,))
    return im


def claw() -> Image.Image:
    im = Image.new("RGBA", (7, 7), (0, 0, 0, 0))
    px = im.load()
    pts = {(3, 0): ME_L, (3, 1): ME, (2, 2): ME_L, (3, 2): ME, (4, 2): ME_D,
           (1, 3): ME_L, (5, 3): ME_D, (0, 4): ME_L, (6, 4): ME_D, (0, 5): ME, (6, 5): ME_D,
           (1, 6): ME_D, (5, 6): ME_D}
    for (x, y), c in pts.items():
        px[x, y] = c + (255,)
    return im


def pebble() -> Image.Image:
    im = Image.new("RGBA", (9, 7), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, 8, 6], fill=(112, 112, 108, 255))
    d.ellipse([1, 1, 5, 3], fill=(150, 150, 142, 255))
    d.point((2, 1), fill=(190, 190, 180, 255))
    d.line([(2, 6), (6, 6)], fill=(70, 70, 68, 255))
    return im


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    bag().save(OUT / "bag_inside.png")
    tooth(True).save(OUT / "zip_tooth_a.png")
    tooth(False).save(OUT / "zip_tooth_b.png")
    slider().save(OUT / "zip_slider.png")
    claw().save(OUT / "claw.png")
    pebble().save(OUT / "pebble.png")
    if "--preview" in sys.argv:
        prev = Path(sys.argv[sys.argv.index("--preview") + 1])
        preview(prev)


def preview(dst: Path) -> None:
    """整屏示意图：照 steal.gd 的版面拼，看配色和比例（字、数字是摆样子的）。"""
    from PIL import ImageFont
    W, H = 480, 270
    im = Image.new("RGBA", (W, H), (11, 11, 14, 255))
    d = ImageDraw.Draw(im)
    ff = ROOT / "fonts/PixelFont_ui.ttf"
    font = ImageFont.truetype(str(ff if ff.exists() else ROOT / "fonts/PixelFont.ttf"), 14)
    text, dim, warn, ok = (223, 232, 226, 255), (143, 166, 154, 255), (224, 112, 90, 255), (143, 196, 162, 255)
    panel, edge, slot = (8, 15, 13, 255), (77, 102, 89, 255), (26, 41, 36, 255)
    def box(r, fill, out=edge):
        d.rectangle([r[0], r[1], r[0] + r[2] - 1, r[1] + r[3] - 1], fill=fill, outline=out)
    for r in [(92, 4, 296, 74), (4, 84, 84, 180), (392, 84, 84, 180)]:
        box(r, panel)
    im.alpha_composite(bag(), (AREA[0], AREA[1]))
    # 包口拉链
    ta, tb = tooth(True), tooth(False)
    d.rectangle([AREA[0], AREA[1] - 6, AREA[0] + AREA[2] - 1, AREA[1] - 2], fill=(46, 34, 40, 255))
    x, i = AREA[0], 0
    while x < AREA[0] + AREA[2] - 3:
        if abs(x - 240) > 12:
            im.alpha_composite(ta if i % 2 == 0 else tb, (x, AREA[1] - 5 + i % 2))
        x += 3
        i += 1
    d.rectangle([228, AREA[1] - 6, 251, AREA[1] - 2], fill=(11, 11, 14, 255))
    # 摊主 + 走神条
    v = Image.open(ROOT / "art/characters/vendor/vendor.png").convert("RGBA").crop((0, 0, 40, 52))
    im.alpha_composite(v, (240 - 16, 78 - 3 - 51))
    d.text((100, 9), "摊主", font=font, fill=dim)
    d.text((300, 23), "走神", font=font, fill=dim)
    d.rectangle([299, 39, 380, 46], fill=(30, 40, 36, 255))
    d.rectangle([300, 40, 300 + 52, 45], fill=ok)
    for yy in range(38, 49, 2):
        d.point((328, yy), fill=text)
    # 东西
    for icon, pos in [("forest_story/icon_blue_stone.png", (356, 246)), ("river_story/icon_river_water.png", (262, 214)),
                      ("river_story/icon_bell.png", (330, 128)), ("forest_story/icon_musicbox.png", (200, 246)),
                      ("forest_story/icon_spring.png", (130, 208))]:
        ic = Image.open(ROOT / "art" / icon).convert("RGBA")
        im.alpha_composite(ic, (pos[0] - ic.width // 2, pos[1] - ic.height // 2))
    # 激光（碰右墙反弹一小段）+ 钩爪
    d.line([(240, 89), (384, 203)], fill=(232, 96, 76, 210))
    d.line([(384, 203), (365, 218)], fill=(232, 96, 76, 110))
    im.alpha_composite(claw(), (237, 88))
    # 左：道具
    box((10, 92, 72, 34), slot)
    im.alpha_composite(pebble(), (15, 97))
    d.text((27, 93), "×3", font=font, fill=text)
    d.text((73, 94), "1", font=font, fill=dim)
    d.text((15, 109), "石子", font=font, fill=text)
    box((10, 132, 72, 34), slot)
    d.text((15, 133), "露脸", font=font, fill=text)
    d.text((73, 134), "2", font=font, fill=dim)
    for k, line in enumerate(["←→ 瞄准", "Shift 微调", "空格 发射"]):
        d.text((10, 174 + k * 15), line, font=font, fill=dim)
    # 右：倒计时、被发现、偷到
    big = ImageFont.truetype(font.path, 28)
    d.text((434, 88), "42", font=big, fill=text, anchor="mt")
    for k in range(3):
        box((418 + k * 12, 124, 8, 8), warn if k == 0 else slot)
    d.text((398, 140), "偷到", font=font, fill=dim)
    box((398, 158, 20, 20), slot)
    ic = Image.open(ROOT / "art/forest_story/icon_card.png").convert("RGBA")
    im.alpha_composite(ic, (408 - ic.width // 2, 168 - ic.height // 2))
    dst.mkdir(parents=True, exist_ok=True)
    im.resize((W * 3, H * 3), Image.NEAREST).save(dst / "steal_preview.png")


if __name__ == "__main__":
    main()
