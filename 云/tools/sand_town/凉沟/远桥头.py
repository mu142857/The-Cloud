"""远处两座小绳桥、两根横绳的头：原来有的断在半空，补上小桩、小台，把线接过去。
直接画在 云/art/sand_town/凉沟/远景/ 的 2_远崖、3_中崖 上，画过了再跑不会再画。远.py 那一串重出远景以后要再跑一次，然后 cloud_steam/tools/lianggou_make.py。
跑：python3 -B 远桥头.py"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
D = Path(__file__).resolve().parents[3] / 'art/sand_town/凉沟/远景'

def 画(名, 干):
    p = D / f'{名}.png'; a = np.array(Image.open(p).convert('RGBA'))
    def 点(x, y, c): a[y + 20, x + 50] = (*c, 255)
    def 取(x, y): return a[y + 20, x + 50]
    def 线(x0, y0, x1, y1, c):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1): 点(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c)
    def 桩(x, y0, y1, 深, 亮, 面=1):
        """两格粗，朝亮缝那边一条亮边，顶上勒一道绳"""
        线(x, y0, x, y1, 深); 线(x + 面, y0, x + 面, y1, 亮); 点(x - 面, y0 + 2, 亮); 点(x + 2 * 面, y0 + 2, 深)
    def 台(x0, x1, y, 深, 亮):
        线(x0, y, x1, y, 亮); 线(x0 + 1, y + 1, x1 - 1, y + 1, 深); 线(x0 + 3, y + 2, x1 - 4, y + 2, 深)
    if 干(a, 点, 取, 线, 桩, 台) is False: return print(名, '画过了')
    Image.fromarray(a).save(p, optimize=True); print(名, '画好')

def 中(a, 点, 取, 线, 桩, 台):
    绳, 板 = tuple(取(168, 802)[:3]), None
    亮, 深 = (112, 108, 58), (46, 56, 26)
    if 取(162, 804)[3]: return False
    c = a[806 + 20 - 1:806 + 20 + 4, 168 + 50:180 + 50, :3].reshape(-1, 3); 板 = tuple(int(v) for v in c[c.sum(1).argmax()])
    板 = 板 if a[806 + 20, 170 + 50, 3] else 亮
    # 远桥左头：板和扶手顺着原来的坡接到崖上
    线(153, 800, 168, 806, 绳); [点(x, 801 + round((x - 153) * .4), 板) for x in range(154, 168) if x % 5]; 线(152, 793, 168, 799, 绳)
    台(142, 156, 800, 深, 亮); 桩(151, 789, 799, 深, 亮)
    # 右头在石柱上
    台(418, 430, 819, 深, 亮); 桩(423, 807, 818, 深, 亮, -1); 线(418, 811, 422, 809, 绳)
    # 横绳右头：伸到柱子外头的那截去掉，拴在柱子边的桩上
    u, n = np.unique(a[924 + 20:940 + 20, 455 + 50:470 + 50].reshape(-1, 4), axis=0, return_counts=True); n = n * (u[:, 3] > 0); 线色 = u[n.argmax()]
    for y in range(922, 954):
        for x in range(445, 473):
            if (取(x, y) == 线色).all(): 左 = 取(x - 1, y); a[y + 20, x + 50] = 左 if 左[3] and 取(x + 1, y)[3] else 0
    桩(443, 947, 956, 深, 亮)
    # 另一根的右头接到石台上的桩
    k = tuple(取(870, 666)[:3]) if 取(870, 666)[3] else 绳
    线(880, 660, 891, 654, k); 桩(892, 651, 658, 深, 亮, -1)

def 远(a, 点, 取, 线, 桩, 台):
    亮, 深 = (158, 152, 92), (112, 116, 62)
    if tuple(取(239, 548)[:3]) == 亮: return False
    台(229, 243, 557, 深, 亮); 桩(238, 546, 556, 深, 亮)
    绳 = tuple(int(v) for v in 取(240, 550)[:3]); 线(580, 559, 586, 557, 深); 线(580, 566, 586, 565, 深); 台(583, 596, 565, 深, 亮); 桩(587, 554, 564, 深, 亮, -1)

if __name__ == '__main__': 画('3_中崖', 中); 画('2_远崖', 远)
