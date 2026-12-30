"""法务部雨街的三段近墙：东口、西口的地铁口，街中段的见习律师事务所。
墙站在人群和路灯后面，墙脚压着人行道里沿 218；雾和夜色用作者 tools/city_art.py 里的同一张表（只读引用）。
先摆高低（d，越大越靠外），再由高低算出檐下的影子、湿的上沿、朝灯的边，不描轮廓。
  python -B planets/tools/oscar_law_gate.py          # 出图 planets/art/oscar/law/
  python -B planets/tools/oscar_law_gate.py sheet    # 再拼 docs/奥斯卡法务部/
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(Path(__file__).resolve().parent)]
import city_art as city  # noqa: E402
from oscarkit.light import smooth_noise  # noqa: E402
from oscarkit.palette import oklab_to_srgb  # noqa: E402

LAW = ROOT / "planets/art/oscar/law"
W, H, TOP, FOOT = 1440, 229, 36, 218          # 整条街一起画；存图时从 y=36 切起，FOOT 是墙脚
WEST, EAST = 92, 1370                         # 两个口子的中线
LAMPS = [130.5 + 240 * i for i in range(6)]
MAIN = np.array(Image.open(ROOT / "art/city/main.png").convert("RGBA"))
X, Y = np.meshgrid(np.arange(W), np.arange(H))
STEP = .018


def box(x0, y0, x1, y1): return (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)


def wave(n, size, seed):
    """一条慢慢起伏的线，0 到 1。磨损、湿边的断口都用它，断得长短不一。"""
    r = np.random.default_rng(seed); k = max(2, int(n / size) + 2)
    return np.interp(np.arange(n), np.linspace(0, n, k), r.random(k))


class Wall:
    def __init__(s):
        s.on = np.zeros((H, W), bool); s.L = np.zeros((H, W)); s.d = np.zeros((H, W)); s.ab = np.zeros((H, W, 2))
        s.air = np.ones((H, W)); s.glow = np.zeros((H, W)); s.warm = np.zeros((H, W)); s.keep = np.zeros((H, W), bool)

    def put(s, m, L=None, d=None, tint=None, air=None):
        s.on |= m
        if L is not None: s.L[m] = L[m] if isinstance(L, np.ndarray) else L
        if d is not None: s.d[m] = d
        if tint is not None: s.ab[m] = tint
        if air is not None: s.air[m] = air

    def add(s, m, v): s.L = np.where(m & s.on, s.L + v, s.L)

    def slabs(s, x0, x1, ys, wide, seed, amt=.011):
        """石板或者大板：每块差一点，斜着一道浅面。缝只暗一档，而且断断续续。"""
        r = np.random.default_rng(seed)
        for j, (a, b) in enumerate(zip(ys, ys[1:])):
            x = x0 - int(r.integers(0, wide // 2 + 1)) if j % 2 else x0
            while x < x1:
                w = int(wide * r.uniform(.8, 1.25)); m = box(max(x, x0), a, min(x + w, x1), b); s.add(m, r.normal(0, amt))
                t = r.uniform(.15, .8) * w; s.add(m & (X - x + (Y - a) * .8 < t), r.choice([-.012, .012]))
                if r.random() < .75: s.add(m & (X == x) & (Y > a + r.integers(0, 6)) & (Y < b - r.integers(0, 4)), -.032)
                if r.random() < .8: c, e = sorted(r.uniform(0, w, 2)); s.add(m & (Y == b - 1) & (X >= x + c * .5) & (X < x + w - (w - e) * .4), -.03)
                x += w

    def streak(s, x, y, n, v=-.03, w=1):
        """水渍：一道连着的，往下收细。"""
        for i in range(int(n)):
            q = 1 - i / n; k = w if q > .45 else 1
            s.add(box(x + (1 if i > n * .6 and w > 1 else 0), y + i, x + k + (1 if i > n * .6 and w > 1 else 0), y + i + 1), v * (.5 + .5 * q))

    def shade(s, m0):
        """高低变成明暗：檐下落影，上沿一道湿光，朝灯那一边亮、背灯那一边暗。"""
        d = np.where(s.on, s.d, -9.); out = np.zeros((H, W))
        for k in range(1, 9):
            up = np.vstack([np.full((k, W), -9.), d[:-k]]); gap = up - d
            out = np.minimum(out, np.where((gap >= k * .8) & (up > -9), -.075 * (1 - (k - 1) / np.maximum(gap, 1) / 1.25), 0))
        br = np.stack([wave(W, 9, 100 + i) for i in range(H)]); up = np.vstack([d[:1], d[:-1]]); lamp = s.lamp()
        rise = np.clip(d - up, 0, 6)
        out += np.where((rise >= 1) & (br > .28), (.02 + .009 * rise) * (.8 + 5 * lamp), 0)
        bv = np.stack([wave(H, 8, 900 + i) for i in range(W)], 1); hx = np.array(LAMPS)[np.abs(X[..., None] - np.array(LAMPS)).argmin(-1)]
        for side in (1, -1):
            n = np.roll(d, side, 1); e = (d - n >= 1.5) & s.on; to = (hx - X) * -side > 0
            out += np.where(e & to & (bv > .3), .012 + lamp * .9, np.where(e, -.022, 0))
            sh = (n - d >= 2) & s.on; out += np.where(sh, -.035, 0); sh2 = (np.roll(d, side * 2, 1) - d >= 3) & s.on & ~sh; out += np.where(sh2, -.018, 0)
        s.L = np.where(m0, s.L + out, s.L)

    def lamp(s):
        """路灯照在墙上的一片：灯头下面最亮，往两边、往下散。"""
        o = np.zeros((H, W))
        for hx in LAMPS:
            q = np.hypot((X - hx) / (30 + np.clip(Y - 118, 0, 110) * .3), np.where(Y < 122, (Y - 122) / 12, (Y - 122) / 105)); o = np.maximum(o, np.clip(1 - q, 0, 1) ** 1.25)
        return o * .1

    def rgb(s):
        """同一层雾：楼腰最浓，往上没进夜里，往墙脚沉下去。最后按档切开。"""
        gl = np.exp(-((Y - 134) / 30) ** 2); hz = city.haze_L(Y.astype(float))
        t = np.clip(.02 + .33 * gl, 0, 1) * s.air; L = s.L * (1 - t) + hz * t
        up = np.clip((96 - Y) / 56, 0, 1) ** 1.2 * .62 * s.air; L = L * (1 - up) + .112 * up
        dn = np.clip((Y - 168) / 46, 0, 1) * .56 * s.air; L = L * (1 - dn) + .085 * dn
        L = L + s.lamp() * np.clip(s.air, .25, 1) + s.glow
        n = np.asarray(smooth_noise(H, W, 17, 5, 77)); q = np.round(L / STEP + np.where(s.keep, 0, n * .85)) * STEP; q = np.clip(q, .05, .8)      # 档边被慢噪声推歪，硬切，不撒点
        k = np.clip((q - .1) / .35, 0, 1)[..., None]; ab = city._ab(.01, city.H_NIGHT) * (1 - k) + city._ab(.017, city.H_FOG) * k + s.ab
        w = np.round(np.clip(s.warm, 0, 1) * 5)[..., None] / 5; ab = ab * (1 - w) + city._ab(.052, 76) * w * np.clip((q[..., None] - .06) / .3, .1, 1)      # 越暗越没颜色，不然黑里会发红
        return oklab_to_srgb(np.dstack([q, ab]).reshape(-1, 3)).reshape(H, W, 3)


COOL, WARM, GREEN, RUST = np.array([-.0005, .0028]), city._ab(.006, 85), city._ab(.009, 170), city._ab(.02, 50)


def grain(w, m, seed, amt=.016):
    n = np.asarray(smooth_noise(H, W, 26, 34, seed)); n = (n - n.min()) / (np.ptp(n) + 1e-6) - .5
    w.add(m, n * 2 * amt)


def pane(w, x0, y0, x1, y1, seed, cross=True, sill=True, L=.10, d=0):
    """一扇暗窗：凹进去，窗棂露一点，玻璃上斜着一小片雾的反光。"""
    r = np.random.default_rng(seed); m = box(x0, y0, x1, y1); w.put(m, L, d - 3, COOL, .75)
    a = x0 + r.uniform(.1, .6) * (x1 - x0); w.add(m & (X - a + (Y - y0) * .6 > 0) & (X - a + (Y - y0) * .6 < r.uniform(5, 11)), .022)
    if cross:
        c = (x0 + x1) // 2; h = y0 + (y1 - y0) // 3; w.put(box(c, y0, c + 2, y1) | box(x0, h, x1, h + 2), .17, d - 2, None, 1)
    w.put(box(x0 - 2, y0, x0, y1) | box(x1, y0, x1 + 2, y1), .19, d + 1)
    if sill: w.put(box(x0 - 4, y1, x1 + 4, y1 + 3), .205, d + 3); [w.streak(int(x), y1 + 3, r.integers(8, 26), -.026, 2) for x in (x0 - 3, x1 + 1) if r.random() < .8]


def lamps_front(a):
    """作者的路灯照原样留在墙前面。"""
    for i in range(6):
        lx = 120 + 240 * i
        for x0, y0, x1, y1 in ((lx, 112, lx + 15, 118), (lx, 112, lx + 2, 217), (lx - 1, 217, lx + 3, 221)):
            if x1 <= W: q = MAIN[y0:y1, [x % 960 for x in range(x0, x1)]]; k = q[..., 3] > 0; a[y0:y1, x0:x1][k] = q[k]


# ---------------------------------------------------------------- 口子

def span(g, far): return (g - 42, g + 46) if far > 0 else (g - 46, g + 42)


def mouth(w, g, far):
    """门洞里面，只有一个看点：往下走的楼梯，和从看不见的底下漫上来的光。
    两级上去是平台（挡雨水），再顺着街往下，侧面看得见四级。光在楼梯尽头，所以立面亮、踏面次之。"""
    a, b = span(g, far); m = box(a, 100, b, FOOT); u = (X - g) * far; w.put(m, .1, 0, COOL, .12); w.keep |= m
    pit, tw, th = 14, 8, 6; q = np.hypot((u - 52) / 1.0, (Y - 214) / 1.15); haze = np.clip(1 - q / 74, 0, 1) ** 1.25 * .37
    roof = np.maximum(119 + (u - pit) * .75, 119); back = m & (Y < 189 + np.maximum(0, u - pit)); open_ = back & (Y >= roof); w.keep &= ~open_
    w.L = np.where(open_, .1 + haze, w.L)
    for i, y in enumerate((133, 151, 169)): w.add(open_ & (np.abs(Y - y - np.maximum(0, u - pit) * .75) < .5) & (wave(W, 14, 40 + i)[None] > .3), -.022)          # 石缝到楼梯那边跟着斜下去
    top = m & (Y < roof); w.L[top] = .07; lip = m & (Y >= roof) & (Y < roof + 2) & (u > pit - 2); w.L[lip] = (.11 + haze * 1.1)[lip]
    # 平台和两级台阶：立面暗，踏口接到街上的灯
    for y0, y1, L in ((189, 199, .145), (199, 209, .112), (209, FOOT, .1)): w.put(m & (Y >= y0) & (Y < y1) & (u < pit), L)
    near = m & (Y >= 189) & (u < pit); w.add(near & (Y < 199), haze * .9); w.add(near & (Y == 189), -.03)
    for i, y in enumerate((198, 208)): w.add(near & (Y == y) & (wave(W, 10, 60 + i)[None] > .15), .075); w.add(near & (Y == y + 1), -.03)
    for i in range(6):
        x0, y = pit + tw * i, 189 + th * i; k = m & (u >= x0) & (Y >= y); w.put(k & (u < x0 + tw), .088 - .003 * i); one = (u < x0 + tw)
        w.L = np.where(k & one & (Y == y), .15 + haze * .9, w.L); w.L = np.where(k & one & (Y == y + 1), .11 + haze * .45, w.L)
        e = m & (u >= x0 + tw - 2) & (u < x0 + tw) & (Y >= y) & (Y < y + th + 1); w.L = np.where(e, .14 + haze * (1.25 - (x0 + tw - 1 - u) * .45), w.L)
    side = np.minimum(X - a, b - 1 - X); w.add(m & (side < 5) & (Y < 189), -.02); w.add(m & (Y < 107), -.018); w.L[m] = np.maximum(w.L[m], .06)


def frame(w, g, far, stone):
    """口子的边：外面一圈石头或者水泥，里面一条深绿釉砖（两个口一样，同一家公司修的），洞口挖空。"""
    a, b = span(g, far); L = .225 if stone else .195
    w.put(box(a - 9, 98 if stone else 100, b + 9, FOOT), L, 5, COOL if stone else WARM); w.put(box(a - 9, 94, b + 9, 100), L + .01, 6)
    w.put(box(a - 4, 96, b + 4, FOOT), .135, 3, GREEN); r = np.random.default_rng(g)
    for y in range(107, FOOT, 9):
        for x in (a - 4, b):
            if r.random() < .7: w.add(box(x, y, x + 4, y + 1), -.03)
            w.add(box(x, y + 1, x + 4, y + 9), r.normal(0, .014))
            if r.random() < .35: w.add(box(x + 1, y + 2, x + 2, y + 6), .05)
    p = box(a, 212, b, FOOT) & ((X - g) * far >= 15); return box(a, 100, b, FOOT) & ~p, p


def board(w, g, chip):
    """搪瓷牌：墨绿底，字由游戏写上去。角上磕掉几块，露锈。头顶一盏小冷灯。"""
    m = box(g - 41, 78, g + 41, 96); w.put(m, .15, 8, GREEN); w.put(m & ((Y == 78) | (Y == 95) | (X == g - 41) | (X == g + 40)), .19)
    w.add(m, np.clip(1 - np.hypot((X - g) / 40, (Y - 76) / 20), 0, 1) * .11)
    for x, y, r in chip: k = m & (np.abs(X - g - x) + np.abs(Y - y) * 1.3 < r); w.put(k, .13, 7, RUST); w.add(k & (Y == y), .02)
    for x in (g - 37, g + 36): w.put(box(x, 86, x + 2, 88), .24)
    for x0, y0, x1, y1, L in ((g - 3, 66, g + 4, 68, .2), (g - 1, 68, g + 2, 73, .15), (g - 6, 73, g + 7, 75, .2), (g - 8, 75, g + 9, 77, .16)): w.put(box(x0, y0, x1, y1), L, 9, COOL, .5)
    k = box(g - 6, 77, g + 7, 78); w.put(k, .5, 9, COOL, 0); w.keep |= k


def ticket(w, x, y):
    """售票机头顶的小搪瓷牌，比人群的帽子高，隔着人也找得到。上面是机器屏上那张线路图。"""
    m = box(x - 14, y, x + 14, y + 17); w.put(m, .15, 6, GREEN); w.add(m & ((Y == y) | (Y == y + 16) | (X == x - 14) | (X == x + 13)), .035); w.put(m & (np.abs(X - x - 13) + np.abs(Y - y - 16) < 4), .12, 5, RUST)
    c = [(x - 1, y + 3), (x - 9, y + 11), (x + 7, y + 11)]; n = [(x - 1, y + 7)]
    for x0, y0, x1, y1 in ((x, y + 3, x + 1, y + 8), (x - 8, y + 12, x + 8, y + 13)): w.L[box(x0, y0, x1, y1)] = .3
    for i in range(7): w.L[box(x - 1 - i, y + 8 + i // 2, x + 1 - i, y + 9 + i // 2)] = .3; w.L[box(x + i, y + 8 + i // 2, x + 2 + i, y + 9 + i // 2)] = .3
    for q in c + n: k = box(q[0], q[1], q[0] + 3, q[1] + 3); w.L[k] = .42
    w.ab[m & (w.L > .28)] = city._ab(.034, 80); w.keep |= m


# ---------------------------------------------------------------- 三段墙

def east(w):
    """法务部的旧办公楼：大石板、方壁柱、窄高的栅栏窗。"""
    b = box(1150, 0, W, FOOT); w.put(b, .19, 2, COOL); grain(w, b, 3); w.slabs(1150, W, [0, 20, 40, 66, 78, 95, 112, 129, 146, 163, 180, 197, 219], 34, 5)
    for i, x in enumerate((1174, 1217, 1260, 1303, 1346, 1389, 1432)): pane(w, x - 14, 14, x + 14, 58, 20 + i, d=2)
    w.put(box(1150, 66, W, 70), .235, 8); w.put(box(1150, 70, W, 73), .19, 6); w.put(box(1150, 73, W, 75), .16, 4)
    for x0, x1 in ((1150, 1162), (1226, 1238), (1304, 1317)):
        m = box(x0, 75, x1, 197); w.put(m, .215, 5); w.slabs(x0, x1, [75, 104, 133, 162, 197], 30, x0); w.put(box(x0 - 2, 75, x1 + 2, 80), .23, 6); w.add(box(x0 + 3, 84, x0 + 4, 190), -.022)
    w.put(box(1150, 196, W, 199), .24, 7); m = box(1150, 199, W, FOOT); w.put(m, .165, 6); w.slabs(1150, W, [199, FOOT], 40, 8)
    # 售票机的墙龛，上面一块通风铁栅
    m = box(1167, 134, 1221, FOOT); w.put(box(1163, 130, 1225, FOOT), .205, 5); w.put(m, .115, -3, COOL, .7); w.add(m & (Y > 160), -.015)
    ticket(w, 1194, 106)
    # 出票机背后一块浅龛；两扇窄高的栅栏窗
    w.put(box(1253, 148, 1301, FOOT), .20, 5); w.put(box(1256, 151, 1298, FOOT), .125, -1, COOL, .75)
    for x in (1243, 1274):
        pane(w, x, 90, x + 23, 130, x, cross=False, d=2)
        for q in (5, 11, 17): w.put(box(x + q, 90, x + q + 1, 130), .185, 1)
        w.put(box(x, 109, x + 23, 111), .19, 2)
    # 檐口漏的一处：从线脚一路淌到墙脚
    for x, y, n, q in ((1241, 75, 120, 3), (1238, 75, 60, 2), (1300, 75, 48, 2), (1164, 75, 40, 2), (1423, 75, 70, 2), (1436, 75, 44, 2)): w.streak(x, y, n, -.034, q)
    board(w, EAST, ((-38, 94, 5), (39, 80, 4), (22, 95, 3)))
    return frame(w, EAST, 1, True)


def west(w):
    """更旧的一栋：抹灰掉了几片，露出粗石；一扇窗砌死了，一扇挂着外机；铁梁压着口子。"""
    b = box(0, 0, 318, FOOT); w.put(b, .18, 2, WARM); grain(w, b, 9, .024)
    r = np.random.default_rng(17)
    for cx, cy, rx, ry in ((206, 108, 26, 14), (12, 176, 17, 22), (300, 178, 22, 26), (155, 188, 17, 17), (300, 92, 15, 11), (24, 92, 20, 10)):
        n = np.asarray(smooth_noise(H, W, 5, 5, cx)); n = n / (np.abs(n).max() + 1e-6); m = b & (np.hypot((X - cx) / rx, (Y - cy) / ry) + n * .3 < 1)
        w.put(m, .15, 1, COOL); y = cy - ry - 4
        while y < cy + ry + 4:
            h = int(r.integers(7, 11)); x = cx - rx - int(r.integers(0, 12)) - 4
            while x < cx + rx + 6:
                q = int(r.integers(9, 18)); k = m & box(x, y, x + q, y + h); w.add(k, r.choice([-.01, .008, .02, .03])); w.add(k & ((X == x) | (Y == y + h - 1)), -.028); w.add(k & (Y == y) & (X > x + 1), .014); x += q
            y += h
    for i, x in enumerate((30, 78, 126, 174, 222, 270)):
        if x == 126:
            k = box(x - 15, 16, x + 15, 58); w.put(k, .15, 0); w.slabs(x - 15, x + 15, [16, 24, 32, 40, 49, 58], 13, 4, .014); w.put(box(x - 19, 58, x + 19, 61), .2, 5)
        elif x == 174: pane(w, 178, 16, 194, 58, 50 + i, d=2)                                            # 窄的一扇：雨水管从它左边下来，不压着窗
        else: pane(w, x - 15, 16, x + 15, 58, 50 + i, d=2)
    k = box(208, 47, 228, 61); w.put(k, .22, 7, COOL); w.put(k & (X > 210) & (X < 221) & (Y > 48) & (Y < 59) & (Y % 3 != 0), .14, 6); w.put(box(210, 61, 212, 66) | box(224, 61, 226, 66), .13, 5); w.streak(214, 61, 60, -.04, 2)
    w.put(box(0, 66, 318, 74), .2, 5); w.slabs(0, 318, [66, 74], 70, 3)
    for x, n in ((9, 34), (61, 22), (150, 52), (186, 30), (233, 44), (308, 60)): w.streak(x, 74, n, -.034, 2)
    w.put(box(0, 196, 318, 199), .22, 6, COOL); m = box(0, 199, 318, FOOT); w.put(m, .155, 5, COOL); w.slabs(0, 318, [199, FOOT], 46, 12)
    k = box(306, 74, 318, 196); w.put(k, .2, 5); w.slabs(306, 318, [74, 98, 120, 146, 170, 196], 20, 31)
    # 雨水管：两道箍，底下一个弯嘴
    w.put(box(166, 40, 171, 206), .15, 8, COOL); w.add(box(167, 40, 168, 206), .035); w.add(box(170, 40, 171, 206), -.03)
    for y in (84, 132, 180): w.put(box(164, y, 173, y + 4), .19, 9)
    w.put(box(166, 206, 176, 211), .15, 8); w.put(box(174, 206, 178, 212), .18, 9)
    # 贴过又撕掉的告示
    n = [wave(H, 3, 300 + i) for i in range(8)]; q = [wave(W, 3, 320 + i) for i in range(8)]
    for i, (x0, y0, x1, y1, L) in enumerate(((182, 128, 208, 164, .225), (203, 134, 227, 168, .245), (188, 160, 212, 188, .215))):
        m = box(x0, y0, x1, y1) & (X > x0 + n[i][:, None] * 3) & (X < x1 - n[i + 3][:, None] * (9 if i == 1 else 4)) & (Y < y1 - q[i][None] * 14) & (Y > y0 + q[i + 3][None] * (9 if i == 0 else 2)); w.put(m, L, 2.4, WARM)
        w.add(m & ~np.roll(m, 1, 0), .03); w.add(np.roll(m, 1, 0) & ~m & np.roll(m, 2, 1), -.03)
        for y, e in ((y0 + 10, 5), (y0 + 14, 8), (y0 + 18, 6)): w.add(m & (Y == y) & (X > x0 + 5) & (X < x1 - e), -.045)
    # 原来的铺面：卷帘卡在一半，售票机靠在里头
    m = box(236, 130, 293, FOOT); w.put(box(231, 124, 298, 130), .2, 7); w.put(box(232, 130, 236, FOOT) | box(293, 130, 297, FOOT), .19, 5); w.put(m, .105, -3, COOL, .7)
    k = box(236, 130, 293, 137); w.put(k, .165, 0); w.add(k & (Y % 3 == 0), -.03)
    ticket(w, 264, 101)
    a, c = span(WEST, -1); w.put(box(a - 16, 96, c + 16, 98), .2, 8, COOL); w.put(box(a - 16, 98, c + 16, 101), .12, 6, RUST); w.put(box(a - 16, 101, c + 16, 103), .17, 7, COOL)
    board(w, WEST, ((38, 93, 6), (-39, 80, 5), (-20, 95, 4), (12, 79, 3)))
    hole = frame(w, WEST, -1, False); w.put(box(a - 14, 97, c + 14, 100), .15, 8, RUST); w.add(box(a - 14, 97, c + 14, 98), .05); return hole


DOOR, SILL = (433, 82, 483, 213), 218          # 事务所的门：左、上、右、门扇下沿；主角从中线 458 进出


def office(w):
    """见习律师事务所：夹在两栋楼中间的一间。屋里门在窗右边，所以街上门在左、窗在右；灯离门远，窗台离地 62。"""
    # 左边一条山墙：大板拼的，一根落水管
    a = box(392, 0, 420, FOOT); w.put(a, .195, 6, COOL); grain(w, a, 21, .02); w.slabs(392, 420, [0, 46, 98, 150, 196], 30, 6, .013)
    w.put(box(404, 0, 409, 208), .14, 9, COOL); w.add(box(405, 0, 406, 208), .035); w.add(box(408, 0, 409, 208), -.03)
    for y in (62, 118, 174): w.put(box(402, y, 411, y + 4), .19, 10)
    w.put(box(404, 206, 413, 211), .14, 9); w.streak(395, 98, 70, -.034, 2); w.streak(414, 46, 84, -.034, 2)
    # 右边的楼：高窗，底下一面锈卷帘，让出地方以后窄了
    b = box(606, 0, 700, FOOT); w.put(b, .185, 6, COOL); grain(w, b, 22, .02); w.slabs(606, 700, [0, 22, 44, 66, 84, 104, 126, 148, 172, 196], 40, 14)
    for i, x in enumerate((634, 676)): pane(w, x - 11, 6, x + 11, 60, 80 + i, d=6)
    w.put(box(606, 68, 700, 72), .23, 11); w.put(box(606, 72, 700, 75), .175, 8)
    m = box(636, 112, 690, FOOT); w.put(box(630, 104, 696, 112), .205, 10); w.put(box(631, 112, 636, FOOT) | box(690, 112, 695, FOOT), .2, 8); w.put(m, .15, 3, COOL)
    for i, y in enumerate(range(114, FOOT, 6)): w.add(m & (Y == y) & (wave(W, 18, 200 + i)[None] > .2), -.03); w.add(m & (Y == y + 1) & (wave(W, 14, 240 + i)[None] > .5), .02)
    w.add(m & (np.hypot((X - 656) / 13, (Y - 176) / 10) < 1), -.016); w.streak(641, 112, 80, -.03, 2); w.streak(682, 112, 60, -.03, 2)
    for x0, x1 in ((392, 420), (606, 700)): k = box(x0, 199, x1, FOOT) & ~m; w.put(box(x0, 196, x1, 199) & ~m, .235, 9); w.put(k, .16, 8); w.add(k & (X > x0 + 11) & (X < x0 + 13), -.02)
    # 中间这间：旧砖抹灰，一直往上进黑里
    o = box(420, 0, 606, FOOT); w.put(o, .168, 0, WARM); grain(w, o, 23, .026); r = np.random.default_rng(41)
    for _ in range(26):
        x, y = int(r.integers(424, 596)), int(r.integers(44, 80)); y -= y % 6; k = o & box(x, y, x + 10, y + 5); w.add(k, r.choice([-.018, .014, .022])); w.add(k & (Y == y + 4), -.018)
    for x, n in ((496, 30), (548, 40), (597, 34)): w.streak(x, 40, n, -.03, 2)
    # 小招牌挂在门头上
    m = box(421, 45, 495, 76); w.put(m, .135, 6, GREEN); w.put(m & ((Y == 45) | (Y == 75) | (X == 421) | (X == 494)), .185, 6)
    w.add(m & (X + (Y - 45) * .7 > 475), .016); k = m & (np.abs(X - 493) + np.abs(Y - 74) < 6); w.put(k, .12, 5, RUST)
    # 门框和门槛石，门扇是另一张图
    dx0, dy0, dx1, dy1 = DOOR; w.put(box(dx0 - 6, dy0 - 5, dx1 + 6, FOOT), .19, 4, WARM); w.put(box(dx0 - 8, dy0 - 6, dx1 + 8, dy0 - 3), .215, 6); w.put(box(dx0 - 2, dy0 - 2, dx1 + 2, FOOT), .14, 2, WARM)
    for x in (dx0 - 5, dx1 + 3): w.add(box(x, dy0 + 4, x + 1, 206), -.022)
    w.add(box(dx0 - 6, 188, dx0, FOOT) & (Y > 210 - wave(W, 4, 5)[None] * 16), -.03)
    # 窗：朝街一面大玻璃，窗台离地 62；百叶放下来三分之一，左边低
    x0, y0, x1, y1 = 495, 86, 599, 156; w.put(box(x0 - 4, y0 - 5, x1 + 4, y1 + 2), .175, 3, WARM); w.put(box(x0 - 6, y0 - 6, x1 + 6, y0 - 3), .21, 5); g = box(x0, y0, x1, y1); w.put(g, .118, -2, COOL, .4)
    q = np.hypot((X - 575) / 1.25, Y - 143); f = np.clip(1 - q / 22, 0, 1) ** 1.5; w.glow += np.where(g, f * .12, 0); w.warm = np.where(g, np.clip(f * 1.5, 0, 1), w.warm); w.keep |= g
    fog = 128 + wave(W, 9, 71)[None] * 12; w.add(g & (Y > fog), .024)
    for x, n in ((501, 18), (517, 11), (541, 20), (594, 15)): w.add(g & (X == x) & (Y > fog) & (Y < fog + n), -.03)
    slope = (X - x0) * .05; low = 109 - slope; bl = g & (Y < low); w.L[bl] = .137; w.glow[bl] *= .3; w.warm[bl] *= .3; ys = np.floor(Y + slope); w.add(bl & (ys % 4 == 1), -.026); w.add(g & (Y >= low - 1.5) & (Y < low), .045)
    for x in (512, 583): w.add(bl & (X == x), -.02)
    # 屋里看得见的：靠窗一摞卷宗，花盆，桌上那盏灯
    dark = g & ((Y >= 153) | ((X >= 499) & (X < 516) & (Y >= 141 + (X // 9 % 2) * 4)) | (np.hypot((X - 531) / 2.2, (Y - 142) / 7) < 1) | (np.hypot((X - 534) / 2, (Y - 143) / 3) < 1) | ((X >= 527 + (Y - 148) // 3) & (X < 536 - (Y - 148) // 3) & (Y > 147))); w.L[dark] = .083; w.glow[dark] = 0; w.warm[dark] = .3
    for yy in (145, 149): w.add(dark & (X < 516) & (Y == yy), .018)
    k = g & (Y == 153) & (X > 548) & (X < 597); w.L[k] = .17; w.warm[k] = .8
    for bx in ((571, 139, 580, 141), (569, 141, 582, 143)): k = box(*bx); w.L[k] = .3; w.warm[k] = 1
    k = box(571, 143, 580, 145); w.L[k] = .47; w.glow[k] = .16; w.warm[k] = 1; k = box(575, 145, 576, 153); w.L[k] = .1; w.glow[k] = 0
    k = box(549, y0, 552, y1); w.put(k, .15, 0, WARM); w.glow[k] = 0; w.warm[k] = .2
    w.put(box(x0 - 7, y1 + 1, x1 + 7, y1 + 6), .22, 7); [w.streak(x, y1 + 6, n, -.032, 2) for x, n in ((490, 34), (545, 15), (602, 28))]
    # 窗下的木板墙，漆起了皮；墙脚一条石
    m = box(495, 166, 601, 208); w.put(m, .152, .6, WARM); w.add(m & (Y == 166), -.03); w.add(m & (Y == 207), .02)
    for x in (521, 548, 574): w.add(m & (X == x), -.03); w.add(m & (X == x + 1), .014)
    n = np.asarray(smooth_noise(H, W, 7, 6, 88)); n = n / np.abs(n).max(); w.add(m & (n + (Y - 186) / 60 > .52), .024); w.put(box(489, 208, 606, FOOT), .175, 5, COOL); w.add(box(489, 208, 606, 209), .02)
    return box(dx0, dy0, dx1, FOOT)


def office_room(w):
    """推开门看见的：里面黑，灯光从右边低处漫过来；脚下是门槛石。"""
    x0, y0, x1, y1 = DOOR; m = box(x0, y0, x1, SILL); w.put(m, .07, 0, WARM, .1); w.keep |= m; f = np.clip(1 - np.hypot((X - x1 - 14) / 1.0, (Y - 190) / 1.3) / 56, 0, 1) ** 1.3
    w.L[m] = (.07 + f * .13)[m]; w.warm[m] = np.clip(f * 1.5, 0, 1)[m]; fl = m & (Y > 203); w.L[fl] = (.09 + f * .2)[fl]; w.L[m & (Y == 203)] = .06
    k = box(x0 + 5, 118, x0 + 21, 203); w.L[k] = .055; w.warm[k] = 0; w.L[box(x0 + 21, 122, x0 + 22, 203)] = .1                    # 门边衣架上那件公用的袍子
    s = box(x0, y1, x1, SILL); w.put(s, .2, 0, COOL, .6); w.L[s & (Y == y1)] = .28; w.L[s & (Y == y1 + 1)] = .22; w.L[s & (np.abs(X - 458) < 13) & (Y == y1)] = .24; w.warm[s] = 0


def leaf():
    """门扇：上半玻璃，下半两块木板，铜把手在右。五格从关到开，往里开，合页在左，越开越窄、越暗。"""
    x0, y0, x1, y1 = DOOR; w = Wall(); m = box(x0, y0, x1, y1); w.put(m, .182, 1, WARM); grain(w, m, 33, .02); g = box(x0 + 9, y0 + 11, x1 - 8, y0 + 64)
    w.put(box(x0 + 7, y0 + 9, x1 - 6, y0 + 66), .19, 2, WARM); w.put(g, .11, -1, COOL, .7); w.add(g & (X + (Y - y0) * .5 > x1 + 4) & (X + (Y - y0) * .5 < x1 + 13), .03); w.add(g & (Y > y0 + 52 - wave(W, 6, 9)[None] * 8), .024)
    for a, b in ((74, 95), (101, 124)): k = box(x0 + 9, y0 + a, x1 - 8, y0 + b); w.put(k, .142, 0, WARM); w.add(k & (Y == y0 + b - 1), .03); w.add(k & (X == x1 - 9), .018)
    w.add(m & (np.hypot((X - x1 + 7) / 8, (Y - y0 - 70) / 16) < 1), .024); w.add(m & (Y > y1 - 4 - wave(W, 5, 6)[None] * 7), .024)
    k = box(x1 - 5, y0 + 66, x1 - 3, y0 + 74); w.put(k, .3, 3, WARM); w.warm[k] = .4; w.shade(w.on); a = w.rgb()[y0:y1, x0:x1].astype(float); n = x1 - x0; out = np.zeros((y1 - y0, n * 5, 4))
    for i, (wide, dim) in enumerate(((50, 1), (43, .86), (31, .7), (18, .56), (8, .5))): out[:, i * n:i * n + wide] = np.dstack([a[:, (np.arange(wide) * n / wide).astype(int)] * dim, np.full((y1 - y0, wide), 255)])
    return np.clip(out, 0, 255).round().astype(np.uint8)


def puddle(a, w, cx, cy, rx, ry, seed):
    """墙脚的积水：照出墙的暗，边上一道亮，不规则。只画在人行道里。"""
    n = np.asarray(smooth_noise(H, W, 9, 2, seed)); n = n / (np.abs(n).max() + 1e-6); q = np.hypot((X - cx) / rx, (Y - cy) / ry) + n * .3; m = (q < 1) & (Y > FOOT) & (Y < 228); lamp = w.lamp()
    L = .125 + .03 * wave(W, 6, seed)[None] - (Y - FOOT) * .004; rim = m & ~np.roll(m, -1, 0); L = np.where(rim & (wave(W, 8, seed + 1)[None] > .3), .26 + lamp, L)
    L = np.where(m & ~np.roll(m, 1, 0), .1, L); v = np.round(L / STEP) * STEP; k = np.clip((v - .1) / .35, 0, 1)[..., None]
    c = oklab_to_srgb(np.dstack([v, city._ab(.01, 250) * (1 - k) + city._ab(.017, 212) * k]).reshape(-1, 3)).reshape(H, W, 3); a[m] = np.dstack([c, np.full((H, W), 255)])[m]


def paint():
    room = Wall(); mouth(room, WEST, -1); mouth(room, EAST, 1); office_room(room)
    w = Wall(); ho = office(w); he, pe = east(w); hw, pw = west(w); w.shade(w.on)
    for p in (pe, pw): w.put(p, .13, 5, COOL, .6)
    for p in (pe, pw): w.add(p & (Y == 212) & (wave(W, 9, 77)[None] > .2), .1); w.add(p & (Y == 213), .03)
    a = np.zeros((H, W, 4), np.uint8); a[..., :3] = w.rgb(); a[..., 3] = (w.on & ~he & ~hw & ~ho) * 255
    b = np.zeros((H, W, 4), np.uint8); b[..., :3] = room.rgb(); b[..., 3] = room.on * 255
    for q in ((178, 222, 24, 4.6, 5), (1247, 222, 20, 4.2, 9), (1262, 225, 11, 2, 12), (528, 221, 15, 2.6, 15)): puddle(a, w, *q)
    lamps_front(a); return a, b


PIECES = dict(gate_east=(1150, 1440), gate_west=(0, 318), office_front=(392, 700))


def kiosk():
    """售票机换成嵌墙的样子：去掉贝壳顶，铜线和屏压暗，亮边只留朝街心断续几格。十四帧和原图一一对应。"""
    s = np.array(Image.open(ROOT / "planets/art/oscar/metro/kiosk_law.png").convert("RGBA")).astype(float); s[:14] = 0
    lum = s[..., :3] @ np.array([.3, .59, .11]); warm = (s[..., 0] - s[..., 2] > 18)[..., None]
    for f in range(14):
        c = np.s_[:, f * 52:f * 52 + 52]; hot = f >= 4; l = lum[c]; body = 5 + np.minimum(l, 128) ** 1.0 * .33; q = np.stack([body * .92, body * 1.03, body * .98], -1)
        k = l * (.66 if hot else .34); lit = np.stack([k * 1.02, k * .98, k * .80], -1) if hot else np.stack([k * .86, k * 1.0, k * .92], -1); s[c][..., :3] = np.where(warm[c], lit, q)
    return np.clip(s, 0, 255).round().astype(np.uint8)


def export():
    a, b = paint(); save = lambda n, q: Image.fromarray(q).save(LAW / (n + ".png"))
    for n, (x0, x1) in PIECES.items(): save(n, a[TOP:, x0:x1])
    for n, g, far in (("gate_east_in", EAST, 1), ("gate_west_in", WEST, -1)): x0, x1 = span(g, far); save(n, b[TOP:, x0:x1])
    save("office_in", b[DOOR[1]:SILL, DOOR[0]:DOOR[2]]); save("office_door", leaf())
    save("kiosk_wall", kiosk()); t = np.array(Image.open(LAW / "dispenser.png").convert("RGBA")).astype(float); g = t[..., :3] @ np.array([.3, .59, .11])
    t[..., :3] = g[..., None] * np.array([.9, 1.02, 1.0]) * .42 + 4; save("dispenser_wall", np.clip(t, 0, 255).round().astype(np.uint8)); return a, b


# ---------------------------------------------------------------- 离线拼街：次序照 city_test.tscn，墙夹在 main.png 和人群中间

DOC = ROOT / "docs/奥斯卡法务部"
KIOSKS, READERS, PRINT = (264, 1194), (36, 1426), 1276
NAME = ("Law St Metro", "法务街地铁", "M° Avocats")     # 门头的字，和 oscar_law.gd 一样；铜牌两颗钉子之间只有 71 格


def street(cam, wide=480, mode="new", hx=None, left=False, hy=228, inside=False, lawyer=None, near=True, hot=False, walker=None, look=None, vig=True, crowd=True, clock=0.0, rows=(16, 12), door=0, who=None, lang=1):
    """一屏或者一长条。cam 是左沿的世界 x；look 是远景按哪个镜头错开。mode：none 原来的街，old 旧亭子，new 这一版。"""
    import oscar_metro_preview as mp
    look = cam if look is None else look; o = np.zeros((310, wide, 3)); C = "art/city/"; L = "planets/art/oscar/law/"
    def blit(s, x, y):
        x, y = round(x), round(y); a, b, c, d = max(0, x), min(wide, x + s.shape[1]), max(0, y), min(310, y + s.shape[0])
        if a < b and c < d: q = s[c - y:d - y, a - x:b - x]; k = q[..., 3:] / 255.0; o[c:d, a:b] = o[c:d, a:b] * (1 - k) + q[..., :3] * k
    put = lambda s, x, y: blit(s, x - cam, y)
    def lay(n, k):
        t = mp.pic(C + n + ".png"); xs = (np.arange(wide) + round(cam - look + look * k)) % t.shape[1]; blit(t[:, xs], 0, 0)
    def people(n, w, h, feet, way, num, seed, lo=None, hi=None, rim=None, tint=None, k=1.0):
        r = np.random.default_rng(seed); sheet = mp.pic(f"{C}hood_{n}.png"); x0 = r.uniform(0, 960); off = cam - look + look * k
        for i in range(num):
            way_ = way or (1 if i % 2 else -1); x = (x0 + (i + r.uniform(-.08, .08)) * 960 / num) % 960; f, q = r.integers(0, 8), r.integers(0, 10)
            v = h * .2159 * k; x = (x + way_ * v * clock) % 960; f = int(f + clock * v / (h * .3958) * 8) % 8; cell = sheet[q * h:q * h + h, f * w:f * w + w]; cell = cell if way_ > 0 else cell[:, ::-1]; g = cell[..., :1].astype(float)
            if tint: c = g * np.array(tint)
            else: lo_, hi_, rm = (np.array(v) * 255 for v in (lo, hi, rim)); c = np.where(g > 248, rm, np.where(g > 190, (hi_ + rm) / 2, lo_ + (hi_ - lo_) * np.clip((g - 30) / 146, 0, 1)))
            for j in range(-1, 3): blit(np.dstack([c, cell[..., 3]]), x + 960 * j - off - w / 2, feet - h + 1)
    def rain(n, seed, bottom, length, al, boost, foot=228):
        r = np.random.default_rng(seed)
        for _ in range(int(n * wide / 960)):
            x, y, m = r.uniform(-20, wide), r.uniform(20, bottom), length * r.uniform(.7, 1.1); hx_ = min(abs(x + cam - q) for q in LAMPS)
            lit = boost and y > 112 and hx_ < 3.5 + (y - 118) * .29; a = al * (3 if lit else 1) * (.45 if y > 183 and not lit else 1); col = np.array((168, 184, 191) if lit else (158, 168, 178))
            for i in range(int(m)):
                px, py = int(x + i * .2), int(y + i)
                if 0 <= px < wide and py < bottom: o[py, px] = o[py, px] * (1 - a) + col * a
    for n, k in (("sky", 0), ("ridge", .06)): lay(n, k)
    lay("far", .18); people(11, 14, 11, 133, 0, 40, 3, tint=(.471, .478, .494), k=.18); lay("midfar", .38); people(18, 18, 18, 155, 0, 30, 5, tint=(.424, .435, .447), k=.38)
    lay("mid", .62); people(30, 26, 30, 177, 0, 22, 7, tint=(.38, .388, .404), k=.62); rain(560, 42, 226, 6, .2, False); lay("main", 1)
    def me(floor):
        if who:                                                       # 真按 hero.gd 的走法推出来的那一个
            d = min(abs(who.x - q) for q in LAMPS); k = min(1, max(0, 1 - np.hypot(d, 38) / 76) * 2); who.draw(o, cam, np.array((.50, .55, .55)) + .22 * k); return
        v = np.zeros((270, 480, 3)); x0 = int(np.clip(round(hx - cam) - 240, 0, wide - 480)); v[:] = o[:270, x0:x0 + 480]
        d = min(abs(hx - q) for q in LAMPS); k = min(1, max(0, 1 - np.hypot(d, 38) / 76) * 2); mp.hero(v, hx - cam - x0, hy, left=left, floor=floor, mul=tuple(np.array((.50, .55, .55)) + .22 * k)); o[:270, x0:x0 + 480] = v
    ramp = dict(lo=(.012, .02, .024), hi=(.169, .18, .192), rim=(.294, .302, .318)), dict(lo=(0, .004, .004), hi=(.212, .22, .235), rim=(.447, .459, .475)), dict(lo=(0, 0, .004), hi=(.094, .106, .118), rim=(.271, .282, .294))
    slip = np.zeros((18, 16, 4)); slip[:] = (196, 218, 213, 255) if mode == "old" else (92, 106, 103, 255); slip[2:4, 2:14, :3] = slip[6, 3:13, :3] = slip[9, 3:10, :3] = (70, 104, 110) if mode == "old" else (52, 66, 68)
    def tools(y):
        for x in READERS: put(np.dstack([mp.pic("reader_law")[:, 16 * bool(hot):16 * bool(hot) + 16, :3] * (1 if mode == "old" else .42), mp.pic("reader_law")[:, :16, 3]]), x - 8, 156)
        put(mp.pic(L + ("dispenser.png" if mode == "old" else "dispenser_wall.png")), PRINT - 19, 157 - 228 + y); put(slip, PRINT - 10, 187 - 228 + y)
        for x in KIOSKS:
            f = 5 if hot and hx is not None and abs(hx - x) < 80 else 1; put((mp.pic("kiosk_law") if mode == "old" else mp.pic(L + "kiosk_wall.png"))[:, f * 52:f * 52 + 52], x - 26, y - 78)
    def name(col):
        for gx in (WEST, EAST):
            q = np.zeros((270, 480, 3)); mp.text(q, NAME[lang], 0, 0, 90, col, 1); m = (q.sum(-1) > 0)[:20, :90]; put(np.dstack([np.where(m[..., None], np.array(mp.hexc(col)), 0), m * 255]), gx - 45, 79 if mode == "old" else 80)
    if mode == "new":
        for n, x0 in (("gate_west_in", span(WEST, -1)[0]), ("gate_east_in", span(EAST, 1)[0])): put(mp.pic(L + n + ".png"), x0, TOP)
        put(mp.pic(L + "office_in.png"), DOOR[0], DOOR[1]); put(mp.pic(L + "office_door.png")[:, door * 50:door * 50 + 50], DOOR[0], DOOR[1])
        if walker:                                                    # 一个兜帽人正往下走
            x, y, way = walker; t = mp.pic(C + "hood_90.png")[180:270, 66:132][:, ::way].astype(float); g = t[..., :1]; put(np.dstack([np.where(g > 248, 58, 8 + np.clip((g - 30) / 146, 0, 1) * 20) * np.array([.92, 1.0, 1.0]), t[..., 3]]), x - 33, y - 89)
        if inside: me(hy)
        for n, (x0, _) in PIECES.items(): put(mp.pic(L + n + ".png"), x0, TOP)
        name("#857249"); plate(put, lang); tools(219)
    if crowd: people(90, 66, 90, 223, -1, rows[0], 11, **ramp[0]); people(100, 72, 100, 226, 1, rows[1], 14, **ramp[1])
    rain(640, 43, 228, 9, .27, True)
    if mode == "old":
        for gx in (WEST, EAST): put(mp.pic(L + "gate_room.png")[:, ::1 if gx > 720 else -1], gx - 68, 59)
        if inside: me(hy)
        for gx in (WEST, EAST): put(mp.pic(L + "gate_front.png")[:, ::1 if gx > 720 else -1], gx - 68, 59)
        name("#e8c694")
        if near and crowd: people(110, 79, 110, 228, -1, 3, 12, **ramp[2])
        tools(228)
    if mode == "new" and near and crowd: people(110, 79, 110, 228, -1, 3, 12, **ramp[2])
    if lawyer:
        import oscar_law_case as case                                  # 走法、包、手都和 oscar_law.gd 一样：手从作者的图里量，包挂在手上
        t = mp.pic(C + "hood_100.png")[200:300, :72][:, ::-1]; g = t[..., :1].astype(float); lo, hi, rm = (np.array(mp.hexc(q), float) for q in ("#101621", "#445062", "#97b5bc")); a, b = case.hands()[0]
        man = np.dstack([np.where(g > 248, rm, np.where(g > 190, (hi + rm) / 2, lo + (hi - lo) * np.clip((g - 30) / 146, 0, 1))), t[..., 3]]); bag = case.case().astype(float); bag[..., :3] *= (.8, .78, .8)
        put(man, lawyer - 36, 128); put(bag, lawyer + 25 - a, 130 + b); hand = man[b:b + 4, 68 - a:73 - a].copy(); hand[..., :3] = np.clip(hand[..., :3] * 1.4, 0, 255); put(hand, lawyer + 32 - a, 128 + b)
    yy, xx = np.mgrid[:310, :wide]
    for lx in LAMPS:
        w = 3.5 + 35.5 * np.clip((yy - 118) / 110, 0, 1); al = np.where((yy >= 118) & (yy < 228) & (abs(xx + cam - lx) < w), np.interp(yy, (118, 178, 228), (.22, .13, 0)), 0); o += np.array((199, 219, 230)) * al[..., None]
    if (hx is not None or who) and not inside: me(228)
    if mode == "none" and near and crowd: people(110, 79, 110, 228, -1, 3, 12, **ramp[2])
    o = np.clip(o, 0, 255)[40:]; src = o.copy(); g0 = 188
    for y in range(193, 270):                                          # 湿地：照 city_wet.gdshader
        d = y - g0; dep = min(1, (d - 1) / (270 - g0 - 2)); off = int(np.floor(np.sin(d // 2 * 1.9) * 1.2 * (.2 + .8 * dep) + .5)); sy = int(max(0, np.floor(g0 + 1 - d * (1 + .0125 * d) + .5)))
        tint = np.array((.78, .86, .97)); k = .4 + (.18 - .4) * dep; acc = np.zeros((wide, 3))
        for q in (150, 112, 88, 62, 38, 24):
            c = np.roll(src[max(0, g0 - q)], -off, 0); u = np.clip((c @ np.array([.3, .59, .11]) / 255 - .4) / .22, 0, 1); acc = np.maximum(acc, c * (u * u * (3 - 2 * u))[:, None])
        o[y] = src[y] * (1 + (.55 - 1) * k / .4) + np.roll(src[sy], -off, 0) * tint * k + np.minimum(acc * tint * .95 * (1 - dep * .35), 41)
    for lx in [q + .5 for q in LAMPS] + [721]:
        for n, y in (("glow_halo", 77 if lx != 721 else 153), ("glow_pool", 198 if lx != 721 else 195)):
            t = mp.pic(f"{C}{n}.png"); x0, y0 = round(lx - cam - t.shape[1] / 2), round(y - t.shape[0] / 2); a, b = max(0, x0), min(wide, x0 + t.shape[1])
            if a < b: q = t[:, a - x0:b - x0].astype(float); o[y0:y0 + t.shape[0], a:b] += q[..., :3] * q[..., 3:] / 255
    if vig and wide == 480:
        yy, xx = np.mgrid[:270, :480]; v = np.hypot(((xx + .5) / 240 - 1) * 1.2, (yy + .5) / 135 - 1); v = np.clip((v - .7) / .95, 0, 1); v = (v * v * (3 - 2 * v))[..., None]; o *= 1 - v + v * np.array((.92, .93, .95)) * .45
    return np.clip(o, 0, 255).round().astype(np.uint8)


def plate(put, lang=1):
    """事务所的字，游戏里照这个位置写：门头上的牌子两行，玻璃上一行暗的。"""
    import oscar_metro_preview as mp
    two = (("Trainee", "Law Office"), ("见习律师", "事务所"), ("Cabinet des", "stagiaires"))[lang]
    for t, x, y, wide, col in ((two[0], 421, 46, 74, "#626b60"), (two[1], 421, 60, 74, "#626b60"), (("Law Office", "见习律师事务所", "Cabinet")[lang], 495, 110, 104, "#2b3533")):
        q = np.zeros((270, 480, 3)); mp.text(q, t, 0, 0, wide, col, 1); m = (q.sum(-1) > 0)[:20, :wide]; put(np.dstack([np.where(m[..., None], np.array(mp.hexc(col)), 0), m * 255]), x, y)


def stand(x, left=False):
    from oscar_law_walk import Walker
    w = Walker(x, -1 if left else 1, x, 1)
    for _ in w.run(w.wait(.6)): pass
    return w


def film(w, job, picks):
    """推演一遍，在 picks 那几处（离开始第几秒，负数从换到墙后算起）各留一格：(第几秒, 那一刻的主角)。"""
    import copy
    all_ = [copy.deepcopy(q) for q in w.run(job)]; cut = next(i for i, q in enumerate(all_) if q.inside)
    return [((cut + round(t * 60)) / 60, all_[min(len(all_) - 1, max(0, cut + round(t * 60)))]) for t in picks]


def grid(ims, cols, k=2, pad=8, notes=None):
    from PIL import ImageDraw, ImageFont
    f = ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), 28); bar = 40 if notes else 0; w, h = ims[0].shape[1] * k, ims[0].shape[0] * k; rows = -(-len(ims) // cols)
    s = Image.new("RGB", (cols * (w + pad) + pad, rows * (h + pad + bar) + pad), (20, 20, 22)); d = ImageDraw.Draw(s)
    for i, a in enumerate(ims):
        x, y = pad + i % cols * (w + pad), pad + i // cols * (h + pad + bar); s.paste(Image.fromarray(a).resize((w, h), 0), (x, y + bar))
        if notes: d.text((x + 4, y + 2), notes[i], font=f, fill=(170, 176, 172))
    return s


def small(a):
    """去色，缩到四分之一，再按原样放回来看。"""
    g = Image.fromarray(a).convert("L"); g = g.resize((g.width // 4, g.height // 4), Image.Resampling.BOX); return np.asarray(g.resize((a.shape[1], a.shape[0]), 0).convert("RGB"))


def sheets():
    DOC.mkdir(parents=True, exist_ok=True); walker = (EAST + 26, 204, 1)
    from oscar_law_walk import TREADS, Walker
    long = street(0, 1440, look=480, who=stand(690), lawyer=1090, walker=walker); Image.fromarray(long).resize((2880, 540), 0).save(DOC / "整条街.png")
    five = [street(960, hx=1300, who=stand(1300), lawyer=1090, walker=walker), street(860, hx=1236, who=stand(1236, True), lawyer=1010, hot=True, clock=4.5), street(254, who=stand(458), lawyer=370, clock=3.0), street(130, who=stand(322, True), lawyer=372), street(0, who=stand(300, True), lawyer=192)]
    grid(five, 2, 2, notes=("东口", "出票机旁", "事务所", "路灯 370", "西口")).save(DOC / "五屏.png")
    three = [street(960, mode=m, hx=1240, lawyer=1090) for m in ("none", "old", "new")]
    grid(three + [small(a) for a in three], 3, 2, notes=("原来的街", "旧版", "新版", "去色缩小", "去色缩小", "去色缩小")).save(DOC / "对照.png")
    walk = []
    for g, far, start, cam, x0, off in ((EAST, 1, 1330, 960, 330, 5.0), (WEST, -1, 132, 0, 14, 2.0)):
        w = Walker(start, far, g, far, TREADS)
        for t, q in film(w, w.go_in(), (-.45, .0, .3, .75, 1.45, 2.15)): walk.append(street(cam, who=q, inside=q.inside, near=False, clock=t + off)[14:204, x0:x0 + 150])
    grid(walk, 6, 3).save(DOC / "走进口子.png")
    shop = [street(254, who=stand(458), crowd=False, vig=False)[:228, 110:370], street(254, who=stand(458), clock=3.0, vig=False)[:228, 110:370]]; grid(shop, 2, 4, notes=("没有行人", "有行人")).save(DOC / "事务所门口.png")
    w = Walker(430, 1, 458, -1, (214.0,)); push = [street(254, who=q, inside=q.inside, door=d, crowd=False, vig=False)[:204, 134:284] for (t, q), d in zip(film(w, w.office_in(), (-.5, -.3, .02, .25, .45)), (0, 2, 4, 4, 4))]
    grid(push, 5, 3).save(DOC / "推门进事务所.png")


if __name__ == "__main__":
    export()
    if "sheet" in sys.argv: sheets()
