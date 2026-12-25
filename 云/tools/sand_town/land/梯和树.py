"""后来补的几样：坑壁的木梯（上头一个挖土人歇脚的洞、下头一道土台接着台阶）、晒场下上街的长斜板、镇西的大枯树。
梯子和斜板以后会接成真的路，两头落在哪儿写在 PLANK、LADDER 里（槐树下坐标）。"""
from 新土 import *; from 试三屏 import *
WOODU = Mat(.50, .055, 40, .3, (9, 3))
LADDER = dict(x=3559, top=561, foot=636)
PLANK = dict(top=(1013, 9), foot=(1053, 180))
def pit_ladder(C, m):
    X, Y = C.X, C.Y
    if C.x0 > 3610 or C.x0 + C.w < 3520 or not m.any(): return
    x, t, b = LADDER['x'], LADDER['top'], LADDER['foot']
    # 洞：半人高，里头黑，洞口底边踩亮了
    u = (X - x - 1) / 21.; top = t - 27 * np.sqrt(np.clip(1 - np.abs(u) ** 2.6, 0, 1)) + 1.6 * wave(X, 9, 901); hole = m & (np.abs(u) < 1) & (Y > top) & (Y < t); C.idx(hole, .16 - .10 * np.clip((Y - top) / 12, 0, 1) + .07 * (Y > t - 5) + .03 * bn(X, Y, 13, 5, 902), G, 1)
    shade(C, m & ~hole & (np.abs(u) < 1.14) & (Y > top - 3 - 1 * wave(X, 7, 903)) & (Y < t), .14)
    sill = lambda xs: t + .8 * wave(xs, 13, 904); s = m & (X > x - 27) & (X < x + 29 + 2 * wave(Y, 5, 905)) & (Y >= np.round(sill(X))) & (Y < sill(X) + 5 + 1.6 * wave(X, 11, 906)); C.idx(s, .62 - .055 * (Y - t) + .08 * bn(X, Y, 9, 3, 907), G, 1); C.put(s & (Y < np.round(sill(X)) + 1), G[15]); shade(C, m & (X > x - 26) & (X < x + 30) & (Y >= sill(X) + 5) & (Y < sill(X) + 11 + 2 * wave(X, 9, 908)), .16)
    led = lambda xs: np.round(np.interp(xs, [3540, 3594], [b + 1, 632]) + .5 * wave(xs, 11, 909)); r = m & (X > 3541 + 2 * wave(Y, 7, 910)) & (X < 3596) & (Y >= led(X)) & (Y < led(X) + 7 + 2 * wave(X, 13, 911) - 5 * np.clip((3552 - X) / 12, 0, 1)); C.idx(r, .66 - .06 * (Y - led(X)) + .08 * bn(X, Y, 11, 3, 912), G, 1); C.put(r & (Y < led(X) + 1), G[17]); shade(C, m & (X > 3544) & (X < 3594) & (Y >= led(X) + 7) & (Y < led(X) + 14 + 2 * wave(X, 9, 913)), .18)
    shade(C, m & (X > x + 7) & (X < x + 13) & (Y > t + 6) & (Y < b), .10)
    W = WOODU.new(L=.66)
    def f(S):
        for i, dx in enumerate((-6.5, 6.5)): S.rod(x + dx, b + 1, x + dx + (.6 - i), t - 13 + 2 * i, 3.2, W, z=16, seed=920 + i, grain=False)
        for i, y in enumerate(np.arange(b - 6, t - 8, -9.)): S.rod(x - 8, y + (i % 3 - 1) * .5, x + 8, y - (i % 2) * .7, 2.4, W.new(L=.70 + .03 * (i % 3)), z=18, seed=930 + i, grain=False)
    relic(C, f, base=.42, up=.40, clip=m, rim=lambda S: (np.abs(S.X - x) < 9))
def slant(B, m):
    if B.x0 > 1080 or B.x0 + B.w < 985: return
    X, Y = B.X, B.Y; (xa, ya), (xb, yb) = PLANK['top'], PLANK['foot']; L = np.hypot(xb - xa, yb - ya); ux, uy = (xb - xa) / L, (yb - ya) / L; a = (X - xa) * ux + (Y - ya) * uy; b = (X - xa) * uy - (Y - ya) * ux
    import 土层; bs = b - 土层.凹(X, Y); shade(B, m & (bs > 3) & (bs < 10.5 + .8 * wave(Y, 13, 940)) & (a > 6) & (a < L), .13)
    W = WOODU.new(L=.62)
    def f(S):
        for i, (p, q) in enumerate(((0, .37), (.36, .71), (.70, 1.))): S.rod(xa + (xb - xa) * p, ya + (yb - ya) * p, xa + (xb - xa) * q, ya + (yb - ya) * q, 8.6, W.new(L=.60 + .035 * (i % 2)), z=14 + .5 * (i % 2), seed=950 + i)
        for i, d in enumerate(np.arange(9, L - 4, 10.)): px, py = xa + ux * d, ya + uy * d; S.rod(px - 5.4 * uy, py + 5.4 * ux, px + 5.4 * uy, py - 5.4 * ux, 2.6, W.new(L=.74), z=19, seed=960 + i, grain=False)      # 钉上去的横木条，脚踩的
        for i, d in enumerate((L * .36, L * .70)): px, py = xa + ux * d, ya + uy * d; S.rod(px - 11, py + 7, px + 5, py - 1, 3.4, W.new(L=.54), z=10, seed=980 + i, grain=False)      # 撑在崖上的短木头
        S.dome(xb + 7, yb - 1, 5, 4, 4, STN.new(L=.60), z=12, seed=990, rough=.3)      # 顶住脚的石头
    relic(B, f, base=.42, up=.40, clip=(Y < 181) & (Y > 5), rim=lambda S: (wave(S.Y, 9, 941) > -.3))
def big_tree():                                         # 定稿里那棵：像素直接从 定稿.near() 抠，返回 (图, 左上角的槐树下坐标)
    import 定稿 as DG
    l = DG.near(who=False); t = DG.deadtree(1.06, light=(-.8, -.3)); tx, ty = 540 - DG.WX - 170, int(DG.walk(540)) - 250; a = np.zeros(t.T.shape + (4,), np.uint8); of = int(l.off); src = l.a[max(ty, 0):ty + 270, tx + of:tx + of + 360]; o = max(-ty, 0); a[o:o + src.shape[0]] = src; a[~t.M] = 0; a[a[..., 3] < 128] = 0; a[a[..., 3] > 0, 3] = 255; return a, (tx - 1810, ty + 181)
SHIP_AT = (-1722, 355)                                   # 飞船图左上角
PART = dict(船=(-1724, -1516), 台=(-1264, -910), 栏=(-653, -541), 桥=(-482, -8))      # lower.png 里各样东西占的 x
def old_lower(): a = np.array(Image.open(HERE_.parents[2] / 'art/sand_town/陶瓦镇/sand_zhenxi/lower.png').convert('RGBA')); a[a[..., 3] < 128] = 0; a[a[..., 3] > 0, 3] = 255; return a
FLAGS = ((-1202, 316), (-1116, 311), (-1051, 319))       # 三根旗杆：中线 x、布的上角 y
def flags(q):                                           # 装车台上三面旗：没什么风，各垂各的。旧的抹掉重挂
    from 布和厚度 import cloth, RED, WHITE, OCHRE
    for x, y in FLAGS: q[y - 6:y + 24, x + 1960 + 3:x + 1960 + 32] = 0
    (x1, y1), (x2, y2), (x3, y3) = FLAGS; X = 1960 + 2
    cloth(q, x1 + X, y1, 21, 17, RED, n=2.2, amp=2.2, droop=7, end=.12, psi=.6, d=1, tear=1, seed=11)      # 红的：下半边叫风吹烂了
    cloth(q, x2 + X, y2, 11, 27, WHITE, n=1.9, amp=2.4, droop=5, end=.1, psi=2.2, d=1, seed=12)            # 白的：几乎贴着杆垂下来
    cloth(q, x3 + X, y3, 23, 16, OCHRE, n=2.7, amp=2., droop=4, end=.05, psi=4., d=-1, seed=13)            # 黄的：叫风托起来一点
def lower():                                            # 镇西的 lower.png：小枯树换成大的，飞船照定稿的绿褐色，其余的（装车台、板车、桥）换成逆光
    import 定稿 as DG; a = old_lower(); q = np.zeros_like(a)
    for n, (x0, x1) in PART.items():
        c = a[:, x0 + 1960:x1 + 1960]; ys = np.nonzero(c[..., 3].any(1))[0]; y0 = ys[0]; y1 = ys[-1] + 1; c = c[y0:y1].copy(); foot = int(round(405 - y0)) if n != '桥' else c.shape[0]; X0 = x0 + 1810      # 屏幕坐标照定稿：太阳在 322
        if n == '船':                                   # 船：定稿那一句，别的什么都不加；船边堆的土单独换光
            r = DG.backlit(c, foot, 322, X0, bounce=1.1); im = DG.load('art/cloud_town/ship_parked.png'); sh = DG.backlit(im, 60, 322, SHIP_AT[0] + 1810, bounce=1.9, rimh=44); y, x = SHIP_AT[1] - y0, SHIP_AT[0] - x0; h, w = im.shape[:2]; k = im[..., 3] > 127; own = np.abs(c[y:y + h, x:x + w, :3].astype(int) - im[..., :3]).sum(-1) > 60; t = r[y:y + h, x:x + w]; lab = KG.rgb2lab(c[y:y + h, x:x + w, :3]); soil_ = own & (lab[..., 1] > .015) & (lab[..., 2] > .01) & (np.arange(h)[:, None] > 38); k &= ~soil_; t[k] = sh[k]
        else: r = DG.backlit(c, foot, 322 + (400 if n != '栏' else 0), X0, bounce=1.1)
        r[c[..., 3] == 0] = 0; q[y0:y1, x0 + 1960:x1 + 1960] = r
        if n == '台': flags(q)
    im, (x, y) = big_tree(); x += 1960; z = im[..., 3] > 0; s = q[y:y + 270, x:x + 360]; k = z & (s[..., 3] == 0); s[k] = im[k]; q[q[..., 3] > 0, 3] = 255; return q
def west_shadow(B):                                     # 飞船、枯树、装车台投在平地上的影子（房子的等新房子）。返回和板子一样大的浓淡
    import 定稿 as DG, 影子 as SH; o = np.zeros((B.h, B.w))
    if B.x0 > -700: return o
    a = lower(); l = DG.Lay(1.); keep, DG.relief = DG.relief, SH.lend(B, -1810 - int(l.off), 181); wl = surf(l.grid()[0][0] - 1810.) - 181 + 0 * 1.
    for x0, x1, cx, ln_, k in ((-1724, -1516, -1633, None, 1), (-1530, -1250, -1420, None, 1), (-1264, -910, -1100, -.9, .95)):
        b = DG.Lay(1.); c = a[181:451, x0 + 1960:x1 + 1960].copy()
        if cx == -1420: c = big_tree(); im, (tx, ty) = c; c = im[max(0, 181 - ty):][:270]; x0 = tx
        b.paste(c, x0 + 1810, 0 if cx != -1420 else max(0, ty - 181)); S = DG.cast(l, b.a[..., 3] > 0, wl, cx + 1810, ln_); of = int(l.off); X0 = -1810 - of; h, w = S.shape
        x, y = int(X0 - B.x0), int(181 - B.y0); p, q, r, t = max(x, 0), max(y, 0), min(x + w, B.w), min(y + h, B.h)
        if r > p and t > q: o[q:t, p:r] = np.maximum(o[q:t, p:r], S[q - y:t - y, p - x:r - x] * k)
    DG.relief = keep; return o
def slope_png():                                        # 碎瓦坡的 _层/坡.png：形状照旧，颜色从新的 main 里取（扬尘取脚下的颜色用）
    R = HERE_.parents[2] / 'art/sand_town'; a = np.array(Image.open(R / '标杆_碎瓦坡/_层/坡.png').convert('RGBA')); T = np.zeros((1600, 7000, 4), np.uint8)
    for b, (x, y) in dict(sand_yaopo=(1440, -270), sand_tukeng=(3100, 220)).items(): m = np.array(Image.open(R / f'逆光/陶瓦镇/{b}/main.png').convert('RGBA')); s = T[y + 400:y + 400 + m.shape[0], x:x + m.shape[1]]; k = m[..., 3] > 0; s[k] = m[k]
    n = T[92 + 400:92 + 400 + a.shape[0], 2290:2290 + a.shape[1]].copy(); m = (a[..., 3] > 127) & (n[..., 3] > 0); miss = (a[..., 3] > 127) & ~m; n[~m] = 0; print('坡.png 没对上的像素', int(miss.sum()), '/', int((a[..., 3] > 127).sum())); Image.fromarray(n).save(R / '逆光/标杆_碎瓦坡/_层/坡.png')
from pathlib import Path; HERE_ = Path(__file__).resolve().parent
if __name__ == '__main__' and sys.argv[1] == '坡': slope_png()
elif __name__ == '__main__': q = lower(); print(q.shape, np.unique(q[..., 3])); Image.fromarray(q).save(sys.argv[1])
