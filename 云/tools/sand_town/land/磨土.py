"""打磨第一轮：第 9 件（断头、悬着的柱子、水头直边）和第 2 件（地底下大片实土）。
在画好的成品上改：各块拼成整张，改完切回去，尺寸不变。改之前的图存在 art/sand_town/地面_新/打磨前/，每次都从那儿读，跑几遍都一样，想退就把那儿的拷回来。
走的线、碰撞一处不动：洞只往顶上抬，脚下不碰。
  磨土.py 镇|渠        改好写回 逆光/，再把同样的几张拷进 cloud_steam/art/newlook（拍屏读的是那边）
  磨土.py 退           全部退回打磨前"""
import shutil; from 镇 import *; from 新土 import *; import 新土; import 集桥; from 集桥 import L, STONE, timber, lift
WOOD = 集桥.WOOD = KG.ramp([(.20, .046, 25), (.28, .054, 30), (.36, .058, 36), (.44, .060, 44), (.52, .062, 50), (.60, .064, 56), (.68, .066, 62), (.76, .070, 68), (.84, .062, 76), (.92, .046, 86)], 37)      # 地底下的木头和根
EARTH = KG.ramp([(.20, .054, 25), (.28, .062, 28), (.36, .066, 33), (.44, .068, 40), (.52, .068, 48), (.60, .072, 56), (.68, .078, 62), (.76, .078, 68), (.84, .066, 76), (.92, .046, 86)], 37)      # 埋在土里的石头和墙：和红土一个色相，只比土亮，不发灰绿
from PIL import ImageFilter
新土.FAULT[:] = []; LIT = CLOUD / 'art/sand_town/逆光'; OLD = CLOUD / 'art/sand_town/地面_新/打磨前'; GAME = CLOUD.parent / 'cloud_steam/art/newlook/areas'
镇块 = {'槐树下': ('sand_huaishu', 0, 0), **{f'陶瓦镇/{b}': (b, x, y) for b, x, y in (('sand_zhenxi', -1960, 0), ('sand_yaopo', 1440, -270), ('sand_tukeng', 3100, 220), ('sand_tu_zhong', 0, 540), ('sand_tu_dong', 1440, 680), ('sand_tu_xi', -1960, 680))}}
渠块 = {f'暗渠/sand_qu_{r}{i}': (f'sand_qu_{r}{i}', (i - 1) * 1200, 0 if r == 's' else 560) for r in 'sx' for i in (1, 2, 3, 4)}
class Whole:
    """几块拼成一整张。"""
    def __init__(s, blocks, layer, box):
        s.B = Board(box[0], box[1], box[2] - box[0], box[3] - box[1]); s.parts = []
        for d, (b, x, y) in blocks.items():
            f = LIT / d / f'{layer}.png'
            if not f.exists(): continue
            o = OLD / d / f'{layer}.png'
            if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
            a = np.array(Image.open(o).convert('RGBA')); s.parts.append((f, b, x - box[0], y - box[1], a)); s.B.a[y - box[1]:y - box[1] + a.shape[0], x - box[0]:x - box[0] + a.shape[1]] = a
        s.layer = layer; s.was = s.B.a.copy()
    def save(s):
        for f, b, x, y, a in s.parts:
            n = s.B.a[y:y + a.shape[0], x:x + a.shape[1]].copy(); n[n[..., 3] == 0] = 0; a = a.copy(); a[a[..., 3] == 0] = 0; now = np.array(Image.open(f).convert('RGBA')); now[now[..., 3] == 0] = 0; assert set(np.unique(n[..., 3])) <= {0, 255}
            if not np.array_equal(n, now): Image.fromarray(n).save(f); print('改了', f.relative_to(LIT), int((n != a).any(-1).sum()), '格和打磨前不一样')
            g = GAME / b / f.name
            if g.exists() and s.layer != '近岸': assert Image.open(g).size == Image.open(f).size, g; g.write_bytes(f.read_bytes())
def win(B, clip, x0, y0, x1, y1):                        # 只在一小窗里算；a 是同一张图的一角，画了就是画在原图上
    i0, j0, i1, j1 = (int(v) for v in (max(x0 - B.x0, 0), max(y0 - B.y0, 0), min(x1 - B.x0, B.w), min(y1 - B.y0, B.h))); s = np.s_[j0:j1, i0:i1]; W = Board.__new__(Board); W.x0, W.y0, W.w, W.h = B.x0 + i0, B.y0 + j0, i1 - i0, j1 - j0; W.X, W.Y, W.a, W.xs, W.flat = B.X[s], B.Y[s], B.a[s], B.xs[i0:i1], B.flat[s]; return W, clip[s]
def erode(m, n): return np.array(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(2 * n + 1))) > 0
def dim(B, m, k): q = m & (B.a[..., 3] > 0); lab = KG.rgb2lab(B.a[q][:, :3]); lab[:, 0] = np.maximum(lab[:, 0] - np.broadcast_to(k, B.X.shape)[q], .185); B.a[q, :3] = KG.lab2rgb(lab)
# ---------------------------------------------------------------- 埋在土里的大东西。都不勾亮边，比土亮一点点，靠大块的面看出形状
def rock(B, clip, cx, cy, w, h, seed, l=.268, tilt=0., cut=3, lay=False, lip=0, sink=True):
    """一块大石头，上半截露得清楚，下半截慢慢化进土里。cut：削几个角；lay：一层一层的（硬土层顶出来的一截）。"""
    r_ = max(w, h) * .8 + 12; B, clip = win(B, clip, cx - r_, cy - r_, cx + r_, cy + r_); X, Y = B.X - cx, B.Y - cy; u = X * math.cos(tilt) + Y * math.sin(tilt); v = -X * math.sin(tilt) + Y * math.cos(tilt); r = np.random.default_rng(seed); a, b = w / 2, h / 2; d = (np.abs(u / a) ** 2.5 + np.abs(v / b) ** 2.2) ** .42 + .15 * bn(B.X, B.Y, 34, 23, seed) + .06 * bn(B.X, B.Y, 9, 7, seed + 1)
    for q in range(cut): t = r.uniform(-3.1, .1); d = np.maximum(d, (u / a * math.cos(t) + v / b * math.sin(t)) * r.uniform(1.05, 1.5))
    m = (d < 1) & clip; top = -b * (.25 + .30 * wave(u, w * .5, seed + 2) + .07 * wave(u, 9, seed + 3)); side = u > r.uniform(-.4, .4) * a + r.uniform(-.2, .7) * v + 5 * wave(v, 19, seed + 4)
    q = l + .040 * (v < top) - .030 * (side & (v >= top)) + .012 * (bn(B.X, B.Y, 31, 8, seed + 5) > .3)
    if lay: k = np.floor((v + 2 * wave(u, 40, seed + 6)) / 11); q = l + .026 * (np.mod(v + 2 * wave(u, 40, seed + 6), 11) < 3) + (cellrand(k, 1, seed) - .5) * .035 - .020 * side
    c = r.uniform(-.5, .5) * a; sl = r.uniform(-.7, .7); q = q - .035 * ((np.abs(u - c - sl * v - 3 * wave(v, 17, seed + 7)) < .75) & (v > top + 2) & (v < b * r.uniform(.2, .7)))
    f = np.clip((v / b - .05 + .35 * bn(B.X, B.Y, 24, 8, seed + 8)) / .75, 0, 1); f = np.floor(f * 4) / 4 * (B.a[..., 3] > 0) * sink; g = m & (f < .75); soil = KG.rgb2lab(B.a[..., :3])[..., 0]
    if not g.any(): return m
    q = q + (np.minimum(soil, q) - q) * f; dim(B, clip & ~m & np.roll(m, 3, 0) & (f < .75), .012); L(B, g, q, EARTH, 1)
    if lip: L(B, m & ~np.roll(m, 1, 0) & (bn(B.X, 0 * B.Y, 9, 9, seed + 5) > -.1), l + lip, EARTH, 0)
    return m
def wall(B, clip, x0, x1, yt, yb, seed, l=.262, door=None):
    """埋掉的老墙：大石块，上头塌成高高低低，两头没进土里。"""
    B, clip = win(B, clip, x0 - 6, yt - 12, x1 + 6, yb + 8); X, Y = B.X, B.Y; r = np.random.default_rng(seed); u = (X - x0) / (x1 - x0); pk = r.uniform(.25, .75); t = yt + (yb - yt) * (1.15 * np.abs(u - pk) ** .85 + .30 * np.clip(bn(X, 0 * Y, 30, 9, seed), -.4, 1)); y = Y + 2.6 * wave(X, 60, seed + 1) + 1.1 * wave(X, 17, seed + 10); e = np.cumsum(np.r_[yb - 200, r.uniform(9, 19, 24)]); i = np.clip(np.searchsorted(e, y) - 1, 0, 23); jw = 20 + 26 * cellrand(i, 2, seed + 2); jx = X + 300 * cellrand(i, 4, seed + 3); j = np.floor(jx / jw); fx = jx - j * jw; fy = y - e[i]; bt = e[i]
    m = clip & (X > x0) & (X < x1) & (Y < yb + 2 * bn(X, 0 * Y, 20, 9, seed + 4)) & (bt > t - 4 + 16 * (cellrand(j, i, seed + 5) - .5)) & ~((np.minimum(fx, jw - fx) < 1.6) & (np.minimum(fy, e[np.minimum(i + 1, 23)] - y) < 1.6)); hd = np.clip((yb - Y) / 12, 0, 1); q = l + (cellrand(j, i, seed + 6) - .5) * .034 + .020 * (fy < 3) - .026 * ((fx < 1) | (fy < 1)) * (bn(X, Y, 27, 17, seed + 7) > .0) - .016 * (bn(X, Y, 40, 20, seed + 8) > .3); q = q - .030 * (1 - hd)
    dim(B, clip & ~m & (np.roll(m, 3, 0) | np.roll(m, 2, 1)), .022); soil = KG.rgb2lab(B.a[..., :3])[..., 0]; f = np.floor(np.clip((Y - yb + 22 + 9 * bn(X, Y, 24, 8, seed + 8)) / 20, 0, 1) * 4) / 4; q = q + (np.minimum(soil, q) - q) * f; L(B, m & (f < .8), q, EARTH, 0)
    if door: c, w, h = door; z = m & (np.hypot(X - c, np.minimum(Y - (yb - h + w), 0)) < w); g = m & ~z & (np.hypot(X - c, np.minimum(Y - (yb - h + w), 0)) < w + 6); L(B, g, l + .035 - .04 * (np.mod(np.arctan2(X - c, yb - h + w - Y) * 5.3, 1) < .13), EARTH, 0); L(B, z, .205 + .03 * (Y > yb - 11 - 9 * bn(X, 0 * Y, 15, 9, seed + 9)), EARTH, 1)
    return m
def root(B, clip, x, y, a, n, w, seed, l=.268, kids=2):
    """一根粗老根：越走越细，朝天的一边亮一点。"""
    r = np.random.default_rng(seed); P = []; 
    for i in range(n): P.append((x, y, w * (1 - i / n) ** .8 + .7)); a += r.normal(0, .13) + .10 * math.sin(i * .21 + seed) - .06 * (a - 1.45); x += 2.2 * math.cos(a); y += 2.2 * math.sin(a)
    if kids:
        for k in range(kids): i = int(n * r.uniform(.22, .7)); root(B, clip, P[i][0], P[i][1], a + r.choice([-1, 1]) * r.uniform(.6, 1.), int(n * .42), w * .5, seed + 11 + k, l - .012, 0)
    P = np.array(P); k = np.linspace(0, len(P) - 1, len(P) * 5); P = np.stack([np.interp(k, np.arange(len(P)), P[:, q]) for q in range(3)], 1); x_, y_, w_ = P.T; W, c = win(B, clip, x_.min() - 9, y_.min() - 9, x_.max() + 9, y_.max() + 9); best = np.full(W.X.shape, 9.); up = np.zeros(W.X.shape)
    for px, py, pw in P: dx, dy = W.X - px, W.Y - py; d = np.hypot(dx, dy) / (pw / 2 + .3); q = d < best; best[q] = d[q]; up[q] = ((dy - .8 * dx) / (pw / 2 + .3))[q]
    o = (best < 1) & c; L(W, o, l + .034 * (up < -.45) - .026 * (up > .55) + .010 * (bn(W.X, W.Y, 5, 23, seed + 3) > .3), WOOD, 0)
def cell(B, clip, cx, yb, w, h, seed):
    """封死的老窖：土里一个拱顶的空，四面没有口，里头塌了一堆土、剩几只罐。比土还暗一点，但不到黑。"""
    B, clip = win(B, clip, cx - w * .62, yb - h - 14, cx + w * .62, yb + 3); X, Y = B.X, B.Y; u = (X - cx) / (w / 2); t = yb - h * np.sqrt(np.clip(1 - np.abs(u) ** 2.4, 0, 1)) + 1.6 * wave(X, 19, seed); m = clip & (np.abs(u) < 1) & (Y > t) & (Y < yb); g = clip & ~m & (np.abs(u) < 1.13) & (Y > yb - (h + 7) * np.sqrt(np.clip(1 - np.abs(u / 1.12) ** 2.4, 0, 1))) & (Y < yb); br = np.floor(np.arctan2(u, (yb - Y) / h) * 8.5); L(B, g, .262 + (cellrand(br, 3, seed + 1) - .5) * .03 - .035 * (np.mod(np.arctan2(u, (yb - Y) / h) * 8.5, 1) < .12), EARTH, 0); L(B, m, .212 + .014 * (Y - t > 7), EARTH, 0)
    r = np.random.default_rng(seed); hp = m & (Y > yb - h * .55 * np.clip(1.1 - np.abs(u - .62) * 1.6, 0, 1) - 3 - 2 * wave(X, 11, seed + 2)); L(B, hp, .250 + .022 * (bn(X, Y, 11, 5, seed + 3) > .1), EARTH, 0)
    for k, (f, jw, jh) in enumerate(((-.62, 11, 18), (-.36, 15, 24), (-.12, 9, 13))):
        x = cx + f * w / 2; jh = min(jh, h * .7); v = (yb - 1 - Y) / jh; hw = jw / 2 * np.interp(v, [0, .12, .5, .8, .88, 1], [.5, .75, 1, .62, .5, .66]); o = m & (v >= 0) & (v <= 1) & (np.abs(X - x) < hw); L(B, o, .292 - .03 * (X > x + hw * .3) + .035 * (v > .93), EARTH, 0)
def vault(M, C, spots, floor, x0, x1, amb, near=False):
    """洞顶往上抬。原来洞顶那条毛边整条搬上去；露出来的后墙接着原来的地层往上画，越高越暗。"""
    B, K = M.B, C.B; X, Y = B.X, B.Y; xs = B.xs; o = B.a[..., 3] > 0; f = np.round(floor(xs)).astype(int) - B.y0; R0 = np.zeros(B.w, int)
    for i in np.nonzero((xs >= x0) & (xs < x1))[0]:
        j = f[i] - 12
        while j > 0 and not o[j, i]: j -= 1
        R0[i] = j + 1
    up = np.zeros(B.w)
    for c, hw, h, s in spots: u = np.abs(xs - c) / hw; up = np.maximum(up, h * np.clip(1.06 - u ** 3.2, 0, 1) ** .7 * (u < 1.02) + (u < .97) * (4 * wave(xs, 41, s) + 2 * wave(xs, 13, s + 1)))
    up = np.round(np.maximum(up, 0)).astype(int) * (R0 > 0); new = np.zeros(B.X.shape, bool); src = B.a.copy()
    for i in np.nonzero(up > 1)[0]:
        r, h = R0[i], up[i]; B.a[r - h - 15:r - h, i] = src[r - 15:r, i]; B.a[r - h:r, i] = 0; new[r - h - 3:r + (15 if near else 9), i] = True
    m = new & (K.a[..., 3] == 0); top = np.where(up > 1, R0 - up, 0) + B.y0; dd = np.clip(Y - top[None], 0, 200); T = Board(K.x0, K.y0, K.w, K.h); T.Y = K.Y + 0
    if near:                                            # 暗渠：土层另画，颜色和明暗一列一列对齐到底下原来那面墙，看着是同一面
        cols = np.nonzero(up > 1)[0]; ref = np.zeros((B.w, 3)); ok = np.zeros(B.w)
        for i in cols:
            k = np.s_[R0[i] + 12:R0[i] + 34]; a = K.a[k, i]; a = a[a[:, 3] > 0]
            if len(a) > 8: ref[i] = np.median(KG.rgb2lab(a[:, :3]), 0); ok[i] = 1
        w = np.ones(61); ref = np.stack([np.convolve(ref[:, q] * ok, w, 'same') for q in range(3)], 1) / np.maximum(np.convolve(ok, w, 'same'), 1)[:, None]
        m = new & (Y >= top[None]) & (Y < (R0 + B.y0)[None] + 12 + 3 * bn(X, 0 * Y, 26, 9, 1303)) & ((K.a[..., 3] == 0) | (Y >= (R0 + B.y0)[None] - 1)); face(T, m, .24 + 0 * X, CAVEB, dark=.20, warm=.6, rough=1.3, gain=.15, crack=False, cm=.92); jj, ii = np.nonzero(m); lab = KG.rgb2lab(T.a[m][:, :3]); base = np.median(lab, 0); lab = ref[np.clip(ii + (6 * bn(X, Y, 9, 5, 1305)[m]).astype(int), 0, B.w - 1)] + (lab - base) * np.array([.62, .3, .3]); d = jj + B.y0 - top[ii]; lab[:, 0] -= .045 * (d < 5 + 2 * bn(X, Y, 13, 9, 1306)[m]) + .020 * (d < 13 + 5 * bn(X, Y, 19, 9, 1307)[m]); lab[:, 0] = np.clip(np.round(lab[:, 0] / .022) * .022, .205, .5); K.a[m, :3] = KG.lab2rgb(lab); K.a[m, 3] = 255; return new, top, R0 + B.y0
    face(T, m, amb + .0011 * np.minimum(dd, 60) + .03 * bn(X, Y, 80, 50, 1301), CAVEB, dark=.20, warm=.6, rough=1.3, gain=.15, crack=False, cm=.92); K.a[m] = T.a[m]; lift(K, m, .245, .4); return new, top, R0 + B.y0
def mouth(B, m, cx, yb, w, h, seed):
    """后墙高处一个塌掉的支洞：木框，里头让碎石堵了一大半，看得出进不去。"""
    B, m = win(B, m, cx - w, yb - h - 10, cx + w + 6, yb + 24); X, Y = B.X, B.Y; u = (X - cx) / (w / 2) + .10 * wave(Y, 17, seed); z = m & (np.abs(u) < 1) & (Y < yb) & (Y > yb - h * (1 - .28 * np.abs(u) ** 3) - 1.5 * wave(X, 9, seed + 1)); L(B, z, .205 + .016 * (np.abs(u) > .74), EARTH, 0); e = z & (Y > yb - h * (.38 + .40 * np.clip(u * .6 + .35, 0, 1)) - 3 * bn(X, 0 * Y, 9, 9, seed + 2)); L(B, e, .275 + .035 * (bn(X, Y, 9, 6, seed + 3) > .1) - .03 * (bn(X, Y, 7, 5, seed + 4) > .4), EARTH, 0)
    for s in (-1, 1): p = m & (np.abs(X - cx - s * (w / 2 - 1) - .6 * wave(Y, 30, seed + 5)) < 2.4) & (Y < yb + 1) & (Y > yb - h + 1); timber(B, p, .285, seed, 'y')
    p = m & (np.abs(X - cx) < w / 2 + 6) & (np.abs(Y - yb + h + .16 * (X - cx)) < 2.6); timber(B, p, .30, seed + 6)
    s = m & (Y >= yb - 7) & (np.abs(X - cx - 4) < w / 2 + 10 - .2 * (Y - yb)) & (Y < yb + 9 + 5 * bn(X, 0 * Y, 11, 9, seed + 7) - .012 * (X - cx - 4) ** 2) & (Y > yb - 7 + .02 * (X - cx - 4) ** 2 + 2 * bn(X, Y, 7, 5, seed + 8)); L(B, s, .325 + .035 * (bn(X, Y, 9, 6, seed + 3) > .05) - .035 * (bn(X, Y, 7, 5, seed + 4) > .35), EARTH, 0)
def prop(B, x, y0, y1, seed, w=6, l=.255, arm=17):
    """一根顶着洞顶的老木柱，上头横一根短梁。"""
    B, _ = win(B, B.flat, x - 24, y0 - 4, x + 24, y1 + 2); X, Y = B.X, B.Y; m = (np.abs(X - x - .8 * wave(Y, 70, seed)) < w / 2) & (Y >= y0) & (Y < y1); timber(B, m, l, seed, 'y'); q = (np.abs(X - x) < arm) & (np.abs(Y - y0 - 2) < 2.6); timber(B, q, l + .015, seed + 1)
def unbrick(B, x0, x1, top, y1):
    """悬在实土里的砖拿掉：只抠砖，拿同一层土里旁边的像素补上。"""
    lab = KG.rgb2lab(B.a[..., :3]); o = B.a[..., 3] > 0; q = o & (B.X > x0) & (B.X < x1) & (B.Y > top) & (B.Y < y1) & (lab[..., 0] > .255) & (lab[..., 1] > .042); m = np.array(Image.fromarray(q.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(15))) > 0; m &= o & (B.Y > top - 1)
    c0, c1 = int(x0 - 40 - B.x0), int(x1 + 60 - B.x0); med = np.zeros((B.h, 4), np.uint8); has = np.zeros(B.h, bool)
    for r in np.nonzero(m.any(1))[0]:
        for w in range(r - 8, r + 9):
            k = (o & ~m)[w, c0:c1]
            if k.sum() > 30 and not has[w]: v, n = np.unique(B.a[w, c0:c1][k], axis=0, return_counts=True); med[w] = v[n.argmax()]; has[w] = True      # 这一行土里最多的那个颜色
    jj, ii = np.nonzero(m); w = np.clip(np.round(jj + 5 * bn(B.X, B.Y, 46, 7, 1407)[m]).astype(int), 0, B.h - 1); g = has[w]; B.a[jj[g], ii[g]] = med[w[g]]
# ================================================================ 镇子
def town():
    box = (-1960, -270, 4040, 780); M, C = Whole(镇块, 'main', box), Whole(镇块, 'cliff', box); B, K = M.B, C.B; X, Y = B.X, B.Y; xs = B.xs
    # —— 第 9 件
    slope(B, X, Y, xs, K)
    # 平街到窑坡：街面那层晒硬的壳顺着坡往上收薄，不再竖着断
    g = np.round(surf(xs)).astype(int); src = B.a.copy(); i0 = 1770 + 1960
    for i in range(i0 - 1, i0 + 96):
        k = (i - i0) / 96; s = 2 * i0 - i - 3; th = 21 * (1 - k) ** .75 + 2.4 * wave(np.array(float(xs[i])), 13, 1401) + 1.3 * wave(np.array(float(xs[i])), 5, 1402)
        for d in range(5, int(th)): B.a[g[i] + d - B.y0, i] = src[g[s] + d - B.y0, s]
    # 地窖和土洞的木柱：落到地上，脚下垫一块扁石头
    F = np.round(cavef(xs)).astype(int)
    for x in (598, 760, 969, 1122, 1450, 1955, 2137, 2563, 2806, 3052, 3236):
        i = x + 1960; r = F[i] - K.y0; ref = KG.rgb2lab(K.a[r - 12, i - 14:i + 15, :3].astype(np.uint8))[:, 0]; c = np.nonzero(ref < (.30 if x in (2137, 2806, 3236) else .235))[0]; c = c[np.abs(c - 14) < 8]
        if not len(c): print('没找到柱子', x); continue
        a, b = c.min() + i - 14, c.max() + i - 14
        if b - a > 14: print('柱子太宽', x, b - a); continue
        for y in range(r - 11, r + 2): K.a[y, a:b + 1] = K.a[r - 12 - (y - r + 11) % 5, a:b + 1]
        q = (np.abs(X - (a + b) / 2 + 1960) < (b - a) / 2 + 4) & (Y >= F[None] - 3) & (Y < F[None] + 1) & ~((np.abs(X - (a + b) / 2 + 1960) > (b - a) / 2 + 2) & (Y == F[None] - 3)); L(K, q, .235 + .035 * (Y == F[None] - 3), EARTH, 0)
    # —— 第 2 件：洞抬高
    unbrick(B, 1614, 1782, g[None] + 21, 474)
    new, top, r0 = vault(M, C, ((2352, 172, 74, 1310), (2686, 100, 56, 1320), (1712, 72, 34, 1330)), cavef, 1500, 3000, .245)
    ok = new & (K.a[..., 3] > 0) & (Y >= top[None])
    mouth(K, ok, 2444, 534, 44, 38, 1340); mouth(K, ok, 2648, 545, 32, 30, 1350)
    ty = lambda x: float(top[x + 1960])
    for x, s in ((2292, 1361), (2406, 1365)): prop(K, x, ty(x) + 1, float(cavef(x)) + 1, s)
    for x in (2346, 2362): q = (np.abs(X - x - .7 * wave(Y, 40, x)) < .8) & (Y > ty(x)) & (Y < 549); L(K, q, .36, WOOD, 0)      # 吊灯那根横木，拿两根绳子接到新的洞顶上
    # —— 第 2 件：实土里埋大东西
    solid = erode(B.a[..., 3] > 0, 6); solid &= Y > surf(xs)[None] + 26
    deep = solid & (Y > 418) | solid & (X > 1900) & (X < 2900); q = (B.a[..., 3] > 0) & (X > -470) & (X < 3300) & (Y > surf(xs)[None] + 16); lift(B, q, .218, .35)
    wall(B, solid, 2836, 2968, 432, 512, 1420); wall(B, solid, 30, 168, 538, 600, 1430); wall(B, solid, 1086, 1214, 536, 598, 1440, door=(1152, 12, 30)); wall(B, solid, 2010, 2124, 646, 704, 1450)
    for a in ((2336, 322, 96, 74, 1501, .270, -.5), (2158, 452, 196, 70, 1503, .266, .05, 1, True), (1846, 486, 70, 56, 1505, .268, .3), (2556, 478, 128, 92, 1507, .270, -.35), (2372, 428, 210, 28, 1509, .262, .03, 1, True), (3030, 476, 84, 62, 1511), (300, 572, 210, 40, 1513, .262, -.03, 1, True), (424, 572, 60, 46, 1515, .268, .5), (846, 574, 132, 62, 1517, .268, -.15), (1356, 588, 190, 48, 1519, .262, .10, 1, True), (1530, 622, 84, 62, 1521, .268, .5), (1806, 656, 190, 40, 1523, .262, .07, 1, True), (2262, 676, 110, 62, 1525, .268, .25), (2470, 684, 230, 44, 1527, .262, .02, 1, True), (2944, 684, 120, 66, 1529, .270, -.3), (-318, 604, 190, 36, 1531, .262, .03, 1, True), (-32, 606, 84, 52, 1533)): rock(B, solid, *a)
    cell(B, solid, 640, 590, 132, 42, 1541); cell(B, solid, 2716, 692, 128, 42, 1551)
    for a in ((522, 524, 1.7, 40, 8, 1561), (2654, 372, 1.75, 62, 10, 1571), (1962, 392, 1.35, 46, 8, 1581)): root(B, solid, *a)
    M.save(); C.save()
def slope(B, X, Y, xs, K):
    """桥西头下沟的坡：走的线不动，坡面不再是尺子画的。白边断成几截，中间露出几块石头；这条坡章鱼能走，边一格不动，后头那层（崖）贴着坡放几块滚下来的石头，把直线打断。"""
    o = B.a[..., 3] > 0; q = (X > -486) & (X < -352) & (Y > 398) & (Y < 566)
    ed = o & q & ~(np.roll(o, -1, 1) & np.roll(o, -2, 1) & np.roll(o, 1, 0) & np.roll(o, 2, 0)); lab = KG.rgb2lab(B.a[..., :3]); hot = ed & (lab[..., 0] > .52); keep = bn(X + Y, 0 * Y, 17, 9, 1601) > .32; L(B, hot & ~keep, .40 + .03 * bn(X, Y, 7, 7, 1602), STONE, 0); L(B, hot & keep, .74, STONE, 0)
    o2 = o
    cl = o2 & q | o2 & (X > -560) & (X <= -486) & (Y > 414)
    for cx, cy, w, h, s, l in ((-482, 446, 62, 42, 1611, .30), (-424, 500, 42, 30, 1613, .30), (-446, 548, 70, 34, 1615, .275), (-398, 540, 30, 22, 1617, .31)):
        rock(B, cl, cx, cy, w, h, s, l, .25, lip=.12)
    back = ~o & (K.a[..., 3] > 0) & (X > -486) & (X < -300)
    for x, w, h, sd in ((-458, 19, 15, 1631), (-446, 11, 8, 1633), (-419, 24, 20, 1635), (-403, 13, 10, 1637), (-392, 9, 7, 1639), (-375, 17, 11, 1641)): i = int(x + 1960); y = B.y0 + int(np.argmax(o[668:, i])) + 668; rock(K, back, x + 4, y - 2, w * 1.5, h * 1.5, sd, .315, .6, lip=.24, sink=False)
# ================================================================ 暗渠（坐标 = 暗渠.json）
def canal():
    from 渠形 import MAIN, OLDF, JIAO, CHA, at
    box = (0, 0, 4800, 1120); M, C, N = (Whole(渠块, n, box) for n in ('main', 'cliff', '近岸')); B, K = M.B, C.B; X, Y = B.X, B.Y; xs = B.xs; fl = lambda x: at(OLDF, x)
    vault(M, C, ((1668, 92, 44, 1710), (2116, 120, 40, 1720), (2586, 132, 46, 1730)), fl, 1570, 2790, .235, near=True)
    solid = erode(B.a[..., 3] > 0, 6) & (Y > 470); lift(B, (B.a[..., 3] > 0) & (Y > 470), .218, .35)
    wall(B, solid, 2020, 2170, 500, 560, 1740, door=(2098, 12, 30)); wall(B, solid, 1520, 1664, 1008, 1062, 1750); wall(B, solid, 2664, 2770, 470, 540, 1760)
    for a in ((1932, 530, 176, 62, 1801, .266, -.06, 1, True), (1650, 502, 80, 52, 1803, .268, .4), (2396, 530, 104, 84, 1805, .268, .3), (2520, 496, 220, 44, 1807, .262, .03, 1, True), (1690, 696, 170, 34, 1809, .262, -.05, 1, True), (2140, 686, 96, 54, 1811), (2580, 680, 200, 40, 1813, .262, .03, 1, True), (1040, 1040, 110, 64, 1815, .268, -.2), (1270, 1040, 220, 40, 1817, .262, -.03, 1, True), (1400, 1030, 70, 50, 1819), (1790, 1036, 180, 46, 1821, .262, .04, 1, True), (3376, 966, 120, 100, 1823, .270, .35), (3150, 1012, 250, 50, 1825, .262, .02, 1, True), (2996, 930, 74, 70, 1827, .268, -.4)): rock(B, solid, *a)
    for a in ((1884, 474, 1.2, 46, 8, 1831), (3306, 884, 1.6, 40, 8, 1839)): root(B, solid, *a)
    # 水头：一道塌下来的土石坡，斜着没进水里，盖住直边和黑缺口
    P = N.B
    for x, s, k in ((1744, -1, 1901), (1984, 1, 1911), (3290, -1, 1921), (4010, 1, 1931)):
        y0 = float(at(MAIN, x)) + 8; u = s * (X - x); t = y0 + 2 + 44 * np.clip((u - 15) / 46, 0, 1) ** .9 + 3 * wave(X, 17, k) + 1.4 * wave(X, 5, k + 1); m = (u > -9) & (u < 72) & (Y > np.maximum(t, y0 + 1)) & (Y < y0 + 47 + 2 * wave(X, 21, k + 2)); d = Y - t; L(P, m, .245 + .022 * (bn(X, Y, 17, 8, k + 3) > .1) - .02 * (d > 16), STONE, 1); L(P, m & (d < 1.6), .335, STONE, 0)
        r = np.random.default_rng(k)
        for q in range(5): cx = x + s * r.uniform(6, 56); w = r.uniform(12, 24); cy = y0 + 4 + 44 * min(1, max(0, abs(cx - x) - 15) / 46) ** .9; rock(P, (Y > y0 + 1) & (Y < y0 + 49) & (s * (X - x) > -8), cx, cy + 3, w, w * .62, k + 20 + 3 * q, .30)
        wet = (P.a[..., 3] > 0) & (np.abs(X - x) < 60) & (Y > y0 + 30 - 0 * X) & (d < 5) & (u > 26); L(P, wet & (d >= 0) & (d < 1), .40, STONE, 0)
    M.save(); C.save(); N.save(); jing(N)
def jing(N):                                            # 近岸在游戏里是裁紧的小图：框没变就直接换；变了要让 sand-build 重跑 jing_make.py
    G = CLOUD.parent / 'cloud_steam/art/jing/新/渠'
    for f, b, x, y, a in N.parts:
        g = G / f'近岸_{b[8:]}.png'; im = Image.open(f).convert('RGBA'); c = im.crop(im.getbbox())
        if not g.exists(): print('没有', g.name); continue
        if c.size == Image.open(g).size and im.getbbox() == Image.fromarray(a).getbbox(): c.save(g)
        else: print('框变了，要重跑 jing_make：', g.name, Image.open(g).size, c.size)
if __name__ == '__main__':
    A = sys.argv[1:]
    if '镇' in A: town()
    if '渠' in A: canal()
    if '退' in A:
        for o in OLD.rglob('*.png'): f = LIT / o.relative_to(OLD); f.write_bytes(o.read_bytes()); b = {**镇块, **渠块}[str(o.parent.relative_to(OLD))][0]; g = GAME / b / o.name; g.exists() and g.write_bytes(o.read_bytes())
