#!/usr/bin/env python3
"""tools/hang_town.py：镇上几区（集市、暗渠、陶瓦镇）踩上去会动的东西，不开 Godot 先看。凉沟的看 hang_sim.py。镜头不动，只看一屏。
  python3 -B tools/hang_town.py 比 出.png 倍数 "x y" ["x y" …]     每屏上下两张：现在的 / 换上以后的（没人踩）。x y = 镜头左上角，镇上大图的坐标。加 --屋里 = 前墙掀掉看
  python3 -B tools/hang_town.py 动 出.mp4 名字                      FILMS 里那一段
零件读 云/art/sand_town/踩上去会动/<区>/；还没拷进游戏也能看。"""
import json, runpy, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); import hang_sim as H
ROOT = H.ROOT; TOP = ROOT.parent / "art/sand_town/踩上去会动"; 开 = Image.open; OWN = {}
INDOOR = "--屋里" in sys.argv; INDOOR and sys.argv.remove("--屋里")          # 前墙都掀掉再看


def load(通了=()):
    """各区的零件，坐标换成镇上大图的。通了 = 路打通以后才有的那几架（件.json 的 locked）"""
    out = []; off = 0; at = []
    for d in sorted(p.parent for p in TOP.glob("*/件.json")):
        J = json.loads((d / "件.json").read_text()); cx, cy = J["corner"]; a = H.rgba(d / "图.png")
        def cell(c): return [c[0], c[1] + off, c[2], c[3]]
        for t in J["things"] + [q for q in J.get("locked", []) if q["name"] in 通了]: out.append(H_move(t, -cx, -cy, cell))
        at.append(a); off += len(a)
    w = max(a.shape[1] for a in at); H.ATLAS = np.concatenate([np.pad(a, ((0, 0), (0, w - a.shape[1]), (0, 0))) for a in at]); return out


def H_move(t, dx, dy, cell):
    t = json.loads(json.dumps(t))
    for k in ("x0", "x1", "x"):
        if k in t: t[k] += dx
    for k in ("y", "y0", "y1", "top", "join"):
        if k in t: t[k] += dy
    if "line" in t: t["line"] = [[a + dx, b + dy] for a, b in t["line"]]
    if "planks" in t: t["planks"] = [[q[0] + dx, q[1] + dx, *q[2:]] for q in t["planks"]]
    for k in ("deck", "side", "bough", "leaf"):
        if k in t: t[k] = cell(t[k]) if not isinstance(t[k][0], list) else [cell(c) for c in t[k]]
    if "dip" in t: t["dip"] = dict(t["dip"], cell=cell(t["dip"]["cell"]))
    for k in ("bough_at", "leaf_at"):
        if k in t: t[k] = [t[k][0] + dx, t[k][1] + dy]
    if "side_at" in t: t["side_at"] = [[a + dx, b + dy] for a, b in t["side_at"]] if isinstance(t["side_at"][0], list) else [t["side_at"][0] + dx, t["side_at"][1] + dy]
    for g in t.get("rungs", []): g["cell"] = cell(g["cell"]); g["at"] = [g["at"][0] + dx, g["at"][1] + dy]
    if "cord" in t: q = t["cord"]; t["cord"] = dict(cell=cell(q["cell"]), at=[q["at"][0] + dx, q["at"][1] + dy], x=q["x"] + dx)
    for q in t.get("hang", []): q.update(cell=cell(q["cell"]), at=[q["at"][0] + dx, q["at"][1] + dy], x=q["x"] + dx, y=q["y"] + dy)
    for k in ("back", "floor", "under"):
        if k in t: t[k] = dict(cell=cell(t[k]["cell"]), at=[t[k]["at"][0] + dx, t[k]["at"][1] + dy])
    return t


def swap():
    """游戏里的图 → 拆掉梯子以后的那张（云/ 里的，还没拷进来）"""
    import moved, locks_make
    for f, blk, name in moved.every(): OWN[f"areas/{blk}/{name}.png"] = locks_make.lift(blk, name, Image.open(f))
    sys.path.insert(0, str(ROOT / "tools")); import jishi_art as ji; ji.ON = True
    J = {Path(w["pic"]).stem: w for w in json.loads((ROOT / json.loads((ROOT / "data/maps/sand.json").read_text())["scenery"].removeprefix('res://planets/')).read_text())["wide"] if "/集/" in w["pic"]}
    for f in ji.MOVED.glob("*.png"):
        n = f.stem
        if n.startswith("sand_ji_"): b = n.rsplit("_", 1)[0]; OWN[f"areas/{b}/lower.png"] = Image.open(f).convert("RGBA"); OWN[f"areas/{b}/main.png"] = ji.flat(b)
        else:
            w = J.get(n)
            if not w: print("没找到摆在哪", n); continue
            a = Image.open(f).convert("RGBA"); x, y = ji.town(ji.PIECE[n]["at"]); a = ji.under(a, ji.PIECE[n]["at"]) if 54 < ji.PIECE[n]["先后"] < 60 else a; u, v = w["at"][0] - x, w["at"][1] - y; OWN[w["pic"].removeprefix('res://planets/')] = a.crop((u, v, u + w["size"][0], v + w["size"][1]))


def shot(x, y, things, new=True):
    """(人站的那层以前的一屏, 完整的一屏)。new：换上拆过的图，并把 things 画上"""
    def open_(p, *a, **k):
        if new:
            for q, im in OWN.items():
                if str(p).endswith(q): return im.copy()
        return 开(p, *a, **k)
    old = sys.argv; sys.argv = ["town_map.py", "屏", str(x), str(y), "-", "--newlook"]; Image.open = open_
    try:
        G = runpy.run_path(str(ROOT / "tools/town_map.py"), run_name="town"); g = G["whole"].__globals__; wides = g["wides"]; keep = {}; X0, Y0 = g["X0"], g["Y0"]; box = (x - X0, y - Y0, x - X0 + 480, y - Y0 + 270)
        def lay(im, tag):
            P = H.Paper(x, y); P.a[:] = np.array(im.crop(box).convert("RGB")); put(P, [t for t in things if t.d["layer"].split("@")[0] == tag])
            if things: im.paste(Image.fromarray(P.a).convert("RGBA"), box[:2])
            if tag == "front": keep["a"] = P.a.copy()
        old_hung = g["hung"]
        def hook(im, l): (lay if new else old_hung)(im, l); l == "front" and not new and keep.setdefault("a", np.array(im.crop(box).convert("RGB")))
        def wet(im):
            a = np.array(im.crop(box).convert("RGB")); dip(a, x, y, things); im.paste(Image.fromarray(a).convert("RGBA"), box[:2])
        if new: g["dipped"] = wet
        g["hung"] = hook                                    # 装过的那几区 town_map 自己会画停着的，这里要画动着的
        full = np.array(G["whole"](INDOOR).crop(box).convert("RGB")); return keep["a"], full
    finally: Image.open = 开; sys.argv = old


def dip(a, x, y, things, t=0.):
    import hang_dip; hang_dip.paint(a, x, y, [(q.d, (0, 0)) for q in things if "dip" in q.d and H.MAKE[q.d["type"]] is H.Lean], H.ATLAS, int(t * 10), lambda d: max(next(q for q in things if q.d is d).k[0], 0.) / (d["y1"] - d["y0"]))


def put(P, things):
    back, main = H.Ops(), H.Ops(); [t.paint(back, main) for t in things]; back.play(P); main.play(P)


def base(x, y, things, sec=None, 屋里=False):
    """动图用：(第一层零件以前的一屏, 每一层零件 (层, 那以后的图, 后画上去的是哪些像素), 站在挂铺上的人 (图, 哪些像素))。跟着挂铺走的小物件先不画"""
    G = [q for t in things if t.d["type"] == "shed" for q in t.d["riders"]]; gone = {f"props/{q}.png": Image.new("RGBA", (1, 1)) for q in G}; gone |= {f"件/{q}_动.png": Image.new("RGBA", (40, 110)) for t in things if t.d["type"] == "bough" for q, _ in t.d["hold"]}; keep = {}
    def open_(p, *a, **k):
        for q, im in (*gone.items(), *OWN.items()):
            if str(p).endswith(q): return im.copy()
        return 开(p, *a, **k)
    old = sys.argv; sys.argv = ["town_map.py", "屏", str(x), str(y), "-", "--newlook"]; Image.open = open_
    try:
        W = runpy.run_path(str(ROOT / "tools/town_map.py"), run_name="town"); g = W["whole"].__globals__; crowd = g["crowd"]; X0, Y0 = g["X0"], g["Y0"]; box = (x - X0, y - Y0, x - X0 + 480, y - Y0 + 270); cut = lambda im: np.array(im.crop(box).convert("RGB"))
        keep["层"] = []
        def c2(im, *a): u = cut(im); crowd(im, *a); v = cut(im); keep["人"] = v, (u != v).any(-1)
        g["CLOCK"] = sec; g["crowd"], g["hung"] = c2, lambda im, l: keep["层"].append((l, cut(im))); g["dipped"] = lambda im: keep["层"].append(("水里", cut(im))); F = cut(W["whole"](屋里))
    finally: Image.open = 开; sys.argv = old
    people, on = keep["人"]; yy, xx = np.mgrid[0:270, 0:480]; z = np.zeros_like(on)
    for t in things:
        if t.d["type"] == "shed": z |= on & (xx + x >= t.d["x0"]) & (xx + x < t.d["x1"]) & (yy + y < t.d["y"]) & (yy + y > t.d["y"] - 60)
    L = keep["层"]; 后 = [q[1] for q in L[1:]] + [F]                                         # 每一层零件画上去以后，再盖回后来才画的那些像素
    return L[0][1], [(l, b, (b != a).any(-1) & ~z) for (l, a), b in zip(L, 后)], (people, z)


WIDE = json.loads((ROOT / "data/maps/sand_jing.json").read_text())["wide"]
def film(name, out):
    q = FILMS[name]; x, y = q["cam"]; names = [t["name"] for t in A]; H.THINGS[:] = A; pick = [t["name"] for t in A if t["type"] not in ("dangle", "rooted") and (t["x0"] if "x0" in t else t["x"] - 12) < x + 480 and (t["x1"] if "x1" in t else t["x"] + 12) > x]
    w = H.World(pick, q["road"], q["x"], q["todo"], q["ladders"], q.get("y")); T = list(w.t.values()); 底 = [base(x, y, T, k / 10 if q.get("水") else None, "屋里" in q) for k in range(8 if q.get("水") else 1)]; a, 层, (man, z) = 底[0]; tmp = Path(tempfile.mkdtemp())
    import jishi_art as ji
    pics = {f.stem: f for f in (ROOT / "art/newlook/areas").glob("sand_ji_*/props/*.png")}
    for i in range(int(q["sec"] * 60)):
        w.step()
        if i % 2: continue
        P = H.Paper(x, y); a, 层, _ = 底[i // 6 % len(底)]; P.a[:] = a
        for l, F, over in 层: dip(P.a, x, y, T, i / 60 if len(底) > 1 else 0.) if l == "水里" else put(P, [t for t in T if t.d["layer"].split("@")[0] == l]); P.a[over] = F[over]
        for t in T:
            for n, X in t.d["hold"] if t.d["type"] == "bough" else ():                     # 拴在树枝上的，停着的那张跟着上下
                w_ = next(q for q in WIDE if q["layer"] == n and q.get("look") == "new"); b = w_["hang"]["bits"][0]; c = b["cell"]; P.img(H.rgba(ROOT / w_["pic"].removeprefix('res://planets/'))[c[1]:c[1] + c[3], c[0]:c[0] + c[2]], w_["at"][0] + b["at"][0], w_["at"][1] + b["at"][1] + H.rnd(t.off(X)))
            if t.d["type"] != "shed": continue
            dx, dy = H.rnd(t.h[0]), H.rnd(t.v[0])
            for n in t.d["riders"]:
                if "收" in n: continue
                L = ji.LITTLE[n]; X, Y, _, _ = ji.RECT[L["块"]]; at = ji.town([X + L["本地"][0], Y + L["本地"][1]]); P.img(H.rgba(pics[n]), at[0] + dx, at[1] + dy)
            m = np.roll(z, (dy, dx), (0, 1)); P.a[m] = np.roll(man, (dy, dx), (0, 1))[m]
        g, ax, ay = w.her.frame(); fx, fy = w.feet(); P.img(g, fx - ax, fy - ay)
        for d in w.host.grains: P.px(H.rnd(d[0]), H.rnd(d[1]), d[5])
        Image.fromarray(P.a).save(tmp / f"{i // 2:04d}.png", compress_level=1)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", str(tmp / "%04d.png"), "-vf", "scale=iw*3:ih*3:flags=neighbor", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out)], check=True); print(out, tmp)


# 坐标是镇上大图的（集市.json 的减 1960、460）
FILMS = {
    "挂铺": dict(cam=(6440, 330), road=[[[6460, 325], [6660, 319]], [[6616, 492], [6744, 492]], [[6574, 676], [6720, 676]]], x=6656, y=322, sec=11, ladders=["梯8616_779", "梯8680_952"],
        todo=[("等", .2), ("爬", 492), ("等", .5), ("走", 6636), ("等", .8), ("跳",), ("等", 1.6), ("走", 6735), ("等", .6), ("走", 6720), ("爬", 600), ("等", 9)]),
    "停车棚": dict(cam=(5430, 230), road=[[[5440, 411], [5700, 408]], [[5460, 300], [5760, 300]]], x=5520, y=409, sec=10, ladders=["梯7436_760"],
        todo=[("等", .3), ("走", 5476), ("爬", 300), ("等", .3), ("走", 5600), ("跳",), ("等", 1.2), ("跑", 5740), ("等", 9)]),
    "木廊": dict(cam=(7640, 480), road=[[[7800, 608], [8344, 608]], [[8036, 778], [8144, 778]]], x=7900, y=608, sec=10, ladders=["梯10032_1068"],
        todo=[("等", .3), ("走", 7980), ("跳",), ("等", 1.), ("走", 8072), ("爬", 778), ("等", .2), ("走", 8110), ("跳",), ("等", 9)]),
    # 暗渠：镇坐标
    "大缸的架子": dict(cam=(2060, -1780), road=[[[2240, -1536], [2330, -1536]], [[2240, -1660], [2340, -1660]], [[2205, -1832], [2270, -1832]]], x=2322, y=-1536, sec=11, ladders=["缸沿梯", "腰板梯"],
        todo=[("等", .2), ("走", 2300), ("爬", -1660), ("等", .2), ("走", 2322), ("跳",), ("等", 1.6), ("走", 2254), ("爬", -1832), ("等", 9)]),
    "井底倒影": dict(cam=(3200, -1310), road=[[[3260, -1166], [3440, -1166], [3620, -1166]]], x=3400, y=-1166, sec=9, ladders=["歇脚井下半截"], 水=True,
        todo=[("等", .4), ("走", 3440), ("爬", -1262), ("等", .8), ("爬", -1166), ("等", .3), ("走", 3500), ("等", 9)]),
    "短井": dict(cam=(1300, -1310), road=[[[1400, -1126], [1700, -1126]]], x=1490, y=-1126, sec=9, ladders=["短井上半截", "短井下半截"], 通了=["短井下半截"], 水=True,
        todo=[("等", .4), ("走", 1540), ("爬", -1250), ("等", .8), ("爬", -1126), ("等", .3), ("走", 1590), ("等", 9)]),
    # 陶瓦镇：镇坐标
    "上街斜板": dict(cam=(790, -40), road=[[[960, 10], [1240, 10]], [[800, 180], [1240, 180]]], x=1100, y=180, sec=10, ladders=["上街斜板"],
        todo=[("等", .2), ("走", 1053), ("爬", 10), ("等", .2), ("走", 1060), ("等", .5), ("走", 1013), ("爬", 180), ("等", 9)]),
    "屋顶梯": dict(cam=(740, 120), road=[[[800, 180], [1240, 180]], [[602, 263], [860, 263], [886, 276], [912, 280], [920, 260], [935, 249], [950, 243], [972, 240], [994, 243], [1009, 249], [1020, 256], [1032, 280], [1440, 280]], [[800, 399], [1240, 399]]], x=850, y=263, sec=13, ladders=["屋顶梯", "瓦匠长梯"],
        todo=[("等", .2), ("走", 886), ("爬", 180), ("等", .3), ("爬", 276), ("等", .2), ("走", 1020), ("等", .2), ("走", 1100), ("跳",), ("等", 1.4), ("跑", 1190), ("等", 9)]),
    "瓜棚": dict(cam=(3680, 190), road=[[[3780, 408], [4160, 408]], [[3836, 328], [3930, 328]]], x=3990, y=408, sec=10, ladders=["瓜棚梯"],
        todo=[("等", .2), ("走", 3930), ("爬", 328), ("等", .2), ("走", 3912), ("跳",), ("等", 1.8), ("走", 3930), ("爬", 408), ("等", 9)]),
    "镇口木桥": dict(cam=(-500, 190), road=[[[-600, 400.4], [-480, 400.4], [-460, 396], [-20, 396], [-10, 402], [100, 402]]], x=-470, y=396, sec=8, ladders=[],
        todo=[("等", .2), ("走", -330), ("跳",), ("等", 1.2), ("跑", -120), ("跳",), ("等", 9)]),
    "沟上板": dict(cam=(4440, 230), road=[[[4400, 412.8], [4520, 412.8], [4840, 410.5], [4960, 410.5]]], x=4500, y=412, sec=8, ladders=[],
        todo=[("等", .2), ("走", 4610), ("跳",), ("等", 1.2), ("跑", 4790), ("等", 9)]),
    "鼓楼": dict(cam=(7800, -160), road=[[[7928, -88], [8154, -88]], [[7886, 104], [7983, 104]]], x=8010, y=-88, sec=9, ladders=[],
        todo=[("等", .4), ("走", 8090), ("等", .4), ("跳",), ("等", 1.4), ("走", 7950), ("跳",), ("等", 9)]),
    "鼓楼西檐": dict(cam=(7700, 0), road=[[[7886, 104], [7983, 104]]], x=7965, y=104, sec=6, ladders=[],
        todo=[("等", .4), ("走", 7940), ("跳",), ("等", 1.2), ("走", 7898), ("等", 9)]),
    "翻了的车": dict(cam=(4060, 200), road=[[[4254, 370], [4340, 370]]], x=4264, y=370, sec=6, ladders=[],
        todo=[("等", .4), ("走", 4290), ("跳",), ("等", 1.2), ("走", 4320), ("等", 9)]),
    "大树枝": dict(cam=(330, 150), road=[[[350, 400], [640, 400]], [[465, 280], [536, 280]]], x=530, y=280, sec=13, ladders=[],
        todo=[("等", .3), ("走", 484), ("等", 1.), ("跳",), ("等", 2.6), ("走", 515), ("等", .4), ("跳",), ("等", 2.), ("跑", 430), ("等", 9)]),
    # 屋里：镇坐标
    "漂姐家": dict(cam=(120, 0), road=[[[250, 180], [394, 180]], [[250, 116], [394, 116]]], x=300, y=180, sec=8, ladders=["屋里梯_piao"], 屋里=True,
        todo=[("等", .3), ("走", 382), ("爬", 116), ("等", .3), ("走", 340), ("等", .5), ("走", 382), ("爬", 180), ("等", 9)]),
    "粮行": dict(cam=(8900, 120), road=[[[9000, 308.3], [9166, 308.3]], [[9004, 242], [9166, 242]]], x=9060, y=308, sec=8, ladders=["屋里梯_liang2"], 屋里=True,
        todo=[("等", .3), ("走", 9140), ("爬", 242), ("等", .3), ("走", 9090), ("等", .5), ("走", 9140), ("爬", 308), ("等", 9)]),
}
if __name__ == "__main__":
    A = load(FILMS[sys.argv[3]].get("通了", ()) if sys.argv[1] == "动" else ()); swap(); host = H.Host(); see = lambda x, y: [H.MAKE[t["type"]](t, host) for t in A if t["type"] not in ("dangle", "rooted") and (t["x0"] if "x0" in t else t["x"] - 12) < x + 480 and (t["x1"] if "x1" in t else t["x"] + 12) > x]
    if sys.argv[1] == "比":
        k = int(sys.argv[3]); T = []
        for q in sys.argv[4:]:
            x, y = map(int, q.split()[:2]); c = [int(v) for v in q.split()[2:]] or [0, 0, 480, 270]; a, b = shot(x, y, [], False)[1], shot(x, y, see(x, y))[1]; print(q, "不一样的像素", int((a != b).any(-1).sum()))
            a, b = [np.array(Image.fromarray(v).crop(c).resize(((c[2] - c[0]) * k, (c[3] - c[1]) * k), 0)) for v in (a, b)]; T.append(np.concatenate([a, np.full((4, a.shape[1], 3), (200, 60, 200), np.uint8), b]))
        h = max(len(t) for t in T); Image.fromarray(np.concatenate([np.pad(t, ((0, h - len(t)), (0, 6), (0, 0))) for t in T], 1)).save(sys.argv[2])
    else: film(sys.argv[3], sys.argv[2])
