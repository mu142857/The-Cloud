"""窗外和门里。都从现成的图裁，原图只读，不改一格颜色。
窗外：法务街那套（art/city/ 的 sky ridge far midfar），四层，倍率照 scenes/city_test.tscn。最近那层 mid 不用：它一挡，窗子大半是黑的。
门里：每颗星球自己的图一层层叠好，裁成一张，隔着门洞看，倍率和别的里屋一样（.40）。"""
import json, numpy as np
from PIL import Image
from .kit import ROOT, noise
ART = ROOT / "art"
CITY = (("sky", 0.0), ("ridge", .06), ("far", .18), ("midfar", .38))
_c = {}
def load(p):
    if p not in _c: _c[p] = Image.open(ART / p).convert("RGBA")
    return _c[p]
def city_layer(n):
    return load(f"city/{n}.png")
def city(cam=0.0, w=480, h=278, dy=8, phase=0):
    """镜头在 cam 时窗外那一屏"""
    o = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    for n, k in CITY:
        im = city_layer(n); x = -round(cam * k) - (phase if k else 0)
        x = x % im.width - im.width if k else 0
        while x < w: o.alpha_composite(im, (max(0, x), dy), (max(0, -x), 0)) if x > -im.width else 0; x += im.width
        if dy > 0:                                                         # 往下挪空出来的那几行，用这一层最上面一行往上续
            t = o.crop((0, dy, w, dy + 1)).resize((w, dy), 0); o.paste(t, (0, 0))
    return o
def glow(im, x, y, rx, ry, k):
    """拷出来的那张图上，门正中那一团光再亮一点：只乘不加，暗的树干还是暗的；分五档，不是渐变"""
    a = np.array(im).astype(float); Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]]; d = np.clip(1 - np.hypot((X - x) / rx, (Y - y) / ry), 0, 1); d = np.where(d > 0, np.clip(d + noise(a.shape[0], a.shape[1], 9, 23, 7) * .16, 0, 1), 0); d = np.floor(d * 7 + .5) / 7; a[..., :3] *= (1 + d * k)[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def tile(o, im, x, y):
    x = x % im.width - im.width
    while x < o.width:
        sx, sy = max(0, -x), max(0, -y)
        if sx < im.width and sy < im.height: o.alpha_composite(im, (max(0, x), max(0, y)), (sx, sy))
        x += im.width
WORLD = {                                                                  # 层, 从哪一列看起。挑每颗星球最认得出来的那一段
 "forest": ("forest", ("sky", "ridge", "far", "midfar", "mid", "main"), 250),
 "river":  ("river", ("sky", "ridge", "water", "shore", "main"), 90),
 "fungal": ("fungal_claude", ("sky", "ridge", "distant", "far", "midfar", "mid", "main"), 0),
 "cat":    ("cat_planet/street", ("sky", "ridge", "far", "midfar", "main"), 0),
 "snow":   ("snowfield", ("sky", "ridge", "far", "midfar", "mid", "main"), 0),
 "cloud":  ("cloud", ("sky", "wash", "high", "far", "spires", "midfar", "mid", "near"), 0),
 "canyon": ("canyon", ("sky", "ridge", "distant", "far", "midfar", "mid", "main"), 0),
}
def world(n, w=480, x=None, skip=()):
    """一颗星球的一屏（1 倍、270 行）"""
    o = Image.new("RGBA", (w, 270), (0, 0, 0, 255))
    if n == "reed":
        R = json.loads((ART / "reed_field/room.json").read_text()); x = 700 if x is None else x
        for l in R["layers"]:
            if l["z"] > -60 or l["id"] in skip: continue
            im = load("reed_field/" + l["img"]); tile(o, im, l.get("x", 0) - round(x * l["scroll"]), l["y"]) if l.get("tile") or l["scroll"] == 0 else o.alpha_composite(im.crop((max(0, round(x * l["scroll"]) - l.get("x", 0)), max(0, -l["y"]), im.width, im.height)), (max(0, l.get("x", 0) - round(x * l["scroll"])), max(0, l["y"]))) if round(x * l["scroll"]) - l.get("x", 0) < im.width and l.get("x", 0) - round(x * l["scroll"]) < w else 0
        return o
    d, ls, x0 = WORLD[n]; x0 = x0 if x is None else x
    for l in ls:
        if l in skip: continue
        im = load(f"{d}/{l}.png"); tile(o, im, -(x0 if l != "sky" else 0), 0)
    return o
