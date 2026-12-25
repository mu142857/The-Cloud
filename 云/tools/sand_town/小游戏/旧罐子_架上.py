"""拉坯照着拉的三只裂了的旧罐子，搁在满姨铺子架子左头。sand-lift 的 pot_wheel.gd 用这三张。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/小游戏/旧罐子_架上.py 出到哪个文件夹
每张 21×22，罐底正中在 (10, 21)，底贴着最底下一行。和 clay.gd 的 SHAPES 最后一样同一个形状，缩到肚子宽 13、高 19。光从右上来。"""
import math, sys
from pathlib import Path
from PIL import Image
W, H, X0, 高 = 21, 22, 10, 19
形 = [(0, 3.6), (.16, 5.2), (.36, 6.6), (.52, 6.4), (.66, 4.9), (.78, 3.3), (.88, 3.1), (1, 4.4)]
def 径(u):
    for (a, p), (b, q) in zip(形, 形[1:]):
        if u <= b: return p + (q - p) * (u - a) / (b - a)
    return 形[-1][1]
色 = {'店嫂': ((46, 22, 22), (82, 44, 34), (116, 70, 48), (150, 98, 64), (184, 130, 88), (222, 178, 128)),
     '阿瓢': ((48, 20, 22), (88, 38, 32), (126, 58, 44), (160, 82, 58), (194, 114, 80), (232, 174, 130)),
     '缸婆': ((42, 24, 26), (74, 44, 40), (106, 68, 56), (138, 94, 74), (170, 122, 96), (214, 170, 132))}
def 罐(谁, 歪, 缝, 缺):
    """歪 = 口偏出去几格；缝 = 一行一行往下 x 偏多少（从口沿底下起）；缺 = 口沿哪边掉了一块，-1 左 1 右"""
    im = Image.new('RGBA', (W, H)); C = 色[谁]; g = {}
    中 = lambda j: X0 + .5 + 歪 * max(0, j / (高 - 1) - .2) ** 1.4 / .8 ** 1.4
    for j in range(高):
        u = j / (高 - 1); c, R = 中(j), 径(u); l, e = round(c - R), round(c + R)
        for x in range(l, e):
            t = (x + .5 - c) / R; v = 2 + (t > -.45) + (t > .35) - (t < -.8) - (u < .12)
            if .66 < u < .9: v -= 1 if t < .5 else 0                                 # 脖子在肩和口的影子里
            if x == e - 1 and u > .15: v = 5 if .3 < u < .72 or u > .93 else 4        # 窗光那一边
            if 谁 == '店嫂' and j < 4 + (x % 3 == 0): v = 3 if (x + j) % 3 else 4     # 底下一圈干了的泥，另上色
            if 谁 == '阿瓢' and 5 < j < 14 and x == round(c + 1 + .8 * math.sin(j)): v -= 1      # 一道水渍
            g[x, j] = max(0, min(5, v))
    c = 中(高 - 1); R = 径(1)                                                        # 口：前沿亮，里头黑
    l, e = round(c - R), round(c + R)
    for x in range(l, e): g[x, 高 - 1] = 4 if x < c else 5
    for x in range(l + 1, e - 1): g[x, 高] = 0
    for x in range(l + 1, e - 1): g[x, 高 + 1] = 3 if x < c else 4
    g[l, 高] = 3; g[e - 1, 高] = 5
    for k, (dx, n) in enumerate(((0, 4), (1, 3), (2, 1))):                          # 口上磕掉的那块，从外往里斜
        x = (e - 1 - dx) if 缺 > 0 else l + dx
        for y in range(高 + 1, 高 + 1 - n, -1): g.pop((x, y), None)
        if (x, 高 + 1 - n) in g: g[x, 高 + 1 - n] = 5
    x = round(c + (-1.5 if 缺 > 0 else 1))                                          # 裂缝，右边带一条亮
    for i, dx in enumerate(缝):
        j = 高 - 2 - i; x = x + dx - (round(中(j + 1)) - round(中(j)))
        if (x, j) in g:
            g[x, j] = 0 if i < 6 else max(0, g[x, j] - 2)      # 越往下越细
            if (x + 1, j) in g and i % 3: g[x + 1, j] = min(5, g[x + 1, j] + 1)
    for (x, j), v in g.items():
        y = H - 1 - j
        if 0 <= x < W and 0 <= y < H: im.putpixel((x, y), (*C[v], 255))
    点 = lambda x, j, q: im.putpixel((round(x), H - 1 - j), (*q, 255)) if im.getpixel((round(x), H - 1 - j))[3] else None
    if 谁 == '店嫂':
        for x in range(W):
            for j in range(4 + (x % 3 == 0) - (x % 4 == 1)): 点(x, j, (170, 134, 98) if x > 12 else (138, 102, 74) if (x * 3 + j) % 4 else (112, 80, 58))
    if 谁 == '缸婆':                                                                # 三个锔钉横跨着裂缝
        for j, dx in ((12, -1), (9, 0), (6, 1)): q = X0 - 1 + dx; 点(q - 1, j, (196, 186, 170)); 点(q, j, (150, 140, 130)); 点(q + 1, j, (226, 216, 196)); 点(q, j - 1, (52, 30, 28))
    return im
三只 = {'旧_店嫂': ('店嫂', -4, (0, 0, 1, 0, 1, 1, 0, 1, 0, -1, 0), 1), '旧_阿瓢': ('阿瓢', 4, (0, 0, -1, 0, -1, -1, 0, -1, 0, 1, 0), -1), '旧_缸婆': ('缸婆', 0, (0, 0, -1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0), 1)}
if __name__ == '__main__':
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True)
    for n, a in 三只.items(): p = 罐(*a); p.putdata([(round(r * .88), round(g * .86), round(b * .86), q) for r, g, b, q in p.getdata()]); p.save(o / f'{n}.png'); print(n, p.size, p.getbbox())
