"""雪原针叶林 · 视差小样（Steam 版新星球，2026-12-02）。以后改雪原的图只改这一个文件。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/snowfield_art.py [--time day|night|dusk] [--preview] [--thumbs]

时段（2026-12-02 作者选定阴天白天）：
  --time day    默认。阴天白天（很亮）→ art/snowfield/*.png，scenes/snowfield_test.tscn 默认用它
  --time night  第一、二轮的极夜，存档 → art/snowfield/alt/night/
  --time dusk   暮光（中亮），存档 → art/snowfield/alt/dusk/
预览在 art/snowfield/_preview/<时段>/（_preview 有 .gdignore，Godot 不导入）。
  --thumbs    三张配色缩略稿 thumb_*.png（lilac 冷丁香夜 / dusk 紫灰暮光 / silver 银灰阴天），同一套构图换色
  --preview   三个镜头位置的合成图 + 晨的精灵站在地面上 + 4 倍放大自查图

画面（最早按极夜画的，白天档是同一套画法换明度，见下面「时段」一节）：雪原针叶林，光是地平线上的一圈冷丁香色天光（屏幕 x≈340，偏右）。
从远到近：一排雪山（ridge）→ 长满小云杉的缓坡（far）→ 结冰的湖，对岸一线雪松，湖面映着天光和对岸的树影（midfar）
→ 近岸一丛丛压着雪的云杉、冷杉（mid）→ 晨走的雪地：几棵大云杉、盖着雪的石头、冻住的小溪、露出雪的枯草（main）
→ 近黑的前景：垂下来的雪枝、雪堆（front）。飘雪在 Godot 里画（scripts/snowfield_test.gd），不烤进图里。

规则（作者定的）：
- 正侧面、平面视差，不画透视。480×270 屏幕，1 倍像素，alpha 只有 0/255，不描边。
- 身份色：冷丁香 / 紫灰（OKLCh h 约 290→334，暗部偏蓝紫、亮部偏丁香），不用森林的绿 / 青绿，也不用河流的蓝。
  颜色全由 col(L) 算：色相、彩度跟着明度走，所以「暗部和亮部色相拉开约 44°」是自动的。
  很小一点互补色：露出雪面的枯草（赭黄，h≈80）。
- 明暗：极夜档按森林关「主角亮、背景暗」画（晨身后 L≈0.17）。作者嫌太黑（「为啥都这么黑啊」），定了阴天白天：
  雪亮到 0.8 左右，晨靠暗的砖红斗篷压在亮雪上跳出来，晨身后那一条只要干净、不花。
- 光从右上来（天光 + 天顶的漫射）：积雪顶面最亮、右边亮、左边和被上一层枝压着的地方暗。
- 层次靠加东西不靠调色；留几段空路。重复的东西（树、石头）每个都用不同的 seed 和参数。所有随机固定 seed。
除了 sky（480 宽、钉在屏幕上），每层宽 960、左右无缝，Godot 里用 Parallax2D 横向重复。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "/Users/jiamulin/Desktop/程序programs/AI Oscar")
from oscarkit.palette import from_lch, oklab_to_srgb, to_lab  # noqa: E402

W, H = 960, 270          # 每层的宽高；屏幕 480×270
SW = 480
GROUND = 228             # 主层地面的平均高度（scripts/snowfield_test.gd 的 ground_y 和这里一样）
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "art" / "snowfield"
PREV = OUT / "_preview"
CHEN = ROOT / "art" / "characters" / "chen" / "chen_oscar.png"

# 层名 -> 跟镜头的比例。Godot 场景里的 scroll_scale 照这个填
SCROLL = {"sky": 0.0, "ridge": 0.06, "far": 0.18, "midfar": 0.38, "mid": 0.62, "main": 1.0, "front": 1.4}
GX, GY = 340, 174        # 天光中心（屏幕坐标；sky 不动，所以总在这里）
SHORE = 178              # 对岸（midfar）树根那一行；湖面从这里往下到 LAKE_END
LAKE_END = 203
NEAR = 207               # 近岸（mid）雪坡的上沿

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


# ---------------------------------------------------------------- 颜色

PALS = {
    # 名字: 暗部色相 h0、亮部色相 h1、暗部 / 亮部彩度、说明
    "lilac": dict(h0=282.0, h1=324.0, c0=0.034, c1=0.044, name="冷丁香夜"),
    "dusk": dict(h0=318.0, h1=368.0, c0=0.034, c1=0.05, name="紫灰暮光"),
    "silver": dict(h0=296.0, h1=340.0, c0=0.010, c1=0.013, name="银灰阴天"),
}
PAL = dict(PALS["lilac"])
GRASS_H = 80.0           # 枯草（互补色点缀）


def set_pal(name):
    PAL.clear()
    PAL.update(PALS[name])
    _COL.clear()
    _MIX.clear()


# ---------------------------------------------------------------- 时段（2026-12-02 第三轮：作者「为啥都这么黑啊」）
# day = 很亮的阴天白天，**作者 12-02 选定，是默认**（art/snowfield/*.png，场景默认就用它）；
# night = 第一、二轮的极夜、dusk = 中亮的暮光，存档在 art/snowfield/alt/night/、alt/dusk/（night 和当时逐像素一样）。
# 预览分别在 art/snowfield/_preview/day/、night/、dusk/。
# 画法全一样，只换三样东西：
#   bg    天空 / 远处褪色的目标明度（按高度）——白天天是亮的，远处往亮里褪
#   remap 东西（树、雪、石头、地面……）的明度：脚本里写的都是夜景的明度，按这张表映射到这一档
#         （单调的分段线性：暗的针叶、树干还是深的，雪拉到 0.7~0.85，亮雪暗树的对比保留）
#   其他  天光强弱、有没有星、近岸雪坡和前景剪影的明度、飘雪的明度
MODES = {
    "night": dict(name="极夜", dir="alt/night", prev="night", bg=None, remap=None, glow=0.17, stars=True,
                  bank=(0.26, 0.2, 0.15), front=(0.045, 0.06, 0.11, 0.16, 0.05, 0.07), flake=(0.5, 0.58)),
    "dusk": dict(name="暮光（中亮）", dir="alt/dusk", prev="dusk",
                 bg=[(0, .38), (60, .44), (110, .53), (150, .62), (172, .68), (184, .66), (200, .6), (215, .56), (270, .53)],
                 remap=[(0.0, 0.07), (0.04, 0.1), (0.08, 0.15), (0.12, 0.2), (0.2, 0.33), (0.3, 0.5),
                        (0.4, 0.64), (0.5, 0.74), (0.6, 0.8)],
                 glow=0.14, stars=False, bank=(0.38, 0.33, 0.28), front=(0.06, 0.08, 0.2, 0.3, 0.07, 0.09), drift=0.17,
                 flake=(0.84, 0.88)),
    "day": dict(name="阴天白天（很亮）", dir="", prev="day",
                bg=[(0, .7), (60, .73), (110, .77), (150, .8), (172, .82), (184, .81), (200, .78), (215, .75), (270, .72)],
                remap=[(0.0, 0.1), (0.04, 0.13), (0.08, 0.19), (0.12, 0.25), (0.2, 0.39), (0.3, 0.57),
                       (0.4, 0.72), (0.5, 0.82), (0.6, 0.86)],
                glow=0.04, stars=False, bank=(0.44, 0.39, 0.34), front=(0.08, 0.1, 0.26, 0.36, 0.09, 0.11), drift=0.2,
                flake=(0.9, 0.93)),
}
MODE = dict(MODES["night"])


def set_mode(name):
    """换时段：背景表、输出目录、颜色缓存一起换。night 和第一、二轮逐像素一样。"""
    global BG_Y, BG_L, OUT, PREV
    MODE.clear()
    MODE.update(MODES[name])
    bg = MODE["bg"] or BG
    BG_Y = np.array([b[0] for b in bg], float)
    BG_L = np.array([b[1] for b in bg], float)
    OUT = ROOT / "art" / "snowfield" / MODE["dir"] if MODE["dir"] else ROOT / "art" / "snowfield"
    PREV = ROOT / "art" / "snowfield" / "_preview" / MODE["prev"]
    _COL.clear()
    _MIX.clear()


def remap(L):
    r = MODE["remap"]
    if not r:
        return L
    return float(np.interp(L, [a for a, b in r], [b for a, b in r]))


_COL = {}


def col(L, dh=0.0, dc=0.0, raw=False):
    """这颗星球的颜色：只给明度，色相和彩度跟着明度走（暗 -> h0，亮 -> h1）。
    L 是夜景的明度，按时段 remap；raw=True（天空、远处褪色的目标）不映射，直接用。"""
    key = (round(float(L), 4), dh, dc, raw)
    if key not in _COL:
        if not raw:
            L = remap(L)
        t = float(np.clip((L - 0.07) / 0.45, 0, 1))
        t = t * t * (3 - 2 * t)
        h = PAL["h0"] + (PAL["h1"] - PAL["h0"]) * t + dh
        C = PAL["c0"] + (PAL["c1"] - PAL["c0"]) * t
        C *= min(1.0, 0.55 + 0.45 * L / 0.14)          # 很暗的地方彩度收一点，不发紫
        C *= 1.0 - 0.35 * float(np.clip((L - 0.6) / 0.3, 0, 1))   # 亮雪彩度收一点，不发粉（夜景最亮 0.6，不受影响）
        C = max(0.0, C + dc)
        _COL[key] = tuple(int(v) for v in from_lch(float(L), C, h % 360))
    return _COL[key]


def lramp(L0, L1, n, dh=0.0, dc=0.0):
    return [col(L0 + (L1 - L0) * i / max(1, n - 1), dh, dc) for i in range(n)]


def grass_ramp():
    """枯草：根部是雪地阴影的紫灰，往上过渡到很淡的赭色（彩度压低，免得像一簇小火苗）。"""
    return [col(0.17), tuple(int(v) for v in from_lch(0.24, 0.026, GRASS_H - 10)),
            tuple(int(v) for v in from_lch(0.31, 0.036, GRASS_H))]


_MIX = {}


def mix(c, d, t):
    key = (tuple(c), tuple(d), round(t, 4))
    if key not in _MIX:
        a, b = to_lab(c), to_lab(d)
        _MIX[key] = tuple(int(v) for v in oklab_to_srgb((a + (b - a) * t)[None])[0])
    return _MIX[key]


# 背景明度随高度：上面暗，往地平线（y≈176）亮起来，再往下沉进近岸的阴影（晨身后那一条）
BG = [(0, .11), (40, .12), (70, .135), (95, .155), (115, .18), (132, .21), (146, .245), (158, .28),
      (168, .31), (176, .33), (184, .30), (192, .255), (199, .205), (205, .17), (211, .15), (220, .14), (270, .13)]
BG_Y = np.array([b[0] for b in BG], float)
BG_L = np.array([b[1] for b in BG], float)
L_STEP = 0.016           # 背景每档明度


def bg_L(y):
    return np.interp(y, BG_Y, BG_L)


def glow(x, y):
    """天光（0..1）：地平线下面透上来的一圈，椭圆，中心 (GX, GY)。x 可以是数组。"""
    x = np.asarray(x, float)
    dx = (x - GX) / 150.0
    dy = (y - GY) / (34.0 if y < GY else 12.0)
    return np.exp(-(dx * dx + dy * dy) * 1.3)


def quant(L, y, xs, seed=0):
    """连续明度 -> 一档档（L_STEP），两档交界处留 2~3 行稀疏的 Bayer 过渡，不铺满。"""
    v = np.asarray(L, float) / L_STEP
    lo = np.floor(v)
    f = np.clip((v - lo - 0.5) * 3.0 + 0.5, 0, 1)
    return (lo + (BAYER[(y + seed) % 4, (xs + seed) % 4] < f)) * L_STEP


def band_col(y):
    """同一高度的背景色（不含天光）：远的层往这里褪。"""
    return col(round(float(bg_L(y)) / L_STEP) * L_STEP, raw=True)


# ---------------------------------------------------------------- 小工具

class Layer:
    """一层图：RGBA 数组，贴东西时左右绕回（无缝）。"""

    def __init__(self, w=W, h=H):
        self.a = np.zeros((h, w, 4), np.uint8)

    def paste(self, img, x, y, wrap=True):
        h, w = img.shape[:2]
        H_, W_ = self.a.shape[:2]
        xs = [x - W_, x, x + W_] if wrap else [x]
        for px in xs:
            x0, y0 = max(0, px), max(0, y)
            x1, y1 = min(W_, px + w), min(H_, y + h)
            if x0 >= x1 or y0 >= y1:
                continue
            src = img[y0 - y:y1 - y, x0 - px:x1 - px]
            m = src[..., 3] > 0
            self.a[y0:y1, x0:x1][m] = src[m]

    def put(self, x, y, c):
        if 0 <= y < self.a.shape[0]:
            self.a[y, x % self.a.shape[1]] = tuple(c) + (255,)

    def save(self, name):
        Image.fromarray(self.a).save(OUT / f"{name}.png")


def rgba(c):
    return tuple(c) + (255,)


def vnoise(h, w, cy, cx, rng, wrap_x=False):
    """平滑的值噪声（0..1），格子 cy×cx，双线性插值。wrap_x：左右无缝（w 要是 cx 的倍数）。"""
    gh, gw = h // cy + 2, w // cx + 2
    g = rng.random((gh, gw))
    if wrap_x:
        gw = w // cx
        g = rng.random((gh, gw))
        g = np.concatenate([g, g[:, :2]], 1)
    ys, xs = np.arange(h) / cy, np.arange(w) / cx
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = ys - y0, xs - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0] * (1 - fx) + g[y0][:, x0 + 1] * fx
    b = g[y0 + 1][:, x0] * (1 - fx) + g[y0 + 1][:, x0 + 1] * fx
    return a * (1 - fy[:, None]) + b * fy[:, None]


def blocky(h, w, rng, cell=2):
    """一格一格的噪声（0..1），格子 cell×cell：像素画雪面的小起伏用它，不用 1 像素的随机点。"""
    g = rng.random((h // cell + 2, w // cell + 2))
    big = np.repeat(np.repeat(g, cell, 0), cell, 1)
    oy, ox = rng.integers(0, cell, 2)
    return big[oy:oy + h, ox:ox + w]


def smooth1d(v, k, wrap=True):
    k = max(1, int(k))
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    if wrap:
        vv = np.r_[v[-k:], v, v[:k]]
        return np.convolve(vv, ker, "valid")
    return np.convolve(np.r_[[v[0]] * k, v, [v[-1]] * k], ker, "valid")


def blur(a, s):
    """可分离的高斯模糊（边上按最近值延伸）。"""
    r = max(1, int(3 * s))
    k = np.exp(-(np.arange(-r, r + 1) ** 2) / (2 * s * s))
    k /= k.sum()
    p = np.pad(a, r, mode="edge")
    p = np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 0, p)
    return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 1, p)


def components(mask, wrap=False):
    """8 连通区域标号（wrap = 左右绕回）。返回 (labels, n)，0 = 空。"""
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    n = 0
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]:
            continue
        n += 1
        lab[y0, x0] = n
        st = [(y0, x0)]
        while st:
            y, x = st.pop()
            for yy in (y - 1, y, y + 1):
                if not 0 <= yy < h:
                    continue
                for xx in (x - 1, x, x + 1):
                    if wrap:
                        xx %= w
                    elif not 0 <= xx < w:
                        continue
                    if mask[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = n
                        st.append((yy, xx))
    return lab, n


def keep_attached(img, tip_rows):
    """只留连着底边（树根）或最上面 tip_rows 行（树尖）的部分：悬在半空的碎枝、碎雪都扔掉。"""
    m = img[..., 3] > 0
    lab, n = components(m)
    if n <= 1:
        return img
    anchor = np.r_[lab[-1], lab[:tip_rows].ravel()]
    keep = set(anchor[anchor > 0].tolist())
    if not keep:
        return img
    img = img.copy()
    img[~np.isin(lab, list(keep)) & m] = 0
    return img


# ---------------------------------------------------------------- 压着雪的针叶树

def snow_tree(height, radius, seed, fol, snow, bark, detail=2, kind="spruce", load=1.0, lean=0,
              trunk_w=None, crown=0.9, ragged=0.1, droop=None, shade_low=0.0, low_front=True,
              vary=0.0, bend=0, dead=0.0):
    """一棵压着雪的云杉 / 冷杉，返回 RGBA，树根在图的底边正中。

    fol / snow / bark   针叶、积雪、树皮色阶（暗 -> 亮）
    detail   0 = 远处剪影（雪两档、针叶一档），1 = 中景，2 = 近景（雪面小起伏、层间投影、枝梢挂雪）
    kind     spruce 云杉：圆锥、枝梢往下垂；fir 冷杉：窄、枝平伸、尖顶细长；ghost 被雪整个裹住的「雪怪」树
    load     积雪厚度倍数
    shade_low 下半截再压暗多少档（大树的下层枝在自己的影子里：晨身后要暗）
    每层枝：上沿一层雪（顶上一行受光、右边亮、左边暗、贴着树干的地方被上一层盖着），雪下面露出一条暗的针叶，
    上一层枝在下一层的雪上投 1~2 像素的影。最后只留连着树根或树尖的像素。
    vary     0..1：每根枝各不一样（2026-12-02 第二轮，作者嫌近景大树「斑马纹」）。每根枝抽一种：
             压满雪（更厚、更往下坠）/ 普通 / 雪少（只剩一段）/ 几乎没雪（露出暗针叶、枝往上弹一点），
             枝长也各不一样，偶尔一团雪从压满雪的枝头垂下来。这些用另一条随机数，vary=0 时和以前逐像素一样。
    bend     树顶被雪压弯：最上面 28% 往一边歪 bend 像素（越往上歪得越多），弯的那截雪更厚
    dead     半枯：这个比例的枝只剩光秃秃的枯枝（1 像素树皮色，零星一点雪）
    """
    rng = np.random.default_rng(seed)
    rv = np.random.default_rng(seed + 99991)            # 第二轮加的变化走这条，不打乱原来的随机数
    if kind == "fir":
        droop = 0.25 if droop is None else droop
    elif kind == "ghost":
        droop = 0.35 if droop is None else droop
        load = max(load, 2.2)
    else:
        droop = 0.55 if droop is None else droop
    w = 2 * radius + 12
    h = height + 4
    cx = w // 2
    top = 3
    cb = top + int(height * crown)
    nf, ns, nb = len(fol), len(snow), len(bark)
    typ = np.zeros((h, w), np.int8)          # 0 空 / 1 针叶 / 2 雪 / 3 树干
    tone = np.zeros((h, w))
    tier = np.full((h, w), -1)
    lump = blocky(h, w, rng, 2 if detail >= 2 else 3)

    # 树干：右边受光
    tw = trunk_w or max(1, radius // 7)
    for y in range(top + height // 6, h):
        f = (y - top) / max(1, h - top)
        half = max(0.5, tw * (0.4 + 0.6 * f) / 2)
        flare = max(0.0, (y - (h - 5)) / 5) * tw * 0.5 if detail >= 1 else 0
        x0, x1 = int(round(cx - half - flare)), int(round(cx + half + flare))
        x1 = max(x0 + 1, x1)
        for x in range(x0, x1):
            u = (x - x0) / max(1, x1 - x0 - 1) if x1 - x0 > 1 else 0.6
            v = (nb - 1) * (0.15 + 0.6 * u)
            if tw >= 5 and 0 < x - x0 < x1 - x0 - 1 and ((x - x0) % 3 == 0) and (y // 7 + x) % 3:
                v -= 0.8                                 # 竖着的树皮缝，一节一节断开
            typ[y, x] = 3
            tone[y, x] = v

    spacing = float({2: 7, 1: 6, 0: 5}[detail])
    if detail >= 1:
        spacing = max(spacing, radius / (4.6 if detail >= 2 else 6.0))   # 大树的枝层也大：一层层雪架子读得清
    if kind == "fir":
        spacing *= 0.85
    nt = int(np.clip((cb - top) / spacing, 3, 44))
    gaps = rng.uniform(0.7, 1.3, nt)                    # 层距不等
    ys = top + 2 + (cb - top - 2) * (np.cumsum(gaps) - gaps[0]) / max(1e-6, gaps.sum() - gaps[0])
    ys = top + 2 + (ys - top - 2) * np.linspace(0.92, 1.0, nt) ** 0.0
    stag = rng.uniform(0.3, 0.55)                       # 左右两边的枝不在同一高度：左边低半层
    clump = vnoise(1, w + 8, 1, 4 if detail >= 2 else 3, rng)[0]
    # low_front：上层先画、下层盖在前面，每层枝顶上的雪都露出来（雪架子 + 下面一道暗的针叶）；
    # 反过来（上层盖住下层）雪顶会被上一层的针叶盖掉，只剩一条细线
    for k in (range(nt) if low_front else reversed(range(nt))):
        gap = (ys[k] - ys[k - 1]) if k else spacing
        for side in (1, -1):
            yk = ys[k] + rng.uniform(-0.8, 0.8) + (stag * gap if side < 0 and k else 0)
            if yk > cb + 1:
                continue
            frac = (yk - top) / max(1, cb - top)
            if kind == "fir":
                rk = radius * (0.12 + 0.88 * frac ** 0.75) * (0.85 + 0.15 * np.sin(frac * 9 + seed))
            elif kind == "ghost":
                rk = radius * (0.2 + 0.8 * frac ** 0.7)
            else:
                rk = radius * (0.08 + 0.92 * frac ** 0.92)
            th = max(2.5, gap * (rng.uniform(1.0, 1.2) if low_front else rng.uniform(1.3, 1.6)))
            r = max(1.5, rk * rng.uniform(0.8, 1.08))
            if ragged > 0:
                r = max(1.5, r * (1 - ragged * rng.random() ** 2))
                if 0 < k < nt - 1 and rng.random() < ragged * 0.3:
                    continue
            dr = droop * th * rng.uniform(0.7, 1.2) + r * 0.06
            y_att = yk - th
            tl = rng.uniform(0.7, 1.15) if rng.random() > 0.15 else rng.uniform(0.35, 0.55)   # 这一枝的雪量（偶尔被抖掉一半）
            ph, fq = rng.uniform(0, 6.28), rng.uniform(0.35, 0.6)
            ta, tb, hang, bare = 0.0, 1.0, False, False
            if vary > 0:
                roll = rv.random()
                if roll < 0.25:                          # 压满雪：厚、坠得更低，枝头可能垂下一团
                    tl, dm = rv.uniform(1.25, 1.7), rv.uniform(1.25, 1.6)
                    hang = detail >= 2 and rv.random() < 0.3
                elif roll < 0.62:                        # 普通
                    tl, dm = rv.uniform(0.75, 1.1), rv.uniform(0.8, 1.15)
                elif roll < 0.84:                        # 雪少：只剩一段
                    tl, dm = rv.uniform(0.3, 0.55), rv.uniform(0.7, 0.9)
                    ta = rv.uniform(0.0, 0.45)
                    tb = min(1.0, ta + rv.uniform(0.25, 0.55))
                else:                                    # 几乎没雪：露出暗针叶，枝往上弹
                    tl, dm = 0.0, rv.uniform(0.45, 0.7)
                if bend and frac < 0.3:
                    tl, dm = max(tl, 1.3), max(dm, 1.3)
                bare = dead > 0 and 0 < k < nt - 1 and frac > 0.25 and rv.random() < dead
                lm = rv.uniform(0.72, 1.2) if rv.random() > 0.1 else rv.uniform(0.4, 0.55)
                if lm < 0.6:
                    dm = min(dm, 0.9)                    # 短枝不往下坠（坠了就是一道竖的斜线）
                r = max(1.5, r * (1 + vary * (lm - 1)))
                dr = dr * (1 + vary * (dm - 1))
            if bare:                                     # 枯枝：从树干伸出去的一根细枝，往下耷拉，零星几格雪
                ln = int(r * rv.uniform(0.55, 0.85))
                sl = rv.uniform(0.25, 0.6)
                yy0 = yk - th * 0.6
                # 枯枝上的雪：只在够长的枝上、中段放一小截（2~3 格连着），不撒单个的点
                s0 = int(ln * rv.uniform(0.3, 0.5)) if ln >= 6 and rv.random() < 0.5 else -99
                s1 = s0 + int(rv.integers(2, 4))
                for ui in range(1, ln + 1):
                    x = int(round(cx + side * ui))
                    y = int(round(yy0 + ui * sl))
                    if 0 <= x < w and 0 <= y < h:
                        typ[y, x], tone[y, x], tier[y, x] = 3, 1.0 + 0.6 * (side > 0), k
                        if y > 0 and s0 <= ui < s1:
                            typ[y - 1, x], tone[y - 1, x], tier[y - 1, x] = 2, (ns - 1) * 0.45, k
                continue
            ri = int(r)
            for ui in range(ri + 1):
                t = ui / max(1.0, r)
                yt = y_att + (th * 0.8 + dr) * t ** 1.5
                yb = yk + dr * t ** 1.1
                if detail >= 1:
                    yb += 1.3 * max(0.0, np.sin(ui * fq + ph)) * (1 - 0.5 * t)
                x = int(round(cx + side * ui))
                if not 0 <= x < w:
                    continue
                # 雪：枝中段最厚，一团一团（clump），厚的那团顶上鼓起一格
                cl = clump[(x + 3 * k) % len(clump)]
                prof = np.sin(np.pi * min(1.0, t * 0.85 + 0.15)) ** 0.7
                sv = load * tl * (1.2 + 2.8 * prof) * (0.65 + 0.7 * cl) * (0.75 if kind == "fir" else 1.0)
                if t > 0.92:
                    sv = min(sv, 1.8)
                s = max(1, int(round(sv if detail >= 1 else max(1.0, sv * 0.7))))
                if vary > 0 and (tl < 0.05 or not ta <= t <= tb):
                    s = 0                                    # 这一段没雪：针叶直接露在上沿
                elif vary > 0 and s == 1 and t <= 0.85:
                    s = 2                                    # 1 像素厚的雪沿着陡枝走一长段会读成一根亮细线
                if vary > 0 and s > 0 and (th * 0.8 + dr) * 1.5 * t ** 0.5 / max(1.0, r) > 1.4:
                    s = 0                                    # 太陡的那段挂不住雪（滑掉了），露出针叶
                bump = 1 if (detail >= 1 and cl > 0.62 and 0.15 < t < 0.85) else 0
                y0 = int(round(yt)) - bump
                y1 = max(int(round(yb)), y0 + s)
                for y in range(max(0, y0), min(h, y1 + 1)):
                    rs = y - y0
                    if rs < s:
                        v = (ns - 1) * 0.55 + (0.7 if side > 0 else -0.8) * (0.4 + 0.6 * t)   # 右边亮、左边暗
                        if rs == 0:
                            v += 1.1                                         # 顶面一行
                        elif rs == 1:
                            v += 0.45
                        elif rs >= s - 1 and s >= 3:
                            v -= 0.9                                         # 雪团下沿往里收，暗一点
                        v -= 1.2 * (1 - t) ** 4                              # 贴着树干：被上一层盖着
                        v -= 0.25 * frac + shade_low * max(0.0, frac - 0.5) / 0.5
                        if detail >= 2:
                            v += (lump[y, x] - 0.5) * 0.5
                        typ[y, x], tone[y, x] = 2, v
                    else:
                        rel = (y - y0 - s) / max(1.0, y1 - y0 - s + 1)
                        v = (nf - 1) * (0.55 - 0.45 * rel) + side * 0.35 * t - 0.8 * (1 - t) ** 3
                        if s == 0 and rs == 0:
                            v += 0.9                                         # 没雪的枝：针叶上沿受光
                        v -= 0.5 * frac + shade_low * 0.5 * max(0.0, frac - 0.45) / 0.55
                        typ[y, x], tone[y, x] = 1, v
                    tier[y, x] = k
            if hang:
                # 一团雪从枝头垂下来：贴着枝梢下面，上宽下窄的一坨，右边受光、最下一行暗
                hx = int(round(cx + side * (r - 1)))
                hy = int(round(yk + dr)) + 1
                rows_w = [3, 3, 2, 2, 1][:int(rv.integers(3, 6))]
                for j, wd in enumerate(rows_w):
                    for i in range(wd):
                        x = hx - (wd // 2) + i
                        y = hy + j
                        if 0 <= x < w and 0 <= y < h:
                            v = (ns - 1) * 0.5 + (0.8 if i == wd - 1 else 0) - (0.9 if j == len(rows_w) - 1 else 0)
                            typ[y, x], tone[y, x], tier[y, x] = 2, v - 0.25 * frac, k
            # 枝梢挂着的一小团雪：比枝梢多出去一格，往下坠一格（没雪、或枝梢那段没雪的枝不挂）
            if detail >= 1 and not (vary > 0 and (tl < 0.05 or tb < 0.9 or frac < 0.18)):
                tx = int(round(cx + side * (r + 1)))
                ty = int(round(y_att + th * 0.8 + dr))
                if 0 <= tx < w and 0 <= ty < h - 1:
                    for yy in (ty, ty + 1) if (detail >= 2 and rng.random() < 0.55) else (ty,):
                        typ[yy, tx] = 2
                        tone[yy, tx] = (ns - 1) * 0.55 + side * 0.6 - 0.7 * frac + (0.6 if yy == ty else -0.4)
                        tier[yy, tx] = k
    if vary > 0 and dead == 0:
        # 枝往下坠得多了，贴着树干和下一层枝之间会漏出三角形的空，透出后面的雪（读成一根斜的亮线）：
        # 树冠里离树干 radius/4 以内的空洞填成最暗的针叶
        near = max(3, int(radius * 0.25))
        for y in range(top + 4, min(h, cb + 1)):
            for x in range(max(0, cx - near), min(w, cx + near + 1)):
                if typ[y, x] == 0:
                    side_px = typ[y, x + 1:min(w, cx + near + 6)] if x > cx else typ[y, max(0, cx - near - 5):x]
                    if (side_px > 0).any():
                        typ[y, x], tone[y, x], tier[y, x] = 1, 0.0, nt
    if vary > 0:
        # 树尖那一截：一根连续的细锥（越往下越宽），最上面几层枝太短，不补的话只剩一串零星的雪点
        for y in range(top, top + int(height * 0.14)):
            hw = 0.5 + (y - top) * 0.07
            for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
                if 0 <= x < w and typ[y, x] == 0:
                    typ[y, x], tone[y, x], tier[y, x] = 1, (nf - 1) * 0.3 + (0.6 if x > cx else 0), 0
    # 树尖：一根细梢，顶上一点雪
    for y in range(0, top + 4):
        typ[y, cx] = 2 if y < top else 1
        tone[y, cx] = (ns - 1) * 0.7 if y < top else (nf - 1) * 0.5
        tier[y, cx] = 0

    if detail >= 1:
        # 上一层枝在下一层的雪上投影：光从右上来，所以查正上方和右上方
        sh = np.zeros_like(tone)
        for dy, dx, amt in ((1, 0, 1.3), (2, 0, 0.8), (1, 1, 0.7)):
            up = np.full_like(tier, -1)
            up[dy:, :w - dx] = tier[:-dy, dx:]
            upt = np.zeros_like(typ)
            upt[dy:, :w - dx] = typ[:-dy, dx:]
            hit = (typ == 2) & (up >= 0) & (up < tier) & (upt == 1)
            sh[hit] = np.minimum(sh[hit], -amt)
        tone += sh

    img = np.zeros((h, w, 4), np.uint8)
    if detail == 0:
        # 远景：雪只要两档（右边受光 / 左边背光），针叶一档
        xs_ = np.arange(w)[None, :].repeat(h, 0)
        sidx = np.where((xs_ > cx) | (tone > (ns - 1) * 0.75), ns - 1, 0)
        img[typ == 2] = np.array([rgba(snow[i]) for i in sidx[typ == 2]], np.uint8).reshape(-1, 4)
        img[typ == 1] = rgba(fol[0])
        img[typ == 3] = rgba(bark[0])
    else:
        top_cap = ns - 1
        for t_, pal, cap in ((3, bark, nb - 1), (1, fol, nf - 1), (2, snow, top_cap)):
            m = typ == t_
            if m.any():
                idx = np.clip(np.round(tone[m]), 0, cap).astype(int)
                pa = np.array([rgba(c) for c in pal], np.uint8)
                img[m] = pa[idx]
    if bend:
        # 树顶被雪压弯：最上面一截逐行往一边错开，越往上错得越多（每行最多错 1 像素以内，枝不会断开）
        span = int(height * 0.28)
        pad = abs(int(bend)) + 1
        out = np.zeros((h, w + 2 * pad, 4), np.uint8)
        for y in range(h):
            f = max(0.0, (top + span - y) / span)
            dx = int(round(bend * f ** 2))
            out[y, pad + dx:pad + dx + w] = img[y]
        img = out
    if lean:
        pad = abs(int(lean)) + 1
        out = np.zeros((h, w + 2 * pad, 4), np.uint8)
        for y in range(h):
            dx = int(round(lean * (1 - y / (h - 1)) ** 1.3))
            out[y, pad + dx:pad + dx + w] = img[y]
        img = out
    return keep_attached(img, top + 1)


def sink(img, rows, target, max_t, steps=5):
    """图的最下面 rows 行，一档一档往 target 色混（越往下越多，最多 max_t）：
    大树的下层枝在自己的影子里，晨身后那一条才暗得下来。"""
    h = img.shape[0]
    out = img.copy()
    for y in range(max(0, h - rows), h):
        t = round(((y - (h - rows)) / rows) ** 1.3 * max_t * steps) / steps
        if t <= 0:
            continue
        m = out[y, :, 3] > 0
        cols, inv = np.unique(out[y, m, :3], axis=0, return_inverse=True)
        new = np.array([mix(tuple(int(v) for v in c), target, t) for c in cols], np.uint8)
        out[y, m, :3] = new[inv.ravel()]
    return out


def tree_pals(L_fol, L_snow, nf=4, ns=5, L_bark=None, span_f=0.1, span_s=0.18):
    fol = lramp(L_fol, L_fol + span_f, nf, dh=-6)
    snow = lramp(L_snow, L_snow + span_s, ns)
    lb = L_bark if L_bark is not None else L_fol + 0.01
    bark = lramp(lb, lb + 0.09, 4, dh=18, dc=0.004)          # 树皮往暖一点（邻近色）
    return fol, snow, bark


# ---------------------------------------------------------------- 石头、雪堆、枯草

LIGHT = np.array([0.55, -0.7, 0.45])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def relief(hf, mask, n, cuts=None, ambient=0.1):
    """高度场 -> 档位：光从右上偏前来，Lambert 按 cuts 分档（色块边是等亮线，顺着形体走）。"""
    hy, hx = np.gradient(hf)
    nrm = np.stack([-hx, -hy, np.ones_like(hf)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    lam = np.clip((nrm * LIGHT).sum(-1), 0, 1) + ambient
    if cuts is None:
        cuts = np.linspace(0.3, 1.0, n)[1:]
    idx = np.clip(np.searchsorted(np.asarray(cuts), lam), 0, n - 1)
    return np.where(mask, idx, -1), nrm


def snowy_rock(wd, ht, seed, stone, snow, cap=1.0):
    """一块盖着雪的大石头：被噪声啃过的圆顶（高度场打光，右上受光），顶上一层雪帽顺着形体往下搭，
    雪帽下沿不齐、在背光一侧薄；石头身上几道往下的裂缝（暗一档，右唇亮一档）。返回 RGBA，底边 = 埋进雪里那一行。"""
    rng = np.random.default_rng(seed)
    ih, iw = ht + 3, wd + 4
    yy, xx = np.mgrid[0:ih, 0:iw].astype(float)
    cx, cy = iw / 2 + rng.uniform(-1, 1), ih - 1
    ang = np.arctan2(yy - cy, xx - cx)
    edge = 1 + 0.09 * np.sin(ang * rng.integers(3, 6) + rng.uniform(0, 6)) + 0.05 * np.sin(ang * 9 + rng.uniform(0, 6))
    e = np.abs((xx - cx) / (wd / 2)) ** 2.2 + np.abs((yy - cy) / ht) ** 1.8
    m = e < edge
    hf = blur(m.astype(float), max(1.5, ht / 3)) * ht * 0.9 + vnoise(ih, iw, 3, 4, rng) * 1.6
    for _ in range(int(rng.integers(1, 3))):                # 一两道竖沟，把石头分成几个面
        x0 = rng.uniform(0.3, 0.75) * iw
        d = np.abs(xx - (x0 + (yy - cy) * rng.uniform(-0.3, 0.3)))
        hf -= 1.4 * np.exp(-d * d / 2.0)
    ns, nst = len(snow), len(stone)
    idx, nrm = relief(hf, m, nst, ambient=0.08)
    img = np.zeros((ih, iw, 4), np.uint8)
    pa = np.array([rgba(c) for c in stone], np.uint8)
    img[m] = pa[np.clip(idx[m], 0, nst - 1)]
    # 雪帽：每列从顶往下几格，厚度随朝上的程度（nrm[...,1] 越负越朝上）和受光
    top_y = np.where(m.any(0), m.argmax(0), -1)
    thick_n = vnoise(1, iw, 1, 3, rng)[0]
    for x in range(iw):
        y0 = top_y[x]
        if y0 < 0:
            continue
        up = -nrm[min(ih - 1, y0 + 1), x, 1]
        th = cap * (1.0 + 3.2 * max(0.0, up - 0.35)) * (0.7 + 0.6 * thick_n[x])
        th *= 1.0 if x > cx - wd * 0.2 else 0.75                 # 背光那边薄一点
        th = int(round(min(th, ht * 0.6)))
        for d in range(max(1, th)):
            y = y0 + d
            if y >= ih or not m[y, x]:
                break
            v = (ns - 1) * (0.55 + 0.35 * (x - cx) / (wd / 2)) + (0.8 if d == 0 else 0) - 0.5 * d / max(1, th)
            img[y, x] = rgba(snow[int(np.clip(round(v), 0, ns - 1))])
        # 雪帽下沿：底下那格石头压暗一档（雪帽投的影）
        y = y0 + max(1, th)
        if y < ih and m[y, x]:
            img[y, x] = rgba(stone[max(0, int(idx[y, x]) - 1)])
    # 裂缝：从雪帽下面往下爬一截
    for _ in range(int(rng.integers(1, 3))):
        x = int(rng.uniform(0.25, 0.8) * iw)
        if top_y[x] < 0:
            continue
        y = top_y[x] + 3
        for _k in range(int(rng.uniform(ht * 0.3, ht * 0.7))):
            if y >= ih - 1 or not m[y, x] or not m[y, min(iw - 1, x + 1)]:
                break
            if img[y, x, 0] in [c[0] for c in snow]:
                break
            img[y, x] = rgba(stone[0])
            if m[y, x + 1] and x + 1 < iw:
                img[y, x + 1] = rgba(stone[min(nst - 1, int(idx[y, x + 1]) + 1)])
            y += 1
            if rng.random() < 0.3:
                x += int(rng.choice([-1, 1]))
    return img


def grass_tuft(seed, n=None, hmax=12):
    """一丛露出雪面的枯草：6~10 根细茎（根部 2 像素、往上 1 像素），往两边弯、梢头往下耷拉；
    根部是暗的，往上才露出一点赭色，朝右（受光）的茎梢亮一档。返回 RGBA，底边 = 埋进雪里那一行。"""
    rng = np.random.default_rng(seed)
    pal = grass_ramp()
    w, h = 24, hmax + 3
    img = np.zeros((h, w, 4), np.uint8)
    n = n or int(rng.integers(6, 11))
    for i in range(n):
        x0 = w // 2 + int(round(rng.normal(0, 1.8)))
        hh = int(rng.uniform(hmax * 0.4, hmax))
        lean = rng.normal(0, 0.28) + (i - n / 2) * 0.07
        px, py, dx = float(x0), float(h - 1), lean
        for k in range(int(hh * 1.2)):
            t = k / (hh * 1.2)
            dx = float(np.clip(dx + 0.05 * np.sign(lean) * t, -0.6, 0.6))   # 梢头往外耷拉一点，不躺平
            px += dx
            py -= max(0.15, 1 - abs(dx) * 0.8)
            x, y = int(round(px)), int(round(py))
            if not (0 <= x < w and 0 <= y < h):
                break
            c = pal[0] if t < 0.35 else (pal[2] if (dx > 0.1 and t > 0.6) else pal[1])
            img[y, x] = rgba(c)
            if t < 0.2 and 0 <= x + 1 < w:
                img[y, x + 1] = rgba(pal[0])
    return keep_attached(img, 0)


def drift_profile(xs, x0, wd, ht):
    """雪堆的上沿：左边缓、右边陡一点的鼓包（风从左边来），返回每列高出地面多少。"""
    u = (xs - x0) / wd
    v = np.where((u > -1) & (u < 1), np.where(u < 0, (1 - u * u) ** 1.2, (1 - u * u) ** 0.7), 0.0)
    return ht * np.clip(v, 0, None)


# ---------------------------------------------------------------- 各层

def ground_y(x):
    """主层地面（雪面最上面一行），左右无缝。和 scripts/snowfield_test.gd 的 ground_y 一样（改一个就要改另一个）。"""
    x = np.asarray(x, float) % W
    g = GROUND + 1.8 * np.sin(2 * np.pi * x * 2 / W + 0.7) + 1.2 * np.sin(2 * np.pi * x * 5 / W + 2.1)
    return g + CREEK_D * creek_k(x)


CREEK_X0, CREEK_X1, CREEK_D = 606, 680, 4.0     # 冻住的小溪（主层 x 范围、比两边低几像素）


def creek_k(x):
    """小溪那段往下凹的程度 0..1，两头各 14 像素缓坡。"""
    x = np.asarray(x, float) % W
    a = np.clip((x - CREEK_X0) / 14, 0, 1)
    b = np.clip((CREEK_X1 - x) / 14, 0, 1)
    k = np.minimum(a, b)
    return k * k * (3 - 2 * k)


def sky():
    """天：从上到下按 BG 一档档亮起来，地平线上一团天光（glow）。几颗很暗的星，两三条被天光照亮下沿的薄云。"""
    lay = Layer(SW, H)
    xs = np.arange(SW)
    rng = np.random.default_rng(101)
    # 薄云：拉长的椭圆叠成的一条条层云
    cloud = np.zeros((H, SW), bool)
    for cx_, cy_, ln, th in ((120, 92, 150, 5), (300, 70, 190, 4), (420, 104, 120, 4), (30, 60, 90, 3), (250, 118, 110, 3)):
        for _ in range(9):
            ex = cx_ + rng.normal(0, ln * 0.25)
            ey = cy_ + rng.normal(0, th * 0.4)
            rx, ry = ln * rng.uniform(0.18, 0.32), th * rng.uniform(0.5, 1.0)
            yy, xx = np.ogrid[0:H, 0:SW]
            cloud |= ((xx - ex) / rx) ** 2 + ((yy - ey) / ry) ** 2 < 1
    below = np.zeros_like(cloud)
    below[:-1] = cloud[1:]
    rim = cloud & ~np.r_[cloud[1:], np.zeros((1, SW), bool)]          # 云的下沿
    for y in range(H):
        L = bg_L(y) + MODE["glow"] * glow(xs, y)
        Lc = np.where(cloud[y], L - 0.022 + np.where(rim[y], 0.03 + 0.05 * glow(xs, y + 6), 0), L)
        q = quant(Lc, y, xs)
        for x in range(SW):
            lay.a[y, x] = rgba(col(round(q[x], 4), raw=True))
    # 星：只在上半截、云外面，很暗（不抢主角）
    for _ in range(70 if MODE["stars"] else 0):
        x, y = int(rng.integers(0, SW)), int(rng.uniform(2, 95) ** 1.0)
        if cloud[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any():
            continue
        L = bg_L(y) + rng.uniform(0.07, 0.16) * (1 - y / 120)
        lay.a[y, x] = rgba(col(round(L, 3), dh=-30, raw=True))
    return lay


def fade(lay, t_of_y, steps=6):
    """把每个像素往同一高度的背景色里推 t(y)。t 只取 1/steps 的整数倍，像素仍然全不透明。"""
    a = lay.a
    for y in range(a.shape[0]):
        t = round(min(1.0, max(0.0, t_of_y(y))) * steps) / steps
        if t <= 0:
            continue
        m = a[y, :, 3] > 0
        if not m.any():
            continue
        tgt = band_col(y)
        cols, inv = np.unique(a[y, m, :3], axis=0, return_inverse=True)
        new = np.array([mix(tuple(int(v) for v in c), tgt, t) for c in cols], np.uint8)
        a[y, m, :3] = new[inv.ravel()]


def mountains():
    """最远一层：一排雪山，前后叠着（高的在后、矮的在前，前面那座的坡线压在后面那座上，山谷是斜的不是竖的）。
    每座山从山顶往下一条弯弯曲曲的主脊：右边朝光（亮，顶上两行最亮），左边背光（暗）；背光坡上几条斜着下来的支脊，
    支脊右侧一窄条半亮；几道顺着坡向斜下来的岩沟（受光面上少、背光面上多）。山脚化进地平线的天光里。"""
    lay = Layer()
    rng = np.random.default_rng(201)
    xs = np.arange(W)
    peaks = []
    x = 0.0
    while x < W - 40:
        hgt = rng.uniform(42, 84) if rng.random() < 0.6 else rng.uniform(22, 40)
        wid = hgt * rng.uniform(1.4, 2.0)
        peaks.append((x, hgt, wid))
        x += rng.uniform(0.7, 1.1) * wid
    base = 190
    jag = 3.0 * vnoise(1, W, 1, 8, rng, wrap_x=True)[0] + 1.5 * vnoise(1, W, 1, 3, rng, wrap_x=True)[0]
    lit = lramp(0.40, 0.50, 3)
    mid = lramp(0.34, 0.34, 1)
    shd = lramp(0.26, 0.30, 2)
    rock = lramp(0.20, 0.23, 2)
    # 山脚：一道矮的连绵雪坡，先铺满
    foot = np.round(base - 22 - jag * 1.5).astype(int)
    for x in range(W):
        for y in range(foot[x], H):
            lay.a[y, x] = rgba(shd[1] if y - foot[x] < 2 else shd[0])
    for px, hgt, wid in sorted(peaks, key=lambda p: -p[1]):     # 高的先画（在后面）
        dx = ((xs - px + W / 2) % W) - W / 2
        z = hgt - np.abs(dx) * hgt / wid * (1.0 + 0.15 * np.sign(dx)) + jag * np.minimum(1, np.abs(dx) / wid)
        bumps = vnoise(1, W, 1, 12, rng, wrap_x=True)[0] - 0.5        # 坡上起伏的小肩、小峰，不是一条直线
        z = z + 0.16 * hgt * bumps * np.minimum(1, np.abs(dx) / wid * 2.5)
        top = np.round(base - 16 - z).astype(int)
        cols = np.nonzero(top < foot + 2)[0]
        ytop = int(base - 16 - hgt)
        face = np.zeros((H, W))
        rx = float(px)
        ridge = {}
        for y in range(ytop, H):
            ridge[y] = rx
            rx += rng.normal(0.18, 0.55)
        for x in cols:
            for y in range(max(0, top[x]), H):
                rdx = ((x - ridge.get(y, px) + W / 2) % W) - W / 2
                face[y, x] = 1.0 if rdx >= 0 else 0.0
        for _ in range(int(rng.integers(2, 5))):              # 支脊
            sx = px - rng.uniform(0.2, 0.85) * wid
            sxi = int(round(sx)) % W
            if top[sxi] >= foot[sxi]:
                continue
            yy, xx = float(top[sxi]), float(sx)
            wband = rng.uniform(2, 5)
            for _k in range(int(rng.uniform(14, 40))):
                yy += 1
                xx += rng.uniform(0.3, 0.9)
                for d in range(int(round(wband))):
                    xi = int(round(xx + d)) % W
                    if int(yy) < H and yy >= top[xi] + 1 and face[int(yy), xi] < 1:
                        face[int(yy), xi] = 0.6
                wband = max(1.0, wband - 0.08)
        for x in cols:
            for y in range(max(0, top[x]), H):
                d = y - top[x]
                f = face[y, x]
                if f >= 1:
                    c = lit[2] if d < 2 else (lit[1] if d < 12 else lit[0])
                elif f > 0:
                    c = mid[0]
                else:
                    c = shd[1] if d < 2 else shd[0]
                lay.a[y, x] = rgba(c)
        for _ in range(int(rng.integers(3, 7))):              # 岩沟
            side = 1 if rng.random() < 0.4 else -1
            x0 = px + side * rng.uniform(0.1, 0.7) * wid
            xi = int(round(x0)) % W
            if top[xi] >= foot[xi]:
                continue
            yy, xx = float(top[xi] + rng.integers(3, 9)), float(x0)
            slope = side * rng.uniform(0.35, 0.8)
            ln = int(rng.uniform(8, 24))
            for k in range(ln):
                wd = 1 if (k < 2 or k > ln - 3) else 2
                xq = int(round(xx)) % W
                for d in range(wd):
                    yq = int(yy) + d
                    if yq < H and top[xq] + 2 < yq:
                        lay.a[yq, xq] = rgba(rock[1] if face[yq, xq] >= 1 else rock[0])
                yy += 1
                xx += slope + rng.normal(0, 0.25)
    fade(lay, lambda y: 0.35 + 0.65 * np.clip((y - 150) / 34, 0, 1), steps=6)
    return lay


def build_far():
    """缓坡：一道道雪坡，坡上密密的小云杉剪影（两档：右边一条雪边 + 身体），坡顶几块空地。"""
    lay = Layer()
    rng = np.random.default_rng(301)
    xs = np.arange(W)
    prof = 170 - 10 * vnoise(1, W, 1, 120, rng, wrap_x=True)[0] - 5 * vnoise(1, W, 1, 40, rng, wrap_x=True)[0]
    prof = np.round(smooth1d(prof, 3)).astype(int)
    hill = lramp(0.27, 0.33, 3)
    for x in range(W):
        for y in range(prof[x], H):
            d = y - prof[x]
            lay.a[y, x] = rgba(hill[2] if d < 2 else (hill[1] if d < 6 else hill[0]))
    fol, snow, bark = tree_pals(0.14, 0.24, nf=2, ns=2, span_f=0.02, span_s=0.06)
    dens = vnoise(1, W, 1, 60, rng, wrap_x=True)[0]
    trees = []
    for x in range(0, W, 3):
        if dens[x] < 0.42 or rng.random() < 0.35:
            continue
        hh = int(rng.uniform(7, 18) * (0.6 + 0.6 * dens[x]))
        trees.append((x + int(rng.integers(0, 3)), hh))
    for x, hh in sorted(trees, key=lambda t: -t[1]):
        img = snow_tree(hh, max(2, int(hh * 0.28)), 3000 + x, fol, snow, bark, detail=0,
                        kind="fir" if rng.random() < 0.4 else "spruce")
        gy = prof[x % W] + int(rng.integers(2, 6))
        lay.paste(img, x - img.shape[1] // 2, gy - img.shape[0])
    fade(lay, lambda y: 0.42 + 0.4 * np.clip((y - 165) / 20, 0, 1), steps=6)
    return lay


def build_midfar():
    """对岸一线雪松 + 结冰的湖。树根在 SHORE；湖面 SHORE..LAKE_END：远处映着地平线的天光（亮），往近处暗；
    冰面上几片长长的积雪、两三道连续的冰裂（暗线 + 下面一道亮唇）；对岸的树在冰上有一截压扁的暗倒影。"""
    lay = Layer()
    rng = np.random.default_rng(401)
    fol, snow, bark = tree_pals(0.12, 0.28, nf=3, ns=3, span_f=0.04, span_s=0.12)
    # 湖面
    xs = np.arange(W)
    gx_layer = GX + 240 * SCROLL["midfar"]                      # 镜头在 240 时天光落在湖上的位置
    for y in range(SHORE, H):
        u = (y - SHORE) / (LAKE_END - SHORE)
        L = 0.40 - 0.17 * u ** 0.8
        dxg = ((xs - gx_layer + W / 2) % W) - W / 2
        L = L + 0.08 * np.exp(-(dxg / 120) ** 2) * (1 - u) ** 1.5
        q = quant(L, y, xs, seed=1)
        for x in range(W):
            lay.a[y, x] = rgba(col(round(q[x], 4)))
    # 冰面上的积雪：长条透镜，顶上一行亮
    for _ in range(14):
        cx_, cy_ = rng.uniform(0, W), rng.uniform(SHORE + 3, LAKE_END - 2)
        ln = rng.uniform(30, 110) * (0.6 + 0.6 * (cy_ - SHORE) / (LAKE_END - SHORE))
        th = 1 + int(rng.integers(0, 2))
        for x in range(int(cx_ - ln / 2), int(cx_ + ln / 2)):
            u = (x - cx_) / (ln / 2)
            t_ = th * max(0.0, 1 - u * u) ** 0.5
            for d in range(int(round(t_)) + 1):
                y = int(cy_) - d
                Lb = float(bg_L(y))
                L = 0.40 - 0.17 * ((y - SHORE) / (LAKE_END - SHORE)) ** 0.8 + (0.04 if d == int(round(t_)) else 0.02)
                lay.put(x, y, col(round(L / L_STEP) * L_STEP))
    # 冰裂：连续的线，从左往右轻轻起伏，偶尔分一个小叉
    for _ in range(3):
        y = rng.uniform(SHORE + 6, LAKE_END - 3)
        x0 = rng.uniform(0, W)
        ln = int(rng.uniform(80, 200))
        yy = y
        for k in range(ln):
            x = int(x0 + k)
            if rng.random() < 0.12:
                yy += rng.choice([-1, 1]) * 0.6
            yi = int(round(yy))
            base = 0.40 - 0.17 * ((yi - SHORE) / (LAKE_END - SHORE)) ** 0.8
            lay.put(x, yi, col(round((base - 0.05) / L_STEP) * L_STEP))
            lay.put(x, yi + 1, col(round((base + 0.02) / L_STEP) * L_STEP))
    # 对岸的树：一排，高矮差很多，成丛
    n_cl = 9
    centers = rng.uniform(0, W, n_cl)
    trees = []
    for i in range(70):
        c = centers[rng.integers(0, n_cl)]
        x = (c + rng.normal(0, 40)) % W
        hh = rng.uniform(14, 40) * rng.uniform(0.7, 1.25)
        trees.append((x, hh))
    refl = Layer()
    for x, hh in sorted(trees, key=lambda t: -t[1]):
        kind = "fir" if rng.random() < 0.35 else "spruce"
        img = snow_tree(int(hh), max(3, int(hh * rng.uniform(0.24, 0.32))), 4000 + int(x * 7), fol, snow, bark,
                        detail=1 if hh > 26 else 0, kind=kind, load=0.8)
        gy = SHORE + int(rng.integers(-1, 2))
        lay.paste(img, int(x) - img.shape[1] // 2, gy - img.shape[0])
        # 倒影：上下翻、压到 0.45 高，颜色先放一个标记，后面统一换成冰面暗一档
        fl = img[::-1]
        hh2 = max(2, int(fl.shape[0] * 0.45))
        idx = (np.arange(hh2) / 0.45).astype(int)
        refl.paste(fl[np.clip(idx, 0, fl.shape[0] - 1)], int(x) - img.shape[1] // 2, gy + 1)
    rm = refl.a[..., 3] > 0
    for y, x in zip(*np.nonzero(rm)):
        if SHORE < y < LAKE_END:
            u = (y - SHORE) / (LAKE_END - SHORE)
            base = 0.40 - 0.17 * u ** 0.8
            lay.a[y, x] = rgba(col(round((base - 0.035) / L_STEP) * L_STEP))
    # 岸线：一条连续的雪边（对岸地面），树根压在上面
    for x in range(W):
        lay.put(x, SHORE, col(0.30))
        lay.put(x, SHORE - 1, col(0.27))
    fade(lay, lambda y: 0.3 if y < SHORE else 0.0, steps=6)
    return lay


def snow_bank(lay, top_fn, L_top, L_body, L_deep, rng, depth=24, ripples=6):
    """一片雪坡的正面：最上一两行受光（能读出「地面」），往下一档档沉进阴影；中间几道被风吹出来的长条雪纹
    （上沿亮一档、下面一行暗一档，连续，两头收细）。top_fn(x) = 每列上沿。"""
    xs = np.arange(W)
    top = np.round(top_fn(xs)).astype(int)
    n = blocky(H, W, rng, 3)
    for x in range(W):
        for y in range(max(0, top[x]), H):
            d = y - top[x]
            if d == 0:
                L = L_top
            elif d == 1:
                L = L_top - 0.03
            else:
                f = min(1.0, (d - 2) / depth)
                L = L_body + (L_deep - L_body) * f ** 0.8
            lay.a[y, x] = rgba(col(round(L / 0.012) * 0.012))
    for _ in range(ripples):
        cx_ = rng.uniform(0, W)
        ln = rng.uniform(40, 140)
        dd = rng.uniform(4, depth * 0.9)
        for x in range(int(cx_ - ln / 2), int(cx_ + ln / 2)):
            u = (x - cx_) / (ln / 2)
            if abs(u) > 0.95 and rng.random() < 0.5:
                continue
            xx = x % W
            y = top[xx] + int(round(dd + 1.5 * np.sin(x / 17)))
            if y + 1 >= H:
                continue
            f = min(1.0, (y - top[xx] - 2) / depth)
            L = L_body + (L_deep - L_body) * max(0, f) ** 0.8
            lay.put(xx, y, col(round((L + 0.035) / 0.012) * 0.012))
            lay.put(xx, y + 1, col(round((L - 0.02) / 0.012) * 0.012))


def build_mid():
    """近岸：一丛丛压着雪的云杉、冷杉，中间留几段空（看得见湖）；树根在 NEAR 那道雪坡上，坡面在阴影里（晨身后暗）。"""
    lay = Layer()
    rng = np.random.default_rng(501)
    near = lambda x: NEAR + 2.0 * np.sin(2 * np.pi * np.asarray(x) * 3 / W + 1.0) + 1.0 * np.sin(2 * np.pi * np.asarray(x) * 7 / W)
    fol, snow, bark = tree_pals(0.10, 0.3, nf=4, ns=5, span_f=0.06, span_s=0.16)
    # 树丛：(中心, 散开, 棵数, 高度范围)，中间留空
    groups = ((60, 50, 6, (60, 120)), (300, 30, 3, (70, 130)), (520, 60, 7, (50, 140)), (800, 40, 4, (60, 110)))
    trees = []
    for gx, spread, n, (h0, h1) in groups:
        for i in range(n):
            x = gx + rng.normal(0, spread * 0.6)
            hh = rng.uniform(h0, h1)
            trees.append((x, hh))
    for i, (x, hh) in enumerate(sorted(trees, key=lambda t: -t[1])):
        r = rng.random()
        kind = "ghost" if r < 0.12 else ("fir" if r < 0.45 else "spruce")
        rad = int(hh * (0.2 if kind == "fir" else rng.uniform(0.24, 0.32)))
        img = snow_tree(int(hh), rad, 5000 + i, fol, snow, bark, detail=2, kind=kind,
                        lean=int(round(rng.normal(0, 2))) if rng.random() < 0.3 else 0,
                        ragged=rng.uniform(0.05, 0.3), shade_low=1.5)
        gy = int(round(near(x % W))) + 3
        lay.paste(img, int(x) - img.shape[1] // 2, gy - img.shape[0])
    snow_bank(lay, near, *MODE["bank"], rng, depth=22, ripples=5)
    # 雪坡上一两块露头的石头
    stone = lramp(0.10, 0.2, 4, dh=8)
    sn = lramp(0.2, 0.3, 4)
    for x, wd, ht, sd in ((190, 16, 7, 1), (690, 22, 9, 2)):
        img = snowy_rock(wd, ht, 5500 + sd, stone, sn)
        lay.paste(img, x - img.shape[1] // 2, int(round(near(x))) + 3 - img.shape[0])
    fade(lay, lambda y: 0.1 + 0.25 * np.clip((y - 185) / 25, 0, 1), steps=8)
    return lay


def main_layer():
    """晨走的那层：雪面上沿一条受光的雪线（能读出地面），往下是风吹出来的雪纹、慢慢沉进阴影；
    几棵大云杉（树冠伸出画面上沿，下层枝在自己的影子里，晨身后不亮），树根围着一圈小雪堆；
    盖雪的石头、倒木、冻住的小溪、几丛枯草；东西往左下投一小片影子（光从右上）。
    x 160~400 之间、460~600 之间是两段什么都没有的空路。"""
    lay = Layer()
    rng = np.random.default_rng(601)
    # 积雪最亮一档 0.52（第二轮从 0.60 压下来：离晨白发 0.90 远一点）
    fol, snow, bark = tree_pals(0.08, 0.34, nf=5, ns=6, span_f=0.1, span_s=0.18, L_bark=0.1)
    stone = lramp(0.09, 0.24, 5, dh=8)
    sn = lramp(0.27, 0.42, 5)
    # 大树：(x, 高, 半径, 种类, seed)。两棵挨着、一棵孤的冷杉、一大一小一丛，中间留空
    # 第二轮：树和树拉开——高胖的、半枯稀疏的、顶被压弯的窄冷杉、压满雪的大胖云杉、矮胖的小树、细高的冷杉
    bigs = ((96, 300, 58, "spruce", 1, {}),
            (148, 230, 34, "spruce", 2, dict(dead=0.45, ragged=0.45, load=0.9)),
            (430, 205, 27, "fir", 3, dict(bend=-12)),
            (760, 300, 68, "spruce", 4, dict(load=1.8)),
            (704, 110, 34, "spruce", 5, {}),
            (826, 165, 17, "fir", 6, {}))
    rocks = ((262, 24, 11, 1), (279, 11, 6, 2), (640 - 70, 16, 7, 3), (895, 32, 14, 4))
    logx = (330, 64)
    # 投影：[(左, 右, 深)]，光从右上，影子在东西的左下
    shadows = [(x - rad * 0.5 - 14, x + 2, 0.07) for x, hh, rad, kind, sd, _ in bigs]
    shadows += [(x - wd / 2 - ht * 0.6, x + wd * 0.25, 0.06) for x, wd, ht, sd in rocks]
    shadows += [(logx[0] - 6, logx[0] + logx[1] - 4, 0.05)]
    _ground(lay, rng, shadows)
    for x, hh, rad, kind, sd, ex in bigs:
        kw = dict(ragged=0.12, load=1.5)
        kw.update(ex)
        img = snow_tree(hh, rad, 6000 + sd, fol, snow, bark, detail=2, kind=kind,
                        trunk_w=max(3, rad // 6), shade_low=1.0, vary=1.0, **kw)
        img = sink(img, 56, col(0.12), 0.75)
        gy = int(round(ground_y(x))) + 3
        lay.paste(img, x - img.shape[1] // 2, gy - img.shape[0])
        _mound(lay, x, max(6, rad // 3), 3 if rad > 30 else 2, sn)
    for x, wd, ht, sd in rocks:
        img = snowy_rock(wd, ht, 6500 + sd, stone, sn, cap=1.3)
        lay.paste(img, x - img.shape[1] // 2, int(round(ground_y(x))) + 3 - img.shape[0])
    lay.paste(fallen_log(logx[1], 9, 7, bark, sn), logx[0], int(round(ground_y(logx[0] + 30))) + 2 - 13)
    for x, sd, hm in ((248, 1, 13), (305, 2, 10), (556, 3, 14), (690, 4, 11), (876, 5, 13), (30, 6, 10), (918, 7, 9)):
        img = grass_tuft(6800 + sd, hmax=hm)
        lay.paste(img, x - img.shape[1] // 2, int(round(ground_y(x))) + 1 - img.shape[0])
    return lay


def _mound(lay, x, hw, ht, sn):
    """树根周围的一小圈雪堆：左缓右陡，右边受光；最上一行亮一档。"""
    xs = np.arange(x - hw * 2, x + hw * 2 + 1)
    prof = drift_profile(xs.astype(float), x, hw * 1.6, ht)
    for xx, pv in zip(xs, prof):
        if pv < 0.5:
            continue
        g = int(round(float(ground_y(xx % W))))
        top = g - int(round(pv))
        for y in range(top, g + 1):
            L = 0.44 if y == top and xx >= x - hw * 0.3 else (0.38 if y == top else 0.36)
            lay.put(xx, y, col(round(L / 0.012) * 0.012))


def _ground(lay, rng, shadows=()):
    """主层雪面 + 冻住的小溪。shadows = [(左, 右, 深)]：雪面最上几行在这段里压暗（东西的投影）。"""
    xs = np.arange(W)
    gy = np.round(ground_y(xs)).astype(int)
    lump = blocky(H, W, rng, 3)
    sh = np.zeros(W)
    for x0, x1, k in shadows:
        for x in range(int(np.floor(x0)), int(np.ceil(x1)) + 1):
            edge = min(x - x0, x1 - x) / 3.0                     # 两头各 3 像素淡出（两档）
            sh[x % W] = max(sh[x % W], k * (1.0 if edge >= 1 else 0.5))
    ice_x0, ice_x1 = CREEK_X0 + 10, CREEK_X1 - 10
    for x in range(W):
        ck = float(creek_k(x))
        ice = ice_x0 <= x <= ice_x1
        for y in range(gy[x], H):
            d = y - gy[x]
            if ice and d < 5:
                # 冰面：上沿一行亮（映着天光），往下暗；冰下 3、4 行是透出来的暗水
                L = (0.40, 0.28, 0.22, 0.15, 0.17)[d]
            elif d == 0:
                L = 0.46 + (0.024 if lump[y, x] > 0.75 else 0) - (0.04 if 0 < ck < 1 and x > (CREEK_X0 + CREEK_X1) / 2 else 0)
            elif d == 1:
                L = 0.42
            elif d < 4:
                L = 0.38
            else:
                f = min(1.0, (d - 4) / 34)
                L = 0.34 - 0.12 * f ** 0.8
            if d < 4 and not ice:
                L -= sh[x] * (1.0 if d < 3 else 0.5)
            lay.a[y, x] = rgba(col(round(L / 0.012) * 0.012))
    # 风吹的雪纹：雪面下几道长条，上沿亮一档、下沿暗一档
    for i in range(10):
        cx_ = rng.uniform(0, W)
        if CREEK_X0 - 40 < cx_ < CREEK_X1 + 40:
            continue
        ln = rng.uniform(50, 160)
        dd = rng.uniform(6, 30)
        for x in range(int(cx_ - ln / 2), int(cx_ + ln / 2)):
            xx = x % W
            if creek_k(xx) > 0:
                continue
            y = gy[xx] + int(round(dd + 1.2 * np.sin(x / 21 + i)))
            if y + 1 >= H:
                continue
            f = min(1.0, (y - gy[xx] - 4) / 34)
            L = 0.34 - 0.12 * max(0.0, f) ** 0.8
            lay.put(xx, y, col(round((L + 0.03) / 0.012) * 0.012))
            lay.put(xx, y + 1, col(round((L - 0.025) / 0.012) * 0.012))
    # 小溪朝镜头流过来：从路面往下，雪坡正面上一条蜿蜒的冰带一直通到底边。
    # 左岸朝右（朝光）亮一格，右岸朝左暗一格；冰面暗，中间偏右一道连续的竖反光（映着天光，往下变暗变细），
    # 两处被冰上的薄雪盖住断开（自然断开，不等距）。
    cxm = (CREEK_X0 + CREEK_X1) / 2
    for y in range(int(gy[int(cxm)]) + 3, H):
        u = (y - GROUND) / (H - GROUND)
        c = cxm + 5 * np.sin((y - GROUND) / 9.0) + 3 * u
        hw = 21 + 5 * u
        xl, xr = int(round(c - hw)), int(round(c + hw))
        for x in range(xl, xr + 1):
            d = y - gy[x % W]
            if d < 5:
                continue
            L = 0.2 - 0.04 * u
            lay.put(x, y, col(round(L / 0.012) * 0.012))
        lay.put(xl - 1, y, col(0.44 - 0.08 * u))            # 左岸：朝光的雪檐
        lay.put(xl, y, col(0.3 - 0.05 * u))
        lay.put(xr + 1, y, col(0.26 - 0.04 * u))            # 右岸：背光
        hx = int(round(c + 6))
        patch = {236: (-2, 3), 237: (-4, 4), 238: (-3, 5), 239: (-1, 2), 252: (-3, 2), 253: (-5, 4), 254: (-2, 3)}
        if y in patch:                                      # 冰上的两片薄雪：不规则的小透镜，顶上一行亮
            p0, p1 = patch[y]
            for x in range(hx + p0, hx + p1 + 1):
                lay.put(x, y, col(0.36 if y in (236, 252) else 0.3))
        else:
            lay.put(hx, y, col(round((0.36 - 0.12 * u) / 0.012) * 0.012))
            if u < 0.5:
                lay.put(hx + 1, y, col(round((0.3 - 0.1 * u) / 0.012) * 0.012))
    # 冰面上的东西：一道连续的冰裂（暗线，右唇亮），两片薄雪
    yy = 1.0
    for x in range(ice_x0 + 6, ice_x1 - 4):
        if rng.random() < 0.18:
            yy = float(np.clip(yy + rng.choice([-1, 1]), 1, 2))
        y = gy[x] + int(yy)
        lay.put(x, y, col(0.2))
    for x0, ln in ((ice_x0 + 2, 7), (ice_x1 - 12, 10)):
        for x in range(x0, x0 + ln):
            lay.put(x, gy[x], col(0.42 if 0 < x - x0 < ln - 1 else 0.37))
    # 岸边：雪坡往冰面收的那一截，背光的右岸（朝左）压暗一档
    for x in range(ice_x1 + 1, CREEK_X1 + 2):
        y = gy[x]
        lay.put(x, y, col(0.36))


def fallen_log(length, thick, seed, bark, snow):
    """倒在雪里的一截树干：横的圆柱（顶上受光），背上一条积雪，左端断面。"""
    rng = np.random.default_rng(seed)
    w, h = length + 4, thick + 6
    img = np.zeros((h, w, 4), np.uint8)
    nb, ns = len(bark), len(snow)
    for x in range(2, length):
        sag = int(round(0.8 * np.sin(np.pi * x / length)))
        for y in range(thick):
            u = y / (thick - 1)
            v = (nb - 1) * (0.9 - 0.8 * u)
            if x % 9 == 0 and 0.25 < u < 0.75:
                v -= 0.8
            img[y + 4 + sag, x + 1] = rgba(bark[int(np.clip(round(v), 0, nb - 1))])
        th = 2 + int(rng.random() < 0.4) + int(0.3 < x / length < 0.7)
        for d in range(th):
            v = (ns - 1) * 0.6 + (0.8 if d == 0 else 0) + 0.6 * (x / length - 0.5) - 0.4 * d
            img[4 + sag - th + d + 1, x + 1] = rgba(snow[int(np.clip(round(v), 0, ns - 1))])
    cy, r = 4 + thick / 2, thick / 2
    for y in range(h):
        for x in range(0, 5):
            dx, dy = (x - 2.5) / 2.2, (y - cy) / r
            if dx * dx + dy * dy <= 1:
                img[y, x] = rgba(bark[-1] if (int(np.hypot(dx, dy) * 3) % 2 == 0) else bark[-2])
    return img


def front_layer():
    """前景：近黑的剪影。一棵从底边长到画面外的大云杉（整棵，树根埋在底边下面，不切树冠，免得切出一条平底），
    底边几团雪堆和枯草剪影。雪只比剪影亮一档多一点。整层大部分是空的：只在镜头经过时框一下画面。"""
    lay = Layer()
    rng = np.random.default_rng(701)
    f0, f1, s0, s1, b0, b1 = MODE["front"]
    fol = lramp(f0, f1, 2, dh=-6)
    snow = lramp(s0, s1, 3)
    bark = lramp(b0, b1, 2, dh=18)
    img = snow_tree(340, 46, 7000, fol, snow, bark, detail=1, kind="spruce", trunk_w=7, crown=0.9, load=1.2)
    lay.paste(img, 40 - img.shape[1] // 2, H + 12 - img.shape[0])
    xs = np.arange(W)
    for cx_, wd, ht in ((120, 70, 14), (470, 110, 20), (760, 60, 11)):
        prof = drift_profile(xs, cx_, wd, ht)
        for x in np.nonzero(prof > 0)[0]:
            y0 = int(round(H - prof[x]))
            for y in range(y0, H):
                d = y - y0
                body = col(MODE["drift"]) if MODE.get("drift") else fol[0]     # 夜里是剪影；亮的两档是背光的雪
                c = snow[2] if d == 0 and x > cx_ - wd * 0.3 else (snow[1] if d < 2 else (snow[0] if d < 4 else body))
                lay.put(x, y, c)
    for x, sd in ((150, 1), (500, 2), (530, 3), (780, 4)):
        g = grass_tuft(7500 + sd, n=5, hmax=16)
        m = g[..., 3] > 0
        g[m] = rgba(fol[1])
        lay.paste(g, x - g.shape[1] // 2, H + 1 - g.shape[0] - int(drift_profile(np.array([x]), *(
            (120, 70, 14) if x < 300 else ((470, 110, 20) if x < 650 else (760, 60, 11))))[0]))
    return lay


# ---------------------------------------------------------------- 合成、检查

def build():
    OUT.mkdir(parents=True, exist_ok=True)
    return {
        "sky": sky(),
        "ridge": mountains(),
        "far": build_far(),
        "midfar": build_midfar(),
        "mid": build_mid(),
        "main": main_layer(),
        "front": front_layer(),
    }


def chen_frame(i=8):
    a = np.array(Image.open(CHEN).convert("RGBA"))
    return a[:, 68 * i:68 * (i + 1)]


def compose(layers, cam_x, chen_x=None, chen_frame_i=8, snow=False, upto=None):
    """按 Godot 里的视差比例合成一张 480×270（镜头左边缘在 cam_x）。chen_x：晨的脚在主层的 x。"""
    out = np.zeros((H, SW, 4), np.uint8)
    for k in SCROLL:
        a = layers[k].a
        if a.shape[1] == SW:
            src = a
        else:
            off = int(round(cam_x * SCROLL[k])) % a.shape[1]
            src = np.roll(a, -off, axis=1)[:, :SW]
        if k == "front" and chen_x is not None:
            f = chen_frame(chen_frame_i)
            sx = int(chen_x - cam_x) - 28
            sy = int(round(float(ground_y(chen_x)))) + 1 - 57
            for yy in range(f.shape[0]):
                for xx in range(f.shape[1]):
                    if f[yy, xx, 3] > 0 and 0 <= sx + xx < SW and 0 <= sy + yy < H:
                        out[sy + yy, sx + xx] = f[yy, xx]
        m = src[..., 3] > 0
        out[m] = src[m]
        if upto == k:
            break
    return out


def add_snow(img, cam_x, t=3.0):
    """预览用：按 scripts/snowfield_test.gd 的办法画一帧飘雪（后面一层 1 像素、前面一层 2 像素，硬边）。
    后面那层要画在主层后面，这里简化成整张图上叠：只在预览里，不进图层。"""
    rng = np.random.default_rng(2026)
    out = img.copy()
    for n, size, (v0, v1), k, L in ((70, 1, (9, 16), 0.8, MODE["flake"][0]), (24, 2, (20, 32), 1.3, MODE["flake"][1])):
        c = rgba(col(L, raw=True))
        for _ in range(n):
            x0, y0, v, ph = rng.uniform(0, 500), rng.uniform(0, 280), rng.uniform(v0, v1), rng.uniform(0, 6.28)
            sway = 3 * np.sin(t * 0.7 + ph) + 1.5 * np.sin(t * 1.9 + ph * 2)
            sx = int(round((x0 - 5 * t + sway - cam_x * k) % 500 - 10))
            sy = int(round((y0 + v * t) % 280 - 5))
            out[max(0, sy):max(0, sy + size), max(0, sx):max(0, sx + size)] = c
    return out


def layer_stack(layers, cam_x):
    """从天一层层往上叠的对照图（每加一层一张，竖着排）。"""
    rows = [compose(layers, cam_x, upto=k)[..., :3] for k in SCROLL]
    return np.concatenate(rows, 0)


def check_alpha(layers):
    for k, v in layers.items():
        u = set(np.unique(v.a[..., 3]).tolist())
        assert u <= {0, 255}, (k, u)
        assert v.a.shape[:2] == ((H, SW) if k == "sky" else (H, W)), (k, v.a.shape)


def check_floating(layers, verbose=True):
    """自检：每层（除了天）的不透明像素做 8 连通（左右绕回），每一块都必须连到底边（或伸出画面上沿）：
    这几层的东西都是长在地上（雪坡、湖面、地面一直铺到底边），不连着的就是悬在半空的碎枝、碎雪。"""
    bad = {}
    for k, lay in layers.items():
        if k == "sky":
            continue
        lab, n = components(lay.a[..., 3] > 0, wrap=True)
        ok = set(np.unique(lab[-1]).tolist()) - {0}
        ok |= set(np.unique(lab[0]).tolist()) - {0}      # 伸出画面上沿的树：在画面外连着
        out = []
        for i in range(1, n + 1):
            if i in ok:
                continue
            ys, xs = np.nonzero(lab == i)
            out.append((len(ys), int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())))
        bad[k] = out
        if verbose:
            print(f"  {k:7s} 连通区域 {n:4d}，悬空 {len(out)}", out[:6])
    return bad


def measure(layers):
    """量明暗：晨身后那一条（地面往上 25 像素）的明度、背景最亮处，镜头每 40 像素量一次（不画晨）。"""
    from oscarkit.palette import srgb_to_oklab
    band, top = [], []
    for cam in range(0, 960, 40):
        img = compose(layers, cam)[..., :3].astype(float)
        L = srgb_to_oklab(img.reshape(-1, 3)).reshape(H, SW, 3)[..., 0]
        for sx in range(150, 330, 6):          # 晨大概站的那一段屏幕
            gx = cam + sx
            g = int(round(float(ground_y(gx))))
            band.append(L[g - 25:g, sx])
        top.append(L[:g - 1].max())
    band = np.concatenate(band)
    print(f"  晨身后（地面往上 25 像素）明度：中位 {np.median(band):.3f}，95% {np.percentile(band, 95):.3f}，最大 {band.max():.3f}")
    print(f"  画面里最亮的地方（地面以上）：{max(top):.3f}（晨白发约 0.90、斗篷 0.45 / C 0.11）")


def save_x(arr, path, s=2):
    Image.fromarray(arr).resize((arr.shape[1] * s, arr.shape[0] * s), Image.NEAREST).save(path)


def thumbs():
    """选色时的三张缩略稿（极夜构图）。存到 _preview/ 根目录，不是哪一档的预览。"""
    set_mode("night")
    PREV = ROOT / "art" / "snowfield" / "_preview"
    PREV.mkdir(parents=True, exist_ok=True)
    for name in PALS:
        set_pal(name)
        ls = build()
        img = compose(ls, 240, chen_x=240 + 204)
        Image.fromarray(img).save(PREV / f"thumb_{name}.png")
        print("thumb", name)
    set_pal("lilac")


set_mode("day")          # 模块默认就是白天档（import 进来直接 build() 也写到 art/snowfield/）


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pal", default="lilac", choices=list(PALS))
    ap.add_argument("--thumbs", action="store_true")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--time", default="day", choices=list(MODES), help="时段：day 阴天白天（默认）/ night 极夜 / dusk 暮光")
    args = ap.parse_args()
    if args.thumbs:
        thumbs()
        sys.exit()
    set_pal(args.pal)
    set_mode(args.time)
    print("时段：", MODE["name"], "->", OUT)
    ls = build()
    check_alpha(ls)
    print("悬空自检：")
    floating = check_floating(ls)
    measure(ls)
    for k, v in ls.items():
        v.save(k)
    if args.preview:
        PREV.mkdir(parents=True, exist_ok=True)
        for cx in (0, 300, 640):            # 三个镜头位置；晨站在屏幕 x=204（和 Godot 开场一样）
            save_x(add_snow(compose(ls, cx, chen_x=cx + 204), cx), PREV / f"cam_{cx}.png")
        save_x(layer_stack(ls, 300), PREV / "layers.png", s=1)
        # 晨的大小对照：屏幕 x 160~330、y 140~250 放大 4 倍
        save_x(compose(ls, 300, chen_x=504)[140:250, 160:330], PREV / "chen_size_x4.png", s=4)
    print("ok", {k: v.a.shape[1] for k, v in ls.items()})
    n_bad = sum(len(v) for v in floating.values())
    if n_bad:
        sys.exit(f"有 {n_bad} 块悬空的像素，见上面的列表")
