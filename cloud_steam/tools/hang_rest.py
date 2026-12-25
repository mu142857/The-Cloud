"""吊桥、梯子、码头板停着的样子。它们由 scripts/hang.gd 画，主层图里没有；要看整张地面的工具（lianggou_look、ground_make）从这儿拿。"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = {"凉沟": ROOT / "art/newlook/lianggou/踩上去会动"}


def still(name, x0, y0, w, h):
    """这一片里停着的样子，RGBA。坐标是那个文件夹自己的（凉沟就是沟坐标）"""
    import hang_sim as H
    f = FOLDERS[name]; H.ATLAS = np.array(Image.open(f / "图.png").convert("RGBA")); host = H.Host(); back, main = H.Ops(), H.Ops()
    for d in json.loads((f / "件.json").read_text())["things"]: H.MAKE[d["type"]](d, host).paint(back, main)
    P = H.Paper(x0, y0, w, h); back.play(P); main.play(P)
    return Image.fromarray(np.dstack([P.a, P.ok.astype(np.uint8) * 255]))


def lamps(name):
    """天黑了点着的灯：[(图, x, y)]"""
    f = FOLDERS[name]; im = Image.open(f / "图.png").convert("RGBA"); out = []
    for d in json.loads((f / "件.json").read_text())["things"]:
        for g in (d["things"].values() if isinstance(d.get("things"), dict) else ()):
            if "lit" in g: x, y, w, h = g["lit"]; out.append((im.crop((x, y, x + w, y + h)), *g["at"]))
    return out


def corner(name):
    """这一块的左上角在沟坐标的哪里；不是凉沟的、没有会动的，None"""
    lg = json.loads((ROOT / "data/maps/sand_lg.json").read_text()); at = {b["id"]: b["at"] for b in lg["blocks"]}
    return None if name not in at or name == "sand_lg_an" else [at[name][k] - lg["gou"]["at"][k] for k in (0, 1)]


def block(name, size):
    """一整块（比如 sand_lg_yao）里停着的样子，坐标是这一块自己的；这块里没有就是 None"""
    c = corner(name)
    return None if c is None else still("凉沟", *c, int(size[0]), int(size[1]))


def flats(name):
    """这一块里踩上去由 hang.gd 自己挪脚的板子：[x0, x1, y0, y1]，坐标是这一块自己的"""
    c = corner(name); out = []
    if c is None: return out
    for d in json.loads((FOLDERS["凉沟"] / "件.json").read_text())["things"]:
        if d["type"] == "bridge":
            ys = [p[1] for p in d["line"]]; q = [d["x0"] - 6, d["x1"] + 6, min(ys) - 14, max(ys) + 14]
        elif d["type"] == "deck": q = [d["x0"], d["x1"], d["y"] - 4, d["y"] + 4]
        else: continue
        out.append([q[0] - c[0], q[1] - c[0], q[2] - c[1], q[3] - c[1]])
    return out


def stamp(name):
    """会动的东西变了没有，给量地面的表认过期用"""
    return b"" if corner(name) is None else b"".join((FOLDERS["凉沟"] / f).read_bytes() for f in ("件.json", "图.png"))
