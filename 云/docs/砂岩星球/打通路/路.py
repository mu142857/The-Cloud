"""五片已经能走的地方（陶瓦镇、赶集路、集市、暗渠、凉沟）连成一张图，读 cloud_steam 现在的数据，只读。
N 点 → 镇坐标；E 点 → [(到哪, 几秒, 原来就要的 flag)]；go(从哪, 打通了哪些, 堵着的 {(a, b): 哪一处})。"""
import heapq, json, sys
from pathlib import Path
STEAM = Path(__file__).resolve().parents[4] / "cloud_steam"; RUN, CLIMB = 150., 72.
sys.path.insert(0, str(STEAM / "tools"))
import fresh
M = json.loads((STEAM / "data/maps/sand.json").read_text()); L = json.loads((STEAM / "data/maps/sand_lg.json").read_text())
N, E, LINES = {}, {}, []                # LINES 每条路真正的折线，看墙挡不挡
def one(a, b, c, tag=""): E.setdefault(a, []).append((b, c, tag))
def edge(a, b, c, tag=""): one(a, b, c, tag); one(b, a, c, tag)
long = lambda p, k: sum(((q[0] - r[0]) ** 2 + (q[1] - r[1]) ** 2) ** .5 for q, r in zip(p, p[1:])) / (CLIMB if k == "ladder" else RUN)
moves = []
for b in M["blocks"] + L["blocks"]:
    w = fresh.walk(b["id"], True); o = b["at"]; n = b["id"] + "/"
    for k, v in w["nodes"].items(): N[n + k] = (v[0] + o[0], v[1] + o[1])
    for p in w["paths"]:
        if p.get("look") != "old": edge(n + p["a"], n + p["b"], long(p["points"], p["kind"]), p.get("requires", "")); LINES.append((n + p["a"], n + p["b"], [(q[0] + o[0], q[1] + o[1]) for q in p["points"]], 0))
    moves += [(n, m) for m in w.get("moves", []) if m.get("look") != "old"]
for n, m in moves:                      # 跳、落：最少 0.7 秒；两头离得远的，落地以后还要跑过去
    a, b = (x if "/" in x else n + x for x in (m["a"], m["b"]))
    if a in N and b in N: one(a, b, max(.7, abs(N[a][0] - N[b][0]) / RUN), m.get("requires", "")); LINES.append((a, b, [N[a], N[b]], 5))
for g in M["bridges"] + L["bridges"]:
    if g.get("look") != "old": edge(g["a"], g["b"], long([N[g["a"]], N[g["b"]]], g["kind"]), g.get("requires", "")); LINES.append((g["a"], g["b"], g.get("points", [N[g["a"]], N[g["b"]]]), 0))
for g in M["roads"]: edge(g["a"], g["b"], 1.5)
K = list(N)
for i, a in enumerate(K):
    for b in K[i + 1:]:
        if a.split("/")[0] != b.split("/")[0] and abs(N[a][0] - N[b][0]) <= 12 and abs(N[a][1] - N[b][1]) <= 4: edge(a, b, .05)
# 吊篮：码头和鼓楼顶两头都能坐（cloud_steam/scripts/lift.gd）。12-25 定的：大喝水的清掉它才动，写在 lift.json 的 needs，删掉那一行就退回去，这里跟着变。13 秒 = 路上，等它来的几秒没算
edge("sand_lg_di/码头东头", "sand_ji_s3/鼓楼筐口", 13, json.loads((STEAM / "data/lift.json").read_text())["places"]["凉沟码头"].get("needs", ""))
# 游戏里堵着的九处和多出来的路口（坑壁上的湿印子）：cloud_steam/tools/locks_make.py 出的
G = json.loads((STEAM / "data/maps/sand_locks.json").read_text()); D = json.loads((STEAM / "data/drone.json").read_text())
for g in G["roads"]: edge(g["a"], g["b"], 1.5, g.get("requires", ""))
# 游戏里真有的墙。凡是 data/*.json 顶上又写了 flag 又写了 walls（好几堵）或者 wall（一堵）的都算：大喝水的 drinker.json、大耳朵 big_ear.json；写了 at 的是沟坐标，加上去才是镇坐标。再加大秤那一堵
# 写了 after 的（坡顶那只飞碟 lid.json）不是从头就在：after 那台清了它才来，单独记在 LATER，go() 自己会看；on 是 false 就当没有，命令行加 --盖子 当它开着
WALLS = [(D["scale"]["flag"], *D["scale"]["wall"])]; LATE, LATER = [], {}
for f in sorted((STEAM / "data").glob("*.json")):
    if '"wall' not in (t := f.read_text()) or not isinstance(top := json.loads(t), dict): continue
    for q in [top] + [i for i in top.get("list", []) if isinstance(i, dict)]:                # drones.json 那种一串的，每一只自己写 flag 和 wall 也认
        if "flag" not in q or not ("wall" in q or "walls" in q): continue
        if "after" in q:
            if q.get("on", True) or "--盖子" in sys.argv: LATE += [(q["after"], q["flag"], *w) for w in q.get("walls", []) + ([q["wall"]] if "wall" in q else [])]
            continue
        X, Y = q["at"] if isinstance(q.get("at"), list) else (0, 0); WALLS += [(q["flag"], w[0] + X, w[1] + Y, w[2] + X, w[3] + Y) for w in q.get("walls", []) + ([q["wall"]] if "wall" in q else [])]
def hits(p, q, w, half):
    """从 p 走到 q，身子（高 40）会不会给这堵墙挡住。half：跳过去的要站得下半个身子"""
    x0, y0, x1, y1 = w; a, b = 0., 1.
    for s, d, lo, hi in ((p[0], q[0] - p[0], x0 - half, x1 + half), (p[1], q[1] - p[1], y0, y1 + 40)):
        if abs(d) < 1e-9:
            if not lo < s < hi: return False
        else: u, v = sorted(((lo - s) / d, (hi - s) / d)); a, b = max(a, u), min(b, v)
    return a < b
# 游戏里现在堵着的每一条：(a, b) → 要打通哪一处。sand_locks.json 的、水窖后门、墙挡住的
SHUT = {(g["a"], g["b"]): g["requires"] for g in G["locks"]} | {(D["door"]["open_from"], D["door"]["shut_from"]): D["door"]["flag"]}
if (DOOR4 := STEAM / "data/stable_door.json").exists(): DOOR4 = json.loads(DOOR4.read_text()); SHUT[DOOR4["shut_from"], DOOR4["open_from"]] = DOOR4["flag"]      # 车马店的小门
for a, b, pts, half in LINES:
    for flag, *w in WALLS:
        if any(hits(p, q, w, half) for p, q in zip(pts, pts[1:])): SHUT[a, b] = flag
    for after, flag, *w in LATE:
        if any(hits(p, q, w, half) for p, q in zip(pts, pts[1:])): LATER[a, b] = after, flag
if LATER: one("sand_yaopo/烟囱脚右", "sand_yaopo/坡顶", .7)      # 高 22 的小台子，右头没墙，走出去就落地。走路图里只写了左边那条落法，烟一堵就像下不来
def late(a, b, have):
    """这条路这会儿给后来的那只堵着吗"""
    k = LATER.get((a, b)) or LATER.get((b, a)); return bool(k) and k[0] in have and k[1] not in have
def go(start, have, cut={}):
    d, q = {start: 0.}, [(0., start)]
    while q:
        c, n = heapq.heappop(q)
        if c > d[n]: continue
        for m, w, tag in E.get(n, []):
            t = cut.get((n, m)) or cut.get((m, n))
            if tag and tag not in have or t and t not in have or late(n, m, have): continue
            if c + w < d.get(m, 1e9): d[m] = c + w; heapq.heappush(q, (d[m], m))
    return d
