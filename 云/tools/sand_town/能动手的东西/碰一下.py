"""看着能拿、其实拿不走的（sand-things，能动手的东西第 1 轮）。
    python3 -B 碰一下.py     → 云/art/sand_town/能动手的东西/：碰/*.png 一格一格横排、碰一下.json（几格、几秒、站哪），改/*.png 换掉的原图
碰：站到跟前按 E，她伸手碰一下，东西自己动一回，看得出为什么拿不走。scripts/poke.gd 读。
改：不给反应，改得不像能拿：五只空木盆（和能坐的那只像）、粮袋上那块粉布（像干粮）、老瘪墙上那块灰铁（像铃）。
原图第一次从 云/planets 抄到 磨前/，以后都从 磨前/ 画，跑几遍一样。"""
import json, shutil; from pathlib import Path; from PIL import Image
G = Path(__file__).resolve().parents[4]; O = G / '云/art/sand_town/能动手的东西'; 游 = G / '云/planets/art/newlook/areas'
for d in ('磨前', '碰', '改'): (O / d).mkdir(parents=True, exist_ok=True)
def 色(h): return (*bytes.fromhex(h), 255)
def 开(块, 名):
    p = O / '磨前' / f'{名}.png'
    if not p.exists(): shutil.copy(游 / 块 / 'props' / f'{名}.png', p)
    return Image.open(p).convert('RGBA')
空 = (0, 0, 0, 0)
class 格:
    """一格。原图左上角放在 (l, t)，四周留的边写在 边 里。"""
    def __init__(s, a, l=0, t=0, r=0, b=0): s.a = a; s.l, s.t = l, t; s.im = Image.new('RGBA', (a.width + l + r, a.height + t + b)); s.im.paste(a, (l, t))
    def 点(s, x, y, c):
        x += s.l; y += s.t
        if 0 <= x < s.im.width and 0 <= y < s.im.height: s.im.putpixel((x, y), 色(c) if isinstance(c, str) else c)
    def 取(s, x, y): return s.a.getpixel((x, y)) if 0 <= x < s.a.width and 0 <= y < s.a.height else 空
    def 线(s, x0, y0, x1, y1, c, 垂=0):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1): u = i / n; s.点(round(x0 + (x1 - x0) * u), round(y0 + (y1 - y0) * u + 垂 * 4 * u * (1 - u)), c)
    def 搬(s, 点们, dx, dy, 底=None):
        """把一组像素挪开，原地补上 底（函数或颜色，不写就挖空）"""
        for x, y in 点们: s.点(x, y, 空 if 底 is None else 底(x, y) if callable(底) else 底)
        for x, y in 点们: s.点(x + dx, y + dy, s.取(x, y))
def 有(a, x0, y0, x1, y1, 要=lambda c: True): return [(x, y) for y in range(y0, y1) for x in range(x0, x1) if a.getpixel((x, y))[3] > 127 and 要(a.getpixel((x, y)))]
表 = {}
def 出(名, 块, 屋, at, 站, 地, 手, 格们, 秒, 响, 边=(0, 0)):
    """at 原图左上角（镇坐标），写出去的都从它算；站 = 站在哪一段够得着；地 = 脚底那一行；手 = 触手尖伸到哪；秒 = [[第几格, 几秒]…]；响 = {第几步: 声音}"""
    w, h = 格们[0].im.size; im = Image.new('RGBA', (w * len(格们), h)); [im.paste(g.im, (i * w, 0)) for i, g in enumerate(格们)]; im.save(O / '碰' / f'{名}.png')
    if 块 + '/' + 名 in 表: raise SystemExit(名)
    表[块 + '/' + 名] = dict(house=f'{块}/{屋}' if 屋 else '', stand=[站[0] - at[0], 站[1] - at[0]], floor=地 - at[1], hand=[手[0] - at[0], 手[1] - at[1]], cell=[w, h], off=list(边), steps=秒, sfx=响)

# ---- 银行柜台：数好的陶片都穿在铁签子上，一提整摞起来，签子焊在盘里
a = 开('sand_huaishu', '银行_数到一半'); L = 有(a, 2, 0, 6, 6); M = 有(a, 7, 1, 11, 6); K = []
for 提, 二, 盘 in ((0, 0, 0), (2, 0, 0), (4, 0, 0), (6, 1, 1), (6, 1, 0), (3, 2, 1), (0, 1, 0), (1, 0, 0)):
    g = 格(a, 1, 8, 1, 0); g.搬(M, 0, -二); g.搬(L, 0, -提)
    if 盘: g.搬(有(a, 0, 6, 9, 9), 0, -1)
    for y in range(6 - 提, 6): [g.点(x, y, c) for x, c in ((3, '6a625c'), (4, 'b8a894'))]
    for y in range(6 - 二, 6): [g.点(x, y, c) for x, c in ((8, '6a625c'), (9, 'b8a894'))]
    K.append(g)
出('银行_数到一半', 'sand_huaishu', 'bank', [518, 144], [508, 552], 180, [521, 147], K, [[0, .5], [1, .07], [2, .08], [3, .3], [4, .12], [3, .16], [5, .05], [6, .06], [7, .07], [6, .05], [0, .1]], {'2': 'wire_scrape', '6': 'tools_clink'}, (1, 8))

# ---- 三把锁：拨一下大的，三把一起晃，柜门只松一丝
a = 开('sand_huaishu', '银行_三把锁的柜子'); 大 = 有(a, 9, 8, 16, 14); 红 = 有(a, 10, 15, 15, 17); 小 = 有(a, 10, 18, 14, 21); K = []
底_ = lambda x, y: a.getpixel((x, y))[:3] and (a.getpixel((x, 7 if y in (12, 17) else 5)) if x not in (13, 14) else a.getpixel((x, 5)))
for d in (0, 1, 2, -1, 1, -2):
    g = 格(a, 0, 0, 0, 0); [g.点(x, y, 底_(x, y)) for x, y in 大 + 红 + 小]
    for q, 顶, k in ((大, 8, d), (红, 15, -d), (小, 18, d)):
        n = max(y for _, y in q) - 顶
        for x, y in q: g.点(x + (0 if y == 顶 else (k > 0) - (k < 0) if y == 顶 + 1 else k), y, a.getpixel((x, y)))      # 锁梁不动，锁身整块挪，锁孔不歪
    if d == 2: [g.点(14, y, '0e0706') for y in range(4, 22) if (14, y) not in 大 + 红 + 小]
    K.append(g)
出('银行_三把锁的柜子', 'sand_huaishu', 'bank', [529, 90], [518, 562], 115, [543, 101], K, [[0, .5], [1, .06], [2, .12], [1, .06], [3, .1], [0, .05], [4, .1], [3, .09], [0, .06], [4, .07], [0, .1]], {'1': 'lid_clink', '4': 'tools_clink', '7': 'lid_clink'})

# ---- 六只箱子，六个主人六种动法
黑 = '140807'
def 箱格(a, 缝, 起, 扣=(), 滑=0, 灰=0, 加=None, 前=None):
    """起 = 数，或者按横着第几列算的函数；滑 = 盖子整块往右几格；加 = 画在缝里的（盖子画完、搭扣以前）；前 = 最后画的"""
    f = 起 if callable(起) else lambda x: 起
    w, h = a.size; g = 格(a, 6, 8, 6, 0); 盖 = 有(a, 0, 0, w, 缝)
    [g.点(x, y, 空) for x, y in 盖]
    for x in range(1, w - 1): [g.点(x, y, 黑) for y in range(缝 - max(0, f(x)), 缝)]
    if 加: 加(g)
    for x, y in 盖: g.点(x + 滑, y - f(x), a.getpixel((x, y)))
    if 扣:
        q = 有(a, *扣); 顶 = min(y for _, y in q); [g.点(x, y, a.getpixel((x, y))) for x, y in q]
        for x in sorted({x for x, _ in q})[1:-1]: [g.点(x, 顶 - k, a.getpixel((x, 顶))) for k in range(1, 顶 - 缝 + f(x) + 1)]
    for n in range((0, 3, 6, 4)[灰]):
        for 边 in (-1, 1): x = (0 if 边 < 0 else w - 1) + 边 * (1 + (n * 3 + 灰 + (边 > 0)) % (2 + 灰)); y = 缝 + (0, 2, -1, 1, 3, -2, 0)[n] - 灰 + (1 if x % 2 else 0); g.点(x, y, ('b98a66', '94694e', '6f4a3a')[灰 - 1])
    if 前: 前(g)
    return g
def 箱(名, 块, 屋, at, 站, 地, 缝, K, 秒, 响, a): 出(名, 块, 屋, at, 站, 地, [at[0] + a.width // 2, at[1] + 缝], K, 秒, 响, (6, 8))

# 淘家上铺：铁搭扣，顶起来拽住，落回去扑灰
a = 开('sand_qu_x2', '上铺的木箱'); 扣 = (14, 3, 20, 9)
箱('上铺的木箱', 'sand_qu_x2', 'tao', [2823, -1230], [2814, 2866], -1204, 4, [箱格(a, 4, 起, 扣, 灰=灰) for 起, 灰 in ((0, 0), (1, 0), (3, 0), (2, 0), (0, 1), (0, 2), (0, 3))],
   [[0, .5], [1, .08], [2, .1], [3, .06], [2, .22], [3, .06], [2, .16], [4, .07], [5, .1], [6, .12], [0, .1]], {'1': 'chair_drag', '4': 'small_click', '7': 'wood_knock'}, a)

# 客人的：捆了两道绳，盖子一格都起不来，绳子绷一下，吱一声。平常也看得见绳，所以原图也换
a = 开('sand_zhenxi', '客人的箱子'); w, h = a.size; 绳位 = (5, 17)
def 捆(g, 绷=0, 颤=0):
    for n, x0 in enumerate(绳位):
        for y in range(-1, h - 1):
            x = x0 + (颤 if 5 <= y <= h - 6 else 0); g.点(x, y - (绷 if y < 1 else 0), ('80624a', '6e523c')[(y + n) % 4 == 0]); g.点(x + 1, y - (绷 if y < 1 else 0), '35201a')
        for x, y, c in ((-1, 9, '80624a'), (0, 9, '9a7a58'), (1, 9, '80624a'), (2, 9, '5a4030'), (-2, 10, '6e523c'), (3, 10, '6e523c'), (3, 11, '5a4030')): g.点(x0 + x + (颤 if x in (-1, 0, 1, 2) else 0), y - 绷, c)
q = 格(a, 0, 0, 0, 0); 捆(q); q.im.save(O / '改' / '客人的箱子.png')
K = [箱格(a, 4, 起, (10, 3, 14, 7), 前=lambda g, 绷=绷, 颤=颤: 捆(g, 绷, 颤)) for 起, 绷, 颤 in ((0, 0, 0), (1, 1, 0), (1, 1, 1), (1, 1, -1), (0, 0, 1))]
箱('客人的箱子', 'sand_zhenxi', 'che', [-720, 319], [-730, -690], 343, 4, K, [[0, .5], [1, .14], [2, .07], [3, .07], [2, .07], [3, .07], [1, .24], [4, .08], [0, .2]], {'1': 'lift_creak'}, a)

# 通铺：合页早掉了，盖子歪到一边，磕在箱沿上，自己滑正
a = 开('sand_yaopo', '通铺的木箱'); w = a.width; 歪_ = lambda 高: (lambda x: round(高 * (1 - x / (w - 1))))
K = [箱格(a, 4, 起, 滑=滑, 灰=灰, 扣=()) for 起, 滑, 灰 in ((0, 0, 0), (歪_(3), 1, 0), (歪_(6), 3, 0), (歪_(7), 4, 0), (歪_(4), 3, 0), (歪_(1), 2, 0), (0, 1, 1), (0, 0, 2))]
箱('通铺的木箱', 'sand_yaopo', 'pu', [1477, 376], [1468, 1516], 400, 4, K, [[0, .5], [1, .07], [2, .08], [3, .42], [2, .08], [4, .08], [5, .1], [6, .16], [7, .12], [0, .1]], {'1': 'chair_drag', '3': 'wood_knock', '7': 'pat'}, a)

# 糖嫂：打开来里头还有一只小箱子，也锁着
a = 开('sand_ji_s2', '糖嫂的床脚箱'); w = a.width
def 小箱(冒):
    def f(g):
        for y in range(冒):
            for x in range(7, w - 7): g.点(x, 5 - 冒 + y, 'd89a5a' if y == 0 else '8a4a32' if y == 3 else 'b06c44' if x % 6 else '7a3e2a')
        if 冒 > 3: [g.点(15 + x, 5 - 冒 + 2 + y, c) for x, y, c in ((0, 0, 'f0c868'), (1, 0, 'f0c868'), (0, 1, 'c9974a'), (1, 1, '3a1c10'), (0, 2, 'c9974a'), (1, 2, 'c9974a')) if y < 冒 - 2]
    return f
K = [箱格(a, 5, 起, 加=小箱(冒), 灰=灰) for 起, 冒, 灰 in ((0, 0, 0), (2, 0, 0), (5, 2, 0), (7, 5, 0), (6, 4, 0), (3, 1, 0), (0, 0, 1))]
箱('糖嫂的床脚箱', 'sand_ji_s2', 'tang', [6804, 289], [6796, 6846], 315, 5, K, [[0, .5], [1, .08], [2, .08], [3, .55], [4, .06], [3, .3], [4, .06], [5, .05], [6, .1], [0, .1]], {'1': 'lift_creak', '4': 'tools_clink', '8': 'wood_knock'}, a)

# 姥姥：顶起来夹着一角花布，盖子落下去，那角布还露在外头，自己一截一截缩回去
a = 开('sand_lg_yao', '姥姥的床脚箱')
def 布(长, 摆=0):
    def f(g):
        for y in range(长):
            宽 = 9 - y; 左 = 4 + y // 2 + round(摆 * y / 6)
            for x in range(max(1, 宽)): g.点(左 + x, 7 + y, 'e8b088' if x == 0 else 'f0d8a8' if (x + y) % 4 == 0 else 'b8604a' if y < 长 - 1 else '8a4032')
    return f
K = [箱格(a, 7, 起, (16, 6, 19, 11), 前=布(长, 摆)) for 起, 长, 摆 in ((0, 0, 0), (1, 1, 0), (3, 4, 0), (3, 7, 1), (0, 7, -2), (0, 7, 2), (0, 5, 0), (0, 3, 0), (0, 1, 0))]
箱('姥姥的床脚箱', 'sand_lg_yao', 'lao', [6855, -1708], [6848, 6898], -1685, 7, K, [[0, .5], [1, .08], [2, .1], [3, .3], [4, .1], [5, .12], [4, .35], [6, .09], [4, .05], [6, .12], [7, .14], [8, .16], [0, .1]], {'1': 'chair_drag', '4': 'wood_knock', '7': 'clay_rub', '10': 'clay_rub'}, a)

# 姐妹：两头各拽一下，左边起来右边不肯，右边起来左边不肯，一齐使劲，谁也没拽开
a = 开('sand_lg_yao', '姐妹的箱子'); w = a.width; 左高 = lambda k: (lambda x: round(k * max(0, 1 - x / (w * .55)))); 右高 = lambda k: (lambda x: round(k * max(0, 1 - (w - 1 - x) / (w * .55))))
K = [箱格(a, 7, 起, (15, 6, 18, 12), 灰=灰) for 起, 灰 in ((0, 0), (左高(3), 0), (左高(5), 0), (右高(3), 0), (右高(5), 0), (lambda x: 左高(4)(x) + 右高(4)(x), 0), (0, 1), (0, 2))]
箱('姐妹的箱子', 'sand_lg_yao', 'jie', [7744, -2291], [7736, 7784], -2265, 7, K, [[0, .5], [1, .07], [2, .24], [1, .05], [0, .05], [3, .07], [4, .24], [3, .05], [0, .05], [5, .3], [6, .08], [7, .12], [0, .1]], {'1': 'chair_drag', '5': 'chair_drag', '9': 'small_click', '10': 'wood_knock'}, a)

# ---- 药柜：按进去一只，别处弹出来一只，按到头又是原来那只
def 药(名, a):
    位 = lambda c, r: (3 + 11 * c, 4 + 8 * r); 抽 = {(c, r): a.crop((*位(c, r), 位(c, r)[0] + 10, 位(c, r)[1] + 8)) for c in range(4) for r in range(6)}; 开_ = 抽[(1, 1)]; K = []
    for 出来 in ([(1, 1), (0, 4)], [(0, 4)], [(3, 2), (0, 4)], [(0, 4), (1, 5)], [(1, 5)], [(1, 5), (3, 0)], [(3, 0), (0, 4)]):
        g = 格(a); [g.im.paste(抽[(q[0], 2)], 位(*q)) for q in ((1, 1), (0, 4)) if q not in 出来]; [g.im.paste(开_, 位(*q)) for q in 出来 if q not in ((1, 1), (0, 4))]; K.append(g)
    return K
K = 药('药柜', 开('sand_ji_x3', '药柜')); 光 = 药('药柜_光', 开('sand_ji_x3', '药柜_光')); w, h = 光[0].im.size; im = Image.new('RGBA', (w * len(光), h)); [im.paste(g.im, (n * w, 0)) for n, g in enumerate(光)]; im.save(O / '碰' / '药柜_光.png')
出('药柜', 'sand_ji_x3', 'yao', [7935, 550], [7930, 7990], 608, [7954, 568], K, [[0, .5], [1, .2], [2, .26], [1, .12], [3, .22], [4, .14], [5, .24], [6, .22], [1, .16], [0, .1]], {'1': 'small_click', '2': 'wood_knock', '4': 'wood_knock', '6': 'wood_knock', '9': 'small_click'})

# ---- 草把子：糖还是软的，扯出一根丝来，又弹回去，满把糖人跟着晃
a = 开('sand_ji_s2', '糖铺_草把子'); 糖 = 有(a, 19, 9, 24, 13, lambda c: c[0] > 190); K = []
def 歪(k): return lambda y: round(k * max(0, 26 - y) / 26)
def 把(k, 扯=None):
    g = 格(a, 3, 0, 16, 0); g.im = Image.new('RGBA', g.im.size)
    for x, y in 有(a, 0, 0, 24, 45):
        if 扯 is None or (x, y) not in 糖: g.点(x + 歪(k)(y), y, a.getpixel((x, y)))
    if 扯 is not None:
        g.线(17 + 歪(k)(11), 11, 19 + 扯, 11, 'f0c868' if 扯 < 7 else 'b07a38', 垂=0 if 扯 < 7 else 2); [g.点(x + 扯, y, a.getpixel((x, y))) for x, y in 糖]
    return g
K = [把(0), 把(0, 2), 把(1, 5), 把(2, 9), 把(2, 12), 把(-2), 把(2), 把(-1), 把(1)]
出('糖铺_草把子', 'sand_ji_s2', 'tang', [6691, 271], [6712, 6738], 315, [6713, 282], K, [[0, .5], [1, .1], [2, .12], [3, .16], [4, .34], [5, .07], [6, .08], [7, .09], [8, .1], [0, .1]], {'1': 'clay_rub', '5': 'pat'}, (3, 0))

# ---- 落下的包袱：里头住着一只螃蟹，伸钳子夹两下
a = 开('sand_qu_s3', '歇脚屋_落下的包袱'); K = []
def 包(挪, 高, 张):
    g = 格(a, 3, 9, 3, 0); g.im = Image.new('RGBA', g.im.size)
    for x, y in 有(a, 0, 0, 15, 9): g.点(x + (挪 if y < 6 and x < 11 else 0), y, a.getpixel((x, y)))
    if 高:                                                   # 先画钳子，再把结子前半盖回来
        for k in range(高): g.点(5 + 挪, 1 - k, 'a8482e'); g.点(6 + 挪, 1 - k, '7a2e22')
        t = 1 - 高; 形 = [(3, 0), (4, 1), (4, 0), (5, 1), (6, 1), (7, 1), (7, 0), (3, -1), (8, -1), (3, -2), (8, -2), (4, -3), (7, -3)] if 张 else [(4, 1), (5, 1), (6, 1), (7, 1), (4, 0), (5, 0), (6, 0), (7, 0), (4, -1), (5, -1), (6, -1), (7, -1), (5, -2), (6, -2)]
        for x, y in 形: g.点(x + 挪, t + y, 'e08a52' if y <= -2 or x <= 3 else 'c65c38' if x < 7 else '9a3e2a')
        if 高 > 3: [g.点(x + 挪, 0 - k, c) for x, k, c in ((9, 0, '7a2e22'), (9, 1, 'f4e2c0'), (11, 0, '7a2e22'), (11, 1, 'f4e2c0'))]
        [g.点(x + 挪, y, a.getpixel((x, y))) for x, y in 有(a, 0, 1, 11, 9)]
    return g
K = [包(0, 0, 0), 包(1, 0, 0), 包(-1, 0, 0), 包(0, 2, 0), 包(0, 5, 1), 包(0, 5, 0), 包(0, 3, 1)]
出('歇脚屋_落下的包袱', 'sand_qu_s3', 'xie', [3153, -1562], [3138, 3172], -1536, [3158, -1561], K, [[0, .5], [1, .07], [2, .07], [1, .07], [0, .22], [3, .07], [4, .3], [5, .09], [4, .14], [5, .09], [4, .4], [3, .07], [2, .06], [1, .06], [0, .1]], {'1': 'crab_walk', '7': 'flood_crab', '9': 'flood_crab'}, (3, 9))

# ---- 粮行的秤：按下去又翘起来，盘里的谷子蹦两粒，晃几下还是老样子
a = 开('sand_ji_s4', '粮行的秤'); 左 = 有(a, 0, 7, 8, 16); 右 = 有(a, 13, 5, 20, 13, lambda c: True); K = []
def 秤(d, 蹦=()):
    g = 格(a, 1, 4, 1, 3); [g.点(x, y, 空) for x, y in 有(a, 0, 3, 20, 16) if not 9 <= x <= 10]
    for x, y in 左: g.点(x, y + d, a.getpixel((x, y)))
    for x, y in 有(a, 13, 6, 20, 13): g.点(x, y - d, a.getpixel((x, y)))
    g.线(2, 6 + d, 9, 5, '6b4639'); g.线(10, 5, 18, 4 - d, '6b4639'); [g.点(x, y, '7b4d38') for x, y in ((2, 7 + d), (3, 7 + d), (17, 5 - d), (18, 5 - d), (18, 3 - d))]
    [g.点(9 + k, y, '5e392e') for k in (0, 1) for y in range(1, 19)]; [g.点(x, y, 'ecc070') for x, y in 蹦]; return g
K = [秤(0), 秤(2), 秤(4), 秤(-3, ((2, 6), (5, 4))), 秤(2, ((1, 4), (7, 6))), 秤(-1, ((0, 10), (8, 12))), 秤(1)]; K[0].im = 格(a, 1, 4, 1, 3).im
出('粮行的秤', 'sand_ji_s4', 'liang2', [9106, 285], [9098, 9132], 306, [9110, 296], K, [[0, .5], [1, .07], [2, .26], [3, .13], [4, .12], [5, .12], [6, .12], [5, .1], [0, .1]], {'1': 'lift_creak', '3': 'cup_clink', '4': 'crumbs'}, (1, 4))
if (Path(__file__).parent / '第二轮.py').exists(): exec((Path(__file__).parent / '第二轮.py').read_text())
if (Path(__file__).parent / '第三轮.py').exists(): exec((Path(__file__).parent / '第三轮.py').read_text())
if (Path(__file__).parent / '第四轮.py').exists(): exec((Path(__file__).parent / '第四轮.py').read_text())
for k, v in {'sand_lg_di/倒扣的旧船': (12, 99), 'sand_ji_s4/粮行的秤': (-20, 38), 'sand_zhenxi/客人的箱子': (-14, 30)}.items(): 表[k]['stand'] = list(v)      # 多走几步才不挡，路都够长
import sys; sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True; import 让开
for k, q in 表.items():
    for 回, r in (('一', q), ('二', q.get('two')), ('三', q.get('three'))):
        if r: r['aside'], 挡着 = 让开.算(q, O / '碰' / f"{k.split('/')[1]}.png", r['steps']); 挡着 and max(v or 0 for v in 挡着) > .25 and print('还挡着', k, 回, r['aside'], 挡着)
for r in (表['sand_lg_yao/姥姥的床脚箱'], *(表['sand_lg_yao/姥姥的床脚箱'].get(k, {}) for k in ('two', 'three'))): r.get('aside') and r['aside'].__setitem__(0, None)      # 左边是门墙，会钻到墙后头
for r in (表['sand_lg_kou/沟口的菜筐'], 表['sand_lg_kou/沟口的菜筐']['two'], 表['sand_lg_kou/沟口的菜筐']['three']): r['aside'] = [-44, None]      # 站开一点，菜滚到她脚边停住，不滚到她身后去
for k, 左 in {'sand_lg_yao/姐妹的箱子': -24, 'sand_huaishu/拉坯铺门口的罐': -24, 'sand_yaopo/通铺门口的泥桶': -20, 'sand_zhenxi/卸下来的车轮': -18}.items(): 表[k]['stand'][0] = min(表[k]['stand'][0], 左 - 2); 表[k]['aside'][0] = 左      # 这四件她再站开几格，拼图看着才不挤
表.pop('sand_lg_an/水道的浮木')      # 水道太暗，木头看不清，动了也没人发现
import 灯下; print('灯下另有一条：', 灯下.出灯(G / '云/planets', 表, O / '碰'))
(O / '碰一下.json').write_text(json.dumps({'_comment': '看着能拿、其实拿不走的。scripts/poke.gd 读，云/tools/sand_town/能动手的东西/碰一下.py 出的，别手改。坐标从那件的左上角算。off = 图往左、往上多出几格；steps 头一格 0.5 秒是等手伸到', 'dir': 'res://planets/art/newlook/poke/', **眼, 'things': 表}, ensure_ascii=False, indent=1))

# ================================================================ 改得不像能拿
def 盆(名, 块, 洞, 草):
    """空木盆：盆帮豁一块、断板耷下来，长出来的草从口上垂到地。大小、脚底不动"""
    a = 开(块, 名); g = 格(a); w, h = a.size; 底 = max(y for x, y in 有(a, 0, 0, w, h))
    x0, x1 = 洞
    for x in range(x0, x1):                                  # 豁口：上沿断开，里头看得见盆底的黑和后帮
        深 = (5, 9, 11, 12, 12, 11, 12, 10, 7, 4)[min(9, int((x - x0) / (x1 - x0) * 10))]
        for y in range(0, 深): g.点(x, y, 空 if y < 3 else '1c0a07' if y < 深 - 1 else 'a8684a')
        if 深 > 6: g.点(x, 3, '4a261c')
    for k in range(6): [g.点(x0 + 2 + k + j, 8 + k, ('9a6248', '5a3025')[j]) for j in (0, 1)]           # 断板斜挂着
    for i, (x, 长) in enumerate(草):                         # 草：三种绿，尖上亮
        for y in range(-1, 长):
            X = x + round(1.4 * __import__('math').sin(y * .5 + i)); c = ('6e6a34', '535226', '3b3c1c')[min(2, y // 4 if y > 0 else 0)]
            if y >= 0 and y <= 底: g.点(X, y, c); (y % 4 == i % 4) and g.点(X + (1 if i % 2 else -1), y, '5e5a2c')
    g.im.save(O / '改' / f'{名}.png')
盆('渠尾的木盆', 'sand_qu_x1', (7, 19), ((23, 13), (25, 9), (28, 15), (31, 11), (33, 7)))
盆('渠头的木盆', 'sand_qu_x4', (22, 34), ((3, 9), (6, 14), (9, 11), (12, 15), (15, 8)))
盆('淘家的木盆', 'sand_qu_x2', (20, 31), ((4, 7), (7, 11), (11, 9)))
盆('洗菜的盆', 'sand_qu_x2', (17, 25), ((4, 8), (7, 12), (10, 7)))
盆('旧木盆', 'sand_qu_s2', (12, 23), ((26, 8), (29, 11)))

# 粮袋：粉布块压成袋子自己的颜色，加几针线脚，一看就是补丁
for 名 in ('粮袋堆中', '粮袋堆中_光'):
    a = 开('sand_huaishu', 名); 原_ = 开('sand_huaishu', '粮袋堆中')
    for x, y in 有(原_, 15, 12, 27, 22, lambda c: c[0] > 130 and c[2] > 75): m = sum(a.getpixel((x, y))[:3]) / 3; a.putpixel((x, y), tuple(min(255, int(v * m / 118)) for v in (122, 78, 62)) + (255,))
    for x, y in ((17, 15), (17, 18), (24, 16)): a.putpixel((x, y), tuple(min(255, int(v * 1.25)) for v in a.getpixel((x, y))[:3]) + (255,))
    a.save(O / '改' / f'{名}.png')

# 老瘪墙上：灰铁块外头钉一块船上拆的铁牌，四个角四颗钉
im = Image.new('RGBA', (13, 13)); g = 格(im)
for y in range(13):
    for x in range(13):
        if (x, y) in ((0, 0), (12, 0), (0, 12), (12, 12), (12, 11)): continue
        g.点(x, y, '5e4032' if y == 0 or x == 0 else '241210' if y == 12 or x == 12 else '482e27' if (x + y) < 9 else '3f2721')
for x, y in ((2, 2), (10, 2), (2, 10), (10, 10)): g.点(x, y, '8a6a50'); g.点(x + 1, y + 1, '2a1815')
for x, y in ((4, 5), (5, 5), (6, 5), (7, 5), (8, 5), (4, 7), (5, 7), (7, 7), (8, 7), (6, 9), (7, 9)): g.点(x, y, '7a4230')
for x, y in ((9, 8), (9, 9), (10, 9), (8, 10), (9, 10)): g.点(x, y, '6e3826')
g.im.save(O / '改' / '老瘪_钉着的铁牌.png')
print(len(表), '件会动；改', len(list((O / '改').glob('*.png'))))
