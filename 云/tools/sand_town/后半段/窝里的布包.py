"""赶集客栈房顶那只窝里露着的半只布包。三行：露半只、出来一截、没有。形状抄赶集路桥上那只（tether/布包.png），布换成尺叔那种浅的。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/后半段/窝里的布包.py 出到哪个文件夹
窝里的布包.png：一格 72×64，左上角 = 窝图左上角 (-8, -30) = 顶 - (50, 63)。12 格一行：0 停着；1～6 打呼时草和布角晃，循环；
  7 攥住 8 绷紧 9、10 仰到底来回抖 11 松开。她的手在哪见 手心，照 仰着拽_手放低那版_新手点.md（12-25 改过，手在胸口下头，布从窝里横着拽出来）。
窝里的布包_整只.png：离了窝以后的那只，64×64，换了色的 tether/布包.png 第 0 格。"""
import math, random, sys
from pathlib import Path
from PIL import Image
W, H, OX, OY = 72, 64, 8, 30
前 = Image.open('art/newlook/nest/窝_三_前.png').convert('RGBA')
草 = ((66, 34, 28), (98, 52, 34), (134, 80, 44), (168, 108, 58), (196, 138, 78))
布 = ((104, 76, 68), (134, 111, 98), (163, 142, 124), (185, 164, 145), (203, 183, 163), (220, 202, 181), (236, 218, 192), (252, 238, 214)); 红 = ((112, 34, 38), (146, 48, 46), (176, 72, 58))
顶 = lambda x: next((y for y in range(17, 34) if 前.getpixel((max(0, min(83, x)), y))[3] > 127), 18)      # 17 以上是翘着的草，不算沿
手心 = {1: (18, 9), 2: (14, 10), 3: (6, 12), 4: (11, 10), 5: (2, 15), 6: (10, 14)}      # 窝图里。她站在顶往西 36 格，格子里的 (x, y) = 这里 + (32, 37)
行 = [((25, 13), (24, 0)), ((21, 9), (16, -4))]          # 布包肚子正中、结在哪。东边别过 37，飞碟的眼睛在那儿
def 画包(点, 肚, 结, 胖=1., 甩=0, 攥=False):
    """一块布兜起来打个结：肚子圆，褶子往结上收，两道红条；结上两只布角一长一短，都往她那边倒"""
    (bx, by), (kx, ky) = 肚, 结; L = math.hypot(kx - bx, ky - by); ux, uy = (kx - bx) / L, (ky - by) / L; vx, vy = -uy, ux; R = 11.5 * 胖
    def 宽(t):
        if t < 0: return R * math.sqrt(max(0, 1 - (t * L / 8.5) ** 2))
        k = min(max((t - .1) / .85, 0), 1); k = k * k * (3 - 2 * k); return R + (2.2 - R) * k
    for y in range(int(by) - 30, int(by) + 16):
        for x in range(int(bx) - 30, int(bx) + 20):
            t = ((x - bx) * ux + (y - by) * uy) / L; w = 宽(t) if t * L > -8.5 and t <= 1 else 0
            if w < 1: continue
            v = ((x - bx) * vx + (y - by) * vy) / w
            if abs(v) > 1: continue
            c = 5 if v > .45 else 4 if v > -.25 else 3 if v > -.65 else 2
            for f, 起 in ((-.6, .25), (-.12, .1), (.36, .32), (.7, .5)):      # 褶子：越靠近结越密
                if t > 起 and abs(v - f - .06 * math.sin(t * 6)) < .1: c -= 2
            if t < -.25: c -= 1
            弯 = t + .12 * v * v
            if -.08 < 弯 < .14: c = None; q = 红[1 if v < -.2 or abs(v - .36) < .1 else 2]
            elif .22 < 弯 < .28: c = None; q = 红[1]
            if v > .86 or (t > .75 and v > .5): c = 7
            点(x, y, 布[max(c, 1)] if c is not None else q)
    def 角(折, 粗):
        for i in range(len(折) - 1):
            (x0, y0), (x1, y1) = 折[i], 折[i + 1]
            for k in range(9):
                u = (i + k / 8) / (len(折) - 1); x = x0 + (x1 - x0) * k / 8; y = y0 + (y1 - y0) * k / 8; h = round(粗 * (1 - .45 * u))
                for j in range(h): 点(kx + x, ky + y + j - h / 2, 布[7 if j == 0 else 2 if j == h - 1 else 5])
    if not 攥: 角([(1, -1), (-3, -4), (-8, -4 - 甩), (-12, 1 - 甩)], 4)
    角([(0, -1), (3, -4), (7, -5 + 甩)], 3.4)
    for j, l in enumerate(((3, 5, 6, 7), (2, 4, 5, 6, 7), (1, 2, 4, 5, 3), (1, 2, 1))):
        for i, c in enumerate(l): 点(kx - 2 + i, ky - 2 + j, 布[c])
    for i in range(-3, 4):                               # 系口那根红绳，绕两道，绳头耷拉一截
        for j in (2, 3): 点(kx + vx * i - ux * j, ky + vy * i - uy * j, 红[2 if (i + j) % 3 else 1])
    for k in range(6): 点(kx + 3 + (k > 2), ky + 3 + k, 红[2 if k % 2 else 1])
def 绷(点, 根, 尖, 宽, 垂, 抖=0):
    """从布包扯到她手里的那条布角：根上宽、手里窄，褶子都往手里收。垂 = 中间坠几格，0 = 绷直"""
    (x0, y0), (x1, y1) = 根, 尖; n = max(int(math.hypot(x1 - x0, y1 - y0) * 3), 1); L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    if ny > 0: nx, ny = -nx, -ny                          # 法线朝上
    for i in range(n + 1):
        t = i / n; w = 宽 * (1 - t) ** 1.25 + 2.2; cx = x0 + (x1 - x0) * t; cy = y0 + (y1 - y0) * t + 垂 * 4 * t * (1 - t) + (抖 if .2 < t < .8 else 0)
        for j in range(int(w * 3) + 1):
            v = j / (w * 3); u = v * w - w / 2; c = 7 if v > .86 else 5 if v > .66 else 2 if .56 < v <= .66 and t < .85 else 4 if v > .34 else 1 if .24 < v <= .34 and t < .7 else 3 if v > .12 else 1
            点(cx + nx * u, cy + ny * u, 红[1 if v < .5 else 2] if .3 < t < .42 else 布[c])
    for k in range(4): [点(x1 - 2 - k, y1 - 1 + k * k * .3 + j, 布[7 if j == 0 else 2 if j == 2 else 5]) for j in range(3 - k // 2)]      # 拳头后头露出来一小截布角，朝她那边，不往地上耷拉
def 搭(点, x, 长, 晃):
    """耷拉在窝沿外头的那一角：从窝沿上翻出来，越往下越窄，受光那边（东）一条亮边，一道红条"""
    宽 = 19; 沿 = 顶(round(x)) - 2
    for i in range(长 + 1):
        t = i / 长; l = x - 宽 / 2 + t ** 1.1 * 6 + 晃 * t * t; r = x + 宽 / 2 - t ** .8 * 12 + 晃 * t * t
        for X in range(round(l), round(r) + 1):
            v = (X - l) / max(r - l, 1); 折 = abs(v - .34) < .09 or t < .6 and abs(v - .68) < .06
            c = 布[7 if X >= round(r) or i == 0 and v > .4 else 2 if 折 or X == round(l) else 6 if v > .55 else 5 if v > .4 else 4]
            if .5 < t < .66: c = 红[1 if 折 or v < .4 else 2]
            点(X, 沿 + i + (1 if v < .15 and t < .3 else 0), c)
混 = lambda a, b, k: tuple(p + (q - p) * k for p, q in zip(a, b))
def 格(态, 抖=0, 压=1., 飞=0, 坑=0., 角=None, 手=None, 垂=0., 颤=0):
    im = Image.new('RGBA', (W, H)); r = random.Random(5)
    def 点(x, y, c):
        x, y = math.floor(x + .5) + OX, math.floor(y + .5) + OY
        if 0 <= x < W and 0 <= y < H: im.putpixel((x, y), (*c, 255))
    if 坑:
        for i, xx in enumerate(range(13, 40)):
            深 = round((4.2 * math.sin(math.pi * i / 26) + (i * 7 % 3) * .5) * 坑)
            for d in range(深): 点(xx, 顶(xx) + d, 草[0] if d < 深 - 1 else 草[1])
    if 态:
        画包(点, *态, 胖=压, 甩=math.sin(math.tau * 抖 / 6) if 抖 else 0, 攥=bool(手))
        q = im.copy()
        for xx in range(84):
            if not 0 <= xx + OX < W: continue
            t = 顶(xx) + (xx * 5 % 3 == 0)
            for yy in range(t, 34):
                X, Y = xx + OX, yy + OY; c = 前.getpixel((xx, yy))
                if Y >= H or c[3] < 128 or 飞 > .8: continue
                if im.getpixel((X, Y))[3]: q.putpixel((X, Y), (*(草[0] if yy < t + 1 else 草[1] if yy < t + 2 and xx % 2 else c[:3]), 255))
        im = q
    中 = 态[0][0] if 态 else 26
    for i in range(16):
        x0 = 9 + i * 2.8 + r.uniform(-.8, .8); n = r.randint(5, 9); 歪 = r.uniform(-.5, .5) + (.35 if x0 > 中 else -.35); c = 草[r.choice((2, 2, 3, 3, 4))]
        if 态 and abs(x0 - 中) < 13:
            if i % 4: continue
            n = 3
        a = .5 * math.sin(math.tau * 抖 / 6 + i * 1.7) * (.6 + .4 * (i % 3)) if 抖 else 0
        for k in range(-2, n):
            u = max(k, 0) / n; 点(x0 + round((歪 + a * 1.6) * u * u * n * .9), 顶(round(x0)) + 1 - k, c if k < n - 2 else 草[4] if c != 草[2] else 草[3])
    if 态 and 角: 搭(点, *角)
    if 态 and 手: 绷(点, 态[1], 手, 3.6, 垂, 颤)
    for i in range(5 if 飞 else 0):
        x = 中 - 6 + i * 5 - (6 + i * 2) * 飞; y = 8 - 13 * 飞 * (1 - .1 * i) + 24 * 飞 * 飞
        for k in range(3):                               # 飞起来的草在布后头，落在白布上像涂鸦
            X, Y = math.floor(x + k + .5) + OX, math.floor(y + (k * (1 if i % 2 else -1)) // 2 + .5) + OY
            if 0 <= X < W and 0 <= Y < H and not im.getpixel((X, Y))[3]: im.putpixel((X, Y), (*草[3 if i % 2 else 2], 255))
    return im
角0 = lambda k: (22, 15, 1.6 * math.sin(math.tau * k / 6) if k else 0)
角1 = lambda k: (16, 14, 1.6 * math.sin(math.tau * k / 6) if k else 0)
移 = lambda 态, dx, dy, kx=0, ky=0: ((态[0][0] + dx, 态[0][1] + dy), (态[1][0] + dx + kx, 态[1][1] + dy + ky))
def 出():
    s = Image.new('RGBA', (W * 12, H * 3)); 贴 = lambda im, c, r: s.paste(im, (c * W, r * H)); A, B = 行
    for i in range(7): 贴(格(A, i, 角=角0(i)), i, 0); 贴(格(B, i, 坑=.5, 角=角1(i)), i, 1); 贴(格(None, i, 坑=1), i, 2)
    # 拽着的：包侧过来，结朝着她，布从结到手一条横的。攥住时手就搭在结上；仰到底包给扯长、压扁，布绷直
    贴(格(((27, 12), (21, 6)), 2, 角=(23, 12, 0), 手=手心[1]), 7, 0); 贴(格(((28, 12), (20, 9)), 3, .96, 角=(23, 10, 0), 手=手心[2]), 8, 0)
    for j in (0, 1): 贴(格(((29, 12), (19 - j, 11)), 3 + j * 2, .88, .15, .1, 角=(22, 8, j), 手=手心[3], 颤=j), 9 + j, 0)
    贴(格(((22, 11), (15, 5)), 5, 1.06, .6, .5, 角=(17, 11, 3), 手=手心[4], 垂=1), 11, 0)
    贴(格(((23, 10), (18, 4)), 2, 坑=.5, 角=(16, 11, 0), 手=手心[1]), 7, 1); 贴(格(((25, 10), (18, 9)), 3, .96, 坑=.55, 角=(16, 9, 0), 手=手心[2]), 8, 1)
    for j in (0, 1): 贴(格(((25, 11), (15 - j, 12)), 3 + j * 2, .86, .2, .7, 角=(15, 7, j), 手=手心[5], 颤=j), 9 + j, 1)
    贴(格(((13, 17), (12, 6)), 5, 1.14, 1, 1), 11, 1)      # 整只离了窝：一下子弹回鼓的
    return s
def 整只():
    im = Image.new('RGBA', (64, 64)); 画包(lambda x, y, c: im.putpixel((math.floor(x + .5), math.floor(y + .5)), (*c, 255)), (32, 52), (31, 39)); return im
if __name__ == '__main__':
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); 出().save(o / '窝里的布包.png'); 整只().save(o / '窝里的布包_整只.png'); print('窝里的布包', W * 12, H * 3)
