"""菜嫂那捆湿菜：捧在主角手里的，和自己漂下来的一盆。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/后半段/湿菜.py 出到哪个文件夹
湿菜.png     7 行 × 6 列，一格 56×56。行 = 蔫到几成：0 支棱、3 耷拉、6 蔫，当中的是过渡。列 = 叶子颤，走路时轮着放，站着停在第 0 列，或者慢慢放。
湿菜_手.png  56×56，压在菜外头的手指。先画菜，再画这张。
两张都是 (24, 36) 对着 look_hero.gd 的 bowl_at()，朝左整张翻。
湿菜.json    每一格几片叶尖在哪，水从那儿滴。
一盆菜.png   一格 58×50，盆和 anqu/木盆.png 对齐（往上多 16 格）。12 列；头四行 48 格转一圈，接得上，后四行是少了一把的，格号对着格号换。一格 0.15 秒，一圈 7 秒。"""
import json, math, random, sys
from pathlib import Path
from PIL import Image
W, H, GX, GY = 56, 56, 24, 36
鲜 = ((40, 46, 32), (60, 70, 38), (86, 98, 48), (122, 130, 62), (164, 166, 84), (214, 206, 128)); 干 = ((44, 40, 28), (66, 58, 34), (92, 80, 42), (120, 102, 52), (146, 124, 66), (172, 148, 86))
梗 = ((112, 116, 78), (158, 164, 110), (204, 206, 150), (238, 236, 190)); 梗干 = ((92, 80, 54), (128, 112, 74), (158, 140, 94), (184, 166, 116)); 绳 = ((104, 66, 42), (160, 110, 64), (206, 156, 96))
混 = lambda a, b, k: tuple(round(p + (q - p) * k) for p, q in zip(a, b))
def 叶(z, x, y, 角, 长, 宽, 蔫, 颤, 号, 深=0, 倍=1.):
    """一片叶子：从 (x, y) 长出去，先是白梗，再是叶子。角 = 往哪边（度，0 朝右，90 朝上）；蔫 0～1；深 = 靠后几层，暗一点。返回叶尖"""
    r = random.Random(号); 长 *= 1 - .08 * 蔫; 步 = max(2, round(长 * 3)); a = math.radians(角); 弯 = (.35 + r.uniform(-.1, .25)) * (1 - 蔫) + 蔫 * (2.5 + r.uniform(-.3, .3)); 点 = []
    for i in range(步 + 1):
        u = i / 步; 往下 = -math.pi / 2; b = a - 弯 * u ** (1.5 - .8 * 蔫); b = max(b, 往下 - .15 + .1 * r.random() * 蔫) if a > 往下 else b; b += 颤 * u * (1 - .35 * 蔫)
        点.append((x, y, b, u)); x += math.cos(b) * 长 / 步; y -= math.sin(b) * 长 / 步
    色, 白 = [混(p, q, max(0, (蔫 - .35) / .65) ** 1.2 * .92) for p, q in zip(鲜, 干)], [混(p, q, 蔫 ** 1.5) for p, q in zip(梗, 梗干)]; 宽 *= 1 - .42 * 蔫
    盖 = {}
    for x, y, b, u in 点:
        t = (u - .3) / .7; w = .8 * 倍 + .3 if t < 0 else max(.55, 宽 * math.sin(math.pi * min(1, t * .86 + .1)) ** .75 * (1 + .16 * math.sin(u * 21 + 号)))
        nx, ny = math.sin(b), math.cos(b)                      # 叶面朝哪边是上
        for k in range(-int(w * 2) - 1, int(w * 2) + 2):
            s = k / 2
            if abs(s) > w: continue
            px, py = round(x - nx * s * 1.), round(y - ny * s); v = s / max(w, .5)
            if t < .02 or abs(s) < .5 and t < .62: c = 白[max(0, min(3, 2 + (v > .2) - (v < -.3) - 深 - (t > .3)))]
            else:
                亮 = 2.35 + 1.25 * v * (1 if ny > -.2 else -1) + .8 * nx * .4 - 深 * .9 + (.5 if t > .72 else 0) - (.7 if int(u * 11 + abs(v) * 2.2) % 3 == 0 else 0)
                c = 色[max(0, min(5, round(亮)))]
            盖[px, py] = c
    for (px, py), c in 盖.items(): z[px, py] = c
    return round(点[-1][0]), round(点[-1][1])
# 角、长、宽、深。后头的先画
一把 = ((104, 21, 4.0, 2), (12, 22, 4.0, 2), (78, 25, 4.4, 2), (32, 25, 4.4, 1), (92, 23, 4.2, 1), (58, 27, 4.8, 1), (20, 20, 4.0, 0), (72, 22, 4.4, 0), (42, 22, 4.6, 0))
def 捆(z, x, y, 蔫, 格, 倍=1., 转=0, 号0=0, 只=None):
    尖 = []; 一 = 一把 if 只 is None else 一把[-只:]
    for i, (a, L, w, d) in enumerate(一):
        颤 = (.10 + .05 * (i % 3)) * math.sin(math.tau * 格 / 6 + i * 2.1) if 格 is not None else 0; q = 转 + a * (1 - .25 * 蔫) if not 转 else 转 + (a - 55) * .8
        尖.append(叶(z, x + (i % 3 - 1) * 1.2 * 倍, y - (i % 2) * 倍, q, L * 倍, w * 倍, min(1, 蔫 * (1 + .12 * math.sin(i * 2.3))), 颤, i + 号0, d, 倍))
    return 尖
def 手里(蔫, 格):
    im = Image.new('RGBA', (W, H)); z = {}; 尖 = 捆(z, GX + 1, GY - 6, 蔫, 格)
    白 = [混(p, q, 蔫 ** 1.5) for p, q in zip(梗, 梗干)]
    a = math.radians(203); 长 = (11, 13, 12, 14, 12, 11)          # 梗头，一把攥紧的，露在近的那只手外头，切口亮
    for k in range(30):
        u = k / 2; 半 = 3.1 + .06 * u
        for j in range(-7, 8):
            v = j / 7; i = min(5, int((v + 1) * 3))
            if u <= 长[i]: z[round(GX + 1 + math.cos(a) * u - math.sin(a) * v * 半), round(GY - 6 - math.sin(a) * u - math.cos(a) * v * 半)] = 白[3 if u > 长[i] - 1.2 else 0 if abs((v + 1) * 3 % 1 - .5) > .36 and u > 3 else 1 if v < -.1 else 2]
    for j in range(-4, 4):                                      # 草绳捆两道
        for q in range(3): z[GX - 1 + q + (j < 0), GY - 6 + j] = 绳[2 if j < -1 and q else 1 if (j + q) % 2 else 0]
    for (x, y), c in z.items():
        if 0 <= x < W and 0 <= y < H: im.putpixel((x, y), (*c, 255))
    低 = sorted({t for t in 尖 if 0 <= t[0] < W and 0 <= t[1] < H}, key=lambda t: -t[1])[:3]
    if 蔫 < .75:
        for i, (x, y) in enumerate(低):
            if (x, y) in z and im.getpixel((x, y))[3]:
                im.putpixel((x, y), (228, 238, 214, 255)); (格 + i * 2) % 6 > 2 and y + 1 < H and im.putpixel((x, y + 1), (186, 208, 190, 255))      # 叶尖上挂着的水，鼓起来
    return im, 低
def 手指():
    """近的那只手的大拇指、远的那只手的四个指头，压在菜外头。颜色取 hero.png 端碗那格的手套"""
    im = Image.new('RGBA', (W, H)); L, M, D = (236, 230, 214), (204, 194, 180), (150, 136, 132)
    for ox, oy, 图 in ((GX - 8, GY - 8, ('.LL..', 'LLLL.', 'LLLM.', 'MLLLL', '.MMLL')), (GX + 3, GY - 5, ('.L.L.', 'LLMLL', 'LMLML', 'MLMLL', '.MDMM'))):
        for y, l in enumerate(图):
            for x, c in enumerate(l):
                if c != '.': im.putpixel((ox + x, oy + y), (*{'L': L, 'M': M, 'D': D}[c], 255))
    return im
盆 = Image.open('art/newlook/anqu/木盆.png').convert('RGBA')
圈 = 48
def 转盆(格):
    """盆身的板缝、绳结跟着转，亮暗留在原地。前半圈的木纹当成绕一圈两遍"""
    o = 盆.copy(); 色 = [c for _, c in 盆.crop((0, 14, 58, 25)).getcolors(999) if c[3]]; 亮 = [0] * 58; l = lambda c: c[0] * .3 + c[1] * .59 + c[2] * .11
    for x in range(58): q = [l(盆.getpixel((i, y))) for i in range(max(0, x - 5), min(58, x + 6)) for y in range(15, 24) if 盆.getpixel((i, y))[3]]; 亮[x] = sum(q) / max(len(q), 1)
    for y in range(14, 25):
        for x in range(3, 55):
            c = 盆.getpixel((x, y))
            if not c[3] or l(c) > 150: continue
            u = (math.asin(max(-1, min(1, (x - 28.5) / 27))) / math.pi + .5 + 2 * 格 / 圈) % 1; X = min(54, max(3, round(28.5 + 26 * math.sin((u - .5) * math.pi)))); d = 盆.getpixel((X, y))
            if not d[3] or l(d) > 150: continue
            k = 亮[x] / max(亮[X], 1); t = [v * k for v in d[:3]]; o.putpixel((x, y), min(色, key=lambda q: sum((a - b) ** 2 for a, b in zip(q, t))))
    return o
def 一盆(格, 少):
    """盆口是椭圆，几捆菜围着转，后头的先画，盆沿最后盖上"""
    BW, BH = 58, 50; 身 = 转盆(格); im = Image.new('RGBA', (BW, BH)); im.alpha_composite(身, (0, 16)); z = {}; 件 = []
    for i in range(5):
        if 少 and i == 1: continue
        a = math.tau * (i / 5 + 格 / 圈); 件.append((math.sin(a), math.cos(a), i))
    for s, c, i in sorted(件): 捆(z, 29 + 17 * c, 29.5 + 2.2 * s, .18, 格 // 3, .52 + .05 * (i % 3), 90 - 56 * c + (7 if i % 2 else -7), i * 13, 6)
    for (x, y), c in z.items():
        if 0 <= x < BW and 0 <= y < 36: im.putpixel((x, y), (*c, 255))
    for y in range(3, 盆.height):                               # 前沿
        for x in range(BW):
            c = 身.getpixel((x, y))
            if c[3] and y >= (13 if x < 21 or x > 36 else 14): im.putpixel((x, y + 16), c)
    return im
if __name__ == '__main__':
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); s = Image.new('RGBA', (W * 6, H * 7)); 尖 = []
    for r in range(7):
        尖.append([])
        for c in range(6): im, t = 手里(r / 6, c); s.paste(im, (c * W, r * H)); 尖[-1].append(t)
    s.save(o / '湿菜.png'); 手指().save(o / '湿菜_手.png'); (o / '湿菜.json').write_text(json.dumps({'_': '云/tools/sand_town/后半段/湿菜.py 出的，别手改', 'cell': [W, H], 'foot': [GX, GY], 'rows': {'支棱': 0, '耷拉': 3, '蔫': 6}, 'cols': 6, '叶尖': 尖}, ensure_ascii=False), encoding='utf-8')
    s = Image.new('RGBA', (58 * 12, 400))
    for r in range(2):
        for c in range(圈): s.paste(一盆(c, r), (c % 12 * 58, r * 200 + c // 12 * 50))
    s.save(o / '一盆菜.png'); print('好了')
