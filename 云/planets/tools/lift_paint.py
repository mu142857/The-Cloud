"""tools/lift_paint.py：把吊篮按一组状态画到一屏上。lift_sim.py 用它出动图。画的顺序和 scripts/lift.gd 的 _draw 一样。"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
_argv, sys.argv = sys.argv, ["hang_sim.py", "查"]
import hang_sim as H
sys.argv = _argv
ROOT = Path(__file__).resolve().parents[1]
BOX = ROOT.parent / "art/sand_town/凉沟/吊篮"
HERO = ROOT.parent / "art/characters/hero/hero_small.png"
ATLAS = np.array(Image.open(BOX / "图.png").convert("RGBA")); PARTS = json.loads((BOX / "件.json").read_text())["parts"]
rnd = H.rnd
ROPE = [(107, 66, 40), (140, 92, 54), (186, 136, 84), (222, 180, 122), (78, 45, 31)]            # 暗、中、亮、朝太阳的边、拉木杆的那根
WATER = [(196, 170, 132), (236, 214, 172), (255, 246, 214)]


def cell(k, i=0):
    p = PARTS[k]; x, y, w, h = p["cell"]; i %= p["cells"]; return ATLAS[y:y + h, x + i * w:x + i * w + w]


class Rope:
    """画绳。pts 是折线，一格挨一格，拐弯处补一格不断。粗 3：中间一格走纹，朝太阳的一边亮、另一边暗；粗 2：一亮一暗；粗 1：一个颜色。"""
    @staticmethod
    def draw(P, pts, thick=1, twist=0., dark=False):
        last = None; n = 0
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            k = max(int(abs(rnd(xb) - rnd(xa))), int(abs(rnd(yb) - rnd(ya))), 1); flat = abs(xb - xa) > abs(yb - ya)
            for i in range(k + 1):
                x, y = rnd(xa + (xb - xa) * i / k), rnd(ya + (yb - ya) * i / k)
                if (x, y) == last: continue
                if last and x != last[0] and y != last[1]: Rope.one(P, *((x, last[1]) if flat else (last[0], y)), thick, flat, n + twist, dark)
                Rope.one(P, x, y, thick, flat, n + twist, dark); last = (x, y); n += 1
    @staticmethod
    def one(P, x, y, thick, flat, n, dark):
        mid = ROPE[2] if n % 7 < 4 else ROPE[1]
        if thick == 1: return P.px(x, y, ROPE[4 if dark else 1])
        if thick == 2: P.px(x, y, mid); return P.px(x + (not flat), y + flat, ROPE[0])
        s = -1 if flat or x > 2655 else 1; P.px(x, y, mid); P.px(x + s * (not flat), y + s * flat, ROPE[3]); P.px(x - s * (not flat), y - s * flat, ROPE[0])


def skew(P, g, x0, y0, cx, tilt, half=28.):
    """一列一列往下错：歪着的筐。tilt = 边上那一列往下几像素（右边为正）。"""
    w = g.shape[1]; i = 0; ys = [rnd(tilt * (x0 + k - cx) / half) for k in range(w)]
    while i < w:
        j = i + 1
        while j < w and ys[j] == ys[i]: j += 1
        P.img(g[:, i:j], x0 + i, y0 + ys[i]); i = j


def rest():
    """一帧里画图要的全部数。lift.gd 里同名。"""
    return dict(rope=0., low=0., swing=0., tilt=0., slack=4., hum=0., ph=0., lever=0., bend=0., jswing=0., water=0., fill=0., cover=0., hat=0., peek=0, inside=None, goods=0, bell=0., tug=0., lit=0)


DRY = np.array(Image.open(BOX / "干.png").convert("RGBA")) if (BOX / "干.png").exists() else None
def pale(g, on):
    """没水的时候轮子晒得发白，数和 lift.gd 的 DRY 一样。"""
    if not on: return g
    g = g.copy(); g[..., :3] = np.minimum(g[..., :3] * np.array([1.2, 1.15, 1.08]), 255).astype(np.uint8); return g
_dry = [False]
def wheel(P, k, x, y, a): P.img(pale(cell(k, rnd(a / math.tau * PARTS[k]["cells"])), _dry[0]), rnd(x) + PARTS[k]["at"][0], rnd(y) + PARTS[k]["at"][1])
def put(P, k, i=0, dy=0): P.img(cell(k, i), PARTS[k]["at"][0], PARTS[k]["at"][1] + dy)
def turn(P, k, x, y, n): P.img(cell(k, int(math.floor(n)) % 7), rnd(x) + PARTS[k]["at"][0], rnd(y) + PARTS[k]["at"][1])      # 绕在轮上那一段绳


def draw(P, L, s):
    """L：data/lift.json 的一处；s：见 rest()。人站在板上的时候由外面画（在这之后、草席兜之前）。"""
    bend = rnd(s["bend"]); go = s["rope"]; pull = lambda k: rnd(s["lever"] * (PARTS[k]["cells"] - 1))
    def rope(q):
        p = q["pts"]; b = bend if q.get("bend") else 0; h = s["slack"] * q.get("sag", 0)
        if not h: return Rope.draw(P, p, q["thick"], go, q.get("dark"))
        (xa, ya), (xb, yb) = p; Rope.draw(P, [(H.lerp(xa, xb, u), H.lerp(ya, yb + b, u) + 4 * h * u * (1 - u) + s["hum"] * .6 * math.sin(u * math.pi) * math.sin(s["ph"] * 52)) for u in np.linspace(0, 1, 11)], q["thick"], go)
    q = s.get("dry"); _dry[0] = bool(q)
    for k in L["still"]["back"]: put(P, k)
    if q: x, y, w, h = q["pipe"]; P.img(DRY[y:y + h, x:x + w], *q["at"])
    d = L.get("drum")
    if d: wheel(P, d["rim"], *d["at"], go / d["per"]); put(P, L["shoe"], pull(L["shoe"]))
    for q in L["wheels"]: x, y = q["at"][0], q["at"][1] + (bend if q.get("bend") else 0); wheel(P, q["part"], x, y, go / q["per"]); "wrap" in q and turn(P, q["wrap"], x, y, go * q.get("crawl", 1))
    for q in L["ropes"]: rope(q)
    if "jar" in L: jar(P, L["jar"], s)
    if d: turn(P, d["wrap"], *d["at"], go); wheel(P, d["part"], *d["at"], go / d["per"])
    for k in L["still"]["front"]: put(P, k)
    if d: put(P, L["lever"], pull(L["lever"])); wheel(P, d["spool"], *d["at"], go / d["per"])
    for q in L.get("ropes_front", []): rope(q)
    if "bell" in L: bell(P, L["bell"], s)
    basket(P, L, s, bend)


def bell(P, q, s):
    """铃和拉手。拉手的绳绕过短木，另一头拴在弯杆上：往下一拉，弯杆抬起来，闸就松了。"""
    (gx, gy), dn = q["grip"], rnd(s["tug"]); a = q["cord"][0]; half = PARTS["铃"]["cells"] // 2; k = int(H.clamp(rnd(s["bell"] / 9), -(half // 2), half // 2)) + half // 2
    Rope.draw(P, [a, q["ends"][rnd(s["lever"] * (PARTS["刹车"]["cells"] - 1))]], 1); put(P, q["frame"]); hx = gx + rnd(s["bell"] * .03); Rope.draw(P, [(gx, a[1]), (hx, gy + dn)], 1)
    P.img(cell("铃", k + half * s["lit"]), q["at"][0] + PARTS["铃"]["at"][0], q["at"][1] + PARTS["铃"]["at"][1]); P.img(cell("拉手", s["lit"]), hx + PARTS["拉手"]["at"][0], gy + dn + PARTS["拉手"]["at"][1])


def jar(P, q, s):
    y, x = q["top"] + (s["long"] - s["rope"]) / q["per"], q["x"] + s["jswing"]
    for i, (a, b, d) in enumerate(q["lines"]): Rope.draw(P, [(a, b), (x + d, y - 19)], 1, s["rope"])
    if s["fill"] > 0: fall(P, q["spout"], (rnd(x) + 1, rnd(y) + 1), s["fill"], s["ph"])
    wheel(P, q["block"], x, y - 19, s["rope"] / q["block_per"]); turn(P, q["wrap"], x, y - 19, s["rope"] * .2); P.img(cell(q["part"]), rnd(x) - 20, rnd(y) - 24)
    if s.get("dry"):
        a, b, w, h = s["dry"]["jar"]; P.img(DRY[b:b + h, a:a + w], rnd(x) - 20, rnd(y) - 24); u = s["ph"] % s["dry"]["drip"]; f = 490 * u * u; far = y - q["spout"][1]
        if f < far: P.rect(rnd(q["spout"][0] - 2 - 4 * u), rnd(q["spout"][1] + 14 + f * (1 - 14 / far)), 1, 2, WATER[2])
    if s["water"] > 0: pour(P, rnd(x), rnd(y) + q["drain"], q.get("hit"), s["water"], s["ph"])


def fall(P, a, b, k, ph):
    """管口到罐口：一小股弯着落进去。"""
    n = max(int(b[1] - a[1]), 1); w = 1 + (k > .3)
    for i in range(n + 1): u = i / n; x = rnd(H.lerp(a[0], b[0], math.sqrt(u)) + .4 * math.sin(i * .9 - ph * 14)); P.rect(x, a[1] + i, w, 1, WATER[1]); P.px(x, a[1] + i, WATER[2])


def pour(P, x, y0, hit, k, ph):
    """罐底放出来的水：三股，刚出来拧在一起，越往下分得越开、断得越碎。hit：打在木杆上，溅开，再从杆底下滴进草席里。快放完时只剩中间一股。"""
    n = (hit - y0) if hit else 64; w = 3 if k > .66 else 2 if k > .33 else 1
    for i in range(max(n, 1)):
        u = i / 64
        for j in ((0,), (0, 1), (0, 1, -1))[w - 1]:
            if u > .22 and math.sin(i * .5 - ph * 24 + j * 2.1) < (u - .22) * 2.2 - .9: continue
            P.px(x + rnd(j * (1 + 5 * u * u) + .8 * math.sin(i * .3 - ph * 13 + j) * min(u * 5, 1)), y0 + i, WATER[2 if j == 0 else 1 if j == 1 else 0])
    if not hit: return
    for i in range(3 * w):                                       # 溅起来的
        u = (ph * 2.3 + i * .37) % 1; d = (-1 if i % 2 else 1) * (3 + (i * 5) % 9); P.px(x + rnd(d * u), hit - 1 - rnd((3 + (i * 7) % 5) * 4 * u * (1 - u)) + rnd(5 * u * u), WATER[2 if u < .5 else 1])
    P.rect(x - 2, hit - 1, 5, 1, WATER[2 if math.sin(ph * 30) > 0 else 1])
    for i in range(3): u = (ph * 1.5 + i * .41) % 1; P.rect(x - 5 + i * 5, hit + 6 + rnd(9 * u * u), 1, 2 if u < .5 else 1, WATER[1])


def basket(P, L, s, bend=0):
    x, fy, tl = L["x"], L["floor"] + rnd(s["low"]), s["tilt"]; dx = rnd(s["swing"]); dy = fy - 2262; ox = x - 2650; ring = fy - L["ring"]; cx = x + dx; yk = lambda q: rnd(tl * q / 28)
    (tx, ty) = L["rope"]; ty += bend; n = max(int((ring - ty) / 10), 2); hum = s["hum"] * min((ring - ty) / 90, 1); Rope.draw(P, [(tx + dx * u + hum * math.sin(u * math.pi) * math.sin(s["ph"] * 40), ty + (ring - ty) * u) for u in np.linspace(0, 1, n + 1)], 3, s["rope"])
    for q in (-23, 23): Rope.draw(P, [(cx, ring), (cx + q, ring + 8 + yk(q))], 1)
    for q in (-25, 25): Rope.draw(P, [(cx + q, ring + 11 + yk(q)), (cx + q, fy - 26 + yk(q))], 1)
    part = lambda k, i=0: skew(P, cell(k, i), PARTS[k]["at"][0] + ox + dx, PARTS[k]["at"][1] + dy, cx, tl)
    P.img(cell("铁环", int(H.clamp(rnd(-dx * 7 / max(ring - ty, 1)), -3, 3)) + 3), cx - 7, ring - 7); part("筐后"); part("横担"); part("货", s["goods"])
    if s["inside"]: s["inside"](P, cx, fy, yk)
    k = rnd(s["cover"] * (PARTS["草帘"]["cells"] - 1)); k and part("草帘", k)
    under = lambda q, i=0: P.img(cell(q, i), cx + rnd(s["hat"]) + PARTS[q]["at"][0], fy + yk(s["hat"]) + PARTS[q]["at"][1])          # 帘子底下的人：跟着他站的地方走
    if k >= PARTS["草帘"]["cells"] - 2: under("帽包", 0 if k < PARTS["草帘"]["cells"] - 1 else s["peek"])
    part("筐前"); k == PARTS["草帘"]["cells"] - 1 and under("衣角")
    for q in (-25, 25): z = fy - 28 + yk(q) + (3 if q < 0 else 0); P.rect(cx + q - (q > 0), z, 2, 4, ROPE[2]); P.rect(cx + q - (q > 0), z + 4, 2, 1, ROPE[0])


def mat_line(m, x): return m["y"] + m["sag"] * max(math.sin(math.pi * H.clamp((x - m["x0"]) / (m["x1"] - m["x0"]), 0, 1)), 0)**.8
def wings(P, m, deg):
    """两扇帘子。deg：各转了几度，往下为正。"""
    for k, hx, a in zip(("席左", "席右"), m["gate"], deg): n = PARTS[k]["cells"]; P.img(cell(k, int(H.clamp(rnd(a / 8) + n // 2, 0, n - 1))), hx + PARTS[k]["at"][0], m["y"] + PARTS[k]["at"][1])
def mat(P, m, sag):
    g = cell(m["part"]); w = g.shape[1]; ys = [rnd(mat_line(m, m["x0"] + i) + sag(m["x0"] + i)) for i in range(w)]; i = 0
    while i < w:
        j = i + 1
        while j < w and ys[j] == ys[i]: j += 1
        P.img(g[:, i:j], m["x0"] + i, ys[i] - m["row"]); i = j


# ---------------------------------------------------------------- 背景：码头那几层，抠掉旧吊架
_L = None
def layers():
    global _L
    if _L is None:
        _L = H.layers(["盆码头"])
        for l in _L["沟底"]:
            if l["n"] == "6_后排": a = l["a"]; ox, oy = l["at"]; a[2060 - oy if oy < 2060 else 0:2262 - oy, 2472 - ox:2740 - ox] = 0; a[2262 - oy:, 2560 - ox:2760 - ox] = 0
        _L["沟底"] = [l for l in _L["沟底"] if l["n"] != "6d_秤砣绳" and "筐" not in l["n"]]
    return _L


_mask = None
_kept = {}
def _set(cx, cy):
    """不动的几层，镜头在同一处就不重拼。返回 (人后面的那张, 板前面的那几层)。"""
    global _mask
    if (cx, cy) in _kept: return _kept[cx, cy]
    if _mask is None: _mask = np.array(Image.open(H.ART / "沟底/外罩.png").convert("RGBA"))
    def lay(P, l):
        if l["cx"] and not l["cx"][0] <= cx <= l["cx"][1] or l["cy"] and not l["cy"][0] <= cy <= l["cy"][1]: return
        x = l["at"][0] - rnd(l["v"] * (cx - 1000)) + cx if l["v"] != 1 else l["at"][0]; y = l["at"][1] - rnd(l["vy"] * cy) + cy if l["vy"] != 1 else l["at"][1]; P.img(l["a"], x, y)
    A = layers()["沟底"]; far = H.Paper(cx, cy)
    for l in A:
        if l["v"] < 1 and not l["mask"] and not l["n"].startswith(("倒影", "碎光", "11")): lay(far, l)
    out, m = H.Paper(cx, cy), H.Paper(cx, cy); [lay(out, l) for l in A if l["n"].startswith("外_")]; m.img(_mask, 1560, 2000); z = out.ok & m.ok; far.a[z] = out.a[z]
    for n in ("4b_湿沿", "5_崖身", "6_后排"): [lay(far, l) for l in A if l["n"] == n]
    put(far, "陶管上"); [lay(far, l) for l in A if l["n"] == "7b_叶"]
    def group(*ns):                                              # 只在某一段高度才有的前景（坎一那几块）是给西边站着看的，不放
        P = H.Paper(cx, cy); [lay(P, l) for l in A if l["n"].startswith(ns) and not l["cy"]]; return P
    if len(_kept) > 3: _kept.clear()
    _kept[cx, cy] = far, group("8_脚下", "8b_小东西"), group("8c_近岸", "10_", "12_"); return _kept[cx, cy]


def dock(cx, cy, body, deck=None, over=None):
    """码头一屏。body(P)：吊篮；deck：hang_sim 的 Deck；over(P)：站在板上的人和草席兜。"""
    far, foot, front = _set(cx, cy); P = H.Paper(cx, cy); P.a[:] = far.a; P.ok[:] = far.ok
    D = deck or H.Deck(H.key("盆码头"), H.Host()); D.sit = {}; back, main = H.Ops(), H.Ops(); D.paint(back, main)
    back.play(P); body(P); [put(P, k, 0, rnd(D.sag(PARTS[k]["at"][0] + 15))) for k in ("花筐", "绳盘")]; P.a[foot.ok] = foot.a[foot.ok]; main.play(P); put(P, "护木"); put(P, "板下绑绳"); over and over(P); P.a[front.ok] = front.a[front.ok]; return P
