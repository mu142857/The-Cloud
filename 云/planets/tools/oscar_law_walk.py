"""法务部进出门的逐帧推演：触手照 scripts/hero.gd 的找落脚点、挪、弯重写一遍，领着走的部分照 planets/scripts/oscar_law.gd。
不开 Godot 也能量换层那一帧触手在不在门洞里，给「走进口子」「进事务所」两张分格出图。hero.gd 或 oscar_law.gd 改了走法，这里要跟着改。
  python -B planets/tools/oscar_law_walk.py          # 只量，打印换层时的数
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import oscar_metro_preview as mp  # noqa: E402

GRIP, REACH, GROPE = range(3)
SPEED, REACH_MAX, REAR, N, DT = 72.0, 52.0, 15.0, 12, 1 / 60
STEP_TIME, FOOT, STAIR, PIT, GROUND = .46, 10.0, 14.0, 32.0, 229.0
TREADS = (219.0, 209.0, 195.0)
lerp = lambda a, b, k: a + (b - a) * k
sign = lambda v: int(v > 0) - int(v < 0)


class Leg:
    def __init__(s, x, far, want, seed): s.rx, s.far, s.want, s.seed, s.st, s.t, s.dur = x, far, want, seed, GRIP, 0.0, .3


class Walker:
    """old=True：触手不收、走到就换层，和旧脚本一样，用来对照。"""
    def __init__(s, x, face, spot, far, steps=TREADS, seed=7, old=False):
        s.rng = random.Random(seed); s.x, s.y, s.vy, s.vel, s.dir, s.face = float(x), 228.0, 0.0, 0.0, 0, face; s.spot, s.far, s.steps, s.old = spot, far, steps, old
        s.tread, s.walk_to, s.led, s.led_face, s.puppet, s.inside, s.alpha = -1, None, None, face, False, False, 1.0
        s.clock = s.idle = s.walked = s.bob = s.bobv = 0.0; s.feel = 1.2; s.gy = s.y; s.legs = []; s.log = []; s.jobs = []; s.place()

    def floor(s, x):
        if s.tread < 0: return GROUND
        out = (x - s.spot) * s.far - STAIR; return s.steps[s.tread] + (6.0 * min(int(out / 8), 3) if s.tread == 2 and out > 0 else 0)

    def solid(s, x, y): return y >= s.floor(x)
    def drop(s, x, y0, reach): f = math.ceil(s.floor(x) - y0) + y0; return max(f, y0 - 40) - 1 if f < y0 + reach else None
    def root(s, l): return s.x + l.rx * s.face, s.y - 18

    def place(s):
        s.y = s.gy = s.floor(s.x) - 1; s.legs = []
        for i, (x, w) in enumerate(zip((-8, 0, 8, -6, 2, 9), (31, 38, 25, 34, 27, 40))):
            l = Leg(x, i < 3, w, i * 1.7); g = s.x + x * 2.6; l.tip = [g, s.floor(g) - 1]; l.nodes = np.tile(np.array(l.tip, float), (N, 1)); s.legs.append(l)
        for _ in range(30): [s.bend(l, .05) for l in s.legs]

    def seek(s, l, d):
        rx, ry = s.root(l); ax, ay = rx, ry + 5; best, top = None, -1e9; sv = min(abs(s.vel), SPEED * (1.15 if s.puppet else 1.7)); ahead = l.want * .85 + sv * .36 if s.dir else 17.0
        for i in range(13):
            g = lerp(-.7, 1.35, i / 12) + s.rng.uniform(-.05, .05); c, q = math.cos(g) * d, math.sin(g); k, p = 0.0, None; last = (ax, ay)
            while k < REACH_MAX + sv * .38:
                e = (ax + c * k, ay + q * k)
                if s.solid(*e): p = last; break
                last = e; k += 1.5
            if p is None or (p[0] - rx) * d < 3: continue
            v = -abs((p[0] - rx) * d - ahead) + s.rng.uniform(0, 6) - (0 if s.solid(p[0], p[1] + 2) else 7)
            for o in s.legs:
                if o is not l: w = o.goal if o.st == REACH else o.tip; v -= max(0, 9 - math.dist(w, p)) * 1.6
            if v > top: top, best = v, p
        l.frm, l.t = list(l.tip), 0.0
        if best is None: l.st, l.dur, l.goal = GROPE, s.rng.uniform(.35, .6), (rx + d * 34, ry + 10); return
        l.st, l.goal = REACH, best; px = best[0] - d * s.rng.uniform(6, 11); py = s.drop(px, min(best[1], ry) - 4, 70); l.probe = (px, py) if py is not None else (best[0] - d * 4, best[1] - 5)
        l.dur = (.27 + math.dist(l.frm, best) * .0022) / (1.0 if not s.puppet else max(1.0, abs(s.vel) / SPEED)) * (1 if s.dir else 1.7)

    def plant(s, l):
        rx = s.root(l)[0]; way = float(s.face); x = rx + np.clip(s.vel * .34, -20, 20) + way * l.want * .2
        if abs(s.vel) < 20: way = float(sign(l.rx * s.face + .1)); x = rx + way * (l.want * .16 + 2)
        l.frm = list(l.tip); l.goal = (x, s.floor(x) - 1); l.probe = (x - way * 3, l.goal[1] - 1); l.t, l.dur, l.st = 0.0, .18, REACH

    def reach(s, half):
        for i, l in enumerate(s.legs):
            if i % 2 == half:
                if s.old: d, s.dir = s.dir, 0; s.seek(l, (sign(int(l.rx * s.face))) or s.face); l.dur = .27; s.dir = d
                else: s.plant(l)

    def tidy(s):
        air = sum(l.st != GRIP for l in s.legs); near = 20 if abs(s.vel) > 20 else 10
        for l in s.legs:
            rx = s.root(l)[0]
            if l.st == GRIP:
                o = abs(l.tip[0] - rx)
                if o > near + 6 or (o > near and air < 3): s.plant(l); air += 1
                continue
            if l.st == GROPE or abs(l.goal[0] - rx) > 34: s.plant(l)
            w = np.clip(l.frm[0], rx - near - 4, rx + near + 4); l.frm[0] += np.clip(w - l.frm[0], -240 * DT, 240 * DT)

    def move(s, l):
        if l.st == GRIP: return
        l.t += DT / l.dur; d = sign(l.goal[0] - l.frm[0])
        if l.st == GROPE:
            k = 1 - math.exp(-DT * 11); l.tip[0] = lerp(l.tip[0], l.goal[0] + math.sin(l.t * 9 + l.seed) * 6, k); l.tip[1] = lerp(l.tip[1], l.goal[1] + math.cos(l.t * 7 + l.seed) * 7, k)
            if l.t >= 1: s.seek(l, s.face if s.dir else (d or 1))
            return
        if l.t < .62: k = l.t / .62; e = k * k * (3 - 2 * k); up = 7 + max(0, l.frm[1] - l.probe[1]) * .5; l.tip = [lerp(l.frm[0], l.probe[0], e) + math.sin(k * 9 + l.seed) * 2.4 * (1 - k), lerp(l.frm[1], l.probe[1], e) - math.sin(k * math.pi) * up]
        elif l.t < 1: k = (l.t - .62) / .38; e = k * k * (3 - 2 * k); l.tip = [lerp(l.probe[0], l.goal[0], e), lerp(l.probe[1], l.goal[1], e) - math.sin(k * math.pi) * 4]
        else: l.tip, l.st = list(l.goal), GRIP; return
        for _ in range(14):
            if not s.solid(*l.tip): break
            l.tip[1] -= 1

    @staticmethod
    def rad(u): return lerp(4.3, .95, u ** .95) + .5 * math.exp(-((u - .5) * 7) ** 2)

    def bend(s, l, dt):
        rx, ry = s.root(l); ry += s.bob; vx, vy = l.tip[0] - rx, l.tip[1] - ry; loose = np.clip(1 - math.hypot(vx, vy) / REACH_MAX, 0, 1); sd = sign(vx) if abs(vx) > 3 else sign(l.rx * s.face + .1)
        p0, p3 = np.array((rx, ry)), np.array(l.tip, float); c1 = p0 + (vx * .3 + sd * loose * 9, 7 + loose * 3); c2 = p3 + (-vx * .2 + sd * loose * 4, -9 - loose * 3); k = 1 - math.exp(-dt * (26 if l.st == GRIP else 20)); c = None
        bz = lambda a, b, e, f, u: a * (1 - u) ** 3 + b * 3 * u * (1 - u) ** 2 + e * 3 * u * u * (1 - u) + f * u ** 3
        if l.st == GRIP and abs(vx) >= 7:
            x = lerp(rx, l.tip[0], .42); g = s.drop(x, min(ry, l.tip[1]) - 2, 60)
            if g is not None and abs(g - l.tip[1]) <= 13 and g >= ry + 3: c = np.array((x, g - s.rad(.5) + 1.2))
        for i in range(N):
            u = i / (N - 1)
            if c is None: p = bz(p0, c1, c2, p3, u)
            elif u < .5: p = bz(p0, p0 + (vx * .06, (c[1] - ry) * .6), c + (-(l.tip[0] - c[0]) * .45, -1.5), c, u * 2)
            else: x = lerp(c[0], l.tip[0], u * 2 - 1); g = s.drop(x, min(c[1], l.tip[1]) - 9, 30); p = np.array((x, (l.tip[1] if g is None else g) - s.rad(u) + 1.2))
            if l.st != GRIP: p[0] += math.sin(s.clock * 7 + l.seed + u * 5) * 2.4 * math.sin(u * math.pi)
            for _ in range(8):
                if not s.solid(*p): break
                p[1] -= 1
            if p[1] < ry + 7: p[0] = np.clip(p[0], s.x - 9, s.x + 9)
            l.nodes[i] += (p - l.nodes[i]) * k
        l.nodes[0] = p0; l.nodes[-1] = (l.tip[0], l.tip[1] - .4)

    def step(s):
        s.clock += DT; before = s.x
        if s.puppet: v = (s.led[0] - s.x) / DT; s.vel = v if abs(v) > 4 else 0.0; s.dir = sign(int(s.vel))
        if s.dir: s.face = s.dir; s.idle = 0.0
        else: s.idle += DT
        if s.puppet: s.face = s.led_face
        f = s.face; ahead = sum(l.st == GRIP and (l.tip[0] - s.x) * f > 5 for l in s.legs); busy = sum(l.st != GRIP for l in s.legs)
        if s.puppet: s.x = s.led[0]
        else: g = s.dir * SPEED if busy < 6 else 0; r = SPEED / (.35 if s.dir else .25) * DT; s.vel += np.clip(g - s.vel, -r, r); s.x += s.vel * DT
        s.walked += abs(s.x - before); tot = w = 0.0
        for l in s.legs:
            if l.st == GRIP: k = 1 / (12 + abs(l.tip[0] - s.x)); tot += l.tip[1] * k; w += k
        goal = tot / w if w else s.y + 60 * DT
        for o in (-10, -5, 0, 5, 10, f * 15, f * 22, f * 29):
            g = s.drop(s.x + o, s.y - 34, 60)
            if g is not None: goal = min(goal, g + 6)
        s.gy = lerp(s.gy, goal, 1 - math.exp(-DT * 9)); s.vy += ((s.gy - s.y) * 130 - s.vy * 22) * DT; s.y += s.vy * DT
        if s.puppet: s.y = float(np.clip(s.y, s.led[1] - 9, s.led[1] + 4))
        worst, wk = None, 0.0
        for l in s.legs:
            if l.st != GRIP: continue
            rx, ry = s.root(l); lag = (rx - l.tip[0]) * f - REAR if s.dir else abs(l.tip[0] - rx) - 24; k = max(lag, math.hypot(rx - l.tip[0], ry - l.tip[1]) - REACH_MAX)
            if k > wk: wk, worst = k, l
        if worst is None and s.dir and ahead < 2 and busy < 3:
            for l in s.legs:
                if l.st == GRIP and (worst is None or (l.tip[0] - worst.tip[0]) * f < 0): worst = l
        if worst is not None and (busy < 3 or wk > 9): s.seek(worst, s.dir or sign(int(s.root(worst)[0] - worst.tip[0])) or 1)
        elif not s.dir and not busy and s.idle > s.feel: s.feel = s.idle + s.rng.uniform(.9, 2.4); l = s.legs[s.rng.randint(0, 5)]; s.seek(l, 1 if l.rx * f > 0 else -1)
        for l in s.legs:
            was = l.st; s.move(l)
            if was == REACH and l.st == GRIP: s.bobv += 26
        s.bobv += (-s.bob * 210 - s.bobv * 15) * DT; s.bob = float(np.clip(s.bob + s.bobv * DT, -1, 2))
        for l in s.legs: s.bend(l, DT)

    # ---- 领着走：每个都是生成器，一次 yield 一帧
    def wait(s, t):
        for _ in range(max(1, round(t / DT))): yield

    def walk(s, x):
        s.walk_to = x; last = s.x
        while abs(s.x - x) > 1.5 and (s.x - x) * (last - x) > 0 or last == s.x and abs(s.x - x) > 1.5: last = s.x; yield
        s.walk_to = None; s.dir = 0; s.vel = 0.0

    def settle(s):
        for _ in range(45):
            if all(l.st == GRIP and abs(l.tip[0] - s.led[0]) <= 23 for l in s.legs): return
            yield

    def hold(s):
        s.led = [s.x, GROUND - 1]; s.led_face = s.face; s.puppet = True
        if not s.old: s.reach(0); yield from s.wait(.1); s.reach(1); yield from s.settle()
        s.inside = True; s.note("换到墙后")

    def climb(s, to, x):
        up = to > s.tread; y = (GROUND if to < 0 else s.steps[to]) - 1; y = y - 6 if up else y; x0, y0 = s.led; wait = 0 if up else .12; n = round(STEP_TIME / DT)
        for i in range(n):
            t = (i + 1) * DT
            if i == (round(.12 / DT) if up else 0): s.tread = to; s.reach(0)
            if i == (round(.12 / DT) if up else 0) + round(.13 / DT): s.reach(1)
            q = np.clip((t - wait) / .3, 0, 1); s.led = [lerp(x0, x, t / STEP_TIME), lerp(y0, y, .5 - .5 * math.cos(q * math.pi))]; yield

    def deck(s, x): return s.steps[s.tread] - 1 + .75 * max(0, (x - s.spot) * s.far - STAIR - 2)

    def turn(s, face):
        if face != s.face and not s.old:
            for l in s.legs: l.rx = -l.rx
        s.face = s.led_face = face

    def lead(s, x, t, face):
        s.turn(face); x0 = s.led[0]
        for i in range(round(t / DT)): v = lerp(x0, x, (i + 1) * DT / t); s.led = [v, s.deck(v)]; yield

    def note(s, what): s.log.append((what, s.clock, s.x, [(round(l.tip[0] - s.x, 1), l.st) for l in s.legs]))

    def go_in(s):
        f = s.far; yield from s.walk(s.spot - f * (-12 if s.old else FOOT)); yield from s.hold(); s.turn(-f)
        for i, u in enumerate((-6, 0, 6) if s.old else (11, 12.5, 14)): yield from s.climb(i, s.spot - f * u)
        yield from s.lead(s.led[0], .16, f); yield from s.lead(s.spot + f * PIT, .95, f)

    def come_out(s):
        f = s.far; s.tread = 2; x = s.spot + f * PIT; s.x = x; s.led = [x, s.deck(x)]; s.led_face = -f; s.puppet = s.inside = True; s.place(); s.y = s.led[1]
        yield from s.lead(s.spot - f * 14, .95, -f)
        for i, u in ((1, 12.5), (0, 11), (-1, FOOT)): yield from s.climb(i, s.spot - f * u)
        yield from s.settle(); s.note("换回街上"); s.inside = s.puppet = False; yield

    def office_in(s): yield from s.walk(s.spot); yield from s.wait(.28); yield from s.hold(); yield from s.climb(0, s.spot)

    def office_out(s):
        s.tread = 0; s.led = [s.spot, s.steps[0] - 1]; s.led_face = 1; s.puppet = s.inside = True; s.x = s.spot; s.place(); yield from s.wait(.32); yield from s.climb(-1, s.spot); yield from s.settle(); s.note("换回街上"); s.inside = s.puppet = False; yield

    def run(s, job):
        """一帧一帧往下走，每帧交出自己。"""
        for _ in job:
            if s.walk_to is not None: s.dir = sign(int(s.walk_to - s.x))
            if not s.old and s.puppet: s.tidy()
            s.step(); yield s

    # ---- 画
    def tube(s, l):
        q = l.nodes; pts = []
        for i in range(N - 1):
            a, b, pre, post = q[i], q[i + 1], q[max(i - 1, 0)], q[min(i + 2, N - 1)]
            for j in range(4): t = j / 4; pts.append(.5 * (2 * a + (b - pre) * t + (2 * pre - 5 * a + 4 * b - post) * t * t + (3 * a - pre - 3 * b + post) * t ** 3))
        e = q[-1].copy(); pts.append(e.copy()); sd = sign(q[-1][0] - q[0][0]) if abs(q[-1][0] - q[0][0]) > 2 else s.face; g = 0.0
        for _ in range(5): g += .35 if l.st == GRIP else math.sin(s.clock * 13 + l.seed) * .9; e = e + (math.cos(g) * sd, -math.sin(g)); pts.append(e)
        return np.array(pts)

    def draw(s, o, cam, mul):
        """o 是世界坐标的画面（y 从 0 起），cam 是左沿。"""
        x0, y0 = round(s.x) - 92, round(s.y) - 100; im = np.zeros((150, 184, 4), np.uint8); hem = 87 + round(s.bob); yy, xx = np.mgrid[:150, :184]
        for l in sorted(s.legs, key=lambda l: not l.far):
            p = s.tube(l) - (x0, y0); n = len(p); best = np.full((150, 184), 9.0); lv = np.zeros((150, 184), int); hi = 4 if l.far else 5
            for i, (cx, cy) in enumerate(p):
                r = s.rad(i / (n - 1)); wx, wy = (xx - cx) / r, (yy - cy) / r; d = np.hypot(wx, wy); k = (d <= 1) & (d < best); best[k] = d[k]
                v = np.round((wx * -.502 + wy * -.622 + np.sqrt(np.maximum(0, 1 - d * d)) * .602 + .55) / 1.5 * hi).clip(0, hi).astype(int); v = np.where((wy > .62) & (i > n * .4), np.maximum(v - 1, 0), v); lv[k] = v[k]
            k = (best < 9) & (yy >= hem); im[k] = np.dstack([np.array(mp.SKIN)[lv], np.full((150, 184), 255)])[k]
        fr = 7 + int(s.walked / 7) % 8 if abs(s.vel) > 8 else int(s.clock / .2) % 6; b = mp.pic("art/characters/hero/hero_small.png")[:72, fr * 80:fr * 80 + 80]; b = b[:, ::-1] if s.face < 0 else b; ox, oy = 92 - (41 if s.face < 0 else 38), 34 + round(s.bob)
        t = im[oy:oy + 72, ox:ox + 80]; k = b[..., 3] > 0; t[k] = b[k]; h, w = o.shape[:2]
        for y in range(150):
            for x in np.nonzero(im[y, :, 3])[0]:
                X, Y = x + x0 - cam, y + y0
                if 0 <= X < w and 0 <= Y < h: o[Y, X] = o[Y, X] * (1 - s.alpha) + im[y, x, :3] * np.array(mul) * s.alpha
        return im, x0, y0


if __name__ == "__main__":
    for name, spot, far, steps, a, b, start in (("东口", 1370, 1, TREADS, -42, 46, 1310), ("西口", 92, -1, TREADS, -46, 42, 150), ("事务所", 458, -1, (214.0,), -25, 25, 400)):
        for old in ((True, False) if len(steps) > 1 else (False,)):
            bad, cnt, far_ = {}, {}, {}
            for seed in range(20):
                for way in ("in", "out") if not old else ("in",):
                    w = Walker(start + seed * 3, sign(spot - start), spot, far, steps, seed, old); job = {("in", 3): w.go_in, ("out", 3): w.come_out, ("in", 1): w.office_in, ("out", 1): w.office_out}[way, len(steps)]
                    for _ in w.run(job()): pass
                    for what, _, x, tips in w.log:
                        cnt[what] = cnt.get(what, 0) + 1; bad[what] = bad.get(what, 0) + any(not a <= (x + t[0] - spot) <= b for t in tips); far_[what] = max(far_.get(what, 0), max(abs(t[0]) for t in tips))
            print(name, "旧走法" if old else "新走法", {k: f"{cnt[k]} 次里 {bad[k]} 次有触手在门洞外，最远离身子 {far_[k]} 格" for k in cnt})
