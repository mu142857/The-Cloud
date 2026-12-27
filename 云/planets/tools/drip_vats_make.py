"""淘渠人家门口两口接滴水的缸：python3 -B tools/drip_vats_make.py → art/newlook/ears/滴水的缸.png
外形照水帘台那只（art/newlook/big_ear/缸.png），样子要认得出是同一种缸：头两格满的（水面晃两拍），第三格空的、塞子拔了。
光从右上来（梯子口漏下来的），缸肚子圆着转过去：右肩最亮，左边沉下去，左沿借一点地上的反光。缸口画出口沿的厚薄：
空的看得见里头是黑的，满的水齐到口沿。空的那口矮两行、口沿缺一块、肚子上一道裂，和满的不是一个模子。"""
import math
from pathlib import Path
from PIL import Image
K = Path(__file__).resolve().parent.parent / "art/newlook"
src = Image.open(K / "big_ear/缸.png").convert("RGBA").crop((0, 0, 34, 40)); sa = src.load()
R = [(37, 17, 21), (50, 23, 24), (68, 31, 28), (88, 41, 32), (110, 54, 38), (136, 73, 48), (166, 99, 64)]
WATER = [(34, 62, 58), (62, 98, 84), (104, 136, 104), (168, 180, 132)]; HOLE = [(20, 10, 15), (30, 15, 19)]
def rows():      # 每一行缸身从哪到哪
    for y in range(4, 40):
        xs = [x for x in range(34) if sa[x, y][3]]
        if xs: yield y, min(xs), max(xs)
def facet(x, y): # 光的边界打成几段直的，不是一道圆弧
    return .07 * math.sin(math.floor((x + y * .45) / 5) * 2.4) + .05 * math.sin(math.floor((y - x * .3) / 6) * 1.7)
def body(a, dy, seed):
    for y, l, r in rows():
        if y < 4 + dy: continue
        for x in range(l, r + 1):
            u = (x - (l + r) / 2) / ((r - l) / 2 + .5); v = (y - 17) / 25
            n = math.sqrt(max(1 - u * u * .92 - v * v * .5, .02))
            q = .60 * u - .52 * v + .52 * n + facet(x + seed, y)
            k = 0 if q < -.22 else 1 if q < .06 else 2 if q < .34 else 3 if q < .60 else 4 if q < .80 else 5
            if u < -.90 and 12 < y < 30: k = max(k, 1)         # 左沿一点反光
            if y == 29: k = max(k - 1, 0)                      # 箍的底下
            if y == 28 and u > -.5: k = min(k + 1, 5)          # 箍的上沿
            if y >= 38: k = max(k - 1, 0)
            a[x, y] = R[k] + (255,)
    old = {(x, y): a[x, y] for x in range(34) for y in range(40)}      # 孤零零一格的并进旁边
    for (x, y), c in old.items():
        near = [old.get((x + i, y + j)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if c[3] and near.count(c) == 0 and all(n and n[3] for n in near): a[x, y] = max(near, key=near.count)
def mouth(a, dy, full, beat):
    L = [(9, 25), (7, 27), (6, 28), (6, 28), (7, 27)]         # 口沿那个扁圆，五行
    I = [None, (9, 25), (8, 26), (10, 24), None]              # 里头
    for j in range(5):
        l, r = L[j]
        for x in range(l, r + 1):
            t = (x - 17) / 11
            a[x, j + dy] = R[(2 if t < 0 else 3) if j < 1 else (3 if t < -.4 else 4 if t < .25 else 6 if t < .75 else 5) if j == 3 else (1 if t < -.2 else 2 if t < .5 else 3) if j == 4 else (2 if t < 0 else 5)] + (255,)
        if I[j]:
            for x in range(I[j][0], I[j][1] + 1):
                if full: c = WATER[0] if j == 1 else WATER[2 if (13 + beat * 2 <= x <= 19 + beat * 2) and j == 2 else 1]
                else: c = HOLE[1] if j == 1 and x < 15 else HOLE[0]
                a[x, j + dy] = c + (255,)
    if full:
        for x in (19 + beat, 20 + beat, 21 + beat): a[x, 2 + dy] = WATER[3] + (255,)
out = Image.new("RGBA", (102, 40))
for k in range(3):
    q = Image.new("RGBA", (34, 40)); a = q.load(); full = k < 2; dy = 0 if full else 2
    body(a, dy, 0 if full else 9); mouth(a, dy, full, k % 2)
    if full:      # 常年漫水的两道湿印，越往下越淡
        for x0, n in ((10, 13), (22, 19)):
            for y in range(5, 5 + n):
                r, g, b, _ = a[x0, y]; m = .5 * (1 - (y - 5) / n); a[x0, y] = tuple(int(c * (1 - m) + w * m) for c, w in zip((r, g, b), WATER[1])) + (255,)
        P = [(108, 78, 44), (84, 60, 38), (46, 30, 24)]
        for y in range(31, 36):
            for x in range(25, 31 if y in (32, 33) else 30): a[x, y] = P[0 if y == 31 or x > 28 else 2 if y == 35 else 1] + (255,)
    else:
        for x, y in [(12, 8), (12, 9), (13, 10), (13, 11), (13, 12), (14, 13), (14, 14), (13, 15), (13, 16), (14, 17), (15, 18), (15, 19)]:
            a[x, y] = R[0] + (255,)
            if a[x + 1, y] != R[0] + (255,) and y % 5: a[x + 1, y] = R[3] + (255,)      # 裂口朝光那边翻起一点亮
        for x, y in [(8, 5), (9, 5), (10, 5), (11, 5), (9, 6), (10, 6)]: a[x, y] = HOLE[0] + (255,)      # 口沿缺一块，露出里头
        for y in range(31, 36):
            for x in range(25, 30): a[x, y] = (HOLE[0] if y < 35 else R[4]) + (255,)
        for y in range(31, 35): a[24, y] = R[1] + (255,)
    out.paste(q, (k * 34, 0))
out.save(K / "ears/滴水的缸.png"); print(out.size)
