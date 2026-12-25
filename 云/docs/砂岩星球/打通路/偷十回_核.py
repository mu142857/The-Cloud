#!/usr/bin/env python3
"""偷东西，头一回、第三回、第十回：摊子上一天能偷几回、一回几斤，灯隔多久照一次，几回烧满火盆。给 ../偷十回.md 用，只读。python3 -B 偷十回_核.py（几秒）"""
import json, sys
from 路 import STEAM
sys.path.insert(0, str(STEAM / "tools"))
import again_watch as W
J = lambda p: json.loads((STEAM / p).read_text()); ECO, PICK = J("data/economy.json"), J("data/pickings.json"); C = ECO["planets"]["canyon"]; I = ECO["items"]
NM = lambda i: I[i]["name"]["zh"].replace("一串", "").replace("一把", "").replace("一包", "").replace("一块", "")
SHOPS = {"jar_seller": "卖罐子的", "cloth_seller": "卖布的", "greens_seller": "卖菜的"}
FULL, TIME = C["fuel_to_leave"], 60
def show(purse, stock):
    """steal_game.gd 的 _his_things：每样先摆一件，还有空位再摆第二件，最多六件；钱包在前，货在后"""
    out = []; have = list(purse.items()) + list(stock.items())
    for r in range(6): out += [i for i, n in have if n > r]
    return out[:6]
def visits(who, most, goods_first=False):
    P = C["people"][who]; purse, stock = dict(P["purse"]), dict(P["stock"]); got = []
    while any(stock.values()):                              # 货没了，菜单里就没有「偷」（stall_talk.gd 的 _list）
        six = show(purse, stock); six = (sorted(six, key=lambda i: i in purse) if goods_first else sorted(six, key=lambda i: i not in purse and stock.get(i) == sum(stock.values())))[:most]
        for i in six: (purse if i in purse else stock)[i] -= 1
        got.append(six)
        if len(got) > 20: break
    return got, purse
print("一个摊子一天能偷几回（一回拿四件，照包里摆的顺序拿）")
day = 0
for who, nm in SHOPS.items():
    P = C["people"][who]; got, left = visits(who, 4); w = [sum(I[i]["weight"] for i in g) for g in got]; day += sum(w)
    allw = sum(I[i]["weight"] * n for b in ("purse", "stock") for i, n in P[b].items())
    print(f"  {nm}（身上一共 {allw} 斤）：{len(got)} 回，各 {w} 斤；" + "；".join("、".join(NM(i) for i in g) for g in got) + f"。偷不着的陶片还剩 {left['shard']} 串")
    one, l2 = visits(who, 4, True); print(f"    先拿货的话：{len(one)} 回，{[sum(I[i]['weight'] for i in g) for g in one]} 斤，剩 {l2['shard']} 串陶片锁在他包里")
print(f"三个摊子一天一共 {day} 斤，火盆要 {FULL} 斤")
print("\n开场走神条：", PICK["chance"], "，每秒掉 0.05，一句话不接能撑", {k: f"{v / .05:.0f} 秒" for k, v in PICK["chance"].items()})
for who, nm in SHOPS.items():
    b = {**PICK[who]}; w = {**b, **b.get("wise", {})}; L = lambda q: sum(s[1] for s in q["steps"])
    print(f"  {nm}：一轮 {L(b):.1f} 秒，看不见 {b.get('blind') or '顶罐子的放下那一声后 %s 秒' % b.get('thud')}，盯着 {b.get('stare')}；偷过以后 一轮 {L(w):.1f}，看不见 {w.get('blind') or '一样'}，盯着 {w.get('stare')}")
print("\n灯：站在摊前，相邻两次照到隔多久（秒）。照到了手就得抽出来")
def dark(x, spots):
    o = W.fly(spots, x, False, 6); on = [abs(q[1] - x) < W.HALF for q in o]; g, s = [], None
    for q, a, b in zip(o, on, on[1:]):
        if a and not b: s = q[0]
        if not a and b and s is not None: g.append(round(q[0] - s, 1))
    return sorted(set(g))
S2 = 6670; X = {"卖罐子的": S2 + 282, "卖布的": S2 + 620}
for nm, x in X.items(): print(f"  {nm}：头一天 {dark(x, [])}；睡过一觉、两家都偷过 {dark(x, list(X.values()))}")
G = 8780 + 188; near = [(d["id"], d["from"] - 60, d["to"] + 60) for d in J("data/drones.json")["list"] if "from" in d]
print(f"  卖菜的（{G}）：", [d for d in near if d[1] <= G <= d[2]] or "没有一只飞碟照得到他")
print("\n伸一次手几秒（瞄准不算）：", {NM(i): round(110 / 180 + .2 + 110 / (300 / (1 + .55 * (I[i]["weight"] - 1))), 1) for i in ("shard", "jar", "cloth", "greens")})
for k, v in (("一回四件", 4), ("一回两件", 2)):
    n = [sum(I[i]["weight"] for i in g) for w in ("jar_seller", "cloth_seller", "greens_seller") for g in visits(w, v)[0]]; t = 0
    for m, a in enumerate(sorted(n, reverse=True), 1):
        t += a
        if t >= FULL: break
    print(f"  {k}：偷 {m} 回够烧满")
print("被飞碟抓到耽误：头一回 4.7 秒，当天第二回起 2.65 秒（drone.gd 的 FIRST、AGAIN）；扣下偷来的，买的换的不动。睡一觉从头数")
