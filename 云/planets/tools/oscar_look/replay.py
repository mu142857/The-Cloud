"""不开 Godot 看游戏里的样子：只读导出的成品（blocks/、动_*.png、路人.png、oscar_mall_life.json……），照 scripts/oscar_mall/ 的公式拼一屏。
图和数据对不齐、少导出一张，这里都会露出来。复查用它，不用 stage.py 的预览。"""
import json, math, numpy as np
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw
from . import depth as D, light as LI
P = Path(__file__).resolve().parents[2]; A = P / "art/oscar/mall"
sm = lambda a, b, v: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (v - a) / (b - a)))); rnd = lambda v: math.floor(v + .5)
class Game:
    def __init__(s, back=None):
        """back：改了背景还没导出，先从那个文件夹拿那几张底图看"""
        s.back = Path(back or A)
        s.d = json.loads((P / "data/oscar_mall_life.json").read_text()); s.p = lru_cache(None)(lambda n: Image.open(A / f"{n}.png").convert("RGBA")); s.main = Image.new("RGBA", (4800, 1860)); s.near = s.main.copy()
        for q in json.loads((P / "data/maps/oscar_mall.json").read_text())["blocks"]:
            for n in ("main", "near"): getattr(s, n).paste(Image.open(A / "blocks" / q["id"] / f"{n}.png").convert("RGBA"), tuple(q["at"]))
        s.hero = Image.open(P / "art/hero/hero.png").convert("RGBA").crop((0, 0, 80, 76)); s.t = 0; s.bk = lru_cache(None)(lambda n: Image.open(s.back / f"{n}.png").convert("RGBA"))
        s.lit = lambda im, x, y: LI.rim(im, LI.warmth(s.d["glow"]["rows"], x, y)); s.show = None                  # show：只画哪几层，拆开看用
    def cam(s, x, y, gaze=0.0):
        cx, cy = min(max(x - 200, 0), 4320), min(max(y - 203, 0), 1590)
        if 1800 < x < 3000: cy -= 19 * min(1, max(0, min((1190 - y) / 150, (y - 880) / 110)))
        return rnd(cx), rnd(cy + (min(D.CROWN, cy) - cy) * sm(0, 1, gaze))
    def view(s, cx, cy, hero=None, t=0.0, front=True, lifts=None, wet=True):
        d = s.d; o = Image.new("RGBA", (480, 270), (3, 3, 4, 255)); s.t = t
        def put(im, x, y):
            x, y = rnd(x), rnd(y)
            if x < 480 and y < 270 and x + im.width > 0 and y + im.height > 0: o.alpha_composite(im.crop((max(0, -x), max(0, -y), min(im.width, 480 - x), min(im.height, 270 - y))), (max(0, x), max(0, y)))
        cell = lambda n, i, w, j=0, h=None: s.p(n).crop((i * w, j * (h or 0), i * w + w, (j + 1) * h if h else s.p(n).height))
        T = d["tower"]; on_ = lambda n: not s.show or n in s.show
        [put(s.bk(n), *D.at(n, cx, cy)) for n in D.BACK if on_(n)]; on_("塔") and put(LI.haze_tower(s.bk("塔"), cx), *D.tower(cx, cy, *T["at"]))
        if not on_("街"): return o.convert("RGB")
        put(s.main, -cx, -cy)
        W = d["water"]; f = int(t * 12) % 12; ww, wh = s.p("水").width // 3, s.p("水").height // 4; put(cell("水", f % 3, ww, f // 3, wh), W["at"][0] - cx, W["at"][1] - cy)
        # 小动静
        F = d["stir"]; dr = ImageDraw.Draw(o); on = lambda x, y: -400 < x - cx < 520 and -120 < y - cy < 290
        for x, y, *r in F["revolve"]: on(x, y) and put(cell("动_旋转门", int(t * 3 + x) % 8, 45), x - 2 - cx, y - cy)
        for x, y, *r in F["pole"]: on(x, y) and put(cell("动_彩筒", int(t * 9) % 15, 13), x - 6 - cx, y - cy)
        for x, y, *r in F["coin"]: on(x, y) and put(cell("动_币", int(t * 8 + 2) % 16, 52), x - 25 - cx, y - 24 - cy)
        for x, y, *r in F["cloth"]: on(x, y) and put(s.p("动_旗"), x - 3 - cx, y - 2 - cy)
        for x, y, w_ in F["ticker"]:
            if on(x, y):
                tp = s.p("动_行情带"); im = Image.new("RGBA", (w_, tp.height)); u = 0; a0 = int(t * 26) % tp.width
                while u < w_: g = tp.crop((a0, 0, tp.width, tp.height)); im.paste(g, (u, 0)); u += g.width; a0 = 0
                put(im, x - cx, y - cy)
        for x, y, n in F["drop"]:
            if on(x, y): an = math.sin(t * 2.2 + x) * .09; X, Y = rnd(x + math.sin(an) * (n + 5)), rnd(y + math.cos(an) * (n + 5)); dr.line((x - cx, y - cy, X - cx, Y - 6 - cy), fill=(176, 104, 66)); put(s.p("动_挂灯"), X - 6 - cx, Y - 8 - cy)
        for x, y, n in F["sign"]: on(x, y) and put(s.p("动_" + n), x - 13 - cx, y - cy)
        for x, y in F["flame"]: on(x, y) and put(cell("动_火苗", int(t * 7 + x * .37) % 4, 6), x - 1 - cx, y - 9 - cy)
        for x, y in F["steam"]:
            for i in range(5):
                u = (t * .36 + i * .2 + math.sin(i * 7 + x) * .06) % 1; r = rnd(3.6 * math.sin(math.pi * min(1, u * 1.08))); X, Y = rnd(x + math.sin(u * 5 + x) * 4 * u + i % 2 * 2) - cx, rnd(y - 4 - u * 28) - cy; c = ((150, 128, 132), (128, 108, 116), (104, 88, 98))[min(2, int(u * 3))]
                if r >= 1: dr.rectangle((X - r, Y - 1, X + r - 1, Y), fill=c); r > 1 and dr.rectangle((X - r + 1, Y - r + 1, X + r - 2, Y + r - 2), fill=c)
        # 人
        H = d["people"]; w, h = H["cell"]
        for n, x, y, *_ in H["stand"]: I = H["idle"]; n = n * I + int((t * .27 * (1 + x * .13 % .4) + x * .37) % 1 * I); on(x, y - 80) and put(cell("路人", n % H["cols"], w, n // H["cols"], h), x - w / 2 - cx, y + 1 - h - cy)
        w, h = H["walk_cell"]; rows = s.p("赶路").height // h // 2
        for step, r, x0, x1, y, v, p, *_ in H["movers"]:
            u = (p * 2 + t * v / (x1 - x0)) % 2; x = x0 + (x1 - x0) * (u if u < 1 else 2 - u); fc = 1 if u < 1 else -1
            if y < 0: b = H["bridge"]; y = next(rnd(q[1] + (z[1] - q[1]) * (x - q[0]) / (z[0] - q[0])) for q, z in zip(b, b[1:]) if q[0] <= x <= z[0])
            if not on(x, y - 80): continue
            pull = tot = 0
            for lx, ly in H["lamps"]:
                if y - 150 <= ly <= y: g = lx - x; m = 1 / (1 + (g / 90) ** 2); pull += m * g / (abs(g) + 24); tot += m
            sd = math.floor(min(1, max(0, .5 + pull / tot * 1.6)) * 4 + .5) / 4 if tot else 0; sd = sd if fc > 0 else 1 - sd; i = math.floor(x * fc / step) % H["walk"]; im = Image.blend(cell("赶路", i, w, r, h), cell("赶路", i, w, r + rows, h), sd); put(s.lit(im if fc > 0 else im.transpose(0), x, y), x - w / 2 - cx, y + 1 - h - cy)
        for x0, y0, x1, y1, top, *_ in d["steps"]["list"]:
            n = int(abs(x1 - x0) / 12)
            for i in range(n):
                u = (i + (t * 3.5) % 1) / n; x, y = rnd(x0 + (x1 - x0) * u), rnd(y0 + (y1 - y0) * u)
                if y >= top: x -= cx; y -= cy; dr.rectangle((x - 6, y - 5, x + 5, y + 2), fill=(43, 52, 66)); dr.rectangle((x - 6, y - 5, x + 5, y - 5), fill=(125, 151, 165)); dr.rectangle((x - 6, y - 4, x - 6, y + 2), fill=(26, 28, 42))
        hands = []
        for q in d["lifts"]:
            y = (lifts or {}).get(q["x"], q["stops"][0] if q["lock"] else q["stops"][-1]); x = q["x"]; at = y - 76; put(s.p("配重"), x + 11 - cx, q["stops"][0] - 60 + (q["stops"][-1] - y) * .94 - cy); top = q["stops"][0] - 88
            for z in (-3, 3): at > top and dr.rectangle((x + z - cx, top - cy, x + z - cx, at - cy), fill=(120, 74, 56))
            put(s.p("轿厢"), x - 20 - cx, at - cy)
            for g in q["stops"]:
                put(cell("闸门", 5 if abs(y - g) < 5 and not (q["lock"] and g == q["stops"][0]) else 0, 46), x - 23 - cx, g - 74 - cy)
            hands += [(a, b, (q["stops"][-1] - y) / (q["stops"][-1] - q["stops"][0])) for a, b in F["needle"] if abs(a - x) < 2]
        lid = [(q["x"], (lifts or {}).get(q["x"], q["stops"][0] if q["lock"] else q["stops"][-1])) for q in d["lifts"]]
        if hero: put(s.lit(s.hero, *hero), hero[0] - cx - 40, hero[1] - cy - 58)
        [put(s.p("轿厢_前"), x - 20 - cx, y - 76 - cy) for x, y in lid]; put(s.near, -cx, -cy); dr = ImageDraw.Draw(o)
        for x, y, u in hands: a = math.pi * (.9 - .8 * u); dr.line((x - cx, y - cy, x - cx + math.cos(a) * 15, y - cy - math.sin(a) * 15), fill=(78, 22, 36), width=2)
        if wet: o = s.wet(o, cx, cy, t)
        if front and hero:
            K = d["front"]
            for n, x, dx, lv, y in K["place"]:
                if abs(hero[1] - lv) <= 44:
                    im = s.p("前_" + n); X, Y = D.front(cx, cy, x, dx, y, lv, im.width); R = K["kinds"][n].get("rows", [])
                    if any("#" in w_[max(0, (hero[0] - cx - 13 - X) // 8):max(0, -(-(hero[0] - cx + 13 - X) // 8))] for w_ in R[max(0, (hero[1] - cy - 60 - Y) // 8):max(0, -(-(hero[1] - cy - 14 - Y) // 8))]): im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * .3)))      # 挡到她身上就变淡，同 fore.gd
                    put(im, X, Y)
        return o.convert("RGB")
    def wet(s, o, cx, cy, t):
        """wet.gdshader 逐句照搬"""
        a = np.array(o)[..., :3].astype(float); L = np.array([.3, .59, .11]); out = a.copy()
        for x0, x1, y, dep in s.d["wet"]:
            g = y - cy
            if not 4 <= g <= 268: continue
            sq = min(1.7 if dep > 30 else 2.2, (g - 2) / dep); X = np.arange(max(0, x0 - cx), min(480, x1 - cx))
            for d in range(2, dep):
                r = g + d; row = math.floor(g - 1 - (d - 1) * sq)
                if r > 269 or row < 1 or not len(X): continue
                off = math.floor(math.sin(d // 3 * 1.7 + t * 1.3) * (.5 + d * .05) + .5); f = .74 - d / dep * .26; base = a[r, X] @ L; need = np.maximum(base + 5, 43 + (38 if d % 7 > 5.5 else 0)); at = lambda k: np.maximum(a[row, np.clip(X + off + k, 0, 479)], a[row - 1, np.clip(X + off + k, 0, 479)]); hot = lambda k: at(k) @ L * f > need
                run = np.zeros(len(X)); R = np.ones(len(X), bool); Q = R.copy()
                for k in range(4):
                    R &= hot(k); run += R
                    if k: Q &= hot(-k); run += Q & (run > 0)
                z = (np.abs(base - (94 if d < 3 else 60)) < 26) & (run >= 4) & hot(0) & (at(0)[:, 1] > at(0)[:, 0] * .52); out[r, X[z]] = np.clip(np.floor(at(0) * f * [1.08, .9, .84] / 9 + .5) * 9, 0, 255)[z]
        return Image.fromarray(out.astype(np.uint8)).convert("RGBA")
    def at(s, x, y, gaze=0.0, **k): return s.view(*s.cam(x, y, gaze), (x, y), **k)
