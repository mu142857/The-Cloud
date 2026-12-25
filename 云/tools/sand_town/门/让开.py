"""前墙怎么让开（12-25 第 2 轮定的甲）：整面墙从门边往外淡，门边先走、远处后走，没有洞边。和 scripts/door.gd、door_part.gdshaderinc 同一套算法，改一处要改三处"""
import numpy as np
BAND = .3                                           # 一个像素从全在到全没，占整段的几成
LEAF = .2                                           # 门扇、帘子等她挤过去了才淡
AIRY = {"sand_yaopo/peng": 2}                       # 坯棚大半是空的，数出来的要压
sm = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
off = lambda X, Y, g: np.hypot(np.maximum(np.maximum(g[0] - X, X - g[2]), 0), np.maximum(np.maximum(g[1] - Y, Y - g[3]), 0) * 1.15)
def reach(h): l, t, r, u = h["bx"][0]; return max(off(x, y, h["d"]["hole"]) for x in (l, r) for y in (t, u))
def when(h, x0, y0, W, H):
    """这块里每个像素什么时候轮到，0～1。(x0, y0) = 左上角，前墙图里的坐标"""
    Y, X = np.mgrid[y0:y0 + H, x0:x0 + W] + .5; return off(X, Y, h["d"]["hole"]) / reach(h)
def front(open_, ease): return ease(open_) * (1 + BAND)
def gone(T, f): return sm((f - T) / BAND)
def clear(h, f): return max(0., (f - BAND * .6) * reach(h))      # 门洞往外多少像素已经差不多没墙了
def lines(size, a, b, grid=12.):
    out = [0.]
    for v in (min(max(a, 0), size), min(max(b, 0), size), size):
        s = out[-1]; n = int(np.ceil((v - s) / grid)); out += [round(s + (v - s) * (i + 1) / n) for i in range(n)]
    return np.array(out, float)
def net(h):
    """door.gd 的 _net：前墙切成格子，每个角什么时候轮到"""
    g = h["d"]["hole"]; W, H = h["size"]; xs, ys = lines(W, g[0], g[2]), lines(H, g[1], g[3])
    return xs, ys, off(xs[None], ys[:, None], g) / reach(h)
def share(h, f):
    """整面墙没了几成：在屋子那个框里均匀点 12×8 个点（图里框外头多半是透明的），door.gd 的 _share"""
    l, t, r, u = h["bx"][0]; X, Y = np.meshgrid(l + (np.arange(12) + .5) / 12 * (r - l), t + (np.arange(8) + .5) / 8 * (u - t)); return float(gone(off(X, Y, h["d"]["hole"]) / reach(h), f).mean()) ** AIRY.get(h.get("key"), 1)
