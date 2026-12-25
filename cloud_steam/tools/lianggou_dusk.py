#!/usr/bin/env python3
"""凉沟的傍晚（只有新画面有）：读 ../云/art/sand_town/凉沟/傍晚/（只读），出
  art/newlook/lianggou_dusk/          顶掉白天的两张（1_亮缝、外_天），和点亮的灯、窗十小块。原样拷，不改颜色
  data/maps/sand_lg_dusk.json         每层傍晚乘什么颜色、哪张顶掉哪张、灯放在哪。scripts/lianggou.gd 的 dusk() 读
白天的图和数归 lianggou_make.py，这里一样都不碰。画的人改了傍晚就重跑：python3 -B tools/lianggou_dusk.py，再导入、check_blocks.py。
不开 Godot 看一屏：tools/lianggou_look.py 后面加 --晚 几成（1 = 全黑下来）。"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "../云/art/sand_town/凉沟/傍晚", ROOT / "art/newlook/lianggou_dusk"
read = lambda p: json.loads(p.read_text())
D, G = read(SRC / "傍晚.json"), read(ROOT / "data/maps/sand_lg.json")["gou"]
ROOMS = {h["id"]: f"{f.parent.name}/{h['id']}" for f in sorted((ROOT / "art/areas").glob("sand_lg_*/walk.json")) for h in read(f)["houses"]}
used = set()


def take(name, size):
    p = OUT / name
    im = Image.open(SRC / name).convert("RGBA")
    assert list(im.size) == list(size), f"{name} 是 {im.size}，该是 {size}"
    used.add(p); p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or Image.open(p).size != im.size or Image.open(p).convert("RGBA").tobytes() != im.tobytes(): im.save(p)
    return "res://" + str(p.relative_to(ROOT))


day = {q["n"]: q for q in G["far"] + G["out"]}
swap = {n: day[n] | dict(pic=take(n + ".png", day[n]["size"])) for n in ("1_亮缝", "外_天")}
# 不跟着「近」的那些，各跟哪一种。亮 = 一点不暗（画好的傍晚、自己发光的火）
tones = dict.fromkeys([*swap, "火苗", "吊灯1", "吊灯2"], "亮") | {"2_远崖": "远", "3_中崖": "远", "4_近崖": "近崖", "倒影1": "缝影", "倒影2": "远", "倒影3": "远", "倒影4": "近崖"}
tones |= {q["n"]: "外" for q in G["out"] if q["n"] not in tones}
lamps = [dict(n="灯_" + q["n"], pic=take(q["图"], q["size"]), size=q["size"], cells=1, at=q["at"], z=["main", 1]) | ({"fades": ROOMS[q["屋"]]} if q["屋"] else {}) for q in D["灯"]]
book = dict(_comment="tools/lianggou_dusk.py 生成，别手改。凉沟的傍晚，scripts/lianggou.gd 的 dusk() 读。坐标是沟坐标，镜头 = 镜头左上角。names / table = 镜头 y → 每一种傍晚乘什么；deep = 地底下换成的颜色；deep_at = 哪儿算地底下：黑道和水道（y 过 1400，x 880 → 480），泉眼底下（x 1400 → 1060、y 2060 → 2200）；reach = 走出凉沟多远换回镇上的：往西 x、坐筐往下 y、往东 x",
            names=D["乘色"]["层名"], table=D["乘色"]["表"], deep=D["乘色"]["地底"], deep_at=dict(west=[880, 480], below=1400, spring_x=[1400, 1060], spring_y=[2060, 2200]),
            reach=dict(west=[-240, 0], down=[2700, 2883], east=[2760, 3000]), tones=tones, swap=swap, lamps=lamps)
assert book["names"] == ["近", "前", "远", "近崖", "外", "缝影"], "层名变了，lianggou.gd 的 dusk() 要跟着看一遍"
(ROOT / "data/maps/sand_lg_dusk.json").write_text(json.dumps(book, ensure_ascii=False, indent=1) + "\n")
for p in OUT.rglob("*.png"):
    if p not in used: p.unlink(); p.with_name(p.name + ".import").unlink(missing_ok=True)
print(f"凉沟傍晚：{len(used)} 张图 {sum(Image.open(p).size[0] * Image.open(p).size[1] * 4 for p in used) / 1048576:.1f} MB，{len(tones)} 层另乘，灯 {len(lamps)} 块")
