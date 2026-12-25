"""西街棚顶上能变的两件（sand-things）。python3 -B 棚顶两件.py → 云/art/sand_town/能变的东西/棚顶/
皮货棚顶：一捆卷好的皮子；陶碗棚顶：倒扣着晾的三只陶盆。朝天的沿有一格暖亮边，和别的能变的一样。"""
from pathlib import Path; from PIL import Image
O = Path(__file__).resolve().parents[4] / '云/art/sand_town/能变的东西/棚顶'; O.mkdir(parents=True, exist_ok=True); 边 = (238, 190, 132)
混 = lambda a, b, k: tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3))
def 收(im, k=.6):
    w, h = im.size; o = im.copy()
    for x in range(w):
        for y in range(h):
            if im.getpixel((x, y))[3] and (y == 0 or not im.getpixel((x, y - 1))[3]): o.putpixel((x, y), (*混(im.getpixel((x, y))[:3], 边, k), 255))
    return o
# 皮子：三层卷，左头看得见一圈一圈，两道绳，底下拖出一片边角
W, H = 36, 17; im = Image.new('RGBA', (W, H)); 点 = lambda x, y, c: 0 <= x < W and 0 <= y < H and im.putpixel((x, y), (*c, 255))
皮 = [(142, 92, 68), (124, 76, 57), (106, 62, 48), (88, 49, 40), (70, 37, 32)]
for x in range(6, 34):
    鼓 = 1 if x in range(9, 13) or x in range(18, 24) or x > 28 else 0; t = 2 - 鼓 + (x > 31) * 2; b = 15 - (x > 31)
    for y in range(t, b + 1): u = (y - t) / (b - t); 点(x, y, 皮[min(4, int(u * 4.6))])
    if x % 7 == 3: [点(x, y, 皮[min(4, int((y - t) / (b - t) * 4.6) + 1)]) for y in range(t + 2, b - 3)]
for y in range(H):
    for x in range(14):
        d = ((x - 7) / 6.4) ** 2 + ((y - 8.6) / 7.2) ** 2
        if d <= 1: r = d ** .5; 点(x, y, (178, 124, 92) if int(r * 5.2 + (.35 if x > 7 else 0)) % 2 else (96, 54, 43) if r < .92 else (118, 72, 54))
for x0 in (15, 26):
    for y in range(1, 16): 点(x0, y, (188, 150, 104) if y < 9 else (138, 100, 70)); 点(x0 + 1, y, (108, 74, 54))
[点(x, y, c) for x, y, c in ((14, 3, (188, 150, 104)), (13, 4, (188, 150, 104)), (12, 6, (150, 112, 78)))]
for x in range(24, 36): [点(x, y, 皮[3 if y == 14 else 4]) for y in range(14 if x < 33 else 15, 17)]
收(im).save(O / '皮货棚顶的皮卷.png')
# 陶盆：底下两只，上头一只，口朝下扣着
W, H = 38, 22; im = Image.new('RGBA', (W, H))
土 = [(188, 112, 78), (168, 92, 64), (146, 76, 55), (120, 58, 45), (94, 43, 36)]
def 盆(cx, 底, 半, 高, 带):
    for k in range(高):
        y = 底 - k; w = 半 if k < 2 else round(半 - 1.5 - (k - 2) * (半 * .42) / (高 - 3))
        for x in range(cx - w, cx + w):
            u = (x - cx + w) / (2 * w); c = 土[min(4, int(abs(u - .3) * 5.4))]; c = 混(c, (70, 32, 28), .25) if k == 2 else 混(c, (226, 178, 128), .55) if k == 带 and 0.05 < u < .9 else c; 点(x, y, c)
    for x in range(cx - round(半 * .3), cx + round(半 * .3)): 点(x, 底 - 高, 土[2])      # 盆底一圈脚
盆(10, 21, 10, 10, 5); 盆(28, 21, 10, 9, 4); 盆(19, 11, 9, 9, 4)
收(im).save(O / '陶碗棚顶的陶盆.png'); print('好')
