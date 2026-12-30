"""图纸 → 地图数据：每块一份 walk.json、大地图 oscar_mall.json、会动的东西 oscar_mall_life.json。画面和走路用的是同一份 layout.py"""
import json, numpy as np
from pathlib import Path
from . import layout as L, kit, far, water, people as PP, front as FR, near, comp, lift as LF
from .tower import TX, TY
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
         "actions": [{"at": full(lk["from"]), "other": full(lk["a"]), "flag": lk["requires"], "kind": "打开", "pic": {"pic": "res://planets/art/oscar/mall/闸门.png", "cells": LF.GATEN, "ms": 110, "at": [x - LF.GATEW // 2, y - LF.GATEH]}}]}
    blocks[block_of(L.N["地铁口"])]["spawn"] = "地铁口"
    return blocks, m
# 走到门口才出的名字：[左, 右, 脚底 y, 哪个词]
SIGNS = [[722, 948, 1380, "antique"], [1000, 1176, 1380, "soap"], [3392, 3524, 1350, "kaka"], [3700, 4060, 1350, "exchange"], [4456, 4546, 1450, "member"], [2310, 2490, 1040, "tower"]]
LOOKUP = [[2090, 2710, 1040], [2130, 2670, 1190]]                     # 站在这几段按住 ↑ 抬头看塔顶：[左, 右, 脚底 y]
def life(i):
    pal = []; key = lambda k, g: pal.index((k, g)) if (k, g) in pal else pal.append((k, g)) or len(pal) - 1; mv, st = [], []
    for k, x0, x1, y, v, p, g in PP.MOVERS: law = isinstance(k, str); mv.append([int(law), PP.LAW.index(int(k[2:])) if law else k, x0, x1, y or -1, v, p, key("律师" if law else k, g)])
    for k, x, y, d, g in PP.STAND: st.append([k, x, y, d, key(k, g)])
    fr = []
    for n, x, dx, y, up in FR.PLACE:
        im = i["前_" + n]; ax, ay = FR.spot(n, x, dx, y, up, im.height); fr.append([n, x, dx, y, int(ay)])
    solid = {}
    for n in FR.PIECES:
        a = np.array(i["前_" + n])[..., 3] > 0; h, w = a.shape; solid[n] = {"size": [w, h], "hang": n in FR.HANG, "sway": n in ("电线", "铜灯", "晾衣"), "rows": ["".join("#" if a[y:y + 8, x:x + 8].mean() > .3 else "." for x in range(0, w, 8)) for y in range(0, h, 8)]}
    dry = [list(q) for q in L.DRY]
    shafts = {}
    for a, b, k in L.CLIMB:
        if k == "lift": shafts.setdefault(L.N[a][0], set()).update([L.N[a][1], L.N[b][1]])
    d = {"_comment": "tools/oscar_mall_art.py 生成，别手改", "far": {n: list(v) for n, v in far.LAYERS.items()}, "tower": {"at": [TX, TY], "mid": L.MID, "far": list(comp.TOWER_FAR), "room": {"at": [TX - 12, 97 - TY], "size": [25, 69], "bar": "#%02x%02x%02x" % i["塔"].getpixel((TX, 110 - TY))[:3]}}, "water": {"at": [water.X0, water.Y0], "cells": [3, 4], "fps": 12},
         "people": {"cell": [PP.CW, PP.CH], "walk": PP.WALK, "idle": PP.IDLE, "law_cell": [i["律"].width // 8, i["律"].height // len(PP.LAW)], "lamps": [list(q) for q in kit.LAMPS], "movers": mv, "stand": st, "bridge": [list(q) for q in L.BRIDGE]},
         "front": {"speed": FR.SP, "kinds": solid, "place": fr}, "steps": {"speed": CARRY, "list": [[*L.N[a], *L.N[b], t, a, b] for a, b, t in comp.STEPS]}, "wet": [list(q) for q in near.WET], "dry": dry,
         "lifts": [{"x": x, "stops": sorted(s), "lock": L.LOCK["requires"] if x == L.N[L.LOCK["a"]][0] else ""} for x, s in shafts.items()], "metro": list(L.N["地铁口"]), "signs": SIGNS, "lookup": LOOKUP}
    return d, pal
def dyes(i):
    """路人色.png：一行一种人在一个地方的颜色，三格是最暗、最亮、受光边"""
    from PIL import Image
    return Image.fromarray(np.stack([PP.dye(g, 0 if k == "律师" else k) for k, g in life(i)[1]]).astype(np.uint8))
