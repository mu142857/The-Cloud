#!/usr/bin/env python3
"""每天多一点.json 里写的站得住吗：python3 -B 打通路/每天多一点_核.py。不开 Godot，只读。
查：脚底离路多远（站着的 6 像素以内，来回走的两头 26 以内）；同一段有没有别人挨着；图和动作在不在；要的旗子游戏里有没有人立；门有没有门扇的图；货有没有图。"""
import json, re
from pathlib import Path
from 路 import LINES, STEAM, M, L, N
H = Path(__file__).resolve().parent; D = json.loads((H / "每天多一点.json").read_text()); bad = 0
AT = {b["id"]: b["at"] for b in M["blocks"] + L["blocks"]}
ALL = json.loads((STEAM / "data/world.json").read_text())["planets"]["sand"]; ALL = ALL["residents"] + ALL.get("patrols", [])
look = lambda w: json.loads((STEAM / f"art/patrol/{w}/{w}.json").read_text())
def ground(x, y): return min((abs(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) - y) for _, _, pts, half in LINES if not half for p, q in zip(pts, pts[1:]) if p[0] != q[0] and min(p[0], q[0]) <= x <= max(p[0], q[0])), default=999)
def span(r):
    x = [r[k] + AT[r["area"]][0] for k in ("at", "from", "to") if k in r]; half = 24 if look(r["who"])["frame"][0] > 80 else 13; return min(x) - half, max(x) + half
code = "".join(p.read_text() for p in list((STEAM / "scripts").glob("*.gd")) + list((STEAM / "data").rglob("*.json")))
for k, (day, need) in ((k, v) for k, v in D["攒着"].items() if k != "_"):
    ok = need in code; bad += not ok; print(f"第 {day} 天起 {k}，先要 {need}", "有" if ok else "没人立")
for r in D["new"]:
    o = AT[r["area"]]; note = []; a = look(r["who"])["anims"]; y = r["y"] + o[1]
    for k in ("at", "from", "to"):
        if k in r and (d := ground(r[k] + o[0], y)) > (26 if "from" in r else 6): note.append(f"{k} 离路 {d:.0f}")
    if r.get("act", "idle") not in a or "from" in r and "walk" not in a: note.append("没这个动作")
    for q in ALL + D["new"]:
        if q is r or q.get("area") not in AT or q["name"] == r["name"] or not set(q.get("when", r["when"])) & set(r["when"]): continue
        if any(e["name"] == r["name"] and e.get("area") == r["area"] and e["at"] == r["at"] and set(e.get("when", [])) & set(r["when"]) for e in ALL): continue      # 原来就站这儿的，旁边是谁早就定了
        if abs(q["y"] + AT[q["area"]][1] - y) < 40 and min(span(r)[1], span(q)[1]) > max(span(r)[0], span(q)[0]): note.append(f"挨着 {q['name']} {q['area'][5:]} {q['at']}（{q.get('if', '')}/{q.get('unless', '')}）")
    bad += bool(note); print(r["name"], r["area"][5:], r["at"], "离路 %.1f" % ground(r["at"] + o[0], y), "｜原来同一段在", [f"{q['area'][5:]} {q['at']}" for q in ALL if q["name"] == r["name"] and set(q.get("when", [])) & set(r["when"])], "；".join(note) or "行")
doors = json.loads((STEAM / "data/doors.json").read_text())["houses"]
for h, f in D["doors"].items():
    kinds = [d.get("kind") for d in doors[h]["doors"]]; ok = "木" in kinds and f in D["攒着"]; bad += not ok; print("门", h, kinds, "行" if ok else "不行")
items = {i for g in D["goods"].values() for q in g.values() if isinstance(q, dict) for i in q["stock"]} | {f["item"] for f in D["finds"].values()}
for i in sorted(items):
    ok = (STEAM / f"art/items/{i}.png").exists(); bad += not ok; print("货", i, "图在" if ok else "没图")
for k, f in D["finds"].items(): print("地上", k, f["at"], "离路 %.1f" % ground(*f["at"]), "离飞船 %.0f" % abs(f["at"][0] - N["sand_zhenxi/飞船"][0]))
print("不行的", bad)
