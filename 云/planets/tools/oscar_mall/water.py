"""喷泉的水：12 帧一圈，首尾接得上。水柱、弧线、一级级跌下来的水帘、溅起来的水花、池面的圈。
没有半透明：水就是一条条实的亮线和中间漏出来的石头。"""
import math
from .kit import Can, rng
from .mid import BOWLS, RIM, G
FR, W, H, X0, Y0 = 12, 720, 256, G - 360, 940
def p(x):
    """一段水从亮到暗到断开，走一格就是一圈"""
    x %= 1; return 4.2 if x < .16 else 2.6 if x < .36 else 1 if x < .66 else -.6 if x < .86 else -9

def drop(c, x, y, l, w=1, h=2): c.rect(round(x), round(y), round(x) + w, round(y) + h, "gwater", l, True)

def arc(c, t, x0, y0, x1, y1, up, thick, l, seed, waves=2):
    """一道抛物线的水：一整条连着的水，亮段顺着往前跑，越往前越散、越细，边上甩出几颗水珠"""
    n = 120; r = rng(seed); jit = [r.uniform(-1, 1) for _ in range(12)]; P = []
    for i in range(n + 1):
        u = i / n; P.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - up * 4 * u * (1 - u)))
    for i in range(n):
        u = i / n; q = (u * waves - t + seed * .13) % 1; w = max(1, round(thick * (1 - .5 * u))); v = l + (3.4 if q < .2 else 1.8 if q < .45 else 0) - u * 1.4
        c.line([P[i], P[i + 1]], "gwater", v, w, True)
        if w > 2: c.line([(P[i][0], P[i][1] + w // 2), (P[i + 1][0], P[i + 1][1] + w // 2)], "gwater", v - 2.4, 1, True)
    for k, j in enumerate(jit):                                            # 甩出来的水珠
        u = .45 + .55 * ((t + k / 12) % 1); i = min(n, int(u * n)); f = (t + k / 12) % 1; drop(c, P[i][0] + j * 5 * f, P[i][1] + 3 + 9 * f * f + abs(j) * 3, l + 2 - f * 2, 1, 2)

def curtain(c, t, y0, y1, hw, l, seed, dense=1.0):
    """水帘：贝壳的每个尖上挂一股，宽窄不一，各走各的快慢，下头碎开；中间密两边疏，盘身从缝里露出来"""
    r = rng(seed); n = max(5, round(hw / 13)) | 1; hh = y1 - y0
    for i in range(n + 1):
        u = -1 + 2 * i / n; w = int(r.integers(4, 9)) + (3 if abs(u) < .4 else 0); k = int(r.choice([1, 1, 2])); ph = r.random(); x = hw * u * .985 - w / 2
        for j in range(w):
            y = 0; pj = ph + r.uniform(-.09, .09); e = l + (1.4 if j < w * .3 else -1 if j > w * .7 else 0) - max(0, u) * 1.2; end = hh - (abs(j - w / 2) > w * .3) * int(r.integers(0, 6))
            while y < end:
                q = p(y / 58 - t * k + pj); a = 3
                if not (q < -5 and y > hh * .35): xx = round(G - X0 + x + j + (j - w / 2) * y / hh * .7); c.rect(xx, y0 - Y0 + y, xx + 1, min(y0 + y + a, y1) - Y0, "gwater", e + max(q, -1.6), True)
                y += a

def foam(c, t, x, y, w, n, seed, l=9):
    """砸下来的地方：贴着水面的一条白，和跳起来的水点"""
    r = rng(seed)
    for i in range(n):
        ph, vx, vy, a = r.random(), r.uniform(-1, 1), r.uniform(5, 13), r.uniform(-w, w); u = (t + ph) % 1
        drop(c, x + a + vx * 9 * u, y - vy * 4 * u * (1 - u), l + 2 - u * 4, 2 if u < .4 else 1, 2 if u < .6 else 1)
    q = -w
    while q < w: b = int(r.integers(4, 12)); k = (t + r.random()) % 1; k < .72 and c.rect(x + q, y - (2 if k < .3 else 1), x + q + b, y + 1, "gwater", l + 1.5 - k * 3, True); q += b + int(r.integers(1, 6))

def frame(f):
    c = Can(W, H); t = f / FR; cx = G - X0; Y = lambda y: y - Y0
    # 正中的水柱：一束往上冲，到顶散成一朵，往两边落进最上面的盘
    top = 962
    base = 1064; r = rng(4, 5)
    for k in range(17):                                                  # 一束细水：越靠中间冲得越高；到顶翻出来，沿着弧落进最上面那只盘
        d = (k - 8) / 8; hh = (base - top) * (1 - .55 * abs(d) ** 1.3) + r.uniform(-4, 3); out = d * 46 + r.uniform(-3, 3); ph = r.random(); P = []; n = 46
        for i in range(n + 1): u = i / n; P.append((cx + d * 4 + out * max(0, u - .3) ** 1.5 * 1.7, Y(base) - hh * (1 - (1 - u / .55) ** 2 if u < .55 else 1 - ((u - .55) / .45) ** 2)))
        for i in range(n):
            u = i / n; q = (u * 3 - t * 2 + ph) % 1; v = 9.8 - abs(d) * 2.2 + (2.2 if q < .22 else .6 if q < .5 else -1.4) - (u > .55) * 1.8
            if u > .62 and q > .62: continue
            c.line([P[i], P[i + 1]], "gwater", v, 2 if u < .5 and abs(d) < .7 else 1, True)
    for i in range(14):                                                  # 甩出去的水珠
        s = -1 if i % 2 else 1; r = rng(i, 99); d = r.uniform(18, 62); h0 = r.uniform(0, 26)
        for g in range(2): u = (t + i * .37 + g / 2) % 1; drop(c, cx + s * d * u, Y(top + h0 - 12 * math.sin(math.pi * min(1, u * 1.6)) + 88 * u * u), 11 - u * 3.4, 1, 3 if u > .3 else 2)
    # 一级一级往下的水帘
    lv = [b[0] for b in BOWLS] + [RIM[0] - 4]
    for k, (y, hw, th) in enumerate(BOWLS): curtain(c, t, y + 2, lv[k + 1], hw, 6.2 - k * .3, 20 + k, 1.25 - k * .12)
    # 两边往里打的弧线
    for s in (-1, 1):
        for x0, x1, y1, up, th in ((322, 176, 1126, 76, 5), (284, 100, 1092, 84, 4)): arc(c, t, cx + s * x0, Y(1156), cx + s * x1, Y(y1), up, th, 7.6, int(x0) + (s > 0), 3)
        foam(c, t, cx + s * 176, Y(1127), 14, 7, 3 + s); foam(c, t, cx + s * 100, Y(1093), 13, 6, 5 + s); foam(c, t, cx + s * 322, Y(1157), 7, 5, 8 + s, 7); foam(c, t, cx + s * 284, Y(1157), 7, 5, 11 + s, 7)
    for k, (y, hw, th) in enumerate(BOWLS):
        b = lv[k + 1]; foam(c, t, cx, Y(b), hw, 12 + k * 7, 30 + k, 8.6 - k * .4)
    # 池面上的圈
    r = rng(77)
    for i in range(9):
        x = r.uniform(-300, 300); u = (t + r.random()) % 1; a = 6 + u * 26; l = 6.5 - u * 3.4
        for s in (-1, 1): c.rect(cx + x + s * a - 4, Y(1156), cx + x + s * a + 5 - u * 3, Y(1156) + 1, "gwater", l, True)
    return c

def sheet():
    c = Can(W * 3, H * 4)
    for f in range(FR): c.paste(frame(f), f % 3 * W, f // 3 * H)
    return c
