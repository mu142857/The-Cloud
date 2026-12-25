"""树下这屏新加的东西。树下.py：秋千、陶铃、水碗、落叶、草（单件），树根（贴地的一层），最前。"""
from 镇里库 import *; import 上街 as SJ
BR = lambda x: 288.                                       # 粗枝的下沿
def cut(S, n, z, note=''): S.light(gain=.85, amb=.05, T=6); isave(Image.fromarray(S.paint(None)), S.x0, S.y0, n, z, note)
def swing():                                            # 秋千：一块磨亮的旧木板，两根麻绳，绳头在枝上绕两圈
    S = Relief(452, 270, 60, 130, base=400); W_ = LOG.new(L=.60, C=.044, h=62)
    for x, d in ((470, 0), (489, 1)):
        S.rod(x, 283, x + (d - .5) * .8, 373 - d * 1.4, 1.7, HEMP.new(L=.565), z=5, grain=False, wob=1.1, seed=x); [S.rod(x - 2.4, y, x + 2.4, y + 1.6, 1.8, HEMP.new(L=.60), z=9, grain=False) for y in (281.5, 284.2, 287)]; S.dome(x + (d - .5) * .8, 376.6 - d * 1.4, 2.1, 1.9, 2, HEMP.new(L=.62), z=12)
        [S.hang(x + (d - .5) * .8, 377.5 - d * 1.4, 5, 3, HEMP.new(L=.60), x, z=8)]
    S.rod(465.5, 374.4, 494.5, 371.4, 3.8, W_, z=8, grain=False, flat=.2, k=.5); S.rod(466, 376, 494, 373.9, 1.6, W_.new(L=.49), z=7, grain=False); cut(S, '秋千', '人后', '挂在粗枝 y=284，坐板 y=373；能晃')
def bells():                                            # 几只没上釉的小陶铃，一碰就响
    for n, x, ln, b in (('陶铃一', 504, 11, (.68, .066, 52)), ('陶铃二', 511, 27, (.60, .092, 40)), ('陶铃三', 525, 17, (.735, .044, 72))):
        S = Relief(x - 12, 280, 24, 60, base=400); S.rod(x, 282.5, x, 288.6 + ln, 1.0, HEMP, z=3, grain=False); y = 288 + ln; X, Y = S.X, S.Y; R = np.interp(Y, [y, y + 1.5, y + 5, y + 8], [.9, 2.6, 3.4, 4.5]); S.put(4 + .6 * np.sqrt(np.clip(R * R - (X - x) ** 2, 0, None)), (np.abs(X - x) < R) & (Y > y) & (Y < y + 8), Mat(*b, .3, (4, 4)), 0, over=True); S.rod(x, y + 7, x, y + 10, 2, LOG.new(L=.46), z=3, grain=False); cut(S, n, '人后', '挂在粗枝下沿 y=287')
def ground_():                                          # 树根边上、台阶脚的草和落叶
    for n, x, h, k, M, s in (('草_台阶脚', 440, 11, 11, GR, 1), ('草_树根左', 547, 9, 10, GR, 2), ('草_树根右', 569, 12, 12, DRYG, 3), ('草_面铺墙角', 428, 9, 8, GR, 4)): S = Relief(x - 20, 380, 40, 24, base=400); S.grass(x, 401, h, k, M, s, z=3); cut(S, n, '人前' if s in (1, 3) else '人后', '根在 y=400')
    S = Relief(420, 380, 250, 34, base=400); r = np.random.default_rng(5)
    for i in range(46):
        x = (556 + 26 * r.normal()) if i % 3 else 520 + 74 * r.normal(); y = 400.6 + abs(r.normal()) * 1.4
        if 440 < x < 640: a = r.uniform(-.5, .5) + (math.pi if r.uniform() < .5 else 0); M = Mat(*[(.655, .078, 84), (.60, .070, 104), (.62, .082, 62), (.56, .060, 112)][int(r.integers(4))], .2, (3, 3)); SJ.leaf(S, x, y, r.uniform(3.6, 5.4), a, M, 5 + r.uniform(), r.uniform(-.3, .5), .36)
    cut(S, '落叶', '人后', '散在荫的底下和边上，走过去会飞')
    im, sh, ax = prop_png(q_.spr() if hasattr(q_ := pjar(9, 7, BISQ, P_BOWL, seed=4), 'spr') else q_); isave(im, 604 - ax - 58, 401 - im.height, '水碗', '人后', '给鸟喝水的碗，脚底 y=400')
def front_():                                           # 左下几只摞着的大缸，右上垂下来的藤；都是暗的
    cx, cy = VW['树下']; u = cx + off('最前', cx); x0, y0 = u - 170, 150; S = Relief(x0, y0, 820, 360, base=480); X, Y = S.X, S.Y; VD = DK(.305, .034, 112)
    pr = lambda k: [(0, 17 * k), (4, 17 * k), (6, 14.5 * k), (13, 17 * k), (26, 25 * k), (44, 27 * k), (74, 22 * k)]
    jar(S, u + 6, 404, pr(1.1), DK(.345, .042, 30), 3, 5, None, None, 1, .5, 4); jar(S, u + 50, 431, pr(.86), DK(.305, .036, 20), -4, 9, lambda p, q: q < 12 - 1.7 * np.abs(p - 5 - .2 * q) + 1.4 * wave(p, 4, 3), DK(.21, .03, 10), 2, .5, 3.4); jar(S, u - 48, 432, pr(1.2), DK(.30, .036, 24), 0, 3, None, None, 3, .5, 4)
    [S.grass(u + x, 507, h + 33, 10, DK(.30, .032, 72), s, z=20) for x, h, s in ((84, 34, 1), (94, 46, 2), (30, 26, 3), (-20, 40, 4), (102, 26, 5))]
    for x, ln, s, sw in ((482, 30, 1, -4), (474, 58, 2, -6), (463, 26, 3, -3), (455, 40, 4, -5), (446, 18, 5, -4), (437, 26, 6, -5), (425, 12, 7, -3), (492, 44, 8, 2), (506, 26, 9, 3), (520, 36, 10, 2)): SJ.strand(S, u + x, 158, ln + 32, s, VD, 12 + s % 3, sw)      # 横枝在 y 157：这层从镜头 y 165 起才出现，枝子永远在画面外
    S.rod(u + 412, 156, u + 544, 158, 4.6, DK(.27), z=9, wob=1.2, seed=3); r = np.random.default_rng(9); [SJ.leaf(S, u + r.uniform(420, 535), r.uniform(158, 200), r.uniform(8, 11), r.uniform(.3, 2.8), VD.new(L=.305 + .025 * r.normal()), 15 + r.uniform(0, 2), r.uniform(-.2, .5)) for _ in range(84)]
    S.light(gain=.55, amb=-.1, T=8); a = np.array(S.paint(None)); m = a[..., 3] > 0; g = m & (Y < 300); c = g & (Y < 160)      # 没连上横枝的散叶子去掉
    while True:
        d = c.copy(); [np.logical_or(d, np.roll(c, (j, i), (0, 1)), out=d) for j in (-1, 0, 1) for i in (-1, 0, 1)]; d &= g
        if (d == c).all(): break
        c = d
    a[g & ~c] = 0; msave(a, x0, y0, '最前_树下')
if __name__ == '__main__': swing(); bells(); ground_(); front_()
