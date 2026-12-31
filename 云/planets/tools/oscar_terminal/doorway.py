"""八扇门，每扇一小段：主角走到门前，背过身，迈进去，人在门里了画面才黑。2 倍 gif，一秒 10 帧。
走法、秒数和 terminal.gd 的 _go_through() 一样；触手是 hero.gd 那份离线照抄（oscar_station_exit.Hero）。
python -B -m oscar_terminal.doorway 输出目录 [forest river …]   每段另存一张 1 倍的关键帧排开"""
import sys, math, numpy as np
from PIL import Image, ImageFont, ImageDraw
from .worlds import *
from . import worlds as WL
import oscar_station_exit as E
import oscar_station_preview as pv
WHERE = {"forest": (3, -1), "river": (3, 1), "reed": (3, -1), "fungal": (4, 1), "cat": (4, 1), "snow": (5, -1), "cloud": (5, -1), "canyon": (6, 1)}      # 几层，从哪边走过来
WORDS = {"forest": "去森林", "river": "去河岸", "reed": "去芦苇地", "fungal": "去真菌地", "cat": "去猫娘星", "snow": "去雪原", "cloud": "去云层", "canyon": "去砂岩星"}
BACK = np.array(Image.open(HE.ROOT / "planets/art/oscar/terminal/hero_back.png").convert("RGBA"))[4:76]
_load = pv.load; _back = [False]
def load(p):
    a = _load(p)
    if _back[0] and "hero_small" in p: a = a.copy(); a[:72] = BACK[:, :a.shape[1]]
    return a
pv.load = E.pv.load = load
FONT = ImageFont.truetype(str(HE.ROOT / "fonts/PixelFont_ui.ttf"), 14)
def plate_(im, words, x, y, key=True):
    d = ImageDraw.Draw(im); d.fontmode = "1"; w = int(d.textlength(words, font=FONT)); W_ = w + (29 if key else 14); a = max(6, min(474 - W_, round(x - W_ / 2))); d.rectangle((a, y, a + W_ - 1, y + 18), fill="#141c2c", outline="#b07a42"); d.line((a + 1, y, a + W_ - 2, y), fill="#e2b069")
    if key: d.rectangle((a + 5, y + 3, a + 16, y + 15), fill="#eec784"); d.text((a + 8, y + 1), "E", font=FONT, fill="#2b1d24")
    d.text((a + (22 if key else 7), y + 1), words, font=FONT, fill="#ffe6b8")
S3.going = lambda *a, **k: None                                            # 砂岩门里那位先散掉了（terminal.gd 里他先走），这里不画
def clip(id):
    f, side = WHERE[id]; s = floor(f); g = next(q for q in s.gates if q.id == id); G_ = ground(s); hole = next(r[4] for r in s.rooms if len(r) > 4 and r[1] == g.x); solid = np.isin(s.top.m, [M["snow"], M["dune"]]); edge = int(np.nonzero(hole[:, g.x] & ~solid[:, g.x])[0][-1]) + 1; foot = float(G_[g.x]); deep = float(G.INSIDE.get(id, 231))
    st = dict(low=FEET, slope=True); land = lambda x: min(st["low"], float(G_[int(np.clip(round(x), 0, s.w - 1))])) if st["slope"] else st["low"]; h = E.Hero(g.x + side * 96, land); h.facing = -side; h.place(h.x, land(h.x)); _back[0] = False; out = []; b = 0; dark = 0.; inside = False; tell = None
    def shot():
        cam = int(np.clip(round(h.x) - 240, 0, s.w - 480)); d = lambda im: HE.put(im, h, s.L, .8, cam); im = screen(f, cam, None if inside else d, b=shot.b, inner=d if inside else None)
        if dark: im = Image.blend(im, Image.new("RGB", im.size, "#0d141b"), dark)
        elif tell: plate_(im, tell[0], g.x - cam, 249, tell[1])
        out.append(im); shot.b += 1
    shot.b = 0 if id != "cat" else 52
    def run(sec, each=None):
        n = round(sec * 60)
        for i in range(n):
            if each: each((i + 1) / n)
            h.step(1 / 60); run.t += 1
            if run.t % 6 == 0: shot()
    run.t = 0; near = 34 if id != "canyon" else 26; h.dir = -side; k = 0
    while (h.x - g.x) * side > (24 if id == "cat" else 1.5) and k < 400: tell = (WORDS[id], True) if abs(h.x - g.x) < near else None; run(1 / 60); k += 1
    h.dir = 0; h.vel = 0; run(.5)
    if id == "cat":                                                        # 猫没醒：睁一只眼，又睡了
        tell = ("猫睡着了", False); real = WL.when; t0 = shot.b; WL.when = lambda i, q: (5 if q - t0 < 1 else 6 if q - t0 < 17 else 5 if q - t0 < 18 else 0) if i == "cat" else real(i, q); run(2.2); WL.when = real; tell = (WORDS[id], True); run(.8); return out
    tell = None; _back[0] = True; h.vel = 0; run(.12); st["low"] = foot
    def rise(u):
        nonlocal inside
        y = round(foot + (deep - foot) * (u * u * (3 - 2 * u))); d = y - st["low"]; st["low"] = y; h.y += d; h.goal_y += d; h.walked += 44 / 60; h.anim += 1 / 90
        for l in h.legs:
            for n in ("tip", "frm", "probe", "goal"): p = getattr(l, n); setattr(l, n, (p[0], p[1] + d))
            l.nodes = [(p[0], p[1] + d) for p in l.nodes]
            if inside: q = 18; l.tip = (l.tip[0] + max(-1.5, min(1.5, float(np.clip(l.tip[0], h.x - q, h.x + q)) - l.tip[0])), l.tip[1]); l.goal = (float(np.clip(l.goal[0], h.x - q, h.x + q)), l.goal[1])
        if y <= edge + 3 and not inside: inside = True; st["slope"] = False
    run(.62, rise); run(.18)
    def fade(u):
        nonlocal dark
        dark = u
    run(.36, fade); run(.4); return out
if __name__ == "__main__":
    d = sys.argv[1]
    for id in sys.argv[2:] or WHERE:
        F_ = clip(id); q = [i.resize((960, 540), 0) for i in F_]; pal = Image.new("RGB", (480, 270 * 3)); [pal.paste(F_[k], (0, 270 * j)) for j, k in enumerate((0, len(F_) // 2, max(0, len(F_) - 10)))]; pal = pal.quantize(255, method=Image.Quantize.MEDIANCUT, dither=0); q = [i.quantize(palette=pal, dither=0) for i in q]; q[0].save(f"{d}/{id}.gif", save_all=True, append_images=q[1:], duration=100, loop=0, disposal=1)
        n = len(F_); ks = [int(v) for v in np.linspace(max(0, n - 22), n - 5, 9)]; o = Image.new("RGB", (480 * 3, 270 * 3)); [o.paste(F_[k], (i % 3 * 480, i // 3 * 270)) for i, k in enumerate(ks)]; o.save(f"{d}/{id}_帧.png"); print(id, n, "帧", flush=True)
