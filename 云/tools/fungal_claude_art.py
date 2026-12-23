"""巨菌沼泽 · 视差小样（Steam 版新星球，2026-12-07，Claude 那一份）。以后改这颗星球的图只改这一个文件。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/fungal_claude_art.py             # PRESET 那档写进 art/fungal_claude/，出交付预览
    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/fungal_claude_art.py --thumbs    # 三档缩略稿 → _preview/thumbs/
    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/fungal_claude_art.py --snap 名字 # 自查存档：三个镜头的 1 倍合成 → _preview/selfcheck/名字/
    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/fungal_claude_art.py --compare 改前 改后 --crops x,y,w,h ...
                                                                                                            # 改前 / 改后 4 倍对照 → _preview/selfcheck/

输出 art/fungal_claude/*.png（1 倍），预览在 art/fungal_claude/_preview/（有 .gdignore，Godot 不导入）：
  final_cam_0 / final_cam_300 / final_cam_640.png  镜头左边缘 x = 0 / 300 / 640，480×270，晨站在屏幕 x=200，加一帧孢子
  final_1920.png                                   final_cam_0 最近邻放大 4 倍
层结构照雪原、峡谷：sky 480×270 钉在屏幕上（天 + 水面的底色）；其余每层 960×270、左右无缝，Godot 里 Parallax2D 横向重复。
比例 sky 0 / ridge .06 / distant .11 / far .18 / midfar .38 / mid .62 / main 1 / front 1.4。
主层地面约 GROUND=228，ground_y(x) 和 scripts/fungal_claude_test.gd 里的公式一样（改一边要改另一边）。
孢子是运行时画的（fungal_claude_test.gd 的 SporeDrift），不烤进图层；预览里按同样的规则叠一帧。

画面从远到近：
  sky      雾里的天（上淡紫、下到地平线粉白），左上一团被孢子雾蒙住的太阳；地平线以下是水面的底色（倒映高处的天，越近越暗、越紫）。
  ridge    对岸一整排巨型伞菌的剪影，细得像针的柄，几乎褪进天色；岸边一线矮菌丛。
  distant  更近一排：伞菌、钟形菌丛、几只杯菌，脚下小苔丘，水里倒影很淡。
  far      大伞菌、杯菌、钟菌丛，一棵枯树（比蘑菇矮得多：「比树还高」靠它读出来），倒影。
  midfar   一棵巨型伞菌（顶到 y≈30）和枯树并排，杯菌、钟菌丛立在苔丘上，水面一层贴水的雾。
  mid      近处的大伞菌、双生伞菌、杯菌，枯树干上一级级的层孔菌，倒影比远处的实。
  main     晨走的苔岸：一棵巨大的伞菌（菌盖撑过屏幕顶，菌褶在头顶微微发光）、钟菌丛、马勃、倒下的菌柄上长着层孔菌和发光小菌；
           岸的剖面是泥炭和白色菌丝，岸下是近处的暗水，倒映着岸。
  front    贴着画面底边的暗紫剪影：一簇簇小菌、苔团，几处，中间留空。

身份色：品红 / 暗紫（OKLCh h 约 300→352：暗部偏紫、亮部偏品红），彩度比雪原的冷丁香高得多（雪原 C≈.04、这里菌盖 C≈.08~.12），
  一眼是「菌」的粉紫，不是雪原的灰紫。互补色只有一点：岸上几簇发光的黄绿小菌（h≈118），面积很小。
  晨的斗篷砖红（h 18~37）：大面积的品红都在高处（菌盖）和远处，晨身后那一条是淡紫的水和雾（h≈320），色相拉开、明度比斗篷高。
造型特征（这颗星球一眼认出来的东西）：
  1. 巨型伞菌：细高、微微弯的柄，柄上挂一圈下垂的菌环，柄脚一个鼓起的菌托泡在水里；菌盖是宽而平的伞，中间一个小凸顶（颜色深），
     边缘往下卷，盖上散着鳞片；从下面能看见一层菌褶，褶的下沿微微发光。
  2. 钟形菌丛：一个底座上斜着长出 3~6 根细柄，顶着尖钟一样的小盖，盖上有从顶往下的细纹。
  3. 杯菌：柄往上张开成一只高脚杯，杯口一圈亮边。
  4. 层孔菌：一级级半圆的菌架长在枯树干和倒下的菌柄上。
  5. 所有东西都立在镜子一样的水里：倒影随行错开 1~2 像素、偶尔被水纹打断，越往下越淡。
光：左上方被雾蒙住的太阳，所有东西按它打光（菌盖顶亮、卷边和菌褶暗，柄左亮右暗、菌盖下面一截压暗）。
只画正侧面、平面，没有透视。层次感靠加东西（多一层对岸、苔丘、枯树、贴水的雾），不靠调色；留几段空路。所有随机都固定 seed。

三档（2026-12-07 出缩略稿后 Claude 自己挑的，这次不等作者）：
  bright  很亮 · 雾里的上午：天 L .74~.88，菌盖受光面到 .7，近景柄、岸、前景照样暗（.1~.3）。← 选这一档，理由见 PROJECT.md 改动记录
  mid     中亮 · 品红黄昏：天 L .5~.78，菌褶和孢子的光看得清楚
  glow    暗夜备选 · 夜光：天 L .2~.36，只有孢子和菌褶在发光
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "/Users/jiamulin/Desktop/程序programs/AI Oscar")
from oscarkit.measure import srgb_to_oklab  # noqa: E402
from oscarkit.palette import oklab_to_srgb  # noqa: E402

W, H = 960, 270          # 每层的宽高；屏幕 480×270
SW = 480
GROUND = 228             # 主层地面的平均高度
HZ = 186                 # 地平线（对岸和水面交界）
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "art" / "fungal_claude"
PREVIEW = OUT / "_preview"
SELF = PREVIEW / "selfcheck"
CHEN_SHEET = ROOT / "art" / "characters" / "chen" / "chen_oscar.png"

# 层名 -> 跟镜头的比例。Godot 场景里的 scroll_scale 照这个填
SCROLL = {"sky": 0.0, "ridge": 0.06, "distant": 0.11, "far": 0.18, "midfar": 0.38, "mid": 0.62, "main": 1.0,
          "front": 1.4}
# 每层东西立在水里的那一行（水从这一行开始；东西的最下一行 = WL - 1）。主层是岸，见 ground_y / bank_bottom
WL = {"ridge": HZ, "distant": 190, "far": 196, "midfar": 206, "mid": 216}

LIGHT = np.array([-0.58, -0.70, 0.42])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
BOUNCE = np.array([0.0, 0.8, 0.6])      # 水面的反光从下面来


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


def hmix(h0, h1, t):
    return (h0 + ((h1 - h0 + 180) % 360 - 180) * t) % 360


# 材质的色阶：(暗 L, 亮 L, 暗部色相, 亮部色相, 暗部彩度, 亮部彩度)。L 是「很亮」档的明度，别的档按 PRESETS 里的 remap 换算。
# 暗部和亮部色相拉开 45~55°：暗处往紫（h≈300），亮处往品红（h≈350）。
FAMS = {
    "cap":   (.30, .70, 298, 352, .075, .118),     # 菌盖
    "capv":  (.30, .68, 292, 334, .070, .100),     # 偏紫的菌盖（同屏几只换着用，重复的东西要有差别）
    "capp":  (.38, .80, 304, 356, .050, .075),     # 粉白的菌盖（「幽灵」菌）
    "stalk": (.36, .84, 298, 356, .042, .064),     # 菌柄、菌环：淡的紫粉奶色
    "gill":  (.26, .52, 294, 326, .050, .072),     # 菌褶
    "shelf": (.32, .72, 300, 350, .060, .090),     # 层孔菌
    "moss":  (.24, .58, 308, 348, .034, .058),     # 苔丘、岸顶
    "peat":  (.17, .36, 300, 340, .030, .048),     # 岸的剖面（泥炭）
    "bark":  (.22, .50, 286, 322, .018, .032),     # 枯树
    "front": (.10, .22, 298, 326, .028, .046),     # 前景剪影
    "lime":  (.58, .82, 132, 112, .090, .125),     # 发光小菌（全屏唯一的互补色，面积很小）
}

PRESETS = {
    "bright": {    # 很亮 · 雾里的上午
        "title": "很亮 · 雾里的上午",
        "sky": [(0, .740, .046, 306), (60, .772, .048, 316), (120, .815, .048, 332), (160, .852, .046, 346),
                (186, .872, .042, 356)],
        "sun": (96, 62, .07),            # 太阳（屏幕 x, y, 加多少亮）
        "haze": (.85, .038, 336),        # 远处褪向的雾
        "mist": (.82, .036, 326),        # 贴水的雾
        "water_dark": .13,               # 水从地平线往近处暗多少
        "remap": (0.0, 1.0), "cmul": 1.0,
        "glow": (.88, .050, 350),        # 菌褶下沿、孢子的光（比晨的白发 .9~.95 暗）
        "glow_gill": False,
    },
    "mid": {       # 中亮 · 品红黄昏
        "title": "中亮 · 品红黄昏",
        "sky": [(0, .500, .070, 296), (70, .565, .082, 310), (130, .650, .098, 332), (168, .730, .100, 350),
                (186, .775, .090, 4)],
        "sun": (96, 150, .06),
        "haze": (.72, .080, 340),
        "mist": (.66, .070, 326),
        "water_dark": .14,
        "remap": (0.02, 0.80), "cmul": 1.12,
        "glow": (.86, .085, 352),
        "glow_gill": True,
    },
    "glow": {      # 暗夜备选 · 夜光
        "title": "暗夜 · 夜光（备选）",
        "sky": [(0, .200, .050, 292), (80, .240, .060, 300), (140, .300, .070, 314), (186, .360, .074, 326)],
        "sun": (380, 40, .03),
        "haze": (.34, .066, 318),
        "mist": (.33, .060, 316),
        "water_dark": .10,
        "remap": (0.03, 0.55), "cmul": 1.2,
        "glow": (.84, .110, 346),
        "glow_gill": True,
    },
}
PRESET = "bright"     # 写进 art/fungal_claude/ 的那一档（缩略稿以后 Claude 自己挑的，理由见文件头）


class Pal:
    """一档亮度展开成具体的色阶。"""

    def __init__(self, key):
        self.key = key
        self.p = PRESETS[key]
        self._ramps = {}
        self.haze = lch(*self.p["haze"])
        self.mist = lch(*self.p["mist"])
        self.glow = lch(*self.p["glow"])

    def L(self, L):
        a, b = self.p["remap"]
        return a + b * L

    def ramp(self, fam, n=6, dL=0.0, dh=0.0, lo=0.0, hi=1.0):
        """一族材质的 n 档色（暗 -> 亮）。dL / dh：这一只的明度、色相偏一点（同类东西彼此有差别）；lo / hi：只取这一段。"""
        key = (fam, n, round(dL, 3), round(dh, 1), lo, hi)
        if key not in self._ramps:
            L0, L1, h0, h1, C0, C1 = FAMS[fam]
            out = []
            for t in np.linspace(lo, hi, n):
                L = self.L(L0 + (L1 - L0) * t + dL)
                C = (C0 + (C1 - C0) * t) * (self.p["cmul"] if fam != "lime" else 1.0)
                if fam == "lime":
                    L = max(L, L0 + (L1 - L0) * t - 0.1)       # 发光的东西在暗档也亮着
                out.append(lch(L, C, hmix(h0, h1, t) + dh))
            self._ramps[key] = np.array(out, np.uint8)
        return self._ramps[key]

    def sky_at(self, y):
        st = self.p["sky"]
        y = min(y, st[-1][0])
        for (ya, La, Ca, ha), (yb, Lb, Cb, hb) in zip(st, st[1:]):
            if ya <= y <= yb:
                t = (y - ya) / max(1, yb - ya)
                return La + (Lb - La) * t, Ca + (Cb - Ca) * t, hmix(ha, hb, t)
        return st[0][1:]

    def bg(self, y):
        """同一高度的背景色：远层往它褪。地平线附近往雾里走；地平线以下是水。"""
        if y >= HZ:
            return self.water(y)
        c = lch(*self.sky_at(y))
        if y > 120:
            c = mixc(c, self.haze, min(1.0, (y - 120) / 66) * 0.6)
        return c

    def water(self, y):
        """水面第 y 行的底色：倒映高处的天（越近的水倒映越高的天），越近越暗、越往紫偏。"""
        d = max(0, y - HZ)
        L, C, h = self.sky_at(max(0, HZ - 1 - d * 1.6))
        t = min(1.0, d / (H - HZ))
        return lch(L - 0.03 - self.p["water_dark"] * t ** 0.9, C + 0.006 + 0.01 * t, hmix(h, 300, 0.25 + 0.35 * t))


# ================================================================ 噪声 / 小工具

def vnoise2(h, w, sy, sx, rng, wrap=False):
    """值噪声（双线性 + smoothstep），sy / sx 是竖向 / 横向的格子大小。wrap = 横向周期为 w（无缝层用）。"""
    gh = int(h / sy) + 3
    gw = max(1, int(round(w / sx))) if wrap else int(w / sx) + 3
    g = rng.random((gh, gw + 1))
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


def wave1d(n, rng, period, amp=1.0):
    """周期为 n 的平滑起伏（几条正弦叠起来），左右无缝。"""
    xs = np.arange(n)
    v = np.zeros(n)
    for k in range(1, 6):
        f = max(1, int(round(n / period * k)))
        v += rng.uniform(0.3, 1.0) / k * np.sin(2 * np.pi * f * xs / n + rng.uniform(0, 6.28))
    return v / max(1e-6, np.abs(v).max()) * amp


def gsmooth(v, sigma):
    if sigma <= 0:
        return np.asarray(v, float)
    r = int(3 * sigma) + 1
    k = np.exp(-(np.arange(-r, r + 1) / sigma) ** 2 / 2)
    k /= k.sum()
    return np.convolve(np.pad(np.asarray(v, float), r, mode="edge"), k, mode="valid")


def edge_dist(m, kmax=4):
    """每个像素离上 / 下 / 左 / 右轮廓的距离（0 = 贴着轮廓，最多 kmax）。"""
    out = {}
    for name, (dy, dx) in {"t": (-1, 0), "b": (1, 0), "l": (0, -1), "r": (0, 1)}.items():
        d = np.full(m.shape, kmax, np.int16)
        cur = m.copy()
        for k in range(kmax):
            sh = np.zeros_like(m)
            h, w = m.shape
            sh[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)] = \
                m[max(0, dy):h - max(0, -dy), max(0, dx):w - max(0, -dx)]
            edge = cur & ~sh
            d[edge & (d == kmax)] = k
            cur = cur & sh
        out[name] = d
    return out


def grounded(m, wrap=False):
    """只留和最下一行连着的像素（8 连通）：飘着的碎块、孤点都扔掉。"""
    reach = np.zeros_like(m)
    reach[-1] = m[-1]
    while True:
        g = reach.copy()
        g[1:] |= reach[:-1]
        g[:-1] |= reach[1:]
        if wrap:
            g = g | np.roll(g, 1, 1) | np.roll(g, -1, 1)
        else:
            g[:, 1:] |= g[:, :-1].copy()
            g[:, :-1] |= g[:, 1:].copy()
        g &= m
        if (g == reach).all():
            return reach
        reach = g


# ================================================================ 立体（回转体）：菌柄、菌盖、菌环都是「每行一个半径」的回转体

class Body:
    """一块东西的几何：每个像素属于哪一部分（part）、法线、明暗偏移（toff）。最后按光算明暗，分档上色。"""
    STALK, CAP, GILL, RING, SHELF = 1, 2, 3, 4, 5

    def __init__(self, ih, iw):
        self.ih, self.iw = ih, iw
        self.part = np.zeros((ih, iw), np.int8)
        self.n = np.zeros((ih, iw, 3))
        self.n[..., 2] = 1
        self.toff = np.zeros((ih, iw), np.int16)

    def revolve(self, part, ys, cxs, rl, rr, drdy, only_empty=False):
        """一行一行画回转体：第 y 行的中心 cxs、左右半径 rl / rr；法线 = (cosθ, -dr/dy, sinθ)。"""
        for y, cx, a, b, dr in zip(ys, cxs, rl, rr, drdy):
            y = int(y)
            if not 0 <= y < self.ih:
                continue
            x0 = int(np.floor(cx - a + 0.5))
            x1 = int(np.floor(cx + b - 0.5))
            if x1 < x0:
                x0 = x1 = int(np.floor(cx))
            for x in range(max(0, x0), min(self.iw, x1 + 1)):
                if only_empty and self.part[y, x]:
                    continue
                dx = x + 0.5 - cx
                u = dx / (b if dx >= 0 else a) if (b if dx >= 0 else a) > 0.4 else 0.0
                u = float(np.clip(u, -0.97, 0.97))
                v = np.array([u, -dr, np.sqrt(1 - u * u)])
                self.part[y, x] = part
                self.n[y, x] = v / np.linalg.norm(v)
                self.toff[y, x] = 0

    def shade(self, ramps, rng, ambient=0.16, gain=1.0, wobble=0.10, cuts=None, bounce=0.2):
        """按光（左上）算明暗，分档，上色。ramps = {part: 色阶}。返回 RGBA。"""
        lam = ambient + gain * np.clip(((self.n * LIGHT).sum(-1) + 0.15) / 1.15, 0, 1)
        lam = lam + bounce * np.clip((self.n * BOUNCE).sum(-1), 0, 1)       # 水面反上来的光：朝下的面（菌褶、杯底）不死黑
        if wobble:      # 明暗的扰动：菌柄、菌环顺着纤维竖着拉长；菌盖、别的横着拉长（自查 #9：柄上不出「窗户」）
            nv = vnoise2(self.ih, self.iw, 16, 2.5, rng)
            nh = vnoise2(self.ih, self.iw, 4, 9, rng)
            vert = (self.part == Body.STALK) | (self.part == Body.RING)
            lam = lam + (np.where(vert, nv * 0.7, nh) - 0.5) * wobble
        img = np.zeros((self.ih, self.iw, 4), np.uint8)
        for p, rp in ramps.items():
            m = self.part == p
            if not m.any():
                continue
            n = len(rp)
            cu = np.linspace(0.34, 0.98, n - 1) if cuts is None else np.asarray(cuts[:n - 1])
            tone = np.searchsorted(cu, lam) + self.toff
            tone = np.clip(tone, 0, n - 1)
            img[m, :3] = rp[tone[m]]
            img[m, 3] = 255
        return img


def stalk_geom(h_st, r, lean, bulb, rng, wob=0.7):
    """菌柄：从下往上（t 0 = 脚、1 = 顶）的中心偏移和半径。脚是鼓起来的菌托（泡在水里那一截），往上细一点，
    顶上贴着菌盖的地方微微张开。中心按 t^1.7 往一边弯，再加一点慢的摆动（不是尺子画的直柱）。"""
    t = np.linspace(0, 1, h_st)
    off = lean * t ** 1.7 + gsmooth(rng.normal(0, 1, h_st), max(2.0, h_st / 10)) * wob * min(1.0, h_st / 40)
    off = off + rng.uniform(-0.25, 0.25) * abs(lean) * np.sin(np.pi * t) ** 1.5 + rng.uniform(-1, 1) * h_st * 0.012 * np.sin(2 * np.pi * t)
    rad = r * (1.0 + 0.42 * (1 - t) ** 1.6)
    rad = rad + bulb * r * np.exp(-((t * h_st) / max(2.0, r * 2.0)) ** 2)
    rad = rad + 0.35 * r * np.exp(-(((1 - t) * h_st) / 3.0) ** 2)
    return off, rad


def cap_profile(kind, ch, R, rng):
    """菌盖每一行的半径（从顶到边），左右各一套（左右不对称：一边鼓一点、一边塌一点）。"""
    s = (np.arange(ch) + 0.5) / ch
    if kind == "parasol":       # 宽平的伞：中间一个小凸顶，往外很快摊平，边缘往下卷进去一两行
        knob = R * 0.2 * np.sqrt(np.clip(s / 0.22, 0, 1))
        body = R * np.clip((s - 0.12) / 0.88, 0, 1) ** 0.42
        base = np.maximum(knob, body)
        curl = np.clip((s - 0.86) / 0.14, 0, 1)
        base = base - curl * min(2.0, R * 0.05)
    elif kind == "bell":        # 尖钟：顶是圆尖，往下慢慢张开，边沿微微外翻
        mixk = rng.uniform(0.25, 0.75)       # 尖钟和圆钟之间随机（自查第二轮 #3：一排一样的尖三角像帐篷）
        base = R * ((1 - mixk) * s ** 0.62 + mixk * np.sin(np.pi / 2 * s) ** 0.85) + np.clip((s - 0.85) / 0.15, 0, 1) * 0.8
    elif kind == "dome":        # 圆顶（小菌、马勃那样）
        base = R * np.sqrt(np.clip(1 - (1 - s) ** 2, 0, 1))
    elif kind == "chalice":     # 高脚杯：口在上面最宽，往下收进柄
        base = 1.2 + (R - 1.2) * np.sqrt(np.clip(1 - s ** 1.7, 0, 1)) ** 1.3
        base[0] = base[0] - 0.8
    else:
        raise ValueError(kind)
    out = []
    for _ in range(2):
        k = 1 + rng.uniform(-0.07, 0.07) + gsmooth(rng.normal(0, 0.05, ch), 1.5)
        out.append(np.maximum(0.6, base * k))
    return out[0], out[1]


def shroom(kind, h, R, seed, pal, r=2.5, lean=0.0, ch=None, ring=None, cap="cap", detail=2, gill=None,
           tilt=0.0, dL=0.0, dh=0.0, n_cap=6, bulb=0.9, glow=None):
    """一只蘑菇，返回 (RGBA, 脚的 x)。h = 从脚到盖顶的总高；R = 菌盖半径；r = 柄半径；lean = 柄往哪边弯多少像素；
    ring = 菌环在柄的哪里（0 = 顶，1 = 脚），None = 没有；tilt = 菌盖往一边歪（像素，右边往下为正）。
    detail 0 = 远处（3 档、没有纹理）；1 = 加鳞片 / 细纹；2 = 再加柄上的纤维、菌褶的褶线、菌盖下的压暗。"""
    rng = np.random.default_rng(seed)
    ch = int(round(ch if ch is not None else {"parasol": max(3, R * 0.34), "bell": R * 1.25, "dome": R * 0.75,
                                              "chalice": R * 0.95}[kind]))
    g = 0 if kind == "chalice" else int(round(gill if gill is not None else max(1, R * (0.14 if kind == "parasol" else 0.1))))
    pad = 3
    iw = int(2 * (R * 1.1 + abs(lean)) + 2 * pad + 4)
    ih = int(h) + abs(int(round(tilt))) + 2
    base_row = ih - 1
    top = base_row - int(h) + 1
    rim = top + ch                           # 菌盖下沿（下一行开始是菌褶）
    st_top = rim + max(0, g // 2)            # 柄从这里开始往下
    h_st = base_row - st_top + 1
    off, rad = stalk_geom(h_st, r, lean, bulb if detail else 0.4, rng)
    cx_foot = iw / 2 - lean / 2
    ys_st = np.arange(base_row, st_top - 1, -1)          # 从脚往上
    cxs_st = cx_foot + off
    cx_cap = cxs_st[-1]
    B = Body(ih, iw)
    # 菌褶：盖下面一圈，贴柄处最厚、到盖边变薄（往上收进盖里）
    RL, RR = cap_profile(kind, ch, R, rng)
    if g > 0:
        for y in range(rim, rim + g + 1):
            d = y - rim
            for x in range(iw):
                u = (x + 0.5 - cx_cap) / (RR[-1] if x + 0.5 >= cx_cap else RL[-1])
                if abs(u) < 1.0 and d <= g * np.sqrt(max(0.0, 1 - u * u)) ** 1.6 + 0.3:      # 拱形：贴柄厚、往盖边收薄（自查 #1）
                    B.part[y, x] = Body.GILL
                    B.n[y, x] = (0, 0.6, 0.8)
    # 菌柄
    drdy = -np.gradient(rad)            # 往上（y 变小）半径变化 → 换成对 y 的导数
    B.revolve(Body.STALK, ys_st, cxs_st, rad, rad, -drdy)
    # 菌环：柄上半截挂下来的一圈「裙子」：上沿贴着柄（在自己的影子里），往下张开；下沿是一道往下弯的弧
    # （侧面看见的是裙摆前面那半圈），弧上参差地破几处；裙上几道竖的褶（暗一档）。
    if ring is not None and h_st > 12:
        k0 = int(h_st * (1 - ring))
        ln = int(np.clip(r * 1.5 + 2, 3, 12))
        fl = r * 0.75 + 1.0
        cx_r = cxs_st[k0]
        top_y = ys_st[k0]
        hem = {}
        for j in range(ln + 3):
            i = k0 - j
            if not 0 <= i < h_st:
                break
            y = int(ys_st[i])
            rr_ = rad[i] + 0.5 + fl * (min(j, ln - 1) / max(1, ln - 1)) ** 1.5
            for x in range(int(np.floor(cxs_st[i] - rr_ + 0.5)), int(np.floor(cxs_st[i] + rr_ - 0.5)) + 1):
                if not 0 <= x < iw:
                    continue
                u = float(np.clip((x + 0.5 - cxs_st[i]) / rr_, -0.97, 0.97))
                drop = ln - 1 + int(round(3.2 * (1 - u * u) * min(1.0, r / 2.5)))       # 下沿往下弯
                if j > drop:
                    continue
                if j == drop and rng.random() < 0.3:                                    # 下沿破几处
                    continue
                v = np.array([u, -0.5 if j < ln - 1 else 0.3, np.sqrt(1 - u * u)])
                B.part[y, x] = Body.RING
                B.n[y, x] = v / np.linalg.norm(v)
                B.toff[y, x] = -1 if j == 0 else 0
                hem[x] = max(hem.get(x, 0), y)
        for x, yb in hem.items():                     # 裙摆最下一行：翻进去的那一圈在影子里，暗一档
            if detail >= 1 and B.part[yb, x] == Body.RING and abs(x + 0.5 - cx_r) < (rad[k0] + fl) * 0.85:
                B.toff[yb, x] -= 1
        if detail >= 2 and hem:                       # 竖褶：几列暗一档（不等距）
            xs_ = sorted(hem)
            for x in xs_[1:-1]:
                if rng.random() < 0.22:
                    for y in range(int(top_y) + 1, hem[x] + 1):
                        if 0 <= y < ih and B.part[y, x] == Body.RING:
                            B.toff[y, x] -= 1
        for x, yb in hem.items():                     # 裙下 2 行的柄压暗（裙的影子）
            for dy in (1, 2):
                if yb + dy < ih and B.part[yb + dy, x] == Body.STALK:
                    B.toff[yb + dy, x] -= 1
    # 菌盖
    ys_cap = np.arange(top, rim)
    drl, drr = np.gradient(RL), np.gradient(RR)
    tip = rng.uniform(-0.3, 0.3) * R if kind == "bell" else 0.0         # 钟的尖歪向一边
    for i, (y, a, b, da, db) in enumerate(zip(ys_cap, RL, RR, drl, drr)):
        sc = 1 - (i + 0.5) / max(1, len(ys_cap))
        B.revolve(Body.CAP, [y], [cx_cap + tip * sc ** 2], [a], [b], [0.5 * (da + db) * 1.0])
    capm = B.part == Body.CAP
    # 菌盖下面那截柄：被盖挡住光，压暗（盖越大压得越长）
    if detail >= 1:
        under = int(round(1 + R * 0.28))
        for y in range(st_top, min(ih, st_top + under * 2)):
            k = 2 if y - st_top < under * 0.55 else 1
            row = B.part[y] == Body.STALK
            B.toff[y, row] -= k if detail >= 2 else 1
    # 纹理
    if detail >= 1:
        _cap_texture(B, kind, top, rim, cx_cap, RL, RR, rng, detail)
    if detail >= 2:
        _stalk_texture(B, rng, kind)
    if g > 0:
        _gills(B, rim, g, cx_cap, rng, detail)
    # 盖歪：右边往下（tilt>0）或往上，按列错开（整列一起挪，形状不变形）
    if tilt:
        capish = (B.part == Body.CAP) | (B.part == Body.GILL)
        newp, newn, newt = B.part.copy(), B.n.copy(), B.toff.copy()
        cols = np.nonzero(capish.any(0))[0]
        for x in cols:
            sh = int(round(tilt * (x + 0.5 - cx_cap) / max(1, R)))
            if sh == 0:
                continue
            ysx = np.nonzero(capish[:, x])[0]
            newp[ysx, x] = 0
            for y in ysx:
                yy = y + sh
                if 0 <= yy < ih and newp[yy, x] in (0, Body.STALK) or (0 <= yy < ih and capish[yy, x]):
                    newp[yy, x] = B.part[y, x]
                    newn[yy, x] = B.n[y, x]
                    newt[yy, x] = B.toff[y, x]
            # 往下挪留下的空：如果原来是柄就还给柄
            for y in ysx:
                if newp[y, x] == 0 and abs(x + 0.5 - cx_cap) <= r + 0.5 and y >= rim:
                    newp[y, x] = Body.STALK
        B.part, B.n, B.toff = newp, newn, newt
    ncap = n_cap if detail >= 1 else 3
    lo = 0.0 if detail else 0.25
    hi = 1.0 if detail else 0.8
    ramps = {Body.CAP: pal.ramp(cap, ncap, dL, dh, lo, hi),
             Body.STALK: pal.ramp("stalk", 5 if detail else 3, dL * 0.6, dh * 0.5, lo, hi),
             Body.RING: pal.ramp("stalk", 5 if detail else 3, dL * 0.6 + 0.02, dh * 0.5, lo, hi),
             Body.GILL: pal.ramp("gill", 4 if detail else 2, dL * 0.5, dh * 0.5)}
    ch_k = kind == "chalice"      # 杯菌朝下的杯身：接水面反光（自查 #2）
    img = B.shade(ramps, rng, wobble=0.10 if detail >= 1 else 0.0, ambient=0.26 if ch_k else 0.16,
                  bounce=0.36 if ch_k else 0.2)
    # 菌褶下沿的光（夜光、黄昏两档才亮；很亮那档只比褶亮一档，读成受了水面反光）
    if g > 0 and detail >= 1:
        gm = B.part == Body.GILL
        lip = gm & ~np.vstack([gm[1:], np.zeros((1, iw), bool)])
        glow_on = pal.p["glow_gill"] if glow is None else glow
        g4 = pal.ramp("gill", 4, dL * 0.5, dh * 0.5)[3]
        gl = np.array(mixc(pal.glow, g4, 0.5) if glow_on else g4, np.uint8)
        brk = vnoise2(1, iw, 1, 9, rng)[0] > 0.55     # 只亮几段（长短不一），中间断开的也是一大段（自查 #1）
        ys, xs = np.nonzero(lip)
        for y, x in zip(ys, xs):
            if not brk[x]:
                img[y, x, :3] = gl
    m = img[..., 3] > 0
    img[~grounded(m)] = 0
    return img, cx_foot


def _cap_texture(B, kind, top, rim, cx, RL, RR, rng, detail):
    """菌盖上的东西：伞菌 = 中间凸顶深一档 + 散开的鳞片（2~3 像素的小横块，越往边越稀）；钟菌 / 杯菌 = 从顶往下的几道细纹（断续、长短不一）；
    圆顶 = 几颗亮一档的小疣。都只差一档。"""
    ch = rim - top
    capm = B.part == Body.CAP
    if kind == "parasol":
        kn = max(1, int(round(ch * 0.25)))
        for y in range(top, top + kn + 1):
            B.toff[y, capm[y]] -= 1
        n = int(max(2, (RL[-1] + RR[-1]) * 0.1))
        for _ in range(n):
            s = rng.uniform(0.15, 0.7) ** 1.6
            y = int(top + 1 + s * (ch - 2))
            side = rng.choice([-1, 1])
            rad = (RR if side > 0 else RL)[min(ch - 1, y - top)]
            x = int(cx + side * rng.uniform(0.05, 0.6) ** 1.4 * rad)
            ln = int(rng.integers(1, 4))
            for k in range(ln):
                xx = x + k
                if 0 <= y < B.ih and 0 <= xx < B.iw and capm[y, xx]:
                    B.toff[y, xx] -= 1
            if rng.random() < 0.5 and y + 1 < B.ih and capm[y + 1, x + 1 if ln > 2 else x]:
                B.toff[y + 1, x + (1 if ln > 2 else 0)] -= 1
    elif kind in ("bell", "chalice"):
        if kind == "bell":
            n = int(max(2, (RL[-1] + RR[-1] + 2) * 0.35))
        else:
            n = int(np.clip((RL[0] + RR[0]) * 0.1, 2, 4))
        fr = np.sort(rng.uniform(-0.75, 0.75, n))
        for frac in fr:
            if kind == "bell":
                y0, y1 = top + int(ch * rng.uniform(0.2, 0.45)), rim - int(rng.integers(0, 3))
            else:              # 杯菌：顺着杯身的连续长纹，从杯口下 2 行画到杯身三分之二（自查 #2）
                y0, y1 = top + 2, top + int(ch * rng.uniform(0.5, 0.7))
            px = None
            for y in range(y0, y1):
                i = y - top
                rad = (RR if frac > 0 else RL)[i] * (0.9 if kind == "chalice" else 1.0)
                x = int(round(cx + frac * rad))
                if px is not None and abs(x - px) > 1:        # 斜着跳格时补上，保证是一条连续的线
                    for xx in range(min(x, px) + 1, max(x, px)):
                        if capm[y, xx]:
                            B.toff[y, xx] -= 1
                if 0 <= x < B.iw and capm[y, x] and (kind == "chalice" or rng.random() < 0.85):
                    B.toff[y, x] -= 1
                px = x
        if kind == "chalice":       # 杯口一圈亮边（看见杯沿的那一点点里面）
            row = capm[top]
            B.toff[top, row] += 2
            if top + 1 < B.ih:
                B.toff[top + 1, capm[top + 1]] += 1
    elif kind == "dome":
        for _ in range(int(max(1, (RL[-1] + RR[-1]) * 0.25))):
            y = int(top + rng.uniform(0.15, 0.7) * ch)
            x = int(cx + rng.uniform(-0.7, 0.7) * RR[-1])
            if 0 <= y < B.ih and 0 <= x < B.iw and capm[y, x]:
                B.toff[y, x] += 1
    # 菌盖最下一行（往里卷的边）暗一档
    if rim - 1 >= 0:
        B.toff[rim - 1, capm[rim - 1]] -= 1


def _stalk_texture(B, rng, kind):
    """柄上的纤维：又高又窄的噪声里挑出几条长长的、断续的竖纹，暗一档（试过「蛇皮」斜纹：读成石柱上的裂缝，去掉了）。"""
    st = B.part == Body.STALK
    if not st.any():
        return
    nz = vnoise2(B.ih, B.iw, 22, 1.3, rng)
    B.toff[st & (nz > 0.86)] -= 1


def _gills(B, rim, g, cx, rng, detail):
    """菌褶：一片片从柄往外放射的褶，侧面看是一道道往外斜的细线（暗一档），间距不等、有长有短。"""
    gm = B.part == Body.GILL
    if not gm.any() or detail < 2:
        return
    ys, xs = np.nonzero(gm)
    fy = rim - g * 3.0                        # 放射的中心在盖里面
    ang = np.arctan2(xs + 0.5 - cx, ys - fy)
    # 按角度分片：间距随机（不是等距）
    cuts = np.cumsum(rng.uniform(0.05, 0.24, 80)) - 5.0
    idx = np.searchsorted(cuts, ang)
    lip = ~np.vstack([gm[1:], np.zeros((1, gm.shape[1]), bool)])[ys, xs]
    lip2 = ~np.vstack([gm[2:], np.zeros((2, gm.shape[1]), bool)])[ys, xs]
    dark = (idx % 2 == 0) & ~lip & ~lip2
    B.toff[ys[dark], xs[dark]] -= 1


# ================================================================ 别的东西

def cluster(n, hmin, hmax, seed, pal, spread=7, detail=2, cap="capv", kind="bell"):
    """钟形菌丛：一个底座上斜着长出 n 根细柄（外面的往外歪，高的在后面），盖的大小、颜色彼此不一样。返回 (RGBA, 脚的 x)。"""
    rng = np.random.default_rng(seed)
    hs = sorted(rng.uniform(hmin, hmax, n), reverse=True)
    iw = int(spread * 2 + hmax * 0.9 + 20)
    ih = int(hmax) + 4
    out = np.zeros((ih, iw, 4), np.uint8)
    cx = iw / 2
    for i, hh in enumerate(hs):
        side = (-1) ** i * (0.3 + 0.7 * i / max(1, n - 1))
        fx = cx + side * spread * 0.6 + rng.uniform(-1, 1)
        R = float(np.clip(hh * rng.uniform(0.12, 0.17), 2.0, 12))
        img, foot = shroom(kind, hh, R, seed * 31 + i, pal, r=max(0.8, hh * 0.022), lean=side * hh * rng.uniform(0.15, 0.3),
                           cap=cap, detail=detail, dL=rng.uniform(-0.04, 0.05), dh=rng.uniform(-8, 8), bulb=0.4,
                           tilt=side * rng.uniform(0, 2))
        x0 = int(round(fx - foot))
        y0 = ih - img.shape[0]
        _over(out, img, x0, y0)
    return out, cx


def _over(dst, src, x0, y0):
    """把 src 贴进 dst（不透明的盖上去，超出边界的剪掉）。"""
    h, w = src.shape[:2]
    H_, W_ = dst.shape[:2]
    xa, ya = max(0, x0), max(0, y0)
    xb, yb = min(W_, x0 + w), min(H_, y0 + h)
    if xa >= xb or ya >= yb:
        return
    s = src[ya - y0:yb - y0, xa - x0:xb - x0]
    m = s[..., 3] > 0
    dst[ya:yb, xa:xb][m] = s[m]


def hummock(w, h, seed, pal, detail=2, fam="moss"):
    """苔丘：低矮、不对称的一团（左边缓、右边陡或反过来），顶上一行受光、往下暗，贴水的 1~2 行最暗（湿的）；
    顶边有几处 1~2 像素的小苔簇鼓起来。"""
    rng = np.random.default_rng(seed)
    iw, ih = int(w) + 4, int(h * 1.5) + 3
    X = np.arange(iw)
    u = (X - iw / 2 + rng.uniform(-0.15, 0.15) * w) / (w / 2)
    sk = rng.uniform(0.6, 1.6)
    prof = h * np.clip(1 - np.abs(u) ** 2, 0, 1) ** (0.5 * sk)          # 圆的土包（不是尖的）
    wgt = np.clip(prof / max(1.0, h) * 3, 0, 1)                          # 鼓包、起伏只长在土包身上，边上平滑地收掉（不出竖的直边）
    prof += gsmooth(rng.normal(0, 0.6, iw), 1.2) * wgt
    for _ in range(int(rng.integers(2, 4))):          # 几个大小不一的鼓包（自查 #5：顶不是平的）
        bx, bw = rng.uniform(0.2, 0.8) * iw, rng.uniform(0.1, 0.22) * w
        prof += rng.uniform(0.15, 0.4) * h * np.exp(-((X - bx) / bw) ** 2) * wgt
    top = np.clip(np.round(ih - 1 - prof), 1, ih - 1).astype(int)     # 鼓包高过画布时夹住（负数下标会从底下切，出竖的直边）
    m = np.zeros((ih, iw), bool)
    for x in range(iw):
        if prof[x] > 0.4:
            m[top[x]:, x] = True
    if detail >= 1:
        for _ in range(int(w / 7)):         # 小苔簇
            x = int(rng.integers(2, iw - 2))
            if m[:, x].any():
                t = np.nonzero(m[:, x])[0][0]
                if t > 0:
                    m[t - 1, x] = True
                    if rng.random() < 0.4 and t > 1:
                        m[t - 2, x] = True
    m = grounded(m)
    rp = pal.ramp(fam, 5 if detail else 3)
    sprouts = []
    if detail >= 1 and w >= 24:                # 苔丘顶上冒出的一两只小菌（柄 1 像素，盖 3~5 宽）
        for _ in range(int(rng.integers(1, 3))):
            x = int(rng.uniform(0.25, 0.75) * iw)
            col = np.nonzero(m[:, x])[0]
            if len(col):
                sprouts.append((x, col[0], int(rng.integers(2, 5)), int(rng.integers(1, 3))))
    e = edge_dist(m, 4)
    tone = np.full(m.shape, 2)
    tone[(e["t"] == 0)] = 4 if detail else 2
    tone[(e["t"] == 1)] = 3 if detail else 2
    slope = np.gradient(top.astype(float))
    for x in range(iw):                    # 朝右下的坡（背光）暗一档
        if slope[x] > 0.3:
            tone[:, x] -= 1
    tone[(e["t"] >= 3)] = 1
    tone[-2:] = 0
    tone = np.clip(tone, 0, len(rp) - 1)
    img = np.zeros((ih, iw, 4), np.uint8)
    img[m, :3] = rp[tone[m]]
    img[m, 3] = 255
    if sprouts:
        pad = 8
        big = np.zeros((ih + pad, iw, 4), np.uint8)
        big[pad:] = img
        cr = pal.ramp("capp", 4, -0.04)
        sr = pal.ramp("stalk", 4, -0.05)
        for x, t, hh, cw in sprouts:
            t += pad
            for y in range(t - hh, t):
                big[y, x] = tuple(sr[2]) + (255,)
            for dx in range(-cw, cw + 1):
                if 0 <= x + dx < iw:
                    big[t - hh - 1, x + dx] = tuple(cr[2 if dx <= 0 else 1]) + (255,)
            big[t - hh - 2, x] = tuple(cr[3]) + (255,)
            if cw > 1:
                big[t - hh - 2, x - 1] = tuple(cr[3]) + (255,)
        img = big
    return img, iw / 2


def snag(h, seed, pal, detail=2, brackets=3, r=1.8):
    """枯树：一根往上收细、断了顶的干（顶上是参差的断口），几根短的枯枝往上斜伸，枝头折断；干上一级级长着层孔菌。
    它比旁边的蘑菇矮得多：「比树还高」靠它读出来。"""
    rng = np.random.default_rng(seed)
    iw, ih = int(h * 0.9) + 12, int(h) + 2
    B = Body(ih, iw)
    base = ih - 1
    cx0 = iw / 2
    t = np.linspace(0, 1, int(h))
    off = gsmooth(rng.normal(0, 1, int(h)), 4) * 1.2 + rng.uniform(-1, 1) * 3 * t ** 1.5
    rad = r * (1.0 - 0.45 * t) + 1.4 * np.exp(-(t * h / 3) ** 2)
    ys = base - np.arange(int(h))
    B.revolve(Body.STALK, ys, cx0 + off, rad, rad, np.gradient(rad) * 0.5)
    topy = int(ys[-1])
    for x in range(iw):                     # 断口：顶上 1~3 行参差
        k = int(rng.integers(0, 3))
        B.part[topy:topy + k, x] = np.where(B.part[topy:topy + k, x] == Body.STALK, 0, B.part[topy:topy + k, x])
    # 枯枝（1 像素宽，斜着走时补一格，保证边相邻）
    for i in range(int(rng.integers(2, 5))):
        j = int(rng.uniform(0.35, 0.85) * h)
        y, x = float(base - j), float(cx0 + off[j])
        sgn = rng.choice([-1, 1])
        ang = np.radians(rng.uniform(25, 60))
        ln = rng.uniform(0.18, 0.4) * h
        px, py = int(round(x)), int(round(y))
        for s in range(int(ln)):
            x += sgn * np.cos(ang)
            y -= np.sin(ang)
            ang += rng.uniform(-0.15, 0.1)
            nx, ny = int(round(x)), int(round(y))
            if 0 <= ny < ih and 0 <= nx < iw:
                if nx != px and ny != py and 0 <= py < ih:
                    B.part[ny, px] = Body.STALK
                    B.n[ny, px] = (sgn * -0.3, -0.6, 0.7)
                B.part[ny, nx] = Body.STALK
                B.n[ny, nx] = (sgn * -0.3, -0.6, 0.7)
            px, py = nx, ny
    # 层孔菌：贴在干的一侧，一级级往上（2~4 片，上小下大）
    shelf_rows = []
    if brackets and detail >= 1:
        side = rng.choice([-1, 1])
        j = int(rng.uniform(0.12, 0.3) * h)
        for k in range(brackets):
            jj = j + k * int(rng.integers(4, 7))
            if jj >= len(off) - 3:
                break
            y = base - jj
            xe = cx0 + off[jj] + side * rad[jj]
            sw = max(2.0, (brackets - k) * 1.3 + rng.uniform(0, 1.5))
            sh = 2 if sw < 4 else 3
            for dy in range(sh):
                half = sw * np.sqrt(max(0, 1 - ((dy - 0.3) / sh) ** 2))
                for dx in range(int(np.ceil(half)) + 1):
                    xx = int(round(xe + side * dx))
                    if 0 <= y + dy < ih and 0 <= xx < iw:
                        B.part[y + dy, xx] = Body.SHELF
                        B.n[y + dy, xx] = (side * 0.2, -0.8 if dy == 0 else 0.5, 0.6)
            shelf_rows.append(y)
            side = side if rng.random() < 0.7 else -side
    ramps = {Body.STALK: pal.ramp("bark", 4 if detail else 2), Body.SHELF: pal.ramp("shelf", 4 if detail else 2)}
    img = B.shade(ramps, rng, wobble=0.06)
    m = img[..., 3] > 0
    img[~grounded(m)] = 0
    return img, cx0


def puffball(w, h, seed, pal):
    """马勃：一颗扁圆的球，压在地上（底下平），左上亮、右下暗，顶上一个小口，身上几颗亮一档的小疣。"""
    rng = np.random.default_rng(seed)
    iw, ih = int(w) + 2, int(h) + 1
    B = Body(ih, iw)
    ys = np.arange(ih - 1, -1, -1)
    s = (ih - 1 - ys) / max(1, ih - 1)              # 0 = 底，1 = 顶
    rad = (w / 2) * np.sqrt(np.clip(1 - ((s - 0.42) / 0.6) ** 2, 0.05, 1))
    B.revolve(Body.CAP, ys, np.full(ih, iw / 2 + rng.uniform(-0.5, 0.5)), rad, rad * rng.uniform(0.9, 1.05),
              -np.gradient(rad) * 1.2)
    for _ in range(int(w * 0.3)):
        y, x = int(rng.integers(1, ih - 2)), int(rng.integers(1, iw - 1))
        if B.part[y, x]:
            B.toff[y, x] += 1
    if ih > 4:
        x = int(iw / 2 + rng.uniform(-1, 1))
        if B.part[0, x]:
            B.toff[0, x] -= 2
    B.toff[-1, :] -= 1
    img = B.shade({Body.CAP: pal.ramp("capp", 5, -0.03, 6)}, rng, wobble=0.05)
    return img, iw / 2


def lime_buttons(n, seed, pal):
    """发光的黄绿小菌：3~6 只小圆顶，高 3~7 像素，柄 1 像素，挤在一起；盖亮、柄是暗的紫。全屏唯一的互补色。"""
    rng = np.random.default_rng(seed)
    iw, ih = n * 4 + 6, 9
    img = np.zeros((ih, iw, 4), np.uint8)
    lr = pal.ramp("lime", 3)
    st = pal.ramp("stalk", 4)
    for i in range(n):
        x = int(3 + i * 3.6 + rng.uniform(-1, 1))
        hh = int(rng.integers(3, 8))
        for y in range(ih - hh + 1, ih):
            img[y, x] = tuple(st[1 if y > ih - 3 else 2]) + (255,)
        cw = int(rng.integers(1, 3))
        yc = ih - hh
        for dx in range(-cw, cw + 1):
            if 0 <= x + dx < iw:
                img[yc, x + dx] = tuple(lr[2 if dx <= 0 else 1]) + (255,)
        if cw >= 1 and yc - 1 >= 0:
            img[yc - 1, x] = tuple(lr[2]) + (255,)
            if 0 <= x - 1:
                img[yc - 1, x - 1] = tuple(lr[2]) + (255,) if rng.random() < 0.5 else img[yc - 1, x - 1]
        if yc + 1 < ih:
            for dx in (-cw, cw):
                if 0 <= x + dx < iw and img[yc + 1, x + dx, 3] == 0 and rng.random() < 0.5:
                    img[yc + 1, x + dx] = tuple(lr[0]) + (255,)
    return img, iw / 2


def fallen_stalk(ln, thick, seed, pal):
    """倒下的菌柄：一根横躺的圆柱（上亮下暗，一头粗一头细、断口那头参差），身上长着几片层孔菌和一簇发光小菌。"""
    rng = np.random.default_rng(seed)
    iw, ih = int(ln) + 8, int(thick) + 12
    B = Body(ih, iw)
    xs = np.arange(4, 4 + int(ln))
    t = (xs - 4) / ln
    rad = thick / 2 * (1.0 - 0.38 * t) + gsmooth(rng.normal(0, 0.4, len(xs)), 3)
    rad[-5:] *= np.sqrt(np.linspace(1.0, 0.3, 5))           # 细的那头收圆（自查第二轮 #2：两头都是方的）
    cy = ih - 1 - rad[0] + 1.2 - 3.0 * t ** 1.4 - 1.2 * np.sin(np.pi * t)    # 躺得有一点斜（细头翘起来）、中间微微拱
    for x, c, rr in zip(xs, cy, rad):
        for y in range(int(np.floor(c - rr + 0.5)), int(np.floor(c + rr - 0.5)) + 1):
            if 0 <= y < ih:
                u = float(np.clip((y + 0.5 - c) / rr, -0.97, 0.97))
                B.part[y, x] = Body.STALK
                v = np.array([0.0, u, np.sqrt(1 - u * u)])
                B.n[y, x] = v
    nz = vnoise2(ih, iw, 1.0, 5, rng)            # 纤维：横向的、短的断续暗纹（很少，不读成木板）
    B.toff[(B.part == Body.STALK) & (nz > 0.9)] -= 1
    # 层孔菌
    for k in range(3):
        x = int(xs[0] + rng.uniform(0.2, 0.8) * ln)
        tp = np.nonzero(B.part[:, x])[0]
        if len(tp) == 0:
            continue
        y = int(tp[0] + rng.uniform(0.3, 0.6) * len(tp))
        sw = int(rng.integers(3, 6))
        for dy in range(2):
            for dx in range(-sw + dy, sw - dy + 1):
                xx = x + dx
                if 0 <= xx < iw and 0 <= y + dy < ih:
                    B.part[y + dy, xx] = Body.SHELF
                    B.n[y + dy, xx] = (0, -0.8 if dy == 0 else 0.6, 0.6)
                    B.toff[y + dy, xx] = 0
    # 粗的那头是断面：淡色的菌肉（椭圆，比柄亮），外圈一行暗边；顶上压一层苔（几段，上沿亮）（自查 #8）
    x_end = xs[0]
    c0, r0 = cy[0], rad[0]
    for y in range(ih):
        dyy = (y + 0.5 - c0) / r0
        if abs(dyy) < 1:
            half = 2.6 * np.sqrt(1 - dyy * dyy)
            for x in range(int(x_end - half), int(x_end + half * 0.4) + 1):
                if 0 <= x < iw:
                    B.part[y, x] = Body.CAP
                    B.n[y, x] = (-0.9, 0.0, 0.45)
                    B.toff[y, x] = 0
    capm = B.part == Body.CAP
    e = edge_dist(capm, 2)
    B.toff[capm & ((e["r"] == 0) | (e["t"] == 0) | (e["b"] == 0))] = -2
    for y in range(int(c0 - r0 * 0.35), int(c0 + r0 * 0.35) + 1):     # 菌柄是空心的：断面中间一个暗的小洞
        for x in (x_end - 1, x_end):
            if 0 <= y < ih and capm[y, x]:
                B.toff[y, x] = -3
    mossy = np.zeros((ih, iw), bool)
    mn = vnoise2(1, iw, 1, 10, rng)[0]
    for x in xs[2:-6]:
        col = np.nonzero(B.part[:, x] == Body.STALK)[0]
        if len(col) and mn[x] > 0.45:
            mossy[col[0]:col[0] + (2 if mn[x] > 0.7 else 1), x] = True
    img = B.shade({Body.STALK: pal.ramp("stalk", 5, -0.06, -6), Body.SHELF: pal.ramp("shelf", 4),
                   Body.CAP: pal.ramp("stalk", 5, 0.08, 4)}, rng, wobble=0.06)
    mo = pal.ramp("moss", 5, 0.04)
    for y, x in zip(*np.nonzero(mossy)):
        top_ = y == 0 or not mossy[y - 1, x]
        img[y, x, :3] = mo[4 if top_ else 2]
    m = img[..., 3] > 0
    img[~grounded(m)] = 0
    return img, iw / 2


# ================================================================ 图层

class Layer:
    """一层图：RGBA 数组，贴东西时左右绕回（无缝）。"""

    def __init__(self, w=W, h=H):
        self.a = np.zeros((h, w, 4), np.uint8)

    def paste(self, img, x, y, wrap=True):
        h, w = img.shape[:2]
        H_, W_ = self.a.shape[:2]
        for px in ([x - W_, x, x + W_] if wrap else [x]):
            x0, y0 = max(0, px), max(0, y)
            x1, y1 = min(W_, px + w), min(H_, y + h)
            if x0 >= x1 or y0 >= y1:
                continue
            src = img[y0 - y:y1 - y, x0 - px:x1 - px]
            mm = src[..., 3] > 0
            self.a[y0:y1, x0:x1][mm] = src[mm]

    def place(self, img_foot, x, base):
        """把一块东西的脚（底边上 foot 那一点）放在 (x, base)：base = 它最下一行。"""
        img, foot = img_foot
        self.paste(img, int(round(x - foot)), int(base) - img.shape[0] + 1)

    def save(self, name):
        Image.fromarray(self.a).save(OUT / f"{name}.png")

    def hum(self, img_foot, x, wl):
        """放一个苔丘（最下一行贴着水面 wl-1），记下它每列的顶：后面放的蘑菇从这个顶上长出来。"""
        if not hasattr(self, "top"):
            self.top = np.full(W, wl - 1)
        img, foot = img_foot
        x0 = int(round(x - foot))
        self.place(img_foot, x, wl - 1)
        m = img[..., 3] > 0
        for i in range(img.shape[1]):
            if m[:, i].any():
                t = wl - 1 - img.shape[0] + 1 + int(np.nonzero(m[:, i])[0][0])
                xx = (x0 + i) % W
                self.top[xx] = min(self.top[xx], t)

    def stand(self, img_foot, x, wl, sink=2):
        """放一只蘑菇 / 一棵枯树：脚在苔丘顶往下 sink 行（插进苔里）；没有苔丘就立在水里（最下一行 = wl-1，贴着水面）。"""
        top = getattr(self, "top", np.full(W, wl - 1))
        base = min(wl - 1, int(top[int(round(x)) % W]) + sink)
        self.place(img_foot, x, base)


def tint(lay, target_of_y, t_of_y, steps=6, y_lo=0, y_hi=H, only=None, wob=2.5, seed=0):
    """把一层的像素往 target(y) 推 t(y)（t 量化成 steps 档，颜色数不炸）。远层的空气透视、贴水的雾都用它。
    档和档的交界随 x 上下起伏 ±wob 行（按横向的平滑噪声，查 t(y + 偏移)）：不然每一档的边是一整行，压在宽的东西上就是一条
    横贯的直线（自查第二轮：中景苔丘贴水那一行比上一行亮一大截）。试过直接给 t 加噪声：同一行里相邻两列差一档，
    菌盖里出竖的接缝，不行。"""
    a = lay.a
    W_ = a.shape[1]
    mm = a[..., 3] > 0 if only is None else only
    off = np.round((vnoise2(1, W_, 1, 30, np.random.default_rng(900 + seed), wrap=True)[0] - 0.5) * 2 * wob).astype(int)
    for y in range(y_lo, y_hi):
        row = mm[y]
        if not row.any():
            continue
        tg = lab_of(np.array(target_of_y(y), np.uint8))
        for o in np.unique(off[row]):
            sel = row & (off == o)
            t = round(float(np.clip(t_of_y(y + o), 0, 1)) * steps) / steps
            if t <= 0:
                continue
            lab = lab_of(a[y, sel, :3])
            a[y, sel, :3] = oklab_to_srgb(lab + (tg - lab) * t)


def ramp01(y, y0, y1):
    return float(np.clip((y - y0) / max(1, y1 - y0), 0, 1))


def reflect(lay, pal, wl, fade0, fade1, seed, amp=1.6, gaps=0.25, wl_of_x=None, dark=0.03):
    """倒影：把这一层水面以上的东西按水面上下翻过来，画在水面以下（不透明）。
    每行左右错开 0~amp 像素（越往下错得越多，按慢的正弦 + 噪声，不是规律的锯齿）；越往下越往水色褪（fade0 → fade1，分档）；
    水纹打断：一段段长短不一的横向缺口（随机长度、随机位置，不是等距的虚线），越往下越多。
    wl_of_x：每列一个水面（主层的岸）。贴着水面的第一行，东西底下那一截画一道湿亮线（往两边各多出 1~2 像素，接触水的一圈）。"""
    rng = np.random.default_rng(seed)
    a = lay.a
    src = a.copy()
    wlx = np.full(W, wl, int) if wl_of_x is None else np.asarray(wl_of_x, int)
    gapn = vnoise2(H, W, 1.0, 22, rng, wrap=True)
    ph = rng.uniform(0, 6.28)
    lab_src = lab_of(src[..., :3])
    out = a.copy()
    wlmin = int(wlx.min())
    for y in range(wlmin, H):
        cols = np.nonzero(wlx <= y)[0]
        if len(cols) == 0:
            continue
        d = y - wlx[cols]
        sy = wlx[cols] - 1 - d
        ok = sy >= 0
        amp_y = np.minimum(amp, 0.2 + d * 0.07)
        dx = np.round(amp_y * np.sin(y * 0.9 + ph + cols * 0.0) * np.sin(y * 0.23 + 1.3)).astype(int)
        sx = (cols + dx) % W
        cols, sy, sx, d = cols[ok], sy[ok], sx[ok], d[ok]
        has = (src[sy, sx, 3] > 0) & (a[y, cols, 3] == 0)
        gap = gapn[y, cols] > (1.0 - gaps * np.clip(d / 30, 0.15, 1.0))
        has &= ~gap | (d < 2)
        cols, sy, sx, d = cols[has], sy[has], sx[has], d[has]
        if len(cols) == 0:
            continue
        L = np.asarray(cols)
        wc = lab_of(np.array(pal.water(y), np.uint8))
        f = fade0 + (fade1 - fade0) * np.clip(d / 50, 0, 1)
        f = np.round(f * 5) / 5
        lab = lab_src[sy, sx] + (wc[None] - lab_src[sy, sx]) * f[:, None]
        lab[:, 0] -= dark
        out[y, L, :3] = oklab_to_srgb(lab)
        out[y, L, 3] = 255
    _despeckle_rows(out, wlmin)
    # 湿亮线：东西接触水面的那一行（水面第一行）。细的接触（菌柄脚、枯树脚，≤14 像素）整段画、两边各多 1 像素；
    # 宽的（苔丘）只在两头各留 2~4 像素、中间偶尔一小段（自查第二轮 #1：40~60 像素长的一条直亮线）
    touch = np.array([src[wlx[x] - 1, x, 3] > 0 if 1 <= wlx[x] < H else False for x in range(W)])
    runs, x = [], 0
    while x < W:
        if touch[x]:
            x0 = x
            while x < W and touch[x]:
                x += 1
            runs.append((x0, x - 1))
        x += 1
    for x0, x1 in runs:
        n = x1 - x0 + 1
        if n <= 14:
            xs_ = list(range(x0 - 1, x1 + 2))
        else:
            e0, e1 = int(rng.integers(2, 5)), int(rng.integers(2, 5))
            xs_ = list(range(x0 - 1, x0 + e0)) + list(range(x1 - e1 + 1, x1 + 2))
            if n > 30 and rng.random() < 0.6:
                m0 = int(rng.integers(x0 + 8, x1 - 8))
                xs_ += list(range(m0, m0 + int(rng.integers(2, 5))))
        for xx in xs_:
            xx %= W
            y = wlx[xx]
            if y < H and a[y, xx, 3] == 0:
                out[y, xx, :3] = mixc(pal.water(y), pal.glow, 0.32)
                out[y, xx, 3] = 255
    lay.a = out


def _despeckle_rows(out, y0):
    """倒影里的孤点：逐行错位、水纹缺口会留下左右两边颜色一样、只有它不一样的单个像素（风格检查器的 orphan_pixels），
    按行做一次三格取众数抹掉，竖的再做一次。只动 y0 以下（水里）。"""
    for _ in range(2):
        a = out[y0:]
        c = a[..., 0].astype(np.int64) * 65536 + a[..., 1].astype(np.int64) * 256 + a[..., 2]
        c = np.where(a[..., 3] > 0, c, -1)
        l, r = np.roll(c, 1, 1), np.roll(c, -1, 1)
        fix = (c != l) & (c != r) & (l == r) & (l >= 0) & (c >= 0)
        src = np.roll(a, 1, 1)
        a[fix] = src[fix]
        c = a[..., 0].astype(np.int64) * 65536 + a[..., 1].astype(np.int64) * 256 + a[..., 2]
        c = np.where(a[..., 3] > 0, c, -1)
        u, d = np.roll(c, 1, 0), np.roll(c, -1, 0)
        fix = (c != u) & (c != d) & (u == d) & (u >= 0) & (c >= 0)
        fix[0] = fix[-1] = False
        src = np.roll(a, 1, 0)
        a[fix] = src[fix]


def water_streaks(lay, pal, y0, y1, n, seed, dark_under=True):
    """水面上的风纹：一道 1 像素、比水亮一档的横线，长短不一（6~50），两头收成更淡的一格；下面错开一点有一道更短的暗线（波的背光面）。
    位置随机，间距不等（不是虚线）。只画在这层的水深范围 [y0, y1) 里，跟着这层一起动。"""
    rng = np.random.default_rng(seed)
    a = lay.a
    for _ in range(n):
        y = int(rng.integers(y0, y1))
        ln = int(rng.choice([rng.integers(6, 14), rng.integers(14, 30), rng.integers(30, 60)]))
        x = int(rng.integers(0, W))
        wc = pal.water(y)
        hi = mixc(wc, pal.glow, 0.22 + 0.12 * (y - y0) / max(1, y1 - y0))
        hi2 = mixc(wc, pal.glow, 0.11)
        for k in range(ln):
            xx = (x + k) % W
            if a[y, xx, 3] and not getattr(lay, "_water", None) is not None:
                pass
            c = hi2 if k in (0, ln - 1) else hi
            a[y, xx, :3] = c
            a[y, xx, 3] = 255
        if dark_under and y + 1 < H and ln > 10:
            s = x + int(ln * rng.uniform(0.2, 0.4))
            dl = int(ln * rng.uniform(0.3, 0.55))
            dc = mixc(wc, (40, 30, 60), 0.10)
            for k in range(dl):
                xx = (s + k) % W
                a[y + 1, xx, :3] = dc
                a[y + 1, xx, 3] = 255


# ================================================================ 天 + 水的底色

def sky(pal: Pal, detail=2):
    """天：上淡紫、往下到地平线粉白；按行分档（档边按横向的平滑噪声起伏）；左上一团被孢子雾蒙住的太阳（三档硬边的光晕）；
    几条扁长的云。地平线以下是水面的底色（Pal.water），一样分档，档边更扁。"""
    rng = np.random.default_rng(1)
    lay = Layer(SW, H)
    sx, sy, sL = pal.p["sun"]
    X = np.arange(SW)[None, :]
    Y = np.arange(H)[:, None]
    LCH = np.array([pal.sky_at(y) for y in range(H)])
    g = np.exp(-(((X - sx) / 150.0) ** 2 + ((Y - sy) / 90.0) ** 2))
    L = LCH[:, 0][:, None] + sL * g
    C = LCH[:, 1][:, None] - 0.01 * g
    hh = LCH[:, 2][:, None] + np.zeros_like(g)
    wob = vnoise2(H, SW, 5, 44, rng) - 0.5
    step = 0.011
    Lq = np.floor(L / step + wob * 0.9 + 0.5) * step
    out = np.zeros((H, SW, 3), np.uint8)
    cache = {}
    for y in range(HZ):
        for x in range(SW):
            k = (round(float(Lq[y, x]), 4), round(float(C[y, x]) * 300) / 300, round(float(hh[y, x]) / 3) * 3)
            if k not in cache:
                cache[k] = lch(*k)
            out[y, x] = cache[k]
    # 太阳：一个淡的圆盘 + 两圈硬边的光晕（被雾蒙住，不刺眼，最亮也比晨的白发暗）
    d = np.hypot(X - sx, (Y - sy) * 1.0)
    Ls, Cs, hs = pal.sky_at(sy)
    for rr, dl in ((20, 0.022), (11, 0.05)):
        m = (d <= rr + wob * 3) & (Y < HZ)
        out[m] = lch(min(.9, Ls + sL + dl), max(0.0, Cs - 0.02), hmix(hs, 40, 0.4))
    # 水
    wl = {}
    wob2 = vnoise2(H, SW, 2, 70, rng) - 0.5
    for y in range(HZ, H):
        for x in range(SW):
            yy = int(np.clip(round(y + wob2[y, x] * 2.4), HZ, H - 1))
            if yy not in wl:
                wl[yy] = pal.water(yy)
            out[y, x] = wl[yy]
    lay.a[..., :3] = out
    lay.a[..., 3] = 255
    if detail >= 1:
        _sky_clouds(lay, pal, rng)
        _sun_on_water(lay, pal, rng)
    return lay


def _sky_clouds(lay, pal, rng):
    """几条扁长的孢子云：几个扁椭圆叠成一条，云身比天亮一点点、偏粉；下沿一行暗一档（不描边，只差一档）。"""
    a = lay.a
    Y, X = np.ogrid[:H, :SW]
    for cx, cy, ln, th in ((300, 44, 170, 5), (420, 92, 110, 4), (60, 126, 130, 4), (230, 150, 200, 3)):
        m = np.zeros((H, SW), bool)
        for _ in range(int(rng.integers(4, 7))):
            ex, ey = cx + rng.uniform(-0.42, 0.42) * ln, cy + rng.uniform(-0.3, 0.3) * th
            m |= ((X - ex) / (ln * rng.uniform(0.15, 0.3))) ** 2 + ((Y - ey) / (th * rng.uniform(0.4, 0.75))) ** 2 <= 1
        m &= Y < HZ - 4
        e = edge_dist(m, 3)
        nz = vnoise2(H, SW, 1, 14, rng)
        for y, x in zip(*np.nonzero(m)):
            L, C, h = pal.sky_at(y)
            if e["b"][y, x] == 0 and nz[y, x] > 0.62:      # 下沿只零星几段暗一档（自查第二轮 #4：一整行暗线像描边）
                a[y, x, :3] = lch(L - 0.01, C + 0.004, h - 8)
            elif e["b"][y, x] >= 2 and e["t"][y, x] >= 1:   # 云心亮一档
                a[y, x, :3] = lch(L + 0.034, C + 0.01, hmix(h, 352, 0.5))
            else:
                a[y, x, :3] = lch(L + 0.018, C + 0.007, hmix(h, 350, 0.4))


def _sun_on_water(lay, pal, rng):
    """太阳在水里的倒影：竖长的一条，上亮下暗、由密到稀（几段横的短亮块，长短不一，越往下越短越稀）。"""
    a = lay.a
    sx = pal.p["sun"][0]
    for y in range(HZ + 1, H):
        d = y - HZ
        p = 0.9 * np.exp(-d / 30)
        if rng.random() > p:
            continue
        ln = int(max(1, (14 - d * 0.18) * rng.uniform(0.4, 1.0)))
        x = int(sx + rng.normal(0, 3 + d * 0.06) - ln / 2)
        c = mixc(pal.water(y), pal.glow, float(np.clip(0.55 - d * 0.008, 0.15, 0.55)))
        a[y, max(0, x):min(SW, x + ln), :3] = c


# ================================================================ 各层

def far_shore(lay, pal, wl, seed, h0=4, h1=9):
    """对岸的一线矮菌丛：一条贴着水面的、上沿起伏的带子，上沿冒出一个个小圆盖。"""
    rng = np.random.default_rng(seed)
    X = np.arange(W)
    top = wl - h0 - (h1 - h0) * vnoise2(1, W, 1, 40, rng, wrap=True)[0] - np.abs(wave1d(W, rng, 30, 1.5))
    top = np.round(top).astype(int)
    rp = pal.ramp("moss", 3, -0.04)
    for x in X:
        for y in range(top[x], wl):
            lay.a[y, x] = tuple(rp[2 if y == top[x] else (1 if y < top[x] + 3 else 0)]) + (255,)
    for _ in range(70):
        x = int(rng.integers(0, W))
        hh = int(rng.integers(2, 7))
        cw = int(rng.integers(1, 4))
        y = top[x] - hh
        for yy in range(y + 1, top[x]):
            lay.a[yy, x] = tuple(rp[1]) + (255,)
        for dx in range(-cw, cw + 1):
            lay.a[y, (x + dx) % W] = tuple(rp[2]) + (255,)
        if cw > 1:
            for dx in range(-cw + 1, cw):
                lay.a[y - 1, (x + dx) % W] = tuple(rp[2]) + (255,)


def ridge(pal: Pal, detail=2):
    """最远：对岸一整排巨型伞菌的剪影，细得像针的柄，几乎褪进天色；岸边一线矮菌丛。"""
    lay = Layer()
    wl = WL["ridge"]
    items = ((40, 112, 30, 1.0, 3), (150, 146, 44, 1.4, -6), (262, 92, 22, 0.8, 4), (360, 128, 36, 1.2, 2),
             (470, 80, 18, 0.8, -3), (575, 154, 48, 1.5, 5), (700, 104, 30, 1.0, -4), (800, 136, 40, 1.2, 3),
             (900, 88, 24, 0.9, -2))
    for i, (x, h, R, r, ln) in enumerate(items):
        lay.stand(shroom("parasol", h, R, 100 + i, pal, r=r, lean=ln, ring=0.15 if i % 2 else None, detail=0,
                         tilt=(i % 3 - 1) * 1.5, cap="cap" if i % 2 else "capv"), x, wl)
    for i, x in enumerate((95, 315, 520, 650, 860)):
        lay.stand(shroom("bell", 40 + 9 * (i % 3), 7 + i % 3, 120 + i, pal, r=0.7, lean=(i % 2 * 2 - 1) * 4, detail=0,
                         cap="capv"), x, wl)
    far_shore(lay, pal, wl, 109, 3, 7)
    tint(lay, pal.bg, lambda y: 0.70 + 0.12 * ramp01(y, 150, HZ), steps=8)
    reflect(lay, pal, wl, 0.78, 0.92, 108, amp=1.0, gaps=0.3)
    return lay


def distant(pal: Pal, detail=2):
    """第二远：一排伞菌、钟菌丛、杯菌，立在小苔丘上；比 ridge 大、褪得少一点。"""
    lay = Layer()
    wl = WL["distant"]
    rng = np.random.default_rng(150)
    for i, (x, w, hh) in enumerate(((70, 26, 4), (230, 20, 3), (420, 30, 5), (610, 22, 3), (770, 28, 4), (905, 18, 3))):
        lay.hum(hummock(w, hh, 160 + i, pal, detail=0), x, wl)
    specs = (("parasol", 64, 22, 72, 1.3, 4, "cap"), ("bell", 50, 9, 214, 1.0, -5, "capv"),
             ("parasol", 96, 30, 418, 1.6, -7, "capv"), ("chalice", 46, 12, 452, 1.4, 2, "cap"),
             ("parasol", 74, 20, 612, 1.2, 5, "cap"), ("bell", 40, 8, 640, 0.9, 6, "capp"),
             ("parasol", 104, 34, 772, 1.8, -4, "cap"), ("chalice", 38, 10, 905, 1.2, -2, "capv"))
    for i, (k, h, R, x, r, ln, cap) in enumerate(specs):
        lay.stand(shroom(k, h, R, 170 + i, pal, r=r, lean=ln, ring=0.16 if k == "parasol" else None, detail=0,
                         tilt=rng.uniform(-2, 2), cap=cap), x, wl)
    lay.stand(cluster(4, 22, 38, 180, pal, detail=0), 330, wl)
    tint(lay, pal.bg, lambda y: 0.56 + 0.12 * ramp01(y, 120, wl), steps=8)
    reflect(lay, pal, wl, 0.66, 0.88, 158, amp=1.2, gaps=0.3)
    return lay


def far(pal: Pal, detail=2):
    """远景：大伞菌、杯菌、钟菌丛，一棵枯树（比旁边的蘑菇矮得多），都立在苔丘上，水里有倒影。"""
    lay = Layer()
    wl = WL["far"]
    rng = np.random.default_rng(200)
    for i, (x, w, hh) in enumerate(((118, 34, 6), (298, 26, 5), (528, 42, 7), (700, 24, 4), (856, 32, 6))):
        lay.hum(hummock(w, hh, 210 + i, pal, detail=1), x, wl)
    specs = (("parasol", 128, 40, 112, 2.2, 8, "cap", 0.14), ("chalice", 62, 16, 150, 1.6, -3, "capv", None),
             ("parasol", 84, 26, 296, 1.7, -6, "capv", 0.18), ("parasol", 150, 48, 530, 2.6, -10, "cap", 0.13),
             ("bell", 58, 10, 560, 1.1, 6, "capp", None), ("chalice", 54, 14, 700, 1.4, 4, "cap", None),
             ("parasol", 110, 34, 860, 2.0, 6, "capv", 0.15))
    for i, (k, h, R, x, r, ln, cap, ring) in enumerate(specs):
        lay.stand(shroom(k, h, R, 220 + i, pal, r=r, lean=ln, ring=ring, detail=1, tilt=rng.uniform(-3, 3), cap=cap,
                         dL=rng.uniform(-0.03, 0.03)), x, wl)
    lay.stand(cluster(5, 26, 46, 240, pal, detail=1), 400, wl)
    lay.stand(snag(26, 250, pal, detail=1, brackets=2, r=1.3), 488, wl)
    tint(lay, pal.bg, lambda y: 0.40 + 0.14 * ramp01(y, 100, wl), steps=7)
    reflect(lay, pal, wl, 0.55, 0.84, 208, amp=1.4, gaps=0.3)
    return lay


def midfar(pal: Pal, detail=2):
    """中远景：一棵巨型伞菌（顶到 y≈30）和一棵枯树并排、杯菌、钟菌丛立在苔丘上；水面一层贴水的雾。"""
    lay = Layer()
    wl = WL["midfar"]
    rng = np.random.default_rng(300)
    for i, (x, w, hh) in enumerate(((176, 46, 9), (430, 28, 6), (646, 40, 8), (888, 30, 6))):
        lay.hum(hummock(w, hh, 310 + i, pal, detail=2), x, wl)
    lay.stand(shroom("parasol", 176, 60, 320, pal, r=3.4, lean=-12, ring=0.13, detail=2, tilt=3, cap="cap"), 172, wl)
    lay.stand(snag(46, 321, pal, detail=2, brackets=3, r=1.8), 226, wl)
    lay.stand(shroom("chalice", 84, 20, 322, pal, r=2.0, lean=5, detail=2, cap="capv", dL=0.02), 430, wl)
    lay.stand(cluster(5, 34, 66, 323, pal, detail=2, cap="capv"), 640, wl)
    lay.stand(shroom("parasol", 128, 42, 324, pal, r=2.6, lean=9, ring=0.17, detail=2, tilt=-2, cap="capv", dL=0.02),
              676, wl)
    lay.stand(shroom("bell", 62, 11, 325, pal, r=1.2, lean=-6, detail=2, cap="capp"), 880, wl)
    lay.stand(shroom("parasol", 70, 22, 326, pal, r=1.6, lean=4, ring=0.2, detail=2, cap="cap", dL=-0.02), 896, wl)
    tint(lay, pal.bg, lambda y: 0.22 + 0.1 * ramp01(y, 60, wl), steps=6)
    tint(lay, lambda y: pal.mist, lambda y: 0.5 * ramp01(y, wl - 22, wl), steps=5)
    reflect(lay, pal, wl, 0.42, 0.8, 308, amp=1.6, gaps=0.32)
    water_streaks(lay, pal, wl + 1, WL["mid"], 9, 309, dark_under=False)
    return lay


def mid(pal: Pal, detail=2):
    """中景：近处的大伞菌、双生伞菌、杯菌、钟菌丛，枯树干上一级级的层孔菌；苔丘；倒影比远处的实。"""
    lay = Layer()
    wl = WL["mid"]
    rng = np.random.default_rng(400)
    for i, (x, w, hh) in enumerate(((86, 52, 11), (300, 28, 7), (560, 62, 12), (790, 42, 9))):
        lay.hum(hummock(w, hh, 410 + i, pal, detail=2), x, wl)
    lay.stand(shroom("parasol", 194, 70, 420, pal, r=4.4, lean=10, ring=0.14, detail=2, tilt=-3, cap="cap"), 84, wl)
    lay.stand(shroom("chalice", 102, 24, 421, pal, r=2.4, lean=-7, detail=2, cap="cap", dL=0.03, dh=-6), 300, wl)
    lay.stand(shroom("parasol", 150, 46, 422, pal, r=3.0, lean=-14, ring=0.16, detail=2, tilt=2, cap="capv"), 548, wl)
    lay.stand(shroom("parasol", 96, 30, 423, pal, r=2.2, lean=12, ring=0.2, detail=2, tilt=-2, cap="capp"), 574, wl)
    lay.stand(snag(64, 424, pal, detail=2, brackets=4, r=2.4), 700, wl)
    lay.stand(cluster(6, 40, 78, 425, pal, detail=2, cap="capv", spread=9), 790, wl)
    tint(lay, pal.bg, lambda y: 0.06 + 0.06 * ramp01(y, 40, wl), steps=4)
    tint(lay, lambda y: pal.mist, lambda y: 0.42 * ramp01(y, wl - 18, wl), steps=4)
    reflect(lay, pal, wl, 0.55, 0.85, 408, amp=1.8, gaps=0.34)
    water_streaks(lay, pal, wl + 1, GROUND - 2, 7, 409, dark_under=False)
    return lay


def ground_y(x):
    """主层地面高度，左右无缝（整数周期）。和 scripts/fungal_claude_test.gd 的 ground_y 一样（改一边要改另一边）。"""
    x = np.asarray(x, float)
    return GROUND + 1.6 * np.sin(2 * np.pi * x * 2 / W + 0.7) + 1.0 * np.sin(2 * np.pi * x * 5 / W + 2.1)


def bank_bottom(rng):
    """岸下沿（岸的剖面到这里，往下是近处的暗水）：约 251，随 x 起伏 ±3。"""
    return np.round(249 + wave1d(W, rng, 120, 2.0) + wave1d(W, rng, 30, 1.0)).astype(int)


def main_layer(pal: Pal, detail=2):
    """主层：晨走的苔岸。最上一行受光的苔面（读得出能踩），往下是泥炭的剖面：几处白色菌丝、根须；岸下沿以下是近处的暗水，倒映着岸。
    岸上：一棵巨大的伞菌（菌盖撑过屏幕顶）、钟菌丛、马勃、倒下的菌柄（层孔菌 + 发光小菌）、几处发光的黄绿小菌、苔丘。中间留几段空路。"""
    lay = Layer()
    rng = np.random.default_rng(5)
    xs = np.arange(W)
    gy = np.round(ground_y(xs)).astype(int)
    bb = bank_bottom(rng)
    moss = pal.ramp("moss", 5)
    peat = pal.ramp("peat", 4)
    lit = vnoise2(1, W, 1, 9, rng, wrap=True)[0]
    pn = vnoise2(H, W, 5, 10, rng, wrap=True)       # 泥炭的团块（自查 #3：原来是 4×18 的横带）
    mt = np.clip(np.round(3 + 4.5 * vnoise2(1, W, 1, 12, rng, wrap=True)[0] + gsmooth(rng.normal(0, 0.7, W), 1.0)), 3, 7).astype(int)   # 苔层厚 3~7 行，下沿参差
    lay.mt = mt
    for x in range(W):
        g = gy[x]
        for y in range(g, bb[x]):
            d = y - g
            if d == 0:                           # 苔面：亮的一段段（不是一条一样亮的线）
                c = moss[4] if lit[x] > 0.48 else moss[3]
            elif d < mt[x] - 1:
                c = moss[3] if (d == 1 and lit[x] > 0.7) else moss[2]
            elif d == mt[x] - 1:
                c = moss[1]
            elif d == mt[x] and mt[x] >= 5:      # 苔层厚的地方往外挑，下面压着一行影（薄的地方没有，不连成一条线）
                c = peat[0]
            else:
                k = 1 + (pn[y, x] > 0.55) + (pn[y, x] > 0.76) - (d > 14)
                if bb[x] - y <= 2:              # 岸下沿往里凹：最暗
                    k = 0
                c = peat[int(np.clip(k, 0, 3))]
            lay.a[y, x] = tuple(c) + (255,)
    if detail >= 2:
        _mycelium(lay, pal, gy, bb, rng)
        _moss_lumps(lay, pal, gy, rng)
    # 东西（脚压进地面 1 行）
    def on(img_foot, x, sink=1):
        lay.place(img_foot, x, int(gy[int(x) % W]) + sink - 1)

    on(shroom("parasol", 252, 118, 501, pal, r=8.5, lean=-10, ring=0.2, detail=2, tilt=4, cap="cap", ch=30, gill=10,
              bulb=0.7, glow=True), 336, 2)
    on(cluster(5, 26, 58, 502, pal, detail=2, cap="capv", spread=8), 62)
    on(cluster(3, 18, 34, 503, pal, detail=2, cap="capp", spread=5), 92)
    on(shroom("parasol", 92, 28, 504, pal, r=2.6, lean=8, ring=0.2, detail=2, tilt=-2, cap="capv", dL=0.02), 640)
    on(shroom("parasol", 54, 18, 505, pal, r=1.8, lean=-5, ring=0.22, detail=2, tilt=2, cap="cap", dL=0.03), 662)
    on(fallen_stalk(80, 16, 506, pal), 740, 2)
    on(lime_buttons(5, 507, pal), 726)
    on(lime_buttons(4, 508, pal), 150)
    on(lime_buttons(3, 509, pal), 905)
    for x, (w, h), sd in ((270, (12, 9), 1), (281, (7, 5), 2), (432, (9, 7), 3), (792, (10, 8), 4), (930, (6, 5), 5)):
        on(puffball(w, h, 520 + sd, pal), x, 1)
    on(cluster(4, 20, 44, 530, pal, detail=2, cap="cap", spread=7), 890)
    on(shroom("chalice", 30, 8, 531, pal, r=1.1, lean=3, detail=2, cap="capp"), 560)
    # 岸下的暗水：倒映岸的剖面
    for x in range(W):
        for y in range(bb[x], H):
            lay.a[y, x] = tuple(lch(*_dark_water(pal, y))) + (255,)
    _bank_reflect(lay, pal, bb, rng)
    if detail >= 2:
        _bank_details(lay, pal, gy, bb, rng)
    return lay


def _bank_details(lay, pal, gy, bb, rng):
    """岸的剖面上的东西：从苔面垂下来的几绺苔（1 像素宽、长短不一，成绺）；岸下沿垂进水里的根须（弯的、1 像素，边相邻）。
    （剖面上的小层孔菌试过两版，正面看只有 7×3 像素，读成一颗悬着的粉色药丸，去掉了：自查 #4。）"""
    a = lay.a
    moss = pal.ramp("moss", 5)
    peat = pal.ramp("peat", 4)
    shelf = pal.ramp("shelf", 4, -0.04)
    mt = lay.mt
    for cx in rng.choice(W, 6, replace=False):                       # 垂苔：成绺，长短不一（自查 #3：原来是等距的小齿）
        x = int(cx)
        for j in range(int(rng.integers(2, 5))):
            x = (x + int(rng.integers(1, 4))) % W
            ln = int(rng.choice([2, 3, 5, 8]))
            for k in range(ln):
                y = gy[x] + mt[x] + k
                if y < bb[x] - 2:
                    a[y, x, :3] = moss[2 if k < ln * 0.5 else 1]
    for cx in rng.choice(W, 14, replace=False):                      # 根须垂进水里
        x, y = float(cx), float(bb[int(cx)] - 1)
        ang = rng.uniform(-0.4, 0.4)
        px, py = int(x), int(y)
        for k in range(int(rng.integers(3, 9))):
            x += np.sin(ang) * 0.8
            y += 1
            ang += rng.uniform(-0.3, 0.3)
            nx, ny = int(round(x)) % W, int(round(y))
            if ny >= H:
                break
            if nx != px:
                a[ny, px, :3] = peat[0]
            a[ny, nx, :3] = peat[0]
            px, py = nx, ny


def _dark_water(pal, y):
    """岸下的近水：比远处的水暗（倒映着岸，几乎看不到天）。"""
    L, C, h = lch_of(np.array([pal.water(min(H - 1, y + 30))], np.uint8))
    return float(L[0]) - 0.36, float(C[0]) * 0.8, float(hmix(float(h[0]), 300, 0.4))


def _bank_reflect(lay, pal, bb, rng):
    """近水里岸的倒影：岸下沿往下翻，越往下越淡；水面第一行一道湿亮线（断开几处）。"""
    a = lay.a
    src = a.copy()
    for x in range(W):
        for y in range(bb[x], H):
            d = y - bb[x]
            sy = bb[x] - 1 - d
            if sy < 0:
                continue
            dx = int(round(np.sin(y * 1.3 + x * 0.0) * min(1.0, d * 0.15)))
            c = src[sy, (x + dx) % W, :3]
            f = min(0.85, 0.45 + d * 0.03)
            a[y, x, :3] = mixc(c, lch(*_dark_water(pal, y)), round(f * 4) / 4)
    # 水面贴着岸的地方：几小段（3~9 像素）比水亮一档的反光，间隔随机，大部分地方没有（不画成一条贯穿的亮线）
    x = int(rng.integers(0, 30))
    while x < W:
        ln = int(rng.integers(3, 10))
        for k in range(ln):
            xx = (x + k) % W
            a[bb[xx] + 1, xx, :3] = mixc(lch(*_dark_water(pal, bb[xx] + 1)), pal.glow, 0.14)
        x += ln + int(rng.integers(30, 110))


def _mycelium(lay, pal, gy, bb, rng):
    """苔层下面的白色菌丝：十来簇，每簇从苔层下沿往下散开 2~3 根短丝（3~6 像素，1 像素宽，斜着走时补一格），
    颜色是压暗的淡菌柄色，往下更淡；还有几条暗的根须。都很少（自查 #3：原来一道道细长划痕像裂缝）。"""
    a = lay.a
    pale = pal.ramp("stalk", 5, -0.2)
    mt = lay.mt
    for i in range(12):
        x0 = int(rng.integers(0, W))
        y0 = gy[x0] + mt[x0] + 1
        root = i % 4 == 0
        for j in range(1 if root else int(rng.integers(2, 4))):
            x, y = float(x0), float(y0)
            ang = np.radians(rng.uniform(-45, 45))
            px, py = int(x), int(y)
            ln = int(rng.integers(5, 10)) if root else int(rng.integers(3, 7))
            for s_ in range(ln):
                x += np.sin(ang)
                y += np.cos(ang) * 0.9
                ang += rng.uniform(-0.3, 0.3)
                nx, ny = int(round(x)) % W, int(round(y))
                if ny >= bb[nx] - 2:
                    break
                col = pal.ramp("peat", 4)[0] if root else pale[2 if s_ < 2 else 1]
                if nx != px and ny != py:
                    a[ny, px, :3] = col
                a[ny, nx, :3] = col
                px, py = nx, ny


def _moss_lumps(lay, pal, gy, rng):
    """苔面上鼓起的小苔团：宽 3~9、高 1~3，左上一格亮；成堆、不等距。"""
    moss = pal.ramp("moss", 5)
    a = lay.a
    for cx in (20, 120, 205, 300, 470, 520, 600, 690, 820, 870):
        for _ in range(int(rng.integers(1, 4))):
            x = int(cx + rng.normal(0, 9)) % W
            w, h = int(rng.integers(3, 10)), int(rng.integers(1, 4))
            g = gy[x]
            for dx in range(-w // 2, w // 2 + 1):
                xx = (x + dx) % W
                hh = int(round(h * np.sqrt(max(0, 1 - (dx / (w / 2 + 0.5)) ** 2))))
                for k in range(hh):
                    y = gy[xx] - 1 - k
                    a[y, xx] = tuple(moss[4 if (k == hh - 1 and dx <= 0) else 3 if k == hh - 1 else 2]) + (255,)


def front_layer(pal: Pal, detail=2):
    """前景：贴着画面底边的暗紫剪影（不是黑）：一簇簇小菌、苔团，朝左上的边一道暗的受光边。只四处，中间留空。
    顶都不高过 y≈240（晨脚底在 228；前景跟镜头 1.4，会从晨身前划过），不挡她的身子。"""
    lay = Layer()
    fr = pal.ramp("front", 4)

    def sil(img):
        m = img[..., 3] > 0
        e = edge_dist(m, 3)
        k = np.where((e["l"] == 0) | (e["t"] == 0), 2, 1)
        k = np.where((e["r"] == 0), 0, k)
        out = np.zeros_like(img)
        out[m, :3] = fr[k[m]]
        out[m, 3] = 255
        return out

    groups = ((120, ((0, "hum", 70, 16), (-16, "cl", 4, 24), (22, "cl", 3, 18))),
              (430, ((0, "hum", 44, 12), (6, "par", 22, 10))),
              (690, ((0, "hum", 90, 18), (-24, "cl", 5, 26), (18, "par", 26, 12))),
              (890, ((0, "hum", 50, 14), (-6, "cl", 3, 16))))
    for i, (x, parts) in enumerate(groups):
        for j, (dx, kind, a_, b_) in enumerate(parts):
            sd = 800 + 10 * i + j
            if kind == "hum":
                img, foot = hummock(a_, b_, sd, pal, detail=1)
                base = H + 3
            elif kind == "cl":
                img, foot = cluster(a_, b_ * 0.5, b_, sd, pal, detail=1)
                base = H - 2
            else:
                img, foot = shroom("parasol", a_, b_, sd, pal, r=1.4, lean=4, detail=1, tilt=2)
                base = H - 2
            lay.place((sil(img), foot), x + dx, base)
    return lay


# ================================================================ 预览 / 自查

def chen_sprite(frame=7):
    a = np.array(Image.open(CHEN_SHEET).convert("RGBA"))
    return a[:, frame * 68:(frame + 1) * 68], (28, 56)


def spores(cam_x, t, pal, layer="back"):
    """一帧孢子（和 scripts/fungal_claude_test.gd 的 SporeDrift 同一套规则，随机数不一样）：
    后面一层 1 像素、跟镜头 0.5，前面一层 1 像素的亮芯 + 四邻一圈淡光（有的是 2×2 的芯）、跟镜头 1.0；
    慢慢往上飘、左右轻摆、亮度慢慢呼吸。返回 [(x, y, 芯的大小, 光的透明度)]。"""
    rng = np.random.default_rng(2026 if layer == "back" else 2027)
    n, k, v0, v1 = (60, 0.5, 2.5, 5.0) if layer == "back" else (26, 1.0, 4.0, 8.0)
    out = []
    for _ in range(n):
        x0, y0, v, ph = rng.uniform(0, 520), rng.uniform(0, 290), rng.uniform(v0, v1), rng.uniform(0, 6.28)
        sway = 3 * np.sin(t * 0.5 + ph) + 1.2 * np.sin(t * 1.3 + ph * 2)
        sx = (x0 + 4 * t + sway - cam_x * k) % 520 - 20
        sy = (y0 - v * t) % 290 - 10
        a = 0.55 + 0.45 * np.sin(t * 0.8 + ph * 3)
        size = 2 if (layer == "front" and rng.random() < 0.25) else 1
        out.append((int(round(sx)), int(round(sy)), size, a))
    return out


def draw_spores(img, cam_x, pal, layer, t=4.0):
    """把一帧孢子叠到合成图上（只在预览里，半透明的光晕和 Godot 里一样是加上去的）。"""
    g = np.array(pal.glow, float)
    out = img.astype(float)
    for x, y, s, a in spores(cam_x, t, pal, layer):
        core = 0.55 + 0.4 * a if layer == "front" else 0.35 + 0.3 * a
        halo = 0.22 * a if layer == "front" else 0.0
        for yy in range(y - 1, y + s + 1):
            for xx in range(x - 1, x + s + 1):
                if not (0 <= yy < H and 0 <= xx < SW):
                    continue
                inner = y <= yy < y + s and x <= xx < x + s
                corner = (yy in (y - 1, y + s)) and (xx in (x - 1, x + s))
                al = core if inner else (0 if corner else halo)
                if al > 0:
                    out[yy, xx, :3] = out[yy, xx, :3] * (1 - al) + g * al
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def compose(layers, cam_x, chen_x=None, frame=7, pal=None, spore=False):
    """按 Godot 里的视差比例合成一张 480×270（镜头左边缘在 cam_x）。chen_x = 晨在屏幕上的 x（主层前、前景后）。
    spore=True：后面一层孢子画在 mid 之后，前面一层画在晨之后、前景之前（和 Godot 场景里的顺序一样）。"""
    out = np.zeros((H, SW, 4), np.uint8)
    for k in SCROLL:
        a = layers[k].a
        src = a if a.shape[1] == SW else np.roll(a, -(int(round(cam_x * SCROLL[k])) % a.shape[1]), axis=1)[:, :SW]
        if k == "front":
            if chen_x is not None:
                spr, (fx, fy) = chen_sprite(frame)
                gy = int(round(float(ground_y((chen_x + cam_x) % W))))
                y0, x0 = gy - fy, chen_x - fx
                sub = out[y0:y0 + spr.shape[0], x0:x0 + spr.shape[1]]
                mm = spr[..., 3] > 0
                sub[mm] = spr[mm]
            if spore:
                out = draw_spores(out, cam_x, pal, "front")
        mm = src[..., 3] > 0
        out[mm] = src[mm]
        if k == "mid" and spore:
            out = draw_spores(out, cam_x, pal, "back")
    out[..., 3] = 255
    return out


def save_up(a, path, s=4):
    Image.fromarray(a).resize((a.shape[1] * s, a.shape[0] * s), Image.NEAREST).save(path)


def check_alpha(layers):
    for k, v in layers.items():
        u = set(np.unique(v.a[..., 3]).tolist())
        assert u <= {0, 255}, (k, u)
        assert v.a.shape[:2] == ((H, SW) if k == "sky" else (H, W)), (k, v.a.shape)


def check_floating(layers):
    """悬空自检：每层从「地面」（水面那一行、主层按 ground_y、前景是底边）往上做 8 连通泛洪（左右绕回），
    泛不到的不透明像素就是悬空的。水面以下的倒影、风纹本来就在水里，从水面往下都算地面。返回 {层: 悬空像素数}。"""
    out = {}
    for k, lay in layers.items():
        if k == "sky":
            continue
        m = lay.a[..., 3] > 0
        Y = np.arange(H)[:, None]
        if k == "main":
            gl = np.round(ground_y(np.arange(W))).astype(int)[None, :]
        elif k == "front":
            gl = H - 1
        else:
            gl = WL[k]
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


def check_chen_band(layers):
    """晨身后那一条（地面往上 25 行）：背景的亮度、色度、平均色相，和一行行之间的「花」（相邻像素亮度差的中位数）。
    晨斗篷 L .39~.55、h 18~37，白发 L≈.9。"""
    Ls, Cs, hs, busy = [], [], [], []
    for cam in range(0, 960, 40):
        img = compose(layers, cam)
        for x in range(0, SW, 4):
            g = int(round(float(ground_y((x + cam) % W))))
            L, C, h = lch_of(img[g - 25:g - 1, x, :3])
            Ls.append(L)
            Cs.append(C)
            hs.append(h)
        Lrow = lch_of(img[200:226, :, :3])[0]
        busy.append(np.median(np.abs(np.diff(Lrow, axis=1))))
    L, C, h = np.concatenate(Ls), np.concatenate(Cs), np.concatenate(hs)
    hm = float(np.degrees(np.angle(np.mean(np.exp(1j * np.radians(h))))) % 360)
    return {"L_p10": round(float(np.percentile(L, 10)), 3), "L_p50": round(float(np.median(L)), 3),
            "L_p90": round(float(np.percentile(L, 90)), 3), "C_p50": round(float(np.median(C)), 3),
            "h_mean": round(hm), "busy": round(float(np.mean(busy)), 4)}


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


CAMS = (0, 300, 640)


def finals(ls, pal):
    """交付预览：final_cam_*.png（1 倍 480×270，晨在屏幕 x=200，带一帧孢子）、final_1920.png、layers.png（逐层叠）。"""
    PREVIEW.mkdir(parents=True, exist_ok=True)
    for cam in CAMS:
        Image.fromarray(compose(ls, cam, chen_x=200, pal=pal, spore=True)[..., :3]).save(PREVIEW / f"final_cam_{cam}.png")
    save_up(np.array(Image.open(PREVIEW / "final_cam_0.png")), PREVIEW / "final_1920.png", 4)
    tiles = []
    keys = list(SCROLL)
    for i in range(1, len(keys) + 1):
        tiles.append(compose({k: ls[k] for k in keys[:i]} | {k: Layer(*(ls[k].a.shape[1::-1])) for k in keys[i:]}, 0))
    sheet = np.zeros((272 * 4, 482 * 2, 4), np.uint8)
    sheet[..., 3] = 255
    for i, t in enumerate(tiles):
        r, c_ = divmod(i, 2)
        sheet[r * 272:r * 272 + 270, c_ * 482:c_ * 482 + 480] = t
    Image.fromarray(sheet[..., :3]).save(PREVIEW / "layers.png")


def thumbs():
    """三档缩略稿（同一套构图换时段）：_preview/thumbs/thumb_<档>.png（1 倍）和三张并排的 thumbs_all.png。"""
    d = PREVIEW / "thumbs"
    d.mkdir(parents=True, exist_ok=True)
    imgs = []
    for key in PRESETS:
        pal = Pal(key)
        ls = build(pal)
        img = compose(ls, 0, chen_x=200, pal=pal, spore=True)[..., :3]
        Image.fromarray(img).save(d / f"thumb_{key}.png")
        imgs.append(img)
        print(f"[{key}] 晨身后：", check_chen_band(ls))
    Image.fromarray(np.concatenate([np.pad(i, ((0, 4), (0, 0), (0, 0))) for i in imgs], 0)).save(d / "thumbs_all.png")


def snap(name, ls, pal):
    """自查存档：三个镜头的 1 倍合成（不带孢子，看得清图层本身）→ selfcheck/<name>/cam_*.png。"""
    d = SELF / name
    d.mkdir(parents=True, exist_ok=True)
    for cam in CAMS:
        Image.fromarray(compose(ls, cam, chen_x=200)[..., :3]).save(d / f"cam_{cam}.png")


def compare(before, after, crops, tag):
    """改前 / 改后 4 倍对照：每个 crop = (镜头, x, y, w, h)，左改前、右改后，一张一行 → selfcheck/<tag>_<i>.png。"""
    for i, (cam, x, y, w, h) in enumerate(crops):
        a = np.array(Image.open(SELF / before / f"cam_{cam}.png"))[y:y + h, x:x + w]
        b = np.array(Image.open(SELF / after / f"cam_{cam}.png"))[y:y + h, x:x + w]
        sep = np.full((h, 2, 3), 255, np.uint8)
        both = np.concatenate([a, sep, b], 1)
        save_up(both, SELF / f"{tag}_{i + 1}_cam{cam}_{x}_{y}.png", 4)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default=PRESET, choices=list(PRESETS), help="写进 art/fungal_claude/ 的那一档")
    ap.add_argument("--thumbs", action="store_true", help="出三档缩略稿")
    ap.add_argument("--snap", help="只出自查存档 selfcheck/<名字>/（不写图层）")
    ap.add_argument("--compare", nargs=2, metavar=("BEFORE", "AFTER"), help="改前 / 改后对照（配 --crops、--tag）")
    ap.add_argument("--crops", nargs="*", default=[], help="镜头,x,y,w,h")
    ap.add_argument("--tag", default="cmp")
    args = ap.parse_args()
    PREVIEW.mkdir(parents=True, exist_ok=True)
    (PREVIEW / ".gdignore").touch()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.compare:
        compare(*args.compare, [tuple(int(v) for v in c.split(",")) for c in args.crops], args.tag)
        sys.exit(0)
    if args.thumbs:
        thumbs()
        sys.exit(0)
    pal = Pal(args.preset)
    ls = build(pal)
    check_alpha(ls)
    print("悬空自检（应该全是 0）：", check_floating(ls))
    print("晨身后那一条：", check_chen_band(ls))
    if args.snap:
        snap(args.snap, ls, pal)
        sys.exit(0)
    for k, v in ls.items():
        v.save(k)
    finals(ls, pal)
    print("已写进 art/fungal_claude/，预览在 _preview/")
