#!/usr/bin/env python3
"""暗渠：读 ../docs/砂岩星球/暗渠.json（只读），出 sand_qu_* 八块的 walk.json 和色块图，再出 data/maps/sand_qu.json（井口的光、水、木盆、灯，给 scripts/under.gd）。
布局改了就重跑：python3 tools/anqu_build.py，再 --import。walk.json 不要手改。底下「暗」是游戏里盖的一层，图按正常亮度画就行。"""
from daqu import *

Q = Region("暗渠")
D, N, L = Q.D, Q.N, Q.lines
SURF = Q.joined("上西口~短井口", "短井口~接缝1200_405", "接缝1200_405~大缸门口", "大缸门口~缸边梯脚", "缸边梯脚~深井口", "深井口~接缝2400_412", "接缝2400_412~歇脚屋门口", "歇脚屋门口~歇脚井口",
                "歇脚井口~接缝3600_423", "接缝3600_423~塌井西沿", "塌井西沿~塌井底", "塌井底~塌井东沿", "塌井东沿~上东口")
g = lambda x: float(np.interp(x, [p[0] for p in SURF], [p[1] for p in SURF]))
LOW = [N[k] for k in ("下西口", "渠尾", "短井脚", "旧渠坡脚", "窖水路坡顶", "淘家门口", "深井脚", "水坎西", "水坎东", "歇脚井脚", "岔渠", "水塘西", "水塘东", "塌井坡脚", "渠头", "下东口")]
WELLS = [l["x"] for l in D["lights"] if l["w_top"] < 60]
TEAL = [(-6, lch(.33, .025, 175)), (14, lch(.38, .03, 178)), (34, lch(.42, .032, 175)), (62, lch(.46, .032, 170))]      # 水边的后壁，越往下越亮一点
DRY = [(-6, hexc("463337")), (12, hexc("503e41")), (30, hexc("5b4746")), (52, hexc("66514b"))]
cliff, lower, main = Q.canvas(), Q.canvas(), Q.canvas()
Q.soil(main, g)

# ---------------------------------------------------------------- 挖洞
ext = lambda pts, a, b: [[pts[0][0] - a, pts[0][1]]] + pts + [[pts[-1][0] + b, pts[-1][1]]]
slope = lambda a, b, high: [(x, max(t, g(x)), y) for x, t, y in Q.tunnel(sorted([N[a], N[b]]), high)]
old = Q.joined("旧渠西头~旧渠井", "旧渠井~接缝2400_634", "接缝2400_634~旧渠东头")
Q.dig(main, cliff, slope("旧渠坡脚", "旧渠西头", 74), DRY)
Q.dig(main, cliff, Q.tunnel(ext(old, 0, 16), 72), DRY)
Q.dig(main, cliff, slope("塌井底", "塌井坡脚", 104), [(-6, lch(.56, .05, 48)), (20, lch(.60, .05, 52)), (50, lch(.64, .05, 56))])
Q.dig(main, cliff, slope("窖水路坡脚", "窖水路坡顶", 74), DRY)
Q.dig(main, cliff, Q.tunnel([[990, N["窖水路口"][1]]] + [N[k] for k in ("窖水路口", "窖水路中", "窖水路坡脚")], 74), DRY)
Q.dig(main, cliff, Q.tunnel([N[k] for k in ("水塘西", "水塘边左", "水塘中", "水塘边右", "水塘东")], 110), TEAL)
Q.dig(main, cliff, Q.tunnel(ext([N["岔渠底左"], N["岔渠底"], N["岔渠口"]], 14, 20), 70), TEAL)
Q.dig(main, cliff, [(x, N["岔渠"][1] + 4, N["岔渠底"][1] - 60) for x in range(3088, 3113)], TEAL, None)
Q.dig(main, cliff, Q.tunnel([[Q.x0 - 100, LOW[0][1]]] + LOW + [[Q.x0 + Q.w + 100, LOW[-1][1]]], 96), TEAL)
Q.dig(main, cliff, [(x, N["灯洞"][1] - 58 + max(0, abs(x - 924) - 46) ** 1.5 * .5, N["灯洞"][1]) for x in range(860, 992)], DRY)
roof_low = lambda x: at(LOW, x) - 96
for x in WELLS: Q.dig(main, cliff, [(k, g(k), roof_low(k) + 8) for k in range(x - 13, x + 14)], [(-6, lch(.42, .03, 170)), (80, lch(.38, .03, 175)), (200, lch(.35, .03, 178))], None)
for a, b in (("旧渠西头", "旧渠坡脚"), ("塌井底", "塌井坡脚"), ("窖水路坡顶", "窖水路坡脚"), ("水塘西", "水塘边左"), ("水塘边右", "水塘东"), ("塌井西沿", "塌井底"), ("塌井底", "塌井东沿")):
    pts = L.get(f"{a}~{b}") or [N[a], N[b]]
    for p, q in zip(pts, pts[1:]): Q.steps(main, p, q)
# 塌井上面那一片是敞的天，不是土：沿口以上本来就空着。水面底下的渠帮、塘底
for x in range(Q.x0 - 100, Q.x0 + Q.w + 100):
    y = float(np.interp(x, [p[0] for p in D["water"]["main"]], [p[1] for p in D["water"]["main"]]))
    main.box(x, y, x + 1, y + 18, lch(.44, .05, 195)); main.box(x, y + 18, x + 1, y + 21, hexc("503e41"))
P = D["water"]["pond"]
for x in range(P[0][0], P[-1][0]):
    y = at(P, x); e = min(x - P[0][0], P[-1][0] - x)
    main.box(x, y, x + 1, y + min(34, 6 + e * .5), lch(.38, .05, 200))

# ---------------------------------------------------------------- 井口：一圈淘上来的泥，口上搭几根木条
for x in WELLS:
    for k in range(-46, 47):
        if abs(k) < 13: continue
        t = 11 * (1 - (abs(k) - 13) / 34) ** .8
        lower.box(x + k, g(x + k) - t, x + k + 1, g(x + k) + 2, hexc("b98a72" if k < 0 else "a27561")); lower.box(x + k, g(x + k) - t, x + k + 1, g(x + k) - t + 2, hexc("cda289"))
    for k in range(-14, 14, 7): main.box(x + k, g(x), x + k + 5, g(x) + 4, WOOD_L); main.box(x + k, g(x) + 2, x + k + 5, g(x) + 4, WOOD_D)
for a, b in (("短井口", "短井脚"), ("深井口", "深井脚"), ("歇脚井口", "歇脚井脚"), ("岔渠", "岔渠底")): ladder(cliff, N[a][0], N[a][1], N[b][1], (.62, .05, 66))
for k in (2268, 2328): lower.box(k, g(k) - 46, k + 5, g(k), WOOD_D)                 # 摇绳的辘轳架
lower.box(2262, g(2300) - 48, 2339, g(2300) - 43, WOOD); lower.box(2262, g(2300) - 48, 2339, g(2300) - 46, WOOD_L); lower.box(2290, g(2300) - 43, 2311, g(2300) - 36, WOOD_L)
Q.deck(lower, L["塌井西沿~塌井东沿"], 5); lower.box(3896, 424, 3902, 432, WOOD_D)
for x in range(1580, 2790, 70): main.box(x, at(old, x) + 1, x + 9, at(old, x) + 3, hexc("33484a"))      # 旧渠地板的裂缝
r = R(3)
for x in (70, 250, 480, 610, 1080, 1230, 1770, 1900, 2090, 2210, 2730, 2950, 3130, 3440, 3560, 4230, 4390, 4640, 4730):      # 干草丛
    for k in range(5): lower.poly([(x + k * 4, g(x) + 1), (x + k * 4 + r.randint(-5, 5), g(x) - r.randint(6, 13)), (x + k * 4 + 3, g(x) + 1)], lch(.66, .05, r.choice([96, 88])))
for x in range(140, 4780, 97):                                                 # 水边的青苔、洞顶垂的根
    y = roof_low(x) + 4 * math.sin(x / 37) + 2 * math.sin(x / 11)
    if any(abs(x - w) < 24 for w in WELLS) or 3290 < x < 4330: continue
    for k in range(r.randint(2, 5)): cliff.box(x + k * 5, y - 2, x + k * 5 + 2, y + r.randint(6, 22), lch(.44, .05, r.choice([150, 165])))

# ---------------------------------------------------------------- 大缸外面的架子、晾泥架
for (a, b), posts in ((("缸腰板左", "缸腰板右"), (1604, 1692)), (("缸沿左", "缸沿右"), (1622,))):
    y = N[a][1]
    for x in posts: lower.box(x, y, x + 5, g(x) + 2, WOOD_D)
    Q.deck(lower, [N[a], N[b]])
ladder(lower, 1660, 300, 424, (.60, .05, 60)); ladder(lower, 1614, 128, 300, (.60, .05, 60))
for x in (2574, 2640): lower.box(x, 386, x + 5, g(x) + 2, WOOD_D)
Q.deck(lower, [N["晾泥架左"], N["晾泥架右"]], 5)
for x in (2582, 2606, 2628): lower.box(x, 378, x + 15, 386, lch(.55, .055, 40)); lower.box(x, 378, x + 15, 380, lch(.66, .05, 52))

# ---------------------------------------------------------------- 口子
def heap(p, x0, x1, base, top, cs=("c2a68c", "a88673", "8c685d"), seed=1):       # 塌下来的土堆，坡脚朝着能走的那边
    r, n = R(seed), x1 - x0
    for x in range(x0, x1):
        k = (x - x0) / n
        t = base(x) - top * min(1, k * 1.9) ** .75 + 3 * math.sin(x / 7) + 2 * math.sin(x / 17)
        for o, c in zip((0, 6, top * .4), cs): p.box(x, min(base(x), t + o), x + 1, base(x) + 2, hexc(c))
    for _ in range(max(4, n // 11)):
        k = r.uniform(.1, .95); w = r.randint(14, 26); x = x0 + n * k - w / 2; h = w * r.uniform(.6, .85); y = base(x0 + n * k) - r.uniform(0, 1) * max(0, top * min(1, k * 1.9) - h) - h + 2
        p.poly([(x, y + h), (x + 3, y + h * .3), (x + w * .35, y), (x + w * .8, y + 3), (x + w, y + h * .5), (x + w, y + h)], hexc("8c7468")); p.poly([(x + 3, y + h * .3), (x + w * .35, y), (x + w * .8, y + 3), (x + w * .5, y + h * .35)], hexc("b09a86"))


heap(lower, 4748, 4900, g, 118, seed=2)                                        # 去凉沟的路：崖上滑下来的土
heap(lower, 4752, 4900, lambda x: at(LOW, min(x, 4776)), 100, ("5f5a52", "524c48", "463f3f"), 3)      # 水从石头缝里出来，人过不去
heap(lower, 3238, 3282, lambda x: N["岔渠口"][1], 72, ("5f5a52", "524c48", "463f3f"), 4)
for (n, w) in (("上西口", 34), ("下西口", 30), ("窖水路口", 28)):               # 往里走的口：一条往远处去的路 / 一个洞
    x, y = N[n]
    if n == "上西口": lower.poly([(x - 22, y + 1), (x - 5, y - 12), (x + 5, y - 12), (x + 26, y + 1)], hexc("d9b9a0")); lower.poly([(x - 8, y - 9), (x - 3, y - 12), (x + 3, y - 12), (x + 9, y - 9)], hexc("e2c9b2"))
    else:
        cliff.poly([(x - w / 2 - 4, y + 1), (x - w / 2 - 4, y - 38), (x - 8, y - 52), (x + 8, y - 52), (x + w / 2 + 4, y - 38), (x + w / 2 + 4, y + 1)], hexc("8c7468"))
        cliff.poly([(x - w / 2, y + 1), (x - w / 2, y - 36), (x - 6, y - 47), (x + 6, y - 47), (x + w / 2, y - 36), (x + w / 2, y + 1)], hexc("d2b7a0" if n == "下西口" else "2c2529"))
Q.cut(dict(cliff=cliff, lower=lower, main=main), {b: ["cliff", "lower", "main"] for b in Q.rect})

# ---------------------------------------------------------------- 三间屋
ROOM = {r["id"]: r for r in D["rooms"]}
# 大缸：肚子最宽 300，口在 128，豁口当门
hs, (body, ins, fw) = Q.house_pics("gang", 130, 36)
half = lambda y: float(np.interp(y, [130, 146, 176, 240, 300, 360, 424], [92, 104, 128, 150, 146, 122, 96]))
for y in range(130, 424):
    k = half(y); c = 1448
    for a, b, col in ((-1, -.62, lch(.74, .08, 58)), (-.62, .34, lch(.62, .085, 42)), (.34, .72, lch(.56, .085, 38)), (.72, 1, lch(.48, .075, 32))): body.box(c + k * a, y, c + k * b, y + 1, col)
    if y > 196: ins.box(c - k + 12, y, c + k - 12, y + 1, lch(.34 + .10 * max(0, 1 - (y - 196) / 170), .05, 44)); fw.box(c - k, y, c + k, y + 1, lch(.62, .085, 42)); fw.box(c - k, y, c - k * .62, y + 1, lch(.74, .08, 58)); fw.box(c + k * .34, y, c + k * .72, y + 1, lch(.56, .085, 38)); fw.box(c + k * .72, y, c + k, y + 1, lch(.48, .075, 32))
body.box(1350, 130, 1546, 140, lch(.70, .075, 50)); body.box(1350, 130, 1546, 133, lch(.80, .06, 60))
for q in (body, fw):
    for a, b in (((1530, 146), (1548, 190)), ((1548, 190), (1538, 226)), ((1538, 226), (1560, 274))): q.d.line([(a[0] - q.o[0], a[1] - q.o[1]), (b[0] - q.o[0], b[1] - q.o[1])], fill=lch(.30, .04, 34), width=3)
fw.poly([(1402, 425), (1398, 392), (1406, 366), (1424, 360), (1438, 372), (1440, 400), (1436, 425)], lch(.80, .06, 60)); fw.poly([(1406, 425), (1402, 394), (1409, 370), (1423, 365), (1434, 375), (1436, 400), (1432, 425)], lch(.28, .035, 40))
for p, n in ((body, "屋身"), (ins, "室内"), (fw, "前墙")): p.save("houses/gang/" + n)
Q.plain_house(ROOM["xie"], "tu", (.62, .06, 78), eave=7)
# 淘家：挖在水边的窑洞，一圈白灰边。顶上是土，屋身就是这圈边
r0 = ROOM["tao"]; x, y, w, h = r0["rect"]; x1, b = x + w, y + h
hs, (body, ins, fw) = Q.house_pics("tao", y - 12)
shape = lambda k: [(x - k, b + 1), (x - k, y + 16 - k), (x + 16 - k, y - k), (x1 - 17 + k, y - k), (x1 - 1 + k, y + 16 - k), (x1 - 1 + k, b + 1)]
body.poly(shape(6), lch(.86, .025, 80)); body.poly(shape(0), hexc("503e41"))
ins.poly(shape(0), lch(.42, .045, 50)); ins.box(x + 4, 756, x1 - 4, 760, WOOD); ladder(ins, 2090, 756, b); ins.box(1984, 743, 2020, 756, WOOD_D); ins.box(1984, 740, 2020, 746, lch(.80, .07, 84))
fw.poly(shape(0), hexc("a88673"))
for _ in range(40): c, e = r.uniform(x + 6, x1 - 30), r.uniform(y + 22, b - 10); fw.box(c, e, c + r.randint(8, 22), e + r.randint(3, 7), hexc(r.choice(["9d7b6c", "b39887"])))
dd = r0["door"]; fw.poly([(dd["x"] - 5, b + 1), (dd["x"] - 5, b - 46), (dd["center"] - 6, b - 62), (dd["center"] + 6, b - 62), (dd["x"] + 33, b - 46), (dd["x"] + 33, b + 1)], lch(.86, .025, 80)); fw.poly([(dd["x"], b + 1), (dd["x"], b - 44), (dd["center"] - 5, b - 57), (dd["center"] + 5, b - 57), (dd["x"] + 28, b - 44), (dd["x"] + 28, b + 1)], lch(.34, .04, 40))
for wx in (1996, 2140): window(fw, wx, b - 46, 22, 18)
window(fw, 2060, 712, 22, 16)
for p, n in ((body, "屋身"), (ins, "室内"), (fw, "前墙")): p.save("houses/tao/" + n)

Q.things(dict(old="under", pond="under", jiao="under", cha="under"))
Q.write("上西口", "anqu_build.py")

# ---------------------------------------------------------------- 光、水、木盆：给 under.gd，坐标从 sand_qu_s1 的左上角算（就是 0,0）
blocked = [(N[k][0], 34) for k in ("短井脚", "深井脚", "歇脚井脚", "岔渠", "淘家门口")] + [(N[k][0], 56) for k in ("旧渠坡脚", "窖水路坡顶", "水塘西", "水塘东", "塌井坡脚")]
def berth(n):                                                                  # 盆停在离这个点最近、又不和梯子、门、岔口抢 ↑ 的地方
    x = N[n][0]
    return min((x + d for d in range(-80, 81, 4) if all(abs(x + d - b) >= w for b, w in blocked)), key=lambda k: abs(k - x))
# 哪里多暗：半大的一张图，R = 多暗，G = 是不是空的。梯子、门、出口、岔口周围亮一点，一眼找得到
H, W = Q.h // 2, Q.w // 2
yy, xx = np.mgrid[0:H, 0:W] * 2. + 1
surf = np.array([g(x) for x in xx[0]])[None, :]
hollow = np.array(main.im)[1::2, 101:101 + Q.w:2, 3] == 0
wet = np.array([np.interp(x, [p[0] for p in D["water"]["main"]], [p[1] for p in D["water"]["main"]]) for x in xx[0]])[None, :]
hollow |= (yy >= wet) & (yy < wet + 18)
deep = np.clip((yy - surf) / 130, 0, 1)
level = np.where(hollow, .52, .66) * deep
near = np.ones((H, W))
for a, b in (("短井口", "短井脚"), ("深井口", "深井脚"), ("歇脚井口", "歇脚井脚"), ("岔渠", "岔渠底")):
    near = np.where((abs(xx - N[a][0]) < 9) & (yy > N[a][1] - 2) & (yy < N[b][1] + 2), np.minimum(near, .42), near)
def spot(x, y, rad, k):
    global near
    q = np.hypot(xx - x, yy - y) / rad
    near = np.minimum(near, np.where(q < 1, k + (1 - k) * q * q * (3 - 2 * q), 1))
for n, rad, k in (("下西口", 70, .25), ("窖水路口", 70, .4), ("下东口", 60, .55), ("岔渠口", 60, .6), ("短井脚", 46, .5), ("深井脚", 46, .5), ("歇脚井脚", 46, .5), ("岔渠", 40, .55), ("岔渠底", 46, .5), ("旧渠井", 40, .55), ("旧渠东头", 40, .55), ("灯洞", 46, .55),
                  ("旧渠坡脚", 60, .6), ("旧渠西头", 50, .6), ("塌井坡脚", 80, .5), ("窖水路坡顶", 50, .6), ("窖水路坡脚", 50, .6), ("水塘西", 50, .6), ("水塘东", 50, .6), ("水塘中", 150, .6)): spot(N[n][0], N[n][1] - 20, rad, k)
rx, ry, rw, rh = ROOM["tao"]["rect"]
near = np.where((xx > rx - 6) & (xx < rx + rw + 6) & (yy > ry - 6) & (yy < ry + rh) & (np.minimum(xx - rx + 6, rx + rw + 6 - xx) + yy - ry + 6 > 21), .62, near)
level = np.round(level * near * 36) / 36
level[yy < surf] = 0
Image.fromarray(np.dstack([np.round(level * 255).astype(np.uint8), np.where(hollow, 255, 0).astype(np.uint8), np.zeros((H, W), np.uint8)])).save(AREAS / "sand_qu_s1/暗.png")
p = draw_prop("tub", 58, 18, 7); p.box(4, 0, 54, 2, lch(.70, .05, 60)); p.im.save(AREAS / "sand_qu_s1/木盆.png")
roofs = lambda l: l["top"] if l["w_top"] > 60 else round(roof_low(l["x"]) + 6)
ride = D["rides"][0]
out = dict(_comment="tools/anqu_build.py 生成，别手改。写法看 scripts/under.gd 开头", block="sand_qu_s1", dark=dict(rect=[Q.x0, Q.y0, Q.w, Q.h], pic="res://planets/art/areas/sand_qu_s1/暗.png"),
           lights=[dict(l, roof=l.get("roof", roofs(l))) for l in D["lights"]], lamps=D["lamps"], water=[dict(line=D["water"]["main"], deep=18, flow=-34, falls=[[f["x0"], f["x1"]] for f in D["water"]["fall"]]), dict(line=P, deep=34, flow=0, shelf=True)],
           fish=dict(line=P, count=6), tub=dict(path=ride["path"], speed=ride["speed"], bumps=ride["bumps"], pic="res://planets/art/areas/sand_qu_s1/木盆.png", berths=[berth(n) for n in ride["get_on"]]))
(ROOT / "data/maps/sand_qu.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print("木盆停在", out["tub"]["berths"])
