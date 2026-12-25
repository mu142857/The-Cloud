#!/usr/bin/env python3
"""核「一碗热面」（玩法_加厚五件.md 第二件）：python3 -B 打通路/热面_核.py。读 cloud_steam 现在的地图，不开 Godot。
从面铺门口端到咚伯跟前：每一段他在哪、走哪条、几个岔口、几处灯、三种人各要几秒，热的时限定多少。端着不能快跑，按 150 算。"""
import heapq, json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
from 路 import N, E, SHUT, STEAM, RUN
CUT = {tuple(c): l["id"] for l in json.loads((H / "打通路.json").read_text())["locks"] for c in l["cut"]}; ALL = {l["id"] for l in json.loads((H / "打通路.json").read_text())["locks"]}
HOT, WARM = 90, 140                                                                        # 热到几秒、温到几秒
SC, PU, EAR, DR = "ji_scale_gone", "pump_gone", "ear_gone", "gj_drone_down"
def open_(n, m, tag, have): return all(not x or x in have for x in (tag, CUT.get((n, m)) or CUT.get((m, n)), SHUT.get((n, m)) or SHUT.get((m, n))))
def dij(s, have, back=False):
    G = {}
    for a in E:
        for b, w, t in E[a]:
            if open_(a, b, t, have): G.setdefault(b if back else a, []).append((a if back else b, w))
    d, q, p = {s: 0.}, [(0., s)], {}
    while q:
        c, n = heapq.heappop(q)
        if c > d[n]: continue
        for m, w in G.get(n, []):
            if c + w < d.get(m, 1e9): d[m] = c + w; p[m] = n; heapq.heappush(q, (d[m], m))
    return d, p, G
# 西街飞碟：从 6250 走到 7430，照不满就算没抓住，最快几秒。每个相位都算
W = next(d for d in json.loads((STEAM / "data/drones.json").read_text())["list"] if d["id"] == "西街的飞碟"); S = json.loads((STEAM / "data/drone.json").read_text())["drone"]
def fly(t, a, b, sp, h):
    leg = (b - a) / sp; t %= 2 * (leg + h); return b - sp * t if t < leg else a if t < leg + h else a + sp * (t - leg - h) if t < 2 * leg + h else b
def cross(a, b, h, x0=6250, x1=7430, st=6, sp=75.):
    """（平均多等, 最多多等）"""
    dt = st / RUN; P = 2 * ((b - a) / sp + h); L = S["light_w"] / 2; cov = W["cover"][0]; n = (x1 - x0) // st; r = []
    for ph in range(24):
        here = {0: 0.}; k = 0                                                              # 站在哪 → 最少照了几成。动着照满 0.35 秒、站着照满 1.5 秒算抓住，出了灯慢慢消
        while n not in here and k * dt < 90:
            k += 1; f = fly(ph * P / 24 + k * dt, a, b, sp, h); new = {}
            for i, m in here.items():
                for j in (i - 1, i, i + 1):
                    if not 0 <= j <= n: continue
                    x = x0 + j * st; v = m + dt / S["seen_still" if j == i else "seen_move"] if abs(x - f) < L and not cov["x0"] <= x <= cov["x1"] else max(0., m - dt / S["forget"])
                    if v < 1 and v < new.get(j, 9): new[j] = v
            here = new
        if n not in here: raise SystemExit(f"{a}～{b} 过不去")
        r.append(k * dt - n * dt)
    return sum(r) / len(r), max(r)
WAIT = {"平时": cross(W["from"], W["to"], W["hold"]), "守桌子那阵": cross(6320, 6540, .5)}
print("过西街飞碟要多等（平均，最多）：" + "；".join(f"{k} {a:.1f}，{b:.1f} 秒" for k, (a, b) in WAIT.items()))
HOME = "sand_huaishu/面铺门口"; TOP, BED = "sand_ji_s3/鼓楼筐口", "sand_ji_s3/敲鼓的家二楼梯口"
SETS = [("只清了大秤", {SC, DR}, "晌午"), ("只清了大喝水的", {PU}, "晌午"), ("大秤和大喝水的", {SC, DR, PU}, "下午"), ("大喝水的和大耳朵", {PU, EAR}, "下午"), ("三台都清了", {SC, DR, PU, EAR}, "傍晚"), ("三台，加水窖后门和路上的小锁", ALL, "傍晚"), ("睡过一觉，全通", ALL, "早上"), ("再睡一觉，全通", ALL, "晌午")]
for nm, have, part in SETS:
    goal = BED if part == "晌午" else TOP; d, p, G = dij(HOME, have); back, _, _ = dij(goal, have, True)
    if goal not in d: print(f"{part} {nm}：送不到"); continue
    r = [goal]
    while r[-1] in p: r.append(p[r[-1]])
    r = r[::-1]; fork = []
    for n, nx in zip(r, r[1:]):                                                            # 走错了要多走 8 秒以上才算真岔口；退回来的不算
        bad = [m for m, w in G.get(n, []) if m not in r and w + back.get(m, 1e9) - back[n] > 8]
        if bad and (not fork or abs(N[fork[-1]][0] - N[n][0]) + abs(N[fork[-1]][1] - N[n][1]) > 60): fork.append(n)
    lamp = part != "傍晚" and any(W["from"] < N[n][0] < W["to"] and 200 < N[n][1] < 420 for n in r if "/" in n and n.startswith("sand_ji_s2")); a, b = WAIT["平时"] if lamp else (0, 0)
    t = d[goal]; ways = [t + a, t * 1.2 + b, t * 1.35 + b + 10]; tag = lambda s: "热" if s <= HOT else "温" if s <= WARM else "凉"
    print(f"{part} {nm}：到{'他床边' if goal == BED else '鼓楼顶'} {t:.0f} 秒，岔口 {len(fork)}（{'、'.join(x.split('/')[1] for x in fork)}），灯 {int(lamp)} 处；熟路 {ways[0]:.0f} {tag(ways[0])}、一般 {ways[1]:.0f} {tag(ways[1])}、走错一回 {ways[2]:.0f} {tag(ways[2])}")
