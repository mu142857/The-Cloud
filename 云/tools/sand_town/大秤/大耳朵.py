"""凉沟木楼梯上的大耳朵：一根铁管盘成壳，外头那一圈伸出去就是脖子，顶着一朵又薄又大的喇叭花。没有眼睛。
  python3 -B 大耳朵.py 看 | 交   → art/sand_town/大耳朵/
板子 270×240，左上角 = 沟坐标 (1080,1660) = 镇坐标 (6520,-1785)。"""
import 底; from 底 import *; import json, subprocess, functools
存 = CLOUD / 'art/sand_town/大耳朵'; 试 = Path('/private/tmp/claude-501/s/328603083960/scratchpad/秤'); 宽_, 高_ = 270, 240; 镜 = (1000, 1660)
# 沟里的光：右边那道亮口照过来，四周是绿的。漆还是那身黑漆，只是受光的面偏橄榄，底下反上来的是叶子的绿
膜, 藤料 = np.zeros((7, 3)) + 9, np.zeros((7, 3)) + 11; MATS += [膜, 藤料]
底.R[id(漆)] = ramp9([(.190, .022, 24), (.222, .024, 28), (.262, .026, 40), (.318, .030, 62), (.395, .040, 88), (.510, .058, 104)])
底.暖[id(漆)] = ramp9([(.200, .024, 50), (.236, .030, 80), (.284, .040, 105), (.340, .050, 118), (.410, .058, 124)])
底.R[id(膜)] = ramp9([(.215, .040, 24), (.285, .062, 30), (.370, .084, 40), (.470, .098, 54), (.590, .104, 70), (.730, .100, 88), (.860, .076, 102)])
底.R[id(藤料)] = ramp9([(.200, .030, 90), (.265, .044, 110), (.345, .060, 122), (.445, .076, 120), (.580, .090, 112)])
底.R[id(陶)] = ramp9([(.205, .040, 28), (.275, .056, 34), (.355, .070, 40), (.455, .080, 48), (.590, .080, 60)])
底.亮边[:] = [np.array(c, np.uint8) for c in ((240, 240, 192), (190, 188, 122), (122, 122, 76))]
心 = np.array((172., 137.)); 瓣数 = 11; 级 = lambda x: 230 - 9.2 * np.floor((x - 99) / 10.1); 坡 = lambda x: 230 - 9.2 * (x - 104) / 10.1
阶 = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
def 足(s, 波=0.):
    """趴在楼梯上的那片脚：底下照着台阶一级一级搭下去，前头圆，后头收成一条尾巴。"""
    x0, x1 = 112., 236.; u = (s.X - x0) / (x1 - x0); 厚 = 20 * np.clip(u / .10, 0, 1) ** .5 * np.clip((1 - u) / .55, 0, 1) ** .7 + .8 * np.sin(s.X / 9 - 波 * 2 * math.pi) * (u < .8); 顶 = 坡(s.X) - 厚 - 2; 格 = np.mod(s.X - 99, 10.1) / 10.1; 垂 = (5.2 + 1.6 * np.sin(np.floor((s.X - 99) / 10.1) * 2.3)) * np.sin(math.pi * np.clip(格 * 1.12 - .02, 0, 1)) ** .55 * np.clip((1 - u) / .25, .3, 1); m = (u > 0) & (u < 1) & (s.Y > 顶) & (s.Y < 级(s.X) + 1 + 垂)
    k = np.clip((s.Y - 顶) / np.maximum(厚 + 4, 1), 0, 1); s.put(m, 8 + 9 * np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)) - 3 * k, 漆, -.02); l = s.X * .74 - s.Y * .67; 褶 = np.mod(l + 1.5 * k, 8.5); s.tint(m & (褶 < 1.5), -.13); s.tint(m & (褶 > 5.5) & (k < .5), .07); s.tint(m & (k > .72), -.06); s.tint(m & (s.Y > 级(s.X) - .5) & (s.Y < 级(s.X) + 1), .14); s.tint(m & (s.Y > 级(s.X) + 1), -.05); s.E[m & (s.Y > 级(s.X) - 10)] = 0
def 壳(s, 气=0., 起=-90.):
    """盘三圈，越往外越粗。返回最外头那一圈的头在哪，脖子从那儿接着走，是同一根。"""
    P = [];
    for k in np.linspace(0, 1, 30): a = math.radians(起 + 900 * (1 - k)); r = (2.5 + 23.5 * k ** .85) * (1 + .018 * 气); P.append((心[0] + r * math.cos(a), 心[1] + r * .94 * math.sin(a), k))
    n = len(P); s.put(np.hypot(s.X - 心[0], s.Y - 心[1]) < 17, 34, 漆, -.12)
    for i in range(n - 1):      # 里头的圈往外鼓，盖着外头的圈
        k = P[i][2]; w = 6 + 11.5 * k; s.tube([P[i][:2], P[i + 1][:2]], w, w + .4, 漆, 38 - 15 * k, .03 - .05 * (1 - k))
    q = np.array([p[:2] for p in P]); v = np.linspace(0, n - 1, 420); q = np.stack([np.interp(v, np.arange(n), q[:, j]) for j in (0, 1)], 1); K = v / (n - 1); d = np.hypot(s.X[..., None] - q[:, 0], s.Y[..., None] - q[:, 1]) - (3 + 5.75 * K); i = d.argmin(-1); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; 里 = (d.min(-1) < .3) & (s.M == MATS_(漆)) & (s.Z > 20)
    s.tint(里 & (np.mod(L[i], 21) < 1.3), -.17); s.tint(里 & (np.mod(L[i], 21) > 1.3) & (np.mod(L[i], 21) < 3), .09)      # 一节一节的接缝
    for a in (62, 116, 204, 262): j = int(np.abs(L - a).argmin()) if a < L[-1] else -1; s.stone(*(q[j] if j >= 0 else q[-6]), 1.2, 1.2, 1, 白铁, 44, .12, 2, 0)
    s.stone(*心, 4.2, 4, 2, 黄铜, 41, .02, 2, 0); s.stone(*心, 1.7, 1.7, 1, 黑洞, 46, 0, 2, 0)
    e = (q[i] - 心); e = e / np.maximum(np.hypot(e[..., 0], e[..., 1]), 1)[..., None]; 横 = ((s.X - q[i][..., 0]) * e[..., 0] + (s.Y - q[i][..., 1]) * e[..., 1]) / (3 + 5.75 * K[i]); 迎 = e[..., 0] * .68 - e[..., 1] * .72; s.tint(里 & (横 < -.55), -.16); s.tint(里 & (横 > .1) & (横 < .72), .17 * np.clip(迎 + .25, 0, 1.1)); s.tint(里 & (横 > .2), -.05 * (迎 < -.4))      # 每一圈的肩膀吃光，两圈挨着的缝压暗
    补 = 里 & (np.abs(s.X - 心[0] - 19) < 8) & (np.abs(s.Y - 心[1] - 10) < 6.5) & (K[i] > .62); s.put(补, s.Z + .6, 锈铁, .03); 掉漆(s, 里 & ~补, .55, 3); return P
def 裙(s, 波=0.):
    """脚上翻起来的一道厚边，裹着壳的下半边：壳是坐进去的，不是搁在上头的。"""
    Q = [(133, 184), (143, 173), (152, 167), (166, 165), (180, 160), (191, 151), (199, 139), (207, 131), (218, 124)]; Q = [(x, y + .7 * math.sin(i * 1.3 - 波 * 2 * math.pi)) for i, (x, y) in enumerate(Q)]; m = s.tube(Q[:5], 5, 13, 漆, 30, .02) | s.tube(Q[4:], 13, 4, 漆, 30, .02); l = s.X * .8 - s.Y * .6; m &= s.Z > 29; s.tint(m & (np.mod(l + 2 * np.sin(s.Y / 5), 7) < 1.3), -.15); s.tint(m & (np.mod(l, 7) > 4.5), .06)
def 鞍(s):
    for x in (143., 211.):      # 两道铁箍把壳扣在脚上
        y = float(坡(np.array(x))); 有 = s.M >= 0; s.tube([(x - 7, y - 19), (x + 1, y - 10), (x + 6, y - 1)], 3.4, 3, 锈铁, 38, .02); s.cut(~有); s.stone(x + 1, y - 10, 1.2, 1.2, 1, 白铁, 45, .1, 2, 0)
# 三个架势：朝下听、甩过来的半道、朝上听姥姥家。脖子的拐点、花根、花朝哪、口正不正
架 = [([(152, 107), (133, 108), (121, 120)], (117, 131), 122., .46), ([(151, 107), (133, 104), (121, 100)], (111, 97), 205., .60), ([(150, 107), (134, 100), (130, 82)], (139, 68), 306., .46)]
def 势(k):
    k = float(np.clip(k, -.12, 2.12)); w = [(k - 1) * (k - 2) / 2, -k * (k - 2), k * (k - 1) / 2]; g = lambda f: sum(q * np.array(f(a), float) for q, a in zip(w, 架)); return [tuple(p) for p in g(lambda a: a[0])], tuple(g(lambda a: a[1])), float(g(lambda a: a[2])), float(g(lambda a: a[3]))
def 脖子(s, P, 根, 圈):
    Q = [圈[-3][:2], 圈[-1][:2]] + P + [根]; s.tube(Q, 17.6, 8.5, 漆, 23.2, .03, pw=.8); q = np.array(spline(Q))[:, :2]; v = np.linspace(0, len(q) - 1, 260); q = np.stack([np.interp(v, np.arange(len(q)), q[:, j]) for j in (0, 1)], 1); d = np.hypot(s.X[..., None] - q[:, 0], s.Y[..., None] - q[:, 1]); i = d.argmin(-1); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; l = L[i]; m = (d.min(-1) < 8.8 - 4.4 * i / 260) & (s.M == MATS_(漆)) & (l > 22) & (s.Z > 20)
    s.tint(m & (np.mod(l, 5) < 1.4), -.17); s.tint(m & (np.mod(l, 5) > 2.6), .07)
    for a in (22, L[-1] - 3): b = (np.abs(l - a) < 1.7) & (d.min(-1) < 9.6 - 4.4 * i / 260); s.put(b, 36, 锈铁, .10)
def 大花(s, c, 朝, r, 扁, 相=0., 抖=.02, z=34, 张=1.):
    """薄的：越靠边越透光。一褶亮一褶暗，褶尖上一根铁骨。边上的抖是一圈一圈跑的。"""
    r = r * (.66 + .34 * 张); 扁 = 扁 * (.78 + .22 * 张); 深 = 47 - 11 * 张; a = math.radians(朝); f = np.array((math.cos(a), math.sin(a))); n = np.array((-f[1], f[0])); 长_ = 深 * math.sqrt(1 - 扁 ** 2); o = np.array(c) + f * 长_; dx, dy = s.X - c[0], s.Y - c[1]; p, q = dx * f[0] + dy * f[1], dx * n[0] + dy * n[1]
    u = np.clip(p / 长_, 0, 1); w = 4.6 + (r * .97 - 4.6) * u ** (1.5 + 1.0 * 张); 筒 = (p > -1) & (p < 长_ + 1) & (np.abs(q) < w); k = np.clip(q / w, -1, 1); 褶 = np.mod(np.arcsin(k) * 瓣数 / math.pi + .5, 1); s.put(筒 & (u < .52), z + 5 * np.sqrt(1 - k ** 2), 漆, .04); s.put(筒 & (u >= .52), z + 3 + 3 * np.sqrt(1 - k ** 2), 膜, -.08); s.T[筒] += np.where(褶 < .5, .05, -.08)[筒]; s.tint(筒 & (np.abs(u - .52) < .03), -.15); s.tint(筒 & (np.abs(褶 - .5) < .09) & (u > .1), .08)
    P, Q = (s.X - o[0]) * f[0] + (s.Y - o[1]) * f[1], (s.X - o[0]) * n[0] + (s.Y - o[1]) * n[1]; th = np.arctan2(P / 扁, Q); rho = np.hypot(P / 扁, Q) / r; t2 = 2 * math.pi
    φ = np.mod(th / t2 * 瓣数 + .06 * np.sin(th * 2 + 1), 1); 尖 = 1 - np.abs(2 * φ - 1); 口 = .90 + (.06 + .09 * 张) * 尖 ** .7 + .03 * np.sin(th * 2 + 1) + 抖 * (np.sin(th * 5 - 相 * t2) + .6 * np.sin(th * 8 + 相 * 2 * t2)); 内 = rho < 口
    s.cut(内); 光向 = np.array((.70, -.72)); 向 = ((s.X - o[0]) * 光向[0] + (s.Y - o[1]) * 光向[1]) / r; 透 = 阶(.42, .98, rho); 面 = np.where(φ < .5, .12, -.12) * 阶(.22, .6, rho)
    s.put(内, z + 8 + 3 * rho, 膜, -.17); s.T[内] += (.62 * (.62 + .38 * 张) * 透 * (.74 + .5 * np.clip(向, -.7, 1)) + 面 + .05 * s.nz(9, 6, 5))[内]
    s.tint(内 & (尖 < .10) & (rho > .30), -.12); s.tint(内 & (尖 > .93) & (rho > .34) & (rho < .92), -.17); 沿 = 内 & (rho > 口 - 1.3 / r / np.maximum(np.hypot(np.sin(th) * 扁, np.cos(th)), .4)); s.tint(沿, .16)
    s.tint(内 & (np.abs(rho - .62) < .022 + .008 / 扁), -.07); 补 = 内 & (φ > .12) & (φ < .86) & (np.floor(np.mod(th / t2, 1) * 瓣数) == 3) & (rho > .52) & (rho < .80); s.tint(补, -.13)
    s.put(内 & (rho < .40) & (rho > .25) & (s.nz(5, 4, 8) > -.05), s.Z, 锈铁, .03); g = np.hypot((P + 长_ * .12) / 扁, Q) / r; s.tint(内 & (g < .30) & (g > .23), .12); 喉 = 内 & (g < .235); s.cut(喉); s.put(喉, z + 4, 黑洞, 0)
def 只(k, 相=0., 抖=.02, 偏=0., 探=0., 气=0., 波=0., 张=0., 直=0.):
    """张：花瓣 0 半收 1 张开。直：管子绷多直。k：0 朝下，2 朝上。偏：花口多转几度。探：往听见的那边伸几像素。"""
    P, 根, 朝, 扁 = 势(k); a = math.radians(朝 + 偏); d = np.array((math.cos(a), math.sin(a))) * 探; P = [tuple(np.array(p) + d * j) for p, j in zip(P, (.2, .5, .85))]; 根 = tuple(np.array(根) + d); 头 = 心 + (-4, -26); P = [tuple(np.array(p) * (1 - 直 * .55) + (头 + (np.array(根) - 头) * j) * 直 * .55) for p, j in zip(P, (.3, .62, .88))]; s = F(宽_, 高_, 71); 足(s, 波); 圈 = 壳(s, 气); 裙(s, 波); 脖子(s, P, 根, 圈); 鞍(s); 大花(s, 根, 朝 + 偏, 39, 扁, 相, 抖, 张=张); return 照(s, 光=(.68, -.66, .20), 底=.12, 亮=.60, 天=.15, 反=.26, 边=1.15)
def 平身(s, 地, 起=-90., 尾=62., 瘫=0., 抱=0.):
    """脚放平了的身子：脚、壳、翻起来裹着壳的厚边。头朝左。"""
    c = 心[0]; X0_, X1_ = c - 56, c + 尾; u = (s.X - X0_) / (X1_ - X0_); 厚 = (17 - 3 * 瘫) * np.clip(u / .12, 0, 1) ** .5 * np.clip((1 - u) / .5, 0, 1) ** .8 + .8 * np.sin(s.X / 8); k = np.clip((s.Y - 地 + 厚) / np.maximum(厚, 1), 0, 1); m = (u > 0) & (u < 1) & (s.Y > 地 - 厚) & (s.Y < 地 + .5 + 抱 * (7.5 * np.abs(np.sin(s.X / 4.6 + .4 * np.sin(s.X / 11))) ** .6 - 2)); s.put(m, 8 + 9 * np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)) - 3 * k, 漆, -.02); s.tint(m & (np.mod(s.X + 2 * k, 8.5) < 1.5), -.13); s.tint(m & (k > .72), -.06); s.E[m & (s.Y > 地 - 5)] = 0
    圈 = 壳(s, 0, 起); g = 地 - 4; f = 尾 / 62; Q = [(c - 47, g - 1), (c - 37, g - 6), (c - 24, g - 9), (c - 8, g - 4), (c + 10, g - 5), (c + 24 * f, g - 10), (c + 33 * f, g - 6), (c + 44 * f, g + 1)]; w = s.tube(Q[:5], 5, 13, 漆, 31, .02) | s.tube(Q[4:], 13, 5, 漆, 31, .02); s.cut(w & (s.Y > 地 + .5) & (抱 == 0)); s.tint(w & (np.mod(s.X * .95 + s.Y * .3, 7) < 1.3) & (s.Z > 30), -.15); return 圈
def 爬(相=0., 抖=.03):
    """顺着藤爬下来，花口张到最大，往响的那只缸上凑。平着堆好，整只往下转 90 度再打光。出 310×284 的大画布，心 落在沟坐标 (1206,1920)。"""
    global 心; 旧 = 心; 心 = np.array((150., 130.)); s = F(宽_, 高_, 73); 圈 = 平身(s, 169, 尾=44., 抱=1.); 根 = (117, 91); 脖子(s, [(138, 98), (130, 93), (124, 91)], 根, 圈); 大花(s, 根, 180., 37, .42, 相, 抖, 张=1.); t = 底.转(s, -90, tuple(心), (0, 0)); o = 照(t, 光=(.68, -.66, .20), 底=.12, 亮=.60, 天=.15, 反=.26, 边=1.15); 心 = 旧; return o
def 藤(o, x0, y0, x1, y1):
    """它吊着的那根老藤，两股拧着，被压得直直的，上头搭在崖沿。"""
    s = F(480, 300, 74); P = [(x0 - 14, y0 - 1), (x0 - 4, y0), (x0, y0 + 10), (x0 + 1, (y0 + y1) / 2), (x1, y1)]; s.tube(P, 4.4, 3, 藤料, 10, .0, twist=6)
    for i, (y, d) in enumerate(((y0 + 14, 1), (y0 + 31, -1), (y1 - 34, 1), (y1 - 18, -1), (y1 - 8, 1))): s.stone(x0 + d * 4.4, y, 4.2, 2.8, 1, 藤料, 12, .16, 2, .3, i)
    a = 照(s, 光=(.68, -.66, .20), 边=1.1)[:o.size[1]]; o.alpha_composite(Image.fromarray(a))
def 套(相=0., 抖=.02):
    """清掉以后：趴在水帘台上，花口整个扣在响着的缸上，拔不出来，褶子垂下来。板子左上角换成沟坐标 (1060,1820)，台面 y=210。"""
    global 心; 旧 = 心; 心 = np.array((190., 174.)); s = F(宽_, 高_, 72); 地 = 210
    圈 = 平身(s, 地, 起=-62., 瘫=1.)
    根 = (106, 145); 脖子(s, [(176, 134), (144, 119), (115, 124)], 根, 圈)
    y, x = s.Y, s.X - 106; 缸宽 = np.interp(y, [170, 174, 182, 192, 202, 210], [11, 10, 15, 17, 14, 10]); 缸 = (np.abs(x) < 缸宽) & (y > 170) & (y < 地 + .5); s.put(缸, 20 + 8 * np.sqrt(np.clip(1 - (x / 缸宽) ** 2, 0, 1)), 陶, .02); s.tint(缸 & (np.abs(y - 200) < .8), -.10)
    w = np.interp(y, [143, 150, 160, 168, 174, 184, 197], [4.6, 6, 11, 18, 20.5, 22, 27]); k = np.clip(x / w, -1, 1); n = 8; φ = np.mod(np.arcsin(k) * n / math.pi + .5 + .05 * np.sin(y / 6), 1); 尖 = 1 - np.abs(2 * φ - 1); 边 = 189 + 5 * 尖 ** .7 + 2.4 * np.sin(k * 2.6 + .6) + 40 * 抖 * np.sin(k * 7 - 相 * 2 * math.pi); 罩 = (np.abs(x) < w) & (y > 143) & (y < 边)
    s.put(罩, 40 + 6 * np.sqrt(1 - k ** 2), 膜, -.12); t = 阶(158, 194, y); s.T[罩] += (.50 * t * (.62 + .42 * k) + np.where(φ < .5, .11, -.11) * 阶(150, 170, y) + .05 * s.nz(9, 6, 5))[罩]
    s.tint(罩 & (np.abs(x) < 缸宽 + 1) & (y > 170), -.15); s.tint(罩 & (np.abs(y - 170.5) < 1) & (np.abs(x) < 15), .12)      # 隔着花瓣看得见缸的影子，缸口那儿绷出一道棱
    s.tint(罩 & (尖 > .93) & (y > 156) & (y < 边 - 3), -.15); s.tint(罩 & (y > 边 - 1.3), .15); s.put(罩 & (y < 151) & (s.nz(5, 4, 8) > -.05), s.Z, 锈铁, .03); o = 照(s, 光=(.68, -.66, .20), 底=.12, 亮=.60, 天=.15, 反=.26, 边=1.15); 心 = 旧; return o
@functools.lru_cache(None)
def 下底(): f = 试 / '耳底下.png'; subprocess.run([sys.executable, '-B', 'tools/lianggou_look.py', str(f), '1000', '1830'], cwd=STEAM, check=True, stdout=subprocess.DEVNULL); return Image.open(f).convert('RGBA')
def 水帘台(a, 她=(60, 200), 位=(60, -10), 吊=False):
    o = 下底().copy(); 吊 and 藤(o, 246, 70, 244, 199); 吊 and 缸在(o); c = Image.new('RGBA', o.size); c.paste(Image.fromarray(a), 位); o.alpha_composite(c); 她 and 章(o, *她); return o.convert('RGB')
def 缸在(o):      # 响着的那只空缸，和套着的那只同一只、同一个地方
    s = F(480, 270, 72); y, x = s.Y, s.X - 166; w = np.interp(y, [160, 162, 164, 172, 182, 192, 200], [12, 12, 10, 15, 17, 14, 10]); m = (np.abs(x) < w) & (y > 160) & (y < 200.5); s.put(m, 20 + 8 * np.sqrt(np.clip(1 - (x / w) ** 2, 0, 1)), 陶, .02); s.tint(m & (y < 162), .14); s.tint(m & (np.abs(y - 190) < .8), -.10); o.alpha_composite(Image.fromarray(照(s, 光=(.68, -.66, .20), 底=.12, 亮=.60, 天=.15, 反=.26, 边=1.15)))
@functools.lru_cache(None)
def 底片(): f = 试 / '耳底.png'; subprocess.run([sys.executable, '-B', 'tools/lianggou_look.py', str(f), *map(str, 镜)], cwd=STEAM, check=True, stdout=subprocess.DEVNULL); return Image.open(f).convert('RGBA')
sys.path.insert(0, str(CLOUD / 'art/sand_town/主角/_design'))
@functools.lru_cache(None)
def 她图(帧):
    import hide_sim as HS
    h = HS.Hero(lambda x, y: y >= 200, 100, 199, 1); [h.step(1 / 60) for _ in range(30)]; return [np.array(h.paint(.1)) for _ in range(帧 + 1)][-1]
def 章(o, x, y, 帧=0): c = Image.new('RGBA', o.size); c.paste(Image.fromarray(她图(帧)), (x - 92, y - 100)); o.alpha_composite(c)
def 压板(o):
    a = np.array(o); b = a.copy()
    for i in range(2, 12):
        x, y = int(round(80 + 99 + 10.1 * i)), int(round(230 - 9.2 * i)); q = a[y - 1:y + 5, x:x + 20]; w = (q[..., :3].astype(int).sum(-1) < 250) | ((q[..., 0].astype(int) - q[..., 2] > 60) & (np.arange(6)[:, None] < 2)); t = b[y:y + 6, x:x + 20]; t[w] = q[w]
    return Image.fromarray(b)
def 摆(a, 她=(150, 240), 帧=0): o = 压板(底片()); c = Image.new('RGBA', o.size); c.paste(Image.fromarray(a), (80, 0)); o.alpha_composite(c); 她 and 章(o, *她, 帧); return o.convert('RGB')
def 上下(上图, 下图):      # 两屏叠成一张高的：上屏从沟 1660 起，下屏从 1830 起
    o = Image.new('RGB', (480, 440)); o.paste(上图, (0, 0)); o.paste(下图.crop((0, 100, 480, 270)), (0, 270)); return o
def 静图们():
    空 = 底片().copy(); 章(空, 219, 203); return [摆(只(0)), 摆(只(0, 张=1, 直=1, 探=9, 偏=-9)), 摆(只(2, 张=1, 直=1, 探=4)), 水帘台(爬(), 位=(206 - 150 - 60, 90 - 130 - 30), 吊=True), 水帘台(套()), 上下(空.convert('RGB'), 水帘台(套(), 她=None))]
def 补色(P):      # 动图只有 255 色：花瓣、漆、亮边占的地方小，会被挤掉，先垫几块进去
    色 = [tuple(int(v) for v in c) for q in (膜, 漆, 锈铁, 藤料) for c in 底.R[id(q)]] + [tuple(int(v) for v in c) for c in 底.亮边] + [(255, 214, 120)]
    for i, c in enumerate(色): P.paste(c, (i % 20 * 24, i // 20 * 90, i % 20 * 24 + 24, i // 20 * 90 + 90))
def 键_(t, K):
    for (a, x), (b, y) in zip(K, K[1:]):
        if t <= b: return x + (y - x) * float(阶(a, b, t))
    return K[-1][1]
一圈 = 7.0
def 演(t):
    """7 秒一圈：朝下 4 秒（1.7 秒听见「嗒」一声，猛地探过去，没有第二声，慢慢缩回来），朝上 3 秒。转头先往反方向收一点，到了冲过头再回来。"""
    k = 键_(t, [(0, 0), (3.5, 0), (3.65, -.10), (4.1, 2.10), (4.35, 1.96), (4.55, 2), (6.4, 2), (6.52, 2.08), (6.9, -.08), (7, 0)]); 听 = 键_(t, [(0, 0), (1.7, 0), (1.8, 1), (2.3, 1), (3.0, 0), (7, 0)])
    上听 = 键_(t, [(0, 0), (4.1, 0), (4.3, 1), (6.1, 1), (6.4, 0), (7, 0)])
    偏 = 5 * math.sin(2 * math.pi * t / 3.5) * (1 - 听) * (k < .2) + 6 * math.sin(2 * math.pi * (t - 4.55) / 1.85) * (4.55 < t < 6.4) - 9 * 听; 颤 = .030 * math.exp(-max(t - 1.8, 0) * 1.6) * (t >= 1.8) + .030 * math.exp(-max(t - 4.1, 0) * 3) * (t >= 4.1)
    return dict(k=k, 相=t * 10 / 7 * 2, 抖=.016 + 颤, 偏=偏, 探=9 * 听 + 4 * 上听, 气=math.sin(2 * math.pi * t / 3.5), 波=t / 7, 张=max(听, 上听), 直=max(听, 上听))
if __name__ == '__main__' and sys.argv[1] == '交':
    存.mkdir(parents=True, exist_ok=True); A = [只(**演(i / 10)) for i in range(70)]; L = [摆(a, 帧=int(i / 2) % 6) for i, a in enumerate(A)]; P = Image.new('RGB', (480, 270 * 4)); [P.paste(L[i], (0, 270 * j)) for j, i in enumerate((0, 20, 41, 55))]; 补色(P); P = P.quantize(255, dither=0); G = [q.resize((960, 540), 0).quantize(palette=P, dither=0) for q in L]
    G[0].save(存 / '大耳朵_一圈_7秒.gif', save_all=True, append_images=G[1:], duration=100, loop=0, disposal=1); L2 = 静图们(); 名 = ('1_朝下_没听见', '2_朝下_听见了', '3_朝上_听见了', '4_顺藤爬下来', '5_扣在缸上', '6_清掉以后_上下两层')
    for f in 存.glob('*.png'): f.unlink()
    for n, q in zip(名, L2): q.save(存 / f'{n}.png')
    灰 = Image.new('RGB', (1448, 544)); [灰.paste(q.crop((0, q.height - 270, 480, q.height)).convert('L').resize((120, 68), Image.BOX).resize((480, 270), 0).convert('RGB'), (i % 3 * 484, i // 3 * 274)) for i, q in enumerate(L2)]; 灰.save(存 / '去色_缩到四分之一.png')
    q = Image.new('RGB', (1448, 1636)); [q.paste(L[i].crop((120, 0, 420, 270)).resize((480, 432), 0), (j % 3 * 484, j // 3 * 408)) for j, i in enumerate((0, 16, 18, 26, 36, 38, 40, 42, 52, 66, 68, 69))]; q.save(试 / '耳格.png')
if __name__ == '__main__' and sys.argv[1] == '看':
    L = 静图们(); o = Image.new('RGB', (1448, 1230)); [o.paste(q.crop((0, 0, 480, 270)).resize((720, 405), 0), (i % 2 * 724, i // 2 * 409)) for i, q in enumerate(L)]; o.save(试 / '耳.png')
    o = Image.new('RGB', (1448, 1300)); [o.paste(q.crop(b).resize((720, 640), 0), (i % 2 * 724, i // 2 * 644)) for i, (q, b) in enumerate(((L[0], (140, 90, 320, 250)), (L[1], (140, 90, 320, 250)), (L[3], (110, 45, 290, 205)), (L[4], (130, 60, 310, 220))))]; o.save(试 / '耳大.png')
