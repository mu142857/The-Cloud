#!/usr/bin/env python3
"""tools/hang_sim.py：吊桥、梯子、码头木板踩上去的手感，不开 Godot 先看动图。
  python3 tools/hang_sim.py 桥|木梯|绳梯|码头 出.gif      出动图，旁边再出一份 60 帧的 mp4
  python3 tools/hang_sim.py 查                            不出图，只查：走过一遍停下以后和没碰过一样、脚踩在板上、绳不断、多久停
零件：云/tools/sand_town/凉沟/拆桥.py 出的。手感的数：data/hang.json。四个会动的类和 scripts/hang.gd 一一对应，改一边要改另一边。
人的走、跳、爬照 player.gd 的数，章鱼换帧照 look_octo.gd。"""
import json, math, random, subprocess, sys, tempfile
from swing import wave
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT.parent / "art/sand_town/凉沟"
BOX = ART / "踩上去会动"
RULE = json.loads((ROOT / "data/hang.json").read_text())
THINGS = json.loads((BOX / "件.json").read_text())["things"]
rgba = lambda p: np.array(Image.open(p).convert("RGBA"))
ATLAS = rgba(BOX / "图.png")
DT = 1 / 60
SUB = 2                                                                # 绳子一帧分几小步
DUST = [(196, 176, 128), (150, 130, 88), (112, 94, 60)]


def rnd(v): return math.floor(v + 0.5)                                  # 和 GDScript 的 roundi 在正数上一样
def lerp(a, b, t): return a + (b - a) * t
def clamp(v, a, b): return max(a, min(b, v))
def spring(a, v, to, freq, damp, dt):
    w = freq * math.tau
    v += (-w * w * (a - to) - 2 * damp * w * v) * dt
    return a + v * dt, v
def hexc(s): return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))


class Host:
    """踩在上面的人（第一个是她，后面是居民、警察，weight 小一些），和掉下来的灰。hang.gd 里从 player 和居民那儿来。"""
    def __init__(s): s.me = s.body(); s.who = [s.me]; s.grains = []; s.rng = random.Random(4)
    def body(s, weight=1.): return dict(x=0., y=0., vx=0., vy=0., ground=False, climb=None, crouch=False, hit=0., jumped=False, weight=weight, walk=0., foot=-1, on=None)
    def grain(s, x, y, n, vy=0.):
        for _ in range(n): s.grains.append([x + s.rng.uniform(-6, 6), y, s.rng.uniform(-9, 9), vy + s.rng.uniform(0, 30), s.rng.uniform(.5, 1.1), s.rng.choice(DUST)])
    def tick(s, dt):
        for g in s.grains: g[3] += 430 * dt; g[0] += g[2] * dt; g[1] += g[3] * dt; g[4] -= dt
        s.grains = [g for g in s.grains if g[4] > 0]


# ================================================================ 吊桥
class Bridge:
    """p：桥板离原来的高度往下多少，一节一个；q：扶手绳的；hop：每块板比绳高出多少（弹起来的）。
    绳子有张力，人是压在上面的一个重物，所以坑跟着人走、波往两头传。绳子不会变长：一处沉，别处就微微抬起来（keep）。"""
    def __init__(s, d, host):
        s.d, s.host, s.r = d, host, RULE["吊桥"]; s.x0, s.x1 = d["x0"], d["x1"]; s.n = max(6, rnd((s.x1 - s.x0) / s.r["gap"])); s.gap = (s.x1 - s.x0) / s.n; z = lambda: [0.] * (s.n + 1)
        s.p, s.pv, s.q, s.qv = z(), z(), z(), z(); s.bow_w = [math.sin(math.pi * i / s.n) for i in range(s.n + 1)]; m = len(d["planks"]); s.hop, s.hv = [0.] * m, [0.] * m; s.sw = [[0., 0.] for _ in d["dangle"]]; s.rest = True
    def line(s, x):
        l = s.d["line"]
        for a, b in zip(l, l[1:]):
            if x <= b[0]: return lerp(a[1], b[1], clamp((x - a[0]) / (b[0] - a[0]), 0, 1))
        return l[-1][1]
    def at(s, a, x): u = clamp((x - s.x0) / s.gap, 0, s.n - .001); i = int(u); return lerp(a[i], a[i + 1], u - i)
    def sag(s, x): return s.at(s.p, x) if s.x0 <= x <= s.x1 else 0.
    def rows(s):
        """每一列板面在第几行（两块板中间的缝是 None）。一块板是直的：两头各在哪，中间连直线。"""
        ys = [None] * (s.x1 - s.x0)
        for j, (a, b) in enumerate(s.d["planks"]):
            pa, pb = s.at(s.p, a) - s.hop[j], s.at(s.p, b) - s.hop[j]
            for x in range(a, min(b, s.x1)): ys[x - s.x0] = rnd(s.d["deck_c"][x - s.x0] + lerp(pa, pb, (x - a) / max(b - a, 1)))
        return ys
    def stand(s, x):
        """站在 x 这一列，脚该画在第几行。踩着缝就看左边那块。"""
        ys = s.rows(); i = clamp(rnd(x) - s.x0, 0, len(ys) - 1)
        while ys[i] is None: i -= 1
        return ys[i]
    def kick(s, x, v, wide):
        """一下子的冲量：v = 正中那一节多出来的速度。"""
        for i in range(1, s.n): k = 1 - abs(s.x0 + i * s.gap - x) / wide; s.pv[i] += v * k if k > 0 else 0.
    def step(s, dt):
        r, n = s.r, s.n; loads = []
        for me in s.host.who:
            if not s.x0 < me["x"] < s.x1: continue
            w = me["weight"]; f = s.line(me["x"]); on = me["ground"] and abs(me["y"] - f) < 3
            if me["jumped"]: s.kick(me["x"], r["push"] * w, r["wide"] * 2)
            if not on: continue
            if me["hit"]: s.kick(me["x"], me["hit"] * r["land"] * w, r["wide"] * 2.2); s.host.grain(me["x"], f + 7 + s.sag(me["x"]), int(r["crumbs"] * w * clamp(me["hit"] / 300, .3, 1.2)))
            load = r["weight"] * w * s.d.get("soft", 1.) * (r["crouch"] if me["crouch"] else 1.)
            if abs(me["vx"]) > 20:                                      # 走：一脚重一脚轻，每一脚往下一顿
                was = me["walk"]; me["walk"] += abs(me["vx"]) * dt / r["stride"]; load *= 1 + r["step"] * math.cos(me["walk"] * math.tau)
                if int(was) != int(me["walk"]):
                    s.kick(me["x"], r["tread"] * w, r["wide"] * 1.6)
                    if s.host.rng.random() < .5: s.host.grain(me["x"], f + 7 + s.sag(me["x"]), 2)
            else: me["walk"] = 0.
            loads.append((me["x"], load))
        if s.rest and not loads and max(map(abs, s.pv)) < 1: return
        s.rest = False; h = dt / SUB; hold = s.d.get("hold", 0.); keep = 0. if hold > 5 else r["keep"]; slow = r["slow"] * (1 + hold / 8); c2 = (r["wave"] / s.gap)**2; k2 = (r["rail_wave"] / s.gap)**2; ww = sum(w * w for w in s.bow_w)
        for _ in range(SUB):
            long = sum(a * w for a, w in zip(s.p, s.bow_w)) / ww; old = s.p[0]; a = [0.] * (n + 1); b = a[:]
            for i in range(1, n):
                force = 0.
                for x, load in loads: k = 1 - abs(s.x0 + i * s.gap - x) / r["wide"]; force += load * k / r["wide"] if k > 0 else 0.
                a[i] = c2 * (s.p[i - 1] - 2 * s.p[i] + s.p[i + 1]) + r["rough"] * (s.pv[i - 1] - 2 * s.pv[i] + s.pv[i + 1]) - 2 * slow * s.pv[i] - keep * long * s.bow_w[i] - hold * s.p[i] + force
                pull = s.p[i] - s.q[i]                                  # 竖绳只会拉、不会推：桥板沉了才把扶手拽下去
                b[i] = k2 * (s.q[i - 1] - 2 * s.q[i] + s.q[i + 1]) + r["rough"] * (s.qv[i - 1] - 2 * s.qv[i] + s.qv[i + 1]) - 2 * r["rail_slow"] * s.qv[i] - 3 * hold * s.q[i] + (r["tie"] * pull if pull > 0 else 0.)
            for i in range(1, n):
                s.pv[i] += a[i] * h; s.p[i] += s.pv[i] * h; s.qv[i] += b[i] * h; s.q[i] += s.qv[i] * h
                if s.p[i] > r["most"]: s.p[i] = r["most"]; s.pv[i] = min(s.pv[i], 0.)
        for j, (a_, b_) in enumerate(s.d["planks"]):                    # 板搁在绳上：绳掉得比板落得快，板就悬空一下再拍回去
            m = (a_ + b_) / 2; v = s.at(s.pv, m)
            if any(abs(m - x) < 12 for x, _ in loads): s.hop[j], s.hv[j] = 0., v; continue
            s.hv[j] += r["board_g"] * dt; s.hop[j] += (v - s.hv[j]) * dt
            if s.hop[j] <= 0: s.hop[j] = 0.; s.hv[j] = v
            elif s.hop[j] > r["board_hop"]: s.hop[j] = r["board_hop"]; s.hv[j] = v
        for w, g in zip(s.sw, s.d["dangle"]): v = s.at(s.pv, g["x"]); w[1] += (v * r["sway"] * (1 if g["x"] % 2 else -1) - 60 * w[0] - 3 * w[1]) * dt; w[0] = clamp(w[0] + w[1] * dt, -3, 3)
        if not loads and max(map(abs, s.p)) < .3 and max(map(abs, s.pv)) < 4 and max(map(abs, s.q)) < .3 and max(map(abs, s.qv)) < 4:
            z = lambda: [0.] * (n + 1); s.p, s.pv, s.q, s.qv = z(), z(), z(), z(); s.hop = [0.] * len(s.hop); s.hv = s.hop[:]; s.sw = [[0., 0.] for _ in s.sw]; s.rest = True
    def paint(s, back, main):
        d = s.d; x0 = s.x0
        if "rail" not in d:                                              # 吊床：没有绳也没有扶手，就一条布。两头各两列是吊绳的下半截，往下拉长（和 hang.gd 一样）
            ys = s.rows(); w = len(ys)
            for i in (0, 1, w - 2, w - 1):
                for k in range(rnd(d["deck_c"][i]), ys[i] if ys[i] is not None else -9999): main.cell([d["deck"][0] + i, d["deck"][1], 1, d["deck"][3]], s.x0 + i, k + d["deck_top"])
            s._thread(main, d["deck"], d["deck_top"], ys, None, True, d["deck_c"], 1); return
        w = d["rail"][2]
        s._thread(back, d["rail"], d["rail_top"], [rnd(d["rail_c"][i] + s.at(s.q, x0 + i)) for i in range(w)], None, True, d["rail_c"])
        ink, knot = hexc(d["ink"][0]), hexc(d["ink"][1])
        for j, h in enumerate(d["hangers"]):
            i = clamp(rnd(h["x"]) - x0, 0, w - 1); q, p = s.at(s.q, x0 + i), s.at(s.p, h["bx"]); up = rnd(d["rail_c"][i] + q) - rnd(d["rail_c"][i]); f = s.line(h["bx"]); lo = rnd(f + p) - rnd(f); n = len(h["xs"]); m = max(n + lo - up, 2)
            slack = max(q - p, 0.); bow = min(s.r["bow"], math.sqrt(.375 * n * slack)) * (1 if j % 2 else -1)
            xs = [h["xs"][rnd(k / (m - 1) * (n - 1))] + rnd(bow * math.sin(math.pi * k / (m - 1))) for k in range(m)]; k = 0
            while k < m:                                                 # 上下连着、同一列的并成一段
                e = k + 1
                while e < m and xs[e] == xs[k]: e += 1
                back.rect(xs[k], h["top"] + up + k, 1, e - k, ink); k = e
            kx, ky, kw, kh = h["knot"]; back.rect(kx, ky + up, kw, kh, knot)
        for g in d["wraps"]:                                             # 缠在扶手上的藤、挂着的辣椒、断板
            a, c = (s.q, d["rail_c"]) if g["on"] == "rail" else (s.p, d["rope_c"]); X, Y, w, h = g["cell"]; ys = [rnd(c[g["at"][0] + i - x0] + s.at(a, g["at"][0] + i)) - rnd(c[g["at"][0] + i - x0]) for i in range(w)]; i = 0
            s._thread(back, g["cell"], g["at"][1], ys, g["at"][0], True)
        w = d["rope"][2]; s._thread(main, d["rope"], d["rope_top"], [rnd(d["rope_c"][i] + s.at(s.p, x0 + i)) for i in range(w)], None, True, d["rope_c"])
        ys = s.rows()
        s._thread(main, d["deck"], d["deck_top"], ys, None, True, d["deck_c"], 1)
        for g, sw in zip(d["dangle"], s.sw):
            for c, (t, n) in enumerate(zip(g["tops"], g["ns"])):
                x = g["x"] + c; f = s.line(x); dy = rnd(f + s.at(s.p, x)) - rnd(f)
                for k in range(n): main.px(x + rnd(sw[0] * (k + 1) / n), t + k + dy, ink)
    def _thread(s, on, cell, top, ys, x0=None, knit=False, flat=None, most=99):
        """细绳：挨着的两列错开以后断掉的那几格补上。和 hang.gd 的 thread 一样，说明写在那边。"""
        Bridge._strip(s, on, cell, top, ys, x0); X, Y, w, h = cell; x0 = s.x0 if x0 is None else x0
        for i in range(1, min(w, len(ys))):
            if ys[i] is None or ys[i - 1] is None: continue
            gap = ys[i] - ys[i - 1]
            if gap == 0 or abs(gap) > most: continue
            full = knit and (flat is None or rnd(flat[i]) - rnd(flat[i - 1]) != gap); way = 1 if gap > 0 else -1
            if most == 1 and not full: continue
            for k in range(ys[i - 1] if full else ys[i - 1] + way, ys[i], way): on.cell([X + i, Y, 1, h], x0 + i, k + top)
    def _strip(s, on, cell, top, ys, x0=None):
        """一列一列放，挨着的几列一样高就并成一块（画得少）。"""
        X, Y, w, h = cell; i = 0; x0 = s.x0 if x0 is None else x0
        while i < w:
            j = i + 1
            while j < w and ys[j] == ys[i]: j += 1
            if ys[i] is not None: on.cell([X + i, Y, j - i, h], x0 + i, ys[i] + top)
            i = j


# ================================================================ 靠着的木梯
class Lean:
    """不弯。踩到的那档沉 1 像素；抓上去、每踩一档，梯子头离开墙一点再磕回去。"""
    def __init__(s, d, host): s.d, s.host, s.r = d, host, RULE["木梯"]; s.s = [[0., 0.] for _ in d["rungs"]]; s.k = [0., 0.]; s.rest = True
    def lean(s, y): return rnd(max(s.k[0], 0.) * clamp((s.d["y1"] - y) / (s.d["y1"] - s.d["y0"]), 0, 1.1))
    def step(s, dt):
        r, d = s.r, s.d; feet = {}
        for me in s.host.who:
            if me["climb"] is not d:
                if me["on"] is d: me["on"], me["foot"] = None, -1
                continue
            foot = min(range(len(d["rungs"])), key=lambda i: abs(d["rungs"][i]["y"] - me["y"] + 1)); feet[foot] = me["weight"]; first = me["on"] is not d
            if first or foot != me["foot"]:
                s.rest = False
                if first or foot % 3 == 0: s.k[1] += (r["grab"] if first else r["step"]) * me["weight"] * r["knock"] * math.tau
                if s.host.rng.random() < .25: s.host.grain(d["x"] + d.get("slope", 0) * (me["y"] - d["y0"]), me["y"], 1)
            me["on"], me["foot"] = d, foot
        if s.rest: return
        for i, a in enumerate(s.s): a[0], a[1] = spring(*a, r["press"] if i in feet else 0., r["freq"], r["damp"], dt)
        a, v = spring(*s.k, 0., r["knock"], r["knock_damp"], dt)
        if a < 0: a, v = 0., -v * .45                                   # 磕在墙上，弹回来不到一半
        s.k = [a, v]
        if not feet and s.k[0] < .3 and abs(v) < 8 and all(abs(a) < .2 and abs(v) < 3 for a, v in s.s): s.k = [0., 0.]; s.s = [[0., 0.] for _ in s.s]; s.rest = True
    def her(s, me): return s.lean(me["y"] - 20), clamp(rnd(s.s[me["foot"]][0]), 0, 1)
    def paint(s, back, main):
        d = s.d; X, Y, w, h = d["side"]; ax, ay = d["side_at"]; rows(main, d["side"], ax, ay, [s.lean(ay + k) for k in range(h)])
        for q, a in zip(d["rungs"], s.s): main.cell(q["cell"], q["at"][0] + s.lean(q["y"]), q["at"][1] + clamp(rnd(a[0]), 0, 1))


def rows(on, cell, ax, ay, dx, knit=False):
    X, Y, w, h = cell; i = 0
    while i < h:
        j = i + 1
        while j < h and dx[j] == dx[i]: j += 1
        on.cell([X, Y + i, w, j - i], ax + dx[i], ay + i)
        if j < h and dx[j] != dx[i]:                                    # 上下两行错开两格以上：中间那几格补上，和 hang.gd 的 rows 一样
            way = 1 if dx[j] > dx[i] else -1
            for k in range(dx[i] if knit else dx[i] + way, dx[j], way): on.cell([X, Y + j, w, 1], ax + k, ay + j)
        i = j


# ================================================================ 绳梯
class RopeLadder:
    """上头拴死、下头空着的一串横档。x：每一档往旁边偏多少。底下挂得越重绳越紧，所以人上面那截几乎是直的，脚底下那截甩得大。"""
    def __init__(s, d, host): s.d, s.host, s.r = d, host, RULE["绳梯"]; n = len(d["rungs"]); s.ys = [q["y"] for q in d["rungs"]]; s.x, s.v = [0.] * n, [0.] * n; s.dip = [[0., 0.] for _ in range(n)]; s.w = [0., 0.]; s.rest = True
    def off(s, y):
        """弯多少，加上整架像钟摆一样荡多少（w：最底下荡开几像素）。"""
        return s.bend(y) + s.w[0] * clamp((y - s.d["y0"]) / (s.d["y1"] - s.d["y0"]), 0, 1.05)
    def bend(s, y):
        ys = s.ys
        if y <= ys[0]: return lerp(0., s.x[0], clamp((y - s.d["y0"]) / (ys[0] - s.d["y0"]), 0, 1))
        for i in range(len(ys) - 1):
            if y <= ys[i + 1]: return lerp(s.x[i], s.x[i + 1], (y - ys[i]) / (ys[i + 1] - ys[i]))
        return s.x[-1] + (s.x[-1] - s.x[-2]) * (y - ys[-1]) / (ys[-1] - ys[-2])
    def step(s, dt):
        r, d = s.r, s.d; n = len(s.x); feet = {}
        for me in s.host.who:
            if me["climb"] is not d:
                if me["on"] is d: me["on"], me["foot"] = None, -1
                continue
            foot = min(range(n), key=lambda i: abs(s.ys[i] - me["y"] + 1)); feet[foot] = me["weight"]; s.rest = False
            if me["on"] is not d:                                       # 刚抓上去
                for i in range(n): s.v[i] += r["grab"] * me["weight"] * (i + 1) / n
                s.w[1] += r["sway"] * me["weight"] * (1 if me["y"] > (d["y0"] + d["y1"]) / 2 else -1)
            elif foot != me["foot"] and s.host.rng.random() < .3: s.host.grain(d["x"] + d.get("slope", 0) * (me["y"] - d["y0"]), me["y"], 1)
            me["on"], me["foot"] = d, foot
            if abs(me["vy"]) > 1:
                was = int(me["walk"] / r["beat"] * 2); me["walk"] += dt
                if int(me["walk"] / r["beat"] * 2) != was: s.w[1] += r["sway"] * me["weight"] * (1 if was % 2 else -1)      # 每换一把手，整架往另一边让一下
                for i in range(max(foot - 2, 0), foot + 1): s.v[i] += r["push"] * me["weight"] * math.cos(me["walk"] / r["beat"] * math.tau) * dt      # 左一把右一把，身子跟着偏
        if s.rest: return
        h = dt / 4; g = r["gap"]
        for _ in range(4):
            m = [1. + sum(r["body"] * w / 3 for f, w in feet.items() if f - 2 <= i <= f) for i in range(n)]; T = 0.; ten = [0.] * n
            for i in reversed(range(n)): T += m[i] * r["g"]; ten[i] = T       # ten[i]：第 i 档上面那一截绳有多紧
            a = [0.] * n
            for i in range(n):
                f = ten[i] * ((s.x[i - 1] if i else 0.) - s.x[i]) / g + (ten[i + 1] * (s.x[i + 1] - s.x[i]) / g if i < n - 1 else 0.)
                a[i] = f / m[i] - r["slow"] * s.v[i] + r["rough"] * ((s.v[i - 1] if i else 0.) - 2 * s.v[i] + (s.v[i + 1] if i < n - 1 else s.v[i]))
            for i in range(n): s.v[i] += a[i] * h; s.x[i] = clamp(s.x[i] + s.v[i] * h, -r["most"], r["most"])
        for i, q in enumerate(s.dip): q[0], q[1] = spring(*q, r["press"] if i in feet else 0., 6., .35, dt)
        s.w[0], s.w[1] = spring(*s.w, 0., r["sway_freq"], r["sway_damp"], dt)
        if not feet and max(map(abs, s.x)) < .35 and max(map(abs, s.v)) < 4 and abs(s.w[0]) < .4 and abs(s.w[1]) < 3: s.w = [0., 0.]; s.x, s.v = [0.] * n, [0.] * n; s.dip = [[0., 0.] for _ in s.dip]; s.rest = True
    def her(s, me): return rnd(s.off(me["y"] - 18)), clamp(rnd(s.dip[me["foot"]][0]), 0, 2)
    def paint(s, back, main):
        d = s.d; ax, ay = d["side_at"]; h = d["side"][3]; rows(main, d["side"], ax, ay, [rnd(s.off(ay + k)) for k in range(h)])
        for i, q in enumerate(d["rungs"]): main.cell(q["cell"], q["at"][0] + rnd(s.off(q["y"])), q["at"][1] + clamp(rnd(s.dip[i][0]), 0, 2))


# ================================================================ 码头
class Deck:
    """一块板一根弹簧。踩着的沉 1、2 像素，旁边的带下去一点；落地时一圈往外传。搁在板上的东西跟着板走，吊着的灯和筐跟着抖。"""
    def __init__(s, d, host):
        s.d, s.host, s.r = d, host, RULE["码头"]; s.s = [[0., 0.] for _ in d["planks"]]; s.wait = []; s.rest = True; s.mid = [(q[0] + q[1]) / 2 for q in d["planks"]]
        s.x0 = d["x0"]; th = d.get("things", {}); s.sit = {n: th[n] for n in ("菜筐", "绳堆", "绞盘") if n in th}; s.hangs = [Hang(th["灯"], 2462, 2213, RULE["吊灯"], host)] if "灯" in th else []
        s.hangs += [Hang(q, q["x"], q["y"], RULE["吊灯"], host) for q in d.get("hang", ())]
        s.soft = d.get("soft", 1.); s.line = lambda x: float(np.interp(x, *zip(*d["line"]))) if "line" in d else d["y"]
        s.firm = [clamp(.35 + min(m - s.d["x0"], s.d["x1"] - m) / 40, 0, 1) for m in s.mid]      # 两头架在实处，沉得少
    def idx(s, x): return min(range(len(s.mid)), key=lambda i: abs(s.mid[i] - x))
    def off(s, x):
        """板是连着弯的：两块板中间那点到那点拉直线。"""
        m = s.mid; j = clamp(s.idx(x) - (x < m[s.idx(x)]), 0, len(m) - 2); return lerp(s.s[j][0], s.s[j + 1][0], clamp((x - m[j]) / (m[j + 1] - m[j]), 0, 1))
    def sag(s, x): return s.off(x) if s.d["x0"] <= x <= s.d["x1"] else 0.
    def stand(s, x): return rnd(s.line(x)) + rnd(s.sag(x))
    def step(s, dt):
        r = s.r; press = [0.] * len(s.mid); on = False
        for me in s.host.who:
            if not (me["ground"] and s.d["x0"] - 4 <= me["x"] <= s.d["x1"] + 4 and abs(me["y"] - s.line(me["x"])) < 3):
                if me["on"] is s: me["on"], me["foot"] = None, -1
                continue
            on = True; i = s.idx(me["x"])
            if me["hit"]:
                s.host.grain(me["x"], s.d["y"] + 17, int(r["crumbs"] * me["weight"] * clamp(me["hit"] / 300, .3, 1.2)))
                for j, m in enumerate(s.mid):
                    k = 1 - abs(m - me["x"]) / r["spread"]
                    if k > 0: s.wait.append([abs(m - me["x"]) / r["speed"], j, me["hit"] * me["weight"] * r["land"] * s.soft * k * s.firm[j]])
                for h in s.hangs: h.shake(me["hit"] * me["weight"], me["x"])
            elif me["on"] is s and i != me["foot"] and s.host.rng.random() < .45: s.host.grain(s.mid[i], s.d["y"] + 17, 1)
            me["on"], me["foot"] = s, i
            for j, m in enumerate(s.mid): press[j] = max(press[j], s.firm[j] * s.soft * r["press"] * me["weight"] * math.cos(min(abs(m - me["x"]) / r["wide"], 1.) * math.pi / 2)**2)
        if on or s.wait: s.rest = False
        for h in s.hangs: h.step(dt)
        if s.rest: return
        for w in s.wait: w[0] -= dt
        for w in s.wait:
            if w[0] <= 0: s.s[w[1]][1] += w[2] * r["freq"]
        s.wait = [w for w in s.wait if w[0] > 0]
        for j, a in enumerate(s.s):
            a[0], a[1] = spring(*a, press[j], r["freq"], r["damp"], dt); a[0] = clamp(a[0], -1., r["most"] * s.soft)
        if not on and not s.wait and all(abs(a) < .3 and abs(v) < 4 for a, v in s.s): s.s = [[0., 0.] for _ in s.s]; s.rest = True
    def paint(s, back, main):
        d = s.d; ys = [d["y"] + rnd(s.off(x)) for x in range(d["x0"], d["x1"])]
        for n, q in s.sit.items(): x, w = q["at"][0], q["cell"][2]; back.cell(q["cell"], x, q["at"][1] + max(-1, max(ys[x + 3 - d["x0"]:x + w - 3 - d["x0"]]) - d["y"]))
        Bridge._strip(s, main, d["deck"], d["deck_top"], ys)
        if "cord" in d: q = d["cord"]; main.cell(q["cell"], q["at"][0], q["at"][1] + rnd(s.off(q["x"])))
        for h in s.hangs:
            if "long" in h.d: h.sink = rnd(s.off(h.x))
            h.paint(back)


class Hang:
    """一根绳吊着的：整根一起摆。stiff：底下是重的硬东西，绳斜着、东西不斜。"""
    def __init__(s, d, x, y, r, host): s.d, s.x, s.y, s.r, s.host = d, x, y, r, host; s.a = [0., 0.]; s.h = d["cell"][3]; s.was = 0.; s.sink = 0
    def shake(s, hit, x): s.a[1] += hit * s.r["shake"] * s.r["freq"] * math.tau * (1 if x < s.x else -1) * 1.
    def step(s, dt):
        r = s.r
        for me in s.host.who:
            if r["pass"] and abs(me["x"] - s.x) < 16 and me["y"] - 60 < s.y + 14 < me["y"]: s.a[1] += me["vx"] * r["pass"] * dt * 6
        s.a[0], s.a[1] = spring(*s.a, 0., r["freq"], r["damp"], dt); s.a[0] = clamp(s.a[0], -r["most"], r["most"])
        if abs(s.a[0]) < .3 and abs(s.a[1]) < 1.: s.a = [0., 0.]
    def paint(s, on):
        c = s.d["cell"]; long = s.d.get("long", 4); rows(on, c, s.d["at"][0], s.d["at"][1] + s.sink, [rnd(s.a[0] * min((k + s.d["at"][1] - s.y) / long, 1.)) for k in range(s.h)])


# ================================================================ 绳吊着的整座棚子
class Shed:
    """整座一沉一弹（v）、左右晃（h）。走一步推一下，踩上去、落地重重一沉。绳子上头拴死，越往下偏得越多。"""
    def __init__(s, d, host): s.d, s.host, s.r = d, host, RULE["吊棚"]; s.v, s.h = [0., 0.], [0., 0.]; s.c = [[0., 0.] for _ in d.get("loose", ())]; s.x0, s.x1 = d["x0"], d["x1"]; s.rest = True
    def sag(s, x): return s.v[0] if s.x0 <= x < s.x1 else 0.
    def stand(s, x): return s.d["y"] + rnd(s.v[0])
    def aside(s): return rnd(s.h[0])
    def step(s, dt):
        r, load, push = s.r, 0., 0.
        for me in s.host.who:
            if not (me["ground"] and s.x0 <= me["x"] < s.x1 and abs(me["y"] - s.d["y"]) < 3):
                if me["on"] is s: me["on"] = None
                if me["jumped"] and s.x0 <= me["x"] < s.x1 and abs(me["y"] - s.d["y"]) < 12: s.v[1] += 26 * me["weight"]; s.rest = False
                continue
            load += me["weight"]
            if me["on"] is not s: s.h[1] += r["sway"] * me["weight"] * (1 if me["vx"] > 0 else -1); me["on"] = s
            if me["hit"]: s.v[1] += me["hit"] * r["land"] * me["weight"] * r["freq"] * math.tau; s.h[1] += r["sway"] * me["weight"] * (1 if me["x"] > (s.x0 + s.x1) / 2 else -1); s.host.grain(me["x"], s.d["y"] + 7, 5)
            if abs(me["vx"]) > 20:                                      # 走：每一步往后蹬，棚子往反方向让
                was = int(me["walk"]); me["walk"] += abs(me["vx"]) * dt / 45
                if int(me["walk"]) != was: s.v[1] += 9 * me["weight"]; s.h[1] -= r["sway"] * .8 * me["weight"] * (1 if me["vx"] > 0 else -1)
        if load: s.rest = False
        if s.rest: return
        s.v[0], s.v[1] = spring(*s.v, r["sink"] * min(load, 1.6), r["freq"], r["damp"], dt); s.v[0] = clamp(s.v[0], -2., r["most"])
        s.h[0], s.h[1] = spring(*s.h, 0., r["side"], r["side_damp"], dt); s.h[0] = clamp(s.h[0], -r["wide"], r["wide"])
        for a, g in zip(s.c, s.d.get("loose", ())): a[0], a[1] = spring(*a, s.h[0], g["hz"], .09, dt); a[0] = clamp(a[0], s.h[0] - 4, s.h[0] + 4)      # 挂着的：顶上跟着棚子，底下慢半拍
        if not load and abs(s.v[0]) < .3 and abs(s.v[1]) < 3 and abs(s.h[0]) < .4 and abs(s.h[1]) < 2 and all(abs(a) < .4 and abs(v) < 3 for a, v in s.c): s.v, s.h = [0., 0.], [0., 0.]; s.c = [[0., 0.] for _ in s.c]; s.rest = True
    def paint(s, back, main):
        d = s.d; c, (ax, ay) = d["back"]["cell"], d["back"]["at"]; dy, dx = rnd(s.v[0]), rnd(s.h[0]); k = d["join"] - ay
        ds = [rnd(s.h[0] * clamp((ay + i - d["top"]) / (d["join"] - d["top"]), 0, 1)) for i in range(k)]; at = 0; stones = d["back"].get("stones", [])
        for x, w, up in stones + [[c[2], 0, 0]]:                         # 压顶的石头整块跟着棚子走，不跟绳子
            rows(back, [c[0] + at, c[1], x - at, k], ax + at, ay, ds)
            if dy > 0: back.cell([c[0] + at, c[1] + k - dy, x - at, dy], ax + at + dx, ay + k)      # 沉下去，绳子露出来一小截
            if w: rows(back, [c[0] + x, c[1], w, k - up], ax + x, ay, ds[:k - up])
            at = x + w
        back.cell([c[0], c[1] + k, c[2], c[3] - k], ax + dx, ay + k + dy)
        for x, w, up in stones: back.cell([c[0] + x, c[1] + k - up, w, up], ax + x + dx, ay + k - up + dy)
        for a, g in zip(s.c, d.get("loose", ())): n = g["cell"][3]; rows(back, g["cell"], g["at"][0], g["at"][1] + dy, [rnd(lerp(s.h[0], a[0], min((i + 1) / n * 1.3, 1.))) for i in range(n)])
        for n, on in (("under", back), ("floor", main)):
            if n not in d: continue
            g = d[n]; on.cell(g["cell"], g["at"][0] + dx, g["at"][1] + dy)


class Bough:
    """能站的树枝，和 hang.gd 的 Bough 一样。"""
    def __init__(s, d, host): s.d, s.host, s.r = d, host, RULE["树枝"]; s.a, s.q, s.leaves, s.rest = [0., 0.], [0., 0.], [], True
    def reach(s, x): return clamp((s.d["root"] - x) / (s.d["root"] - s.d["tip"]), 0., 1.)
    def off(s, x): return s.a[0] * s.reach(x) ** s.r["bow"]
    def sag(s, x): return s.off(x) if s.d["x0"] <= x < s.d["x1"] else 0.
    def stand(s, x): return s.d["y"] + rnd(s.sag(x))
    def drop(s, x):
        g = s.host.rng
        if len(s.leaves) < 7: s.leaves.append([min(x, 500.) + g.uniform(-26, 14), s.d["y"] - 3 + g.uniform(0, 6), g.uniform(0, math.tau), s.r["lie"], g.randrange(len(s.d["green"]))])
    def step(s, dt):
        r, d = s.r, s.d; to = 0.
        for me in s.host.who:
            if not (me["ground"] and d["x0"] <= me["x"] < d["x1"] and abs(me["y"] - d["y"]) < 3):
                if me["on"] is s: me["on"], me["foot"] = None, -1; s.q[1] += 9 * me["weight"]
                continue
            s.rest = False; k = (.3 + .7 * s.reach(me["x"])) * me["weight"]; to = max(to, r["press"] * k); foot = int(me["x"] / 14)
            if me["hit"]:
                s.a[1] += me["hit"] * k * r["land"] * r["freq"]; s.q[1] += me["hit"] * k * r["leaf"] * r["leaf_freq"]
                if me["weight"] >= 1: [s.drop(me["x"]) for _ in range(s.host.rng.randint(2, 3))]
            elif foot != me["foot"]:
                s.q[1] += 14 * k
                if me["on"] is s and s.host.rng.random() < .12: s.drop(me["x"])
            me["on"], me["foot"] = s, foot
        if s.rest: return
        s.a = list(spring(*s.a, to, r["freq"], r["damp"], dt)); s.a[0] = clamp(s.a[0], -1., r["most"]); s.q = list(spring(*s.q, 0., r["leaf_freq"], r["leaf_damp"], dt)); s.q[0] = clamp(s.q[0], -1.6, 1.6)
        for g in s.leaves:
            if g[1] < d["ground"]: g[1] = min(g[1] + r["fall"] * (1 + .45 * math.cos(g[2] * 2)) * dt, d["ground"]); g[2] += dt * 2.7
            else: g[3] -= dt
        s.leaves = [g for g in s.leaves if g[3] > 0]
        if not to and not s.leaves and abs(s.a[0]) < .3 and abs(s.a[1]) < 3 and abs(s.q[0]) < .3 and abs(s.q[1]) < 3: s.a, s.q, s.rest = [0., 0.], [0., 0.], True
    def paint(s, back, main):
        d = s.d; X = d["bough_at"][0]; Bridge._strip(s, main, d["bough"], d["bough_at"][1], [rnd(s.off(X + i)) for i in range(d["bough"][2])], X)
        X = d["leaf_at"][0]; f = lambda x: clamp(rnd(s.a[0] * clamp((d["leaf_to"] - x) / (d["leaf_to"] - d["tip"]), 0., 1.) + s.q[0] * math.sin(math.floor(x / 7) * 2.3)), -1, 5); Bridge._strip(s, main, d["leaf"], d["leaf_at"][1], [f(X + i) for i in range(d["leaf"][2])], X)
        for g in s.leaves: flat = abs(math.cos(g[2])) > .45 or g[1] >= d["ground"]; main.rect(rnd(g[0] + 7 * math.sin(g[2])), rnd(g[1]), 3 if flat else 2, 1 if flat else 2, hexc(d["green"][g[4]]))


# ================================================================ 吊着的（露天的那种）、种在地里的
TOWN_X = 5440                                                          # 沟坐标 → 镇坐标，风是一阵阵从左往右过去的
def calm(me, damp): return max(damp * 2.5, .45) if me.get("hidden") else damp      # 她变成东西了：快点停，hang.gd 的 calm
class Dangle:
    def __init__(s, d, host): s.d, s.host, s.r = d, host, RULE["吊着"]; n = len(d["bits"]); s.a = [[0., 0.] for _ in range(n)]; s.tail = [[0., 0.] for _ in range(n)]; s.was = [0.] * n; s.cap = [float(g["most"]) for g in d["bits"]]; s.on = [False] * n; s.off = [[0] * g["cell"][2 if g["kind"] == "叶" else 3] for g in d["bits"]]; s.t = s.clock = 0.; s.tie = None; s.rest = True
    def lean(s, x): return 0. if s.tie.rest else (s.tie.sag(x + 24) - s.tie.sag(x - 24)) / 48 * s.r["pole"]
    def gust(s, hole, power, GUST=44., SMALL=3.4):
        """门磕上带的风，hang.gd 的 gust。hole = 门洞 [左, 上, 右, 下]，件.json 的坐标。返回推着了哪几件"""
        hit = []
        for i, g in enumerate(s.d["bits"]):
            l, r1 = g["at"][0], g["at"][0] + g["cell"][2]; gap = max(l - hole[2], hole[0] - r1, 0)
            if g["most"] <= 0 or gap >= GUST or g["at"][1] + g["cell"][3] < hole[1] - GUST or g["at"][1] > hole[3]: continue
            far = max(g["most"], SMALL) * abs(power) * (1 - .5 * gap / GUST); s.cap[i] = max(s.cap[i], far); s.a[i][1] += (1 if (l + r1) / 2 > (hole[0] + hole[2]) / 2 else -1) * math.copysign(far, power) * math.tau / g["period"]; hit.append((s.d["name"], i, round(gap)))
        return hit
    def step(s, dt):
        me, r = s.host.me, s.r; s.rest = True; s.clock += dt
        for i, g in enumerate(s.d["bits"]):
            l, top = g["at"]; r1, low = l + g["cell"][2], top + g["cell"][3]; w = math.tau / g["period"]; near = l - 9 < me["x"] < r1 + 9 and top - 6 < me["y"] < low + g.get("reach", r["reach"])
            if near and not s.on[i] and abs(me["vx"]) > 15: s.a[i][1] += math.copysign(1, me["vx"]) * g["most"] * w * clamp(abs(me["vx"]) / 150, .4, 1.5) * (1 if low > me["y"] - 40 else r["air"])
            if near and not s.on[i] and abs(me["vx"]) > 15: s.cap[i] = max(s.cap[i], g["most"] * clamp(abs(me["vx"]) / 150, .4, 1.5))
            s.on[i] = near
            if s.tie: to = s.lean((l + r1) / 2); s.a[i][0] -= to - s.was[i]; s.was[i] = to
            if s.a[i] == [0, 0] and s.tail[i] == [0, 0]: continue
            soft = g["kind"] != "摆"; s.a[i] = list(spring(*s.a[i], 0, w / math.tau, calm(me, r["soft_damp"] if soft else r["damp"]), dt)); s.a[i][0] = clamp(s.a[i][0], -s.cap[i], s.cap[i])
            s.tail[i] = list(spring(*s.tail[i], s.a[i][0], w / math.tau * 1.3, .5, dt)) if soft else list(s.a[i]); s.tail[i][0] = clamp(s.tail[i][0], -s.cap[i] * 1.3, s.cap[i] * 1.3)
            if (s.tie is None or s.tie.rest) and max(abs(s.a[i][0]), abs(s.tail[i][0])) < .2 and max(abs(s.a[i][1]), abs(s.tail[i][1])) < .2 * w: s.a[i], s.tail[i], s.cap[i] = [0., 0.], [0., 0.], float(g["most"])
            else: s.rest = False
        s.t += dt
        if s.t < .1: return
        s.t = 0.
        for i, g in enumerate(s.d["bits"]):
            if "shade" in g: far = s.off[g["shade"]][-1] * .5; s.off[i] = [rnd(far * clamp((k + g["at"][1] - g["hold"]) / g["long"], 0, 1)) for k in range(g["cell"][3])]; continue      # 墙上的影子：晚一拍、一半
            u = math.floor(s.clock / .1 + 1e-5) * .1 - (TOWN_X + g["at"][0] + g["cell"][2] / 2) / 95 + 50 - g["late"]; soft = g["kind"] != "摆"; leaf = g["kind"] == "叶"; blow = g.get("blow", g["most"]); wind = wave(u, g["period"]) * blow; low = wave(u - g["period"] * .16, g["period"]) * blow if soft else wind
            for k in range(g["cell"][2 if leaf else 3]):
                q = clamp((k + g["at"][0 if leaf else 1] - g["hold"]) / g["long"], 0, 1); s.off[i][k] = rnd(lerp(s.a[i][0] + wind, s.tail[i][0] + low, q) * q ** 1.3) if soft else rnd((s.a[i][0] + wind) * (math.sin(math.pi * q) if "pin" in g else q))
    def paint(s, back, main): [Bridge._thread(s, main, g["cell"], g["at"][1], s.off[i], g["at"][0], True) if g["kind"] == "叶" else rows(back if "tie" in s.d else main, g["cell"], *g["at"], s.off[i], True) for i, g in enumerate(s.d["bits"])]


class Rooted:
    def __init__(s, d, host): s.d, s.host, s.r = d, host, RULE["扎根的"]; n = len(d["bits"]); s.a = [[0., 0.] for _ in range(n)]; s.hit = [d["foot"] - 22.] * n; s.shiver = [0.] * n; s.on = [False] * n; s.off = [[0] * g["cell"][3] for g in d["bits"]]; s.t = s.clock = 0.; s.rest = False
    def step(s, dt):
        me, r = s.host.me, s.r; s.clock += dt
        for i, g in enumerate(s.d["bits"]):
            near = 0 < me["x"] - g["at"][0] < g["cell"][2] and g["at"][1] < me["y"] < s.d["foot"] + 12; go = near and abs(me["vx"]) > 15
            if near: s.hit[i] = me["y"] - 22
            if go: s.a[i][1] += math.copysign(1, me["vx"]) * g.get("push", r["push"]) * math.tau * g.get("freq", r["freq"]) * clamp(abs(me["vx"]) / 150, .4, 1.5) * (2.2 * dt if s.on[i] else .7)
            s.shiver[i] = 1. if go else max(s.shiver[i] - dt / r["shiver"] * (2.5 if me.get("hidden") else 1), 0.); s.on[i] = near; s.a[i] = list(spring(*s.a[i], 0, g.get("freq", r["freq"]), calm(me, g.get("damp", r["damp"])), dt)); s.a[i][0] = clamp(s.a[i][0], -1.5 * g.get("push", r["push"]), 1.5 * g.get("push", r["push"]))
        s.t += dt
        if s.t < .1: return
        s.t = 0.; beat = math.floor(s.clock / .1) % 1000
        for i, g in enumerate(s.d["bits"]):
            tall = s.d["foot"] - g["at"][1]; u = math.floor(s.clock / .1 + 1e-5) * .1 - (TOWN_X + g["at"][0] + g["cell"][2] / 2) / 95 + 50
            for k in range(g["cell"][3]): up = clamp(1 - k / tall, 0, 1); y = (g["at"][1] + k - s.hit[i]) / r["wide"]; s.off[i][k] = rnd(wave(u - up * r["late"], g["period"]) * g.get("blow", r["most"]) * up ** 1.4 + (s.a[i][0] + s.shiver[i] * .9 * math.sin(k // 5 * 2.1 + beat * 2.6 + i)) * math.exp(-y * y) * min(up * 12, 1))
    def paint(s, back, main): [rows(back, g["cell"], *g["at"], s.off[i], True) for i, g in enumerate(s.d["bits"])]


MAKE = dict(bough=Bough, shed=Shed, bridge=Bridge, lean=Lean, ropeladder=RopeLadder, deck=Deck, dangle=Dangle, rooted=Rooted)


# ================================================================ 下面只给动图用：一张画布、人、章鱼、镜头
class Paper:
    """往一屏上画。坐标是沟坐标。"""
    def __init__(s, cx, cy, w=480, h=270): s.a = np.zeros((h, w, 3), np.uint8); s.ok = np.zeros((h, w), bool); s.cx, s.cy, s.w, s.h = cx, cy, w, h; s.n = 0
    def img(s, g, x, y):
        x, y = int(x - s.cx), int(y - s.cy); h, w = g.shape[:2]; a, b, c, d = max(x, 0), max(y, 0), min(x + w, s.w), min(y + h, s.h)
        if c <= a or d <= b: return
        g = g[b - y:d - y, a - x:c - x]; m = g[..., 3] > 127; s.a[b:d, a:c][m] = g[m][:, :3]; s.ok[b:d, a:c] |= m
    def cell(s, c, x, y): s.n += 1; s.img(ATLAS[c[1]:c[1] + c[3], c[0]:c[0] + c[2]], x, y)
    def rect(s, x, y, w, h, c): s.n += 1; x, y = int(x - s.cx), int(y - s.cy); a, b, c_, d = max(x, 0), max(y, 0), min(x + w, s.w), min(y + h, s.h); (c_ > a and d > b) and (s.a[b:d, a:c_].__setitem__(slice(None), c), s.ok[b:d, a:c_].__setitem__(slice(None), True))
    def px(s, x, y, c): s.rect(x, y, 1, 1, c)


RUN, G, JUMP, FALL, CLIMB = 150., 980., 310., 460., 72.


class Her:
    """player.gd 里走、跳、爬的那几行。路是一条折线，梯子是竖的。"""
    def __init__(s, host, road, x, ladders=(), todo=(), y=None):
        s.host, s.road, s.ladders, s.todo = host, road, ladders, [list(q) for q in todo]; s.x = x; s.y = s.floor(x, y); s.vx = s.vy = 0.; s.state = "ground"; s.held = set(); s.face = 1; s.wind = 0.; s.l = None; s.t = 0.; s.jump_t = 0.
        s.anim, s.k, s.at, s.lv = "idle", 0, 0., 0; s.air_t = 0.
    def floor(s, x, y):
        best = None
        for l in s.road:
            for a, b in zip(l, l[1:]):
                if a[0] <= x <= b[0]:
                    f = lerp(a[1], b[1], (x - a[0]) / max(b[0] - a[0], 1e-6))
                    if y is None or f >= y - 6: best = f if best is None else min(best, f)
        return 9e9 if best is None else best
    def step(s, dt):
        s.t += dt; new = s._keys(dt); tap = new - s.held; s.held = new
        me = s.host.me; me.update(hit=0., jumped=False); d = ("right" in s.held) - ("left" in s.held)
        if s.state == "climb":
            v = ("down" in s.held) - ("up" in s.held); s.vy = v * CLIMB; s.y += s.vy * dt; s.x = s.l["x"] + s.l.get("slope", 0) * (s.y - s.l["y0"]); s.vx = 0.
            if s.y <= s.l["y0"] and v < 0 or s.y >= s.l["y1"] and v > 0: s.y = s.l["y0"] if v < 0 else s.l["y1"]; s.state, s.l, s.vy = "ground", None, 0.
        else:
            go = d * RUN * (1.5 if "run" in s.held else 1.); rate = RUN / (.3 if d else .2) * (2 if d and s.vx * d < 0 else 1) * (1.5 if "run" in s.held else 1); s.vx += clamp(go - s.vx, -rate * dt, rate * dt); s.face = d or s.face
            if s.state == "ground":
                for l in s.ladders:
                    if abs(l["x"] + l.get("slope", 0) * (s.y - l["y0"]) - s.x) < 7 and ("up" in s.held and abs(l["y1"] - s.y) < 4 or "down" in s.held and abs(l["y0"] - s.y) < 4): s.state, s.l = "climb", l; s.x = l["x"]; break
            if s.state != "climb":
                if "jump" in tap and s.state == "ground" and s.wind <= 0: s.wind = .1 + dt
                if s.wind > 0:
                    s.wind -= dt
                    if s.wind <= 0: s.vy = -JUMP; s.state = "air"; me["jumped"] = True
                s.x += s.vx * dt; f = s.floor(s.x, s.y)
                if s.state == "air":
                    s.vy = min(s.vy + G * dt, FALL); s.y += s.vy * dt; f = s.floor(s.x, s.y - max(s.vy, 0) * dt)
                    if s.vy > 0 and s.y >= f: s.y = f; me["hit"] = s.vy; s.vy = 0.; s.state = "ground"
                else: s.y = f
        me.update(x=s.x, y=s.y, vx=s.vx, vy=s.vy, ground=s.state == "ground", climb=None if s.l is None else s.l["thing"], crouch=s.wind > 0); s._look(dt)
    def _keys(s, dt):
        """todo 一条一条做：走 x / 跑 x（提前刹车）、等 几秒、跳、跳着走 x、爬 y。返回这一帧按着的键。"""
        while s.todo:
            q = s.todo[0]; k = q[0]
            if k == "等":
                q[1] -= dt
                if q[1] > 0: return set()
            elif k in ("走", "跑"):
                fast = 1.5 if k == "跑" else 1.; left = q[1] - s.x
                if len(q) == 2: q.append(1 if left > 0 else -1)
                if left * q[2] > s.vx**2 * .2 / (2 * RUN * fast) + .5: return {"right" if q[2] > 0 else "left"} | ({"run"} if fast > 1 else set())
                if abs(s.vx) > 1: return set()
            elif k == "冲":                                              # 跑过 x，不刹车
                if (q[1] - s.x) * (q[2] if len(q) > 2 else q.append(1 if q[1] > s.x else -1) or q[2]) > 0: return {"right" if q[2] > 0 else "left", "run"}
            elif k == "跳":
                if len(q) == 1: q.append(0)
                if q[1] == 0 or s.state == "air" or s.wind > 0: q[1] = 1; return {"jump"} | ({"right"} if s.vx > 20 else {"left"} if s.vx < -20 else set()) | ({"run"} if abs(s.vx) > 160 else set())
            elif k == "跳着":                                            # 边走边跳到 x
                if len(q) == 2: q.append(1 if q[1] > s.x else -1); return {"jump", "right" if q[2] > 0 else "left"}
                if s.state == "air" or s.wind > 0: return {"right" if q[2] > 0 else "left"} if (q[1] - s.x) * q[2] > 0 else set()
            elif k == "爬":
                if len(q) == 2: q.append(1 if q[1] > s.y else -1); return {"down" if q[2] > 0 else "up"}
                if s.state == "climb" and (q[1] - s.y) * q[2] > 0: return {"down" if q[2] > 0 else "up"}
            s.todo.pop(0)
        return set()
    # look_octo.gd 的 _free()，去掉眨眼
    def _set(s, a, k=0):
        if (a, k) != (s.anim, s.k): s.anim, s.k, s.at = a, k, 0.; s._slope()
    def _slope(s):
        if s.state != "ground": s.lv = 0 if s.state == "climb" else s.lv; return
        a, b = s.floor(s.x - 12, s.y - 9), s.floor(s.x + 12, s.y - 9); deg = 0. if max(a, b) > 1e8 else math.degrees(math.atan2(a - b, 24)) * s.face; now = abs(s.lv) if s.lv * deg > 0 else 0; n = 0
        for i in (0, 1):
            if abs(deg) >= ((5., 20.)[i] if now > i else (7.5, 22.5)[i]): n = i + 1
        w = n * (1 if deg > 0 else -1); s.lv += (w > s.lv) - (w < s.lv)
    def _look(s, dt):
        s.at += dt; m = "climb" if s.state == "climb" and s.vy else "hang" if s.state == "climb" else "crouch" if s.wind > 0 else "air" if s.state == "air" else "run" if {"left", "right"} & s.held else "stop" if abs(s.vx) > 8 else "idle"; due = s.at >= .099; s.air_t = s.air_t + dt if m == "air" else 0.
        if m in ("climb", "hang"):
            if s.anim not in ("climb", "climb_hang"): return s._set("climb")
            if s.anim == "climb_hang":
                if m == "climb": s._set("climb")
                elif s.at >= .199: s._set("climb_hang", (s.k + 1) % 4)
                return
            if due:
                if m == "hang" and s.k == 0: return s._set("climb_hang")
                s._set("climb", (s.k + ((-1 if s.vy > 0 else 1) if m == "climb" else -1 if s.k <= 3 else 1)) % 6)
            return
        if m == "crouch": return s._set("jump_crouch")
        if m == "air":
            w = [("jump_rise", 0), ("jump_rise", 1), ("jump_apex", 0), ("jump_apex", 1), ("jump_fall", 0), ("jump_fall", 1)]; k = 1 if s.vy < -120 else 2 if s.vy < -20 else 3 if s.vy < 100 else 4 if s.vy < 200 else 5; c = w.index((s.anim, s.k)) if (s.anim, s.k) in w else -1
            if c < 0: s._set(*w[0 if s.vy < 0 else k])
            elif due and clamp(k, c, c + 2) != c: s._set(*w[clamp(k, c, c + 2)])
            return
        if s.anim in ("jump_rise", "jump_apex", "jump_fall"): s._set("jump_land")
        if s.anim == "jump_land":
            if not due: return
            if m == "idle" and s.k == 0: return s._set("jump_land", 1)
            s._set("run_start", 1) if m == "run" else s._set("idle")
        if m == "run" and s.anim not in ("run", "run_start"): s._set("run_start")
        elif m == "stop" and s.anim in ("run", "run_start"): s._set("run_stop")
        elif m == "idle" and s.anim not in ("idle", "run_stop"): s._set("idle")
        dur = .2 if s.anim == "idle" else .1
        if s.at < dur - .001: return
        s.at = max(s.at - dur, 0.); s.k += 1
        if s.k >= len(OCTO["anims"][s.anim]["frames"]):
            if s.anim == "run_stop" and m == "stop": s.k -= 1; return
            s.anim = {"run_start": "run", "run_stop": "idle"}.get(s.anim, s.anim); s.k = 0
        s._slope()
    def frame(s):
        n = s.anim + {2: "_up2", 1: "_up1", 0: "", -1: "_down1", -2: "_down2"}[s.lv]; f = OCTO["anims"].get(n, OCTO["anims"][s.anim])["frames"]; k = f[s.k % len(f)]; w, h = OCTO["frame"]; g = SHEET[k // OCTO["cols"] * h:, k % OCTO["cols"] * w:][:h, :w]; ax, ay = OCTO["anchor"]
        return (g[:, ::-1], w - 1 - ax, ay) if s.face < 0 else (g, ax, ay)


OCTO = json.loads((ROOT / "art/octo/octo.json").read_text())
SHEET = rgba(ROOT / "art/octo/octo.png")
key = lambda n: next(d for d in THINGS if d["name"] == n)


class World:
    def __init__(s, names, road, x, todo, ladders=(), y=None):
        s.host = Host(); s.t = {n: MAKE[key(n)["type"]](key(n), s.host) for n in names}; [setattr(t, 'tie', s.t[t.d['tie']]) for t in s.t.values() if 'tie' in t.d]; ls = [dict(x=key(n)["x"], slope=key(n).get("slope", 0), y0=key(n)["y0"], y1=key(n)["y1"], thing=key(n)) for n in ladders]; s.her = Her(s.host, road, x, ls, todo, y)
    def step(s, dt=DT): s.her.step(dt); [t.step(dt) for t in s.t.values()]; s.host.tick(dt)
    def low(s):
        """她该画低几像素、偏几像素。离地 40 像素以内按高度慢慢收，所以起跳、落地都不会闪一下。"""
        h = s.her; me = s.host.me
        if h.l and me["foot"] >= 0: return next(t for t in s.t.values() if t.d is h.l["thing"]).her(me)
        f = h.floor(h.x, h.y); k = clamp(1 - (f - h.y) / 40, 0, 1)
        for t in s.t.values():
            if hasattr(t, "sag") and t.d["x0"] <= rnd(h.x) < t.d["x1"]: return 0, t.sag(h.x) * k      # 棚子左右晃的那一两像素，人在上头也跟着，见 feet()
        return 0, 0
    def feet(s):
        h = s.her
        if h.state == "ground":
            for t in s.t.values():
                if hasattr(t, "stand") and rnd(h.x) in range(t.d["x0"], t.d["x1"]) and abs((t.line(h.x) if hasattr(t, "line") else t.d["y"]) - h.y) < 3: return rnd(h.x) + (t.aside() if hasattr(t, "aside") else 0), t.stand(h.x)
        dx, dy = s.low(); return rnd(h.x) + dx, rnd(h.y + dy)


def layers(names):
    out = {}
    for 夹 in ("沟口", "半腰", "沟底"):
        J = json.loads((ART / 夹 / "层.json").read_text()); J = J.get("从后往前") or J["静"]; out[夹] = []
        for q in J:
            f = q.get("图")
            if not f: continue
            f = f[0] if isinstance(f, list) else f; p = next((p for p in (ART / f, ART / 夹 / f) if p.exists()), None)
            if p is None: print('少一张，跳过', f); continue
            n = p.stem; cut = BOX / "抠好的" / f"{夹}_{n}.png"
            out[夹].append(dict(n=n, a=rgba(cut if cut.exists() else p), v=q["横速"], vy=q["竖速"], at=q["左上"], cx=q.get("镜头x"), cy=q.get("镜头y"), mask=q.get("罩")))
    return out


def scene(L, blocks, cx, cy, w=None):
    """从后往前叠一屏。w=None 时只叠静的（拿来和原画比）。"""
    P = Paper(cx, cy); far = [l for l in L[blocks[-1]] if l["v"] < 1 and not l["n"].startswith(("外_", "倒影", "碎光", "11"))]; 沟底 = blocks[-1] == "沟底"
    def put(l):
        if l["cx"] and not l["cx"][0] <= cx <= l["cx"][1] or l["cy"] and not l["cy"][0] <= cy <= l["cy"][1]: return
        x = l["at"][0] - rnd(l["v"] * (cx - 1000)) + (cx if l["v"] != 1 else 1000 * 0 + cx - 1000 + 0) if l["v"] != 1 else l["at"][0]; y = l["at"][1] - rnd(l["vy"] * cy) + cy if l["vy"] != 1 else l["at"][1]; a = l["a"]
        if l["mask"]:
            if "外罩" not in l["mask"]: return
            q = Paper(cx, cy); q.img(a, x, y); m = Paper(cx, cy); m.img(MASK, 1560, 2000); z = q.ok & m.ok; P.a[z] = q.a[z]; P.ok |= z; return
        P.img(a, x, y)
    for l in far: put(l)
    if 沟底: [put(l) for l in L["沟底"] if l["n"].startswith("外_")]
    order = ["4b_湿沿", "5_崖身", "6_后排", "", "7_前排", "7b_叶", "8_脚下", "8b_小东西", "人", "8c_近岸", "10_", "12_"]
    if w: back, main = Ops(), Ops(); [t.paint(back, main) for t in w.t.values()]
    for n in order:
        if n == "": w and back.play(P)
        elif n == "人":
            if w:
                g, ax, ay = w.her.frame(); fx, fy = w.feet(); P.img(g, fx - ax, fy - ay)
                for q in w.host.grains: P.px(rnd(q[0]), rnd(q[1]), q[5])
        else:
            for b in blocks: [put(l) for l in L[b] if l["n"] == n or n in ("10_", "12_") and l["n"].startswith(n)]
            if hasattr(w, "vines") and n in ("7b_叶", "10_", "12_"): w.vines.paint({"7b_叶": "后", "10_": "远", "12_": "近"}[n], cx, cy, P.img)      # 大藤，见 vine_sim.py
        if n == "8b_小东西" and w and "茶棚" in w.t and w.t["茶棚"].d["y"] == 1250:      # 凳子、茶罐、碗柜跟着棚子走：这儿凑合着把那一块重贴一遍
            t = w.t["茶棚"]; dx, dy = rnd(t.h[0]), rnd(t.v[0])
            if dx or dy:
                l = next((l for b in blocks for l in L[b] if l["n"] == n and b == "半腰"), None)
                if l: P.a[:] = keep[0]; P.ok[:] = keep[1]; i0, i1, j0, j1 = 1740 - l["at"][0], 1950 - l["at"][0], 1200 - l["at"][1], 1250 - l["at"][1]; a = l["a"].copy(); a[j0:j1, i0:i1] = 0; P.img(a, *l["at"]); P.img(l["a"][j0:j1, i0:i1], 1740 + dx, 1200 + dy)
        if n == "8_脚下" and w: main.play(P)
        if n == "8_脚下": keep = P.a.copy(), P.ok.copy()
        if n == "8_脚下" and 沟底: P.img(rgba(ART / "筐/满筐.png"), 2627, 2213)      # 吊筐归别人，这里只摆着
    return P


class Ops:
    """先记下来再画。n：一帧画了几下。"""
    def __init__(s): s.q = []
    def cell(s, *a): s.q.append(("cell", a))
    def rect(s, *a): s.q.append(("rect", a))
    def px(s, *a): s.q.append(("px", a))
    def play(s, P): [getattr(P, n)(*a) for n, a in s.q]


MASK = rgba(ART / "沟底/外罩.png")
BRIDGE = [[1950, 1250], [2060, 1226], [2160, 1180]]
FILMS = {
    "桥": dict(names=["茶棚", "茶棚到姐妹家", "姐妹家顶到门前"], blocks=("沟口", "半腰"), road=[[[1740, 1250], *BRIDGE, [2440, 1180]]], x=1905, sec=13.4,
        todo=[("等", .6), ("走", 2050), ("等", 1.5), ("跳",), ("等", 1.6), ("走", 2185), ("等", 1.8), ("冲", 2125), ("跳",), ("跑", 1890), ("等", 9)]),
    "茶棚": dict(names=["茶棚", "茶棚到姐妹家", "菜墙到茶棚"], blocks=("沟口", "半腰"), road=[[[1440, 1240], [1590, 1262], [1740, 1250], *BRIDGE]], x=1700, sec=10,
        todo=[("等", .3), ("走", 1800), ("等", 1.6), ("跳",), ("等", 1.8), ("走", 1925), ("跳",), ("等", 9)]),
    "老吊桥": dict(names=["沟口的老吊桥"], blocks=("沟口",), road=[[[1036, 420], [1060, 420], [1500, 470], [1830, 482], [2160, 470], [2600, 420]]], x=1960, sec=12,
        todo=[("等", .3), ("走", 2080), ("等", 1.), ("跳",), ("等", 1.4), ("跑", 1560), ("等", 9)]),
    "葡萄桥": dict(names=["葡萄", "葡萄桥", "茶棚"], blocks=("沟口",), road=[[[1300, 800], [1560, 826], [1830, 836], [2100, 826], [2380, 800]]], x=2020, sec=10,
        todo=[("等", .3), ("走", 2230), ("等", .8), ("跳",), ("等", 1.4), ("跑", 1950), ("等", 9)]),
    "葡萄": dict(names=["葡萄", "葡萄桥"], blocks=("沟口",), road=[[[1300, 800], [1560, 826], [1830, 836], [2100, 826], [2380, 800]]], x=1590, sec=10,
        todo=[("等", .3), ("走", 1880), ("等", .8), ("跳",), ("等", 1.6), ("跑", 1640), ("等", 9)]),
    "垂根": dict(names=["垂根"], blocks=("半腰", "沟底"), road=[[[1470, 2030], [1820, 2030], [2100, 2030]]], x=1800, y=2030, sec=7,
        todo=[("等", .5), ("走", 2010), ("等", 9)]),
    "豆架": dict(names=["豆架"], blocks=("沟底",), road=[[[1470, 2240], [1820, 2250], [2000, 2253]]], x=1660, y=2240, sec=9,
        todo=[("等", .3), ("走", 1900), ("等", 1.2), ("跑", 1770), ("等", 9)]),
    "吊床": dict(names=["吊床1", "吊床2", "吊床3", "吊床台"], blocks=("半腰",), road=[[[1990, 1560], [2420, 1560]], [[2060, 1524], [2118, 1524]], [[2146, 1524], [2204, 1524]], [[2262, 1524], [2320, 1524]]], x=2020, sec=9,
        todo=[("等", .3), ("走", 2088), ("等", .2), ("跳",), ("等", 1.6), ("走", 2110), ("跳着", 2172), ("等", 2.), ("走", 2230), ("等", 9)]),
    "木梯": dict(names=["葱家门前到姐妹家顶", "姐妹家顶到门前"], blocks=("沟口", "半腰"), road=[[[2160, 1180], [2440, 1180]], [[2190, 1100], [2390, 1100]], [[2250, 1016], [2490, 1016]]], x=2345, y=1180, sec=8.2, ladders=["葱家门前到姐妹家顶", "姐妹家顶到门前"],
        todo=[("等", .4), ("走", 2380), ("等", .2), ("爬", 1100), ("等", .3), ("走", 2270), ("等", .3), ("爬", 1056), ("等", .9), ("爬", 1016), ("走", 2310), ("等", 9)]),
    "绳梯": dict(names=["姐妹家门前到晾叶台", "姐妹家顶到门前"], blocks=("沟口", "半腰"), road=[[[2160, 1180], [2440, 1180]], [[2200, 1370], [2450, 1370]]], x=2385, y=1180, sec=10.4, ladders=["姐妹家门前到晾叶台"],
        todo=[("等", .4), ("走", 2424), ("等", .3), ("爬", 1280), ("等", 2.0), ("爬", 1370), ("等", .2), ("走", 2360), ("等", 9)]),
    "藤台": dict(names=["藤台一", "藤台二", "姥姥家顶"], blocks=("半腰",), road=[[[1170, 1400], [1360, 1400]], [[1180, 1560], [1430, 1560]]], x=1330, y=1400, sec=10,
        todo=[("等", .4), ("走", 1240), ("等", .6), ("跳",), ("等", 1.2), ("走", 1335), ("跳着", 1395), ("等", 1.6), ("走", 1290), ("等", 9)]),
    "洗衣台": dict(names=["洗衣台"], blocks=("半腰",), road=[[[1960, 1790], [2180, 1790]]], x=1990, sec=7,
        todo=[("等", .4), ("走", 2080), ("等", .6), ("跳",), ("等", 1.6), ("走", 2150), ("等", 9)]),
    "根台": dict(names=["根台"], blocks=("半腰", "沟底"), road=[[[1980, 2010], [2190, 2010]]], x=2160, sec=7,
        todo=[("等", .4), ("走", 2080), ("等", .6), ("跳",), ("等", 1.6), ("走", 2010), ("等", 9)]),
    "葱家顶": dict(names=["葱家顶"], blocks=("沟口",), road=[[[2300, 940], [2500, 940]]], x=2330, sec=7,
        todo=[("等", .4), ("走", 2410), ("等", .6), ("跳",), ("等", 1.6), ("走", 2470), ("等", 9)]),
    "码头": dict(names=["盆码头"], blocks=("半腰", "沟底"), road=[[[2360, 2260.7], [2420, 2262], [2624, 2262]]], x=2385, sec=10.6,
        todo=[("等", .5), ("走", 2500), ("等", .8), ("跳",), ("等", 1.6), ("走", 2596), ("等", .5), ("跳",), ("等", 1.2), ("跑", 2440), ("等", 9)]),
}

def world(n): f = FILMS[n]; return World(f["names"], f["road"], f["x"], f["todo"], f.get("ladders", ()), f.get("y"))
def cam(w): return clamp(w.her.x - 240, 1000, 2280), w.her.y - 203


def film(name, out):
    f = FILMS[name]; w = world(name); L = layers(f["names"]); tmp = Path(tempfile.mkdtemp()); cx, cy = cam(w); k = 1 - math.exp(-DT / .12); n = int(f["sec"] * 60)
    for i in range(n):
        w.step(); tx, ty = cam(w); cx, cy = lerp(cx, tx, k), lerp(cy, ty, k)
        if i % 2 == 0 or "--60" in sys.argv: Image.fromarray(scene(L, f["blocks"], rnd(cx), rnd(cy), w).a).save(tmp / f"{i // (1 if '--60' in sys.argv else 2):04d}.png", compress_level=1)
    ff = ["ffmpeg", "-y", "-v", "error", "-framerate", "60" if "--60" in sys.argv else "30", "-i", str(tmp / "%04d.png")]; out = Path(out)
    subprocess.run(ff + ["-vf", "scale=iw*3:ih*3:flags=neighbor", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out.with_suffix(".mp4"))], check=True)
    subprocess.run(ff + ["-filter_complex", "fps=100/3,scale=iw*2:ih*2:flags=neighbor,split[a][b];[a]palettegen=max_colors=255:stats_mode=full[p];[b][p]paletteuse=dither=none", str(out)], check=True)
    print(out, n, "步", out.stat().st_size // 1024, "KB", tmp)


def check():
    global wave
    bad = 0; wave = lambda u, period: 0.                                # 风停着查，不然吊着的永远不停
    def say(ok, *a): nonlocal bad; bad += not ok; print("过  " if ok else "!! 没过", *a)
    # 1 走过一遍再停下，和一开始一样
    for n in FILMS:
        w = world(n); q = [Ops(), Ops()]; [t.paint(*q) for t in w.t.values()]
        for i in range(int(FILMS[n]["sec"] * 60)): w.step()
        w.her.x = -999; w.her.todo = []; w.host.me["x"] = -999
        for i in range(600): [t.step(DT) for t in w.t.values()]
        z = [Ops(), Ops()]; [t.paint(*z) for t in w.t.values()]; say(q[0].q == z[0].q and q[1].q == z[1].q, n, "走过一遍、停下以后，和没人碰过一样")
    # 2 走一遍每段动图：脚踩着板，绳不断、不粗不细，下来以后多久停
    for n in FILMS:
        w = world(n); worst = 0; gap = 0; thick = set(); off = None; quiet = {}; most = 0; jump = 0; last = None
        for i in range(int(FILMS[n]["sec"] * 60)):
            w.step(); back, main = Ops(), Ops(); [t.paint(back, main) for t in w.t.values()]; most = max(most, len(back.q) + len(main.q)); t = next((t for t in w.t.values() if "rail_c" in t.d), next(iter(w.t.values())))
            if n == "桥":
                q = [rnd(c + t.at(t.q, t.x0 + k)) for k, c in enumerate(t.d["rail_c"])]; r = [rnd(c + t.at(t.p, t.x0 + k)) for k, c in enumerate(t.d["rope_c"])]; gap = max(gap, *(abs(a - b) for a, b in zip(q, q[1:])), *(abs(a - b) - 1 for a, b in zip(r, r[1:])))      # 扶手一像素粗，只许错 1；底下的两像素粗，错 2 还连着
                if w.her.state == "ground" and t.x0 <= rnd(w.her.x) < t.x1: worst = max(worst, abs(w.feet()[1] - t.stand(w.her.x)))
            if n == "绳梯": q = [rnd(t.off(y)) for y in range(t.d["side_at"][1], t.d["side_at"][1] + t.d["side"][3])]; gap = max(gap, *(abs(a - b) for a, b in zip(q, q[1:])))
            f = w.feet()
            if last is not None and w.her.state != "climb": jump = max(jump, abs(f[1] - last[1] - (w.her.y - last[2])))
            last = (f[0], f[1], w.her.y); on = w.her.l is not None if n in ("绳梯", "木梯") else t.x0 < w.her.x < t.x1 if n == "桥" else True
            if on: off = i
            if t.rest and off is not None and i > off and n not in quiet: quiet[n] = (i - off) / 60
        say(worst == 0 and gap <= 1, n, "脚离板面最多", worst, "行；绳上挨着的两格最多错", gap, "行；人画的位置一帧里最多比走线多挪", round(jump, 1), "像素；人走后", round(quiet[n], 2) if n in quiet else "（没下来过）", "秒静下来；一帧最多画", most, "下")
    # 3 乱来：快跑来回、连着跳，数不能炸
    for n in FILMS:
        f = FILMS[n]; rg = random.Random(1); todo = [q for _ in range(60) for q in ([("冲", rg.uniform(1960, 2150)), ("跳",)] if n == "桥" else [("冲", rg.uniform(2430, 2610)), ("跳",)] if n == "码头" else [])]
        if not todo: continue
        w = World(f["names"], f["road"], f["x"], todo, (), f.get("y")); top = low = 0.
        for i in range(60 * 60):
            w.step(); t = next((t for t in w.t.values() if hasattr(t, "p" if n == "桥" else "s")), None); v = t.p if n == "桥" else [a[0] for a in t.s]; top, low = max(top, *v), min(low, *v)
        say(math.isfinite(top) and top <= 15.01 and low > -9, n, "乱跑乱跳一分钟：最低", round(top, 1), "最高", round(low, 1))
    # 4 她站在桥中间，三个轻一些的居民来回走：都压得动，不炸；人都走了照样停回原画
    w = World(["茶棚到姐妹家"], FILMS["桥"]["road"], 1905, [("走", 2050), ("等", 6), ("走", 2300), ("等", 9)]); b = w.t["茶棚到姐妹家"]; w.host.who += [w.host.body(.45) for _ in range(3)]; low = 0.; alone = 0.
    for i in range(60 * 14):
        for k, q in enumerate(w.host.who[1:]):
            t = i / 60 - k * .9; q["x"] = 1900 + 70 * t if 0 < t < 6 else 0.; q["vx"] = 70. if q["x"] else 0.; q["y"] = b.line(q["x"]); q["ground"] = True
        w.step(); low = max(low, *b.p)
        if i == 45: alone = max(b.p)
    say(b.rest and low <= 15.01 and alone > 1, "桥上再加三个居民：一个人时沉", round(alone, 1), "，都在时最低", round(low, 1), "，走完停回原样", b.rest)
    print("PASS" if not bad else "FAIL"); return bad


if __name__ == "__main__": sys.exit(check()) if sys.argv[1] == "查" else film(sys.argv[1], sys.argv[2])
