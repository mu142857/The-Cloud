#!/usr/bin/env python3
"""试看场景的素材：python3 tools/sand_look_bake.py [外 棚]，约 40 秒，出到 art/sand_look/<哪一套>/。

每套一个文件夹：几张层 + 一个 look.json。场景只认文件夹，颜色全在里面，脚本里没有。用哪一套写在 data/sand_look.json（外：街上，里：棚子里）。
look.json 的「层」和定调的 层.json 一样是 文件、速度、叠亮。多出来的都可以不写，不写就照图直接画：
  在右    太阳在这一列右边老远时的样子（文件 = 太阳在左边老远）
  迎光    太阳正在这一列头顶时的样子。走动时按离太阳多远，在远、近两张之间换
  影      整片都在影子里的样子（只有地用）
  种      层 / 地 / 东西 / 光柱 / 沙尘；人前：章鱼画在这层后面；热浪 [从哪行, 到哪行, 晃几像素]
  亮边    {第几种边: 顶、顶二、侧、侧二 = [底色第几档, 贴着太阳再加几档, 衰减多宽]}，第几种记在图的 A 里：255 不勾，254 是 1……颜色在 rim.png
直接调 ../云/tools/sand_town/定调一屏/ 的画法，不改它们；定稿.py 改了，重跑这个就跟上。
"""
import sys, json
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]; KEY = HERE.parent / "云/tools/sand_town/定调一屏"
sys.path.insert(0, str(KEY))
from 底子 import *
ART = HERE / "art/sand_look"
FARX = 400                                    # 「太阳远」按离太阳 400 像素算
class Sun:
    """顶替脚本里的太阳 x：不管哪一列，X - 太阳 都等于 dx。整张图就成了「每一列都离太阳这么远」的样子。"""
    __array_ufunc__ = None
    def __init__(s, dx, at): s.dx, s.at = dx, at          # at：真的太阳在哪，画法里要比「在太阳哪一边」的时候用
    def __rsub__(s, X): return np.full(np.shape(X), float(s.dx)) if np.ndim(X) else float(s.dx)
    def __sub__(s, X): return -s.__rsub__(X)
    def __gt__(s, x): return s.at > x
    def __lt__(s, x): return s.at < x
def three(f, at):
    """同一层画三遍：太阳在左边老远、在右边老远、正在头顶。f 收一个太阳 x。"""
    return [f(Sun(dx, at)) for dx in (-FARX, FARX, 0)]          # X - 太阳 是负的，就是太阳在右边
class Set:
    def __init__(s, key): s.dir = ART / key; s.dir.mkdir(parents=True, exist_ok=True); s.rows = []
    def png(s, n, a): Image.fromarray(a).save(s.dir / f"{n}.png"); return f"{n}.png"
    def add(s, n, v, a, left=None, near=None, shade=None, **k):
        q = dict(文件=s.png(n, a), 速度=v, 叠亮=k.pop("叠亮", False))
        for key, im in (("在右", left), ("迎光", near), ("影", shade)):
            if im is not None: assert ((im[..., 3] > 0) == (a[..., 3] > 0)).all(), n; q[key] = s.png(n + {"在右": "_l", "迎光": "_near", "影": "_shade"}[key], im)
        s.rows.append({**q, **k}); return q
    def done(s, **k): (s.dir / "look.json").write_text(json.dumps({**k, "层": s.rows}, ensure_ascii=False, indent=1))
def code(a, m, k):
    """不透明的地方记上是第几种边（0 不勾亮）。"""
    a = a.copy(); a[m & (a[..., 3] > 0), 3] = 255 - k; return a
def rgb(c): return [int(v) for v in np.asarray(c).reshape(-1)[:3]]
ROAD = [[-300, 8, 260, 330, 620, 1100, 1240, 1480], [round(y - 405.2 + 224, 2) for y in (415, 411.8, 406, 405.2, 402, 408, 405.2, 400.4)]]

# ---------------------------------------------------------------- 两套都用的
def dust_tiles(s):
    """横着能循环的沙尘：R 一大片一大片，G 细一点的丝，B 单颗的沙粒。512×128，不带颜色。"""
    w, h = 512, 128
    def ring(sx, sy, seed, o=3):
        a = fbm(w + 128, h, sx, sy, seed, o); t = np.clip(np.arange(128) / 127., 0, 1)[None]; b = a[:, :w].copy(); b[:, :128] = a[:, w:] * (1 - t) + a[:, :128] * t; return b
    f = lambda a: ((a - a.min()) / (a.max() - a.min()) * 255).round()
    r = np.random.RandomState(4); g = np.zeros((h, w))
    for i in range(150): g[r.randint(0, h), r.randint(0, w)] = r.choice([255, 255, 160, 110])
    return s.png("dust", np.dstack([f(ring(74, 17, 3)), f(ring(38, 3.4, 9)), g]).astype(np.uint8))
def warm(C):
    """丙的梅子紫换成定稿那种深红褐：明暗不动，只换色相。"""
    C.I = ramp([(.155, .034, 352), (.195, .046, 6), (.245, .056, 16), (.305, .064, 24), (.375, .074, 30), (.46, .085, 37), (.58, .092, 48), (.73, .085, 62), (.87, .06, 78), (.96, .03, 90)], 19); C.OUTG = ramp([(.60, .098, 46), (.70, .088, 56), (.80, .074, 67), (.89, .054, 78), (.95, .034, 88)], 9)
    C.lit_im.__defaults__ = (.46, 1.12, (.012, .018), (.016, .008))              # 台子上的货，暗处原来往蓝里偏
def bare(C):
    """丙的草棚，棚外那棵树和它的影子不要：外面那条街上，树在老远。"""
    keep, og = C.deadtree, C.OUTG[0].copy(); C.deadtree = lambda k=1: Tone(360, 270); C.OUTG[0] = C.OUTG[5]
    try: l, wl = C.shed(); C.roof(l); return l, wl
    finally: C.deadtree = keep; C.OUTG[0] = og
def shed_mouth():
    """丙的草棚左头那一截（棚檐、柱子、第一幅草帘），给外面那条街的东头用。返回图和它左上角在丙里的 x。"""
    import 丙 as C
    warm(C); l, wl = bare(C); X, Y = l.grid(); x0, x1 = C.X0 - 18, C.X0 + 100; q = (X >= x0) & (X < x1) & (l.a[..., 3] > 0) & (Y < wl[None] + 3)
    g = Y > (wl - 7)[None]; post = np.abs(X - C.X0 - 16) < 7; q &= ~g | post
    a = l.a.copy(); a[~q] = 0; o = int(l.off); return a[:, o + x0:o + x1], x0 - C.X0

# ---------------------------------------------------------------- 外面：定稿的飞船那一段
def cast_map(things, wl, off, k):
    """影子查的图：R 抹掉细节的形状，G 稍微抹一下的（贴着脚用），B 那一列的影子有多长（像素 × 4）。做法照 定稿.py 的 cast()。"""
    w = things.shape[1]; Y = np.arange(H)[:, None]; xi = np.arange(w); fy = np.clip(wl.round().astype(int) - 3, 0, H - 1); foot = things[fy, xi] | things[fy - 1, xi]
    M = things | (foot[None] & (Y >= wl[None] - 5)); top = np.where(things.any(0), things.argmax(0), wl); hi = wl - top
    hi = np.array([hi[max(i - 45, 0):i + 46].max() for i in range(w)]); return np.dstack([box(box(M * 1., 5), 4) * 255, box(M * 1., 2) * 255, np.broadcast_to(np.clip(hi / k, 8, 60) * 4, M.shape)]).round().astype(np.uint8)
def out():
    import 定稿 as F
    s = Set("out"); WX, SX, SY, SV = F.WX, F.SX, F.SY, F.SV; G = F.G; tower = F.tower
    lay = lambda f: [l.a for l in three(f, SX)]
    s.add("sky", SV, F.sky().a); l, r, n = lay(F.far); s.add("far", .08, r, l, n, 光宽=[170, .8], 热浪=[150, 200, 2.0])
    l, r, n = lay(F.dust); s.add("dust_far", .22, r, l, n, 光宽=[140, 1.0], 热浪=[170, 206, 1.8])
    F.tower = lambda *a, **k: tower(*a, **{**k, "rim": False})                              # 石柱的亮边现勾
    try: l, r, n = lay(F.ridgeA)
    finally: F.tower = tower
    X, Y = Lay(.42).grid(); m = np.zeros(X.shape, bool)
    for x, w, y in ((118, 15, 182), (146, 11, 186), (-250, 22, 176), (706, 19, 184), (672, 14, 184)): m |= (np.abs(X - x) < w) & (Y < y)
    s.add("ridge_a", .42, code(r, m, 1), l, n, 光宽=[120, .8], 热浪=[196, 216, 1.0], 亮边={"1": dict(侧=[7, 1.5, 90])})
    s.add("halo", SV, F.halo().a, 叠亮=True)
    l, r, n = lay(F.ridgeB); s.add("ridge_b", .70, r, l, n, 光宽=[120, .8])
    s.rows.append(dict(文件="dust.png", 速度=.85, 叠亮=False, 种="沙尘", 高=[150, 232], 风=[14, 23], 浓=1.7, 光宽=[150, .9]))
    # 地：没有影子的三张、整片在影子里的一张；起伏（泥块、车辙）另存，影子的边照它错开
    near = lambda sx, part: F.near(sx=sx, who=False, part=part).a
    l, r, n = [near(Sun(dx, SX), "晒") for dx in (-FARX, FARX, 0)]; sh = near(Sun(200, SX), "影"); L1 = Lay(1.0); xs = L1.X(); wl = walk(xs + WX); g = F.relief(L1, wl); d = np.arange(H)[:, None] - wl[None]
    s.png("relief", np.dstack([np.clip((g["块"] + .5) * 255, 0, 255), 128 + g["辙"] * 60 - g["辙边"] * 60, np.clip(100 + d * 2, 0, 255)]).round().astype(np.uint8))
    s.add("ground", 1.0, r, l, n, sh, 种="地", 光宽=[210, 0])
    # 东西：不勾亮边，第几种边记在 A 里。东头那栋车马店让给草棚的棚口
    o = near(SX, "东西"); x = xs[None]; o[:, xs >= 897] = 0; k = o[..., 3] > 0; q = Lay(1.0); mouth, dx = shed_mouth(); q.paste(relight(mouth, lambda L: .06 + L * .86, (.012, .008), 1.0), 870 + dx, 0); t = q.a[..., 3] > 0; t &= ~k; o[t] = q.a[t]; o[k | t, 3] = 255
    for a, b, c in ((-400, -200, 4), (100, 262, 1), (262, 520, 2), (520, 852, 3)): o = code(o, (x >= a) & (x < b) & k, c)
    o = code(o, t, 5); s.add("things", 1.0, o, 种="东西", 人前=True, 亮边={"1": dict(顶=[9, 0, 100], 顶二=[5, 2, 150], 侧=[8, 0, 100], 到=214), "2": dict(侧=[0, 10.8, 110], 侧二=[0, 6, 110]), "3": dict(顶=[9, 0, 100], 顶二=[5, 2, 150]), "4": dict(侧=[4, 5, 90]), "5": dict(顶=[6, 3.9, 140])})
    s.png("cast", cast_map(o[..., 3] > 0, wl, 480, 2.1))
    s.rows.append(dict(文件="dust.png", 速度=1.12, 叠亮=False, 种="沙尘", 高=[186, 268], 风=[25, 38], 浓=.9, 光宽=[130, .9], 沙粒=True))
    s.add("front", 1.35, F.front().a); dust_tiles(s); s.png("rim", np.concatenate([ramp([(.44, .09, 34), (.62, .11, 46), (.80, .095, 64), (.94, .055, 84)], 8), np.array([rgb(F.RIM2), rgb(F.RIM)], np.uint8)])[None])
    s.done(名="外", 路=ROAD, WX=WX, 站=312, 走=[-460, 955], 镜头=[-480, 480], 东门=dict(过=908, 去="里", 到=66),
        光=dict(太阳=[SX, SY], 太阳速度=SV, 影斜=[1.3, 38], 影压=2.1, 尘色=rgb(lch(.78, .072, 50)), 亮尘色=rgb(lch(.94, .060, 82)),
            章鱼=dict(晒=[.90, .005, .99, 1.15, .020, .018], 影=[.66, .0, .84, .95, .014, .004], 亮边=rgb(F.RIM2), 顶边=rgb(F.RIM), 亮边二=rgb(lch(.70, .165, 44)), 影边=rgb(lch(.44, .11, 34)))))

# ---------------------------------------------------------------- 棚子里：丙的草棚和光柱
def shed():
    import 丙 as C, 定稿 as F
    s = Set("shed"); warm(C)
    l, wl = bare(C)
    # 棚外头用定稿的天和远山，同一个太阳，只是被草帘挡住了
    s.add("sky", F.SV, F.sky().a); s.add("far", .08, F.far().a, 热浪=[150, 200, 2.0]); s.add("dust_far", .22, F.dust().a, 热浪=[170, 206, 1.8]); s.add("shed", 1.0, l.a, 种="东西", 人前=True)
    b = Lay(1.0); X, Y = b.grid(); y0 = float(C.YR(np.array(166.))); n = noise(b.w, H, 60, 22, 5) - .5; q = X - (Y - y0) * C.SL; ok = (Y > y0 - 12) & (Y < walk(X + C.WX) + 4)
    m = ok & (q > C.HOLE[0] - 1) & (q < C.HOLE[1] - 3); b.a[m, :3] += np.array((30, 23, 13), np.uint8); b.a[m, 3] = 255; m = ok & (q > C.HOLE[0] + 5 + n * 8) & (q < C.HOLE[0] + 17 + n * 12); b.a[m, :3] += np.array((20, 15, 9), np.uint8)
    for a, k in C.SLIT: z = X - (Y - 40) * C.SL; m = (np.abs(z - a) < k) & (Y > C.YR(X) + 4) & (Y < 205); b.a[m, :3] += np.array((13, 9, 6), np.uint8); b.a[m, 3] = 255
    s.add("beam", 1.0, b.a, 种="光柱", 叠亮=True)
    r = np.random.RandomState(9); t = np.zeros((128, 64), np.uint8)       # 尘：横 = 光柱里从左到右，竖 = 往下。左半张慢的，右半张快的
    for i in range(30): x, y, z = r.randint(0, 32) + 32 * (i % 2), r.randint(0, 128), r.choice([255, 255, 150]); t[y, x] = z; t[(y + 1) % 128, x] = z if r.rand() < .22 else t[(y + 1) % 128, x]
    s.png("motes", t); s.add("front", 1.35, C.front().a)
    s.done(名="里", 路=ROAD, WX=C.WX, 站=int(sum(C.HOLE) / 2 + (212 - y0) * C.SL) + 2, 走=[-30, 470], 镜头=[-70, 40], 西门=dict(过=6, 去="外", 到=852),
        光=dict(光柱=[*C.HOLE, y0, C.SL], 棚=[C.X0, C.X1], 缝=C.SLIT, 影色=[rgb(C.I[5]), rgb(C.I[1]), rgb(C.OUTG[0])], 粒色=[96, 82, 58],
            章鱼=dict(晒=[1.20, -.09, 1.0, 1.12, .012, .016], 影=[.70, 0, .9, .95, .01, -.004], 亮边=rgb(F.RIM2), 顶边=rgb(F.RIM), 亮边二=rgb(F.RIM2), 影边=rgb(F.RIM2))))

JOBS = dict(外=out, 棚=shed)
if __name__ == "__main__":
    from multiprocessing import get_context
    with get_context("fork").Pool(3) as p: [q.get() for q in [p.apply_async(JOBS[k]) for k in sys.argv[1:] or JOBS]]
    f = HERE / "data/sand_look.json"; J = json.loads(f.read_text()) if f.exists() else {}
    if "外" not in J: f.write_text(json.dumps(dict(外="out", 里="shed", 变暗用=.3, 换场用=.35), ensure_ascii=False, indent=1))
