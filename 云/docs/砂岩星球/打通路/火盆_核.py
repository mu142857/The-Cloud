#!/usr/bin/env python3
"""飞船边的火盆要烧多少才算够。给 ../做法_火盆.md 用。重量、摊子上有什么都现读 economy.json；偷一回最多摆六件，照 steal_game.gd 的 _his_things。
跑：python3 -B 火盆_核.py"""
import json
from pathlib import Path
from 路 import LATER, go, SHUT
LATER.clear()      # 这里比的是没有坡顶那只飞碟时的来回；它在的时候看 盖子_核.py
D = json.loads((Path(__file__).resolve().parents[4] / "cloud_steam/data/economy.json").read_text())
W = {k: v["weight"] for k, v in D["items"].items()}; P = D["planets"]["canyon"]["people"]
MUD, FULL = 1, 24                                      # 稀泥建议改成 1；烧够建议改成 24
def once(pid):
    have = [(i, n) for box in ("purse", "stock") for i, n in P[pid].get(box, {}).items()]; out = []
    for r in range(6): out += [i for i, n in have if n > r and len(out) < 99]
    return out[:6]
def far(a, b, have=()): return go(a, set(have), SHUT)[b] * 1.6
S = "sand_zhenxi/飞船"
print("现在要", D["planets"]["canyon"]["fuel_to_leave"], "，建议", FULL)
town = {"拉一只罐子": W["jar"], "干粮三包": 3 * W["ration"]}
print("不出镇", town, sum(town.values()))
print("不进集市", sum(town.values()) + W["jar"] + MUD, "（再加桥底下的罐子、一袋稀泥）")
for p in ("jar_seller", "cloth_seller", "greens_seller"): o = once(p); print("  偷光一回", p, o, sum(W[i] for i in o))
print("来回一趟：绳姨 %.0f 秒，稀泥现在重 %d，要 %d 趟；改成 1 要 %d 趟" % (2 * far(S, "sand_qu_x1/灯洞", {"stable_door"}), W["wet_mud"], -(-FULL // W["wet_mud"]), FULL))
print("来回一趟：桥底下的罐子 %.0f 秒，重 %d" % (2 * far(S, "sand_ganji/沟底"), W["jar"]))
print("来回一趟：糖铺 %.0f 秒；水窖后门通了 %.0f 秒" % tuple(2 * far(S, "sand_ji_s2/糖铺门口", {"gj_drone_down", "ji_scale_gone", *x}) for x in ((), ("ji_cellar_open", "hatch"))))
