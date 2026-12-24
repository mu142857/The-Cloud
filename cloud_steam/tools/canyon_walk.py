#!/usr/bin/env python3
"""砂岩星球 5 个区域的 walk.json：读 ../云/art/<区域>/walk.json（只读），在这边的副本里补 / 修，写到 art/areas/<区域>/。
sync_art.sh 会自动调它，所以这几份 walk.json 不要手改，要改就改这里。

- canyon / canyon_slot 旧工程没有 walk.json，地面是公式 ground_y（云/scripts/canyon_test.gd、canyon_slot_test.gd，两边一样），这里采样成折线。
- 另外三个按《PROJECT.md》里「以后给 Codex 的要求」修，每处修改都写了原因。
门不写在这里：砂岩星球的门全在 data/world.json 的 links 里。
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "..", "云", "art")
DST = os.path.join(HERE, "art", "areas")
W = 960


def ground_y(x):
    x %= W
    d = abs((x - 560 + W / 2) % W - W / 2)
    dip = 0.5 * (1 + math.cos(math.pi * d / 120)) if d < 120 else 0.0
    return 228 + 1.5 * math.sin(math.tau * x * 2 / W) + math.sin(math.tau * x * 3 / W + 2) + 5 * dip


def sample(x0, x1, tol=0.2):
    """公式 → 折线：每 4 像素一个点，再去掉偏差不到 tol 像素的点。"""
    pts = [(x, ground_y(x)) for x in list(range(x0, x1, 4)) + [x1]]

    def rdp(p):
        (ax, ay), (bx, by) = p[0], p[-1]
        best, bi = 0.0, 0
        for i in range(1, len(p) - 1):
            e = abs(ay + (by - ay) * (p[i][0] - ax) / (bx - ax) - p[i][1])
            if e > best:
                best, bi = e, i
        return rdp(p[:bi + 1])[:-1] + rdp(p[bi:]) if best > tol else [p[0], p[-1]]
    return [[x, round(y, 2)] for x, y in rdp(pts)]


def path(a, b, kind, pts):
    return {"a": a, "b": b, "kind": kind, "points": pts}


def valley(names, spawn, effects):
    """一片 960 宽的平地：names = [(节点名, x)...]，从左到右。图是左右无缝的，前景走得比镜头快，要循环铺才不露边。"""
    nodes = {n: [x, round(ground_y(x), 2)] for n, x in names}
    paths = [path(a, b, "walk", sample(xa, xb)) for (a, xa), (b, xb) in zip(names, names[1:])]
    speed = {"sky": 0, "ridge": .06, "distant": .11, "far": .18, "midfar": .38, "mid": .62, "main": 1, "front": 1.4}
    layers = [{"name": n, "speed": [s, 0 if n == "sky" else 1], "repeat": n not in ("sky", "main")} for n, s in speed.items()]
    return {"size": [960, 270], "spawn": spawn, "nodes": nodes, "paths": paths, "effects": effects, "layers": layers}


def load(area):
    b = json.load(open(os.path.join(SRC, area, "walk.json"), encoding="utf-8"))
    for k in ("doors", "cameras"):      # 门看 data/world.json；cameras 是出预览图用的
        b.pop(k, None)
    return b


def find(b, a, c):
    return next(p for p in b["paths"] if p["a"] == a and p["b"] == c)


SAND = {"kind": "sand"}


def foldshore():
    b = load("canyon_foldshore")
    n, ps = b["nodes"], b["paths"]
    # 1. 路原来从 bank（x=200，泥滩中间）开始。沿着图上的泥岸往西接到画面边，从狭缝走过来就从左边进来。
    n["west"] = [16, 906]
    ps.insert(0, path("west", "bank", "walk", [[16, 906], [40, 909], [76, 912], [114, 917], [161, 922], n["bank"]]))
    # 2. 石阶原来从 toe 出去 60 像素还贴着主路（只差 6 像素），按 ↑ 也分不开。改从石阶真正的落脚处 stairfoot 分岔。
    n["stairfoot"] = [2262, 869]
    ps.remove(find(b, "alcove", "toe"))
    ps += [path("alcove", "stairfoot", "walk", [n["alcove"], n["stairfoot"]]),
           path("stairfoot", "toe", "walk", [n["stairfoot"], n["toe"]])]
    up = find(b, "toe", "pocket")
    up["a"] = "stairfoot"
    up["points"] = [n["stairfoot"], [2249, 863]] + up["points"][2:]
    # 3. 晾砖台右端原来有一段折回来的「楼梯」，图上那里是空的（走上去像踩空气）。改成走到台子边、跳下去；上来走左边的梯子。
    ps.remove(find(b, "drying", "brick"))
    n["edge"] = [942, 809]
    ps.append(path("drying", "edge", "platform", [n["drying"], n["edge"]]))
    b["open_ends"] = ["edge"]
    # 4. 石阶的三个折返点：两条路都在同一边，另一边是空的，走过头会掉下去。立墙。
    b["fold_walls"] = ["pocket", "lip", "notch"]
    b["effects"] = b.get("effects", []) + [SAND]
    return b


def windstairs():
    b = load("canyon_windstairs")       # 路、梯子都合规，原样用
    b["effects"] = b.get("effects", []) + [SAND]
    return b


BUILD = {
    "canyon": lambda: valley([("west", 24), ("landing", 204), ("bed", 560), ("east", 936)], "landing", [SAND]),
    "canyon_slot": lambda: valley([("west", 24), ("mid", 480), ("east", 936)], "west", [{"kind": "slot_light"}]),
    "canyon_foldshore": foldshore,
    "canyon_windstairs": windstairs,
    "canyon_colorhouse": lambda: load("canyon_colorhouse"),   # 原样用
}

WALL_H = 90     # 死胡同那堵看不见的墙：跳起来 49 高，默认的 44 翻得过去

for area, fn in BUILD.items():
    os.makedirs(os.path.join(DST, area), exist_ok=True)
    with open(os.path.join(DST, area, "walk.json"), "w", encoding="utf-8") as f:
        json.dump({**fn(), "wall_h": WALL_H}, f, ensure_ascii=False, indent=1)
print("canyon walk.json:", ", ".join(BUILD))
