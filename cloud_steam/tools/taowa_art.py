#!/usr/bin/env python3
"""把陶瓦镇其余几块（「槐树下」以外）的正式图从 ../云/art/sand_town/（只读）接进 art/areas/，登记到各块的 正式.json。
画的人交一批就重跑一次：python3 tools/taowa_art.py，再 tools/gt_headless.sh 100 日志 --import，再 python3 tools/town_map.py 出整图。
没交的继续用色块（tools/taowa_build.py 出的）；尺寸对不上、有半透明像素的不接，列出来让画的人改，这里不动图。
去哪找：房子 <id>/{屋身,室内,前墙}.png；小物件 小物件/ 或 陶瓦镇/<块>/props/；整层 陶瓦镇/<块>/<层>.png。
"""
import json, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "../云/art/sand_town"
AREAS = ROOT / "art/areas"
# 地形（整层的图和 陶瓦镇/ 里的小物件）已经交了的块。画的人还在改的别写进来，不然会接到半截的
LAND = ["sand_zhenxi", "sand_yaopo", "sand_shaichang", "sand_tukeng", "sand_tu_xi", "sand_tu_zhong", "sand_tu_dong", "sand_lan_xi", "sand_lan_dong"]
# 碎瓦坡标杆：这两块的 main 用它的（里面已经有 陶瓦镇/ 那张的改动）
SLOPE = {"sand_yaopo": "标杆_碎瓦坡/main.png", "sand_tukeng": "标杆_碎瓦坡/main_土坑.png"}
bad, todo = [], []

for f in sorted(AREAS.glob("sand_*/walk.json")):
    blk = f.parent.name
    if blk not in LAND: continue                                   # 集市、暗渠的房子 id 有几个和镇上的重名，没交图之前别去找
    if blk == "sand_huaishu": continue                              # 那块是 tools/huaishu_art.py
    w = json.loads(f.read_text())
    got = {}

    def take(name, src):
        """src 里第一个有的拿来；要和色块一样大，只有全透明 / 不透明"""
        p = next((SRC / q for q in src if (SRC / q).exists()), None)
        old = AREAS / blk / (name + ".png")
        if p is None:
            if old.exists(): todo.append(f"{blk}/{name}")
            return
        im = Image.open(p).convert("RGBA")
        want = Image.open(old).size if old.exists() else im.size
        if im.size != want: bad.append(f"{p.relative_to(SRC)} 是 {im.size[0]}×{im.size[1]}，该是 {want[0]}×{want[1]}"); return
        if not set(im.getchannel("A").tobytes()) <= {0, 255}: bad.append(f"{p.relative_to(SRC)} 有半透明的像素"); return
        got[name] = p.read_bytes()

    land = [f"陶瓦镇/{blk}/"] if blk in LAND else []
    if blk in SLOPE: take("main", [SLOPE[blk]])
    if blk == "sand_yaopo": got["feet"] = (SRC / "标杆_碎瓦坡/feet.png").read_bytes()      # 脚边的草和松瓦，章鱼的新画法（--newocto）才用
    for l in w["layers"]:
        if l["speed"][0] < 1 or not (AREAS / blk / (l["name"] + ".png")).exists(): continue      # 天和远景用「槐树下」那套
        if l["name"] == "main" and blk in SLOPE: continue
        take(l["name"], [d + l["name"] + ".png" for d in land])
    for h in w["houses"]:
        for part in ("屋身", "室内", "前墙"): take(f"houses/{h['id']}/{part}", [f"{h['id']}/{part}.png"])
    for p in w["props"]:
        n = p.get("file", p["id"])
        src = [d + f"props/{n}.png" for d in land] + [f"小物件/{n}.png"]
        take(f"props/{n}", src)
        shade = next((SRC / q.replace(".png", "_影.png") for q in src if (SRC / q).exists()), None)
        if shade and shade.exists(): got[f"props/{n}_影"] = shade.read_bytes()
    for n, b in got.items():
        p = AREAS / blk / (n + ".png")
        if not p.exists() or p.read_bytes() != b: p.write_bytes(b)
    if got: (AREAS / blk / "正式.json").write_text(json.dumps(sorted(got), ensure_ascii=False, indent=1))
    if got: print(f"{blk}: 接好 {len(got)} 张")
print(f"还是色块的 {len(todo)} 张：" + "、".join(todo) if todo else "全是正式图了")
if bad: print("对不上的：\n" + "\n".join(bad))
sys.exit(bool(bad))
