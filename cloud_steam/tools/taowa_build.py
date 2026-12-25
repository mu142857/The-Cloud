#!/usr/bin/env python3
"""陶瓦镇除了「槐树下」的部分：读 ../云/docs/砂岩星球/陶瓦镇其余部分.json（只读），出各块的 walk.json 和分层色块图、没画出来的人的色块。
布局改了就重跑：python3 tools/taowa_build.py，再 --import。walk.json 不要手改。换正式图看 docs/陶瓦镇_换图说明.md。
整个镇子先画在一张大画布上再切开，所以块和块之间的图天然接得上。坐标全用设计那边的世界坐标，写进 walk.json 时才减掉块的左上角。
"""
import json, math, random
from pathlib import Path
import numpy as np
from PIL import Image
from town_art import NONE, TILE, WALL, WOOD, WOOD_D, WOOD_L, Pic, draw_prop, ladder, lch, sh, stairs, window

ROOT = Path(__file__).resolve().parent.parent
AREAS = ROOT / "art/areas"
D = json.loads((ROOT / "../云/docs/砂岩星球/陶瓦镇其余部分.json").read_text())
HX, HY = D["huaishu_offset"]
W, TOP, BOTTOM = D["size"][0], 190, 1240
R = random.Random

# ---------------------------------------------------------------- 块：[左, 顶, 宽, 高]
RECT = {b["id"]: list(b["rect"]) for b in D["blocks"]}
LAYERS = dict(sand_zhenxi=["cliff", "upper", "lower", "main", "front"], sand_yaopo=["cliff", "lower", "main"], sand_shaichang=[],
              sand_tukeng=["cliff", "lower", "main", "front"])
FADE = dict(sand_zhenxi=435, sand_tukeng=216)                                 # 前景：脚低于这条线（下了河沟、土坑）就淡掉，块自己的坐标
# 设计里没有、但是镜头看得到的地方：垫在下面的土；出镇的两头拦路的东西（那边做好以后，从 data/maps/sand.json 里拿掉这一块就通了）
RECT.update(sand_tu_xi=[0, 1140, 1960, 100], sand_tu_zhong=[1960, 1000, 1440, 240], sand_tu_dong=[3400, 1140, 1660, 100],
            sand_lan_xi=[-100, 460, 100, 780], sand_lan_dong=[6000, 680, 100, 560])
LAYERS.update(sand_tu_xi=["main"], sand_tu_zhong=["main"], sand_tu_dong=["main"], sand_lan_xi=["lower", "main"], sand_lan_dong=["lower", "main"])
OFFICIAL = {}                                                                  # 块 → 已经换成正式图的名字
for b in RECT:
    f = AREAS / b / "正式.json"
    OFFICIAL[b] = set(json.loads(f.read_text())) if f.exists() else set()


def into(b):
    """接下来存的图都进这一块的文件夹"""
    Pic.out, Pic.keep = AREAS / b, OFFICIAL[b]


# ---------------------------------------------------------------- 路
block_of = {p: b["id"] for b in D["blocks"] for p in b["paths"]}
P = [dict(p, points=[list(q) for q in p["points"]], b_id=block_of[p["a"] + "~" + p["b"]]) for p in D["paths"] if p["a"] + "~" + p["b"] in block_of]
N = {k: list(v) for k, v in D["nodes"].items()}
hua = json.loads((AREAS / "sand_huaishu/walk.json").read_text())
HUA = [dict(p, points=[[x + HX, y + HY] for x, y in p["points"]], b_id="sand_huaishu") for p in hua["paths"]]
moves = []
at = lambda pts, x: next((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if min(a[0], b[0]) <= x <= max(a[0], b[0]) and a[0] != b[0]), None)
outside = lambda ps: [p for p in ps if p["kind"] != "ladder" and not p.get("house")]


def ground(x, near):
    return min((y for y in (at(p["points"], x) for p in outside(P + HUA)) if y is not None), key=lambda y: abs(y - near))


def split(x, near, name):
    y = round(ground(x, near), 2)
    N[name] = [x, y]
    for p in P:
        for i, (a, b) in enumerate(zip(p["points"], p["points"][1:])):
            if p["kind"] == "walk" and not p.get("house") and a[0] < x <= b[0] and x < p["points"][-1][0] and abs(at([a, b], x) - y) < 1:
                P.append(dict(p, a=name, points=[[x, y]] + p["points"][i + 1 + (x == b[0]):]))
                p["points"], p["b"] = p["points"][:i + 1] + [[x, y]], name
                return y
    raise SystemExit(f"{name} 不在路上")


def go(a, b, how, blk, **k):
    moves.append(dict(a=a, b=b, how=how, b_id=blk, **k))


lines = {p["a"] + "~" + p["b"]: dict(p) for p in P}                            # 断开以前的线，后面按原名查
P[:] = [p for p in P if (p["a"], p["b"]) != ("通风井口", "老窑井脚")]
room_block = {r: b["id"] for b in D["blocks"] for r in b["rooms"]}
houses = []
for r in D["rooms"]:
    n, i, blk = r["name"], r["id"], room_block[r["name"]]
    x, y, w, h = r["rect"]
    doors = [(n, r["door"])] + ([(n + "后门", r["door2"])] if "door2" in r else [])
    spots = []
    for q, d in doors:
        c = d["center"]
        gy = split(c, d["foot"], q + "口" if q.endswith("门") else q + "门口")
        out, inn = (q + "口", q + "里") if q.endswith("门") else (q + "门口", q + "里")
        N[inn] = N[out]
        go(out, inn, "enter", blk); go(inn, out, "leave", blk)
        spots.append([c, gy])
    if len(doors) == 2:
        go(n + "里", n + "后门里", "indoor", blk); go(n + "后门里", n + "里", "indoor", blk)
    for l in r["ladders"]:
        lx = l["x"]
        if i == "yao":                                                         # 通风井：窑里才有的梯子，往下通到老窑
            N["窑里井口"] = [lx, round(ground(lx, l["top"]), 2)]
            for a in (n + "里", n + "后门里"):
                go(a, "窑里井口", "indoor", blk); go("窑里井口", a, "indoor", blk)
            P.append(dict(a="窑里井口", b="老窑井脚", kind="ladder", house=i, grounded=True, points=[N["窑里井口"], N["老窑井脚"]], b_id=blk))
            continue
        base = round(ground(lx, h + y), 2)
        N.update({n + "楼梯脚": [lx, base], n + "楼上左": [r["floors"][1]["x0"], l["top"]], n + "楼梯口": [lx, l["top"]], n + "楼上右": [r["floors"][1]["x1"], l["top"]]})
        go(n + "里", n + "楼梯脚", "indoor", blk); go(n + "楼梯脚", n + "里", "indoor", blk)
        for a, b in ((n + "楼上左", n + "楼梯口"), (n + "楼梯口", n + "楼上右")):
            P.append(dict(a=a, b=b, kind="walk", house=i, points=[N[a], N[b]], b_id=blk))
        P.append(dict(a=n + "楼梯口", b=n + "楼梯脚", kind="ladder", house=i, grounded=True, points=[N[n + "楼梯口"], N[n + "楼梯脚"]], b_id=blk))
    houses.append(dict(id=i, name=n, at=None, rooms=[[x, y, x + w, y + h]], enter=spots[0][0], doors=spots, b_id=blk))
# 窑顶上能走的线，人在窑里的时候没有，不然往上一跳就穿出去了
for p in P:
    if (p["a"], p["b"]) == ("坑西沿", "坑里洞口"): p["kind"] = "walk"      # 写成台阶就能按 ↓ 跳穿下去，掉进塌土那边，不用打通
    if (p["a"], p["b"]) in (("窑背脚", "窑背顶"), ("烟囱脚左", "烟囱脚右"), ("晒场口", "坡顶"), ("坯棚门口", "坡顶")): p["closed_in"] = "yao"

# 靠跳连起来的。高差几个像素的是两条线打叉的地方：平时沿着脚下那条走，跳一下换到另一条
OPEN = set(D["open_ends"]) - {"通铺脊左"}                                       # 敞着的头：晒场西头是崖边，走出去落到上街
nearest = lambda l, x: min((l["a"], l["b"]), key=lambda k: abs(N[k][0] - x))
for j in D["jumps"]:
    extra = dict(past=-8) if (j["from"], j["to"]) == ("烟囱脚左~烟囱脚右", "窑背脚~窑背顶") else {}      # 落脚的地方只有 22 像素宽
    fx, tx = j["from_at"][0], j["to_at"][0]
    f = min((p for p in outside(P) if at(p["points"], fx) is not None), key=lambda p: abs(at(p["points"], fx) - j["from_at"][1]))      # 断开以后的那一截
    t = lines[j["to"]]
    xs = lambda p: sorted((p["points"][0][0], p["points"][-1][0]))
    go(nearest(f, fx), nearest(t, tx), "jump", f["b_id"], on=[f["a"], f["b"]], fx=fx, tx=tx, span=[max(xs(f)[0], xs(t)[0]), min(xs(f)[1], xs(t)[1])], **extra)
# 每段平台中间按 ↓ 落下去，落到哪条路上现算
for p in [p for p in P if p["kind"] == "platform"]:
    mid, half = (p["points"][0][0] + p["points"][-1][0]) / 2, abs(p["points"][0][0] - p["points"][-1][0]) / 2
    clash = lambda x: any(q is not p and at(q["points"], x) is not None and -1 < at(q["points"], x) - at(p["points"], x) <= 14 for q in outside(P))      # 紧底下有一条打叉的路：在那儿按 ↓ 是换路，不是落下去
    x = next((round(mid + d) for d in (0, 8, -8, 14, -14, 20, -20) if abs(d) < half - 3 and not clash(mid + d)), round(mid))
    y = at(p["points"], x)
    below = [(at(q["points"], x), q) for q in outside(P + HUA) if at(q["points"], x) is not None and at(q["points"], x) > y + 14]
    q = min(below, key=lambda t: t[0])[1]
    ends = [(k, e) for k, e in ((q["a"], q["points"][0]), (q["b"], q["points"][-1]))]
    to = min(ends, key=lambda e: abs(e[1][0] - x))[0]
    go(min((p["a"], p["b"]), key=lambda k: abs(N[k][0] - x)), to if q["b_id"] == p["b_id"] else q["b_id"] + "/" + to, "drop", p["b_id"], fx=x)
go("通铺脊东", "窑棚顶左", "step", "sand_yaopo"); go("窑棚顶左", "通铺脊东", "step", "sand_yaopo")      # 两个棚顶一样高，中间只隔 4 像素，走着就过去了
for q in D["falls"]: go(q["a"], q["b"], "fall", next(p["b_id"] for p in P if q["a"] in (p["a"], p["b"])))

# 晒场西头的长斜板，梯子写在槐树下那一块（tools/huaishu_build.py）
split(HX + 1013, HY + 10, "斜板口")
go("斜板口", "sand_huaishu/斜板顶", "step", "sand_shaichang")
# 土坑后壁的梯子：东边台阶的歇脚处往西伸出一截土台，梯子上去是个黑洞口。土台只有新画面（main.newlook）里画了，look = new：旧画面里没有这几条路
p = next(p for p in P if (p["a"], p["b"]) == ("坑底", "坑东沿"))
i = p["points"].index([HX + 3590, HY + 632])
N["坑壁歇脚"] = [HX + 3600, round(at(p["points"][i:], HX + 3600), 2)]          # 岔口往平地里挪 10：台阶很陡，正好在台阶头上分岔，脚会一下子掉 15
P.append(dict(p, a="坑壁歇脚", points=[N["坑壁歇脚"]] + p["points"][i + 1:]))
p.update(b="坑壁歇脚", points=p["points"][:i + 1] + [N["坑壁歇脚"]])
N.update({"坑壁台头": [HX + 3541, HY + 637], "坑壁梯脚": [HX + 3559, HY + 635.16], "坑壁梯顶": [HX + 3559, HY + 561], "洞口台西": [HX + 3533, HY + 561], "洞口台东": [HX + 3587, HY + 561]})
for a, b, kind in (("坑壁台头", "坑壁梯脚", "walk"), ("坑壁梯脚", "坑壁歇脚", "walk"), ("洞口台西", "坑壁梯顶", "platform"), ("坑壁梯顶", "洞口台东", "platform"), ("坑壁梯顶", "坑壁梯脚", "ladder")):
    P.append(dict(a=a, b=b, kind=kind, look="new", points=[N[a], N[b]], b_id="sand_tukeng"))
OPEN |= {"坑壁台头", "洞口台西", "洞口台东"}

# ---------------------------------------------------------------- 大画布
canvas = lambda: Pic(-100, TOP, W + 200, BOTTOM - TOP)
hexc = lambda s: tuple(int(s[k:k + 2], 16) for k in (0, 2, 4)) + (255,)
XS = np.arange(-100, W + 100)


def joined(*names):
    pts = []
    for n in names: pts += lines[n]["points"]
    return pts


street = [(x + HX, y + HY) for x, y in ((8, 401.9), (444, 400), (1330, 399.8), (1432, 399.3))]
SURF = joined("西边~飞船", "飞船~车马店口", "车马店口~桥西头", "桥西头~沟里", "沟里~绳梯脚", "绳梯脚~沟东脚", "沟东脚~桥东头", "桥东头~下街西口") + street + \
    joined("下街东口~窑口", "窑口~通风井口", "通风井口~坡顶", "坡顶~坑西沿", "坑西沿~坑里洞口", "坑里洞口~坑底", "坑底~坑东沿", "坑东沿~瓜棚梯脚", "瓜棚梯脚~瓜地口", "瓜地口~东边")
surf = np.interp(XS, [p[0] for p in SURF], [p[1] for p in SURF])
CAVES = [joined("沟东脚~水洞口"), joined("旧土洞口~老窑井脚", "老窑井脚~旧土洞东", "旧土洞东~坑里洞口")]
g = lambda x: surf[int(round(x)) + 100]

YY = np.arange(TOP, BOTTOM)[:, None]
soil = np.zeros((BOTTOM - TOP, len(XS), 4), np.uint8)
depth = YY - np.round(surf)[None, :]
wave = 3 * np.sin(XS / 90)[None, :] + 1.5 * np.sin(XS / 23 + 1)[None, :]
for d0, c in ((0, "9b6e5d"), (13, "8b6255"), (30, "7a564d"), (52, "704c47"), (88, "6c4e46"), (200, "624440"), (330, "5a3d3a")):      # 颜色从「槐树下」正式图边上取的
    soil[(depth >= d0 + (wave if d0 else 0))] = hexc(c)
soil[depth < 0] = 0
soil[(depth >= 0) & (depth < 3)] = hexc("afa077")
cliff, upper, lower, main = canvas(), canvas(), canvas(), canvas()
main.im.paste(Image.fromarray(soil)); main.d = main.d.__class__(main.im)
r = R(5)
for _ in range(700):                                                           # 土里的石块和深浅不一的泥
    x, y = r.uniform(-100, W + 60), r.uniform(880, BOTTOM)
    if y < g(min(x, W)) + 24: continue
    main.box(x, y, x + r.randint(10, 34), y + r.randint(3, 7), hexc(r.choice(["76584c", "624440", "7a564d", "5a3d3a"])))
hollow = np.zeros(soil.shape[:2], bool)                                        # 地下挖空的地方
for c in CAVES:
    cx = np.arange(math.ceil(c[0][0]), math.floor(c[-1][0]) + 1)
    if c[0][0] < 2000: cx = cx[cx < HX]
    else: cx = cx[cx >= HX + 1440]
    cy = np.interp(cx, [p[0] for p in c], [p[1] for p in c])
    for x, y in zip(cx, cy):
        roof = y - 68 + 4 * math.sin(x / 37) + 2 * math.sin(x / 11)
        hollow[max(0, round(max(roof, g(x))) - TOP):round(y) - TOP, x + 100] = True
DOME = (3872, 4058, 950)                                                       # 老窑：砖砌的圆顶
def dome(x):
    t = (x - DOME[0] - 93) / 93
    return DOME[2] + 60 * (1 - math.sqrt(max(0, 1 - t * t)))
for x in range(DOME[0], DOME[1]): hollow[round(dome(x)) - TOP:round(at(CAVES[1], x)) - TOP, x + 100] = True
hollow[round(g(3990)) + 5 - TOP:DOME[2] + 8 - TOP, 3990 - 11 + 100:3990 + 12 + 100] = True      # 通风井；井口盖着，人在窑里才看得见
a = np.array(main.im); a[hollow] = 0
main.im = Image.fromarray(a); main.d = main.d.__class__(main.im)
for c in CAVES:
    for x in range(math.ceil(c[0][0]), math.floor(c[-1][0]) + 1): main.box(x, at(c, x), x + 1, at(c, x) + 3, hexc("8d7468"))

# ---- 崖面
def bands(p, x0, x1, top, bottom, cs):
    """x0～x1 一整面土崖：top(x) 往下，cs = [(离顶多远, 颜色)]"""
    for x in range(x0, x1):
        t = top(x)
        for (o, c), nxt in zip(cs, cs[1:] + [(9999, 0)]):
            wob = (2.5 * math.sin(x / 41 + o) + 1.5 * math.sin(x / 13)) if o > 6 else 0
            p.box(x, t + o + wob, x + 1, min(bottom, t + nxt[0] + 5), hexc(c))


SHAI = joined("晒场口~坡顶")
bands(cliff, 3390, 4480, lambda x: at(SHAI, x), 880, [(0, "d8c0a6"), (4, "d2baa3"), (22, "c6b09b"), (58, "bfa38f"), (90, "caae97"), (128, "bfa38f"), (168, "b39887")])
def shang(x):                                                                  # 上街的台地和街尾的土坡
    return at(lines["上街东口~窑口"]["points"], x)
bands(cliff, 3400, 3738, shang, 880, [(0, "c2a68c"), (4, "ab917d"), (22, "a47f6d"), (100, "8c685d"), (106, "9d7b6c"), (150, "a88673"), (190, "927165")])
stairs(cliff, (3560, 640), (3738, 852), 26, 0, (.72, .05, 60))                 # 只要踏步
for i in range(26):
    x0, x1 = 3560 + 178 * i / 26, 3560 + 178 * (i + 1) / 26
    y = 640 + 212 * (i + .5) / 26
    cliff.box(x0, y, x1, y + 3, hexc("d8c0a6")); cliff.box(x0, y + 3, x1, y + 6, hexc("8c685d"))
r = R(21)
for _ in range(150):
    x, y = r.uniform(3400, 4400), r.uniform(500, 850)
    if y > at(SHAI, x) + 24 and (x > 3738 or abs(y - shang(x)) > 14): cliff.box(x, y, x + r.randint(8, 24), y + r.randint(2, 5), hexc(r.choice(["b39887", "a88673", "bea48e"])))
def pit(x0, x1, top):                                                          # 河沟、土坑背后的那面土壁
    for x in range(x0, x1):
        if g(x) > top + 1:
            for o, c in ((0, "c2a68c"), (5, "bfa38f"), (46, "b39887"), (92, "a88673"), (150, "9d7b6c"), (230, "927165")):
                cliff.box(x, top + o + (3 * math.sin(x / 47 + o) if o > 6 else 0), x + 1, g(x) + 2, hexc(c))
pit(1500, 1950, 864)
pit(5080, 5724, 864)
# 地下的后壁，最后画：洞口外面看进去也是暗的
for c in CAVES:
    for x in range(math.ceil(c[0][0]), math.floor(c[-1][0]) + 1):
        if HX <= x < HX + 1440: continue
        y = at(c, x); roof = max(y - 68 + 4 * math.sin(x / 37) + 2 * math.sin(x / 11), g(x))
        for o, k in ((-6, "463337"), (12 + 3 * math.sin(x / 31), "503e41"), (26 + 4 * math.sin(x / 53), "5b4746"), (50 + 3 * math.sin(x / 29), "66514b")): cliff.box(x, roof + o, x + 1, y + 4, hexc(k))
for x in range(DOME[0], DOME[1]):
    y0, y1 = dome(x), at(CAVES[1], x)
    for y in range(round(y0 / 8) * 8 - 8, round(y1) + 4, 8):
        cliff.box(x, y, x + 1, y + 7, lch(.50 if (x + 9 * (y // 8 % 2)) // 18 % 2 else .54, .06, 40)); cliff.box(x, y + 7, x + 1, y + 8, lch(.40, .05, 36))
cliff.box(3979, g(3990), 4002, DOME[2] + 10, hexc("463337"))
ladder(cliff, 3990, g(3990), N["老窑井脚"][1])
for x in (3560, 4180, 4300, 4420, 4540, 4900, 5150):                           # 旧土洞的撑木
    y = at(CAVES[1], x); cliff.box(x, y - 66, x + 6, y, WOOD_D); cliff.box(x - 14, y - 68, x + 20, y - 63, WOOD)

# ---- 上街的大东西：吊水架
upper.box(1790, 640, 1960, 646, WOOD); upper.box(1790, 640, 1960, 642, WOOD_L)
for x in (1900,): upper.box(x, 646, x + 6, g(x), WOOD_D)
upper.box(1822, 596, 1827, 640, WOOD_D); upper.box(1772, 594, 1832, 599, WOOD)
upper.box(1777, 599, 1778, 984, hexc("6c5044")); upper.box(1770, 984, 1785, 996, WOOD); upper.box(1770, 984, 1785, 986, WOOD_L)
ladder(upper, 1812, 640, 1014, (.60, .05, 70))

# ---- 下街的大东西
def deck(p, pts, thick, posts, rail=0):
    for x in posts: p.box(x, at(pts, x), x + 5, g(x) + 2, WOOD_D)
    for x in range(round(pts[0][0]), round(pts[-1][0])):
        y = at(pts, x)
        p.box(x, y, x + 1, y + thick, WOOD_D if x % 14 == 0 else WOOD); p.box(x, y, x + 1, y + 2, WOOD_L)
        if rail: p.box(x, y - rail, x + 1, y - rail + 2, WOOD_D)
    if rail:
        for x in range(round(pts[0][0]) + 20, round(pts[-1][0]), 72): p.box(x, at(pts, x) - rail, x + 3, at(pts, x), WOOD_D)


y = g(330)                                                                     # 飞船
lower.d.ellipse([296 + 100, y - 58 - TOP, 364 + 100, y + 2 - TOP], fill=lch(.70, .03, 170)); lower.d.ellipse([302 + 100, y - 56 - TOP, 350 + 100, y - 10 - TOP], fill=lch(.80, .035, 165))
lower.d.ellipse([318 + 100, y - 42 - TOP, 342 + 100, y - 18 - TOP], fill=lch(.42, .03, 200))
deck(lower, [(700, 842), (920, 842)], 6, (706, 760, 812, 864, 912))
for x, c in ((756, (.72, .07, 25)), (842, (.88, .02, 80)), (906, (.80, .08, 90))): lower.box(x, 778, x + 3, 842, WOOD_D); lower.box(x + 3, 778, x + 28, 793, lch(*c))
lower.box(936, 838, 1048, 845, WOOD); lower.box(936, 838, 1048, 840, WOOD_L); lower.poly([(936, 838), (918, 854), (918, 858), (942, 845)], WOOD_D)
for x in (964, 1020):
    y = g(x); lower.d.ellipse([x - 12 + 100, y - 23 - TOP, x + 12 + 100, y + 1 - TOP], fill=WOOD_D); lower.d.ellipse([x - 8 + 100, y - 19 - TOP, x + 8 + 100, y - 3 - TOP], fill=hexc("c49a84"))
deck(lower, lines["桥西头~桥东头"]["points"], 6, (1572, 1696, 1884), 22)
stairs_on = lambda p, a, b, n: [(p.box(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * (i + .5) / n, a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + .5) / n + 6, hexc("9d7b6c")),
                                p.box(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * (i + .5) / n, a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + .5) / n + 2, hexc("d8c0a6"))) for i in range(n)]
stairs_on(main, (1840, 1015), (1950, 862), 18)
for a, b in zip(SURF, SURF[1:]):
    if a[0] >= 5060 and b[0] <= 5728 and abs(b[1] - a[1]) > 60: stairs_on(main, a, b, round(abs(b[1] - a[1]) / 9))
main.box(1660, g(1700) - 1, 1780, g(1700) + 5, lch(.72, .04, 210)); main.box(1668, g(1700) - 1, 1720, g(1700) + 1, lch(.86, .03, 205))
# 还在烧的那条窑（在后面）、凉了的窑的烟囱
KB = lines["窑背脚~窑背顶"]["points"]
kb = lambda x: at([(3600, KB[0][1] + 196 * (KB[1][1] - KB[0][1]) / (KB[0][0] - KB[1][0])), KB[1]], x) if x <= KB[1][0] else KB[1][1] + (x - KB[1][0]) * (KB[1][1] - KB[0][1]) / (KB[1][0] - KB[0][0])
for x in range(3870, 4470):
    y = kb(x) - 24
    lower.box(x, y, x + 1, g(x) + 2, lch(.60 if x % 62 > 6 else .54, .07, 44)); lower.box(x, y, x + 1, y + 5, lch(.70, .065, 52))
lower.box(4454, 448, 4482, 600, lch(.62, .075, 42)); lower.box(4450, 446, 4486, 453, lch(.72, .065, 50))
lower.box(4408, 498, 4434, 592, lch(.58, .075, 40)); lower.box(4405, 495, 4437, 502, lch(.70, .065, 50))
lower.box(4400, 588, 4442, 618, lch(.66, .065, 48)); lower.box(4400, 588, 4442, 591, lch(.80, .05, 60))
lower.poly([(3590, 764), (3760, 764), (3768, 792), (3582, 792)], sh(TILE["rose"], 0)); lower.box(3588, 764, 3762, 768, sh(TILE["rose"], .09))      # 窑棚
for y in (775, 784): lower.box(3585, y, 3765, y + 1, sh(TILE["rose"], -.06))
for x in (3594, 3676, 3752): lower.box(x, 792, x + 5, g(x) + 2, WOOD_D)
deck(lower, lines["坑西沿~坑东沿"]["points"], 5, (5178, 5342, 5482, 5622))
deck(lower, [(5790, 788), (5898, 788)], 5, (5806, 5868))
for x in (5802, 5880): lower.box(x, 744, x + 4, 788, WOOD_D)
lower.poly([(5786, 752), (5842, 728), (5902, 752), (5898, 758), (5842, 736), (5790, 758)], lch(.76, .07, 82)); lower.poly([(5792, 753), (5842, 732), (5896, 753)], lch(.70, .07, 78))
ladder(lower, 5890, 788, N["瓜棚梯脚"][1])
r = R(8)
for x in (190, 420, 600, 1330, 1440, 5760, 5920):                             # 干草丛
    for k in range(5): lower.poly([(x + k * 4, g(x) + 1), (x + k * 4 + r.randint(-5, 5), g(x) - r.randint(7, 15)), (x + k * 4 + 3, g(x) + 1)], lch(.66, .05, r.choice([96, 88])))
for _ in range(900):                                                           # 碎瓦坡
    x = r.uniform(4590, 5010); y = g(x) + r.triangular(-4, 26, 2)
    main.box(x, y, x + r.randint(4, 9), y + r.randint(2, 4), sh(TILE[r.choice(["red", "rose", "dark", "ochre"])], r.choice([-.04, 0, .06, .12])))
x = 3400
r = R(77)
while x < 3740:                                                                # 下街铺的碎瓦片铺到窑口为止
    w = r.randint(9, 17)
    for k in range(x, min(3740, x + w)): main.box(k, g(k), k + 1, g(k) + 4, lch(r.choice([.80, .80, .80]) - .04 * (w % 3), .045, 66))
    x += w + 1
# 拦路的：西边塌下来的土和大石头，东边码得比人高的草垛
for x in range(-100, 1):
    t = 748 + 7 * math.sin(x / 19) + 2 * math.sin(x / 5) + (max(0, x + 14) ** 1.7) * .9
    for o, c in ((0, "c2a68c"), (5, "a88673"), (34, "9d7b6c"), (74, "8c685d")): lower.box(x, t + o + 3 * math.sin(x / 11 + o), x + 1, 874, hexc(c))
for x, y, w, h in ((-58, 846, 40, 28), (-26, 838, 27, 36), (-92, 850, 30, 24), (-40, 800, 26, 24)): lower.poly([(x, y + h), (x + 3, y + h * .3), (x + w * .35, y), (x + w * .8, y + 3), (x + w, y + h * .5), (x + w, y + h)], hexc("8c7468")); lower.poly([(x + 3, y + h * .3), (x + w * .35, y), (x + w * .8, y + 3), (x + w * .5, y + h * .35)], hexc("b09a86"))
r = R(4)
for row in range(6):
    y1 = 872 - row * 19
    for x in range(6000 + row % 2 * 10 - 10, 6100, 34):
        x0 = max(6000, x)
        lower.box(x0, y1 - 19, x + 33, y1, lch(.74 + r.choice([-.03, 0, .03]), .075, 84)); lower.box(x0, y1 - 19, x + 33, y1 - 17, lch(.84, .06, 88)); lower.box(x0, y1 - 9, x + 33, y1 - 8, lch(.56, .06, 70)); lower.box(x + 32, y1 - 19, x + 33, y1, lch(.60, .06, 72))


# ---- 切成块
def crop(p, rect, ox=-100):
    x, y, w, h = rect
    return p.im.crop((x - ox, y - TOP, x - ox + w, y - TOP + h))


def store(blk, name, im):
    assert set(im.getchannel("A").tobytes()) <= {0, 255}, name
    if name in OFFICIAL[blk]: return
    q = AREAS / blk / (name + ".png"); q.parent.mkdir(parents=True, exist_ok=True); im.save(q)


for blk, names in LAYERS.items():
    x, y, w, h = RECT[blk]
    for n in names:
        if n != "front":
            store(blk, n, crop(dict(cliff=cliff, upper=upper, lower=lower, main=main)[n], RECT[blk])); continue
        fr = Pic(0, 0, round(w * 1.25), h)
        r, base = R(9), dict(sand_zhenxi=452, sand_tukeng=236)[blk]
        for fx in range(80, round(w * 1.25) - 60, 270):
            s = r.randint(20, 40)
            fr.poly([(fx - s, base + 22), (fx - s * .7, base + 8), (fx - s * .1, base), (fx + s * .6, base + 5), (fx + s, base + 22)], lch(.33, .04, 30))
        store(blk, n, fr.im)

# ---------------------------------------------------------------- 房子
STYLE = dict(che=("mu", "ochre", "mu"), pu=("tu", "dark", None), peng=("mu", "rose", None))
bed = lambda p, bx, by, c: (p.box(bx, by - 7, bx + 36, by, WOOD_D), p.box(bx, by - 11, bx + 36, by - 7, c), p.box(bx, by - 13, bx + 9, by - 9, lch(.90, .02, 80)))
for hs, room in zip(houses, D["rooms"]):
    i, (x, y, w, h) = room["id"], room["rect"]
    b, x1 = y + h, x + w
    into(hs["b_id"])
    doors = [room["door"]] + ([room["door2"]] if "door2" in room else [])
    if i == "yao":                                                             # 顺着坡爬上去的窑：底是斜的，顶就是「窑背」那条线
        hs["at"] = [x - 12, 540]
        new = lambda: Pic(x - 12, 540, w + 24, 320)
        body, ins, fw = new(), new(), new()
        top = lambda k: KB[0][1] + (k - KB[0][0]) * (KB[1][1] - KB[0][1]) / (KB[1][0] - KB[0][0]) if k <= KB[1][0] else KB[1][1]
        for k in range(x, x1):
            t = max(top(max(k, KB[0][0])), top(k)) + (max(0, 3800 - k) ** 1.6) * .10
            f = g(k)
            body.box(k, t, k + 1, t + 6, lch(.72 if k % 40 > 3 else .62, .065, 50))
            ins.box(k, t + 5, k + 1, f + 1, lch(.36 + .03 * ((k // 24) % 2), .045, 34)); ins.box(k, f - 2, k + 1, f + 1, lch(.50, .05, 44))
            fw.box(k, t + 5, k + 1, f + 1, lch(.64 if k % 62 > 7 else .57, .072, 42)); fw.box(k, f - 7, k + 1, f + 1, lch(.52, .065, 38))
        for k in range(3850, 4380, 78): fw.box(k, g(k) - 30, k + 8, g(k) - 22, lch(.30, .03, 34))                  # 投柴的小孔
        for d in doors:
            f = g(d["center"])
            fw.poly([(d["x"] - 2, f + 1), (d["x"] - 2, f - 34), (d["center"], f - 46), (d["x"] + d["w"] + 2, f - 34), (d["x"] + d["w"] + 2, f + 1)], lch(.74, .06, 52))
            fw.poly([(d["x"] + 2, f + 1), (d["x"] + 2, f - 30), (d["center"], f - 40), (d["x"] + d["w"] - 2, f - 30), (d["x"] + d["w"] - 2, f + 1)], lch(.26, .03, 34))
        ins.box(3979, g(3990) - 2, 4002, g(3990), lch(.20, .02, 30))
    else:
        wall, tile, up = STYLE[i]
        F, T, U, o, rh = WALL[wall], TILE[tile], WALL[up] if up else None, room["roof"]["overhang"], room["roof"]["h"]
        tp = y - rh - 10
        hs["at"] = [x - 12, tp]
        new = lambda: Pic(x - 12, tp, w + 24, b - tp)
        mid = room["floors"][1]["y"] if len(room["floors"]) > 1 else None
        body, ins, fw = new(), new(), new()
        for k in (x, x1 - 4): body.box(k, y, k + 4, b, WOOD_D if i == "peng" else sh(F, -.06))
        body.poly([(x, y - rh), (x1 - 1, y - rh), (x1 + o - 1, y + 4), (x - o, y + 4)], sh(T, 0))
        r = R(sum(map(ord, i)))
        for k in range(max(3, rh // 6)):
            yy = y - rh + (rh + 4) * (k + 1) / max(3, rh // 6)
            body.box(x - o + 3, yy - 1, x1 + o - 3, yy, sh(T, -.05))
            for _ in range(w // 40): c = r.uniform(x + 2, x1 - 18); body.box(c, yy - 5, c + r.randint(8, 16), yy - 1, sh(T, r.choice([-.03, .035])))
        body.box(x - 2, y - rh, x1 + 2, y - rh + 4, sh(T, .09))
        ins.box(x + 4, y, x1 - 4, b, lch(F[0] - .20, F[1], F[2] - 6))
        for _ in range(12): c, e = r.uniform(x + 6, x1 - 30), r.uniform(y + 8, b - 8); ins.box(c, e, c + r.randint(8, 20), e + r.randint(3, 6), lch(F[0] - .20 + r.choice([-.02, .02]), F[1], F[2] - 6))
        if mid: ins.box(x + 4, mid, x1 - 4, mid + 4, WOOD)
        if i == "che":
            for bx in (1072, 1160, 1198): bed(ins, bx, mid, lch(.70, .06, 60 + bx % 50))
            ins.box(1166, b - 14, 1220, b, lch(.72, .07, 84)); ins.box(1160, b - 30, 1262, b - 27, WOOD)        # 草料、拴牛的横杆
        if i == "pu":
            for bx in (3392, 3486, 3500 - 0): pass
            for bx in (3480,): bed(ins, bx, b, lch(.60, .05, 60)); bed(ins, bx, b - 24, lch(.66, .06, 200)); ins.box(bx, b - 37, bx + 2, b, WOOD_D); ins.box(bx + 34, b - 37, bx + 36, b, WOOD_D)
        for l in room["ladders"]: ladder(ins, l["x"], l["top"], b)
        fw.box(x, y, x1, b, sh(F, 0) if i != "peng" else lch(.72, .06, 80))
        for _ in range(16): c, e = r.uniform(x, x1 - 22), r.uniform(y + 10, b - 12); fw.box(c, e, c + r.randint(6, 20), e + r.randint(3, 8), sh(F, r.choice([-.03, .03])) if i != "peng" else lch(.68, .06, 78))
        if mid: fw.box(x, y, x1, mid, sh(U, .10)); fw.box(x, mid - 2, x1, mid + 2, WOOD_D)
        fw.box(x, b - 6, x1, b, sh(F, -.09))
        for d in doors:
            dx, dw, dh = d["x"], d["w"], d["h"]
            fw.box(dx - 2, b - dh - 2, dx + dw + 2, b, WOOD_D)
            fw.box(dx, b - dh, dx + dw, b, NONE if i == "peng" else lch(.58, .06, 56))
            if i != "peng":
                for k in (1, 2): fw.box(dx + dw * k / 3, b - dh, dx + dw * k / 3 + 1, b, lch(.48, .05, 46))
        if i == "che": fw.box(1148, b - 54, 1258, b, WOOD_D); fw.box(1150, b - 52, 1256, b, NONE)                # 大敞门
        busy = [(d["x"] - 6, d["x"] + d["w"] + 6) for d in doors] + ([(1144, 1262)] if i == "che" else [])
        for s in range(int(x) + 12, int(x1) - 26, 46):
            if i == "peng": break
            if all(s + 24 < p0 or s > p1 for p0, p1 in busy): window(fw, s, b - 44)
            if mid: window(fw, s, y + 18)
    body.save(f"houses/{i}/屋身"); ins.save(f"houses/{i}/室内"); fw.save(f"houses/{i}/前墙")

# ---------------------------------------------------------------- 小物件
ROOMS = {r["id"]: r for r in D["rooms"]}
ZONE = dict(guapeng="roof", under="under")
props = []
for n, p in enumerate(D["props"]):
    blk = next(b["id"] for b in D["blocks"] if p["id"] in b["props"])
    home = p["at"] if p["at"] in ROOMS else ""
    upstairs = home and home != "yao" and abs(p["foot"] - ROOMS[home]["rect"][1] - ROOMS[home]["rect"][3]) > 20
    foot = round(p["foot"] if upstairs else ground(p["x"], p["foot"]))
    into(blk)
    draw_prop(p["kind"], p["w"], p["h"], n + 60).save("props/" + p["id"])
    e = dict(id=p["id"], at=[round(p["x"] - p["w"] / 2), foot - p["h"]], zone="indoor" if home else ZONE.get(p["at"], "street"), carry=p["carry"], b_id=blk)
    if p.get("cargo"): e["cargo"] = p["cargo"]
    if home: e["house"] = home
    if p.get("fade_with"): e["fades"] = p["fade_with"]
    props.append(e)
# 不能变的：焦叔的小床
into("sand_yaopo")
y = round(ground(3640, 854))
q = Pic(0, 0, 44, 9); q.box(0, 0, 44, 4, lch(.70, .05, 60)); q.box(0, 3, 44, 5, WOOD_L); q.box(2, 5, 6, 9, WOOD_D); q.box(38, 5, 42, 9, WOOD_D); q.save("props/焦叔的小床")
props.append(dict(id="焦叔的小床", at=[3617, y - 9], zone="street", carry=False, mimic=False, b_id="sand_yaopo"))

# ---------------------------------------------------------------- 没画出来的人：色块，正式图来了同名文件夹盖掉
def folk(who, note, draw, eye):
    if (ROOT / f"../云/art/characters/{who}/{who}.json").exists(): return      # 那边已经画了，由 tools/pack_sheets.py 拷
    sheet = Image.new("RGBA", (160, 68))
    tops = []
    for k in range(2):
        f = Pic(-36, -64, 80, 68); draw(f, k); sheet.paste(f.im, (80 * k, 0)); tops.append(f.im.getbbox()[1])
    out = ROOT / f"art/patrol/{who}"; out.mkdir(parents=True, exist_ok=True); sheet.save(out / f"{who}.png")
    (out / f"{who}.json").write_text(json.dumps(dict(_comment="tools/taowa_build.py 出的色块占位，等正式图", note=note, frame=[80, 68], anchor=[36, 63], cols=2, count=2, walk=26, run=64,
        anims=dict(idle=dict(frames=[0] * 5 + [1] * 5, loop=True)), eyes=[[36 + eye[0], 63 + eye[1]]] * 2, look=[0, 0], tops=tops), ensure_ascii=False, indent=1))


SKIN = lch(.66, .07, 52)
def diansao(f, k):
    f.poly([(-9, 0), (-7, -22 + k), (7, -22 + k), (9, 0)], lch(.52, .06, 250)); f.box(-7, -34 + k, 7, -20 + k, lch(.66, .08, 40)); f.box(-4, -24 + k, 5, -4, lch(.86, .03, 80))
    f.box(5, -30 + k, 14, -27 + k, SKIN); f.box(-5, -45 + k, 5, -34 + k, SKIN); f.box(-6, -48 + k, 5, -42 + k, lch(.34, .04, 40)); f.box(-9, -46 + k, -5, -40 + k, lch(.34, .04, 40))
def bianshu(f, k):
    f.box(-10, -8, 6, 0, lch(.46, .05, 60)); f.box(3, -6, 14, 0, lch(.46, .05, 60)); f.box(-9, -25 + k, 5, -8, lch(.60, .07, 80)); f.box(4, -20 + k, 13, -17 + k, SKIN)
    f.box(12, -44, 14, -14, WOOD_D); f.box(-6, -35 + k, 4, -25 + k, SKIN); f.box(-12, -38 + k, 10, -35 + k, lch(.76, .07, 84)); f.box(-6, -42 + k, 4, -37 + k, lch(.76, .07, 84))
def jiaoshu(f, k):
    f.box(-10, -17, 6, -9, lch(.40, .03, 60)); f.box(3, -16, 7, 0, lch(.40, .03, 60)); f.box(-9, -34 + k, 4, -16, lch(.54, .06, 40)); f.box(-2, -22 + k, 9, -19 + k, SKIN)
    f.box(-6, -45 + k, 4, -34 + k, SKIN); f.box(-7, -48 + k, 4, -43 + k, lch(.62, .02, 60)); f.box(-2, -38 + k, 5, -34 + k, lch(.62, .02, 60))
folk("sand_diansao", "店嫂：车马店的，色块", diansao, (4, -40)); folk("sand_bianshu", "鞭叔：赶牛车的，坐着，色块", bianshu, (3, -31)); folk("sand_jiaoshu", "焦叔：守窑的，坐在小床上，色块", jiaoshu, (3, -41))

# ---------------------------------------------------------------- walk.json
v2 = lambda p, o: [round(p[0] - o[0], 2), round(p[1] - o[1], 2)]
for blk, (x, y, w, h) in RECT.items():
    o = (x, y)
    mine = lambda ls: [{k: v for k, v in e.items() if k != "b_id"} for e in ls if e["b_id"] == blk]
    ps = [dict(p, points=[v2(q, o) for q in p["points"]]) for p in mine(P)]
    ms = [dict(m, **{k: m[k] - x for k in ("fx", "tx") if k in m}, **({"span": [m["span"][0] - x, m["span"][1] - x]} if "span" in m else {})) for m in mine(moves)]
    used = {p[k] for p in ps + ms for k in "ab"}
    nodes = {k: v2(N[k], o) for k in N if k in used}
    hs = [dict(q, at=v2(q["at"], o), enter=q["enter"] - x, doors=[v2(d, o) for d in q["doors"]], rooms=[[a - x, b - y, c - x, d - y] for a, b, c, d in q["rooms"]]) for q in mine(houses)]
    lay = [dict(name=n, speed=[1.25 if n == "front" else 1, 1], **({"fade_below": FADE[blk]} if n == "front" else {})) for n in LAYERS[blk]]
    book = dict(_comment="tools/taowa_build.py 从 ../云/docs/砂岩星球/陶瓦镇其余部分.json 生成，别手改", size=[w, h], spawn="飞船" if blk == "sand_zhenxi" else "-", wall_h=D["wall_h"], nodes=nodes,
                paths=ps, moves=ms, open_ends=[k for k in sorted(OPEN) if k in nodes], houses=hs, props=[dict(p, at=v2(p["at"], o)) for p in mine(props)],
                exits=[e for e in D["exits"] if e["at"] in nodes], layers=lay)
    (AREAS / blk).mkdir(parents=True, exist_ok=True)
    (AREAS / blk / "walk.json").write_text(json.dumps(book, ensure_ascii=False, indent=1))
    if ps: print(f"{blk}：{len(nodes)} 个地方，{len(ps)} 条路，{len(ms)} 步跳 / 落 / 进出门，{len(hs)} 间屋，{len(book['props'])} 件小物件")
ids = [dict(id="sand_huaishu", at=[0, 0])] + [dict(id=b, at=[r[0] - HX, r[1] - HY]) for b, r in RECT.items()]
print("data/maps/sand.json 的 blocks：", json.dumps(ids, ensure_ascii=False))
