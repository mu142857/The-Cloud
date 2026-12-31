"""3、4、5、6 四层，按门后头的星球重画。一层一种房子：
3 柜台＝铁和玻璃的暖房，长满了；4 候车厅＝高得看不见顶的浅色石厅，菌子爬上来；5 过夜廊＝矮木屋，雪灌进来、云漫进来；6 出发口＝没有墙的石廊，沙子和一扇大门。
横坐标和 halls.py 一样：一格一格世界，脚下那条线在第 238 行。电梯门洞的位置、尺寸不动，只换门套的料子。"""
import math, sys, numpy as np
from .halls import *
from .halls import _h
from .nature import *
from . import gates as G, far as FA, floors as W, walls as V
from .sky import window
class Floor(Hall):
    def __init__(s, f, w, lob): super().__init__(f); s.w, s.lob = w, lob; s.gates = []; s.lamps = []; s.dy = 8; s.phase = 0; s.fog = None; s.glass = None; s.gl = None; s.mounds = []
def lift_in(c, f, lob, mat, seed=0):
    """电梯门套：结构照旧，料子换成这一层的"""
    k = K(480, H); W.surround(k, f)
    if mat: k.m[np.isin(k.m, [M["stone"], M["marble"]])] = M[mat]
    c.over(k, lob); return k
def glaze(s, c, b): s.glass = b; c.l[b] = -90            # 玻璃先记个数，后画的东西盖上去它就不是玻璃了
def put_gates(s, c, L):
    for id, x in s.gates_: g = G.MAKE[id][0](x); G.MAKE[id][1](c, g); s.gates.append(g); L += g.L
def finish(s, c, L, floor, ground=2.2, face=(.52, 1.25, .5), seed=3, amb=0., soft=1.0, cap=4.4):
    """打光 → 挖洞 → 铺地 → 画长在前头的东西"""
    s.L = L
    if s.glass is not None: s.glass = s.glass & (c.l < -60); c.l[s.glass] = 1
    V.fine(c); c.l -= amb; light(c, L, *face, cap=cap); holes = s.glass.copy() if s.glass is not None else np.zeros((H, s.w), bool)
    for g in s.gates: holes |= g.hole & ~s.keep if hasattr(s, "keep") else g.hole
    c.m[holes] = 0; g_ = K(s.w, H); floor(g_); light(g_, L, .5, 1.1, .45, cap=cap)
    for g in s.gates: pool(g_, g.x, FL, g.half * 1.3, 1.0, g.tint, 3, 34)
    c.over(g_); x = s.lob; c.m[c.box(x + W.G0, W.GT, x + W.G1, 230)] = 0; k = K(480, H); W.sill(k); light(k, [Light(q.x - x, q.y, q.p, q.r, q.z, q.tint) for q in L], .5, 1.2, .5); c.over(k, x); s.holes = holes; return c
def over(s, c, L, *fs):
    """长在前头、但人走在它前面的东西：直接画进墙。雪坡、沙坡也在这里，压住脚的那一条由 lip() 从同一张上裁"""
    o = K(s.w, H); [f(o) for f in fs]
    for g in s.gates:
        G.MAKE[g.id][2](o, g)
        if g.id in G.SHAPE: s.mounds.append(G.SHAPE[g.id](g) + ({"snow": (g.x - 168, g.x + 196), "canyon": (g.x - 176, g.x + 170)}[g.id]))
    light(o, L, .4, 1.3, .5, cap=4.2); s.top = o; c.over(o); s.canvas = c
FEET = 240                                                                 # 平地上脚踩在哪一行
def mound(s, o, x0, x1, top, bot, *a, **k): s.mounds.append((top, bot, x0, x1)); heap(o, x0, x1, top, bot, *a, **k)
def ground(s):
    """每一列脚踩在哪一行：平地 240，坡上在脊线下面 5 行，脚正好陷在表面那一层里"""
    if not hasattr(s, "gr"):
        T = np.full(s.w, 999.)
        for top, _, x0, x1 in s.mounds: X = np.arange(max(0, x0), min(s.w, x1)); T[X] = np.minimum(T[X], [top(x) for x in X])
        s.ridge = np.round(T); s.gr = np.minimum(FEET, np.round(ndi.gaussian_filter1d(np.minimum(T, FEET - 5), 2.5)) + 5).astype(int)
    return s.gr
def lip(s):
    """压在脚前面的那一条：从坡上原样裁下来，只盖住脚底那一两行。再高，躺在地上的触手尖就只剩一截一截露出来"""
    g = ground(s); o = np.array(s.top.image()); n = np.where(noise(3, s.w, 26, 9, 77)[1] > .1, 1, 0); Y = np.arange(H)[:, None]; m = np.zeros((H, s.w), bool)
    for top, bot, x0, x1 in s.mounds: m[:, max(0, x0):x1] = True
    q = m & np.isin(s.top.m, [M["snow"], M["dune"], M["frost"]]) & (Y >= s.ridge[None]) & ((Y >= (g - n)[None]) | (Y >= FEET + 2)); o[~q] = 0; return Image.fromarray(o)
# ---- 会动的：一圈几帧，一帧 100 毫秒。后：画在人后面；前：盖住脚 ----
CAT = [(0, 0, 0), (0, 0, 1), (0, 0, 2), (1, 0, 0), (2, 0, 0), (0, 1, 0), (0, 2, 0)]      # 猫的七格：耳朵、眼睛、背矮几格
TURNS = {"river": 20, "cloud": 32, "reed": 28, "cat": 7}
def live(s, id, i):
    """第 i 帧：[(前还是后, 整层大小的画布)]"""
    g = next(g for g in s.gates if g.id == id); t = i / TURNS[id]; new = lambda: K(s.w, H); lit_ = lambda o: light(o, s.L, .4, 1.3, .5, cap=4.2) or o
    if id == "river": o = new(); G.river_live(o, g, t); lit_(o); a = V.dup(o) if hasattr(V, "dup") else dup_(o); a.m[~a.box(0, FL, s.w, FL + 4)] = 0; return [("后", o), ("前", a)]
    if id == "cloud": a, b = new(), new(); G.cloud_live(a, g, t, (0, 1)); G.cloud_live(b, g, t, (2, 3)); lit_(a); lit_(b); return [("后", a), ("前", b)]
    if id == "reed": o = new(); G.reed_live(o, g, t); lit_(o); return [("后", o)]
    if id == "cat": o = new(); e, y, l = CAT[i]; G.cat_live(o, g, 0., e, y, l); lit_(o); return [("后", o)]
def dup_(c):
    from .cab import dup
    return dup(c)
_lv = {}
def live_im(s, id, i):
    k = (s.f, id, i % TURNS[id])
    if k not in _lv: _lv[k] = [(w, o.image()) for w, o in live(s, id, k[2])]
    return _lv[k]
def when(id, b):
    """第 b 拍（一拍 100 毫秒）是第几帧。猫：吸气三拍、呼气三拍、中间停着；耳朵九秒动一次"""
    if id != "cat": return b % TURNS[id]
    q = b % 94
    if q in (60, 62): return 3
    if q == 61: return 4
    q = b % 34; return 0 if q < 12 else 1 if q < 15 else 2 if q < 26 else 1 if q < 29 else 0
# 一粒一粒的：孢子、雪片、漏下来的沙。位置只由时间算，游戏里 drift.gd 用同一组数
def motes(s):
    """[种类, x, y, 往右几格一秒, 往下几格一秒, 活几秒, 错开几秒, 左右晃几格, 大小, 隔多久来一回]"""
    o = []
    for g in s.gates:
        r = rng(g.x, 21)
        if g.id == "fungal":
            for i in range(26): o.append(["spore", round(float(g.x + r.normal(8, 58)), 1), round(float(r.uniform(28, 150)), 1), round(float(r.uniform(-1.5, 3)), 2), round(float(r.uniform(5, 10)), 2), round(float(r.uniform(6, 10)), 2), round(float(r.uniform(0, 12)), 2), round(float(r.uniform(1.5, 4)), 2), 1 + int(r.random() < .3), 0])
        if g.id == "snow":
            for i in range(11): v = r.uniform(24, 38); o.append(["flake", round(float(g.x + r.uniform(-14, 40)), 1), round(float(r.uniform(118, 176)), 1), round(float(-v), 2), round(float(v * r.uniform(.5, .8)), 2), round(float(r.uniform(1.7, 2.6)), 2), round(float(r.uniform(0, 5)), 2), round(float(r.uniform(.6, 1.6)), 2), 1 + int(r.random() < .3), round(float(r.uniform(4.2, 6.4)), 2)])
        if g.id == "canyon":
            for x, w, a, b in ((-31, 1, 0.0, 7.4), (24, 2, 3.1, 9.2), (37, 1, 5.6, 11.0)): X = g.x + x; col = np.nonzero(g.hole[:, X])[0]; o.append(["sand", X, int(col[0]), 0, 120, 3.4, a, int(s.ridge[X]) if ground(s) is not None else 0, w, b])
    return o
TONE = {"spore": ((214, 246, 226), (150, 206, 190)), "flake": ((236, 242, 250), (186, 200, 220)), "sand": ((246, 196, 128), (214, 146, 84))}
def grit(i, s): v = math.sin(i * 12.9898 + s * 4.1) * 43758.5453; return v - math.floor(v)
def drift(im, M_, b, cam=0):
    """第 b 拍那一刻的孢子、雪片、沙"""
    t = b / 10; a = np.array(im)
    def dot(x, y, w, h, c):
        x = int(x) - cam; y = int(y)
        if x + w > 0 and x < a.shape[1] and y + h > 0: a[max(0, y):y + h, max(0, x):x + w, :3] = c
    for k, x, y, vx, vy, life, ph, sw, n, every in M_:
        q = (t + ph) % (every or life)
        if q >= life: continue
        if k == "sand":                                                    # 一股细沙：头先落，尾巴后走；中间一绺一绺长短不一，越往下越散
            top, bot = y, sw; h = min(bot, top + vy * q); u = max(top, bot - vy * (life - q)) if life - q < (bot - top) / vy else top
            c_ = math.floor((u - vy * q) / 9)
            while c_ * 9 + vy * q < h:
                a0 = c_ * 9 + vy * q; v = grit(c_, ph); y0 = max(u, a0); y1 = min(h, a0 + 3 + 8 * v); dx = int((y0 - top) / (bot - top) * 2.4 * (grit(c_, ph + 5) - .3) + .5)
                if y1 > y0 and v > .14: dot(x + dx, round(y0), 1 + (n > 1 and v > .5), round(y1) - round(y0), TONE[k][0 if v > .6 else 1])
                c_ += 1
            if h >= bot: dot(x - 2 - b % 2, bot - 1, 5 + n, 1, TONE[k][0])
            continue
        u = q / life; dot(round(x + vx * q + math.sin(q * 1.7 + ph) * sw), round(y + vy * q), n, n, TONE[k][0 if .15 < u < .8 else 1])
    return Image.fromarray(a)
def finish2(s, c, extra=()): s.wall = c.image(); s.rooms = [(g.room(), g.x, g.top - 2, g.half + 4, g.hole) for g in s.gates] + list(extra); s.rays = [r for g in s.gates for r in g.rays] + s.rays; return s
def fog(s, mask, seed=1, k=26, tone=(150, 178, 166), low=168):
    """玻璃上的水汽：越往下越厚，几道水珠淌过的地方是清的，斜着一片反光"""
    X, Y = np.arange(s.w)[None] + .5, np.arange(H)[:, None] + .5; n = noise(H, s.w, 26, 18, seed) + noise(H, s.w, 7, 6, seed + 1) * .5; v = np.clip((Y - low + 96) / 96 + n * .28, 0, 1); d = noise(3, s.w, 2.2, 9, seed + 2)[1]; clear = (d > .72)[None] & (Y > low - 80 + noise(3, s.w, 5, 9, seed + 3)[1][None] * 60); v = np.where(clear, v * .25, v); a = np.floor(v * 5 + .5) / 5 * k + (((X + Y * .8) % 97) < 9) * 12; o = np.zeros((H, s.w, 4), np.uint8); o[..., :3] = tone; o[..., 3] = np.where(mask, np.clip(a, 0, 255), 0); s.gl = Image.fromarray(o)

# ==== 3 柜台：暖房 ====
def iron_col(c, x, y0, y1, w=9, l=3.6, cap_=66):
    """铸铁柱：细的，有柱脚、柱头，半腰一道箍"""
    c.shade(c.box(x + w // 2 + 1, y0, x + w // 2 + 5, y1), -.6); vbar(c, x - w // 2, y0, y1, w, l, "verdi")
    for y, h, a in ((y1 - 12, 12, 4), (y1 - 16, 4, 2), (cap_, 5, 4), (cap_ + 5, 6, 2), (cap_ + 74, 4, 2)): c.rect(x - w // 2 - a, y, x + w - w // 2 + a, y + h, "verdi", l + .3); bevel(c, x - w // 2 - a, y, x + w - w // 2 + a, y + h, 1, False)
def rib(c, x0, x1, y0, y1, r=2, l=3.4):
    """两根柱子中间的弧拱，拱肩里一只铁圈"""
    m = (x0 + x1) / 2; a = (x1 - x0) / 2; q = c.disc(m, y1, a, y1 - y0) & ~c.disc(m, y1, a - r * 2, y1 - y0 - r * 2) & (c.Y < y1); c.put(q, "verdi", l); e = q & ~np.roll(q, 1, 0); c.l[e] += 1; e = q & ~np.roll(q, -1, 0); c.l[e] -= 1
    for s in (-1, 1): X, Y, R = m + s * (a - 13), y0 + 10, 7; q = c.disc(X, Y, R, R) & ~c.disc(X, Y, R - 2.2, R - 2.2) & ~c.disc(m, y1, a - 1, y1 - y0 - 1); c.put(q, "verdi", l - .2); c.l[q & ~np.roll(q, 1, 0)] += .8
def booth(s, c, a0, a1):
    """售票亭：独个儿立在暖房中间的木亭子，铜皮顶。三个窗口，亮一个半"""
    T = FL - 46; c.shade(c.box(a1, 90, a1 + 9, FL), -1); wood(c, a0, 84, a1, FL, 2.6, 301, "leather")
    B = ((a0 + 16, a0 + 96, "亮"), (a0 + 116, a0 + 188, "报"), (a0 + 204, a0 + 226, "小")); E = [a0 + 5, a0 + 106, a0 + 196, a1 - 5]
    for i, (a, b) in enumerate(zip(E, E[1:])): panel(c, a, T + 8, b, FL - 6, 3.0, 310 + i, "leather", False)
    for a, b, k in B:
        y0 = 100 if k != "小" else 140
        if k == "小": panel(c, a - 5, 98, b + 5, 136, 3, 320, "leather", False)
        frame_(c, a, y0, b, T); s.win.append((a, y0, b, T))
        if k == "亮": [vbar(c, a + 10 + i * 15, y0, T - 24, 2, 4.2) for i in range(5)]; hbar(c, a, b, T - 26, 3, 4.4); hbar(c, a, b, y0 + 18, 2, 4)
        if k == "报": vbar(c, a + 35, y0, T, 3, 4); hbar(c, a, b, y0 + 20, 2, 4)
    for x in E: wood(c, x - 5, 84, x + 5, T, 3.6, x, "leather"); bevel(c, x - 5, 84, x + 5, T, 2, False, .8); wood(c, x - 5, T + 6, x + 5, FL, 3.2, x + 1, "leather"); bevel(c, x - 5, T + 6, x + 5, FL, 2, False, .8)
    wood(c, a0 - 6, FL - 7, a1 + 6, FL, 3, 303, "leather", False); bevel(c, a0 - 6, FL - 7, a1 + 6, FL, 1, False); wood(c, a0 - 8, T - 1, a1 + 8, T + 7, 4.8, 304, "wood", False); c.ny[T - 1, a0 - 8:a1 + 8] = -1; c.shade(c.box(a0 - 4, T + 7, a1 + 4, T + 11), -.9); hbar(c, a0 + 4, a1 - 4, FL - 18, 3, 4.2)
    m = (a0 + a1) // 2; R = c.blob([(a0 - 14, 86, 1), (a0 - 8, 78), (a0 + 16, 68), (m, 63), (a1 - 16, 68), (a1 + 8, 78), (a1 + 14, 86, 1)]); c.shade(c.box(a0 - 6, 86, a1 + 6, 94), -1); c.round(R, "verdi", 4.2, 7); n = noise(c.h, c.w, 5, 40, 305); c.l[R] += (np.round(n * 2) / 2 * .5)[R]
    for x in range(a0 + 4, a1, 29): e = c.path([(x + (x - m) * .10, 88), (x, 64)], 1) & R; c.l[e] += .9; c.l[np.roll(e, 1, 1) & R] -= .9
    hbar(c, a0 - 14, a1 + 14, 85, 3, 4.6)
frame_ = frame_brass = None
def three():
    global frame_
    from .fit import frame as fr; frame_ = fr
    s = Floor(3, 1610, 0); w = s.w; s.gates_ = (("forest", 624), ("river", 1166), ("reed", 1424)); s.win = []; s.dy = -16; s.phase = 120; c = K(w, H); D = 170; TW = (100, 380)
    # 矮石墙，上头全是玻璃
    V.face(c, 0, 0, w, FL, 2.6, 201, "slate", 80, .16, (-.2, .1)); q = c.box(0, D, w, FL); stones(c, q, 202, 31, 15, .1, .8); V.band(c, 0, w, D - 4, 8, 3.8, 203, 5, "slate"); mossy(c, c.box(0, D - 4, w, D + 5), 204, .42, "moss", 3.2, 5); low = c.box(0, FL - 26, w, FL); c.l[low & (c.Y > FL - 20 + noise(3, w, 15, 9, 205)[1][None] * 6)] -= .6; mossy(c, low, 206, .30, "moss", 2.6, 4)
    glass = c.box(0, 0, w, D - 4) & ~c.box(TW[0], 0, TW[1], D) & ~c.box(w - 26, 0, w, D)
    k = K(w, H); cols = (14, 100, 380, 486, 742, 1056, 1286, 1530, w - 26)
    for a, b in zip(cols, cols[1:]):                                       # 细窗棂：每个开间分得不一样
        if (a, b) == TW: continue
        n = max(2, round((b - a) / 38)); [vbar(k, round(a + (b - a) * i / n) - 1, 66 if i % 2 else 18, D - 4, 2, 2.8, "verdi") for i in range(1, n)]; hbar(k, a, b, 66, 3, 3.6, "verdi"); hbar(k, a, b, 121, 2, 3.0, "verdi"); rib(k, a + 4, b - 4, 14, 66)
    hbar(k, 0, w, 5, 7, 3.4, "verdi"); [iron_col(k, x, 0, D - 4) for x in cols if x not in TW + (w - 26,)]; gl = glass & (k.m == 0); k.m[~glass] = 0; c.over(k); glaze(s, c, gl)
    # 电梯井是一座石塔，暖房搭在它两边
    q = c.box(TW[0], 0, TW[1], D); stones(c, q, 207, 40, 18, .2, .7)
    for a, b in ((TW[0] - 5, TW[0] + 9), (TW[1] - 9, TW[1] + 5)): V.jamb(c, a, 0, b, FL, 3.5, a, 3, "slate")
    V.band(c, TW[0] - 6, TW[1] + 6, 20, 9, 3.8, 208, 5, "slate"); mossy(c, c.box(TW[0] - 6, 20, TW[1] + 6, 100), 209, .16, "moss", 3, 5); lift_in(c, 3, 0, "slate"); V.jamb(c, w - 26, 0, w, FL, 3.2, 210, 3, "slate"); mossy(c, c.box(w - 26, 0, w, FL), 211, .3, "moss", 3, 5)
    L = [Light(60, 104, 1.9, 48, 22, "a"), Light(432, 104, 1.9, 48, 22, "a")]
    [W.pend(c, x, 12, 92, "verdi", 10) for x in (60, 432)]
    put_gates(s, c, L)
    booth(s, c, 806, 1042); L += [Light(862, 150, 2.4, 50, 22, "a"), Light(958, 150, .9, 44, 22, "a")]
    plate(c, 861, 12, 987, 60, 0); words3(c, ("回程票", "RETURN TICKETS", "BILLETS RETOUR"), 924, 14, "bone", 6.2, 14); bell_(c, 880, FL - 47); bag(c, 974, FL - 51, 18, 8, 0, "bone", 5, 3, "卷")
    G.tag(c, 752, 98, s.gates[0].words, "slate", 2.2, hang=12); G.tag(c, 1166, 6, s.gates[1].words, "slate", 2.2, hang=0); G.tag(c, 1540, 98, s.gates[2].words, "slate", 2.2, hang=12)
    num(c, 84, FL); wood(c, 10, FL - 22, 66, FL - 17, 4.2, 5, "wood", False); c.ny[FL - 22, 10:66] = -1; [vbar(c, v, FL - 17, FL, 4, 3, "iron") for v in (14, 58)]; bag(c, 30, FL - 31, 22, 17, 0, "plum", 4, 5)
    s.win_ = np.zeros((H, w), bool)
    for a, y0, b, y1 in s.win: s.win_ |= c.box(a, y0, b, y1) & np.isin(c.m, [M["leather"]])
    c.l[s.win_] = -90; s.glass |= s.win_
    def fl_(g): V.ground(g, 0, w, FL, 2.0, 212, "slate"); g.shade(g.box(802, FL + 3, 1050, FL + 7), -.8)
    finish(s, c, L, fl_, amb=.15)
    def green(o):
        for x, y, n in ((26, 12, 62), (39, 12, 34), (118, 28, 58), (128, 28, 30), (356, 28, 44), (372, 28, 86), (462, 12, 70), (500, 12, 40), (706, 12, 58), (770, 12, 38), (1004, 12, 44), (1066, 12, 90), (1078, 12, 40), (1280, 12, 64), (1296, 12, 104), (1312, 12, 46), (1508, 12, 58), (1572, 12, 60), (1588, 12, 96)): vine(o, x, y, n, x, 7, 3.4, 7)
        for x, h in ((98, 20), (392, 30), (474, 40), (494, 26), (514, 34), (786, 24), (1056, 30), (1282, 34), (1300, 22), (1318, 38), (1584, 34)): fern(o, x, FL + 1, x, h, 6)
        for x, h in ((402, 15), (452, 18), (720, 16), (1270, 15), (1574, 17)): fern(o, x, D - 3, x, h, 5, 3.2)
    over(s, c, L, green)
    m = K(w, H); [person(c, n, x, L, dim=d, flip=f) for n, x, d, f in (("stilt", 786, .1, False), ("mossling", 734, .1, False), ("hermit", 1070, .2, True), ("cairn", 1318, .2, False))]
    of = office(330, 120); finish2(s, c, [(of, 862, 100, 40), (dark(of, .34), 958, 100, 36), (dark(of, .5), 1021, 140, 12)]); fog(s, s.glass & ~s.win_, 213, 34); bk = K(w, H); paper(bk, 940, FL - 44); light(bk, L, .5, 1.2, .5); s.behind = bk.image(); s.rays += [(862, 5, .5, (92, 62, 24), 32), (60, 3, .3, (92, 62, 24), 20), (432, 3, .3, (92, 62, 24), 20)]
    def front(n, at_):
        for x in (-6, 436): N_.palm(n, at_(x))
        for x, h in ((722, 44), (1274, 62), (1312, 46), (1540, 70)): fern(n, at_(x), 284, x, h, 7, 1.6); fern(n, at_(x) + 26, 288, x + 1, h * .7, 6, 1.3)
        for x, l_ in ((412, 60), (430, 38), (706, 74), (1050, 52), (1272, 66), (1290, 40), (1590, 70)): vine(n, at_(x), -4, l_, x, 9, 1.7, 9)
    s.front_ = front; return s

# ==== 4 候车厅：浅色的高石厅 ====
def four():
    from . import shot2 as S2
    s = Floor(4, 1396, 916); w = s.w; s.gates_ = (("fungal", 150), ("cat", 842)); s.dy = -4; s.phase = 40; c = K(w, H)
    V.face(c, 0, 0, w, FL - 28, 5.3, 401, "lime", 92, .16, (-.35, .1)); V.dado(c, 0, w, FL - 28, FL, 4.2, 402, True, 74, "lime"); V.band(c, 0, w, FL - 66, 7, 5.8, 403, 5, "lime"); V.damp(c, 0, w, FL - 33, 22, 404, .45)
    wins = ((268, 348), (374, 454), (480, 560), (586, 666), (692, 748), (936, 1004), (1312, 1384)); g = K(w, H); g.rect(0, 0, w, H, "night", 1); x_ = [a for a, _ in wins]
    for a, b in wins: window(c, a, b, -12, 164, g, 3 if b - a > 60 else 2, (44, 106), l=4.4)
    glass = (c.k == 0) & (c.m == M["night"]); q = c.m == M["stone"]; c.m[q] = M["lime"]; c.l[q] += .5
    for a, b in ((355, 367), (461, 473), (567, 579), (673, 685)): V.jamb(c, a, -8, b, FL - 66, 5.6, a, 3, "lime"); [c.shade(c.box(v, 0, v + 1, FL - 74), -.8) for v in (a + 4, a + 8)]; V.jamb(c, a - 3, FL - 78, b + 3, FL - 66, 5.8, a + 1, 2, "lime")      # 窗中间的壁柱，刻两道槽
    V.jamb(c, 0, 0, 20, FL, 5.0, 405, 3, "lime"); V.crack(c, [(910, 0), (905, 22), (912, 44), (907, 70)], 4); V.crack(c, [(1026, 0), (1031, 24), (1025, 40)], 6); lift_in(c, 4, 916, "lime"); L = [Light(414, 96, 2.4, 70, 28, "a", 1.4, .3), Light(1036, 74, 2.4, 60, 26, "a"), Light(1288, 42, 1.6, 54, 24, "a"), Light(720, 60, 1.0, 60, 26, "a")]
    glaze(s, c, glass); put_gates(s, c, L); G.tag(c, 842, 0, s.gates[1].words, "wood", 2.8)
    def fl_(g): V.ground(g, 0, w, FL, 3.9, 406, "lime")
    finish(s, c, L, fl_, amb=.1)
    m = K(w, H); S2.board(m, 582, 42); [W.pend(m, x, -4, y, "iron", 11) for x, y in ((414, 82), (1036, 60), (1288, 28))]; [m.rect(v, -2, v + 1, 60, "iron", 3) for v in (712, 728)]; clock(m, 720, 78, 19, (4, 41)); light(m, L, .35, 1, .3); c.over(m); b = K(w, H); S2.bench(b, 262, FL); light(b, L, .45, 1.3, .5); c.over(b)
    def fungus(o):
        # 菌丝从门柱往外爬：贴着墙、绕着窗框、上了椅背
        for p, a, b_, sd in (([(236, 92), (262, 78), (268, 40), (262, -6)], 3.2, 2.0, 1), ([(262, 78), (300, 60), (350, 66), (362, 30), (358, -6)], 2.4, 1.2, 2), ([(214, 190), (246, 184), (270, 168), (312, 170), (356, 168), (410, 170), (462, 167)], 2.8, 1.0, 3), ([(362, 168), (369, 130), (364, 92), (372, 60)], 1.8, 1.0, 4), ([(212, 214), (240, 222), (262, 210), (292, 206), (330, 208)], 2.2, 1.0, 5), ([(84, 100), (52, 84), (40, 46), (46, -6)], 3, 1.8, 6), ([(84, 190), (54, 186), (28, 196), (-4, 190)], 2.4, 1.4, 7), ([(462, 167), (466, 150), (464, 128)], 1.2, .8, 8)): strand(o, p, a, b_)
        for x, y, h, w_, ln in ((262, 40, 22, 25, 9), (263, 66, 13, 15, 5), (284, 167, 20, 21, -3), (303, 167, 12, 14, 2), (321, 167, 27, 25, 4), (339, 167, 10, 12, 1), (366, 90, 15, 17, 5), (367, 128, 11, 12, -5), (392, 167, 16, 17, 2), (407, 167, 9, 10, -1), (44, 60, 18, 22, 8), (43, 88, 12, 13, -5), (22, 190, 18, 18, 3), (462, 166, 11, 12, 2), (270, 204, 12, 14, -2), (311, 204, 15, 16, 3)): shroom(o, x, y, h, w_, x, ln, 4.4)
        for x, y, w_, sg in ((267, 108, 13, -1), (267, 140, 10, -1), (355, 118, 12, -1), (355, 48, 11, -1), (374, 78, 9, 1)): shelf(o, x, y, w_, sg, 4.2, y)
        for x, h, w_ in ((276, 14, 14), (344, 20, 19), (354, 11, 11), (240, 24, 22), (398, 12, 13), (416, 7, 9), (12, 26, 24)): shroom(o, x, FL + 1, h, w_, x + 1, 2, 4.4)
    over(s, c, L, fungus); t = K(w, H); G.tag(t, 308, 88, s.gates[0].words, "wood", 2.8, hang=-4); light(t, L, .5, 1.2, .5); c.over(t);
    person(c, "puff", 236, L, dim=.3)
    for n, x in (("kettle", 754), ("snail", 718), ("cactus", 682), ("cairn", 644), ("stilt", 606), ("yak", 566), ("trio", 526), ("angler", 486), ("hermit", 444), ("sloth", 392)): person(c, n, x, L, dim=.2)
    s.sign = [392 - 14 + 8, S2.SIGN_AT[1] + FL - S2.FL2]                      # 接机牌上的字：游戏里由 names.gd 写
    finish2(s, c); fog(s, s.glass, 409, 20, (188, 184, 170)); s.rays += [(414, 7, .8, (92, 62, 24), 40), (1036, 4, .5, (92, 62, 24), 28), (1288, 3, .35, (92, 62, 24), 22)]
    def front(n, at_):
        for x, h, w_, ln in ((52, 74, 88, -8), (92, 44, 52, 6), (18, 30, 34, 0), (330, 40, 50, 6), (358, 24, 30, -3)): shroom(n, at_(x), 288, h, w_, x, ln, 1.9)
        bench_back(n, at_(640)); coatrack(n, at_(1352), 298, 1.6)
    s.front_ = front; return s

# ==== 5 过夜廊：矮木屋 ====
def logs(c, x0, x1, y0, y1, seed=0, m="leather", l=3.0):
    """横着垒的原木墙：每根粗细不同，中间鼓、上下暗，缝里塞着麻絮和雪；隔一段有一处木节"""
    r = rng(seed, 3); y = y0; i = 0
    while y < y1:
        h = int(r.integers(12, 20)); h = y1 - y if y1 - y - h < 9 else h; b = c.box(x0, y, x1, y + h); wave = np.round(noise(3, c.w, 60, 9, seed + i)[1] * 1.4)[None]; v = (c.Y - y - wave) / h; c.put(b, m, l + r.normal(0, .2)); c.ny[b] = np.clip((v - .45) * 1.7, -.9, .9)[b]; n = noise(c.h, c.w, 46, 2.2, seed + 20 + i) * .7 + noise(c.h, c.w, 90, 5, seed + 40 + i) * .5; c.l[b] += (np.round(n * 2) / 2 * .7)[b]; e = b & (v > .92); c.l[e] -= .8
        for _ in range(int((x1 - x0) / 190) + 1): X, Y = r.uniform(x0 + 8, x1 - 8), y + h * r.uniform(.35, .6); q = c.disc(X, Y, 4.4, 2.8) & b; c.l[q] -= .8; c.l[c.disc(X, Y, 2.2, 1.4) & b] -= .7
        c.cx[b] += (noise(c.h, c.w, 23, 7, seed + 60 + i) * 9)[b]; y += h; i += 1
def five():
    s = Floor(5, 1560, 0); w = s.w; s.gates_ = (("snow", 704), ("cloud", 1262)); s.dy = 6; s.phase = 330; c = K(w, H); J = 476; CE = 62
    logs(c, 0, J, 34, FL - 4, 501, "leather", 2.9); logs(c, J, w, CE, FL - 4, 520, "leather", 2.8); wood(c, 0, FL - 8, w, FL, 2.8, 14, up=False); bevel(c, 0, FL - 8, w, FL, 1, False)
    # 屋顶：电梯间高一截，过了门柱一下子矮下来，梁上堆着铺盖
    wood(c, 0, 0, J, 20, 1.6, 502, "leather", False); wood(c, -4, 18, J, 34, 3.6, 503, "leather", False); bevel(c, -4, 18, J + 4, 34, 3, False); c.shade(c.box(0, 34, J, 42), -.9); loft(c, J, w, CE, 9)
    lift_in(c, 5, 0, None); berth(c, 14, 108, FL, (("red", "hide"), ("teal", "gill")), 116)
    wins = ((906, 960), (1062, 1094)); g = K(w, H); g.rect(0, 0, w, H, "night", 1); [window(c, a, b, 94, 132, g, 2 if b - a > 50 else 1, (), l=3.2) for a, b in wins]; gl = (c.k == 0) & (c.m == M["night"]); q = c.m == M["stone"]; c.m[q] = M["wood"]; glaze(s, c, gl)
    berth(c, 500, 592, FL, (("teal", "gill"), ("red", "hide")), 132, True); curtain(c, 556, 590, FL - 128, FL - 62, "moss", 3, 4); berth(c, 1424, 1514, FL, (("ochre", "hide"), ("plum", "moss")), 132); curtain(c, 1428, 1460, FL - 128, FL - 62, "teal", 2.8, 9)
    pillows(c, 992, 1050, FL, 96)
    for x, m in ((480, 1), (862, 0), (1118, 0), (1390, 0), (1544, 1)):
        q = 16 if m else 9; wood(c, x - q // 2, CE + 14, x + q - q // 2, FL, 3.8, x, "leather"); bevel(c, x - q // 2, CE + 14, x + q - q // 2, FL, 2, False, .8); bracket(c, x + q - q // 2, CE + 14, 1) if x < 1500 else 0; bracket(c, x - q // 2, CE + 14, -1) if x > 500 else 0; wood(c, x - q // 2 - 2, FL - 10, x + q - q // 2 + 2, FL, 3.6, x + 1, "leather"); bevel(c, x - q // 2 - 2, FL - 10, x + q - q // 2 + 2, FL, 1, False)
    wood(c, 470, 0, 490, FL, 3.8, 3, "leather"); bevel(c, 470, 0, 490, FL, 2, False, .8); wood(c, 467, FL - 12, 493, FL, 3.8, 4, "leather"); bevel(c, 467, FL - 12, 493, FL, 1, False)
    L = [Light(122, 94, 1.5, 44, 20, "a"), Light(396, 94, 1.9, 50, 22, "a"), Light(1080, 100, 1.5, 46, 20, "a"), Light(1408, 108, 1.3, 40, 20, "a")]
    # 霜：离雪门越近越厚，长在木头朝上的边上
    fr_ = np.clip(1.06 - np.abs(c.X - 704) / 330 + noise(H, w, 37, 13, 532) * .13 + noise(H, w, 11, 5, 533) * .07, 0, 1) * np.clip(1.5 - np.abs(c.X - 704) / 300, 0, 1) * np.clip((c.X - 462) / 40, 0, 1) ** .5; q = (c.m == M["leather"]) | (c.m == M["wood"]); c.t[q] = M["frost"]; c.q[q] = (fr_ * .42)[q]; up = q & (np.roll(c.ny, 0, 0) < -.35) & (noise(H, w, 11, 4, 530) + fr_ * 1.7 > 1.05); c.m[up] = M["snow"]; c.l[up] = 5.2 + (noise(H, w, 7, 4, 531) * .8)[up]
    put_gates(s, c, L); G.tag(c, 818, 96, s.gates[0].words, "wood", 2.6, hang=76); G.tag(c, 1138, 92, s.gates[1].words, "wood", 2.6, hang=76)
    def fl_(g):
        r = rng(5, 5)
        for j, (y, h) in enumerate(((FL + 3, 9), (FL + 12, 12), (FL + 24, 18))):
            x = -j * 17
            while x < w: q = int(r.integers(70, 150)); wood(g, max(0, x), y, min(w, x + q), y + h, 2.4 - j * .3 + r.normal(0, .12), x + j, "leather", False); g.shade(g.box(x + q - 1, y, x + q, y + h), -.7); x += q
            g.shade(g.box(0, y, w, y + 1), .5); g.shade(g.box(0, y + h - 1, w, y + h), -.7)
        wood(g, 0, FL, w, FL + 3, 4.4, 77, "leather", False); g.ny[FL, :] = -1; n = noise(H, w, 30, 4, 540) + np.clip(1 - np.abs(g.X - 704) / 420, 0, 1) * 1.5; q = V.thick(n > 1.0) & (g.Y >= FL); g.m[q] = M["snow"]; g.l[q] = 3.6 - (g.Y[q] - FL) / 40
    finish(s, c, L, fl_, amb=.1); m = K(w, H); V.sconce(m, 122, 94, 1); V.sconce(m, 396, 94, -1); V.sconce(m, 1080, 88, 1) if 0 else None; V.sconce(m, 1408, 106, 1); light(m, L, .3, 1, .3); c.over(m)
    def ice(o):
        icicles(o, (388, 471), 34, 540, 12, fade=(64, 1)); icicles(o, (490, 660), CE + 14, 541, 26, fade=(74, 3)); icicles(o, (752, 858), CE + 14, 542, 12); icicles(o, (868, 1000), CE + 14, 543, 14, fade=(3, 60))
        snowcap(o, 490, 600, CE, 492, 9, 4, fade=(80, 6)); snowcap(o, 612, 700, CE, 612, 14, 4, fade=(14, 6)); snowcap(o, 716, 846, CE, 716, 11, 4, fade=(6, 16)); snowcap(o, 870, 930, CE, 870, 6, 4, fade=(4, 34))
        snowcap(o, 496, 592, FL - 134, 544, 7, 3, fade=(66, 5)); snowcap(o, 764, 872, 96, 546, 4, 2)
    over(s, c, L, ice); [person(c, n, x, L, dim=.1, sleep=sl, flip=f) for n, x, sl, f in (("yak", 902, True, False), ("cairn", 950, False, False), ("stilt", 984, True, False), ("trio", 1034, True, False), ("hermit", 1404, False, True))]
    finish2(s, c); fog(s, s.glass, 547, 60, (190, 204, 214), 132); s.rays += [(396, 3, .3, (84, 56, 22), 18), (1408, 3, .3, (84, 56, 22), 18)]
    def front(n, at_):
        N_.airing(n, at_(424), 14, 84, 23); heap(n, at_(600), at_(840), lump([(at_(600), 284), (at_(650), 262), (at_(700), 268), (at_(760), 250), (at_(840), 284)], 548), lambda x: 290, "snow", 2.4, 549, rib=.3); icicles(n, (at_(560), at_(770)), 2, 550, 44); wood(n, at_(540), -6, at_(800), 4, 1.6, 551, "leather", False)
        N_.drape(n, at_(1500), 16, 78, 262, "ochre", 1.5, 21, 158, .25); banks(n, at_(1180), at_(1400), ((264, 26, -.6, 24), (274, 24, 0, 0)), "mist", 3.0, 552)
    s.front_ = front; return s

# ==== 6 出发口：石廊 ====
def six():
    s = Floor(6, 1086, 606); w = s.w; X6 = 360; s.gates_ = (("canyon", X6),); s.dy = 34; s.phase = 520; c = K(w, H); R = 176
    V.face(c, 0, 0, w, FL, 2.7, 601, "grit", 86, .2, (-.8, .3)); L = []
    bays = ((26, 104), (130, 222), (500, 588), (616, 708)); op = np.zeros((H, w), bool)
    for a, b in bays: m, r = (a + b) / 2, (b - a) / 2; op |= ((np.abs(c.X - m) < r) & (c.Y > 28 + r * .8) & (c.Y < R)) | (c.disc(m, 28 + r * .8, r, r * .8) & (c.Y < 28 + r * .8))
    d = ndi.distance_transform_edt(~op); q = (d > 0) & (d < 7) & (c.Y < R); gy, gx = np.gradient(ndi.gaussian_filter(d, 1)); c.put(q, "grit", 3.8); c.nx[q] = (-gx * .7)[q]; c.ny[q] = (-gy * .7)[q]; V.grain(c, q, 602); c.l[q & (d >= 6)] -= .8; stones(c, (c.Y < R) & ~op & (d > 7) & ~c.box(238, 0, 486, H), 603, 46, 21, 0, .5)
    for a, b in bays:                                                      # 没有玻璃：齐腰的石栏，一根根鼓肚子的短柱，外头就是夜里的城
        V.band(c, a - 6, b + 6, R, 8, 4.6, a, 4, "grit"); c.rect(a, R + 8, b, FL - 14, "grit", 1.0); n = round((b - a) / 17); op |= c.box(a, R + 8, b, FL - 16)
        for i in range(n): x = a + (b - a) * (i + .5) / n; op_ = c.blob([(x - 3, R + 8, 1), (x + 4, R + 8, 1), (x + 3, R + 14), (x + 6.4, R + 26), (x + 5, R + 36), (x + 3, FL - 16, 1), (x - 2, FL - 16, 1), (x - 4, R + 36), (x - 5.4, R + 26), (x - 2, R + 14)]); c.round(op_, "grit", 4.2, 3); op &= ~op_
        V.band(c, a - 6, b + 6, FL - 16, 6, 4.2, a + 1, 4, "grit")
    V.band(c, 0, w, 0, 12, 3.2, 604, 6, "grit"); V.band(c, 0, w, 12, 5, 2.6, 605, 5, "grit"); V.band(c, 0, w, FL - 10, 10, 3.0, 606, 0, "grit")
    for x, w_, l in ((14, 24, 3.0), (117, 22, 3.6), (602, 24, 3.6), (725, 22, 3.4)):                                             # 立柱站在石栏前头，托着顶上的檐
        k = K(w, H); column(k, x, 17, FL, w_, l, cap=False, band=(168,)); k.m[np.isin(k.m, [M["marble"], M["stone"]])] = M["grit"]; c.shade(np.roll(k.m > 0, 4, 1) & (k.m == 0), -.8); c.over(k); V.jamb(c, x - w_ // 2 - 5, 16, x + w_ // 2 + 5, 26, 4.2, x, 2, "grit"); op &= k.m == 0; op &= ~c.box(x - w_ // 2 - 5, 16, x + w_ // 2 + 5, 26)
    glaze(s, c, op); k = K(w, H); dead(k, 1032, FL); k.m[k.m == M["stone"]] = M["grit"]; c.over(k); lift_in(c, 6, 606, "grit"); put_gates(s, c, L)
    L += [Light(872, 34, .7, 80, 30, "a", None, 1, 60), Light(1032, 40, .5, 60, 26, "a"), Light(545, 100, .35, 90, 40, "frost")]
    V.crack(c, [(962, 18), (957, 36), (964, 52), (959, 74)], 7); V.seep(c, 984, 17, 60, 5, 8)
    def fl_(g): V.ground(g, 0, w, FL, 1.9, 607, "grit"); n = noise(H, w, 34, 4, 608) + np.clip(1 - np.abs(g.X - X6) / 330, 0, 1) * 1.6; q = V.thick(n > 1.12) & (g.Y >= FL); g.m[q] = M["dune"]; g.l[q] = 3.0 - (g.Y[q] - FL) / 34
    finish(s, c, L, fl_, amb=0.); m = K(w, H); G.tag(m, 662, 40, ("出发", "DEPARTURES", "DÉPARTS"), "grit", 2.4, hang=17); G.tag(m, 176, 40, s.gates[0].words, "grit", 2.4, hang=17); light(m, L, .5, 1.2, .5); c.over(m)
    def bits(o):
        for x, m, l, W_, t in ((506, "leather", 4, 10, 0), (513, "leather", 4.4, 10, 0), (530, "olive", 4, 8, 9), (537, "olive", 4.6, 8, 9), (553, "red", 4.4, 7, 0), (558, "red", 5, 7, 0)): S3.shoe(o, x, FL, m, l, W_, t)
        rope(o, (596, 648, 700, 742), FL, 34); 
        for x0, x1, h in ((0, 62, 13), (478, 560, 9), (708, 752, 10)): mound(s, o, x0, x1, lump([(x0 - 1, FL + 2), (x0 + (x1 - x0) * .35, FL - h), (x0 + (x1 - x0) * .7, FL - h * .4), (x1, FL + 3)], x0 + 609, .8), lump([(x0 - 1, FL + 3), ((x0 + x1) / 2, FL + 7), (x1, FL + 4)], x0 + 610, .8), "dune", 3.6, x0 + 611)
    over(s, c, L, bits); person(c, "trio", 214, L, dim=.1); S3.going(c, "stilt", X6 - 4, FL - 22); finish2(s, c)
    def front(n, at_): coatrack(n, at_(120), 298, 1.4); heap(n, at_(-40), at_(150), lump([(at_(-40), 262), (at_(20), 254), (at_(90), 268), (at_(150), 286)], 612), lambda x: 292, "dune", 1.8, 613, rib=.3); column(n, at_(482), -4, 284, 38, 1.5, cap=False, base=False, band=(56, 62)); n.m[np.isin(n.m, [M["marble"], M["stone"]])] = M["grit"]; heap(n, at_(520), at_(690), lump([(at_(520), 286), (at_(570), 262), (at_(630), 270), (at_(690), 286)], 614), lambda x: 292, "dune", 1.7, 615, rib=.3)
    s.front_ = front; return s

_f = {}
def floor(f):
    if f not in _f: _f[f] = {3: three, 4: four, 5: five, 6: six}[f]()
    return _f[f]
def city_strip(s, cam=None):
    """窗外：静图按镜头停在正中算；走动时传镜头"""
    return FA.city(0 if cam is None else cam, s.w if cam is None else 480, H, s.dy, s.phase)
MOVED = {                                                                  # 挪过的点，和人一起搬：[名字, 现在在哪, 能碰的还是人]
 3: [["回程票柜台", 862, "碰"], ["森林旅客", 734, "人"], ["柜员", 958, "人"], ["森林", 624, "门"], ["河岸", 1166, "门"], ["芦苇地", 1424, "门"]],
 4: [["司机", 392, "人"], ["计时椅", 296, "碰"], ["叫号牌", 624, "碰"], ["长队", 606, "人"], ["真菌地", 150, "门"], ["猫娘星", 842, "门"]],
 5: [["睡着的一截队", 960, "人"], ["叫醒一位", 902, "碰"], ["寄存的枕头", 1020, "碰"], ["雪原", 704, "门"], ["云层", 1262, "门"]],
 6: [["正在走的那位", 356, "人"], ["留下的鞋", 530, "碰"], ["衣帽架", 120, "碰"], ["三只跳鼠", 214, "人"], ["砂岩星", 360, "门"]],
}
ACROSS = {3: 352, 4: 544, 5: 1340, 6: 508}                                 # 从轿厢里往外看，对面那堵墙取整层的哪一段
def across(f):
    """栅门外、轿厢里看见的那一段厅：从整层上原样裁，没有人、没有前景。返回图和那儿的灯"""
    s = floor(f); im = city_strip(s).copy(); im.alpha_composite(s.wall)
    if s.gl: im.alpha_composite(s.gl)
    im = reflect(np.array(im), FL + 3, H, s.rays, .2, 0, s.w); a = ACROSS[f]; up = FL - W.BF; q = Image.fromarray(im).crop((a, up, a + W.BW, H)); o = Image.new("RGBA", (W.BW, W.BH), (6, 9, 8, 255)); o.paste(q, (0, 0)); o.paste(q.crop((0, q.height - 1, W.BW, q.height)).resize((W.BW, W.BH - q.height), 0), (0, q.height))
    return o, [Light(g.x - a, g.y - up, g.p, g.r, g.z, g.tint) for g in s.L if -60 < g.x - a < W.BW + 60]
def high():
    """4 层高厅的上半截，从井壁上那扇小窗里看见：窗户一直通上来，外头多半是天"""
    w, h = W.BW, 170; c = K(w, h); V.face(c, 0, 0, w, h, 5.3, 401, "lime", 92, .16, (-.35, .1)); g = K(w, h); g.rect(0, 0, w, h, "night", 1); B = ((-34, 46), (72, 152), (178, 258)); [window(c, a, b, -12, h + 12, g, 3, (52, 114), l=4.4) for a, b in B]; gl = (c.k == 0) & (c.m == M["night"]); q = c.m == M["stone"]; c.m[q] = M["lime"]; c.l[q] += .5
    for a, b in ((53, 65), (159, 171)): V.jamb(c, a, -8, b, h + 8, 5.6, a, 3, "lime"); [c.shade(c.box(v, 0, v + 1, h), -.8) for v in (a + 4, a + 8)]
    V.fine(c); light(c, [Light(110, 190, 2.4, 90, 34, "a"), Light(20, 150, 1.2, 60, 26, "a")], .52, 1.25, .5, cap=4.4); c.m[gl] = 0; o = FA.city(300, w, H, 64, 40).crop((0, 0, w, h)); o.alpha_composite(c.image()); return o
def front_im(s, flat=True):
    if flat: n = K(s.w, H); at_ = lambda x: x
    else: n = K(round((s.w - 480) * 1.25) + 480 + PF * 2, H); at_ = lambda x: round(240 + (x - 240) * 1.25 + PF)
    s.front_(n, at_); L = [Light(at_(q.x), q.y, q.p * .6, 90, 50, q.tint) for q in s.L]; light(n, L, .1, 1.0, .35, .5); return n.image()
def flat(f, front=True, people=True, b=0):
    """整层一张"""
    s = floor(f); im = city_strip(s).copy()
    for i, hx, y, half, *hole in s.rooms:
        a, b_ = max(0, hx - half - 30 * len(hole)), min(s.w, hx + half + 30 * len(hole)); X = hx - i.width // 2; q = i.crop((a - X, 0, b_ - X, i.height)); k = Image.fromarray((hole[0][y:y + i.height, a:b_] * 255).astype(np.uint8)) if hole else None; im.paste(q.crop((0, 0, q.width, k.height)) if k else q, (a, y), k)
    if getattr(s, "behind", None): im.alpha_composite(s.behind)
    HE.paste(im, gate(f), s.lob + W.G0, 0); im.alpha_composite(s.wall)
    if s.gl: im.alpha_composite(s.gl)
    im = moving(s, im, b, "后"); im = drift(im, motes(s), b); im = Image.fromarray(reflect(np.array(im), FL + 3, H, s.rays, .2, 0, s.w)); im.alpha_composite(lip(s)); im = moving(s, im, b, "前")
    if front: im.alpha_composite(front_im(s))
    return im.crop((0, 0, s.w, 270)).convert("RGB")
def moving(s, im, b, part, cam=0):
    for g in s.gates:
        if g.id in TURNS: [HE.paste(im, i, -cam, 0) for w, i in live_im(s, g.id, when(g.id, b)) if w == part]
    return im
def screen(f, cam, h=None, front=True, people=True, b=0, inner=None):
    """游戏里镜头左边在 cam 的那一屏：每层按自己的倍率走，门里那间按 .40。b：第几拍；inner(im)：已经走进门里的主角，画在墙后头"""
    s = floor(f); im = city_strip(s, cam).copy()
    for i, hx, y, half, *hole in s.rooms:
        a, b_ = max(0, hx - half - 30 * len(hole) - cam), min(480, hx + half + 30 * len(hole) - cam)
        if b_ <= a: continue
        X = 240 - i.width // 2 - round((cam - hx + 240) * RATE["里"]); q = i.crop((a - X, 0, b_ - X, i.height)); k = Image.fromarray((hole[0][y:y + i.height, a + cam:b_ + cam] * 255).astype(np.uint8)) if hole else None; im.paste(q.crop((0, 0, q.width, k.height)) if k else q, (a, y), k)
    if getattr(s, "behind", None): HE.paste(im, s.behind, -cam, 0)
    if inner: inner(im)
    HE.paste(im, gate(f), s.lob + W.G0 - cam, 0); HE.paste(im, s.wall, -cam, 0)
    if s.gl: HE.paste(im, s.gl, -cam, 0)
    im = drift(moving(s, im, b, "后", cam), motes(s), b, cam)
    if h: h(im) if callable(h) else HE.put(im, h, s.L, .8, cam)
    im = Image.fromarray(reflect(np.array(im), FL + 3, H, [(x - cam, w, k, c, n) for x, w, k, c, n in s.rays], .2)); HE.paste(im, lip(s), -cam, 0); im = moving(s, im, b, "前", cam)
    if front:
        if not hasattr(s, "fr"): s.fr = front_im(s, False)
        HE.paste(im, s.fr, -round(cam * RATE["前"]) - PF, 0)
    return im.crop((0, 0, 480, 270)).convert("RGB")
if __name__ == "__main__": f = int(sys.argv[1]); flat(f, len(sys.argv) < 4).save(sys.argv[2])
