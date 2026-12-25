#!/usr/bin/env python3
"""飞碟的长相和压迫感，不开 Godot 拼动图。算法和 scripts/drone.gd、drone_air.gdshader、drone_beam.gdshader 一样，数都读 data/drone.json 和 data/drone_look.json，改一边要改另一边。
  python3 -B tools/drone_look.py 底图文件夹 镜头x 镜头y 她站的x 出.gif [从第几秒 到第几秒] [--帧 秒] [--集市]
--集市：飞碟平时不去，借集市主街的屋檐和棚子看影子、灯落在高低不平的东西上对不对。跑完打印哪一帧发生什么。
底图文件夹里：back.png（世界，不带最前面那层）、front0…6.png（最前面那层的七格）。先出底图：python3 -B tools/drone_look.py --底图 文件夹 镜头x 镜头y
--傍晚：底图和飞碟都照傍晚乘颜色（底图也要带 --傍晚 出）。--她 图.png：没变的时候用这张站着的图。--抓 秒：抓住以后第几秒（0～0.35 罩住，到 1.1 提起来），只出一格。
用过的两屏：赶集路 镜头 4666 190、她 4866、0.3～16.6 秒；集市主街 镜头 6700 90、她 6866、1.2～17.6 秒、--集市。"""
import json, math, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[1]
D = json.loads((R / "data/drone.json").read_text())["drone"]; L = json.loads((R / "data/drone_look.json").read_text())
AT = {"sand_ganji": (4040, 40), "sand_ji_s1": (5240, -292)}
SHOP = "--集市" in sys.argv
DUSK = "--傍晚" in sys.argv; GOT = float(sys.argv[sys.argv.index("--抓") + 1]) if "--抓" in sys.argv else None; HER = sys.argv[sys.argv.index("--她") + 1] if "--她" in sys.argv else None
INK = np.array(json.loads((R / "data/air_new.json").read_text())["时段"]["evening"]["亮"], float) if DUSK else np.ones(3)      # 傍晚机身乘什么，眼睛不乘
if SHOP: D.update({"from": 6240, "to": 7500, "lens_y": 142, "cover": []}); AT = {"sand_ji_s1": (5240, -292), "sand_ji_s2": (6670, -292)}
WALKS, DECKS = [], []
for b, (ox, oy) in AT.items():
    for p in json.loads((R / f"art/areas/{b}/walk.json").read_text())["paths"]:
        q = [(x + ox, y + oy) for x, y in p["points"]]
        if p["kind"] == "walk" and not p.get("house") and (270 if SHOP else 300) < q[0][1] < 480: WALKS.append(q)
        if SHOP and p["kind"] == "platform" and D["lens_y"] < q[0][1] < 300: DECKS.append(q)
        for c in D["cover"]:
            if p["kind"] == "platform" and q[0][0] <= (c["x0"] + c["x1"]) / 2 <= q[-1][0] and q[0][1] < c["feet_below"]: DECKS.append(q)
WALKS.sort(); LINE = sorted({p for q in WALKS for p in q})
floor = lambda x: float(np.interp(x, *zip(*LINE)))
deck = lambda x: next((float(np.interp(x, *zip(*q))) for q in DECKS if q[0][0] <= x <= q[-1][0]), None)
smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
fr = lambda v: v - np.floor(v)
h = lambda n: float(fr(math.sin(n * 12.9898) * 43758.5453))
rgb = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
C = {k: rgb(v) for k, v in L["色"].items()}
XX, YY = np.meshgrid(np.arange(480) + .5, np.arange(270) + .5)


def where(t):
    """第 t 秒飞到哪、朝哪。两头慢慢停、慢慢起步，和 drone.gd 的 where 一样"""
    leg = (D["to"] - D["from"]) / D["speed"] + L["起停"]; T = 2 * (leg + D["hold"]); t %= T
    west = t < leg + D["hold"]; u = min((t if west else t - leg - D["hold"]) / leg, 1); e = L["起停"] / leg
    s = lambda v: v * v / (2 * e) if v < e else v - e / 2
    k = s(u) / (1 - e) if u < e else (u - e / 2) / (1 - e) if u <= 1 - e else 1 - (1 - u) ** 2 / (2 * e) / (1 - e)
    return (D["to"] + (D["from"] - D["to"]) * k if west else D["from"] + (D["to"] - D["from"]) * k), -1 if west else 1


def pace(d):
    """她变好了，灯到她身上就慢下来，正中的时候几乎停住。和 drone.gd 的 _dwell 一样"""
    g = L["盯"]["停灯"]; return g[0] + (1 - g[0]) * float(smooth(g[1], g[2], abs(d)))


def drag(s):
    """机身比灯照的地方超前多少。s：灯过了她多远，没到是负的。先赶上来，在她头上停住（灯从她身上扫过去，它不动），赖着，再追上去"""
    g = L["盯"]; a, b, c, e = g["领"], g["停"], g["赖"], g["还"]
    if s < -b: return a * float(smooth(-g["从"], -b, s))
    if s < b: return a - (s + b) * a / b
    if s < c: return -a - (g["拖"] - a) * (s - b) / (c - b)
    return -g["拖"] * (1 - float(smooth(c, e, s)))


def sunk(d): g = L["沉"]; return g["低"] + (g["高"] - g["低"]) * float(smooth(*g["几远"], abs(d)))
def press(d): return float(1 - smooth(L["最重"], D["warn"], abs(d)))


def rect(a, x, y, w, hh, c, k=1.0):
    x0, y0, x1, y1 = max(int(x), 0), max(int(y), 0), min(int(x + w), 480), min(int(y + hh), 270)
    if x1 > x0 and y1 > y0: a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - k) + np.array(c, float) * k


def lattice(ix, iy): return fr(np.sin(ix * 12.9898 + iy * 78.233) * 43758.5453)
def murk(x, y):
    """灰在光里翻：两层慢慢往上走的软噪声，0～1"""
    ix, iy = np.floor(x), np.floor(y); u, v = x - ix, y - iy; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (lattice(ix, iy) * (1 - u) + lattice(ix + 1, iy) * u) * (1 - v) + (lattice(ix, iy + 1) * (1 - u) + lattice(ix + 1, iy + 1) * u) * v
def steps(v, n):
    """分成 n 档。不用点子过渡：档的边让灰的噪声去弄毛"""
    return np.floor(np.clip(v, 0, 1) * n + .5) / n


def shade(c, cx, cy, dx, way, k, here, t):
    """先压过来的大影子：一大块软的暗，前沿毛毛的，贴着地面高低走，爬上地上的货包、罐子，不盖天。比机身早一秒半。返回每个像素乘多少"""
    s = L["大影"]; x, y = XX + cx, YY + cy; f = np.array([floor(cx + i + .5) for i in range(480)])[None]; top = np.array([deck(cx + i + .5) or 0 for i in range(480)])[None]
    u = (x - dx) * way; r = np.where(u > 0, s["前"], s["后"]); n = murk(x / 34 + t * .2, y / 13) * .7 + murk(x / 9, y / 5 + t * .3) * .3
    e = 1 - smooth(-s["边"], 0, np.abs(u) - r + (n - .5) * 60); lum = c @ np.array([.3, .59, .11])
    up = smooth(-s["高"], -s["高"] * .4, y - f) * (1 - smooth(.6, .76, lum)); low = 1 - smooth(.25, 1, (y - f) / s["厚"]); on = np.where(y >= f, low, up)
    on = np.maximum(on, (top > 0) & (y > top - 1) & (y < top + 7)); m = steps(e * on * float(smooth(0, s["几成到位"], k)), 10) * (1 - (1 - s["天暗了留"]) * here)
    return 1 - (1 - np.array(s["乘"])) * m[..., None]


def throw(a, pic, foot, dx, k):
    """东西的长影子：倒着铺在地上，背着飞碟的灯歪过去"""
    s = L["长影"]
    if k <= 0: return
    p = np.array(pic); hh, w = p.shape[:2]; st = s["长"][0] + (s["长"][1] - s["长"][0]) * k; sh = float(np.clip((foot[0] - dx) / 150, -1, 1)) * s["歪"] * k
    for j in range(round(hh * st)):
        row = p[hh - 1 - min(int(j / st), hh - 1), :, 3] > 127; x0 = foot[0] - w / 2 + sh * j; y = foot[1] + 1 + j
        for i in np.nonzero(row)[0]:
            x = int(x0 + i)
            if 0 <= x < 480 and 0 <= y < 270: a[int(y), x] = a[int(y), x] * (1 - s["深"] * k) + np.array(C["影"]) * s["深"] * k


def beam_mask(cx, cy, dx, t, hx, ly):
    """光柱里几成亮、照在地上（和棚顶上）的那一摊几成亮。灯口最亮最实，越往下越散，边上化成一粒粒往上飘的灰；碰到顶就停，板桥底下只从板缝漏几道。
    dx 灯照在地上哪儿，hx、ly 灯口在哪儿：机身停住的时候，光柱是斜的"""
    g = L["灯"]; bottom = D["light_w"] / 2; top = D["light_top"] / 2; x, y = XX + cx, YY + cy
    f = np.array([floor(cx + i + .5) for i in range(480)])[None]; dk = np.array([deck(cx + i + .5) or 0 for i in range(480)])[None]
    tall = floor(dx) - ly; raw = (y - ly) / tall; drop = np.clip(raw, 0, 2); wide = top + (bottom - top) * drop; mid = hx + (dx - hx) * np.clip(raw, 0, 1.2); u = np.abs(x - mid) / wide
    n = murk((x - mid) / 15 + t * .25, y / 9 - t * .9) * .65 + murk((x - mid) / 6 - t * .4, y / 5 - t * 1.5) * .35; low = np.clip(drop, 0, 1)
    px, py = np.floor(x), np.floor(y + math.floor(t * 9)); grain = lattice(np.mod(px, 289), np.mod(py, 289))
    e = 1 - smooth(g["芯"][0] + (g["芯"][1] - g["芯"][0]) * low, 1, u + (n - .5) * .3); e = np.clip(e + (grain - .5) * g["粒"] * 4 * e * (1 - e) * (.35 + .65 * low), 0, 1)
    m = e * (1 + (g["底"] - 1) * low ** .7) * (1 - g["灰"] / 2 + g["灰"] * n) * (y > ly) * (1 - .5 * smooth(-32, -18, y - np.where(dk > 0, dk, f)))
    k = (np.maximum(dk, ly + 1) - ly) / tall; ray = hx + (dx - hx) * k + (x - mid) / np.maximum(wide, 1) * (top + (bottom - top) * k); hit = np.where(dk > 0, dk, f)      # 这一点的光是从板上哪儿漏下来的
    slit = (dk > 0) & (y > dk + 7) & (y <= f + 2) & (u < .92) & (np.mod(ray, g["板宽"]) < 1.6) & (not SHOP)
    near = np.array([[deck(cx + i + .5 + o) or floor(cx + i + .5 + o) for i in range(480)] for o in range(-12, 13, 4)])[:, None]; clear = np.mean(y[None] <= near + 8, 0); m = m * np.clip(clear + (grain - .5) * 2 * clear * (1 - clear), 0, 1)      # 顶和墙的边外头虚着暗下去
    m = np.where(slit, g["缝"] * (1 - u * .6), np.where(y <= hit + 2, m, 0))
    q = np.abs(x - dx) / bottom; deep = g["地厚"] * np.sqrt(np.clip(1 - q * q, 0, 1)); v = (y - f - 1) / np.maximum(deep, .01)
    open_ = np.mean([np.array([deck(cx + i + .5 + o) is None for i in range(480)]) for o in (-12, -6, 0, 6, 12)], 0)[None]      # 顶的边上虚着暗下去，不是一刀切
    pool = np.where((v > 0) & (v < 1), (1 - v * .75) * (1 - smooth(.4, 1, q)) * open_, 0)
    up = (y > dk - 1) & (y < dk + 4) & (dk > 0) & (u < 1); pool = np.where(up, (1 - smooth(.4, 1, u)) * (1 - (y - dk) * .2), pool)
    return steps(m, 14), steps(pool, 7), (grain > .985) & (m > .08)


def lamp(a, cx, cy, dx, t, hx, ly):
    """本来亮的地方少加一点，照到的东西才看得清颜色和暗面"""
    m, pool, mote = beam_mask(cx, cy, dx, t, hx, ly); g = L["灯"]; a *= 1 - m[..., None] * g["盖"]
    a += m[..., None] * np.array(g["加"], float) + pool[..., None] * np.array(g["地"], float) + (mote * g["屑"])[..., None] * np.array([1, .85, .6])
    return np.clip(np.maximum(m * 1.5, pool), 0, 1)


KIT = {n: Image.open(R / f"art/newlook/drone/{n}.png").convert("RGBA") for n in ("机身", "眼", "眼皮", "断线")}
def body(a, cx, cy, dx, dy, look, t):
    """断线 → 眼 → 机身 → 眼皮，和 drone.gd 的 _look_out、_draw_wire 一样"""
    b = L["机身"]; W_, H_ = b["格"]; row = min(max(round((look["lean"] + 6) / 2), 0), 6); ox, oy = round(dx) - cx - b["灯心"][0], round(dy) - cy - b["灯心"][1]
    def tip(x, y): q = math.radians(b["歪"][row]); u, v = x - b["绕"][0], y - b["绕"][1]; return round(u * math.cos(q) - v * math.sin(q) - u), round(u * math.sin(q) + v * math.cos(q) - v)
    def cel(n, col, r, off=(0, 0), x=0, w=W_):
        s = np.array(KIT[n].crop((col * W_ + x, r * H_, col * W_ + x + w, r * H_ + H_))).astype(float); X, Y = ox + off[0] + x, oy + off[1]
        s = s[max(-Y, 0):270 - Y, max(-X, 0):max(480 - X, 0)]
        if not s.size: return
        z = a[max(Y, 0):max(Y, 0) + s.shape[0], max(X, 0):max(X, 0) + s.shape[1]]; al = s[..., 3:] / 255; z[:] = z * (1 - al) + s[..., :3] * (1 if n == "眼" else INK) * al
    col = min(max(round((look["lag"] + 1.5 * math.sin(t * 2.1) + 10) / 2), 0), 10); cel("断线", col, 0, tip(31, 45), 0, 62); cel("断线", col, 0, tip(95, 45), 62, 62)
    see = min(max((look["aim"] - dx) / 50, -.9), .9); low = 2 if abs(see) < .5 else 1; cel("眼", low * 5 + min(max(round((see + .9) / .45), 0), 4), int(look["pin"]) + 2 * look.get("red", 0), tip(62, 56))
    cel("机身", int(t * 10) % 4, row); cel("眼皮", look["lid"], row)


def rise_(a, cx, cy, dx, k, t, m, her):
    """沙粒和灰离了地往上飘，远中近三层：它越近飘得越高越密，它走远了一颗颗落回地上。灯里的发亮，灯外的是暗的"""
    if k <= 0: return
    for n, g in enumerate(L["沙"]):
        for c in range(cx // g["隔"] - 2, (cx + 480) // g["隔"] + 3):
            for j in range(g["叠"]):
                s = c * 7 + j * 1301 + n * 377; u = t / (g["命"] * (.7 + .6 * h(s))) + h(s + 1); a_ = u - math.floor(u); s2 = s + math.floor(u) * 53
                wx = (c + h(s2 + 2)) * g["隔"]; near = press(wx - dx); al = min(max((near * 1.2 - h(s2 + 3)) * 5, 0), 1) * min(a_ * 6, (1 - a_) * 3, 1) * g["浓"]
                if al <= .05: continue
                up = g["高"] * (.35 + .65 * h(s2 + 4)) * a_ ** 1.5 * near ** .8; x = wx + (dx - wx) * .22 * near * a_ ** 2 + math.sin(a_ * 5 + s) * 2.5; y = floor(wx) + 5 * h(s2 + 5) - up
                big = max(1, round(g["大"] * (.6 + .6 * h(s2 + 6)))); X, Y = int(x) - cx, int(y) - cy
                if abs(x - her) < 13 and 0 < floor(her) + 2 - y < 28: continue                      # 不挡着她，眼睛才看得清
                lit = 0 <= X < 480 and 0 <= Y < 270 and m[Y, X] > .12
                rect(a, X, Y, big, big if big < 3 else 2, C["沙亮"] if lit or h(s2 + 7) < .15 else C["沙暗"], al)


WING = [[-1, 0, 0, 0, -1], [0, 0, 0, 0, 0], [1, 0, 0, 0, 1], [0, 0, 0, 0, 0]]
def birds(a, cx, cy, go_, back, way, spots):
    """歇着的鸟，它一进 520 像素就全飞了，背着它飞；它走远了从同一边滑回来落下"""
    for i, (x, y) in enumerate(spots):
        go = go_ - .12 * i - .25 * h(i + 3)
        if back >= 0: go = min(go, 2.6 * (1 - float(smooth(0, 1, (back - .2 * i) / 2.2))))
        if go <= 0: rect(a, x - cx - 1, y - cy - 2, 3, 2, C["鸟"]); rect(a, x - cx + (1 if h(i) > .5 else -2), y - cy - 3, 2, 1, C["鸟"]); continue
        fx, fy = x + way * (26 * go + 34 * go * go), y - 58 * go - 10 * go * go + 4 * math.sin(go * 9 + i) * min(go, 1)
        for dx, up in enumerate(WING[int(go * 10 + i) % 4]): rect(a, fx - cx + dx - 2, fy - cy + up, 1, 1, C["鸟"])


def drain(a, cx, cy, dx, dy, k, m, k_on, her, ebb, aim, way, t):
    """颜色抽走，和 drone_air.gdshader 一样。a 0～255。ebb：0 它在来，1 它在走。走的时候从远处、从天上先流回来，最后才是她脚边"""
    if k <= 0: return a
    q = L["抽"]; c = a / 255; x, y = XX + cx, YY + cy; d = np.hypot(x - dx, (y - dy) * .8); hy = floor(her)
    v = k * q["漫"] - d / q["远"]; far = smooth(0, 170, hy - y)
    loc = smooth(0, 1, (v - .5) * (1 + q["退"][0] * ebb) + .5 - q["退"][1] * ebb * far); lum = np.clip(c @ np.array([.3, .59, .11]), 0, 1)
    ash = lum[..., None] ** q["硬"] * np.array(q["灰"]); ash = ash + (c - ash) * (q["亮处留"] * smooth(.78, .95, lum))[..., None]      # 最亮的边还留着一点暖
    o = (c + (ash - c) * (loc * q["几成"])[..., None]) * shade(c, cx, cy, aim, way, k, loc, t)
    o *= (1 - q["身边暗"] * k * (1 - smooth(40, 320, d)))[..., None]
    v = np.hypot((XX - 240) / 240, (YY - 135) / 135); o *= (1 - q["四角"] * k * smooth(.55, 1.3, v))[..., None]
    keep = np.maximum(np.clip(m, 0, 1) * q["光里留"] * k_on, np.where(np.hypot(x - dx, (y - dy - 2) * 1.2) < 11, smooth(.35, .55, c.max(-1)), 0))
    keep = np.maximum(keep, q["留她"] * (1 - smooth(.85, 1.25, np.hypot((x - her) / 10, (y - hy + 10) / 12))))
    return np.clip(o + (c - o) * keep[..., None], 0, 1) * 255


def rim(pic, k):
    """变成的东西朝天的一圈亮边，天越暗越亮：一眼认得出哪个是她"""
    p = np.array(pic).astype(float); s = p[..., 3] > 127; pad = np.pad(s, 1); top = s & ~pad[:-2, 1:-1]; side = s & ~top & (~pad[1:-1, 2:] | ~pad[1:-1, :-2])
    for e, v in ((top, .9), (side, .55)): p[e, :3] += (np.array([255, 190, 122]) - p[e, :3]) * v * k
    return Image.fromarray(p.astype(np.uint8))


def eyes_up(pic):
    """抬头看：没有这个动作的图，先把瞳仁往上挪一格"""
    p = np.array(pic); dark, pale = np.array([64, 29, 36]), np.array([249, 222, 167]); eye = (np.abs(p[..., :3].astype(int) - pale).sum(-1) < 12) & (p[..., 3] > 0)
    pup = np.zeros_like(eye); near = eye | np.roll(eye, 1, 0) | np.roll(eye, -1, 0)
    pup = (np.abs(p[..., :3].astype(int) - dark).sum(-1) < 12) & (p[..., 3] > 0) & near; q = p.copy(); q[pup, :3] = pale; up = np.roll(pup, -1, 0); q[up & (p[..., 3] > 0), :3] = dark
    return Image.fromarray(q)


def plates(out, cx, cy):
    """借 town_map.py 拼一屏真画面，最前面那层单独出七格"""
    import os
    os.chdir(R); sys.path.insert(0, str(R / "tools")); sys.argv = ["t", "屏", str(cx), str(cy), "x", "--newlook"] + (["--时段", "evening"] if DUSK else []); out.mkdir(parents=True, exist_ok=True)
    src = (R / "tools/town_map.py").read_text().replace('if SHOT: wides(im, [["最前"', 'if False: wides(im, [["最前"').replace('for path in M.get("crowd", [])', 'for path in []'); G = {"__name__": "m", "__file__": str(R / "tools/town_map.py")}; exec(compile(src, "town_map", "exec"), G)
    x, y = cx - G["X0"], cy - G["Y0"]; box = (x, y, x + 480, y + 270); G["whole"](False).crop(box).save(out / "back.png")
    for c in range(7):
        im = Image.new("RGBA", (G["W"], G["H"]))
        for w in G["J"]["wide"]:
            if "cells" in w: w["sway"] = [c]; w["start"] = 0
        G["wides"](im, [["最前", 0]], False); G["wides"](im, [["最前", 1]], False); im.crop(box).save(out / f"front{c}.png")


def main():
    if sys.argv[1] == "--底图": return plates(Path(sys.argv[2]).resolve(), int(sys.argv[3]), int(sys.argv[4]))
    pl, cx, cy, her, out = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    back = np.array(Image.open(pl / "back.png").convert("RGB")).astype(float); front = [np.array(Image.open(pl / f"front{i}.png")).astype(float) for i in range(7)]
    O = json.loads((R / "art/octo/octo.json").read_text()); sheet = Image.open(R / "art/octo/octo.png").convert("RGBA")
    cel = lambda f: sheet.crop((f % O["cols"] * 96, f // O["cols"] * 80, f % O["cols"] * 96 + 96, f // O["cols"] * 80 + 60))
    curl = O["anims"]["curl"]["frames"]; jar = Image.open(R / "art/newlook/areas/sand_ganji/props/掉在路上的罐.png").convert("RGBA")
    sway = [3, 3, 4, 4, 5, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 1, 2, 2]; W = L["先后"]; spots = [[6694, 229], [6702, 229], [6900, 203], [6975, 203], [6981, 203]] if SHOP else L["鸟"]
    folk = [(3, 6740, 1), (7, 6800, -1), (11, 7120, -1)] if SHOP else []; crowd = []
    for who, x, face in folk: q = R / f"art/patrol/sand_crowd_{who:02d}/sand_crowd_{who:02d}"; crowd.append((json.loads(q.with_suffix(".json").read_text()), Image.open(q.with_suffix(".png")).convert("RGBA"), x, face))
    one = float(sys.argv[sys.argv.index("--帧") + 1]) if "--帧" in sys.argv else None
    span = [float(v) for v in sys.argv[6:8] if v[0] != "-"]; a0, a1 = (one, one + .06) if one is not None else span if len(span) == 2 else (.3, 15.6)
    dt = .05; tmp = Path(tempfile.mkdtemp()); held = 0.; n = 0; off = 0.; t = 0.; flee = home_ = None; lag, lv, px = 0., 0., None; slow = lean = leanv = 0.; B = L["机身"]; hid = up = peek = open_ = None; said = {}; clock = 0.
    note = lambda what: said.setdefault(what, (n, t))
    trip = slowed = 0.
    while t < a1:
        dx, way = where(trip); d = dx - her; go = pace(d) if hid and not open_ else 1.; slowed += dt * (1 - go); k = press(d); away = d * way > 0; ebb = float(smooth(0, 130, d * way))
        off += (way * drag(d * way) - off) * min(dt * L["盯"]["跟"], 1) if px is not None else 0; hx = dx + off; dy = D["lens_y"] + sunk(d) + L["浮"] * math.sin(t * 1.7)
        if GOT is not None:                                   # 抓她：灯收窄罩住，眼睛睁大全红，提起来
            q = smooth(0, 1, GOT / .35); dx = hx = her; d = off = 0.; D["light_w"] = 120 - 80 * float(q); dy = D["lens_y"] + sunk(0); lag = lean = leanv = 0.; k = 1.; ebb = 0.; hid = None; rise = 3 * float(q) + 74 * min(max(GOT - .35, 0) / .75, 1) ** 2
        v = 0 if px is None else (hx - px) / dt; px = hx; lv += (-(lag + v * .11) * 30 - lv * 2.2) * dt; lag += lv * dt; slow += (v - slow) * min(dt * 8, 1); want = min(max(v * B["飞"] + min(max((v - slow) * 8, -90), 90) * B["冲"], -6), 6)
        for _ in range(3): leanv += ((want - lean) * B["弹"] - leanv * B["收"]) * dt / 3; lean = min(max(lean + leanv * dt / 3, -7), 7)
        if way < 0 and hx - her < B["铃"]: note("陶铃响一声")
        still = float(smooth(0, W["布"], k) * (1 - ebb) + smooth(*W["布回"], k) * ebb); run = 1 - still; held += dt * run; clock += dt * (1 if still < .9 else 0)
        if k > 0 and flee is None: flee = t; note("鸟飞走")
        if abs(v) < 12 and abs(d) < 60 and hid: note("机身停住盯着她")
        if run < .02: note("布停住")
        if away and run > .5 and "布停住" in said: note("布又动了")
        if away and "灯碰到罐子" in said and smooth(0, 1, (k * 1.75 - (cx + 450 - hx) / 560 - .5) * 1.6 + .25) < .4: note("最远那头颜色回来一半")
        if k > .1 and up is None: up = t; note("她抬头看")
        if up and hid is None and t - up > 1.0: hid = t; note("开始蜷")
        if hid and abs(d) < 62: note("灯碰到罐子")
        if hid and away and abs(d) > 62: note("灯离开罐子")
        if away and k < .55 and peek is None: peek = t; note("露两只眼睛")
        if peek and t - peek > 1.1 and open_ is None: open_ = t; note("变回来")
        if away and abs(d) > W["鸟回"] and home_ is None: home_ = t; note("鸟往回飞")
        if cx + 480 > hx - 48 and way < 0 and hx - cx > 240: note("机身进画面")
        if way < 0 and dx - L["大影"]["前"] < cx + 440 and k > L["大影"]["几成到位"] / 2: note("影子爬进画面")
        if t >= a0:
            a = back.copy(); f = (her - cx, round(floor(her)) - cy); lit = abs(d) < 58 and hid and t - hid > 1.1
            if hid is None or (open_ and t - open_ >= .5): pic = cel(O["anims"]["idle"]["frames"][int(t / .2) % 6]); pic = eyes_up(pic) if up and hid is None else pic
            elif open_: pic = jar if t - open_ < .1 else cel(curl[[5, 3, 2, 1][min(int((t - open_ - .1) / .1), 3)]])
            else: pic = cel(curl[int((t - hid) / .1)]) if t - hid < .6 else jar
            if HER and hid is None or HER and open_ and t - open_ >= .5: pic = Image.open(HER).convert("RGBA")
            if GOT is not None: f = (f[0], f[1] - round(rise))
            shake = (1 if h(int(t / .1)) > .5 else -1) if lit and h(int(t / .1) + .3) < W["抖"] else 0
            throw(a, pic, f, hx, k)
            for name, x, y in ([] if SHOP else L["_动图影"]): throw(a, Image.open(R / f"art/newlook/areas/sand_ganji/props/{name}.png").convert("RGBA"), (x - cx, y - cy), hx, k)
            put = []
            for b, sh, x, face in crowd:                      # 路人：它一近就停住。没有低头的格子，先用站着的
                fs = b["anims"]["idle"]["frames"]; q = fs[int(clock / .1) % len(fs)] if still < .9 else fs[0]; w, hh = b["frame"]; p = sh.crop((q % b["cols"] * w, q // b["cols"] * hh, q % b["cols"] * w + w, q // b["cols"] * hh + b["anchor"][1] + 1)); p = p.transpose(Image.FLIP_LEFT_RIGHT) if face < 0 else p
                throw(a, p, (x - cx, round(floor(x)) - cy), hx, k); put.append((p, (x - cx, round(floor(x)) - cy)))
            birds(a, cx, cy, -1 if flee is None else t - flee, -1 if home_ is None else t - home_, -1, spots)
            for pic_, at in put + [(rim(pic, float(smooth(.35, .8, k))) if pic is jar else pic, (f[0] + shake, f[1]))]:
                s = np.array(pic_).astype(float); s[..., :3] *= INK; w = pic_.width; x0, y0 = at[0] - w // 2, at[1] + 1 - pic_.height; al = s[max(-y0, 0):, max(-x0, 0):, 3:] / 255
                z = a[max(y0, 0):y0 + pic_.height, max(x0, 0):x0 + w]; al = al[:z.shape[0], :z.shape[1]]; z[:] = z * (1 - al) + s[max(-y0, 0):, max(-x0, 0):, :3][:z.shape[0], :z.shape[1]] * al
            if pic is jar and hid and t - hid > 1.1:          # 罐子上的眼睛：灯照着的时候漏一只，盯着它；走远了两只都睁开
                for ex in ([-3] if lit else [-3, 3] if peek else []):
                    tall = 2 if lit or t - peek > .15 else 1; X, Y = f[0] + shake + ex, f[1] - 9; rect(a, X - 1, Y, 3, tall, (249, 222, 167)); rect(a, X + (1 if d > 12 else -1 if d < -12 else 0), Y, 1, tall, (64, 29, 36))
            m = lamp(a, cx, cy, dx, t, hx, dy); rise_(a, cx, cy, dx, k, t, m, her)
            stare = bool(hid) and abs(d) < 60; body(a, cx, cy, hx, dy, {"lid": 4 if t % B["眨"][0] < B["眨"][1] else 3 if stare else 1, "pin": stare and -22 < d * way < 30, "lag": lag, "lean": lean, "aim": dx, **({"lid": 0, "red": 2, "pin": True} if GOT is not None else {})}, t)
            g = front[sway[int(held / .15) % 18]]; al = g[..., 3:] / 255; a = a * (1 - al) + g[..., :3] * al; m = m * (1 - al[..., 0] * .8)
            a = drain(a, cx, cy, hx, dy, k, m, 1, her, ebb, dx, way, t)
            im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
            if one is not None: im.resize((960, 540), 0).save(out); return
            im.save(tmp / f"{n:04d}.png"); n += 1
        t += dt; trip += dt * go
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", str(tmp / "%04d.png"), "-vf", "scale=iw*2:ih*2:flags=neighbor,split[a][b];[a]palettegen=max_colors=200:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", out], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", str(tmp / "%04d.png"), "-vf", "scale=iw*3:ih*3:flags=neighbor", "-pix_fmt", "yuv420p", "-crf", "14", str(Path(out).with_suffix(".mp4"))], check=True)
    print(out, n, "帧，一帧 50 毫秒"); [print(f"  {v[0]:4d} 帧  {v[1]:5.2f} 秒  {w}") for w, v in sorted(said.items(), key=lambda q: q[1])]


if __name__ == "__main__": main()
