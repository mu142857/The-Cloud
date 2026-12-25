#!/usr/bin/env python3
"""tools/lift_sim.py：吊篮的手感，不开 Godot 先看动图。
  python3 -B tools/lift_sim.py 没水 出.gif              大喝水的还在：筐停在上头，人踩进去坠一下又咬住（lift.gd 的 _stuck）
  python3 -B tools/lift_sim.py 运货|坐到头|跳晚了|追着跳 出.gif     出动图，旁边再出一份 60 帧的 mp4
  python3 -B tools/lift_sim.py 静图 出.png [筐离齐平多远]      原大，旁边再出 4 倍
  python3 -B tools/lift_sim.py 别处 出.png 背景.png x y     示例那只放在集市粮行房顶上的样子，背景用 town_map.py 屏 x y 出
  python3 -B tools/lift_sim.py 查                            不出图：绳长和轮子对不对得上、停在哪、弹几下停、乱来会不会炸
Lift 和 scripts/lift.gd 一一对应，改一边要改另一边。数全在 data/lift.json。草席兜用 hang_sim.py 的吊桥（绳子绷着、人是压在上面的重物）。
人的走和跳照 player.gd 的数（hang_sim.py 的 Her）；穿大衣的主角只拿它的一格图，触手是这里现画的，只给动图用。"""
import json, math, random, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
import lift_paint as Q
from lift_paint import H, rnd
sys.path.insert(0, str(Q.ROOT.parent / "云/tools/sand_town/街影")); import 风      # 和 scripts/wind.gd 是同一套算法
clamp, lerp, spring = H.clamp, H.lerp, H.spring
BOOK = json.loads((Q.ROOT / "data/lift.json").read_text()); R = BOOK["rules"]
DT = 1 / 60


def place(n):
    """places 里的一项。like / move / null 的意思和 lift.gd 的 place_of() 一样。"""
    own = BOOK["places"][n]; out = place(own["like"]) if "like" in own else {"move": [0, 0]}
    for k, v in own.items(): out.pop(k, None) if v is None else out.__setitem__(k, v)
    return out


class Lift:
    """s 放出去多长绳；b 筐在绳头上弹了几像素（往下为正）；x 往旁边荡几像素；a 歪几像素。
    筐在绳子底下像挂在弹簧上：绳头怎么加速，筐就晚半拍跟上，所以起步往下坠一点、到头冲过一点再弹回来，都不用另外写。"""
    TOP, BOTTOM = 0, 1
    def __init__(s, L, at=None):
        s.L, s.long = L, float(L["long"]); s.side = {"top": 0, "bottom": 1}[at or L["start"]]; s.s = s.long * s.side; s.v = 0.; s.wait = R["stay"][s.side]; s.warn = 0.; s.goal = s.side; s.called = False
        s.load = 0.; s.b, s.bv = 0., 0.; s.x, s.xv = 0., 0.; s.a, s.av = 0., 0.; s.bend, s.bendv = 0., 0.; s.lever = 0.; s.slack = R["slack"]; s.hum = 0.; s.jx, s.jv = 0., 0.; s.t = 0.; s.rx = 0.; s.on = False
        s.daze = 0.; s.crushed = 0; s.cargo = 0; s.seen = (True, False); s.held = False; s.bell, s.bellv = 0., 0.; s.tug = 0.; s.near = 0; s.dry = False; s.in_t = 0.; s.loud = {}; s.heard = []; s.grains = []; s.rng = random.Random(8); s.pull = 1.
    # 现在在哪
    def soft(s): return 1 + s.s / R["len"]
    def rest(s): return R["sink"] * s.load * s.soft()
    def floor(s): return s.L["floor"] + s.s + s.b
    def mid(s): return s.L["x"] + s.x
    def moving(s): return s.v != 0
    def going(s): return s.wait <= 0
    # 声音：一下子的记下来，循环的只报现在该多响
    def say(s, n, k=1.): s.heard.append((round(s.t, 2), n, round(k, 2)))
    # ---- 人
    def enter(s, rx, vx, vy):
        """落进来。vy 落下来多快，vx 横着多快。"""
        off = abs(rx) > R["edge"]; hard = vy > R["hard"]; s.on = True; s.load = 1.
        if off or hard: s.daze = R["daze"]; s.xv += R["shove"] * (1 if rx > 0 else -1); s.av += 60 * (1 if rx > 0 else -1); s.say("站不住")      # 跳歪了、砸狠了
        if hard and not s.crushed: s.crushed = 1; s.say("瓜砸烂")
        s.rx = clamp(rx, -R["room"], R["room"]); s.bv += (vy - s.fast()) * R["land"]; s.xv += vx * R["push"]; s.say("砸进筐", clamp(vy / 420, .2, 1)); s.dry or s.say("绷紧", clamp(vy / 420, .2, .8)); s.jolt(vy * .5)
    def leave(s, jump, vx):
        """蹬出去：筐被往下、往后推一把，人一走筐又弹上来。"""
        s.on = False; s.load = 0.; s.bv += jump * R["kick"]; s.xv -= vx * R["push"]; s.say("蹬出去"); s.jolt(jump * .4)
    def bump(s, vx): s.xv += vx * R["push"]; s.say("撞上筐帮", clamp(abs(vx) / 150, .2, 1))
    def walk(s, dv): s.xv -= dv * R["walk"]
    def fast(s): return s.v + s.bv
    def jolt(s, k):
        """架子吃了一下：梁头一颤，绑绳里掉灰。"""
        s.bendv += k * .22; s.hum = min(s.hum + abs(k) * R["hum"], R["hum_most"])
        if abs(k) > R["dust"] * .5:
            for x, y in s.L["jolt"]:
                for _ in range(int(clamp(abs(k) / R["dust"], .5, 2.4) * 2)): s.grains.append([x + s.rng.uniform(-5, 5), y + 5, s.rng.uniform(-6, 6), s.rng.uniform(0, 14), s.rng.uniform(.6, 1.2), s.rng.choice(H.DUST)])
    # ---- 每一步
    def step(s, dt):
        s.t += dt; s.daze = max(s.daze - dt, 0); was = s.v; s._engine(dt); acc = (s.v - was) / dt
        # 上下弹
        f = R["freq"] / math.sqrt((1 + R["heavy"] * s.load) * s.soft()); w = f * math.tau; s.bv += (-w * w * (s.b - s.rest()) - 2 * R["damp"] * w * s.bv - acc) * dt; s.b += s.bv * dt
        if abs(s.b - s.rest()) > R["most"]: s.b = s.rest() + math.copysign(R["most"], s.b - s.rest()); s.bv *= .3
        # 荡：绳越长荡得越慢
        w = math.sqrt(R["g"] / (s.L["ring"] + 20 + s.floor() - s.L["ring"] - s.L["rope"][1])); wind = R["wind"] * (.35 * math.sin(s.t * .7) + 1.8 * 风.阵(s.t, 8099)) * w * w; s.xv += (-w * w * s.x - 2 * R["sway_damp"] * w * s.xv + wind) * dt; s.x = clamp(s.x + s.xv * dt, -R["sway_most"], R["sway_most"])
        y0, y1, least = s.L.get("wall", [1, 0, 0])
        if y0 < s.floor() < y1 and s.x < least:                       # 齐平的时候往里荡会磕在码头板上
            if s.xv < -9: s.say("碰到码头", clamp(-s.xv / 60, .1, 1)); s.jolt(s.xv * .3)
            s.x = float(least); s.xv = max(-s.xv * .35, 0.)
        if s.held and abs(s.x) > R["gate"]["hold"]: s.x = math.copysign(R["gate"]["hold"], s.x); s.xv *= -.2      # 夹在两扇帘子中间
        # 铃
        q = R["bell"]
        if s.away() and s.t % q["every"] < dt: s.bellv += q["nudge"] * (1 + s.near)
        s.bell, s.bellv = spring(s.bell, s.bellv, 0., q["freq"], q["damp"], dt); s.bell = clamp(s.bell, -36, 36); s.tug = max(s.tug - dt / .45, 0.)
        # 歪
        s.a, s.av = spring(s.a, s.av, R["lean"] * s.rx / R["room"] * s.load - clamp(s.xv * .03, -1.2, 1.2), R["lean_freq"], R["lean_damp"], dt); s.a = clamp(s.a, -4.6, 4.6)
        # 绳子吃多少劲 → 横着那段垂多少、梁头弯多少
        s.pull = clamp(.55 + .55 * s.load + (s.b - s.rest()) * .11 + .5 * s.lever, .05, 3.); want = max(R["slack"] * math.exp(-R["taut"] * s.pull), .3); s.slack += (want - s.slack) * min(dt * 16, 1); s.bend, s.bendv = spring(s.bend, s.bendv, R["bend"] * (s.pull - .55), R["bend_freq"], R["bend_damp"], dt); s.bend = clamp(s.bend, -1.4, 2.4)
        s.hum *= math.exp(-R["hum_slow"] * dt); s.jx, s.jv = spring(s.jx, s.jv - acc * .004, 0., .8, .08, dt)
        for g in s.grains: g[3] += 260 * dt; g[0] += g[2] * dt; g[1] += g[3] * dt; g[4] -= dt
        s.grains = [g for g in s.grains if g[4] > 0]
        s.loud = {"滑轮": abs(s.v) / 146, "绳子吱呀": clamp(abs(s.xv) / 34 + abs(s.bv) / 60, 0, 1), "接水": s.fill(), "放水": s.water(), "风": clamp(s.s / s.long * 1.3, 0, 1) if s.on else 0.}
    def water(s): return clamp(s.wait / R["stay"][0], 0, 1) if s.side == 0 and s.wait > 0 else 0.
    def fill(s): return 1. if s.side == 1 and s.wait > .35 else 0.
    def _engine(s, dt):
        """水罐这台机器。停着等水 → 刹车抬起、绳子绷直 → 走 → 快到头刹车，最后咬死那一下。"""
        if s.dry: return s._stuck(dt)
        if s.wait > 0:
            s.wait -= dt
            if s.wait <= 0: s.goal = 1 - s.side; s.warn = R["warn"]; s.say("刹车松开"); s.say("绷紧")
            s.lever = max(s.lever - dt / .10, 0.); return
        if s.warn > 0:
            was = s.warn; s.warn -= dt; s.lever = min(s.lever + dt / .30, 1.)
            if was > R["warn"] - .30 >= s.warn: s.jolt(38); s.bv += -10 if s.side else 7      # 刹车一离开鼓，绳子吃上劲：架子吱一声，筐挪一下
            return
        to = s.long * s.goal; way = 1 if to > s.s else -1; left = abs(to - s.s); fast = R["call"] if s.called else 1.; top = R["down" if way > 0 else "up"][int(s.on)] * fast; go = R["go"] * (max(2.2, fast) if s.v * way < 0 else fast)
        s.v += clamp(way * top - s.v, -go * dt, go * dt); most = math.sqrt(2 * R["stop"] * fast * left) + R["bite"]
        if s.v * way > most: s.v = way * most
        s.s += s.v * dt
        if not 0 <= s.s <= s.long and s.v * way < 0: s.s = clamp(s.s, 0., s.long); s.v = 0.; return      # 快到头被叫回去，来不及掉头：到头为止
        if (to - s.s) * way <= 0: s.s = to; k = abs(s.v); s.v = 0.; s.side = s.goal; s.called = False; s.wait = R["stay"][s.side]; s.say("到头一顿"); s.swap(); s.jolt(k * 1.5 * (1 + .5 * s.load)); s.xv += k * .28
    def _stuck(s, dt):
        """没水：人站稳了，刹车给拽滑一下，筐坠几像素又咬住；人走了慢慢收回去。"""
        s.wait = s.warn = 0.; s.in_t = s.in_t + dt if s.on else 0.; to = R["slip"] if s.in_t > R["slip_wait"] else 0.; go = .5 if s.v > 0 else 0.; s.lever += clamp(go - s.lever, -dt / .1, dt / .1)
        if s.s == to: return
        if s.s == 0 and s.v == 0: s.say("绷紧", .8)
        way = 1 if to > s.s else -1; s.v += clamp(way * (60. if way > 0 else 14.) - s.v, -240 * dt, 240 * dt); s.s += s.v * dt
        if (to - s.s) * way > 0: return
        s.s = to
        if way > 0:
            s.say("咬住"); s.jolt(s.v * 1.2); s.xv += s.v * .2
            for (x, y), n in [((q["at"][0], q["at"][1] + 6), 3) for q in s.L["wheels"]] + [((s.L["drum"]["at"][0], s.L["drum"]["at"][1] + 14), 6)]:
                for _ in range(n): s.grains.append([x + s.rng.uniform(-6, 6), y + s.rng.uniform(-3, 3), s.rng.uniform(-6, 6), s.rng.uniform(0, 14), s.rng.uniform(.5, 1.), s.rng.choice(H.DUST)])
        s.v = 0.
    def swap(s):
        """到头换货：上去的是粮，下来的是菜，烂了的也清掉。只在没人看见的那头换；看得见的那头要有人搬（见 设计.md）。"""
        if not s.on and not s.seen[s.side]: s.cargo = 1 - s.side; s.crushed = 0
    def away(s, side=0):
        """能不能叫：她不在筐里，筐没停在这头，也还没被叫过。已经在往这头走的也能叫，催它快点。"""
        return not s.on and not (s.called and s.goal == side) and not (s.side == side and s.s == s.long * side and (s.wait > 0 or s.warn > 0))
    def call(s, side):
        """站在那一头叫它过来。坐着人的不理。"""
        if not s.away(side): return False
        if s.wait > 0: s.wait = 0.; s.warn = R["warn"]; s.say("绷紧")
        elif s.v and s.goal != side: s.jolt(60); s.hum = R["hum_most"]
        s.goal = side; s.called = True; s.say("刹车松开"); s.say("陶铃"); s.bellv += R["bell"]["pull"]; s.tug = 1.; return True
    # ---- 给画图的
    def look(s, **k): q = Q.rest(); q.update(long=s.long, rope=s.s, low=s.s + s.b, swing=s.x, tilt=s.a, slack=s.slack, hum=s.hum, ph=s.t, lever=s.lever, bend=s.bend, jswing=s.jx, water=s.water(), fill=s.fill(), dry=s.L.get("dry") if s.dry else None, goods=s.cargo * 2 + s.crushed, bell=s.bell, tug=R["bell"]["down"] * math.sin(min(s.tug, 1) * math.pi) if s.tug else 0., lit=int(s.near and s.away())); q.update(k); return q
    def catches(s, was, x, y, vy):
        """人的脚从筐口上头穿下来了没有。was = 上一步脚离筐底多高。"""
        return vy > 0 and abs(x - s.mid()) < R["mouth"] and was <= -R["rim"] + 4 and y - s.floor() > -R["rim"]
    def hits(s, x, y): return abs(x - s.mid()) < R["side"] and -R["rim"] + 8 < y - s.floor() < 40


class Wing:
    """接人的草席帘子，一扇，绕着铰转。deg 往下为正。平时弹在平的地方；筐的外形碰到它就把它推开，推到刚好不碰为止，筐过去它自己弹回来。"""
    def __init__(s, hx, y, way, n): s.hx, s.y, s.way, s.n = hx, y, way, n; s.deg = s.v = 0.; s.sign = 1; s.shut = True
    def hit(s, deg, sign, l):
        """帘子转到 deg 度，碰不碰筐。"""
        g = R["gate"]; c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg)) * sign; f, m = l.floor(), l.mid()
        for r in range(9, s.n + 1, 5):
            up = f + g["under"] * (sign > 0) - (s.y + r * n)                                # 这一点比筐底高多少
            if not 0 < up < g["tall"] + g["under"] * (sign > 0): continue
            w = lerp(g["bottom"], g["rim"], min(up / 14, 1)) if up <= R["rim"] else g["cord"] if up < g["tall"] - 10 else g["yoke"] * clamp((g["tall"] - up) / 10, .1, 1)
            if (s.hx + s.way * r * c - m) * -s.way < w: return True
        return False
    def step(s, dt, l, load, kick):
        """load 0～1：人站得离尖多近；kick：砸下来多快。返回这一下是不是刚被筐碰到。"""
        g = R["gate"]; f = l.floor()
        if f + g["under"] < s.y and s.deg > -3: s.sign = 1                                    # 整只筐在上头：来了是往下压
        elif f - g["tall"] > s.y and s.deg < 3: s.sign = -1       # 还歪着的时候不换边：筐还没让出来
        s.v += kick * g["hit"] * 10; was = s.deg; s.deg, s.v = spring(s.deg, s.v, g["man"] * load, g["freq"], g["damp"], dt); need = 0.
        if f - g["tall"] - s.n < s.y < f + g["under"] + s.n:
            need = clamp(was * s.sign, 0., g["most"])             # 从上一刻的角度起：叠着就往外推，不叠就一格格往回收，收到再收就碰上为止
            if s.hit(need, s.sign, l):
                while need < g["most"] and s.hit(need, s.sign, l): need += 1
            else:
                while need > 0 and not s.hit(max(need - 1, 0), s.sign, l): need = max(need - 1, 0)
        new = need > 0 and s.shut; s.shut = need == 0
        if need and s.deg * s.sign < need: s.v = clamp((need * s.sign - s.deg) / dt, -420, 420); s.deg = float(need * s.sign)
        s.deg = clamp(s.deg, -g["most"], g["most"]); return new
    def at(s, x): return s.y + clamp((x - s.hx) * s.way, 0, s.n + 3) * math.tan(math.radians(clamp(s.deg, -45, 45)))


class Mat(H.Bridge):
    """接人的地方：左边两扇帘子（筐从中间过），右边一只固定的小兜（一座没有板的软吊桥）。"""
    def __init__(s, m, host):
        s.m = m; n = 8; pts = [[m["x0"] + (m["x1"] - m["x0"]) * i / n, 0] for i in range(n + 1)]
        for p in pts: p[1] = Q.mat_line(m, p[0])
        super().__init__(dict(x0=m["x0"], x1=m["x1"], planks=[], dangle=[], line=pts), host); s.r = BOOK["mat"]; s.wings = [Wing(m["gate"][0], m["y"], 1, m["long"]), Wing(m["gate"][1], m["y"], -1, m["long"])]
    def gates(s, dt, l, x=None, hit=0.):
        """x：人站在这儿（没站着就 None）。挨着中缝时两扇各担一半，走过去不会一脚高一脚低。"""
        a, b = s.m["gate"]; mid = (a + b) / 2; new = False
        for w, (lo, hi) in zip(s.wings, ((a, mid), (mid, b))):
            k = clamp((x - w.hx) * w.way / w.n, 0, 1) * clamp((mid - x) * w.way / 16 + .5, 0, 1) if x is not None else 0.
            new |= w.step(dt, l, k, hit * k)
        l.held = not all(w.shut for w in s.wings)
        if new: l.say("扫过草席", clamp(abs(l.v) / 150, .2, 1)); l.hum = min(l.hum + .4, R["hum_most"]); [l.grains.append([w.hx + w.way * l.rng.uniform(10, 34), s.m["y"] + l.rng.uniform(-3, 14), l.rng.uniform(-14, 14), l.rng.uniform(-20, 40), l.rng.uniform(.6, 1.2), l.rng.choice([(186, 136, 84), (140, 92, 54), (222, 180, 122)])]) for w in s.wings for _ in range(4)]
    def aside(s, l, x):
        """筐快到帘子这儿了，站在上头的人往哪边让：-1、1，0 = 不用。"""
        g = R["gate"]; f = l.floor(); y = s.m["y"]; a, b = s.m["gate"]
        if not (a - 4 < x < b + 22) or not l.v: return 0
        far = g["early"] * abs(l.v)                               # 提前这么多就让：筐越快让得越早
        if l.v > 0 and not -far - 50 < f - y < g["tall"] or l.v < 0 and not -6 < f - y < g["tall"] + far: return 0
        return -1 if x < l.mid() else 1
    def y(s, x):
        """站在 x 处脚底多高。中缝两边各十几像素从一扇慢慢换到另一扇，不会一脚踏空。"""
        a, b = s.m["gate"]
        if x < a: return float(s.m["y"])
        if x >= s.m["x0"]: return s.line(x) + s.sag(x)
        return lerp(s.wings[0].at(x), s.wings[1].at(x), clamp((x - (a + b) / 2) / 26 + .5, 0, 1))


# ================================================================ 下面只给动图用
class Coat:
    """穿大衣的主角：身子是 hero_small.png 的一格，六条触手现画。踩着的那条钉在地上，落后太远就抬起来往前换一步。"""
    SHEET = np.array(Image.open(Q.HERO).convert("RGBA")); SKIN = [(60, 27, 40), (92, 40, 48), (124, 55, 50), (158, 78, 54), (228, 164, 112)]
    def __init__(s): s.legs = [dict(o=o, far=i % 2 == 0, tip=None, k=1., a=None, b=None) for i, o in enumerate((-9, -5, -1, 2, 6, 10))]; s.face = 1; s.t = 0.; s.walked = 0.; s.squash = 0.
    def frame(s, vx): return 7 + int(s.walked / 7) % 8 if abs(vx) > 8 else int(s.t / .2) % 6
    def body(s, k):
        a = s.SHEET[:, k * 80:k * 80 + 80].copy(); a = a[:, ::-1] if s.face < 0 else a; m = a[..., 3] > 127; c = a[..., :3].astype(float) * np.array([.80, .72, .66]); up, e = m & ~np.roll(m, 1, 0), m & ~np.roll(m, -1, 1); c[up] = c[up] * .35 + np.array([255, 226, 172]) * .65; c[e] = c[e] * .5 + np.array([247, 199, 149]) * .5; a[..., :3] = np.clip(c, 0, 255).astype(np.uint8); a[~m] = 0; return a
    def step(s, dt, x, y, vx, ground, floor):
        s.t += dt; s.walked += abs(vx) * dt; way = 1 if vx > 8 else -1 if vx < -8 else 0; s.squash = max(s.squash - dt / .22, 0)
        for i, l in enumerate(s.legs):
            home = x + l["o"] * 1.5
            if not ground: l["tip"] = None; continue
            if l["tip"] is None: l["tip"] = [home, floor(home)]; l["k"] = 1.
            if l["k"] < 1:
                l["k"] = min(l["k"] + dt / .16, 1); u = l["k"]; u = u * u * (3 - 2 * u); l["b"][0] += vx * dt * .5; bx = lerp(l["a"][0], l["b"][0], u); l["tip"] = [bx, lerp(l["a"][1], floor(l["b"][0]), u) - 5 * math.sin(u * math.pi)]
            elif abs(l["tip"][0] - home) > (15 if way else 7) and sum(q["k"] < 1 for q in s.legs) < 3: l["a"], l["b"], l["k"] = list(l["tip"]), [home + way * 13, 0.], 0.
            else: l["tip"][1] = floor(l["tip"][0])
    def paint(s, P, x, y, vx, vy, ground):
        k = s.frame(vx if ground else 0); drop = rnd(4 * math.sin(s.squash * math.pi)) if s.squash else 0; hem = y - 15 + drop; tubes = []
        for i, l in enumerate(s.legs):
            rx, ry = x + l["o"] * .8, hem + 1
            if l["tip"]: tx, ty = l["tip"]
            else: tx, ty = x + l["o"] * (1.1 if vy < 0 else 2.1) - clamp(vx * .05, -8, 8) + 1.6 * math.sin(s.t * 9 + i), y + (5 if vy < 0 else -3) + 2 * math.sin(s.t * 7 + i * 2)
            d = 1 if tx >= rx else -1; c1 = (rx + (tx - rx) * .15 + d * 2, ry + 9); c2 = (tx - d * 6, ty - 1 if ground else ty - 5); tubes.append((not l["far"], [tuple((1 - u)**3 * a + 3 * (1 - u)**2 * u * b + 3 * (1 - u) * u * u * c + u**3 * e for a, b, c, e in zip((rx, ry), c1, c2, (tx, ty - 1))) for u in np.linspace(0, 1, 16)]))
        for near, pts in sorted(tubes, key=lambda q: q[0]):
            for j, (px, py) in enumerate(pts):
                r = lerp(3.4, .8, (j / 15)**.9)
                for yy in range(int(-r) - 1, int(r) + 2):
                    for xx in range(int(-r) - 1, int(r) + 2):
                        if xx * xx + yy * yy <= r * r + .3 and rnd(py) + yy <= rnd(max(y, pts[-1][1] + 1)): v = -yy / max(r, 1) * .8 + xx / max(r, 1) * .3; P.px(rnd(px) + xx, rnd(py) + yy, s.SKIN[(1 if near else 0) + (v > -.2) + (v > .55)])
        g = s.body(k); ax = 38 if s.face > 0 else 41; P.img(g, rnd(x) - ax, rnd(y) - 66 + drop)
    def inside(s, sink, rx, up=0.):
        """坐在筐里：只画筐底以上。sink 缩下去几像素；up 离筐底还有多高（正落下来）。"""
        def f(P, cx, fy, yk): g = s.body(s.frame(0)); ax = 38 if s.face > 0 else 41; n = int(clamp(66 - sink + up, 0, 72)); P.img(g[:n], cx + rnd(rx) - ax, fy - 66 + yk(rx) + rnd(sink) - rnd(up))
        return f


ROAD = [[2360, 2260.7], [2420, 2262], [2624, 2262]]
class World:
    """码头这一处：板、兜、吊篮、人。todo：一串动作，看下面的 FILMS。"""
    def __init__(s, todo, x=None, side=None, wait=None):
        s.L = place("凉沟码头"); s.host = H.Host(); s.deck = H.Deck(H.key("盆码头"), s.host); s.mat = Mat(s.L["mat"], s.host); s.lift = Lift(s.L, side); s.todo = [list(q) for q in todo]; s.t = 0.; s.who = x is not None; s.cam = None; s.log = []
        if wait is not None: s.lift.wait = wait
        s.x, s.y = x or 0., 2262.; s.vx = s.vy = 0.; s.state = "ground"; s.where = "deck"; s.up = 0.; s.upv = 0.; s.sink = 0.; s.cover = 0.; s.coat = Coat(); s.wind = 0.; s.was = -999.; s.home = 2262.
    def floor(s, x, y):
        if ROAD[0][0] <= x <= ROAD[-1][0] and y <= 2264: return 2262., "deck"
        m = s.L["mat"]
        if m["left"] <= x < m["x1"] and y <= s.mat.y(x) + (16 if s.where == "mat" and s.state == "ground" else 8): return s.mat.y(x), "mat"
        if s.L["floor"] + s.L["long"] - 60 < y and 2520 <= x <= 2800: return 3357., "roof"
        return 9e9, ""
    # 动作：等 秒 / 等到 条件 / 走 x / 冲 x（不刹车）/ 跳 / 爬 / 里走 rx / 缩 / 站 / 蹬 dir
    def keys(s, dt):
        while s.todo:
            q = s.todo[0]; k = q[0]; l = s.lift
            if k == "等":
                q[1] -= dt
                if q[1] > 0: return 0, False
            elif k == "等到":
                if not q[1](s): return 0, False
            elif k in ("走", "冲"):
                if len(q) == 2: q.append(1 if q[1] > s.x else -1)
                left = (q[1] - s.x) * q[2]
                if left > (s.vx**2 * .2 / 300 if k == "走" else 0): return q[2], False
                if k == "走" and abs(s.vx) > 2: return 0, False
            elif k == "跳":
                if len(q) == 2: q.append(9.)                       # 第三个：空中按着方向多久
                if len(q) == 3: q.append(0); return q[1], True
                if s.wind > 0 or s.state == "air": q[2] -= dt; return q[1] if q[2] > 0 else 0, False
            elif k == "里走":
                if abs(q[1] - l.rx) > 1: return 1 if q[1] > l.rx else -1, False
            elif k == "缩": s.hiding = True
            elif k == "站": s.hiding = False
            elif k == "叫": s.lift.call(q[1])
            elif k == "爬":
                if s.state != "climb": s.state = "climb"; s.x = s.L["peg"]["x"]; s.vx = 0.
                if s.y > s.L["peg"]["y0"]: return 0, False
                s.state = "ground"; s.y = 2262.; s.where = "deck"; s.vy = 0.
            s.todo.pop(0)
        return 0, False
    hiding = False; shut = 0.
    def peek(s):
        """盖严了：每隔几秒把帘子掀开一条缝，左右看一眼。返回帽包第几格。"""
        u = s.shut % R["peek"][0] - R["peek"][1]; return 1 if u < 0 or u > 1.2 else 2 if u < .1 or u > 1.1 else 3 if u < .6 else 4
    def step(s, dt=DT):
        s.t += dt; l = s.lift; l.step(dt); me = s.host.me; me.update(hit=0., jumped=False)
        if s.who:
            d, jump = s.keys(dt)
            if d and s.state != "climb": s.coat.face = d
            s.sink += ((27. if s.hiding else 0.) - s.sink) * min(dt / R["hide"] * 3.2, 1); was = s.cover; s.cover = clamp(s.cover + (dt if s.hiding and s.sink > 14 else -dt if not s.hiding else 0) / R["hide"], 0, 1)
            if was == 0 < s.cover: l.say("拉草帘")
            s.shut = s.shut + dt if s.cover == 1 else 0.
            if s.hiding and s.state == "in" and s.upv is None: l.rx += clamp(clamp(l.rx, *R["tuck"]) - l.rx, -40 * dt, 40 * dt)
            if s.state == "in": s.inside(dt, d, jump)
            elif s.state == "climb": s.vy = -72.; s.y += s.vy * dt; s.coat.step(dt, s.x, s.y, 0, False, None)
            else: s.move(dt, d, jump)
            me.update(x=s.x, y=s.y, vx=s.vx, vy=s.vy, ground=s.state == "ground", crouch=s.wind > 0)
        on = s.who and s.state == "ground" and s.where == "mat"; l.near = int(s.who and s.state == "ground" and s.where == "deck" and abs(s.x - 2600) < R["bell"]["near"]); s.mat.gates(dt, l, s.x if on else None, me["hit"] if on else 0.); s.deck.step(dt); s.mat.step(dt); s.host.tick(dt)
    def inside(s, dt, d, jump):
        l = s.lift
        if s.upv is not None:                                     # 正从筐口往底上落
            s.upv += H.G * dt; s.up -= (s.upv - l.fast()) * dt
            if s.up <= 0: s.up = 0.; v = s.upv; s.upv = None; l.enter(s.x - l.mid(), s.vx, v); s.coat.squash = 1.; s.vx = 0.
        else:
            if l.daze > 0: d, jump = 0, False; s.vx = 0.
            if jump and s.cover == 0: s.wind = .1
            if s.wind > 0:
                s.wind -= dt
                if s.wind <= 0:
                    s.state = "air"; s.vx = d * 150. or 0.; s.vy = -H.JUMP + min(l.v, 0) * .5; s.y = l.floor(); s.x = l.mid() + l.rx; l.leave(H.JUMP, s.vx); s.was = 0.; s.coat.squash = 0; s.free = .25; return
            v = d * R["walk_v"]; dv = clamp(v - s.vx, -500 * dt, 500 * dt); s.vx += dv; old = l.rx; l.rx = clamp(l.rx + s.vx * dt, -R["room"], R["room"]); l.walk(dv)
            if l.rx == old: s.vx = 0. if not d else s.vx
        s.x, s.y = (l.mid() + l.rx if s.upv is None else s.x), l.floor() - s.up
    free = 0.
    def move(s, dt, d, jump):
        l = s.lift; me = s.host.me; go = d * H.RUN; rate = H.RUN / (.3 if d else .2); s.vx += clamp(go - s.vx, -rate * dt, rate * dt); s.free = max(s.free - dt, 0)
        if jump and s.state == "ground": s.wind = .1
        if s.wind > 0:
            s.wind -= dt
            if s.wind <= 0: s.vy = -H.JUMP; s.state = "air"; me["jumped"] = True
        side = s.mat.aside(l, s.x) if s.state == "ground" and s.where == "mat" else 0
        if side: s.vx += clamp(side * R["gate"]["aside"] - s.vx, -900 * dt, 900 * dt); s.wind = 0.
        s.x += s.vx * dt
        if s.state == "ground" and s.where == "mat":              # 左有柱子、右有拴兜的绳挡着，走不出去
            m = s.L["mat"]; q = clamp(s.x, m["left"] + 3, m["x1"] - 8); s.vx = s.vx if q == s.x else 0.; s.x = q
        f, n = s.floor(s.x, s.y)
        if s.state == "air":
            s.vy = min(s.vy + H.G * dt, H.FALL); old = s.y; s.y += s.vy * dt; f, n = s.floor(s.x, old); was = s.was; s.was = s.y - l.floor()
            if s.free <= 0 and l.catches(was, s.x, s.y, s.vy): s.state = "in"; s.up = l.floor() - s.y; s.upv = s.vy; s.log.append((round(s.t, 2), "进筐")); return
            if s.free <= 0 and l.hits(s.x, s.y) and s.y < l.floor() + 30: side = 1 if s.x > l.mid() else -1; (s.vx * side < -20) and l.bump(s.vx); s.x = l.mid() + side * R["side"]; s.vx = side * 26.
            a, b = s.L["stay"]; edge = lerp(a[0], b[0], clamp((s.y - 20 - a[1]) / (b[1] - a[1]), 0, 1)) - 9
            if a[1] < s.y < b[1] + 20 and s.x > edge: s.x = edge; s.vx = min(s.vx, 0) - 20      # 冲过头了：撞在拉杆的斜绳上
            if s.vy > 0 and s.y >= f: s.y = f; me["hit"] = s.vy; s.coat.squash = 1.; s.state = "ground"; s.where = n; s.log.append((round(s.t, 2), "落在 " + n)); n == "mat" and l.say("落进草席"); s.vy = 0.; s.wind = 0.
        elif f > s.y + 20: s.state = "air"; s.was = s.y - l.floor()
        else: s.y = f; s.where = n
        s.coat.step(dt, s.x, s.y, s.vx, s.state == "ground", lambda x: s.floor(x, s.y)[0] if s.floor(x, s.y)[0] < 9e8 else s.y)
    def low(s): return s.deck.sag(s.x) if s.where == "deck" else 0.
    def paint(s, P):
        """吊篮这一层。站在板上、落在兜里的人由 over 画。"""
        l = s.lift; k = {}
        if s.state == "in": k = dict(inside=s.coat.inside(s.sink + 4 * math.sin(s.coat.squash * math.pi) + (3 if s.wind > 0 else 0) + 9 * min(l.daze * 4, 1), s.x - l.mid() if s.upv is not None else l.rx, s.up), cover=s.cover, hat=l.rx, peek=s.peek())
        elif s.by_rim(): k = dict(inside=lambda P, cx, fy, yk: s.coat.paint(P, s.x, s.y, s.vx, s.vy, False))      # 正跨过筐沿：前帮挡在腿前面
        Q.draw(P, s.L, l.look(**k))
        for g in l.grains: P.px(rnd(g[0]), rnd(g[1]), g[5])
    def by_rim(s): return s.who and s.state == "air" and abs(s.x - s.lift.mid()) < 46 and -70 < s.y - s.lift.floor() < 10
    def coat_tick(s):
        if s.state == "in": s.coat.t += DT; s.coat.squash = max(s.coat.squash - DT / .22, 0)
    def over(s, P):
        if s.who and s.state != "in" and not s.by_rim(): s.coat.paint(P, s.x, s.y + (s.low() if s.state == "ground" else 0) + (2 if s.where == "mat" and s.state == "ground" else 0), s.vx, s.vy, s.state == "ground")
        Q.mat(P, s.L["mat"], s.mat.sag); Q.wings(P, s.L["mat"], [w.deg for w in s.mat.wings])
        for g in s.host.grains: P.px(rnd(g[0]), rnd(g[1]), g[5])


# ================================================================ 三段动图
near = lambda y: (lambda w: w.lift.goal == 0 and w.lift.s < y)                 # 筐正上来，离齐平不到 y
stop = lambda w: w.lift.s == 0 and w.lift.wait > 0
FILMS = {
    # 名字: 动作、人从哪开始、开录以前先空转几秒、录几秒、镜头
    "运货": dict(todo=[], x=None, skip=5.6, sec=12.6, cam=(2280, 2092)),
    "坐到头": dict(todo=[("等到", near(420)), ("走", 2560), ("等到", near(16)), ("冲", 2598), ("跳", 1, .34), ("等", 1.5), ("里走", 11), ("等", .9), ("里走", -9), ("等到", lambda w: w.lift.s > 360), ("缩",), ("等到", lambda w: w.lift.s > 660), ("站",), ("里走", 0), ("等到", lambda w: w.lift.s >= 1095), ("等", .75), ("跳", -1), ("等", 99)], x=2440, skip=6.4, sec=18.2, cam=None),
    "没水": dict(dry=True, todo=[("等", 1.2), ("走", 2560), ("等", .2), ("冲", 2598), ("跳", 1, .34), ("等", 2.2), ("里走", -9), ("等", .8), ("冲", 2598), ("跳", -1, .34), ("等", 99)], x=2480, skip=0, sec=8.4, cam=(2280, 2092)),
    "跳晚了": dict(todo=[("等到", lambda w: w.lift.side == 0 and w.lift.s > 60), ("冲", 2596), ("跳", 1, .42), ("等", 1.2), ("走", 2609), ("爬",), ("走", 2592), ("等", .25), ("叫", 0), ("等到", stop), ("等", .3), ("冲", 2598), ("跳", 1, .34), ("等", 99)], x=2520, skip=11.9, sec=14.0, cam=None),
    "追着跳": dict(todo=[("等到", lambda w: w.lift.side == 0 and w.lift.s > 0), ("冲", 2598), ("跳", 1, .34), ("等", 1.6), ("里走", 0), ("等", 99)], x=2572, skip=11.9, sec=4.2, cam=None),
}


def world(n):
    f = FILMS[n]; w = World([], None, "top" if f.get("dry") else "bottom", .3); w.who = False; w.lift.dry = bool(f.get("dry")); w.lift.cargo = int(w.lift.dry)
    for _ in range(int(f["skip"] * 60)): w.step()
    if f["x"] is not None: w.who = True; w.x = f["x"]; w.y = 2262.; w.todo = [list(q) for q in f["todo"]]
    w.t = 0.; w.lift.heard.clear(); return w


def aim(w, f):
    if f["cam"]: return f["cam"]
    return min(w.x - 200, 2280), max(w.y - 203, 2080)       # 再往上是半腰那一块，这里没拼


def town(cx, cy):
    """码头底下那一路：凉沟外头和镇上的背景，用 lianggou_look.py 拼，不画吊篮。算过的存起来。"""
    f = Path(tempfile.gettempdir()) / f"lift_bg2_{cx}_{cy}.png"
    if not f.exists(): subprocess.run([sys.executable, "-B", str(Q.ROOT / "tools/lianggou_look.py"), str(f), str(cx), str(cy), "--镇", "--没吊篮"], check=True, stdout=subprocess.DEVNULL)
    return np.array(Image.open(f).convert("RGB"))


def shot(w, cx, cy):
    if cy <= 2400: return Q.dock(cx, cy, w.paint, w.deck, w.over).a
    P = H.Paper(cx, cy); P.a[:] = town(cx, cy); w.paint(P); w.over(P); return P.a


def film(name, out):
    """出一段。最后报相邻两帧差得最大的几处：镜头挪了的先对齐再比，数是一屏里变了的像素占几成。"""
    full = "--60" in sys.argv; out = Path(out); f = FILMS[name]; w = world(name); cx, cy = aim(w, f); e = 1 - math.exp(-DT / .12); j = 0; old = None; jump = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for i in range(int(f["sec"] * 60)):
            w.step(); tx, ty = aim(w, f); cx, cy = lerp(cx, tx, e), lerp(cy, ty, e); w.coat_tick()
            if i % 2 and not full: continue
            x, y = rnd(cx), rnd(cy); a = shot(w, x, y); Image.fromarray(a).save(tmp / f"{j:04d}.png", compress_level=1); j += 1
            if old is not None:
                b, ox, oy = old; dx, dy = x - ox, y - oy; m, n = a[max(-dy, 0):270 - max(dy, 0), max(-dx, 0):480 - max(dx, 0)], b[max(dy, 0):270 - max(-dy, 0), max(dx, 0):480 - max(-dx, 0)]; jump.append((round(float((np.abs(m.astype(int) - n).max(-1) > 24).mean() * 100), 1), round(w.t, 2), round(w.lift.s)))
            old = a, x, y
        ff = ["ffmpeg", "-y", "-v", "error", "-framerate", "60" if full else "30", "-i", str(tmp / "%04d.png")]
        if full: subprocess.run(ff + ["-vf", "scale=iw*3:ih*3:flags=neighbor", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out.with_suffix(".mp4"))], check=True)
        else: subprocess.run(ff + ["-filter_complex", "fps=100/3,scale=iw*2:ih*2:flags=neighbor,split[a][b];[a]palettegen=max_colors=255:stats_mode=full[p];[b][p]paletteuse=dither=none", str(out)], check=True)
    print(out, w.log); print("相邻两帧变得最多的（几成像素、第几秒、筐离齐平多远）：", sorted(jump, reverse=True)[:6], "中位数", sorted(jump)[len(jump) // 2][0])


def still(out, at=0., rider=True):
    """at：筐离齐平多远。0 = 停着、人坐在里头；别的 = 空筐正往上走，人站在板上等。"""
    w = world("坐到头"); w.todo = [["等", 99]]
    if at == 0: w.lift = Lift(w.L, "top"); w.lift.enter(3, 0, 90); w.state = "in"; w.upv = None; w.lift.rx = 3; w.coat.face = -1; k = 90
    else: l = w.lift; l.s = at + 150.; l.v = -160.; l.goal = 0; l.side = 1; l.wait = l.warn = 0.; l.lever = 1.; w.x = 2590.; w.coat.face = 1; k = 999
    while k and (at == 0 or w.lift.s > at): w.step(); k -= 1
    a = shot(w, 2280, 2092); im = Image.fromarray(a); im.save(out); im.resize((1920, 1080), 0).save(str(out).replace(".png", "_4倍.png"))


def check():
    """不出图。每一处都查：绳长和轮子、停在哪、几秒停稳、乱跳乱叫十分钟会不会炸。"""
    bad = []
    def ok(c, what): bad.append(what) if not c else None
    for n in BOOK["places"]:
        L = place(n); ok(all(k in Q.PARTS for k in L["still"]["back"] + L["still"]["front"] + [q["part"] for q in L["wheels"]]), n + " 有没画过的零件")
        big = abs(L["drum"]["per"]); ok(abs(L["jar"]["per"] - 2 * big / 3.4) < .1, n + " 罐走的和两只鼓的粗细对不上"); ok(L["wheels"][2]["per"] <= 9 and L["wheels"][3]["per"] <= 9, n + " 小轮半径不对")
        for q in L["wheels"] + [L["drum"]]: p = Q.PARTS[q["part"]]; ok(max(R["down"]) * R["call"] / 60 / abs(q["per"]) < math.pi / (5 if q["part"] == "鼓" else 3), n + " " + q["part"] + " 转太快，看着会倒转")
        for side in ("top", "bottom"):
            for on in (0, 1):
                l = Lift(L, side); on and l.enter(0, 0, 200); hit = calm = None; i = 0
                while i < 60 * 25 and not (hit and i > hit + 60 * 2.4):
                    v = l.v; l.step(DT); i += 1
                    if v and not l.v: hit = i; low = high = l.b - l.rest()
                    if hit: low, high = min(low, l.b - l.rest()), max(high, l.b - l.rest()); calm = i if abs(l.b - l.rest()) > 1.5 else calm
                ok(hit and l.s in (0, l.long), f"{n} 没停在头上"); ok(high - low >= 4, f"{n} 到头没顿"); print(f"{n} {'坐人' if on else '空筐'} 往{'下' if side == 'top' else '上'}：第 {hit * DT:.1f} 秒到，冲过 {high:.1f}、弹回 {low:.1f}，{(calm - hit) * DT:.1f} 秒后晃不到两像素")
        l = Lift(L); g = random.Random(5); most = [0.] * 4
        for i in range(60 * 600):
            if g.random() < .02:
                if l.on: l.leave(H.JUMP, g.choice((-150, 0, 150)))
                elif g.random() < .5: l.enter(g.uniform(-20, 20), g.uniform(-150, 150), g.uniform(0, H.FALL))
                else: l.call(g.randint(0, 1)); l.bump(g.uniform(-150, 150))
            if l.on: l.rx = clamp(l.rx + g.uniform(-2, 2), -R["room"], R["room"]); l.walk(g.uniform(-60, 60))
            was = l.s + l.b; l.step(DT); most = [max(a, b) for a, b in zip(most, (abs(l.b), abs(l.x), abs(l.a), abs(l.s + l.b - was)))]; ok(all(map(math.isfinite, (l.b, l.x, l.a, l.bend, l.slack, l.jx))) and 0 <= l.s <= l.long, n + " 炸了")
        print(f"{n} 乱来十分钟：最多弹 {most[0]:.1f}、荡 {most[1]:.1f}、歪 {most[2]:.1f}，一帧最多走 {most[3]:.1f}"); ok(most[3] < 14, n + " 一帧跳太多")
        def back(gone):
            """筐走掉 gone 秒以后，站在上头叫它，几秒回来。"""
            l = Lift(L, "top"); l.wait = DT; l.step(DT)
            for _ in range(int(gone * 60)): l.step(DT)
            l.call(0); t = 0
            while l.v or l.wait <= 0: l.step(DT); t += DT
            return t
        got = [back(g) for g in (1, 2, 3, 5, 9, 12)]; print(f"{n} 筐走了 1、2、3、5、9、12 秒再叫，回来要 " + "、".join(f"{g:.1f}" for g in got) + " 秒"); ok(max(got) <= 6, n + " 叫一趟要等六秒以上")
    L = place("凉沟码头"); g = R["gate"]
    for name, side, rider in (("空筐往下", "top", 0), ("坐人往下", "top", 1), ("空筐往上", "bottom", 0), ("叫上来", "bottom", 2)):
        l = Lift(L, side); m = Mat(L["mat"], H.Host()); rider == 1 and l.enter(8, 100, 300); rider == 2 and l.call(0); l.wait = min(l.wait, .1); most = last = 0; quiet = through = 0
        for i in range(60 * 14):
            l.step(DT); m.gates(DT, l); degs = [w.deg for w in m.wings]; most = max(most, *map(abs, degs)); through += any(w.hit(abs(w.deg) + .01, 1 if w.deg > 0 else -1, l) and 4 < abs(w.deg) < g["most"] - 3 for w in m.wings); last = max(last, max(abs(a - b) for a, b in zip(degs, was)) if i else 0); was = degs
            if max(map(abs, degs)) > 4: quiet = i
        print(f"帘子 {name}：最多推开 {most:.0f} 度，一帧最多转 {last:.0f} 度，碰着筐的有 {through} 帧，第 {quiet / 60:.1f} 秒弹平"); ok(through <= 2, "帘子 " + name + " 穿过了筐")
    w = World([], 2660., "top", .5); w.y = 2336.; w.where = "mat"; g = random.Random(5); fell = push = 0; gap = 0.
    for i in range(60 * 600):
        if not w.todo: w.todo = [["走", g.uniform(2610, 2744)], ["等", g.uniform(0, 1)]]
        w.step(); fell += w.state != "ground" or w.where != "mat"; gap = max(gap, abs(w.y - y0) if i else 0); y0 = w.y; l = w.lift
        push += abs(w.x - l.mid()) < 24 and -8 < l.floor() - w.y < R["gate"]["tall"] - 8                 # 筐身叠在人身上
    print(f"在兜里来回走十分钟：掉下去 {fell} 帧，脚底一帧最多跳 {gap:.1f} 像素，筐从人身上过 {push} 帧"); ok(not fell, "在兜里走会掉下去"); ok(gap < 9, "兜里脚底会跳"); ok(not push, "筐从站着的人身上穿过去")
    for who, say in (("小心", "等它停稳再跳"), ("莽撞", "看见筐沿冒出来或者还没走远就跳"), ("乱点", "站在板头一直往外跳")):
        n = dict(进筐=0, 站不住=0, 掉兜=0); g = random.Random(3); waits = []
        for i in range(60):
            w = World([["冲", 2598], ["跳", 1, .34], ["等", 99]], 2560., "bottom" if i % 2 else "top", g.uniform(.1, 3.)); l = w.lift; t0 = g.uniform(0, 14)
            for _ in range(int(t0 * 60)): l.step(DT)
            go = {"小心": lambda: l.side == 0 and l.wait > .9 and l.wait < R["stay"][0] - .4, "莽撞": lambda: l.s < 70 and l.wait <= 0 or l.side == 0 and l.wait > 0, "乱点": lambda: True}[who]; k = 0
            w.todo.insert(0, ["等到", lambda w: go()])
            while w.state != "in" and w.where != "mat" and k < 60 * 40: w.step(); k += 1
            for _ in range(20): w.step()
            waits.append(k * DT); n["掉兜" if w.state != "in" else "站不住" if any(q[1] == "站不住" for q in l.heard) else "进筐"] += 1
        print(f"{who}的（{say}）六十次：" + "、".join(f"{k} {v}" for k, v in n.items()) + f"，平均 {sum(waits) / 60:.1f} 秒见分晓")
    print("不对：" + "；".join(dict.fromkeys(bad)) if bad else "都对")


def sample(out, behind, cx, cy):
    """别处的那只画在一屏背景上看看。behind：town_map.py 屏 出的那张。"""
    L = place("示例_粮行房顶"); l = Lift(L, "top"); l.wait = 0.; l.goal = 1; l.warn = .01
    while l.s < 60: l.step(DT)
    P = H.Paper(cx - L["move"][0], cy - L["move"][1]); P.a[:] = np.array(Image.open(behind).convert("RGB")); P.ok[:] = True; Q.draw(P, L, l.look()); Image.fromarray(P.a).save(out)


if __name__ == "__main__":
    {"查": check, "别处": lambda: sample(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])), "静图": lambda: still(sys.argv[2], *map(float, sys.argv[3:4]))}.get(sys.argv[1], lambda: film(sys.argv[1], sys.argv[2]))()
