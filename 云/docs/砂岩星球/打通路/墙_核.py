#!/usr/bin/env python3
"""核「每道墙真的挡得住吗」：python3 -B 打通路/墙_核.py（一分钟以内，不开 Godot）。
不信路网上写的「能跳过去」，拿 cloud_steam 现在的地面、挡墙和她的真本事去试：跳 49 像素高、空中一秒最多挪 225、爬梯子、从梯子上蹬出去、按 ↓ 落下去、进屋上楼、坐吊篮、骑粮袋、走路口。
空中不试一条条弧线，算「这一刻她可能在哪一段」（一整段 x），所以只会多算、不会漏算：这里说过不去就是过不去；说过得去的，再去看是不是真的。
1 从飞船出发，一处都没打通，真的走得到哪儿，和 路.py 的路网比。2 每一处单独堵上、别的全通，从两边各试一遍。"""
import functools, json, sys, time
from collections import defaultdict
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import 路
from 路 import N, M, L, G, D, STEAM, fresh, go, WALLS, SHUT
HALF, TALL, JUMP, KICK, GRAV, FALL, FAST, CLIMB_VX, DT, STEP = 5., 40., 310., 186., 980., 460., 225., 90., 1 / 40, 16.
WALL_H = json.loads((STEAM / "art/areas/sand_huaishu/walk.json").read_text()).get("wall_h", 90)
# ---------------------------------------------------------------- 地面、梯子、门、路口，照 area.gd 的 _build_geometry
FL, LD, DOOR, GATE, ENDS, OPEN = [], [], defaultdict(list), [], defaultdict(int), set()
root = {}
def find(n):
    while root.get(n, n) != n: n = root[n]
    return n
K = list(N)
for i, a in enumerate(K):                                     # 两块接缝上的同一个点
    for b in K[i + 1:]:
        if a.split("/")[0] != b.split("/")[0] and abs(N[a][0] - N[b][0]) <= 12 and abs(N[a][1] - N[b][1]) <= 4: root[find(b)] = find(a)
lock = {frozenset((g["a"], g["b"])): g["requires"] for g in G["locks"]}
def add(a, b, kind, pts, req, house, inn):
    if "--补上" in sys.argv and {a, b} == {"sand_tukeng/坑西沿", "sand_tukeng/坑里洞口"}: kind = "walk"      # 第三处建议补的
    req = lock.get(frozenset((a, b)), req); r = {"a": find(a), "b": find(b), "names": (a, b), "kind": kind, "pts": pts, "req": req, "house": house, "inn": inn}
    (LD if kind in ("ladder", "lift") else FL).append(r)
ROOMS, NAME = {}, {}
for b in M["blocks"] + L["blocks"]:
    w, o, n = fresh.walk(b["id"], True), b["at"], b["id"] + "/"
    OPEN |= {find(n + e) for e in w.get("open_ends", [])}
    at = lambda q: (q[0] + o[0], q[1] + o[1])
    for p in w["paths"]:
        if p.get("look") != "old": add(n + p["a"], n + p["b"], p["kind"], [at(q) for q in p["points"]], p.get("requires", ""), n + p["house"] if p.get("house") else "", n + p["closed_in"] if p.get("closed_in") else "")
    for h in w["houses"]:
        ROOMS[n + h["id"]] = [(r[0] + o[0], r[1] + o[1], r[2] + o[0], r[3] + o[1]) for r in h["rooms"]]
        for d in h.get("doors", [[h["enter"], h["rooms"][0][3]]] if "enter" in h else []): DOOR[n + h["id"]].append(at(d))
        NAME[n + h["id"]] = n + h["name"] + "里"
for g in M["bridges"] + L["bridges"]:
    if g.get("look") != "old": add(g["a"], g["b"], g["kind"], [tuple(q) for q in g["points"]] if "points" in g else [N[g["a"]], N[g["b"]]], g.get("requires", ""), "", "")
for g in M["roads"] + G["roads"]:
    req = g.get("requires", ""); door = D["door"]
    if {g["a"], g["b"]} == {door["open_from"], door["shut_from"]}: req = door["flag"]
    req = SHUT.get((g["a"], g["b"])) or SHUT.get((g["b"], g["a"])) or req                # 车马店的小门
    GATE += [(N[g["a"]], N[g["b"]], req), (N[g["b"]], N[g["a"]], req)]
VIEW = {v["name"]: dict(v) for v in M["views"] + L["views"]}; new = json.loads((STEAM / "data/maps/sand_new.json").read_text())
for src in (new["views"], L["view_patch"]):
    for k, v in src.items(): VIEW[k].update(v)
VIEW = [v for v in VIEW.values() if "frame" in v]
deg, lead = defaultdict(int), defaultdict(int)
sg = lambda v: (v > 0) - (v < 0)
for f in FL:
    f["ends"] = [(f["a"], f["pts"][0], sg(f["pts"][1][0] - f["pts"][0][0])), (f["b"], f["pts"][-1], sg(f["pts"][-2][0] - f["pts"][-1][0]))]
    for n, p, s in f["ends"]: deg[n] += 1; lead[n, s] += 1
def y_on(f, x):
    for (x0, y0), (x1, y1) in zip(f["pts"], f["pts"][1:]):
        if min(x0, x1) <= x <= max(x0, x1) and x0 != x1: return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
SEG = defaultdict(list)                                       # 每 64 像素一格：(第几条, x0, y0, x1, y1)
SL = {}                                                       # 每一截和左右两截里最陡的：折角那儿不能从底下钻过去
for i, f in enumerate(FL):
    m = [abs(q[1] - p[1]) / max(abs(q[0] - p[0]), .01) for p, q in zip(f["pts"], f["pts"][1:])]
    for j, (p, q) in enumerate(zip(f["pts"], f["pts"][1:])):
        if abs(p[0] - q[0]) < .01: continue
        (x0, y0), (x1, y1) = sorted((p, q)); SL[i, x0] = min(4, max(m[max(j - 1, 0):j + 2]))
        for c in range(int(x0 // 64), int(x1 // 64) + 1): SEG[c].append((i, x0, y0, x1, y1))
def headroom(x, y, most):
    for i, x0, y0, x1, y1 in SEG[int(x // 64)]:
        if FL[i]["house"] == "" and x0 <= x <= x1 and (g := y - (y0 + (y1 - y0) * (x - x0) / (x1 - x0))) > 20: most = min(most, g - 2)
    return most
BAR = defaultdict(list)                                       # 挡墙：(x0, y0, x1, y1, 打通了哪处就没有, 哪栋屋里才有)
def bar(x0, y0, x1, y1, req="", house=""):
    for c in range(int(x0 // 64), int(x1 // 64) + 1): BAR[c].append((x0, y0, x1, y1, req, house))
for f in FL:
    for n, (x, y), s in f["ends"]:
        if f["req"] and not f["req"] == "ji_scale_gone" and lead[n, s] <= 1: bar(x + s * 6, y - WALL_H, x + s * 6, y + 4, f["req"])
        if deg[n] == 1 and n not in OPEN and s:
            wx = x - s * 6; h = 56 if f["house"] else headroom(wx, y, WALL_H); bar(wx, y - h, wx, y + 4, "", f["house"])
for flag, x0, y0, x1, y1 in WALLS: bar(x0, y0, x1, y1, flag)
R = {"lift": (json.loads((STEAM / "data/lift.json").read_text())["places"]["凉沟码头"], L["gou"]["at"]), "sack": json.loads((STEAM / "data/sack.json").read_text())}
q, o = R["lift"]; LIFT = (q["x"] + o[0], q["floor"] + o[1], q["floor"] + q["long"] + o[1]); SACK = (R["sack"]["feel"]["pulley"][0], R["sack"]["feel"]["top"], R["sack"]["feel"]["low"])
@functools.lru_cache(None)
def room_(x, y):
    p = (x, y); best, k = None, 0
    for i, v in enumerate(VIEW):
        x, y, w, h = v["rect"]; dx, dy = max(x - p[0], 0, p[0] - x - w), max(y - p[1], 0, p[1] - y - h)
        s = lambda t: (t := max(0, min(1, t))) * t * (3 - 2 * t)
        if (m := s(1 - dx / 240) * s(1 - dy / 90)) > k: best, k = i, m
    return best
def room(p):
    k = room_(round(p[0] / 8) * 8, round(p[1] / 8) * 8); return VIEW[k] if k is not None else None
def low(p):
    v = room(p); return 1e9 if v is None else min(v["rect"][1] + v["rect"][3], v["frame"][1] + v["frame"][3]) + 80
# ---------------------------------------------------------------- 空中：一段段 x 一起往前推
def fly(x0, x1, y, vy, vmax, have, house, skip, hit, box=None):
    """从 x0～x1、高 y 起，速度 vy。hit(第几条, 从哪到哪) 落地；hit("梯", l, y) 抓住梯子。skip = 头一下让开的那条"""
    I, bottom, was, top = [(x0, x1)], low(((x0 + x1) / 2, y)), room(((x0 + x1) / 2, y)), y
    for k in range(400):
        vy = min(vy + GRAV * DT, FALL); y_, y = y, y + vy * DT; top = min(top, y); J = []
        for a, b in I:
            na, nb, parts = a - vmax * DT, b + vmax * DT, []
            if box: na, nb = max(na, box[0]), min(nb, box[2])
            for c in range(int((na - 8) // 64), int((nb + 8) // 64) + 1):
                for wx0, wy0, wx1, wy1, req, hs in BAR.get(c, ()):
                    if req and req in have or hs and hs != house or y <= wy0 or y - TALL >= wy1: continue
                    l, r = wx0 - HALF, wx1 + HALF
                    if a >= r - .01: na = max(na, r)
                    elif b <= l + .01: nb = min(nb, l)
                    else: parts.append((l, r))
            now = [(na, nb)]
            for l, r in parts: now = [s for u, v in now for s in ((u, min(v, l)), (max(u, r), v)) if s[1] >= s[0]]
            J += now
        J.sort(); I = []
        for a, b in J:
            if I and a <= I[-1][1] + .01: I[-1] = (I[-1][0], max(b, I[-1][1]))
            else: I.append((a, b))
        for l in {id(l): l for a, b in I for c in range(int(a // 64), int(b // 64) + 1) for l in NEARL.get(c, ())}.values():      # 梯子：碰到就抓得住，抓不抓两样都算
            if l["req"] and l["req"] not in have or l["house"] not in ("", house): continue
            (tx, ty), (bx, by) = l["top"], l["bot"]
            if ty - 3 <= y <= by + 3 and any(a - 7 <= lx(l, y) <= b + 7 for a, b in I): hit("梯", l, y)
        if True:                                              # 往上的时候也要看：横着撞进坡里不算穿过去
            J = []
            for a, b in I:
                left = [(a, b)]
                for i, sx0, sy0, sx1, sy1 in {s for c in range(int(a // 64), int(b // 64) + 1) for s in SEG.get(c, ())}:
                    f, y0 = FL[i], y_
                    if f["req"] and f["req"] not in have or f["house"] not in ("", house) or f["inn"] and f["inn"] == house or i == skip and y < top + 24: continue
                    m = (sy1 - sy0) / (sx1 - sx0); tol = vmax * DT * (SL[i, sx0] if vy > 0 else abs(m)) + 1.01; nxt = []
                    if vy <= 0 and abs(m) < .02: continue
                    if vy <= 0: y0, tol = y, tol - 1.01
                    for u, v in left:
                        p, r = max(u, sx0), min(v, sx1)
                        if p > r: nxt.append((u, v)); continue
                        if abs(m) < 1e-6: lo, hi = (p, r) if y0 - tol <= sy0 <= y else (1, 0)
                        else:
                            e, g = sorted(((y0 - tol - sy0) / m + sx0, (y - sy0) / m + sx0)); lo, hi = max(p, e), min(r, g)
                        if lo > hi: nxt.append((u, v)); continue
                        hit(i, lo, hi); nxt += [s for s in ((u, lo - .01), (hi + .01, v)) if s[1] > s[0]]
                    left = nxt
                J += left
            I = J
        I = [s for s in I if s[1] - s[0] >= 0]
        if not I: return
        if y > bottom:                                         # 低过这间房的底、又没进别的房：放回原处
            I = [s for s in I if (v := room((sum(s) / 2, y))) is not None and v is not was]
            if not I: return
def lx(l, y):
    for (x0, y0), (x1, y1) in zip(l["pts"], l["pts"][1:]):
        if min(y0, y1) <= y <= max(y0, y1) and y0 != y1: return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    return l["pts"][0][0]
NEARL = defaultdict(list)
for l in LD:
    xs = [p[0] for p in l["pts"]]
    for c in range(int((min(xs) - 16) // 64), int((max(xs) + 16) // 64) + 1): NEARL[c].append(l)
for l in LD: l["top"], l["bot"] = min(l["pts"], key=lambda p: p[1]), max(l["pts"], key=lambda p: p[1])
AT = defaultdict(list)
for i, f in enumerate(FL):
    for e, (n, p, s) in enumerate(f["ends"]): AT[n].append((i, p[0]))
for l in LD: AT[l["a"]].append((l, l["pts"][0][1])); AT[l["b"]].append((l, l["pts"][-1][1]))
def blocked(x, y, have, house):
    for wx0, wy0, wx1, wy1, req, hs in BAR.get(int(x // 64), []) + BAR.get(int((x + 6) // 64), []) + BAR.get(int((x - 6) // 64), []):
        if not (req and req in have or hs and hs != house or y - 1 <= wy0 or y - TALL >= wy1) and wx0 - HALF < x < wx1 + HALF: return True
    return False
def under(x, y, have, house):
    """按 ↓ 落不落得下去：底下得真有一层开着的地（area.gd 的 floor_below）"""
    most = low((x, y))
    return any(x0 <= x + d <= x1 and y + 14 < y0 + (y1 - y0) * (x + d - x0) / (x1 - x0) <= most for d in (-STEP / 2, 0, STEP / 2) for i, x0, y0, x1, y1 in SEG.get(int((x + d) // 64), ()) if not (FL[i]["req"] and FL[i]["req"] not in have) and FL[i]["house"] in ("", house))
def spread(start, have, box=None, only=None):
    """从 start（点的名字）出发，真走得到的点。box = 只在这一片里试。返回 {点}, 从哪儿来的"""
    have, seen, todo, got, frm = set(have), set(), [], set(), {}
    def put(i, x, house, src):
        f = FL[i]; a, b = min(f["pts"])[0], max(f["pts"])[0]; k = round((min(max(x, a), b) - a) / STEP)
        x = min(a + k * STEP, b)
        if box and not (box[0] <= x <= box[2] and box[1] <= y_on(f, x) <= box[3]): return
        if (i, k, house) not in seen and not blocked(x, y_on(f, x), have, house): seen.add((i, k, house)); frm[i, k, house] = src; todo.append((i, k, x, house))
    def climb(l, house, src):
        if l["req"] and l["req"] not in have or ("梯", id(l), house) in seen: return
        if box and not (box[0] <= l["top"][0] <= box[2] and l["bot"][1] >= box[1] and l["top"][1] <= box[3]): return
        seen.add(("梯", id(l), house)); frm["梯", id(l), house] = src; todo.append(("梯", l, 0, house))
    def node(n, house, src):
        got.add(n)
        for w, v in AT[n]:
            if isinstance(w, dict):
                if w["house"] in ("", house): climb(w, house, src)
            elif FL[w]["house"] in ("", house) and not (FL[w]["req"] and FL[w]["req"] not in have) and not (FL[w]["inn"] and FL[w]["inn"] == house): put(w, v, house, src)
    def land(src, house):
        def hit(i, a, b=0, c=0):
            if i == "梯": climb(a, house, src); return
            u = a
            while u < b: put(i, u, house, src); u += STEP
            put(i, b, house, src)
        return hit
    node(find(start), "", None)
    while todo:
        i, k, x, house = todo.pop()
        if i == "梯":
            l = k; me = ("梯", id(l), house); node(l["a"], house, me); node(l["b"], house, me); y = l["top"][1]
            while y <= l["bot"][1]:                           # 半腰松手蹬出去
                if not blocked(lx(l, y), y, have, house): fly(lx(l, y), lx(l, y), y, -KICK, FAST, have, house, None, land(me, house), box)
                y += 16
            continue
        f = FL[i]; y = y_on(f, x); me = (i, k, house); a, b = min(f["pts"])[0], max(f["pts"])[0]
        if house and not any(r[0] <= x <= r[2] and r[1] - 8 <= y <= r[3] + 8 for r in ROOMS[house]): put(i, x, "", me); continue      # 走出屋子就不算在屋里了
        for d in (-1, 1):                                     # 往两边走，走到墙为止；走到头就到了那个点
            nx = min(max(x + d * STEP, a), b)
            if nx == x: continue
            if not any(blocked(x + (nx - x) * t / 8, y_on(f, x + (nx - x) * t / 8), have, house) for t in range(1, 9)): put(i, nx, house, me)
        for n, p, s in f["ends"]:
            if abs(p[0] - x) < STEP / 2 + .1 and not blocked(p[0], p[1], have, house):
                node(n, house, me)
                if n in OPEN and deg[n] == 1: fly(p[0] - s, p[0] - s, p[1], 0, FAST, have, house, i, land(me, house), box)
        for l in NEARL.get(int(x // 64), ()):
            if l["house"] in ("", house) and l["top"][1] - 3 <= y <= l["bot"][1] + 3 and abs(lx(l, y) - x) <= 7 + STEP / 2: climb(l, house, me)
        for h, ds in DOOR.items():
            if any(abs(d[0] - x) <= 12 + STEP / 2 and abs(d[1] - y) < 7 for d in ds): put(i, x, "" if house == h else h, me); got.add(NAME[h])
        for h, rs in ROOMS.items():                            # 没有门的：走进去就算在屋里
            if not DOOR[h] and house != h and any(r[0] <= x <= r[2] and r[1] <= y <= r[3] + 8 for r in rs): put(i, x, h, me); got.add(NAME[h])
        for p, t, req in GATE:
            if abs(p[0] - x) <= 12 + STEP / 2 and abs(p[1] - y) < 7 and (not req or req in have):
                for n in N:
                    if N[n] == t: node(find(n), "", me)
        u, v = max(a, x - STEP / 2), min(b, x + STEP / 2)     # 起跳的地方也是一小段，步子粗了不会漏
        while u < x and any(blocked(u + (x - u) * t / 4, y, have, house) for t in range(4)): u = min(u + 2, x)
        while v > x and any(blocked(v + (x - v) * t / 4, y, have, house) for t in range(4)): v = max(v - 2, x)
        yy = min(y, y_on(f, u), y_on(f, v))
        fly(u, v, yy, -JUMP, FAST, have, house, None, land(me, house), box)
        if f["kind"] in ("platform", "stairs") and under(x, y, have, house): fly(u, v, yy + 2, 0, FAST, have, house, i, land(me, house), box)
        for who, (px, t, b_) in (("吊篮", LIFT), ("粮袋", SACK)):
            if who == "吊篮" and "pump_gone" not in have: continue                    # 12-25 定的：大喝水的清掉，吊篮才动
            if abs(px - x) < 60 and t - 60 <= y <= b_ + 60 and (who, 0, "") not in seen and not (box and not box[0] <= px <= box[2]):
                seen.add((who, 0, "")); frm[who, 0, ""] = me; u = t
                while u <= b_: fly(px, px, u, -JUMP, FAST, have, "", None, land((who, 0, ""), ""), box); u += 16
    return got, frm
def trail(frm, n, many=14):
    """怎么到的：倒着找回去"""
    ks = [k for k in frm if k[0] not in ("梯", "吊篮", "粮袋") and find(n) in (FL[k[0]]["a"], FL[k[0]]["b"]) and any(find(n) == m and abs(p[0] - min(min(FL[k[0]]["pts"])[0] + k[1] * STEP, max(FL[k[0]]["pts"])[0])) < 5 for m, p, s in FL[k[0]]["ends"])]
    out, k = [], ks[0] if ks else None
    while k:
        if k[0] == "梯": w = "梯 " + next("/".join(l["names"][0].split("/")) for l in LD if id(l) == k[1])
        elif isinstance(k[0], str): w = k[0]
        else:
            f = FL[k[0]]; x = min(min(f["pts"])[0] + k[1] * STEP, max(f["pts"])[0]); w = f"{f['names'][0]}～{f['names'][1]}{'（屋里）' if k[2] else ''} ({x:.0f},{y_on(f, x):.0f})"
        if not out or w.split(" (")[0] != out[-1].split(" (")[0]: out.append(w)
        k = frm[k]
    return out[:many]
MEND = [(6440, -1200, 6440, -145, ""), (4790, -1452, 4806, -1184, "pump_gone")]      # 等人补的两处，--补上 = 当成已经补好了再查一遍，看补得对不对
KNOWN = {"goods_lift": "捷径，不是关口：活板三旁边的梯子本来就绕得过去", "stable_door": "捷径，不是关口：短井、沟里、大台阶本来就绕得过去", "wet_ladder": "湿墙先打通了才跳得上去，那时候本来就上得去，不算抄近路"}      # 看过了、不用补的。别的再漏照样报
BENCH = "长凳"                                              # 长凳和台子一样站得上去，从那儿再去不了别处
if __name__ == "__main__":
    t = time.time(); SHIP = "sand_zhenxi/飞船"; every = {find(n) for n in N}; bad = []; ALL = set(SHUT.values()) | {"lg_sluice", "wet_wall"}
    if "--补上" in sys.argv: [bar(*q) for q in MEND]
    for who, a in (("从飞船出发", SHIP), ("从大秤东边出发", "sand_ji_s1/桥头岔")):
        real, frm = spread(a, ()); net = {find(n) for n in go(a, set(), SHUT)}; more = sorted(real - net); first = defaultdict(list)
        print(f"一处都没打通，{who}：真的走得到 {len(real)}/{len(every)} 个点（接缝上两个算一个），路网说 {len(net)}"); bad += [who + "有漏洞"] * any(BENCH not in n for n in more)
        for n in more:                                        # 每一个倒着找回去，第一次跑到圈外是哪一步
            w = trail(frm, n, 9999)[::-1]
            for u, v in zip(w, w[1:]):
                if any("/" in q and find(q) not in net for q in v.replace("（屋里）", "").split(" (")[0].replace("梯 ", "").split("～")): first[u, v].append(n); break
        for (u, v), ns in sorted(first.items(), key=lambda q: -len(q[1])): print(f"  {'知道的，长凳站得上去' if all(BENCH in n for n in ns) else '漏'}：{u} → {v}，从这儿又走得到 {len(ns)} 个点")
        less = [n for n in net - real if not n.endswith("后门里") and not blocked(*N[n], (), "")]; print("  路网说走得到、这里走不到的：", "、".join(sorted(less)) or "没有")
    print("单独堵一处、别的全通，只在它跟前试（左右 300、上下 260）：")
    for flag in dict.fromkeys(SHUT.values()):
        cut = [c for c, f in SHUT.items() if f == flag]; P = [N[n] for c in cut for n in c]; hole = {}
        box = (min(p[0] for p in P) - 300, min(p[1] for p in P) - 260, max(p[0] for p in P) + 300, max(p[1] for p in P) + 260); near = lambda n: box[0] <= N[n][0] <= box[2] and box[1] <= N[n][1] <= box[3]
        far = {(a, b): "远" for a in N for b, *_ in 路.E.get(a, []) if not (near(a) and near(b))}; have = ALL - {flag}
        for a, b in cut:
            for p, q in ((a, b), (b, a)):
                if blocked(*N[p], have, "") or p.endswith("残骸顶左") or q.endswith("残骸顶左"): continue
                real, frm = spread(p, have, box)
                if find(q) in real and q not in go(p, have, SHUT | far): hole[p, q] = " ← ".join(trail(frm, q, 6))
        print(f"  {flag}：" + ("两边都过不去" if not hole else "知道的，" + KNOWN[flag] if flag in KNOWN else "")); bad += [f"{flag} {p}→{q}" for p, q in hole if flag not in KNOWN]
        for (p, q), w in hole.items(): print(f"    {'绕得过去' if flag in KNOWN else '漏'}：{p} → {q}｜{w}")
    print(f"{time.time() - t:.0f} 秒。" + ("一处漏洞都没有" if not bad else "没过：" + "、".join(bad))); sys.exit(bool(bad))
