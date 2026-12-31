"""法院外面那段墙：世界 x -960 到 120，y -64 到 228。材料、雾、湿边、路灯都用法务部那套（oscar_law_gate.Wall，只引用不改），所以和原来的街是一层皮。
坐标全写在 AT 里，总图、街景、动图都从这里取。路灯照作者的间隔 240 接着往西排。"""
import contextlib, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import oscar_law_gate as g
from oscarkit.light import smooth_noise
ROOT = Path(__file__).resolve().parents[3]
W, H, OX, OY, FOOT = 1080, 293, 960, 64, 218
C = -490                                                    # 法院正中
AT = dict(街西头=-960, 法院西=-830, 侧门=-787, 西座=-682, 门=C, 东座=-298, 法院东=-150, 楼角=-58, 接缝=0)
COLS = [C + d for d in (-142, -92, -42, 42, 92, 142)]        # 六根柱子，门在当中那一跨
STAIR = (-655, -325)
TREADS = [212, 206, 200, 194, 188, 182, 176, 170]            # 每一级第一格实地；最后一个是门前平台
DECK = 170
LAMPS = [130.5 - 240 * i for i in range(-1, 5) if i != 1]        # 雾口那一盏（-109.5）不要：那里站着公正雕像，它自己有灯
OPT = dict(columns=True, arms="拦", door=0)                       # 拆层用：柱子要不要、闸杆（拦 / 放 / 无）、门开到第几格（0 是平时那条缝，4 全开）
@contextlib.contextmanager
def world():
    """把画板挪到西边来；用完放回去，原来的街照样能拼"""
    old = {k: getattr(g, k) for k in ("W", "H", "X", "Y", "LAMPS")}; g.W, g.H = W, H; g.X, g.Y = np.meshgrid(np.arange(W) - OX, np.arange(H) - OY); g.LAMPS = LAMPS
    try: yield
    finally: [setattr(g, k, v) for k, v in old.items()]
def nz(sx, sy, seed): n = np.asarray(smooth_noise(H, W, sx, sy, seed)); return n / (np.abs(n).max() + 1e-6)
def row(y): return g.Y == y

def ashlar(w, x0, x1, ys, wide, seed, amt=.013, deep=.036):
    """大块石头砌的整面墙。先是整面的几道斜的大光面，穿过石缝不断；缝大多磨平了，只在墙角、棱边和个别地方露一截，不连成格子"""
    r = np.random.default_rng(seed); m0 = g.box(x0, ys[0], x1, ys[-1]); f = nz(52, 60, 300) + .45 * nz(19, 34, 301); w.add(m0, np.floor(f * 3.2 + .5) * .009); show = nz(17, 9, 302) + .35 * (np.minimum(g.X - x0, x1 - 1 - g.X) < 9)
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        x = x0 - (wide // 2 if j % 2 else 0)
        while x < x1:
            n = int(wide * r.uniform(.86, 1.16)); m = g.box(max(x, x0), a, min(x + n, x1), b); c = r.uniform(.2, .8) * n; e = m & (show > .34)
            w.add(e & (g.X == x), -deep * .8); w.add(e & row(b - 1), -deep * .8); w.add(e & row(a) & (g.X > x + 2) & (g.X < x + n - 2), .015)
            if r.random() < .16: w.add(m & (np.abs(g.X - x - c) / (n * .34) + np.abs(g.Y - (a + b) / 2) / ((b - a) * .55) < 1), r.choice([-1, 1]) * amt)
            x += n
def patch(w, m, seed, amt, sx=9, sy=7, lim=.35): w.add(m & (nz(sx, sy, seed) > lim), amt)
def weep(w, x, y, n, v=-.032, k=2): w.streak(x, y, n, v, k)

def ends(w):
    """两头的楼。东边接着原来那栋旧楼往西画完，到楼角为止；西边一栋把街收住"""
    b = g.box(-58, -64, 0, FOOT); w.put(b, .18, 2, g.WARM); g.grain(w, b, 9, .024)
    w.put(g.box(-41, 8, -15, 58), .15, 0)
    g.pane(w, -41, 16, -15, 58, 61, d=2); g.pane(w, -41, -44, -15, -6, 62, d=2)
    w.put(g.box(-58, 66, 0, 74), .2, 5, g.WARM); w.slabs(-58, 0, [66, 74], 70, 3)
    k = g.box(-58, -64, -46, 199); w.put(k, .2, 5, g.WARM); w.slabs(-58, -46, [-64, -40, -16, 8, 32, 54, 74, 98, 120, 146, 170, 199], 20, 31); w.put(g.box(-60, 64, -44, 68), .215, 8); w.put(g.box(-60, 68, -45, 75), .19, 7)
    w.put(g.box(-60, 196, 0, 199), .22, 6, g.COOL); m = g.box(-60, 199, 0, FOOT); w.put(m, .155, 5, g.COOL); w.slabs(-60, 0, [199, FOOT], 46, 12)
    for x, n in ((-41, 40), (-20, 26), (-36, 60)): weep(w, x, 74, n, -.034)
    # 抹灰掉了一片
    m = b & (np.hypot((g.X + 29) / 14, (g.Y - 158) / 19) + nz(5, 5, 21) * .3 < 1) & (g.X > -46); w.put(m, .15, 1, g.COOL); r = np.random.default_rng(6); y = 136
    while y < 182:
        h = int(r.integers(7, 11)); x = -46
        while x < 2: q = int(r.integers(9, 18)); k = m & g.box(x, y, x + q, y + h); w.add(k, r.choice([-.01, .008, .02, .03])); w.add(k & ((g.X == x) | row(y + h - 1)), -.028); x += q
        y += h
    # x = 0 是两栋楼的交界：立一根壁柱。旧楼的抹灰和露砖到柱子边上为止，是被它挡住的；柱子往前凸，朝灯的右棱亮，左边墙上落影
    k = g.box(-10, -64, 0, 199); w.put(k, .205, 9, g.WARM); f = nz(7, 46, 23); w.add(k & (f > .3), -.012); w.add(k & (f < -.35), .012); w.add(g.box(-10, -64, -8, 199), -.03); w.add(g.box(-3, -64, 0, 199), .03); w.add(g.box(-16, -64, -10, 196), -.03); w.add(g.box(-12, -64, -10, 196), -.03)
    for y0, y1, x0, L, d in ((62, 66, -11, .215, 10), (66, 74, -13, .222, 12), (74, 77, -11, .19, 10), (190, 194, -11, .21, 10), (194, 199, -12, .225, 11)): w.put(g.box(x0, y0, 0, y1), L, d, g.WARM)
    w.put(g.box(-13, 199, 0, FOOT), .17, 9, g.COOL); w.add(g.box(-13, 199, 0, 201), .035); w.add(g.box(-2, 199, 0, FOOT), .025); weep(w, -7, 78, 54, -.026)
    # 西头
    b = g.box(-960, -64, -896, FOOT); w.put(b, .175, 4, g.WARM); g.grain(w, b, 14, .024); w.slabs(-960, -896, [-64, -30, 4, 38, 72, 106, 140, 172, 199], 36, 15)
    g.pane(w, -950, 18, -922, 58, 64, d=4); g.pane(w, -950, 92, -922, 136, 65, d=4, cross=False); [w.put(g.box(-950 + q, 92, -949 + q, 136), .19, 6) for q in (7, 14, 21)]
    w.put(g.box(-960, 66, -893, 74), .2, 8); w.put(g.box(-960, 196, -894, 199), .22, 8, g.COOL); m = g.box(-960, 199, -894, FOOT); w.put(m, .155, 7, g.COOL); w.slabs(-960, -894, [199, FOOT], 46, 12)
    w.put(g.box(-911, -64, -906, 206), .14, 10, g.COOL); w.add(g.box(-910, -64, -909, 206), .035); w.add(g.box(-907, -64, -906, 206), -.03); [w.put(g.box(-913, y, -904, y + 4), .19, 11) for y in (20, 84, 148)]; w.put(g.box(-911, 206, -902, 211), .14, 10)

UP = np.array([0, .03, .085, .15, .2, .165, .08])                # 柱脚地灯打在柱身上：七条竖面各亮多少
def uplit(w, m, t, y0=40, y1=165, k=1.):
    """柱脚的地灯往上照：脚下最亮，到柱头还剩一半，分六档"""
    v = np.clip((g.Y - y0) / (y1 - y0), 0, 1); v = np.floor((.42 + .58 * v ** 1.3) * 12 + .5) / 12; b = np.select([t < -.8, t < -.52, t < -.15, t < .22, t < .56, t < .82], list(UP[:6]), UP[6]); w.glow = np.where(m, b * v * k, w.glow)
def drum(w, x, y0, y1, r0, r1, L=.212, d=9, seed=0):
    """一根石柱：按圆面分成竖的几条，湿的那条最亮，偏朝近的灯；石鼓一节一节，接口错着磨损"""
    lamp = min(LAMPS, key=lambda q: abs(q - x)); s = 1 if lamp > x else -1; r = np.random.default_rng(seed + abs(int(x))); half = r1 + (r0 - r1) * np.clip((g.Y - y0) / (y1 - y0), 0, 1) ** 1.6; half = np.round(half); t = (g.X + .5 - x) / half * s; m = (np.abs(t) <= 1) & (g.Y >= y0) & (g.Y < y1)
    w.put(m, L, d); w.L = np.where(m, L + np.select([t < -.8, t < -.52, t < -.15, t < .22, t < .56, t < .82], [-.085, -.058, -.03, 0, .03, .044], .006), w.L)
    n = np.asarray(smooth_noise(H, W, 3, 40, seed + int(-x))); n = n / np.abs(n).max(); w.add(m & (n > .3), -.018); w.add(m & (n < -.42), .014)
    uplit(w, m, t)
    y = y0 + int(r.integers(12, 22))
    while y < y1 - 6:
        bow = np.round(1.6 * (1 - np.clip(np.abs(t), 0, 1) ** 2)); w.add(m & (g.Y == y + bow) , -.04); w.add(m & (g.Y == y + bow + 1) & (t > -.4), .016); c = x + r.integers(-10, 10); w.add(m & (np.hypot((g.X - c) / 3.4, (g.Y - y - 1) / 2.4) < 1), -.045); y += int(r.integers(23, 31))
def ring(w, x, y0, y1, half, L, d, sag=0):
    """柱头、柱础的一圈。上沿吃光，两头转过去暗下来"""
    m = g.box(x - half, y0, x + half, y1); t = np.abs(g.X + .5 - x) / half; w.put(m, L, d); w.add(m & (t > .62), -.02); w.add(m & (t > .84), -.032); uplit(w, m, (g.X + .5 - x) / half * (1 if min(LAMPS, key=lambda q: abs(q - x)) > x else -1), k=.8)

def column(w, x):
    drum(w, x, 46, 160, 16, 14, seed=5); ring(w, x, 40, 46, 15, .205, 10)
    for i, h in enumerate((16, 18, 20)): ring(w, x, 40 - 2 * i - 2, 40 - 2 * i, h, .2 + i * .008, 11 + i)
    w.put(g.box(x - 22, 28, x + 22, 34), .225, 15); ring(w, x, 156, 161, 18, .222, 11); ring(w, x, 161, 165, 20, .2, 12); w.put(g.box(x - 21, 165, x + 21, DECK), .218, 13)

def mass(w):
    """法院的身子。比街上哪栋楼都旧，石头都大一号"""
    b = g.box(-830, -64, -150, FOOT); w.put(b, .186, 0, g.COOL); g.grain(w, b, 71, .03); ys = [-64, -40, -16, 8, 32, 58, 84, 110, 136, 168, 194, FOOT]
    ashlar(w, -830, -150, ys, 56, 72)
    for x0, x1, s in ((-236, -150, 1), (-830, -744, 2)):                                                  # 两头的墩楼，往前凸
        m = g.box(x0, -64, x1, 170); w.put(m, .2, 6); g.grain(w, m, 73 + s, .024); ashlar(w, x0, x1, ys[:-3] + [170], 43, 74 + s, .015, .045)
        k = g.box(x0 - 4, 170, x1 + 4, FOOT); w.put(k, .19, 10); ashlar(w, x0 - 4, x1 + 4, [174, 196, FOOT], 47, 80 + s, .014, .04); w.put(g.box(x0 - 6, 166, x1 + 6, 171), .235, 13); w.put(g.box(x0 - 5, 171, x1 + 5, 174), .19, 11)
    for x0, x1 in ((-340, -236), (-744, -640)):                                                           # 夹在中间的墙，一座一龛
        c = (x0 + x1) // 2 - (10 if x0 > C else -10); m = g.box(x0, 170, x1, FOOT); w.put(m, .185, 5); ashlar(w, x0, x1, [174, 196, FOOT], 50, 90, .014, .04); w.put(g.box(x0, 166, x1, 171), .228, 8); w.put(g.box(x0, 171, x1, 174), .185, 6)
    for c in (AT["东座"], AT["西座"]):
        q = (g.box(c - 31, 46, c + 31, 166)) | ((np.hypot(g.X + .5 - c, (g.Y - 46) * 1.15) < 31) & (g.Y < 46)); e = (g.box(c - 36, 46, c + 36, 166)) | ((np.hypot(g.X + .5 - c, (g.Y - 46) * 1.12) < 36) & (g.Y < 46)); w.put(e, .215, 4); w.add(e & (np.abs(np.arctan2(g.Y - 46, g.X + .5 - c) * 5 / np.pi % 1) < .06) & (g.Y < 46), -.03); [w.add(e & row(y), -.03) for y in (70, 96, 121, 145)]
        t = (g.X + .5 - c) / 31; w.put(q, .15, -5, g.COOL, .9); w.L = np.where(q, .15 + np.select([t < -.7, t < -.3, t < .3, t < .7], [-.03, -.012, .006, .02], .032), w.L)

def windows(w):
    """墩楼上又高又窄的窗，铁栅，窗台底下淌水"""
    for x in (-193, -787):
        y1 = 128 if x > C else 112; g.pane(w, x - 11, 34, x + 11, y1, 700 - x, cross=False, L=.095, d=6); w.put(g.box(x - 17, 28, x + 17, 34), .228, 12); w.put(g.box(x - 15, 26, x + 15, 28), .2, 10)
        for q in (-6, 0, 6): w.put(g.box(x + q, 34, x + q + 1, y1), .185, 8)
        for y in (58, 84, 108): 
            if y < y1 - 4: w.put(g.box(x - 11, y, x + 11, y + 2), .18, 8)
        g.pane(w, x - 11, -52, x + 11, 14, 720 - x, cross=False, L=.09, d=6)
    for x, y, n in ((-228, 28, 90), (-161, -10, 120), (-176, 131, 34), (-215, 174, 38), (-752, 28, 76), (-822, 10, 130), (-344, 60, 80), (-250, 34, 100), (-262, 174, 40), (-730, 34, 110), (-648, 60, 70)): weep(w, x, y, n)

def portico(w):
    """门廊：六根柱子扛着一整条石梁。里头往后退，暗；只有门缝是亮的"""
    x0, x1 = -642, -338; m = g.box(x0, 28, x1, DECK); w.put(m, .128, -9, g.COOL, .8); g.grain(w, m, 41, .016); ashlar(w, x0, x1, [28, 54, 80, 106, 132, 150, DECK], 50, 42, .008, .02); w.add(m & (g.Y < 60), -.03); w.add(m & (g.Y < 46), -.02)
    for i, c in enumerate((-607, -557, -423, -373)):                                                     # 柱子之间本来都是门，现在只开当中一扇
        a, b = c - 13, c + 13; w.put(g.box(a - 5, 76, b + 5, DECK), .15, -7); w.put(g.box(a - 7, 72, b + 7, 77), .172, -5); w.put(g.box(a, 82, b, DECK), .112, -11)
        for y in (88, 116, 144): w.put(g.box(a + 3, y, c - 2, y + 20), .098, -12); w.put(g.box(c + 2, y, b - 3, y + 20), .098, -12)
        w.put(g.box(c, 82, c + 1, DECK), .075, -11)
        if i != 1:                                                                                       # 横着钉死的木板，两头有钉子，一块塌了一头
            for y, s in (((104, 0), (134, 3)) if i % 2 else ((98, -3), (128, 0))): k = (g.X >= a - 3) & (g.X < b + 3) & (g.Y >= y + np.round((g.X - a) * s / 28)) & (g.Y < y + 6 + np.round((g.X - a) * s / 28)); w.put(k, .165, -5, g.WARM); w.add(k & (g.Y == y + np.round((g.X - a) * s / 28)), .03); [w.put(g.box(q, y + 2 + z, q + 2, y + 4 + z), .1, -4) for q, z in ((a - 1, 0), (b, round(s)))]
    a, b, y0 = C - 24, C + 24, 62; w.put(g.box(a - 9, y0 - 6, b + 9, DECK), .185, -5); w.put(g.box(a - 13, y0 - 11, b + 13, y0 - 5), .205, -2); w.put(g.box(a - 5, y0 - 2, b + 5, DECK), .155, -7)      # 门：两扇铜门，左边那扇开了一条
    for y in (90, 118, 146): w.add(g.box(a - 9, y, a - 5, y + 1) | g.box(b + 5, y, b + 9, y + 1), -.03)
    w.put(g.box(a, y0, b, DECK), .1, -12); k = OPT["door"]; p0, p1 = C - (13, 15, 18, 20, 21)[k], C + (-1, 5, 12, 17, 20)[k]; lf = g.box(a, y0, p0, DECK); gap = g.box(p0, y0, p1, DECK); rt = g.box(p1, y0, b, DECK)
    for m, L in ((lf, .098), (rt, .125)):
        w.put(m, L, -10, g.GREEN); xs = np.nonzero(m.any(0))[0] - OX; p, q = xs[0], xs[-1] + 1
        for y, h in ((66, 26), (96, 40), (140, 24)) if q - p > 8 else (): k = g.box(p + 3, y, q - 3, y + h); w.put(k, L - .022, -11, g.GREEN); w.add(k & row(y + h - 1), .03); w.add(k & (g.X == q - 4), .015)
    w.put(gap, .3, -12, None, 0); w.keep |= gap; t = np.clip((g.Y - y0) / (DECK - y0), 0, 1); k = OPT["door"]; w.L = np.where(gap, (np.where(g.X < C - 9, .36, .3) if not k else .33 - np.floor(np.abs(g.X + .5 - (p0 + p1) / 2) / (p1 - p0) * 6) * .035) + .22 * t ** 1.4, w.L)
    if not k: w.add(gap & (g.X >= C - 4), -.07)
    w.put(g.box(p1 + (3 if k < 4 else 1), 112, p1 + (5 if k < 4 else 2), 124), .3, -8, g.WARM); e = g.box(p0 - 1, y0, p0, DECK); w.L[e] = .34; w.keep |= e
    return gap | e

def beam(w):
    """石梁一直压过整个门脸，上头的进雾里"""
    w.air[g.box(-834, -8, -146, 29)] = 1                                                                 # 高窗里雾淡，石梁压在窗上，雾要还原，不然梁上印出一块窗子大小的浅方块
    m = g.box(-830, 2, -150, 28); w.put(g.box(-834, -8, -146, -2), .22, 15); w.put(g.box(-832, -2, -148, 3), .185, 12)
    for a, b, d in ((-830, -744, 9), (-744, -660, 5), (-320, -236, 5), (-236, -150, 9)): w.put(g.box(a, 3, b, 26), .2, d); ashlar(w, a, b, [3, 26], 60, 50 + a % 7, .012, .036); w.put(g.box(a, 26, b, 29), .215, d + 2)
    a, b = -662, -318; w.put(g.box(a, -6, b, 28), .232, 18, g.COOL, .6); g.grain(w, g.box(a, -6, b, 28), 52, .022)
    for x, s in ((-598, 0), (-541, 3), (-439, -2), (-381, 1)): [w.add(g.box(x + (y + 6) * s // 34, y, x + (y + 6) * s // 34 + 1, y + 1), -.05) for y in range(-6, 28)]
    w.add(g.box(a, 24, b, 28), -.03); w.add(g.box(a, 23, b, 24), .02); w.put(g.box(a - 6, -14, b + 6, -6), .235, 24); w.put(g.box(a - 10, -20, b + 10, -14), .22, 28); m = g.box(a, -64, b, -20); w.put(m, .19, 10); ashlar(w, a, b, [-64, -42, -20], 58, 57)
    v = np.clip((g.Y + 6) / 34, 0, 1); w.glow += np.where(g.box(a, -6, b, 28), np.floor((.035 + .06 * v) * np.clip(1.2 - np.abs(g.X - C) / 200, .2, 1) * 90 + .5) / 90, 0)                                         # 地灯照到石梁底下
    for x, n in ((-655, 22), (-575, 16), (-505, 26), (-402, 20), (-329, 26)): weep(w, x, -5, n, -.034)
    crack = [(-452, -6), (-449, 0), (-452, 6), (-446, 13), (-447, 20), (-443, 28)]                         # 梁当中压出来的一道裂
    for (x, y), (p, q) in zip(crack, crack[1:]):
        for k in range(y, q): x_ = round(x + (p - x) * (k - y) / (q - y)); w.add(g.box(x_, k, x_ + 1, k + 1), -.075); w.add(g.box(x_ + 1, k, x_ + 2, k + 1), .02)

def jut(w):
    """两头的墩楼往前凸出来的那道边。原来只比后面的墙亮一点点，看着是一整面墙中间一条竖缝；现在棱上接光，后面的墙上落一道影子，两级收掉"""
    for y0, y1, o in ((-64, -8, 0), (3, 26, 0), (29, 166, 0), (174, FOOT, 4)):
        for e, s in ((-744 + o, 1), (-236 - o, -1)):                                                      # 棱在哪一格，影子往哪边落
            b = lambda p, q: g.box(min(e + s * p, e + s * q), y0, max(e + s * p, e + s * q), y1); w.add(b(-2, 0), .034); w.add(b(0, 1), -.075); w.add(b(1, 5), -.05); w.add(b(5, 8) & (nz(5, 11, 95) > -.25), -.024)

def stairs(w):
    """八级。每一级只有三样：湿的踏口、踏口底下的影、踢面。当中让人踩凹了一点，一级一级接到人行道"""
    x0, x1 = STAIR; r = np.random.default_rng(9)
    for i, y in enumerate(TREADS[::-1]):
        y1 = y + 6; m = g.box(x0, y, x1, y1 if i < 7 else FOOT); dip = np.round(1.3 * np.exp(-((g.X - C + 8 * np.sin(i)) / (36 + 6 * i)) ** 2)) if 0 < i else np.zeros_like(g.X); L = .205 - .003 * i
        w.put(m, L, 2 + i * .6, g.COOL, .34); x = x0 - int(r.integers(0, 40))
        while x < x1: n = int(r.integers(46, 78)); k = m & (g.X >= x) & (g.X < x + n); w.add(k, r.normal(0, .012)); w.add(k & (g.X == x) & (g.Y > y + 1), -.034); x += n
        w.glow += np.where(m, .045 * (1 - i / 9) + np.where(g.Y == y + dip, .05, 0), 0) * np.clip(1.25 - np.abs(g.X - C) / 210, .35, 1); edge = m & (g.Y == y + dip); wet = g.wave(W, 13, 600 + i)[None]; w.add(edge, .075 + .055 * wet); w.add(m & (g.Y < y + dip), -.0 if i else 0); w.add(m & (g.Y == y + dip + 1), -.02); w.add(m & (g.Y == y + dip + 2), -.028)
        for _ in range(3): c = r.uniform(x0 + 10, x1 - 10); w.add(m & (np.hypot((g.X - c) / r.uniform(2, 4), (g.Y - y) / 2.2) < 1), -.05)                      # 磕掉的口
    for x, n in ((-628, 40), (-566, 22), (-452, 44), (-396, 30), (-347, 36)): weep(w, x, 175, n, -.02, 2)

def plinth(w, c, seed):
    """石座：两座一样高、一样旧。东边那座空着，积一点雨水；西边那座站着排号机"""
    a, b = c - 27, c + 27; w.put(g.box(a, 156, b, FOOT), .205, 19); g.grain(w, g.box(a, 156, b, FOOT), seed, .02); ashlar(w, a, b, [156, 180, 202, FOOT], 30, seed, .014, .04); w.put(g.box(a - 4, 150, b + 4, 156), .24, 24); w.put(g.box(a - 2, 156, b + 2, 159), .19, 21); w.put(g.box(a - 4, 208, b + 4, FOOT), .19, 22); w.add(g.box(a - 4, 208, b + 4, 209), .03)
    k = g.box(c - 15, 168, c + 15, 190); w.put(k, .17, 17); w.add(k & row(189), .035)
    for x, n in ((a + 5, 40), (b - 8, 26), (c + 2, 16)): weep(w, x, 159, n)

def pool(w, c):
    """东座空着：像早拆走了，座面当中磨出一点凹，积着雨水。水面平，两头收薄，满出来的从左边那个缺口往下淌"""
    a, b = c - 27, c + 27; x = g.X; dip = np.round(1.6 * np.clip(1 - np.abs((x - c + 2) / 25.) ** 3, 0, 1)); m = (x >= a) & (x < b) & (g.Y >= 150) & (g.Y < 150 + dip); w.put(m, .3, 25, g.COOL, .3); w.keep |= m
    n = g.wave(W, 11, 640)[None]; w.add(m & row(150), .05 + .07 * np.clip(n, 0, 1)); w.add(m & row(151), -.07); w.add((x >= a) & (x < b) & (g.Y == 150 + dip) & (dip > 0), -.035)
    k = g.box(c - 24, 150, c - 20, 153); w.put(k, .2, 24); w.L[k & row(150)] = .33; w.keep |= k
    for q, n_, v in ((c - 23, 46, .05), (c - 22, 30, .035)): w.streak(q, 153, n_, v, 1)
SIGN = (-222, 168)                                              # 路牌：正中 x、牌子上沿
def sign(w):
    """台阶口的矮路牌：两根铁柱、一块墨绿搪瓷牌，顶上一道灯罩把字照亮"""
    x, y = SIGN; G = g.GREEN
    for q in (-40, 37): w.put(g.box(x + q, y + 4, x + q + 4, FOOT + 3), .15, 40, G); w.add(g.box(x + q + 3, y + 4, x + q + 4, FOOT + 3), .06); w.put(g.box(x + q - 2, FOOT, x + q + 6, FOOT + 3), .17, 41, G)
    m = g.box(x - 46, y, x + 46, y + 42); w.put(m, .175, 44, G, .15); w.keep |= m; v = np.clip((g.Y - y - 3) / 38, 0, 1); w.L = np.where(m, .2 - .055 * v + .02 * ((g.X - x) * .5 + (g.Y - y) < 4), w.L); w.L[g.box(x - 46, y + 41, x + 46, y + 42) | g.box(x - 46, y, x - 45, y + 42)] = .12; w.L[g.box(x + 45, y, x + 46, y + 42)] = .27
    k = g.box(x - 48, y - 4, x + 48, y); w.put(k, .22, 48, G, .15); w.keep |= k; w.L[k & row(y - 4)] = .3; w.L[g.box(x - 44, y, x + 44, y + 1)] = .46; w.ab[g.box(x - 44, y, x + 44, y + 1)] = g.COOL
def flood(w):
    """像自己的灯：从旧楼转角伸出一根铁臂，挂一只方灯，口朝左下"""
    G, A = g.GREEN, .12; w.put(g.box(-60, 36, -57, 58), .24, 40, G, A); w.put(g.box(-70, 41, -58, 44), .27, 41, G, A); w.put(g.box(-70, 43, -58, 44), .16, 41, G, A); w.put(g.box(-70, 44, -67, 47), .2, 41, G, A); hot = np.zeros((H, W), bool)
    for i in range(11): x = -77 + i // 2; w.put(g.box(x + 2, 45 + i, x + 14 - abs(i - 4) // 3, 46 + i), [.33, .28, .26, .25, .24, .22, .2, .19, .17, .15, .13][i], 42, G, A); k = g.box(x, 45 + i, x + 2, 46 + i); w.put(k, .66, 43, g.COOL, 0); hot |= k
    w.keep |= hot | (g.box(-78, 36, -57, 58) & (w.d >= 40))
def company(w):
    """后来装上去的东西，都是公司的：量产的墨绿铁皮、铜件、管线。管线一路走到墙根，没有一样是浮着的"""
    G, B = g.GREEN, g.city._ab(.034, 80); lit = lambda k, L, t=B: (w.L.__setitem__(k, L), w.ab.__setitem__(k, t), w.keep.__setitem__(k, True), w.air.__setitem__(k, .1))
    # 西座上的排号机，站在原来放像的地方
    c = AT["西座"]; w.put(g.box(c - 15, 140, c + 15, 150), .15, 34, G); w.put(g.box(c - 18, 146, c + 18, 150), .2, 36); w.put(g.box(c - 12, 86, c + 12, 141), .165, 34, G); w.add(g.box(c - 12, 86, c - 9, 141), -.03); w.add(g.box(c + 8, 86, c + 12, 141), .03); w.put(g.box(c - 15, 78, c + 15, 88), .185, 38, G); w.put(g.box(c - 11, 72, c + 11, 78), .175, 36, G); w.put(g.box(c - 13, 88, c + 13, 90), .11, 35)
    k = g.box(c - 9, 92, c + 9, 106); w.put(k, .09, 32); w.keep |= k; lit(k & row(92), .16, G); w.put(g.box(c - 6, 111, c + 6, 114), .07, 31); lit(g.box(c - 6, 110, c + 6, 111), .34); k = g.box(c - 4, 113, c + 4, 128); w.put(k, .4, 36, g.WARM, .3); w.keep |= k; w.add(k & row(127), -.06); [w.add(g.box(c - 2, y, c + 3 - i, y + 1), -.16) for i, y in enumerate((117, 120, 123))]                 # 吐了一半的号
    w.put(g.box(c - 21, 96, c - 12, 100), .16, 34, G); w.put(g.box(c - 23, 98, c - 19, 120), .165, 35, G); lit(g.box(c - 24, 119, c - 18, 123), .3); w.put(g.box(c + 12, 96, c + 21, 100), .17, 34, G); w.put(g.box(c + 19, 98, c + 23, 114), .18, 35, G); lit(g.box(c + 17, 114, c + 25, 116), .32); w.put(g.box(c + 19, 116, c + 23, 119), .16, 35, G)       # 一边是摇把，一边是投币斗
    for x in (c - 13, c + 11): lit(g.box(x, 143, x + 2, 145), .3)
    # 柱子上的投币盒：钢箍勒着石头，盒子上一条缝
    x = COLS[3]
    for y in (116, 137): w.put(g.box(x - 15, y, x + 15, y + 3), .17, 10, G); w.add(g.box(x - 15, y, x + 15, y + 1), .06); w.add(g.box(x + 9, y, x + 15, y + 3), -.03); w.add(g.box(x - 15, y, x - 13, y + 3) | g.box(x + 13, y, x + 15, y + 3), -.05)
    w.put(g.box(x - 9, 112, x + 9, 143), .16, 26, G); w.put(g.box(x - 11, 109, x + 11, 114), .19, 29, G); w.add(g.box(x - 9, 114, x - 7, 143), -.03); w.add(g.box(x + 6, 114, x + 9, 143), .025); lit(g.box(x - 4, 118, x + 5, 125), .3); w.L[g.box(x, 119, x + 1, 124)] = .06; lit(g.box(x - 3, 130, x + 4, 132), .24); w.put(g.box(x - 4, 132, x + 5, 139), .08, 24)
    # 闸机：门前一道，只有当中能过
    for s in (-1, 1):
        x = C + s * 31; w.put(g.box(x - 7, 144, x + 7, DECK), .155, 24, G); w.put(g.box(x - 9, 140, x + 9, 145), .21, 28, G); w.put(g.box(x - 9, 167, x + 9, DECK), .12, 26); w.add(g.box(x + 3, 145, x + 7, 167), .025); w.add(g.box(x - 7, 145, x - 5, 167), -.03); lit(g.box(x - 3, 149, x + 3, 152), .4 if s > 0 else .2, g.city._ab(.09, 32) if s > 0 else B); w.put(g.box(x - 3, 155, x + 3, 156), .07, 22)
        if OPT["arms"] == "无": continue
        if OPT["arms"] == "放":                                                                           # 杆子垂下来，贴着闸机
            a = x + 7 if s < 0 else x - 10; w.put(g.box(a, 152, a + 3, 166), .24, 25); w.add(g.box(a + 2, 152, a + 3, 166), -.08); w.put(g.box(a - 1, 163, a + 4, 168), .2, 26); continue
        a, b = (x + 7, C - 2) if s < 0 else (C + 2, x - 7); w.put(g.box(a, 152, b, 155), .24, 25); w.add(g.box(a, 154, b, 155), -.08); w.put(g.box(a if s < 0 else b - 3, 150, a + 3 if s < 0 else b, 158), .2, 26)
    # 叫号牌：两根链子从石梁底下吊着
    for x in (C - 19, C + 18): w.put(g.box(x, 28, x + 1, 38), .2, 22)
    w.put(g.box(C - 25, 38, C + 25, 56), .12, 26, G); w.put(g.box(C - 25, 38, C + 25, 40), .19, 27, G); w.put(g.box(C - 25, 54, C + 25, 56), .1, 26, G); [lit(g.box(C - 21 + 11 * i, 41, C - 12 + 11 * i, 53), .09, G) for i in range(4)]
    # 管线：排号机 → 石座背后 → 平台沿 → 闸机 → 投币盒
    w.put(g.box(COLS[3] + 4, 143, COLS[3] + 6, 164), .12, 22); w.put(g.box(C + 40, 163, COLS[3] + 6, 165), .12, 22); w.put(g.box(C + 38, 163, C + 40, 168), .12, 22)
    # 柱脚的地灯：一根柱子一盏，矮铁盒子，口朝上。当中两盏往外让 6 格，躲开闸机和管线
    for x in (q + (6 if q == COLS[3] else -6 if q == COLS[2] else 0) for q in COLS): w.put(g.box(x - 7, 166, x + 7, DECK), .13, 30, G); w.put(g.box(x - 8, 164, x + 8, 166), .2, 31, G); lit(g.box(x - 6, 164, x + 6, 165), .62, g.COOL); w.glow[g.box(x - 8, 164, x + 8, DECK)] = 0
    # 侧门：一共就这一处是新的、干净的，平地进，不用排队
    x = AT["侧门"]; w.put(g.box(x - 25, 128, x + 25, FOOT), .19, 15); w.put(g.box(x - 19, 136, x + 19, FOOT), .15, 12, G); hole = g.box(x - 16, 139, x + 16, FOOT); w.put(hole, .09, 6, g.COOL, .2); w.keep |= hole
    t = np.clip((g.Y - 139) / 79, 0, 1); w.L = np.where(hole, .13 + .1 * t + .05 * (np.abs(g.X - x + 4) < 8), w.L); w.put(g.box(x + 4, 139, x + 16, FOOT), .15, 9, G); k = g.box(x + 6, 145, x + 14, 188); w.put(k, .2, 8, g.COOL, .2); w.keep |= k; w.add(k & (g.X - x + (g.Y - 145) * .3 < 14), .04); lit(g.box(x + 5, 184, x + 6, 194), .34)
    w.put(g.box(x - 31, 118, x + 31, 122), .24, 36, G); w.put(g.box(x - 31, 122, x + 31, 127), .15, 34, G); w.put(g.box(x - 27, 127, x + 27, 128), .09, 30); [w.put(g.box(x + q, 100, x + q + 1, 118), .2, 20) for q in (-26, 25)]; [w.put(g.box(x + q - 1, 98, x + q + 2, 101), .2, 12) for q in (-26, 25)]
    k = g.box(x - 9, 127, x + 9, 129); lit(k, .56, g.COOL); q = np.hypot((g.X - x) / (16 + np.clip(g.Y - 128, 0, 90) * .22), (g.Y - 128) / 84); w.glow += np.where((g.Y >= 129) & (q < 1), .1 * (1 - q), 0)
    w.put(g.box(x - 25, 214, x + 25, FOOT), .2, 16); w.add(g.box(x - 25, 214, x + 25, 215), .06)
    w.put(g.box(x + 27, 194, x + 41, FOOT), .15, 16, G); w.put(g.box(x + 25, 192, x + 43, 195), .2, 18, G); [w.put(g.box(x + q, y, x + q + 2, 193), .11, 15) for q, y in ((29, 180), (33, 184), (38, 178))]; [w.put(g.box(x + q - 1, y - 2, x + q + 4, y), .16, 16) for q, y in ((29, 180), (38, 178))]      # 门边一筒伞，伞把顶在石檐下面，不碰檐

def deck(w):
    """门前平台的边沿：柱础的影子落在上面只压一点点，这一条从头到尾连着，不断成一块一块"""
    m = g.box(STAIR[0], DECK, STAIR[1], DECK + 6) & ~w.keep; free = np.ones(W, bool)
    for x in COLS: free &= np.abs(g.X[0] + .5 - x) > 23
    for y in range(DECK, DECK + 6): r = m & row(y); w.L[r] = np.maximum(w.L[r], np.median(w.L[r & free[None]]) - .022)

def chains(w):
    """门廊两边拿链子拦上：一头挂在柱子的铁环上，一头挂在闸机顶上。链子细，等影子投完再画，不在门上压出一大片黑"""
    for x in (COLS[1], COLS[4]):
        s = 1 if x < C else -1; p, q = x + s * 14, C - s * 39; w.put(g.box(min(p, p - s * 3), 143, max(p, p - s * 3) + 1, 149), .2, 22); n = abs(q - p); last = None
        for i in range(n + 1):
            t = i / n; Y = round(145 + 4 * t * (1 - t) * 11 - 3 * t); a, b = (Y, Y) if last is None else (min(Y, last), max(Y, last)); last = Y
            w.put(g.box(p + s * i, a, p + s * i + 1, b + 2), .215 if i % 7 else .18, 22)

def spill(w):
    """门缝漏出来的光：平台上最亮，顺着台阶一级一级变窄、变暗。颜色是里头的，不是街上的"""
    d = np.zeros((H, W)); t = np.zeros((H, W), bool)
    for i, y in enumerate(TREADS[::-1]):
        a, b = C - 14 - i * 3 - 3, C + 2 - i * 1
        if OPT["door"]: a, b = C - 21 - i * 4, C + 22 + i * 4
        m = g.box(a, y, b, y + 6 if i < 7 else FOOT); d += np.where(m & (g.Y == y), .15 - .017 * i, np.where(m & (g.Y > y + 1), .05 - .006 * i, 0)); t |= m
    k = g.box(C - 24, 62, C - 13, DECK); d += np.where(k & (g.X > C - 17), .03, 0); w.glow += d; w.ab = np.where((t & (d > 0))[..., None], g.city._ab(.022, 118), w.ab)

def paint(**o):
    """o：见 OPT"""
    old = dict(OPT); OPT.update(o)
    try: return _paint()
    finally: OPT.update(old)
def _paint():
    """返回整张 RGBA。公正雕像另成一层，在 statue.py"""
    with world():
        w = g.Wall(); mass(w); windows(w); portico(w); beam(w); jut(w); stairs(w)
        for x in COLS if OPT["columns"] else (): column(w, x)
        plinth(w, AT["东座"], 31); plinth(w, AT["西座"], 34); pool(w, AT["东座"]); company(w); sign(w); ends(w); flood(w); w.shade(w.on); deck(w); chains(w)
        lightab = g.city._ab(.026, 112); gap = g.box(C - (14, 16, 19, 21, 22)[OPT["door"]], 62, C + (-1, 5, 12, 17, 20)[OPT["door"]], DECK); w.ab[gap] = lightab; spill(w)
        a = np.zeros((H, W, 4), np.uint8); a[..., :3] = w.rgb(); a[..., 3] = w.on * 255
        for q in ((-246, 222, 26, 4.2, 5), (-100, 223, 30, 4.4, 9), (-760, 223, 22, 3.6, 14), (-868, 222, 20, 4, 19)): g.puddle(a, w, *q)
        for lx in (120 - 240 * i for i in range(2, 5)):                                                   # 作者的路灯，原像素，站在墙前面
            for x0, y0, x1, y1 in ((lx, 112, lx + 15, 118), (lx, 112, lx + 2, 217), (lx - 1, 217, lx + 3, 221)):
                q = g.MAIN[y0:y1, [x % 960 for x in range(x0, x1)]]; k = q[..., 3] > 0; a[y0 + OY:y1 + OY, x0 + OX:x1 + OX][k] = q[k]
        a[:, OX:] = 0; return a
