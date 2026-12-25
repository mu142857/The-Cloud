"""陶婶放在她飞船边的罐子（sand-things，data/finds.json 的「飞船边的罐子」用）。python3 -B 飞船边的罐子.py
罐口压一块布，草绳扎着，布角垂下来。脚底 = 图的最下一行。出 云/art/sand_town/飞船边的罐子/ 和 cloud_steam/art/newlook/finds/ 各一张。"""
from pathlib import Path; from PIL import Image
G = Path(__file__).resolve().parents[3]; W, H = 16, 18; im = Image.new('RGBA', (W, H))
def 点(x, y, c): 0 <= x < W and 0 <= y < H and im.putpixel((x, y), (*bytes.fromhex(c), 255))
身 = {5: 3, 6: 3, 7: 5, 8: 6, 9: 7, 10: 7, 11: 7, 12: 7, 13: 6, 14: 6, 15: 5, 16: 4, 17: 4}                 # 每行半宽
色 = ('b8623f', 'a3512f', '8c4229', '733324', '57251d')
for y, r in 身.items():
    for x in range(8 - r, 8 + r):
        u = (x - 8 + r) / (2 * r - 1); k = 0 if .12 < u < .3 and y < 13 else 1 if u < .45 else 2 if u < .68 else 3 if u < .88 else 4
        k = min(4, k + (y > 14) + (y == 17)); 点(x, y, 色[k])
    if y in (7, 8, 9): 点(8 - r, y, 'd68a5c'); 点(7 + r, y, 'c4744c')                                    # 肩上朝天的一线
for x in range(1, 15): 点(x, 11, ('d0a070', 'b98658', '94644a')[min(2, x // 5)]) if x % 3 else 点(x, 11, '733324')      # 一道白陶土画的断线
布 = {'亮': 'c2bb72', '中': '7f8246', '暗': '565a32', '底': '3b3e24'}
for y, l, r in ((0, 5, 10), (1, 4, 11), (2, 3, 12), (3, 4, 11)):
    for x in range(l, r + 1): 点(x, y, 布['亮'] if y == 0 or (y == 1 and x in (4, 5, 11)) else 布['暗'] if x in (7, 10) or x == r else 布['中'])
for x in range(5, 11): 点(x, 4, 'd0a868' if x < 8 else '94703f')                                       # 草绳
点(11, 4, '94703f'); 点(12, 5, 'b98f58'); 点(12, 6, '94703f')
for y, xs in ((5, (3, 4, 5, 7, 8, 9, 10, 11)), (6, (2, 3, 4, 7, 8, 11)), (7, (2, 3, 8)), (8, (2,))):   # 布角垂在绳子底下
    for x in xs: 点(x, y, 布['亮'] if x == min(xs) and y < 8 else 布['底'] if x in (5, 9, 11) else 布['暗'] if x in (8, 4) else 布['中'])
for p in (G / '云/art/sand_town/飞船边的罐子/飞船边的罐子.png', G / 'cloud_steam/art/newlook/finds/飞船边的罐子.png'): im.save(p)
print(im.size, im.getbbox())
