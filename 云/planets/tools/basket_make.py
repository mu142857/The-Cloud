"""菜铺门口那只菜筐，菜卖完以后的样子：把冒出来的菜拿掉，筐沿上落一片叶子。python3 -B tools/basket_make.py → art/newlook/pickings/菜铺的菜筐_空.png"""
from pathlib import Path
from PIL import Image
A = Path(__file__).resolve().parents[1] / "art/newlook"
im = Image.open(A / "areas/sand_ji_s4/props/菜铺的菜筐.png").convert("RGBA")
green = lambda c: c[3] and c[1] >= c[0] - 14 and c[1] > c[2] + 20 and c[0] < 100
for y in range(8):
    for x in range(im.width):
        if green(im.getpixel((x, y))): im.putpixel((x, y), (0, 0, 0, 0) if y < 6 else (141, 95, 68, 255))
for x, y, c in ((16, 5, (94, 88, 43)), (17, 5, (94, 88, 43)), (18, 6, (94, 88, 43)), (17, 6, (73, 64, 26)), (19, 6, (73, 64, 26)), (19, 7, (65, 55, 19))): im.putpixel((x, y), (*c, 255))
im.save(A / "pickings/菜铺的菜筐_空.png")
