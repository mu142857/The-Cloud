#!/usr/bin/env python3
"""不开 Godot 看半路和鼓楼顶的新背景。
  python3 -B 看.py 屏 出.png cx cy [cx cy ...]    只有背景，原大，几屏竖着排
  python3 -B 看.py 坐 出.gif [从第几秒 录几秒]     吊篮样板的「坐到头」，背景换成新的
沟里的层用 lianggou_look.py，镇上的用 town_map.py，吊篮用 lift_sim.py，都只读，不改它们。"""
import json, math, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[4]; GAME = TOP / "cloud_steam"; ART = TOP / "云/art/sand_town/凉沟/半路"; TMP = Path(tempfile.gettempdir()) / "half_way_bg"; TMP.mkdir(exist_ok=True)
sys.path.insert(0, str(GAME / "tools"))
J = json.loads((ART / "层.json").read_text()); PIC = {}; fl = lambda v: math.floor(v + .5)
G = json.loads((GAME / "data/maps/sand_lg.json").read_text())["gou"]; OUT = [q for q in G["out"] if "集市" not in q["n"]]
def pic(p):
    if p not in PIC: PIC[p] = np.array(Image.open(p).convert("RGBA"))
    return PIC[p]
def put(im, a, x, y):
    h, w = a.shape[:2]; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, 480), min(y + h, 270)
    if x1 > x0 and y1 > y0: g = a[y0 - y:y1 - y, x0 - x:x1 - x]; m = g[..., 3:] / 255; im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - m) + g[..., :3] * m


def other(tool, cut, f, args):
    """跑别人的看图工具，改过的那份只在内存里。算过的存起来。"""
    f = TMP / f
    if not f.exists():
        old, sys.argv = sys.argv, [tool, *map(str, args)]; sys.argv = [str(f) if a == "@" else a for a in sys.argv]
        try: exec(compile(cut((GAME / "tools" / tool).read_text()), tool, "exec"), {"__name__": "__main__", "__file__": str(GAME / "tools" / tool)})
        except SystemExit: pass
        finally: sys.argv = old
    return pic(f)
def town(cx, cy, back):
    def cut(s):
        if back: a = s.index('    wides(im, [["后二", 0]], open_); wides'); s = s[:a] + "    return im\n" + s[a:]
        return s
    return other("town_map.py", cut, f"t_{cx}_{cy}_{int(back)}.png", ["屏", cx + G["at"][0], cy + G["at"][1], "@", "--newlook"])[..., :3]
def sky(cx, cy):
    n = fl((cy + G["at"][1] - 181) * .06); return town(cx, math.ceil((n - .5) / .06) + 181 - G["at"][1], True)      # 天竖着只动 0.06，同一格的不重算
def tower(cx, cy):
    """镇上贴地的东西（鼓楼）。都是一比一跟着镜头的，拿最底下那一屏往下推。"""
    r = max(cy, 3154); a, b = town(cx, r, True), town(cx, r, False); m = (a != b).any(-1); return b, m, r - cy
def rock(cx, cy):
    def cut(s):
        a = s.index('    b = G["basket"]; d = sink_'); b = s.index('    for q in G["front"]:', a); return (s[:a] + s[b:]).replace("def shot():", 'G["out_fade"] = [-9999, -9998]; G["far"] = []; G["still"] = [q for q in G["still"] if "秤砣" not in q["pic"]]\ndef shot():', 1)
    a = other("lianggou_look.py", cut, f"g_{cx}_{cy}.png", ["@", cx, cy]); return a[..., :3], (a[..., :3] != (255, 0, 255)).any(-1)


def scene(cx, cy, T=0.):
    im = sky(cx, cy).astype(float).copy() if cy > 2520 else np.zeros((270, 480, 3)); q = J["layers"]["望檐"]; sx, sy = fl((cx - 2280) * q["speed"][0]), fl((cy - 3154) * q["speed"][1])
    up = np.arange(270)[:, None] < (np.interp(np.arange(480) + sx, *zip(*J["swap"])) - sy)[None]
    if up.any():
        old = im.copy(); [put(old, pic(GAME / g["pic"][6:]), g["at"][0] - fl((cx - 1000) * g["speed"][0]), g["at"][1] - fl(cy * g["speed"][1])) for g in OUT]; im[up] = old[up]
    for n, q in J["layers"].items():
        ox, oy = fl((cx - 2280) * q["speed"][0]), fl((cy - 3154) * q["speed"][1])
        for s in J["smoke"]:
            if s["layer"] == n: k = int(T * 1000 / s["ms"]) % 8; put(im, pic(ART / s["pic"])[k * 74:k * 74 + 74], s["at"][0] - ox, s["at"][1] - oy)
        a = pic(ART / f"{n}.png")
        if n == "望檐": a = wind(a, T)
        put(im, a, q["at"][0] - ox, q["at"][1] - oy)
    if cy < 2560: b, m = rock(cx, cy); im[m] = b[m]
    if cy > 2884:
        b, m, d = tower(cx, cy); h = 270 - d
        if h > 0: im[d:][m[:h]] = b[:h][m[:h]]
    return np.clip(np.round(im), 0, 255).astype(np.uint8)
_w = {}
def wind(a, T):
    """风：布一列一列上下错，最多两像素，靠杆子的地方不动，上沿几乎不动、下沿动得多。八格一圈，每格 100 毫秒……和游戏里一样。"""
    k = int(T * 10) % 16
    if k not in _w:
        b = a.copy(); x = np.arange(a.shape[1]) + J["layers"]["望檐"]["at"][0]; hold = np.clip(np.min([np.abs(x - p) for p in (-96, 18, 462, 590)], 0) / 60, 0, 1); d = 2.2 * hold * np.sin(2 * np.pi * (x / 150 - k / 16)) + .9 * hold * np.sin(2 * np.pi * (x / 61 - 2 * k / 16)); top = np.array([np.argmax(a[12:, i, 3] > 0) + 12 for i in range(a.shape[1])])
        for i, v in enumerate(d):
            if hold[i] < .06: continue
            r = np.arange(130); src = np.clip(r - np.round(v * np.clip((r - top[i]) / 80, 0, 1)), 0, 129).astype(int); b[:130, i] = a[src, i]
        _w[k] = b
    return _w[k]


def ride(out, t0=0., long=99.):
    import lift_sim as M
    Q = M.Q; base = Q.layers; keep = [None]; now = [0.]
    def layers():
        A = dict(base()); L = [l for l in A["沟底"] if "集市" not in l["n"]]; i = max(k for k, l in enumerate(L) if l["n"].startswith("外_")) + 1; new = []
        for n, q in J["layers"].items():
            f = lambda n2, a, at: new.append(dict(n="外_" + n2, a=a, at=[round(at[0] + q["speed"][0] * 1280), round(at[1] + q["speed"][1] * 3154)], v=q["speed"][0], vy=q["speed"][1], cx=None, cy=None, mask=False))
            [f(s["pic"], pic(ART / s["pic"])[(k := int(now[0] * 1000 / s["ms"]) % 8) * 74:k * 74 + 74], s["at"]) for s in J["smoke"] if s["layer"] == n]; f(n, pic(ART / f"{n}.png"), q["at"])
        A["沟底"] = L[:i] + new + L[i:]; return A
    Q.layers = layers
    def shot(w, cx, cy):
        now[0] = w.t; k = int(w.t * 1000 / 130)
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
    else: n = list(map(int, A[2:])); Image.fromarray(np.vstack([scene(x, y, 1.) for x, y in zip(n[::2], n[1::2])])).save(A[1])
