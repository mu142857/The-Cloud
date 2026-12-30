"""地铁窗外的折跃站：一座墨绿的塔，和它附近那片城的颜色。由 oscar_metro_art.py 调用（terminal）。

塔照 docs/奥斯卡折跃站/说明.md：接收管从塔顶直着下来，所以塔顶是一只朝天的浅碗，碗里存着一点青绿的光；石头、铜、灯的颜色直接取 oscar_terminal/kit.py，和站里一样。
塔在天边，倍率 .006，在天（0）和楼脊（.02）之间，两边来都是这一个数；前面的楼一排排从它前面过，它就从楼缝里露出来。
那片城用金融街同一套楼，天边还是那道红光，楼换成墨绿，见 table()。站台图归 oscar_terminal，这里只收，见 platform()、backs()。
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
VIEW = ROOT / "planets/art/oscar/terminal/platform"                   # 站台会话出的图。stop.png 960×270：第 c 列是站台的 x + 140
W, H, TOP, MID = 120, 214, 56, 60                                      # 塔图多大、第 0 行在屏幕第几行、中线在第几列
# 站台上的灯在图里第几列、灯光颜色；站名牌的字框 [左, 上, 宽]，只有一块；字的颜色和站台场景里的一样
LAMPS, TINT, SIGN, INK = [125, 281, 437, 593, 749, 905], "#ffcd82", [625, 24, 103], "#d8dcc6"
RATE, CX = .006, 192                                                   # 塔的倍率：比楼脊（.02）还远还慢。CX：停稳时塔的中线在屏幕第几列，是长椅背后那扇没拉帘子的窗的正中，两边开来都看得见
PHASE = dict(ridge=551, far=238, midfar=935, mid=901)                                   # 前面四层楼各挪开多少列，让塔前面正好有楼缝，见 gaps()


def ramps():
    from oscar_terminal.kit import SRC
    f = lambda s: np.array([[int(q[i:i + 2], 16) for i in (0, 2, 4)] for q in s.split()], float)
    return {n: f(SRC[n]) for n in ("stone", "brass", "warp", "lamp", "glass")}


class C:
    """每格记颜色号和第几档，最后取整。x 从中线往两边数"""
    def __init__(s): s.m = np.full((H, W), "", object); s.l = np.zeros((H, W)); s.Y, s.X = np.mgrid[:H, :W]; s.u = s.X - MID
    def put(s, a, m, l): s.m[a] = m; s.l[a] = np.broadcast_to(l, s.l.shape)[a]
    def r(s, x0, y0, x1, y1, m, l): s.put((s.u >= x0) & (s.u < x1) & (s.Y >= y0) & (s.Y < y1), m, l)
    def out(s):
        P = ramps(); o = np.zeros((H, W, 4), np.uint8)
        for n, p in P.items():
            a = s.m == n; o[a, :3] = p[np.clip(np.floor(s.l[a] + .5), 0, len(p) - 1).astype(int)]; o[a, 3] = 255
        return o


def tower():
    c = C(); g = np.random.default_rng(77)

    def body(hw, y0, y1, v, bays):
        """一段楼身：几根通高的壁柱，窗凹在中间。左边接一点天光，右边背光，越往下越沉进城里的雾"""
        t = (c.Y - y0) / max(1, y1 - y0); side = np.where(c.u < -hw * .45, .7, np.where(c.u > hw * .4, -.8, 0)); c.put((abs(c.u + .5) < hw) & (c.Y >= y0) & (c.Y < y1), "stone", v + side - np.floor(t * 3) * .35)
        c.r(-hw, y0, -hw + 1, y1, "stone", v + 2.2); c.r(hw - 2, y0, hw, y1, "stone", v - 1.7); n = 2 * hw / bays
        for i in range(bays):
            a = round(-hw + n * i + n * .32); b = round(-hw + n * (i + 1) - n * .22); c.r(a, y0 + 3, b, y1 - 2, "stone", v - 1.9); c.r(b, y0 + 3, b + 1, y1 - 2, "stone", v + 1.5 - .5 * (i > bays // 2))
            y = y0 + 5
            while y < y1 - 5:                                           # 窗长短不一，亮的少，三三两两凑在一起
                h = int(g.integers(4, 8)); q = g.random(); c.r(a + 1, y, b - (b - a > 4), min(y + h, y1 - 3), "lamp" if q < .20 else "glass", 4.2 + (q < .07) if q < .20 else 2.2 + (g.random() < .3)); y += h + int(g.integers(2, 4))

    def ledge(hw, y, h=3):
        """檐：上沿一道铜边，底下压影子"""
        c.r(-hw, y, hw, y + h, "stone", 4.6); c.r(-hw, y, hw, y + 1, "brass", np.where(c.u < 0, 5.0, 3.8)); c.r(hw - 3, y + 1, hw, y + h, "stone", 2.6); c.l[(abs(c.u + .5) < hw - 2) & (c.Y >= y + h) & (c.Y < y + h + 2)] -= 1.3

    body(46, 82, H, 3.3, 9); ledge(48, 80, 4); body(36, 60, 80, 3.6, 7); ledge(38, 58, 3); body(26, 42, 58, 3.9, 5); ledge(28, 40, 3)
    for s in (-1, 1):                                                   # 每一级肩膀上蹲一只石墩，轮廓才不是一格格的楼梯
        for x, y, k in ((41, 80, 7), (31, 58, 6)):
            for i in range(k): hw = 1 + i * .55; c.put((abs(c.u + .5 - s * x) < hw) & (c.Y == y - k + i), "stone", 4.6 - (c.u + .5 > s * x) * 1.6)
    # 碗底下的灯室：六扇窄窗，青绿的光从管子里漏出来
    c.r(-15, 28, 15, 40, "stone", 3.4); c.r(-15, 28, -14, 40, "stone", 6); c.r(12, 28, 15, 40, "stone", 2)
    for i, x in enumerate((-12, -8, -4, 1, 5, 9)): c.r(x, 30, x + 2, 39, "warp", 4.4 - abs(x + .5) * .12); c.r(x, 30, x + 2, 31, "warp", 3); c.r(x + 2, 30, x + 3, 39, "stone", 5 - (i > 2))
    # 碗：口宽底窄，外壁吃光分四面；口沿一道铜，里头的光从口沿上露出一条
    for y in range(12, 29):
        k = (y - 12) / 16; hw = 15 + 13 * (1 - k) ** 1.7; u = (c.u + .5) / hw; v = np.select([u < -.62, u < -.1, u < .45], [5.4, 4.2, 3.2], 2.0); c.put((abs(c.u + .5) < hw) & (c.Y == y), "stone", v - .6 * (k > .7))
        if y == 24: c.put((abs(c.u + .5) < hw) & (c.Y == y), "brass", np.select([u < -.3, u < .4], [4.2, 3.2], 2.2))
    for x in (-19, -7, 6, 18):                                          # 碗壁上的四道铜筋，跟着碗往里收
        for y in range(13, 28): k = (y - 12) / 16; q = round(x * (15 + 13 * (1 - k) ** 1.7) / 28); c.r(q, y, q + 1, y + 1, "brass", 4.4 - (x > 0) * 1.2)
    c.r(-30, 10, 30, 13, "stone", 4.4); c.r(-30, 10, 30, 11, "brass", np.where(c.u < 4, 6.0, 4.6)); c.r(26, 11, 30, 13, "stone", 2.4)
    d = (abs(c.u + .5) / 26); c.put((d < 1) & (c.Y >= 7 + np.floor(d * d * 3)) & (c.Y < 10), "warp", 7.4 - np.floor(d * 3.4) - (c.Y < 8 + np.floor(d * d * 3)) * 1.2)
    for s in (-1, 1):                                                   # 碗两边各一根细翼，从肩上一直升到顶，朝碗的那面染上青绿
        x = 32 * s; c.r(x - 2, 16, x + 2, 58, "stone", 3.4 if s < 0 else 2.8); c.r(x - 2, 16, x - 1, 58, "stone", 5.6 if s < 0 else 4); c.r(x + (1 if s < 0 else -2), 16, x + (2 if s < 0 else -1), 40, "warp", 2.6 - np.floor((c.Y - 16) / 10))
        c.r(x - 1, 5, x + 1, 16, "stone", 4.4); c.r(x - 1, 5, x, 16, "stone", 5.8); c.r(x - 2, 15, x + 2, 16, "brass", 5); c.r(x, 0, x + 1, 5, "brass", 4.6)
        c.r(min(x, x - 4 * s), 26, max(x, x - 4 * s) + 1, 28, "stone", 3); c.r(min(x, x - 9 * s), 44, max(x, x - 9 * s) + 1, 46, "stone", 3)      # 两根短撑，拉住翼
    return c.out()


def halo():
    """塔顶那团淡光，加亮画在塔后面。三档，边是一片片缺口，不是圆圈。240×110，中线 120"""
    from oscar_terminal.kit import SRC
    g = np.random.default_rng(5); y, x = np.mgrid[:110, :240]; a = np.arctan2(y - 66, x - 119.5); w = sum(k * np.sin(n * a + p) for n, k, p in ((3, .07, .4), (5, .06, 2.1), (9, .04, 1.2), (17, .025, .3)))
    d = np.hypot((x - 119.5) / 104, (y - 66) / np.where(y < 66, 60, 34)) * (1 + w); d += np.repeat(np.repeat(g.normal(0, .035, (55, 60)), 2, 0), 4, 1); o = np.zeros((110, 240, 4), np.uint8); t = ramps()["warp"]
    for k, (e, l, v) in enumerate(((.95, 26, 3), (.62, 34, 4), (.34, 48, 4))): m = d < e; o[m, :3] = t[v]; o[m, 3] = l
    return o


def table():
    """折跃站附近的城：图是金融街那套。天边那道红光一格不动，楼往墨绿里偏，越近偏得越多；亮窗压暗一点，还是黄的"""
    import oscar_metro_mall as mall
    a = mall.table("central").copy(); full = a[..., :3].astype(float) / 255
    for i, k in ((1, .55), (2, .80), (3, .92), (4, 1.0), (5, 1.0)):
        for v in range(16):
            c = mall.lab(a[0, i * 16 + v, :3]); lamp = i > 0 and c[0] > .5 and v in (0, 1, 13, 14, 15)
            q = np.array([c[0] * .92, c[1] * .8, c[2] * .8]) if lamp else np.array([c[0] * (1 - .10 * k), *(c[1:] * (1 - k) + np.array([-.020, .006]) * (.5 + c[0] * 1.6) * k)]); a[:, i * 16 + v, :3] = np.clip(mall.unlab(q), 0, 255)
    return a


def platform():
    """站台三张：近处的拱廊和地（拱洞是透的），洞里的铁柱、对面站台。图是 oscar_terminal/stop.py 出的，改了那边再跑一次 terminal ride"""
    return {n: np.array(Image.open(VIEW / f"{n}.png").convert("RGBA")) for n in ("stop", "mid", "far")}


def backs():
    """拱洞里那两层：[图, 站台镜头左沿是 0 时贴在屏幕第几列, 倍率]，和站台场景用同一份数"""
    b = json.loads((ROOT / "planets/data/oscar_terminal_platform.json").read_text()); return [["stop_terminal_" + n, *b[n]] for n in ("far", "mid")]


def gaps():
    """挑 PHASE：塔露面那几秒（离站 12000 到 2700 格），前面四层楼各挪多少列，塔顶才一直在楼缝里露着、又不是整个光着。左右两个方向一起算。"""
    M = ROOT / "planets/art/oscar/metro"; al = lambda n: np.array(Image.open(M / f"{n}.png").convert("RGBA"))[..., 3] > 0; tw = al("tower")[2:60]; R = dict(ridge=.02, far=.06, midfar=.12, mid=.20); D = np.linspace(12000, 2700, 14); see = {}; X = np.arange(W)
    for n, r in R.items(): a = al("mall_" + n)[TOP + 2:TOP + 60]; see[n] = np.array([[[a[:, (round(CX - MID + w * d * RATE) + X + round(-w * d * r) + p) % 960] for p in range(960)] for d in D] for w in (1, -1)])
    best = []; crown = tw.copy(); crown[34:] = False; g = np.random.default_rng(1)
    for _ in range(12000):
        p = [int(q) for q in g.integers(0, 960, 4)]; hid = np.any([see[n][:, :, q] for n, q in zip(R, p)], 0); v = (~hid & crown).sum((2, 3)) / crown.sum(); w = (~hid & tw).sum((2, 3)) / tw.sum(); late = v[:, 6:]; best.append((late.min() + .5 * late.mean() + .3 * v[:, :6].mean() - .6 * abs(w[:, 6:].mean() - .6), dict(zip(R, p)), v.round(2).tolist()))
    best.sort(key=lambda q: -q[0]); return best[:3]

DOC = ROOT / "docs/奥斯卡地铁/折跃站"


def dock():
    """停稳对位：从三站开来、往三站开走，六屏互相比；再和站台会话自己拼的第一屏（stop_screen.png，站台 x 280 起的 480 列，没画车和车前面的东西）整屏逐像素比。字两边都是脚本写的，比之前不写字"""
    import oscar_metro_preview as mp, oscar_metro_fast as F
    q = lambda *k: np.floor(np.clip(F.window(mp.D, *k)[0], 0, 255)).astype(int); others = ("central", "visit", "law"); base = np.array(Image.open(VIEW / "stop_screen.png").convert("RGB")).astype(int)
    for n in others: print("从", mp.NAMES[n][1], "来，停稳，和站台第一屏差", int((q(n, "terminal", mp.route(n, "terminal")["total"]) != base).any(-1).sum()), "个像素；往", mp.NAMES[n][1], "走，开动前差", int((q("terminal", n, 0) != base).any(-1).sum()), "个")


def sheets():
    """交付图：三语线路图、从三站开来的几个时刻、从折跃站开出去"""
    import oscar_metro_preview as mp
    from oscar_metro_trip import frame
    DOC.mkdir(exist_ok=True); mp.grid([mp.panel(a, b, lang=l) for a, b in (("terminal", None), ("central", "terminal"), ("visit", "terminal"), ("law", "terminal")) for l in (1, 0, 2)], 3, 2).save(DOC / "线路图_四站_三语.png")
    ims = [frame(a, "terminal", t, 200)[0].convert("RGB") for a, T in (("central", (3.4, 20.6, 22.4, 23.6, 26.6, 32.9)), ("law", (3.4, 20.6, 22.4, 23.6, 26.6, 32.9)), ("visit", (18.45, 30.4, 32.4, 33.6, 36.6, 42.9))) for t in T]
    mp.grid(ims, 6, 2).save(DOC / "开到折跃站_六个时刻.png")
    mp.grid([frame("terminal", b, t, 200)[0].convert("RGB") for b, T in (("central", (0, 3.4, 6, 18.6, 28, 32.9)), ("law", (0, 3.4, 6, 18.6, 28, 32.9)), ("visit", (0, 3.4, 6, 18.45, 38, 42.9))) for t in T], 6, 2).save(DOC / "从折跃站开_六个时刻.png")


if __name__ == "__main__":
    import sys
    {"对位": dock, "图": sheets}[sys.argv[1]]()
