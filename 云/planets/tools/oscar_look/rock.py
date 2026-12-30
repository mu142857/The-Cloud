"""石头（12-30 起，照小奥斯卡 cloud.md 和作者手改的南桥）。替掉 parts.stone、ground.wall、mason.ashlar 那种一格格铺满的砖。
规矩：缝最多暗一档，断断续续；石头有大有小，边是磨圆的；光从上头偏左来，石头上沿一段亮唇；面上是两三格的小色团；雨水往下淌，墙脚返潮。
明暗都用「画出来的那一档」（0–11），put 里再换回 stage.dusk 之前的数。
明暗分到半档，出图要用这里的 image(c)，别用 K.image。
四种墙：plaster 旧街的抹灰墙，掉了皮露出毛石；smooth 磨光的大石面，几乎看不见缝；rubble 粗凿的毛石；strata 地底下的岩层。"""
import math, numpy as np
from PIL import Image
from .kit import rng, M, N, RAMP, rgb
from . import parts as PA
def put(c, a, lv, m="stone"):
    """lv：画出来第几档。只有石头会被 dusk 改，别的材质照写"""
    lv = np.broadcast_to(lv, (c.h, c.w)); c.put(a, m, 5 + (lv + 1.2 - 5) / 1.3 if m == "stone" else lv.astype(float))
def half(v): return np.floor(np.asarray(v, float) * 2 + .5) / 2
def image(c):
    """和 K.image 一样，只是石头的明暗多分一倍的档：相邻两档差得小，墙才不会一块一块跳"""
    st = c.m == M["stone"]; l = np.clip(np.where(st, half(c.l + 1e-4), np.floor(c.l + .5)), 0, N - 1); lo = np.floor(l).astype(int); hi = np.minimum(lo + 1, N - 1); f = (l - lo)[..., None]; pick = lambda m, u: RAMP[m, np.clip(lo + u, 0, N - 1)] * (1 - f) + RAMP[m, np.clip(hi + u, 0, N - 1)] * f; q = pick(c.m, 0)
    for t, n, u in ((c.r, "sky", 1), (c.g, "gold", 0)): k = np.clip(np.floor(t * 10 + .5) / 10, 0, .8)[..., None]; q = q * (1 - k) + pick(np.full(c.m.shape, M[n]), u) * k
    return Image.fromarray(np.dstack([np.floor(rgb(q) + .5), (c.m > 0) * 255.]).astype(np.uint8))
def lv(c): return 5 + (c.l - 5) * 1.3 - 1.2
def step(c, a, d): a = a & (c.m == M["stone"]); c.l[a] += d / 1.3
def noise(c, sx, sy, seed):
    """-1 到 1 的慢噪声，sx sy 是一团多大"""
    r = rng(seed, sx, sy); H, W = int(c.h / sy) + 3, int(c.w / sx) + 3; g = r.uniform(-1, 1, (H, W)); y, x = PA.yy / sy, PA.xx / sx; i, j = y.astype(int), x.astype(int); v, u = y - i, x - j; v, u = v * v * (3 - 2 * v), u * u * (3 - 2 * u)
    return (g[i, j] * (1 - u) + g[i, j + 1] * u) * (1 - v) + (g[i + 1, j] * (1 - u) + g[i + 1, j + 1] * u) * v
def blots(c, seed, k=1.0):
    """两三格一团的小色团：多数地方是 0，成片的地方才有"""
    n = noise(c, 3.2, 2.3, seed); q = noise(c, 26, 17, seed + 1); return np.where((n > .42) & (q > -.05), .55, np.where((n < -.46) & (q < .15), -.55, 0)) * k
def cells(c, a, cw, ch, seed, p=3.2, wob=2.6, merge=.12):
    """把 a 切成一层层大小不一的石头。返回：第几块、离缝几格、在块里的位置 u v（-1 到 1）、每块一个随机数"""
    r = rng(seed, cw, ch); y, x = np.nonzero(a); x0, x1, y0, y1 = x.min() - cw, x.max() + cw, y.min() - ch, y.max() + ch; S = []; t = y0 + r.uniform(0, ch * .5)
    while t < y1:
        h = ch * r.choice([.66, .85, 1, 1.2, 1.5]); q = x0 + r.uniform(0, cw)
        while q < x1:
            w = cw * r.choice([.5, .7, .9, 1.1, 1.4, 1.8]); tall = r.random() < merge; S.append((q + w / 2, t + h / 2 + r.uniform(-.08, .08) * h, w / 2, h / 2 * (1.5 if tall else 1))); q += w
        t += h
    X = x + wob * noise(c, 19, 13, seed + 5)[y, x]; Y = y + wob * noise(c, 27, 15, seed + 6)[y, x]; d1 = np.full(len(x), 1e9); d2 = d1.copy(); k = np.zeros(len(x), int)
    for i, (sx, sy, w, h) in enumerate(S):
        q = np.flatnonzero((np.abs(X - sx) < w * 1.9 + 6) & (np.abs(Y - sy) < h * 1.9 + 6))
        if not len(q): continue
        d = ((np.abs(X[q] - sx) / w) ** p + (np.abs(Y[q] - sy) / h) ** p) ** (1 / p); b = d < d1[q]; d2[q] = np.where(b, d1[q], np.minimum(d2[q], d)); k[q] = np.where(b, i, k[q]); d1[q] = np.where(b, d, d1[q])
    S = np.array(S); mk = lambda v, z=0.: (lambda o: (o.__setitem__((y, x), v), o)[1])(np.full((c.h, c.w), z)); u, v = (X - S[k, 0]) / S[k, 2], (Y - S[k, 1]) / S[k, 3]; e = (d2 - d1) * np.minimum(S[k, 2], S[k, 3]) * .5; rr = rng(seed, 77).random(len(S) + 1); return mk(k, -1), mk(np.clip(e, 0, 99), 99), mk(u), mk(v), mk(rr[k])
def rubble(c, a, l, cw=30, ch=19, seed=0, tone=.9, joint=.62, tilt=.55, wob=2.6, p=3.2):
    """粗凿的毛石。l：一个数或者一张图。joint：看得见缝的地方占几成"""
    k, e, u, v, n = cells(c, a, cw, ch, seed, p, wob); gate = noise(c, 21, 17, seed + 9) + noise(c, 7, 6, seed + 8) * .5
    f = l + (n - .5) * tone * 1.5 - (u * .4 + v * .75) * tilt + grain(c, seed + 3, .9) + noise(c, 9, 6, seed + 4) * .2; b = half(f)
    base = half(l + (n - .5) * tone * 1.5); on = gate > .9 - joint * 1.8; j = (e < .85) & on; lip = (e >= .85) & (e < 1.9) & (v < -.35) & (gate > .55 - joint * 1.4); low = (e >= .85) & (e < 2) & (v > .5) & (gate > .2)
    b = np.where(j, base - .75, np.where(lip, base + .75, np.where(low, np.minimum(b, base), b))); corner = (e < 1.5) & (np.abs(u) > .72) & (np.abs(v) > .6) & (gate > .1); b = np.where(corner, base - .75, b); put(c, a, half(b)); return k, e, u, v, n
def quiet(c, l, seed, big=.45, sx=74, sy=52):
    """大面上慢慢变的明暗：一片片折边的色块，不是渐变"""
    return l + noise(c, sx, sy, seed) * big + noise(c, 15, 11, seed + 1) * .14
def grain(c, seed, k=1.0):
    """小色团和竖着的淡痕。疏密跟着一层慢变化走：有的地方干净，有的地方旧"""
    d, e = noise(c, 46, 38, seed + 1), noise(c, 30, 52, seed + 4); n, v = noise(c, 2.8, 2.1, seed + 2), noise(c, 2.6, 34, seed + 3); u = np.where(n > .7 - np.clip(d, 0, 1) * .5, .5, 0) + np.where(n < -.7 + np.clip(-d, 0, 1) * .5, -.5, 0); return (u - (v < -.6 - e * .4) * .4 + (v > .72 - e * .3) * .3) * k
def facets(c, x0, x1, seed, w=46, amp=.34, lip=1.0):
    """大墙面不是一整张平板：竖着分成几道受光面，交界弯着走，朝光那侧贴一道断断续续的亮唇"""
    r = rng(seed, x0, 5); x = x0 - int(r.integers(0, w // 2)); g = np.zeros((c.h, c.w), int); o = np.zeros((c.h, c.w)); X = PA.xx.astype(int); i = 0
    while x < x1 + w:
        z = noise(c, 9, 27, seed * 31 + i)[:, :1] * 8 + noise(c, 9, 8, seed * 37 + i)[:, :1] * 2.2; e = np.round(x + z).astype(int); on = noise(c, 9, 15, seed * 41 + i)[:, :1] > -.1; g += X >= e; o += ((X == e) * .5 - (X == e - 1) * .35) * on * lip; x += int(w * r.uniform(.6, 1.45)); i += 1
    t = r.uniform(.15, 1, i + 1) * np.where(np.arange(i + 1) % 2, 1, -1); return t[g] * amp + o
def soften(c, a, r=11, k=.9):
    """哪一格都不许比身边一圈的平均暗过 k 档：墙上没有黑窟窿，背光那条边也不会压成黑线"""
    b = (c.m == M["stone"]).astype(float); f = lambda q, ax: (lambda p: (np.take(p, range(2 * r + 1, 2 * r + 1 + q.shape[ax]), ax) - np.take(p, range(q.shape[ax]), ax)) / (2 * r + 1))(np.pad(q, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode="edge").cumsum(ax)); m = f(f(c.l * b, 0), 1) / np.maximum(f(f(b, 0), 1), 1e-3); q = a & (b > 0); c.l[q] = np.maximum(c.l[q], (m - k / 1.3)[q])
def redrim(c, a):
    """挨着夜空的边：城里那片红光从后头漏过来，最外一格暖而亮，第二格淡一点"""
    st = (c.m == M["stone"]) & a; o = (c.m == 0) & a; side = np.roll(o, 1, 1) | np.roll(o, -1, 1); two = (np.roll(o, 2, 1) | np.roll(o, -2, 1)) & ~side; top = np.roll(o, 1, 0)
    for q, l, r in ((two & st, 3, .15), (side & st, 4.5, .45), (top & st, 0, .3)): c.l[q] = np.maximum(c.l[q], 5 + (l + 1.2 - 5) / 1.3); c.r[q] = np.maximum(c.r[q], r)
def ghost(c, x0, y0, x1, y1, seed=0):
    """旧匾摘走以后的印子：底下的墙没熏黑，浅半档；四个钉眼，底下一小道锈"""
    q = c.box(x0, y0, x1, y1) & (noise(c, 7, 5, seed) > -.72); r = rng(seed, 2)
    for u, v in ((x0, y0), (x1 - 1, y0), (x0, y1 - 1), (x1 - 1, y1 - 1)): q &= ~c.disc(u, v, r.uniform(1.4, 3), r.uniform(1.2, 2.4))
    step(c, q, .6); step(c, np.roll(q, 1, 0) & ~q, -.4)
    for u, v in ((x0 + 4, y0 + 3), (x1 - 6, y0 + 3), (x0 + 4, y1 - 4), (x1 - 6, y1 - 4)): step(c, c.box(u, v, u + 2, v + 1), -1.2); step(c, c.box(u, v + 1, u + 1, v + int(r.integers(4, 9))), -.5)
def streaks(c, x0, x1, y, n, seed, long=(14, 52), d=-.8, a=None):
    """雨水从檐口、窗台底下淌下来：宽窄不一，越往下越细，走着走着歪一格"""
    r = rng(seed, x0, y); q = np.zeros((c.h, c.w))
    for _ in range(n):
        x = r.uniform(x0, x1); w = r.choice([1, 2, 2, 3, 4]); h = r.uniform(*long)
        for i in range(int(h)):
            if i % 7 == 6: x += r.choice([-1, 0, 0, 1])
            z = max(1, round(w * (1 - i / h) + .3)); t = int(y + i); s = int(x + (w - z) / 2)
            if 0 <= t < c.h: q[t, max(0, s):max(0, s + z)] = 1
    q = q > 0; step(c, q & a if a is not None else q, d)
def crack(c, x, y, n, seed, d=-1, a=None, dirs=(-.35, 1)):
    """一条细裂缝：拐几个弯，中途分一岔，头粗尾细，亮的一侧有一点唇"""
    r = rng(seed, x, y); q = np.zeros((c.h, c.w), bool)
    def walk(x, y, n, dx):
        for i in range(n):
            if i % int(r.integers(3, 7)) == 0: dx = float(np.clip(dx + r.uniform(-.8, .8), -1.1, 1.1))
            p = x; x += dx; X, Z = sorted((int(round(p)), int(round(x)))); t = int(y + i); 0 <= t < c.h and q.__setitem__((t, slice(max(0, X), max(0, Z + 1) if Z - X else max(0, X + 1))), True)
            if n > 14 and i == n // 2: walk(x, y + i, n // 3, -dx - .5)
    walk(x, y, n, dirs[0]); q = q & a if a is not None else q; step(c, q, d); s = np.roll(q, 1, 1) & ~q; step(c, s & (noise(c, 5, 5, seed) > .1), .8)
def damp(c, a, y, h, seed, d=-.7):
    """墙脚返潮：上沿一团一团往上爬"""
    t = y - h * (.62 + .38 * noise(c, 17, 999, seed)[0]) - noise(c, 5, 999, seed + 1)[0] * 1.6; step(c, a & (PA.yy >= t[None]), d)
def plaster(c, a, l, seed=0, bare=()):
    """旧街的墙：抹了一层灰，刷过不止一遍。bare：[(cx, cy, rx, ry)] 灰皮掉了的地方，露出里头的毛石，灰皮的边有厚度"""
    x = np.nonzero(a.any(0))[0]; put(c, a, half(quiet(c, l, seed) + facets(c, x[0], x[-1], seed, 34, .3) + grain(c, seed)))
    if not len(bare): return np.zeros_like(a)
    q = np.full((c.h, c.w), 9.); w = noise(c, 11, 8, seed + 11) * .34 + noise(c, 4, 3.4, seed + 12) * .16
    for x, y, rx, ry in bare: q = np.minimum(q, np.hypot((PA.xx - x) / rx, (PA.yy - y) / ry))
    b = a & (q + w < 1); rubble(c, b, l - .75, 17, 10, seed + 13, .8, .8, .5, 1.6)
    up = b & ~np.roll(b, 1, 0); put(c, up, l - 1.4); put(c, b & ~up & ~np.roll(b, 1, 1), l - 1); ed = a & ~b & np.roll(b, 1, 0); put(c, ed & (noise(c, 6, 4, seed + 14) > -.3), np.floor(l + 1.5)); return b      # 上头的灰皮往下投一道影，底下那道边接着光
def smooth(c, a, l, seed=0, cw=84, ch=43, show=.26, w=52, k=.6):
    """磨光的大石面：竖着几道受光面，脏得少；缝只在零星几处看得出半档，其余连成一片"""
    _, e, u, v, n = cells(c, a, cw, ch, seed, 9, .7, 0); g = noise(c, 34, 23, seed + 9) + noise(c, 9, 7, seed + 8) * .3; x = np.nonzero(a.any(0))[0]; f = quiet(c, l, seed + 1) + facets(c, x[0], x[-1], seed, w, .28, .8) + grain(c, seed, k) + (n - .5) * .3; on = g > .62 - show; f = np.where((e < .6) & on, f - .6, np.where((e >= .6) & (e < 1.5) & (v < -.5) & (g > .8 - show), f + .5, f)); put(c, a, half(f))
def strata(c, a, l, seed=0, dip=.05):
    """地底下的岩层：一层层厚薄不一，微微起伏、往右沉；层里错开的竖裂，突出来的层上沿接一点光"""
    r = rng(seed, 3); y = PA.yy - PA.xx * dip + noise(c, 64, 999, seed) * 6 + noise(c, 17, 30, seed + 1) * 2.2; ed = [-60.]
    while ed[-1] < c.h + 80: ed.append(ed[-1] + r.choice([5, 7, 8, 11, 14, 19]))
    ed = np.array(ed); i = np.searchsorted(ed, y, "right") - 1; t = y - ed[i]; T = np.diff(ed)[i]; h = r.uniform(-.7, .7, len(ed))[i]; off = r.uniform(0, 90, len(ed))[i]; wd = r.choice([26, 38, 54, 80], len(ed))[i]
    s = PA.xx + off + noise(c, 9, 7, seed + 2) * 3 + t * .35; col = np.floor(s / wd); m = np.abs(np.sin(i * 37.7 + col * 91.3) * 4375.85) % 1; f = l + h + (m - .5) * .8 - t / T * .5 + noise(c, 22, 9, seed + 3) * .45 + blots(c, seed + 4, .55); b = half(f); q = half(l + h)
    b = np.where((t < 1.1) & (h > .1) & (noise(c, 15, 9, seed + 5) > -.2), q + 1, b); b = np.where((T - t < 1) & (noise(c, 19, 9, seed + 6) > -.15), np.minimum(b, q - 1), b); vert = (s % wd < 1) & (T > 7) & (m > .35); b = np.where(vert, q - 1, b); put(c, a, np.maximum(b, 0))
def quoins(c, x0, x1, y0, y1, l, seed=0, side=1, a=None, depth=6):
    """墙角石：长长短短错着砌，每块咬进墙里多少都不一样；有的和墙一个颜色，几乎看不出来。side：1 往左咬，-1 往右，0 两边"""
    r = rng(seed, 21); y = y0; i = 0
    while y < y1:
        h = int(r.choice([10, 13, 15, 18, 22])); h = y1 - y if y1 - y - h < 9 else h; o = int(round(depth * (r.uniform(.6, 1.3) if i % 2 else r.uniform(0, .35)))); o2 = int(round(depth * (r.uniform(.5, 1.3) if i % 2 else r.uniform(0, .4)))); p, q = x0 - (o if side >= 0 else 0), x1 + (o2 if side <= 0 else 0); z = min(y1, y + h); b = c.box(p, y, q, z); X, Y = PA.xx - p, PA.yy - y; w, H = q - p, z - y; t = l[int(np.clip(y, 0, c.h - 1)), int(np.clip(x0, 0, c.w - 1))] if isinstance(l, np.ndarray) else l
        b &= ~(((X < 1) | (X > w - 2)) & ((Y < 1) | (Y > H - 2))) & ~((X < 2) & (Y < 1)) & ~((X > w - 3) & (Y < 1)); b = b & a if a is not None else b; n = r.uniform(-.55, .4); plain = r.random() < .3
        f = half(t + n - (X / w - .5) * .9 - (Y / H - .5) * .8 + blots(c, seed + i, .8) + noise(c, 8, 5, seed + i + 40) * .3); put(c, b, f); g = half(t + n); k = noise(c, 11, 7, seed + i + 60); put(c, b & (Y < 1) & (k > (.2 if plain else -.4)), g + 1); put(c, b & (Y >= 1) & (X < 1) & (k > -.1), g + 1); put(c, b & (Y >= H - 1) & (k > (.1 if plain else -.7)), g - 1); put(c, b & (X >= w - 1) & (Y > 0) & (k < .5), g - 1); y = z; i += 1
def ring(c, cx, cy, r0, r1, l, seed=0, a=None, rise=1.0, deep=7):
    """拱圈：石头长短不一，外沿一道亮；里头一圈拱腹退在影子里。r0 洞口，r1 外沿；rise 压扁几成。返回洞口"""
    d = np.hypot(PA.xx + .5 - cx, (PA.yy + .5 - cy) / rise); t = np.arctan2(cy - PA.yy, PA.xx - cx); up = PA.yy < cy; q = rng(seed, 5); ed = [0.]
    while ed[-1] < math.pi: ed.append(ed[-1] + q.uniform(.13, .27))
    ed = np.array(ed); k = np.clip(np.searchsorted(ed, t, "right") - 1, 0, len(ed) - 1); f = q.uniform(-.4, .4, len(ed))[k]; near = (np.abs(t - ed[k]) * d < .8); b = up & (d >= r0) & (d < r1 + (np.sin(k * 7.3) > .3) * 2); b = b & a if a is not None else b
    s = half(l + f - np.cos(t) * .3 + (np.sin(t) - .6) * .5 + blots(c, seed + 2, .8)); put(c, b, s); put(c, b & near, s - 1); put(c, b & (np.abs(d - r1) < 1.2) & (noise(c, 13, 13, seed + 4) > -.35), s + 1); so = up & (d >= r0 - deep) & (d < r0); so = so & a if a is not None else so; put(c, so, half(l - 1.9 + np.where(d > r0 - 2, -.4, 0) + np.cos(t) * -.5 + blots(c, seed + 3, .6))); return up & (d < r0 - deep)
def soffit(c, x0, x1, y, h, l, seed=0, gap=(27, 40), a=None):
    """楼板底下：梁头一个个探出来，梁和梁之间的影子上深下浅，不是一条黑带"""
    b = c.box(x0, y, x1, y + h); b = b & a if a is not None else b; put(c, b, half(l - 1.5 + (PA.yy - y) / h * 1.2 + noise(c, 21, 9, seed) * .35)); r = rng(seed, x0); x = x0 + int(r.integers(6, 16))
    while x < x1 - 12: w = int(r.integers(8, 12)); q = c.box(x, y, x + w, y + h) & b & ~((PA.yy > y + h - 3) & (PA.xx > x + w - 1 - (PA.yy - y - h + 4))); put(c, q, l); put(c, q & (PA.xx < x + 1), l + 1); put(c, q & (PA.yy < y + 1), l + 1); put(c, q & (PA.yy >= y + h - 1), l - 1); put(c, q & (PA.xx >= x + w - 2) & (PA.yy > y), l - 1); step(c, c.box(x + w, y + 1, x + w + 3, y + h) & b, -.6); x += w + int(r.integers(*gap))
def slab(c, x0, x1, y, D=12, H=10, l=3, seed=0, ends=(0, 0)):
    """楼板的正面：踩得发亮的石棱、一排长短不一的石条、金线、梁头。ends：1 是断头，用一块竖着的端头石收住"""
    r = rng(seed, 9); b = c.box(x0, y, x1, y + D); x = x0 - int(r.integers(0, 30)); f = np.zeros((c.h, c.w)); j = np.zeros_like(b)
    while x < x1: w = int(r.choice([34, 46, 58, 71, 90])); q = c.box(x, y, x + w, y + D); f[q] = r.uniform(-.45, .45); j |= c.box(x, y + 2, x + 1, y + D - int(r.choice([0, 0, 2, 4]))); x += w
    s = half(l + .35 + f - (PA.yy - y) / D * .5 + blots(c, seed + 1, .8) + noise(c, 24, 6, seed + 2) * .3); put(c, b, s); put(c, b & j, s - 1); put(c, b & np.roll(j, 1, 1) & (PA.yy < y + 6), s + 1)
    wear = noise(c, 31, 9, seed + 3); put(c, c.box(x0, y, x1, y + 1), np.where(wear > .15, 7, 6)); put(c, c.box(x0, y + 1, x1, y + 2), np.where(wear > .45, 6, 5)); put(c, c.box(x0, y + 2, x1, y + 3), np.where(noise(c, 9, 5, seed + 4) > .2, 4, l + .3)); g = c.box(x0, y + D, x1, y + D + 1); put(c, g, np.where(noise(c, 40, 9, seed + 5) > .2, 7, 6), "gold"); put(c, c.box(x0, y + D + 1, x1, y + D + 3), 4); put(c, c.box(x0, y + D + 2, x1, y + D + 3), 3); soffit(c, x0, x1, y + D + 3, H - 3, 3, seed + 6)
    for s, e, x in ((-1, ends[0], x0), (1, ends[1], x1)):
        if not e: continue
        p, q = sorted((x, x - s * 13)); z = c.box(p, y, q, y + D + H); X = PA.xx - p; z &= ~((X > 11) & ((PA.yy < y + 1) | (PA.yy > y + D + H - 2)) if s > 0 else (X < 1) & ((PA.yy < y + 1) | (PA.yy > y + D + H - 2))); v = half(l + 1.1 - X / 13 * .8 - (PA.yy - y) / (D + H) * .9 + blots(c, seed + 8, .8)); put(c, z, v); put(c, z & (PA.yy < y + 2), 6); put(c, z & (PA.yy < y + 1), 7); put(c, z & (X < 1), v + 1); put(c, z & (X >= 12), v - 1); put(c, z & (PA.yy >= y + D + H - 1), v - 1); put(c, c.box(p + 3, y + D - 4, q - 4, y + D - 3), 2); put(c, c.box(p + 3, y + D - 3, q - 4, y + D - 2), 4)
def steps(c, x0, y0, x1, y1, n, F, l=3, seed=0, a=None):
    """石阶：低头 (x0,y0) 高头 (x1,y1)。梯身是整块的实心石墩，比身后的墙亮一档，立面朝光有一道竖棱；踏面磨亮，鼻子只挑出一格；右边墙上落一道斜影"""
    s = 1 if x1 > x0 else -1; dx, dy = (x1 - x0) / n, (y0 - y1) / n; top = np.full(c.w, 1e9); X = np.arange(c.w); T = []
    for i in range(n): p, q = sorted((round(x0 + dx * i), round(x0 + dx * (i + 1)))); y = round(y0 - dy * (i + 1)); top[(X >= p) & (X < q)] = y; T.append((p, q, y))
    m = (PA.yy >= top[None]) & (PA.yy < F); sh = np.roll(m, (4, -s * 6), (0, 1)) & ~m & (PA.yy < y0); step(c, sh, -.6); lo, hi = min(x0, x1), max(x0, x1)
    k, e, u, v, r = cells(c, m, 23, 8.5, seed, 7, .8, 0); put(c, m, half(l + (r - .5) * .7 - np.clip((PA.yy - top[None] - 6) / 26, 0, 1) * .9 + noise(c, 11, 7, seed + 1) * .3 + blots(c, seed + 2, .7) - (e < .7) * (noise(c, 13, 9, seed + 3) > -.1)))
    for i, (p, q, y) in enumerate(T):
        h = round(dy); k, d = (p - 1, q) if s > 0 else (p, q + 1); put(c, c.box(k, y, d, y + 1), 7 if i % 3 else 6); put(c, c.box(k, y + 1, d, y + 2), 5); put(c, c.box(p, y + 2, q, y + 3), 2.6); e = p if s > 0 else q - 1; put(c, c.box(e, y + 3, e + 1, y + h), l + 1.2); put(c, c.box(e - (s < 0), y + 3, e - (s < 0) + 1, y + h), l + .8)
def tidy(c, a, n=2):
    """落单的一两格并进旁边：留下的都是两三格以上的团"""
    b = (half(lv(c)) * 2).astype(int); a = a & (c.m == M["stone"])
    for _ in range(n):
        nb = np.stack([np.roll(b, (dy, dx), (0, 1)) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]); ok = np.stack([np.roll(c.m == M["stone"], (dy, dx), (0, 1)) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]); same = ((nb == b) & ok).sum(0); lone = a & (same < 2); best = np.zeros_like(b); most = np.full(b.shape, -1)
        for q in range(24): t = ((nb == q) & ok).sum(0); z = t > most; best[z] = q; most[z] = t[z]
        b = np.where(lone & (most > 2), best, b)
    ch = a & (b != half(lv(c)) * 2); c.l[ch] = (5 + (b / 2 + 1.2 - 5) / 1.3)[ch]
def pipe(c, pts, w=5, m="copper", l=4, every=34):
    """落水管、铸铁管：圆的，亮带偏左上；隔一段一只接箍，接箍钉在墙上，拐弯处一只弯头"""
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        v = xa == xb; p, q = (min(ya, yb), max(ya, yb)) if v else (min(xa, xb), max(xa, xb)); sh = c.box(xa + w, p, xa + w + 2, q) if v else c.box(p, ya + w, q, ya + w + 2); step(c, sh, -.8)
        for i in range(w): t = i / (w - 1); d = 2.2 if .15 < t < .4 else .8 if t <= .15 else 0 if t < .7 else -1.2; put(c, c.box(xa + i, p, xa + i + 1, q) if v else c.box(p, ya + i, q, ya + i + 1), l + d, m)
        for t in range(p + every // 2, q - 4, every): z = c.box(xa - 1, t, xa + w + 1, t + 4) if v else c.box(t, ya - 1, t + 4, ya + w + 1); put(c, z, l + .4, m); put(c, z & (np.roll(~z, 1, 0) if v else np.roll(~z, 1, 1)), l + 2.8, m); put(c, z & (np.roll(~z, -1, 0) if v else np.roll(~z, -1, 1)), l - 1.6, m)
    for x, y in pts[1:-1]: z = c.box(x - 1, y - 1, x + w + 1, y + w + 1) & ~(((PA.xx < x) | (PA.xx >= x + w)) & ((PA.yy < y) | (PA.yy >= y + w))); put(c, z, l + .4, m); put(c, z & (PA.yy < y), l + 2.6, m); put(c, z & (PA.xx >= x + w), l - 1.4, m)
def window(c, x, y, w, h, l, seed=0, bars=True):
    """墙上一扇暗窗：石头窗套，窗台挑出来，洞口左壁接光、上沿在影子里；里头深蓝，带一点冷反光，外头几根铁栅"""
    quoins(c, x - 5, x, y - 1, y + h + 1, l + .6, seed, 1, None, 3); quoins(c, x + w, x + w + 5, y - 1, y + h + 1, l + .2, seed + 1, -1, None, 3); z = c.box(x - 9, y - 9, x + w + 9, y - 1); r = PA.xx - x + 9; put(c, z, half(l + 1 - (PA.yy - y + 9) / 8 * .9 - r / (w + 18) * .5 + blots(c, seed + 2, .7))); put(c, z & (PA.yy < y - 8), l + 2)
    for q in (.31, .7): k = int(x - 9 + (w + 18) * q); put(c, c.box(k, y - 8, k + 1, y - 1), l)
    o = c.box(x, y, x + w, y + h); t = (PA.yy - y) / h; put(c, o, half(1.2 + t * 1.9 + (((PA.xx - x) + (PA.yy - y) * .6) % 47 < 9) * 1.1), "glass"); put(c, c.box(x, y, x + 2, y + h), 4); put(c, c.box(x + w - 1, y, x + w, y + h), 1); put(c, c.box(x, y, x + w, y + 3), 1); put(c, c.box(x + 2, y + 3, x + w - 1, y + 4), 1, "glass"); put(c, c.box(x + w // 2, y + 3, x + w // 2 + 2, y + h), 2); put(c, c.box(x + 2, int(y + h * .42), x + w - 1, int(y + h * .42) + 2), 2)
    if bars: [(put(c, c.box(q, y + 1, q + 1, y + h), 3.6), put(c, c.box(q + 1, y + 1, q + 2, y + h), 1)) for q in range(x + 5, x + w - 3, 6)]; [(put(c, c.box(x, q, x + w, q + 1), 4), put(c, c.box(x, q + 1, x + w, q + 2), 2)) for q in (y + 11, y + h - 12)]
    step(c, c.box(x - 6, y + h + 6, x + w + 8, y + h + 9), -.9); z = c.box(x - 8, y + h, x + w + 8, y + h + 5); put(c, z, half(l + .7 - (PA.xx - x) / w * .4)); put(c, z & (PA.yy < y + h + 1), l + 3); put(c, z & (PA.yy >= y + h + 4), l - 1); streaks(c, x - 6, x + w + 6, y + h + 6, 7, seed + 5, (8, 34))
def glow(c, x, y, rx, ry, k=2.2, seed=0, top=0, only=None):
    """灯照亮身后的墙：几圈碎边的亮，很快就没；带一点金"""
    d = np.hypot((PA.xx - x) / rx, (PA.yy - y) / np.where(PA.yy > y, ry, ry * .7)) + noise(c, 9, 7, seed) * .16 + noise(c, 4, 3, seed + 1) * .07; q = np.floor(np.clip(1.1 - d, 0, 1) * 8) / 8; a = (q > 0) & (c.m == M["stone"]) & (PA.yy >= top); a = a & only if only is not None else a; c.l[a] += (k * q / 1.3)[a]; c.g[a] = np.maximum(c.g[a], (q * .45)[a])
def column(c, cx, y0, y1, w, l=3.4, seed=0, r=0.):
    """圆柱：亮带偏左，背光那边最多暗一档半，不压黑；柱身是几段接起来的，接缝不在一样高"""
    h = w / 2; B, C = max(4, round(w * .34)), max(6, round(w * .5)); t0, t1 = y0 + C, y1 - B; a = c.box(cx - h, t0, cx + h, t1); t = (PA.xx + .5 - cx) / h; v = l + np.select([t < -.8, t < -.55, t < -.25, t < 0, t < .3, t < .6, t < .86], [1.6, 2.2, 3, 1.6, .5, -.4, -1.3], -.6) + noise(c, 40, 34, seed) * .3; f = np.floor((PA.xx + .5 - cx + h) % 4) == 3; put(c, a, half(np.where(f & (np.abs(t) < .85), v - .8, v))); r_ = rng(seed, 4); y = t0 + int(r_.integers(22, 40))
    while y < t1 - 14: put(c, c.box(cx - h, y, cx + h, y + 1) & a, half(v - .6)); step(c, c.box(cx - h, y + 1, cx, y + 2) & a, .8); y += int(r_.integers(34, 58))
    step(c, a & (PA.yy < t0 + 3), -1); r and c.r.__setitem__(a & (t > .86), r)
    PA.column(c, cx, y0, y0 + C + 1, w, "stone", 4.6, False, "gold", 0, 0, False); z = c.box(cx - h, t0, cx + h, t0 + 2) & (c.m == M["stone"]); put(c, z, 2)
    for o, p, q in ((2, t1, t1 + B // 2), (4, t1 + B // 2, y1)): b = c.box(cx - h - o, p, cx + h + o, q); put(c, b, half(l + .6 - (PA.xx - cx) / h * .8)); put(c, b & (PA.yy < p + 1), np.where(PA.xx < cx + h * .3, 6, 5))
