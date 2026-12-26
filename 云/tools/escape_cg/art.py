"""开场 CG「破墙而出」的图（2026-12-25）。只用 numpy + PIL，不依赖 oscarkit。
Lyu：「镜头先展示狱城，然后摄像机移动到一个高楼，也就是监狱的墙壁的边缘，放在左边，右边是一片黑暗森林……章鱼驾驶着飞船，从左边冲出来」。
狱城直接用灰城现成的几层（art/city/），颜色全部从那几层和飞船（tools/level1_art.py）里取：暗的青灰、中间一条雾带；
暖色只留给火、裂缝里的光和警报。硬边、不描边、不用纯黑纯白。
这里画：城墙（一座碉楼）、墙外的隔离带和黑森林、飞船（照 level1_art.ship_color 的形状重画成机头朝右）、驾驶舱里的章鱼。
"""
import math
import sys
import types
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
W, H = 480, 270
GROUND = 228                         # 地面那一行，和灰城的街一样
WALL_W = 150                         # 碉楼多宽
FOG = (70, 84, 86)                   # 天上那条雾带的颜色（art/city/sky.png 最亮的几档）
# 混凝土：暗 → 亮
CONC = [(9, 13, 16), (15, 21, 25), (22, 30, 34), (30, 40, 44), (40, 51, 55), (62, 76, 79)]
WOOD = [(4, 7, 9), (7, 12, 14), (11, 18, 20), (16, 26, 28)]
HOT = [(138, 58, 34), (208, 120, 46), (240, 192, 112)]       # 飞船火焰那三档
RED = (176, 52, 44)


def load(rel):
    return np.array(Image.open(ROOT / rel).convert("RGBA"))


def canvas(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def rng(seed):
    return np.random.default_rng(seed)


# ---------------------------------------------------------------- 城墙
def wall():
    """碉楼，宽 WALL_W + 右边 34 格的墙脚和挑出去的灯架。左上角 = (墙的左边, 画面顶)。右边那一面朝着森林。"""
    w = WALL_W + 34
    im = canvas(w, H)
    d = ImageDraw.Draw(im)
    r = rng(7)
    # 墙身：一层一层浇出来的，每层 30 格，往上略微收
    d.rectangle((0, 0, WALL_W - 1, H), fill=CONC[3])
    for x0, x1, c in ((0, 5, CONC[2]), (WALL_W - 34, WALL_W - 1, CONC[4]), (WALL_W - 7, WALL_W - 1, mix(CONC[4], CONC[5], 0.5))):
        d.rectangle((x0, 0, x1, H), fill=c)                     # 左边背光，右边朝着雾里的光
    d.line((WALL_W - 1, 0, WALL_W - 1, GROUND), fill=CONC[5])   # 最外一条受光边
    a = np.array(im)
    # 模板缝：横的每 30 一道，竖的错开
    for y in range(18, GROUND, 30):
        a[y, :WALL_W, :3] = np.maximum(a[y, :WALL_W, :3].astype(int) - 9, 4)
        a[y + 1, :WALL_W - 8, :3] = np.minimum(a[y + 1, :WALL_W - 8, :3].astype(int) + 5, 255)
        off = 0 if (y // 30) % 2 else 24
        for x in range(off + 14, WALL_W - 6, 48):
            a[y - 29:y, x, :3] = np.maximum(a[y - 29:y, x, :3].astype(int) - 7, 4)
    # 雨水淌下来的印子：从横缝往下，一条条暗的
    for _ in range(26):
        x = int(r.integers(8, WALL_W - 10)); y = 18 + 30 * int(r.integers(0, 7)); n = int(r.integers(8, 26))
        a[y + 2:y + 2 + n, x, :3] = np.maximum(a[y + 2:y + 2 + n, x, :3].astype(int) - 6, 4)
        if n > 16:
            a[y + 2:y + n - 6, x + 1, :3] = np.maximum(a[y + 2:y + n - 6, x + 1, :3].astype(int) - 4, 4)
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im)
    # 一竖排窄窗：有栏杆，大多黑着
    for i, y in enumerate(range(30, 200, 30)):
        for x in (38, 86):
            lit = (i, x) in ((1, 38), (4, 86))
            d.rectangle((x, y, x + 9, y + 13), fill=CONC[0])
            d.rectangle((x + 1, y + 1, x + 8, y + 12), fill=(52, 64, 60) if lit else (5, 8, 10))
            for bx in (x + 3, x + 6):
                d.line((bx, y + 1, bx, y + 12), fill=CONC[0])
            d.line((x - 1, y + 14, x + 10, y + 14), fill=CONC[4])   # 窗台受光
    # 外墙上的两根管子，贴着墙一直下到墙脚
    for x in (112, 118):
        d.rectangle((x, 0, x + 2, GROUND - 6), fill=CONC[1])
        d.line((x + 2, 0, x + 2, GROUND - 6), fill=CONC[3])
        for y in range(10, GROUND - 6, 30):
            d.rectangle((x - 1, y, x + 3, y + 1), fill=CONC[0])     # 管箍
    # 墙脚：往外斜出去的扶壁，雨水顺着流进排水口
    d.polygon([(WALL_W - 1, GROUND - 44), (WALL_W + 20, GROUND), (WALL_W - 1, GROUND)], fill=CONC[3])
    d.line((WALL_W, GROUND - 43, WALL_W + 20, GROUND - 1), fill=CONC[5])
    d.rectangle((0, GROUND, w, H), fill=(0, 0, 0, 0))
    # 高处挑出去的灯架，上面一盏探照灯（灯头另画，会转）
    y = 46
    d.rectangle((WALL_W, y, WALL_W + 22, y + 2), fill=CONC[1])
    d.line((WALL_W, y, WALL_W + 22, y), fill=CONC[4])
    d.line((WALL_W, y + 14, WALL_W + 14, y + 3), fill=CONC[1])     # 斜撑
    d.rectangle((WALL_W + 18, y - 5, WALL_W + 20, y), fill=CONC[1])
    # 警示灯：外沿上一竖排，平时暗红
    return np.array(im)


WALL_LAMPS = [(WALL_W - 4, y) for y in (24, 84, 144, 204)]       # 警示灯在墙图里的位置
SPOT_AT = (WALL_W + 19, 40)                                       # 探照灯头
BREACH = (WALL_W - 2, 118)                                        # 飞船从这里撞出来（墙图里的坐标）


def breach_mask():
    """撞开的缺口：从外沿咬进去的一块，边是碎的。返回 (缺口, 里头露出来的断面) 两张布尔图，大小同 wall()。"""
    w = WALL_W + 34
    r = rng(21)
    cx, cy = BREACH
    pts = []
    for i in range(13):
        t = math.pi * (0.5 + i / 12.0)                              # 左半圈：一块一块崩掉的，边是折线不是尖刺
        rad = 35 + float(r.uniform(-5, 5))
        pts.append((cx + 4 + rad * 1.15 * math.cos(t), cy + rad * math.sin(t)))
    pts += [(w, cy + 46), (w, cy - 46)]
    m = Image.new("L", (w, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    hole = np.array(m) > 0
    hole[:, WALL_W + 1:] = False
    grown = np.zeros_like(hole)
    for dx, dy in ((-1, 0), (-2, 0), (-3, 1), (0, -1), (0, 1), (-1, -2), (-1, 2), (-4, 0)):
        grown |= np.roll(np.roll(hole, dy, 0), dx, 1)
    return hole, grown & ~hole


# ---------------------------------------------------------------- 森林
def conifer(d, x, base, h, wd, tone, r, lit=None):
    """一棵杉树的剪影：一层一层往下搭的枝，每层左右不一样长，尖上歪一点。lit = 朝雾那一侧的边再亮一档的颜色。"""
    d.rectangle((x - 1, base - int(h * 0.22), x + (1 if h > 50 else 0), base), fill=tone)
    tiers = max(4, h // 9)
    top = base - h
    lean = float(r.uniform(-0.05, 0.05))
    for i in range(tiers):
        t = i / (tiers - 1)
        y0 = top + int(t * h * 0.80)
        hw = 1.5 + (wd / 2) * (t ** 0.85) * float(r.uniform(0.8, 1.12))
        cx = x + lean * (base - y0)
        dl, dr = float(r.uniform(0.75, 1.1)), float(r.uniform(0.75, 1.1))
        drop = int(3 + h * 0.07)
        d.polygon([(cx, y0 - drop), (cx - hw * dl, y0 + drop), (cx - hw * dl * 0.55, y0 + drop - 1), (cx, y0 + drop + 2),
                   (cx + hw * dr * 0.55, y0 + drop - 1), (cx + hw * dr, y0 + drop)], fill=tone)
        if lit is not None and i % 2 == 0 and hw > 4:
            d.line((cx + hw * dr * 0.3, y0 + 1, cx + hw * dr - 1, y0 + drop - 1), fill=lit)
    d.line((x, top - 3, x, top + 4), fill=tone)


def mix(c, to, t):
    return tuple(int(round(a * (1 - t) + b * t)) for a, b in zip(c, to))


def forest_layer(width, seed, hmin, hmax, step, fog, base=GROUND, start=0, lit=False):
    """一排杉树。fog 0..1：往雾的颜色靠多少（越远越淡）。"""
    im = canvas(width, H)
    d = ImageDraw.Draw(im)
    r = rng(seed)
    tone = mix(WOOD[0], FOG, fog)
    edge = mix(WOOD[2], FOG, fog) if lit else None
    x = start + float(r.uniform(0, step))
    trees = []
    while x < width + 20:
        trees.append((x, float(r.uniform(hmin, hmax))))
        x += float(r.uniform(step * 0.55, step * 1.3))
    for x, h in sorted(trees, key=lambda t: t[1]):
        conifer(d, int(x), base + int(r.integers(0, 3)), int(h), int(h * float(r.uniform(0.36, 0.46))), tone, r, edge)
    d.rectangle((start, base, width, H), fill=tone)
    return np.array(im)


def hills(width, seed, y0, amp, fog):
    """最远处：雾里的山脊，上沿是一片树尖。"""
    im = canvas(width, H)
    d = ImageDraw.Draw(im)
    r = rng(seed)
    tone = mix(WOOD[0], FOG, fog)
    ph = r.uniform(0, 6.28, 3)
    for x in range(width):
        y = y0 + amp * (math.sin(x / 61.0 + ph[0]) * 0.6 + math.sin(x / 23.0 + ph[1]) * 0.25) - (int(r.integers(0, 5)) if x % 3 == 0 else 0)
        d.line((x, int(y), x, H), fill=tone)
    return np.array(im)


def apron(width):
    """墙外的隔离带：一段湿的水泥地，尽头一道铁丝网，再往外才是草和树。"""
    im = canvas(width, H)
    d = ImageDraw.Draw(im)
    r = rng(5)
    d.rectangle((0, GROUND, 96, H), fill=CONC[1])
    d.line((0, GROUND, 96, GROUND), fill=CONC[3])
    for x in range(22, 96, 26):
        d.line((x, GROUND, x - 3, H), fill=CONC[0])                # 板缝
    d.rectangle((96, GROUND, width, H), fill=WOOD[1])               # 草地
    for x in range(96, width):                                      # 草尖
        if r.random() < 0.5:
            d.line((x, GROUND - int(r.integers(1, 4)), x, GROUND), fill=WOOD[1])
    # 铁丝网：几根桩，三道线，顶上往里折
    for x in range(40, 92, 17):
        d.line((x, GROUND - 22, x, GROUND), fill=CONC[1])
        d.line((x, GROUND - 22, x - 4, GROUND - 26), fill=CONC[1])
    for y in (GROUND - 20, GROUND - 14, GROUND - 8):
        d.line((40, y, 91, y), fill=CONC[2])
    # 砍剩下的树桩
    for x in (104, 121, 137):
        d.rectangle((x, GROUND - 4, x + 4, GROUND), fill=WOOD[2])
        d.line((x, GROUND - 5, x + 4, GROUND - 5), fill=mix(WOOD[3], FOG, 0.25))
    return np.array(im)


# ---------------------------------------------------------------- 飞船
def _ship_fn():
    """把 tools/level1_art.py 的 ship_color 借过来（它依赖只在作者机器上的 oscarkit：塞两个空壳进去，船身颜色用 ship_fly.png 实测的五档）。"""
    hull = ["#1c2125", "#222a2f", "#2a3338", "#333c40", "#3d4548"]
    pal = types.ModuleType("oscarkit.palette"); pal.ramp = lambda *a, **k: list(hull) if a and tuple(a[0]) == (0x2a, 0x33, 0x38) else ["#000000"] * 8
    can = types.ModuleType("oscarkit.canvas"); can.Canvas = type("Canvas", (), {"from_rows": staticmethod(lambda *a, **k: None)})
    sys.modules.setdefault("oscarkit", types.ModuleType("oscarkit"))
    sys.modules["oscarkit.palette"], sys.modules["oscarkit.canvas"] = pal, can
    sys.path.insert(0, str(ROOT / "tools"))
    import level1_art
    return level1_art


def ship(scale=1, ang=6.0, flame=0):
    """飞船，机头朝右、往上翘 ang 度。scale = 几倍（按这个大小逐像素重画，不是放大）。返回 (图, 船身中心在图里的位置)。"""
    L = _ship_fn()
    w, h = int(200 * scale), int(110 * scale)
    a = np.zeros((h, w, 4), np.uint8)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    cx, cy = w / 2, h / 2
    for y in range(h):
        for x in range(w):
            dx, dy = -(x + 0.5 - cx) / scale, (y + 0.5 - cy) / scale       # 镜过来：机头朝右
            col = L.ship_color(dx * ca + dy * sa, -dx * sa + dy * ca, flame_phase=flame)
            if col is not None:
                a[y, x] = (*L.hexc(col), 255)
    return a, (cx, cy)


def canopy_mask(scale=1, ang=6.0):
    """驾驶舱玻璃在 ship() 那张图里占哪些像素。"""
    w, h = int(200 * scale), int(110 * scale)
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = -(xx + 0.5 - w / 2) / scale, (yy + 0.5 - h / 2) / scale
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    lx, ly = dx * ca + dy * sa, -dx * sa + dy * ca
    return (((lx + 30) / 20.0) ** 2 + ((ly + 10.5) / 11.0) ** 2 <= 1.0) & (ly < -1.5)


def pilot():
    """驾驶舱里的章鱼：游戏里那张小人（art/characters/hero/hero_small.png 第一格）的帽子、脸和肩膀，朝右。"""
    a = load("art/characters/hero/hero_small.png")[0:72, 0:80]
    return a[4:44, 22:58]


SOIL = [(12, 17, 14), (20, 27, 21), (30, 28, 24), (38, 36, 31), (50, 47, 40)]       # 翻起来的土：暗 → 亮（level1_art.SOIL 那一路）


def ship_ground(ang, hatch_open=False):
    """落地以后的飞船：熄了火，机头朝右，ang = 往上翘几度（负的 = 机头扎下去）。hatch_open = 舱门已经弹掉，里面亮着一点灯。"""
    a, c = ship(1, ang, -1)
    if hatch_open:
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        dx, dy = -(xx + 0.5 - w / 2), (yy + 0.5 - h / 2)
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        lx, ly = dx * ca + dy * sa, -dx * sa + dy * ca
        m = (lx >= 15) & (lx <= 29) & (ly >= -14) & (ly <= 5) & (a[..., 3] > 0)
        a[m, :3] = (9, 12, 14)
        a[m & (ly > 1), :3] = (58, 50, 38)                          # 舱里地板上一条灯光
        a[m & (ly < -11), :3] = (96, 84, 56)                        # 门楣底下的小灯
    return a


def sapling(h=46, seed=3):
    """滑行路上的小杉树，会被撞断。返回 (整棵, 断剩下的桩)。"""
    im = canvas(40, h + 4)
    conifer(ImageDraw.Draw(im), 20, h + 3, h, int(h * 0.42), WOOD[0], rng(seed), WOOD[2])
    a = np.array(im)
    stump = a.copy(); stump[:h - 5] = 0
    stump[h - 6, 18:22] = (*mix(WOOD[3], FOG, 0.3), 255)            # 断口
    return a, stump
