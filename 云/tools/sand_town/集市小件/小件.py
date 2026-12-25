"""集市里能变、能躲的小东西（sand-things）。画布大小、四边贴到哪儿都和旧图一样，轮廓在旧图的轮廓里画（量过，见 查）。
  python3 -B 小件.py 出 [名字…]   写到 逆光/集市小件/，登记进 件.json（层 = 小物件，本地 = 块里的左上角，没动过）
  python3 -B 小件.py 查           尺寸、贴边、贴底、和旧轮廓重合多少、同一屏有没有借重样
借 = 镇上、暗渠、集市屋里已经有的新图，原样抄一份。其余新画：一件只有一个看得出用处的地方，明暗收在一起，亮边只在顶上。"""
import sys, json; from pathlib import Path; sys.dont_write_bytecode = True; ARG = sys.argv[1:]; sys.argv = ['x']; T = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(T / '沙漠房子')]
from 厚 import *; from PIL import Image as _I
G = T.parents[2]; A = G / '云/art/sand_town'; OUT = A / '逆光/集市小件'; OLD = G / 'cloud_steam/art/areas'; 新件 = {}
def 旧图(块, 名): return np.array(_I.open(OLD / f'sand_ji_{块}/props/{名}.png').convert('RGBA'))
def 件(名, seed=None, rim=.13):
    def f(g): 新件[名] = (g, seed or 1000 + len(新件), rim); return g
    return f
def 画(块, 名):
    g, seed, rim = 新件[名]; o = 旧图(块, 名); H, w = o.shape[:2]; h = 厚(0, 0, w, H, seed, .38, .03, 12, H - 1); h.旧 = o[..., 3] > 127; h.宽, h.高 = w, H; h.g = np.random.RandomState(seed); g(h)
    h.M[H:] = False; h.M[:, w:] = False; h.dv(h.M & ~shift(h.M, 0, 1, False), rim); h.dv(h.M & (h.Y >= H - 1), -.05); a = h.出(rim=False, shade=True)[:H, :w]; a[..., 3] = np.where(a[..., 3] > 127, 255, 0); return a
def 亮(h, m, d=.14): h.dv(m & ~shift(m, 0, 1, False), d)
def 沿(h, m, d=.12): h.dv(m & ~shift(m, 1, 0, False), d)
# ---------------------------------------------------------------- 箱子
def 箱体(h, k='木', v=.34, 横=True, 沿厚=3):
    w, H = h.宽, h.高; b = h.box(1, 沿厚, w - 2, H - 1); h.put(b, k, v + (h.ns(16, 1.6) if 横 else h.ns(1.8, 16)) * .09 - .045 - .04 * (h.X > w * .72 + h.ly(9) * 3), True, True); n = 3 if H < 27 else 4
    if 横: [h.dv(b & (h.Y == 沿厚 + round((H - 沿厚) * i / n)) & (h.ns(9, 2) > .3), -.09) for i in range(1, n)]
    else: [h.dv(b & (h.X == 1 + round((w - 2) * i / 5)) & (h.ns(2, 9) > .3), -.09) for i in range(1, 5)]
    q = h.box(0, 0, w - 1, 沿厚 - 1); h.put(q, k, v + .07 + (h.ns(14, 1.4) - .5) * .06, True, True); h.dv(b & (h.Y == 沿厚), -.08); return b
def 立条(h, xs, v=.40, k='木'): [ (h.put(h.box(x, 3, x + 2, h.高 - 1), k, v, True, True), h.dv(h.box(x + 2, 3, x + 2, h.高 - 1), -.08)) for x in xs]
def 搭布(h, x0, x1, L, k, v, seed=0):
    X, Y = h.X, h.Y; 下 = L + h.lx(9)[None] * 7 + 1.5 * np.sin((X - x0) * .5); m = (X >= x0) & (X <= x1) & (Y >= 0) & (Y <= 下) & (Y < h.高 - 2); h.投(m, 2, .08); h.put(m, k, v - .05 * (X - x0) / (x1 - x0), True, True); [h.dv(m & (Y > 2) & (np.abs(X - a - Y * b) < .8), -.08) for a, b in ((x0 + (x1 - x0) * .3, .1), (x0 + (x1 - x0) * .68, -.12))]; return m
def 绳(h, p, v=.50): q = h.line(p) & h.M; h.K[q] = ID['席']; h.V[q] = v; h.dv(shift(q, 0, 1, False) & h.M & ~q, -.06)
@件('车棚下的木箱')
def _(h): 箱体(h, '木', .33); 立条(h, (6, 31)); 搭布(h, 12, 27, 9, '布粉', .40)
@件('写信层的木箱')
def _(h): 箱体(h, '木', .36); 绳(h, [(8, 0), (8, 23)]); 绳(h, [(0, 11), (27, 11)]); h.put(h.box(14, 6, 21, 10), '布白', .54, True, True); h.dv(h.box(15, 8, 20, 8), -.16)
@件('帽子箱')
def _(h): b = 箱体(h, '粉', .37, 沿厚=5); h.dv(b & (np.abs(h.Y - 15) < 1), -.06); [h.dv(h.box(x, 5, x + 1, 27) & b, -.07) for x in (9, 23)]; q = h.ell(16.5, 16, 5, 3) & ~h.ell(16.5, 16, 3.6, 1.8); h.put(q, '黄', .46, True, True)
@件('等车的木箱')
def _(h): 箱体(h, '木', .35, False); [h.put(h.box(1, y, 38, y + 2), '木', .30, True, True) for y in (7, 23)]; 绳(h, [(20, 0), (20, 29)]); h.put(h.ell(20.5, 4, 2.6, 1.8), '席', .52, True, True)
@件('旧货一堆')
def _(h):
    """一只掉了抽屉的旧柜子，抽屉洞里塞着破布。"""
    箱体(h, '木', .35); [ (h.put(h.box(x, y, x + 15, y + 9), k, v, True, True), h.dv(h.box(x, y, x + 15, y), .06)) for x, y, k, v in ((3, 6, '木', .39), (21, 6, '木', .37), (3, 18, '洞', .15), (21, 18, '木', .40))]; [h.put(h.box(x, y, x + 1, y + 1), '黄', .50, True, True) for x, y in ((10, 10), (28, 10), (28, 22))]
    q = h.poly([(5, 27), (6, 21), (11, 19), (16, 22), (18, 29), (12, 28)]); h.put(q, '布红', .36, True, True); 亮(h, q, .10)
@件('旧书箱')
def _(h):
    箱体(h, '木', .31); q = h.box(2, 1, 33, 13); h.put(q, '洞', .16, True, True); x = 3; ks = ('布红', '米', '粉', '席', '布粉', '木', '陶')
    while x < 32: w = h.g.randint(2, 5); t = h.g.randint(1, 5); z = h.box(x, t, min(x + w - 1, 32), 13); h.put(z, ks[h.g.randint(7)], .38 + h.g.uniform(-.03, .05), True, True); h.dv(z & (h.X == x), .07); x += w
    h.put(h.box(0, 13, 35, 14), '木', .42, True, True); h.put(h.box(0, 0, 1, 14) | h.box(34, 0, 35, 14), '木', .38, True, True)
@件('老瘪门口的箱子')
def _(h): 箱体(h, '木', .32); q = h.poly([(17, 6), (31, 7), (30, 20), (18, 19)]); h.put(q, '灰', .34 + (h.ns(7, 4) - .5) * .07, True, True); 亮(h, q, .12); [h.put(h.box(x, y, x, y), '灰', .52, True, True) for x, y in ((19, 8), (29, 9), (28, 18), (20, 17))]
@件('下货的木箱')
def _(h):
    """板条箱，缝里露着垫的干草。"""
    w, H = h.宽, h.高; h.put(h.box(1, 1, w - 2, H - 1), '席', .30 + (h.ns(5, 2) - .5) * .16, True, True); [ (h.put(h.box(0, y, w - 1, y + 5), '木', .37 - .015 * i, True, True), h.dv(h.box(0, y + 5, w - 1, y + 5), -.08)) for i, y in enumerate((0, 8, 16, 24))]; [h.put(h.box(x, 0, x + 2, H - 1), '木', .32, True, True) for x in (3, 30)]
@件('药铺边的箱子')
def _(h): 箱体(h, '木', .35, 沿厚=4); [h.put(h.box(x, 8, x + 12, 23), '木', .31, True, True) for x in (4, 19)]; q = h.poly([(6, 0), (14, 0), (16, 9), (12, 13), (8, 10)]); h.put(q, '叶', .30, True, True); h.dv(q & (h.X > 11), -.05); h.put(h.box(24, 14, 26, 16), '黄', .50, True, True)
@件('墩台二的木箱')
def _(h): 箱体(h, '粉', .35, False); [h.put(h.line([(3, 5), (28, 24)], 3) & h.box(1, 4, 30, 25), '木', .32, True, True)]
@件('补鞋的箱子')
def _(h):
    """工具箱：开着口，露出木鞋楦和一把锤子。"""
    箱体(h, '木', .33); h.put(h.box(2, 0, 25, 8), '洞', .16, True, True); q = h.poly([(4, 8), (4, 3), (8, 1), (13, 5), (15, 8)]); h.put(q, '席', .46, True, True); 亮(h, q); h.put(h.box(18, 1, 23, 3), '灰', .40, True, True); h.put(h.box(20, 3, 21, 8), '木', .44, True, True); h.put(h.box(0, 8, 27, 10), '木', .41, True, True); h.put(h.box(0, 0, 1, 9) | h.box(26, 0, 27, 9), '木', .38, True, True)
@件('拆下来的木箱')
def _(h): 箱体(h, '粉', .33); [ (h.put(h.box(x, 0, x + 4, 33), '灰', .30, True, True), h.dv(h.box(x, 0, x, 33), .10), [h.put(h.box(x + 2, y, x + 2, y), '灰', .52, True, True) for y in (6, 17, 28)]) for x in (5, 30)]; q = np.abs(np.hypot(h.X - 19.5, h.Y - 18) - 6) < 1; h.put(q, '布粉', .42, True, True); h.put(h.box(19, 13, 20, 23), '布粉', .42, True, True)
@件('糖嫂的床脚箱')
def _(h): 箱体(h, '木', .36, 沿厚=5); [h.put(h.box(x, 0, x + 2, 23), '席', .40, True, True) for x in (6, 23)]; h.put(h.box(14, 6, 17, 10), '黄', .48, True, True)
@件('布庄的柜台')
def _(h):
    箱体(h, '木', .35, False, 4); q = h.box(5, 0, 33, 2); h.put(q, '布粉', .46, True, True); q = h.poly([(24, 0), (34, 0), (35, 14), (31, 17), (28, 13), (24, 15)]); h.投(q, 2, .08); h.put(q, '陶', .36, True, True); h.dv(q & (np.abs(h.X - 29) < .8) & (h.Y > 4), -.08)
# ---------------------------------------------------------------- 筐和桶：旧图那个上宽下窄的样子
def 编(h, k='席', v=.38, 格=3, 沿厚=2, 满=None):
    m = h.旧; X, Y = h.X, h.Y; w = h.宽; h.put(m, k, v + .05 * ((X // 格 + Y // 2) % 2) - .07 * np.clip((X - w * .45) / w * 2, 0, 1), True, True); q = m & (Y < 沿厚 + (3 if 满 else 0)) & (Y >= (3 if 满 else 0)); h.put(q, k, v + .09, True, True); h.dv(m & (Y == 沿厚 + (3 if 满 else 0)), -.09)
    if 满: q = m & (Y < 3); h.put(q, 满, .44 + (h.ns(3, 2) - .5) * .16, True, True); h.cut(q & (Y < 1.6 * np.abs(np.sin(X * .55 + w))) & (np.abs(X - w / 2) > w * .2))
def 桶(h, k='木', v=.34, 箍='灰', 水=False):
    m = h.旧; X, Y = h.X, h.Y; w, H = h.宽, h.高; g = h.g; h.put(m, k, v, True, True); x = 0
    while x < w: s = g.randint(4, 7); q = m & (X >= x) & (X < x + s); h.dv(q, g.uniform(-.035, .035)); h.dv(q & (X == x) & (h.ns(2, 8) > .35), -.08); x += s
    h.dv(m & (X > w * .66), -.05); [h.put(m & (Y >= y) & (Y <= y + 1), 箍, .34 - .05 * (X > w * .66), True, True) for y in (round(H * .28), round(H * .74))]; h.dv(m & (Y == 0), .08)
    if 水: q = h.box(3, 1, w - 4, 1) & m; h.put(q, '布黄', .74, True, True)
def 皮(h, k, v): m = h.旧; X, Y = h.X, h.Y; h.put(m, k, v + (h.ns(8, 8) - .5) * .07 - .06 * (X > h.宽 * .6 + h.ly(8) * 4), True, True); return m
@件('车棚顶的筐')
def _(h): 编(h, '席', .40, 4)
@件('挂铺二的筐')
def _(h): 编(h, '席', .42, 3); q = h.box(2, 0, 21, 5) & h.旧; h.put(q & (h.Y < 4 + h.lx(6)[None] * 4), '布粉', .44, True, True)
@件('木廊的筐')
def _(h):
    """一筐碗筷：面摊洗碗用的。"""
    编(h, '席', .38, 3); h.cut(h.box(0, 0, 23, 3)); [ (h.put(h.ell(x, 3.4, 3.4, 3.2) & (h.Y < 4), '米', v, True, True)) for x, v in ((5, .48), (11, .44), (17, .50))]; h.put(h.box(0, 4, 23, 5) & h.旧, '席', .48, True, True); h.put(h.box(8, 0, 13, 0), '米', .5, True, True)
@件('墩台的旧筐')
def _(h): 编(h, '席', .35, 4); q = h.poly([(11, 9), (17, 8), (18, 14), (14, 17), (10, 14)]); h.put(q, '洞', .15, True, True); h.杆([(9, 11), (13, 12)], '席', .48, 1)
@件('药草筐')
def _(h): 编(h, '席', .39, 3, 2, '叶'); h.杆([(6, 3), (5, 8)], '叶', .34, 2); h.杆([(16, 3), (18, 7)], '叶', .30, 1)
@件('木廊三的筐')
def _(h):
    """补鞋的零碎皮子，搭出来一条。"""
    编(h, '席', .40, 4); q = h.box(3, 0, 20, 3); h.put(q, '陶', .36, True, True); h.dv(q & (h.X % 7 < 1), -.08); z = h.poly([(13, 0), (19, 0), (20, 9), (17, 13), (14, 9)]); h.put(z, '陶', .40, True, True); h.dv(z & (h.X > 17), -.06)
@件('破车架下的筐')
def _(h): 编(h, '席', .37, 4, 3); q = h.poly([(16, 0), (26, 0), (26, 6), (20, 5)]); h.dv(q & h.M, -.10); [h.杆([(x, 5), (x + 3, 1)], '席', .48, 1) for x in (17, 20)]
@件('缝补的筐')
def _(h):
    """线团。"""
    编(h, '席', .40, 3); h.cut(h.box(0, 0, 23, 4))
    for x, k, v in ((5, '布红', .42), (11, '布黄', .60), (17.5, '布粉', .48)): q = h.ell(x, 4, 3.6, 4.4) & (h.Y < 6); h.put(q, k, v, True, True); h.dv(q & (np.floor(h.X + h.Y) % 3 == 0), -.07)
    h.put(h.box(0, 5, 23, 6) & h.旧, '席', .48, True, True)
@件('窖里的菜筐一')
def _(h): 编(h, '席', .36, 3, 2, '叶')
@件('窖里的菜筐二')
def _(h): 编(h, '席', .38, 4); q = h.box(2, 0, 23, 3); [ (h.put(h.ell(x, 3, 3.6, 3.4) & (h.Y < 4), '布粉', v, True, True)) for x, v in ((5, .42), (12, .46), (19, .40))]; h.put(h.box(0, 4, 25, 5) & h.旧, '席', .46, True, True)
@件('井边的桶')
def _(h): 桶(h, '木', .35, '灰', True)
@件('排队的水桶')
def _(h): 桶(h, '粉', .36, '席', True)
@件('牲口市的木桶')
def _(h): 桶(h, '木', .33, '席'); h.put(h.box(3, 0, 20, 2), '席', .46 + (h.ns(3, 1.4) - .5) * .14, True, True); [h.杆([(x, 2), (x + d, 7)], '席', .46, 1) for x, d in ((7, -1), (15, 1))]
@件('仓棚的木桶')
def _(h): 桶(h, '木', .35, '灰'); q = h.box(0, 0, 25, 3) & h.旧; h.put(q, '木', .42, True, True); h.put(h.box(11, 0, 14, 1), '木', .30, True, True)
@件('窖里的木桶')
def _(h): 桶(h, '木', .31, '席'); h.dv(h.box(10, 10, 14, 27) & h.旧, -.05)
@件('拆下来的铁桶')
def _(h):
    """船上的油桶，瘪了一块，底下锈了。"""
    m = 皮(h, '灰', .27); X, Y = h.X, h.Y; [ (h.dv(m & (Y == y), .12), h.dv(m & (Y == y + 1), -.10)) for y in (9, 20)]; q = h.ell(9, 15, 4, 3.4) & m; h.dv(q, -.09); h.dv(q & ~shift(q, 0, -1, False), .14); r = m & (Y > 25 + h.lx(7)[None] * 7); h.K[r] = ID['陶']; h.dv(r, -.02); h.put(h.box(16, 1, 20, 2), '洞', .15, True, True)
# ---------------------------------------------------------------- 两团叠着的：草捆、麻袋、羊毛、布
def 腰(h):                                                                              # 旧图上下两团之间收窄的那一行
    r = h.旧[:h.高, :h.宽].sum(1); a, b = int(h.高 * .3), int(h.高 * .7); return a + int(np.argmin(r[a:b]))
def 草(h, k='席', v=.46, 绳v=.32, 横=False):
    m = h.旧; X, Y = h.X, h.Y; w, H = h.宽, h.高; y = 腰(h); u = (X - w / 2) / (w / 2)
    if 横: n = h.ns(9, 1.3)
    else: n = np.where((X + np.round((Y - y) * u * .32)) % 3 < 1, .15, .62) * .6 + h.ns(1.6, 7) * .4
    h.put(m, k, v + (n - .5) * .16 - .07 * (u > .35 + h.ly(9) * .4) - .05 * np.clip((Y - y) / H, 0, 1), True, True); z = m & (h.ns(9, 6) > .64); h.K[z] = ID['黄']
    q = m & (np.abs(Y - y - .5) < 1.2); h.put(q, '席', 绳v, True, True); e = m & ~shift(m, 0, 1, False) & (X % 4 < 1); h.cut(e)
def 袋(h, ks=('席', '粉'), v=.42, 补=None, 扎=True):
    """上下两只。上头那只歪着压在底下那只上，扎口冲一边。"""
    m = h.旧; X, Y = h.X, h.Y; w, H = h.宽, h.高; y = 腰(h) + h.lx(18)[None] * 4
    for i, (q, k) in enumerate(((m & (Y > y), ks[1]), (m & (Y <= y), ks[0]))): h.put(q, k, v - .03 * (i == 0) + (h.ns(9, 5) - .5) * .06 - .06 * (X > w * .64 + h.ly(8) * 5), True, True); h.dv(q & ~shift(q, 0, 1, False), .10); h.dv(q & ~shift(q, 0, -1, False), -.10)
    if 扎: s = h.g.choice([0, 1]); x = 3 if s else w - 4; [h.dv(m & (np.abs(Y - H * .24 - (X - x) * a) < .7) & (np.abs(X - x) < 6), -.08) for a in (-.45, 0, .45)]; h.put(h.box(x - 1, round(H * .24) - 1, x, round(H * .24) + 1) & m, '席', .28, True, True)
    if 补: q = h.box(*补) & m; h.put(q, '布红', .38, True, True); h.dv(q & ~(shift(q, 1, 0, False) & shift(q, 0, 1, False)), .08)
@件('进城的麻袋')
def _(h): 袋(h, ('席', '米'), .42, (9, 21, 14, 26))
@件('车棚下的草料')
def _(h): 草(h, '席', .47)
@件('等车的麻袋')
def _(h): 袋(h, ('粉', '席'), .40)
@件('草垛边的草料')
def _(h): 草(h, '黄', .44)
@件('草料捆一')
def _(h): 草(h, '席', .46)
@件('草料捆二')
def _(h): 草(h, '黄', .43, .30, True)
@件('驴坡边的草料')
def _(h): 草(h, '席', .43, .30, True)
@件('卖剩的羊毛')
def _(h):
    """一团团卷着的毛，捆了一道。"""
    m = h.旧; X, Y = h.X, h.Y; h.put(m, '粉', .40, True, True)
    for i in range(16): x, y = h.g.uniform(3, 33), h.g.uniform(3, 32); r = h.g.uniform(3.5, 6); q = h.ell(x, y, r, r * .8) & m; h.put(q, '粉' if i % 3 else '米', .40 + h.g.uniform(-.03, .05), True, True); h.dv(q & (Y > y + r * .3), -.06); h.dv(q & ~shift(q, 0, 1, False), .07)
    h.dv(m & (X > 24 + h.ly(8) * 6), -.05); y = 腰(h); h.put(m & (np.abs(Y - y) < 1), '席', .32, True, True)
@件('木廊的麻袋')
def _(h):
    """面摊的面粉，口上漏了一点白。"""
    袋(h, ('米', '席'), .44, None); q = h.旧 & (h.ns(3, 4) > .56) & (h.Y > 6) & (h.Y < 14) & (h.X < 9); h.put(q, '米', .54, True, True)
@件('下货的麻袋')
def _(h): 袋(h, ('米', '粉'), .41); 绳(h, [(12, 0), (11, 14), (12, 29)], .34)
@件('窖里的麻袋')
def _(h): 袋(h, ('席', '木'), .36)
def 叠布(h, 层):
    """一层层叠着的布，靠一头看得见折边。"""
    m = h.旧; X, Y = h.X, h.Y; y = 0
    for t, k, v in 层: q = m & (Y >= y + h.lx(16)[None] * 1.6) & (Y < h.高); h.put(q, k, v - .05 * (X > h.宽 * .7), True, True); h.dv(q & (Y < y + 1 + h.lx(16)[None] * 1.6), .08); h.dv(q & (Y >= y + t - 1), -.05); y += t
@件('缝补的布堆')
def _(h): 叠布(h, ((6, '布粉', .44), (6, '黄', .42), (5, '陶', .36), (4, '米', .42), (6, '粉', .36)))
@件('楼上的布卷')
def _(h):
    m = h.旧; h.put(m, '粉', .30, True, True)
    for x, y, r, k, v in ((9, 20, 7.6, '布粉', .42), (27, 20, 7.6, '米', .42), (9, 7, 7.4, '陶', .36), (26, 7, 7.4, '黄', .42), (18, 13.5, 6.5, '粉', .42)): q = h.ell(x, y, r, r) & m; h.put(q, k, v, True, True); d = np.hypot(h.X - x, h.Y - y); h.dv(q & (np.abs(d - r * .5) < .7), -.08); 亮(h, q, .10)
# ---------------------------------------------------------------- 瓦、柴、石头、瓜
def 瓦(h, ks, v, 行=6, 宽=8):
    """一摞摞扣着的瓦，看见的是一头头的弯口；每摞高矮差一点。"""
    w, H = h.宽, h.高; X, Y = h.X, h.Y; h.put(h.box(0, 1, w - 1, H - 1), ks[0], v - .12, True, True); n = max(2, round(w / 宽)); s = w / n
    for i in range(n):
        x = i * s; 顶 = h.g.randint(0, 3) if i % 2 else 0; k = ks[h.g.randint(len(ks))]; j = 0
        for y in np.arange(H - 1, 顶 - 1, -行 * .6):
            c = x + s / 2; q = (X >= x + (j % 2) * .6) & (X < x + s - .4) & (Y <= y) & (Y >= y - 行 * .6 + 1 - 1.4 * (1 - ((X - c) / (s / 2)) ** 2)) & (Y >= 顶); h.put(q, k, v + h.g.uniform(-.04, .04) - .04 * (i > n * .65), True, True); h.dv(q & (Y > y - 1), -.09); j += 1
        h.cut((X >= x) & (X < x + s) & (Y < 顶))
@件('桥尾的瓦垛')
def _(h): 瓦(h, ('粉', '米', '粉'), .38)
@件('仓棚的瓦')
def _(h): 瓦(h, ('粉', '粉', '木'), .38, 7, 9)
@件('仓棚顶的瓦')
def _(h): 瓦(h, ('粉', '米', '粉'), .42, 6, 7)
def 柴(h, r=3.6, k='木', v=.40):
    w, H = h.宽, h.高; h.put(h.box(0, 1, w - 1, H - 1), '木', .22, True, True); y = H - r; j = 0
    while y > -r * .2:
        x = r + (j % 2) * r - .5
        while x < w + r * .4: rr = r * h.g.uniform(.86, 1.08); q = h.ell(min(x, w - 1 - rr * .7), max(y, rr - .4), rr + .2, rr) & h.box(0, 0, w - 1, H - 1); h.put(q, k, v + h.g.uniform(-.05, .05), True, True); d = np.hypot(h.X - x, h.Y - y); h.dv(q & (d > rr - 1), -.10); h.dv(q & (d < 1), -.06); x += r * 2 - .2
        y -= r * 1.74; j += 1
@件('木廊的柴')
def _(h): 柴(h)
@件('木廊四的柴')
def _(h): 柴(h, 3.1, '席', .38)
def 石(h, v=.38, k='粉', 折=((.42, .30), (.70, .55))):
    """旧图的轮廓，里头三个面：迎光的窄、正面大、背光一块。"""
    m = h.旧; X, Y = h.X, h.Y; w, H = h.宽, h.高; h.put(m, k, v + (h.ns(11, 5) - .5) * .06, True, True); a, b = 折; h.dv(m & (Y < H * a[1] + (X - w * a[0]) * .42 + h.ly(6) * 3) & (X < w * .66), .08); h.dv(m & (X > w * b[0] + (Y - H * b[1]) * .5 + h.ly(5) * 3), -.07); h.dv(m & (np.abs(Y - H * .62 - (X - w * .3) * .22 - h.lx(7)[None] * 3) < .7) & (X > w * .2) & (X < w * .6), -.07); e = m & ~shift(m, 0, 1, False) & (h.ns(3, 3) > .66) & (Y > 0); h.cut(e)
@件('牌坊边的石头')
def _(h): 石(h, .40)
@件('路边的石头')
def _(h): 石(h, .42, '粉', ((.30, .36), (.60, .5)))
@件('河床的石头一')
def _(h): 石(h, .38, '粉', ((.5, .25), (.74, .5)))
@件('河床的石头二')
def _(h): 石(h, .40, '米', ((.36, .32), (.66, .5)))
@件('河床的石头三')
def _(h): 石(h, .37, '粉', ((.42, .4), (.58, .5)))
@件('窖里的石头')
def _(h): 石(h, .32, '粉', ((.34, .3), (.62, .6)))
def 瓜(h, k, v, 纹=.06, 歪=0):
    m = h.旧; X, Y = h.X, h.Y; w, H = h.宽, h.高; u = (X - w / 2 + .5) / (w / 2) + 歪 * (Y / H - .5); h.put(m, k, v + (h.ns(5, 5) - .5) * .05 - .05 * (u > .35), True, True); s = np.sqrt(np.clip(1 - ((Y - H / 2) / (H / 2)) ** 2, .02, 1)); [h.dv(m & (np.abs(u - c * s) < .05), -纹) for c in (-.62, -.22, .22, .62)]; h.put(h.box(w // 2 - 1, 0, w // 2, 1), '木', .34, True, True)
@件('车上掉的瓜')
def _(h):
    """摔裂了一道口，露出粉瓤。"""
    瓜(h, '席', .44); q = h.poly([(14, 4), (17, 8), (15, 12), (18, 17), (12, 12), (14, 8)]) & h.旧; h.put(q, '布粉', .56, True, True)
@件('没卖掉的瓜')
def _(h): 瓜(h, '黄', .44, .06, .2)
@件('窖里的瓜一')
def _(h): 瓜(h, '席', .38)
@件('窖里的瓜二')
def _(h): 瓜(h, '黄', .38, .05, -.2)
# ---------------------------------------------------------------- 桌、凳、槽、架子
def 凳(h, v=.37, k='木'):
    """腿、横档、空当都照旧图的来，一个像素不差。"""
    m = h.旧; X, Y = h.X, h.Y; h.put(m, k, v - .08, True, True); q = m & (Y <= 3); h.put(q, k, v + (h.ns(12, 1.2) - .5) * .08, True, True); h.dv(q & (Y == 3), -.09); h.dv(m & (Y > 3) & ~shift(m, -1, 0, False), -.05); h.dv(m & (Y == 4), -.04)
@件('水铺的长凳')
def _(h): 凳(h, .38)
@件('早饭的矮桌')
def _(h): 凳(h, .37); q = h.poly([(8, 0), (18, 0), (19, 7), (15, 9), (12, 7), (9, 8)]); h.put(q, '布粉', .42, True, True)
@件('剃头的凳子')
def _(h): 凳(h, .36); q = h.box(2, 0, 21, 2); h.put(q, '布红', .38, True, True); 
@件('木廊的面桌')
def _(h): 凳(h, .37); [h.put(h.box(x, 0, x + 6, 0), '米', .54, True, True) for x in (9, 30)]; [h.dv(h.box(x, 1, x, 2), -.07) for x in (15, 33)]
@件('茶座的桌二')
def _(h): 凳(h, .36, '粉'); q = h.poly([(15, 0), (30, 0), (31, 5), (26, 6), (22, 4), (18, 6), (14, 5)]); h.put(q, '席', .42, True, True); h.dv(q & (h.X % 5 < 1), -.07)
@件('茶馆外的长凳')
def _(h): 凳(h, .35)
@件('敲鼓的饭桌')
def _(h): 凳(h, .38); h.put(h.box(8, 0, 15, 1), '米', .52, True, True)
@件('水槽')
def _(h):
    """石头凿的饮水槽，槽沿让牲口蹭得一处高一处低，水映着天。"""
    m = h.旧; X, Y = h.X, h.Y; h.put(m, '粉', .38 + (h.ns(13, 5) - .5) * .08 - .04 * (X > 44), True, True); q = m & (Y < 3); h.put(q, '布黄', .72 + .10 * (h.ns(14, 1.5) > .5), True, True); e = m & (Y >= 2 + (h.ns(9, 9) > .55)) & (Y < 5); h.put(e, '粉', .47, True, True); h.dv(m & (Y == 5), -.09); h.put(m & ~shift(m, 1, 0, False) & (Y < 3), '粉', .44, True, True); h.dv(m & (np.abs(X - 33 - h.ly(5) * 5) < .7) & (Y > 5) & (Y < 15), -.09)
@件('鸟笼架')
def _(h):
    """两层架子：上头一只小空笼，几袋鸟食；底下一只罩着布的笼。"""
    X, Y = h.X, h.Y; [h.put(h.box(x, 0, x + 2, 33), '木', .30, True, True) for x in (0, 37)]; [ (h.put(h.box(0, y, 39, y + 2), '木', .36, True, True), h.dv(h.box(0, y + 2, 39, y + 2), -.08)) for y in (14, 28)]
    q = h.poly([(5, 13), (5, 7), (8, 4), (13, 4), (16, 7), (16, 13)]); r = q & ~(shift(q, 1, 0, False) & shift(q, -1, 0, False) & shift(q, 0, 1, False) & shift(q, 0, -1, False)) | q & (X % 3 == 2); h.put(r, '席', .36, True, True)
    [ (h.put(h.poly([(x, 13), (x, 9), (x + 2, 7), (x + 1, 5), (x + 5, 5), (x + 4, 7), (x + 6, 9), (x + 6, 13)]), k, .42, True, True)) for x, k in ((20, '席'), (28, '粉'))]
    q = h.poly([(6, 27), (6, 21), (10, 17), (15, 17), (19, 21), (19, 27)]); h.put(q, '布粉', .42, True, True); [h.dv(q & (np.abs(X - x) < .7) & (Y > 19), -.08) for x in (10, 15)]; q = h.box(23, 21, 34, 27); h.put(q, '木', .33, True, True); h.dv(q & (Y == 21), .12); h.dv(q & (Y == 24), -.07)
@件('陶碗摊的碗架')
def _(h):
    X, Y = h.X, h.Y; [h.put(h.box(x, 0, x + 2, 33), '木', .30, True, True) for x in (0, 41)]; [ (h.put(h.box(0, y, 43, y + 2), '木', .36, True, True), h.dv(h.box(0, y + 2, 43, y + 2), -.08)) for y in (14, 28)]
    for y, L in ((13, ((5, 4, '陶'), (14, 2, '粉'), (23, 4, '米'), (32, 3, '陶'))), (27, ((5, 2, '米'), (15, 4, '陶'), (24, 3, '粉'), (32, 4, '粉')))):
        for x, n, k in L:
            for j in range(n): q = h.box(x + (j % 2) * (n > 3), y - j * 2 - 1, x + 7, y - j * 2); h.put(q, k, .40 + .015 * j, True, True); h.dv(q & (Y == y - j * 2 - 1), .08)
@件('一墙罐子')
def _(h):
    [h.put(h.box(x, 0, x + 2, 59), '木', .27, True, True) for x in (0, 51)]; ks = ('陶', '粉', '米', '陶', '席')
    for r, y in enumerate((16, 35, 54)):
        h.put(h.box(0, y, 53, y + 2), '木', .33, True, True); h.dv(h.box(0, y + 2, 53, y + 2), -.07); x = 5
        for i in range(4): w = h.g.randint(8, 12); H = h.g.randint(9, 14); m = h.poly([(x + 2, y - 1), (x, y - H * .55), (x + w * .28, y - H * .85), (x + w * .24, y - H), (x + w * .76, y - H), (x + w * .72, y - H * .85), (x + w, y - H * .55), (x + w - 2, y - 1)]); h.put(m, ks[(i * 2 + r) % 5], .38 + h.g.uniform(-.03, .03), True, True); h.dv(m & (h.X > x + w * .62), -.06); 亮(h, m, .10); x += w + h.g.randint(0, 2)
@件('旧货里的轮子')
def _(h):
    """拉坯的转盘，上头还歪着一只没拉完的碗。"""
    X, Y = h.X, h.Y; q = h.旧 & (Y < 15); h.put(q, '陶', .38 - .06 * (X > 17), True, True); [h.dv(q & (np.abs(Y - y - (X - 14) * .06) < .6), -.06) for y in (5, 9, 12)]; h.put(q & (Y < 2), '陶', .30, True, True); h.cut(q & (X < 10) & (Y < 2)); q = h.旧 & (Y >= 15) & (Y < 19); h.put(q, '木', .38, True, True); 亮(h, q); q = h.旧 & (Y >= 19); h.put(q, '木', .29, True, True)
@件('旧船板')
def _(h):
    """几块拆下来的船板，一头高一头低靠在一起，钉眼还在。"""
    X, Y = h.X, h.Y; x = 0
    for w, t, k, v in ((7, 3, '木', .34), (6, 0, '粉', .38), (8, 2, '木', .38), (9, 0, '灰', .34)): q = h.box(x, t, x + w - 1, 27); h.put(q, k, v + (h.ns(1.6, 14) - .5) * .09, True, True); h.dv(q & (X == x + w - 1), -.09); [h.dv(h.box(x + w // 2, y, x + w // 2, y), -.16) for y in (t + 4, 22)]; x += w
@件('窖里的冰砖')
def _(h):
    """窖冰：几块码着，盖着草。颜色跟着窖里的暖光，不是蓝的。"""
    X, Y = h.X, h.Y; h.put(h.box(0, 4, 39, 29), '布粉', .48, True, True)
    for x, y, w, H in ((0, 5, 19, 12), (20, 5, 20, 12), (0, 18, 13, 12), (14, 18, 26, 12)): q = h.box(x, y, x + w - 1, y + H - 1); h.put(q, '布白', .43 + h.g.uniform(-.03, .03), True, True); h.dv(q & (X + Y * .7 > x + w * .7 + y * .7 + 3), -.07); h.dv(q & ((X == x + w - 1) | (Y == y + H - 1)), -.14); 亮(h, q, .08)
    q = h.box(0, 0, 39, 29) & (Y < 5 + h.lx(5)[None] * 6); h.put(q, '席', .40 + (h.ns(4, 1.4) - .5) * .18, True, True)
@件('糖锅')
def _(h):
    """坐在泥灶上的大锅，熬着糖。"""
    X, Y = h.X, h.Y; q = h.box(1, 11, 32, 29); h.put(q, '粉', .35 + (h.ns(8, 5) - .5) * .08 - .04 * (X > 22), True, True); o = h.拱(16, 29, 12, 11, rd=.5); h.put(o, '洞', .15, True, True); h.put(o & (Y > 25), '布黄', .70, True, True); q = h.poly([(0, 3), (33, 3), (30, 11), (3, 11)]); h.put(q, '灰', .30, True, True); h.put(h.box(0, 2, 33, 3), '灰', .42, True, True); h.put(h.box(3, 0, 30, 1), '布黄', .62, True, True); h.杆([(24, 3), (29, 0)], '木', .40, 1)
# ================================================================ 借现成的新图
借 = {'皮货的木箱': '逆光/小物件/上铺的木箱', '牌坊边的罐': '逆光/小物件/面缸', '水铺的大缸': None, '没上釉的罐': '逆光/小物件/装车台的罐一', '楼上的鼓槌筐': '沙漠房子/成品/屋里的东西/菜铺里的筐', '装瓜的筐': '逆光/小物件/车马店的草料筐', '桥尾的罐': '逆光/小物件/老窑的水罐',
 '剃头的水盆': '逆光/小物件/木盆', '糖水罐': '沙漠房子/成品/屋里的东西/缸里的茶罐', '写信层的罐': '逆光/小物件/屋顶湿罐', '木廊的水缸': '沙漠房子/成品/屋里的东西/药缸', '井边的水罐': '逆光/小物件/装车台的罐三', '窖里的水罐一': '沙漠房子/成品/屋里的东西/客栈的水缸', '窖里的水罐二': '逆光/小物件/小缸',
 '台阶边的罐': '逆光/小物件/晒场的水罐', '旧货里的罐': '逆光/小物件/等着补的缸', '药铺门口的药缸': '逆光/小物件/淘家的水缸', '木廊三的罐': '逆光/小物件/装车台的罐一', '窖里的木盆': '沙漠房子/成品/屋里的东西/菜铺的水盆', '茶座的桌一': '逆光/小物件/淘家的饭桌', '茶座的罐': '逆光/小物件/面缸', '茶馆外的罐': '逆光/小物件/老窑的水罐', '墩台四的破缸': '逆光/小物件/坡顶裂了的大罐'}
借 = {k: v for k, v in 借.items() if v}
@件('水铺的大缸')
def _(h):
    """存水的大缸，盖着草编的盖，肚子上一道补过的缝。"""
    m = h.旧; X, Y = h.X, h.Y; w, H = h.宽, h.高; h.put(m, '米', .43 + (h.ns(9, 6) - .5) * .06 - .07 * (X > w * .62 + h.ly(12) * 4), True, True); q = m & (Y < 4); h.put(q, '席', .42, True, True); h.dv(m & (Y == 4), -.10); q = h.line([(9, 14), (12.5, 21), (14, 30)]) & m; h.dv(q, .17); h.dv(m & (np.abs(Y - 12) < .7), -.05)
# ================================================================ 出、查
def 沉窖(a, 冷):
    """地窖里：压暗，往窖里那口光的颜色靠。冷 = 有水的那条青绿的，不冷 = 桥尾那间土的。"""
    z = a[..., :3] / 255.; g = z.mean(-1, keepdims=True); c = np.array([.17, .30, .27] if 冷 else [.36, .25, .20]); z = z * (.62 if 冷 else .78); k = .34 if 冷 else .22; o = a.copy(); o[..., :3] = np.clip((z * (1 - k) + c * (.45 + 1.1 * g) * k) * 255, 0, 255); return o
def 压(a, k): o = a.copy(); o[..., :3] = a[..., :3] * k; return o        # 借来的放进暗屋里：整张压一档
def 名单():
    L = {}
    for f in sorted(OLD.glob('sand_ji_*/walk.json')):
        for p in json.loads(f.read_text())['props']:
            if p['id'] in 新件 or p['id'] in 借: L[p['id']] = (f.parent.name, p)
    return L
def 出(ids=()):
    J = OUT / '件.json'; D = json.loads(J.read_text()) if J.exists() else {}; L = 名单()
    for n in ids or L:
        块, p = L[n]; a = np.array(_I.open(A / f'{借[n]}.png').convert('RGBA')) if n in 借 else 画(块[8:], n); a = 沉窖(a, 块[8:] != 'x5') if n.startswith('窖里') else a; a = np.array(_I.open(A / '大秤_小件/冰砖/窖里的冰砖.png')) if n == '窖里的冰砖' else a;      # 冰砖重画了，在 大秤/冰砖.py，颜色已经照着窖里调过
        a = 压(a, .80) if n in 借 and p.get('house') else a; _I.fromarray(a).save(OUT / f'{n}.png'); D[n] = dict(大小=[a.shape[1], a.shape[0]], 层='小物件', 时=p.get('when'), 块=块, 本地=p['at'], **({'借': 借[n]} if n in 借 else {}))
    J.write_text(json.dumps(D, ensure_ascii=False, indent=1)); print(len(L), '件')
def 查():
    坏 = 0; L = 名单(); 位 = {}
    for n, (块, p) in L.items():
        o = 旧图(块[8:], n)[..., 3] > 127; b = np.array(_I.open(OUT / f'{n}.png'))[..., 3]; a = b > 127; bb = lambda m: (np.nonzero(m.any(0))[0][[0, -1]].tolist(), np.nonzero(m.any(1))[0][[0, -1]].tolist()); 外 = lambda m: m if m.mean() > .62 else np.maximum.accumulate(m, 1) & np.maximum.accumulate(m[:, ::-1], 1)[:, ::-1]; 合 = (外(a) & 外(o)).sum() / (外(a) | 外(o)).sum() if a.shape == o.shape else 0; 差一 = lambda p, q: max(abs(i - j) for u, v in zip(p, q) for i, j in zip(u, v)) <= 1; 好 = a.shape == o.shape and 差一(bb(a), bb(o)) and a[-1].any() and 合 >= .84 and ((b > 0) & (b < 255)).sum() == 0; 坏 += not 好
        if not 好: print('差', n, a.shape[::-1], o.shape[::-1], bb(a), bb(o), round(float(合), 2), 借.get(n, ''))
        if n in 借: 位.setdefault(借[n], []).append((块, p['at'], n))
    print(len(L), '件，', 坏, '件不合'); print('借了两次的', {k: v for k, v in 位.items() if len(v) > 1})
if __name__ == '__main__' and ARG[:1] == ['出']: 出(ARG[1:]); 查()
if __name__ == '__main__' and ARG[:1] == ['查']: 查()
