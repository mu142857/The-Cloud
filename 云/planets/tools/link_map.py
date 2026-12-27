#!/usr/bin/env python3
"""按 data/world.json 画一颗星球的区域连接图：python3 tools/link_map.py canyon → docs/连接图_canyon.png。改了门以后重跑一次。"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
planet = sys.argv[1] if len(sys.argv) > 1 else "canyon"
world = json.load(open("data/world.json", encoding="utf-8"))
P = world["planets"][planet]
font = ImageFont.truetype("fonts/PixelFont_ui.ttf", 24)
small = ImageFont.truetype("fonts/PixelFont_ui.ttf", 12)
links = [l for l in P["links"] if l.get("open", True)]
split = lambda s: s.split(".")

# 离出发点几扇门 = 第几列
depth = {P["start"]: 0}
queue = [P["start"]]
while queue:
    a = queue.pop(0)
    for l in links:
        for x, y in ((l["a"], l["b"]), (l["b"], l["a"])):
            if split(x)[0] == a and split(y)[0] not in depth:
                depth[split(y)[0]] = depth[a] + 1
                queue.append(split(y)[0])
cols = {}
for a in P["areas"]:
    cols.setdefault(depth.get(a, 0), []).append(a)

CW, GAP, PAD = 460, 110, 40
box, im_of = {}, {}
height = 0
for c in sorted(cols):
    y = PAD + 40
    for a in cols[c]:
        b = json.load(open(f"art/areas/{a}/walk.json", encoding="utf-8"))
        m = Image.new("RGBA", tuple(b["size"]), (203, 183, 200, 255))
        m.alpha_composite(Image.open(f"art/areas/{a}/main.png").convert("RGBA"))
        k = CW / b["size"][0]
        im_of[a] = m.resize((CW, round(b["size"][1] * k)), Image.LANCZOS)
        box[a] = (PAD + c * (CW + GAP), y, k, b["nodes"])
        y += im_of[a].height + 100
    height = max(height, y - 60)
out = Image.new("RGB", (PAD * 2 + len(cols) * CW + (len(cols) - 1) * GAP, height), (38, 32, 44))
d = ImageDraw.Draw(out)
for a, (x, y, k, nodes) in box.items():
    out.paste(im_of[a].convert("RGB"), (x, y))
    d.rectangle((x - 1, y - 1, x + CW, y + im_of[a].height), outline=(150, 130, 150))
    d.text((x, y - 32), world["words"].get(a, [a])[0], font=font, fill=(246, 227, 199))
    d.text((x + CW, y - 18), a, font=small, fill=(170, 150, 170), anchor="ra")


def pt(s):
    a, n = split(s)
    x, y, k, nodes = box[a]
    return x + nodes[n][0] * k, y + nodes[n][1] * k


COL = [(255, 214, 102), (120, 220, 210), (255, 140, 120), (170, 230, 130), (200, 170, 255), (120, 180, 255)]
for i, l in enumerate(links):
    p, q, c = pt(l["a"]), pt(l["b"]), COL[i % len(COL)]
    d.line((p, q), fill=c, width=3)
    for (x, y), s in ((p, l["a"]), (q, l["b"])):
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=c, outline=(38, 32, 44))
        t = split(s)[1]
        w = d.textlength(t, font=small)
        tx = min(max(x - w / 2, 4), out.width - w - 4)
        d.rectangle((tx - 3, y + 9, tx + w + 3, y + 25), fill=(38, 32, 44))
        d.text((tx, y + 10), t, font=small, fill=c)
x, y = pt(f"{P['start']}.{P['entry']}")
d.text((x, y - 40), "出发", font=small, fill=(38, 32, 44), anchor="mm")
d.polygon(((x - 7, y - 28), (x + 7, y - 28), (x, y - 14)), fill=(38, 32, 44))
os.makedirs("docs", exist_ok=True)
open("docs/.gdignore", "w").close()
out.save(f"docs/连接图_{planet}.png")
print(f"docs/连接图_{planet}.png", out.size)
