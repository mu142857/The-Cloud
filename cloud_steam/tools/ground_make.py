#!/usr/bin/env python3
"""tools/ground_make.py：从正式图里量出「画出来的地面」到底在哪，写成 data/ground.json，给章鱼的触手贴地、影子、反光用（scripts/ground.gd 读）。

路（walk.json 的 paths）是一条直线，图上是台阶、瓦、石头，差几个像素。这里每一列都在图上找离路最近的那条边：
上面是透明、下面是实的。窄的草、小石子不算（宽不到 5 像素的尖抹掉）。找不到边的地方就当和路一样高。
顺带记地面往下 6 像素的平均颜色（每 8 列一个），章鱼肚子底下映的土色、树荫和屋里暗多少，都从它来。

换了地形的图、改了路就重跑一次（十几秒）：python3 tools/ground_make.py。--check 只看有没有过期，--preview 块名 路号 存一张放大图。"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art/areas"
OUT = ROOT / "data/ground.json"
NEAR = 9                 # 画出来的边离路最多差几像素
STEP = 8                 # 几列记一个颜色


def pics(block, walk):
    """这一块里能踩的图：[(文件, 左上角, 是哪栋房子的屋里)]，从后往前"""
    out = [(ART / block / f"{l['name']}.png", (0, 0), None) for l in walk["layers"] if l["name"] in ("cliff", "upper", "lower", "main")]
    for h in walk.get("houses", []):
        for part in ("屋身", "室内", "前墙"):
            out.append((ART / block / "houses" / h["id"] / f"{part}.png", tuple(int(v) for v in h["at"]), h["id"] if part == "室内" else None))
    return [p for p in out if p[0].exists()]


def line(points, n):
    """每一列路在哪；没有路的列是 nan"""
    y = np.full(n, np.nan)
    pts = sorted(points)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    c = np.arange(max(0, int(np.ceil(xs[0]))), min(n - 1, int(np.floor(xs[-1]))) + 1)
    y[c] = np.interp(c, xs, ys)
    return y


def edge(alpha, at, y):
    """一张图上，每一列离路最近的那条边差几像素；没有是 nan"""
    h, w = alpha.shape
    out = np.full(len(y), np.nan)
    for x in np.nonzero(~np.isnan(y))[0]:
        cx = x - at[0]
        if not 0 <= cx < w:
            continue
        base = int(round(y[x])) - at[1]
        for d in sorted(range(-NEAR, NEAR + 1), key=abs):
            r = base + d
            if 2 <= r < h - 2 and alpha[r, cx] and alpha[r + 1, cx] and not alpha[r - 1, cx] and not alpha[r - 2, cx]:
                out[x] = r + at[1] - y[x]
                break
    return out


def flat(top):
    """宽不到 5 列的尖（草、小石子）抹掉：先取最低，再取最高"""
    n = len(top)
    pad = np.pad(top, 2, mode="edge")
    low = np.max([pad[k:n + k] for k in range(5)], 0)
    pad = np.pad(low, 2, mode="edge")
    return np.min([pad[k:n + k] for k in range(5)], 0)


def measure(block, walk):
    imgs = [(np.array(Image.open(f).convert("RGBA")), at, room) for f, at, room in pics(block, walk)]
    wide, tall = int(walk["size"][0]), int(walk["size"][1])
    out = {}
    for i, p in enumerate(walk["paths"]):
        if p["kind"] in ("ladder", "lift") or p["points"][0][0] == p["points"][-1][0]:
            continue
        y = line(p["points"], wide)
        on = np.nonzero(~np.isnan(y))[0]
        if len(on) < 2:
            continue
        found = []
        for a, at, room in imgs:
            e = edge(a[..., 3] > 127, at, y)[on]
            ok = ~np.isnan(e)
            if ok.mean() > .12:
                found.append((np.abs(e[ok]).mean() - 6 * ok.mean() - (2 if p.get("house") and p["house"] == room else 0), e))
        off = np.full(len(on), np.nan)
        for _, e in sorted(found, key=lambda q: q[0]):       # 最贴的那张图先说了算，它没有的列再问下一张
            off = np.where(np.isnan(off), e, off)
        off = np.nan_to_num(off)
        top = flat(np.round(y[on] + off)) if p["kind"] != "stairs" else np.round(y[on] + off)
        # 地面的颜色：每 8 列、往下 6 像素，从最前面那张往后找
        tint = []
        for k in range(0, len(on), STEP):
            px = []
            for x, t in zip(on[k:k + STEP], top[k:k + STEP]):
                for d in range(1, 7):
                    for a, at, room in reversed(imgs):
                        r, c = int(t) + d - at[1], x - at[0]
                        if room is None and 0 <= r < a.shape[0] and 0 <= c < a.shape[1] and a[r, c, 3] > 127:
                            px.append(a[r, c, :3])
                            break
            tint.append("%02x%02x%02x" % tuple(int(v) for v in np.mean(px, 0)) if px else "")
        out[f"{block}#{i}"] = {"x": int(on[0]), "d": [int(v) for v in np.round(top - np.round(y[on]))], "c": tint}
    return out


def stamp(block):
    """图和路的指纹，看有没有过期"""
    walk = json.loads((ART / block / "walk.json").read_text())
    m = hashlib.md5(json.dumps([walk["paths"], walk["layers"], walk.get("houses", [])], sort_keys=True).encode())
    for f, _, _ in pics(block, walk):
        m.update(f.read_bytes())
    return m.hexdigest()


def main():
    blocks = [b["id"] for b in json.loads((ROOT / "data/maps/sand.json").read_text())["blocks"]]
    old = json.loads(OUT.read_text()) if OUT.exists() else {"stamps": {}, "paths": {}}
    if "--check" in sys.argv:
        bad = [b for b in blocks if old["stamps"].get(b) != stamp(b)]
        print("地面高低表过期了，跑 python3 tools/ground_make.py：" + "、".join(bad) if bad else "地面高低表是新的")
        sys.exit(1 if bad else 0)
    paths, stamps = {}, {}
    for b in blocks:
        stamps[b] = stamp(b)
        if old["stamps"].get(b) == stamps[b] and "--all" not in sys.argv:
            paths.update({k: v for k, v in old["paths"].items() if k.split("#")[0] == b})
            continue
        got = measure(b, json.loads((ART / b / "walk.json").read_text()))
        paths.update(got)
        for k, v in got.items():
            d = np.array(v["d"])
            print(f"{k}: {len(d)} 列，和路差 {d.min()}～{d.max()}，平均 {abs(d).mean():.1f}")
    OUT.write_text('{\n "_comment": "tools/ground_make.py 量出来的，别手改。块名#第几条路：x 从哪一列开始，d 每一列画出来的地面比路低几像素，c 每 8 列地面的颜色",\n "stamps": '
                   + json.dumps(stamps) + ',\n "paths": {\n' + ",\n".join(f'  {json.dumps(k)}: {json.dumps(v, separators=(",", ":"))}' for k, v in paths.items()) + "\n }\n}\n")
    print(len(paths), "条路，", OUT.stat().st_size // 1024, "KB")


main()
