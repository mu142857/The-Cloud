#!/usr/bin/env python3
"""核对商业城的地图数据（不开 Godot）：按 worldmap.gd 的规则拼起来，看每个点走不走得到、台阶梯子两头接没接上、有没有悬空的落脚点、
死胡同的挡墙会不会挡住别的路、画面上脚下是不是真有东西。python3 …/oscar_mall_check.py，有问题返回 1"""
import json, math, sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; M = json.loads((P / "data/maps/oscar_mall.json").read_text()); LIFE = json.loads((P / "data/oscar_mall_life.json").read_text()); ART = P / "art/oscar/mall/blocks"; bad = []
nodes, paths, at = {}, [], {b["id"]: b["at"] for b in M["blocks"]}
W, H = 4800, 1860; pic = {n: Image.new("RGBA", (W, H)) for n in ("main", "near")}
for b, o in at.items():
    w = json.loads((ART / b / "walk.json").read_text())
    for n, p in w["nodes"].items(): nodes[f"{b}/{n}"] = (p[0] + o[0], p[1] + o[1])
    for q in w["paths"]: paths.append((f"{b}/{q['a']}", f"{b}/{q['b']}", q["kind"], [(x + o[0], y + o[1]) for x, y in q["points"]]))
    for n in pic: pic[n].paste(Image.open(ART / b / f"{n}.png"), tuple(o))
for q in M["bridges"]: paths.append((q["a"], q["b"], q["kind"], [tuple(p) for p in q["points"]]))
short = lambda n: n.split("/")[1]
for a, b, k, pts in paths:                                           # 两头对得上点
    for n, p in ((a, pts[0]), (b, pts[-1])):
        if n not in nodes: bad.append(f"路的一头没有这个点：{n}")
        elif math.dist(nodes[n], p) > .5: bad.append(f"{short(a)}~{short(b)} 的头离 {short(n)} 有 {math.dist(nodes[n], p):.0f} 像素")
    if k in ("ladder", "lift"):
        if pts[0][0] != pts[-1][0]: bad.append(f"{short(a)}~{short(b)} 不是竖直的")
        if not any(n in (q[0], q[1]) and q[2] not in ("ladder", "lift") for q in paths for n in (a,)) or not any(b in (q[0], q[1]) and q[2] not in ("ladder", "lift") for q in paths): bad.append(f"{short(a)}~{short(b)} 有一头没有地面")
    else:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            s = math.degrees(math.atan2(abs(y1 - y0), abs(x1 - x0)))
            if s > 70: bad.append(f"{short(a)}~{short(b)} 太陡 {s:.0f}°")
deg = {}
for a, b, k, _ in paths:
    if k not in ("ladder", "lift"):
        for n in (a, b): deg[n] = deg.get(n, 0) + 1
for n in nodes:
    if not deg.get(n): bad.append(f"悬空的点：{short(n)}")
lock = {frozenset((q["a"], q["b"])): q["requires"] for q in M["locks"]}
def reach(start, opened, drop=()):
    seen, todo = {start}, [start]
    while todo:
        n = todo.pop()
        for a, b, k, _ in paths:
            if n not in (a, b) or lock.get(frozenset((a, b))) not in (None, *opened) or frozenset((short(a), short(b))) in drop: continue
            m = b if n == a else a
            if m not in seen: seen.add(m); todo.append(m)
    return seen
home = f"{M['home']}/地铁口"; no = reach(home, ())
for n in nodes:
    if n not in no: bad.append(f"不开捷径走不到：{short(n)}")
for q in M["actions"]:
    if q["at"] not in no: bad.append("捷径的开关自己走不到")
# 环：去掉任意一条路，还走得到的越多越好。桥（去掉就断）只许是尽头的小台子
cut = [(short(a), short(b), len(nodes) - len(reach(home, ("mall_lift",), (frozenset((short(a), short(b))),)))) for a, b, *_ in paths]
E = len(paths); print(f"点 {len(nodes)}，路 {E}（台阶 {sum(p[2] == 'stairs' for p in paths)}、梯子 {sum(p[2] == 'ladder' for p in paths)}、电梯 {sum(p[2] == 'lift' for p in paths)}），独立的环 {E - len(nodes) + 1} 个")
print("断了就过不去的（后面是会丢几个点）：", "、".join(f"{a}~{b} {n}" for a, b, n in cut if n))
def dist(s, t, opened):
    d, todo = {s: 0}, {s}
    while todo:
        n = min(todo, key=d.get); todo.remove(n)
        if n == t: return round(d[n])
        for a, b, k, pts in paths:
            if n in (a, b) and lock.get(frozenset((a, b))) in (None, *opened):
                m = b if n == a else a; v = d[n] + sum(math.dist(p, q) for p, q in zip(pts, pts[1:])) * (1.5 if k == "ladder" else 1)
                if v < d.get(m, 1e9): d[m] = v; todo.add(m)
top = M["actions"][0]["at"]; print(f"上头到地铁口：捷径没开要走 {dist(top, home, ())} 像素，开了 {dist(top, home, ('mall_lift',))}")
# 死胡同的挡墙：照 area.gd 的 _build_geometry，头上有路就只到那条路底下
flat = [p for p in paths if p[2] not in ("ladder", "lift")]
def on(p, x):
    for (x0, y0), (x1, y1) in zip(p[3], p[3][1:]):
        if x0 != x1 and min(x0, x1) <= x <= max(x0, x1): return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
for a, b, k, pts in flat:
    for n, e, q in ((a, pts[0], pts[1]), (b, pts[-1], pts[-2])):
        if deg[n] != 1: continue
        wx = e[0] + math.copysign(6, e[0] - q[0]); hi = 90
        for p in flat:
            y = on(p, wx)
            if y is not None and e[1] - y > 20: hi = min(hi, e[1] - y - 2)
        for p in flat:
            y = on(p, wx)
            if y is not None and y - 44 < e[1] + 4 and y > e[1] - hi: bad.append(f"{short(n)} 外侧的挡墙（x={wx:.0f}，y {e[1] - hi:.0f}～{e[1] + 4}）挡着 {short(p[0])}~{short(p[1])}")
# 画面：脚下 1～8 像素里得有实的东西（main 或 near），隔 6 像素看一处
gaps = {}
for a, b, k, pts in flat:
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(abs(x1 - x0) / 6))
        for i in range(1, n):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            if not any(pic[l].getpixel((min(W - 1, x), min(H - 1, y + d)))[3] for l in pic for d in range(1, 9)): gaps.setdefault((short(a), short(b)), []).append(x)
for (a, b), xs in gaps.items(): bad.append(f"{a}~{b} 脚下是空的：x {xs[0]}～{xs[-1]}（{len(xs)} 处）")
for q in LIFE["people"]["movers"]:                                    # 路人脚下也得是地
    if q[4] < 0: continue
    for x in range(int(q[2]), int(q[3]) + 1, 20):
        if not any(on(p, x) is not None and abs(on(p, x) - q[4]) <= 9 for p in flat): bad.append(f"路人 {q[:5]} 在 x={x} 脚下没有路"); break
for r, x, y, d, ledge in LIFE["people"]["stand"]:
    if ledge:
        if not any(pic["main"].getpixel((x, y + k))[3] for k in range(1, 5)): bad.append(f"敞廊上的人 ({x}, {y}) 脚下是空的")
    elif not any(on(p, x) is not None and abs(on(p, x) - y) <= 10 for p in flat): bad.append(f"站着的人 ({x}, {y}) 脚下没有路")
for x0, x1, y, k, *_ in LIFE["signs"]:
    if not any(on(p, (x0 + x1) / 2) is not None and abs(on(p, (x0 + x1) / 2) - y) < 4 for p in flat): bad.append(f"店名 {k} 那里没有路")
for k, x0, x1, y in [("喷泉前后抬头", *q) for q in LIFE["lookup"]] + [("湿地", *q[:3]) for q in LIFE["wet"]]:
    if not any(on(p, (x0 + x1) / 2) is not None and abs(on(p, (x0 + x1) / 2) - y) < 4 for p in flat): bad.append(f"{k} {x0}～{x1} 那里没有路")
print("\n".join(["有问题："] + bad) if bad else "全对"); sys.exit(bool(bad))
