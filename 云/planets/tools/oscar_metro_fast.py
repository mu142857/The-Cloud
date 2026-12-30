"""地铁一程的路和速度，窗外越开越快、快到看不清的那套算法。oscar_metro_art.py 的 ride 叫它出数据和图；预览和 outside.gd、out.gdshader、near.gdshader 都照这里算。

速度是一条平滑曲线（data 里的 curve）：每段 [到几秒, 多快, 多大加速度, 到这时开了多远]，中间三次曲线，路程是它的积分，所以第几秒在哪是死的，不用一帧帧累加。
拖影：每层横着取平均，长度 = 这一层一秒走几格 ÷ 30。平均完再归到图里原来有的颜色；盖住多少算「有」按行定一个门槛，所以糊出来是一条条硬边横条，不是半透明的灰。
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "planets/art/oscar/metro"
SHUTTER = 30.0
CAP = 96.0                                                             # 一层最多糊这么长；快进时才会碰到
GLOWCAP = 480.0                                                        # 三盏灯一轮正好 480 格：糊到这么长，亮线从头到尾一样亮，不会一段明一段暗地闪

# ================================================================ 路和速度

NEXT = [(0, 0), (2.2, 70), (6.4, 430), (9.4, 1080), (12.6, 1980), (15.2, 2560), (17.2, 2760), (19.0, 2600), (21.6, 1880), (24.4, 960), (27.0, 360), (29.0, 120), (32.0, 0)]
SKIP = [(0, 0), (2.2, 70), (6.4, 430), (9.4, 1080), (12.6, 1980), (15.4, 2560), (18.6, 2780), (22.5, 2640), (26.5, 2740), (29.0, 2560), (31.6, 1860), (34.4, 950), (37.0, 355), (39.0, 118), (42.0, 0)]


def curve(k):
    """每个点的加速度取两边坡度的调和平均：不冒头、不回头。"""
    t, v = np.array(k, float).T; h = np.diff(t); s = np.diff(v) / h; a = np.zeros(len(t))
    for i in range(1, len(t) - 1):
        if s[i - 1] * s[i] > 0: w, u = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; a[i] = (w + u) / (w / s[i - 1] + u / s[i])
    d = np.concatenate([[0], np.cumsum(h * (v[:-1] + v[1:]) / 2 + h * h * (a[:-1] - a[1:]) / 12)])
    e = np.round(d[-1]) / d[-1]; return [[float(round(x, 6)) for x in q] for q in zip(t, v * e, a * e, d * e)]


def at(c, t):
    """到 t 秒：[开了多远, 多快, 加速度]"""
    t = min(max(t, 0.0), c[-1][0]); i = max(j for j in range(len(c) - 1) if c[j][0] <= t); (t0, v0, a0, d0), (t1, v1, a1, _) = c[i], c[i + 1]
    h = t1 - t0; u = (t - t0) / h; b = 3 * (v1 - v0) - h * (2 * a0 + a1); q = -2 * (v1 - v0) + h * (a0 + a1)
    return d0 + h * u * (v0 + u * (h * a0 / 2 + u * (b / 3 + u * q / 4))), v0 + u * (h * a0 + u * (b + u * q)), (h * a0 + u * (2 * b + u * 3 * q)) / h


def when(c, d):
    a, b = 0.0, c[-1][0]
    for _ in range(50): m = (a + b) / 2; a, b = (m, b) if at(c, m)[0] < d else (a, m)
    return a


def trip(keys, tunnels, via=None):
    """tunnels：[洞口到屏幕中间是第几秒, 出洞是第几秒]；via：中间那站停车位在第几秒经过"""
    c = curve(keys); end = round(c[-1][3]); T = [[round(at(c, a)[0]) + 240, round(at(c, b)[0]) + 240] for a, b in tunnels]; mid = [round((a + b) / 2) - 240 for a, b in T]
    mix = [[0, 0.0]]
    for i, (a, b) in enumerate(T): mix += [[a - 480, i + (.10 if i == 0 else 0.0)], [mid[i], i + .5], [b, i + .90], [b + 2400, i + 1.0]]
    d = dict(total=c[-1][0], end=end, top=max(q[1] for q in c), calm=6.5, curve=c, swap=mid, mix=mix, dark=[[a - 552, b] for a, b in T])
    v = [round(at(c, via)[0])] if via else []
    for name, late in (("right", 0), ("left", 360)):
        w = 1 if name == "right" else -1; mir = lambda p: [p[0] + late, p[1] + late] if w > 0 else [480 - p[1] - late, 480 - p[0] - late]
        d[name] = dict(late=late, tunnels=[mir(p) for p in T], halts=[0] + [w * (q + late) for q in v] + [w * end], blinks=[[round(when(c, T[0][0] + late - 240) + q, 3), n, k] for q, n, k in ((.50, .07, .34), (1.12, .10, .46), (7.3, .06, .22))])
    return d


def cellar(d, end):
    """折跃站在塔底下，站台两头直接接隧道。d 是 trip() 出来的那份，速度、路程、换楼的地方都不动，只改隧道。
    end="in"：到折跃站。出了第一条隧道先看见塔，离站还有 2500 格时再进一条隧道，一直通到站台边上。end="out"：从折跃站开，隧道从站台边上就开始"""
    d = json.loads(json.dumps(d)); E = d["end"]; A, B = 420, 552                # 站台图在停车位左边 420、右边 540。洞口 72 宽，右边再让出 12，停稳那一屏（0～480）才看不见它
    for name, w in (("right", 1), ("left", -1)):
        s = d[name]; T = s["tunnels"]
        if end == "out":
            T[0] = [B, T[0][1]] if w > 0 else [T[0][0], -A]; d["dark"][0][0] = B - 552
            s["blinks"] = [[round(when(d["curve"], (B - 240 if w > 0 else A + 240)) + q, 3), n, k] for q, n, k in ((.50, .07, .34), (1.12, .10, .46), (7.3, .06, .22))]
        else:
            p, q = (E - DIVE + 240, E - A) if w > 0 else (-E + B, -E + DIVE + 240); T.append([p, q])
            s["dark"] = d["dark"] + [[p - 552, q] if w > 0 else [-q - 72 - s["late"], 480 - p - s["late"]]]
    return d
DIVE = 2500


def routes():
    n, k = trip(NEXT, [(6.3, 17.4)]), trip(SKIP, [(6.3, 15.0), (21.6, 28.2)], 18.4)
    return dict(next=n, skip=k, next_in=cellar(n, "in"), next_out=cellar(n, "out"), skip_in=cellar(k, "in"), skip_out=cellar(k, "out"))


def line(D, a, b):
    """从 a 到 b 走哪一排站，和 outside.gd 的 line() 一样：第一排两站都有的"""
    return next(r for r in D["rows"] if a in r and b in r)
def road(D, a, b):
    """哪一套路程"""
    r = line(D, a, b); return D["routes"][("skip" if abs(r.index(a) - r.index(b)) > 1 else "next") + ("_in" if b == "terminal" else "_out" if a == "terminal" else "")]

# ================================================================ 拖影

def pcg(n):
    n = np.asarray(n).astype(np.uint32); n = n * np.uint32(747796405) + np.uint32(2891336453); w = ((n >> ((n >> np.uint32(28)) + np.uint32(4))) ^ n) * np.uint32(277803737); return (w >> np.uint32(22)) ^ w
def rnd(n): return (pcg(n) & np.uint32(65535)) / 65536.0


def gate(L, wx, seed, H=270):
    """每一行的门槛：盖住的比例过了它才算有。一到三行一组，横着几百格换一个数，跟着那层东西一起走，所以横条长短粗细都不一样。糊得少时全是一半。wx：每一列在这层里的位置"""
    y = np.arange(H); g3 = y // 3; g = np.where(rnd(g3 + 911 + seed) < .5, g3 * 3, y) + seed * 1031; ln = 130 + np.floor(rnd(g + 5003) * 330)
    cell = np.floor((np.asarray(wx)[None] + np.floor(rnd(g + 7001) * 997)[:, None]) / ln[:, None]).astype(np.int64) & 0xffff
    return .5 + (rnd(g[:, None] * 65536 + cell) - .5) * .92 * min(1.0, max(0.0, (L - 1) / 30))


def picks(L):
    """糊得长时隔几列取一次，最多 32 次，手机也跑得动。返回每次取第几格、占多少、总共多少、隔几列。
    隔列取的时候要按图层自己的格子对齐（back），相邻几格取同一组列；不对齐，横条里会冒出一排竖梳齿"""
    st = int(np.ceil(L / 32)); n = int(np.ceil(L))
    if st < 2: return range(n), [1.0] * (n - 1) + [L - n + 1], L, 1
    m = int(L // st); return range(0, m * st, st), [1.0] * m, m, st
def back(wx, L, st): return (np.asarray(wx).astype(int) - int(L // 2)) % st


def box(a, L):
    """a：H×W×C，左右接得上。中间对齐，长 L，尾巴那格按零头算"""
    if L <= 1: return a
    n = int(np.ceil(L)); k = int(L // 2); W = a.shape[1]; idx = (np.arange(-k, W - k + n)) % W; c = np.concatenate([np.zeros_like(a[:, :1]), np.cumsum(a[:, idx], 1)], 1); q = c[:, n - 1:n - 1 + W] - c[:, :W]
    return (q + a[:, (np.arange(W) - k + n - 1) % W] * (L - n + 1)) / L


def indexed(idx, lut, col, dens, L, shift, seed, grain=14., steps=False):
    """档位图：shift 列起铺满一屏。out.gdshader 同一套。lut：270×?×4；col：这层在颜色表第几格起。
    steps：路边和对面轨道，档位是一级级亮上去的，直接平均档位；楼的档位不是，平均颜色再挑同一行最近的那档。"""
    H, W = idx.shape[:2]; n = int(np.ceil(max(L, 1))); k = int(L // 2) if L > 1 else 0; full = idx; idx = idx[:, (np.arange(-k, 480 - k + n - 1) + int(shift)) % W]; Y = np.arange(H)[:, None]; on = idx[..., 3] > 0; rod = on & (idx[..., 2] > 0) if steps and L > 1 else np.zeros_like(on); on = on & ~rod; lv = (idx[..., 0] // 16).astype(int); win = (idx[..., 1] > 0) & (idx[..., 1] <= dens * 255) & on; pal = lut[:, col:col + 16, :3].astype(np.float32); hv = np.where(idx[..., 2] > 127, 0, 15)
    if L <= 1: return np.dstack([pal[Y, np.where(win, hv, lv)], on * 255.])
    def mean(q):
        q = q.astype(np.float32)
        c = np.concatenate([np.zeros_like(q[:, :1]), np.cumsum(q, 1, dtype=np.float64)], 1); return ((c[:, n - 1:n + 479] - c[:, :480]) + q[:, n - 1:n + 479] * (L - n + 1)) / L
    if L > 32 and not steps:
        P, _, m, st = picks(L); X = np.arange(480) + int(shift); X0 = X - k - back(X, L, st) - int(shift) + k + 3; idx = full[:, (np.arange(-k - 3, 480 - k + n) + int(shift)) % W]; on = idx[..., 3] > 0; lv = (idx[..., 0] // 16).astype(int); win = (idx[..., 1] > 0) & (idx[..., 1] <= dens * 255) & on; hv = np.where(idx[..., 2] > 127, 0, 15)
        def mean(q): q = q.astype(np.float32); return sum(q[:, X0 + i] for i in P) / m
    a, w = mean(on & ~win), mean(win); T = gate(L, np.arange(480) + int(shift), seed); tot = a + w; free = 1 - mean(rod) if steps else 1.; bar = np.where(T < .5, .5 - (.5 - T) * .348, T) if steps else T; lit = w > bar * np.maximum(tot, 1e-6)
    if steps: q = pal[Y, np.where(lit, 15, np.clip(np.floor(mean(lv * (on & ~win)) / np.maximum(a, 1e-6) + (T - .5) * grain + .5), 1, 14).astype(int))]
    else:
        avg = np.where(lit[..., None], mean(pal[Y, hv] * win[..., None]) / np.maximum(w, 1e-6)[..., None], mean(pal[Y, lv] * (on & ~win)[..., None]) / np.maximum(a, 1e-6)[..., None]) + ((T - .5) * grain)[..., None]
        q = pal[Y, np.argmin(np.stack([((avg - pal[:, None, i]) ** 2).sum(-1) for i in range(16)]), 0)]
    seen = (tot > bar * free) & (tot > 1e-6)
    if steps: me = full[:, (np.arange(480) + int(shift)) % W]; stay = (me[..., 3] > 0) & (me[..., 2] // 16 > int(L * .29)); q = np.where(stay[..., None], pal[Y, me[..., 0] // 16], q); seen |= stay      # 杆子：不糊，越快越细，收到没有为止，不会断成一摞悬空的短横
    return np.dstack([q, seen * 255.])                                    # 门槛是按比例挤到三成以上，不是一刀切：一刀切会有好多行在同一列一起断，成一条竖边


def nearest(w, L, wx, seed, grain=0., rough=1.):
    """彩色图：平均完，从自己糊进去的那几格里挑颜色最近的一格，所以不会冒出图里没有的颜色。near.gdshader、mark.gdshader。
    grain：一条条深浅差多少。地标的窗和柱子上下对得很齐，不加这个，换颜色的地方也会上下对齐，成了竖纹"""
    k = int(L // 2); H, W = w.shape[:2]; n = int(np.ceil(L)); P = range(n); part = [1.0] * (n - 1) + [L - n + 1]; pad = np.zeros((H, 100, 4), np.float32); w = np.concatenate([pad, w, pad], 1); X0 = np.arange(W) + 100 - k; at_ = lambda i: w[:, X0 + i]
    T = gate(L, wx, seed, H); s = sum(at_(i) * e for i, e in zip(P, part)) / L; a = s[..., 3] / 255; c = s[..., :3] / np.maximum(a, 1e-6)[..., None] + ((T - .5) * grain)[..., None]; best = np.full((H, W), 1e9, np.float32); o = np.zeros((H, W, 3), np.float32)
    for i in P: q = at_(i); d = ((q[..., :3] - c) ** 2).sum(-1) + (q[..., 3] < 1) * 1e8; m = d < best; best[m] = d[m]; o[m] = q[..., :3][m]
    return np.dstack([o, (a > .5 + (T - .5) * rough) * 255.])


INKCUT = 24.0                                                          # 站台糊到这么长以后，细竖笔不再单独算


def strokes(a, W=2, D=26):
    """站台图拆成两张：没有细竖笔的底子，和单独的细竖笔。一两格宽、和左右都不一样的才算。
    直接糊的话，每格挑最接近平均色的那个，细竖笔总是少数，会整根被底色吃掉，横笔却留着：4 成了倒过来的 T。
    细竖笔的 alpha：255 是字，拖成横条；128 是杆子、窗棂、框边、人身上的高光，只宽一点点"""
    on = a[..., 3] > 0; c = np.where(on[..., None], a[..., :3].astype(int), -400); far = lambda k: np.abs(c - np.roll(c, k, 1)).max(-1) > D; m = np.zeros(on.shape, bool)
    for w in range(1, W + 1):
        for l in range(1, w + 1): m |= far(l) & far(l - w - 1)
    m &= on; H, w = on.shape; X = np.arange(w); Y = np.arange(H)[:, None]; P = np.maximum.accumulate(np.where(~m, X, -1), 1); Q = np.minimum.accumulate(np.where(~m, X, 9999)[:, ::-1], 1)[:, ::-1]
    dl = np.where(P < 0, 9999, X - P); dr = np.where(Q >= w, 9999, Q - X); one, two = (a[Y, np.where(k, P, Q).clip(0, w - 1)] for k in (dl <= dr, dl > dr)); fill = np.where(((one[..., 3] == 0) & (two[..., 3] > 0) & (np.maximum(dl, dr) <= 2))[..., None], two, one)      # 墙边上的细边：底子算墙的，不算窗洞的
    k = m & (np.abs(np.where(fill[..., 3:] > 0, fill[..., :3].astype(int), -400) - c).max(-1) > D // 2 + 4); base = a.copy(); base[k] = fill[k]; base[base[..., 3] == 0] = 0
    e = k.copy()
    for q in (1, 2, 3): e |= np.any([np.roll(k, i, 0) for i in range(1, q + 1)], 0) & np.any([np.roll(k, i - q - 1, 0) for i in range(1, q + 1)], 0)      # 被横档隔开三行以内的接上
    def run(e):
        n = np.zeros((H + 1, w + 2), int)
        for y in range(H): n[y + 1, 1:-1] = np.where(e[y], 1 + np.maximum(np.maximum(n[y, :-2], n[y, 2:]), n[y, 1:-1]), 0)
        return n[1:, 1:-1]
    ink = np.zeros_like(a); ink[k] = a[k]; flat = (one[..., 3] > 0) & (two[..., 3] > 0) & (np.abs(one[..., :3].astype(int) - two[..., :3]).max(-1) <= D)
    ink[k & (~flat | (run(e) + run(e[::-1])[::-1] - 1 >= 16)), 3] = 128; return base, ink      # 两边底色一样、又不长的才是字；人身上的一道高光两边不一样，拖长了会成一顶白帽子


def drag(ink, L, wx, seed):
    """细竖笔往两边拖：字按行拖得长短不一，杆子只宽一点点。糊到 14 格以后一行行让给底子，24 格时全没了。near.gdshader"""
    H, W = ink.shape[:2]; r = (gate(31., wx, seed, H) - .5) / .92 + .5; X = np.arange(W); Y = np.arange(H)[:, None]; o = np.zeros((H, W, 4), np.float32); keep = r >= ss(14, INKCUT, L)
    for v, wide in ((128, 1 + (L - 1) * .22), (255, 1 + (L - 1) * (1 + (r - .5) * ss(2, 6, L)))):
        on = np.abs(ink[..., 3] - v) < 9; P = np.maximum.accumulate(np.where(on, X, -999), 1); Q = np.minimum.accumulate(np.where(on, X, 9999)[:, ::-1], 1)[:, ::-1]; p = np.where(X - P <= np.floor(wide / 2), X - P, 9999); q = np.where(Q - X <= np.floor((wide - 1) / 2), Q - X, 9999); near = np.where(p <= q, P, Q); hit = (np.minimum(p, q) < 9999) & keep; o[hit] = ink[Y, near.clip(0, W - 1)][hit]; o[hit, 3] = 255
    return o


# ================================================================ 离窗最近的两层：路边（和站台一样快）、对面轨道（慢一半）

LANE, DECK = 1920, 1440
DECKRATE = .46
SIGNALS = [[1112, 71, "g"], [1112, 81, "r"]]                          # 路边信号灯：在 lane.png 第几列、多高、什么颜色


class Lv:
    """档位画布：1 最暗 14 最亮，横着接得上"""
    def __init__(s, w): s.w = w; s.a = np.zeros((270, w), int); s.on = np.zeros((270, w), bool); s.hot = np.zeros((270, w), bool); s.rod = np.zeros((270, w), int); s.Y, s.X = np.mgrid[:270, :w]
    def r(s, x, y, w, h, v):
        c = np.arange(x, x + w) % s.w; y0, y1 = max(0, y), min(270, y + h); s.a[y0:y1, c] = v; s.on[y0:y1, c] = True; s.rod[y0:y1, c] = 0
    def pole(s, x, y, w, h):
        """把这一块标成杆子：不参加糊，车越快它越细。存的是收掉几格以后这一列才没有（从两边往中间收）"""
        for i in range(w): c = (x + i) % s.w; s.rod[y:y + h, c] = np.where(s.on[y:y + h, c], min(2 * i + 1, 2 * (w - 1 - i)) + 1, 0)
    def up(s, x, y, w, h, d):
        c = np.arange(x, x + w) % s.w; q = s.a[y:y + h, c]; s.a[y:y + h, c] = np.where(s.on[y:y + h, c], np.clip(q + d, 1, 14), q)
    def rope(s, x0, x1, y0, y1, sag, v):
        last = None
        for x in range(x0, x1 + 1):
            t = (x - x0) / (x1 - x0); q = round(y0 + (y1 - y0) * t + 4 * sag * t * (1 - t)); a = q if last is None else min(q, last); b = q if last is None else max(q, last); s.r(x, a + (last is not None and q > last), 1, max(1, b - a), v); last = q
    def png(s): o = np.zeros((270, s.w, 4), np.uint8); o[..., 0] = s.a * 16 + 8; o[..., 1] = s.hot; o[..., 2] = s.rod * 16; o[..., 3] = 255; o[~s.on] = 0; return o


def plates(p, x, y, w, h, seed, base, face=0):
    """一面旧石墙：一大块一大块深浅不同，边是折线；零星裂纹、从压顶往下的水痕。整面一次算完，不分砖格"""
    r = np.random.default_rng(seed); n = max(3, w * h // 900); px, py = r.uniform(-10, w + 10, n), r.uniform(-6, h + 6, n); lv = r.choice([-1, 0, 0, 0, 1], n); yy, xx = np.mgrid[:h, :w]
    d = np.abs(xx[..., None] - px) + 1.7 * np.abs(yy[..., None] - py); q = base + lv[d.argmin(-1)] + (yy < h * .22) - (yy > h * .72).astype(int) + face
    for _ in range(max(2, w // 26)):                                   # 水痕：从上沿流下来，越往下越窄
        a, b, L = r.integers(0, w), r.integers(2, 6), r.uniform(.3, .9) * h; m = (yy < L) & (np.abs(xx - a - np.sin(yy * .23 + a) * .8) < b * (1 - yy / (L + 1))); q[m] -= 1
    for _ in range(max(1, w // 60)):                                   # 裂纹
        a, b = r.integers(4, max(5, w - 4)), r.integers(3, max(4, h - 8))
        for i in range(r.integers(7, 16)):
            if 0 <= a < w and 0 <= b < h: q[b, a] = base - 2; q[b, max(0, a - 1)] = base + 1
            b += 1; a += r.choice([-1, 0, 0, 1])
            if b >= h: break
    c = np.arange(x, x + w) % p.w; p.a[y:y + h, c] = np.clip(q, 1, 13); p.on[y:y + h, c] = True


def cope(p, x, w, y, h=4, v=10):
    """压顶石：上沿接天光，底下压一道影子"""
    p.r(x, y, w, h, v - 3); p.r(x, y, w, 1, v + 2); p.r(x, y + 1, w, 1, v); p.r(x, y + h, w, 2, 2); r = np.random.default_rng(x + 9)
    q = x + int(r.integers(12, 40))
    while q < x + w - 6: p.r(q, y + 1, 1, h - 1, v - 5); p.up(q + 1, y, int(r.integers(6, 20)), h, int(r.choice([-1, 0, 1]))); q += int(r.integers(26, 58))


def pier(p, x, y, w=12):
    """两段高低不一样的墙在这里收头：一根墩子，帽石挑出来，从头落到底"""
    p.r(x, y, w, 270 - y, 6); p.r(x, y, 2, 270 - y, 9); p.r(x + w - 3, y, 3, 270 - y, 3); p.r(x + w, y + 8, 3, 262 - y, 2); p.r(x - 2, y - 5, w + 4, 6, 7); p.r(x - 2, y - 5, w + 4, 1, 12); p.r(x - 2, y - 4, w + 4, 1, 10); p.r(x - 1, y + 1, w + 2, 2, 3)
    r = np.random.default_rng(x)
    for q in range(y + 14, 262, 17): p.r(x + 2, q + int(r.integers(-3, 4)), int(r.integers(4, w - 4)), 1, 4)


def lane():
    p = Lv(LANE); B = 270
    # 从左到右一段段：矮墙、铁栅、高墙、缺口（只剩一道沿）、台阶墙、板墙、矮墙。高低一变就有一根墩子
    plates(p, 0, 144, 316, B - 144, 3, 6); cope(p, 0, 316, 140)
    p.r(316, 146, 300, B - 146, 6); plates(p, 316, 150, 300, B - 150, 5, 6); cope(p, 316, 300, 146)
    plates(p, 616, 112, 268, B - 112, 7, 6); cope(p, 616, 268, 107, 5)
    plates(p, 884, 157, 316, B - 157, 11, 6); cope(p, 884, 316, 153)
    plates(p, 1200, 128, 170, B - 128, 13, 6); cope(p, 1200, 170, 124, 5)
    plates(p, 1370, 136, 150, B - 136, 17, 6); cope(p, 1370, 150, 132)
    plates(p, 1520, 150, 236, B - 150, 19, 6); cope(p, 1520, 236, 146)
    plates(p, 1756, 144, 164, B - 144, 3, 6); cope(p, 1756, 164, 140)
    # 高墙：几道扶壁、一排旧拱龛、管子
    for x in (676, 742, 818): p.r(x, 118, 13, B - 118, 7); p.r(x, 118, 2, B - 118, 10); p.r(x + 10, 118, 3, B - 118, 4); p.r(x + 13, 120, 3, B - 120, 3); [p.r(x + 6 - i // 2, 113 + i, 1 + i, 1, 8) for i in range(5)]
    for x in (634, 700, 767):                                          # 扶壁之间的拱龛，一只砌死了
        yy, xx = p.Y, p.X; m = (np.abs(xx - x - 16) < 15) & (yy >= 126) & (yy < 164) & ((yy >= 140) | ((xx - x - 16.) ** 2 + (yy - 140.) ** 2 < 15 ** 2)); e = m & ~np.roll(m, 1, 1); t = m & ~np.roll(m, 1, 0)
        p.a[m] = 3 if x != 700 else 5; p.a[m & np.roll(~m, -2, 1)] = 6; p.a[np.roll(t, -1, 0) & ~m] = 9; p.a[np.roll(e, -1, 1) & ~m] = 4
        if x == 700: [p.r(x + int(a), int(b), int(c), 1, 4) for a, b, c in ((3, 138, 9), (14, 144, 13), (5, 150, 11), (16, 156, 10))]
    p.r(616, 120, 268, 3, 5); p.r(616, 120, 268, 1, 9); p.r(616, 123, 268, 1, 2)
    for x in (640, 698, 770, 846): p.r(x, 118, 4, 7, 7); p.r(x, 118, 4, 1, 10)
    # 铁栅：每根都从顶梁落到墙头，矛头穿过上梁；中间几根撞弯了、少了一根
    p.r(316, 118, 300, 2, 6); p.r(316, 118, 300, 1, 9); p.r(316, 139, 300, 2, 5)
    r = np.random.default_rng(31)
    for i, x in enumerate(range(322, 612, 9)):
        if i in (17, 18): continue
        p.r(x, 114, 2, 33, 6); p.r(x, 114, 1, 33, 8); p.r(x, 111, 1, 3, 9); p.r(x - 1, 113, 3, 1, 8); p.pole(x, 111, 2, 7); p.pole(x, 120, 2, 19); p.pole(x, 141, 2, 5)
    [(p.r(476 + (j > 9) + (j > 17) + (j > 24), 120 + j, 2, 1, 7), p.pole(476 + (j > 9) + (j > 17) + (j > 24), 120 + j, 2, 1)) for j in range(26) if j not in (19, 20)]
    for x in (316, 412, 508, 604): p.r(x, 110, 6, 37, 7); p.r(x, 110, 1, 37, 10); p.r(x + 5, 110, 1, 37, 4); p.r(x - 1, 107, 8, 3, 9); p.r(x - 1, 107, 8, 1, 12); p.pole(x - 1, 107, 8, 3); p.pole(x, 110, 6, 8); p.pole(x, 120, 6, 19); p.pole(x, 141, 6, 5)
    # 板墙：旧波纹铁皮，每张宽窄不一，有一张翘了角
    x = 1534
    for i, w in enumerate((31, 24, 36, 28, 22, 33, 30)):
        top = 116 + (0, 2, -1, 1, 5, 0, 1)[i]; p.r(x, top, w, 147 - top, 6 + (0, 1, -1, 0, 1, -1, 0)[i]); p.r(x, top, w, 1, 10); p.r(x + w - 1, top + 1, 1, 146 - top, 3); p.r(x, top + 1, 1, 146 - top, 8)
        for q in range(4, w - 3, 5): p.up(x + q, top + 2, 2, 144 - top, -1)
        rr = np.random.default_rng(i); [p.up(x + int(rr.integers(1, w - 8)), int(rr.integers(top + 6, 138)), int(rr.integers(4, 9)), int(rr.integers(3, 8)), -1) for _ in range(3)]; x += w
    p.r(1534, 126, 204, 2, 4); p.r(1534, 126, 204, 1, 7)
    for x, y in ((610, 107), (878, 107), (1194, 124), (1364, 124), (1514, 132), (1750, 140), (1530 - 6, 114), (1738, 114)): pier(p, x, y) if x not in (1524, 1738) else None
    for x in (1527, 1738): p.r(x, 111, 7, 37, 6); p.r(x, 111, 2, 37, 9); p.r(x + 6, 111, 1, 37, 3); p.r(x - 1, 109, 9, 2, 10)
    # 配电箱两只、线槽、里程碑
    for x, y, w, h in ((126, 104, 34, 36), (166, 114, 22, 26), (1820, 112, 30, 32)):
        p.r(x, y, w, h, 7); p.r(x, y, w, 1, 12); p.r(x, y + 1, 2, h - 1, 10); p.r(x + w - 3, y + 1, 3, h - 1, 4); p.r(x - 2, y - 3, w + 4, 3, 8); p.r(x - 2, y - 3, w + 4, 1, 12); p.r(x + w // 2, y + 4, 1, h - 8, 3); p.r(x + w // 2 + 1, y + 4, 1, h - 8, 9)
        for q in range(3): p.r(x + 5, y + 7 + q * 3, w // 2 - 8, 1, 4)
        p.r(x + w // 2 + 3, y + h // 2, 2, 5, 11); p.r(x + 3, y + h - 3, w - 6, 3, 3); p.r(x + 4, y + h, 5, 4, 5); p.r(x + w - 9, y + h, 5, 4, 5)
    for x, y in ((152, 109), (1842, 117)): p.r(x, y, 2, 2, 13); p.hot[y:y + 2, x:x + 2] = True      # 箱上一粒亮着的灯
    p.r(188, 133, 128, 3, 6); p.r(188, 133, 128, 1, 9); [p.r(x, 136, 4, 4, 5) for x in (206, 251, 300)]
    p.r(1290, 134, 26, 15, 8); p.r(1290, 134, 26, 1, 12); p.r(1290, 148, 26, 1, 3); p.r(1295, 138, 15, 2, 3); p.r(1295, 142, 9, 2, 3)
    # 信号柱：站在缺口里，后头是城。两只灯罩朝着来车，帽檐挑出去；红绿两粒由脚本点亮，快了拖成彩线
    x = 1110; p.r(x, 62, 5, 95, 7); p.r(x, 62, 1, 95, 11); p.r(x + 4, 62, 1, 95, 4); p.r(x - 4, 150, 13, 4, 6); p.r(x - 4, 150, 13, 1, 10); p.r(x - 4, 64, 13, 26, 4); p.r(x - 4, 64, 13, 1, 9); p.r(x - 4, 64, 1, 26, 8)
    for y in (69, 79): p.r(x - 1, y, 7, 7, 2); p.r(x - 3, y - 2, 11, 2, 8); p.r(x - 3, y - 2, 11, 1, 11)
    for y in range(96, 148, 8): p.r(x + 5, y, 6, 1, 6); p.r(x + 11, y - 1, 1, 9, 6); p.pole(x + 11, y - 1, 1, 9)
    p.pole(x, 90, 5, 60)
    # 接触网的杆，480 一根；两根线一直连着
    for k in range(4):
        X = 90 + 480 * k + (0, -34, -28, 16)[k]; N = 90 + 480 * (k + 1) + (-34, -28, 16, 0)[k]
        p.rope(X, N, 74, 74, 9, 4); p.rope(X, N, 97, 97, 1, 5)
        p.r(X - 3, 52, 6, 218, 4); p.r(X - 3, 52, 1, 218, 8); p.r(X + 2, 52, 1, 218, 2); p.r(X - 26, 72, 52, 3, 5); p.r(X - 26, 72, 52, 1, 9); p.r(X - 26, 94, 52, 2, 5); p.r(X - 26, 94, 52, 1, 8)
        for i in range(20): p.r(X - 23 + i, 94 - i, 2, 1, 5); p.r(X + 21 - i, 94 - i, 2, 1, 5)
        for x in (X - 24, X + 22): p.r(x, 75, 3, 5, 9); p.r(x, 96, 3, 2, 9)
        rr = np.random.default_rng(k); [p.r(X - 3, int(y), int(rr.integers(3, 7)), 1, 7) for y in np.cumsum(rr.integers(11, 23, 9)) + 56]; [p.pole(X - 3, y, 6, h) for y, h in ((52, 20), (75, 19), (96, 174))]
    return p.png()


def deck():
    """对面那条线：一座低高架。钢轨一道亮边，道碴、钢梁、几根桥墩，隔很远一根矮杆"""
    p = Lv(DECK); r = np.random.default_rng(8); X = np.arange(DECK)
    p.r(0, 136, DECK, 22, 6); p.r(0, 136, DECK, 2, 9); p.r(0, 138, DECK, 1, 5); p.r(0, 155, DECK, 3, 8); p.r(0, 155, DECK, 1, 10); p.r(0, 158, DECK, 2, 3)
    top = 132 + np.round(1.2 * np.sin(X * np.pi * 2 / 180) + .8 * np.sin(X * np.pi * 2 / 48 + 1)).clip(-1, 1).astype(int)                 # 道碴：一条起伏的坡，零星几块石头亮一档
    for x in X: p.r(int(x), int(top[x]), 1, 136 - int(top[x]), 6)
    for x, y, w in zip(r.integers(0, DECK, 150), r.integers(132, 136, 150), r.integers(2, 5, 150)): p.r(int(x), int(y), int(w), 1, int(r.choice([4, 5, 7, 8])))
    p.r(0, 128, DECK, 2, 9); p.r(0, 128, DECK, 1, 12); p.r(0, 130, DECK, 1, 4); p.r(0, 131, DECK, 1, 5)
    for i, x in enumerate((38, 93, 162, 214, 290, 341, 402, 471, 525, 598, 650, 719, 781, 836, 905, 962, 1030, 1084, 1150, 1217, 1262, 1330, 1391)): p.r(x, 139, 3, 16, 8); p.r(x, 139, 1, 16, 9); p.r(x + 3, 139, 2, 16, 4)
    for x in (120, 430, 742, 1066, 1372): p.r(x, 158, 26, 112, 6); p.r(x, 158, 3, 112, 8); p.r(x + 21, 158, 5, 112, 4); p.r(x - 5, 158, 36, 5, 7); p.r(x - 5, 158, 36, 1, 10); p.r(x - 3, 163, 32, 2, 3)
    for x in (262, 820, 1180): p.r(x, 100, 3, 29, 6); p.r(x, 100, 1, 29, 9); p.r(x - 9, 104, 21, 2, 6); p.r(x - 9, 104, 21, 1, 9); [p.r(x + a, 101, 2, 3, 8) for a in (-8, 9)]; p.pole(x, 100, 3, 4); p.pole(x, 106, 3, 22)
    x = 560; p.r(x, 108, 40, 20, 7); p.r(x, 108, 40, 1, 11); p.r(x, 105, 42, 3, 6); p.r(x - 1, 105, 43, 1, 10); p.r(x + 37, 109, 3, 19, 4); p.r(x + 6, 113, 11, 8, 3); p.r(x + 24, 113, 8, 15, 4); p.r(x + 7, 114, 9, 6, 12); p.hot[114:120, x + 7:x + 16] = True      # 道班房，亮着一扇窗
    return p.png()


def lane_lut(name):
    """路边、对面轨道的颜色：270 × 32。明暗和远处的楼错开，色相跟着这一站"""
    import oscar_metro_art as art
    o = np.zeros((270, 32, 4), np.uint8); o[..., 3] = 255; tint = {"central": lambda l: (.016 + .06 * max(0, l - .1), 345 + 45 * min(1, l / .42)), "visit": lambda l: (.007, 230), "law": lambda l: (.012 + .012 * l, 182 - 20 * l), "terminal": lambda l: (.014 + .03 * l, 168 - 12 * l)}[name]
    lo, hi = {"central": ((.10, .52), (.17, .45)), "visit": ((.12, .48), (.21, .43)), "law": ((.09, .41), (.13, .34)), "terminal": ((.09, .45), (.15, .39))}[name]; lamp = {"central": (.80, .11, 74), "visit": (.74, .02, 215), "law": (.70, .05, 150), "terminal": (.80, .10, 78)}[name]
    for i, (a, b) in enumerate((lo, hi)):
        for v in range(16): l = a + (b - a) * (max(0, v - 1) / 13) ** 1.15; c, h = tint(l); o[:, i * 16 + v, :3] = [int(round(q)) for q in (art.lab(l, art.ab(c, h)) if v != 15 else art.lab(lamp[0] * (1 - .15 * i), art.ab(*lamp[1:])))]
    return o


# ================================================================ 彩色的近处：站台、隧道壁、洞口

def few(cols, n):
    """从图里原有的颜色挑 n 个代表：先挑最多的，再挑离得最远的"""
    u, c = np.unique(cols.reshape(-1, 3), axis=0, return_counts=True); u = u.astype(float); w = np.sqrt(c / c.sum()); pick = [int(c.argmax())]; d = ((u - u[pick[0]]) ** 2).sum(1)
    while len(pick) < min(n, len(u)): k = int((np.sqrt(d) * w ** .5).argmax()); pick.append(k); d = np.minimum(d, ((u - u[k]) ** 2).sum(1))
    return u[pick]


def snap():
    """隧道里平均出来的颜色 → 隧道和洞口原有的颜色。16×16×16 摊成 256×16，查一下就行"""
    P = lambda n: np.array(Image.open(OUT / (n + ".png")).convert("RGBA")); op = lambda a: a[a[..., 3] > 0][:, :3]; c = np.concatenate([few(op(P("tunnel")), 22), few(op(P("mouth")), 7)])
    g = (np.stack(np.meshgrid(np.arange(16), np.arange(16), np.arange(16), indexing="ij"), -1).reshape(-1, 3) + .5) * 16; o = np.zeros((16, 256, 4), np.uint8); o[..., 3] = 255; R, G, B = (g // 16).astype(int).T
    k = ((g[:, None] - c[None]) ** 2 @ np.array([.3, .5, .2])).argmin(1); o[G, B * 16 + R, :3] = c[k]; return o


def eight(a):
    """路边、对面轨道每 8 列先平均好：R 档位 ×17，G 亮着的窗占多少，B 盖住多少，A 杆子占多少（255 没有，127 全是）。糊得长也只要取二十来次"""
    rod = a[..., 2] > 0; on = (a[..., 3] > 0) & ~rod; hot = on & (a[..., 1] > 0); q = np.dstack([(a[..., 0] // 16) * (on & ~hot) * 17., hot * 255., on * 255., 255. - rod * 128.]); c = np.cumsum(np.concatenate([np.zeros_like(q[:, :1]), q, q[:, :8]], 1), 1); o = np.zeros(a.shape, np.uint8); o[...] = np.round((c[:, 8:8 + a.shape[1]] - c[:, :a.shape[1]]) / 8); return o


def lit_part(tun):
    """灯罩里亮着的格子，0 到 1，旧灯只算六成"""
    a = tun[..., :3].astype(float) @ np.array([.3, .59, .11]); y, x = np.mgrid[:270, :480]; box_ = (y > 90) & (y < 103) & (np.abs((x - 45 + 80) % 160 - 80) < 7); return np.where(box_ & (a > 110), np.where(np.abs(x - 205) < 9, .62, 1.0), 0.0)


def soft(tun):
    """隧道壁每 16 列先平均好，下半张的红 = 灯占多少。快的时候隔 16 列取一个，长长一段也只要取二十来次"""
    a = tun.astype(float); lamp = lit_part(tun); q = np.dstack([a[..., :3], lamp * 255]); c = np.cumsum(np.concatenate([np.zeros((270, 1, 4)), q, q[:, :16]], 1), 1); q = np.clip(np.round((c[:, 16:496] - c[:, :480]) / 16), 0, 255).astype(np.uint8); o = np.full((540, 480, 4), 255, np.uint8); o[:270, :, :3] = q[..., :3]; o[270:, :, 0] = q[..., 3]; return o


# ================================================================ 拼一屏窗外：和 outside.gd 一步一步对着写

def ss(a, b, x): t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def dice(i, k): return np.modf(np.modf(np.sin(i * 12.9898 + k * 78.233) * 43758.5453)[0] + 1)[0]
def lerp(a, b, t): return a + (b - a) * t


def easy(L):
    """慢的时候先不糊：照实算不到三格多，画面还是清楚的，再往上平平地追上去，十格以后照实算。不然字和细杆刚起步就散了"""
    return L * ss(2.5, 10, L)
def smear(v): return min(CAP, easy(v / SHUTTER))
MORE = dict(far=4.4, midfar=3.0, mid=3.4)
def city(v, ly, r):
    """楼那几层糊多长。照实算，最快时中楼也只有十来格，看着还是清楚的；所以越快越往上加，冲出隧道那会儿整座城是一道道横条，慢下来再看清。楼脊和天不加"""
    return min(CAP, easy(v * r / SHUTTER * (1 + MORE.get(ly, 0) * ss(500, 2100, v))))
def mark(v, rate, more=None):
    """地标糊多长，只看车速。离站进站时慢，一直是清楚的；隔一站那趟冲过金融街，金楼从头到尾和近旁的楼一样拖成硬边横条"""
    return min(CAP, v * rate / SHUTTER * (1 + (MARK if more is None else more) * ss(600, 1500, v))) * ss(600, 900, v)
MARK, MARKGRAIN = 4.4, 26.
def glow(v): return min(GLOWCAP, v / SHUTTER * (1 + 14 * ss(400, 1000, v)))      # 隧道灯亮，在眼睛里留得久：每秒过三盏以后就开始连成一条


def state(D, a, b, t, look=0.0, hurry=1.0, dist=None):
    """这一刻的所有数：第几段、镜头在哪、糊多长、天色到哪"""
    row = line(D, a, b); i, j = row.index(a), row.index(b); way = 1 if j > i else -1; R = road(D, a, b); S = R["right" if way > 0 else "left"]; stops = [a, b] if abs(i - j) == 1 else [a, row[(i + j) // 2], b]
    gone, v, acc = at(R["curve"], t); gone = gone if dist is None else dist; past = gone - S["late"]; pos = gone * way + look; leg = sum(past >= q for q in R["swap"]); mx = 0.0
    for (x0, m0), (x1, m1) in zip(R["mix"], R["mix"][1:]):
        if past >= x0: mx = lerp(m0, m1, min(1, (past - x0) / max(1, x1 - x0)))
    k = min(int(mx), len(stops) - 2); return dict(R=R, S=S, way=way, stops=stops, gone=gone, past=past, pos=pos, v=v * hurry, speed=v / R["top"], acc=acc, leg=leg, pair=(stops[k], stops[k + 1]), mix=mx - k, total=mx, anchor=S["halts"][leg])


def hop(t, gone, v):
    """过轨缝：慢的时候一下一下，每下 .05 秒；快了变成断断续续的轻抖，一秒三四下，不是每帧都跳"""
    if v < 60: return 0
    if v < 620: return -int(gone % 214 < v * .05)
    return -int(dice(int(t * 11), 4.0) < .32)


def gloom(s): return max([0.0] + [min(1, max(0, (s["past"] - a - 120) / 160)) * min(1, max(0, (b - s["past"]) / 200)) for a, b in s["S"].get("dark", s["R"]["dark"])])


_c = {}
def pic(n):
    if n not in _c: _c[n] = np.array(Image.open(OUT / (n + ".png")).convert("RGBA"))
    return _c[n]


def near_plane(s, ip, L, Lt):
    """站台、隧道、洞口在同一个平面上，当成一张长图来糊。返回颜色和盖住没有"""
    pad = 250; X = np.arange(-pad, 480 + pad) + ip; o = np.zeros((270, len(X), 5), np.float32); ink = np.zeros((270, len(X), 4), np.float32); fine = 1 < L <= INKCUT; tun = np.zeros(len(X), bool); own = np.zeros(len(X), bool); gap = np.zeros((270, len(X)), bool)
    for n, h in zip(s["stops"], s["S"]["halts"]):
        q = X - (h - 420); m = (q >= 0) & (q < 960)
        if m.any(): a = _c.setdefault("fine" + n, strokes(pic("stop_" + n))) if fine else None; ink[:, m] = a[1][:, q[m]] if fine else 0; a = (a[0] if fine else pic("stop_" + n))[:, q[m]]; on = a[..., 3:] > 0; o[:, m, :3] = a[..., :3] * on; o[:, m, 3:4] = on; stop = n; own |= m
    for a, b in s["S"]["tunnels"]:
        m = (X >= a) & (X < b); q = pic("tunnel")[:, (X[m] - a) % 480]; o[:, m, :3] = q[..., :3]; o[:, m, 3] = 1; o[:, m, 4] = _c.setdefault("lit", lit_part(pic("tunnel")))[:, (X[m] - a) % 480]; tun |= (X >= a - 72) & (X < b + 72)
        for m, q in (((X >= a - 72) & (X < a), X - a + 72), ((X >= b) & (X < b + 72), b + 71 - X)):
            if m.any(): z = pic("mouth")[:, q[m]]; on = z[..., 3:] > 0; o[:, m, :3] = np.where(on, z[..., :3], o[:, m, :3]); o[:, m, 3:4] = np.maximum(on, o[:, m, 3:4]); gap[:, m] = ~on[..., 0] & own[m]      # 折跃站的洞口贴着站台：石头缺口里露出来的是站台的墙，按站台糊，不按隧道糊
    view = slice(pad, pad + 480)
    if not o[..., 3].any(): return None
    if max(L, Lt if tun.any() else 0) <= 1: q = o[:, view]; return np.dstack([q[..., :3], q[..., 3] * 255])
    def cut(L):
        if L <= 1: return o[:, view]
        n = int(np.ceil(L)); k = int(L // 2); c = np.concatenate([np.zeros_like(o[:, :1]), np.cumsum(o, 1, dtype=np.float64)], 1); i = np.arange(480) + pad - k; return (c[:, i + n - 1] - c[:, i] + o[:, np.minimum(i + n - 1, len(X) - 1)] * (L - n + 1)) / L
    tv = tun[view]; deep = tv[None] & ~gap[:, view]; f = np.where(deep[..., None], cut(Lt), cut(L)) if tv.any() else cut(L); T = np.where(deep, gate(Lt, X[view], 6), gate(L, X[view], 6)); c = f[..., :3] / np.maximum(f[..., 3:4], 1e-6); mid = o[:, view, :3]
    if tv.any():
        g = np.clip((c + ((T - .5) * 26)[..., None] * (deep & (Lt > 60))[..., None]) // 16, 0, 15).astype(int); q = _c.setdefault("snap", snap())[g[..., 1], g[..., 2] * 16 + g[..., 0], :3].astype(float); same = np.abs(c - mid).max(-1) < 1.5; q = np.where(same[..., None], mid, q)
    if not deep.all():
        z = nearest(np.dstack([o[..., :3], o[..., 3] * 255]).astype(np.float32)[:, pad - 60:pad + 540], L, X[pad - 60:pad + 540], 6, 0, ss(14, INKCUT, L))[:, 60:540] if L > 1 else np.dstack([mid, o[:, view, 3] * 255])
        if fine: k = drag(ink, L, X, 6)[:, view]; z = np.where((k[..., 3:] > 0) & ~deep[..., None], k, z)
        if not tv.any(): return z
        q = np.where(deep[..., None], q, z[..., :3])
    lam = f[..., 4] * min(9.5, 1 + max(0, Lt - 14) * .055) + (T - .5) * .25                        # 灯：糊开以后还亮着，连成一条
    if Lt > 1:
        for lo, col in LINE: m = deep & (lam > lo) & (f[..., 4] > 0) & ~same; q[m] = col
    return np.dstack([q, np.where(deep, f[..., 3] > T, z[..., 3] > 0) * 255.] if not deep.all() else [q, (f[..., 3] > T) * 255.])
LINE = [(.16, (150, 92, 48)), (.34, (206, 138, 70)), (.52, (242, 190, 112)), (.72, (255, 226, 164))]


def over(o, q, x0=0): m = q[..., 3] > 0; o[:, x0:x0 + q.shape[1]][m] = q[..., :3][m]


def window(D, a, b, t, look=0, hurry=1.0, dist=None, words=None):
    """整屏窗外。words(o, 字, x, y, 站) 用来写站牌"""
    import oscar_station_preview as pv
    s = state(D, a, b, t, look, hurry, dist); o = np.zeros((270, 480, 3)); ip = int(np.floor(s["pos"] + .5)); v = s["v"]; hp = hop(t, s["gone"], v); st = D["stops"][s["stops"][s["leg"]]]; jail = st["kind"] == "jail"; pa, pb = s["pair"]
    m = s["mix"] if not jail else float(D["stops"][pb]["kind"] == "jail"); lut = np.round(pic("lut_" + pa) * (1 - m) + pic("lut_" + pb) * m).astype(np.uint8); dens = lerp(D["stops"][pa]["dens"], D["stops"][pb]["dens"], s["mix"]); side = 96 if st["kind"] == "mall" else 0; here = s["stops"][s["leg"]]; wet = sum(max(0, 1 - abs(s["total"] - i)) for i, n in enumerate(s["stops"]) if n == "law")
    full = any(A <= ip and ip + 480 <= B for A, B in s["S"]["tunnels"]); lift = lambda q, h: np.roll(q, h, 0) if h else q
    if not full:
        for i, ly in enumerate(("sky", "ridge", "far", "midfar", "mid")):
            r = D["rates"][ly]; q = indexed(pic(st["kind"] + "_" + ly), lut, side + i * 16, dens * D["lit"][ly], city(v, ly, r), int(np.floor((s["pos"] - s["anchor"]) * r + .5)) + st.get("phase", {}).get(ly, 0) if r else 0, i); down = st.get("sink", {}).get(ly, 0); q = np.concatenate([q[:down] * 0, q[:270 - down]]) if down else q; over(o, lift(q, hp if i > 2 else 0))
            mk = st["mark"]
            if mk["after"] == ly:
                x = int(np.floor(mk["first"] - (s["pos"] - s["anchor"]) * mk["rate"] + .5))
                if "halo" in mk and -600 < x < 840:                          # 塔顶的光，加亮
                    h = pic(mk["img"] + "_halo"); X, Y = x + mk["halo"][0], mk["y"] + mk["halo"][1]; a0, a1, b0, b1 = max(0, X), min(480, X + h.shape[1]), max(0, Y), min(270, Y + len(h)); o[b0:b1, a0:a1] += h[b0 - Y:b1 - Y, a0 - X:a1 - X, :3] * (h[b0 - Y:b1 - Y, a0 - X:a1 - X, 3:] / 255.) if a1 > a0 else 0
                if mk["img"] and -600 < x < 840:
                    g = np.zeros((270,) + pic(mk["img"]).shape[1:]); g[mk["y"]:mk["y"] + len(pic(mk["img"]))] = pic(mk["img"]); x0, x1 = max(0, x), min(480, x + g.shape[1])   # 地标不糊，满屏横条里就它还认得出来
                    L = mark(v, mk["rate"], mk.get("more"))
                    if L > 1:
                        e = 64; q = np.pad(g, ((0, 0), (e, e), (0, 0))).astype(np.float32); q[..., :3] *= q[..., 3:] > 0; q = lift(nearest(q, L, np.arange(q.shape[1]) - e, 7, MARKGRAIN), hp if i > 2 else 0); x0, x1 = max(0, x - e), min(480, x - e + q.shape[1])
                        if x1 > x0: over(o, q[:, x0 - x + e:x1 - x + e], x0)
                    elif x1 > x0: over(o, lift(g[:, x0 - x:x1 - x], hp if i > 2 else 0), x0)
                if here == "visit" and -600 < x < 840: pv.sweep_light(o, x, t)
        hide = [(h - 420 + D["stops"][n]["wall"][0], h + 540 - D["stops"][n]["wall"][1]) for n, h in zip(s["stops"], s["S"]["halts"])]
        for i, side_ in ((0, s["way"] < 0), (-1, s["way"] > 0)): hide[i] = (hide[i][0], 1e6) if side_ else (-1e6, hide[i][1])                       # 起点和终点外侧什么都没有，和站台开场那一屏一样
        X = np.arange(480) + ip; keep = ~np.any([(X >= x0) & (X < x1) for x0, x1 in hide], 0)
        LL = np.round(_c.setdefault("LL" + pa, lane_lut(pa)) * (1 - s["mix"]) + _c.setdefault("LL" + pb, lane_lut(pb)) * s["mix"]).astype(np.uint8)
        q = indexed(_c.setdefault("deck", deck()), LL, 16, 1, smear(v * DECKRATE), int(np.floor(s["pos"] * DECKRATE + .5)), 4, 2.6, True); q[:, ~keep] = 0; over(o, lift(q, hp))
        rain(o, s, t, wet)
        q = indexed(_c.setdefault("lane", lane()), LL, 0, 1, smear(v), ip, 5, 3.6, True); q[:, ~keep] = 0; over(o, lift(q, hp)); signals(o, s, ip, hp, hide, v)
    for n, h in zip(s["stops"], s["S"]["halts"]):                            # 折跃站的拱洞里：对面站台、铁柱，各走各的倍率
        for i, (img, x0, r) in enumerate(D["stops"][n].get("back", []) if -1040 < h - 420 - ip < 492 else []):
            x = int(x0 - np.floor((ip - h + 280) * r + .5)); a, b_ = max(0, -x - 70), min(pic(img).shape[1], 550 - x); q = np.zeros((270, 620, 4), np.float32); q[:, x + a + 70:x + b_ + 70] = pic(img)[:, a:b_]; L = smear(v * r)
            over(o, lift(nearest(q, L, np.arange(620) - 70 - x, 8 + i) if L > 1 else q, hp)[:, 70:550])
    q = near_plane(s, ip, smear(v), glow(v))
    if q is not None: over(o, lift(q, hp))
    if full: signals(o, s, ip, hp, None, v)
    for n, h in zip(s["stops"], s["S"]["halts"]):
        for k in (0, 480):
            x = h - 420 + k + D["stops"][n]["sign"][0] - ip
            if words and -180 < x < 480 + 80 and k + D["stops"][n]["sign"][0] < 960: words(o, n, x, D["stops"][n]["sign"][1] + hp, smear(v))
    for lx, p, tint, n in stand_lamps(D, s):
        x = int(np.floor(lx - s["pos"] + .5))
        if n == "law" and -70 < x < 550:
            for q in (1, .55): cone(o, x, 5 * q, 34 * q, tint)
    for n, h in zip(s["stops"], s["S"]["halts"]):
        for l in D["stops"][n].get("cone", []):
            if v < 900: pv.shaft(o, pic("jail_beam"), int(np.floor(h - 420 + l - s["pos"] + .5)), 70)
    s["wet"] = wet; s["hop"] = hp; s["full"] = full; return o, s


def cone(o, x, a, b, tint):
    im = Image.new("L", (480, 270)); ImageDraw.Draw(im).polygon([(x - a, 50), (x + a, 50), (x + b, 212), (x - b, 212)], fill=255); o += (np.asarray(im) > 0)[..., None] * np.array(tint) * .055


def stand_lamps(D, s):
    h = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)); return [(g - 420 + x, p, h(D["stops"][n]["tint"]), n) for n, g in zip(s["stops"], s["S"]["halts"]) for x, p in D["stops"][n]["lamps"]]


def tunnel_lamps(D, s):
    out = []
    for a, b in s["S"]["tunnels"]:
        i = int((s["pos"] - 160 - a) // 160)
        for k in range(max(0, i), i + 7):
            x = a + 45 + 160 * k
            if x < b - 10: out.append((x, (1.0, .62, .9)[k % 3], (255, 184, 104), ""))
    return out


COLOR = {"r": ((255, 122, 96), (214, 62, 52), (122, 30, 34)), "g": ((206, 255, 204), (92, 206, 140), (30, 104, 82))}
def signals(o, s, ip, hp, hide, v):
    """信号灯：慢的时候是一粒圆灯，快了拖成一道彩线，两头细中间粗"""
    if hide is None: P = [(a + 300 + 1130 * k, y, c) for a, b in s["S"]["tunnels"] for k in range(int((ip - 400 - a) // 1130), int((ip + 900 - a) // 1130) + 1) if 0 <= k and a + 300 + 1130 * k < b - 40 for y, c in (((118, "g"),) if k % 3 else ((118, "r"),))]
    else: P = [(x + LANE * k, y, c) for x, y, c in SIGNALS for k in range((ip - 400) // LANE, (ip + 900) // LANE + 1)]; P = [q for q in P if not any(x0 <= q[0] < x1 for x0, x1 in hide)]
    L = smear(v) * (1 + .6 * ss(150, 300, v))
    for i, (x, y, c) in enumerate(P):
        x -= ip; y += hp; far = int(L // 2); bar = lambda e, y0, h, col: o.__setitem__((slice(y0, y0 + h), slice(max(0, x - far + e), max(0, min(480, x + far + 5 - e)))), col)
        if x + far < -8 or x - far > 488: continue
        if L < 5: bar(1, y, 5, COLOR[c][1]); bar(0, y + 1, 3, COLOR[c][1]); bar(1, y + 1, 2, COLOR[c][0])
        else: bar(0, y + 2, 1, COLOR[c][1]); bar(int(L * .10), y + 1, 3, COLOR[c][1]); bar(int(L * .22), y + 2, 1, COLOR[c][0])


def rain(o, s, t, wet):
    """雨：车越快越平越长。一滴一串整格的短横，拐一行接一行，不断开"""
    V = s["v"] * .55
    for i in range(int(170 * wet)):
        fall = 300 + 90 * dice(i, 1); y = (dice(i, 2) * 300 + t * fall) % 300 - 15; x = (dice(i, 3) * 640 - s["pos"] * .55 - t * 46) % 640 - 80; dx = -(46 + s["way"] * V); n = np.hypot(dx, fall); L = 6 + 5 * dice(i, 4) + min(46, V * .034); ex, ey = dx / n * L, fall / n * L; al = (.30 + .25 * dice(i, 5)) * (1 - .35 * min(1, V / 1500)); rows = max(1, int(round(ey)))
        for r in range(rows):
            x0, x1 = sorted((round(x + ex * r / rows), round(x + ex * (r + 1) / rows))); yy = int(round(y)) + r; x0, x1 = max(0, x0), min(480, max(x1, x0 + 1))
            if 0 <= yy < 270 and x1 > x0: o[yy, x0:x1] = o[yy, x0:x1] * (1 - al) + np.array((153, 184, 171)) * al


# ================================================================ 出数据和图

def bake(d):
    """往 ride.json 那份字典里加路程，画好路边两层和隧道的快图。站台、楼、隧道原来的图一张都不改"""
    r = routes(); n = r["next"]; d.update(total=n["total"], end=n["end"], speed=n["top"], calm=n["calm"], dark=n["dark"][0], routes=r, deckrate=DECKRATE, signals=SIGNALS)
    save = lambda a, k: Image.fromarray(a).save(OUT / (k + ".png")); a, b = lane(), deck()
    save(a, "lane"); save(eight(a), "lane_soft"); save(b, "deck"); save(eight(b), "deck_soft"); save(soft(pic("tunnel")), "tunnel_soft"); save(snap(), "tunnel_snap"); [save(np.concatenate(strokes(pic("stop_" + k))), "stop_" + k + "_soft") for k in d["stops"]]; [save(lane_lut(k), "lut_lane_" + k) for k in d["stops"]]
    return d
