"""飞碟灯底下能变的那几件，一眼认得出来（sand-things，第 1 轮）。
    python3 -B 认得出.py        磨前/ 里没有的先从 cloud_steam 抄一份原图，再从原图重画到 云/art/sand_town/能变的东西/。跑几遍都一样
改法：身子的颜色、大小、脚底都不动。① 朝天的沿加一格暖亮边，和陶瓦镇、赶集路上那些一样；后排不能变的没有这道边。
② 和后头撞脸的添实物：菜筐一装红萝卜、菜筐二装黄洋葱（后面那堆筐只有绿叶子），粮袋敞着口露出谷子，柴看得见断面，小罐画一道白花边。③ 新画一只卸下来的车轮，摆在陶瓦镇桥头。"""
import shutil, json; from pathlib import Path; import numpy as np; from PIL import Image
G = Path(__file__).resolve().parents[4]; OUT = G / '云/art/sand_town/能变的东西'; 原 = OUT / '磨前'; 游 = G / 'cloud_steam/art/newlook/areas'
沿色 = np.array([238, 190, 132.])
def 开(块, 名):
    p = 原 / f'{名}.png'
    if not p.exists(): shutil.copy(游 / 块 / 'props' / f'{名}.png', p)
    return np.array(Image.open(p).convert('RGBA')).astype(float)
def 顶(a): m = a[..., 3] > 127; u = np.zeros_like(m); u[1:] = m[:-1]; return m & ~u
def 亮(a, k=.62, 侧=.30, 只=None):
    """朝天的沿混 k 成亮色；肩上往下三格的外侧混一点，不然像一道帽檐。"""
    m = a[..., 3] > 127; t = 顶(a); t = t if 只 is None else t & 只; o = a.copy(); o[t, :3] += (沿色 - o[t, :3]) * k
    L = np.zeros_like(m); L[:, 1:] = m[:, :-1]; R = np.zeros_like(m); R[:, :-1] = m[:, 1:]; e = m & (~L | ~R) & ~t; y = np.arange(len(m))[:, None]; e &= y < len(m) * .6; e = e if 只 is None else e & 只; o[e, :3] += (沿色 - o[e, :3]) * 侧; return o
def 点(a, 画, 色):
    for x, y in 画:
        if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*色, 255)
def 球(a, cx, cy, rx, ry, 暗, 中, 亮_):
    H, W = a.shape[:2]; Y, X = np.mgrid[:H, :W]; u, v = (X - cx) / rx, (Y - cy) / ry; m = u * u + v * v <= 1.; s = -u * .5 - v; a[m] = (*中, 255); a[m & (s < -.25)] = (*暗, 255); a[m & (s > .62)] = (*亮_, 255); return m
def 筐(名, 块, 装):
    a = 开(块, 名); g = (a[..., 2] < a[..., 1] * .62) & (a[..., 0] < 122) & (a[..., 3] > 127); 身 = (a[..., 3] > 127) & ~g; y0 = np.nonzero(身.sum(1) > a.shape[1] * .55)[0][0]
    b = a.copy(); b[:y0] = 0; b[g] = 0
    for x in range(a.shape[1]):                                                      # 叶子盖住的筐口补回来
        q = np.nonzero(b[:, x, 3] > 127)[0]
        if len(q) and q[0] > y0: b[y0:q[0], x] = (*b[q[0], x, :3], 255)
    前 = b.copy(); c = np.zeros_like(a); 装(c, y0); m = c[..., 3] > 127; o = np.zeros_like(a); o[m] = c[m]; q = (前[..., 3] > 127); q[:y0 + 1] &= ~m[:y0 + 1]; o[q] = 前[q]
    口 = np.zeros_like(m); 口[y0:y0 + 2] = q[y0:y0 + 2]; o[口, :3] += (np.array([226, 172, 112.]) - o[口, :3]) * .55; 编 = q & (((np.arange(a.shape[1])[None] // 3 + np.arange(a.shape[0])[:, None] // 2) % 2) == 0) & (np.arange(a.shape[0])[:, None] > y0 + 2); o[编, :3] *= 1.13
    return 亮(o, .42, .22)
def 萝卜(c, y):
    for x, dy, r in ((5, 0, 3.4), (18, 0, 3.2), (12, -2, 3.8)):
        t = y + dy - 4; 点(c, [(x, t), (x, t - 1), (x - 1, t - 1), (x + 1, t - 1), (x - 2, t - 2), (x + 2, t - 2), (x - 1, t - 2)], (98, 108, 42)); 点(c, [(x - 2, t - 3), (x - 3, t - 2), (x + 2, t - 3), (x + 3, t - 2)], (146, 150, 70)); 球(c, x, y + dy, r, r, (124, 34, 42), (176, 52, 50), (222, 112, 88))
def 洋葱(c, y):
    for x, dy, r in ((5, 0, 3.6), (17.5, 0, 3.6), (11, -2, 4.)): 球(c, x, y + dy, r, r * .9, (140, 82, 34), (200, 130, 52), (240, 190, 104)); 点(c, [(int(x), y + dy - 4), (int(x), y + dy - 5)], (150, 100, 54))
def 谷口(a, x0, x1, y):
    """袋口敞着：一圈翻下来的边，里头鼓着谷子，漏下来几粒。"""
    w = x1 - x0
    for x in range(x0, x1 + 1):
        u = (x - x0) / w * 2 - 1; h = int(round(2.6 * (1 - u * u))); [点(a, [(x, y - k)], (236, 196, 118) if k == h else (212, 160, 82) if (x * 7 + k * 5) % 4 else (180, 124, 62)) for k in range(h + 1)]; 点(a, [(x, y + 1)], (196, 152, 104)); 点(a, [(x, y + 2)], (112, 72, 50))
    点(a, [(x1 - 2, y + 4), (x1 - 3, y + 6), (x1 - 1, y + 8), (x1 - 2, y + 11)], (222, 176, 98))
def 肩(a, 段):
    for x0, x1, y in 段:
        for x in range(x0, x1 + 1):
            if a[y, x, 3] > 127: a[y, x, :3] += (沿色 - a[y, x, :3]) * .5
def 小罐():
    a = 开('sand_ji_s2', '罐子摊的小罐'); H, W = a.shape[:2]; m = a[..., 3] > 127
    for x in range(W):
        for y, c in ((11, .55), (12 + (x // 2) % 2, .62), (15, .50)):
            if m[y, x] and 0 < x < W - 1: a[y, x, :3] += (np.array([226, 196, 158]) * (1 - .35 * (x > W * .62)) - a[y, x, :3]) * c
    return 亮(a, .6, .28)
def 柴():
    a = 开('sand_ji_s2', '糖铺的柴'); H, W = a.shape[:2]; m = a[..., 3] > 127; y, x = np.mgrid[:H, :W]
    for cx, cy in ((13, 3), (8, 9), (16, 9), (23, 9), (4, 15), (12, 15), (20, 15), (27, 15)):
        q = m & (abs(x - cx) <= 2) & (abs(y - cy) <= 2) & ~((abs(x - cx) == 2) & (abs(y - cy) == 2)); a[q, :3] = (166, 112, 70) if (cx * 3 + cy) % 4 else (150, 98, 62); a[q & (y == cy - 2) | q & (x == cx - 2) & (y < cy), :3] = (204, 150, 98); a[q & (abs(x - cx) <= (cx % 2)) & (y == cy), :3] = (118, 72, 48)
    return 亮(a, .45, .15)
def 车轮(n=34):
    """卸下来等着装的牛车轮，正着靠在一块垫石上：木圈、八根辐、铁箍、轴孔，少一根辐还没换上，地上搁着。"""
    H = 36; a = np.zeros((H, n + 4, 4)); Y, X = np.mgrid[:H, :n + 4]; cx, cy, R = 17.5, 18., 16.9; d = np.hypot(X - cx, Y - cy); t = np.arctan2(Y - cy, X - cx)
    g = np.random.RandomState(7)
    for i in range(8):
        if i == 1: continue
        th = i * np.pi / 4 + .2; u = (X - cx) * np.cos(th) + (Y - cy) * np.sin(th); v = abs(-(X - cx) * np.sin(th) + (Y - cy) * np.cos(th)); q = (u > 2) & (u < 14) & (v < 1.15); a[q] = (*(np.array([112, 68, 46.]) * g.uniform(.9, 1.12)), 255); s = q & (v > .45) & ((-(X - cx) * np.sin(th) + (Y - cy) * np.cos(th)) > 0); a[s, :3] *= .72
    圈 = (d <= R) & (d > R - 4.2); 块_ = ((t + .55) // (np.pi / 3)).astype(int); a[圈] = (122, 76, 50, 255); a[圈, :3] *= (1 + .05 * ((块_ * 5) % 3 - 1))[圈][:, None]; 缝 = 圈 & (np.roll(块_, 1, 1) != 块_) & (d < R - 1); a[缝, :3] *= .6
    箍 = (d <= R) & (d > R - 1.3); a[箍, :3] = (84, 54, 44); 内 = 圈 & (d < R - 3.2); a[内, :3] *= .66
    毂 = d <= 4.4; a[毂] = (136, 86, 56, 255); a[毂 & (d > 3.4), :3] = (86, 56, 46); a[d <= 1.5] = (40, 18, 18, 255)
    暗 = (a[..., 3] > 0) & (X - cx + (Y - cy) * .8 > 9); a[暗, :3] *= .80
    out = (a[..., 3] > 0) & (d > R - 1.3); 上 = out & (Y < cy - 2); a[上, :3] += (沿色 - a[上, :3]) * (.85 * np.clip((cy - Y[上]) / R, 0, 1) ** .6)[:, None]; 里沿 = 圈 & (d < R - 3.2) & (Y > cy + 4); a[里沿, :3] = (170, 114, 72)
    石 = ((X - 33) / 4.8) ** 2 + ((Y - 35) / 4.6) ** 2 <= 1; a[石] = (128, 92, 82, 255); a[石 & (X > 34)] = (98, 66, 62, 255); a = 亮(a, .6, 0, 石); q = (Y == 35) & (X > 2) & (X < 15); a[q] = (134, 84, 54, 255); a[(Y == 34) & (X > 3) & (X < 14)] = (192, 136, 86, 255); return a
def 全():
    出 = {}
    出['菜筐一'] = 筐('菜筐一', 'sand_ji_s3', 萝卜); 出['菜筐二'] = 筐('菜筐二', 'sand_ji_s3', 洋葱)
    a = 开('sand_ji_s4', '粮袋一'); 肩(a, [(8, 23, 14), (3, 13, 28), (17, 27, 28)]); 谷口(a, 3, 12, 29); 出['粮袋一'] = 亮(a, .5, .22)
    a = 开('sand_ji_s4', '粮袋二'); 肩(a, [(2, 13, 14), (18, 28, 16)]); 谷口(a, 18, 28, 17); 出['粮袋二'] = 亮(a, .5, .22)
    出['罐子摊的小罐'] = 小罐(); 出['糖铺的柴'] = 柴()
    for 块, 名, k in (('sand_ji_s1', '皮货的木箱', .5), ('sand_ji_s3', '头巾箱', .5), ('sand_ji_s3', '灯笼箱', .5), ('sand_ji_s3', '客栈的行李', .45), ('sand_ji_s3', '客栈的长凳', .55), ('sand_ji_s3', '伞筒', .45), ('sand_ji_s4', '帽子箱', .5), ('sand_ji_s4', '车上掉的瓜', .5)): 出[名] = 亮(开(块, 名), k, .2)
    a = 开('sand_ji_s1', '陶碗摊的碗架'); X = np.arange(a.shape[1])[None]; 出['陶碗摊的碗架'] = 亮(a, .5, 0, (a[..., :3].mean(-1) > 78) | (X < 3) | (X > 40))
    出['卸下来的车轮'] = 车轮(); return 出
if __name__ == '__main__':
    for 名, a in 全().items(): a[..., 3] = np.where(a[..., 3] > 127, 255, 0); a[a[..., 3] == 0] = 0; Image.fromarray(np.clip(a, 0, 255).round().astype('uint8')).save(OUT / f'{名}.png')
    print(len(list(OUT.glob('*.png'))), '张')
