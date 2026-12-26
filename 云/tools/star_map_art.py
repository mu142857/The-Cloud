#!/usr/bin/env python3
"""星际地图的美术（2026-12-25）。在 云/ 目录里跑：python3 tools/star_map_art.py [--preview 目录]
只用 numpy 和 PIL。出到 art/star_map/：
  sky.png            480×270 深空底（几档硬边的暗色、一条斜着的星云带）
  stars_far.png      远处的小星星（不动）
  stars_near.png     近一点的亮星和十字星（游戏里跟着光标挪一两格）
  stars_twinkle.png  会一明一暗的那几颗（游戏里改透明度）
  sun.png            太阳，6 帧，一格 64×64
  planet_<id>.png    每颗星球一张：横排 FRAMES 帧（自转一圈），竖排三行 = 三种样子（原样 / 变好 / 变坏），一格 CELL×CELL
  ship.png           星图上的小飞船：横排 16 个朝向（0 = 朝右，顺时针），竖排三行 = 不喷火 / 喷火两帧，一格 17×17

画法（对着 art/flight/mercury.png、art/cockpit/window_river_planet.png 量的）：硬边、不描边、不用纯黑纯白；
球面分五档明暗，暗部往蓝紫偏、亮部往暖偏；朝太阳那一侧的边上亮一格（大气）。
每颗星球的受光方向不是统一的左上，是按 data/star_map.json 里它相对太阳的位置算的：
轨道面是斜着看的（tilt），画面上在太阳下面的星球离我们更近，太阳在它背后，所以亮面偏上、暗面朝我们多一些。
星球表面是在球面上取三维噪声再按帧绕自转轴转，所以转起来没有接缝，两极也不挤。
带环的两颗：母星是一圈断开的轨道围栏（上面有巡逻的红灯沿着环走），猫娘星是一条黄项圈，前面挂一颗铃铛。
"""
import colorsys
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "art", "star_map")
DATA = json.load(open(os.path.join(ROOT, "data", "star_map.json"), encoding="utf-8"))

CELL = 64
FRAMES = 64
STATES = ["default", "better", "worse"]


# ------------------------------------------------------------------ 颜色
def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _mix_hue(h, target, k):
    d = ((target - h + 0.5) % 1.0) - 0.5
    return (h + d * k) % 1.0


def ramp(base, n=5):
    """一个固有色 → 五档（0 最暗 … 4 最亮）。暗部偏蓝紫、饱和高一点；亮部偏暖、饱和低一点。"""
    r, g, b = [c / 255.0 for c in rgb(base)]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    out = []
    for t in (-2.2, -1.0, 0.0, 1.0, 1.9):
        if t < 0:
            hh = _mix_hue(h, 0.70, 0.09 * -t)
            ss = min(1.0, s * (1 + 0.10 * -t) + 0.015 * -t)
            vv = v * (1 + 0.25 * t)
        else:
            hh = _mix_hue(h, 0.12, 0.07 * t)
            ss = s * (1 - 0.13 * t)
            vv = min(0.96, v * (1 + 0.14 * t) + 0.02 * t)
        rr, gg, bb = colorsys.hsv_to_rgb(hh, max(0, ss), max(0.06, vv))
        out.append((int(rr * 255 + .5), int(gg * 255 + .5), int(bb * 255 + .5)))
    return out


def ashen(base, k=0.55, dark=0.82):
    """变坏的样子：颜色往灰褐里掺、压暗。"""
    r, g, b = rgb(base)
    gr = (98, 90, 96)
    c = [int((c0 * (1 - k) + c1 * k) * dark) for c0, c1 in zip((r, g, b), gr)]
    return "#%02x%02x%02x" % tuple(c)


def lively(base, k=0.10):
    r, g, b = [c / 255.0 for c in rgb(base)]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    rr, gg, bb = colorsys.hsv_to_rgb(h, min(1, s * (1 + k)), min(0.95, v * (1 + k * 0.8)))
    return "#%02x%02x%02x" % (int(rr * 255), int(gg * 255), int(bb * 255))


# ------------------------------------------------------------------ 噪声（三维 value noise，球面上取样）
def _hash(ix, iy, iz, seed):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 2147483647 + seed * 974711) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return (n & 0xFFFF) / 65535.0


def vnoise(p, seed):
    x, y, z = p
    ix, iy, iz = np.floor(x), np.floor(y), np.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx, fy, fz = [f * f * (3 - 2 * f) for f in (fx, fy, fz)]
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                out = out + w * _hash(ix + dx, iy + dy, iz + dz, seed)
    return out


def fbm(p, seed, freq=2.0, octaves=3, stretch=(1, 1, 1)):
    x, y, z = p
    octaves = min(octaves, 2) if _SOFT else octaves
    tot, amp, norm = 0, 1.0, 0
    for o in range(octaves):
        f = freq * (2 ** o)
        tot = tot + amp * vnoise((x * f * stretch[0] + 31.7 * o, y * f * stretch[1] + 11.3 * o, z * f * stretch[2] + 5.1 * o), seed + o * 17)
        norm += amp
        amp *= 0.5
    return tot / norm


_SOFT = True


def speck(p, seed, cells, density):
    """球面上固定的小点（灯）：把空间切成小格，按格子抽签。"""
    x, y, z = p
    return _hash(np.floor(x * cells), np.floor(y * cells), np.floor(z * cells), seed) < density


# ------------------------------------------------------------------ 球
def sphere_grid(R):
    c = (CELL - 1) / 2.0
    yy, xx = np.mgrid[0:CELL, 0:CELL].astype(np.float64)
    dx, dy = xx - c, yy - c
    d2 = dx * dx + dy * dy
    inside = d2 <= (R + 0.35) ** 2
    nz = np.sqrt(np.clip(R * R - d2, 0, None)) / R
    nx, ny = dx / R, dy / R
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    ln[ln == 0] = 1
    return dx, dy, np.sqrt(d2), inside, (nx / ln, ny / ln, nz / ln)


def surface_point(n, rot, tilt):
    """视线里的法线 → 星球自己的坐标（先摆正自转轴，再按帧转）。"""
    nx, ny, nz = n
    ct, st = math.cos(tilt), math.sin(tilt)
    x1, y1 = nx * ct + ny * st, -nx * st + ny * ct
    cr, sr = math.cos(rot), math.sin(rot)
    return x1 * cr + nz * sr, y1, -x1 * sr + nz * cr


def light_dir(pos):
    """这颗星球受光的方向（视线坐标：x 右，y 下，z 朝我们）。"""
    sx, sy = DATA["sun"]
    k = DATA["tilt"]
    ex, ey = sx - pos[0], sy - pos[1]
    # 轨道面里的真实偏移：画面的上下 = 远近。太阳在它上面（ey < 0）说明太阳比它远，光从后面来
    depth = -ey / k            # 朝我们为正：ey > 0（太阳在下面）= 太阳比它近 = 光从前面来
    elev = math.asin(k)        # 我们俯视轨道面的角度
    lx = ex
    ly = -depth * math.cos(elev) * 0 + ey   # 画面上的上下分量照旧
    lz = depth * math.cos(elev)
    ln = math.sqrt(lx * lx + ly * ly + lz * lz) or 1
    lx, ly, lz = lx / ln, ly / ln, lz / ln
    lz = max(lz, 0.30)         # 放宽一点：最近的星球也留一大半亮面，不然只剩一道月牙看不出是哪颗
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    return lx / ln, ly / ln, lz / ln


LEVELS = (-0.22, 0.08, 0.40, 0.74)


def shade_levels(n, L):
    lam = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]
    return lam, np.digitize(lam, LEVELS)


def paint(mat, lvl, ramps):
    h, w = mat.shape
    out = np.zeros((h, w, 3), np.uint8)
    table = np.array(ramps, np.uint8)          # 材质 × 档 × 3
    out[:] = table[mat, np.clip(lvl, 0, 4)]
    return out


# ------------------------------------------------------------------ 每颗星球的表面
# 每个函数：给球面坐标 p（三个数组）、纬度 lat（-1 上 … 1 下）、state，返回
#   mat（材质号）、ramps（每种材质的五档色）、lights（暗面上亮的点：[(mask, 颜色)…]）、
#   clouds（(mask, 五档色) 或 None）、extra（给 render 的其他开关）
def tex_home(p, lat, st, pc):
    n1 = fbm(p, 11, 2.2, 3)
    n2 = fbm(p, 12, 5.0, 2)
    mat = np.where(n1 > 0.56, 1, 0)
    mat = np.where((n2 > 0.63) & (mat == 0), 2, mat)
    cols = ["#6c7484", "#525a6c", "#7f8894", "#4f8f6a"]
    lights = []
    if st == "better":
        g = fbm(p, 19, 3.2, 2)
        mat = np.where((g > 0.60) & (mat != 1), 3, mat)      # 城里长回来的一点绿
        cols = [lively(c, 0.06) for c in cols]
    if st == "worse":
        cols = [ashen(c, 0.45, 0.80) for c in cols]
    else:
        lights = [(speck(p, 41, 9.0, 0.13) & (mat != 1), "#e6d28c"), (speck(p, 42, 9.0, 0.03), "#c8689c"),
                  (speck(p, 43, 9.0, 0.025), "#74c4cc")]
    cl = fbm(pc, 14, 2.6, 3, (1.0, 3.2, 1.0))
    clouds = (cl > (0.60 if st != "worse" else 0.50), ramp("#98a2b0" if st != "worse" else "#6e6a70"))
    return mat, [ramp(c) for c in cols], lights, clouds, {}


def tex_forest(p, lat, st, pc):
    n1 = fbm(p, 21, 2.0, 3)
    n2 = fbm(p, 22, 4.5, 2)
    mat = np.where(n1 > 0.52, 1, 0)
    mat = np.where((n2 > 0.66) & (mat == 0), 2, mat)
    cols = ["#356f58", "#4a927a", "#2a5a52", "#7c6448"]
    cthr = 0.55
    if st == "better":
        cols = [lively(c, 0.10) for c in cols]
        cthr = 0.50                                           # 雾养得更浓
    if st == "worse":
        g = fbm(p, 29, 3.0, 2)
        mat = np.where(g > 0.50, 3, mat)                      # 伐过的地：一块块褐色
        cols = [ashen(c, 0.25, 0.9) for c in cols[:3]] + [cols[3]]
        cthr = 0.74                                           # 雾散了
    cl = fbm(pc, 24, 2.4, 3, (1.0, 1.8, 1.0))
    clouds = (cl > cthr, ramp("#a4cdbc"))
    return mat, [ramp(c) for c in cols], [], clouds, {}


def tex_river(p, lat, st, pc):
    n1 = fbm(p, 31, 1.8, 3)
    n2 = fbm(p, 32, 4.0, 2)
    land_thr = 0.60 if st != "worse" else 0.66                # 变坏：水涨上来，岛少了
    mat = np.where(n2 > 0.56, 1, 0)                           # 两种深浅的水
    land = n1 > land_thr
    mat = np.where(land, 2, mat)
    mat = np.where(land & (n1 > land_thr + 0.07), 3, mat)
    cols = ["#2c4a84", "#3f6aa6", "#566284", "#6c7896"]
    lights = []
    if st == "worse":
        cols = ["#34505c", "#44646a", "#555a68", "#666a74"]
    else:
        dens = 0.55 if st == "better" else 0.34
        lights = [(speck(p, 44, 10.0, dens) & land, "#f0c670"), (speck(p, 45, 10.0, 0.10) & land, "#f6dea0")]
        if st == "better":
            cols = [lively(c, 0.08) for c in cols]
    cl = fbm(pc, 34, 2.8, 3, (1.0, 2.6, 1.0))
    clouds = (cl > 0.66, ramp("#9db4d2"))
    return mat, [ramp(c) for c in cols], lights, clouds, {}


def tex_cloud(p, lat, st, pc):
    warp = fbm(p, 51, 2.0, 2) - 0.5
    band = lat * 5.2 + warp * (2.2 if st != "worse" else 3.6)
    f = band - np.floor(band)
    idx = (np.floor(band).astype(int)) % 4
    mat = idx
    mat = np.where(f > 0.80, (idx + 1) % 4, mat)
    cols = ["#6b4f9c", "#8767b6", "#a585c6", "#c39cc2", "#3b2c5e", "#d28a62"]
    if st == "better":
        cols = [lively(c, 0.10) for c in cols]
    if st == "worse":
        s = fbm(p, 59, 2.4, 3)
        mat = np.where(s > 0.60, 4, mat)                      # 一团团雷暴
        cols = [ashen(c, 0.22, 0.86) for c in cols[:4]] + cols[4:]
    cl = fbm(pc, 54, 3.2, 3, (0.6, 3.6, 0.6))
    clouds = (cl > 0.68, ramp("#d9c2dc"))
    return mat, [ramp(c) for c in cols], [], clouds, {"terminator": 5 if st != "worse" else -1}


def tex_reed(p, lat, st, pc):
    n1 = fbm(p, 61, 2.2, 3)
    n2 = fbm(p, 62, 3.4, 3, (1.0, 4.0, 1.0))
    n3 = fbm(p, 63, 3.0, 2)
    mat = np.where(n2 > 0.55, 1, 0)                           # 一道道芦苇的深浅
    rust_thr = {"default": 0.62, "better": 0.70, "worse": 0.48}[st]
    mat = np.where(n1 > rust_thr, 2, mat)
    water_thr = {"default": 0.68, "better": 0.60, "worse": 0.90}[st]
    mat = np.where((n3 > water_thr) & (mat != 2), 3, mat)
    cols = ["#c6ae6c", "#b0954f", "#9c5e3e", "#5f8f88", "#4a3a3c"]
    if st == "better":
        cols = [lively(c, 0.08) for c in cols]
    if st == "worse":
        j = fbm(p, 69, 5.0, 2)
        mat = np.where((j > 0.62) & (mat == 2), 4, mat)       # 锈地里压成块的垃圾
        cols = [ashen(c, 0.30, 0.88) for c in cols[:2]] + cols[2:]
    cl = fbm(pc, 64, 3.0, 2, (1.0, 2.4, 1.0))
    clouds = (cl > 0.72, ramp("#e2d6ac"))
    return mat, [ramp(c) for c in cols], [], clouds, {}


def tex_snow(p, lat, st, pc):
    n1 = fbm(p, 71, 2.2, 3)
    n2 = fbm(p, 72, 3.2, 2)
    mat = np.where(n1 > 0.50, 1, 0)
    mat = np.where(np.abs(lat) > 0.72 - (n2 - 0.5) * 0.3, 2, mat)        # 两极更白
    crack_w = 0.030 if st != "worse" else 0.060
    crack = np.abs(fbm(p, 73, 2.6, 2) - 0.5) < crack_w
    mat = np.where(crack & (mat != 2), 3, mat)
    cols = ["#9c94c0", "#b6aed6", "#d4d0e8", "#625c8a"]
    lights = []
    if st == "worse":
        cols = [ashen(c, 0.35, 0.86) for c in cols]
    else:
        lights = [(speck(p, 46, 9.0, 0.30 if st == "better" else 0.13) & crack, "#f2b064")]
        if st == "better":
            lights.append((speck(p, 47, 9.0, 0.06), "#f2b064"))
    cl = fbm(pc, 74, 2.8, 2, (1.0, 2.6, 1.0))
    clouds = (cl > 0.70, ramp("#e0def0"))
    return mat, [ramp(c) for c in cols], lights, clouds, {}


def tex_canyon(p, lat, st, pc):
    warp = fbm(p, 81, 2.4, 3) - 0.5
    band = lat * 4.6 + warp * 2.8
    idx = np.floor(band).astype(int) % 4
    f = band - np.floor(band)
    mat = idx
    mat = np.where(f < 0.16, 3, mat)                          # 每层底下压一道深红
    crack = np.abs(fbm(p, 83, 2.2, 2) - 0.5) < 0.028
    mat = np.where(crack, 4, mat)
    cols = ["#b25c3e", "#c88a4a", "#dcc294", "#8c4232", "#5e2c2c", "#4f9a8c"]
    if st == "better":
        mat = np.where(crack, 5, mat)                         # 沟里有了水
        cols = [lively(c, 0.06) for c in cols]
    if st == "worse":
        cols = [ashen(c, 0.40, 0.84) for c in cols]
    cl = fbm(pc, 84, 2.6, 2, (1.0, 2.2, 1.0))
    clouds = (cl > (0.74 if st != "worse" else 0.56), ramp("#e6cfa6" if st != "worse" else "#8c7c70"))
    return mat, [ramp(c) for c in cols], [], clouds, {}


def tex_fungal(p, lat, st, pc):
    n1 = fbm(p, 91, 2.6, 3)
    n2 = fbm(p, 92, 5.0, 2)
    thr = {"default": 0.54, "better": 0.48, "worse": 0.66}[st]
    mat = np.where(n1 > thr, 1, 0)
    mat = np.where(n1 > thr + 0.08, 2, mat)                   # 花潮：品红里面一圈粉
    mat = np.where((n2 > 0.66) & (mat == 0), 3, mat)
    cols = ["#2c5648", "#c2407a", "#e282aa", "#1f4040", "#5c544c"]
    lights = [(speck(p, 48, 9.0, 0.16) & (mat >= 1) & (mat <= 2), "#f0a0c4")]
    if st == "better":
        cols = [lively(c, 0.08) for c in cols]
    if st == "worse":
        w = fbm(p, 99, 2.4, 2)
        mat = np.where((w > 0.50) & (mat == 0), 4, mat)       # 倒下来的废料盖住了林子
        cols = [ashen(cols[0], 0.3, 0.9), ashen(cols[1], 0.25, 0.9), ashen(cols[2], 0.25, 0.9), cols[3], cols[4]]
        lights = []
    cl = fbm(pc, 94, 2.8, 2, (1.0, 2.0, 1.0))
    clouds = (cl > 0.72, ramp("#d8b8d0"))
    return mat, [ramp(c) for c in cols], lights, clouds, {}


def tex_cat(p, lat, st, pc):
    n1 = fbm(p, 101, 1.9, 3)
    n2 = fbm(p, 102, 2.3, 3)
    mat = np.where(n1 > 0.58, 1, 0)                           # 三花猫的花：奶白底、褐块、橘块
    mat = np.where((n2 > 0.62) & (mat == 0), 2, mat)
    cols = ["#e4d8bc", "#b89468", "#dea45c"]
    lights = []
    if st == "worse":
        cols = [ashen(c, 0.42, 0.82) for c in cols]
    else:
        lights = [(speck(p, 49, 9.0, 0.30 if st == "better" else 0.16), "#74dede")]
        if st == "better":
            cols = [lively(c, 0.06) for c in cols]
    cl = fbm(pc, 104, 2.6, 2, (1.0, 2.4, 1.0))
    clouds = (cl > 0.72, ramp("#f0ead8" if st != "worse" else "#9a948c"))
    return mat, [ramp(c) for c in cols], lights, clouds, {}


TEX = {"home": tex_home, "forest": tex_forest, "river": tex_river, "cloud": tex_cloud, "reed": tex_reed,
       "snow": tex_snow, "canyon": tex_canyon, "fungal": tex_fungal, "cat": tex_cat}
AXIS = {"home": -0.20, "forest": 0.30, "river": -0.12, "cloud": 0.42, "reed": 0.10, "snow": -0.34, "canyon": 0.22,
        "fungal": -0.26, "cat": 0.16}


# ------------------------------------------------------------------ 环
def ring_masks(dx, dy, a, b, phi, width):
    c, s = math.cos(phi), math.sin(phi)
    u, v = dx * c + dy * s, -dx * s + dy * c
    e = np.sqrt((u / a) ** 2 + (v / b) ** 2)
    # 离椭圆线多远（像素），沿法向近似
    gx, gy = u / (a * a), v / (b * b)
    g = np.sqrt(gx * gx + gy * gy) + 1e-9
    dist = np.abs(e * e - 1) / (2 * g)
    on = dist <= width
    ang = np.arctan2(v / b, u / a)                            # 0 在右，顺时针（画面 y 向下）
    return on, v > 0, ang


def draw_ring(img, alpha, pid, st, f, geo, part, disc, L):
    dx, dy, dist, inside, n = geo
    R = geo_R[pid]
    if pid == "home":
        if st == "better":
            return                                            # 变好：围栏拆了
        a, b, phi = R + 8.5, (R + 8.5) * 0.30, -0.30
        on, front, ang = ring_masks(dx, dy, a, b, phi, 0.85 if st == "default" else 1.3)
        seg = 9
        k = np.floor((ang / (2 * math.pi) + 0.5) * seg * 4 + 0.25).astype(int)
        on = on & (k % 4 != 0)                                # 一段一段断开的围栏
        sel = on & (front if part == "front" else ~front)
        if part == "back":
            sel = sel & ~disc
        col = rgb("#8088a0") if part == "front" else rgb("#4c5268")
        img[sel] = col
        alpha[sel] = 255
        # 巡逻的红灯：沿着环走，一圈正好一个循环（接得上）
        nl = 3 if st == "default" else 6
        for i in range(nl):
            t = 2 * math.pi * ((f / FRAMES + i / nl) % 1.0) - math.pi
            d = np.abs(((ang - t + math.pi) % (2 * math.pi)) - math.pi)
            lamp = sel & (d < 0.16)
            img[lamp] = rgb("#d0545c") if part == "front" else rgb("#8c3c4c")
    elif pid == "cat":
        a, b, phi = R + 6.5, (R + 6.5) * 0.26, 0.22
        on, front, ang = ring_masks(dx, dy, a, b, phi, 0.95)
        if st == "worse":
            on = on & ~((ang > -2.6) & (ang < -1.5)) & ~((ang > 0.5) & (ang < 0.8))   # 项圈断了
        sel = on & (front if part == "front" else ~front)
        if part == "back":
            sel = sel & ~disc
        lit = "#f0c640" if st != "worse" else "#9a8a5c"
        dark = "#b88a34" if st != "worse" else "#6c6250"
        # 项圈朝太阳的一头亮
        lx = dx * L[0] + dy * L[1]
        img[sel] = rgb(dark)
        img[sel & (lx > -2.0)] = rgb(lit)
        if part == "front":
            hi = sel & (np.abs(lx - 6.0) < 2.4)
            img[hi] = rgb("#f8e088") if st != "worse" else rgb("#b0a070")
        alpha[sel] = 255
        if part == "front" and st != "worse":
            # 铃铛：挂在项圈最靠我们的那一点下面，3×3 的金色小圆球
            c0 = (CELL - 1) / 2.0
            bx = c0 - math.sin(phi) * b
            by = c0 + math.cos(phi) * b + 1.6
            bxi, byi = int(round(bx)), int(round(by))
            bell = [(0, 0, "#f6dc7c"), (1, 0, "#e8b83c"), (-1, 0, "#f6dc7c"), (0, -1, "#f6dc7c"), (0, 1, "#b88430"),
                    (1, 1, "#a87428"), (-1, 1, "#d09c34"), (1, -1, "#e8b83c"), (-1, -1, "#f8eaa4")]
            for ox, oy in ((2, 1), (2, 2), (1, 2), (0, 3), (1, 3)):          # 铃铛落在星球上的影子
                img[byi + oy, bxi + ox] = rgb("#a8845c")
            for ox, oy, c in bell:
                img[byi + oy, bxi + ox] = rgb(c)
                alpha[byi + oy, bxi + ox] = 255
            img[byi + 2, bxi] = rgb("#6c4c24")                # 铃铛底下的口


geo_R = {}


# ------------------------------------------------------------------ 一帧星球
def render_planet(pl, st, f):
    pid, R = pl["id"], pl["r"]
    geo_R[pid] = R
    geo = sphere_grid(R)
    dx, dy, dist, inside, n = geo
    a = math.radians(pl["angle"])
    pos = (DATA["sun"][0] + pl["orbit"] * math.cos(a), DATA["sun"][1] + pl["orbit"] * DATA["tilt"] * math.sin(a))
    L = light_dir(pos)
    rot = 2 * math.pi * f / FRAMES
    p = surface_point(n, rot, AXIS[pid])
    pc = surface_point(n, rot * 2.0, AXIS[pid])               # 云层比地面快一倍（整数倍，循环才接得上）
    mat, ramps, lights, clouds, extra = TEX[pid](p, p[1], st, pc)
    lam, lvl = shade_levels(n, L)
    # 朝太阳那一侧的边：亮一档（大气）
    rim = inside & (dist > R - 1.15) & (lam > 0.12)
    lvl2 = np.where(rim, lvl + 1, lvl)
    col = paint(mat, lvl2, ramps)
    # 晨昏线上的余晖（云层星）
    tm = extra.get("terminator", -1)
    if tm >= 0:
        glow = (lam > LEVELS[0] - 0.05) & (lam < LEVELS[0] + 0.07) & (mat % 2 == 0)
        col[glow] = np.array(ramps[tm], np.uint8)[np.full(glow.sum(), 2)]
    if clouds is not None:
        cm, cr = clouds
        # 云投在地上的影子：背着光挪一格
        ox, oy = int(round(-L[0] * 1.2)), int(round(-L[1] * 1.2))
        sh = np.roll(np.roll(cm, oy, 0), ox, 1) & ~cm & inside & (lam > LEVELS[0])
        dark = paint(mat, lvl2 - 1, ramps)
        col[sh] = dark[sh]
        cc = np.array(cr, np.uint8)[np.clip(lvl2, 0, 4)]
        col[cm] = cc[cm]
    for lm, c in lights:
        night = lam < LEVELS[0] - 0.03
        on = lm & night
        if clouds is not None:
            on = on & ~clouds[0]
        col[on] = rgb(c)
    img = np.zeros((CELL, CELL, 3), np.uint8)
    alpha = np.zeros((CELL, CELL), np.uint8)
    draw_ring(img, alpha, pid, st, f, geo, "back", inside, L)
    img[inside] = col[inside]
    alpha[inside] = 255
    # 环落在球上的影子（前半圈挡住的那一条，往背光方向挪）
    draw_ring(img, alpha, pid, st, f, geo, "front", inside, L)
    return np.dstack([img, alpha])


def planet_sheet(pl):
    sheet = np.zeros((CELL * len(STATES), CELL * FRAMES, 4), np.uint8)
    for r, st in enumerate(STATES):
        for f in range(FRAMES):
            sheet[r * CELL:(r + 1) * CELL, f * CELL:(f + 1) * CELL] = render_planet(pl, st, f)
    return sheet


# ------------------------------------------------------------------ 天、星、太阳
def sky():
    W, H = 480, 270
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    p = (xx / 90.0, yy / 90.0, np.zeros_like(xx))
    global _SOFT
    _SOFT = False
    n = fbm(p, 201, 1.0, 4)
    # 一条从左下到右上的星云带
    d = (xx * 0.42 + (H - yy) * 0.9 - 250) / 110.0
    band = np.exp(-d * d)
    v = n * 0.55 + band * 0.55
    tones = [(17, 16, 32), (20, 19, 37), (23, 22, 43), (27, 25, 49), (32, 28, 55)]
    idx = np.digitize(v, (0.36, 0.50, 0.66, 0.84))
    img = np.array(tones, np.uint8)[idx]
    # 带子里两块带颜色的云：一块偏紫红，一块偏青
    n2 = fbm(p, 202, 1.6, 3)
    n3 = fbm(p, 203, 1.4, 3)
    pur = (band > 0.45) & (n2 > 0.60)
    teal = (band > 0.30) & (n3 > 0.64) & ~pur
    img[pur] = (36, 27, 54)
    img[pur & (n2 > 0.68)] = (43, 30, 60)
    img[teal] = (22, 30, 50)
    img[teal & (n3 > 0.71)] = (24, 36, 56)
    return img


def stars():
    W, H = 480, 270
    rng = np.random.default_rng(7)
    far = np.zeros((H, W, 4), np.uint8)
    near = np.zeros((H, W, 4), np.uint8)
    tw = np.zeros((H, W, 4), np.uint8)
    for _ in range(300):
        x, y = rng.integers(0, W), rng.integers(0, H)
        c = [(88, 92, 124), (112, 112, 148), (130, 124, 150), (96, 116, 140)][rng.integers(0, 4)]
        far[y, x] = (*c, 255)
    for _ in range(70):
        x, y = rng.integers(1, W - 1), rng.integers(1, H - 1)
        c = [(188, 192, 214), (214, 204, 182), (176, 200, 220)][rng.integers(0, 3)]
        near[y, x] = (*c, 255)
    for _ in range(9):
        x, y = rng.integers(3, W - 3), rng.integers(3, H - 3)
        near[y, x] = (232, 232, 240, 255)
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            near[y + oy, x + ox] = (150, 156, 190, 255)
    for _ in range(26):
        x, y = rng.integers(1, W - 1), rng.integers(1, H - 1)
        tw[y, x] = (226, 224, 236, 255)
    return far, near, tw


def sun_sheet():
    N = 6
    sheet = np.zeros((CELL, CELL * N, 4), np.uint8)
    c = (CELL - 1) / 2.0
    yy, xx = np.mgrid[0:CELL, 0:CELL].astype(np.float64)
    dx, dy = xx - c, yy - c
    d = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    for f in range(N):
        ph = 2 * math.pi * f / N
        img = np.zeros((CELL, CELL, 4), np.uint8)
        wob = 1.1 * np.sin(ang * 5 + ph) + 0.8 * np.sin(ang * 3 - ph)       # 日冕的边一鼓一鼓
        img[d <= 22 + wob * 1.3] = (224, 150, 84, 34)
        img[d <= 17.5 + wob] = (232, 170, 92, 70)
        img[d <= 13.5 + wob * 0.6] = (240, 196, 112, 150)
        img[d <= 10.4] = (244, 214, 132, 255)
        img[d <= 8.4] = (248, 230, 164, 255)
        img[(d <= 5.6 + 0.6 * math.sin(ph)) & (dx + dy < 3)] = (250, 240, 198, 255)
        # 表面两粒暗一点的斑，跟着帧慢慢挪
        for sx, sy in ((3 + math.cos(ph) * 0.8, 4.0), (-5.0, 1 + math.sin(ph) * 0.8)):
            img[(np.abs(dx - sx) < 1.1) & (np.abs(dy - sy) < 0.7)] = (238, 196, 116, 255)
        sheet[:, f * CELL:(f + 1) * CELL] = img
    return sheet


# ------------------------------------------------------------------ 小飞船（俯视，16 个朝向）
SHIP_CELL = 17


def ship_sheet():
    N = 16
    sheet = np.zeros((SHIP_CELL * 3, SHIP_CELL * N, 4), np.uint8)
    c = (SHIP_CELL - 1) / 2.0
    yy, xx = np.mgrid[0:SHIP_CELL, 0:SHIP_CELL].astype(np.float64)
    dx, dy = xx - c, yy - c
    for i in range(N):
        th = 2 * math.pi * i / N
        ct, st = math.cos(th), math.sin(th)
        lx, ly = dx * ct + dy * st, -dx * st + dy * ct         # 飞船自己的坐标：lx 朝前，ly 朝右舷
        al = np.abs(ly)
        # 机身：前尖后平
        wbody = np.where(lx > 0, 2.1 * np.sqrt(np.clip(1 - (lx / 6.2) ** 2, 0, 1)), 2.1)
        body = (lx > -4.6) & (lx < 6.2) & (al <= wbody)
        # 后掠的翼
        wing = (lx > -4.9) & (lx < 0.2) & (al <= 2.0 + (0.2 - lx) * 0.82) & (al > 1.4)
        fin = (lx > -5.6) & (lx <= -4.6) & (al <= 1.2)          # 喷口
        hull = body | wing
        lower = (dy * 1.0 - dx * 0.35) > 0                      # 画面上靠右下的那一半暗一档（光从左上的太阳来）
        for row in range(3):
            img = np.zeros((SHIP_CELL, SHIP_CELL, 4), np.uint8)
            if row > 0:
                fl = 3.6 if row == 1 else 2.4
                fw = (1.5 if row == 1 else 1.1) * np.clip(1 - (-5.4 - lx) / fl, 0, 1)
                flame = (lx <= -5.3) & (lx > -5.4 - fl) & (al <= fw)
                img[flame] = (232, 142, 82, 255)
                img[flame & (al <= fw * 0.5) & (lx > -5.4 - fl * 0.6)] = (246, 214, 132, 255)
            img[fin] = (70, 76, 92, 255)
            img[wing] = (136, 146, 160, 255)
            img[wing & lower] = (110, 118, 136, 255)
            img[body] = (176, 186, 196, 255)
            img[body & lower] = (140, 150, 166, 255)
            stripe = body & (lx > -4.2) & (lx < 0.6) & (al < 0.62)
            img[stripe] = (160, 90, 138, 255)                   # 紫红腰线
            canopy = (((lx - 2.6) / 2.0) ** 2 + (ly / 1.25) ** 2) <= 1.0
            img[canopy & hull] = (38, 84, 82, 255)              # 墨绿座舱盖
            glint = (np.abs(lx - 3.2) < 0.55) & (np.abs(ly + 0.3 * (1 if ct - st > 0 else -1)) < 0.55)
            img[glint & canopy] = (112, 196, 180, 255)
            sheet[row * SHIP_CELL:(row + 1) * SHIP_CELL, i * SHIP_CELL:(i + 1) * SHIP_CELL] = img
    return sheet


# ------------------------------------------------------------------ 出图
def save(arr, name):
    Image.fromarray(arr).save(os.path.join(OUT, name))


def main():
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not only:
        save(sky(), "sky.png")
        far, near, tw = stars()
        save(far, "stars_far.png")
        save(near, "stars_near.png")
        save(tw, "stars_twinkle.png")
        save(sun_sheet(), "sun.png")
        save(ship_sheet(), "ship.png")
    for pl in DATA["planets"]:
        if only and pl["id"] not in only:
            continue
        save(planet_sheet(pl), "planet_%s.png" % pl["id"])
        print("planet", pl["id"])


if __name__ == "__main__":
    main()
