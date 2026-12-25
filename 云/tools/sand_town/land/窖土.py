"""集市水窖拱顶上面的土、窖水底下的土（集市坐标 9336～10640，sand_ji_x2、x3 的 main）。原来是一条条平条纹，桥墩的脚像一堆方砖贴在上头。
换成和桥身底下同一套土层（土='桥'）：从河床往下一层压一层，层在桥墩脚边上让石头压得往下弯；桥墩的脚按桥身的砌法重排，越靠边越让土盖住，掉了的几块滚在旁边土里。拱圈上头一层砌拱时填的碎砖土。井筒、拱、水、斜道、走的线都不动。从 地面_新/打磨前/窖土/ 的原样重画。"""
from 埋物 import *; import shutil, 崖石, 土层, 桥石, 集桥 as Q, 集细; from 集桥 import PIERS, ground, cave; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; T = CL / '云/art/sand_town/逆光/集市'; S = CL / '云/art/sand_town/地面_新/打磨前/窖土'; 块 = {'sand_ji_x2': 8630, 'sand_ji_x3': 9655}; TOP = 880; x0, y0, x1, y1 = 9060, 1400, 10740, 1790
def 画():
    B = Board(x0, y0, x1 - x0, y1 - y0); 存 = {}
    for k, px in 块.items():
        f, o = T / k / 'main.png', S / k / 'main.png'
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
        a = np.array(Image.open(o).convert('RGBA')); X0, X1 = max(px, x0), min(px + a.shape[1], x1); 格 = (np.s_[0:y1 - y0, X0 - x0:X1 - x0], np.s_[y0 - TOP:y1 - TOP, X0 - px:X1 - px]); 片 = a[格[1]]; 有 = 片[..., 3] > 0; B.a[格[0]][:片.shape[0]][有] = 片[有]; 存[k] = (f, a, 格, 有)
    X, Y = B.X, B.Y; xs = B.xs; ok = B.a[..., 3] > 0; 原 = B.a.copy(); lab = KG.rgb2lab(B.a[..., :3]); room, ct, cf = cave(X, Y); 近 = grow(room, 3); bed = np.round(ground(xs)); 绿 = ok & (lab[..., 1] < .004) & (Y > cf[None]); 
    # 河床晒着的那层到哪儿为止：每列往下找最后一格亮的
    暗 = ok & (lab[..., 0] < .385); 连 = 暗.copy()
    for n in range(1, 9): 连[:-n] &= 暗[n:]
    连 &= (Y > bed[None] + 16); 末 = np.where(连.any(0), y0 + np.argmax(连, 0), np.nan).astype(float); 坏 = np.isnan(末) | (np.abs(xs - 9450) < 24) | (np.abs(xs - 9900) < 24) | (末 > bed + 58) | ((xs > 10420) & (xs < 10640)); 末 = np.interp(xs, xs[~坏], 末[~坏]); 末 = np.array([np.median(末[max(0, i - 26):i + 27]) for i in range(B.w)]) - 3; 上 = 末 + 4 + 1.5 * wave(xs, 17, 6501)
    界 = 9322 + 60 * (cellrand(np.floor((Y + .1 * X + 3 * wave(X, 17, 6592)) / 7), 0 * Y, 6593) - .5) * (Y > 1650)
    斜 = xs > 10318; 边 = np.where(斜, np.interp(xs, [10318, 10600], [1500, 1440]), 0); 拱 = np.where((xs > 9336) & (xs < 10330), 集细.crown(xs), 1800); m = ok & (Y > 上[None]) & ~近 & ((Y < cf[None] - 8) | (X < 界)) & (X > 9104 + 80 * (cellrand(np.floor((Y + 3 * wave(X, 21, 6590)) / 8), 0 * Y, 6591) - .5)) & (X < 10760) & ~((X < 10335) & (Y > 拱[None] - 14)); 右 = ok & (Y > 上[None]) & (X > 10334) & (X < 10662 + 140 * (cellrand(np.floor((Y + 3 * wave(X, 21, 6502)) / 8), 0 * Y, 6503) - .5)) & ~近 & (Y < 1640 + 2 * wave(X, 19, 6504)); m = m & (X < 10335) | 右
    # 石头压着土：靠近桥墩脚，层往下弯
    弯 = 0.
    for x, w in PIERS[1:4]: 弯 = 弯 + 9 * np.exp(-((X - x) / (w / 2 + 34)) ** 2) * np.clip((Y - 上[None]) / 60, 0, 1)
    U, V = X - 7900, Y - 950 - 弯; o_, w_, d_ = 土层.错(U, V, 6150); d = Y - 上[None]; 顶 = 拱[None] - Y
    base = .330 - .030 * np.clip(d / 100, 0, 1) - .035 * np.exp(-np.maximum(d, 0) / 7.) + 桥石.大面(X, Y - 弯, o_, w_, d_, 1) * 1.1 + 土层.层(U, V, 6150)[0] * .5
    崖石.rocks(B, m, base, (), 1., .040, 土='桥'); q = KG.rgb2lab(B.a[m][:, :3]); q[:, 1:] += (np.array([.041, .040]) - q[:, 1:]) * .7; q[:, 0] = np.maximum(np.round(q[:, 0] / .0125) * .0125, .215); B.a[m, :3] = KG.lab2rgb(q)
    # 拱圈上头填的碎砖土：贴着拱走，薄厚不一，两跨之间积得厚
    厚 = 5 + 4 * bn(X, 0 * Y, 31, 9, 6504) + 3 * wave(X, 13, 6505); 填 = m & (X < 10320) & (顶 < 厚 + 20) & (X < 10320); e, t, _ = 桥石.碎芯(X, Y, 6506); L_ = lambda: KG.rgb2lab(B.a[..., :3])[..., 0]; 崖石.调(B, 填 & (e > 2.2) & (t > .45), .012 + .026 * (t[填 & (e > 2.2) & (t > .45)] - .5) if False else .016); 崖石.调(B, 填 & (e <= 1.1), -.020); 崖石.调(B, m & (顶 >= 厚 + 20) & (顶 < 厚 + 22) & (bn(X, 0 * Y, 23, 9, 6507) > -.1), -.016)
    # 桥墩的脚
    for k, (x, w) in enumerate(PIERS[1:4]):
        yt = float(np.interp(x, xs, 上)) - 2; u = X - x; h = Y - yt; M = 桥石.大(X + 173. * k, Y + 1.6 * wave(X, 53, 6510 + k), gap=(.8, 2.4), rad=(3., 7.5), rough=1.5); hw = w / 2 + 2 + .20 * np.clip(M.cy - yt, 0, 99) + 13 * (M.R(61) - .5); 在 = (np.abs(M.cx - 173. * k - x) < hw) & (M.cy - yt < 94 - .5 * np.abs(M.cx - 173. * k - x) + 12 * (M.R(62) - .5)) & ~((M.R(63) > .88) & (np.abs(M.cx - 173. * k - x) > w * .28))
        z = m & 在 & (M.d > 0) & (h > 2 * wave(X, 9, 6520 + k)); 缝 = m & 在 & ~z & (h > 0); 淹 = np.clip((np.abs(u) - w * .30) / 26, 0, 1) + np.clip((h - 58) / 46, 0, 1); z &= bn(X, Y, 13, 8, 6530 + k) > -.62 + .55 * 淹 - .9 * (M.d > 7)
        L0 = .345 - .022 * np.clip(h / 90, 0, 1) - .020 * np.clip(淹, 0, 1); l = L0 + 桥石.石光(M, X, Y, np.full(X.shape, .55), 1.) - .012; 崖石.调(B, 缝, -.030); 崖石.调(B, z, l - L_()); q = KG.rgb2lab(B.a[z][:, :3]); q[:, 1] += (.034 - q[:, 1]) * .7; q[:, 2] += (.040 - q[:, 2]) * .7; B.a[z, :3] = KG.lab2rgb(q); 影 = m & ~z & ~缝 & (np.roll(z, 2, 0) | np.roll(np.roll(z, 2, 0), 3, 1)); 崖石.调(B, 影, -.026)
    # 掉在土里的几块、一截断陶管、一把碎陶
    for i, (x, y, r0, ax) in enumerate(((9634, 1522, 9, 1.6), (9652, 1530, 5, 1.3), (9828, 1510, 7, 1.7), (10136, 1528, 6, 1.4), (10336, 1470, 6, 1.4), (10592, 1530, 7, 1.6), (10604, 1537, 4, 1.3), (10520, 1604, 6, 1.5), (10648, 1588, 5, 1.4))):
        u, v = (X - x) / (r0 * ax), (Y - y - .12 * (X - x)) / r0; z = m & (np.abs(u) ** 3 + np.abs(v) ** 3 + .4 * bn(X, Y, 6, 5, 6540 + i) < 1); 崖石.调(B, z, .325 + .026 * (v < -.45) - .028 * (v > .45) - .014 * (u > .4) - L_()); 崖石.调(B, m & ~z & (np.roll(z, 2, 0) | np.roll(z, 1, 1)), -.028)
    土层.碎陶(B, m, ((10566, 1566, 9, 4, .1, 6554), (9556, 1500, 10, 4.6, .14, 6551), (9986, 1488, 9, 4, -.2, 6552), (10006, 1492, 6, 3.4, .3, 6553)))
    # 水底下的土：只露三十来格，两三层就够，近水那线潮
    底 = np.where(绿.any(0), y0 + B.h - 1 - np.argmax(绿[::-1], 0), np.nan); g = ~np.isnan(底)
    if g.any():
        底 = np.interp(xs, xs[g], 底[g]); lo = ok & (Y > 底[None] + 4 + 1.2 * wave(X, 13, 6560)) & ~绿 & (X >= 界) & (X < 10662 + 140 * (cellrand(np.floor((Y + 3 * wave(X, 21, 6502)) / 8), 0 * Y, 6503) - .5)) & (Y > np.where(X < 10335, cf[None] + 16, 1646 + 2 * wave(X, 19, 6504))) & ~近; o_, w_, d_ = 土层.错(U + 400, Y - 1000, 6150); dd = Y - 底[None]; base = .290 - .030 * np.exp(-np.maximum(dd - 4, 0) / 6.) - .02 * np.clip(dd / 90, 0, 1) + 桥石.大面(X + 300, Y, o_, w_, d_, 1) * 1.5 + 土层.层(U + 400, Y - 1000, 6150)[0] * 1.2; 崖石.rocks(B, lo, base, (), 1., .040, 土='桥'); q = KG.rgb2lab(B.a[lo][:, :3]); q[:, 1:] += (np.array([.042, .036]) - q[:, 1:]) * .7; q[:, 0] = np.maximum(np.round(q[:, 0] / .0125) * .0125, .205); B.a[lo, :3] = KG.lab2rgb(q)
    # 斜道的墙：原来一片平的粉褐。土层从墙里穿过去，淡；镐刨的道子顺着往上走；顶不再是一条斜直线
    rf = (Q.at(Q.PIT, xs) - 66 + 2.5 * wave(xs, 40, 1822) + 1.2 * wave(xs, 9, 1823))[None]; 墙 = ok & room & (X > 10340) & (X < 10600) & (Y < cf[None] - 1); 崖石.调(B, 墙, (np.round((土层.层(U, V, 6150)[0] * .9 + 桥石.大面(X, Y, *土层.错(U, V, 6150), 1) * .9) / .0125) * .0125)); dr = Y - rf; k = np.floor((X + .35 * Y) / 9); 道 = 墙 & (np.mod(X + .35 * Y, 9) < 1.2) & (dr > 6 + 22 * cellrand(k, 0 * k, 6571)) & (dr < 14 + 34 * cellrand(k, 0 * k, 6572)) & (cellrand(k, 0 * k, 6573) > .45); 崖石.调(B, 道, -.022); 崖石.调(B, 墙 & np.roll(道, 1, 1) & ~道, .014)
    牙 = 1 + 6 * cellrand(np.floor((X + 3 * wave(Y, 7, 6574)) / 13), 0 * X, 6575); z = 墙 & (dr < 牙); 崖石.调(B, z, .262 - L_()); 崖石.调(B, 墙 & (dr >= 牙) & (dr < 牙 + 4), -.024)
    assert (B.a[..., 3] == 原[..., 3]).all()
    for k, (f, a, 格, 有) in 存.items(): a[格[1]][有] = B.a[格[0]][:有.shape[0]][有]; Image.fromarray(a).save(f)
    print('窖土', int(m.sum()), int(lo.sum()))
if __name__ == '__main__': 画()
