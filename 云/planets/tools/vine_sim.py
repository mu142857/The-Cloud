"""凉沟最靠前的大藤，和 scripts/vines.gd 一样算；手感在这里调，改一边要改另一边。零件是 云/tools/sand_town/凉沟/拆藤.py 出的。
  python3 -B tools/vine_sim.py 查            数一数：最多几处在明显动、多久停、根动没动
  python3 -B tools/vine_sim.py 片 名字 出.gif   片子见 FILMS"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
from swing import wave
from sway_knit import weak

ROOT = Path(__file__).resolve().parents[1]; SRC = ROOT / "../art/sand_town/凉沟/踩上去会动"
G, DAMP, DRAG, TALL, HALF, PERIOD, LAG, MOVES, TOWN_X = 1500., 1.5, 3.2, 36., 8., 3.6, .9, 3., 5440      # 往下坠的劲、每秒停掉几成、她带着叶子走的劲、她的个头和半宽、风的来回、梢比根晚几秒、荡出几像素算「明显在动」
book = lambda: json.loads((SRC / "前藤.json").read_text())
sheet = lambda: np.array(Image.open(SRC / "前藤.png").convert("RGBA"))
rnd = lambda v: math.floor(v + .5)


class Vine:
    def __init__(s, d, node): s.d, s.node = d, node; s.n = len(d["mid"]); s.x = np.zeros(s.n); s.v = np.zeros(s.n); s.off = [0] * d["cell"][3]; s.rest = True
    def step(s, dt, lx, ly, vx, tame):
        """lx ly = 她的脚在这一层图里的哪里。tame = 这会儿已经有几处在动，多了就荡得小"""
        d = s.d; top, low = ly - TALL, ly - 2.
        if abs(vx) > 15:
            for i in range(1, s.n):
                y = d["hold"] + i * s.node
                if top < y < low and abs(lx - d["mid"][i] - s.x[i]) < d["half"][i] + HALF: s.v[i] += (vx * tame - s.v[i]) * min(DRAG * dt * 4., 1.); s.rest = False
        if s.rest: return
        x, v, k = s.x, s.v, G / s.node
        for _ in range(2):
            for i in range(1, s.n):
                a = k * ((s.n - i) * (x[i - 1] - x[i]) - ((s.n - 1 - i) * (x[i] - x[i + 1]) if i < s.n - 1 else 0.)) - DAMP * v[i]; v[i] += a * dt / 2
            for i in range(1, s.n): x[i] += v[i] * dt / 2
        if max(abs(x)) < .3 and max(abs(v)) < 2: x[:] = 0; v[:] = 0; s.rest = True
    def swing(s): return max(abs(s.show(i)) for i in range(s.n))
    def show(s, i): return s.d["most"] * math.tanh(s.x[i] / s.d["most"])
    def rows(s, clock, still=1.):
        d = s.d; h = d["cell"][3]; full = max(d["at"][1] + h - d["hold"], 1); u = math.floor(clock / .1 + 1e-5) * .1 - (TOWN_X + d["at"][0] + d["cell"][2] / 2) / 95 + 50
        w = [wave(u - LAG * i / (s.n - 1), PERIOD) * d["blow"] * still * (min(i * s.node / full, 1)) ** 1.2 + s.show(i) for i in range(s.n)]
        for r in range(h):
            q = (r + d["at"][1] - d["hold"]) / s.node; i = int(q) if q > 0 else 0; s.off[r] = 0 if q <= 0 else rnd(w[i] + (w[min(i + 1, s.n - 1)] - w[i]) * (q - i)) if i < s.n - 1 else rnd(w[-1])


class Vines:
    def __init__(s): b = book(); s.layers = b["layers"]; s.all = [Vine(d, b["node"]) for d in b["vines"]]; s.pic = sheet(); s.clock = 0.; s.t = 0.; s.most = 0
    def spot(s, name, cx, cy): L = s.layers[name]; v = L["speed"][0]; return (L["at"][0] if v == 1 else L["at"][0] + cx - math.floor((cx - 1000) * v + .5)), L["at"][1]
    def seen(s, g, cx, cy): ox, oy = s.spot(g.d["layer"], cx, cy); x, y = g.d["at"]; w, h = g.d["cell"][2:]; return ox + x < cx + 480 and ox + x + w > cx and oy + y < cy + 270 and oy + y + h > cy
    def step(s, dt, cx, cy, x, y, vx):
        s.clock += dt; seen = [g for g in s.all if s.seen(g, cx, cy)]; busy = [g for g in seen if g.swing() > MOVES]; s.most = max(s.most, len(busy))
        for g in s.all:
            if g not in seen: g.x[:] = 0; g.v[:] = 0; g.rest = True; continue
            ox, oy = s.spot(g.d["layer"], cx, cy); g.step(dt, x - ox, y - oy, vx, 1. if g in busy or len(busy) < 3 else .15)
        s.t += dt
        if s.t >= .0999: s.t = 0.; [g.rows(s.clock) for g in seen]
    def paint(s, name, cx, cy, put):
        ox, oy = s.spot(name, cx, cy)
        for g in s.all:
            if g.d["layer"] != name: continue
            u, v, w, h = g.d["cell"]; one = np.zeros((h, w + 60, 4), np.uint8); src = s.pic[v:v + h, u:u + w]
            soft = g.soft = getattr(g, "soft", None) or {*weak(src[..., 3] > 127), -1}
            for r in range(h):
                k = 30 + g.off[r]
                if r and r - 1 in soft and g.off[r] != g.off[r - 1]:                  # 细枝错开就断，和 vines.gd 一样接住
                    for z in range(30 + g.off[r - 1], k, 1 if g.off[r] > g.off[r - 1] else -1): m = src[r, :, 3] > 0; one[r, z:z + w][m] = src[r][m]
                m = src[r, :, 3] > 0; one[r, k:k + w][m] = src[r][m]
            put(one, ox + g.d["at"][0] - 30, oy + g.d["at"][1])


GRAPE = [[[1300, 800], [1560, 826], [1830, 836], [2100, 826], [2380, 800]]]; SHED = [[[1440, 1240], [1590, 1262], [1740, 1250], [1950, 1250], [2060, 1226], [2160, 1180], [2440, 1180]]]
FILMS = {"葡萄桥": dict(names=["葡萄", "葡萄桥"], blocks=("沟口", "半腰"), road=GRAPE, x=1420, sec=13, todo=[("等", .6), ("走", 2240), ("等", 1.2), ("跑", 1700), ("等", 9)]),
         "茶棚": dict(names=["茶棚", "茶棚到姐妹家", "菜墙到茶棚"], blocks=("沟口", "半腰"), road=SHED, x=1460, sec=12, todo=[("等", .4), ("走", 2010), ("跳",), ("等", .3), ("走", 2300), ("等", 1.), ("跑", 1900), ("等", 9)]),
         "吊床台": dict(names=["吊床台", "姥姥家到吊床", "姥姥家顶"], blocks=("半腰",), road=[[[1330, 1760], [1660, 1760], [1800, 1706], [1990, 1560], [2420, 1560]]], x=1400, sec=11, todo=[("等", .4), ("走", 2300), ("等", 9)])}


def play(name, each):
    import hang_sim as H
    f = FILMS[name]; w = H.World(f["names"], f["road"], f["x"], f["todo"]); w.vines = V = Vines(); V.clock = 60.; cx, cy = H.cam(w); k = 1 - math.exp(-H.DT / .12)
    for i in range(int(f["sec"] * 60)):
        w.step(); tx, ty = H.cam(w); cx, cy = H.lerp(cx, tx, k), H.lerp(cy, ty, k); V.step(H.DT, H.rnd(cx), H.rnd(cy), w.her.x, w.her.y, w.her.vx); each(H, i, w, H.rnd(cx), H.rnd(cy))


def film(name, out, big=2):
    ims, L = [], {}
    def each(H, i, w, cx, cy):
        if not L: L.update(H.layers(FILMS[name]["names"]))
        if i % 6 == 0: ims.append(Image.fromarray(H.scene(L, FILMS[name]["blocks"], cx, cy, w).a[..., :3]).resize((480 * big, 270 * big), 0))
    play(name, each); pal = Image.fromarray(np.concatenate([np.array(m)[::4, ::4] for m in ims[::12]])).quantize(255); ims = [m.quantize(palette=pal, dither=0) for m in ims]
    ims[0].save(out, save_all=True, append_images=ims[1:], duration=100, loop=0); print(out, len(ims), "格")


def check():
    for n in FILMS:
        far, still = {}, {}
        def each(H, i, w, cx, cy):
            for g in w.vines.all:
                a = g.swing(); m = g.d["name"]
                if a > MOVES: far[m] = max(far.get(m, 0), a); still.pop(m, None)
                elif m in far and m not in still: still[m] = i / 60
                assert not any(g.off[:max(g.d["hold"] - g.d["at"][1], 0)]), m + " 根动了"
        play(n, each); V = Vines(); hold = []
        def most(H, i, w, cx, cy): hold.append(w.vines.most)
        play(n, most); print(n, "碰到的", {k: round(v, 1) for k, v in far.items()}, "一屏最多", hold[-1], "处在明显动")


if __name__ == "__main__": check() if sys.argv[1] == "查" else film(sys.argv[1], sys.argv[2])
