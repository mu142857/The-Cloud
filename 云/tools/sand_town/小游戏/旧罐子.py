"""拉坯盘边那只别人的旧罐子，三只：店嫂的往左歪、阿瓢的往右歪、缸婆的直的。形状用 clay.gd 的 SHAPES 最后一样，高 41，和她拉成的罐子一样大。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/小游戏/旧罐子.py 出到哪个文件夹
出 旧罐子.png（三格 56×54，底边正中在 (28,52)）、旧罐子.json（每一层正中偏多少、半径，从底往上，拉得像不像拿它比）。"""
import json, math, random, sys
from pathlib import Path
from PIL import Image
W, H, X0, Y0, 高 = 56, 54, 28, 52, 41
形 = [(0, 7.4), (.18, 10.8), (.4, 13.8), (.56, 13.4), (.7, 10), (.82, 6.3), (.91, 5.9), (1, 8.4)]
def 径(u):
    for (a, p), (b, q) in zip(形, 形[1:]):
        if u <= b: return p + (q - p) * (u - a) / (b - a)
    return 形[-1][1]
色 = {'店嫂': ((52, 26, 24), (88, 50, 38), (120, 74, 50), (150, 98, 64), (180, 126, 84), (218, 172, 122)),
     '阿瓢': ((52, 22, 23), (90, 40, 34), (126, 58, 44), (158, 80, 58), (190, 110, 78), (228, 168, 124)),
     '缸婆': ((44, 24, 26), (74, 42, 38), (102, 62, 50), (130, 84, 64), (160, 110, 82), (204, 156, 116))}
def 罐(谁, 歪, 斜, 缝, 缺, 号):
    """歪 = 口偏出去几格；斜 = 口沿一头高一头低几格；缝 = 裂缝从口沿哪儿（-1～1）往下走；缺 = 口沿缺一块在哪儿"""
    im = Image.new('RGBA', (W, H)); r = random.Random(号); C = 色[谁]; 层 = []
    for j in range(高): u = j / (高 - 1); 层.append((歪 * max(0, (u - .12) / .88) ** 1.5 + .25 * math.sin(j * .9 + 号), 径(u) + .3 * math.sin(j * 1.3 + 号)))
    放 = lambda x, y, c: im.putpixel((int(x), int(y)), (*c, 255)) if 0 <= x < W and 0 <= y < H else None
    身 = {}
    for j, (c, R) in enumerate(层):
        l, e = math.floor(X0 + c - R + .5), math.floor(X0 + c + R + .5)
        for x in range(l, e):
            t = max(-1, min(1, (x + .5 - X0 - c) / R)); 撇 = (层[min(高 - 1, j + 1)][1] - 层[max(0, j - 1)][1]) / 2
            v = .42 + .25 * t - .15 * 撇 + .07 * math.sqrt(1 - t * t) + .035 * math.sin(math.tau * (j / 5.2 + math.asin(t) / math.tau))
            v += .05 * math.sin(x * .7 + j * .23 + 号) * math.sin(j * .41 + 号)                    # 旧了，深一块浅一块
            if 谁 == '店嫂' and j < 15 + 1.5 * math.sin(x * .5): v -= .10                           # 喂牛的水印子，底下一截一直潮着
            if 谁 == '阿瓢' and abs(x - X0 - c - 3 - 1.5 * math.sin(j * .3)) < 2.2 and 16 < j < 38: v -= .13      # 舀水往外流，淌出来一道
            if 谁 == '缸婆' and j in (24, 25, 28): v += .13 if j != 25 else -.16                     # 肩上两道箍印
            if x >= e - 1 and j > 1: v = .86 if j > 14 else .7
            if x == l: v -= .14
            if j < 2: v -= .16
            身[(x, j)] = max(0, min(5, int(v * 6)))
    # 口沿：一圈，一头高一头低
    c, R = 层[-1]; 口 = {}
    for y in range(-4, 5):
        for x in range(math.floor(X0 + c - R), math.ceil(X0 + c + R)):
            d = (x + .5 - X0 - c) / R; k = y + .5 - 斜 * d
            if d * d + (k / 2.1) ** 2 < 1: 口[(x, 高 + y)] = 0 if ((x + .5 - X0 - c) / (R - 1.7)) ** 2 + ((k + .2) / 1.25) ** 2 < 1 else 5 if d > .2 else 4 if k > 0 or d > -.5 else 3
    q = {**身, **{k: v for k, v in 口.items()}}
    # 缺口：口沿上掰掉一块，断面亮
    cx = X0 + c + 缺 * R
    for x in range(W):
        d = max(0, (cx - x - .5) * (1 if 缺 > 0 else -1)); 列 = [y for (a, y) in q if a == x and y > 高 - 7]
        if d > 3.4 or not 列: continue
        深 = max(1, round(5.4 - 1.3 * d)); 顶 = max(列)
        for y in range(顶 - 深 + 1, 顶 + 1): q.pop((x, y), None)
        if (x, 顶 - 深) in q: q[(x, 顶 - 深)] = 5 if 缺 > 0 else 3
    # 裂缝：拐着弯往下，越往下越细，右边一条亮边，半路分个叉
    def 裂(x, y, n, 步):
        for i in range(n):
            if (round(x), y) in 身:
                q[(round(x), y)] = 0 if i < n * .8 else 1
                if (round(x) + 1, y) in 身 and i < n * .7 and q.get((round(x) + 1, y), 0) > 0: q[(round(x) + 1, y)] = min(5, q[(round(x) + 1, y)] + 1)
            y -= 1; x += 步 * r.choice((0, 0, 1, 1, 1, -1)) * .9 + (层[max(y, 0)][0] - 层[min(y + 1, 高 - 1)][0] if 0 <= y < 高 - 1 else 0)
            if i == n // 2: 叉.append((x, y))
    叉 = []; 裂(X0 + c + 缝 * R, 高 - 2, 27, 1 if 缝 < 0 else -1)
    x, y = 叉[0]; 裂(x, y, 8, -1 if 缝 < 0 else 1)
    for (x, y), v in q.items(): 放(x, Y0 - 1 - y, C[v])
    if 谁 == '阿瓢':                                  # 脖子上系着的绳，挂在水缸边用的
        j = 35; c1, R1 = 层[j]
        for x in range(math.floor(X0 + c1 - R1), math.ceil(X0 + c1 + R1)):
            y = Y0 - 1 - j + round(1.2 * math.sqrt(max(0, 1 - ((x + .5 - X0 - c1) / R1) ** 2))); 放(x, y, (196, 150, 92) if (x + y) % 3 else (128, 84, 48)); 放(x, y + 1, (120, 84, 56))
        for k in range(7): 放(X0 + c1 + R1 - 1 + (k > 3), Y0 + 1 - j + k, (150, 112, 74) if k % 2 else (104, 72, 48))
    if 谁 == '店嫂':                                  # 沾着两根草
        for x, y, n, d in ((17, 40, 5, 1), (33, 45, 4, -1)):
            for k in range(n): 放(x + k * d, y + k // 2, (186, 146, 86))
    return im, [[round(a, 2), round(b, 2)] for a, b in 层]
三只 = (('店嫂', -8.5, -1.5, .25, -.55, 3), ('阿瓢', 8.5, 1.5, -.3, .5, 5), ('缸婆', 0., 0., -.15, .6, 8))
if __name__ == '__main__':
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); s = Image.new('RGBA', (W * 3, H)); d = {}
    for i, a in enumerate(三只): im, 层 = 罐(*a); s.paste(im, (i * W, 0)); d[a[0]] = {'cell': i, 'lean': a[1], 'rows': 层}
    s.save(o / '旧罐子.png'); (o / '旧罐子.json').write_text(json.dumps({'_': '云/tools/sand_town/小游戏/旧罐子.py 出的，别手改。一格 frame 大，foot 底边正中；rows 从底往上一层一层 [正中偏多少, 半径]，和 clay.gd 的 shape() 一样；lean 口偏出去几格，左负右正', 'frame': [W, H], 'foot': [X0, Y0], '罐': d}, ensure_ascii=False), encoding='utf-8'); print(s.size)
