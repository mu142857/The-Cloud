"""街上的皮子、素布棚、头顶篷、伞：只重画里头的明暗。外形一格不动，所以会晃的零件（tools/swing.py 照外形拆）数都不变。
源图只读，出到 art/sand_town/集市街上/街上的棚子/（整张）和 拆好/（零件图，看样用）。各布的明暗平均和原来一样，光从左上来。"""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(H.parent / '凉沟'), str(H.parents[3] / 'cloud_steam/tools')]
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as 糊, gaussian_filter1d as 糊1, distance_transform_edt as 离, label; from 铺 import rgb2lab, lab2rgb
S = H.parents[2] / 'art/sand_town'; 源 = S / '沙漠房子/成品/集市'; 出 = S / '集市街上/街上的棚子'; (出 / '拆好').mkdir(parents=True, exist_ok=True); (出 / '伞摊_拆开').mkdir(exist_ok=True)
读 = lambda p: np.array(Image.open(p).convert('RGBA'))


def 上色(a, m, d, 档=.021, 留=.35, 准=None, 移=(-.10, .10)):
    """m 里头：原来颜色的平均 + 起伏 d。亮的偏黄、暗的偏红（这条街的老规矩），收成一档一档的。留 = 原来大块的亮暗留几成"""
    全 = m; m = m if 准 is None else m & ~准; lab = np.asarray(rgb2lab(a[..., :3])).reshape(*m.shape, 3); L0 = lab[..., 0]; w = 糊(m * 1., 9) + 1e-6; 低 = 糊(np.where(m, L0, 0), 9) / w; 均 = L0[m].mean(); d = d - d[m].mean(); L = 均 + 留 * (低 - 均) + d; L += 均 - L[m].mean()
    L = np.round(L / 档) * 档; ab = np.median(lab[m][:, 1:], 0); 差 = (L - 均)[..., None]; AB = ab + 差 * np.array(移)
    if 准 is not None: AB = np.where(准[..., None], lab[..., 1:], AB); L = np.where(准, L0 + np.round(d * .6 / 档) * 档, L)          # 补丁自己的颜色
    m = 全; b = a.copy(); b[m, :3] = np.asarray(lab2rgb(np.dstack([L, AB])[m][None])).reshape(-1, 3); return b


def 上下(m):
    """每一列的顶和底（顺一顺，褶不跟着锯齿跳）"""
    x = np.flatnonzero(m.any(0)); t = m.argmax(0).astype(float); b = m.shape[0] - 1. - m[::-1].argmax(0); q = np.arange(m.shape[1]); t, b = np.interp(q, x, t[x]), np.interp(q, x, b[x]); return t, b, 糊1(t, 2), 糊1(b, 2)


def 褶线(p, 宽, 深): return 深 * (np.exp(-((p + .75 * 宽) / 宽) ** 2) * .75 - np.exp(-((p - .35 * 宽) / 宽) ** 2))          # 一道褶：上沿一线亮，底下一道暗


def 棚布(m, 柱, 种, 强=1., 顶影=2):
    """钉在横杆上的布：柱子那儿绷紧，褶从那儿散下去；两根柱子当中兜下去，肚子上头接光、底下背光；左上那面透光；底边有布边的厚度"""
    r = np.random.default_rng(种); Y, X = np.mgrid[:m.shape[0], :m.shape[1]].astype(float); t0, b0, t, b = 上下(m); v = ((Y - t) / np.maximum(b - t, 3)).clip(0, 1); d = np.zeros(m.shape)
    for i, (l, q) in enumerate(zip(柱, 柱[1:])):
        w = q - l; s = (X - l) / w; 里 = (X >= l) & (X < q); 肚 = np.sin(np.pi * s.clip(0, 1)); z = np.zeros(m.shape); 偏 = r.uniform(-.12, .12); 鼓 = np.sin(np.pi * (s + 偏 * s * (1 - s) * 4).clip(0, 1)) ** 1.4
        z += 鼓 * (.026 * np.cos((v - .22) * 3.1)) - .012 * (1 - 肚)
        for k, vk in enumerate((r.uniform(.40, .5), r.uniform(.68, .78))):
            c, 长 = r.uniform(.38, .62), r.uniform(.24, .40); z += 褶线(v - vk - .10 * ((s - c) / .5) ** 2 * -1, .085, .034) * np.clip(1.25 - ((s - c) / 长) ** 2, 0, 1)
        for 边, 向 in ((l, 1), (q, -1)):
            dx = (X - 边) * 向 + .6; dy = Y - t + .6; R = np.hypot(dx, dy); φ = np.degrees(np.arctan2(dy, dx)); 角 = np.cumsum(np.r_[r.uniform(9, 17), r.uniform(13, 26, 3)])
            for a_ in 角: z += 褶线((φ - a_ - 4 * np.sin(R / 7)) * np.radians(1) * R / 1.5, .8, .042 * r.uniform(.6, 1.1)) * np.exp(-(R / (r.uniform(.24, .46) * max(w, 1.3 * (b - t)[int(l):int(q) + 1].max()) + 4)) ** 2) * (R > 2.5)
            z += .018 * np.exp(-(R / 7) ** 2)
        亮心, 亮宽 = r.uniform(.24, .42), r.uniform(.16, .26); 片 = ((s - 亮心 + .10 * v) / 亮宽) ** 2 + ((v - .40) / .42) ** 2 + .16 * np.sin(X / 3.1 + 种) * np.sin(Y / 2.3 + i); z += np.select([片 < .55, 片 < 1.05], [.030, .015], 0)
        d = np.where(里, z, d)
    上缘 = Y - t0; 下缘 = b0 - Y; 皱 = np.sin(X / 4.3 + 种) + np.sin(X / 9.1 + 2 * 种)
    d *= 强; d = np.where(上缘 < 顶影 + (皱 > .7), d - .040, d); d = np.where(下缘 < 1, d - .058, np.where(下缘 < 2, d + .030, np.where((下缘 < 3) & (皱 > -1.1), d - .020, d))); return d


def 天篷(m, 种, 强=1.):
    """两头拴着、横过街顶的大布：褶从两头收着的地方散开，到当中松开、兜着；太阳在后头，当中薄的地方透亮，肚子底下叠着的暗"""
    r = np.random.default_rng(种); Y, X = np.mgrid[:m.shape[0], :m.shape[1]].astype(float); t0, b0, t, b = 上下(m); h = np.maximum(b - t, 2); v = ((Y - t) / h).clip(0, 1); x = np.flatnonzero(m.any(0)); l, w = x[0], x[-1] - x[0] + 1; s = (X - l) / w
    d = .024 * np.cos((v - .30) * 3.0) * np.sin(np.pi * s.clip(0, 1)); 片 = ((s - .40 + .12 * v) / .25) ** 2 + ((v - .42) / .36) ** 2 + .14 * np.sin(X / 6 + 种) * np.sin(Y / 3.1); d += np.select([片 < .5, 片 < 1.05], [.028, .014], 0)
    for k in range(7):          # 从两头出来的长褶，有长有短，到当中散掉
        头 = k % 2; q = 1 - s if 头 else s; vk = r.uniform(.12, .9); 弯 = vk + (r.uniform(-.16, .16)) * q + .025 * np.sin(q * 9 + k); 到 = r.uniform(.28, .62); d += 褶线((v - 弯) * h / 1.7, 1., .036 * r.uniform(.7, 1.15)) * np.clip((到 - q) / .16, 0, 1) * (h > 6)
    for vk, c, 长 in ((r.uniform(.48, .56), r.uniform(.42, .5), .22), (r.uniform(.74, .82), r.uniform(.5, .6), .28)): d += 褶线((v - vk + .08 * ((s - c) / .3) ** 2) * h / 2.1, 1., .034) * np.clip(1.2 - ((s - c) / 长) ** 2, 0, 1)
    d *= 强; 上缘, 下缘 = Y - t0, b0 - Y; return np.where(下缘 < 1, d - .050, np.where(下缘 < 2, d + .022, np.where(上缘 < 1, d + .030, np.where(上缘 < 2, d - .014, d))))


def 皮(m, 种):
    """挂着的一张皮：两只角挂着，扯紧的褶往当中走；脊背一道厚，左亮右暗；边上往里卷；下摆坠着，腿那两只角往下拽"""
    r = np.random.default_rng(种); Y, X = np.mgrid[:m.shape[0], :m.shape[1]].astype(float); y = np.flatnonzero(m.any(1)); l = np.array([np.flatnonzero(m[k])[0] for k in y], float); q = np.array([np.flatnonzero(m[k])[-1] for k in y], float); 全 = np.arange(m.shape[0]); 尖 = (l[-1] + q[-1]) / 2
    f = np.interp(全, y, (y - y[0]) / (y[-1] - y[0])); 中 = 糊1(np.interp(全, y, (l + q) / 2), 4); 中 = 中 * (1 - f ** 2) + 尖 * f ** 2 + 1.1 * np.sin(全 / 5.5 + 种); 半 = 糊1(np.interp(全, y, (q - l + 1) / 2), 1.5); u = (X - 中[:, None]) / np.maximum(半[:, None], 2); F = f[:, None]; e = X - 中[:, None]
    d = np.where(u < 0, .016, -.020) * np.clip(np.abs(u) * 1.6, 0, 1); 厚 = 1.1 + 1.3 * np.sin(np.pi * F.clip(0, 1)); 脊 = np.clip((F - .06) * 9, 0, 1); d += 脊 * np.where((e > -厚) & (e <= 0), .050, np.where((e > 0) & (e <= 厚), -.046, np.where((e > 厚) & (e <= 厚 + 1), -.018, 0)))
    for 边, 向 in ((l[1], 1), (q[1], -1)):          # 挂着的两只角
        dx = (X - 边) * 向 + 1.2; dy = Y - y[0] + 1; R = np.hypot(dx, dy); φ = np.degrees(np.arctan2(dy, dx))
        for a_ in (r.uniform(24, 34), r.uniform(46, 58), r.uniform(68, 80)): d += 褶线((φ - a_) * np.radians(1) * R / 1.3, 1., .050 * r.uniform(.7, 1.1)) * np.exp(-(R / (r.uniform(.26, .5) * len(y) + 3)) ** 2) * (R > 2)
        d += .030 * np.exp(-(R / 3.5) ** 2)
    腿 = y[0] + .72 * len(y)          # 下摆往下坠：从脊背斜着拖到两只腿角上
    for 向 in (-1, 1): p = Y - 腿 - 向 * e * r.uniform(.35, .6) + 2; d += 褶线(p / 1.7, 1., .040) * np.clip(np.abs(u) * 2.2, 0, 1) * (e * 向 > 1)
    d -= .022 * np.clip((F - .55) * 2.2, 0, 1); g = 离(np.pad(m, 1))[1:-1, 1:-1]; 卷 = np.sin(Y / 4.7 + 种 + (u > 0) * 2.1) + .5 * np.sin(Y / 2.3 + 种) > -.75; 左 = u < 0
    d = np.where((g <= 1) & (F > .04), np.where(卷, np.where(左, .052, .026), d - .012), np.where((g <= 2.3) & 卷 & (F > .06), d * .4 - .040, d)); 底 = ~np.roll(m, -1, 0) & m & (F > .5); 影 = Y - m.argmax(0) < 2 + (np.sin(X / 3.) > .2); d = np.where(影 & (F < .2), d - .040, d); return np.where(底, -.050, d)          # 影 = 顶上那条布压下来的


def 侧伞(a, m, 心, 顶, 骨):
    """侧面看的伞：骨子撑起来，布在两根骨子当中凹下去，一折一折；底边往上弯，露出里头暗的"""
    Y, X = np.mgrid[:m.shape[0], :m.shape[1]].astype(float); y = np.flatnonzero(m.any(1)); 底 = y[-1]; 半 = np.interp(np.arange(m.shape[0]), y, 糊1(np.array([max(np.flatnonzero(m[k])[-1] - 心, 心 - np.flatnonzero(m[k])[0]) + .5 for k in y]), 1)); u = (X - 心) / 半[:, None]; k = (np.searchsorted(骨, u.clip(-1, .999), side='right') - 1).clip(0, len(骨) - 2); f = ((u - 骨[k]) / (骨[k + 1] - 骨[k])).clip(0, 1); F = (Y - 顶) / (底 - 顶); 当 = (骨[k] + 骨[k + 1]) / 2
    大 = 半.max() > 20; d = -.034 * 当 + np.select([f < .30, f < .62], [-.034, -.004], .032) * np.clip(F * 1.6, .35, 1) + np.where((F > .45) & (F < .85) & (f > .35) & (当 < .1), .016, 0); 隔 = np.min([np.abs(u - q) * 半[:, None] for q in 骨[1:-1]], 0); d = np.where((隔 < .62) & (F > .1), -.066, d)
    弯 = b0 = m.shape[0] - 1. - m[::-1].argmax(0); 高 = (3.4 if 大 else 1.7) * np.sin(np.pi * f); 里 = (b0 - Y < 高) & (F > .5); 沿 = (b0 - Y >= 高) & (b0 - Y < 高 + 1) & (F > .5); return np.where(里, -.125, np.where(沿, .040, np.where(Y - m.argmax(0) < 1, d + .034, d)))


def 晃(n, 整, 拆=None):
    import swing; 旧 = swing.SPLIT.copy()
    if 拆: swing.SPLIT[n] = 拆
    left, out = swing.strips(n, Image.fromarray(整)); 原左, 原 = None, None; swing.SPLIT.update(旧); _, 原 = swing.strips(n, Image.open(底图(n))); assert [q[1:] for q in out] == [q[1:] for q in 原], n; out[0][0].save(出 / f'拆好/{n}_动.png')
    if left is not None: q = Image.open(S.parents[2] / f'cloud_steam/art/jing/新/集/{n}.png').convert('RGBA'); g = left.crop(left.getbbox()) if left.size != q.size else left; assert g.size == q.size, (n, g.size, q.size); g.save(出 / f'拆好/{n}.png')
底图 = lambda n: S / '踩上去会动/集市/抠好的/皮货棚.png' if n == '皮货棚' else 源 / f'{n}.png'
def 交(n, a, 原, 拆=None): assert (a[..., 3] == 原[..., 3]).all(), n; Image.fromarray(a).save(出 / f'{n}.png'); 晃(n, a, 拆)


def 只要(a, 框, 色=None, 差=40):
    m = np.zeros(a.shape[:2], bool); l, t, r, b = 框; m[t:b, l:r] = a[t:b, l:r, 3] > 0
    if 色: m &= np.abs(a[..., :3].astype(int) - 色).sum(-1) < 差
    return m
if __name__ == '__main__':
    n = '皮货棚'; o = 读(底图(n)); a = o.copy(); 皮色 = (o[..., 0] < 134) & (o[..., 3] > 0)
    import swing
    for i, (_, 框, _, _) in enumerate(swing.HANG[n][1]):
        m = np.zeros(o.shape[:2], bool)
        for l, t, r, b in zip(*[iter(框)] * 4): m[t:b, l:r] = o[t:b, l:r, 3] > 0
        for k in range(i): m &= ~已[k]
        已 = [m] if i == 0 else 已 + [m]; m2 = m & 皮色; a = 上色(a, m2, 皮(m2, 3 + i * 4), .024, .3, 移=(-.03, .10))
    顶 = (o[..., 3] > 0) & (o[..., 0].astype(int) - o[..., 2] > 48) & (o[..., 0] >= 134) & (np.arange(o.shape[0])[:, None] < 22) & ~np.any(已, 0); 顶 = label(顶)[0] == np.bincount(label(顶)[0].ravel())[1:].argmax() + 1; 列 = np.where(顶.any(0), 顶.argmax(0), 99).astype(float); 平 = np.array([np.median(列[max(q - 9, 0):q + 10]) for q in range(len(列))]); 顶 &= np.arange(o.shape[0])[:, None] >= 平 - 1; a = 上色(a, 顶, 棚布(顶, [1, 7, 73, 132, 139], 5, .8, 1), .021, .3); 交(n, a, o)
    原 = 读(源 / '皮货棚.png'); 换 = (a != o).any(-1) & (原 == o).all(-1); 原[换] = a[换]; Image.fromarray(原).save(出 / '皮货棚_没拆横杆.png')          # 给 踩上去会动/拆集市.py 当源图
    for n, 柱, 种 in (('摊_陶碗_布', [0, 50, 110, 153], 2), ('摊_桥头早饭_布', [0, 51, 104, 139], 6), ('摊_烤饼_布', [0, 44, 93], 9), ('摊_干果_布', [0, 94], 12)):
        o = 读(源 / f'{n}.png'); m = o[..., 3] > 0; 准 = None
        if n == '摊_陶碗_布': 准 = m & (o[..., 0] > 215)
        if n == '摊_干果_布': m = m & (np.arange(m.shape[1]) < 94)
        交(n, 上色(o, m, 棚布(m, 柱, 种, 1.25), 准=准), o)
    n = '摊_花布'; o = 读(源 / f'{n}.png'); m = 只要(o, (0, 0, 129, 24)); 交(n, 上色(o, m, 棚布(m, [0, 63, 129], 15, 1.15)), o)
    for n, 种 in (('头顶篷_糖铺', 4), ('头顶篷_布庄', 8), ('头顶篷_菜铺', 13), ('大篷', 21)):
        o = 读(源 / f'{n}.png'); a = o
        for i, (_, 框, _, _) in enumerate(swing.HANG[n][1]):
            m = 只要(o, [max(v, 0) for v in 框] if n != '大篷' else (0, 0, 181, 167)) & (o[..., 0] > 178); k = label(m)[0]; m = k == np.bincount(k.ravel())[1:].argmax() + 1; a = 上色(a, m, 天篷(m, 种 + 3 * i, .8 if n != '大篷' else 1.), .019, .4, 移=(-.10, -.02))
        交(n, a, o)
    n = '摊_伞_小'; 拆 = 源 / '伞摊_拆开'; 图 = {q: 读(拆 / f'{q}.png') for q in ('大', '收伞一', '收伞二', '粉伞', '米伞')}
    for q in ('大', '粉伞', '米伞'):
        o = 图[q]; lab = np.asarray(rgb2lab(o[..., :3])).reshape(*o.shape[:2], 3); m = (o[..., 3] > 0) & (lab[..., 0] > (.43 if q == '米伞' else .5)); k = label(m)[0]; m = k == np.bincount(k.ravel())[1:].argmax() + 1; ys, xs = np.nonzero(m); 宽行 = m.sum(1); 顶 = next(y for y in range(len(宽行)) if 宽行[y] > 5); m[:顶] = False
        ys, xs = np.nonzero(m); 图[q] = 上色(o, m, 侧伞(o, m, (xs.min() + xs.max()) / 2, 顶, np.array([-1, -.6, -.2, .2, .6, 1.]) if q == '大' else np.array([-1, -.5, 0, .5, 1.])), .024, .1); print(q, xs.min(), xs.max(), 顶, ys.max())
    for q, g in 图.items(): Image.fromarray(g).save(出 / f'伞摊_拆开/{q}.png')
    o = 读(源 / f'{n}.png'); a = o.copy(); 原图 = {q: 读(拆 / f'{q}.png') for q in 图}; 定 = np.zeros(o.shape[:2], bool)
    for q in 图: k = (原图[q][..., 3] > 0) & (原图[q] == o).all(-1); a[k] = 图[q][k]; 定 |= k
    for q in ('大', '米伞', '粉伞', '收伞一', '收伞二'): k = (o[..., 3] > 0) & ~定 & (图[q][..., 3] > 0); a[k] = 图[q][k]
    交(n, a, o, 出 / '伞摊_拆开')
    n = '摊_伞_大'; o = 读(源 / f'{n}.png'); lab = np.asarray(rgb2lab(o[..., :3])).reshape(*o.shape[:2], 3); Y, X = np.mgrid[:o.shape[0], :o.shape[1]].astype(float); cy, cx = 39.4, 23.; R = np.hypot(X - cx, Y - cy); m = (o[..., 3] > 0) & (lab[..., 0] > .5) & (Y > 14) & (R < 26); θ = np.degrees(np.arctan2(Y - cy, X - cx)); f = np.mod(θ + 101.5, 45) / 45; ρ = R / 23.5; 朝 = -np.cos(np.radians(θ + 45))
    d = np.select([f < .34, f < .66], [.024, -.004], -.030) * np.clip(ρ * 1.5, .2, 1) - .150 * np.clip(1 - ρ * 1.45, 0, 1) + np.where(ρ > .72 - .10 * np.sin(np.pi * f), .026, 0) + .016 * np.cos(np.radians(θ + 135)); d = np.where(np.abs(ρ - .50 + .07 * np.sin(np.pi * f)) < .025, d - .03, d)
    L = lab[..., 0]; 新 = L.copy(); 片号 = np.floor(np.mod(θ + 101.5, 360) / 45).astype(int); 低 = 糊(np.where(m, L, 0), 2.2) / (糊(m * 1., 2.2) + 1e-6); 骨 = m & (L < 低 - .055) & (L < .56); 布 = m & ~骨
    for k in range(8): q = 布 & (片号 == k); 新[q] = np.median(L[q]) + .45 * (L[q] - np.median(L[q])) + d[q]
    新[布] += L[布].mean() - 新[布].mean(); 新 = np.where(布, np.round(新 / .024) * .024, L); 暗 = np.clip(L - 新, 0, .2)[..., None] * (布 & (lab[..., 2] > .085))[..., None]; lab[..., 1:] += 暗 * np.array([.13, -.10]); a = o.copy(); a[m, :3] = np.asarray(lab2rgb(np.dstack([新, lab[..., 1:]])[m][None])).reshape(-1, 3); 交(n, a, o)
