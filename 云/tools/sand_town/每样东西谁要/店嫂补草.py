"""店嫂拿木勺舀两下料，抱起脚边的草，踮脚往牛棚顶的破洞里塞。照工程里那张图往后加格子，加一个动作 patch，原来的 22 格一个像素不动。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/每样东西谁要/店嫂补草.py 出到哪个文件夹"""
import json, math, random, sys
from pathlib import Path
from PIL import Image
P = 'art/patrol/sand_diansao/sand_diansao'; W, H, C = 80, 68, 4
毛 = ((236, 190, 136), (189, 155, 112), (150, 112, 72), (100, 66, 40), (78, 46, 24)); 手 = ((192, 136, 116), (168, 112, 98), (146, 92, 80))
草 = ((216, 176, 112), (186, 146, 86), (164, 124, 66), (138, 100, 44), (112, 78, 26))
def 出():
    im = Image.open(P + '.png').convert('RGBA'); g = lambda i: im.crop((i % C * W, i // C * H, i % C * W + W, i // C * H + H))
    底, 平 = g(16), g(5); 堆 = {(x, y) for x in range(W) for y in range(50, H) if 底.getpixel((x, y))[3] and 底.getpixel((x, y)) == 平.getpixel((x, y)) and 底.getpixel((x, y)) == g(8).getpixel((x, y))}
    def 无臂():
        p = 底.copy(); A = p.getpixel
        for x in range(50, 58):                                    # 那只远的手
            for y in range(41, 50):
                if A((x, y))[3] and x > 51: p.putpixel((x, y), (0, 0, 0, 0))
        for y in range(35, 55):                                    # 近的那条胳膊：左半是后背的毛，右半是围裙
            for x in range(33, 51):
                c = A((x, y))
                if not c[3] or y < 36 and x > 38: continue
                毛的 = c[0] > c[1] + 14
                if not 毛的: continue
                if x >= 49 and y < 44: continue                    # 前胸那道亮边
                if x < 38 - max(0, y - 46) * .3: q = 毛[3] if x > 35 or y > 41 or x < 34 else (124, 88, 54)
                else: q = (84, 82, 56) if (x + y // 3) % 7 < 5 else (104, 100, 72)
                if y > 47: q = (84, 82, 56) if x > 33 else 毛[3]
                p.putpixel((x, y), (*q, 255))
        return p
    身 = 无臂()
    头 = Image.new('RGBA', (W, H))
    for y in range(0, 34):
        for x in range(W):
            c = 身.getpixel((x, y))
            if c[3] and (y < 31 or y < 33 and 38 < x < 50): 头.putpixel((x, y), c); 身.putpixel((x, y), (0, 0, 0, 0))
    def 臂(p, a, b, c, 远, 开=False):                              # 肩、肘、手腕。一节一节粗细不一样，肘那儿是圆的
        近 = [(a, b, 3.1, 2.5), (b, c, 2.5, 1.7)]; 点 = {}
        for (x0, y0), (x1, y1), r0, r1 in 近:
            n = 24
            for i in range(n + 1):
                u = i / n; cx, cy, r = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
                for yy in range(int(cy - 4), int(cy + 5)):
                    for xx in range(int(cx - 4), int(cx + 5)):
                        d = math.hypot(xx - cx, yy - cy)
                        if d <= r: k = ((xx - cx) * .8 - (yy - cy) * .6) / r; 点[xx, yy] = max(k, 点.get((xx, yy), -9))
        for (x, y), k in 点.items():
            if 0 <= x < W and 0 <= y < H: q = (毛[0] if k > .84 else 毛[1] if k > .42 else 毛[2] if k > -.35 else 毛[4]) if not 远 else (毛[2] if k > .5 else 毛[3] if k > -.3 else 毛[4]); p.putpixel((x, y), (*q, 255))
        x, y = round(c[0]), round(c[1]); S = 手 if not 远 else (手[1], 手[2], (122, 74, 64))
        for dx, dy, i in ((-1, 0, 2), (0, 0, 1), (1, 0, 0), (2, 0, 0), (-1, -1, 2), (0, -1, 1), (1, -1, 0), (2, -1, 0), (0, -2, 1), (1, -2, 0)) + (((-1, -3, 1), (1, -3, 0), (3, -2, 0), (1, -4, 0)) if 开 else ()):
            if 0 <= y + dy: p.putpixel((x + dx, y + dy), (*S[i], 255))
    def 把(p, x, y, 高, 种, 斜=.12):                                # 一把草，(x, y) 是手攥着的地方
        r = random.Random(种)
        for i in range(15):
            a = 斜 + r.uniform(-.42, .42); n = 高 * r.uniform(.65, 1.05); 下 = r.uniform(3, 6); q = 草[min(4, int(2.2 - a * 4 + r.random()))] if i > 5 else 草[3]
            for k in range(int(-下), int(n) + 1):
                xx, yy = round(x + math.sin(a) * k + i % 5 - 2), round(y - k)
                if 0 <= xx < W and 0 <= yy < H: p.putpixel((xx, yy), (*(草[0] if k > n - 2 and a > 0 else q), 255))
    def 伸(抬, 头移, 肘, 腕, 抱=0, 种=1, 开=False):                  # 抬 = 踮起来几格
        p = Image.new('RGBA', (W, H)); 上 = Image.new('RGBA', (W, H)); X, Y = 肘; U, V = 腕
        臂(p, (46, 36 - 抬), (X + 4, Y - 1), (U + 4, V - 1), True, 开)
        if 抱: 把(p, U + 3, V - 2, 抱, 种)
        for y in range(H):                                          # 身子从 48 行往上整个抬，中间补几行围裙
            for x in range(W):
                if (x, y) in 堆: continue
                s = y if y > 54 else min(54, y + 抬)
                if y <= 54 and y + 抬 > 54: s = 54 - (54 - y) % 3
                c = 身.getpixel((x, s)) if s < H else (0,) * 4
                if (x, s) in 堆: c = (84, 82, 56, 255) if 33 < x < 50 and s < 56 else (0, 0, 0, 0)
                if c[3]: p.putpixel((x, y), c)
        p.alpha_composite(头, (0, 0)) if not (头移 or 抬) else p.alpha_composite(头.crop((max(0, -头移[0]), 抬 - 头移[1], W, H)), (max(0, 头移[0]), 0))
        for x, y in 堆: p.putpixel((x, y), 底.getpixel((x, y)))
        if 抬 > 1:                                                   # 脚跟离地
            for x in range(28, 42):
                for y in range(58, 65):
                    if (x, y) not in 堆 or 底.getpixel((x, y))[0] > 底.getpixel((x, y))[1] + 34: p.putpixel((x, y), (0, 0, 0, 0))
            for x in range(29, 42):
                高 = 58 + min(4, max(0, (x - 29) // 2)); 
                for y in range(56, 高 + 1): p.putpixel((x, y), (*毛[4], 255))
                for y in range(高, min(63, 高 + 3)): p.putpixel((x, y), (*(手[0] if y == 高 else 手[1] if y < 高 + 2 else 手[2]), 255))
        臂(p, (41, 37 - 抬), 肘, 腕, False, 开)
        if 抱:                                                       # 手指压在草外头
            for dx, dy, i in ((0, -1, 1), (1, -1, 0), (2, -1, 0), (1, 0, 1), (2, 0, 1)): p.putpixel((round(U) + dx, round(V) + dy), (*手[i], 255))
        return p
    def 勺(i, 柄, 头, 满):                                          # 柄 = 手攥着的那头，头 = 勺窝；满 = 里头有料
        p = g(i); o = p.copy(); 木 = ((232, 196, 142), (186, 138, 88), (110, 70, 42)); (x0, y0), (x1, y1) = 柄, 头; n = max(abs(x1 - x0), abs(y1 - y0))
        for k in range(n + 1):
            x, y = round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n); p.putpixel((x, y), (*木[0], 255)); p.putpixel((x, y + 1), (*木[2], 255))
        for dy, a, b in ((-1, -2, 3), (0, -3, 3), (1, -2, 3), (2, -1, 2)):
            for x in range(x1 + a, x1 + b + 1): p.putpixel((x, y1 + dy), (*(木[0] if dy < 0 else 木[2] if dy > 1 or x == x1 + a else 木[1]), 255))
        if 满:
            for dx, dy, c in ((-1, -2, 1), (0, -2, 0), (1, -2, 0), (2, -2, 1), (0, -3, 0), (1, -3, 1)): p.putpixel((x1 + dx, y1 + dy), (*草[c], 255))
        for y in range(H):                                          # 手还在勺柄外头
            for x in range(x0 - 3, x0 + 3):
                c = o.getpixel((x, y))
                if c[:3] in 手的: p.putpixel((x, y), c)
        return p
    手的 = {c[:3] for i in (5, 6) for _, c in g(i).getcolors(9999) if c[3] and 130 < c[0] < 200 and 24 < c[0] - c[1] < 66 and abs(c[1] - c[2]) < 24}
    return [勺(5, (47, 49), (60, 45), True), 勺(6, (51, 55), (62, 58), False),
            伸(1, (-1, 1), (50, 40), (56, 29), 11, 3), 伸(3, (-3, 1), (51, 32), (56, 15), 13, 4), 伸(4, (-3, 1), (52, 30), (56, 11), 9, 5),
            伸(3, (-3, 1), (51, 32), (56, 14), 0, 1, True), 伸(1, (-1, 1), (50, 41), (55, 32), 0, 1, True)]
序 = [16, 16, 15, 5, 22, 23, 23, 22, 23, 23, 22, 5, 6, 6, 7, 8, 24, 25, 26, 26, 25, 26, 27, 28, 5, 6, 6, 7, 8, 24, 25, 26, 26, 27, 27, 28, 27, 27, 28, 15, 17, 17, 17, 18, 1, 0]      # 塞进去在第 18、21、31 格，拍实在 36 格，give.json 的 roof.when 照这个
if __name__ == '__main__':
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); f = 出(); im = Image.open(P + '.png').convert('RGBA'); d = json.load(open(P + '.json')); n = d.get('count', 22)
    assert n == 22 and 'patch' not in d['anims'], '原图变了，先看看'
    s = Image.new('RGBA', (C * W, -(-(n + len(f)) // C) * H)); s.paste(im, (0, 0))
    for i, p in enumerate(f): s.paste(p, ((n + i) % C * W, (n + i) // C * H))
    s.save(o / 'sand_diansao.png'); 
    if 'count' in d: d['count'] = n + len(f)
    for k, v in d.items():
        if isinstance(v, list) and len(v) == n: d[k] = v + [v[16]] * len(f); print('按格算的也补了：', k)
    d['anims']['patch'] = {'frames': 序, 'loop': False, 'note': '拿木勺舀两下料，抱草，踮脚往牛棚顶的破洞里塞两回，拍两下'}
    json.dump(d, open(o / 'sand_diansao.json', 'w'), ensure_ascii=False, separators=(', ', ': ')); print(n, '+', len(f), len(序), {k: v for k, v in d.items() if k != 'anims'})
