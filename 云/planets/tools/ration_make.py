"""粮水铺的干粮：油布包着、麻绳十字捆。python3 -B tools/ration_make.py → art/newlook/grain/干粮.png，scripts/grain_shop.gd 用。
三包并排放在图里，每包 10×7，花样各不一样。放在屋里，颜色照着窖里的光画好了：左上受光，右下背光。"""
from pathlib import Path
from PIL import Image
C = [(70, 38, 32), (100, 60, 44), (134, 86, 58), (166, 114, 74), (198, 148, 96)]      # 油布，暗到亮
R = [(92, 70, 50), (178, 150, 110)]                                                    # 麻绳
SHAPE = [["..######..", ".########.", "##########", "##########", "##########", "##########", ".########."],
         [".#######..", "#########.", "##########", "##########", "##########", ".#########", ".########."],
         ["...#####..", ".########.", ".#########", "##########", "##########", "##########", ".########."]]
im = Image.new("RGBA", (30, 7)); p = im.load()
for n, rows in enumerate(SHAPE):
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != "#": continue
            top = y == 0 or rows[y - 1][x] != "#"; side = x > 7 or x > 6 and y > 3
            k = 4 if top and x < 7 else 3 if y < 3 and not side else 1 if side or y > 5 else 2
            if (x, y) in ((2 + n, 4), (3 + n, 5)): k = max(k - 1, 0)                       # 油布的一道褶
            p[n * 10 + x, y] = (*C[k], 255)
    cx, cy = 4 + (n == 2), 3 + (n == 1)
    for y in range(7):
        if rows[y][cx] == "#": p[n * 10 + cx, y] = (*R[y < 5], 255)
    for x in range(10):
        if rows[cy][x] == "#": p[n * 10 + x, cy] = (*R[x < 7], 255)
    p[n * 10 + cx + 1, cy - 1] = (*R[1], 255)                                             # 绳结
out = Path(__file__).resolve().parent.parent / "art/newlook/grain/干粮.png"; im.save(out); print(out.name, im.size)
