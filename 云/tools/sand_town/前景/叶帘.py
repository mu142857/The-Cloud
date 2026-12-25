"""葡萄桥上四张能躲人的叶帘（2026-12-25，主对话要的，sand-police 接）。从葡萄棚的藤上垂到桥面，前后两层，她夹在中间，前一层在眼睛那儿留一条缝。
  python3 -B 叶帘.py 看 图.png [名…]   停着的样子，左前右后，4 倍
  python3 -B 叶帘.py 出               → art/sand_town/凉沟/叶帘/{名}_{前,后}_{晃,抖}.png（一格一格往下排）、同名 _傍晚.png（只有暖边和透光，叠在上面）、叶帘.json
第 2 轮：一张帘子是 5 到 6 股藤，每股自己的长短粗细（见 股表）；叶子三档大小；叠得越薄越透光（厚 = 那一格叠了几片叶子）。
缝按穿大衣的新主角开：站着眼睛在脚上 44 格，蹲着 41。她的样子在 叶帘/主角/，门/主角推算/emu.py 画的。坐标是沟坐标。"""
import json, math, sys; from pathlib import Path; import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter, label
OUT = Path(__file__).resolve().parents[3] / 'art/sand_town/凉沟/叶帘'
高葡 = lambda x: float(np.interp(x, [1300, 1560, 1830, 2100, 2380], [800, 826, 836, 826, 800])); 棚 = lambda x: float(np.interp(x, [1290, 1560, 1830, 2100, 2390], [716, 738, 750, 740, 716]))      # 照 凉沟/沟口.py
W = 128; 沉下 = 26; 晃格, 晃毫秒 = 7, 170; 抖格, 抖毫秒 = 18, 80
绿 = [(19, 26, 16), (28, 38, 20), (40, 53, 25), (55, 71, 32), (76, 96, 42), (106, 125, 56), (142, 156, 76)]; 枯 = [(30, 21, 15), (46, 32, 20), (66, 46, 26), (90, 65, 34), (118, 88, 45), (148, 116, 62), (176, 146, 86)]; 棚绿 = [(44, 58, 28), (52, 69, 33), (58, 78, 38), (74, 97, 50), (94, 118, 68), (112, 136, 84), (130, 152, 96)]
暗绿 = [(14, 19, 13), (19, 26, 16), (25, 34, 19), (33, 44, 24), (44, 57, 30), (62, 77, 40), (92, 106, 56)]; 暗枯 = [(20, 15, 13), (28, 21, 16), (39, 29, 19), (53, 40, 25), (72, 55, 33), (96, 75, 45), (126, 102, 64)]
藤色 = [(24, 18, 14), (40, 29, 19), (60, 44, 27)]; 果 = [(30, 27, 14), (56, 53, 22), (86, 83, 31), (120, 115, 46), (166, 156, 78)]; 色板 = [绿, 枯, 棚绿, 暗绿, 暗枯]
表 = dict(密=(1426, 11), 缺=(1680, 23), 葡萄=(1960, 37), 半枯=(2214, 53)); 眼高 = 43.5
#  每股：上头 x、下头 x、梢离桥面几格（正 = 停在桥上头，负 = 从桥边漏下去，'左' '右' = 拖到桥面上往那边弯）、半宽、离眼睛多近（大的压着小的）、从多高起才长叶子、枯的几成
股表 = dict(密=((-30, -22, 9, 9, 1, 0, 0), (-17, -13, '左', 9.5, 3, 0, 0), (-4, -3, 5, 10, 2, 0, 0), (9, 7, -13, 9.5, 4, 0, 0), (21, 15, 8, 9, 2, 0, 0), (33, 26, 34, 6.5, 0, 0, 0)),
          缺=((-23, -29, 11, 7.5, 1, 0, 0), (-12, -17, -15, 8.5, 3, 0, 0), (-1, -4, '左', 10, 2, 0, 0), (9, 9, 5, 9.5, 4, 0, 0), (24, 22, '右', 9, 1, .60, 0), (31, 35, 15, 6.5, 0, .70, 0)),
          葡萄=((-9, -41, 14, 8, 2, 0, 0), (0, -28, -12, 8.5, 3, 0, 0), (8, -14, 6, 10, 1, 0, 0), (16, 0, '左', 10, 4, 0, 0), (24, 13, 7, 9, 2, 0, 0), (33, 24, 40, 5.5, 0, 0, 0)),
          半枯=((-22, -24, 12, 5, 0, .42, .7), (-10, -12, '左', 7, 3, .16, .45), (1, 0, 6, 8, 2, .10, .5), (11, 12, -10, 7, 4, .20, .35), (24, 25, 30, 4, 0, .50, .8)))
#  搭进眼睛缝里的几片：柄离眼睛多远（横、竖）、多大、朝哪。左上或者右上那片压住帽檐一角，旁边一片横着伸进来，别的小一点
搭 = dict(密=((-10, -10.5, 6.2, -.35), (17, -1, 6., 1.25), (-13, 7.5, 4.6, -2.1), (5, -11, 3.6, .1)),
         缺=((10, -11, 6.4, .30), (-17.5, 1.5, 6., -1.40), (8, 9.5, 4.6, 2.75), (-3, -11.5, 4., -.1)),
         葡萄=((-8, -11.5, 6.2, -.10), (-16.5, 0, 5.4, -1.2), (13, -8, 5., .75), (12, 8.5, 4.4, 2.2)),
         半枯=((8.5, -11, 6., .15), (-11, -10, 5.2, -.35), (17, 3, 5.8, 1.6), (-7, 9.5, 4., -2.8)))
def 她():
    """新主角站着、蹲着、朝左、朝右叠在一起：(整个身子, 帽子和白手套)，画布 150×184，脚底 (92, 100)"""
    全 = np.zeros((150, 184), bool); 紧 = 全.copy()
    for p in (OUT / '主角').glob('her_*.png'): a = np.array(Image.open(p)).astype(int); m = a[..., 3] > 0; 全 |= m; 紧 |= m & ((np.arange(150)[:, None] < 100 - 48) | (a[..., :3].min(2) > 118) & (np.arange(150)[:, None] > 60) & (np.arange(150)[:, None] < 88))
    return 全, 紧
def 叶形(R, 角, 卷=0.):
    """一片葡萄叶：五个尖，柄那头凹进去，尖朝 角（0 = 朝下）。返回 (遮罩, 亮的那半, 主脉, 边上)。"""
    n = int(R * 1.9) + 3; Y, X = np.mgrid[-n:n + 1, -n:n + 1].astype(float); c, s = math.cos(角), math.sin(角); u, v = X * c + Y * s, -X * s + Y * c; v = v - R * .55; u = u / (1 - 卷 * .55); a = np.arctan2(u, v + 1e-6); r = np.hypot(u, v)
    尖 = R * (.50 + .52 * np.abs(np.cos(a * 2.5)) ** .85 + .16 * np.cos(a)); 尖 = 尖 * np.where(np.abs(a) > 2.75, .45, np.where(np.abs(a) > 1.7, .74, 1.)); m = r < 尖; return m, u, v, n
def 算(q, t, 类, 脚):
    """藤上一点往旁边挪几像素。q = (相位, 软硬, 下头在哪)，u 从 0（棚上）到 1（桥面）。下头总比上头晚半拍。"""
    相, 软, x0 = q
    if 类 == '晃': return lambda u: 软 * 2.3 * u ** 1.25 * math.sin(2 * math.pi * t / 晃格 - 1.6 * u - 相 * .5)
    s = t * 抖毫秒 / 1000.; 收 = np.clip((抖格 - 1 - t) / 5., 0, 1); 静 = 算(q, 0, '晃', 脚)
    开 = 8.5 * math.exp(-((s - .16) / .13) ** 2) * (1 if x0 >= 0 else -1) * math.exp(-(x0 / 30.) ** 2)                 # 她挤进来：当中往两边拨开，又合上
    f = lambda u: 开 * math.exp(-((u - .62) / .34) ** 2) + 软 * 8.6 * u ** 1.4 * math.exp(-max(0, s - .10 - .17 * u) / .42) * math.sin(2 * math.pi * 2.05 * max(0, s - .10 - .17 * u) + 相 * .45)
    return lambda u: f(u) * 收 + 静(u) * (1 - 收)
class 股:
    """一股藤。s = 顺着藤走了多长；到了桥面，拖着的那种横过来躺着，漏下去的接着往下。"""
    def __init__(o, k, q, 脚, g):
        o.k, (o.上, o.下, 梢, o.半, o.近, o.起, o.死), o.脚 = k, q, 脚; o.拖 = {'左': -1, '右': 1}.get(梢, 0); o.长 = 脚 - 1 + g.uniform(9, 13) if o.拖 else 脚 - 梢; o.弯, o.ph = g.uniform(1.2, 2.6), g.uniform(0, 6); o.q = (g.uniform(-1, 1), g.uniform(.8, 1.2) * (.8 if o.半 > 9 else 1.1), o.下)
    def 静(o, s):
        y = min(s, o.脚 - 2) if o.拖 else s; u = max(0, y / o.脚); x = o.上 + (o.下 - o.上) * u ** 1.25 + o.弯 * math.sin(y / 13 + o.ph) * min(1, u * 4); 过 = max(0, s - o.脚 + 5) if o.拖 else 0
        return x + o.拖 * 过 * .9, y + (min(1.5, 过 * .3) if o.拖 else 0)
    def 动(o, s, t, 类):
        x, y = o.静(s); u = max(0, min(1.12, y / o.脚)); 轻 = np.clip((o.长 - s) / 26, .12, 1) if o.拖 else 1; D = 算(o.q, t, 类, o.脚); return x + D(u) * 轻, y, (D(min(1, u + .06)) - D(max(0, u - .06))) / (.12 * o.脚) * 轻
def 长叶(名, 层):
    """每片叶子长在哪股的多长处、往旁边伸多少、多大、朝哪。只算一遍，动的时候不变。"""
    X0, sd = 表[名]; 脚 = 高葡(X0) - 棚(X0) + 9; g = np.random.default_rng(sd + (0 if 层 == '前' else 500)); 股们 = [股(k, q, 脚, np.random.default_rng(sd * 10 + k)) for k, q in enumerate(股表[名])]; 叶 = []; 眼 = 脚 - 眼高
    def 碰(x, y, R, 角, 卷):
        m, _, _, r = 叶形(R, 角, 卷); py, px = np.nonzero(m); return 层 == '前' and bool((((px - r + x) / 11.5) ** 2 + ((py - r + y - 眼) / 5.4) ** 2 < 1).any())
    for o in 股们:
        s = o.长; 边 = 1 if g.uniform() < .5 else -1; 数 = 0; 细 = 1 if 层 == '前' else .82
        while s > -3:
            x0, y0 = o.静(s); u = y0 / o.脚; 梢 = np.clip((o.长 - s) / 24, 0, 1); 肥 = o.半 * .84 * 细 * (.34 + .66 * 梢 ** .8) * (.86 + .22 * math.sin(s / 9 + o.k * 2)) * (1.12 if u < .2 else 1); 稀 = 名 == '半枯'; 秃 = u < o.起 - .06 * math.sin(s) and u > .07
            if not 秃 or g.uniform() < .10:
                for 档, 机 in ((0, .62), (1, .66 if not 稀 else .42), (2, .30 if not 稀 else .12)):
                    if g.uniform() > 机 * (1 if 层 == '前' else .8): continue
                    if 秃 and 档: continue
                    R = (g.uniform(2.8, 3.7), g.uniform(4.6, 5.8), g.uniform(7.0, 8.6))[档] * (.62 + .38 * 梢) * (1 if u < .985 or 档 == 0 else .7); 边 = -边 if g.uniform() < .8 else 边; dx = 边 * 肥 * ((.1, .62), (.35, .95), (.25, .80))[档][0 if g.uniform() < .35 else 1] * g.uniform(.75, 1.1); 角 = -边 * g.uniform(.10, .75) * (.5 + .5 * 梢); 死 = g.uniform() < o.死 * (1.25 - .5 * u); 卷 = g.uniform(.2, .6) if 死 else g.uniform(0, .18)
                    if o.拖 and s > 脚 - 4: 角 = -o.拖 * g.uniform(.8, 1.5); dx *= .3; R = min(R, 3.8)
                    for 缩 in (1, .72, .5):
                        if R * 缩 >= 2 and not 碰(x0 + dx, y0, R * 缩, 角, 卷): 叶.append(dict(股=o, s=s, dx=dx, R=R * 缩, 角=角, 卷=卷, 死=死, 档=档, 级=g.uniform(-.5, .5), z=(o.近, 档, -y0))); break
            s -= g.uniform(3.2, 4.8); 数 += 1
        if o.起 == 0 or 层 == '前':                                 # 边上零零散散几片单的，看得见天
            for k in range(3 if o.近 < 2 else 1): s = g.uniform(.12, .85) * o.长; b = 1 if o.上 > 0 else -1; 叶.append(dict(股=o, s=s, dx=b * (o.半 + g.uniform(.5, 3)), R=g.uniform(2.8, 4.4), 角=-b * g.uniform(.4, 1.), 卷=.1, 死=g.uniform() < o.死, 档=0, 级=.5, z=(-1, 0, -s))) if s / o.脚 > o.起 and not 碰(o.静(s)[0] + b * o.半, s, 4.5, 0, 0) else None
    if 层 == '前':                                             # 照她的样子查一遍：帽子和白手套一格不许漏，大衣漏出来的也补（半枯的那张只补帽子手套）
        全, 紧 = 她(); H = int(脚) + 40; 盖 = np.zeros((H, W), bool); 上 = 10; 移 = lambda m: np.pad(m, ((40, 40), (0, 0)))[int(100 + 40 - 脚 - 上):][:H, 92 - W // 2:92 + W // 2]
        全, 紧 = 移(全), 移(紧); Y, X = np.mgrid[0:H, 0:W].astype(float); Y -= 上; X -= W / 2; 要 = 紧 | (全 & (Y < 脚 - 1) if 名 != '半枯' else 全 & (np.abs(X) < 9) & (Y < 脚 - 20)); 宽 = 要.copy()
        for d in (1, 2): 宽[:, d:] |= 要[:, :-d]; 宽[:, :-d] |= 要[:, d:]
        宽[1:] |= 宽[:-1]; 缝 = (X / 11.5) ** 2 + ((Y - 眼) / 5.4) ** 2 < 1.05; 宽 &= ~缝
        def 印(x, y, R, 角, 卷): m, _, _, r = 叶形(R, 角, 卷); py, px = np.nonzero(m); py, px = py + int(round(y)) + 上 - r, px + int(round(W / 2 + x)) - r; k = (py >= 0) & (py < H) & (px >= 0) & (px < W); return py[k], px[k]
        for q in 叶: x, y = q['股'].静(q['s']); 盖[印(x + q['dx'], y, q['R'], q['角'], q['卷'])] = True
        for i in range(90):
            块, n = label(宽 & ~盖)
            if not n: break
            c = 1 + np.bincount(块.ravel())[1:].argmax(); py, px = np.nonzero(块 == c); j = len(py) // 2; x, y = px[j] - W / 2, py[j] - 上; o = min((o for o in 股们 if o.长 > y), key=lambda o: abs(o.静(y)[0] - x), default=股们[2])
            for R in (5.4, 4.4, 3.4, 2.5, 1.8):
                角 = .7 * math.sin(i * 2.4); p = 印(x, y - R * .5, R, 角, 0)
                if not 缝[p].any(): break
            else: 盖[py, px] = True; continue
            盖[p] = True; 盖[py[j], px[j]] = True; s = y - R * .5; 叶.append(dict(股=o, s=s, dx=x - o.静(s)[0], R=R, 角=角, 卷=0, 死=名 == '半枯' and i % 3 == 0, 档=0, 级=-1.2, z=(-2, 0, i)))
    if 层 == '前':                                             # 搭进缝里的，挂在离它最近的那股藤上，跟着一起晃
        for i, (dx, dy, R, 角) in enumerate(搭[名]):
            s = 眼 + dy; o = min((o for o in 股们 if o.长 > s), key=lambda o: abs(o.静(s)[0] - dx)); 叶.append(dict(股=o, s=s, dx=dx - o.静(s)[0], R=R, 角=角, 卷=.05, 死=名 == '半枯' and i == 1, 档=1, 级=.25 - .3 * (i % 2), z=(8, 0, i), 搭=1))
    if 层 == '前':                                             # 顶上搭过去的几片，颜色跟棚子一样：帘子是从那儿长下来的
        for i, o in enumerate(股们):
            for d in ((-5, 4) if o.半 > 7 else (0,)): 叶.append(dict(股=o, s=3 + 4 * math.sin(i * 2 + d), dx=d + math.sin(i * 5), R=6.4 + 1.2 * math.sin(i * 3 + d), 角=.4 * math.sin(i + d), 卷=0, 死=0, 档=2, 级=.3, z=(9, 0, i), 棚=1))
    return 股们, 叶, 脚
存 = {}; 末 = [None]                                      # 末：刚画的这一格，傍晚那一层
def 帘(名, 层, 类='晃', t=0):
    if (名, 层) not in 存: 存[名, 层] = 长叶(名, 层)
    股们, 叶, 脚 = 存[名, 层]; X0, sd = 表[名]; 顶y = 棚(X0) - 9; 上 = 10; H = int(round(脚)) + 上 + 沉下; cx = W / 2; 眼 = 脚 - 眼高; 朝 = 1 if X0 < 1830 else -1; 前 = 层 == '前'; L = np.zeros((H, W)); P = np.zeros((H, W), int); T = np.zeros((H, W)); 实 = np.zeros((H, W, 3), int); A = np.zeros((H, W), int)      # A：0 空 1 叶 2 直接上色
    def 位(m, yy, xx): j, i = np.nonzero(m); a, b = j + yy, i + xx; k = (a >= 0) & (a < H) & (b >= 0) & (b < W); return (j[k], i[k]), (a[k], b[k])
    def 点(m, c, yy, xx): _, w = 位(m, yy, xx); 实[w] = c; A[w] = 2; T[w] += 1
    for o in 股们:                                              # 藤先画，叶子盖在上头；秃的那一截就露着
        for r in np.arange(0, o.长, .5):
            x, y, _ = o.动(r, t, 类); j, i = int(round(y)) + 上, int(round(cx + x))
            if 0 <= j < H and 0 <= i < W: A[j, i] = 2; 实[j, i] = 藤色[(1 if 前 else 0) + (前 and (int(r) // 7 + o.k) % 5 == 0)]; (o.半 > 8 and i + 1 < W) and (A.__setitem__((j, i + 1), 2), 实.__setitem__((j, i + 1), 藤色[0]))
    上一股 = None; 旧 = None; 搭着 = np.zeros((H, W), bool)
    for q in sorted(叶, key=lambda q: q['z']):
        if q['z'][0] != 上一股: 上一股 = q['z'][0]; 旧 = A == 1; 影过 = np.zeros((H, W), bool)      # 新的一股开始：它压着的那股，挨着的两格沉下去，股和股就分开了
        o = q['股']; x, y, 斜 = o.动(q['s'], t, 类); 角 = round((q['角'] - (0 if 'z' in q and q['z'][0] == 9 else 斜 * 1.8)) / .12) * .12; m, U, V, r = 叶形(q['R'], 角, q['卷']); xx, yy = int(round(cx + x + q['dx'])) - r, int(round(y)) + 上 - r
        影 = np.zeros(m.shape, bool); 影[1:] |= m[:-1]; 影[:, 1:] |= m[:, :-1] if 朝 < 0 else False; 影[:, :-1] |= m[:, 1:] if 朝 > 0 else False; _, w = 位(影 & ~m, yy, xx); k = A[w] == 1; L[w[0][k], w[1][k]] -= .7
        if q['z'][0] > 0:
            for dy, dx in ((0, 2), (0, -2), (1, 1), (1, -1), (2, 0), (0, 3), (0, -3)):
                _, w = 位(m, yy + dy, xx + dx); k = 旧[w] & ~影过[w]; w = (w[0][k], w[1][k]); L[w] -= 1.9; 影过[w] = True
        a, w = 位(m, yy, xx); 级 = 1.7 + .7 * q['级'] + .22 * max(q['z'][0], 0) * (q['z'][0] < 9) + .3 * q['档'] + np.where(U * 朝 > .3 + .1 * V, .75, 0) - np.where((np.abs(U) < .5) & (np.abs(V) < q['R'] * .55), .9 if q['R'] > 4 else 0, 0) - np.where((np.abs(np.abs(U) - .55 * (q['R'] * .5 - V)) < .45) & (V < q['R'] * .4), .45 if q['R'] > 6 else 0, 0)
        L[w] = 级[a]; P[w] = 2 if 'z' in q and q.get('棚') else (1 if q['死'] else 0) + (0 if 前 else 3); A[w] = 1; T[w] += 1; 搭着[w] |= '搭' in q
    if 名 == '葡萄':
        for (k, s, dx, 大) in (((0, 46, -2, 1.25), (1, 66, -4, 1.0), (2, 22, 3, .9), (4, 40, 6, .75)) if 前 else ((3, 26, 2, .9),)):
            o = 股们[k]; x0, y0, _ = o.动(s, t, 类); 主 = 果 if 前 else [果[0], 果[0], 果[1], 果[1], 果[2]]; 排 = [2, 3, 4, 3, 2, 1] if 大 > 1.1 else [2, 3, 3, 2, 1] if 大 > .95 else [2, 3, 2, 1]
            for j in range(-4, 1): 点(np.ones((1, 1), bool), 藤色[0], int(y0) + j + 上, int(round(cx + x0 + dx)))
            for i, m_ in reversed(list(enumerate(排))):           # 从底下往上摆，上一排压着下一排；一颗一颗分得清
                for b in range(m_):
                    dyy = i * 4; x1 = o.动(min(s + dyy, o.长), t, 类)[0]; xx = cx + (x0 + x1) / 2 + dx + (b - (m_ - 1) / 2) * 5 + (i % 3 - 1) * .5; Y, X = np.mgrid[-3:4, -3:4]; d = np.hypot(X, Y); w = (int(round(y0 + dyy + (b * 7 + i * 3) % 3 * .5)) + 上 - 3, int(round(xx)) - 3); c = 1 + ((b * 5 + i * 3) % 4 > 0) - (b == (0 if 朝 > 0 else m_ - 1) and m_ > 2)
                    点(d < 3.1, 主[0], *w); 点(d < 2.4, 主[max(1, c)], *w); 点((d < 2.4) & (X * 朝 - Y > 1.2), 主[min(3, c + 1)], *w); c >= 2 and 点((X == 朝) & (Y == -1), 主[4], *w)
    厚 = gaussian_filter(T, 2.2); 透 = np.interp(厚, [.5, 1.0, 1.6, 2.4, 3.6, 5.], [2.1, 1.7, .9, .1, -.5, -.9]) * (1 if 前 else .7); 级 = np.clip(np.floor(L + np.where(P == 2, 透 * .3 - .1, 透) + .5), 0, 6).astype(int); a = np.zeros((H, W, 4), np.uint8); 叶色 = np.array(色板)[P, 级]; a[..., :3] = np.where((A == 1)[..., None], 叶色, 实); a[..., 3] = np.where(A > 0, 255, 0)
    if 前:                                                     # 眼睛那条缝，晃到哪一格都露着；边上参差，不是一刀切
        yy_, xx_ = np.mgrid[0:H, 0:W].astype(float); 洞 = lambda rx, ry: ((xx_ - cx) / (rx + 1.5 * np.sin(yy_ * 1.7 + sd) + 1.1 * np.sin(yy_ * .8))) ** 2 + ((yy_ - 上 - 眼) / (ry + 1.0 * np.sin(xx_ * .9 + sd) + .5 * np.sin(xx_ * 2.3))) ** 2 < 1; a[洞(10.8, 4.3) & ~搭着 | (np.abs(xx_ - cx) < 8.7 - .5 * (yy_ - 上 - 眼) * np.sin(sd)) & (np.abs(yy_ - 上 - 眼 + .3) < 2.6 + .5 * np.sin(xx_ * 1.3 + sd)) & (洞(10.8, 4.3) | ~搭着)] = 0
    if 前 and (类 == '晃' or t > 5):                             # 晃起来露出来的一两格针眼，补成最深的叶影（她刚钻进来那几格不补）
        全, 紧 = 她(); 移 = lambda m: np.pad(m, ((40, 40), (0, 0)))[int(140 - 脚 - 上):][:H, 92 - W // 2:92 + W // 2]; 全, 紧 = 移(全), 移(紧); 紧 = 紧 | np.roll(紧, 1, 1) | np.roll(紧, -1, 1) | np.roll(紧, 1, 0) | np.roll(紧, -1, 0); 孔 = (紧 | (全 & (yy_ < 脚 + 上 - 5) if 名 != '半枯' else 紧)) & (a[..., 3] == 0) & ~(((xx_ - cx) / 12.5) ** 2 + ((yy_ - 上 - 眼) / 6.) ** 2 < 1); a[孔] = (*(枯 if 名 == '半枯' else 绿)[0], 255)
    叶在 = (A == 1) & (a[..., 3] > 0)
    块, n_ = label(a[..., 3] > 0, np.ones((3, 3))); a[np.isin(块, np.flatnonzero(np.bincount(块.ravel()) < 9))] = 0      # 落单的几格不要
    if 类 == '抖' and 前:                                       # 抖下来三片叶子，打着转落到桥面
        g3 = np.random.default_rng(sd + 7)
        for i in range(3):
            s = t * 抖毫秒 / 1000. - .22 - .14 * i; y = 脚 * g3.uniform(.35, .6); x = g3.uniform(-22, 22); R = g3.uniform(2.6, 3.4); y = y + 74 * max(0, s) ** 1.15
            if s <= 0 or y > 脚 - 1: continue
            m, U, V, r = 叶形(R, 1.3 * math.sin(s * 7 + i), .3 + .3 * math.sin(s * 9)); _, w = 位(m, int(y) + 上 - r, int(round(cx + x + 5 * math.sin(s * 5 + i * 2))) - r); a[w] = (*(枯 if 名 == '半枯' or i == 1 else 绿)[4], 255)
    # 傍晚叠上去的一层：太阳低，从叶子后头照过来。叠得薄的透出橙来，朝太阳的边上一线亮；厚的地方一格不加
    团 = gaussian_filter((a[..., 3] > 0).astype(float), 2.4); 空 = (a[..., 3] == 0) & (团 < .55); 朝日 = np.roll(空, -朝, 1) | np.roll(空, 1, 0); 朝日[:, 0] = 朝日[:, -1] = False; 朝日[0] = False; 夜 = np.zeros_like(a)
    片, n_ = label(叶在 & (级 >= 4) & (团 < .93)); 夜[np.isin(片, 1 + np.flatnonzero(np.bincount(片.ravel())[1:] >= 7))] = (206, 122, 58, 60 if 前 else 40)
    边 = 叶在 & 朝日 & (团 < .72) & ~((np.abs(np.arange(W)[None] - cx) < 16) & (np.abs(np.arange(H)[:, None] - 上 - 眼) < 10)); 片, n_ = label(边, np.ones((3, 3))); 夜[np.isin(片, 1 + np.flatnonzero(np.bincount(片.ravel())[1:] >= 5))] = (232, 160, 94, 120 if 前 else 80); 末[0] = 夜      # 只描最外一圈、连成段的；里头的针眼不描，不然碎成一粒粒
    return a, (X0 - W // 2, int(round(顶y)) - 上)
if __name__ == '__main__':
    if sys.argv[1] == '看':
        名们 = sys.argv[3:] or list(表); o = Image.new('RGB', (len(名们) * (2 * W * 4 + 16), 130 * 4), (232, 214, 170))
        for i, n in enumerate(名们):
            for j, c in enumerate('前后'): q = Image.fromarray(帘(n, c)[0]); q = q.resize((q.width * 4, q.height * 4), 0); o.paste(q, (i * (2 * W * 4 + 16) + j * W * 4, 0), q)
        o.save(sys.argv[2])
    else:
        OUT.mkdir(exist_ok=True); J = dict(_说明='葡萄桥四张叶帘。at 是沟坐标左上角；一格一格往下排；晃 循环放，抖 放一遍，最后一格就是 晃 的第 0 格。后 在人后面，前 在人前面。带 _傍晚 的叠在同名那张上面，一样大一样的格子，露几成 = 天黑了几成', 晃=dict(cells=晃格, ms=晃毫秒), 抖=dict(cells=抖格, ms=抖毫秒), 帘=[])
        for n in 表:
            for c in '后前':
                for k, m in (('晃', 晃格), ('抖', 抖格)): F = [(*帘(n, c, k, t), 末[0]) for t in range(m)]; Image.fromarray(np.vstack([q[2] for q in F])).save(OUT / f'{n}_{c}_{k}_傍晚.png'); Image.fromarray(np.vstack([q[0] for q in F])).save(OUT / f'{n}_{c}_{k}.png')
            f, at, _ = F[0]; J['帘'].append(dict(名=n, x=表[n][0], at=list(at), size=[W, f.shape[0]], 眼睛=[表[n][0], round(高葡(表[n][0]) - 眼高)]))
        (OUT / '叶帘.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); print(json.dumps(J['帘'], ensure_ascii=False))
