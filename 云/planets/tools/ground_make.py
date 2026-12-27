#!/usr/bin/env python3
"""tools/ground_make.py：从正式图里量出「画出来的地面」到底在哪，写成 data/ground.json（新样子的写成 data/ground_new.json），给章鱼的触手贴地、影子、反光用（scripts/ground.gd 读）。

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

import fresh
import hang_rest
import touch_tread

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art/areas"
OUT = ROOT / "data/ground.json"
NEW = False              # 现在量的是不是新样子（main.newlook）的图：art/newlook/areas/ 里有的用那边的，写成 data/ground_new.json
NEAR = 9                 # 画出来的边离路最多差几像素
STEP = 8                 # 几列记一个颜色


def pics(block, walk):
    """这一块里能踩的图：[(文件, 左上角, 是哪栋房子的屋里)]，从后往前"""
    out = [(ART / block / f"{l['name']}.png", tuple(int(v) for v in l.get("at", (0, 0))), None) for l in walk["layers"] if l["name"] in ("cliff", "upper", "lower", "main")]      # 裁过边的层写了 at
    for h in walk.get("houses", []):
        for part in ("屋身", "室内", "前墙"):
            out.append((ART / block / "houses" / h["id"] / f"{part}.png", tuple(int(v) for v in h["at"]), h["id"] if part == "室内" else None))
    if NEW: out = [(q if (q := ROOT / "art/newlook/areas" / f.relative_to(ART)).exists() else f, at, room) for f, at, room in out]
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
                if NEW and d > 0 and alpha[max(base, 0):r, cx].any(): break          # 中间隔着一层实的：那是板子底下的东西，不是脚下的地
                out[x] = r + at[1] - y[x]
                break
    return out


def treads(imgs, y):
    """画在崖面上的台阶：背后也是实的，没有透明边可量。踏面上沿那一行会突然变亮，逐列找；一级踏面至少 4 列一样高，不到的算没找到"""
    w = len(y)
    out = np.full(w, np.nan)
    h = max(int(a.shape[0]) + max(at[1], 0) for a, at, _ in imgs)
    flatten = np.zeros((h, w, 4), float)
    for a, at, room in imgs:
        if room is None and at[0] == 0 and a.shape[1] >= w:
            m = a[..., 3] > 127
            flatten[at[1]:at[1] + a.shape[0], :a.shape[1]][m[:, :w]] = a[:, :w][m[:, :w]]
    lum = flatten[..., :3] @ [.3, .59, .11]
    rows = np.full(w, -1)
    steep = np.abs(np.gradient(np.nan_to_num(y))) > .3          # 台阶那条路的两头常常带一截平地，那里照平地量
    for x in np.nonzero(~np.isnan(y) & steep)[0]:
        r = np.arange(max(2, int(y[x]) - 3), min(h - 2, int(y[x]) + 13))
        jump = lum[r] [:, x] - lum[r - 1][:, x]
        if len(r) and jump.max() > 18:
            rows[x] = r[int(jump.argmax())]
    x = 0
    while x < w:
        e = x
        while e < w and rows[e] == rows[x]:
            e += 1
        if rows[x] >= 0 and e - x >= 4:
            out[x:e] = rows[x] - y[x:e]
        x = max(e, x + 1)
    good = np.nonzero(~np.isnan(out))[0]
    if len(good) < .5 * (~np.isnan(y) & steep).sum():
        return None
    for x in np.nonzero(~np.isnan(y) & np.isnan(out))[0]:       # 两级之间没找着的那一两列，跟着近的那级
        k = good[np.abs(good - x).argmin()]
        if abs(k - x) <= 6:
            out[x] = rows[k] - y[x]
    return out


def flat(top):
    """宽不到 5 列的尖（草、小石子）抹掉：先取最低，再取最高"""
    n = len(top)
    pad = np.pad(top, 2, mode="edge")
    low = np.max([pad[k:n + k] for k in range(5)], 0)
    pad = np.pad(low, 2, mode="edge")
    return np.min([pad[k:n + k] for k in range(5)], 0)


def shelf(imgs, bodies, y, on, off):
    """板子上摆着东西的那几列找不到板子的边，会找到板子底下的屋顶去。两边都贴着路、房子自己那张图在路这一行是实的，就还是板子"""
    k = 0
    while k < len(on):
        e = k
        while e < len(on) and off[e] >= 5: e += 1
        if e == k: k += 1; continue
        side = [off[max(k - 4, 0):k], off[e:e + 4]]
        solid = lambda x: any(0 <= x - at[0] < a.shape[1] and 0 <= int(round(y[x])) + 1 - at[1] < a.shape[0] and a[int(round(y[x])) + 1 - at[1], x - at[0], 3] > 127 for a, at in bodies)
        if all((abs(s) <= 2).any() for s in side) and np.mean([solid(x) for x in on[k:e]]) > .8: off[k:e] = 0
        k = e
    return off


def things(off):
    """平台上摆的罐子、铺盖不是地：高出三格以上、不到 25 列宽、两边都贴着路（或者到头了）的，抹平"""
    k = 0
    while k < len(off):
        e = k
        while e < len(off) and off[e] <= -2.5: e += 1
        if e == k: k += 1; continue
        side = [off[max(k - 4, 0):k], off[e:e + 4]]
        if e - k < 25 and all(len(s) == 0 or (np.isnan(s) | (abs(s) <= 2)).any() for s in side): off[k:e] = 0
        k = e
    return off


def brink(imgs, pic, y, on, off):
    """路的两头外面：图上还能踩几像素才到边（木板、屋脊的头）；一直是实的、或者出了这张图，写 -1"""
    a, at = pic
    out = []
    for k, way in ((0, -1), (-1, 1)):
        x0, top = int(on[k]), int(round(y[on[k]] + np.nan_to_num(off)[k])) - at[1]
        n = -1
        for d in range(1, 25):
            c = x0 + way * d - at[0]
            if not 0 <= c < a.shape[1] - 0:
                n = -1 if at[0] == 0 and a.shape[1] >= len(y) else d - 1          # 整块的层到了块边：隔壁接着；房子的图到边 = 房子到头
                break
            if not (a[max(0, top - 3):top + 9, c, 3] > 127).any():
                n = d - 1
                break
        out.append(n)
    return out


def measure(block, walk):
    bodies = []
    imgs, moves = [], hang_rest.block(block, walk["size"]) if NEW else None
    for f, at, room in pics(block, walk):
        im = Image.open(f).convert("RGBA")
        if moves is not None and f.stem == "main": im.alpha_composite(moves.crop((*at, at[0] + im.width, at[1] + im.height)))      # 吊桥、梯子、码头板不在图里，由 scripts/hang.gd 画，拼回去量
        if NEW and f.stem == "lower" and block in touch_tread.AT: im = touch_tread.rest(block, im)      # 大车、破车架、草料包抠出来了，贴回去量
        imgs.append((np.array(im), at, room))
        if f.stem == "屋身": bodies.append((imgs[-1][0], at))
    flats = hang_rest.flats(block) if NEW else []
    wide, tall = int(walk["size"][0]), int(walk["size"][1])
    out = {}
    for i, p in ((p.get("no", i), p) for i, p in enumerate(walk["paths"])):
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
                found.append((np.abs(e[ok]).mean() - 6 * ok.mean() - (2 if p.get("house") and p["house"] == room else 0), (a, at), e))
        off, hide = np.full(len(on), np.nan), None
        for _, _, e in sorted(found, key=lambda q: q[0]):       # 最贴的那张图先说了算，它没有的列再问下一张
            off = np.where(np.isnan(off), e, off)
        if NEW: off = shelf(imgs, bodies, y, on, off)
        if NEW and p["kind"] == "platform": off = things(off)
        ends = [-1, -1] if not found else brink(imgs, min(found, key=lambda q: q[0])[1], y, on, off)
        if p["kind"] == "stairs" and np.nan_to_num(off).any() == 0:
            t = treads(imgs, y)
            if t is not None:
                off = np.where(np.isnan(t[on]) & (np.abs(np.gradient(y[on])) <= .3), off, t[on])
                gone = on[np.isnan(off) & (np.abs(np.gradient(y[on])) > .3)]
                if len(gone) > 8:                          # 台阶从棚子后面穿过去：人走在棚顶前面，影子不能落在瓦上
                    hide = [int(gone[0]), int(gone[-1])]
        off = np.nan_to_num(off)
        for x0, x1, y0, y1 in flats: off[(on >= x0) & (on < x1) & (y[on] >= y0) & (y[on] <= y1)] = 0          # 踩在哪块板上由 hang.gd 自己挪，这里不许再挪一遍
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
        out[f"{block}#{i}"] = {"x": int(on[0]), "d": [int(v) for v in np.round(top - np.round(y[on]))], "c": tint, "e": ends}
        if hide:
            out[f"{block}#{i}"]["h"] = hide
    return out


def stamp(block):
    """图和路的指纹，看有没有过期"""
    walk = fresh.walk(block, NEW)
    m = hashlib.md5(json.dumps([walk["paths"], walk["layers"], walk.get("houses", [])], sort_keys=True).encode())
    for f, _, _ in pics(block, walk):
        m.update(f.read_bytes())
    if NEW: m.update(hang_rest.stamp(block))
    return m.hexdigest()


def main():
    global NEW, OUT
    code = 0
    for NEW, OUT in ((False, ROOT / "data/ground.json"), (True, ROOT / "data/ground_new.json")): code |= both()
    sys.exit(code)


def both():
    blocks = [b["id"] for b in fresh.blocks(NEW)]
    old = json.loads(OUT.read_text()) if OUT.exists() else {"stamps": {}, "paths": {}}
    if "--check" in sys.argv:
        bad = [b for b in blocks if old["stamps"].get(b) != stamp(b)]
        print(("新样子的" if NEW else "") + "地面高低表过期了，跑 python3 tools/ground_make.py：" + "、".join(bad) if bad else "地面高低表是新的")
        return int(bool(bad))
    paths, stamps = {}, {}
    for b in blocks:
        stamps[b] = stamp(b)
        if old["stamps"].get(b) == stamps[b] and "--all" not in sys.argv:
            paths.update({k: v for k, v in old["paths"].items() if k.split("#")[0] == b})
            continue
        got = measure(b, fresh.walk(b, NEW))
        paths.update(got)
        for k, v in got.items():
            d = np.array(v["d"])
            print(f"{k}: {len(d)} 列，和路差 {d.min()}～{d.max()}，平均 {abs(d).mean():.1f}")
    OUT.write_text('{\n "_comment": "tools/ground_make.py 量出来的，别手改。块名#第几条路：x 从哪一列开始，d 每一列画出来的地面比路低几像素，c 每 8 列地面的颜色，e 左右两头再走几像素就悬空（-1 = 不悬空），h 这几列的地面被前面的东西挡住了，不画影子",\n "stamps": '
                   + json.dumps(stamps) + ',\n "paths": {\n' + ",\n".join(f'  {json.dumps(k)}: {json.dumps(v, separators=(",", ":"))}' for k, v in paths.items()) + "\n }\n}\n")
    print(len(paths), "条路，", OUT.stat().st_size // 1024, "KB")
    return 0


main()
