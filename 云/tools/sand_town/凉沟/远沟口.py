"""把远处四层的上半截减干净，给沟口用。只动从半腰往下的镜头看不见的那些行（镜头 y 837 往上才露出来的），半腰、沟底一个像素不变（只有两处例外：亮缝颜色往下多过渡 28 行；近崖两根黑树干剪短，剪口那丛叶子伸到 770 行以内，在半腰最顶上那一屏露得出来）。
留下的只有崖和亮；绿丛、小屋、豆架、黑树干都不要，藤从葡萄桥往下才慢慢多起来。亮缝往黄橙靠，太阳和光道在 灌光.py。跑：python3 -B 远沟口.py，写 S/yuan2/0～3.npz。"""
from 件 import *; import 远, 灌光
线行 = {'1_亮缝': 209, '2_远崖': 293, '3_中崖': 460, '4_近崖': 670}; OUT2 = 远.OUT.parent / 'yuan2'
def 净(i):
    """同一层，只画崖，不画别的。"""
    留 = {n: getattr(远, n) for n in ('丛', '小屋', '豆架', '根', '线', '远桥')}; 旧窗 = 层.窗
    class 空:
        def __getattr__(s, n): return lambda *a, **k: None
    try:
        for n in 留: setattr(远, n, lambda *a, **k: None)
        贴_ = 层.贴; n_ = [0]
        def 贴(s, K, q):                                                                  # 第一次贴的是崖，后面都是挂上去的东西
            n_[0] += 1
            if n_[0] == 1: 贴_(s, K, q)
        层.贴 = 贴; return (远.缝, 远.二, 远.三, 远.四)[i]()
    finally:
        层.贴 = 贴_
        for n, f in 留.items(): setattr(远, n, f)
def 减(l, b, T):
    """跟净的不一样的地方，一团一团看：顶在 T 行以上的整团换成净的。"""
    from collections import deque
    d = (l.a != b.a).any(-1); t = T - l.y0; H, W_ = d.shape; seen = np.zeros(d.shape, bool); o = l.a.copy()
    for j in range(W_):
        for i in range(t):
            if not d[i, j] or seen[i, j]: continue
            Q = deque([(i, j)]); seen[i, j] = True; P_ = []
            while Q:
                a, c = Q.popleft(); P_.append((a, c))
                for u, w in ((a - 1, c), (a + 1, c), (a, c - 1), (a, c + 1)):
                    if 0 <= u < H and 0 <= w < W_ and d[u, w] and not seen[u, w]: seen[u, w] = True; Q.append((u, w))
            y, x = map(np.array, zip(*P_))
            if y.max() >= t:                                                              # 伸到下面去的整团留着；只有当中的黑树干剪短到葡萄桥底下（700 行，比半腰看得见的头一行低 30 行），剪口埋在叶子里
                if not (l.v == .70 and 480 < x.mean() + l.x0 < 1100): continue
                k = y < 700 - l.y0 + (x * 7 % 9); y, x = y[k], x[k]
            o[y, x] = b.a[y, x]
    l.a = o
    if l.v == .70:
        for x, y in ((560, 700), (1034, 700)): K, q = l.窗(x - 40, y - 26, x + 40, y + 60); Y_ = K.Ye(900 + x); [Y_.vine(x + d, y - 4 + abs(d) * .5, n, (4, 6), 1.1, 5, bud=.05) for d, n in ((0, 34), (-7, 20), (8, 26), (-13, 12), (14, 14))]; Y_.out(q, .30 + .30 * np.exp(-np.abs(K.XX - 670) / 400), sun=670 if x < 670 else 700, rim=.08, stem=(.22, .03, 110), k=.10); l.贴(K, q)
    return l
def 缝暖(l):
    T = 209 - l.y0; Y, X = np.mgrid[0:l.h, 0:l.w]; Y = Y + l.y0; X = X + l.x0; w = np.clip((209 - Y) / 90., 0, 1); w = np.where(Y < 200, np.clip(w + (noise(l.w, l.h, 34, 26, 7) - .5) * .5 * np.clip((209 - Y) / 20., 0, 1) * (w < 1), .001, 1), w); 斑 = (np.abs(X - 329) < 27) & (Y > 60) & (Y < 236) & (l.a[..., 1] > 225) & (l.a[..., 2] < 222); l.a[斑, :3] = (255, 245, 224); q = rgb2lab(l.a[..., :3].reshape(-1, 3)).reshape(l.h, l.w, 3); C = np.hypot(q[..., 1], q[..., 2]); h = np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360; h2 = h + (np.interp(q[..., 0], [.4, .7, .95], [58, 74, 92]) - h) * w; L_ = q[..., 0] + w * np.clip(.86 - q[..., 0], 0, 1) * .55
    L_ = np.where(w > 0, np.round(L_ * 40) / 40, L_); o = lab2rgb(np.stack([L_, C * np.cos(np.radians(h2)), C * np.sin(np.radians(h2))], -1).reshape(-1, 3)).reshape(l.h, l.w, 3); m = w > 0; l.a[m, :3] = o[m]; return l
def 近石(l):
    """亮缝跟前那两块近的大石头，原来是一片平的灰绿：分出朝光背光几个面，裂出石檐，顶上和檐上长一层草、垂几挂藤。"""
    for x0, x1, y0, y1, sd, 檐们 in ((326, 526, 1630, 2320, 1, ((1702, .55, 1.), (1792, 0., .62), (1884, .38, 1.), (1990, 0., .7), (2110, .3, 1.))), (636, 792, 1502, 2320, 2, ((1590, 0., .6), (1688, .42, 1.), (1800, 0., .66), (1920, .35, 1.), (2060, 0., .6)))):
        K, q = l.窗(x0, y0, x1, y1); X, Y = K.XX, K.YY; i, j = y0 - l.y0, x0 - l.x0; 原 = l.a[i:i + y1 - y0, j:j + x1 - x0].copy(); 台 = {1: ([(1200, 380), (1500, 352), (1900, 330), (2700, 330)], [(1200, 430), (1500, 470), (1900, 510), (2700, 520)]), 2: ([(1200, 720), (1500, 672), (1640, 664), (1900, 652), (2700, 640)], [(1200, 780), (1500, 776), (1640, 752), (1900, 762), (2700, 770)])}[sd]; a_, b_ = (np.interp(Y, *zip(*p)) for p in 台); t = (X - a_) / (b_ - a_); u = rgb2lab(原[..., :3].reshape(-1, 3).astype(float)).reshape(*原.shape[:2], 3); 石 = (原[..., 3] > 0) & (np.hypot(u[..., 1], u[..., 2]) < .062) & (t > -.12) & (t < 1.12)
        w = t + (K.FB(26, 60, 700 + sd) - .5) * .5 + (np.floor((Y + (K.NZ(40, 14, 703 + sd) - .5) * 20) / 37) % 3 - 1) * .035; d = np.select([w < .16, w < .40, w < .58, w < .84], [.085, .040, -.004, -.030], -.052)
        for y, p, r_ in 檐们:
            e = y + (K.NZ(24, 400, 710 + sd + y) - .5) * 17 + (t - .5) * 12; h = Y - e; z = (t > p - .1) & (t < r_ + .1); d = np.where(z & (h >= -2) & (h < 0) & (K.NZ(13, 9, y) > .32), .15 - .07 * np.clip(t, 0, 1), d); d = np.where(z & (h >= 0) & (h < 5 + 9 * K.NZ(17, 400, y + 1)), -.062, d)
        缝_ = (np.abs(((X + (K.FB(20, 40, 720 + sd) - .5) * 34) / 41.) % 1 - .5) < .022) & (K.NZ(20, 34, 721 + sd) > .52); d = np.where(缝_, -.075, d); d = np.where(石, d, 0); 顶亮 = 石 & ~shift(原[..., 3] > 0, 0, 1, True); u[..., 0] = np.clip(u[..., 0] + d, .17, 1); u[..., 2] += np.where(d > .03, .014, 0); o = lab2rgb(u.reshape(-1, 3)).reshape(*原.shape[:2], 3); 新 = 原.copy(); 新[石, :3] = o[石]; l.a[i:i + y1 - y0, j:j + x1 - x0] = 新
        sp = [(a_0, b_0, y, z_, n) for a_0, b_0, y, z_, n in (((404, 440, 1641, 5, 22), (362, 380, 1668, 4, 34), (436, 482, 1704, 6, 30), (356, 392, 1793, 5, 22), (410, 486, 1885, 7, 34)) if sd == 1 else ((708, 742, 1512, 5, 20), (670, 686, 1538, 4, 34), (664, 694, 1591, 4, 22), (710, 754, 1689, 6, 28), (656, 706, 1801, 6, 28)))]
        远.丛(l, sp, ((.25, .046, 158), (.33, .058, 149), (.43, .074, 136), (.62, .092, 116)), 3.6, 61 + sd, lambda y: 330 + .523 * 640, .08, 5)
    return l
def 取2():
    R = 远.取()
    for i, l in enumerate(R): l.a = np.load(OUT2 / f'{i}.npz')['a']
    return R
if __name__ == '__main__':
    OUT2.mkdir(exist_ok=True); R = 远.取()
    for i, l in enumerate(R):
        旧 = l.a.copy(); T = 线行[l.n] - l.y0 + {0: 720 - 209, 1: 400 - 293, 3: 100}.get(i, 0); l = 灌光.缝(缝暖(l)) if i == 0 else 减(l, 净(i), 线行[l.n]); l = 灌光.崖上(l) if i == 1 else l; 低 = np.nonzero((l.a != 旧).any((1, 2)))[0].max() + l.y0; assert (l.a[T:] == 旧[T:]).all(), (l.n, 低); l = 近石(l) if i == 3 else l; np.savez_compressed(OUT2 / f'{i}.npz', a=l.a); print(l.n, '最低改到', 低, '改了', int((l.a != 旧).any(-1).sum()))
