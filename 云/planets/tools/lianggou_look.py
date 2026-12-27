#!/usr/bin/env python3
"""不开 Godot 看一屏凉沟，和 scripts/lianggou.gd、stream.gd、town.gd 一样算：
  python3 -B tools/lianggou_look.py 文件.png x y [--脚 x y] [--开] [--拍 N] [--筐 N] [--掀 0~1] [--崖 0~1] [--屋 名字] [--秒 N] [--镇]
x y = 镜头左上角，沟坐标（镇上的坐标减 5440、加 3445）。--脚 = 章鱼站在哪；--开 = 闸开了；--拍 = 开闸第几拍；--筐 = 吊篮离齐平多远（不写 = 停在底下，看不见）；--没吊篮 = 架子也不画；--没外头 = 口子外头不画；
--掀 = 眼睛习惯了外头的亮几成（不写 = 全习惯）；--崖 = 洞外头的崖还剩几成（1 全在、0 没了；不写 = 0。和 lianggou.gd 的 face 一样：1～0.55 淡崖，0.55～0 散黑）；--跟 = 镜头照游戏里跟着 --脚 走，前面的 x y 不算；--镇 = 后面垫上暗渠、集市和天（慢，要拼整张）。没画到的地方是洋红。
--晚 几成 = 傍晚（1 = 全变过去）。数读 data/maps/sand_lg_dusk.json，算法和 lianggou.gd 的 dusk() 一样，只算凉沟自己的，--镇 垫的那层还是白天；--偏 几格 = 大布的下沿被风吹得往右偏"""
import json, math, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import fresh, hang_rest

ROOT = Path(__file__).resolve().parent.parent
B = json.loads((ROOT / "data/maps/sand_lg.json").read_text()); G = B["gou"]; AT = G["at"]
U = json.loads((ROOT / "data/maps/sand_qu_new.json").read_text())
A = sys.argv[1:]
arg = lambda k, n=1, d=None: ([float(v) for v in A[A.index(k) + 1:A.index(k) + 1 + n]] if k in A else d)
CX, CY = int(A[1]), int(A[2])
MOUTH = json.loads((ROOT / "data/maps/lg_mouth.json").read_text())
foot, beat, sink_, out, face, T = arg("--脚", 2), int((arg("--拍") or [-1])[0]), arg("--筐"), (arg("--掀") or [1])[0], (arg("--崖") or [0])[0], (arg("--秒") or [1.0])[0]
SIDE = round((arg("--偏") or [0])[0])                                          # 大布的下沿被风吹得往右偏几格
room = A[A.index("--屋") + 1] if "--屋" in A else ""
OPEN = "--开" in A
low = OPEN or beat >= 10
sunk = G["water"]["fall"][beat] if 0 <= beat < 10 else 0
high = 0 if low else G["water"]["rise"] - sunk
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
band = lambda y: smooth(*MOUTH["band"][:2], y) * (1 - smooth(*MOUTH["band"][2:], y))
def follow(fx, fy):
    """和 lianggou.gd 的 cam() 一样"""
    m, x = MOUTH, fx - 200; mix = lambda a, b, k: a + (b - a) * k
    here = mix(max(x, m["open"]), x, smooth(*m["free"], fy)) if fx >= m["open"] else x
    dark = min(x, m["stop"]); dark = mix(min(dark, m["hold"]), max(dark, m["ahead"]), smooth(*m["pull"], fx))
    return round(mix(here, mix(dark, max(x, m["open"]), smooth(*m["slide"], fx)), band(fy))), round(fy - 203)
if "--跟" in A: CX, CY = follow(*foot)
DUSK = json.loads((ROOT / "data/maps/sand_lg_dusk.json").read_text())
PART = A[A.index("--时段") + 1] if "--时段" in A else ""                       # 早上、中午、傍晚一起变：沟里的颜色、太阳高低、--镇 垫的那层
_L = json.loads((ROOT / "data/day.json").read_text())["光"].get(PART, {})
night = _L["几成"] if PART else (arg("--晚") or [0])[0]; FALL = _L.get("日低集", night); DAWN = np.array(_L.get("凉沟", [1, 1, 1]))
def tones():
    d, ramp = DUSK["deep_at"], lambda r, v: min(1, max(0, (v - r[0]) / (r[1] - r[0])))
    t = {n: np.array([np.interp(CY, [q[0] for q in DUSK["table"]], [q[k + 1][c] for q in DUSK["table"]]) for c in range(3)]) for k, n in enumerate(DUSK["names"])} | {"亮": np.ones(3)} | {n: np.array(v) for n, v in DUSK["own"].items()}
    k = max(ramp(d["west"], CX) if CY > d["below"] else 0, ramp(d["spring_x"], CX) * ramp(d["spring_y"], CY))
    for n in ("近", "前"): t[n] = t[n] * (1 - k) + np.array(DUSK["deep"]) * k
    return {n: 1 + (v - 1) * night for n, v in t.items()}
TONE = tones() if night else {}
FRONT = {q["pic"] for q in G["front"] if q["speed"][0] > 1 or "粗绳" in q["pic"]}
MASKS = {q["pic"] for q in (G["out_mask"], G["water"]["mask"]["open"], G["water"]["mask"]["shut"])}
def dye(im, tone):
    a = np.array(im); k = np.where(a[..., :1] / 255 >= .66, TONE["近"], TONE["前"]) if tone == "前" else TONE[tone]      # 最前面那层朝太阳的亮边吃得到光，和 scripts/air.gdshader 一样
    a[..., :3] = np.round(a[..., :3] * k); return Image.fromarray(a)
LOCK = {}                                                          # 堵着的路放到第几拍，和 town_map.py 的一样
_c = {}
def load(p, k=0, cells=1):
    if p not in _c:
        n = Path(p).stem; _c[p] = Image.open(ROOT / p.replace("res://planets/", "")).convert("RGBA")
        if night and p not in MASKS and "lianggou_dusk" not in p:
            _c[p] = dye(_c[p], "前" if p in FRONT else DUSK["tones"].get(n, "近") if "newlook/lianggou/" in p else "近")
            if n in DUSK["swap"] and "newlook/lianggou/" in p: eve_ = load(DUSK["swap"][n]["pic"]); eve_ = Image.fromarray(np.concatenate([np.array(eve_)[20:], np.repeat(np.array(eve_)[-1:], 20, 0)])) if n == "外_天" else eve_; _c[p] = Image.blend(_c[p], eve_, night)      # 两张叠着淡过去
        if PART and night < 1 and p not in MASKS and "lianggou_dusk" not in p:      # 早上：air.gd 的 _tint，走出凉沟慢慢换回镇上的；太阳圆心不乘
            r = DUSK["reach"]; w = smooth(*r["west"], CX) * (1 - smooth(*r["down"], CY)) * (1 - smooth(*r["east"], CX)); a = np.array(_c[p]); f = np.array(_L.get("亮", [1, 1, 1])) * (1 - w) + DAWN * w
            keep = (a[..., 1:2] >= 251) & (a[..., 2:3] >= 238) if n == "外_天" else False; a[..., :3] = np.where(keep, a[..., :3], np.round(a[..., :3] * f)); _c[p] = Image.fromarray(a)
    im = _c[p]; h = im.height // cells
    return im.crop((0, k * h, im.width, k * h + h)) if cells > 1 else im
def put(im, t, x, y, a=1.0):
    x, y = round(x), round(y); l, u = max(0, -x), max(0, -y); r, b = min(t.width, 480 - x), min(t.height, 270 - y)
    if l >= r or u >= b: return
    t = t.crop((l, u, r, b))
    if a < 1: t.putalpha(t.getchannel("A").point(lambda v: round(v * a)))
    im.alpha_composite(t, (x + l, y + u))
def spot(at, speed=(1, 1), ref=1000): return at[0] - (CX if tuple(speed) == (1, 1) else math.floor((CX - ref) * speed[0] + .5)), at[1] - math.floor(CY * speed[1] + .5)
new = lambda: Image.new("RGBA", (480, 270))
line = lambda l, x: float(np.interp(x, [p[0] for p in l], [p[1] for p in l]))
def cell(ms, n, t):
    if not isinstance(ms, list): return int(t * 1000 / ms) % n
    t = t * 1000 % sum(ms)
    for k in range(n):
        t -= ms[k]
        if t < 0: return k
def person():
    """穿大衣的主角，站在平地上，朝东。画法就是样板那套（云/art/sand_town/主角/_design/hero_sim.py）"""
    d = str(ROOT / "../art/sand_town/主角/_design"); sys.dont_write_bytecode = True; d in sys.path or sys.path.insert(0, d)
    import hero_sim as S
    h = S.Hero(lambda x, y: y >= 1, 0, 0, 1); [h.step(1 / 60) for _ in range(60)]; im = Image.fromarray(np.array(h.paint(.1))).convert("RGBA"); return dye(im, "近") if night else im, S.CO[0], S.CO[1]
WALK = {b["id"]: (json.loads((ROOT / "art/areas" / b["id"] / "walk.json").read_text()), [b["at"][0] - AT[0], b["at"][1] - AT[1]]) for b in B["blocks"]}

def gust(a, c, x0, t, side=0):
    """风掀着大布，和 lianggou.gd 的 _gust_at、_draw_cloth 一样，side = 下沿往右偏几格：上沿不动，越往下错得越多"""
    u = int(t * 1000 / c["ms"]) % c["beats"] / c["beats"]; x = np.arange(a.shape[1]) + x0; free = np.clip(np.min([np.abs(x - p) for p in c["hold"]], 0) / 60, 0, 1); y0, y1 = c["row"]; h = y1 - y0; out = a.copy(); out[y0:y1 + 12] = 0
    v = 2.2 * free * np.sin(2 * np.pi * (x / 150 - u)) + .9 * free * np.sin(2 * np.pi * (x / 61 - 2 * u)); dy = (np.sign(v) * np.floor(np.abs(v) + .5)).astype(int)
    for d in np.unique(dy): w = dy == d; r = np.arange(h + d); out[y0:y0 + h + d, w] = np.where(a[y0 + ((r + .5) * h / (h + d)).astype(int)][:, w][..., 3:] > 0, a[y0 + ((r + .5) * h / (h + d)).astype(int)][:, w], out[y0:y0 + h + d, w])
    tail = a[y1:y1 + 12]                                    # 穗子整截跟着布的下沿走
    for d in np.unique(dy): w = dy == d; out[y1 + d:y1 + d + 12, w] = np.where(tail[:, w][..., 3:] > 0, tail[:, w], out[y1 + d:y1 + d + 12, w])
    if side:                                                                   # 整颗星球那一阵风：分六截，越往下越往右偏，和 lianggou.gd 的 _slid 一样
        n = np.arange(a.shape[1]); src = out.copy()
        for b in range(6): s = np.floor(side * free * b / 5 + .5).astype(int); r = slice(y0 + round(h * b / 6), y0 + round(h * (b + 1) / 6) if b < 5 else y1 + 16); out[r] = src[r][:, np.clip(n - s, 0, len(n) - 1)]
    return out

def shot():
    L = {}                                       # 第几层 → [画什么]，同一层按加进来的先后；层名 ×100
    Z = {"后二": 0, "后一": 100, "cliff": 200, "main": 300, "最前": 500}
    def add(z, f): L.setdefault(z, []).append(f)
    zz = lambda q: Z[q[0]] + q[1]
    item_on = lambda im, q: put(im, load(q["pic"]), *spot(q["at"]))
    def item(q, z, k=0, at=None, speed=None, ref=1000, dy=0, dx=0, a=1.0): add(z, lambda im: put(im, load(q["pic"], k, q["cells"]), *(lambda s: (s[0] + dx, s[1] + dy))(spot(at or q["at"], speed or q.get("speed", (1, 1)), ref)), a))
    if "--没远处" not in A and CY <= G["far_until"] and CX + 480 > G["far_clip"][0]:
        for q in G["far"]: item(q, 0, cell(q["ms"], q["cells"], T) if q["cells"] > 1 else 0)
    V = G["way"]; ref = V["ref"]; side = CX - ref[0]
    def left(q): l = V["leave"][q["with_"]]; return (1 - smooth(*l["x"], 0 if side < 0 and CY < l.get("low", -1) else abs(side))) * (1 - smooth(*l["y"], CY))
    slide = lambda q: (math.floor((CX - ref[0]) * q["speed"][0] + .5), math.floor((CY - ref[1]) * q["speed"][1] + .5))
    # 盖住小镇的沙梁，和 lianggou.gd 的 _covered、_way_left、_show_way 一样
    DUNE = V["dune"]; low_ = side < 0 and CY < V["leave"]["望远"]["low"]; far_ = 0 if low_ else abs(side); ramp_ = lambda a, b, x: min(1, max(0, (x - a) / (b - a)))
    covered_ = lambda r: max(ramp_(r[0], r[1], CY), ramp_(r[2], r[3], far_)); gone_ = covered_(DUNE["gone"]); flat_ = 1 - DUNE["flat"][1] * smooth(DUNE["flat"][0], 1, gone_); top_ = round(DUNE["top"][0] + (DUNE["top"][1] - DUNE["top"][0]) * (1 - (1 - gone_) ** DUNE["top"][2]))
    def shown_(q):
        if q is cloth and CY >= DUNE["posts"]["during"][1]: return 0
        if q is cloth or low_: l = V["leave"][q["with_"]]; return 1 - smooth(*l["x"], 0 if low_ and "low" in l else abs(side))
        return 0 if gone_ >= 1 else 1 - smooth(*DUNE["smoke"], gone_) if q["n"].startswith("烟") else 1
    cloth = V["layers"][-1]; ox, oy = slide(cloth); seam = np.interp(np.arange(480) + ox, *zip(*V["swap"])) - oy if left(cloth) > 0 and CY > 2520 else np.full(480, 999 if CY < 2900 else -1)
    if (seam > 0).any() and "--没外头" not in A:
        def outside(im):
            t = new(); b = int(T * 10) % 8
            for q in G["out"]:
                x, y = spot(q["at"], q["speed"]); s = np.array(load(q["pic"], cell(q["ms"], q["cells"], T) if q["cells"] > 1 else 0, q["cells"]))
                if q["n"] == "外_天": k = smooth(*V["sun"]["during"], CY); x, y = [v + round((d + s * 54 * FALL) * k) for v, d, s in zip((x, y), V["sun"]["day"], (0, 1))]      # 和 lianggou.gd 的 _sun_drift 一样
                if q["heat"]:
                    for r in range(s.shape[0]): s[r] = np.roll(s[r], round(q["heat"] * (.62 * math.sin(2 * math.pi * (b / 8 + (r + q["at"][1]) / 13)) + .55 * math.sin(2 * math.pi * (b / 8 + (r + q["at"][1]) / 31 + .3)))), 0)
                put(t, Image.fromarray(s), x, y)
            m = new(); put(m, load(G["out_mask"]["pic"]), G["out_mask"]["at"][0] - CX, G["out_mask"]["at"][1] - CY)
            t.putalpha(Image.fromarray(np.where(np.arange(270)[:, None] < seam[None], np.array(m)[..., 3], 0).astype(np.uint8))); im.alpha_composite(t)
        add(1, outside)
    if "--没外头" not in A and any(shown_(q) > 0 for q in V["layers"]):
        def posts_(a, x):
            """木杆往两边让：左边那半往左、右边那半往右"""
            P = DUNE["posts"]; k = smooth(*P["during"], CY); m = P["half"]; l, r = round(min(0, P["to"][0] - x - P["edge"][0]) * k), round(max(0, P["to"][1] - x - P["edge"][1]) * k); o = np.zeros_like(a)
            if l > -m: o[:, :m + l] = a[:, -l:m]
            if r < a.shape[1] - m: o[:, m + r:] = a[:, m:a.shape[1] - r]
            return Image.fromarray(o)
        def halfway(im):
            """坐吊篮一路身后的集市和大布，和 lianggou.gd 的 _show_way 一样"""
            t = new(); m = new(); put(m, load(G["out_mask"]["pic"]), G["out_mask"]["at"][0] - CX, G["out_mask"]["at"][1] - CY); d = ImageDraw.Draw(m); d.rectangle([1560 - CX, 3190 - CY, 3199 - CX, 3589 - CY], fill=(255,) * 4); d.rectangle([2831 - CX, 2900 - CY, 3199 - CX, 3189 - CY], fill=(255,) * 4)
            for q in V["layers"]:
                if q is cloth and 0 < gone_ < 1:
                    x0 = math.floor(side * DUNE["speed"] + .5) % 960; s = np.concatenate([np.array(load(DUNE["day"]["pic"]))] * 2, 1)[:, x0:x0 + 480]; h = round(60 * flat_); put(t, Image.fromarray(s[np.minimum(((np.arange(h) + .5) / flat_).astype(int), 59)]), 0, top_)
                if shown_(q) <= 0: continue
                dx, dy = slide(q); dy -= round(DUNE["sink"].get(q["with_"], 0) * covered_(DUNE["sink_at"]))
                if q["with_"] == "望近" and dx > DUNE["stop"][0]: dx = round(DUNE["stop"][0] + DUNE["stop"][1] * (1 - math.exp(-(dx - DUNE["stop"][0]) / DUNE["stop"][1])))
                s = load(q["pic"], int(T * 1000 / q.get("ms", 1000)) % q["cells"], q["cells"]); s = Image.fromarray(gust(np.array(s), V["cloth"], q["at"][0], T, SIDE)) if q is cloth else s
                if q is cloth: s = posts_(np.array(s), q["at"][0] - dx)
                else: s = s.crop((0, 0, s.width, max(0, min(s.height, top_ + round(DUNE["cut"] * flat_) - (q["at"][1] - dy)))))
                if s.height: put(t, s, q["at"][0] - dx, q["at"][1] - dy, shown_(q))
            t.putalpha(Image.fromarray(np.minimum(np.array(t)[..., 3], np.array(m)[..., 3]))); im.alpha_composite(t)
        add(1, halfway)
    W = G["water"]
    if W["cam_x"][0] <= CX <= W["cam_x"][1]:
        def pool(im):
            t = new(); s = "open" if low else "shut"; k = int(T * 1000 / W["ms"][0 if low else 1]) % 8; dy = sunk
            for q in W["both"] + W[s]: x, y = spot(q["at"], q["speed"]); put(t, load(q["pic"], k, 8), x, y + dy - (W["rise"] if not low and q in W["both"] else 0))
            if foot and 990 <= foot[0] <= 1490 and 2130 <= foot[1] <= 2262:
                c, ax, ay = person(); c = np.array(c).astype(float); y0 = round(line(W["line"], foot[0]) - high)
                for r in range(72):
                    row, n = ay - 1 - int(r / .8), y0 + r - W["top"] + high
                    if row < 0 or n >= 72: break
                    if n < 0: continue
                    v = .76 - .2 * n / 72; put(t, Image.fromarray((c[row:row + 1] * (v * .88, v, v * .84, 1)).astype(np.uint8)), foot[0] - ax + W["shift"][k][n] - CX, y0 + r - CY)
            for x, _, to, gap, first in W["drops"]:
                u = (T - first) % gap - .48; n = int(u * 1000 / W["ring"]["ms"])
                if T >= first and u >= 0 and n < 12: put(t, load(W["ring"]["pic"], n, 12), x - 26 - CX, to - 7 - high - CY)
            m = new(); put(m, load(W["mask"][s]["pic"]), W["mask"]["at"][0] - CX, W["mask"]["at"][1] + dy - CY)
            im.alpha_composite(Image.composite(t, new(), m.getchannel("A")))
        add(101, pool)
    for i, (w, at) in WALK.items():
        for l in w["layers"]: add(Z[l["name"]], lambda im, i=i, l=l, at=at: put(im, load(f"art/newlook/areas/{i}/{l['name']}.png"), at[0] + l["at"][0] - CX, at[1] + l["at"][1] - CY))
        for h in w["houses"]:
            if h["id"] != room: continue
            for part, z in (("室内", 302), ("前墙", 310)): add(z, lambda im, i=i, h=h, at=at, part=part: put(im, load(f"art/newlook/areas/{i}/houses/{h['id']}/{part}.png"), at[0] + h["at"][0] - CX, at[1] + h["at"][1] - CY))
        for p in w["props"]:
            if p.get("house") and p["house"] != room or room and p.get("fades") == room: continue      # 门外的东西跟着前墙淡
            add(303 if p.get("house") else 306, lambda im, i=i, p=p, at=at: put(im, fresh.buried(load(f"art/newlook/areas/{i}/props/{p['id']}.png"), p), at[0] + p["at"][0] - CX, at[1] + p["at"][1] - CY))
    s = U["sluice"]; q = s["pics"]["闸板"]; up = s["up"][min(max(beat, 0), 24)] if beat >= 0 else s["up"][-1] if OPEN else 0
    add(299, lambda im, q=q, up=up: put(im, load(q["pic"], 0, 1).crop((0, 0, *q["size"])), q["at"][0] - 4800 - CX, q["at"][1] + 1485 - up - CY))
    for q in DUSK["lamps"] if night else []:
        if "room" in q and q["room"].split("/")[1] != room: continue
        if q.get("fades", "/").split("/")[1] != room or not room: item(q, zz(q["z"]), cell(q["ms"], q["cells"], T) if q["cells"] > 1 else 0, a=night)
    for q in G["anim"]:
        if "room" in q and q["room"].split("/")[1] != room or "when" in q and (q["when"] == "open") != low: continue
        item(q, zz(q["z"]), cell(q["ms"], q["cells"], T), dy=sunk if "slide" in q else 0)
    for q in G["still"]: item(q, zz(q["z"]))
    item(G["wheel"], 306, beat % 8 if 0 <= beat < 10 else 2 if low else 0)
    l = G["lamp"]["beats"][int(T * 1000 / 110) % 16]; item(G["lamp"]["fire"], 306, l[0])
    if l[1]: item(G["lamp"]["wall"][l[1]], 202)
    def leaves(im):
        q = G["leaves"]
        for g, (first, group) in enumerate(q["groups"]):
            x0 = (first + 180 - T * q["speed"]) % (q["gap"] * 4) - 60
            for k, (n, dx, dy) in enumerate(group):
                x = x0 + dx + 3 * math.sin(.7 * T + 2 * k + g)
                if not q["range"][0] <= x <= q["range"][1]: continue
                p = q["pics"][n + (3 if x <= q["dark"] else 0)]; put(im, load(p["pic"], (cell(p["ms"], 4, T) + k) % 4, 4), x - p["mid"][0] - CX, line(W["line"], x) - high + dy - p["mid"][1] - CY)
    if not low and beat < 0: add(307, leaves)
    held = []                                                      # 堵着的两处（吊桥、沟底梯）：--通 = 打通了的样子
    def reel(im, book, list_):
        T = Image.open(ROOT / book["pic"].removeprefix('res://planets/')).convert("RGBA"); T = dye(T, "近") if night else T
        for i in range(0, len(list_), 3): x, y, w, h = book["cells"][list_[i]]; put(im, T.crop((x, y, x + w, y + h)), list_[i + 1] - AT[0] - CX, list_[i + 2] - AT[1] - CY)
    for one in json.loads((ROOT / "data/maps/sand_locks.json").read_text())["actions"]:
        if "hang" not in one: continue
        book = json.loads((ROOT / one["reel"].removeprefix('res://planets/')).read_text()); now = LOCK.get(one["flag"], (book["open"] if "--通" in A else book["shut"])[0])
        if now not in book["open"]: held.append(one["hang"])
        if now in book["open"] and "tie" in book: k = book["tie"]; add(301.56, lambda im, book=book, k=k: reel(im, book, [k["cell"], *k["at"]]))      # 拴在梯子上的那根绳
        for l, q in zip(book["layers"], book["frames"][now]): add({"gou": 301.55, "top": 308.9}.get(l, Z.get(l, 300) + .4), lambda im, book=book, q=q: reel(im, book, q))
    for one, at in hang_rest.vines("后")[0]: add(301.45, lambda im, one=one, at=at: put(im, dye(one, "近") if night else one, at[0] - CX, at[1] - CY))      # 桥底下那四束大藤
    add(301.5, lambda im: put(im, (lambda t: dye(t, "近") if night else t)(hang_rest.still("凉沟", CX, CY, 480, 270, held)), 0, 0))      # 吊桥、梯子、码头板
    for n in ("擦过去", "擦过去二"):                                # 身子擦过去会动的（sand-touch）：大图上已经抠掉了，从零件里贴回来。它们用镇坐标
        if n in hang_rest.FOLDERS: add(301.4, lambda im, n=n: put(im, (lambda t: dye(t, "近") if night else t)(hang_rest.still(n, CX + 5440, CY - 3445, 480, 270)), 0, 0))
    for t, x, y, dark in hang_rest.glows():
        if night or not dark: add(301.42, lambda im, t=t, x=x, y=y, dark=dark: put(im, t, x - 5440 - CX, y + 3445 - CY, night if dark else 1))
    if night:
        for t, x, y in hang_rest.lamps("凉沟"): add(301.6, lambda im, t=t, x=x, y=y: put(im, t, x - CX, y - CY, night))
    for q in G["curtain"]["pics"]: item(q, 310, 3 if foot and abs(foot[0] - 990) < 26 and foot[1] < 1960 else 0)
    tub = U["tub"]["far"]                                          # 木盆停在泉眼
    for part, z in (("back", 308), ("rim", 310)): add(z, lambda im, part=part: put(im, load(tub[part]["pic"], int(T * 5) % 8, 8), tub["home"] - 4800 - 28 - CX, line(W["line"], tub["home"] - 4800) - high - 22 - CY))
    if foot: add(309, lambda im: (lambda c: put(im, c[0], foot[0] - c[1] - CX, foot[1] - c[2] - CY))(person()))
    if "--没吊篮" not in A:
        import lift_sim as M
        w = M.world("运货"); w.lift.s = sink_[0] if sink_ else w.lift.long; w.lift.v = 0.
        def part(im, f): P = M.H.Paper(CX, CY); f(P); t = Image.fromarray(np.dstack([P.a, P.ok * 255]).astype(np.uint8)); im.alpha_composite(dye(t, "近") if night else t)
        add(301.2, lambda im: part(im, lambda P: (w.paint(P), [M.Q.put(P, k) for k in ("花筐", "绳盘")])))
        add(301.3, lambda im: item_on(im, next(q for q in G["still"] if q["n"] == "柱脚")))
        add(311, lambda im: part(im, lambda P: ([M.Q.put(P, k) for k in ("护木", "板下绑绳")], w.over(P))))
    def fluff(im):
        """飞絮，和 scripts/fluff.gd 一样"""
        h = lambda n: (lambda v: v - math.floor(v))(math.sin(n * 12.9898) * 43758.5453); X, Y, W, H = G["fluff"]["area"]; t = int(T * 10) / 10
        for i in range(48):
            far, a = .8 + .12 * h(i + 3), h(i + 20); g = 9 * math.sin(t * .31 - a * 2.6) + 5 * math.sin(t * .83 - a * 5)
            x = CX + math.floor((a * 560 + t * (3 + 5 * h(i)) + g - CX * far) % 560 - 40); y = CY + math.floor((h(i + 31) * 340 + t * (1.2 + 2.2 * h(i + 7)) + 4 * math.sin(t * .9 + i * 2) - CY * far) % 340 - 35)
            near = min(x - X, X + W - x, y - Y, Y + H - y); turn = math.sin(t * (.9 + 1.2 * h(i + 11)) + i)
            if near <= 0: continue
            d = Image.new("RGBA", (2 if turn > .55 and i % 3 == 0 else 1, 1), (246, 240, 202, 255) if turn > -.35 else (222, 219, 158, 255)); put(im, dye(d, "近") if night else d, x - CX, y - CY, min(near / G["fluff"]["edge"], 1))
    if not room: add(zz(G["fluff"]["z"]), fluff)
    def hung(name, z):                                              # 最靠前的大藤，和那两张前景一样走、一样变色
        v, speed = hang_rest.vines(name); k = smooth(952, 1000, CX)
        for one, at in v:
            if not room and k: add(z, lambda im, one=one, at=at: put(im, dye(one, "前") if night else one, at[0] - math.floor((CX - 1000) * speed[0] + .5), at[1] - CY, k))
    for q in G["front"]:
        if room or any(k in q and not q[k][0] <= v <= q[k][1] for k, v in (("cam_x", CX), ("cam_y", CY))): continue
        k = smooth(*q["edge"], CX) if "edge" in q else 1
        if k: item(q, zz(q["z"]) if "z" in q else 500, ref=q["ref"], a=k)
    hung("远", 500.5); hung("近", 501)
    shown = smooth(.55, 1, face)
    if face:
        q = load(G["facade"]["pic"]); black = np.array(q); black[..., :3] = black[..., :3] * [.055, .035, .026]; black = black[:MOUTH["floor"] - G["facade"]["at"][1]]; black = Image.fromarray(black)
        for z, t, k in ((307.8, black, smooth(0, .55, face)), (308, q, shown)): add(z, lambda im, t=t, k=k: put(im, t, G["facade"]["at"][0] - CX, G["facade"]["at"][1] - CY, k))
    def eyes(im, front):
        """scripts/cave_eyes.gdshader"""
        w = band(foot[1]) if foot else 1; inside, deep, k = (1 - shown) * w, (smooth(MOUTH["x"], MOUTH["deep"], foot[0]) if foot else 1) * w, smooth(0, 1, out); dazed, shut, day = (1 - k) * w, k * w, 1 - night
        ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); st = lambda v: np.floor(np.clip(v, 0, 1) * 14 + .5) / 14
        py, px = np.mgrid[0:270, 0:480] + .5; px, py = px + CX, py + CY; q = np.sin(np.floor(py / 3) * 12.9898) * 43758.5453; x = px + (q - np.floor(q)) * 4 - 2
        edge_at = lambda rows, i: np.interp(py, [r[0] for r in rows], [r[i] for r in rows]); o = wo = px < edge_at(MOUTH["west"], 3)
        d1 = np.where(o, st(np.full_like(px, .72 * deep)), st(.4 * inside * ss(20, 150, x) * (1 - ss(460, 640, x))))
        o = px >= edge_at(MOUTH["sill"], 1); g = st(np.full_like(px, .86 * dazed)) * (.4 + .6 * day); spill = ss(850, 985, x) * ss(1800, 1890, py) * (1 - ss(1904, 1914, py))
        d2 = np.where(o, g, st(.7 * shut * (1 - .6 * spill) * ss(700, 860, x))); l2 = np.where(o[..., None], g[..., None] * (1, .965, .82), (st(spill * dazed) * (.4 + .6 * day))[..., None] * (.3, .31, .16))
        m = px < 700; dark, light = np.where(m, d1, d2), np.where(m[..., None], 0, l2); keep = (py >= MOUTH["view"][1]) & (py < MOUTH["view"][1] + MOUTH["view"][3]) & (np.where(m, wo, px >= MOUTH["split"]) if front else np.where(m, ~wo, px < MOUTH["split"]))
        c = np.array(im).astype(float); c[..., :3] = np.where(keep[..., None], np.clip(light * 255 + c[..., :3] * (1 - dark[..., None]), 0, 255), c[..., :3]); im.paste(Image.fromarray(np.round(c).astype(np.uint8)))
    rim = lambda k, a=1: (lambda im: put(im, dye(load(G["rim"][k]["pic"]), "近") if night else load(G["rim"][k]["pic"]), G["rim"][k]["at"][0] - CX, G["rim"][k]["at"][1] - CY, a))
    if face < 1 and CX < 60: add(308, rim("outer", 1 - shown)); add(307.9, rim("inner"))
    if MOUTH["stop"] - 80 < CX < MOUTH["open"]: add(308, rim("east"))
    if CX < MOUTH["open"] and (not foot or band(foot[1])): add(308, lambda im: eyes(im, False)); add(501, lambda im: eyes(im, True))
    im = Image.new("RGBA", (480, 270), (255, 0, 255, 255))
    if "--镇" in A:
        p = Path(tempfile.mkdtemp()) / "a.png"
        def town(*more): subprocess.run([sys.executable, "-B", str(ROOT / "tools/town_map.py"), "屏", str(CX + AT[0]), str(CY + AT[1]), str(p), "--newlook", *(["--时段", PART] if PART else []), *more] + (["--拍", str(beat if beat >= 0 else 25)] if OPEN or beat >= 0 else []), check=True, stdout=subprocess.DEVNULL); return Image.open(p).convert("RGBA").copy()
        im.paste(town())
        if CY > 2884:                              # 鼓楼和街上的房子在半路那几层前面：和只有背景的那张不一样的地方就是它们，再盖一遍
            full = np.array(im); full[..., 3] = np.where((full != np.array(town("--只背景"))).any(-1), 255, 0); full = Image.fromarray(full); add(2, lambda im: im.alpha_composite(full))
    for z in sorted(L):
        for f in L[z]: f(im)
    return im.convert("RGB")

if __name__ == "__main__":
    im = shot(); im.save(A[0]); n = int((np.array(im) == (255, 0, 255)).all(-1).sum())
    print(A[0], f"露了 {n} 个像素" if n else "不露")
