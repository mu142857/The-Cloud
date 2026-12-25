"""赶集路底下埋的四样大东西，隔大半屏一样，从西到东：压扁的碎陶片层（靠土坑那头，中间断开错位半层）、绕着大石头的枯树根、埋了的旧窑、塌掉的旧地道。
游戏里镜头跟着人走：站在路上，路面以下只露 46 格；站在土坑底下，能看到东边 3900 以内、420～690 这一片。所以碎陶层、树根、旧窑放在这两处看得见的地方。
都跟着土层一起压弯，明暗只比土高一档，不抢路面。在 磨土.py 赶 之后跑，从 地面_新/打磨前/赶物前/ 的原样重画。坐标用镇上的。
旧地道往下正对暗渠东段那堆塌土（暗渠 x + 640 = 镇 x）：塌土堆在暗渠 4170～4310，地道塌的那头在镇 4850～4950。"""
from 埋物 import *; import shutil, 崖石; from 沟土 import 涂, 胀; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; LIT = CL / '云/art/sand_town/逆光/陶瓦镇'; OLD = CL / '云/art/sand_town/地面_新/打磨前/赶物前'; P = {'sand_tukeng': (3100, 220), 'sand_ganji': (4040, 40)}; x0, y0, x1, y1 = 3600, 430, 5240, 780
def S(X): u = X + 1960. - 7900; return .045 * u + 8 * wave(u, 211, 6150) + 3.4 * wave(u, 67, 6151)      # 这一列的土层比平的高多少（和 土层.层 同一把尺）
def 管(B, m, pts, r0, r1, sd, l=.355, a=.034, b=.034):
    """一条根或一根木头：照着折点走，粗的那头 r0，细的那头 r1；左上接光，右下背光，皮上几道顺着长的裂。"""
    X, Y = B.X, B.Y; p = np.array(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = int(s[-1] * 1.5) + 2; t = np.linspace(0, s[-1], n); px = np.interp(t, s, p[:, 0]) + 1.6 * wave(t, 17, sd) + .8 * wave(t, 7, sd + 1); py = np.interp(t, s, p[:, 1]) + 1.2 * wave(t, 19, sd + 2); rr = r0 + (r1 - r0) * (t / s[-1]) ** .8 + .5 * wave(t, 11, sd + 3)
    best = np.full(X.shape, 9.); hi = np.zeros(X.shape); al_ = np.zeros(X.shape)
    for i in range(n):
        j = min(i + 1, n - 1); k = max(i - 1, 0); dx, dy = px[j] - px[k], py[j] - py[k]; L_ = math.hypot(dx, dy) or 1; R = max(rr[i], .55); a0, a1, b0, b1 = int(max(px[i] - R - 2 - B.x0, 0)), int(max(px[i] + R + 3 - B.x0, 0)), int(max(py[i] - R - 2 - B.y0, 0)), int(max(py[i] + R + 3 - B.y0, 0)); sl = (slice(b0, b1), slice(a0, a1)); ex, ey = X[sl] - px[i], Y[sl] - py[i]; d = np.hypot(ex, ey) / R; k = d < best[sl]; v = (ex * -dy + ey * dx) / L_ / R; v = v * (1 if dy * .45 - dx * .9 > 0 else 1); nl = (-ex * .75 - ey * .65) / R; best[sl] = np.where(k, d, best[sl]); hi[sl] = np.where(k, nl, hi[sl]); al_[sl] = np.where(k, t[i], al_[sl])
    q = m & (best <= 1); o = np.zeros(X.shape + (3,)); 皮 = bn(al_ * .35, hi * 4 + 9, 4, 1.6, sd + 5) > .35; o[..., 0] = l + np.where(hi > .45, .045, np.where(hi > -.1, .008, np.where(hi > -.55, -.030, -.055))) - .022 * (皮 & (best < .8)) - .02 * (bn(X, Y, 23, 23, sd + 6) < -.2); o[..., 1], o[..., 2] = a, b; 涂(B, q, o, .17); 崖石.调(B, m & ~q & (np.roll(q, 1, 0) | np.roll(q, 1, 1)), -.026); return q
def 弯(B, m, cx, cy, w, h, k):
    """东西埋着，土层从它上头拱过去、在底下兜回来。"""
    X, Y = B.X, B.Y; u, v = (X - cx) / w, (Y - cy) / h; g = k * np.exp(-u * u) * np.sign(v) * np.minimum(np.abs(v) * 2.2, 1) * np.exp(-np.maximum(np.abs(v) - 1, 0) ** 2 * 1.6); sy = np.clip(np.round(Y - g - B.y0).astype(int), 0, X.shape[0] - 1); jj, ii = np.nonzero(m & (np.abs(g) > .5)); src = B.a.copy(); ok = m[sy[jj, ii], ii]; B.a[jj[ok], ii[ok], :3] = src[sy[jj, ii], ii][ok][:, :3]
def 陶层(B, m, a, b, y, 断, 落, sd):
    """压扁的碎陶：一层摔碎了又压平的罐子。大片小片叠着，都顺着土层躺；断口右边整个沉下去半层。"""
    X, Y = B.X, B.Y; xf = 断 + .30 * (Y - y) + 5 * wave(Y, 23, sd) + 1.5 * wave(Y, 7, sd + 3); 右 = X > xf
    k = np.where(右, 落 * np.exp(-(X - xf) / 80) * np.exp(-((Y - y) / 34) ** 2), 0); jj, ii = np.nonzero(m & (k > .5)); sy = np.clip(np.round(Y[jj, ii] - k[jj, ii] - B.y0).astype(int), 0, X.shape[0] - 1); src = B.a.copy(); z = m[sy, ii]; B.a[jj[z], ii[z], :3] = src[sy[z], ii[z], :3]      # 断口右边的土也跟着沉
    V = Y + S(X) - S(np.array(float(断))) - y - 落 * 右; r = np.random.default_rng(sd); 厚 = 6.5 * np.clip(np.minimum(X - a, b - X) / 46, 0, 1) ** .6 + 1.4 * wave(X, 31, sd + 1); o = soil(B); done = np.zeros(X.shape, bool)
    崖石.调(B, m & (V > 厚) & (V < 厚 + 3 + 1.5 * wave(X, 13, sd + 2)) & (厚 > 1.5), -.022)
    for row in range(4):
        x = a + r.uniform(0, 14) - 6 * row
        while x < b:
            n = r.uniform(11, 34); g = r.uniform(1.5, 7) + 9 * (r.random() < .18); c = x + n / 2; H = r.uniform(3.0, 4.6); 拱 = r.choice([-1, 1]) * r.uniform(.6, 2.2); yc = -5.4 + 3.6 * row + r.uniform(-.8, .8); u = (X - c) / (n / 2); t = V - yc + 拱 * (1 - u * u) + r.uniform(-.10, .10) * (X - c); q = m & (np.abs(u) < 1 - .10 * np.abs(t) * r.uniform(-1, 1)) & (np.abs(t) < H / 2) & (np.abs(V) < 厚) & (np.abs(X - xf) > 1.6); 色 = r.random(); o[q] = np.stack([.335 + .030 * r.random() + np.where(t < -H / 2 + 1.1, .050, np.where(t > H / 2 - 1.2, -.045, 0)) - .018 * (bn(X, Y, 9, 5, sd + 9) > .3), np.full(X.shape, .040 if 色 < .7 else .022), np.full(X.shape, .042 if 色 < .7 else .036)], -1)[q]; done |= q; x += n + g
    # 认得出是罐子：断口左边一只压瘪的碗扣着，右边一截罐口立着
    for cx, cy_, w, h, 翻 in ((断 - 44, 1, 19, 11, 1), (断 + 38, 1 + 落, 13, 12, 0)):
        U = (X - cx) / w; W = Y + S(X) - S(np.array(float(断))) - y - cy_; q = m & (np.abs(U) < 1) & ((W > -h * np.sqrt(np.clip(1 - U * U, 0, 1))) & (W < 1.5) if 翻 else (W > -h) & (W < 2) & (np.abs(U) < .62 + .38 * np.clip((W + h * .55) / (h * .6), 0, 1) + .22 * (W < -h + 2.6))); n = -(U * .7) - W / h * .6 - .45; ln = np.where(n > .35, .05, np.where(n > -.1, .015, np.where(n > -.5, -.02, -.05))); 纹 = np.abs(np.mod(W + 1.2 * U * U, 5) - 2) < .6; o[q] = np.stack([.36 + ln - .03 * 纹, np.full(X.shape, .042), np.full(X.shape, .046)], -1)[q]; done |= q; 崖石.调(B, m & ~q & np.roll(q, -1, 0), -.03)
    if '-v' in sys.argv: print([(int(c + x0), int(厚[60, c] * 10), int(m[90:130, c].sum()), int(done[:, c].sum())) for c in range(212, 330, 10)])
    涂(B, done, o, .17); 裂 = m & (np.abs(X - xf) < 1.1 + .6 * bn(X, Y, 7, 7, sd + 4)) & (np.abs(Y - y) < 27 + 9 * wave(X, 5, sd + 5)); 崖石.调(B, 裂, -.055); 崖石.调(B, m & np.roll(裂, 2, 1) & ~裂 & (bn(X, Y, 5, 9, sd + 6) > -.2), .018)
def soil(B): return KG.rgb2lab(B.a[..., :3]).copy()
def 树根(B, m, x, y):
    lab = soil(B); 弯(B, m, x + 4, y + 70, 62, 30, 7); g = soil(B); g[..., 0] = .315; g[..., 1:] = (.030, .032)
    X, Y = B.X, B.Y; cx, cy = x + 5, y + 68; r = np.hypot((X - cx) / 47, (Y - cy) / 30); th = np.arctan2((Y - cy) / 30, (X - cx) / 47); 石 = m & (r < 1 + .07 * np.sin(2 * th + 1.2) + .05 * np.sin(3 * th + .4) + .05 * bn(X, Y, 15, 13, 7101) + .03 * bn(X, Y, 5, 5, 7104))
    # 大石头自己也是一层层压出来的：斜着的岩层，掉过几大片，剩下几个面
    U = Y + .22 * X + 2.5 * bn(X, Y, 25, 11, 7105); ly = np.floor(U / 9 + .5 * wave(U, 23, 7106)); 面 = -.55 * (X - cx) / 47 - .80 * (Y - cy) / 30 + .45 * bn(X + 9 * ly, Y, 27, 21, 7107); g[..., 0] = .292 + np.where(面 > .55, .050, np.where(面 > .2, .026, np.where(面 > -.2, .004, np.where(面 > -.55, -.022, -.042)))) + .010 * (cellrand(ly, 0 * ly, 7108) - .5) - .022 * ((np.mod(U / 9 + .5 * wave(U, 23, 7106), 1) < .14) & (bn(X, Y, 19, 7, 7109) > -.15)); g[..., 1:] = (.038, .034); 涂(B, 石, g, .17); 崖石.调(B, m & ~石 & (np.roll(石, 1, 0) | np.roll(石, 2, 0) | np.roll(石, 1, 1)), -.03); 崖石.裂(B, 石, ((x + 26, y + 42), (x + 20, y + 64), (x + 30, y + 86)), 2.0, 7102, 1)
    K = [([(x - 5, y - 4), (x - 12, y + 17), (x - 34, y + 38), (x - 52, y + 56), (x - 48, y + 78), (x - 60, y + 101)], 6.0, 1.2), ([(x + 3, y - 4), (x + 4, y + 19), (x + 12, y + 40), (x + 40, y + 50), (x + 56, y + 67), (x + 50, y + 88), (x + 62, y + 102)], 6.6, 1.1), ([(x - 1, y), (x - 4, y + 22), (x - 6, y + 40), (x - 18, y + 52), (x - 20, y + 72), (x - 14, y + 90)], 4.6, .8),
         ([(x + 7, y + 6), (x + 34, y + 19), (x + 70, y + 26), (x + 104, y + 37)], 3.6, .6), ([(x - 10, y + 12), (x - 44, y + 20), (x - 78, y + 22), (x - 100, y + 33)], 3.4, .6), ([(x - 36, y + 41), (x - 66, y + 50), (x - 84, y + 65)], 2.4, .5), ([(x + 42, y + 51), (x + 74, y + 56), (x + 92, y + 73)], 2.4, .5), ([(x + 13, y + 40), (x + 24, y + 54), (x + 21, y + 68)], 2.2, .5), ([(x + 70, y + 26), (x + 84, y + 42)], 1.6, .5), ([(x - 78, y + 22), (x - 90, y + 47)], 1.5, .5)]
    for i, (p, a, b) in reversed(list(enumerate(K))): 管(B, m, p, a, b, 7110 + i * 9, .345 - .006 * i)
def 窑(B, m, cx, cy, R):
    """半圆的砖口露一半：左边、顶上的砖圈还在，右边让土埋过去；里头卡着没出窑的坛子，摞在一起，灰扑扑的。"""
    弯(B, m, cx, cy - R * .4, R * 1.6, R * 1.1, 11); X, Y = B.X, B.Y; Yc = Y + .6 * (S(X) - S(np.array(float(cx)))); u, v = X - cx, Yc - cy; r_ = np.hypot(u, np.minimum(v, 0)); th = np.arctan2(u, -np.minimum(v, 0)); 底 = v < 12 + 1.5 * wave(X, 23, 7201)
    埋 = v > 13 - .85 * (u + 2) * (u > -2) + 4 * bn(X, Y, 19, 13, 7202) + 1.6 * bn(X, Y, 7, 5, 7203); 埋 |= ~底; g = soil(B); 焦 = m & (r_ + 1.5 * np.maximum(v, 0) < R + 24 + 9 * bn(X, Y, 23, 15, 7204)) & (r_ >= R) & 底 & (u < R * .8 - .9 * np.maximum(v + 20, 0)); q = g.copy(); k = np.clip(1.2 - (r_ - R - 13) / 14, 0, 1); q[..., 0] += .010; q[..., 1] += .008 * np.round(k * 3) / 3; q[..., 2] += .008 * np.round(k * 3) / 3; 涂(B, 焦, q, .17)
    n = 19; e = np.linspace(-np.pi / 2, np.pi / 2, n + 1); rng = np.random.default_rng(7205); e[1:-1] += rng.uniform(-.025, .025, n - 1); o = soil(B)
    内 = m & (r_ < R) & ~埋; o[内] = np.stack([.205 + .022 * np.clip(-v / R, 0, 1) + .020 * (u < -R + 9), np.full(X.shape, .034), np.full(X.shape, .026)], -1)[内]; 圈 = np.zeros(X.shape, bool)
    for ring, (a, b) in enumerate(((R, R + 8), (R + 9, R + 15))):
        ee = e + ring * .08; s = np.clip(np.searchsorted(ee, th.ravel(), 'right') - 1, 0, n - 1).reshape(X.shape); 腿 = v > 0; s0 = s; s = np.where(腿, 40 + np.floor((v + 3 * ring) / 6).astype(int), s); T = lambda i: cellrand(s, ring, 7210 + i); f = np.where(腿, np.mod(v + 3 * ring, 6), (th - ee[s0]) * r_); w = np.where(腿, 6 - f, (ee[np.minimum(s0 + 1, n)] - th) * r_); bb = b + (T(0) - .5) * 2.4; 在 = m & (r_ >= a + .6 * bn(X, Y, 5, 5, 7220)) & (r_ < bb) & ~埋 & (T(1) > (.0 if ring == 0 else .22)); 缝 = (f < .9) | (r_ > bb - .8); l = .325 + (T(2) - .5) * .05 + .035 * ((r_ > bb - 2.2) & (th < .7)) + .02 * (f < 2.2) - .035 * (r_ < a + 1.6) - .03 * (w < 1.4); q = np.stack([np.where(缝, .235, l), np.where(T(3) > .5, .050, .036), np.where(T(3) > .5, .036, .034)], -1); o[在] = q[在]; 圈 |= 在
    for jx, jy, w, h, tilt, l in ((-8, -7, 14, 19, .34, .275), (-19, 10, 15, 24, .08, .305), (-1, 12, 17, 21, -.10, .320)):      # 坛子：两只站着，一只歪在上头
        U = u - jx - tilt * (v - jy); W = (v - jy) / h; pr = np.interp(W, [-1, -.93, -.88, -.78, -.5, -.2, 0], [.50, .50, .36, .40, .92, .96, .55]) * w / 2; q = m & ~埋 & (r_ < R - 1) & (W >= -1) & (W <= 0) & (np.abs(U) < pr); nn = -U / np.maximum(pr, 1); ln = np.where(nn > .55, .040, np.where(nn > .0, .014, np.where(nn > -.5, -.018, -.045))) + .02 * (W < -.93) - .022 * (np.abs(W + .55) < .03); o[q] = np.stack([l + ln, np.full(X.shape, .034), np.full(X.shape, .038)], -1)[q]; o[m & ~q & 内 & np.roll(q, 1, 1) & ~埋, 0] = .185
    涂(B, 内 | 圈, o, .17); 边 = m & 埋 & (np.roll(内 | 圈, 1, 0)); 崖石.调(B, 边, .040); 崖石.调(B, m & (内 | 圈) & np.roll(埋, -2, 0) & ~埋, -.02)
def 地道(B, m, a, b, fl, H):
    """塌掉的旧地道：左头还空着，顶越来越低，中间塌下来一大堆土把后半截堵死。两根歪撑木顶着一根断了的横梁，一盏灭了的油灯还挂着。"""
    弯(B, m, (a + b) / 2, fl - H / 2, (b - a) * .55, H * .9, 7); X, Y = B.X, B.Y; Yc = Y + S(X) - S(np.array(float(a + 50))); u = (X - a) / (b - a); 顶 = fl - H * np.interp(u, [0, .06, .16, .42, .60, .68, .76, .84, .92, 1], [0, .62, .94, 1., .92, 1.02, .98, .80, .52, 0]) + 2.4 * bn(X, 0 * Y, 17, 9, 7301) + 1.6 * bn(X, 0 * Y, 6, 9, 7302) + 3 * np.floor(1.5 * bn(X, 0 * Y, 11, 9, 7308)); 底 = fl + 1.2 * wave(X, 19, 7303) - np.interp(u, [0, .10, .46, .60, .76, .92, 1], [10, 0, 0, 8, .62 * H, .74 * H, .5 * H]) - 3 * bn(X, 0 * Y, 13, 9, 7304)
    内 = m & (Yc > 顶) & (Yc < 底); g = soil(B); o = g.copy(); 深 = np.clip((Yc - 顶) / H, 0, 1); o[内, 0] = (.195 + .030 * 深 + .012 * (bn(X, Yc * 1.6, 31, 7, 7305) > .2) + .012 * (u < .12))[内]; o[内, 1] = .036; o[内, 2] = .024; 涂(B, 内, o, .17); 崖石.调(B, m & ~内 & np.roll(内, 1, 0), .050); 崖石.调(B, m & ~内 & np.roll(内, 2, 0) & ~np.roll(内, 1, 0), .022); 崖石.调(B, m & ~内 & np.roll(内, -1, 0), -.03)
    堆 = m & ~内 & (u > .46) & (u < .97 - .5 * np.clip((Yc - fl + 30) / 40, 0, 1) * 0 + .05 * bn(X, Y, 9, 9, 7309) - .20 * np.clip((fl - Yc) / H, 0, 1)) & (Yc >= 底) & (Yc < fl + 5 + 2 * bn(X, Y, 13, 9, 7310)); q = soil(B); q[..., 0] += .012 * np.clip((1 - u) * 5, 0, 1) + .014 * (bn(X + .8 * Y, Y, 17, 9, 7306) > .15) - .018 * (bn(X + .8 * Y, Y, 13, 7, 7307) < -.3); q[..., 1] += .002; q[..., 2] += .006; 涂(B, 堆, q, .17)
    for x, w, h, sd in ((.60, 15, 10, 7311), (.69, 22, 15, 7312), (.80, 17, 11, 7313)): xx = a + x * (b - a); yb = fl - float(S(np.array(xx)) - S(np.array(float(a + 50)))) + 2; 崖石.块(B, m, xx, yb, w, h, sd, .235, .7, WOOD)
    Z = lambda x, y: (x, y - float(S(np.array(float(x))) - S(np.array(float(a + 50))))); W = lambda p, r0, r1, sd, l: 管(B, m, [Z(*c) for c in p], r0, r1, sd, l, .036, .038); c = a + .20 * (b - a); d = a + .47 * (b - a); e = a + .64 * (b - a)
    W([(c - 5, fl - H + 4), (c + 12, fl - H + 2), (d - 8, fl - H + 5)], 3.0, 2.8, 7320, .345); W([(d + 2, fl - H + 9), (d + 20, fl - H + 24), (e + 2, fl - 13)], 2.9, 2.6, 7330, .335)
    W([(c - 4, fl + 1), (c + 1, fl - H * .5), (c + 5, fl - H + 5)], 3.2, 2.9, 7340, .355); W([(d + 9, fl - 2), (d + 1, fl - H * .5), (d - 6, fl - H + 6)], 3.2, 2.8, 7350, .350)
    lx, ly = Z(c + 33, fl - H + 8); s = m & (np.abs(X - lx - .5 * wave(Y, 5, 7360)) < .7) & (Y > ly) & (Y < ly + 11); 灯 = m & (np.abs(X - lx) < 4.2 - 1.2 * (Y < ly + 13) + .8 * (Y > ly + 20)) & (Y >= ly + 11) & (Y < ly + 22); o = soil(B); o[s] = (.30, .026, .036); o[灯] = np.stack([np.where(X < lx - 2, .39, np.where(X < lx + 2, .325, .275)) - .09 * ((np.abs(X - lx) < 2.4) & (Y > ly + 13.5) & (Y < ly + 19)), np.full(X.shape, .030), np.full(X.shape, .044)], -1)[灯]; 涂(B, s | 灯, o, .17)
def 画():
    im = {}; C = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    for k, (px, py) in P.items():
        o = OLD / k / 'main.png'
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(LIT / k / 'main.png', o)
        a = np.array(Image.open(o).convert('RGBA')); h, w = a.shape[:2]; X0, X1, Y0, Y1 = max(px, x0), min(px + w, x1), max(py, y0), min(py + h, y1); im[k] = (a, X0, X1, Y0, Y1, px, py); C[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] = a[Y0 - py:Y1 - py, X0 - px:X1 - px]
    B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = C; lab = KG.rgb2lab(C[..., :3]); from PIL import ImageFilter; g = np.array(Image.fromarray(np.clip(lab[..., 0] * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(3))) / 255.; ok = C[..., 3] > 0
    low = np.minimum.accumulate(((g < .34) | ~ok)[::-1], 0)[::-1]; m = ok & low & (B.X > 3790 - (B.Y - 430) * .55 + 6); 唇 = lambda x: int(np.argmax(m[:, x - x0]) + y0)
    # 5240 两边从半腰到底一深一浅：右边是集市的地，左边往它那头凑，一百格里慢慢过去
    r_ = [np.array(Image.open(CL / f'云/art/sand_town/逆光/集市/sand_ji_{t}/main.png').convert('RGBA')) for t in ('s1', 'x1')]; R_ = np.concatenate(r_, 0)[y0 + 460 - 168:y1 + 460 - 168, :14]; Lr = np.median(KG.rgb2lab(R_[..., :3]), 1); Ll = np.median(KG.rgb2lab(B.a[:, -14:, :3]), 1); 行 = np.arange(len(Lr)) + y0; k_ = np.ones(41) / 41; 有 = (行 > 474) & (行 < 654)
    差 = np.stack([np.interp(行, 行[有], np.convolve(np.pad((Lr - Ll)[有, c], 20, 'edge'), k_, 'valid')) for c in range(3)], 1); 差[行 < 466] = 0; print('5240 差', [tuple(np.round(q, 3).tolist()) for q in 差[50:230:40]])
    w_ = np.clip((B.X - 5130 + 14 * bn(B.X * .3, B.Y, 9, 17, 7401)) / 104, 0, 1); q = m & (w_ > 0); g = soil(B); w_ = np.round(w_ * 6 + .5 * bn(B.X, B.Y, 9, 5, 7402)) / 6; g += 差[:, None, :] * w_[..., None]; B.a[q, :3] = KG.lab2rgb(g[q])
    # 3985 上下：一大片深土和一大片浅土的交界是竖着一刀切的，横里错开，顺着土层一条条伸过去
    k = np.clip(1.6 - np.abs(B.X - 3986) / 42, 0, 1) * np.clip((B.Y - 466) / 10, 0, 1) * np.clip((600 - B.Y) / 14, 0, 1); 行_ = np.floor((B.Y + S(B.X) + 1.5 * wave(B.X, 9, 7411)) / 7); off = np.round(k * (46 * (cellrand(行_, 0 * 行_, 7412) - .5) + 5 * wave(B.Y, 5, 7413))).astype(int); jj, ii = np.nonzero(m & (off != 0)); si = np.clip(ii + off[jj, ii], 0, B.X.shape[1] - 1); src = B.a.copy(); z = m[jj, si]; B.a[jj[z], ii[z], :3] = src[jj[z], si[z], :3]
    陶层(B, m, 3786, 3972, 446, 3884, 9, 7001); 树根(B, m, 4196, 唇(4196) + 1); 窑(B, m, 3826, 590, 37); 地道(B, m, 4812, 4972, 606, 52)
    assert (B.a[..., 3] == C[..., 3]).all()
    for k, (a, X0, X1, Y0, Y1, px, py) in im.items(): a = a.copy(); s = a[Y0 - py:Y1 - py, X0 - px:X1 - px]; n = B.a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; z = s[..., 3] > 0; s[z] = n[z]; Image.fromarray(a).save(LIT / k / 'main.png')
    c = np.full((y1 - y0, x1 - x0, 3), 230, np.uint8); c[ok] = B.a[ok][:, :3]; return c
if __name__ == '__main__': c = 画(); len(sys.argv) > 1 and Image.fromarray(c).save(sys.argv[1])
