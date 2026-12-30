"""布局草图：一张标了字的平涂图。 python -B -m oscar_terminal.plan（在 planets/tools 下跑）"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from . import layout as L
ROOT = Path(__file__).resolve().parents[3]; OUT = ROOT / "docs/奥斯卡折跃站"
F = lambda n: ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), n)
ROOM = {"机器": (40, 66, 60), "活": (74, 72, 56), "车": (62, 52, 38), "静": (34, 42, 40)}
DOT = {"机": (120, 230, 208), "主": (238, 120, 84), "活": (226, 208, 150), "人": (246, 178, 96), "车": (236, 170, 80), "静": (150, 170, 160)}
LINE = {"路": (226, 228, 208), "梯": (150, 190, 214), "捷径": (232, 92, 74)}
def label(d, x, y, s, f, c, anchor="mm"):
    b = d.textbbox((x, y), s, font=f, anchor=anchor); d.rectangle((b[0] - 5, b[1] - 3, b[2] + 5, b[3] + 3), fill=(10, 14, 13)); d.text((x, y), s, font=f, fill=c, anchor=anchor)
def draw():
    im = Image.new("RGB", (L.W, L.H + 90), (12, 16, 15)); d = ImageDraw.Draw(im); d.fontmode = "1"
    for x in range(0, L.W + 1, 480): d.line((x, 0, x, L.H), fill=(27, 34, 32))
    for y in range(0, L.H + 1, 270): d.line((0, y, L.W, y), fill=(27, 34, 32))
    for n, (a, b, c, e, k) in L.ROOMS.items(): d.rectangle((a, b, c, e), fill=ROOM[k]); d.line((a, b, c, b), fill=tuple(v + 22 for v in ROOM[k]), width=3)
    d.polygon([(330, 40), (510, 40), (520, 200), (570, 340), (575, 390), (265, 390), (270, 340), (320, 200)], fill=(56, 112, 102))        # 接收机：一屏装不下
    d.polygon([(290, 392), (550, 392), (510, 556), (330, 556)], fill=(66, 142, 130)); d.polygon([(232, 560), (250, 520), (300, 500), (370, 512), (430, 540), (470, 560)], fill=(120, 98, 66))
    for k in range(6): d.rectangle((1130 + k * 124, 440, 1220 + k * 124, 820), fill=(16, 22, 24), outline=(104, 98, 66), width=3)                        # 候车厅的高窗，天桥从窗前过
    for a, b, c, e in ((2250, 880, 2350, 980), (2400, 880, 2450, 980), (2470, 880, 2520, 980), (2540, 880, 2590, 980)): d.rectangle((a, b, c, e), fill=(98, 82, 52), outline=(170, 146, 94), width=2)
    d.rectangle((1860, 1130, 2060, 1240), fill=(150, 100, 48)); d.rectangle((2570, 330, 2630, 420), fill=(70, 180, 164)); d.rectangle((240, 820, 470, 880), fill=(98, 82, 52))
    for k, p in L.WALK: d.line(p, fill=LINE[k], width=7 if k != "梯" else 5, joint="curve")
    q = [(1586, 893), (1656, 862), (1884, 862), (2024, 973), (2654, 973), (2766, 862), (2700, 852), (2584, 733), (2126, 733), (1984, 612), (1548, 612)]; q2 = [(1548, 604), (1736, 412), (2540, 412)]
    for w in (q, q2): d.line(w, fill=(214, 150, 70), width=3)                                                                             # 一条队从候车厅一直排到出发口
    for n, (x, y) in L.SHOTS.items(): d.rectangle((x, y, x + 480, y + 270), outline=(250, 246, 220), width=3); label(d, x + 446, y + 16, n, F(21), (250, 246, 220))
    for n, (a, b, c, e, k) in L.ROOMS.items(): label(d, (a + c) / 2 if n[0] not in "一四" else (680 if n[0] == "一" else 1290), b + 26 + (-50 if n[0] == "八" else 0), n, F(28), (250, 244, 214))
    for n, (x, y, k, s) in L.SPOTS.items():
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=DOT[k], outline=(10, 14, 13), width=2); f = F(21)
        if s == "u": label(d, x, y - 30, n, f, DOT[k])
        elif s == "d": label(d, x, y + 28, n, f, DOT[k])
        elif s == "l": label(d, x - 16, y + 24, n, f, DOT[k], "rm")
        else: label(d, x + 18, y, n, f, DOT[k], "lm")
    y = L.H + 44; x = 40
    for c, s in ((LINE["路"], "能走的路，斜的是台阶"), (LINE["梯"], "爬梯"), (LINE["捷径"], "捷径，先堵后通"), ((214, 150, 70), "一条队，从候车厅排到出发口"), ((250, 246, 220), "三屏定调图取的位置"), ((40, 54, 50), "一格 = 一屏 480×270")):
        d.rectangle((x, y - 9, x + 36, y + 9), fill=c); d.text((x + 48, y), s, font=F(21), fill=(220, 220, 200), anchor="lm"); x += 80 + int(d.textlength(s, font=F(21))) + 30
    im.save(OUT / "布局草图.png"); return im
if __name__ == "__main__": draw()
