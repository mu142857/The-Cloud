#!/usr/bin/env python3
"""警察和偷窃小游戏的试手场地：一条街，上面有棚顶，下面有后巷。只用来试，不进正式地图。全是色块，小物件借「槐树下」的。
造 art/areas/yard_a、yard_b、yard_c 和 data/maps/police_yard.json。改了数重跑这个，再 --import 一次。
进去：/Applications/Godot.app/Contents/MacOS/Godot --path . -- --planet=sand --map=res://data/maps/police_yard.json
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
W, H = 1440, 540
ST, UP, DN = 300, 200, 404                 # 街面、棚顶、后巷
LX, RX = 300, 2450                         # 上棚顶的梯子，西头一架、东头一架
LD, RD = 340, 2410                         # 下后巷的梯子：和上面的错开，不然按住 ↓ 从棚顶一路滑进后巷
HOUSES = json.loads((ROOT / "art/areas/sand_huaishu/walk.json").read_text())
SIZE = {p.stem: Image.open(p).size for p in (ROOT / "art/areas/sand_huaishu/props").glob("*.png")}

THINGS = [("大缸", 196), ("粮袋", 372), ("旧背筐", 600), ("水桶", 706), ("大背筐", 812), ("没铺的瓦", 930), ("大缸", 1046), ("旧背筐", 1150), ("粮袋", 1262),
          ("大背筐", 1490), ("水桶", 1600), ("大缸", 1716), ("没铺的瓦", 1830), ("旧背筐", 1950), ("粮袋", 2060), ("大缸", 2176), ("水桶", 2300), ("大背筐", 2380)]
LOW = [("水桶", 700), ("大缸", 1100), ("旧背筐", 1650), ("粮袋", 2100)]

nodes = {"西头": (8, ST), "西梯": (LX, ST), "西棚": (LX, UP), "下西梯": (LD, ST), "西巷": (LD, DN), "东梯": (RX, ST), "东棚": (RX, UP), "下东梯": (RD, ST), "东巷": (RD, DN), "屋门口": (2640, ST), "东头": (3 * W - 8, ST)}
legs = [("西头", "西梯", "walk"), ("西梯", "下西梯", "walk"), ("下西梯", "下东梯", "walk"), ("下东梯", "东梯", "walk"), ("东梯", "屋门口", "walk"), ("屋门口", "东头", "walk"), ("西棚", "东棚", "platform"), ("西巷", "东巷", "walk")]
stairs = [("西梯", "西棚"), ("下西梯", "西巷"), ("东梯", "东棚"), ("下东梯", "东巷")]
src = next(h for h in HOUSES["houses"] if h["id"] == "gang")        # 管事的那间屋借缸婆家
dx, dy = 2640 - src["enter"], ST - src["rooms"][0][3]
house = dict(src, at=[src["at"][0] + dx, src["at"][1] + dy], rooms=[[r[0] + dx, r[1] + dy, r[2] + dx, r[3] + dy] for r in src["rooms"]], enter=2640)

INK, DIRT, WALL, CLOTH, POLE = (58, 36, 52), (186, 122, 88), (206, 152, 112), [(196, 92, 70), (226, 190, 140)], (110, 66, 56)
main = Image.new("RGBA", (3 * W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(main)
d.rectangle((0, ST, 3 * W, H), fill=DIRT + (255,))
d.rectangle((0, ST, 3 * W, ST + 3), fill=(222, 168, 124, 255))
d.rectangle((LX - 30, ST + 26, RX + 30, DN - 1), fill=(92, 56, 62, 255))                    # 后巷：桥洞一样的暗廊子
for x in range(LX + 60, RX, 180): d.rectangle((x, ST + 26, x + 14, DN - 1), fill=(122, 76, 70, 255))
d.rectangle((LX - 30, DN, RX + 30, DN + 3), fill=(168, 108, 84, 255))
for i, x in enumerate(range(LX - 10, RX + 10, 60)):                                             # 布棚：平的，正面看
    w = min(60, RX + 10 - x)
    d.rectangle((x, UP, x + w - 1, UP + 9), fill=CLOTH[i % 2] + (255,))
    d.polygon([(x, UP + 10), (x + w - 1, UP + 10), (x + w / 2, UP + 16)], fill=CLOTH[i % 2] + (255,))
for x in range(LX + 50, RX, 240): d.rectangle((x, UP + 10, x + 3, ST - 1), fill=POLE + (255,))
for a, b in stairs:
    x, y0, y1 = nodes[a][0], min(nodes[a][1], nodes[b][1]), max(nodes[a][1], nodes[b][1])
    for px in (x - 7, x + 6): d.rectangle((px, y0, px + 1, y1 - 1), fill=INK + (255,))
    for y in range(y0 + 4, y1, 8): d.rectangle((x - 7, y, x + 7, y + 1), fill=INK + (255,))
d.rectangle((1386, ST - 22, 1424, ST - 1), fill=(150, 88, 66, 255)); d.rectangle((1384, ST - 25, 1426, ST - 22), fill=(222, 168, 124, 255))       # 摊子
d.rectangle((500, ST - 26, 545, ST - 23), fill=(150, 96, 150, 255))                         # 查人的桌子，盖着一块紫布
for x in (503, 539): d.rectangle((x, ST - 22, x + 3, ST - 1), fill=POLE + (255,))
d.rectangle((452, ST - 78, 454, ST - 1), fill=POLE + (255,)); d.polygon([(455, ST - 78), (482, ST - 70), (455, ST - 62)], fill=(126, 78, 140, 255))   # 警察旗
sky = Image.new("RGB", (480, 270), (244, 206, 160))
sd = ImageDraw.Draw(sky)
for i, c in enumerate([(238, 194, 156), (246, 208, 160), (250, 222, 176)]): sd.rectangle((0, i * 90, 480, i * 90 + 89), fill=c)
plain = Image.new("RGBA", (640, H), (0, 0, 0, 0))
pd = ImageDraw.Draw(plain)
for x, w, h in ((20, 150, 90), (230, 90, 130), (380, 190, 70)): pd.rectangle((x, 250 - h, x + w, 420), fill=(222, 166, 138, 255))
pd.rectangle((0, 250, 640, H), fill=(214, 154, 126, 255))

blocks = [("yard_a", 0), ("yard_b", W), ("yard_c", 2 * W)]          # 第三块是空街：走到那儿，西头的人才会下场
for bid, x0 in blocks:
    out = ROOT / "art/areas" / bid
    out.mkdir(parents=True, exist_ok=True)
    inside = lambda x: x0 <= x < x0 + W
    book = dict(_comment="tools/yard_make.py 造的，别手改", size=[W, H], spawn="西头" if x0 == 0 else "东头", wall_h=90, nodes={n: [x - x0, y] for n, (x, y) in nodes.items() if inside(x)}, paths=[], moves=[], props=[], houses=[],
                layers=[dict(name="sky", speed=[0, 0]), dict(name="plain", speed=[0.12, 1], repeat=True), dict(name="main", speed=[1, 1]), dict(name="front", speed=[1.25, 1])])
    for a, b, kind in legs:
        (xa, y), (xb, _) = nodes[a], nodes[b]
        lo, hi = max(xa, x0), min(xb, x0 + W)
        if hi <= lo: continue
        na, nb = a if xa >= x0 else f"缝{y}", b if xb <= x0 + W else f"缝{y}"
        for n, x in ((na, lo), (nb, hi)): book["nodes"].setdefault(n, [x - x0, y])
        book["paths"].append(dict(a=na, b=nb, kind=kind, points=[[lo - x0, y], [hi - x0, y]]))
    for a, b in stairs:
        if inside(nodes[a][0]): book["paths"].append(dict(a=a, b=b, kind="ladder", points=[book["nodes"][a], book["nodes"][b]]))
    for k, (n, x) in enumerate(THINGS + LOW):
        w, h = SIZE[n]
        y = ST if k < len(THINGS) else DN
        if inside(x): book["props"].append(dict(id=f"{n}{k}", file=n, at=[x - x0 - w // 2, y - h]))
    if x0 == W: book["houses"].append(dict(house, at=[house["at"][0] - x0, house["at"][1]], rooms=[[r[0] - x0, r[1], r[2] - x0, r[3]] for r in house["rooms"]], enter=house["enter"] - x0))
    (out / "walk.json").write_text(json.dumps(book, ensure_ascii=False, indent=1))
    main.crop((x0, 0, x0 + W, H)).save(out / "main.png")
    Image.new("RGBA", (1800, H), (0, 0, 0, 0)).save(out / "front.png")
    if x0 == 0: sky.save(out / "sky.png"); plain.save(out / "plain.png")

ALL, Z = ["morning", "noon", "afternoon"], "场地"
def pair(name, area, at, a, b, when, face):
    return [dict(id=name + s, type="beat", pair=name, zone=Z, posts=[dict(when=when, area=area, at=at, y=ST, **{"from": a, "to": b}, facing=face, act="walk")]) for s in ("甲", "乙")]
post = lambda act, *when: dict(when=list(when), area="yard_a", at=470, y=ST, facing=-1, act=act)
police = dict(
    officers=pair("一队", "yard_a", 1000, 620, 1330, ALL, 1) + pair("二队", "yard_b", 600, 60, 800, ALL[1:], 1) + [
        dict(id="查人的", type="check", zone=Z, posts=[post("stand", "morning"), post("sit", "noon"), post("nap", "afternoon")]),
        dict(id="管事的", type="boss", zone=Z, posts=[dict(when=ALL, area="yard_b", at=round(house["rooms"][0][2] - W - 24), y=ST, facing=-1, act="sit", house="gang")])],
    tables=[dict(id="桌子", zone=Z, area="yard_a", at=[500, ST - 26], size=[46, 26], slots=[[506 + 7 * i, ST - 26] for i in range(6)])],
    out=[dict(zone=Z, area="yard_a", at=80, y=ST, facing=1)],
    stalls=[dict(id="罐子摊", owner="jar_seller", area="yard_a", at=1412, y=ST, stand=1366, bag=[1424, ST - 6], when=ALL)])
residents = [dict(area="yard_a", name="卖罐子的", who="sand_counter", at=1412, y=ST, facing=-1, act="count", times=2, idle=3)]
(ROOT / "data/maps/police_yard.json").write_text(json.dumps(dict(_comment="试手感的场地，tools/yard_make.py 造的，不是正式地图", home="yard_a",
    blocks=[dict(id=b, at=[x, 0], pics="res://art/areas/sand_huaishu/") for b, x in blocks], cast=dict(residents=residents, patrols=[], police=police)), ensure_ascii=False, indent=1))
print("场地造好了：3 块，4320×540")
