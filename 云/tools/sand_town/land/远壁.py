"""竖井左边那面远壁（凉沟/远景/4_近崖.png 左下角）：原来是横条的大平块。压成三道往后退的崖影：越靠里越暗，每道崖脸顺着斜土层，边上搭一点藤影，没有亮边。跑：python3 -B 远壁.py"""
from 埋物 import *; import shutil; from 沟土 import 涂, 胀, 土; from pathlib import Path; from PIL import ImageFilter
ART = Path(__file__).resolve().parents[3] / 'art/sand_town'; F = ART / '凉沟/远景/4_近崖.png'; OLD = ART / '地面_新/打磨前/远壁/4_近崖.png'
def 画():
    if not OLD.exists(): OLD.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(F, OLD)
    a = np.array(Image.open(OLD).convert('RGBA')); y0, h, w = 1760, 230, 215; B = Board(0, y0, w, h); B.a[...] = a[y0:y0 + h, :w]; X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; lab = KG.rgb2lab(B.a[..., :3])
    草 = 胀(ok & (lab[..., 1] < -.034), 1); 圈 = ok & ~草 & (Y > 1778 + 14 * bn(X, Y, 37, 13, 9701) + 6 * bn(X, Y, 11, 7, 9702)) & (Y < 1972 + 16 * bn(X, Y, 41, 13, 9703)); med = np.median(lab[圈], 0)
    岩 = lambda pts, sd: np.interp(Y, *zip(*[(q, p) for p, q in pts])) + 5 * bn(X * .2, Y, 9, 15, sd) + 1.8 * wave(Y, 8, sd + 1) + .9 * wave(Y, 3.6, sd + 2)
    e1 = 岩([(150, 1760), (156, 1782), (147, 1790), (150, 1812), (163, 1824), (158, 1846), (140, 1868), (121, 1884), (112, 1930), (128, 1990)], 9710); e2 = 岩([(184, 1760), (176, 1776), (180, 1798), (186, 1804), (178, 1822), (181, 1850), (166, 1862), (153, 1900), (166, 1990)], 9720); e3 = 岩([(207, 1760), (203, 1784), (209, 1792), (201, 1812), (204, 1834), (192, 1850), (180, 1876), (187, 1990)], 9730)
    道 = (X > e1).astype(int) + (X > e2) + (X > e3); L = np.array([-.044, -.012, .020, .046])[道] + med[0]; dv, dh = 土(X * .8 + 道 * 37, Y * .8 + 道 * 19); q = np.zeros(X.shape + (3,)) + med; big = bn(X - .8 * Y, Y, 47, 19, 9740); q[..., 0] = L + .42 * dv + np.where(big > .22, .009, np.where(big < -.24, -.009, 0))
    for e in (e1, e2, e3): d = X - e; q[..., 0] -= .030 * ((d > 0) & (d < 6 + 4 * bn(X, Y, 9, 13, 9741))) + .014 * ((d >= 6) & (d < 15 + 7 * bn(X, Y, 11, 17, 9742))); q[..., 0] += .012 * ((d < 0) & (d > -5 - 3 * bn(X, Y, 9, 11, 9743)))
    q[..., 0] = np.maximum(q[..., 0], .205); 涂(B, 圈, q, .19)
    r = np.random.default_rng(9750)      # 藤影：从崖沿上搭下来几绺，有长有短，叶子稀；比崖暗一点就够
    for e, x0, yt, ln, sd in ((e2, -3, 1800, 34, 1), (e2, -9, 1806, 17, 2), (e1, -3, 1788, 46, 3), (e1, -8, 1794, 21, 4), (e3, -4, 1790, 15, 5)):
        c = np.interp(yt, Y[:, 0], e[:, 0]) + x0 + 2.4 * wave(Y, 17, 9760 + sd) + .8 * wave(Y, 6, 9770 + sd); q[..., 0] = np.maximum(q[..., 0] * 0 + med[0] - .046, .19); q[..., 1] = med[1] - .010; q[..., 2] = med[2]; m = 圈 & (np.abs(X - c) < .6) & (Y > yt - 2) & (Y < yt + ln); t = yt + r.uniform(1, 5); 边 = 1
        while t < yt + ln + 1:
            k = 1 - .55 * (t - yt) / ln; cx = np.interp(t, Y[:, 0], c[:, 0]) + 边 * 2.6 * k; u, v = (X - cx) * 边, Y - t; m |= 圈 & (u > -2.6 * k) & (u < 2.8 * k) & (np.abs(v - .45 * u) < 1.9 * k * (1 - np.abs(u) / (3.4 * k))); 边 = -边 if r.random() < .8 else 边; t += r.uniform(3.4, 8.5)
        涂(B, m, q, .18)
    o = a[y0:y0 + h, :w]; al = o[..., 3].copy(); o[圈] = B.a[圈]; o[..., 3] = al; Image.fromarray(a).save(F); print('远壁', int(圈.sum()))
if __name__ == '__main__': 画()
