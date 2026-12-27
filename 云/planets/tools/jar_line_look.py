#!/usr/bin/env python3
"""排队的罐子，不开游戏先看动图。照 data/jar_line.json 的数和阿瓢的 json 一步一步走，和 scripts/jar_line.gd 一样算。
python3 -B tools/jar_line_look.py 底图.png 出.gif：底图 = town_map.py 屏 5640 200，那张里别画阿瓢"""
import json, math, random, sys
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent.parent
q = json.loads((R / "data/jar_line.json").read_text()); K = R / "art/newlook/jar_line"; M = R / "art/patrol/sand_apiao"
B = json.loads((M / "sand_apiao.json").read_text()); SH = Image.open(M / "sand_apiao.png").convert("RGBA"); H = Image.open(M / "把手.png").convert("RGBA").transpose(0)
bg = Image.open(sys.argv[1]).convert("RGBA"); OX = 5001 - 5400; C = B["cols"]; DT = .05
P = {(i, s): Image.open(K / f"罐_{i}{s}.png").convert("RGBA") for i in range(5) for s in ("", "_满", "_眼")}
ST = [(232, 196, 138), (196, 148, 96), (140, 92, 54), (86, 43, 30)]; WATER = (236, 214, 172); SKIN = [(118, 53, 58), (145, 72, 62), (172, 94, 71), (199, 118, 86)]
g = lambda x: (704 + (x - 300) * (692 - 704) / 320) - 692 + 200                       # 水铺门口的地是斜的
row, pots = q["first"]["row"], q["first"]["pots"]; HER = 4; rnd = random.Random(5)
jars = [dict(slot=i, pot=int(pots[i]), water={"F": 1., "H": .5}.get(c, 0.), sink=0., sv=0., wob=9.) for i, c in enumerate(row) if c != "_"]; her = dict(slot=HER, pot=0, water=0., sink=0., sv=0., wob=9.); jars.append(her)
pulled = 0.; front = 0; drops = []; out = []; took = False; tug = 0.; fly = None
sx = lambda i: min(q["stand"] - q["arm"] - q["pitch"] * (i - pulled), q["heap"] - q["close"] * i)
smooth = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(min(max((x - a) / (b - a), 0), 1))
wobble = lambda j: round(1.6 * math.sin(j["wob"] * 34) * math.exp(-j["wob"] * 7)) if j["wob"] < .6 else 0
mouth = lambda j: (sx(j["slot"]), g(sx(j["slot"])) + 1 + j["sink"] - P[(j["pot"], "")].height + 1)
def cell(a, t, back=False):
    a = B["anims"][a]; f = a["frames"]; i = int(t / .1 + .001); i = i % len(f) if a["loop"] else min(i, len(f) - 1); return f[-1 - i if back else i]
def shot(c, done, arm=0., look=0.):
    im = bg.copy()
    def rect(x, y, w, h, col, a=1.):
        im.alpha_composite(Image.new("RGBA", (int(w), int(h)), tuple(col) + (round(255 * a),)), (int(x) + OX, int(y)))
    def jar(j):
        x = sx(j["slot"]); t = P[(j["pot"], "_满" if j["water"] >= 1 else "_眼" if j is her and len(out) % 90 < 12 and arm <= 0 else "")]; im.alpha_composite(t, (round(x) + wobble(j) - t.width // 2 + OX, round(g(x) + j["sink"]) + 1 - t.height)); return t
    for j in jars:
        if j["slot"] < done and j is not her: jar(j)
    my = round(g(614)) + 1; im.alpha_composite(SH.crop((c % C * 80, c // C * 68, c % C * 80 + 80, c // C * 68 + 68)).transpose(0), (614 + OX - 43, my - 64))
    hx, hy = B["handle"][c]; bag = (614 - (hx + 2 - 36), my + hy + 3 - 64)
    if not took: im.alpha_composite(H, (bag[0] + OX - 2 + (round(math.sin(tug * 60)) if arm >= 1 else 0), bag[1] - 3 - round(4 * min(tug / q["pull"], 1))))
    x0, x1 = int(sx(len(row) - 1) - 12), int(sx(0) + 12)
    for x in range(x0, x1):
        y = round(g(x)) + 2; r = random.Random(int((x - pulled * q["pitch"]) // 3)).randrange(7); rect(x, y - 1, 1, 1, ST[0 if r < 5 else 1]); rect(x, y, 1, 1, ST[1 if r != 3 else 2]); rect(x, y + 1, 1, 1, ST[3], .7)
    over = q["stand"] - q["arm"] + q["pitch"] * pulled - q["heap"]
    if over > 0:
        n = min(2 + int(over / 14), 5); y = round(g(x1)) + 3
        for i in range(n): e = i in (0, n - 1); rect(x1 - n + e, y - i, n + 1 - 2 * e, 1, ST[2 if i == 0 else 0 if i == n - 1 else 1])
    for j in jars:
        if j["slot"] >= done or j is her:
            t = jar(j)
            if j is her and look: m = mouth(j); im.alpha_composite(Image.composite(Image.new("RGBA", t.size, (30, 10, 13, round(87 * look))), Image.new("RGBA", t.size), t.getchannel("A").point(lambda v: 255 * (v > 9))), (round(m[0]) - t.width // 2 + OX, round(m[1])))
    for d in drops: rect(d[0], d[1], 1, 2 if d[3] > 60 else 1, WATER)
    if arm > 0:
        a = mouth(her); a = (a[0] + 2, a[1] + 1); k = smooth(0, 1, arm); e = (a[0] + (bag[0] - a[0]) * k, a[1] + (bag[1] - a[1]) * k); m = ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2 - 6 * arm); n = 40
        for i in range(n + 1):
            u = i / n; p = [(1 - u) ** 2 * a[z] + 2 * u * (1 - u) * m[z] + u * u * e[z] for z in (0, 1)]; w = 3 if u < .55 else 2; rect(round(p[0]), round(p[1]), w, w, SKIN[1]); rect(round(p[0]), round(p[1]), w - 1, 1, SKIN[3 if u > .3 else 2])
    if fly: u = fly[0] / .35; m = mouth(her); im.alpha_composite(H, (round(fly[1][0] + (m[0] - fly[1][0]) * u) + OX - 2, round(fly[1][1] + (m[1] + 6 - fly[1][1]) * u - 30 * u * (1 - u)) - 3))
    out.append(im.crop((60, 115, 330, 235)).resize((810, 360), 0).convert("RGB")); return bag
def step():
    global drops
    for j in jars:
        j["sv"] += (-130 * j["sink"] - 10 * j["sv"]) * DT; j["sink"] += j["sv"] * DT; j["wob"] += DT
        if j["pot"] == q["leaky"] and j["water"] > 0:
            if j is not her: j["water"] = max(j["water"] - DT / q["leak"], 0)
            if rnd.random() < DT * 5: x = sx(j["slot"]); drops.append([x + q["crack"][0], g(x) + q["crack"][1], 5, 0])
    for d in drops: d[3] += 420 * DT; d[0] += d[2] * DT; d[1] += d[3] * DT
    drops = [d for d in drops if d[1] < g(d[0]) + 1]
def play(a, sec=None, reach=None):
    """reach = 这一段第几秒伸手"""
    global tug, took, fly
    sec = sec or len(B["anims"][a]["frames"]) * .1; f = next((j for j in jars if j["slot"] == front), None); t = 0; arm = 0.
    while t < sec - 1e-6:
        if a == "scoop":
            p0, p1 = q["pour"]
            if t <= p0 < t + DT: f["sv"] = 60.; f["wob"] = 0.
            if p0 <= t < p1: f["water"] = min(f["water"] + DT / (p1 - p0) / (sum(q["her"]) if f is her else q["scoops"]), 1); m = mouth(f); drops.append([m[0] + rnd.uniform(-4, 4), m[1], rnd.uniform(-26, 26), rnd.uniform(-60, -25)])
            elif f["water"] > .93 and t >= p1 and f["pot"] != q["leaky"]: f["water"] = 1.
        on = reach is not None and t >= reach and q["open"][0] <= t < q["open"][1] and not took
        arm = min(arm + DT / q["arm_sec"], 1) if on else max(arm - DT / .2, 0)
        if arm >= 1 and on: tug += DT
        bag = shot(cell(a, t), front, arm, smooth(.1, .4, t) * (1 - smooth(1.5, 1.8, t)) if a == "bend" and f is her else 0)
        if tug >= q["pull"] and not took: took = True; fly = [0., bag]
        if fly: fly[0] += DT; fly = fly if fly[0] < .35 else None
        step(); t += DT
def pull():
    global pulled, front
    n, one = q["tugs"], q["tug"]; t = 0
    while t < n * one - 1e-6:
        k = min(int(t / one + 1e-6), n - 1); u = t - k * one; shot(cell("push", min(u * .6 / one, .59), True), front + 1); pulled = front + (k + smooth(.35, .85, u / one)) / n; step(); t += DT
    front += 1; pulled = front
    for j in jars: j["wob"] = 0.
if __name__ == "__main__":
    pulled = front = 1                                                                  # 头一只已经舀好了，从漏的那只看起
    play("idle", .6)
    for i in range(3):
        f = next(j for j in jars if j["slot"] == front)
        for _ in range(1 if f["water"] >= .4 and f["pot"] != q["leaky"] else q["scoops"] + (f["pot"] == q["leaky"])): play("scoop")
        pull(); play("idle", q["rest"])
    play("bend", reach=.45)
    for n in q["her"]:
        for _ in range(n): play("scoop")
        if n == q["her"][0] and not took: play("bend", reach=.3)
    pull(); play("idle", 1.)
    pal = out[len(out) // 2].quantize(200, dither=0); fs = [f.quantize(palette=pal, dither=0) for f in out]
    fs[0].save(sys.argv[2], save_all=True, append_images=fs[1:], duration=50, loop=0); print(len(out), "格", "拿到" if took else "没拿到")
    W = Image.new("RGB", (1630, 1460))
    for k in range(8): W.paste(out[int((k + .5) * len(out) / 8)], (k % 2 * 815, k // 2 * 365))
    W.save(sys.argv[2].replace(".gif", "_格.png"))
