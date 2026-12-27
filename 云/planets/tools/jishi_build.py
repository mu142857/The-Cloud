#!/usr/bin/env python3
"""赶集路和集市：读 ../docs/砂岩星球/赶集路.json、集市.json（只读），出 sand_ganji、sand_ji_* 的 walk.json 和色块图，
再出 data/maps/sand_ji.json（路人往哪儿站、多密，给 scripts/crowd.gd），再往 data/world.json 的 residents 里添还没有的居民（已经有的不动）。
布局改了就重跑：python3 tools/jishi_build.py，再 --import。walk.json、sand_ji.json 不要手改。
摊子按四段开合：每个摊两张小图，「摊_名字」是开着（布和货），「摊_名字_收」是收了（布卷在梁上）；木头架子画在 lower 层，四段都在、都能踩。"""
from daqu import *

PARTS = ["morning", "noon", "afternoon", "evening"]
CLOTH = [(.62, .13, 30), (.60, .07, 190), (.82, .11, 86), (.66, .09, 130), (.77, .07, 14), (.72, .10, 56), (.58, .07, 235)]      # 没有紫色：紫色只给警察
PALE = (.92, .02, 84)


class Local(Pic):
    """同一张画布，换成大区自己的坐标（左上角是 0,0）"""
    def __init__(s, p, x0, y0):
        s.p, s.k = p, (x0, y0)
        s.o = (p.o[0] - x0, p.o[1] - y0)

    im = property(lambda s: s.p.im)
    d = property(lambda s: s.p.d)


def post(p, x, foot, top, w=6, c=(.52, .05, 50)):
    p.box(x, top, x + w, foot + 1, lch(*c)); p.box(x, top, x + max(1, w // 4), foot + 1, lch(c[0] + .13, c[1], c[2] + 8))


def plank(p, x0, y0, x1, y1=None, thick=7):
    y1 = y0 if y1 is None else y1
    p.poly([(x0, y0), (x1, y1), (x1, y1 + thick), (x0, y0 + thick)], lch(.58, .055, 54))
    p.poly([(x0, y0), (x1, y1), (x1, y1 + 1), (x0, y0 + 1)], lch(.74, .055, 62))
    for x in range(round(x0) + 19, round(x1), 19): y = y0 + (y1 - y0) * (x - x0) / (x1 - x0); p.box(x, y + 2, x + 1, y + thick, lch(.46, .05, 48))


def flight(p, a, b, c=(.72, .05, 60), rise=9):
    """一级一级的石阶，底下透空"""
    if a[1] > b[1]: a, b = b, a
    n = max(2, round((b[1] - a[1]) / rise)); dx, dy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    for i in range(n):
        x0, x1 = sorted((a[0] + dx * i, a[0] + dx * (i + 1))); y = a[1] + dy * (i + .5)
        p.box(x0, y, x1, y + 17, lch(c[0] - .16, c[1], c[2] - 10)); p.box(x0, y, x1, y + 9, lch(c[0] - .07, c[1], c[2] - 6)); p.box(x0, y, x1, y + 3, lch(c[0] + .10, c[1], c[2] + 6))


def cloth(p, x0, x1, y0, y1, k, i):
    """一块棚布，每种边和条纹不一样，脚踩在 y0~y1 这条线上"""
    c = CLOTH[k % len(CLOTH)]; st = i % 4
    n = max(2, int((x1 - x0) / (11, 18, 999, 26)[st])); w = (x1 - x0) / n; dep = (13, 9, 16, 11)[st]
    Y = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    for j in range(n):
        a, b = x0 + j * w, x0 + (j + 1) * w
        p.poly([(a, Y(a)), (b - 1, Y(b)), (b - 1, Y(b) + dep)] + ([((a + b) / 2, Y(a) + dep + 5)] if st in (0, 3) else []) + [(a, Y(a) + dep)], lch(*(c if j % 2 == 0 else PALE if st != 3 else (c[0] + .10, c[1] * .8, c[2]))))
    p.poly([(x0, y0), (x1 - 1, y1), (x1 - 1, y1 + 1), (x0, y0 + 1)], lch(min(.96, c[0] + .16), c[1] * .7, c[2]))


def disc(p, cx, cy, r, c, w=0):
    box = [round(cx - r) - p.o[0], round(cy - r) - p.o[1], round(cx + r) - p.o[0], round(cy + r) - p.o[1]]
    p.d.ellipse(box, **(dict(outline=c, width=w) if w else dict(fill=c)))


def pot(p, x, y, w, h, k=0):
    L, C, a = [(.50, .075, 38), (.58, .085, 48), (.42, .05, 30), (.66, .06, 68)][k % 4]
    p.poly([(x + w * .22, y - h), (x + w * .78, y - h), (x + w - 1, y - h * .55), (x + w * .78, y - 1), (x + w * .22, y - 1), (x, y - h * .55)], lch(L, C, a)); p.poly([(x + w * .22, y - h), (x + w * .42, y - h), (x + w * .26, y - h * .55), (x + w * .38, y - 1), (x + w * .22, y - 1), (x, y - h * .55)], lch(L + .12, C, a + 10))
    p.box(x + w * .16, y - h, x + w * .84, y - h + 2, lch(L + .07, C, a + 6))


# ================================================================= 赶集路
class Road(Region):
    """旧门板两头和沟沿只差不到 1 像素，当成打叉的两条路人会踩不稳：两头直接接在沟沿上，按岔口走（不按走门板，按住 ↓ 下沟）"""
    def _jumps(s):
        for p in s.P:
            if p["a"] == "旧门板左": p.update(a="沟西沿", b="沟东沿", points=[s.N["沟西沿"], s.N["沟东沿"]]); s.N["旧门板左"], s.N["旧门板右"] = s.N["沟西沿"], s.N["沟东沿"]
        s.D["steps"] = []
        super()._jumps()


G = Road("赶集路")
cliff, lower, main = G.canvas(), G.canvas(), G.canvas()
line = G.joined("路西头~沟西沿", "沟西沿~沟底", "沟底~沟东沿", "沟东沿~路东头")
S = lambda x: float(np.interp(x, [q[0] for q in line], [q[1] for q in line]))
G.soil(main, S, seed=17)
lc, ll, lm = (Local(p, *G.D["offset"]) for p in (cliff, lower, main))
s_ = lambda x: S(x + G.x0) - G.y0
N = {k: (v[0] - G.x0, v[1] - G.y0) for k, v in G.N.items()}
far = lch(.74, .05, 48)                                                        # 很远的鼓楼和桥，越往右走越近
lc.poly([(1066, 330), (1072, 262), (1104, 262), (1110, 330)], far); lc.poly([(1060, 262), (1088, 240), (1116, 262)], lch(.70, .07, 36))
r = R(2)
lc.poly([(860, 345)] + [(x, 344 - 22 * min(1, (x - 860) / 130) + r.randint(-1, 1)) for x in range(880, 1301, 20)] + [(1300, 380), (860, 380)], lch(.80, .04, 60))
for a, b in ((20, 460), (810, 1190)):                                          # 车辙
    for k in (6, 13):
        for x in range(a, b, 14): lm.poly([(x, s_(x) + k), (x + 9, s_(x + 9) + k), (x + 9, s_(x + 9) + k + 1), (x, s_(x) + k + 1)], lch(.52, .06, 40))
for x in range(556, 740, 23): lm.poly([(x, s_(x) + 9), (x + 3, s_(x) + 4), (x + 9 + x % 7, s_(x) + 4), (x + 12 + x % 7, s_(x) + 9)], lch(.74, .04, 60))
a, b = N["旧门板左"], N["旧门板右"]
plank(lm, a[0], a[1], b[0], b[1])
for x in range(round(a[0]) + 84, round(b[0]) - 20, 84): lm.box(x, a[1] - 1, x + 3, a[1] + 6, lch(.40, .05, 46))
a, b = N["翻了的车左"], N["翻了的车右"]; g = s_(257)
ll.poly([(a[0], a[1]), (b[0], b[1]), (b[0] - 6, g + 4), (a[0] + 8, g + 4)], lch(.58, .06, 52)); ll.box(a[0], a[1], b[0], a[1] + 4, lch(.74, .055, 62))
for x in range(round(a[0]) + 16, round(b[0]) - 6, 18): ll.box(x, a[1] + 6, x + 2, g, lch(.46, .05, 48))
a, b = N["车轮上左"], N["车轮上右"]; m = (a[0] + b[0]) / 2; g = s_(m); rr = (g - a[1]) / 2
disc(ll, m, a[1] + rr, rr, lch(.50, .06, 48), 6)
for t in (0, 1.05, 2.1): ll.d.line([(m - rr * .85 * math.cos(t) - ll.o[0], a[1] + rr - rr * .85 * math.sin(t) - ll.o[1]), (m + rr * .85 * math.cos(t) - ll.o[0], a[1] + rr + rr * .85 * math.sin(t) - ll.o[1])], fill=lch(.55, .06, 50), width=3)
ll.box(a[0], a[1], b[0], a[1] + 4, lch(.70, .055, 60))
a, b = N["歇脚石左"], N["歇脚石右"]
ll.poly([(a[0], a[1]), (b[0], b[1]), (b[0] + 12, s_(b[0]) + 4), (a[0] - 14, s_(a[0]) + 4)], lch(.66, .06, 44)); ll.poly([(a[0], a[1]), (b[0], b[1]), (b[0] + 3, b[1] + 6), (a[0] - 4, a[1] + 6)], lch(.82, .06, 60))
r = R(9)
for x in (60, 190, 520, 770, 880, 1110):
    for k in range(5): ll.poly([(x + k * 4, s_(x) + 1), (x + k * 4 + r.randint(-5, 5), s_(x) - r.randint(6, 13)), (x + k * 4 + 3, s_(x) + 1)], lch(.66, .05, r.choice([96, 88])))
G.cut(dict(cliff=cliff, lower=lower, main=main), {"sand_ganji": ["cliff", "lower", "main"]})
G.things({}, 11)
G.write("路西头", "jishi_build.py")

# ================================================================= 集市
J = Region("集市")
X0, Y0 = J.D["offset"]
N = {k: (v[0] - X0, v[1] - Y0) for k, v in J.N.items()}
DECK = [[q[0] - X0, q[1] - Y0] for p in J.D["paths"] if p["kind"] == "walk" and p["block"][-2] == "s" for q in p["points"]]
BED = [[q[0] - X0, q[1] - Y0] for p in J.D["paths"] if p["kind"] == "walk" and p["block"][-2] == "x" and p["points"][0][1] < 1500 and p["points"][0][1] > 1100 for q in p["points"]]
CIS = [[q[0] - X0, q[1] - Y0] for p in J.D["paths"] if p["kind"] == "walk" and p["points"][0][1] > 1600 for q in p["points"]]
curve = lambda pts: (lambda pts: lambda x: float(np.interp(x, [q[0] for q in pts], [q[1] for q in pts])))(sorted(pts))
D, B, C = curve(DECK), curve(BED), curve(CIS)
west = [N[k] for k in ("桥头岔", "坡中台", "接缝1430_1117", "坡脚")]
east = [N[k] for k in ("东坡脚", "东坡中台", "东桥头岔")]
SURF = lambda x: D(x) if x <= west[0][0] or x >= east[-1][0] else at(west, x) if x <= west[-1][0] else at(east, x) if x >= east[0][0] else B(x)
cliff, upper, lower, main = (J.canvas() for _ in range(4))
J.soil(main, lambda x: SURF(x - X0) + Y0, seed=23)

# ---------------------------------------------------------------- 水窖、菜窖、两口井
W = lambda cols: [(x + X0, t + Y0, b + Y0) for x, t, b in cols]
ceil = lambda pts: lambda x: at(pts, x) + 3 * math.sin(x / 31) + 1.5 * math.sin(x / 9)
COLD = [(-6, lch(.33, .025, 185)), (16, lch(.38, .03, 188)), (44, lch(.42, .032, 185)), (80, lch(.46, .032, 180))]
DRY = [(-6, hexc("4b3a37")), (12, hexc("574441")), (34, hexc("624d49"))]
top = ceil([(2150, 1400), (2230, 1372), (2640, 1362), (3060, 1376), (3140, 1402)])
slope = lambda x: at([N["窖坡脚"], N["水窖坡顶"]], x)
J.dig(main, cliff, W([(x, max(B(x) + 7, slope(x) - 78), slope(x)) for x in range(3130, 3401)]), DRY)
J.dig(main, cliff, W([(x, top(x), C(x)) for x in range(2150, 3141)]), COLD)
for x in (2250, 2700): J.dig(main, cliff, W([(k, B(k), top(k) + 8) for k in range(x - 13, x + 14)]), COLD, None)
top5 = ceil([(5182, 800), (5210, 778), (5500, 778), (5530, 800)])
J.dig(main, cliff, W([(x, top5(x), 862) for x in range(5182, 5531)]), DRY)
J.dig(main, cliff, W([(k, D(k), top5(k) + 8) for k in range(5337, 5364)]), DRY, None)
c, u, l, m = (Local(p, X0, Y0) for p in (cliff, upper, lower, main))
J.steps(m, N["窖坡脚"], N["水窖坡顶"])
for x in range(2420, 2980): e = min(x - 2420, 2980 - x); m.box(x, C(x) + 2, x + 1, C(x) + min(24, 4 + e * .6), lch(.46, .05, 200)); m.box(x, C(x) + 2, x + 1, C(x) + 4, lch(.72, .05, 190))
plank(m, 3300, B(3300), 3388, B(3388), 6)                                       # 水窖的坡从木板底下往下走

# ---------------------------------------------------------------- 桥后面的干河、桥身
layer = Local(J.canvas(), X0, Y0); q = layer
r = R(3)
rough = lambda pts: [(x + (k % 2) * 7, y + r.randint(-3, 3)) for (x0, y0), (x1, y1) in zip(pts, pts[1:]) for k in range(max(1, int((x1 - x0) // 40))) for x, y in [(x0 + (x1 - x0) * k / max(1, int((x1 - x0) // 40)), y0 + (y1 - y0) * k / max(1, int((x1 - x0) // 40)))]] + [pts[-1]]
def slab(pts, col): q.poly([(pts[0][0], 1262)] + rough(pts) + [(pts[-1][0], 1262)], lch(*col))
slab([(960, 690), (4660, 690)], (.88, .04, 70))
slab([(960, 800), (1700, 860), (2300, 900), (3300, 900), (3900, 860), (4660, 790)], (.82, .05, 64))
slab([(960, 920), (1800, 1010), (2800, 1040), (3800, 1000), (4660, 900)], (.77, .055, 60))
q.poly([(2500, 1042), (2900, 1042), (3300, 1120), (2600, 1180), (3000, 1262), (2300, 1262), (2420, 1150)], lch(.84, .045, 72))
body = Local(J.canvas(), X0, Y0)
STONE = (.70, .05, 64)
for x in range(930, 4671): body.box(x, D(x), x + 1, 1262, lch(*STONE))
r = R(21)
for _ in range(1100):
    x, y = r.uniform(940, 4600), r.uniform(566, 1240); w = r.randint(14, 36)
    if y > max(D(x), D(x + w)) + 14: body.box(x, y, x + w, y + r.randint(6, 12), lch(STONE[0] + r.choice([-.05, -.03, .03, .05]), STONE[1], STONE[2]))
def arch(x0, x1, y, foot=1262):                                                # 半圆的桥洞，一圈浅的石头边
    rad = (x1 - x0) / 2; mid = (x0 + x1) / 2
    for grow, col in ((14, lch(.82, .045, 72)), (0, NONE)):
        for x in range(round(x0 - grow), round(x1 + grow)):
            h = math.sqrt(max(0, 1 - ((x + .5 - mid) / (rad + grow)) ** 2)) * (rad + grow)
            t = y + rad - h
            body.box(x, t, x + 1, min(foot, y + rad) if grow else foot, col)
for a in J.D["arches"]: arch(a["x0"] - X0, a["x1"] - X0, a["top"] - Y0)
for px, pw in J.D["piers"]:
    x = px - X0
    body.box(x - 44, 730, x - 38, 1250, lch(.79, .045, 70)); body.box(x + 36, 730, x + 44, 1250, lch(.59, .05, 54)); body.box(x - 50, 1196, x + 50, 1262, lch(.62, .05, 56)); body.box(x - 50, 1196, x + 50, 1200, lch(.80, .045, 70))
layer.im.alpha_composite(body.im)
layer.im.alpha_composite(cliff.im); cliff.im.paste(layer.im); cliff.d = cliff.d.__class__(cliff.im)
for x in range(930, 4671): m.box(x, D(x), x + 1, D(x) + 8, lch(.85, .045, 74) if x % 52 else lch(.70, .05, 64)); m.box(x, D(x) + 8, x + 1, D(x) + 10, lch(.58, .05, 54))
for a, b in zip(west, west[1:]): J.steps(m, a, b)
for a, b in zip(east, east[1:]): J.steps(m, a, b)
for x in (2250, 2700): plank(l, x - 26, B(x) - 22, x + 26); post(l, x - 24, B(x), B(x) - 22, 5); post(l, x + 19, B(x), B(x) - 22, 5)      # 井台

# ---------------------------------------------------------------- 桥洞里的木廊、台阶、吊着的台子
for x, y in ((1600, 930), (1720, 930), (1880, 930), (2200, 930), (2470, 860), (2700, 900), (2790, 900), (3000, 900), (3200, 942), (3330, 942), (3450, 942), (3650, 962), (3950, 962), (4090, 962), (4200, 966)): post(l, x, SURF(x), y + 7, 6)
for a, y in ((1384, 784), (1498, 784), (3138, 692), (3284, 692), (3408, 792), (3520, 792), (2908, 738), (3056, 738)): l.box(a, D(a) + 6, a + 1, y, lch(.42, .03, 50))
for x0, x1, y in ((2000, 2120, 1100), (2500, 2624, 1080), (2796, 2904, 1070), (3556, 3696, 1100)):
    for x in (x0 + 10, x1 - 18): post(l, x, B(x), y + 7, 7)
LOWISH = {"茶馆顶西~茶馆顶中", "茶馆顶中~茶馆顶东"}
for p in J.D["paths"]:
    a, b = sorted((q[0] - X0, q[1] - Y0) for q in (p["points"][0], p["points"][-1]))
    under = min(a[1], b[1]) > D(min(max(a[0], 0), J.w)) + 30
    name = p["a"] + "~" + p["b"]
    if p["kind"] == "stairs" and not {p["a"], p["b"]} & {"坡中台", "坡脚", "东坡中台", "东坡脚", "窖坡脚"}: (J.steps if p["a"] == "驴坡脚" or p["a"] == "驴坡顶" else flight)(l, a, b)
    elif p["kind"] == "stairs" and "驴坡脚" in name: J.steps(l, a, b)
    if p["kind"] == "platform" and under and a[1] < 1160 and name not in LOWISH: plank(l, a[0], a[1], b[0], b[1])
a, b = N["驴坡脚"], N["驴坡顶"]
for k in range(1, 6): x = a[0] + (b[0] - a[0]) * k / 6; post(l, x, B(x), at([a, b], x) + 6, 5)
plank(l, 3616, 820, 4000)                                                       # 茶馆的屋顶平台，比房子两头各多出一截
post(l, 3990, 962, 827, 6)

# ---------------------------------------------------------------- 街上：牌坊、架子、拉旗的绳子、鼓楼
def frame(a, b, foot=D, w=5, beam=4):                                          # 棚的木头架子：两根柱子、一条能踩的梁
    a, b = N[a], N[b]
    for x in (a[0] + 5, b[0] - 10): post(l, x, foot(x), at([a, b], x), w)
    for x in range(round(a[0]), round(b[0])): y = round(at([a, b], x)); l.box(x, y, x + 1, y + beam, WOOD); l.box(x, y, x + 1, y + 1, WOOD_L)
for n in ("牌坊梁", "台阶口横梁", "晾布架"): frame(n + "左", n + "右", w=6, beam=7)
frame("望台左", "望台右", lambda x: 462, 6, 7)
for n in ("车棚顶", "仓棚顶"): frame(n + "左", n + "右"); post(l, (N[n + "左"][0] + N[n + "右"][0]) / 2, D(N[n + "左"][0] + 150), N[n + "左"][1], 5)
for s in J.D["shops"]:
    if s["walk"] and s["walk"] not in ("晾布架", "牲口棚顶"): frame(s["walk"] + "左", s["walk"] + "右")
cloth(l, N["车棚顶左"][0], N["车棚顶右"][0], 592, 592, 5, 3); cloth(l, N["仓棚顶左"][0], N["仓棚顶右"][0], 596, 596, 6, 1)
l.poly([(780, 541), (840, 541), (836, 562), (784, 562)], lch(.80, .06, 80)); l.box(790, 549, 830, 551, lch(.56, .06, 40))      # 牌坊上的木牌
post(l, 3826, 346, 300, 3); l.poly([(3829, 300), (3858, 306), (3829, 314)], lch(.62, .14, 30))
a, b = N["鼓楼顶右"], N["客栈顶左"]
for k in range(1, 22):                                                         # 一面面小旗，绳子就在脚底下
    x = a[0] + (b[0] - a[0]) * k / 22; y = at([a, b], x); l.poly([(x, y), (x + 13, y + 8), (x + 3, y + 20)], lch(*CLOTH[k % 7]))
l.poly([a, b, (b[0], b[1] + 2), (a[0], a[1] + 2)], lch(.42, .03, 50))
base = max(D(2700), D(2900)) + 2
u.poly([(2700, base), (2712, 212), (2888, 212), (2900, base)], lch(.66, .07, 46)); u.poly([(2700, base), (2712, 212), (2746, 212), (2740, base)], lch(.75, .065, 56)); u.poly([(2860, base), (2858, 212), (2888, 212), (2900, base)], lch(.55, .07, 38))
r = R(5)
for _ in range(60): x, y = r.uniform(2722, 2850), r.uniform(226, base - 80); u.box(x, y, x + r.randint(8, 22), y + r.randint(4, 8), lch(.66 + r.choice([-.04, .04]), .07, 46))
u.poly([(2764, base), (2764, base - 60), (2800, base - 92), (2836, base - 60), (2836, base)], lch(.34, .04, 40))
for x in (2752, 2792, 2832):
    for y in (300, 390): u.box(x, y, x + 16, y + 26, lch(.34, .04, 40))
u.box(2688, 204, 2914, 213, lch(.60, .05, 60)); u.box(2688, 204, 2914, 207, lch(.80, .05, 70))
for x in (2704, 2764, 2830, 2890): post(u, x, 206, 136, 7)
u.poly([(2674, 138), (2800, 84), (2926, 138)], lch(.60, .13, 32)); u.poly([(2674, 138), (2800, 84), (2792, 138)], lch(.69, .12, 40))
disc(u, 2800, 171, 25, lch(.56, .13, 30)); disc(u, 2800, 171, 18, lch(.88, .04, 80))      # 鼓：敲鼓的站在右边，槌子落在这儿
plank(l, 2646, 396, 2742); plank(l, 2874, 362, 2962)
# 能踩的一堆堆东西
def baskets(x0, x1, top, foot, w, h):
    n = max(1, round((foot - top) / h)); k = max(1, round((x1 - x0) / w))
    for j in range(n):
        for i in range(k): a = x0 + (x1 - x0) * i / k; b = a + (x1 - x0) / k - 1; y1 = foot - (foot - top) * j / n; y0 = foot - (foot - top) * (j + 1) / n; l.poly([(a, y0), (b, y0), (b - 3, y1), (a + 3, y1)], lch(.62, .06, 66)); l.poly([(a, y0), (a + 7, y0), (a + 8, y1), (a + 3, y1)], lch(.73, .06, 74)); l.box(a, y0, b + 1, y0 + 3, lch(.52, .05, 56)); l.box(a + 2, (y0 + y1) / 2, b - 1, (y0 + y1) / 2 + 1, lch(.52, .05, 56))
baskets(2288, 2340, N["一摞菜筐左"][1], D(2314) + 1, 26, 20); baskets(3076, 3154, N["矮筐堆左"][1], D(3115) + 1, 26, 20); baskets(3246, 3286, N["伞架左"][1] + 4, D(3266) + 1, 20, 33)
plank(l, 3240, N["伞架左"][1], 3288, thick=5)
y = N["草垛左"][1]; l.poly([(5140, D(5150) + 1), (5148, y), (5230, y), (5242, D(5230) + 1)], lch(.80, .10, 84)); l.poly([(5148, y), (5230, y), (5231, y + 5), (5147, y + 5)], lch(.89, .08, 90))
r = R(8)
for _ in range(26): x, e = r.uniform(5152, 5222), r.uniform(y + 8, D(5190) - 4); l.box(x, e, x + r.randint(5, 12), e + 1, lch(.70, .10, 78))
plank(l, 5262, N["板车顶左"][1], 5330, thick=6)
for x in (5281, 5313): disc(l, x, D(x) - 13, 13, lch(.46, .05, 48), 4)
# 河床：牲口棚、草料包、破车
frame("牲口棚顶左", "牲口棚顶右", B, 7); plank(l, 1652, 1168, 1812); l.box(1656, 1175, 1808, 1182, lch(.80, .09, 84)); l.box(1652, 1212, 1812, 1215, WOOD_D)
l.poly([(1592, N["草料包左"][1]), (1644, N["草料包左"][1]), (1646, B(1644) + 1), (1590, B(1592) + 1)], lch(.80, .10, 84)); l.box(1592, 1206, 1644, 1210, lch(.89, .08, 90)); l.box(1616, 1206, 1619, B(1617), lch(.62, .08, 70))
plank(l, 3560, 1216, 3640)
for x in (3580, 3620): disc(l, x, B(x) - 15, 16, lch(.46, .05, 48), 5)
for x0, x1, y in ((2000, 2120, 1100), (2500, 2624, 1080), (2796, 2904, 1070), (3556, 3696, 1100)): plank(l, x0, y, x1)      # 桥墩边的台子
for p in J.D["paths"]:
    if p["kind"] == "ladder": a, b = sorted((q[1] - Y0) for q in (p["points"][0], p["points"][-1])); ladder(l, p["points"][0][0] - X0, a, b, (.62, .055, 60))
for n, col in (("窖水路口", "2c2529"),):                                      # 往暗渠去的洞
    x, y = N[n]; c.poly([(x - 18, y + 1), (x - 18, y - 38), (x - 8, y - 52), (x + 8, y - 52), (x + 18, y - 38), (x + 18, y + 1)], hexc("8c7468")); c.poly([(x - 14, y + 1), (x - 14, y - 36), (x - 6, y - 47), (x + 6, y - 47), (x + 14, y - 36), (x + 14, y + 1)], hexc(col))
r = R(6)
for x in (40, 150, 330, 700, 880, 4730, 4900, 5080, 5420, 5580):
    for k in range(5): l.poly([(x + k * 4, D(x) + 1), (x + k * 4 + r.randint(-5, 5), D(x) - r.randint(6, 13)), (x + k * 4 + 3, D(x) + 1)], lch(.66, .05, r.choice([96, 88])))

# ---------------------------------------------------------------- 十一间屋，每间不一样
ROOM = {q["id"]: q for q in J.D["rooms"]}
def house(i, wall, tile=None, win=(), door=(.56, .06, 56), open_front=False, up=None, wide=0, more=None):
    """win = [(离左墙, 顶离地)]；tile = 屋顶朝街这一溜瓦；街是斜的，墙脚跟着街走"""
    q = ROOM[i]; x, y, w, h = q["rect"]; x1, b = x + w, y + h; F = wall
    foot = (lambda k: round(D(k - X0) + Y0)) if q["block"][-2] == "s" else (lambda k: round(b))
    low = max(foot(k) for k in range(x, x1 + 1))
    hs, (body, ins, fw) = J.house_pics(i, round(y) - 40, 14, low - round(b))
    body.box(x, y, x1, low, sh(F, -.06)); ins.box(x + 4, y + 4, x1 - 4, low, lch(F[0] - .24, F[1], F[2] - 6)); fw.box(x, y, x1, low, sh(F, 0))
    r = R(sum(map(ord, i)))
    for _ in range(14): a, e = r.uniform(x + 6, x1 - 30), r.uniform(y + 10, b - 8); ins.box(a, e, a + r.randint(8, 20), e + r.randint(3, 6), lch(F[0] - .24 + r.choice([-.02, .02]), F[1], F[2] - 6))
    if up: fw.box(x, y, x1, q["floors"][1]["y"], sh(up, 0))
    for _ in range(26): a, e = r.uniform(x, x1 - 22), r.uniform(y + 8, b - 12); fw.box(a, e, a + r.randint(6, 20), e + r.randint(3, 8), sh(up if up and e < q["floors"][1]["y"] - 8 else F, r.choice([-.03, .03])))
    for f in q["floors"][1:]: ins.box(x + 4, f["y"], x1 - 4, f["y"] + 4, WOOD); fw.box(x, f["y"] - 2, x1, f["y"] + 2, WOOD_D)
    for k in q["ladders"]: ladder(ins, k["x"], k["top"], k["bottom"])
    for k in range(x - wide, x1 + wide):                                       # 屋顶：上沿就是脚踩的线
        if tile:
            for z in range(3): body.box(k, y + z * 6, k + 1, y + z * 6 + 6, sh(tile, (.07 if k % 9 < 2 else -.03 * ((k + z * 4) // 9 % 2)) - .02 * z)); fw.box(k, y + z * 6, k + 1, y + z * 6 + 6, sh(tile, (.07 if k % 9 < 2 else -.03 * ((k + z * 4) // 9 % 2)) - .02 * z))
        else: body.box(k, y, k + 1, y + 7, sh(F, .07)); fw.box(k, y, k + 1, y + 7, sh(F, .07))
        for p in (body, fw): p.box(k, y, k + 1, y + 2, sh(tile or F, .13))
    fw.box(x, low - 14, x1, low, sh(F, -.07))
    d = q["door"]
    if open_front: fw.box(x + 8, b - 56, x1 - 8, low, WOOD_D); fw.box(x + 11, b - 53, x1 - 11, low, NONE)
    else:
        fw.box(d["x"] - 2, b - d["h"] - 2, d["x"] + d["w"] + 2, low, WOOD_D); fw.box(d["x"], b - d["h"], d["x"] + d["w"], low, lch(*door))
        for k in (1, 2): fw.box(d["x"] + d["w"] * k / 3, b - d["h"], d["x"] + d["w"] * k / 3 + 1, low, lch(door[0] - .1, *door[1:]))
    for a, e in win: window(fw, x + a, b - e)
    if more: more(body, ins, fw, x, y, x1, b)
    for p in (body, ins, fw):                                                  # 墙脚跟着街的坡走
        for k in range(x, x1): p.box(k, foot(k), k + 1, low + 1, NONE)
    body.save(f"houses/{i}/屋身"); ins.save(f"houses/{i}/室内"); fw.save(f"houses/{i}/前墙")
def tang(b, i, f, x, y, x1, g): f.box(x + 60, g - 40, x + 146, g - 36, WOOD_L); f.box(x + 60, g - 36, x + 146, g - 6, lch(.80, .05, 24)); [pot(f, x + 66 + k * 19, g - 40, 13, 12 + k % 2 * 5, k) for k in range(4)]
def bu(b, i, f, x, y, x1, g): [f.poly([(x + 12 + k * 42, y + 24), (x + 36 + k * 42, y + 24), (x + 36 + k * 42, y + 70 + k * 8), (x + 12 + k * 42, y + 70 + k * 8)], lch(*CLOTH[(k * 3) % 7])) for k in range(3)]
def guan(b, i, f, x, y, x1, g): f.box(x + 48, g - 32, x1 - 8, g - 29, WOOD_L); [pot(f, x + 52 + k * 14, g - 32, 12, 12 + k % 3 * 3, k) for k in range(6)]
def zhan(b, i, f, x, y, x1, g): b.poly([(x + 128, y + 2), (x + 126, y - 22), (x + 138, y - 36), (x + 146, y - 30), (x + 138, y - 18), (x + 140, y + 2)], lch(.46, .03, 50))
def liang(b, i, f, x, y, x1, g): [p.box(x1 - 4, y + 9, x1 + 13, y + 13, WOOD_D) for p in (b, f)]; b.box(x1 + 9, y + 13, x1 + 10, y + 34, lch(.42, .03, 50))
def xin(b, i, f, x, y, x1, g): f.box(x + 10, g - 50, x + 66, g - 22, WOOD_D); f.box(x + 13, g - 47, x + 63, g - 25, lch(.36, .035, 40)); f.box(x + 8, g - 22, x + 68, g - 18, WOOD_L)
def yao(b, i, f, x, y, x1, g): [f.poly([(x + 84 + k * 15, y + 18), (x + 91 + k * 15, y + 18), (x + 87 + k * 15, y + 34 + k % 3 * 4)], lch(.56, .08, 120)) for k in range(7)]
def bie(b, i, f, x, y, x1, g):
    r = R(4)
    for k in range(9): a = x + 2 + k * 14; f.box(a, y + 18, a + 13, g - 3, lch(r.uniform(.44, .62), .06, r.choice([30, 48, 60, 200]))); f.box(a, y + 18, a + 1, g - 3, lch(.38, .04, 40))
    f.box(x + 78, g - 60, x + 110, g, WOOD_D); f.box(x + 80, g - 58, x + 108, g, lch(.50, .05, 200))
house("tang", (.80, .06, 20), None, (), (.60, .10, 30), wide=2, more=tang)
house("bu", WALL["hui"], None, ((14, 52), (56, 52)), (.56, .07, 190), wide=3, more=bu)
house("guan", WALL["tu"], (.66, .09, 66), ((56, 82), (98, 82)), (.54, .07, 50), wide=2, more=guan)
house("gu", WALL["mu"], None, ((10, 112), (46, 112)), (.50, .06, 36), wide=2)
house("zhan", (.58, .055, 56), (.56, .105, 38), ((14, 48), (100, 48), (14, 106), (56, 106), (100, 106)), (.58, .07, 60), wide=2, more=zhan)
house("cai", WALL["tu"], None, (), open_front=True, wide=2)
house("liang2", WALL["zhuan"], (.55, .03, 60), ((62, 48), (118, 48), (20, 106), (66, 106), (116, 106)), (.50, .05, 48), wide=2, more=liang)
house("xin", WALL["mu"], (.66, .09, 66), (), wide=2, more=xin)
house("yao", (.80, .03, 72), (.52, .09, 32), ((150, 48),), wide=2, more=yao)
house("cha", (.52, .05, 50), None, tuple((k, 118) for k in (14, 56, 150, 200, 250)) + ((30, 50), (190, 50), (250, 50)), up=(.58, .05, 56), wide=0)
house("bie", (.50, .05, 40), (.50, .03, 60), (), wide=2, more=bie)
J.cut(dict(cliff=cliff, upper=upper, lower=lower, main=main), {b: ["cliff", "upper", "lower", "main"] for b in J.rect})

# ---------------------------------------------------------------- 三十个摊子
def table(p, x0, x1, g, h=20): p.box(x0, g - h, x1, g - h + 4, WOOD_L); p.box(x0 + 3, g - h + 4, x1 - 3, g - h + 9, WOOD); [p.box(a, g - h + 4, a + 3, g, WOOD_D) for a in (x0 + 3, x1 - 6)]
def hang(p, xs, y, w, lens, cols):                                             # 从梁上挂下来的
    for k, x in enumerate(xs): p.box(x, y, x + w, y + lens[k % len(lens)], lch(*cols[k % len(cols)])); p.box(x, y, x + 2, y + lens[k % len(lens)], lch(min(.95, cols[k % len(cols)][0] + .1), *cols[k % len(cols)][1:]))
def lumps(p, x0, x1, g, cols, w=12, h=6):
    for k, x in enumerate(range(round(x0), round(x1) - w, w + 2)): p.poly([(x, g), (x + 2, g - h), (x + w - 2, g - h), (x + w, g)], lch(*cols[k % len(cols)]))
STRAW, LEAF, IRON, HIDE = (.80, .09, 84), (.62, .10, 130), (.48, .02, 220), (.50, .07, 46)
def goods(p, s, x0, x1, g, t):
    k, n, m = s["kind"], s["id"], (x0 + x1) / 2
    if n == "卖水的": [pot(p, x0 + 26 + i * 24, g, 20, 24 + i % 2 * 6, i) for i in range(3)]
    elif n == "桥头早饭": table(p, x0 + 12, x0 + 70, g); lumps(p, x0 + 14, x0 + 68, g - 20, [(.84, .07, 76)], 14, 5)
    elif n == "皮货": hang(p, range(x0 + 14, x1 - 20, 17), t + 16, 9, (26, 18, 34, 22), [HIDE, (.42, .06, 40), (.60, .07, 56)])
    elif n == "陶碗": table(p, x0 + 58, x1 - 12, g, 24); [p.poly([(x, g - 24 - j * 5 - 5), (x + 11, g - 24 - j * 5 - 5), (x + 8, g - 24 - j * 5), (x + 3, g - 24 - j * 5)], lch(.60 + .06 * (j % 2), .08, 44)) for x in range(x0 + 60, x1 - 24, 13) for j in range(1 + (x // 13) % 3)]
    elif n == "卖罐子的":
        for y in (g - 26, g - 48): p.box(x0 + 8, y, x0 + 60, y + 3, WOOD_L); [pot(p, x0 + 10 + i * 12, y, 11, 10 + i % 3 * 3, i + y) for i in range(4)]
    elif n == "地上一块布": p.box(x0, g - 2, x1, g, lch(.60, .07, 190)); [p.box(x0 + 10 + i * 12, g - 4, x0 + 16 + i * 12, g - 2, lch(*IRON)) for i in range(3)]
    elif n == "卖布的": hang(p, range(round(N["晾布架左"][0]) + X0 + 10, round(N["晾布架右"][0]) + X0 - 16, 20), t + 7, 16, (54, 62, 48, 58, 66), CLOTH[:5])
    elif n == "干果": table(p, x0, x1, g, 18); lumps(p, x0 + 2, x1 - 1, g - 18, [(.60, .11, 50), (.76, .11, 78), (.48, .09, 30)], 11, 8)
    elif n == "修锁的": table(p, x0, x1, g, 20); disc(p, x0 + 9, g - 7, 7, lch(.46, .05, 48), 3); hang(p, range(x0 + 4, x1 - 4, 8), g - 34, 4, (8, 11), [IRON]); p.box(x0, g - 36, x1, g - 34, WOOD_D); p.box(x0, g - 36, x0 + 2, g - 20, WOOD_D)
    elif n == "草席": [p.box(x0 + i * 12, g - 40 + i * 5, x0 + 10 + i * 12, g, lch(STRAW[0] - .04 * (i % 2), .09, 84)) for i in range(4)]
    elif n == "花布": hang(p, range(x0, x1 - 10, 14), t + 14, 11, (20, 26, 17), [CLOTH[4], CLOTH[1], CLOTH[2], CLOTH[0]])
    elif n in ("菜筐堆",): lumps(p, x0, x1, g - 38, [LEAF, (.70, .11, 120)], 14, 7)
    elif n == "卖伞的": [p.poly([(x0 + 2 + i * 13, g - 30), (x0 + 8 + i * 13, g - 52 - i % 2 * 6), (x0 + 14 + i * 13, g - 30)], lch(*CLOTH[(i * 2) % 7])) for i in range(3)]; p.box(x0, g - 30, x1, g - 27, WOOD_L)
    elif n == "灯笼": [disc(p, x0 + 8 + i * 17, t + 26 + i % 2 * 10, 6, lch(*[(.70, .14, 44), (.80, .11, 80), (.64, .14, 30)][i % 3])) or p.box(x0 + 8 + i * 17, t + 8, x0 + 9 + i * 17, t + 20 + i % 2 * 10, WOOD_D) for i in range(5)]
    elif n == "卖菜的": table(p, x0, x1, g, 18); lumps(p, x0 + 1, x1, g - 18, [LEAF, (.62, .13, 34), (.74, .11, 112)], 13, 9)
    elif n == "烤饼": lumps(p, x0 + 36, x1 + 34, g - 20, [(.80, .09, 74)], 13, 5); table(p, x0 + 34, x1 + 34, g)
    elif n == "旧帽子": [p.poly([(x, t + 24 + i % 2 * 9), (x + 3, t + 17 + i % 2 * 9), (x + 10, t + 17 + i % 2 * 9), (x + 13, t + 24 + i % 2 * 9)], lch(*[HIDE, STRAW, (.44, .04, 60), (.62, .06, 190)][i % 4])) for i, x in enumerate(range(x0 + 4, x1 - 12, 15))]
    elif n == "板车上的瓜": plank(p, x0 + 6, g - 20, x1 - 6, thick=5); disc(p, x0 + 20, g - 8, 8, lch(.46, .05, 48), 3); disc(p, x1 - 20, g - 8, 8, lch(.46, .05, 48), 3); [disc(p, x0 + 16 + i * 13, g - 26, 6, lch(.56, .09, 130 + i % 2 * 8)) for i in range(5)]
    elif n == "剃头": p.poly([(x0 + 60, g - 52), (x0 + 82, g - 52), (x0 + 80, g - 14), (x0 + 62, g - 16)], lch(.90, .02, 80))
    elif n == "挂铺糖水": table(p, x0 + 8, x1 - 6, g, 20); [pot(p, x0 + 12 + i * 12, g - 20, 9, 11, 3) for i in range(3)]
    elif n == "代写信的窗口": p.box(x0 - 54, g - 24, x0 - 28, g - 23, lch(.94, .01, 85))
    elif n == "木廊里的面": [p.poly([(x, g - 24), (x + 10, g - 24), (x + 7, g - 19), (x + 3, g - 19)], lch(.84, .04, 80)) for x in (x0 + 10, x0 + 28)]
    elif n == "草药担子": [p.poly([(x, g - 14), (x + 18, g - 14), (x + 14, g), (x + 4, g)], lch(.62, .06, 66)) or lumps(p, x, x + 19, g - 13, [LEAF], 8, 7) for x in (x0, x1 - 18)]
    elif n == "补鞋的": lumps(p, x0 + 4, x1, g, [HIDE, (.36, .04, 40)], 10, 6)
    elif n == "挂铺鸟笼":
        for i, x in enumerate((x0 + 4, x0 + 20, x0 + 36)): y = g - 46 + 12 + i % 2 * 6; [p.box(a, y, a + 1, y + 13, lch(.50, .05, 50)) for a in range(x, x + 11, 2)]; p.box(x - 1, y + 13, x + 11, y + 15, WOOD_D); p.box(x + 2, y - 2, x + 8, y, WOOD_D)
    elif n == "缝补": hang(p, range(x0 + 6, x1 - 12, 16), g - 38, 12, (18, 24, 14), [PALE, CLOTH[4], (.62, .05, 200)])
    elif n == "牛和羊":
        for a, f in ((154, 1), (194, -1), (234, 1)):
            x, y = x0 + a, B(x0 + a - X0) + Y0
            [p.box(x + e, y - 7, x + e + 2, y + 1, lch(.40, .03, 40)) for e in (-9, -4, 4, 9)]; p.poly([(x - 14, y - 10), (x - 12, y - 19), (x - 4, y - 22), (x + 7, y - 21), (x + 13, y - 15), (x + 12, y - 7), (x - 11, y - 6)], lch(.90, .02, 80)); a_ = x + 13 * f; p.poly([(a_ - 4, y - 19), (a_ + 4, y - 19), (a_ + 6 * f, y - 11), (a_, y - 9)], lch(.44, .03, 40))
    elif n == "旧货布一": p.box(x0, g - 2, x1, g, lch(.52, .05, 30)); r = R(2); [p.box(x, g - 2 - h, x + w, g - 2, lch(r.uniform(.40, .62), .03, r.choice([40, 200, 60]))) for x in range(x0 + 3, x1 - 12, 13) for w, h in [(r.randint(5, 11), r.randint(3, 9))]]
    elif n == "旧货布二": table(p, x0 + 4, x1 - 4, g, 16); [p.box(x, g - 16 - h, x + 4, g - 16, lch(r_, .06, a)) for x, h, r_, a in ((x0 + 8 + i * 5, 8 + i % 3 * 2, .5 + .06 * (i % 3), (30, 80, 200)[i % 3]) for i in range(9))]
    elif n == "船上拆的": hang(p, range(x0 + 8, x1 - 14, 19), g - 48, 12, (20, 30, 16), [IRON, (.70, .04, 200), (.42, .03, 50)])
LAYER_Y = {"剃头": 1136, "挂铺糖水": 952, "代写信的窗口": 968, "木廊里的面": 1098, "草药担子": 1068, "补鞋的": 1110, "挂铺鸟笼": 960, "缝补": 1135}
stalls, keepers = [], []
NAMED = {"卖水的", "卖罐子的", "卖布的", "卖菜的", "郎中", "写信的", "老瘪", "哞叔"}      # 这几个有自己的图，写在 world.json
for i, s in enumerate(J.D["shops"]):
    x0, x1 = s["x"], s["x"] + s["w"]
    line = (lambda x: B(x - X0) + Y0) if s["layer"] == "河床" else (lambda x: D(x - X0) + Y0) if s["layer"] == "桥面" else (lambda x: LAYER_Y[s["id"]])
    g = round(line((x0 + x1) / 2))
    a, b = (J.N[s["walk"] + "左"], J.N[s["walk"] + "右"]) if s["walk"] else ((x0, g - s["h"]), (x1, g - s["h"]))
    pad, top_ = 48, round(min(a[1], b[1])) - 4 if s["walk"] or s["h"] else g - 60
    blk = next(k for k, (x, y, w, h) in J.rect.items() if x <= x0 < x + w and y <= g - 10 < y + h)
    left, right = round(min(a[0], x0)) - pad, round(max(b[0], x1)) + (110 if s["id"] == "牛和羊" else pad)
    for shut in (False, True):
        p = Pic(left, top_, right - left, g + 8 - top_)
        if not s["walk"] and s["h"]:                                           # 没有能走的顶的：自己带两根杆子
            for x in (a[0] + 3, b[0] - 6): post(p, x, line(x), a[1], 3)
            p.box(a[0], a[1], b[0], a[1] + 2, WOOD)
        roofed = (s["walk"] or s["h"]) and s["id"] not in ("卖布的", "牛和羊")
        if shut and roofed: p.box(a[0] + 6, a[1] + 4, b[0] - 6, a[1] + 9, lch(*CLOTH[(i * 3 + 1) % 7])); p.box(a[0] + 6, a[1] + 4, b[0] - 6, a[1] + 6, lch(min(.95, CLOTH[(i * 3 + 1) % 7][0] + .1), *CLOTH[(i * 3 + 1) % 7][1:])); [p.box(x, a[1] + 2, x + 2, a[1] + 11, WOOD_D) for x in range(round(a[0]) + 14, round(b[0]) - 10, 26)]
        if not shut:
            goods(p, s, x0, x1, g, a[1])
            if roofed: cloth(p, a[0], b[0], a[1], b[1], i * 3 + 1, i)
        box = p.im.getbbox()
        if box is None: continue
        name = "摊_" + s["id"] + ("_收" if shut else "")
        when = [k for k in PARTS if (k in s["open"]) != shut]
        if not when: continue
        J.into(blk); keep = p.im; p.im = keep.crop(box); p.save("props/" + name)
        e = dict(id=name, at=[left + box[0], top_ + box[1]], zone="street", mimic=False, when=when, b_id=blk)
        fade = next((q["id"] for q in J.D["rooms"] if q["rect"][0] - 4 < (x0 + x1) / 2 < q["rect"][0] + q["rect"][2] + 4 and q["rect"][1] < g - 20 < q["rect"][1] + q["rect"][3]), None)
        if fade: e["fades"] = fade
        stalls.append(e)
    if s["who"] not in NAMED: keepers.append(dict(shop=s["id"], x=round((x0 + x1) / 2 + (14 if s["id"] in ("剃头", "干果", "卖伞的") else -28 if s["id"] == "挂铺糖水" else -8)) - X0, y=g - Y0, when=s["open"], facing=1 if i % 2 else -1, **({"house": blk + "/" + fade} if fade else {})))
J.things(dict(lane="under", bed="under", cis="under", cel="under", roof="roof"), 60)
J.props = stalls + J.props                                                     # 摊子在前：画的时候垫在小物件后面
J.write("西口", "jishi_build.py")

# ---------------------------------------------------------------- 路人：哪一段多密。坐标从 sand_ji_s1 的左上角算，赶集路在它左边，是负的
def path(*names): return [[round(q[0] - X0, 1), round(q[1] - Y0, 1)] for n in names for q in J.lines[n]]
WALKS = dict(剃头桥洞=[path("剃头摊西~接缝1430_968", "接缝1430_968~剃头摊东")], 木廊西=[path("木廊一西~木廊一中", "木廊一中~折中")], 药铺前=[path("木廊二西~墩梯二上", "墩梯二上~晒药梯顶", "晒药梯顶~下货梯脚", "下货梯脚~木廊二东")],
             挂铺=[path("木廊三西~挂铺三梯脚", "挂铺三梯脚~驴坡顶"), path("挂铺二左~挂铺二上", "挂铺二上~挂铺二右")], 茶馆=[path("木廊四西~墩梯四上", "墩梯四上~茶馆台阶脚"), path("茶馆顶西~茶馆顶中", "茶馆顶中~茶馆顶东")], 缝补桥洞=[path("茶馆台阶脚~缝补摊", "缝补摊~东坡中台")])
flow = [dict(id=f["id"], line=[[round(q[0] - X0, 1), round(q[1] - Y0, 1)] for q in G.joined("路西头~沟西沿", "沟西沿~沟底", "沟底~沟东沿", "沟东沿~路东头")], a=f["from_"] - X0 + 20, b=f["to"] - X0 - 20, crowd=f["crowd"], way=f["way"], clear=[[-668, -536]]) for f in G.D["flow"]]                 # clear：沟底堆着筐和破缸，站在后头只剩半个身子，这一段不站人
T0 = 5240                                                                          # sand_ji_s1 的左上角在镇坐标哪儿：下面和织毯架写的是镇坐标，别减 X0（那是集市坐标）
gate = flow[0]                                                                     # 赶集路的活板立着（tether.gd）的时候：人在牛的西边排队，头一个站在桥头，一共不过六个；落了板从桥面过去，头几个回头看残骸
gate["gate"] = dict(first=4800 - T0, a=4130 - T0, b=4430 - T0, ahead=4560 - T0, crowd=dict(morning=3, noon=2, afternoon=3, evening=2), way="往右", line=[q for q in gate["line"] if not 4520 - T0 < q[0] < 4840 - T0], look=4884 - T0)
for f in J.D["flow"]:
    if not any(f["crowd"].values()): continue
    ls = [DECK] if f["layer"] == "桥面" else [BED] if f["layer"] == "河床" else WALKS[f["id"]]
    for ln in ls:
        ln = sorted([round(x, 1), round(y, 1)] for x, y in ln)
        a, b = max(f["from_"] - X0, ln[0][0]) + 6, min(f["to"] - X0, ln[-1][0]) - 6
        flow.append(dict(id=f["id"], line=[q for q in ln if a - 700 < q[0] < b + 700], a=a, b=b, crowd=f["crowd"], way=f["way"]))
houses = [dict(id=q["block"] + "/" + q["id"], x0=q["rect"][0] - X0, x1=q["rect"][0] + q["rect"][2] - X0, y=q["floors"][0]["y"] - Y0) for q in J.D["rooms"]]
next(f for f in flow if f["id"] == "西岸排队")["ahead"] = 694      # 大秤立着的时候，排到他过秤了：站在西腿外头、秤盘左边（给sand-build_大秤边上谁站哪.md）
# 不站人的几段（sand-things 量的，从 sand_ji_s1 左上角算）：能变的东西跟前、水铺门口那排罐子（scripts/jar_line.gd）、糖缸到顶姐放罐子那一截、查人桌、织毯架。一个 id 有几段的，每段都要
CLEAR = {
    "赶集路": [[-830, -772], [-668, -522], [-376, -324], [-320, -260], [-138, -82], [-80, 11]],
    "西岸排队": [[4, 31], [51, 109], [165, 215], [460, 712], [1175, 1237], [1304, 1376]],
    "桥头": [[1082, 1172], [1175, 1237], [1304, 1376], [1511, 1680]],
    "西半条街": [[1175, 1237], [1304, 1376], [1488, 1680], [1800, 1934]],
    "鼓楼西": [[2959, 3021], [3073, 3156]],
    "鼓楼底下": [[2959, 3021], [3073, 3156], [3193, 3240], [3280, 3341], [3376, 3448]],
    "东半条街": [[2959, 3021], [3073, 3156], [3193, 3240], [3280, 3341], [3376, 3448], [3805, 3905], [3947, 4002], [4079, 4141]],
    "桥尾": [[3805, 3905], [3947, 4002], [4079, 4141]],
    "东岸": [[4079, 4141]],
    "木廊西": [[2130, 2288]],
}
assert CLEAR.keys() <= {f["id"] for f in flow}
for f in flow:
    if f["id"] in CLEAR: f["clear"] = CLEAR[f["id"]]
next(f for f in flow if f["id"] == "茶馆" and f["line"][0][1] == 820)["empty"] = dict(noon=[3847])      # 晌午茶馆那屏 15 个人，去掉一个站着没事的，就没有两个像的同屏
loom = json.loads((ROOT / "../art/sand_town/桥洞/织毯架/织毯架.json").read_text())      # 木廊上的织毯架（jing_make.py 贴图）：它前头不站人，坐着织的那个排在最前头，别的守摊的才会避开他的长相
assert CLEAR["木廊西"][0][0] <= loom["不站人"][0] - T0 and CLEAR["木廊西"][0][1] >= 7528 - T0      # 右头放宽到 7528：再近就和架子的腿叠上
LOOK = {"板车上的瓜": 18, "花布": 17, "缝补": 16}      # 这三个定死长相，不然和路过的同脸进一屏。摊子、人流动了以后跑 tools/crowd_spots.py 看还有没有同脸的
assert LOOK.keys() <= {k["shop"] for k in keepers}
for k in keepers:
    if k["shop"] in LOOK: k["look"] = LOOK[k["shop"]]
SHIFT = {"陶碗": 24, "花布": 32, "菜筐堆": -32, "卖伞的": 4, "烤饼": 24, "旧帽子": 16}      # 守摊的挪几格，别挡着自己摊前能变的东西
assert SHIFT.keys() <= {k["shop"] for k in keepers}
for k in keepers: k["x"] += SHIFT.get(k["shop"], 0)
keepers.insert(0, dict(shop="织毯架", x=loom["织的人"]["脚"][0] - T0, y=loom["织的人"]["脚"][1] + 292, when=["morning", "noon", "afternoon", "evening"], facing=loom["织的人"]["朝"], look=int(loom["织的人"]["谁"][-2:])))
(ROOT / "data/maps/sand_ji.json").write_text(json.dumps(dict(_comment="tools/jishi_build.py 生成，别手改。写法看 scripts/crowd.gd 开头", block="sand_ji_s1", flow=flow, keepers=keepers, houses=houses), ensure_ascii=False, indent=1))
print(f"摊子 {len(stalls)} 张图，守摊的路人 {len(keepers)} 个，人流 {len(flow)} 段")

# ---------------------------------------------------------------- 有名字的人：集市 11 个、暗渠 4 个，写进 data/world.json 的 residents
# (谁, 哪几段) → (平时放哪个动作, 招牌动作, 招牌放几遍, 平时放几遍, 坐不坐凳子)。数据里写了、图还没画的动作先用差不多的；写 None 的那一段人先不出来（没有躺着的图）
ACT = {"sand_healer": {"morning": ("idle", None), "noon": ("lie", None), "afternoon": ("idle", "pulse"), "evening": ("idle", None)},
       "sand_scribe": {"*": ("idle", "ponder", 1, 2, 1)}, "sand_candy": {"morning": ("idle", None), "evening": ("idle", None), "*": ("idle", "shout", 2, 1)},
       "sand_teller": {"morning": None, "evening": ("idle", None), "*": ("idle", "suspense", 1, 2)}, "sand_drummer": {"noon": ("lie", None), "afternoon": ("idle", None), "*": ("idle", "drum", 1, 5)},
       "sand_cowman": {"morning": ("idle", "badmouth"), "noon": ("idle", "badmouth"), "*": ("idle", None)}, "sand_junkman": {"morning": None, "*": ("idle", "stash", 1, 3)},
       "sand_pickpocket": {"noon": ("lie", None), "afternoon": ("idle", "snatch", 1, 4), "*": ("idle", None)}, "sand_potseller": {"*": ("idle", "startle", 1, 5, 1)},
       "sand_clothseller": {"*": ("idle", "shake", 1, 3, 1)}, "sand_greens": {"*": ("idle", "spray", 1, 3, 1)},
       "sand_dredger": {"morning": ("idle", "dredge", 3, 1), "afternoon": ("idle", "dredge", 3, 1), "*": ("sit", None, 1, 1, 1)}, "sand_roper": {"noon": ("sit", None, 1, 1, 1), "evening": ("idle", None), "*": ("idle", "tug", 3, 1)},
       "sand_canalkid": {"noon": ("sit", None, 1, 1, 1), "evening": ("wait", None, 1, 1, 1), "*": ("idle", "brave", 1, 3)}, "sand_jarkeeper": {"*": ("idle", "pour", 1, 2)}}
folk = []
for reg in (J, Region("暗渠")):
    for p in reg.D["people"]:
        for d in p["day"]:
            for part in d["when"]:
                how = ACT[p["who"]].get(part, ACT[p["who"]].get("*"))
                if how is None: continue
                base, act, times, idle, seat = (list(how) + [1, 2, 0][len(how) - 2:])[:5]
                x, y, w, h = reg.rect[d["block"]]
                e = {"area": d["block"], "name": p["name"], "who": p["who"], "at": round(d["at"] - x, 1), "y": round(d["y"] - y, 1), "facing": d["facing"]}
                if base != "idle": e["base"] = base
                if act: e.update(act=act, times=times, idle=idle)
                if seat: e["seat"] = 1
                if d.get("house"): e["house"] = d["house"]
                else:
                    f = next((q["id"] for q in reg.D["rooms"] if q["block"] == d["block"] and q["rect"][0] - 12 < d["at"] < q["rect"][0] + q["rect"][2] + 12 and abs(q["floors"][0]["y"] - d["y"]) < 12), None)
                    if f: e["fades"] = f
                same = next((o for o in folk if {k: v for k, v in o.items() if k != "when"} == e), None)
                if same: same["when"].append(part)
                else: folk.append(dict(e, when=[part]))
bx, by = J.rect["sand_ji_x2"][:2]
for x, f, when in ((8960, 1, ["morning", "noon"]), (9060, -1, ["morning", "noon"]), (9120, -1, ["afternoon", "evening"])):      # 牛：早上晌午两头，下午起只剩舍不得卖的那头
    folk.append({"area": "sand_ji_x2", "name": "牛", "who": "sand_niu", "at": x - bx, "y": round(B(x - X0) + Y0 - by, 1), "facing": f, "act": "swish", "times": 2, "idle": 2, "when": when})
folk.append({"area": "sand_ji_s1", "name": "阿瓢", "who": "sand_apiao", "at": 614, "y": 692, "facing": -1, "when": ["morning", "noon", "afternoon", "evening"]})      # 卖水的，动作归 scripts/jar_line.gd 管
folk.append({"area": "sand_ji_x2", "name": "没人要的鹅", "who": "sand_goose", "at": 9372 - bx, "y": round(B(2172) + Y0 - by, 1), "from": 9340 - bx, "to": 9440 - bx, "facing": 1, "act": "honk", "times": 1, "idle": 2, "when": ["morning", "evening"]})
# 晌午、下午鹅跑去菜摊边上（卖菜的被偷了冲它喊），它那块地方换一头牛。顶罐子的给罐子摊送罐子，走走停停归 scripts/pickings.gd 管
folk.append({"area": "sand_ji_x2", "name": "牛", "who": "sand_niu", "at": 9386 - bx, "y": round(B(2186) + Y0 - by, 1), "facing": -1, "act": "swish", "times": 2, "idle": 3, "when": ["noon", "afternoon"]})
folk.append({"area": "sand_ji_s4", "name": "没人要的鹅", "who": "sand_goose", "at": 62, "y": 589.0, "from": 40, "to": 84, "facing": 1, "act": "honk", "times": 1, "idle": 2, "when": ["noon", "afternoon"]})
folk.append({"area": "sand_ji_s2", "name": "顶罐子的", "who": "sand_crowd_08", "at": 148, "y": 606.0, "from": 148, "to": 166, "facing": 1, "when": ["morning", "noon", "afternoon"]})
# 水窖后门打通了（ji_cellar_open），渠边有两个人改走那头打水：if = 有这个旗子才在，unless = 有了就不在这儿（scripts/people.gd）。换时间才换地方，不会当着她的面冒出来
bank = [l["points"] for l in json.loads((ROOT / "art/areas/sand_qu_x1/walk.json").read_text())["paths"] if l["a"] == "窖水路口"][0]
def foot(x): (x0, y0), (x1, y1) = bank; return round(y0 + (y1 - y0) * (x - x0) / (x1 - x0), 1)
for who, name, part, x in (("sand_canalkid", "小渠", "morning", 1070), ("sand_roper", "绳姨", "evening", 1130)):
    for q in [q for q in folk if q["who"] == who and part in q["when"]]:
        if len(q["when"]) > 1: folk.append(dict(q, when=[k for k in q["when"] if k != part])); q["when"] = [part]
        q["unless"] = "ji_cellar_open"
    folk.append({"area": "sand_qu_x1", "name": name, "who": who, "at": x, "y": foot(x), "facing": -1, "when": [part], "if": "ji_cellar_open"})
f = ROOT / "data/world.json"
s = f.read_text(); i = s.index('"residents": [', s.index('"map": "res://planets/data/maps/sand.json"')) + len('"residents": ['); j = i
depth = 1
while depth: depth += {"[": 1, "]": -1}.get(s[j], 0); j += 1
rows = json.loads("[" + s[i:j])
# 集市、暗渠的人在 world.json 里都手改过了（第几天在哪、给别人让位、挪开几步）：已经有的一条都不动，只添还没有的人
folk = [q for q in folk if q["who"] not in {r.get("who") for r in rows}]
if folk:
    s = s[:i] + "\n" + ",\n".join("    " + json.dumps(q, ensure_ascii=False) for q in rows + folk) + "\n   ]" + s[j:]
    json.loads(s); f.write_text(s)
print(f"world.json：添了 {len(folk)} 条居民")
