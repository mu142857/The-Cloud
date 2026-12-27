#!/usr/bin/env python3
"""陶瓦镇「跨块的图」：8 层背景和牛车、碎瓦坡的后二 / 后一 / 最前、贴在房子周围的一层层东西。
从 ../art/sand_town/（只读）裁掉空边拷进 art/jing/，数写进 data/maps/sand_jing.json。画的人改了图就重跑：
  python3 tools/jing_make.py，再 tools/gt_headless.sh 100 日志 --import。
新样子的前景也在这里收（FRONT 那几行）：图改了、又点头了一段，都是重跑这一条。
谁在谁前面照 标杆_镇里/_层/说明.json 和 标杆_碎瓦坡/层.json；坐标一律是「槐树下」那块的（世界减 1960, 460）。
第 91～100 遍的（下街_沉、叠顶、各处的 _沉、屋里_*）还没点头，也拷进来了，但标了 later，游戏加 --later 才画。
"""
import json, shutil
import fresh
import jishi_art as ji
import sun_beams
import swing
import moved
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "../art/sand_town"
OUT = ROOT / "art/jing"
BG, PO, ZH = SRC / "背景", SRC / "标杆_碎瓦坡", SRC / "标杆_镇里"
read = lambda p: json.loads(moved.held(p).read_text())
used = set()


ji.bridge()                                          # 集市的底图先都认一遍：有哪张没跟上就停在这儿，一张也还没写。停在半路会留下一半新一半旧


def put(src, name, cut=True):
    """拷一张，裁掉四边的空。返回 [路径, 裁掉的左上, 大小]"""
    im = sun_beams.open_(moved.held(src))                            # 只有光柱会补接头，别的原样
    box = im.getbbox() if cut else (0, 0, *im.size)
    p = OUT / (name + ".png")
    p.parent.mkdir(parents=True, exist_ok=True)
    new = im.crop(box)
    if not p.exists() or Image.open(p).size != new.size or Image.open(p).convert("RGBA").tobytes() != new.tobytes(): new.save(p)
    used.add(p)
    return "res://planets/" + str(p.relative_to(ROOT)), box[:2], list(new.size)


def save(im, name):
    p = OUT / (name + ".png"); p.parent.mkdir(parents=True, exist_ok=True); used.add(p)
    if not p.exists() or Image.open(p).size != im.size or Image.open(p).convert("RGBA").tobytes() != im.tobytes(): im.save(p)
    return "res://planets/" + str(p.relative_to(ROOT))


# ---------------------------------------------------------------- 背景
far = {"zero": [-2060, 199], "reach": [-2060, 3660, -290, 480], "layers": [], "roads": {}, "things": []}
for l in read(BG / "层.json")["层"]:
    pic, _, size = put(BG / f"{l['名']}.png", "远/" + l["名"], False)
    assert size == [l["宽"], l["高"]], l
    far["layers"].append({"name": l["名"], "pic": pic, "speed": l["速"], "at": [l["x"], l["y"]], "size": size, **({"loop": True} if l.get("左右循环") else {})})
road = read(BG / "路.json")
for k in ("西", "东"): far["roads"][k] = road[k]
for c in read(BG / "件.json")["件"]:
    pic, _, _ = put(BG / f"{c['名']}.png", "远/" + c["名"], False)
    side = "东" if c["翻"] else "西"
    half = c["帧宽"] // 2
    far["things"].append({"layer": c["层"], "pic": pic, "w": c["帧宽"], "h": c["帧高"], "cells": c["帧数"], "ms": c["毫秒"], "flip": bool(c["翻"]), "road": side, "speed": c["像素每秒"], "x": c["例x"], "mid": half, "from": road[side][0][0] - half, "to": road[side][-1][0] - half})

# 大太阳逆光的新背景（--newlook 才用）：七层，不循环
NEW = BG / "逆光"
# 往东接的几张：先接到赶集路尽头（MORE），再接到集市最东头（FAR_EAST）。画在「接在」那一层的后头一位。
# 「沙尘_没有小集市」垫在「沙尘」底下，走到石拱挡住的时候上面那张淡掉，远处的小集市就没了
MORE = SRC / "逆光/陶瓦镇/sand_ganji/背景"
SKY = BG / "天"                                        # 天、尘河、高台、起的沙、远处的空气：sand-far 画的，怎么走见那边的 说明.md 和 scripts/sky.gd
FAR_EAST = SKY / "接集市"
EAST, SWAP = 10360, [4220, 4450]
new = {"zero": [-2060, 181], "reach": [-2060, EAST, -290, 480], "to_end": True, "own_light": True, "layers": [], "roads": {k: v for k, v in read(NEW / "路.json").items() if k != "说明"}, "things": []}
more = [(MORE, m) for m in read(MORE / "层.json")["层"]] + [(FAR_EAST, m) for m in read(FAR_EAST / "层.json")["层"]]
OLD_SKY = ("天", "云丝", "光晕")                         # 旧的天，一圈一圈的，不要了
sky = read(SKY / "天.json")
sky["走法"]["地上"]["抬"] = [[5700, 0], [6400, 83]]      # 集市的街一路往上爬 90 像素，镜头跟着高，远处的层（河谷、断开的坡）是照「y − 377」画的：爬坡这一段把远景的镜头补回来，山不跟着往下沉。scripts/sky.gd 的 rise
sky["说明"] = "tools/jing_make.py 照 云/art/sand_town/背景/天/天.json 出的，不要手改。scripts/sky.gd 读"
sky["图"] = {}


def sky_layer(name, pic, more_pics=(), **q):
    """天的一层：白天、傍晚各一张。从 = 镜头 x 过了这儿才有；地上到 = 走到这儿就没了（暗渠地上不管，一直是第一片天）；起 = 图的左边对着哪个镜头 x；上 = 图往上多画了几行"""
    src = next(l for l in sky["层"] if l["名"] == pic)
    if name in ("天", "天_东", "尘河"): src["速"] = [0, 0]  # 云靠风吹，天和太阳不跟镜头走
    path, _, size = put(SKY / f"{pic}.png", "天/" + pic, False)
    extra = {"dusk": put(SKY / f"傍晚/{pic}.png", "天/傍晚_" + pic, False)[0]} | {k: put(SKY / f"{n}.png", "天/" + n, False)[0] for k, n in more_pics}
    assert size == [src["宽"], src["高"]], src
    sky["图"][name] = {"图": path, "晚": extra.pop("dusk"), "另": extra, "速": src["速"], "上": src["上"], "起": src.get("起", -2060)} | q
    new["layers"].append({"name": name, "sky": True, "pic": path, "more": {"dusk": sky["图"][name]["晚"], **extra}, "speed": src["速"], "at": [0, -src["上"]], "size": size})


def far_layer(l, src, **q):
    pic, _, size = put(src / f"{l['名']}.png", "远新/" + l["名"], False)
    assert size == [l["宽"], l["高"]], l
    new["layers"].append({"name": l["名"], "pic": pic, "speed": l["速"], "at": [l["x"], l["y"]], "size": size, **q})
VALLEY = ji.LAND / "背景"                               # 集市那一片的远处：河谷，和到桥头就断开、过了桥再接上的两张坡（不换的话桥洞后头是一道黑坡）
gorge = read(ji.LAND / "位置.json")["背景"]["河谷"]
HIDE = 4940                                             # 镜头 x 到这儿，近沙正把一屏盖严：远处的小集市收掉，河谷换上来。真集市最西头的停车棚 4967 才露出来


def chain(name):
    for src, m in more:
        if m["接在"] == name: yield src, m; yield from chain(m["名"])


turn = sky["走法"]["地上"]["段"][0]["到"]                 # 走到这儿换一片天，那时整屏是沙
sky_layer("天", "尘河_天", 地上到=turn, 下移=sky["傍晚下移"])
sky_layer("天_东", "高台_天", 从=turn, 起=turn, 下移=sky["傍晚下移"], 只在="地上")
sky_layer("尘河", "尘河_云")
sky_layer("高台", "高台_高台", 从=turn, 起=turn, 只在="地上")
sky_layer("沙墙", "沙墙", [("shade", "沙影"), ("glow1", "沙光_一"), ("glow2", "沙光_二"), ("glow3", "沙光_三")])
a = np.asarray(Image.open(SKY / "沙墙.png").convert("RGBA"))[..., 3] > 0
sky["沙顶"] = [int(v) - 44 for v in a.argmax(0)]           # 沙墙每一列从哪一行开始有沙：太阳埋多深照它算
for first in read(NEW / "层.json")["层"]:
    if first["名"] in OLD_SKY: continue
    for src, l in [(NEW, first), *chain(first["名"])]:
        # 沙尘（竖 .12）不能留在河谷（竖 .06，上沿就是地平线）后头，一走上走下就比前面的快：和小集市同一刻收掉，那时近沙盖得严严的。
        # 所以往集市接的「沙尘_集」用不上了（量过，从头到尾一格都露不出来）
        if l["名"] != "沙尘_集": far_layer(l, VALLEY if (VALLEY / f"{l['名']}.png").exists() else src, **({"fade_x": SWAP} if l["名"] == "沙尘" else {}), **({"until": HIDE} if l["名"].startswith("沙尘") else {}))
        if l["名"] == "远山_集": sky_layer("空气", "空气")
        if l["名"] == "沙尘_集":
            (vx, vy), (cx, cy) = gorge["速"], [gorge["镜头0"][0] - ji.CORNER[0], gorge["镜头0"][1] - 377]      # 它的镜头用集市.json 的坐标；y − 377 是远景的算法（见上面的「抬」），画到 857 为止正好是 reach 的底
            assert cy == new["reach"][3]
            pic, _, size = put(VALLEY / "河谷.png", "远新/河谷", False)
            new["layers"].append({"name": "河谷", "pic": pic, "speed": [vx, vy], "at": [round(gorge["屏"][0] + (cx + 2060) * vx), round(gorge["屏"][1] + (cy - 181) * vy)], "size": size, "from": HIDE})
        if l["名"] == "远坡_集":
            # 赶集路尽头远处原来有座小集市，刚露头就被石柱和沙挡掉，从来看不全，不要了（sand-far 的 远景走片）：从两张坡里抠干净
            box = (3196, 0, 3556, 208)
            for q in new["layers"][-2:]:
                f = ROOT / q["pic"].removeprefix('res://planets/'); im = Image.open(f).convert("RGBA"); r = (box[0] - q["at"][0], box[1] - q["at"][1], box[2] - q["at"][0], box[3] - q["at"][1])
                im.paste((0, 0, 0, 0), (max(r[0], 0), max(r[1], 0), min(r[2], im.width), min(r[3], im.height))); q["pic"] = save(im, f"远新/{q['name']}_没有集市"); used.discard(f)
            sky_layer("近沙", "近沙", 起=next(q["起"] for q in read(SKY / "天.json")["层"] if q["名"] == "近沙"), 只在="地上")          # 背景/近沙.py 出的，自己在跑的沙。起、近沙高、图是一套，都读 sand-far 的
            sky["走法"]["地上"]["近沙高"] = read(SKY / "天.json")["近沙高"]          # sand-far 定的，和图是一套，要换一起换。4720 以前就要高过集市的塔：塔 4752 才进画面，晚了就露个塔顶飘在沙上
(ROOT / "data/sky.json").write_text(json.dumps(sky, ensure_ascii=False, indent=1))
parts = read(NEW / "件.json")
parts = parts["件"] + [c | {"淡": True} for c in parts["件_跟着淡"]]      # 后一份属于远处的小集市，跟着「沙尘」一起淡
LIVE, VALE = read(SRC / "远景层次/活气.json"), read(SRC / "远景层次/谷中.json")      # 远处的活气（sand-far）：去掉哪几件、添哪几件、各在第几秒动
WALK = read(SRC / "远景层次/走片/走片.json")      # 远景走片（sand-far）：去掉哪层哪件、远集市往右挪多少、添的一层、一条路、两辆牛车、单拆出来的石拱
parts = [c for c in parts if c["名"] not in LIVE["去"] + WALK["去掉的件"]]
cart_w = {c["名"]: c["帧宽"] for c in parts}
for c in parts:
    assert "速" not in c, c                       # 说明里留了「自己的速度」，还没有哪件用；用了要在 backdrop.gd 里加
    pic, _, size = put(NEW / f"{c['名']}.png", "远新/" + c["名"], False)
    assert size == [c["帧宽"] * c["帧数"], c["帧高"]], c
    t = {"layer": c["层"], "pic": pic, "w": c["帧宽"], "h": c["帧高"], "cells": c["帧数"], "ms": c["毫秒"], "start": c.get("开始帧", 0), "flip": bool(c.get("翻")), **({"fades": True} if c.get("淡") else {})}
    if c.get("走"): t |= {"road": c["走"], "speed": c["像素每秒"], "x": c["例x"], "from": c["从到"][0], "to": c["从到"][1], "mid": cart_w[c.get("跟着", c["名"])] // 2, "foot": 1, "dx": c.get("差x", 0)}
    elif "绕" in c: t["orbit"] = {"at": c["绕"]["心"], "r": c["绕"]["半径"], "sec": c["绕"]["几秒一圈"], "start": c["绕"]["起点"]}
    else: t |= {"at": [c["x"], c["y"]], **({"sway": c["晃"]} if "晃" in c else {})}
    new["things"].append(t)

# ---------------------------------------------------------------- 跨块的大图，从后往前
wide = []


LIT = SRC / "逆光"
def add(layer, src, name, at, over, **more):
    """look = old / new：只在旧样子 / 新样子（main.newlook）里有。逆光/ 里有同名的图就两份都拷"""
    lit = LIT / src.relative_to(SRC)
    if "look" not in more and lit.exists() and "_层" not in lit.parts:
        add(layer, src, name, at, over, look="old", **more); add(layer, lit, "新/" + name, at, over, look="new", **more); return
    pic, cut, size = put(src, name)
    wide.append({"layer": layer, "pic": pic, "at": [at[0] + cut[0], at[1] + cut[1]], "size": size, "over": over, **more})


L = ZH / "_层"
where = lambda n: read(L / f"{n}.json")
SHADE = lambda n: n in ("崖影", "树影", "剖影", "墙根") or n.startswith("屋影_") or any(t in ("影", "沉", "光") for t in n.split("_")[1:])      # 照左上来光画的影子，新样子里不叠
PLACES = {"坡顶": "peng", "车马店": "che", "通铺": "pu", "粮仓": "liang tuo", "鸽子房": "shu", "竹架": "", "缸婆": "gang mian", "拉坯铺": "pi yan", "龙窑": "yao", "晒场": ""}
DONE = {h for _, h in fresh.houses()}                # 新画面里换了新图的房子（data/maps/sand_new.json）
HOUSE = SRC / "沙漠房子/成品"
OFF = {"通铺_墙": "pu", "车马店_墙": "che"}                              # 名字里没写是哪栋的墙：那栋换了新图就不要。龙窑_墙不算，窑的外轮廓没变
def layer(n, over, **more):
    """贴着旧墙画的（_墙、屋里_*_物）：那栋换了新图，新画面里就不要了。房子背后和脚下的一层（_后、_前、街后）：旁边的房子换了，就一起换成新的那张。远处的后一、后二已经换了"""
    part, tail = n.split("_")[0], n.split("_")[1:]
    if SHADE(n) or tail and ("墙" in tail or part == "屋里") and tail[-2 if part == "屋里" else -1] in DONE or OFF.get(n) in DONE: more["look"] = "old"
    near = "gang mian" if n == "街后" else "" if n in ("后一", "后二") else PLACES.get(part, "-") if tail in (["后"], ["前"]) or n == "竹架_墙" else "-"
    if near == "" or DONE & set(near.split()):
        lit = next((q for q in (HOUSE / f"后层/{n}.png", HOUSE / f"崖上罐架/{n}.png", LIT / f"标杆_镇里/_层/{n}.png") if q.exists()), None)
        if lit:
            add(part, L / f"{n}.png", "镇/" + n, where(n), over, look="old", **more); add(part, lit, "新/镇/" + n, where(n), over, look="new", **more); return
    add(part, L / f"{n}.png", "镇/" + n, where(n), over, **more)
bits = {}
for n, b in read(ZH / "件.json").items(): bits.setdefault(b["层"], []).append((n, b))
SIT = {"鸽子_屋脊一": ([267, 6], 5), "鸽子_屋脊二": ([593, 36], 6)}      # 新房子上：脚踩在哪，两只脚的中间在图里第几列
def bit(kind, over):
    for n, b in bits.pop(kind):
        src, name, at = ZH / f"件/{n}.png", "镇/件/" + n, [b["x"], b["y"]]
        if n in SIT:
            add(n, src, name, at, over, look="old")
            add(n, LIT / src.relative_to(SRC), "新/" + name, [SIT[n][0][0] - SIT[n][1], SIT[n][0][1] - b["h"]], over, look="new")
        else: add(n, src, name, at, over, **({"look": "old"} if n.startswith("染布") else {}))
    if kind == "屋后":
        for n, b in read(HOUSE / "晒场染布/件.json").items(): cloth(n, b, over)

SWAY = [3, 3, 4, 4, 5, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 1, 2, 2]      # 画的人排的次序。游戏不照它放：放第几格看风（scripts/sway.gd 的 cell），这里只拿来核对那七格是从最左歪到最右
hung = 0
def cloth(n, b, over):
    """晒场新的染布：一匹画了一张，上沿不动，越往下摆得越多，七格横排（0 歪到最左，3 是原样）。绳和杆不动"""
    global hung
    src = HOUSE / f"晒场染布/{n}.png"
    im = Image.open(src).convert("RGBA")
    assert b["层"] == "屋后" and im.size == (b["w"], b["h"]), n
    if not n.startswith("染布"): add(n, src, "新/镇/件/" + n, [b["x"], b["y"]], over, look="new"); return
    far = 2 if n == "染布3" else 4                        # 歪到头，最底下挪几像素。染布3 是湿的，少晃一点
    w, h = im.width + 2 * far, im.height
    row = Image.new("RGBA", (w * 7, h))
    for c in range(7):
        for y in range(h): row.paste(im.crop((0, y, im.width, y + 1)), (c * w + far + round((c - 3) / 3 * far * (y / (h - 1)) ** 1.5), y))
    wide.append({"layer": n, "pic": save(row, "新/镇/件/" + n), "at": [b["x"] - far, b["y"]], "size": [w, h], "over": over, "look": "new", "cells": 7, "wind": round(hung * 5 % 18 * .035, 2)})
    hung += 1

po = {l["文件"][:-4]: l for l in read(PO / "层.json")["层"]}
OUT_Y = lambda d: [d.get("淡入从", -9999), d.get("淡入到", -9998), d["淡出从"], d["淡出到"]]
FADE = {l["层"]: OUT_Y(l["淡"]) for l in read(L / "说明.json")["从后到前"] if "淡" in l}
def slope(n, over, **more): add(n, PO / f"{n}.png", "坡/" + n, [1440 + po[n]["at"][0], -270 + po[n]["at"][1]], over, ref=1440, speed=po[n]["speed"][0], **({"fade_y": OUT_Y(po[n]["淡"])} if "淡" in po[n] else {}), **more)

for n, v in (("后二", .6), ("后一", .82)):
    slope(n, [n, 0])
    layer(n, [n, 0], ref=2590, speed=v)
# 新样子里这两层的速度（作者 12-25 说视差不对）：越远越慢，横着竖着都是。画在近坡（.7、.38）前面，所以要比它快、比地面（1、1）慢；竖速和近坡一样，约是横速的 2.7 次方。
# 对位 = 镜头左上角在这儿时和改之前摆得一模一样：坡上照窑坡往下走到一半，镇里照下街西头和上街中间。整张表和怎么查露空看 云/art/sand_town/背景/逆光/接入说明.md「视差」
NEAR, SPOT = {"后二": (.78, .5), "后一": (.88, .7)}, {"坡": (2590, 60), "镇": (-200, 50)}
SHIFT = {"坡/后二": (120, 10)}                            # 土房和砖堆那张再往右、往下挪：原来贴在裂石山正前面，两个轮廓粘成一团。挪开以后裂石山整个露在滑槽和土房中间
for w in wide:
    if w["over"][0] in NEAR and w.get("look") == "new":
        (sx, sy), (x, y) = NEAR[w["over"][0]], SPOT[w["pic"].split("/")[-2]]
        w["at"][0] += int(((x - w["ref"]) * (1 - w["speed"]) + .5) // 1); w |= {"ref": x, "speed": sx, "ref_y": y, "speed_y": sy}
        dx, dy = SHIFT.get("/".join(w["pic"].split("/")[-2:])[:-4], (0, 0)); w["at"] = [w["at"][0] + dx, w["at"][1] + dy]
# 木滑槽搭在窑顶的柱子上、脚踩碎瓦坡，跟地一起走，不能留在「后一」里（land/滑槽.py 拆出来的）
add("后一", LIT / "标杆_碎瓦坡/滑槽.png", "新/坡/滑槽", [2480, 50], ["后一", 1], look="new")
layer("崖影", ["upper", 1])
layer("街后", ["upper", 2])
layer("树影", ["lower", 1])
BLOCK = {"che": "sand_zhenxi", "pu": "sand_yaopo", "peng": "sand_yaopo", "yao": "sand_yaopo"}
home = lambda h: {"fades": f"{BLOCK.get(h, 'sand_huaishu')}/{h}"} if h else {}
for p in PLACES: layer(p + "_后", ["lower", 2])
bit("屋后", ["lower", 3])
layer("下街_沉", ["lower", 4], later=True)
layer("叠顶", ["lower", 5], look="old", later=True)
row = read(HOUSE / "后排/说明.json")
add("叠顶", HOUSE / "后排/叠顶.png", "新/镇/叠顶", row["at"], ["lower", 5], look="new")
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
# 上街新的墙根那几件：挂在旧墙上的剪掉了，只留地上摆的。按哪栋切开，进哪栋哪栋的淡
for p, cut in (("粮仓", {"liang": (0, 889), "tuo": (889, 9999)}), ("鸽子房", {"shu": (0, 9999)})):
    im, at = Image.open(HOUSE / f"上街的墙/{p}_墙.png").convert("RGBA"), where(p + "_墙")
    assert im.size == Image.open(L / f"{p}_墙.png").size
    for h, (a, b) in cut.items():
        part = Image.new("RGBA", im.size); a, b = max(a - at[0], 0), min(b - at[0], im.width); part.paste(im.crop((a, 0, b, im.height)), (a, 0)); box = part.getbbox()
        wide.append({"layer": p, "pic": save(part.crop(box), f"新/镇/{p}_墙_{h}"), "at": [at[0] + box[0], at[1] + box[1]], "size": [box[2] - box[0], box[3] - box[1]], "over": ["main", 7], "look": "new", **home(h)})
for n, h in (("屋影_面铺", "mian"), ("屋影_拉坯铺", "pi")): layer(n, ["main", 7], **home(h))
bit("人后", ["main", 8])
for p in PLACES:
    if (L / f"{p}_前.png").exists(): layer(p + "_前", ["main", 10])
bit("人前", ["main", 10])
# 新样子的前景（sand-things 画的，云/art/sand_town/前景/样张/接入_wide.json）：横速 1.25 的贴近一点，1.6 的几乎贴着镜头。
# 后面写的是这一段顶掉的旧东西：旧的剪影，和这几块自己那张 front.png。为什么留、为什么去看 云/docs/砂岩星球/打磨/前景单子.md
FRONT = {"镇西": ["sand_zhenxi"], "下街": ["最前_树下", "sand_huaishu"], "屋顶": [], "上街": ["最前_上街"], "晒场": [], "窑坡": ["坡/最前"], "土坑": ["sand_tukeng"], "地下": [], "老窑": [], "暗渠": [], "暗上": [], "赶集": []}
HOLD = {"石拱", "木柱", "稻草人", "前景_挂着的席子"}                                      # 先别接的写在这儿（图的名字）：退回重画的时候用。石拱：盖住暗渠取土坑的右半，不要了，换成了矮的「沉石」（fourth()）
STAY = set()                                     # 已经在游戏里，画的人还在改：改好之前用游戏里现在这张。好了就删掉
MOVE = {"仙人掌": {"at": [2650, -1755]},      # 仙人掌：往西挪 136，原来正好盖住从深井盖上冲下来的茶桌
    "花栏": {"at": [280, 151]},
    "破盆": {"at": [1250, -991]},       # 那只大木桶：往西挪 150，原来盖住水窖后门的门脚
    "渔网": {"at": [2110, -1386], "ref": 1900},     # sand-key 定的：大陶管从头到尾露出来，网盖在 2100 往东那截旧管子上
    "吊灯": {"at": [871, -1426], "ref": 780},       # sand-key 定的：让开旧渡槽的三个拱，挂到西口进来头顶那片空岩顶上
    "篷布": {"at": [4376, 75], "fade_y": [75, 91, 167, 187]}}      # 花栏：往西挪 80，原来那盆大叶子正好挡住银行的门（570, 180）
# 接的时候挪过位置的写在这儿：{图的名字: {"at": …, "fade_y": …}}。画的人改了位置就从这儿删掉（第三轮的四件都已经并进它的 json）
FQ = SRC / "前景/样张"
REDO, REDONE = SRC / "前景/重画", {"货堆", "篷布_动", "前景_一筐瓜", "前景_石榴", "前景_鱼干", "前景_旧鼓", "前景_花盆", "食槽", "地窖缸", "地窖缸_翻", "瓜藤", "瓜藤_翻", "竹匾_翻", "仙人掌", "撑脚", "瓦垛", "龙舌兰", "破盆",
    "倒罐", "封口缸", "染布_动", "根帘_动", "根帘_翻_动", "兽骨", "稻草人_动", "大风筝_动", "船壳圈",
    "翻倒的车_动", "水草_动", "近蕨_动", "风蚀石", "大叶_动", "陶管_动", "独轮车", "车轮", "龙舌兰", "前景_挂着的席子", "前景_辣椒蒜", "前景_伞"}      # sand-far 重画了、点过头的：先读这里的，原来那张不动
TALL = {k: v for k, v in read(REDO / "补头尾/补头尾.json")["件"].items() if k in ("木柱_动", "窑口", "石拱", "滑轮架_动", "大风筝_动", "粗根")}      # 补了头尾的：照它的左上角和大小，露出来的高矮还是 edges() 算
TALL |= {k: v for k, v in read(REDO / "第7轮.json")["件"].items() if k not in TALL}      # 第 7 轮连左右一起补了的，大小、左上角都变了
TALL["风蚀石"] |= {"at": [4610, -1850]}      # sand-key 的 暗渠前景八处：往东让，沙筛放进来。傍晚那张跟着
SWUNG = read(REDO / "会晃/会晃.json")      # 拆成零件图的 17 件（云/tools/sand_town/前景/会晃.py）：一件件各晃各的，怎么动是 sway.gd 现画，不再放七格
LOOSE = {"翻倒的车", "水草", "近蕨"}      # 底边是散开的碎土，不是一刀平的：不用贴着屏幕边，换层时照样往下沉
gone = {o for v in FRONT.values() for o in v}
off = lambda n: {"look": "old"} if n in gone else {}
slope("最前", ["最前", 0], **off("坡/最前"))
layer("最前_上街", ["最前", 0], ref=2590, speed=1.35, fade_y=FADE["最前_上街"], **off("最前_上街"))
layer("最前_树下", ["最前", 0], ref=2590, speed=1.35, fade_y=FADE["最前_树下"], **off("最前_树下"))
assert not bits, bits.keys()


CELL = 8
def solid(im, w):
    """哪些地方是实的：8 像素一格，会晃的七格里任何一格有四分之一是实的就算。一行一串，# 实 . 空。stream.gd 用它看有没有挡住警察"""
    a = np.asarray(im)[..., 3] > 0
    a = np.stack([a[:, i:i + w] for i in range(0, a.shape[1], w)])
    a = np.pad(a, ((0, 0), (0, -a.shape[1] % CELL), (0, -w % CELL)))
    k = a.reshape(len(a), a.shape[1] // CELL, CELL, a.shape[2] // CELL, CELL).mean((2, 4)).max(0) >= .25
    return ["".join(".#"[int(v)] for v in r) for r in k]


def glow(src):
    """刚放上去的那件有没有傍晚的暖橙（同名 _傍晚.png，一样大）：裁紧了叠在它上面，位置、格数、露几成都跟着它（stream.gd 的 _follow）"""
    f = moved.held(src.with_name(src.stem + "_傍晚.png")); on = wide[-1]
    if src.parent not in (REDO, REDO / "新件", REDO / "新件/会动") or not f.exists(): return
    im = Image.open(f).convert("RGBA"); n = on.get("cells", 1); w, h = on["size"]; assert im.size == (w * n, h), f
    cut = [im.crop((i * w, 0, (i + 1) * w, h)) for i in range(n)]; box = [b for c in cut if (b := c.getbbox())]; l, t, r, b = min(q[0] for q in box), min(q[1] for q in box), max(q[2] for q in box), max(q[3] for q in box); row = Image.new("RGBA", ((r - l) * n, b - t))
    for i, c in enumerate(cut): row.paste(c.crop((l, t, r, b)), (i * (r - l), 0))
    wide.append({"layer": on["layer"] + "_晚", "pic": save(row, "前/晚/" + src.stem), "at": [on["at"][0] + l, on["at"][1] + t], "size": [r - l, b - t], "over": ["最前", 1], "look": "new", "ref": on["ref"], "speed": on["speed"], "with": on["pic"], "eve": True, **{k: on[k] for k in ("cells", "wind") if k in on}})


INNER = {"晾绳": 163, "席檐": 163, "木柱": 163, "滑轮架": 18}      # 有人站得住的地方（缸婆家屋檐、上街东口）正好在放长的那一段里，会半露：这几件往里放，到这个数全出来
REST = {"稻草人": {0: -235, 1: -195}, "风蚀石": {2: -1650, 3: -1610}, "篷布": {2: 227, 3: 267}}      # 镜头会停在淡到一半的高低上（晒场 -193，塌井东台阶最低 -1657），站着就是个鬼影：把数挪到停不住的地方。tools/fade_check.py 查
def edges(name, im, y, fy):
    """换层时怎么走。淡得太急的（不到 30 格）往外放到 40 格：图边会露出来的那一头，stream.gd 的 _stick 让它贴着屏幕边。
    flat = 上边、下边是不是贴着屏幕边的；leave 保留旧数据的挂向，游戏里两种都在原地缓慢淡入淡出"""
    flat = [abs(fy[0] - y) < 1, 0 <= y + im.height - 270 - fy[3] < 20]; fy = list(fy)          # 规矩：挂着的第一个数 = 图的上边，立着的最后一个数 = 图的下边减 270
    if -9000 < fy[0] and fy[1] - fy[0] < 30: fy[1] = INNER.get(name, fy[1]); fy[0] = fy[1] - 40
    if fy[3] < 9000 and fy[3] - fy[2] < 30: fy[3] = fy[2] + 40
    for i, v in REST.get(name, {}).items(): fy[i] = v
    if name == "风蚀石": return {"fade_y": fy, "flat": [False, True], "leave": 1}      # 往下沉出画面（sand-far），下边贴住屏幕边：镜头 (4356,-1661) 底下露过一条亮缝（sand-land 的 切边补）
    if name in LOOSE: return {"fade_y": fy, "flat": [False, False], "leave": 1}
    return {"fade_y": fy, "flat": flat, **({"leave": -1 if flat[0] else 1} if flat[0] != flat[1] else {})}


assert set(REST) <= {Path(q["pic"]).stem for v in read(FQ / "接入_wide.json").values() if isinstance(v, list) for q in v if isinstance(q, dict)}, "REST 里的名字对不上"
front, n_front = read(FQ / "接入_wide.json"), 0
assert set(FRONT) == set(front) - {"_说明"}, "接入_wide.json 里的段和 FRONT 对不上"
for name in FRONT:
    for q in front[name]:
        if Path(q["pic"]).stem in HOLD: continue
        q = q | MOVE.get(Path(q["pic"]).stem, {})
        src = FQ / "件" / (q.get("strip") or q["pic"]).split("/")[-1]
        if src.stem in TALL and src.stem not in STAY: q = q | {k: TALL[src.stem][k] for k in ("at", "size")}
        if src.stem == "泥车": q["at"] = [q["at"][0], 386]  # 瓜棚前的车斗留在脚下，晚图一起挪
        if src.stem in REDONE: src = REDO / src.name
        elif src.stem in TALL: src = REDO / "补头尾" / src.name
        if src.stem in STAY: src = OUT / "前" / src.name
        if src.stem in SWUNG and src.stem not in STAY:
            g, src = SWUNG[src.stem], REDO / "会晃" / src.name; pad, (w, h) = g["左边多出"], g["size"]; assert [w - 2 * pad, h] == q["size"] and q["speed"] > 1 and "kick" not in q, q
            sheet = Image.open(moved.held(src)).convert("RGBA"); assert list(sheet.size) == g["sheet"], src; fy = q["fade_y"]; more = {k: g[k] for k in ("size", "sheet", "hang")}; at = [q["at"][0] - pad, q["at"][1]]
            assert fy[0] >= q["at"][1] and (fy[3] <= q["at"][1] + h - 270 or q["at"][1] + h - 270 < (fy[1] + fy[2]) / 2), ("切平的边会露出来", name, q["pic"])
            wide.append({"layer": q["layer"], "pic": save(sheet, "前/" + src.stem), "at": at, "over": q["over"], "look": "new", "ref": q["ref"], "speed": q["speed"], **edges(Path(q["pic"]).stem, sheet.crop((0, 0, 1, h)), q["at"][1], fy), "part": name, **more, "solid": solid(np.concatenate([np.asarray(swing.pose(sheet, (w, h), g["hang"], flat=f)) for f in (-1, 0, 1)], 1), w)})
            n_front += 1; on, e = wide[-1], src.with_name(src.stem + "_傍晚.png")
            if e.exists(): e = Image.open(e).convert("RGBA"); assert e.size == sheet.size, src; wide.append({"layer": on["layer"] + "_晚", "pic": save(e, "前/晚/" + src.stem), "at": at, "over": ["最前", 1], "look": "new", "ref": q["ref"], "speed": q["speed"], "with": on["pic"], "eve": True, **more})
            continue
        pic, _, size = put(src, "前/" + src.stem, False)
        im, (w, h) = Image.open(moved.held(src)).convert("RGBA"), q["size"]
        cells = q.get("cells", 1)
        assert size == [w * cells, h] and q["speed"] > 1 and q["over"][0] == "最前", q
        top, low = (np.asarray(im)[r, :, 3].any() for r in (0, -1))
        fy = q["fade_y"]
        mid = (fy[1] + fy[2]) / 2                   # 平时镜头在这么高。图的边在画面外头的才是切口，在画面里的（竹匾的圆顶、陶铃的口）本来就是它的边
        if top and q["at"][1] <= mid: assert fy[0] >= q["at"][1], ("上沿切平的地方会露出来", name, q["pic"])
        if low and q["at"][1] + h - 270 >= mid: assert fy[3] <= q["at"][1] + h - 270, ("下沿切平的地方会露出来", name, q["pic"])
        more = {"kick": q["kick"]} if "kick" in q else {}
        if cells > 1:                                 # wind = 比同一处的风晚几秒，挨着的几件错开一点
            assert cells == 7 and q["sway"] == SWAY, ("七格要从最左歪到最右，3 不歪", q); more |= {"cells": 7, "wind": round(n_front * 5 % 18 * .035, 2)}
        if cells > 1: assert max(q["sway"] + q.get("kick", [])) < cells, q
        wide.append({"layer": q["layer"], "pic": pic, "at": q["at"], "size": [w, h], "over": q["over"], "look": "new", "ref": q["ref"], "speed": q["speed"], **edges(Path(q["pic"]).stem, im, q["at"][1], fy), "part": name, **more, "solid": solid(im, w)})
        n_front += 1; glow(src)
# 第四轮新加的（sand-far，前景/重画/新件/会动/会动.json）：过了审的才写在这儿，写的是归哪一段
def fourth():
    global n_front
    book, d = read(REDO / "新件/会动/会动.json"), REDO / "新件"
    for n, part in (("泥燕窝", "集市"), ("燕子_动", "集市"), ("染线_动", "集市"), ("石柱", "集市"), ("鱼篓", "集市"), ("石锚", "集市"), ("棚杆", "集市"), ("线轴", "暗上"), ("芦苇_动", "集市"), ("吊板_动", "集市"), ("锔钉", "暗上"), ("沉石", "暗渠")):
        q = book[n] | ({"at": [9192, 910], "size": [330, 118]} if n == "石锚" else {})      # 石锚换矮的，倒在泥里（sand-far 的 傍晚走一遍），会动.json 里还是旧数
        im = Image.open(moved.held((d / "会动" if n.endswith("_动") else d) / f"{n}.png")).convert("RGBA"); (w, h), c = q["size"], q.get("cells", 1); assert list(im.size) == q.get("sheet", [w * c, h]), n
        body = np.concatenate([np.asarray(swing.pose(im, (w, h), q["hang"], flat=f)) for f in (-1, 0, 1)], 1) if "hang" in q else im
        more = {k: q[k] for k in ("sheet", "hang", "cells", "wind", "sway", "start") if k in q}
        if any("kick" in b for b in q.get("hang", {}).get("bits", [])): more["kick"] = [0] * 30      # 不是格子：stream.gd 借它的长度计时，三秒里跟着她摆一下（_shove）
        wide.append({"layer": "近前", "pic": save(im, "前/" + n), "at": q["at"], "size": [w, h], "over": ["最前", 1], "look": "new", "ref": q["ref"], "speed": q["speed"], "fade_y": q["fade_y"], "flat": q["flat"], "leave": q["leave"], "part": part, **more, "solid": solid(body, w)})
        n_front += 1
        src = (d / "会动" if n.endswith("_动") else d) / f"{n}.png"; eve = src.with_name(n + "_傍晚.png")
        if "hang" not in q: glow(src)
        elif eve.exists():                                     # 会晃的：傍晚那张和白天的零件一样排，整张拿来，跟着一起晃
            e = Image.open(eve).convert("RGBA"); assert e.size == im.size, n; on = wide[-1]
            wide.append({"layer": "近前_晚", "pic": save(e, f"前/晚/{n}"), "eve": True, "with": on["pic"], **{k: on[k] for k in ("at", "size", "over", "look", "ref", "speed", "sheet", "hang")}})
fourth()
# 镇西到集市东头补的、换的（sand-key，前景/镇上新/）：撤 = 换下来的两件，挪 = 往右让开的，傍晚那张都跟着
def fresh_front():
    global n_front
    d = SRC / "前景/镇上新"; book = read(d / "位置.json"); name_ = lambda w: Path(w["pic"]).name
    for n in book["撤"]: assert any(name_(w) == n and "speed" in w for w in wide), n
    wide[:] = [w for w in wide if not ("speed" in w and name_(w) in book["撤"])]
    for n, dx in book["挪"].items():
        hit = [w for w in wide if "speed" in w and name_(w) == n.replace("_动", "")]; assert len(hit) == 2, (n, len(hit))      # 会晃的零件到后面才拆成 _动，这会儿还是整张；白天、傍晚各一条
        for w in hit: w["at"] = [w["at"][0] + dx, w["at"][1]]
    for d in (d, SRC / "前景/暗渠新"):                    # 后一夹是暗渠前景八处（sand-key）。会动/ = 会晃的（sand-touch 拆的，镇上六件、暗渠五样）：一件换掉同名的那条
        book = read(d / "位置.json"); hung = {Path(q["图"]).stem.removesuffix("_动"): q for q in read(d / "会动/位置.json")["件"]}; assert set(hung) <= {Path(q["图"]).stem for q in book["件"]}
        if d.name == "镇上新": hung["线轮"] |= read(SRC / "前景/挪开/线轮_动.json") | {"图": "../挪开/线轮_动.png", "傍晚": "../挪开/线轮_动_傍晚.png"}      # 往左让开，斜着上天的线改成垂到筐里（sand-far）。at 已经是挪好的
        for q in book["件"]: fresh_one(d, hung.get(Path(q["图"]).stem, q))
    assert not book["撤"]
def fresh_one(d, q):
    global n_front
    if q["图"] in NOT_YET: return
    n = Path(q["图"]).stem; pic, _, size = put(d / q["图"], "前/" + n, False); assert size == q.get("sheet", q["size"]), n
    im = Image.open(moved.held(d / q["图"])).convert("RGBA"); assert set(im.getchannel("A").tobytes()) <= {0, 255}, n
    body = np.concatenate([np.asarray(swing.pose(im, q["size"], q["hang"], flat=f)) for f in (-1, 0, 1)], 1) if "hang" in q else im
    wide.append({"look": "new"} | {k: v for k, v in q.items() if k not in ("图", "傍晚")} | {"pic": pic, "solid": solid(body, q["size"][0])}); n_front += 1
    if "傍晚" not in q: return
    pic_, _, size = put(d / q["傍晚"], "前/晚/" + n, False); assert size == q.get("sheet", q["size"]), n
    wide.append({"layer": q["layer"] + "_晚", "pic": pic_, "eve": True, "with": pic, "look": "new", "over": [q["over"][0], q["over"][1] + 1], **{k: q[k] for k in ("at", "size", "ref", "speed", "sheet", "hang") if k in q}})
NOT_YET = ()                                         # 还没审过、先不接的
q_ = read(SRC / "河床前景/位置.json")             # 冲下来的树干（sand-land）
for n, to in (("冲下来的树干", "前/冲下来的树干"), ("晚_冲下来的树干", "前/晚/冲下来的树干")):
    q = q_[n]; pic, _, size = put(SRC / "河床前景" / q["pic"], to, False); assert size == q["size"], n
    wide.append(q | {"pic": pic} | ({"with": "res://planets/art/jing/前/" + q["with"]} if "with" in q else {}))
n_front += 1
far_town = read(REDO / "新件/远镇.json")      # 站在鼓楼顶回头看得见来时的陶瓦镇：和河谷一个速度，紧跟在它后面画
put(REDO / "新件/远镇.png", "远新/远镇", False); new["layers"].insert(next(i for i, l in enumerate(new["layers"]) if l["name"] == "河谷") + 1, far_town["layer"])
for t in far_town["things"]:
    n = Path(t["pic"]).stem
    if n in LIVE["去"]: continue
    assert put(REDO / f"新件/{n}.png", "远新/" + n, False)[2] == [t["w"] * t["cells"], t["h"]], n; new["things"].append(t)
for n, i in (("谷东", next(i for i, l in enumerate(new["layers"]) if l["name"] == "河谷") + 1), ("谷中", next(i for i, l in enumerate(new["layers"]) if l["name"] == "河谷") + 1), ("路东", next(i for i, l in enumerate(new["layers"]) if l["name"] == "空气"))):      # 远景里空的两段（sand-far 的 远景层次/）：河谷东头、赶集路东头
    q = read(SRC / f"远景层次/{n}.json")["layer"]; assert put(SRC / f"远景层次/{n}.png", "远新/" + n, False)[2] == q["size"], n; new["layers"].insert(i, q)
for t in VALE["things"] + LIVE["加"]:
    n = Path(t["pic"]).stem; assert put(SRC / f"远景层次/{n}.png", "远新/" + n, False)[2] == [t["w"] * t["cells"], t["h"]], n; new["things"].append(t)
for n, turns in LIVE["轮值"].items():               # 各在第几秒动（backdrop.gd 的 place()）。同名两件的照先后各一条
    mine = [t for t in new["things"] if Path(t["pic"]).stem == n]; assert len(mine) == len(turns), n
    for t, w in zip(mine, turns): t.update(w)
def walk_far():
    """照 走片.json 改远景。滑动比例一个没动。石拱和近坡_东 同一个速度，ground = 只在地上画：暗渠那间用同一套远景，不藏掉就成了两座一样的"""
    L, at, stem = new["layers"], lambda n: next(i for i, l in enumerate(new["layers"]) if l["name"] == n), lambda t: Path(t["pic"]).stem; far_, seen = WALK["往右挪"], set()
    assert not set(WALK["去掉的层"]) & {l["name"] for l in L}; L[at("路东")]["at"] = WALK["路东_at"]; new["roads"][far_["路"]] = [[x + far_["格"], y] for x, y in new["roads"][far_["路"]]]
    for t in new["things"]:
        if stem(t) not in far_["件"] or t["layer"] != "沙尘": continue
        seen.add(stem(t))
        if "road" in t: t |= {k: t[k] + far_["格"] for k in ("x", "from", "to")}
        else: t["at"] = [t["at"][0] + far_["格"], t["at"][1]]
    assert seen == set(far_["件"]), seen ^ set(far_["件"])
    for key, after_, more in (("添层", "河谷", {}), ("石拱", "近坡_东", {"ground": True})):
        q = {k: v for k, v in WALK[key].items() if k not in ("画在", "只在")} | more; assert put(SRC / f"远景层次/走片/{q['name']}.png", "远新/" + q["name"], False)[2] == q["size"], q["name"]; L.insert(at(after_) + 1, q)
    new["roads"] |= WALK["添路"]
    for t in WALK["添件"]: assert put(SRC / f"远景层次/走片/{stem(t)}.png", "远新/" + stem(t), False)[2] == [t["w"] * t["cells"], t["h"]], t["pic"]; new["things"].append(t)
walk_far()
q = read(SRC / "远景层次/崖顶.json"); assert put(SRC / "远景层次/崖顶.png", "新/镇/崖顶", False)[2] == q["size"]; wide.append(q)      # 窑坡崖顶上的窗，盖在崖上（sand-far）
for d in ("地上地下", "地上地下二", "棚顶上", "口子"):          # 梯子口的沿、空棚顶上搁的东西、三对换场的口子（sand-land）。棚顶七件跟着棚子沉：图名写在 拆集市.py 的「挂」里，跑完这个再跑它
    for q in read(SRC / d / "件.json"):
        if q.get("凉沟"): continue                       # 归 lianggou_make.py
        pic, _, size = put(SRC / d / f"{q['名']}.png", "新/口子/" + q["名"], False); assert size == q["size"], q["名"]
        wide.append({"layer": q["名"], "pic": pic, "at": q["at"], "size": size, "over": q["over"], "look": "new"})
for q in read(REDO / "渠底土.json"):              # 暗渠脚下的土断面，盖在地面前头（sand-far，前景第 6 轮）
    pic, cut, size = put(REDO / Path(q["pic"]).name, "新/渠/" + Path(q["pic"]).stem); wide.append(q | {"pic": pic, "at": [q["at"][0] + cut[0], q["at"][1] + cut[1]], "size": size})
for q in [q | {"夹": d} for d in ("脚底下的土", "脚底下的土二") for q in read(SRC / d / "件.json")]:          # 脚底下的土两批（sand-land）：渠 32、33、34 三件盖在渠底土上，要排在它后头
    if q.get("凉沟"): continue                       # 归 lianggou_make.py
    pic, _, size = put(SRC / q["夹"] / f"{q['名']}.png", "新/口子/" + q["名"], False); assert size == q["size"], q["名"]
    wide.append({"layer": q["名"], "pic": pic, "at": q["at"], "size": size, "over": q["over"], "look": "new"})
for q in read(SRC / "踩得动/大图.json"):          # 踩上去会动的三件：大车、破车架、草料包，从 lower 里抠出来的（云/tools/sand_town/踩得动/出.py，装图.sh 里先跑）
    pic, _, size = put(SRC / "踩得动" / q["pic"], "新/踩/" + Path(q["pic"]).stem, False); assert size == q["size"]; wide.append(q | {"pic": pic})
for q in read(SRC / "街影/影.json"):               # 集市街上的影子：棚、摊、柱、房子落在地上的，白天傍晚各一套（sand-light 的 街影/出.py）。摊子挪了先重跑它
    pic, cut, size = put(SRC / "街影" / Path(q["pic"]).name, "新/集/街影/" + Path(q["pic"]).stem); wide.append(q | {"pic": pic, "at": [q["at"][0] + cut[0], q["at"][1] + cut[1]], "size": size})
# 新样子才有的：照进地下的光柱（加法，盖在地面上），集市开头那一段地（那边还没重画，不盖上是一刀竖切）
def ship(shade):
    """飞船从 lower 里拆出来单独一张，往后要抖、要飞走（sand-land 的 飞船抠出来/件.json）。同一层照这儿的先后画：抖的时候只挪「飞船」，土不动；坑平时整个被飞船影盖着。
    lower 换成没飞船的那张在 moved.py 的 LATER。lower 或影子重出过，要先重跑 land/飞船抠出来.py，不然这里会停下"""
    d = SRC / "飞船抠出来"; at = read(d / "件.json"); a = lambda im: np.asarray(im.convert("RGBA"))
    whole = SRC / "踩上去会动/陶瓦镇/抠好的/逆光/陶瓦镇/sand_zhenxi/lower.png"
    assert np.array_equal(a(Image.open(whole)), a(Image.open(d / "原样/lower.png"))) and np.array_equal(a(shade), a(Image.open(d / "原样/影_zhenxi.png"))), "sand_zhenxi 的 lower 或影子换过了：先重跑 云/tools/sand_town/land/飞船抠出来.py"
    for n, name, over in (("飞船", "飞船", ["lower", 1]), ("船前的土", "飞船", ["lower", 1]), ("坑", "飞船", ["main", 1]), ("影_zhenxi_没飞船", "影", ["main", 1]), ("飞船影", "影", ["main", 1])):
        pic, cut, size = put(d / f"{n}.png", "新/影_zhenxi" if n.startswith("影_") else "新/镇/" + n)
        wide.append({"layer": name, "pic": pic, "at": [at[n]["在"][0] + cut[0] - 1960, at[n]["在"][1] + cut[1]], "size": size, "over": over, "look": "new", **({"sunny": True} if name == "影" else {})})


for blk, (d, x, y) in {"huaishu": ("槐树下", 0, 0), "zhenxi": ("陶瓦镇/sand_zhenxi", -1960, 0), "yaopo": ("陶瓦镇/sand_yaopo", 1440, -270), "tukeng": ("陶瓦镇/sand_tukeng", 3100, 220), "ganji": ("陶瓦镇/sand_ganji", 4040, 40)}.items():
    if (LIT / d / "影.png").exists():                                                                                             # 地上的东西落的影子，不透明
        im = np.array(Image.open(LIT / d / "影.png").convert("RGBA")); g = np.array(Image.open(LIT / d / "main.png").convert("RGBA"))[:im.shape[0], :im.shape[1]]
        t = im[:g.shape[0], :g.shape[1]]; t[(t[..., :3].astype(int).sum(2) > g[..., :3].astype(int).sum(2) + 30) & (g[..., 3] > 0)] = 0      # 影子不许比地亮：地面换过、影子还是照旧地面画的，会露出一粒粒亮点
        if blk == "ganji": sack = im[356:371, 357:394].copy(); im[356:371, 357:394] = 0; to = im[356:371, 376:413]; to[sack[..., 3] > 0] = sack[sack[..., 3] > 0]      # 路上的麻袋往东挪了 19（罐蟹要站它原来的地方，位置在 sand_new.json），脚下的影子跟着挪
        if blk == "zhenxi": ship(Image.fromarray(im).crop(Image.fromarray(im).getbbox())); continue
        im = Image.fromarray(im); box = im.getbbox(); wide.append({"layer": "影", "pic": save(im.crop(box), "新/影_" + blk), "at": [x + box[0], y + box[1]], "size": [box[2] - box[0], box[3] - box[1]], "over": ["main", 1], "look": "new", "sunny": True})
    if (LIT / d / "光柱.png").exists() and sun_beams.open_(LIT / d / "光柱.png").getbbox(): add("光柱", LIT / d / "光柱.png", "新/光柱_" + blk, [x, y], ["main", 2], look="new", add=True)       # 开了会动的太阳光（air.gd 的 sun）就归它画，stream.gd 这边不露
# 集市（只有新样子）。先后 54 是房子：54 以前的（后排、鼓楼……）放在崖和桥中间；55～59 在房子前、桥后，被桥挡住的抠掉；60 起的在桥前头。小物件是 walk.json 的 props，tools/newlook_art.py 拷
# when = 哪几段有（摊子，收了就只剩架子）；dusk = 傍晚乘到什么颜色（sand-houses 定的，成品/接入说明.md「集市傍晚」），不写就和地面一样
DUSK = {"最后": [.70, .48, .47], "后排": [.63, .41, .40], "头顶篷": [.90, .62, .51]}
NUDGE = {"前景_伞": -165}                         # 接的时候往旁边挪几像素。伞：弯把子和后面摊子的横梁一样高，原来走过去有半屏钩在一起；挪到鼓楼那面空墙前头，它在画面里的时候横梁总在它右边
SHOP = {"糖铺檐布": "sand_ji_s2/tang", "菜铺檐棚": "sand_ji_s4/cai", "茶馆的壶牌": "sand_ji_x4/cha"}      # 贴在前墙上的，进了屋跟着淡
OURS = ("吊粮的梁", "吊着的粮袋", "漏下来的粮")      # 换成会动的了，归 scripts/sack.gd 画（云/tools/sand_town/集市/吊粮袋/装.py）
STREET = SRC / "集市街上/待审"; BEHIND = read(STREET / "位置.json")["换"]      # 最远那排楼并成矮墙（sand-key 的 集市街上），全街八张；鼓楼西边那根细土柱收矮了
GONE_TOWER = read(STREET / "位置.json")["拿掉"]; assert set(BEHIND) | set(GONE_TOWER) <= set(ji.PIECE)
CLOTHS = SRC / "集市街上/布庄"; q_ = read(CLOTHS / "位置.json"); FRONT, GONE_TOWER = q_["换"], GONE_TOWER + q_["拿掉"]; assert set(FRONT) | set(q_["拿掉"]) <= set(ji.PIECE)      # 布庄前头的布和杆子（sand-key）。「新」里那条白布归 hang.gd，这儿不贴
TENTS, ROW = SRC / "沙漠房子/待审/风塔帐篷", SRC / "集市街上/后排帐篷"; assert len([*ROW.glob("后摊_*.png")]) == 9      # 后排帐篷九张连着画的，要一起换（sand-far）
for n, p in ji.PIECE.items():
    if n in GONE_TOWER: continue
    if n in BEHIND:
        pic, cut, size = put(STREET / f"{n}.png", f"新/集/{n}"); assert size == BEHIND[n]["size"], n
        wide.append({"layer": n, "pic": pic, "at": BEHIND[n]["at"], "size": size, "over": ["cliff", 1], "look": "new", "dusk": DUSK[p["层"]]}); continue
    if p["层"] in ("房", "小物件") or n in OURS or n in HOLD: continue
    if n in FRONT: p = p | {"at": [FRONT[n]["at"][i] + ji.CORNER[i] for i in (0, 1)], "大小": FRONT[n]["size"]}; assert FRONT[n].get("when") == p["时"], n
    src = CLOTHS / f"{n}.png" if n in FRONT else REDO / f"{n}.png" if n in REDONE else ji.thing(n); im = Image.open(moved.held(src)).convert("RGBA"); at = ji.town(p["at"]); assert list(im.size) == p["大小"], n
    if n in NUDGE: at = [at[0] + NUDGE[n], at[1]]
    if p["层"] == "前景":
        lo, hi = [None if v is None else v - ji.CORNER[1] for v in p["镜y"]]
        fy = [*((at[1], max(lo, at[1] + 14)) if lo is not None else (-9999, -9998)), *((hi - 20, hi) if hi is not None else (9998, 9999))]
        a = np.asarray(im)[..., 3] > 0
        if a[0].any() and lo is not None: assert lo >= at[1], n
        if a[-1].any() and hi is not None: assert hi <= at[1] + im.height - 270, n
        wide.append({"layer": n, "pic": save(im, f"前/{n}"), "at": at, "size": list(im.size), "over": ["最前", 0], "look": "new", "ref": 8790 - ji.CORNER[0], "speed": 1.25, **edges(n, im, at[1], fy), "part": "集市", "solid": solid(im, im.width)})
        n_front += 1; glow(src); continue
    if 54 < p["先后"] < 60: im = ji.under(im, p["at"])
    box = im.getbbox(); tone = [1, 1, 1] if n.endswith("点着") else DUSK.get("头顶篷" if n.startswith("头顶篷") else p["层"])
    wide.append({"layer": n, "pic": save(im.crop(box), f"新/集/{n}"), "at": [at[0] + box[0], at[1] + box[1]], "size": [box[2] - box[0], box[3] - box[1]], "over": ["cliff", 1] if p["先后"] < 54 else ["main", 5], "look": "new",
        **({"when": p["时"]} if p["时"] else {}), **({"dusk": tone} if tone else {}), **({"fades": SHOP[n]} if n in SHOP else {}), **({"stand": True} if p["层"] == "前排" and p["先后"] > 54 else {})})
    if (ROW / f"{n}.png").exists():
        im = Image.open(moved.held(ROW / f"{n}.png")).convert("RGBA"); assert [*im.size] == wide[-1]["size"], n; save(im, f"新/集/{n}")
    elif (TENTS / f"{n}.png").exists():                              # 断开的帐篷排、矮了一截的风塔（sand-houses 照装着的这张改的，已经裁过边）
        im = Image.open(moved.held(TENTS / f"{n}.png")).convert("RGBA"); assert [*im.size] == wide[-1]["size"], n; save(im, f"新/集/{n}")
for n, when in (("当中", ["morning", "evening"]), ("左边", ["noon", "afternoon"])):      # 茶馆的大茶壶（sand-houses 的 门里门外），贴在前墙前面，进了屋跟着墙没
    pic, _, size = put(SRC / f"沙漠房子/待审/门里门外/areas/sand_ji_x4/houses/cha/茶壶_{n}.png", f"新/集/茶馆的大茶壶_{n}", False)
    wide.append({"layer": "茶馆的大茶壶", "pic": pic, "at": [8907, 574], "size": size, "over": ["main", 5], "look": "new", "when": when, "fades": "sand_ji_x4/cha", "stand": True})
FEET = SRC / "沙漠房子/待审/脚下"                       # 照游戏里那张（裁过边的）改的几处脚下（sand-houses）：街后、两堆菜筐，另添一截石墙尾
for f in sorted((FEET / "jing").rglob("*.png")):
    n = str(f.relative_to(FEET / "jing").with_suffix("")); q = next(w for w in wide if w["pic"] == f"res://planets/art/jing/{n}.png"); im = Image.open(moved.held(f)).convert("RGBA"); assert [*im.size] == q["size"], n; save(im, n)
WORN = SRC / "沙漠房子/待审/墙面二/jing"           # 四座楼墙上的痕迹（sand-houses 的 墙面近看第 2 轮），贴片，和图一样大
for f in sorted(WORN.rglob("*.png")):
    n = str(f.relative_to(WORN).with_suffix("")); im, a = Image.open(OUT / f"{n}.png").convert("RGBA"), Image.open(moved.held(f)).convert("RGBA"); assert a.size == im.size, n; im.alpha_composite(a); save(im, n)
for q in read(FEET / "件_加.json"):
    pic, _, size = put(FEET / Path(q["pic"]).name, q["pic"][len("res://planets/art/jing/"):-4], False); assert size == q["size"] and "res://planets/" + pic.removeprefix('res://planets/') == q["pic"], q
    wide.insert(next(i for i, w in enumerate(wide) if w["pic"] == "res://planets/art/jing/新/镇/街后.png") + 1, q | {"pic": pic})
fresh_front()
for n, (dx, dy, many) in {"大秤": (-40, 110, 2), "土根": (-40, 0, 1), "地窖缸": (0, 16, 1), "水车": (-80, 0, 1),
        "沙筛": (0, 75, 2), "吊筐": (0, -75, 1), "前景_一筐瓜": (80, 30, 2), "前景_鱼干": (0, -50, 1), "补船": (-22, 0, 2)}.items():      # 让开梯子口、井口（sand-far 的 前景/挪开_第1轮.json）。大秤白天、傍晚两条一起挪，地底下的三件只有一条。第二行是 sand-air 的 主次再看：别盖住她、别压着太阳，中午和傍晚挪一样多；大秤还要再往下 110，等它核完
    hit = [w for w in wide if "speed" in w and Path(w["pic"]).stem.removesuffix("_动") == n]; assert len(hit) == many, (n, len(hit))
    for w in hit: w["at"] = [w["at"][0] + dx, w["at"][1] + dy]
CROW = SRC / "主次再看/稻草人"
for q in read(CROW / "件.json"):                     # 晒场的稻草人换成小的，站在坡顶；近处换一捆草（sand-air 的 主次再看第 2 轮）
    n = "前景_草捆_傍晚" if q.get("eve") else Path(q["pic"]).stem; im = Image.open(moved.held(CROW / f"{n}.png")).convert("RGBA"); assert [*im.size] == q.get("sheet", q["size"]), n
    assert save(im, q["pic"][len("res://planets/art/jing/"):-len(".png")]) == q["pic"], n; wide.append(q)
# 前景_辣椒蒜 是上面这一段才加的，所以放在这儿
# 昨天被偷光了货的摊子早上不来（sand-things 的 不出摊/，旗子归 law.gd 的 _late）。罐子摊借傍晚那张扎起来的棚；草席帘垫在檐棚底下。不写 when：晌午他还没来，这几样也还在
for q in read(SRC / "不出摊/位置.json"):
    pic, cut, size = put(SRC / "不出摊" / q["pic"], "新/集/" + q["layer"])
    i = next((i for i, w in enumerate(wide) if w["layer"] == q.get("under")), len(wide)); wide.insert(i, {k: v for k, v in q.items() if k != "under"} | {"pic": pic, "at": [q["at"][0] + cut[0], q["at"][1] + cut[1]], "size": size})
q = read(SRC / "光落下/灯笼棚/落光.json"); im = Image.open(moved.held(SRC / "光落下/灯笼棚" / q["pic"])).convert("RGBA"); assert im.size == (q["size"][0] * q["cells"], q["size"][1])      # 灯笼照在棚底、柱子、箱盖上的光
wide.insert(next(i for i, w in enumerate(wide) if w["layer"] == "摊_灯笼_点着") + 1, q | {"pic": save(im, "新/集/摊_灯笼_落光")})
q = next(w for w in wide if w["layer"] == "收摊_条纹棚"); wide.insert(wide.index(q) + 1, {k: v for k, v in q.items() if k != "when"} | {"layer": "不出摊_条纹棚", "unless": "here_jar_seller"})
for q in read(SRC / "手边/位置.json"):              # 居民脚边各人搁的一样小东西（sand-things 的 手边.py），人在的时段才有
    pic, cut, size = put(SRC / "手边" / q["pic"], "新/件/" + q["layer"]); wide.append(q | {"pic": pic, "at": [q["at"][0] + cut[0], q["at"][1] + cut[1]], "size": size})
# 暗渠（只有新样子）。次序照 sand-land 的 渠铺.py：主层 → 影 → 小物件 → 灯火 → 光柱、波光（加法）→ 水 → 人和木盆 → 近岸。木盆、鱼、7 号水闸归 scripts/under.gd、sluice.gd（tools/anqu_new.py 出数）
CANAL, CX, CY = LIT / "暗渠", 640, -1960
def clear(im):
    """加法的图：黑的地方加了也没用，改成透明，好裁掉"""
    a = np.array(im); a[a[..., :3].sum(-1) == 0] = 0
    return Image.fromarray(a)
def moving(layer, files, name, at, over, **more):
    """循环的几格：竖着切成 400 宽一段、各自裁紧，每段几格横排成一张，读起来一张不超过一帧的量"""
    fs = [f if isinstance(f, Image.Image) else Image.open(f).convert("RGBA") for f in files]
    if more.get("add"): fs = [clear(f) for f in fs]
    for k, x in enumerate(range(0, fs[0].width, 400)):
        cut = [f.crop((x, 0, min(x + 400, f.width), f.height)) for f in fs]
        box = [b for f in cut if (b := f.getbbox())]
        if not box: continue
        l, t, r, b = min(q[0] for q in box), min(q[1] for q in box), max(q[2] for q in box), max(q[3] for q in box)
        row = Image.new("RGBA", ((r - l) * len(cut), b - t))
        for i, f in enumerate(cut): row.paste(f.crop((l, t, r, b)), (i * (r - l), 0))
        wide.append({"layer": layer, "pic": save(row, f"{name}_{k}"), "at": [at[0] + x + l, at[1] + t], "size": [r - l, b - t], "over": over, "look": "new", "cells": len(cut), "sway": list(range(len(cut))), "start": 0, **more})
def still(layer, src, name, at, over, **more):
    im = (src if isinstance(src, Image.Image) else Image.open(moved.held(src))).convert("RGBA"); im = clear(im) if more.get("add") else im; box = im.getbbox()
    if box: wide.append({"layer": layer, "pic": save(im.crop(box), name), "at": [at[0] + box[0], at[1] + box[1]], "size": [box[2] - box[0], box[3] - box[1]], "over": over, "look": "new", **more})
parts = [(d.name[8:], d, read(d / "位置.json")) for d in sorted(CANAL.glob("sand_qu_*"))]
for n, d, q in parts:
    x, y = CX + q["块"][0], CY + q["块"][1]
    if (d / "影.png").exists(): still("影", d / "影.png", f"新/渠/影_{n}", [x, y], ["main", 1])
def grown(folder, names):
    """暗渠整段后画的（sand-key，云/art/sand_town/暗渠整段/待审/，过了审的才写在下面）：坑、陶管、拱、棚、后门的灯洞盖在崖上、小东西底下；几格的照格循环"""
    d = SRC / "暗渠整段/待审" / folder; book = read(moved.held(d / "位置.json"))
    for n in names:
        q = book[n]; im = Image.open(moved.held(d / f"{n}.png")).convert("RGBA"); (w, h), c = q["大小"], q.get("格", 1); assert im.size == (w * c, h), (n, im.size, q); over = q.get("over", ["cliff", 1])
        if c > 1: moving("渠_" + n, [im.crop((i * w, 0, (i + 1) * w, h)) for i in range(c)], f"新/渠/{n}", q["镇"], over)
        else: still("渠_" + n, im, f"新/渠/{n}", q["镇"], over)
grown("坑和管", ("坑", "陶管")); grown("拱和棚", ("棚", "拱", "滴水")); grown("坡和墙", ("后门", "火苗", "陶坡", "护墙")); grown("三处", ("菜圃", "圆印", "陶槽", "流水", "溢水", "入渠")); grown("下层", ("歇脚", "漏", "窖拱", "窖光", "漏水", "落水"))      # 陶坡、护墙要盖在渠底土上头，所以这一串写在渠底土后面
loom, book = Image.open(SRC / "桥洞/织毯架/织毯架.png").convert("RGBA"), read(SRC / "桥洞/织毯架/织毯架.json")      # 木廊上的织毯架（sand-things）。一格 0.18 秒（钟是 0.1 秒一拍，五格走九拍）。坐着织的那个是路人，在 sand_ji.json 的 keepers 里
moving("织毯架", [loom.crop((i * 128, 0, i * 128 + 128, 98)) for i in range(8)], "新/集/织毯架", book["at"], ["main", 5], sway=[i * 5 // 9 % 8 for i in range(72)])
for t in ("灯火", "光柱", "波光", "水"):
    for n, d, q in parts:
        x, y, a = CX + q["块"][0], CY + q["块"][1], q["动画"].get(t)
        if t == "光柱" and (d / "光柱.png").exists():
            im = np.array(Image.open(d / "光柱.png").convert("RGBA")); rest_ = im.copy()
            if n == "x2": rest_[:290, 1040:1160] = 0; still(t, Image.fromarray(np.where(rest_ == im, 0, im).astype(np.uint8)), "新/渠/光柱_深井", [x, y], ["main", 7], add=True, needs="well_lid")      # 深井的盖子推开才照得下来
            if n == "x1": rest_[74:300, 880:924, :3] = (rest_[74:300, 880:924, :3] * np.interp(np.arange(74, 300), [170, 215], [.4, 1])[:, None, None]).astype(np.uint8)      # 短井下半截在土里，别亮成一根柱子
            still(t, Image.fromarray(rest_), f"新/渠/光柱_{n}", [x, y], ["main", 7], add=True)
        if a:
            assert (a["帧"], a["毫秒"], a["循环"]) == (8, 100, True) and Image.open(d / f"{t}_0.png").size == (a["宽"], a["高"]), (n, t, a)
            fs = [Image.open(moved.moved(d / f"{t}_{i}.png")).convert("RGBA") for i in range(8)]
            if (n, t) == ("x2", "水"):                   # 深井照在水上的那片碎光：单独拿出来，盖子推开了才有。底下垫的水把这片压平
                shine = [x + a["x"], y + a["y"]], []
                for i, f in enumerate(fs):
                    b = np.array(f); X = np.abs(np.arange(b.shape[1]) + x + a["x"] - 2940); water = b[..., 3] > 0; g = b[..., :3].astype(int).sum(2); m = (X[None, :] < 118) & water & ((g > 170) | (b[..., 0].astype(int) > b[..., 1].astype(int) + 4)); q = b.copy(); q[~m] = 0; shine[1].append(Image.fromarray(q))
                    for v in range(b.shape[0]):
                        if m[v].any(): calm = np.median(b[v, water[v] & ~m[v], :3], 0) if (water[v] & ~m[v]).sum() > 20 else np.median(b[water & ~m][:, :3], 0); b[v, m[v], :3] = calm
                    fs[i] = Image.fromarray(b)
            moving(t, fs, f"新/渠/{t}_{n}", [x + a["x"], y + a["y"]], ["main", 7], **({"add": True, "keep": True} if a["叠亮"] else {}))
moving("水", shine[1], "新/渠/水光_深井", shine[0], ["main", 7], needs="well_lid")
for w in wide:
    if w["layer"] == "波光" and w["at"][0] < 2940 < w["at"][0] + w["size"][0] and w["size"][0] < 200: w["needs"] = "well_lid"      # 深井底下那摊水光
# 闸外头接着凉沟（tools/lianggou_make.py）；sand-land 的 东头_接长 只有崖那半截还用着，在 lianggou_make.py 的「洞外的崖」里
for n, d, q in parts:
    if (d / "近岸.png").exists(): still("近岸", d / "近岸.png", f"新/渠/近岸_{n}", [CX + q["块"][0], CY + q["块"][1]], ["main", 11])
# 面铺锅里冒的热气：八格横排，和面铺同一个 at，盖在面铺的 前景 上面，进了屋跟着 前景 一起收掉
hot, shop = Image.open(HOUSE / "mian/热气_动.png").convert("RGBA"), read(HOUSE / "mian/说明.json")
assert hot.size == (shop["画布"][0] * 8, shop["画布"][1]), hot.size
moving("热气", [hot.crop((i * shop["画布"][0], 0, (i + 1) * shop["画布"][0], hot.height)) for i in range(8)], "新/镇/面铺_热气", shop["at"], ["main", 10], **home("mian"))
# 火、水窖的水、烟（sand-air）：图里只有会变的像素，盖上去就行。at、格数、挂哪层都在它的 json 里。钟是 stream.gd 的 _sway，飞碟来了也不停
def alive():
    AIR, smoke = SRC / "会动", []; cut_ = {q["pic"]: q for q in read(AIR / "火/糖铺面铺重出/件_改.json") if q["pic"].startswith("面铺")}
    for book, folder in (("火/火", "火"), ("面摊", ""), ("水窖_水", ""), ("冰砖", ""), ("洞口水", ""), ("烟/烟", "烟"), (SRC / "集市街上/摊子近看/火/火", SRC / "集市街上/摊子近看/火")):      # 最后一份：早饭灶和烤饼炉的火、热气（sand-far），整图里炉口是灭的
        for q in read(AIR / f"{book}.json"):
            q |= cut_.get(q["pic"], {}); src = AIR / folder / q["pic"]; n = q["cells"]; im = Image.open(moved.held(src)).convert("RGBA")
            assert im.size == (q["size"][0] * n, q["size"][1]) and im.width <= 4096, (src, im.size)
            on = {"look": "new", "sway": list(range(n)), "start": 0, **q, "pic": save(im, f"新/火/{src.stem}")}
            if q["layer"] == "洞口水": on["unless"] = "wet_wall"      # 岔渠底的闸板抬开以后，水就不往这儿流了
            (smoke if q["layer"] == "烟" and q["over"][0] == "cliff" else wide).append(on)
    grown("下层", ("窖碎光",))                       # 水窖那束光落在水上的碎亮，盖在 水窖_水 上
    last = max(i for i, w in enumerate(wide) if w["layer"].startswith("后摊_"))
    wide[last + 1:last + 1] = smoke                 # 炊烟在后排的摊子前头、鼓楼和绳桥后头
alive()
def hole():
    """坑壁梯顶的洞（sand-land）：洞沿扩大一圈，水从洞顶翻下来。洞口水 换掉 会动/ 那张，傍晚那张跟着它的格"""
    d = SRC / "坑壁洞_水帘"; water = next(w for w in wide if w["layer"] == "洞口水")
    for q in read(d / "件.json"):
        if q.get("只放一遍"): continue               # 停水那十格，stream.gd 还不会放一遍就收
        n = q.get("格", 1); im = Image.open(moved.held(d / f"{q['名']}.png")).convert("RGBA"); assert im.size == (q["size"][0] * n, q["size"][1]), q["名"]
        to = q["装进"][len("art/jing/"):-len(".png")] if q.get("晚") else "新/火/洞口水" if q["名"] == "洞口水" else "新/口子/" + q["名"]
        on = {"layer": q["名"], "pic": save(im, to), "at": q["at"], "size": q["size"], "over": q["over"], "look": "new", **({"cells": n, "sway": water["sway"], "start": water["start"], "unless": q["除非"]} if n > 1 else {}), **({"eve": True} if q.get("晚") else {})}
        if n > 1: on["over"] = ["cliff", 7 if q.get("晚") else 6]      # 石棱（能踩的）在洞沿前头，水在石棱前头：照 sand-lift 的 洞口水_进wide的四条.json
        if q["名"] == "洞口水": water.update(on)
        else: wide.append(on)
    next(w for w in wide if w["layer"] == "石棱_坑壁梯")["over"] = ["cliff", 5]
hole()
# 傍晚：光柱变橙了（sun.gd），它落在地上、水上的那块亮是画死在图里的，还是晌午的白。把那几块照光柱的颜色改好，单独一张盖上去，eve = 天黑几成就露几成（stream.gd）
def evening():
    from scipy.ndimage import uniform_filter
    air, tint = read(ROOT / "data/air_new.json"), read(ROOT / "data/sun.json")["时段"]["evening"]["柱光"]
    deep, lamps = np.array(air["时段"]["evening"]["地下色"]), [q for s in read(ROOT / "data/sun/taowa.json")["块"].values() for q in s.get("灯", []) if q[2] < 80]
    land = [(Image.open(p), b["at"], b["id"]) for b in read(ROOT / "data/maps/sand.json")["blocks"] if (p := ROOT / f"art/newlook/areas/{b['id']}/main.png").exists()]
    for s in [w for w in wide if w["layer"] == "光柱" and min(w["size"]) > 8]:
        x, y, w, h = s["at"][0] - 60, s["at"][1] - 20, s["size"][0] + 120, s["size"][1] + 60
        X, Y = np.meshgrid(np.arange(w) + x, np.arange(h) + y); sun = np.zeros((h, w)); sun[20:-40, 60:-60] = np.asarray(Image.open(ROOT / s["pic"].removeprefix('res://planets/')).convert("RGBA"))[..., :3].any(-1)
        for u, v, r, _ in lamps: sun[np.hypot(X - u, (Y - v) * 1.1) < 60] = 0
        sun = np.floor(np.clip(uniform_filter(sun, (45, 61)) * 6, 0, 1) * 4) / 4                    # 光柱边上往外几步慢慢没有
        if s["at"][1] > -700: sun *= Y > np.interp(X, *zip(*air["地下"])) + 21                       # 地面以上的归别的颜色管
        def fix(a, sun=sun):
            c = a[..., :3].astype(float); lit = np.clip((c @ [.3, .59, .11] - 105) / 45, 0, 1) * sun * (a[..., 3] > 0); dark = np.minimum(c, [88, 36, 32])
            out = a.copy(); new_ = dark + (c - dark) * np.array(tint) / deep; out[..., :3] = np.round(c + (np.minimum(new_, c) - c) * lit[..., None]); out[lit <= 0] = 0; return out
        for im, at, blk in land:
            r = (x - at[0], y - at[1], x - at[0] + w, y - at[1] + h)
            if r[2] <= 0 or r[3] <= 0 or r[0] >= im.width or r[1] >= im.height: continue
            out = Image.fromarray(fix(np.asarray(im.convert("RGBA").crop(r)))); b = out.getbbox()
            if b: wide.append({"layer": "光落地_晚", "pic": save(out.crop(b), f"新/晚/地_{Path(s['pic']).stem[3:]}_{blk[5:]}"), "at": [x + b[0], y + b[1]], "size": [b[2] - b[0], b[3] - b[1]], "over": ["main", 1], "look": "new", "eve": True, **({"needs": s["needs"]} if "needs" in s else {})})
    for q in [q for q in wide if q["layer"] == "水"]:                                               # 水上的亮点子全是天光，整片改；灯底下那几点不动
        n, (w, h) = q["cells"], q["size"]; X = np.arange(w) + q["at"][0]; sun = np.ones((h, w)) * (np.min([np.abs(X - u) for u, v, r, _ in lamps if abs(v - q["at"][1]) < 200] or [X * 0 + 999], 0) > 40)
        im = Image.open(ROOT / q["pic"].removeprefix('res://planets/')).convert("RGBA"); cells = [Image.fromarray(fix(np.asarray(im.crop((i * w, 0, (i + 1) * w, h))), sun)) for i in range(n)]
        if any(c.getbbox() for c in cells): moving("水_晚", cells, f"新/晚/{Path(q['pic']).stem}", q["at"], ["main", 7], eve=True, **({"needs": q["needs"]} if "needs" in q else {}))
# 吊着的东西会晃（作者：「吊着的东西要有物理」）：挂着的那几件抠出来拼成一张零件图，杆子、货堆留在原图里，怎么动是 scripts/sway.gd 现画的。哪几件、晃多少在 tools/swing.py
def hang():
    todo = {*swing.HANG, *swing.NEAR} - HOLD; out = []; late = {w["with"]: w for w in wide if "with" in w}; split = set()
    for w in wide:
        n = Path(w["pic"]).stem
        if w.get("with") in split: used.discard(ROOT / w["pic"].removeprefix('res://planets/')); continue      # 傍晚的暖橙跟着那件一起拆了，见下面
        if w.get("look") == "old" or n not in todo: out.append(w); continue
        im = Image.open(ROOT / w["pic"].removeprefix('res://planets/')).convert("RGBA"); im.paste((0, 0, 0, 0), swing.DROP[n]) if n in swing.DROP else None; name = str(Path(w["pic"].removeprefix('res://planets/')).relative_to("art/jing").with_suffix("")); still_, rows_ = swing.strips(n, im, n in swing.NEAR); todo.discard(n)
        if still_:                                        # 不动的先画，会晃的盖在上面
            b = still_.getbbox(); out.append(w | {"pic": save(still_.crop(b), name), "at": [w["at"][0] + b[0], w["at"][1] + b[1]], "size": [b[2] - b[0], b[3] - b[1]]})
        else: used.discard(OUT / (name + ".png"))
        for i, (sheet, at, size, bits) in enumerate(rows_):
            q = {**w, "pic": save(sheet, name + "_动" + (str(i) if len(rows_) > 1 else "")), "at": [w["at"][0] + at[0], w["at"][1] + at[1]], "size": list(size), "sheet": list(sheet.size), "hang": bits}
            if still_: q.pop("stand", None)
            if "solid" in w: q["solid"] = solid(np.concatenate([np.asarray(swing.pose(sheet, size, bits, flat=f)) for f in (-1, 0, 1)], 1), size[0])
            out.append(q)
            if w["pic"] in late:                          # 暖橙照同一刀切、照同一套数晃：stream.gd 的 _follow
                assert n in swing.NEAR and len(rows_) == 1, n; e = swing._near(n, np.array(Image.open(REDO / f"{n}_傍晚.png").convert("RGBA")), np.array(im)[..., 3] > 0)[0]; assert e.size == sheet.size, n
                split.add(w["pic"]); out.append({**late[w["pic"]], "pic": save(e, f"前/晚/{n}_动"), "with": q["pic"], **{k: q[k] for k in ("at", "size", "sheet", "hang")}})
    assert not todo, ("swing.py 里写了、图里没有", todo); wide[:] = out
hang()
assert {w["with"] for w in wide if "with" in w} <= {w["pic"] for w in wide}, "傍晚的暖橙找不到底下那一件"
evening()
for w in wide:                                      # 最前面的剪影底边是平的：镜头再往下就露出来了（下地洞、下坑），之前要淡完。新前景上面查过了
    if w["over"][0] == "最前" and "solid" not in w and "with" not in w: assert w["fade_y"][3] <= w["at"][1] + w["size"][1] - 270, w

import touch_grass                                  # 画死在街边的草，新样子里换成会倒的：原来在哪记下来，touch_grass.py 照着种
(ROOT / "data/maps/草_原来在哪.json").write_text(json.dumps({"_comment": "tools/jing_make.py 写，tools/touch_grass.py 读。镇坐标", "at": touch_grass.old_out(wide, save)}, ensure_ascii=False) + "\n")
for q in read(SRC / "前景/屋里新/位置.json")["件"]: put(SRC / "前景/屋里新" / q["图"], "屋里/" + Path(q["图"]).stem, False)      # 屋里的大前景，scripts/room_front.gd 画
(OUT / "屋里/位置.json").write_text(json.dumps(read(SRC / "前景/屋里新/位置.json"), ensure_ascii=False) + "\n")
left = {p.stem for p in L.glob("*.png")} - {Path(w["pic"]).stem for w in wide}
rows = lambda a: "[\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in a) + "\n ]"
# 赶集路和河床三个大形（sand-key 的 赶集路整段）：风蚀石柱、半截拱、搁浅的旧船。斜帆先画，压在桅杆后头
q_ = read(SRC / "赶集路整段/待审/位置.json")
for n in ("石柱", "断拱", "斜帆", "旧船"):
    q = {k: v for k, v in q_[n].items() if k != "裁"}; pic, _, size = put(SRC / "赶集路整段/待审" / q["pic"], "新/路/" + Path(q["pic"]).stem, False)
    assert size == [q["size"][0] * q.get("cells", 1), q["size"][1]], n; wide.append({"layer": q["over"][0]} | q | {"pic": pic})
# 只在傍晚有的七条（sand-far 的 傍晚走一遍 第 2 轮）：土坑那三张另画的傍晚，集市两道斜光。每条写着跟在哪张图后面
def after(key, q):
    i = next(i for i, w in enumerate(wide) if w["layer"] == key or Path(w["pic"]).stem == key) if key.startswith("影_") else max(i for i, w in enumerate(wide) if Path(w["pic"]).stem == key and w["pic"].endswith(f"/坡/{key}.png"))
    wide.insert(i + 1, q)
SRC_OF = {"坡_后二": "后二_晚", "坡_后一": "后一_晚", "坡_坑底": "坑底_晚"}
for book in ("土坑", "斜光"):
    for key, q in reversed(read(moved.held(SRC / f"傍晚走一遍/{book}.json"))):
        n = Path(q["pic"]).stem; pic, _, size = put(SRC / f"傍晚走一遍/{SRC_OF.get(n, n)}.png", "新/晚/" + n, False); assert size == q["size"], n; after(key, q | {"pic": pic})
i_ = [next(i for i, w in enumerate(wide) if k in w["pic"]) for k in ("坡_坑底", "洞口水")]; assert i_[0] < i_[1], "坑底要排在洞口水前面，不然盖住水"
# 照在涵洞、石料上的两道傍晚光（sand-air 的 光的三件小事）。照着 整面土 里那两块画的，那两块换了要重跑 云/tools/sand_town/街影/渠借光.py
for q, tail in zip(read(SRC / "光的三件小事/借光.json"), ("/渠底土_x3.png", "/坑.png")):
    n = Path(q["pic"]).stem; pic, _, size = put(SRC / f"光的三件小事/{n}.png", "新/晚/" + n, False); assert size == q["size"], n
    wide.insert(next(i for i, w in enumerate(wide) if w["pic"].endswith(tail) and w["layer"] in ("渠底土", "渠_坑")) + 1, q | {"pic": pic})
# 最不像壁纸的屏 两轮、前景空档三件（sand-key；铜盘和老窖的光柱在 taowa.json，sand-air 的 暗渠窄光）：照 位置.json 抄，插在「跟在」那张图后面。大螺的缺口是照现在的崖壁挖的，那面崖壁换了要重跑 云/tools/sand_town/最不像壁纸/新四件.py
for d, q_ in ((SRC / "最不像壁纸/第1轮", None), (SRC / "最不像壁纸/第2轮", None), (SRC / "前景/空档三件", "破盆")):
    follow = {}
    for q in read(d / "位置.json")["件"]:
        key, q = (q["跟在"], q["条"]) if q_ is None else (q_, q); n = Path(q["pic"]).stem
        pic, _, size = put(d / f"{n}.png", q["pic"][len("res://planets/art/jing/"):-len(".png")], False)
        assert pic == q["pic"] and size == (q.get("sheet") or [q["size"][0] * q.get("cells", 1), q["size"][1]]), n
        i = max(i for i, w in enumerate(wide) if Path(w["pic"]).stem == follow.get(key, key) and w.get("look") == "new" and not w.get("eve")); wide.insert(i + 1, q | {"pic": pic}); follow[key] = n; n_front += "speed" in q
# 铜盘映在水里的碎光（sand-air 的 暗渠窄光）：原图八格竖着摞，这儿横排。keep：不写会被当成光柱，太阳光那边一接手就不画了
q = read(SRC / "暗渠窄光/件.json")["波光"][0]; im = Image.open(moved.held(SRC / "暗渠窄光/铜盘碎光_动.png")).convert("RGBA"); (w_, h_), k_ = q["size"], q["cells"]; assert im.size == (w_, h_ * k_)
moving(q["layer"], [im.crop((0, i * h_, w_, (i + 1) * h_)) for i in range(k_)], "新/渠/铜盘碎光_动", q["at"], q["over"], add=True, keep=True); wide.insert(next(i for i, w in enumerate(wide) if w["pic"].endswith("/水_x2_0.png")) + 1, wide.pop())
# 远处几层傍晚各有自己的颜色，不写的照 data/sun.json 的「远、景」（sand-far 的 傍晚走一遍）。背景的归 sun.gd 的 back()，坡后头两张归 stream.gd 的 _wide_tone()
FAR_DUSK = {"远山": [.80, .56, .50], "远山_东": [.80, .56, .50], "远山_集": [.80, .56, .50], "路东": [.80, .56, .50], "远坡_集": [.88, .64, .60], "近坡_集": [.78, .54, .52]}
HILL_DUSK = {"新/坡/后二": [.80, .56, .52], "新/坡/后一": [.72, .48, .46]}
assert set(FAR_DUSK) <= {l["name"] for l in new["layers"]} and all(any(q["pic"].endswith(f"/{n}.png") for q in wide) for n in HILL_DUSK), "傍晚要变色的那几层改名了"
for l in new["layers"]: l |= {"dusk": FAR_DUSK[l["name"]]} if l["name"] in FAR_DUSK else {}
for q in wide:
    for n in HILL_DUSK: q |= {"dusk": HILL_DUSK[n]} if q["pic"] == f"res://planets/art/jing/{n}.png" else {}
# 没人用的图清掉。要排在所有 put、save 后头：早了会把后面才出的几张连 .import 一起删掉
for p in OUT.rglob("*.png"):
    if p not in used: p.unlink(); p.with_name(p.name + ".import").unlink(missing_ok=True)
(ROOT / "data/maps/sand_jing.json").write_text('{\n "_comment": "tools/jing_make.py 生成，不要手改。写法看 scripts/backdrop.gd（far、far_new）和 scripts/stream.gd 的 wides（wide）",\n "slots": ["后二", "后一"],\n "no_front": ' + json.dumps(sorted(o for o in gone if o.startswith("sand_"))) + ',\n "far": '
    + json.dumps(far, ensure_ascii=False) + ',\n "far_new": ' + json.dumps(new, ensure_ascii=False) + ',\n "wide": ' + rows(wide) + "\n}\n")
area_ = lambda w: w["sheet"][0] * w["sheet"][1] if "sheet" in w else w["size"][0] * w["size"][1] * w.get("cells", 1)
mb = sum(area_(w) * 4 for w in wide) / 1048576
def weigh(f):
    s = [Image.open(ROOT / p.removeprefix('res://planets/')).size for p in sorted({p for x in f["layers"] + f["things"] for p in (x["pic"], *x.get("more", {}).values())})]
    return f"{len(f['layers'])} 层、会动的 {len(f['things'])} 件，{sum(w * h * 4 for w, h in s) / 1048576:.1f} MB"
print(f"背景：旧的 {weigh(far)}；新的（--newlook）{weigh(new)}，用哪套读哪套；跨块的大图 {len(wide)} 张 {mb:.0f} MB，走近了才读，其中 {sum('later' in w for w in wide)} 张要加 --later")
print(f"新前景 {n_front} 件（{'、'.join(FRONT)}），先别接的：{'、'.join(HOLD) or '没有'}")
print("没用上的（切开过的整张）：" + "、".join(sorted(left)))
