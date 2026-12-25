"""横着走一整趟，层和层交叠处最差的四处。颜色都取自原图；审过的图不动，新图放 远景层次/厚度/。   python3 -B 层叠.py
1 雾里的石山（远山、远山_集、路东）：山脚被前头那层沙雾一刀切平，像浮着。山脚摊开，雾一缕缕横着咬进去，越往下咬得越多，切口那一行已经和雾一个颜色；顺带分出朝光背光
2 集市东头天边悬着一小块砖：是最远那根高石柱，身子全让河谷的雾盖住，只露出顶上七行。改成一条长长的矮台地，两肩斜下去
3 赶集路近处那道沙坡顶上一条直线，拉了三百多格，和后头远坡的线叠在一起。起几个矮沙包，沿上散石头和干草
4 集市东头那座条纹土丘，左边一头圆圆的、整面一条条横纹。竖着切出四道沟，石层并成几大组，断出崖沿，半腰断成一级级台"""
import sys; import numpy as np; from PIL import Image
from 厚度 import 块, 噪, 噪2, 鼓, D, 出, rgb2lab, 糊
def 开(f): return np.array(Image.open(D / f).convert('RGBA'))
def 石山(s, x0, x1, 切, sd, 起=20):
    """s 这块图里 x0～x1 的一座山，切 = 前头的雾从哪一行盖住它"""
    h, w = s.h, s.w; X, Y = s.X, s.Y; m = s.有 & (X >= x0 - 1) & (X <= x1 + 1) & (Y < 切 + 1); 宽 = np.where(m.any(1), m.sum(1), 1)[:, None]; 左 = np.where(m.any(1), m.argmax(1), 0)[:, None] + s.x; u = (X - 左) / 宽 + (.05 * 噪(h, 4, sd))[:, None]
    界 = .52 + .07 * 噪(h, 9, sd + 1)[:, None]; 右 = m & (u > 界); s.加(右, -.044); s.加(m & (u > 界 + .28), .014); s.加(m & (u < .12), .020); s.加(m & (np.abs(u - 界) < .6 / 宽) & (噪(h, 4, sd + 2) > -.3)[:, None], .030)
    上 = np.roll(m, 1, 0); L = 糊(s.原[..., 0], .7); 沿 = m & 上 & (np.roll(L, 1, 0) - L > .010); s.加(沿 & (噪2(h, w, 3, 8, sd + 3) > -.1), -.028)
    return m
def 咬(s, m, 切, 起, sd):
    """雾横着一缕缕咬进山脚：密度从 起 行到 切 行由稀到满，每缕都是长长一条"""
    h, w = s.h, s.w; k = np.clip((s.Y - (切 - 起)) / 起, 0, 1); n = 噪2(h, w, 1.6, 17, sd) * .6 + 噪2(h, w, 2.4, 41, sd + 1) * .5; q = m & (k > 0) & (n * .5 + .5 < k ** 1.25 * 1.04)
    s.B[q] = 0; s.有 &= ~q      # 咬掉的地方是空的，后头本来就是雾
def 收(s):      # 雾比山亮，不能照山的明度夹
    from 厚度 import lab2rgb
    动 = s.有 & (np.abs(s.画 - s.原).max(2) > 1e-6); s.B[动, :3] = np.asarray(lab2rgb(s.画.reshape(-1, 3))).reshape(s.h, s.w, 3)[动]; return int(动.sum())
def 净线(a, 线):
    """雾面上那几条断开的倒影和黑点去掉，换成那一行雾的颜色"""
    for y in range(线, 线 + 14):
        行 = a[y, :, :3]; u, n = np.unique(行.reshape(-1, 3), axis=0, return_counts=True); 主 = u[np.argsort(n)[-3:]]; 差 = np.abs(行[:, None].astype(int) - 主[None].astype(int)).max(-1).min(1) > 14; a[y, 差, :3] = u[n.argmax()]
def 远山():
    a = 开('背景/逆光/远山.png'); 净线(a, 51); s = 块(a, (0, 0, a.shape[1], 51)); m = [石山(s, *q, 50, 11 * i + 3) for i, q in enumerate(((0, 28), (404, 494), (603, 644)))]
    for i, q in enumerate(m): 咬(s, q, 49, (16, 15, 17)[i], 70 + i)
    n = 收(s); Image.fromarray(a).save(出 / '远山.png', optimize=True); return n
def 远山_集():
    """河谷那层的雾从这张图第 7 行往下全盖住，走到集市东头，原来那根高石柱只剩一个头露在雾上头，像块砖。换成一座宽宽的矮台地，露出来的正好是台顶和两肩"""
    a = 开('背景/天/接集市/远山_集.png'); 净线(a, 60); s = 块(a, (0, 0, a.shape[1], 60)); h, w = s.h, s.w; X, Y = s.X, s.Y; 小 = (X > 335) & (X < 395) & s.有
    行色 = [np.median(s.原[y][小[y]], 0) if 小[y].any() else None for y in range(h)]; 行色 = [行色[min(y + 30, 57)] for y in range(h)]; 柱 = (X > 212) & (X < 260) & s.有; s.B[柱] = 0; s.有 &= ~柱; x = X[0]
    顶 = np.interp(x, [158, 172, 183, 191, 199, 204, 222, 226, 243, 262, 267, 279, 285, 297, 312, 330], [22, 9, 6.4, 5.8, 3.4, 2, 1.7, .9, 1.1, 1.8, 3.2, 3.6, 5.2, 6, 9, 22]) + .6 * 噪(w, 6, 5); 顶 = np.round(顶).clip(0); 台 = (Y >= 顶[None]) & (X > 160) & (X < 328)
    for y in range(h): q = 台[y]; s.画[y][q] = 行色[y]; s.原[y][q] = 行色[y] + np.array([1e-3, 0, 0]); s.B[y][q, 3] = 255
    s.有 |= 台; 沟 = np.cumsum(np.random.default_rng(7).uniform(.4, 1.8, 60) * 8) + 160; 号 = np.searchsorted(沟, X + 1.0 * 噪(h, 3, 8)[:, None] + Y * .5).clip(0, 59); s.加(台, np.random.default_rng(6).choice((-.040, -.024, -.004, .012), 60)[号]); s.加(台 & (X > 246), -.018); s.加(台 & (Y == 顶[None]), .036); s.加(台 & (Y == 顶[None] + 2) & (噪(w, 6, 9) > -.2)[None], -.024)
    m = [石山(s, 55, 147, 59, 21), 石山(s, 348, 381, 59, 33)]
    for i, q in enumerate(m + [台 & (Y > 20)]): 咬(s, q, 58, (17, 14, 18)[i], 80 + i)
    n = 收(s); Image.fromarray(a).save(出 / '远山_集.png', optimize=True); return n
def 路东():
    a = 开('远景层次/路东.png'); s = 块(a, (0, 0, a.shape[1], a.shape[0])); m = s.有.copy(); 咬(s, m, 73, 24, 90); 下 = m & (s.Y >= 73); s.B[下] = 0; s.有 &= ~下; n = 收(s); Image.fromarray(a).save(出 / '路东.png', optimize=True); return n
def 近坡_东():
    a = 开('逆光/陶瓦镇/sand_ganji/背景/近坡_东.png'); 高 = a.shape[0]; s = 块(a, (0, 0, a.shape[1], 高)); h, w = s.h, s.w; X, Y = s.X, s.Y; 顶 = np.where(s.有.any(0), s.有.argmax(0), h); 起 = np.zeros(w)
    for c, 左宽, 右宽, k in ((334, 26, 58, 5), (421, 44, 30, 8), (508, 24, 66, 5.5), (612, 58, 40, 10), (700, 30, 52, 5), (781, 46, 34, 8), (878, 36, 60, 6.5)): d = np.arange(w) - c; u = np.where(d < 0, -d / 左宽, d / 右宽); 起 = np.maximum(起, k * np.clip(1 - u ** 2, 0, 1) ** 1.3)
    起 = np.round(起 * (1 + .12 * 噪(w, 6, 3)) + .5 * 噪(w, 9, 4) * (起 > 1)).astype(int).clip(0, 12); 起[:292] = 0; 原 = a.copy(); 脊 = np.zeros((h, w), bool); r = np.random.default_rng(61)
    for x in np.flatnonzero(起):
        k, t = 起[x], 顶[x]; 源 = 原[t + 1:t + 1 + 26, x].copy(); 新 = 源[np.linspace(0, 25, 26 + k + 1).round().astype(int)]; a[t - k:t - k + len(新), x] = 新      # 沙包：把坡顶那一段往上抻，纹路跟着鼓起来
    s = 块(a, (0, 0, w, h)); 新顶 = np.where(s.有.any(0), s.有.argmax(0), h); 坡度 = np.gradient(糊(新顶.astype(float), 3)); d = Y - 新顶[None]; 动 = (np.arange(w) >= 292)[None] & s.有; 深 = 9 + 4 * 噪(w, 8, 9)
    光 = 动 & (d == 0) & (噪(w, 5, 10) + np.clip(坡度 * -3, -.4, .4) > -.35)[None]; s.画[光] = rgb2lab(np.array([[246, 186, 130]], np.uint8)).reshape(3); s.原[光] = 0; s.加(动 & (d == 1) & (噪(w, 6, 11) > .1)[None], .05); s.加(动 & (d > 1) & (d < 深[None]) & (坡度 > .10)[None], -.050); s.加(动 & (d > 1) & (d < 深[None] * .5) & (坡度 < -.10)[None], .035)
    for x, n in ((352, 5), (447, 7), (463, 4), (566, 6), (655, 8), (671, 4), (742, 5), (823, 7), (905, 5)):      # 沿上半埋着的石头：朝左上一线亮，右下暗，底下一条影
        y = int(新顶[min(x, w - 1)]); H_ = max(2, n // 2); e = ((X - x) / (n / 2)) ** 2 + ((Y - y) / H_) ** 2 < 1; c = np.median(s.画[y + 3:y + 9, x], 0); q = e & (Y <= y + 1); s.画[q] = c; s.原[q] = c + np.array([1e-3, 0, 0]); s.B[q, 3] = 255; s.有 |= q; s.加(q & (X > x), -.045); s.加(q & ~np.roll(q, 1, 0), .11); s.加(s.有 & (Y == y + 2) & (np.abs(X - x - 1) < n / 2 + 1), -.06)
    暗 = np.quantile(s.画[s.有][:, 0], .03)
    for x, sd in ((384, 1), (538, 2), (633, 3), (724, 4), (846, 5)):      # 干草：几根往两边歪，长短不齐
        rr = np.random.default_rng(sd); y0 = int(新顶[x])
        for i in range(int(rr.integers(4, 8))):
            长, 歪 = rr.integers(3, 8), rr.uniform(-.7, .7); x_ = x + rr.integers(-3, 4)
            for j in range(长): xx, yy = int(round(x_ + 歪 * j)), y0 - j; s.画[yy, xx] = s.画[y0 + 5, x]; s.画[yy, xx, 0] = 暗 + .02; s.原[yy, xx] = 0; s.B[yy, xx, 3] = 255; s.有[yy, xx] = True
    n = 收(s); Image.fromarray(a).save(出 / '近坡_东.png', optimize=True); return n
层色 = np.array([(169, 122, 84), (139, 92, 82), (118, 59, 48), (182, 118, 85), (145, 98, 69), (189, 136, 123), (135, 79, 60), (192, 148, 102), (163, 113, 102), (144, 110, 90)], np.uint8)      # 原图里用得最多的十种
def 远坡_集():
    """东头那座条纹土丘：原来一格格碎点拼的横线，一整面没有起伏"""
    a = 开('逆光/集市/背景/远坡_集.png'); x0 = 1740; s = 块(a, (x0, 90, a.shape[1], a.shape[0])); h, w = s.h, s.w; X, Y = s.X - x0, s.Y; r = np.random.default_rng(29); 老亮 = s.画[..., 0][s.有].mean()
    # 崖沿：缺几口、塌一级，不再一条直线
    顶 = np.where(s.有.any(0), s.有.argmax(0), h); 削 = np.zeros(w)
    for c, 宽, k in ((96, 14, 3), (152, 9, 6), (171, 26, 4), (262, 12, 5), (301, 34, 3), (372, 10, 6), (398, 40, 4), (486, 16, 5), (530, 30, 3)): 削 = np.maximum(削, k * ((np.arange(w) > c - 宽) & (np.arange(w) < c + 宽)))
    削 = np.round(削 + .8 * 噪(w, 4, 2) * (削 > 0)).clip(0); 去 = s.有 & (np.arange(h)[:, None] < (顶 + 削)[None]); s.B[去] = 0; s.有 &= ~去; 新顶 = (np.where(s.有.any(0), s.有.argmax(0), h))[None]; d = np.arange(h)[:, None] - 新顶
    # 竖着一道道棱和沟：棱宽窄不一，越往下摊得越开，往两边斜；石层走到沟里往上拐、走到棱上往下兜
    # 三四条石层并成一组，一组一个颜色，组里只差一点点深浅；整面只有四道大沟，别的棱只留一点暗。她走过去时这座丘在她右边，不能吵
    斜 = X + 5 * 噪(h, 17, 3)[:, None] + 1.5 * 噪(h, 4, 13)[:, None] + (Y - 104) * (.12 + .30 * (.5 + .5 * 噪2(h, w, 400, 90, 14))); 行 = Y - 104 - X * .035 + 4.5 * 噪2(h, w, 60, 48, 4) + 1.0 * 噪2(h, w, 9, 14, 5) + 6 * 噪2(h, w, 90, 130, 15)
    组厚 = np.array([7, 11, 17, 23, 15, 26, 18, 24, 20, 30]); 组 = np.searchsorted(np.cumsum(组厚), 行).clip(0, 9); 组色 = np.array([0, 1, 9, 6, 1, 3, 8, 4, 1, 6]); c = rgb2lab(层色).reshape(-1, 3)[组色[组]]; 均 = c[s.有].mean(0); c = 均 + (c - 均) * np.array([.55, .7, .7])
    细 = np.searchsorted(np.cumsum(r.uniform(.6, 1.6, 70) * 4.2), 行).clip(0, 69); c[..., 0] += r.choice((-.012, 0, .010), 70)[细]; q = s.有; s.画[q] = c[q]; s.原[q] = 0
    棱 = np.cumsum(r.uniform(.6, 1.6, 60) * 24); 号 = np.searchsorted(棱, 斜).clip(0, 58); 面 = np.where(r.random(60) < .5, -.012, .004)[号]; s.加(q, 面)
    for x0, 宽, k in ((128, 15, .9), (218, 22, 1), (352, 17, .85), (468, 26, 1)):      # 大沟：右壁朝光窄窄一条，左壁和沟底暗，往下慢慢张开
        e = (斜 - x0) / (宽 * (.6 + np.clip(Y - 112, 0, 110) / 150)); s.加(q & (np.abs(e) < 1), -.034 * k); s.加(q & (np.abs(e + .25) < .45), -.030 * k); s.加(q & (e >= 1) & (e < 1.45), .022 * k)
    s.加(q & (组 != np.roll(组, 1, 0)) & (噪2(h, w, 5, 15, 6) > .0), -.018); s.加(q & (X < np.interp(Y[:, 0], [104, 248], [98, 74])[:, None]) & (X < 100), .018)
    s.加(q & (d < 1) & (噪(w, 7, 9) > -.4)[None], .08); s.加(q & (d >= 3) & (d < 5 + 2 * 噪(w, 8, 10)[None]), -.024)
    # 半腰两级台：上头一线光，底下压一道影，台上积着掉下来的土
    for a0, a1, y, k in ((104, 236, 132, 8), (286, 452, 141, 10), (60, 178, 171, 9), (392, 560, 178, 8), (214, 330, 188, 9)):
        t = (X[0] - a0) / (a1 - a0); y1 = np.round(y + 3 * 噪(w, 21, a0) + 1.2 * 噪(w, 5, a1)); g = k * np.clip(np.minimum(t, 1 - t) * 5, 0, 1) * (1 + .35 * 噪(w, 8, y)); z = q & (g > 1.2)[None]; e = Y - y1[None]; s.加(z & (e >= 0) & (e < g[None]), -.030); s.加(z & (e == -1), .034); s.加(z & (e < -1) & (e >= -3), .014)
    s.画[..., 0][s.有] += 老亮 - s.画[..., 0][s.有].mean()      # 整座的平均明暗和原来一样
    n = 收(s); Image.fromarray(a).save(出 / '远坡_集.png', optimize=True); return n
if __name__ == '__main__':
    for f in (远山, 远山_集, 路东, 近坡_东, 远坡_集): print(f.__name__, f())
