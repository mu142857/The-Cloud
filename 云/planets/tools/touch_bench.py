"""街上能站上去的长凳：python3 -B tools/touch_bench.py，再 --import。
站上去凳面往下弯，两头腿上不动，她站在哪儿哪儿最深，松开往上弹过头一格（scripts/touch_things.gd 的 Bench）。写 art/newlook/touch/凳/图.png、data/maps/touch_凳_<块>.json，
和 data/maps/sand_new.json 里那一块的 nodes、paths、open_ends（站的那条平台，两头走出去就下来）。凳子的图换了、挪了就重跑。"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
import fresh
R = Path(__file__).resolve().parent.parent
BENCH = [("sand_ji_s1", "水铺的长凳"), ("sand_ji_s3", "客栈的长凳"), ("sand_ji_x4", "茶馆外的长凳"), ("sand_qu_s2", "茶铺的长凳")]
PEAK = [.18, .34, .5, .66, .82]      # 最深的地方在两条腿中间的几分之几：她站在哪头就用哪一个
DEEP = [1, 2, 3, -1]                 # 一处四格：沉 1、沉 2（站着）、沉 3（刚落上去）、往上弹过头 1


def legs(a):
    """左腿的右边、右腿的左边在第几列：中间那段凳面才弯"""
    k = a[..., 3] > 0; row = max((r for r in k[5:]), key=lambda r: int((np.diff(r.astype(int)) == 1).sum()) * 100 - r.sum()); x = np.flatnonzero(row); gap = np.argmax(np.diff(x)); return int(x[gap]), int(x[gap + 1])


def dip(w, l, r, p, k):
    """每一列沉几格：腿上 0，往里一格一格下去，p 那里最深"""
    u = np.clip((np.arange(w) - l) / (r - l), 0, 1); t = np.where(u <= p, u / p, (1 - u) / (1 - p)); return (np.sign(k) * np.floor(abs(k) * np.sin(t * np.pi / 2) + .5)).astype(int)


def bent(a, d):
    """上头多留一行，往上弹那格用。每一列从凳面到下头第一个空当这一段一起挪，腿和横档不动"""
    h, w = a.shape[:2]; out = np.zeros((h + 1, w, 4), np.uint8); out[1:] = a
    for x in np.flatnonzero(d):
        solid = a[:, x, 3] > 0; top = int(np.argmax(solid)); n = int(np.argmin(np.append(solid[top:], False))); n = min(n, 7); out[1 + top:1 + top + n, x] = 0; out[1 + top + d[x]:1 + top + d[x] + n, x] = a[top:top + n, x]
    return out


def main():
    (R / "art/newlook/touch/凳").mkdir(parents=True, exist_ok=True); f = R / "data/maps/sand_new.json"; text = f.read_text(); lines = text.split("\n"); rows, y = [], 1
    for h in (R / "data/maps").glob("touch_凳_*.json"): h.unlink()
    for b, n in BENCH:
        p = next(q for q in fresh.walk(b, True)["props"] if q["id"] == n); a = np.array(Image.open(R / f"art/newlook/areas/{b}/props/{n}.png").convert("RGBA")); h, w = a.shape[:2]; cells = []
        l, r = legs(a); dips = []
        for p_, q in enumerate(PEAK):
            for i, k in enumerate(DEEP): d = dip(w, l, r, q, k); u = 1 + (p_ * 4 + i) * (w + 1); rows.append((Image.fromarray(bent(a, d)), u, y)); cells.append([u, y, w, h + 1, w // 2, 1]); dips.append(d.tolist())
        y += h + 2; x0, top = p["at"]; L, Q = n + "左", n + "右"
        (R / f"data/maps/touch_凳_{b}.json").write_text(json.dumps({"_comment": "tools/touch_bench.py 生成，不要手改", "id": "凳_" + b, "block": b, "pic": "res://planets/art/newlook/touch/凳/图.png", "props": "", "dust": False, "rect": [x0 - 60, top - 80, w + 120, 160], "soil": [[0, "#a97f66", "#8a5f49", "#6b4438"]],
            "pics": {n: {"cells": cells, "tight": w, "legs": [l, r], "peak": PEAK, "dips": dips}}, "things": [{"kind": "长凳", "pic": n, "prop": n, "x": x0 + w / 2, "y": top, "w": w, "key": n}]}, ensure_ascii=False) + "\n")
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
