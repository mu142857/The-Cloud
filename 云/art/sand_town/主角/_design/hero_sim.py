"""主角（穿大衣的章鱼）的 Python 版，只用来不开 Godot 出样板。算法照 云/scripts/hero.gd 一段一段搬，名字也一样；图用 hero_small.png。
和原件不同的地方都标了「砂岩」。solid = f(x, y) -> 是不是实的，坐标是「槐树下」那套。"""
import math, random
from pathlib import Path
import numpy as np
from PIL import Image
Y = Path(__file__).resolve().parents[4]
SHEET = np.array(Image.open(Y / "art/characters/hero/hero_small.png").convert("RGBA"))
FW, FH, FOOT = 80, 72, (38, 66)
def eyes(a):
    """砂岩：原大要看得清眼睛朝哪边。眼睛从一行加成两行，瞳孔放在脸朝的那一头；帽檐底下那半张脸提一档"""
    a = a.copy(); c = a[..., :3]; am = np.all(c == (220, 150, 50), -1) | np.all(c == (245, 201, 92), -1); am[28:] = False; dark = np.all(c == (107, 47, 60), -1); dark[33:] = False; c[dark] = (128, 58, 62)
    for y, x in zip(*np.nonzero(am & ~np.roll(am, 1, 1))):
        n = 1
        while am[y, x + n]: n += 1
        c[y, x:x + n] = (245, 201, 92); c[y + 1, x:x + n] = (220, 150, 50); c[y:y + 2, x + n - 1] = (30, 20, 36)
    return a
SHEET = eyes(SHEET)
SPEED, START, STOP, FAST, REACH_MAX, REAR = 150., .3, .2, 1.5, 47., 15.      # 砂岩：走多快归 player.gd（150，快走 225），原件是 72
CW, CH, CO, N = 184, 150, (92, 100), 12
GRIP, REACH, GROPE = 0, 1, 2
STRETCH = 45.                                                  # 一条触手最多拉这么长（根到尖儿的直线）
SKIN = np.array([(74, 34, 52), (107, 47, 60), (140, 64, 64), (169, 85, 63), (194, 109, 75), (215, 138, 94)], np.uint8)
CUP = (223, 165, 130); LIGHT = (-.502, -.622, .602)
lerp = lambda a, b, k: a + (b - a) * k
clamp = lambda v, a, b: max(a, min(b, v))
def toward(a, b, d): return b if abs(b - a) <= d else a + math.copysign(d, b - a)
def bez(a, b, c, d, t): u = 1 - t; return a * u ** 3 + b * 3 * u * u * t + c * 3 * u * t * t + d * t ** 3
def cubic(a, b, pre, post, t): return .5 * (a * 2 + (b - pre) * t + (pre * 2 - a * 5 + b * 4 - post) * t * t + (a * 3 - pre - b * 3 + post) * t ** 3)
V = lambda x, y: complex(x, y)                 # 复数当二维向量用，快
def rnd(v): return math.floor(abs(v) + .5) * (1 if v >= 0 else -1)
class Leg: pass
class Hero:
    def __init__(s, solid, x, y, facing=1, seed=7):
        s.solid = solid; s.r = random.Random(seed); s.facing = facing; s.dir = 0; s.fast = False
        s.clock = s.idle = s.walked = s.anim = s.vy = s.vel = s.hem_x = s.hem_v = s.bob = s.bob_v = 0.; s.kick = 1.; s.push = [0., 0.]; s.next_feel = 1.2
        s.x = x; s.y = s.goal_y = s.drop(x, y - 60, 200); s.legs = []; s.air = False; s.squash = 0.; s.fr = None; s.lean = s.incl = 0.; s.hat = s.hat_v = s.sit = s.sit_v = s.puff = 0.; s.mode = "ground"; s.adv = 0j; s.rungs = []; s.gap = 0.; s.hx = s.hx_v = s.was_v = s.was_y = s.vy_g = 0.
        for i in range(6):
            l = Leg(); l.root = V((-8, 0, 8, -6, 2, 9)[i], -18); l.far = i < 3; l.want = (31, 38, 25, 34, 27, 40)[i]; l.seed = i * 1.7; l.st = GRIP; l.t = 0; l.dur = .4
            gx = x + l.root.real * 2.6; l.tip = V(gx, s.drop(gx, s.y - 30, 80)); l.frm = l.probe = l.goal = l.tip; l.nodes = [l.tip] * N; s.legs.append(l)
        for _ in range(30):
            for l in s.legs: s.bend(l, .05)
        s.place()
    def drop(s, x, y0, reach):
        y = y0
        while y < y0 + reach:
            if s.solid(x, y):
                while s.solid(x, y - 1) and y > y0 - 40: y -= 1
                return y - 1
            y += 1
        return math.nan
    def feel(s, a, d, reach):
        p, k = a, 0.
        while k < reach:
            q = a + d * k
            if s.solid(q.real, q.imag): return p
            p = q; k += 1.5
        return None
    def root(s, l): return V(s.x + l.root.real * s.facing, s.y + l.root.imag)
    def place(s): s.px, s.py = rnd(s.x), rnd(s.y)
    def step(s, dt):
        s.clock += dt
        if s.dir: s.facing = s.dir; s.idle = 0
        else: s.idle += dt
        f = s.facing; ahead = busy = 0
        for l in s.legs:
            if l.st != GRIP: busy += 1
            elif (l.tip.real - s.x) * f > 5: ahead += 1
        top = SPEED * (FAST if s.fast else 1); s.vel = toward(s.vel, s.dir * top if busy < 6 else 0, top / (START if s.dir else STOP) * dt)
        s.x += s.vel * dt; s.walked += abs(s.vel) * dt
        want = clamp(s.incl * -10 * (1 if abs(s.vel) > 20 else .4) + s.vel * .008, -6, 6); s.lean += (want - s.lean) * (1 - math.exp(-dt * 6))      # 砂岩：上坡往前压、下坡往后坐，走平地略往前
        s.sway(dt)
        was = V(s.x - s.vel * dt, s.y); s.height(dt); s.place(); s.adv = V(s.x, s.y) - was; s.pick(ahead, busy); s.after(dt)
    def rest(s, l, wide): return l.root.real * s.facing * wide
    def pick(s, ahead, busy):
        """砂岩：一条接一条地换。每条有自己的一小段地盘（身子正中左右 30 格以内），落到地盘前头、被身子带到地盘后头就抬起来；同一刻最多三条离地，两条之间隔开一点，不会一起拖在后面"""
        v = abs(s.vel); f = int(math.copysign(1, s.vel)) if v > 12 else s.dir; s.gap -= 1 / 60; limit = 4 if s.fast else 3; go = v > 12 or s.dir; dur = clamp(25 / max(v, 1), .11, .26) if go else .24; worst, wk = None, 0.
        for l in s.legs:
            if l.st != GRIP: continue
            k = (s.x + s.rest(l, 1.35) - l.tip.real) * f - 13 if go else abs(s.x + s.rest(l, 2.3) - l.tip.real) - 9
            if k > wk: worst, wk = l, k
        if worst is not None and (busy < limit and s.gap <= 0 or wk > 9 and busy < limit + 1): s.swing(worst, (s.x + s.vel * dur + s.rest(worst, 1.35) + f * 16) if go else s.x + s.rest(worst, 2.3), dur); s.gap = dur * .36 if go else .07
        elif not go and not busy and s.idle > s.next_feel:                      # 站着：隔一会儿挪一条
            s.next_feel = s.idle + s.r.uniform(.7, 1.7); l = s.legs[s.r.randint(0, 5)]; s.swing(l, s.x + s.rest(l, 2.3) + s.r.uniform(-5, 5), .42)
    def swing(s, l, x, dur):
        c = V(s.x, s.y); g = math.nan; x0 = x
        for _ in range(12):                                          # 前头没有地（台子边上），就往回收，扒在边上
            g = s.drop(x, s.y - 34, 74)
            if g == g and abs(V(x, g) - s.root(l)) < STRETCH: break
            g = math.nan; x += math.copysign(3, s.x - x0)
        l.frm, l.t, l.dur = l.tip, 0., dur
        if g != g: l.st = GROPE; l.goal = s.root(l) + V(math.copysign(12, x0 - s.x), 16); return
        l.st, l.goal = REACH, V(x, g); l.probe = l.goal
    def after(s, dt):
        landed = 0
        for l in s.legs:
            was = l.st; s.move_tip(l, dt); landed += was == REACH and l.st == GRIP
        s.cloth(dt, landed)
        for l in s.legs: s.bend(l, dt)
    def cloth(s, dt, landed):
        for _ in range(landed): s.bob_v += 20; s.hat_v -= 5; s.hem_v += s.kick * 13; s.kick = -s.kick
        s.bob_v += (-s.bob * 210 - s.bob_v * 15) * dt; s.bob = clamp(s.bob + s.bob_v * dt, -1, 2)
        rest = -s.vel * .016 + math.sin(s.clock * 1.3) * .7 + clamp(s.incl * s.vel * .05, 0, 4.2) * s.facing; s.hem_v += ((rest - s.hem_x) * 95 - s.hem_v * 8) * dt; s.hem_x = clamp(s.hem_x + s.hem_v * dt, -4, 4)
        want = [0., 0.]
        for l in s.legs:
            q = l.tip.real - s.root(l).real; k = clamp((abs(q) - 12) / 26, 0, 1) * (.5 if l.far else 1); i = int(q >= 0); want[i] = max(want[i], k)
        e = 1 - math.exp(-dt * 9); s.push = [lerp(a, b, e) for a, b in zip(s.push, want)]
    def height(s, dt):
        """砂岩：高低归 player.gd，不再等触手扒稳了才跟：身子 = 脚下左右 14 像素这一段坡的平均，下坡再快也不会浮起来。踩过瓦沿、台阶这种一下子的高低，用弹簧磨平"""
        g = [q for q in (s.drop(s.x + o, s.y - 40, 90) for o in range(-14, 15, 4)) if q == q]
        if not g: s.y += 60 * dt; return
        base = sum(g) / len(g); k = getattr(s, "off", 0.) + (getattr(s, "base", base) + s.incl * s.vel * dt - base); ends = s.drop(s.x + 14, s.y - 40, 90), s.drop(s.x - 14, s.y - 40, 90)
        if ends[0] == ends[0] and ends[1] == ends[1]: s.incl += (clamp((ends[0] - ends[1]) / 28, -1.2, 1.2) - s.incl) * (1 - math.exp(-dt * 12))
        s.off = k * math.exp(-dt * 13); s.base = base; s.y = base + s.off - 3 * min(1, abs(s.incl) * 1.6)      # 坡上高的那一边会顶到下摆，抬一点让腿露出来
    # ---- 跳：蓄力 → 蹬出去收拢 → 往下找地 → 落地压一下。位置归 player.gd，这里只管样子
    def crouch(s, dt):
        """蓄力那 0.1 秒：身子往下坐，触手还扒着"""
        s.clock += dt; s.vel *= 1 - dt * 3; s.sit_v += 260 * dt * 8; s.springs(dt); s.adv = 0j; s.after(dt)
    def fly(s, dt, x, y, vy):
        if s.mode != "air": s.mode = "air"; s.t_air = 0.; s.sit_v = -46; s.hat_v = 34
        s.clock += dt; s.t_air += dt; s.adv = V(x - s.x, y - s.y); s.vel = s.adv.real / dt; s.x, s.y, s.vy_now = x, y, vy; s.place(); f = s.facing; down = clamp((vy + 90) / 220, 0, 1); s.puff = lerp(s.puff, down, 1 - math.exp(-dt * 10))
        s.hat_v += (-26 * down - s.hat * 60) * dt * 8; s.springs(dt); s.cloth(dt, 0); s.lean += (clamp(s.vel * .012, -2, 2) * (1 - down) - s.lean) * (1 - math.exp(-dt * 9))
        for i, l in enumerate(s.legs):
            r = s.root(l); l.st = REACH; hold = .02 + .018 * i                        # 一条一条离地，不是一起
            if s.t_air < hold and abs(l.tip - r) < STRETCH: continue
            up = V(s.x + l.root.real * f * .7 - s.vel * .07 - f * 2, s.y + 7 + (i * 7 % 5) * 2.2 - (vy * .012))      # 收拢：一把拖在身子底下、稍微靠后
            gx = s.x + l.root.real * f * 2.5 + s.vel * .10; g = s.drop(gx, r.imag - 6, 80); far = V(gx, s.y + 9 + (i % 3) * 3) + V(math.sin(s.clock * 8 + l.seed) * 3, math.cos(s.clock * 7 + l.seed) * 2)
            if g == g and abs(V(gx, g) - r) < STRETCH - 4: far = V(gx, g)                        # 够得着地的先伸过去
            l.tip = lerp(l.tip + s.adv * .8, lerp(up, far, down), 1 - math.exp(-dt * 13))
            if s.solid(l.tip.real, l.tip.imag): q = s.drop(l.tip.real, l.tip.imag - 12, 30); l.tip = V(l.tip.real, q if q == q else l.tip.imag)
            v = l.tip - r
            if abs(v) > STRETCH: l.tip = r + v / abs(v) * STRETCH
        for l in s.legs: s.bend(l, dt)
    def land(s, vy):
        s.mode = "ground"; s.puff = 0.; s.sit_v = min(vy, 420) * .30; s.hat_v = -min(vy, 420) * .11; s.off = 0.; s.base = s.drop(s.x, s.y - 40, 90)
        for i, l in enumerate(s.legs):
            g = s.drop(l.tip.real, l.tip.imag - 10, 40); l.frm = l.tip; l.t = 0.
            if g == g and abs(g - l.tip.imag) < 3: l.tip = V(l.tip.real, g); l.st = GRIP
            else: l.goal = l.probe = V(l.tip.real, g if g == g else s.base); l.st = REACH; l.t = .5; l.dur = .10 + .02 * i
        s.bob_v += 30
    def sway(s, dt):
        """砂岩：帽子和下摆慢半拍。身子一沉一抬、一起步一刹车，帽子都晚一点到；下坡下摆往前荡；站着会喘气"""
        acc = (s.vel - s.was_v) / dt; s.was_v = s.vel; s.hx_v += (-acc * .16 - s.hx * 150 - s.hx_v * 11) * dt; s.hx = clamp(s.hx + s.hx_v * dt, -2, 2)
        vy = (s.y - s.was_y) / dt if s.was_y else 0; s.was_y = s.y; vy = clamp(vy, -200, 200); s.hat_v -= clamp((vy - s.vy_g) * .55, -40, 40); s.vy_g += (vy - s.vy_g) * (1 - math.exp(-dt * 9))
        calm = clamp(1 - abs(s.vel) / 40, 0, 1); down = clamp(s.incl * math.copysign(1, s.vel) * 3, 0, 1) * (1 - calm); rest = calm * (.55 + .75 * math.sin(s.clock * 2.4)) + down * 2; s.sit_v += rest * 190 * dt; s.springs(dt)
    def springs(s, dt):
        """坐下去几格（大衣叠几行）、帽子比头高几格：都是弹簧，压过头一点再弹回来"""
        s.sit_v += (-s.sit * 190 - s.sit_v * 17) * dt; s.sit = clamp(s.sit + s.sit_v * dt, -1.5, 7); s.hat_v += (-s.hat * 260 - s.hat_v * 15) * dt; s.hat = clamp(s.hat + s.hat_v * dt, -2.4, 1.4)
    # ---- 爬梯子：rungs = 横档的 y（从上到下），lx = 梯子正中。底下四条轮流缠，两条从大衣外面绕上去抱住
    def climb(s, dt, x, y):
        if s.mode != "climb":
            s.mode = "climb"; s.nex = 0.
            for l in s.legs: l.st = GROPE; l.t = 1.
        s.clock += dt; s.adv = V(x - s.x, y - s.y); s.x, s.y = x, y; s.vel = 0.; s.place(); s.springs(dt); s.cloth(dt, 0); s.walked += abs(s.adv.imag); go = s.adv.imag / dt
        s.lean += (math.sin(s.walked / 17 * math.pi) * 1.4 * (abs(go) > 5) - s.lean) * (1 - math.exp(-dt * 8)); busy = sum(l.st == REACH for l in s.legs); worst, wk = None, 0.
        for i, l in enumerate(s.legs):
            r = s.root(l); hi = i in (0, 2); a, b = (-32, -8) if hi else (10, 29)                      # 抱着的在胸口那一段，撑着的在下摆底下那一段
            l.side = (-1 if i == 0 else 1) if hi else (-1 if i in (1, 3) else 1); d = l.tip.imag - r.imag
            if l.st == REACH:
                l.t += dt / l.dur
                if l.t >= 1: l.st = GRIP; l.tip = l.goal
                else:
                    k = l.t * l.t * (3 - 2 * l.t); l.tip = lerp(l.frm, l.goal, k) + V(l.side * math.sin(k * math.pi) * (9 if hi else 8), -math.sin(k * math.pi) * 2)
                continue
            k = 99 if l.st == GROPE else max(d - b, a - d) + .1 * (i % 2)
            if k > wk: worst, wk = i, k
        if worst is not None and (busy < 2 or wk > 9):
            i = worst; l = s.legs[i]; r = s.root(l); hi = i in (0, 2); a, b = (-32, -8) if hi else (10, 29); want = r.imag + (a + 3 if go < -5 else b - 3 if go > 5 else (a + b) / 2 + (i - 3) * 5)
            used = [round(q.goal.imag) for j, q in enumerate(s.legs) if j != i and q.st in (GRIP, REACH) and (j in (0, 2)) == hi]
            best = min(s.rungs, key=lambda y: abs(y - want) + 7 * (round(y) in used)); l.frm = l.tip; l.goal = V(s.x + l.side * (4 if hi else (5 if i in (1, 5) else 3)), best); l.st = REACH; l.t = 0.; l.dur = .17 + .001 * abs(l.goal - l.tip); s.bob_v += 9; s.hem_v += l.side * 7
        for l in s.legs: s.bend(l, dt)
    def wrap(s, l, dt):
        r = s.root(l) + 1j * s.bob; hi = l.tip.imag < r.imag; k = 1 - math.exp(-dt * 24); q = l.side; slack = clamp(1 - abs(l.tip - r) / 44, 0, 1)
        c1, c2 = (r + V(q * 19, 7), V(s.x + q * 24, l.tip.imag + 9)) if hi else (r + V(q * (13 + 8 * slack), 5), l.tip + V(q * (13 + 7 * slack), 1))      # 底下的：往外拱出去，再横着搭上横档
        for i in range(N): l.nodes[i] = lerp(l.nodes[i] + s.adv * (1 - i / (N - 1)), bez(r, c1, c2, l.tip, i / (N - 1)), k)
        l.nodes[0] = r; l.nodes[-1] = l.tip; l.shown = None
    def seek(s, l, d):
        r = s.root(l); a = r + 5j; best, score = None, -1e9; dur = .34 * (72 / max(72, abs(s.vel))) ** .62; ahead = l.want * .9 + abs(s.vel) * (dur + .03) if s.dir else 17      # 砂岩：走得快，伸得也快；落地时正好在身前 want 那么远
        for i in range(13):
            g = lerp(-.7, 1.35, i / 12) + s.r.uniform(-.05, .05); p = s.feel(a, V(math.cos(g) * d, math.sin(g)), REACH_MAX + abs(s.vel) * (dur + .05))
            if p is None or (p.real - r.real) * d < 3: continue
            if abs(math.sin(g)) < .999 and not s.solid(p.real, p.imag + 2):      # 砂岩：擦着坡停下的，再往下贴到地面上；下面够不着的（墙）就扒在原处
                q = s.drop(p.real, p.imag, 12)
                if q == q: p = V(p.real, q)
            k = -abs((p.real - r.real) * d - ahead) + s.r.uniform(0, 6)
            if not s.solid(p.real, p.imag + 2): k -= 7
            for o in s.legs:
                if o is not l: k -= max(0, 9 - abs((o.goal if o.st == REACH else o.tip) - p)) * 1.6
            if k > score: score, best = k, p
        l.frm, l.t = l.tip, 0.
        if best is None: l.st = GROPE; l.dur = s.r.uniform(.35, .6); l.goal = r + V(d * 34, 10); return
        l.st, l.goal = REACH, best; px = best.real - d * s.r.uniform(6, 11); py = s.drop(px, min(best.imag, r.imag) - 4, 70)
        l.probe = V(px, py) if py == py else best + V(-d * 4, -5); l.dur = dur * (.8 + abs(l.frm - best) * .0022) * (1 if s.dir else 1.7)
    def move_tip(s, l, dt):
        if l.st == GRIP: return
        l.t += dt / l.dur
        if l.st == GROPE:
            l.tip = lerp(l.tip, l.goal + V(math.sin(l.t * 9 + l.seed) * 6, math.cos(l.t * 7 + l.seed) * 7), 1 - math.exp(-dt * 11))
            if l.t >= 1: s.seek(l, s.facing if s.dir else int(math.copysign(1, l.goal.real - l.frm.real)))
            return
        then = s.x + s.vel * max(0, 1 - l.t) * l.dur                   # 砂岩：落地那一刻身子在哪。人慢下来、停下来了，原来的落点就太远，就近换一个
        if abs(l.goal.real - then) > 31 and l.t < 1:
            x = then + math.copysign(29, l.goal.real - then); g = s.drop(x, s.y - 34, 74)
            if g == g: l.goal = V(x, g)
        if l.t < 1: k = 1 - (1 - l.t) ** 1.7; l.tip = lerp(l.frm, l.goal, k) - 1j * math.sin(k * math.pi) * (8 + l.seed * 3 % 4)
        else: l.tip = l.goal; l.st = GRIP; return
        for _ in range(14):
            if not s.solid(l.tip.real, l.tip.imag): break
            l.tip -= 1j
        r = s.root(l); v = l.tip - r                                # 砂岩：再急也不许把触手拉得比它自己长
        if abs(v) > STRETCH: l.tip = r + v / abs(v) * STRETCH
    def bend(s, l, dt):
        if s.mode == "climb": return s.wrap(l, dt)
        r = s.root(l) + 1j * s.bob; v = l.tip - r; loose = clamp(1 - abs(v) / REACH_MAX, 0, 1); side = math.copysign(1, v.real if abs(v.real) > 3 else l.root.real * s.facing + .1)
        c1 = r + V(v.real * .3 + side * loose * 9, 7 + loose * 3); c2 = l.tip + V(-v.real * .2 + side * loose * 4, -9 - loose * 3)
        if l.st == REACH and s.mode == "ground": c1 = r + V(v.real * .55 + side * 6, 7); c2 = l.tip + V(side * 3, -13 - loose * 3)      # 砂岩：先往外拱出去，再从上往下搭，永远是弯的
        k = 1 - math.exp(-dt * (26 if l.st == GRIP else 24)); c = s.touch(r, l.tip) if l.st == GRIP else None
        P = []
        for i in range(N):
            u = i / (N - 1)
            if c is None: p = bez(r, c1, c2, l.tip, u)
            elif u < .5: h = c.imag - r.imag; o = clamp((h - 13) * .55, 1, 8); p = bez(r, r + V(side * o * 1.3, h * .2), c + V(side * o, -h * .45), c, u * 2)      # 砂岩：膝盖那里往外鼓，不是直筒子
            else: x = lerp(c.real, l.tip.real, u * 2 - 1); g = s.drop(x, min(c.imag, l.tip.imag) - 9, 30); p = V(x, (g if g == g else l.tip.imag) - rad(u) + 1.2)
            P.append(p)
        d = abs(v); q = v / d * 1j if d > 1 else 1j; q = q if q.imag < 0 else -q; bow = max((((p - r) * q.conjugate()).real for p in P), key=abs); lack = .19 * d - abs(bow)      # 砂岩：不许绷直。量它离直线弯出多少，不够就顺着原来的弯补上；几乎直的往上拱
        if d > 16 and lack > 0 and s.mode == "ground": P = [p + q * (math.copysign(1, bow) if abs(bow) > 1.5 else 1) * lack * math.sin(i / (N - 1) * math.pi) ** 1.3 * clamp((d - 16) / 6, 0, 1) for i, p in enumerate(P)]
        for i, p in enumerate(P):
            u = i / (N - 1)
            if l.st != GRIP: p += math.sin(s.clock * 7 + l.seed + u * 5) * 2.4 * math.sin(u * math.pi)
            for _ in range(8):
                if not s.solid(p.real, p.imag): break
                p -= 1j
            if p.imag < r.imag + 7 and l.tip.imag > r.imag + 13: p = V(clamp(p.real, s.x - 9, s.x + 9), p.imag)
            l.nodes[i] = lerp(l.nodes[i] + s.adv * (1 - u), p, k)
        l.nodes[0] = r; l.nodes[-1] = l.tip - .4j
        n = l.nodes; v = n[-1] - r; d = abs(v)                         # 砂岩：抬起来的那一瞬，弯从一边翻到另一边，中间也不许有一帧是直的
        if d > 20 and s.mode != "climb":
            q = v / d * 1j; bow = max((((p - r) * q.conjugate()).real for p in n), key=abs); l.sgn = math.copysign(1, bow) if abs(bow) > .1 * d else getattr(l, "sgn", 1 if q.imag < 0 else -1); lack = .12 * d - bow * l.sgn
            if lack > 0: l.shown = [p + q * l.sgn * lack * math.sin(i / (N - 1) * math.pi) for i, p in enumerate(n)]; return
        l.shown = None
    def shape(s, l): return getattr(l, "shown", None) or l.nodes
    def touch(s, r, tip):
        if abs(tip.real - r.real) < 7: return None
        x = lerp(r.real, tip.real, .42); g = s.drop(x, min(r.imag, tip.imag) - 2, 60)
        return None if g != g or abs(g - tip.imag) > 13 + .75 * abs(tip.real - x) or g < r.imag + 3 else V(x, g - rad(.5) + 1.2)
    # ---- 画：返回 (184×150 RGBA)，脚底在 CO
    def paint(s, dt):
        im = np.zeros((CH, CW, 4), np.uint8)
        for far in (True, False):
            for l in s.legs:
                if (s.legs.index(l) in (0, 2) if s.mode == "climb" else l.far) == far: s.tube(im, l)
        s.over = getattr(s, "over", False) and any(l.st != GRIP for l in s.legs)      # 刚翻上街沿：还挂在下面的那截先别切
        for x in range(CW if s.mode != "climb" and not s.over else 0):                                          # 砂岩：躺在坡上的那一截有粗细，陷进地里的部分切掉，只留 1 格咬住
            w = s.px - CO[0] + x; b = np.nonzero(im[:, x, 3])[0]
            if not len(b): continue
            y = s.py - CO[1] + int(b[0]); e = s.py - CO[1] + int(b[-1])
            while y <= e and not s.solid(w, y): y += 1
            if y < e: im[y + 1 - s.py + CO[1]:, x] = 0
        s.anim += dt; i = int(s.anim / .2); fr = s.fr if s.fr is not None else (7 if s.puff > .5 else 0) if s.mode == "air" else 7 + int(s.walked / 14) % 8 if abs(s.vel) > 8 else 6 if i % 19 == 18 else i % 6
        s.coat(im, fr); return im
    def coat(s, im, fr):
        c = SHEET[:, fr * FW:fr * FW + FW]; out = np.zeros_like(c); push = s.push if s.facing > 0 else s.push[::-1]; side = np.clip((np.arange(FW) - 39) / 12, -1, 1); a = abs(side) * np.where(side < 0, push[0], push[1])
        for y in range(FH):
            t = clamp((y - 41) / 13, 0, 1); dx = math.floor(s.hem_x * s.facing * t * t + .5) + np.sign(side) * np.floor(a * 2.4 * t * t + .5); q = np.arange(FW) - dx.astype(int); ok = (q >= 0) & (q < FW); out[y, ok] = c[y, q[ok]]
        d = rnd(s.lean * s.facing)                                    # 砂岩：上坡往前压，下坡往后坐。帽子和脸挪 d 格，胸口挪一半，整行整行挪，像素不动
        if s.puff > .3:                                                # 往下掉：下摆被风兜起来，两边各撑开一格，底边往上翻一行
            n = 1 + (s.puff > .7); out[53:54] = 0
            for y in range(48, 53): w = min(n, (y - 46) // 2); a = out[y].copy(); out[y, :39 - w] = a[w:39]; out[y, 39 + w:] = a[39:FW - w]; out[y, 39 - w:39] = a[38]; out[y, 39:39 + w] = a[39]
        for y in range(0, 50): out[y] = np.roll(out[y], rnd(d * clamp((50 - y) / 28, 0, 1)), 0)      # 从下摆往上一行行多挪一点
        n = rnd(s.sit)                                               # 坐下去：大衣叠掉几行（只删行，不缩像素），底边不动，上面整个落下来
        if n > 0: keep = [y for y in range(FH) if y not in FOLD[:n]]; out = np.vstack([np.zeros((n, FW, 4), np.uint8), out[keep]])
        n2 = rnd(s.hat); top = max(n, 0)                               # 帽子慢半拍：比头高的那一两行，用帽檐底下的脸补上；压下来就盖住额头
        if n2 or rnd(s.hx):
            hat = out[:19 + top].copy(); m = np.vstack([np.zeros((top, FW), bool), HATS[fr]])[:19 + top]; m = np.roll(m, d, 1); hx = rnd(s.hx * s.facing); a = out.copy(); a[:19 + top][m] = 0
            for y in range(18 + top, 12 + top, -1): b = m[y] & (a[y, :, 3] == 0); a[y, b] = a[y + 1, b]
            for y in range(19 + top):
                j = np.nonzero(m[y])[0]; ok = (j + hx >= 0) & (j + hx < FW); j = j[ok]
                if 0 <= y + n2 < FH: a[y + n2, j + hx] = hat[y, j]
            out = a
        if s.facing < 0: out = out[:, ::-1]
        x = CO[0] + (-(FW - 1 - FOOT[0]) if s.facing < 0 else -FOOT[0]); y = CO[1] - FOOT[1] + rnd(s.bob); m = out[..., 3] > 127; im[y:y + FH, x:x + FW][m] = out[m]
    def hem(s): return CO[1] - 13 + rnd(s.bob)
    def tube(s, im, l):
        o = V(*CO) - V(s.px, s.py); n = s.shape(l); pts = [cubic(n[i], n[i + 1], n[max(i - 1, 0)], n[min(i + 2, N - 1)], j / 4) + o for i in range(N - 1) for j in range(4)]
        v = n[-1] - n[0]; side = math.copysign(1, v.real) if abs(v.real) > 2 else s.facing; e = n[-1] + o; pts.append(e); curl = .3 + .3 * math.sin(s.clock * 1.9 + l.seed * 2) if l.st == GRIP else .35 + .55 * (1 - l.t) if l.st == REACH and s.mode == "ground" else math.sin(s.clock * 13 + l.seed) * .5; a = 0.; coil = s.mode == "climb" and s.legs.index(l) not in (0, 2)      # 砂岩：伸出去时尖儿卷着，搭到地再摊开；站着时尖儿一卷一松
        for _ in range(7 if coil else 5):
            a += (.62 if l.st == GRIP else .25) if coil else curl; e += V(math.cos(a) * -l.side * 1.5, math.sin(a) * 1.5) if coil else V(math.cos(a) * side, -math.sin(a)); pts.append(e)      # 爬：尖儿从横档上头过去，绕下来勾住
        draw_tube(im, pts, l.far, -99 if s.mode == "climb" and s.legs.index(l) in (0, 2) else s.hem())
FOLD = [45, 34, 50, 38, 31, 42, 48]                                 # 坐下去时先叠掉大衣的哪几行
def _hat(i): h = SHEET[:19, i * FW:i * FW + FW].astype(int); return (h[..., 3] > 127) & ((h[..., 2] >= h[..., 0] - 6) | (np.arange(19)[:, None] < 15))
HATS = [_hat(i) for i in range(SHEET.shape[1] // FW)]      # 帽子：蓝灰的像素，加上红帽带
def rad(u): return lerp(4.3, .95, u ** .95) + .5 * math.exp(-((u - .5) * 7) ** 2)
def draw_tube(im, pts, far, hem=-99, only=None, thin=1.):
    p = np.array(pts); d = np.r_[0, np.cumsum(abs(np.diff(p)))]; n = max(12, int(d[-1] / .8)); t = np.linspace(0, d[-1], n) if d[-1] > 0 else np.zeros(n)      # 砂岩：按长短均匀取点，走得快、拉得长也不会断成一串点
    p = np.interp(t, d, p.real) + 1j * np.interp(t, d, p.imag); r = np.array([max(rad(i / (n - 1)), thin) for i in range(n)]); px, py = p.real, p.imag
    if only is not None:                                          # 只画这几段（爬梯子：绕到后面的先画，前面的后画）
        k = np.array(only)[np.clip(np.round(np.interp(t, d, np.arange(len(d)))).astype(int), 0, len(only) - 1)]
        if not k.any(): return
        p, r, no = p[k], r[k], np.nonzero(k)[0]; px, py = p.real, p.imag
    x0, x1, y0, y1 = max(int((px - r).min()) - 1, 0), min(int((px + r).max()) + 2, CW), max(int((py - r).min()) - 1, 0), min(int((py + r).max()) + 2, CH)
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1]; wx = (xx[..., None] - px) / r; wy = (yy[..., None] - py) / r; q = np.hypot(wx, wy); i = q.argmin(-1); g = np.take_along_axis; w = g(wx, i[..., None], -1)[..., 0]; h = g(wy, i[..., None], -1)[..., 0]; d = q.min(-1); i = i if only is None else no[i]
    m = (d <= 1) & ((yy >= hem) | (abs(xx - CO[0]) > 12) & (yy >= hem - 9)); hi = 4 if far else 5; z = np.sqrt(np.maximum(0, 1 - w * w - h * h)); lv = np.clip(np.floor((w * LIGHT[0] + h * LIGHT[1] + z * LIGHT[2] + .55) / 1.5 * hi + .5), 0, hi).astype(int)
    lv = np.where((yy < hem + 2) & (abs(xx - CO[0]) < 13), np.maximum(lv - 1, 0), lv); lv = np.where((h > .62) & (i > n * .4), np.maximum(lv - 1, 0), lv); c = np.dstack([SKIN[lv], np.full(lv.shape, 255, np.uint8)])
    if not far: c[(i > n * .35) & (i % 5 < 1) & (h > .35) & (h < .95), :3] = CUP
    im[y0:y1, x0:x1][m] = c[m]
