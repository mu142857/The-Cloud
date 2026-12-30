"""让原来画好的人走起来：骨架按 3D 算（bones.py），腿和胳膊用 3D 渲染（solid.py），脸、衣服、帽子还是 oscar_look/folk.py 那些多边形，跟着骨架转、晃、晚半拍。
folk.py 里每个人只认 f.bone：有就照骨架画，没有就还是站着那张。"""
import math, numpy as np
from .solid import Body, limb, egg, V, turn
from .bones import Gait, T
# 每种身子怎么走。hip 照 folk.py 里 suit 的胯高；roll 左右摇（度）；soft 腰上的肉晃多少
WALK = {
 "鹭":   dict(hip=34, stride=20, lift=6.5, bob=1.2, sway=.8, lean=1, twist=10, swing=22),
 "蛤蟆": dict(hip=22, stride=13, lift=3.6, bob=1.3, sway=2.0, lean=-2, twist=8, swing=16, roll=3.2, soft=.8, wide=5),
 "羊":   dict(hip=34, stride=20, lift=5.5, bob=1.5, sway=.9, lean=4, twist=11, swing=26),
 "蛾":   dict(hip=30, stride=16, lift=4.5, bob=1.4, sway=.9, lean=2, twist=9, swing=20),
 "牛":   dict(hip=34, stride=19, lift=4.5, bob=1.4, sway=2.0, lean=3, twist=9, swing=18, roll=2.0, wide=6),
 "蜗牛": dict(hip=28, stride=13, lift=3.2, bob=.9, sway=1.0, lean=5, twist=6, swing=12, roll=1.4),
 "鼹":   dict(hip=15, stride=10, lift=3.4, bob=1.3, sway=1.6, lean=5, twist=8, swing=18, roll=3.4, wide=5),
 "兔":   dict(hip=32, stride=15, lift=3.5, bob=1.4, sway=1.0, lean=2, twist=9, swing=18),
 "河马": dict(hip=28, stride=13, lift=3.0, bob=1.2, sway=2.4, lean=0, twist=7, swing=14, roll=3.0, soft=.8, wide=6),
 "蜥":   dict(hip=37, stride=20, lift=5.5, bob=1.3, sway=1.0, lean=3, twist=10, swing=24),
 "水母": dict(hip=26, stride=13, lift=3.0, bob=1.8, sway=1.4, lean=2, twist=6, swing=14),
 "鸮":   dict(hip=16, stride=10, lift=3.4, bob=1.0, sway=2.0, lean=0, twist=8, swing=8, roll=4.5, wide=4.5),
 "企鹅": dict(hip=9, stride=7.5, lift=2.6, bob=.8, sway=1.6, lean=0, twist=8, swing=16, roll=6.5, wide=4),
 "长颈": dict(hip=35, stride=21, lift=5.5, bob=1.4, sway=1.0, lean=2, twist=9, swing=22),
 "犀":   dict(hip=31, stride=16, lift=4.0, bob=1.4, sway=2.2, lean=2, twist=8, swing=15, roll=2.4, wide=6.5),
 "律":   dict(hip=32, stride=17, lift=3.5, bob=1.3, sway=1.0, lean=6, twist=8, swing=8)}
class Bone:
    def __init__(s, kind, t, lit="l", still=False):
        """kind：WALK 里的名字，或者直接给一份参数"""
        w = dict(WALK[kind] if isinstance(kind, str) else kind); s.roll, s.soft = w.pop("roll", .8), w.pop("soft", .25); s.g = Gait(wide=w.pop("wide", 3), foot=w.pop("foot", 3.0), **w); s.o = s.g.pose(t, still); s.t, s.lit, s.kind, s.still = t, lit, kind, still; am = .3 if still else 1; hz = 1 if still else 2; s.off = (0, 0); s.raw = False; s.neck = None
        s.lag = s.o["lag"]; s.tw = math.radians(s.o["twist"]); s.ra = math.radians(am * (-1.2 * math.cos(hz * T * (t - .1)) - s.g.lean * .35 + s.roll * math.sin(T * (t + .02)) * .8)); s.leg_in = (.95, .9) if still else (.5, .15)
    @property
    def step(s): return s.g.step * .76
    # ---- 原来的多边形跟着骨架挪
    def warp(s, x, y):
        if s.raw: return x + s.off[0], y + s.off[1]
        h = s.g.hip; o = s.o; W = 13 if s.g.wide > 4 else 9
        k = np.clip((y - h * .75) / (h * .5), 0, 1); up = y - h                                # k：胯以下 0，腰以上 1
        r = W * W; d = W * max(0, 1 - x * x / r) * (s.tw * k * .9 - s.tw * .5 * (1 - k)) if y < s.top else 0      # 圆筒一样转：中线挪得多，两边不动
        a = s.ra * k; nx = x * math.cos(a) - up * math.sin(a); ny = x * math.sin(a) + up * math.cos(a) + h
        ny += o["bob"] * min(1, max(0, y) / max(1, h * .7)) + (s.soft * math.cos(2 * T * (s.t - .3)) * (1 if h < y < s.top - 6 else 0))
        if y > s.top: nx -= (y - s.top) * math.sin(-s.ra) * -.7; ny += o["headbob"]              # 头稳着：身子前后晃，头往回找
        return nx + d, ny
    top = 60
    def cloth(s, x, y, h=None):
        """裙子、袍子：前边的布被前腿顶出去，后边的布拖着，越往下越晚"""
        h = h or s.g.hip + 6
        if y >= h: return s.warp(x, y)
        k = (1 - y / h); fr = [(a[0], K_[0]) for _, _, K_, a, _ in s.o["legs"]]; f = max(max(a, b * .8) for a, b in fr); b = min(min(a, c) for a, c in fr); w = 13
        u = np.clip(x / w, -1, 1); go = (max(0, f - 3) * max(0, u) + min(0, b + 4) * max(0, -u)) * .55 * k ** 1.1; fly = s.lag(1 + 2.4 * k) * 1.7 * k + s.lag(.5 + 2 * k, 2) * .7 * k * (u < 0)
        bx, by = s.warp(x, h); ox, _ = s.warp(0, h); return x + (bx - x) * (1 - k * .5) + go + fly, y + (by - h) * (1 - k) + max(0, s.lag(1.6, 2)) * .5 * k * (y < 6)
    def tail(s, x, y, x0=-5, n=30, big=3.4):
        k = min(1, max(0, (x0 - x) / n)); a, b = s.warp(x, y) if k == 0 else (x, y + s.o["bob"] * (1 - k)); return a + s.lag(1 + 3 * k) * k * 2, b + (s.lag(.8 + 3 * k, 1) * big * .5 + big * .5) * k * min(1, .35 + k)
    # ---- 3D 的腿和胳膊
    def put(s, f, b):
        from oscar_look.kit import K
        c = K(96, 100); b.shoot().paint(c, s.lit, 0, 0, 0, hard=.75, edge=False); f.c.over(c)
    def legs(s, f, lw, m, l, x=None, shoe="cloth", sl=1.3, r=None):
        b = Body(yaw=0); w = x if x is not None else s.g.wide * .5; r0, r1, r2 = r or (lw * .66, lw * .54, lw * .44)
        for side, h, k, a, tilt in s.o["legs"][::-1]:
            dx = V(-side * w, 0, 0); h, k, a = h + dx, k + dx * s.leg_in[0], a + dx * s.leg_in[1]; c = l + (.5 if side > 0 else -1.1)
            b.add(m, c, limb((h + V(0, 1.5, 0), r0 * 1.05), (h * .5 + k * .5, r0 * .98), (k, r1), (k * .6 + a * .4, r1 * 1.02), (a, r2)), k=1)
            R = turn("z", tilt); q = lambda x, y, z=0: a + R @ V(x, y, z); n = max(1.5, lw * .32) * (1.45 if shoe == "gold" else 1); b.add(shoe, sl + (.6 if side > 0 else 0), limb((q(-n * .7, -s.g.foot + n), n), (q(n * 1.9, -s.g.foot + n * .9), n * .9), (q(n * 3.4, -s.g.foot + n * .68), n * .66)), k=.8)
        s.put(f, b)
    def limb(s, f, pts, m, l, w, hand, hl, held=None):
        """一条胳膊。pts 肩、肘、手（站着时的位置）；held：dn 提着东西，up 抱在胸前，None 空手甩"""
        near = pts[0][0] <= 2; o = s.o; sw = o["arm"][0 if near else 1]; amt = {"dn": .38, "up": .07}.get(held, 1); a = math.radians(sw * amt); sh = s.warp(*pts[0]); S = V(sh[0] + math.sin(s.tw) * (7 if near else -7), sh[1], 0)
        P = [np.array(p, float) for p in pts]; u, v = P[1] - P[0], P[2] - P[1]; rot = lambda q, r: V(q[0] * math.cos(r) - q[1] * math.sin(r), q[0] * math.sin(r) + q[1] * math.cos(r), 0)
        flex = 0 if held else math.radians(max(0, sw) * .55 + 6); E = S + rot(u, a); Hn = E + rot(v, a + flex); d = (Hn - E) / max(np.linalg.norm(Hn - E), .1); b = Body(yaw=0); r = max(w, 4)
        b.add(m, l, limb((S, r * .66), (S * .55 + E * .45, r * .64), (E, r * .52), (E * .62 + Hn * .38, r * .54), (Hn, r * .38)), k=1); b.add("cloth" if l < 6.4 and m != hand else m, 7 if l < 6.4 and m != hand else l - .8, limb((Hn - d * .3, r * .44), (Hn + d * .4, r * .42))); b.add(hand, hl, egg(Hn + d * 1.7, (2, 2.1, 1.8))); s.put(f, b)
        z = np.array(pts[2]); return Hn[0] - z[0], Hn[1] - z[1], a
    def carry(s, off, fn, *a):
        """手里的东西跟着手走，自己再晃一点"""
        s.off = (off[0], off[1]); s.raw = True
        try: fn(*a)
        finally: s.raw = False; s.off = (0, 0)
