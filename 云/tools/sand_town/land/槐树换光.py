"""槐树下 的 lower.png（大槐树、梯子、竹架、挂着的布）和 upper.png（吊水的架子）换成逆光。形状一个像素不动，只换颜色。
树冠分成一团一团：团里暗，顶上和朝光的边亮，最外边勾 #f2ac7a；树干暖褐。  槐树换光.py [--交]"""
import sys, math; from 新土 import *; from pathlib import Path; from PIL import Image
SC = Path('/private/tmp/claude-501/s/078176767025/scratchpad/new/槐'); A_ = Path(__file__).resolve().parents[3] / 'art/sand_town'
LV = KG.ramp([(.165, .026, 55), (.220, .034, 80), (.285, .043, 98), (.350, .051, 105), (.425, .058, 104), (.510, .064, 98), (.610, .070, 86)], 11); BK = KG.ramp([(.165, .036, 22), (.245, .048, 28), (.335, .058, 34), (.430, .063, 39), (.530, .066, 44), (.630, .068, 50)], 12); EDGE = np.array([0xf2, 0xac, 0x7a], np.uint8)
def crown(a, z):
    """z = 树冠。团的中心按树冠的形状撒，挨着的团有前有后，后头的压暗。"""
    h, w = z.shape; Y, X = np.mgrid[:h, :w].astype(float); r = np.random.default_rng(7); ys, xs = np.nonzero(z); C = []
    for i in r.permutation(len(ys)):
        x, y = xs[i], ys[i]
        if all(((x - p) / 15) ** 2 + ((y - q) / 10.5) ** 2 > 1.15 for p, q, *_ in C): C.append((x, y, r.uniform(12, 24), r.uniform(8, 14), r.uniform()))
    C.sort(key=lambda c: c[1] + 9 * c[4]); top = np.where(z.any(0), z.argmax(0), 0); bx, by = xs.mean(), ys.mean(); v = np.full(z.shape, .10); L0 = KG.rgb2lab(a[..., :3])[..., 0]; tx = np.clip((L0 - np.median(L0[z])) * 1.6, -.14, .14)
    for x, y, rx, ry, k in C:                            # 从上往下叠，下头的团挡在前面
        u = (X - x) / rx; t = (Y - y) / ry; e = np.hypot(u, t) + .22 * bn(X, Y, 6, 4, int(x * 7 + y)) + .10 * bn(X, Y, 3, 2, int(x)); q = z & (e < 1); g = np.clip(-.42 * u - .90 * t, -1, 1); ex = np.clip(1 - (y - np.interp(x, np.arange(w), top)) / 62, 0, 1)      # 越靠外、越靠上，接到的光越多
        v[q] = (.24 + .20 * ex + (.31 + .36 * ex) * np.maximum(g, 0) ** 1.1 - .20 * np.maximum(-g, 0) - .07 * (e > .86) * (t > -.1) + .05 * (k - .5))[q]
    v = v + tx * .55; B = Board(0, 0, w, h); B.idx(z, v, LV, 1); return B.a, v
def edge_(m, z, k=.0):                                  # 朝天、朝左的外边，断断续续
    P = np.pad(m, 1); up = z & ~P[:-2, 1:-1]; lf = z & ~P[1:-1, :-2]; Y, X = np.mgrid[:m.shape[0], :m.shape[1]]; n_ = bn(X, Y, 15, 9, 61) + .4 * bn(X, Y, 5, 4, 63); return (up & (n_ > .30 + k)) | (lf & (n_ > .75 + k))
def bark(a, z, foot=404):
    h, w = z.shape; Y, X = np.mgrid[:h, :w].astype(float); L = KG.rgb2lab(a[..., :3])[..., 0]; u = np.clip((L - np.percentile(L[z], 4)) / np.ptp(np.percentile(L[z], [4, 96])), 0, 1); b = np.clip((Y - foot + 46) / 46, 0, 1); lo = np.array([np.nonzero(r_)[0][0] if r_.any() else 0 for r_ in z & (X > 520)]); v = .10 + .42 * u + .10 * b - .16 * np.clip((300 - Y) / 40, 0, 1) - .10 * np.clip((X - 558) / 20, 0, 1) * (Y > 300); B = Board(0, 0, w, h); B.idx(z, v, BK, 0); return B.a
def go(n):
    a = np.array(Image.open(A_ / f'槐树下/{n}.png').convert('RGBA')); m = a[..., 3] > 127; h, w = m.shape; a[~m] = 0; a[m, 3] = 255; pad = lambda q: np.pad(q, ((22, 0), (0, 0), (0, 0))); o = backlit(pad(a), foot=401 + 22, bounce=1.1, base=.12 if n == 'lower' else .13, reach=130)[22:]; Y, X = np.mgrid[:h, :w]
    lab = KG.rgb2lab(o[..., :3]); c = np.hypot(lab[..., 1], lab[..., 2]); H = np.arctan2(lab[..., 2], lab[..., 1]); H = np.clip(H, .35, 1.12); H = .84 + (H - .84) * .5; c = c * .84; lab[..., 1], lab[..., 2] = c * np.cos(H), c * np.sin(H); o[m, :3] = KG.lab2rgb(lab)[m]
    if n == 'lower':
        T = m & (X > 428) & (X < 640) & (Y > 195); lb = KG.rgb2lab(a[..., :3]); gr = T & (np.degrees(np.arctan2(lb[..., 2], lb[..., 1])) > 74) & (Y < 300); k = sum(np.roll(np.roll(gr * 1, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)); k2 = sum(np.roll(np.roll(gr * 1, i, 0), j, 1) for i in range(-6, 7, 2) for j in range(-6, 7, 2)); gr = T & ((k >= 5) | (k2 >= 42)) & (Y < 300); tk = T & ~gr
        g, v = crown(a, gr); b = bark(a, tk); o[gr] = g[gr]; o[tk] = b[tk]; sh = tk & (np.roll(gr, 3, 0) | np.roll(gr, 6, 0) | np.roll(gr, 9, 0)); q = KG.rgb2lab(o[sh][:, :3]); q[:, 0] = np.maximum(q[:, 0] - .07, .13); o[sh, :3] = KG.lab2rgb(q)      # 枝子在树冠底下那截压暗
        e = edge_(m, gr) & (Y < 285); o[e, :3] = EDGE; e2 = edge_(m, tk, .1) & (X < 575) & ~np.roll(gr, 1, 1) & ((Y > 300) | (Y < 292)); o[e2, :3] = np.where((Y < 380)[..., None], EDGE, BK[9][None, None])[e2]
    return a, o
def rest(b, n):                                         # 陶瓦镇各块还是旧光的 lower、upper：龙窑、窑棚、烟囱、土坑的桥、瓜棚、上街的平台
    a = np.array(Image.open(A_ / f'陶瓦镇/{b}/{n}.png').convert('RGBA')); m = a[..., 3] > 127; h, w = m.shape; a[~m] = 0; a[m, 3] = 255; Y, X = np.mgrid[:h, :w]; bot = np.where(m.any(0), h - 1 - m[::-1].argmax(0), 0)
    lb = KG.rgb2lab(a[..., :3]); fire = m & (np.hypot(lb[..., 1], lb[..., 2]) > .125) & (lb[..., 0] > .50) if b == 'sand_yaopo' else m & False      # 窑眼里的火照原样
    o = backlit(np.pad(a, ((22, 0), (0, 0), (0, 0))), foot=h * 4, bounce=1., base=.125, reach=60)[22:]; lab = KG.rgb2lab(o[..., :3]); k = np.clip(1 - (bot[None] - Y) / 34, 0, 1) * m; edge = np.array([RIM, RIM2])[..., :3]; rim = m & ((o[..., :3] == edge[0]).all(-1) | (o[..., :3] == edge[1]).all(-1)); q = m & ~rim; lab[..., 0] += np.where(q, .05 * k ** 1.3, 0); c = np.hypot(lab[..., 1], lab[..., 2]); H = np.arctan2(lab[..., 2], lab[..., 1]); gr = np.arctan2(lb[..., 2], lb[..., 1]) > 1.55; H = np.clip(H, .38, np.where(gr, 1.8, 1.14)); H = np.where(gr, H, .82 + (H - .82) * .45); c = np.maximum(c * .88, .030); lab[..., 1], lab[..., 2] = np.where(q, c * np.cos(H), lab[..., 1]), np.where(q, c * np.sin(H), lab[..., 2]); o[m, :3] = KG.lab2rgb(lab)[m]; o[fire, :3] = a[fire, :3]
    if b == 'sand_yaopo':                               # 一排圆窑室：每个当一只鼓肚子打光，左上亮、右边转暗、脚下有回光；原来的泥皮纹理留着
        E = [446, 508, 568, 631, 692, 752, 811, 870, 921]; L0 = lb[..., 0]; lab = KG.rgb2lab(o[..., :3]); rim = m & ((o[..., :3] == edge[0]).all(-1) | (o[..., :3] == edge[1]).all(-1))
        for x0, x1 in zip(E, E[1:]):
            z = m & (X >= x0) & (X < x1) & (Y > 360) & ~fire & ~rim; tp = np.where(z.any(0), z.argmax(0), 0); tm = tp[x0 + 6:x1 - 6].min(); d = Y - tp[None]; bt = bot[None] - Y; u = (X + .5 - x0 - 7) / (x1 - x0 - 7) * 2 - 1; pier = X < x0 + 8      # 左边 8 像素是两室中间的垛子
            v_ = np.clip((Y - tm) / 52., 0, 1) - .35; nz = np.sqrt(np.clip(1 - .86 * u ** 2 - .62 * v_ ** 2, .02, 1)); lit = np.clip(-.50 * u - .62 * v_ + .52 * nz, 0, 1); t = .265 + .27 * lit ** .9 + .045 * np.clip(1 - bt / 14, 0, 1) - .06 * np.clip((u - .72) / .28, 0, 1); t = np.where(pier, .375 - .0011 * d - .05 * (X >= x0 + 6), t)
            mu = np.median(L0[z]); g = np.clip(L0 - (mu + .06 * np.clip(1 - d / 40, 0, 1)), -.20, .09); t = np.round((t + .62 * g) / .022) * .022; c = .062 + .012 * lit; hu = np.radians(38 + 12 * lit); lab[z] = np.stack([np.clip(t, .17, .70), c * np.cos(hu), c * np.sin(hu)], -1)[z]
            zr = rim & (X >= x0) & (X < x1) & (Y > 360); keep = np.clip(1.15 - (u + .55) / .85, 0, 1) * (1 - ((u > -.46 + .1 * ((x0 // 7) % 3)) & (u < -.30 + .1 * ((x0 // 7) % 3)))) * (bn(X, 0 * Y, 7, 9, x0) > -1.3); keep = np.where(pier, .25, np.round(keep * 4) / 4)[..., None]; tb = np.clip(.34 + .24 * np.clip(-.5 * u + .45, 0, 1), .2, .6); low = x0 < 811; seg = (bn(X, 0 * Y, 13, 9, x0 + 5) > -.1) & (u < .35); tb = tb + (.08 * seg if low else 0); keep = keep * (not low); body = np.stack([tb, .070 * np.cos(hu), .070 * np.sin(hu)], -1); o[zr, :3] = KG.lab2rgb(KG.rgb2lab(o[..., :3]) * keep + body * (1 - keep))[zr]      # 顶上的亮边：只有最上头、挨着天的两个真亮（断一处，往右没掉）；其余的只比窑身亮 .08，断成一两截，不抢窑眼的火
            for fx, fy in [(np.nonzero(q_)[1].mean(), np.nonzero(q_)[0].mean()) for q_ in [fire & (X >= x0) & (X < x1)] if q_.any()]: k_ = np.clip(1 - np.hypot(X - fx, (Y - fy) * 1.1) / 17, 0, 1) ** 1.6 * z; lab[..., 0] += .07 * k_; lab[..., 1] += .040 * k_; lab[..., 2] += .045 * k_      # 窑眼的火照在口子边上
        o[m, :3] = np.where((fire | rim)[m][:, None], o[m, :3], KG.lab2rgb(lab)[m])
    if b == 'sand_yaopo': o[568:611, 176:376] = 0; s_ = o[611:612, 176:376].copy(); s_[..., :3] = s_[..., :3] * .72; o[603:611, 176:376] = s_; R_ = np.array(Image.open(A_ / '沙漠房子/成品/窑棚顶/窑棚顶.png').convert('RGBA')); t_ = o[554:554 + R_.shape[0], 172:172 + R_.shape[1]]; t_[R_[..., 3] > 127] = R_[R_[..., 3] > 127]      # 旧瓦顶拿掉，换 沙漠房子/成品/窑棚顶（sand-houses 的图，贴在 172,554，并在这一张里）；柱子、草帘往上接到顶底下
    return a, o
REST = [('sand_zhenxi', 'upper'), ('sand_yaopo', 'lower'), ('sand_tukeng', 'lower'), ('sand_lan_dong', 'lower'), ('sand_lan_xi', 'lower')]
if __name__ == '__main__':
    J = [(go(n), f'槐树下/{n}.png', SC / f'{n}.png') for n in ('lower', 'upper')] + [(rest(b, n), f'陶瓦镇/{b}/{n}.png', SC.parent / f'瓦/{b}/{n}.png') for b, n in REST]
    for (a, o), r, d in J:
        df_ = (o[..., 3] > 0) != (a[..., 3] > 0); assert not (df_[630:].any() if 'yaopo' in r else df_.any()); d.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(o).save(d)
        if '--交' in sys.argv: Image.fromarray(o).save(A_ / '逆光' / r)
