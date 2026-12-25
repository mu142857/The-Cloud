#!/usr/bin/env python3
"""核第一段：python3 -B 打通路/第一段_核.py（几秒钟，不开 Godot）。读 第一段.json 和 cloud_steam 现在的路。
查：飞碟每个时刻开始都过得去、站着不动过不去、闷头一直跑多半被抓、每一小段最窄的空当；墙跳不过去；近路省多少。"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
D = json.loads((HERE / "第一段.json").read_text())
STEAM = HERE.parents[3] / "cloud_steam"
RUN, FAST, CLIMB, HIDE, OUT = 150., 225., 72., 1.1, .3
d = D["drone"]; A, B, V, HOLD, HALF = d["from"], d["to"], d["speed"], d["hold"], d["light_w"] / 2
LEG = (B - A) / V; T = 2 * (LEG + HOLD); DT = .05; bad = []


def drone(t):
    t %= T                                              # t = 0：在最东头，刚要往西
    if t < LEG: return B - V * t
    if t < LEG + HOLD: return A
    if t < 2 * LEG + HOLD: return A + V * (t - LEG - HOLD)
    return B


lit = lambda x, t: abs(x - drone(t)) < HALF and not any(c["x0"] <= x <= c["x1"] for c in d["cover"])


def walk(x, goal, t, v):
    """一直往一头跑，返回（到了没有, 几秒）。光里动着算 seen_move"""
    m, t0 = 0., t
    while x < goal:
        x += v * DT; t += DT
        m = m + DT / d["seen_move"] if lit(x, t) else max(0, m - DT / d["forget"])
        if m >= 1: return False, t - t0
    return True, t - t0


phases = [i * .25 for i in range(int(T / .25))]
print(f"飞碟一个来回 {T:.1f} 秒，灯从一个人身上过去 {2 * HALF / V:.1f} 秒")
# 站着不动：每一处露天的地方，灯过一次够不够 1.5 秒
still = [x for x in range(A, 5460, 10) if not any(c["x0"] <= x <= c["x1"] for c in d["cover"]) and sum(lit(x, k * DT) for k in range(int(T / DT))) * DT < d["seen_still"]]
print("站着不动没被看见的地方：", still or "没有"); bad += ["站着不动能过"] * bool(still)
for n, v in (("跑", RUN), ("快跑", FAST)):
    ok = sum(walk(4210, 5470, p, v)[0] for p in phases); print(f"闷头一直{n}：{len(phases)} 个时刻里 {ok} 个能过（{100 * ok // len(phases)}%）")
# 一小段一小段：从这一处躲到下一处，哪些时刻起步是安全的
STOP = list(zip(("翻车西边", "板桥底下", "木箱、歇脚石", "瓦罐堆", "车棚底下"), d["stops"]))
for (n, a), (m, b) in zip(STOP, STOP[1:]):
    good = [walk(a, b, k * .05, RUN)[0] for k in range(int(T / .05))]; runs, c = [], 0
    gap = w = 0
    for g in good + good:
        w = 0 if g else w + .05; gap = max(gap, w)
        if g: c += 1
        elif c: runs.append(c * .05); c = 0
    runs = [r for r in runs if r >= .5]; bad += [n + "等太久"] * (gap > 8) + [n + "太窄"] * (min(runs) < 1)
    print(f"{n} → {m}：{b - a} 像素，跑 {(b - a) / RUN:.1f} 秒；能起步的空当最窄 {min(runs):.1f} 秒、最宽 {min(max(runs), T):.1f} 秒；最多干等 {gap:.1f} 秒；失败 {d['retry']['sec'] + (b - a) / RUN:.1f} 秒后回到出事的地方" if runs else f"{n} → {m}：随时能走")
# 一点一停：光里停着也在被看，不会忘
def tap(p, on, off):
    x, t, m = 4210, p, 0.
    while x < 5470:
        go_ = (t - p) % (on + off) < on; x += RUN * DT * go_; t += DT
        m = m + DT / (d["seen_move"] if go_ else d["seen_still"]) if lit(x, t) else max(0, m - DT / d["forget"])
        if m >= 1: return False
    return True
for off in (.2, .5, 1.): n = sum(tap(p, .2, off) for p in phases); print(f"一点一停（动 0.2 停 {off}）：{100 * n // len(phases)}% 能过"); bad += ["一点一停就能过"] * (n > len(phases) * .2)
# 被抓以后：头顶停 hover 秒，灯灭 dark 秒，亮着飞回去；同一处连着 mercy 次就多灭一会儿。一直冲的人不能永远卡住，平均也不能比躲着走快
def stubborn(p, hover, dark0, mercy):
    q = d["retry"]; x, t, m, k, el, n = 4210, p, 0., -1, 0., 0; dark, last, same = dark0, None, 0; since, x0, sec = 99., 0., 1.
    while x < 5470 and el < 300:
        x += FAST * DT; t += DT; el += DT; since += DT; u = min(since / sec, 1); at = x0 + (drone(t) - x0) * u * u * (3 - 2 * u)
        k = max([i for i, s in enumerate(d["stops"]) if abs(x - s) < 14 and i != 1] + [k])
        on = since > dark and abs(x - at) < HALF and not any(c["x0"] <= x <= c["x1"] and c["name"] != "板桥底下" for c in d["cover"])
        m = m + DT / d["seen_move"] if on else max(0, m - DT / d["forget"])
        if m >= 1: x = q["first"][0] if k < 0 else d["stops"][k]; x0, m, since, n, el = x, 0., -OUT, n + 1, el + 3.9 + hover + OUT; same = same + 1 if last == k else 1; last = k; free = same >= mercy; dark = q["mercy_dark"] if free else dark0; same *= not free; sec = max(abs(drone(t) - x) / q["home_speed"], q["home_min"])
    return el, n
q = d["retry"]
for n, a in (("原来（灯灭 2 秒）", (0., 2., 99)), ("现在", (q["hover"], q["dark"], q["mercy"]))):
    r = sorted(stubborn(p, *a) for p in phases); mean = sum(b for b, _ in r) / len(r); print(f"被抓了还一直快跑，{n}：平均 {mean:.0f} 秒，最慢 {r[-1][0]:.0f} 秒，最多被抓 {max(b for _, b in r)} 次")
bad += ["一直冲会卡死"] * (r[-1][0] > 90)
# 找一条走法：每 10 像素、每 0.05 秒一格，动作 = 等着变成东西（1.1 秒进、0.3 秒出）或者往前跑
import heapq
def best(p):
    q, seen = [(0., 4210, p, "站")], set()
    while q:
        c, x, t, s = heapq.heappop(q)
        if x >= 5470: return c
        if (x, round(c, 2), s) in seen: continue
        seen.add((x, round(c, 2), s))
        if c > 60: return None
        n = [t + k * DT for k in range(1, 3)]
        if s == "变":
            heapq.heappush(q, (c + .1, x, t + .1, "变"))
            if not any(lit(x, t + k * .05) for k in range(7)): heapq.heappush(q, (c + OUT, x, t + OUT, "站"))
            continue
        # 往前一步 15 像素
        if not any(lit(x + 7.5 * k, t + k * .05) for k in (1, 2)): heapq.heappush(q, (c + .1, x + 15, t + .1, "站"))
        if not lit(x, t + .1): heapq.heappush(q, (c + .1, x, t + .1, "站"))
        if not any(lit(x, t + k * .05) for k in range(23)): heapq.heappush(q, (c + HIDE, x, t + HIDE, "变"))
    return None
r = [best(p * T / 24) for p in range(24)]
print(f"一次都不进光里的走法：24 个时刻全有，{min(r):.0f}～{max(r):.0f} 秒" if None not in r else "有时刻过不去"); bad += ["有时刻过不去"] * (None in r)
print(f"看得见它的提前量：{(d['warn'] - HALF) / V:.1f} 秒（站着等），迎着跑 {(d['warn'] - HALF) / (V + RUN):.1f} 秒"); bad += ["提前不到 6 秒"] * ((d["warn"] - HALF) / V < 6)
# 大秤的墙：从水铺檐快跑起跳，最高 49 像素
s = D["scale"]; top = 242 - 49; print(f"大秤的墙：顶 y {s['wall'][1]}，她最高跳到 y {top}", "跳不过去" if s["wall"][1] < top else "跳得过去！"); bad += ["墙不够高"] * (s["wall"][1] >= top)
i = s["idle"]; assert all(a["t"] < b["t"] for a, b in zip(i, i[1:])); assert s["weight"]["top"] - s["travel"] == s["claw"][1]
print("秤砣升", s["travel"], "像素正好碰到爪子；盘降到", s["pan"]["y"] + s["travel"], "，地在 396")
r = D["brake"]["react"]; print(f"松了闸绳：{r[1]['t']} 秒内就有反应，{r[-1]['t']} 秒砸开"); bad += ["松了闸要干等"] * (r[-1]["t"] > 4)
# 路：照游戏里现在真堵着的（路.py 的 SHUT：sand_locks.json、后门、大秤和大喝水的墙），看从飞船走得到哪
sys.path.insert(0, str(HERE)); from 路 import LATER, N, E, SHUT as CUT, go as walk_to
LATER.clear()      # 这里只核第一段自己的东西，坡顶那只飞碟另有 盖子_核.py、盖子_卡不卡.py
SCALE, DOOR = s["flag"], D["door"]["flag"]
go = lambda start, have: walk_to(start, have, CUT)
SHIP, WELL, STREET = "sand_zhenxi/飞船", "sand_ji_x2/井底", "sand_ji_s1/桥头棚梯脚"
a = go(SHIP, set()); print("什么都没打通，集市走得到吗：", STREET in a, "；从崖上绕（凉沟松了菜筐，坐到鼓楼顶）走得到码头吗：", any("sand_lg_di/筐绞盘" == n for n in a)); bad += ["没打通就进得去"] * (STREET in a)
print(f"  一处都没打通走得到 {len(a)}/{len(N)} 个点，{100 * len(a) // len(N)}%"); bad += ["一上来就走得到四成以上"] * (len(a) > .4 * len(N))
print("  水窖后门外头走得到吗：", "sand_qu_x1/窖水路口" in a, "；水铺的顶：", "sand_ji_s1/水铺檐右" in a)
ROAD = "gj_drone_down"; b = go(SHIP, {SCALE, ROAD}); c = go(SHIP, {SCALE, DOOR, ROAD}); print(f"大秤没了：集市 {b.get(STREET, -1):.0f} 秒、井底 {b.get(WELL, -1):.0f} 秒；再打通后门：井底 {c.get(WELL, -1):.0f} 秒，省 {b[WELL] - c[WELL]:.0f} 秒；到桥头棚 {c[STREET]:.0f} 秒")
back = go("sand_ji_s3/鼓楼筐口", set()); print("从鼓楼顶下来，大秤还在：走得到牌坊背后", "sand_ji_s1/桥头岔" in back, "；走得到水窖后门里头", "sand_ji_x2/窖水路口" in back); bad += ["从背后来会卡住"] * ("sand_ji_x2/窖水路口" not in back)
print("全部通过" if not bad else "没过：" + "、".join(bad)); sys.exit(bool(bad))
