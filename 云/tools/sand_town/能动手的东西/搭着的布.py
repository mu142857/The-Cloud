"""树根台子边上搭着的一块布，从上头洗衣台吹下来的。早上地上多出来的东西（finds.gd 的 drape）。颜色和包里那块布的图标一样。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/能动手的东西/搭着的布.py → 云/art/sand_town/能动手的东西/搭着的布.png
头 3 行搁在台面上，往下的垂着；游戏里垂着的那截一行一行跟着风偏。"""
import math
from pathlib import Path
from PIL import Image
亮, 面, 中, 暗, 底 = (178,176,140), (162,161,125), (139,142,107), (95,106,73), (74,88,58)
白, 白暗 = (232,225,208), (169,152,143)
W, H = 23, 44
im = Image.new('RGBA', (W, H)); put = lambda x, y, c: im.putpixel((x, y), (*c, 255)) if 0 <= x < W and 0 <= y < H else None
左 = lambda y: round(3 - 2.2 * min(y / 14, 1) + 1.6 * math.sin(y / 7.5))              # 上头收着，往下散开，边是弯的
右 = lambda y: round(15 + 5 * min(y / 16, 1) + 1.3 * math.sin(y / 6 + 1.2))
def 底边(x):                                                            # 左边那个角长，右边短，当中斜着上去，有两道波
    return round(42 - 0.75 * max(x - 4, 0) - 1.6 * math.sin(x / 2.1) - (3 if x < 2 else 0))
for y in range(3, H):
    l, r = 左(y), 右(y)
    for x in range(l, r + 1):
        b = 底边(x)
        if y > b: continue
        u = (x - l) / max(r - l, 1); k = min((y - 3) / 26, 1)
        v = math.sin(u * 13 + 0.6 - k * 1.5) * (0.45 + 0.55 * k) + (0.35 - 0.75 * u)      # 褶子从上头收着的地方散下来；光从左边来
        c = 亮 if v > .85 else 面 if v > .2 else 中 if v > -.35 else 暗 if v > -.95 else 底
        if y == 3: c = 暗
        d = b - y
        if d in (5, 7): c = 白 if v > -.35 else 白暗                    # 布边两道白线顺着下沿走
        if d == 0: c = 暗 if v > -.35 else 底
        put(x, y, c)
for y, l, r, c in ((0, 5, 11, 亮), (1, 3, 15, 亮), (2, 2, 17, 面)):      # 搁在台面上的那一团，不平
    for x in range(l, r + 1): put(x, y, 中 if (x + y) % 6 == 0 and y else c)
o = Path(__file__).resolve().parents[3] / 'art/sand_town/能动手的东西/搭着的布.png'; im.save(o); print(o, im.size)
