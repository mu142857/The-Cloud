"""【抄来的一份】原件在 PR 15（claude/project-thread-4dr9qo）的 tools/cat_planet/，那边合并以后这份可以删，改成直接 import。

猫娘星球女性居民用的小画图库：把身体当成一堆有厚度的胶囊和椭球，先算出高度，再照着光分级上色。

为什么另写一个：catkit 的「垫子式打光」只能把一块平面形状鼓起来，画不出肩、臂、手这些一块压一块的
肌肉，第一版的女性所以像个圆滚滚的玩偶（作者 12-25：「你这个人物有点过于粗糙了」）。
这里每个部位都有前后（z），谁挡谁、谁在谁身上投影子都是算出来的。
规矩同主角（tools/hero_art.py）：硬边、不描边、不用纯黑纯白，每格只记「哪条色阶、第几级」，
影子就是降一级。光从左上来。
"""
import math
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

LIGHT = np.array([-.5, -.62, .6])
LIGHT /= np.linalg.norm(LIGHT)


def oklch(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
           -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
           -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)
    out = []
    for c in rgb:
        c = min(1., max(0., c))
        c = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        out.append(int(round(min(1., max(0., c)) * 255)))
    return tuple(out)


def ramp(*lch):
    return [oklch(*c) for c in lch]


def fur_ramp(L, C, h, n=6, cool=285):
    """一条毛色：越暗越偏冷紫、越亮越偏暖黄，中间是本色。L 是中间偏亮那一级的明度。"""
    out = []
    for i in range(n):
        t = i / (n - 1)                       # 0 最暗
        l = L - .36 + .46 * t
        c = C * (.62 + .5 * math.sin(math.pi * min(1, t * 1.15)))
        dh = ((cool - h + 180) % 360 - 180) * (.30 * (1 - t) ** 1.6) + 14 * max(0, t - .6)
        out.append(oklch(l, c, h + dh))
    return out


def spline_open(P, n=6):
    """穿过每个点的一条顺的线。"""
    P = np.array(P, float); m, out = len(P), []
    g = lambda k: P[min(max(k, 0), m - 1)]
    for i in range(m - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-1])
    return [tuple(q) for q in out]


class Fig:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.z = np.full((h, w), -1e9)
        s.mat = np.full((h, w), -1)            # 第几条色阶
        s.tag = np.full((h, w), -1)            # 哪个部位
        s.fx = np.zeros((h, w)); s.fy = np.ones((h, w))    # 毛往哪边倒
        s.Y, s.X = np.mgrid[0:h, 0:w].astype(float)
        s.ramps, s.names, s.tags = [], [], []
        s.lv = None
        s.ta = np.zeros((h, w)); s.td = np.zeros((h, w))      # 在这个部位里：顺着走到哪（0..1）、横着偏多少（-1..1）
        s.over = []                                   # 半透明的东西（镜片）：(哪些格, 颜色, 多浓)

    # ------------------------------------------------------------ 色阶和部位
    def ramp(s, name, cols):
        s.names.append(name); s.ramps.append(np.array(cols, np.uint8)); return len(s.names) - 1

    def R(s, name):
        return s.names.index(name)

    def T(s, tag):
        if tag not in s.tags:
            s.tags.append(tag)
        return s.tags.index(tag)

    def _write(s, inside, z, mat, tag, flow, ta=None, td=None):
        k = inside & (z > s.z)
        if ta is not None:
            s.ta[k] = ta[k]; s.td[k] = td[k]
        s.z[k] = z[k]; s.mat[k] = s.R(mat); s.tag[k] = s.T(tag)
        if flow is not None:
            n = math.hypot(*flow) or 1
            s.fx[k], s.fy[k] = flow[0] / n, flow[1] / n
        return k

    # ------------------------------------------------------------ 有厚度的形状
    def cap(s, a, b, ra, rb, mat='fur', tag='body', za=0., zb=0., zs=1., flow='along'):
        """一根两头粗细不同的胶囊。za / zb 是两头离画面多近，zs<1 压扁。"""
        ax, ay = a; bx, by = b
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy or 1e-6
        t = np.clip(((s.X - ax) * dx + (s.Y - ay) * dy) / L2, 0, 1)
        d = np.hypot(s.X - (ax + dx * t), s.Y - (ay + dy * t))
        r = ra + (rb - ra) * t
        z = za + (zb - za) * t + zs * np.sqrt(np.clip(r * r - d * d, 0, None))
        if flow == 'along':
            flow = (dx, dy) if L2 > 1 else (0, 1)
        sd = ((s.X - ax) * dy - (s.Y - ay) * dx) / math.sqrt(L2) / np.maximum(r, 1e-6)
        return s._write(d < r, z, mat, tag, flow, t, sd)

    def ell(s, c, a, b, deg=0, mat='fur', tag='body', z=0., zs=1., flow=(0, 1)):
        t = math.radians(deg)
        u = (s.X - c[0]) * math.cos(t) + (s.Y - c[1]) * math.sin(t)
        v = -(s.X - c[0]) * math.sin(t) + (s.Y - c[1]) * math.cos(t)
        q = (u / a) ** 2 + (v / b) ** 2
        zz = z + zs * min(a, b) * np.sqrt(np.clip(1 - q, 0, None))
        return s._write(q < 1, zz, mat, tag, flow, v / b * .5 + .5, u / a)

    def poly(s, pts, mat='fur', tag='body', z=0., flow=(0, 1), bulge=0.):
        """平的一片（耳朵、布片）。bulge>0 时中间鼓一点。"""
        from PIL import ImageDraw
        k = 6
        im = Image.new('L', (s.w * k, s.h * k))
        ImageDraw.Draw(im).polygon([((x + .5) * k, (y + .5) * k) for x, y in pts], fill=255)
        m = np.asarray(im, float).reshape(s.h, k, s.w, k).mean((1, 3)) > 127
        zz = np.full((s.h, s.w), float(z))
        if bulge:
            d = ndi.distance_transform_edt(m)
            zz += bulge * np.sqrt(np.clip(d / (d.max() or 1), 0, 1))
        return s._write(m, zz, mat, tag, flow)

    def mask(s, *tags):
        m = np.zeros((s.h, s.w), bool)
        for t in tags:
            if t in s.tags:
                m |= s.tag == s.tags.index(t)
        return m

    # ------------------------------------------------------------ 打光
    def light(s, cuts=(-.30, -.02, .26, .50, .74), soft=.9, tooth=None, fur=('fur',), cast=5, seed=0, nz=1.0, ao=7.5):
        """高度 → 法线 → 分级。fur 里的色阶，明暗交界被拉成顺着毛倒向的一撮一撮。"""
        on = s.mat >= 0
        z = np.where(on, s.z, np.nan)
        zf = ndi.gaussian_filter(np.where(on, s.z, 0), soft) / np.maximum(ndi.gaussian_filter(on.astype(float), soft), 1e-6)
        zf = np.where(on, zf, 0)
        # 边界外面当成往后掉下去，这样轮廓那一圈朝外
        zo = np.where(on, zf, ndi.grey_erosion(np.where(on, zf, 1e9), size=3) - 2.2)
        zo = np.where(zo > 1e8, 0, zo)
        gy, gx = np.gradient(zo)
        n = np.stack([-gx, -gy, np.ones_like(gx) * nz], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        lit = n @ LIGHT
        # 毛：交界线变成齿
        isfur = np.isin(s.mat, [s.R(f) for f in fur if f in s.names])
        if tooth:
            per, amp = tooth
            rng = np.random.default_rng(seed)
            jit = ndi.zoom(rng.uniform(0, 1, (s.h // 5 + 2, s.w // 5 + 2)), 5, order=1)[:s.h, :s.w]
            u = (s.X * s.fy - s.Y * s.fx) / per + jit * 1.3          # 横着毛的方向数格子
            v = (s.X * s.fx + s.Y * s.fy) / (per * 2.2)              # 顺着毛
            saw = np.abs((u % 1) - .5) * 2                             # 0..1 三角
            saw = saw * (.6 + .4 * np.sin(v * 2 * np.pi + jit * 9))
            lit = lit + np.where(isfur, (saw - .45) * amp, 0)
        lit = np.where(isfur, lit, lit * .5 + .16)                    # 布和别的料子明暗收一点
        lv = np.digitize(lit, cuts)
        # 夹缝：比周围一圈低一截的地方（胳肢窝、两腿中间、下巴底下）再暗一级
        hi = ndi.maximum_filter(np.where(on, zf, -1e9), size=7)
        lv = np.where(on & (hi - zf > ao), lv - 1, lv)
        # 投影：朝光的方向上有比自己高出一截的东西，就降一级
        sh = np.zeros_like(on)
        for k in range(1, cast + 1):
            zz = ndi.shift(zf, (k * 1.0, k * .8), order=0, cval=-1e9)
            oo = ndi.shift(on.astype(int), (k * 1.0, k * .8), order=0) > 0
            sh |= oo & (zz - zf > 2.0 + k * 1.1)
        s.shadow = sh & on
        lv = np.where(s.shadow, np.maximum(lv - 1, 0), lv)
        nl = np.array([len(r) for r in s.ramps])[np.maximum(s.mat, 0)]
        s.lv = np.clip(lv, 0, nl - 1)
        s.lv = np.where(isfur, np.maximum(s.lv, 1), s.lv)             # 毛不落到最暗那级，留给眼皮和缝
        s.lit = lit
        s.clean()
        return s

    def clean(s, rounds=2):
        """孤零零的一格并回旁边：四邻里同色阶同级的不到一个，就改成邻居里最多的那一级。"""
        for _ in range(rounds):
            same = np.zeros((s.h, s.w), int)
            cand = []
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                nm = np.roll(np.roll(s.mat, dy, 0), dx, 1); nv = np.roll(np.roll(s.lv, dy, 0), dx, 1)
                same += (nm == s.mat) & (nv == s.lv)
                cand.append(np.where(nm == s.mat, nv, -1))
            cand = np.stack(cand)
            best = s.lv.copy(); bc = np.zeros((s.h, s.w), int)
            for v in range(8):
                c = (cand == v).sum(0)
                best = np.where(c > bc, v, best); bc = np.maximum(bc, c)
            k = (same == 0) & (bc >= 2) & (s.mat >= 0)
            s.lv = np.where(k, best, s.lv)

    def add(s, m, d):
        nl = np.array([len(r) for r in s.ramps])[np.maximum(s.mat, 0)]
        s.lv = np.where(m & (s.mat >= 0), np.clip(s.lv + d, 0, nl - 1), s.lv)

    def paint(s, m, mat):
        """打光之前把一块换成别的料子（衣服）。"""
        s.mat[m & (s.mat >= 0)] = s.R(mat)

    def recolor(s, m, mat):
        s.mat[m & (s.mat >= 0)] = s.R(mat)
        nl = len(s.ramps[s.R(mat)])
        s.lv = np.where(m, np.clip(s.lv, 0, nl - 1), s.lv)

    def px(s, pts, mat, lv):
        """直接点格子：(x, y) 或 (x, y, 级)。只点在已经有东西的地方外面也行。"""
        for p in pts:
            x, y = int(p[0]), int(p[1])
            if 0 <= x < s.w and 0 <= y < s.h:
                s.mat[y, x] = s.R(mat); s.lv[y, x] = p[2] if len(p) > 2 else lv
                if s.z[y, x] < -1e8:
                    s.z[y, x] = 0

    def line(s, a, b, mat, lv, clip=None):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for t in np.arange(n + 1) / n:
            x, y = int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t))
            if 0 <= x < s.w and 0 <= y < s.h and (clip is None or clip[y, x]):
                s.mat[y, x] = s.R(mat); s.lv[y, x] = lv
                if s.z[y, x] < -1e8:
                    s.z[y, x] = 0

    # ------------------------------------------------------------ 毛边
    def tufts(s, tags, every=8, length=(2, 4), seed=0, fur=('fur', 'dark', 'pale')):
        """轮廓上一撮撮顺着毛往外甩的毛尖。只长在真正的外轮廓（或者比后面高出一截的边）上，
        而且毛不能逆着长：头顶、肩顶是顺的，胳膊外侧、肘、腮、肚子底下才有。要在 light() 之后调。"""
        rng = np.random.default_rng(seed)
        m = s.mask(*tags) & np.isin(s.mat, [s.R(f) for f in fur if f in s.names])
        on = s.mat >= 0
        zs = s.z.copy()
        ys, xs = np.nonzero(m & ~ndi.binary_erosion(m))
        # 一撮毛长在哪，按它在自己那个部位里的位置定（顺着走到第几段、在哪一侧），
        # 不按屏幕位置定：胳膊甩起来毛跟着胳膊走，不会一帧一个样。
        best = {}
        for x, y in zip(xs, ys):
            ox = oy = 0.
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < s.h and 0 <= xx < s.w and not on[yy, xx]:
                        ox += dx; oy += dy
            n = math.hypot(ox, oy)
            if n < 1:
                continue
            ox, oy = ox / n, oy / n
            fx, fy = s.fx[y, x], s.fy[y, x]
            if fx * ox + fy * oy < -.15:
                continue
            seg = s.ta[y, x] * 3.2
            key = (int(s.tag[y, x]), int(math.floor(seg)), s.td[y, x] > 0)
            err = abs(seg - math.floor(seg) - .5)
            if key not in best or err < best[key][0]:
                best[key] = (err, x, y, ox, oy)
        new = []
        for key, (err, x, y, ox, oy) in sorted(best.items()):
            r2 = np.random.default_rng(abs(hash((key[0], key[1], bool(key[2]), seed))) % (2 ** 31))
            if r2.uniform() < .25:
                continue
            fx, fy = s.fx[y, x], s.fy[y, x]
            rng = r2
            dx, dy = fx * .8 + ox * .6, fy * .8 + oy * .6
            dn = math.hypot(dx, dy); dx, dy = dx / dn, dy / dn
            L = int(rng.integers(length[0], length[1] + 1))
            for j in range(0, L + 1):
                wide = 1 if j > L * .55 else 2
                for wj in range(wide):
                    qx = int(round(x + dx * j + ox * .01 - fx * wj)); qy = int(round(y + dy * j - fy * wj))
                    if 0 <= qx < s.w and 0 <= qy < s.h and not on[qy, qx]:
                        new.append((qx, qy, zs[y, x] - 1, s.mat[y, x], s.tag[y, x], s.lv[y, x], fx, fy))
        for qx, qy, z, mt, tg, lv, fx, fy in new:
            if s.z[qy, qx] < z:
                s.z[qy, qx] = z; s.mat[qy, qx] = mt; s.tag[qy, qx] = tg; s.lv[qy, qx] = lv
                s.fx[qy, qx], s.fy[qy, qx] = fx, fy

    # ------------------------------------------------------------ 出图
    def rgba(s):
        out = np.zeros((s.h, s.w, 4), np.uint8)
        for i, r in enumerate(s.ramps):
            k = s.mat == i
            out[k, :3] = r[np.clip(s.lv[k], 0, len(r) - 1)]
            out[k, 3] = 255
        for m, rgb, t in s.over:
            k = m & (out[..., 3] > 0)
            out[k, :3] = (out[k, :3] * (1 - t) + np.array(rgb, float) * t).round().astype(np.uint8)
        return Image.fromarray(out)
