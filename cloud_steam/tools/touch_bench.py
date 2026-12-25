"""街上能站上去的长凳：python3 -B tools/touch_bench.py，再 --import。
站上去凳面往下弯一两格，腿不动（scripts/touch_things.gd 的 Bench）。写 art/newlook/touch/凳/图.png、data/maps/touch_凳_<块>.json，
和 data/maps/sand_new.json 里那一块的 nodes、paths、open_ends（站的那条平台，两头走出去就下来）。凳子的图换了、挪了就重跑。"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
import fresh
R = Path(__file__).resolve().parent.parent
BENCH = [("sand_ji_s1", "水铺的长凳"), ("sand_ji_s3", "客栈的长凳"), ("sand_ji_x4", "茶馆外的长凳"), ("sand_qu_s2", "茶铺的长凳")]
SEAT = 4             # 凳面几行厚


def bent(a, k):
    """凳面弯 k 格：中间沉 k，两头少沉一格；露出来的上沿空着，腿顶那一两行让凳面盖住"""
    h, w = a.shape[:2]; out = a.copy(); out[:SEAT] = 0; u = np.abs(np.arange(w) - (w - 1) / 2) / (w / 2)
    for x in range(w):
        d = k if k == 1 and u[x] < .8 or k == 2 and u[x] < .55 else k - 1
        out[d:d + SEAT, x] = np.where(a[:SEAT, x, 3:] > 0, a[:SEAT, x], out[d:d + SEAT, x])
        for y in range(d): out[y, x] = 0
    return out


def main():
    (R / "art/newlook/touch/凳").mkdir(parents=True, exist_ok=True); f = R / "data/maps/sand_new.json"; text = f.read_text(); lines = text.split("\n"); rows, y = [], 1
    for h in (R / "data/maps").glob("touch_凳_*.json"): h.unlink()
    for b, n in BENCH:
        p = next(q for q in fresh.walk(b, True)["props"] if q["id"] == n); a = np.array(Image.open(R / f"art/newlook/areas/{b}/props/{n}.png").convert("RGBA")); h, w = a.shape[:2]; cells = []
        for k in range(3): rows.append((Image.fromarray(bent(a, k) if k else a), 1 + k * (w + 1), y)); cells.append([1 + k * (w + 1), y, w, h, w // 2, 0])
        y += h + 1; x0, top = p["at"]; L, Q = n + "左", n + "右"
        (R / f"data/maps/touch_凳_{b}.json").write_text(json.dumps({"_comment": "tools/touch_bench.py 生成，不要手改", "id": "凳_" + b, "block": b, "pic": "res://art/newlook/touch/凳/图.png", "props": "", "dust": False, "rect": [x0 - 60, top - 80, w + 120, 160], "soil": [[0, "#a97f66", "#8a5f49", "#6b4438"]],
            "pics": {n: {"cells": cells, "tight": w}}, "things": [{"kind": "长凳", "pic": n, "prop": n, "x": x0 + w / 2, "y": top, "w": w, "key": n}]}, ensure_ascii=False) + "\n")
        i = next(i for i, l in enumerate(lines) if l.startswith(f'  "{b}": {{')); e = next(j for j in range(i, len(lines)) if lines[j].startswith("  }"))
        own = json.loads("{" + "\n".join(lines[i:e]) + "}}")[b]; nodes = {L: [x0, top], Q: [x0 + w, top]}; path = {"a": L, "b": Q, "kind": "platform", "points": [[x0, top], [x0 + w, top]]}
        for key, new, had in (("nodes", nodes, own.get("nodes", {})), ("paths", path, [g for g in own.get("paths", []) if g["a"] != L]), ("open_ends", [L, Q], [g for g in own.get("open_ends", []) if g not in (L, Q)])):
            val = {**had, **new} if key == "nodes" else had + ([new] if key == "paths" else new)
            if own.get(key) == val: continue
            put(lines, i, key, had if key in own else None, val, own.get(key))
    sheet = Image.new("RGBA", (max(u + im.width for im, u, _ in rows) + 1, y)); [sheet.paste(im, (u, v)) for im, u, v in rows]; sheet.save(R / "art/newlook/touch/凳/图.png")
    new = "\n".join(lines); json.loads(new); f.write_text(new)
    for b, _ in BENCH: assert not fresh_faults(b), fresh_faults(b)
    import touch_street; touch_street.register(); print("长凳", len(BENCH))


def put(lines, i, key, had, val, was):
    """只动这一块里这一个键，别的行原样"""
    s = json.dumps(val, ensure_ascii=False)
    if was is None: lines.insert(i + 1, f'   "{key}": {s},'); return
    old = f'"{key}": ' + json.dumps(was, ensure_ascii=False); j = next(j for j in range(i, len(lines)) if old in lines[j]); lines[j] = lines[j].replace(old, f'"{key}": {s}', 1)


def fresh_faults(b):
    import importlib; importlib.reload(fresh); return fresh.faults(b)


if __name__ == "__main__": main()
