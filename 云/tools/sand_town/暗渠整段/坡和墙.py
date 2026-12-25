"""暗渠第二批细稿：碎陶片堆成的坡（镇 2350～2640，台阶底下）、旧护墙（镇 4497～4752，东头台阶底下）、水窖后门进来那一屏的灯洞（镇 1650～1820）。
坡和墙画在土断面上（叠在 渠底土 上面、近岸 下面）；后门画在洞壁上。坐标是暗渠的（镇坐标减 (640,-1960)）。
  python3 -B 坡和墙.py        写 art/sand_town/暗渠整段/待审/坡和墙/。护墙画在 护墙.py 里，跑这个会自动叫它"""
from 拱和棚 import *
OUT = CL / '云/art/sand_town/暗渠整段/待审/坡和墙'; G_ = CL / 'cloud_steam/art/jing/新/渠'
def 土底(i, x0, w):
    """主层加上盖在它上面的渠底土。回 (图, 哪里是土)"""
    d = CL / f'cloud_steam/art/newlook/areas/sand_qu_x{i}'; im = Image.open(d / 'main.png').convert('RGBA'); J = json.loads((CL / 'cloud_steam/data/maps/sand_jing.json').read_text())['wide']; q = next(q for q in J if q['pic'].endswith(f'渠底土_x{i}.png')); t = Image.open(G_ / f'渠底土_x{i}.png').convert('RGBA'); k = (i - 1) * 1200
    全 = Image.new('RGBA', (1200, 560)); 全.alpha_composite(im); 全.alpha_composite(t, (q['at'][0] - 640 - k, q['at'][1] + 1400)); a = np.array(全)[:, x0 - k:x0 - k + w]; return a, a[..., 3] > 0
年 = [('红', .330, .062, 34), ('米', .362, .044, 40), ('黑', .272, .024, 30), ('赭', .308, .052, 38)]      # 四年四层，从上往下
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
def 转(W, x, y, 角): dx, dy = W.X - x, W.Y - y; return dx * math.cos(角) + dy * math.sin(角), -dx * math.sin(角) + dy * math.cos(角)
def 影(W, c, m, k=-.045): 崖石.调(W, c & ~m & (np.roll(np.roll(m, 2, 0), 1, 1) | np.roll(m, 1, 0)), k)
def 光面(W): return lambda nx, ny: np.clip(-.55 * nx - .85 * ny, -1, 1)
def 罐底(B, clip, x, y, r, 扁, 角, L0, C, h, sd):              # 摔下来的罐底：一只浅盘子，当中一圈圈足，边上崩掉一口
    W, c = 窗(B, clip, x, y, r + 5); u, v = 转(W, x, y, 角); v = v / 扁; d = np.hypot(u, v); a = np.arctan2(v, u); 边 = r * (1 + .07 * wave(a * 9, 7, sd) - .30 * np.exp(-((np.abs(a - 1.9)) / .42) ** 2)); m = c & (d < 边)
    if not m.any(): return
    影(W, c, m); 上_ = -(W.Y - y) / r; l = L0 + .035 * 上_ + .055 * (d > 边 - 1.4) * (上_ > -.2) - .050 * (d > 边 - 1.4) * (上_ <= -.2) - .060 * (np.abs(d - r * .56) < .9) + .045 * (np.abs(d - r * .56 + 1.6) < .8) * (上_ < .2) - .022 * (d < r * .5); 色(W, m, l, C, h)
def 罐口(B, clip, x, y, r, 角, 张, L0, C, h, sd):               # 一段口沿：厚厚一道唇，底下连着一截脖子
    W, c = 窗(B, clip, x, y, r + 6); u, v = 转(W, x, y, 角); d = np.hypot(u, v * 1.35); a = np.arctan2(v * 1.35, u); 断_ = np.abs(a + 1.57) < 张 + .10 * wave(d, 5, sd); 唇 = c & 断_ & (d < r) & (d > r - 4.2); 脖 = c & (np.abs(a + 1.57) < 张 * .82 + .16 * wave(d * 2, 5, sd + 1)) & (d <= r - 4.2) & (d > r * .22); m = 唇 | 脖
    影(W, c, m); 色(W, 脖, L0 - .035 - .045 * (d > r - 6) + .020 * (np.abs(d - r * .55) < .7) + .02 * (u < 0), C, h); 色(W, 唇, L0 + .045 + .040 * (d > r - 1.4) - .050 * (d < r - 3.2), C, h)
def 罐耳(B, clip, x, y, r, 角, L0, C, h, sd):                   # 一片肚子，边上带着一只耳朵：耳朵扁扁的，两头长在肚子上
    W, c = 窗(B, clip, x, y, r * 2 + 6); u, v = 转(W, x, y, 角); 形 = np.arctan2(v, u); 肚 = c & (v > -r * .30 + .10 * u + 1.2 * wave(u, 9, sd)) & (np.hypot(u / 1.35, v - r * .2) < r * (1 + .16 * np.sign(wave(形 * 9, 6, sd + 1)))); d = np.hypot((u + r * .15) / .80, (v + r * .28) / .62); 耳 = c & (d < r * .95) & (d > r * .95 - 4.4) & (v < 0) & ~肚; m = 肚 | 耳
    影(W, c, m); 色(W, 肚, L0 - .01 - .040 * np.clip((W.Y - y) / r, -1, 1) - .03 * (np.abs(v - r * .55) < .7), C, h); 色(W, 耳, L0 + .020 + .035 * (d > r * .95 - 1.4) - .045 * (d < r * .95 - 3), C, h)
def 陶坡(B, 土):
    """一堆从台阶上倒下来的碎陶：上头薄，贴着台阶底，越往坡脚越厚，坡脚摊开压在老地面上"""
    X, Y = B.X, B.Y; r = np.random.default_rng(9901); θ = math.atan2(142, 200); 阶 = lambda x_: np.interp(x_, [1640, 1700, 1760, 1960], [968, 966, 962, 820]); 面 = 阶(X) + np.where(X > 1760, 10, np.interp(X, [1660, 1700, 1760], [22, 15, 10])) + 1.0 * wave(X, 19, 9902)
    平 = 1000 + 3.5 * wave(X, 47, 9905) + 1.4 * wave(X, 11, 9906) - np.clip((1716 - X) / 40, 0, 1) * 12; 右 = np.interp(Y, [826, 850, 885, 925, 965, 1004], [1968, 1958, 1938, 1912, 1888, 1866]) + 5 * wave(Y, 31, 9907) + 2 * wave(Y, 9, 9908); 左 = 1672 + 3 * wave(Y, 9, 9909)
    里深 = np.minimum(np.minimum(平 - Y, (右 - X) * .75), (X - 左) * .5); 蚀 = (8 + 10 * (X > 1800)) * (.5 + .5 * np.clip(bn(X, Y, 9, 6, 9910) + .5 * bn(X, Y, 4, 3, 9911), -1, 1)); 体 = 土 & (Y > 面) & (里深 > 蚀 * np.clip((Y - 面) / 10, 0, 1)); D = (Y - 面) * math.cos(θ); D = np.where(X < 1760, (Y - 面) * 1.25, D) + 2.6 * wave(X - Y, 41, 9912) + 1.0 * wave(X - Y, 13, 9913)
    k = np.clip(np.searchsorted([0, 14, 33, 40], D.ravel(), 'right') - 1, 0, 3).reshape(D.shape); 暗 = -.030 * np.clip((D - 24) / 50, 0, 1) - .042 * np.clip(1 - 里深 / 26, 0, 1); u, v = X * math.cos(θ) - Y * math.sin(θ), X * math.sin(θ) + Y * math.cos(θ)
    崖石.调(B, 土 & ~体 & (Y > 面) & grow(体, 2), -.016)
    块_ = bn(u, v, 11, 4.5, 9915); 点_ = np.stack([r.uniform(1660, 1975, 2300), r.uniform(824, 1008, 2300)], 1); 斜 = r.normal(0, .5, 2300) - θ * np.where(点_[:, 0] > 1770, .8, .2); 长 = r.uniform(1.3, 2.3, 2300)      # 小碎片：一片片有棱角的，挤在一起
    近 = np.full(X.shape, 1e9); 次 = 近.copy(); 号 = np.zeros(X.shape, int)
    for q, ((px, py), a_, e_) in enumerate(zip(点_, 斜, 长)):
        a, b = int(max(py - 13 - B.y0, 0)), int(max(px - 13 - B.x0, 0)); g = np.s_[a:a + 27, b:b + 27]; dx, dy = X[g] - px, Y[g] - py; d_ = np.abs(dx * math.cos(a_) + dy * math.sin(a_)) / e_ + np.abs(-dx * math.sin(a_) + dy * math.cos(a_)); t = d_ < 近[g]; 次[g] = np.where(t, 近[g], np.minimum(次[g], d_)); 近[g] = np.where(t, d_, 近[g]); 号[g] = np.where(t, q, 号[g])
    片k = np.array([int(k[min(max(int(py) - B.y0, 0), k.shape[0] - 1), min(max(int(px) - B.x0, 0), k.shape[1] - 1)]) for px, py in 点_]); k = 片k[号]; 调_ = r.normal(0, 1, 2300); 亮_ = np.clip(调_, -1.6, 1.6)[号]; 缝_ = 次 - 近 < .55; 杂 = r.random(2300); 混 = np.where(杂 < .12, r.integers(0, 4, 2300), 片k)[号]      # 有的滚到别的年头里去了
    for i, (_, l, C, h) in enumerate(年): m = 体 & (混 == i); 色(B, m, l - .058 + 暗 + .017 * 亮_ - .026 * 缝_ * (块_ > -.4), C * .85, h)
    取 = lambda A_, x_, y_: float(A_[int(y_) - B.y0, int(x_) - B.x0])
    for _ in range(4000):                                       # 中等的：半露着，淡淡的，不勾边
        if _ == 0: 数 = 0
        if 数 >= 60: break
        x, y = r.uniform(1680, 1962), r.uniform(832, 1000)
        if not 体[int(y) - B.y0, int(x) - B.x0] or 取(块_, x, y) < .05 or 取(里深, x, y) < 6: continue
        i = int(取(k, x, y)); _n, l, C, h = 年[i]; n = r.uniform(7, 13); W, c = 窗(B, 体, x, y, n); a, b = 转(W, x, y, -θ * (1 if x > 1770 else .15) + r.normal() * .35); b = b + r.uniform(.2, 1.4) * ((a / n) ** 2 * 4 - .4); 厚 = r.uniform(2.6, 4.4); m = c & (np.abs(a) < n / 2 * (1 - .22 * np.clip(b / 厚 + .5, 0, 1))) & (np.abs(b) < 厚 / 2); 数 += 1; 色(W, m, l - .030 + 取(暗, x, y) + .026 * (b < -厚 / 2 + 1.1) - .018 * (b > 厚 / 2 - 1), C * .92, h + r.normal() * 3)
    P = lambda i, dl=0.: (年[i][1] + dl, 年[i][2], 年[i][3])
    埋 = B.a.copy()
    罐(B, 体, 1836, 930, 34, 42, -1.02, .345, .046, 40, .18, 9921); 罐口(B, 体, 1887, 893, 14, .25, 1.15, *P(0, .010), 9941); 罐底(B, 体, 1868, 925, 9, .60, -.55, *P(1, -.035), 9942); 罐耳(B, 体, 1799, 966, 11, -.9, *P(0, .005), 9943); 罐底(B, 体, 1775, 984, 11, .55, -.2, *P(3, .025), 9944); 罐口(B, 体, 1848, 976, 16, -.45, 1.0, *P(3, .020), 9945); 罐口(B, 体, 1736, 988, 12, .10, 1.2, *P(1, -.025), 9946); 罐耳(B, 体, 1921, 866, 8, 1.9, *P(1, -.02), 9947)
    for x, y, a, b in ((1845, 953, 15, 8), (1892, 902, 13, 7), (1864, 932, 8, 6), (1791, 979, 12, 7), (1769, 993, 13, 6), (1853, 985, 15, 7), (1738, 996, 13, 5), (1925, 876, 9, 6)): m = 体 & (np.abs((X - x) / a) ** 1.6 + np.abs((Y - y) / b) ** 1.6 + .5 * (亮_ * .5) < 1); B.a[m] = 埋[m]; 崖石.调(B, 体 & ~m & np.roll(m, -1, 0), -.03)      # 后来的碎片把它们埋掉小半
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
    from 护墙 import 出墙; 出墙(件, 上土)
    a, s = 底图((1,), 0, 1200); 壁 = ~s & (a[..., 3] > 0); B = Board(960, 560, 240, 560); B.a[...] = a[:, 960:]; 壁 = 壁[:, 960:]; 后门(B, 壁, a); 裁(B, (B.a != a[:, 960:]).any(-1), '后门', 件, ('cliff 上面、小东西下面', ['cliff', 1]))
    import shutil; shutil.copy(G_ / '灯火_x1_0.png', OUT / '火苗.png'); 件['火苗'] = dict(镇=[1676, -1017], 大小=[5, 7], 格=8, 每格秒=.1, 层='main 7，和坑里那只灯同一张', over=['main', 7])
    件['小东西'] = dict(拿掉=[], 挪={}); (OUT / '位置.json').write_text(json.dumps(件, ensure_ascii=False, indent=1)); print(件)
if __name__ == '__main__': 出()
