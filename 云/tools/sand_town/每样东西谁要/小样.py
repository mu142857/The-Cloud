"""每样东西谁要：五处小样。底图用 town_map 拼好的五屏（没有人），这里贴人、画新加的东西。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/每样东西谁要/小样.py 底图文件夹 出.png"""
import json, math, random, sys
from pathlib import Path
from PIL import Image, ImageDraw
S = Path(sys.argv[1]); 底色 = (100, 68, 58)
底 = lambda n: Image.open(S / f'{n}.png').convert('RGBA')
def 人(im, w, i, x, y, 朝=1):
    d = json.load(open(f'art/patrol/{w}/{w}.json')); W, H = d['frame']; c = d['cols']; ax, ay = d['anchor']
    p = Image.open(f'art/patrol/{w}/{w}.png').convert('RGBA').crop((i % c * W, i // c * H, i % c * W + W, i // c * H + H))
    if 朝 < 0: p = p.transpose(Image.FLIP_LEFT_RIGHT); ax = W - ax
    im.alpha_composite(p, (round(x - ax), round(y - ay)))
def 图标(im, n, x, y):                                   # 底边正中
    p = Image.open(f'art/items/{n}.png').convert('RGBA'); p = p.crop(p.getbbox()); im.alpha_composite(p, (x - p.width // 2, y - p.height))
def 点(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((int(x), int(y)), (*c, 255))
def 幅(im, x0, x1, y0, y1, 色, 宽, 边):                     # 放下来的一幅布：竖条、褶子、下沿不齐
    for x in range(x0, x1):
        k = 色[(x - x0) // 宽 % len(色)]; f = math.sin((x - x0) * .62) + .5 * math.sin((x - x0) * .23 + 1)
        沿 = y1 + round(1.6 * math.sin((x - x0) * .31) + (2 if (x - x0) // 宽 % 3 == 1 else 0))
        for y in range(y0, 沿 + 1):
            s = f - .5 * (y - y0) / (y1 - y0); c = k[0] if s > .55 else k[1] if s > -.35 else k[2]
            if y == y0: c = k[2]
            if y == 沿: c = 边
            点(im, x, y, c)
黄 = ((243, 212, 147), (223, 172, 91), (188, 128, 55)); 白 = ((227, 210, 184), (183, 157, 135), (152, 121, 105))
# 一、西街：镜头左上角 6750,106
def 西街(后):
    im = 底('西街'); o = (6750, 106)
    if 后:                                              # 新的一幅从棚布底下伸出来：原来那排布压在上头
        原 = im.copy(); 布 = {c for f in ('摊_卖罐子的_布', '摊_卖罐子的_布_动') for _, c in Image.open(f'art/jing/新/集/{f}.png').convert('RGBA').getcolors(9999) if c[3] > 200}
        幅(im, 6884 - o[0], 6934 - o[0], 224 - o[1], 262 - o[1], (黄, 白, 黄, 黄, 白), 9, (123, 77, 56))
        for y in range(224 - o[1], 246 - o[1]):
            for x in range(6880 - o[0], 6936 - o[0]):
                if 原.getpixel((x, y)) in 布 and all(原.getpixel((x, k)) in 布 for k in range(224 - o[1], y)): im.putpixel((x, y), 原.getpixel((x, y)))
                elif 原.getpixel((x, y - 1)) in 布 and 6884 <= x + o[0] < 6934: im.putpixel((x, y), (123, 77, 56, 255))      # 压出一道影子
    人(im, 'sand_potseller', 0, 6914 - o[0], 309 - o[1]); return im
# 二、车马店：-870,202。店嫂下午站在 -654
def 车马店(后):
    im = 底('车马店'); o = (-870, 202)
    if 后:
        r = random.Random(5); x0, x1, y0 = 201, 264, 152
        for x in range(x0, x1):
            沿 = 176 + r.choice((0, 1, 1, 2, 3)); k = r.random(); c = ((214, 168, 98), (186, 136, 74), (150, 102, 58), (118, 76, 48))[0 if k < .16 else 1 if k < .5 else 2 if k < .85 else 3]
            for y in range(y0 + (x - x0) // 12, 沿): 点(im, x, y, tuple(round(v * (.72 if y < y0 + 8 else 1)) for v in c))
        for y in (161, 170):
            for x in range(x0, x1): 点(im, x, y, (96, 58, 40) if x % 5 else (150, 102, 58))
    人(im, 'sand_diansao', 5 if 后 else 0, -654 - o[0], 407 - o[1], 1)
    if 后: 图标(im, 'wooden_spoon', -654 - o[0] + 22, 388 - o[1])
    return im
# 三、粮行街：8950,102。小果壳 9090,305
鸽 = Image.open('art/newlook/nooks/鸽子.png').convert('RGBA')
def 只(im, i, 排, x, y, 朝=1):
    p = 鸽.crop((i * 24, 排 * 20, i * 24 + 24, 排 * 20 + 20)); p = p if 朝 > 0 else p.transpose(Image.FLIP_LEFT_RIGHT); b = p.getbbox()
    if b: im.alpha_composite(p, (x - 12, y - b[3]))
def 粮行(飞):
    im = 底('粮行街'); x, y = 140, 203
    人(im, 'sand_crowd_14', 0 if not 飞 else 1, x, y); 图标(im, 'clay_bowl', x + 24, y + 1)
    r = random.Random(3)
    for k in range(9): 点(im, x + 24 + r.randint(-9, 12), y + 1, (226, 178, 92))
    for k, yy in enumerate((150, 163, 178, 190)): 点(im, x + 24 + k % 2, yy, (238, 200, 126))
    if 飞:
        for i, 排, a, b, f in ((4, 0, 172, 172, 1), (5, 1, 196, 154, 1), (6, 2, 152, 160, -1)): 只(im, i, 排, a, b, f)
    else:
        for i, 排, a, f in ((2, 0, 180, -1), (3, 1, 197, -1), (0, 2, 214, -1)): 只(im, i, 排, a, y + 1, f)
    return im
# 四、晒场傍晚：1162,-193。二坑 1362,10
def 晒场():
    im = 底('晒场'); o = (1162, -193)
    人(im, 'sand_dakeng', 0, 1318 - o[0], 10 - o[1]); 人(im, 'sand_erkeng', 2, 1362 - o[0], 10 - o[1])
    x, y = 318, 74
    for dx, dy, c in ((0, 0, (255, 244, 214)), (1, 0, (255, 232, 190)), (0, 1, (255, 232, 190)), (-1, 0, (240, 178, 132)), (0, -1, (240, 178, 132)), (2, 0, (236, 168, 124)), (0, 2, (236, 168, 124))): 点(im, x + dx, y + dy, c)
    return im
# 五、茶馆二楼，8810,400，说书的 9010,606
def 茶馆():
    im = 底('茶馆'); o = (8810, 400); 人(im, 'sand_teller', 10, 9010 - o[0], 606 - o[1]); 图标(im, 'pickle', 9010 - o[0] + 21, 606 - o[1] - 12); return im
def 裁(im, x, y): return im.crop((x, y, x + 240, y + 150)).resize((720, 450), 0).convert('RGB')
格 = [裁(西街(0), 80, 75), 裁(西街(1), 80, 75), 裁(车马店(0), 130, 90), 裁(车马店(1), 130, 90), 裁(粮行(0), 60, 85), 裁(粮行(1), 60, 85), 裁(晒场(), 110, 60), 裁(茶馆(), 80, 105)]
im = Image.new('RGB', (1450, 1830), 底色)
for i, g in enumerate(格): im.paste(g, (i % 2 * 730, i // 2 * 460))
im.save(sys.argv[2])
