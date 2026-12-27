"""第 4 轮打回重画的两件（sand-key，12-25）：街32 草垛车、街35 老树。都会动：
  草垛车   车和草垛不动，披下来的草梢一层一件、绳头一件，各 7 格，跟着风（wind）
  老树     树干不动，树冠六团，一团一件，各 7 格，错开着晃
python3 -W ignore -B 第四轮_补.py 出夹 [草垛车] [老树]      出图和 件.json（位置、先后）"""
import sys, math, json; from pathlib import Path; sys.dont_write_bytecode = True
这 = Path(__file__).resolve(); sys.path[:0] = [str(这.parent), str(这.parents[1] / '前景')]
import numpy as np; from PIL import Image; from scipy import ndimage as ND; import 笔; from 新四件 import F, HX, 料, 光色, 不抬, 麻, 粗木, 深
from 第四轮 import 车木, 树皮, 硬
格 = [-3, -2, -1, 0, 1, 2, 3]
def 存横排(出, 名, 帧):
    m = np.any([q[..., 3] > 0 for q in 帧], 0); ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; Image.fromarray(np.concatenate([q[y0:y1, x0:x1] for q in 帧], 1)).save(出 / f'{名}.png'); return int(x0), int(y0), int(x1 - x0), int(y1 - y0)
def 条(名, at, size, over, **k): return {'layer': 名, 'pic': f'res://planets/art/jing/新/壁纸/{名}.png', 'at': at, 'size': size, 'over': over, 'look': 'new', **k}
# ---------------------------------------------------------------- 草垛车
干草 = 料('干草', .046, .080, 54, 80, .27, .82); 草缝 = 料('草缝', .042, .060, 48, 62, .20, .38)
宽, 高, 车在 = 236, 208, [5402, 205]
# 每层：下沿 y、左右到哪、顶弧多高、中线。从下往上，上一层压着下一层
层们 = [(163, 14, 219, 44, 118), (135, 7, 213, 48, 114), (104, 22, 206, 46, 118), (76, 38, 189, 40, 120), (47, 63, 171, 28, 122)]
绳位 = [((93, 27), (86, 60), (78, 110), (72, 160)), ((146, 17), (158, 60), (165, 110), (168, 160))]
def 沿(k, x):      # 这一层的下沿，长短不齐
    y, a, b, h, c = 层们[k]; r = 笔.line1(400, 17, 60 + k, 2); q = 笔.line1(400, 5, 80 + k, 2); u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return y - 9 * (2 * u - 1) ** 2 + 11 * (np.interp(x, np.arange(400), r) - .5) + 6 * (np.interp(x, np.arange(400), q) - .5)
def 弧(k, x):
    y, a, b, h, c = 层们[k]; x = np.asarray(x, float); u = np.where(x < c, (c - x) / (c - a), (x - c) / (b - c)); t = y - 8 - h * np.sqrt(np.clip(1 - np.abs(u) ** 2.3, 0, 1))
    if k == 4: t = t + 13 * np.exp(-((x - 88) / 13) ** 2) + 4 * np.exp(-((x - 128) / 7) ** 2) - 3 * np.exp(-((x - 112) / 9) ** 2)      # 顶上左边塌下去一块
    for P in 绳位: t = t + 3.6 * np.exp(-((x - P[0][0]) / 3.4) ** 2)      # 绳子勒进去的地方草凹下去
    return t
def 亮度(x, y): u = (x - 126 + .16 * (y - 90)) / 26; return -.25 + .47 / (1 + math.exp(-3.0 * u))      # 右边迎光一整片亮，左边一整片暗
def 一根(s, k, x, y, l, z, r, 晃=0., w=1.7, 深浅=0.):
    _, a, b, _, c = 层们[k]; u = (x - c) / ((b - a) / 2); d = u * .62 + r; e = 晃 * 1.; s.tube([(x, y), (x + d * l * .45 + e * .22, y + l * .5), (x + d * l + e, y + l * (1 - .10 * abs(u)))], w, .8, 干草, z, 亮度(x, y) + 深浅)
def 草垛车(出):
    不抬(); 光色('#ffe6b0', '#ecc48a', '#c9a06c'); 笔.档次['自己'] = None; s = F(宽, 高, 8101); X, Y = s.X, s.Y; xs = X[0]
    for k in range(5):
        rr = np.random.default_rng(810 + k); y, a, b, h, c = 层们[k]; z = 8 + 9 * k; m = (X > a) & (X < b) & (Y > 弧(k, xs)[None]) & (Y < 沿(k, xs)[None] - 2); s.put(m, z, 草缝, .05, .0)
        列 = [(x, q) for q in np.arange(0, 1.01, .11) for x in np.arange(a + 1, b - 1, 2.6)]
        for x, q in 列:      # 一把把从上往下披
            x += rr.uniform(-1.6, 1.6); t0, t1 = float(弧(k, x)), float(沿(k, x)); l = rr.uniform(13, 21); y0 = t0 + (t1 - l * .75 - t0) * q
            if t1 - t0 < 7: continue
            y0 = max(y0, t0); 一根(s, k, x, y0, min(l, t1 - y0 + rr.uniform(-3, 2)), z + 2 + 5 * q, rr.normal(0, .10), 0, rr.uniform(1.5, 2.3), .045 * math.sin(x * .33 + k) + rr.uniform(-.035, .035))
        for x in np.arange(a + 3, b - 3, 1.9): t1 = float(沿(k, x)); 一根(s, k, x, t1 - 9, 9 + abs(rr.normal(0, 3)), z + 8.4, rr.normal(0, .10), 0, 1.7, rr.uniform(-.03, .03))      # 下沿那一排，长短不齐
        for x in np.arange(a + 6, b - 6, 5.3):      # 轮廓上支出来的几根
            if rr.random() < .55: t0 = float(弧(k, x)); q = 1 if x > c else -1; s.tube([(x - q * 3, t0 + 3), (x + q * 2, t0 - 1), (x + q * rr.uniform(4, 8), t0 + rr.uniform(-3, 3))], 1.4, .8, 干草, z + 3, 亮度(x, t0))
        if k:      # 压在下一层上的影子：一道深缝
            d = Y - 沿(k, xs)[None]; g = (d > -1) & (d < 7.5 + 2.4 * s.nz(9, 60, 40 + k)) & (X > a + 2) & (X < b - 2) & (s.Z < z) & (s.M >= 0); s.T[g] -= .40 - .026 * np.clip(d[g], 0, 8)
    for P in 绳位:      # 捆绳：两边的草给勒出一道沟
        px = np.interp(Y[:, 0], [q[1] for q in P], [q[0] for q in P])[:, None]; d = np.abs(X - px); g = (Y > P[0][1]) & (Y < 160) & (s.M >= 0); s.tint(g & (d < 3.6), -.13); s.tint(g & (d < 2.2), -.08); s.tube(P, 2.2, None, 麻, 56, -.04, 0, 3.2, 0)
    s.tube([(174, 66), (189, 38), (195, 26)], 2.7, 2.3, 粗木, 58, -.10, .1)      # 木叉斜插在右边肩膀上
    for q in ([(195, 26), (190, 18), (192, 8)], [(195, 26), (200, 17), (202, 8)], [(195, 26), (206, 22), (212, 14)]): s.tube(q, 2.1, 1.6, 粗木, 59, -.08, .1)
    for x, l in ((168, 9), (171, 12), (174, 13), (177, 11), (180, 8)): 一根(s, 4, x, 59 + abs(x - 174) * .4, l, 61, 0, 0, 1.8, .02)      # 叉脚插在草里，几把草盖着它
    s.tube([(10, 162), (70, 164.5), (160, 164.8), (224, 162)], 7, None, 车木, 62, .03, .14); [s.tube([(x, 150), (x - .5, 169)], 3.6, 3, 车木, 61, .02, .12) for x in (16, 74, 116, 156, 217)]
    for cx, R in ((40, 36), (190, 36)):
        cy = 206 - R; r = np.hypot(X - cx, Y - cy); s.put((r < R) & (r > R - 5.6), 70, 车木, .05); s.tint((r < R - 4.2) & (r > R - 5.6), -.14); s.tint((r < R) & (r > R - 1.4), .09)
        for i in range(12): t = i * math.pi / 6 + .11; s.tube([(cx + 5 * math.cos(t), cy + 5 * math.sin(t)), (cx + (R - 3.4) * math.cos(t), cy + (R - 3.4) * math.sin(t))], 3.2, 2.4, 车木, 67, -.01, .1)
        s.stone(cx, cy, 7, 7, 6, 车木, 72, .10, 2, .05); s.stone(cx, cy, 2.6, 2.6, 2, 笔.铁, 80, .12, 2, 0)
    s.E[((X < 124) | ND.binary_erosion(s.Z > 0, iterations=3) | ND.binary_erosion(s.M >= 0, iterations=3)) & (Y < 160)] = 0; s.E[(X > 178) & (Y < 48) & (s.Z >= 58)] = 0      # 亮边只留右边外轮廓那一条
    体 = 硬(s.out((.80, -.60), 6, 1., 底=.46, 沉=.12, keep=4)); 前 = s.Z > 54; Image.fromarray(体).save(出 / '草垛车.png'); 件 = [条('草垛车', 车在, [宽, 高], ['cliff', 1])]
    for k in (4, 3, 2, 1):      # 每一层披下来的草梢
        帧 = []
        for g in 格:
            q = F(宽, 高, 8200 + k); rr = np.random.default_rng(830 + k); _, a, b, _, c = 层们[k]
            for x in np.arange(a + 4, b - 3, 4.1):
                x += rr.uniform(-1.5, 1.5); l = rr.uniform(12, 19); f = rr.uniform(.6, 1.15); r = rr.normal(0, .10); w, v = rr.uniform(1.5, 2.1), rr.uniform(-.03, .03)
                if min(abs(x - np.interp(层们[k][0], [i[1] for i in P], [i[0] for i in P])) for P in 绳位) > 5: 一根(q, k, x, float(沿(k, x)) - 8, l, 20, r, g / 3 * 2.6 * f, w, v)
            o = 硬(q.out((.80, -.60), 6, 0., 底=.43, 沉=.12, keep=4)); o[前] = 0; o[..., :3][o[..., 3] == 0] = 0; 帧.append(o)
        x, y, w, h = 存横排(出, f'草垛车_梢{5 - k}', 帧); 件.append(条(f'草垛车_梢{5 - k}', [车在[0] + x, 车在[1] + y], [w, h], ['cliff', 1], cells=7, wind=round(.10 + .17 * (4 - k), 2)))
    帧 = []
    for g in 格:      # 两根绳头，从车板底下垂着，头上打个结
        q = F(宽, 高, 8300)
        for x, l, f in ((74, 24, 1.), (168.5, 17, .75)): e = g / 3 * 3 * f; q.tube([(x, 160), (x + e * .3, 160 + l * .5), (x + e, 160 + l)], 2.1, None, 麻, 20, -.02, 0, 3.2, 0); q.stone(x + e, 161 + l, 2, 2.2, 2, 麻, 24, .02, 2, 0); q.tube([(x + e, 162 + l), (x + e * 1.3 + .6, 167 + l)], 1.6, 1, 麻, 20, -.06, e=0)
        帧.append(硬(q.out((.80, -.60), 5, 0., 底=.42, 沉=.05, keep=4)))
    x, y, w, h = 存横排(出, '草垛车_绳头', 帧); 件.append(条('草垛车_绳头', [车在[0] + x, 车在[1] + y], [w, h], ['cliff', 1], cells=7, wind=.55)); return 件
# ---------------------------------------------------------------- 老树
橄叶 = 料('橄叶', .030, .064, 84, 108, .20, .62); 树在 = [6194, 172]
# 六团：[圆心, 半宽半高, 里头几个鼓包, 晚多少, 挪几像素, 从哪儿长出来]。大小不一，前头的后画
团们 = [('左上', 80, 58, 27, 15, 3, .12, 2.0, (96, 84)), ('右', 214, 72, 39, 21, 5, .42, 2.4, (176, 92)), ('顶', 141, 44, 53, 27, 8, .24, 2.6, (150, 74)), ('左', 52, 88, 48, 20, 5, .05, 2.4, (74, 96)), ('右下', 240, 102, 23, 10, 2, .58, 1.8, (222, 92)), ('左下', 98, 104, 20, 9, 2, .30, 1.4, (100, 96))]
def 片(s, 边, x, y, a, ln, wd, z, t):      # 一片叶子。里头的两半几乎一样亮，团才并得起来；沿上的分得清
    r = math.radians(a); ux, uy = math.cos(r), math.sin(r); p = (s.X - x) * ux + (s.Y - y) * uy; q = -(s.X - x) * uy + (s.Y - y) * ux; u = p / ln; q = q - .25 * ln * u * u; w = wd * ln * np.sin(np.pi * np.clip(u, 0, 1) ** .72) ** .85; m = (u > 0) & (u < 1) & (np.abs(q) < w); k = 1. if 边 else .32
    s.put(m, z + (1.6 if 边 else .7) - (.9 if 边 else .35) * np.abs(q) / np.maximum(w, .5), 橄叶, t + k * np.where(np.abs(q) < .55, -.10, np.where(q * (1 if ux >= 0 else -1) < 0, .09, -.05)), 1.)
def 一团(k):
    名, cx, cy, a, b, 几, _, _, _ = 团们[k]; s = F(292, 230, 9100 + k); rr = np.random.default_rng((910, 911, 936, 913, 914, 915)[k]); 包 = []
    for i in range(几): t = math.pi * (1.04 + .92 * (i + .5) / 几) if i < 几 - 几 // 3 else rr.uniform(.15, .85) * math.pi; q = rr.uniform(.42, .60); 包.append((cx + a * .60 * math.cos(t), cy + b * .50 * math.sin(t), a * q, b * rr.uniform(.55, .72)))
    包.append((cx, cy, a * .62, b * .72)); 包.sort(key=lambda q: q[1])
    for j, (x0, y0, p, q) in enumerate(包):      # 一个鼓包：顶上亮、底下暗，只按形走，不按一片片叶子走
        for i in range(int(p * q * .24) + 8):
            r, t = math.sqrt(rr.uniform(0, 1)), rr.uniform(0, 2 * math.pi); u, v = r * math.cos(t), r * math.sin(t); x, y = x0 + p * u, y0 + q * v; w = (y - cy) / b; 边 = r > .82
            向 = math.degrees(math.atan2(v * .7 + .25, u + .001)) if 边 else rr.uniform(0, 360); 片(s, 边, x, y, 向 + rr.uniform(-28, 28), rr.uniform(4, 6.6) if 边 else rr.uniform(7, 17), .44, 10 + j * 5 + 7 * (1 - r * r) - 5 * v, .10 - .20 * v - .15 * w + .04 * u + rr.uniform(-.03, .03))
    return s
def 晃(o, k, g):      # 靠枝子那头不动，越往外越动；整像素挪
    名, cx, cy, a, b, _, _, 幅, (px, py) = 团们[k]; h, w = o.shape[:2]; Y, X = np.mgrid[0:h, 0:w]; r = np.clip(np.hypot((X - px) / a, (Y - py) / (b * 1.6)) / 1.25, 0, 1); dx = np.round(g / 3 * 幅 * (.25 + .75 * np.clip((py + 6 - Y) / (2 * b), 0, 1))).astype(int); dy = np.round(g / 3 * 幅 * .55 * np.clip((X - px) / a, -1, 1) * (r > .5)).astype(int)
    return o[np.clip(Y - dy, 0, h - 1), np.clip(X - dx, 0, w - 1)]
def 补孔(o):      # 团里漏一两格天的小孔堵上，大的留着
    m = o[..., 3] > 0; 孔, n = ND.label(~m); 大 = np.bincount(孔.ravel()); g = ~m & (大[孔] <= 9)
    if g.any(): i = ND.distance_transform_edt(~m, return_indices=True)[1]; o = o.copy(); o[g] = o[i[0], i[1]][g]
    return o
def 老树(出):
    不抬(); 光色('#f6d596', '#d9b06c', '#a58c50'); 笔.档次['自己'] = None; 偏 = 12; 干 = F(292, 230, 9004); X, Y = 干.X, 干.Y; u = 128 + 偏
    支 = [([(u - 5, 232), (u - 5, 200), (u + 1, 174), (u - 1, 148), (u + 5, 122)], 32, 19), ([(u + 5, 128), (u - 8, 108), (u - 34, 95), (u - 68, 86)], 14, 4), ([(u + 5, 128), (u + 12, 100), (u + 20, 74), (u + 22, 44)], 14, 5), ([(u + 8, 118), (u + 32, 102), (u + 58, 86), (u + 82, 66)], 11, 3.4), ([(u - 4, 116), (u - 16, 90), (u - 34, 66), (u - 50, 58)], 8, 3), ([(u + 52, 93), (u + 78, 94), (u + 104, 96)], 5, 2.6), ([(u + 16, 88), (u + 2, 70), (u - 10, 52)], 6, 2.6), ([(u - 30, 97), (u - 40, 101), (u - 50, 102)], 4, 2.2)]
    for i, (P, a, b) in enumerate(支): 干.tube(P, a, b, 树皮, 10 - i * .5, .02, .22)
    里 = 干.Z > 0
    for q, t in ((-10, -.10), (-6, .06), (-1.5, -.12), (3, .07), (7, -.13), (11, -.05)): 干.tube([(u + q * 1.3, 230), (u + q - 2, 192), (u + q * .9 + 4, 166), (u + q * .6, 144), (u + 4 + q * .6, 126), (u + 4 + q * 1.5, 112 - abs(q)), (u + 5 + q * 2.6, 100 - abs(q) * .6)], 2.2, 1.2, 树皮, 21, t, .2)
    干.cut((干.Z > 0) & ~里); 干.stone(u + 2, 160, 4.2, 6, 3, 深, 24, -.02, 2, .2); 干.tube([(u - 3, 153), (u + 3, 152), (u + 7, 158), (u + 6, 167)], 2.6, 2, 树皮, 27, .10, .1); m = 干.Z > 0; 干.tint(m & (干.nz(3.2, 11, 41) > .12), -.08); 干.tint(m & (干.nz(3, 9, 42) > .16), .07)
    中 = np.interp(Y[:, 0], [122, 148, 174, 200, 232], [u + 5, u - 1, u + 1, u - 5, u - 5])[:, None]; 干.tint(m & (Y > 116), .05); 干.tint(m & (Y > 116) & (X > 中 - 3 + 2.4 * 干.nz(4, 12, 43)), .13)      # 她走过去的那一侧提亮半档
    o = 硬(干.out((.86, -.5), 6, 1., 底=.42, 沉=.10, keep=4)); 静 = [补孔(硬(一团(k).out((.10, -.99), 6, 0., 底=.40, 沉=.0, keep=4))) for k in range(6)]
    实 = o[..., 3] > 0
    for q in 静: 实 |= q[..., 3] > 0
    右 = 实 & ~np.roll(实, -2, 1) & (X > 158) & (ND.uniform_filter(实.astype(float), 7) > .34); 右 |= 实 & ~np.roll(实, 2, 0) & (X > 196) & (ND.uniform_filter(实.astype(float), 7) > .34)      # 日头在右后头：只右边沿一条亮
    for k, q in enumerate(静):
        g = 右 & (q[..., 3] > 0)
        for j in range(k + 1, 6): g &= ~(静[j][..., 3] > 0)
        q[g, :3] = np.where((笔.noise(292, 230, 12, 9, 77) > .42)[g][:, None], HX('#e9c98a')[0], HX('#b79c5c')[0])
    Image.fromarray(o).save(出 / '老树.png'); at = [树在[0] - 偏, 树在[1]]; 件 = [条('老树', at, [292, 230], ['cliff', 1])]
    for k, q in enumerate(静): x, y, w, h = 存横排(出, f'老树_{团们[k][0]}', [晃(q, k, g) for g in 格]); 件.append(条(f'老树_{团们[k][0]}', [at[0] + x, at[1] + y], [w, h], ['cliff', 1], cells=7, wind=团们[k][6]))
    return 件
# ---------------------------------------------------------------- 渠下03 的小灯龛灭掉
CS = 这.parents[4] / '云/planets'
def 灯龛(出):
    """坑.png 在这儿挖空，露出底下大图里亮着的灯龛。盖一块：四周接着坑壁的石头，中间一个黑洞，洞顶和上头的石头熏黑。水里那盏灯的几道碎光一起去掉"""
    坑图 = np.array(Image.open(CS / 'art/jing/新/渠/坑.png').convert('RGBA')); x0, y0, w, h = 208, 172, 44, 54; o = 坑图[y0:y0 + h, x0:x0 + w].copy(); 空 = o[..., 3] == 0; 旁 = 坑图[y0:y0 + h, x0 + 34:x0 + 34 + w]; Y, X = np.mgrid[0:h, 0:w]
    o[空] = 旁[空]; assert (o[..., 3] == 255).all()
    cx, 底, 半, 顶高 = 21, 41, 8.6, 15; u = np.abs(X - cx) / 半; 拱 = 底 - 顶高 * np.sqrt(np.clip(1 - u ** 2.4, 0, 1)) + 1.2 * (笔.noise(w, h, 4, 3, 8) - .5); 洞 = (u < 1) & (Y >= 拱) & (Y <= 底)
    烟宽 = np.interp(Y, [2, 10, 20, 27, 34], [1.5, 4.5, 8, 10.5, 9]); 毛 = 5 * (笔.noise(w, h, 5, 9, 9) - .5); 烟 = (np.abs(X - cx - .10 * (27 - Y)) + 毛 < 烟宽) & (Y < 33) & ~洞; 浓 = 烟 & (np.abs(X - cx) + 毛 < 烟宽 * .62) & (Y > 14)
    o = o.astype(float); o[烟, :3] *= (.74, .70, .72); o[浓, :3] *= (.74, .72, .74)
    深浅 = (Y - 拱) / np.maximum(底 - 拱, 1); c = np.where((深浅 < .58)[..., None], HX('#150707')[0], np.where((深浅 < .84)[..., None], HX('#1f0c0a')[0], HX('#2c130e')[0])).astype(float); o[洞, :3] = c[洞]
    厚 = 洞 & ~np.roll(洞, 1, 1) | 洞 & ~np.roll(洞, 2, 1); o[厚 & (Y > 30)] = [*HX('#3a1a12')[0], 255]      # 左边看得见一点洞壁的厚度
    沿 = 底 + np.interp(X, [cx - 11, cx - 7, cx - 6, cx + 1, cx + 2, cx + 6, cx + 7, cx + 10], [2, 2, 1, 1, 2, 2, 1, 1]).round(); 台 = (X > cx - 11) & (X < cx + 9) & (Y > 底) & (Y <= 沿 + 1) & (X != cx + 2)      # 磨塌了的一道台沿
    o[台, :3] = np.where((Y < 沿)[..., None], HX('#2c130e')[0], np.where((Y == 沿)[..., None], HX('#744732')[0], HX('#42201a')[0]))[台]
    o = o.round().astype(np.uint8); 留 = 空 | 洞 | 烟 | 台; o[~留] = 0; ys, xs = np.where(留); a, b, c, d = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; Image.fromarray(o[c:d, a:b]).save(出 / '灯龛_灭.png')
    水 = np.array(Image.open(CS / 'art/jing/新/渠/水_x1_1.png').convert('RGBA')); n = 水.shape[1] // 400; F_ = np.stack([水[:, i * 400:(i + 1) * 400] for i in range(n)]).astype(int); 亮 = (F_[..., 0] > 118) & (F_[..., 0] - F_[..., 2] > 34) & (F_[..., 3] > 0); 亮[..., :276] = 0; 亮[..., 330:] = 0; 静 = np.nanmedian(np.where(亮[..., None], np.nan, F_.astype(float)), 0); 缺 = np.isnan(静[..., 0]); 静[缺] = np.roll(F_[0], -58, 1)[缺]
    for i in range(n): 块 = 水[:, i * 400:(i + 1) * 400]; 块[亮[i]] = 静[亮[i]].round().astype(np.uint8)
    (出 / '换图').mkdir(exist_ok=True); Image.fromarray(水).save(出 / '换图/水_x1_1.png'); print('去掉的点', 亮.sum((1, 2)).tolist(), '没得补的', int(缺.sum()))
    return [条('灯龛_灭', [1112 + x0 + int(a), -1381 + y0 + int(c)], [int(b - a), int(d - c)], ['cliff', 1])]
if __name__ == '__main__':
    出 = Path(sys.argv[1]); 出.mkdir(parents=True, exist_ok=True); f = 出 / '件.json'; 全 = json.loads(f.read_text()) if f.exists() else {}
    for n in sys.argv[2:] or ('草垛车', '老树'): 全[n] = globals()[n](出)
    f.write_text(json.dumps(全, ensure_ascii=False, indent=1))
