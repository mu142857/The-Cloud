"""图纸 → 地图数据：每块一份 walk.json、大地图 oscar_mall.json、会动的东西 oscar_mall_life.json。画面和走路用的是同一份 layout.py"""
from pathlib import Path
from . import layout as L
STEPS = [("扶梯东脚", "扶梯东口", 1352), ("扶梯西脚", "扶梯西口", 1226)]        # 扶梯：从哪到哪，梯级只画到多高
GATEW, GATEH, GATEN = 46, 74, 6
ROOT = Path(__file__).resolve().parents[3]; PL = ROOT / "planets"; ART = PL / "art/oscar/mall"; MAPS = PL / "data/maps"
CARRY = 3.5                                     # 扶梯一秒走几级，一级 12 像素
def block_of(p): return min(L.W // L.COL - 1, p[0] // L.COL), min(L.H // L.ROW - 1, p[1] // L.ROW)
def bid(k): return f"mall_c{k[0]}r{k[1]}"
def full(n): return f"{bid(block_of(L.N[n]))}/{n}"
def paths():
    """全部的路，整座城的坐标：(a, b, kind, 点, 样子)"""
    out = []
    for w in L.WALK:
        a = w[0]; pts = [L.N[a]]
        for q in w[1:]:
            if not isinstance(q, str): pts.append(q); continue
            pts.append(L.N[q]); out.append((a, q, "walk", pts, "")); a = q; pts = [L.N[q]]
    for a, b, k in L.STAIRS: out.append((a, b, "stairs", [L.N[a], L.N[b]], k))
    for a, b, k in L.CLIMB: out.append((a, b, k, [L.N[a], L.N[b]], k))
    return out
def maps():
    blocks = {(c, r): {"size": [L.COL, L.ROW], "wall_h": 90, "nodes": {}, "paths": [], "open_ends": [], "layers": [{"name": "main", "speed": [1, 1]}, {"name": "near", "speed": [1, 1]}]} for r in range(3) for c in range(4)}
    for n, p in L.N.items(): c, r = block_of(p); blocks[(c, r)]["nodes"][n] = [p[0] - c * L.COL, p[1] - r * L.ROW]
    cross = []
    for a, b, k, pts, _ in paths():
        ka, kb = block_of(L.N[a]), block_of(L.N[b])
        if ka == kb: blocks[ka]["paths"].append({"a": a, "b": b, "kind": k, "points": [[x - ka[0] * L.COL, y - ka[1] * L.ROW] for x, y in pts]})
        else: cross.append({"a": full(a), "b": full(b), "kind": k, "points": [list(q) for q in pts]})
    for q in blocks.values(): q["spawn"] = next(iter(q["nodes"]), "")
    lk = L.LOCK; x, y = L.N[lk["from"]]
    m = {"_comment": "tools/oscar_mall_art.py 从 tools/oscar_mall/layout.py 生成，别手改", "home": bid(block_of(L.N["地铁口"])), "art": "res://planets/art/oscar/mall/blocks/", "blocks": [{"id": bid(k), "at": [k[0] * L.COL, k[1] * L.ROW]} for k in blocks], "bridges": cross,
         "locks": [{"a": full(lk["a"]), "b": full(lk["b"]), "requires": lk["requires"]}],
         "actions": [{"at": full(lk["from"]), "other": full(lk["a"]), "flag": lk["requires"], "kind": "打开", "pic": {"pic": "res://planets/art/oscar/mall/闸门.png", "cells": GATEN, "ms": 110, "at": [x - GATEW // 2, y - GATEH]}}]}
    blocks[block_of(L.N["地铁口"])]["spawn"] = "地铁口"
    return blocks, m
# 走到门口才出的名字：[左, 右, 脚底 y, 哪个词]。范围照新画的店面
# 每行：左、右、脚底 y、店名；第五个是店名挂多高（不写就跟着人）；第六个写 1：墙上招牌就在跟前，中文不再弹一遍
SIGNS = [[92, 232, 1590, "flats"], [356, 468, 1590, "barber"], [544, 688, 1590, "flowers"], [702, 850, 1590, "courier"], [1238, 1458, 1590, "ledger"], [1500, 1630, 1590, "pawn"], [1632, 1684, 1590, "shoes"],
 [734, 848, 1380, "antique"], [852, 966, 1380, "hats"], [992, 1156, 1380, "clocks"], [1452, 1590, 1380, "tailor"], [1652, 1730, 1380, "club"], [2366, 2434, 1380, "deposit", 1281, 1],
 [3056, 3112, 1190, "kiosk", 1078], [3398, 3518, 1350, "kaka"], [3696, 4064, 1350, "exchange"], [4098, 4196, 1350, "soap"], [4456, 4546, 1450, "member"], [2310, 2490, 1040, "tower"],
 [3452, 3748, 1170, "diner"], [3812, 4050, 1170, "auction"], [2240, 2420, 1630, "vault"], [3300, 3616, 1590, "canteen"], [3868, 4108, 1590, "backdoor"]]
LOOKUP = [[2090, 2710, 1040], [2130, 2670, 1190]]                     # 站在这几段按住 ↑ 抬头看塔顶：[左, 右, 脚底 y]
def life(look):
    """look：oscar_look/pack.life() 出的、跟画面有关的那几项；这里补上跟走路有关的"""
    shafts = {}
    for a, b, k in L.CLIMB:
        if k == "lift": shafts.setdefault(L.N[a][0], set()).update([L.N[a][1], L.N[b][1]])
    return {"_comment": "tools/oscar_mall_art.py 生成，别手改", **look, "steps": {"speed": CARRY, "list": [[*L.N[a], *L.N[b], t, a, b] for a, b, t in STEPS]},
            "lifts": [{"x": x, "stops": sorted(s), "lock": L.LOCK["requires"] if x == L.N[L.LOCK["a"]][0] else ""} for x, s in shafts.items()], "metro": list(L.N["地铁口"]), "signs": SIGNS, "lookup": LOOKUP}
