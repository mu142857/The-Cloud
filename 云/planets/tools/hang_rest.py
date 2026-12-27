"""吊桥、梯子、码头板停着的样子。它们由 scripts/hang.gd 画，主层图里没有；要看整张地面的工具（lianggou_look、ground_make）从这儿拿。"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = {"凉沟": ROOT / "art/newlook/lianggou/踩上去会动", **{n: ROOT / "art/newlook/踩上去会动" / n for n in ("集市", "暗渠", "陶瓦镇", "屋里")}}
for _n in ("擦过去", "擦过去二", "擦过去三"):
    if (ROOT / f"art/newlook/踩上去会动/{_n}/件.json").exists(): FOLDERS[_n] = ROOT / f"art/newlook/踩上去会动/{_n}"      # 身子擦过去会动的（sand-touch），装过了才有；corner 是 0，用镇坐标
_town = {b["id"]: b["at"] for b in json.loads((ROOT / "data/maps/sand.json").read_text())["blocks"]}


def still(name, x0, y0, w, h, off=(), layer="main", also=()):
    """这一片里停着的样子，RGBA。layer 见 scripts/area.gd 的 _build_hang。坐标是那个文件夹自己的（凉沟就是沟坐标）。also = 打通了才有的那几架（件.json 的 locked）"""
    import hang_sim as H
    f = FOLDERS[name]; was = H.ATLAS; H.ATLAS = np.array(Image.open(f / "图.png").convert("RGBA")); host = H.Host(); back, main = H.Ops(), H.Ops()
    book = json.loads((f / "件.json").read_text()); bits = []
    for d in book["things"] + [q for q in book.get("locked", []) if q["name"] in also]:
        if d["name"] in off or d.get("layer", "main").split("@")[0] != layer: continue          # 堵着的两件（吊桥、沟底梯）由 locks_make 画
        if d["type"] in H.MAKE: H.MAKE[d["type"]](d, host).paint(back, main)
        else: bits += d["bits"]                                   # 吊着的（dangle）：停着就是照原位贴
    P = H.Paper(x0, y0, w, h); back.play(P); main.play(P); im = Image.fromarray(np.dstack([P.a, P.ok.astype(np.uint8) * 255])); sheet = Image.fromarray(H.ATLAS); H.ATLAS = was
    for g in bits:
        (u, v, cw, ch), x, y = g["cell"], g["at"][0] - x0, g["at"][1] - y0; one = sheet.crop((u, v, u + cw, v + ch)); im.paste(one, (x, y), one)
    return im


def vines(layer):
    """凉沟最靠前的大藤停着的样子（scripts/vines.gd 画的）：[(图, 这一层图的左上角 + 它在图里的位置)], 横速。layer = 后 / 远 / 近。还没装进来就是空的，那会儿它们还在原来那几层图里"""
    f = FOLDERS["凉沟"]
    if not (f / "前藤.json").exists(): return [], [1, 1]
    b, im = json.loads((f / "前藤.json").read_text()), Image.open(f / "前藤.png").convert("RGBA"); q = b["layers"][layer]
    return [(im.crop((d["cell"][0], d["cell"][1], d["cell"][0] + d["cell"][2], d["cell"][1] + d["cell"][3])), [q["at"][k] + d["at"][k] for k in (0, 1)]) for d in b["vines"] if d["layer"] == layer], q["speed"]


def lamps(name):
    """天黑了点着的灯：[(图, x, y)]"""
    f = FOLDERS[name]; im = Image.open(f / "图.png").convert("RGBA"); out = []
    for d in json.loads((f / "件.json").read_text())["things"]:
        for g in (d["things"].values() if isinstance(d.get("things"), dict) else ()):
            if "lit" in g: x, y, w, h = g["lit"]; out.append((im.crop((x, y, x + w, y + h)), *g["at"]))
    return out


def glows():
    """擦过去二里挂着的灯停着的样子（hang.gd 的 _glow、_fire）：[(图, 世界 x, 世界 y, 天黑才有)]，墙上的光、照亮的灯、火苗、照亮的藤，从后往前"""
    f = FOLDERS.get("擦过去二")
    if f is None: return []
    im = Image.open(f / "图.png").convert("RGBA"); crop = lambda c: im.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])); out = []
    for d in json.loads((f / "件.json").read_text())["things"]:
        for g in d.get("bits", ()):
            if "lamp" in g:
                q = g["lamp"]["glow"]; out.append((crop(q["cells"][q["zero"]][q["level"][0]]), *q["at"], True))
                if "fire" in g["lamp"]: out.append((crop(q["body"][q["level"][0]]), *g["at"], True)); out.append((crop(g["lamp"]["fire"]["cells"][0]), *g["lamp"]["fire"]["at"], False))
            if isinstance(g.get("eve", [0])[0], list): out.append((crop(g["eve"][0]), *g["at"], True))
    return out


def region(name):
    """这一块归哪一区；没有会动的（还没拷进来的也算），None"""
    if name.startswith("sand_lg_"): return "凉沟" if name != "sand_lg_an" else None
    n = "集市" if name.startswith("sand_ji_") else "暗渠" if name.startswith("sand_qu_") else "陶瓦镇"
    return n if name in _town and (FOLDERS[n] / "件.json").exists() else None


def corner(name):
    """这一块的左上角在那一区件.json 的坐标里的哪里；没有会动的，None"""
    n = region(name)
    if n != "凉沟": return None if n is None else [_town[name][k] + json.loads((FOLDERS[n] / "件.json").read_text())["corner"][k] for k in (0, 1)]
    lg = json.loads((ROOT / "data/maps/sand_lg.json").read_text()); at = {b["id"]: b["at"] for b in lg["blocks"]}
    return None if name not in at or name == "sand_lg_an" else [at[name][k] - lg["gou"]["at"][k] for k in (0, 1)]


def block(name, size):
    """一整块（比如 sand_lg_yao）里停着的样子，坐标是这一块自己的；这块里没有就是 None"""
    c = corner(name)
    return None if c is None else still(region(name), *c, int(size[0]), int(size[1]))


def flats(name):
    """这一块里踩上去由 hang.gd 自己挪脚的板子：[x0, x1, y0, y1]，坐标是这一块自己的"""
    c = corner(name); out = []
    if c is None: return out
    for d in json.loads((FOLDERS[region(name)] / "件.json").read_text())["things"]:
        if d["type"] == "bridge":
            ys = [p[1] for p in d["line"]]; q = [d["x0"] - 6, d["x1"] + 6, min(ys) - 14, max(ys) + 14]
        elif d["type"] == "deck" and "line" in d: ys = [p[1] for p in d["line"]]; q = [d["x0"], d["x1"], min(ys) - 4, max(ys) + 4]
        elif d["type"] in ("deck", "shed", "bough"): q = [d["x0"], d["x1"], d["y"] - 4, d["y"] + 4]
        else: continue
        out.append([q[0] - c[0], q[1] - c[0], q[2] - c[1], q[3] - c[1]])
    return out


def stamp(name):
    """会动的东西变了没有，给量地面的表认过期用"""
    return b"" if corner(name) is None else b"".join((FOLDERS[region(name)] / f).read_bytes() for f in ("件.json", "图.png"))
