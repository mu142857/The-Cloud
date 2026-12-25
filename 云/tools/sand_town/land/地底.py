"""镇子地底下（main，镇 260～2730、y 380～720）：地窖和旧土洞脚下那条平的深红土、上沿那道紫；街面底下那个紫黑的放瓶子的小坑；埋着的锚。
在 洞底.py 之后跑。土层和 洞底.py 同一套，走的线、地上的光斑、埋着的船、旧窑、砖墙不动。从 地面_新/打磨前/地底/ 的原样重画。"""
from 埋物 import *; import shutil, 崖石, 土层, 桥石; from 镇 import cavef; from pathlib import Path
土层.沟['底'] = (); CL = Path(__file__).resolve().parents[4]; T = CL / '云/art/sand_town/逆光'; S = CL / '云/art/sand_town/地面_新/打磨前/地底'; 块 = {'陶瓦镇/sand_zhenxi': (-1960, 0), '槐树下': (0, 0), '陶瓦镇/sand_yaopo': (1440, -270), '陶瓦镇/sand_tukeng': (3100, 220), '陶瓦镇/sand_tu_zhong': (0, 540), '陶瓦镇/sand_tu_dong': (1440, 680)}; x0, y0, x1, y1 = -560, 380, 3180, 780
def lab_(P): return KG.rgb2lab(P.a[..., :3])
def 涂色(B, q, l, a, b): B.a[q, :3] = KG.lab2rgb(np.stack([np.broadcast_to(v, B.X.shape) for v in (np.round(np.asarray(l) / .0125) * .0125, a, b)], -1)[q])
def 画():
    B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = 0; 存 = []
    for k, (px, py) in 块.items():
        f = T / k / 'main.png'; o = S / k.split('/')[-1] / 'main.png'
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
        a = np.array(Image.open(o).convert('RGBA')); X0, X1, Y0, Y1 = max(px, x0), min(px + a.shape[1], x1), max(py, y0), min(py + a.shape[0], y1); g = (np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0], np.s_[Y0 - py:Y1 - py, X0 - px:X1 - px]); v = a[g[1]]; z = v[..., 3] > 0; B.a[g[0]][z] = v[z]; 存.append((f, a, g, z))
    X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; 原 = B.a.copy(); lab = lab_(B); F = cavef(B.xs)[None]
    # 紫的都往暖里收：只收暗的
    紫 = ok & (lab[..., 2] < .017) & (lab[..., 0] < .33) & (lab[..., 1] > .008) & (Y > 400); q = lab[紫].copy(); q[:, 2] = np.maximum(q[:, 2], .021 + .2 * np.maximum(q[:, 0] - .2, 0) * .3); q[:, 1] = np.clip(q[:, 1], .036, .050); q[:, 0] = np.maximum(q[:, 0], .20); B.a[紫, :3] = KG.lab2rgb(q)
    # 脚下那条土
    d = Y - F; 上 = 15 + 3 * wave(X, 41, 6801) + 1.6 * wave(X, 13, 6802) + .8 * wave(X, 5, 6803); 行 = np.floor((Y + .05 * X + 3 * wave(X, 37, 6804)) / 8.); 抖 = 60 * (cellrand(行, 0 * 行, 6805) - .5) + 4 * wave(Y, 5, 6806)
    物 = np.zeros(X.shape, bool)
    for a, b, c, e in ((80, 505, 300, 600), (548, 512, 730, 604), (1088, 528, 1232, 606)): 物 |= ((X + .55 * 抖 - (a + c) / 2) / ((c - a) / 2)) ** 4 + ((Y - (b + e) / 2) / ((e - b) / 2)) ** 4 < 1 + .45 * bn(X, Y, 29, 6, 6807)
    旧锚 = (X > 2578) & (X < 2682) & (Y > 637); 亮 = grow(ok & (lab[..., 0] > .40), 3) & ~旧锚; m = ok & (d > np.where(旧锚, 4 + 1.5 * wave(X, 9, 6811), 上)) & (X > 300 + 抖) & (X < 2726 + .6 * 抖) & ~物 & ~亮 & (Y < 752 + 6 * wave(X, 47, 6808))
    U, V = X - 5940, Y - 320; o_, w_, d_ = 土层.错(U, V, 6150); 深 = np.clip((d - 上) / 80, 0, 1); 静 = np.clip(.5 + 1.3 * bn(X, Y, 190, 70, 6809), .15, 1); base = .264 - .030 * 深 - .024 * np.exp(-np.maximum(d - 上, 0) / 5.) + .014 * np.round(2 * bn(X + 2 * w_, Y, 260, 34, 6810)) / 2 + 桥石.大面(X, Y, o_, w_, d_, 1) * .7 * 静; 崖石.rocks(B, m, base, (), .9, .040, 土='底')
    q = lab_(B)[m]; q[:, 1:] += (np.array([.050, .028]) - q[:, 1:]) * .8; q[:, 0] = np.maximum(np.round((q[:, 0]) / .0125) * .0125, .20); B.a[m, :3] = KG.lab2rgb(q)
    r = np.random.default_rng(6811)
    for cx, cy, n in ((392, 548, 3), (838, 556, 4), (980, 572, 2), (1330, 552, 3), (1620, 600, 2), (1840, 640, 4), (2070, 650, 2), (2330, 668, 3), (2470, 690, 2)):
        for i in range(n):
            x, y, rr = cx + 12 * i + r.uniform(-4, 4), cy + r.uniform(-5, 5), r.uniform(5, 9) if i == 0 else r.uniform(2.5, 6); u, t = (X - x) / (rr * r.uniform(1.25, 1.8)), (Y - y - .1 * (X - x)) / rr; z = m & (np.abs(u) ** 2.8 + np.abs(t) ** 2.8 + .35 * bn(X, Y, 6, 5, 6812 + i) < 1); 崖石.调(B, m & ~z & (np.roll(z, 2, 0) | np.roll(z, 1, 1)), -.024); 崖石.调(B, z, .292 + .026 * (t < -.4) - .026 * (t > .4) - .012 * (u > .4) - lab_(B)[..., 0])
    土层.碎陶(B, m, ((452, 560, 11, 5, .16, 6821), (764, 548, 8, 4, -.2, 6822), (1000, 548, 9, 4, .12, 6823), (1420, 566, 10, 4.6, -.1, 6824), (1980, 652, 9, 4, .2, 6825), (2230, 660, 10, 4.6, -.14, 6826)))
    小坑(B, X, Y, ok); 锚(B, X, Y, ok & (Y > 640))
    assert (B.a[..., 3] == 原[..., 3]).all()
    for f, a, g, z in 存: a[g[1]][z] = B.a[g[0]][z]; Image.fromarray(a).save(f)
    print('地底', int(m.sum()), int(紫.sum()))
def 小坑(B, X, Y, ok):
    """街面底下有人掏的一个小坑，藏东西的：口子毛的，里头左上深、右下浅，底沿是踩硬的土，掉着渣。瓶子、盘子是原来的，换了暖色。"""
    l0 = lab_(B)[..., 0]; cx, 底 = 1546.5, 443; W = ok & (np.abs(X - cx) < 34) & (Y > 414) & (Y < 452); 东西 = W & (np.abs(X - cx) < 20) & (Y > 428) & (Y < 442) & (((X > 1529) & (X < 1544) & (l0 > .215) & ((np.abs(X - 1533) < 3.2) | (np.abs(X - 1541) < 3.2))) | ((X >= 1544) & (Y > 432) & (l0 > .27))); 存 = B.a[东西].copy()
    u, v = (X - cx) / 23.5, (底 - Y) / 25.; 口 = W & (v > 0) & (np.abs(u) ** 2.6 + np.clip(v, 0, 9) ** 2.2 + .20 * bn(X, Y, 8, 6, 6831) + .07 * bn(X, Y, 3, 3, 6832) < 1)
    边 = W & ~口 & (grow(口, 2)) & (Y < 底); 崖石.调(B, 边 & (X > cx) & (Y > 424), .030); 崖石.调(B, 边 & ((X <= cx) | (Y <= 424)), -.012)
    深 = np.clip(.55 + .55 * u - .55 * v + .25 * bn(X, Y, 11, 6, 6833), 0, 1); 涂色(B, 口, .205 + .080 * np.floor(深 * 4) / 3.2, .044, .028); 涂色(B, W & 口 & (np.abs(bn(X, Y, 13, 3, 6834)) < .06) & (深 > .3), .235, .044, .028)
    沿 = W & (np.abs(u) < 1.02) & (Y >= 底) & (Y < 底 + 2.2 + 1.2 * bn(X, 0 * Y, 7, 9, 6835)); 涂色(B, 沿, .330 - .045 * (Y > 底 + .5) - .03 * (np.abs(u) > .8), .052, .042); 崖石.调(B, W & ~沿 & ~口 & np.roll(沿, 2, 0), -.03)
    B.a[东西] = 存; 影 = 口 & ~东西 & (np.roll(东西, 2, 1)); 崖石.调(B, 影, -.02)
def 锚(B, X, Y, ok):
    """从前这儿是海。一口旧锚，斜着埋在土里：铁杆越往上越细，两只爪带铲子，横木断了一头，锈一块一块的；右下半边还让土压着。"""
    ang = math.radians(-27); cx, cy = 2606., 694.; dx, dy = X - cx, Y - cy; s = dx * math.cos(ang) + dy * math.sin(ang); t = -dx * math.sin(ang) + dy * math.cos(ang)      # s 顺着杆往环那头，t 往下
    锈 = bn(X, Y, 9, 6, 6841); 毛 = .5 * bn(X, Y, 5, 4, 6842); al = np.zeros(X.shape, bool); l = np.zeros(X.shape); a = np.zeros(X.shape); b = np.zeros(X.shape); 件 = []
    def 圆柱(q, n): return .350 + .075 * (n < -.45) + .03 * ((n >= -.45) & (n < -.1)) - .045 * (n > .35) - .035 * (n > .7)
    环 = np.abs(np.hypot(s - 92, t) - 8.2) - 毛 * .4; 件.append((环 < 1.9, 圆柱(None, np.where(np.hypot(s - 92, t) > 8.2, 1, -1) * 环.clip(0, 2) * .4 + (t / 9)), .046, .036))
    木宽 = 5.2 - .035 * np.abs(t) + 毛; 木 = (np.abs(s - 74 - .02 * t) < 木宽) & (t > -31) & (t < 25 + 4 * bn(X * 2, Y, 3, 9, 6843)); 件.append((木, .345 - .05 * ((s - 74) / 6 > .3) + .045 * ((s - 74) / 6 < -.45) - .030 * (np.mod(np.floor(s * .9 + .5 * wave(t, 17, 6844)), 3) == 1) * (np.abs(np.abs(t) - 9) > 2) + .05 * (np.abs(np.abs(t) - 9) < 1.6), .040, .044))
    杆宽 = 4.9 - .022 * s + 毛; 件.append(((np.abs(t) < 杆宽) & (s > -2) & (s < 86), 圆柱(None, t / 5.), .050, .038))
    R = 38.; ρ = np.hypot(s - R + 3, t); θ = np.arctan2(t, -(s - R + 3)); 臂宽 = 5.2 - 2.4 * np.abs(θ) / 1.15 + 毛; 件.append(((np.abs(ρ - R) < 臂宽) & (np.abs(θ) < 1.18), 圆柱(None, np.where(θ < 0, 1, -.2) * (R - ρ) / 5. + .3 * np.sign(θ)), .050, .036))
    for sg in (-1, 1):                                    # 爪上的铲子：一片心形的铁，中间起一道脊
        ex, ey = R - 3 - R * math.cos(1.1), sg * R * math.sin(1.1); p, q_ = s - ex, (t - ey) * sg; g = math.radians(33); u = p * math.cos(g) - q_ * math.sin(g); v = p * math.sin(g) + q_ * math.cos(g); 铲 = (u > -9) & (u < 13) & (np.abs(v) < np.where(u < -3, 7.5 + u * .35 + 2, 7.6 * (13 - u) / 16)) ; 件.append((铲 & (毛 > -.42), .375 + .035 * (v * sg < 0) - .040 * (v * sg > 1.2) + .03 * (np.abs(v) < .8), .052, .040))
    for z, L_, A_, B_ in 件: 新 = z & ok; 压 = 新 & al & 0 if False else None; l = np.where(新, L_, l); a = np.where(新, A_, a); b = np.where(新, B_, b); 影内 = np.roll(np.roll(新, 1, 0), 1, 1) & al & ~新; l = np.where(影内, l - .03, l); al |= 新
    # 土压着的地方：下面那只爪的一半、横木的下头
    盖 = (t > 13 + 7 * bn(X, Y, 23, 7, 6845) + 2 * bn(X, Y, 6, 4, 6846)) & (s > 2) & (s < 60) | (t > 14 + 3 * bn(X, Y, 9, 5, 6847)) & (s > 60) | (bn(X, Y, 15, 6, 6848) > .52) & (s > 12) & (s < 60); 露 = al & ~盖; l = l - .035 * (锈 > .22) + .02 * (锈 < -.4); a = np.where(锈 > .22, a + .012, a)
    影 = ok & ~露 & (np.roll(np.roll(露, 2, 0), 2, 1) | np.roll(露, 2, 0) | np.roll(np.roll(露, 4, 0), 3, 1) & (bn(X, Y, 9, 5, 6849) > -.1)); 崖石.调(B, 影, -.034); 涂色(B, 露, np.clip(l - .035, .22, .43), a, b); 压边 = ok & 盖 & al & grow(露, 2); 崖石.调(B, 压边, .022)
if __name__ == '__main__': 画()
