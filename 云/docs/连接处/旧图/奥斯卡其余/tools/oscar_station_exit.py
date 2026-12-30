"""商业城站台出站、回来那段路的离线推演。不开引擎：scripts/hero.gd 的触手照抄一份，oscar_station.gd 的台阶、走法、淡出也照抄，
看脚踩在哪一级、身子有没有突然跳。改了那两个脚本里对应的数，这里要跟着改。给 oscar_station_preview.py 拼「进游戏」那张图用。
"""
import math
import random

import numpy as np

import oscar_station_preview as pv

FLOOR, STEP_X, WIDE, TIME, CORNER = 218.0, 98.0, 6.0, .46, 72.0
TREADS = (200.0, 189.0, 178.0, 162.0)
GRIP, REACH, GROPE = range(3)
N, REACH_MAX, REAR, SPEED = 12, 52.0, 15.0, 72.0
SKIN = [(74, 34, 52), (107, 47, 60), (140, 64, 64), (169, 85, 63), (194, 109, 75), (215, 138, 94)]
CUP = (223, 165, 130)
sign = lambda v: int(v > 0) - int(v < 0)
clamp = lambda v, a, b: max(a, min(b, v))
rnd = lambda v: math.floor(v + .5)


class Leg:
    pass


class Hero:
    def __init__(s, x, ground):
        s.ground, s.rng = ground, random.Random(7)
        s.facing, s.dir, s.vel, s.puppet, s.to, s.face = 1, 0, 0., False, (x, 218.), 1
        s.clock = s.idle = s.walked = s.anim = s.hem = s.bob = s.bobv = 0.; s.feel_at = 1.2
        s.place(x, 218.)

    def solid(s, x, y): return y >= s.ground(x)

    def drop(s, x, y0, reach):
        y = y0
        while y < y0 + reach:
            if s.solid(x, y):
                while s.solid(x, y - 1) and y > y0 - 40: y -= 1
                return y - 1
            y += 1

    def feel(s, a, d, reach):
        p, t = a, 0.
        while t < reach:
            q = (a[0] + d[0] * t, a[1] + d[1] * t)
            if s.solid(*q): return p
            p = q; t += 1.5

    def place(s, x, y):
        s.x = x; s.y = s.drop(x, y - 60, 200); s.vy = 0.; s.goal_y = s.y; s.vel = 0.; s.legs = []
        for i in range(6):
            l = Leg(); xs = (-8, 0, 8, -6, 2, 9)[i]
            l.root, l.far, l.want, l.seed, l.st, l.t, l.dur = (xs, -18.), i < 3, (31, 38, 25, 34, 27, 40)[i], i * 1.7, GRIP, 0., .4
            gx = x + xs * 2.6; l.tip = (gx, s.drop(gx, s.y - 30, 80) or s.y); l.frm = l.probe = l.goal = l.tip; l.nodes = [l.tip] * N; s.legs.append(l)
        for _ in range(30):
            for l in s.legs: s.bend(l, .05)

    def rt(s, l): return s.x + l.root[0] * s.facing, s.y + l.root[1]

    def follow(s, x, y, face):
        jump = math.dist((x, y), (s.x, s.y)) > 40 or not s.puppet
        s.puppet, s.to, s.face = True, (x, y), face
        if jump: s.facing = face; s.place(x, y)

    def step(s, dt):
        s.clock += dt; s.anim += dt
        if s.puppet:
            v = (s.to[0] - s.x) / dt; s.vel = v if abs(v) > 4 else 0.; s.dir = sign(s.vel)
        if s.dir: s.facing = s.dir; s.idle = 0.
        else: s.idle += dt
        if s.puppet: s.facing = s.face
        f = s.facing; busy = sum(l.st != GRIP for l in s.legs); ahead = sum(l.st == GRIP and (l.tip[0] - s.x) * f > 5 for l in s.legs)
        if s.puppet: s.walked += abs(s.to[0] - s.x); s.x = s.to[0]
        else:
            g = s.dir * SPEED; k = SPEED / (.35 if s.dir else .25) * dt; s.vel += clamp(g - s.vel, -k, k); s.x += s.vel * dt; s.walked += abs(s.vel) * dt
        s.height(dt)
        worst, wk = None, 0.
        for l in s.legs:
            if l.st != GRIP: continue
            r = s.rt(l); lag = (r[0] - l.tip[0]) * f if s.dir else abs(l.tip[0] - r[0]) - 24
            k = max(lag - (REAR if s.dir else 0), math.dist(r, l.tip) - REACH_MAX)
            if k > wk: wk, worst = k, l
        if worst is None and s.dir and ahead < 2 and busy < 3:
            for l in s.legs:
                if l.st == GRIP and (worst is None or (l.tip[0] - worst.tip[0]) * f < 0): worst = l
        if worst is not None and (busy < 3 or wk > 9): s.seek(worst, s.dir or sign(int(s.rt(worst)[0] - worst.tip[0])))
        elif not s.dir and not busy and s.idle > s.feel_at:
            s.feel_at = s.idle + s.rng.uniform(.9, 2.4); l = s.rng.choice(s.legs); s.seek(l, 1 if l.root[0] * f > 0 else -1)
        for l in s.legs:
            was = l.st; s.move(l, dt)
            if was == REACH and l.st == GRIP: s.bobv += 26
        s.bobv += (-s.bob * 210 - s.bobv * 15) * dt; s.bob = clamp(s.bob + s.bobv * dt, -1, 2)
        for l in s.legs: s.bend(l, dt)

    def height(s, dt):
        a = w = 0.
        for l in s.legs:
            if l.st == GRIP: k = 1 / (12 + abs(l.tip[0] - s.x)); a += l.tip[1] * k; w += k
        goal = a / w if w else s.y + 60 * dt
        for ox in (-10, -5, 0, 5, 10, s.facing * 15, s.facing * 22, s.facing * 29):
            g = s.drop(s.x + ox, s.y - 34, 60)
            if g is not None: goal = min(goal, g + 6)
        s.goal_y += (goal - s.goal_y) * (1 - math.exp(-dt * 9)); s.vy += ((s.goal_y - s.y) * 130 - s.vy * 22) * dt; s.y += s.vy * dt
        if s.puppet: s.y = clamp(s.y, s.to[1] - 9, s.to[1] + 4)

    def seek(s, l, d):
        r = s.rt(l); a = (r[0], r[1] + 5); best, score = None, -1e9; sv = min(abs(s.vel), SPEED * (1.15 if s.puppet else 1.7))
        ahead = l.want * .85 + sv * .36 if s.dir else 17
        for i in range(13):
            an = -.7 + 2.05 * i / 12 + s.rng.uniform(-.05, .05); p = s.feel(a, (math.cos(an) * d, math.sin(an)), REACH_MAX + sv * .38)
            if p is None or (p[0] - r[0]) * d < 3: continue
            c = -abs((p[0] - r[0]) * d - ahead) + s.rng.uniform(0, 6)
            if not s.solid(p[0], p[1] + 2): c -= 7
            for o in s.legs:
                if o is not l: c -= max(0, 9 - math.dist(o.goal if o.st == REACH else o.tip, p)) * 1.6
            if c > score: score, best = c, p
        l.frm, l.t = l.tip, 0.
        if best is None: l.st, l.dur, l.goal = GROPE, s.rng.uniform(.35, .6), (r[0] + d * 34, r[1] + 10); return
        l.st, l.goal = REACH, best; px = best[0] - d * s.rng.uniform(6, 11); py = s.drop(px, min(best[1], r[1]) - 4, 70)
        l.probe = (px, py) if py is not None else (best[0] - d * 4, best[1] - 5)
        l.dur = (.27 + math.dist(l.frm, best) * .0022) / (max(1, abs(s.vel) / SPEED) if s.puppet else 1) * (1 if s.dir else 1.7)

    def move(s, l, dt):
        if l.st == GRIP: return
        l.t += dt / l.dur; mix = lambda a, b, k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        if l.st == GROPE:
            g = (l.goal[0] + math.sin(l.t * 9 + l.seed) * 6, l.goal[1] + math.cos(l.t * 7 + l.seed) * 7); l.tip = mix(l.tip, g, 1 - math.exp(-dt * 11))
            if l.t >= 1: s.seek(l, s.facing if s.dir else (sign(l.goal[0] - l.frm[0]) or 1))
            return
        if l.t < .62:
            k = l.t / .62; p = mix(l.frm, l.probe, k * k * (3 - 2 * k)); up = 7 + max(0, l.frm[1] - l.probe[1]) * .5
            l.tip = (p[0] + math.sin(k * 9 + l.seed) * 2.4 * (1 - k), p[1] - math.sin(k * math.pi) * up)
        elif l.t < 1: k = (l.t - .62) / .38; p = mix(l.probe, l.goal, k * k * (3 - 2 * k)); l.tip = (p[0], p[1] - math.sin(k * math.pi) * 4)
        else: l.tip, l.st = l.goal, GRIP; return
        for _ in range(14):
            if not s.solid(*l.tip): break
            l.tip = (l.tip[0], l.tip[1] - 1)

    def touch(s, r, tip):
        if abs(tip[0] - r[0]) < 7: return None
        x = r[0] + (tip[0] - r[0]) * .42; g = s.drop(x, min(r[1], tip[1]) - 2, 60)
        return None if g is None or abs(g - tip[1]) > 13 or g < r[1] + 3 else (x, g - rad(.5) + 1.2)

    def bend(s, l, dt):
        r = s.rt(l); r = (r[0], r[1] + s.bob); vx, vy = l.tip[0] - r[0], l.tip[1] - r[1]; loose = clamp(1 - math.hypot(vx, vy) / REACH_MAX, 0, 1)
        side = sign(vx) if abs(vx) > 3 else sign(l.root[0] * s.facing + .1)
        c1 = (r[0] + vx * .3 + side * loose * 9, r[1] + 7 + loose * 3); c2 = (l.tip[0] - vx * .2 + side * loose * 4, l.tip[1] - 9 - loose * 3)
        k = 1 - math.exp(-dt * (26 if l.st == GRIP else 20)); c = s.touch(r, l.tip) if l.st == GRIP else None
        bz = lambda a, b, d, e, u: tuple((1 - u) ** 3 * a[i] + 3 * (1 - u) ** 2 * u * b[i] + 3 * (1 - u) * u * u * d[i] + u ** 3 * e[i] for i in (0, 1))
        for i in range(N):
            u = i / (N - 1)
            if c is None: p = bz(r, c1, c2, l.tip, u)
            elif u < .5: p = bz(r, (r[0] + vx * .06, r[1] + (c[1] - r[1]) * .6), (c[0] - (l.tip[0] - c[0]) * .45, c[1] - 1.5), c, u * 2)
            else: x = c[0] + (l.tip[0] - c[0]) * (u * 2 - 1); g = s.drop(x, min(c[1], l.tip[1]) - 9, 30); p = (x, (l.tip[1] if g is None else g) - rad(u) + 1.2)
            px, py = p
            if l.st != GRIP: px += math.sin(s.clock * 7 + l.seed + u * 5) * 2.4 * math.sin(u * math.pi)
            for _ in range(8):
                if not s.solid(px, py): break
                py -= 1
            if py < r[1] + 7: px = clamp(px, s.x - 9, s.x + 9)
            q = l.nodes[i]; l.nodes[i] = (q[0] + (px - q[0]) * k, q[1] + (py - q[1]) * k)
        l.nodes[0] = r; l.nodes[-1] = (l.tip[0], l.tip[1] - .4)

    def draw(s, v, cam=0, alpha=1.):
        """画到 pv.View 上。大衣用原图，灯光只乘一个暖色，下摆不甩。"""
        X, Y = rnd(s.x), rnd(s.y); im = np.zeros((150, 184, 4), np.uint8); hem = 100 - 13 + rnd(s.bob)
        for l in [l for l in s.legs if l.far] + [l for l in s.legs if not l.far]:
            n = [np.array(p) for p in l.nodes]; pts = []
            for i in range(N - 1):
                a, b, p, q = n[i], n[i + 1], n[max(i - 1, 0)], n[min(i + 2, N - 1)]
                for t in (0, .25, .5, .75): pts.append(.5 * (2 * a + (b - p) * t + (2 * p - 5 * a + 4 * b - q) * t * t + (3 * a - p - 3 * b + q) * t ** 3) + (92 - X, 100 - Y))
            e = n[-1] + (92 - X, 100 - Y); pts.append(e); a = 0.; side = sign(n[-1][0] - n[0][0]) if abs(n[-1][0] - n[0][0]) > 2 else s.facing
            for _ in range(5): a += .35 if l.st == GRIP else math.sin(s.clock * 13 + l.seed) * .9; e = e + (math.cos(a) * side, -math.sin(a)); pts.append(e)
            best = {}; m = len(pts); hi = 4 if l.far else 5
            for i, c in enumerate(pts):
                r = rad(i / (m - 1))
                for y in range(math.floor(c[1] - r), math.ceil(c[1] + r) + 1):
                    for x in range(math.floor(c[0] - r), math.ceil(c[0] + r) + 1):
                        q = math.dist((x, y), c) / r
                        if q <= 1 and 0 <= x < 184 and 0 <= y < 150 and ((x, y) not in best or q < best[x, y][0]): best[x, y] = (q, i, r)
            for (x, y), (_, i, r) in best.items():
                if y < hem: continue
                wx, wy = (x - pts[i][0]) / r, (y - pts[i][1]) / r; z = math.sqrt(max(0, 1 - wx * wx - wy * wy)); lv = clamp(rnd((-.502 * wx - .622 * wy + .602 * z + .55) / 1.5 * hi), 0, hi)
                if y < hem + 2 and abs(x - 92) < 13: lv = max(lv - 1, 0)
                if wy > .62 and i > m * .4: lv = max(lv - 1, 0)
                im[y, x] = (*(CUP if not l.far and i > m * .35 and i % 4 < 1 and .35 < wy < .95 else SKIN[lv]), 255)
        fr = 7 + int(s.walked / 7) % 8 if abs(s.vel) > 8 else int(s.anim / .2) % 6
        c = pv.load('art/characters/hero/hero_small.png')[:72, fr * 80:fr * 80 + 80]
        if s.facing < 0: c = c[:, ::-1]
        x0 = 92 - (41 if s.facing < 0 else 38); y0 = 34 + rnd(s.bob); k = c[..., 3] > 0; im[y0:y0 + 72, x0:x0 + 80][k] = c[k]
        o = v.a.copy(); v.put(im, X - 92 - cam, Y - 100, (.98, .92, .84)); v.a = o + (v.a - o) * alpha


def rad(u): return 4.3 + (.95 - 4.3) * u ** .95 + .5 * math.exp(-((u - .5) * 7) ** 2)


class Walk:
    """oscar_station.gd 里 _ground / _step / _go_up / _come_down 的样子。each(名字, 秒, 主角, 门厅里吗, 主角几成, 黑幕几成) 每帧叫一次。"""
    def __init__(s, x, each): s.tread, s.inside, s.each, s.t, s.y = -1, False, each, 0., FLOOR; s.h = Hero(x, s.ground)
    def ground(s, x): return FLOOR if s.tread < 0 else TREADS[s.tread]
    def tick(s, name, alpha=1., veil=0.): (s.inside or name == "走到台阶前") and s.tidy(); s.h.step(1 / 60); s.t += 1 / 60; s.each(name, s.t, s.h, s.inside, alpha, veil)
    def lead(s, name, b, sec, face, fade=lambda t: (1., 0.)):
        a = s.h.to[0]; n = round(sec * 60)
        for i in range(n): s.h.follow(a + (b - a) * (.5 - .5 * math.cos(math.pi * (i + 1) / n)), s.y, face); s.tick(name, *fade((i + 1) / 60))
    def reach(s, half):
        for i, l in enumerate(s.h.legs):
            if i % 2 == half: s.plant(l)
    def tidy(s):
        air = sum(l.st != GRIP for l in s.h.legs)
        for l in s.h.legs:
            r = rnd(s.h.x) + l.root[0] * s.h.facing; far = abs(l.tip[0] - r)
            if l.st == GRIP:
                if far > 14 or far > 10 and air < 3: s.plant(l); air += 1
                continue
            if l.st == GROPE or abs(l.goal[0] - r) > 30: s.plant(l)
            l.frm = (l.frm[0] + clamp(clamp(l.frm[0], r - 14, r + 14) - l.frm[0], -4, 4), l.frm[1])
    def plant(s, l):
        h = s.h; r = rnd(h.x) + l.root[0] * h.facing; way = h.facing; x = r + clamp(h.vel * .2, -12, 12) + way * l.want * .15
        if abs(h.vel) < 20: way = sign(l.root[0] * h.facing + .1); x = r + way * (l.want * .22 + 3)
        l.frm = l.tip; l.goal = (x, s.ground(0) - 1); l.probe = (x - way * 3, s.ground(0) - 2); l.t, l.dur, l.st = 0., .18, REACH
    def go(s, name, to, x):
        up = to > s.tread; y1 = (FLOOR if to < 0 else TREADS[to]) + (-6 if up else 4); a, y0, n = s.h.to[0], s.y, round(TIME * 60); d = 5 if up else 9
        for i in range(n):
            t = (i + 1) / 60; s.y = y0 + (y1 - y0) * (.5 - .5 * math.cos(math.pi * clamp(t / .3, 0, 1)))
            if i == d: s.tread = to; s.reach(0)
            if i == d + 6: s.reach(1)
            s.h.follow(a + (x - a) * (i + 1) / n, s.y, s.h.face); s.tick(name)
    def go_up(s):
        x, h = STEP_X, s.h; h.dir = sign(x - h.x)
        while abs(h.x - x) > 1.5 and (h.x - x) * h.dir < 0: s.tick("走到台阶前")
        h.dir = 0; h.vel = 0.; s.inside = h.puppet = True; h.to = (h.x, FLOOR); h.face = 1
        for i in range(4): s.go(f"第 {i + 1} 级" if i < 3 else "平台", i, STEP_X + WIDE * (i + 1))
        
        for i in range(13):
            h.face = h.facing = -1
            if i in (0, 6): s.reach(i // 6)
            h.follow(h.to[0], s.y, -1); s.tick("转身")
        s.lead("往左走进暖光", CORNER, 1.15, -1, lambda t: (clamp(1 - (t - .66) / .42, 0, 1), clamp((t - .8) / .46, 0, 1)))
    def come_down(s):
        s.inside, s.tread, s.y = True, 3, TREADS[3]; s.h.puppet = False; s.h.to = (CORNER, s.y); s.lead("从拐角出来", STEP_X, .6, 1, lambda t: (clamp(t / .4, 0, 1), clamp(1 - t / .32, 0, 1)))
        for i in (2, 1, 0, -1): s.go("下台阶", i, s.h.to[0] + WIDE)
        s.inside = s.h.puppet = False; s.h.dir = 0; s.h.vel = 0.
        for _ in range(30): s.tick("交给玩家")


def stand(x, left=False):
    """站着的主角，触手已经扒好。"""
    h = Hero(x, lambda _: FLOOR); h.facing = -1 if left else 1; h.place(x, FLOOR)
    for _ in range(20): h.step(1 / 60)
    return h


def main():
    """路人和定调图并排（左定调，右游戏），站台别的机位，探监区那一屏，出站 6 格。"""
    from PIL import Image, ImageDraw
    old = Image.open(pv.ROOT / "planets/docs/奥斯卡商业城站台_红金定调.png").convert("RGB")      # 下半张是通过的那版，放大了 3 倍
    old = old.crop((0, 866, 2280, 1676)).resize((760, 270), 0)
    cams = []
    for c, x in ((280, 592), (140, 420)):
        cams += [(f"定调图，镜头 {c}", old.crop((c, 0, c + 480, 270))), (f"游戏，镜头 {c}", pv.central(c, walker=stand(x), t=0.))]
    cams += [(f"游戏，镜头 {c}，{n}", pv.central(c, walker=stand(x, left), t=t)) for c, x, left, t, n in ((0, 190, True, 0., "刚回来"), (70, 310, True, 41., "老鼠走过来"), (210, 450, False, 84., "乌龟走过来"))]
    cams.append(("探监区，墩子上的灰售票机（没动）", pv.visit(108, walker=stand(318))))
    every = []; Walk(150, lambda n, t, h, inside, a, v: every.append((n, t, pv.central(0, walker=h, stairs=inside, alpha=a, veil=v, t=t))) if n != "走到台阶前" and round(t * 60) % 3 == 0 else None).go_up()
    first = lambda n, k: next(e for e in every if e[0] == n and e[1] >= k)
    t0 = every[0][1]; pick = [first("第 1 级", t0 + .3), first("第 2 级", t0 + .75), first("第 3 级", t0 + 1.25), first("平台", t0 + 1.7), first("往左走进暖光", t0 + 2.55), first("往左走进暖光", t0 + 2.85)]
    o = Image.new("RGB", (1932, 4 * 566 + 2 * 566), (22, 20, 24)); d = ImageDraw.Draw(o); d.fontmode = "1"
    for i, (n, m) in enumerate(cams):
        x, y = i % 2 * 972, i // 2 * 566; o.paste(m.resize((960, 540), 0), (x, y + 24)); d.text((x + 6, y + 12), n, font=pv.FONT, fill=(225, 215, 200), anchor="lm")
    for i, (n, t, m) in enumerate(pick):
        x, y = i % 3 * 646, 4 * 566 + i // 3 * 566; o.paste(m.crop((0, 50, 213, 230)).resize((639, 540), 0), (x, y + 24)); d.text((x + 6, y + 12), f"出站 {i + 1}  {n}", font=pv.FONT, fill=(225, 215, 200), anchor="lm")
    o.save(pv.ROOT / "planets/docs/奥斯卡商业城站台_进游戏.png")


if __name__ == "__main__":
    main()
