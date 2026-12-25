"""老窑井拱里吊着的五条，重画（sand-touch，12-25）。大小、拴的那一行和 补墙/老窑井拱/件_n.png 一样。1、2、3 在暗处，4、5 靠着里头的光，亮在左边。
python3 -B 窑绳.py 出哪儿.png   出一张新旧并排、放大的。出三.py 拿 五条()。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np; from PIL import Image
P = Path(__file__).resolve().parents[3] / 'art/sand_town/补墙/老窑井拱'
色 = lambda s: [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]
暗 = 色('1c0907 2f150d 452613 5a371c 70482a'); 亮 = 色('341a0f 58351a 845c2e ad864a d9bd85')
def 点(a, x, y, c):
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c, 255)
def 绳(a, 中, y0, y1, 宽, 盘, 光左, 起=0):
    """一段拧着的绳：两股斜着绕，股和股中间一道暗缝，缝底下那格最亮。中(y) = 正中那一列"""
    for y in range(y0, y1):
        l = 中(y)
        for u in range(宽):
            v = u if 光左 else 宽 - 1 - u; k = [3, 3, 2, 2, 1, 1][v] if 宽 > 4 else [3, 2, 2, 1][v]; s = (y + 起 - u) % 5
            k = 0 if s == 0 else min(k + 1, 4) if s == 1 and v < 宽 - 2 else max(k - 1, 1) if s == 4 else k
            点(a, l + u, y, 盘[k])
def 毛(a, 线, 盘):
    """散开的股：[(从哪格, 每行往旁边挪几格, 几行, 亮几档)…]"""
    for x, y, 歪, n, k in 线:
        for i in range(n): 点(a, round(x + 歪 * i), y + i, 盘[max(k - (i > n * .6), 0)])
def 结(a, l, y, 宽, 盘, 光左, 高=4):
    """一个死结：比绳宽一格，绕着的两道横股，底下一道暗"""
    for j in range(高):
        缩 = 1 if j in (0, 高 - 1) else 0
        for u in range(缩, 宽 - 缩):
            v = u if 光左 else 宽 - 1 - u; k = 3 - (v * 3) // 宽 + (1 if j == 1 and v < 宽 // 2 else 0); k = 0 if j == 高 - 1 or (j + u // 2) % 3 == 2 else k; 点(a, l + u, y + j, 盘[max(min(k, 4), 0)])
def 五条():
    旧 = [np.array(Image.open(P / f'件_{n}.png').convert('RGBA')) for n in range(1, 6)]; 新 = [np.zeros_like(a) for a in 旧]; a, b, c, d, e = 新
    # 1 一条旧绳，底下散了
    绳(a, lambda y: 1 + (y < 9), 0, 24, 5, 暗, False); 结(a, 0, 22, 7, 暗, False, 5)
    毛(a, [(1, 27, -.1, 6, 2), (2, 27, 0, 8, 4), (3, 27, 0, 5, 1), (4, 27, .12, 8, 4), (5, 27, .1, 5, 3)], 暗); [点(a, x, y, 暗[k]) for x, y, k in ((0, 9, 2), (6, 14, 3), (0, 18, 1), (6, 4, 2))]
    # 2 断了的一小截，断口打了个结
    绳(b, lambda y: 1, 0, 11, 4, 暗, False, 2); 结(b, 0, 10, 6, 暗, False, 5); 毛(b, [(1, 15, -.3, 3, 2), (3, 15, 0, 2, 3), (4, 15, .3, 3, 2)], 暗)
    # 3 吊着刷子：绳从柄上的眼里穿过去，打个结
    绳(c, lambda y: 3 + (y > 5), 0, 34, 6, 暗, False, 1); 结(c, 3, 31, 8, 暗, False, 5)
    柄 = 色('1f0c09 3c2017 55321f 6e4a30'); 鬃 = 色('1f0c09 341a15 4a2b22 614036 7a5a4a'); 釉 = 色('2a0d0a 41180f 542014')
    for y in range(36, 46):
        for x in range(4, 10): 点(c, x, y, 柄[3 if x == 9 else 2 if x > 6 else 1])
    for x, y in ((6, 38), (7, 38), (6, 39), (7, 39)): 点(c, x, y, 柄[0])
    [点(c, x, y, 暗[k]) for x, y, k in ((6, 36, 3), (6, 37, 2), (7, 36, 2), (7, 37, 1))]; [点(c, x, 45, 柄[0]) for x in range(4, 10)]
    for y in range(46, 50):                                          # 缠着鬃毛根的细绳
        for x in range(1 + (y == 46), 12 - (y == 46)): 点(c, x, y, 暗[0 if (y + (x // 3)) % 2 else 3 + (x > 8) if y < 49 else 1])
    长 = [60, 61, 62, 62, 63, 62, 62, 62, 61, 61, 60]
    for i, x in enumerate(range(1, 12)):
        for y in range(50, 长[i] + 1): k = [1, 2, 1, 3, 2, 1, 3, 2, 4, 3, 2][i]; k = max(k - 1, 0) if (y * 3 + x * 5) % 11 == 0 or y == 50 else k; 点(c, x, y, 釉[min(k, 2) if y < 长[i] else 0] if y > 57 + (x * 7) % 2 else 鬃[k])
    # 4 绳头绑着一根小木棍，挂东西用的
    绳(d, lambda y: 2 - (y > 9), 0, 16, 5 - 1, 亮, True); 结(d, 0, 15, 6, 亮, True, 4); 棍 = 色('2e150c 5a3420 875437 b27a52')
    for x in range(7): 点(d, x, 19, 棍[3 if x < 4 else 2]); 点(d, x, 20, 棍[2 if x < 5 else 1]); 点(d, x, 21, 棍[0])
    点(d, 0, 20, 棍[3]); 点(d, 6, 19, 棍[1])
    for x in (2, 3): 点(d, x, 19, 亮[4 - x + 1]); 点(d, x, 20, 亮[3 if x == 2 else 1]); 点(d, x, 21, 亮[1])
    毛(d, [(2, 22, 0, 4, 3), (3, 22, .2, 3, 2)], 亮)
    # 5 吊着小碗：粗绳打结，底下两根细绳兜着碗沿
    绳(e, lambda y: 1 + (y > 16) + (y > 25), 0, 30, 5, 亮, True, 3); 结(e, 2, 28, 7, 亮, True, 5); 毛(e, [(3, 33, -.3, 3, 2), (7, 33, .2, 4, 1)], 亮)
    for y in range(33, 41): 点(e, 5, y, 亮[3 if y % 3 else 1]); 点(e, 6, y, 亮[1 if y % 3 else 0])
    for i, y in enumerate(range(41, 47)): 点(e, round(4.6 - i * .5), y, 亮[3 if y % 3 else 1]); 点(e, round(6 + i * .4), y, 亮[2 if y % 3 else 1])
    碗 = 色('3a130c 5f2216 834131 a85c42 d08a66')
    for y, l, r in ((47, 1, 9), (48, 1, 9), (49, 1, 8), (50, 2, 8), (51, 3, 7)):
        for x in range(l, r): u = (x - l) / (r - l - 1); 点(e, x, y, 碗[4 if u < .5 else 3] if y == 47 else 碗[0] if y == 48 and l < x < r - 1 else 碗[max(3 - int(u * 3) - (y > 49), 0)])
    return 新
if __name__ == '__main__':
    k = 9; 新 = 五条(); W = Image.new('RGB', (900, 1230), (90, 40, 30)); x = 5
    for n, t in enumerate(新):
        墙 = Image.open(P / f'墙_{n + 1}.png').convert('RGBA'); 旧 = Image.open(P / f'件_{n + 1}.png').convert('RGBA')
        for j, q in enumerate((旧, Image.fromarray(t))): f = Image.new('RGBA', 墙.size, (0x33, 0x12, 0x11, 255)); f.alpha_composite(墙); f.alpha_composite(q); W.paste(f.resize((f.width * k, f.height * k), 0).convert('RGB'), (x + j * (f.width * k + 6), 5))
        x += 2 * (墙.width * k + 6) + 14
    W.crop((0, 0, x, 600)).save(sys.argv[1])
