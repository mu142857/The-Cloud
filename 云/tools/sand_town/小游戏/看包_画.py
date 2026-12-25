"""看包：主角把大衣往两边一拉，里子上挂着包里的东西。这里只管画，怎么挑怎么放在 看包.py。
拉开的姿势是 octo-anim 画的（hero.png 第 11 行），东西挂在哪、怎么晃和 cloud_steam/scripts/coat.gd 一样，改一处要改两处。坐标都从脚底正中量，左右 -/+，往上是负。"""
import sys, os, math
sys.dont_write_bytecode = True
import 拉坯_画 as P
from 拉坯_画 import *
云_ = P.云; 件 = J(游 / "data/economy.json")["items"]; _图 = {}
亮布 = np.array((150, 82, 58))
def 图标(i):
    if i not in _图: q = np.array(I.open(游 / f"art/items/{i}.png").convert("RGBA")); y, x = np.where(q[..., 3] > 127); _图[i] = q[y.min():y.max() + 1, x.min():x.max() + 1]
    return _图[i]
# ---------------------------------------------------------------- 身子
import re
_里 = [int(v) for v in re.findall(r"Rect2\((\d+), (\d+), (\d+), (\d+)\)", next(l for l in (游 / "scripts/look_hero.gd").read_text().splitlines() if l.startswith("const LINING")))[0]] + [int(v) for v in re.findall(r"Rect2\((\d+), (\d+), (\d+), (\d+)\)", next(l for l in (游 / "scripts/look_hero.gd").read_text().splitlines() if l.startswith("const LINING")))[1]]
框 = {-1: (_里[0] - 38, _里[1] - 66), 1: (_里[4] - 38, _里[5] - 66)}; 宽, 高 = 24, 26                                          # 两片里子能挂东西的地方（look_hero.gd 的 LINING），下摆那头多用三格
张 = [0, .5, .8, 1]                                                                       # 拉到第几格，东西离身子有全开的几成远
def 她站着(A, x, y, 开, 秒=0., 看=0, 体=[None]):                                                    # 看 = -1 左 / 0 / 1 右 / 2 摇头
    if 体[0] is None: b = 体[0] = 真.body([1.] * 401, -200); b.facing = 1; b.put(真.V2(0, 0)); [b.walk(1 / 60, 真.V2(0, 0), 0., 0, False) for _ in range(60)]
    b = 体[0]; o = 真.legs(b, 0, 6, [0, 1, 2, 3, 4, 5]).astype(np.uint8); 盖 = lambda q: A.__setitem__((slice(y - 101, y - 101 + 150), slice(x - 92, x - 92 + 184)), np.where(q[..., 3:] > 127, q[..., :3], A[y - 101:y + 49, x - 92:x + 92]))
    拍 = int(秒 / .35) % 4; 盖(晒(o)); 盖(晒(真.coat(b, (0, 0) if 开 <= 0 else (int(开 * 3), 11) if 开 < 1 else (3 + 拍, 11), (54, 30), False, True).astype(np.uint8)))
    if 开 >= 1: 盖(晒(真.coat(b, ({0: 0, -1: 1, 1: 2}.get(看, 3 + int(秒 / .14) % 2), 12), (54, 30 + (拍 > 1)), False, True).astype(np.uint8)))
# ---------------------------------------------------------------- 挂在哪
def 挂(包):
    """包 = [物品, …]，最多十六件。先放大的，小的盖在上头；一件一件找地方，让被压的那件露得最多。返回跟 包 一样长的 [(边, x, y), …]，x、y 从那片框的左上角量"""
    放 = []; o = [None] * len(包)                                                              # 放 = [边, x, y, 宽, 高, 已经被压了多少]
    for k in sorted(range(len(包)), key=lambda k: (-图标(包[k]).shape[0] * 图标(包[k]).shape[1], k)):
        h, w = 图标(包[k]).shape[:2]; 好 = None
        for 边 in (-1, 1):
            for y in range(1, 高 - h + 1, 2):
                for 外 in range(0, 宽 - w + 1, 2):                                                # 离身子多远
                    x = 外 if 边 > 0 else 宽 - w - 外; p = y * .002 + 外 * .001 if h < 12 else (高 - h - y) * .002 + 外 * .001      # 小的从上头挂起，大的坠在底下
                    for q in 放:
                        if q[0] != 边: continue
                        c = max(0, min(x + w, q[1] + q[3]) - max(x, q[1])) * max(0, min(y + h, q[2] + q[4]) - max(y, q[2]))
                        if c: p += ((q[5] + c) / (q[3] * q[4])) ** 3 - (q[5] / (q[3] * q[4])) ** 3     # 越压得只剩一点，越不许再压
                    if 好 is None or p < 好[0]: 好 = (p, 边, x, y)
        _, 边, x, y = 好
        for q in 放:
            if q[0] == 边: q[5] += max(0, min(x + w, q[1] + q[3]) - max(x, q[1])) * max(0, min(y + h, q[2] + q[4]) - max(y, q[2]))
        放.append([边, x, y, w, h, 0]); o[k] = (边, x, y)
    return o
def 摆格(包):
    """一片三排，一排三个。大件占四格，长的占上下两格。摆不下返回 None，改用 挂()"""
    空 = {b: {(r, c) for r in range(3) for c in range(3)} for b in (-1, 1)}; o = [None] * len(包)
    for k in sorted(range(len(包)), key=lambda k: (-图标(包[k]).shape[0] * 图标(包[k]).shape[1], k)):
        h, w = 图标(包[k]).shape[:2]; cw, ch = 1 + (w > 9), 1 + (h > 9); 好 = None
        for b in (-1, 1):
            for r in range(4 - ch):
                for c in range(4 - cw):
                    格 = {(r + i, c + j) for i in range(ch) for j in range(cw)}
                    if not 格 <= 空[b]: continue
                    p = -len(空[b]) * 100 + ((r * 3 + c) if ch == 1 else (3 - ch - r) * 3 + c)
                    if 好 is None or p < 好[0]: 好 = (p, b, r, c, 格)
        if 好 is None: return None
        _, b, r, c, 格 = 好; 空[b] -= 格; x = c * 8 + (cw * 8 - w) // 2; y = r * 9 + (ch * 9 - h + 1) // 2; x = max(0, min(宽 - w, x)); o[k] = (b, x if b > 0 else 宽 - w - x, max(1, min(高 - h, y)))
    return o
def 在哪(位, 开=1.): 边, x, y = 位; fx, fy = 框[边]; s = 1. if 开 >= 1 else 张[int(开 * 3)]; return round((fx + x) * s), fy + y
def 画件(A, x, y, i, 位, 晃=0., 挑=False, 暗=False):
    q = 图标(i); h, w = q.shape[:2]; X, Y = x + 位[0], y + 位[1]; 中 = X + w // 2
    if 挑:                                                                                    # 挑到的：身后的布亮一块，自己往外拎两格，边上一圈亮边
        for r in range(-3, h + 4):
            for c in range(-3, w + 4):
                d = max(abs(r - (h - 1) / 2) / (h / 2 + 3), 0) ** 2 + (abs(c - (w - 1) / 2) / (w / 2 + 3)) ** 2
                if d < 1: A[Y + r, X + c] = A[Y + r, X + c] * (1 - .75 * (1 - d) ** .5) + 亮布 * .75 * (1 - d) ** .5
        Y -= 2; X += 1 if 位[0] > 0 else -1; 中 = X + w // 2
        for r in range(h):
            d = round(晃 * (r + 2) / 9)
            for c in range(w):
                if q[r, c, 3] > 127:
                    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): A[Y + r + dy, X + c + d + dx] = (255, 224, 164)
    A[Y - 2, 中] = (222, 190, 130); A[Y - 1, 中] = (120, 86, 66)                                                   # 别针、线
    for r in range(h):
        d = round(晃 * (r + 2) / 9)
        for c in range(w):
            if q[r, c, 3] > 127: v = q[r, c, :3].astype(float); A[Y + r, X + c + d] = v * (.5, .45, .52) if 暗 else np.minimum(255, v * 1.08) if 挑 else v
        ks = np.where(q[r, :, 3] > 127)[0]
        if not 挑 and len(ks) and X + ks[-1] + d + 1 < A.shape[1]: A[Y + r, X + ks[-1] + d + 1] = (A[Y + r, X + ks[-1] + d + 1] * .55).astype(np.uint8)              # 落在布上的影子
if __name__ == "__main__":
    包 = ["shard", "jar", "salt", "candy", "pickle", "clay_bowl", "odd_sock", "copper_bead", "melon_strip", "cloth", "button", "tap_handle", "greens", "copper_bell", "stamp", "dried_fish"]
    A = np.full((260, 110 * 4 + 200, 3), (150, 104, 84), np.uint8)
    for n, (k, 数) in enumerate(((0, 0), (.4, 0), (1, 5), (1, 16))):
        x = 155 + n * 110; 她站着(A, x, 130, k); 位 = 挂(包[:数])
        for j, (i, p) in enumerate(zip(包, 位)): 画件(A, x, 130, i, 在哪(p, k))
    A = A[62:140, 100:540]; I.fromarray(A).resize((A.shape[1] * 4, A.shape[0] * 4), 0).save(OUT / "底子.png")
