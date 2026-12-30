"""陶瓦镇.py  陶瓦镇和赶集路画死的东西：差一两格没接上的接头，最后一步补像素。
python3 -B 陶瓦镇.py        从 docs/连接处/旧图/4_陶瓦镇/ 的原样读，改完写回 planets/art/ 同一张图；跑几遍都一样。
第一次跑会先把原图存进旧图。别人（比如修拼缝的）在成品图上改过以后，别直接跑，会整张盖掉。画图脚本（件换光、滑槽、崖…）重跑、重新拷进工程以后：删掉旧图里那一张，再跑这个。
坐标全是「槐树下」的世界坐标；只取图里现成的颜色，不另配。清单见 docs/连接处/4_陶瓦镇/清单.md，编号对得上。"""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
根 = Path(__file__).resolve().parents[4]; 图夹 = 根 / 'planets/art'; 旧 = 根 / 'docs/连接处/旧图/4_陶瓦镇'
块 = dict(zhenxi=(-1960, 0), huaishu=(0, 0), yaopo=(1440, -270), tukeng=(3100, 220), ganji=(4040, 40))
class 张:
    def __init__(s, 路, x, y):
        s.路, s.x, s.y = 路, x, y; 原 = 旧 / 路
        if not 原.exists(): 原.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(图夹 / 路, 原)
        s.a = np.array(Image.open(原).convert('RGBA')); s.原 = s.a.copy()
    def 看(s, x, y): return s.a[y - s.y, x - s.x].copy()
    def 点(s, x, y, c): s.a[y - s.y, x - s.x] = c
    def 有(s, x, y): return s.a[y - s.y, x - s.x, 3] > 0
    def 空(s, x, y): s.a[y - s.y, x - s.x] = 0
    def 搬(s, x0, y0, x1, y1, dx, dy=0):
        """框里（含头含尾）的不透明像素，照旁边挪 dx、dy 那一格的颜色填"""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                q = s.原[y + dy - s.y, x + dx - s.x]
                if s.有(x, y) and q[3]: s.点(x, y, q)
    def 行(s, xs, 从, 到, 只空=False):
        """把 从 那一行往下（或往上）接到 到 里的每一行"""
        for y in 到:
            for x in xs:
                if not (只空 and s.有(x, y)): s.点(x, y, s.原[从 - s.y, x - s.x])
    def 列(s, 从, xs, ys):
        for x in xs:
            for y in ys: s.点(x, y, s.原[y - s.y, 从 - s.x])
    def 补(s, x0, x1, y0, y1, 只左=False):
        """抹掉一块：左半照左边翻过来，右半照右边翻过来，两头都和原来的面连着。中间在颜色最像的那一格换，每行挪一点，不留竖缝"""
        n = x1 - x0 + 1; 切 = n // 2
        for y in range(y0, y1 + 1):
            甲 = [s.原[y - s.y, x0 - 1 - i - s.x].astype(int) for i in range(n)]; 乙 = [s.原[y - s.y, x1 + 1 + n - 1 - i - s.x].astype(int) for i in range(n)]
            行 = [i for i in range(max(2, 切 - 3), min(n - 2, 切 + 3) + 1) if all(q[3] for q in 乙[i:])]
            if 行 and not 只左: 切 = min(行, key=lambda i: abs(甲[i - 1] - 乙[i]).sum() + (i == 切) * 6); k = 切
            else: k = n
            for i in range(n):
                if s.有(x0 + i, y): s.点(x0 + i, y, 甲[i] if i < k else 乙[i])
    def 存(s):
        Image.fromarray(s.a).save(图夹 / s.路); d = (s.a != s.原).any(-1); print(s.路, int(d.sum()), '格'); 
def 层(k, n): return 张(f'newlook/areas/sand_{k}/{n}.png', *块[k])
def 屋(h, n, x, y): return 张(f'newlook/areas/sand_huaishu/houses/{h}/{n}.png', x, y)
亮度 = lambda c: float(c[:3] @ np.array([.3, .59, .11]))

# ---- 镇西 ----
t = 层('zhenxi', 'lower')
for y in range(417, 434):                                                       # 1 大桥叉撑：右下那条腿悬在空中，从交叉点去掉
    for x in range(-372, -351):
        if x > -367 - (y - 417) * 1.1: t.空(x, y)
t.行(range(-80, -68), 492, range(494, 502))                                     # 2 桥脚：接到下一级台阶后面
t.点(-1315, 225, t.看(-1314, 225))                                              # 3 枯枝：只碰到角的一格
t.存()
t = 层('zhenxi', 'cliff')
t.搬(-211, 454, -199, 454, 0, -3)                                               # 4 河沟里的老桩：去掉两边那圈浅色的印子
t.搬(-211, 455, -210, 493, -4); t.搬(-211, 494, -211, 531, -4)
t.搬(-200, 455, -199, 487, 5); t.搬(-201, 488, -199, 531, 5)
t.补(-70, -56, 443, 480)                                                   # 5 崖面上半截悬着的小桩：抹掉
t.存()

# ---- 槐树下 ----
t = 层('huaishu', 'cliff'); 白 = t.看(1243, 55)                                   # 6 燕子窝底下的白道子：接到窝底，断的接上，下头收尖
for x, y0, y1 in ((242, 50, 60), (243, 50, 62), (244, 50, 59), (254, 51, 57), (261, 53, 61), (286, 55, 69), (287, 55, 71), (288, 55, 67), (323, 51, 58)):
    for y in range(y0, y1 + 1): t.点(1000 + x, y, 白)
for x, ys in ((242, (61, 62)), (244, (60, 61, 62)), (286, (70, 71)), (288, (68, 69, 70, 71))):
    for y in ys: t.点(1000 + x, y, t.原[y, 1000 + x + (-3 if x in (242, 286) else 3)])
t.存()
t = 层('huaishu', 'main'); t.列(1124, range(1127, 1130), range(433, 437)); t.存()   # 7 地窖的梁断开两格
t = 屋('piao', '屋身', 206, -34)                                                 # 8 漂姐晒台：台板往右接出去托住晾衣杆，梁上的洞补上
t.列(399, range(402, 407), range(38, 46)); [t.点(395, y, t.看(394, y)) for y in (42, 43, 44)]
for x in (299, 300, 301): t.点(x, 45, t.看(x, 44))
for x in range(295, 376):                                                       # 台板底下的几块垫木和墙顶之间差一格，压实
    if not t.有(x, 46) and t.有(x, 45): t.点(x, 46, t.看(x, 45))
t.点(283, 42, t.看(284, 42)); [t.空(x, 42) for x in (323, 324)]
t.存()
t = 屋('bank', '屋身', 448, -54); t.行(range(600, 603), 45, range(46, 58)); t.存()   # 9 银行顶草棚右柱：顺着墙接到水口上
t = 屋('pi', '屋身', 586, 206)                                                   # 10 拉坯铺斜板：底下一格一格的黑点填成一整条板底
暗 = t.看(870, 272); [t.点(x, y, t.看(861, 273)) for x in (862, 863) for y in (272, 273, 274) if not t.有(x, y)]
for x in range(869, 888):
    ys = [y for y in range(262, 283) if t.有(x, y)]
    for y in range(ys[0], ys[-1]):
        if not t.有(x, y): t.点(x, y, 暗)
t.存()
t = 张('jing/新/镇/粮仓_后.png', 624, 26)                                         # 11 水塔右腿踩到土堆上；叉撑交叉点那块白的压回木头色
t.行((877, 878, 879, 880), 122, range(125, 133), True); t.行((877, 878), 122, range(125, 133))
木, 木暗 = t.看(867, 107), t.看(863, 112)
for y in range(108, 113):
    for x in range(860, 867):
        if t.有(x, y): v = 亮度(t.看(x, y)); t.点(x, y, 木 if v > 190 else 木暗 if v > 105 else t.看(x, y))
t.存()

t = 张('newlook/areas/sand_huaishu/props/床_檐哥.png', 988, 303)                    # 23 瓦匠家楼上的草铺：离楼板两格，整堆放下去
堆 = t.原[329 - 303:334 - 303].copy(); t.a[329 - 303:] = 0; t.a[331 - 303:336 - 303] = 堆
t.存()

# ---- 窑坡和地底 ----
t = 张('jing/新/镇/通铺_后.png', 1461, 211)                                       # 12 通铺窗台的三根斜撑：脚下各钉一块木头
for x in (1504, 1525, 1544):
    for i in range(-1, 4): t.点(x + i, 270, t.原[256 - 211, 1505 - 1461]); t.点(x + i, 271, t.原[259 - 211, 1505 - 1461])
t.存()
t = 张('jing/新/坡/滑槽.png', 2560, 71)                                           # 13 滑槽头右腿：接到槽底
for y in range(193, 199):
    for i in range(3): t.点(2755 + (y > 196) + i, y, t.原[199 - 71, 2756 + i - 2560])
t.存()
t = 层('yaopo', 'lower'); [t.空(x, y) for x in range(1803, 1807) for y in (305, 306)]; t.存()      # 14 烟囱旁边浮着的一小片
t = 层('yaopo', 'main')
t.搬(2590, 142, 2600, 152, -12)
t.补(2592, 2607, 153, 155, True); t.补(2592, 2607, 156, 172)
口 = Image.open(图夹 / 'jing/新/口子/口沿_老窑井.png').convert('RGBA'); 口 = np.array(口)
墙 = np.array(Image.open(图夹 / 'newlook/areas/sand_yaopo/houses/yao/前墙.png').convert('RGBA'))
for x in range(2010, 2051):                                                     # 16 老窑井口沿：地面的亮边一格一格漏出来成了点线，压成口沿的颜色
    列 = 口[:, x - 2010]; 顶 = np.nonzero(列[:, 3])[0]
    if not len(顶): continue
    for y in range(298 + 顶[0] - 3, 298 + 顶[0]):
        if t.有(x, y) and not 墙[y - 80, x - 1810, 3]: t.点(x, y, 列[顶[0]])
t.存()
t = 层('yaopo', 'cliff'); 刺, 刺亮 = t.看(1639, 533), None                          # 17 断坑木：左边一串亮点去掉，断口的木刺连到木头上
刺亮 = np.array([*(np.minimum(255, 刺[:3] * 1.0 + 34)), 255]).astype(np.uint8)
for x, y in ((1636, 541), (1635, 545), (1634, 550), (1633, 554), (1632, 559)): t.点(x, y, t.看(x + 1, y))
for y in range(531, 539):
    for x in range(1635, 1645):
        if 亮度(t.看(x, y)) > 180: t.点(x, y, 刺 if y > 536 else t.原[y + 270, x + 7 - 1440])
for x, y0 in ((1636, 535), (1637, 534), (1639, 531), (1640, 535), (1642, 533)):
    for y in range(y0, 538): t.点(x, y, 刺亮 if y == y0 else 刺)
for x in (1629, 1630): t.点(x, 529, 刺亮)
t.行(range(1658, 1666), 567, range(569, 577)); t.点(1658, 554, t.看(1658, 556))      # 18 矿道灯柱一、二：脚接到地上，旁边单独一个亮点去掉
t.行(range(2347, 2354), 616, range(617, 624)); t.点(2347, 607, t.看(2347, 609))
t.行((2345, 2346), 476, range(462, 474)); t.行((2362,), 482, range(464, 480))      # 24 矿道吊板的两根吊绳：上头接进洞顶
t.存()

t = 张('jing/新/火/矿道油灯1_光.png', 1638, 508)                                     # 18 灯光那张里也有这个亮点，16 格都改
for k in range(16): t.a[554 - 508, 20 + 73 * k] = t.a[556 - 508, 20 + 73 * k]
t.存()

t = 张('newlook/areas/sand_yaopo/houses/pu/前墙.png', 1396, 254)                  # 25 通铺外墙上的绳子：左头光秃秃的，钉一颗木钉
绳 = min(((x, y) for x in range(1490, 1500) for y in range(338, 345) if 亮度(t.看(x, y)) < 60), default=None); 色 = t.看(*绳)
for i in (-2, -1):
    for j in (-1, 0, 1): t.点(绳[0] + i, 绳[1] + j, 色)
t.点(绳[0] - 2, 绳[1] - 1, (色 * .5 + t.看(绳[0] - 4, 绳[1]) * .5).astype(np.uint8))
t.存()

# ---- 土坑 ----
t = 层('tukeng', 'lower')
深, 浅 = t.看(3881, 339), t.看(3879, 338)                                          # 19 瓜棚右斜撑：上头接到柱子和梁上
for y, xs in ((336, (3878, 3879, 3880)), (337, (3877, 3878, 3879, 3880)), (338, (3878, 3879))):
    for x in xs: t.点(x, y, 深 if x == xs[-1] else 浅)
for y in (280, 281): t.点(3877, y, t.看(3876, y))                                 # 20 瓜棚顶上漏的一个洞
t.行(range(3379, 3388), 683, range(684, 691))                                    # 21 坑里的柱子：接到下一级台阶后面
t.存()

# ---- 赶集路 ----
t = 层('ganji', 'lower')                                                         # 22 沟上搭板两处断开的梁：接头挪到架子顶上
t.列(4600, range(4586, 4598), range(416, 421)); t.列(4756, range(4748, 4756), range(415, 419))
垫 = t.原[417 - 40, 4600 - 4040]                                                    # 会动的板子两块之间露出来的那条缝，后面垫上梁的颜色
for xs, ys in ((range(4586, 4600), (413, 414, 415)), (range(4747, 4757), (412, 413, 414))):
    for x in xs:
        for y in ys: t.点(x, y, 垫)
t.存()
