"""东街两筐菜头上的小布棚（sand-things）。python3 -B 东街布棚.py → 云/art/sand_town/不出摊/东街布棚.png
两根杆子插在筐后头，一块旧布绷在上面，给菜挡太阳；她站在底下，飞碟的灯照不到（drones.json 的 cover 归 sand-police）。
图左上角 = 镇 (8330, 172)。布从 8334 到 8388，下沿 192～198。布肚子的晃在 cloud_steam/tools/swing.py 的 HANG 里登记。"""
from pathlib import Path; from PIL import Image; import math
O = Path(__file__).resolve().parents[4] / '云/art/sand_town/不出摊/东街布棚.png'; W, H = 64, 108; im = Image.new('RGBA', (W, H))
def 点(x, y, c):
    if 0 <= x < W and 0 <= y < H: im.putpixel((x, y), (*bytes.fromhex(c), 255))
def 杆(x0, 顶, 底, 斜):
    for y in range(顶, 底):
        x = x0 + round(斜 * (y - 顶) / (底 - 顶)); [点(x + k, y, c) for k, c in enumerate(('543027', '3c1d18', '291011'))]
        if y % 23 == 7: 点(x, y, '76503e'); 点(x + 1, y, '291011')
    点(x0, 顶, '76503e'); 点(x0 + 1, 顶, '76503e')
杆(5, 0, 108, -2); 杆(54, 2, 107, 2)
左, 右 = 4, 58
def 顶线(x): u = (x - 左) / (右 - 左); return round(6 + 2 * u + 1.6 * 4 * u * (1 - u))      # 绳子：两头拴着，当中坠一点
兜 = ((左, 21, 21), (21, 41, 23), (41, 右 + 1, 21))                                         # 三兜：左、右、最低垂到第几行。没风的时候晃的那套还会往下鼓四格
布 = (('c09670', 'a97c5c', '8d5e49', '6f4538', '55302a'), ('9c6650', '86523f', '6e4036', '58312b', '45241f'))       # 米条、砖条，各五档
底线 = {}
for n, (l, r, 低) in enumerate(兜):
    for x in range(l, r):
        v = (x - l + .5) / (r - l); 弯 = 4 * v * (1 - v); t = 顶线(x); b = round(低 - 3 + 3 * 弯) - (x in (12, 13, 47)); 底线[x] = b
        for y in range(t, b + 1):
            h = (y - t) / (b - t); 纹 = (h - .42 * 弯 * h) * 5.2                                # 褶子跟着兜弯
            k = 1 + (纹 % 1 > .62) + (v < .1 or v > .9) + (h > .72) - (h < .2)
            if y == b: k = 4
            条 = ((x - 左 + round(弯 * h * 1.5)) // 8) % 2; 点(x, y, 布[条][max(0, min(4, k))])
        点(x, t, 'e6c096' if v > .06 else 'a97c5c'); 点(x, t - 1, '86643e' if x % 3 else '6b4639')      # 绳，和搭在绳上亮的那一线
        if x % 5 == 2 and b < 24: 点(x, b + 1, 布[1][3])                                        # 下摆的毛边
for y in range(15, 20):                                   # 补丁一块，三针
    for x in range(28, 35): 点(x, y, 'a77762' if y == 15 else '94604e' if y < 19 else '6e4036')
for x, y in ((28, 14), (32, 14), (35, 17)): 点(x, y, '45241f')
for x0, y0 in ((5, 5), (54, 7)):                          # 两头打结的绳
    for x, y, c in ((-1, 0, '86643e'), (0, 0, 'b08a5a'), (1, 0, 'b08a5a'), (2, 0, '86643e'), (3, 0, '6b4639'), (0, 1, '86643e'), (2, 1, '6b4639'), (-1, 2, '86643e'), (-1, 3, '6b4639'), (-2, 4, '6b4639')): 点(x0 + x, y0 + y, c)
for x, y in ((59, 8), (60, 8), (61, 9)): 点(x, y, '86643e')      # 绳头甩出杆子外头，挂一小把晾着的菜叶；离开杆子，荡起来后头不露缺口
for y in range(10, 27): 点(61, y, '6b4639')
for y, 宽 in ((27, 1), (28, 2), (29, 2), (30, 3), (31, 3), (32, 3), (33, 2), (34, 2), (35, 1)):
    for x in range(61 - 宽 // 2 - 1, 61 + 宽 // 2 + 1): 点(x, y, '6e6a34' if x < 61 else '535226' if y < 32 else '3b3c1c')
im.save(O); print(im.getbbox(), [(x + 8330, 顶线(x) + 172, 底线[x] + 172) for x in (4, 8, 10, 20, 30, 40, 50, 52, 58)])
