"""埋在土里的东西和洞（打磨第一轮第 2 件，第二版）。
规矩（主对话 12-25）：不许像贴上去的纸片。先算鼓出来多高，再按灯在哪边算亮暗；边让土咬住，有圆有缺；地层的横纹绕着它弯。宁可一屏只有一块好的。"""
from 镇 import *; from 新土 import *; import 集桥; from 集桥 import L, timber
from PIL import ImageFilter
WOOD = 集桥.WOOD = KG.ramp([(.20, .046, 25), (.28, .054, 30), (.36, .058, 36), (.44, .060, 44), (.52, .062, 50), (.60, .064, 56), (.68, .066, 62), (.76, .070, 68), (.84, .062, 76), (.92, .046, 86)], 37)      # 地底下的木头和根
EARTH = KG.ramp([(.20, .054, 25), (.28, .060, 28), (.36, .062, 33), (.44, .064, 40), (.52, .066, 48), (.60, .070, 56), (.68, .076, 62), (.76, .078, 68), (.84, .066, 76), (.92, .046, 86)], 37)      # 埋在土里的石头和墙：和红土一个色相
def win(B, clip, x0, y0, x1, y1):                        # 只在一小窗里算；a 是同一张图的一角，画了就是画在原图上
    i0, j0, i1, j1 = (int(v) for v in (max(x0 - B.x0, 0), max(y0 - B.y0, 0), min(x1 - B.x0, B.w), min(y1 - B.y0, B.h))); s = np.s_[j0:j1, i0:i1]; W = Board.__new__(Board); W.x0, W.y0, W.w, W.h = B.x0 + i0, B.y0 + j0, i1 - i0, j1 - j0; W.X, W.Y, W.a, W.xs, W.flat = B.X[s], B.Y[s], B.a[s], B.xs[i0:i1], B.flat[s]; return W, clip[s]
def _f(m, n, F): return np.array(Image.fromarray(m.astype(np.uint8) * 255).filter(F(2 * n + 1))) > 0
def erode(m, n): return _f(m, n, ImageFilter.MinFilter)
def grow(m, n): return _f(m, n, ImageFilter.MaxFilter)
def tidy(m): return grow(erode(m, 1), 1) & m | erode(grow(m, 1), 1) & m      # 掉单的毛点去掉
def far(m, n):                                          # 离 m 几格（到 n 为止）
    d = np.where(m, 0., 99.); g = m
    for k in range(1, n + 1): h = _f(g, 1, ImageFilter.MaxFilter) if k % 2 else g | np.roll(g, 1, 0) | np.roll(g, -1, 0) | np.roll(g, 1, 1) | np.roll(g, -1, 1); d[h & (d > 98)] = k; g = h
    return d
def soilL(B): return KG.rgb2lab(B.a[..., :3])[..., 0]
def dim(B, m, k): q = m & (B.a[..., 3] > 0); lab = KG.rgb2lab(B.a[q][:, :3]); lab[:, 0] = np.maximum(lab[:, 0] - np.broadcast_to(k, B.X.shape)[q], .188); B.a[q, :3] = KG.lab2rgb(lab)
def wrap(B, clip, cx, cy, a, b, reach=2.0, under=.25):
    """地层绕着弯：石头上头的横纹拱起来，挨得越近弯得越紧；底下的只兜一点点（两头对称就成了一只眼睛）。"""
    B, clip = win(B, clip, cx - a * reach - 2, cy - b * reach - 2, cx + a * reach + 2, cy + b * reach + 2); X, Y = B.X - cx, B.Y - cy; p = np.hypot(X / a, Y / b) + 1e-6; s = np.interp(p, [0, .85, 1.15, 1.5, reach], [0, .10, .52, 1.18, reach]); g = np.clip(.5 - Y / (b * .7), 0, 1); s = p + (s - p) * (under + (1 - under) * g); j = np.clip(np.round(cy + Y * s / p - B.y0).astype(int), 0, B.h - 1); i = np.broadcast_to(np.arange(B.w), j.shape); src = B.a.copy(); q = clip & (p < reach) & clip[j, i]; B.a[q] = src[j[q], i[q]]
def shade3(H, R, lx, ly, seed, X, Y, facets):
    """鼓起来的高度 → 几个大面的亮暗。面是凿出来的：每一面朝一个方向，交界的线是弯的。"""
    z = np.sqrt(np.clip(H, 0, 1)) * R; gy, gx = np.gradient(z); n = np.sqrt(gx ** 2 + gy ** 2 + 1); N = np.stack([-gx / n, -gy / n, 1 / n]); r = np.random.default_rng(seed); jj, ii = np.nonzero(H > .12)
    if len(jj) < 30: return 0 * H, 0 * H + 9
    k = r.choice(len(jj), facets, replace=False); wx = X + 3.2 * bn(X, Y, 19, 13, seed + 21); wy = Y + 3.2 * bn(X, Y, 15, 15, seed + 22); d = np.stack([np.hypot((wx - X[jj[q], ii[q]]) * .8, wy - Y[jj[q], ii[q]]) for q in k]); o = np.argsort(d, 0); near = np.take_along_axis(d, o[:1], 0)[0]; nxt = np.take_along_axis(d, o[1:2], 0)[0]; F = np.stack([N[c][jj[k], ii[k]][o[0]] for c in range(3)]); n = math.hypot(lx, ly) + 1e-6; l = np.array([lx / n * .80, ly / n * .80, .60]); return np.tensordot(l, .62 * F + .38 * N, 1) - .48, nxt - near
def rock(B, clip, cx, cy, w, h, seed, lamp=None, l=.262, k=1., lobes=4, bend=True, bite=1., crumbs=True, sink=.030, tilt=0., flip=1):
    """埋着的大石头。lamp：灯在哪（世界坐标），没给就当上头来的一点光。"""
    whole, wclip = B, clip
    if bend: wrap(B, clip, cx, cy, w / 2 * .96, h / 2 * .96)
    r_ = max(w, h) * .80 + 16; B, clip = win(B, clip, cx - r_, cy - r_, cx + r_, cy + r_); X, Y = B.X - cx, B.Y - cy; r = np.random.default_rng(seed); a, b = w / 2, h / 2; E = []; X0, Y0 = X, Y; X, Y = X * math.cos(tilt) + Y * math.sin(tilt), -X * math.sin(tilt) + Y * math.cos(tilt)
    for q in range(lobes):                              # 几块方方圆圆的疙瘩挤在一起，一头大一头小
        ox, oy = (-.22 * a * flip, .06 * b) if q == 0 else (a * flip * (.20 + .36 * (q - 1)), b * r.uniform(-.42, .42)) if q < 3 else (a * r.uniform(-.7, .2) * flip, b * r.uniform(-.75, -.35)); ra, rb = (a * .70, b * .90) if q == 0 else (a * r.uniform(.34, .52), b * r.uniform(.48, .78)); t = r.uniform(-.5, .5); u, v = (X - ox) * math.cos(t) + (Y - oy) * math.sin(t), -(X - ox) * math.sin(t) + (Y - oy) * math.cos(t); E.append(1 - (np.abs(u / ra) ** 3.2 + np.abs(v / rb) ** 3.2) ** .72)
    X, Y = X0, Y0; S = min(1., max(w, h) / 60); H = np.log(sum(np.exp(9 * np.clip(e, -6, 2)) for e in E)) / 9 + (.20 * bn(B.X, B.Y, 29 * S + 3, 21 * S + 3, seed) + .10 * bn(B.X, B.Y, 11, 8, seed + 1)) * (.5 + .5 * S); low = np.clip(Y / b * .8 + .3, 0, 1); m = (H > 0) & clip & ~((H < bite * (.14 + .50 * low)) & (bn(B.X, B.Y, 23, 11, seed + 2) + .4 * bn(B.X, B.Y, 6, 5, seed + 3) > .20 - .25 * low)); m = tidy(m)
    if m.sum() < 12: return m
    lx, ly = (-.5, -1.) if lamp is None else (lamp[0] - cx, lamp[1] - cy); s, e = shade3(np.where(m, H, np.minimum(H, .02)), min(a, b) * 1.05, lx, ly, seed, B.X, B.Y, max(3, int(3 + 5 * S)))
    q = l + k * np.where(s > 0, .21 * s, .11 * s) - sink * np.clip(Y / b * .8, 0, 1) + .010 * (bn(B.X, B.Y, 23, 7, seed + 5) > .35) - .034 * (e < .9) * (bn(B.X, B.Y, 21, 21, seed + 6) > .25) * (S > .5); n = math.hypot(lx, ly); edge = m & ~np.roll(np.roll(m, int(round(-lx / n * 1.4)), 1), int(round(-ly / n * 1.4)), 0); q = q + .030 * edge * (bn(B.X, B.Y, 13, 13, seed + 7) > -.1); q = np.maximum(q, .205)
    d = far(m, 5); awy = (X * lx + Y * ly) < 0; dim(B, clip & ~m & awy & (d < 3.5 + 3 * bn(B.X, B.Y, 13, 7, seed + 8)), .026); L(B, m, q, EARTH, 1)
    if crumbs:
        for q in range(3): t = r.uniform(.15, 2.9); g = r.uniform(1.05, 1.3); rock(whole, wclip, cx + a * g * math.cos(t), cy + b * g * math.sin(t), r.uniform(7, 15), r.uniform(6, 11), seed + 40 + q, lamp, l, k, 1, False, .5, False)
    return m
def wall(B, clip, x0, x1, yt, yb, seed, lamp=None, l=.268, gone=2, falls=3):
    """埋掉的一段老墙：一块一块的石头，各自鼓着，缝里塞着土；掉了的石头留个坑，看得出墙有多厚；上头塌成斜的，脚下滚着两三块。"""
    whole, wclip = B, clip; cx, cy = (x0 + x1) / 2, (yt * .4 + yb * .6); wrap(B, clip, cx, cy, (x1 - x0) * .50, (yb - yt) * .56, 1.8); B, clip = win(B, clip, x0 - 10, yt - 14, x1 + 12, yb + 12); X, Y = B.X, B.Y; r = np.random.default_rng(seed); lx = -1 if lamp is None or lamp[0] < cx else 1; tilt = r.uniform(-.05, .05); y = Y + tilt * (X - cx) + 1.6 * wave(X, 70, seed + 1); e = [yb]
    while e[-1] > yt - 20: e.append(e[-1] - r.uniform(9, 15))
    e = np.array(e[::-1]); i = np.clip(np.searchsorted(e, y) - 1, 0, len(e) - 2); hi = e[i + 1] - e[i]; fy = y - e[i]; cut = [np.cumsum(np.r_[x0 - r.uniform(4, 22), r.uniform(13, 31, 14)]) for _ in e]; J = np.zeros(X.shape, int); fx = np.zeros(X.shape); jw = np.ones(X.shape)
    for q in range(len(e) - 1): o = i == q; c = cut[q]; t = np.clip(np.searchsorted(c, X[o]) - 1, 0, len(c) - 2); J[o] = t; fx[o] = X[o] - c[t]; jw[o] = c[t + 1] - c[t]
    pk = r.choice([.2, .8]); mid = np.zeros(X.shape)
    for q in range(len(e) - 1): o = i == q; c = cut[q]; mid[o] = ((c[J[o]] + c[J[o] + 1]) / 2 - x0) / (x1 - x0)
    top = yt + (yb - yt) * np.clip(1.25 * np.abs(mid - pk) - .12, 0, 1.3); have = (mid > .0) & (mid < 1.) & (e[i] + hi / 2 > top); wob = 1.0 * bn(X, Y, 9, 7, seed + 3); dx, dy = np.minimum(fx, jw - fx) + wob, np.minimum(fy, hi - fy) + wob; rr = 3.2; ed = np.where((dx < rr) & (dy < rr), rr - np.hypot(rr - dx, rr - dy), np.minimum(dx, dy)); st = have & (ed > .9) & clip & (Y < yb + 3 * bn(X, 0 * Y, 23, 9, seed + 4))
    ids = [(a, b) for a, b in {(int(a), int(b)) for a, b in zip(i[st], J[st])}]; ids.sort(); r.shuffle(ids); hole = np.zeros(X.shape, bool)
    for a, b in ids[:gone]: hole |= (i == a) & (J == b)
    body = tidy(erode(grow(st, 2), 2) & clip); sh = np.roll(np.roll(body, 3, 0), -4 * lx, 1) & ~body & clip; dim(B, sh, .034); dim(B, clip & ~body & ~sh & grow(body, 1), .020); L(B, body & ~(st & ~hole), .205 + .016 * (bn(X, Y, 9, 6, seed + 5) > .2), EARTH, 0)
    side = np.where(lx < 0, fx, jw - fx); oth = jw - side; q = l + (cellrand(J, i, seed + 6) - .5) * .040 + .038 * (fy < 2.4) + .022 * (side < 2.6) - .030 * (oth < 3) - .040 * (hi - fy < 3.) - .012 * (hi - fy < 5.5) + .012 * (bn(X, Y, 17, 9, seed + 7) > .35) - .024 * (bn(X, Y, 13, 9, seed + 12) > .55)
    if lamp is not None: q = q + .035 * np.clip(1 - np.hypot(X - lamp[0], (Y - lamp[1])) / 230, 0, 1)
    q = q - .030 * np.clip((Y - yb + 16) / 16, 0, 1); s2 = st & ~hole; L(B, s2, np.maximum(q, .205), EARTH, 0); lipm = hole & st & (hi - fy < 3); L(B, lipm, l + .045, EARTH, 0); L(B, hole & st & (side < 2.2), .25, EARTH, 0)
    bite = body & (far(~body, 9) < 2 + 7 * np.clip(bn(X, Y, 23, 11, seed + 8), 0, 1) * (Y > yt + 8)); bite = tidy(bite & (bn(X, Y, 23, 11, seed + 8) > .12)); L(B, bite, .222 + .018 * (bn(X, Y, 13, 5, seed + 9) > .1), EARTH, 1)
    for k in range(falls): rock(whole, wclip, x0 + (x1 - x0) * (1 - pk) + r.uniform(-26, 26), yb - r.uniform(-2, 7), r.uniform(12, 22), r.uniform(9, 14), seed + 60 + k, lamp, l + .012, 1., 1, False, .6, False)
def jar(B, m, x, yb, w, h, seed, lx, l=.285):
    X, Y = B.X, B.Y; v = (yb - Y) / h; hw = w / 2 * np.interp(v, [0, .08, .45, .72, .84, .9, 1], [.46, .62, 1., .74, .46, .46, .62]); o = m & (v >= 0) & (v <= 1) & (np.abs(X - x) < hw); u = (X - x) / np.maximum(hw, 1) * -lx; L(B, m & (np.abs(X - x - 2 * -lx) < w * .62) & (Y > yb - 2) & (Y < yb + 1), .205, EARTH, 0); q = l + .050 * (u < -.35) - .035 * (u > .30) - .022 * (u > .72) - .02 * (v < .12) + .03 * (v > .93) - .05 * ((v > .80) & (v < .85)); L(B, o, np.maximum(q, .21), EARTH, 0); L(B, o & (v > .95) & (np.abs(u) < .6), .21, EARTH, 0)
def cell(B, clip, cx, yb, w, h, seed, lamp=None, broke=1):
    """封死的老窖：砖拱有厚度，朝里那一圈是暗的拱肚子；一边让土压塌了，土和砖一起泻进来。"""
    whole, wclip = B, clip; wrap(B, clip, cx, yb - h * .3, w * .60, h * .95, 1.7); B, clip = win(B, clip, cx - w * .68, yb - h - 18, cx + w * .68, yb + 8); X, Y = B.X, B.Y; lx = -1 if lamp is None or lamp[0] < cx else 1; u = (X - cx) / (w / 2); yy = np.clip(yb - Y, 0, None); R = (np.abs(u) ** 2.3 + (yy / h) ** 2.3) ** (1 / 2.3) * (1 + .012 * wave(X, 23, seed)); T = 9 / (w / 2); inn = clip & (Y < yb) & (R < 1); ring = clip & (Y < yb) & (R >= 1) & (R < 1 + T * 1.05); an = np.arctan2(u, yy / h) * 9.; b = np.floor(an); fa = an - b; row = R >= 1 + T * .52; fa2 = np.mod(an + .5 * row, 1); b2 = np.floor(an + .5 * row) + 50 * row
    q = .272 + (cellrand(b2, 3, seed + 1) - .5) * .036 + .030 * (R > 1 + T * .92) * (u * -lx < .3) - .040 * ((fa2 < .13) | (np.abs(R - 1 - T * .52) < T * .07)) - .022 * (u * lx < -.1); L(B, clip & ~ring & ~inn & (R < 1 + T * 1.6) & (Y < yb), .200, EARTH, 0); L(B, ring, np.maximum(q, .205), EARTH, 0); dt = (1 - R) * h
    q = .252 - .046 * (dt < 6 + 1.5 * wave(X, 17, seed + 2)) - .018 * (dt < 12 + 3 * bn(X, Y, 21, 9, seed + 3)) + .014 * (Y > yb - h * .42) - .016 * (np.mod((yb - Y) + 1.5 * wave(X, 40, seed + 4), 7) < 1) * (bn(X, Y, 23, 9, seed + 5) > .1); L(B, inn, np.maximum(q, .202), EARTH, 1); L(B, clip & (Y >= yb) & (Y < yb + 4 + 1.5 * bn(X, 0 * Y, 17, 9, seed + 6)) & (np.abs(u) < 1.12), .285 - .035 * (Y > yb), EARTH, 0)
    for f, jw, jh in ((-.60, 13, 19), (-.33, 18, 27), (-.02, 11, 14)): jar(B, inn, cx + broke * f * w / 2, yb - 1, jw, min(jh, h * .74), seed, lx)
    ub = u * broke; ht = h * np.interp(ub, [.10, .30, .55, .80, 1.2], [0, .16, .46, .98, 1.35]); sl = clip & (ub > .1) & (Y > yb - ht - 2.5 * bn(X, 0 * Y, 13, 9, seed + 7)) & (Y < yb + 2) & (R < 1 + T * 1.6) & ((R < 1) | (bn(X, Y, 15, 11, seed + 8) > -.35)); dd = Y - (yb - ht); L(B, sl, .236 + .034 * (dd < 3) + .016 * (bn(X, Y, 13, 6, seed + 9) > .15) - .014 * (dd > 15), EARTH, 1); r = np.random.default_rng(seed + 5)
    for k in range(5): t = r.uniform(.34, .84); rock(whole, wclip, cx + broke * t * w / 2, yb - h * np.interp(t, [.10, .30, .55, .80, 1.2], [0, .16, .46, .98, 1.35]) * r.uniform(.45, .95) - 1, r.uniform(9, 16), r.uniform(7, 11), seed + 30 + k, lamp or (cx - 90 * broke, yb - 70), .285, 1., 1, False, .3, False)
def root(B, clip, x, y, a, n, w, seed, l=.268, kids=2, K=None, kclip=None):
    """一根粗老根：越走越细，朝天的一边亮一点。K：从土里长出来、垂进洞里的，后一层接着画同一根。"""
    r = np.random.default_rng(seed); P = []
    for i in range(n): P.append((x, y, w * (1 - i / n) ** .8 * (min(1, .25 + i / 9) if K is not None and kids else 1) + .7)); a += r.normal(0, .13) + .10 * math.sin(i * .21 + seed) - .06 * (a - 1.45); x += 2.2 * math.cos(a); y += 2.2 * math.sin(a)
    for k in range(kids): i = int(n * r.uniform(.22, .7)); root(B, clip, P[i][0], P[i][1], a + r.choice([-1, 1]) * r.uniform(.5, .9), int(n * .42), w * .5, seed + 11 + k, l - .012, 0, K, kclip)
    P = np.array(P); k = np.linspace(0, len(P) - 1, len(P) * 5); P = np.stack([np.interp(k, np.arange(len(P)), P[:, q]) for q in range(3)], 1); x_, y_, w_ = P.T
    for Bd, cl in ((B, clip), (K, kclip)):
        if Bd is None: continue
        W, c = win(Bd, cl, x_.min() - 9, y_.min() - 9, x_.max() + 9, y_.max() + 9); best = np.full(W.X.shape, 9.); up = np.zeros(W.X.shape)
        for px, py, pw in P: dx, dy = W.X - px, W.Y - py; d = np.hypot(dx, dy) / (pw / 2 + .3); q = d < best; best[q] = d[q]; up[q] = ((dy - .8 * dx) / (pw / 2 + .3))[q]
        o = (best < 1) & c
        if o.any(): L(W, o, l + .034 * (up < -.45) - .026 * (up > .55) + .010 * (bn(W.X, W.Y, 5, 23, seed + 3) > .3), WOOD, 0)
# ---------------------------------------------------------------- 洞
def prof(xs, v): return lambda X, h: h < np.interp(X, xs, v) + (3.5 * bn(X, 0 * X, 37, 9, 77) + 1.8 * bn(X, 0 * X, 11, 9, 78)) * (np.interp(X, xs, v) > 3)      # 顶有多高
def lean(c, wd, top, k): return lambda X, h: np.abs(X - c - k * h) < (wd * np.clip(1 - h / top, 0, 1) ** .85 + 5 * np.clip(1.15 - h / top, 0, 1)) * (h < top) + 3.5 * bn(X, h, 25, 19, 79) + 1.6 * bn(X, h, 8, 8, 80)      # 斜着往里收成一条缝
def dig(M, C, holes, floor, x0, x1, amb, lamps, near=False):
    """往上挖：holes 每个是 f(X, 离原来洞顶多高)。只动原来洞顶以上，脚下不碰。返回挖开的地方、每列原来的洞顶。"""
    B, K = M.B, C.B; X, Y = B.X, B.Y; xs = B.xs; o = B.a[..., 3] > 0; f = np.round(floor(xs)).astype(int) - B.y0; R0 = np.zeros(B.w, int)
    for i in np.nonzero((xs >= x0) & (xs < x1))[0]:
        j = f[i] - 12
        while j > 0 and not o[j, i]: j -= 1
        R0[i] = j + 1
    i0, i1 = int(x0 - B.x0), int(x1 - B.x0); y0 = R0[i0:i1].min() + B.y0 - 105; y1 = R0[i0:i1].max() + B.y0 + 60; h = (R0 + B.y0)[None] - Y; W, a0 = win(B, o, x0, y0, x1, y1); _, h = win(B, h, x0, y0, x1, y1); r0 = R0[i0:i1] + B.y0; hole = np.zeros(W.X.shape, bool)
    for g in holes: hole |= (h > -1) & g(W.X, np.maximum(h, 0))
    hole = tidy(hole & a0 & (h > -1)); air = ~a0 | hole; W.a[hole] = 0
    # 洞口的边：土翻着，朝灯的地方有一点光，再往里一道深影
    d = far(hole, 11); own = ~air & (d < 12) & (h > -14); lit = np.zeros(W.X.shape)
    for lx, ly in lamps: lit = np.maximum(lit, np.clip(1 - np.hypot(W.X - lx, W.Y - ly) / 190, 0, 1))
    n = bn(W.X, W.Y, 21, 12, 1310) + .5 * bn(W.X, W.Y, 7, 5, 1311); n2 = bn(W.X, W.Y, 33, 25, 1312); q = np.where(d < 1.6 + 3.2 * np.clip(n2, 0, 1), .222 + (.05 + .10 * lit) * (n2 > .12), .205); L(W, own & (d < 3.2 + 4.5 * np.clip(n2 + .35, 0, 1) + 1.5 * n), q, EARTH, 1)
    # 露出来的后墙
    Kw, ka = win(K, K.a[..., 3] == 0, x0, y0, x1, y1); T = Board(int(Kw.x0), int(Kw.y0), Kw.w, Kw.h); di = far(~air, 16); m = grow(hole, 9) & ka & (Y[0, 0] <= Kw.Y)
    if near:                                            # 暗渠：颜色和明暗一列一列对齐到底下原来那面墙
        ref = np.zeros((Kw.w, 3)); ok = np.zeros(Kw.w)
        for i in range(Kw.w):
            a = Kw.a[int(r0[i] - Kw.y0) + 12:int(r0[i] - Kw.y0) + 34, i]; a = a[a[:, 3] > 0]
            if len(a) > 8: ref[i] = np.median(KG.rgb2lab(a[:, :3]), 0); ok[i] = 1
        w = np.ones(61); ref = np.stack([np.convolve(ref[:, q] * ok, w, 'same') for q in range(3)], 1) / np.maximum(np.convolve(ok, w, 'same'), 1)[:, None]; m |= grow(hole, 3) & (h > -12 - 3 * bn(Kw.X, 0 * Kw.Y, 26, 9, 1303)) & (h < 2) & air; face(T, m, .24 + 0 * T.X, CAVEB, dark=.20, warm=.6, rough=1.3, gain=.15, crack=False, cm=.92); jj, ii = np.nonzero(m); lab = KG.rgb2lab(T.a[m][:, :3]); lab = ref[np.clip(ii + (6 * bn(T.X, T.Y, 9, 5, 1305)[m]).astype(int), 0, Kw.w - 1)] + np.array([.022, 0, 0]) * (h > 2 + 4 * bn(T.X, T.Y, 17, 9, 1308))[m][:, None] + (lab - np.median(lab, 0)) * np.array([.62, .3, .3])
    else: face(T, m, amb + .03 * bn(T.X, T.Y, 80, 50, 1301), CAVEB, dark=.20, warm=.6, rough=1.3, gain=.15, crack=False, cm=.92); lab = KG.rgb2lab(T.a[m][:, :3]); l = lab[:, 0]; lab[:, 0] = np.where(l < .245, .245 - (.245 - l) * .4, l)
    e = di + 2.5 * bn(T.X, T.Y, 17, 11, 1306); lab[:, 0] -= (.050 * (e < 4) + .028 * (e < 9) + .016 * (e < 15) + .0006 * np.clip(h, 0, 99))[m]; lab[:, 0] = np.clip(np.round(lab[:, 0] / .022) * .022, .205, .6); Kw.a[m, :3] = KG.lab2rgb(lab); Kw.a[m, 3] = 255
    big = np.zeros(B.X.shape, bool); big[np.ix_((B.Y[:, 0] >= Kw.y0) & (B.Y[:, 0] < Kw.y0 + Kw.h), (xs >= Kw.x0) & (xs < Kw.x0 + Kw.w))] = hole; return big, (R0 + B.y0)
def mouth(B, ok, cx, yb, w, h, seed, lamp):
    """后墙高处一个塌掉的支洞。三层深浅：洞口、里头第二副木框、最里头的黑；朝灯的那边框子亮，碎石从里头淌出来。"""
    whole = B; B, m = win(B, ok, cx - w, yb - h - 10, cx + w, yb + 20); X, Y = B.X, B.Y; lx = -1 if lamp[0] < cx else 1; u = X - cx; top = yb - h + 1.4 * wave(X, 13, seed) + 7 * np.clip(np.abs(u) / (w / 2) - .72, 0, 1); z = m & (np.abs(u + 1.2 * wave(Y, 19, seed + 1)) < w / 2) & (Y > top) & (Y < yb); dep = Y - top
    L(B, z, .262 - .030 * (dep < 5) - .018 * (np.abs(u) > w / 2 - 4) + .012 * (bn(X, Y, 11, 7, seed + 2) > .2), EARTH, 1); w2, h2 = w * .30, h * .70; c2 = cx - 1.5 * lx; z2 = z & (np.abs(X - c2) < w2) & (Y > yb - h2 + 1.2 * wave(X, 9, seed + 3)); L(B, z2, .222 - .018 * (np.abs(X - c2) < w2 - 5) * (Y > yb - h2 + 5), EARTH, 0)
    for s in (-1, 1): p = z & (np.abs(X - c2 - s * w2) < 1.6) & (Y > yb - h2 - 1); timber(B, p, .245 + .045 * (s != lx), seed + 4, 'y')
    p = z & (np.abs(X - c2) < w2 + 3) & (np.abs(Y - yb + h2 + .5 + .04 * u) < 1.7); timber(B, p, .262, seed + 5)
    for s in (-1, 1):
        p = m & (np.abs(X - cx - s * (w / 2 - .5) - .8 * wave(Y, 30, seed + 6) - s * .05 * (Y - yb)) < 2.7) & (Y < yb + 1) & (Y > yb - h - 1); timber(B, p, .30 + .05 * (s != lx), seed + 7, 'y'); e = p & ~np.roll(p, 1 if lx < 0 else -1, 1); L(B, e, .40, WOOD, 0)
    p = m & (np.abs(X - cx) < w / 2 + 7) & (np.abs(Y - yb + h + .13 * u + .8 * wave(X, 40, seed + 8)) < 2.9); L(B, m & np.roll(p, 3, 0) & ~p & z, .215, EARTH, 0); timber(B, p, .325, seed + 9); L(B, p & ~np.roll(p, 1, 0), .39, WOOD, 0); r = np.random.default_rng(seed)
    for k in range(8): t = r.uniform(-.55, .5); rock(whole, ok, cx - lx * t * w * .8, yb + r.uniform(-7, 5) + 5 * abs(t), r.uniform(8, 17), r.uniform(6, 11), seed + 20 + k, lamp, .325, 1., 1, False, .2, False)
def prop(B, x, y0, y1, seed, w=6, l=.255, arm=17, snap=False):
    """一根顶着洞顶的老木柱，上头横一根短梁。snap：断了的，只剩下半截，断口是劈开的。"""
    B, _ = win(B, B.flat, x - 24, y0 - 4, x + 24, y1 + 2); X, Y = B.X, B.Y; t = y0 + (5 * np.abs(wave(X, 3.1, seed + 2)) + 1.6 * (X - x) if snap else 0); m = (np.abs(X - x - .8 * wave(Y, 70, seed)) < w / 2) & (Y >= t) & (Y < y1); timber(B, m, l, seed, 'y')
    if not snap: q = (np.abs(X - x) < arm) & (np.abs(Y - y0 - 2) < 2.6); timber(B, q, l + .015, seed + 1)
