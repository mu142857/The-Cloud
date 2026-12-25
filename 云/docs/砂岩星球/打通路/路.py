"""五片已经能走的地方（陶瓦镇、赶集路、集市、暗渠、凉沟）连成一张图，读 cloud_steam 现在的数据，只读。
N 点 → 镇坐标；E 点 → [(到哪, 几秒, 原来就要的 flag)]；go(从哪, 打通了哪些, 堵着的 {(a, b): 哪一处})。"""
import heapq, json, sys
from pathlib import Path
STEAM = Path(__file__).resolve().parents[4] / "cloud_steam"; RUN, CLIMB = 150., 72.
sys.path.insert(0, str(STEAM / "tools"))
import fresh
M = json.loads((STEAM / "data/maps/sand.json").read_text()); L = json.loads((STEAM / "data/maps/sand_lg.json").read_text())
N, E = {}, {}
def one(a, b, c, tag=""): E.setdefault(a, []).append((b, c, tag))
def edge(a, b, c, tag=""): one(a, b, c, tag); one(b, a, c, tag)
long = lambda p, k: sum(((q[0] - r[0]) ** 2 + (q[1] - r[1]) ** 2) ** .5 for q, r in zip(p, p[1:])) / (CLIMB if k == "ladder" else RUN)
moves = []
for b in M["blocks"] + L["blocks"]:
    w = fresh.walk(b["id"], True); o = b["at"]; n = b["id"] + "/"
    for k, v in w["nodes"].items(): N[n + k] = (v[0] + o[0], v[1] + o[1])
    for p in w["paths"]:
        if p.get("look") != "old": edge(n + p["a"], n + p["b"], long(p["points"], p["kind"]), p.get("requires", ""))
    moves += [(n, m) for m in w.get("moves", []) if m.get("look") != "old"]
for n, m in moves:
    a, b = (x if "/" in x else n + x for x in (m["a"], m["b"]))
    if a in N and b in N: one(a, b, .7, m.get("requires", ""))
for g in M["bridges"] + L["bridges"]:
    if g.get("look") != "old": edge(g["a"], g["b"], long([N[g["a"]], N[g["b"]]], g["kind"]), g.get("requires", ""))
for g in M["roads"]: edge(g["a"], g["b"], 1.5)
K = list(N)
for i, a in enumerate(K):
    for b in K[i + 1:]:
        if a.split("/")[0] != b.split("/")[0] and abs(N[a][0] - N[b][0]) <= 12 and abs(N[a][1] - N[b][1]) <= 4: edge(a, b, .05)
# 吊篮：一直自己上上下下，码头和鼓楼顶两头都能坐，不用打通（cloud_steam/scripts/lift.gd）。13 秒 = 路上，等它来的几秒没算
edge("sand_lg_di/码头东头", "sand_ji_s3/鼓楼筐口", 13)
# 游戏里堵着的九处和多出来的路口（坑壁上的湿印子）：cloud_steam/tools/locks_make.py 出的
G = json.loads((STEAM / "data/maps/sand_locks.json").read_text()); D = json.loads((STEAM / "data/drone.json").read_text())
for g in G["roads"]: edge(g["a"], g["b"], 1.5, g.get("requires", ""))
def go(start, have, cut={}):
    d, q = {start: 0.}, [(0., start)]
    while q:
        c, n = heapq.heappop(q)
        if c > d[n]: continue
        for m, w, tag in E.get(n, []):
            t = cut.get((n, m)) or cut.get((m, n))
            if tag and tag not in have or t and t not in have: continue
            if c + w < d.get(m, 1e9): d[m] = c + w; heapq.heappush(q, (d[m], m))
    return d
