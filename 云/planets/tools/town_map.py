#!/usr/bin/env python3
"""把一片地方的块全拼起来，出一张整图，地图原大，上半是外面，下半是进屋以后（前墙都去掉）：
  python3 tools/town_map.py → docs/陶瓦镇_整张.png；python3 tools/town_map.py 暗渠 → docs/暗渠_整张.png，上半加了游戏里那层暗；
  python3 tools/town_map.py 集市 [morning/noon/afternoon/evening] → docs/集市_整张.png，不写就是下午。
背景和跨块的图（data/maps/sand_jing.json）也叠上：背景是镜头在下街时的样子，慢的几层摆在它们正对着的地方；最前面的剪影不画。
加 --newlook 换成大太阳逆光的新背景，再加 --傍晚 只把天换成傍晚。暗渠那间也能看一屏：y 写 -1960 往下的数，再加 --拍 N 看水闸开到第 N 拍。屏 那种再加 --进屋 = 前墙都去掉的样子；--通 = 堵着的九处都打通了的样子；--时段 morning/noon/afternoon/evening = 集市的摊子照哪一段（写了 evening，地上的东西也乘傍晚的颜色，没有灯，看个大概）。
只看一屏（和游戏里镜头停在那儿一样，背景、后二后一、最前都按速度摆）：python3 tools/town_map.py 屏 x y [文件]，x y = 镜头左上角，「槐树下」的坐标。
全照 data/maps/sand.json、各块的 walk.json 和 data/world.json 的人画，前后次序和 scripts/town.gd 一样；最前面那层草（front）不画。"""
import json, os, random, sys
import crowd_spots, fresh
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
M = json.loads((ROOT / os.environ.get("MAP", "data/maps/sand.json")).read_text())
P = json.loads((ROOT / "data/world.json").read_text())["planets"]["sand"]
PLACES = {"陶瓦镇": lambda i: not i.startswith(("sand_qu_", "sand_ji_", "sand_ganji", "sand_lan_dong")), "暗渠": lambda i: i.startswith("sand_qu_"), "集市": lambda i: i.startswith(("sand_ji_", "sand_ganji", "sand_lan_dong"))}
SHOT = [int(v) for v in sys.argv[2:4]] if sys.argv[1:2] == ["屏"] else None
DEEP = bool(SHOT) and SHOT[1] < -700 and SHOT[0] < 5700                      # 再往东、那么高的是凉沟（tools/lianggou_look.py），底下露的是镇上的天
NAME = sys.argv[1] if len(sys.argv) > 1 and not SHOT else "陶瓦镇"
PART = sys.argv[2] if len(sys.argv) > 2 and not SHOT else "afternoon" if NAME == "集市" else "noon"      # 一天里的哪一段
if "--时段" in sys.argv: PART = sys.argv[sys.argv.index("--时段") + 1]
B = []
for b in M["blocks"]:
    if (PLACES["暗渠"](b["id"]) != DEEP if SHOT else not PLACES[NAME](b["id"])): continue          # 一屏：地上的全算，走到赶集路、集市也看得到；y 在 -700 以上的是暗渠那间
    d = ROOT / "art/areas" / b["id"]
    B.append(dict(id=b["id"], x=b["at"][0], y=b["at"][1], d=d, w=fresh.walk(b["id"], "--newlook" in sys.argv)))
X0, Y0 = min(b["x"] for b in B), min([b["y"] for b in B] + ([SHOT[1]] if SHOT and not DEEP else []))
W, H = max(b["x"] + b["w"]["size"][0] for b in B) - X0 + 260 * DEEP, max(b["y"] + b["w"]["size"][1] for b in B) - Y0
HOME = ROOT / "art/areas" / M["home"]                                          # 天和远景整颗星球共用
ground = next((b for b in B if b["id"] == M["home"]), B[0])                    # 地平线照这一块的高低摆


def person(s):
    who = ROOT / "art/patrol" / s["who"] / s["who"]
    k = json.loads(who.with_suffix(".json").read_text())
    (fw, fh), (ax, ay), n = k["frame"], k["anchor"], k["cols"]
    f = (k["anims"].get(s.get("base", "") if s.get("base") else s.get("act") or ("sleep" if s.get("kind") == "rest" else "idle")) or k["anims"]["idle"])["frames"][0]
    c = Image.open(who.with_suffix(".png")).convert("RGBA").crop((f % n * fw, f // n * fh, f % n * fw + fw, f // n * fh + fh))
    if s.get("facing", 1) < 0: c, ax = c.transpose(Image.FLIP_LEFT_RIGHT), fw - 1 - ax
    b = next(b for b in B if b["id"] == s["area"])
    ys = [p[0][1] + (p[1][1] - p[0][1]) * (s["at"] - p[0][0]) / (p[1][0] - p[0][0]) for q in b["w"]["paths"] if q["kind"] != "ladder" for p in zip(q["points"], q["points"][1:]) if min(p[0][0], p[1][0]) <= s["at"] <= max(p[0][0], p[1][0]) and p[0][0] != p[1][0]]
    y = min(ys, key=lambda v: abs(v - s["y"]))
    return c, b["x"] - X0 + s["at"] - ax, b["y"] - Y0 + round(y) + 1 - s.get("lift", 0) - ay


def crowd(im, C, open_):
    """路人：站哪、谁、第几格都和游戏里一样（tools/crowd_spots.py 照抄 scripts/crowd.gd），是第 20 秒的样子"""
    b = next((b for b in B if b["id"] == C["block"]), None)
    if b is None: return
    for p in crowd_spots.people(PART, "--通" in sys.argv):
        if open_ and p["home"]: continue
        n, q, f, x, y = crowd_spots.now(p, 20.0)
        k = crowd_spots.book(p["who"])[1]["cols"]; c = Image.open(ROOT / f"art/patrol/{n}/{n}.png").convert("RGBA").crop((q % k * 80, q // k * 68, q % k * 80 + 80, q // k * 68 + 68))
        if f < 0: c = c.transpose(Image.FLIP_LEFT_RIGHT)
        put(im, c, b["x"] - X0 + round(x) - (43 if f < 0 else 36), b["y"] - Y0 + round(y) - 63)


J = json.loads((ROOT / M["scenery"].replace("res://planets/", "")).read_text()) if "scenery" in M and NAME == "陶瓦镇" else None
NEW = "--newlook" in sys.argv
F = json.loads((ROOT / M["fresh"].removeprefix('res://planets/')).read_text()) if NEW and "fresh" in M else {}
ROOM = F.get("views", {}).get("暗渠", {})
def rise(x):
    """集市的街往上爬，远景的镜头补回来几像素，和 scripts/sky.gd 的 rise 一样"""
    L = json.loads((ROOT / "data/sky.json").read_text())["走法"]["地上"].get("抬", [[0, 0]]); L = [L[0], *L, L[-1]]
    if x <= L[0][0]: return L[0][1]
    return next((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(L, L[1:]) if a[0] < x <= b[0]), L[-1][1])
AIR = json.loads((ROOT / "data/air_new.json").read_text()); LIGHT = json.loads((ROOT / "data/day.json").read_text())["光"][PART if SHOT else "evening"]
def lit(t):
    """这一段的数：自己写了的用自己的，没写的在晌午和傍晚中间，和 scripts/day.gd 的 light 一样"""
    m = lambda a, b: [m(p, q) for p, q in zip(a, b)] if isinstance(a, list) else a + (b - a) * LIGHT["几成"] if not isinstance(a, str) else a
    return {k: LIGHT.get(k, m(t["noon"][k], t["evening"][k])) for k in t["noon"]}
EVE = lit(AIR["时段"]); WORLD = EVE["亮"]      # 傍晚地上的东西乘什么；远处照 data/sun.json 的 远、景
SUN = lit(json.loads((ROOT / "data/sun.json").read_text())["时段"]); BEAM = SUN["柱光"]; LOW = LIGHT.get("日低", LIGHT["几成"]); _u = min(1, max(0, (SHOT[0] - 4420) / 320)) if SHOT and NAME == "陶瓦镇" else 0; LOW += (LIGHT.get("日低集", LIGHT["几成"]) - LOW) * _u * _u * (3 - 2 * _u); WASH = LIGHT.get("天", [1, 1, 1])                                 # 傍晚太阳光柱、水面波光乘什么；灯照的不乘
TINT = bool(SHOT) and PART != "noon"
def dim(t, c):
    return Image.merge("RGBA", [v.point(lambda e, k=k: min(255, round(e * k))) for v, k in zip(t.split()[:3], c)] + [t.getchannel("A")])
def near(t):
    """最前面那层的傍晚：整件乘「近」，朝太阳的亮边乘太阳底下的颜色，和 scripts/air.gdshader 的 front 一样。地底下的前景没有亮边，不用分"""
    import numpy as np
    a = np.array(t.convert("RGBA")); rim = a[..., :1] / 255 >= .66; a[..., :3] = np.round(a[..., :3] * np.where(rim, WORLD, EVE["近"])); return Image.fromarray(a)
def far_tone(l):
    """背景一层傍晚乘什么：写了 dusk 的用自己的，和 scripts/sun.gd 的 _push 一样"""
    return [(1 + (v - 1) * EVE["后几成"]) * u for v, u in zip(l["dusk"], EVE["后色"])] if "dusk" in l else SUN["远"] if l["speed"][0] < .3 else SUN["景"]
def world(t, x, y):
    """傍晚街上和地底下乘的不一样（地下色）：地底下从哪一行开始、分三档过去，算法和 scripts/air.gdshader 的 under 一样。x、y = 这张图在镇里的左上角"""
    import numpy as np
    a = np.array(t.convert("RGBA")); line = np.interp(np.arange(t.width) + x, *zip(*AIR["地下"])) if not DEEP else np.full(t.width, -9e4)
    k = np.clip(np.floor((np.arange(t.height)[:, None] + y - line[None]) / 7) / 3, 0, 1)[..., None]
    m = np.array(WORLD) * (1 - k) + np.array(EVE["地下色"]) * k
    if DEEP or k.max() > 0:                                                     # 井筒里、地面上、井口底下、露天的沟底，亮的地方跟着变橙，和着色器的 well_count 那段一样
        m = np.broadcast_to(m, a.shape[:2] + (3,)).copy(); X, Y = np.arange(t.width) + x, np.arange(t.height) + y; o = m.copy(); f = np.full(a.shape[:2], .30); P = AIR["井筒"]
        if DEEP: o[np.ix_(Y < P["地面"][1], X < P["地面"][0])] = WORLD
        for q in P["框"] if DEEP else P["露天"]: i = np.ix_((Y >= q[1]) & (Y < q[1] + q[3]), (X >= q[0]) & (X < q[0] + q[2])); o[i] = EVE["井里"] if DEEP else WORLD; f[i] = .14 if DEEP else .30
        for cx, cy, rx, ry in [] if DEEP else P["漏"]:
            n = np.clip((np.hypot((X - cx)[None] / rx, (Y - cy)[:, None] / ry) - .55) / .45, 0, 1); n = 1 - n * n * (3 - 2 * n); i = n > 0; o[i] = (m + (np.array(EVE["井里"]) - m) * n[..., None])[i]; f[i] = .18
        g = np.clip((a[..., :3].mean(-1) / 255 - f) / .22, 0, 1)[..., None]; m = m + (o - m) * g * g * (3 - 2 * g) * np.broadcast_to(k, m.shape)
    if EVE["背光"] != [1, 1, 1]: g = np.clip((a[..., :3].mean(-1, keepdims=True) / 255 - .16) / .36, 0, 1); g = g * g * (3 - 2 * g); m = m * (1 + (np.array(EVE["背光"]) - 1) * (1 - g) * (1 - k))      # 早上背光的地方偏李子色
    raw = a[..., :3].astype(float); a[..., :3] = np.round(a[..., :3] * m)
    if EVE["窄亮"]:                                                             # 横着的沿最上面一格，早上朝太阳那道窄亮，和 air.gdshader 的 rim 一样
        A = np.pad(a[..., 3] > 127, ((2, 2), (3, 3))); w = A.shape[1]; l = np.pad(raw.mean(-1) / 255, ((0, 2), (3, 3))); more = sum(l[:-2, 3 + i:w - 3 + i] - l[2:, 3 + i:w - 3 + i] for i in range(-3, 4)) / 7; f = np.all([A[2:-2, 3 + i:w - 3 + i] & A[4:, 3 + i:w - 3 + i] & ~A[:-4, 3 + i:w - 3 + i] for i in range(-3, 4)], 0) & ~A[1:-3, 3:-3] & (more >= .05) & (k[..., 0] < .01)
        a[f, :3] = np.round(a[f, :3] * (1 - EVE["窄亮"]) + np.array([255, 219, 168]) * EVE["窄亮"])
    return Image.fromarray(a)
def beam(t, w):
    """傍晚的光柱：太阳的变橙，灯照的那几圈不变（art/sun 那张 A = 160 的是灯）"""
    import numpy as np
    a = np.array(t); lamp = np.zeros(a.shape[:2], bool)
    for n, q in json.loads((ROOT / "art/sun/sheets.json").read_text()).items():
        if "屋" in n or "水" in n or w["layer"] != "光柱": continue
        x, y = q[0] - w["at"][0], q[1] - w["at"][1]; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + q[2], t.width), min(y + q[3], t.height)
        if x1 > x0 and y1 > y0: lamp[y0:y1, x0:x1] |= np.array(Image.open(ROOT / "art/sun" / (n + "_光.png" if n.count("_") < 4 else "_光_".join(n.rsplit("_", 1)) + ".png")).convert("RGBA"))[y0 - y:y1 - y, x0 - x:x1 - x, 3] == 160
    a[..., :3] = np.where(lamp[..., None], a[..., :3], np.round(a[..., :3] * np.array(BEAM))); return Image.fromarray(a)
CAM = SHOT or [480, 199]                                                       # 整张图里背景的高低照镜头在下街时


def backdrop(im):
    """8 层背景。整张图：一屏一屏接不起来（每层速度不一样），就每层都从镜头最左边那一屏开始往右铺，只看大概"""
    f = J["far_new" if NEW else "far"]
    for l in f["layers"]:
        if l.get("sky"): sky(im, l["name"]); continue
        if "until" in l and SHOT and not DEEP and CAM[0] >= l["until"] or "from" in l and (not SHOT or DEEP or CAM[0] < l["from"]) or l.get("ground") and DEEP: continue
        if not SHOT and l["at"][0] > 0: continue          # 往东接长的几张，整图里本来就是一张接一张铺满的
        t = Image.open(ROOT / l["pic"].removeprefix('res://planets/')).convert("RGBA")
        if faded(l) < 1: t.putalpha(t.getchannel("A").point(lambda v: round(v * faded(l))))
        cx, cy = (CAM[0] - ground["x"], CAM[1] - ground["y"] - ROOM.get("drop", 0)) if DEEP else CAM      # 暗渠那间：从它自己的左上角算，街面低几像素（scripts/area.gd 的 _sync_backdrop）
        a, b = f["reach"][2:]; cy = min(max(cy, a), b) if DEEP else min(max(cy + rise(cx), a), b) if SHOT and NEW else cy
        if SHOT: cx = min(max(cx, f["reach"][0]), f["reach"][1])                          # 左右也夹住，和 scripts/backdrop.gd 的 sync 一样：不夹的话世界东头远坡会断一截
        if TINT and NEW: t = dim(t, far_tone(l))
        x = l["at"][0] - round((cx - f["zero"][0]) * l["speed"][0]) + lean(l["name"]); y = l["at"][1] - round((cy - f["zero"][1]) * l["speed"][1])
        if SHOT:
            if NEW: things(im, f, l, y - l["at"][1], x - l["at"][0], True)
            for k in (range(x % t.width - t.width, 480, t.width) if l.get("loop") else [x]): put(im, t, CAM[0] - X0 + k, CAM[1] - Y0 + y, l.get("add"))
            if NEW: things(im, f, l, y - l["at"][1], x - l["at"][0], False)
        else:
            if l["name"] in ("天色", "天"): t = t.resize((W, t.height), Image.NEAREST); im.paste(t.getpixel((0, t.height - 1)), (0, 0, W, H)); im.paste(t.getpixel((0, 0)), (0, 0, W, max(0, CAM[1] - Y0 + y)))
            for k in range(0, W, t.width): put(im, t if (k // t.width) % 2 == 0 or l.get("loop") else t.transpose(Image.FLIP_LEFT_RIGHT), k, CAM[1] - Y0 + y, l.get("add"))


EVENING = "--傍晚" in sys.argv or SHOT and PART == "evening"                                                  # 只有天换成傍晚的，别的层不乘颜色


def sky_at():
    """镜头照天的规矩算在哪：(x, y, 哪种走法)，和 area.gd 的 _sync_backdrop 一样"""
    a, b, c, d = J["far_new"]["reach"]; x, y = (CAM[0] - ground["x"], CAM[1] - ground["y"] - ROOM.get("drop", 0)) if DEEP else (CAM[0], CAM[1] + rise(CAM[0]) * NEW)
    return min(max(x, a), b), min(max(y, c), d), "暗渠地上" if DEEP else "地上"


def lean(name):
    """鼓楼顶那一带，镇上的天整片往右挪几格，和坐吊篮下来时沟里那个太阳对上（scripts/lianggou.gd 的 _town_drift）"""
    p = ROOT / "data/maps/sand_lg.json"
    if DEEP or not NEW or not SHOT or name not in ("天", "天_东", "高台", "沙墙", "远山", "远山_东", "远山_集", "空气") or not p.exists(): return 0
    g = json.loads(p.read_text())["gou"]; w = g["way"]; return round(w["sun"]["town"] * max(0, 1 - abs(CAM[0] - g["at"][0] - w["ref"][0]) / w["sun"]["far"]))


def beyond(line, x):
    """折线在 x 处是多少，两头照头一段、末一段的斜度接着走，和 scripts/sky.gd 的 beyond 一样"""
    p, q = (line[:2] if x < line[0][0] else line[-2:] if x > line[-1][0] else next(z for z in zip(line, line[1:]) if x <= z[1][0]))
    return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])


def sky(im, name):
    """天的一层，和 scripts/sky.gd、sky.gdshader 一样算"""
    import math
    import numpy as np
    S = json.loads((ROOT / "data/sky.json").read_text()); q = S["图"][name]; x, y, how = sky_at(); W_ = S["走法"][how]
    r0 = lambda v: math.copysign(math.floor(abs(v) + .5), v)                   # 和 GDScript 的 roundf 一样
    at = lambda line: float(np.interp(x, [p[0] for p in line], [p[1] for p in line]))
    if DEEP and "只在" in q or x < q.get("从", -1e9) or not DEEP and x >= q.get("地上到", 1e9): return
    down, gone = 0, 0
    _t = min(1, max(0, (LOW - .62) / .38)); sink = min(at(W_["傍晚沉"]), 50 + r0((y - 181) * .06)) * _t * _t * (3 - 2 * _t) if "傍晚沉" in W_ else 0      # 和 sky.gd 的 sink 一样。只在傍晚沉：.62 是 day.json 里早上的「日低」
    if "下移" in q: down = (q["下移"] + sink) * LOW
    elif name == "沙墙":
        down = beyond(W_["沙高"], x)
    elif name == "近沙":
        down = beyond(W_["近沙高"], x)
    elif name == "尘河":
        gone = at(W_["散"])
        if gone >= 1: return
    put_ = lambda q, d=0: (-r0((x - q["起"]) * q["速"][0]), r0(d) - q["上"] - r0((y - 181) * q["速"][1]))
    if SHOT and put_(q, down)[1] >= 270: return                                # 整片还在屏幕底下
    px, py = put_(q, down); load = lambda p: np.array(Image.open(ROOT / p.removeprefix('res://planets/')).convert("RGBA"))
    K = LIGHT["几成"] if SHOT else float(bool(EVENING)); a = load(q["图"]).astype(float); a[..., :3] = a[..., :3] * (1 - K) + load(q["晚"])[..., :3] * K if K else a[..., :3]; a = a.round().astype(int)
    if q.get("翻"): a = a[:, ::-1].copy()
    if gone > 0: a[load(q["另"]["order"])[..., 0] <= gone * 225] = 0
    if name == "沙墙":
        def on(t, u, v, k, sign):
            if np.max(k) <= 0: return
            u, v = int(u), int(v); h, w = t.shape[:2]; y0, y1, x0, x1 = max(v, 0), min(v + h, a.shape[0]), max(u, 0), min(u + w, a.shape[1])
            if y1 > y0 and x1 > x0: g = t[y0 - v:y1 - v, x0 - u:x1 - u]; c = a[y0:y1, x0:x1, :3]; c += np.round(g[..., :3] * (g[..., 3:] > 0) * k * sign).astype(int); np.clip(c, 0, 255, out=c)
        seg = next(s for s in W_["段"] if x < s["到"]); v = S["图"]["天"]["速"]; dx, dy = seg["日"][0] - r0((x - seg["起"]) * v[0]), seg["日"][1] + r0((S["傍晚下移"] + sink) * LOW) - r0((y - 181) * v[1])
        g = S["图"]["高台"]; gx, gy = put_(g); on(load(q["另"]["shade"]), gx - S["沙影"]["左多"] - px, gy - py, at(W_["影子"]) * (1 + (S["沙影"]["傍晚乘"] - 1) * K) if "影子" in W_ else 0, -1)
        low = dy - py - q["上"] - S["沙顶"][int(min(max(dx - px, 0), len(S["沙顶"]) - 1))]; lit_ = 1 + (np.array(S["光_傍晚乘"]) - 1) * K
        for i, e in enumerate(S["沙光"]):
            big = i == 2; k = (at(W_["大光"]) if "大光" in W_ else 0) if big else 0 if low <= -30 else float(np.interp(low, *zip(*S["沙光按深"][e["图"]])))
            cx, cy = (at(W_["光三位"]), 84 + r0(70 * LOW) - r0((y - 181) * .06)) if big and k else (dx, dy)
            if i == 0 and "大光" in W_: u = at(W_["大光"]) * K; k = max(k, u); cx += (at(W_["光三位"]) - cx) * u; cy += (84 + r0(70 * LOW) - r0((y - 181) * .06) - cy) * u      # 和 sky.gd 的 _glow 一样
            if k > 0: on(load(q["另"][f"glow{i + 1}"]), r0(cx - e["宽"] / 2) - px, r0(cy - e["高"] / 2) - py, k * lit_, 1)
    a[..., :3] = np.where(load(q["图"])[:, ::-1 if q.get("翻") else 1, 2:3] >= 237, a[..., :3], a[..., :3] * np.array(WASH if SHOT else [1, 1, 1])).round(); t = Image.fromarray(a.astype(np.uint8))
    if SHOT:
        dx = lean(name)
        if dx and name in ("天", "天_东"):
            from PIL import ImageOps
            t = ImageOps.expand(t, border=(dx, 0, 0, 0))
            t.paste(t.crop((dx, 0, 2 * dx, t.height)).transpose(Image.Transpose.FLIP_LEFT_RIGHT), (0, 0))
            dx = 0
        put(im, t, CAM[0] - X0 + px + dx, CAM[1] - Y0 + py)
        return
    if name == "天": im.paste(tuple(a[-1, 0]), (0, 0, W, H)); im.paste(tuple(a[0, 0]), (0, 0, W, max(0, int(CAM[1] - Y0 + py))))
    for k in range(0, W, t.width): put(im, t if (k // t.width) % 2 == 0 else t.transpose(Image.FLIP_LEFT_RIGHT), k, CAM[1] - Y0 + py)


def morning(im, where):
    """早上才生的灶火和直烟柱，第 0 格，和 scripts/morning.gd 一样"""
    from PIL import ImageChops
    S = ROOT / "art/newlook"                                                   # 看装好的那份，不看 云/ 里的
    for d, q in [(S / n, q) for n in ("morning", "lamps") for q in json.loads((S / n / "件.json").read_text())]:
        when = q.get("时", "早")                                                # 屋里的灯：灯身一直在，火苗和光天黑了才有
        if q["层"][:1] != where or when == "早" and PART != "morning" or when == "晚" and (not TINT or LIGHT["几成"] < q["晚"]): continue
        c = Image.open(d / (q["图"] + ".png")).convert("RGBA"); k = c.width // q["格"]; f = q.get("起", 0); c = c.crop((q["框"][0], q["框"][1], q["框"][0] + q["框"][2], q["框"][1] + q["框"][3])) if "框" in q else c.crop((f * k, 0, f * k + k, c.height)); at = (q["在"][0] - X0, q["在"][1] - Y0)
        if not q["加"]: put(im, c, *at); continue
        l = Image.new("RGB", im.size); l.paste(c.convert("RGB"), at); a = im.getchannel("A") if im.mode == "RGBA" else None
        r = ImageChops.add(im.convert("RGB"), l); im.paste(r if a is None else Image.merge("RGBA", (*r.split(), a)))


def faded(l):
    """这一层现在露几成，和 backdrop.gd 的 sync 一样"""
    if "fade_x" not in l or not SHOT: return 1
    k = min(1, max(0, (CAM[0] - (ground["x"] if DEEP else 0) - l["fade_x"][0]) / (l["fade_x"][1] - l["fade_x"][0])))
    return 1 - k * k * (3 - 2 * k)


def things(im, f, l, y0, x0, behind):
    """新背景上会动的，第 0 秒的样子，和 scripts/backdrop.gd 的 place 一样"""
    import math
    for q in f["things"]:
        if q["layer"] != l["name"]: continue
        flip, back = q["flip"], False
        if "road" in q:
            R = f["roads"][q["road"]]; m = q["x"] + q["mid"]; a, b = next(p for p in zip(R, R[1:]) if m <= p[1][0])
            x, y = q["x"] + q["dx"], round(a[1] + (b[1] - a[1]) * (m - a[0]) / (b[0] - a[0])) + q["foot"] - q["h"]
        elif "orbit" in q:
            o = q["orbit"]; k = 2 * math.pi * o["start"]; flip, back = math.sin(k) > 0, math.sin(k) < 0
            x, y = math.floor(o["at"][0] + o["r"][0] * math.cos(k) + .5) - q["w"] // 2, math.floor(o["at"][1] + o["r"][1] * math.sin(k) + .5) - q["h"] // 2
        else: x, y = q["at"]
        if back != behind: continue
        k = q["start"] % q["cells"]
        c = Image.open(ROOT / q["pic"].removeprefix('res://planets/')).convert("RGBA").crop((k * q["w"], 0, (k + 1) * q["w"], q["h"]))
        if TINT and NEW: c = dim(c, far_tone(l))      # 和它那一层乘一样的，游戏里也是跟着那一层
        if q.get("fades"): c.putalpha(c.getchannel("A").point(lambda v: round(v * faded(l))))
        put(im, c.transpose(Image.FLIP_LEFT_RIGHT) if flip else c, CAM[0] - X0 + x0 + x, CAM[1] - Y0 + y0 + y)


CLOCK = None                                                                  # 第几秒，看风吹到哪了。None = 没有风
def warm(t, k):
    """长影子淡到 k 成：光变透明，深紫压在亮沙上会发灰，所以越淡，深色越往暖褐走。和 scripts/air.gdshader 的 pale 一样"""
    import numpy as np
    a = np.array(t).astype(float); g = lambda x, y, v: (lambda u: u * u * (3 - 2 * u))(np.clip((v - x) / (y - x), 0, 1))
    m = (1 - g(.35, 1., k)) * (1 - g(.22, .42, a[..., :3].mean(-1) / 255)); a[..., :3] += (np.array(PALE) - a[..., :3]) * m[..., None]; a[..., 3] *= k; return Image.fromarray(a.round().astype(np.uint8))
PALE = (158, 70, 34)
def wides(im, slots, open_):
    import swing
    for w in J["wide"] if J else []:
        if w.get("look", "new" if NEW else "old") != ("new" if NEW else "old"): continue
        if w["over"] not in slots or "later" in w and "--later" not in sys.argv or open_ and "fades" in w or PART not in w.get("when", [PART]) or "unless" in w and LIT.get(w["unless"], "--通" in sys.argv) or "needs" in w and SHOT and not LIT.get(w["needs"], "--通" in sys.argv): continue
        s = w.get("speed", 1)
        if s != 1:
            if s > 1 and not SHOT: continue
            if "with" in w: w = {**next(q for q in J["wide"] if q["pic"] == w["with"]), "crop": w}      # 傍晚的暖橙：跟着底下那一件
            if "fade_y" in w and not w["fade_y"][0] < CAM[1] < w["fade_y"][3]: continue
            d = CAM[0] - w["ref"] if SHOT else w["at"][0] + w["size"][0] / 2 - 240 - w["ref"]
            d = d if SHOT else d / s                                            # 整张图：镜头正对着它的时候它在哪
            x = w["at"][0] + d - int(d * s // 1)
        else: x = w["at"][0]
        dy = CAM[1] - w.get("ref_y", 0); y = w["at"][1] + (dy - int((dy * w["speed_y"] + .5) // 1) if "speed_y" in w else 0)      # 坡后面的几层竖着也慢，和 stream.gd 的 _wide_at 一样
        over = w.get("crop"); t = Image.open(ROOT / (over or w)["pic"].removeprefix('res://planets/')).convert("RGBA")
        if "eve" in (over or w) and not TINT: continue
        if "eve" in (over or w) and LIGHT["几成"] < 1: _k = EVE["晚图"] if "/晚/坡_" in w["pic"] else LIGHT["几成"]; t.putalpha(t.getchannel("A").point(lambda v: round(v * _k)))
        if "sunny" in w and SHOT:
            import numpy as np
            L = json.loads((ROOT / "data/sky.json").read_text())["走法"]["地上"]["影浓"]; k = float(np.interp(CAM[0], *zip(*L)))
            if k < 1: t = warm(t, k)
        if "fade_y" in w and SHOT:
            u = lambda a, b: min(1, max(0, (CAM[1] - a) / (b - a))); g = lambda v: v * v * (3 - 2 * v); k = g(u(*w["fade_y"][:2])) * (1 - g(u(*w["fade_y"][2:])))
            flat, h = w.get("flat", [0, 0]), w["size"][1]; y = min(y, CAM[1]) if flat[0] else y; y = max(y, CAM[1] + 270 - h) if flat[1] else y        # 和 stream.gd 一样：平边贴着屏幕，换层整件挪出去
            if w.get("leave"): y += int((1 - g(k)) * w["leave"] * max(y + h - CAM[1] if w["leave"] < 0 else CAM[1] + 270 - y, 0) + .5 * w["leave"]); k = 1
            if k < 1: t.putalpha(t.getchannel("A").point(lambda v: round(v * k)))
        if over: x += over["at"][0] - w["at"][0]; y += over["at"][1] - w["at"][1]
        if TINT and w.get("add"): t = beam(t, w)
        elif TINT: t = near(t) if s > 1 and "dusk" not in w else dim(t, far_tone(w) if "dusk" in w else SUN["景"]) if "dusk" in w or s != 1 else world(t, w["at"][0], w["at"][1])
        if "hang" in w: t = swing.pose(t, w["size"], w["hang"], CLOCK, round(x))      # 零件图：照风摆好，和 scripts/sway.gd 一样
        elif "cells" in w:                                                     # 几格横排的：看风的挑格子，水和火照次序放
            mid = round(x) + w["size"][0] / 2; k = (3 if CLOCK is None else 3 + round(3 * max(-1, min(1, swing.wave(int(CLOCK * 10 + 1e-6) / 10 - mid / 95 + 50 - w["wind"], 1.8))))) if "wind" in w else w["sway"][(int((CLOCK or 0) * 10) + w["start"]) % len(w["sway"])]
            wide_ = (over or w)["size"][0]; t = t.crop((k * wide_, 0, (k + 1) * wide_, t.height))
            if PART == "morning" and w.get("layer") == "烟":                       # 早上没风，往右歪的烟扳直一点，和 scripts/morning.gd 一样
                e = next(v for n, v in json.loads((ROOT / "data/day.json").read_text())["早上的烟"]["扳直"] if w["pic"].split("/")[-1].startswith(n)); h = t.height; far = round(e * h); o = Image.new("RGBA", (t.width + far, h))
                for r in range(h): o.paste(t.crop((0, r, t.width, r + 1)), (far - round(e * (h - .5 - r)), r))
                t = o; x -= far
        put(im, t, round(x) - X0, y - Y0, w.get("add"))


LIT = {f"here_{n}": True for n in ("greens_seller", "jar_seller", "cloth_seller")}                                                                       # 打通了才照得下来的光（深井）：名字 → 亮不亮。不写的照 --通
LOCK = {}                                                                      # 堵着的路放到第几拍：名字 → data/locks/ 那份的 frames 编号。不写的照 --通（有 = 打通以后，没有 = 堵着）
def locks(im, z):
    """堵着的九处（opens.gd 画的），只有新画面有。LOCK 里还能写 "名字/旁边那件"（in / gone 那几段的编号）"""
    if not NEW or not SHOT: return
    for a in json.loads((ROOT / "data/maps/sand_locks.json").read_text())["actions"]:
        if "of" in a: continue
        b = json.loads((ROOT / a["reel"].removeprefix('res://planets/')).read_text()); T = Image.open(ROOT / b["pic"].removeprefix('res://planets/')).convert("RGBA"); go = "--通" in sys.argv
        fs = [b["frames"][LOCK.get(a["flag"], b["open" if go else "shut"][0])][b["layers"].index(z)]] if z in b["layers"] else []
        for n, e in b.get("side", {}).items():
            k = LOCK.get(a["flag"] + "/" + n, None if "near" in e else e[("flowed" if "flowed" in e else "gone") if go else "in"][0])
            if e["layer"] == z and k is not None: fs.insert(0, e["frames"][k]) if e.get("behind") else fs.append(e["frames"][k])
        for f in fs:
            for i in range(0, len(f), 3):
                x, y, w, h = b["cells"][f[i]]
                if X0 <= f[i + 1] + w and f[i + 1] < X0 + W: t = T.crop((x, y, x + w, y + h)); put(im, world(t, f[i + 1], f[i + 2]) if TINT else t, f[i + 1] - X0, f[i + 2] - Y0)


def hung(im, layer):
    """踩上去会动的（hang.gd 画的：集市、暗渠、陶瓦镇的梯子、木台、棚顶），停着的样子。层次和 scripts/area.gd 的 _build_hang 一样"""
    if not NEW: return
    import hang_rest
    also = {a["unlock"] for a in json.loads((ROOT / "data/maps/sand_locks.json").read_text())["actions"] if "unlock" in a and LIT.get(a["flag"], "--通" in sys.argv)}
    x0, y0, w, h = (*CAM, 480, 270) if SHOT else (X0, Y0, W, H)
    for n, f in hang_rest.FOLDERS.items():
        if n == "凉沟" or not (f / "件.json").exists(): continue
        c = json.loads((f / "件.json").read_text())["corner"]; t = hang_rest.still(n, round(x0) + c[0], round(y0) + c[1], w, h, layer=layer, also=also)
        if t.getbbox(): put(im, world(t, round(x0), round(y0)) if TINT else t, round(x0) - X0, round(y0) - Y0)


def dipped(im):
    """井底的梯子照在水里（sun.gd 画的），停着的样子"""
    if not NEW or not SHOT or not DEEP: return
    import numpy as np, hang_dip, hang_rest
    f = hang_rest.FOLDERS["暗渠"]; x, y = round(CAM[0]), round(CAM[1])
    if not (f / "件.json").exists(): return
    b = json.loads((f / "件.json").read_text()); c = b["corner"]; box = (x - X0, y - Y0, x - X0 + 480, y - Y0 + 270); a = np.array(im.crop(box).convert("RGB"))
    hang_dip.paint(a, x, y, [(d, (-c[0], -c[1])) for d in b["things"]], np.array(Image.open(f / "图.png").convert("RGBA")), int((CLOCK or 0) * 10)); im.paste(Image.fromarray(a), box[:2])


def whole(open_):
    im = Image.open(HOME / "sky.png").convert("RGBA").resize((W, H), Image.NEAREST)
    if J:
        backdrop(im)
        k = min(1, max(0, ((J["far_new" if NEW else "far"]["reach"][1]) + 320 - CAM[0]) / 320)) if SHOT and not DEEP and not J["far_new" if NEW else "far"].get("to_end") else 1      # 再往东镇上的背景淡掉，换回远景那两张（scripts/backdrop.gd 的 sync、area.gd 的 _sync_backdrop）
        if k < 1:
            old = Image.new("RGBA", (480, 270))
            for n, sx, sy in (("sky", 0, 0), ("plain", .12, 1)):
                t = Image.open(HOME / (n + ".png")).convert("RGBA"); y = min(max(round(CAM[1] * sy), 0), t.height - 270); x = round(CAM[0] * sx) % t.width
                for q in range(-x, 480, t.width): put(old, t, q, -y)
            at = (CAM[0] - X0, CAM[1] - Y0); now = im.crop((*at, at[0] + 480, at[1] + 270)); im.paste(Image.blend(old, now, k), at)
    else:
        far = Image.open(HOME / "plain.png").convert("RGBA")
        for x in range((ground["x"] - X0) % far.width - far.width, W, far.width): put(im, far, x, ground["y"] - Y0)
    if "--只背景" in sys.argv: return im                                       # tools/lianggou_look.py 用：看哪些是一比一跟着镜头的
    wides(im, [["后二", 0]], open_); wides(im, [["后一", 0], ["后一", 1]], open_)
    def pic(b, n, at=(0, 0), p={}):
        f = b["d"] / (n + ".png")
        if NEW:
            if n.startswith("props/") and n.endswith("_影"): return
            q = ROOT / "art/newlook" / f.relative_to(ROOT / "art"); f = q if q.exists() else f
        if f.exists():
            t = fresh.buried(Image.open(f).convert("RGBA"), p); x, y = b["x"] + round(at[0]), b["y"] + round(at[1])
            put(im, world(t, x, y) if TINT else t, x - X0, y - Y0)
    for n in ("cliff", "upper", "lower", "main"):
        if n == "main" and DEEP and NEW: gate(im, False)
        for b in B:
            for l in b["w"]["layers"]:
                if l["name"] == n: pic(b, n, l.get("at", (0, 0)))
        if n != "cliff": hung(im, n)
        locks(im, n)
        for k in range(8): wides(im, [[n, k]] if n != "main" else [["main", k - 1]] if 0 < k < 4 else [], open_); n == "cliff" and k == 1 and hung(im, "cliff")
    def houses(*parts):
        for part in parts:
            for b in B:
                for h in b["w"].get("houses", []): pic(b, f"houses/{h['id']}/{part}", h["at"])
    def props(inside):
        for b in B:
            for p in b["w"].get("props", []):
                if PART not in p.get("when", [PART]): continue
                if bool(p.get("house")) != inside or (open_ and p.get("fades")): continue
                for tail in ("_影", "") if not NEW or inside else ("",): pic(b, f"props/{p.get('file', p['id'])}{tail}", p["at"], p)
                if NEW and inside: pic(b, f"props/{p.get('file', p['id'])}_光", p["at"], p)          # 照着光的样子，东西在原位就是这张
    def folk(inside):
        for s in P["residents"] + P["patrols"]:
            if PART in s.get("when", [PART]) and (("if" not in s) if "--通" not in sys.argv else ("unless" not in s)) and any(b["id"] == s["area"] for b in B) and bool(s.get("house")) == inside and not (open_ and s.get("fades")): t, x, y = person(s); put(im, world(t, x + X0, y + Y0) if TINT else t, x, y)
    if NEW and SHOT and PART == "morning": morning(im, "后")
    houses("屋身", "室内", "漏光"); hung(im, "in"); hung(im, "body")
    wides(im, [["main", 2]], open_); props(True); wides(im, [["main", 3]], open_); folk(True)
    if NEW and SHOT: morning(im, "屋")
    if not open_: houses("前墙")
    if NEW and SHOT and PART == "morning" and not open_: morning(im, "墙")
    wides(im, [["main", 5]], open_); hung(im, "front")                                             # 集市的棚架、摊子：前墙前面、小物件后面
    props(False)
    wides(im, [["main", 7]], open_); hung(im, "prop"); dipped(im)
    if DEEP and NEW: gate(im, True)
    for path in M.get("crowd", []): crowd(im, json.loads((ROOT / path.replace("res://planets/", "")).read_text()), open_)
    folk(False)
    if NEW and SHOT and PART == "morning": morning(im, "人")
    locks(im, "top")
    wides(im, [["main", 8]], open_)
    if not open_: houses("前景")
    wides(im, [["main", 10], ["main", 11]], open_)
    if SHOT: wides(im, [["最前", 0]], open_); wides(im, [["最前", 1]], open_)
    return im


def gate(im, water):
    """暗渠东头的水闸，和 scripts/sluice.gd 一样算。--拍 N = 开闸第 N 拍，不写 = 关着，25 起 = 开了。water = 主层前面的几样，False = 主层后面的闸板"""
    q = json.loads((ROOT / M["under"][0].removeprefix('res://planets/').replace(".json", "_new.json")).read_text())["sluice"]
    t = int(sys.argv[sys.argv.index("--拍") + 1]) if "--拍" in sys.argv else -1
    x0, y0, up, i = ground["x"] - X0, ground["y"] - Y0, 0 if t < 0 else q["up"][min(t, 24)], 0
    front = -10 ** 6 if t >= 20 or t < 0 else q["front"][min(max(t - 2, 0), 17)]
    def one(n, k, at=None, cut=0, add=False, dim=1):
        p = q["pics"][n]; w, h = p["size"]; a = at or p["at"]; c = min(max(cut - a[0], 0), w)
        s = Image.open(ROOT / p["pic"].removeprefix('res://planets/')).convert("RGBA").crop((c, k * h, w, k * h + h))
        if dim < 1: s = Image.merge("RGBA", [v.point(lambda e: int(e * dim)) for v in s.split()[:3]] + [s.getchannel("A")])
        put(im, s, x0 + a[0] + c, y0 + a[1], add)
    if not water: return one("闸板", 0, [q["pics"]["闸板"]["at"][0], q["pics"]["闸板"]["at"][1] - up])
    if t < 0: return one("漏水", i)
    if up: one("开闸光", 0, add=True, dim=up / 92)
    if t >= 15: one("开闸水光", i)
    if t < 9: one("沟落", t)
    if 3 <= t < 15: one("涨水", i, cut=front + 22)
    if 15 <= t < 25: one("退水", t - 15, cut=front + 22)
    if 2 <= t < 20: one("浪头", t - 2, q["crest"][t - 2])
    if 1 <= t < 17: one("喷", t - 1)


def veil(im, part="noon"):
    """底下的暗和井口的光，和 scripts/under.gd 的着色器一样算（没有灰尘和她身边那一圈）"""
    import numpy as np
    for path in M.get("under", []):
        U = json.loads((ROOT / path.replace("res://planets/", "")).read_text())
        b = next((b for b in B if b["id"] == U["block"]), None)
        if b is None: continue
        rx, ry, rw, rh = U["dark"]["rect"]
        tub = Image.open(ROOT / U["tub"]["pic"].replace("res://planets/", ""))
        m = np.array(Image.open(ROOT / U["dark"]["pic"].replace("res://planets/", "")).resize((rw, rh), Image.NEAREST))
        dark, hollow = m[..., 0] / 255, m[..., 1] > 127
        yy, xx = np.mgrid[0:rh, 0:rw] + .5
        light, warm = np.zeros((rh, rw)), np.zeros((rh, rw))
        for l in U["lights"]:
            w = l["when"].get(part, {"lean": 0, "k": 0})
            t = np.clip((yy - l["roof"]) / (l["bottom"] - l["roof"]), 0, 1)
            off, half = abs(xx - l["x"] - w["lean"] * t), (l["w_top"] + (l["w_bottom"] - l["w_top"]) * t) / 2
            v = w["k"] * np.where(off > half * .72, .55, 1) * (1 - .2 * t) * np.where(yy > l["bottom"] - 1, 1.25, 1)
            light = np.maximum(light, np.where((off <= half) & (yy >= l["top"]) & (yy <= l["bottom"] + 5) & hollow, v, 0))
        for l in U["lamps"] if part == "evening" else []:
            d = np.hypot(xx - l["x"], yy - l["y"]) / 92
            warm = np.maximum(warm, np.where(d < 1, np.ceil((1 - d) * (1 - d * .3) * 7) / 7 * np.where(hollow, .95, .55), 0))
        light = np.maximum(light, warm)
        dark = dark * (1 - .82 * np.minimum(light, 1))
        glow = light * .17 * np.minimum(m[..., 0] / 255 * 2.5, 1)
        sun = np.where((warm > .01)[..., None], (255, 189, 107), (255, 237, 189))
        x, y = b["x"] - X0 + rx, b["y"] - Y0 + ry
        a = np.array(im.convert("RGB")).astype(float)
        c = a[y:y + rh, x:x + rw]
        c[:] = (c * (1 - dark[..., None]) + np.array((9, 16, 17)) * dark[..., None]) * (1 - glow[..., None]) + sun * glow[..., None]
        im = Image.fromarray(a.round().astype(np.uint8)).convert("RGBA")
        P_ = U["tub"]["path"]
        for q in U["tub"]["berths"]: put(im, tub.convert("RGBA"), x + q - tub.width // 2, y + np.interp(-q, [-p[0] for p in P_], [p[1] for p in P_]) - 4 - tub.height // 2)
    return im


def put(im, t, x, y, add=False):
    x, y = int(x), int(y)
    if x >= im.width or y >= im.height or x + t.width <= 0 or y + t.height <= 0: return
    if add:                                                                    # 加法叠：只加亮，不改透明
        t = t.crop((max(0, -x), max(0, -y), min(t.width, im.width - x), min(t.height, im.height - y))); at = (max(0, x), max(0, y))
        under = im.crop((*at, at[0] + t.width, at[1] + t.height))
        return im.paste(Image.composite(ImageChops.add(under.convert("RGB"), t.convert("RGB")), under.convert("RGB"), t.getchannel("A")).convert("RGBA"), at)
    im.alpha_composite(t.crop((max(0, -x), max(0, -y), t.width, t.height)), (max(0, x), max(0, y)))


if __name__ == "__main__":
    if SHOT:
        x, y = CAM[0] - X0, CAM[1] - Y0
        out = sys.argv[4] if len(sys.argv) > 4 and not sys.argv[4].startswith("--") else str(ROOT / "docs/陶瓦镇_一屏.png")
        whole("--进屋" in sys.argv).crop((x, y, x + 480, y + 270)).convert("RGB").save(out)
        sys.exit(print(out))
    both = Image.new("RGB", (W, H * 2 + 12), (25, 24, 40))
    both.paste(veil(whole(False), PART).convert("RGB"), (0, 0)); both.paste(veil(whole(True), PART).convert("RGB"), (0, H + 12))
    both.save(os.environ.get("OUT", ROOT / f"docs/{NAME}_整张.png"))
    print(f"docs/{NAME}_整张.png：{both.size}")
