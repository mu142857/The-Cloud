"""读一块的 walk.json；new=True 时把 data/maps/sand_new.json 里新画面的改动叠上去，规则和 scripts/worldmap.gd 的 _fresh 一样（那边改了这边跟着改）。
给 newlook_art.py、ground_make.py、town_map.py、jing_make.py 用。路叠完以后 no = 原来第几条，新加的接着往后排，data/ground_new.json 照这个号查。"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
NEW = json.loads((ROOT / "data/maps/sand_new.json").read_text())
FRESH = NEW["blocks"]
EXTRA = json.loads((ROOT / NEW["add"].removeprefix('res://planets/')).read_text()) if "add" in NEW else {"blocks": []}      # 只有新画面有的一片：凉沟，tools/lianggou_make.py 出的
FOLDER = {("sand_qu_s2", "gang"): "茶铺_gang", ("sand_ji_x3", "yao"): "药铺_yao"}      # 源图文件夹重名的：暗渠的大缸茶铺和缸婆家都叫 gang，集市的药铺和龙窑都叫 yao
SINK = json.loads(f.read_text()) if "sink" in NEW and (f := ROOT / NEW["sink"].removeprefix('res://planets/')).exists() else {}      # 斜路上的东西往下沉几像素，tools/float_check.py --写 出的
MORE = {b["id"] for b in EXTRA["blocks"]}


def blocks(new=False):
    """大地图的块 [{id, at}]；new = 连只有新画面有的"""
    return json.loads((ROOT / "data/maps/sand.json").read_text())["blocks"] + (EXTRA["blocks"] if new else [])


def houses():
    """换了新图的房子：[(块, 房子)]"""
    return [(b, h) for b, f in FRESH.items() for h in f.get("houses", {})]


def walk(block, new=False):
    w = json.loads((ROOT / "art/areas" / block / "walk.json").read_text())
    f = FRESH.get(block)
    if not new: return w
    if f is None: return sunk(w, block)
    for i, p in enumerate(w["paths"]): p["no"] = i
    n = len(w["paths"])
    w["nodes"].update(f.get("nodes", {}))
    if "layers" in f: w["layers"] = f["layers"]
    for key in ("houses", "props"):
        for q in w[key]: q.update(f.get(key, {}).get(q["id"], {}))
    w["props"] = [q for q in w["props"] if q["id"] not in f.get("hide", [])]
    for g in f.get("more", []): w["props"].insert(next(i for i, q in enumerate(w["props"]) if q["id"] == g["after"]) + 1, dict(g))
    gone = set(f.get("drop", []))
    keep = lambda q: q["a"] not in gone and q["b"] not in gone
    w["paths"] = [p for p in w["paths"] if keep(p)]
    for g in f.get("paths", []):
        old = next((p for p in w["paths"] if [p["a"], p["b"]] == g.get("was", [g["a"], g["b"]])), None)
        if old: old.update({k: g[k] for k in ("a", "b", "points")})
        else: w["paths"].append(g | {"no": n}); n += 1
    steps = {(g["a"], g["b"], g["how"]) for g in f.get("moves", [])}          # 同一步（a、b、how 都一样）的用新的
    w["moves"] = [m for m in w.get("moves", []) if keep(m) and (m["a"], m["b"], m["how"]) not in steps] + f.get("moves", [])
    w["open_ends"] = [e for e in w.get("open_ends", []) if e not in gone] + f.get("open_ends", [])
    for g in gone: w["nodes"].pop(g, None)
    return sunk(w, block)


def sunk(w, block):
    """和 worldmap.gd 的 _sunk 一样"""
    for p in w["props"]:
        q = SINK.get(block, {}).get(p["id"])
        if q: p["at"] = [p["at"][0], p["at"][1] + q["down"]]; p["cut"] = q["cut"]
    return w


def buried(im, p):
    """埋进土里的那截裁掉，和 town.gd 的 _buried 一样"""
    if "cut" not in p: return im
    a = np.array(im.convert("RGBA")); a[np.arange(a.shape[0])[:, None] >= np.array(p["cut"])[None, :]] = 0
    return Image.fromarray(a)


def faults(block):
    """叠完以后对不对得上"""
    w, f, bad = walk(block, True), FRESH[block], []
    old = json.loads((ROOT / "art/areas" / block / "walk.json").read_text())
    bad += [f"{block} 没有 {n} 这个点，drop 写错了" for n in f.get("drop", []) if n not in old["nodes"]]
    bad += [f"{block} 的 props 里没有 {n}，hide 写错了" for n in f.get("hide", []) if n not in [q["id"] for q in old["props"]]]
    bad += [f"{block} 的 more：{g['id']} 本来就有" for g in f.get("more", []) if g["id"] in [q["id"] for q in old["props"]]]
    for key in ("houses", "props"): bad += [f"{block} 的 {key} 里没有 {i}" for i in f.get(key, {}) if i not in [q["id"] for q in old[key]]]
    for p in w["paths"]:
        for n, at in ((p["a"], p["points"][0]), (p["b"], p["points"][-1])):
            if n not in w["nodes"]: bad.append(f"{block} 的路 {p['a']}～{p['b']}：没有 {n}")
            elif max(abs(a - b) for a, b in zip(w["nodes"][n], at)) > 1.01: bad.append(f"{block} 的路 {p['a']}～{p['b']}：{n} 在 {w['nodes'][n]}，路头在 {at}")
    inside = {q["name"] + "里" for q in w["houses"]}
    bad += [f"{block} 的 moves {m['a']}～{m['b']}：没有 {n}" for m in w["moves"] for n in (m["a"], m["b"]) if n not in w["nodes"] and "/" not in n and n not in inside]
    bad += [f"{block} 的 open_ends 里没有 {n}" for n in w["open_ends"] if n not in w["nodes"]]
    used = {n for p in w["paths"] for n in (p["a"], p["b"])}
    had = {n for p in old["paths"] for n in (p["a"], p["b"])} | set(f.get("nodes", {}))
    bad += [f"{block} 的 {n} 没有路连着了" for n in w["nodes"] if n in had and n not in used]
    return bad
