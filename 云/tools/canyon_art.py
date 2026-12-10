"""锈红峡谷（Steam 版新星球小样）。以后改峡谷图只改这一个文件。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/canyon_art.py                  # 两档都出预览；PRESET 那档写进 art/canyon/
    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/canyon_art.py --preset bright  # 把「很亮」那档写进 art/canyon/

输出 art/canyon/*.png（1 倍），预览在 art/canyon/_preview/<档>/（有 .gdignore，Godot 不导入）。
层结构照森林（tools/forest_art.py）：sky 480×270 钉在屏幕上；其余每层 960×270、左右无缝，Godot 里 Parallax2D 横向重复。
主层地面约 GROUND=228，ground_y(x) 和 scripts/canyon_test.gd 里的公式一样（改一边要改另一边）。

第三轮（2026-12-02，主会话转来作者的意见）：
- 「为啥都这么黑啊」：「主角亮、背景暗」是森林关的规矩，新星球不用。时段改成太阳刚落、天还亮着（mid，中亮），
  或者傍晚低角度的斜阳（bright，很亮、接近白天）。天要有明显的亮度，岩石的中间调提起来，受光面亮到暖赭、沙色；
  暗部是带紫的暖褐，不是黑泥。前两轮的夜景（ember）存在 art/canyon/_preview/ember/（图层、预览、当时的脚本）。
- 「和河流篇太像」：上一轮照着 tools/river_art.py 的石柱做（随机游走的边 + 平涂硬切面），撞了。这一轮峡谷有自己的岩石语言：
  * 沉积岩层是主角：每一层图先生成一套横贯整层的岩层（Strata），锈红 / 赭 / 奶沙 / 暗紫褐交替，层厚不一；
    同一层图里所有的山都用同一套层，所以隔开的几座山层线对得上（真的峡谷就是这样）。
  * 软硬：奶沙、赭的砂岩硬，锈红、暗紫褐的泥岩软。硬层鼓出来、软层被风掏进去，轮廓是光滑的波浪；平顶山的软层是斜坡、硬层是崖，
    所以侧面自然是一级级台阶；最上面是平的、边缘破碎；山脚是碎石坡。
  * 光影：不是切面，是一张圆润的高度场（形状模糊一下 + 岩层的凸凹 + 风蚀凹槽）按光算明暗，分 5 档，每层用自己那一族的 5 档色。
    风蚀凹槽是横着的弧形浅坑：坑顶背光、坑底朝上受光。厚的砂岩层里有几道斜的交错层理。
  * 孤峰细、少放，帽岩就是最上面那层硬的岩层（带着自己的颜色和层线）。
- 晨怎么从亮背景里分出来（晨斗篷实测 L .39~.55、C ≈.10、h 18~37，白发 L ≈.9）：
  背景越近地面越往一层偏冷的淡紫灰沙尘里褪（空气透视），晨身后那一条比斗篷亮、色相偏紫：她是一个暖的、偏暗的剪影；
  白发在偏暖的沙尘前面靠冷的色相和轮廓分开。check_chen_band 量这一条的亮度和色相。
只画正侧面、平面，没有透视。层次感靠加东西，不靠调色；留几段空路。所有随机都固定 seed。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "/Users/jiamulin/Desktop/程序programs/AI Oscar")
from oscarkit.measure import srgb_to_oklab  # noqa: E402
from oscarkit.palette import oklab_to_srgb  # noqa: E402

W, H = 960, 270          # 每层的宽高；屏幕 480×270
GROUND = 228             # 主层地面的平均高度
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "art" / "canyon"
PREVIEW = OUT / "_preview"
CHEN_SHEET = ROOT / "art" / "characters" / "chen" / "chen_oscar.png"

# 层名 -> 跟镜头的比例。Godot 场景里的 scroll_scale 照这个填
SCROLL = {"sky": 0.0, "ridge": 0.06, "distant": 0.11, "far": 0.18, "midfar": 0.38, "mid": 0.62, "main": 1.0,
          "front": 1.4}


# ================================================================ 颜色

def lch(L, C, h):
    """OKLCh -> sRGB 元组。"""
    r = np.radians(h)
    return tuple(int(v) for v in oklab_to_srgb(np.array([[L, C * np.cos(r), C * np.sin(r)]]))[0])


def lab_of(rgb):
    return srgb_to_oklab(np.asarray(rgb, np.uint8).reshape(-1, 3)).reshape(np.shape(rgb)[:-1] + (3,))


def lch_of(rgb):
    lab = lab_of(rgb)
    return lab[..., 0], np.hypot(lab[..., 1], lab[..., 2]), np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360


def mixc(c, d, t):
    a, b = lab_of(np.array(c, np.uint8)), lab_of(np.array(d, np.uint8))
    return tuple(int(v) for v in oklab_to_srgb((a + (b - a) * t)[None])[0])


def _hmix(h0, h1, t):
    return (h0 + ((h1 - h0 + 180) % 360 - 180) * t) % 360


def sramp(L0, L1, h, C, shadow_h, n=5):
    """一族岩石的 n 档色（暗 -> 亮）：亮的那头是这族本来的色相，越暗越往影子的紫色偏（暗部不发黑、不发泥），色度也收一点。"""
    out = []
    for t in np.linspace(0, 1, n):
        out.append(lch(L0 + (L1 - L0) * t, C * (0.72 + 0.28 * t), _hmix(shadow_h, h, 0.3 + 0.7 * t)))
    return out


FAMS = ("rust", "ochre", "cream", "plum")       # 岩层的四族颜色
HARD_P = {"rust": 0.3, "ochre": 0.65, "cream": 0.85, "plum": 0.2}      # 这族是硬层（崖、鼓出来）的概率
THICK = {"rust": (4, 16), "ochre": (3, 13), "cream": (2, 8), "plum": (4, 13)}
WEIGHT = {"rust": 0.36, "ochre": 0.28, "cream": 0.17, "plum": 0.19}

# 两档亮度。sky = [(y, L, C, h)] 从上到下；sun = 左边地平线的太阳光晕 (屏幕 x, y, 加多少亮, 色相)；
# fam = 每族 (暗 L, 亮 L, 色相, 色度)；shadow_h = 影子偏向的色相；light = 光的方向 (x 右, y 下, z 朝观众)；
# ambient / gain / cuts = 高度场明暗 -> 5 档；cast = 有没有投影（低角度的太阳才有）；
# haze = 远处褪向的颜色（随高度见 Pal.bg）；dust = 贴地的沙尘（晨身后往这里推）。
PRESETS = {
    "mid": {     # 中亮：太阳刚落到左边的山后面，天还亮着（淡紫 -> 桃色的地平线），没有直射光，天光从左上方漫下来
        "title": "中亮 · 太阳刚落",
        "sky": [(0, .540, .048, 296), (70, .600, .050, 314), (120, .640, .056, 338), (160, .715, .062, 14),
                (186, .775, .066, 44), (206, .800, .060, 58), (270, .780, .055, 58)],
        "sun": (-30, 196, .05, 60),
        "fam": {"rust": (.36, .62, 38, .095), "ochre": (.45, .73, 62, .085), "cream": (.52, .79, 74, .045),
                "plum": (.28, .48, 355, .045)},
        "shadow_h": 318,
        "light": (-0.55, -0.62, 0.56), "ambient": 0.22, "gain": 0.85, "cuts": (0.36, 0.5, 0.64, 0.79),
        "cast": False,
        "haze": (.74, .040, 350), "dust": (.70, .036, 335),
        "sand": (.50, .74, 60, .070), "soil": (.33, .50, 40, .060), "mud": (.58, .76, 66, .030),
        "twig": (.27, .40, 10, .035), "sage": (.42, .52, 140, .040), "front": (.33, .46, 350, .045),
    },
    "bright": {  # 很亮：傍晚低角度的斜阳从左边打过来（接近白天），受光面亮到沙色，有清楚的投影
        "title": "很亮 · 低角度斜阳",
        "sky": [(0, .700, .040, 288), (80, .760, .042, 314), (140, .820, .046, 345), (180, .865, .052, 38),
                (206, .885, .050, 62), (270, .875, .045, 62)],
        "sun": (-10, 176, .045, 70),
        "fam": {"rust": (.45, .71, 40, .100), "ochre": (.55, .83, 64, .090), "cream": (.60, .87, 74, .045),
                "plum": (.37, .57, 355, .045)},
        "shadow_h": 322,
        "light": (-0.86, -0.34, 0.42), "ambient": 0.16, "gain": 0.95, "cuts": (0.3, 0.46, 0.62, 0.8),
        "cast": True,
        "haze": (.84, .036, 14), "dust": (.79, .034, 338),
        "sand": (.62, .85, 64, .070), "soil": (.43, .60, 44, .060), "mud": (.70, .86, 70, .028),
        "twig": (.34, .48, 12, .035), "sage": (.52, .62, 140, .040), "front": (.42, .56, 350, .045),
    },
}
PRESET = "bright"    # 默认写进 art/canyon/ 的那一档：作者 12-02 挑了「很亮」；mid 和夜景 ember 只留在 _preview 存档


class Pal:
    """一档亮度展开成具体的色阶。"""

    def __init__(self, key):
        p = PRESETS[key]
        self.key = key
        self.p = p
        sh = p["shadow_h"]
        self.fam = {k: sramp(*p["fam"][k], sh) for k in FAMS}
        self.ramps = np.array([self.fam[k] for k in FAMS], np.uint8)      # (4 族, 5 档, 3)
        self.sand = sramp(*p["sand"], sh)
        self.soil = sramp(*p["soil"], sh)
        self.mud = sramp(*p["mud"], sh, n=4)
        self.twig = sramp(*p["twig"], sh, n=4)
        self.sage = sramp(*p["sage"], sh, n=3)
        self.front = sramp(*p["front"], sh, n=4)
        self.haze = lch(*p["haze"])
        self.dust = lch(*p["dust"])
        lv = np.array(p["light"], float)
        self.light = lv / np.linalg.norm(lv)

    def sky_at(self, y):
        """第 y 行天的基色（不含太阳光晕），OKLCh 线性插。"""
        st = self.p["sky"]
        for (ya, La, Ca, ha), (yb, Lb, Cb, hb) in zip(st, st[1:]):
            if ya <= y <= yb:
                t = (y - ya) / max(1, yb - ya)
                return La + (Lb - La) * t, Ca + (Cb - Ca) * t, _hmix(ha, hb, t)
        return st[-1][1:]

    def bg(self, y):
        """「同一高度的背景色」：远层往它褪。地平线附近往淡紫灰的霾走。"""
        c = lch(*self.sky_at(min(y, 200)))
        if y > 150:
            c = mixc(c, self.haze, min(1.0, (y - 150) / 50) * 0.7)
        return c


# ================================================================ 噪声 / 小工具

def vnoise2(h, w, sy, sx, rng, wrap=False):
    """值噪声（双线性 + smoothstep），sy / sx 是竖向 / 横向的格子大小。wrap = 横向周期为 w（无缝层用）。"""
    gh = int(h / sy) + 3
    gw = max(1, int(round(w / sx))) if wrap else int(w / sx) + 3
    g = rng.random((gh, gw + (1 if wrap else 0)))
    if wrap:
        g[:, -1] = g[:, 0]
        sx = w / gw
    ys = np.arange(h) / sy
    xs = np.arange(w) / sx
    y0 = ys.astype(int)
    x0 = xs.astype(int)
    fy = (ys - y0)[:, None]
    fx = (xs - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]
    b = g[y0][:, x0 + 1]
    c = g[y0 + 1][:, x0]
    d = g[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def vnoise(h, w, s, rng, wrap=False):
    return vnoise2(h, w, s, s, rng, wrap)


def smooth1d(n, rng, period, amp=1.0):
    """周期为 n 的平滑噪声（几条正弦叠起来），左右无缝。"""
    xs = np.arange(n)
    v = np.zeros(n)
    for k in range(1, 6):
        f = max(1, int(round(n / period * k)))
        v += rng.uniform(0.3, 1.0) / k * np.sin(2 * np.pi * f * xs / n + rng.uniform(0, 6.28))
    return v / np.abs(v).max() * amp


def gsmooth(v, sigma):
    """一维高斯平滑（两头按边缘值延伸）。"""
    if sigma <= 0:
        return np.asarray(v, float)
    r = int(3 * sigma) + 1
    k = np.exp(-(np.arange(-r, r + 1) / sigma) ** 2 / 2)
    k /= k.sum()
    return np.convolve(np.pad(np.asarray(v, float), r, mode="edge"), k, mode="valid")


def blur(a, sigma):
    """可分离的高斯模糊（没有 scipy），边外当 0。"""
    r = int(3 * sigma) + 1
    k = np.exp(-(np.arange(-r, r + 1) / sigma) ** 2 / 2)
    k /= k.sum()
    p = np.pad(a.astype(float), r)
    p = np.apply_along_axis(lambda v: np.convolve(v, k, mode="same"), 0, p)
    p = np.apply_along_axis(lambda v: np.convolve(v, k, mode="same"), 1, p)
    return p[r:-r, r:-r]


def edges(m, kmax=6):
    """每个像素离轮廓的距离（0..kmax-1，更远 = 9）：右、左、上、下。"""
    h, w = m.shape
    out = {}
    for name, (dy, dx) in {"r": (0, 1), "l": (0, -1), "t": (-1, 0), "b": (1, 0)}.items():
        d = np.full((h, w), 9, np.int16)
        cur = m.copy()
        for k in range(1, min(kmax, min(h, w) - 1) + 1):
            sh = np.zeros_like(m)
            ys = slice(max(0, -dy * k), h - max(0, dy * k))
            yd = slice(max(0, dy * k), h - max(0, -dy * k))
            xs = slice(max(0, -dx * k), w - max(0, dx * k))
            xd = slice(max(0, dx * k), w - max(0, -dx * k))
            sh[ys, xs] = m[yd, xd]
            edge = cur & ~sh
            d[edge & (d == 9)] = k - 1
            cur = cur & sh
        out[name] = d
    return out


def _limit(arr, step=2.0):
    """相邻两行的边界最多差 step 像素（不出直角台阶）：上下各扫一遍往回收。step 可以每行一个数。"""
    a = np.array(arr, float)
    st = np.broadcast_to(np.asarray(step, float), a.shape)
    for i in range(1, len(a)):
        a[i] = np.clip(a[i], a[i - 1] - st[i], a[i - 1] + st[i])
    for i in range(len(a) - 2, -1, -1):
        a[i] = np.clip(a[i], a[i + 1] - st[i + 1], a[i + 1] + st[i + 1])
    return a


def _fill(xl, xr, iw):
    X = np.arange(iw)[None, :]
    return (X >= np.round(xl)[:, None]) & (X <= np.round(xr)[:, None])


def _grounded(m):
    """只留和底边连着的像素（8 连通）：崩角、啃缺口以后剩下的孤点、飘着的碎块都扔掉。"""
    reach = np.zeros_like(m)
    reach[-1] = m[-1]
    while True:
        g = reach.copy()
        g[1:] |= reach[:-1]
        g[:-1] |= reach[1:]
        g[:, 1:] |= g[:, :-1].copy()
        g[:, :-1] |= g[:, 1:].copy()
        g &= m
        if (g == reach).all():
            return reach
        reach = g


# ================================================================ 岩层

class Strata:
    """一层图共用的一套沉积岩层。真的峡谷不是彩虹条：是几大段「地层组」（一组十几到四十行，同一族颜色，
    是崖还是坡由这组的软硬定），组里面是一层层细层（2~8 行），细层之间只差一档明暗（toff = 0 或 -1）；
    组和组之间偶尔夹一条薄的奶沙标志层：它的厚度沿 x 胀缩（0~5 像素，有的地方尖灭断开），上沿多一层短的起伏，
    颜色只比相邻的赭亮一档（作者 12-02：「又直又亮、宽度一样」像画上去的线）。层线随 x 轻轻起伏（左右无缝）。
    hard_at = 这些行所在的那一组强制是硬的赭色帽岩（平顶山的顶：软层当顶会被削成一顶尖帽子）。
    bnd[k, x] = 第 k 个细层在第 x 列的上沿；fam[k] / hard[k] / toff[k] = 这层的族、软硬、明暗偏移。"""

    def __init__(self, seed, top=0, bottom=H, scale=1.0, wobble=1.2, fams=None, hard_at=()):
        rng = np.random.default_rng(seed)
        ys, fam, hard, toff = [], [], [], []
        y = top - int(rng.integers(0, 10))
        prev = None
        pool = fams or ("rust", "ochre", "plum")
        while y < bottom + 4:
            names = [f for f in pool if f != prev]
            p = np.array([WEIGHT[f] for f in names])
            f = names[int(rng.choice(len(names), p=p / p.sum()))]
            T = int(rng.integers(14, 40) * scale)
            hd = rng.random() < HARD_P[f] + (0.25 if f == "ochre" else 0)
            if any(y - 2 <= c < y + T for c in hard_at):        # 平顶山顶那一行：必须是硬的帽岩（赭）
                f, hd = "ochre", True
            yy = y
            while yy < y + T:                                   # 组里的细层
                t = max(2, int(rng.integers(2, 9) * scale))
                ys.append(yy)
                fam.append(FAMS.index(f))
                hard.append(hd)
                toff.append(-1 if rng.random() < 0.3 else 0)
                yy += t
            y = yy
            prev = f
            if fams is None and rng.random() < 0.45:              # 奶沙标志层
                t = max(2, int(rng.integers(2, 5) * scale))
                ys.append(y)
                fam.append(FAMS.index("cream"))
                hard.append(True)
                toff.append(-1)                                   # 奶沙层整体压一档（不读成发亮的细线）
                y += t
                prev = "cream"
        b = np.array([yy + smooth1d(W, rng, 300, wobble) for yy in ys])
        cream = np.array(fam) == FAMS.index("cream")
        rc = np.random.default_rng(seed + 7919)       # 奶沙层的起伏 / 胀缩单独用一个随机源：不打乱上面岩层的抽签（作者选定的那版层序不变）
        for k in range(1, len(b)):
            if cream[k]:
                # 奶沙层的上沿：多一层短波长的起伏（跟着山体轻轻弯），不是一条尺子线
                b[k] = b[k] + smooth1d(W, rc, rc.uniform(50, 90), rc.uniform(1.0, 2.0))
            if cream[k - 1]:
                # 奶沙层的厚度沿 x 胀缩：0~5 像素，噪声低的地方变成 0 = 这条层断掉（尖灭）
                t0 = b[k] - b[k - 1]
                nz = vnoise(1, W, rc.uniform(50, 110), rc, wrap=True)[0]
                thick = np.where(nz < 0.2, 0.0, t0 * (0.35 + 1.4 * (nz - 0.2)))
                b[k] = b[k - 1] + np.clip(np.round(thick), 0, 5)
            else:
                b[k] = np.maximum(b[k], b[k - 1] + 2)                # 其他层不交叉：每层至少 2 行
        self.bnd = b
        self.fam = np.array(fam)
        self.hard = np.array(hard)
        self.toff = np.array(toff)

    def grid(self, x0, y0, w, h):
        """这一块（层坐标里左上角 x0, y0、宽 w 高 h）每个像素属于第几层。"""
        xs = (x0 + np.arange(w)) % W
        Y = (y0 + np.arange(h))[:, None, None]
        b = self.bnd[:, xs].T[None, :, :]          # (1, w, 层数)
        return np.clip((Y >= b).sum(-1) - 1, 0, len(self.fam) - 1)

    def hardness(self, xc, y0, h, sigma=1.4):
        """第 xc 列、从 y0 往下 h 行的软硬（硬 +1、软 -1），平滑过：轮廓、凸凹都用它，过渡是光滑的曲线。"""
        idx = self.grid(xc, y0, 1, h)[:, 0]
        return gsmooth(np.where(self.hard[idx], 1.0, -1.0), sigma)


# ================================================================ 形状（都返回 bool 掩码，底边 = 落地的那一行）

def mesa(w, h, seed, hd, cap=0.55, talus=0.3):
    """平顶山：顶是平的、边缘破碎：几处 V / U 形的缺口（深 1~6），两个顶角多半各塌掉一块（往下 5~14 行，剩下一级更低的台），
    不是尺子画的直角（作者 12-02：「上半截还是直角方块」）；
    侧面跟着岩层走：软层是往外摊的斜坡、硬层是崖，所以是一级级台阶；硬层再往外鼓 1~2 像素、软层往里凹（光滑的波浪），
    崖上还有几处光滑的凹进 / 凸出（左右各走各的）；最下面是碎石堆成的、越往下越平的坡，鼓着几块落石。
    hd = 每行的软硬（Strata.hardness）。挂在崖边快掉下来的石块在 render(loose=…) 里画。"""
    rng = np.random.default_rng(seed)
    iw = w + 12
    cx = iw / 2 + rng.uniform(-0.04, 0.04) * w
    top_hw, bot_hw = w * cap / 2, w / 2 - 1
    tal_n = max(4, int(h * talus))
    cl_n = h - tal_n
    sides = []
    for sgn in (-1, 1):
        soft_rate = rng.uniform(0.3, 0.7)
        inc = np.where(hd[:cl_n] < 0, soft_rate * (-hd[:cl_n]), 0.04)
        room = (bot_hw - top_hw) * 0.45
        if inc.sum() > room:
            inc *= room / inc.sum()
        hw_c = top_hw + np.cumsum(inc) - inc[0]
        ft = (np.arange(tal_n) + 1) / tal_n
        ti = 0.35 + 2.6 * ft ** 2.2
        hw_t = hw_c[-1] + np.cumsum(ti) / ti.sum() * (bot_hw - hw_c[-1])
        hw = np.r_[hw_c, hw_t]
        hw += 1.4 * hd * np.r_[np.ones(cl_n), np.linspace(1, 0, tal_n)]       # 硬层鼓、软层凹
        hw += gsmooth(rng.normal(0, 1, h), 3.0) * np.r_[np.full(cl_n, 1.0), np.full(tal_n, 1.6)]
        for _ in range(int(rng.integers(2, 6))):                              # 崖上光滑的凹进（多）/ 凸出（少）
            yb = rng.uniform(2, max(3, cl_n - 4))
            amp = rng.uniform(-4.0, -1.5) if rng.random() < 0.7 else rng.uniform(1.0, 2.5)
            hw += amp * np.exp(-((np.arange(h) - yb) / rng.uniform(2, 6)) ** 2) * (np.arange(h) < cl_n)
        for _ in range(int(rng.integers(1, 4))):                              # 坡上鼓着的落石
            yb = int(cl_n + rng.uniform(0.15, 0.85) * tal_n)
            hw += rng.uniform(1.5, 3.5) * np.exp(-((np.arange(h) - yb) / rng.uniform(2, 4)) ** 2)
        step = np.r_[np.full(cl_n, 2.0), 2.0 + 4.0 * ft ** 2]
        sides.append(cx + sgn * _limit(np.maximum(hw, 1), step))
    m = _fill(sides[0], sides[1], iw)
    top = np.nonzero(m[0])[0]
    if len(top) > 16:
        X = np.arange(iw)
        cut = np.zeros(iw)                                # 每列从顶上削掉几行
        for _ in range(int(rng.integers(2, 6))):          # 顶边的 V / U 形缺口
            xc, wd, dp = rng.uniform(top[0] + 4, top[-1] - 4), rng.uniform(3, 10), rng.uniform(1, 6)
            cut = np.maximum(cut, dp * np.clip(1 - np.abs(X - xc) / wd, 0, 1) ** rng.uniform(0.6, 1.6))
        if h > 30:
            for side in (0, 1):                           # 顶角塌掉一块：剩下一级更低的台，台的边是斜的
                if rng.random() < 0.8:
                    whi = max(4.0, min(22.0, len(top) * 0.3))
                    dd, ww = rng.uniform(5, max(5.5, min(14, h * 0.25))), rng.uniform(min(8.0, whi - 1), whi)
                    ramp = rng.uniform(3, 6)
                    d = (X - top[0]) if side == 0 else (top[-1] - X)
                    cut = np.maximum(cut, dd * np.clip((ww - d) / ramp, 0, 1))
        cut = np.round(cut + np.abs(gsmooth(rng.normal(0, 1, iw), 1.5)) * 0.8).astype(int)
        for x in range(iw):
            m[:min(h, cut[x]), x] = False
        for x0, s in ((top[0], 1), (top[-1], -1)):        # 剩下的角再磨圆一点
            for k in range(2):
                yy = int(cut[x0 + s * k]) if 0 <= x0 + s * k < iw else 0
                if yy < h:
                    m[yy, x0 + s * k] = False
    return _grounded(m)


def hoodoo(w, h, seed, hd, cap=True, lean=None):
    """孤峰：细的石柱，轮廓跟着岩层一凸一凹（硬层鼓、软层收出细腰，光滑的曲线，左右两边鼓的程度不一样）；
    顶上的帽岩是一块更宽的硬层（带着自己那层的颜色），帽岩下面那截脖子最细；脚下摊开成碎石坡。cap=False：顶上磨尖。"""
    rng = np.random.default_rng(seed)
    iw = int(w * 3) + 24
    yv = np.arange(h)
    f = yv / max(1, h - 1)
    lean = rng.uniform(-0.05, 0.05) * h if lean is None else lean
    cen = iw / 2 + lean * (1 - f) ** 1.2
    capH = max(4, int(h * rng.uniform(0.08, 0.12))) if cap else 0
    sides = []
    for sgn in (-1, 1):
        amp = rng.uniform(1.2, 2.2)
        hw = w / 2 * (0.78 + 0.32 * f ** 1.5) + amp * hd * (1 - f * 0.5)
        if cap:
            hw = np.where(yv < capH, w / 2 * rng.uniform(1.4, 1.75) - np.maximum(0, 2 - yv) * 0.8, hw)
            neck = (yv >= capH) & (yv < capH + 5)
            hw = np.where(neck, hw * (0.68 + 0.06 * (yv - capH)), hw)
        else:
            hw = hw * np.clip(0.22 + 1.4 * f, 0, 1)
        fz = np.clip((f - rng.uniform(0.76, 0.86)) / 0.2, 0, 1)
        hw = hw + fz ** rng.uniform(1.3, 2.2) * w * rng.uniform(0.5, 1.0)
        hw = np.r_[hw[:capH], gsmooth(hw[capH:], 1.0)] if cap else gsmooth(hw, 1.0)
        step = np.where(f < 0.8, 2.0, 4.0)
        sides.append(cen + sgn * _limit(np.maximum(hw, 0.6), step))
    m = _fill(sides[0], sides[1], iw)
    if not cap:
        m[:2] = False
    for _ in range(int(rng.integers(2, 5))):              # 脚边靠着的碎石
        bx = cen[-1] + rng.choice([-1, 1]) * (w * rng.uniform(0.8, 1.5))
        bw, bh = rng.uniform(1.5, 3.5), rng.uniform(1.2, 2.6)
        for y in range(h - 1 - int(bh) - 1, h):
            for x in range(int(bx - bw) - 1, int(bx + bw) + 2):
                if 0 <= x < iw and ((x - bx) / bw) ** 2 + ((y - (h - 1)) / bh) ** 2 < 1:
                    m[y, x] = True
    return _grounded(m)


def arch(w, h, seed, hd):
    """风蚀拱门：一道砂岩鳍（台阶状的两头 + 碎石坡，见 mesa），中间被风掏出一个光滑的洞：
    洞顶是一条圆顺的弧（偏向一边），两条腿粗细不一样；洞口跟着岩层轻轻一凸一凹。顶一头高一头低。"""
    rng = np.random.default_rng(seed)
    m = mesa(w, h, seed + 1, hd, cap=0.84, talus=0.14)
    ih, iw = m.shape
    cols = np.nonzero(m.any(0))[0]
    drop = rng.uniform(3, 8) * rng.choice([-1, 1])
    tl = np.clip((np.arange(iw) - cols[0]) / max(1, cols[-1] - cols[0]), 0, 1)
    ty = np.round(np.maximum(0, drop * tl if drop > 0 else -drop * (1 - tl))).astype(int)
    for x in range(iw):
        m[:ty[x], x] = False
    hx = iw / 2 + rng.uniform(-0.1, 0.1) * w
    r = w * rng.uniform(0.27, 0.32)
    top = h * rng.uniform(0.32, 0.4)
    skew = rng.uniform(-0.3, 0.3)
    for y in range(ih):
        ry = 1 - (ih - 1 - y) / max(1, ih - 1 - top)          # 0 = 洞顶，1 = 地面
        if ry < 0:
            continue
        half = r * (1 - (1 - ry) ** 2.4) ** 0.42 + 0.9 * hd[y]
        c = hx + skew * r * (1 - ry)
        x0, x1 = int(round(c - half)), int(round(c + half))
        if x1 > x0:
            m[y, max(0, x0):min(iw, x1 + 1)] = False
    return _grounded(m)


def boulder(w, h, seed):
    """一块落石：上面圆、下面平（压在地上），轮廓被啃过（不是光滑的椭圆）。"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    cx, cy = (w - 1) / 2 + rng.uniform(-1, 1), h - 1
    ang = np.arctan2(yy - cy, xx - cx)
    edge = 1 + 0.08 * np.sin(ang * rng.integers(3, 6) + rng.uniform(0, 6)) + 0.05 * np.sin(ang * 9 + rng.uniform(0, 6))
    e = np.abs((xx - cx) / (w / 2)) ** 2.3 + np.abs((yy - cy) / h) ** 2.0
    return e < edge


# ================================================================ 上色

def _self_shadow(m, light, kmax=22):
    """投影（只有低角度的太阳那档用）：从每个像素往光的方向走，先出了石头、又撞回石头 = 被挡住（帽岩下、台阶下、拱洞里）。"""
    ih, iw = m.shape
    lx, ly = light[0], light[1]
    sy = abs(ly / lx) if lx else 0
    out = np.zeros((ih, iw), bool)
    res = np.zeros((ih, iw), bool)
    done = ~m
    for k in range(1, kmax + 1):
        dx, dy = int(k), int(round(sy * k))                      # 往左上走：q[y, x] = m[y - dy, x - dx]
        if dy >= ih or dx >= iw:
            break
        q = np.zeros((ih, iw), bool)
        valid = np.zeros((ih, iw), bool)
        q[dy:, dx:] = m[:ih - dy, :iw - dx]
        valid[dy:, dx:] = True
        hit = valid & q & out & ~done
        res |= hit
        done |= hit | ~valid
        out |= valid & ~q
    return res


def render(m, S: Strata, x0, y0, pal: Pal, seed, detail=2, ground=None, alcoves=0, round_r=None, loose=0):
    """一块石头上色，返回 RGBA。(x0, y0) = 它贴进这层图的左上角（岩层按层坐标查，相邻几座山的层线对得上）。
    明暗：一张圆润的高度场——形状模糊一下（边是圆的）+ 岩层凸凹（硬层鼓、软层凹，平滑过）+ 慢的起伏（波浪状的岩面）
    + 硬层崖面上竖的光滑冲蚀沟
    + 风蚀凹槽（横着的弧形浅坑）——按光算 Lambert，分 5 档；颜色 = 这一层那族的 5 档。
    detail 2 再加：厚砂岩层里斜的交错层理；贴地压暗一档。"""
    rng = np.random.default_rng(seed)
    h, w = m.shape
    band = S.grid(x0, y0, w, h)
    fam = S.fam[band]
    cols = np.nonzero(m.any(0))[0]
    if len(cols) == 0:
        return np.zeros((h, w, 4), np.uint8)
    xc = int((cols[0] + cols[-1]) // 2)
    hd = S.hardness(x0 + xc, y0, h)
    r = round_r or float(np.clip(min(cols[-1] - cols[0], h) * 0.09, 1.5, 4.5))
    hf = blur(m.astype(float), r) * 9.0
    hf += 1.5 * hd[:, None]
    if detail >= 1:
        hf += 1.2 * (vnoise2(h, w, 14, 26, rng) - 0.5)
        # 硬层的崖面：竖着的光滑冲蚀沟（又高又窄的噪声，一棱一沟缓缓起伏），崖才不是一块平板
        hardpx = S.hard[band] & m
        hf += np.where(hardpx, 2.2 * (vnoise2(h, w, 34, 5, rng) - 0.5), 0.0)
        e = edges(m, 7)
        inner = m & (np.minimum(np.minimum(e["l"], e["r"]), np.minimum(e["t"], e["b"])) >= 6)
        ip = np.argwhere(inner & (hd[:, None] < 0))
        if len(ip) == 0:
            ip = np.argwhere(inner)
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        used = []
        for _ in range(alcoves if len(ip) else 0):          # 风蚀凹槽：互相隔开（并排两个像一双眼睛）
            for _try in range(12):
                cy, cx = ip[int(rng.integers(0, len(ip)))]
                if all(abs(cy - uy) > 14 or abs(cx - ux) > 40 for uy, ux in used):
                    break
            used.append((cy, cx))
            rx, ry = rng.uniform(9, 20), rng.uniform(2.5, 4)
            hf -= rng.uniform(1.3, 2.2) * np.exp(-((xx - cx) / rx) ** 2 - ((yy - cy) / ry) ** 2) * m
    gy, gx = np.gradient(hf)
    n = np.stack([-gx, -gy, np.ones_like(hf)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lam = np.clip((n * pal.light).sum(-1), 0, 1) * pal.p["gain"] + pal.p["ambient"]
    if pal.p["cast"]:
        lam = np.where(_self_shadow(m, pal.light), np.minimum(lam, pal.p["ambient"] + 0.2), lam)
    tone = np.searchsorted(np.array(pal.p["cuts"]), lam)
    if detail >= 1:
        cream_px = S.fam[band] == FAMS.index("cream")
        tone = tone + np.where(S.hard[band] & ~cream_px, 0, S.toff[band])   # 组里的细层（只差一档）只在软的坡上画：硬崖上是竖的冲蚀沟，两样叠在一起成格子布；奶沙层整体压一档
    if detail >= 2:
        tone = _strata_detail(tone, m, band, S, rng)
    if ground is not None:
        tone = tone - ((ground - np.arange(h))[:, None] < 2)
    if loose:
        m, tone = _loose_blocks(m, tone, rng, loose)
    tone = np.clip(tone, 0, 4)
    img = np.zeros((h, w, 4), np.uint8)
    img[m, :3] = pal.ramps[fam[m], tone[m]]
    img[m, 3] = 255
    return img


def _loose_blocks(m, tone, rng, n):
    """挂在崖边、快掉下来的石块：在上半截崖的左边或右边，切出一块 6~11 宽、5~9 高的石头——
    它和崖之间一道 1 像素的暗缝（块的顶上和斜的里侧），块往外歪出崖面 1 像素，整块比崖面差一档（朝光的亮、背光的暗）。
    以前块顶画一道亮线，和缝合起来读成一个「[」括号，改了。返回新的 (m, tone)。"""
    m = m.copy()
    tone = tone.copy()
    h, w = m.shape
    rows = np.nonzero(m.any(1))[0]
    for _ in range(n):
        for _try in range(20):
            y0 = int(rng.uniform(rows[0] + h * 0.06, rows[0] + h * 0.42))
            bh, bw = int(rng.integers(5, 10)), int(rng.integers(6, 12))
            if y0 + bh >= h:
                continue
            left = rng.random() < 0.5
            xs = [np.nonzero(m[y])[0] for y in range(y0, y0 + bh)]
            if any(len(r) < bw + 6 for r in xs):
                continue
            edge = [r[0] if left else r[-1] for r in xs]
            if max(edge) - min(edge) > 3:                  # 这一截崖边要比较直，石块才贴得住
                continue
            break
        else:
            continue
        e0 = int(np.median(edge))
        sgn = 1 if left else -1
        for j, y in enumerate(range(y0, y0 + bh)):
            inner = e0 + sgn * (bw - int(j * 0.45))           # 里侧的缝是斜的：块上宽下窄，像要往外翻
            a, b = (e0, inner) if left else (inner, e0)
            if j == 0:                                      # 块顶和崖之间一道缝（暗）
                tone[y, min(a, b):max(a, b) + 1] = 0
                continue
            tone[y, inner] = 0                              # 里侧的缝
            lo, hi = min(a, b), max(a, b)
            body = slice(lo + (0 if left else 1), hi + (0 if left else 1))
            tone[y, body] = tone[y, body] + (1 if left else -1)   # 整块往外歪：朝光那边亮一档、背光那边暗一档
            if 1 <= j < bh - 1:                              # 往外歪出 1 像素
                xo = e0 - 1 if left else e0 + 1
                if 0 <= xo < w and not m[y, xo]:
                    m[y, xo] = True
                    tone[y, xo] = tone[y, e0]
    return m, tone


def _strata_detail(tone, m, band, S, rng):
    """岩层里的小东西（都只差一档，不画黑线）：
    - 交错层理：厚（≥8 行）的赭 / 奶沙层里，一组 2~4 道平行的斜线（斜率 0.25~0.45，长 8~20，同一个方向），暗一档；
    （竖的节理缝、沙漠漆试过：竖的暗纹和横的岩层一交叉就织成格子 / 木箱，都去掉了。）"""
    h, w = m.shape
    t = tone.copy()
    for b in np.unique(band[m]):
        inb = (band == b) & m
        rows = np.nonzero(inb.any(1))[0]
        cols = np.nonzero(inb.any(0))[0]
        if len(rows) == 0 or len(cols) < 8:
            continue
        thick = len(rows)
        f = FAMS[S.fam[b]]
        if f in ("ochre", "cream") and thick >= 8 and rng.random() < 0.8:
            sgn = rng.choice([-1, 1])                    # 一层只有一组、同一个方向（两组交叉像划痕）
            for _ in range(1):
                sl = rng.uniform(0.25, 0.45) * sgn
                xs0 = rng.uniform(cols[0], cols[-1])
                for j in range(int(rng.integers(2, 5))):
                    ln = int(rng.integers(8, 21))
                    xa = xs0 + j * rng.uniform(4, 7)
                    for k in range(ln):
                        x = int(round(xa + k))
                        y = int(round(rows[-1] - 1 - k * abs(sl))) if sl > 0 else int(round(rows[0] + 1 + k * abs(sl)))
                        if 0 <= x < w and 0 <= y < h and inb[y, x]:
                            t[y, x] -= 1
    return t


def rock(lay, S, kind, xc, base, w, h, seed, pal, detail=2, alcoves=0, loose=0, **kw):
    """造一块石头（kind = mesa / hoodoo / arch / boulder），按它在层里的位置查岩层，上色，贴进去。"""
    top = base - h + 1
    hd = S.hardness(int(xc), top, h)
    if kind == "mesa":
        m = mesa(w, h, seed, hd, **kw)
    elif kind == "hoodoo":
        m = hoodoo(w, h, seed, hd, **kw)
    elif kind == "arch":
        m = arch(w, h, seed, hd)
    else:
        m = boulder(w, h, seed)
    x0 = int(round(xc - m.shape[1] / 2))
    img = render(m, S, x0, top, pal, seed, detail=detail, ground=h - 1, alcoves=alcoves, loose=loose)
    lay.paste(img, x0, top)
    return m, x0, top


# ================================================================ 图层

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
            mm = src[..., 3] > 0
            self.a[y0:y1, x0:x1][mm] = src[mm]

    def save(self, name):
        Image.fromarray(self.a).save(OUT / f"{name}.png")


def place(lay, img, x, base):
    """把一块东西的底边中点放在 (x, base)。"""
    lay.paste(img, int(round(x - img.shape[1] / 2)), int(base) - img.shape[0] + 1)


def tint(lay, target_of_y, t_of_y, steps=6):
    """把一层的像素往 target(y) 推 t(y)（t 量化成 steps 档，颜色数不炸）。像素仍然全不透明。
    远层的空气透视（往同一高度的背景色褪）和贴地的沙尘都用它。"""
    a = lay.a
    mm = a[..., 3] > 0
    for y in np.nonzero(mm.any(1))[0]:
        t = round(float(np.clip(t_of_y(y), 0, 1)) * steps) / steps
        if t <= 0:
            continue
        tg = lab_of(np.array(target_of_y(y), np.uint8))
        row = mm[y]
        lab = lab_of(a[y, row, :3])
        a[y, row, :3] = oklab_to_srgb(lab + (tg - lab) * t)


def ramp01(y, y0, y1):
    return float(np.clip((y - y0) / max(1, y1 - y0), 0, 1))


def plain(lay, S, pal, top, seed, amp=1.4):
    """一层的地平面：从 top（随 x 轻轻起伏）往下填满这层还空着的地方：最上一行亮沙色，往下按这层的岩层颜色
    （远处平地的剖面也是彩色的层）。远层的山脚都插进它里面，不悬空，也不透出下面的天。"""
    rng = np.random.default_rng(seed)
    ty = np.round(top + smooth1d(W, rng, 140, amp)).astype(int)
    band = S.grid(0, 0, W, H)
    for x in range(W):
        for y in range(ty[x], H):
            if lay.a[y, x, 3]:
                continue
            d = y - ty[x]
            if d == 0:
                col = pal.sand[4]
            elif d < 2:
                col = pal.sand[3]
            else:
                col = pal.ramps[S.fam[band[y, x]], 2 if d < 6 else 1]
            lay.a[y, x] = tuple(col) + (255,)
    return ty


# ================================================================ 天

def sky(pal: Pal, detail=2):
    """天：上面淡紫，往下到地平线变桃色、淡金（太阳刚落 / 斜阳那边最亮）。按行分档（档边按横向的平滑噪声起伏，交界只零星几个
    1 像素）；左边地平线一团太阳的光晕；几条被太阳从下面照亮的云（云身偏紫一点，下沿暖亮）。"""
    rng = np.random.default_rng(1)
    lay = Layer(480, H)
    LCH = np.array([pal.sky_at(y) for y in range(H)])
    sx, sy, sL, sh_ = pal.p["sun"]
    X = np.arange(480)[None, :]
    Y = np.arange(H)[:, None]
    g = np.exp(-(((X - sx) / 260.0) ** 2 + ((Y - sy) / 60.0) ** 2))
    L = LCH[:, 0][:, None] + sL * g
    C = LCH[:, 1][:, None] + 0.012 * g
    hh = LCH[:, 2][:, None] + ((sh_ - LCH[:, 2][:, None] + 180) % 360 - 180) * 0.5 * g
    wob = vnoise2(H, 480, 6, 40, rng) - 0.5
    spk = rng.random((H, 480))
    step = 0.012
    qv = L / step + wob * 0.9 + np.where(spk > 0.985, 0.5, 0) * (detail >= 1)
    Lq = np.floor(qv + 0.5) * step
    cache = {}
    out = np.zeros((H, 480, 3), np.uint8)
    for y in range(H):
        for x in range(480):
            k = (round(Lq[y, x], 4), round(float(C[y, x]) * 200) / 200, round(float(hh[y, x]) / 4) * 4)
            if k not in cache:
                cache[k] = lch(k[0], k[1], k[2])
            out[y, x] = cache[k]
    lay.a[..., :3] = out
    lay.a[..., 3] = 255
    if detail >= 1:
        _sky_clouds(lay, pal, rng)
    return lay


def _sky_clouds(lay, pal, rng):
    """几条扁长的云：几个扁椭圆叠成一条，云身比天暗一点、偏紫；下沿被地平线那边的太阳照亮一到两行暖色，越靠左越亮；
    上沿一行吃天光。"""
    a = lay.a
    for ci, (cx, cy, ln, th) in enumerate(((96, 128, 190, 7), (300, 104, 170, 6), (430, 140, 120, 4),
                                           (210, 66, 140, 5), (40, 84, 90, 4))):
        m = np.zeros((H, 480), bool)
        Y, X = np.ogrid[:H, :480]
        for j in range(int(rng.integers(4, 8))):
            ex = cx + rng.uniform(-0.42, 0.42) * ln
            ey = cy + rng.uniform(-0.3, 0.3) * th
            rx = ln * rng.uniform(0.14, 0.3)
            ry = th * rng.uniform(0.35, 0.7)
            m |= ((X - ex) / rx) ** 2 + ((Y - ey) / ry) ** 2 <= 1
        e = edges(m, 3)
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            L, C, h = pal.sky_at(y)
            near = float(np.clip(1 - x / 440, 0, 1))
            if e["b"][y, x] == 0:
                col = lch(L + 0.03 + 0.05 * near, C + 0.02 + 0.02 * near, _hmix(h, 55, 0.6))
            elif e["b"][y, x] == 1 and near > 0.3:
                col = lch(L + 0.015 + 0.02 * near, C + 0.012, _hmix(h, 50, 0.4))
            elif e["t"][y, x] == 0:
                col = lch(L + 0.01, C, h)
            else:
                col = lch(L - 0.035, C + 0.006, h - 14)
            a[y, x, :3] = col


# ================================================================ 各层

def ridge(pal: Pal, detail=2):
    """最远：一整条平顶山的天际线，几乎褪进天色，岩层只隐约看得出。"""
    lay = Layer()
    S = Strata(100, scale=0.7, wobble=0.6)
    for i, (x, w, h, cap) in enumerate(((60, 230, 52, 0.62), (300, 170, 40, 0.5), (470, 120, 32, 0.42),
                                        (640, 250, 58, 0.66), (860, 200, 46, 0.55))):
        rock(lay, S, "mesa", x, 199, w, h, 100 + i, pal, detail=0, cap=cap, talus=0.4)
    plain(lay, S, pal, 196, 109, amp=1.0)
    tint(lay, pal.bg, lambda y: 0.74 + 0.12 * ramp01(y, 170, 200), steps=8)
    return lay


def distant(pal: Pal, detail=2):
    """第二远：一排更远的残丘和方山，比 far 小、褪得多，把纵深拉开。地平线压在 190。"""
    lay = Layer()
    S = Strata(150, scale=0.75, wobble=0.7)
    for i, (x, w, h, cap) in enumerate(((150, 90, 46, 0.6), (240, 40, 34, 0.7), (420, 140, 40, 0.55),
                                        (700, 70, 54, 0.62), (760, 34, 30, 0.7), (900, 110, 38, 0.5))):
        rock(lay, S, "mesa", x, 193, w, h, 150 + i, pal, detail=0, cap=cap, talus=0.35)
    plain(lay, S, pal, 190, 159, amp=1.2)
    tint(lay, pal.bg, lambda y: 0.6 + 0.14 * ramp01(y, 160, 192), steps=8)
    return lay


def far(pal: Pal, detail=2):
    """远景：几座方山和残丘（butte），彩色的岩层清清楚楚、几座山的层线对得上；山脚埋进一条淡淡的沙尘里。"""
    lay = Layer()
    S = Strata(200, scale=0.85, hard_at=(118, 130, 106, 146))
    items = ((90, 176, 92, 0.52), (330, 62, 80, 0.62), (402, 36, 48, 0.7),
             (585, 226, 78, 0.58), (800, 56, 104, 0.6), (852, 32, 64, 0.66))
    for i, (x, w, h, cap) in enumerate(items):
        rock(lay, S, "mesa", x, 209, w, h, 200 + i, pal, detail=1, cap=cap, talus=0.32, alcoves=1)
    plain(lay, S, pal, 205, 209, amp=1.4)
    tint(lay, pal.bg, lambda y: 0.36 + 0.16 * ramp01(y, 150, 205), steps=7)
    tint(lay, lambda y: pal.dust, lambda y: 0.5 * ramp01(y, 184, 208), steps=5)
    return lay


def midfar(pal: Pal, detail=2):
    """中远景：一座大拱门（洞里透出后面的远山和天）、一座残丘、两根孤峰（少放）。两段空的。山脚往沙尘里褪（晨身后）。"""
    lay = Layer()
    S = Strata(300, hard_at=(105, 133))
    base = 216
    rock(lay, S, "arch", 300, base, 150, 112, 301, pal, detail=2, alcoves=2, loose=1)
    rock(lay, S, "mesa", 730, base, 110, 84, 320, pal, detail=2, cap=0.5, talus=0.3, alcoves=2)
    rock(lay, S, "hoodoo", 532, base, 12, 96, 310, pal, detail=2)
    rock(lay, S, "hoodoo", 60, base, 9, 64, 311, pal, detail=2, cap=False)
    plain(lay, S, pal, 212, 339, amp=1.5)
    tint(lay, pal.bg, lambda y: 0.16 + 0.1 * ramp01(y, 140, 212), steps=6)
    tint(lay, lambda y: pal.dust, lambda y: 0.55 * ramp01(y, 170, 214), steps=6)
    return lay


def back_floor(lay, pal: Pal, top, seed):
    """中景的谷底（晨身后那一片地）：几道缓的沙丘、散着的碎石，沙色，丘顶一行受光、背面暗一档；
    它把主层地面和远景接起来（不是一条硬线切开），整片往沙尘里褪一点（见 mid）。"""
    rng = np.random.default_rng(seed)
    X = np.arange(W)
    ty = np.round(top + 3.0 * np.sin(2 * np.pi * 3 * X / W + 1.1) + 1.6 * np.sin(2 * np.pi * 7 * X / W + 0.4)
                  + smooth1d(W, rng, 40, 0.8)).astype(int)
    sand = pal.sand
    slope = np.gradient(ty.astype(float))
    for x in range(W):
        for y in range(ty[x], H):
            if lay.a[y, x, 3]:
                continue
            d = y - ty[x]
            k = 4 if d == 0 else (3 if (d < 3 and slope[x] <= 0) else 2 if d < 8 else 1)
            lay.a[y, x] = tuple(sand[k]) + (255,)
    for cx in (130, 300, 470, 610, 790, 900):      # 碎石：成堆，小扁圆，左上一格亮
        for _ in range(int(rng.integers(2, 6))):
            x = int(cx + rng.normal(0, 10)) % W
            bw, bh = int(rng.integers(2, 6)), int(rng.integers(1, 4))
            g = ty[x]
            for yy in range(g - bh, g + 1):
                for xx in range(x - bw, x + bw + 1):
                    if ((xx - x) / (bw + .5)) ** 2 + ((yy - g) / (bh + .5)) ** 2 <= 1:
                        k = 3 if (yy == g - bh and xx <= x) else (1 if xx > x + bw * 0.4 else 2)
                        lay.a[yy, xx % W] = tuple(pal.fam["rust"][k]) + (255,)
    for x, sz, sd in ((210, 12, 11), (560, 9, 12), (860, 14, 13)):
        place(lay, dead_shrub(sz, sd, pal), x, ty[x % W])
    return ty


def mid(pal: Pal, detail=2):
    """中景：左边一大段峡谷石壁（两级的平顶山：彩色的层、台阶状的崖、碎石坡，几处风蚀凹槽）、一根孤峰、一道低矮的岩坎，
    脚下是 back_floor 的谷底。贴地那一截（晨身后）往沙尘里褪。"""
    lay = Layer()
    S = Strata(400, hard_at=(49, 72, 105))
    base = 224
    rock(lay, S, "mesa", 128, base, 128, 120, 402, pal, detail=2, cap=0.58, talus=0.34, alcoves=3, loose=1)
    rock(lay, S, "mesa", 60, base, 150, 176, 401, pal, detail=2, cap=0.62, talus=0.26, alcoves=3, loose=2)
    rock(lay, S, "hoodoo", 372, base, 16, 122, 410, pal, detail=2)
    rock(lay, S, "mesa", 835, base, 130, 30, 430, pal, detail=2, cap=0.74, talus=0.4, alcoves=1)
    rock(lay, S, "boulder", 650, base, 30, 18, 431, pal, detail=2)
    tint(lay, pal.bg, lambda y: 0.05 + 0.06 * ramp01(y, 120, 214), steps=4)
    tint(lay, lambda y: pal.dust, lambda y: 0.5 * ramp01(y, 172, 224), steps=6)
    back_floor(lay, pal, 214, 440)
    tint(lay, lambda y: pal.dust, lambda y: 0.3 * ramp01(y, 205, 230), steps=3)
    return lay


DIP_X, DIP_HW, DIP_D = 560.0, 120.0, 5.0     # 干河床：中心、半宽、比两边低多少（和 canyon_test.gd 一样）


def dip(x):
    """干河床那一段的深浅 0..1（余弦，两头平滑接回沙地）。x 可以是数组，左右绕回。"""
    d = np.abs(((np.asarray(x, float) - DIP_X + W / 2) % W) - W / 2)
    return np.where(d < DIP_HW, 0.5 * (1 + np.cos(np.pi * d / DIP_HW)), 0.0)


def ground_y(x):
    """主层地面高度，左右无缝（整数周期）。和 scripts/canyon_test.gd 的 ground_y 一样（改一边要改另一边）。
    x≈560 有一段往下凹 5 像素的干河床（DIP_*）：晨走进去再走出来。"""
    return (GROUND + 1.5 * np.sin(2 * np.pi * x * 2 / W) + 1.0 * np.sin(2 * np.pi * x * 3 / W + 2.0)
            + DIP_D * dip(x))


def main_layer(pal: Pal, detail=2):
    """主层：谷底。晨走的那一行是被照亮的沙面（最上一行最亮，读得出能踩）；中间一段往下凹的干河床，
    河床面是晒裂的淡色泥片（大小不一、V 形裂口、有的泥片边往上翘一点），散着卵石；
    沙面下面是岸的剖面：一层层很薄的彩色沉积（和山上同一套颜色，暗一点：它是朝着观众的竖面），嵌着卵石。
    地面上：几堆碎石、几块落石、几丛枯灌木和两丛灰绿的沙蒿（整屏唯一的一点互补色），都放在晨走的那一条前后。"""
    lay = Layer()
    rng = np.random.default_rng(5)
    S = Strata(500, top=GROUND - 4, scale=0.5, wobble=1.6, fams=("rust", "ochre"))
    xs = np.arange(W)
    gy = np.round(ground_y(xs)).astype(int)
    dp = dip(xs)
    band = S.grid(0, 0, W, H)
    sand, mud = pal.sand, pal.mud
    lit = vnoise(1, W, 9, rng, wrap=True)[0]
    edge_n = vnoise(1, W, 5, rng, wrap=True)[0]
    for x in range(W):
        g = gy[x]
        bed = dp[x] > 0.3 + 0.25 * edge_n[x]
        for y in range(g, H):
            d = y - g
            if bed and d < 4:
                col = mud[(3, 2, 2, 1)[d]]
            elif d == 0:
                col = sand[4 if lit[x] > 0.3 else 3]
            elif d < 3:
                col = sand[3 if d == 1 else 2]
            else:
                k = (2 if d < 14 else 1) + S.toff[band[y, x]]
                col = pal.ramps[S.fam[band[y, x]], max(0, k)]
            lay.a[y, x] = tuple(col) + (255,)
    if detail >= 2:
        _mud_plates(lay, pal, gy, dp, rng)
        _bank_cobbles(lay, pal, gy, rng)

    def on_ground(img, x, sink=1):
        place(lay, img, x, int(gy[int(x) % W]) + sink - 1)

    Sb = Strata(510)
    for x, (w, h), sd in ((128, (30, 17), 1), (152, (11, 7), 6), (770, (22, 13), 4), (935, (10, 6), 5)):
        m = boulder(w, h, 500 + sd)
        on_ground(render(m, Sb, int(x), 200, pal, 500 + sd, detail=1, ground=h - 1), x, 2)
    for x, sz, sd in ((250, 18, 1), (690, 13, 2), (880, 22, 3)):
        on_ground(dead_shrub(sz, sd, pal), x, 1)
    for x, sz, sd in ((448, 8, 4), (842, 7, 5)):
        on_ground(sage(sz, sd, pal), x, 1)
    for cx, k in ((176, 5), (505, 7), (560, 6), (610, 6), (800, 4), (912, 3)):   # 碎石 / 河床卵石：成堆
        for j in range(k):
            x = int(cx + rng.normal(0, 9 if dip(cx) > 0 else 6)) % W
            s = int(rng.integers(2, 5))
            on_ground(pebble(s + 1, max(2, s - int(rng.integers(0, 2))), 900 + cx + j, pal), x, 1)
    return lay


def pebble(w, h, seed, pal):
    """一颗卵石：扁圆，左上亮、右下暗，颜色从四族里挑一族。"""
    m = boulder(w, h, seed)
    ramp = pal.fam[FAMS[seed % 4]]
    img = np.zeros((h, w, 4), np.uint8)
    e = edges(m)
    for y in range(h):
        for x in range(w):
            if m[y, x]:
                k = 4 if (e["t"][y, x] == 0 and x < w * 0.6) else (1 if e["r"][y, x] == 0 or y == h - 1 else 2)
                img[y, x] = tuple(ramp[k]) + (255,)
    return img


def _mud_plates(lay, pal, gy, dp, rng):
    """干河床的泥片：按 6~22 像素不等的长度切成一片片；裂口是 V 形（顶上 1 格最暗、两边各一格暗一档、往下收成 1 像素），
    大约三成的裂口边上那片泥的边缘往上翘 1 像素（一边）；泥片下面一行是薄薄的一道暗缝（泥壳和下面的沙分开），断断续续。"""
    xs = np.nonzero(dp > 0.55)[0]
    if len(xs) == 0:
        return
    x = int(xs[0]) + int(rng.integers(2, 8))
    mud = pal.mud
    dark = pal.soil[1]
    while x < xs[-1] - 3:
        g = gy[x]
        lay.a[g, x - 1, :3] = mud[1]
        lay.a[g, x + 1, :3] = mud[1]
        for d in range(int(rng.integers(2, 5))):
            lay.a[g + d, x, :3] = dark
        if rng.random() < 0.3:
            s = int(rng.choice([-1, 1]))
            lay.a[g - 1, x + 2 * s] = tuple(mud[3]) + (255,)
            lay.a[g - 1, x + s] = tuple(mud[2]) + (255,)
        x += int(rng.integers(6, 23))
    for x in xs:
        if rng.random() < 0.6:
            lay.a[gy[x] + 4, x, :3] = pal.soil[1]


def _bank_cobbles(lay, pal, gy, rng):
    """岸的剖面里嵌着的卵石：扁圆，上沿亮一档、左上一格更亮、底下一行暗；大小不一，越往下越少。"""
    for i in range(46):
        x = int(rng.integers(0, W))
        d = int(abs(rng.normal(0, 9))) + 5
        y = gy[x] + d
        rw, rh = int(rng.integers(2, 6)), int(rng.integers(1, 3))
        if y + rh >= H or d > 34:
            continue
        ramp = pal.fam[("rust", "ochre", "plum")[i % 3]]
        for yy in range(y - rh, y + rh + 1):
            for xx in range(x - rw, x + rw + 1):
                if ((xx - x) / (rw + .5)) ** 2 + ((yy - y) / (rh + .5)) ** 2 <= 1:
                    k = 2 if yy == y - rh else (0 if yy == y + rh else 1)
                    if yy == y - rh and xx < x:
                        k = 3
                    lay.a[yy, xx % W, :3] = ramp[k]


def dead_shrub(size, seed, pal, ramp=None):
    """一丛枯灌木：从根部分出几枝往上往外弯、再分叉的细枝（1 像素，拐弯处边相邻），末梢偶尔一颗干果。
    暗的紫褐（在亮沙上是剪影），朝左（向光）的枝亮一档。"""
    rng = np.random.default_rng(700 + seed)
    w, h = size * 2 + 4, size + 2
    img = np.zeros((h, w, 4), np.uint8)
    cx, base = w // 2, h - 1
    tw = ramp or pal.twig

    def put(x, y, k):
        if 0 <= x < w and 0 <= y < h:
            img[y, x] = tuple(tw[k]) + (255,)

    def branch(x, y, ang, ln, depth):
        px, py = int(round(x)), int(round(y))
        for s in range(int(ln)):
            x += np.cos(ang)
            y -= np.sin(ang)
            ang += rng.uniform(-0.12, 0.12)
            nx, ny = int(round(x)), int(round(y))
            if nx != px and ny != py:      # 斜着走：补一格，保证边相邻
                put(px, ny, 1)
            put(nx, ny, 2 if np.cos(ang) < -0.2 else 1)
            px, py = nx, ny
            if depth < 2 and s > ln * 0.4 and rng.random() < 0.12:
                branch(x, y, ang + rng.choice([-1, 1]) * rng.uniform(0.4, 0.8), ln * 0.5, depth + 1)
        if rng.random() < 0.4:
            put(px, py - 1, 3 if np.cos(ang) < 0 else 2)

    for i in range(int(rng.integers(4, 7))):
        branch(cx + rng.integers(-1, 2), base, np.radians(rng.uniform(35, 145)), size * rng.uniform(0.6, 1.0), 0)
    for dx in (-1, 0, 1):
        put(cx + dx, base, 0)
    return img


def sage(size, seed, pal):
    """一丛沙蒿：低矮、圆鼓鼓的一团灰绿（几个小椭圆叠起来），上沿亮、下面暗；面积很小，是整屏唯一的互补色。"""
    rng = np.random.default_rng(800 + seed)
    w, h = size * 2 + 2, size + 1
    m = np.zeros((h, w), bool)
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(5):
        cx, cy = rng.uniform(w * 0.25, w * 0.75), rng.uniform(h * 0.4, h - 1)
        m |= ((xx - cx) / rng.uniform(size * 0.4, size * 0.7)) ** 2 + ((yy - cy) / rng.uniform(size * 0.3, size * 0.6)) ** 2 <= 1
    m[-1, int(w * 0.3):int(w * 0.7)] = True
    m = _grounded(m)
    e = edges(m, 3)
    img = np.zeros((h, w, 4), np.uint8)
    for y, x in zip(*np.nonzero(m)):
        k = 2 if (e["t"][y, x] == 0 and x < w * 0.65) else (0 if y >= h - 2 or e["r"][y, x] == 0 else 1)
        img[y, x] = tuple(pal.sage[k]) + (255,)
    return img


def front_layer(pal: Pal, detail=2):
    """前景：在影子里的近景石堆（暗的紫褐，不是黑），朝左上的边一道受光边；一丛枯枝剪影。只三处，中间留空。
    顶都不高过 y≈236（晨脚底在 228），不挡她的身子。"""
    lay = Layer()
    fr = np.array(pal.front, np.uint8)

    def sil(m):
        e = edges(m)
        k = np.where(e["l"] <= 1, 2, np.where(e["r"] <= 2, 0, 1))
        k = np.where((e["t"] == 0) & (e["r"] > 2), 3, k)
        img = np.zeros(m.shape + (4,), np.uint8)
        img[m, :3] = fr[k[m]]
        img[m, 3] = 255
        return img

    piles = ((190, ((0, 62, 34), (40, 30, 22), (-38, 26, 16))),
             (560, ((0, 44, 26), (30, 28, 18), (-24, 22, 13))),
             (845, ((0, 96, 36), (-56, 34, 22), (52, 24, 15))))
    for i, (x, rocks) in enumerate(piles):
        for j, (dx, w, h) in enumerate(rocks):
            place(lay, sil(boulder(w, h, 803 + 10 * i + j)), x + dx, H - 1 + int(h * 0.45))
    place(lay, dead_shrub(20, 9, pal, ramp=pal.front), 372, H + 2)
    return lay


# ================================================================ 预览 / 自查

def chen_sprite(frame=7):
    a = np.array(Image.open(CHEN_SHEET).convert("RGBA"))
    return a[:, frame * 68:(frame + 1) * 68], (28, 56)


def compose(layers, cam_x, chen_x=None, frame=7):
    """按 Godot 里的视差比例合成一张 480×270（镜头左边缘在 cam_x）。chen_x = 晨在屏幕上的 x（主层前、前景后）。"""
    out = np.zeros((270, 480, 4), np.uint8)
    for k in SCROLL:
        a = layers[k].a
        if a.shape[1] == 480:
            src = a
        else:
            off = int(round(cam_x * SCROLL[k])) % a.shape[1]
            src = np.roll(a, -off, axis=1)[:, :480]
        if k == "front" and chen_x is not None:
            spr, (fx, fy) = chen_sprite(frame)
            gy = int(round(ground_y((chen_x + cam_x) % W)))
            y0, x0 = gy - fy, chen_x - fx
            sub = out[y0:y0 + spr.shape[0], x0:x0 + spr.shape[1]]
            mm = spr[..., 3] > 0
            sub[mm] = spr[mm]
        mm = src[..., 3] > 0
        out[mm] = src[mm]
    return out


def save_up(a, path, s=3):
    Image.fromarray(a).resize((a.shape[1] * s, a.shape[0] * s), Image.NEAREST).save(path)


def check_alpha(layers):
    for k, v in layers.items():
        u = set(np.unique(v.a[..., 3]).tolist())
        assert u <= {0, 255}, (k, u)
        assert v.a.shape[:2] == ((270, 480) if k == "sky" else (H, W)), (k, v.a.shape)


def check_chen_band(layers):
    """晨走的那一条（地面往上 45 行）背后：背景的亮度、色度、平均色相。晨斗篷 L .39~.55、h 18~37。"""
    Ls, Cs, hs = [], [], []
    for cam in range(0, 960, 40):
        img = compose(layers, cam)
        for x in range(0, 480, 4):
            g = int(round(ground_y((x + cam) % W)))
            L, C, h = lch_of(img[g - 45:g - 1, x, :3])
            Ls.append(L)
            Cs.append(C)
            hs.append(h)
    L, C, h = np.concatenate(Ls), np.concatenate(Cs), np.concatenate(hs)
    hm = float(np.degrees(np.angle(np.mean(np.exp(1j * np.radians(h))))) % 360)
    return {"L_p10": round(float(np.percentile(L, 10)), 3), "L_p50": round(float(np.median(L)), 3),
            "C_p50": round(float(np.median(C)), 3), "h_mean": round(hm)}


# 每层「地面」在哪：泛洪从这一行往下的不透明像素开始（主层按 ground_y，前景是底边）
GROUND_LINE = {"ridge": 196, "distant": 190, "far": 205, "midfar": 212, "mid": 214, "front": H - 1}


def check_floating(layers):
    """悬空自检：每层从「地面」往上做 8 连通泛洪（左右绕回），泛不到的不透明像素就是悬空的。返回 {层: 悬空像素数}。"""
    out = {}
    for k, lay in layers.items():
        if k == "sky":
            continue
        m = lay.a[..., 3] > 0
        Y = np.arange(H)[:, None]
        gl = np.round(ground_y(np.arange(W))).astype(int)[None, :] if k == "main" else GROUND_LINE[k]
        reach = m & (Y >= gl)
        while True:
            g = reach.copy()
            g[1:] |= reach[:-1]
            g[:-1] |= reach[1:]
            g = g | np.roll(g, 1, 1) | np.roll(g, -1, 1)
            g &= m
            if (g == reach).all():
                break
            reach = g
        out[k] = int((m & ~reach).sum())
    return out


# ================================================================ 入口

def build(pal: Pal, detail=2):
    return {
        "sky": sky(pal, detail),
        "ridge": ridge(pal, detail),
        "distant": distant(pal, detail),
        "far": far(pal, detail),
        "midfar": midfar(pal, detail),
        "mid": mid(pal, detail),
        "main": main_layer(pal, detail),
        "front": front_layer(pal, detail),
    }


def previews(ls, d: Path):
    """一档的预览（d = art/canyon/_preview/<档>/）：
    cam_*.png      三个镜头位置（镜头左边缘 x = 0 / 330 / 700）的合成，晨站在屏幕 x=200，放大 3 倍
    chen_size.png  晨脚下那一块放大 4 倍：对比晨和地面、石头的大小
    layers.png     从 sky 一层层往上叠（每格多一层）
    缩略稿：art/canyon/_preview/thumbs/thumb_<档>.png（1 倍 480×270，镜头 180）。"""
    d.mkdir(parents=True, exist_ok=True)
    for cam in (0, 330, 700):
        save_up(compose(ls, cam, chen_x=200), d / f"cam_{cam:03d}.png", 3)
    img = compose(ls, 330, chen_x=200)
    gy = int(round(ground_y(530 % W)))
    save_up(img[gy - 90:gy + 30, 110:330], d / "chen_size.png", 4)
    tiles = []
    keys = list(SCROLL)
    for i in range(1, len(keys) + 1):
        out = np.zeros((270, 480, 4), np.uint8)
        for k in keys[:i]:
            a = ls[k].a
            src = a if a.shape[1] == 480 else np.roll(a, -int(round(330 * SCROLL[k])) % W, axis=1)[:, :480]
            mm = src[..., 3] > 0
            out[mm] = src[mm]
        tiles.append(out)
    tiles.append(img)
    sheet = np.zeros((272 * ((len(tiles) + 1) // 2), 480 * 2 + 2, 4), np.uint8)
    sheet[..., 3] = 255
    for i, t in enumerate(tiles):
        r, c_ = divmod(i, 2)
        sheet[r * 272:r * 272 + 270, c_ * 482:c_ * 482 + 480] = t
    save_up(sheet, d / "layers.png", 1)
    th = PREVIEW / "thumbs"
    th.mkdir(parents=True, exist_ok=True)
    Image.fromarray(compose(ls, 180, chen_x=200)).save(th / f"thumb_{d.name}.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default=PRESET, choices=list(PRESETS), help="写进 art/canyon/ 的那一档")
    ap.add_argument("--only", choices=list(PRESETS), help="只出这一档的预览（调试用）")
    args = ap.parse_args()
    PREVIEW.mkdir(parents=True, exist_ok=True)
    (PREVIEW / ".gdignore").touch()
    OUT.mkdir(parents=True, exist_ok=True)
    for key in ([args.only] if args.only else PRESETS):
        pal = Pal(key)
        ls = build(pal)
        check_alpha(ls)
        print(f"[{key}] 悬空自检（应该全是 0）：", check_floating(ls))
        print(f"[{key}] 晨那一条背后：", check_chen_band(ls))
        previews(ls, PREVIEW / key)
        if key == args.preset:
            for k, v in ls.items():
                v.save(k)
            print(f"[{key}] 已写进 art/canyon/")
