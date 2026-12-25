"""前墙怎么让开的两种试法（12-25 第 2 轮，给主对话挑）。六刻.py 加 --甲 / --乙 就用这里的。
甲 = 整面墙从门边往外淡，门边先走、远处后走，没有洞边；乙 = 一块一块让开，块照墙上的砖缝、裂纹分"""
import heapq, zlib
import numpy as np
BAND = {"甲": .62, "乙": .07}                        # 一个像素从全在到全没，占整段的几成
sm = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
def far(h, x0, y0, W, H, spots=None):
    """每个像素离门洞多远，1 = 前墙上最远的地方。(x0, y0) = 这块的左上角，前墙图里的坐标"""
    a, b, c, d = h["d"]["hole"]; Y, X = np.mgrid[y0:y0 + H, x0:x0 + W] if spots is None else spots
    f = lambda X, Y: np.hypot(np.maximum(np.maximum(a - X, X - c + 1), 0), np.maximum(np.maximum(b - Y, Y - d + 1), 0) * 1.15)
    l, t, r, u = next(v for v in h["bx"]); return f(X, Y) / max(f(x, y) for x in (l, r) for y in (t, u))
def cells(a, key):
    """照墙上的暗缝分块。返回每个像素归哪一块"""
    H, W = a.shape[:2]; L = a[..., :3].astype(float) @ [.3, .59, .11]; on = a[..., 3] > 127; g = np.zeros((H, W)); g[:, 1:] += abs(np.diff(L, axis=1)); g[1:] += abs(np.diff(L, axis=0))
    import scipy.ndimage as N
    dark = np.maximum(N.uniform_filter(L, 7) - L, 0); cost = 1 + .5 * g + .9 * dark; rng = np.random.default_rng(zlib.crc32(key.encode())); seeds = []
    for j, y in enumerate(range(4, H + 6, 9)):                                # 块大约 17×9，一行错开半块，像砖
        for x in range(-8 + (j % 2) * 8, W + 9, 17): seeds.append((int(np.clip(y + rng.integers(-2, 3), 0, H - 1)), int(np.clip(x + rng.integers(-4, 5), 0, W - 1))))
    own = np.full((H, W), -1); best = np.full((H, W), 1e9); q = []
    for i, (y, x) in enumerate(seeds): best[y, x] = 0; heapq.heappush(q, (0., y, x, i))
    while q:
        c, y, x, i = heapq.heappop(q)
        if own[y, x] >= 0: continue
        own[y, x] = i
        for v, u in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= v < H and 0 <= u < W and own[v, u] < 0:
                n = c + cost[v, u]
                if n < best[v, u]: best[v, u] = n; heapq.heappush(q, (n, v, u, i))
    return own
_c = {}
def when(mode, h, a, x0, y0, W, H):
    """这块里每个像素什么时候轮到，0～1"""
    T = far(h, x0, y0, W, H); h_, w_ = a.shape[:2]
    if mode == "甲": return T
    k = h["key"]
    if k not in _c:
        own = cells(a, k); n = own.max() + 1; Y, X = np.mgrid[:h_, :w_]; m = np.maximum(np.bincount(own.ravel(), minlength=n), 1); cy, cx = np.bincount(own.ravel(), Y.ravel(), n) / m, np.bincount(own.ravel(), X.ravel(), n) / m
        rng = np.random.default_rng(zlib.crc32(k.encode()) + 1); t = far(h, 0, 0, 0, 0, (cy, cx)) + rng.uniform(-.05, .05, n); _c[k] = np.clip(t, .01, 1)[own]
    Y, X = np.mgrid[y0:y0 + H, x0:x0 + W]; ok = (Y >= 0) & (Y < h_) & (X >= 0) & (X < w_); T[ok] = _c[k][Y[ok], X[ok]]; return T
def front(mode, open_, ease, grown): return (ease(open_) if mode == "甲" else grown(open_)) * (1 + BAND[mode])
def gone(mode, T, f): return sm((f - T) / BAND[mode])
def clear(mode, h, f):
    """她能用多大地方：门洞往外多少像素已经差不多没墙了"""
    l, t, r, u = h["bx"][0]; a, b, c, d = h["d"]["hole"]; D = max(np.hypot(max(a - x, x - c, 0), max(b - y, y - d, 0) * 1.15) for x in (l, r) for y in (t, u))
    return max(0., (f - BAND[mode] * .6) * D - (0 if mode == "甲" else 10))
