"""赶集路板桥东头：帝国的铁栅、拴布包的桥桩、布包、绳子、栽下来的飞碟。sand-police 要的，用在 x 4785～4862。
  python3 -B 拴飞碟.py 看   → 草稿    交 → art/sand_town/拴飞碟/
铁栅和残骸画在同一张板上：栅脚正中在 (120,210)，就是镇坐标 (4862, 407)。路往东高，7 格高 1 格。"""
from 飞碟 import *; from 底 import _blur
存 = CLOUD / 'art/sand_town/拴飞碟'; 脚 = (120, 210); 路y = lambda x: 210 - (x - 120) / 7.; 格框 = (40, 96, 230, 226)      # 每格 190×130，栅脚在格里 (80,114)
def 杆(s, P, w=3.2, z=20, k=0, 尖=None):
    s.tube(P, w, None, 白铁 if k % 3 == 1 else 锈铁 if k % 3 == 2 else 漆, z, .05, rough=.05)
    if 尖: (x, y), (a, b) = P[-1], 尖; s.tube([(x, y), ((x + a) / 2, (y + b) / 2), (a, b)], w, .5, 白铁, z + .5, .10)
def 靴(s, x, z=26):      # 两根柱子的铁脚，咬在路面里，跟大秤的脚一个样
    y = 路y(x); q = (np.abs(s.X - x) < np.interp(s.Y, [y - 13, y - 8, y + 3], [4.6, 6.5, 10.5])) & (s.Y > y - 13) & (s.Y < y + 2); s.put(q, z + 3 * np.clip((s.Y - y + 13) / 5, 0, 1), 漆, .03); s.tint(q & (s.Y < y - 9.6) & (s.Y > y - 11.4), .08); [s.tint(q & (np.abs(s.X - x - d * (s.Y - y + 16) / 16) < .7), -.14) for d in (-4, 4)]; [铆(s, x + d, y - 2.4, t=.16) for d in (-7, 0, 7)]
def 锁盘(s, x, y, z=34):      # 跟它们的眼一个圈，没有灯：一块实心的锁
    s.stone(x, y, 9.4, 9.4, 4, 漆, z, .05, 2, 0); s.stone(x, y, 6.6, 6.6, 3, 黄铜, z + 3, -.06, 2, 0); d = np.hypot(s.X - x, s.Y - y); s.dig(d < 4.8, 2.4, -.12); s.put((np.abs(s.X - x) < .9) & (np.abs(s.Y - y - .6) < 2.8), z + 5, 黑洞); s.put(np.hypot(s.X - x, s.Y - y + 1.2) < 1.7, z + 5, 黑洞); [铆(s, x + 7.6 * math.cos(a), y + 7.6 * math.sin(a), t=.18, r=.9) for a in np.arange(6) * math.pi / 3 + .3]
def 牌板(s, x0, x1, y0, y1, z=30, 歪=0.):
    m = s.poly([(x0, y0), (x1, y0 - 歪), (x1 - .6, y1 - 歪), (x0 + .8, y1)], z, 漆, .02); q = (s.X > x0) & (s.X < x1) & (s.Y > y0 - 2 - abs(歪)) & (s.Y < y1 + 2) & (s.M == MATS_(漆)) & (s.Z > z - 1); [铆(s, x, y, t=.16) for x in np.linspace(x0 + 3, x1 - 3, 5) for y in (y0 + 2.4, y1 - 2.4)]; return q
@lru_cache(None)
def 栅板():
    """立着。朝西那面全是尖：栏杆顶上往西勾，脚底下三根斜桩顶着来的人。"""
    s = 板(71); x0, y0 = 脚
    for i, (d, h, 勾) in enumerate(((-13.4, 85, 7), (-7, 88, 8), (-.4, 86, 7), (6.2, 90, 8), (12.8, 85, 7))):
        x = x0 + d; 弯 = 1.6 if i == 3 else 0; 杆(s, [(x, 路y(x) + 1), (x + 弯, y0 - 34), (x, y0 - 62), (x, y0 - h + 7), (x - 1.6, y0 - h + 2)], 3.4, 14, i, (x - 勾, y0 - h - 2))
    for d, 高_, z in ((-19.6, 86, 22), (19.8, 84, 22)):
        x = x0 + d; s.tube([(x, 路y(x)), (x, y0 - 高_)], 7.4, 6.6, 漆, z, .04); s.tint((np.abs(s.X - x + 1.6) < .8) & (s.Y > y0 - 高_) & (s.Y < y0 - 14) & (s.M == MATS_(漆)), .07); s.stone(x, y0 - 高_ - .6, 5, 2.4, 2, 漆, z + 5, .08, 2.6, 0); s.stone(x, y0 - 高_ - 3.6, 2.6, 2.4, 2, 锈铁, z + 5, .06, 2, 0); 靴(s, x)
    for y in (y0 - 70, y0 - 18): s.plank(x0 - 22, y, x0 + 22, y - .6, 5.4, 漆, 24, .03, grain=0.); [铆(s, x0 + d, y - .2, t=.18) for d in (-13.4, -7, -.4, 6.2, 12.8)]
    q = 牌板(s, x0 - 17, x0 + 17, y0 - 53, y0 - 32); 掉漆(s, q, .8, 3); 锁盘(s, x0 + .5, y0 - 42.6)
    for k, (a, b, h) in enumerate(((-17, -37, 25), (-14, -31, 37), (-18, -42, 14))): 杆(s, [(x0 + a, 路y(x0 + a) - 3), (x0 + (a + b) / 2, y0 - h * .52)], 4, 31 + k, k, (x0 + b, y0 - h))
    s.poly([(x0 - 30, y0 - 7), (x0 - 12, y0 - 9), (x0 - 12, y0 - 5), (x0 - 30, y0 - 2)], 36, 漆, .02); [铆(s, x0 + d, y0 - 5.5, t=.16) for d in (-26, -16)]
    s.poly([(x0 + 20, y0 - 79), (x0 + 23.6, y0 - 77), (x0 + 24.6, y0 - 68), (x0 + 22, y0 - 60), (x0 + 21, y0 - 67)], 33, 酒, .10)      # 谁家的红布条挂住了
    掉漆(s, (s.M == MATS_(漆)) & (s.Y > y0 - 30), .5, 6); 锈水(s, s.M >= 0, x0 - 6, y0 - 32, 9, 1); 锈水(s, s.M >= 0, x0 + 9, y0 - 32, 6, 2); 积沙(s, .5); s.cut(s.Y > 路y(s.X) + 2.4); return s
def 倒板(前):
    """砸歪以后。后：西边的柱子往西歪着，东边那根和半排栏杆让飞碟压着躺向东边。前：地上只剩一截门槛和几个断茬，她抬脚就过去。"""
    s = 板(72 + 前); x0, y0 = 脚
    if 前:
        for a, b, w in ((-31, -12, 4.6), (34, 57, 4.2)): s.plank(x0 + a, 路y(x0 + a) - 1, x0 + b, 路y(x0 + b) - 2.6, w, 漆, 24, .03, grain=0.)
        for i, (d, u, v) in enumerate(((-27, -3, 7), (-20, 2.6, 9), (-14, -1.6, 5), (38, 3.6, 8), (45, 5, 6), (52, 2, 9))): x = x0 + d; 杆(s, [(x, 路y(x) - 1), (x + u * .5, 路y(x) - v * .6)], 3.2, 26, i, (x + u, 路y(x) - v - 2))
        s.poly([(x0 + 60, 路y(180) + 1), (x0 + 66, 路y(180) - 7), (x0 + 76, 路y(190) - 5), (x0 + 79, 路y(196) + 1)], 24, 锈铁, .02); [铆(s, x0 + d, 路y(188) - 2, t=.16) for d in (66, 73)]; s.stone(x0 - 40, 路y(80) - 1.4, 3.4, 2.4, 2, 漆, 24, .06, 2.4, .1); 掉漆(s, s.M == MATS_(漆), .6, 4)
    else:
        x = x0 - 21; P = [(x, 路y(x)), (x - 1.6, y0 - 36), (x - 22, y0 - 66)]; s.tube(P[:2], 7.4, 7, 漆, 22, .04); s.tube(P[1:], 7, 6.4, 漆, 23, .02); 折 = np.hypot(s.X - P[1][0], s.Y - P[1][1]) < 4.6; s.put(折 & (s.M >= 0), s.Z + .6, 锈铁, .06); s.tint((np.abs(s.X - x + 3) < .8) & (s.Y > y0 - 34) & (s.Y < y0 - 14) & (s.M == MATS_(漆)), .07)      # 从当中折了，不是弯了
        s.stone(P[2][0] + 1, P[2][1], 5, 2.4, 2, 漆, 27, .08, 2.6, 0); s.stone(P[2][0] - 1.6, P[2][1] - 2.4, 2.6, 2.4, 2, 锈铁, 27, .06, 2, 0); 靴(s, x)
        for i, (d, L) in enumerate(((-14, [(-2, -20), (-10, -38), (-22, -46)]), (-9, [(0, -9), (2, -17)]))): x = x0 + d; 杆(s, [(x, 路y(x)), *[(x + a, 路y(x) + b) for a, b in L]], 3.4, 15 + i, i, (x + L[-1][0] + (-7 if i == 0 else 3), 路y(x) + L[-1][1] - (1 if i == 0 else 5)))
        s.plank(x0 - 27, y0 - 40, x0 - 9, y0 - 31, 5, 漆, 25, .03, grain=0.); [铆(s, x0 + d, y0 - 40 + (d + 27) * .5, t=.18) for d in (-23, -14)]      # 上头那道横梁剩的一截
        for i, (a, b, c, e) in enumerate(((30, -3, 92, -21), (36, -8, 97, -28), (40, -13, 90, -31))): 杆(s, [(x0 + a, y0 + b), (x0 + (a + c) / 2, y0 + (b + e) / 2 + 2), (x0 + c, y0 + e)], 3.4, 14 + i, i, (x0 + c + 8, y0 + e - (1, 6, 7)[i]))      # 躺向东边的半排
        s.tube([(x0 + 26, y0 - 2), (x0 + 60, y0 - 16), (x0 + 88, y0 - 41)], 7, 6.4, 漆, 21, .04); s.stone(x0 + 89, y0 - 42, 4.4, 4, 2, 锈铁, 26, .06, 2.4, .1); 掉漆(s, s.M == MATS_(漆), .55, 5)
    s.cut(s.Y > 路y(s.X) + (3 if 前 else 2)); return s
骸歪, 骸移 = 22, (22, 45)      # 机身照 (120,134) 转，再挪这么多；东头低
@lru_cache(None)
def 骸板():
    s = object.__new__(F); b = 壳身(.5); s.__dict__ = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in b.__dict__.items()}; X, Y = s.X - CX, s.Y - CY; m = s.M >= 0
    s.cut((Y < -39.5) & (X < -4)); 
    s.cut((X > 34 + 2.4 * np.sin(Y * 1.1)) & (Y < -8)); 皱 = (X > 18) & (s.M >= 0) & (Y > -24); s.Z[皱] += (2.6 * np.sin(X * .62 + Y * .22))[皱]; s.tint(皱, .07 * np.sign(np.sin(X * .62 + Y * .22)))      # 东头撞瘪了，铁皮挤成褶
    s.poly([(CX + 29, CY - 21), (CX + 36, CY - 27), (CX + 42, CY - 25), (CX + 37, CY - 15), (CX + 31, CY - 12)], 30, 锈铁, .06)
    坑 = np.hypot((X + 9) / 9, (Y + 29) / 6.4); k = (坑 < 1) & (s.M >= 0) & (Y < -21); s.Z[k] -= 6 * (1 - 坑[k] ** 2); s.tint(k & (坑 > .72) & (Y > -28), .10)      # 锅上一个大坑
    洞 = np.hypot((X + 31) / 8, (Y + 13.5) / 4.6) < 1 + .2 * np.sin(X * 1.7); s.put(洞 & (s.M >= 0), s.Z - 3, 黑洞); s.tint(shift(洞, 0, -1, False) & ~洞, .14)      # 西边边圈豁了，线从里头掉出来
    return s
def 死眼():
    """灭了的厚玻璃：看得见里头是空的，一道裂纹从右上劈到左下。"""
    e = 眼片((.3, .8), 1.); m = e[..., 3] > 0; l = e[..., :3].astype(float).mean(-1); t = np.array([(46, 30, 28), (66, 45, 39), (92, 66, 54), (128, 96, 76), (188, 148, 112)]); i = np.clip(((l - l[m].min()) / (np.ptp(l[m]) + 1) * 3.2).astype(int), 0, 3); e[m, :3] = t[i[m]]
    for P in ([(8, -8), (3, -3), (1, 1), (-4, 4), (-6, 9)], [(1, 1), (6, 5)], [(-4, 4), (-9, 2)]):
        for x, y in spline([(CX + a, CY + b) for a, b in P], .5): y, x = int(y), int(x); e[y, x, :3] = t[4] if m[y, x] else e[y, x, :3]
    k = m & (np.hypot(np.mgrid[0:H, 0:W][1] - CX + 4, np.mgrid[0:H, 0:W][0] - CY + 5) < 4.2) & (np.mgrid[0:H, 0:W][1] - CX + np.mgrid[0:H, 0:W][0] - CY < -7); e[k, :3] = t[3]      # 玻璃上剩一块天光
    return e
def 齐(a):      # 外轮廓上一格一格的锯齿磨掉：上下（或左右）都空着的单格去掉
    for _ in range(2): m = a[..., 3] > 0; 上_, 下_, 左_, 右_ = (~shift(m, *d, False) for d in ((0, 1), (0, -1), (1, 0), (-1, 0))); a[m & ((左_ & 右_) | (上_ & 下_))] = 0
    return a
def 骸图():
    心 = (CX, CY - 16); g = 转(骸板(), 骸歪, 心, 骸移); a = 齐(照(g)); X, Y = 骸板().X - CX, 骸板().Y - CY; 窝_ = (np.hypot(X, Y) < 11.6) & (骸板().Z < 40); a[转图(np.stack([窝_ * 255] * 4, -1).astype(np.uint8), 骸歪, 心, 骸移)[..., 3] > 0] = 0; 线 = 线图(); o = 叠大(转图(死眼(), 骸歪, 心, 骸移), a, 线); o = np.array(o); y, x = np.mgrid[0:高, 0:宽] + .5; o[y - 上 > 路y(x - 左) + 1.5 + 1.2 * np.sin(x * .5)] = 0; return Image.fromarray(o)
def 线图():      # 豁口里耷拉下来的三根线，一根还包着红皮
    s = 板(66); p = lambda x, y: 点((CX + x, CY + y), 骸歪, (CX, CY - 16), 骸移); a, b, c = p(-34, -12), p(-29, -11), p(-26, -12); t0, t1, t2 = p(-10, -39), p(-14, -48), p(-33, -45); s.tube([t0, t1], 2.2, 2, 漆, 40, .10); s.tube([t1, t2], 2, 1.6, 漆, 40, .14); s.stone(t2[0], t2[1], 2.2, 2.2, 2, 黄铜, 42, .18, 2, 0)      # 天线折了，往后耷拉
    [s.tube(P, w, None, k, 40, t) for P, w, k, t in (([a, (a[0] - 4, a[1] + 9), (a[0] - 1, a[1] + 18), (a[0] - 5, a[1] + 26)], 1.9, 酒, .16), ([b, (b[0] + 1, b[1] + 12), (b[0] - 3, b[1] + 20)], 1.7, 漆, .10), ([c, (c[0] + 5, c[1] + 8), (c[0] + 2, c[1] + 15), (c[0] + 6, c[1] + 17)], 1.7, 黄铜, .06))]; return 照(转(s), 边=.6)
沙色 = [(150, 96, 70), (190, 134, 98), (221, 178, 134), (240, 214, 172)]
def 拱沙():      # 砸下来拱起来的一道沙，压在机身脚前头
    o = np.zeros((高, 宽, 4), np.uint8); r = np.random.default_rng(4)
    for x in range(96, 176):
        u = (x - 96) / 80; h = 9 * math.sin(math.pi * u) ** .8 * (.62 + .38 * math.sin(u * 9 + 1)) + 1.2 * r.random(); g = 路y(x)
        for y in range(int(g - h), int(g + 3)): d = y - (g - h); o[y + 上, x + 左] = (*沙色[3 if d < 1.6 else 2 if d < 3.6 + r.random() else 1 if r.random() < .93 else 0], 255)
    return Image.fromarray(o)
格 = lambda q: Image.fromarray(np.asarray(q)).crop((左 + 格框[0], 上 + 格框[1], 左 + 格框[2], 上 + 格框[3]))
图们 = lambda: dict(栅立=格(照(转(栅板()))), 栅后=格(照(转(倒板(0)))), 骸后=格(骸图()), 骸前=格(拱沙()), 栅前=格(照(转(倒板(1)))))
def 现场(k, 时段, 镜=(4640, 210), 人=None):
    a = Image.open(试 / {'noon': '场_午.png', 'evening': '场_晚.png'}[时段]).convert('RGBA'); q = lambda n: Image.fromarray(染(G[n])) if 时段 == 'evening' else G[n]; at = (4862 - 80 - 镜[0], 407 - 114 - 镜[1])
    def 人们():
        if 人: import hide_sim as HS; 地_ = round(407 - (人 - 4862) / 7); h = HS.Hero(lambda x, y: y >= 407 - (x - 4862) / 7, 人, 地_ - 1, 1); [h.step(1 / 60) for _ in range(40)]; b = h.paint(.1); b = Image.fromarray(染(b) if 时段 == 'evening' else b); a.alpha_composite(b, (round(人 - 92 - 镜[0]), 地_ - 101 - 镜[1]))
    if k: [a.alpha_composite(q(n), at) for n in ('栅后', '骸后')]; 人们(); [a.alpha_composite(q(n), at) for n in ('骸前', '栅前')]
    else: a.alpha_composite(q('栅立'), at); 人们()
    前 = Image.open(试 / {'noon': '前_午.png', 'evening': '前_晚.png'}[时段]).convert('RGBA') if (试 / '前_午.png').exists() else None
    if 前: a.alpha_composite(前)
    return a.convert('RGB')
if __name__ == '__main__':
    from 余 import 染; sys.path.insert(0, str(CLOUD / 'art/sand_town/主角/_design')); c = sys.argv[1]; G = 图们()
    if c == '看':
        o = Image.new('RGB', (1920, 1620)); [o.paste(现场(k, t, 人=人).resize((960, 540), 0), (x, y)) for k, t, 人, x, y in ((0, 'noon', 4806, 0, 0), (1, 'noon', 4806, 960, 0), (0, 'evening', 4806, 0, 540), (1, 'evening', 4880, 960, 540), (1, 'noon', 4940, 0, 1080), (1, 'noon', None, 960, 1080))]; q = 现场(1, 'noon'); o.paste(q.crop((120, 80, 360, 215)).resize((960, 540), 0), (960, 1080)); o.crop((0, 540, 1920, 1620)).save(试 / 'q.png')
