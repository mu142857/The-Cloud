"""桥两头各一件前景（sand-far，12-25，整条街 第 1 轮点的）。
  椰枣树顶：桥01，从桥板底下冒上来。人一上桥，脚底下是树梢，就知道自己站高了、到河上了
  吊水缸：桥10，从上头垂下来，茶馆从河里往上吊水的绳兜，接着底下的河滩
python3 -W ignore -B 桥头两件.py [夹]  → 图、傍晚的亮边、位置.json（不写夹就出到 art/sand_town/前景/桥头两件/）"""
import sys, math, json; from pathlib import Path; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); 夹 = Path(sys.argv[1]) if len(sys.argv) > 1 else H.parents[2] / 'art/sand_town/前景/桥头两件'
import numpy as np; from PIL import Image; import 笔; from 笔 import F, ramp
绿 = ramp(.030, .074, 128, 96, .130, .400); 老绿 = ramp(.028, .060, 112, 84, .120, .345); 枯 = ramp(.034, .070, 34, 60, .140, .400); 杆 = ramp(.034, .066, 30, 52, .150, .400); 果 = ramp(.048, .104, 26, 52, .150, .440)
笔.MATS += [绿, 老绿, 枯, 杆, 果]
def 枝(s, cx, cy, 角, 长, 垂, z, 叶料, t=0., 叶长=27, 风=0., 种=0, 秃=0.):
    """一片羽叶：一根弯下来的叶轴，两边一条一条的小叶，朝叶尖斜着、越往外越往下耷拉。风 = 这会儿往右推几成"""
    r = np.random.default_rng(种); a = math.radians(角) - 风 * .035 * math.sin(math.radians(角)) ; ux, uy = math.cos(a), -math.sin(a); u = np.linspace(0, 1, 60)
    X = cx + 长 * (ux * u) + 风 * 5 * u ** 2; Y = cy + 长 * (uy * u) + 垂 * u ** 2.1 - 风 * 3.2 * u ** 2 * np.sign(ux); P = np.c_[X, Y]; d = np.gradient(P, axis=0); d /= np.hypot(*d.T)[:, None]
    n = int(长 / 3.1)
    for i in range(n):
        v = .13 + .87 * (i + .5) / n; k = min(int(v * 59), 59); x, y = P[k]; 形 = math.sin(math.pi * min(v * .86 + .12, 1)) ** .7
        for 边 in (-1, 1):
            if r.random() < 秃: continue
            L = 叶长 * 形 * r.uniform(.78, 1.12) * (.45 + .55 * min(1, abs(d[k, 0]) + .35)); q = math.radians(r.uniform(44, 58) - 24 * v) * 边; c, w = math.cos(q), math.sin(q); vx, vy = d[k, 0] * c - d[k, 1] * w, d[k, 0] * w + d[k, 1] * c
            if vy < -.2: vy *= .82
            重 = r.uniform(.24, .42) * L; 上 = vy < d[k, 1]
            s.tube([(x, y), (x + vx * L * .5, y + vy * L * .5 + 重 * .22), (x + vx * L * .96, y + vy * L * .94 + 重)], 2.7, .7, 叶料, z + (1.2 if 边 > 0 else 0) + .02 * i, t + (.07 if 上 else -.06) + r.uniform(-.04, .04), flat=.7, pw=1.5, e=.9 if 上 else .35)
    s.tube(P[::6].tolist() + [P[-1].tolist()], 4.2, 1.0, 杆, z + 3.2, t + .03, flat=.8)
def 果串(s, x, y, 边, 长, n, z, 种, 风=0.):
    """一串椰枣：一根粗梗从叶子根上弯下来，分出十来条细梗，每条挂满枣子。边 = 往左 -1、往右 1"""
    r = np.random.default_rng(种); ex, ey = x + 边 * 长 * .36 + 风 * 1.2, y + 长 * .26; s.tube([(x, y), (x + 边 * 长 * .20, y - 4), (ex, ey)], 4, 2.6, 枯, z, .08)
    for i in range(n):
        q = (i + .5) / n * 2 - 1; L = 长 * r.uniform(.55, 1.0) * (1 - .25 * abs(q)); bx = ex + q * 长 * .26 + 边 * 2 + 风 * 2.2; s.tube([(ex, ey), (ex + q * 长 * .22, ey + L * .3), (bx, ey + L)], 1.3, .9, 枯, z + 1, .05)
        for k in range(int(L / 4.4)):
            v = .16 + .84 * (k + r.uniform(0, .6)) / (L / 4.4); s.stone(ex + (bx - ex) * v ** .7 + r.uniform(-2.4, 2.4), ey + L * v, r.uniform(2.1, 2.8), r.uniform(2.8, 3.7), 2.6, 果, z + 3 + r.uniform(0, 4), r.uniform(-.14, .16), 2, 0)
def 干(s, x, y0, y1, w, z, 种, 歪=0.):
    """树干：老叶柄砍剩的短茬，一圈一圈斜着绕上去，有长有短，有的裂了、掉了"""
    r = np.random.default_rng(种); 中 = lambda y: x + 歪 * ((y - y0) / 100) ** 1.4 if y > y0 else x; s.tube([(中(y), y) for y in np.linspace(y0, y1, 6)], w * .80, w * .72, 杆, z, -.16, .16); n = int((y1 - y0) / 2.5)
    for i in range(n):
        y = y0 + 2.5 * i; o = ((i * .382) % 1 * 2 - 1) * .50; c = 中(y) + o * w * .84; b = w * r.uniform(.17, .23) * (1 - .35 * abs(o)); L = r.uniform(7, 13)
        if r.random() < .10: continue
        s.poly([(c - b, y + L), (c + b * .9, y + L + r.uniform(-1.5, 1)), (c + b * .62 + o * 6, y + r.uniform(-1, 2)), (c + o * 7, y - r.uniform(0, 2.5)), (c - b * .7 + o * 6, y + r.uniform(-1, 1.5))], z + w * .42 * math.sqrt(max(1 - (o * 1.7) ** 2, 0)) + 3 - i * .02, 杆, .13 * (1 - abs(o)) + r.uniform(-.10, .10)); s.tube([(c - b * .8, y + L - 1), (c + b * .8, y + L - .5)], 1.8, 1.4, 杆, z + w * .42 * math.sqrt(max(1 - (o * 1.7) ** 2, 0)) + 2.2 - i * .02, -.22, e=0)
def 椰枣树顶(d=0., w=364, h=200):
    s = F(w, h, 6101)
    def 冠(cx, cy, k, 表, 种, z, t):
        for i, (角, 长, 垂, 前, 亮) in enumerate(表): 枝(s, cx + 3 * math.cos(math.radians(角)), cy - 2, 角, 长 * k, 垂 * k, z + (24 if 前 else 0) + i * .6, 绿 if 前 else 老绿, t + 亮, 28 * k ** .6, d * (1 if 前 else .7), 种 + i)
    # 后头矮一点的一棵，往右歪
    干(s, 284, 92, h + 6, 19, 0, 1, -9); 冠(284, 88, .72, [(158, 100, 64, 0, -.05), (131, 88, 50, 0, -.02), (106, 82, 44, 0, .02), (71, 84, 40, 0, .02), (47, 92, 48, 0, -.02), (20, 100, 66, 0, -.05), (-6, 92, 76, 0, -.08), (180, 92, 82, 0, -.08), (140, 90, 76, 1, -.02), (38, 94, 80, 1, -.02), (93, 66, 58, 1, .03)], 40, 0, -.05)
    # 前头这一棵
    干(s, 130, 92, h + 6, 27, 40, 2, 10)
    for x, 角, L, 种 in ((116, 216, 80, 5), (144, -28, 82, 6), (121, 240, 64, 7), (141, -58, 70, 8)): 枝(s, x, 92, 角, L, 34, 46, 枯, -.04, 15, d * .5, 种 + 90, .35)      # 底下耷拉着的枯叶
    冠(130, 84, 1., [(164, 130, 76, 0, -.04), (146, 120, 58, 0, -.02), (127, 108, 48, 0, .03), (103, 96, 34, 0, .05), (74, 100, 44, 0, .05), (50, 116, 52, 0, .02), (27, 128, 66, 0, -.02), (8, 130, 88, 0, -.05), (188, 118, 98, 0, -.08), (-10, 116, 100, 0, -.08),
        (154, 124, 110, 1, -.02), (134, 108, 98, 1, .04), (112, 84, 82, 1, .08), (62, 98, 90, 1, .07), (40, 122, 104, 1, .03), (20, 126, 116, 1, -.02), (88, 60, 60, 1, .10)], 10, 60, .02)
    for i, (角, L) in enumerate(((97, 52), (84, 60), (108, 40))): a = math.radians(角); s.tube([(130, 84), (130 + L * .5 * math.cos(a) + d, 84 - L * .55 * math.sin(a)), (130 + L * math.cos(a) * 1.25 + d * 3, 84 - L * math.sin(a))], 4.2, 1, 绿, 58 + i, .10)      # 正中没张开的嫩叶
    果串(s, 122, 92, -1, 44, 10, 116, 31, d); 果串(s, 138, 91, 1, 54, 12, 118, 32, d); 果串(s, 131, 94, 1, 34, 7, 112, 33, d); return s
def 缸(s, cx, 顶, 形, z, 歪, 种, 料=None, 水=.0):
    """一口水缸，兜在绳网里：网从缸底兜上来，斜着交叉成菱形眼，交叉的地方打结，收在缸口上头的绳环里"""
    料 = 料 or 缸泥; q = 笔.spline(np.array(形, float), .5); 高 = q[-1, 0]; R = lambda y: np.interp(y, q[:, 0], q[:, 1]); r_ = math.radians(歪); c, w = math.cos(r_), math.sin(r_)
    转 = lambda x, y: (cx + x * c - y * w, 顶 + x * w + y * c); a = (s.X - cx) * c + (s.Y - 顶) * w; b = -(s.X - cx) * w + (s.Y - 顶) * c; r = np.where((b >= 0) & (b <= 高), R(b), 0); m = np.abs(a) < r + .7 * s.nz(26, 14, 3)
    鼓 = lambda x, y: .72 * np.sqrt(np.clip(R(y) ** 2 - x ** 2, 0, None)); s.put(m, z + .72 * np.sqrt(np.clip(r * r - a * a, 0, None)), 料, .10 * s.nz(34, 6, 8)); 弧 = b - 3.2 * (1 - (a / np.maximum(r, 1)) ** 2)
    s.tint(m & (np.mod(弧 + 1.6 * s.nz(40, 40, 9), 5.2) < 1.1), -.05); s.tint(m & (s.nz(9, 12, 21) > .20), -.09); s.tint(m & (s.nz(6, 7, 22) > .27), .10)
    for y0, 深_ in ((高 * .30, 1.6), (高 * .36, 1.3)): s.dig(m & (np.abs(弧 - y0) < 1.0), 深_, -.18); s.tint(m & (np.abs(弧 - y0 - 1.8) < .9), .10)
    s.tint(m & (np.abs(弧 - 高 * .33 - 3.0 * np.sin(a / np.maximum(r, 1) * 11)) < .8) & (np.abs(弧 - 高 * .33) < 4), .07)
    湿 = m & (弧 > 高 * (.62 + .10 * s.nz(12, 90, 30) * 2)); s.tint(湿, -.13 * 水); s.tint(m & (np.abs(弧 - 高 * (.62 + .10 * s.nz(12, 90, 30) * 2)) < 1.0), .08 * 水)      # 缸壁渗水，下半截是湿的
    r0 = 形[0][1]; 沿 = (np.abs(a) < r0 + 3.4) & (np.abs(b + 1.2) < 3.6 * np.sqrt(np.clip(1 - (a / (r0 + 3.6)) ** 6, 0, 1))); s.put(沿, z + r0 * .72 + 4 - (a / (r0 + 3)) ** 2 * r0 * .42, 料, .08); s.put((np.abs(a) < r0 * .84) & (b > -3.6) & (b < -1.4), z + r0 + 8, 笔.黑洞, 0, 0)
    N, 行 = 5, 7; 步 = 1.32 / N * 1.25; 松 = np.random.default_rng(种).uniform(-.07, .07, (行 + 2, 2 * N + 6))
    def 结点(i, j): y = 高 * (.04 + .94 * i / 行); f = (j + .5 * (i % 2)) * 步 + 松[i, j + N + 2]; return y, f
    def 面(y, f): x = R(y) * math.sin(f); return (*转(x, y + 3.4 * math.cos(f) * (y / 高)), z + 鼓(x, y) + 1.6)
    for i in range(行):
        for j in range(-N, N + 1):
            for 去 in ((j, j - 1) if i % 2 == 0 else (j, j + 1)):      # 每个结往下分两股，斜到下一排左右两个结
                (y0, f0), (y1, f1) = 结点(i, j), 结点(i + 1, 去); L = [面(y0 + (y1 - y0) * t, f0 + (f1 - f0) * t) for t in (0, .25, .5, .75, 1) if abs(f0 + (f1 - f0) * t) < 1.42]
                if len(L) < 2: continue
                for A, B in zip(L, L[1:]): s.tube([A[:2], B[:2]], 2.9, 2.9, 绳子, (A[2] + B[2]) / 2, .06, twist=3.4); s.tint((np.hypot(s.X - (A[0] + B[0]) / 2 - 1.8, s.Y - (A[1] + B[1]) / 2 - 2.2) < 2.2) & (s.M == next(k for k, q_ in enumerate(笔.MATS) if q_ is 料)), -.06)
    for i in range(1, 行):
        for j in range(-N, N + 1):
            y, f = 结点(i, j)
            if abs(f) < 1.3: P = 面(y, f); s.stone(P[0], P[1], 3.1, 2.7, 3, 绳子, P[2] + 1.4, .13, 2, .1)
    return 转
def 水缸(w=250, h=300):
    s = F(w, h, 6201); 形 = [(0, 20), (7, 19), (16, 27), (34, 45), (56, 53), (78, 49), (98, 36), (112, 19), (116, 12)]; cx, 顶 = 92, 176; 转 = 缸(s, cx, 顶, 形, 30, -7, 1, 水=1.)
    环 = (cx - 14, 112); [s.tube([(环[0] + 3 * i, 环[1] + 4), (环[0] + x * .55, 环[1] + 30), 转(x * .9, 5), 转(x * 1.08, 20)], 3.2, 2.8, 绳子, 74 - abs(x) * .3, -.02 * abs(i), .15, twist=4) for i, x in ((-2, -24), (-1, -13), (0, 1), (1, 14), (2, 25))]      # 网口收上去的五股
    s.tube([(cx - 10, -8), (cx - 12, 50), (环[0], 环[1])], 6.6, 6.6, 绳子, 70, .02, .10, twist=8); s.tube([(cx - 3, -8), (cx - 7, 46), (环[0] + 3, 环[1] - 2)], 5.0, 5.0, 绳子, 64, -.10, .10, twist=6.5)
    for i in range(5): s.tube([(环[0] - 7, 环[1] - 9 + i * 4), (环[0], 环[1] - 7 + i * 4), (环[0] + 8, 环[1] - 10 + i * 4)], 4, 4, 绳子, 84 + i * .1, .05 * (i % 2), .1, twist=4)      # 缠了五道
    s.tube([(环[0] + 6, 环[1] + 6), (环[0] + 15, 环[1] + 16), (环[0] + 13, 环[1] + 32), (环[0] + 20, 环[1] + 44)], 3.4, 2.2, 绳子, 86, .02, .2, twist=4)      # 绳头
    x, y = 转(2, 116); [s.tube([(x + i * 3, y - 6), (x + i * 4.2 + 2, y + 6), (x + i * 5.5, y + 13 + 5 * (i % 2))], 2.4, 1.3, 绳子, 50, -.06, .2, twist=3) for i in (-2, -1, 0, 1, 2)]; s.stone(x, y - 1, 7, 4.4, 6, 绳子, 56, .04, 2, .2)
    for q, L in ((-16, 13), (-9, 20), (9, 16), (17, 10)): u, v = 转(q, 108); s.blade(u, v + L * .2, -L, q * .12, 2.4, 苔, 58, .02)      # 缸底挂着的水草
    return s
def 瓢(w=250, h=300):
    """旁边一根细绳串着三只干葫芦：两只剖成了瓢，舀水用"""
    s = F(w, h, 6202); s.tube([(197, -8), (199, 70), (195, 140), (200, 192), (197, 212)], 3.8, 3.2, 绳子, 20, .04, .15, twist=4.4)
    def 葫芦(x, y, k, 角, z, 剖):
        r_ = math.radians(角); c, w_ = math.cos(r_), math.sin(r_); a = (s.X - x) * c + (s.Y - y) * w_; b = -(s.X - x) * w_ + (s.Y - y) * c; q = 笔.spline(np.array([(0, 2), (6, 3.4), (14, 9), (22, 11), (29, 8), (36, 13), (48, 20), (60, 18), (68, 8), (70, 2)], float) * k, .4); r = np.where((b > 0) & (b < 70 * k), np.interp(b, q[:, 0], q[:, 1]), 0); m = np.abs(a) < r
        s.put(m, z + .8 * np.sqrt(np.clip(r * r - a * a, 0, None)), 葫芦皮, .10 * s.nz(20, 30, 5)); s.tint(m & (s.nz(7, 9, 6) > .24), -.10); s.tint(m & (s.nz(5, 5, 7) > .30), .10)
        if 剖: e = ((a - 1 * k) / (15.5 * k)) ** 2 + ((b - 50 * k) / (14.5 * k)) ** 2; f = ((a - 1 * k) / (11.5 * k)) ** 2 + ((b - 31 * k) / (7 * k)) ** 2; s.put((e < 1.22) & m, z + 24 * k, 葫芦皮, .12); s.put(e < 1, z + 25 * k, 笔.黑洞, .0, 0); s.put((e < 1) & (b > (54 + 3 * np.sin(a * .3)) * k), z + 26 * k, 葫芦皮, -.20, 0)
        拴 = (198, y - 5); s.tube([(x, y + 5), ((x + 拴[0]) / 2, y - 3), 拴], 3, 2.8, 绳子, z + 14, .08, .1, twist=3.4); [s.tube([(拴[0] - 5, 拴[1] - 3 + 3 * i), (拴[0], 拴[1] - 1.6 + 3 * i), (拴[0] + 5, 拴[1] - 3.4 + 3 * i)], 3, 3, 绳子, z + 15 + i * .1, .10 - .06 * i, .1, twist=3) for i in range(3)]
        s.tube([(x - 6 * c - 24 * k * w_, y + 25 * k * c - 3 * w_), (x - 26 * k * w_, y + 27 * k * c), (x + 6 * c - 24 * k * w_, y + 25 * k * c + 3 * w_)], 2.6, 2.6, 绳子, z + 20, .06, .1, twist=3)
    葫芦(209, 128, .84, -14, 24, False); 葫芦(186, 160, 1.0, 13, 40, True); 葫芦(207, 198, .78, -9, 30, False); return s
缸泥 = ramp(.046, .096, 20, 40, .150, .420); 绳子 = ramp(.034, .070, 40, 62, .150, .440); 苔 = ramp(.030, .070, 122, 100, .130, .380); 葫芦皮 = ramp(.044, .092, 34, 58, .150, .430); 笔.MATS += [缸泥, 绳子, 苔, 葫芦皮]
def 出(s, 亮, 光, 色='天', 边=1., 沉=.10): 笔.档次.update(自己=亮); a = s.out(光, 6, 边, 色, .40, 沉, keep=4); 笔.档次['自己'] = None; return a
def 晚(a):
    """傍晚叠上去的那层：只有朝太阳的亮边，薄薄一层暖橙，和别的前景一样淡"""
    o = np.zeros_like(a)
    for c, q in zip(笔.EDGE['天'], ((188, 134, 92, 125), (176, 124, 92, 90), (176, 124, 92, 70))): o[(a[..., :3] == c).all(-1) & (a[..., 3] > 0)] = q
    return o
if __name__ == '__main__':
    sys.path.insert(0, str(H.parents[3] / 'cloud_steam/tools')); import swing; 夹.mkdir(parents=True, exist_ok=True); 存 = lambda a, n: (a if isinstance(a, Image.Image) else Image.fromarray(a)).save(夹 / f'{n}.png')
    格 = [出(椰枣树顶((i - 3) / 3 * 1.6), 46, (.42, -.86), 边=1.3) for i in range(7)]; 全 = np.concatenate(格, 1); 存(全, '椰枣树顶_动'); 存(晚(全), '椰枣树顶_动_傍晚'); h, w = 格[0].shape[:2]
    共 = dict(layer='近前', over=['最前', 1], look='new', speed=1.25, part='集市')
    件 = [共 | dict(图='椰枣树顶_动', at=[6826, 616], size=[w, h], ref=6700, fade_y=[310, 420, 452, 540], flat=[False, True], leave=1, cells=7, wind=.42)]
    零 = []; 夜 = []; 期 = 2.9
    for n, f, 多, 晚几成 in (('瓢', 瓢, 2.6, .31), ('水缸', 水缸, 1.4, 0.)): a = 出(f(), 46, (-.62, -.70), 边=1.3); m = a[..., 3] > 0; im, b = swing._bit(a, m, '摆', 0, 多, 晚几成 * 期, gust=.8); 零.append((im, b)); 夜.append(np.where(m[..., None], 晚(a), 0)[b['at'][1]:b['at'][1] + im.shape[0], b['at'][0]:b['at'][0] + im.shape[1]])
    pad = 7; sheet, _, size, hang = swing._pack(零, (a.shape[1], a.shape[0]), pad, 期); e = np.zeros((sheet.height, sheet.width, 4), np.uint8)
    for k, b in zip(夜, hang['bits']): x, y, cw, ch = b['cell']; e[y:y + ch, x:x + cw] = k
    存(sheet, '吊水缸_动'); 存(e, '吊水缸_动_傍晚'); 件.append(共 | dict(图='吊水缸_动', at=[9465 - pad, 302], size=list(size), ref=9280, fade_y=[330, 440, 480, 590], flat=[True, False], leave=-1, sheet=list(sheet.size), hang=hang))
    (夹 / '位置.json').write_text(json.dumps({'_说明': 'tools/sand_town/前景/桥头两件.py 出的，别手改。cloud_steam/tools/jing_make.py 读，傍晚那张同名 _傍晚', '件': 件}, ensure_ascii=False, indent=1) + '\n'); print([(q['图'], q['at'], q['size'], q.get('sheet')) for q in 件])
