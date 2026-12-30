#!/usr/bin/env python3
"""凉沟（只有新画面有）：读 ../docs/砂岩星球/凉沟.json 和 ../art/sand_town/凉沟/（都只读），出
  art/areas/sand_lg_*/walk.json            四块的走线、门、东西
  art/newlook/areas/sand_lg_*/             四块不动的图、屋里、小物件
  art/newlook/lianggou/                    会动的、慢的远处、快的前景。几格的竖着排成一张
  data/maps/sand_lg.json                   新画面多出来的块、镜头、跨块的路、动作（worldmap.gd 拼进去），和 scripts/lianggou.gd 要的数
画的人改了图、布局改了就重跑：python3 -B tools/lianggou_make.py，再 python3 -B tools/anqu_new.py（木盆那条水路），再导入、ground_make.py、check_blocks.py。
不开 Godot 看一屏：python3 -B tools/lianggou_look.py。
坐标：图和数据都是沟坐标，放进大地图时加 AT。远近层照 接入说明.md：屏幕 x = 左上x + 图里x - 横速×(镜头x - ref)，ref 只有黑道的前景是 0，别的 1000。"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from daqu import Region
import moved

SRC = ROOT / "../art/sand_town/凉沟"
AREAS, NEW, OUT = ROOT / "art/areas", ROOT / "art/newlook/areas", ROOT / "art/newlook/lianggou"
read = lambda p: json.loads(moved.held(p).read_text())
D = read(ROOT / "../docs/砂岩星球/凉沟.json")
AT = D["joins"]["at"]["凉沟放进地上那一圈"]
used, wrote = set(), 0


REDO = SRC.parent / "前景/重画/凉沟"                               # 前景的石头、叶子重画过的，先读这里；SRC 里那几张是它的底稿，不动
MOVES = SRC / "踩上去会动"                                       # 吊桥、梯子、码头板拆出来的零件，和抠掉它们以后的层（云/tools/sand_town/凉沟/拆桥.py 出的）。由 scripts/hang.gd 画


NEW_DOORS = SRC.parent / "沙漠房子/待审/新门"; HOLES = {"沟口/6_后排.png": "葱家", "半腰/6_后排.png": "姥姥家"}      # 凉沟这两家的门画在崖上（sand-houses）
LAST = ("地上地下二", "地上地下", "两种地", "细缝", "吊绳", "剩下的", "黑道亮", "重复的")      # 同一张好几个夹里都有，前头的是接着后头的画的


def pic(p, semi=False):
    if new := next((q for d in LAST if (q := SRC / d / p).exists()), None):      # 照抠好的那张接着改的（sand-key），最先读它
        im = Image.open(new).convert("RGBA")
        if str(p) in HOLES:                                       # 重画过的门洞，只有改过的格子不透明
            n = HOLES[str(p)]; im.alpha_composite(Image.open(moved.held(NEW_DOORS / n / "门洞.png")).convert("RGBA"), tuple(read(moved.held(NEW_DOORS / n / "位置.json"))["左上"]))
        assert semi or set(im.getchannel("A").tobytes()) <= {0, 255}, f"{p} 有半透明的像素"; return im
    cut = MOVES / "抠好的" / str(p).replace("/", "_")
    src = REDO / p if (REDO / p).exists() else SRC / p
    kept = moved.held(src)                                        # 还没审过的，用 tools/先不换/ 里那版
    im = Image.open(moved.held(cut) if cut.exists() else kept).convert("RGBA")
    assert semi or set(im.getchannel("A").tobytes()) <= {0, 255}, f"{p} 有半透明的像素"
    return im


def save(im, p):
    global wrote
    used.add(p); p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or Image.open(p).convert("RGBA").tobytes() != im.tobytes() or Image.open(p).size != im.size: im.save(p); wrote += 1
    return "res://planets/" + str(p.relative_to(ROOT))


def flat(rect, items):
    """几张沟坐标的图叠成一张，画布 = rect"""
    x, y, w, h = rect
    im = Image.new("RGBA", (w, h))
    for q, at in items:
        t = pic(q) if isinstance(q, str) else q
        big = Image.new("RGBA", (w, h)); big.paste(t, (at[0] - x, at[1] - y)); im.alpha_composite(big)
    return im


# ---------------------------------------------------------------- 走线、门、东西
J = Region("凉沟")
J.P = [p for p in J.P if "筐口" not in (p["a"], p["b"])]          # 码头东头～筐口那一步不是路：人跳进吊篮里、跳出来（scripts/lift.gd）
J.N.pop("筐口"); J.block_of_node.pop("筐口", None)
# 跳空了接人的地方：码头板往下 74 像素，两扇草席帘子是平的，右边一只小兜往下坠；柱子上一溜脚蹬爬回码头。数在 data/lift.json
LIFT = read(ROOT / "data/lift.json")["places"]["凉沟码头"]; MAT = LIFT["mat"]
def new_path(a, b, kind, pts):
    for n, q in ((a, pts[0]), (b, pts[-1])): J.N.setdefault(n, list(q)); J.block_of_node.setdefault(n, "sand_lg_di")
    J.P.append(dict(a=a, b=b, kind=kind, block="sand_lg_di", points=[list(q) for q in pts], b_id="sand_lg_di"))
STEP = 2609
top = J.split(STEP, 2262, "脚蹬口"); foot = [STEP, MAT["y"]]
new_path("草席左头", "脚蹬脚", "platform", [[MAT["left"], MAT["y"]], foot])
new_path("脚蹬脚", "兜口", "platform", [foot, [MAT["x0"], MAT["y"]]])
dip = lambda x: round(MAT["y"] + MAT["sag"] * max(math.sin(math.pi * (x - MAT["x0"]) / (MAT["x1"] - MAT["x0"])), 0)**.8, 2)      # 和 lift_paint.mat_line 一样
new_path("兜口", "兜右头", "platform", [[x, dip(x)] for x in range(MAT["x0"], MAT["x1"], 5)] + [[MAT["x1"], MAT["y"]]])
new_path(top, "脚蹬脚", "ladder", [J.N[top], foot])
# 删除通往筐口的假路后，板头也成了端点。这里要能跳出去，跳空了由草席接住。
J.open |= {"码头东头", "草席左头", "兜右头"}
RECT = J.rect
layer_files = {d: read(SRC / f) for d, f in (("沟口", "沟口/层.json"), ("半腰", "半腰/层.json"), ("沟底", "沟底/层.json"), ("黑道", "黑道/层.json"), ("水道", "水道/水道_层.json"), ("会动的", "会动的/层.json"))}
di, shui, hei, dong = (layer_files[k] for k in ("沟底", "水道", "黑道", "会动的"))
single = {q["名"]: (d, q) for d in ("沟口", "半腰", "沟底", "黑道") for q in read(SRC / d / "件/件.json")["件"]}
ROOMS = {r["id"]: r for r in D["rooms"]}
SAY = {i: read(SRC / f"屋里/{i}/说明.json") for i in ROOMS}
inside = {q["名"]: (i, q) for i, s in SAY.items() for q in s["件"]}
shui8b = pic("水道/水道_8b_小东西.png"); shui8b_at = next(q["左上"] for q in shui["从后往前"] if q["名"] == "8b_小东西")
for q in D["props"]:
    n, blk, home = q["id"], q["block"], q["at"] if q["at"] in ROOMS else ""
    if n in ("等着装的菜", "绞盘边的绳堆"): continue                # 换成吊篮那套的花筐、绳盘了，不然叠在一起
    if home:
        i, s = inside[n]; im, at = pic(f"屋里/{i}/{s['图']}"), s["左上"]; assert i == home, n
        if n == "葱家的小桌":                                       # 桌上那把葱没有登记成东西：画在桌子这张里，桌子搬走它也走
            up = inside["桌上的葱"][1]; box = [min(at[0], up["左上"][0]), min(at[1], up["左上"][1]), max(at[0] + im.width, up["左上"][0] + up["宽高"][0]), at[1] + im.height]
            im = flat([box[0], box[1], box[2] - box[0], box[3] - box[1]], [(im, at), (f"屋里/{i}/{up['图']}", up["左上"])]); at = box[:2]
    elif n in single:
        d, s = single[n]; im, at = pic(f"{d}/{s['图']}"), s["左上"]
        # 空出推大缸的整段路。两只小罐接的是梯子西边的水帘，避开缸口的那一滴。
        if n in ("接水的罐一","接水的罐二"): at = [1083 if n == "接水的罐一" else 1105, at[1]]
        if n == "鸽子洞的草窝": im.paste((0, 0, 0, 0), (1370 - at[0], 0, im.width, 2817 - at[1]))      # 窝边上打瞌睡的那只也归 touch_lianggou.json
    else:                                                          # 水道那四件没有单张，从合图里照数据的框（四边松 3 像素）剪
        x, y = round(q["left"]) - 3 - shui8b_at[0], round(q["top"]) - 3 - shui8b_at[1]
        im = shui8b.crop((x, y, x + round(q["w"]) + 6, y + round(q["h"]) + 6)); b = im.getbbox(); assert b, n
        im = im.crop(b); at = [x + b[0] + shui8b_at[0], y + b[1] + shui8b_at[1]]
    if not (SRC / "黑道亮/黑道/件" / f"{n}.png").exists() and (rock := moved.stone(blk, n)): assert (new := Image.open(rock).convert("RGBA")).size == im.size, n; im = new      # 重画过的石头
    save(im, NEW / blk / f"props/{n}.png")
    e = dict(id=n, at=at, zone="indoor" if home else "street", carry=q["carry"], b_id=blk)
    if home: e["house"] = home
    if q.get("fade_with"): e["fades"] = q["fade_with"]
    J.props.append(e)
for q in read(SRC.parent / "屋里摆设/件.json"):                       # 屋里自家的东西（sand-things）。镇上、集市、暗渠的写在 sand_new.json 的 more 里
    if not q["block"].startswith("sand_lg_"): continue
    im = Image.open(moved.held(SRC.parent / f"屋里摆设/{q['id']}.png")).convert("RGBA"); assert [*im.size] == q["size"], q["id"]
    save(im, NEW / q["block"] / f"props/{q['id']}.png"); J.props.append(dict(id=q["id"], at=[q["镇"][0] - AT[0], q["镇"][1] - AT[1]], zone="indoor", carry=False, mimic=False, b_id=q["block"], house=q["house"]))
for h in J.houses:
    s = SAY[h["id"]]; h["at"] = s["at"]; h["inner"] = True           # 屋外那面画在崖上了，这两张只有进了屋才露出来（town.gd）
    for part in ("室内", "前墙"): save(pic(f"屋里/{h['id']}/{part}.png"), NEW / h["b_id"] / f"houses/{h['id']}/{part}.png")

# ---------------------------------------------------------------- 四块不动的图
layers = {}
def lay(blk, name, im, at):
    b = im.getbbox(); x, y = RECT[blk][:2]
    save(im.crop(b), NEW / blk / f"{name}.png")
    layers.setdefault(blk, []).append(dict(name=name, speed=[1, 1], at=[at[0] + b[0] - x, at[1] + b[1] - y]))

kou, yao, dib, an = (RECT[b] for b in ("sand_lg_kou", "sand_lg_yao", "sand_lg_di", "sand_lg_an"))
lay("sand_lg_kou", "main", flat(kou, [(f"沟口/{n}.png", kou) for n in ("5_崖身", "6_后排", "7_前排", "7b_叶", "8_脚下")]), kou)
def swap(im, blk, box):
    """只换这一框（sand-air 的 主次再看第 2 轮）。它那张是照擦过去抠过的画的，葱、菜台、衣裳都不在上头，整张换会丢；框里没有会晃的"""
    new = Image.open(moved.held(SRC.parent / f"主次再看/沟/{blk}_main.png")).convert("RGBA"); x, y, u, v = im.getbbox(); assert new.size == (u - x, v - y), blk      # 存的时候裁过边（lay），框也从裁过的左上角数
    im.paste(new.crop(box), (box[0] + x, box[1] + y)); assert im.getbbox() == (x, y, u, v), blk; return im
lay("sand_lg_yao", "main", swap(flat(yao, [(f"半腰/{n}.png", yao) for n in ("4b_湿沿", "5_崖身", "6_后排", "7_前排", "7b_叶", "6b_气和水", "8_脚下")]), "sand_lg_yao", (168, 881, 305, 1040)), yao)
lay("sand_lg_di", "后一", pic("沟底/4b_湿沿.png"), dib)
lay("sand_lg_di", "cliff", pic("沟底/5_崖身.png"), dib)
six = pic("沟底/6_后排.png"); a = np.array(six); X, Y = np.meshgrid(np.arange(six.width) + dib[0], np.arange(six.height) + dib[1])
# 旧吊架、秤砣绳全抠掉：架子、筐、绳都归 scripts/lift.gd 画。陶管上半截在叶子后面，lift.gd 画不到那儿，烘在这一层里
LIFTS = SRC / "吊篮"; PART = read(LIFTS / "件.json")["parts"]
a[((X >= 2472) & (X < 2740) & (Y >= 2060) & (Y < 2262)) | ((X >= 2560) & (X < 2760) & (Y >= 2262))] = 0
tube = PART["陶管上"]; tx, ty, tw, th = tube["cell"]; pipe = Image.open(LIFTS / "图.png").convert("RGBA").crop((tx, ty, tx + tw, ty + th))
lay("sand_lg_di", "main", swap(flat(dib, [(Image.fromarray(a), dib), (pipe, tube["at"]), ("沟底/7b_叶.png", dib), ("沟底/8_脚下.png", dib), (Image.open(SRC.parent / "会动/沟底_剩下_没有鸽子.png").convert("RGBA"), dib)]), "sand_lg_di", (215, 0, 304, 70)), dib)
# 黑道和水道上下叠着：2014 行往上是黑道的洞壁，往下是水道。洞壁往右多画了 20，藏在半腰的崖后面
CUT = 2014
HOLE = {k: v for k, v in read(SRC / "洞口/位置.json").items() if k[0] != "_"}                      # 黑道两头的石壁和厚边（land/洞口.py）
wall = flat([0, an[1], 1020, an[3]], [("黑道/5_洞壁.png", [-20, 1670]), ("洞口/2_洞口石壁.png", HOLE["2_洞口石壁"]["左上"]), ("黑道/8_脚下.png", [-20, 1670])])
dark = tuple(int(v) for v in np.array(pic("黑道/5_洞壁.png"))[0, 0])
b = np.array(wall); b[:1670 - an[1]] = dark; b[CUT - an[1]:] = 0
five = flat([0, an[1], 1020, an[3]], [("水道/水道_5_崖身.png", [0, 1984])]); f = np.array(five); f[:CUT - an[1]] = 0
lay("sand_lg_an", "cliff", flat([0, an[1], 1020, an[3]], [(Image.fromarray(b), [0, an[1]]), (Image.fromarray(f), [0, an[1]])]), [0, an[1]])
low = np.array(flat([0, 1984, 1000, 596], [("水道/水道_7b_叶.png", [229, 2113]), ("水道/水道_8_脚下.png", [0, 1984])])); brick = low[:CUT - 1984].copy(); low[:CUT - 1984] = 0      # 左边那根砖柱画得比墙顶高，会从黑道的路底下冒出来一块红的
lay("sand_lg_an", "main", Image.fromarray(low), [0, 1984])
# 小台三左 ↔ 石坎三口：石坎三那道台阶从小台三头上斜过去，_jumps 当成了站着直往上跳，台阶那儿够不着。
# 上去是从小台左沿往左跳过那条缝；回来往右跳会落在台阶上，走上台阶按着 ↓ 跳，穿下来
for m in [m for m in J.moves if {m["a"], m["b"]} == {"小台三左", "石坎三口"}]:
    if m["tx"] == J.N["石坎三口"][0]: m["span"] = [m["fx"], m["tx"]]
    elif m["a"] == "石坎三口" and m["fx"] == J.N["石坎三口"][0]:
        m.update(how="drop", fx=m["tx"] + 26, on=["石坎二", "石坎三口"]); del m["tx"], m["span"]
    else: J.moves.remove(m)
save(Image.open(moved.held(MOVES / "图.png")).convert("RGBA"), OUT / "踩上去会动/图.png")
moving = read(MOVES / "件.json")
for t in moving["things"]:
    if t["name"] == "盆码头": t["things"] = {k: v for k, v in t["things"].items() if k not in ("绞盘", "菜筐", "绳堆")}      # 换成吊篮那套的花筐、绳盘，lift.gd 画，也跟着板沉
where = {t["name"]: i for i, t in enumerate(moving["things"])}; first = min(i for i, t in enumerate(moving["things"]) if t["type"] in ("lean", "ropeladder"))
for n in ("葱家顶", "藤台一", "藤台二", "洗衣台", "根台"): assert where[n] < first, f"{n} 排在梯子后头：hang.gd 照这个先后画，梯子头搭在台面上那一截会被盖掉。改 云/ 的 拆桥.py"
(OUT / "踩上去会动/件.json").write_text(json.dumps(moving, ensure_ascii=False))
if not (moved.WAIT / "凉沟/踩上去会动/抠好的/半腰_7b_叶.png").exists():      # 藤还没审：那几层用的是没拆的原画
    save(Image.open(moved.held(MOVES / "前藤.png")).convert("RGBA"), OUT / "踩上去会动/前藤.png")      # 最靠前的大藤（云/tools/sand_town/凉沟/拆藤.py 出的），由 scripts/vines.gd 画，上面那几层图里已经没有它们
    (OUT / "踩上去会动/前藤.json").write_text(moved.held(MOVES / "前藤.json").read_text())
save(Image.open(LIFTS / "图.png").convert("RGBA"), OUT / "吊篮/图.png")
save(Image.open(LIFTS / "干.png").convert("RGBA"), OUT / "吊篮/干.png")      # 没水时的水垢、水印，tools/lift_dry.py 出的
(OUT / "吊篮/件.json").write_text((LIFTS / "件.json").read_text())
J.layers = {}
J.write(D["spawn"], "lianggou_make.py")
for blk in RECT:
    p = AREAS / blk / "walk.json"; w = read(p); w["layers"] = layers[blk]
    for h in w["houses"]: h["inner"] = True
    p.write_text(json.dumps(w, ensure_ascii=False, indent=1))

# ---------------------------------------------------------------- 会动的、远处、前景
def sheet(files, name, semi=False):
    fs = [pic(f, semi) for f in files]; w, h = fs[0].size
    im = Image.new("RGBA", (w, h * len(fs)))
    for k, t in enumerate(fs): assert t.size == (w, h), files[k]; im.paste(t, (0, k * h))
    return dict(pic=save(im, OUT / f"{name}.png"), size=[w, h], cells=len(fs))
def crop(file, name, at, **more):
    """一张不动的，裁紧"""
    im = pic(file); b = im.getbbox()
    return dict(n=name, pic=save(im.crop(b), OUT / f"{name}.png"), size=[b[2] - b[0], b[3] - b[1]], cells=1, at=[at[0] + b[0], at[1] + b[1]], **more)
names = lambda d, l: [f"{d}/{n}" for n in (l["图"] if isinstance(l["图"], list) else [l["图"]])]

far = [dict(n=n, **sheet([f"远景/{n}.png"], n), at=q["左上"], speed=[q["横速"], q["竖速"]]) for q in layer_files["沟口"]["从后往前"] if q["图"].startswith("远景/") for n in [Path(q["图"]).stem]]
for n in ("远谷", "远瀑", "远河"):          # 远崖豁口里的谷、瀑布、河（sand-key，走一遍/位置.json 的「远处」），后写的盖在前头
    q = read(SRC / "走一遍/位置.json")["远处"][n]; im = pic(f"走一遍/{n}.png", True); assert im.size == (q["大小"][0], q["大小"][1] * q["格"]), n
    far.insert(next(i for i, f in enumerate(far) if f["n"] == "2_远崖"), dict(n=n, pic=save(im, OUT / f"{n}.png"), size=q["大小"], cells=q["格"], at=q["左上"], speed=q["速度"], **({"ms": round(q["每格秒"] * 1000)} if q["格"] > 1 else {})))
by = {q["名"]: q for q in di["从后往前"]}
out = [dict(n=n, **sheet(names("沟底", q), n), at=q["左上"], speed=[q["横速"], q["竖速"]], heat=q.get("热浪", 0)) for n, q in by.items() if q.get("罩") == "外罩.png" and "集市" not in n]
# 坐吊篮下去的一路：身后的集市、半路的大遮阳布（云/tools/sand_town/凉沟/半路/画.py 出的），顶掉原来那两排一样的棚顶
HALF = SRC / "半路"; W = read(HALF / "层.json")
def grab(n): im = Image.open(HALF / n).convert("RGBA"); return dict(pic=save(im, OUT / "半路" / n), im=im)
way = dict(ref=W["ref"], swap=W["swap"], cloth=W["cloth"], sun=W["sun"], leave=W["leave"], layers=[])
for n, q in W["layers"].items():
    for k in W["smoke"]:
        if k["layer"] == n: way["layers"].append(dict(n=k["pic"][:-4], pic=grab(k["pic"])["pic"], size=k["size"], cells=k["cells"], at=k["at"], speed=q["speed"], ms=k["ms"], with_=n))
    way["layers"].append(dict(n=n, pic=grab(f"{n}.png")["pic"], size=q["size"], cells=1, at=q["at"], speed=q["speed"], with_=n))
# 从鼓楼顶下来、往两边走开：近处一道沙梁从屏幕底下升上来盖住小镇，不化掉（sand-far，数照 云/tools/sand_town/背景/小镇沙梁.py）。gone、sink_at = [镜头 y 从, 到, 横着离正中从, 到]；
# top = 沙梁顶从屏幕哪行升到哪行，按几次方；cut = 小镇在梁顶底下几行切平；flat = 盖到几成开始压扁、压掉多少；stop = 望近横着挪过多少就慢慢收住；posts = 四根木杆从中间分两半往外让
way["dune"] = dict(gone=[3176, 3340, 380, 620], sink_at=[3154, 3340, 380, 620], sink={"望远": 58, "望中": 66, "望近": 40}, top=[272, 154, 1.35], cut=20, flat=[.6, .75], speed=.62, smoke=[.1, .55], stop=[83, 27],
                   posts=dict(during=[3015, 3105], half=480, edge=[261, 699], to=[-8, 486]))
for k, n in (("day", "沙梁"), ("eve", "沙梁_傍晚")):
    im = Image.open(moved.held(SRC.parent / f"上下走一遍/小镇沙梁/{n}.png")).convert("RGBA"); assert set(im.getchannel("A").tobytes()) <= {0, 255} and im.size == (960, 60), n
    way["dune"][k] = dict(n="沙梁", pic=save(im, OUT / f"半路/{n}.png"), size=[480, 60], cells=1, at=[0, 210])
# 沟里的天：往下坐的时候太阳慢慢挪到镇上那个太阳的地方，布过的那一刻两个对上。右边、上头照着边翻过去接长一条，挪了也不露边
MORE = dict(right=48, top=28)
def wider(im):
    a = np.array(im); a = np.concatenate([a, a[:, ::-1][:, 1:MORE["right"] + 1]], 1); return Image.fromarray(np.concatenate([a[1:MORE["top"] + 1][::-1], a], 0))
sky = next(q for q in out if q["n"] == "外_天"); im = wider(pic("沟底/外_天.png")); sky |= dict(pic=save(im, OUT / "外_天.png"), size=list(im.size), at=[sky["at"][0], sky["at"][1] - MORE["top"]])
q = read(SRC.parent / "远景层次/活气.json")["沟外_鸟"]; im = Image.open(moved.held(SRC.parent / "远景层次/沟外_鸟.png")).convert("RGBA"); assert im.size == (q["size"][0], q["size"][1] * q["cells"])      # 码头外头那只鸟兜圈，从 外_远坡 上抹下来的（sand-far）
out.append(q | dict(pic=save(im, OUT / "外_鸟.png")))
wet = lambda q: dict(n=q["名"], **sheet(names("沟底", q), q["名"]), at=q["左上"], speed=[q["横速"], q["竖速"]])
full = {q["名"]: q for q in di["闸关着"]["换成"]}
RISE = 7
water = dict(cam_x=by["水面"]["镜头x"], ms=[by["水面"]["毫秒"], 200], rise=RISE, both=[wet(by[n]) for n in ("倒影1", "倒影2", "倒影3", "倒影4", "碎光")], open=[wet(by[n]) for n in ("倒影5", "水面")], shut=[wet(full[n + "_满"]) for n in ("倒影5", "水面")],
             mask=dict(open=sheet(["沟底/水罩.png"], "水罩"), shut=sheet(["沟底/水罩_满.png"], "水罩_满"), at=[940, 2226]),
             ring=dict(sheet([f"沟底/水圈_{k}.png" for k in range(12)], "水圈"), mid=[26, 7], ms=di["水珠"]["圈毫秒"]), drops=[[q["x"], q["起"], q["落"], q["隔几秒"], q["头一滴"]] for q in di["水珠"]["滴"]],
             line=shui["水线"] + di["人的倒影"]["水线"][1:], shift=di["人的倒影"]["错位"], top=2234, fall=shui["开闸"]["每拍水面一共落了"])
for q in water["shut"]: assert q["at"][1] == by["水面"]["左上"][1] - RISE, q
assert shui["开闸"]["每拍水面一共落了"][-1] == RISE

anim = []
def move(name, files, at, z, ms, **more): anim.append(dict(n=name, **sheet(files, name), at=at, z=z, ms=ms, **more))
sq = {q["名"]: q for q in shui["从后往前"]}
move("波光_沟底", names("沟底", by["波光"]), by["波光"]["左上"], ["cliff", 1], by["波光"]["毫秒"])
move("波光_水道", names("水道", sq["波光"]), sq["波光"]["左上"], ["cliff", 1], sq["波光"]["毫秒"])
move("泉水", names("沟底", by["泉水"]), by["泉水"]["左上"], ["main", 2], 100, when="open")
move("泉水_满", names("沟底", full["泉水_满"]), full["泉水_满"]["左上"], ["main", 2], 200, when="shut")
move("水道_水面", names("水道", sq["水面"]), sq["水面"]["左上"], ["main", 7], 100, when="open")
move("水道_水面_满", names("水道", shui["闸关着"]["换成"][0]), shui["闸关着"]["换成"][0]["左上"], ["main", 7], 200, when="shut", slide=True)
move("水道_闸前", [f"水道/水道_闸前_{k}.png" for k in range(8)], [0, 2242], ["main", 7], 100, when="shut", turning=False)      # 闸板左边那一小条水。和 水道_水面_满 一套（sand-key 的 细缝）；不跟着滑
move("水道_闸前_落", [f"水道/水道_闸前_落_{k}.png" for k in range(8)], [0, 2242], ["main", 7], 100, when="shut", turning=True)      # 正在开闸的那 0.9 秒换这张：漏水停了，没有木头和水花（land/接头/拼缝_水闸水面.py）
move("水道_旧渠水", [f"水道/水道_旧渠水_{k}.png" for k in range(8)], [734, 2202], ["main", 2], 100)      # 塌了半边的旧砖渠口，水从泥上淌下来（land/沟土.py）
move("黑道_碎光", [f"黑道/碎光_{k}.png" for k in range(4)], hei["碎光"]["左上"], ["cliff", 1], hei["碎光"]["毫秒"])
move("黑道_水滴", [f"黑道/水滴_{k}.png" for k in range(8)], hei["水滴"]["左上"], ["cliff", 1], hei["水滴"]["毫秒"])
for i in ("lao", "quan"):
    move(f"水光_{i}", [f"屋里/{i}/水光_{k}.png" for k in range(4)], SAY[i]["at"], ["main", 2], 260, room=f"{SAY[i]['块']}/{i}")

# 门口吊着的两盏陶灯：盖在崖上画死的那盏上面。每盏自己一串次序，亮的那张（0）多一点，一张停 180～600 毫秒，两盏不同时换。垫在屋里的图底下，进了屋不会透出来。
# 只留三张里会变的那几格火光：吊绳有一段在叶子后面，整张盖上去绳子就跑到叶子前面来了
hang = dong["吊灯"]
glow = [np.array(pic(f"会动的/灯火_吊灯_{f}.png")) for f in range(3)]
burn = (glow[0] != glow[1]).any(-1) | (glow[0] != glow[2]).any(-1)
for k, (q, beats) in enumerate(zip(hang["挂在"], ([(0, 520), (1, 200), (0, 380), (2, 180), (0, 600), (1, 260), (0, 300), (2, 220), (1, 180), (0, 460)], [(0, 430), (2, 200), (0, 590), (1, 240), (0, 350), (1, 180), (2, 190), (0, 560), (1, 310)]))):
    row = Image.new("RGBA", (burn.shape[1], burn.shape[0] * len(beats)))
    for i, (f, _) in enumerate(beats): row.paste(Image.fromarray(np.where(burn[..., None], glow[f], 0).astype(np.uint8)), (0, i * burn.shape[0]))
    anim.append(dict(n=f"吊灯{k + 1}", pic=save(row, OUT / f"吊灯{k + 1}.png"), size=[burn.shape[1], burn.shape[0]], cells=len(beats), at=[q["灯心"][i] - hang["灯心在图里"][i] for i in (0, 1)], z=["main", 1], ms=[t for _, t in beats]))

# 水帘、茶棚的炉火、茶壶的热气（云/art/sand_town/会动/，sand-air 画的）。过了审的才写进 READY；茶棚那两样由 hang.gd 带着一起沉、一起晃（拆桥.py 里的 glows）。热气换上时 拆桥.py 的「热气会动」一起改成 True
READY = ("水帘_一", "水帘_二", "炉火_茶棚", "热气_茶壶")
for q in read(SRC.parent / "会动/gou.anim_四条.json"):
    if q["n"] in READY: anim.append(q | {"pic": save(Image.open(SRC.parent / f"会动/{q['n']}_竖.png").convert("RGBA"), OUT / f"{q['n']}.png")})

still = [crop("沟底/8c_近岸.png", "近岸_沟底", by["8c_近岸"]["左上"], z=["main", 11]), crop("水道/水道_8c_近岸.png", "近岸_水道", sq["8c_近岸"]["左上"], z=["main", 11]),
         crop("水道/水道_9_绞盘架.png", "绞盘架", sq["9_绞盘架"]["左上"], z=["main", 6])]
grass = np.array(pic("沟底/8_脚下.png")); grass[:, :2430 - dib[0]] = 0; grass = Image.fromarray(grass); gb = grass.getbbox()      # 码头柱脚上的青苔：吊架插在主层前面，这几撮再盖回架子上（lianggou.gd 把架子塞在它后面）
WALK, book = SRC / "走一遍", read(SRC / "走一遍/位置.json")      # 整段走一遍补的五件（sand-key）。水光在盆后头，接水排在最后，滴水压在它上面
for n in ("葡萄", "盆水光", "卡住的盆", "低崖", "豆架", "垂根", "接水", "滴水"):          # 过了审的才写在这儿
    if any(t["name"] == n for t in moving["things"]): continue      # 会晃的（豆架、以后的葡萄）归 hang.gd 画
    q = book[n]; c, im = q["格"], pic(f"走一遍/{n}.png", True); w, h = im.width, im.height // c; assert h == q["大小"][1] and im.height == h * c, n
    d = dict(n=n, pic=save(im, OUT / f"{n}.png"), size=[w, h], cells=c, at=q["沟"], z=q["over"])
    if c > 1: anim.append(d | {"ms": round(q["每格秒"] * 1000)})
    else: still.append(d)
for d in ("地上地下", "地上地下二", "脚底下的土", "脚底下的土二"):                # 码头东头的脚蹬柱头、瀑布梯后头那道岩层（sand-land）。件.json 写的是镇坐标
    for q in read(SRC.parent / d / "件.json"):
        if not q.get("凉沟"): continue
        im = Image.open(moved.held(SRC.parent / d / f"{q['名']}.png")).convert("RGBA"); assert [*im.size] == q["size"] and set(im.getchannel("A").tobytes()) <= {0, 255}, q["名"]
        still.append(dict(n=q["名"], pic=save(im, OUT / f"{q['名']}.png"), size=q["size"], cells=1, at=[q["at"][0] - AT[0], q["at"][1] - AT[1]], z=q["over"]))
q = read(SRC / "缝藤/位置.json"); im = Image.open(moved.held(SRC / "缝藤" / q["图"])).convert("RGBA"); assert [*im.size] == q["size"]      # 缝口那根粗藤，在她后头。手抓哪儿在 look_hero.gd 的 VINE，和这张图的 抓手_镇y 是一套
still.append(dict(n=q["n"], pic=save(im, OUT / q["图"]), size=q["size"], cells=q["cells"], at=q["at"], z=q["z"]))
still.append(dict(n="柱脚", pic=save(grass.crop(gb), OUT / "柱脚.png"), size=[gb[2] - gb[0], gb[3] - gb[1]], cells=1, at=[dib[0] + gb[0], dib[1] + gb[1]], z=["main", 1]))
wheel = dict(n="绞盘轮", **sheet(names("水道", sq["绞盘轮"]), "绞盘轮"), at=sq["绞盘轮"]["左上"], z=["main", 6])
lq = dong["水道的灯"]
lamp = dict(fire=dict(n="火苗", **sheet([f"会动的/灯火_火苗_{k}.png" for k in range(5)], "火苗"), at=lq["火苗左上"], z=["main", 6]),
            wall={k: dict(n=f"墙光_{k}", **sheet([f"会动的/{q['图']}"], f"墙光_{k}"), at=q["左上"], z=["cliff", 2]) for k, q in (("大", lq["墙光"]["墙光_大"]), ("小", lq["墙光"]["墙光_小"]))}, ms=lq["每拍毫秒"], beats=[[q["火苗"], q["墙光"]] for q in lq["十六拍"]])
lf = shui["漂叶"]
leaves = dict(pics=[dict(sheet(names("水道", q), q["名"]), mid=q["中心在图里"], ms=q["毫秒"]) for q in lf["图"]], groups=[[g["出发"], [[q["种"] - 1, q["往右"], q["水线下"]] for q in g["片"]]] for g in lf["四组"]], gap=lf["隔几格一组"], speed=lf["每秒往左"], range=[lf["到"], lf["从"]], dark=340)
curtain = [dict(n=f"门帘_{s}", **sheet([f"黑道/门帘_{s}_{k}.png" for k in range(4)], f"门帘_{s}"), at=hei["门帘"]["左上"]) for s in ("左", "右")]

fluff = dict(area=[1035, 1030, 1765, 1135], edge=60, z=["后一", 3])      # 飞絮自己飘（scripts/fluff.gd），不用 半腰/11_飞絮 那张定图了。飘在地后面的沟里；这一片就是那张图随镜头扫过的地方，两边、上下慢慢淡掉

front = []
for d, y0 in (("沟口", 0), ("半腰", 1040)):
    for q in layer_files[d]["从后往前"]:
        n = Path(q["图"]).stem
        if n in ("10_前景远", "12_前景近", "12_粗绳") and pic(q["图"]).getbbox(): front.append(crop(q["图"], f"{d}_{n}", q["左上"], speed=[q["横速"], q["竖速"]], ref=1000, edge=[952, 1000]))
for n, q in by.items():
    if n.startswith(("10_", "12_")) and pic(names("沟底", q)[0]).getbbox():
        more = {k: q[j] for k, j in (("cam_x", "镜头x"), ("cam_y", "镜头y")) if j in q} | ({"slide": "右" if "石头缝" in n else "下"} if "镜头y" in q else {})
        if "镜头y" in q and "镜头x" not in q and q["镜头y"][0] >= 2100: more["cam_x"] = [-9999, 2262]      # 坎一、坎二、坎三、瀑布底：给西边站在石坎上的人看的。坐吊篮（镜头 x 2280）经过，不许从底下冒一下又缩回去
        front.append(crop(names("沟底", q)[0], "沟底_" + n, q["左上"], speed=[q["横速"], q["竖速"]], ref=1000, **more))
for n in ("10_前景远", "12_前景近"): front.append(crop(names("水道", sq[n])[0], "水道_" + n, sq[n]["左上"], speed=[sq[n]["横速"], sq[n]["竖速"]], ref=1000))
q = next(q for q in hei["静"] if q["图"] == "10_前景远.png"); front.append(crop("黑道/10_前景远.png", "黑道_10_前景远", q["左上"], speed=[1.25, 1], ref=0))
AHEAD = SRC / "前景新"; ahead = read(AHEAD / "位置.json")      # 重画、新添的八处（sand-key）。已经裁过了，照原样拷，再裁 at 就不对
front = [q for q in front if q["n"] not in ahead["撤"]]
for q in ahead["件"]:
    im = Image.open(moved.held(AHEAD / q["图"])).convert("RGBA"); assert [*im.size] == q["size"] and set(im.getchannel("A").tobytes()) <= {0, 255}, q["n"]
    front.append({"n": q["n"], "pic": save(im, OUT / f"{q['n']}.png")} | {k: v for k, v in q.items() if k not in ("n", "图")})
front.sort(key=lambda q: q["speed"][0])

# 黑道口外头的崖：人没进洞的时候盖着，人钻进崖上那道缝就淡掉（东头_接长 是 sand-land 画的，那道缝正好在 x 0）。底下 30 行是水道的洞顶
END = ROOT / "../art/sand_town/逆光/暗渠/东头_接长"
face = np.zeros((CUT - an[1], 1000, 4), np.uint8)
for n in ("cliff", "main"):
    t = np.array(Image.open(END / f"{n}.png").convert("RGBA"))[an[1] - 1485:1984 - 1485]; m = t[..., 3] > 0; face[:t.shape[0], :t.shape[1]][m] = t[m]
t = np.array(five)[1984 - an[1]:CUT - an[1], :1000]; face[1984 - an[1]:] = t; m = brick[..., 3] > 0; face[1984 - an[1]:][m] = brick[m]      # 洞外头的崖要连着这截砖，不然路底下缺一块
face = Image.fromarray(face); x, y = HOLE["3_洞外的崖_宽"]["左上"]; face.paste(pic("洞口/3_洞外的崖_宽.png"), (x, y - an[1])); box = face.getbbox()      # 上头原来只画到 x 260，换成画到 500 的：人往里走，镜头不用等崖淡完
rim = {k: crop(f"洞口/{n}.png", n, HOLE[n]["左上"], z=["main", 8]) for k, n in (("inner", "5_崖柱厚边_里"), ("outer", "1_崖柱厚边_外"), ("east", "4_东口厚边"))}
facade = dict(n="洞外的崖", pic=save(face.crop(box), OUT / "洞外的崖.png"), size=[box[2] - box[0], box[3] - box[1]], cells=1, at=[box[0], an[1] + box[1]], z=["main", 8])

tub = dict(back=sheet([f"沟底/浮盆_{k}.png" for k in range(8)], "浮盆"), rim=sheet([f"会动的/木盆_前沿_{k}.png" for k in range(8)], "木盆前沿"), row=dong["木盆"]["前沿行"])      # tools/anqu_new.py 拿去

# ---------------------------------------------------------------- 写
V = {v["name"]: v for v in D["views"]}
views = []
for v in D["views"]:
    if v["name"] == "暗渠": continue
    v = dict(v)
    if v["name"].endswith("两条道"): v |= {"home": "sand_qu_s1", "back": 1, "drop": 24}          # 站在洞口还看得见暗渠那边的天：背景照暗渠的摆，不跳
    elif v["name"].endswith("菜筐"): v["back"] = 1                                              # 坐吊篮往下，大布升过去，沟里的天换成镇上的天
    else: v["back"] = 0
    views.append(v)
gou = dict(at=AT, far=far, far_clip=[980, 0, 1780, 3153], far_until=2606, out=out, out_mask=dict(sheet(["沟底/外罩.png"], "外罩"), at=[1560, 2000]), way=way, lift=dict(place="凉沟码头", art="res://planets/art/newlook/lianggou/吊篮"), water=water, anim=anim, still=still, wheel=wheel, lamp=lamp, leaves=leaves, fluff=fluff, tub=tub, curtain=dict(x=990, near=26, ms=[60, 110], pics=curtain),
           front=front, facade=facade, rim=rim, peek=dict(at=J.N["出口台尖"], down=D["looks"][0]["down"], after=D["looks"][0]["after"]))
r = lambda q: [round(v) for v in q]
bridges = [b for b in D["bridges"]] + [b for b in D["joins"]["bridges"] if b["kind"] != "lift"]
acts = [dict(at="sand_lg_an/绞盘", flag="lg_sluice", kind="摇绞盘", run="sluice")]
book = dict(_comment="tools/lianggou_make.py 生成，别手改。只有新画面读（sand_new.json 的 add）：blocks、views、bridges、actions 拼进大地图，view_patch 改已有的那几间，gou 给 scripts/lianggou.gd，全是沟坐标",
            blocks=[dict(id=k, at=[v[0] + AT[0], v[1] + AT[1]]) for k, v in RECT.items()], views=views, view_patch={"暗渠": {"frame": V["暗渠"]["frame"]}, "集市": {"rect": [5240, -145, 5700, 1745]}}, bridges=bridges, actions=acts, gou=gou)
# 空洞里的鸽子：抠掉画死的那十五只，换成会啄、会吓飞的（云/tools/sand_town/会动/鸽子.py，touch.gd 画）
BIRD = ROOT / "art/newlook/touch/lianggou/图.png"; doves = read(SRC.parent / "会动/touch_lianggou_new.json"); assert doves["block"] == "sand_lg_di" and list(RECT["sand_lg_di"][:2]) == [1000, 2080] and doves["pic"].endswith(str(BIRD.relative_to(ROOT)))
save(Image.open(SRC.parent / "会动/鸽子.png").convert("RGBA"), BIRD); (ROOT / "data/maps/touch_lianggou.json").write_text(json.dumps(doves, ensure_ascii=False) + "\n"); book["touch"] = ["res://planets/data/maps/touch_lianggou.json"]
(ROOT / "data/maps/sand_lg.json").write_text(json.dumps(book, ensure_ascii=False, indent=1) + "\n")
mine = {p.parent for p in used}                                    # 只清自己写过的文件夹；别人放进来的（叶帘/）不许碰
for root in (OUT, *(NEW / b for b in RECT)):
    for p in root.rglob("*.png"):
        if p not in used and p.parent in mine: p.unlink(); p.with_name(p.name + ".import").unlink(missing_ok=True)
mb = sum(Image.open(p).size[0] * Image.open(p).size[1] * 4 for p in used) / 1048576
print(f"一共 {len(used)} 张图 {mb:.0f} MB，这次新写 {wrote} 张；远处 {len(far) + len(out)} 层、前景 {len(front)} 张、会动的 {len(anim)} 样、小物件 {len(J.props)} 件")
