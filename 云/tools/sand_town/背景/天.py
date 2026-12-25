"""砂岩星球的天，正式图和数据。python3 -B 天.py [图 数 查]，不写 = 都做。写 art/sand_town/背景/天/（图、傍晚/ 同名的傍晚图、天.json）。没接进游戏。
在 新天.py 的三种样张上接着做：
  沙墙加长，身子是一道后头又一道的沙，后头隐约是走过去就会露出来的那两座高台；太阳埋进去以后化成一大团淡光，不全灭；
  尘河给每一片一个次序，能一片一片少下去；傍晚按一张颜色对照表染，出成现成的图。
坐标跟 新天.py 一样：屏幕 x = 层x - round(横速*(镜头x - 起))，屏幕 y = 层y + 沙高 - round(竖速*(镜头y - 181))。"""
import json; from 新天 import *; import 新天 as N
D = ROOT / 'art/sand_town/背景/天'; 台速 = (.07, .06); 顶加 = 60; SW, SH = 800, 560            # 天往上再多画 60 行，傍晚整张往下挪 54 不露空；沙墙 800×560
沙暗 = ramp([(.700, .080, 36), (.755, .078, 40), (.80, .078, 48), (.845, .076, 58), (.885, .072, 68), (.925, .066, 78)], 17)
def 换布(w, h):
    N.W, N.HT = w, h; N.YY, N.XX = np.mgrid[0:h, 0:w].astype(float); N.YY -= UP
def 空气宽(w=1480, h=330):
    """新天.py 的 空气() 照样画，只是宽：它走 .08，要一直盖到集市最东头。"""
    a = np.zeros((h, w, 4), np.uint8); Y = np.arange(h)[:, None] - UP; n = 斜(150, 5, 51, 0, 3, w, h); n2 = 斜(70, 3, 52, 0, 2, w, h); d = Y - (170 + (斜(220, 90, 53, 0, 1, w, h) - .5) * 26); v = d / 15 + (n - .5) * 3.2
    for m, c in ((v > .55, lch(.905, .058, 68)), ((v > 1.15) & (n2 > .4), lch(.93, .056, 76))): m = despeck(m & (Y < 186), 6); a[m, :3] = c; a[m, 3] = 255
    return a
def 沙影():
    """沙后头那两座高台的影子，从沙墙的颜色里减掉。位置跟 高台 一模一样，沙落下去露出来的就是它们。左边多画 40 格。
    顶上看得清，往下一缕一缕让沙吃掉，到坡脚就没有了：没有一条底边，才不像飞着的山。"""
    a = 存('高台')[0]['高台'][0]; h, w = a.shape[:2]; m = a[..., 3] > 0; Y = np.arange(h)[:, None] - UP; 顶_ = np.argmax(m, 0)[None] - UP; 高 = m & (顶_ < 134); 深 = Y - 顶_; 花 = 斜(120, 7, 47, -.05, 3, w, h); 花2 = 斜(46, 30, 48, 0, 2, w, h)
    k = 1 - np.clip((深 - 4) / 52, 0, 1)**.8; k = k * np.clip((150 - Y) / 60, 0, 1) + (花 - .5) * .75 + (花2 - .5) * .22; o = np.zeros((h, w, 3), int)
    for 过, c in ((.20, (7, 10, 9)), (.45, (13, 18, 17)), (.74, (19, 26, 25))): o[despeck(clean((高 & (k > 过)).astype(int), 3) > 0, 3) & 高] = c
    o = np.concatenate([o[:, 1:41][:, ::-1], o], 1); im = np.zeros(o.shape[:2] + (4,), np.uint8); im[..., :3] = o; im[..., 3] = o.any(-1) * 255; return im
def 沙墙():
    """上半截就是样张那一面（往右照着翻 80 格）。y 150 往下接一道一道的沙：每道自己的上沿亮、肚子暗，两道中间薄，透得过光。"""
    旧 = 存('起沙')[0]['沙墙'][0]; 旧 = np.concatenate([旧, 旧[:, ::-1][:, :SW - W]], 1); 换布(SW, SH); Y, X = N.YY, N.XX; r = np.random.RandomState(23)
    薄 = np.exp(-(((X - 555) / 190)**2 + ((Y - 286) / 62)**2)); 底_ = .60 + (斜(300, 70, 41, -.10, 2, SW, SH) - .5) * .30 + .24 * 薄; V = 底_.copy()
    def 一道(y0, 起伏, 坡, tone, n, R0, R1, seed, 缺=None):
        """一道沙：从左往右 n 团，每团上沿亮、往下暗进肚子里。缺 = (x, 半宽) 那儿矮下去。"""
        q = np.random.RandomState(seed); 线 = y0 + 坡 * (X[0] - SW / 2) + (line1(SW, 170, seed, 2) - .5) * 起伏
        if 缺: 线 = 线 + 46 * np.exp(-((X[0] - 缺[0]) / 缺[1])**2)
        罩 = np.zeros(X.shape, bool); f = np.zeros(X.shape)
        for i in range(n):
            x = q.uniform(-60, SW + 60); R = q.uniform(R0, R1); y = np.interp(x, X[0], 线) + R * .75 + (i / n) * 26; e = ((X - x) / (R * 2.1))**2 + ((Y - y) / R)**2 + (fbm(SW, SH, 20, 9, seed * 50 + i, 2) - .5) * .62; z = e < 1; u = np.clip((Y - y + R) / (1.7 * R), 0, 1); f = np.where(z, tone + .17 - .40 * u + q.uniform(-.04, .04), f); 罩 |= z
        深 = np.clip((Y - 线[None] - 40) / 110, 0, 1); 罩 |= Y > 线[None] + 44; f = np.where(f == 0, tone - .10, f); return 罩, f * (1 - 深) + (底_ - .03) * 深
    for a in (dict(y0=236, 起伏=40, 坡=-.05, tone=.62, n=44, R0=16, R1=34, seed=61, 缺=(552, 170)),): z, f = 一道(**a); V = np.where(z, f, V)
    V = np.where(薄 > .35, V * .5 + (底_ + .04) * .5, V)            # 这儿薄，后头那道只剩一点影子
    for a in (dict(y0=344, 起伏=34, 坡=.03, tone=.66, n=40, R0=20, R1=42, seed=67), dict(y0=420, 起伏=40, 坡=-.03, tone=.58, n=30, R0=26, R1=50, seed=71)): z, f = 一道(**a); V = np.where(z, f, V)
    g = np.clip(np.round(clean(tone(np.clip(V, 0, .999), 17), 4)), 0, 16).astype(int)
    for _ in range(95):                                                     # 顺风拉过去的一条条，薄厚不一
        x, y = r.uniform(-60, SW + 60), r.uniform(150, SH - UP); xi, yi = int(np.clip(x, 0, SW - 1)), int(np.clip(y + UP, 0, SH - 1)); N.笔(g, x, y, r.uniform(60, 210), r.uniform(3.2, 10), int(np.clip(g[yi, xi] + r.choice([-1, -1, 1, 1]), 0, 16)), -.05, r.uniform(-3, 3), r=r)
    a = 沙暗[N.并(clean(g, 2), 18)]; im = np.zeros((SH, SW, 4), np.uint8); im[..., :3] = a; im[..., 3] = 255
    界 = 142 + (line1(SW, 70, 81, 2) - .5) * 34 + (line1(SW, 13, 82) - .5) * 10; h = 旧.shape[0]; 上 = Y[:h] < 界[None]; im[:h][上] = 旧[上]
    线 = curve(X[0], [(600, 50), (668, 53), (704, 64), (752, 55), (820, 66)]); im[(X > 672) & (Y < 线[None] + 26)] = 0; q = np.random.RandomState(29)      # 右头 80 多格另画，照镜子翻过去会有个方缺口
    for i in range(46): x = 682 + (i * 37 % 150) + q.uniform(-4, 4); R = q.uniform(11, 24) + i * .3; y = np.interp(x, X[0], 线) + R * .92 + max(i - 16, 0) * 2.4; z = ((X - x) / (R * 1.45))**2 + ((Y - y) / R)**2 + (fbm(SW, SH, 14, 9, 900 + i, 2) - .5) * .5 < 1; u = np.clip((Y - y + R) / (2 * R), 0, 1); im[z] = np.dstack([沙暗[np.clip(np.round(10.4 - u * 3.4 + q.uniform(-.5, .5)), 0, 16).astype(int)], np.full(X.shape, 255)])[z]
    # 沉一点：离太阳那一路远的地方暗一两档，顶边才认得出是一面沙，太阳埋进去也看得出一团亮。只在原来那两套颜色里换
    换布(SW, SH); 近 = np.exp(-(np.maximum(np.abs(N.XX - 372) - 34, 0) / 95)**1.5) * np.exp(-(np.maximum(N.YY - 130, 0) / 70)**2); 花 = (斜(120, 16, 90, -.05, 2, SW, SH) - .5) * 1.5; m = im[..., 3] > 0
    底图 = im.copy()
    for p, 沉 in ((沙色, 2.7), (沙暗, 3.0)):
        p = np.asarray(p)[:, :3]; k = (底图[..., None, :3].astype(int) == p[None, None]).all(-1); 有 = k.any(-1) & m; m = m & ~有; i = np.argmax(k, -1); 新_ = clean(np.clip(np.round(i - 沉 * (1 - 近) - 花), 0, len(p) - 1).astype(int), 3); im[有, :3] = p[新_][有]
    换布(720, 330); return 去断线(im)
def 去断线(a):
    """山脊底下一道一两像素细的影边，断成一点一点，远看是一串黑点；沙顶那圈亮边里也夹着几粒。细到这份上的暗点一律换成挨着它的颜色（下面的；顶边上的换成旁边的亮边）"""
    a = a.copy(); 光 = np.array([.299, .587, .114]); 总 = 0
    for _ in range(4):
        L = np.where(a[..., 3] > 0, a[..., :3] @ 光, -1); 改 = np.zeros(L.shape, bool); b = a.copy()
        for k in (1, 2):                                                   # 上下夹着的：厚一像素、两像素
            上, 下 = np.roll(L, 1, 0), np.roll(L, -k, 0); z = (L >= 0) & (上 >= 0) & (下 >= 0) & (上 - L > 8) & (下 - L > 8); z[:1] = z[-k:] = False; z &= ~改; b[z] = np.roll(a, -k, 0)[z]; 改 |= z
        顶 = (L >= 0) & (np.roll(L, 1, 0) < 0)                              # 顶边上夹在亮边当中的：左右五格里头都有更亮的
        for y, x in zip(*np.nonzero(顶[:, 6:-6])):
            x += 6; 左 = [(L[v, x - i], v, x - i) for i in range(1, 6) for v in (y - 1, y, y + 1) if 0 <= v < L.shape[0]]; 右 = [(L[v, x + i], v, x + i) for i in range(1, 6) for v in (y - 1, y, y + 1) if 0 <= v < L.shape[0]]; l, r = max(左), max(右)
            if min(l[0], r[0]) - L[y, x] > 20: q = min(l, r); b[y, x] = a[q[1], q[2]]; 改[y, x] = True
        a = b; 总 += 改.sum()
        if not 改.any(): break
    return a
def 沙光():
    """太阳埋进沙里以后的光，加上去的，只加在沙墙自己身上。三张，由紧到散；边是一笔一笔的，不是圈。"""
    o = {}
    for n, w, h, 档_, R, seed in (('沙光_一', 170, 140, ((19, 22, 26), (13, 17, 20), (10, 13, 13)), (25, 34, 45), 3), ('沙光_二', 300, 200, ((10, 12, 14), (10, 12, 11), (8, 10, 8)), (44, 64, 88), 4), ('沙光_三', 620, 300, ((13, 13, 15), (12, 13, 12), (12, 13, 10), (10, 12, 8)), (34, 66, 102, 140), 5)):
        a = np.zeros((h, w, 3), int); Y, X = np.mgrid[0:h, 0:w].astype(float); Y -= h / 2; X -= w / 2; r = np.random.RandomState(seed)
        for k, (c, R_) in enumerate(zip(档_, R)):
            扁 = 1. if n == '沙光_一' else 1.75; z = np.hypot(X / 扁, Y) + (斜(30 + R_ * .5, 9, seed * 9 + k, -.05, 2, w, h) - .5) * R_ * .7 < R_ * .86
            for _ in range(int(16 + R_ * .5)):
                q = r.uniform(0, 2 * np.pi); x, y = np.cos(q) * R_ * 扁 * .86, np.sin(q) * R_ * .86; L_ = r.uniform(.3, .75) * R_ * 扁 ** .5; b = r.uniform(1.6, 5.5); u = np.clip((X - x) / L_, -1, 1); z |= (np.abs(X - x) < L_) & (np.abs(Y - y + .05 * (X - x)) < b * (1 - u * u)) if r.rand() < .6 else False
            z = despeck(z, 8); a[z] += np.array(c)
        assert not a[0].any() and not a[-1].any() and not a[:, 0].any(), n; im = np.zeros((h, w, 4), np.uint8); im[..., :3] = np.clip(a, 0, 255); im[..., 3] = (a.any(-1)) * 255; o[n] = im
    return o
def 次序(a):
    """尘河每一片什么时候没：0～255，灰度。同一种颜色连着的是一片；一片里头从右边的尖往左收，不是整片一下没。大处从右往左散。"""
    h, w = a.shape[:2]; m = a[..., 3] > 0; c = (a[..., 0].astype(int) << 16) | (a[..., 1].astype(int) << 8) | a[..., 2]; c[~m] = -1; 见 = ~m; o = np.zeros((h, w)); r = np.random.RandomState(9)
    for y0, x0 in zip(*np.nonzero(m)):
        if 见[y0, x0]: continue
        堆 = [(y0, x0)]; 见[y0, x0] = True; q = []
        while 堆:
            y, x = 堆.pop(); q.append((y, x))
            for b, d in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= b < h and 0 <= d < w and not 见[b, d] and c[b, d] == c[y0, x0]: 见[b, d] = True; 堆.append((b, d))
        q = np.array(q); x_ = q[:, 1]; o[q[:, 0], x_] = r.uniform(0, .40) + .28 * (1 - (x_ - x_.min()) / max(np.ptp(x_), 1)) + .30 * (1 - x_.mean() / w)
    v = o[m]; o = np.where(m, 1 + np.floor((o - v.min()) / np.ptp(v) * 31.99), 0); return (o * 7).astype(np.uint8)
河速, 沙速 = (.065, .06), (.069, .06); 河起, 沙起 = -4223, 1330      # 起：图的左边对着哪个镜头 x; HW = 1140
def 河():
    """尘河，加宽。原来跟天差不多快，走一路看到的都是同一截，太阳旁边老是那几道弧线。现在快一点，一路换三组：
    镇西一股压下来的；上街和晒场是断开的两三缕，当中空着；窑坡往东是贴着平的长纱，越走越薄。"""
    换布(HW, HT); Y, X = N.YY, N.XX; xs = X[0]; r = np.random.RandomState(14); g = np.full((HT, HW), -1); 尘 = ramp([(.790, .076, 36), (.828, .075, 44), (.866, .071, 54), (.900, .067, 66), (.935, .059, 78), (.970, .040, 90)], 15)
    股 = [  # 脊的折线，半厚的折线，片数，片长，片厚，往下掉多少
        ([(-60, 20), (110, 18), (230, 36), (340, 66), (430, 84), (520, 92)], [(-60, 26), (150, 32), (330, 26), (430, 14), (520, 3)], 74, (46, 130), (5, 11), 7),
        ([(400, 30), (500, 24), (600, 32), (700, 52), (790, 60)], [(400, 3), (480, 13), (600, 17), (720, 10), (790, 2)], 34, (34, 92), (4, 9), -4),
        ([(500, 118), (580, 108), (680, 102), (760, 106)], [(500, 2), (580, 8), (690, 9), (760, 2)], 15, (30, 80), (3, 6), 3),
        ([(690, 12), (800, 20), (930, 18), (1060, 30), (1200, 26)], [(690, 3), (800, 13), (930, 20), (1060, 16), (1200, 20)], 46, (70, 170), (4, 9), 2),
        ([(820, 82), (920, 74), (1040, 80), (1200, 72)], [(820, 2), (920, 8), (1040, 11), (1200, 8)], 20, (50, 130), (3, 7), 0)]
    for k, (脊, 厚, n, 长, 粗, 掉) in enumerate(股):
        c, h_ = curve(xs, 脊), curve(xs, 厚); a, b = 脊[0][0], 脊[-1][0]
        for j in range(n + n // 2):
            缕 = j >= n; x = r.uniform(a, b) if 缕 else a + (b - a) * ((j * 37 % n) + r.uniform(0, 1)) / n; v = r.uniform(-.9, .9); L_ = r.uniform(*长) * (.55 if 缕 else 1); w = r.uniform(*粗) * (.42 if 缕 else 1); yy = float(np.interp(x, xs, c)) + v * float(np.interp(x, xs, h_)); 近 = np.exp(-abs(yy - 92) / 52) * np.interp(x, [0, 331, 786, 1000], [.35, 1, 1, .7]); t = int(np.clip(round(2.2 + 9.5 * 近 + r.uniform(-1.7, 1.3) + (1.4 if 缕 else 0)), 0, 13)); x0, x1 = max(int(x - L_), 0), min(int(x + L_) + 1, HW)
            if x1 <= x0: continue
            q = np.arange(x0, x1); u = (q - x) / L_; 高 = w * np.clip(1 - u, 0, 2)**.8 * np.clip(1 + u, 0, 2)**1.1 * np.clip(h_[x0:x1] / 7, .15, 1); 高 = 高 * np.clip((q - a) / 26, 0, 1) * np.clip((b - q) / 26, 0, 1) if k else 高; yc = c[x0:x1] + v * h_[x0:x1] * (1 + r.uniform(-.35, .35) * u) + 掉 * np.clip(u + .2, 0, 2)**1.4 + r.uniform(-2.5, 2.5) * u * u; g[:, x0:x1][(Y[:, x0:x1] >= (yc - 高 * .7)[None]) & (Y[:, x0:x1] < (yc + 高 * .6)[None]) & (高 > .9)[None]] = t
    g = N.并(clean(clean(g + 1, 4), 2), 22) - 1; m = despeck(g >= 0, 3); o = np.zeros((HT, HW, 4), np.uint8); o[m, :3] = 尘[np.clip(g, 0, 14)][m]; o[m, 3] = 255; 换布(720, 330); return o
def 散(a, 次, k): b = a.copy(); b[次 <= k * 225] = 0; return b if k > 0 else a      # k：散掉几成
def 加顶(a): return np.concatenate([a[1:顶加 + 1][::-1], a])
# ------------------------------------------------------------------ 傍晚：一张对照表
def 傍晚表(图们):
    暮 = [(粉, ramp([(.500, .078, 28), (.550, .086, 30), (.600, .094, 33), (.655, .102, 38), (.715, .108, 45), (.785, .108, 55), (.865, .096, 68), (.945, .070, 84)], 22)), (杏, ramp([(.520, .104, 35), (.575, .114, 38), (.635, .120, 42), (.695, .124, 48), (.760, .122, 55), (.830, .114, 64), (.895, .096, 74), (.955, .066, 85)], 22)),
          (沙色, ramp([(.480, .092, 34), (.535, .102, 38), (.595, .110, 43), (.660, .114, 50), (.735, .112, 58), (.830, .096, 70)], 13)), (沙暗, ramp([(.420, .080, 32), (.480, .092, 34), (.535, .102, 38), (.595, .110, 43), (.660, .114, 50), (.735, .112, 58)], 17)),
          (ramp([(.790, .076, 36), (.828, .075, 44), (.866, .071, 54), (.900, .067, 66), (.935, .059, 78), (.970, .040, 90)], 15), ramp([(.590, .108, 34), (.640, .114, 37), (.700, .118, 43), (.765, .118, 51), (.840, .106, 62), (.920, .078, 78)], 15)),
          (ramp([(.780, .075, 32), (.812, .074, 38), (.842, .072, 46), (.872, .069, 56), (.902, .065, 68), (.934, .057, 78), (.964, .044, 88)], 17), ramp([(.500, .088, 30), (.548, .098, 33), (.600, .106, 38), (.655, .112, 44), (.715, .114, 52), (.785, .108, 62), (.860, .090, 74)], 17)),
          (日, np.array([(255, 240, 196)], np.uint8)), (np.array([lch(.905, .058, 68), lch(.93, .056, 76)], np.uint8), np.array([lch(.680, .108, 48), lch(.730, .108, 54)], np.uint8))]
    表 = {}
    for a, b in 暮:
        for p, q in zip(np.asarray(a), np.asarray(b)): 表.setdefault(tuple(int(v) for v in p[:3]), tuple(int(v) for v in q[:3]))
    用 = set()
    for a in 图们: 用 |= set(map(tuple, np.unique(a[a[..., 3] > 0][:, :3], axis=0).tolist()))
    缺 = 用 - set(表); assert not 缺, list(缺)[:5]; 用 = sorted(用); im = np.array([用, [表[c] for c in 用]], np.uint8); return im, 表
def 提沙(a):
    """沙墙、近沙的傍晚图最后过一道：比对照表亮 .06。只照对照表的话，中午和天一个亮度的沙，傍晚成了一堵褐墙，从沙里走出去那一下（镜头 5020→5340）整屏忽然变亮。深浅次序不动，只有傍晚图过，中午的不碰"""
    b = a.copy(); m = a[..., 3] > 0; u, i = np.unique(a[m][:, :3], axis=0, return_inverse=True); q = rgb2lab(u); h = np.arctan2(q[:, 2], q[:, 1]) - np.radians(1); C = np.hypot(q[:, 1], q[:, 2]) * 1.03
    b[m, :3] = np.array([lch(l + .06, c, np.degrees(k)) for l, c, k in zip(q[:, 0], C, h)], np.uint8)[i.ravel()]; return b
空气暮 = {tuple(int(v) for v in lch(.905, .058, 68)): tuple(int(v) for v in lch(.690, .108, 48)), tuple(int(v) for v in lch(.93, .056, 76)): tuple(int(v) for v in lch(.735, .108, 54))}
def 染(a, 表): b = a.copy(); m = a[..., 3] > 0; u, i = np.unique(a[m][:, :3], axis=0, return_inverse=True); b[m, :3] = np.array([表[tuple(int(v) for v in c)] for c in u], np.uint8)[i.ravel()]; return b
# ------------------------------------------------------------------ 走一路
插 = lambda x, 点: float(np.interp(x, [p[0] for p in 点], [p[1] for p in 点]))
# 大光：最多 1，scripts/sky.gd 拿它算光的方向，超过 1 影子会歪
# 沙高：最后一段在 4942～4950 一口气沉完，那时近沙盖满一屏，看不见。以前沉到 5750，棚子后头一片山走着走着没了、换成平顶山
# 傍晚沉：傍晚日头在 54 之外再往下沉几格，坐到地平线上。镜头 x 的折线，慢慢变；中午不管它。镜头很高的地方少沉一点，不然天的顶边露出来，见 沉()
表 = {'地上': dict(段=[dict(到=4500, 天='尘河_天', 起=-2060, 日=[331, 92]), dict(到=99999, 天='高台_天', 前='高台_高台', 起=4500, 日=[331, 88])], 散=[[1700, 0], [3000, 1]], 沙高=[[1330, 116], [1400, 100], [3000, 26], [3560, 12], [3740, 2], [3920, -16], [4100, -42], [4280, -76], [4390, -126], [4455, -184], [4545, -184], [4640, -150], [4760, -92], [4860, -52], [4942, -28], [4950, 340]], 影浓=[[4040, 1], [4440, .15], [4560, .15], [4940, 1]],
             大光=[[4200, 0], [4420, 1], [4600, 1], [4740, 0]], 光三位=[[4300, 141], [4400, 170], [4600, 290], [4700, 325]], 影子=[[4540, 0], [4700, 1], [5000, 1], [5200, 0]],
             傍晚沉=[[-1640, 28], [-1000, 24], [-740, 20], [-100, 4], [400, 4], [900, 22], [1300, 26], [2460, 26], [2800, 14], [3420, 0]]),
     '暗渠地上': dict(段=[dict(到=99999, 天='尘河_天', 起=-2060, 日=[331, 92])], 散=[[1900, 0], [3300, 1]], 沙高=[[1480, 126], [1600, 110], [3600, 0], [4400, -26], [5600, -26]], 影浓=[[0, 1]], 傍晚沉=[[1200, 0], [1700, 18], [2900, 20], [3500, 0]])}
光深 = dict(沙光_一=[[36, 1], [58, .85], [90, .55], [140, .3], [185, 0]], 沙光_二=[[-8, 0], [34, .8], [70, 1], [130, 1], [185, 0]])
def 沙光几成(深): return 插(深, 光深['沙光_一']) * (深 > -30), 插(深, 光深['沙光_二']) * (深 > -30), float(np.interp(深, [70, 135], [0, 1]))
图 = {}
def 读(n, 晚=False):
    k = ('傍晚/' if 晚 else '') + n
    if k not in 图: 图[k] = np.array(Image.open(D / f'{k}.png').convert('RGBA'))
    return 图[k]
光晚 = np.array([1.35, .95, .42])            # 傍晚沙里的光：同一张图乘这个再加；影子乘 .9
def 沉(cx, cy, 处='地上'): return min(插(cx, 表[处]['傍晚沉']), 50 + round((cy - 181) * .06))
def 站(cx, 处='地上', 晚=False, cy=181):
    """走到 cx 时天上有哪几张：[(图, 横竖速, 起, 上头多几行, 往下挪几格)]，太阳在哪，影子几成，沙里的光。"""
    q = 表[处]; s = next(s for s in q['段'] if cx < s['到']); v = 天速; 落 = (54 + 沉(cx, cy, 处)) * 晚; 日 = [s['日'][0] - v[0] * (cx - s['起']), s['日'][1] + 落]; o = [('天', 读(s['天'], 晚), v, s['起'], UP + 顶加, 落)]
    if '前' in s: o.append(('高台', 读(s['前'], 晚), 台速, s['起'], UP, 0))
    k = 插(cx, q['散'])
    if s['天'] == '尘河_天' and k < 1: o.append(('尘河', 散(读('尘河_云', 晚), 读('尘河_次序')[..., 0], k), 河速, 河起, UP, 0))
    dy = 插(cx, q['沙高']); 光 = None
    if q['沙高'][0][0] < cx < (5750 if 处 == '地上' else 99999):
        a = 读('沙墙', 晚).copy(); x = 日[0] + 沙速[0] * (cx - 沙起); 列 = a[:, int(np.clip(x, 0, SW - 1)), 3]; 沿 = int(np.argmax(列 > 0)) - UP; 深 = 日[1] - (沿 + dy); k3 = 沙光几成(深); 三 = 插(cx, q['大光']) if '大光' in q else 0; 光 = [(n, w, 位) for n, w, 位 in (('沙光_一', k3[0], 日), ('沙光_二', k3[1], 日), ('沙光_三', 三, [插(cx, q['光三位']), 84 + 70 * 晚] if 三 else 0)) if w > 0]
        影 = 插(cx, q['影子']) if '影子' in q else 0
        if 影: g = 读('沙影'); X0 = round(沙速[0] * (cx - 沙起)) - round(台速[0] * (cx - 4500)) - 40; Y0 = -round(dy); h_, w_ = g.shape[:2]; w_ = min(w_, SW - X0); s_ = a[Y0:Y0 + h_, X0:X0 + w_]; m = s_[..., 3] > 0; s_[m, :3] = np.maximum(s_[..., :3].astype(int) - np.round(g[:s_.shape[0], :w_, :3] * 影).astype(int), 0)[m]
        for n, w, 位 in 光:
            g = 读(n); h_, w_ = g.shape[:2]; X0 = int(round(位[0] - w_ / 2)) + round(沙速[0] * (cx - 沙起)); Y0 = int(round(位[1] - h_ / 2 - dy)) + UP; y0, y1, x0, x1 = max(Y0, 0), min(Y0 + h_, SH), max(X0, 0), min(X0 + w_, SW)
            if y1 > y0 and x1 > x0: s_ = a[y0:y1, x0:x1]; c = np.minimum(s_[..., :3] + np.round(g[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0, :3] * w * (光晚 if 晚 else 1)), 255).astype(np.uint8); m = s_[..., 3] > 0; s_[m, :3] = c[m]
        o.append(('沙墙', a, 沙速, 沙起, UP, dy))
    return o, 日, 插(cx, q['影浓']), 光
景层 = []
def 景(cx, cy, 晚=False, 处='地上'):
    """只有天和远处几层，不要镇子。集市拼样张、查露不露空都用它。"""
    im = np.zeros((270, 480, 4), np.uint8); im[..., :3] = (255, 0, 255); im[..., 3] = 255; im = Image.fromarray(im); cy2 = min(max(cy, -290), 480)
    if not 景层:
        P = [(D.parent / '逆光', '层.json'), (ROOT / 'art/sand_town/逆光/陶瓦镇/sand_ganji/背景', '层.json'), (D / '接集市', '层.json')]; 全_ = [(q, p) for p, f in P if (p / f).exists() for q in json.loads((p / f).read_text())['层']]
        def 挂(名):
            for q, p in 全_:
                if q.get('接在') == 名: 景层.append((q, np.array(Image.open(p / f"{q['名']}.png").convert('RGBA')))); 挂(q['名'])
        for 名 in ('远山', '沙尘', '远坡', '近坡'): q, p = next(z for z in 全_ if z[0]['名'] == 名); 景层.append((q, np.array(Image.open(p / f'{名}.png').convert('RGBA')))); 挂(名)
    def 贴(a, x, y, 暗=False):
        if 暗: a = a.copy(); a[..., :3] = a[..., :3] * np.array([.94, .70, .62])
        c = Image.new('RGBA', (480, 270)); c.paste(Image.fromarray(a), (int(x), int(y))); im.alpha_composite(c)
    for n, a, v, 起, 上, dy in 站(cx, 处, 晚, cy2)[0]: 贴(a, -round((cx - 起) * v[0]), -上 + round(dy) - round((cy2 - 181) * v[1]))
    for q, a in 景层:
        if q['名'] == '沙尘' and cx > 4450: continue
        if q['名'].startswith('沙尘_没有'): 
            贴(a, q['x'] - round((cx + 2060) * q['速'][0]), q['y'] - round((cy2 - 181) * q['速'][1]), 晚); continue
        贴(a, q['x'] - round((cx + 2060) * q['速'][0]), q['y'] - round((cy2 - 181) * q['速'][1]), 晚)
        if q['名'] == '远山_集': g = 读('空气', 晚); 贴(g, -round((cx + 2060) * .08), -UP - round((cy2 - 181) * .06))
    return np.array(im)
def 屏(cx, cy, 晚=False, 旧=False, 处='地上'):
    """游戏里那个镜头的一屏，别的层照 town_map.py 摆，只换天。傍晚别的层先乘一遍 sun.json 的「景」，只看个大概。"""
    import importlib.util; P = ROOT.parent / 'cloud_steam/tools'; old = sys.argv; sys.argv = ['town_map.py', '屏', str(cx), str(cy), 'x', '--newlook']; sys.path.insert(0, str(P))
    s = importlib.util.spec_from_file_location('tm', P / 'town_map.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.argv = old; f = m.J['far_new']; 原 = f['layers']; 贴 = m.put; 乘 = np.array([.94, .70, .62]); 记 = {}
    lx, ly = (cx - m.ground['x'], cx * 0 + min(max(cy - m.ground['y'] - m.ROOM.get('drop', 0), f['reach'][2]), f['reach'][3])) if m.DEEP else (cx, cy); 看法 = 处 if not m.DEEP else '暗渠地上'
    if not 旧:
        def 口(im, a, v, 起, 上, dy): 贴(im, Image.fromarray(a), cx - m.X0 - round((lx - 起) * v[0]), cy - m.Y0 - 上 + round(dy) - round((ly - 181) * v[1]))
        def 背(im):
            for 名, a, v, 起, 上, dy in 站(lx, 看法, 晚)[0]: 口(im, a, v, 起, 上, dy)
            f['layers'] = [l for l in 原 if l['name'].startswith('远山')]; 旧背(im); 口(im, 读('空气', 晚), (.08, .06), -2060, UP, 0); f['layers'] = [l for l in 原 if not l['name'].startswith(('天', '云丝', '光晕', '远山'))]; 旧背(im); f['layers'] = 原
        旧背 = m.backdrop; m.backdrop = 背
    x, y = cx - m.X0, cy - m.Y0; o = np.array(m.whole(False).crop((x, y, x + 480, y + 270)).convert('RGB'))
    if 晚:                                                                 # 哪些格是天：把天换成洋红再拼一遍
        天们 = 站; 气 = 图['傍晚/空气']; 假 = 气.copy(); 假[..., :3] = (255, 0, 255); 图['傍晚/空气'] = 假; globals()['站'] = lambda *a, **k: ([('天', np.tile(np.array([255, 0, 255, 255], np.uint8), (900, 1200, 1)), (0, 0), 0, 300, 0)], 0, 0, 0); m.backdrop = 旧背 and 背; 二 = np.array(m.whole(False).crop((x, y, x + 480, y + 270)).convert('RGB')); globals()['站'] = 天们; 图['傍晚/空气'] = 气; z = (二 == (255, 0, 255)).all(-1); p = o.astype(float) * 乘; o = np.where(z[..., None], o, np.clip(p, 0, 255)).astype(np.uint8)
    return o
def 出图():
    D.mkdir(parents=True, exist_ok=True); o = {}
    for n in ('尘河', '高台'):
        for k, (a, v) in 存(n)[0].items(): o[f'{n}_{k}'] = 加顶(a) if k == '天' else a
    o['尘河_云'] = 河(); o['空气'] = 空气宽(); o['沙墙'] = 沙墙(); 表图, 对 = 傍晚表([a for n, a in o.items() if n != '空气']); (D / '傍晚').mkdir(exist_ok=True); [Image.fromarray((提沙 if n == '沙墙' else np.asarray)(染(a, 空气暮 if n == '空气' else 对))).save(D / f'傍晚/{n}.png', optimize=True) for n, a in o.items()]; 次 = 次序(o['尘河_云']); o['尘河_次序'] = np.dstack([次, 次, 次, np.full_like(次, 255)]); o['沙影'] = 沙影(); o.update(沙光())
    for n, a in o.items(): assert set(np.unique(a[..., 3])) <= {0, 255}; Image.fromarray(a).save(D / f'{n}.png', optimize=True)
    print({n: a.shape[1::-1] for n, a in o.items()}, '对照表', 表图.shape)
def 出数据():
    层_ = lambda n, v, **k: dict(名=n, 速=list(v), 宽=读(n).shape[1], 高=读(n).shape[0], **k)
    J = dict(说明='怎么摆见同一夹的 说明.md。屏幕 x = 图x - round((cx - 起) * 横)；屏幕 y = 图y - 上 + 下 + 沙高 - round((cy - 181) * 竖)。白天用本夹的图，傍晚用 傍晚/ 里同名的图。',
        层=[层_('尘河_天', 天速, 上=UP + 顶加), 层_('尘河_云', 河速, 起=河起, 上=UP, 次序='尘河_次序'), 层_('高台_天', 天速, 上=UP + 顶加), 层_('高台_高台', 台速, 上=UP), 层_('沙墙', 沙速, 起=沙起, 上=UP), dict(名='空气', 速=[.08, .06], 起=-2060, 上=UP, 宽=1480, 高=330, 接在='远山（和它往东接的几张）后头一位')],
        沙影=dict(图='沙影', 左多=40, 跟着='高台_高台', 法='减', 傍晚乘=.9), 沙光=[dict(图=n, 宽=读(n).shape[1], 高=读(n).shape[0], 法='加') for n in ('沙光_一', '沙光_二', '沙光_三')], 光_傍晚乘=光晚.tolist(),
        沙光按深=光深, 傍晚下移=54, 走法=表)
    旧 = json.loads((D / '天.json').read_text()) if (D / '天.json').exists() else {}; 名 = {l['名'] for l in J['层']}                  # 近沙.py 补进来的那层和「近沙高」留着
    J['层'] += [l for l in 旧.get('层', []) if l['名'] not in 名]; J |= {k: v for k, v in 旧.items() if k not in J}
    (D / '天.json').write_text(json.dumps(J, ensure_ascii=False, indent=1))
def 查():
    """一路每 20 格一屏，高高低低四种，白天傍晚：露不露空、换天那一下沙盖没盖满、有没有冷色。"""
    坏 = []; from 天查 import 色查
    for 晚 in (False, True):
        for 处, a, b in (('地上', -2060, 10360), ('暗渠地上', -2060, 5940)):
            for cx in range(a, b + 1, 20):
                for cy in (-290, 0, 181, 480):
                    M = np.zeros((270, 480), bool)
                    for n, g, v, 起, 上, dy in 站(cx, 处, 晚, cy)[0]:
                        x, y = round((cx - 起) * v[0]), 上 - round(dy) + round((cy - 181) * v[1]); q = np.zeros((270, 480), bool); y0, y1 = max(0, -y), min(270, g.shape[0] - y); x0, x1 = max(0, -x), min(480, g.shape[1] - x)
                        if y1 > y0 and x1 > x0: q[y0:y1, x0:x1] = g[y0 + y:y1 + y, x0 + x:x1 + x, 3] > 0
                        M |= q
                        if n == '沙墙' and 处 == '地上' and 4480 <= cx <= 4520 and not q[:190].all(): 坏.append(('换天露馅', cx, cy))
                    if not M[:184 - round((cy - 181) * .06)].all(): 坏.append(('露空', 处, cx, cy, 晚, int((~M[:184 - round((cy - 181) * .06)]).sum())))
    坏 += 色查(D); print('坏', len(坏), 坏[:12])
if __name__ == '__main__':
    做 = sys.argv[1:] or ['图', '数', '查']
    if '图' in 做: 出图()
    if '数' in 做: 出数据()
    if '图' in 做 or '数' in 做: import subprocess; subprocess.run([sys.executable, '-B', str(HERE / '高台加宽.py'), '出'], check=True)      # 高台、它的傍晚图、沙影由 高台加宽.py 出（960 宽、横速 .07），上面写的 720 宽那张只是样张
    if '查' in 做: 查()
    if '墙' in 做: im = 沙墙(); Image.fromarray(im).save(D / '沙墙.png', optimize=True)
