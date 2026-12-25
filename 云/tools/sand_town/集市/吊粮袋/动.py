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
            if h[0] <= 0: h[1] = (22 + 16 * i) * k                                # 上头那块跳得最高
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
            s.open = toward(s.open, 1., dt / R["reach"]); s.full = max(s.full - .05 * dt, 0.)
            if not s.on and s.at > R["wait"]: s.state = "swap"; s.at = 0.; s.say("钩竿伸出来")
        elif s.state == "swap":
            if s.at >= sum(R[k] for k in ("hook", "in", "turn", "out", "hang")): s.state = "fall"; s.at = 0.; s.full = 1.; s.plug = 1.; s.open = 0.; s.jolt(1.); s.bv += 40; s.say("满的挂上了，往下降")
        elif s.state == "fall":
            T, a = R["fall"], R["fall_ramp"]; u = clamp(s.at, 0, T); top = SPAN / (T - a); f = lambda q: top * (q * q / (2 * a) if q < a else q - a / 2 if q < T - a else (T - a) - (T - q)**2 / (2 * a)); s.rise = SPAN - f(u); s.v = -top * min(u / a, 1, (T - u) / a)
            if s.at >= T: s.rise = 0.; s.v = 0.; s.state = "wait"; s.at = 0.; s.bv += 46; s.jolt(.7); s.say("回到河床")
        s.flow = clamp((dry - s.full) / dt / .30, 0, 1) if s.state == "ride" else .10 * s.open if s.state == "top" and s.full > 0 else 0.
        # 绳子的弹、荡
        heavy = s.weight(); s.load = toward(s.load, heavy, dt * 2.2); f = R["freq"] * (1.5 - .5 * s.load); s.b, s.bv = spring(s.b, s.bv, R["sink"] * (s.load - .62) * (.35 + .65 * (s.y() - 104) / 800), f, R["damp"], dt)
        floor = R["ground"] - 47 - (R["low"] - s.rise)                          # 坐在河床上就不再往下
        if s.b > floor: s.b = floor; s.bv = min(s.bv * -.15, 0)
        L = max(s.y() - R["pulley"][1], 50); w = math.sqrt(R["g"] / L); wind = R["wind"] * math.sin(s.t * .9) * math.sin(s.t * .37 + 1); s.xv += (-(s.x - wind) * w * w - 2 * R["sway_damp"] * w * s.xv) * dt; s.x = clamp(s.x + s.xv * dt, -R["most"], R["most"])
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


if __name__ == "__main__":
    if ARGS[:1] == ["核"]: check()
