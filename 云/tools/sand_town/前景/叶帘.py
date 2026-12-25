"""葡萄桥上四张能躲人的叶帘（2026-12-25，主对话要的，sand-police 接）。从葡萄棚的藤上垂到桥面，前后两层，她夹在中间，前一层在眼睛那儿留一条缝。
  python3 -B 叶帘.py 看 图.png      四张停着的样子，左前右后，4 倍
  python3 -B 叶帘.py 出             → art/sand_town/凉沟/叶帘/{名}_{前,后}_{晃,抖}.png（一格一格往下排）、叶帘.json
每片叶子都是单独一片，挂在自己那根藤上：藤怎么弯，叶子就跟着挪、跟着转，所以动起来不是整张图在挪。坐标是沟坐标。"""
import json, math, sys; from pathlib import Path; import numpy as np; from PIL import Image
OUT = Path(__file__).resolve().parents[3] / 'art/sand_town/凉沟/叶帘'
高葡 = lambda x: float(np.interp(x, [1300, 1560, 1830, 2100, 2380], [800, 826, 836, 826, 800])); 棚 = lambda x: float(np.interp(x, [1290, 1560, 1830, 2100, 2390], [716, 738, 750, 740, 716]))      # 照 凉沟/沟口.py
W = 100; 晃格, 晃毫秒 = 7, 170; 抖格, 抖毫秒 = 18, 80
绿前 = [(20, 26, 16), (33, 44, 21), (45, 60, 27), (59, 78, 36), (76, 98, 47)]; 绿后 = [(14, 19, 14), (20, 28, 17), (27, 38, 21), (35, 49, 26), (43, 60, 32)]
枯前 = [(36, 25, 17), (54, 38, 22), (76, 54, 29), (100, 73, 37), (124, 94, 48)]; 枯后 = [(22, 17, 15), (32, 25, 18), (44, 34, 22), (56, 43, 26), (68, 52, 31)]
藤色 = [(24, 18, 14), (40, 29, 19), (60, 44, 27)]; 果 = [(26, 24, 16), (44, 42, 20), (72, 70, 28), (108, 104, 42), (156, 148, 70)]
#        名: (x, 种子, 样子)
表 = dict(密=(1460, 11), 缺=(1680, 23), 葡萄=(1960, 37), 半枯=(2200, 53))
def 叶形(R, 角, 卷=0.):
    """一片葡萄叶：五个尖，柄那头凹进去，尖朝 角（0 = 朝下）。返回 (遮罩, 亮的那半, 主脉, 边上)。"""
    n = int(R * 1.5) + 2; Y, X = np.mgrid[-n:n + 1, -n:n + 1].astype(float); c, s = math.cos(角), math.sin(角); u, v = X * c + Y * s, -X * s + Y * c; v = v - R * .55; u = u / (1 - 卷 * .55); a = np.arctan2(u, v + 1e-6); r = np.hypot(u, v)
    尖 = R * (.50 + .52 * np.abs(np.cos(a * 2.5)) ** .85 + .16 * np.cos(a)); 尖 = 尖 * np.where(np.abs(a) > 2.75, .45, np.where(np.abs(a) > 1.7, .74, 1.)); m = r < 尖; return m, u, v, n
def 算(q, t, 类, 高, 脚, 群):
    """藤上一点往旁边挪几像素。q = (第几根的相位, 软硬)，u 从 0（棚上）到 1（桥面）。下头总比上头晚半拍。"""
    相, 软, x0 = q
    if 类 == '晃': return lambda u: 软 * 2.3 * u ** 1.25 * math.sin(2 * math.pi * t / 晃格 - 1.6 * u - 相 * .5)
    s = t * 抖毫秒 / 1000.; 收 = np.clip((抖格 - 1 - t) / 5., 0, 1); 静 = 算(q, 0, '晃', 高, 脚, 群)
    开 = 7.5 * math.exp(-((s - .16) / .13) ** 2) * (1 if x0 >= 0 else -1) * math.exp(-(x0 / 26.) ** 2)                 # 她挤进来：当中往两边拨开，又合上
    f = lambda u: 开 * math.exp(-((u - .66) / .30) ** 2) + 软 * 6.4 * u ** 1.4 * math.exp(-max(0, s - .10 - .17 * u) / .42) * math.sin(2 * math.pi * 2.05 * max(0, s - .10 - .17 * u) + 相 * .45) * (群 if 群 else 1)
    return lambda u: f(u) * 收 + 静(u) * (1 - 收)
def 帘(名, 层, 类='晃', t=0):
    X0, sd = 表[名]; g = np.random.default_rng(sd + (0 if 层 == '前' else 500)); 顶y = 棚(X0) - 9; 底y = 高葡(X0) + 1; 上 = 6; H = int(round(底y - 顶y)) + 上 + 5; 脚 = 底y - 1 - 顶y; 眼 = 脚 - 22; a = np.zeros((H, W, 4), np.uint8); cx = W / 2; 朝 = 1 if X0 < 1830 else -1
    绿, 枯 = (绿前, 枯前) if 层 == '前' else (绿后, 枯后); 件 = []; n = 7 if 层 == '前' else 6; 里外 = dict(密=[1, 3, 0, 2, 0, 3, 1], 缺=[2, 0, 3, 1, 2, 0, 1], 葡萄=[0, 2, 1, 3, 0, 2, 1], 半枯=[2, 0, 1, 3, 0, 1, 2])[名]      # 每根藤离眼睛多近：近的亮、压在远的上头
    def 点(m, c, y, x):
        for yy, xx in zip(*np.nonzero(m)):
            j, i = y + yy, x + xx
            if 0 <= j < H and 0 <= i < W: a[j, i] = (*c, 255)
    长们 = [.86, 1.02, .97, 1.03, .99, 1.02, .90] if 层 == '前' else [.80, .98, 1.0, .96, 1.0, .84]
    for k in range(n):
        f = (k + .5) / n * 2 - 1; f += g.uniform(-.06, .06); xt, xb = 20 * f, (29 if 层 == '前' else 26) * f; 长 = 脚 * 长们[k] * g.uniform(.98, 1.01); 近 = 里外[k]
        if 名 == '半枯' and k in (1, n - 2): 长 = 脚 * .58
        q = (g.uniform(-1, 1), g.uniform(.8, 1.2), xb); D = 算(q, t, 类, H, 脚, 1); 弯 = g.uniform(1., 2.2) * (1 if g.uniform() < .5 else -1); ph = g.uniform(0, 6)
        路 = lambda y, xt=xt, xb=xb, D=D, 弯=弯, ph=ph: cx + xt + (xb - xt) * max(0, y / 脚) ** 1.5 + 弯 * math.sin(y / 12 + ph) + D(max(0, y / 脚))
        件.append((近 * 10 - 1, '藤', 路, 长, k)); y = 长 - 2; 边 = 1 if g.uniform() < .5 else -1; 序 = 0; 静路 = lambda y, xt=xt, xb=xb, 弯=弯, ph=ph: xt + (xb - xt) * max(0, y / 脚) ** 1.5 + 弯 * math.sin(y / 12 + ph)
        while y > -7:                                                # 从梢往上排：上头的叶子压着下头的
            u = max(0, y / 脚); 梢 = np.clip((长 - y) / 26, 0, 1); R = (3.6 + 3.9 * 梢 ** .7) * g.uniform(.88, 1.12); dx = 边 * g.uniform(1.6, 3.8) * (.4 + .6 * 梢); 角 = -边 * g.uniform(.12, .62) * (.4 + .6 * 梢); 死 = 0; 秃 = 0; h = int(g.integers(0, 9)); 卷 = 0.
            if 名 == '半枯':
                死 = g.uniform() < .22 + .55 * (u < .50); 秃 = u < .46 and u > .06 and g.uniform() < .55; 卷 = g.uniform(.2, .6) if 死 else 0
            X_, Y_ = 静路(y) + dx, y; m_, _, _, r_ = 叶形(R, 角, 卷); py, px = np.nonzero(m_); px = px - r_ + X_; py = py - r_ + Y_
            if 层 == '前' and (((px - .5) / 11.5) ** 2 + ((py - 眼) / (3.6 + .9 * math.sin(sd))) ** 2 < 1).any(): 秃 = 1                       # 眼睛那条缝：碰着它的叶子都不长
            if 名 == '缺' and (((px - 7) / 13) ** 2 + ((py - 33 + .3 * (px - 7)) / (12. if 层 == '前' else 10.)) ** 2 < 1).any(): 秃 = 1      # 缺的一块：她头顶上头，前后都空，看得见天
            if not 秃: 件.append((近 * 10 + 序 * .01, '叶', 路, y, dx, R, 角, 死, 卷, h, D, u, 近))
            序 += 1; y -= R * g.uniform(.98, 1.26); 边 = -边 if g.uniform() < .85 else 边
    if 名 == '葡萄':
        for (x, y, s, z) in (((-13, 26, 1.0, 9), (14, 37, 1.25, 9), (-21, 58, .75, 9)) if 层 == '前' else ((3, 26, .9, .4),)): 件.append((99, '果', x, y, s, D))
    for q in sorted(件, key=lambda q: q[0]):
        if q[1] == '藤':
            _, _, 路, 长, k = q
            for j in range(1, int(长) + 1):
                x = int(round(路(max(j, 0)))); 
                if 0 <= x < W and 0 <= j + 上 < H and not (名 == '缺' and 20 < j < 47 and abs(x - cx - 7) < 13 and k % 3) and not (层 == '前' and abs(j - 眼) < 5 and abs(x - cx) < 10 and k != 6): a[j + 上, x] = (*藤色[(1 if 层 == '前' else 0) + (1 if 层 == '前' and (j // 7 + k) % 5 == 0 else 0)], 255)
        elif q[1] == '叶':
            _, _, 路, y, dx, R, 角, 死, 卷, h, D, u, 近 = q; 斜 = (D(min(1, u + .06)) - D(max(0, u - .06))) / (.12 * 脚); 转 = round((角 - 斜 * 1.8) / .12) * .12; m, U, V, r = 叶形(R, 转, 卷); x = int(round(路(y) + dx)) - r; yy = int(round(y)) + 上 - r
            色 = 枯 if 死 else 绿; 级 = (0, 1, 2, 2)[近] + (h == 0) if 层 == '前' else (0, 1, 1, 1)[近]; 近顶 = 1 if u < .07 and 层 == '前' and 级 < 3 else 0
            影 = np.zeros(m.shape, bool); 影[2:] = m[:-2]; 影 |= np.roll(m, 1, 0) & ~m; 点(影 & ~m, 绿[0] if not 死 else 枯[0], yy, x)
            亮半 = U * 朝 > .3 + .1 * V; 点(m, 色[级 + 近顶], yy, x); 点(m & 亮半, 色[min(4, 级 + 1)], yy, x)
            if R > 5.6 and 层 == '前' and 近 >= 1: 点(m & (np.abs(U) < .5) & (V > -R * .5) & (V < R * .5), 色[max(0, 级 - 1)], yy, x)
        else:
            _, _, x, y, s, D = q; g2 = np.random.default_rng(int(x * 7 + y) % 999); n_ = int(15 * s); 主 = 果 if 层 == '前' else [果[0], 果[0], 果[1], 果[1], 果[2]]
            for j in range(-4, 1): 点(np.ones((1, 1), bool), 藤色[0], int(y) + j + 上, int(round(cx + x + D(y / 脚))))
            for i in range(int(n_ / 3) + 1):
                yb = y + i * 3.2; w = 7.2 * s * min(1, .62 + i * .3) * max(0, 1.05 - i * 3.2 / n_ / 1.05) ** .7; m_ = max(1, int(round(2 * w / 4.4)))
                for b in range(m_): xx = cx + x + (b - (m_ - 1) / 2) * 4.4 + g2.uniform(-.7, .7) + (i % 2) * .6 + D(yb / 脚) * 1.05; Y, X = np.mgrid[-3:4, -3:4]; d = np.hypot(X, Y); o = (int(round(yb + g2.uniform(-.6, .6))) + 上 - 3, int(round(xx)) - 3); c = 1 + (g2.uniform() > .45); 点(d < 3.1, 主[0], *o); 点(d < 2.3, 主[c], *o); 点(np.hypot(X - 朝 * .7, Y + .7) < .9, 主[3], *o); g2.uniform() > .72 and 点((X == 朝) & (Y == -1), 主[4], *o)
    if 类 == '抖' and 层 == '前':                               # 抖下来三两片叶子，打着转落到桥面
        g3 = np.random.default_rng(sd + 7)
        for i in range(3):
            s = t * 抖毫秒 / 1000. - .22 - .14 * i; y = 脚 * g3.uniform(.35, .6); x = g3.uniform(-22, 22); R = g3.uniform(2.6, 3.4)
            y = y + 74 * max(0, s) ** 1.15
            if s <= 0 or y > 脚 - 1: continue
            m, U, V, r = 叶形(R, 1.3 * math.sin(s * 7 + i), .3 + .3 * math.sin(s * 9)); 点(m, (枯 if 名 == '半枯' or i == 1 else 绿)[3], int(y) + 上 - r, int(round(cx + x + 5 * math.sin(s * 5 + i * 2))) - r)
    return a, (X0 - W // 2, int(round(顶y)) - 上)
if __name__ == '__main__':
    if sys.argv[1] == '看':
        o = Image.new('RGB', (4 * (2 * W * 4 + 16), 124 * 4), (232, 214, 170))
        for i, n in enumerate(表):
            for j, c in enumerate('前后'): q = Image.fromarray(帘(n, c)[0]); q = q.resize((q.width * 4, q.height * 4), 0); o.paste(q, (i * (2 * W * 4 + 16) + j * W * 4, 0), q)
        o.save(sys.argv[2])
    else:
        OUT.mkdir(exist_ok=True); J = dict(_说明='葡萄桥四张叶帘。at 是沟坐标左上角；一格一格往下排；晃 循环放，抖 放一遍，最后一格就是 晃 的第 0 格。后 在人后面，前 在人前面', 晃=dict(cells=晃格, ms=晃毫秒), 抖=dict(cells=抖格, ms=抖毫秒), 帘=[])
        for n in 表:
            for c in '后前':
                for k, m in (('晃', 晃格), ('抖', 抖格)): F = [帘(n, c, k, t) for t in range(m)]; Image.fromarray(np.vstack([f for f, _ in F])).save(OUT / f'{n}_{c}_{k}.png')
            f, at = F[0]; J['帘'].append(dict(名=n, x=表[n][0], at=list(at), size=[W, f.shape[0]], 眼睛=[表[n][0], round(高葡(表[n][0])) - 22]))
        (OUT / '叶帘.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); print(json.dumps(J['帘'], ensure_ascii=False))
