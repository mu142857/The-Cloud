"""下水道的顶、石壁、地底下，和竖井两边的土。原来是三条平色带子。土用镇上那套土层，坐标统一成沟坐标，走到哪层都接得上；石壁是水冲出来的：横的水磨槽，从顶上淌下来的水痕，墙脚半埋的石头。
只改 凉沟/水道/水道_5_崖身.png 和 凉沟/沟底/5_崖身.png 两张里的平色，机关、窗、化石、鱼骨、井筒不碰。先跑 凉沟/出水道.py、出沟底.py，再跑这个；改前的留在 地面_新/打磨前/沟土/。"""
from 埋物 import *; import 崖石, 土层, shutil; from pathlib import Path; from PIL import ImageFilter
ART = Path(__file__).resolve().parents[3] / 'art/sand_town'; OLD = ART / '地面_新/打磨前/沟土'; 沟 = ART / '凉沟'
顶点 = [(0, 2146), (48, 2146), (62, 2138), (82, 2114), (108, 2102), (142, 2100), (170, 2110), (192, 2132), (214, 2145), (330, 2147), (430, 2139), (560, 2144), (690, 2132), (790, 2122), (880, 2128), (930, 2141), (1000, 2143)]      # 照 凉沟/水道.py
def 开(n, x0, y0):
    f = 沟 / n; o = OLD / n
    if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
    a = np.array(Image.open(o).convert('RGBA')); h, w = a.shape[:2]; B = Board(x0, y0, w, h); B.a[...] = a; return f, a, B, KG.rgb2lab(a[..., :3])
def 胀(m, n): return np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * n + 1))) > 0
def 东西(lab, ok, X, Y, 框, k=.017):
    """框里和框边上的底色差得多的才算东西，这样不会留下一个方框。"""
    no = np.zeros(ok.shape, bool)
    for x0, y0, x1, y1, 整 in 框:
        z = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
        if 整: no |= z; continue
        if 整 == 0 and x0 == 526: g_ = np.array(Image.fromarray(np.clip(lab[..., 0] * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(31))) / 255.; no |= 胀(z & (np.abs(lab[..., 0] - g_) > .022), 1); continue
        e = z & ((X < x0 + 5) | (X >= x1 - 5) | (Y < y0 + 5) | (Y >= y1 - 5)) & ok; c = np.median(lab[e], 0); no |= 胀(z & (np.sqrt(((lab - c) ** 2).sum(-1)) > k), 1)
    return no
def 土(X, Y, k=1.):
    """(明暗, 色相偏, 半明的大块)：土层斜一点走，大块照土层错开。"""
    y = (Y - 2150) * .8 + .08 * (X - 1000) - 12 * wave(X, 420, 9001); dv, dh = 土层.层(X, y, 9010); o, w, d = 土层.错(X, y, 9010); u = X - 1.3 * o - w - .55 * (Y + d); b = bn(u, Y + d, 170, 80, 9003); big = np.where(b > .30, .020, np.where(b > .16, .009, np.where(b < -.34, -.017, np.where(b < -.2, -.008, 0.)))); return (dv * np.where(dv > 0, .62, .95) + big) * k, dh
def 盖(B, m, lab, dL, da=0., db=0., lo=.13):
    L = np.round((lab[..., 0] + dL) / .0125) * .0125; q = lab.copy(); q[..., 0] = np.where(dL == 0, lab[..., 0], np.clip(L, lo, .80)); q[..., 1] += da; q[..., 2] += db; B.a[m, :3] = KG.lab2rgb(q[m])
def 水道():
    f, a, B, lab = 开('水道/水道_5_崖身.png', 0, 1984); X, Y = B.X, B.Y; ok = a[..., 3] > 0; no = 东西(lab, ok, X, Y, ((236, 2036, 336, 2102, 0), (364, 1994, 516, 2082, 0), (790, 2030, 890, 2098, 0), (708, 2080, 738, 2108, 0), (526, 1984, 652, 2130, 0), (440, 2130, 506, 2216, 0), (890, 2166, 1000, 2236, 1), (0, 1984, 52, 2580, 1)))
    tp0 = np.interp(X, *zip(*顶点)); g = lab[..., 1] < .001                                   # 顶的下沿：再啃一啃，有几处往下多垂一截
    顶_ = Y < tp0 + 1; 齿 = np.clip(bn(X, 0 * Y, 37, 9, 9021) - .05, 0, 1) * 15 * (X > 225) + 3 * wave(X, 11, 9022) * (X > 225) + 1.5 * wave(X, 4, 9023); 边 = np.round(tp0 + 齿 * np.clip((1000 - X) / 60, 0, 1) * np.clip(np.abs(X - 473) / 34 - .6, 0, 1)); 顶 = ok & (Y < 边) & ~no; 底 = ok & (Y >= 2290 + 2 * wave(X, 15, 9024)) & ~no; 墙 = ok & (Y >= 边) & (Y < 2246) & ~no & (X > 52)
    新垂 = 顶 & ~顶_; c = lab[np.clip((tp0 - 1984 - 9).astype(int), 0, 595), np.clip(X.astype(int), 0, 999)]; lab[新垂] = c[新垂]
    dv, dh = 土(X, Y); near = np.clip(1 - (边 - Y) / 26, 0, 1) * 顶; 顶d = dv * 1.1 - .018 * (near > .72 + .2 * bn(X, Y, 9, 5, 9025)) - .010 * (near > .35 + .3 * bn(X, Y, 19, 7, 9026)); 盖(B, 顶, lab, np.where(顶, 顶d, 0), .0, .004 * (dh > 1))
    盖(B, 底, lab, np.where(底, dv * 1.05, 0), .0, .004 * (dh > 1))
    # 石壁
    t = Y - 边; h = 2236 - 边; v = np.zeros(X.shape); u = X + 9 * wave(Y, 31, 9031)
    影 = 9 + 7 * bn(X, 0 * Y, 45, 9, 9032) + 3 * bn(X, Y, 11, 5, 9033); v -= .040 * (t < 影) + .022 * ((t >= 影) & (t < 影 * 1.9 + 3))      # 顶压下来的影子
    for y, k, sd in ((2168, .8, 9041), (2183, 1., 9043), (2196, .7, 9045), (2211, 1., 9047)):      # 水磨槽：上沿一条影，下沿托着一点光，断断续续，宽窄不一
        c = y + 4.5 * wave(X, 160, sd) + 2 * wave(X, 43, sd + 1) + .8 * wave(X, 9, sd + 2); on = np.clip(.45 + 1.5 * bn(X, 0 * Y + y, 88, 9, sd + 3), 0, 1); hh = (2.5 + 6.5 * on) * (1 + .3 * bn(X, 0 * Y, 21, 9, sd + 4)); d = Y - c; i = on > .30; v += k * (i * (-.026 * ((d >= 0) & (d < hh * .42)) - .012 * ((d >= hh * .42) & (d < hh)) + .020 * ((d >= hh) & (d < hh + 2)) + .010 * ((d < 0) & (d > -2))))
    b = bn(u + .5 * Y, Y, 120, 52, 9051); v += .016 * (b > .26) - .013 * (b < -.28) + .007 * ((b > .12) & (b <= .26))
    苔a = np.zeros(X.shape)
    for x, w, n, k, sd in ((262, 9, .95, -1, 9061), (344, 14, .6, 1, 9063), (398, 6, .8, -1, 9065), (556, 17, .92, 1, 9067), (596, 7, .55, -1, 9069), (668, 10, 1., -1, 9071), (742, 20, .7, 1, 9073), (818, 8, .9, -1, 9075), (868, 12, .8, 1, 9077)):      # 水痕：黑的是还在渗的，浅的是干了的碱
        s = t / h; ww = w * (1 - .55 * np.clip(s / n, 0, 1)) * (1 + .5 * bn(X * .2, Y, 9, 11, sd)); q = (np.abs(X - x - 3 * wave(Y, 37, sd + 1)) < ww * (.55 + .45 * (bn(X, Y * .12, 3.2, 9, sd + 1) + .5))) & (t > 0) & (s < n * (.8 + .35 * bn(X, 0 * Y, 4, 9, sd + 2))); v += q * (-.024 if k < 0 else .017); 苔a += q * (k < 0) * (s < .5)
    脚 = np.clip((Y - 2214 - 5 * bn(X, 0 * Y, 33, 9, 9081) - 2 * wave(X, 7, 9082)) / 22, 0, 1); v -= .012 * (脚 > .1); lamp = np.clip((X - 170) / 90, .25, 1)
    盖(B, 墙, lab, np.where(墙, v * lamp, 0), -.012 * np.clip(苔a, 0, 1), .006 * np.clip(苔a, 0, 1))
    # 墙脚：几堆半埋的石头，大小差得开
    for x, w, hh, sd, fl in ((286, 26, 13, 9101, 1), (306, 15, 8, 9102, -1), (424, 36, 17, 9103, 1), (452, 17, 9, 9104, 1), (400, 13, 7, 9105, -1), (610, 21, 10, 9106, -1), (700, 42, 20, 9107, 1), (734, 24, 12, 9108, -1), (672, 18, 9, 9109, 1), (756, 11, 6, 9110, 1), (846, 24, 11, 9111, -1)):
        k0 = B.a.copy(); 崖石.块(B, 墙 | (Y < 2242) & ok & ~no, x, 2238 - (x > 700) * 3, w, hh, sd, .315, .62, None, fl); q = (np.abs(B.a.astype(int) - k0.astype(int)).sum(-1) > 0); n = KG.rgb2lab(B.a[q][:, :3]); c = lab[q]; n[:, 1] = c[:, 1] * .75 + n[:, 1] * .25; n[:, 2] = c[:, 2] * .8 + n[:, 2] * .2; 青 = (Y[q] > 2231 + 2 * wave(X[q], 5, 9112)) | (n[:, 0] > .335) & (bn(X, Y, 9, 5, 9113)[q] > .2); n[:, 1] -= .014 * 青; n[:, 0] = np.round(n[:, 0] / .0125) * .0125; B.a[q, :3] = KG.lab2rgb(n)
    B.a[..., 3] = a[..., 3]; B.a[no] = a[no]; Image.fromarray(B.a).save(f); return B.a
def 沟底():
    f, a, B, lab = 开('沟底/5_崖身.png', 1000, 2080); X, Y = B.X, B.Y; ok = a[..., 3] > 0; x, y = X - 1000, Y - 2080; from PIL import ImageDraw
    im = Image.new('L', (B.w, B.h)); dr = ImageDraw.Draw(im); dr.polygon([(0, 207), (300, 207), (600, 216), (925, 224), (880, 300), (790, 392), (690, 478), (612, 530), (585, 640), (400, 625), (330, 605), (600, 742), (0, 742)], fill=255); dr.rectangle((0, 742, 640, 1072), fill=255); dr.rectangle((0, 792, 1025, 1072), fill=255); m = (np.array(im) > 0) & ok
    med = np.array(Image.fromarray(np.clip(lab[..., 0] * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(25))) / 255.; 绿 = lab[..., 1] < -.004; no = 胀(np.abs(lab[..., 0] - med) > .056, 1) | 胀(绿, 2) | (lab[..., 0] < .195)
    no |= 东西(lab, ok, X, Y, ((1036, 2535, 1138, 2648, 0), (1236, 2450, 1524, 2570, 0))) | (x > 325) & (x < 640) & (y > 525) & (y < 640) | (x > 185) & (x < 640) & (y > 585) & (y < 745); m &= ~no
    dv, dh = 土(X, Y); 糊 = lambda v, k: np.array(Image.fromarray(np.clip(v * k + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(25)).filter(ImageFilter.GaussianBlur(9))).astype(float) - 128.
    for i_, k_ in ((0, 250.), (1, 900.), (2, 900.)): lab[..., i_] = np.where(m, np.round((糊(lab[..., i_] - (.28 if i_ == 0 else 0), k_)) / k_ / .002) * .002 + (.28 if i_ == 0 else 0), lab[..., i_])
    dv = dv + .010 * (bn(X, Y, 23, 7, 9201) > .38) - .009 * (bn(X, Y, 29, 8, 9203) < -.40); 近 = np.clip(1 - np.abs(x - np.interp(y, [150, 300, 430, 600], [90, 150, 205, 215])) / 170, 0, 1) * (y < 620)      # 井边的土迎着一点井里的光
    盖(B, m, lab, np.where(m, dv * np.where(dv < 0, 1.75, 1.5) + .012 * np.ceil(近 * 2) / 2 + 1e-6, 0), .004 * (dh > 1), .007 * (dh > 1)); B.a[..., 3] = a[..., 3]; B.a[no] = a[no]; Image.fromarray(B.a).save(f); return B.a
if __name__ == '__main__': 水道(); 沟底(); print('画了')
