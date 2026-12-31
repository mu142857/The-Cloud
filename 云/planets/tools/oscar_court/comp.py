"""离线拼街：层次、行人、雨、湿地、光晕照抄 oscar_law_gate.street()（那边的数照 city_test.tscn），多了三样：能往西接到 -960、镜头能往上抬、法院门前的行人稀下来。
游戏里照 docs/奥斯卡最高法院/说明.md 的「接线」做，这里拼出来的就是那个样子。"""
import numpy as np
from PIL import Image
import oscar_law_gate as g, oscar_metro_preview as mp
from . import wall as V, people as P, statue as ST
LAMPS = [130.5 + 240 * i for i in range(-4, 6) if i != -1]; UP = 80                     # 缓冲区的第 0 行是世界 y = -80
_c = {}
def statue():
    if "statue" not in _c: _c["statue"] = ST.image()
    return _c["statue"]
def beam(cam, wide, HB):
    """泛光灯在雨雾里打出来的一片：灯口最亮，往外散掉，两条边是直的；落到旁边墙上的只剩一点"""
    yy, xx = np.mgrid[:HB, :wide]; dx, dy = xx + cam - ST.LAMP[0] + .5, yy - UP - ST.LAMP[1] + .5; d = np.hypot(dx, dy); t = np.degrees(np.arctan2(dy, -dx)); k = (t > -28) & (t < 84) & (yy - UP < 219); v = np.clip(1 - d / 190, 0, 1) ** 1.2 * np.where((t > -12) & (t < 72), 1, .55); return np.where(k, np.floor(v * 16 + .5) / 16, 0) * np.where((xx + cam > -150) & (xx + cam < -58), 1, .3 * np.clip(1 - (-150 - xx - cam) / 70, 0, 1))
def layer():
    """外墙两张：后面是墙，前面没有。铁箱和鸟画在像上"""
    if "wall" not in _c: _c["wall"] = V.paint()
    return _c["wall"]
# 台阶上等着的人：谁、站在哪一级、朝哪边。级数从平台往下数
def crowd_steps():
    if "steps" in _c: return _c["steps"]
    C = V.C; o = []; add = lambda c, x, y, **k: o.append((y, *P.street(c, x, y, **k)))
    add(P.who("mossling", sit=(4, 9)), -630, 182); add(P.sprite(P.sleeper), -585, 194); add(P.who("snail"), -624, 212)
    add(P.who("stilt", True), -424, 176); add(P.sprite(P.toad, True), -376, 188); add(P.who("hermit_sit", True), -346, 206); add(P.sprite(P.files, n=6, seed=8), -408, 206)
    _c["steps"] = sorted(o, key=lambda q: q[0]); return _c["steps"]
# 楼角以西的行人：后排八个里走一个，中排六个里走一个，最近那排一个不走，像和路牌前面是空的；别的都进了西口地铁
def street(cam, top=40, wide=480, look=None, hero=None, clock=0., crowd=True, near=True, vig=True, folks=True, court=True, text=True):
    """cam 左沿的世界 x；top 上沿的世界 y；hero：(Hero, 在不在台阶上)"""
    look = cam if look is None else look; HB = UP + 310 + 40; o = np.zeros((HB, wide, 3)); C_ = "art/city/"; L = "planets/art/oscar/law/"
    def blit(s, x, y):
        x, y = round(x), round(y) + UP; a, b, c, d = max(0, x), min(wide, x + s.shape[1]), max(0, y), min(HB, y + s.shape[0])
        if a < b and c < d: q = s[c - y:d - y, a - x:b - x]; k = q[..., 3:] / 255.0; o[c:d, a:b] = o[c:d, a:b] * (1 - k) + q[..., :3] * k
    put = lambda s, x, y: blit(s, x - cam, y)
    def lay(n, k):
        t = mp.pic(C_ + n + ".png"); xs = (np.arange(wide) + round(cam - look + look * k)) % t.shape[1]; blit(t[:, xs], 0, 0)
    def people(n, w, h, feet, way, num, seed, lo=None, hi=None, rim=None, tint=None, k=1.0):
        r = np.random.default_rng(seed); sheet = mp.pic(f"{C_}hood_{n}.png"); x0 = r.uniform(0, 960); off = cam - look + look * k
        for i in range(num):
            way_ = way or (1 if i % 2 else -1); x = (x0 + (i + r.uniform(-.08, .08)) * 960 / num) % 960; f, q = r.integers(0, 8), r.integers(0, 10); v = h * .2159 * k; x = (x + way_ * v * clock) % 960; f = int(f + clock * v / (h * .3958) * 8) % 8; cell = sheet[q * h:q * h + h, f * w:f * w + w]; cell = cell if way_ > 0 else cell[:, ::-1]; e = cell[..., :1].astype(float)
            if tint: c = e * np.array(tint)
            else: lo_, hi_, rm = (np.array(v) * 255 for v in (lo, hi, rim)); c = np.where(e > 248, rm, np.where(e > 190, (hi_ + rm) / 2, lo_ + (hi_ - lo_) * np.clip((e - 30) / 146, 0, 1)))
            for j in range(-3, 3):
                X = x + 960 * j
                if k == 1.0 and court and X < V.AT["楼角"] and (num < 6 or i % (8 if num > 14 else 6) != 1): continue                      # 往西走的，只有零星几个走到法院
                blit(np.dstack([c, cell[..., 3]]), X - off - w / 2, feet - h + 1)
    def rain(n, seed, bottom, length, al, boost, foot=228):
        r = np.random.default_rng(seed)
        for _ in range(int(n * wide / 960 * (1 if top >= 0 else 1))):
            x, y, m = r.uniform(-20, wide), r.uniform(0, 1), length * r.uniform(.7, 1.1); y0 = min(20, top); y = y0 + (y * (bottom - y0) + clock * 30 * m) % (bottom - y0); hx_ = min(abs(x + cam - q) for q in LAMPS); lit = boost and y > 112 and hx_ < 3.5 + (y - 118) * .29; a = al * (3 if lit else 1) * (.45 if y > 183 and not lit else 1); col = np.array((168, 184, 191) if lit else (158, 168, 178))
            for i in range(int(m)):
                px, py = int(x + i * .2), int(y + i)
                if 0 <= px < wide and py < bottom: o[py + UP, px] = o[py + UP, px] * (1 - a) + col * a
    def words(s, x, y, w, col, up=None):
        q = np.zeros((270, 480, 3)); mp.text(q, s, 0, 0, w, "#ffffff", 1); m = (q.sum(-1) > 0)[:20, :w]
        for (dx, dy), cl in ((((1, 1), up),) if up else ()) + (((0, 0), col),): put(np.dstack([np.where(m[..., None], np.array(mp.hexc(cl)), 0), m * 255]), x + dx, y + dy)
    for n, k in (("sky", 0), ("ridge", .06)): lay(n, k)
    o[:UP] = o[UP:UP + 1] if top >= 0 else o[UP:UP + 1]
    lay("far", .18); people(11, 14, 11, 133, 0, 40, 3, tint=(.471, .478, .494), k=.18); lay("midfar", .38); people(18, 18, 18, 155, 0, 30, 5, tint=(.424, .435, .447), k=.38)
    lay("mid", .62); people(30, 26, 30, 177, 0, 22, 7, tint=(.38, .388, .404), k=.62); rain(560, 42, 226, 6, .2, False); lay("main", 1)
    for n, x0 in (("gate_west_in", g.span(g.WEST, -1)[0]), ("gate_east_in", g.span(g.EAST, 1)[0])): put(mp.pic(L + n + ".png"), x0, 36)
    put(mp.pic(L + "office_in.png"), g.DOOR[0], g.DOOR[1]); put(mp.pic(L + "office_door.png")[:, :50], g.DOOR[0], g.DOOR[1])
    for n, (x0, _) in g.PIECES.items(): put(mp.pic(L + n + ".png"), x0, 36)
    if court:
        put(layer(), -V.OX, -V.OY); o += np.array((58, 70, 74)) * beam(cam, wide, HB)[..., None]; s_, (sx, sy) = statue(); put(s_, sx, sy)
    if text:
        for gx in (g.WEST, g.EAST): words("法务街地铁", gx - 45, 80, 90, "#857249")
        g.plate(put)
    for x in g.READERS: put(np.dstack([mp.pic("reader_law")[:, :16, :3] * .42, mp.pic("reader_law")[:, :16, 3]]), x - 8, 156)
    put(mp.pic(L + "dispenser_wall.png"), g.PRINT - 19, 148)
    for x in g.KIOSKS: put(mp.pic(L + "kiosk_wall.png")[:, 52:104], x - 26, 141)
    if court and text:
        for i, q in enumerate("星球最高法院"): words(q, V.C - 65 + i * 22, 4, 20, "#93a09a", "#07090b")                 # 凿在石梁上，待定；暗的一边在下，像凹进去的
        for i, (q, cl) in enumerate((("星球最高法院", "#7c867a"), ("Supreme Court", "#5e6860"), ("Cour suprême", "#5e6860"))): words(q, V.SIGN[0] - 45, V.SIGN[1] + 3 + i * 13, 90, cl)
        for i, q in enumerate("0017"): words(q, V.C - 21 + 11 * i, 39, 10, "#a8905c")
    def me(h, sc=1):
        d = min([abs(h.x - q) for q in LAMPS] + [max(0, abs(h.x + 104) - 45)]); k = min(1, max(0, 1 - np.hypot(d, 38) / 76) * 2); from_ = np.array((.50, .55, .55)) + .22 * k
        from oscar_terminal import hero as HE
        a, (X, Y) = (h.im, h.at) if hasattr(h, "im") else HE.pose(h); a = np.array(a).astype(float); a[..., :3] *= from_ * (1.0 + .16 * (h.y < 216)); put(a, X, Y)
    if court and folks:
        done = False
        for y, s, X, Y in crowd_steps():
            if hero and hero[1] and not done and y > hero[0].y + 1: me(hero[0]); done = True
            put(s, X, Y)
        if hero and hero[1] and not done: me(hero[0])
    elif hero and hero[1]: me(hero[0])
    ramp = dict(lo=(.012, .02, .024), hi=(.169, .18, .192), rim=(.294, .302, .318)), dict(lo=(0, .004, .004), hi=(.212, .22, .235), rim=(.447, .459, .475)), dict(lo=(0, 0, .004), hi=(.094, .106, .118), rim=(.271, .282, .294))
    if crowd: people(90, 66, 90, 223, -1, 16, 11, **ramp[0]); people(100, 72, 100, 226, 1, 12, 14, **ramp[1])
    rain(640, 43, 228, 9, .27, True)
    if near and crowd: people(110, 79, 110, 228, -1, 3, 12, **ramp[2])
    yy, xx = np.mgrid[:HB, :wide]; yy = yy - UP
    for lx in LAMPS:
        w = 3.5 + 35.5 * np.clip((yy - 118) / 110, 0, 1); al = np.where((yy >= 118) & (yy < 228) & (abs(xx + cam - lx) < w), np.interp(yy, (118, 178, 228), (.22, .13, 0)), 0); o += np.array((199, 219, 230)) * al[..., None]
    if hero and not hero[1]: me(hero[0])
    o = np.clip(o, 0, 255)[UP + top:UP + top + 270]; src = o.copy(); g0 = 228 - top
    for y in range(g0 + 5, 270):                                          # 湿地：照 city_wet.gdshader，镜轴跟着镜头走
        d = y - g0; dep = min(1, (d - 1) / 80); off = int(np.floor(np.sin(d // 2 * 1.9 + clock * 1.3) * 1.2 * (.2 + .8 * dep) + .5)); sy = int(max(0, np.floor(g0 + 1 - d * (1 + .0125 * d) + .5))); tint = np.array((.78, .86, .97)); k = .4 + (.18 - .4) * dep; acc = np.zeros((wide, 3))
        for q in (150, 112, 88, 62, 38, 24): c = np.roll(src[max(0, g0 - q)], -off, 0); u = np.clip((c @ np.array([.3, .59, .11]) / 255 - .4) / .22, 0, 1); acc = np.maximum(acc, c * (u * u * (3 - 2 * u))[:, None])
        o[y] = src[y] * (1 + (.55 - 1) * k / .4) + np.roll(src[sy], -off, 0) * tint * k + np.minimum(acc * tint * .95 * (1 - dep * .35), 41)
    for lx in [q + .5 for q in LAMPS] + [721]:
        for n, y in (("glow_halo", 117 if lx != 721 else 193), ("glow_pool", 238 if lx != 721 else 235)):
            t = mp.pic(f"{C_}{n}.png"); x0, y0 = round(lx - cam - t.shape[1] / 2), round(y - top - t.shape[0] / 2); a, b = max(0, x0), min(wide, x0 + t.shape[1]); c, e = max(0, y0), min(270, y0 + t.shape[0])
            if a < b and c < e: q = t[c - y0:e - y0, a - x0:b - x0].astype(float); o[c:e, a:b] += q[..., :3] * q[..., 3:] / 255
    if vig and wide == 480:
        yy, xx = np.mgrid[:270, :480]; v = np.hypot(((xx + .5) / 240 - 1) * 1.2, (yy + .5) / 135 - 1); v = np.clip((v - .7) / .95, 0, 1); v = (v * v * (3 - 2 * v))[..., None]; o *= 1 - v + v * np.array((.92, .93, .95)) * .45
    return np.clip(o, 0, 255).round().astype(np.uint8)
def stand(x, y=228, left=False):
    from oscar_terminal import hero as HE
    return HE.stand(x, y, left)
