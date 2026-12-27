#!/usr/bin/env python3
"""把设计那边写好的警察（陶瓦镇、集市）抄进 data/world.json 的 planets.sand.police。设计改了就重跑一次，别手改 world.json 里那一段。
读 ../docs/砂岩星球/陶瓦镇其余部分.json、集市.json 的 police。块还没搭的那些人、摊子先放着，游戏里找不到块会跳过，搭好就自己出来。
顺手改一处：坐着的人面前那只罐子画在桌子中间偏他那边，手也在那边翻东西，所以只用外侧两格。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT.parent / "docs/砂岩星球"
out = {"officers": [], "tables": [], "out": [], "stalls": [], "flags": []}
for f in ("陶瓦镇其余部分.json", "集市.json"):
    raw = json.loads((DOCS / f).read_text())["police"]
    mine = raw["for_world_json"]
    corner = {}                                                     # 旗子只有星球坐标：从同一块别的东西推出块的左上角
    x = lambda v: v[0] if isinstance(v, list) else v
    y = lambda s: s["y"] if "y" in s else s["at"][1]
    flat = lambda p: [q for o in p["officers"] for q in o["posts"]] + p["tables"] + p["out"] + p["stalls"]
    for a, b in zip(flat(raw), flat(mine)):
        assert a["block"] == b["area"], (a, b)
        corner[a["block"]] = (round(x(a["at"]) - x(b["at"]), 1), round(y(a) - y(b), 1))
    for k in ("officers", "tables", "out", "stalls"):
        out[k] += mine[k]
    for s in raw["flags"]:
        cx, cy = corner[s["block"]]
        out["flags"].append({"area": s["block"], "at": round(s["at"] - cx, 1), "y": round(s["y"] - cy, 1)})
for t in out["tables"]:
    t.pop("by", None)
    if len(t["slots"]) == 6:
        s = t["slots"]
        t["slots"] = [[a[0] + d, a[1]] for a in (s[0], s[3]) for d in (-2, 7)]

line = lambda v: json.dumps(v, ensure_ascii=False)
text = '   "police": {\n' + ",\n".join(f'    "{k}": [\n' + ",\n".join("     " + line(v) for v in out[k]) + "\n    ]" for k in out) + "\n   },\n"
p = ROOT / "data/world.json"
s = p.read_text()
s = re.sub(r'   "police": \{\n.*?\n   \},\n', "", s, flags=re.S)
i = s.index('   "map": "res://planets/data/maps/sand.json",\n')
s = s[:i] + text + s[i:]
json.loads(s)
p.write_text(s)
print({k: len(v) for k, v in out.items()})
