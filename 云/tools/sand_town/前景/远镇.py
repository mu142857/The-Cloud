"""第四轮 22：爬上鼓楼顶回头看。左边（西边）看得见她来的那座陶瓦镇：矮坡上一堆平顶房、三口窑冒着烟、那棵大槐树；赶集路从镇口弯弯曲曲过来，路边一伙人卸了牛歇脚。右边远远一点盐场的白、船场三根桅杆。
都是远处的东西，颜色从河谷那层里取，比台地只深一档，不抢鼓楼和她。和「河谷」同一个速度 [.25, .06]，贴着地，不会滑。
python3 -B 远镇.py 出  → 傍晚走一遍/远镇.png（游戏读的是这张，moved.py 的 LATER）、新件/远镇_烟1～3.png（16 格一圈）、远镇.json（layer 接在 far_new.layers 的 河谷 后面，things 接进 far_new.things）"""
import sys, json, math, numpy as np; from PIL import Image; from pathlib import Path
OUT = Path(__file__).resolve().parents[3] / 'art/sand_town/前景/重画/新件'; W, H, 平 = 640, 204, 62      # 平 = 地平线在图里哪一行
顶 = 7560, -300, -70, 95                                       # 镜头在这儿的时候，图的左上角在屏幕上哪里
体, 影, 亮, 深 = (213, 158, 134), (197, 141, 121), (247, 208, 164), (181, 124, 108); 坡, 坡亮, 坡影 = (222, 170, 144), (238, 193, 158), (208, 154, 132)
树, 树亮, 树影 = (170, 146, 108), (206, 180, 128), (147, 122, 94); 路, 路边 = (243, 208, 172), (209, 158, 133); 盐, 盐影 = (252, 232, 208), (232, 194, 170); 烟, 烟亮 = (226, 178, 156), (245, 209, 176); 牛, 牛亮, 牛影 = (150, 98, 86), (222, 168, 126), (201, 150, 127)
a = np.zeros((H, W, 4), np.uint8); r = np.random.default_rng(422); Y, X = np.mgrid[0:H, 0:W]
def 点(x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H: a[y, x] = (*c, 255)
def 块(x0, y0, x1, y1, c): a[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)] = (*c, 255)
def 填(m, c): a[m] = (*c, 255)
def 曲(xs, ys, 糙=0, 种=0): u = np.interp(np.arange(W), xs, ys); q = np.random.default_rng(种); n = np.interp(np.arange(W), np.arange(0, W + 9, 7), q.uniform(-1, 1, len(np.arange(0, W + 9, 7)))); return np.round(u + 糙 * n)
def 房(x, 底, w, h, 塔=0, 窗=1):
    """一座平顶房：右边朝太阳，亮一条；顶上一道女墙，影子落在左半边"""
    块(x, 底 - h, x + w, 底, 体); 块(x, 底 - h, x + max(1, w // 3), 底, 影); 块(x + w - 1, 底 - h, x + w, 底, 亮); 块(x, 底 - h, x + w, 底 - h + 1, 亮 if w > 6 else 体)
    if 塔: 块(x + 2, 底 - h - 塔, x + 6, 底 - h, 体); 块(x + 2, 底 - h - 塔, x + 3, 底 - h, 影); 块(x + 5, 底 - h - 塔, x + 6, 底 - h, 亮); 块(x + 3, 底 - h - 塔 + 1, x + 5, 底 - h - 塔 + 3, 深)
    for i in range(窗): 点(x + 3 + i * 4, 底 - h + 3, 深)
def 窑(x, 底, w, h, 口):
    """矮胖的土窑：肚子鼓、顶是平的，顶上一圈敞口，烟从口里出来。不要圆顶立细杆，剪影像庙（主会话 12-25）。口 = 敞口半宽"""
    m = (np.abs(X - x) / (w / 2)) ** 2.4 + ((底 - Y) / h) ** 2.4 < 1; m &= (Y < 底) & (Y >= 底 - h + 2); 填(m, 体); 填(m & (X < x - w * .16), 影); 填(m & ~np.roll(m, -1, 1), 亮); 块(x - 1, 底 - 3, x + 1, 底, 深)
    顶 = 底 - h + 2; 块(x - 口, 顶 - 2, x + 口 + 1, 顶, 体); 块(x - 口, 顶 - 2, x, 顶, 影); 块(x - 口 - 1, 顶 - 3, x + 口 + 2, 顶 - 2, 亮); 块(x - 口, 顶 - 2, x + 口 + 1, 顶 - 1, 深)
    return x - .5, 顶 - 2
def 冒(x, y, 长, 宽, 种):      # 烟，16 格一圈：先直着上，再往左飘散，越高越宽越断；断的地方一格格往上走。交回 (长条图, 左上角, 格宽, 格高)
    q = np.random.default_rng(种); 碎 = q.uniform(size=(16, 9)); 左, w0, h0 = int(x) - 34, 34 + 10, int(长 * .62) + 3; o = np.zeros((h0, w0 * 16, 4), np.uint8); 根 = int(y)
    for f in range(16):
        for j in range(int(长 * .62)):
            u = j / (长 * .62); cx = x - 26 * u ** 1.8 + 1.7 * u * math.sin(j / 2.8 + 种 - math.tau * f / 16) + .5; w = 1 + 宽 * u ** .8 * (1 + .18 * math.sin(j / 2.1 + 种 * 2 - math.tau * f / 16))
            for xx in range(int(cx - w), int(cx + w) + 1):
                if u > .45 and 碎[(j - f) % 16, (xx - int(cx) + 27) // 3 % 9] < (u - .45) * 1.55: continue
                X_, Y_ = xx - 左, h0 - 1 - j
                if 0 <= X_ < w0 and Y_ >= 0: o[Y_, f * w0 + X_] = (*(烟亮 if xx > cx + w * .25 else 烟), 255)
    return o, (左, 根 - h0 + 1), w0, h0
烟们 = []
def 样(x, y, 行们, 货, 影长=0):      # 小人小物：# 本体、o 轮子、+ 货、_ 影子
    for j, 行 in enumerate(行们):
        for i, c in enumerate(行):
            if c != '.': 右 = i + 1 >= len(行) or 行[i + 1] in '._'; 点(x + i, y - len(行们) + 1 + j, 牛影 if c == '_' else 货 if c == '+' and not 右 else 牛亮 if 右 and c != 'o' else 牛)
def 散路(前):
    """路走到近处散进沙地：横着飘过来的沙一片片盖上去，越近盖得越多，路边先缺口，后来只剩几块踩实的土和两截车辙，图底以前全没了。以前是到图底一刀平"""
    from scipy.ndimage import gaussian_filter, label
    q = np.random.default_rng(34); n = gaussian_filter(q.normal(size=(H, W)), (1.5, 11)) + .55 * gaussian_filter(q.normal(size=(H, W)), (1., 4)) * .5; n = n.ravel().argsort().argsort().reshape(H, W) / (H * W)          # 0～1，横着长的一片片
    m = (a != 前).any(2) & (Y > 平 + 40); s = np.clip((Y - 平 - 72) / 68, 0, 1); s = s * s * (3 - 2 * s); 左 = np.where(m.any(1), m.argmax(1), 0)[:, None]; 右 = np.where(m.any(1), W - m[:, ::-1].argmax(1), 1)[:, None]; u = np.clip(np.minimum(X - 左, 右 - X) / np.maximum((右 - 左) / 2, 1), 0, 1)
    留 = 1.10 - 1.16 * s ** 1.6 - .55 * (1 - u) ** 2 * np.clip((Y - 平 - 40) / 40, 0, 1); 沙 = m & (n > 留)
    def 去碎(z, 小): l, _ = label(z); c = np.bincount(l.ravel()); return z & (c[l] >= 小)
    沙 = 沙 | (m & ~沙 & ~去碎(m & ~沙, 14)); 沙 = 去碎(沙, 9); 薄 = m & ~沙 & (n > 留 - .13)          # 薄：沙盖得薄的一圈，颜色在路和沙地中间
    剩 = 去碎(m & ~沙, 12); 沙 |= m & ~剩; 薄 &= 剩; a[薄] = (212, 163, 137, 255); a[沙] = 前[沙]
卧牛 = ('.#........', '##..####..', '.########.', '__########'); 停车 = ('....+++++..', '...+++++++.', '.#########.', '#...oo.oo..', '____oo_oo..'); 篷 = ('.....#....', '....+++...', '...+++++..', '..++++++#.', '__++++++##')
def 画():
    # 盐场：一片碎白，两头碎、中间密，每一截都短，截和截错开，不连成线；盐堆是矮矮三个尖，脚下空一行才有碎光，别跟光连成框
    for k in range(46):
        u = r.normal(0, .42); v = abs(r.normal(0, .5)); x = int(462 + u * 62); y = 平 + 11 + int(v * 9); n = int(r.integers(2, 9) * (1 - min(abs(u), .8)) + 2)
        if abs(u) > 1.1 or v > 1.2: continue
        for i in range(n): (0 < i < n - 1 or r.uniform() < .6) and 点(x + i, y, 盐 if v < .45 and abs(u) < .5 else 盐影)
    for x, h, w in ((449, 3, 5), (459, 5, 8), (470, 2, 4)):
        for j in range(h):
            k = round(w * (j + 1) / h)
            for i in range(-k, k + 1): 点(x + i, 平 + 9 - h + j, 盐 if i > k * .1 else 盐影)
    # 船场：两条翘着头的旧船，三根桅杆
    for x0, l, s in ((556, 34, 1), (598, 26, -1)):
        沿 = lambda x: 平 + 5 - 5 * abs((x - x0) / (l / 2)) ** 2.6; [块(x, int(沿(x)), x + 1, 平 + 9 - int(3 * abs((x - x0) / (l / 2)) ** 3), 影 if x < x0 else 体) for x in range(x0 - l // 2, x0 + l // 2)]; [点(x, 沿(x), 亮) for x in range(x0, x0 + l // 2)]
    def 线(x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1; [点(x0 + (x1 - x0) * i / max(n - 1, 1), y0 + (y1 - y0) * i / max(n - 1, 1), c) for i in range(n)]
    for x, h, d, 绳, 斜, l in ((547, 15, 0, 540, 1, 11), (561, 33, 2, 572, 1, 24), (601, 24, -3, 589, -1, 19)):      # 桅杆只到长桁为止，不冒头（冒了就是十字）；长桁一头低一头高斜挂着，帆卷在桁下头，中间鼓；每根桅杆一根缆绳拉到船头或船尾
        顶x, 顶y = x + d, 平 + 4 - h; 线(顶x, 顶y, 绳, 平 + 1, 坡影); [点(x + d * i / h, 平 + 3 - i, 影) for i in range(h)]
        头, 尾 = (顶x - 斜 * l * .40, 顶y + l * .30), (顶x + 斜 * l * .60, 顶y - l * .45)
        for t in np.linspace(0, 1, l * 2):
            a_, b_ = 头[0] + (尾[0] - 头[0]) * t, 头[1] + (尾[1] - 头[1]) * t; 鼓 = round(3 * math.sin(math.pi * min(1, max(0, (t - .08) / .74))) ** .7) if .08 < t < .82 else 0
            for k in range(鼓): 点(a_, b_ + 1 + k, 影 if k == 鼓 - 1 else 体)
            点(a_, b_, 影)
        for t in (.26, .45, .64): [点(头[0] + (尾[0] - 头[0]) * t, 头[1] + (尾[1] - 头[1]) * t + k, 影) for k in range(3)]      # 捆帆的绳
    # 镇子坐的那道矮坡
    坡顶 = 曲([20, 62, 110, 150, 206, 262, 300, 340], [平 + 9, 平 + 3, 平 - 5, 平 - 8, 平 - 6, 平 - 1, 平 + 5, 平 + 10], 1, 5); 坡底 = 曲([20, 90, 180, 270, 340], [平 + 10, 平 + 16, 平 + 19, 平 + 15, 平 + 10], 1.4, 6)
    m = (Y >= 坡顶[None]) & (Y < 坡底[None]) & (X > 20) & (X < 340); 填(m, 坡); 填(m & (Y > 坡底[None] - 5 - 3 * np.sin(X / 13)), 坡影); 填(m & (Y < 坡顶[None] + 2) & (X > 200), 坡亮)
    for x, y, l in ((70, 平 + 8, 30), (128, 平 + 10, 44), (206, 平 + 7, 38), (250, 平 + 8, 26)): 块(x, y, x + l, y + 1, 坡影)
    地 = lambda x: int(坡顶[x]) + 3
    树心 = 236, 平 - 27                                          # 大槐树先画，前头再压房子
    块(234, 平 - 16, 238, 平 + 2, 树影)
    团 = np.full((H, W), 9.)
    for dx, dy, q in ((0, 0, 14), (-15, 5, 10), (15, 4, 11), (-6, -8, 10), (8, -9, 9), (23, 9, 6), (-23, 10, 6)): 团 = np.minimum(团, np.hypot((X - 树心[0] - dx) / q, (Y - 树心[1] - dy) / (q * .72)) + .10 * np.sin(X * 1.3 + Y * .9 + dx))
    m = 团 < 1; 填(m, 树); 填(m & ((Y - 树心[1]) * .9 - (X - 树心[0]) * .55 > 4 + 2.5 * np.sin(X * .8)), 树影); 填(m & ~np.roll(np.roll(m, -1, 1), 1, 0) & (X > 树心[0] - 12), 树亮); 花 = np.random.default_rng(9).uniform(size=(H // 2 + 1, W // 3 + 1)).repeat(2, 0).repeat(3, 1)[:H, :W]; 填(m & (花 > .80) & (X > 树心[0] - 4) & (Y < 树心[1] + 4), 树亮); 填(m & (花 < .10), 树影)
    嘴 = [窑(92, 地(92) + 1, 17, 11, 2), 窑(160, 地(160), 20, 13, 3), 窑(201, 地(201) + 1, 15, 9, 2)]
    for q in ((66, 9, 6, 0, 1), (106, 13, 9, 0, 2), (118, 10, 14, 6, 1), (129, 14, 8, 0, 2), (142, 8, 12, 0, 1), (172, 12, 11, 7, 2), (184, 9, 7, 0, 1), (212, 11, 8, 0, 2), (224, 9, 6, 0, 1), (246, 12, 8, 5, 2), (259, 9, 5, 0, 1)): 房(q[0], 地(q[0] + q[1] // 2) + 2, *q[1:])
    for q in ((78, 10, 6, 0, 1), (138, 13, 7, 0, 2), (152, 9, 5, 0, 1), (194, 12, 6, 0, 2), (234, 10, 6, 0, 1)): 房(q[0], 地(q[0]) + 7, *q[1:])
    for (x, y), l, w, z in zip(嘴, (46, 78, 38), (3.2, 5, 2.6), (1, 2, 3)): 烟们.append(冒(x, y - 1, l, w, z))
    # 赶集路：从镇口弯过来，越近越宽
    P = np.array([(268, 平 + 7), (300, 平 + 13), (322, 平 + 20), (292, 平 + 29), (236, 平 + 38), (214, 平 + 50), (262, 平 + 66), (340, 平 + 80), (404, 平 + 100), (440, 平 + 136), (452, 平 + 170)], float); t = np.linspace(0, len(P) - 1, 900); i = np.clip(t.astype(int), 0, len(P) - 2); f = (t - i)[:, None]; g = lambda k: P[np.clip(i + k, 0, len(P) - 1)]
    C = .5 * (2 * g(0) + (g(1) - g(-1)) * f + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * f ** 2 + (3 * g(0) - g(-1) - 3 * g(1) + g(2)) * f ** 3)
    前 = a.copy()
    for x, y in C: k = (y - 平) / 114; w = 2.5 + 24 * k; h = .6 + 3.4 * k; m = (np.abs(X - x) < w) & (np.abs(Y - y) < h); 填(m & ((np.abs(X - x) < w - 4 * k - r.uniform(0, 4 + 7 * k)) | (r.uniform() < .25)), tuple(int(u + (v - u) * min(1, k * 1.15)) for u, v in zip(路, (225, 180, 150))))
    
    for d, s in ((-.46, 0), (-.40, 9), (.28, 4), (.35, 13)):      # 车辙：来回压的，深一段浅一段
        for j, (x, y) in enumerate(C): k = (y - 平) / 114; y > 平 + 30 and math.sin(j / 23 + s) + .6 * math.sin(j / 7.7 + s * 2) > -.1 and y < H and a[min(H - 1, int(y)), int(np.clip(x, 0, W - 1)), 3] and 点(x + d * (2.5 + 24 * k) + math.sin(j / 15 + s), y, (216, 168, 140))
    for i in range(46):                                         # 路边踩散的土、草根
        x, y = C[r.integers(300, 900)]; k = (y - 平) / 114; d = r.choice((-1, 1)) * (2.5 + 24 * k) * r.uniform(.95, 1.35); [点(x + d + u, y + r.uniform(-1, 1), 路边) for u in range(int(1 + 4 * k))]
    散路(前)
    # 路边歇脚的一伙：两辆卸了牛的车，两头卧着的牛，一顶小篷子
    样(172, 平 + 47, 停车, (178, 110, 86)); 样(158, 平 + 50, 卧牛, 牛); 样(188, 平 + 54, 篷, (206, 146, 112)); 样(176, 平 + 58, 卧牛, 牛); 样(203, 平 + 59, 停车, (186, 128, 92))
    return a
if __name__ == '__main__':
    画(); Image.fromarray(a).save(OUT.parents[2] / '傍晚走一遍/远镇.png'); cx, cy, sx, sy = 顶; q = dict(name='远镇', pic='res://planets/art/jing/远新/远镇.png', speed=[.25, .06], at=[round(sx + (cx + 2060) * .25), round(sy + (cy - 181) * .06)], size=[W, H], **{'from': 4940}); 件 = []
    for i, (o, (x, y), w, h) in enumerate(烟们): Image.fromarray(o).save(OUT / f'远镇_烟{i + 1}.png'); 件.append(dict(layer='远镇', pic=f'res://planets/art/jing/远新/远镇_烟{i + 1}.png', w=w, h=h, cells=16, ms=150, start=i * 5, flip=False, at=[q['at'][0] + x, q['at'][1] + y]))
    (OUT / '远镇.json').write_text(json.dumps(dict(layer=q, things=件), ensure_ascii=False, indent=1)); print(q, 件)
