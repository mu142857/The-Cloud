"""暗渠里头露着的实土（main，整条暗渠，y 440 以下）和岔渠两头（main 加 cliff）。
原来：屏顶、脚下一条条平的暗红，埋着几块圆滚滚的大石头；岔渠两头是笔直的竖边加一段糊开的黑。
现在：实土按 土层.py 一层层压，亮度和颜色还是各处原来的（拿原图糊开的底色当底）；左头是通水窖的砖拱口（和水窖里那边一样的拱），右头是塌下来堵死的一堆湿石头。井筒、砖、贝壳、水车、水、走的线都不动。从 地面_新/打磨前/渠土/ 的原样重画。"""
from 埋物 import *; import shutil, 崖石, 土层, 桥石; from PIL import ImageFilter; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; T = CL / '云/art/sand_town/逆光/暗渠'; S = CL / '云/art/sand_town/地面_新/打磨前/渠土'; 块 = {f'sand_qu_{r}{i}': ((i - 1) * 1200, 0 if r == 's' else 560) for r in 'sx' for i in (1, 2, 3, 4)}; x0, y0, x1, y1 = 0, 440, 4800, 1120
class 层图:
    def __init__(s, 名):
        s.B = Board(x0, y0, x1 - x0, y1 - y0); s.B.a[...] = 0; s.p = []; s.名 = 名
        for k, (px, py) in 块.items():
            f, o = T / k / f'{名}.png', S / k / f'{名}.png'
            if not f.exists(): continue
            if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
            a = np.array(Image.open(o).convert('RGBA')); X0, X1, Y0, Y1 = max(px, x0), min(px + a.shape[1], x1), max(py, y0), min(py + a.shape[0], y1)
            if X0 >= X1 or Y0 >= Y1: continue
            g = (np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0], np.s_[Y0 - py:Y1 - py, X0 - px:X1 - px]); v = a[g[1]]; z = v[..., 3] > 0; s.B.a[g[0]][z] = v[z]; s.p.append((f, a, g, z))
        s.was = s.B.a.copy()
    def save(s):
        assert (s.B.a[..., 3] == s.was[..., 3]).all()
        for f, a, g, z in s.p: a[g[1]][z] = s.B.a[g[0]][z]; Image.fromarray(a).save(f)
def 糊(v, m, r):                                            # 只在 m 里头平均（方框糊两遍）
    def bx(q):
        for ax in (0, 1): p = np.pad(q, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)]).cumsum(ax); n = q.shape[ax]; q = np.take(p, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(p, np.arange(n), ax)
        return q
    return bx(bx(np.where(m, v, 0.))) / np.maximum(bx(bx(m.astype(float))), 1e-6)
def 画():
    M, C = 层图('main'), 层图('cliff'); B, K = M.B, C.B; X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; lab = KG.rgb2lab(B.a[..., :3]); l0 = lab[..., 0]
    物 = ok & ((l0 > .335) | (lab[..., 2] > .040) | (lab[..., 1] < .018) | (lab[..., 1] > .068)); 物 = grow(grow(物, 1) & ~grow(~grow(物, 1), 3), 6) | grow(物 & (l0 > .37), 4)
    for a, b, c, d in ((500, 530, 706, 622), (1000, 498, 1096, 590), (1520, 672, 1724, 728), (1140, 976, 1252, 1054), (1570, 984, 1732, 1120), (2700, 480, 2806, 548), (4610, 440, 4800, 640), (2640, 440, 2800, 500)): 物 |= ((X - (a + c) / 2) / ((c - a) / 2)) ** 4 + ((Y - (b + d) / 2) / ((d - b) / 2)) ** 4 < 1
    物 |= grow(ok & (l0 > .47), 14) & (Y < 540)
    for x, y, w, h in ((3390, 966, 150, 100), (3080, 1010, 150, 64), (1440, 1036, 120, 60), (1956, 506, 180, 60), (2384, 520, 110, 72)): 物 &= ~(((X - x) / (w / 2 + 6)) ** 2 + ((Y - y) / (h / 2 + 6)) ** 2 < 1)
    空 = ~ok; 距 = np.zeros(X.shape); e = 空.copy()
    for n in range(1, 11): 新 = grow(空, n); 距[新 & ~e] = n; e = 新
    距 = np.where(e, 距, 11); m = ok & ~物 & (距 > 2)
    行 = np.floor((Y + .04 * X + 3 * wave(X, 23, 6640)) / 7.); 抖 = 90 * (cellrand(行, 0 * 行, 6641) - .5) + 9 * wave(Y, 5, 6642); 区 = np.zeros(X.shape, bool)
    for a, b, c, d in ((2820, 540, 3360, 690), (3010, 868, 3500, 1078), (1360, 1006, 1530, 1078)): 区 |= (X > a + 抖) & (X < c + 抖 * .8) & (Y > b + 5 * wave(X, 31, 6643) + 3 * wave(X, 9, 6644)) & (Y < d + 5 * wave(X, 37, 6645) + 3 * wave(X, 11, 6646))
    m &= 区; 石旧 = np.zeros(X.shape, bool)
    for x, y, w, h in ((3390, 966, 176, 124), (3080, 1010, 176, 84), (1440, 1036, 146, 80)): 石旧 |= ((X - x) / (w / 2 + 6)) ** 2 + ((Y - y) / (h / 2 + 6)) ** 2 < 1
    源 = ok & ~物 & (距 > 2) & ~石旧
    Lb, ab, bb = (np.where(m, np.where(石旧, 糊(lab[..., c], 源, 48), 糊(lab[..., c], 源, 11)), 0) for c in range(3)); U, V = X + 640 + 3000, np.where(Y < 800, Y - 420, Y - 700); o_, w_, d_ = 土层.错(U, V, 6170); base = Lb + .010 - .022 * np.exp(-(距 - 2) / 3.) + 桥石.大面(X, Y, o_, w_, d_, 1) * .8 + .40 * 土层.层(U, V, 6170)[0]
    土层.沟['渠'] = (); r_ = 土层.层; 土层.沟['渠'] = ((1180, 1000, 1080, 5, 6281), (2230, 480, 640, 5, 6283), (3560, 900, 1010, 6, 6285)); v = base + r_(U, V, 6170)[0] + 土层.冲沟(X, Y, 土层.沟['渠'])
    q = np.stack([np.maximum(np.round(v / .0125) * .0125, .195), ab, bb], -1)[m]; B.a[m, :3] = KG.lab2rgb(q)
    # 嵌在土里的小石头，三两块挤一处
    L_ = lambda P: KG.rgb2lab(P.a[..., :3])[..., 0]; r = np.random.default_rng(6601)
    for cx, cy, n in ((1462, 1040, 3), (2930, 610, 3), (3080, 1020, 4), (3372, 968, 4), (3440, 1040, 2)):
        for i in range(n):
            x, y, r0 = cx + 11 * i + r.uniform(-4, 4), cy + r.uniform(-5, 5), r.uniform(3, 8) if i else r.uniform(7, 10); u, t = (X - x) / (r0 * r.uniform(1.2, 1.8)), (Y - y - .12 * (X - x)) / r0; z = m & (np.abs(u) ** 2.8 + np.abs(t) ** 2.8 + .35 * bn(X, Y, 6, 5, 6602 + i) < 1); 崖石.调(B, m & ~z & (np.roll(z, 2, 0) | np.roll(z, 1, 1)), -.026); 崖石.调(B, z, (Lb + .040 + .024 * (t < -.4) - .026 * (t > .4) - .012 * (u > .4)) - L_(B))
    土层.碎陶(B, m, ((3120, 600, 9, 4, -.15, 6612), (3204, 1030, 9, 4.4, .1, 6613)))
    左头(B, K, X, Y); 右头(B, K, X, Y); M.save(); C.save(); print('渠土', int(m.sum()))
def 平掉(P, z, X, x_ref, dirn):
    """把糊开的黑那一段换成旁边好的墙：平着挪过来抄，接头一层层错开。"""
    a = P.a.copy(); jj, ii = np.nonzero(z); 移 = dirn * (abs(int(X[z].max() - X[z].min())) + 34); src = np.clip(ii + 移, 0, a.shape[1] - 1); k = (a[jj, src, 3] > 0) & (np.sign(dirn) * (X[z] - x_ref) < -4 - 16 * cellrand(np.floor(P.Y[z] / 6), 0 * jj, 6690)); P.a[jj[k], ii[k], :3] = a[jj[k], src[k], :3]
def 左头(B, K, X, Y):
    kok = K.a[..., 3] > 0; bok = B.a[..., 3] > 0; z = kok & (X < 1074) & (Y > 900) & (Y < 1000); 平掉(K, z, X, 1074, 1); L_ = lambda P: KG.rgb2lab(P.a[..., :3])[..., 0]
    s = np.clip((1062 - X) / 60, 0, 1); 崖石.调(K, z, -np.round(.045 * s / .0125 + .5 * (土层.错(X, Y, 6170)[0] / 20)) * .0125 * (s > .1))      # 一档档暗下去，边跟着土层错开
    cx, 底, hw, 高 = 990, 990, 13, 45; dy = Y - (底 - 高 + hw); ρ = np.where(dy < 0, np.hypot(X - cx, dy), np.abs(X - cx)); θ = np.arctan2(-dy, X - cx)
    for P, o in ((B, bok), (K, kok)):
        w = o & (Y < 底) & (Y > 底 - 高 - 14); 里 = w & (ρ < hw); 圈 = w & (ρ >= hw) & (ρ < hw + 6.5 + 1.2 * (cellrand(np.floor(np.where(dy < 0, θ * 4, dy / 8)), 0 * X, 6621) - .3)); i = np.floor(np.where(dy < 0, θ * 3.3 + 40, dy / 7.5)); 缝 = 圈 & (np.where(dy < 0, np.mod(θ * 3.3 + 40, 1) * 6, np.mod(dy / 7.5, 1) * 7.5) < 1)
        深 = np.clip((ρ / hw), 0, 1); Q_ = np.stack([.205 + .030 * (X < cx - 4) * (深 > .55), np.full(X.shape, .040), np.full(X.shape, .022)], -1); P.a[里, :3] = KG.lab2rgb(Q_[里]); l = .345 + .05 * (cellrand(i, 0 * X, 6622) - .5) + .035 * (ρ > hw + 4.5) * (dy < 2) - .030 * (ρ < hw + 1.5) - .05 * 缝; P.a[圈, :3] = KG.lab2rgb(np.stack([l, np.full(X.shape, .046), np.full(X.shape, .034)], -1)[圈]); 影 = w & ~圈 & ~里 & (np.roll(np.roll(圈, 2, 0), 1, 1)); 崖石.调(P, 影, -.028)
def 右头(B, K, X, Y):
    kok = K.a[..., 3] > 0; bok = B.a[..., 3] > 0; z = kok & (X > 3190) & (X < 3290) & (Y > 860) & (Y < 960); 平掉(K, z, X, 3190, -1); s = np.clip((X - 3206) / 60, 0, 1); 崖石.调(K, z, -np.round(.050 * s / .0125 + .5 * (土层.错(X, Y, 6170)[0] / 20)) * .0125 * (s > .1))
    # 塌下来的石头：从顶上一直堆到脚下，越靠右越高；大的在底下，小的滚在外头
    r = np.random.default_rng(6631); 石 = [(3266, 942, 15), (3246, 946, 9), (3284, 930, 17), (3258, 922, 11), (3274, 906, 13), (3290, 896, 14), (3264, 892, 8), (3280, 880, 11), (3232, 949, 5), (3222, 950, 3.5), (3240, 934, 5)]
    for j, (x, y, r0) in enumerate(sorted(石, key=lambda q: q[1])):
        a = r.uniform(-.35, .35); u0, t0 = (X - x) * math.cos(a) + (Y - y) * math.sin(a), -(X - x) * math.sin(a) + (Y - y) * math.cos(a); u, t = u0 / (r0 * 1.15), t0 / (r0 * .82); f = np.abs(u) ** 2.6 + np.abs(t) ** 2.6 + .30 * bn(X, Y, 8, 7, 6632 + j); q = f < 1; ln = .300 + r.uniform(-.018, .018) + .045 * (t < -.55 - .25 * u) - .040 * (t > .45) - .020 * (u > .5) - .014 * (bn(X, Y, 7, 4, 6650 + j) > .3) - .0010 * np.clip(X - 3262, 0, 40); 绿 = (t < -.2) & (bn(X, Y, 9, 6, 6660 + j) > .12)
        for P, o in ((K, kok), (B, bok & (X > 3240))):
            w = o & (Y < 952) & (Y > 866); 崖石.调(P, w & ~q & (np.roll(q, 2, 0) | np.roll(q, -2, 1)), -.035); k = w & q; 色 = np.stack([ln, np.where(绿, -.012, .044), np.where(绿, .040, .026)], -1); P.a[k, :3] = KG.lab2rgb(色[k])
if __name__ == '__main__': 画()
