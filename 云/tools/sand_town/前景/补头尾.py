"""（第 6 轮起 风蚀石、大风筝 由 重画.py 出，这里只剩五件）七件上下都贴屏幕边的前景，各补画一头（2026-12-25 第 5 轮，sand-build 要的：换层时整件挪走，不露切平的一头）。
原来的画法不改：照 件.py 里那个函数的原文，只把画布往外加长（同一组随机数，形状一格不差），原图原样贴回去，外头那截用新画的，再给它一个真的末梢。
  python3 -B 补头尾.py 看 图.png [件…]     python3 -B 补头尾.py 出 [件…]   → 重画/补头尾/{件}.png（会晃的是 {件}_动.png，七格）、补头尾.json"""
import inspect, json; import 件 as J_; from 重画 import *; from 笔 import 档次, bend
重 = dict(木柱=20, 滑轮架=36, 大风筝=14, 粗根=20)      # 样张里那张图最下面这几行是照最后一行重复出来的（12-25 凑长度用的）。往下补的三件，这几行也换成真画的
旧图 = CLOUD / 'art/sand_town/前景/样张/件'; 出处 = OUT / '补头尾'; 收 = {}
#      名字: (补哪头, 补多长, 画布那句, 换成, 会晃吗, 横着多出几格)
表 = dict(木柱=('上', 40, 'F(110, 330, 131, UP)', 'F(110, 330, 131, UP + 40)', 1), 窑口=('上', 40, 'F(560, 350, 141)', 'F(560, 350, 141, 40)', 0), 石拱=('上', 62, 'F(400, 350, 621, UP)', 'F(400, 350, 621, UP + 62)', 0),
         滑轮架=('下', 60, 'F(256, 330, 711, UP)', 'F(256, 426, 711, UP)', 1), 粗根=('下', 78, 'F(170, 340, 191, UP)', 'F(170, 438, 191, UP)', 0))
class 往下:                                             # 同一块板子，y 从低 k 格的地方算起
    def __init__(s, s0, k): s.__dict__.update(s0=s0, k=k, Y=s0.Y - k)
    def __getattr__(s, a): return getattr(s.s0, a)
    def __setattr__(s, a, v): setattr(s.s0, a, v)
    def tube(s, P, *a, **o): return s.s0.tube([(x, y + s.k) for x, y in P], *a, **o)
    def stone(s, x, y, *a, **o): return s.s0.stone(x, y + s.k, *a, **o)
def 头_木柱(s, q):
    """锯平的柱头，有点斜，劈开一道；缠过绳，绳头翘着，边上还钉着半截横档。"""
    X, Y = s.X, s.Y; s.tube([(47, -78), (46, -40)], 24, 24, 木, 6, 0, .10); s.tint((Y < -40) & (np.abs(np.sin(X * .62 + 2.2 * s.nz(20, 90, 5) * 4)) < .24), -.10); 顶 = -76 + .10 * (X - 46) + 1.5 * np.sin(X * 1.1); s.cut(Y < 顶); s.tint((s.M >= 0) & (Y < 顶 + 4), .16); s.tint((s.M >= 0) & (np.abs(X - 50 - (Y + 76) * .12) < 1.1) & (Y < -58), -.30); bind(s, 46, -55, 27, 4, .05, 绳, 26); s.tube([(57, -54), (64, -50), (66, -43)], 2.6, 1.8, 绳, 27, .04, twist=5)
def 头_窑口(s, q):
    """拱顶上压着的土和碎砖，长了几丛干草。"""
    X, Y = s.X, s.Y; r = np.random.default_rng(5)
    for i in range(46):
        a = math.radians(r.uniform(236, 288)); x, y = 268 + 254 * math.cos(a), 236 + 254 * math.sin(a); k = r.uniform(4, 9)
        if y < 4: s.stone(x, y + 2, k * 1.5, k * .8, k * .6, 土 if r.uniform() < .7 else 砖, 1 + r.uniform(0, 4), r.uniform(-.1, .06), 2.3, .25)
    for x, n, h, l in ((226, 7, 20, -.2), (262, 9, 25, .1), (301, 6, 17, .3)): s.tuft(x, -14 if x < 300 else -10, n, h, 14, 2.4, 草, 0, l)
    右脚_窑口(s)
def 右脚_窑口(s):
    """第四轮 19：右边原来是一根齐头的砖柱，还比拱该落的地方偏里 28 格，像凭空立着。挪回拱的弧线上：砖墩往上弯出几块拱石才断，断口一高一低；背后压着塌下来的土，草根从断口搭下来；掉下来那一段拱还连着灰缝，斜躺在脚边。"""
    X, Y = s.X, s.Y; r = np.random.default_rng(1419); s.cut((X > 404) & (Y > 150)); cx, cy, ri = 268, 236, 206
    土沿 = np.interp(X, [470, 486, 504, 520, 536, 548, 559], [236, 186, 176, 196, 236, 290, 352]) + 9 * s.nz(18, 300, 61) + 4 * s.nz(6, 300, 62); m = (Y > 土沿) & (X > 484) & (X < 558 + 5 * s.nz(300, 10, 63)); s.put(m, 1 + 1.6 * s.nz(20, 12, 64), 土, -.10 + .10 * s.nz(34, 10, 65)); s.tint(m & (Y < 土沿 + 2.4), .14)
    for i in range(30): x = r.uniform(496, 552); y = float(np.interp(x, X[0], 土沿[0])) + r.uniform(3, 120); y < 346 and s.stone(x, y, r.uniform(4, 10), r.uniform(3, 6), 4, 土 if r.uniform() < .6 else 砖, 3, r.uniform(-.10, .06), 2.3, .25)
    s.put((X > 476) & (X < 519) & (Y > 232), 4 + 0 * X, 土, -.22, .3); wall(s, 473, 521, 230, 352, 5, None, 15)      # 墩子
    for 圈, (r0, r1, 尽) in enumerate(((206, 229, -29), (229, 253, -40))):      # 两圈拱石，里圈断得早
        a = -1.
        while a > 尽:
            b = a - r.uniform(7.4, 9.4); A = math.radians((a + b) / 2); R = (r0 + r1) / 2; 松 = 1.5 if b < 尽 else 0; x, y = cx + R * math.cos(A) + 松 * 2, cy + R * math.sin(A) + 松; L = math.radians(a - b) * R - 1.8; T = A + math.pi / 2 + 松 * .06; s.plank(x - L / 2 * math.cos(T), y - L / 2 * math.sin(T), x + L / 2 * math.cos(T), y + L / 2 * math.sin(T), r1 - r0 - 1.8, 砖, 9 + 圈, r.uniform(-.12, .09), 4, .06, 0, .62); a = b
    圆 = np.hypot(X - cx, Y - cy); 角 = np.degrees(np.arctan2(Y - cy, X - cx)); s.put((圆 > 208) & (圆 < 250) & (角 < 2) & (角 > np.where(圆 < 229, -27, -37) + 4 * s.nz(7, 7, 66)), 4 + 0 * X, 土, -.22, .3)      # 灰缝
    for P, w in (([(452, 98), (447, 118), (440, 138), (444, 158)], 3.4), ([(458, 104), (462, 126), (456, 150), (458, 176), (452, 190)], 2.6), ([(446, 112), (436, 124), (433, 140)], 2.)): s.tube(P, w, 1.1, 木, 26, .06, .12)
    s.tuft(486, 176, 7, 22, 16, 2.4, 草, 6, .2); s.tuft(520, 200, 5, 15, 12, 2.2, 草, 6, .4)
    a0 = math.radians(-24); u0, v0 = math.cos(a0), math.sin(a0)                 # 躺着的那一段：四块还粘在一起，略带弧
    for i in range(4):
        d = (i - 1.5) * 25; k = a0 + (i - 1.5) * .13; x, y = 424 + d * u0, 326 + d * v0 + .006 * d * d; s.plank(x - 11.4 * math.cos(k), y - 11.4 * math.sin(k), x + 11.4 * math.cos(k), y + 11.4 * math.sin(k), 23, 砖, 30 + i % 2, r.uniform(-.10, .08), 4, .06, 0, .62)
    q = np.abs((X - 424) * v0 - (Y - 326) * u0 + 0) < 9; s.put(q & (np.abs((X - 424) * u0 + (Y - 326) * v0) < 44), 24 + 0 * X, 土, -.20, .3)
    for i in range(16): x = r.uniform(366, 470); s.stone(x, 349 - abs(r.normal(0, 7)), r.uniform(4, 9), r.uniform(3, 6), 4, 砖 if r.uniform() < .5 else 土, 33, r.uniform(-.10, .06), 2.6, .22)
def 头_石拱(s, q):
    """塌剩的一团洞顶：顶上让石头砸得高低不平，几块碎石搁在上头。"""
    X, Y = s.X, s.Y; 沿 = np.interp(X, [116, 124, 146, 178, 214, 262, 306, 340, 372, 392, 400], [-44, -58, -70, -88, -84, -100, -92, -95, -78, -62, -44]) + 9 * s.nz(26, 300, 51) + 5 * s.nz(8, 300, 52); s.cut((Y < -44) & ((Y < 沿) | (X < 117 + 3 * np.sin(Y * .5)) | (X > 387 + 2 * np.sin(Y * .4) - .25 * np.clip(-60 - Y, 0, 40)))); s.tint((s.M >= 0) & (Y < 沿 + 3) & (Y < -44), .10)
    for x, a, b in ((166, 9, 6), (238, 14, 9), (252, 7, 5), (322, 11, 7), (376, 7, 5)): y = float(np.interp(x, [116, 146, 178, 214, 262, 306, 340, 372, 392], [-44, -70, -88, -84, -100, -92, -95, -78, -62])); s.stone(x, y + 2, a, b, b * .8, 石, 14, .04, 2.6, .22)
def 头_滑轮架(s0, q, k=36):
    """柱脚削尖了，包过一圈铁皮；拉绳垂到头，打个疙瘩，散开几股麻。"""
    s = 往下(s0, k); X, Y = s.X, s.Y; s.tube([(204.8, 322 - k), (203, 380)], 14.2, 14, 木, 6, 0, .08); 半 = np.interp(Y, [350, 378], [8, .8]); s.cut((Y > 350) & (np.abs(X - 203.6) > 半) & (X > 185)); s.tint((Y > 352) & (X > 185) & (X < 203), -.12); s.tint((Y > 350) & (X > 185) & (np.abs(X - 206) < 1), .12); s.put((np.abs(X - 204) < 8.6) & (Y > 339) & (Y < 347), 16 - .1 * (X - 204) ** 2, 铁, .04); [s.stone(x, 343, 1.3, 1.3, 1.5, 铁, 18, .2, 2, 0) for x in (200, 207)]
    s.tube([(147.2, 326 - k), (150, 345), (151 + .4 * q, 356)], 4.4, None, 绳, 3, -.02, twist=6); s.stone(151 + .4 * q, 359, 5, 4.6, 4, 绳, 8, .05, 2, .2); [s.tube([(151 + .4 * q, 361), (151 + u * .5 + .6 * q, 368), (151 + u + .9 * q, 361 + l)], 2, 1.4, 绳, 4, .02 * u) for u, l in ((-4, 14), (-1, 18), (2, 16), (5, 12))]
def 头_大风筝(s0, q, k=14):
    """竹竿的末梢：斜着一刀削开的，露出空心，上头两道竹节。"""
    s = 往下(s0, k); X, Y = s.X, s.Y; s.tube([(183.4, 322 - k), (181, 352), (180, 376)], 10.8, 11, 席, 2, .02, .04); 斜 = 372 - 1.9 * (X - 175); s.cut((Y > 斜) & (Y > 330) & (X > 165)); s.tint((s.M >= 0) & (Y > 斜 - 7) & (Y > 330) & (X > 165), .12); s.tint((s.M >= 0) & (np.abs(Y - 斜 + 5) < 2) & (np.abs(X - 180) < 3), -.34)
    for y in (326, 346): m = (s.M >= 0) & (X > 165); s.Z += np.where(m & (np.abs(Y - y) < 1.6), 1.4, 0); s.tint(m & (Y > y + 1.3) & (Y < y + 3), -.16); s.tint(m & (np.abs(Y - y) < 1), .08)
def 头_粗根(s0, q, k=20):
    """主根越往下越细，末梢分成三岔，挂着细须；另一条绕到前头去，也收成一个尖。"""
    s = 往下(s0, k); s.tube([(93.6, 334 - k), (100, 362), (96, 388), (102, 408)], 25, 3, 木, 8, 0, .20); s.tube([(98, 362), (112, 380), (116, 398)], 9, 1.8, 木, 6, -.02, .15); s.tube([(97, 372), (84, 390), (82, 406)], 7, 1.6, 木, 9, .02, .15); s.tube([(44, 332 - k), (32, 358), (37, 378), (32, 396)], 10, 1.6, 木, 18, .03, .2)
    for P in ([(112, 380), (120, 386), (124, 397)], [(84, 390), (77, 396), (75, 405)], [(34, 362), (24, 371), (22, 382)], [(37, 378), (45, 386), (47, 395)], [(97, 388), (91, 397), (92, 407)]): s.tube(P, 2, 1.3, 木, 5, -.02, e=.4)
def 画(n, q=0.):
    边, 长, a, b, _ = 表[n]; 源 = inspect.getsource(getattr(J_, n)); assert 源.count(a) == 1 and 源.count('return ') == 1, n
    源 = 源.replace(a, b).replace('return ', f'头_{n}(s, q); return '); it = J_.ITEMS[n]; 档次['现'] = ('地下' if it[0] in ('老窑', '地下', '暗渠') else '') + ('近' if it[1] > 1.5 else '远'); 档次['倍'] = 1.; 档次['自己'] = None
    ns = dict(vars(J_)); ns.update({f'头_{n}': globals()[f'头_{n}']}); exec(源, ns); return ns[n](q)
def 接(n, 旧, 新):
    """原图贴回去；切口那三行原来有一道切平的亮边，换成新画的。外头那截的深浅照接缝两边对一下。"""
    边, 长 = 表[n][:2]; h, w = 旧.shape[:2]; o = 新.copy(); r = 重.get(n, 0)
    if 边 == '上' and r: o = np.vstack([o, np.repeat(o[-1:], r, 0)])
    if 边 == '下': 旧 = 旧[:h - r]; 长 += r; h -= r
    assert o.shape == (h + 长, w, 4), (n, o.shape, 旧.shape); y0 = 长 if 边 == '上' else 0; 缝 = slice(长 + 4, 长 + 16) if 边 == '上' else slice(h - 16, h - 4); 旧缝 = 旧[4:16] if 边 == '上' else 旧[h - 16:h - 4]
    m = (旧缝[..., 3] > 0) & (o[缝][..., 3] > 0); 差 = (旧缝[m][:, :3].astype(float).mean(0) + 1) / (o[缝][m][:, :3].astype(float).mean(0) + 1); 色 = np.unique(旧[旧[..., 3] > 0][:, :3], axis=0).astype(float); 外 = o[..., 3] > 0; v = np.clip(o[外][:, :3] * 差, 0, 255); k = np.concatenate([((v[i:i + 4000, None] - 色[None]) ** 2).sum(-1).argmin(1) for i in range(0, len(v), 4000)]); o[外, :3] = 色[k]      # 只用原图有的颜色
    留 = slice(3, h) if 边 == '上' else slice(0, h - 3); 保 = o.copy(); o[y0 + 留.start:y0 + 留.stop] = 旧[留]
    if n == '窑口': o[y0 + 30:, 404:] = 保[y0 + 30:, 404:]; o[y0 + 316:, 360:404] = 保[y0 + 316:, 360:404]      # 右脚用新画的，别处一格不动
    return o, 差
def 全(n):
    if 表[n][4]: a = np.array(Image.open(旧图 / f'{n}_动.png').convert('RGBA')); w = a.shape[1] // 7; return np.hstack([接(n, a[:, i * w:i * w + w], 画(n, q))[0] for i, q in enumerate(Q)])
    return 接(n, np.array(Image.open(旧图 / f'{n}.png').convert('RGBA')), 画(n))[0]
if __name__ == '__main__':
    名 = (sys.argv[3:] if sys.argv[1] == '看' else sys.argv[2:]) or list(表)
    if sys.argv[1] == '看':
        I = [Image.fromarray(接(n, np.array(Image.open(旧图 / f'{n}.png').convert('RGBA')), 画(n))[0]) for n in 名]; W = Image.new('RGB', (sum(i.width + 8 for i in I), max(i.height for i in I)), (226, 176, 140)); x = 0
        for i in I: W.paste(i, (x, 0), i); x += i.width + 8
        W.save(sys.argv[2])
    else:
        出处.mkdir(exist_ok=True)
        def 锯(a):      # 第 7 轮：木柱上那根横枝原来顶到画布右边，切成一条竖边；锯短，留个斜的断头
            for i in range(0, a.shape[1], 110):
                c = a[:, i:i + 110]; r = np.flatnonzero(c[:, 109, 3]); r = r[np.r_[True, np.diff(r) < 3].cumprod() > 0]; y0, y1 = r[0] - 2, r[-1] + 14
                for y in range(y0, y1): k = 99 - (y - y0) // 4 + (y % 3 == 0); on = c[y, k - 3:k, 3].min() > 0; c[y, k:, 3] = 0; c[y, k:, :3] = 0; c[y, k - 2:k, :3] = np.where(on, (104, 66, 46), c[y, k - 2:k, :3])
            return a
        for n in 名: Image.fromarray(锯(全(n)) if n == '木柱' else 全(n)).save(出处 / (n + ('_动' if 表[n][4] else '') + '.png'))
