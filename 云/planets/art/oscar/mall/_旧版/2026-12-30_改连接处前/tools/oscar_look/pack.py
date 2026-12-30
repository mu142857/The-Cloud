"""新画的整座城 → 游戏里用的图。oscar_mall_art.py 调这里；怎么拼、怎么动照 stage.py，那边是预览，这边是成品"""
import numpy as np
from PIL import Image
from . import stage, cast, folk, fore as FR, lifts, stir, light as LI, depth as D, gold, jets, goods
from oscar_mall import layout as L
COLS, IDLE, WALK = 16, 2, 8
LEDGE = (1272, 1478, 1578)                                              # 铺子上头的敞廊、擦鞋的石台：有人站，主角走不到
def breathe(im):
    """吸气那一格：腰以上往下沉一行，腰上少一行；脚不动"""
    a = np.array(im); ys = np.nonzero(a[..., 3].any(1))[0]; k = int(ys[0] + (ys[-1] - ys[0]) * .56); b = a.copy(); b[ys[0] + 1:k + 1] = a[ys[0]:k]; b[ys[0]] = 0; return Image.fromarray(b)
def trim(ims):
    """所有格子裁成一样大：以脚底正中为准左右对称"""
    w = h = 0
    for im in ims: x0, y0, x1, y1 = im.getbbox(); w = max(w, 48 - x0, x1 - 48); h = max(h, 98 - y0)
    w = (w + 1) * 2; return w, h + 1, [im.crop((48 - w // 2, 98 - h, 48 + w // 2, 99)) for im in ims]
def stand(st):
    """站着的人：一人两格（平时、吸气），朝向、受光、背后天光照出来的那条暖边都画死在图里"""
    ims = []
    for k, x, y, face, lit, warm in cast.STAND: im = folk.person(k, 0, face, lit, warm, .1, .5).image(); ims += [st.rim(q, x, y) for q in (im, breathe(im))]
    w, h, ims = trim(ims); o = Image.new("RGBA", (w * COLS, h * ((len(ims) + COLS - 1) // COLS))); [o.paste(im, (n % COLS * w, n // COLS * h)) for n, im in enumerate(ims)]
    return o, [w, h], [[n, x, y, face, int(y in LEDGE)] for n, (k, x, y, face, lit, warm) in enumerate(cast.STAND)]
def walkers():
    """来回走的：一行一个人八格。上半张光从左边来，下半张光从右边来，folk.gdshader 按最近的灯掺"""
    mv = cast.movers(); names = sorted({q[0] for q in mv}); ims, step = [], {}
    for lit in "lr":
        for n in names:
            for i in range(WALK): f = folk.person(n, (i / WALK,), 1, lit, .4, .1, .5); ims.append(f.image()); step[n] = getattr(f, "A", 6.8) * 4 / WALK
    w, h, ims = trim(ims); o = Image.new("RGBA", (w * WALK, h * len(names) * 2)); [o.paste(im, (n % WALK * w, n // WALK * h)) for n, im in enumerate(ims)]
    return o, [w, h], [[round(step[k], 2), names.index(k), a, b, -1 if y is None else y, v, p, 0] for k, a, b, y, v, p in mv]
def dry(main):
    """雨下到哪儿为止：从天上往下数，第一块够宽够厚的东西的顶；灯杆、小树这种窄的不算。天桥细，雨从它两边照样落到广场上，也不算；广场上落到地面"""
    a = np.array(main)[..., 3] > 0
    for x in range(1244, 3621): y = round(L.bridge_y(x)); a[max(0, y - 100):y + 90, x] = False
    k = 14; s = np.cumsum(a, 0); t = np.zeros_like(a); t[:-k] = s[k:] - s[:-k] >= k; top = np.where(t.any(0), t.argmax(0) + 1, L.H); out = []
    r = lambda v, n, f: f(np.lib.stride_tricks.sliding_window_view(np.pad(v, n, "edge"), 2 * n + 1), 1)
    top = r(r(top, 34, np.max), 34, np.min)                               # 窄于 68 格的尖都削平
    for x in range(0, L.W, 8):
        if 1262 <= x < 3230: continue
        y = int(top[x])
        if out and out[-1][1] == x and abs(out[-1][2] - y) <= 10: out[-1][1] = x + 8
        else: out.append([x, x + 8, y])
    return out
def images():
    i = stage.layers(); i["人"], i["人格"], i["站"] = stand(i["光照"]); i["走"], i["走格"], i["来回"] = walkers()
    i["雨"] = dry(i["露天"]); return i
def solid(im):
    a = np.array(im)[..., 3] > 0; h, w = a.shape; return ["".join("#" if a[y:y + 8, x:x + 8].mean() > .3 else "." for x in range(0, w, 8)) for y in range(0, h, 8)]
def lamps(i):
    """会照到人身上的灯。金楼和大橱窗也算"""
    return sorted({(x, y) for k, x, y, *_ in i["fx"] if k in ("globe", "drop", "flame")} | {(2400, 1030), (2400, 1160), (1348, 1540), (2330, 1550), (3600, 1130), (3930, 1130), (3880, 1300), (3458, 1300), (1054, 1300), (416, 1540)})
def life(i):
    """data/oscar_mall_life.json 里跟画面有关的那几项"""
    fx = stir.place([q for q in i["fx"] if q[0] != "globe"]); fx["bad"] = [[x, y] for k, x, y, r in (q for q in i["fx"] if q[0] == "globe") if r == 4 and (x, y) in BAD(i)]
    fr = [[n, x, dx, y, int(FR.spot(n, x, dx, y, up, i["前_" + n].height)[1])] for n, x, dx, y, up in FR.PLACE]
    b = i["塔"].getpixel((gold.TX + gold.ROOM[0], gold.ROOM[1] + 20))[:3]
    return {"far": {n: [D.RATE[n], D.RATE[n]] for n in D.BACK},
            "tower": {"at": [gold.TX, gold.TY], "mid": L.MID, "rate": D.RATE["塔"], "fog": [*LI.HAZE], "room": {"at": [gold.TX + gold.ROOM[0] - gold.ROOM[2] // 2, gold.ROOM[1] - gold.TY], "size": [gold.ROOM[2], gold.ROOM[3]], "bar": "#%02x%02x%02x" % b}},
            "water": {"at": [jets.X0, jets.Y0], "cells": [3, 4], "fps": 12},
            "people": {"cell": i["人格"], "cols": COLS, "idle": IDLE, "walk_cell": i["走格"], "walk": WALK, "lamps": [list(q) for q in lamps(i)], "movers": i["来回"], "stand": i["站"], "bridge": [list(q) for q in L.BRIDGE]},
            "glow": {"cell": LI.CELL, "warm": LI.WARM_HEX, "rows": i["光照"].table()},
            "front": {"speed": FR.SP, "kinds": {n: {"size": list(i["前_" + n].size), "hang": n in FR.HANG, "sway": n in FR.SWAY, "rows": solid(i["前_" + n])} for n in FR.PIECES}, "place": fr},
            "wet": [list(q) for q in cast.WET], "dry": i["雨"], "stir": fx}
def BAD(i):
    """两盏接触不良的灯：下层街一盏、员工道一盏"""
    g = [(x, y) for k, x, y, *r in i["fx"] if k == "globe" and r[0] == 4]; near = lambda X, Y: min(g, key=lambda q: abs(q[0] - X) + abs(q[1] - Y)); return {near(1690, 1500), near(3830, 1500)}
def files(i):
    """名字 → 图"""
    o = {n: i[n] for n in (*D.BACK, "塔", "水")}; o["路人"] = i["人"]; o["赶路"] = i["走"]
    o.update({n: im for n, im in i.items() if n.startswith("前_")}); o.update({"动_" + n: im for n, im in i["动"].items()})
    o.update({"轿厢": lifts.cab().image(), "轿厢_前": lifts.lid().image(), "配重": lifts.weight().image(), "闸门": lifts.gate().image()}); return o
