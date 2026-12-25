"""骑在绳子上来回滑的滑子：上头一块铁盖夹着两只轮子，绳子从轮子底下穿过去、被压弯；一截软管吊着头，前头一只厚玻璃眼，后脑勺是整块铁皮，什么也看不见。
  python3 -B 滑子.py 看 | 戏 | 交   → art/sand_town/滑子/"""
from 小耳朵 import *; from 余 import 晚色
存 = CLOUD / 'art/sand_town/滑子'; CX, 绳y = 120, 100; 框 = (CX - 48, 绳y - 30, CX + 48, 绳y + 90)      # 轮子压着绳的那一点在格里 (48,30)
def 轮(s, x, 相, r=8.2):
    y = 绳y - r + .4; d = np.hypot(s.X - x, s.Y - y); a = np.arctan2(s.Y - y, s.X - x) - 相; s.put(d < r, 34 - .5 * np.abs(d - r + 1.4), 白铁, -.02); s.cut((d < r - 2.6) & (s.Z < 35)); s.put(d < r - 2.4, 24, 黑洞, .06); s.put((d < r - 2) & (np.abs(np.mod(a, math.pi / 2) - math.pi / 4) * d < 1.1), 30, 锈铁, .10); s.put(d < 2.4, 37, 黄铜, .12)
@lru_cache(None)
def 架(相=0):
    """夹在绳上的那一截，绳子以上和两条夹板。"""
    s = 板(81); X, Y = s.X - CX, s.Y - 绳y
    for k in (-1, 1): 轮(s, CX + 15 * k, 相 * math.pi / 8 + k)
    q = s.poly([(CX - 28, 绳y - 9), (CX - 27, 绳y - 14), (CX - 19, 绳y - 20), (CX - 6, 绳y - 22), (CX + 9, 绳y - 21.4), (CX + 21, 绳y - 18.6), (CX + 28, 绳y - 13), (CX + 27.6, 绳y - 8.4)], 40, 漆, .02); s.Z[q] += (5 * np.sqrt(np.clip(1 - (X / 31) ** 2, 0, 1)) + .30 * np.clip(-13 - Y, 0, 9) * -1)[q]
    for k in (-1, 1): 口 = np.hypot(X - 15 * k, Y + 7.8) < 8.6; s.tint((np.hypot(X - 15 * k, Y + 7.8) < 10) & ~口 & (s.M == MATS_(漆)), .13); m = 口 & (s.M == MATS_(漆)) & (Y > -13.5); s.cut(m); 
    for k in (-1, 1): 轮(s, CX + 15 * k, 相 * math.pi / 8 + k)      # 铁盖上开了两个弧口，轮子露出下半边
    s.tint((s.M == MATS_(漆)) & (np.abs(Y + 15.6 - .012 * X * X) < .7), -.13); 掉漆(s, s.M == MATS_(漆), .6, 3); 补丁(s, s.M == MATS_(漆), [(CX - 13, 绳y - 20), (CX - 2, 绳y - 21), (CX - 1.4, 绳y - 15), (CX - 12, 绳y - 14.6)], 锈铁, .02); [铆(s, CX + x, 绳y + y, t=.18, r=.9) for x, y in ((-24, -12.6), (-11, -18.4), (-3.4, -19.2), (6, -18.4), (24, -11.6))]
    for k in (-1, 1): s.tube([(CX + 5.4 * k, 绳y - 15), (CX + 5.4 * k, 绳y + 9)], 4.4, None, 漆, 46, .08); 铆(s, CX + 5.4 * k, 绳y - 12, t=.2)      # 夹板从绳子前头下来
    d = np.hypot(X, Y - 7.6); s.put(d < 4.2, 50 - .4 * d, 白铁, .04); s.put(d < 1.5, 53, 黄铜, .1); s.poly([(CX - 8, 绳y + 8), (CX + 8, 绳y + 8), (CX + 6, 绳y + 12.4), (CX - 6, 绳y + 12.4)], 47, 锈铁, .08); [铆(s, CX + x, 绳y + 10, t=.2, r=.9) for x in (-5, 5)]; 积沙(s, .8); return s
脖根 = (CX, 绳y + 11)
@lru_cache(None)
def 头板(向=1., 长_=9, 睁=.8, 瞪=0):
    """向 1 朝右，0 正对我们，-1 朝左。"""
    s = 板(82); hy = 绳y + 12 + 长_ + 16; 条管(s, [(CX, 绳y + 10), (CX - 1.6 * 向, 绳y + 12 + 长_ * .6), (CX, hy - 13)], 7.4, 8.4, 20, (.86,)); X, Y = s.X - CX, s.Y - hy; b = -1 if 向 >= 0 else 1; f = abs(向); ex = 8 * 向
    d = np.hypot(X / 17.5, Y / 16); m = d < 1; s.put(m, 26 + 14 * np.sqrt(np.clip(1 - d ** 2, 0, 1)), 漆, .03); s.tint(m & (np.abs(Y + 9.5 - .02 * X * X) < .7), -.12)
    if f > .15:      # 后脑勺：一整块往外翘的铁皮，四道瞎百叶
        e, i = CX + b * (6 + 17 * f), CX + b * 3; q = s.poly([(i, hy - 16.6), (e - b * 3, hy - 14), (e, hy - 9), (e - b * .6, hy + 9), (e - b * 4, hy + 13.4), (i + b * 1, hy + 15.4)], 38, 白铁, -.02); s.Z[q] += (-.010 * X ** 2 + 3)[q]; s.tint(q & (np.abs(s.X - i) < 1.3), .14); 锈_ = q & (s.nz(9, 6, 12) > .16); s.put(锈_, s.Z, 锈铁, .04); s.tint(q & (Y > 8), -.10)
        for k in range(4): r = q & (np.abs(Y + 7 - 5 * k) < 1.0) & (np.abs(s.X - (e + i) / 2 + b * .6) < 6.6 * f); s.put(r, s.Z, 黑洞, .05); s.tint(shift(r, 0, 1, False) & q, .16)
        [铆(s, e - b * 3, hy + y, t=.18, r=.9) for y in (-10, 10)]
    掉漆(s, s.M == MATS_(漆), .55, 6); 锈水(s, m, CX + b * 5, hy + 9, 5, 2); s.tube([(CX - 3 * 向, hy + 14), (CX - 3.4 * 向, hy + 19)], 1.4, None, 绳, 24, .08); s.stone(CX - 3.4 * 向, hy + 20, 1.8, 1.6, 1.4, 锈铁, 25, .1)      # 底下吊着半截铁丝和一只螺母
    眼座(s, CX + ex, hy, 13.4 + 瞪, 50); r = 9.6 + 瞪; d = np.hypot(X - ex, Y); 皮 = -r - 1 + 2 * r * (1 - 睁) + .10 * (X - ex); q = (d < r + 1.6) & (Y < 皮); s.put(q, 66 + 4 * np.sqrt(np.clip(1 - (d / (r + 1.6)) ** 2, 0, 1)), 漆, .05); s.put(q & (Y > 皮 - 1.7), 72, 漆, .15); return s
def 滑(相=0, 向=1., 长_=9, 睁=.8, 看=(.8, .5), 缩=1., 摆=0., 瞪=0):
    """整台：眼 → 头（眼窝是空的）→ 架子。摆：头往哪边荡几度。"""
    s = 头板(向, 长_, 睁, 瞪); hy = 绳y + 12 + 长_ + 16; a = 照(转(s, 摆, 脖根, (0, 0))); w = np.zeros((H, W), bool) | ((np.hypot(s.X - CX - 8 * 向, s.Y - hy) < 9.9 + 瞪) & (s.Z < 52)); a[转图(np.stack([w * 255] * 4, -1).astype(np.uint8), 摆, 脖根, (0, 0))[..., 3] > 0] = 0
    e = 眼(看, cx=CX + 8 * 向, cy=hy, r=9.6 + 瞪, 缩=缩, 比=.6); return 叠大(转图(e, 摆, 脖根, (0, 0)), a, 转图(照(架(相)))).crop((左 + 框[0], 上 + 框[1], 左 + 框[2], 上 + 框[3]))
# ---- 零件：架子（平、斜）、头（七个朝向 × 九种摆）、盯上、眼。样图和动图都用它们拼，拼得对零件就对
坡 = math.degrees(math.atan(.64)); 朝们, 摆们 = [round(1 - k / 3, 2) for k in range(7)], list(range(-12, 13, 3)); 看x, 看y = [-.85, -.45, 0, .45, .85], [-.25, .25, .6, .95]; 盯们 = [(9, .8, 0), (13, 1., 1.5), (21, 1., 3), (20, 1., 3)]
架格, 架心, 头格, 头心, 眼格 = (80, 64), (40, 36), (96, 80), (48, 8), (32, 32)
def 裁(a, x, y, 格, 心): x, y = int(round(左 + x - 心[0])), int(round(上 + y - 心[1])); return np.array((a if isinstance(a, Image.Image) else Image.fromarray(a)).crop((x, y, x + 格[0], y + 格[1])))
@lru_cache(None)
def 架件(相, 斜=0.): return 裁(照(转(架(相), 斜, (CX, 绳y), (0, 0))), CX, 绳y, 架格, 架心)
@lru_cache(None)
def 头件(向, 摆=0, 长_=9, 睁=.8, 瞪=0):
    s = 头板(向, 长_, 睁, 瞪); a = 照(转(s, 摆, 脖根, (0, 0))); 洞 = (np.hypot(s.X - CX - 8 * 向, s.Y - (绳y + 28 + 长_)) < 9.9 + 瞪) & (s.Z < 52); a[转图(np.stack([洞 * 255] * 4, -1).astype(np.uint8), 摆, 脖根, (0, 0))[..., 3] > 0] = 0; return 裁(a, *脖根, 头格, 头心)
@lru_cache(None)
def 眼件(看, 瞪=0): return 裁(转图(眼(看, cx=CX, cy=绳y, r=10.4 + 瞪, 缩=.5 if 瞪 else 1., 比=.6)), CX, 绳y, 眼格, (16, 16))
def 转点(x, y, 角): a = math.radians(角); return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
眼心 = lambda 向, 摆, 长_=9: 转点(8 * 向, 17 + 长_, 摆)      # 从脖根算
近 = lambda L, v: min(L, key=lambda q: abs(q - v))
def 装(o, x, y, 相=0, 斜=0., 向=1., 摆=0., 睁=.8, 看=(.85, .6), 盯=None, 色=(1, 1, 1)):
    """(x, y)：轮子压着绳的那一点。眼 → 头 → 架子。"""
    向, 摆 = 近(朝们, 向), 近(摆们, 摆); 长_, 睁, 瞪 = 盯们[盯] if 盯 is not None else (9, 睁, 0); 看 = (近(看x, 看[0]), 近(看y, 看[1])); n = 转点(0, 11, 斜); e = 眼心(向, 摆, 长_); x, y = round(x), round(y); nx, ny = x + round(n[0]), y + round(n[1])
    for q, X, Y in ((眼件(看, 瞪), nx + round(e[0]) - 16, ny + round(e[1]) - 16), (头件(向, 摆, 长_, 睁, 瞪), nx - 头心[0], ny - 头心[1]), (架件(相 % 4, 斜), x - 架心[0], y - 架心[1])): q = q.copy(); q[..., :3] = (q[..., :3] * np.array(色)).clip(0, 255); c = Image.new('RGBA', o.size); c.paste(Image.fromarray(q), (X, Y)); o.alpha_composite(c)
def 摆动(速, n, 步=3, 头=0.):
    """头是个吊着的摆：一秒多一点荡一个来回，走着的时候被风往后拖。速(t) = 横着每秒几像素。→ 每 步/60 秒一个角度，正的 = 往左。"""
    w, 阻, th, om, O = 6.6, .17, 头, 0., []
    for i in range(n * 步):
        t = i / 60; v = 速(t); a = (速(t + 1 / 120) - 速(t - 1 / 120)) * 60
        if i % 步 == 0: O.append(th)
        om += (w * w * (6.5 * v / 130 - th) + a * .55 - 2 * 阻 * w * om) / 60; th += om / 60
    return O
坠 = lambda d: 5.4 * np.exp(-(np.maximum(np.abs(d) - 15, 0) / 62) ** 1.1)      # 离它 d 像素的地方，绳子往下坠几像素
def 葡(镜=(1540, 575)):
    f = 试 / '葡.png'; f.exists() or subprocess.run([sys.executable, '-B', 'tools/lianggou_look.py', str(f), *map(str, 镜)], cwd=STEAM, check=True, stdout=subprocess.DEVNULL); return Image.open(f).convert('RGB')
def 绳线(a):      # 底图里那根绳：每一列的上沿
    暗 = a[134:152].sum(-1) < 190; y = np.array([134 + np.argmax(暗[:, x]) if 暗[:, x].any() else np.nan for x in range(480)]); x = np.arange(480); ok = ~np.isnan(y) & (y > 136) & (y < 148); return np.polyval(np.polyfit(x[ok], y[ok], 2), x)
def 压(a, x):      # 把底图里的绳子压弯
    线 = np.round(绳线(a)).astype(int); o = a.copy(); n = 5
    for c in range(480):
        k = int(round(float(坠(c - x)))); t = 线[c] - 1; 段 = a[t:t + n, c].copy()
        if k: o[t:t + k, c] = a[t - k - 1:t - 1, c]; o[t + k:t + k + n, c] = 段
    return o, lambda q: float(np.interp(q, np.arange(480), 线)) + 5.4
def 提亮(c, L, 盯=False):      # 照到的东西：亮两档、偏暖黄。L 0～1，负的 = 压暗半档。sand-police 照这条写就行
    c = c.astype(float); L = np.asarray(L, float)[..., None]; 亮_ = c * 2.7 + np.array((58, 32, 2)); 亮_ = 亮_ + (np.array((255, 236, 164)) - 亮_) * (.42 if 盯 else .24); 亮_ = np.minimum(亮_, (255, 240, 172)); return np.where(L >= 0, c + (亮_ - c) * L, c * (1 + .45 * L)).clip(0, 255)
@lru_cache(None)
def 桥(字):      # 从底图里认出桥板：每一列板面在哪一行、第几块板；栏杆绳是哪些格子
    a = np.frombuffer(字, np.uint8).reshape(270, 480, 3); l = a.astype(int).sum(-1) / 3; 暗 = l < l[262, 100:380].mean() * .85 + 20; 面 = np.array([next((y for y in range(248, 263) if 暗[y:y + 6, x].all()), -1) for x in range(480)]); ok = 面 > 0; 面 = np.round(np.interp(np.arange(480), np.nonzero(ok)[0], 面[ok])).astype(int); 面 = np.array([int(np.median(面[max(0, x - 13):x + 14])) for x in range(480)])
    缝_ = np.array([l[面[x] + 2:面[x] + 5, x].max() < 42 for x in range(480)]); 块 = np.cumsum(缝_ & ~shift(缝_[None], 1, 0, False)[0]); 色们 = {tuple(a[y, x]) for y, x in ((244, 215), (246, 279))}; 绳 = np.zeros((270, 480), bool)
    for q in 色们: 绳 |= (a == np.array(q)).all(-1)
    Y = np.mgrid[0:270, 0:480][0]; 绳 = 绳 & (Y > 232) & (Y < 面[None] - 1); 绳 |= shift(绳, 0, -1, False) & (a == a[243, 215]).all(-1); return 面, 块, 绳
def 边碎(中心, x0, x1, 号):      # 一块板亮几成：里头全亮，边上一块有一块没有，外头一块压暗半档
    r = np.sin(np.asarray(号) * 12.9898 + 4.1) * 43758.5453 % 1; d = np.minimum(中心 - x0, x1 - 中心); return np.where(d > 11, 1., np.where(d > 0, np.where(r > .45, 1., .5), np.where(d > -13, -1., 0.)))
def 落光(a, x0, x1, 盯=False, 原=None):
    """光落在桥面上的那一块，x0 到 x1。→ (图, 每一列亮几成)"""
    面, 块, 绳 = 桥((a if 原 is None else 原).tobytes()); X = np.arange(480); 中 = np.array([X[块 == k].mean() for k in 块]); L = 边碎(中, x0, x1, 块); o = a.astype(float); Y = np.mgrid[0:270, 0:480][0]; 深 = Y - 面[None]; m = (深 >= 0) & (深 < 8); LL = np.where(L > 0, L * np.where(深 < 3, 1, np.where(深 < 5, .8, 0)), L); o[m] = 提亮(a, LL, 盯)[m]; o[绳] = 提亮(a, np.where(L > 0, L * .8, 0)[None].repeat(270, 0), 盯)[绳]; o[绳] = np.where((L > 0)[None, :, None], np.minimum(o, (250, 196, 92)), o)[绳]; return o.astype(np.uint8), np.clip(L, 0, 1)
def 空中(a, 眼, 底, x0, x1, t=0., 强=1.):
    """空里那一束淡到差不多没有，边是虚的；灰只在束里亮。底：每一列落到哪一行。"""
    Y, X = np.mgrid[0:270, 0:480] + .5; k = np.clip((Y - 眼[1]) / np.maximum(底[None] - 眼[1], 1), 0, 1); 左_, 右_ = 眼[0] + (x0 - 眼[0]) * k, 眼[0] + (x1 - 眼[0]) * k; u = np.abs(X - (左_ + 右_) / 2) / np.maximum((右_ - 左_) / 2, 1); 束 = np.clip(1 - u ** 2, 0, 1) * (Y > 眼[1]) * (Y < 底[None]) * (1 - .6 * k); a = a.astype(float); a += (np.array((255, 226, 150)) - a) * (.13 * 强 * np.round(束 * 6) / 6)[..., None]
    r = np.random.default_rng(5)
    for i in range(26):
        w, h, v = r.uniform(0, 1), r.uniform(.12, .96), r.uniform(.6, 1.4); w = (w + t * .035 * v) % 1; h = h + .03 * math.sin(t * 1.3 * v + i); x = int(眼[0] + (x0 + (x1 - x0) * w - 眼[0]) * h); y = int(眼[1] + (底[min(max(x, 0), 479)] - 眼[1]) * h)
        if 0 <= x < 480 and 0 <= y < 270 and .1 < w < .9 and math.sin(t * 2.2 + i * 1.7) > -.5: a[y, x] = a[y, x] * .3 + np.array((255, 246, 206)) * .7
    return a.clip(0, 255).astype(np.uint8)
范围 = lambda x, 向: (x + 16, x + 150) if 向 > 0 else (x - 150, x - 16)      # 照得见的就是会看见的，一格不多一格不少
桥面 = lambda x: float(np.interp(x, [0, 120, 260, 480], [252, 256, 259, 255]))
东张 = [(.85, .6), (.45, .95), (.85, .25), (.85, .6), (0, .95), (.45, .6), (.85, .95), (.45, .25)]
def 戏们():
    """往右滑，她跟在背后 → 到头刹住，头往前甩、荡两三下 → 眼皮合一半，转过脸来，她已经蜷成一团 → 往左滑，从她头上过去 → 她起来往右跑。50 毫秒一格，动作还是 100 毫秒换一格。"""
    import hide_sim as HS
    速 = lambda t: float(键(t, [(0, 130), (2.2, 130), (2.5, 0), (4.4, 0), (4.9, -130), (9, -130)])); n = 168; 荡 = 摆动(速, n, 3, 6.5); G = lambda x: int(round(桥面(x))); h = HS.Hero(lambda x, y: y >= G(x), -40, G(-40) - 1, 1); L, x, 团, 她图, 轮转 = [], 50., None, None, 0.
    for i in range(n):
        t = i / 20; 向 = float(键(t, [(0, 1), (3.7, 1), (4.2, -1), (9, -1)])); 睁 = .4 if 3.4 < t < 4.3 else .8; a, 线 = 压(np.array(葡()), x); y = 线(x); 亮列 = np.zeros(480)
        if abs(向) > .9: q = 范围(x, 向); 原 = np.array(葡()); a, 亮列 = 落光(a, *q, False, 原); a = 空中(a, (x + 8 * 向, y + 40), 桥(原.tobytes())[0], *q, t)
        o = Image.fromarray(a).convert('RGBA')
        for _ in range(3):
            if not 2.65 < t < 6.6: h.dir = 1 if t < 2.4 or t > 6.6 else 0; h.step(1 / 60)
        if i % 2 == 0:
            if 2.65 < t < 6.6: 团 = 团 or HS.Curl(h, G); 她图 = 团.paint(min(1, (t - 2.65) / .6) if t < 6 else max(0, 1 - (t - 6) / .6))
            else: 她图 = h.paint(.1)
        c = Image.new('RGBA', o.size); c.paste(Image.fromarray(她图), (int(h.px) - 92, int(h.py) - 100)); c = np.array(c); c[..., :3] = np.clip(c[..., :3] * (1 + np.array((.42, .30, .10)) * 亮列[None, :, None]), 0, 255); o.alpha_composite(Image.fromarray(c)); k = 东张[int(t / .5) % 8]; 装(o, x, y, int(轮转 / 5), 0., 向, 荡[i], 睁, (k[0] * (1 if 向 > 0 else -1), k[1]) if abs(向) > .5 else (0, .6)); L.append(o.convert('RGB')); d = sum(速(t + j / 60) for j in range(3)) / 60; x += d; 轮转 += d
    return L
def 压斜(a, x, 线):      # 斜绳：每一列把绳子那几格往下挪，空出来的用上头的天补
    o = a.copy()
    for c in range(480):
        k = int(round(float(坠(c - x)))); t = int(round(线(c))) - 1
        if k and 0 < t - k - 1 and t + k + 4 < 270: 段 = a[t:t + 4, c].copy(); o[t:t + k, c] = a[t - k - 1:t - 1, c]; o[t + k:t + k + 4, c] = 段
    return o
def 晾们():
    O = []
    def 走(q): isinstance(q, dict) and (O.append(q) if 'layer' in q and 'pic' in q else [走(v) for v in q.values()]); isinstance(q, list) and [走(v) for v in q]
    走(json.loads((STEAM / 'data/maps/sand_jing.json').read_text())); return O
def 斜图(时段, x, 向, 摆, 看, 相=0, 盯=None, 镜=(8110, -150), 光=True):
    f = 试 / f'斜_{时段}.png'; f.exists() or subprocess.run([sys.executable, '-B', 'tools/town_map.py', '屏', *map(str, 镜), str(f), '--newlook', '--时段', 时段], cwd=STEAM, check=True, stdout=subprocess.DEVNULL)
    线 = lambda c: 98.3 + .638 * (c - 100); a = 压斜(np.array(Image.open(f).convert('RGB')), x, 线); X = np.arange(480)
    if 光:      # 底下是空的，光落在绳子和晾的布上：这一段绳就是她要过的地方。绳子变成金的，底下压一道暗，外头一圈亮起来的灰
        x0, x1 = 范围(x, 向); 段 = X // 9; L = 边碎(段 * 9 + 4.5, x0, x1, 段); k = np.clip(L, 0, 1)[None].repeat(270, 0); y0 = np.array([int(round(线(c) + 坠(c - x))) for c in X]); 深 = np.mgrid[0:270, 0:480][0] - y0[None]; b = a.astype(float); 原 = b.copy(); 远 = np.abs(深 - .5) * .84 + 1.6 * noise(480, 270, 7, 5, 3)
        for r, z in ((9, .12), (6, .16), (3.6, .22)): q = 远 < r; b[q] += ((np.array((255, 214, 122)) - b) * (z * k)[..., None])[q]
        for l in 晾们():
            if l.get('layer') != '绳桥_鼓楼到客栈' or 'hang' not in l: continue
            u, v = l['at'][0] - 镜[0], l['at'][1] - 镜[1]; w, h = l['size']; r = (slice(max(v, 0), max(v + h, 0)), slice(max(u, 0), min(u + w, 480))); c = 原[r]
            if not c.size: continue
            布 = np.abs(c - np.median(c[-1:, :1], axis=(0, 1))).sum(-1) > 45; 布 &= 深[r] > 1; b[r][布] = 提亮(c, k[r] * .55)[布]
        for d, 色 in ((-1, (255, 226, 130)), (0, (255, 244, 186)), (1, (240, 184, 84)), (2, (104, 52, 32)), (3, (104, 52, 32))): q = (深 == d) & (k > 0); b[q] = (原 * (1 - k)[..., None] + np.array(色) * k[..., None])[q]
        q = (深 >= 0) & (深 <= 1) & (L < 0)[None]; b[q] *= .6; a = b.clip(0, 255).astype(np.uint8)
    o = Image.fromarray(a).convert('RGBA'); 装(o, x, 线(x) + 5.4, 相, 坡, 向, 摆, .8, 看, 盯, 晚色 if 时段 == 'evening' else (1, 1, 1)); return o.convert('RGB')
def 葡静(晚, x, 向=1., 摆=6, 看=(.85, .6), 她x=None, 盯=None):
    f = 试 / '葡晚.png'; 晚 and (f.exists() or subprocess.run([sys.executable, '-B', 'tools/lianggou_look.py', str(f), '1540', '575', '--晚', '1'], cwd=STEAM, check=True, stdout=subprocess.DEVNULL)); 原 = np.array(Image.open(f).convert('RGB') if 晚 else 葡()); a, 线 = 压(原, x); 面 = 桥(原.tobytes())[0]; q = 范围(x, 向) if 盯 is None else (她x - 23, 她x + 23); a, L = 落光(a, *q, 盯 is not None, 原); a = 空中(a, (x + 8 * 向, 线(x) + 40), 面, *q, 1.3, 1.3 if 盯 else 1); 色 = (.83, .68, .57) if 晚 else (1, 1, 1); o = Image.fromarray(a).convert('RGBA')
    if 她x:
        import hide_sim as HS
        h = HS.Hero(lambda c, y: y >= 面[min(max(int(c), 0), 479)], 她x, int(面[她x]) - 1, 1); [h.step(1 / 60) for _ in range(30)]; c = Image.new('RGBA', o.size); c.paste(Image.fromarray(h.paint(.1)), (int(h.px) - 92, int(h.py) - 100)); c = np.array(c); c[..., :3] = np.clip(c[..., :3] * np.array(色) * (1 + np.array((.42, .30, .10)) * L[None, :, None]), 0, 255); o.alpha_composite(Image.fromarray(c))
    装(o, x, 线(x), 0, 0., 向, 摆, .8, 看, 盯, 色); return o.convert('RGB')
def 静们(): return [葡静(False, 190), 葡静(True, 190), 葡静(False, 176, 1., 0, (.85, .95), 290, 3), 斜图('afternoon', 180, 1., 3, (.85, .95)), 斜图('evening', 180, 1., 3, (.85, .25), 1), 斜图('evening', 300, -1., -3, (-.85, .25), 1)]
if __name__ == '__main__':
    c = sys.argv[1]
    存.mkdir(parents=True, exist_ok=True)
    if c in ('看', '交'):
        G = [滑(), 滑(1, .67, 9, .4, (.4, .6)), 滑(2, 0, 9, .4, (0, .6)), 滑(3, -1., 9, .8, (-.85, .45), 1., 8), 滑(0, 1., 20, 1., (.7, .8), .5, -6, 3)]; o = Image.new('RGB', (5 * 480, 600), (236, 214, 164)); [o.paste(q.resize((480, 600), 0), (480 * i, 0), q.resize((480, 600), 0)) for i, q in enumerate(G)]; o.save(存 / '滑子_五个样子_5倍.png')
    if c in ('戏', '交'):
        L = 戏们(); o = Image.new('RGB', (2 * 964, 4 * 544)); [o.paste(大(L[i], 2), (j % 2 * 964, j // 2 * 544)) for j, i in enumerate((30, 48, 54, 62, 78, 90, 112, 150))]; o.save(试 / '滑戏.png'); S = 静们(); q = Image.new('RGB', (2 * 964, 3 * 544 + 220), (24, 18, 18)); [q.paste(大(k, 2), (j % 2 * 964, j // 2 * 544)) for j, k in enumerate(S)]; [q.paste(大(k.convert('L').resize((120, 68), Image.BOX), 3).convert('RGB').crop((0, 0, 318, 203)), (322 * j, 1636)) for j, k in enumerate(S)]; q.save(试 / '滑静.png')
    if c == '交':
        表_ = lambda R, 名: (lambda w, h, o: ([o.paste(Image.fromarray(q), (w * i, h * j)) for j, r in enumerate(R) for i, q in enumerate(r)], o.save(存 / 名)))(R[0][0].shape[1], R[0][0].shape[0], Image.new('RGBA', (R[0][0].shape[1] * max(map(len, R)), R[0][0].shape[0] * len(R))))
        表_([[架件(k, z) for k in range(4)] for z in (0., 坡)], '架子.png'); 表_([[头件(d, m) for m in 摆们] for d in 朝们], '头.png'); 表_([[头件(d, m, 9, .4) for m in 摆们] for d in 朝们], '头_眯.png'); 表_([[头件(d, 0, *v) for v in 盯们] for d in (1., -1.)], '头_盯上.png'); 表_([[眼件((x, y), z) for x in 看x] for z in (0, 3) for y in 看y], '眼.png')
        J = dict(_说明='滑子.py 交 生成，别手改', 顺序=['眼', '头', '架子'], 架子=dict(图='架子.png', 格=架格, 心=架心, 行=['平', '斜'], 几格=4, 坡度=.64, 每格走=5, 说明='心 = 轮子压着绳的那一点。斜 = 往右下斜的绳，往左下的整张翻'), 脖根=dict(平=[0, 11], 斜=[round(v) for v in 转点(0, 11, 坡)], 说明='从轮子压绳那一点算，头的 心 对准这里'), 头=dict(图='头.png', 眯='头_眯.png', 格=头格, 心=头心, 行_朝=朝们, 列_摆=摆们, 说明='朝 1 = 右，0 = 正对，-1 = 左。摆 = 度，正的往左荡'), 盯上=dict(图='头_盯上.png', 行_朝=[1, -1], 几格=4, 眼心=[[[round(v) for v in 眼心(d, 0, k[0])] for k in 盯们] for d in (1, -1)]), 眼=dict(图='眼.png', 格=眼格, 心=[16, 16], 列_看x=看x, 行_看y=看y, 说明='前 4 行平时，后 4 行盯上（瞳仁缩小）'), 眼心=[[[round(v) for v in 眼心(d, m)] for m in 摆们] for d in 朝们], 灯从='眼心', 坠='5.4*exp(-(max(|d|-15,0)/62)^1.1)')
        (存 / '滑子.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); q.save(存 / '滑子_光_六处_去色.png'); (存 / '滑子_斜绳_傍晚_盯上_去色.png').unlink(missing_ok=True); 样 = Image.new('RGB', (480, 1620)); 样.paste(L[14].crop((160, 236, 280, 266)).resize((480, 270), 0), (0, 1080)); 样.paste(L[30].crop((118, 176, 142, 212)).resize((480, 270), 0), (0, 1350)); 样.paste(L[36], (0, 0)); 样.paste(L[112], (0, 270)); 样.paste(L[36].crop((250, 120, 330, 206)).resize((480, 270), 0), (0, 540)); 样.paste(L[112].crop((240, 200, 320, 262)).resize((480, 270), 0), (0, 810)); pal = 样.quantize(255, dither=0); G = [大(q, 2).quantize(palette=pal, dither=0) for q in L]; G[0].save(存 / '滑子_来回一趟.gif', save_all=True, append_images=G[1:], duration=50, loop=0, optimize=False, disposal=1)
