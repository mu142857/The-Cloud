"""挂着的东西自己会晃：把一张静止的图里挂着的那几件抠出来，拼成一张零件图，加上「拴在哪、多长、最多挪几像素」。jing_make.py 用，不改源图。
人从跟前走过、落在它头顶上，另外带一下，只在 sway.gd 的 _feel() 里，这里不算。
怎么动由 scripts/sway.gd 现画：一件只有一张图，一行一行往旁边挪整像素，一拍 100 毫秒。风是一阵一阵的，从左往右走过去，见 wave()。
作者的规矩：吊着的东西要有物理。拴着的那一行永远不动，越往下动得越多；重的慢、动得少，布的下摆比上头慢半拍，挨着的几件错开。
要加一件：在 HANG 里写一条，重跑 tools/jing_make.py。看样子：python3 -B tools/swing.py 名字 出.gif
一件 = (画法, 框 [左, 上, 右, 下]（图里的像素，右下不含；两件咬着的可以接着写好几个框）, 拴在哪一行, 最多挪几像素)。前面的先挑走像素。画法：
  摆  整件斜着荡，像灯笼、罐子        布  越往下越软，下摆慢半拍        兜  上沿钉死，布肚子一鼓一瘪（只往下鼓，后面的杆子不会露缺口），框的左右 = 两头拴着的地方
  杠  秤杆：绕着支点两头上下（tip）      弦  绷着的线：两头不动，当中鼓
  不动  挨得太近、怕被别的框带走的（斜撑）
改 wave() 或者 pose() 就要一起改 scripts/sway.gd，两边算的必须一样。"""
import json, math, sys, zlib
from pathlib import Path
import numpy as np
from PIL import Image

BEAT = .1          # 一拍
# 名字: [晃一个来回几拍, [一件, …], 每件单独一张吗（图很空的才要）]
HANG = {
    "摊_灯笼": [24, [("摆", [0, 0, 13, 40], 0, 1.6), ("摆", [31, 0, 43, 18], 0, 1.4), ("摆", [13, 0, 31, 40], 0, 2.2), ("摆", [41, 0, 62, 40], 0, 2.4), ("摆", [62, 0, 80, 40], 0, 1.4), ("摆", [99, 0, 108, 17], 0, 1.4), ("摆", [86, 0, 103, 40], 0, 1.8)]],
    "摊_伞_大": [28, [("摆", [0, 0, 47, 82], 0, 3)]],
    "摊_花布": [22, [("兜", [0, 0, 63, 24], 0, 2), ("兜", [63, 0, 129, 24], 0, 2), ("布", [18, 46, 38, 87], 46, 2.2), ("布", [38, 46, 54, 87], 46, 1.8), ("布", [54, 46, 77, 87], 46, 2.6), ("布", [77, 46, 92, 87], 46, 1.8), ("布", [92, 46, 115, 87], 46, 2.4)]],
    "摊_卖布的": [26, [("布", [0, 3, 93, 69], 3, 3)]],
    "皮货棚": [28, [("摆", [12, 17, 44, 64], 18, 1.8), ("摆", [45, 17, 71, 54], 18, 1.6), ("摆", [80, 17, 112, 67, 112, 17, 113, 27, 113, 20, 114, 26, 112, 48, 113, 54], 18, 1.8), ("摆", [112, 17, 131, 46], 17, 1.4)]],
    "写信的晾信绳": [20, [("布", [18, 9, 30, 23], 9, 1.6), ("布", [32, 12, 43, 28], 12, 1.8), ("布", [77, 16, 90, 30], 16, 1.6), ("布", [91, 16, 102, 33], 16, 1.8), ("布", [102, 15, 112, 28], 15, 1.6), ("布", [133, 13, 144, 28], 13, 1.6)]],
    "药铺顶的草药架": [22, [("不动", [11, 36, 18, 44], 0, 0), ("不动", [136, 41, 138, 44], 0, 0)] + [("摆", [a, 12, b, 44], 12, m) for a, b, m in ((11, 22, 1.2), (22, 31, 1.2), (31, 44, 1.5), (44, 54, 1.2), (54, 67, 1.6), (67, 75, 1.2), (80, 91, 1.4), (91, 104, 1.6), (104, 114, 1.2), (114, 127, 1.5), (127, 138, 1.2))]],
    "面铺布幌": [28, [("摆", [0, 0, 15, 27], 0, 1.4)]],      # 12-25 换成木牌了，整块晃，不打弯
    "晾面1": [20, [("布", [0, 3, 12, 36], 3, 1.5), ("布", [12, 3, 24, 36], 3, 1.5)]],
    "晾面2": [20, [("布", [0, 3, 13, 31], 3, 1.4), ("布", [13, 3, 26, 31], 3, 1.4)]],
    "晾_条纹单子": [24, [("布", [0, 0, 19, 37], 9, 2.4)]],
    "晾_小褂": [20, [("布", [0, 0, 13, 19], 1, 1.7)]],
    "晾_袜子": [18, [("布", [0, 0, 6, 11], 1, 1.4)]],
    "陶铃一": [22, [("摆", [0, 0, 8, 27], 4, 1.6)]],
    "陶铃二": [26, [("摆", [0, 0, 8, 43], 0, 2.4)]],
    "陶铃三": [24, [("摆", [0, 0, 6, 33], 4, 1.8)]],
    "茶馆的壶牌": [28, [("摆", [0, 5, 40, 60], 5, 2)]],
    "摊_伞_小": [26, [("摆", "收伞一", 36, .8), ("摆", "收伞二", 36, .8), ("摆", "粉伞", 40, 2), ("摆", "米伞", 40, 1.8)]],
    "秋千": [30, [("摆", [0, 0, 30, 100], 7, 2.6)]],
    "棚架_东口木架": [28, [("不动", [20, 13, 37, 30], 0, 0), ("摆", [29, 14, 56, 40], 14, 1.6), ("摆", [57, 14, 72, 50], 14, 1.7), ("摆", [78, 13, 111, 58], 13, 2), ("摆", [111, 14, 121, 37], 14, 1.4), ("摆", [120, 38, 134, 61], 36, 1.2)]],
    "绳桥_鼓楼到客栈": [22, [("布", [46, 43, 59, 64], 44, 2), ("布", [64, 53, 74, 64], 53, 1.5), ("布", [109, 84, 122, 108], 84, 2.2), ("布", [122, 91, 133, 107], 91, 1.8), ("布", [172, 124, 186, 142], 124, 2), ("布", [215, 153, 231, 181], 153, 2.4), ("布", [234, 162, 243, 174], 162, 1.6), ("布", [297, 204, 310, 228], 204, 2.2), ("布", [344, 232, 354, 245], 232, 1.5)], True],
    "收摊_伞架": [24, [("摆", [-3, 29, 7, 42], 29, 1), ("摆", [4, 29, 14, 47], 29, 1.2), ("摆", [20, 29, 30, 41], 29, 1), ("摆", [29, 29, 39, 44], 29, 1), ("摆", [71, 3, 81, 19], 3, 1)]],
    "不出摊_绳头": [20, [("布", [0, 0, 6, 16], 0, 1.2), ("布", [20, 0, 34, 16], 0, 1.8), ("布", [40, 0, 57, 16], 0, 1.2)]],      # 布摊没来，光架子上扯剩的
    "收摊_晾布架": [26, [("布", [0, 3, 45, 42], 3, 1.6)]],
    "收摊_桥头棚": [24, [("摆", [29, 4, 50, 42], 4, 1.2), ("摆", [51, 4, 64, 42], 4, 1.4), ("布", [-1, 4, 18, 32], 4, 1.4)]],
    "收摊_干果棚": [26, [("摆", [-1, 3, 25, 37], 3, 1.4), ("摆", [26, 3, 43, 24], 3, 1.2)]],
    "摊_卖罐子的_布": [26, [("兜", [2, 0, 24, 37], 0, 1.6), ("兜", [27, 0, 51, 37], 0, 2), ("兜", [54, 0, 75, 37], 0, 1.6), ("兜", [78, 0, 109, 37], 0, 2)]],
    "摊_草席": [26, [("布", [0, 6, 29, 48], 8, 1.4)]],
    "棚架_水铺": [22, [("摆", [98, 17, 109, 31], 17, 1.3), ("摆", [109, 17, 120, 31], 17, 1.3), ("摆", [120, 17, 132, 31], 17, 1.3)]],
    "摊_修锁的": [18, [("摆", [6, 1, 18, 13], 1, 1), ("摆", [18, 1, 23, 8], 1, .8), ("摆", [23, 1, 29, 13], 1, 1.1)]],
    "糖铺檐布": [24, [("兜", [4, 5, 32, 40], 5, 2), ("兜", [32, 5, 63, 40], 5, 2)]],
    "摊_陶碗_布": [24, [("兜", [0, 0, 50, 49], 0, 2), ("兜", [50, 0, 110, 49], 0, 2), ("兜", [110, 0, 190, 49], 0, 2)]],
    "摊_干果_布": [24, [("兜", [0, 0, 94, 26], 0, 2.4)]],
    "摊_烤饼_布": [24, [("兜", [0, 0, 44, 22], 0, 2), ("兜", [44, 0, 93, 22], 0, 2)]],
    "摊_桥头早饭_布": [24, [("兜", [0, 0, 51, 26], 0, 2), ("兜", [51, 0, 104, 26], 0, 2), ("兜", [104, 0, 139, 26], 0, 1.6)]],
    # 三张头顶篷是一条接着的大布：接缝两边写同一段（右边那张的左头是负数），鼓起来才接得上
    "头顶篷_糖铺": [30, [("兜", [2, 0, 119, 42], 0, 3), ("兜", [124, 0, 267, 42], 0, 3)]],
    "头顶篷_布庄": [30, [("兜", [-15, 0, 128, 44], 0, 3), ("兜", [131, 0, 311, 44], 0, 3)]],
    "头顶篷_菜铺": [30, [("兜", [0, 0, 108, 44], 0, 3), ("兜", [113, 0, 247, 44], 0, 3)]],
    "大篷": [30, [("兜", [-6, 0, 175, 116], 0, 4)]],
    # 镇上晾的、吊的，和进集市那座牌坊（sand-things，12-25：沿路走一遍，画死的那几件）
    "牌坊": [28, [("布", [52, 19, 66, 46], 19, 2.2), ("布", [66, 19, 79, 36], 19, 1.6), ("摆", [80, 19, 130, 72], 19, 2.2), ("布", [133, 19, 144, 36], 19, 1.6), ("布", [144, 19, 160, 42], 19, 2.2)]],
    "竹架_墙": [24, [("布", [145, 0, 172, 25], 0, 2)]],      # 右边原来还有一块灰布，拿走了，见 DROP
    "龙窑_后": [28, []],      # 吊篮、后头两件撤了（崖里减件），剩靠柱子的灯笼和布，在 ROUND3 里
    "通铺_后": [22, [("布", [12, 15, 23, 38], 20, 1.6), ("布", [25, 29, 36, 44], 30, 1.6)]],
    "晒场_后": [22, [("摆", [334, 68, 351, 80], 68, 1.2)]],
    # 第二批十处（sand-things，12-25）
    "窖拱": [32, [("摆", [9, 54, 29, 85], 54, 1.6), ("摆", [34, 54, 58, 95], 54, 2), ("摆", [62, 54, 80, 70], 54, 1), ("摆", [80, 54, 89, 69], 54, 1.2)]],
    "摊_卖罐子的_货": [24, [("摆", [0, 4, 10, 55, 10, 38, 12, 46], 4, 1.8)]],
    "鼓楼_棚": [28, [("布", [17, 17, 41, 62], 17, 2.6)]],
    "鸽子房_后": [20, [("摆", [238, 77, 241, 91], 77, 1.2), ("摆", [244, 77, 247, 86, 243, 85, 244, 87], 77, 1), ("摆", [249, 76, 252, 91], 76, 1.4)]],
    "拉坯铺_后": [22, [("布", [27, 5, 34, 21], 5, 1.5)]],
    "坡顶_墙": [20, [("摆", [111, 34, 117, 38], 33, 1), ("摆", [119, 31, 123, 35], 30, 1), ("摆", [125, 28, 129, 32], 27, 1), ("摆", [133, 21, 137, 26], 20, 1), ("摆", [138, 17, 142, 21], 16, 1), ("摆", [82, 45, 98, 63], 44, 1.2)]],
    "棚": [28, [("摆", [125, 38, 138, 57], 38, 1.6), ("摆", [148, 38, 158, 62], 38, 1.8)]],
    "鸽子房_墙": [24, [("布", [0, 12, 10, 23], 12, 1.4), ("摆", [32, 28, 45, 46], 28, 1.4), ("摆", [52, 49, 60, 66], 49, 1.6)]],
}
# 抠走以后后头是墙、会露洞的：这几个框里的洞，照同一行离得最近的墙色补上
FILL = {"棚": [[125, 38, 138, 57], [148, 38, 158, 62]], "摊_卖罐子的_货": [[10, 38, 12, 46]], "鸽子房_后": [[238, 84, 241, 91], [243, 84, 247, 87]]}
ROUND3 = True       # 房子上吊着的第 3 轮（sand-touch）：过审了
if ROUND3:
    HANG["龙窑_后"][1] += [("摆", [281, 49, 288, 61, 280, 50, 281, 51, 280, 52, 281, 58], 48, 1.7), ("布", [328, 42, 335, 59], 42, 2)]      # 靠着柱子的灯笼、布
    HANG["收摊_旧帽子棚"] = [20, [("布", [57, 11, 65, 23], 10, 2.2)]]      # 棚布卷起来，垂着的那截绳头
# 挂在柱子前头的：抠走以后柱子缺的那截，照哪一行的柱子抄。[左, 上, 右, 下（不含）, 抄哪一行]
POST = {"龙窑_后": [[280, 49, 284, 55, 46], [280, 55, 284, 61, 65], [333, 42, 335, 51, 41], [333, 51, 335, 59, 63]]}
HANG["东街布棚"] = [26, [("摆", [56, 10, 60, 37], 10, 2.4), ("兜", [1, 4, 18, 27], 7, 8), ("兜", [18, 4, 38, 27], 7, 10), ("兜", [38, 4, 56, 27], 7, 8)]]      # 东街两筐菜头上的小布棚（sand-things）
HANG["摊_灯笼_点着"] = HANG["摊_灯笼"]
DROP = {"竹架_墙": (271, 0, 297, 20)}      # 从图里擦掉的一块：大缸装上以后灰布贴着缸口（sand-key 的 最不像壁纸的屏）。jing_make.py 拆之前先擦，只删上面那条的话它会不动地留在墙上
# 几件叠在一起、按框切会切坏的：画的人拆开出了，一件一张，画布和整张一样大。上面的框写成图名，「大」= 不动的那张
SPLIT = {"摊_伞_小": Path(__file__).resolve().parents[2] / "art/sand_town/集市街上/街上的棚子/伞摊_拆开"}
SAME = {"头顶篷_布庄": ("头顶篷_糖铺", 1)}                # 第一件跟着谁的第几件一起鼓
# 最前面那层：整件从屏幕上头吊下来。[晃一个来回几拍, 横杆在哪一行（None = 没有横杆，一整件）, 横杆荡几像素, 杆底下每件再荡几像素, 画法]。杆底下有几件自己数，画的人重画了也不用改这里
NEAR = {"前景_鱼干": [26, 57, 1.6, 3, "摆"], "前景_辣椒蒜": [24, 60, 1.6, 3.2, "摆"], "前景_挂着的席子": [28, 62, 1.4, 3, "布"], "前景_伞": [30, None, 0, 5, "摆"]}


# ---------------------------------------------------------------- 风（和 scripts/sway.gd 一样）
WIND = json.loads((Path(__file__).resolve().parent.parent / "data/wind.json").read_text())


def wave(u, period, big=0.):
    """风推到几成，-1～1 上下。u = 秒 - x/95 + 50 - 这一件晚多少。和 scripts/wind.gd 的 cloth() 一样，数在 data/wind.json。早上风小，这里不算"""
    w, c = WIND, WIND["布"]
    def puff(k):
        h = abs(math.sin(k * 78.233 + 1.3)) * 43758.5; h -= math.floor(h); s = u - k * w["隔"] - h * w["晚"]
        if s <= 0: return 0.
        push = math.sin(s * math.pi / w["长"]) ** 2 if s < w["长"] else 0.; r = min(s / .8, 1)
        return (.55 + .45 * h) * (1 if k % 2 == 0 else w["小阵"]) * (c["推"] * push + c["荡"] * r * r * (3 - 2 * r) * math.exp(-max(s - 2, 0) / c["停"]) * math.sin(math.tau * s / period))
    v = c["平时"] * math.sin(math.tau * u / (period * 1.7))
    if big <= 0: return max(-1.1, min(1.1, v + puff(math.floor(u / w["隔"] / 2) * 2)))
    last = math.floor(u / w["隔"]); m = 1.1 * (1 + big); return max(-m, min(m, v + sum(puff(k) * (1 + big if k % 2 == 0 else 1) for k in (last, last - 1))))


def big_wave(u, period, big):
    """最前面那层另加一阵大的：十三秒那一阵多推 big 倍，中间那一阵照平常的来"""
    return wave(u, period, big)


def late(name, i):
    """这一件比别人晚多少，一个来回的几分之几：照名字定死，点着的灯笼和没点的才对得上"""
    if i == 0 and name in SAME: name, i = SAME[name]
    return (zlib.crc32(name.replace("_点着", "").encode()) % 97 / 97 + i * .23) % 1


def _bit(a, mask, kind, top, most, lag, **more):
    """抠一件出来：图 + 数。hold = 拴着的那行在零件里第几行，long = 从拴着的那行到最底下几行"""
    ys, xs = np.nonzero(mask); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1; im = np.where(mask[..., None], a, 0)[y0:y1, x0:x1].astype(np.uint8)
    return im, {"kind": kind, "at": [int(x0), int(y0)], "hold": int(top - y0), "long": int(top - y0 if kind == "草" else y1 - 1 - top), "most": most, "late": round(lag, 2), **more}


def _runs(mask, x0, y0):
    """兜着的布：一列列 [从第几列, 几列宽, 顶, 底]，顶底一样的并着，最多四列一段"""
    out = []
    for x in np.flatnonzero(mask.any(0)):
        r = np.flatnonzero(mask[:, x]); a, b = int(r[0] - y0), int(r[-1] - y0); q = out[-1] if out else None
        if q and q[0] + q[1] == x - x0 and q[1] < 4 and q[2:] == [a, b]: q[1] += 1
        else: out.append([int(x - x0), 1, a, b])
    return out


def _pack(bits, size, pad, period):
    """几件拼成一张零件图：高的先放，一排放满换一排。返回 (图, 左上角在原图哪儿, 多大, 数)"""
    order = sorted(range(len(bits)), key=lambda i: -bits[i][0].shape[0]); wide_ = max(max(b[0].shape[1] for b in bits), math.ceil(math.sqrt(sum(b[0].shape[0] * b[0].shape[1] for b in bits)) * 1.1)); x = y = row = 0; at = {}
    for i in order:
        h, w = bits[i][0].shape[:2]
        if x + w > wide_: x, y, row = 0, y + row, 0
        at[i] = (x, y); x += w; row = max(row, h)
    sheet = np.zeros((y + row, max(at[i][0] + bits[i][0].shape[1] for i in at), 4), np.uint8); l = min(b[1]["at"][0] for b in bits) - pad; t = min(b[1]["at"][1] for b in bits); r = max(b[1]["at"][0] + b[0].shape[1] for b in bits) + pad; d = max(b[1]["at"][1] + b[0].shape[0] for b in bits) + pad
    if size: l, t, r, d = -pad, 0, size[0] + pad, size[1]
    for i, (im, q) in enumerate(bits):
        x, y = at[i]; h, w = im.shape[:2]; sheet[y:y + h, x:x + w] = im; q["cell"] = [x, y, w, h]; q["at"] = [q["at"][0] - l, q["at"][1] - t]
    return Image.fromarray(sheet), (int(l), int(t)), (int(r - l), int(d - t)), {"period": period, "bits": [q for _, q in bits]}


def strips(name, im, near=False):
    """返回 (不动的那张或者 None, [(零件图, 摆的时候左上角在原图哪儿, 占多大, sway.gd 要的数)])"""
    a = np.array(im.convert("RGBA")); solid = a[..., 3] > 0
    if near: return None, [_near(name, a, solid)]
    n, parts, alone = (*HANG[name], False)[:3]; period = n * BEAT; one = [a] * len(parts)
    if name in SPLIT:
        one = [np.array(Image.open(SPLIT[name] / f"{q[1]}.png").convert("RGBA")) for q in parts]; a = np.array(Image.open(SPLIT[name] / "大.png").convert("RGBA")); assert all(b.shape == (*solid.shape, 4) for b in (a, *one)), name; solid = a[..., 3] > 0
    free, took = solid.copy(), []
    for i, (kind, box, top, most) in enumerate(parts):
        if name in SPLIT: took.append(one[i][..., 3] > 0); continue
        m = np.zeros_like(solid)
        for l, t, r, b in zip(*[iter(box)] * 4): m[max(t, 0):b, max(l, 0):r] = free[max(t, 0):b, max(l, 0):r]
        assert m.any(), (name, box); took.append(m); free &= ~m
    go = [i for i, q in enumerate(parts) if q[0] != "不动"]; out = []
    for g in ([[i] for i in go] if alone else [go]):
        bits = []
        for i in g:
            kind, box, top, most = parts[i]; more = {}
            if kind == "兜": ys, xs = np.nonzero(took[i]); more = {"u": [round(float(xs.min() - box[0]) / (box[2] - box[0]), 5), round(1 / (box[2] - box[0]), 6)], "runs": _runs(took[i], xs.min(), ys.min())}
            bits.append(_bit(one[i], took[i], kind, top, most, late(name, i) * .35 * period, **more))
        out.append(_pack(bits, None, math.ceil(max(parts[i][3] for i in g) * 1.1) + 1, period))
    left = a.copy(); left[~(free | np.any([m for m, q in zip(took, parts) if q[0] == "不动"] or [np.zeros_like(solid)], 0))] = 0
    for l, u, r, b, y in POST.get(name, []):
        k = left[u:b, l:r, 3] == 0; left[u:b, l:r][k] = np.broadcast_to(a[y, l:r], (b - u, r - l, 4))[k]
    for l, u, r, b in FILL.get(name, []):
        for y in range(u, b):
            c = left[y].copy(); near = [x for x in range(max(l - 9, 0), min(r + 9, len(c))) if c[x, 3]]
            for x in range(l, r):
                if not c[x, 3] and near: left[y, x] = c[min(near, key=lambda q: abs(q - x))]
    return (Image.fromarray(left) if left[..., 3].any() else None), out


def pieces(solid, bar):
    """横杆底下各是一件：连着的算一件，碎的归最近的那件"""
    from scipy.ndimage import label
    m = solid.copy(); m[:bar] = False; lab, k = label(m, np.ones((3, 3))); size = np.bincount(lab.ravel())[1:]; big = [i + 1 for i in range(k) if size[i] > 120]
    mid = {i: np.flatnonzero((lab == i).any(0)).mean() for i in range(1, k + 1)}; out = {i: lab == i for i in big}
    for i in range(1, k + 1):
        if i not in out: out[min(big, key=lambda j: abs(mid[j] - mid[i]))] |= lab == i
    return [out[i] for i in sorted(big, key=mid.get)]


def _near(name, a, solid):
    """横杆先荡，底下的跟着它荡、再各自晚一点荡（base = 跟着横杆的那一份）"""
    n, bar, swing, most, kind = NEAR[name]; H, W = solid.shape; period = n * BEAT; hung = pieces(solid, bar) if bar else [solid]; bits = []
    for i, m in enumerate(hung):
        low = np.flatnonzero(m.any(1))[-1]; bits.append(_bit(a, m, kind, bar or 0, round(most * (low - (bar or 0)) / (H - (bar or 0)), 2), (.1 + i * .13 + late(name, i) * .1) * period, **({"base": swing} if bar else {})))
    frame = solid & ~np.any(hung, 0)
    if frame.any(): im, q = _bit(a, frame, "摆", 0, swing, 0); q["long"] = bar; bits.append((im, q))
    return _pack(bits, (W, H), math.ceil((swing + most) * 1.1) + 1, period)


# ---------------------------------------------------------------- 照数摆成一张图（和 scripts/sway.gd 一样）
def pose(sheet, size, q, clock=None, x=0, flat=None, shove=0.):
    """clock 秒时这一件的样子；x = 它的左上角在世界哪儿。flat = 不看风，整件一律推到几成（算实不实用）。都不写 = 没有风"""
    a = np.array(sheet.convert("RGBA")); out = np.zeros((size[1] + 8, size[0], 4), np.uint8); P = q["period"]
    def v(at, lag, big=0, P=P):
        if flat is not None: return flat * (1 + big)
        u = 0 if clock is None else math.floor(clock * 10 + 1e-6) / 10 - at / 95 + 50 - lag; return 0. if clock is None else big_wave(u, P, big) if big else wave(u, P)
    def lay(im, X, Y):
        h, w = im.shape[:2]; l, r = max(X, 0), min(X + w, out.shape[1]); m = im[:, l - X:r - X]; d = out[Y:Y + h, l:r]; m = m[:len(d)]; k = m[..., 3] > 0; d[k] = m[k]
    for b in q["bits"]:
        cx, cy, w, h = b["cell"]; im = a[cy:cy + h, cx:cx + w]; X, Y = b["at"]
        if b["kind"] == "兜":
            left = x + X - b["u"][0] / b["u"][1]                      # 两头拴着的左边那头：两张接着的头顶篷用同一个数，缝才接得上
            node = [v(left, b["late"] + .18 * P * i / 6) for i in range(7)]
            for c, n, top, low in b["runs"]:
                u = min(max(b["u"][0] + b["u"][1] * (c + n / 2), 0), 1); i = min(int(u * 6), 5); f = node[i] + (node[i + 1] - node[i]) * (u * 6 - i)
                k = int(math.sin(math.pi * u) ** .7 * b["most"] * (.5 + .5 * max(-1, min(1, f))) + .5); r = low - top + 1; row = [top + int((j + .5) * r / (r + k)) for j in range(r + k)]; lay(im[row, c:c + n], X + c, Y + top)
            continue
        mid = x + X + w / 2; P = b.get("period", q["period"]); big = b.get("gust", 0); base = b.get("base", 0) * v(mid, 0, big, P) if "base" in b else 0; soft = b["kind"] == "布"; grass = b["kind"] == "草"; node = [v(mid, b["late"] + (.16 * P * i / 6 if soft or grass else 0), big, P) for i in range(7)]
        q_ = b.get("tip"); tip = (q_[2] * v(x + q_[0], 0, big, q["period"]) + q_[4] * shove) / q_[1] if q_ else 0      # 秤：和 sway.gd 的 tip 一样
        if b["kind"] == "杠":
            for i in range(w): lay(im[:, i:i + 1], X + i, Y + math.floor(tip * (X + i + .5 - q_[0]) + .5))
            continue
        if q_: Y += math.floor(tip * (q_[3] + .5 - q_[0]) + .5)
        weak = set(__import__("sway_knit").weak(im[..., 3] > 127)); was = None      # 一错开就断的那几行，和 sway.gd 一样补上
        for j in range(h):
            u = min(max((b["hold"] - j if grass else j - b["hold"]) / max(b["long"], 1), 0), 1); i = min(int(u * 6), 5); f = node[i] + (node[i + 1] - node[i]) * (u * 6 - i); d = math.floor(base + (b["most"] * f + b.get("kick", 0) * shove) * (u ** 1.3 if soft else u ** 1.7 if grass else math.sin(math.pi * u) if b["kind"] == "弦" else u) + .5)
            if was is not None and was != d and j - 1 in weak:
                for k in range(was, d, 1 if d > was else -1): lay(im[j:j + 1], X + k, Y + j)
            lay(im[j:j + 1], X + d, Y + j); was = d
    return Image.fromarray(out[:size[1]])


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent; name = sys.argv[1]; f = next(p for p in (root / "../art/sand_town").rglob(name + ".png")); im = Image.open(f).convert("RGBA"); im = im if name in NEAR else im.crop(im.getbbox())
    still, out = strips(name, im, name in NEAR); film = []
    for t in range(200):
        c = Image.new("RGBA", (im.width + 24, im.height + 12), (236, 196, 160, 255)); still and c.alpha_composite(still, (12, 0))
        for sheet, at, size, q in out: g = pose(sheet, size, q, t / 10, at[0]); c.alpha_composite(g, (12 + at[0], at[1])) if at[0] > -12 else c.alpha_composite(g.crop((-12 - at[0], 0, *g.size)), (0, at[1]))
        film.append(c.convert("RGB").resize((c.width * 3, c.height * 3), 0))
    film[0].save(sys.argv[2], save_all=True, append_images=film[1:], duration=100, loop=0); print(name, [(s.size, z) for s, _, z, _ in out])
