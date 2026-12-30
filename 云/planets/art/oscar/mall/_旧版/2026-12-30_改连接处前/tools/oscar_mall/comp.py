"""按游戏里的镜头和远近把各层拼成一屏。游戏里是 backdrop.gd、crowd.gd、front.gd、wet.gdshader 做同样的事，两边的公式要一起改。"""
import math, numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
from . import layout as L, kit, far, water, people as PP, front as FR, near
from .mid import bridge_y
from .tower import TW, TH, TX, TY
ROOT = Path(__file__).resolve().parents[3]; ART = ROOT / "planets/art/oscar/mall"
TOWER_FAR = (.80, .76, .78)                    # 站得远时楼身乘的颜色；走到跟前是 1
STEPS = [("扶梯东脚", "扶梯东口", 1386), ("扶梯西脚", "扶梯西口", 1226)]      # 下、上、只画到多高为止（上半截钻进街面底下）
def tower_k(d): return min(1, max(0, (abs(d) - 260) / 700))

class Scene:
    def __init__(s, img): s.i = img; h = Image.open(ROOT / "planets/art/hero/hero.png").convert("RGBA"); s.hero = h.crop((0, 0, 80, 76)); s.cache = {}
    def person(s, kind, f, grp, d, side=0.0):
        side = 1 - side if d < 0 else side; k = (kind, f, grp, d, side)
        if k not in s.cache:
            if isinstance(kind, str): src = s.i["律"]; w, h = src.width // 8, src.height // len(PP.LAW); r = PP.LAW.index(int(kind[2:])); im = src.crop((f % 8 * w, r * h, f % 8 * w + w, r * h + h))
            else: im = s.i["人"].crop((f * PP.CW, kind * PP.CH, f * PP.CW + PP.CW, kind * PP.CH + PP.CH))
            im = PP.tone(im, PP.dye(grp, 0 if isinstance(kind, str) else kind), side); s.cache[k] = im.transpose(0) if d < 0 else im
        return s.cache[k]
    def view(s, cx, cy, hero=None, t=0.0, front=True, people=True, fall=True):
        o = Image.new("RGBA", (480, 270), (3, 3, 4, 255))
        def put(im, x, y):
            if im is None or x >= 480 or y >= 270 or x + im.width <= 0 or y + im.height <= 0: return
            a = im.crop((max(0, -x), max(0, -y), min(im.width, 480 - x), min(im.height, 270 - y))); o.alpha_composite(a, (max(0, x), max(0, y)))
        for n in ("天", "远", "中"): sx, sy = far.LAYERS[n]; put(s.i.get(n), -round(cx * sx), -round(cy * sy))
        d = L.MID - (cx + 240); k = tower_k(d); tw = s.i["塔"]
        if k > 0:
            q = round(k * 6); 
            if ("塔", q) not in s.cache: a = np.array(tw).astype(float); a[..., :3] *= [1 - (1 - v) * q / 6 for v in TOWER_FAR]; s.cache[("塔", q)] = Image.fromarray(a.astype(np.uint8))
            tw = s.cache[("塔", q)]
        put(tw, 240 + L.tower_dx(d) - TX, TY - cy)
        sx, sy = far.LAYERS["后"]; put(s.i.get("后"), -round(cx * sx), -round(cy * sy)); put(s.i["main"], -cx, -cy)
        if "水" in s.i: f = int(t * 12) % 12; put(s.i["水"].crop((f % 3 * water.W, f // 3 * water.H, f % 3 * water.W + water.W, f // 3 * water.H + water.H)), water.X0 - cx, water.Y0 - cy)
        if people:
            for m in PP.MOVERS:
                kind, x0, x1, y, v, p0, g = m; u = (p0 * 2 + t * v / (x1 - x0)) % 2; x = x0 + (x1 - x0) * (u if u < 1 else 2 - u); yy = y if y else round(bridge_y(x)) - 3; im = s.person(kind, int((x / 5) % 8), g, 1 if u < 1 else -1, PP.side_of(kit.LAMPS, x, yy)); put(im, round(x) - cx - im.width // 2, yy - cy - im.height + 1)
            for kind, x, y, dr, g in PP.STAND: im = s.person(kind, 8 + int(t * 1.2 + x) % 4, g, dr, PP.side_of(kit.LAMPS, x, y)); put(im, x - cx - im.width // 2, y - cy - im.height + 1)
        s.treads(o, cx, cy, t)
        cab, lid = s.cabs()
        for x, y, shut in ((4600, 1450, 0), (500, 1250, 1)):              # 轿厢平时停的地方；地铁口那座没打通时上下两道闸都关着
            put(cab, x - 20 - cx, y - cy - 76)
            if shut: [put(s.gate, x - 23 - cx, q - 74 - cy) for q in (1250, 1750)]
        if hero: hx, hy = hero; put(s.hero_img(), hx - cx - 40, hy - cy - 63)
        for x, y in ((4600, 1450), (500, 1250)): put(lid, x - 20 - cx, y - cy - 76)
        put(s.i.get("near"), -cx, -cy)
        o = s.wet(o, cx, cy, t)
        if fall: s.rain(o, cx, cy, t)
        if front and hero:
            for n, x, dx, y, up in FR.PLACE:
                if abs(hero[1] - y) > 44: continue
                im = s.i["前_" + n]; ax, ay = FR.spot(n, x, dx, y, up, im.height)
                sx = 240 + dx - (cx + 240 - x) * FR.SP - im.width / 2; put(im, round(sx), round(ay - cy))
        return o
    def cabs(s):
        if not hasattr(s, "cab"): from . import lift; s.cab, s.lid = lift.cab().image(), lift.cab_front().image(); s.gate = lift.gate().image().crop((0, 0, lift.GATEW, lift.GATEH))
        return s.cab, s.lid
    def treads(s, o, cx, cy, t):
        """扶梯的梯级：一级一级往上走。life.gd 里照样画一遍"""
        d = ImageDraw.Draw(o)
        for a, b, top in STEPS:
            (x0, y0), (x1, y1) = L.N[a], L.N[b]; n = int(abs(x1 - x0) / 12)
            for i in range(n):
                u = (i + (t * 2.2) % 1) / n; x, y = round(x0 + (x1 - x0) * u) - cx, round(y0 + (y1 - y0) * u) - cy
                if y + cy < top: continue
                d.rectangle((x - 6, y - 5, x + 5, y + 2), fill=(20, 24, 23, 255)); d.rectangle((x - 6, y - 5, x + 5, y - 5), fill=(66, 74, 68, 255)); d.rectangle((x - 6, y - 4, x - 6, y + 2), fill=(10, 12, 12, 255))
    def hero_img(s):
        if "hero" not in s.cache:
            im = s.hero.copy(); a = np.array(im); 
            for x0, s0 in ((30, -1), (35, 0), (40, 1), (45, 0), (49, 1)):      # 触手：游戏里是另外画的，这里只占个位置
                for y in range(54, 63): xx = x0 + s0 * (y - 54) // 3; a[y, xx:xx + 4] = (112, 52, 38, 255)
            a = np.where((np.array(im)[..., 3:] > 0), np.array(im), a); s.cache["hero"] = Image.fromarray((a * np.array([.86, .82, .80, 1])).astype(np.uint8))
        return s.cache["hero"]
    def wet(s, o, cx, cy, t):
        """湿地。积水是一汪一汪的扁透镜形，里头照得清楚、只跟着水轻轻错开；汪和汪之间是湿石板，只有淡淡一层，竖着拖长。wet.gdshader 里是同一套"""
        a = np.array(o).astype(np.int32); src = a.copy()
        for x0, x1, y in near.WET:
            g = y - cy
            if g < 2 or g > 268: continue
            X = np.arange(max(0, x0 - cx), min(480, x1 - cx))
            if not len(X): continue
            w = X + cx
            for d in range(1, 24):
                r = g + d
                if r > 269: break
                e = np.abs(d - 11.5) / 11.5; pool = np.sin(w * .023 + y * .7) + .8 * np.sin(w * .0141 + y * 1.3) - e * e * 1.3 + .45 + .12 * np.sin(w * .31 + d) > 0
                band = d // 3; off = int(math.floor(math.sin(band * 2.1 + t * 1.4) * (.5 + d * .07) + .5)); sy = max(0, int(round(g + 1 - d * (1.5 + d * .10))))
                sm = src[max(0, sy - 9), :, :3] * .5 + src[sy, :, :3] * .5; xi = np.clip((X // 3) * 3 + 1, 0, 479); q = np.where(pool[:, None], src[sy, np.clip(X + off, 0, 479), :3], sm[xi])
                lum = q @ np.array([77, 151, 28]) / 256; k = np.where(pool, .92 - d * .014, .34 - d * .008) * np.where(lum > 60, 1.12, 1)
                edge = pool & ~np.roll(pool, 1) | pool & ~np.roll(pool, -1)
                a[r, X, :3] = np.clip(np.floor((a[r, X, :3] * np.where(pool, .30, .80)[:, None] + q * k[:, None] + edge[:, None] * 6) / 5 + .5) * 5, 0, 255)
        return Image.fromarray(a.astype(np.uint8)).copy()
    def rain(s, o, cx, cy, t):
        p = o.load()
        for i in range(46):
            x = (i * 97 + int(t * 40) * 3) % 520 - 20; v = 250 + i % 5 * 30; y = int((i * 61 + t * v) % 300) - 20; wx = x + cx
            if y + cy > L_dry(wx): continue
            for k in range(7 + i % 4):
                xx, yy = x - k // 3, y + k
                if 0 <= xx < 480 and 0 <= yy < 270 and yy + cy < L_dry(wx): c = p[xx, yy]; p[xx, yy] = (min(255, c[0] + 15), min(255, c[1] + 16), min(255, c[2] + 15), 255)
def L_dry(x):
    """雨下到多高为止：头顶第一块板"""
    for a, b, y in L.DRY:
        if a <= x < b: return y
    for a, b, y in near.WET:
        if a <= x < b: return y + 10
    return 1200
def shot(sc, name, **k):
    x, y, up = L.SHOTS[name]; cx, cy = L.cam_of(x, y, up); return sc.view(cx, cy, (x, y) if up < 100 else None, **k)
