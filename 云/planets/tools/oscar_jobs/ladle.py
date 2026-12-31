"""勺子里的肉怎么动。写成能照抄进 GDScript 的样子：每块肉一个圆，勺底一条弧，每秒算 240 次。
坐标以勺口正中为原点。手左右带着勺走，肉有惯性，先贴着勺底滑，滑到勺边挂一下，再翻出去。"""
import math
import numpy as np

RX, DEEP = 60.0, 17.0        # 勺口半宽、勺深
GRAV = 820.0
LIP = 2.6                    # 勺边那道卷沿，肉会在上头卡一下
WET = .17                    # 汤汁粘着，贴勺底滑的时候每一下掉多少速度
DT = 1 / 240
SIZE = [15, 13, 14, 13]      # 四种肉块各多大


class Meat:
    def __init__(s, x, y, r, kind): s.x, s.y, s.vx, s.vy, s.r, s.a, s.w, s.kind, s.free, s.gone, s.hang = x, y, 0., 0., r, 0., 0., kind, False, False, 0.


class Ladle:
    def __init__(s, seed=3, n=9):
        r = np.random.default_rng(seed); s.x = s.v = s.tilt = s.tv = 0.; s.soup = s.sv = 0.; s.t = 0; s.splash = []; s.drops = []; s.fall = 78.
        s.meat = [Meat((i % 5 - 2) * 21 + r.uniform(-3, 3), -8 - 19 * (i // 5) - r.uniform(0, 5), [15, 13, 14, 13, 14, 13, 15, 13, 14, 13][i % 10], i % 4) for i in range(n)]
        for _ in range(900): s.step(0, DT)
        s.splash = []; s.drops = []
        s.r = r

    def left(s): return sum(not m.free for m in s.meat)

    def step(s, want, dt=DT):
        """want：手要去哪（离正中几格）。勺子跟着手走，有一点沉。"""
        a = (want - s.x) * 210 - s.v * 21; s.v += a * dt; s.x += s.v * dt; s.t += dt
        s.tv += ((a * .0075 - s.v * .012 - s.tilt) * 170 - s.tv * 15) * dt; s.tilt = max(-24, min(24, s.tilt + s.tv * dt))      # 勺子跟着手腕歪
        s.sv += ((-a * .011 - s.soup) * 90 - s.sv * 3.2) * dt; s.soup = max(-17, min(17, s.soup + s.sv * dt))                    # 汤面晃，停了还要晃几下
        q = math.radians(s.tilt); c, k = math.cos(q), math.sin(q); live = [m for m in s.meat if not m.free]
        if abs(s.soup - s.tilt * .4) > 9.5 and len(s.drops) < 26 and s.r_ok(): side = -1 if s.soup > 0 else 1; s.drops.append([s.x + side * RX * .97 * c, side * RX * .97 * k, s.v * .7 + side * 34, -60., 0])
        for m in live:
            m.vx += (-a * .94) * dt; m.vy += GRAV * dt; m.x += m.vx * dt; m.y += m.vy * dt; m.a += m.w * dt; m.hang = max(0, m.hang - dt)
        for _ in range(5):
            for i, m in enumerate(live):
                for o in live[i + 1:]:
                    dx, dy = o.x - m.x, o.y - m.y; d = math.hypot(dx, dy) or .01; gap = (m.r + o.r) * .93 - d
                    if gap > 0:
                        nx, ny = dx / d, dy / d; m.x -= nx * gap / 2; m.y -= ny * gap / 2; o.x += nx * gap / 2; o.y += ny * gap / 2
                        rv = (o.vx - m.vx) * nx + (o.vy - m.vy) * ny
                        if rv < 0: m.vx += rv * nx / 2; m.vy += rv * ny / 2; o.vx -= rv * nx / 2; o.vy -= rv * ny / 2
                        tx, ty = -ny, nx; rt = ((o.vx - m.vx) * tx + (o.vy - m.vy) * ty) * .008; m.vx += rt * tx; m.vy += rt * ty; o.vx -= rt * tx; o.vy -= rt * ty
                lx, ly = m.x * c + m.y * k, -m.x * k + m.y * c                                             # 换到勺子自己的朝向
                if abs(lx) < RX + m.r and ly > -m.r * 1.2: s.bowl(m, lx, ly, c, k)
        for m in live:
            lx, ly = m.x * c + m.y * k, -m.x * k + m.y * c
            if abs(lx) > RX + m.r * .55 or m.y > DEEP + 20: m.free = True; m.x += s.x; m.vx += s.v
        for m in s.meat:
            if m.free and not m.gone:
                m.vy += GRAV * dt; m.x += m.vx * dt; m.y += m.vy * dt; m.a += m.w * dt; m.vx *= 1 - 2.2 * dt; m.vx -= max(0, abs(m.x) - 92) * math.copysign(260, m.x) * dt      # 掉不到锅外头
                if m.y > s.fall: m.gone = True; s.splash.append([m.x, 0., m.r])
        for d in s.drops: d[3] += GRAV * dt; d[0] += d[2] * dt; d[1] += d[3] * dt
        s.drops = [d for d in s.drops if d[1] < s.fall]
        for p in s.splash: p[1] += dt
        s.splash = [p for p in s.splash if p[1] < .62]

    def r_ok(s): s._n = getattr(s, "_n", 0) + 1; return s._n % 11 == 0

    def bowl(s, m, lx, ly, c, k):
        e = abs(lx) / RX
        if e < .985:                                                                                      # 勺底：椭圆弧，按法线推出去
            f = (lx / RX) ** 2 + (max(ly, 0) / DEEP) ** 2; nx, ny = -lx / RX ** 2, -max(ly, .6) / DEEP ** 2; q = math.hypot(nx, ny); nx, ny = nx / q, ny / q
            by = DEEP * math.sqrt(max(0, 1 - (lx / RX) ** 2)); gap = m.r * .9 - (by - ly) * abs(ny)
        else: gap = -1
        if gap <= 0:                                                                                      # 勺边：一颗小圆头，肉卡在上头
            ex, ey = lx - math.copysign(RX, lx), ly + 1; d = math.hypot(ex, ey) or .01; gap = m.r * .9 + LIP - d; nx, ny = ex / d, ey / d
            if gap <= 0: return
            m.hang = .12
        lx += nx * gap; ly += ny * gap; m.x, m.y = lx * c - ly * k, lx * k + ly * c; wx, wy = nx * c - ny * k, nx * k + ny * c; vn = m.vx * wx + m.vy * wy
        if vn < 0: m.vx -= vn * wx; m.vy -= vn * wy
        tx, ty = -wy, wx; vt = m.vx * tx + m.vy * ty; grip = WET * (1 - .7 * getattr(s, "slick", 0)) * (.030 if abs(vt) > 26 else .16); m.vx -= vt * tx * grip; m.vy -= vt * ty * grip; m.w = m.w * .9 - vt / m.r * 5 * .1 * 1.0


def play(script, seed=3, n=9, fps=30):
    """script(t, ladle) → 手在哪；返回每帧的快照。"""
    import copy
    s = Ladle(seed, n); out = []; per = round(1 / DT / fps)
    while True:
        w = script(len(out) / fps, s)
        if w is None: return out
        for _ in range(per): s.step(w)
        out.append(copy.deepcopy(s))
