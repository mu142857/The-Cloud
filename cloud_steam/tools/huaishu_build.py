#!/usr/bin/env python3
"""陶瓦镇「槐树下」（区域 sand_huaishu）：读 ../云/docs/砂岩星球/槐树下.json（只读），出 walk.json、分层色块图。
布局改了就重跑：python3 tools/huaishu_build.py，再 --import。walk.json 不要手改。

正式图来了怎么换：看 docs/槐树下_换图说明.md。art/areas/sand_huaishu/正式.json 里列出的图，这个脚本不再覆盖。
全是纯正面，没有侧墙；只有全透明 / 不透明两种像素。
"""
import json, math, random
from pathlib import Path
from town_art import JAR, NONE, TILE, WALL, WOOD, WOOD_D, WOOD_L, Pic, draw_prop, ladder, lch, sh, stairs, window

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "art/areas/sand_huaishu"
D = json.loads((ROOT / "../云/docs/砂岩星球/槐树下.json").read_text())
W, H = D["size"]
KEEP = set(json.loads((OUT / "正式.json").read_text())) if (OUT / "正式.json").exists() else set()
Pic.out, Pic.keep = OUT, KEEP


# 每栋：墙、瓦、楼上那层的墙
STYLE = dict(gang=("tu", "rose", None), mian=("hui", "red", None), pi=("tu", None, "zhuan"), yan=("zhuan", "dark", "hui"),
             piao=("hui", "ochre", "mu"), bank=("shi", None, None), liang=("zhuan", "dark", None), tuo=("tu", "rose", None), shu=("tu", "red", None))


# ---------------------------------------------------------------- 路：在门口断开成节点，加上屋里的楼板、梯子
nodes = {k: [min(max(v[0], 6), W - 8), v[1]] for k, v in D["nodes"].items()}
paths = [dict(a=p["a"], b=p["b"], kind=p["kind"], points=[[min(max(x, 6), W - 8), y] for x, y in p["points"]]) for p in D["paths"]]
for p in paths:                                                         # 设计稿里这半截写成平台，可画的是台阶：站在上街按 ↓ 走不下来。算台阶；要落到拉坯铺屋顶是 ↓ + 跳
    if (p["a"], p["b"]) == ("大台阶中段", "大台阶顶"): p["kind"] = "stairs"
moves = []            # 不是沿着路走的：jump 跳过去 / drop 按 ↓ 落下去再走过去 / enter、leave 进出门 / indoor 在屋里走


def ground(x, near):
    """x 处离 near 最近的地面。"""
    ys = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for p in paths if p["kind"] != "ladder" and not p.get("house")
          for a, b in zip(p["points"], p["points"][1:]) if a[0] <= x <= b[0]]
    return min(ys, key=lambda y: abs(y - near))


def split(x, near, name):
    """把这里的路断开，插一个节点。"""
    y = round(ground(x, near), 2)
    nodes[name] = [x, y]
    for p in paths:
        for i, (a, b) in enumerate(zip(p["points"], p["points"][1:])):
            if p["kind"] == "walk" and not p.get("house") and a[0] < x < b[0] and abs(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) - y) < 1:
                paths.append(dict(a=name, b=p["b"], kind="walk", points=[[x, y]] + p["points"][i + 1:]))
                p["points"] = p["points"][:i + 1] + [[x, y]]
                p["b"] = name
                return y
    raise SystemExit(f"{name} 不在路上")


houses = []
for r in D["rooms"]:
    x, y, w, h = r["rect"]
    n, foot, door = r["name"], y + h, r["door"]["x"] + r["door"]["w"] / 2
    split(door, foot, n + "门口")
    nodes[n + "里"] = nodes[n + "门口"]
    moves += [dict(a=n + "门口", b=n + "里", how="enter"), dict(a=n + "里", b=n + "门口", how="leave")]
    for l in r["ladders"]:
        up = l["top"] < foot - 10
        lx, base = l["x"], round(ground(l["x"], foot), 2)
        here = n + ("楼梯脚" if up else "地洞")
        nodes[here] = [lx, base]
        moves += [dict(a=n + "里", b=here, how="indoor"), dict(a=here, b=n + "里", how="indoor")]
        if up:
            f = next(f for f in r["floors"] if f["y"] == l["top"])
            nodes.update({n + "楼上左": [f["x0"], f["y"]], n + "楼梯口": [lx, f["y"]], n + "楼上右": [f["x1"], f["y"]]})
            for a, b in ((n + "楼上左", n + "楼梯口"), (n + "楼梯口", n + "楼上右")):
                if nodes[b][0] - nodes[a][0] >= 12:
                    paths.append(dict(a=a, b=b, kind="walk", house=r["id"], points=[nodes[a], nodes[b]]))
                else:
                    gone = a if a.endswith(("左", "右")) else b
                    del nodes[gone]
            paths.append(dict(a=n + "楼梯口", b=here, kind="ladder", house=r["id"], grounded=True, points=[[lx, f["y"]], [lx, base]]))
        else:
            under = min(D["nodes"], key=lambda k: abs(D["nodes"][k][0] - lx) + abs(D["nodes"][k][1] - l["bottom"]))
            paths.append(dict(a=here, b=under, kind="ladder", house=r["id"], grounded=True, points=[[lx, base], nodes[under]]))
    houses.append(dict(id=r["id"], name=n, at=None, rooms=[[x, y, x + w, foot]], enter=door))

# 靠跳连起来的，设计那边给了从哪条线的哪个 x 跳到哪条线；fx / tx = 起跳、落脚的 x
line = {p["a"] + "~" + p["b"]: p for p in paths}
for q in D["paths"]:                                                    # 在门口断开以后，原来的线名还要查得到
    line.setdefault(q["a"] + "~" + q["b"], dict(q))
nearest = lambda l, x: min((l["a"], l["b"]), key=lambda k: abs(nodes[k][0] - x))
for j in D["jumps"]:
    if j["from"] == "大台阶脚~大台阶中段" and j["to"] == "拉坯铺顶左~屋顶梯脚":
        continue                                                        # 屋顶左头就在上半段台阶底下 13 像素，往上跳只会落在台阶上；要去屋顶是在台阶上按 ↓ + 跳
    if j["from"] == "面铺檐左~面铺檐右" and j["to"] == "横板左~横板右":
        continue                                                        # 板子只比屋檐高 10，跳满了会直接上到再高一截的屋脊，走哪条都行，不当成一条必过的路
    f, t = line[j["from"]], line[j["to"]]
    moves.append(dict(a=nearest(f, j["from_at"][0]), b=nearest(t, j["to_at"][0]), how="jump", fx=j["from_at"][0], tx=j["to_at"][0],
                      span=[max(min(f["points"][0][0], f["points"][-1][0]), min(t["points"][0][0], t["points"][-1][0])),
                            min(max(f["points"][0][0], f["points"][-1][0]), max(t["points"][0][0], t["points"][-1][0]))]))
# 按 ↓ 落下去：在 fx 处按
for a, x, b in [("矮墙右", 20, "下街西口"), ("缸婆檐左", 90, "缸婆家门口"), ("缸婆脊左", 100, "缸婆檐左"), ("横板右", 200, "缸婆家门口"), ("面铺檐右", 300, "面铺门口"),
                ("面铺脊右", 300, "面铺檐右"), ("树枝左", 500, "大台阶脚"), ("大台阶中段", 625, "拉坯铺顶左"), ("拉坯铺顶左", 700, "拉坯铺门口"), ("竹架右", 1200, "泥场梯口"),
                ("竹架右", 1428, "通铺脊左"), ("通铺脊左", 1428, "下街东口")]:
    moves.append(dict(a=a, b=b, how="drop", fx=x))
# 晒场西头搭下来的长斜板：很陡，钉着横木条，按梯子爬。上头接晒场那一块的「斜板口」（tools/taowa_build.py）
split(1053, 180, "斜板脚")
nodes["斜板顶"] = [1013, 10]
paths.append(dict(a="斜板顶", b="斜板脚", kind="ladder", grounded=True, points=[nodes["斜板顶"], nodes["斜板脚"]]))
moves.append(dict(a="斜板顶", b="sand_shaichang/斜板口", how="step"))
used = {p[k] for p in paths + moves for k in "ab" if "/" not in p[k]}
nodes = {k: v for k, v in nodes.items() if k in used}

# ---------------------------------------------------------------- 背景几层
R = random.Random
sky = Pic(0, 0, 480, 270)
for i in range(18):
    k = i / 17
    sky.box(0, i * 15, 480, i * 15 + 15, lch(.85 + .08 * k, .035, 200 - 118 * k if k > .5 else 215 - 60 * k))
sky.save("sky")
plain = Pic(0, 0, 640, H)
for y, l in ((300, .86), (340, .82), (372, .79)):
    plain.box(0, y, 640, H, lch(l, .05, 60))
plain.save("plain")

cliff = Pic(0, 0, W, H)
cliff.poly([(960, 12), (W, 6), (W, 182), (960, 182)], lch(.80, .05, 62))
cliff.box(950, 8, W, 20, lch(.88, .05, 70))
for y, l in ((60, .765), (115, .745)):
    cliff.box(962, y, W, y + 11, lch(l, .055, 56))
cliff.box(190, 180, W, H, lch(.70, .065, 50))                         # 上街的台地：正面一整面土坡
cliff.box(190, 180, W, 190, lch(.84, .055, 64))
for y, l in ((240, .675), (300, .655), (355, .64)):
    cliff.box(190, y, W, y + 11, lch(l, .065, 46))
r = R(21)
for _ in range(70):
    x, y = r.uniform(196, W - 30), r.uniform(200, 385)
    cliff.box(x, y, x + r.randint(8, 22), y + r.randint(3, 6), lch(r.choice([.67, .73, .75]), .06, 52))
for x in (206, 610, 890, 1370):
    cliff.box(x, 190, x + 18, 402, lch(.66, .05, 48))
    cliff.box(x, 190, x + 5, 402, lch(.78, .05, 60))


N = D["nodes"]
stairs(cliff, N["大台阶脚"], N["大台阶中段"], 16, 402, (.72, .05, 60))
stairs(cliff, N["大台阶中段"], N["大台阶顶"], 12, 402, (.72, .05, 60))
cliff.box(0, 402, W, H, lch(.40, .05, 36))                            # 地下的后壁
stairs(cliff, N["晒场台阶脚"], N["晒场台阶口"], 14, 180, (.80, .05, 64))
for _ in range(110):
    x, y = r.uniform(0, W), r.uniform(430, 520)
    cliff.box(x, y, x + r.randint(14, 46), y + r.randint(4, 11), lch(r.choice([.375, .42, .44]), .05, 38))


for x in (600, 740, 896, 1060, 1200):
    cliff.box(x, 440, x + 6, 512, WOOD_D)
    cliff.box(x - 14, 438, x + 20, 443, WOOD)
SHAFT = [830, 1330]
for x in SHAFT:
    ladder(cliff, x, 400, 512)
cliff.save("cliff")

# 不是房子的大东西：upper = 上街的（吊水架），lower = 下街的（槐树、竹架、搭着的木板、通上街的梯子）
upper = Pic(0, 0, W, H)
upper.box(100, 180, 106, 402, WOOD_D)
upper.box(0, 180, 192, 186, WOOD)
upper.box(0, 180, 192, 182, WOOD_L)
upper.save("upper")
yard = Pic(0, 0, W, H)
yard.poly([(546, 402), (552, 340), (522, 292), (529, 288), (560, 322), (578, 278), (585, 282), (570, 338), (576, 402)], lch(.48, .045, 46))
r = R(3)
for L, o, n in ((.47, 0, 24), (.55, -6, 20), (.64, -12, 13)):
    for _ in range(n):
        a = max(-62, min(62, r.gauss(0, 32)))
        x, y, w = 540 + a, 268 + max(-26, min(20, r.gauss(0, 12))) + o, r.randint(16, 30)
        yard.poly([(x - w, y + 5), (x - w * .5, y - 7), (x + w * .2, y - 10), (x + w * .8, y - 1), (x + w * .4, y + 9), (x - w * .5, y + 10)], lch(L, .06, 102))
yard.box(462, 280, 538, 284, lch(.42, .045, 46))                       # 能站的那根横枝
for x in (1046, 1170, 1294, 1412):
    yard.box(x, 284, x + 4, 402, lch(.60, .06, 72))
yard.box(1030, 280, W, 285, lch(.68, .06, 76))
yard.box(1030, 280, W, 281, lch(.82, .06, 84))
yard.box(158, 312, 240, 316, WOOD_L)
yard.box(858, 273, 912, 277, WOOD_L)
ladder(yard, 886, 180, 274)
yard.box(0, 364, 30, 402, lch(.68, .055, 56))
yard.box(0, 364, 32, 367, lch(.80, .05, 66))
yard.poly([(1424, 304), (W, 304), (W, 338), (1416, 338)], sh(TILE["dark"], .05))
yard.box(1424, 338, W, 402, sh(WALL["tu"], 0))
yard.save("lower")

# 下街的路面和土；地下挖空
main = Pic(0, 0, W, H)
street = [p for q in sorted((p for p in paths if p["kind"] == "walk" and not p.get("house") and 380 < p["points"][0][1] < 420), key=lambda p: p["points"][0][0]) for p in q["points"]]
street = [[0, street[0][1]]] + street + [[W, street[-1][1]]]
cave = [p for q in sorted((p for p in paths if p["kind"] == "walk" and p["points"][0][1] > 480), key=lambda p: p["points"][0][0]) for p in q["points"]]
cave = [[0, cave[0][1]]] + cave + [[W, cave[-1][1]]]
at = lambda line, x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(line, line[1:]) if a[0] <= x <= b[0] and a[0] < b[0])
for x in range(W):
    g, c = round(at(street, x)), round(at(cave, x))
    main.box(x, g, x + 1, H, lch(.55, .075, 36))
    for o, l in ((12, .53), (30, .48), (52, .44)):
        main.box(x, g + o + 3 * math.sin(x / 90 + o), x + 1, H, lch(l, .066, 34))
    roof = c - 68 + 4 * math.sin(x / 37) + 2 * math.sin(x / 11)
    main.box(x, roof, x + 1, c, NONE)
    main.box(x, c, x + 1, c + 3, lch(.58, .05, 62))
x = 0
r = R(77)
while x < W:                                                           # 镇里的街：碎瓦和石片铺的
    w = r.randint(9, 17)
    c = lch(r.choice([.74, .78, .82]), .045, 62)
    for k in range(x, min(W, x + w)):
        g = round(at(street, k))
        main.box(k, g, k + 1, g + 4, c)
    x += w + 1
for x in SHAFT:
    main.box(x - 11, at(street, x) + 4, x + 11, at(cave, x), NONE)
main.box(SHAFT[1] - 11, at(street, SHAFT[1]), SHAFT[1] + 11, at(street, SHAFT[1]) + 4, NONE)      # 泥场的梯口是敞开的；拉坯铺那个在屋里，盖着
main.save("main")

front = Pic(0, 0, 1800, H)
r = R(9)
for x in range(60, 1800, 230):
    y = 452 + r.randint(0, 8)
    w = r.randint(26, 50)
    front.poly([(x - w, H), (x - w * .7, y + 8), (x - w * .1, y), (x + w * .6, y + 5), (x + w, H)], lch(.33, .04, 30))
front.save("front")


# ---------------------------------------------------------------- 房子：屋身 / 室内 / 前墙 / 前景


for hs, room in zip(houses, D["rooms"]):
    i, (x, y, w, h), rf = room["id"], room["rect"], room["roof"]
    wall, tile, up = STYLE[i]
    F, T, U = WALL[wall], TILE.get(tile), WALL[up] if up else None
    b, o, x1 = y + h, rf["overhang"], x + w
    top = y - rf["h"] - 46
    hs["at"] = [x - 12, top]
    new = lambda: Pic(x - 12, top, w + 24, b - top)
    mid = room["floors"][1]["y"] if len(room["floors"]) > 1 else None

    body = new()                                                       # 屋顶、两边的墙头：进屋以后还在
    for a in (x, x1 - 4):
        body.box(a, y, a + 4, b, sh(F, -.06))
        if U:
            body.box(a, y, a + 4, mid, sh(U, -.06))
    if rf["shape"] == "flat":
        body.box(x - o, y, x1 + o, y + 6, sh(U or F, .07))
    elif rf["shape"] == "gable":
        ax = x + w / 2
        body.poly([(x, y), (ax, y - rf["h"]), (x1, y)], sh(U or F, 0))
        for s, e in ((-1, x - o), (1, x1 + o)):
            body.poly([(ax, y - rf["h"]), (e, y + 4), (e, y + 10), (ax, y - rf["h"] + 8)], sh(T, .05 if s < 0 else -.02))
        window(body, ax - 9, y - 18, 18, 13)
    else:
        a0, a1 = (x, x1) if rf["shape"] == "front" else (x - o, x1 + o)
        ty = y - rf["h"]
        body.poly([(a0, ty), (a1 - 1, ty), (x1 + o - 1, y + 4), (x - o, y + 4)], sh(T, 0))
        n = max(3, rf["h"] // 6)
        r = R(sum(map(ord, i)))
        for k in range(n):
            v = (k + 1) / n
            yy = ty + (rf["h"] + 4) * v
            l, rr = a0 + (x - o - a0) * v, a1 + (x1 + o - a1) * v
            body.box(l, yy - 1, rr, yy, sh(T, -.05))
            u = l
            while u < rr - 14:
                uw = r.randint(8, 18)
                if r.random() < .34:
                    body.box(u, yy - rf["h"] / n + 1, min(u + uw, rr), yy - 1, sh(T, r.choice([-.03, .035])))
                u += uw
        body.box(a0 - 2, ty, a1 + 2, ty + 4, sh(T, .09))
    if i == "mian":
        body.box(380, y - 82, 402, y - 26, lch(.62, .075, 42))
        body.box(377, y - 84, 405, y - 79, lch(.70, .07, 50))
        k = D["leak"]
        body.box(k["x"] - k["w"] / 2, k["y"] - k["h"], k["x"] + k["w"] / 2, k["y"], lch(.30, .03, 36))
    if i == "bank":
        body.box(x + 96, y - 44, x + 98, y, WOOD)
        body.box(x + 98, y - 44, x + 112, y - 32, lch(.58, .07, 190))
    if i == "shu":
        body.box(x + 56, y - 78 + 30, x + 90, y - 20, lch(.66, .05, 60))
        for k in range(3):
            body.box(x + 60 + k * 10, y - 42, x + 65 + k * 10, y - 35, lch(.30, .03, 40))
    body.save(f"houses/{i}/屋身")

    ins = new()
    ins.box(x + 4, y, x1 - 4, b, lch(F[0] - .20, F[1], F[2] - 6))
    if rf["shape"] == "gable":
        ins.box(x + 4, y, x1 - 4, y + 3, WOOD_D)
    r = R(sum(map(ord, i)) + 1)
    for _ in range(12):
        a, c = r.uniform(x + 6, x1 - 30), r.uniform(y + 8, b - 8)
        ins.box(a, c, a + r.randint(8, 20), c + r.randint(3, 6), lch(F[0] - .20 + r.choice([-.02, .02]), F[1], F[2] - 6))
    if mid:
        ins.box(x + 4, mid, x1 - 4, mid + 4, WOOD)
    bed = lambda bx, by, c: (ins.box(bx, by - 7, bx + 36, by, WOOD_D), ins.box(bx, by - 11, bx + 36, by - 7, c), ins.box(bx, by - 13, bx + 9, by - 9, lch(.90, .02, 80)))
    BED = dict(gang=[(118, b, (.74, .06, 74))], mian=[(392, b, (.62, .08, 30))], pi=[(636, mid, (.66, .08, 34)), (684, mid, (.78, .07, 84))], yan=[(976, mid, (.60, .06, 60))],
               piao=[(256, mid, (.80, .05, 60)), (312, mid, (.56, .045, 310))], bank=[(498, mid, (.62, .05, 190))], tuo=[(914, b, (.66, .05, 300))], shu=[(1088, b, (.72, .06, 90))])
    for bx, by, c in BED.get(i, []):
        bed(bx, by, lch(*c))
    if i == "mian":                                                    # 灶；漏下来的太阳
        ins.box(234, b - 26, 276, b, lch(.60, .07, 42))
        ins.box(246, b - 13, 258, b - 2, lch(.76, .14, 58))
        ins.poly([(330, y), (344, y), (386, b), (362, b)], lch(.80, .055, 84))
    if i == "pi":
        ins.box(681, b - 10, 728, b - 7, WOOD_L)                      # 满姨睡的长凳：凳面离地 10，图是照这个高度画的
        ins.box(685, b - 7, 688, b, WOOD_D)
        ins.box(721, b - 7, 724, b, WOOD_D)
    for l in room["ladders"]:
        if l["top"] < b - 10:
            ladder(ins, l["x"], l["top"], b)
        else:
            ins.box(l["x"] - 9, b - 2, l["x"] + 9, b, lch(.27, .03, 30))  # 地上的洞口
    ins.save(f"houses/{i}/室内")

    fw = new()
    fw.box(x, y, x1, b, sh(F, 0))
    r = R(sum(map(ord, i)) + 2)
    for _ in range(16):
        a, c = r.uniform(x, x1 - 22), r.uniform(y + 10, b - 12)
        fw.box(a, c, a + r.randint(6, 20), c + r.randint(3, 8), sh(F, r.choice([-.03, .03])))
    if U:
        fw.box(x, y, x1, mid, sh(U, 0))
        fw.box(x, mid - 2, x1, mid + 2, WOOD_D)
    fw.box(x, b - 6, x1, b, sh(F, -.09))
    dx, dw, dh = room["door"]["x"], room["door"]["w"], room["door"]["h"]
    fw.box(dx - 2, b - dh - 2, dx + dw + 2, b, WOOD_D)
    fw.box(dx, b - dh, dx + dw, b, NONE if i == "liang" else lch(.48, .055, 190) if i == "bank" else lch(.58, .06, 56))
    if i != "liang":
        for k in (1, 2):
            fw.box(dx + dw * k / 3, b - dh, dx + dw * k / 3 + 1, b, lch(.48, .05, 46))
    if i == "mian":                                                    # 半截墙的窗口，看得见灶
        fw.box(240, b - 54, 340, b - 22, NONE)
        fw.box(238, b - 22, 342, b - 19, WOOD_L)
    elif i == "pi":                                                    # 门面敞开，看得见转盘
        fw.box(642, b - 48, 758, b, NONE)
        for a in (640, 696, 782):
            window(fw, a, y + 18)
    elif i == "bank":
        fw.box(498, b - 46, 546, b - 16, lch(.32, .03, 40))
        for a in range(504, 546, 9):
            fw.box(a, b - 46, a + 2, b - 16, lch(.60, .03, 70))
        window(fw, 504, y + 14)
        window(fw, 552, y + 14)
    else:
        spots = [s for s in range(int(x) + 12, int(x1) - 26, 46) if s + 24 < dx - 4 or s > dx + dw + 6]
        for a in spots:
            window(fw, a, b - 46 if not mid else b - 44)
            if mid:
                window(fw, a, y + 18)
    fw.save(f"houses/{i}/前墙")
    if i == "mian":
        aw = new()                                                     # 布棚：在人前面
        for k in range(8):
            aw.poly([(232 + k * 14, y + 8), (246 + k * 14, y + 8), (243 + k * 14, y + 24), (229 + k * 14, y + 24)], lch(.88, .03, 80) if k % 2 else lch(.62, .10, 36))
        aw.save(f"houses/{i}/前景")

# ---------------------------------------------------------------- 小物件：一件一张，脚底是最下面一行


FLOOR_OF = {r["id"]: r for r in D["rooms"]}
ZONE = dict(street="street", upper="street", roof="roof", under="under")
props = []
for n, p in enumerate(D["props"]):
    home = p["at"] if p["at"] in FLOOR_OF else ""
    upstairs = home and abs(p["foot"] - FLOOR_OF[home]["rect"][1] - FLOOR_OF[home]["rect"][3]) > 20
    foot = round(p["foot"] if upstairs else ground(p["x"], p["foot"]))
    q = draw_prop(p["kind"], p["w"], p["h"], n)
    u = q.im.getbbox()
    assert u == (0, 0, p["w"], p["h"]), (p["id"], u, p["w"], p["h"])
    q.save("props/" + p["id"])
    e = dict(id=p["id"], at=[round(p["x"] - p["w"] / 2), foot - p["h"]], zone=ZONE.get(p["at"], "indoor"), carry=p["carry"])
    if home:
        e["house"] = home
    # 街上的东西挡在哪间屋前面：进那间屋时跟前墙一起淡
    f = p.get("front_of") if "front_of" in p else next((r["id"] for r in D["rooms"] if not home and abs(r["rect"][1] + r["rect"][3] - p["foot"]) < 6
                                                       and p["x"] + p["w"] / 2 > r["rect"][0] and p["x"] - p["w"] / 2 < r["rect"][0] + r["rect"][2]), None)
    if f:
        e["fades"] = f
    props.append(e)

# 瓦匠家墙外的长梯：靠在墙前面，所以不能画进 lower（会被房子挡住）；不能变
t, f = nodes["瓦匠梯顶"], nodes["瓦匠梯脚"]
q = Pic(t[0] - 5, t[1], 11, f[1] - t[1])
ladder(q, t[0], t[1], f[1])
q.save("props/瓦匠家靠墙的长梯")
props.append(dict(id="瓦匠家靠墙的长梯", at=[t[0] - 5, t[1]], zone="roof", carry=False, mimic=False))

# 面铺的三只凳子：凳面离地 10，左右照坐着的人的图（人的脚底往后 10 到往前 2）；太小，不能变
for n, x, extra in (("大坑的凳子", 270, dict(fades="mian")), ("二坑的凳子", 338, dict(fades="mian")), ("小职员的凳子", 376, dict(house="mian"))):
    y = round(ground(x + 6, 400))
    q = Pic(0, 0, 12, 10)
    q.box(0, 0, 12, 3, WOOD_L)
    q.box(1, 3, 4, 10, WOOD_D)
    q.box(8, 3, 11, 10, WOOD_D)
    q.save("props/" + n)
    props.append(dict(id=n, at=[x, y - 10], zone="street", carry=False, mimic=False, **extra))

book = dict(_comment="tools/huaishu_build.py 从 ../云/docs/砂岩星球/槐树下.json 生成，别手改", size=[W, H], spawn=D["spawn"], wall_h=D["wall_h"],
            nodes=nodes, paths=paths, moves=moves, open_ends=D["open_ends"], houses=houses, props=props, leak=D["leak"], exits=D["exits"],
            layers=[{k: l[k] for k in ("name", "speed", "repeat") if k in l} | ({"fade_below": 430} if l["name"] == "front" else {})
                    for l in D["layers"]])       # 前景：脚底低于 430（下了地窖）就淡掉
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "walk.json").write_text(json.dumps(book, ensure_ascii=False, indent=1))
print(f"槐树下：{len(nodes)} 个地方，{len(paths)} 条路，{len(moves)} 步跳 / 落 / 进出门，{len(houses)} 栋房子，{len(props)} 件小物件")
