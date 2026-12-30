"""主角。身子是现成的帧图；触手的走法和画法引用 oscar_station_exit.Hero（照 scripts/hero.gd 抄的那份），和另外三站同一套。这里只加两样：掉下来时往上飘的触手，按本站的灯改明暗。"""
import math, numpy as np
from PIL import Image
import oscar_station_exit as E
from .kit import *
class _Grab:
    """接住 Hero.draw 画好的那张 184×150，脚底在 (92, 100)"""
    a = np.zeros((1, 1, 3))
    def put(s, im, x, y, mul=None): s.im, s.at = im, (int(x), int(y))
def pose(h): g = _Grab(); h.draw(g); return g.im, g.at
def stand(x, y, left=False, ground=None):
    h = E.Hero(x, ground or (lambda _: y)); h.facing = -1 if left else 1; h.place(x, y)
    for _ in range(20): h.step(1 / 60)
    return h
def limb(im, p, far=False, r0=4.6, cup=True, top=0):
    """一条触手。粗细、六档肤色、吸盘和 hero.gd 的 _tube 一样"""
    q = curve(p, False, 14); m = len(q); best = {}; hi = (4 if far else 5) - top
    for i, c in enumerate(q):
        r = max(.9, E.rad(i / (m - 1)) * r0 / 4.3)
        for y in range(math.floor(c[1] - r), math.ceil(c[1] + r) + 1):
            for x in range(math.floor(c[0] - r), math.ceil(c[0] + r) + 1):
                d = math.dist((x, y), c) / r
                if d <= 1 and 0 <= x < im.shape[1] and 0 <= y < im.shape[0] and ((x, y) not in best or d < best[x, y][0]): best[x, y] = (d, i, r)
    for (x, y), (_, i, r) in best.items():
        u, v = (x - q[i][0]) / r, (y - q[i][1]) / r; z = math.sqrt(max(0, 1 - u * u - v * v)); lv = int(np.clip(E.rnd((-.502 * u - .622 * v + .602 * z + .55) / 1.5 * hi), 0, hi)); a, b = q[max(0, i - 1)], q[min(m - 1, i + 1)]; s = ((x - q[i][0]) * (b[1] - a[1]) - (y - q[i][1]) * (b[0] - a[0])) / (r * (math.dist(a, b) + 1e-6)); s = s if p[-1][0] > p[0][0] else -s
        im[y, x] = (*(E.CUP if cup and not far and m * .3 < i < m * .9 and i % 5 < 2 and -.95 < s < -.3 else E.SKIN[lv]), 255)
FALL = (                                                                   # 从下摆出来先往外荡，再被风兜着往上卷。长短、弯法各不一样；前三条在后排
 (1, [(-4, -5), (-14, 8), (-25, 5), (-31, -10), (-29, -29), (-35, -44), (-43, -46)]), (1, [(5, -5), (16, 8), (28, 3), (33, -14), (30, -36), (36, -52), (45, -53)]), (1, [(0, -4), (3, 11), (12, 18), (23, 15), (30, 19), (29, 26)]),
 (0, [(-8, -4), (-20, 5), (-35, 3), (-45, -9), (-43, -23), (-49, -30), (-55, -26)]), (0, [(8, -4), (21, 6), (37, 3), (47, -10), (45, -23), (51, -30), (57, -25)]), (0, [(-2, -4), (-6, 12), (-16, 17), (-27, 14), (-34, 19), (-31, 26)]))
def falling():
    """从机器里掉出来的那一下。返回图和下摆正中在图里的位置"""
    im = np.zeros((150, 184, 4), np.uint8); X, Y = 92, 92
    for far, p in FALL: limb(im, [(X + a, Y + b) for a, b in p], far, top=1)
    h = np.array(Image.open(ROOT / "planets/art/hero/hero.png").convert("RGBA"))[6 * 76:7 * 76, 3 * 80:4 * 80]; on = h[..., 3] > 0; b = np.nonzero(on.any(1))[0][-1]; y0, x0 = Y - b, X - 40; im[y0:y0 + 76, x0:x0 + 80][on] = h[on]; return im, (X, Y)
def lit(im, L, x, y, amb=.62):
    """按本站的灯改明暗：离光远近、朝不朝光，分档。像素位置一格不动"""
    H_, W_ = im.shape[:2]; k = K(W_, H_); on = im[..., 3] > 0; k.round(on, "cloth", 5, 5); k.cx += x; k.cy += y; o = im.astype(float); V = np.full((H_, W_), amb); Q = np.zeros((H_, W_)); A = Q.copy()
    for g in L: e, ux, uy = g.at(k.cx, k.cy); f = np.clip(.42 + 1.25 * (k.nx * ux + k.ny * uy), 0, 1.6); v = np.floor(f * e ** .8 * 5 + .5) / 5; V += v * .3; (Q if g.tint == "q" else A).__iadd__(v)
    V = np.minimum(V, 1.42)[..., None]; c = o[..., :3] * V; c += np.clip(Q, 0, 1.6)[..., None] * np.array([16, 44, 40]) * .8 + np.clip(A, 0, 1.6)[..., None] * np.array([34, 22, 6]); o[..., :3] = np.clip(np.floor(c / 4 + .5) * 4, 0, 255); return Image.fromarray(o.astype(np.uint8))
def paste(im, spr, x, y):
    """贴到画面上，出画的裁掉"""
    x0, y0, x1, y1 = max(0, x), max(0, y), min(im.width, x + spr.width), min(im.height, y + spr.height)
    if x1 > x0 and y1 > y0: im.alpha_composite(spr.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))
def put(im, h, L, amb=.8, cam=0): a, (x, y) = pose(h); paste(im, lit(a, L, x, y, amb), x - cam, y)
