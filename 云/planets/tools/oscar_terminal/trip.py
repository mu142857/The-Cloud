"""坐一趟电梯，定稿的走法。 python -B -m oscar_terminal.trip 上 下 图 查
镜头两个：厅里（看着电梯门）、轿厢里（反过来看着门）。换的时候一扇近处的折门横扫过去，门边左右各是一头；两头的小折门在屏幕同一个地方、同一刻合上。"""
import sys, math, pickle, numpy as np
from PIL import Image
from .cab import *
from .cab import _g
from .floors import OPEN
from . import floors as W, folk2, hero as HE, turn, beats
from .ride import Spring, squash, profile, ss
from .layout import FLOORS as F, TOP as YTOP, PIPE
from .things import bag
OUT = turn.OUT; DT = .05; DEEP = .83; SP = "/private/tmp/claude-501/s/185641076374/scratchpad/"
DIM = lambda L, k: [Light(g.x, g.y, g.p * k, g.r, g.z, g.tint, g.cone, g.spill, g.wide) for g in L]
SPEED = dict(snail=58, kettle=66, cairn=60)
_k = {}
class P:
    """一位旅客。at：'车' 或第几层；y：脚在屏幕第几行（按这一层平层时算）；swing：绳子"""
    def __init__(s, who, x, at="车", y=None, flip=False, seed=0, **o): s.who, s.x, s.at, s.flip, s.seed, s.o = who, float(x), at, flip, seed, o; s.y = float(y or (FL + 2 if at == "车" else 232)); s.sp = Spring(80 + 12 * (len(who) % 4), 8, .66); s.rope = Spring(34, 2.6, .9); s.ev = {}; s.d = 0.; s.v = 0.; s.path = []
    def step(s, a, t):
        s.sp.step(a if s.at == "车" else 0); s.rope.step(a * .5 if s.at == "车" else 0)
        if s.path:
            x, y, at = s.path[0]; g = x - s.x; top = SPEED.get(s.who, 50); w = math.copysign(min(top, math.sqrt(2 * 150 * abs(g)) if len(s.path) == 1 or s.path[1][0] == x else top), g) if abs(g) > .1 else 0; s.v += max(-200 * DT, min(200 * DT, w - s.v)); s.x += s.v * DT; s.d += abs(s.v) * DT; k = y - s.y; s.y += max(-26 * DT, min(26 * DT, k)); s.d += min(26 * DT, abs(k)) * .8
            if abs(g) > 2: s.flip = g < 0
            if abs(g) < 1.2 and abs(s.v) < 14 and abs(s.y - y) < .1 or (abs(g) < 1.5 and len(s.path) > 1 and s.path[1][0] != x): s.x = float(x); s.at = at; s.path.pop(0); s.v = 0. if not s.path or s.path[0][0] == x else s.v
            if s.path and s.path[0][2] != s.at and abs(s.x - s.path[0][0]) < .5: s.at = s.path[0][2]
    def sprite(s, x, y, L, t, amb=.42):
        ev = {k: t - v for k, v in s.ev.items() if t >= v}; o = {**s.o, **beats.pose(s.who, t, s.seed, **ev)}; hang = s.who == "bat"; tall = 0
        if s.who == "puff": o["up"] = 104 + max(-3, min(2, -round(s.sp.x))); o["sway"] = round(max(-7, min(7, s.rope.x * .9 + math.sin(t * 1.7) * 1.2))); tall = 216
        ph = (s.d / (4 * folk2.STEP.get(s.who, 4))) % 1 if s.path else None; key = (s.who, s.flip, int(ph * folk2.N) if ph is not None and s.who in folk2.CYCLE else None, tuple(sorted(o.items())), x, y, tuple((round(q.x), round(q.y), round(q.p, 1), q.tint) for q in L))
        if key in _k: a, fy = _k[key]
        else: c, fy = folk2.person(s.who, s.flip, ph if s.who in folk2.CYCLE else None, hang, tall, **o); Y_ = y if hang else y - fy; c.cx += x - 60; c.cy += Y_; light(c, L, amb, 1.35, .5, .4); a = c.arr(); _k[key] = (a, fy)
        if len(_k) > 900: _k.clear()
        n = 0 if hang or s.who == "puff" else int(max(-3, min(3, round(s.sp.x)))); q = np.nonzero(a[..., 3].any(1))[0]; hgt = min(66, fy - q[0]); a = squash(a, fy, hgt, n) if n else a
        if beats.breath(s.who, t, s.seed) and not s.path: a = squash(a, fy, hgt, -1)
        return a, x - 60, (y if hang else y - fy)                 # 倒挂的那位爪子扣在铜杆上，杆不动爪子就不动
class S:
    """整个场面。每走一帧 tick() 拍一张"""
    def __init__(s, f, view, x, people, wait, seed=0):
        s.f, s.view, s.y, s.v, s.o, s.t, s.wipe = f, view, float(F[f]["y"]), 0., 0., 0., None; s.gy = FL + 2.; s.h = HE.stand(x, FL + 2, x > 240, lambda _: s.gy); s.hv, s.hin = "side", False; s.ride = view == "车"
        s.ps = people; s.wait = wait; s.sp = Spring(88, 8, .66); s.lp = Spring(120, 5, .5); s.sw = Spring(60, 2.2, .35); s.bob = Spring(170, 9, 1); s.to = None; s.fr, s.log = [], []; s.y0 = s.y; s.a = 0.; s.march = False
    # -- 走一帧
    def tick(s, n=1):
        for _ in range(n):
            v = (s.y - s.y0) / DT; a = -(v - s.v) / DT if abs(v - s.v) > .01 else 0.; s.a = a; s.v, s.y0 = v, s.y; k = a if s.ride else 0.; s.sp.step(k); s.lp.step(-a); s.sw.step(a * .6); s.bob.step(0); s.t += DT
            for p in s.ps + s.wait: p.step(a, s.t)
            for _ in range(3): s.h.step(DT / 3)
            if s.march: s.h.vel = 30.; s.h.walked += 2.2
            s.fr.append(s.shot()); s.log.append(dict(y=s.y, v=v, x=s.h.x, gy=s.gy, view=s.view, wipe=s.wipe, o=s.o, ppl=[(p.who, p.x, p.y, p.at) for p in s.ps + s.wait]))
    def walk(s, x, sp=70, face=None):
        a = s.h.x; T = max(.3, abs(x - a) / sp * 1.18); n = round(T / DT); s.hv = "side"; f = face or (1 if x > a else -1)
        for i in range(n): u = (i + 1) / n; k = u + (.5 * u * u * (3 - 2 * u) - .5 * u) * .8; s.h.follow(a + (x - a) * (ss(u) * .55 + u * .45), s.gy, f); s.tick()
        s.h.follow(x, s.gy, f)
    def sink(s, gy, sec=.44, also=None):
        """正着、背着走那几步：脚在屏幕上只挪几格，身子照走路的帧动"""
        a = s.gy; n = round(sec / DT)
        for i in range(n): s.gy = a + (gy - a) * ss((i + 1) / n); s.h.follow(s.h.x, s.gy, s.h.facing); s.march = True; s.tick()
        s.march = False; s.h.vel = 0.
    def door(s, o, sec=.52):
        a = s.o; n = round(sec / DT)
        for i in range(n): u = (i + 1) / n; k = 1 - (1 - u) ** 3 if o else ss(u); s.o = a + (o - a) * k; s.tick()
    def sweep(s, d, close=None):
        """换镜头。d：门边往右（1）还是往左（-1）扫。close：扫到门口时小折门跟着合上"""
        s.wipe = (d, -40.); n = 0; sp = 56
        while s.wipe[1] < 480 + BIGW:
            s.wipe = (d, s.wipe[1] + sp); x = s.wipe[1]
            if close: s.o = 1 - ss((x - 90) / 300)
            s.tick()
        s.wipe = None; s.view = "车" if s.view == "厅" else "厅"
    def go(s, f, stop=True):
        """开到 f 层。起步、停车时大家都晃一下"""
        s.to = f; Y_ = profile(s.f, f, DT)
        for p in s.ps: p.ev["jolt"] = s.t
        s.lastf = s.f
        for i, y in enumerate(Y_):
            s.y = float(y)
            if i == len(Y_) - 26: [p.ev.__setitem__("jolt", s.t) for p in s.ps if p.who == "hermit_sit"]
            s.tick()
        s.y = float(F[f]["y"]); s.bob.v = 34 * (1 if F[f]["y"] < F[s.f]["y"] else -1); s.f = f; s.tick(6); s.to = None
    # -- 画
    def now(s): return min(range(1, 7), key=lambda f: abs(F[f]["y"] - s.y))
    def level(s):
        q = sorted(range(1, 7), key=lambda f: F[f]["y"])
        for a, b in zip(q, q[1:]):
            if F[a]["y"] <= s.y <= F[b]["y"]: return b + (a - b) * (F[b]["y"] - s.y) / (F[b]["y"] - F[a]["y"])
        return 1. if s.y > 1000 else 6.
    def shot(s):
        if not s.wipe: return s.cab() if s.view == "车" else s.hall()
        A_, B_ = (s.hall, s.cab) if s.view == "厅" else (s.cab, s.hall); d, x = s.wipe; old = A_() if x < 480 else None; new = B_(); X = int(max(0, min(480, x - 8))); im = new.copy()
        if old and X < 480: q = old.crop((X, 0, 480, 270)) if d > 0 else old.crop((0, 0, 480 - X, 270)); im.paste(q, (X, 0) if d > 0 else (0, 0))
        g = big(); g = g if d > 0 else g.transpose(Image.FLIP_LEFT_RIGHT); HE.paste(im, g, round(x) - BIGW if d > 0 else 480 - round(x), 0); return im
    def rays(s):
        """外头各层、小窗漏进来的光：照进门洞的那一截有多高、在哪"""
        L = []; y = s.y - s.bob.x
        for a, b, g in [(F[f]["y"] - OPEN, F[f]["y"], W.GLOW[f]) for f in range(1, 7)] + [(a, b, (W.GLOW[f][0], W.GLOW[f][1] * .6)) for f, (a, b) in W.UP.items()]:
            t, e = max(GT, FL + a - y), min(230, FL + b - y); k = max(0, e - t) / 162
            if k > .02: L.append(Light(240, (t + e) / 2, g[1] * round(k ** .7 * 8) / 8, 60, 16, g[0], None, 1, 46))
        return L
    def out(s):
        """栅门外头"""
        im = Image.new("RGBA", (480, 270), (4, 7, 6, 255)); y = s.y - s.bob.x
        for f in range(1, 7):
            d = F[f]["y"] - y; t, e = round(FL + d) - OPEN, round(FL + d)
            if e < GT or t > 232: continue
            hy = 232 + round(d * DEEP); q = Image.new("RGBA", (480, 270), (4, 7, 6, 255)); HE.paste(q, W.beyond(f), G0 - W.BX, hy - W.BF); W.lights(f); L = [Light(g.x + G0 - W.BX, g.y + 232 - W.BF, g.p, g.r, g.z, g.tint) for g in W._c["L", f]]
            for p in s.wait + s.ps:
                if p.at == f: a, X, Y_ = p.sprite(round(p.x), round(p.y), DIM(L, .62), s.t); HE.paste(q, Image.fromarray(a), X, Y_ + round(d * DEEP))
            if s.hin and s.f == f and s.where == "外": s.hero(q, L, .8, 232 - FL)
            im.paste(q.crop((G0, max(0, t), G1, min(270, e))), (G0, max(0, t)))
        for f, (a, b) in W.UP.items():
            t, e = round(FL + a - y), round(FL + b - y)
            if e > GT and t < 232: q = Image.new("RGBA", (480, 270), (4, 7, 6, 255)); HE.paste(q, W.upper(f), G0 - W.BX, round(150 + ((a + b) / 2 - y + FL - 150) * DEEP) - 75); im.paste(q.crop((G0, max(0, t), G1, min(270, e))), (G0, max(0, t)))
        w = Image.new("RGBA", (GW, 270)); HE.paste(w, W.strip(), 0, round(FL + YTOP - y)); a = np.array(w).astype(float); Yy, Xx = np.mgrid[:270, :GW]; k = .72 + .5 * np.exp(-((Xx - 120) / 70) ** 2 - ((Yy - 150) / 70) ** 2); a[..., :3] *= (np.round(k * 10) / 10)[..., None]; HE.paste(im, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), G0, 0); s.tube(im, G0 + 1, y); return im
    def tube(s, im, x, y, flip=False):
        pa, pb = W.pipe(); Y0 = round(FL + YTOP - y); T_ = lambda q: q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q; HE.paste(im, T_(pa), x, Y0)
        for i, w in enumerate(FALL()):
            wy = (s.t * 330 + i * 470) % 1400 + YTOP - 60; e = round(FL + wy - y); lim = round(FL + PIPE[1] - y)
            if -120 < e < 270: q = w if e + w.height <= lim else w.crop((0, 0, w.width, max(1, lim - e))); e < lim and HE.paste(im, q, x + 1, e)
        HE.paste(im, T_(pb), x, Y0)
    def hero(s, im, L, amb, dy=0, shade=None):
        a, (X, Y_) = turn.pose(s.h, s.hv); n = int(max(-3, min(3, round(s.sp.x)))); q = squash(a, 100, 60, n) if n else a; HE.paste(im, HE.lit(q, L, X, Y_, amb), X, Y_ + 0)
    def cab(s):
        s.where = "外" if s.gy < 236 and s.hin and s.view == "车" else "里"; im = s.out(); G = s.rays(); g = dup(gate(s.o)); light(g, [LAMP] + [Light(240, q.y, q.p * .5, q.r, 10, q.tint, None, 1, 60) for q in G], .35, 1.2, .5); HE.paste(im, g.image(), 0, 0)
        c = dup(base()); lp = round(max(-3, min(3, s.lp.x))); sw = round(max(-2, min(2, s.sw.x))); q = light(lamp_(sw, max(-1, lp)), [], .3, 1, .3); c.over(q); A.needle(c, 240, GT - 3, 16, s.level()); panel_(c, s.now(), s.to)
        if G:
            k = dup(c); light(k, [Light(q.x, q.y, q.p, q.r, 8, q.tint, None, 1, 46) for q in G], .12, .9, .4); up = k.l > c.l + .2; c.l = np.where(c.k > 0, np.maximum(c.l, k.l), c.l); c.a = np.maximum(c.a, k.a * (c.k > 0)); c.q = np.maximum(c.q, k.q * (c.k > 0)); w = sum(q.p for q in G); d = c.box(X0, FL, X1, 252); e = noise(270, 480, 11, 4, 17) * 9 + noise(270, 480, 34, 9, 18) * 8; c.l[d] += (min(1.6, w * .5) * np.clip(1 - (np.abs(c.X - 240) + e - 62) / 46, 0, 1))[d]
            X = [G0 + round((round(237 - (237 - G0 - 15) * s.o) - G0) * i / 4) for i in range(5)]; bars = np.zeros_like(d); [bars.__setitem__((slice(FL, 252), slice(x, x + 3)), True) for x in X + [477 - x for x in X]]; c.l[bars & c.box(G0, FL, G1, 252)] -= min(1.6, w * .5)
        L = [LAMP] + [Light(q.x, q.y, q.p * .55, q.r, 8, q.tint, None, 1, 46) for q in G]; hx = round(s.h.x); inn = s.where == "里" and (s.view == "车" or s.hin); hs = []
        for p in s.ps:
            if p.at == "车": hs.append(p.sprite(round(p.x), 46 if p.who == "bat" else round(p.y), L, s.t))
        for a, X_, Y_ in hs: m = np.zeros((270, 480), bool); ys, xs = np.nonzero(a[..., 3] > 0); ys, xs = ys + Y_, xs + X_; ok = (ys >= 0) & (ys < 270) & (xs >= 0) & (xs < 480); m[ys[ok], xs[ok]] = True; shadow(c, m & (c.Y < FL), 5 * int(np.sign(xs.mean() - LX)) if len(xs) else 5, 4, -.8)
        for p in s.ps:
            if p.at == "车" and p.who != "bat": c.shade(c.disc(p.x, FL + 3, 22 if p.who != "puff" else 11, 2.4), -1.2)
        if inn: a, (X_, Y_) = turn.pose(s.h, s.hv); m = np.zeros((270, 480), bool); ys, xs = np.nonzero(a[..., 3] > 0); ys, xs = ys + Y_, xs + X_; ok = (ys >= 0) & (ys < 270) & (xs >= 0) & (xs < 480); m[ys[ok], xs[ok]] = True; shadow(c, m & (c.Y < FL), 5 if hx > LX - 30 else -5, 5, -1.0); c.shade(c.disc(hx, FL + 3, 26, 2.6), -1.3)
        im.alpha_composite(c.image()); im.paste((5, 7, 6, 255), (20, 264, 460, 270))
        for (a, X_, Y_) in hs: HE.paste(im, Image.fromarray(a), X_, Y_)
        if inn: s.hero(im, [LAMP, Light(240, 170, 1.2, 60, 30, "a", None, 1, 20)] + L[1:], .76)
        e, r = slit(); z = round(FL - s.y + s.bob.x) % 504
        for n in (-1, 0):
            for img, x0 in ((e, 0), (r, 460)):
                t = np.array(im.crop((x0, 0, x0 + 20, 270))); 
                bg = Image.new("RGBA", (20, 270)); HE.paste(bg, img, 0, z + n * 504); mk = np.array(c.m[:, x0:x0 + 20] > 0); b_ = np.array(bg); on = (b_[..., 3] > 0) & ~mk; t[on] = b_[on]; im.paste(Image.fromarray(t), (x0, 0))
        return im
    def hall(s):
        s.where = "里"; f = s.f; c = W.lobby(f); L = W._c["HL", f]; y = s.y - s.bob.x; d = y - F[f]["y"]; im = Image.new("RGBA", (480, 270), (6, 9, 8, 255)); near = max(0, 1 - abs(d) / 150)
        if "sh" not in _g: q = K(GW, 504); bricks(q, 0, 0, GW, 504, "cloth", 2.5, 22, 10, 9, seam=.2); [vbar(q, x, 0, 504, 4, 2.6, "iron") for x in (22, 118)]; light(q, [Light(GW / 2, 250, .3, 400, 60, "a")], .3, 1, .3); _g["sh"] = q.image()
        HE.paste(im, _g["sh"], G0, -140); g = np.array(im.crop((G0, 0, G1, 270))).astype(float); g[..., :3] *= .7 + .5 * near; im.paste(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)), (G0, 0)); HE.paste(im, inside(), G0, round(232 + d) - 200); t = round(232 + d) - 200
        if t > 0: HE.paste(im, inside().crop((0, 0, GW, 1)).resize((GW, t), 0), G0, 0)                                  # 吊索：从轿厢顶梁上那几根的最上一格接着往上画，一直出到门楣里头
        if f > 2: s.tube(im, G1 - 35, F[f]["y"], True)
        IN = [Light(170, 120, 1.7 * near, 70, 34, "a")]
        if s.hin: s.hero(im, IN + L, .74)
        g = dup(gate(s.o)); light(g, L + IN, .35, 1.2, .5); HE.paste(im, g.image(), 0, 0); k = round(near * (.35 + .65 * s.o) * 4) / 4; key = ("lob", f, k)
        if key not in _g:
            q = dup(c)
            if k: z = dup(c); light(z, [Light(240, 176, 2.4 * k, 46, 14, "a", None, 1, 60)], .25, 1.2, .45); q.l = np.maximum(q.l, z.l); q.a = np.maximum(q.a, z.a); W.V.pool(q, 240, FL, 74, k)
            _g[key] = q
        q = dup(_g[key]); A.needle(q, 240, GT - 19, 16, s.level())
        ppl = [p for p in s.wait if p.at == ("厅", f)]
        for p in ppl: q.shade(q.disc(p.x, FL + 3, 24, 2.2), -1.1)
        if not s.hin: q.shade(q.disc(s.h.x, FL + 3, 26, 2.4), -1.2)
        im.alpha_composite(q.image())
        for p in ppl: a, X_, Y_ = p.sprite(round(p.x), FL + 2, L, s.t); HE.paste(im, Image.fromarray(a), X_, Y_)
        if not s.hin: s.hero(im, L + [Light(240, 160, 1.3 * k, 60, 30, "a", None, 1, 30)], .8)
        return im
def FALL():
    if "fall" not in _g:
        o = []
        for w in ("trio", "箱", "angler"):
            if w == "箱": c = K(120, 40); bag(c, 60, 20, 26, 17, .5, "red", 4.6, 2)
            else: c, _ = folk2.person(w, hang=True)
            light(c, [Light(60, 60, 1.1, 90, 40, "q")], .5, 1.2, .5); o.append(c.image().crop((44, 0, 75, c.h)))
        _g["fall"] = o
    return _g["fall"]
def waits(film):
    """厅里等着的人。镜头反过来，左右也反过来"""
    a = [P("pangolin", 368, ("厅", 2), flip=True), P("pangolin", 196, 2), P("moth", 122, ("厅", 4), look=1), P("cactus", 70, ("厅", 4), seed=7), P("moth", 292, 4, flip=True, look=1), P("cactus", 356, 4, flip=True, seed=7), P("yak", 402, ("厅", 5), flip=True, seed=3), P("yak", 216, 5, seed=3), P("trio", 286, 6, flip=True), P("angler", 272, 1), P("mossling", 210, 3)]
    return a + ([P("stilt", 290, 3, flip=True)] if film == "上" else [P("kettle", 288, 3, flip=True)])
def enter(s, side=1):
    """厅里：等门开，走到门正中，背过身进去；折门横扫；轿厢里正面站着，走到灯底下"""
    s.door(1); s.tick(2); s.walk(240); s.tick(2); s.hv = "back"; s.tick(3); s.hin = True; s.sink(232.); s.h.vel = 0; s.tick(2)
    sweep2(s, 1, True)
    s.tick(4); s.gy = FL + 2.; s.walk(386); s.h.follow(386, s.gy, -1); s.tick(5)
def sweep2(s, d, close):
    """横扫时两头的主角不一样：厅里那头和轿厢那头，一个背身一个正面，脚的高低也不同"""
    a = (s.hv, s.gy); b = ("front", FL + 2.) if d > 0 else ("front", 232.); hall, cab = s.hall, s.cab
    def put(st, fn):
        def run(): keep = (s.hv, s.gy, s.h.y, s.hin); s.hv, s.gy = st; s.h.y += st[1] - keep[1]; [setattr(l, "nodes", [(n[0], n[1] + st[1] - keep[1]) for n in l.nodes]) for l in s.h.legs]; r = fn(); s.hv, s.gy, s.h.y, s.hin = keep; [setattr(l, "nodes", [(n[0], n[1] - st[1] + keep[1]) for n in l.nodes]) for l in s.h.legs]; return r
        return run
    s.hall, s.cab = (put(a, hall), put(b, cab)) if d > 0 else (put(b, hall), put(a, cab)); s.sweep(d, close); del s.hall, s.cab; dy = b[1] - s.gy; s.hv, s.gy = b; s.h.follow(s.h.x, s.gy, s.h.facing); s.h.y += dy; s.h.goal_y += dy
    for l in s.h.legs: l.tip = (l.tip[0], l.tip[1] + dy); l.frm = l.probe = l.goal = l.tip; l.nodes = [(n[0], n[1] + dy) for n in l.nodes]
    s.ride = s.view == "车"; s.hin = s.view == "厅"
def leave(s, x):
    """轿厢里走到门正中，背过身出去；横扫；厅里从折门里正面走出来，再走开"""
    s.door(1); s.tick(2); s.walk(240); s.tick(2); s.hv = "back"; s.tick(3); s.hin = True; s.sink(232.); s.h.vel = 0; s.tick(1); sweep2(s, -1, False)
    s.tick(3); s.hin = True; s.sink(FL + 2., .4); s.hin = False; s.h.vel = 0; s.tick(4); s.walk(x)
def up():
    s = S(2, "厅", 100, [P("cairn", 64, seed=4), P("puff", 124, seed=2), P("hermit_sit", 432, flip=True, seed=5)], waits("上"))
    walk_and(s, 158, 2, -1); enter(s); s.go(4); leave(s, 330); s.door(0, .44); s.tick(5); return s
def walk_and(s, x, f, src):
    """主角一边走过去，轿厢一边来"""
    a = s.h.x; y1 = F[f]["y"]; n = 46; s.y = y1 + src * 320.; s.y0 = s.y; s.h.follow(a, s.gy, 1 if x > a else -1); s.tick(1)
    for i in range(n): u = (i + 1) / n; w = min(1, u * 1.5); s.y = y1 + src * 320 * (1 - u) ** 2.2; s.h.follow(a + (x - a) * (ss(w) * .55 + w * .45), s.gy, 1 if x > a else -1); s.tick()
    s.y = float(y1); s.bob.v = 30; s.tick(5)
def down():
    s = S(5, "厅", 104, [P("snail", 112, seed=3), P("bat", 432, seed=1)], waits("下")); bat = s.ps[1]; sn = s.ps[0]; walk_and(s, 158, 5, -1); enter(s); s.go(3); s.door(1)
    kt = next(p for p in s.wait if p.who == "kettle"); s.wait.remove(kt); s.ps.append(kt); sn.path = [(240, 240, "车"), (240, 232, 3), (150, 232, 3)]; n = 0
    while sn.at == "车" or sn.x > 234: s.tick()
    kt.path = [(240, 232, 3), (240, 240, "车"), (112, 240, "车")]
    while kt.at != "车" or kt.x > 206: s.tick()
    s.door(0, .44); 
    while kt.path: s.tick()
    kt.flip = False; kt.ev["huff"] = s.t; bat.ev["woke"] = s.t + .5; s.tick(3); s.go(2); leave(s, 142); s.door(0, .44); s.tick(5); return s
def gif(fr, path, colors=255, ms=50, tol=8, z=2):
    """颜色按种类挑，不按面积挑（小块的紫、橙才留得住）；压缩交给 lossy.c：差不到 tol 的颜色可以借用。画面放大 z 倍"""
    import subprocess, os
    exe = SP + "lossy"; src = turn.ROOT / "planets/tools/oscar_terminal/lossy.c"
    if not os.path.exists(exe) or os.path.getmtime(exe) < src.stat().st_mtime: subprocess.run(["clang", "-O2", "-o", exe, str(src)], check=True)
    v, c = np.unique(np.concatenate([f.reshape(-1, 3) for f in fr[::8]]) // 4 * 4 + 2, axis=0, return_counts=True); sat = v.max(1).astype(int) - v.min(1); u = np.repeat(v, np.ceil(c ** .5 / 6 * (1 + sat / 40)).astype(int), 0).astype(np.uint8); p = Image.fromarray(u[None]).quantize(colors, method=Image.Quantize.MEDIANCUT, kmeans=2, dither=0); pal = np.zeros(768, np.uint8); q = p.getpalette()[:colors * 3]; pal[:len(q)] = q
    d = np.array([480 * z, 270 * z, len(fr), ms // 10, colors, colors, tol], np.int32).tobytes() + pal.tobytes() + b"".join(np.array(Image.fromarray(f).quantize(palette=p, dither=0)).repeat(z, 0).repeat(z, 1).tobytes() for f in fr)
    path.write_bytes(subprocess.run([exe], input=d, stdout=subprocess.PIPE, check=True).stdout); print(path.name, len(fr), "帧", round(path.stat().st_size / 1e6, 2), "MB")
def load(w): return pickle.load(open(SP + f"t{w}.pkl", "rb"))
def row(fr, ids, path, cols, box=(0, 0, 480, 270), z=1):
    w, h = (box[2] - box[0]) * z, (box[3] - box[1]) * z; o = Image.new("RGB", (cols * (w + 4) - 4, -(-len(ids) // cols) * (h + 4) - 4), (5, 7, 6))
    for i, k in enumerate(ids): o.paste(Image.fromarray(fr[k]).crop(box).resize((w, h), 0), (i % cols * (w + 4), i // cols * (h + 4)))
    o.save(path); print(path.name, o.size, ids)
def check(w):
    """接不接得上：没有洞、没有跳、铜门匀速、两头的小折门同一个地方、指针跟着楼层走"""
    fr, L = load(w); bad = []; dy = [abs(b["y"] - a["y"]) for a, b in zip(L, L[1:])]; dx = [abs(b["x"] - a["x"]) for a, b in zip(L, L[1:])]; acc = [abs(a["v"] - b["v"]) for a, b in zip(L, L[1:]) if a["view"] == b["view"] == "车" and not a["wipe"]]; bars = {round(abs(b["wipe"][1] - a["wipe"][1])) for a, b in zip(L, L[1:]) if a["wipe"] and b["wipe"]}
    df = [float(np.abs(a.astype(int) - b.astype(int)).mean()) for a, b in zip(fr, fr[1:])]; hole = max(int((f[30:264, 24:456].max(2) < 9).sum()) for f, l in zip(fr, L) if l["view"] == "车" and not l["wipe"])
    pj = max((abs(p[1] - q[1]) for a, b in zip(L, L[1:]) for p in a["ppl"] for q in b["ppl"] if p[0] == q[0] and p[3] == q[3]), default=0); swap = [i for i, (a, b) in enumerate(zip(L, L[1:])) if a["view"] != b["view"]]
    print(w, "帧", len(fr), "| 轿厢一帧最多走", round(max(dy), 1), "| 速度一帧最多变", round(max(acc)), "格/秒 | 主角一帧最多走", round(max(dx), 1), "| 旅客一帧最多走", round(pj, 1), "| 铜门每帧", bars, "| 换镜头那几帧前后画面差", [round(df[i], 2) for i in swap], "平时中位", round(float(np.median(df)), 2), "最大", round(max(df), 1), "在", int(np.argmax(df)), "| 轿厢里全黑的格最多", hole)
def video(fr, path):
    """整段不分截的一份，不丢颜色细节"""
    import subprocess; p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "480x270", "-r", str(round(1 / DT)), "-i", "-", "-vf", "scale=960:540:flags=neighbor", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE); p.stdin.write(b"".join(f.tobytes() for f in fr)); p.stdin.close(); p.wait(); print(path.name, round(path.stat().st_size / 1e6, 2), "MB")
def stills():
    (a, A), (b, B) = load("上"), load("下"); w = [i for i, l in enumerate(A) if l["wipe"]]; g = [i for i, (p, q) in enumerate(zip(w, w[1:])) if q - p > 1][0]; w1, w2 = w[:g + 1], w[g + 1:]
    row(a, [w1[0] - 34, w1[0] - 22, w1[0] - 14, w1[0] - 8, w1[0] - 1, *w1[1::2], w1[-1] + 4, w1[-1] + 14, w1[-1] + 26, w1[-1] + 40][:16], OUT / "进门_逐帧.png", 4)
    row(a, [w2[0] - 44, w2[0] - 26, w2[0] - 14, w2[0] - 8, w2[0] - 1, *w2[1::2], w2[-1] + 4, w2[-1] + 12, w2[-1] + 22, w2[-1] + 34][:16], OUT / "出门_逐帧.png", 4)
    s = S(6, "车", 386, [P("cairn", 64, seed=4), P("hermit_sit", 432, flip=True, seed=5)], waits("上")); s.h.follow(386, FL + 2, -1); o = []
    for f in (6, 5, 4, 3, 2, 1): s.f = f; s.y = s.y0 = float(F[f]["y"]); s.v = 0; s.tick(3); o.append(np.array(s.fr[-1].convert("RGB")))
    row(o, range(6), OUT / "六层_栅门外_2倍.png", 6, (138, 48, 342, 266), 2)
    from . import cab_a; im = Image.new("RGB", (964, 730), (5, 7, 6)); old = cab_a.frame(0, 0, hero=HE.stand(392, FL + 2, True)).convert("RGB"); new = Image.fromarray(o[3]); im.paste(old, (0, 0)); im.paste(new, (484, 0))
    for i, q in enumerate((old, new)):
        for j, bx in enumerate(((26, 12, 266, 44), (226, 12, 466, 44), (130, 186, 250, 266))): im.paste(q.crop(bx).resize(((bx[2] - bx[0]) * 2, (bx[3] - bx[1]) * 2), 0) if j < 2 else q.crop(bx).resize((480, 320), 0), (i * 484, 274 + j * 68))
    im.save(OUT / "改前改后.png"); new.save(OUT / "轿厢_1倍.png")
if __name__ == "__main__":
    for w in sys.argv[1:]:
        if w in ("上", "下"): s = up() if w == "上" else down(); fr = [np.array(f.convert("RGB")) for f in s.fr]; pickle.dump((fr, s.log), open(SP + f"t{w}.pkl", "wb")); print(w, len(fr), "帧", round(len(fr) * DT, 1), "秒"); check(w)
        if w == "上动": fr, _ = load("上"); gif(fr[52:-14], OUT / "往上_2到4_2倍.gif", tol=14); video(fr, OUT / "往上_整段.mp4")
        if w == "下动":
            fr, L = load("下"); go = [i for i, l in enumerate(L) if l["view"] == "车" and abs(l["v"]) > .5]; k = next(a for a, b in zip(go, go[1:]) if b - a > 20) + 8
            gif(fr[24:k], OUT / "往下_一_5到3_2倍.gif"); gif(fr[k:], OUT / "往下_二_3到2_2倍.gif"); video(fr, OUT / "往下_整段.mp4")
        if w == "图": stills()
