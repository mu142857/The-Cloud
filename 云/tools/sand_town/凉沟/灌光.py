"""凉沟自己的天：光从崖缝顶上灌下来。颜色全从原来那张亮缝上取，深浅怎么分布不变，只把一条条竖的色带换成顺着光走的一笔一笔；太阳是一堆亮的笔触，没有圆边；底下横着飘几条尘。
远沟口.py 里调。坐标是各层自己的。y 480 往下渐渐收手，720 往下一个像素不动。"""
from 铺 import *
日 = (329., 112.)
def 向(x, y, 散=.62):
    """那儿的光往哪边走：从太阳上头一点散开，往下。"""
    dx, dy = (x - 日[0]) * 散, y + 150.; n = np.hypot(dx, dy); return dx / n, dy / n
def 一笔(a, x, y, L_, w, c, d, x0, y0, r, 限=None, 抖=1.):
    """一条光：当中粗、两头尖，边有一点抖。整条只有一个颜色。c 是颜色，或者 f(原来的一块)→新的一块。"""
    H, W = a.shape[:2]; R = int(L_ + w) + 3; cx, cy = x - x0, y - y0; X0, X1, Y0, Y1 = max(int(cx - R * abs(d[0]) - w - 3), 0), min(int(cx + R * abs(d[0]) + w + 4), W), max(int(cy - R * abs(d[1]) - w - 3), 0), min(int(cy + R * abs(d[1]) + w + 4), H)
    if X1 <= X0 or Y1 <= Y0: return
    Y, X = np.mgrid[Y0:Y1, X0:X1]; u = ((X - cx) * d[0] + (Y - cy) * d[1]) / L_; v = -(X - cx) * d[1] + (Y - cy) * d[0]; h = w * .5 * np.clip(1 - np.abs(u)**2.2, 0, 1)**.62; p = r.uniform(0, 6.3, 2); v = v + 抖 * min(w * .10, 1.6) * (np.sin(u * 7 + p[0]) + .6 * np.sin(u * 15 + p[1])); m = (np.abs(v) < h) & (h > .7)
    if 限 is not None: m &= 限[Y0:Y1, X0:X1]
    s = a[Y0:Y1, X0:X1]
    if m.any(): s[m, :3] = c(s[m, :3]) if callable(c) else c
def 石面(a, B, y0, x0, sd):
    """上半截（y 330 往上，再往下 130 行里慢慢换回一笔一笔的）：崖缝两边一层一层往后退的石头面：越靠光越亮，每一面一个颜色，往下分几大段慢慢变；里侧那条边让光擦亮。颜色都从匀过的 B 里取，深浅分布不变。"""
    r = np.random.RandomState(sd); H, W = a.shape[:2]; h = min(720 - y0, H); Y, X = np.mgrid[0:h, 0:W]; y, x = Y + y0, X + x0; ys = np.arange(h) + y0; q = rgb2lab(B[:h].reshape(-1, 3).astype(float)).reshape(h, W, 3); o = q.copy(); 张 = 1 + .34 * np.clip((150 - ys) / 190., 0, 1)**1.3
    花 = noise(W, h, 46, 26, sd + 1) - .5; 斜_ = np.abs(x - 日[0]) * .55; 张 = 张
    def 段y(错, 高): 段 = np.floor((y + 斜_ * .4 + 花 * 22 + 错) / 高); return np.clip(np.round(段 * 高 + 高 / 2 - 斜_ * .4 - 错), y0, y0 + h - 1).astype(int) - y0      # 一段一段往下变。每一面的段各错各的，才不会连成一道横线
    for s in (-1, 1):
        R, k = 25., 0
        while R < 520:
            w = r.uniform(20, 32) * (1 + R / 190.); 台_ = (np.floor((ys + r.uniform(0, 60)) / r.uniform(46, 74)) % 3 - 1) * r.uniform(1, 3.2); 边 = R * 张 + (line1(h, 74, sd * 13 + k + 50 * (s > 0), 2) - .5) * (9 + R * .10) + (line1(h, 9, sd * 17 + k + 50 * (s > 0)) - .5) * 3.4 + 台_; u = (x - 日[0]) * s - 边[:, None]; m = u >= 0; 列 = int(np.clip(round(日[0] + s * (R + w * .5) * 1.04 - x0), 0, W - 1)); c = q[np.clip(段y(r.uniform(0, 200), r.uniform(17, 30)) + int(r.uniform(-46, 46)), 0, h - 1), 列].copy()
            c[..., 0] += r.uniform(-.012, .012); 擦 = m & (u < 1.6 + 3.2 * (line1(h, 26, sd + k)[:, None] - .2)) & (花 > -.16); c[..., 0] += np.where(擦, .022, 0); 折 = m & (u > w * r.uniform(.45, .62)) & (u < w * 1.3); c[..., 0] -= np.where(折, .014, 0); o[m] = c[m]; R += w; k += 1
    o[..., 0] = np.round(o[..., 0] / .012) * .012; k = np.clip((330 + (noise(W, h, 60, 90, sd + 2) - .5) * 60 - y) / 130 + 1, 0, 1)[..., None]; 下 = rgb2lab(a[:h, :, :3].reshape(-1, 3).astype(float)).reshape(h, W, 3); o = o * k + 下 * (1 - k); 改 = k[..., 0] > 0; o[..., 0] = np.where(k[..., 0] < 1, np.round(o[..., 0] / .012) * .012, o[..., 0]); a[:h][改, :3] = lab2rgb(o[改])
def 缝(l, sd=5):
    r = np.random.RandomState(sd); a = l.a; 底 = a[720 - l.y0:, :, :3].copy(); B = a[..., :3].copy(); x0, y0, H, W = l.x0, l.y0, l.h, l.w; 取 = lambda x, y: B[int(np.clip(round(y - y0), 0, H - 1)), int(np.clip(round(x - x0), 0, W - 1))]; 几成 = lambda y: np.clip((720 - y) / 240., 0, 1)
    # 粉到绿原来只隔六十来行就换完，两边一打散就成了一片片羽毛：先把这一段上下拉长
    行 = B.astype(float); 累 = np.concatenate([np.zeros((1, W, 3)), np.cumsum(行, 0)]); 半 = np.round(np.interp(np.arange(H) + y0, [-20, 60, 160, 260, 400, 470], [6, 46, 84, 84, 40, 0])).astype(int); hi, lo = np.minimum(np.arange(H) + 半 + 1, H), np.maximum(np.arange(H) - 半, 0); 匀 = (累[hi] - 累[lo]) / (hi - lo)[:, None, None]; B[:] = np.round(匀 / 5) * 5; B[470 - y0:] = a[470 - y0:, :, :3]
    # 当中那条亮的，靠上的一段：离太阳远了就收一点，太阳才显得出来
    Y, X = np.mgrid[0:H, 0:W]; Y = Y + y0; X = X + x0; q = rgb2lab(B.reshape(-1, 3).astype(float)).reshape(H, W, 3); 远_ = np.hypot((X - 日[0]) * 1.15, (Y - 日[1]) * np.where(Y > 日[1], .50, .85)); k = np.clip((远_ - 26) / 70., 0, 1) * np.clip((400 - Y) / 170., 0, 1) * np.clip((q[..., 0] - .88) / .08, 0, 1); q[..., 0] -= .034 * k; q[..., 1] += .006 * k; q[..., 2] += .034 * k; B[:] = lab2rgb(q.reshape(-1, 3)).reshape(H, W, 3)
    a[..., :3] = np.where((k > 0)[..., None], B, a[..., :3])
    # 先大后小地铺。一笔的颜色 = 它往太阳那头挪一点的地方原来的颜色，所以光是往外淌的
    for n, (La, Lb), (wa, wb), 挪 in ((520, (80, 150), (26, 44), .30), (620, (60, 120), (17, 30), .26), (520, (44, 96), (11, 19), .20), (170, (36, 70), (7, 11), .14)):
        for _ in range(n):
            x, y = r.uniform(x0 - 20, x0 + W + 20), r.uniform(y0 - 60, 720)
            if r.rand() > 几成(y)**.8: continue
            d = 向(x, y); L_, w = r.uniform(La, Lb), r.uniform(wa, wb); s = L_ * 挪 * r.uniform(-.5, 1.6); 一笔(a, x, y, L_, w, 取(x - d[0] * s, y - d[1] * s), d, x0, y0, r)
    # 上半截换成石头面：12-25 打磨第二轮说沟口的光像碎玻璃。取色的底先匀一遍
    淡 = B[:560 - y0].astype(float)
    for 轴, 半_ in ((1, 13), (0, 20)): 垫 = [(0, 0)] * 3; 垫[轴] = (半_ + 1, 半_); 和 = np.cumsum(np.pad(淡, 垫, 'edge'), 轴); 淡 = (np.take(和, np.arange(2 * 半_ + 1, 和.shape[轴]), 轴) - np.take(和, np.arange(0, 和.shape[轴] - 2 * 半_ - 1), 轴)) / (2 * 半_ + 1)
    B[:len(淡)] = np.clip(np.round(淡), 0, 255); 石面(a, B, y0, x0, sd)
    # 几道看得清的光：从太阳往两边斜着下来，直的，两层，只比旁边亮一点
    def 亮一点(k, 顶):
        def f_(p): u = rgb2lab(p.astype(float)); z = np.maximum(np.minimum(u[:, 0] + k, 顶), u[:, 0]); u[:, 0] = z; return lab2rgb(u)
        return f_
    for x, y, L_, w, k in ((176, 300, 170, 24, .016), (498, 312, 180, 26, .016)): 一笔(a, x, y, L_, w, 亮一点(k, .955), 向(x, y, .80), x0, y0, r, 抖=0)
    # 太阳：一层一层小下去的亮笔触，左上角让两笔尘压住
    for 半, n, c in ((62, 46, (.972, .050, 88)), (44, 40, (.980, .038, 90)), (28, 30, (.988, .024, 92)), (15, 20, (.996, .010, 95))):
        for _ in range(n):
            g = r.uniform(0, 6.3); m_ = 半 * r.uniform(0, 1)**.5; x, y = 日[0] + np.cos(g) * m_ * .82, 日[1] + np.sin(g) * m_ * (1.35 if np.sin(g) > 0 else .9); 一笔(a, x, y, 半 * r.uniform(.45, .95), 半 * r.uniform(.22, .42), lch(*c), 向(x, y + 20), x0, y0, r)
    # 尘：太阳前头、下头各横着一大片，宽、淡，边让光的笔触咬住
    def 尘(x, y, L_, w, k, n):
        for _ in range(n): dx = r.uniform(-1, 1) * L_; 一笔(a, x + dx, y + dx * .16 + r.uniform(-1, 1) * w * (1 - (dx / L_)**2), L_ * r.uniform(.30, .55), w * r.uniform(.5, .9), 亮一点(k, .965) if k > 0 else (lambda p: (lambda u: (u.__setitem__((slice(None), 0), u[:, 0] + k), u.__setitem__((slice(None), 2), u[:, 2] - k * .5), lab2rgb(u))[2])(rgb2lab(p.astype(float)))), (.987, .16), x0, y0, r, 抖=.5)
    尘(300, 142, 60, 7, -.006, 5); 尘(214, 236, 96, 13, .012, 6); 尘(470, 214, 104, 14, .012, 6); 尘(440, 372, 110, 15, .012, 6); 尘(196, 398, 90, 13, .012, 5)
    a[720 - y0:, :, :3] = 底; return l
def 崖上(l, sd=9):
    """远崖上半截：原来是一块平的米色。分出几个大的石头面，再让崖缝里漏进来的光斜着扫过去。越靠光越亮，都很淡。"""
    r = np.random.RandomState(sd); a = l.a; x0, y0, H, W = l.x0, l.y0, l.h, l.w; M = a[..., 3] > 0; Y, X = np.mgrid[0:H, 0:W]; Y = Y + y0; X = X + x0; 收 = np.clip((400 - Y) / 150., 0, 1); 石 = M & (收 > 0) & (rgb2lab(a[..., :3].reshape(-1, 3).astype(float)).reshape(H, W, 3)[..., 0] > .70)
    左 = X < 430; dL = np.zeros((H, W))                                                   # 一根根竖的大石棱：宽窄不一，朝光一面亮，背光一面暗，棱线直，只在夹层那儿错开一点
    for s, 起, 止 in ((0, x0 - 40, 300), (1, 560, x0 + W + 60)):
        x = float(起); k = 0
        while x < 止:
            w = r.uniform(34, 84); 棱 = x + (line1(H, 70, sd * 9 + k)[:, None] - .5) * 26 + (np.floor((Y + (line1(W, 60, 3)[None] - .5) * 16) / 31) % 3 - 1) * 2.4; 宽 = w * (1 + (line1(H, 90, sd * 7 + k)[:, None] - .5) * .5); u = (X - 棱) / 宽; m = (u >= 0) & (u < 1.25) & (左 == (s == 0)); 朝 = u if s == 0 else 1 - u; dL = np.where(m, r.uniform(-.008, .008) + np.where(朝 > .62, .014, 0) - np.where(朝 < .26, .020, 0), dL); x += w; k += 1; sd += 1
    离 = np.zeros((H, W)); 边L = np.where(M & 左, X, -999).max(1); 边R = np.where(M & ~左, X, 9999).min(1); 离 = np.where(左, 边L[:, None] - X, X - 边R[:, None]); dL += .022 * np.exp(-np.clip(离, 0, 999) / 40.) - .020 * np.clip(离 / 200., 0, 1)
    dL = np.round(dL / .010) * .010 * np.where(收 > noise(W, H, 40, 16, sd + 3) * .9, 1, 0); q = rgb2lab(a[..., :3].reshape(-1, 3).astype(float)).reshape(H, W, 3); q[..., 0] += dL; q[..., 1] += np.where(dL < 0, -dL * .16, 0); o = lab2rgb(q.reshape(-1, 3)).reshape(H, W, 3); a[石, :3] = o[石]
    def 亮(k):
        def f_(p): u = rgb2lab(p.astype(float)); u[:, 0] = np.minimum(u[:, 0] + k, .955); u[:, 2] += k * .10; return lab2rgb(u)
        return f_
    for x, y, L_, w, k in ((210, 170, 210, 40, .016), (196, 176, 190, 17, .016), (112, 200, 190, 34, .014), (664, 170, 210, 40, .016), (680, 176, 190, 17, .016), (774, 200, 190, 34, .014)): s = -1 if x < 430 else 1; 一笔(a, x, y, L_, w, 亮(k), (s * .42, .907), x0, y0, r, 石, 抖=0)
    return l
