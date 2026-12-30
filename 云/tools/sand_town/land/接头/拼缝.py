"""拼缝.py  砂岩星画死的土和墙：两块素材颜色差不多、中间一条直缝的地方，改在成品图上。
python3 -B 拼缝.py        从 docs/连接处/旧图/8_砂岩星拼缝/ 的原样读，改完写回 planets/art/ 同一张图；跑几遍都一样。
第一次跑会先把原图存进旧图（存的是 陶瓦镇.py 跑过以后的图）。别人在成品图上又改过以后，先删掉旧图里那一张再跑。
做法：同一面土，层往缝那边错着伸过去；不是同一面，画出厚边和影子。颜色只取图里两边现成的。
坐标全是「槐树下」的世界坐标。清单见 docs/连接处/8_砂岩星拼缝/清单.md，编号对得上。"""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
根 = Path(__file__).resolve().parents[4]; 图夹 = 根 / 'planets/art'; 旧 = 根 / 'docs/连接处/旧图/8_砂岩星拼缝'
块 = dict(zhenxi=(-1960, 0), huaishu=(0, 0), yaopo=(1440, -270), tukeng=(3100, 220))
class 张:
    def __init__(s, 路, x, y):
        s.路, s.x, s.y = 路, x, y; 原 = 旧 / 路
        if not 原.exists(): 原.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(图夹 / 路, 原)
        s.a = np.array(Image.open(原).convert('RGBA')); s.原 = s.a.copy()
    def 看(s, x, y): return s.原[y - s.y, x - s.x].copy()
    def 点(s, x, y, c): s.a[y - s.y, x - s.x] = c
    def 乘(s, x, y, k): s.a[y - s.y, x - s.x, :3] = np.clip(s.a[y - s.y, x - s.x, :3] * np.array(k), 0, 255)
    def 错(s, x, 折, 留=None):
        """x 是缝（右边那块的头一列）。折 = [(y, 往右几格), ...]：缝在这几行挪到哪，中间连成斜线；挪过去的地方照缝翻过来取另一边的土"""
        ys = [p[0] for p in 折]
        for y in range(ys[0], ys[-1] + 1):
            d = int(round(np.interp(y, ys, [p[1] for p in 折])))
            for i in range(abs(d)):
                到, 从 = (x + i, x - 1 - i) if d > 0 else (x - 1 - i, x + i)
                if 留 and 留(到, y): continue
                q = s.看(从, y)
                if q[3] and s.看(到, y)[3]: s.点(到, y, q)
    def 存(s): Image.fromarray(s.a).save(图夹 / s.路); print(s.路, int((s.a != s.原).any(-1).sum()), '格')
def 层(k, n): return 张(f'newlook/areas/sand_{k}/{n}.png', *块[k])
亮度 = lambda c: float(c[:3] @ np.array([.3, .59, .11]))

# ---- 镇西 ----
t = 层('zhenxi', 'main')                                                        # 1 地底：右边头一段土发褐，色相分五步从左边的紫走到右边的红褐，明暗一格不动
x = -560; 齿 = [(500, -6), (512, 4), (521, 16), (528, -2), (536, -9), (545, 12), (552, 20), (560, 2), (568, -7), (575, 13), (584, 22), (592, 5), (601, -8), (609, 10), (617, 19), (626, 0), (636, 12), (648, -4), (660, 9), (679, 0)]
图 = t.原[..., :3].astype(float); 亮 = 图 @ np.array([.3, .59, .11]) + 1; 比 = 图 / 亮[..., None]
def 中(y, x0, x1, 半=9): return np.median(比[max(500, y - 半):min(680, y + 半 + 1), x0 + 1960:x1 + 1960].reshape(-1, 3), 0)
石 = lambda xx, y: -557 < xx < -538 and 529 < y < 544
for y in range(504, 680):
    左, 右, j = 中(y, -590, -561), 中(y, -490, -460), np.interp(y, *zip(*齿)); 淡 = min(1, (y - 503) / 12)
    for xx in range(x, -480):
        if 石(xx, y): continue
        级 = min(5, max(0, int((xx - x + j * .7) // 13) + 1)) / 6
        本 = 中(552 if 526 < y < 547 else y, max(xx - 5, x), max(xx - 5, x) + 11, 6); 要 = 左 + (右 - 左) * 级; 退 = min(1, max(0, int((-496 - xx - j * .7) // 9) / 4)) * (.5 if 526 < y < 547 else 1)
        t.a[y, xx + 1960, :3] = np.clip(亮[y, xx + 1960] * (比[y, xx + 1960] + (要 - 本) * 淡 * 退) - 1, 0, 255).round()
新 = t.原; t.原 = t.a.copy(); t.错(x, [(543, 0)] + [(y, j * .6) for y, j in 齿 if y >= 545]); t.原 = 新       #    层再错着伸过去；上头那块石头不碰
t.存()

# ---- 槐树下 ----
t = 层('huaishu', 'main')                                                       # 4、5 街上两个天窗口：左边背光的厚边；东边右侧厚边底下缺的一截补上
土色 = [(112, 66, 50, 255), (86, 44, 36, 255), (60, 26, 23, 255)]
for x0, 顶, 底 in ((819, 405, 426), (1319, 400, 434)):
    for y in range(顶, 底 + 2):
        for i in range(3):
            if y > 底 - (i == 2): continue
            t.点(x0 + i, y, 土色[0] if y < 顶 + 6 else 土色[1] if y < 顶 + 15 + i % 2 else 土色[2])
for y in range(425, 435):
    for x in (1342, 1343): t.点(x, y, t.看(1344, y))
t.存()
t = 层('huaishu', 'cliff')                                                      # 11 大石阶底下的影子
for y in range(20, 37):                                                         #    影子只贴着台阶底一条，右边收成斜的
    边 = 1412 + (36 - y) * 17 / 14
    for x in range(int(边 + 7 - max(0, y - 31)), 1430):
        if 亮度(t.看(x, y)) < 36: t.点(x, y, t.看(1432, max(y, 24)))
斜 = [(18, 0), (24, -1), (30, -4), (36, -7), (41, -8)]
东 = 层('yaopo', 'cliff')
for y in range(18, 42):
    for i in range(-int(round(np.interp(y, *zip(*斜))))): t.点(1439 - i, y, 东.看(1440 + i, y))
t.存()

# ---- 窑坡 ----
t = 东
for y, n in ((118, 7), (119, 6), (120, 3)):                                     # 11 下面那道暗痕：伸过块边，收尖
    for i in range(n): t.点(1440 + i, y, 张('newlook/areas/sand_huaishu/cliff.png', 0, 0).看(1439, y))
def 垛(x0, x1, y0, y1, 光右, 明):                                                  # 3 老窑拱：拱脚悬在半空，两边都往下砌成门垛，落到地上
    色 = [np.array([*(np.array(c) * 明), 255]) for c in ((86, 33, 26), (77, 27, 22), (68, 22, 19), (112, 51, 41))]; y = y0; k = 0
    while y <= y1:
        高 = (5, 4, 5, 6)[k % 4]; 缝 = x0 + ((x1 - x0) * (62, 0, 34, 0, 50)[k % 5]) // 100
        for yy in range(y, min(y + 高, y1 + 1)):
            for x in range(x0, x1 + 1):
                c = 色[(k * 5 + (x > 缝)) % 7 % 2]
                if yy == y + 高 - 1 and (x * 3 + k * 5) % 11 > 1 or (x == 缝 and x > x0 and yy > y): c = 色[2]
                if x == (x1 if 光右 else x0) and yy < y + 高 - 1: c = 色[3]
                t.点(x, yy, c)
            for i in range(1, 4): t.乘((x1 + i) if 光右 else (x0 - i), yy, (.70 + .08 * i,) * 3)
        y += 高; k += 1
垛(2096, 2106, 537, 609, True, 1.); 垛(1907, 1917, 531, 602, False, .82)
for y in range(531, 604):                                                       #    左边门垛朝洞里的棱迎着天光，亮一格；洞里的砖退在后面，落一道影子
    if y < 603: t.点(1917, y, (104, 47, 37, 255) if y > 545 else (86, 36, 29, 255))
    for i in range(3): t.乘(1918 + i, y, (.62 + .12 * i,) * 3)
t.错(2156, [(540, -8), (547, -7), (553, -5), (560, -2), (566, 3), (572, 6), (580, -3), (588, 4), (596, 0)])        # 15 老窑洞壁
t.错(2338, [(553, 0), (556, 5), (561, 7), (567, -4), (574, -8), (582, 3), (589, 7), (596, -5), (604, -8), (612, 4), (621, 0)])    # 16 矿道灯柱左边
t.存()
t = 层('yaopo', 'main')
for y in range(280, 310):                                                       # 2 埋拱：框里的老土换成外面那一层，一直到砖
    砖x = next((x for x in range(2170, 2215) if int(t.看(x, y)[0]) - int(t.看(x, y)[1]) > 38 and t.看(x, y)[0] > 70), 2174)
    for x in range(2168, 砖x):
        if y >= 281 - (x - 2168) * .12: t.点(x, y, t.看(2167 - (x - 2168) % 20, y))
for a, b, 外 in ((2009, 2017, -1), (2043, 2051, 1)):                             # 14 砖烟道两旁的暗方块：换成外面的土，贴着烟道留两格影子
    for y in range(471, 485):
        for x in range(a, b + 1):
            源 = 2008 - (x - a) % 5 if 外 < 0 else 2 * b + 1 - x
            if t.看(x, y)[3] and 亮度(t.看(源, y)) < 45: t.点(x, y, t.看(源, y))
for y in range(618, 645):                                                       # 18 埋着的石台右头：断口斜着进土里
    收 = int(round(np.interp(y, [618, 625, 632, 636, 639, 640, 641, 642, 643], [24, 15, 8, 5, 4, 2, 4, 7, 7])))
    for i in range(收): t.点(1944 - i, y, t.看(1945 + i, y))
t.存()

# ---- 土坑 ----
t = 层('tukeng', 'cliff')
for x, y0 in ((3580, 649), (3560, 686), (3540, 724)):                           # 6 石阶后面漏的天
    for y in range(y0, y0 + 5): t.点(x, y, t.看(x - 1, y))
for y in range(684, 691):                                                       # 19 崖面上那块浅方片：顺着层削成一片
    左, 右 = {684: (3396, 3407), 685: (3393, 3411), 686: (3392, 3409), 687: (3394, 3405), 688: (3398, 3402)}.get(y, (1, 0))
    底, 浅 = t.看(3411, 687), t.看(3400, 686)
    for x in range(3387, 3414): t.点(x, y, 浅 if 左 <= x <= 右 else 底 if x > 3390 - (y - 684) else t.看(x, y))
t.存()
t = 层('tukeng', 'main')                                                        # 12 坑底三处：层错着伸过去
t.错(3532, [(750, 0), (754, 10), (759, 22), (763, 14), (766, 3), (769, -12), (774, -20), (779, -14)])
t.错(3381, [(764, 0), (767, 12), (771, 20), (775, 4), (779, -10)])
for y, n in ((748, 3), (749, 7), (750, 12), (751, 15), (752, 17), (753, 14), (754, 11), (755, 8), (756, 4)):
    for i in range(n): t.点(3413 - i, y, t.看(3415 + i % 5, y))
for y in range(658, 692):                                                       # 17 埋石右头：下角磨圆，土从旁边压住
    收 = int(round(np.interp(y, [658, 661, 664, 670, 675, 679, 682, 684, 691], [6, 4, 1, 0, 1, 3, 6, 10, 10]))); 缘 = max(x for x in range(3170, 3185) if 亮度(t.看(x, y)) != 亮度(t.看(3190, y)))
    if 662 <= y < 684:
        for i in range(收): t.点(3180 - i, y, t.看(3178, 687))
t.存()
t = 张('jing/新/口子/土_镇43西茬.png', 3263, 716); 土 = 层('tukeng', 'main')        # 13 埋着的石板左头：断口
for y in range(716, 730):
    收 = int(round(np.interp(y, [716, 718, 720, 722, 725, 727, 729], [9, 6, 3, 4, 1, 4, 8])))
    for i in range(收): t.点(3263 + i, y, 土.看(3262 - i, y))
t.存()
