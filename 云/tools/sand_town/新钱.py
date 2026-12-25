"""一枚新钱（帝国发的，机器压的，很轻很新）。python3 -B 新钱.py → 云/art/items/coin.png（8×8）、云/art/steal/item_coin.png（28×28）。
圆得很准、边上一圈压出来的棱、正中一个压下去的小圆窝，别的什么都没有。灰是暖灰，光从左上来，不描边。"""
import numpy as np
from pathlib import Path
from PIL import Image
A = Path(__file__).resolve().parents[2] / "art"
C = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in ("fffaf0", "e4dccf", "c3b9ac", "9d9389", "776d66", "544b47")]      # 亮 → 暗
小 = ["..0011..", ".012223.", "01222233", "02243224", "12231224", "12222234", ".322234.", "..3445.."]


def 大(n=28):
    o = np.zeros((n, n, 4), np.uint8); c = (n - 1) / 2; y, x = np.mgrid[0:n, 0:n]; dx, dy = x - c, y - c; r = np.hypot(dx, dy); 光 = -(dx + dy) / np.maximum(r, 1) / 1.4142      # 1 = 正对左上
    def 涂(m, k): o[m] = [*C[k], 255]
    R = n / 2 - .1; 盘 = r <= R; 涂(盘, 2)
    外 = 盘 & (r > R - 1.6)
    for m, k in ((光 > .55, 0), ((光 <= .55) & (光 > -.1), 1), ((光 <= -.1) & (光 > -.7), 3), (光 <= -.7, 5)): 涂(外 & m, k)
    顶 = 盘 & (r <= R - 1.6) & (r > R - 3.4)                                   # 压起来的那圈棱，朝上的面
    for m, k in ((光 > .2, 0), ((光 <= .2) & (光 > -.5), 1), (光 <= -.5, 2)): 涂(顶 & m, k)
    里 = 盘 & (r <= R - 3.4) & (r > R - 4.6)                                   # 棱的里坡：背光的在左上
    for m, k in ((光 > .5, 4), ((光 <= .5) & (光 > -.3), 3), (光 <= -.3, 1)): 涂(里 & m, k)
    面 = r <= R - 4.6; 涂(面, 2); 涂(面 & (dx + dy < -5), 1); 涂(面 & (dx + dy > 7), 3)
    窝 = r <= 4.1; 涂(窝, 2)                                                    # 正中压下去的小圆窝：左上是背光的坡，右下吃到光
    坡 = 窝 & (r > 2.7)
    for m, k in ((光 > .4, 5), ((光 <= .4) & (光 > -.2), 4), (光 <= -.2, 0)): 涂(坡 & m, k)
    涂(r <= 2.7, 3)
    涂(面 & (np.abs(dx + dy + 9.5) < .6) & (np.abs(dx - dy) < 5), 0)         # 新的才有的一小道反光
    return o


def main():
    s = np.zeros((8, 8, 4), np.uint8)
    for y, l in enumerate(小):
        for x, k in enumerate(l):
            if k != ".": s[y, x] = [*C[int(k)], 255]
    Image.fromarray(s).save(A / "items/coin.png"); Image.fromarray(大()).save(A / "steal/item_coin.png")


main()
