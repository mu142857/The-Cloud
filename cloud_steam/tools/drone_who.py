#!/usr/bin/env python3
"""五只飞碟认不认得出：一只一段动图，不开 Godot。画法借 drone_look.py，飞法、铃点子、天暗、人缩和探头照 scripts/drone.gd、crowd.gd，数读 data/drones.json。
  python3 -B tools/drone_who.py 哪只 底图文件夹 镜头x 镜头y 她站的x 从这一趟第几秒起 放几秒 出.gif [--帧 秒]
底图先用 drone_look.py --底图 出。街上的三个人是摆上去的，不是游戏里真站在那儿的。"""
import json, math, subprocess, sys, tempfile
from pathlib import Path
A = sys.argv[1:]; ONE = float(A[A.index("--帧") + 1]) if "--帧" in A else None; sys.argv = sys.argv[:1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
import drone_look as M
R, D, L, smooth = M.R, M.D, M.L, M.smooth
who, pl, cx, cy, her, t0, sec, out = A[0], Path(A[1]), int(A[2]), int(A[3]), int(A[4]), float(A[5]), float(A[6]), A[7]
Q = next(q for q in json.loads((R / "data/drones.json").read_text())["list"] if q["id"].startswith(who)); D.update(Q)
FAR = D.get("sky", D["warn"]); SHUT = "shut" in Q; V = Q["voice"]; ease = D.get("ease", L["起停"])
M.WALKS.clear(); M.DECKS.clear()
for b, (ox, oy) in {"sand_ji_s2": (6670, -292), "sand_ji_s3": (7695, -292), "sand_ji_s4": (8780, -292)}.items():
    for p in json.loads((R / f"art/areas/{b}/walk.json").read_text())["paths"]:
        q = [(x + ox, y + oy) for x, y in p["points"]]
        if p["kind"] == "walk" and not p.get("house") and 260 < q[0][1] < 400: M.WALKS.append(q)
        if p["kind"] == "platform" and any(q[0][0] <= (c["x0"] + c["x1"]) / 2 <= q[-1][0] and D["lens_y"] < q[0][1] < c["feet_below"] for c in D["cover"]): M.DECKS.append(q)
M.WALKS.sort(); M.LINE = sorted({p for q in M.WALKS for p in q}); floor = M.floor
M.press = press = lambda d: float(1 - smooth(L["最重"], FAR, abs(d)))
LEG = (D["to"] - D["from"]) / D["speed"] + ease; HALF = LEG + D["hold"]
def where(t):
    t %= 2 * HALF; west = t < HALF; u = min((t if west else t - HALF) / LEG, 1); e = ease / LEG
    k = u * u / (2 * e) / (1 - e) if u < e else (u - e / 2) / (1 - e) if u <= 1 - e else 1 - (1 - u) ** 2 / (2 * e) / (1 - e)
    return (D["to"] + (D["from"] - D["to"]) * k, -1) if west else (D["from"] + (D["to"] - D["from"]) * k, 1)
parked = lambda t: t % HALF - LEG
twitch = lambda k: .2 <= k < .4 or .6 <= k < .8
def wink(w):
    if w < 0: return 1 - float(smooth(0, D["shut"]["close"], w + LEG))
    return 1. if w >= .5 else max(.25 if twitch(w / .5) else .08, float(smooth(.4, .5, w)))
toward = lambda a, b, s: a + max(min(b - a, s), -s)
back = np.array(Image.open(pl / "back.png").convert("RGB")).astype(float); front = [np.array(Image.open(pl / f"front{i}.png")).astype(float) for i in range(7)]
O = json.loads((R / "art/octo/octo.json").read_text()); sheet = Image.open(R / "art/octo/octo.png").convert("RGBA")
octo = lambda f: sheet.crop((f % O["cols"] * 96, f // O["cols"] * 80, f % O["cols"] * 96 + 96, f // O["cols"] * 80 + 60))
curl = O["anims"]["curl"]["frames"]; jar = Image.open(R / "art/newlook/areas/sand_ganji/props/掉在路上的罐.png").convert("RGBA")
folk = [{"x": her + dx, "face": f, "q": 0., "lag": None, "peek": None, "halt": h, "no": n} for n, dx, f, h in ((10, -66, 1, .4), (2, 78, -1, .5), (5, 196, -1, .62))]
for p in folk: q = R / f"art/patrol/sand_crowd_{p['no']:02d}/sand_crowd_{p['no']:02d}"; p["b"] = json.loads(q.with_suffix(".json").read_text()); p["pic"] = Image.open(q.with_suffix(".png")).convert("RGBA")
sway = [3, 3, 4, 4, 5, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 1, 2, 2]; B = L["机身"]; full = np.array(L["大影"]["乘"], float)
dt = 1 / 60; tmp = Path(tempfile.mkdtemp()); trip = t0; t = 0.; n = 0; off = pr = eb = quiet = lag = lv = slow = lean = leanv = held = clock = eyed = 0.; pace = 1.; px = None; doubt = -1.; rung = False; knell, dips, said = [], [], []; doubts = 0; hid = None; bell = None; tense = False; bold = None; i = 0; turn = 0.
sunk = L["沉"]["高"]
while t < sec:
    x, way = where(trip); d = x - her; w = parked(trip); power = wink(w) if SHUT else 1.; is_jar = hid is not None and t - hid > .6; past = d * way
    lit = power >= .9 and abs(d) < 60
    if doubt >= 0: doubt = -1. if doubt + dt >= .9 else doubt + dt
    elif not SHUT and is_jar:
        eyed = 0. if abs(past) > 120 else eyed + dt if lit else eyed
        if eyed >= .3 and past >= 46:
            eyed = -9.; doubts += 1
            if doubts % 2: doubt = 0.; said.append((t, "走了又回头"))
    lean_in = 16 * float(smooth(0, .25, doubt)) * (1 - float(smooth(.65, .9, doubt)))
    off += (way * (M.drag(past) - lean_in) - off) * min(dt * L["盯"]["跟"], 1) if px is not None else 0; hx = x + off
    sunk += (M.sunk(d) - sunk) * min(dt * 6, 1); dy = D["lens_y"] + sunk + 2 * math.sin(t * 1.7)
    v = 0 if px is None else (hx - px) / dt; px = hx; lv += (-(lag + v * .11) * 30 - lv * 2.2) * dt; lag += lv * dt; slow += (v - slow) * min(dt * 8, 1)
    want = min(max(v * B["飞"] + min(max((v - slow) * 8, -90), 90) * B["冲"], -6), 6); leanv += ((want - lean) * B["弹"] - leanv * B["收"]) * dt; lean = min(max(lean + leanv * dt, -7), 7)
    e = (hx - her) * way
    if e > 0 or e < -D["warn"]: rung = False
    elif not rung and e > -B["铃"]: rung = True; knell += list(V["ring"]); said.append((t, "铃"))
    knell = [k - dt for k in knell]; dips = [k + dt for k in dips] + [0.] * sum(k <= 0 for k in knell); knell = [k for k in knell if k > 0]
    long = .24 / V["pitch"] ** 2; dip = max([float(smooth(0, .25, k / long)) * (1 - float(smooth(.35, 1, k / long))) for k in dips] or [0.])
    wt = press(d) * (.25 + .75 * power if SHUT else 1); pr = toward(pr, wt, dt * (3 if abs(wt - pr) < .1 else 1.4)); eb = toward(eb, float(smooth(0, 130, past)), dt * .8)
    st = float(smooth(0, .08, pr)) * (1 - eb) + float(smooth(.15, .45, pr)) * eb
    if SHUT: st = toward(quiet, 0. if w < 0 else float(smooth(0, .08, pr)), dt * 5)
    elif "hush" in Q: st = toward(quiet, float(pr > .05 and -Q["hush"][0] < past < Q["hush"][1]), dt * 5)
    quiet = st
    if tense and quiet < .6: c = [p for p in folk if p["q"] > p["halt"]]; bold = min(c, key=lambda p: abs(p["x"] - her)) if c else None; said.append((t, "人松开"))
    if quiet >= .6: bold = None; tense or said.append((t, "人缩下去"))
    tense = quiet >= .6
    for p in folk:
        deep = min(.12, (1 - p["halt"]) * .8); q = p["q"]
        if quiet >= .6 or quiet > p["halt"] and p is not bold: p["q"] = max(q, min(quiet, max(q, p["halt"] + .001) + deep * .5 * dt / .1)); p["lag"] = p["peek"] = None
        elif q <= p["halt"]: p["q"] = 0.
        elif p["lag"] is None: p["lag"] = 0. if p is bold else min(abs(p["x"] - her) / 480, 1) * .8 + (.7 if bold else 0); p["peek"] = 0. if p is bold else None; p is bold and said.append((t, "头一个探头"))
        elif p["lag"] > 0: p["lag"] -= dt
        elif p["peek"] is not None and p["peek"] < .7: p["peek"] += dt; p["q"] = min(q, p["halt"] + deep * .3)
        else: p["peek"] = None; p["q"] = min(q, p["halt"] + deep * .5) - deep * .5 * dt / .15
    if bell is None and (said and said[0][1] == "铃" or any(s[1] == "铃" for s in said)): bell = t
    if hid is None and bell is not None and t - bell > .35: hid = t; said.append((t, "她开始变"))
    held += dt * (1 - quiet)
    if i % 3 == 0 and (ONE is None or abs(t - ONE) < .026):
        a = back.copy(); f = (her - cx, round(floor(her)) - cy); pic = octo(O["anims"]["idle"]["frames"][int(t / .2) % 6]) if hid is None else jar if is_jar else octo(curl[min(int((t - hid) / .1), len(curl) - 1)])
        shake = (1 if M.h(int(t / .1)) > .5 else -1) if is_jar and (lit or doubt >= 0) and M.h(int(t / .1) + .3) < .45 else 0
        put = []
        for p in folk:
            b = p["b"]; deep = (p["q"] - p["halt"]) / min(.12, (1 - p["halt"]) * .8); bow = b["anims"]["bow"]["frames"]; run = b["anims"]["idle"]["frames"]; c = bow[min(max(int(deep * 2), 0), 1)] if deep > 0 else run[int(t / .1) % len(run)]
            W, H = b["frame"]; s = p["pic"].crop((c % b["cols"] * W, c // b["cols"] * H, c % b["cols"] * W + W, c // b["cols"] * H + b["anchor"][1] + 1)); face = p["face"] if p["peek"] is None or p["peek"] < .35 else -p["face"]
            if face < 0: s = s.transpose(Image.FLIP_LEFT_RIGHT)
            put.append((s, (p["x"] - cx + (W // 2 - b["anchor"][0]) * face, round(floor(p["x"])) - cy)))
        for s, at in put: M.throw(a, s, at, hx, pr * power)
        M.throw(a, pic, f, hx, pr * power)
        for s, at in put + [(M.rim(pic, float(smooth(.35, .8, pr))) if pic is jar else pic, (f[0] + shake, f[1]))]:
            z = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA"); lay = Image.new("RGBA", z.size); lay.paste(s, (int(at[0] - s.width // 2), int(at[1] + 1 - s.height))); z.alpha_composite(lay); a = np.array(z.convert("RGB")).astype(float)
        a1 = a.copy(); m = M.lamp(a1, cx, cy, x, t, hx, dy) * power; a = a * (1 - power) + a1 * power
        M.rise_(a, cx, cy, x, pr, t, m, her); stare = is_jar and abs(d) < 60 and power > .5
        lid = (4 if w < 0 else 3) if SHUT and power < .5 and (w < 0 or twitch(w / .5) or w > .42) else 4 if SHUT and power < .5 else 2 if doubt >= 0 else 3 if stare else 1
        M.body(a, cx, cy, hx, dy, {"lid": lid, "pin": stare and -22 < past < 30, "lag": lag, "lean": lean, "aim": her if doubt >= 0 else x}, t)
        g = front[sway[int(held / .15) % 18]]; al = g[..., 3:] / 255; a = a * (1 - al) + g[..., :3] * al; m = m * (1 - al[..., 0] * .8)
        L["大影"]["乘"] = list(1 - (1 - full) * power); a = M.drain(a, cx, cy, hx, dy, pr, m, 1, her, eb, x, way, t) * (1 - .32 * dip)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        if ONE is not None: im.resize((960, 540), 0).save(out); break
        im.save(tmp / f"{n:04d}.png"); n += 1
    wpace = .2 + .8 * float(smooth(3, 30, abs(d))) if is_jar and not SHUT else 1.; pace += (wpace - pace) * min(dt * 12, 1); trip += dt * pace; t += dt; i += 1
if ONE is None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", str(tmp / "%04d.png"), "-vf", "scale=iw*2:ih*2:flags=neighbor,split[a][b];[a]palettegen=max_colors=160:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", out], check=True)
print(who, n, "格", [f"{a:.1f} {b}" for a, b in said])
