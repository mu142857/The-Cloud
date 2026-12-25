"""砂岩星球的天，三种样张。python3 -B 新天.py [尘河|起沙|高台]，不写 = 全画。图在 art/sand_town/背景/新天/。没接进游戏。
太阳不画圆片、不画一圈圈：天色每一档的边各错各的（各用各的噪声），边都顺着风拉长，所以不会像等高线。
层坐标：x 从镜头 -2060 那一屏的左边算起，y 是镜头 y=181 那一屏的行。屏幕 x = 层x - round(横速*(镜头x+2060))，屏幕 y = 层y - round(竖速*(镜头y-181))。"""
import sys; from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / '定调一屏'))
from 光 import *
O = ROOT / 'art/sand_town/背景/新天'; W, UP, HT = 720, 44, 330           # 每张图往上多画 44 行，镜头升到晒场不漏
天速, 云速, 台速, 沙速 = (.03, .06), (.035, .06), (.036, .06), (.036, .05)
YY, XX = np.mgrid[0:HT, 0:W].astype(float); YY -= UP; HZ = 184
粉 = ramp([(.725, .064, 30), (.775, .064, 36), (.822, .061, 44), (.866, .057, 55), (.900, .056, 66), (.935, .055, 78), (.965, .042, 88), (.990, .018, 95)], 22)      # 离太阳远的一头，跟原来那 17 档一个调子
杏 = ramp([(.740, .080, 46), (.790, .078, 52), (.835, .074, 60), (.872, .070, 68), (.905, .068, 76), (.938, .062, 84), (.967, .044, 90), (.990, .018, 95)], 22)      # 靠地的一头：橙黄，尘多
日 = np.array([(255, 254, 246)], np.uint8)
def 斜(sx, sy, seed, k=0., o=3, w=W, h=HT):
    """顺着风拉长的噪声。k = 每往右 1 往下多少。"""
    pad = int(abs(k) * w) + 4; n = fbm(w, h + 2 * pad, sx, sy, seed, o); r = np.clip((np.arange(h)[:, None] + pad - k * (np.arange(w)[None] - w / 2)).round().astype(int), 0, h + 2 * pad - 1); return n[r, np.arange(w)[None]]
def 档(V, n, amp, seed, k=0., sx=110, sy=15):
    """分成 n 档，每一档的边自己走自己的。离得远的档错得多，靠太阳的错得少。"""
    r = np.random.RandomState(seed); i = np.zeros(V.shape, int)
    for q in range(1, n): a = r.uniform(.6, 1.5); i += (V + (斜(sx * a, sy * r.uniform(.7, 1.6), seed * 31 + q, k) - .5) * amp * (1.25 - .75 * q / n) > q / n)
    return i
def 新(): return np.zeros((HT, W, 4), np.uint8)
def 放(a, m, c): a[m, :3] = c[m] if np.ndim(c) == 3 else c; a[m, 3] = 255
def 笔(i, x, y, L_, w, t, k=0., 弯=0., 限=None, r=np.random):
    """一片尘：长长的一条，一头钝一头尖，整片只有一个颜色。天就是这么一片一片叠出来的，所以没有一圈圈的边。i：档数图；t：第几档；限：只画在这里头。"""
    x0, x1 = max(int(x - L_), 0), min(int(x + L_) + 1, W)
    if x1 <= x0: return
    X = np.arange(x0, x1); u = (X - x) / L_; h = w * 1.25 * np.clip(1 - u, 0, 2)**.75 * np.clip(1 + u, 0, 2)**1.2 / 1.35; 抖 = np.interp(X, np.arange(x0, x1 + 24, 12), r.uniform(-1, 1, len(np.arange(x0, x1 + 24, 12)))) * min(w * .22, 2.2); yc = y + k * (X - x) + 弯 * u * u; m = (YY[:, x0:x1] >= (yc - h * .8 + 抖)[None]) & (YY[:, x0:x1] < (yc + h * .6 - 抖 * .6)[None]) & (h > 1.5)[None]
    if 限 is not None: m &= 限[:, x0:x1]
    i[:, x0:x1][m] = t
def 光(x, y, sx, sy, 宽=1.):
    """离太阳多近，0～1。往两边摊得比上下远。"""
    d = np.hypot((x - sx) * .62 / 宽, (y - sy) * 1.05); return .20 + .74 * np.exp(-(np.maximum(d - 20, 0) / 108)**.95) + .10 * np.clip(y / HZ, 0, 1)**1.5
def 底(sx, sy, seed, k=0., 宽=1., 高处=0., 大=1.):
    """天底。先铺大片，再往太阳那边铺越来越小的。k(x, y) 是那儿的风往下斜多少。返回档数、用哪套颜色。"""
    r = np.random.RandomState(seed); 斜率 = k if callable(k) else (lambda x, y: k); V = np.clip(光(XX, YY, sx, sy, 宽), 0, 1); 冷暖 = (YY + (斜(230, 40, seed + 5, 0, 2) - .5) * 110 > 96) | (V > .62); i = np.round(V * 21).astype(int) + 32 * 冷暖
    for 层 in range(5):
        for _ in range((150, 90, 60, 40, 34)[层]):
            x, y = r.uniform(-60, W + 60), r.uniform(-UP - 6, 250); g = 光(x, y, sx, sy, 宽)
            if 层 >= 3 and g < .42 + .10 * (层 - 3): continue
            小 = np.clip(1.25 - g, .30, 1) * 大; L_ = r.uniform(80, 230) * 小 * (1.35 - .16 * 层); w = r.uniform(7, 21) * 小 * (1.35 - .18 * 层); 笔(i, x, y, L_, w, int(np.clip(round(g * 21 - 高处 * 21 * max(1 - y / 90, 0) + r.uniform(-.42, .42)), 0, 20)) + 32 * bool(y + r.uniform(-34, 34) > 98 or g + r.uniform(-.09, .09) > .60), 斜率(x, y), r.uniform(-3, 3) * 小 + np.sign(sy - y) * np.clip(g - .45, 0, 1) * L_ * .16, r=r)
    i = 并(clean(clean(i, 4), 2), 26); 暖 = i >= 32; i = i % 32; 暖 = np.where(i > 16, True, 暖); return i, 暖, V
def 并(i, 少):
    """不到这么多格的零碎并进左边挨着的那一片。"""
    h, w = i.shape; 见 = np.zeros((h, w), bool); o = i.copy()
    for y0 in range(h):
        for x0 in np.nonzero(~见[y0])[0]:
            if 见[y0, x0]: continue
            c = i[y0, x0]; 堆 = [(y0, x0)]; 见[y0, x0] = True; 全_ = []
            while 堆:
                y, x = 堆.pop(); 全_.append((y, x))
                for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= a < h and 0 <= b < w and not 见[a, b] and i[a, b] == c: 见[a, b] = True; 堆.append((a, b))
            if len(全_) < 少: y, x = min(全_, key=lambda q: q[1]); q = np.array(全_); o[q[:, 0], q[:, 1]] = o[y, max(x - 1, 0)]
    return o
def 上色(i, 暖): return np.where(暖[..., None], 杏[i], 粉[i])
def 日芯(a, sx, sy, R, seed, k=0., 吃=9.):
    """太阳：当中一团白，看得出是圆的；边上搭着几片尘，长短不一，把圆边断断续续盖住，颜色只差一点点。"""
    r = np.random.RandomState(seed); i = np.zeros((HT, W), int); d = np.hypot(XX - sx, YY - sy) + (斜(24, 24, seed, 0, 2) - .5) * 5; i[d < R] = 21
    for _ in range(54):
        q = r.uniform(0, 2 * np.pi); z = r.uniform(.86, 1.75); 笔(i, sx + np.cos(q) * R * z * 1.25, sy + np.sin(q) * R * z, r.uniform(16, 52), r.uniform(1.6, 5.5), int(np.interp(z, [.86, 1.1, 1.75], [20, 20, 18]) + r.randint(0, 2) * (z < 1.3)), k, -np.sin(q) * r.uniform(2, 7), 限=(d > R * .84) & (d < R * 2.3), r=r)
    i = clean(i, 3); 放(a, i > 0, 粉[np.clip(i, 0, 21)]); 放(a, i == 21, 日[0])
# ------------------------------------------------------------------ 甲 尘河
def 尘河():
    """高处一条风带着的细尘，整片天就这一个大动作：从左上压下来，横过太阳，往右越散越宽，下沿让风梳成长穗子。别处空着。"""
    sx, sy = 331, 92; xs = XX[0]; P = [(-60, 24), (110, 22), (230, 38), (350, 72), (470, 92), (590, 86), (780, 52)]; c = curve(xs, P); 厚_ = curve(xs, [(-60, 24), (120, 34), (260, 30), (380, 34), (520, 50), (780, 40)]); 坡 = np.gradient(c); at = lambda q, x: float(np.interp(x, xs, q))
    i, 暖, V = 底(sx, sy, 3, lambda x, y: at(坡, x) * .55); T = 新(); 放(T, YY > -999, 上色(i, 暖)); 日芯(T, sx, sy, 34, 71, .12); r = np.random.RandomState(4); g = np.full((HT, W), -1)
    尘 = ramp([(.790, .076, 36), (.828, .075, 44), (.866, .071, 54), (.900, .067, 66), (.935, .059, 78), (.970, .040, 90)], 15)
    def 一笔(x, v, L_, w, 亮, 掉=0.):
        l_ = 光(x, at(c, x) + v * at(厚_, x), sx, sy); t = int(np.clip(round((l_ - .20) * 13 + 1.2 + 亮), 0, 13)); x0, x1 = max(int(x - L_), 0), min(int(x + L_) + 1, W)
        if x1 <= x0: return
        X = np.arange(x0, x1); u = (X - x) / L_; h = w * np.clip(1 - u, 0, 2)**.75 * np.clip(1 + u, 0, 2)**1.1; yc = (c + v * 厚_)[x0:x1] + 掉 * np.clip(u + .3, 0, 2)**1.3; g[:, x0:x1][(YY[:, x0:x1] >= (yc - h * .7)[None]) & (YY[:, x0:x1] < (yc + h * .7)[None]) & (h > .9)[None]] = t
    for x in np.arange(-60, W + 60, 24): 一笔(x + r.uniform(-9, 9), r.uniform(.8, 1.05), r.uniform(50, 130), r.uniform(1.6, 4.6), r.uniform(.2, 1.4), r.uniform(3, 15))      # 穗子
    for x in np.arange(-60, W + 60, 13): 一笔(x + r.uniform(-9, 9), r.uniform(.30, .72), r.uniform(60, 130), r.uniform(7, 11), r.uniform(-1.6, -.2))                                # 身子
    for _ in range(120): v = r.uniform(.06, .95); 一笔(r.uniform(-60, W + 60), v, r.uniform(30, 105), r.uniform(1.4, 4.4), r.uniform(-1.8, 1.4) + (.9 if v < .2 else 0))      # 缕
    g = np.where(YY < c[None] - 1.5, -1, g); g = clean(clean(g + 1, 4), 2) - 1; m = g >= 0; C = 新(); 放(C, m, 尘[np.clip(g, 0, 14)]); return dict(天=(T, 天速), 云=(C, 云速)), (sx, sy)
# ------------------------------------------------------------------ 乙 起沙
def 起沙():
    """东边起了一面沙，还远。太阳下半截陷在里头，成了一块看得见边的淡黄；沙的上沿一团一团，靠太阳的地方镶亮边。上头的天空着。"""
    sx, sy = 331, 97; i, 暖, V = 底(sx, sy - 8, 5, -.05, .95, .03); T = 新(); 放(T, YY > -999, 上色(i, 暖)); 日芯(T, sx, sy, 37, 83, -.05)
    base = curve(XX[0], [(-10, 172), (90, 164), (190, 138), (280, 112), (350, 97), (440, 72), (540, 52), (640, 58), (720, 70)]); r = np.random.RandomState(8); 顶 = np.full((HT, W), 999.); 号 = np.zeros((HT, W)); C = 新(); 面 = np.full((HT, W), -9.)
    for n in range(150):                                                      # 一团一团，后头的先画，前头的压住；越往下越大越平
        x = r.uniform(-30, W + 30); t = n / 150; b = np.interp(x, XX[0], base); R = r.uniform(9, 20) + 20 * t + (184 - b) * .10; y = b + R * .72 + t * (HZ - b) * .85; e = ((XX - x) / (R * 1.45))**2 + ((YY - y) / R)**2 + (fbm(W, HT, 14, 9, n, 2) - .5) * .5; z = e < 1; u = np.clip((YY - (y - R)) / (2 * R), 0, 1); q = .62 - u * .42 + np.clip((sx - x) * (XX - x) / (R * 260), -.10, .10); 面 = np.where(z, q + (.06 - .10 * t), 面)
    m = (面 > -5) | (YY > base + 26); 面 = np.where(面 < -5, .34, 面); m = despeck(m, 5); 近 = np.exp(-np.hypot((XX - sx) * .8, YY - sy) / 78); V = .20 + 面 * .42 + 近 * .42; V = V * np.clip(1 - (YY - 110) / 130, 0, 1) + .56 * np.clip((YY - 110) / 130, 0, 1); 沙 = ramp([(.755, .078, 40), (.80, .078, 48), (.845, .076, 58), (.885, .072, 68), (.925, .066, 78), (.962, .050, 88)], 13); g = clean(np.clip(档(V, 13, .05, 9, 0, 40, 6), 0, 12), 3); 放(C, m, 沙[g])
    e = m & ~shift(m, 0, 1, False); 亮_ = 近 + (line1(W, 16, 93, 2) - .5) * .7; 放(C, e & (亮_ > .42), 粉[18]); 放(C, (e | shift(e, 0, 1, False)) & m & (亮_ > .74), 粉[20]); return dict(天=(T, 天速), 沙墙=(C, 沙速)), (sx, sy)
# ------------------------------------------------------------------ 丙 高台
def 高台():
    """天边一座座平顶的大高台，一座比一座淡，太阳卡在当中的豁口里。直崖短，碎坡长，坡脚化进尘里。上头的天空着。"""
    sx, sy = 331, 88; i, 暖, V = 底(sx, sy, 7, 0, .85, .03, 1.25); T = 新(); 放(T, YY > -999, 上色(i, 暖)); 日芯(T, sx, sy, 35, 97); C = 新(); xs = XX[0]; r = np.random.RandomState(12)
    沙 = ramp([(.780, .075, 32), (.812, .074, 38), (.842, .072, 46), (.872, .069, 56), (.902, .065, 68), (.934, .057, 78), (.964, .044, 88)], 17); 近 = np.exp(-np.hypot((XX - sx) * .75, YY - sy) / 92)
    线 = lambda p: np.interp(xs, [q[0] for q in p], [q[1] for q in p])
    def 座(顶, 脚, 面, 影, 底色, seed):
        """顶、脚：直崖的上沿和下沿，手定的折线。面：[(左, 右, 亮几档)] 崖拐了几个弯，每个面一种明暗。影：[(x, 宽, 长)] 崖上的竖缝。脚往下是碎坡，化进尘里。"""
        y = 线(顶) + ((line1(W, 26, seed, 2) - .5) * 3).round(); f = 线(脚) + (line1(W, 22, seed + 1, 3) - .5) * 9; 歪 = (fbm(HT, W, 16, 30, seed + 2, 2).T - .5) * 9; m = (YY >= y[None]) & (YY < 262); 崖 = m & (YY < f[None]); g = np.full((HT, W), 底色) + np.where(崖, 0, 1.6 + (斜(60, 30, seed + 3, 0, 2) - .5) * 2.4) + 近 * 3.4
        for a, b, t in 面: g += np.where(崖 & (XX + 歪 >= a) & (XX + 歪 < b), t, 0)
        for x, w, L_ in 影: 上 = np.interp(x, xs, y); t = (YY - 上 - 4) / L_; g -= np.where(崖 & (t > 0) & (t < 1) & (np.abs(XX + 歪 * .5 - x) < w * np.clip(1 - t, 0, 1)**.6), 1.3, 0)
        g += np.where(崖 & (YY < y[None] + 4 + (line1(W, 30, seed + 4, 2) - .5) * 4), 1, 0); 雾 = np.clip((YY - 108 + (斜(170, 24, seed + 5, 0, 2) - .5) * 40) / 62, 0, 1); g = g + 雾 * (13.4 - g) * .92; 放(C, m, 沙[clean(clean(np.clip(np.round(g), 0, 16).astype(int), 4), 2)])
    空_ = 300
    座([(0, 空_), (334, 空_), (335, 134), (338, 126), (352, 126), (355, 131), (366, 132), (369, 143), (370, 空_), (W, 空_)], [(0, 空_), (330, 146), (374, 146), (375, 空_), (W, 空_)], [(354, 372, -1)], [], 8.4, 61)
    座([(0, 空_), (367, 空_), (368, 143), (392, 127), (410, 113), (420, 103), (423, 93), (440, 91), (446, 83), (474, 80), (560, 78), (640, 82), (W, 80)], [(0, 空_), (367, 空_), (392, 127), (420, 112), (470, 116), (560, 118), (W, 114)], [(424, 446, 2), (500, 548, -1), (610, 660, -1)], [(462, 2, 26), (470, 4, 18), (506, 3, 30), (541, 5, 26), (547, 2, 34), (604, 4, 24)], 3.6, 47)
    座([(0, 73), (60, 70), (66, 67), (150, 65), (196, 66), (204, 71), (221, 72), (226, 82), (240, 84), (246, 98), (262, 115), (281, 128), (300, 143), (301, 空_), (W, 空_)], [(0, 112), (90, 108), (150, 113), (200, 108), (246, 112), (252, 112), (253, 100), (W, 100)], [(-9, 34, -1), (96, 142, -1.2), (142, 204, .6), (204, 226, 1.8), (226, 262, 3)], [(28, 3, 28), (48, 2, 20), (97, 4, 34), (104, 2, 24), (138, 6, 30), (147, 2, 38), (172, 3, 22), (178, 1.6, 30), (203, 2.5, 30)], 1.6, 43)
    平 = 140 + (line1(W, 90, 64, 2) - .5) * 9; m = (YY >= 平[None]) & (YY < 262); g = 11.4 + np.clip((YY - 142) / 30, 0, 1) * 2.4 + 近 * 1.2 + (斜(150, 8, 65, 0, 2) - .5) * 2; g = np.clip(np.round(g), 0, 16).astype(int)      # 一整片贴地的尘，把两边的坡脚和豁口底下连成一片
    面 = np.where(m, g, 0)
    for _ in range(46): x = r.uniform(-20, W + 20); 笔(面, x, np.interp(x, xs, 平) + r.uniform(-7, 9), r.uniform(40, 120), r.uniform(2, 4.5), int(round(r.uniform(10.2, 12.4))), r=r)      # 尘的上沿：一条条叠上去，不齐
    面 = clean(面, 3); m = 面 > 0; 放(C, m, 沙[面])
    return dict(天=(T, 天速), 高台=(C, 台速)), (sx, sy)
沙色 = ramp([(.755, .078, 40), (.80, .078, 48), (.845, .076, 58), (.885, .072, 68), (.925, .066, 78), (.962, .050, 88)], 13)
def 埋(a, x, y):
    """埋在沙里的那半个太阳：一块淡黄，跟着太阳走，不跟着沙走。x, y 是太阳在沙墙这张图里的位置。埋得越深越小越淡，深过 80 就没有了。"""
    a = a.copy(); h = a.shape[0]; Y, X = np.mgrid[0:h, 0:W].astype(float); Y -= UP; k = int(np.clip(x, 0, W - 1)); 顶 = np.nonzero(a[:, k, 3])[0]; 深 = y - (顶[0] - UP) if len(顶) else -99
    if 深 > 80: return a
    R = 38 - max(深 - 38, 0) * .5; m = a[..., 3] > 0; n = 斜(44, 8, 91, 0, 2, W, h) - .5; d = np.hypot((X - x) * .97, Y - y) + n * 14; a[m & (d < R), :3] = 沙色[11 if 深 < 45 else 9]
    if 深 < 45: a[m & (d < R - 8) & (Y < y + 14 + n * 22), :3] = 沙色[12]
    return a
def 空气():
    """山脚下一层贴地的淡尘，天和远山之间隔开。跟远山同速，盖在它前面。"""
    a = 新(); n = 斜(150, 5, 51, 0, 3); n2 = 斜(70, 3, 52, 0, 2); d = YY - (170 + (斜(220, 90, 53, 0, 1) - .5) * 26); v = d / 15 + (n - .5) * 3.2; 放(a, despeck((v > .55) & (YY < 186), 6), lch(.905, .058, 68)); 放(a, despeck((v > 1.15) & (n2 > .4) & (YY < 186), 6), lch(.93, .056, 76)); return a
全 = dict(尘河=尘河, 起沙=起沙, 高台=高台)
def 看(名, cx, cy, 旧=False, 拍=None):
    """游戏里那个镜头的一屏，别的层照 town_map.py 摆，只换天。"""
    import importlib.util, io, contextlib
    P = ROOT.parent / 'cloud_steam/tools'; old = sys.argv; sys.argv = ['town_map.py', '屏', str(cx), str(cy), 'x', '--newlook']; sys.path.insert(0, str(P))
    s = importlib.util.spec_from_file_location('tm', P / 'town_map.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.argv = old
    if not 旧:
        层, _ = 拍 or 全[名](); f = m.J['far_new']; 原 = f['layers']; 贴 = m.put; 口 = lambda im, a, v, 起=-2060, dx=0, dy=0: 贴(im, Image.fromarray(a), cx - m.X0 + dx - round((cx - 起) * v[0]), cy - m.Y0 - UP + round(dy) - round((cy - 181) * v[1]))
        def 背(im):
            日 = 拍[1] if 拍 and 拍[1] else (331 - .03 * (cx + 2060), 97)
            for k, q in 层.items():
                if k == '沙墙': a, v, 起, dx, dy = (*q, *(-2060, 0, 0)[len(q) - 2:]); q = (埋(a, 日[0] - dx + round((cx - 起) * v[0]), 日[1] - dy), v, 起, dx, dy)
                口(im, *q); f['layers'] = [l for l in 原 if l['name'].startswith('远山')]; 旧背(im); 口(im, 空气(), (.08, .06)); f['layers'] = [l for l in 原 if not l['name'].startswith(('天', '云丝', '光晕', '远山'))]; 旧背(im); f['layers'] = 原
        旧背 = m.backdrop; m.backdrop = 背
    x, y = cx - m.X0, cy - m.Y0; return np.array(m.whole(False).crop((x, y, x + 480, y + 270)).convert('RGB'))
def 接长(a): return np.concatenate([a, np.repeat(a[-1:], 200, 0)])      # 沙墙升起来以后底下不露空
def 走(cx):
    """走到 cx 时天上有哪几张、各在哪儿、太阳在屏幕哪儿（镜头 y=181 时）、影子几成。"""
    f = lambda a, b: float(np.clip((cx - a) / (b - a), 0, 1)); o = {}
    if cx < 4500:
        甲, (sx, sy) = 存('尘河'); o['天'] = 甲['天']
        if f(1900, 2900) < 1: o['云'] = 甲['云']                               # 游戏里是一片一片少下去的，见 天怎么走.md；样张只画有和没有
        if cx > 1500: 乙, _ = 存('起沙'); o['沙墙'] = (接长(乙['沙墙'][0]), 沙速, -2060, 0, 96 * (1 - f(1500, 3200)) - 185 * f(3500, 4400))
        return o, (sx - .03 * (cx + 2060), sy), 1 - f(3900, 4500)
    丙, (sx, sy) = 存('高台'); a, v = 丙['天']; o['天'] = (a, v, 4500); a, v = 丙['高台']; o['高台'] = (a, v, 4500)
    if cx < 5700: 乙, _ = 存('起沙'); o['沙墙'] = (接长(乙['沙墙'][0]), 沙速, 4500, 0, -185 + 300 * f(4600, 5700))      # 4500 那一屏整屏都是沙，换一头看不出来
    return o, (sx - .03 * (cx - 4500), sy), f(4500, 5200)
_存 = {}
def 存(n): return _存.setdefault(n, None) or _存.update({n: 全[n]()}) or _存[n]
def 排(格, 列, p, k=2, 字=22):
    """[(标题, 图)] 排成一张，标题写在图上头的空条里。"""
    from PIL import ImageFont
    F = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 字); w, h = 480 * k, 270 * k; t = 字 + 14; 行 = -(-len(格) // 列); o = Image.new('RGB', (列 * (w + 8) - 8, 行 * (h + t)), (40, 30, 30)); d = ImageDraw.Draw(o)
    for n, (名, a) in enumerate(格): x, y = n % 列 * (w + 8), n // 列 * (h + t); d.text((x + 8, y + 5), 名, fill=(240, 220, 200), font=F); o.paste(Image.fromarray(a).resize((w, h), 0), (x, y + t))
    o.save(p, optimize=True); print(p.name, o.size)
if __name__ == '__main__':
    O.mkdir(parents=True, exist_ok=True); 镜 = ((-1750, 215, '飞船'), (1600, -120, '晒场')); 格 = [(f'改前 · {t}', 看('', x, y, 旧=True)) for x, y, t in 镜]
    for n, 名 in (('尘河', '甲 尘河'), ('起沙', '乙 起沙'), ('高台', '丙 高台')):
        层, _ = 存(n); [Image.fromarray(a).save(O / f'{n}_{k}.png', optimize=True) for k, (a, v) in 层.items()]
        for x, y, t in 镜: a = 看(n, x, y, 拍=(层, 0)); 格.append((f'{名} · {t}', a)); save(a, O / f'{名[0]}_{n}_{t}_4倍.png', 4)
    Image.fromarray(空气()).save(O / '空气.png', optimize=True); 排(格, 2, O / '三种天_对照.png'); 路 = []
    for cx, cy, t in ((-1900, 250, '镇西'), (1100, -160, '晒场西头'), (1600, -120, '晒场'), (2500, 60, '碎瓦坡'), (3400, 250, '土坑东头'), (4100, 100, '赶集路前半'), (4500, 100, '赶集路当中'), (5000, 100, '快到集市')):
        层, 日_, 影 = 走(cx); 路.append((f'{cx} {t}  太阳 {日_[0]:.0f}  影子 {影:.0%}', 看('', cx, cy, 拍=(层, 日_))))
        for n, l in 层.items(): v = l[1]; 起 = l[2] if len(l) > 2 else -2060; x = round((cx - 起) * v[0]); assert 0 <= x <= W - 480, (cx, n, x)
    排(路, 2, O / '走一路.png', 2)
