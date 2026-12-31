"""食堂的勺子和肉。玩法在 scripts/oscar_mall/jobs/canteen.gd，这里只留物理那一段，改了数两边一起改。
python -B -m oscar_jobs.play_canteen feel   各种抖法各抖一遍，看多久剩几块
piles() 由 canteen_out.py 叫：先把每种块数的肉堆稳了存进 canteen.json。整场试玩和 gif 用 gdrun.py。"""
import json, math, random, sys
from .board import ROOT, W, H, plate, Image, np
from . import ladle as L
ART = ROOT / "planets/art/oscar/mall/jobs"
INFO = json.loads((ART / "canteen.json").read_text()); LINES = json.loads((ROOT / "planets/data/oscar_mall_jobs.json").read_text("utf8")); N = INFO["num"]
LX, LY = N["mouth"]; PX, PY, PRX, PRY = N["pot"]
STEP = 1 / 240
KEY, KEY_FAST, HAND_FAST = 24., 12., 22.; HEAT, WARM = .7, 4.          # 按键把勺子带多远、多快；鼠标跟得多紧
CARRY, POUR, BOWL = -70.0, -34.0, (80.0, 176.0)


def heat(h, v, dt):
    """h = [多热 0..1, 停了多久]。一直抖就越抖越大、汤汁越滑，停下来三分之一秒就回到轻手。"""
    h[1] = 0. if abs(v) > 40 else h[1] + dt; h[0] = max(0., h[0] - dt / .5) if h[1] > .33 else min(1., h[0] + dt / WARM)


def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def approach(a, b, d): return min(a + d, b) if a < b else max(a - d, b)


class Scoop(L.Ladle):
    """勺子。比定调时多了两样：pour 往左歪着倒，倒的时候掉出去的肉往碗里去。"""
    def __init__(s, n, rnd):
        s.x = s.v = s.tilt = s.tv = s.soup = s.sv = s.t = 0.; s.splash, s.drops, s.fall, s.pour, s.into = [], [], 78., 0., 0; s.slick = 0.; s.beat = 0
        heap = rnd.choice(INFO["piles"][str(n)]); s.meat = []
        for x, y, turn, kind in heap: m = L.Meat(x, y, N["size"][kind], kind); m.a = turn; s.meat.append(m)

    def settle(s, n, rnd):
        """堆一勺稳的，一块都不许先掉。只在写 json 时跑，游戏里直接拿现成的堆。"""
        for _ in range(12):                                                               # 堆不稳就重堆，一块都不许先掉
            s.x = s.v = s.tilt = s.tv = s.soup = s.sv = 0.
            s.meat = [L.Meat((i % 5 - 2) * 21 + rnd.uniform(-3, 3), -8 - 19 * (i // 5) - rnd.uniform(0, 5), N["size"][i % 4], i % 4) for i in range(n)]
            for i in range(420):
                s.step(0)
                if i < 200:
                    for m in s.meat: m.x = min(46, max(-46, m.x)); m.vx *= .97
            if s.left() == n: break
        return [[round(m.x, 2), round(m.y, 2), round(m.a % (2 * math.pi), 3), m.kind] for m in s.meat] if s.left() == n else None

    def r_ok(s): s.beat += 1; return s.beat % 11 == 0

    def step(s, want, dt=STEP):
        a = (want - s.x) * 210 - s.v * 21; s.v += a * dt; s.x += s.v * dt; s.t += dt
        s.tv += ((a * .0075 - s.v * .012 + s.pour - s.tilt) * 170 - s.tv * 15) * dt; s.tilt = max(-36, min(24, s.tilt + s.tv * dt))
        s.sv += ((-a * .011 - s.soup) * 90 - s.sv * 3.2) * dt; s.soup = max(-17, min(17, s.soup + s.sv * dt))
        q = math.radians(s.tilt); c, k = math.cos(q), math.sin(q); live = [m for m in s.meat if not m.free]
        if s.pour == 0 and abs(s.soup - s.tilt * .4) > 9.5 and len(s.drops) < 26 and s.r_ok(): e = -1 if s.soup > 0 else 1; s.drops.append([s.x + e * L.RX * .97 * c, e * L.RX * .97 * k, s.v * .7 + e * 34, -60., 0])
        for m in live: m.vx += (-a * .94) * dt; m.vy += L.GRAV * dt; m.x += m.vx * dt; m.y += m.vy * dt; m.a += m.w * dt
        for _ in range(5):
            for i, m in enumerate(live):
                for o in live[i + 1:]:
                    dx, dy = o.x - m.x, o.y - m.y; d = math.hypot(dx, dy) or .01; gap = (m.r + o.r) * .93 - d
                    if gap > 0:
                        nx, ny = dx / d, dy / d; m.x -= nx * gap / 2; m.y -= ny * gap / 2; o.x += nx * gap / 2; o.y += ny * gap / 2; rv = (o.vx - m.vx) * nx + (o.vy - m.vy) * ny
                        if rv < 0: m.vx += rv * nx / 2; m.vy += rv * ny / 2; o.vx -= rv * nx / 2; o.vy -= rv * ny / 2
                        tx, ty = -ny, nx; rt = ((o.vx - m.vx) * tx + (o.vy - m.vy) * ty) * .008; m.vx += rt * tx; m.vy += rt * ty; o.vx -= rt * tx; o.vy -= rt * ty
                lx, ly = m.x * c + m.y * k, -m.x * k + m.y * c
                if abs(lx) < L.RX + m.r and ly > -m.r * 1.2: s.bowl(m, lx, ly, c, k)
        for m in live:
            lx = m.x * c + m.y * k
            if abs(lx) > L.RX + m.r * .55 or m.y > L.DEEP + 50: m.free = True; m.x += s.x; m.vx += s.v
        goal = BOWL[0] - LX
        for m in s.meat:
            if m.free and not m.gone:
                m.vy += L.GRAV * dt; m.x += m.vx * dt; m.y += m.vy * dt; m.a += m.w * dt
                if s.pour < 0: m.vx += ((goal - m.x) * 60 - m.vx * 9) * dt
                else: m.vx *= 1 - 2.2 * dt; m.vx -= max(0, abs(m.x) - 92) * math.copysign(260, m.x) * dt
                if m.y > (BOWL[1] - LY - m.r * .6 if s.pour < 0 else s.fall):
                    m.gone = True
                    if s.pour < 0: s.into += 1
                    else: s.splash.append([m.x, 0., m.r])
        for d in s.drops: d[3] += L.GRAV * dt; d[0] += d[2] * dt; d[1] += d[3] * dt
        s.drops = [d for d in s.drops if d[1] < s.fall]
        for p in s.splash: p[1] += dt
        s.splash = [p for p in s.splash if p[1] < .62]


def piles():
    """每种块数堆四勺，写进 canteen.json。"""
    rnd = random.Random(11); INFO["piles"] = {str(n): [[[0, 0, 0, 0]] * n] for n in (5, 7, 8, 9)}; out = {}
    for n in (5, 7, 8, 9):
        out[str(n)] = []
        while len(out[str(n)]) < 4:
            h = Scoop(n, rnd).settle(n, rnd)
            if h: out[str(n)].append(h)
    from .pack import write
    INFO["piles"] = out; write("canteen", INFO); print("肉堆", {k: len(v) for k, v in out.items()})


def shake(kind, t):
    """键盘来回按、鼠标慢慢晃、鼠标猛晃、按住不放。"""
    if kind == "按键慢": return (1 if t % .56 < .28 else -1), None
    if kind == "按键快": return (1 if t % .30 < .15 else -1), None
    if kind == "只按右": return (1 if t % .5 < .2 else 0), None
    if kind == "按住": return 1, None
    f, a = {"鼠标轻": (1.6, 18), "鼠标中": (2., 24), "鼠标猛": (3., 36)}[kind]; return 0, a * math.sin(t * f * 2 * math.pi)


def _feel(a):
    kind, n, seed = a; r = random.Random(seed); s = Scoop(n, r); aim = 0.; hot = [0., 0.]; out = {}; t = 0.
    while t < 14:
        ax, dr = shake(kind, t); heat(hot, s.v, 1 / 60); s.slick = hot[0]; g = (dr if dr is not None else ax * KEY) * (1 + HEAT * hot[0]); aim += (g - aim) * (1 - math.exp(-(1 / 60) * (HAND_FAST if dr is not None else KEY_FAST)))
        for _ in range(4): s.step(aim)
        t += 1 / 60; k = s.left(); out.setdefault(k, round(t, 1))
        if not k: break
    return kind, n, " ".join(f"剩{k}:{v}s" for k, v in out.items())


def feel():
    from multiprocessing import Pool
    global KEY, HEAT, WARM
    if len(sys.argv) > 4: KEY, HEAT, WARM = map(float, sys.argv[2:5])
    import multiprocessing as mp; mp.set_start_method("fork")
    with Pool(8) as p: [print(*q) for q in p.map(_feel, [(k, n, 5) for k in ("按键慢", "按键快", "只按右", "鼠标中", "鼠标猛") for n in (5, 7, 9)])]


if __name__ == "__main__": globals()[sys.argv[1]]()
