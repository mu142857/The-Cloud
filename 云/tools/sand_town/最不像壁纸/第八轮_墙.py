"""第 8 轮：整条洞上四处墙（sand-key，12-25，主对话定的，sand-land 答应了，图归他合）。
脸后头（洞06 站右边、洞08 站左边）：红褐横纹在她脸那儿断开、挪低，空出来的地方用墙上现成的浅灰铺成一片石层；她的脸亮度 70，原来背后的灰粉 71，糊在一起，浅灰是 83，油灯照着的粉灰是 95。
灰白石带（洞12、13）：层理、裂缝、剥落的边把它打散。两张图拼成一张画，接缝自然对得上。每一笔的颜色都是墙上已有的，白的不压暗，木柱、镐、石堆、灯一格不碰。
python3 -W ignore -B 第八轮_墙.py     写 第8轮/sand_yaopo__cliff.png、sand_tukeng__cliff.png"""
import sys; from pathlib import Path; sys.dont_write_bytecode = True
这 = Path(__file__).resolve(); 根 = 这.parents[4]; sys.path[:0] = [str(这.parents[1] / '前景')]
import numpy as np; from PIL import Image; from scipy import ndimage as ND; import 重画 as R
读 = lambda p: np.array(Image.open(p).convert('RGBA')); 出 = 根 / '云/art/sand_town/最不像壁纸/第8轮'
灰粉, 浅灰, 更浅, 红褐, 深红, 粉灰 = (110, 70, 65), (118, 87, 79), (122, 91, 83), (105, 56, 46), (85, 34, 29), (138, 95, 89)      # 粉灰 = 右边油灯照着的那片石头
def 阶(n, 种, 幅, 步=(5, 13)):      # 一段一段平的台阶，和墙上原来的横纹一个画法
    g = np.random.default_rng(种); o = np.zeros(n, int); x = 0; v = 0
    while x < n: k = int(g.integers(*步)); v = int(np.clip(v + g.integers(-1, 2), -幅, 幅)); o[x:x + k] = v; x += k
    return o
def 石层(o, 舌, 种, 留, 色=None):      # 一条条长短不一的横舌叠起来，接着上头那条浅灰层往下变厚：[(从 x, 到 x, 顶, 厚, 往右升几格)]
    for i, (x0, x1, 顶, 厚, 升) in enumerate(舌):
        n = x1 - x0; 上, 下 = 阶(n, 种 + 2 * i, 1, (9, 21)), 阶(n, 种 + 2 * i + 1, 1, (7, 17))
        for k in range(n):
            u = k / (n - 1); 收 = min(1, .34 + k / 26, .34 + (n - k) / 34); 台 = int(round(升 * u)); a, b = 顶 - 台 + 上[k], 顶 - 台 + int(round(厚 * 收)) + 下[k]
            for y in range(a, b):
                x = x0 + k; c = tuple(int(v) for v in o[y, x, :3])
                if not o[y, x, 3] or 留(x, y, c): continue
                亮 = sum(c); o[y, x, :3] = (浅灰 if 亮 < 232 and abs(c[0] - c[2]) < 45 else 色) if 色 else 更浅 if 262 < 亮 < 290 and c[1] >= 74 else 灰粉 if 亮 < 232 and abs(c[0] - c[2]) < 45 else 浅灰
def 横纹(o, x0, x1, 高, 厚, 种, 留, 色=红褐):      # 挪低的那条，两头收尖，中间断一处
    n = x1 - x0; 抖 = 阶(n, 种, 1)
    for i in range(n):
        u = i / (n - 1); t = int(round(厚 * min(1, u / .16, (1 - u) / .22)))
        for y in range(int(round(高(u))) + 抖[i], int(round(高(u))) + 抖[i] + t):
            c = tuple(int(v) for v in o[y, x0 + i, :3])
            if o[y, x0 + i, 3] and not 留(x0 + i, y, c): o[y, x0 + i, :3] = 色
def 脸后(o):
    柱 = lambda x, y, c: x >= 178 or sum(c) < 150                                     # 洞06：木桩那边不碰。浅灰还不够（早上更糊），再把油灯照着的那片顺着石层往左伸到她脸后头
    石层(o, ((70, 171, 785, 6, 7), (101, 176, 789, 6, 4), (92, 160, 794, 5, 3), (112, 172, 798, 5, 2)), 8201, 柱)
    石层(o, ((121, 168, 787, 5, 2), (113, 174, 791, 6, 2), (104, 178, 795, 5, 1), (117, 178, 799, 5, 0)), 8221, 柱, 粉灰); 横纹(o, 74, 137, lambda u: 806 - u, 5, 8203, 柱); 横纹(o, 129, 170, lambda u: 809 - 3 * u, 4, 8204, 柱)
    裂 = np.zeros(o.shape[:2], bool); s = o[780:846, 284:306, :3].astype(int).sum(-1); 裂[780:846, 284:306] = s < 215; 裂[790:803, 297:] = False      # 洞08：sand-land 那道竖裂缝留着
    缝 = lambda x, y, c: 裂[y, x] or x < 274
    石层(o, ((274, 372, 790, 6, 1), (274, 344, 795, 8, 0), (274, 358, 802, 6, 1), (274, 331, 807, 7, 0), (274, 346, 813, 6, 1), (274, 322, 818, 5, 0)), 8205, 缝)
    石层(o, ((274, 322, 799, 5, 0), (274, 336, 803, 6, 0), (274, 327, 808, 5, 0), (274, 341, 812, 6, 1), (274, 316, 817, 5, 0)), 8231, 缝, 粉灰); 横纹(o, 281, 330, lambda u: 829 + u, 4, 8207, 缝); 横纹(o, 322, 344, lambda u: 826 - u, 3, 8208, 缝)
G = [(229, 216, 195), (217, 202, 181), (202, 185, 165), (184, 165, 147), (166, 146, 129), (149, 126, 111), (133, 107, 93), (117, 89, 77), (103, 73, 63), (85, 34, 29)]      # 石带自己的颜色；最后一级是墙上裂缝现成的深色，只给裂缝
def 石带(yao, tu):
    H, W = 130, 560; z = np.zeros((H, W, 4), np.uint8); z[:, :260] = yao[800:930, 1400:]; z[:, 260:] = tu[310:440, :300]; 原 = z.copy()
    v = z[..., :3].astype(int); 差 = np.abs(v[..., None, :] - np.array(G[:9])).sum(-1); 级 = 差.argmin(-1); 带 = (z[..., 3] > 0) & (差.min(-1) < 26) & (v[..., 0] - v[..., 2] < 47); l, n = ND.label(ND.binary_closing(带, np.ones((3, 3)))); 大 = np.isin(l, 1 + np.nonzero(ND.sum(带, l, range(1, n + 1)) > 400)[0]); 带 &= 大
    for x0, y0, x1, y1 in ((282, 50, 314, 64), (288, 60, 306, 102), (294, 79, 340, 102)): 带[y0:y1, x0:x1] = False      # 镐、石堆
    带[:, 440:] = False; 顶 = np.full(W, -1); 底 = np.full(W, -1)
    for x in range(W):
        ys = np.nonzero(大[:, x] & (z[:, x, 3] > 0))[0]
        if len(ys): 顶[x], 底[x] = ys[0], ys[-1]
    新 = 级.astype(int).copy(); 动 = np.zeros((H, W), bool); 断, 粗, 细 = R.noise(W, H, 26, 5, 8301), R.noise(W, H, 60, 40, 8302), R.noise(W, H, 8, 4, 8303)
    def 点(x, y, d, 顶级=8):
        if 0 <= x < W and 0 <= y < H and 带[y, x]: 新[y, x] = int(np.clip(级[y, x] + d, 0, 顶级)); 动[y, x] = True
    # 层理：顺着石带的弯走，粗细不一，断断续续；线底下的石头接到一点光
    for k, (f, x0, x1) in enumerate(((.24, 150, 438), (.46, 44, 300), (.58, 322, 440), (.70, 118, 440), (.86, 210, 372))):
        走 = 阶(W, 8310 + k, 2, (7, 19))
        for x in range(x0, x1):
            if 顶[x] < 0 or 底[x] - 顶[x] < 9: continue
            y = int(顶[x] + f * (底[x] - 顶[x])) + 走[x]; q = 断[(k * 23 + 7) % H, x]
            if q < .36: continue
            重 = 2 if q > .52 and 级[y, x] > 1 else 1; 点(x, y, 重)
            if q > .60: 点(x, y + 1, 1)
            if q > .46: 点(x, y + (2 if q > .60 else 1), -1)
    # 剥掉一片的地方：一块薄片顺着层理掉下来，左右两头是斜茬，上沿有影、下沿托亮
    for i, (x0, x1, f, 厚) in enumerate(((92, 127, .40, 4), (148, 183, .52, 6), (214, 247, .30, 7), (233, 262, .72, 6), (318, 346, .22, 6), (344, 384, .60, 8), (402, 432, .38, 9))):
        n = x1 - x0; 上, 下 = 阶(n, 8350 + i, 2, (4, 10)), 阶(n, 8370 + i, 2, (3, 9))
        for k in range(n):
            x = x0 + k; y = 顶[x] + f * (底[x] - 顶[x]) if 顶[x] >= 0 else -99; t = 厚 * min(1, k / 5, (n - 1 - k) / 11); a, b = int(round(y - t / 2)) + 上[k], int(round(y + t / 2)) + 下[k]
            if b - a < 2: continue
            for v_ in range(a, b): 点(x, v_, 1)
            点(x, a, 2); 点(x, b, -1)
    # 裂缝：从上沿往下，拐两三下
    for 种, x, 深 in ((0, 96, .9), (1, 142, .8), (2, 204, .95), (3, 262, .5), (4, 337, .85), (5, 408, .7)):
        g = np.random.default_rng(8330 + 种); y = 顶[x]; 止 = 顶[x] + 深 * (底[x] - 顶[x]); 向 = 1
        while y < 止:
            走 = int(g.integers(3, 8)); 向 = -向 if g.random() < .6 else 向; 斜 = g.choice([.35, .7, 1.])
            for i in range(走): 
                X = int(round(x + 向 * 斜 * i)); 点(X, int(y), 3, 9); 点(X + 1, int(y), -1); y += 1
                if y >= 止: break
            x = int(round(x + 向 * 斜 * 走))
    面 = 动 & 带; z[面, :3] = np.array(G, np.uint8)[新[面]]
    # 剥落的边：上头的红土垂下来咬进石带，底下的石带缺几块露出红土。金边那一段（248～326）不碰
    def 咬(x0, x1, 深, 上, 种):
        g = 阶(x1 - x0, 种, 3, (3, 8))
        for x in range(x0, x1):
            u = (x - x0) / (x1 - x0 - 1); d = int(round(深 * min(1, u / .3, (1 - u) / .45) + g[x - x0] * .8)); 
            if d < 1 or 顶[x] < 0: continue
            for i in range(d):
                y = 顶[x] + i if 上 else 底[x] - i; s = 顶[x] - 1 - (i % 4) if 上 else 底[x] + 2 + (i % 3)
                if 0 <= s < H and 带[y, x] and 原[s, x, 3]: z[y, x] = 原[s, x]
            y = 顶[x] + d if 上 else 底[x] - d
            if 带[y, x]: z[y, x, :3] = G[min(级[y, x] + (2 if 上 else -1), 8)] if 上 or 级[y, x] else G[0]
    for i, (x0, x1, 深, 上) in enumerate(((104, 128, 4, True), (162, 196, 6, True), (224, 243, 5, True), (330, 352, 5, True), (370, 392, 7, True), (128, 162, 3, False), (190, 208, 3, False), (228, 262, 3, False), (404, 436, 4, False))): 咬(x0, x1, 深, 上, 8340 + i)
    yao[800:930, 1400:] = z[:, :260]; tu[310:440, :300] = z[:, 260:]; return 原, z
if __name__ == '__main__':
    出.mkdir(exist_ok=True); y = 读(根 / '云/art/sand_town/整条洞/sand_yaopo__cliff.png'); t = 读(根 / 'cloud_steam/art/newlook/areas/sand_tukeng/cliff.png'); y0, t0 = y.copy(), t.copy(); 脸后(y); 原, z = 石带(y, t); 亮 = lambda a: float(a[a[..., 3] > 0][:, :3].dot([.299, .587, .114]).mean())
    for a, b, 名 in ((y0, y, 'sand_yaopo'), (t0, t, 'sand_tukeng')):
        assert (a[..., 3] == b[..., 3]).all(); 旧色 = {tuple(c) for c in np.unique(np.concatenate([y0[y0[..., 3] > 0], t0[t0[..., 3] > 0]])[:, :3], axis=0)}; 多 = {tuple(c) for c in np.unique(b[(a != b).any(-1)][:, :3], axis=0)} - 旧色
        Image.fromarray(b).save(出 / f'{名}__cliff.png'); print(名, '改', int((a != b).any(-1).sum()), '墙上没有的颜色', 多)
    print('石带那一块平均亮度', round(亮(原), 1), '→', round(亮(z), 1))
