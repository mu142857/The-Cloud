#!/usr/bin/env python3
"""凉沟的傍晚（只有新画面有）：读 ../art/sand_town/凉沟/傍晚/（只读），出
  art/newlook/lianggou_dusk/          顶掉白天的两张（1_亮缝、外_天），点亮的灯、窗十小块，三家屋里的傍晚。原样拷，不改颜色
  data/maps/sand_lg_dusk.json         每层傍晚乘什么颜色、哪张顶掉哪张、灯放在哪。scripts/lianggou.gd 的 dusk() 读
白天的图和数归 lianggou_make.py，这里一样都不碰。画的人改了傍晚就重跑：python3 -B tools/lianggou_dusk.py，再导入、check_blocks.py。
不开 Godot 看一屏：tools/lianggou_look.py 后面加 --晚 几成（1 = 全黑下来）。"""
import json
from pathlib import Path
from PIL import Image
import moved

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "../art/sand_town/凉沟/傍晚", ROOT / "art/newlook/lianggou_dusk"
read = lambda p: json.loads(p.read_text())
D, G = read(moved.held(SRC / "傍晚.json")), read(ROOT / "data/maps/sand_lg.json")["gou"]
ROOMS = {h["id"]: f"{f.parent.name}/{h['id']}" for f in sorted((ROOT / "art/areas").glob("sand_lg_*/walk.json")) for h in read(f)["houses"]}
used = set()
# 屋里吊着的（葱头、布、葱把）抠出来会晃了，傍晚这张也要用抠过的那份，不然看见两份。游戏里那份 件.json 装上了才换，没装就照旧用整张
CUT, HUNG = SRC.parent / "踩上去会动/抠好的", ROOT / "art/newlook/踩上去会动/屋里/件.json"
hung = {t["layer"].split("@")[1].split("/")[1] for t in (read(HUNG)["things"] if HUNG.exists() else []) if t["layer"].startswith("in@sand_lg") and any("eve" in g for g in t.get("bits", []))}


def wider(im):
    """和 lianggou_make.py 的 wider 一样：右边、上头接长，太阳往镇上那个挪的时候不露边。上头多接 28 行：傍晚镇上的太阳落得低，挪得多"""
    import numpy as np
    a = np.array(im); a = np.concatenate([a, a[:, ::-1][:, 1:49]], 1); return Image.fromarray(np.concatenate([a[1:29][::-1], a], 0))


def take(name, size, im=None):
    p = OUT / name
    im = im or Image.open(moved.held(SRC / name)).convert("RGBA")
    assert list(im.size) == list(size), f"{name} 是 {im.size}，该是 {size}"
    used.add(p); p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or Image.open(p).size != im.size or Image.open(p).convert("RGBA").tobytes() != im.tobytes(): im.save(p)
    return "res://planets/" + str(p.relative_to(ROOT))


day = {q["n"]: q for q in G["far"] + G["out"]}
swap = {n: day[n] | dict(pic=take(n + ".png", day[n]["size"], wider(Image.open(SRC / (n + ".png")).convert("RGBA")) if n == "外_天" else None)) for n in ("1_亮缝", "外_天")}
swap["沙梁"] = G["way"]["dune"]["eve"]                               # 盖住小镇的那道沙梁，颜色已经是最后的（lianggou_make.py 拷的）
# 不跟着「近」的那些，各跟哪一种。亮 = 一点不暗（画好的傍晚、自己发光的火）
tones = dict.fromkeys([*swap, "火苗", "炉火_茶棚", "吊灯1", "吊灯2"], "亮") | {"2_远崖": "远", "3_中崖": "远", "4_近崖": "近崖", "倒影1": "缝影", "倒影2": "远", "倒影3": "远", "倒影4": "近崖"}
tones |= {q["n"]: "外" for q in G["out"] if q["n"] not in tones}
# 坐吊篮一路身后的集市：布过去以后后头就是镇上的天，颜色照镇上傍晚的（data/sun.json 的 远、景），最远两层跟着「远」，近两层跟着「景」，中间那层取一半
EVE = read(ROOT / "data/sun.json")["时段"]["evening"]; mid = [round((a + b) / 2, 3) for a, b in zip(EVE["远"], EVE["景"])]
own = {"望远": EVE["远"], "望中": mid, "望近": EVE["景"], "望檐": [round(v * k, 3) for v, k in zip(EVE["景"], (.97, .94, .93))]}
tones |= {q["n"]: q["with_"] for q in G["way"]["layers"]}
tones["沙梁_傍晚"] = "亮"      # 看图工具照图名查颜色
# 远崖底下豁口里的谷、瀑布、河（sand-key）：天跟旁边的亮缝一样暖，不跟着绿崖那档「远」，不然是一块灰粉
own |= {"远谷": [0.91, 0.745, 0.53]}; tones |= {n: "远谷" for n in ("远谷", "远瀑", "远河") if n in day}
# 十盏灯会晃的那份（sand-air 画的，云/art/sand_town/会动/灯/）：一格一格竖着排，第一格就是原来那张。茶灶那盏照拆出去会晃的茶棚重画过，放在茶罐前面
FLAME = {q["n"]: q for q in read(SRC.parent.parent / "会动/灯/灯.json")}


def lamp(q):
    n = "灯_" + q["n"]; f = FLAME[n]; w, h = f["size"]; assert len(f["ms"]) == f["cells"], n
    return dict(n=n, pic=take(n + ".png", [w, h * f["cells"]], Image.open(SRC.parent.parent / f"会动/灯/{n}.png").convert("RGBA")), size=[w, h], cells=f["cells"], at=f["at"], z=f.get("z", ["main", 1]), ms=f["ms"])


lamps = [lamp(q) | ({"fades": ROOMS[q["屋"]]} if q["屋"] else {}) for q in D["灯"]]
# 三家屋里：和白天那张一样大、一个轮廓，盖在它上面，进了那间屋才露（scripts/lianggou.gd 当灯一样管，露不露反过来）。次序：屋 → 水光 → 小东西 → 人 → 前墙
WALK = {f.parent.name: read(f) for f in (ROOT / "art/areas").glob("sand_lg_*/walk.json")}
pile = {}                                            # 白天是哪张图 → 傍晚画成几张。桌上的葱白天画在桌子那张里，傍晚分开给的，拼回去
for q in D["屋里"]:
    if q["顶掉"] == "火苗": lamps.append(dict(n=q["图"][:-4], pic=take(q["图"], [q["size"][0], q["size"][1] * q["cells"]]), size=q["size"], cells=q["cells"], at=q["at"], z=["main", 3], ms=q["ms"], room=ROOMS[q["屋"]])); continue      # 屋里那盏小油灯的火，盖在屋子那张上面
    pile.setdefault((q["屋"], {"件_桌上的葱": "件_葱家的小桌"}.get(q["顶掉"], q["顶掉"])), []).append(q)
HOME = SRC.parent.parent / "屋里摆设/傍晚"                # 姥姥家添的两件（sand-things），傍晚那张是 sand-air 给的，写法不一样，换成一样的
for q in read(HOME / "件.json"): pile[q["house"], "件_" + q["id"]] = [dict(q, 图=HOME / q["图"], at=[q["镇"][i] - G["at"][i] for i in (0, 1)])]
for (h, over), qs in pile.items():
    b = ROOMS[h].split("/")[0]
    d = next(p for p in WALK[b]["houses" if over == "室内" else "props"] if p["id"] == (h if over == "室内" else over[2:]))
    old = Image.open(ROOT / "art/newlook/areas" / b / (f"houses/{h}/室内.png" if over == "室内" else f"props/{d['id']}.png")).convert("RGBA")
    block = next(k for k in read(ROOT / "data/maps/sand_lg.json")["blocks"] if k["id"] == b)
    at = [d["at"][i] + block["at"][i] - G["at"][i] for i in (0, 1)]
    im = Image.new("RGBA", old.size)
    for q in qs:
        cut = CUT / f"傍晚_屋_{h}.png"; one = Image.open(moved.held(cut) if over == "室内" and h in hung and cut.exists() else moved.held(SRC / q["图"])).convert("RGBA")
        assert list(one.size) == q["size"], q
        im.alpha_composite(one, (q["at"][0] - at[0], q["at"][1] - at[1]))
    assert im.getchannel("A").tobytes() == old.getchannel("A").tobytes(), f"{h} 的 {over}：傍晚和白天的轮廓对不上"
    name = Path(qs[0]["图"]).name; lamps.append(dict(n=name[:-4], pic=take(name, old.size, im), size=list(old.size), cells=1, at=at, z=["main", 2 if over == "室内" else 3], room=ROOMS[h]) | ({} if over == "室内" else {"prop": f"{b}/{d['id']}"}))
book = dict(_comment="tools/lianggou_dusk.py 生成，别手改。凉沟的傍晚，scripts/lianggou.gd 的 dusk() 读。坐标是沟坐标，镜头 = 镜头左上角。names / table = 镜头 y → 每一种傍晚乘什么；deep = 地底下换成的颜色；deep_at = 哪儿算地底下：黑道和水道（y 过 1400，x 880 → 480），泉眼底下（x 1400 → 1060、y 2060 → 2200）；own = 半路那几层各乘什么，不跟镜头高低变；reach = 走出凉沟多远换回镇上的：往西 x、坐吊篮往下 y、往东 x",
            names=D["乘色"]["层名"], table=D["乘色"]["表"], deep=D["乘色"]["地底"], deep_at=dict(west=[880, 480], below=1400, spring_x=[1400, 1060], spring_y=[2060, 2200]),
            reach=dict(west=[-240, 0], down=[2700, 2883], east=[2760, 3000]), tones=tones, own=own, swap=swap, lamps=lamps)
assert book["names"] == ["近", "前", "远", "近崖", "外", "缝影"], "层名变了，lianggou.gd 的 dusk() 要跟着看一遍"
(ROOT / "data/maps/sand_lg_dusk.json").write_text(json.dumps(book, ensure_ascii=False, indent=1) + "\n")
for p in OUT.rglob("*.png"):
    if p not in used: p.unlink(); p.with_name(p.name + ".import").unlink(missing_ok=True)
print(f"凉沟傍晚：{len(used)} 张图 {sum(Image.open(p).size[0] * Image.open(p).size[1] * 4 for p in used) / 1048576:.1f} MB，{len(tones)} 层另乘，灯和屋里 {len(lamps)} 块")
