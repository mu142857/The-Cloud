"""石面（12-30 第二版，照小奥斯卡：《云》妮芙家外墙、南桥）。替掉一块块码石头的画法。
一面墙先问光从哪来：从朝光那头到背光那头，竖着分成几个大面，一面比一面暗；交界是折着走的线，朝光那侧一道亮唇。面上只有几道雨痕、一两根裂纹。
石块只露在该露的地方：拱圈、墙角、墩子脚。石拱：上沿亮、拱心厚、拱肚子一条黑。
还有用它画的两处：passage 穿堂（大台基打通），gap 典当行和金库之间的楼缝。坐标都是整座城的，画布左上角写在函数开头。"""
import math, numpy as np
from PIL import Image
from .kit import rng, M, K
from . import parts as PA, rock as R, mason as MA, goods
from .rock import put, step, half
from .fx import note
from oscar_mall import layout as L
SRC = [L.MID]                                                          # 正在画的这张画布上，金楼在哪一列（here 里换）。整座城的石头都朝着它亮
HERE = [0, 0]                                                          # 正在画的这张画布，左上角在整座城的哪一格
ORG = {"skyway": (1220, 620), "vault_hall": (1500, 1380), "service": (2840, 1190), "street": (0, 1170), "offices": (4200, 560), "gallery": (3240, 640), "gold_street": (2980, 1060), "viaduct": (2760, 1180), "plaza": (1240, 810), "roofs": (690, 680), "passage": (1700, 1230), "arcade": (0, 1380), "under": (1486, 1586), "under_w": (0, 1764), "under_e": (2866, 1600),
       "dock": (4200, 1350), "gap": (1690, 1396), "hatch": (1705, 1372), "old_street": (0, 1040), "roofsteps": (632, 1138), "stair_up": (960, 1380), "stairs_east": (2960, 780), "kerb": (680, 1365), "head_w": (1180, 620), "head_e": (3570, 640), "hall": (0, 1590)}
def here(n):
    """要画哪张画布，先报名字：石面的光和纹理都按整座城的坐标算，得知道这张画布摆在哪"""
    HERE[:] = ORG[n]; SRC[0] = L.MID - HERE[0]
# ---- 石面：整座城只有一张。哪张画布要画石头，就照自己的位置从里头取，所以同一格不管在哪张画布上画、分几块画，颜色都一样，拼起来没有缝
def noise(c, sx, sy, seed, lean=None):
    """-1 到 1 的慢噪声，按整座城的坐标算。sx sy 是一团多大；lean：每一行往旁边错几格（按整座城的行数排），水痕靠它弯着往下走"""
    if lean is not None:
        d = lean[np.clip((PA.yy[:, 0] + HERE[1]).astype(int), 0, L.H - 1)]; k = int(np.ceil(np.abs(lean).max())) + 1; keep = PA.xx, PA.yy; PA.xx = np.tile(np.arange(-k, c.w + k, .5), (c.h, 1)); PA.yy = np.tile(keep[1][:, :1], (1, PA.xx.shape[1]))
        try: q = noise(c, sx, sy, seed)
        finally: PA.xx, PA.yy = keep
        return np.take_along_axis(q, np.round((PA.xx + d[:, None] + k) * 2).astype(int), 1)
    k = int(rng(seed, sx, sy).integers(1 << 31)); x, y = (PA.xx[0] + HERE[0]) / sx + 9, (PA.yy[:, 0] + HERE[1]) / sy + 9; j, i = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); u, v = x - j, y - i; u, v = u * u * (3 - 2 * u), (v * v * (3 - 2 * v))[:, None]
    J, I = np.arange(j[0], j[-1] + 2), np.arange(i[0], i[-1] + 2)[:, None]; h = (J * 374761393 + I * 668265263 + k * 144665) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = ((h ^ (h >> 16)) * 2246822519) & 0xffffffff; g = ((h ^ (h >> 15)) & 0xffff) / 32767.5 - 1
    a, b = i - i[0], j - j[0]; t, w = g[a], g[a + 1]; return (t[:, b] * (1 - u) + t[:, b + 1] * u) * (1 - v) + (w[:, b] * (1 - u) + w[:, b + 1] * u) * v
def bend(x, seed, amp, h=L.H):
    """一条从上折到下的线：每隔几行就拐一下，像剪纸，不直着往下走。x 是整座城的横坐标，返回每一行在哪一列"""
    return np.round(x + zig(seed, amp, 5 + amp // 3, 7 + amp, h)).astype(int)
def zig(seed, amp, a, b, n):
    """n 格长的一条折线，上下不超过 amp，每 a 到 b 格拐一下，每一段都明显斜着，没有平着、直着走的一截"""
    q = (seed, amp, a, b, n)
    if q not in _Z:
        r = rng(seed, 31); y = [-20.]; v = [0.]; s = 1
        while y[-1] < n + 20:
            y.append(y[-1] + r.uniform(a, b)); s = -s if r.random() < .6 else s; k = r.uniform(.5, 1) * amp
            if abs(v[-1] + s * k) > amp: s = -s
            v.append(v[-1] + s * k)
        _Z[q] = np.interp(np.arange(n), y, v)
    return _Z[q]
_Z = {}
def _folds(seed, w, lo, hi, d):
    """整座城的大面：从金楼往两边数，一面接一面，每面几档；交界线各是一条折线"""
    r = rng(seed, 17); F = []
    for s in (-1, 1):
        x, v = L.MID + s * w * .5, hi
        while -60 < x < L.W + 60: v = v - d * r.uniform(.6, 1.2) if v > hi - .2 or (v > lo + .3 and r.random() < .55) else v + d * r.uniform(.6, 1.2); v = float(np.clip(v, lo, hi)); F.append((x, v, s)); x += s * max(24, w * r.uniform(.6, 1.6))
    F.sort(); left = [q for q in F if q[2] < 0]; right = [q for q in F if q[2] > 0]; X = [q[0] for q in F]; V = [q[1] for q in left] + [hi] + [q[1] for q in right]; return X, V, [bend(x, seed * 13 + i, 9) for i, x in enumerate(X)]
FACE = {"wall": (5, 46, 1.35, 3.1, .85, 1.), "sill": (6, 96, 2.5, 3.3, .5, .6)}      # 种子、一面多宽、最暗、最亮、一面差几档、小色团多重。wall 是墙，sill 是楼板的前沿
_F, _C = {}, {}
def field(c, kind="wall"):
    """这张画布上每一格石面该是几档"""
    q = (kind, *HERE, c.w, c.h)
    if q in _C: return _C[q]
    seed, w, lo, hi, d, wear = FACE[kind]
    if kind not in _F: _F[kind] = _folds(seed, w, lo, hi, d)
    X, V, B = _F[kind]; ox, oy = HERE; gx = np.arange(c.w) + ox; rows = np.clip(np.arange(c.h) + oy, 0, L.H - 1); f = np.tile(np.array(V)[np.searchsorted(X, gx, "right")], (c.h, 1)); o = np.zeros_like(f); n1, n2 = noise(c, 9, 13, seed + 3), noise(c, 7, 9, seed + 9)
    for i, x in enumerate(X):
        a, b = max(0, int(x) - 13 - ox), min(c.w, int(x) + 15 - ox)
        if a >= b: continue
        e = B[i][rows][:, None]; g = gx[a:b][None]; f[:, a:b] = np.where(g >= e, V[i + 1], V[i]); up = V[i] >= V[i + 1]; t, u = (e - 1, e) if up else (e, e - 1); k = min(1, abs(V[i] - V[i + 1]) / .5); o[:, a:b] += ((g == t) & (n1[:, a:b] > -.45)) * .55 * k - ((g == u) & (n2[:, a:b] > .15)) * .5 * k
    if kind == "wall":                                                       # 越往下离灯越远：每个大面各在自己的高度沉一档，分界是斜的，像折过的纸
        for i in range(len(V)):
            a = max(0, int(X[i - 1]) - 13 - ox) if i else 0; b = min(c.w, int(X[i]) + 15 - ox) if i < len(X) else c.w
            if a >= b: continue
            r = rng(seed, 77, i); g = gx[a:b][None]; mid = X[max(0, i - 1)] + 23; own = np.ones((c.h, b - a), bool)
            if i: own &= g >= B[i - 1][rows][:, None]
            if i < len(X): own &= g < B[i][rows][:, None]
            for y0 in (1390, 1570): k = r.choice([-1, 1]) * r.uniform(.45, .9); z = y0 + r.uniform(-60, 60); low = own & (PA.yy[:, a:b] + oy + (g - mid) * k > z); f[:, a:b] -= low * .3
        f = f + .2
    n, v, big = noise(c, 4.2, 3, seed + 6), noise(c, 2.2, 24, seed + 7, zig(seed + 7, 4, 6, 13, L.H)), noise(c, 38, 30, seed + 8); f = f + o + ((n > .74) * .5 - (n < -.78) * .5 - ((v < -.62) & (big > -.1)) * .5) * wear
    if kind == "wall":
        for pts in cracks():
            if pts[:, 0].max() < ox or pts[:, 0].min() >= ox + c.w or pts[:, 1].max() < oy or pts[:, 1].min() >= oy + c.h: continue
            for dx, z in ((0, -.8), (1, .5)): p = pts - (ox, oy) + (dx, 0); p = p[(p[:, 0] >= 0) & (p[:, 0] < c.w) & (p[:, 1] >= 0) & (p[:, 1] < c.h)]; f[p[:, 1], p[:, 0]] += z
    _C[q] = f; return f
def cracks():
    """整座城的裂纹：隔一大段才有一根，一格接一格斜着往下走"""
    if "裂" not in _F:
        P = []
        for i, gx in enumerate(range(0, L.W, 150)):
            for j, gy in enumerate(range(700, L.H, 120)):
                r = rng(41, i, j)
                if r.random() > .42: continue
                x, y, s, q = gx + int(r.uniform(10, 140)), gy + int(r.uniform(0, 80)), int(r.choice([-1, 1])), []
                for _ in range(int(r.uniform(14, 44))): q.append((x, y)); x += s * int(r.random() < .45); s = -s if r.random() < .07 else s; y += 1; q.append((x, y))
                P.append(np.array(q))
        _F["裂"] = P
    return _F["裂"]
def face(c, a, tone=0., kind="wall"):
    """a 这些格是石面。tone：真的不在同一层的才写（退进去的写负的，挑出来的写正的），差得够开，不许只差一点点"""
    put(c, a, np.maximum(half(field(c, kind) + tone), .6))
def masonry(c, a, l, kind, seed):
    """mason.ashlar 和 ground.wall 都走这里。同一栋楼的墙、台阶的侧墙全是一面；只有墩子、楼板前沿、东头那栋黑楼不是"""
    if not a.any(): return
    if kind in ("side", "terr"): face(c, a, .1, "sill")
    else: face(c, a, .9 if kind == "pier" else -1. if l <= 2.7 else 0)
def planes(c, a, hi, lo, *_, **__):
    """旧的写法，亮暗不再听它的：hi 到 3.5 的是挑出来的石梁石台，不到 2 的是退进去的暗处，其余都是墙"""
    face(c, a, .5, "sill") if hi >= 3.5 else face(c, a, -1.1 if hi < 2 else 0)
def corner(c, x0, x1, y0, y1, l, seed, lit=1):
    """墙角、墩子：左右两面。朝光那面亮，背光那面暗两档，转角一道亮棱；隔一段露一块石头"""
    a = c.box(x0, y0, x1, y1); w = x1 - x0; e = bend(x0 + w * (.62 if lit < 0 else .38), seed, 2)[np.clip(np.arange(c.h) + HERE[1], 0, L.H - 1)][:, None]; q = (PA.xx >= e) == (lit > 0); b = np.where(q, l, l - 1.1) + noise(c, 9, 17, seed + 1) * .3; b = np.where((PA.xx == e) & (noise(c, 5, 17, seed + 2) > -.5), l + .9, b); put(c, a, half(b)); ed = c.box(x1 - 1, y0, x1, y1) if lit > 0 else c.box(x0, y0, x0 + 1, y1); put(c, ed & (noise(c, 5, 11, seed + 3) > -.8), l + 1.4)
    k = x0 if lit > 0 else x1; put(c, c.box(k, y0, k + 1, y1) if lit > 0 else c.box(k - 1, y0, k, y1), max(.8, l - 2)); far = (PA.xx - k) * -lit + noise(c, 9, 7, seed + 4) * 1.2; z = c.box(k - 9, y0, k, y1) if lit > 0 else c.box(k, y0, k + 9, y1); step(c, z & (far < 5), -.7); step(c, z & (far < 3), -.6)
    r = rng(seed, 8); y = y0 + int(r.integers(9, 18))
    while y < y1 - 8:
        k = int(r.integers(9, 15)); u = int(r.integers(0, w // 3)); p, z = (x0 + u, x1) if lit > 0 else (x0, x1 - u); j = c.box(p, y, z, y + 1); step(c, j & (noise(c, 7, 5, seed + y) > -.55), -.8); step(c, np.roll(j, 1, 0) & (noise(c, 7, 5, seed + y) > -.2), .6)
        if r.random() < .55: m = int(r.integers(p + 3, max(p + 4, z - 3))); step(c, c.box(m, y + 1, m + 1, min(y1, y + k)), -.7); step(c, c.box(m - lit, y + 1, m - lit + 1, min(y1, y + k)), .5)
        y += k + int(r.integers(2, 9))
def arch(c, x0, x1, spring, crown, l, seed, src, foot, t=9, deep=6, jamb=False):
    """一孔石拱，南桥那样：二十来度一块的大楔石，上沿一道亮，拱肚子厚厚一条影。洞口挖空到 foot。返回洞口"""
    if jamb: s = 1 if src > (x0 + x1) / 2 else -1; [(corner(c, p, q, spring, foot, l, seed + 7 + p % 5, s), impost(c, p - 1, q + 1, spring, l - .3)) for p, q in ((x0 - t, x0), (x1, x1 + t))]      # 单开的一孔：两边立着门边石
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2; h = spring - crown; e = lambda k: ((((PA.xx + .5 - cx) / (hw + k)) ** 2 + ((PA.yy + .5 - spring) / (h + k)) ** 2) < 1) & (PA.yy < spring); hole = e(0) | c.box(x0, spring, x1, foot)
    r = rng(seed, 5); th = np.arctan2((spring - PA.yy) / h, (PA.xx + .5 - cx) / hw); n = max(7, round((hw + h) * 1.5 / 25)); cut = [0.]; [cut.append(cut[-1] + r.uniform(.75, 1.3)) for _ in range(n)]; cut = np.array(cut) / cut[-1] * math.pi; k = np.clip(np.searchsorted(cut, th) - 1, 0, n - 1); s = np.sign(src - cx) or 1
    face = e(t + 1) & ~e(0); v = l + r.uniform(-.35, .35, n)[k] + np.sin(th) * .5 + np.cos(th) * s * .45 + noise(c, 9, 6, seed + 1) * .3; put(c, face, half(v)); d = np.hypot(PA.xx - cx, PA.yy - spring); j = np.zeros_like(face)
    for q in cut[1:-1]: j |= face & (np.abs(th - q) * d < .85)
    put(c, j, half(v - 1.3)); put(c, np.roll(j, 1, 1) & face & ~j & (noise(c, 6, 6, seed + 2) > .1), half(v + .7)); put(c, face & ~e(t - 1) & (noise(c, 15, 11, seed + 3) > -.6), half(l + 1.7 + np.cos(th) * s * .5)); put(c, face & e(1.6), half(l - .9))
    under = (e(0) & ~np.roll(e(0), deep, 0)) | (e(0) & ~e(-2.2)); put(c, under, half(.7 + np.cos(th) * -s * .5)); hole &= ~under; c.m[hole] = 0; c.r[hole] = c.g[hole] = 0; return hole
def arcade(c, spans, top, spring, crown, foot, l, seed, src, lo=1.2, t=9, roof=None, till=None):
    """连着的一排拱：拱上头的石面按光分面，墩子落到 foot"""
    x0, x1 = spans[0][0], spans[-1][1]; a = c.box(x0 - 14, top, x1 + 14, foot); face(c, a & (PA.yy < spring + 2)); eave(c, x0 - 14, x1 + 14 if till is None else till, top if roof is None else roof, 0 if till is None else 2); put(c, a & (PA.yy >= spring), l - 1); H = np.zeros_like(a)
    for (p, q), (u, v) in zip(spans, spans[1:]): corner(c, q, u, spring, foot, l + .2, seed + q, 1 if src > q else -1)
    for i, (p, q) in enumerate(spans): H |= arch(c, p, q, spring, crown, l + .7, seed + i, src, foot, t)
    for p, q in ((x0 - 14, x0), (x1, x1 + 14)): corner(c, p, q, spring, foot, l, seed + 90 + p % 7, 1 if src > q else -1); impost(c, p - 1, q + 1, spring, l)      # 最外边两只脚也各落在一根墩子上
    for (p, q), (u, v) in zip(spans, spans[1:]):                             # 拱脚石：一块厚石头托住两边的拱
        impost(c, q - 1, u + 1, spring, l)
        if foot - spring < 150: b = c.box(q - 2, foot - 7, u + 2, foot); put(c, b, half(l + .4 - np.abs(PA.xx - (q + u) / 2) * .06)); put(c, b & (PA.yy < foot - 6), l + 2)
    return H
def span(c, x0, x1, top, spring, crown, foot, seed, l=3.3, w=11, right=None):
    """楼板跨得太宽的地方：底下砌一孔浅拱，两头各落在一根墩子上，墩子到 foot（right：右边那根落在别的高度）。x0 x1 是两根墩子的外沿；洞里原来画的（远处的矮楼）留着"""
    a, b = x0 + w, x1 - w; z = c.box(x0, top, x1, spring) & ~((((PA.xx + .5 - (a + b) / 2) / ((b - a) / 2)) ** 2 + ((PA.yy + .5 - spring) / (spring - crown)) ** 2) < 1); face(c, z); keep = c.m.copy(); arch(c, a, b, spring, crown, l + .3, seed, SRC[0], spring); s = c.box(a, crown, b, spring) & (c.m == 0) & (keep > 0); c.m[s] = keep[s]; eave(c, x0, x1, top)
    for p, q, f in ((x0, a, foot), (b, x1, foot if right is None else right)): corner(c, p, q, spring, f, l, seed + p % 7, 1 if SRC[0] > (p + q) / 2 else -1); impost(c, p - 1, q + 1, spring, l); f - spring > 20 and globals()["foot"](c, p, q, f, l)
def edge(c, x0, x1, y, D=12, end=0):
    """楼板的前沿，全城一个样：踩亮的石棱，下面整条石头，一道金线，底下的影子落到墙上慢慢淡掉。缝和反光也按整座城的坐标排，两段楼板接在一起看不出来"""
    a = c.box(x0, y + 1, x1, y + D); face(c, a, 0, "sill"); X = PA.xx + HERE[0]; Y = y + HERE[1]; step(c, a & (((X + (PA.yy - y) * 2 + Y * 7) % 143) < 26), .5); r = rng(Y, 2); q = -40; b0, b1 = x0 + HERE[0], x1 + HERE[0]
    while q < b1:
        q += int(r.integers(54, 118)); n = y + D - int(r.choice([0, 3, 5]))
        if b0 + 6 < q < b1 - 6: z = q - HERE[0]; step(c, c.box(z, y + 3, z + 1, n), -.9); step(c, c.box(z + 1, y + 3, z + 2, y + 6), .6)
    w = noise(c, 34, 9, 71); put(c, c.box(x0, y, x1, y + 1), np.where(w > .1, 7.4, 6.6)); put(c, c.box(x0, y + 1, x1, y + 2), np.where(w > .3, 6.4, 5.6)); put(c, c.box(x0, y + 2, x1, y + 3), 4.4)
    put(c, c.box(x0, y + D, x1, y + D + 1), np.where(noise(c, 44, 9, 73) > -.2, 6.8, 5.8), "gold"); put(c, c.box(x0, y + D + 1, x1, y + D + 3), half(4 + w * .3))
    end |= stub(c, x0, x1, y, D, end)
    belly(c, x0, x1, y + D + 3, end)
# 楼板的断头：外头是空的那几处（全城坐标的 x、脚底 y、哪一头：1 西 2 东；再加 4 是这头接着楼梯，金线退到楼梯的端板后头，不从踏板缝里一截一截露出来）。画到的时候自己收一个转角
ENDS = {(954, 780): 1, (4166, 800): 6, (3408, 985): 13, (926, 955): 1, (1226, 955): 2, (4330, 1045): 1, (700, 1170): 5, (4226, 1170): 6, (4308, 1230): 1, (464, 1250): 1, (660, 1250): 2, (4226, 1350): 6, (700, 1380): 1, (346, 1410): 1, (700, 1410): 2, (4330, 1450): 1, (2856, 1630): 2, (210, 1510): 1, (264, 1510): 2}
def stub(c, x0, x1, y, D, end=0):
    """断头转个角：朝光的一头亮、背光的一头暗，金线停在转角里头。返回收了哪几头"""
    for x, k in ((x0, 1), (x1, 2)): end |= ENDS.get((round(x + HERE[0]), round(y + HERE[1])), 0) & (k | 12 if ENDS.get((round(x + HERE[0]), round(y + HERE[1])), 0) & k else 0)
    for k, q, s in ((1, x0, 1), (2, x1 - 1, -1)):
        if end & k: v = 5.8 if (SRC[0] - q) * s < 0 else 1.6; put(c, c.box(q, y + 3, q + 1, y + D + 3), v); put(c, c.box(min(q, q + s), y + 1, max(q, q + s) + 1, y + 3), 7 if v > 3 else 4.6); n = 31 if end & 8 else 17 if end & 4 else 1; put(c, c.box(min(q + s, q + s * n), y + D, max(q + s, q + s * n) + 1, y + D + 1), 4)
    return end & 3
def console(c, x0, x1, y, h):
    """石牛腿：x0 靠墙那头，x1 挑出去那头，y 是楼板底。托着楼板多伸出来的一截，弧线收回墙上；顶上一道压石，朝光的一侧有亮棱"""
    s = 1 if x1 > x0 else -1; u = np.clip((PA.xx - x0) * s / abs(x1 - x0), 0, 1); a = c.box(min(x0, x1), y, max(x0, x1) + 1, y + h); d = y + 4 + (h - 4) * (1 - np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1))); b = a & (PA.yy < d)
    face(c, b, .3); step(c, b & (PA.yy >= d - 2), -1.2); put(c, a & (PA.yy < y + 4), 4.8); put(c, a & (PA.yy == y), 6.6); put(c, a & (PA.yy == y + 3), 2.2)
# 横线的收头：楼板、线脚在哪儿到头（全城坐标），每处一块端头石。(x, 上沿, 下沿, 哪一头 1 西 2 东, 宽)。宽 7 是整块楼板，上沿是踏面，下沿是最底下那条线脚；宽 5 是单独一条线脚。
# 顶在柱子、墩子、楼梯端板上的不用登记。改了楼板跑 tools/oscar_ends_check.py 找有没有漏的
CAPS = [(868, 1590, 1622, 2, 7), (954, 780, 803, 1, 7), (926, 955, 977, 1, 7), (1240, 955, 977, 2, 7), (2010, 1040, 1095, 1, 7), (2790, 1040, 1095, 2, 7), (3262, 1170, 1192, 1, 7), (1248, 1190, 1234, 1, 7), (3130, 1190, 1234, 2, 7),
        (3130, 1350, 1380, 1, 7), (3408, 985, 1007, 1, 7), (4330, 1045, 1067, 1, 7), (4308, 1230, 1252, 1, 7), (4330, 1450, 1472, 1, 7), (464, 1250, 1272, 1, 7), (660, 1250, 1272, 2, 7), (346, 1410, 1438, 1, 7), (731, 1380, 1412, 1, 7), (210, 1510, 1529, 1, 7),
        (1760, 1590, 1612, 2, 7), (2846, 1590, 1612, 1, 7), (2840, 1623, 1652, 2, 7), (3780, 985, 1011, 2, 7), (1802, 1630, 1652, 1, 7),
        (704, 1272, 1284, 1, 5), (346, 1080, 1092, 2, 5), (346, 1396, 1405, 2, 5), (1702, 1402, 1412, 2, 5), (1866, 1432, 1443, 1, 5), (700, 1478, 1488, 1, 5), (959, 1478, 1488, 2, 5), (1499, 1612, 1620, 2, 5), (4216, 1384, 1394, 2, 5)]
def butt(c, x, y0, y1, side, w):
    """端头石：从踏面底下到最底下那条线脚是一整块。里头一道竖缝，前沿的金线和影子都停在缝上；外头朝着金楼的一面亮，背着的一面暗；脚下一道收口，往外挑一格"""
    s = -1 if side == 2 else 1; e = x - 1 if side == 2 else x; col = lambda k, n=1: c.box(min(e + s * k, e + s * (k + n - 1)), top, max(e + s * k, e + s * (k + n - 1)) + 1, y1); top = y0 + (3 if w > 5 else 2); lit = (SRC[0] - x) * s < 0; h = y1 - top
    put(c, col(0, w), half(4.9 - np.floor((PA.yy - top) / max(h, 1) * 3) * .35 + noise(c, 7, 9, 611) * .45)); put(c, col(w), 1.5); put(c, col(w - 1), 5.8 if not lit else 4.2)
    if lit: put(c, col(0), 7.2)
    else: put(c, col(1), 3); put(c, col(0), 1.8)
    put(c, col(0, w + 1) & (PA.yy < top + 1), 2.4)                         # 石棱底下的一道影
    if w > 5: z = c.box(min(e - s, e + s * (w - 1)), y1 - 4, max(e - s, e + s * (w - 1)) + 1, y1); put(c, z, 4.6 if lit else 3.8); put(c, z & (PA.yy < y1 - 3), 7 if lit else 5.8); put(c, z & (PA.yy >= y1 - 1), 1.8)
    else: put(c, col(0, w) & (PA.yy >= y1 - 1), 1.6)
def caps(m, image):
    """整城拼好以后，照 CAPS 把端头石一块块放上去；外头挨着墙的，影子落在墙上"""
    b = np.array(m)
    for x, y0, y1, side, w in CAPS:
        a, e = (x, x + (4 if w > 5 else 2)) if side == 2 else (x - 2, x); q = b[y0 + 5:y1 + 3, a:e]; k = (q[..., 3] > 0) & (q[..., 2] > q[..., 0]); k[-3:] &= np.arange(e - a)[None] < e - a - 1; q[..., :3][k] = (q[..., :3][k] * (.74 if side == 2 else .82)).astype(np.uint8)
    g = b[1410:1444, 700:702]; g[g[..., 3] == 0] = (27, 26, 38, 255)        # 二楼楼板右头和前面那根墩子之间，原来漏了一格天
    b[1614:1622, 944:946] = b[1622, 944:946]                               # 楼梯口的双柱在楼板前面，左边那道亮棱一直通到上头，后面的线脚不露出来
    m.paste(Image.fromarray(b), (0, 0))
    for x, y0, y1, side, w in CAPS: ox, oy = x - 20, y0 - 4; HERE[:] = (ox, oy); SRC[0] = L.MID - ox; c = PA.room(40, y1 - y0 + 12); butt(c, 20, 4, y1 - oy, side, w); m.alpha_composite(image(c), (ox, oy))
def belly(c, x0, x1, y, end=0):
    """楼板的底面：七格石头，和底下的墙是接着的，影子从这儿一直淡到墙上"""
    face(c, c.box(x0, y, x1, y + 7)); eave(c, x0, x1, y, end)
def neck(c, x0, x1, y, l, seed, lit=0, till=None):
    """墩子顶到楼板底：楼板在这张画布上，墩子在另一张上，它最上头这七格画在这里，影子照样落在它身上。l、seed、lit 和那根墩子写一样的"""
    k = [v.copy() for v in (c.m, c.l, c.r, c.g)]; corner(c, x0, x1, y, y + 7, l, seed, lit or (1 if SRC[0] > (x0 + x1) / 2 else -1)); eave(c, x0, x1, y); out = ~c.box(x0, y, x1 if till is None else till, y + 7)
    for v, o in zip((c.m, c.l, c.r, c.g), k): v[out] = o[out]
CITY = [True]                                                          # 正在画城里的画布（石面按整座城的坐标）。金楼、会动的小东西不在城的格子上，画它们时关掉，影子照作者认可的老样子
def cast(c, x0, x1, y, h=6):
    """檐口、线脚底下那道短影子：贴着檐口最深，三步淡掉，每一步的边都是斜着折的。石头以外的东西（窗、门、招牌）也一起暗"""
    if h <= 0: return
    g = np.clip(np.arange(c.w) + HERE[0], 0, L.W - 1); a = c.box(x0, y, x1 + 1, y + 2 * h) & (PA.xx >= x0 + (PA.yy - y) * .5); k = min(2.6, h * .32)
    [c.shade(a & (PA.yy - y + zig(181 + i + int(y + HERE[1]), k * m, 5, 12, L.W)[g] < h * q), -d) for i, (q, d, m) in enumerate(((.45, .9, .6), (.95, .9, 1), (1.45, .7, 1.2)))]
def eave(c, x0, x1, y, end=0):
    """楼板投下来的影子：y 是影子起头的那一行，一层层高低不平地淡掉，没有一条直边。墙在另一张画布上的，照同一个 y 再叫一次，两边正好接上。end：1 西头、2 东头、3 两头悬空，影子到头斜着收"""
    g = np.clip(np.arange(c.w) + HERE[0], 0, L.W - 1); t = PA.yy - y; a = c.box(x0, y, x1, y + 28); t = t + (np.clip(x0 + 12 - PA.xx, 0, 12) if end & 1 else 0) + (np.clip(PA.xx - x1 + 12, 0, 12) if end & 2 else 0)
    [step(c, a & (t + zig(81 + i + int(y + HERE[1]), m, 5, 12, L.W)[g] < h), -d) for i, (h, d, m) in enumerate(((4, .5, 2), (9, .6, 4), (15, .5, 5), (21, .4, 5)))]
def sill(c, x0, x1, y):
    """栏杆脚下的窗台石：一条，前沿亮，底下一道影"""
    z = c.box(x0, y, x1, y + 5); face(c, z, .5, "sill"); put(c, z & (PA.yy < y + 1), 6); put(c, z & (PA.yy >= y + 4), 1.8); step(c, c.box(x0 + 1, y + 5, x1, y + 7), -.7)
def spill(c, x, y, rx, ry, top=0):
    """窗里的光落到身边的石头上：三圈，一圈比一圈暗，只变亮，不掺色：石头是蓝的，掺一点金就发灰"""
    d = np.hypot((PA.xx - x) / rx, (PA.yy - y) / ry) + noise(c, 19, 13, int(x)) * .12; q = np.select([d < .5, d < .76, d < 1], [3, 2, 1], 0); a = (q > 0) & (c.m == M["stone"]) & (PA.yy >= top); c.l[a] += q[a] * .45
def impost(c, x0, x1, y, l):
    """拱脚石"""
    z = c.box(x0, y - 1, x1, y + 5); put(c, z, half(l + .9 - (PA.yy - y) * .22)); put(c, z & (PA.yy < y), l + 2.2); put(c, z & (PA.yy >= y + 4), l - 1.2)
def foot(c, x0, x1, y, l):
    """墩子脚：两级，下头那级宽两格，都有亮棱"""
    for o, a, b in ((1, y - 15, y - 8), (3, y - 8, y)): z = c.box(x0 - o, a, x1 + o, b); put(c, z, half(l + .5 - (PA.xx - x0) / (x1 - x0) * .6)); put(c, z & (PA.yy < a + 1), l + 2.2); put(c, z & (PA.yy >= b - 1), l - 1)
def lamp(c, x, y0, n):
    """拱顶石上垂下来的吊灯：铜杆、一只白玻璃球"""
    PA.molding(c, x - 4, x + 5, y0 - 1, ((2, 7, 0), (2, 4.6, -1)), "copper", cast=0); c.rect(x, y0 + 2, x + 1, y0 + n, "copper", 5.4); PA.globe(c, x, y0 + n + 5, 5)
def lunette(c, k, base, near=.5, s=1, warm=0.):
    """半圆高窗：石头窗套，里头的灯从铁栅后头透上来。k 正中，base 窗台，near 里头多亮"""
    o = c.disc(k + .5, base, 23, 21) & (PA.yy < base); i_ = c.disc(k + .5, base, 19, 17) & (PA.yy < base); put(c, o, half(3.6 + near * .4 + s * (PA.xx - k) / 40)); put(c, o & ~np.roll(o, 1, 0), 5); put(c, i_, half(1.5 + near * 2 + warm + (PA.yy - base) / 17 * 1.4 - np.abs(PA.xx - k) / 19), "amber"); put(c, i_ & ~np.roll(i_, 3, 0), 1.2)
    for g in (-12, -4, 4, 12): put(c, c.box(k + g, base - 20, k + g + 1, base) & i_, 1.6)
    put(c, c.box(k - 19, base - 8, k + 20, base - 7) & i_, 1.6); z = c.box(k - 25, base, k + 26, base + 3); put(c, z, half(3.8 - (PA.yy - base) * .6)); put(c, z & (PA.yy < base + 1), 5.6)
def tall(c, x0, x1, y0, y1, seed, drape=0, who=()):
    """交易所楼上的高窗：铜框，里头是还没下班的营业厅。drape：拉上几成的厚帘子"""
    from .scenes import crowd
    PA.frame(c, x0 - 4, y0 - 4, x1 + 4, y1, 4, "copper", 5); PA.coffer(c, x0, x1, y0, y1, seed, 4.6); m = (x0 + x1) // 2; g = c.box(x0, y0, x1, y1); PA.chandelier(c, m, y0 + 26, 20, 2)
    k = K(c.w, c.h); crowd(k, [(w, m + d, y1 + 4, 0, f, "l", .5) for w, d, f in who]); k.m[~g] = 0; c.over(k); c.rect(x0, y1 - 22, x1, y1, "wood", 3.4); c.rect(x0, y1 - 22, x1, y1 - 20, "gold", 7)
    for s, p in ((1, x0), (-1, x1)):
        w = 6 + int(drape * (x1 - x0) * .4); q = c.box(min(p, p + s * w), y0, max(p, p + s * w), y1); f = np.floor(((PA.xx - p) * s + (PA.yy - y0) * .04) % 7); put(c, q, np.where(f < 2, 3.8, np.where(f < 5, 2.8, 1.7)) - (PA.yy - y0) / (y1 - y0), "wine")
    c.rect(m, y0, m + 2, y1, "copper", 4); c.rect(m, y0, m + 1, y1, "copper", 7); t = y0 + 44; c.rect(x0, t, x1, t + 2, "copper", 4.6); c.rect(x0, t, x1, t + 1, "copper", 7.6); PA.gleam(c, x0, y0, x1, t, seed, .9); PA.molding(c, x0 - 8, x1 + 8, y1, ((2, 7.4, 1), (3, 4.6, 0)), cast=4); q = c.box(x0 - 8, y0 - 11, x1 + 8, y0 - 4); put(c, q, half(4.2 - (PA.yy - y0 + 11) * .2)); put(c, q & (PA.yy < y0 - 10), 6)
SPANS = [(1796, 1906), (1934, 2125), (2153, 2344), (2456, 2647), (2675, 2866)]
def passage():
    """穿堂：喷泉那块大台基的肚子打通。五孔石拱，拱外就是城；正中托着喷泉的厚墩子上开着银行的夜间存款窗，光从这儿往两边走。东头一座小石桥跨过扶梯的天井，上几级台阶就是金街。
    底下那条是金库的高窗：金库里的灯从铁栅后头透上来"""
    ox, oy = 1700, 1230; c = PA.room(1560, 228); X = lambda v: v - ox; F, T, S = 1380 - oy, 1237 - oy, 1304 - oy; m = X(L.MID); sp = [(X(p), X(q)) for p, q in SPANS]
    Y0 = 1235 - oy; arcade(c, sp, T, S, 1253 - oy, F, 3.2, 700, m, roof=Y0); 
    planes(c, c.box(X(1782), T, X(1787), F), 2.4, 1.6, 703, m, 30); [PA.balustrade(c, p, q, F, 24, "stone", 4, 8, 97) for p, q in sp]
    corner(c, X(2866), X(2894), T, F, 3.1, 702, -1); impost(c, X(2865), X(2895), S, 3.2)      # 穿堂和小桥共用的一根墩子，两边的拱落在同一块拱脚石上
    # 正中的墩子和存款窗
    a, b = X(2344), X(2456); z = c.box(a, S, b, F); planes(c, z, 3.6, 2, 705, m, 26, .7); corner(c, a, a + 13, S, F, 3, 706, 1); corner(c, b - 13, b, S, F, 3, 707, -1)
    k_ = [v.copy() for v in (c.l, c.g)]; spill(c, m, F - 34, 54, 52, S); side = np.abs(PA.xx + .5 - m) > 36; c.l[side], c.g[side] = k_[0][side], k_[1][side]
    for x in (m - 36, m + 36): MA_col(c, x, S - 26, F)
    y0, y1 = F - 64, F - 26; w = 24; PA.frame(c, m - w - 4, y0 - 4, m + w + 4, y1 + 2, 4, "copper", 5.4); g = c.box(m - w, y0, m + w, y1); d = np.hypot((PA.xx - m) / 30, (PA.yy - y0 - 9) / 34); put(c, g, half(9.4 - np.floor(d * 5) * .9), "amber"); from .scenes import crowd
    k = K(c.w, c.h); crowd(k, [("鸮", m - 2, F - 6, 0, 1, "l", .5)]); k.m[~g] = 0; c.over(k); c.rect(m - w, y1 - 7, m + w, y1, "wood", 4.4); c.rect(m - w, y1 - 7, m + w, y1 - 5, "gold", 7.4); goods.bars(c, m - w, m + w, y0, y1 - 7)
    q = c.box(m - w - 7, y1 + 2, m + w + 7, y1 + 6); put(c, q, half(5.4 - (PA.yy - y1) * .5)); put(c, q & (PA.yy < y1 + 3), 8); st = c.box(m - 29, y1 + 6, m + 29, F - 5) | c.box(m - 26, y1 + 6, m + 26, F); planes(c, st, 3.8, 3, 709, m, 20, .5, .6, .5, 0); cast(c, m - 29, m + 28, y1 + 6, 4)
    from .ground import fascia; fascia(c, m - 34, m + 35, y0 - 25, 18, "夜间存款", "wood");
    for i, (p, q) in enumerate(sp): lamp(c, (p + q) // 2, 1259 - oy, 13 if i % 2 else 17)
    for x in (2212, 2566): bench_(c, X(x), F)
    # 跨天井的小桥：一孔浅拱，两头咬进墙垛
    # 接头：楼板压在两根大墙垛上，拱圈两脚落在墙垛的拱脚石上；楼板往东接着走，变成金街墙上的一道腰线，到楼角的墙垛为止；石阶站在楼板上，顶上一级和金街的地齐平
    p, q = X(2894), X(3096); a = c.box(p, F + 18, q, F + 66); planes(c, a, 3, 1.6, 711, m, 40, .5, cracks=0); arch(c, p, q, F + 62, F + 31, 3.6, 712, m, c.h, 9, 5); [impost(c, u, v, F + 62, 3.5) for u, v in ((X(2866), p + 1), (q - 1, X(3130)))]
    PA.balustrade(c, X(2894), X(3084), F, 22, "stone", 4, 8, 95); edge(c, X(1764), X(1866), F); edge(c, X(2866), X(3240), F); neck(c, X(2866), X(2894), F + 15, 3.2, 61); neck(c, X(3096), X(3130), F + 15, 3.4, 62)
    # 金库的高窗
    t0, t1 = F + 21, F + 55; a = c.box(X(1866), t0, X(2866), t1); face(c, a); edge(c, X(1866), X(2866), F)
    for i, x in enumerate(range(1916, 2830, 76)):
        if x == 2828: continue
        lunette(c, X(x), t1 - 5, max(0, 1 - abs(x - 2330) / 420), 1 if x < 2330 else -1, (i % 3 == 1) * .7)
    PA.molding(c, X(1866), X(2866), 1432 - oy, ((2, 6, 0), (5, 4.2, 0), (2, 5.4, 0)), cast=0); c.rect(X(1866), 1433 - oy, X(1867), 1441 - oy, "stone", 2.6)
    MA.stairs(c, X(3082), F, X(3130), 1350 - oy, 5, F, 4.4, 717, False, True); return c, ox, oy
def MA_col(c, x, y0, y1): PA.column(c, x, y0, y1, 14, "stone", 4.6, True, "gold", .1)
def bench_(c, x, y):
    from .west import bench; bench(c, x, y)
def gap():
    """楼缝：典当行到头，金库开始，两栋楼中间露出后面的街。梯子靠在典当行的墙头上；一孔拱连着两边，上头托着店街。脚底下是托住老街的石拱"""
    ox, oy = 1690, 1396; c = PA.room(182, 236); X = lambda v: v - ox; Y = lambda v: v - oy; F = Y(1590); G = Y(1630); T = Y(1402); g = X(1790)
    a = c.box(X(1702), T, X(1866), F); face(c, a); eave(c, X(1702), X(1866), Y(1395)); c.bx = np.zeros((c.h, c.w)); from .ground import wash; wash(c, X(1690), Y(1528), 16, 34, 1.4); arch(c, X(1744), X(1832), Y(1448), Y(1418), 3.5, 733, X(1866), F + 3);
    corner(c, X(1733), X(1744), Y(1448), F, 3.2, 735, 1); corner(c, X(1832), X(1866), Y(1448), G, 3.1, 736, 1); foot(c, X(1832), X(1866), G, 3.4); impost(c, X(1732), X(1745), Y(1448), 3.2); impost(c, X(1831), X(1866), Y(1448), 3.2);
    sill(c, X(1771), X(1832), F); PA.balustrade(c, X(1744), X(1832), F, 24, "stone", 4, 8, 94); [put(c, c.box(X(p), F - 7, X(q), F), 3.6) or put(c, c.box(X(p), F - 7, X(q), F - 6), 5.4) for p, q in ((1702, 1742),)]; return c, ox, oy
def under_w():
    """脚底下：整座城架在石拱上，低处的城从拱里露出来。只画镜头照得到的那一截再往下一点。这是地铁厅底下那排"""
    ox, oy = 0, 1764; c = PA.room(1500, 96); X = lambda v: v - ox; Y = lambda v: v - oy
    n = 11; arcade(c, [(X(14 + round(i * 136.9)), X(14 + round(i * 136.9) + 103)) for i in range(n)], Y(1778), Y(1856), Y(1797), c.h, 2.7, 811, X(2400), .9, 8, Y(1775)); return c, ox, oy
def under():
    """典当行到金库底下，连着楼缝里那五级台阶"""
    ox, oy = 1486, 1586; c = PA.room(1394, 274); X = lambda v: v - ox; Y = lambda v: v - oy; H = c.h
    arcade(c, [(X(1514), X(1602)), (X(1630), X(1718))], Y(1605), Y(1690), Y(1628), H, 2.7, 751, X(1660), .9, 8); n = 5; w = (2852 - 1844 - 28 * (n - 1)) / n; arcade(c, [(X(1844 + round(i * (w + 28))), X(1844 + round(i * (w + 28) + w))) for i in range(n)], Y(1650), Y(1746), Y(1668), H, 2.7, 761, X(2330), .9, 9, Y(1644), X(2846))
    # 楼缝下到金库的五级台阶：西头的墩子托着店街的楼板，东头的墩子托着金库的地，中间一孔小拱托着台阶；石头从踏步一直连到拱圈，不另贴一块
    tr = c.box(X(1732), Y(1604), X(1760), Y(1700)) | c.box(X(1760), Y(1590), X(1834), Y(1630)) | c.box(X(1760), Y(1590), X(1802), Y(1700)) | c.box(X(1802), Y(1650), X(1830), Y(1700)); face(c, tr)
    MA.stairs(c, X(1810), Y(1630), X(1760), Y(1590), 5, Y(1700), 4.4, 10, False, True); eave(c, X(1732), X(1764), Y(1605), 2); edge(c, X(1802), X(1836), Y(1630), 11, 1)
    arch(c, X(1756), X(1802), Y(1690), Y(1667), 3.3, 774, X(1812), H, 7, 5); corner(c, X(1718), X(1756), Y(1690), H, 2.8, 775, 1); corner(c, X(1802), X(1830), Y(1690), H, 2.8, 771, 1); impost(c, X(1717), X(1757), Y(1690), 2.8); impost(c, X(1801), X(1831), Y(1690), 2.8); return c, ox, oy
def under_e():
    """扶梯天井、食堂、后门、会员街底下那排"""
    ox, oy = 2866, 1600; c = PA.room(1798, 260); X = lambda v: v - ox; Y = lambda v: v - oy
    n = 9; w = (4650 - 2880 - 28 * (n - 1)) / n; arcade(c, [(X(2880 + round(i * (w + 28))), X(2880 + round(i * (w + 28) + w))) for i in range(n)], Y(1606), Y(1706), Y(1626), c.h, 2.7, 781, X(2400), .9, 9); return c, ox, oy
def dock():
    """会员街底下的两孔大拱，连着西头那面墙一起画：西头一根墙垛从金街的檐口底下一直落到地，拱脚落在它身上；东头一根靠着黑楼"""
    ox, oy = 4200, 1350; c = PA.room(480, 246); X = lambda v: v - ox; Y = lambda v: v - oy; F, S, m = Y(1590), Y(1536), X(2400)
    a = c.box(X(4216), Y(1366), X(4330), S + 2) | c.box(X(4330), Y(1366), X(4342), Y(1450)) | c.box(X(4330), Y(1472), X(4664), S + 2); planes(c, a, 3, 1.3, 795, m, 42, .5, cracks=0); eave(c, X(4330), X(4664), Y(1467), 1)
    corner(c, X(4424), X(4452), S, F, 3, 798, -1); H = [arch(c, X(p), X(q), S, Y(1494), 3.6, 795 + i, m, F, 8) for i, (p, q) in enumerate(((4246, 4424), (4452, 4630)))]
    for p, q in ((4216, 4246), (4630, 4664)): corner(c, X(p), X(q), Y(1366 if p < 4300 else 1467), F, 3, 797 + p % 3, 1 if p < 4300 else -1)
    eave(c, X(4216), X(4246), Y(1367)); eave(c, X(4630), X(4664), Y(1467))
    [PA.balustrade(c, X(p), X(q), F, 22, "stone", 3.6, 8, 89) for p, q in ((4246, 4424), (4452, 4630))]
    for p, q in ((4216, 4246), (4424, 4452), (4630, 4664)): impost(c, X(p) - 1, X(q) + 1, S, 2.9); foot(c, X(p), X(q), F, 3.2)
    return c, ox, oy
