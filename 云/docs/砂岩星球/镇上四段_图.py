#!/usr/bin/env python3
"""陶瓦镇的人四段各站哪：python3 -B 镇上四段_图.py [输出.png]（用带 Pillow 的那个 python）。不开 Godot。
人照 cloud_steam/data/world.json，背景借 cloud_steam/tools/town_map.py 拼的「都进了屋」那张，所以屋里屋外的人都看得见。光没有分时段，只有傍晚换了天。
顺带查：每段谁不在、站的地方有没有地、两个人叠没叠。"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; STEAM = H.parents[2] / "cloud_steam"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else H / "镇上四段_站位图.png"
sys.path.insert(0, str(STEAM / "tools")); sys.argv = ["town_map.py", "陶瓦镇", "noon", "--newlook", "--傍晚"]
T = {"__name__": "town", "__file__": str(STEAM / "tools/town_map.py")}; exec(compile((STEAM / "tools/town_map.py").read_text(), "town_map.py", "exec"), T)
AREA = ("sand_huaishu", "sand_zhenxi", "sand_yaopo", "sand_tukeng", "sand_shaichang"); PART = {"morning": "早上", "noon": "晌午", "afternoon": "下午", "evening": "傍晚"}
W = json.loads((STEAM / "data/world.json").read_text())["planets"]["sand"]; ALL = [r for r in W["residents"] + W["patrols"] if r["area"] in AREA and "if" not in r]      # 带 if 的是后来才换过去的（第三天、路通了以后），这张只画头一天
NAMES = list(dict.fromkeys(r["name"] for r in ALL)); X0, Y0 = T["X0"], T["Y0"]; F = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 15); BIG = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 26)
BOX = [(-1080, -90, 1860, 590), (3700, 200, 4040, 590)]                      # 镇子，和瓜棚那一角
wide = sum(b[2] - b[0] for b in BOX) + 12; rows = []
at = {b["id"]: (b["x"], b["y"]) for b in T["B"]}
for part, zh in PART.items():
    who = [r for r in ALL if part in r.get("when", PART)]
    T["PART"] = part; T["EVENING"] = part == "evening"; T["P"] = {"residents": [{k: v for k, v in r.items() if k != "fades"} for r in who], "patrols": []}
    # 屋里的先画、屋外的后画，和游戏里一样
    pic = T["whole"](True).convert("RGB"); d = ImageDraw.Draw(pic); tags = []
    for r in who:
        c, x, y = T["person"](r); x0, y0, x1, y1 = c.getbbox(); tags.append((r["name"], x + x0, y + y0, x + x1, y + y1, bool(r.get("house"))))
        foot = y + T["json"].loads((STEAM / f"art/patrol/{r['who']}/{r['who']}.json").read_text())["anchor"][1] - 1 + Y0 - at[r["area"]][1]
        if abs(foot - r["y"]) > 14: print(f"{zh} {r['name']}：写的 y {r['y']}，脚底下的地在 {foot}，差太多")
    gone = [n for n in NAMES if n not in {r["name"] for r in who}]; print(zh, "在场", len({r["name"] for r in who}), "不在的：", "、".join(gone) or "没有")
    for i, p in enumerate(tags):
        for q in tags[i + 1:]:
            w = min(p[3], q[3]) - max(p[1], q[1]); h = min(p[4], q[4]) - max(p[2], q[2])
            if w > 6 and h > 6: print(f"  {zh} 叠着：{p[0]} 和 {q[0]}，横着叠 {w}")
    put = []
    for n, x0, y0, x1, y1, inside in sorted(tags, key=lambda t: t[1]):
        w = d.textlength(n, font=F); x, y = (x0 + x1 - w) // 2, y0 - 21
        while any(abs(y - v) < 19 and x < u + k + 4 and u < x + w + 4 for u, v, k in put): y -= 19
        put.append((x, y, w)); d.rectangle((x - 3, y - 1, x + w + 3, y + 17), fill=(40, 24, 30) if not inside else (120, 70, 30)); d.text((x, y), n, fill=(255, 240, 220), font=F)
    line = Image.new("RGB", (wide, max(b[3] - b[1] for b in BOX) + 36), (30, 20, 26)); x = 0
    ImageDraw.Draw(line).text((10, 3), f"{zh}　（深底 = 在外头，棕底 = 在屋里；右边一小块是土坑东边的瓜棚）", fill=(255, 226, 190), font=BIG)
    for b in BOX: line.paste(pic.crop((b[0] - X0, b[1] - Y0, b[2] - X0, b[3] - Y0)), (x, 36)); x += b[2] - b[0] + 12
    rows.append(line)
o = Image.new("RGB", (wide, sum(r.height for r in rows))); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save(OUT)
move = {n: {(r["area"], r["at"]) for r in ALL if r["name"] == n} for n in NAMES}
print("换过地方的", sum(len(v) > 1 for v in move.values()), "个；没换的：", "、".join(n for n, v in move.items() if len(v) == 1), "｜", OUT.name, o.size)
