#!/usr/bin/env python3
"""第三天换了地方的人站得住吗：python3 -B 打通路/第三天_核.py [出图.png]。不开 Godot，只读 cloud_steam。数在 第三天.json。
查：脚底下有没有路（差 6 像素以内；来回走的两头跟着坡，放宽到 26）；和同一段别的人横着叠不叠；原来那一条找不找得到；图里有没有那个动作。
出图：背景借 cloud_steam/tools/town_map.py，每人一格，屋里的是进了屋的样子。"""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); OUT = sys.argv[1] if len(sys.argv) > 1 else ""; sys.argv = ["第三天_核.py"]
from 路 import LINES, STEAM, M
AT = {b["id"]: b["at"] for b in M["blocks"]}; D = json.loads((H / "第三天.json").read_text())
W = json.loads((STEAM / "data/world.json").read_text())["planets"]["sand"]; ALL = W["residents"] + W["patrols"]; ZH = dict(morning="早上", noon="晌午", afternoon="下午", evening="傍晚")
for g in json.loads((STEAM / "data/maps/sand_new.json").read_text()).get("people", []):
    for r in ALL:
        if (r["area"], r["name"], r.get("when")) == (g["area"], g["name"], g["when"]): r.update(at=g["at"], y=g["y"])
look = lambda w: json.loads((STEAM / f"art/patrol/{w}/{w}.json").read_text()); xy = lambda r, k="at": (r[k] + AT[r["area"]][0], r["y"] + AT[r["area"]][1])
def span(r):
    f, a = look(r["who"])["frame"][0], look(r["who"])["anchor"][0]; half = 24 if f > 80 else 13; x = [xy(r, k)[0] for k in ("at", "from", "to") if k in r]
    return min(x) - half, max(x) + half
def ground(x, y): return min((abs(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) - y) for _, _, pts, half in LINES if not half for p, q in zip(pts, pts[1:]) if p[0] != q[0] and min(p[0], q[0]) <= x <= max(p[0], q[0])), default=999)
bad = 0; crews = {}
for p in ZH:
    new = [r for r in D["new"] if p in r["when"]]; crew = [r for r in ALL if r["area"] in AT and p in r.get("when", ZH) and r["name"] not in {n["name"] for n in new} and not (r.get("if") in D["flags"]) and r.get("unless") not in ("pump_gone", "ji_cellar_open")]; crews[p] = new + crew
    for r in new:
        old = [q for q in ALL if q["name"] == r["name"] and p in q.get("when", ZH)]; far = max([ground(*xy(r))] + [ground(*xy(r, k)) - 20 for k in ("from", "to") if k in r]); a = look(r["who"])["anims"]; note = []
        if far > 6: note.append(f"脚底离路 {far:.0f}")
        if r.get("act", "idle") not in a or r.get("base", "idle") not in a: note.append("没这个动作")
        for q in new + crew:
            if q is not r and abs(xy(q)[1] - xy(r)[1]) < 40 and min(span(r)[1], span(q)[1]) - max(span(r)[0], span(q)[0]) > 0: note.append("挨着 " + q["name"])
        bad += bool(note); print(ZH[p], r["name"], r["area"][5:], r["at"], "离路 %.1f" % far, "｜原来在", "、".join(f"{q['area'][5:]} {q['at']}" for q in old) or "哪儿都不在", "｜", "；".join(note) or "行")
print("不行的", bad)
if OUT:
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 15); cells = []
    for place, part in [("集市", "morning"), ("集市", "noon"), ("集市", "afternoon"), ("集市", "evening"), ("暗渠", "noon"), ("暗渠", "afternoon"), ("陶瓦镇", "noon"), ("陶瓦镇", "evening")]:
        sys.argv = ["town_map.py", place, part, "--newlook", "--通"] + ["--傍晚"] * (part == "evening"); src = STEAM / "tools/town_map.py"; T = {"__name__": "town", "__file__": str(src)}; exec(compile(src.read_text(), "town_map.py", "exec"), T)
        def stands(r):      # 拼图里那一处没有地的（新开的地方、要打通才有的）不画
            try: T["person"]({k: v for k, v in r.items() if k not in ("if", "unless")}); return True
            except (ValueError, StopIteration, KeyError): print("  拼图里画不了", ZH[part], r["name"], r["area"][5:], r["at"]); return False
        here = [r for r in crews[part] if T["PLACES"][place](r["area"]) and stands(r)]
        T["PART"] = part; T["P"] = {"residents": [{k: v for k, v in r.items() if k not in ("if", "unless")} for r in here], "patrols": []}; pics = {}
        for r in [r for r in D["new"] if part in r["when"] and T["PLACES"][place](r["area"])]:
            inside = bool(r.get("house") or r.get("fades"))
            if inside not in pics: pics[inside] = T["whole"](inside).convert("RGB")
            x, y = xy(r); x, y = int(x - T["X0"]), int(y - T["Y0"]); c = pics[inside].crop((x - 200, y - 130, x + 200, y + 40)); d = ImageDraw.Draw(c); s = f"{ZH[part]} {r['name']}"; d.rectangle((0, 0, d.textlength(s, font=F) + 8, 20), fill=(40, 24, 30)); d.text((4, 2), s, fill=(255, 240, 220), font=F); cells.append(c)
    im = Image.new("RGB", (400 * 3 + 16, 174 * -(-len(cells) // 3)), (30, 20, 26))
    for i, c in enumerate(cells): im.paste(c, (i % 3 * 408, i // 3 * 174))
    im.save(OUT)
