#!/usr/bin/env python3
"""天往下走：开头早上，每清一台大机器走一段（早上 → 晌午 → 下午 → 傍晚）。三种先后各走一遍，看每样东西在用得上的时候弄不弄得到，哪些人从头到尾碰不上。
python3 -B 打通路/时辰_核.py          照游戏里现在的数据
python3 -B 打通路/时辰_核.py --改     当成下面「if MOD」那几处都改好了
三台都清完以后能歇一觉重来，两种都算进去了。陶瓦镇的人照 day.json 的「照晌午」。只看「那一段里走不走得到、人在不在做那件事」，不管难不难。吊篮照 lift.json 的 needs。"""
import json, sys
from itertools import permutations
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 路 import SHUT, G, D, N, STEAM, M, L, go
PART, ZH = ("morning", "noon", "afternoon", "evening"), {"morning": "早上", "noon": "晌午", "afternoon": "下午", "evening": "傍晚"}
BIG = {"ji_scale_gone": "大秤", "pump_gone": "大喝水的", "ear_gone": "大耳朵"}; MOD = "--改" in sys.argv; SHIP = "sand_zhenxi/飞船"
CUT = SHUT
W = json.loads((STEAM / "data/world.json").read_text())["planets"]["sand"]; AT = {b["id"]: b["at"] for b in M["blocks"] + L["blocks"]}
MEN = [dict(r) for r in W["residents"] + W["patrols"] + json.loads((STEAM / "data/maps/sand_new.json").read_text())["people"]]
if MOD:
    TOWN = ("sand_huaishu", "sand_zhenxi", "sand_yaopo", "sand_tukeng")
    for r in MEN:
        if r["area"] in TOWN: r["when"] = list(PART)                                             # 陶瓦镇的人一直在
        if r["name"] == "敲鼓的" and r.get("act") == "drum": r["when"] = ["morning", "afternoon", "evening"]
        if r["name"] == "敲鼓的" and r["when"] == ["afternoon"]: r["when"] = []
        if r["name"] == "老瘪" and r.get("house"): r["when"] = ["afternoon", "evening"]
        elif r["name"] == "老瘪": r["when"] = ["noon"]
DONE = set()                                     # 那一段里能打通的都算打通了（后门开了才来的人要用）
def open_all(big):
    """清掉这几台以后，别的能打通的全打通，走得到哪儿"""
    press = {}
    for g in G["actions"]: press.setdefault(g["flag"], []).append(g["at"])
    press[D["door"]["flag"]] = [D["door"]["open_from"]]; press["gj_drone_down"] = ["sand_ganji/沟底"]; press["stable_door"] = ["sand_qu_s1/上西口"]; have = set(big)
    while True:
        a = go(SHIP, have, CUT); more = {f for f, p in press.items() if f not in have and f not in BIG and any(n in a for n in p)}
        if not more: DONE.clear(); DONE.update(have); return a
        have |= more
clear = {"ji_scale_gone": (D["tap"]["roof"]["at"], D["brake"]["at"]), "pump_gone": ("sand_qu_s4/塌井西沿",), "ear_gone": ("sand_lg_yao/水帘台梯脚",)}
STAND = set(json.loads((STEAM / "data/day.json").read_text())["照晌午"])                      # 这几块的人一直照晌午站
def here(p, r): return ("noon" if r["area"] in STAND else p) in r.get("when", PART)
def on(p, name, big, **want): return [r for r in MEN if r["name"] == name and here(p, r) and all(r.get(k) == v for k, v in want.items()) and (not r.get("if") or r["if"] in big or r["if"] in DONE - set(BIG)) and (not r.get("unless") or r["unless"] not in big)]
def near(r, a):
    x, y = r["at"] + AT[r["area"]][0], r.get("y", 0) + AT[r["area"]][1]; q = [n for n in N if n.startswith(r["area"] + "/") and abs(N[n][1] - y) < 40 or n.startswith(r["area"] + "/") and "y" not in r]
    q.sort(key=lambda n: abs(N[n][0] - x)); return any(n in a for n in q[:3]) if q else any(n in a for n in N if n.startswith(r["area"] + "/"))
stall = {s["owner"]: s for s in W["police"]["stalls"]}
def shop(o, node): return lambda p, big, a: p in stall[o]["when"] and node in a
def mud(p, big, a):
    if "pump_gone" in big: return ""
    if any(near(r, a) for r in on(p, "绳姨", big, act="tug")): return "偷"
    if MOD and any(r.get("on_mud") and near(r, a) for r in on(p, "绳姨", big)) and shop("greens_seller", "sand_ji_s4/粮行门口")(p, big, a): return "拿瓜干换"
    return ""
THING = {  # 名字 → (这一段弄不弄得到, 清掉哪台以后就没用了)
 "泥袋": (mud, "pump_gone"), "滤网": (lambda p, b, a: "pump_gone" not in b and "sand_qu_s4/塌井西沿" in a, "pump_gone"),
 "铜铃": (lambda p, b, a: any(near(r, a) for r in on(p, "老瘪", b, house="bie")) and bool(on(p, "敲鼓的", b, act="drum")), "ear_gone"),
 "鼓声": (lambda p, b, a: any(near(r, a) for r in on(p, "敲鼓的", b, act="drum")), ""),
 "糖": (lambda p, b, a: any(near(r, a) for r in on(p, "糖嫂", b, act="shout")) and bool(on(p, "盖盖", b)), ""),
 "罐子摊": (shop("jar_seller", "sand_ji_s2/活板二"), ""), "布": (shop("cloth_seller", "sand_ji_s2/布庄门口"), ""), "菜和瓜干": (shop("greens_seller", "sand_ji_s4/粮行门口"), ""),
 "干粮": (lambda p, b, a: any(near(r, a) for r in on(p, "大个", b)), ""),
 "小耳朵里的蓝石头和弹簧": (lambda p, b, a: (MOD or "pump_gone" not in b) and "sand_qu_x3/旧渠东头" in a, "")}
orders = []
for o in permutations(BIG):
    if all(any(n in open_all(o[:i]) for n in clear[f]) for i, f in enumerate(o)): orders.append(o)
seen = {o: set() for o in orders}
for o in orders:
    print("\n" + " → ".join(BIG[f] for f in o))
    got = {k: [] for k in THING}; late = {k: 0 for k in THING}
    for i, p in enumerate(PART + PART):                                    # 后四段：三台都清了，在客栈歇一觉，天从早上再走一遍
        big = set(o[:i]); a = open_all(o[:i])
        if i > 3:
            for k, (f, gone) in THING.items(): late[k] += bool(not gone and f(p, big, a))
        for k, (f, _) in THING.items():
            if i < 4 and (v := f(p, big, a)): got[k].append(ZH[p] + (f"（{v}）" if isinstance(v, str) else ""))
        for j, r in enumerate(MEN):
            if here(p, r) and r in on(p, r["name"], big) and near(r, a): seen[o].add(j)
    for k, (f, gone) in THING.items():
        use = [q for q in got[k] if not gone or q[:2] in [ZH[p] for p in PART[:o.index(gone) + 1]]]
        print(f"  {k}：{'、'.join(got[k]) or '一直弄不到'}" + ("　← 用得上的时候弄不到" if gone and not use else "　（歇一觉还能再来）" if late[k] else ""))
print("\n哪种先后都碰不上的人：", "；".join(sorted({f"{MEN[j]['name']}（{'、'.join(ZH[p] for p in MEN[j].get('when', PART))}，{MEN[j]['area'][5:]}）" for j in range(len(MEN)) if MEN[j].get("when", PART) and not (MEN[j]["area"] in STAND and "noon" not in MEN[j].get("when", PART)) and all(j not in s for s in seen.values())})) or "没有")
for o in orders:
    q = sorted({MEN[j]["name"] for j in range(len(MEN))} - {MEN[j]["name"] for j in seen[o]}); print(" → ".join(BIG[f] for f in o), "整个人都碰不上：", "、".join(q) or "没有")
for p in PART: print(ZH[p], "陶瓦镇有", len({r["name"] for r in MEN if here(p, r) and r["area"] in ("sand_huaishu", "sand_zhenxi", "sand_yaopo", "sand_tukeng")}), "个有名字的")
