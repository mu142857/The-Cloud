#!/usr/bin/env python3
"""粮行吊粮袋会动的样子，不开 Godot。
  python3 -B 动.py 核            只算不画：到顶几秒、停几次还到不到得了、换袋几秒
  python3 -B 动.py 帧 从 到       画第几秒到第几秒的帧（分几次跑，一次别超过一分钟）
  python3 -B 动.py 拼            把画好的帧拼成 gif 和 mp4
Sack 是要搬进游戏的那一份，只算数；Play 是这段戏里她怎么走、什么时候捂。数在 手感.json。"""
import json, math, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; R = json.loads((HERE / "手感.json").read_text()); ARGS = sys.argv[1:]; DT = 1 / 60
sys.path.insert(0, str(HERE.parents[1] / "街影")); import 风      # 和 云/planets/scripts/wind.gd 是同一套算法
SPAN = R["low"] - R["top"]
clamp = lambda v, a, b: max(a, min(b, v)); lerp = lambda a, b, u: a + (b - a) * u
def sm(a, b, v): t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def spring(x, v, to, freq, damp, dt): w = math.tau * freq; v += ((to - x) * w * w - 2 * damp * w * v) * dt; return x + v * dt, v
def toward(v, to, by): return min(v + by, to) if v < to else max(v - by, to)


def left(rise):
    """升了多高 → 袋子还剩几成。只看高度，不看时间：停多少次都一样，漏空以前一定到得了顶。"""
    u = clamp(rise / R["span"], 0, 1); return 1 - (R["lin"] * u + (1 - R["lin"]) * u * u)


class Sack:
    """一袋粮。state：wait 停在河床 / ride 有人骑着 / top 到顶了 / swap 换袋 / fall 降回去"""
    def __init__(s):
        s.state = "wait"; s.rise = 0.; s.v = 0.; s.full = 1.; s.plug = 1.; s.open = 0.; s.on = False; s.t = 0.; s.at = 0.; s.hold = False
        s.b = s.bv = 0.; s.x = s.xv = 0.; s.load = .62; s.tip = s.tipv = 0.; s.net = s.netv = 0.; s.nx = s.nxv = 0.; s.hop = [[0., 0.] for _ in range(3)]; s.wheel = 0.; s.wheelv = 0.
        s.lean = s.leanv = 0.; s.dip = s.dipv = 0.; s.flow = 0.; s.said = []
    def y(s): return R["low"] - s.rise + s.b                                   # 绳结在哪
    def sx(s): return R["rope"] + s.x
    def say(s, w): s.said.append((round(s.t, 2), w))
    def jolt(s, k):
        s.tipv += 26 * k
        for i, h in enumerate(s.hop):
            if h[0] <= 0: h[1] = (16 + 9 * i) * k                                # 上头那块跳得最高
    def enter(s, vx, vy):
        s.on = True; s.state = "ride"; s.at = 0.; s.bv += vy * R["land"]; s.xv += vx * .30; s.jolt(.8); s.say("骑上")
    def let_go(s, kick=0.):
        """哪儿都能松手：跳走、摔下去、被提走。袋子没人了自己接着漏、接着升，到顶换满的。"""
        s.on = False; s.hold = False; s.bv -= 60; s.xv -= kick * .22; s.jolt(.5); s.say("松手"); s.at = 0. if s.state == "top" else s.at
    def step(s, dt=DT):
        s.t += dt; s.at += dt; was = s.rise; dry = s.full
        if s.state == "ride":
            if s.plug and s.at > R["plug"]: s.plug = 0.; s.say("塞子挤掉，开始漏")
            s.open = toward(s.open, 0. if s.hold or s.plug else 1., dt / R["reach"]); want = (R["v0"] + (R["v1"] - R["v0"]) * (1 - s.full)**R["bend"]) * s.open
            s.v = toward(s.v, want, (R["go"] if want > s.v else R["stop"]) * dt); s.rise += s.v * dt; s.full = min(s.full, left(s.rise))
            if s.rise >= SPAN: s.rise = SPAN; s.bv += s.v * R["bump"]; s.xv += 9; s.jolt(1.3); s.v = 0.; s.state = "top"; s.at = 0.; s.say("短木撞上滑轮")
        elif s.state == "top":
            s.open = toward(s.open, 1., dt / R["reach"]); s.full = max(s.full - .22 * dt, 0.)
            if not s.on and s.at > R["wait"]: s.state = "swap"; s.at = 0.; s.say("钩竿伸出来")
        elif s.state == "swap":
            if s.at >= sum(R[k] for k in ("hook", "in", "turn", "out", "hang")): s.state = "fall"; s.at = 0.; s.full = 1.; s.plug = 1.; s.open = 0.; s.jolt(1.); s.bv += 40; s.say("满的挂上了，往下降")
        elif s.state == "fall":
            T, a = R["fall"], R["fall_ramp"]; u = clamp(s.at, 0, T); top = SPAN / (T - a); f = lambda q: top * (q * q / (2 * a) if q < a else q - a / 2 if q < T - a else (T - a) - (T - q)**2 / (2 * a)); s.rise = SPAN - f(u); s.v = -top * min(u / a, 1, (T - u) / a)
            if s.at >= T: s.rise = 0.; s.v = 0.; s.state = "wait"; s.at = 0.; s.bv += 46; s.jolt(.7); s.say("回到河床")
        s.flow = clamp((dry - s.full) / dt / .30, 0, 1) if s.state == "ride" else .5 * s.open if s.state == "top" and s.full > 0 else 0.
        # 绳子的弹、荡
        heavy = s.weight(); s.load = toward(s.load, heavy, dt * 2.2); f = R["freq"] * (1.5 - .5 * s.load); s.b, s.bv = spring(s.b, s.bv, R["sink"] * (s.load - .62) * (.35 + .65 * (s.y() - 104) / 800), f, R["damp"], dt)
        floor = R["ground"] - 47 - (R["low"] - s.rise)                          # 坐在河床上就不再往下
        if s.b > floor: s.b = floor; s.bv = min(s.bv * -.15, 0)
        L = max(s.y() - R["pulley"][1], 50); w = math.sqrt(R["g"] / L); wind = R["wind"] * (.3 * math.sin(s.t * .9) + 1.2 * 风.阵(s.t, R["rope"])); s.xv += (-(s.x - wind) * w * w - 2 * R["sway_damp"] * w * s.xv) * dt; s.x = clamp(s.x + s.xv * dt, -R["most"], R["most"])
        # 架子、大轮、土坯兜、压绳的土坯
        s.tip, s.tipv = spring(s.tip, s.tipv, R["tip"] * s.load, 4.5, .18, dt); s.wheel += (s.rise - was) + 0.; s.net, s.netv = spring(s.net, s.netv, -2.2 * (s.load - .62) + (s.rise - was) / dt * -.004, 1.7, .14, dt); s.nx, s.nxv = spring(s.nx, s.nxv, -.010 * s.v, .8, .10, dt)
        for h in s.hop:
            if h[1] or h[0]: h[1] -= R["hop_g"] * dt; h[0] += h[1] * dt
            if h[0] <= 0: h[0] = 0.; h[1] = -h[1] * .3 if h[1] < -14 else 0.
        # 她：身子慢半拍。lean 往哪边歪几像素，dip 往下坐几像素
        s.lean, s.leanv = spring(s.lean, s.leanv, 0., R["lag"], R["lag_damp"], dt); s.leanv -= s.xv * dt * 7; s.lean = clamp(s.lean, -R["lean_most"], R["lean_most"])
        s.dip, s.dipv = spring(s.dip, s.dipv, 0., 2.6, .26, dt); s.dipv += (s.bv * 5 - (s.v - getattr(s, "pv", 0.)) / dt * -.10) * dt; s.pv = s.v; s.dip = clamp(s.dip, -3, 5)
    def weight(s): return (.62 * s.full if s.state != "swap" else 0.) + .38 * s.on
    def tight(s): return clamp(s.load * 1.25, 0, 1)                             # 后拽绳绷几成


PHASE = 9.6                                                                    # 飞碟这一趟从哪儿飞起，让她正好碰上
class Play:
    """她：从旧货滩走过来（鸽子飞走）、跳上去、到街面底下捂住等灯过去、松开、到顶跳上房顶，看着换袋。"""
    def __init__(s): s.k = Sack(); s.t = 0.; s.x = 9072.; s.y = s.road(9072); s.vx = s.vy = 0.; s.where = "ground"; s.face = 1; s.off = s.held = s.free = s.seen = None
    @staticmethod
    def road(x): return 958 - (x - 9090) * 10 / 210
    def drone(s):
        """粮行街那只飞碟：9040～9420，一趟 14.5 秒"""
        a, b, v, e, h = 9040, 9420, 75., 1.2, 1.; leg = (b - a) / v + e; T = 2 * (leg + h); t = (s.t + PHASE) % T; go = t < leg + h; u = min((t if go else t - leg - h) / leg, 1); q = e / leg
        z = lambda w: w * w / (2 * q) if w < q else w - q / 2
        d = z(u) / (1 - q) if u < q else (u - q / 2) / (1 - q) if u <= 1 - q else 1 - (1 - u)**2 / (2 * q) / (1 - q); return (a + (b - a) * d, 1) if go else (b - (b - a) * d, -1)
    def step(s, dt=DT):
        s.t += dt; k = s.k
        if s.where == "ground":
            s.vx = toward(s.vx, 92., 500 * dt); s.x += s.vx * dt; s.y = s.road(s.x)
            if s.x >= 9158: s.where = "jump"; s.vy = -310.; s.vx = 66.
        elif s.where == "jump":
            s.vy += 980 * dt; s.x += s.vx * dt; s.y += s.vy * dt
            if s.vy > 0 and s.y >= k.y() - 1: s.where = "on"; k.enter(s.vx, s.vy)
        elif s.where == "on":
            dx, way = s.drone()
            if s.held is None: k.hold = k.state == "ride" and k.y() - k.v * .30 < 374
            elif k.hold: k.hold = not (dx > 9284 and way > 0)
            if k.hold and s.held is None: s.held = s.t; s.seen = round(dx)
            if s.held and not k.hold and not s.free: s.free = s.t
            if k.state == "top" and k.at > .75: s.where = "hop"; s.face = -1; s.x, s.y = k.sx() - 15, k.y() + 10; s.vx, s.vy = -118., -235.; s.off = s.t; k.let_go(s.vx)
        elif s.where == "hop":
            s.vy += 980 * dt; s.x += s.vx * dt; s.y += s.vy * dt
            if s.vy > 0 and s.y >= 170: s.y = 170.; s.where = "roof"
        elif s.where == "roof":
            s.vx = toward(s.vx, -70. if s.x > 9112 else 0., 420 * dt); s.x += s.vx * dt
            if s.vx == 0: s.face = 1
        k.step(dt)
    def lit(s):
        dx, _ = s.drone(); y = s.k.y(); return s.where == "on" and abs(dx - R["rope"]) < 74 and 166 < y < 368


def check():
    p = Play(); lit = 0.
    while p.t < 40 and not (p.off and p.k.state == "wait"): p.step(); lit += DT * p.lit()
    print("这段戏：", *p.k.said, sep="\n  "); print("捂住的时候飞碟在", p.seen); print("被灯照到", round(lit, 2), "秒；换袋到回河床", round(p.t - p.off, 2), "秒；捂住从", round(p.held, 2), "到", round(p.free, 2))
    for n, holds in (("一口气", []), ("停一次", [(2, 5)]), ("停十次", [(1 + i, 1.5 + i) for i in range(10)]), ("一下一下点", [(.6 + i * .3, .75 + i * .3) for i in range(80)])):
        k = Sack(); k.enter(0, 90); vs = []; low = 1
        while k.state == "ride" and k.t < 90: k.hold = any(a < k.t < b for a, b in holds); k.step(); vs.append(k.v)
        print(f"{n}：到顶 {k.t:.1f} 秒，到顶时还剩 {k.full:.2f}，最快 {max(vs):.0f}")
    k = Sack(); k.enter(0, 90); [k.step() for _ in range(180)]; k.hold = True; ys = []
    for i in range(300): k.step(); ys.append(k.y())
    print("捂住以后：多久停稳", next(i for i in range(300) if max(ys[i:]) - min(ys[i:]) < 1.) / 60, "秒，多滑了", round(ys[0] - ys[-1], 1), "，停着时粮一粒不少", k.flow == 0)
    for at in (.2, 2., 4., 5.5):                                              # 半路松手：袋子自己上去、换满的、回来
        k = Sack(); k.enter(0, 90)
        while k.t < at: k.step()
        k.let_go(100)
        while k.state != "wait" and k.t < 60: k.step()
        print(f"第 {at} 秒松手：{k.t - at:.1f} 秒以后河床上又有满的")


# ================================================================ 画
WORK = Path(os.environ.get("SACK_WORK", "/tmp/sack_work")); FPS = 25; CX = 8976; OUT = HERE.parents[3] / "art/sand_town/集市/吊粮袋/动图"
def load_art():
    """画.py 和 lift_sim.py（穿大衣的她）"""
    global P_, M, KX, KY
    sys.argv = ["x"]; sys.path.insert(0, str(HERE)); import importlib.util as U
    q = U.spec_from_file_location("sack_art", HERE / "画.py"); P_ = U.module_from_spec(q); q.loader.exec_module(P_); os.chdir(P_.STEAM); sys.path.insert(0, str(P_.STEAM / "tools")); import lift_sim as M


_G = None
def base(cy):
    """镜头在 cy 的真画面，拆成（世界，最前面那层）。算过的存起来。"""
    global _G
    f, g = WORK / f"底_{cy}.png", WORK / f"前_{cy}.png"
    if not g.exists():
        if _G is None:
            sys.argv = ["t", "屏", str(CX), str(cy), "x", "--newlook", "--时段", "afternoon"]; keep = {}; real = Image.open
            def once(p, *a):
                if str(p) not in keep: keep[str(p)] = real(p); keep[str(p)].load()
                return keep[str(p)]
            src = (P_.STEAM / "tools/town_map.py").read_text().replace('if SHOT: wides(im, [["最前"', 'if False: wides(im, [["最前"'); _G = {"__name__": "m", "__file__": str(P_.STEAM / "tools/town_map.py")}; exec(compile(src, "town_map", "exec"), _G); _G["J"]["wide"] = [w for w in _G["J"]["wide"] if w["layer"] not in P_.GONE]
            class Lib:                                                         # 只在拼底图的时候记住开过的图
                def __getattr__(s, k): return once if k == "open" else getattr(Image, k)
            _G["Image"] = Lib()
        _G["CAM"] = [CX, cy]; _G["X0"], _G["Y0"], _G["W"], _G["H"] = CX, cy, 480, 270; _G["whole"](False).save(f, compress_level=1); im = Image.new("RGBA", (480, 270)); [_G["wides"](im, [["最前", k]], False) for k in (0, 1)]; im.save(g, compress_level=1)
    return Image.open(f).convert("RGBA"), Image.open(g).convert("RGBA")


def curve(a, b, u): return [tuple(lerp(p, q, u) for p, q in zip(m, n)) for m, n in zip(a, b)]
def her_on(k, reach, bagw, hole, only=("后", "身", "前")):
    """骑着的她（现画的，等 octo-anim 的）。身子慢半拍：越往上歪得越多；袋子空了往下滑。"""
    X, y = k.sx(), k.y(); X_, w = round(X), bagw; seat = y + R["slide"] * (1 - k.full)**2 + k.dip * .6; Pad, tube = P_.Pad, P_.tube; back, front = Pad(X_ - 70, round(y) - 95, 140, 150), Pad(X_ - 70, round(y) - 95, 140, 150)
    d = k.dip; kick = k.xv * .12
    for s in (-1, 1) if "后" in only else (): tube(back, (X + s * 6, seat - 3), (X + s * (w + 5), seat - 4), (X + s * (w + 6) - kick, seat + 12), (X + s * (w - 3) - kick, seat + 24 + d * .5), False)
    g = M.Coat().body(int(k.t / .2) % 6)[:54]; z = (g[..., 3] > 127) & ("身" in only); o = 0; x0, y0 = X_ + P_.SIT - 38, round(seat) + 11 - 66
    for j in range(54):                                                       # 一行一行挪：屁股不动，帽子歪得最多
        if not z[j].any(): continue
        o = round(k.lean * ((54 - j) / 54)**1.2); c = np.nonzero(z[j])[0]; row = y0 + j - front.y0
        if 0 <= row < front.h: front.a[row, c + x0 + o - front.x0] = g[j, c]
    if "前" not in only: return back, front, seat, o
    rest = [(X - 7, seat - 2), (X - w - 3, seat - 2), (X - w - kick, seat + 10), (X - w * .72, seat + 20 + d * .5)]; cover = [(X - 7, seat - 2), (X - w - 8, seat), (X - w - 7, hole[1] - 6), (hole[0] + 1, hole[1])]
    u = sm(0, 1, reach); c = curve(rest, cover, u); c[3] = (c[3][0] - 5 * math.sin(u * math.pi), c[3][1]); tube(front, *c, True, 3.2, lerp(1., 1.9, u))
    tube(front, (X + 4, seat - 2), (X + w * .8, seat - 2), (X + w + 1 - kick * .6, seat + 8), (X + w * .66 - kick * .6, seat + 17 + d * .5), True); return back, front, seat, o


def rope_to(P, x0, y0, x1, y1, turn, hum):
    """从滑轮到绳结：荡开就斜着，绷得紧还会轻轻颤。"""
    for r in range(P.h):
        Y = P.y0 + r
        if not y0 <= Y <= y1: continue
        u = (Y - y0) / max(y1 - y0, 1); x = round(lerp(x0, x1, u) + hum * math.sin(u * math.pi)) - P.x0
        for q, v in ((-1, .30), (0, .56), (1, .80)):
            f = ((Y + turn + (q + 1) * 1.4) % 6) / 6
            if 0 <= x + q < P.w: P.a[r, x + q] = (*P_.ROPE[int(clamp(v - .16 * (f < .34), 0, .95) * 12)], 255)


class Film:
    """从头走到第几秒，沿路记下漏在半空的粮、地上的一摊、鸽子。"""
    def __init__(s):
        s.p = Play(); s.cy = 716.; s.air = []; s.pile = .30; s.pop = None; s.reach = 0.; s.coat = M.Coat(); s.coat.face = 1; s.puff = []; s.rng = np.random.RandomState(3); s.fell = 0
        s.birds = [dict(x=9178, f=0, ph=0., out=None, back=None), dict(x=9166, f=0, ph=.7, out=None, back=None), dict(x=9222, f=1, ph=.4, out=None, back=None)]
    def ground(s, x): return Play.road(x)
    def step(s):
        p, k = s.p, s.p.k; plug, st = k.plug, k.state; p.step(); s.reach = toward(s.reach, 1. if k.hold else 0., DT / R["reach"]); h = P_hole(k); t = p.t
        if plug and not k.plug: s.pop = [k.sx() + h[0], k.y() + h[1], -46., -70.]
        if s.pop:
            s.pop[3] += 980 * DT; s.pop[0] += s.pop[2] * DT; s.pop[1] += s.pop[3] * DT; g = s.ground(s.pop[0]) + 1
            if s.pop[1] > g: s.pop[1] = g; s.pop[2] = s.pop[3] = 0.
            if k.state == "fall": s.pop = None
        if k.flow > .02: s.air.append([t, k.sx() + h[0], k.y() + h[1] + 1, -k.v * .55, k.flow, k.xv * .4])
        keep = []
        for a in s.air:
            x, y = drop(a, t)
            if y >= s.ground(x) + 1:
                s.pile = min(s.pile + a[4] * DT * .30, 1.); s.fell += 1
                if s.fell % 5 == 0: s.puff.append([x, y - 5, s.rng.uniform(-38, 38), s.rng.uniform(-70, -25), t])
            else: keep.append(a)
        s.air = keep
        for q in s.puff: q[3] += 600 * DT; q[0] += q[2] * DT; q[1] += q[3] * DT
        s.puff = [q for q in s.puff if q[1] < s.ground(q[0]) + 2]
        for b in s.birds:
            if b["out"] is None and p.where in ("ground", "jump", "on") and abs(p.x - b["x"]) < 62 and k.rise < 60: b["out"] = t + b["ph"] * .18
            if b["out"] and b["back"] is None and t > b["out"] + 2.6 and k.state == "wait" and p.off: b["back"] = t + .35 + b["ph"]
        eat = sum(b["back"] is not None and t > b["back"] + 1.6 or b["out"] is None for b in s.birds); s.pile = max(s.pile - eat * .014 * DT, .04)
        if p.where != "on":
            up = p.where in ("jump", "hop"); s.coat.face = p.face; s.coat.step(DT, p.x, p.y, 0 if up else p.vx, not up, (lambda q: 170.) if p.where in ("hop", "roof") else s.ground)
        want = clamp((k.y() if p.where == "on" else p.y - 47 if p.where in ("ground", "jump") else 172) - 205 + 17 * sm(560, 900, p.y if p.where != "on" else k.y()), 26, 716)
        if k.state in ("fall", "wait") and p.off: want = clamp(k.y() - 150, 26, 716) if k.state == "wait" or k.at > .30 else 26
        s.cy += (want - s.cy) * (1 - math.exp(-DT / (.30 if not p.off else .16)))
    # ---- 一帧
    def draw(s):
        p, k, t = s.p, s.p.k, s.p.t; cy = round(s.cy); im, near = base(cy); put = lambda P: P_.paste(im, P, CX, cy); X, y = k.sx(), k.y(); dip = round(k.tip); pull = (9200, 104 + dip)
        if cy < 330:
            tip, bagat, squash = pole_at(k); put(P_.pole(tip)); put(P_.machine(y, rise=k.rise, net_y=P_.net_top(R["low"] - k.rise) + k.net * 1.0, nx=k.nx, dip=dip, slack=R["slack"] * (1 - k.tight()), hop=[h[0] for h in k.hop]))
        if cy < 330: dx, way = p.drone(); before = Play.drone(type("T", (), {"t": t - .1})()); v = clamp((dx - before[0]) * 10, -80, 80); im = P_.drone(im, CX, cy, dx, way, t, v / 75, R["rope"]); put = lambda P: P_.paste(im, P, CX, cy)
        a = np.array(im.convert("RGB")).astype(float)
        if cy > 640:                                                          # 袋子落在地上的影子：越高越淡
            YY, XX = np.mgrid[cy:cy + 270, CX:CX + 480]; e = ((XX - X - 5 - (YY - 960) * .8) / 19)**2 + ((YY - 960) / 4.2)**2; f = clamp(1 - k.rise / 160, 0, 1); a[e < 1] *= 1 - np.array([.20, .26, .26]) * f; a[e < .45] *= 1 - np.array([.08, .10, .10]) * f; im = Image.fromarray(a.astype(np.uint8)).convert("RGBA"); put = lambda P: P_.paste(im, P, CX, cy)
            G = P_.Pad(9140, 930, 130, 40); hw, hh = 8 + 11 * s.pile**.5, 1.5 + 7.5 * s.pile**.6; d = (G.X - 9187) / hw; base_ = s.ground(G.X) + 3; m = (np.abs(d) < 1) & (G.Y >= base_ - hh * np.clip(1 - np.abs(d), 0, 1)**.8) & (G.Y <= base_); q = .50 + .20 * (P_.N(G.X, G.Y, 3, 2, 61) - .5) - .18 * d; G.tone(m, np.clip(q + .3 * (m & ~np.roll(m, 1, 0)), .05, .95), P_.RICE); [G.put((G.X == 9187 + i) & (G.Y == 955 + j), P_.RICE[c]) for i, j, c in ((-20, 3, 3), (-24, 2, 5), (17, 2, 4), (22, 1, 5), (13, 3, 3))]; put(G)
            for b in s.birds: q = bird(b, t, s.ground); q and put(q)
        off = p.where != "on"; bagat, squash = (pole_at(k)[1:] if k.state == "swap" else ((X, y), 1.)); full = 1. if k.state == "swap" and k.at > R["hook"] + R["in"] + R["turn"] / 2 else k.full
        B, hole, _ = P_.bag(0, full, plug=bool(k.plug) or k.state == "swap" and full == 1.); W = float(np.abs(np.nonzero(B.a[26, :, 3])[0] - 36).max()); h = (hole[0] - P_.X, hole[1]); B.x0 += round(bagat[0]) - P_.X; B.y0 += round(bagat[1]); hole = (X + h[0], y + h[1])
        if squash < 1:
            n = max(round(72 * squash), 8); g = np.array(Image.fromarray(B.a).resize((n, B.h), 0)); C = P_.Pad(round(bagat[0]) - n // 2, B.y0, n, B.h); C.a[:] = g; B = C
            if squash < .62: a_, b_, c_, d_ = P_.WINDOW; B.cut((B.X < a_) | (B.X > b_) | (B.Y < c_ - 2) | (B.Y > d_))
        if not off: b, f, seat, o = her_on(k, s.reach, W, hole); put(b)
        put(B); Rp = P_.Pad(CX, cy, 480, 270); end = y - 3 if k.state != "swap" else R["top"] - 6; ex = X if k.state != "swap" else 9200; hum = .9 * k.tight() * math.sin(t * 46) * clamp(abs(k.bv) / 30, 0, 1); rope_to(Rp, *pull, ex, end, k.wheel, hum)
        ky = end - 57; kx = lerp(pull[0], ex, (ky - pull[1]) / max(end - pull[1], 1)); m = (np.abs(Rp.X - round(kx)) <= 4.5) & (np.abs(Rp.Y - round(max(ky, pull[1] + 8))) <= 1.6); Rp.tone(m, np.clip(.44 + .05 * (Rp.X - kx) - .12 * (Rp.Y - ky), .15, .9), P_.WOOD)      # 绳上绑死的短木：到顶时顶住滑轮
        if k.state == "swap": Rp.line([(9200, round(end)), (9202, round(end) + 3), (9200, round(end) + 5), (9198, round(end) + 3)], tuple(int(v) for v in P_.WOOD[2]), 2)
        S = P_.Pad(CX, cy, 480, 270); grains(S, s.air, t); put(S); not off and put(f); put(Rp)
        for q in s.puff: S = P_.Pad(round(q[0]), round(q[1]), 1, 1); S.a[0, 0] = (*P_.RICE[5], 255); put(S)
        if s.pop: S = P_.Pad(round(s.pop[0]) - 3, round(s.pop[1]) - 3, 7, 7); S.tone(np.hypot(S.X - round(s.pop[0]), (S.Y - round(s.pop[1])) * 1.3) < 2.8, np.clip(.60 - .09 * (S.Y - s.pop[1]), .2, .9), P_.A.CLOTH); put(S)
        if not off: H = P_.Pad(round(X) - 30, round(seat) - 40, 60, 40); hug(H, X, seat); put(H)
        else: Q = M.H.Paper(CX, cy); s.coat.paint(Q, p.x, p.y, p.vx, p.vy, p.where not in ("jump", "hop")); im.alpha_composite(Image.fromarray(np.dstack([Q.a, Q.ok.astype(np.uint8) * 255])))
        im.alpha_composite(near); return im.convert("RGB")


def hug(P, X, y): P_.tube(P, (X - 14, y - 13), (X - 7, y - 9), (X + 5, y - 11), (X + 3, y - 17), True, 2.6, 2.0); P_.tube(P, (X + 3, y - 17), (X + 1, y - 20), (X - 4, y - 19), (X - 3, y - 23), True, 2.0, 1.0)
_holes = {}
def P_hole(k):
    q = round(k.full * 40)
    if q not in _holes: h = P_.bag(0, max(q / 40, .001))[1]; _holes[q] = (h[0] - P_.X, h[1])
    return _holes[q]


def drop(a, t):
    """一粒粮现在在哪：离开洞口时带着袋子的速度，越落越快，快到一秒 460 就不再快"""
    u = t - a[0]; v0, top = a[3], 460.; c = (top - v0) / 980; return a[1] + a[5] * min(u, .5), a[2] + (v0 * u + 490 * u * u if u < c else v0 * c + 490 * c * c + top * (u - c))


def grains(S, air, t):
    """连着漏的画成一条不断的细流；捂住了，断的那头跟着落下去。离洞越远越细。"""
    last = None
    for a in reversed(air):
        x, y = drop(a, t); x += .8 * math.sin(y * .035)
        if last and last[2] - a[0] < DT * 1.6:
            n = max(math.ceil(abs(y - last[1])) * 2, 1)
            for i in range(n + 1):
                yy = lerp(last[1], y, i / n); w = lerp(1., 3., clamp(a[4], 0, 1)) * lerp(1., .55, clamp((yy - a[2]) / 300, 0, 1)); q = round(lerp(last[0], x, i / n) - w / 2) - S.x0; r = round(yy) - S.y0
                if 0 <= r < S.h:
                    for c in range(max(round(w), 1)):
                        if 0 <= q + c < S.w: S.a[r, q + c] = (*P_.RICE[int(clamp((.62 if round(w) < 2 else .40 + .24 * c) + .07 * math.sin(yy * .045 - t * 9), 0, .97) * 8)], 255)
        last = (x, y, a[0])


def pole_at(k):
    """换袋的时候竿梢在哪、袋子挂在哪、挤成几成宽"""
    rest, neck, room = (9187, 203), (9200, R["top"] - 4), (9139, 199); a, b, c, d, e = (R[q] for q in ("hook", "in", "turn", "out", "hang")); t = k.at; way = lambda p, q, u: (lerp(p[0], q[0], u), lerp(p[1], q[1], u) + 7 * math.sin(u * math.pi))
    if k.state == "fall" and t < .28: q = way(neck, rest, sm(0, .28, t)); return q, (9200, 0), 1.
    if k.state != "swap": return None, (9200, 0), 1.
    if t < a: return way(rest, neck, sm(0, a, t)), (9200, k.y()), 1.
    if t < a + b: u = sm(0, b, t - a) ** 1.2; q = way(neck, room, u); return q, (q[0], q[1] + 4), 1 - .45 * sm(.55, .95, u)
    if t < a + b + c: return (room[0] - 4, room[1] + 2), (room[0], room[1] + 4), .0 + .4
    if t < a + b + c + d: u = sm(0, d, t - a - b - c); q = way(room, neck, u); return q, (q[0], q[1] + 4), .5 + .5 * sm(.12, .5, u) + .08 * math.sin(sm(.4, 1, u) * math.pi)
    return neck, (9200, k.y()), 1.


_birds = None
def bird(b, t, ground):
    global _birds
    if _birds is None: T = json.loads((P_.STEAM / "data/maps/touch_lianggou.json").read_text()); S = np.array(Image.open(P_.STEAM / T["pic"].removeprefix('res://planets/')).convert("RGBA")); _birds = [[(S[c[1]:c[1] + c[3], c[0]:c[0] + c[2]], c[4], c[5]) for c in T["pics"][f"鸽_醒{i}"]["cells"]] for i in range(3)]
    i = round(b["ph"] * 3) % 3; x, y, flip = b["x"], ground(b["x"]) + 3, b["f"]; n = int((t + b["ph"]) * 10)
    fly = None
    if b["back"] is not None: u = (t - b["back"]) / 1.6; fly = None if u >= 1 else 1 - u if u > 0 else 2
    elif b["out"] and t > b["out"]: fly = (t - b["out"]) / 2.2
    if fly is not None:
        if fly >= 1: return None
        e = fly * (.45 + .55 * fly); k = 4 if fly < .34 else 8 if fly < .62 else 12 if fly < .86 else 16; f = k + n % (4 if k < 16 else 2); x, y = x - (300 + 60 * b["ph"]) * e, y - (150 + 40 * b["ph"]) * fly**.8; flip = b["back"] is None
    else: q = (t * .8 + b["ph"]) % 1.7; f = (2 + int(q * 10) % 2) if q < 1.0 else n // 4 % 2
    g, ax, ay = _birds[i][f]; g = g[:, ::-1] if flip else g; ax = g.shape[1] - 1 - ax if flip else ax; P = P_.Pad(round(x) - ax, round(y) - ay, g.shape[1], g.shape[0]); P.a[:] = g; return P


def frames(a, b):
    load_art(); WORK.mkdir(parents=True, exist_ok=True); f = Film(); n = 0
    while f.p.t < b:
        if f.p.t * FPS >= n:
            if f.p.t >= a: f.draw().save(WORK / f"{n:04d}.png", compress_level=1)
            n += 1
        f.step()
    print("画到第", n - 1, "帧")


def join(name="全程"):
    OUT.mkdir(parents=True, exist_ok=True); o = OUT / name; ff = ["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(WORK / "%04d.png")]
    subprocess.run(ff + ["-vf", "scale=iw*3:ih*3:flags=neighbor", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", f"{o}.mp4"], check=True)
    subprocess.run(ff + ["-filter_complex", "scale=iw*2:ih*2:flags=neighbor,split[a][b];[a]palettegen=max_colors=255:stats_mode=full[p];[b][p]paletteuse=dither=none", f"{o}.gif"], check=True); print(o)


if __name__ == "__main__":
    if ARGS[:1] == ["核"]: check()
    elif ARGS[:1] == ["帧"]: frames(float(ARGS[1]), float(ARGS[2]))
    elif ARGS[:1] == ["拼"]: join()
