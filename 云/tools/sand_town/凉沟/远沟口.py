"""把远处四层的上半截减干净，给沟口用。只动从半腰往下的镜头看不见的那些行（镜头 y 837 往上才露出来的），半腰、沟底一个像素不变（只有两处例外：亮缝颜色往下多过渡 28 行；近崖两根黑树干剪短，剪口那丛叶子伸到 770 行以内，在半腰最顶上那一屏露得出来）。
留下的只有崖和亮；绿丛、小屋、豆架、黑树干都不要，藤从葡萄桥往下才慢慢多起来。亮缝往黄橙靠，当中加太阳的光晕。跑：python3 -B 远沟口.py，写 S/yuan2/0～3.npz。"""
from 件 import *; import 远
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
    d = np.hypot(X - 329, (Y - 118)); 圈 = np.floor(np.clip(1 - d / 96, 0, 1) * 5) / 5; L_ = np.where(w > 0, np.maximum(L_, .84 + .16 * 圈 * (圈 > 0) - (圈 <= 0) * 9), L_); C = np.where((w > 0) & (圈 > 0), np.minimum(C, .075 - .055 * 圈), C); C = np.where((d < 21) & (w > 0), .012, C); L_ = np.where((d < 21) & (w > 0), .995, L_)
    L_ = np.where(w > 0, np.round(L_ * 40) / 40, L_); o = lab2rgb(np.stack([L_, C * np.cos(np.radians(h2)), C * np.sin(np.radians(h2))], -1).reshape(-1, 3)).reshape(l.h, l.w, 3); m = w > 0; l.a[m, :3] = o[m]; return l
def 取2():
    R = 远.取()
    for i, l in enumerate(R): l.a = np.load(OUT2 / f'{i}.npz')['a']
    return R
if __name__ == '__main__':
    OUT2.mkdir(exist_ok=True); R = 远.取()
    for i, l in enumerate(R):
        旧 = l.a.copy(); T = 线行[l.n] - l.y0 + (28 if i == 0 else 100 if i == 3 else 0); l = 缝暖(l) if i == 0 else 减(l, 净(i), 线行[l.n]); 低 = np.nonzero((l.a != 旧).any((1, 2)))[0].max() + l.y0; assert (l.a[T:] == 旧[T:]).all(), (l.n, 低); np.savez_compressed(OUT2 / f'{i}.npz', a=l.a); print(l.n, '最低改到', 低, '改了', int((l.a != 旧).any(-1).sum()))
