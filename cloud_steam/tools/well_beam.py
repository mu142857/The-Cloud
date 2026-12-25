"""井口的横梁、垂下去的绳子、井底接泥的筐。python3 -B tools/well_beam.py → art/newlook/drinker/井架.png，scripts/drinker.gd 的 _draw_wells() 用。
图里四块：横梁 (0, 0, 56, 72)，绳子往下的一条 (58, 0, 2, 63) 九行一圈、和绳姨手里那根的纹一样，筐 (62, 0, 16, 14)，稀泥袋 (64, 20, 20, 20)。绳子暗的那一列在横梁图的第 X 列，脚下的地在第 G 行。"""
from pathlib import Path
from PIL import Image
X, G = 34, 58
W = [(48, 27, 25), (70, 40, 33), (96, 58, 44), (124, 78, 56), (158, 106, 74), (204, 152, 104)]      # 和摇绳的架子一套木头
R = [(115, 96, 67), (150, 131, 100), (183, 165, 132)]                                                # 绳姨手里那根（素图）的三个颜色
im = Image.new("RGBA", (88, 72)); p = im.load()
def dot(x, y, c):
    if 0 <= x < 88 and 0 <= y < 72: p[x, y] = (*c, 255)

def post(x0, x1, wide, knots):
    """一根柱子：从地里到梁底，往里靠一点，左边背光、右上受光，越往下越粗。knots = 树节在第几行"""
    for y in range(8, G + 2):
        k = (y - 8) / (G - 6); x = round(x1 + (x0 - x1) * k); w = wide + (k > .55)
        for i in range(w): dot(x + i, y, W[1 if i == 0 else 3 if i == w - 1 and y < 40 else 2])
        if y in knots: dot(x + 1, y, W[0]); dot(x + w - 1, y + 1, W[4])
    for i in range(-1, wide + 2): dot(x0 + i, G + 1, W[0])                                          # 踩进土里那一圈
    for i in range(5):                                                                              # 顶上的丫杈，把梁托住
        dot(x1 - 1 - i // 2, 8 - i, W[2]); dot(x1 - 2 - i // 2, 8 - i, W[1]); dot(x1 + wide + i // 2, 8 - i, W[3]); dot(x1 + wide - 1 + i // 2, 8 - i, W[2])

for x0, n in ((2, 5), (43, 11)):                                                                    # 柱子的影子，往右下斜，和架子、泥筐的一个方向
    for k in range(n):
        for i in range(4 - (k > n - 3)): p[x0 + 2 + k + i, G + 2 + k] = (40, 16, 30, 150 - 7 * k)
post(2, 4, 3, (23, 41)); post(43, 42, 3, (30,))
for x in range(0, 52):                                                                              # 横梁：一根不太直的圆木，中间压得低一格
    y = 4 + (14 < x < 42) + (x < 3)
    if x in (0, 51): dot(x, y + 1, W[3]); dot(x, y + 2, W[2]); continue                             # 两头是圆的
    for i in range(4): dot(x, y + i, W[(4, 3, 2, 1)[i]])
    if 5 < x < 24: dot(x, y + 4, W[0 if x in (6, 23) else 1])                                       # 粗的一头在左边
    if x % 17 in (5, 6, 7, 8): dot(x, y + 2, W[1])
    if 20 < x < 33 or 44 < x < 50: dot(x, y, W[5])
for k in range(4): dot(12 - k // 2, 3 - k, W[4 if k == 3 else 3]); dot(13 - k // 2, 3 - k, W[2])      # 一截没砍干净的枝
for n, x in enumerate((X - 3, X, X + 3)):                                                           # 绳子在梁上绕三道，左边那道收了尾
    for y in range(4, 10): dot(x, y, R[0]); dot(x + 1, y, R[2 if y < 7 else 1])
for k in range(9): dot(X + 4 + k, 8 + (k * k) // 14, R[1]); dot(X + 4 + k, 9 + (k * k) // 14, R[0])      # 尾巴绕到右边柱子上，拴住
for y in (13, 14, 16, 17):
    for x in range(41, 47): dot(x, y, R[2 if y % 3 == 1 else 0] if x < 45 else R[0])
for y in range(18, 25): dot(41 - (y > 21), y, R[1])
for y in range(63):                                                                                 # 绳子
    dot(58, y, R[0]); dot(59, y, R[1] if (y + 0) % 9 < 3 else R[2])
B = [(74, 45, 34), (104, 66, 46), (138, 92, 60), (176, 126, 82)]                                    # 筐：提梁、筐沿、半筐泥
for x in range(62, 78):
    u = (x - 69.5) / 7.5; top = round(5 - 4.6 * max(0, 1 - u * u) ** .5) if abs(u) < 1 else 5
    if abs(u) < 1: dot(x, top, R[1]); dot(x, top + 1, R[0])
    if abs(u) > .82:
        for y in range(top, 7): dot(x, y, R[0])
for y in range(6, 14):
    a = 62 + (y > 9) + (y > 11); b = 78 - (y > 9) - (y > 11)
    for x in range(a, b): dot(x, y, B[3 if y == 6 else 0 if y == 13 or x == a else 2 if ((x + 2 * (y // 2)) // 3) % 2 else 1])
for x in range(65, 75): dot(x, 5 + (x in (65, 74)), (104, 66, 46)); 
for x in range(67, 72): dot(x, 4, (128, 84, 60))
M = [(66, 38, 32), (92, 56, 42), (120, 76, 54), (150, 100, 70), (190, 136, 94), (226, 176, 126)]      # 稀泥袋：扎着口，底下湿、往两边坠
for y in range(20):
    if y < 3: a, b = 7 - (y == 0), 12 + (y == 0)
    elif y < 5: a, b = 8, 11
    else: k = (y - 5) / 14; w = 3.6 + 5.2 * min(1, k * 1.5) ** .6 - {19: 2.2, 18: .9}.get(y, 0); a, b = round(9.5 - w), round(9.5 + w)
    for x in range(a, b + 1):
        u = (x - a) / max(1, b - a); k = 3 if y < 13 else 2 if y < 16 else 1
        k += (u > .62 and y < 14) - (u < .2) - (abs(x - 6 - (y - 5) // 4) < 1 and 5 < y < 14) + (abs(x - 8 - (y - 5) // 5) < 1 and 5 < y < 11) - (abs(x - 13) < 1 and 7 < y < 12)
        k = 5 if y in (0, 5) or (y < 9 and y > 4 and x in (a, b)) else max(0, k)
        dot(64 + x, 20 + y, M[min(k, 5)])
for x in range(8, 12): dot(64 + x, 23, R[2 if x < 11 else 1]); dot(64 + x, 24, R[0])
for x, y in ((75, 34), (76, 34), (76, 35), (70, 37), (71, 37)): dot(x, y, M[4])                        # 渗出来的水反一点光
im.save(Path(__file__).resolve().parent.parent / "art/newlook/drinker/井架.png"); print(im.size)
