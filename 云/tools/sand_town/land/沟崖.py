"""桥底下那条干沟后面的崖（镇 -482～8, 402～531，在 sand_zhenxi/cliff 里）。原来是三块大圆面叠着、面里头一片平。
换成和镇上大土崖同一把尺的土层：硬层出檐、软层掏进去，三块大面的边一层层错着；加从前的水线、塌下来的一堆土、几条冲沟、檐缝里的草。门洞、柱子、桶、梯子一格不动。从 地面_新/打磨前/沟崖/ 的原样重画。"""
from 埋物 import *; import shutil, 崖石, 土层, 桥石; from 镇 import *; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/逆光/陶瓦镇/sand_zhenxi/cliff.png'; S = CL / '云/art/sand_town/地面_新/打磨前'
土层.沟['干'] = ((-432, 404, 490, 5, 6261), (-286, 404, 470, 5, 6263), (-172, 404, 520, 7, 6265), (-92, 404, 480, 5, 6267), (-22, 404, 455, 5, 6269))
面 = ((('光', (-500, 396), (-404, 396), (-384, 440), (-396, 486), (-372, 540), (-500, 540)), ('暗', (-404, 396), (-356, 396), (-338, 452), (-352, 498), (-340, 540), (-372, 540), (-396, 486), (-384, 440))),
      (('肩', (-262, 446), (-226, 428), (-150, 424), (-118, 438), (-176, 456)), ('光', (-262, 446), (-176, 456), (-190, 496), (-168, 540), (-276, 540), (-258, 498)), ('暗', (-176, 456), (-118, 438), (-104, 486), (-88, 540), (-168, 540), (-190, 496))),
      (('光', (-62, 396), (24, 396), (4, 428), (-20, 462), (-50, 470)),))
def 画():
    o = S / '沟崖/sand_zhenxi/cliff.png'
    if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(F, o)
    a = np.array(Image.open(o).convert('RGBA')); 老 = np.array(Image.open(S / '陶瓦镇/sand_zhenxi/cliff.png').convert('RGBA')); x0, y0, x1, y1 = -500, 390, 20, 550; K = Board(x0, y0, x1 - x0, y1 - y0); sl = np.s_[y0:y1, x0 + 1960:min(x1 + 1960, a.shape[1])]; w = sl[1].stop - sl[1].start; K.a[:, :w] = a[sl]; X, Y = K.X, K.Y
    G = Board(x0, y0, x1 - x0, y1 - y0); G.a[:, :w] = 老[sl]; 记 = []; r_ = 崖石.rocks; 崖石.rocks = lambda B, m, *k, **q: 记.append(m); 崖石.干沟(G); 崖石.rocks = r_; 崖石.干沟(G); m = 记[0] & (K.a[..., 3] > 0) & (G.a == K.a).all(-1); m = grow(m, 2) & 记[0] & ~grow(~m & 记[0] & (X < -330), 0)      # 坡脚后来堆的那堆塌石不碰
    m |= (K.a[..., 3] > 0) & (X > -253) & (X < -237) & (Y > 507) & (Y < 520)
    脚 = 531 - Y; base = .392 - .075 * np.exp(-np.maximum(Y - 402, 0) / 10.) + 桥石.大面(X + 7900, Y + 780, *土层.错(X, Y), 1) * .6; 崖石.rocks(K, m, base, 面, .8, .040, 土='干')
    # 从前的水线：齐着一个高度，底下潮一档；上头一道泛白的碱，断断续续
    线 = 497 + 1.6 * wave(X, 61, 6271) + .9 * wave(X, 13, 6272); d = Y - 线; 在 = bn(X, 0 * Y, 33, 9, 6273) > -.12; 崖石.调(K, m & (d > 0), -.020); 崖石.调(K, m & (d > -1.6) & (d <= .4) & 在, .038); 崖石.调(K, m & (d > 7 + 2 * bn(X, 0 * Y, 19, 9, 6274)) & (d < 8.4 + 2 * bn(X, 0 * Y, 19, 9, 6274)) & (bn(X, 0 * Y, 27, 9, 6275) > .15), .022)
    # 塌下来的土堆在脚下：两堆，一大一小，里头夹着碎块
    for xc, hw, h, sd in ((-140, 46, 17, 6281), (-398, 26, 10, 6283)):
        t = 531 - h * np.clip(1 - np.abs((X - xc) / hw) ** 1.3, 0, 1) - 1.5 * wave(X, 9, sd) * (np.abs(X - xc) < hw * .8); q = m & (Y > t) & (np.abs(X - xc) < hw); L_ = KG.rgb2lab(K.a[..., :3])[..., 0]; 目 = .375 + .045 * (Y < t + 1.8) - .035 * np.clip((X - xc) / hw, 0, 1) + .022 * (bn(X, Y, 5, 3, sd + 1) > .25) - .030 * (bn(X, Y, 4, 3, sd + 2) > .34); 崖石.调(K, q, 目 - L_); 崖石.调(K, m & ~q & np.roll(q, -2, 0), -.022)
    土层.草根(K, m, ((-318, 446, 5, 6291),), None); 土层.碎陶(K, m, ((-268, 470, 8, 4, .1, 6295), (-44, 478, 7, 3.6, -.15, 6296))); 土层.桩眼(K, m, ((-236, 462, 1.8),))
    assert (K.a[:, :w][..., 3] == a[sl][..., 3]).all(); a[sl] = K.a[:, :w]; Image.fromarray(a).save(F); print('沟崖', int(m.sum()))
def 左岸():
    """沟西边那块土（main，镇 -600～-352）。原来贴着三块大圆石头，左边和街底下的土接成一条笔直的竖缝，上头一道黑边。
    现在从街底下的土一层层过渡过来：越靠沟越背光；大石头换成一层嵌在土里的小卵石和几块碎的。坡的线、沟底的水不动。"""
    P = CL / '云/art/sand_town/逆光/陶瓦镇/sand_zhenxi/main.png'; o = S / '沟崖/sand_zhenxi/main.png'
    if not o.exists(): shutil.copy2(P, o)
    a = np.array(Image.open(o).convert('RGBA')); x0, y0, x1, y1 = -700, 390, 20, 680; sl = np.s_[y0:y1, x0 + 1960:1960]; w = sl[1].stop - sl[1].start; B = Board(x0, y0, w, y1 - y0); B.a[...] = a[sl]; X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; lab = KG.rgb2lab(B.a[..., :3])
    左 = lab[:, 40:112]; 行L = np.array([np.median(r[k], 0) if (k := ok[j, 40:112]).sum() > 20 else [np.nan] * 3 for j, r in enumerate(左)]); g = np.nonzero(~np.isnan(行L[:, 0]))[0]; 行L = np.stack([np.interp(np.arange(B.h), g, np.convolve(np.pad(行L[g, c], 4, 'edge'), np.ones(9) / 9, 'valid')) for c in range(3)], 1)
    坡 = np.interp(X, [-460, -360], [400, 550]); 底 = np.interp(X, [-372, -352], [574, 560]) + 2 * wave(X, 17, 6301); o_, w_, d_ = 土层.错(X, Y); 行 = np.floor((Y + .05 * X + 4 * wave(X, 41, 6302) + 1.3 * wave(X, 9, 6303)) / 7.); 伸 = 26 * (cellrand(行, 0 * 行, 6304) - .5) + 4 * wave(Y, 6, 6305)
    m = ok & (X > -598 + 伸) & (X < -352) & (Y > 坡 - 1) & ((Y > 408 + 2 * wave(X, 23, 6306)) | (X > -474)) & ((Y < 底) | (X < -500 + 伸) ) & (Y > np.where(X < -474, 408, 400))
    t = np.clip((X + 600 + .8 * 伸 - .10 * (Y - 408)) / 105, 0, 1); t = t * t * (3 - 2 * t); 近沟 = .292 - .030 * np.clip((Y - 420) / 130, 0, 1) - .012 * np.exp(-np.maximum(Y - 坡, 0) / 7.); 左L = np.interp(d_ + Y, np.arange(y0, y1), 行L[:, 0]); base = 左L * (1 - t) + 近沟 * t + 桥石.大面(X + 7900, Y + 780, o_, w_, d_, 1) * .7 * t
    崖石.rocks(B, m, base, (), .9, .040, 土='干'); q = KG.rgb2lab(B.a[m][:, :3]); T = np.array([.056, .036]); 行号 = np.clip((Y - y0)[m].astype(int), 0, B.h - 1); 目 = 行L[行号, 1:] * (1 - t[m])[:, None] + T * t[m][:, None]; q[:, 1:] += (目 - q[:, 1:]) * .75; q[:, 0] = np.maximum(np.round(q[:, 0] / .0125) * .0125, .20); B.a[m, :3] = KG.lab2rgb(q)
    # 露在土里的石头：小，三两块挤一处，不排队
    for x, y, r0, sd in ((-516, 470, 7, 1), (-505, 474, 4, 2), (-432, 508, 6, 3), (-447, 512, 4, 4), (-440, 503, 3, 5), (-548, 536, 5, 6), (-398, 541, 5, 7)):
        u, v = (X - x) / (r0 * 1.45), (Y - y - .2 * (X - x)) / r0; z = m & (np.abs(u) ** 2.6 + np.abs(v) ** 2.6 + .35 * bn(X, Y, 5, 4, 6310 + sd) < 1); L_ = KG.rgb2lab(B.a[..., :3])[..., 0]; 崖石.调(B, z, .315 + .030 * (v < -.35) - .030 * (v > .4) - .016 * (u > .45) - L_); 崖石.调(B, m & ~z & (np.roll(z, 2, 0) | np.roll(z, 1, 1)), -.030)
    assert (B.a[..., 3] == a[sl][..., 3]).all(); a[sl] = B.a; Image.fromarray(a).save(P); print('左岸', int(m.sum()))
def 沟底():
    """沟底和东岸底下那条土（main，镇 -520～110，560～680）。原来一条笔直的斜线把两种土切开，东边埋着一块圆滚滚的大石头，西边一排排黑道子。"""
    T = CL / '云/art/sand_town/逆光'; 块 = {'陶瓦镇/sand_zhenxi': (-1960, 0), '槐树下': (0, 0), '陶瓦镇/sand_tu_zhong': (0, 540)}; x0, y0, x1, y1 = -640, 500, 150, 680; B = Board(x0, y0, x1 - x0, y1 - y0); 存 = {}
    for k, (px, py) in 块.items():
        f, o = T / k / 'main.png', S / '沟崖' / k.split('/')[-1] / 'main.png'
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
        a = np.array(Image.open(f if px else o).convert('RGBA')); X0, X1 = max(px, x0), min(px + a.shape[1], x1); Y0, Y1 = max(py, y0), min(py + a.shape[0], y1); 格 = (np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0], np.s_[Y0 - py:Y1 - py, X0 - px:X1 - px]); 片 = a[格[1]]; 有 = 片[..., 3] > 0; B.a[格[0]][有] = 片[有]; 存[k] = (f, a, 格, 有)
    X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; 原 = B.a.copy(); 行 = np.floor((Y + .05 * X + 4 * wave(X, 41, 6321) + 1.3 * wave(X, 9, 6322)) / 7.); 伸 = 34 * (cellrand(行, 0 * 行, 6323) - .5) + 4 * wave(Y, 6, 6324)
    上 = np.interp(X, [-520, -380, -364, -124, -96, -60, 0, 40, 150], [566, 557, 562, 566, 569, 562, 540, 531, 528]) + 2.2 * wave(X, 29, 6325) + 1.1 * wave(X, 8, 6326); m = ok & (Y > 上) & (X > -505 + 伸) & (X < 96 + 伸)
    o_, w_, d_ = 土层.错(X, Y); d = Y - 上; 湿 = np.clip((X + 380) / 30, 0, 1) * np.clip((-90 - X) / 40, 0, 1); base = .268 - .022 * np.clip(d / 90, 0, 1) - .030 * 湿 * np.exp(-np.maximum(d, 0) / 9.) + 桥石.大面(X + 7900, Y + 780, o_, w_, d_, 1) * 1.2 + .7 * 土层.层(X, Y)[0]; 崖石.rocks(B, m, base, (), 1., .040, 土='干')
    q = KG.rgb2lab(B.a[m][:, :3]); q[:, 1:] += (np.stack([.052 - .003 * np.clip((X[m] + 40) / 90, 0, 1), .032 - .008 * np.clip((X[m] + 40) / 90, 0, 1)], 1) - q[:, 1:]) * .78; q[:, 0] = np.maximum(np.round(q[:, 0] / .0125) * .0125, .205); B.a[m, :3] = KG.lab2rgb(q)
    # 从前的老沟床：一层圆石子压在土里，东边断了；当年踩进泥里的半截坛子口
    for i in range(34):
        r = np.random.default_rng(6400 + i); x = -340 + 230 * r.beta(1.3, 1.1) ; y = 604 + 5 * math.sin(x / 47) + r.uniform(-3, 3.5); r0 = r.uniform(1.8, 4.6) * (.7 if r.uniform() < .4 else 1); u, v = (X - x) / (r0 * r.uniform(1.2, 1.7)), (Y - y) / r0; z = m & (np.abs(u) ** 2.4 + np.abs(v) ** 2.4 + .3 * bn(X, Y, 4, 3, 6330 + i) < 1); L_ = KG.rgb2lab(B.a[..., :3])[..., 0]; 崖石.调(B, z, .302 + r.uniform(-.018, .018) + .026 * (v < -.35) - .028 * (v > .4) - L_); 崖石.调(B, m & ~z & np.roll(z, 1, 0), -.026)
    土层.碎陶(B, m, ((-52, 612, 13, 5, .16, 6341), (28, 596, 9, 4, -.12, 6342)))
    assert (B.a[..., 3] == 原[..., 3]).all()
    for k, (f, a, 格, 有) in 存.items(): a[格[1]][有] = B.a[格[0]][有]; Image.fromarray(a).save(f)
    print('沟底', int(m.sum()))
if __name__ == '__main__': 画(); 左岸(); 沟底()
