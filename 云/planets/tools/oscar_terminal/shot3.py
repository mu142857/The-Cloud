"""图三 · 出发口：一次只送一个人。很安静。世界坐标左上角 (2300, 196)"""
from .shot1 import *
from .sky import sky, window
FL3 = 224; DX, DY = 300, 206                                            # 门正中、门槛
DOOR = Light(DX, 172, 1.7, 40, 22, "q", None, 1, 12); NIGHT = Light(60, 20, .4, 120, 60, "q")
def door_shape(c, h, w, y1=DY): return (c.box(DX - w, y1 - h + w, DX + w, y1)) | (c.disc(DX, y1 - h + w, w, w) & (c.Y < y1 - h + w))
RINGS = ((132, 50, "stone", 3.0, 0), (126, 45, "stone", 2.2, .25), (120, 40, "brass", 3.2, .4), (117, 37.5, "stone", 2.6, .62), (110, 31, "stone", 2.2, .9), (104, 26, "brass", 4, 1.1))
def door(c):
    """一层层凹进去的门：石、铜、石，最里头是光。门洞只容一个人"""
    for h, w, m, l, _ in RINGS: c.put(door_shape(c, h, w), m, l)
    a = door_shape(c, 101, 23); u = np.abs(c.X - DX) / 23; v = (DY - c.Y) / 101; g = 6.6 - np.floor(u * 4) * .9 - np.floor(np.clip(v - .25, 0, 1) * 5) * .9 + np.where(v < .06, 1, 0); c.put(a, "warp", g, 0)
    for y in (DY - 78, DY - 52, DY - 26): c.shade(c.box(DX - 23, y, DX + 23, y + 1) & a, -.9)
def door_glow(c, k=1.0):
    """光从门里往外照。门框是一块块砌的石头，一块一个亮度：贴着门的那圈最亮，每往外一圈暗下来；越往拱顶越暗"""
    cy = DY - 132 + 50; t = np.arctan2(np.maximum(cy - c.Y, 0), c.X - DX); up = c.Y >= cy; row = np.where(up, np.floor((DY - c.Y) / 17), 5 + np.floor((np.pi / 2 - np.abs(t - np.pi / 2)) / (np.pi / 2) * 2.999)); side = c.X > DX; done = door_shape(c, 101, 23); r = rng(31); J = np.array([[r.uniform(-.35, .35) for _ in range(9)] for _ in range(12)])
    for i in range(5, -1, -1):
        h, w, m, _, e = RINGS[i]; b = door_shape(c, h, w) & ~done; done |= b; n = np.clip(row, 0, 8).astype(int); fall = np.array([1, 1, .97, .88, .76, .64, .52, .42, .34])[n]; v = e * fall * k; c.l[b] += np.round(v * 4.4 + J[i * 2 + side.astype(int), n] * (v > .15))[b]; c.q[b] = np.maximum(c.q, np.floor(np.clip(v * .72, 0, .8) * 6 + .5) / 6)[b]
        if m == "stone" and w > 28: s = b & ((np.roll(n, -1, 0) != n) & up | (np.roll(n, -1, 1) != n) & ~up); c.j[s] = 1
        inn = b & (np.roll(done & ~b, 1, 1) & side | np.roll(done & ~b, -1, 1) & ~side) if i < 5 else b & False; c.l[inn & (e > .2)] += 1       # 石头朝门那条棱
def going(c, who, x, y):
    """正在走的那位：上半身已经没了，剩下的一截边上一列列往上散"""
    p, f = folk.person(who); light(p, [Light(60, 40, 1.4, 60, 40, "q")], .3, 1.1, .5); r = rng(9); cut = np.zeros(120); i = 0
    while i < 120: q = int(r.integers(1, 5)); cut[i:i + q] = r.integers(0, 12); i += q
    gone = p.Y < 108 - 38 + cut[None] - 6; edge = (p.m > 0) & ~gone & (p.Y < 108 - 38 + cut[None] - 1); p.m[gone] = 0; p.put(edge, "warp", 9, 0); p.l[p.m > 0] -= 0; c.over(p, x - 60, y - 108)
    for i in range(16): X, Y = x + int(r.normal(0, 9)), y - 36 - int(abs(r.normal(0, 22))); c.rect(X, Y, X + 1, Y + (2 if r.random() < .4 else 1), "warp", 9.6, 0)
def shoe(c, x, y, m, l, w=9, tall=0):
    if tall: c.round(c.box(x - w // 2, y - tall, x - w // 2 + 5, y - 2), m, l, 2)
    c.round(c.blob([(x - w / 2, y - 5), (x - w / 2 + 4, y - 5), (x + w / 2 - 1, y - 3), (x + w / 2, y), (x - w / 2, y)]), m, l, 2); c.rect(x - w // 2, y - 1, x + w // 2 + 1, y, "leather", 1.4)
def draw(R=None, people=True):
    L = [DOOR, NIGHT]; s = sky(480, 270, 178, 9, False); w = K(); tiles(w, 0, 0, 480, 200, 3.7, seed=41, fall=(-1.1, .25)); w.rect(0, 157, 480, 165, "stone", 3.4); [w.rect(x, 157, x + 1, 165, "stone", 2.4) for x in range(8, 480, 15)]; w.rect(0, 165, 480, 166, "tile", 1.2)
    slabs(w, 0, 200, 480, FL3, 2.4, 52, 24, 6); mould(w, 0, 480, 194, [(2, 3.6, 0), (4, 2.6, 0)], "stone", 3); w.rect(0, 196, 480, 197, "brass", 3.8); window(w, 34, 92, 0, 148, s, 2, (40, 96), 30)
    column(w, 158, 0, FL3, 26, 2.8, cap=False, band=(153,)); [words(w, t, 209, y, "stone", 2.8, 12, g, 1, "m", 0) for t, y, g in (("出发", 72, 6), ("DEPARTURES", 92, 0), ("DÉPARTS", 109, 1))]; clear(w, 172, 72, 246, 124); stain(w, 404, 166, 26, 3, 5)
    light(w, L, .5, 1.3, .6); corners(w, 1.5, 290, 160); door(w); door_glow(w); fl = K(); slabs(fl, 0, FL3 + 3, 480, 270, 1.6, 78, 43, 15, vein=.4); fl.rect(0, FL3, 480, FL3 + 2, "stone", 3.8); fl.ny[FL3:FL3 + 2] = -1; fl.rect(0, FL3 + 2, 480, FL3 + 3, "brass", 4.2)
    for i in range(3): x = 52 + (2 - i) * 9; y = DY + i * 6; fl.rect(DX - x, y, DX + x, y + 6, "stone", 2.4); fl.rect(DX - x, y, DX + x, y + 2, "stone", 3.8); fl.ny[y:y + 2, DX - x:DX + x] = -1; fl.rect(DX - x, y + 2, DX + x, y + 3, "stone", 1.6)
    light(fl, L + [Light(DX, DY - 10, .5, 30, 16, "q", None, 1, 16)], .5, 1.1, .6); fl.rect(222, FL3, 226, FL3 + 2, "brass", 7)
    b = K()
    for x, y, m, l, W_, t in ((362, FL3, "leather", 4, 10, 0), (369, FL3, "leather", 4.4, 10, 0), (385, FL3, "olive", 4, 8, 9), (392, FL3, "olive", 4.6, 8, 9), (408, FL3, "red", 4.4, 7, 0), (413, FL3, "red", 5, 7, 0)): shoe(b, x, y, m, l, W_, t)
    light(b, L, .5, 1.4, .6); w.over(fl); w.over(b); c = w
    if people: going(c, "stilt", DX - 5, DY); put_person(c, "trio", 200, FL3, L)
    im = c.image(R)
    if people: HE.put(im, HE.stand(120, FL3), L, .8)
    im = Image.fromarray(reflect(np.array(im), FL3 + 3, 270, [(DX + a, h, k, (36, 84, 74), n) for a, h, k, n in ((-34, 2, .4, 20), (-21, 4, .6, 30), (-4, 8, 1.0, 46), (13, 4, .75, 38), (26, 3, .5, 27), (41, 2, .35, 17))], .2)); n = K(); column(n, 468, -4, 274, 46, 1.6, cap=False, base=False, band=(52, 58)); hose(n, [(440, -6), (438, 60), (443, 130), (437, 200), (441, 280)], 4, 'iron', 2); coatrack(n, 26, 284, 1.4); light(n, L, .1, 1.1, .4, .6); im.alpha_composite(n.image(R)); return im
