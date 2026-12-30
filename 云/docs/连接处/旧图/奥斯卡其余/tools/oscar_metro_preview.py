"""奥斯卡星地铁的离线合成：不开 Godot，照脚本同一套公式、同一份 ride.json 拼出每一刻。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_metro_preview.py [sheet|both|panel|gif|thumb|law]
写到 docs/奥斯卡地铁/。公式对应：distance/mixing/lamps ← outside.gd，扫光 ← sweep.gdshader、rider.gdshader，界面 ← panel.gd。
主角的触手在游戏里是现算的，这里只画个大概，别拿来验收主角。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import oscar_metro_art as art  # noqa: E402
import oscar_station_preview as pv  # noqa: E402

M = ROOT / "planets/art/oscar/metro"
DOC = ROOT / "docs/奥斯卡地铁"
D = json.loads((M / "ride.json").read_text())
FONT = ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), 14)
NAMES = dict(terminal=("Star Terminal", "折跃站", "Terminal stellaire"), central=("Financial Street", "金融街", "Rue de la Finance"),
             visit=("Visiting Hall", "探监区", "Parloir"), law=("Law Street", "法务街", "Rue des Avocats"))
_c = {}


def pic(p):
    if p not in _c:
        q = M / f"{p}.png"
        _c[p] = art.rgba(q if q.exists() else ROOT / p)
    return _c[p]


def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def distance(t):
    ta, tb, v = D["ta"], D["tb"], D["speed"]
    if t <= 0: return 0.0
    if t < ta:
        u = t / ta; return v * ta * (u ** 3 - u ** 4 / 2)
    if t < D["total"] - tb: return v * (ta / 2 + t - ta)
    w = min(1, max(0, (D["total"] - t) / tb)); return D["end"] - v * tb * (w ** 3 - w ** 4 / 2)


def heading(a, b): return 1 if D["row"].index(b) > D["row"].index(a) else -1


def pull(t, w):
    """车里的东西往哪边倒，和 outside.gd 的 pull() 一样。"""
    u, v = min(1, max(0, t / D["ta"])), min(1, max(0, (D["total"] - t) / D["tb"]))
    return 4 * w * (v * (1 - v) - u * (1 - u))


def lean(most, force): v = most * min(1, max(-1, force)); return int(np.sign(v) * np.floor(abs(v) + .5))


def bend(s, bands, force):
    """整行挪：bands = [从第几行起, 最多挪几格]。"""
    o = np.zeros_like(s)
    for i, (y, most) in enumerate(bands):
        e = bands[i + 1][0] if i + 1 < len(bands) else len(s); k = lean(most, force)
        o[y:e, max(0, k):s.shape[1] + min(0, k)] = s[y:e, max(0, -k):s.shape[1] - max(0, k)]
        if k < 0 and s.shape[1] == 480: o[y:e, k:] = s[y:e, k:]
    return o


def mixing(g):
    m = 0
    for (a, p), (b, q) in zip(D["mix"], D["mix"][1:]):
        if g >= a: m = p + (q - p) * min(1, max(0, (g - a) / (b - a)))
    return m


def over(o, s, x=0, y=0):
    x, y = int(x), int(y)
    h, w = s.shape[:2]
    a, b, c, d = max(0, x), max(0, y), min(480, x + w), min(270, y + h)
    if a >= c or b >= d: return
    q = s[b - y:d - y, a - x:c - x]; k = q[..., 3:] / 255.0
    o[b:d, a:c] = o[b:d, a:c] * (1 - k) + q[..., :3] * k


def add(o, poly, col, al):
    im = Image.new("L", (480, 270)); ImageDraw.Draw(im).polygon([tuple(p) for p in poly], fill=255)
    o += (np.asarray(im) > 0)[..., None] * np.array(col) * al


def text(o, s, x, y, w, col, al=0, scale=1):
    """对齐：0 左 1 中 2 右。y 是字框的上沿。"""
    n = int(FONT.getlength(s)); im = Image.new("1", (n + 4, 20)); d = ImageDraw.Draw(im); d.fontmode = "1"
    d.text((0, 0), s, font=FONT, fill=1)
    m = np.asarray(im); x0 = int(round(x + (0, (w - n) / 2, w - n)[al]))
    a = np.zeros(m.shape + (4,), np.uint8); a[m] = (*hexc(col), 255); over(o, a, x0, round(y))


def hexc(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def dice(i, k): return np.modf(np.modf(np.sin(i * 12.9898 + k * 78.233) * 43758.5453)[0] + 1)[0]


def strip(o, a, shift, y=0):
    s = np.roll(a, -int(shift) % a.shape[1] * 1 if False else -(int(shift) % a.shape[1]), 1)
    if s.shape[1] < 480: s = np.concatenate([s] * 2, 1)
    over(o, s[:, :480], 0, y)


def lamps_all(a, b):
    out = []; T = D["right" if heading(a, b) > 0 else "left"]
    for stop, start in ((a, D["stop_a"]), (b, T["stop_b"])):
        for x, p in D["stops"][stop]["lamps"]: out.append((start + x, p, hexc(D["stops"][stop]["tint"]), stop))
    x = T["tunnel"][0]
    while x < T["tunnel"][1]:
        out += [(x + l, w, hexc("#ffb868"), "") for l, w in D["tunnel_lamps"] if x + l < T["tunnel"][1] - 10]
        x += 480
    return out


def outside(a, b, t, lang=1):
    o = np.zeros((270, 480, 3)); go = distance(t); way = heading(a, b); T = D["right" if way > 0 else "left"]
    past = go - T["late"]; mx = mixing(past); g = go * way                # g 是车在哪，往右为正
    v = ss(0, D["ta"], t) * ss(0, D["tb"], D["total"] - t)
    sa, sb = D["stops"][a], D["stops"][b]
    lit = sa["dens"] + (sb["dens"] - sa["dens"]) * mx
    here, st = (a, sa) if past < D["swap"] else (b, sb)
    sm = mx if st["kind"] != "jail" else float(sb["kind"] == "jail")     # 探监区不掺别站的颜色
    lut = np.round(pic("lut_" + a) * (1 - sm) + pic("lut_" + b) * sm).astype(np.uint8)
    hop = -1 if v > .2 and go % 214 < 14 else 0
    for ly in art.LAYERS:
        y = hop if ly in ("midfar", "mid", "pole") else 0
        if ly == "pole":
            we, ea = (sa, sb) if way > 0 else (sb, sa); ends = (D["stop_a"], T["stop_b"])
            x0 = max(0, round(min(ends) + D["stop_w"] - we["wall"][1] - g)); x1 = min(480, round(max(ends) + ea["wall"][0] - g))
            if x0 < x1:
                q = art.paint(pic("poles"), lut, ly, 0, st["kind"]); q = np.roll(q, -(round(g if here == a else g - D["end"] * way) % 480), 1); over(o, q[:, x0:x1], x0, y)
            continue
        if ly == "sky": over(o, art.paint(pic(st["kind"] + "_sky"), lut, ly, 0, st["kind"])); continue
        sh = (g if here == a else g - D["end"] * way) * D["rates"][ly]
        strip(o, art.paint(pic(st["kind"] + "_" + ly), lut, ly, lit * D["lit"][ly], st["kind"]), round(sh) + st.get("phase", {}).get(ly, 0), y)
        mk = st["mark"]
        if mk["after"] == ly:
            x = round(mk["first"] - g * mk["rate"] if here == a else mk["last"] + (D["end"] * way - g) * mk["rate"])
            if mk["img"]: over(o, pic(mk["img"]), x, mk["y"])
            if here == "visit":                                       # 岗楼画在监楼那层里，这里只有它的探照灯
                pv.sweep_light(o, x, t)
        if ly == "mid":
            wet = (1 - mx if a == "law" else 0) + (mx if b == "law" else 0)
            for i in range(int(170 * wet)):
                fall = 300 + 90 * dice(i, 1); y0 = (dice(i, 2) * 300 + t * fall) % 300 - 15; x0 = (dice(i, 3) * 560 - g * .55 - t * 46) % 560 - 40
                d = np.array([-(46 + way * v * D["speed"] * .55), fall]); d = d / np.hypot(*d) * (6 + 5 * dice(i, 4)); n = int(max(abs(d)))
                al = .30 + .25 * dice(i, 5)
                for j in range(n + 1):
                    x, y1 = int(round(x0 + d[0] * j / n)), int(round(y0 + d[1] * j / n))
                    if 0 <= x < 480 and 0 <= y1 < 270: o[y1, x] = o[y1, x] * (1 - al) + np.array((153, 184, 171)) * al
    for s, st0 in ((a, D["stop_a"]), (b, T["stop_b"])): over(o, pic("stop_" + s), round(st0 - g), hop)
    x = T["tunnel"][0]
    while x < T["tunnel"][1]:
        over(o, pic("tunnel")[:, :int(min(480, T["tunnel"][1] - x))], round(x - g), hop); x += 480
    over(o, pic("mouth"), round(T["tunnel"][0] - D["mouth_w"] - g), hop); over(o, pic("mouth")[:, ::-1], round(T["tunnel"][1] - g), hop)
    for s, st0 in ((a, D["stop_a"]), (b, T["stop_b"])):
        for k in (0, 1):
            tx, ty = D["stops"][s]["sign"]; x = st0 + k * 480 + tx - g
            if -110 < x < 480: text(o, NAMES[s][lang], round(x), ty + hop, 104, dict(central="#efc680", visit="#ded4be", law="#a9c4b4")[s], 1)
    for lx, p, tint, s in lamps_all(a, b):
        x = round(lx - g)
        if s in ("", "central", "visit") or x < -70 or x > 550: continue
        for q in (1, .55): add(o, [(x - 5 * q, 50), (x + 5 * q, 50), (x + 34 * q, 212), (x - 34 * q, 212)], tint, .055)
    for s, st0 in ((a, D["stop_a"]), (b, T["stop_b"])):               # 探监区：和站台上那盏灯同一个光锥
        for l in D["stops"][s].get("cone", []): pv.shaft(o, pic("jail_beam"), round(st0 + l - g), 70)
    near = sorted([(lx - g, p, tint) for lx, p, tint, _ in lamps_all(a, b) if -160 < lx - g < 640], key=lambda l: abs(l[0] - 240))[:4]
    return o, past, v, mx, near


def riders(o, a, b, near, clock, t):
    law = "law" in (a, b); way = heading(a, b); p = pull(t, way); BENDS = ((0, 2), (34, 1), (56, 0))
    layer = np.zeros((270, 480, 4), np.uint8)
    if law:
        f = way * int(clock * 10) % 16; layer[128:232] = bend(pic("art/home_train/passengers.png")[:, f * 480:f * 480 + 480], BENDS, p)
    else:
        crew = [[(2, 118), (3, 184), (1, 400), (4, 268), (0, 464)], [(0, 118), (2, 246), (5, 196), (3, 402), (1, 464)]][0 if a == "central" else 1]
        for row, x in crew:
            c = bend(pic("riders")[row * 100:row * 100 + 100, :112], BENDS, p); x0 = x - 56
            for i in range(112):
                if 0 <= x0 + i < 480:
                    k = c[:, i, 3] > 0; layer[129:229, x0 + i][k] = c[k, i]
    on = layer[..., 3] > 0; xs = np.arange(480)[None].repeat(270, 0) + .5
    k, side = np.zeros((270, 480)), np.zeros((270, 480))
    for lx, w, _ in near:
        q = np.clip(1 - abs(xs - lx) / 120, 0, 1) * w; m = q > k; k = np.where(m, q, k); side = np.where(m, lx > xs, side)
    k = np.floor(k * 4 + .5) / 4; tint = np.array(near[0][2]) if near else np.zeros(3)
    if law:
        c = layer[..., :3].astype(float)
        op = np.where(side > .5, ~np.roll(on, -1, 1), ~np.roll(on, 1, 1)); edge = np.maximum(op, np.clip((c.mean(-1) / 255 - .08) * 2.2, 0, .45))
    else:
        v = np.where((k > 0) & (side > .5), layer[..., 1], layer[..., 0]).astype(float)
        lo, hi, rim, glow = (np.array(q) * 255 for q in ((.036, .036, .042), (.285, .282, .298), (.44, .425, .415), (.40, .50, .54)))
        u = np.floor(np.clip((v - 30) / 146, 0, 1)[..., None] * 4 + .5) / 4
        c = np.where((v > 248)[..., None], rim, np.where((v > 225)[..., None], glow, np.where((v > 190)[..., None], (hi + rim) / 2, lo + (hi - lo) * u)))
        edge = np.where(v > 190, 1, np.clip((v - 60) / 130, 0, 1) * .45)
    c = c + tint * (edge * k)[..., None] * .55
    o[on] = c[on]


SKIN = [(74, 34, 52), (107, 47, 60), (140, 64, 64), (169, 85, 63), (194, 109, 75), (215, 138, 94)]


def hero(o, x, y, sitting=False, left=False, floor=228, t=0.0, mul=(.92, .86, .78)):
    """大衣是原图；触手只画个大概。"""
    legs = np.zeros((270, 480, 4), np.uint8)
    for i, (rx, dx) in enumerate(((-8, -24), (0, 5), (8, 23), (-6, -13), (2, 13), (9, 31))):
        if sitting:
            pts = [(rx, -16), (rx * 1.1 + 2, -4), (rx * 1.35 + 3 + np.sin(t * 2 + i) * 1.4, 6), (rx * 1.6 + 6 + np.sin(t * 2 + i) * 2, 13 + i % 3 * 2)]
        else:
            pts = [(rx, -16), (rx + dx * .3, -6), (dx * .72, -2), (dx, -1)]
        q = art.ca and np.array(pts, float); k = 26
        for j in range(k):
            u = j / (k - 1); a = (1 - u) ** 3 * q[0] + 3 * u * (1 - u) ** 2 * q[1] + 3 * u * u * (1 - u) * q[2] + u ** 3 * q[3]; r = 4.3 + (1 - 4.3) * u
            for yy in range(int(a[1] - r), int(a[1] + r) + 1):
                for xx in range(int(a[0] - r), int(a[0] + r) + 1):
                    d = np.hypot(xx - a[0], yy - a[1]) / r
                    if d <= 1 and yy >= -13 and y + yy < floor + 1 and 0 <= x + xx < 480:
                        lv = int(np.clip(3.4 - (xx - a[0]) / r * 1.1 - (yy - a[1]) / r * 1.6 - (i < 3), 0, 5)); legs[int(y + yy), int(x + xx)] = (*SKIN[lv], 255)
    body = pic("art/characters/hero/hero_small.png")[:72, :80]
    if left: body = body[:, ::-1]
    full = legs; h = np.zeros_like(full); x0, y0 = int(x - (41 if left else 38)), int(y - 66)
    a, b = max(0, x0), min(480, x0 + 80); h[y0:y0 + 72, a:b] = body[:, a - x0:b - x0]
    full = np.where(h[..., 3:] > 0, h, full); full[..., :3] = (full[..., :3] * np.array(mul)).astype(np.uint8); over(o, full)


WINS = D["windows"]


def frame(a, b, t, lang=1, hx=None, seat=None, ui=True, left=False):
    """第 t 秒的整屏。t < 0 是还没开，t > total 是到站开门。"""
    tt = min(max(t, 0), D["total"])
    o, g, v, mx, near = outside(a, b, tt, lang); way = heading(a, b); late = D["right" if way > 0 else "left"]["late"] / D["speed"]
    op = 1 - ss(-.70, -.15, t) if t < 0 else ss(D["total"] + .2, D["total"] + .75, t)
    w = round(16 * op); lv = pic("leaves")
    for i in range(4): over(o, lv[:, i * 18:i * 18 + 18], (34, 328)[i // 2] + (18 + w if i % 2 else -w), 132)
    over(o, pic("car_open")); over(o, pic("glass_open"))
    wet = (1 - mx if a == "law" else 0) + (mx if b == "law" else 0)
    if wet > .05:
        n = 0
        for x0, x1 in WINS:
            door = x1 - x0 < 13
            if door and op > 0: continue
            by, bh = (142, 34) if door else (139, 28)
            for i in range(2 if door else 6):
                n += 1
                if dice(n, 6) > wet: continue
                y = (dice(n, 7) * 50 + t * (9 + 16 * dice(n, 8))) % 50 - 8; lean = .15 + 1.1 * v * way; x = dice(n, 9) * (x1 - x0 + 26) - (0 if way > 0 else 20) - y * lean; ln = 3 + int(5 * dice(n, 10))
                for j in range(ln):
                    px, py = round(x - j * lean), round(y + j); al = .55 if j == ln - 1 else .24
                    if 0 <= px < x1 - x0 and 0 <= py < bh: o[by + py, x0 + px] = o[by + py, x0 + px] * (1 - al) + np.array((184, 214, 201)) * al
    sw = pic("sweep"); take = sw[..., 0] / 255.0; take = take * (np.arange(270) > 0)[:, None]; gate = sw[0, :, 1] / 255.0
    ys, xs = np.mgrid[:270, :480]; s = np.zeros((270, 480))
    for lx, p, _ in near:
        sl = .28 + (ys - 227) * .012; th = np.clip((xs + sl * lx) / (1 + sl), 0, 479).astype(int)
        s += np.clip(1 - abs(xs - lx) / 150, 0, 1) * np.where(ys >= 227, gate[th], 1) * p
    s = np.floor(np.clip(s, 0, 1) * 5 + .5) / 5
    if near: o += (np.array(near[0][2]) * (s * take)[..., None]) * .62
    clock = max(0, tt - 1) if v > .02 else 0
    f = way * int(clock * 10) % 16; over(o, bend(pic("art/home_train/straps.png")[:, f * 480:f * 480 + 480], ((0, 0), (5, 1), (9, 2)), pull(tt, way)), 0, 127)
    riders(o, a, b, near, clock, t)
    if seat: hero(o, seat, 205, True, t=t)
    elif hx: hero(o, hx, 228, left=left)
    for s0, d, k in ((4.10, .06, .34), (4.24, .05, .22), (4.38, .12, .40), (8.70, .05, .20)):
        if s0 + late <= t < s0 + late + d: o[110:259] = o[110:259] * (1 - k)
    if ui and g > D["dark"][1] - 60 and t < D["total"] - 3.2:
        s = ("Next stop: %s", "下一站  %s", "Prochain arrêt : %s")[lang] % NAMES[b][lang]; w = int(FONT.getlength(s)) + 20; x = 240 - w // 2
        o[12:34, x:x + w] = o[12:34, x:x + w] * .08 + np.array((16, 25, 31)) * .92; text(o, s, x, 15, w, "#ffe1a2", 1)
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- 售票机界面，照 panel.gd

def panel(frm, pick=None, run=-1.0, lang=1, money=300, owe=False, owed=False, glow=9999, before=None, held=None, beat=.8):
    """pick=None 是刚打开没选；held 是手里那张票去哪。"""
    N, W = art.NODES, art.WAYS; order = ["terminal", "central", "visit", "law"]
    cost = {frozenset(k): v for k, v in ((("central", "terminal"), 30), (("law", "terminal"), 40), (("terminal", "visit"), 100), (("central", "law"), 90), (("central", "visit"), 100), (("law", "visit"), 100))}
    price = lambda n: cost[frozenset((frm, n))]
    cash = lambda n: f"{n} 元" if lang == 1 else str(n)
    o = np.zeros((270, 480, 3)); over(o, pic("panel"))
    text(o, ("Oscar Metro", "奥斯卡地铁", "Métro Oscar")[lang], 150, 18, 180, "#f0cf94", 1)
    def line(to):
        pts = W.get(f"{frm}-{to}") or W[f"{to}-{frm}"][::-1]; way = []
        for (a, b), (c, d) in zip(pts, pts[1:]):
            n = int(max(abs(c - a), abs(d - b))); way += [(round(a + (c - a) * j / n), round(b + (d - b) * j / n)) for j in range(n)]
        return way
    can = [n for n in order if n not in (frm, "terminal")]; way = line(pick) if pick else []
    far = min(int(glow), len(way))
    def r(x, y, w, h, c): o[y:y + h, x:x + w] = hexc(c)
    for x, y in way[:far]: r(x - 1, y - 1, 3, 3, "#a8622c")
    for x, y in way[:far]: r(x, y, 1, 1, "#f4bd6a")
    for i in range(14, len(way) - 12, 11):
        if i < far:
            x, y = way[i]; r(x - 2, y - 1, 5, 3, "#d98f45"); r(x - 1, y - 2, 3, 5, "#d98f45"); r(x - 1, y - 1, 3, 3, "#fff0c4" if far - i < 26 else "#ffd58c")
    if not pick:
        for x, y in sum((line(n) for n in can), []): k = .35 + .5 * beat; o[y, x] = o[y, x] * (1 - k) + np.array((230, 153, 74)) * k
    LB = {"terminal": (230, 76, 178, 300), "central": (168, 131, 90, 246), "visit": (78, 179, 35, 210), "law": (258, 179, 120, 300)}
    for i, n in enumerate(order):
        st = 1 if n == frm else 3 if n == "terminal" else 2 if n == pick and far >= len(way) else 0
        def medal(st, mul=(1, 1, 1)):
            c = pic("medals")[i * 25:i * 25 + 25, st * 25:st * 25 + 25].copy(); c[..., :3] = c[..., :3] * np.array(mul); over(o, c, N[n][0] - 12, N[n][1] - 12)
        amber = n in can and st == 0 and run < 0
        if amber and not pick:
            for rad, k in ((17, .07 + .10 * beat), (14, .12 + .20 * beat)):
                m = (np.hypot(*(np.mgrid[:270, :480] - np.array((N[n][1], N[n][0]))[:, None, None])) <= rad)[..., None] * k; o[:] = o * (1 - m) + np.array((242, 158, 71)) * m
        medal(st)
        if amber: k = .72 + .28 * beat; medal(2, (k, k * .82, k * .56))
        tag = ("You are here", "你在这里", "Vous êtes ici")[lang] if n == frm and n != "central" else "" if n not in can else ("paid", "已买", "payé")[lang] if n == held else cash(price(n))
        name = NAMES[n][lang]; wide = FONT.getlength(name) + (6 + FONT.getlength(tag) if tag else 0); c, y, a, b = LB[n]
        x = a if n == "terminal" else round(min(max(c - wide / 2, a), max(a, b - wide)))
        text(o, name, x, y, wide, "#ecdcbc" if n == pick else "#a9bccb" if n == frm else "#8c7a70" if st == 3 else "#f0cf94")
        if tag: text(o, tag, x, y, wide, "#ecdcbc" if n == pick else "#a9bccb" if n == frm else "#c9a981", 2)
        if st == 3: text(o, ("Out of service", "暂停服务", "Hors service")[lang], x, y + 14, 120, "#8a4f4a")
    im = Image.new("L", (480, 270)); x, y = N[frm]; ImageDraw.Draw(im).ellipse((x - 14, y - 14, x + 14, y + 14), outline=255); k = (np.asarray(im) > 0)[..., None] * .7; o[:] = o * (1 - k) + np.array((184, 214, 235)) * k
    if frm == "central": text(o, ("You are here", "你在这里", "Vous êtes ici")[lang], 118, 145, 100, "#a9bccb", 1)
    lx, ly, lw, lh = art.LCD; text(o, NAMES[pick][lang] if pick else ("Where to?", "选择目的地", "Où allez-vous ?")[lang], lx + 4, ly + 3, lw - 8, "#f0cf94", 1)
    short = owe and run < 0
    after = money; before = money if before is None else before
    left = after if run < 0 else before + (after - before) * ss(.55, .95, run)
    due = price(pick) - (price(held) if held else 0) if pick else 0; fare = (("Fare", "票价", "Tarif"), cash(due) if pick else "—")
    if held and pick == held: fare = (("Ticket", "车票", "Billet"), ("In hand", "已买好", "En main")[lang])
    elif held: fare = (("Refund", "退回", "Remboursé") if due < 0 else ("Top-up", "补差价", "Supplément"), cash(abs(due)))
    for i, (n, v, c) in enumerate(((*fare, "#ff8a6b" if short else "#ecdcbc"), (("Balance", "余额", "Solde"), cash(round(left)), "#ff8a6b" if short or left < 0 else "#ecdcbc"))):
        text(o, n[lang], lx + 7, ly + 22 * (i + 1) + 3, lw - 14, "#8c7a70"); text(o, v, lx + 7, ly + 22 * (i + 1) + 3, lw - 14, c, 2)
    f = int(max(0, run - .52) * 20) % 12 if run > .52 else 0
    over(o, pic("gears")[:, f * 55:f * 55 + 55], art.WHEEL[0] - 27, art.WHEEL[1] - 27)
    kx, ky, kw, kh = art.KEY; st = 1 if 0 <= run < .30 else 2 if run >= .30 or not pick else 0; over(o, pic("key")[:, st * kw:st * kw + kw], kx, ky)
    text(o, (("Ride now, pay later", "先坐后付", "Payer plus tard") if short else ("Done", "拿好了", "C’est bon") if held and pick == held else ("Swap ticket", "换票", "Échanger") if held else ("Buy", "买票", "Acheter"))[lang], kx + 4, ky + (7 if st == 1 else 4), kw - 8, "#8c7a70" if st == 2 else "#ff8a6b" if short else "#f0cf94", 1)
    if run >= 2: text(o, ("E  Take ticket", "E  收好车票", "E  Prendre le billet")[lang], 290, 239, 166, "#f0cf94", 1)
    elif run >= 0: text(o, ("E  Hurry up", "E  快一点", "E  Accélérer")[lang], 290, 239, 166, "#8c7a70", 1)
    else: text(o, ("←↑↓→  Stop", "←↑↓→  选站", "←↑↓→  Arrêt")[lang], 290, 239, 166, "#c9a981"); text(o, ("Esc  Leave", "Esc  离开", "Esc  Sortir")[lang], 290, 239, 166, "#c9a981", 2)
    if .18 <= run <= .60 and not owed:
        q = (run - .18) / .42; c = pic("coin")
        if q < .72:
            u = q / .72; over(o, c[:, int(u * 11) % 8 * 17:][:, :17], round(492 + (434 - 492) * u) - 8, round(280 + (148 - 280) * u - np.sin(u * np.pi) * 46) - 8)
        else:
            cut = round(17 * (q - .72) / .28); over(o, c[cut:, 68:85], 426, 140)
    if run >= .98:
        tk = pic("ticket_owed" if owed else "ticket").copy(); im = np.zeros((58, 150, 3)); im[:] = tk[..., :3]
        full = np.zeros((270, 480, 3)); full[:58, :150] = im
        text(full, ("Oscar Metro", "奥斯卡地铁", "Métro Oscar")[lang], 4, 1, 142, "#ecdcbc", 1); text(full, NAMES[frm][lang], 5, 20, 105, "#4a2a20"); text(full, NAMES[pick][lang], 5, 36, 105, "#4a2a20"); text(full, cash(price(pick)).replace(" ", ""), 112, 20, 34, "#8e2f2a" if owed else "#4a2a20", 1)
        tk[..., :3] = full[:58, :150]; q = min(1, (run - .98) / .57) * 4; sh = 1 if q >= 4 else (int(q) + ss(0, .7, q % 1)) / 4
        y = art.TRAY[1] + 9 - 47 * (1 - sh); lift = ss(1.60, 2.0, run)
        if lift <= 0:
            cut = int(max(0, art.TRAY[1] + 7 - round(y))); over(o, tk[cut:], 93, round(y) + cut); over(o, pic("panel_lip"))
        else:
            over(o, pic("panel_lip")); o *= 1 - .5 * lift; x, y = round(93 + (165 - 93) * lift), round(y + (101 - y) * lift)
            o[y + 5:y + 61, x + 4:x + 149] *= .5; over(o, tk, x, y)
    else: over(o, pic("panel_lip"))
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


def grid(ims, cols, k=2, pad=6, bg=(18, 12, 16)):
    w, h = ims[0].size; rows = -(-len(ims) // cols)
    s = Image.new("RGB", (cols * w * k + pad * (cols + 1), rows * h * k + pad * (rows + 1)), bg)
    for i, im in enumerate(ims): s.paste(im.resize((w * k, h * k), 0), (pad + i % cols * (w * k + pad), pad + i // cols * (h * k + pad)))
    return s


TIMES = (1.5, 4.0, 7.4, 11.2)                # 离站、隧道、中途、进站
LINES = (("central", "visit"), ("visit", "law"), ("law", "central"))


def sheet(path=None):
    ims = []
    for a, b in LINES:
        seat = 310 if "law" in (a, b) else 310
        ims += [frame(a, b, TIMES[0], hx=150 if 0 else 330, left=False), frame(a, b, TIMES[1], seat=seat), frame(a, b, TIMES[2], seat=seat), frame(a, b, TIMES[3], hx=346)]
    grid(ims, 4, 2).save(path or DOC / "车厢_窗外.png")


MOMENTS = (1.95, 5.4, 7.7, 11.3, 12.6)       # 离站、出隧道、中途、进站、停稳


def both():
    """同一段路的去和回，上下并排：上面往右坐，下面往左坐。往左开晚一点进出隧道，前三格也晚一点取。"""
    ims = []
    for a, b in (("central", "law"), ("visit", "central"), ("visit", "law")):
        for x, y in ((a, b), (b, a)):
            late = D["right" if heading(x, y) > 0 else "left"]["late"] / D["speed"]
            ims += [frame(x, y, t + (late if i < 3 else 0), hx=330 if i == 0 else 346 if i > 2 else None, seat=310 if i in (1, 2) else None) for i, t in enumerate(MOMENTS)]
    grid(ims, 5, 2).save(DOC / "车窗外_去和回.png")


def machine():
    """上排：站台上的机器（没人、有人走近、出票）和门边的读卡器（没票、有票、打孔）；下面是整屏界面。"""
    o, *_ = outside("central", "law", 0)
    k, r = pic("kiosk"), pic("reader")
    for i, f in enumerate((0, 4, 12)): over(o, k[:, f * 52:f * 52 + 52], 14 + i * 82, 141)
    hero(o, 288, 219)
    for i, f in enumerate((0, 1, 4)): over(o, r[:, f * 16:f * 16 + 16], 344 + i * 40, 174)
    s = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).crop((0, 128, 480, 228)).resize((1920, 400), 0)
    # 刚打开、选中一站；钱不够、换票；从法务部、从探监区打开；出票、收票
    p = [panel("central"), panel("central", "law"), panel("central", "visit", money=20, owe=True), panel("central", "visit", money=210, held="law"), panel("law"), panel("visit")]
    p += [panel("central", "law", 1.36, money=210, before=300), panel("central", "law", 2.1, money=210, before=300)]
    g = grid(p, 2, 2); out = Image.new("RGB", (g.width, g.height + 406), (18, 12, 16)); out.paste(s, (6, 6)); out.paste(g, (0, 406)); out.save(DOC / "售票机.png")
    p = [panel("central", lang=2), panel("visit", "law", lang=2), panel("law", lang=2), panel("law", "central", lang=2, money=20, owe=True), panel("visit", "central", lang=2, money=200, held="law"), panel("central", "visit", lang=0)]
    grid(p, 2, 2).save(DOC / "售票机_法文.png")


def names():
    """站名改了以后，三种语言各看一遍：线路图、站台和车里的站牌、法务街两个地铁口的门头。每行中、英、法。"""
    import oscar_law_gate as gate
    T = D["total"]; zh_en_fr = (1, 0, 2); py = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    grid([panel(f, p, lang=q) for f, p in (("central", "law"), ("law", None), ("visit", "central")) for q in zh_en_fr], 3, 2).save(DOC / "改名_线路图.png")
    ims = [frame(a, b, t, lang=q, hx=346) for a, b, t in (("visit", "central", 7.7), ("visit", "central", T), ("central", "law", 7.7), ("central", "law", T)) for q in zh_en_fr]
    grid(ims, 3, 2).save(DOC / "改名_站牌.png")
    grid([py(gate.street(c, mode="new", lang=q)) for c in (0, 960) for q in zh_en_fr], 3, 2).save(DOC / "改名_法务街门头.png")


KIOSKS = (264, 1194)                          # 法务部两台售票机、两个读卡器站在哪：和 oscar_law.gd 一样
READERS = (36, 1426)


def street(cam, hx, left=False, lawyer=None, glow=False, hy=228, inside=False, clear=False):
    """法务部的一屏，cam = 镜头左沿。人群按 city_crowd.gd 的疏密摆一个定格，灯锥、湿地倒影照 city_test.tscn 和 city_wet.gdshader。雨只画主街那层。"""
    o = np.zeros((310, 480, 3)); C = "art/city/"
    def lay(n, k, y=0):
        s = np.roll(pic(C + n + ".png"), -round(cam * k), 1)[:, :480]; h = min(310 - y, s.shape[0])
        q = s[:h, :, 3:] / 255.0; o[y:y + h] = o[y:y + h] * (1 - q) + s[:h, :, :3] * q
    def put(s, x, y):
        x = round(x - cam); y = round(y); a, b = max(0, x), min(480, x + s.shape[1]); c, d = max(0, y), min(310, y + s.shape[0])
        if a < b and c < d:
            q = s[c - y:d - y, a - x:b - x]; k = q[..., 3:] / 255.0; o[c:d, a:b] = o[c:d, a:b] * (1 - k) + q[..., :3] * k
    def crowd(n, w, h, feet, way, num, seed, lo, hi, rim):
        r = np.random.default_rng(seed); t = pic(f"{C}hood_{n}.png"); x0 = r.uniform(0, 960)
        for i in range(num):
            x = (x0 + (i + r.uniform(-.08, .08)) * 960 / num) % 960 + 960 * (cam // 960); f, k = r.integers(0, 8), r.integers(0, 10)
            cell = t[k * h:k * h + h, f * w:f * w + w]; cell = cell if way > 0 else cell[:, ::-1]; g = cell[..., :1].astype(float)
            lo_, hi_, rm = (np.array(q) * 255 for q in (lo, hi, rim)); c = np.where(g > 248, rm, np.where(g > 190, (hi_ + rm) / 2, lo_ + (hi_ - lo_) * np.clip((g - 30) / 146, 0, 1)))
            for dx in (-960, 0, 960): put(np.dstack([c, cell[..., 3]]), x + dx - w / 2, feet - h + 1)
    for n, k in (("sky", 0), ("ridge", .06), ("far", .18), ("midfar", .38), ("mid", .62), ("main", 1)): lay(n, k)
    crowd(90, 66, 90, 223, -1, 16, 11, (.012, .02, .024), (.169, .18, .192), (.294, .302, .318)); crowd(100, 72, 100, 226, 1, 12, 14, (0, .004, .004), (.212, .22, .235), (.447, .459, .475))
    L = "planets/art/oscar/law/"
    for gx, name in ((92, "法务街地铁"), (1370, "法务街地铁")):
        way = 1 if gx > 720 else -1; put(pic(L + "gate_room.png")[:, ::way], gx - 68, 59)
        if inside and abs(hx - gx) < 80:
            v = np.zeros((270, 480, 3)); v[:] = o[:270]; hero(v, hx - cam, hy, left=left, floor=hy, mul=(.6, .63, .6)); o[:270] = v
        put(pic(L + "gate_front.png")[:, ::way], gx - 68, 59); q = np.zeros((270, 480, 3)); text(q, name, 0, 0, 90, "#e8c694", 1); m = (q.sum(-1) > 0)[:20, :90]
        put(np.dstack([np.where(m[..., None], np.array(hexc("#e8c694")), 0), m * 255]), gx - 45, 79)
    slip = np.zeros((18, 16, 4)); slip[:] = (196, 218, 213, 255); slip[2:4, 2:14, :3] = (100, 144, 152); slip[6, 3:13, :3] = slip[9, 3:10, :3] = (70, 114, 123)
    for x in READERS: put(pic("reader_law")[:, 16 * bool(glow):16 * bool(glow) + 16], x - 8, 156)
    if not clear: crowd(110, 79, 110, 228, -1, 3, 12, (0, 0, .004), (.094, .106, .118), (.271, .282, .294))
    put(pic(L + "dispenser.png"), 1257, 157); put(slip, 1266, 187)
    for x in KIOSKS:
        f = 5 if glow and abs(hx - x) < 80 else 1; put(pic("kiosk_law")[:, f * 52:f * 52 + 52], x - 26, 150)
    if lawyer:
        t = pic(C + "hood_100.png")[:100, :72, :][:, ::-1]; g = t[..., :1].astype(float); lo, hi, rm = (np.array(hexc(q), float) for q in ("#101621", "#445062", "#97b5bc"))
        put(np.dstack([np.where(g > 248, rm, np.where(g > 190, (hi + rm) / 2, lo + (hi - lo) * np.clip((g - 30) / 146, 0, 1))), t[..., 3]]), lawyer - 36, 128); put(pic(L + "file.png"), lawyer - 29, 165)
    yy, xx = np.mgrid[:310, :480]
    for i in range(-1, 8):                                             # 路灯：光锥、灯头的晕、地上的一滩
        x = 130.5 + 240 * i - cam
        if -80 < x < 560:
            w = 3.5 + 35.5 * np.clip((yy - 118) / 110, 0, 1); al = np.where((yy >= 118) & (yy < 228) & (abs(xx - x) < w), .22 * np.clip(1 - (yy - 118) / 110, 0, 1), 0); o += np.array((199, 219, 230)) * al[..., None]
    v = np.zeros((270, 480, 3)); v[:] = o[:270]; near = min(abs((hx - 130) % 240), 240 - abs((hx - 130) % 240)); k = min(1, max(0, 1 - np.hypot(near, 38) / 76) * 2)
    if not inside: hero(v, hx - cam, 228, left=left, mul=tuple(np.array((.50, .55, .55)) + .22 * k)); o[:270] = v
    r = np.random.default_rng(5)
    for _ in range(260):
        x, y, n = int(r.integers(0, 480)), int(r.integers(0, 219)), int(r.integers(6, 10)); d = min(abs((x + cam - 130) % 240), 240 - abs((x + cam - 130) % 240)); a = .62 if y > 118 and d < 3.5 + (y - 118) * .32 else .2
        o[y:y + n, x] = o[y:y + n, x] * (1 - a) + np.array((163, 178, 186)) * a
    o = np.clip(o, 0, 255)[40:]; src = o.copy(); g0 = 188
    for y in range(193, 270):                                          # 湿地：脚底翻下去的倒影，越远越暗，亮的拉成竖条
        d = y - g0; dep = min(1, (d - 1) / (270 - g0 - 2)); off = int(np.floor(np.sin(d // 2 * 1.9) * 1.2 * (.2 + .8 * dep) + .5)); sy = int(max(0, np.floor(g0 + 1 - d * (1 + .0125 * d) + .5)))
        tint = np.array((.78, .86, .97)); k = .4 + (.18 - .4) * dep; row = np.roll(src[sy], -off, 0); acc = np.zeros((480, 3))
        for q in (150, 112, 88, 62, 38, 24):
            c = np.roll(src[max(0, g0 - q)], -off, 0); u = np.clip((c @ np.array([.3, .59, .11]) / 255 - .4) / .22, 0, 1); acc = np.maximum(acc, c * (u * u * (3 - 2 * u))[:, None])
        o[y] = src[y] * (1 + (.55 - 1) * k / .4) + row * tint * k + np.minimum(acc * tint * .95 * (1 - dep * .35), 41)
    for i in range(-1, 8):
        for n, x, y in (("glow_halo", 131 + 240 * i, 77), ("glow_pool", 131 + 240 * i, 198)):
            t = pic(f"{C}{n}.png"); x0, y0 = round(x - cam - t.shape[1] / 2), round(y - t.shape[0] / 2); a, b = max(0, x0), min(480, x0 + t.shape[1]); c, d = max(0, y0), min(270, y0 + t.shape[0])
            if a < b and c < d: q = t[c - y0:d - y0, a - x0:b - x0].astype(float); o[c:d, a:b] += q[..., :3] * q[..., 3:] / 255
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


def law():
    """法务部：上两行是东口、西口；第三行走台阶的几格；最下面是两个口的近景和机器。"""
    E_ = 1370
    ims = [street(960, E_ - 6, True, 1090), street(960, 1140, False, 1010, True), street(0, 318, True, 372), street(0, 330, True, 192, True)]
    g = grid(ims, 2, 2)
    # 进站：地面 → 两级 → 平台 → 转身 → 拐角；出站是同一条路倒着走
    path = [(12, 228, True), (6, 218, True), (0, 208, True), (-6, 194, True), (8, 194, False), (28, 194, False)]
    walk = [street(960, E_ + d, le, None, False, y, True, True).crop((330, 14, 480, 204)) for d, y, le in path]
    near = [street(960, 1100, False, None, True, clear=True).crop((172, 14, 480, 204)), street(0, 400, True, None, True, clear=True).crop((0, 14, 308, 204))]
    gap = 6; w3 = g.width; out = Image.new("RGB", (w3, g.height + 386 + 576), (18, 12, 16)); out.paste(g, (0, 0)); y = g.height
    for i, q in enumerate(walk): out.paste(q.resize((300, 380), 0), (gap + i * (300 + gap), y))
    y += 386
    for i, q in enumerate(near): out.paste(q.resize((924, 570), 0), (gap + i * (924 + gap), y))
    out.save(DOC / "法务部_售票机.png")


def gif(a="visit", b="central", name="窗外_预览"):
    fr = []; n = 12
    for i in range(int((D["total"] + 2.3) * n)):
        t = -1.0 + i / n
        hx = seat = None
        if t < .4: hx = 60 + max(0, min(24, (t + 1) * 60))
        elif t < 3.0: hx = min(300, 84 + (t - .4) * 84)
        elif t < D["total"] + .5: seat = 310
        else: hx = min(346, 312 + (t - D["total"] - .5) * 60)
        fr.append(frame(a, b, t, hx=hx, seat=seat).quantize(200, dither=Image.Dither.NONE))
    fr[0].save(DOC / f"{name}.gif", save_all=True, append_images=fr[1:], duration=round(1000 / n), loop=0)


if __name__ == "__main__":
    DOC.mkdir(parents=True, exist_ok=True); todo = sys.argv[1:] or ["sheet", "both", "panel", "gif", "thumb", "law"]
    if "sheet" in todo: sheet()
    if "both" in todo: both()
    if "panel" in todo: machine()
    if "names" in todo: names()
    if "gif" in todo: gif(); gif("law", "central", "窗外_预览_往左")
    if "law" in todo: law()
    if "thumb" in todo: frame("visit", "central", 7.4, seat=310, ui=False).save(ROOT / "art/dev_warp/home__oscar_metro.png")
