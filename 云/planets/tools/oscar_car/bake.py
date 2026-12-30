"""把车厢导出给游戏：在 云/planets/tools 里跑 python -B -m oscar_car.bake，写到 planets/art/oscar/metro/car/。画法全在 shell.py、folk.py，这里只管装箱。
每张数据图上下两半一样大，shader 是 scripts/oscar_metro/car.gdshaderinc：
  上半 红=材料×15，绿=没点灯时第几档（(l+6)×14），蓝=棚顶的灯加几档（(d+4)×19）
  下半 红绿=朝向（±1 → 0..255，已经乘过收光系数），蓝=染多少暖光，透明度=255 平常 / 170 不收车外的光 / 100 映在玻璃里要补成后脑勺
lut.png 一行一种材料，前 12 格是十二档颜色，第 13 格红=背光最暗到第几档（×50，0 是不管）。car.json 是每样东西在图里和车里的位置。"""
import json, numpy as np
from PIL import Image
from .kit import *
from . import shell as S, folk as F, shot as X
DIR = ROOT / "planets/art/oscar/metro/car"; W, H = S.W, S.H
WARM = dict(body=(.62, 1.2, X.AMB), folk=(.42, 1.3, X.AMB), near=(.10, 1.25, 1.6))
def split(c, kind="body", L=None):
    """打光拆成两份：不点灯的底，灯加上去的量。返回上下两半叠好的 RGBA"""
    face, side, amb = WARM[kind]; on = (c.m > 0) & (c.k > .15); c.q[:] = 0; c.a[:] = 0; assert not c.j.any(); c.l[on] -= amb; k = np.minimum(1, c.k); nx, ny = c.nx * k, c.ny * k
    base = c.l - c.ny * .5 * c.k; light(c, S.lamps(1.0) if L is None else L, face, side, .30, .5); d = c.l - base; full = c.m > 0; q = lambda v, a, b: np.clip(np.round((v + a) * b), 0, 255)
    assert not full.any() or -4 < d[full].min() and d[full].max() < 9.4 and -6 < base[full].min() and base[full].max() < 12, (d[full].min(), d[full].max(), base[full].min(), base[full].max())
    flag = np.where(c.k > .15, 255, np.where((c.k > .1) & (c.k < .14) & (c.m == M["robe"]), 100, 170)); z = np.zeros((c.h, c.w))
    up = np.dstack([c.m * 15., q(base, 6, 14), q(d, 4, 19), z + 255]); dn = np.dstack([q(nx, 1, 127.5), q(ny, 1, 127.5), q(c.a, 0, 255), flag + z]); up[~full] = 0; dn[~full] = 0; return np.vstack([up, dn]).astype(np.uint8)
def save(n, a): Image.fromarray(np.asarray(a).astype(np.uint8), "RGBA").save(DIR / f"{n}.png")
def two(parts, w, h):
    """把几块叠好的图摆进一张大的，上半、下半各摆一份"""
    o = np.zeros((h * 2, w, 4), np.uint8)
    for a, x, y in parts: hh = a.shape[0] // 2; o[y:y + hh, x:x + a.shape[1]] = a[:hh]; o[h + y:h + y + hh, x:x + a.shape[1]] = a[hh:]
    return o
def lut():
    o = np.zeros((len(NAMES), 16, 4), np.uint8); o[..., 3] = 255
    for i in range(1, len(NAMES)): o[i, :12, :3] = np.floor(rgb(RAMP[i]) + .5); o[i, 12, 0] = round(X.LOW.get(NAMES[i], 0) * 50)
    save("lut", o)
def body():
    c = S.build("", (0., None), -1); c.over(S.seats(K(W, H))); save("body", split(c))
    d = K(W, H); S.leaf(d, 552 - 27, -1); S.leaf(d, 552, 1); full = d.m > 0; d.shade(d.box(525, 82, 579, 84), -.9); d.shade(d.box(525, 82, 526, 228), -.7); d.m[:, :525] = 0; d.m[:, 579:] = 0; a = split(d); save("leaf", two([(np.vstack([a[82:228, 525:579], a[270 + 82:270 + 228, 525:579]]), 0, 0)], 54, 146))
    s = split(S.straps(K(W, H), 0, 0, 1, True)); save("straps", np.vstack([s[85:125], s[355:395]]))
def near(law):
    c = K(760, 270); F.near_left(c, law); r = K(760, 270); F.near_right(r, law); c.over(r); L = [Light(133, 60, 1.5, 110, 40, "a"), Light(262, 60, 1.8, 110, 40, "a"), Light(507, 60, 1.2, 110, 40, "a")]; save("near_law" if law else "near_zoo", split(c, "near", L))
# ---------------------------------------------------------------- 乘客
def cell(c, x, y): c.cx += x; c.cy += y; c.X += x; c.Y += y; return split(c, "folk")
def copy(c): return X.dup(c)
ZOO = np.array(Image.open(ROOT / "planets/art/oscar/metro/riders.png").convert("RGBA"))
def beast(row, f, flip):
    """动物：站台那几位的坐姿，灰度读成档位，和律师一样的布。原图两边各描了一道亮边，取暗的那份，亮边由车里的灯重新打"""
    p = ZOO[row * 100:row * 100 + 100, f * 112:f * 112 + 112]; on = p[..., 3] > 0; g = np.minimum(p[..., 0], p[..., 1]).astype(float); c = K(112, 100); c.round(on, "robe", 3, 5, contact=False); lit = (p[..., 0] > 225) & (p[..., 0] < 248) & on
    c.l[on] = np.interp(g, (20, 50, 90, 130, 165, 200, 255), (2.4, 4.2, 6.0, 7.6, 8.8, 9.6, 10.2))[on]; c.k[on] = .85; c.nx[on] *= .9; top = on & ~np.roll(on, 1, 0); c.ny[top] = -1; c.put(lit, "rain", 8.4, 0)
    if flip: c.flip()
    return c
LAWYERS = [("公文包", 106, 0, -.4, 1), ("摊手", 49, 0, 0, 1), ("手机", 216, 0, .2, 1), ("拄杖", 266, 1, 0, 5), ("手机二", 467, 1, 0, 1), ("背包", 594, 0, 0, 1), ("手机", 638, 1, 0, 1)]
CREWS = [[(2, 60, 0), (3, 226, 0), (1, 301, 1), (0, 499, 1), (4, 622, 0)], [(0, 226, 0), (2, 301, 1), (3, 499, 1), (5, 112, 0), (1, 666, 1)]]     # [哪只, 坐在哪, 翻不翻]
def crowd(law):
    parts, J, y = [], dict(people=[]), 0; full = lambda fn: (lambda c: (fn(c), split(c, "folk"))[1])(K(W, H))
    crop = lambda a: np.vstack([a[128:232], a[270 + 128:270 + 232]])
    def back(c): F.umbrella(c, 54, 176, 227) if law else None
    def front(c):
        if law: F.briefcase(c, 224, 227, 25, 16); F.umbrella(c, *F.DRIP, 3.4); F.briefcase(c, 662, 227, 24, 17, "leather", 3)
        else: F.briefcase(c, 576, 227, 22, 15, "canvas", 4.0)
        F.hook(c, F.DRIP[0] + 3, F.DRIP[1] - 4)
    for n, fn in (("back", back), ("front", front)): parts.append((crop(full(fn)), 0, y)); J[n] = y; y += 104
    if law:
        for who, x, flip, tone, nods in LAWYERS:
            w = F.lawyer(who, 0).w; J["people"].append(dict(at=[x, 128], cell=[0, y, w, 104], n=16, nod=nods, crew=0))
            for n in range(nods):
                for f in range(16): parts.append((cell(copy(F.lawyer(who, f, bool(flip), n, tone)), x, 128), f * w, y))
                y += 104
        J["paper"] = [471 - 12, 156 - 6, 0, y, 28, 34, 9]                      # 第 0 格摊着，1–8 翻页
        for i in range(9): c = K(W, H); F.newspaper(c, 471, 156, i / 9); a = split(c, "folk"); parts.append((np.vstack([a[150:184, 459:487], a[420:454, 459:487]]), i * 28, y))
        y += 34
    else:
        for crew, who in enumerate(CREWS):
            for row, x, flip in who:
                J["people"].append(dict(at=[x - 56, 129], cell=[0, y, 112, 100], n=4, nod=1, crew=crew)); [parts.append((cell(beast(row, f, flip), x - 56, 129), f * 112, y)) for f in range(4)]; y += 100
    w = max(x + a.shape[1] for a, x, _ in parts); n = "folk_law" if law else "folk_zoo"; save(n, two(parts, w, y)); print(n, w, y * 2); return J
# ---------------------------------------------------------------- 玻璃
def mirror():
    g = np.zeros((H, W, 4))
    for p, q in ((60, 74), (188, 200), (312, 326), (452, 464), (572, 584)): g[60:162, p:q] = (66, 46, 28, 130)
    g[118:121] = (74, 52, 32, 120); save("mirror_bars", g[56:166]); g[:] = 0; Y, X_ = np.mgrid[:H, :W]
    for x, p in S.LAMPS:
        if p > 0:
            for rx, ry, col, al in ((15, 12, (120, 74, 32), 150), (10, 8, (206, 146, 74), 210), (6, 5, (250, 220, 160), 255)): g[((X_ - x - 16) / rx) ** 2 + ((Y - 70) / ry) ** 2 <= 1] = (*col, al)
    save("mirror_lamps", g[56:166]); b = np.zeros((H, W, 4))
    for i, (x0, x1) in enumerate(S.WINS):                                    # 停在玻璃上的雨珠：底下亮，大小不一，靠边靠下的多
        r = rng(300, i); w = x1 - x0
        for j in range(int(w * .95)):
            x = x0 + 5 + int(r.beta(.8, .8) * (w - 11)); y = 63 + int(r.beta(1.5, .95) * 97); big = r.random() < .22; lv = r.uniform(.14, .4)
            if big and y < 160: b[y, x:x + 2] = (0, 0, 0, 51); b[y + 1, x:x + 2] = (190, 214, 204, 255 * min(.75, lv * 2))
            b[y, x] = (150, 182, 170, 255 * lv)
    save("beads", b[56:166])
    for n, p, top in (("hero_back", "art/characters/hero/hero_small.png", 0), ("robe_back", "planets/art/oscar/robe/robe_small_C.png", 4)):
        h = np.array(Image.open(ROOT / p).convert("RGBA"))[:72 + top, :80]; o = np.zeros((80, 184, 4), np.uint8); o[4 - top:76, 54:134] = h; b = X.back_of(o); save(n, b[:, 50:130])     # 脚底在 (41, 70)
if __name__ == "__main__":
    DIR.mkdir(exist_ok=True); lut(); body(); near(True); near(False); mirror()
    J = dict(_note="tools/oscar_car/bake.py 写的，别手改", w=W, wins=S.WINS, doors=S.DOORS, bench=[366, 392, 418], lamps=[[x, p] for x, p in S.LAMPS], straps=S.STRAPS, rail=S.RAIL, drip=F.DRIP, rows={n: M[n] for n in ("rain", "pale", "tunnel", "lamp")}, law=crowd(True), zoo=crowd(False))
    (DIR / "car.json").write_text(json.dumps(J, ensure_ascii=False, indent=1) + "\n"); [print(p.name, Image.open(p).size, p.stat().st_size // 1024, "KB") for p in sorted(DIR.glob("*.png"))]
