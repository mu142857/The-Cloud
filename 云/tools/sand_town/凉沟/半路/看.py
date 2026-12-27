#!/usr/bin/env python3
"""不开 Godot 看半路和鼓楼顶的新背景。
  python3 -B 看.py 屏 出.png cx cy [cx cy ...]    只有背景，原大，几屏竖着排
                                                    加 --傍晚 = 天黑了的样子
  python3 -B 看.py 坐 出.gif [从第几秒 录几秒]     吊篮样板的「坐到头」，背景换成新的
沟里的层用 lianggou_look.py，镇上的用 town_map.py，吊篮用 lift_sim.py，三个都只读。天、太阳怎么挪，层怎么走，和 scripts/lianggou.gd 一样算。"""
import json, math, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[4]; GAME = TOP / "云/planets"; ART = TOP / "云/art/sand_town/凉沟/半路"; TMP = Path(tempfile.gettempdir()) / "half_way_bg"; TMP.mkdir(exist_ok=True)
sys.path.insert(0, str(GAME / "tools"))
J = json.loads((ART / "层.json").read_text()); PIC = {}; fl = lambda v: math.floor(v + .5)
G = json.loads((GAME / "data/maps/sand_lg.json").read_text())["gou"]; OUT = G["out"]; DUSK = json.loads((GAME / "data/maps/sand_lg_dusk.json").read_text())
def pic(p):
    if p not in PIC: PIC[p] = np.array(Image.open(p).convert("RGBA"))
    return PIC[p]
def put(im, a, x, y, k=1.):
    h, w = a.shape[:2]; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, 480), min(y + h, 270)
    if x1 > x0 and y1 > y0: g = a[y0 - y:y1 - y, x0 - x:x1 - x]; m = g[..., 3:] / 255 * k; im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - m) + g[..., :3] * m


def other(tool, f, *args):
    """跑 云/planets/tools 里的看图工具，算过的存起来。"""
    f = TMP / f
    if not f.exists(): subprocess.run([sys.executable, "-B", str(GAME / "tools" / tool), *[str(f) if a == "@" else str(a) for a in args]], check=True, stdout=subprocess.DEVNULL)
    return pic(f)
EVE = ["--时段", "evening"] * ("--傍晚" in sys.argv)
def town(cx, cy, back): return other("town_map.py", f"t4_{cx}_{cy}_{int(back)}{len(EVE)}.png", "屏", cx + G["at"][0], cy + G["at"][1], "@", "--newlook", *EVE, *["--只背景"] * back)[..., :3]
def sky(cx, cy):
    n = fl((cy + G["at"][1] - 181) * .06); return town(cx, math.ceil((n - .5) / .06) + 181 - G["at"][1], True)      # 天竖着只动 0.06，同一格的不重算
def tower(cx, cy):
    """镇上贴地的东西（鼓楼）。都是一比一跟着镜头的，拿最底下那一屏往下推。"""
    r = max(cy, 3154); a, b = town(cx, r, True), town(cx, r, False); m = (a != b).any(-1); return b, m, r - cy
def rock(cx, cy): a = other("lianggou_look.py", f"g3_{cx}_{cy}.png", "@", cx, cy, "--没吊篮", "--没外头", "--没远处"); return a[..., :3], (a[..., :3] != (255, 0, 255)).any(-1)
def drift(cy):
    """沟里的天这会儿挪了多少，和 lianggou.gd 的 _sun_drift 一样"""
    q = J["sun"]; t = min(max((cy - q["during"][0]) / (q["during"][1] - q["during"][0]), 0), 1); t = t * t * (3 - 2 * t); return [fl(v * t) for v in q["eve" if EVE else "day"]]


def left(n, cx, cy):
    """这一层露几成，和 lianggou.gd 的 _way_left 一样"""
    L = J["leave"][n]; s = cx - 2280; s = 0 if s < 0 and cy < L.get("low", -1) else abs(s); f = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(max((v - a) / (b - a), 0), 1)); return (1 - f(*L["x"], s)) * (1 - f(*L["y"], cy))


def scene(cx, cy, T=0.):
    im = sky(cx, cy).astype(float).copy() if cy > 2520 else np.zeros((270, 480, 3)); q = J["layers"]["望檐"]; sx, sy = fl((cx - 2280) * q["speed"][0]), fl((cy - 3154) * q["speed"][1])
    up = np.arange(270)[:, None] < (np.interp(np.arange(480) + sx, *zip(*J["swap"])) - sy)[None]
    if up.any():
        old = im.copy(); d = drift(cy)
        for g in OUT: k = g["n"] == "外_天"; put(old, tint(pic(GAME / g["pic"].removeprefix('res://planets/')) if not (k and EVE) else pic(GAME / "art/newlook/lianggou_dusk/外_天.png"), g["n"]), g["at"][0] - fl((cx - 1000) * g["speed"][0]) + d[0] * k, g["at"][1] - fl(cy * g["speed"][1]) + d[1] * k)
        im[up] = old[up]
    for n, q in J["layers"].items():
        k_ = left(n, cx, cy); ox, oy = fl((cx - 2280) * q["speed"][0]), fl((cy - 3154) * q["speed"][1])
        if k_ <= 0: continue
        for s in J["smoke"]:
            if s["layer"] == n: k = int(T * 1000 / s["ms"]) % 8; put(im, tint(pic(ART / s["pic"]), n)[k * 74:k * 74 + 74], s["at"][0] - ox, s["at"][1] - oy, k_)
        a = tint(pic(ART / f"{n}.png"), n)
        if n == "望檐": a = wind(a, T)
        put(im, a, q["at"][0] - ox, q["at"][1] - oy, k_)
    if cy < 2560: b, m = rock(cx, cy); im[m] = b[m]
    if cy > 2884:
        b, m, d = tower(cx, cy); h = 270 - d
        if h > 0: im[d:][m[:h]] = b[:h][m[:h]]
    return np.clip(np.round(im), 0, 255).astype(np.uint8)
_t = {}
def tint(a, n):
    """傍晚乘的颜色"""
    if not EVE or n == "外_天": return a
    if (id(a), n) not in _t: b = a.astype(float); b[..., :3] *= DUSK["own"].get(n, DUSK["table"][-1][1 + DUSK["names"].index("外")]); _t[id(a), n] = np.round(b).astype(np.uint8)
    return _t[id(a), n]
_w = {}
def wind(a, t):
    k = int(t * 1000 / J["cloth"]["ms"]) % J["cloth"]["beats"]
    if (id(a), k) not in _w: _w[id(a), k] = look().gust(a, J["cloth"], J["layers"]["望檐"]["at"][0], t)
    return _w[id(a), k]
def look():
    """lianggou_look.py 里的风，和游戏里的算法一样"""
    if "lianggou_look" not in sys.modules: old, sys.argv = sys.argv, ["x", "x", "0", "0"]; import lianggou_look; sys.argv = old
    return sys.modules["lianggou_look"]


def ride(out, t0=0., long=99.):
    import lift_sim as M
    Q = M.Q; base = Q.layers; keep = [None]; now = [0., 0]
    def layers():
        A = dict(base()); d = drift(now[1]); W = next(q for q in OUT if q["n"] == "外_天"); L = [l if l["n"] != "外_天" else {**l, "a": pic(GAME / W["pic"].removeprefix('res://planets/')), "at": [W["at"][0] + d[0], W["at"][1] + d[1]]} for l in A["沟底"] if "集市" not in l["n"]]; i = max(k for k, l in enumerate(L) if l["n"].startswith("外_")) + 1; new = []
        for n, q in J["layers"].items():
            f = lambda n2, a, at: new.append(dict(n="外_" + n2, a=a, at=[round(at[0] + q["speed"][0] * 1280), round(at[1] + q["speed"][1] * 3154)], v=q["speed"][0], vy=q["speed"][1], cx=None, cy=None, mask=False))
            [f(s["pic"], pic(ART / s["pic"])[(k := int(now[0] * 1000 / s["ms"]) % 8) * 74:k * 74 + 74], s["at"]) for s in J["smoke"] if s["layer"] == n]; f(n, pic(ART / f"{n}.png"), q["at"])
        A["沟底"] = L[:i] + new + L[i:]; return A
    Q.layers = layers
    def shot(w, cx, cy):
        now[:] = w.t, cy; k = int(w.t * 1000 / 130), *drift(cy)
        if k != keep[0]: Q._kept.clear(); keep[0] = k
        if cy <= 2400: return Q.dock(cx, cy, w.paint, w.deck, w.over).a
        P = M.H.Paper(cx, cy); P.a[:] = scene(cx, cy, w.t); w.paint(P); w.over(P); return P.a
    M.shot = shot
    if t0 or long < 99:                                          # 只录一段：前面照走不画
        f = M.FILMS["坐到头"]; make = M.world
        def world(n):
            w = make(n); [(w.step(), w.coat_tick()) for _ in range(int(t0 * 60))]; return w
        M.world = world; f["sec"] = min(f["sec"] - t0, long)
    M.film("坐到头", out)


if __name__ == "__main__":
    A = sys.argv[1:]
    if A[0] == "坐": sys.argv = sys.argv[:1] + [a for a in A if a.startswith("--")]; ride(A[1], *map(float, [a for a in A[2:] if not a.startswith("--")]))
    else: n = list(map(int, [a for a in A[2:] if not a.startswith("--")])); Image.fromarray(np.vstack([scene(x, y, 1.) for x, y in zip(n[::2], n[1::2])])).save(A[1])
