"""把新画的各层按游戏里的镜头拼成一屏。公式和 scripts/oscar_mall/ 一致，改一处要改两处。"""
import math, numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
from . import back as BK, light as LI, gold, ground as GR, rails, fore as FR, jets, folk, lifts
from .kit import M
from .fx import FX
from . import stir as ST
from . import plane as PL, rock
from . import bridge as BR, west as WE, east as EA, depth as D
from oscar_mall import layout as L
from oscar_mall.comp import ROOT, STEPS
UP = 19                                                                # 站在高台上镜头往上让一点，喷泉和金楼才装得下；走台阶时慢慢让出来
def lift_of(x, y): return UP * min(1, max(0, min((1190 - y) / 150, (y - 880) / 110))) if 1800 < x < 3000 else 0
def dusk(c, d=1.2):
    a = c.m == M["stone"]; c.l[a] = 5 + (c.l[a] - 5) * 1.3 - d; b = np.isin(c.m, [M[n] for n in ("wine", "wood", "cloth", "skin")]); c.l[b] -= d * .7; return c
def layers():
    GR.RAILS.clear()
    PL.CITY[0] = False; i = {n: im for n, im in BK.draw().items()}; i["塔"] = gold.draw().image(); PL.CITY[0] = True; m = Image.new("RGBA", (L.W, L.H)); FX.clear()
    def mk(f):
        PL.here(f.__name__); c, x, y = f(); assert (x, y) == PL.ORG[f.__name__], f.__name__ + " 的位置和 plane.ORG 对不上"; return rock.image(dusk(c)), (x, y)
    def lay(f, clear=(), hole=()):                                    # clear：这张图里不要的几块；hole：先把已经画好的街面挖空
        n = len(FX); im, at = mk(f); [q.__setitem__(slice(1, 3), [q[1] + at[0], q[2] + at[1]]) for q in FX[n:]]; im = im.copy()
        for x0, y0, x1, y1 in clear: im.paste(Image.new("RGBA", (x1 - x0, y1 - y0)), (x0 - at[0], y0 - at[1]))
        for x0, y0, x1, y1 in hole: m.paste(Image.new("RGBA", (x1 - x0, y1 - y0)), (x0, y0))
        m.alpha_composite(im, at)
    for f in (BR.skyway, EA.vault_hall, EA.service): lay(f)
    lay(GR.street, ((2890, 1236, 2980, 1403),)); lay(EA.offices); lay(EA.gallery); lay(EA.gold_street); lay(EA.viaduct, hole=((3132, 1400, 3240, 1590),)); lay(GR.plaza); lay(WE.roofs); lay(PL.passage, hole=((1786, 1237, 2866, 1380),))
    lay(GR.arcade, ((0, 1380, 1860, 1402), (0, 1402, 700, 1616), (1764, 1590, 1860, 1616))); lay(PL.under, hole=((0, 1764, 1500, 1860), (1500, 1606, 1806, 1860), (1806, 1650, 2860, 1860), (2866, 1606, 4664, 1860))); lay(PL.under_w); lay(PL.under_e); lay(PL.dock, hole=((4216, 1366, 4330, 1590), (4330, 1366, 4342, 1450), (4330, 1472, 4342, 1590), (4342, 1474, 4664, 1590))); lay(PL.gap, hole=((1702, 1402, 1866, 1590),)); lay(WE.hatch); lay(WE.old_street); lay(WE.roofsteps); lay(GR.kerb); lay(GR.stair_up); lay(EA.stairs_east, hole=((3140, 1286, 3200, 1350),)); lay(BR.head_w); lay(BR.head_e)
    n = len(FX); ha, at = mk(GR.hall); [q.__setitem__(slice(1, 3), [q[1] + at[0], q[2] + at[1]]) for q in FX[n:]]; ha.paste(Image.new("RGBA", (868, 22)), (0, 0)); ha.paste(Image.new("RGBA", (1500 - 952, 22)), (952, 0)); ha.paste(Image.new("RGBA", (84, 3)), (868, 0)); m.paste(Image.new("RGBA", (76, 19)), (868, 1593)); m.alpha_composite(ha, at)
    PL.caps(m, lambda c: rock.image(dusk(c)))                             # 楼板和线脚的断头，一处一块端头石
    i["main"] = m; n = Image.new("RGBA", (L.W, L.H))
    for f in (rails.mid, rails.east, rails.tops, rails.sky): k = len(FX); c, x, y = f(); [q.__setitem__(slice(1, 3), [q[1] + x, q[2] + y]) for q in FX[k:]]; n.alpha_composite(c.image(), (x, y))
    for x, y0, y1 in ((4600, 1046, 1072), (4600, 1231, 1258), (500, 1251, 1273), (500, 1591, 1621)): q = (x - 31, y0, x + 32, y1); s = m.crop(q); s.alpha_composite(n.crop(q)); n.paste(s, q)      # 电梯井穿过楼板的那一截挡在前面：轿厢、钢索、人都从楼板后头过
    i["露天"] = m; s = LI.Street(m, n); i["main"], i["near"], i["光照"] = s.main, s.near, s; i["水"] = jets.sheet()
    i["fx"] = [list(q) for q in FX if q[0] != "globe" or 0 <= q[1]]; FX.clear()
    for k, f in FR.PIECES.items(): i["前_" + k] = f().image()
    PL.CITY[0] = False; i["动"] = ST.sheets(); PL.CITY[0] = True
    return i
from .cast import STAND, WET
def wet(o, cx, cy, t):
    """湿石板上的倒影，照定调一：把亮的东西原色倒过来，压暗几档，不和石头混色（混了会发绿发灰）；一段一段左右错开，石缝和镶的金线照样看得见。wet.gdshader 里是同一套"""
    a = np.array(o).astype(np.int32); src = a.copy(); W3 = np.array([77, 151, 28]); TINT = np.array([1.08, .9, .84])      # 沉下去的金色往铜红走，不发绿
    for x0, x1, y, dep in WET:
        g = y - cy; X = np.arange(max(0, x0 - cx), min(480, x1 - cx)); K_ = 1.7 if dep > 30 else 2.2
        if g < 4 or g > 268 or not len(X): continue
        K_ = min(K_, (g - 2) / dep)                                    # 上头露出来的不够照满整块地，就压扁一点，不从半截断掉
        for d in range(2, dep):
            r = g + d
            if r > 269: break
            off = int(round(math.sin(d // 3 * 1.7 + t * 1.3) * (.5 + d * .05))); s = int(g - 1 - (d - 1) * K_)
            if s < 1: break
            q = np.maximum(src[s, np.clip(X + off, 0, 479), :3], src[s - 1, np.clip(X + off, 0, 479), :3]); lum = q @ W3 / 256; b = a[r, X, :3] @ W3 / 256; f = .74 - d / dep * .26
            on = (lum * f > np.maximum(b + 5, 43 + (d % 7 == 6) * 38)) & (np.abs(b - np.median(b)) < 26); e = np.flatnonzero(np.diff(np.concatenate(([0], on.astype(int), [0]))))
            for p, z in zip(e[::2], e[1::2]):
                if z - p < 4: on[p:z] = False                           # 太碎的不照
            v = np.floor(q * f * TINT / 9 + .5) * 9; a[r, X[on], :3] = v[on]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).copy()
class Scene:
    def __init__(s, img=None):
        s.i = img or layers(); h = Image.open(ROOT / "planets/art/hero/hero.png").convert("RGBA"); s.hero = h.crop((0, 0, 80, 76)); s.cache = {}
    def person(s, k, step, face, lit, warm):
        q = (k, round(step, 1), face, lit, warm)
        if q not in s.cache: s.cache[q] = folk.person(k, step, face, lit, warm, .1, .5).image()
        return s.cache[q]
    def view(s, cx, cy, hero=None, t=0.0, front=True, people=True):
        o = Image.new("RGBA", (480, 270), (3, 3, 4, 255))
        def put(im, x, y, w=o):
            x, y = round(x), round(y)
            if x >= 480 or y >= 270 or x + im.width <= 0 or y + im.height <= 0: return
            w.alpha_composite(im.crop((max(0, -x), max(0, -y), min(im.width, 480 - x), min(im.height, 270 - y))), (max(0, x), max(0, y)))
        for n in D.BACK: put(s.i[n], *D.at(n, cx, cy))
        put(LI.haze_tower(s.i["塔"], cx), *D.tower(cx, cy, gold.TX, gold.TY)); put(s.i["main"], -cx, -cy)
        f = int(t * 12) % 12; w, h = jets.W, jets.H; put(s.i["水"].crop((f % 3 * w, f // 3 * h, f % 3 * w + w, f // 3 * h + h)), jets.X0 - cx, jets.Y0 - cy)
        if people: o = ST.paint(o, s.i["动"], s.i["fx"], cx, cy, t); [put(s.person(k, 0, fc, lit, wm), x - cx - 48, y - cy - 98) for k, x, y, fc, lit, wm in STAND]
        dr = ImageDraw.Draw(o)
        for a, b, top in STEPS:
            (x0, y0), (x1, y1) = L.N[a], L.N[b]; n = int(abs(x1 - x0) / 12)
            for i in range(n):
                u = (i + (t * 2.2) % 1) / n; x, y = round(x0 + (x1 - x0) * u) - cx, round(y0 + (y1 - y0) * u) - cy
                if y + cy >= top - 0: dr.rectangle((x - 6, y - 5, x + 5, y + 2), fill=(43, 52, 66, 255)); dr.rectangle((x - 6, y - 5, x + 5, y - 5), fill=(125, 151, 165, 255)); dr.rectangle((x - 6, y - 4, x - 6, y + 2), fill=(26, 28, 42, 255))
        for x, y in ((500, 1250), (500, 1750), (4600, 1450), (4600, 1230), (4600, 1045)): put(s.gate(), x - 23 - cx, y - 74 - cy)
        if hero: put(s.hero_img(), hero[0] - cx - 40, hero[1] - cy - 58)
        put(s.i["near"], -cx, -cy); o = ST.paint(o, s.i["动"], s.i["fx"], cx, cy, t, True); o = wet(o, cx, cy, t); w = None
        def put(im, x, y, w=o):
            x, y = round(x), round(y)
            if x >= 480 or y >= 270 or x + im.width <= 0 or y + im.height <= 0: return
            w.alpha_composite(im.crop((max(0, -x), max(0, -y), min(im.width, 480 - x), min(im.height, 270 - y))), (max(0, x), max(0, y)))
        if front and hero:
            for n, x, dx, y, up in FR.PLACE:
                if abs(hero[1] - y) > 20: continue
                im = s.i["前_" + n]; ay = FR.spot(n, x, dx, y, up, im.height)[1]; put(im, *D.front(cx, cy, x, dx, ay, y, im.width))
        return o
    def gate(s):
        if "gate" not in s.cache: s.cache["gate"] = lifts.gate().image().crop((0, 0, lifts.GATEW, lifts.GATEH))
        return s.cache["gate"]
    def hero_img(s): return s.hero
def shot(sc, x, y, up=0, **k): cx, cy = L.cam_of(x, y, up + lift_of(x, y)); return sc.view(cx, cy, (x, y) if up < 100 else None, **k)
