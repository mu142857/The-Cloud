"""站在屋子前面、墙开了却不跟着让开的人和东西；门口半身以内站着的人。python3 -B 谁挡着.py"""
from 六刻 import *
W = json.loads(Path("data/world.json").read_text())["planets"]["sand"]; J = json.loads(Path("data/maps/sand_jing.json").read_text())["wide"]
for key in BOOK["houses"]:
    if key.startswith("sand_lg"): continue
    h = house(key); r = h["rooms"]; a, b, t, d = min(q[0] for q in r), max(q[2] for q in r), min(q[1] for q in r), max(q[3] for q in r); doors = [BOOK["houses"][key]["doors"][i] for i in range(len(h["all"]))]; mid = [h["at"][0] + (q["hole"][0] + q["hole"][2]) / 2 for q in doors]
    for s in W["residents"] + W["patrols"]:
        if s["area"] not in BLOCKS or "at" not in s: continue
        o = BLOCKS[s["area"]]; x, y = o[0] + s["at"], o[1] + s["y"]
        if not (a - 12 < x < b + 12 and t < y < d + 14): continue
        near = min(abs(x - m) for m in mid); inn = bool(s.get("house"))
        if not inn and not s.get("fades"): print("人 不让开", h["name"], s["who"], "镇", x, y, s.get("when"), "离门", near, s.get("act") or s.get("kind"))
        elif near < 26: print("人 靠着门", h["name"], s["who"], "屋里" if inn else "屋外", "镇", x, y, s.get("when"), "离门", near)
    for bk in [h["b"]]:
        for p in h["w"].get("props", []):
            if p.get("house") or p.get("fades"): continue
            f = R / f"art/newlook/areas/{bk}/props/{p.get('file', p['id'])}.png"; f = f if f.exists() else R / f"art/areas/{bk}/props/{p.get('file', p['id'])}.png"
            if not f.exists(): continue
            w_, h_ = pic(f).size; x, y = h["o"][0] + p["at"][0], h["o"][1] + p["at"][1]
            if x + w_ > a + 2 and x < b - 2 and y + h_ > t + 4 and y < d - 3: print("物 不让开", h["name"], p["id"], "镇", x, y, (w_, h_), p.get("when"))
    for w in J:
        if w["over"][0] != "main" or w["over"][1] < 4 or w.get("speed", 1) != 1 or w.get("fades") or w.get("look", "new") != "new" or w.get("add"): continue
        x, y = w["at"]; w_, h_ = w["size"]
        if x + w_ > a + 2 and x < b - 2 and y + h_ > t + 4 and y < d - 3:
            im = np.array(pic(R / w["pic"].removeprefix('res://planets/')).convert("RGBA"))[:h_, :w_, 3]; Y, X = np.nonzero(im); n = int(((X + x > a) & (X + x < b) & (Y + y > t) & (Y + y < d)).sum())
            if n > 30: print("宽 不让开", h["name"], w["pic"].split("/")[-1], w["at"], w["size"], w["over"], "盖住", n, w.get("when"))
