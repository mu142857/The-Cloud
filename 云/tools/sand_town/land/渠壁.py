"""暗渠的后墙（cliff，渠 y 430 以下整条）。原来每层土上撒满一样大小的椭圆斑，跟地窖那面墙从前一个毛病。
每层的颜色、灯光和天光照亮的地方都留着，只把斑收掉；换成层边的檐影、一块块斜着的面、一片片镐印、嵌着的石头、长裂缝。刮痕、垂下来的细根、藤、苔、乱石堆、砖墩、树根、灯洞、井筒、北头的闸不动，轮廓不变。
在 渠土.py 之后跑，从 地面_新/打磨前/渠壁/ 的原样重画。"""
from 埋物 import *; import shutil, 崖石, 土层, 桥石, 渠土; from numpy.lib.stride_tricks import sliding_window_view as SW
from 地底 import 涂色, lab_
渠土.S = 渠土.CL / '云/art/sand_town/地面_新/打磨前/渠壁'; x0, y0 = 渠土.x0, 渠土.y0 = 0, 400
物 = ((0, 400, 66, 1120), (412, 400, 450, 746), (882, 400, 918, 574), (882, 634, 918, 744), (1172, 400, 1208, 690), (1792, 400, 1828, 584), (1792, 648, 1828, 724), (2282, 400, 2318, 566), (2282, 640, 2318, 734), (2784, 400, 2816, 694), (3374, 400, 3406, 592), (3000, 780, 3290, 960), (3452, 800, 3484, 880), (3580, 796, 3612, 880), (3707, 794, 3740, 880), (3822, 790, 3856, 880), (4540, 400, 4604, 728), (4714, 400, 4800, 1120),
     (322, 776, 350, 802), (686, 776, 716, 800), (3148, 720, 3172, 752))      # 井筒、砖墩、灯洞、树根、闸
堆 = (((1360, 832), (1440, 768), (1478, 730), (1500, 742), (1520, 790), (1580, 830)), ((4070, 768), (4110, 716), (4168, 664), (4212, 668), (4250, 712), (4330, 770)))      # 两堆乱石头
def 中(a, n, k=1):
    """每行横着取中间值，再竖着取。"""
    P = np.pad(a, ((0, 0), (n, n), (0, 0)), mode='edge'); q = np.empty(a.shape)
    for y in range(0, a.shape[0], 40): q[y:y + 40] = np.stack([np.median(SW(P[y:y + 40, :, c], 2 * n + 1, axis=1), -1) for c in range(3)], -1)
    P = np.pad(q, ((k, k), (0, 0), (0, 0)), mode='edge'); return np.median(np.stack([P[i:i + a.shape[0]] for i in range(2 * k + 1)]), 0)
def 高的(m, h, 轴=0):
    """只留够高（轴=1 够长）的细东西：刮痕、垂根，还有长的浅色土线；斑都是短而扁的。"""
    o = np.zeros(m.shape, bool)
    for 块 in 连块(m):
        ys = [p[轴] for p in 块]
        if max(ys) - min(ys) + 1 >= h: o[tuple(zip(*块))] = True
    return o
def 连块(m):
    余 = set(zip(*(q.tolist() for q in np.nonzero(m)))); 出 = []
    while 余:
        队 = [余.pop()]; 块 = []
        while 队:
            y, x = 队.pop(); 块.append((y, x))
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if (y + a, x + b) in 余: 余.discard((y + a, x + b)); 队.append((y + a, x + b))
        出.append(块)
    return 出
def 湿印(B, m, 表, sd):
    """从洞顶渗下来的绿水印：一处两三股，粗细长短不一，越淌越细，半路断一截。"""
    X, Y = B.X, B.Y; g = np.random.default_rng(sd); v = lab_(B); 深 = np.zeros(X.shape)
    for x, y, w, h in 表:
        股 = 1 if w < 9 else int(g.choice([2, 3]))
        for i in range(股):
            cx = x + (g.uniform(-.42, .42) * w if 股 > 1 else 0); hh = h * (1.1 if i == 0 else g.uniform(.35, .8)); t = (Y - y + 5) / (hh + 5); ww = max(w / 股 * g.uniform(.45, .7), 1.6); c = cx + 2.2 * wave(Y, 29, sd + int(x) + i) + .9 * wave(Y, 9, sd + 7 + int(x) + i); e = np.abs(X - c) / (ww * np.clip(1.05 - t, .12, 1) ** .7 * (1 + .30 * bn(X, Y, 5, 9, sd + i))); 在 = (t > 0) & (t < 1) & (e < 1); 断 = bn(X, Y, 7, 9, sd + 11) > .55 - .5 * t
            深 = np.maximum(深, np.where(在 & ~断, np.where(e < .55, 1., .55), 0))
    z = m & (深 > 0); q = v[z]; k = 深[z]; q[:, 0] = np.round((q[:, 0] - .030 * k) / .0125) * .0125; q[:, 1] -= .034 * k; q[:, 2] += .006 * k; B.a[z, :3] = KG.lab2rgb(q)
def 收斑(B, 有, 窄=15, 宽=34):
    底 = B.a[..., :3].astype(float)
    for y in range(B.h):
        g = 有[y]
        if g.sum() > 12:
            for c in range(3): 底[y, :, c] = np.interp(B.xs, B.xs[g], 底[y, g, c])
    平 = 中(底, 窄, 2); 宽_ = 中(平, 宽, 0); l1, l2 = KG.rgb2lab(平)[..., 0], KG.rgb2lab(宽_)[..., 0]; 短 = grow((np.abs(l1 - l2) > .006) & (l2 < .40), 1) & (np.abs(l1 - l2) < .05); return KG.rgb2lab(np.where(短[..., None], 宽_, 平))
def 镐印(X, Y, sd0):
    v = np.zeros(X.shape)
    for sd, W_, H_, 率 in ((sd0, 83., 37., .42), (sd0 + 20, 49., 25., .20)):
        i = np.floor((X + 29 * cellrand(np.floor(Y / H_), 0 * Y, sd)) / W_); j = np.floor(Y / H_); R = lambda k: cellrand(i, j, sd + k); fx = np.mod(X + 29 * cellrand(j, 0 * j, sd), W_) - W_ * (.3 + .4 * R(1)); fy = np.mod(Y, H_) - H_ * (.35 + .3 * R(2)); 在 = (R(3) < 率) & ((fx / (W_ * (.22 + .24 * R(4)))) ** 2 + (fy / (H_ * (.26 + .20 * R(5)))) ** 2 < 1 + .7 * bn(X, Y, 9, 6, sd + 6))
        向 = np.where(cellrand(np.floor(X / 370.), 0 * X, sd0 + 7) < .5, 1., -1.); 角 = .75 + .7 * R(8); 距 = 7 + 4 * R(9); p_ = (向 * fx * 角 + fy) / np.hypot(角, 1) + 1.6 * bn(X, Y, 15, 11, sd + 10); 沿 = (fx * 向 - fy * 角) / np.hypot(角, 1); 号 = np.floor(p_ / 距); p = p_ - 号 * 距; 段 = (沿 + 23 * cellrand(号, i, sd + 11)) / 17.; 段号 = np.floor(段); 有_ = 在 & (cellrand(号 + 31 * 段号, i + 7 * j, sd + 12) < .62); 粗 = 2.3 * np.clip(1.15 - (段 - 段号), 0, 1)
        v += -.030 * (有_ & (p < 粗)) + .020 * (有_ & (p >= 粗) & (p < 粗 + 1.3) & (粗 > .6)) + .008 * 在
    return v
def 石头(B, m, Lb, 表, sd):
    X, Y = B.X, B.Y; r = np.random.default_rng(sd)
    for cx, cy, R0, k in 表:
        边_ = r.choice([-1, 1])
        for q in range(k):
            x, y, rr = cx + 边_ * R0 * (1.35 * (q > 0) + .75 * max(q - 1, 0)) * r.uniform(.95, 1.15), cy + r.uniform(-3, 4) * (q > 0) + 1.5 * q, R0 * (1 if q == 0 else r.uniform(.35, .65)); 斜 = r.uniform(-.35, .35); u, t = (X - x + 斜 * (Y - y)) / (rr * r.uniform(1.05, 1.5)), (Y - y - 斜 * (X - x)) / rr; z = m & (np.abs(u) < 2) & (np.abs(t) < 2) & (np.abs(u) ** 2.4 + np.abs(t) ** 2.7 + .4 * bn(X, Y, 8, 6, sd + int(x)) < 1) & (u * r.choice([-1, 1]) + t * r.choice([-1, 1]) < r.uniform(.95, 1.35))
            if not z.any(): continue
            c = np.median(Lb[z], 0); 崖石.调(B, m & ~z & (np.roll(np.roll(z, 2, 0), 1, 1) | np.roll(z, 1, 0)), -.034); 涂色(B, z, c[0] + .010 + .056 * (t < -.3 + .25 * u) - .040 * (t > .42) - .026 * (u > .4), c[1], c[2] + .006)
def 裂缝(B, m, 表, sd):
    X, Y = B.X, B.Y
    for n_, (x, y, 长) in enumerate(表):
        g = np.random.default_rng(sd + n_); yy = np.arange(y, y + 长, 1.); 步 = np.cumsum(np.repeat(g.choice([-.7, -.3, .2, .6, 1.], len(yy) // 6 + 1), 6)[:len(yy)]) * g.choice([-1, 1]); c = np.interp(Y, yy, x + 步, left=-999, right=-999); w = .55 + 1.1 * np.clip(1 - (Y - y) / 长, 0, 1); 崖石.调(B, m & (np.abs(X - c) < w), -.065); 崖石.调(B, m & (X - c >= w) & (X - c < w + 1.2), .024)
        a = y + 长 * .45; b = float(np.interp(a, yy, x + 步)); c = b + g.choice([-1, 1]) * .9 * (Y - a) + 1.2 * wave(Y, 7, sd + 20 + n_); 崖石.调(B, m & (np.abs(X - c) < .7) & (Y > a) & (Y < a + min(长 * .28, 13)), -.050)
def 画():
    K = 渠土.层图('cliff'); B = K.B; X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; lab = lab_(B); l0 = lab[..., 0]
    from PIL import ImageDraw
    东西 = np.zeros(ok.shape, bool)
    for a, b, c, d in 物: 东西 |= (X >= a) & (X < c) & (Y >= b) & (Y < d)
    im = Image.new('1', (B.w, B.h)); [ImageDraw.Draw(im).polygon([(a - x0, b - y0) for a, b in p], fill=1) for p in 堆]; 东西 |= grow(np.array(im), 3)
    坑 = np.interp(X, [3690, 3906, 4104, 4110], [440, 512, 440, 400]); 上头 = (Y < 坑 + 4) & (X > 3680) & (X < 4112) | (Y < 440) & (X < 3680) | (Y < 440) & (X > 4400)      # 地面上的土坡、那个砖坑
    绿 = ok & (lab[..., 1] < .016) & (lab[..., 2] > .012); 绿 = grow(绿, 1)
    # 半透明的绿水印：比同一行的土偏绿，又高又窄
    a0 = lab[..., 1]; 行a = np.stack([np.convolve(np.pad(a0[y], 45, 'edge'), np.ones(91) / 91, 'valid') for y in range(B.h)]); 偏 = ok & ~东西 & ~绿 & (X > 2850) & (a0 < 行a - .009) & (a0 < .040); 印表 = []; 印 = np.zeros(ok.shape, bool)
    for 块 in 连块(偏):
        ys, xs = [p[0] for p in 块], [p[1] for p in 块]; h, w = max(ys) - min(ys) + 1, max(xs) - min(xs) + 1
        if h >= 9 and w < 42 and h > w * .8 and len(块) > 24:
            印[tuple(zip(*块))] = True; 印表.append((float(np.mean(xs)) + x0, min(ys) + y0, len(块) / h, h))
    印 = grow(印, 2); 绿 &= ~印; print('印', len(印表))
    有 = ok & ~东西 & ~上头 & ~绿; 边 = grow(~ok, 1); m = 有 & ~边
    细 = m & ~印 & (l0 < np.roll(l0, 4, 1) - .014) & (l0 < np.roll(l0, -4, 1) - .014); 细 = 高的(细, 7)
    线 = m & ((l0 > np.roll(l0, 4, 0) + .012) & (l0 > np.roll(l0, -4, 0) + .012)); 线 = 高的(线 & ~印, 34, 1); 线 = 线 & (bn(X, 0 * Y, 53, 9, 8206) > -.55)
    Lb = 收斑(B, 有 & ~细 & ~印); l = Lb[..., 0].copy(); 细差 = np.minimum(l0 - l, -.02); 线差 = np.clip(l0 - l, .012, .09)
    差 = l - np.roll(l, 3, 0); 差[:3] = 0; 影 = (np.abs(差) > .013) & (bn(X, 0 * Y, 47, 9, 8201) + .5 * bn(X, Y, 15, 5, 8202) > -.2); 影 = 影 & ~np.roll(影, 1, 0); 影带 = 影 | np.roll(影, 1, 0) | (np.roll(影, 2, 0) & (bn(X, 0 * Y, 19, 9, 8203) > .1)); 檐 = np.roll(影, -1, 0) | (np.roll(影, -2, 0) & (bn(X, 0 * Y, 23, 9, 8204) > 0))
    U, V = X + 2100, Y + 300; o_, w_, d_ = 土层.错(U, V, 6190); l = l + np.round(桥石.大面(U, V, o_, w_, d_, 1) * .9 / .0125) * .0125
    l = l + 镐印(X, Y, 8210) - .030 * 影带 + .020 * (檐 & ~影带); B.a[m, :3] = KG.lab2rgb(np.stack([l, Lb[..., 1], Lb[..., 2]], -1))[m]
    # 石头和裂缝：沿着墙隔得有远有近，避开东西
    r = np.random.default_rng(8250); 石, 裂, x = [], [], 130.
    可 = m & ~grow(东西 | 绿 | 细, 6)
    while x < 4700:
        列 = np.nonzero(可[:, int(x)])[0]
        if len(列) > 40:
            y = float(r.choice(列[8:-12])) + y0
            if r.random() < .5: 石.append((x, y, float(r.choice([6, 8, 11, 14], p=[.35, .3, .2, .15])), int(r.choice([1, 2, 3], p=[.4, .35, .25]))))
            else: 裂.append((x, float(列[0]) + y0 + r.uniform(4, 30), float(r.uniform(30, 64))))
        x += float(r.choice([58, 96, 150, 230]))
    print('石', len(石), '裂', len(裂)); 干净 = m & ~grow(细, 1); 石头(B, 干净, Lb, 石, 8260); 裂缝(B, 干净, 裂, 8290)
    v = lab_(B); q = v[..., 0] + np.where(细, 细差, 0) + np.where(线 & ~细, 线差, 0); q = np.round(q / .0125) * .0125; B.a[m, :3] = KG.lab2rgb(np.stack([q, v[..., 1], v[..., 2]], -1))[m]
    湿印(B, m, 印表, 8330)
    # 北头墙脚那片苔，左头原来是一刀切的直边：往左长出去一截，参差着散开
    for d in range(1, 30):
        x = 4470 - d; src = 4470 + int(d * .8); g = K.was[:, src - x0].astype(int); 苔 = (g[:, 1] > g[:, 0] + 4) & (g[:, 2] < 60) & (g[:, 3] > 0); 留 = 苔 & ok[:, x - x0] & (Y[:, 0] > 738) & (bn(np.full(B.h, x), Y[:, 0], 5, 4, 8340) > -1.1 + .075 * d); B.a[留, x - x0, :3] = K.was[留, src - x0, :3]
    for x in range(4470, 4482): z = (bn(np.full(B.h, x), Y[:, 0], 5, 4, 8340) < -.35) & (Y[:, 0] > 738) & (Y[:, 0] < 760) & ok[:, x - x0]; B.a[z, x - x0, :3] = K.was[z, 4462 - x0, :3]
    K.save(); print('渠壁', int(m.sum()), '细', int(细.sum()), '线', int(线.sum()))
if __name__ == '__main__': 画()
