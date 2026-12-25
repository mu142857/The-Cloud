"""偷窃界面里她伸手的那条袖子、那只手套（cloud_steam/art/steal/新/sleeve.png、glove.png）。
本2兔的原件不动，从原件读进来改：轮廓、格数、手指张合一格不变。
袖子：绿大衣，左边朝光。steal_game.gd 每次取 4 行、每 28 行一轮沿着胳膊铺，所以第 28～31 行要和第 0～3 行一样。
手套：那圈黑边换成料子自己的颜色，左边和上边是亮边，右边和底下是暗面，指头缝留深色；底下那圈翻边是大衣的红袖口。
python3 -B steal_hand.py"""
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[5]; OLD = P / "云/art/steal"; NEW = P / "cloud_steam/art/steal/新"; KEEP = Path(__file__).resolve().parents[1]
G = [(20, 28, 42), (28, 44, 54), (36, 58, 62), (48, 80, 74), (70, 104, 86), (94, 132, 104)]
RED = [(66, 28, 44), (88, 34, 50), (112, 44, 56), (140, 62, 66)]
LINE, SHADE, BASE, LIGHT, GAP = (42, 28, 38), (178, 168, 164), (226, 218, 200), (250, 244, 226), (126, 112, 120)
def sleeve():
    # 每 28 行就重复一次，画褶子会变成一节一节的刺。所以只让明暗交界线自己慢慢弯，前后接得上
    lv = np.zeros((28, 14), int); w = 2 * np.pi / 28
    for y in range(28):
        e = [.9, 2.0 + .45 * np.sin(w * y), 4.1 + .8 * np.sin(w * y + .6), 6.3 + .9 * np.sin(w * y + 1.7), 9.2 + 1.0 * np.sin(w * y + 2.9), 11.8 + .6 * np.sin(w * y + 4.2)]
        for x in range(14): lv[y, x] = [3, 4, 5, 4, 3, 2, 1][sum(x + .5 > v for v in e)]
    a = np.zeros((32, 14, 4), np.uint8); a[..., 3] = 255; a[:28, :, :3] = np.array(G)[np.clip(lv, 0, 5)]; a[28:] = a[:4]; return a
def glove():
    a = np.array(Image.open(OLD / "glove.png").convert("RGBA")); o = a.copy()
    for f in range(3):
        q = a[:, f * 40:f * 40 + 40]; w = o[:, f * 40:f * 40 + 40]; on = q[..., 3] > 0; ln = on & (q[..., :3] == LINE).all(-1); body = on & ~ln
        def near(y, x, dy, dx, n):
            for i in range(1, n + 1):
                v, u = y + dy * i, x + dx * i
                if not (0 <= v < 44 and 0 <= u < 40) or not on[v, u]: return "空"
                if body[v, u]: return "肉"
            return "边"
        for y, x in np.argwhere(ln):
            l, r, u, d = (near(y, x, *v, 3) for v in ((0, -1), (0, 1), (-1, 0), (1, 0)))
            if l == "肉" and r == "肉": c = GAP                              # 指头缝
            elif r == "肉" and l != "肉": c = LIGHT if u != "肉" else SHADE   # 左边朝光；朝下的那段（大拇指底下）是暗的
            elif d == "肉" and l != "肉": c = LIGHT if u != "肉" else SHADE   # 顶上
            else: c = SHADE                                                 # 右边、底下
            w[y, x, :3] = c
        for y, x in np.argwhere(body & (q[..., :3] == LIGHT).all(-1)):        # 边上已经亮了，紧挨着的那道老高光收掉
            if y < 33 and ln[max(0, y - 2):y + 3, max(0, x - 3):x].any(): w[y, x, :3] = BASE
        for y, x in np.argwhere(body & (q[..., :3] == SHADE).all(-1)):        # 朝光的角上原来有一两格暗点，配黑边用的
            if y < 33 and x and ln[y, x - 1] and (w[y, x - 1, :3] == LIGHT).all(): w[y, x, :3] = BASE
        if f == 2:                                                           # 握拳那三个指节的亮，原来一点一横断着，连上
            for y in range(12, 17):
                xs = np.nonzero((q[y, :, :3] == LIGHT).all(-1) & on[y])[0]
                for i, j in zip(xs, xs[1:]):
                    if j - i == 2: w[y, i + 1, :3] = LIGHT
        if f == 1: w[17:21, 7][(w[17:21, 7, :3] == LIGHT).all(-1), :3] = BASE    # 半握时大拇指上剩的两格亮点
        if f == 2:                                                           # 三道指节亮横齐着排像虚线，中间那根手指高，抬一格
            for x in range(14, 24):
                if (w[14, x, :3] == LIGHT).all() and on[13, x] and (w[13, x, :3] == BASE).all(): w[13, x, :3] = LIGHT; w[14, x, :3] = BASE
        for y in range(33, 44):                                              # 翻边 = 红袖口；再往下那截游戏里不画，也一起换成绿的
            xs = np.nonzero(on[y])[0]
            for x in xs:
                t = (x - xs[0]) / max(xs[-1] - xs[0], 1)
                if y < 38: w[y, x, :3] = RED[int(np.clip([3, 3, 2, 1, 1][y - 33] - (t > .55) - (t > .9) + (t < .12 and y > 34), 0, 3))]
                else: w[y, x, :3] = G[[5, 4, 3, 2, 1][min(int(t * 5), 4)]]
    return o
if __name__ == "__main__":
    for n, a in (("sleeve", sleeve()), ("glove", glove())):
        old = np.array(Image.open(OLD / f"{n}.png").convert("RGBA")); assert a.shape == old.shape and (a[..., 3] == old[..., 3]).all()
        for p in (NEW / f"{n}.png", KEEP / f"偷窃界面_{n}.png"): Image.fromarray(a).save(p)
    print("好了")
