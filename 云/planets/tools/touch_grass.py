"""街上的草：人走过倒一下再起来，风里也摆。python3 -B tools/touch_grass.py，路改了、门挪了就重跑，再 --import。
草还是碎瓦坡那 18 种（art/newlook/touch/suiwapo/），一种五格，从倒左到倒右。写
  art/newlook/touch/草/图.png                  几块地共用一张
  data/maps/touch_草_<块>.json                 哪儿一丛
  data/maps/sand_new.json 的 touch              登记（touch_street.register）
长在哪：原来画死的那些浅草（各家的 _前.png、草_*.png，画法太方，新样子里不画了，见 old_out()，jing_make.py 也叫它）在哪就还在哪；别处照 WHERE 一小撮一小撮撒。
门口、梯口、活板、踩着会动的板子、台阶上不长；路面是木头的不长。"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import fresh
R = Path(__file__).resolve().parent.parent
FROM = "suiwapo"
# 每块：[[从哪到哪], 两撮中间空多少, 只长矮的]。坐标是这一块自己的
WHERE = {"sand_lan_xi": ([[0, 99999]], (60, 170), False), "sand_zhenxi": ([[0, 99999]], (70, 190), False), "sand_huaishu": ([[0, 99999]], (110, 260), True), "sand_yaopo": ([[0, 1000]], (90, 220), False),
         "sand_shaichang": ([[0, 99999]], (80, 220), True), "sand_tukeng": ([[0, 99999]], (80, 200), False), "sand_ganji": ([[0, 99999]], (45, 150), False), "sand_lan_dong": ([[0, 99999]], (80, 200), False),
         **{f"sand_ji_s{i}": ([[0, 99999]], (90, 240), True) for i in range(1, 6)}}
KEEP = 13                       # 离门、梯子多远


def grassy(w): return w.get("speed", 1) == 1 and (Path(w["pic"]).stem.endswith("_前") and "/镇/" in w["pic"] or Path(w["pic"]).stem.startswith("草_"))


def old_out(wide, save):
    """画死的草只留给旧样子。同一条里还有小石子的，石子单独留一张。返回那些草原来在哪 [(中间 x, 底 y)]，镇坐标"""
    spots, out, have = [], [], {w["pic"] for w in wide}
    for w in wide:
        if not grassy(w) or w.get("look") == "old": out.append(w); continue
        a = np.array(Image.open(R / w["pic"].removeprefix('res://planets/')).convert("RGBA")); lab, n = nd.label(a[..., 3] > 0, np.ones((3, 3))); stones = a.copy()
        for i, s in enumerate(nd.find_objects(lab)):
            if s[0].stop - s[0].start >= 4: stones[lab == i + 1] = 0; spots.append((w["at"][0] + (s[1].start + s[1].stop) // 2, w["at"][1] + s[0].stop))
        if w.get("look") != "new": out.append({**w, "look": "old"})      # 有新旧两张的，旧的那张自己在
        if stones[..., 3].any():
            im = Image.fromarray(stones); b = im.getbbox(); out.append({**w, "pic": save(im.crop(b), "新/镇/" + Path(w["pic"]).stem + "_石子"), "at": [w["at"][0] + b[0], w["at"][1] + b[1]], "size": [b[2] - b[0], b[3] - b[1]], "look": "new"})
    wide[:] = out; return spots


def seat(b, w, g):
    """这一块每一列：能长草的地面多高；不能长的是 nan"""
    W = w["size"][0]; y = np.full(W, np.nan)
    for p in w["paths"]:
        if p["kind"] != "walk" or p.get("house"): continue
        q = np.array(p["points"], float); xs = np.arange(max(0, int(np.ceil(q[0, 0]))), min(W, int(q[-1, 0]) + 1)); ys = np.interp(xs, q[:, 0], q[:, 1]); k = g.get(f"{b}#{p.get('no')}")
        if k: d = np.array(k["d"], float); i = np.clip(xs - k["x"], 0, len(d) - 1); ys = np.where(np.abs(d[i]) <= 3, ys + d[i], np.nan)
        new = np.isnan(y[xs]) | (ys < y[xs]); y[xs] = np.where(new, ys, y[xs])                          # 上下两条街：两层分开撒
        yield p, xs, ys


def shut(b, w):
    """门、梯子、会动的板子、有人站着的地方：[x0, x1, y0, y1]"""
    import hang_rest
    out = [[x - KEEP, x + KEEP, yy - 30, yy + 30] for h in w["houses"] for x, yy in h.get("doors", [[h["enter"], h["rooms"][0][3]]] if "enter" in h else [])]
    for p in w["paths"]:
        if p["kind"] in ("ladder", "lift", "stairs"): out += [[x - KEEP, x + KEEP, yy - 14, yy + 14] for x, yy in (p["points"][0], p["points"][-1])]
    try: out += [[q[0] - 4, q[1] + 4, q[2] - 6, q[3] + 6] for q in hang_rest.flats(b)]
    except Exception as e: print("会动的板子读不到", b, e)
    return out


def wooden(b, at, x, y):
    """脚底下那几行是木头还是土石：看地面图里有没有东西托着"""
    for n in ("main", "lower", "upper"):
        f = R / f"art/newlook/areas/{b}/{n}.png"
        if f.exists():
            im = seat.pics.setdefault(f, Image.open(f).convert("RGBA")); q = (int(x), int(y) + 3)
            if 0 <= q[0] < im.width and 0 <= q[1] < im.height and im.getpixel(q)[3]: return False
    return True


seat.pics = {}


def main():
    src = json.loads((R / f"data/maps/touch_{FROM}_new.json").read_text()); sheet0 = Image.open(R / f"art/newlook/touch/{FROM}/图.png").convert("RGBA")
    names = [n for n in src["pics"] if n.startswith("草")]; pics, row, x, y, tall = {}, [], 1, 1, 0
    for n in names:
        p = src["pics"][n]; cells = []
        for u, v, cw, ch, ax, ay in p["cells"]:
            if x + cw + 1 > 256: x, y, tall = 1, y + tall + 1, 0
            row.append((sheet0.crop((u, v, u + cw, v + ch)), x, y)); cells.append([x, y, cw, ch, ax, ay]); x += cw + 1; tall = max(tall, ch)
        pics[n] = {**p, "cells": cells}
        back = []                                                # 翻过来的另存一套，次序也倒过来：用 flip 画的话会朝着人倒
        for u, v, cw, ch, ax, ay in reversed(p["cells"]):
            if x + cw + 1 > 256: x, y, tall = 1, y + tall + 1, 0
            row.append((sheet0.crop((u, v, u + cw, v + ch)).transpose(Image.FLIP_LEFT_RIGHT), x, y)); back.append([x, y, cw, ch, cw - ax, ay]); x += cw + 1; tall = max(tall, ch)
        pics[n + "反"] = {**p, "cells": back, "mid": len(back) - 1 - p["mid"]}
    im = Image.new("RGBA", (256, y + tall + 1)); [im.paste(c, (u, v)) for c, u, v in row]; (R / "art/newlook/touch/草").mkdir(parents=True, exist_ok=True); im.save(R / "art/newlook/touch/草/图.png")
    high = lambda n: pics[n]["cells"][pics[n]["mid"]][3]; low = [n for n in names if high(n) <= 10]; mid = [n for n in names if high(n) > 10]
    jing = json.loads((R / "data/maps/sand_jing.json").read_text()); f = R / "data/maps/草_原来在哪.json"
    old = json.loads(f.read_text())["at"]; g = json.loads((R / "data/ground_new.json").read_text())["paths"]; n_all = 0
    for h in (R / "data/maps").glob("touch_草_*.json"): h.unlink()
    for bl in fresh.blocks(True):
        b, at = bl["id"], bl["at"]
        if b not in WHERE: continue
        w = fresh.walk(b, True); spans, gap, short = WHERE[b]; rng = np.random.default_rng(sum(map(ord, b))); bad = shut(b, w); things = []
        ways = list(seat(b, w, g)); free = lambda x, y: not any(q[0] <= x <= q[1] and q[2] <= y <= q[3] for q in bad)
        def put(x, y, n, front): things.append({"kind": "高草" if high(n) >= 14 else "草", "pic": n + ("反" if rng.random() < .5 else ""), "x": int(x), "y": int(round(y)) + (2 if front else 1), "key": f"草{len(things)}", **({"front": True} if front else {})})
        for ox, oy in old:                                       # 原来就有草的地方：一丛，大一点的旁边再带一棵矮的
            lx, ly = ox - at[0], oy - at[1]
            near = [(abs(ys[i] - ly), xs[i], ys[i]) for _, xs, ys in ways if len(xs) and xs[0] <= lx <= xs[-1] for i in [int(lx) - xs[0]] if not np.isnan(ys[i])]
            if not near or min(near)[0] > 8: continue
            _, px, py = min(near); put(px, py, str(rng.choice(low if rng.random() < .6 else mid)), rng.random() < .6)
            if rng.random() < .45: dx = int(rng.integers(6, 11)) * (1 if rng.random() < .5 else -1); put(px + dx, py, str(rng.choice(low)), rng.random() < .5)
        for p, xs, ys in ways:
            if not len(xs): continue
            u = xs[0] + rng.integers(10, gap[1] // 2)
            while u < xs[-1] - 4:
                k = int(rng.choice([1, 2, 3], p=[.4, .4, .2])); v = u
                for i in range(k):
                    if v > xs[-1] - 4: break
                    yy = ys[int(v) - xs[0]]; ok = not np.isnan(yy) and any(s[0] <= v <= s[1] for s in spans) and free(v, yy) and not wooden(b, at, v, yy) and all(abs(t["x"] - v) > 5 or abs(t["y"] - yy) > 20 for t in things)
                    if ok: put(v, yy, str(rng.choice(low if short and rng.random() < .85 or i else mid + low)), rng.random() < .45)
                    v += int(rng.integers(6, 13))
                u = v + int(rng.integers(*gap))
        if not things: continue
        X, Y = [t["x"] for t in things], [t["y"] for t in things]; n_all += len(things)
        (R / f"data/maps/touch_草_{b}.json").write_text(json.dumps({"_comment": "tools/touch_grass.py 生成，不要手改", "id": "草_" + b, "block": b, "pic": "res://planets/art/newlook/touch/草/图.png", "props": "", "dust": False, "rect": [min(X) - 60, min(Y) - 80, max(X) - min(X) + 120, max(Y) - min(Y) + 160],
            "soil": [[0, "#a97f66", "#8a5f49", "#6b4438"]], "pics": {n: pics[n] for n in sorted({t["pic"] for t in things})}, "things": things}, ensure_ascii=False) + "\n")
        print(b, len(things), "丛，前头", sum("front" in t for t in things))
    import touch_street; touch_street.register(); print("共", n_all, "丛")


if __name__ == "__main__": main()
