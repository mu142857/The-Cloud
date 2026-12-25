"""坑壁梯顶通岔渠口的洞：原来只有 41 格宽、27 格高，她一站正好全挡住，像对着墙蹲下去。往外扩一圈（57×41），带一圈让水和身子磨圆的边沿。
出 云/art/sand_town/坑壁洞_水帘/洞沿_坑壁.png + 件.json（世界坐标，cliff 2）。洞沿和 坑壁洞.py 一样；水是从洞顶石沿翻下来的那版，另有停水十格、湿印子三格。走路的石台一格不动。
python3 -B 坑壁洞_水帘.py      在项目根跑，读游戏里 sand_tukeng 的 cliff"""
import importlib, json, random, sys
from pathlib import Path
import numpy as np
from PIL import Image
出 = Path('云/art/sand_town/坑壁洞_水帘'); 出.mkdir(parents=True, exist_ok=True); X0, Y0, W, H = 3520, 508, 84, 56; H2 = 130      # H2：咬缝往下多管一截
崖 = np.array(Image.open('cloud_steam/art/newlook/areas/sand_tukeng/cliff.png').convert('RGBA'))[Y0 - 220:Y0 - 220 + H2, X0 - 3100:X0 - 3100 + W].astype(int)
地 = 560; 顶点 = [(3533, 561), (3532, 550), (3535, 539), (3540, 531), (3548, 524), (3557, 521), (3566, 520), (3575, 523), (3583, 530), (3588, 539), (3590, 550), (3589, 561)]
r = random.Random(5); a = np.zeros((H, W, 4), np.uint8)
def 半宽(y):                                                  # 这一行洞从哪列到哪列
    左 = [p for p in 顶点[:7]]; 右 = [p for p in 顶点[6:]]
    if y < 520: return None
    f = lambda L: np.interp(y, [p[1] for p in L], [p[0] for p in L])
    return f(左[::-1]) + 抖[y % 60], f(右) - 抖[(y * 7 + 3) % 60]
抖 = []; v = 0
for k in range(60): v = max(-1, min(1, v + r.choice((-1, 0, 0, 0, 1)))) if k % 2 else v; 抖.append(v)
洞 = np.zeros((H, W), bool)
for y in range(520, 地 + 1): L, R = 半宽(y); 洞[y - Y0, round(L) - X0:round(R) - X0 + 1] = True
旧洞 = (崖[:H, :, 0] < 46) & (崖[:H, :, 1] < 18); 旧洞[:, :3540 - X0] = False; 旧洞[:, 3581 - X0:] = False; 旧洞[:533 - Y0] = False; 旧洞[地 + 1 - Y0:] = False
def 距(m):                                                    # 每格离 m 有几格（城市距离，够用）
    d = np.where(m, 0, 99)
    for _ in range(8): d = np.minimum(d, 1 + np.minimum.reduce([np.roll(d, 1, 0), np.roll(d, -1, 0), np.roll(d, 1, 1), np.roll(d, -1, 1)]))
    return d
# 洞左边崖上有一道从上到下的直切缝（x=3544 上下），按行左右错开几格咬住，只在洞外头
缝错 = [round(3.2 * np.sin(y / 5.1) + 2.4 * np.sin(y / 2.3 + 1) + 1.6 * np.sin(y / 11. + 2)) for y in range(H2)]
def 咬缝(a, 崖, 台顶, 台底):
    for y in range(H2):
        行 = 崖[y, 3536 - X0:3553 - X0, :3].sum(-1); g = np.abs(np.diff(行)); k = int(g.argmax())
        if g[k] < 40 or 台顶 <= y + Y0 < 台底: continue
        c0 = 3537 - X0 + k; n = 缝错[y]
        for t in range(abs(n)):                                # n>0：左边的暗往右伸；n<0：右边的亮往左伸
            x, 来 = (c0 + t, c0 - 1 - t) if n > 0 else (c0 - 1 - t, c0 + t)
            if a[y, x, 3] == 0 and not (y < H and (洞[y, x] or 旧洞[y, x])) and 崖[y, x, 3]: a[y, x] = (*崖[y, 来, :3], 255)
def 画(崖, 晚):
    r = random.Random(6); a = np.zeros((H2, W, 4), np.uint8)
    外 = 距(洞); 内 = 距(~洞); 旧外 = 距(旧洞)
    暗 = np.array([1, 1, 1.]) if not 晚 else np.array([.78, .62, .60]); 黑 = tuple(int(q) for q in np.median(崖[:H][旧洞][:, :3], 0)); 沿宽 = lambda x, y: 3.2 + 1.5 * np.sin(x / 5.3 + 1) + 1.2 * np.sin(y / 4.1) + (1.3 if y > 540 else 0)
    for y in range(H):
        for x in range(W):
            wx, wy = x + X0, y + Y0
            if wy > 地: continue
            if 洞[y, x]:
                    k = 1.45 if 内[y, x] == 1 else 1.2 if 内[y, x] <= 3 + (wx % 7 == 2) else 1.; a[y, x] = (*(min(255, round(c * k)) for c in 黑), 255); continue
            d, w, 磨 = 外[y, x], 沿宽(wx, wy), False
            if d > w + 2 or not 崖[y, x, 3]: continue
            底 = 崖[y, x, :3]
            if 旧洞[y, x]: 底 = 崖[y, 3595 - X0, :3]
            左边 = wx < 3561; 低 = wy > 536; 上 = not 低 and wy < 530
            if d <= w:                                             # 边沿：贴着洞的一圈磨得又圆又亮，往外落回石头本来的颜色
                磨 = 低 and d <= 2 and (np.sin(wy / 3.7 + (0 if 左边 else 2)) > -.55)
                if d == 1: c = (188, 138, 104) if 磨 and not 左边 else (164, 112, 82) if 磨 else (118, 72, 56) if 上 else (138, 88, 66)
                elif 磨: c = (150, 98, 72)
                else: t = .55 if d <= w - 1 else .3; c = tuple(int(q * (1 - t) + z * t) for q, z in zip(底, np.array((132, 84, 64)) * 暗))
            else: c = tuple(int(q * (.80 if 左边 or 上 else .74)) for q in 底) if d <= w + 1 or r.random() < .4 else None     # 边沿外头一道浅沟，断断续续
            c = c if c is None or d > w else tuple(int(q * z) for q, z in zip(c, 暗)) if d == 1 or 磨 else c
            if c is not None and not (d > w and np.sin(wx / 4.3 + wy / 6.1) < -.45): a[y, x] = (*c, 255)
    for x, y, n in ((3538, 526, 5), (3585, 527, 6), (3570, 516, 4)):       # 三道裂，顺着扩开的边往外走
        for k in range(n): a[y - Y0 - k, x - X0 + (1 if x > 3561 else -1) * (k * 2 // 3)] = ((74, 34, 28, 255) if not 晚 else (34, 14, 14, 255))
    for x0, x1 in ((3546, 3553), (3568, 3576)):                    # 脚底下磨出来的两道亮槽，压在洞里最低那行，不动石台
        for x in range(x0, x1): a[地 - Y0, x - X0] = ((96, 52, 42, 255) if not 晚 else (62, 28, 26, 255))
    咬缝(a, 崖, 559, 571); return a
def 存(a, 名, over, 说, **更):
    ys, xs = np.nonzero(a[..., 3]); x0, y0, x1, y1 = (int(q) for q in (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); Image.fromarray(a[y0:y1, x0:x1]).save(出 / f'{名}.png'); 件.append(dict(名=名, at=[X0 + x0, Y0 + y0], size=[x1 - x0, y1 - y0], over=over, 说=说, **更)); print(名, 件[-1]['at'], 件[-1]['size'])
件 = []; 晚崖 = np.array(Image.open('cloud_steam/art/jing/新/晚/坡_坑底.png').convert('RGBA'))[Y0 - 220:Y0 - 220 + H2, X0 - 3100:X0 - 3100 + W].astype(int)
午 = 画(崖, False); 夜 = 画(晚崖, True); 漏 = (午[..., 3] > 0) & (夜[..., 3] == 0) & (晚崖[..., 3] > 0); 夜[漏] = np.concatenate([晚崖[..., :3], np.full((H2, W, 1), 255)], -1)[漏]      # 中午盖住的地方，傍晚都要有自己的颜色
存(午, '洞沿_坑壁', ['cliff', 2], '坑壁梯顶的洞扩大一圈，磨圆的边沿')
存(夜, '洞沿_坑壁_晚', ['cliff', 3], '同一圈边沿，傍晚的颜色', 晚=True, 装进="art/jing/新/晚/坡_洞沿_坑壁.png")
# 水没停的时候（闸板没抬）：水从洞顶那道石沿上翻出来往下挂，宽到差不多盖住整个洞，两边露一点黑；砸在洞底缺缺角角的石沿上，从缺口接着淌，再砸在凸石上溅开。石沿就是能站的石台：一大两小三块，站的宽窄、高低和原来一样；水停前后同一套石头，一格不变，只有湿和干。
# 洞口水 八格循环；洞口水_停 十格：两边先收，越来越细，断成一截一截，最后剩石头上一片湿，接到干洞
SX, SY, SW, SH = 3526, 512, 72, 92; 长 = '长' in sys.argv; 停格, 流格 = (23, 20) if 长 else (13, 10)      # 停水十格 + 湿印子三格是游戏用的。加「长」出另一份：水断二十格（两秒，没有重复格），前十五格收窄变细，后五格断掉，放 二十三格/
阶 = np.array(Image.open('云/art/sand_town/地上地下/石棱_坑壁梯.png').convert('RGBA'))[..., 3] > 0; 阶层 = np.zeros((SH, SW), bool); 阶层[570 - SY:, 3546 - SX:3546 - SX + 25] = 阶[:SH - (570 - SY)]
R8 = np.random.RandomState(21); 粗 = np.convolve(R8.rand(SW + 8), np.ones(5) / 5, 'same')[4:-4]; 粗 = (粗 - 粗.min()) / np.ptp(粗); 细 = R8.rand(SW); 调 = .55 * 粗 + .45 * 细; 错 = R8.randint(0, 24, SW); 错 = np.where(R8.rand(SW) < .5, np.roll(错, 1), 错); 亮长 = np.where(调 > .66, R8.randint(3, 7, SW), 0); 洞噪 = R8.rand(3, SW)
石 = [(3530, 3542, 560, 7), (3543, 3574, 561, 8), (3576, 3591, 561, 6)]      # 左、右、顶、厚：中间最宽最平，右上角缺一块；左边略高，右边薄
def 沿图(崖, 晚):
    """石沿（干的）：盖住原来那条笔直的亮线。回两张：颜色、有没有"""
    亮, 次, 中, 暗 = ((204, 158, 118), (168, 116, 84), (122, 70, 53), (78, 38, 32)) if not 晚 else ((172, 98, 60), (138, 72, 46), (82, 40, 31), (48, 20, 18)); O = np.zeros((SH, SW, 3)); M = np.zeros((SH, SW), bool)
    def 画(x, y, c): O[y - SY, x - SX] = c; M[y - SY, x - SX] = True
    for x in range(3530, 3592):                                  # 石头背后和底下：暗的土，把原来的石台全盖住
        for y in range(560 if x < 3543 else 561, 570): 画(x, y, 崖[573 + (y * 5 + x // 6) % 7 - Y0, x - X0, :3] * (.50 if y < 565 else .72 if y < 568 else .88))
    for k, (a, b, 顶, 厚) in enumerate(石):
        for x in range(a, b):
            i, j = x - a, b - 1 - x; 削 = (1 if i < 2 else 0) + (1 if j < 2 else 0)
            if k == 1: 削 = 1 if i == 0 else 4 if j == 0 else 3 if j < 3 else 1 if j < 5 or i in (13, 14) else 0        # 右上角缺一块，当中一处磨凹了
            if k == 2: 削 += i in (6, 7)
            底 = 顶 + 厚 + [0, 1, 1, 0, -1, 0, 1][(x // 3 + k) % 7] - (2 if min(i, j) == 0 else 1 if min(i, j) == 1 else 0)
            for y in range(顶 + 削, 底):
                深 = y - 顶 - 削; c = (亮 if k == 1 and 削 < 2 and (x // 4) % 5 != 2 else 次) if 深 == 0 else 次 if 深 == 1 and i < (b - a) * .55 and (x // 3) % 3 else 中
                if y >= 底 - 2: c = 暗
                elif j == 0: c = np.array(中) * .8
                画(x, y, c)
    for x, y in ((3562, 562), (3562, 563), (3561, 564), (3561, 565), (3560, 566)): 画(x, y, 暗)                        # 大石头上一道裂
    return O, M
凸 = [(3548, 3557, 570), (3563, 3571, 582), (3551, 3557, 590)]      # 水砸到的凸石：左、右、顶
股 = [(3538, 3543, 578), (3547, 3562, 601), (3566, 3578, 597), (3584, 3586, 574)]      # 石沿下头几股：左、右、淌到哪
bn2 = np.array([[np.sin(x / 5.3 + 1.7 * np.sin(y / 4.1)) * .5 + np.sin(x / 2.3 + y / 3.1) * .25 + .5 for x in range(SW)] for y in range(SH)])      # 湿印子先从哪儿干
def 水图(崖, 晚, 停=False):
    沿, 有沿 = 沿图(崖, 晚)
    最亮, 次亮, 中, 薄, 深 = ((227, 198, 162), (196, 166, 136), (130, 98, 85), (92, 61, 54), (62, 32, 34)) if not 晚 else ((226, 158, 106), (193, 133, 89), (108, 62, 43), (72, 37, 28), (40, 18, 15)); 石亮, 石中 = ((158, 106, 78), (112, 63, 49)) if not 晚 else ((132, 66, 42), (74, 36, 29)); n = 停格 if 停 else 8; O = np.zeros((SH, SW * n, 4), np.uint8)
    洞顶 = [next((y for y in range(H) if 洞[y, x + SX - X0]), None) for x in range(SW)]; 心 = 3561
    for f in range(n):
        p = (.07 + .43 * f / 14 if 长 and f < 15 else min(1, (f + 1 - (10 if 长 else 0)) / 10)) if 停 else 0; 湿 = 1 if f < 流格 else (.72, .44, .20)[f - 流格]; 格 = np.zeros((SH, SW, 4), int); 半 = 26 * (1 - p) ** .85 + 4 * (p < 1) if 停 else 99; 斑 = bn2[:, :]
        def 点(x, y, c):
            if 0 <= x - SX < SW and 0 <= y - SY < SH and not 阶层[y - SY, x - SX]: 格[y - SY, x - SX] = (*np.clip(np.asarray(c, float), 0, 255).astype(int), 255)
        def 水色(x, y, 往下):
            k = x - SX; 段 = (y - 3 * f + 错[k]) % 24
            if 停 and p > .35 and 调[k] < (p - .35) * 1.05 + .15: return None                                             # 薄的先没，只剩几缕粗的
            if 停 and p > .5 and (y - 3 * f + 错[k] * 5 + k // 2 * 9) % (17 + k // 2 % 4 * 3) < (p - .5) * 34: return None      # 剩下的一缕一缕各断各的
            if 段 < 亮长[k]: return 最亮 if 1 <= 段 < 亮长[k] - 1 else 次亮
            if 亮长[k] and 段 < 亮长[k] + 6: return 次亮 if 调[k] > .8 else 中
            if 调[k] < .2 + .22 * 往下 and 洞噪[((y - 3 * f) // 8) % 3, k] > .35: return None if 停 else 深             # 薄的地方透出后头的黑
            return 中 if 调[k] > .74 or (调[k] > .45 and 段 > 17) else 薄 if 调[k] > .33 or 段 > 20 else 深
        def 在(x, y): return abs(x - 心 + .8 * np.sin(y / 5.)) <= 半 * (1 - .25 * p * (y - 520) / 60)
        for x in range(SX, SX + SW):                             # 淌湿的石头：石沿底下一条条暗的
            近 = min((max(a - x, x - b + 1, 0) + (99 if y0 < 570 else 0) for a, b, y0 in 股), default=99)
            if 近 <= 2:
                底 = max(q[2] for q in 股 if max(q[0] - x, x - q[1] + 1, 0) == 近) - 2 - 近 * 6 - int(6 * 细[x - SX])
                for y in range(569, 底): 点(x, y, 崖[y - Y0, x - X0, :3] * (.72 if 湿 == 1 else .80 if 湿 > .6 else .87)) if 斑[y - SY, x - SX] < .15 + 湿 or 湿 == 1 else None
        for x in range(SX, SX + SW):                             # 挂在洞里的那一张
            t0 = 洞顶[x - SX]
            if t0 is None or not 3531 <= x <= 3590: continue
            t0 += Y0; 左, 右 = 3535.5 + 1.1 * np.sin(x), 3586.5
            for y in range(t0 - 3, t0): (在(x, y) and 3536 <= x <= 3586) and 点(x, y, 崖[y - Y0, x - X0, :3] * .66)      # 石沿顶上先湿了一片
            for y in range(t0 - 1, 561):
                边 = min(x - (3533 + .12 * (y - 520) + 1.2 * np.sin(y / 4. + 1)), (3589 - .10 * (y - 520) + 1.2 * np.sin(y / 5.)) - x)
                if 边 < 0 or not 在(x, y): continue
                往下 = (y - t0) / max(8, 561 - t0); c = 水色(x, y, 往下)
                if 边 < 2 and (y // 5 + x) % 3 == 0: c = None                                              # 边上几缕，不是一刀切
                if y <= t0: c = 次亮 if 细[(x // 5 * 5) % SW] + .25 * np.sin(x / 2.1) > .30 and not (停 and p > .5) else 中                                # 翻过石沿那一道，亮一线
                elif y == t0 + 1: c = 中 if c is not None else None
                if 停 and p > .62 and y < t0 + (p - .62) * 110 - 14 * 细[(x // 2 * 2 - SX) % SW]: c = None                                   # 上头先断
                if c is not None: 点(x, y, c)
        for y, x in zip(*np.nonzero(有沿)):                        # 湿着的石沿：还是那几块，暗一点，顶上几处反光；停水以后一片一片干回去
            if 湿 == 1 or 斑[y, x] < .1 + 湿:
                点(x + SX, y + SY, 沿[y, x] * (.70 if 湿 == 1 else .80 if 湿 > .6 else .88))
                if 湿 == 1 and (y == 0 or not 有沿[y - 1, x] or 沿[y, x].sum() > 沿[y - 1, x].sum() * 1.6) and (x * 5 + f * (2 if p < 1 else 0)) % 11 < (3 if p < .8 else 1): 点(x + SX, y + SY, 次亮)
        for a, b, 底 in 股:                                       # 从缺口接着往下
            for x in range(a - 1, b + 1):
                for y in range(559, 底):
                    t = (y - 560) / (底 - 560); 中心 = (a + b - 1) / 2 + .9 * np.sin(y / 6. + a); 宽 = (b - a) / 2 * (1 - .5 * max(0, t) ** 1.3)
                    if abs(x - 中心) > 宽 or not 在(x, y) or y > 底 - 9 * 细[x - SX]: continue
                    c = 水色(x, y, .4 + .8 * t)
                    if c is not None and t > .6 and (y - 3 * f + 错[x - SX]) % 8 < (t - .6) * 12: c = None
                    if c is not None: 点(x, y, c)
        def 溅(x0, y0, k, 高, 横):                                # 一颗水珠：跳起来、落下去
            q = ((f + k * 3) % 8) / 8; x = round(x0 + 横 * q); y = round(y0 - 1 - 4 * 高 * q * (1 - q)); q < .8 and 点(x, y, 次亮 if q < .5 else 中)
        力 = 1.0 if not 停 else max(0, 1 - p * 1.35)
        for k, (a, b, y0) in enumerate(凸):
            if 力 < .15: continue
            for x in range(a, b):                                # 石头顶上一层碎水，每格换位置
                顶 = next((y for y in range(y0 - 2, y0 + 4) if 0 <= y - SY < SH and 阶层[y - SY, x - SX]), None)
                if 顶 and (x * 5 + f * 3 + k) % 7 < 4 * 力 and 在(x, y0): 点(x, 顶 - 1, 次亮 if (x + f) % 3 else 中)
            for m in range(int(round((8, 6, 4)[k] * 力))): 溅((a - 1 if m % 2 == 0 else b) + (m // 4) * (1 if m % 2 else -1), y0 + 1, m * 3 + k + m // 3, (6, 5, 4)[k] - m // 3, (4 + m) * (-1 if m % 2 == 0 else 1))
        for m in range(int(7 * 力)): 溅(3540 + m * 7, 560 + m % 2, m * 2 + 1, 3 + m % 3, (3, -3, 4, -4, 2, -2, 3)[m])      # 洞底石沿上也溅
        if 停 and p > .55 and 湿 > .6:                                    # 最后从石沿边上往下滴
            for m, x in enumerate((3550, 3569, 3581)): y = 568 + int((((f - (10 if 长 else 0)) * 2 + m * 3) % 8) ** 1.5); 点(x, y, 次亮); 点(x, y - 1, 中)
        O[:, f * SW:f * SW + SW] = 格
    return O
for 名, q, 晚 in (('洞沿_坑壁', 崖, False), ('洞沿_坑壁_晚', 晚崖, True)):      # 干的石沿并进洞沿那两张，一直在
    e = next(t for t in 件 if t['名'] == 名); i = np.array(Image.open(出 / f'{名}.png').convert('RGBA')); O, M = 沿图(q, 晚); dx, dy = SX - e['at'][0], SY - e['at'][1]
    for y, x in zip(*np.nonzero(M)): i[y + dy, x + dx] = (*np.clip(O[y, x], 0, 255).astype(np.uint8), 255)
    Image.fromarray(i).save(出 / f'{名}.png'); e['说'] += '；连着洞底的石沿'
for 名, q, 晚, 停 in (('洞口水', 崖, False, False), ('洞口水_晚', 晚崖, True, False), ('洞口水_停', 崖, False, True), ('洞口水_停_晚', 晚崖, True, True)):
    去 = 出 / '二十三格' if 长 else 出; 去.mkdir(exist_ok=True)
    if 长 and not 停: continue
    Image.fromarray(水图(q, 晚, 停)).save(去 / f'{名}.png'); 更 = dict(晚=True, 装进=f"art/jing/新/晚/坡_{名.replace('_晚', '')}.png") if 晚 else {}
    件.append(dict(名=名, at=[SX, SY], size=[SW, SH], over=['cliff', 4 if 晚 else 3], 说='水停下来那一段，放一遍就没了' if 停 else '水没停的时候：从洞顶翻下来的水、洞底石沿、溅起来的', 格=停格 if 停 else 8, 除非='wet_wall', **({'只放一遍': True} if 停 else {}), **更))
长 or (出 / '件.json').write_text(json.dumps(件, ensure_ascii=False, indent=1))
