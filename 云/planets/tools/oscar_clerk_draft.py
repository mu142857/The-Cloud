"""探监区登记员的候选图：奥斯卡公司的职员，一只鹈鹕。没接进游戏，等作者看。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_clerk_draft.py

写出 planets/art/oscar/station/visit/clerk_候选.png：一帧 80×42，横排 3 帧，朝右，底边压在柜台后面，
给作者看的对照在 planets/docs/奥斯卡登记员_候选.png。
和现在用的 empire_cha 前三帧同一格式、同一节拍（平时、吸气、低头写）。
不戴兜帽，不是帝国警察，不是人类。公司制服：暗紫红的坎肩、铜扣、胸牌、小圆帽。填好的表格塞在嘴袋里。
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "planets/tools"))
import oscar_station_art as st  # noqa: E402
from oscar_station_people import Fig  # noqa: E402

W, H = 80, 42
lab, ab = st.lab, st.ab


def tones(l0, dl, c0, c1, h0, h1):
    return [tuple(c) for c in st.ramp(8, l0, dl, c0, c1, h0, h1)]


FEATHER = tones(0.21, 0.050, 0.018, 0.038, 20, 72)      # 灰褐的羽毛，亮处带一点窗里的黄
VEST = tones(0.15, 0.036, 0.034, 0.075, 350, 382)        # 公司的暗紫红
BEAK = tones(0.29, 0.054, 0.05, 0.09, 42, 68)          # 上嘴，旧铜色
POUCH = tones(0.23, 0.046, 0.045, 0.07, 26, 50)          # 嘴袋，薄，透一点红
PAPER = tones(0.40, 0.05, 0.02, 0.04, 72, 82)
BRASS = tones(0.34, 0.062, 0.05, 0.09, 65, 80)


class Clerk(Fig):
    """每个部件自己一条色阶。坐标和 Fig 一样，(0, 0) 是底边中间。"""

    def __init__(s):
        s.k, s.w, s.h, s.cx, s.up = 1.0, W, H, 36.0, 0
        s.g = np.zeros((H, W), int)
        s.c = np.zeros((H, W, 4), np.uint8)

    def ink(s, m, row, amb=0.55, con=1.1):
        """每个部件自己从左上往右下暗下去。站台上那些剪影用的是另一套（整个人一起分亮暗）。"""
        ys, xs = np.nonzero(m)
        v = 2 * (ys - ys.min()) / max(1, ys.max() - ys.min()) - 1
        lo = np.full(H, 10 ** 6); hi = np.full(H, -1)
        np.minimum.at(lo, ys, xs); np.maximum.at(hi, ys, xs)
        u = 2 * (xs - lo[ys]) / np.maximum(1, hi[ys] - lo[ys]) - 1
        s.g[ys, xs] = 40 + 18 * np.clip(np.round((amb + con * 0.5 * (-0.42 * u - 0.86 * v)) * 7), 0, 7).astype(int)
        s.c[m, :3] = np.array(row, np.uint8)[np.clip((s.g[m] - 40) // 18, 0, 7)]
        s.c[m, 3] = 255
        s.last = m
        return m

    def dot(s, x, y, c, w=1, h=1):
        px, py = s.P((x, y)); px, py = int(px), int(py)
        s.c[py:py + h, px:px + w] = tuple(c) + (255,)


def frame(pose):
    s = Clerk()
    up = 1 if pose == 1 else 0
    dn = 2 if pose == 2 else 0
    # 身子：圆肩，坎肩敞着，露出胸前的羽毛
    s.up = up
    s.ink(s.shape([(-23, -4), (-23, 8), (-18, 17), (-8, 21), (4, 19), (12, 11), (14, -4)]), FEATHER, 0.42, 1.1)
    vest = s.shape([(-20, -4), (-20, 7), (-15, 16), (-6, 20), (1, 17), (3, 8), (2, -4)])
    s.ink(vest, VEST, 0.55, 1.2)
    s.ink(s.shape([(8, -4), (8, 8), (6, 15), (12, 11), (14, 3), (14, -4)]), VEST, 0.35, 0.8)
    s.ink(s.tube([(-5, 20), (1, 12), (2, 1)], 1.2), VEST, 0.95, 0.3)                    # 坎肩的翻边
    for y in (9, 4):
        s.dot(-1, y, BRASS[6], 2); s.dot(-1, y - 1, BRASS[2], 2)
    # 脖子和头：缩着，后脑勺一撮翘毛
    s.up = up - dn
    s.ink(s.tube([(-4, 17), (-9, 23), (-4, 29)], 5.2, 4.8), FEATHER, 0.5, 0.9)
    s.ink(s.tube([(-7, 32), (-13, 32), (-17, 29)], 1.5, 0.7), FEATHER, 0.4, 0.5)
    s.ink(s.shape([(1, 27), (12, 26), (26, 25), (33, 24), (27, 18), (17, 13.5), (7, 14), (0, 20)]), POUCH, 0.52, 1.2)
    for line in (((6, 23), (9, 18), (15, 15.6)), ((12, 22), (17, 18.4), (23, 17.6))):
        m = s.tube(line, 0.6) & s.last
        s.c[m, :3] = POUCH[3]
    head = s.ink(s.oval(-1, 29, 7.4, 6.2), FEATHER, 0.68, 1.0)
    s.ink(s.shape([(3, 29.6), (14, 28.2), (28, 26.4), (36, 25), (37, 21.6), (34.6, 23), (27, 24.2), (13, 25), (3, 25.4)]), BEAK, 0.72, 0.8)
    s.ink(s.shape([(3, 25.8), (14, 25.2), (30, 24.2), (30, 23.4), (14, 24.2), (3, 24.6)], True), POUCH, 0.1, 0.1)
    # 叼着两张填好的表，从嘴缝里垂下来
    s.ink(s.shape([(20, 24.4), (28, 24), (27, 15.6), (19.4, 16.6)], True), PAPER, 0.42, 0.5)
    s.ink(s.shape([(14, 25), (23, 24.4), (22, 13), (13, 14)], True), PAPER, 0.66, 0.8)
    for y, w in ((21, 6), (19, 4), (17, 5)):
        s.dot(15, y, PAPER[1], w)
    s.dot(19, 15, VEST[6], 2, 2)
    # 眼：眼皮半耷拉。低头写的时候几乎闭上
    ey = 30
    s.ink(s.oval(1.6, ey, 3.2, 3), FEATHER, 0.3, 0.3)
    if pose != 2:
        s.ink(s.oval(2, ey - 0.4, 2.1, 1.9), PAPER, 1.0, 0.1)
        s.dot(2, ey, (26, 18, 18), 2, 2)
        s.dot(0, ey + 1, FEATHER[3], 4)
    else:
        s.dot(0, ey - 1, (30, 20, 20), 4)
    # 公司的小圆帽，一道铜边
    s.ink(s.shape([(-7, 34), (-6.4, 39.6), (3.4, 40), (4.4, 34.6)], True), VEST, 0.72, 1.0)
    s.ink(s.shape([(-7.6, 35.6), (5, 36.2), (5, 34.2), (-7.6, 33.6)], True), BRASS, 0.55, 0.5)
    # 近侧的翅膀：翅尖捏着一支笔，在纸上写
    s.up = 0
    s.ink(s.shape([(13, 5), (31, 5), (34, 2.6), (15, 2.6)], True), PAPER, 0.8, 0.3)
    wx = 1.5 if pose == 2 else 0
    s.up = up
    s.ink(s.shape([(-17, 14), (-9, 15), (-2, 7), (8, 4.4), (17 + wx, 7), (18 + wx, 3.6), (9, -1), (-6, -1), (-16, 4)]), FEATHER, 0.62, 1.1)
    for a, b in (((-9, 9), (0, 1.6)), ((-1, 5), (9, 1)), ((-13, 7), (-6, 0))):
        m = s.tube([a, b], 0.6) & (s.c[..., 3] > 0)
        s.c[m, :3] = FEATHER[2]
    sleeve = s.ink(s.shape([(-18, 13), (-10, 16), (-3, 9), (3, 6), (2, -1.4), (-8, -1.4), (-17, 4)]), VEST, 0.66, 1.2)
    m = s.tube([(-6, 13), (-9, 6), (-8, -1)], 0.7) & sleeve
    s.c[m, :3] = VEST[1]
    s.ink(s.shape([(1, 6.8), (3.4, 6.2), (2.6, -1.6), (0, -1.6)], True), BRASS, 0.55, 0.6)      # 袖口的铜边
    s.ink(s.shape([(-15, 12), (-8, 12), (-8, 8.6), (-15, 8.6)], True), BRASS, 0.8, 0.5)         # 胳膊上的工号牌
    s.dot(-14, 10, VEST[1], 5)
    s.ink(s.tube([(17 + wx, 4), (20.4 + wx, 12)], 0.8), BRASS, 0.8, 0.3)
    # 台灯在它前上方：朝上的边勾一道，不断成点
    on = s.c[..., 3] > 0
    top = on.copy(); top[1:] &= ~on[:-1]
    for y, x in zip(*np.nonzero(top)):
        run = top[max(0, y - 1):y + 2, max(0, x - 1):x + 2].sum()
        if run >= 3 and y < H - 6:
            for row in (FEATHER, VEST, BEAK, POUCH, PAPER, BRASS):
                c = tuple(int(v) for v in s.c[y, x, :3])
                if c in row:
                    s.c[y, x, :3] = row[min(7, row.index(c) + 2)]
                    break
    return s.c


def main():
    a = np.concatenate([frame(i) for i in range(3)], 1)
    path = "planets/art/oscar/station/visit/clerk_候选.png"
    Image.fromarray(a).save(ROOT / path)
    # 给作者看的：上面三帧放大，下面左边是现在的，右边是换上以后的
    import oscar_station_preview as pv
    load = pv.load
    out = Image.new("RGB", (1200, 700), (30, 25, 21))
    big = Image.fromarray(a).resize((1200, 210), Image.NEAREST)
    out.paste(big, (0, 20), big)
    for i in range(2):
        pv.load = lambda p: load(path if i and "empire_cha" in p else p)
        out.paste(pv.visit(300, None).crop((110, 60, 308, 212)).resize((594, 456), Image.NEAREST), (606 * i, 244))
    pv.load = load
    out.save(ROOT / "planets/docs/奥斯卡登记员_候选.png")


if __name__ == "__main__":
    main()
