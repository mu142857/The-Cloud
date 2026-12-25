"""看包：主角把大衣往两边一拉，里子上挂着包里的东西。这里只管画，怎么挑怎么放在 看包.py。
大衣拉开的样子是我拼的底子（octo-anim 画好了换掉）：帽子和脸、领子、触手用 hero.png 现成的，两片里子这里画。坐标都从脚底正中量，左右 -/+，往上是负。"""
import sys, os, math
sys.dont_write_bytecode = True
import 拉坯_画 as P
from 拉坯_画 import *
云_ = P.云; 件 = J(游 / "data/economy.json")["items"]; _图 = {}
布 = np.array([(38, 18, 24), (56, 27, 31), (74, 37, 37), (92, 49, 44), (112, 64, 52)], np.uint8)      # 里子：偏红褐，比大衣暗
面 = np.array([(26, 52, 48), (40, 78, 66), (66, 108, 84)], np.uint8)                                      # 大衣面子，只在边上翻出来一条
手色 = [(120, 104, 104), (198, 184, 168), (240, 231, 215)]
def 图标(i):
    if i not in _图: q = np.array(I.open(游 / f"art/items/{i}.png").convert("RGBA")); y, x = np.where(q[..., 3] > 127); _图[i] = q[y.min():y.max() + 1, x.min():x.max() + 1]
    return _图[i]
# ---------------------------------------------------------------- 里子：一边一片，开 = 拉开几成
宽, 顶, 底边 = 34, -46, -8
def 片(开, 喘=0.):
    """右边那片。每一列的 [上沿, 下沿]，x 从身子边 8 起"""
    n = int(round(宽 * 开)); o = {}
    for k in range(n):
        u = k / max(1, 宽 - 1); 垂 = 3.2 * math.sin(math.pi * min(1, k / max(1, n - 1)))                       # 上沿拎着两头，中间垂一点
        t = -37 + (顶 + 37) * (k / max(1, n - 1)) ** 1.5 + 垂 * .8 - 喘; b = 底边 - 1 - 4.5 * u ** 2 + .8 * math.sin(k * .62 + .6) ; o[8 + k] = (round(t), round(b))
    return o
def 画片(A, x, y, 开, 边, 喘=0.):
    """边 = 1 右 / -1 左"""
    q = 片(开, 喘); ks = sorted(q)
    if not ks: return
    for k in ks:
        t, b = q[k]; 沿 = k - ks[0]; 折 = math.sin(k * .62 + .6)                                               # 布折：竖着几道，跟下摆的起伏对着
        for r in range(t, b):
            v = 2.0 + .75 * 折 * min(1, (r - t) / 12) - (r - t) / 34 + (.55 if 边 < 0 else -.2)                    # 左边那片朝着光
            if 沿 < 4: v -= (4 - 沿) * .45                                                                    # 挨着身子的地方暗
            if r - t < 2: v -= .5
            if (k * 7 + r * 13) % 23 == 0: v += .5                                                          # 布的粗纹
            c = 布[int(np.clip(v, 0, 4))]
            if k >= ks[-1] - 1: c = 面[2 if 边 < 0 and k == ks[-1] else 1 if k == ks[-1] else 0]                      # 门襟翻过来的那条绿边
            elif r >= b - 1: c = 面[0] if 折 < 0 else 面[1]
            X = x + (k if 边 > 0 else -k - 1); A[y + r, X] = c
        if 4 < 沿 < len(ks) - 3 and k % 3 and t + 4 < b: A[y + t + 3, x + (k if 边 > 0 else -k - 1)] = 布[4 if 边 < 0 else 3]            # 上沿缝的一道线
    k = ks[-1]; t = q[k][0]; X = x + (k if 边 > 0 else -k - 1)                                                       # 捏着衣角的手
    for dy, row in enumerate(("0121", "1222", "1222", "0110")):
        for dx, c in enumerate(row):
            if (dy, dx) in ((0, 0), (3, 0), (3, 3)): continue
            A[y + t - 1 + dy, X + (dx - 2) * 边] = 手色[int(c)]
    A[y + t + 3, X - 边] = (122, 32, 44); A[y + t + 3, X] = (92, 24, 38)                                                    # 袖口那道红
# ---------------------------------------------------------------- 身子
def 她站着(A, x, y, 开, 喘=0., 体=[None]):
    if 体[0] is None: b = 体[0] = 真.body([1.] * 401, -200); b.facing = 1; b.put(真.V2(0, 0)); [b.walk(1 / 60, 真.V2(0, 0), 0., 0, False) for _ in range(60)]
    b = 体[0]; o = 真.legs(b, 0, 6, [0, 1, 2, 3, 4, 5]).astype(np.uint8); 盖 = lambda q: A.__setitem__((slice(y - 101, y - 101 + 150), slice(x - 92, x - 92 + 184)), np.where(q[..., 3:] > 127, q[..., :3], A[y - 101:y + 49, x - 92:x + 92]))
    盖(晒(o)); c = lambda cell: 晒(真.coat(b, cell, (54, 30), False, True).astype(np.uint8))
    if 开 <= .02: 盖(c((0, 0))); return
    for r in range(-38, -11):                                                                                # 大衣底下的身子
        w = 8 + (r + 38) // 9
        for k in range(-w, w): v = .5 + .5 * math.sin((k + 1) * 1.05) - abs(k) / 12 - (r + 38) / 60; A[y + r, x + k] = [(44, 14, 30), (66, 20, 32), (90, 28, 34), (112, 40, 36)][int(np.clip(v * 4 + .8, 0, 3))]
    画片(A, x, y, 开, -1, 喘); 画片(A, x, y, 开, 1, 喘); 盖(c((4, 1))); 盖(c((1, 1)))
# ---------------------------------------------------------------- 挂在哪
def 挂(包):
    """包 = [物品, …]，最多十六件。先放大的，哪边空就往哪边挂；一件一件找放得下的地方。返回跟 包 一样长的 [(x, y), …] = 图标左上角"""
    W, HH = 宽 - 5, 30; 用 = {-1: np.zeros((HH + 16, W + 18), int), 1: np.zeros((HH + 16, W + 18), int)}; 满 = {-1: 0, 1: 0}; o = [None] * len(包)
    大 = lambda k: -图标(包[k]).shape[0] * 图标(包[k]).shape[1]
    for k in sorted(range(len(包)), key=lambda k: (大(k), k)):
        h, w = 图标(包[k]).shape[:2]; 边 = -1 if 满[-1] <= 满[1] else 1; 满[边] += (h + 2) * (w + 1); 好 = None
        for y in range(HH - h + 1):
            for x in range(W - w + 1):
                外 = x                                                                     # 离身子多远
                沿 = 5.5 * (1 - min(1, 外 / 宽)) ** 1.5; 摆 = 4.5 * ((外 + w) / 宽) ** 2                     # 上沿靠身子那头低，下摆靠外那头高
                if y < 沿 or y + h > HH - 摆 + 2: continue
                p = int(用[边][y:y + h + 2, x:x + w + 1].sum()) * 100 + (y * 3 + x if h < 12 else (HH - h - y) * 3 + x)          # 小的从上头挂起，大的坠在底下
                if 好 is None or p < 好[0]: 好 = (p, x, y)
        _, x, y = 好; 用[边][y:y + h + 2, x:x + w + 1] += 1; o[k] = (10 + x if 边 > 0 else -10 - x - w, 顶 + 7 + y)
    return o
def 画件(A, x, y, i, 位, 晃=0., 挑=False, 暗=False):
    q = 图标(i); h, w = q.shape[:2]; X, Y = x + 位[0], y + 位[1]; 中 = X + w // 2
    A[Y - 2, 中] = (222, 190, 130); A[Y - 1, 中] = (120, 86, 66)                                                   # 别针、线
    for r in range(h):
        d = round(晃 * (r + 2) / 9)
        for c in range(w):
            if q[r, c, 3] > 127:
                v = q[r, c, :3].astype(float); A[Y + r, X + c + d] = v * (.8, .77, .82) if 暗 else v
        ks = np.where(q[r, :, 3] > 127)[0]
        if len(ks) and X + ks[-1] + d + 1 < A.shape[1]: A[Y + r, X + ks[-1] + d + 1] = (A[Y + r, X + ks[-1] + d + 1] * .55).astype(np.uint8)              # 落在布上的影子
if __name__ == "__main__":
    包 = ["shard", "jar", "salt", "candy", "pickle", "clay_bowl", "odd_sock", "copper_bead", "melon_strip", "cloth", "button", "tap_handle", "greens", "copper_bell", "stamp", "dried_fish"]
    A = np.full((260, 110 * 4 + 200, 3), (150, 104, 84), np.uint8)
    for n, (k, 数) in enumerate(((0, 0), (.4, 0), (1, 5), (1, 16))):
        x = 155 + n * 110; 她站着(A, x, 130, k); 位 = 挂(包[:数])
        for j, (i, p) in enumerate(zip(包, 位)): 画件(A, x, 130, i, p)
    A = A[62:140, 100:540]; I.fromarray(A).resize((A.shape[1] * 4, A.shape[0] * 4), 0).save(OUT / "底子.png")
