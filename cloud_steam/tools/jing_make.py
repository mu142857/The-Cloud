#!/usr/bin/env python3
"""陶瓦镇「跨块的图」：8 层背景和牛车、碎瓦坡的后二 / 后一 / 最前、贴在房子周围的一层层东西。
从 ../云/art/sand_town/（只读）裁掉空边拷进 art/jing/，数写进 data/maps/sand_jing.json。画的人改了图就重跑：
  python3 tools/jing_make.py，再 tools/gt_headless.sh 100 日志 --import。
谁在谁前面照 标杆_镇里/_层/说明.json 和 标杆_碎瓦坡/层.json；坐标一律是「槐树下」那块的（世界减 1960, 460）。
第 91～100 遍的（下街_沉、叠顶、各处的 _沉、屋里_*）还没点头，也拷进来了，但标了 later，游戏加 --later 才画。
"""
import json, shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "../云/art/sand_town"
OUT = ROOT / "art/jing"
BG, PO, ZH = SRC / "背景", SRC / "标杆_碎瓦坡", SRC / "标杆_镇里"
read = lambda p: json.loads(p.read_text())
used = set()


def put(src, name, cut=True):
    """拷一张，裁掉四边的空。返回 [路径, 裁掉的左上, 大小]"""
    im = Image.open(src).convert("RGBA")
    box = im.getbbox() if cut else (0, 0, *im.size)
    p = OUT / (name + ".png")
    p.parent.mkdir(parents=True, exist_ok=True)
    new = im.crop(box)
    if not p.exists() or Image.open(p).size != new.size or Image.open(p).convert("RGBA").tobytes() != new.tobytes(): new.save(p)
    used.add(p)
    return "res://" + str(p.relative_to(ROOT)), box[:2], list(new.size)


# ---------------------------------------------------------------- 背景
far = {"zero": [-2060, 199], "reach": [-2060, 3660, -290, 480], "layers": [], "roads": {}, "carts": []}
for l in read(BG / "层.json")["层"]:
    pic, _, size = put(BG / f"{l['名']}.png", "远/" + l["名"], False)
    assert size == [l["宽"], l["高"]], l
    far["layers"].append({"name": l["名"], "pic": pic, "speed": l["速"], "at": [l["x"], l["y"]], **({"loop": True} if l.get("左右循环") else {})})
road = read(BG / "路.json")
for k in ("西", "东"): far["roads"][k] = road[k]
for c in read(BG / "件.json")["件"]:
    pic, _, _ = put(BG / f"{c['名']}.png", "远/" + c["名"], False)
    side = "东" if c["翻"] else "西"
    far["carts"].append({"layer": c["层"], "pic": pic, "w": c["帧宽"], "h": c["帧高"], "cells": c["帧数"], "ms": c["毫秒"], "speed": c["像素每秒"], "x": c["例x"] + c["帧宽"] // 2, "dir": 1 if c["翻"] else -1, "road": side})

# ---------------------------------------------------------------- 跨块的大图，从后往前
wide = []


def add(layer, src, name, at, over, **more):
    pic, cut, size = put(src, name)
    wide.append({"layer": layer, "pic": pic, "at": [at[0] + cut[0], at[1] + cut[1]], "size": size, "over": over, **more})


L = ZH / "_层"
where = lambda n: read(L / f"{n}.json")
layer = lambda n, over, **more: add(n.split("_")[0], L / f"{n}.png", "镇/" + n, where(n), over, **more)
bits = {}
for n, b in read(ZH / "件.json").items(): bits.setdefault(b["层"], []).append((n, b))
def bit(kind, over):
    for n, b in bits.pop(kind): add(n, ZH / f"件/{n}.png", "镇/件/" + n, [b["x"], b["y"]], over)

po = {l["文件"][:-4]: l for l in read(PO / "层.json")["层"]}
def slope(n, over): add(n, PO / f"{n}.png", "坡/" + n, [1440 + po[n]["at"][0], -270 + po[n]["at"][1]], over, ref=1440, speed=po[n]["speed"][0])

for n, v in (("后二", .6), ("后一", .82)):
    slope(n, [n, 0])
    layer(n, [n, 0], ref=2590, speed=v)
layer("崖影", ["upper", 1])
layer("街后", ["upper", 2])
layer("树影", ["lower", 1])
PLACES = {"坡顶": "peng", "车马店": "che", "通铺": "pu", "粮仓": "liang tuo", "鸽子房": "shu", "竹架": "", "缸婆": "gang mian", "拉坯铺": "pi yan", "龙窑": "yao", "晒场": ""}
BLOCK = {"che": "sand_zhenxi", "pu": "sand_yaopo", "peng": "sand_yaopo", "yao": "sand_yaopo"}
home = lambda h: {"fades": f"{BLOCK.get(h, 'sand_huaishu')}/{h}"} if h else {}
for p in PLACES: layer(p + "_后", ["lower", 2])
bit("屋后", ["lower", 3])
layer("下街_沉", ["lower", 4], later=True)
layer("叠顶", ["lower", 5], later=True)
layer("叠顶_沉", ["lower", 6], later=True)
layer("剖影", ["main", 0])
for h in ("gang", "mian", "pi", "che"):
    layer(f"屋里_{h}_物", ["main", 2], inside=True, later=True)
    for t in ("影", "光"): layer(f"屋里_{h}_{t}", ["main", 3], inside=True, later=True)
bit("影下", ["main", 7])
layer("墙根", ["main", 7])
for part in ("影", "沉", "墙"):
    for p, hs in PLACES.items():
        cut = [h for h in hs.split() if (L / f"{p}_{part}_{h}.png").exists()]
        for h in cut: layer(f"{p}_{part}_{h}", ["main", 7], **home(h), **({"later": True} if part == "沉" else {}))
        if not cut and (L / f"{p}_{part}.png").exists(): layer(f"{p}_{part}", ["main", 7], **home(hs), **({"later": True} if part == "沉" else {}))
for n, h in (("屋影_面铺", "mian"), ("屋影_拉坯铺", "pi")): layer(n, ["main", 7], **home(h))
bit("人后", ["main", 8])
for p in PLACES:
    if (L / f"{p}_前.png").exists(): layer(p + "_前", ["main", 10])
bit("人前", ["main", 10])
slope("最前", ["最前", 0])
layer("最前_上街", ["最前", 0], ref=2590, speed=1.35, cam_y=[-9999, 30])
layer("最前_树下", ["最前", 0], ref=2590, speed=1.35, cam_y=[165, 9999])
assert not bits, bits.keys()
for w in wide:                                      # 最前面的剪影底边是平的：镜头再往下就露出来了（下地洞、下坑），先淡掉
    if w["over"][0] == "最前": w["cam_y"] = [w.get("cam_y", [-9999])[0], min(w.get("cam_y", [0, 9999])[1], w["at"][1] + w["size"][1] - 270)]

for p in OUT.rglob("*.png"):
    if p not in used: p.unlink(); p.with_name(p.name + ".import").unlink(missing_ok=True)
left = {p.stem for p in L.glob("*.png")} - {Path(w["pic"]).stem for w in wide}
rows = lambda a: "[\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in a) + "\n ]"
(ROOT / "data/maps/sand_jing.json").write_text('{\n "_comment": "tools/jing_make.py 生成，不要手改。写法看 scripts/backdrop.gd（far）和 scripts/stream.gd 的 wides（wide）",\n "slots": ["后二", "后一"],\n "far": '
    + json.dumps(far, ensure_ascii=False) + ',\n "wide": ' + rows(wide) + "\n}\n")
mb = sum(w["size"][0] * w["size"][1] * 4 for w in wide) / 1048576
fm = sum(Image.open(ROOT / l["pic"][6:]).size[0] * Image.open(ROOT / l["pic"][6:]).size[1] * 4 for l in far["layers"]) / 1048576
print(f"背景 {len(far['layers'])} 层 {fm:.0f} MB（一直在），牛车 {len(far['carts'])} 辆；跨块的大图 {len(wide)} 张 {mb:.0f} MB，走近了才读，其中 {sum('later' in w for w in wide)} 张要加 --later")
print("没用上的（切开过的整张）：" + "、".join(sorted(left)))
