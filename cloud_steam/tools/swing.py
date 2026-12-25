"""挂着的东西自己会晃：把一张静止的图里挂着的那几件抠出来，各自按重量、长短晃，算成几格横排。jing_make.py 用，不改源图。
作者的规矩：吊着的东西要有物理。拴着的那一行永远不动，越往下动得越多；重的慢、动得少，布的下摆比上头慢半拍，挨着的几件错开。
要加一件：在 HANG 里写一条，重跑 tools/jing_make.py。看样子：python3 tools/swing.py 名字 出图.png
一件 = (画法, 框 [左, 上, 右, 下]（图里的像素，右下不含；两件咬着的可以接着写好几个框）, 拴在哪一行, 最多挪几像素)。前面的先挑走像素。画法：
  摆  整件斜着荡，像灯笼、罐子        布  越往下越软，下摆慢半拍        兜  上沿钉死，布肚子一鼓一瘪（只往下鼓，后面的杆子不会露缺口），框的左右 = 两头拴着的地方
  不动  挨得太近、怕被别的框带走的（斜撑）"""
import math, sys, zlib
from pathlib import Path
import numpy as np
from PIL import Image

BEAT = .1          # stream.gd 一拍
TOL = .03          # 和存过的某一张不一样的像素不到百分之三就不另存：那一屏的内存要压在 230 MB 以下
NEAR_TOL = .09     # 最前面那几件大，一格就是 0.1 MB，放宽一点
# 名字: [几格转一圈, [一件, …], 每件单独一张吗（图很空的才要）]
HANG = {
    "摊_灯笼": [24, [("摆", [0, 0, 13, 40], 0, 1.6), ("摆", [31, 0, 43, 18], 0, 1.4), ("摆", [13, 0, 31, 40], 0, 2.2), ("摆", [41, 0, 62, 40], 0, 2.4), ("摆", [62, 0, 80, 40], 0, 1.4), ("摆", [99, 0, 108, 17], 0, 1.4), ("摆", [86, 0, 103, 40], 0, 1.8)]],
    "摊_伞_大": [28, [("摆", [0, 0, 47, 82], 0, 3)]],
    "摊_花布": [22, [("兜", [0, 0, 63, 24], 0, 2), ("兜", [63, 0, 129, 24], 0, 2), ("布", [18, 46, 38, 87], 46, 2.2), ("布", [38, 46, 54, 87], 46, 1.8), ("布", [54, 46, 77, 87], 46, 2.6), ("布", [77, 46, 92, 87], 46, 1.8), ("布", [92, 46, 115, 87], 46, 2.4)]],
    "摊_卖布的": [26, [("布", [0, 0, 57, 80], 0, 3), ("布", [57, 0, 109, 51], 0, 2.4)]],
    "皮货棚": [28, [("摆", [12, 17, 44, 64], 18, 1.8), ("摆", [45, 17, 71, 54], 18, 1.6), ("摆", [80, 17, 112, 67, 112, 17, 113, 27, 113, 20, 114, 26, 112, 48, 113, 54], 18, 1.8), ("摆", [112, 17, 131, 46], 17, 1.4)]],
    "写信的晾信绳": [20, [("布", [18, 7, 31, 21], 7, 1.6), ("布", [32, 9, 43, 24], 9, 1.8), ("布", [77, 13, 90, 26], 13, 1.6), ("布", [90, 13, 101, 28], 13, 1.8), ("布", [101, 13, 112, 26], 13, 1.6), ("布", [133, 10, 145, 24], 10, 1.6)]],
    "药铺顶的草药架": [22, [("摆", [a, 12, b, 44], 12, m) for a, b, m in ((11, 22, 1.2), (22, 31, 1.2), (31, 44, 1.5), (44, 54, 1.2), (54, 67, 1.6), (67, 75, 1.2), (80, 91, 1.4), (91, 104, 1.6), (104, 114, 1.2), (114, 127, 1.5), (127, 138, 1.2))]],
    "面铺布幌": [24, [("布", [0, 0, 15, 27], 0, 1.7)]],
    "晾面1": [20, [("布", [0, 3, 12, 36], 3, 1.5), ("布", [12, 3, 24, 36], 3, 1.5)]],
    "晾面2": [20, [("布", [0, 3, 13, 31], 3, 1.4), ("布", [13, 3, 26, 31], 3, 1.4)]],
    "晾_条纹单子": [24, [("布", [0, 0, 19, 37], 9, 2.4)]],
    "晾_小褂": [20, [("布", [0, 0, 13, 19], 1, 1.7)]],
    "晾_袜子": [18, [("布", [0, 0, 6, 11], 1, 1.4)]],
    "陶铃二": [26, [("摆", [0, 0, 8, 43], 0, 2.4)]],
    "秋千": [30, [("摆", [0, 0, 30, 100], 7, 2.6)]],
    "棚架_东口木架": [28, [("不动", [20, 13, 37, 30], 0, 0), ("摆", [29, 14, 56, 40], 14, 1.6), ("摆", [57, 14, 72, 50], 14, 1.7), ("摆", [78, 13, 111, 58], 13, 2), ("摆", [111, 14, 121, 37], 14, 1.4), ("摆", [120, 38, 134, 61], 36, 1.2)]],
    "绳桥_鼓楼到客栈": [22, [("布", [26, 32, 39, 53], 33, 2), ("布", [44, 42, 54, 53], 42, 1.5), ("布", [89, 73, 102, 97], 73, 2.2), ("布", [102, 80, 113, 96], 80, 1.8), ("布", [152, 113, 166, 131], 113, 2), ("布", [195, 142, 211, 170], 142, 2.4), ("布", [214, 151, 223, 163], 151, 1.6), ("布", [277, 193, 290, 217], 193, 2.2), ("布", [324, 221, 334, 234], 221, 1.5)], True],
    "摊_卖罐子的_布": [26, [("兜", [2, 0, 24, 37], 0, 1.6), ("兜", [27, 0, 51, 37], 0, 2), ("兜", [54, 0, 75, 37], 0, 1.6), ("兜", [78, 0, 109, 37], 0, 2)]],
    "摊_草席": [26, [("布", [0, 0, 27, 42], 0, 1.4)]],
    "棚架_水铺": [22, [("摆", [98, 17, 109, 31], 17, 1.3), ("摆", [109, 17, 120, 31], 17, 1.3), ("摆", [120, 17, 132, 31], 17, 1.3)]],
    "摊_修锁的": [18, [("摆", [6, 1, 18, 13], 1, 1), ("摆", [18, 1, 23, 8], 1, .8), ("摆", [23, 1, 29, 13], 1, 1.1)]],
    "糖铺檐布": [24, [("兜", [0, 0, 34, 30], 0, 2), ("兜", [34, 0, 69, 26], 0, 2)]],
    "摊_陶碗_布": [24, [("兜", [0, 0, 50, 49], 0, 2), ("兜", [50, 0, 110, 49], 0, 2), ("兜", [110, 0, 190, 49], 0, 2)]],
    "摊_干果_布": [24, [("兜", [0, 0, 94, 26], 0, 2.4)]],
    "摊_烤饼_布": [24, [("兜", [0, 0, 44, 22], 0, 2), ("兜", [44, 0, 93, 22], 0, 2)]],
    "摊_桥头早饭_布": [24, [("兜", [0, 0, 51, 26], 0, 2), ("兜", [51, 0, 104, 26], 0, 2), ("兜", [104, 0, 139, 26], 0, 1.6)]],
    "错棚_布庄右": [26, [("兜", [0, 0, 29, 34], 0, 2), ("兜", [29, 0, 63, 34], 0, 2)]],
    # 三张头顶篷是一条接着的大布：接缝两边写同一段（右边那张的左头是负数），鼓起来才接得上
    "头顶篷_糖铺": [30, [("兜", [2, 0, 119, 42], 0, 3), ("兜", [124, 0, 267, 42], 0, 3)]],
    "头顶篷_布庄": [30, [("兜", [-15, 0, 128, 44], 0, 3), ("兜", [131, 0, 311, 44], 0, 3)]],
    "头顶篷_菜铺": [30, [("兜", [0, 0, 108, 44], 0, 3), ("兜", [113, 0, 247, 44], 0, 3)]],
    "大篷": [30, [("兜", [-6, 0, 175, 110], 0, 4)]],
}
HANG["摊_灯笼_点着"] = HANG["摊_灯笼"]
SAME = {"头顶篷_布庄": ("头顶篷_糖铺", 1)}                # 第一件跟着谁的第几件一起鼓
# 最前面那层：整件从屏幕上头吊下来。[几格, 横杆在哪一行（None = 没有横杆，一整件）, 横杆荡几像素, 杆底下每件再荡几像素, 画法]。杆底下有几件自己数，画的人重画了也不用改这里
NEAR = {"前景_鱼干": [26, 64, 1.6, 3, "摆"], "前景_辣椒蒜": [24, 60, 1.6, 3.2, "摆"], "前景_挂着的席子": [28, 62, 1.4, 3, "布"], "前景_伞": [30, None, 0, 5, "摆"]}


def wind(t, late):
    """一圈里风怎么推，t、late 是一圈的几分之几。两下不一样大，才不像钟摆"""
    a = math.tau * (t - late); return .78 * math.sin(a) + .3 * math.sin(2 * a + .9)


def late(name, i):
    """这一件比别人晚多少：照名字定死，点着的灯笼和没点的才对得上"""
    if i == 0 and name in SAME: name, i = SAME[name]
    return (zlib.crc32(name.replace("_点着", "").encode()) % 97 / 97 + i * .23) % 1


def slide(out, im, mask, dx, dy=None):
    """mask 里的像素挪过去，盖在 out 上。dx、dy 是每个像素挪几格"""
    y, x = np.nonzero(mask); X, Y = x + dx[y, x], y + (dy[y, x] if dy is not None else 0)
    ok = (X >= 0) & (Y >= 0) & (X < out.shape[1]) & (Y < out.shape[0]); out[Y[ok], X[ok]] = im[y[ok], x[ok]]


def lean(kind, rows, top, bottom, most, t, l):
    """每一行往旁边挪几像素（小数）"""
    u = np.clip((rows - top) / max(bottom - top, 1), 0, 1)
    if kind == "摆": return most * wind(t, l) * u
    return most * np.array([wind(t, l + .16 * v) for v in u]) * u ** 1.3


def belly(im, mask, out, box, most, t, l):
    """上沿钉死，每一列往下拉长一点：两头不动，中间最多"""
    for x in np.flatnonzero(mask.any(0)):
        rows = np.flatnonzero(mask[:, x]); a, b = rows[0], rows[-1]; u = (x - box[0]) / (box[2] - box[0])
        k = round(max(0, math.sin(math.pi * min(max(u, 0), 1))) ** .7 * most * (.5 + .5 * max(-1, min(1, wind(t, l + .18 * u)))))
        for y in range(a, min(b + k, out.shape[0] - 1) + 1):
            s = a + round((y - a) * (b - a) / max(b - a + k, 1))
            if mask[s, x]: out[y, x] = im[s, x]


def thin(cells, tol):
    """和存过的哪一张几乎一样就不另存（荡过去和荡回来会路过一样的姿势），那一拍放存过的那张。返回 (要存的几格, 每一拍放第几格)"""
    kept, order = [], []
    for f in cells:
        off = [int((f != k).any(-1).sum()) for k in kept]
        if not off or min(off) > tol * (f[..., 3] > 0).sum(): kept.append(f); order.append(len(kept) - 1)
        else: order.append(off.index(min(off)))
    return kept, order


def strips(name, im, near=False):
    """返回 (不动的那张或者 None, [(几格横排, 一格的左上角在原图哪儿, 一格多大, 每一拍放第几格)])"""
    a = np.array(im.convert("RGBA")); solid = a[..., 3] > 0; H, W = solid.shape; Y = np.arange(H)
    if near: return None, [_near(name, a, solid)]
    n, parts, alone = (*HANG[name], False)[:3]; free, took = solid.copy(), []
    for kind, box, top, most in parts:
        m = np.zeros_like(solid)
        for l, t, r, b in zip(*[iter(box)] * 4): m[max(t, 0):b, max(l, 0):r] = free[max(t, 0):b, max(l, 0):r]
        assert m.any(), (name, box); took.append(m); free &= ~m
    left_ = np.any([m for m, q in zip(took, parts) if q[0] == "不动"] or [np.zeros_like(solid)], 0); go = [i for i, q in enumerate(parts) if q[0] != "不动"]
    groups = [[i] for i in go] if alone else [go]; out = []
    for g in groups:
        ys, xs = np.nonzero(np.any([took[i] for i in g], 0)); pad = math.ceil(max(parts[i][3] for i in g)) + 1
        x0, y0, x1, y1 = xs.min() - pad, ys.min(), xs.max() + 1 + pad, ys.max() + 1 + pad; big = np.zeros((H + 2 * pad, W + 2 * pad, 4), np.uint8); big[:H, pad:pad + W] = a; cells = []
        for c in range(n):
            f = np.zeros_like(big)
            for i in g:
                kind, box, top, most = parts[i]; m = np.zeros(big.shape[:2], bool); m[:H, pad:pad + W] = took[i]; low = np.flatnonzero(m.any(1))[-1]
                if kind == "兜": belly(big, m, f, [box[0] + pad, 0, box[2] + pad, 0], most, c / n, late(name, i)); continue
                dx = np.round(lean(kind, np.arange(big.shape[0]), top, low, most, c / n, late(name, i))).astype(int); slide(f, big, m, np.repeat(dx[:, None], big.shape[1], 1))
            cells.append(f[y0:y1, x0 + pad:x1 + pad])
        cells, order = thin(cells, TOL); out.append((Image.fromarray(np.concatenate(cells, 1)), (int(x0), int(y0)), (int(x1 - x0), int(y1 - y0)), order))
    free |= left_; left = a.copy(); left[~free] = 0
    return (Image.fromarray(left) if free.any() else None), out


def pieces(solid, bar):
    """横杆底下各是一件：连着的算一件，碎的归最近的那件"""
    from scipy.ndimage import label
    m = solid.copy(); m[:bar] = False; lab, k = label(m, np.ones((3, 3))); size = np.bincount(lab.ravel())[1:]; big = [i + 1 for i in range(k) if size[i] > 120]
    mid = {i: np.flatnonzero((lab == i).any(0)).mean() for i in range(1, k + 1)}; out = {i: lab == i for i in big}
    for i in range(1, k + 1):
        if i not in out: out[min(big, key=lambda j: abs(mid[j] - mid[i]))] |= lab == i
    return [out[i] for i in sorted(big, key=mid.get)]


def _near(name, a, solid):
    n, bar, swing, most, kind = NEAR[name]; H, W = solid.shape; Y = np.arange(H); pad = math.ceil(swing + most) + 1; cells = []
    bits = pieces(solid, bar) if bar else [solid]; frame = solid & ~np.any(bits, 0); big = np.zeros((H, W + 2 * pad, 4), np.uint8); big[:, pad:pad + W] = a; wide = lambda m: np.pad(m, ((0, 0), (pad, pad)))
    for c in range(n):
        f = np.zeros_like(big); base = swing * wind(c / n, 0) * np.clip(Y / bar, 0, 1) if bar else np.zeros(H)
        for i, m in enumerate(bits):
            low = np.flatnonzero(m.any(1))[-1]; d = base + lean(kind, Y, bar or 0, low, most * (low - (bar or 0)) / (H - (bar or 0)), c / n, .1 + i * .13 + late(name, i) * .1)
            slide(f, big, wide(m), np.repeat(np.round(d).astype(int)[:, None], big.shape[1], 1))
        slide(f, big, wide(frame), np.repeat(np.round(base).astype(int)[:, None], big.shape[1], 1)); cells.append(f)
    cells, order = thin(cells, NEAR_TOL); return Image.fromarray(np.concatenate(cells, 1)), (-pad, 0), (W + 2 * pad, H), order


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent; name = sys.argv[1]; f = next(p for p in (root / "../云/art/sand_town").rglob(name + ".png")); im = Image.open(f).convert("RGBA"); im = im if name in NEAR else im.crop(im.getbbox())
    still, out = strips(name, im, name in NEAR)
    for i, (row, at, size, order) in enumerate(out): row.save(sys.argv[2].replace(".png", f"_{i}.png")); print(name, at, size, order)
