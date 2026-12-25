#!/usr/bin/env python3
"""陶瓦镇逆光新样子（main.newlook）的图：把 ../云/art/sand_town/逆光/（只读）里的地面、崖面、小物件和 沙漠房子/成品/ 里的房子拷进 art/newlook/areas/，
文件夹和文件名跟 art/areas/ 一模一样。游戏开着 newlook 时，scripts/stream.gd 的 look() 先找这里，没有才用旧的，所以画好多少换多少。
画的人改了图就重跑：python3 -B tools/newlook_art.py，再 python3 -B tools/jing_make.py（背景、跨块的图、光柱）、python3 -B tools/touch_make.py --逆光、
tools/gt_headless.sh 100 日志 --import、python3 -B tools/ground_make.py。
房子接哪几栋看 data/maps/sand_new.json 的 houses：新图比旧图大，位置和屋顶的走线也在那里。要接下一栋，把它的 at 和走线写进去再跑。
屋里的小物件有「_光」的（照着光的样子）一起拷，scripts/town.gd 决定什么时候用。
"""
import json, sys
import fresh
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "../云/art/sand_town/逆光"
OLD, OUT = ROOT / "art/areas", ROOT / "art/newlook/areas"
BLOCKS = {"sand_huaishu": "槐树下", **{b: f"陶瓦镇/{b}" for b in ("sand_zhenxi", "sand_yaopo", "sand_shaichang", "sand_tukeng", "sand_tu_xi", "sand_tu_zhong", "sand_tu_dong", "sand_lan_xi", "sand_lan_dong", "sand_ganji")}}
HOUSE = ROOT / "../云/art/sand_town/沙漠房子/成品"
PARTS = ("屋身", "补瓦", "室内", "漏光", "前墙", "前景")        # 和 scripts/town.gd 的 PARTS 一样
bad, keep, wrote = [], set(), 0


def take(src, blk, name, like=None):
    """要和旧图一样大（like = 和这个大小一样），只有全透明 / 不透明"""
    global wrote
    old = OLD / blk / (name + ".png")
    if not src.exists(): return False
    if not like and not old.exists(): return False
    im = Image.open(src).convert("RGBA")
    like = like or Image.open(old).size
    if im.size != tuple(like): bad.append(f"{src.parent.name}/{src.name} 是 {im.size}，该是 {tuple(like)}"); return False
    if not set(im.getchannel("A").tobytes()) <= {0, 255}: bad.append(f"{src.parent.name}/{src.name} 有半透明的像素"); return False
    p = OUT / blk / (name + ".png"); keep.add(p); p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_bytes() != src.read_bytes(): p.write_bytes(src.read_bytes()); wrote += 1
    return True


for blk, d in BLOCKS.items():
    w = json.loads((OLD / blk / "walk.json").read_text())
    layers = [l["name"] for l in w["layers"] if l["speed"][0] >= 1 and (OLD / blk / (l["name"] + ".png")).exists()]
    got = [n for n in layers if take(SRC / d / f"{n}.png", blk, n)]
    if (SRC / "标杆_碎瓦坡/feet.png").exists() and blk == "sand_yaopo": take(SRC / "标杆_碎瓦坡/feet.png", blk, "feet")
    props = sorted({p.get("file", p["id"]) for p in w["props"]})
    lit = [n for n in props if take(SRC / f"小物件/{n}.png", blk, f"props/{n}") or take(SRC / d / f"props/{n}.png", blk, f"props/{n}")]
    print(f"{blk}：地面 {'、'.join(got) or '没有'}（还是旧的：{'、'.join(n for n in layers if n not in got) or '没有'}），小物件 {len(lit)}/{len(props)}" + (f"，还是旧的：{'、'.join(n for n in props if n not in lit)}" if len(lit) < len(props) else ""))
    for n in lit:                                    # 照着光的那张要和平常那张轮廓一样，盖上去才严实
        a, b = SRC / f"小物件/{n}_光.png", OUT / blk / f"props/{n}.png"
        if a.exists() and take(a, blk, f"props/{n}_光", Image.open(b).size) and Image.open(a).convert("RGBA").getchannel("A").tobytes() != Image.open(b).convert("RGBA").getchannel("A").tobytes(): bad.append(f"{n}_光 和 {n} 的轮廓不一样")
CORNER = {b["id"]: b["at"] for b in json.loads((ROOT / "data/maps/sand.json").read_text())["blocks"]}
for blk, h in fresh.houses():
    say = json.loads((HOUSE / h / "说明.json").read_text())
    at = fresh.FRESH[blk]["houses"][h]["at"]
    if [at[0] + CORNER[blk][0], at[1] + CORNER[blk][1]] != say["at"]: bad.append(f"{h} 该摆在镇子坐标 {say['at']}，sand_new.json 写的是块里 {at}")
    had = [p for p in PARTS if (OLD / blk / "houses" / h / f"{p}.png").exists()]
    got = [p for p in PARTS if take(HOUSE / h / f"{p}.png", blk, f"houses/{h}/{p}", say["画布"])]
    if got != had: bad.append(f"{h} 的图对不上：旧的有 {had}，新的有 {got}")
    print(f"{blk} 的 {say['名']}：{'、'.join(got)}")
for blk in fresh.FRESH: bad += fresh.faults(blk)
for p in OUT.rglob("*.png"):
    if p not in keep: p.unlink(); p.with_name(p.name + ".import").unlink(missing_ok=True)
print(f"一共 {len(keep)} 张，这次新换 {wrote} 张")
if bad: print("对不上的：\n" + "\n".join(bad))
sys.exit(bool(bad))
