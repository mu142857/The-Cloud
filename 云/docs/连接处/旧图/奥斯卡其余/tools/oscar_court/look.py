"""法院里头的颜色和灯。画板引用折跃站的 kit（只读），石头、木头、灯、黑这几样换成法院自己的色阶。
甲 苔石灰：石头是发霉的灰绿，灯是骨白，灯外头近黑。乙 冷墨紫：石头是墨紫灰，灯是月白。"""
import math, numpy as np
from PIL import Image
from oscar_terminal import kit, hero as HE
from oscar_terminal.kit import K, M, N, NAMES, Light, light, noise, rng, words, lab, rgb
def ramp(h0, h1, c, L0=.085, L1=.93, k=1.12, c1=None):
    """一条色阶，暗到亮：色相从 h0 走到 h1，两头颜色收一点"""
    t = np.linspace(0, 1, N); L = L0 + (L1 - L0) * t ** k; h = np.radians(h0 + (h1 - h0) * t); C = (c + ((c1 if c1 is not None else c) - c) * t) * (.45 + 1.1 * np.sin(np.pi * np.clip(t * .8 + .12, 0, 1)) ** .8); return np.stack([L, C * np.cos(h), C * np.sin(h)], 1)
def scheme(n):
    R = kit.ramps().copy(); put = lambda m, r: R.__setitem__(M[m], r)
    if n == "甲":
        put("stone", ramp(178, 122, .014)); put("tile", ramp(165, 118, .013)); put("wood", ramp(150, 84, .017)); put("night", ramp(190, 150, .008, .06, .7)); put("iron", ramp(190, 140, .007)); put("lamp", ramp(112, 104, .036, .13, .965, 1.0)); put("brass", ramp(110, 92, .044)); put("warp", ramp(215, 205, .02, .12, .9))
    else:
        put("stone", ramp(286, 318, .018)); put("tile", ramp(284, 322, .016)); put("wood", ramp(312, 392, .017)); put("night", ramp(280, 300, .012, .06, .7)); put("iron", ramp(270, 300, .008)); put("lamp", ramp(262, 236, .03, .13, .965, 1.0)); put("brass", ramp(400, 440, .034)); put("warp", ramp(215, 205, .02, .12, .9))
    own = {M[q] for q in ("stone", "tile", "wood", "night", "iron", "lamp", "brass", "warp")}
    for i in range(1, len(NAMES)):
        if i not in own: R[i, :, 1:] *= .60                                  # 人和零碎的颜色收掉四成：这里没有哪样东西该比灯鲜亮
    return R
SCHEME = {n: scheme(n) for n in "甲乙"}
GLOW = {"甲": (np.array([30, 30, 17]), np.array([14, 22, 25])), "乙": (np.array([19, 22, 34]), np.array([14, 22, 25]))}
def slab(c, x0, x1, y, h, l, m="stone", over=3, under=5):
    """横着的一条：石头的交给 stone.ledge，木头的在这里画。顶面接光，底下的影子淡，不描线"""
    if m == "stone": from .stone import ledge; return ledge(c, x0 - over, x1 + over, y, h, l, y, under)
    c.rect(x0 - over, y, x1 + over, y + h, m, l); c.ny[y:y + 2, max(0, x0 - over):x1 + over] = -1; c.l[y + h - 1:y + h, max(0, x0 - over):x1 + over] -= .5; c.shade(c.box(x0, y + h, x1, y + h + under), -.5)
def cone(im, x, y, y1, r0, r1, col, a, seed=0, step=4):
    """灯罩底下的光：硬边，往下分几档淡掉，两边比中间暗一档"""
    o = np.array(im).astype(float); H, W = o.shape[:2]; Y, X = np.mgrid[:H, :W]; t = np.clip((Y - y) / (y1 - y), 0, 1); w = r0 + (r1 - r0) * t; u = np.abs(X + .5 - x) / w; k = np.where((Y >= y) & (Y < y1), np.where(u < .62, 1., np.where(u < 1, .55, 0)), 0) * (np.floor((1 - t) * step + .999) / step) * a; o[..., :3] = np.clip(o[..., :3] + k[..., None] * np.array(col), 0, 255); return Image.fromarray(o.astype(np.uint8))
def shade_lamp(c, x, y, on=True, l=4):
    """搪瓷灯罩，一根线从看不见的天花板吊下来"""
    c.rect(x, 0, x + 1, y - 9, "iron", 2.6); c.rect(x - 2, y - 11, x + 3, y - 7, "iron", 4); c.round(c.area([(x - 5, y - 7), (x + 5, y - 7), (x + 14, y), (x - 14, y)]), "iron", l, 3); c.rect(x - 15, y - 1, x + 16, y + 1, "iron", 5.6, .4)
    if on: c.put(c.disc(x + .5, y + 1, 5, 3.4) & (c.Y > y + 1), "lamp", 11, 0); c.rect(x - 11, y + 1, x + 12, y + 2, "lamp", 9.4, 0)
    else: c.put(c.disc(x + .5, y + 1, 4, 3) & (c.Y > y + 1), "iron", 3, .4)
def meter(c, x, y, left=.5, on=True):
    """投币盒：墨绿铁皮，一条缝，一格刻度。刻度走完灯就灭"""
    c.rect(x - 6, y, x + 7, y + 19, "olive", 2.4); c.ny[y, x - 6:x + 7] = -1; c.shade(c.box(x + 5, y, x + 7, y + 19), -1); c.rect(x - 7, y - 2, x + 8, y + 1, "olive", 3.4); c.rect(x - 1, y + 3, x + 2, y + 8, "brass", 6, .8); c.rect(x, y + 4, x + 1, y + 7, "iron", 0, 0); c.rect(x - 4, y + 11, x + 5, y + 14, "iron", .5, 0)
    if on: c.rect(x - 4, y + 11, x - 4 + max(1, round(9 * left)), y + 14, "lamp", 8, 0)
def lit(a, L, x, y, R, amb=.62):
    """主角按这里的灯改明暗，像素一格不动。写法同 oscar_terminal.hero.lit，只换了两种光的颜色"""
    h, w = a.shape[:2]; k = K(w, h); on = a[..., 3] > 0; k.round(on, "cloth", 5, 5); k.cx += x; k.cy += y; o = a.astype(float); V = np.full((h, w), amb); T = {"a": np.zeros((h, w)), "q": np.zeros((h, w))}
    for g in L: e, ux, uy = g.at(k.cx, k.cy); f = np.clip(.42 + 1.25 * (k.nx * ux + k.ny * uy), 0, 1.6); v = np.floor(f * e ** .8 * 5 + .5) / 5; V += v * .3; T[g.tint] += v
    V = np.minimum(V, 1.3)[..., None]; c = o[..., :3] * V + np.clip(T["a"], 0, 1.4)[..., None] * GLOW[R][0] * .6 + np.clip(T["q"], 0, 1.4)[..., None] * GLOW[R][1] * .6; o[..., :3] = np.clip(np.floor(c / 4 + .5) * 4, 0, 255); return o.astype(np.uint8)
def hero(im, h, L, R, amb=.8, cam=0): a, (x, y) = HE.pose(h); HE.paste(im, Image.fromarray(lit(np.array(a), L, x, y, R, amb)), x - cam, y)
def person(c, p, x, y, L, dim=0., k=1.0, dark=2.3):
    """把一个人放进画板，按他站的地方打光。离灯远，整个人就沉下去 dark 档"""
    from .people import copy, CX, FY
    p = copy(p); X, Y = round(x - CX), round(y - FY); p.cx += X; p.cy += Y; p.k *= k; e = sum(g.at(p.cx, p.cy)[0] for g in L); p.l -= dark * np.clip(1 - e / .85, 0, 1); light(p, L, .46, 1.4, .55, .5); p.l -= dim; c.over(p, X, Y)
def floor(c, y, seed=3, l=2.4):
    """磨光的大石板，一块一个整面，只差一点点明暗；近处的板子大。接缝有几条磨平了"""
    r = rng(seed, 77); c.rect(0, y, c.w, y + 2, "stone", l + 1.2); c.ny[y:y + 2] = -1; y0 = y + 2
    for h, w in ((9, 58), (14, 84), (40, 118)):
        x = -int(r.integers(0, w))
        while x < c.w:
            k = int(w * r.uniform(.85, 1.2)); a, b, e = max(0, x), min(c.w, x + k), min(c.h, y0 + h)
            if b > a and e > y0: c.rect(a, y0, b, e, "stone", l - .9 + r.uniform(-.08, .08)); c.ny[y0:e, a:b] = -.45; c.shade(c.box(b - 1, y0, b, e), -.6 if r.random() < .6 else 0)
            x += k
        if y0 + h < c.h: c.l[y0 + h - 1] -= .55 * (noise(3, c.w, 40, 9, seed + h)[1] > -.35)
        y0 += h
    b = c.Y >= y + 2; wob = noise(c.h, c.w, 26, 7, seed + 3); c.cx[b] += (wob * 9)[b]; c.l[b] += (noise(c.h, c.w, 90, 12, seed + 5) * .2)[b]; c.shade(c.box(0, y + 2, c.w, y + 4), -.5)
def wetfloor(im, y0, k=.2, rays=(), col=(1, 1, .9)):
    """地是磨光的石头：照一点点上面的东西，灯底下拖一道亮。只有这一点，比街上的水暗得多"""
    o = np.array(im).astype(float); H = o.shape[0]; src = o.copy()
    for y in range(y0 + 2, H):
        d = y - y0; s = max(0, y0 - 1 - round(d * 1.7)); off = int(round(math.sin(d * .9) * .8)); q = k * (1 - d / (H - y0) * .75); o[y, :, :3] = o[y, :, :3] * (1 - q * .4) + np.roll(src[s, :, :3], off, 0) * q
        for x, w, a in rays:
            r = rng(int(x), d // 3); ww = w * r.uniform(.5, 1.1); u = int(x + off + r.integers(-1, 2)); p, e = max(0, round(u - ww)), min(o.shape[1], round(u + ww)); o[y, p:e, :3] += np.array(col) * a * (1 - d / (H - y0)) * 40
    return Image.fromarray(np.clip(np.floor(o / 3 + .5) * 3, 0, 255).astype(np.uint8))
