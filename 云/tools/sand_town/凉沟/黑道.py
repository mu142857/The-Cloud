"""上面那条黑道（sand_lg_an 的上半，沟坐标 x 0～1000）。跑：python3 -B 黑道.py，直接出图到 art/sand_town/凉沟/黑道/ 并自查。
三屏主角：左 = 外面跟进来的一点光，越走越短；中 = 黑，只有一滴水；右 = 一道透亮的叶子门帘。别处什么都不画。"""
from 件 import *; import 半腰 as B, 大件
O = ROOT / 'art/sand_town/凉沟/黑道'; X0, Y0, W0_, H0_ = -20, 1670, 1040, 360; 黑 = lch(.158, .028, 54); S_ = Path('/private/tmp/claude-501/s/787021551016/scratchpad')
路 = [(-20, 1914), (24, 1913.5), (160, 1910), (300, 1930), (440, 1946), (580, 1938), (720, 1918), (860, 1904), (1000, 1900), (1020, 1900)]; 地 = lambda x: np.interp(x, *zip(*路))
def 顶(x): x = np.asarray(x, float); return 地(x) - np.interp(x, [-20, 60, 200, 420, 700, 860, 960, 1020], [92, 84, 64, 62, 62, 72, 74, 66]) + 6 * np.sin(x / 31.) * np.sin(x / 13.)
def 上色(q, m, L, C, h, 档=.02): L = np.round(np.broadcast_to(L, m.shape) / 档) * 档; h = np.radians(np.broadcast_to(h, m.shape)); C = np.broadcast_to(C, m.shape); q.a[m, :3] = lab2rgb(np.stack([L[m], (C * np.cos(h))[m], (C * np.sin(h))[m]], -1)); q.a[m, 3] = 255
新 = lambda n, v=1: 层(n, v, 1, X0, Y0, W0_ + (240 if v > 1 else 0), H0_)
def 壁地():
    c, m = 新('5_洞壁'), 新('8_脚下'); K, q = 窗画(c, X0, Y0, X0 + W0_, Y0 + H0_); X, Y = K.XX, K.YY; a = X > -999; q.put(a, 黑); F, T = 地(X), 顶(X) + (line1(K.CW, 9, 3)[None] - .5) * 7 + (line1(K.CW, 26, 4)[None] - .5) * 9; T = np.minimum(T, F - 56); 洞 = (Y > T) & (Y < F + 1); R, G, D = 岩面(K, a, 11, (26, 15), 6); 乱 = (K.FB(30, 22, 12) - .5); 上色(q, 洞, .212 + .034 * (R - .5) - .030 * (D < 1.4) + .02 * 乱, .030, np.interp(X, [0, 400, 900], [54, 62, 96]))      # 再黑也看得出这儿是条道
    # 洞顶上头：原来是一整片死的深褐。是大块的石头，靠洞近的看得见一点，越往上越黑；一条大裂缝，一把老树根从上头挤下来
    高_ = T - Y; 顶_ = (高_ >= 0); R2, G2, D2 = 岩面(K, a, 21, (74, 46), 9); 近_ = np.clip(1 - 高_ / 190., 0, 1) * np.clip((Y - Y0 - 6) / 44., 0, 1); 暖 = np.clip(1 - X / 420., 0, 1); 上色(q, 顶_ & (近_ > 0), .158 + 近_ * (.030 + .026 * (R2 > .1) + .018 * (R2 > .55) + .016 * 暖 + .012 * 乱 - .030 * (D2 < 1.5)), .029, np.interp(X, [0, 400, 900], [54, 60, 92]), .012)
    大件.黑根(K, q, 顶_ | 洞, T)
    左 = np.clip(1 - (X + 20 + 乱 * 90 + (F - Y) * .6) / 190., 0, 1); 右 = np.clip(1 - np.hypot((X - 1000) / 1.35, (Y - 1868) * 1.1) / 128. + 乱 * .55, 0, 1) * (X > 780)
    L = .13 + .34 * 左**1.2 * (.62 + .55 * R) - .06 * (D < 1.6) * (左 > .2); z = 洞 & (L > .215); 上色(q, z, L, .030 + .034 * 左, 64)
    L = .13 + .30 * 右**1.15 * (.60 + .60 * R) - .06 * (D < 1.6) * (右 > .2); z = 洞 & (L > .215) & (X > 780); 上色(q, z, L, .020 + .050 * 右, 112)
    边 = 洞 & ~shift(洞, 0, 1, False); q.put(边 & (右 > .30) & (K.NZ(7, 5, 14) > .42), lch(.50, .080, 114)); q.put(边 & (左 > .45) & (K.NZ(7, 5, 15) > .5), lch(.44, .056, 72)); c.贴(K, q)
    K, q = 窗画(m, X0, Y0, X0 + W0_, Y0 + H0_); X, Y = K.XX, K.YY; F = np.round(地(X)); 土 = Y >= F; q.put(土, 黑); 深 = Y - F; 上色(q, 土 & (深 < 7 + (K.NZ(9, 40, 26) - .5) * 5), .205, .030, 56); q.put(土 & (深 < 1), lch(.31, .042, 62)); 左 = np.clip(1 - (X - 10 + (K.NZ(20, 4, 21) - .5) * 60 + 深 * 5) / 150., 0, 1); 右 = np.clip((X - 800 + (K.NZ(20, 4, 22) - .5) * 60 - 深 * 7) / 200., 0, 1)
    z = 土 & (左 > 0) & (深 < 12); 上色(q, z, .20 + .28 * 左 * np.where(深 < 2, 1, .52), .022 + .040 * 左, 68); q.put(土 & (深 < 1) & (左 > .30) & (K.NZ(14, 3, 23) > .36), lch(.74, .066, 80)); 尾 = 990 + (line1(K.CH, 4, 25)[:, None] - .5) * 26 - 深 * 2; 右 = 右 * np.clip((尾 + 20 - X) / 26., 0, 1); z = 土 & (右 > 0) & (深 < 12); 上色(q, z, .20 + .30 * 右 * np.where(深 < 2, 1, .50), .022 + .055 * 右, 114)
    # 湿地面：几道横的反光，一道比一道亮，把人领过去
    r = np.random.RandomState(24)
    for x, n, l in ((646, 8, .24), (668, 7, .27), (690, 12, .31), (717, 9, .36), (741, 15, .42), (768, 11, .48), (789, 18, .55), (819, 14, .62), (846, 24, .70), (884, 20, .78), (916, 30, .84), (954, 26, .93)):
        for j in range(1 + (l > .4) + (l > .6)):
            d = j * 2 + 1 + (j > 0); w = n * (1 - .3 * j); s = (np.abs(X - x - r.uniform(-3, 3) * j) < w / 2) & (深 >= d - 1) & (深 < d); q.put(s, lch(l - .11 * j, .050 + .07 * l, 114 + (1 - l) * 8))
    m.贴(K, q); return c, m
def 东西():
    t = 新('8b_小东西'); K, q = 窗画(t, 200, 1890, 240, 1922); X, Y = K.XX, K.YY; f = 1918.6; z = (np.abs((X - 220) / 16.)**2.4 + np.abs((Y - f + 2) / 18.)**2.2 < 1) & (Y < f); q.put(z, lch(.255, .034, 58)); q.put(z & (X > 224 + (K.NZ(9, 6, 32) - .5) * 9), lch(.215, .030, 56)); q.put(z & ~shift(z, 1, 0, False) & (K.NZ(4, 4, 31) > .3), lch(.36, .044, 64)); q.put(z & ~shift(z, 0, 1, False) & (X < 226), lch(.42, .050, 68)); t.贴(K, q)
    K, q = 窗画(t, 500, 1910, 540, 1945); X, Y = K.XX, K.YY; f = 1941.4; h = f - Y; z = (np.abs(X - 520) < 10 + h * .09) & (h > 0) & (h < 21 - 5 * (np.abs(X - 526) < 4)); 行 = np.floor(h / 3); 大件.藤筐(q, X, Y, 520, f); t.贴(K, q)
    K, q = 窗画(t, 778, 1880, 822, 1914); X, Y = K.XX, K.YY; f = 1910; z = (np.abs((X - 800) / 17.)**2.6 + np.abs((Y - f + 2) / 20.)**2.2 < 1) & (Y < f); q.put(z, lch(.225, .032, 100)); e = z & ~shift(z, -1, 0, False); e2 = z & ~shift(z, 0, 1, False); q.put((e2 & (X > 794)) | (e & (Y < f - 3)), lch(.58, .092, 114)); q.put(shift(e2, 0, 1, False) & z & (X > 799), lch(.34, .060, 114)); q.put(z & (np.abs(X - 806) < 2.5) & (np.abs(Y - 1894) < 1), lch(.80, .100, 110)); t.贴(K, q); return t
叶色 = [lch(*t) for t in ((.34, .072, 132), (.50, .104, 126), (.66, .128, 119), (.80, .128, 113), (.94, .088, 108))]
def 透叶(q, K, x, y, R, a, 暗=0):
    """一片薄叶子，背着光。a = 叶尖朝哪边（往下是 90 度）。"""
    d = (np.arctan2(K.YY - y, K.XX - x) - a + np.pi) % (2 * np.pi) - np.pi; rr = np.hypot(K.XX - x, K.YY - y); rad = R * (.62 + .40 * np.exp(-(d / .36)**2) + .26 * np.exp(-((np.abs(d) - 1.12) / .30)**2) + .10 * np.exp(-((np.abs(d) - 2.1) / .32)**2) - .34 * np.exp(-((np.abs(d) - np.pi) / .34)**2)); m = rr < rad; P_ = 叶色[:-1] if 暗 else 叶色[1:]; 背 = np.sin(d) > 0; q.put(m, P_[2]); q.put(m & 背, P_[1]); q.put(m & ~背 & (rr > rad * .6), P_[3]); q.put(m & 背 & (rr > rad - 1.1), P_[0]); q.put(m & (np.abs(np.sin(d)) * rr < .55) & (rr < rad * .85), P_[0])
    for v in (.98, -.98): q.put(m & (np.abs(np.sin(d - v)) * rr < .45) & (np.cos(d - v) > 0) & (rr < rad * .7), P_[1 if not 暗 else 0])
def 门帘():
    """左右两片，各四张：0 合着，3 掀到最开。根都在洞顶，越往下摆得越远。"""
    o = {}; 宽, 高_ = 96, 84; 左上 = (944, 1822)
    for 边, s, xs in (('左', -1, ((957, 1862), (969, 1890), (979, 1874), (987, 1893))), ('右', 1, ((994, 1880), (1003, 1892), (1014, 1868)))):
        l = 层('x', 1, 1, *左上, 宽, 高_); r = np.random.RandomState(41 + (s > 0)); K, q = 窗画(l, 左上[0], 左上[1], 左上[0] + 宽, 左上[1] + 高_)
        for i, (x, t1) in enumerate(xs): q.put(K.line([(x + 1.8 * np.sin(y / 9. + i), y) for y in np.arange(1824 + abs(x - 990) * .12, t1, 3)]), 叶色[0])
        for i, (x, t1) in enumerate(xs):                                                    # 一根藤上左一片右一片，中间留缝让光漏过来；靠外两根暗一点小一点
            y, e = 1833 + r.uniform(0, 7), r.choice([-1, 1]); 外 = abs(x - 990) > 18
            while y < t1: R = r.uniform(8, 11.5) * (.80 if 外 else 1) * np.interp(y, [1833, t1], [1, .74]); 透叶(q, K, x + e * R * .55, y, R, np.pi / 2 - e * r.uniform(.15, .8), 外 or r.rand() < .3); e = -e; y += R * r.uniform(.95, 1.35)
        l.贴(K, q); base = l.a.copy()
        for k, amp in enumerate((0, 9, 21, 32)):
            a = np.zeros_like(base)
            for j in range(高_):
                d = int(round(s * amp * (j / 高_)**1.5)); src = base[j]; dst = np.zeros_like(src); (d >= 0 and dst.__setitem__(slice(d, None), src[:宽 - d])) if d >= 0 else dst.__setitem__(slice(None, d), src[-d:]); up = int(round(amp * .16 * (j / 高_))); a[max(j - up, 0)] = np.where(dst[:, 3:] > 0, dst, a[max(j - up, 0)])
            o[边, k] = a
    return o, 左上
def 光点():
    """叶缝里漏进来的碎光，落在洞壁上。四拍，轻轻晃。"""
    r = np.random.RandomState(51); P_ = []
    for _ in range(400):
        x, y = r.uniform(828, 960), r.uniform(1822, 1898)
        if 顶(x) + 9 < y < 地(x) - 4 and all(np.hypot(x - a, y - b) > 6 for a, b, *_ in P_) and r.rand() < ((x - 815) / 145)**2 * (np.sin(x / 9. - y / 14.) > .15) and len(P_) < 24: P_.append((x, y, r.uniform(1.1, 2.7), r.uniform(0, 6.3)))
    o = []
    for k in range(4):
        l = 层('x', 1, 1, 820, 1810, 150, 96); K, q = 窗画(l, 820, 1810, 970, 1906)
        for x, y, R, p in P_:
            t = p + k * np.pi / 2; x_, y_ = x + 1.3 * np.sin(t), y + .8 * np.cos(t * 1. + 1); g = np.clip((x - 815) / 140, .2, 1) * (.86 + .14 * np.sin(t)); q.put(((K.XX - x_) / (R * 1.35))**2 + ((K.YY - y_) / R)**2 < 1, lch(.26 + .36 * g, .05 + .06 * g, 114)); g > .5 and q.put(((K.XX - x_) / R)**2 + ((K.YY - y_) / (R * .6))**2 < .45, lch(.34 + .46 * g, .11, 110))
        l.贴(K, q); o.append(l.a)
    return o, (820, 1810), len(P_)
def 水滴():
    """当中一滴水。八拍：挂着、鼓起来、落、落、落、溅、一圈、没了。"""
    x = 400; f = int(round(地(x))); t = int(round(float(顶(x)))) + 4; h = f - t + 6; o = []; 亮_, 暗_ = lch(.62, .040, 100), lch(.34, .030, 90)
    for k in range(8):
        a = np.zeros((h, 24, 4), np.uint8); put = lambda i, j, c: 0 <= j < h and a.__setitem__((j, i), (*c, 255))
        if k == 0: put(12, 0, 暗_); put(12, 1, 暗_)
        if k == 1: put(12, 0, 暗_); put(12, 1, 亮_); put(12, 2, 亮_); put(11, 2, 暗_)
        if k in (2, 3, 4): j = (8, 26, 50)[k - 2]; [put(12, j + i, 亮_ if i else 暗_) for i in range(2 + (k > 2))]
        if k == 5: [put(12 + i, h - 7 - abs(j_), 亮_) for i, j_ in ((-3, 2), (0, 0), (3, 3), (-1, 0), (1, 0))]
        if k == 6: [put(12 + i, h - 6, 亮_ if abs(i) > 3 else 暗_) for i in range(-5, 6)]
        if k == 7: [put(12 + i, h - 6, 暗_) for i in (-8, -7, -6, 6, 7, 8)]
        o.append(a)
    return o, (x - 12, t)
def 前景():
    """只在右头放：洞顶垂下来几条黑根，贴着镜头，压在亮的洞壁前面。x = 屏幕 x + 1.25×镜头x。"""
    f = 新('10_前景远', 1.25); K, q = 窗画(f, 940, Y0, 1240, Y0 + H0_); C = 黑
    for x, n, w, d in ((1014, 126, 7, 9), (1032, 92, 4, -6), (1052, 148, 5, 12), (1160, 100, 6, -10)): y0 = 1690; ys = np.arange(0, n + 40, 3.); u = np.interp(K.YY, y0 + ys, x + d * np.sin(ys / 34.)); t = (K.YY - y0) / (n + 40.); q.put((np.abs(K.XX - u) < w * np.clip(1.05 - t, 0, 1)**.8 / 1.6) & (t >= 0) & (t < 1), C)
    f.贴(K, q); return f
def 拼(T, cx, cy, at=None, 帘=0, 拍=0, 开=False):
    im = np.zeros((270, 480, 3), np.uint8); im[:] = (255, 0, 255)
    def 盖(a, x, y):
        x, y = int(round(x)), int(round(y)); s = a[max(-y, 0):max(270 - y, 0), max(-x, 0):max(480 - x, 0)]
        if s.size: d = im[max(y, 0):max(y, 0) + s.shape[0], max(x, 0):max(x, 0) + s.shape[1]]; k = s[..., 3] > 0; d[k] = s[k][:, :3]
    c, m, t, (帘图, 帘位), (点, 点位, _), (滴, 滴位), f = T; 盖(c.a, X0 - cx, Y0 - cy); 盖(点[拍 % 4], 点位[0] - cx, 点位[1] - cy); 盖(滴[拍 % 8], 滴位[0] - cx, 滴位[1] - cy); 盖(m.a, X0 - cx, Y0 - cy); 盖(t.a, X0 - cx, Y0 - cy); x = 1012 - cx; x < 480 and im[:, max(x, 0):].__setitem__(slice(None), 黑)
    if at: im = B.章鱼(im, cx, cy, at)
    [盖(帘图[b, 帘], 帘位[0] - cx, 帘位[1] - cy) for b in '左右']; 盖(f.a, X0 - 1.25 * cx, Y0 - cy); return im
def 全(): c, m = 壁地(); return c, m, 东西(), 门帘(), 光点(), 水滴(), 前景()
if __name__ == '__main__':
    O.mkdir(parents=True, exist_ok=True); [g.unlink() for g in [*O.glob('*.png'), *O.glob('*.gif')]]; T = 全(); c, m, t, (帘, 帘位), (点, 点位, 点数), (滴, 滴位), f = T; 出 = lambda a, n: Image.fromarray(a).save(O / n, optimize=True)
    for l in (c, m, t, f): 出(l.a, f'{l.n}.png')
    for (b, k), a in 帘.items(): 出(a, f'门帘_{b}_{k}.png')
    for k, a in enumerate(点): 出(a, f'碎光_{k}.png')
    for k, a in enumerate(滴): 出(a, f'水滴_{k}.png')
    (O / '层.json').write_text(json.dumps(dict(_说明='从后往前：5_洞壁、碎光、水滴、8_脚下、8b_小东西、人、门帘、10_前景远。横速 1 的：屏幕 x = 左上x + 图里x - 镜头x。前景：屏幕 x = 左上x + 图里x - 1.25×镜头x（这一块从镜头 x 0 起算，不减 1000）。x 1012 往右全黑，由 veils 里「洞外的绿」盖。', 镜头x=[0, 760], 镜头y=[1697, 1743], 静=[dict(图=f'{l.n}.png', 横速=l.v, 竖速=1, 左上=[X0, Y0], 宽高=[l.w, l.h]) for l in (c, m, t, f)], 门帘=dict(图='门帘_左_0～3.png、门帘_右_0～3.png', 左上=帘位, 用法='0 合着，1 2 3 越掀越开。人离 x 990 不到 26 像素时按 0→3 放，每张 60 毫秒；人过去以后 3→0，每张 110 毫秒。两片一起动'), 碎光=dict(图='碎光_0～3.png', 左上=点位, 毫秒=320), 水滴=dict(图='水滴_0～7.png', 左上=滴位, 毫秒=[1400, 500, 70, 70, 70, 90, 130, 170], 声='落到第 5 张时响一滴')), ensure_ascii=False, indent=1))
    pts = [(x, 地(x)) for x in range(24, 1001, 12)]; bad = 0; N = []
    for x, y in pts:
        cx, cy = int(np.clip(x - 240, 0, 760)), int(y - 203); a = 拼(T, cx, cy); bad += (a == (255, 0, 255)).all(-1).any(); q = rgb2lab(a); C = np.hypot(q[..., 1], q[..., 2]); h = np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360; N.append((((h > 170.5) & (h < 330) & (C > .012)).mean() * 100, (lum(a) < 45).mean() * 100))
    xs = np.arange(24, 1001); 净 = min(地(x) - min(顶(x) + 8, 地(x) - 56) for x in xs)      # 顶上的起伏最多往下 8
    半 = any(set(np.unique(a[..., 3])) - {0, 255} for a in [l.a for l in (c, m, t, f)] + list(帘.values()) + 点 + 滴); N = np.array(N); print(f'{len(pts)} 个镜头 露洞 {bad} 冷色最多 {N[:, 0].max():.2f}% 暗 {N[:, 1].min():.0f}～{N[:, 1].max():.0f}% 碎光 {点数} 点 洞高最低 {净:.0f} 半透明 {半}'); print('PASS' if not (bad or 半 or N[:, 0].max() > .5 or 净 < 54) else 'FAIL')
    P_ = [拼(T, 0, 1709, (70, 1912)), 拼(T, 180, 1739, (420, 1944), 拍=5), 拼(T, 560, 1705, (800, 1911)), 拼(T, 720, 1699, (940, 1901), 2)]
    for n, a in zip(('左_外面的光', '中_黑', '右_湿地面', '右_叶子门帘'), P_): save(a, O / f'{n}_4倍.png', 4)
    save(np.concatenate([np.concatenate(P_[:2], 1), np.concatenate(P_[2:], 1)], 0), S_ / 'hei.png', 2)
