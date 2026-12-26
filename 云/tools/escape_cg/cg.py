"""开场 CG「破墙而出」：逐帧算出来，存成一串 480×270 的图（2026-12-25）。
    python3 tools/escape_cg/cg.py 输出目录 [--only=起,止]      # 30 帧 / 秒
镜头：狱城的雨夜，镜头往右摇到城墙边（墙在左，黑森林在右）→ 墙里闷响、裂缝透光、鸟飞起来 → 飞船撞出来（慢动作）
→ 切近景：驾驶舱里的章鱼 → 切到墙外的黑森林：飞船砸到地上、弹一下、擦着地滑到停，舱门弹开（后面接新手教程）。
（第一版撞出来以后是飞船窜出画面、缺口里透出警报的红光；wide() 里 T_BACK 以后的那部分现在不放，留着。）
图都在 art.py；这里是镜头、时间和特效（碎块、烟、火星、雨、探照灯、树被气浪压弯、抖屏）。
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import art
from art import W, H, GROUND, WALL_W, CONC, HOT, FOG, RED

FPS = 30
WX = 1560                            # 城墙左边在世界里的 x
CAM0, CAM1 = 640.0, WX + 8.0         # 镜头左边缘：从哪摇到哪
T_PAN = 5.6
T_RUMBLE = 6.4                       # 墙里开始响
T0 = 7.1                             # 撞出来
T_CLOSE = T0 + 0.85                  # 切近景
T_BACK = T_CLOSE + 1.35              # 切回来
T_SKID = 6.6                         # 擦着地滑行、停下那个镜头多长
T_END = T_BACK + T_SKID
SLOW = 0.10                          # 慢动作时世界走多快
BX, BY = WX + art.BREACH[0], art.BREACH[1]

# ---------------------------------------------------------------- 不变的图，只画一次
SKY = art.load("art/city/sky.png")
CITY = [(art.load("art/city/%s.png" % n), s, y) for n, s, y in (("ridge", 0.06, 0), ("far", 0.18, 0), ("midfar", 0.38, 0), ("mid", 0.62, 0), ("main", 1.0, 0))]
WALL = art.wall()
HOLE, RIM = art.breach_mask()
FW = 620
HILLS = art.hills(FW, 3, 150, 10, 0.80)
F2 = art.forest_layer(FW, 11, 40, 70, 16, 0.62)
F1 = art.forest_layer(FW, 12, 60, 105, 22, 0.34, lit=True)
F0 = art.forest_layer(FW, 13, 90, 168, 34, 0.0, start=118, lit=True)
APRON = art.apron(FW)
SHIP = [art.ship(1, 6.0, f)[0] for f in (0, 1)]
SHIP3 = [art.ship(3, 6.0, f)[0] for f in (0, 1)]
GLASS3 = art.canopy_mask(3, 6.0)
PILOT = art.pilot()
R = art.rng(99)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def world_time(t):
    """画面时间 → 世界时间（撞出来以后有一段慢动作）。"""
    if t <= T0 + 0.10:
        return t
    if t <= T_BACK:
        return T0 + 0.10 + (t - T0 - 0.10) * SLOW
    return T0 + 0.10 + (T_BACK - T0 - 0.10) * SLOW + (t - T_BACK)


def over(dst, src, x, y):
    """src（RGBA）盖到 dst（RGB）上，左上角放在 (x, y)，出界的裁掉。"""
    h, w = src.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x0 >= x1 or y0 >= y1:
        return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    m = s[..., 3:4] > 127
    dst[y0:y1, x0:x1] = np.where(m, s[..., :3], dst[y0:y1, x0:x1])


def tile(dst, src, off, y, x_from=0, x_to=W):
    """横向循环的一层：off = 这一层往左挪了多少。只画屏幕 x_from..x_to。"""
    w = src.shape[1]
    x = -int(round(off)) % w - w
    while x < x_to:
        if x + w > x_from:
            a, b = max(x, x_from), min(x + w, x_to)
            if a < b:
                over(dst, src[:, a - x:b - x], a, y)
        x += w


def add(dst, mask, col, k):
    """加色的光：mask（0..1）× 颜色 × k。"""
    dst += (mask[..., None] * (np.array(col, float) * k)).astype(np.int16)


def poly_mask(pts, grad=None):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(float(x), float(y)) for x, y in pts], fill=255)
    return np.array(m, float) / 255.0


def disc(dst, x, y, r, col):
    """硬边的像素圆（烟、火星，和 scripts/puffs.gd 一个画法）。"""
    r = max(0.6, r)
    x0, x1, y0, y1 = int(x - r - 1), int(x + r + 2), int(y - r - 1), int(y + r + 2)
    x0c, x1c, y0c, y1c = max(0, x0), min(dst.shape[1], x1), max(0, y0), min(dst.shape[0], y1)
    if x0c >= x1c or y0c >= y1c:
        return
    yy, xx = np.mgrid[y0c:y1c, x0c:x1c]
    m = (xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2 <= r * r
    dst[y0c:y1c, x0c:x1c][m] = col


def shear(layer, bend):
    """整层树被风压弯：越高挪得越多，地面那一行不动。"""
    b = int(round(bend * 3))
    if b == 0:
        return layer
    out = layer.copy()
    for y in range(0, GROUND - 6):
        s = int(round(bend * ((GROUND - y) / 70.0) ** 1.6))
        if s:
            out[y] = np.roll(layer[y], s, 0)
    return out


# ---------------------------------------------------------------- 碎块、烟、火星（世界时间里按真的抛物线飞）
class Chunk:
    def __init__(s, big):
        ang = math.radians(R.uniform(-62, 38))
        sp = R.uniform(140, 620) * (0.75 if big else 1.0)
        s.x, s.y = BX + R.uniform(-10, 4), BY + R.uniform(-30, 30)
        s.vx, s.vy = math.cos(ang) * sp + 60, math.sin(ang) * sp
        s.rot, s.w = R.uniform(0, 6.28), R.uniform(-9, 9)
        s.r = R.uniform(6, 13) if big else R.uniform(1.6, 5)
        n = int(R.integers(4, 7))
        s.shape = [(R.uniform(0.6, 1.0), 6.28 * i / n + R.uniform(-0.3, 0.3)) for i in range(n)]
        s.tone = int(R.integers(2, 5))
        s.rest = False

    def step(s, dt):
        if s.rest:
            return
        s.vy += 620.0 * dt
        s.vx *= 1 - 0.25 * dt
        s.x += s.vx * dt; s.y += s.vy * dt; s.rot += s.w * dt
        if s.y > GROUND - s.r * 0.5:
            s.y = GROUND - s.r * 0.5
            if abs(s.vy) < 70:
                s.rest = True
            s.vy *= -0.28; s.vx *= 0.55; s.w *= 0.4

    def draw(s, d, cam, k=1.0, ox=0.0, oy=0.0):
        pts = [((s.x - cam) * k + ox + math.cos(a + s.rot) * s.r * m * k, s.y * k + oy + math.sin(a + s.rot) * s.r * m * k) for m, a in s.shape]
        d.polygon(pts, fill=CONC[s.tone] + (255,))
        if s.r * k > 3:                                   # 朝下那一半暗一档：看得出是块有厚度的东西
            cx, cy = (s.x - cam) * k + ox, s.y * k + oy
            low = [p for p in pts if p[1] >= cy] + [(cx, cy)]
            if len(low) >= 3:
                d.polygon(sorted(low, key=lambda p: math.atan2(p[1] - cy - 0.01, p[0] - cx)), fill=CONC[s.tone - 1] + (255,))


class Puff:
    def __init__(s, x, y, vx, vy, r, life, hot=0.0, born=0.0):
        s.x, s.y, s.vx, s.vy, s.r, s.life, s.hot, s.age = x, y, vx, vy, r, life, hot, -born
        s.glow = hot == 0.0 and r > 6

    def step(s, dt):
        s.age += dt
        if s.age < 0:
            return
        s.x += s.vx * dt; s.y += s.vy * dt
        s.vx *= 1 - 1.6 * dt; s.vy = s.vy * (1 - 1.6 * dt) - 9 * dt

    def burning(s):
        return s.hot > 0 and 0 <= s.age < s.life * s.hot

    def fire(s, dst, cam, lv):
        """火团分三遍画（先所有的外圈，再所有的里圈，再芯子），几团挨着就连成一片火，不是一个个带圈的球。"""
        t = s.age / s.life
        h = t / s.hot
        r = s.r * (0.45 + 0.9 * min(1, t * 3)) * (1 - 0.55 * h * h)      # 烧完的时候缩下去，不是胀成一个大圆
        x = s.x - cam
        if lv == 0:
            disc(dst, x, s.y, r, HOT[0])
        elif lv == 1 and h < 0.9:
            disc(dst, x, s.y, r * (0.86 - 0.3 * h), HOT[1])
        elif lv == 2 and h < 0.6:
            disc(dst, x, s.y, r * (0.56 - 0.6 * h), HOT[2])

    def draw(s, dst, cam):
        if s.age < 0 or s.age > s.life or s.burning():
            return
        t = s.age / s.life
        r = s.r * (0.45 + 0.9 * min(1, t * 3)) * (1.0 if t < 0.6 else 1 - (t - 0.6) / 0.4)
        x = s.x - cam
        col = CONC[4] if t < 0.35 else CONC[3] if t < 0.7 else CONC[2]
        disc(dst, x, s.y, r, col)
        if r > 3:                                           # 朝天的一面亮一档；刚炸出来时朝着火的那一面带一点橙
            disc(dst, x + r * 0.26, s.y - r * 0.3, r * 0.56, art.mix(col, FOG, 0.4))
            if s.glow and t < 0.3:
                disc(dst, x - r * 0.34, s.y + r * 0.3, r * 0.4, art.mix(col, HOT[0], 0.6))


class Spark:
    def __init__(s):
        ang = math.radians(R.uniform(-75, 55)); sp = R.uniform(120, 760)
        s.x, s.y, s.vx, s.vy = BX, BY + R.uniform(-24, 24), math.cos(ang) * sp, math.sin(ang) * sp
        s.life, s.age = R.uniform(0.25, 0.9), 0.0

    def step(s, dt):
        s.age += dt; s.vy += 420 * dt; s.x += s.vx * dt; s.y += s.vy * dt

    def draw(s, dst, cam):
        if s.age > s.life or s.y >= GROUND:
            return
        t = s.age / s.life
        x, y = int(s.x - cam), int(s.y)
        col = HOT[2] if t < 0.3 else HOT[1] if t < 0.65 else HOT[0]
        for i in range(3 if t < 0.5 else 2):                # 拖一小截尾巴
            px, py = int(x - s.vx * 0.006 * i), int(y - s.vy * 0.006 * i)
            if 0 <= px < W and 0 <= py < H:
                dst[py, px] = col


CHUNKS, PUFFS, SPARKS = [], [], []
RAIN = [(R.uniform(0, W + 60), R.uniform(0, H), R.uniform(0.75, 1.15)) for _ in range(120)]
BIRDS = [(R.uniform(150, 420), R.uniform(64, 96), R.uniform(0, 0.5), R.uniform(0.8, 1.2)) for _ in range(7)]
SHIP_X0 = BX - 96                    # 撞出来那一刻船身中心在哪（机头刚顶到墙皮）
SHIP_V = 560.0


def ship_pos(wt):
    dt = wt - T0
    return SHIP_X0 + SHIP_V * dt + 70 * max(0, dt) ** 2, BY + 3 - 34 * dt - 60 * max(0, dt - 0.2) ** 2


def burst():
    for i in range(46):
        CHUNKS.append(Chunk(i < 9))
    for _ in range(70):
        SPARKS.append(Spark())
    for i in range(44):                                    # 撞出来那一团：中间是火，外面是灰
        a = math.radians(R.uniform(-80, 80)); sp = R.uniform(30, 260)
        PUFFS.append(Puff(BX + R.uniform(-8, 6), BY + R.uniform(-26, 26), math.cos(a) * sp + 40, math.sin(a) * sp, R.uniform(7, 17), R.uniform(1.1, 2.6), hot=0.2 if i % 2 == 0 else 0.0))


# ---------------------------------------------------------------- 一帧远景
def wide(t, wt, dt):
    cam = CAM0 + (CAM1 - CAM0) * smooth(t / T_PAN)
    out = t >= T0
    f = np.zeros((H, W, 3), np.uint8)
    tile(f, SKY, 0, 0)
    wl = int(round(WX - cam))                               # 墙左边在屏幕上的 x
    wr = wl + WALL_W
    # 墙里面：狱城。远处几层只画到墙为止
    lim = max(0, min(W, wl + 4))
    if lim > 0:
        for img, s, y in CITY:
            tile(f, img, cam * s, y, 0, lim)
    # 墙外面：雾里的山、三排树、隔离带。每一层的左头都对着墙的外沿
    bend = 0.0
    if out:
        k = wt - T0
        bend = 7.0 * math.exp(-k * 1.3) * math.sin(min(k * 9.0, math.pi / 2 + k * 6.0)) if k < 3 else 0.0
    sway = math.sin(t * 0.9) * 0.35
    if wr < W:
        for img, s, b in ((HILLS, 0.18, 0), (F2, 0.38, 0.35), (F1, 0.62, 0.65)):
            x = wr - 40 + int(round((WX + WALL_W - cam) * (s - 1) * 0)) - int(round((cam - CAM1) * (s - 1) * -1 * 0))
            x = wr - 40 - int(round((CAM1 - cam) * (1 - s) * -1))
            tmp = np.zeros((H, W, 3), np.uint8); tmp[:] = f
            over(tmp, shear(img, (bend + sway) * b) if b else img, x, 0)
            f[:, max(0, wr - 2):] = tmp[:, max(0, wr - 2):]
        over(f, APRON, wr, 0)
        over(f, shear(F0, bend + sway), wr, 0)
    f = f.astype(np.int16)
    # 灰城的路灯光锥
    for lx in np.arange(130.5, WX, 240.0):
        sx = lx - cam
        if -50 < sx < min(W + 50, wl):
            add(f, poly_mask([(sx - 3, 118), (sx + 4, 118), (sx + 39, GROUND), (sx - 39, GROUND)]) * np.clip((np.arange(H)[:, None] - 60) / 400.0 * -1 + 0.62, 0, 1), (200, 220, 230), 0.20)
    f = np.clip(f, 0, 255).astype(np.uint8)
    # 城墙。撞出来以后：先画缺口里头，再画船（还在墙里的那半截被墙挡住），再盖墙，最后是断面
    wimg = WALL.copy()
    if t > T_RUMBLE:
        cracks(wimg, t)
    if out:
        wimg[HOLE] = 0
    lampk = 0.55 + 0.45 * math.sin(t * 9.0) if t > T0 + 0.15 else 0.35
    for lx, ly in art.WALL_LAMPS:
        wimg[ly:ly + 2, lx:lx + 2] = (*art.mix(CONC[1], RED, lampk), 255)
    if out:
        inside(f, wl, t, wt)
        sx, sy = ship_pos(wt)
        if sx - cam < W + 120:
            over(f, SHIP[int(t * 14) % 2], int(round(sx - cam - 100)), int(round(sy - 55)))
    over(f, wimg, wl, 0)
    if out:
        rim(f, wl)
    f = f.astype(np.int16)
    # 城里高处的探照灯：三道，慢慢扫
    for i, (px, ph, sp) in enumerate(((300, 0.0, 0.5), (760, 2.1, 0.37), (1210, 4.0, 0.43))):
        sx = px - cam * 0.62
        a = math.sin(t * sp + ph) * 0.55 + (0.0 if not out else 0.25 * smooth((t - T_BACK) / 1.5))
        tip = sx + math.tan(a) * 330
        m = poly_mask([(sx - 2, -40), (sx + 2, -40), (tip + 26, 290), (tip - 26, 290)])
        m[:, max(0, wl):] = 0
        add(f, m, (200, 220, 230), 0.10)
    # 墙上那盏探照灯，照着隔离带和树
    if wr < W + 40:
        sx, sy = wl + art.SPOT_AT[0], art.SPOT_AT[1]
        a = 0.95 + 0.42 * math.sin(t * 0.8 + 1.0)
        if out:                                              # 撞出来以后灯头转回来，照着缺口底下那一地碎块
            a = a + (0.38 - a) * smooth((t - T0 - 0.2) / 0.8)
        ex, ey = sx + math.sin(a) * 420, sy + math.cos(a) * 420
        nx, ny = math.cos(a), -math.sin(a)
        add(f, poly_mask([(sx, sy - 1), (sx, sy + 2), (ex + nx * 46, ey + ny * 46), (ex - nx * 46, ey - ny * 46)]), (200, 220, 230), 0.09)
        add(f, poly_mask([(sx, sy), (sx, sy + 1), (ex + nx * 20, ey + ny * 20), (ex - nx * 20, ey - ny * 20)]), (200, 220, 230), 0.07)
    f = np.clip(f, 0, 255).astype(np.uint8)
    if wr < W + 40:
        disc(f, wl + art.SPOT_AT[0], art.SPOT_AT[1], 2.2, CONC[5])
        f[art.SPOT_AT[1]:art.SPOT_AT[1] + 2, wl + art.SPOT_AT[0]:wl + art.SPOT_AT[0] + 2] = (196, 214, 214)
    # 鸟：墙里一响就从树尖上飞起来
    if T_RUMBLE + 0.2 < t < T0 + 0.1:
        for bx, by, late, sp in BIRDS:
            k = t - T_RUMBLE - 0.2 - late
            if k > 0:
                x, y = int(wr + bx + 34 * k * sp), int(by - 46 * k * sp - 10 * k * k)
                up = int(k * 9) % 2
                for dx, dy in ((0, 0), (-1, -1 if up else 1), (1, -1 if up else 1), (-2, -1 if up else 1)):
                    if 0 <= x + dx < W and 0 <= y + dy < H:
                        f[y + dy, x + dx] = art.WOOD[0]
    # 撞出来以后：烟、船、碎块、火星
    if out:
        for p in PUFFS:
            p.step(dt)
        for c in CHUNKS:
            c.step(dt)
        for s in SPARKS:
            s.step(dt)
        for p in PUFFS:
            if p.r >= 11:
                p.draw(f, cam)
        if sx - cam < W + 120:
            tail = sx - 86 - cam
            if tail > wr - 20 and R.random() < dt * 90:     # 尾巴后面拖的烟
                PUFFS.append(Puff(sx - 88 + R.uniform(-4, 4), sy + 8 + R.uniform(-3, 3), -40, R.uniform(-8, 8), R.uniform(3, 7), R.uniform(0.6, 1.4), hot=0.3))
        for p in PUFFS:
            if p.r < 11:
                p.draw(f, cam)
        for lv in range(3):
            for p in PUFFS:
                if p.burning():
                    p.fire(f, cam, lv)
        pil = Image.fromarray(f); d = ImageDraw.Draw(pil)
        for c in CHUNKS:
            c.draw(d, cam)
        f = np.array(pil)
        for s in SPARKS:
            s.draw(f, cam)
        if int(t * 30) % 3 == 0 and wt - T0 < 4 and R.random() < 0.8:     # 缺口里接着往外冒烟
            PUFFS.append(Puff(BX - 8 + R.uniform(-6, 6), BY + R.uniform(-22, 10), R.uniform(10, 34), R.uniform(-22, -6), R.uniform(5, 10), R.uniform(1.6, 3.0)))
    # 地面的倒影：湿的水泥地照出上面的东西（草地不照）
    wet_to = max(0, min(W, wr + 96))
    if wet_to > 0:
        src = f[GROUND - 1 - np.arange(H - GROUND - 1) * 2 % GROUND, :wet_to].astype(np.int16) if False else f[np.clip(GROUND - 1 - (np.arange(H - GROUND - 1) * 1.6).astype(int), 0, H - 1), :wet_to].astype(np.int16)
        base = f[GROUND + 1:, :wet_to].astype(np.int16)
        f[GROUND + 1:, :wet_to] = np.clip(base * 0.62 + src * 0.34, 0, 255).astype(np.uint8)
    rain(f, wt, 1.0)
    return f


def cracks(wimg, t):
    """撞出来之前：外沿那一片墙皮先裂，缝里透出越来越亮的光，掉几粒渣。"""
    if t >= T0:
        return
    k = min(1.0, (t - T_RUMBLE) / 0.3)                      # 裂得快：三分之一秒裂到头（Lyu：「裂痕出现的速度太低了」），剩下的时间缝里越来越亮
    glow = min(1.0, (t - T_RUMBLE) / (T0 - T_RUMBLE))
    cx, cy = art.BREACH
    r = art.rng(31)
    alpha = wimg[..., 3].copy()
    im = Image.fromarray(wimg); d = ImageDraw.Draw(im)
    for i in range(9):
        a = math.pi * (0.55 + 0.9 * i / 8.0) + float(r.uniform(-0.15, 0.15))
        n = int(2 + 6 * k)
        x, y = cx + 2.0, cy + float(r.uniform(-10, 10))
        pts = [(x, y)]
        for j in range(n):
            a2 = a + float(r.uniform(-0.6, 0.6))
            x += math.cos(a2) * 7; y += math.sin(a2) * 7
            pts.append((x, y))
        hot = HOT[0] if glow < 0.3 else HOT[1] if glow < 0.65 else HOT[2]
        d.line(pts, fill=CONC[0] + (255,))
        if k > 0.4 and len(pts) > 2:
            d.line(pts[:max(2, int(len(pts) * min(1.0, 0.4 + glow)))], fill=hot + (255,))
    wimg[:] = np.array(im)
    wimg[..., 3] = alpha                                   # 缝只裂在墙上
    for j in range(int(30 * k)):                            # 缝里往下掉的渣
        fx = cx - int(r.integers(0, 30)); t0 = float(r.uniform(0, 1))
        fy = cy - 20 + int(r.integers(0, 40)) + int(((t - T_RUMBLE) * 1.3 + t0) % 1.0 * 70)
        if 0 <= fy < GROUND and wimg[fy, fx, 3] > 0:
            wimg[fy, fx, :3] = CONC[5]


def inside(f, wl, t, wt):
    """缺口里面：一间黑屋子的断面，两层断掉的楼板，后墙上一盏警报灯一明一暗。"""
    cx, cy = wl + art.BREACH[0], art.BREACH[1]
    k = wt - T0
    pulse = 0.5 + 0.5 * math.sin(t * 9.0)
    x0, x1 = max(0, cx - 52), max(0, cx + 4)
    if x1 <= x0:
        return
    f[cy - 48:cy + 48, x0:x1] = art.mix((14, 12, 14), RED, 0.06 + 0.10 * pulse)        # 后墙
    f[cy - 48:cy + 48, x0:min(x1, x0 + 14)] = art.mix((9, 9, 11), RED, 0.05 + 0.08 * pulse)
    for y in (cy - 21, cy + 14):                            # 断掉的楼板：朝上一面被警报照红
        e = cx - 16 if y < cy else cx - 9
        f[y:y + 4, x0:max(x0, e)] = CONC[0]
        f[y, x0:max(x0, e)] = art.mix(CONC[2], RED, 0.35 + 0.4 * pulse)
        f[y + 4:y + 9, max(x0, e - 3):max(x0, e)] = CONC[0]   # 断口往下挂着一截
    lx, ly = cx - 40, cy - 8                                # 警报灯
    if lx > 2:
        disc(f, lx, ly, 6, art.mix((30, 12, 14), RED, 0.25 + 0.3 * pulse))
        disc(f, lx, ly, 3.2, art.mix((60, 18, 18), RED, 0.5 + 0.5 * pulse))
        disc(f, lx, ly, 1.2, art.mix(RED, HOT[2], 0.55 * pulse))
    if k < 0.9:                                             # 刚撞出来：里面还是一团火
        disc(f, cx - 22, cy, 24 * (1 - k), HOT[0]); disc(f, cx - 20, cy, 17 * (1 - k), HOT[1]); disc(f, cx - 18, cy, 9 * (1 - k), HOT[2])


def rim(f, wl):
    """缺口的断面：一圈比墙面亮的碎边，里沿压一道暗的，几根钢筋戳出来、往下弯。"""
    ys, xs = np.nonzero(RIM)
    ok = (xs + wl >= 0) & (xs + wl < W)
    f[ys[ok], xs[ok] + wl] = CONC[5]
    ys, xs = np.nonzero(RIM & np.roll(HOLE, -1, 1) & (np.arange(H)[:, None] > art.BREACH[1] - 8))
    ok = (xs + wl >= 0) & (xs + wl < W)
    f[ys[ok], xs[ok] + wl] = CONC[4]
    cx, cy = wl + art.BREACH[0], art.BREACH[1]
    pil = Image.fromarray(f); d = ImageDraw.Draw(pil)
    for dx, dy, ln, dn in ((-30, -29, 12, 4), (-36, -12, 9, 6), (-33, 22, 14, 7), (-24, 33, 8, 5)):
        d.line((cx + dx, cy + dy, cx + dx + ln * 0.6, cy + dy + 1, cx + dx + ln, cy + dy + dn), fill=CONC[0])
    f[:] = np.array(pil)


def beam(f, wl, t):
    """缺口里的光往墙外漏：一道往右散开的红光，跟着警报一明一暗。"""
    k = t - T0
    if k < 0.3:
        return
    cx, cy = wl + art.BREACH[0], art.BREACH[1]
    p = (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 9.0))) * smooth((k - 0.3) / 1.0)
    add(f, poly_mask([(cx, cy - 22), (cx + 200, cy - 44), (cx + 200, cy + 60), (cx, cy + 22)]), RED, 0.04 * p)


def rain(f, wt, k):
    """雨：斜着的短线。慢动作的时候几乎停在半空。"""
    for x0, y0, sp in RAIN:
        y = (y0 + wt * 430 * sp) % (H + 10) - 5
        x = (x0 - wt * 70 * sp) % (W + 60) - 30
        for i in range(5):
            px, py = int(x - i * 0.17), int(y + i)
            if 0 <= px < W and 0 <= py < GROUND:
                f[py, px] = np.clip(f[py, px].astype(int) + (16, 20, 21), 0, 255)


# ---------------------------------------------------------------- 一帧近景：驾驶舱里的章鱼
STREAKS = [(R.uniform(0, W), R.uniform(0, H), R.uniform(30, 120), R.uniform(0.5, 1.0), int(R.integers(0, 3))) for _ in range(46)]
CLOSE_CHUNKS = [(R.uniform(-80, W + 80), (R.uniform(204, 262) if i < 5 else R.uniform(10, H - 10)), R.uniform(-60, 90), R.uniform(-30, 30), R.uniform(8, 30), R.uniform(-2.5, 2.5), int(R.integers(0, 100)), i < 5) for i in range(17)]


def close(t):
    k = (t - T_CLOSE) / (T_BACK - T_CLOSE)
    f = np.zeros((H, W, 3), np.uint8)
    tile(f, SKY, 0, 0)
    # 背景：只有天上那条雾带和速度线，船贴得太近，树已经在画面下面了
    f = f.astype(np.int16)
    for x0, y0, ln, sp, tone in STREAKS:                    # 速度线
        x = (x0 - (t - T_CLOSE) * 900 * sp) % (W + 160) - 160
        m = np.zeros((H, W)); y = int(y0)
        m[y, max(0, int(x)):max(0, min(W, int(x + ln)))] = 1
        add(f, m, (200, 220, 230), 0.05 + 0.04 * tone)
    # 身后炸开的火光：从左边照过来，三档硬边
    xs = np.arange(W)[None, :] + 0 * np.arange(H)[:, None]
    for edge, a in ((150, 0.10), (90, 0.10), (40, 0.12)):
        add(f, (xs < edge - (np.arange(H)[:, None] - 135) ** 2 / 260.0).astype(float), HOT[1], a * (1 - 0.5 * k))
    f = np.clip(f, 0, 255).astype(np.uint8)
    pil = Image.fromarray(f); d = ImageDraw.Draw(pil)
    for x0, y0, vx, vy, r, w, seed, front in CLOSE_CHUNKS:  # 船后面的碎块
        if not front:
            chunk3(d, x0 + vx * (t - T_CLOSE), y0 + vy * (t - T_CLOSE), r, w * (t - T_CLOSE), seed, 2)
    f = np.array(pil)
    # 船：3 倍重画的那张，慢慢往前顶
    ox, oy = int(-70 + 44 * k), int(-36 - 10 * k)
    simg = SHIP3[int(t * 14) % 2].copy()
    solid = simg[..., 3] > 0
    # 驾驶舱里的章鱼：隔着玻璃，压暗一点、偏一点青
    gy, gx = np.nonzero(GLASS3)
    px0, py0 = int(gx.mean()) - 19, int(gy.max()) - 37
    for y in range(PILOT.shape[0]):
        for x in range(PILOT.shape[1]):
            c = PILOT[y, x]
            X, Y = px0 + x, py0 + y
            if c[3] > 127 and 0 <= Y < simg.shape[0] and GLASS3[Y, X]:
                rgb = c[:3]
                simg[Y, X, :3] = np.clip(rgb * 0.82 + np.array((10, 26, 28)) * 0.5, 0, 255)
    # 身后火光打在船尾和上沿：朝左、朝上的边亮成橙色
    left = solid & ~np.roll(solid, 2, 1)
    simg[left & (np.arange(simg.shape[1])[None, :] < 380), :3] = HOT[1]
    over(f, simg, ox, oy)
    pil = Image.fromarray(f); d = ImageDraw.Draw(pil)
    for x0, y0, vx, vy, r, w, seed, front in CLOSE_CHUNKS:  # 船前面的碎块
        if front:
            chunk3(d, x0 + vx * 1.6 * (t - T_CLOSE), y0 + vy * (t - T_CLOSE), r * 1.3, w * (t - T_CLOSE), seed, 1)
    f = np.array(pil)
    rr = art.rng(5)
    for i in range(40):                                     # 火星
        x = (rr.uniform(0, W) + (t - T_CLOSE) * rr.uniform(-120, 60)) % W; y = rr.uniform(0, H) + (t - T_CLOSE) * rr.uniform(-20, 30)
        if 0 <= int(y) < H:
            f[int(y), int(x)] = HOT[int(rr.integers(1, 3))]
    return f


def chunk3(d, x, y, r, rot, seed, tone):
    rr = art.rng(seed)
    n = int(rr.integers(5, 8))
    pts = [(x + math.cos(6.28 * i / n + rot) * r * rr.uniform(0.6, 1.0), y + math.sin(6.28 * i / n + rot) * r * rr.uniform(0.6, 1.0)) for i in range(n)]
    d.polygon(pts, fill=CONC[tone + 1])
    low = sorted([p for p in pts if p[1] >= y] + [(x, y)], key=lambda p: math.atan2(p[1] - y - 0.01, p[0] - x))
    if len(low) >= 3:
        d.polygon(low, fill=CONC[tone])
    top = [p for p in pts if p[0] <= x and p[1] <= y]
    if len(top) >= 2:
        d.line(top, fill=HOT[0])                            # 朝着火的那几条边


# ---------------------------------------------------------------- 擦着地滑行、停下
# 城墙外的黑森林里（还在母星上）。飞船从左上方砸下来，弹一下，再落地，擦着地一路滑到停：
# 速度按匀减速算（摩擦力差不多是定的），所以越到后面慢得越明显，最后一下是「顿」住的；机头扎下去再弹回来。
SK_V0 = 560.0
SK_T1 = 1.0                          # 第二次落地、开始一直贴着地滑
SK_STOP = 4.3                        # 停住
SK_HIT = (1.75, 2.55)                # 撞断两棵小树
LONG = 2600
SK_HILLS = art.hills(LONG, 4, 150, 10, 0.80)
SK_F2 = art.forest_layer(LONG, 21, 40, 70, 16, 0.62)
SK_F1 = art.forest_layer(LONG, 22, 60, 105, 22, 0.34, lit=True)
SK_F0 = art.forest_layer(LONG, 23, 95, 170, 58, 0.0, lit=True)
SK_SHIPS = {a: art.ship_ground(a) for a in range(-7, 9)}
SK_OPEN = art.ship_ground(-3, True)
SKF = [art.ship(1, 7, 0)[0], art.ship(1, 7, 1)[0]]         # 还没落地：喷口有火
SAP, STUMP = art.sapling()
SK_CLODS, SK_PUFFS, SK_SPARKS, SK_BITS = [], [], [], []
SK_R = art.rng(404)
FRONT = art.rng(8).uniform(0, 1, (400, 3))          # 最前面一层掠过去的草丛：位置、宽、高


def sk_x(t):
    """船身中心在世界里的 x。"""
    if t <= SK_T1:
        return SK_V0 * t
    k = min(t, SK_STOP) - SK_T1
    a = SK_V0 / (SK_STOP - SK_T1)
    return SK_V0 * SK_T1 + SK_V0 * k - 0.5 * a * k * k


def sk_v(t):
    return SK_V0 if t <= SK_T1 else max(0.0, SK_V0 * (1 - (t - SK_T1) / (SK_STOP - SK_T1)))


def sk_pose(t):
    """(船身中心离地多高, 机头翘几度)。0.38 秒第一次砸到地，弹起来 16 格，1.0 秒再落地。"""
    if t < 0.38:
        return 78 * (1 - t / 0.38) ** 1.4, 7
    if t < SK_T1:
        u = (t - 0.38) / (SK_T1 - 0.38)
        return 16 * 4 * u * (1 - u), 8 - 6 * u
    k = t - SK_T1
    if t < SK_STOP:
        return 0.0, -4 + 5 * math.exp(-k * 3.0) * math.cos(k * 9.0) + (1.2 if int(t * 24) % 2 and sk_v(t) > 120 else 0)
    k = t - SK_STOP                                         # 停住：机头再往下一栽，弹回来两下
    return 0.0, -3 - 3.5 * math.exp(-k * 5.0) * math.cos(k * 11.0)


class Clod:
    def __init__(s, x, v, big=False):
        ang = math.radians(SK_R.uniform(-115, -30))
        sp = SK_R.uniform(70, 300) * (0.4 + v / SK_V0)
        s.x, s.y = x, GROUND - 1
        s.vx, s.vy = v * SK_R.uniform(0.3, 0.9) + math.cos(ang) * sp, math.sin(ang) * sp
        s.r = SK_R.uniform(2.2, 6.0) if big else SK_R.uniform(0.6, 1.8)
        s.tone = int(SK_R.integers(1, 4))
        s.rot, s.w, s.rest = SK_R.uniform(0, 6), SK_R.uniform(-10, 10), False
        s.shape = [(SK_R.uniform(0.55, 1.0), 6.28 * i / 5 + SK_R.uniform(-0.35, 0.35)) for i in range(5)]      # 土块：不规则的五边

    def step(s, dt):
        if s.rest:
            return
        s.vy += 620 * dt
        s.x += s.vx * dt; s.y += s.vy * dt; s.rot += s.w * dt
        if s.y >= GROUND - s.r * 0.4 and s.vy > 0:
            s.y = GROUND - s.r * 0.4
            if s.vy < 90:
                s.rest = True
            s.vy *= -0.2; s.vx *= 0.4

    def draw(s, f, d, cam):
        x, y = s.x - cam, s.y
        if s.r < 1.9:
            if 0 <= int(x) < W and 0 <= int(y) < H:
                f[int(y), int(x)] = art.SOIL[s.tone]
            return None
        pts = [(x + math.cos(s.rot + a) * s.r * m, y + math.sin(s.rot + a) * s.r * m) for m, a in s.shape]
        return pts, art.SOIL[s.tone]


def skid(t, dt):
    v = sk_v(t)
    sx = sk_x(t)
    hgt, ang = sk_pose(t)
    lead = 150 + 60 * smooth(t / 2.5) - 40 * smooth((t - 2.8) / 1.6)     # 船在画面里的位置：先偏左，滑的时候让到中间偏左，停下时回到中间
    cam = sx - lead
    f = np.zeros((H, W, 3), np.uint8)
    tile(f, SKY, 0, 0)
    for img, s in ((SK_HILLS, 0.10), (SK_F2, 0.28), (SK_F1, 0.5), (SK_F0, 0.82)):
        over(f, img, -int(round(cam * s)) - 60, 0)
    # 地：湿的黑土，上沿一排草尖；土里的石子跟着地走，看得出速度
    f[GROUND:] = art.WOOD[1]
    f[GROUND] = art.WOOD[3]
    c0 = int(cam)
    xs = np.arange(c0 - 2, c0 + W + 2)
    hsh = (xs * 2654435761 % 1000) / 1000.0
    for wx, hv in zip(xs, hsh):
        px = int(wx - cam)
        if 0 <= px < W:
            if hv < 0.45:
                f[GROUND - 1 - int(hv * 7) % 3:GROUND, px] = art.WOOD[1]      # 草尖
            if hv > 0.93:
                y = GROUND + 4 + int(hv * 9973) % 34
                f[y, px] = art.WOOD[3]                                      # 石子
            if 0.60 < hv < 0.64:
                y = GROUND + 6 + int(hv * 7919) % 30
                f[y, max(0, px - 4):px] = art.WOOD[2]                       # 一小洼水
    # 犁出来的沟：从第二次落地的地方到船尾，中间暗，两边翻起的土
    g0, g1 = sk_x(SK_T1) - 40, sx - 30
    p0 = sk_x(0.38)
    for a, b in ((p0 - 34, p0 + 30), (g0, g1)):
        if t < 0.38 or (a == g0 and t < SK_T1):
            continue
        for wx in range(int(max(a, cam)), int(min(b, cam + W))):
            px = int(wx - cam)
            hv = (wx * 40503 % 997) / 997.0
            f[GROUND:GROUND + 4, px] = art.SOIL[0]
            f[GROUND + 4, px] = art.SOIL[1]
            if hv < 0.6:
                f[GROUND - 1 - int(hv * 5):GROUND, px] = art.SOIL[2 if hv < 0.3 else 1]     # 沟沿上翻起来的土
            if hv > 0.8:
                f[GROUND + 5 + int(hv * 31) % 5, px] = art.SOIL[3]
    # 小树：没撞到的立着，撞过的只剩桩，上半截飞出去
    for i, th in enumerate(SK_HIT):
        tx = sk_x(th) + 58
        over(f, SAP if t < th else STUMP, int(round(tx - cam - 20)), GROUND - SAP.shape[0] + 1)
        if th <= t < th + dt + 1e-6 or (t >= th and not any(b[5] == i for b in SK_BITS)):
            for j in range(9):                             # 断下来的树冠碎成几截
                SK_BITS.append([tx + SK_R.uniform(-8, 8), GROUND - SK_R.uniform(8, 44), v * SK_R.uniform(0.5, 1.1) + 40, SK_R.uniform(-260, -40), SK_R.uniform(2, 7), i, SK_R.uniform(0, 6), SK_R.uniform(-12, 12)])
    # 这一帧新冒出来的东西：越快越多
    contact = hgt < 1.0 and v > 4
    tail_x, nose_x = sx - 44, sx + 62
    if 0.36 <= t < 0.38 + dt or SK_T1 <= t < SK_T1 + dt:    # 砸到地的那一下
        for j in range(110):
            SK_CLODS.append(Clod(sx + SK_R.uniform(-40, 50), v, j % 3 == 0))
        for j in range(40):
            SK_PUFFS.append(Puff(sx + SK_R.uniform(-50, 50), GROUND - SK_R.uniform(0, 8), v * 0.4 + SK_R.uniform(-80, 80), SK_R.uniform(-90, -10), SK_R.uniform(6, 14), SK_R.uniform(0.8, 1.8)))
        for j in range(90):
            SK_SPARKS.append([sx + SK_R.uniform(-40, 30), GROUND - 1, v * SK_R.uniform(-0.2, 0.6) + SK_R.uniform(-120, 60), SK_R.uniform(-320, -40), SK_R.uniform(0.2, 0.7), 0.0])
    if contact:
        n = v / SK_V0
        for j in range(int(n * 20 + SK_R.random())):
            SK_CLODS.append(Clod(nose_x + SK_R.uniform(-18, 4), v, SK_R.random() < 0.18))
        for j in range(int(n * 20 + SK_R.random())):         # 火星：从船底和下尾翼往后甩，拖成一条长尾巴
            px = tail_x + SK_R.uniform(-10, 50)
            SK_SPARKS.append([px, GROUND - 1, v * SK_R.uniform(-0.8, 0.05), SK_R.uniform(-190, -10), SK_R.uniform(0.2, 0.9), 0.0])
        for j in range(int(n * 3.2 + SK_R.random() * 0.8 + 0.2)):    # 扬起来的土烟：留在身后，越积越长
            SK_PUFFS.append(Puff(tail_x + SK_R.uniform(-20, 60), GROUND - SK_R.uniform(1, 12), v * SK_R.uniform(0.1, 0.4), SK_R.uniform(-80, -14), SK_R.uniform(6, 15) * (0.55 + n), SK_R.uniform(1.4, 3.2)))
    elif t >= SK_STOP:                                      # 停下以后：船底烫，雨落上去贴着地冒几缕细白汽；机尾在船后面冒烟
        if SK_R.random() < 0.35:
            SK_PUFFS.append(Puff(sx + SK_R.uniform(-55, 45), GROUND - SK_R.uniform(0, 3), SK_R.uniform(-5, 5), SK_R.uniform(-22, -10), SK_R.uniform(1.2, 2.1), SK_R.uniform(0.5, 1.0)))
        if SK_R.random() < 0.22:
            SK_PUFFS.append(Puff(tail_x + SK_R.uniform(-4, 14), GROUND - SK_R.uniform(14, 26), SK_R.uniform(-14, -4), SK_R.uniform(-30, -16), SK_R.uniform(9, 12), SK_R.uniform(1.6, 2.6)))
    for o in SK_PUFFS:
        o.glow = False
        o.step(dt)
    for o in SK_CLODS:
        o.step(dt)
    for p in SK_PUFFS:                                      # 船后面的烟
        if p.r >= 9:
            p.draw(f, cam)
    # 船
    a_i = int(round(max(-7, min(8, ang))))
    simg = SK_SHIPS[a_i].copy() if t >= 0.38 else SKF[int(t * 14) % 2].copy()
    if t >= SK_STOP + 1.25:
        simg = SK_OPEN.copy()
    solid = simg[..., 3] > 0
    heat = 0.0 if t < 0.38 else max(0.0, 1.0 - max(0.0, t - SK_STOP) / 1.6) * min(1.0, 0.35 + v / 300.0 + (0.3 if t >= SK_STOP else 0))
    if heat > 0.05:                                         # 船底磨得发红：最底下一圈
        under = solid & ~np.roll(solid, -1, 0)
        under2 = solid & ~np.roll(solid, -2, 0) & ~under
        simg[under, :3] = HOT[2] if heat > 0.8 else HOT[1] if heat > 0.4 else HOT[0]
        if heat > 0.5:
            simg[under2, :3] = HOT[0]
    oy = GROUND - 14 - hgt
    tmp = np.zeros((H, W, 3), np.uint8)
    x0, y0 = int(round(sx - cam - 100)), int(round(oy - 55))
    tmp[:] = f
    over(tmp, simg, x0, y0)
    f[:GROUND + 3] = tmp[:GROUND + 3]                       # 肚皮陷进土里三格，再往下被土盖住
    # 机头前面拱起来的土堆：滑得越远堆得越高，停下以后留着
    if t >= SK_T1:
        pile = min(11.0, (sx - sk_x(SK_T1)) / 60.0)
        pil = Image.fromarray(f); d = ImageDraw.Draw(pil)
        nx = nose_x - cam
        d.polygon([(nx - 22, GROUND + 2), (nx - 6, GROUND - pile), (nx + 4, GROUND - pile * 0.8), (nx + 20, GROUND + 2)], fill=art.SOIL[1])
        d.polygon([(nx - 6, GROUND - pile), (nx + 4, GROUND - pile * 0.8), (nx + 20, GROUND + 2), (nx + 6, GROUND + 2)], fill=art.SOIL[2])
        f = np.array(pil)
    for p in SK_PUFFS:
        if p.r < 9:
            p.draw(f, cam)
    pil = Image.fromarray(f); d = ImageDraw.Draw(pil)
    polys = []
    for c in SK_CLODS:
        r = c.draw(f, d, cam)
        if r:
            polys.append(r)
    pil = Image.fromarray(f); d = ImageDraw.Draw(pil)
    for pts, col in polys:
        d.polygon(pts, fill=col)
    for b in SK_BITS:                                       # 树冠的碎截
        b[3] += 620 * dt; b[0] += b[2] * dt; b[1] += b[3] * dt; b[6] += b[7] * dt
        if b[1] > GROUND - 1:
            b[1] = GROUND - 1; b[2] *= 0.5; b[3] *= -0.2; b[7] *= 0.3
        x, y, r = b[0] - cam, b[1], b[4]
        d.polygon([(x + math.cos(b[6]) * r, y + math.sin(b[6]) * r), (x + math.cos(b[6] + 2.4) * r * 0.5, y + math.sin(b[6] + 2.4) * r * 0.5), (x + math.cos(b[6] + 3.9) * r * 0.5, y + math.sin(b[6] + 3.9) * r * 0.5)], fill=art.WOOD[0])
    if t >= SK_STOP + 1.25:                                 # 舱门弹出去：先往外蹦，翻着落到地上
        k = t - SK_STOP - 1.25
        hx, hy = sx - cam - 22 + 46 * min(k, 0.62), GROUND - 22 - 110 * k + 310 * k * k
        if hy > GROUND - 2:
            hx, hy = sx - cam - 22 + 46 * 0.62, GROUND - 2
            d.rectangle((hx - 9, hy - 1, hx + 9, hy + 1), fill=(42, 51, 56)); d.line((hx - 9, hy - 2, hx + 9, hy - 2), fill=(61, 69, 72))
        else:
            c, sn = math.cos(k * 13), math.sin(k * 13)
            d.polygon([(hx + c * 8 - sn * 10, hy + sn * 8 + c * 10), (hx - c * 8 - sn * 10, hy - sn * 8 + c * 10), (hx - c * 8 + sn * 10, hy - sn * 8 - c * 10), (hx + c * 8 + sn * 10, hy + sn * 8 - c * 10)], fill=(42, 51, 56))
    f = np.array(pil)
    for sp in SK_SPARKS:                                    # 火星
        sp[5] += dt
        if sp[5] > sp[4]:
            continue
        sp[3] += 420 * dt; sp[0] += sp[2] * dt; sp[1] += sp[3] * dt
        if sp[1] > GROUND:
            sp[1] = GROUND - 1; sp[3] *= -0.35
        k = sp[5] / sp[4]
        col = HOT[2] if k < 0.3 else HOT[1] if k < 0.65 else HOT[0]
        for i in range(3 if k < 0.5 else 2):
            px, py = int(sp[0] - cam - sp[2] * 0.008 * i), int(sp[1] - sp[3] * 0.008 * i)
            if 0 <= px < W and 0 <= py < H:
                f[py, px] = col
    # 贴着镜头掠过去的草丛：最前面一层，比地走得快
    for i, (a, b, c) in enumerate(FRONT):
        wx = i * 53.0 + a * 40
        px = int(wx - cam * 1.5)
        if -30 < px < W + 30:
            for j in range(int(5 + b * 6)):                  # 一丛：几片往两边歪的尖叶子
                hh = int(8 + c * 14 + (j * 37 % 9))
                lean = (j - (5 + b * 6) / 2) * 0.35
                for yv in range(hh):
                    q = int(px + j * 2 + lean * yv * 0.5)
                    wv = 2 if yv < hh * 0.5 else 1
                    if 0 <= q < W - wv:
                        f[H - 1 - yv, q:q + wv] = art.WOOD[0]
    f = f.astype(np.int16)
    # 火星照亮船底下那一片（两档硬边）
    if contact:
        n = v / SK_V0
        yy, xx = np.mgrid[0:H, 0:W]
        dd = ((xx - (sx - cam - 10)) / 9.0) ** 2 + (yy - GROUND - 2) ** 2          # 湿土上一片扁的反光
        add(f, ((dd < (9 * n + 3) ** 2) & (yy > GROUND)).astype(float), HOT[1], 0.16 * n + 0.04)
        add(f, ((dd < (5 * n + 2) ** 2) & (yy > GROUND)).astype(float), HOT[2], 0.14 * n + 0.03)
        up = ((xx - (sx - cam - 10)) / 3.0) ** 2 + ((yy - GROUND) * 1.0) ** 2      # 火星堆里往上映的一团光
        add(f, ((up < (20 * n + 5) ** 2) & (yy <= GROUND)).astype(float), HOT[1], 0.07 * n)
    f = np.clip(f, 0, 255).astype(np.uint8)
    rain(f, T_BACK + t, 1.0)
    # 抖：越快越厉害，砸地那两下最大
    sh = 3.2 * v / SK_V0 if contact else 0.0
    for th in (0.38, SK_T1) + SK_HIT:
        if th <= t:
            sh += (7.0 if th in (0.38, SK_T1) else 3.0) * math.exp(-(t - th) * 5.0)
    if t >= SK_STOP:
        sh += 2.5 * math.exp(-(t - SK_STOP) * 6.0)
    dy = dx = 0
    if sh > 0.4:
        dy, dx = int(round(SK_R.uniform(-sh, sh))), int(round(SK_R.uniform(-sh, sh) * 0.5))
        dy, dx = max(-8, min(8, dy)), max(-8, min(8, dx))
    return np.pad(f, ((22, 8), (8, 8), (0, 0)), mode="edge")[8 - dy:8 - dy + H, 8 - dx:8 - dx + W]      # 整个画面往下挪 14 格：地面压低一点，天多一点


# ---------------------------------------------------------------- 整段
def frame(i, prev_wt):
    t = i / FPS
    wt = world_time(t)
    dt = wt - prev_wt
    if t >= T0 and not CHUNKS:
        burst()
    if t >= T_BACK:
        return skid(t - T_BACK, 1.0 / FPS), wt
    if T_CLOSE <= t < T_BACK:
        f = close(t)
    else:
        f = wide(t, wt, dt)
    # 抖：墙里闷响时一点点，撞出来那一下最大
    sh = 0.0
    if T_RUMBLE < t < T0:
        sh = 1.0 + 1.4 * (t - T_RUMBLE) / (T0 - T_RUMBLE)
    elif t >= T0:
        sh = 7.0 * math.exp(-(t - T0) * 2.2) + (2.0 * math.exp(-(t - T_BACK) * 3) if t >= T_BACK else 0)
    if T_CLOSE <= t < T_BACK:
        sh = 1.5
    if sh > 0.4:
        dy, dx = int(round(R.uniform(-sh, sh) * 0.6)), int(round(R.uniform(-sh, sh)))
        f = np.pad(f, ((8, 8), (8, 8), (0, 0)), mode="edge")[8 - dy:8 - dy + H, 8 - dx:8 - dx + W]
    f = f.astype(np.int16)
    if T0 <= t < T0 + 0.2:                                   # 撞出来那一下：整屏一亮，几帧退掉
        k = 1 - (t - T0) / 0.2
        f = f + (np.array((236, 214, 170)) - f) * (0.6 * k ** 2)
    if t < 0.7:
        f = f * smooth(t / 0.7)
    return np.clip(f, 0, 255).astype(np.uint8), wt


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    only = None
    for a in sys.argv[2:]:
        if a.startswith("--only="):
            only = [int(v) for v in a[7:].split(",")]
    wt = 0.0
    for i in range(int(T_END * FPS)):
        f, wt = frame(i, wt)
        if only is None or i in only:
            Image.fromarray(f).save(out / ("%04d.png" % i))
    print("frames", int(T_END * FPS))


if __name__ == "__main__":
    main()
