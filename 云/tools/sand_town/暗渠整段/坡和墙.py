"""暗渠第二批细稿：碎陶片堆成的坡（镇 2350～2640，台阶底下）、旧护墙（镇 4497～4752，东头台阶底下）、水窖后门进来那一屏的灯洞（镇 1650～1820）。
坡和墙画在土断面上（叠在 渠底土 上面、近岸 下面）；后门画在洞壁上。坐标是暗渠的（镇坐标减 (640,-1960)）。
  python3 -B 坡和墙.py        写 art/sand_town/暗渠整段/待审/坡和墙/"""
from 拱和棚 import *
OUT = CL / '云/art/sand_town/暗渠整段/待审/坡和墙'; G_ = CL / 'cloud_steam/art/jing/新/渠'
def 土底(i, x0, w):
    """主层加上盖在它上面的渠底土。回 (图, 哪里是土)"""
    d = CL / f'cloud_steam/art/newlook/areas/sand_qu_x{i}'; im = Image.open(d / 'main.png').convert('RGBA'); J = json.loads((CL / 'cloud_steam/data/maps/sand_jing.json').read_text())['wide']; q = next(q for q in J if q['pic'].endswith(f'渠底土_x{i}.png')); t = Image.open(G_ / f'渠底土_x{i}.png').convert('RGBA'); k = (i - 1) * 1200
    全 = Image.new('RGBA', (1200, 560)); 全.alpha_composite(im); 全.alpha_composite(t, (q['at'][0] - 640 - k, q['at'][1] + 1400)); a = np.array(全)[:, x0 - k:x0 - k + w]; return a, a[..., 3] > 0
年 = [('红', .330, .064, 34), ('米', .372, .046, 38), ('黑', .238, .030, 28), ('赭', .340, .056, 42), ('粉', .345, .046, 28), ('褐', .290, .048, 32), ('红', .325, .062, 34), ('米', .350, .046, 38), ('褐', .275, .044, 30)]      # 一年一年倒下来的颜色，从上往下
def 色(B, m, l, C, h):
    l = np.round(np.asarray(l) * np.ones(B.X.shape) * 45) / 45; q = np.stack([l[m], np.full(m.sum(), C * math.cos(math.radians(h))), np.full(m.sum(), C * math.sin(math.radians(h)))], -1); B.a[m, :3] = KG.lab2rgb(q); B.a[m, 3] = 255
def 窗(B, c, x, y, r): return win(B, c, x - r, y - r, x + r, y + r)
def 片(B, clip, x, y, n, 厚, 角, 弯, L0, C, h, r):               # 一片碎陶：弯弯的一小条，上沿亮，断口浅
    W, c = 窗(B, clip, x, y, n + 4); dx, dy = W.X - x, W.Y - y; u, v = dx * math.cos(角) + dy * math.sin(角), -dx * math.sin(角) + dy * math.cos(角); v = v + 弯 * ((u / n) ** 2 * 4 - .4); a = n / 2 * (1 - .16 * np.clip(v / 厚 + .5, 0, 1)); m = c & (np.abs(u) < a) & (np.abs(v) < 厚 / 2)
    if m.sum() < 5: return
    s = c & ~m & np.roll(m, 1, 0); 崖石.调(W, s, -.035); l = L0 + .050 * (v < -厚 / 2 + 1.1) - .045 * (v > 厚 / 2 - 1.1) + .035 * (u > a - 1.2) + .008 * np.round(r * 3); 色(W, m, l, C, h)
def 罐(B, clip, x, y, w, h, 角, L0, C, 色相, 留, sd):               # 半只罐子：侧躺着，破口里看得见里头的凹面
    W, c = 窗(B, clip, x, y, max(w, h)); dx, dy = W.X - x, W.Y - y; u, v = dx * math.cos(角) + dy * math.sin(角), -dx * math.sin(角) + dy * math.cos(角); q = v / h + .5; 半 = np.interp(q, [0, .06, .14, .22, .46, .72, .94, 1], [.40, .44, .30, .34, .5, .46, .28, .26]) * w; 形 = c & (q >= 0) & (q <= 1) & (np.abs(u) < 半); 破 = u / w * .9 + (q - .5) * .7 > 留 + .10 * wave(q * 40, 7, sd) + .05 * wave(q * 40, 2.6, sd + 1); 外 = 形 & ~破; 里 = 形 & 破 & (u / w * .9 + (q - .5) * .7 < 留 + .30)
    崖石.调(W, c & ~形 & (np.roll(np.roll(形, 3, 0), -2, 1)), -.045); t = u / np.maximum(半, 1); 光 = -(math.cos(角) * t) * .5 - (math.sin(角) * t) * 0; 向 = -(dx * .35 + dy) / (max(w, h) * .5)
    色(W, 外, L0 + .085 * np.clip(向, -.9, .9) + .03 * (np.abs(q - .06) < .035) - .05 * (np.abs(q - .13) < .03) - .035 * (np.abs(q - .40) < .018) - .035 * (np.abs(t) > .88), C, 色相); 色(W, 里, .232 + .05 * np.clip(dy / h, 0, 1), .044, 28); 色(W, 外 & grow(破 & 形, 1), L0 + .12, C * .8, 色相 + 8)
def 陶坡(B, 土):
    底子 = B.a.copy(); X, Y = B.X, B.Y; r = np.random.default_rng(9901); θ = math.atan2(142, 200); ux, uy = -math.cos(θ), math.sin(θ); 沿 = lambda X_, Y_: ((X_ - 1960) * ux + (Y_ - 820) * uy, -((X_ - 1960) * uy - (Y_ - 820) * ux) * -1)
    def 位(X_, Y_): s = (X_ - 1960) * ux + (Y_ - 820) * uy; D = (X_ - 1960) * math.sin(θ) + (Y_ - 820) * math.cos(θ); return s, D
    平 = lambda X_: 1002 - .10 * (X_ - 1740) + 6 * wave(np.asarray(X_, float), 47, 9905) + 2.6 * wave(np.asarray(X_, float), 13, 9906)      # 当年的地面：陶片倒在平地上，底是平的
    顶_ = lambda s: np.interp(s, [-30, 0, 34, 70, 104, 150, 186, 215, 245, 300], [22, 19, 13, 19, 12, 17, 23, 15, 19, 30]) + 2.2 * wave(np.asarray(s, float), 23, 9907) + 1.2 * wave(np.asarray(s, float), 7, 9935)
    厚 = [13, 15, 6, 17, 10, 19, 12, 21, 60]; 界 = np.cumsum([0] + 厚[:-1])
    def 层号(s_, D_, 抖=0.): D_ = D_ - 顶_(s_); e = np.stack([b * (1 + .0 * D_) + 5.5 * wave(np.asarray(s_, float) + 91 * n, 61, 9910 + n) * (n > 0) + 2 * wave(np.asarray(s_, float), 17, 9920 + n) * (n > 0) for n, b in enumerate(界)]); return np.clip((D_[None] + 抖 >= e).sum(0) - 1, 0, 8)
    s, D = 位(X, Y); 右 = 1962 + 5 * wave(Y, 23, 9908) + 2 * wave(Y, 7, 9909) - .25 * (Y - 834); 里 = 土 & (D > 顶_(s)) & (Y < 平(X)) & (X < 右 + 9 * bn(X, Y, 15, 9, 9934)) & (X > 1690)
    暗_ = lambda x_, y_: -.030 * np.clip((D_of(x_, y_) - 30) / 80, 0, 1) - .030 * np.clip((x_ - 1915) / 45, 0, 1) - .020 * np.clip((1745 - x_) / 40, 0, 1)
    D_of = lambda x_, y_: 位(x_, y_)[1]
    k = 层号(s, D)
    for i, (_, l, C, h) in enumerate(年): m = 里 & (k == i); 色(B, m, l - .080 + 暗_(X, Y) + .014 * (bn(X, Y, 7, 4, 9926 + i) > .1), C * .8, h)
    盖 = lambda x_, y_: bn(x_, y_ + .55 * x_, 47, 17, 9930) + .35 * bn(x_, y_, 11, 7, 9931) + 1.5 * np.clip((x_ + .25 * (y_ - 834) - 1905) / 60, 0, 1) ** 1.5 - .3 * np.clip((875 - y_) / 40, 0, 1)      # 有的地方叫土盖住了
    件 = []
    while len(件) < 620:
        x, y = r.uniform(1695, 1965), r.uniform(830, 1004); i, j = int(y) - B.y0, int(x) - B.x0
        if 里[i, j] and 盖(np.array(x), np.array(y)) < .60: 件.append((float(D_of(x, y)), x, y))
    for D0, x, y in sorted(件, reverse=True):                   # 底下的先放，后来倒的压在上头
        s0 = np.array([(x - 1960) * ux + (y - 820) * uy]); i = int(层号(s0, np.array([D0]), r.normal() * .8)[0]); _, l, C, h = 年[i]; 大 = r.random() ** 1.9; n = 7 + 15 * 大
        片(B, 里, x, y, n, 3.2 + 3.6 * 大 + r.uniform(0, 1), -θ * r.uniform(.6, 1.1) + r.normal() * .40, r.uniform(-.6, 2.2) * (1 + 大), l + 暗_(x, y) + r.normal() * .013, C * r.uniform(.9, 1.1), h + r.normal() * 2.5, r.uniform(-1, 1))
    被 = 里 & (盖(X, Y) > .66); B.a[被] = 底子[被]; 崖石.调(B, 被 & ~np.roll(被, 1, 0), .030); 崖石.调(B, ~被 & 里 & np.roll(被, -2, 0), -.03)      # 土盖住的地方就是原来的土
    for x, y, w, h, 角, i, 留, sd in ((1888, 918, 36, 44, -1.05, 1, .20, 9921), (1826, 972, 32, 36, .50, 0, .10, 9925), (1893, 984, 28, 25, -.30, 3, .00, 9929)): _, l, C, h_ = 年[i]; 罐(B, 里, x, y, w, h, 角, l - .018 + .5 * float(暗_(x, y)), C, h_, 留, sd)
    for x, y in ((1880, 938), (1899, 937), (1818, 989), (1838, 988), (1884, 995), (1901, 995)):      # 半埋着：前头再压几片
        for _ in range(3): 片(B, 里, x + r.normal() * 5, y + r.normal() * 2, r.uniform(7, 13), 3.4, -.3 + r.normal() * .5, 1.2, .325 + r.normal() * .03, .052, 36, 0)
    for x, d, n, 角 in ((1716, 5, 8, .3), (1722, 8, 5, -.6), (1768, 4, 10, -.15), (1843, 5, 7, -.4), (1851, 8, 5, .5), (1912, 6, 9, -.2)): y = float(平(x)) + d; 片(B, 土, x, y, n, 3.0, 角, 1.6, .285, .048, 32, 0); 崖石.调(B, 土 & (np.abs(X - x) < n * .6) & (np.abs(Y - y - 3) < 1), -.02)      # 踩进老地面里的几片，三三两两
    for s0, n, 角 in ((22, 11, -1.5), (61, 13, -.15), (97, 10, -1.2), (133, 14, -.3), (171, 9, -1.4), (228, 12, -.2)): D0 = float(顶_(np.array(s0))) - 1; x, y = 1960 + s0 * ux + D0 * math.sin(θ), 820 + s0 * uy + D0 * math.cos(θ); 片(B, 土, x, y, n, 4.6, 角, .8, .335, .058, 34, 0)      # 上沿支棱出来的几片
def 护墙(B, 土):
    X, Y = B.X, B.Y; 台 = np.interp(X, [3850, 4000, 4028, 4060, 4112], [872, 772, 774, 800, 826]) + 7; 底 = np.interp(X, [3850, 3890, 3960, 4040, 4120], [902, 918, 902, 888, 850]) + 6 * bn(X, Y, 31, 17, 9951) + 2 * wave(X, 7, 9952)
    m, l, 缝, 随 = 石墙(X, Y, 772, 930, lambda y: np.interp(y, [772, 872, 930], [3985, 3862, 3862]), lambda y: np.interp(y, [772, 830, 930], [4060, 4104, 4070]), 9953, (9, 17), (16, 40), 9); m &= 土 & (Y > 台)
    啃 = np.clip((Y - 底 + 16) / 16, 0, 1); 整 = np.floor((X + 9 * (np.floor(Y / 13) % 3)) / 26); 露 = np.interp(整 * 26, [3850, 3890, 3960, 4040, 4120], [902, 922, 908, 892, 864]); m &= Y < 露 + 7 * 随 + 1.5 * bn(X, Y, 9, 5, 9969)
    崖石.调(B, 土 & ~m & (np.roll(np.roll(m, 4, 0), 4, 1) | grow(m, 1)), -.026)
    明 = .292 + .030 * np.clip((X - 3960) / 120, 0, 1) - .030 * np.clip((Y - 850) / 60, 0, 1) + .012 * bn(X, Y, 80, 40, 9954) - .030 * (Y < 台 + 3); 抹 = np.clip(.45 + 1.5 * bn(X, Y, 43, 23, 9955) + .4 * bn(X, Y, 9, 7, 9956), 0, 1); L(B, m, np.where(缝, 明 - .065 + .046 * 抹, 明 + l * (1 - .5 * 抹)), EARTH, 0)
    # 水印：从前水涨到这儿，底下一截潮、发绿；石缝里几撮苔
    线 = 838 + 2 * wave(X, 41, 9957) + 1.2 * wave(X, 9, 9958); 潮 = m & (X > 3990) & (Y > 线) & (Y < 线 + 17 + 5 * wave(X, 13, 9959)); 崖石.调(B, 潮, -.026); L_ = m & (np.abs(Y - 线) < 1) & (X > 3990) & (bn(X, 0 * X, 19, 9, 9960) > -.2); 崖石.调(B, L_, .035)
    苔 = m & (bn(X, Y, 17, 8, 9961) + .5 * bn(X, Y, 5, 4, 9962) > .62 - .25 * 缝) & (Y > 线 - 5) & (X > 3970); 色(B, 苔, .285 + .035 * (bn(X, Y, 4, 3, 9963) > .1), .050, 112)
    # 塌掉的一块：石头滚下去了，里头的土往外流
    洞 = m & (((X - 3972) / 17) ** 2 + ((Y - 862) / 11) ** 2 + .55 * bn(X, Y, 11, 8, 9964) < 1); L(B, 洞, .222 + .014 * (bn(X, Y, 9, 5, 9965) > .2), EARTH, 0);
    半宽 = np.interp(Y, [862, 872, 884, 898, 908, 918], [7, 9, 15, 27, 40, 46]) + 3 * wave(Y, 11, 9966) + 2 * bn(X, Y, 9, 5, 9972); 偏 = X - 3974 - .10 * (Y - 862); 流 = 土 & (Y > 865 + 3 * wave(X, 9, 9967)) & (np.abs(偏) < 半宽) & (Y < 916 - .010 * 偏 ** 2 + 2 * wave(X, 17, 9968)); t = 偏 / 半宽
    L(B, 流, .272 + .030 * (t > .15) * (t < .8) - .018 * (t < -.45) + .018 * (bn(X - .5 * (Y - 862) * np.sign(t), Y, 6, 15, 9970) > .25) - .016 * (bn(X, Y, 15, 5, 9971) > .4) - .022 * np.clip((Y - 900) / 14, 0, 1), EARTH, 1); 崖石.调(B, 土 & ~流 & (np.roll(流, 3, 1) | np.roll(流, 2, 0)), -.022)
    for i, (x, y, w, h) in enumerate(((3950, 909, 17, 10), (3994, 911, 22, 13), (4013, 913, 9, 6), (3971, 916, 11, 7), (3979, 889, 8, 5))): 崖石.块(B, 土, x, y, w, h, 9970 + i, .285, .7)
灯门 = (1032, 947)
def 后门(B, 壁, 源):
    """源：洞壁原图（取坑里那只灯洞的样子）。墙上那片格子印先抹成土层，再点一盏灯，光一圈一圈往外淡成深暖褐"""
    X, Y = B.X, B.Y; lab = KG.rgb2lab(B.a[..., :3]); 区 = 壁 & (X > 1008) & (X < 1190) & (Y > 902) & (Y < 992); 淡 = np.clip((X - 1085) / 100, 0, 1); 层 = .016 * (bn(X, Y + .05 * X, 74, 7, 9981) > .2) - .016 * (bn(X, Y + .05 * X, 60, 6, 9982) > .35) + .010 * (bn(X, Y, 17, 6, 9983) > .4) - .012 * np.clip((Y - 965) / 25, 0, 1); 平 = 区 & (.30 * bn(X, Y, 31, 5, 9984) + .16 * bn(X, Y, 9, 4, 9986) + .5 > 淡); 色(B, 平, .286 + 层, .064, 28)
    d = np.hypot((X - 灯门[0]) / 104, (Y - 灯门[1] - 4) / 60) + .10 * bn(X, Y, 19, 9, 9985) + .05 * bn(X, Y, 6, 4, 9987); k = np.floor(np.clip(1 - d, 0, 1) ** 1.35 * 7 + .5) / 7; 崖 = 壁 & (Y > 896) & (Y < 992) & (k > 0) & (X > 1000); lab = KG.rgb2lab(B.a[..., :3]); lab[..., 0] += .200 * k; lab[..., 1] += .050 * k; lab[..., 2] += .052 * k; B.a[崖, :3] = KG.lab2rgb(lab)[崖]
    sx, sy = 灯[0] - 灯门[0], 灯[1] - 灯门[1]
    for y in range(灯门[1] - 14, 灯门[1] + 13):
        for x in range(灯门[0] - 16, 灯门[0] + 17):
            i, j = y - B.y0, x - B.x0; e = math.hypot((x - 灯门[0]) / 12, (y - 灯门[1] + 3) / 11.5) + .20 * float(bn(np.array(x), np.array(y), 6, 5, 9601))
            if e < 1 and 壁[i, j]: B.a[i, j] = 源[y + sy - 560, x + sx]
    地光 = np.zeros(X.shape + (4,), np.uint8); return 地光
def 裁(B, m, 名, 件, 层, 大=OUT):
    ys, xs = np.nonzero(m); y0, y1, u0, u1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; Image.fromarray(np.where(m[..., None], B.a, 0)[y0:y1, u0:u1].astype(np.uint8)).save(大 / f'{名}.png'); 件[名] = dict(镇=[int(u0) + B.x0 + 640, int(y0) + B.y0 - 1960], 大小=[int(u1 - u0), int(y1 - y0)], 层=层[0], over=层[1])
def 出():
    OUT.mkdir(parents=True, exist_ok=True); 件 = {}; 上土 = ('main 8，排在 渠底土 后面（盖在它上头），近岸 下面', ['main', 8])
    a, 土 = 土底(2, 1640, 420); B = Board(1640, 560, 420, 560); B.a[...] = a; 陶坡(B, 土); 裁(B, (B.a != a).any(-1), '陶坡', 件, 上土)
    a, 土 = 土底(4, 3800, 360); B = Board(3800, 560, 360, 560); B.a[...] = a; 护墙(B, 土); 裁(B, (B.a != a).any(-1), '护墙', 件, 上土)
    a, s = 底图((1,), 0, 1200); 壁 = ~s & (a[..., 3] > 0); B = Board(960, 560, 240, 560); B.a[...] = a[:, 960:]; 壁 = 壁[:, 960:]; 后门(B, 壁, a); 裁(B, (B.a != a[:, 960:]).any(-1), '后门', 件, ('cliff 上面、小东西下面', ['cliff', 1]))
    import shutil; shutil.copy(G_ / '灯火_x1_0.png', OUT / '火苗.png'); 件['火苗'] = dict(镇=[1676, -1017], 大小=[5, 7], 格=8, 每格秒=.1, 层='main 7，和坑里那只灯同一张', over=['main', 7])
    件['小东西'] = dict(拿掉=[], 挪={}); (OUT / '位置.json').write_text(json.dumps(件, ensure_ascii=False, indent=1)); print(件)
if __name__ == '__main__': 出()
