#!/usr/bin/env python3
"""暗渠新样子（main.newlook）的光、水、木盆和 7 号水闸：读 ../docs/砂岩星球/暗渠.json 和 ../art/sand_town/逆光/暗渠/水闸/（都只读），
写 data/maps/sand_qu_new.json（给 scripts/under.gd、sluice.gd）和 art/newlook/anqu/ 里的图。旧样子的 data/maps/sand_qu.json 归 anqu_build.py，不碰。
画的人改了水闸，或者 暗渠.json 改了光、灯、木盆，就重跑：python3 -B tools/anqu_new.py，再 --import。
地面、小物件归 newlook_art.py，水、波光、灯火、近岸归 jing_make.py；这里只管会跟着水闸变的和坐得上去的。坐标都从暗渠的左上角算。"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "../docs/砂岩星球/暗渠.json").read_text())
OLD = json.loads((ROOT / "data/maps/sand_qu.json").read_text())
SRC, OUT = ROOT / "../art/sand_town/逆光/暗渠/水闸", ROOT / "art/newlook/anqu"
Z = json.loads((SRC / "位置.json").read_text())
used = set()


def column(name):
    """几格竖着排成一张（横排会超过 4096 宽）"""
    q, n = Z[name], Z[name].get("帧", 1)
    fs = [SRC / f"{name}.png"] if n == 1 else [next(f for f in (SRC / f"{name}_{i:02d}.png", SRC / f"{name}_{i}.png") if f.exists()) for i in range(n)]
    im = Image.new("RGBA", (q["宽"], q["高"] * n))
    for i, f in enumerate(fs):
        t = Image.open(f).convert("RGBA")
        assert t.size == (q["宽"], q["高"]) and set(t.getchannel("A").tobytes()) <= {0, 255}, f
        im.paste(t, (0, i * q["高"]))
    if "叠亮" in q.get("放法", ""): a = np.array(im); a[a[..., :3].sum(-1) == 0] = 0; im = Image.fromarray(a)
    p = OUT / f"{name}.png"; p.parent.mkdir(parents=True, exist_ok=True); used.add(p)
    if not p.exists() or Image.open(p).convert("RGBA").tobytes() != im.tobytes(): im.save(p)
    return {"pic": "res://planets/" + str(p.relative_to(ROOT)), "cells": n, "size": [q["宽"], q["高"]], **({"at": [q["x"], q["y"]]} if "x" in q else {})}


K, W = Z["开闸"], Z["浪头"]
assert K["一共"] == 25 == len(K["闸板往上提"]) and K["毫秒"] == 100 and len(W["左上角"]) == W["帧"] == 18 == len(W["前沿x"]), "开闸的拍数变了，sluice.gd 跟着改"
assert (Z["喷"]["帧"], Z["涨水"]["帧"], Z["退水"]["帧"], Z["沟落"]["帧"], Z["漏水"]["帧"], Z["开闸水光"]["帧"]) == (16, 8, 10, 9, 8, 8)
sluice = dict(flag="lg_sluice", sec=2.4, beat=0.1, up=K["闸板往上提"], fall=[7, 0.9], front=W["前沿x"], crest=W["左上角"], gate=[4838, 4872],
              pics={k: column(k) for k in ("闸板", "漏水", "开闸光", "开闸水光", "沟落", "涨水", "退水", "浪头", "喷", "余_水", "余_石")})

line = D["water"]["main"]
DAY = ["morning", "noon", "afternoon", "evening"]
lamps = [{k: l[k] for k in ("x", "y", "when")} for l in D["lamps"]]
tao = json.loads((ROOT / "../art/sand_town/沙漠房子/成品/tao/说明.json").read_text())      # 淘家窗里那盏：暗渠.json 只写了傍晚，新房子里白天也点着，位置照新图
home = [l for l in lamps if abs(l["x"] - tao["at"][0] - tao["灯"][0]["灯"][0]) < 12]
assert len(home) == 1 and home[0]["when"] in (["evening"], DAY), home
home[0] |= {"y": tao["at"][1] + tao["灯"][0]["灯"][1], "when": DAY}
for l in lamps:
    if l["when"] == DAY: l["painted"] = True
ride = D["rides"][0]
# 凉沟：闸外那段水路接在前头，泉眼停着一只。图是 tools/lianggou_make.py 出的，先跑它
G = json.loads((ROOT / "../docs/砂岩星球/凉沟.json").read_text())
LG = json.loads((ROOT / "data/maps/sand_lg.json").read_text())["gou"]
gx, gy = G["joins"]["at"]["凉沟放进暗渠那一圈"]
lock = next(q for q in G["locks"] if q["id"] == "水闸")
shut, go = lock["closed"]["ride"], lock["open"]["ride"]
to = lambda pts: [[round(x + gx, 2), round(y + gy, 2)] for x, y in pts]
path = to(go["path"]) + ride["path"]
assert go["speed"] == ride["speed"] and [gx + 30 + 8, gx + shut["stop"]] == sluice["gate"], "凉沟的闸和暗渠的对不上"
far = dict(home=gx + go["path"][0][0], zone=[gx, 480, 1700, 420], stop=gx + shut["stop"], slow=shut["speed"], wob=12, line=to(LG["water"]["line"]), row=LG["tub"]["row"], back=LG["tub"]["back"], rim=LG["tub"]["rim"])
p = OUT / "木盆.png"; used.add(p); im = Image.open(ROOT / "../art/sand_town/会动/暗渠_木盆.png").convert("RGBA")      # sand-air 画的，上下各多 8 行，中心没动
if not p.exists() or Image.open(p).convert("RGBA").tobytes() != im.tobytes(): im.save(p)
tub = "res://planets/" + str(p.relative_to(ROOT))
old_roof = {l["x"]: l["roof"] for l in OLD["lights"]}
out = dict(_comment="tools/anqu_new.py 生成，别手改。写法看 scripts/under.gd、sluice.gd 开头", block="sand_qu_s1", painted=True, dark=OLD["dark"],
           lights=[dict({k: v for k, v in l.items() if k not in ("note", "through_old")}, roof=l.get("roof", old_roof[l["x"]])) for l in D["lights"]],
           lamps=lamps,
           water=[dict(line=line, deep=18, flow=0)], fish=dict(line=D["water"]["pond"], count=OLD["fish"]["count"]),
           tub=dict(OLD["tub"], pic=tub, path=path, speed=ride["speed"], bumps=ride["bumps"], far=far), sluice=sluice)
(ROOT / "data/maps/sand_qu_new.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
for p in OUT.glob("*.png"):
    if p not in used: p.unlink(); p.with_name(p.name + ".import").unlink(missing_ok=True)
print(f"水闸 {len(sluice['pics'])} 张图；光 {len(out['lights'])} 口井、灯 {len(out['lamps'])} 盏；木盆停在 {out['tub']['berths']}")
