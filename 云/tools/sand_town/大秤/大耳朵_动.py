"""大耳朵走动的：顺藤爬下来、扣在缸上拔不出来。身子沿一条线铺（楼梯 → 藤 → 水帘台），坐标全用沟坐标。
  python3 -B 大耳朵_动.py 看 爬|拔 秒 秒 …  → 草稿    |  交 爬|拔  → art/sand_town/大耳朵/"""
import 大耳朵 as E_; from 大耳朵 import *
板宽, 板高, 板心 = 250, 240, np.array((150., 118.)); J = np.array((1246., 1834.)); 台 = 2030.; 缸x = 1166.; 光组 = dict(光=(.68, -.66, .20), 底=.12, 亮=.60, 天=.15, 反=.26, 边=1.15)
向 = lambda a: np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))
坡向 = np.array((-10.1, 9.2)) / math.hypot(10.1, 9.2); 坡角 = math.degrees(math.atan2(坡向[1], 坡向[0]))
# ------------------------------------------------ 身子
@functools.lru_cache(None)
def 壳板(): 旧 = E_.心; E_.心 = 板心.copy(); s = F(板宽, 板高, 71); 圈 = 壳(s); E_.心 = 旧; return s, 圈
def 体(线, 贴梯, 壳心, 滚, 根, 朝, 扁=.45, 张=1., 抖=.02, 相=0., 直=0., 换=0., 罩_=None, 原=None, 垂脖=0., 顺=0.):
    """线：脚底那条线，头在前。贴梯：哪些点踩着楼梯。滚：壳转几度。换：脚的波走到哪。出图和图的左上角（沟坐标）。"""
    原 = np.round(np.asarray(壳心)) - 板心 if 原 is None else np.asarray(原, float); s = F(板宽, 板高, 71); q = np.asarray(线) - 原; d = np.gradient(q, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; 法 = np.stack([d[:, 1] * -1, d[:, 0]], 1) * -1      # d 朝尾巴；法朝壳那边
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; L = l[-1]; D = (s.X[..., None] - q[:, 0]) ** 2 + (s.Y[..., None] - q[:, 1]) ** 2; i = D.argmin(-1); h = (s.X - q[i, 0]) * 法[i, 0] + (s.Y - q[i, 1]) * 法[i, 1]; 沿 = (s.X - q[i, 0]) * d[i, 0] + (s.Y - q[i, 1]) * d[i, 1]; u = l[i] / L; 内 = (i > 0) & (i < len(q) - 1) | (np.abs(沿) < .8); l_ = l[i]
    厚 = 19 * np.clip(u / .11, 0, 1) ** .5 * np.clip((1 - u) / .5, 0, 1) ** .75 + .9 * np.sin(l_ / 8 - 换); X_ = s.X + 原[0] - 1080; Y_ = s.Y + 原[1] - 1660; 梯 = np.asarray(贴梯)[i]; 格 = np.mod(X_ - 99, 10.1) / 10.1
    抱 = 5.5 * np.abs(np.sin(l_ / 9.2 - 换 / 2)) ** .6 - 1; 平 = (原[1] + s.Y > 台 - 12); 底线 = np.where(平, .5, 抱); 挨 = np.where(梯, Y_ < 级(X_) + 1 + (5 + 1.6 * np.sin(np.floor((X_ - 99) / 10.1) * 2.3)) * np.sin(math.pi * np.clip(格 * 1.12 - .02, 0, 1)) ** .55 * np.clip((1 - u) / .25, .3, 1), h > -底线) & (s.Y + 原[1] < 台 + .5); m = 内 & (h < 厚) & 挨 & (h > -14)
    k = np.clip(1 - h / np.maximum(厚, 1), 0, 1); s.put(m, 8 + 9 * np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)) - 3 * k, 漆, -.02); s.tint(m & (np.mod(l_ + 2 * k, 8.5) < 1.5), -.13); s.tint(m & (np.mod(l_, 8.5) > 5.5) & (k < .5), .06); s.tint(m & (k > .72), -.06); s.E[m & (k > .7)] = 0
    点_ = lambda a, b: tuple(np.array([np.interp(a * L, l, q[:, j]) + b * np.interp(a * L, l, 法[:, j]) for j in (0, 1)])); 裙_ = [点_(a, b + .8 * math.sin(换 + a * 9)) for a, b in ((.08, 6), (.16, 10), (.27, 13), (.41, 9), (.56, 9), (.68, 14), (.76, 10), (.86, 4))]; w = s.tube(裙_[:5], 5, 13, 漆, 31, .02) | s.tube(裙_[4:], 13, 5, 漆, 31, .02); s.cut(w & (s.Y + 原[1] > 台 + .5)); s.tint(w & (np.mod(l_, 7) < 1.3) & (s.Z > 30), -.15); s.tint(w & (np.mod(l_, 7) > 4.5) & (s.Z > 30), .05)
    for a in (.22, .82):
        有 = s.M >= 0; s.tube([点_(a, 20), 点_(a + .02, 9), 点_(a + .01, -1)], 3.4, 3, 锈铁, 38, .02); s.cut(~有); s.stone(*点_(a + .02, 9), 1.2, 1.2, 1, 白铁, 45, .1, 2, 0)
    g, 圈 = 壳板(); 挪 = np.round(np.asarray(壳心) - 原 - 板心); o = 底.转(g, 滚, tuple(板心), tuple(挪)); 截 = (slice(底.上, 底.上 + 板高), slice(底.左, 底.左 + 板宽)); oZ, oM, oT = o.Z[截], o.M[截], o.T[截]; m = (oM >= 0) & (oZ >= s.Z) & (s.Y + 原[1] < 台 + .5); s.Z[m], s.M[m], s.T[m] = oZ[m], oM[m], oT[m]; s.E[m] = 1; 圈 = [底.点(p[:2], 滚, tuple(板心), tuple(挪)) for p in 圈]
    根 = np.asarray(根, float) - 原; 口, e = np.array(圈[-1]), np.array(圈[-1]) - 圈[-4]; e /= np.hypot(*e); 远 = np.hypot(*(根 - 口)); f = 向(朝); 朝它 = (根 - 口) / max(远, 1); 松 = 1 - .8 * 直; e = e * (1 - 顺) + 朝它 * 顺; e /= np.hypot(*e); f = f * (1 - 直) + 朝它 * 直; f /= np.hypot(*f); P = [口 + e * 远 * .36 * 松 + (根 - 口) * .30 * 直, (口 + 根) / 2 + (根 - 口) * .12 * 直 + e * 远 * .16 * 松 - f * 远 * .22 * 松 + np.array((0, 垂脖)), 根 - f * 远 * (.10 + .20 * 松)]; 脖子(s, [tuple(p) for p in P], tuple(根), 圈)
    if 罩_ is None: 大花(s, tuple(根), 朝, 38, 扁, 相, 抖, 张=张)
    else: 扣(s, 原, 根, **罩_)
    return 照(s, **光组), np.round(原).astype(int)
def 扣(s, 原, 根, 紧=0., 相=0., 抖=.02, 末=1., 缸歪=0., 鼓=0.):
    """花口扣在缸上。紧：越吸越紧。末：最后一片花瓣，0 还翘着，1 垂下来了。"""
    x0, 地 = 缸x - 原[0], 台 - 原[1]; y, x = s.Y - (地 - 210), s.X - x0 - 缸歪 * (地 - s.Y) / 40; 缸宽 = np.interp(y, [170, 174, 182, 192, 202, 210], [11, 10, 15, 17, 14, 10]); 缸 = (np.abs(x) < 缸宽) & (y > 170) & (y < 210.5); s.put(缸, 20 + 8 * np.sqrt(np.clip(1 - (x / 缸宽) ** 2, 0, 1)), 陶, .02); s.tint(缸 & (np.abs(y - 200) < .8), -.10)
    顶 = 根[1] - (地 - 210); a = np.clip((170 - y) / (170 - 顶), 0, 1); x = x - (根[0] - x0) * a ** 1.4; yy = np.where(y < 170, 170 - a * 27, y); w = np.interp(yy, [143, 150, 160, 168, 174, 184, 197], [4.6, 6, 11, 18, 20.5, 22, 27]); w = w * (1 - 紧 * np.interp(yy, [150, 165, 172, 184, 197], [.10, .22, .12, .17, .30]) + .10 * 鼓); k = np.clip(x / w, -1, 1); φ = np.mod(np.arcsin(k) * 8 / math.pi + .5 + .05 * np.sin(yy / 6), 1); 尖 = 1 - np.abs(2 * φ - 1)
    翘 = k > .46; 边 = 189 + 5 * 尖 ** .7 + 2.4 * np.sin(k * 2.6 + .6) + 40 * 抖 * np.sin(k * 7 - 相 * 2 * math.pi) + 2 * 紧 - np.where(翘, 15 * (1 - 末), 0); 罩 = (np.abs(x) < w) & (y > 顶 - 2) & (y < 边)
    s.put(罩, 40 + 6 * np.sqrt(1 - k ** 2), 膜, -.12); t = 阶(158, 194, yy); s.T[罩] += (.50 * t * (.62 + .42 * k) + np.where(φ < .5, .11, -.11) * 阶(150, 170, yy) * (1 + .5 * 紧) + .05 * s.nz(9, 6, 5))[罩]; s.tint(罩 & (np.abs(x) < 缸宽 + 1) & (y > 170), -.15); s.tint(罩 & (np.abs(y - 170.5) < 1) & (np.abs(x) < 15), .12 + .10 * 紧); s.tint(罩 & (尖 > .93) & (yy > 156) & (y < 边 - 3), -.15); s.tint(罩 & (y > 边 - 1.3), .15); s.put(罩 & (yy < 151) & (s.nz(5, 4, 8) > -.05), s.Z, 锈铁, .03)
    if 末 < .98:
        b = 向(-38 + 112 * 末); n = np.array((-b[1], b[0])); p = np.array((x0 + 13., 地 - 210 + 175.)); 长__ = 17.; a = (s.X - p[0]) * b[0] + (s.Y - p[1]) * b[1]; c = (s.X - p[0]) * n[0] + (s.Y - p[1]) * n[1] - .018 * a * a * (1 - 末); 宽 = np.interp(a, [-3, 3, 9, 14, 长__], [5, 5.5, 6.6, 6.2, 2.5]); m = (a > -3) & (a < 长__ - 2.2 * np.abs(np.sin(c * .55))) & (np.abs(c) < 宽)
        s.put(m, 47 + 2 * np.sqrt(np.clip(1 - (c / 宽) ** 2, 0, 1)), 膜, -.06); s.T[m] += (.30 * 阶(0, 15, a) + np.where(c < 0, .09, -.09))[m]; s.tint(m & (np.abs(c) < .6), -.16); s.tint(m & (a < 1.5), -.12)
# ------------------------------------------------ 藤
def 藤线(D, 坠, yc, 摆_=0.):
    """D：抱着的地方往右弯出几像素；坠：往下拉长几像素；yc：重心在哪。"""
    y = np.linspace(0, 1, 60); 长_ = 162 + 坠; Y = 1848 + y * 长_; c = max((yc - 1848) / 长_, .12); b = np.where(y < c, np.sin(np.clip(y / c, 0, 1) * math.pi / 2), 1 - .55 * (np.maximum(y - c, 0) / max(1 - c, .1)) ** 1.3); return np.stack([J[0] + D * b + 摆_ * y ** 1.5 + 2 * np.sin(y * 7) * (1 - min(abs(D) / 8, 1)), Y], 1)
def 藤图(线, 松):
    """上头在楼梯边梁上绕三圈，尾巴头朝外翘着；下头够得着。"""
    原 = np.array((1206, 1826)); s = F(84, 210, 74); P = [tuple(p) for p in 线[::4] - 原]; s.tube(P, 4.6, 2.6, 藤料, 10, 0, twist=6)
    for i, a in enumerate((.10, .24, .37, .52, .66, .80, .93)):
        p = np.array([np.interp(a, np.linspace(0, 1, len(线)), 线[:, j]) for j in (0, 1)]) - 原; e = 1 if i % 2 else -1; s.stone(p[0] + e * 4.6, p[1] + 1, 4.4, 2.6 + .5 * (i % 3), 1, 藤料, 12, .17, 2, .3, i); s.stone(p[0] + e * 8, p[1] + 3, 2.6, 1.8, 1, 藤料, 13, .24, 2, .3, i + 9)
    b = J - 原 + (0, 14)
    for i, o in enumerate((-7.5, -1.5, 4.5)): p = b + np.array((o, -o * .91)); s.tube([tuple(p + (-3.4, -5.4 - 松 * (i == 0))), tuple(p + (.6, 0)), tuple(p + (3.6, 5.2 + 松 * (i == 2)))], 3.4, None, 藤料, 16 + i, .06, twist=5)
    s.tube([tuple(b + (7, -9)), tuple(b + (12, -14)), tuple(b + (18, -13 + 松))], 2.6, 1.2, 藤料, 15, .08); s.stone(b[0] + 19, b[1] - 12 + 松, 3.4, 2.2, 1, 藤料, 16, .24, 2, .3, 3); return 照(s, **{**光组, '边': 1.}), 原
# ------------------------------------------------ 爬
弯起 = 1994.; 半 = 18.
def 路(a, 藤_):
    """从藤结（0）往前走 a 像素的地方。负的在楼梯上。"""
    if a < 0: return J + 坡向 * a
    y = J[1] + a; 弯y = 台 - 半
    if y <= 弯y: return np.array((float(np.interp(y, 藤_[:, 1], 藤_[:, 0])), y))
    x0 = float(np.interp(弯y, 藤_[:, 1], 藤_[:, 0])); b = a - (弯y - J[1]); 弧 = 半 * math.pi / 2
    if b < 弧: t = b / 半; return np.array((x0 - 半 + 半 * math.cos(t), 弯y + 半 * math.sin(t)))
    return np.array((x0 - 半 - (b - 弧), 台))
落地a = 台 - 半 - J[1] + 半 * math.pi / 2; 头末x = 1194.
def 身线(Sh, L, w, w2, 藤_):
    o, 梯 = [], []; n = 90
    for l in np.linspace(0, L, n):
        a = Sh - l; p = 路(a, 藤_); 在梯 = a < 0
        if a > 0 and w < 1: ww = float(阶(0, 1, np.clip(w * 1.35 - .35 * (1 - a / 80), 0, 1))); r = np.hypot(*(p - J)); t = 坡角 + (90 - 坡角) * ww; p = J + 向(t) * a if ww < 1 else p; 在梯 = ww < .03
        if w2 and a < 落地a: 枢 = 路(落地a, 藤_); ww = float(np.clip(w2 * 1.5 - .5 * (落地a - a) / 100, 0, 1)) ** 1.6; v = p - 枢; t = math.atan2(v[1], v[0]); r = np.hypot(*v) * (1 - ww) + (落地a - a) * ww; t = t * (1 - ww); p = 枢 + r * np.array((math.cos(t), math.sin(t)))
        o.append(p); 梯.append(在梯)
    o = np.array(o); q = np.pad(o, ((5, 5), (0, 0)), 'edge'); q[:5] = 2 * o[0] - o[5:0:-1]; q[-5:] = 2 * o[-1] - o[-2:-7:-1]; 平滑 = sum(q[j:j + n] for j in range(11)) / 11; k = np.array(梯)[:, None]; return np.where(k, o, 平滑), 梯
末Sh = 落地a + (J[0] - 半 - 头末x)
悬, 候 = np.array((1170., 1947.)), np.array((10., -13.))
def 爬们(秒=8.6):
    """0 听见缸一直响 → 1.0 前半截脚松开楼梯，甩到藤上 → 1.9 一伸一缩往下爬，六步 → 6.4 尾巴从藤上掉下来，藤弹回去 → 7 花口凑到缸口上。"""
    O, 弹, 速 = [], None, np.zeros(2); 滚_, 滚速 = 0., 0.; D, D速 = 0., 0.; 朝_ = None
    for i in range(int(秒 * 10)):
        t = i / 10; w = 键_(t, [(0, 0), (1.0, 0), (1.9, 1), (99, 1)]); 步 = np.clip((t - 1.9) / 4.5, 0, 1) * 6; 整 = math.floor(步); 零 = 步 - 整; 前 = (整 + float(阶(0, .55, 零))) / 6; 后 = (整 + float(阶(.45, 1, 零))) / 6
        基 = 键_(t, [(0, 73), (1.0, 73), (1.9, 73), (99, 73)]); Sh = 基 + (末Sh - 基) * 前; 尾a = (73 - 168) + ((末Sh - 118) - (73 - 168)) * 后; L = Sh - 尾a; w2 = 键_(t, [(0, 0), (6.3, 0), (7.1, 1), (99, 1)])
        荷 = 键_(t, [(0, 0), (1.5, 0), (1.9, 1), (6.4, 1), (6.75, 0), (99, 0)]); yc = J[1] + max(Sh - L * .5, 20); 目标 = 7 * 荷; D速 += (目标 - D) * 26 * .1 - D速 * .32; D += D速 * .1 * 2.2; 藤_ = 藤线(D, 9 * 荷, min(yc, 1995), 1.2 * math.sin(t * 2.1) * (1 - 荷) + D速 * .25)
        线, 梯 = 身线(Sh, L, w, w2, 藤_); n = len(线); j = int(.48 * n); dd = 线[j - 20] - 线[j + 20]; dd /= np.hypot(*dd); 法 = np.array((-dd[1], dd[0])); 高 = 23 + 12 * float(np.clip((Sh - 73) / 60, 0, 1)); 标 = 线[j] + 法 * 高
        标滚 = -90 * 键_(t, [(0, 0), (1.2, 0), (3.4, 1), (3.9, 1), (5.5, .12), (6.95, 0), (99, 0)])
        if 弹 is None: 弹 = 标.copy(); 滚_ = 标滚
        for _ in range(2): 速 += (标 - 弹) * 110 * .05 - 速 * 13 * .05; 弹 = 弹 + 速 * .05; 滚速 += (标滚 - 滚_) * 80 * .05 - 滚速 * 9 * .05; 滚_ += 滚速 * .05
        差 = 弹 - 标; 差 *= min(1, (5 + 9 * (6.2 < t < 7.6)) / max(np.hypot(*差), 1e-6)); 壳心 = 标 + 差
        前_, 上_ = 键_(t, [(0, 36), (1.9, 30), (6.3, 33), (7.5, 84), (99, 84)]), 键_(t, [(0, 41), (6.3, 39), (7.5, 47), (99, 47)]); 转向 = 键_(t, [(0, 0), (1.0, 0), (1.9, .8), (2.6, 1), (99, 1)]); 前向 = np.array((math.cos(math.radians(180 + 滚_)), math.sin(math.radians(180 + 滚_)))); 梯前 = 坡向; 前v = 梯前 * (1 - 转向) + 前向 * 转向; 前v /= np.hypot(*前v); 上v = np.array((-前v[1], 前v[0])); 根 = 壳心 + 前v * 前_ + 上v * 上_; 等 = 键_(t, [(0, 0), (3.5, 0), (4.6, 1), (99, 1)]); 根 = 根 * (1 - 等) + (悬 + 候 * (1 - 键_(t, [(0, 0), (6.7, 0), (7.4, 1), (99, 1)])) + np.array((1.5 * math.sin(t * 3), 1.2 * math.sin(t * 4.3)))) * 等      # 花口先到缸口上头等着，身子随后下来
        响 = (t % .5) / .5; 颤 = .022 + .03 * math.exp(-响 * 3); v = np.array((缸x, 台 - 40)) - 根; 标朝 = math.degrees(math.atan2(v[1], v[0])) if v[1] > 6 else 90.; 标朝 = (标朝 * .8 + 90 * .2) * (1 - 等) + 等 * (90 + 26 * (1 - 键_(t, [(0, 0), (6.7, 0), (7.4, 1), (99, 1)]))); 朝_ = 标朝 if 朝_ is None else 朝_ + (标朝 - 朝_) * .55
        O.append(dict(线=线, 贴梯=梯, 壳心=壳心, 滚=滚_, 根=根, 朝=朝_ + 3 * math.exp(-响 * 3) * (1 if int(t * 2) % 2 else -1), 扁=.44, 张=键_(t, [(0, 0), (.3, 1), (99, 1)]), 抖=颤, 相=t * 2.2, 直=.35 * 键_(t, [(0, 0), (.3, 1), (2, 0), (99, 0)]), 换=(前 + 后) * 6 * math.pi, 藤=藤_, 松=3 * (1 - 荷), 踩=(min(p[0] for p, q in zip(线, 梯) if q), max(p[0] for p, q in zip(线, 梯) if q)) if any(梯) else None))
    return O
镜y = lambda t: round(键_(t, [(0, 1712), (1.7, 1712), (4.6, 1827), (99, 1827)]))
@functools.lru_cache(None)
def 景(y): f = 试 / f'耳景_{y}.png'; subprocess.run([sys.executable, '-B', 'tools/lianggou_look.py', str(f), '1000', str(y)], cwd=STEAM, check=True, stdout=subprocess.DEVNULL); o = Image.open(f).convert('RGBA'); o.load(); f.unlink(); return o
@functools.lru_cache(None)
def 缸图(): o = Image.new('RGBA', (480, 270)); 缸在(o); return o
def 踩弯(o, y, 踩):
    if not 踩: return o
    a = np.array(o); b = a.copy()
    for i in range(0, 13):
        x, yy = int(round(179 + 10.1 * i)), int(round(1660 + 230 - 9.2 * i)) - y
        if not (踩[0] - 1014 < x < 踩[1] - 1004) or yy < 2 or yy > 262: continue
        q = a[yy - 1:yy + 5, x:x + 20]; w_ = (q[..., :3].astype(int).sum(-1) < 250) | ((q[..., 0].astype(int) - q[..., 2] > 60) & (np.arange(6)[:, None] < 2)); t = b[yy:yy + 6, x:x + 20]; t[w_] = q[w_]
    return Image.fromarray(b)
# ------------------------------------------------ 拔
def 拔们(秒=8.4):
    """0 花口悬在缸上 → .6 一口扣下去 → 1.5 拔一下，试试 → 2.5 使劲拔，管子绷直发抖 → 3.9 第三下，把自己拔得坐倒 → 5.4 趴下 → 6.3 闷闷地噗一声 → 7 最后一片花瓣垂下来，不动了。"""
    O = []
    for i in range(int(秒 * 10)):
        t = i / 10; K = lambda *q: 键_(t, [(-1, q[0][1]), *q, (99, q[-1][1])])
        仰 = K((1.4, 0), (1.55, -2), (1.8, 6), (2.05, 6), (2.25, 0), (2.5, -4), (2.85, 15), (3.5, 17), (3.7, 2), (3.85, -6), (4.15, 27), (4.3, 38), (4.45, 34), (4.6, 36), (5.3, 33), (5.9, 4), (6.1, 0)); 滑_ = K((2.6, 0), (3.4, 4), (3.9, 4), (4.3, 15), (5.3, 15), (5.9, 2), (6.1, 0)); 抬 = K((3.95, 0), (4.2, 26), (4.35, 22), (4.5, 24), (5.2, 22), (5.6, 0)); 绷 = K((1.55, 0), (1.8, .55), (2.05, .5), (2.3, 0), (2.6, .2), (2.85, 1), (3.5, 1), (3.7, .2), (3.9, .4), (4.1, 1), (4.35, .9), (4.9, .35), (5.6, 0)); 瘫 = K((5.3, 0), (6.0, 1)); 闷 = K((6.2, 0), (6.35, 1), (6.75, 0)); 落 = K((4.2, 0), (4.3, 3), (4.4, 0))
        抖_ = (1 if i % 2 else -1) * (2.7 < t < 3.55 or 4.0 < t < 4.2); 滚 = K((1.55, 0), (1.8, 7), (2.05, 6), (2.3, 0), (2.5, -5), (2.85, 16), (3.5, 19), (3.7, 4), (3.85, -6), (4.15, 30), (4.3, 52), (4.45, 46), (4.6, 49), (5.3, 46), (6.0, 28), (6.1, 28)); 扣_ = t >= .75; 紧 = K((.8, .1), (1.8, .1), (2.05, .4), (2.85, .4), (3.5, .75), (4.2, .75), (4.3, 1), (6.2, 1), (6.35, .55), (6.8, .8))
        l = np.linspace(0, 1, 90); L = 118 + 4 * 瘫 + 6 * K((2.6, 0), (3.4, 1), (3.7, 0)); 线 = np.stack([头末x + 滑_ + l * L, 台 - 抬 * np.clip(1 - l / .42, 0, 1) ** 1.4 * 1.], 1); 壳心 = np.array((1250. + 仰 + 抖_, 台 - 35 - 1 * 瘫 * 0 + 落 * .6 + .10 * max(仰 - 20, 0)))
        if not 扣_: 根 = 悬 + (0, K((0, 0), (.4, 0), (.6, -7), (.7, 14))); 罩_ = None; 朝 = 90 + 4 * math.exp(-(t % .5) * 6) * (1 if int(t * 2) % 2 else -1)
        else: 根 = np.array((缸x + 13 * 绷 + .5 * 抖_, 台 - 65 + K((.8, 4), (1.0, 0)) + 2 * 绷)); 朝 = 90 + 26 * 绷 * -1; 罩_ = dict(紧=紧, 相=t * 2, 抖=.02 * (1 - 瘫) + .06 * 闷 + .03 * (2.7 < t < 3.55), 末=K((6.9, 0), (7.15, .9), (7.3, .78), (7.45, 1)) if t < 7.6 else 1., 缸歪=2.2 * 绷 * (绷 > .8), 鼓=闷)
        O.append(dict(线=线, 贴梯=[False] * 90, 壳心=壳心, 滚=滚, 根=根, 朝=朝, 扁=.44, 张=1., 抖=.03, 相=t * 2.2, 直=.9 * 绷, 换=0, 罩_=罩_, 原=(1100, 1876), 垂脖=15 * 瘫, 顺=max(绷, .45 * K((3.9, 0), (4.3, 1)), .55 * 瘫), 尘=[(4.25, 1300, 9), (6.3, 1150, 4), (6.3, 1182, 4), (.75, 1150, 3), (.75, 1182, 3)]))
    return O
def 扬尘(o, t, 尘, y):
    """坐倒那一下拍起来的土，还有花瓣底下噗出来的那口闷气。"""
    a = np.array(o); g = np.random.default_rng(5)
    for t0, x, 多 in 尘:
        for j in range(多 * 3):
            v, h, 命, r = g.uniform(-34, 34), g.uniform(6, 26), g.uniform(.4, .95), g.uniform(1, 2.8); u = t - t0
            if not 0 <= u < 命: continue
            X, Y = x - 1000 + v * (1 - math.exp(-3 * u)) , 台 - 1 - y - h * u * (1.7 - u); R_ = r * (1 + u); yy, xx = np.mgrid[0:270, 0:480]; m = (np.hypot(xx - X, (yy - Y) * 1.3) < R_) & (yy < 台 - y); c = np.array((168, 158, 110) if j % 3 else (206, 198, 146)); k = .75 * (1 - u / 命); a[m, :3] = np.round(a[m, :3] * (1 - k) + c * k)
    return Image.fromarray(a)
def 画拔(t, q):
    y = 1827; o = 景(y).copy(); q = dict(q); 尘 = q.pop('尘'); q['罩_'] or 贴(o, 缸图(), 0, 1830 - y); 余 = 3 * math.exp(-t * .9) * math.sin(t * 6.5); v, 原 = 藤图(藤线(余, 0, 1950, 余), 3); 贴(o, v, 原[0] - 1000, 原[1] - y); a, 原 = 体(**q); 贴(o, a, 原[0] - 1000, 原[1] - y); o = 扬尘(o, t, 尘, y); 章(o, 60, 2030 - y, int(t * 5) % 6); return o.convert('RGB')
def 贴(o, a, x, y): c = Image.new('RGBA', o.size); c.paste(Image.fromarray(a) if isinstance(a, np.ndarray) else a, (int(x), int(y))); o.alpha_composite(c)
def 画爬(t, q):
    y = 镜y(t); o = 踩弯(景(y), y, q['踩']).copy(); 贴(o, 缸图(), 0, 1830 - y); v, 原 = 藤图(q['藤'], q['松']); 贴(o, v, 原[0] - 1000, 原[1] - y); a, 原 = 体(**{k: v for k, v in q.items() if k not in ('藤', '松', '踩')}); 贴(o, a, 原[0] - 1000, 原[1] - y); 章(o, 60, 2030 - y, int(t * 5) % 6); return o.convert('RGB')
if __name__ == '__main__':
    c, 名 = sys.argv[1:3]
    if 名 == '爬': A = 爬们(); 画 = lambda i: 画爬(i / 10, A[i])
    else: A = 拔们(); 画 = lambda i: 画拔(i / 10, A[i])
    if c == '看': T = [float(x) for x in sys.argv[3:]]; o = Image.new('RGB', (1448, 408 * math.ceil(len(T) / 3))); [o.paste(画(int(round(t * 10))).crop((90, 0, 390, 270)).resize((480, 432), 0).crop((0, 12, 480, 416)), (j % 3 * 484, j // 3 * 408)) for j, t in enumerate(T)]; o.save(试 / f'耳动_{名}.png')
    if c == '交':
        L = [画(i) for i in range(len(A))]; P = Image.new('RGB', (480, 270 * 6)); [P.paste(L[int(j * (len(L) - 1) / 5)], (0, 270 * j)) for j in range(6)]; E_.补色(P); P = P.quantize(255, dither=0); G = [q.resize((960, 540), 0).quantize(palette=P, dither=0) for q in L]; G[0].save(存 / f'大耳朵_{dict(爬="顺藤爬下来", 拔="扣在缸上拔三下")[名]}.gif', save_all=True, append_images=G[1:], duration=[100] * (len(G) - 1) + [900], loop=0, disposal=1)
    if c == '核':
        for k in ('壳心', '根', '滚', '朝'): v = np.array([np.atleast_1d(q[k]) for q in A], float); d = np.hypot(*np.diff(v, axis=0).T) if v.shape[1] == 2 else np.abs(np.diff(v[:, 0])); j = np.argsort(-d)[:5]; print(k, '最大的几跳', [(round((i + 1) / 10, 1), round(float(d[i]), 1)) for i in j])
        尾, 头 = (np.array([np.asarray(q['线'])[e] for q in A]) for e in (-1, 0)); [print(n, [(round((i + 1) / 10, 1), round(float(d[i]), 1)) for i in np.argsort(-d)[:5]]) for n, d in (('尾', np.hypot(*np.diff(尾, axis=0).T)), ('头', np.hypot(*np.diff(头, axis=0).T)))]
    if c == '静':      # 4、5、6 三张静图，跟动图同一套画法
        A, B = 爬们(), 拔们(); 画爬(3.6, A[36]).save(存 / '4_顺藤爬下来.png'); 画拔(8.3, B[-1]).save(存 / '5_扣在缸上.png'); q = dict(B[-1]); q.pop('尘'); 身 = 体(**q); o = Image.new('RGBA', (480, 400))
        for y, (上_, 下_) in ((1660, (0, 185)), (1790, (55, 270))): o.paste(景(y).crop((0, 上_, 480, 下_)), (0, y + 上_ - 1660))
        v, 原 = 藤图(藤线(0, 0, 1950), 3); 贴(o, v, 原[0] - 1000, 原[1] - 1660); 贴(o, 身[0], 身[1][0] - 1000, 身[1][1] - 1660); 章(o, 212, 2030 - 1660, 2); o.convert('RGB').save(存 / '6_清掉以后_上下两层.png')
