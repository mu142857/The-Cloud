"""飞碟的灯「头顶有实的顶就照不穿」要配的三张：皮子棚（光架子，灯照得穿）、陶碗棚的布（实的，挡光）、牛棚草檐的破洞（照得穿）。
  python3 -B 遮挡三样.py   → art/sand_town/集市街上/遮挡三样/   源图只读"""
import 街上的棚子 as K; from 街上的棚子 import S, 读, 上色, 皮, 棚布, rgb2lab, lab2rgb
import numpy as np; from PIL import Image
出 = S / '集市街上/遮挡三样'; 出.mkdir(parents=True, exist_ok=True)
存 = lambda a, n: Image.fromarray(a).save(出 / f'{n}.png')
木 = ((150, 108, 80), (112, 74, 56), (90, 56, 45), (70, 42, 36), (52, 30, 28)); 绳 = ((214, 172, 122), (170, 124, 84), (118, 80, 58), (78, 50, 40))
def 点(a, x, y, c):
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c, 255)


def 大块(m): k = K.label(m)[0]; return k == np.bincount(k.ravel())[1:].argmax() + 1


def 立杆(a, x, 顶, 底, 种):
    """一根去了皮的树干：下粗上细，慢慢弯一点，有几个节，左边接光"""
    r = np.random.default_rng(种); 相 = r.uniform(0, 6); 弯 = lambda y: round(.9 * np.sin((y - 顶) / (底 - 顶) * 3.6 + 相)); 节 = [int(v) for v in 顶 + (底 - 顶) * (np.array([.24, .5, .77]) + r.uniform(-.07, .07, 3))]; 纹 = r.uniform(0, 1, 400)
    for y in range(顶, 底):
        k = (y - 顶) / (底 - 顶); w = 3 if k < .30 else 4 if k < .82 else 5; l = x + 弯(y) - (w > 4); 近 = min(节, key=lambda q: abs(q - y)); d = y - 近
        for i in range(w): 点(a, l + i, y, 木[1 if i == 0 else 2 if i < w - 1 and not (纹[y // 5 + i * 60] > .72) else 3 if i < w - 1 else 4])
        if abs(d) <= 1: 向 = 1 if 节.index(近) % 2 else -1; 点(a, l - 1 if 向 < 0 else l + w, y, 木[1 if 向 < 0 else 4]) if d < 1 else None; [点(a, l + i, y, 木[(0, 4, 3)[d + 1] if 0 < i < w - 1 else 3]) for i in range(1, w)]
        if 底 - y <= 2: 点(a, l - 1, y, 木[3]); 点(a, l + w, y, 木[4])


def 横杆(a, 线, x0, x1, 种):
    """架在上头的那根：左头粗右头细，顶上断断续续接着光，有节，右头劈了一截"""
    r = np.random.default_rng(种); 节 = [24, 56, 93, 118]; 纹 = np.repeat(r.uniform(0, 1, 60), 5)
    for x in range(x0, x1):
        t = 线(x); h = 5 if x < 62 else 4; 近 = min(abs(x - q) for q in 节)
        for j in range(h): c = 木[0] if j == 0 and 纹[x] > .3 else 木[1] if j <= 1 else 木[2] if j < h - 2 or j == h - 2 and 纹[x + 7] > .5 else 木[3] if j < h - 1 else 木[4]; 点(a, x, t + j, c)
        if 近 == 0: [点(a, x, t + j, 木[4]) for j in range(1, h)]; 点(a, x, t + h, 木[3])
        if 近 == 1: 点(a, x, t + 1, 木[0]); 点(a, x, t + h, 木[4])
    for j in range(5): 点(a, x0, 线(x0) + j, 木[(1, 0, 1, 2, 3)[j]])                       # 锯口
    for i, q in enumerate(((0, 1), (0, 1, 2), (1, 2))): [点(a, x1 + i, 线(x1 - 1) + j, 木[2 if j < 2 else 3]) for j in q]
    for x, 向 in ((57, -1), (94, 1)): 点(a, x, 线(x) + 5 - (x > 61), 木[3]); 点(a, x + 向, 线(x) + 6 - (x > 61), 木[4])      # 砍剩的小枝茬


def 绑(a, x, y, 种, 宽=7, 高=8):
    """横杆和柱子交叉的地方，绳子斜着缠几道，甩下来两截绳头"""
    r = np.random.default_rng(种)
    for j in range(高):
        for i in range(宽):
            u, v = i - (宽 - 1) / 2, j - (高 - 1) / 2
            if abs(u) + abs(v) * .45 > 宽 / 2 + .9: continue
            上道 = abs(u - v * .8) < 1.7; q = (i + j if 上道 else i - j + 40) % 4; k = 3 if q == 3 else 2 if q == 2 else 0 if q == 0 and u < 1 else 1; 点(a, x + i, y + j, 绳[min(3, k + (not 上道 and k < 3 and u > 0))])
    尾 = int(r.integers(5, 9)); [点(a, x + 1 + (j > 尾 // 2), y + 高 + j, 绳[1 if j % 3 else 2]) for j in range(尾)]; [点(a, x + 宽 - 2, y + 高 + j, 绳[2 if j % 2 else 3]) for j in range(尾 - 4)]


皮子 = [((12, 17, 44, 64), 0, 3), ((45, 17, 71, 54), 0, 7), ((80, 17, 113, 67), -3, 11), ((113, 17, 131, 46), 0, 15)]      # 原来那四张在哪、挪几格、种子
晃框 = []
def 皮子棚():
    o = 读(S / '集市街上/街上的棚子/皮货棚_没拆横杆.png'); H, W = o.shape[:2]; a = np.zeros_like(o); 线 = lambda x: round(4 - (x - 2) * 4 / 136)
    for x, 顶, 底, 种 in ((6, 2, H, 2), (72, 0, 104, 5), (131, 0, 95, 9)): 立杆(a, x, 顶, 底, 种)
    晃框.clear()
    for (l, t, r_, b), dx, 种 in 皮子:
        c = o[t:b, l:r_].copy(); 柱 = (c[..., 0] < 100) & (c[..., 0].astype(int) - c[..., 2] < 34); m0 = (c[..., 3] > 0) & (np.arange(b - t)[:, None] > 2); 列 = np.flatnonzero(m0[3:8].any(0)); xl, xr = l + 列[0], l + 列[-1]
        m = np.zeros((H, W), bool); m[t:b, l:r_] = m0; m[:, :xl] &= np.arange(H)[:, None] > 24; m = np.roll(m, dx, 1); xl += dx; xr += dx; w = xr - xl; 挂 = (xl + 2, xr - 2)
        for x in range(xl, xr + 1):                                                              # 上头：两只前腿被绳子吊起来，当中坠下去
            s = (x - xl) / w; 沿 = 13 + 5.5 * np.sin(np.pi * s) ** .8 + .8 * np.sin(x * 1.1 + 种) - (2.2 if min(abs(x - q) for q in 挂) <= 1 else 0); m[int(round(沿)):21, x] = True
        m = 大块(m); 色 = np.median(o[t:b, l:r_][m0 & (c[..., 0] < 134)][:, :3], 0); g = np.zeros_like(o); g[m] = (*色.astype(int), 255); g = 上色(g, m, 皮(m, 种), .024, .3, 移=(-.03, .10)); 顶沿 = m & ~np.roll(m, 1, 0) & (np.arange(H)[:, None] < 22); g[顶沿, :3] = np.clip(g[顶沿, :3] * 1.22 + 8, 0, 255); a[m] = g[m]
        for q in 挂:                                                                             # 吊皮子的绳：杆上绕两道，底下穿过皮子打个结
            y0, y1 = 线(q), int(np.flatnonzero(m[:, q])[0]) + 2
            for y in range(y0 + 4, y1): 点(a, q, y, 绳[0 if y % 3 else 2])
            点(a, q + 1, y1 - 1, 绳[3]); 点(a, q - 1, y1 - 1, 绳[1])
        晃框.append([挂, xl, xr, int(np.flatnonzero(m.any(1))[-1]) + 1])
    皮图 = a.copy(); 横杆(a, 线, 1, 137, 6)
    for 挂, *_ in 晃框:
        for q in 挂: [点(a, q + i, 线(q) + j, 绳[(0, 1, 1, 2, 3, 3)[min(j + i, 5)]]) for i in (0, 1) for j in range(-1, 5)]
    for x, 种 in ((4, 1), (70, 2), (129, 4)): 绑(a, x, 线(x + 3) - 1, 种)
    存(a, '皮货棚_没拆横杆'); return a


def 陶碗布():
    """一整幅布兜在梁后头：前沿一兜一兜垂下来，后沿更低、背着光，两层叠着，看不穿"""
    o = 读(S / '集市街上/街上的棚子/摊_陶碗_布.png'); 上, H, W = 3, 54, o.shape[1]; X = np.arange(W); 柱 = [0, 50, 110, W]; 前 = np.zeros(W); 后 = np.zeros(W); 高 = np.zeros(W); 旧 = (o[..., 3] > 0).sum(0)
    for (l, r_), 深, 偏 in zip(zip(柱, 柱[1:]), (22, 21, 0), (.44, .57, .5)):
        s = (X - l) / (r_ - l); k = (s >= 0) & (s < 1); 兜 = np.sin(np.pi * np.where(s < 偏, s / 偏 * .5, .5 + (s - 偏) / (1 - 偏) * .5).clip(0, 1)) ** .75; 前[k] = (13 + (深 - 13) * 兜)[k] if 深 else 旧[k]; 高[k] = (上 - 2.6 * 兜)[k]
        
    后 = 24.5 + 2.2 * np.sin(X * .052 + .7) + 1. * np.sin(X * .19 + 2)
    前[108:122] = np.maximum(前[108:122], np.linspace(14, 旧[121], 14)); 前 = np.round(前 + .6 * np.sin(X * .9)); 高 = np.round(高); Y = np.arange(H)[:, None]; a = np.zeros((H, W, 4), np.uint8); 前面 = (Y >= 高) & (Y < 上 + 前); 后面 = (Y >= 上 + 3) & (Y < 上 + 后) & ~前面
    布色 = np.median(o[..., :3][(o[..., 3] > 0) & (np.arange(W) > 118) & (o[..., 0] < 215)], 0).astype(int); a[前面] = (*布色, 255); a = 上色(a, 前面, 棚布(前面, 柱, 2, 1.45))
    lab = np.asarray(rgb2lab(a[..., :3])).reshape(H, W, 3); 均 = lab[前面].mean(0); d = np.where(np.mod(X * .5 + 2.2 * np.sin(X * .13) + Y * .06, 5) < 1.6, .022, np.where(np.mod(X * .5 + 2.2 * np.sin(X * .13) + Y * .06, 5) > 4, -.03, 0)) - .05 * np.exp(-((Y - 上 - 前) / 2.2) ** 2) + np.where(Y >= 上 + 后 - 1, -.05, np.where(Y >= 上 + 后 - 2, .03, 0))
    后lab = np.stack(np.broadcast_arrays(均[0] - .135 + d, 均[1] + .018, 均[2] - .004), -1); a[后面, :3] = np.asarray(lab2rgb(后lab[后面][None])).reshape(-1, 3); a[后面, 3] = 255
    补 = 大块((o[..., 0] > 215) & (o[..., 3] > 0) & (o[..., 2] > 140)); ys, xs = np.nonzero(补); 
    for y, x in zip(ys, xs): 点(a, x, y + 上 + 3, tuple(int(v) for v in o[y, x, :3] * np.array([.93, .88, .86])))      # 那块补丁
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min() + 上 + 3, ys.max() + 上 + 3; [点(a, x, y, (128, 84, 66)) for x in range(x0 + 1, x1, 3) for y in (y0, y1 - 1)]; [点(a, x, y, (128, 84, 66)) for y in range(y0 + 2, y1, 3) for x in (x0, x1)]
    梁下 = 前面 & (Y >= 上) & (Y < 上 + 3); a[梁下, :3] = (a[梁下, :3] * .80).astype(np.uint8); 存(a, '摊_陶碗_布'); return a


草 = ((200, 160, 112), (180, 140, 96), (150, 110, 74), (122, 82, 58), (92, 56, 42), (62, 32, 28))
def 牛棚破洞():
    """74×80，左上角贴在镇坐标 (-828, 331)。草檐烂穿一截：上沿的草一撮撮往下耷拉，两头露出草的厚度，椽子断了一根，后头是晒着的墙。漏进棚里的三道光照原来那张抄"""
    旧 = 读(H旧); a = np.zeros((80, 74, 4), np.uint8); a[26:] = 旧[26:]; r = np.random.default_rng(12); 左, 右 = 7, 65
    齿 = np.repeat(r.uniform(-1, 1, 40), 3)[:74]; 位 = (np.arange(74) - 左) / (右 - 左); 上 = np.round(10.5 - 5.2 * np.sin(np.pi * 位.clip(0, 1)) ** .42 + .9 * np.sin(np.arange(74) * .31 + .6) + .9 * 齿).astype(int).clip(5); 口左 = lambda y: 左 + 2 + round(1.6 * np.sin(y * .9) + y * .18); 口右 = lambda y: 右 - 2 - round(1.4 * np.sin(y * .8 + 2) + (14 - y) * .22)
    for y in range(1, 16):
        for x in range(口左(y), 口右(y)):
            if y < 上[x]: continue
            斜 = (x * .55 + y * 1.1) % 27; c = (222, 160, 102) if 5 < 斜 < 19 else (184, 118, 78)
            c = (124, 72, 50) if y - 上[x] < 1 else (156, 96, 64) if y - 上[x] < 2 else c; c = (150, 92, 62) if y > 13 else c; 点(a, x, y, c)
    for x0, 断 in ((15, 99), (28, 99), (41, 9), (54, 99)):                                         # 椽子；第三根断了，断头往下垂
        for y in range(上[x0] + 1, 17):
            if y > 断 and y < 断 + 3: continue
            dx = 2 if y >= 断 + 3 else 0
            for i, c in enumerate(((156, 104, 66), (102, 62, 44), (58, 30, 26))): 点(a, x0 + dx + i, y, c)
        if 断 < 99: 点(a, x0, 断 + 1, (156, 104, 66)); 点(a, x0 + 3, 断 + 2, (102, 62, 44)); 点(a, x0 + 4, 断 + 3, (156, 104, 66))
    def 撮(x, y, n, 宽, 斜):                                                                       # 一撮往下耷拉的草，根粗梢细，越往下越散
        for i in range(宽):
            长 = n - abs(i - 宽 / 2) * 1.6 + r.uniform(-1.2, 1.2); 色 = 1 if i < 宽 * .35 else 2 if i < 宽 * .7 else 3
            for j in range(max(int(长), 2)): k = j / max(n, 1); 点(a, round(x + i + 斜 * k * k * n * .5 + (i - 宽 / 2) * k * .25), y + j, 草[min(5, 色 + (k > .7) - (j == 1 and i < 2))])
    for 端, 向 in ((左 - 3, 1), (右 - 2, -1)):                                                      # 两头：断草一层压一层竖着垂，越靠洞越短越稀，切口后头是暗的
        for y in range(4, 14):
            for i in range(6): 点(a, 端 + i, y, 草[5 if (i if 向 > 0 else 5 - i) > 3 else 4])
        for 层, (y0, n) in enumerate(((8, 8), (5, 8), (4, 6))):
            for i in range(7 - 层 % 2):
                x = 端 + (i if 向 > 0 else 5 - i); 长 = n - (i > 3) * (i - 3) * 2 + r.integers(-2, 3); 色 = r.choice((1, 1, 2, 2, 3)) if i < 5 else 3
                for k in range(max(长, 2)): 点(a, x + (向 if k > 6 and i > 3 else 0), y0 + k, 草[min(5, 色 + (k >= 长 - 2) + (k == 0 and 层 < 2))])
    根 = r.integers(-1, 2, 74); 亮 = np.repeat(r.uniform(0, 1, 26), 3)[:74]                         # 上沿没烂掉的那几行草：一根根竖着，顶上接光，断口压暗
    for x in range(左 - 1, 右 + 1):
        点(a, x, 3, (92, 52, 40))
        for y in range(4, 上[x]): k = (y - 4) / max(上[x] - 4, 1); 点(a, x, y, 草[int(np.clip((0 if 亮[x] > .66 and k < .5 else 1) + (k > .45) + 根[x] * (k > .2) + (y == 上[x] - 1), 0, 4))])
    for x, n, 宽, 斜 in ((10, 9, 5, .35), (19, 5, 3, .1), (23, 8, 4, -.25), (33, 4, 4, .2), (38, 7, 3, .1), (47, 6, 5, -.2), (59, 9, 5, -.35)): 撮(x, 上[x] - 2, n, 宽, 斜)
    for x, y, L in ((24, 15, 5), (47, 14, 4)): [点(a, x + i, y + (i > 2), 草[2 if i % 2 else 1]) for i in range(L)]      # 掉在梁上的几根
    存(a, '牛棚破洞'); return a


def 拆():
    """给装的人对数：横杆 6 行由 踩上去会动/拆集市.py 抄走（棚顶 那张表里「皮货棚」的 14 改成 6），剩下的是 皮货棚.png；皮子连绳子一张张摆，框写成 swing.py 的写法"""
    import swing; a = 读(出 / '皮货棚_没拆横杆.png'); 剩 = a.copy()
    for x in range(2, 138):
        y = int(np.round(np.interp(x, [2, 138], [4, 0]))); u = a[y - 1, x].copy() if y else np.zeros(4, np.uint8); 剩[y:y + 4, x] = u if u[3] else 0
        if not (x < 12 or 68 < x < 79 or x > 127): 剩[max(y - 1, 0):y + 6, x] = 0      # 柱头绑绳那几处留着，别处抄走就清干净，沉下去不留影子
    存(剩, '皮货棚'); 框 = [('摆', [int(l - 1), 9, int(r + 2), int(b)], 9, m) for (_, l, r, b), m in zip(晃框, (1.8, 1.6, 1.8, 1.4))]; print('皮货棚', 框)
    旧 = swing.HANG['皮货棚'], swing.HANG['摊_陶碗_布']; swing.HANG['皮货棚'] = [28, 框]; swing.HANG['摊_陶碗_布'] = [24, [('兜', [0, 0, 50, 54], 3, 2), ('兜', [50, 0, 110, 54], 3, 2), ('兜', [110, 0, 153, 54], 3, 2)]]
    for n in ('皮货棚', '摊_陶碗_布'):
        left, out = swing.strips(n, Image.open(出 / f'{n}.png')); print(n, '剩', None if left is None else (left.size, left.getbbox()), [(q[0].size, q[1:]) if n[0] == '皮' else (q[0].size, q[1], q[2]) for q in out])
        (出 / '拆好').mkdir(exist_ok=True); out[0][0].save(出 / f'拆好/{n}_动.png'); left and left.save(出 / f'拆好/{n}.png')
    swing.HANG['皮货棚'], swing.HANG['摊_陶碗_布'] = 旧


H旧 = 出 / '底_牛棚破洞_原来的.png'
if __name__ == '__main__':
    皮子棚(); 陶碗布(); 牛棚破洞() if H旧.exists() else None; 拆()
