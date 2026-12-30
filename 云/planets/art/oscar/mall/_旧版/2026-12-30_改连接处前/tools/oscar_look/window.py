"""商业城站台窗外、地铁窗外那一小片：和街上同一片天、同一套楼（back.py 的画法和色板），楼小一号，因为隔着几条街。
一共五层，从后往前：天 远 中 近 贴。图宽 WIDE，两头接得上；第 0 列就是车停稳时、站台开场时屏幕的左沿。
地铁那边一层只能有十几种颜色（颜色按站换），所以这里直接把每层收成档位，站台也用收完的图，两边才会一格不差。
档位：0、1、13、14、15 是灯，2-12 是墙。天那层全是天，1 黑，往后越来越亮。"""
import numpy as np
from functools import lru_cache
from . import back as B
from .kit import lab, rgb, rng
WIDE, H, UP = 960, 270, 70                                               # UP：街上楼顶在第 146 行左右，窗里提到车顶以上
OUT = 240                                                                # 画的时候左边多画这么多，接缝就落在离站最远的地方
TOWER = 277                                                              # 金楼的中线在哪一列
q = lambda x: x + OUT
SRC = ((0, q(TOWER - 34), 149, 104, 30, 1.0), (0, q(100), 151, 62, 21, .82), (0, q(560), 156, 90, 20, .5), (0, q(-150), 158, 60, 14, .36))      # 矮矮一截，贴着楼顶；头顶留黑
GLINT = np.array([[0xdd, 0x95, 0x43], [0xec, 0xaf, 0x56], [0xf5, 0xc6, 0x71]])      # oscar_hall.gd 的 AMBER
LAYERS = ("天", "远", "中", "近", "贴")
def far():
    """远楼：一座座矮屋顶挤在光里，脚全在雾里"""
    c = B.B("远"); c.mat = "体"; T = lambda y: B.Y("远", y); r = rng(23, 16); G = B.glow("远", 1.9, 9, False)[T(150)]
    for row, fog, l in ((0, .18, 2.2), (1, .04, 2.6)):
        c.fog = fog; x = -10
        while x < c.w:
            k = G[min(c.w - 1, max(0, x + 10))]; w = int(r.choice([9, 11, 15, 19, 24], p=[.2, .28, .27, .15, .1])); y = T(140 + row * 10 + k * 10 + (1 - k) * 22 + r.normal() * 7)
            B.roofs(c, x, w, y, str(r.choice(["gable", "hip", "tank", "stack", "spire", "dome", "flat"], p=[.2, .2, .12, .16, .08 if w < 18 else 0, .08, .16 if w < 18 else .24])), l, 1); x += w + int(r.choice([-3, -1, 0, 2]))
    return B.finish(c, .44, .40, T(160), T(270), .74, 73, .8)
def mid():
    """中楼：大块体。金楼两边让开，左窗里立一座钟楼，和广场上看见的是同一座"""
    c = B.B("中"); c.mat = "体"; T = lambda y: B.Y("中", y); r = rng(14, 6); seen = ((-40, 34, 150, "flat"), (2, 30, 158, "dome"), (30, 26, 170, "flat"), (92, 34, 166, "flat"), (124, 26, 146, "mast"), (148, 40, 160, "flat"), (186, 30, 150, "pyramid"), (214, 34, 172, "flat"), (246, 62, 178, "flat"), (306, 30, 168, "flat"), (334, 28, 148, "flat"), (360, 40, 156, "dome"), (398, 34, 166, "mast"), (430, 44, 150, "flat"))
    for i, (x, w, y, k) in enumerate(seen): c.fog = .16 if i % 2 else .04; B.mass(c, q(x), w, T(y), 40 + i, 2.7, i % 3, k, i % 4 == 2)
    for a, b in ((-20, q(-46)), (q(474), WIDE)):
        x = a; i = 0
        while x < b: w = int(r.choice([24, 30, 38, 52])); c.fog = .16 if i % 2 else .04; B.mass(c, x, w, T(154 + r.uniform(-14, 20)), 300 + x, 2.7, int(r.integers(0, 4)), str(r.choice(["flat", "flat", "mast", "pyramid", "dome"])), i % 3 == 2); x += w + int(r.choice([-5, -2, 0, 9])); i += 1
    c.fog = 0.; B.mass(c, q(62), 24, T(134), 3, 3, 0, "clock")
    return B.finish(c, .34, .56, T(190), T(330), 1.0, 71, 1.3)
SMALL = dict(fh=15, ww=4, wh=8, gap=5, lit=.16, big=1)
def near():
    """近楼：窗套、檐口、折坡顶都看得清。金楼前面空着，镜头从站台这头走到那头，都挡不到它"""
    c = B.B("近"); c.mat = "近"; T = lambda y: B.Y("近", y); k = lambda f, **z: dict(roof=f, **z)
    seen = ((-108, 50, 176, k("flat")), (-58, 44, 190, k("mansard", arch=1)), (-14, 40, 168, k("flat", tiers=((.66, 12),))), (26, 46, 192, k("gable", arch=1)), (72, 38, 180, k("flat")), (110, 52, 186, k("mansard", arch=1)), (162, 42, 172, k("flat", tiers=((.7, 12),), pil=True)), (330, 44, 178, k("mansard", arch=1)), (374, 50, 192, k("gable", arch=1)), (424, 40, 170, k("flat", tiers=((.64, 12),))), (464, 54, 184, k("flat", arch=1)),
            (528, 44, 196, k("mansard", arch=1)), (572, 58, 178, k("dome", arch=1, pil=True)), (640, 40, 192, k("flat")), (680, 52, 186, k("gable", arch=1)))
    west = ((-240, 48, 188, k("mansard", arch=1)), (-188, 42, 174, k("flat", tiers=((.66, 14),))), (-146, 36, 194, k("flat")))
    for x, w, y, z in west + seen: c.fog = 0.; B.house(c, q(x), w, T(y), x + 501, l=3.4, **{**SMALL, **z})
    return B.finish(c, .14, .72, T(200), T(330), .9, 61, 1.7)
def close():
    """贴着铁轨的一排：比别的都暗、都蓝，只在站外头，进站以前让开"""
    c = B.B("隔壁"); c.mat = "邻"; c.fog = 0.; T = lambda y: B.Y("隔壁", y)
    for x, w, y, z in ((-236, 84, 214, dict(roof="flat")), (-140, 0, 0, None), (428, 0, 0, None), (506, 78, 206, dict(roof="mansard", arch=1)), (610, 96, 226, dict(roof="flat", arch=1, pil=True))):
        if z: B.house(c, q(x), w, T(y), x + 501, l=2.0, fh=26, ww=8, wh=13, gap=9, lit=.12, **z)
    return B.finish(c, .04, .60, T(230), T(340), .5, 67, 1.4)
def pick(im, n, seed=1):
    """收成 n 种颜色：先按明暗分好堆再挪（同一张图每次收出来都一样）"""
    a = np.array(im); on = a[..., 3] > 0; u, inv, cnt = np.unique(a[on][:, :3], axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); c = lab(u.astype(float)); z = c * np.array([1, 1.5, 1.5]); w = cnt ** .7
    o = np.argsort(z[:, 0]); s = np.cumsum(w[o]); k = z[o][np.searchsorted(s, s[-1] * (np.arange(n) + .5) / n)]
    for _ in range(40): g = ((z[:, None] - k[None]) ** 2).sum(-1).argmin(1); k = np.array([np.average(z[g == i], axis=0, weights=w[g == i]) if (g == i).any() else k[i] for i in range(n)])
    o = np.argsort(k[:, 0]); g = np.argsort(o)[((z[:, None] - k[None]) ** 2).sum(-1).argmin(1)]; lv = np.full(on.shape, -1); lv[on] = g[inv]; return lv, np.floor(rgb(k[o] / np.array([1, 1.5, 1.5])) + .5)
@lru_cache(None)
def layers():
    """{层: (档位图 -1 透明, 每档什么颜色 16×3)}，已经转好：第 0 列 = 车停稳时屏幕的左沿"""
    B.PANE[0] = (WIDE, H, UP, SRC); out = {}
    try:
        sky = np.array(B.sky()); g = np.array(B.light()); k = g[..., 3] > 0; sky[k] = g[k]; ramp = np.floor(rgb(B.RAMP["光"]) + .5); lv = ((sky[..., None, :3].astype(int) - ramp[None, None]) ** 2).sum(-1).argmin(-1); out["天"] = (lv + 1, np.concatenate([ramp[:1], ramp, ramp[-1:]]))
        for n, f in (("远", far), ("中", mid), ("近", near), ("贴", close)):
            im = f(); a = np.array(im)[..., :3].astype(float); on = np.array(im)[..., 3] > 0; hot = on & (a[..., 0] > 140) & (a[..., 0] - a[..., 2] > 62) & (n != "远"); b = np.array(im); b[hot] = 0; lv, pal = pick(b, 11); full = np.zeros((16, 3)); full[2:13] = pal; full[1] = pal[0]; lv = np.where(lv >= 0, lv + 2, -1)
            if hot.any():
                s = [0, 1, 14, 13] if n != "近" else [0, 1, 14]; h = np.zeros_like(b); h[hot] = np.array(im)[hot]; z, p3 = pick(h, len(s)); full[s] = p3; lv = np.where(z >= 0, np.array(s)[z], lv)
            if n == "近": full[[14, 13, 15]] = GLINT                       # 站台那几盏会明灭的小灯
            out[n] = (lv, full)
    finally: B.PANE[0] = None
    return {n: (np.roll(lv, -OUT, 1), pal) for n, (lv, pal) in out.items()}
def paint(n):
    """一层照商业城的颜色上好色"""
    lv, pal = layers()[n]; return np.dstack([pal[np.maximum(lv, 0)] * (lv >= 0)[..., None], (lv >= 0) * 255]).astype(np.uint8)
