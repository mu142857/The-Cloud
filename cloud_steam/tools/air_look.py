#!/usr/bin/env python3
"""不开窗口看光和空气：把一屏的图按游戏的次序叠起来，每张图过一遍和 scripts/air.gdshader 一样的公式，参数同样读 data/air.json。
  python3 tools/air_look.py 屏名[,屏名…] [段] [第几秒] [--out 目录]     → 每屏出 <屏>_<段>_不开光 / 开光 / 并排（4 倍）
  python3 tools/air_look.py --gif 屏名 段 秒数                              → 动图
屏名在 SHOTS 里。树下 = 「槐树下」；坡一…坡六 = 碎瓦坡标杆的六屏。
改了 air.gdshader 的算法，这里的 world() / far() 要一起改。"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
YUN = ROOT.parent / "云"
AIR = ROOT / "art/air"
A = json.loads((ROOT / "data/air.json").read_text())
AT = {b["id"]: b["at"] for b in json.loads((ROOT / "data/maps/sand.json").read_text())["blocks"]}
PARTS = ["morning", "noon", "afternoon", "evening"]
OUT = YUN / "art/sand_town/光和空气/_preview"
CACHE = YUN / "art/sand_town/光和空气/_素材"
VW, VH = 480, 270
SHOTS = {"树下": (330, 197), "坡一": 2520, "坡二": 2644, "坡三": 2768, "坡四": 2892, "坡五": 3016, "坡六": 3140, "窑顶": 2432}
load = lambda n: np.array(Image.open(AIR / n)).astype(int)
CLOUD, DUST, SPOTS, SKYLINE = load("cloud.png"), load("dust.png"), load("spots.png"), load("skyline.png")
LIGHT = {b: load(f"light_{b}.png") for b in A["图"]}
fract = lambda v: v - np.floor(v)
step = lambda e, v: (v >= e).astype(float)
mix = lambda a, b, t: a + (b - a) * t


def tile(t, x, y):
    return t[np.mod(np.floor(y).astype(int), t.shape[0]), np.mod(np.floor(x).astype(int), t.shape[1])]


# ---------------------------------------------------------------- 和 air.gdshader 一样的部分
def cloud(P, x, y, t, flat=1.0):
    """0 没有 / 0.5 边上 / 1 正中"""
    C = A["云影"]
    a, b = C["哪里"][0]
    near = np.clip(np.maximum(a + C["收边"] - x, x - b + C["收边"]) / C["收边"], 0, 1)
    th = 128.0 - P["云"] + near * 140.0
    h = tile(CLOUD, x - np.floor(y * P["斜"]) - np.floor(t * C["快"]), y * flat)
    return (step(th, h) + step(th + C["边"], h)) * .5


def low_sun(P, x, y):
    """太阳低的时候，底下照不到：下沿是对面崖顶的影子"""
    line = P["日线"] - np.floor(tile(SKYLINE, x, y * 0) / 255.0 * P["日线起伏"])
    return P["底"] * (step(line, y) * .5 + step(line + 4, y) * .5)


def deep(x, y):
    """地下 1，地上 0"""
    q = np.array(A["地下"], float)
    line = np.interp(x, q[:, 0], q[:, 1])
    return np.clip(np.floor((y - line) / 7.0) / 3.0, 0, 1)


def light_map(part, x, y):
    k, g, b = np.zeros(x.shape), np.zeros(x.shape), np.zeros(x.shape)
    for block, L in LIGHT.items():
        x0, y0, w, h = A["图"][block]["框"]
        i, j = (x - x0).astype(int), (y - y0).astype(int)
        on = (i >= 0) & (j >= 0) & (i < w) & (j < h)
        c = L[np.where(on, j, 0) + h * PARTS.index(part), np.where(on, i, 0)]
        k = np.where(on, (c[..., 0] - 128) / 127.0, k); g = np.where(on, c[..., 1], g); b = np.where(on, c[..., 2] / 100.0, b)
    return k, g, b


def world(rgb, part, x, y, t, emit=True, amount=1.0):
    P = A["时段"][part]
    beat = np.floor(t / A["一格"])
    under = deep(x, y)
    c = cloud(P, x, y, t)
    # 太阳照得到的最低处：早上、傍晚只有高处有太阳
    base = low_sun(P, x, y)
    k, glow, beam = light_map(part, x, y)
    # 树下的光斑：每个斑自己一涨一缩，整片跟着树轻轻晃
    sway = np.floor(1.6 * np.sin(beat * .088) + .5)
    s = tile(SPOTS, x + sway, y)
    open_ = s[..., 0] / 255.0 - (.34 + .20 * np.sin(beat * .128 + s[..., 1] / 255.0 * 6.2832))
    spot = (step(0, open_) * .5 + step(.16, open_) * .5) * P["斑"] * step(.55, k) * (1 - c)
    k = np.clip(k, 0, 1) * (1 - .82 * spot)
    shade = np.maximum(np.maximum(k, base), c * P["云深"]) * (1 - under) * amount
    lit, low = np.array(P["亮"]), np.array(P["地下色"])
    dark = np.where((k > np.maximum(base, c * P["云深"]))[..., None], np.array(P["荫"]), np.array(P["暗"]))      # 树荫、棚底下是透过叶子和布的光，颜色和云影不一样
    m = mix(mix(lit, dark, shade[..., None]), low, under[..., None])
    own = (glow > 250)
    g = np.where(own, 0.0 if emit else .8, glow / 200.0) * P["灯"]
    m = mix(m, np.array(P["灯色"]), g[..., None])
    out = rgb * m
    out = out + np.array(P["束色"]) * (beam * .062 * P["束"] * (1 - c) * (1 - .25 * step(.6, fract(np.floor(beam) * .37 + beat * .0168))))[..., None]
    if emit:
        fire = own & (rgb[..., 0] - rgb[..., 2] > 140)
        win = mix(rgb * m, np.array(P["窗"]) * np.clip(.88 + .25 * rgb.mean(-1, keepdims=True) / 255, 0, 1.04), P["灯"] * .94)
        out = np.where(own[..., None], np.where(fire[..., None], rgb, win), out)
    return out


def far(rgb, part, name, x, y, t):
    """x、y 是这一层自己的坐标：y 照镜头在街上（199）时的世界算"""
    P, F = A["时段"][part], A["远层"][name]
    out = rgb * np.array(P["远"])
    c = cloud(dict(P, 斜=2.2), x * 1.6, y, t * .6, 4.0)
    c = np.maximum(c, P["底"] * np.clip(np.floor((y - F["底从"]) / 14) / 5, 0, 1) * .5)      # 远处：越往下越照不到，一档一档暗下去
    out = out * mix(1.0, np.array(P["暗"]) + (1 - np.array(P["暗"])) * .25, (c * F["影"])[..., None])
    a, b = F["高"]
    v = np.clip(np.floor((y - a) / (b - a) * 6) / 6, 0, 1)
    air = mix(F["气"][0], F["气"][1], v) * P["气"]
    n = tile(DUST, x - np.floor(t * F["流"]), y) / 255.0
    dust = (step(.60, n) + step(.78, n) + step(.9, n)) / 3 * F["尘"] * P["尘"] * np.clip(np.floor(v * 4 + .5) / 4, .25, 1)
    air = np.clip(air + dust, 0, .85)
    return mix(out, np.array(P["气色"], float), air[..., None])


def shimmer(name, part, x, y, t):
    """晌午远处的热气：一行一行左右错 1 像素"""
    F = A["远层"][name]
    if not (F.get("抖") and A["时段"][part]["抖"]): return np.zeros(y.shape, int)
    beat = np.floor(t / A["一格"])
    near = np.clip(1 - np.abs(y - F["热"]) / 26, 0, 1)
    return np.floor(np.sin(y * .9 + beat * .44) * near * 1.4 + .5).astype(int)


# ---------------------------------------------------------------- 活气：烟、鸟、草籽、光尘。和 air_life.gd 一样
def h1(n):
    return fract(np.sin(n * 12.9898) * 43758.5453)


def puffs(spec, t):
    for i in range(spec["颗"]):
        a = fract(t / spec["命"] + i / spec["颗"])
        n = np.floor(t / spec["命"] + i / spec["颗"]) * 7 + i
        r = h1(n) - .5
        x = spec["在"][0] + spec["飘"] * a ** 1.35 + r * 14 * a
        y = spec["在"][1] - spec["升"] * (1 - (1 - a) ** 1.8) + (h1(n + 3) - .5) * 10 * a
        size = spec["大"][0] + (spec["大"][1] - spec["大"][0]) * a ** .8
        k = int(np.clip(np.round((size - 3) / 2 + max(0, a - .72) * 14), 0, 7)) if spec["色"] == "烟" else int(np.clip(a * 8, 0, 7))
        yield int(np.floor(x)), int(np.floor(y)), k, a


PUFF_MID = (206, 236)                   # 烟、汽那两行大概多亮
MOTES = json.loads((AIR / "motes.json").read_text())
PUFF = Image.open(AIR / "puff.png").convert("RGBA")


def smoke(im, spec, cx, cy, t, part):
    P = A["时段"][part]
    row = 0 if spec["色"] == "烟" else 1
    for x, y, k, a in sorted(puffs(spec, t), key=lambda q: -q[3]):
        s = np.array(PUFF.crop((k * 40, row * 40, k * 40 + 40, row * 40 + 40))).astype(float)
        tone = np.array(P["远"]) if spec.get("远") else mix(np.array(P["亮"]), np.array(P["暗"]), P["底"] * .8)
        k = .15 + .5 * a
        s[..., :3] = np.clip(s[..., :3] * (tone * (1 - k) + np.array(P["气色"]) / PUFF_MID[row] * k), 0, 255)
        s[..., 3] *= (.80 if row == 0 else .62) * (1 - np.floor(a * 5) / 5 * .7)
        put(im, s, x - 20 - cx, y - 20 - cy)


def birds(im, at, n, t, color):
    c = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    for i in range(n):
        side = (i + 1) // 2 * (1 if i % 2 else -1)
        x = int(at[0] - abs(side) * 9 + h1(i) * 5); y = int(at[1] + side * 5 + h1(i + 9) * 4)
        up = int(np.floor(t * 5 + h1(i + 4) * 4)) % 4
        for dx, dy in {0: ((-2, -1), (-1, 0), (0, 0), (1, 0), (2, -1)), 1: ((-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0)), 2: ((-2, 1), (-1, 0), (0, 0), (1, 0), (2, 1)), 3: ((-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0))}[up]:
            dot(im, x + dx, y + dy, c)


def dot(im, x, y, c, a=1.0):
    if 0 <= x < VW and 0 <= y < VH: im[y, x] = im[y, x] * (1 - a) + np.array(c) * a


def seeds(im, cx, cy, t, part):
    P = A["时段"][part]
    for i in range(A["草籽"]["颗"]):
        v = mix(*A["草籽"]["快"], h1(i))
        x = np.mod(h1(i + 20) * 560 + t * v - cx * .9, 560) - 40
        y = 60 + h1(i + 31) * 150 + 9 * np.sin(t * .7 + i * 2) - 4 * np.sin(t * 1.9 + i)
        if y + cy > np.interp(x + cx, *np.array(A["地下"], float).T) - 6: continue
        c = np.clip(np.array((255, 248, 228)) * mix(1, .8, P["底"]), 0, 255)
        dot(im, int(x), int(y), c, .9); dot(im, int(x), int(y) - 1, c, .5); dot(im, int(x) + 1, int(y) - 1, c, .35)


def motes(im, cx, cy, t, part):
    """只在光束里看得见的尘：每颗从光束里随便一处冒出来，慢慢飘一段，飘出去就看不见了"""
    P, life = A["时段"][part], A["光尘"]["命"]
    if P["束"] <= 0: return
    N = A["光尘"]["颗"]
    for block in MOTES:
        pts = MOTES[block][part]
        if not pts: continue
        for i in range(N):
            age = fract(t / life + i / N); n = np.floor(t / life + i / N) * 13 + i
            x, y, core = pts[int(h1(n) * len(pts))]
            if .08 < age < .92: dot(im, int(np.floor(x + 2 * np.sin(age * 3 + n))) - cx, int(np.floor(y - 9 * age)) - cy, P["束色"], .8 if core > 1 else .55)


# ---------------------------------------------------------------- 把一屏叠起来
def put(im, s, x, y):
    x, y = int(x), int(y)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(VW, x + s.shape[1]), min(VH, y + s.shape[0])
    if x1 <= x0 or y1 <= y0: return
    c = s[y0 - y:y1 - y, x0 - x:x1 - x]
    a = c[..., 3:] / 255.0
    im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - a) + c[..., :3] * a


def full(img, x, y):
    o = Image.new("RGBA", (VW, VH)); x, y = int(x), int(y)
    o.alpha_composite(img.crop((max(0, -x), max(0, -y), min(img.width, VW - x), min(img.height, VH - y))), (max(0, x), max(0, y))) if x < VW and y < VH and x + img.width > 0 and y + img.height > 0 else None
    return np.array(o).astype(float)


BACK = YUN / "art/sand_town/背景"
BACK_L = json.loads((BACK / "层.json").read_text())["层"]


def back_at(l, cx, cy):
    """背景的一层左上角落在屏幕哪里，和 云/art/sand_town/背景/接入说明.md 的公式一样"""
    return l["x"] - round((cx + 2060) * l["速"][0]), l["y"] - round((cy - 199) * l["速"][1])


def backdrop(cx, cy):
    out = []
    for l in BACK_L:
        im = Image.open(BACK / f"{l['名']}.png").convert("RGBA")
        out.append(["sky" if l["名"] in A["天"]["层"] else "far", full(im, *back_at(l, cx, cy)), l["名"], l["速"]])
    return out


def sky(name, part, cx, cy, t):
    l = [q for q in BACK_L if q["名"] == name][0]; s = A["天"]["层"][name]
    a = np.array(Image.open(AIR / f"{s['图']}_{part}.png").convert("RGBA")).astype(float)
    x0, y0 = back_at(l, cx, cy); x0 += int(np.floor(t * s.get("飘", 0)))
    y, x = np.mgrid[0:VH, 0:VW]
    return a[np.clip(y - y0, 0, a.shape[0] - 1), (x - x0) % a.shape[1]] * ((y >= y0) & (y - y0 < a.shape[0]))[..., None]


def newest():
    """原稿最后一次改是什么时候。缓存比它旧就重取"""
    town = YUN / "art/sand_town"
    fs = [*BACK.glob("*.png"), *BACK.glob("*.json"), *(town / "标杆_碎瓦坡").glob("*.*"), *(town / "标杆_碎瓦坡/_层").glob("*.*"), *(town / "标杆_碎瓦坡/件").glob("*.png"), *(town / "槐树下").glob("*.png"), *(town / "陶瓦镇").glob("sand_*/*.png")]
    return max(f.stat().st_mtime for f in fs)


def parts_of(shot, frame=0):
    """这一屏由哪些图组成，从后往前：[种类, 480×270 的图, 名字, 横向速度, 横向零点]。种类 sky / far / world / body（人、章鱼）/ front"""
    f = CACHE / f"{shot}_{frame}.npz"
    if f.exists() and f.stat().st_mtime > newest():
        z = np.load(f, allow_pickle=True)
        return tuple(z["cam"]), [(k, z[f"a{i}"].astype(float), n, v) for i, (k, n, v) in enumerate(json.loads(str(z["meta"])))]
    sys.path.insert(0, str(YUN / "tools/sand_town/land")); sys.path.insert(0, str(YUN / "tools/sand_town")); sys.path.insert(0, str(YUN / "tools"))
    out = []
    if shot == "树下":
        import 拼 as PI
        cx, cy = SHOTS[shot]
        out += backdrop(cx, cy)
        w = PI.world(folk=[], octo=[])
        out.append(["world", full(w, -cx, -cy), "world", [1, 1]])
        b = Image.new("RGBA", w.size)
        for q in PI.FOLK: PI.person(b, *q)
        PI.person(b, "octo", 560, 400, 0, True)
        out.append(["body", full(b, -cx, -cy), "body", [1, 1]])
        out.append(["front", full(PI.lay("front"), -round(cx * 1.25), -cy), "front", [1.25, 1]])
    else:
        import 标杆看 as G
        T = G.T; px = SHOTS[shot]; high = shot == "窑顶"; cx, cy = (px - 200, 105 - 203) if high else G.cam(px)
        LS = {n: G.layer(n) for n in (*G.SPEED, "脚边")}
        out += backdrop(cx, cy)
        it = G.items()
        for n in G.ORDER_B:
            s = Image.new("RGBA", (VW, VH)); G.put_layer(s, LS.get(n), n, cx, cy)
            for a, x, y, z in it:
                if z == n: G.put_(s, a, round(x - G.CAM0 - (cx - G.CAM0) * G.SPEED[z]), y - cy)
            out.append(["far", np.array(s).astype(float), n, [G.SPEED[n], 1]])
        st = CACHE / "整条.png"
        if not st.exists() or st.stat().st_mtime < newest(): CACHE.mkdir(parents=True, exist_ok=True); G.NEW().save(st)
        im = Image.open(st)
        s = im.crop((cx + T.X0, cy + T.Y0, cx + T.X0 + VW, cy + T.Y0 + VH))
        [G.put_(s, a, x - cx, y - cy) for a, x, y, z in it if z == "后"]
        out.append(["world", np.array(s).astype(float), "world", [1, 1]])
        s = Image.new("RGBA", (VW, VH)); T.PI.person(s, "octo", px - cx, (105 if high else G.gy(px)) - cy, G.pose(px), False)
        out.append(["body", np.array(s).astype(float), "body", [1, 1]])
        s = Image.new("RGBA", (VW, VH)); [G.put_(s, a, x - cx, y - cy) for a, x, y, z in it if z == "前"]; G.put_layer(s, LS.get("脚边"), "脚边", cx, cy)
        out.append(["world", np.array(s).astype(float), "world", [1, 1]])
        s = Image.new("RGBA", (VW, VH)); G.put_layer(s, LS.get("最前"), "最前", cx, cy)
        out.append(["front", np.array(s).astype(float), "最前", [1.35, 1]])
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(f, cam=(cx, cy), meta=json.dumps([[k, n, v] for k, a, n, v in out]), **{f"a{i}": q[1].astype(np.uint8) for i, q in enumerate(out)})
    return (cx, cy), out


def render(shot, part, t, on=True, bird=None):
    (cx, cy), L = parts_of(shot)
    im = np.zeros((VH, VW, 3))
    sy, sx = np.mgrid[0:VH, 0:VW].astype(float)
    x, y = sx + cx, sy + cy
    later = on
    for kind, a, name, v in L:
        rgb = a[..., :3]; al = a[..., 3:]
        if on:
            if kind == "sky": q = sky(name, part, cx, cy, t); rgb, al = q[..., :3], q[..., 3:]
            elif kind == "far":
                lx, ly = sx + np.floor(cx * v[0] + .5), sy + 199 + np.floor((cy - 199) * v[1] + .5)
                dx = shimmer(name, part, sx, ly, t)
                src = np.clip(sx + dx, 0, VW - 1).astype(int)
                rgb, al = rgb[sy.astype(int), src], al[sy.astype(int), src]
                rgb = far(rgb, part, name, lx, ly, t)
            elif kind == "front": rgb = rgb * np.array(A["时段"][part]["近"])
            else:
                if later and kind == "world":
                    later = False
                    if bird: birds(im, bird[0], bird[1], t, A["鸟"]["色"])
                    [smoke(im, s, cx, cy, t, part) for s in A["烟"] if s.get("远")]
                rgb = world(rgb, part, x, y, t, kind == "world", 1.0 if kind == "world" else A["云影"]["人"])
        im = im * (1 - al / 255) + np.clip(rgb, 0, 255) * al / 255
        if on and kind == "body":
            [smoke(im, s, cx, cy, t, part) for s in A["烟"] if not s.get("远")]
            motes(im, cx, cy, t, part); seeds(im, cx, cy, t, part)
    return Image.fromarray(np.clip(im + .5, 0, 255).astype(np.uint8))


BIRD = {"坡一": ((330, 60), 6), "坡二": ((300, 52), 6), "坡三": ((250, 62), 7)}


def pair(a, b, k=4):
    o = Image.new("RGB", (VW * k * 2 + 16, VH * k), (20, 20, 20))
    o.paste(a.resize((VW * k, VH * k), 0), (0, 0)); o.paste(b.resize((VW * k, VH * k), 0), (VW * k + 16, 0))
    return o


if __name__ == "__main__":
    av = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--out" in sys.argv: OUT = Path(sys.argv[sys.argv.index("--out") + 1]); av.remove(str(OUT))
    OUT.mkdir(parents=True, exist_ok=True)
    if "--gif" in sys.argv:
        shot, part, sec = av[0], av[1], float(av[2])
        fr = [render(shot, part, i * A["一格"], True, BIRD.get(shot)).resize((960, 540), 0) for i in range(int(sec / A["一格"]))]
        fr[0].save(OUT / f"{shot}_{part}.gif", save_all=True, append_images=fr[1:], duration=int(A["一格"] * 1000), loop=0)
        sys.exit()
    part = av[1] if len(av) > 1 else "noon"
    t = float(av[2]) if len(av) > 2 else 20.0
    for shot in av[0].split(","):
        for p in (PARTS if part == "all" else [part]):
            a, b = render(shot, "noon", t, False), render(shot, p, t, True, BIRD.get(shot))
            b.save(OUT / f"{shot}_{p}.png"); pair(a, b).save(OUT / f"{shot}_{p}_并排.png")
            print(shot, p)
