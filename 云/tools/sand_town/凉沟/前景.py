"""前景两档：远一档 1.25，近一档 1.6，竖速都是 1。先从走线算出哪里不许放，再照着摆。跑：python3 -B 前景.py 可放"""
from 件 import *
Dj = json.load(open(ROOT / 'docs/砂岩星球/凉沟.json')); FOOT = 203
镜x = lambda X: np.clip(X - 240, 1000, 2280); 镜y = lambda Y: np.clip(Y - FOOT, 0, 2883)
def 前x(X, v): c = 镜x(X); return X - c + v * (c - 1000)                                 # 人站在 X 时，前景的哪一列正好压着他
def 禁(v, y0, y1, 层_=None):
    """返回 (严, 走)：严=门、梯子两头、东西、落脚的边；走=人身子经过的地方，只许窄的东西划过。"""
    w = int(480 + v * 1280); A, B = np.zeros((y1 - y0, w), bool), np.zeros((y1 - y0, w), bool); nd = Dj['nodes']; 
    def box_(M, X, Y, hw, up, dn=2):
        if 层_ is not None and 不放(层_, 镜y(Y), 镜x(X)): return                               # 人在这儿的时候这一组不在画面里
        f = 前x(X, v); M[max(int(Y - up - y0), 0):max(int(Y + dn - y0), 0), max(int(f - hw), 0):max(int(f + hw), 0)] = True
    for p in Dj['paths']:
        P_ = p.get('pts') or [nd[p['a']], nd[p['b']]]
        for (xa, ya), (xb, yb) in zip(P_, P_[1:]):
            n = int(max(abs(xb - xa), abs(yb - ya)) / 6) + 1
            for t in np.linspace(0, 1, n + 1): box_(B, xa + (xb - xa) * t, ya + (yb - ya) * t, 18, 52)
        if p['kind'] in ('ladder', 'lift'): [box_(A, x, y, 22, 54) for x, y in (P_[0], P_[-1])]
    for r in Dj['rooms']:
        if 'door' in r: box_(A, r['door']['center'], r['floor'], 24, 60)
    for q in Dj['props']:
        if q['at'] == 'street': box_(A, q['x'], q['foot'], q['w'] / 2 + 6, q['h'] + 4)
    for q in Dj['people']:
        if 'x' in q and 'foot' in q: box_(A, q['x'], q['foot'], 18, 54)
    for n in Dj['open_ends']: box_(A, *nd[n][:2], 18, 54)
    return A, B
褐 = {1.25: [lch(*c) for c in ((.19, .026, 62), (.235, .032, 64), (.285, .039, 66), (.34, .046, 69), (.40, .054, 73), (.68, .080, 92))], 1.6: [lch(*c) for c in ((.15, .020, 58), (.18, .025, 60), (.215, .030, 62), (.255, .036, 65), (.30, .042, 68), (.56, .068, 88))]}      # 明暗照 7.5 节；色相从酒红挪到湿树皮，酒红在绿沟里像血管
绿 = {1.25: ((.19, .030, 116), (.23, .036, 116), (.27, .042, 115), (.31, .048, 114), (.355, .054, 112), (.40, .060, 110), (.46, .066, 108), (.56, .076, 106), (.70, .084, 104)), 1.6: ((.155, .024, 114), (.185, .029, 114), (.22, .035, 113), (.255, .041, 112), (.295, .046, 111), (.335, .051, 110), (.38, .056, 108), (.46, .064, 104), (.60, .074, 102))}
def _叶画(L, x0, y0, x1, y1, sd): K, q = 窗画(L, x0, y0, x1, y1); K.GR = np.array([ramp(绿[L.v], 10)] * 4); Y_ = K.Ye(sd); Y_.famat = lambda x, y: 0; return K, q, Y_
def 齿边(形, z, r):
    """叶边加锯齿：放大到几十像素的叶子，一条边就是一根直线，碰巧竖着就像刀切的。从叶谷往裂片的尖上走，走一段退一小步，最后一齿就是叶尖。形 是单位坐标，z 是半张叶子多长（像素）"""
    远 = [np.hypot(u, v) for u, v in 形]; N = len(形); 尖 = [远[k] >= 远[k - 1] and 远[k] >= 远[(k + 1) % N] and 远[k] > .5 for k in range(N)]
    形 = [(u * (1 + r.uniform(.8, 2.0) / z / 远[k]), v * (1 + r.uniform(.8, 2.0) / z / 远[k])) if 尖[k] else (u, v) for k, (u, v) in enumerate(形)]; 出 = []
    for k, ((a, b), (c, d)) in enumerate(zip(形, 形[1:] + 形[:1])):
        长 = np.hypot(c - a, d - b) * z; 出.append((a, b)); n = int(round((长 - 3.5) / 10.))
        if n < 1: continue
        nx, ny = (d - b) * z / 长, -(c - a) * z / 长
        if nx * (a + c) + ny * (b + d - .3) < 0: nx, ny = -nx, -ny                          # 朝外
        顺 = 远[(k + 1) % N] >= 远[k]; 齿 = []; 位 = (np.arange(n) + .5 + r.uniform(-.22, .22, n)) / n * .8 + .02
        for t in 位: 高_, 低 = r.uniform(.5, 1.5), r.uniform(1.2, 2.8); 齿 += [(t, 高_), (t + 2.4 / 长, -低)]
        if not 顺: 齿 = [(1 - t, h) for t, h in 齿[::-1]]
        出 += [(a + (c - a) * t + nx * h / z, b + (d - b) * t + ny * h / z) for t, h in 齿]
    return 出
def 大叶(L, ls, sd=1, sun=1, dl=0., 齿=False):
    """ls=[(x,y,半张多长,歪)…]，后头的压着前头的。每片从叶柄散开五条脉，叶子当中一折，一半亮一半暗。"""
    m = max(z for _, _, z, _ in ls) * 1.4 + 8; K, q, Y_ = _叶画(L, min(l[0] for l in ls) - m, min(l[1] for l in ls) - m, max(l[0] for l in ls) + m, max(l[1] for l in ls) + m, sd); r = Y_.r
    for i, (x, y, z, a) in enumerate(ls):
        c, s_ = np.cos(a), np.sin(a); Y_.stem |= K.line([(x, y - .1 * z), (x - s_ * z * .5 + 3, y - c * z * .55), (x - s_ * z * .9 + 8, y - c * z * 1.1)], 2)
        jag = [(u * (1 + .10 * (-1)**k * (k % 3 > 0)), v * (1 + .06 * (-1)**k)) for k, (u, v) in enumerate(GRAPE)]; jag = 齿边(jag, z, np.random.RandomState(sd * 100 + i)) if 齿 else jag; Y_.leaf(x, y, z, a, 0, jag, r.uniform(-.05, .06))
    for _ in range(4 * bool(齿)):                                                            # 齿尖上一格宽的细刺剪掉
        m = Y_.n > 0; 刺 = m & (sum(shift(m, i, j, False).astype(int) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) < 2); Y_.n[刺] = 0; Y_.id[刺] = 0
    d = Y_.id; T = np.interp(Y_.n, [0, 1, 2, 3, 5], [1, .86, .68, .54, .42]); V = (.52 + dl) * T + Y_.j * 1.5 + (K.NZ(14, 9, sd) - .5) * .14; m = Y_.n > 0; V -= np.where(m & (shift(d, 0, 2, 0) > d), .10, 0); e = m & (~shift(m, -sun, 0, False) | ~shift(m, 0, 1, False) | ((shift(d, 0, 1, 0) < d) & (d > 0))) & (K.NZ(12, 12, sd + 1) > .46)
    st = Y_.stem & ~m; q.put(st, K.GR[0][1]); i = np.clip((np.clip(V, .02, .74) * 10).astype(int), 0, 7); q.put(m, K.GR[0][i]); q.put(e, K.GR[0][8 if L.v < 1.5 else 8]); L.贴(K, q)
def 前藤(L, vs, sd=1, z=(12, 17), sun=1, 粗=2.6, 疏=.0, 空=()):
    """vs=[(x,y,长)…]：靠近镜头的藤，藤身有粗细，叶子大、看得清边。空=[(y0,y1)…]：这几段正好从人前头过，只留藤身，不长叶子。"""
    for i, (x, y, n) in enumerate(vs):
        r = np.random.RandomState(sd * 13 + i); ph = r.uniform(0, 6); f = lambda t: (x + 7 * np.sin(ph + t / 46.) * min(1, t / 50), y + t); 根(L, [(*f(t), 1 - .75 * t / n) for t in np.linspace(0, n, max(4, int(n / 26)))], 粗, sd + i * 5, 褐[L.v], sun); K, q, Y_ = _叶画(L, x - 50, y - 24, x + 50, y + n + 40, sd + i); t, s = 6., 1; dn = line1(int(n) + 4, 34, sd * 7 + i); dn = (dn - dn.min()) / (np.ptp(dn) + 1e-6)
        while t < n:
            u = t / n; g = dn[int(t)]; zz = r.uniform(*z) * (1 - .40 * u**1.6) * np.interp(g, [.25, .7], [.55, 1.18]); s = s if r.rand() < .3 else -s      # 一簇密、一段秃，簇里的叶子大，边上的小
            if any(a - zz < y + t < b + zz * .8 for a, b in 空): t += 3; continue
            if g > .40 + 疏 or r.rand() < .12:
                for _ in range(1 + (g > .56 + 疏) + (g > .70 + 疏)): px, py = f(t + r.uniform(-4, 4)); Y_.leaf(px + s * zz * r.uniform(.3, 1.05), py + zz * r.uniform(-.1, .4), zz * r.uniform(.7, 1.1), -s * r.uniform(.1, 1.1), 0, GRAPE if r.rand() < .55 else IVY, r.uniform(-.05, .06)); s = -s
            t += zz * r.uniform(.55, 1.15)
        Y_.leaf(*f(n), z[0] * .6, r.uniform(-.3, .3), 0, IVY, .05); m = Y_.n > 0; d = Y_.id; V = .56 * np.interp(Y_.n, [0, 1, 2, 3, 5], [1, .88, .68, .52, .40]) + Y_.j * 1.4; V -= np.where(m & (shift(d, 0, 1, 0) > d), .10, 0); e = m & (~shift(m, -sun, 0, False) | ~shift(m, 0, 1, False)) & (K.NZ(9, 9, sd) > .48); q.put(m, K.GR[0][np.clip((np.clip(V, .02, .74) * 10).astype(int), 0, 7)]); q.put(e, K.GR[0][8]); L.贴(K, q)
def 前根(L, pts, w, sd, sun=1, n=4, 苔=.62):
    粗根(L, pts, w, sd, 褐[L.v], sun, n); xs, ys = [p[0] for p in pts], [p[1] for p in pts]; K, q = 窗画(L, min(xs) - w * 2, min(ys), max(xs) + w * 2, max(ys) + 1); m = q.M(); g = K.FB(20, 46, sd + 3) > 苔 - .06; c = np.median(q.a[m][:, :3], 0) if m.any() else 0; lum_ = lum(q.a[..., :3]); lv = np.clip(np.searchsorted(np.sort(np.array([lum(np.array(褐[L.v][k], np.uint8)[None, None])[0, 0] for k in range(6)])), lum_ - .5), 0, 5)
    q.put(m & g & (K.NZ(5, 5, sd + 4) > .28), np.array([lch(*绿[L.v][k]) for k in (1, 2, 4, 5, 6, 8)])[lv]); L.贴(K, q)      # 一块一块的青苔
def 前绳(L, a, b, sag, w=5, sd=1, sun=1, 结=(), 吊=()):
    """绳桥靠镜头这边的绳：三股拧成的，一段一段的斜纹；结=在几成处打个结，吊=在几成处垂一截绳头。"""
    p = 弧(a, b, sag, 60); xs, ys = zip(*p); K, q = 窗画(L, min(xs) - 14, min(ys) - 14, max(xs) + 14, max(ys) + 60); F = np.interp(K.XX, xs, ys); sl = np.gradient(np.array(ys), np.array(xs)); c = 1 / np.hypot(1, np.interp(K.XX, xs, sl)); u = (K.YY - F) * c / (w / 2); g = (line1(K.CW, 30, sd)[None] - .5) * .2; m = (np.abs(u) < 1 + g) & (K.XX >= a[0]) & (K.XX <= b[0]); P_ = 褐[L.v]; t = (K.XX / c + K.YY * .0 + u * w * .55) % (w * 1.25) / (w * 1.25); v = .62 - .30 * np.abs(t - .42) * 2 - .26 * np.clip(u, -1, 1) - .08; q.idx(m, clean(tone(np.clip(v, 0, .999), 5), 1, m), P_[:5]); q.put(m & (t < .13), P_[0]); q.put(m & (u < -.62) & (t > .28) & (t < .78), P_[5])
    for k in 结: x, y = p[int(k * 59)]; d = ((K.XX - x) / (w * 1.0))**2 + ((K.YY - y) / (w * .95))**2 < 1; vv = .5 - (K.YY - y) / w * .3 + .16 * np.sin((K.XX - x) * 1.1 + (K.YY - y) * .7); q.idx(d, clean(tone(np.clip(vv, 0, .999), 5), 1, d), P_[:5]); q.put(d & ~shift(d, 0, 1, False), P_[5])
    for k, n in 吊: x, y = p[int(k * 59)]; [q.put(K.line([(x + o, y), (x + o + s, y + n * .6), (x + o + s * 1.6, y + n * f)], 2 if w > 4 else 1), P_[c_]) for o, s, f, c_ in ((-1, -2, .9, 1), (1, 2, 1., 2))]
    L.贴(K, q)
def 前罐(L, x, y, w, h, sd=1, sun=1, 梁=True):
    """一口大陶缸，从画面底下露出上半截。y 是缸口。"""
    K, q = 窗画(L, x - w * .7, y - 12, x + w * .7, y + h + 4); X, Y = K.XX, K.YY; t = (Y - y) / h; t = (Y - y) / max(h, w * 1.2); pr = np.interp(t, [0, .05, .09, .14, .34, .62, 1], [.70, .72, .60, .62, .94, 1, .86]); u = (X - x) / (w / 2 * pr); m = (np.abs(u) < 1) & (Y >= y) & (Y <= y + h); P_ = 褐[L.v]; s = u * sun; v = .46 + .36 * s - .42 * np.clip(s - .74, 0, 1) - .2 * np.clip(-s - .4, 0, 1) + (K.FB(26, 12, sd) - .5) * .26 - .12 * t + np.where(np.abs(np.sin(t * 40 + (line1(K.CW, 40, sd)[None] - .5) * 1.4)) > .985, -.12, 0)
    q.idx(m, clean(tone(np.clip(v, 0, .999), 5), 1, m), P_[:5]); q.put(m & (np.abs(t - .11) < .022), P_[0]); q.put(m & (t < .016), P_[5]); q.put(m & (t > .016) & (t < .055) & (s > -.3), P_[4]); e = m & (s > .955) & (K.NZ(6, 16, sd) > .34); q.put(e, P_[5]); q.put(m & (np.abs(t - .27 - .01 * np.sin(X / 5.)) < .012), P_[1]); L.贴(K, q)
def 前瓜(L, x, y, w, h, sd=1, sun=1):
    """挂着的大葫芦瓜。"""
    K, q = 窗画(L, x - w, y - 30, x + w, y + h + 6); X, Y = K.XX, K.YY; t = (Y - y) / h; pr = np.interp(t, [0, .10, .26, .42, .70, .90, 1], [.10, .26, .44, .52, 1, .82, .30]); u = (X - x - 3 * np.sin(t * 2.4)) / (w / 2 * pr + .3); m = (np.abs(u) < 1) & (t >= 0) & (t <= 1); P_ = [lch(*c) for c in (绿[L.v][0], 绿[L.v][2], 绿[L.v][4], 绿[L.v][5], 绿[L.v][6], 绿[L.v][8])]; s = u * sun; v = .44 + .40 * s - .34 * np.clip(s - .72, 0, 1) - .10 * t + (K.NZ(5, 12, sd) - .5) * .24; q.put(K.line([(x + 6, y - 28), (x + 2, y - 12), (x, y + 2)], 3), P_[1]); q.idx(m, clean(tone(np.clip(v, 0, .999), 5), 1, m), P_[:5]); q.put(m & (s > .92) & (K.NZ(6, 11, sd) > .36), P_[5]); L.贴(K, q)
高 = 1700
def 新层(v, 组=''): return 层({1.25: '10_前景远', 1.6: '12_前景近'}[v] + ('_' + 组 if 组 else ''), v, 1, -60, 860, 480 + v * 1280 + 120, 高)
def 查(Ls, y0=1040, y1=2080):
    """人身上能被压住多宽、有没有压住不许压的。"""
    bad = 0
    for L in Ls:
        A, B = 禁(L.v, y0, y1, L); w = A.shape[1]; o = L.a[y0 - L.y0:y1 - L.y0, -L.x0:-L.x0 + w, 3] > 0; h = o & A; n = h.sum(); lim = 90 if L.v < 1.5 else 120; z = (o & B); mx = 0; at = None
        for y in range(z.shape[0]):
            d = np.diff(np.r_[0, z[y].astype(int), 0]); s, e = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
            if len(s) and (e - s).max() > mx: mx = (e - s).max(); at = (int(s[(e - s).argmax()]), y + y0)
        ys, xs = np.nonzero(h); print(L.n, '压住不许压的', n, '像素', (f'x{xs.min()}～{xs.max()} y{ys.min() + y0}～{ys.max() + y0}' if n else ''), '｜身子高度连着最宽', mx, '/', lim, at); bad += n > 0 or mx > lim
        if n:
            im = Image.fromarray(h); seen = np.zeros_like(h); 
            for y, x in zip(ys[::97], xs[::97]): print('   ', (int(x), int(y + y0)), end='')
            print()
    return bad
def 可放():
    for v in (1.25, 1.6):
        A, B = 禁(v, 1040, 2080); im = np.zeros(A.shape + (3,), np.uint8) + np.array((60, 70, 60), np.uint8); im[B] = (190, 160, 60); im[A] = (200, 60, 50); im[::100] = (90, 100, 90); im[:, ::100] = (90, 100, 90); Image.fromarray(im).save(f'/private/tmp/claude-501/s/787021551016/scratchpad/ke_{v}.png')
def 镜头们(y0, y1):
    """人走得到的所有镜头位置，隔 12 像素取一个。"""
    o = set(); nd = Dj['nodes']
    for p in Dj['paths']:
        P_ = p.get('pts') or [nd[p['a']], nd[p['b']]]
        for (xa, ya), (xb, yb) in zip(P_, P_[1:]):
            n = int(max(abs(xb - xa), abs(yb - ya)) / 12) + 1
            for t in np.linspace(0, 1, n + 1): x, y = xa + (xb - xa) * t, ya + (yb - ya) * t; (x > 1000 and y0 < y < y1) and o.add((int(镜x(x)), int(镜y(y))))
    return sorted(o)
def 查飘(Ls, y0=1040, y1=2080):
    """一块前景要是整个露在画面当中、哪条边都不挨，就是飘着的。"""
    from collections import deque
    bad = {}
    for L in Ls:
        M = L.a[..., 3] > 0; s2 = M[:M.shape[0] // 4 * 4, :M.shape[1] // 4 * 4].reshape(M.shape[0] // 4, 4, M.shape[1] // 4, 4).any((1, 3)); lab = np.zeros(s2.shape, int); k = 0; bx = {}
        for i, j in zip(*np.nonzero(s2)):
            if lab[i, j]: continue
            k += 1; Qd = deque([(i, j)]); lab[i, j] = k; b = [j, i, j, i]
            while Qd:
                a, c = Qd.popleft(); b = [min(b[0], c), min(b[1], a), max(b[2], c), max(b[3], a)]
                for da in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        u, w = a + da, c + dc
                        if 0 <= u < s2.shape[0] and 0 <= w < s2.shape[1] and s2[u, w] and not lab[u, w]: lab[u, w] = k; Qd.append((u, w))
            bx[k] = [b[0] * 4 + L.x0, b[1] * 4 + L.y0, b[2] * 4 + 4 + L.x0, b[3] * 4 + 4 + L.y0]
        for cx, cy in 镜头们(y0, y1):
            if 不放(L, cy, cx): continue
            ox = L.v * (cx - 1000)
            for q in bx.values():
                if q[0] - ox > 3 and q[2] - ox < 477 and q[1] - cy > 3 and q[3] - cy < 267: bad.setdefault((L.n, tuple(q)), []).append((cx, cy))
    for (n, q), c in bad.items(): print('  飘着', n, q, '在', len(c), '个镜头位置，比如', c[0], c[-1])
    print('没有飘着的' if not bad else f'!! {len(bad)} 块飘着'); return len(bad)
if __name__ == '__main__': 可放()
