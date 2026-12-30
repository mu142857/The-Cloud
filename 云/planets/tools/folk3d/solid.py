"""3D 人物 → 像素格。不用 Blender：身子由会互相融在一起的软零件（距离场）拼成，胳膊接肩、大腿接胯不会露圆头。
坐标照 oscar_look/folk.py：x 朝前（画面右），y 朝上，脚底 0；多一个 z，朝镜头为正。1 单位 = .76 格。平行投影，没有透视。
render() 出每格的 材料、底色档、法线、深度；paint() 再按光从左还是右分档，填进原来的画板 kit.K，颜色还是那套色板。"""
import math, numpy as np
from scipy import ndimage as ndi
SS = 3
V = lambda *a: np.array(a, np.float32)
def turn(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis], np.float32)

# ---- 零件：每个是 (距离函数, 包围盒低角, 高角)
def limb(*pts, flat=1.0):
    """一串 (点, 半径) 连成会变粗细的肢体，拐弯的地方是圆滑过渡的。flat<1：前后厚、左右薄"""
    P = [np.asarray(p, np.float32) for p, _ in pts]; R = [float(r) for _, r in pts]
    def d(p):
        o = None
        for a, b, ra, rb in zip(P, P[1:], R, R[1:]):
            ab = b - a; q = p - a; t = np.clip(q @ ab / max(float(ab @ ab), 1e-6), 0, 1); e = q - t[:, None] * ab
            if flat != 1: e = e * V(1, 1, 1 / flat)
            v = (np.sqrt((e * e).sum(1)) - (ra + (rb - ra) * t)) * min(1, flat); o = v if o is None else np.minimum(o, v)
        return o
    m = max(R); return d, np.min(P, 0) - m, np.max(P, 0) + m
def egg(c, r, R=None):
    c, r = np.asarray(c, np.float32), np.asarray(r, np.float32)
    def d(p):
        q = p - c; q = q if R is None else q @ R
        k0 = np.sqrt(((q / r) ** 2).sum(1)); k1 = np.sqrt(((q / (r * r)) ** 2).sum(1)); return k0 * (k0 - 1) / np.maximum(k1, 1e-4)
    m = r.max(); return d, c - m, c + m
def block(c, h, R=None, round_=.6):
    c, h = np.asarray(c, np.float32), np.asarray(h, np.float32) - round_
    def d(p):
        q = p - c; q = np.abs(q if R is None else q @ R) - h; return np.sqrt((np.maximum(q, 0) ** 2).sum(1)) + np.minimum(q.max(1), 0) - round_
    m = float(np.linalg.norm(h) + round_ * 2); return d, c - m, c + m
def drape(rows, wave=0, folds=6, ph=0, open_=None):
    """衣服：从上到下一圈一圈的腰围。rows = [(y, 中心x, 中心z, 前后半径, 左右半径)…] 从高到低。wave：下摆的褶有多深，越往下越深。open_ = (从哪往下, 宽)：前襟开着"""
    a = np.array(sorted(rows), np.float32); Y = a[:, 0]
    def d(p):
        y = p[:, 1]; f = lambda i: np.interp(y, Y, a[:, i]); rx, rz = f(3), f(4); x, z = p[:, 0] - f(1), p[:, 2] - f(2)
        k = np.sqrt((x / rx) ** 2 + (z / rz) ** 2); g = np.arctan2(z / rz, x / rx); s = 1.0
        if wave: s = 1 + wave * np.clip((Y[-1] - y) / (Y[-1] - Y[0]), 0, 1) ** 1.5 * np.cos(g * folds + ph)
        e = (k - s) * np.minimum(rx, rz)
        e = np.maximum(e, np.maximum(Y[0] - y, y - Y[-1]))
        if open_: e = np.maximum(e, np.minimum(open_[0] - y, 9) * 0 + np.where(y < open_[0], (open_[1] * (open_[0] - y) / (open_[0] - Y[0]) - np.abs(z)) * (x > 0), -9))
        return e * .8
    m = np.maximum(a[:, 3], a[:, 4]) * (1 + abs(wave)); return d, V((a[:, 1] - m).min(), Y[0], (a[:, 2] - m).min()), V((a[:, 1] + m).max(), Y[-1], (a[:, 2] + m).max())
def slab(f, lo, hi): return f, V(*lo), V(*hi)

class Body:
    """一层一层的东西。add(材料, 底色档, 零件…, k=融合宽度, tint=按位置换材料的函数)"""
    def __init__(s, k=.76, w=96, h=100, yaw=14, x0=48, y0=98): s.k, s.w, s.h, s.x0, s.y0 = k, w, h, x0, y0; s.L = []; s.marks = []; s.R = turn("y", -yaw)
    def add(s, m, l, *parts, k=2.0, tint=None, crisp=False): s.L.append((m, l, parts, k, tint, crisp)); return s
    def mark(s, p, m, l, shape=((0, 0),), deep=2.5): s.marks.append((np.asarray(p, np.float32), m, l, shape, deep))      # 眼睛、扣子：一两格的小点，被挡住就不画
    def dist(s, layer, p):
        o = None; k = layer[3]
        for f, lo, hi in layer[2]:
            v = f(p)
            if o is None: o = v
            elif k: h = np.maximum(k - np.abs(o - v), 0) / k; o = np.minimum(o, v) - h * h * k * .25
            else: o = np.minimum(o, v)
        return o
    def all(s, p):
        o = np.full(len(p), 1e3, np.float32); w = np.full(len(p), -1)
        for i, q in enumerate(s.L): v = s.dist(q, p); b = v < o; o[b] = v[b]; w[b] = i
        return o, w
    def view(s, p): return p @ s.R.T
    def render(s):
        W, H = s.w * SS, s.h * SS; X, Y = np.meshgrid((np.arange(W) + .5) / SS, (np.arange(H) + .5) / SS); vx, vy = (X - s.x0 - .5) / s.k, (s.y0 + .5 - Y) / s.k
        dep = np.full((H, W), -1e3, np.float32); who = np.full((H, W), -1); nor = np.zeros((H, W, 3), np.float32); pos = np.zeros((H, W, 3), np.float32); back = s.R[2]      # 视线在人物坐标里的方向
        for i, q in enumerate(s.L):                                                          # 一层一层走光线，各管各的框，快
            lo = np.min([a for _, a, _ in q[2]], 0) - q[3]; hi = np.max([b for *_, b in q[2]], 0) + q[3]
            c = np.array([[(lo, hi)[a][0], (lo, hi)[b][1], (lo, hi)[g][2]] for a in (0, 1) for b in (0, 1) for g in (0, 1)]) @ s.R.T
            on = (vx >= c[:, 0].min()) & (vx <= c[:, 0].max()) & (vy >= c[:, 1].min()) & (vy <= c[:, 1].max()); iy, ix = np.nonzero(on)
            if not len(iy): continue
            z = np.full(len(iy), c[:, 2].max() + .5, np.float32); zmin = c[:, 2].min(); base = np.stack([vx[on], vy[on], np.zeros(len(iy))], 1).astype(np.float32) @ s.R; live = np.arange(len(iy)); hit = np.zeros(len(iy), bool)
            for _ in range(70):
                v = s.dist(q, base[live] + z[live, None] * back); h = v < .06; hit[live[h]] = True; z[live] -= np.where(h, 0, np.maximum(v, .05) * .9); live = live[~h & (z[live] > zmin)]
                if not len(live): break
            g = hit & (z > dep[iy, ix]); iy, ix, z = iy[g], ix[g], z[g]; p = base[g] + z[:, None] * back
            if not len(p): continue
            e = .35; n = np.stack([s.dist(q, p + V(*(e * np.eye(3)[a]))) - s.dist(q, p - V(*(e * np.eye(3)[a]))) for a in range(3)], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-5)
            dep[iy, ix] = z; who[iy, ix] = i; nor[iy, ix] = n @ s.R.T; pos[iy, ix] = p
        return dep, who, nor, pos
    def cells(s):
        """每格投票：材料、底色档取最多的那种，法线和深度取那种的平均"""
        dep, who, nor, pos = s.render(); names = []; kid = np.full(who.shape, -1)
        for i, q in enumerate(s.L):
            on = who == i
            if not on.any(): continue
            if q[4]:
                p = pos[on]; lab = np.zeros(len(p), int) - 1; base = len(names); names.append((q[0], q[1], i)); lab[:] = base
                for m, l, f in q[4]: b = f(p); names.append((m, l, i)); lab[b] = len(names) - 1
                kid[on] = lab
            else: names.append((q[0], q[1], i)); kid[on] = len(names) - 1
        f = lambda a: a.reshape(s.h, SS, s.w, SS, *a.shape[2:]).swapaxes(1, 2).reshape(s.h, s.w, SS * SS, *a.shape[2:])
        K, D, NN = f(kid), f(dep), f(nor); cnt = np.stack([(K == i).sum(2) for i in range(len(names))], 2); win = cnt.argmax(2); full = (K >= 0).sum(2) * 2 >= SS * SS; win[~full] = -1
        a = (K == win[..., None]); c = np.maximum(a.sum(2), 1); return names, win, np.where(full, (np.where(a, D, 0)).sum(2) / c, -1e3), (NN * a[..., None]).sum(2) / c[..., None]
    def shoot(s): s.got = s.cells(); return s
    def paint(s, c, lit="l", warm=.0, red=.1, dark=0.0, hard=1.0, edge=True):
        """填进画板 c（kit.K）。一块面分四档：朝光、平、背光、最暗，再加朝光侧一道边"""
        from oscar_look.kit import M
        names, win, D, N = s.got; on = win >= 0; sg = -1 if lit == "l" else 1; L = V(sg * .74, .5, .46); L /= np.linalg.norm(L); v = (N @ L)
        q = np.select([v > .74, v > .34, v > -.08], [1.5, .1, -1.2], -2.3) * hard; idx = np.arange(len(names))
        for i in idx:                                                                        # 零碎的小块并进旁边
            a = win == i
            for lv in np.unique(q[a]):
                lab, n = ndi.label((q == lv) & a); sz = ndi.sum(np.ones_like(lab), lab, range(1, n + 1)) if n else []
                for j, z in enumerate(sz, 1):
                    if z < 3: r = lab == j; e = ndi.binary_dilation(r) & a & ~r; q[r] = np.median(q[e]) if e.any() else q[r]
        P = np.pad(D, 1, constant_values=-1e3); m = [n[0] for n in names]; l = np.array([n[1] for n in names] or [0], float)
        for dy, dx, d in ((1, -sg * -1, 1.1), (1, 0, 1.1)):                                   # 前头的东西在后头压一道影
            o = P[1 - dy:1 - dy + s.h, 1 + (sg if dx else 0):1 + (sg if dx else 0) + s.w]; q[on & (o > D + 2.6) & (o > -900)] -= d
        lay = np.array([n[2] for n in names] + [-1])[win]; p = np.pad(on, 1); side = ~(p[1:-1, :-2] if sg < 0 else p[1:-1, 2:]); up = ~p[:-2, 1:-1]; fat = ndi.uniform_filter(on.astype(float), 5) > .5
        e = on & (side | (up & (N[..., 0] * sg > -.2))) & fat; e &= edge; q[e] += 1.5
        g = np.where(N[..., 0] * sg > .1, warm * .7, warm * .2) + e * warm * .4
        c.m[on] = np.array([M[x] for x in m])[win[on]]; c.l[on] = (l[win] + q - dark)[on]; c.r[on] = red; c.g[on] = g[on]
        for p, mm, ll, shape, deep in s.marks:
            x, y, z = s.view(p); X, Y = int(round(s.x0 + x * s.k)), int(round(s.y0 - y * s.k))
            for dx, dy, *o in shape:
                a, b = X + dx, Y + dy
                if 0 <= a < s.w and 0 <= b < s.h and on[b, a] and z > D[b, a] - deep: c.m[b, a] = M[o[0] if o else mm]; c.l[b, a] = (o[1] if o else ll); c.g[b, a] = warm * .3
        return c
