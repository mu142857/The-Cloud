#!/usr/bin/env python3
"""把一颗星球的块全拼起来，出一张整图：python3 tools/town_map.py → docs/陶瓦镇_整张.png。上半是外面，下半是进屋以后（前墙都去掉），地图原大。
全照 data/maps/sand.json、各块的 walk.json 和 data/world.json 的人画，前后次序和 scripts/town.gd 一样；最前面那层草（front）不画。"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
M = json.loads((ROOT / "data/maps/sand.json").read_text())
P = json.loads((ROOT / "data/world.json").read_text())["planets"]["sand"]
B = []
for b in M["blocks"]:
    d = ROOT / "art/areas" / b["id"]
    B.append(dict(id=b["id"], x=b["at"][0], y=b["at"][1], d=d, w=json.loads((d / "walk.json").read_text())))
X0, Y0 = min(b["x"] for b in B), min(b["y"] for b in B)
W, H = max(b["x"] + b["w"]["size"][0] for b in B) - X0, max(b["y"] + b["w"]["size"][1] for b in B) - Y0
home = next(b for b in B if b["id"] == M["home"])


def person(s):
    who = ROOT / "art/patrol" / s["who"] / s["who"]
    k = json.loads(who.with_suffix(".json").read_text())
    (fw, fh), (ax, ay), n = k["frame"], k["anchor"], k["cols"]
    f = (k["anims"].get(s.get("act") or ("sleep" if s.get("kind") == "rest" else "idle")) or k["anims"]["idle"])["frames"][0]
    c = Image.open(who.with_suffix(".png")).convert("RGBA").crop((f % n * fw, f // n * fh, f % n * fw + fw, f // n * fh + fh))
    if s.get("facing", 1) < 0: c, ax = c.transpose(Image.FLIP_LEFT_RIGHT), fw - 1 - ax
    b = next(b for b in B if b["id"] == s["area"])
    ys = [p[0][1] + (p[1][1] - p[0][1]) * (s["at"] - p[0][0]) / (p[1][0] - p[0][0]) for q in b["w"]["paths"] if q["kind"] != "ladder" for p in zip(q["points"], q["points"][1:]) if min(p[0][0], p[1][0]) <= s["at"] <= max(p[0][0], p[1][0]) and p[0][0] != p[1][0]]
    y = min(ys, key=lambda v: abs(v - s["y"]))
    return c, b["x"] - X0 + s["at"] - ax, b["y"] - Y0 + round(y) + 1 - s.get("lift", 0) - ay


def whole(open_):
    im = Image.open(home["d"] / "sky.png").convert("RGBA").resize((W, H), Image.NEAREST)
    far = Image.open(home["d"] / "plain.png").convert("RGBA")
    for x in range((home["x"] - X0) % far.width - far.width, W, far.width): put(im, far, x, home["y"] - Y0)
    def pic(b, n, at=(0, 0)):
        f = b["d"] / (n + ".png")
        if f.exists(): put(im, Image.open(f).convert("RGBA"), b["x"] - X0 + round(at[0]), b["y"] - Y0 + round(at[1]))
    for n in ("cliff", "upper", "lower", "main"):
        for b in B:
            for l in b["w"]["layers"]:
                if l["name"] == n: pic(b, n, l.get("at", (0, 0)))
    def houses(*parts):
        for part in parts:
            for b in B:
                for h in b["w"].get("houses", []): pic(b, f"houses/{h['id']}/{part}", h["at"])
    def props(inside):
        for b in B:
            for p in b["w"].get("props", []):
                if bool(p.get("house")) != inside or (open_ and p.get("fades")): continue
                for tail in ("_影", ""): pic(b, f"props/{p.get('file', p['id'])}{tail}", p["at"])
    def folk(inside):
        for s in P["residents"] + P["patrols"]:
            if bool(s.get("house")) == inside and not (open_ and s.get("fades")): put(im, *person(s))
    houses("屋身", "室内", "漏光")
    props(True); folk(True)
    if not open_: houses("前墙")
    props(False); folk(False)
    if not open_: houses("前景")
    return im


def put(im, t, x, y):
    x, y = int(x), int(y)
    im.alpha_composite(t.crop((max(0, -x), max(0, -y), t.width, t.height)), (max(0, x), max(0, y)))


if __name__ == "__main__":
    both = Image.new("RGB", (W, H * 2 + 12), (25, 24, 40))
    both.paste(whole(False).convert("RGB"), (0, 0)); both.paste(whole(True).convert("RGB"), (0, H + 12))
    both.save(ROOT / "docs/陶瓦镇_整张.png")
    print(f"docs/陶瓦镇_整张.png：{both.size}")
