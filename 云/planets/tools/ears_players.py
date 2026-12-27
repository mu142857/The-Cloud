#!/usr/bin/env python3
"""三种人过小耳朵，各 400 次，不开 Godot：python3 -B tools/ears_players.py。规矩和 scripts/ears.gd 一样，数读 data/ears.json，改一边要改另一边。"""
import json, random
from pathlib import Path
D = json.loads((Path(__file__).resolve().parents[1] / "data/ears.json").read_text()); B = D["breath"]; CALM = B["suck"] + B["stop"]; T = CALM + B["blow"]; DT = 1 / 60
def play(kind, f, way, r, limit=300):
    """way 1 往东走。返回 (几秒过去, 被喷几次)。从刚看得见第一只的地方算起"""
    E = f["at"]; lo, hi = f["from"], f["to"]; x = E[0] - 260 if way > 0 else float(hi); goal = min(E[1] + D["hear"], hi) if way > 0 else E[0] - D["hear"]
    if way < 0: x = min(E[1] + 260, hi)
    clock = r.uniform(0, T); t = 0.; heard = [0., 0.]; side = [1 if x > e else -1 for e in E]; hold = 0.; caught = 0; seen = 0; react = r.uniform(.35, .9); act = [0, 0.]; v = 0.; learnt = kind != "小心"; alert = False; lead = False; home = E[0] - D["back"] if way > 0 else min(E[1] + D["back"], hi)
    while t < limit:
        u = clock % T; loud = u >= CALM; near = [abs(x - e) < D["hear"] for e in E]
        if hold > 0: hold -= DT; v = 0.
        elif kind == "小心":                              # 先站在外头看，看见老鼠趁吼声跑过去才动；灰一稀就站住
            if loud and u - CALM > .8 and not learnt: learnt = True; react = u - CALM + r.uniform(.1, .7)
            edge = min((abs(x - e) - D["hear"] for e in E if (e - x) * way > -D["hear"]), default=99)
            if loud and learnt and react < u - CALM < B["blow"] - .55: v = 150 * way
            elif not loud and edge > 14 and not any(near): v = 150 * way
            else: v = 0.
            if not loud and u < .1: react = r.uniform(.25, .7)
        elif kind == "莽撞": v = (225 if r.random() < .5 else 150) * way if v == 0 else v
        else:
            act[1] -= DT
            if act[1] <= 0: act = [r.choices([way, -way, 0, 2], [5, 2, 3, 2])[0], r.uniform(.2, 1.4)]
            v = 0. if act[0] == 0 else 90 * way if act[0] == 2 else 150 * act[0]
        if caught >= D["help"]:                           # 老鼠守着她，下一声吼一起就把她拍醒，拽着一口气跑过去
            if hold > 0 or not lead: hold = max(hold, DT); v = 0.
            if hold <= 2 * DT and loud and u - CALM < B["blow"] - abs(goal - x) / D["drag"] - .3: lead = True
            if lead: hold = 0.; v = D["drag"] * way
        if loud: alert = False
        x = min(max(x + v * DT, lo - 60 if way > 0 else lo - 400), hi + (400 if way > 0 and hi > 3450 else 0)); clock += DT; t += DT
        for i, e in enumerate(E):
            d = x - e
            if abs(d) >= D["hear"]: side[i] = 1 if d > 0 else -1
            if loud: heard[i] = 0
            elif abs(d) < D["hear"] and abs(v) > 8:
                heard[i] += DT / (D["alert"] if alert else D["wake"])
                if heard[i] >= 1: x = home; alert = True; heard = [0., 0.]; hold = D["puff"] + D["fly"] + D["early"] + (r.uniform(.1, .3) if kind == "莽撞" else r.uniform(.2, .6)); caught += 1; v = 0.; break
        if (x - goal) * way >= 0: return t, caught
    return None, caught
if __name__ == "__main__":
    for f in D["floors"]:
        for way in (1, -1):
            for kind in ("小心", "莽撞", "乱点"):
                r = random.Random(5); R = [play(kind, f, way, r) for _ in range(400)]; ok = sorted(q[0] for q in R if q[0]); c = sorted(q[1] for q in R)
                print(f"{f['id']} {'往东' if way > 0 else '往西'} {kind}：一半 {ok[len(ok) // 2]:.0f} 秒，九成 {ok[int(len(ok) * .9)]:.0f}，最久 {ok[-1]:.0f}；被喷一半 {c[200]} 次、最多 {c[-1]} 次；五分钟没过去 {400 - len(ok)} 个")
