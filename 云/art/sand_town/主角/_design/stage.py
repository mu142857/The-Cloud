"""把主角放进真的砂岩星球画面：背景用 cloud_steam/tools/town_map.py（--newlook，远景按速度走），太阳照 scripts/sun_body.gdshader 的算法。只读那边，不写。"""
import json, os, sys, math
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
C = Path(__file__).resolve().parents[5] / "cloud_steam"; sys.path[:0] = [str(C / "tools"), str(Path(__file__).parent)]
from hero_sim import CO, CW, CH, FOOT
_o, _k = Image.open, {}
def _open(f, *a):                                                     # 一帧一帧地拼，图只读一次
    if f not in _k: _k[f] = _o(f, *a); _k[f].load()
    return _k[f]
class Stage:
    def __init__(s, x, y, blocks):
        argv = sys.argv; sys.argv = ["town_map.py", "屏", str(x), str(y), "--newlook"]; Image.open = _open
        import town_map as T; sys.argv = argv; s.T = T; T.B = [b for b in T.B if b["id"] in blocks]
        T.X0 = min(b["x"] for b in T.B) - 480; T.Y0 = min(b["y"] for b in T.B) - 200; T.W = max(b["x"] + b["w"]["size"][0] for b in T.B) - T.X0 + 480; T.H = max(b["y"] + b["w"]["size"][1] for b in T.B) - T.Y0 + 200
        s.floor = s.who = s.open = None; s.front = []; real = T.wides
        def wides(im, slots, open_):                                  # 影子落在地面上、小物件后面；人站在前墙、小物件前面，前景后面：和 town.gd 的 Z.player 一个位置
            if slots == [["main", 2]] and s.floor: s.floor(im)
            if slots == [["main", 8]] and s.who: s.who(im)
            real(im, slots, open_)
        T.wides = wides
    def shot(s, h, G, open_=False, look=(0, -26), cam=None, raw=False):
        """h = 主角（h.last 是刚画的那张），G(x) = 地面在哪。镜头照 main.gd 跟着人；返回整屏 480×270"""
        T = s.T; cx, cy = cam or (h.px + look[0] - 240, h.py + look[1] - 134); T.SHOT = T.CAM = [cx, cy]; X, Y = cx - T.X0, cy - T.Y0; at = s.sun(cx, cy); to = at[0] - h.px
        def floor(big): b = big.crop((X, Y, X + 480, Y + 270)); big.paste(shadow(b.convert("RGB"), h, cx, cy, to, G, s.thing).convert("RGBA"), (X, Y))
        s.floor = floor
        def who(big):
            q = np.array(big.crop((int(at[0]) - T.X0 - 12, int(at[1]) - T.Y0 - 12, int(at[0]) - T.X0 + 12, int(at[1]) - T.Y0 + 12)).convert("L")); e = float((q > 235).mean()) if q.size else 0.; in_view = -40 < at[0] - cx < 520 and -40 < at[1] - cy < 310      # 太阳露出来几成：被坡、房子、远处的沙丘挡住就暗下去
            e = min(1, e * 1.6) if in_view else 0.; s.open = e if s.open is None else s.open + (e - s.open) * .22
            T.put(big, Image.fromarray(h.last if raw else lit(h.last, (h.px, h.py), at, HERO, eyes=EYE, open_=s.open)), h.px - CO[0] - T.X0, h.py - CO[1] - T.Y0)
            for f, p, m in s.front: T.put(big, Image.composite(_open(f).crop(p[2:]), Image.new("RGBA", m.size), m), p[0] - T.X0, p[1] - T.Y0)      # 摆在路前头的罐子盖住她
        s.who = who
        s.at = (cx, cy); return T.whole(open_).crop((X, Y, X + 480, Y + 270)).convert("RGB")
    def thing(s, x, y):
        """主层在这一点有没有画东西：地面线上面还有，就是坡上立着的罐子、木桩"""
        for b in s.T.B:
            i, j = int(x - b["x"]), int(y - b["y"]); f = C / "art/newlook/areas" / b["id"] / "main.png"
            if not f.exists(): continue
            m = _open(f)
            if 0 <= i < m.width and 0 <= j < m.height and m.mode == "RGBA" and m.getpixel((i, j))[3] > 127: return True
        return False
    def sun(s, cx, cy):
        S = json.loads((C / "data/sky.json").read_text()); W = S["走法"]["地上"]; s.T.SHOT = s.T.CAM = [cx, cy]; x, y, _ = s.T.sky_at(); g = next(q for q in W["段"] if x < q["到"]); v = S["图"]["天"]["速"]
        return cx + g["日"][0] - rn((x - g["起"]) * v[0]), cy + g["日"][1] - rn((y - 181) * v[1])
def cut(block, box, poly):
    """从主层里剪下一件摆在路前头的东西：box = 块里的 [x0, y0, x1, y1]，poly = 它的轮廓"""
    from PIL import ImageDraw
    at = next(b["at"] for b in json.loads((C / "data/maps/sand.json").read_text())["blocks"] if b["id"] == block); f = C / "art/newlook/areas" / block / "main.png"; m = Image.new("1", (box[2] - box[0], box[3] - box[1])); ImageDraw.Draw(m).polygon([(x - box[0], y - box[1]) for x, y in poly], fill=1); return f, (at[0] + box[0], at[1] + box[1], *box), m
def pots():
    """碎瓦坡上摆在路前头的两个罐子：缝着线的大罐、绿罐"""
    return [cut("sand_yaopo", [1356, 508, 1394, 550], [(1364, 511), (1373, 511), (1388, 513), (1387, 519), (1391, 526), (1391, 536), (1388, 543), (1384, 548), (1364, 548), (1360, 542), (1358, 533), (1359, 522), (1363, 518)]),
            cut("sand_yaopo", [1532, 626, 1558, 654], [(1544, 628), (1554, 632), (1553, 638), (1555, 643), (1550, 651), (1538, 650), (1533, 644), (1536, 634), (1543, 631)])]
def legs(h):
    """每条触手：(离身子正中多远, 根到尖儿的直线多长, 弯了多少：离那条直线最远的一点 ÷ 直线长)"""
    out = []
    for l in h.legs:
        n = np.array(h.shape(l)); v = n[-1] - n[0]; d = abs(v); out.append((abs(n[-1].real - h.x), d, float(abs(((n - n[0]) * np.conj(v)).imag).max() / d / d) if d > 1 else 1))
    return out
def rn(v): return math.copysign(math.floor(abs(v) + .5), v)
# ---------------------------------------------------------------- 地面：和 scripts/ground.gd 一样，路的直线 + 量出来的差
def floors(block, nos):
    import fresh
    at = next(b["at"] for b in json.loads((C / "data/maps/sand.json").read_text())["blocks"] if b["id"] == block); w = fresh.walk(block, True); G = json.loads((C / "data/ground_new.json").read_text())["paths"]; out = {}
    for n in nos:
        p = np.array(w["paths"][n]["points"], float); t = G.get(f"{block}#{n}", {}); xs = np.arange(math.ceil(p[:, 0].min()), math.floor(p[:, 0].max()) + 1); o = np.argsort(p[:, 0], kind="stable"); ys = np.interp(xs, p[o, 0], p[o, 1])
        for x, y in zip(xs, ys):
            i = int(x) - int(t.get("x", 0)); d = t["d"][i] if t and 0 <= i < len(t["d"]) else 0; out[int(x) + at[0]] = rn(y) + d + at[1]
    return out
# ---------------------------------------------------------------- 太阳照在身上：sun_body.gdshader 晒得到的那一支，一步不差
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
N2, N1 = np.linalg.inv(M2), np.linalg.inv(M1)
def lab(c): c = c / 255.; return np.cbrt(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ M1.T) @ M2.T
def rgb(l): c = np.clip(((l @ N2.T) ** 3) @ N1.T, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055) * 255
SUN = json.loads((C / "data/sun.json").read_text()); NOON = SUN["时段"]["noon"]
def tone(l, k): o = l[..., 1:] * k[3] + np.array(k[4:]); L = np.where(l[..., 0] > .8, l[..., 0] * k[2], np.clip(l[..., 0] * k[0] + k[1], 0, .93)); return np.dstack([L, o])
TW = json.loads((C / "data/sun/taowa.json").read_text())["块"]; MASK = {}
def light(x, y):
    """sun.gdshaderinc 的 light_at：每一点晒没晒着。返回 (挡住 R, 光柱 G, 附近几成暗 B)，0～1"""
    x, y = np.broadcast_arrays(np.floor(x).astype(int), np.floor(y).astype(int)); out = np.zeros((*x.shape, 3)); done = np.zeros(x.shape, bool)
    for g in (0, 9):
        for n, q in TW.items():
            a, b, w, h = q["框"]; m = ~done & (x >= a - g) & (y >= b - g) & (x < a + w + g) & (y < b + h + g)
            if not m.any(): continue
            if n not in MASK: MASK[n] = np.array(_o(C / f"art/sun/taowa_{n}.png").convert("RGB")) / 255.
            out[m] = MASK[n][np.clip(y[m] - b, 0, h - 1), np.clip(x[m] - a, 0, w - 1)]; done |= m
    return out
def lit(im, feet, sun, k, head=34, part=NOON, eyes=(), open_=1.):
    """sun_body.gdshader 的 fragment 整段照搬（不算屋里）。im = 主角那张（脚底在 CO），feet、sun = 槐树下坐标"""
    a = im[..., 3] > 127; c = im[..., :3].astype(float); l = lab(c); at = lambda dx, dy: np.pad(a, 2)[2 + dy:2 + dy + a.shape[0], 2 + dx:2 + dx + a.shape[1]]
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; X, Y = feet[0] - CO[0] + xx, feet[1] - CO[1] + yy; up = CO[1] - yy; to = sun[0] - feet[0]; toward = lambda x, y: light(x + np.clip((sun[0] - x) * .05, -7, 7), y + np.clip((sun[1] - y) * .05, -5, 0))
    m = toward(X, Y); r = m[..., 0]; hid = r > .55; street = ~hid & (r > .3); deep = r > .8; soft = float(toward(np.array([feet[0]]), np.array([feet[1] - 28]))[0, 2]); v = np.where(deep, soft, np.where(hid, 1., np.where(street, .5, .45 * math.floor(soft * 5 + .5) / 5)))[..., None]; v = np.maximum(v, .7 * (1 - open_))
    o = rgb(tone(l, k["晒"]) * (1 - v) + tone(l, k["影"]) * v); top = ~at(0, -1); P = {n: np.array(part[n], float) for n in ("亮边", "侧边", "影边")}
    face = a & (up > 36) & (up < 51) & (c[..., 0] > c[..., 2] + 40) & (c[..., 1] < 95) & (c[..., 0] < 180); o = np.where(face[..., None], rgb(tone(l, [.95, .01, 1, 1, .006, .006]) * (1 - v) + tone(l, [.86, .0, .9, .95, .006, .004]) * v), o)      # 主角：脸不跟着压暗，不然原大看不见
    # 主角：亮边只在脸朝太阳的那一面。边上每一点朝哪边，由它周围两格空的在哪边算出来
    nx = ny = 0.
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if dx or dy: w = ~at(dx, dy) / math.hypot(dx, dy); nx = nx + dx * w; ny = ny + dy * w
    d = np.array([sun[0] - feet[0], sun[1] - feet[1] + 28], float); d /= max(1., np.hypot(*d)); n = np.maximum(np.hypot(nx, ny), 1e-6); face_sun = (nx * d[0] + ny * d[1]) / n; edge = a & (~at(1, 0) | ~at(-1, 0) | top | ~at(0, 1)); rim = edge & ~deep & (face_sun > .45) & (up > 1); e = rim & (up > head) & (face_sun > .8)
    R = np.where(hid[..., None], P["影边"], np.where(street[..., None], P["影边"] * .4 + P["侧边"] * .6, np.where(e[..., None], P["亮边"], P["侧边"]))); g = np.clip(.12 + .88 * open_, 0, 1) * np.where(e, 1., .8); g = np.where(hid | street, .55 * g + .2, g)[..., None]
    sky = top & ~deep & (ny / n < -.72) & (up > 14); o = np.where(sky[..., None], o * .5 + np.array([226, 168, 128]) * .5, o)      # 天光：只落在正朝上的帽顶、肩膀、手套上，比太阳边暗得多，太阳被挡住也在
    under = edge & ~rim & ~hid & ~street & (face_sun < -.6) & (up > head * .6); o = np.where(under[..., None], o * (1 - .3 * open_) + np.array(k["边下"]) * .3 * open_, o); o = np.where(rim[..., None], o * (1 - g) + R * g, o)
    b = light(X, Y)[..., 1] > .25; q = np.where(top[..., None] & (face_sun > .2)[..., None], np.where((up > head)[..., None], P["亮边"], P["侧边"]), rgb(tone(l, k["柱"]))); o = np.where(b[..., None], q, o)
    for q in eyes: n = abs(c - q).max(-1) < 3; o[n] = np.array(q) * (1 - .15 * v[n])
    out = im.copy(); out[..., :3] = np.clip(o, 0, 255).round(); return out
HERO = {"柱": SUN["种类"]["章鱼"].get("柱", [1.1, .06, 1, 1, .01, .03]), "晒": [.84, .0, .99, .95, .008, .001], "影": [.68, 0., .84, .92, .009, .0], "边下": [190, 110, 78]}      # 主角自己的一种：触手原来就够红，不再加彩；帽子、大衣往暗里压
EYE = [(220, 150, 50), (245, 201, 92)]
def shadow(bg, h, cx, cy, to, G, thing=None, dark=1.):
    """脚下的影子。太阳在后面低低的，影子朝我们、朝背太阳的那边拉长：每条触手落地的地方各拖一条，身子那一片淡一些、接在后头。
    颜色是地面自己沉下去（亮的地方多沉、暗的地方少沉，偏红不发灰）；边上按地面的起伏碎开，不是一块整板"""
    a = np.array(bg).astype(float); im = h.last[..., 3] > 127; side = -1 if to > 0 else 1; low = {}; body = np.zeros(CW)
    for x in range(CW):
        g = G(h.px - CO[0] + x); b = np.nonzero(im[:, x])[0]
        if g is None or not len(b): continue
        low[x] = g - (h.py - CO[1] + b[-1]) - 1; body[x] = len(b)
    high = max(0, (G(h.px) or h.py) - 1 - h.py); fade = max(0., 1 - high / 95); long_ = 1 - high / 160
    if fade <= 0: return bg
    slant = side * (1.5 + min(1.5, abs(to) / 90)); D, W0 = 10, h.px - 56; lv = np.zeros((D, 112), int); wob = lambda w, d: ((w // 5 * 37 + d // 2 * 53) % 7 - 3) / 3.      # 往下一格，往旁边斜几格：太阳越偏，拖得越长。边上按地面一小段一小段地进出一格（钉在地上，人走过去不跟着爬）
    for n in range(112):
        w = W0 + n; g = G(w)
        if g is None or thing and thing(w, g - 5): continue
        for d in range(D):
            x = int(round(w - h.px + CO[0] - slant * d * long_)); y = int(g) + d; e = wob(w, y); foot = min((abs(q) for q in range(-3, 4) if low.get(x + q, 99) <= 2), default=9); under = min((abs(q) for q in range(-2, 3) if low.get(w - h.px + CO[0] + q, 99) <= 1), default=9)
            if under <= 1 and d <= 1 or foot <= 1 and d <= 3 + e: lv[d, n] = 2
            elif foot <= 2 - d * .2 + e * .6 and d < D - 1 or abs(x - CO[0]) < 15 - d * 1.1 + e * 1.5 and d < 7 + e: lv[d, n] = 1
    for d in range(D):                                             # 一两格的碎点、碎洞都并进旁边：影子是整片的，只有边不齐
        r = lv[d]; k = 0
        while k < 112:
            q = k
            while q < 112 and r[q] == r[k]: q += 1
            if q - k < 3 and 0 < k and q < 112: r[k:q] = min(r[k - 1], r[q]) if r[k] > min(r[k - 1], r[q]) else max(r[k - 1], r[q]) if r[k] < min(r[k - 1], r[q]) else r[k]
            k = q
        for n in np.nonzero(r)[0]:
            X, Y = W0 + int(n) - cx, int(G(W0 + int(n))) + d - cy
            if not (0 <= X < 480 and 0 <= Y < 270): continue
            c = a[Y, X]; L = c @ (.3, .59, .11) / 255.; q = np.array([(.80, .69, .66), (.60, .47, .46)][r[n] - 1]); q = q + (1 - q) * (.45 * (1 - L) ** 2)      # 本来就暗的地方少压一点，不糊成黑
            a[Y, X] = c * (1 - (1 - q) * dark * fade)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def gif(ims, f, ms=50, k=1):
    """整条动图用同一套颜色，不抖不闪"""
    ims = [m if k == 1 else m.resize((m.width * k, m.height * k), 0) for m in ims]; pick = ims[::max(1, len(ims) // 12)]; w, h = pick[0].size; big = Image.new("RGB", (w + 480, h * len(pick)))      # 调色板里给主角多留几格颜色
    for i, m in enumerate(pick):
        big.paste(m, (0, i * h)); c = m.crop((w // 2 - 26 * k, h // 2 - 56 * k, w // 2 + 26 * k, h // 2 + 30 * k)).resize((104, 90), 0)
        for j in range(4): big.paste(c, (w + j * 104, i * h))
    pal = big.quantize(255, method=Image.Quantize.MAXCOVERAGE if False else Image.Quantize.MEDIANCUT, dither=0); q = [m.quantize(palette=pal, dither=0) for m in ims]; q[0].save(f, save_all=True, append_images=q[1:], duration=ms, loop=0, disposal=1)
def check(h, g):
    """(扒住的几条里，尖儿离地最远几格；有几格像素插进地里超过 2 格；有几条扒着)"""
    a = h.last[..., 3] > 127; tips = [abs(g(l.tip.real // 1) - 1 - l.tip.imag) for l in h.legs if l.st == 0 and g(l.tip.real // 1) is not None]; sunk = 0
    for x in range(CW):
        w = h.px - CO[0] + x; G = g(w)
        if G is not None: sunk += int(a[max(0, int(G) + 2 - h.py + CO[1]):, x].sum())
    return max(tips, default=0), sunk, len(tips)
