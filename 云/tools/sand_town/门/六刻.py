"""每扇门拼六刻：门外站着 → 半个身子进去 → 全进去、外面变黑 → 站在屋里 → 往外走半个身子 → 出来。不开 Godot。
python3 -B 六刻.py 出图的文件夹 [--傍晚] [--看 秒,秒…] 块/屋[#第几扇门] …      --看 = 只看按下进门以后的这几秒（负数 = 按下出门以后）
主角跑的是 scripts/hero_body.gd 本身，前墙、门扇、洞照 scripts/door.gd，压暗用 scripts/indoor.gdshader 真的着色器，别的照 tools/town_map.py。屋里的灯光（sun_room.gdshader）没算"""
import sys, os, json, math, inspect
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = Path(os.environ.get("GT_R") or HERE.parents[3] / "云/planets"); ARGS = sys.argv[1:]; os.chdir(R); sys.dont_write_bytecode = True
sys.path[:0] = [str(R / "tools"), str(HERE / "主角推算")]
import numpy as np
from PIL import Image
sys.argv = ["x"]; import fresh, sun_shot as G, emu as E
from gd2py import V2, L as GL
import 让开 as Y2
EVE = "--傍晚" in ARGS; _open, _pics = Image.open, {}
def pic(p):
    p = str(p)
    if p not in _pics: _pics[p] = _open(p); _pics[p].load()
    return _pics[p]
class Pics:                                        # 图只读一次；swap 里的换成现做的
    swap = {}
    def __getattr__(s, k): return getattr(Image, k)
    def open(s, p, *a): return s.swap.get(str(p)) or pic(p).copy()
PICS = Pics(); _town = {}; HOOK = {}; HUSH = [None, 0.]
def town(deep):
    """town_map 的一份，whole() 里插三个钩子：屋里的人后面、前墙后面、她站着的那一层"""
    if deep in _town: return _town[deep]
    import importlib.util
    sys.argv = ["town_map.py", "屏", "2000", "-1737" if deep else "199", "--newlook"] + (["--傍晚", "--时段", "evening"] if EVE else [])
    s = importlib.util.spec_from_file_location("tm%d" % deep, R / "tools/town_map.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); src = inspect.getsource(m.whole)
    def sub(a, b, n=1): nonlocal src; assert src.count(a) == n, (a, src.count(a)); src = src.replace(a, b)
    sub('if not open_: houses("前墙")', 'HOOK.get("屋里", id)(im); houses("前墙")'); sub('if not open_: houses("前景")', 'houses("前景")'); sub('wides(im, [["main", 8]], open_)', 'HOOK.get("外面", id)(im); wides(im, [["main", 8]], open_)')
    sub('(open_ and p.get("fades"))', 'gone(p.get("fades"), b["id"])'); sub('not (open_ and s.get("fades"))', 'not gone(s.get("fades"), s["area"])'); sub('props(True); wides', 'HOOK.get("洞影", id)(im); props(True); wides')
    m.HOOK = HOOK; m.gone = gone; m.Image = PICS; exec(compile(src, "whole", "exec"), m.__dict__)
    real = m.wides
    def wides(im, slots, open_):
        keep = m.J["wide"]; near = lambda w: "solid" in w or "with" in w; k = HUSH[2] if len(HUSH) > 2 else 1; m.J["wide"] = [w for w in keep if not gone(w.get("fades"), "") and not (k <= 0 and near(w))]      # 近处的大件：她进了屋就淡掉（stream.gd 的 cover）
        if 0 < k < 1:
            for w in m.J["wide"]:
                if near(w): p = str(R / w["pic"].removeprefix('res://planets/')); t = pic(p).convert("RGBA"); t.putalpha(t.getchannel("A").point(lambda v: round(v * k))); PICS.swap[p] = t
        real(im, slots, open_); m.J["wide"] = keep
    if m.J: m.wides = wides
    def crowd(im, C, open_):                       # 和 crowd.gd 的 _past 一样：路人走到她进去的那家前面就淡掉
        b = next((b for b in m.B if b["id"] == C["block"]), None)
        if b is None: return
        for p in m.crowd_spots.people(m.PART, False):
            n, q, f, x, y = m.crowd_spots.now(p, 20.0); a = 1.
            for h in C["houses"]:
                if h["id"] == HUSH[0] and abs(y - h["y"]) < 14: a = min(a, 1 - sm(0, 1, HUSH[1]) * (sm(0, 24, min(x - h["x0"] + 24, h["x1"] + 24 - x)) if p["x0"] != p["x1"] else float(p["home"] == h["id"])))
            k = m.crowd_spots.book(p["who"])[1]["cols"]; c = pic(R / f"art/patrol/{n}/{n}.png").convert("RGBA").crop((q % k * 80, q // k * 68, q % k * 80 + 80, q // k * 68 + 68))
            if f < 0: c = c.transpose(Image.FLIP_LEFT_RIGHT)
            if a < 1: c.putalpha(c.getchannel("A").point(lambda v: round(v * a)))
            m.put(im, c, b["x"] - m.X0 + round(x) - (43 if f < 0 else 36), b["y"] - m.Y0 + round(y) - 63)
    m.crowd = crowd; m.ALL = m.B; _town[deep] = m; return m
def gone(f, block):
    """跟着这家前墙淡掉的"""
    if not f or not HUSH[0]: return False
    f = f if "/" in f else block + "/" + f; return f == HUSH[0] and HUSH[1] > .5
def shot(cam):
    k = 1 - sm(0, 1, HUSH[1]) if HUSH[0] else 1          # 游戏里墙前的人和东西是渐渐没的（door.gd 的 hush），不是一下子
    if not .02 < k < .98: return shot_(cam)
    keep = HUSH[1]; HUSH[1] = 0.; a = shot_(cam); HUSH[1] = 1.; b = shot_(cam); HUSH[1] = keep; return Image.blend(b, a, float(k))
def shot_(cam):
    m = town(cam[1] < -700 and cam[0] < 5700); m.SHOT = m.CAM = [int(cam[0]), int(cam[1])]; m.X0, m.Y0, m.W, m.H = m.CAM[0], m.CAM[1], 480, 270
    m.B = [b for b in m.ALL if b["x"] - 700 < cam[0] + 480 and b["x"] + b["w"]["size"][0] + 700 > cam[0]]; return m.whole(False).convert("RGB")
# ---------------------------------------------------------------- 房子和门
BOOK = json.loads(Path("data/doors.json").read_text()); LEAF = pic("art/newlook/doors.png").convert("RGBA"); BLOCKS = {b["id"]: b["at"] for f in ("sand", "sand_lg") for b in json.loads(Path(f"data/maps/{f}.json").read_text())["blocks"]}
def house(key, n=0):
    b, h = key.split("/"); w = fresh.walk(b, True); s = next(q for q in w["houses"] if q["id"] == h); o = BLOCKS[b]; at = (o[0] + s["at"][0], o[1] + s["at"][1]); d = BOOK["houses"][key]["doors"][n]
    ds = s.get("doors") or [[s["enter"], s["rooms"][0][3]]]; dr = art = Path(f"art/newlook/areas/{b}/houses/{h}")
    return dict(bx=[BOOK["houses"][key]["box"]], key=key, b=b, h=h, s=s, at=at, d=d, all=BOOK["houses"][key]["doors"], hole=[d["hole"][i] + at[i % 2] for i in range(4)], box=[BOOK["houses"][key]["box"][i] + at[i % 2] for i in range(4)], y=o[1] + ds[n][1], x=at[0] + (d["hole"][0] + d["hole"][2]) / 2, dir=art,
                rooms=[[o[0] + r[0], o[1] + r[1], o[0] + r[2], o[1] + r[3]] for r in s["rooms"]], w=w, o=o, name=s["name"])
def ground(h, x0, n):
    """脚底下那条地面，每一列第一行实的在哪"""
    D = json.loads(Path("data/ground_new.json").read_text())["paths"]; out = [math.inf] * n
    for i, p in enumerate(h["w"]["paths"]):
        if p["kind"] == "ladder": continue
        q = np.array(p["points"], float); t = D.get(f"{h['b']}#{i}", {}); o = np.argsort(q[:, 0], kind="stable")
        for x in range(max(x0, math.ceil(q[:, 0].min()) + h["o"][0]), min(x0 + n, math.floor(q[:, 0].max()) + 1 + h["o"][0])):
            y = np.interp(x - h["o"][0], q[o, 0], q[o, 1]); k = x - h["o"][0] - int(t.get("x", 0)); y = E.rt(y) + (t["d"][k] if t and 0 <= k < len(t["d"]) else 0) + h["o"][1]
            if abs(y - h["y"]) < 30 and abs(y - h["y"]) < abs(out[x - x0] - h["y"]): out[x - x0] = y
    return out
# ---------------------------------------------------------------- door.gd 的钟
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); lerp = lambda a, b, k: a + (b - a) * k; to = lambda a, b, d: b if abs(b - a) <= d else a + math.copysign(d, b - a)
HUSH_, GROW, SHRINK, DIM, FREE, LEAVE, NONE = .22, .56, .54, .78, .5, .16, .002
PUSH = {"木": [(.08, 0), (.12, 1), (.17, 2), (.21, 3), (.27, 4)], "帘": [(.06, 0), (.1, 1), (.17, 2), (.23, 3)]}
BACK = {"木": [(0, 4), (.3, 3), (.46, 2), (.58, 1), (.66, 0), (.74, 1), (.86, 0)], "帘": [(0, 3), (.12, 4), (.22, 5), (.36, 6), (.54, 7), (.72, 6), (.86, 0)]}
ease = lambda k: lerp(k, sm(0, 1, k), .5); grown = lambda o: math.sqrt(1 + 3 * ease(o)) - 1; _num = lambda k: json.loads(next(l for l in Path("scripts/look_hero.gd").read_text().split("\n") if l.startswith("const " + k + " :=")).split(":=")[1].split("#")[0])
STOOP, SQUASH = _num("STOOP"), _num("SQUASH"); KILN = "sand_yaopo/yao"; DOWN, UP = .034, .05      # 弯到第几格帽顶多高；弯下去、直起来一格多久
stoop = lambda high: next((i for i, v in enumerate(STOOP) if v <= high), len(STOOP) - 1)
LOW = json.loads("{" + next(l for l in Path("scripts/look_hero.gd").read_text().replace("\n\t", " ").split("\n") if l.startswith("const LOW")).split("{", 1)[1].split("}")[0] + "}"); F = 1 / 60
class Go:
    """按 ↑ 进去，站到屋里，再按 ↓ 出来。每一帧记下所有的数和她的样子"""
    def __init__(s, h, face=1, wait=1.6, out=1.4, still=.5):
        s.h = h; s.b = b = E.g["Body"](); x = h["x"]; b.ground_x = int(x) - 200; b.ground = GL(ground(h, b.ground_x, 401)); b.facing = face; s.face = face; g = b.floor_at(x); y = (g if g < 1e9 else h["y"]) - 1; b.put(V2(x, y)); s.at = (x, y)
        s.hush = s.open = s.dim = 0.; s.f = 0; s.t = 9.; s.push = False; s.act = None; s.anim = 0.; s.on = False; s.cover = 1.; s.fr = {}; s.di = 0; s.bt = 0.
        for i in range(int(still / F)): s.her("", 999, 64)
        s.keep(-9.)
        s.act = [1, 0.]; s.on = True; s.gi = 0; s.step_t = 0.
        for i in range(int(wait / F)): s.step(True); s.keep((i + 1) * F)
        s.act = [-1, 0.]; s.on = False
        for i in range(int(out / F)): s.step(False); s.keep(-(i + 1) * F)
    def step(s, on):
        s.dim = to(s.dim, float(on), F / DIM); s.cover = to(s.cover, float(not on), F / (.2 if on else .3))
        if on:
            s.hush = to(s.hush, 1., F / HUSH_)
            if s.hush >= 1: s.open = to(s.open, 1., F / GROW)
        else:
            s.open = to(s.open, 0., F / SHRINK)
            if s.open < .1: s.hush = to(s.hush, 0., F / HUSH_)
            if s.hush > 0 or s.dim > 0: s.open = max(s.open, NONE * .5)
        push = s.act is not None or s.open > NONE
        if "kind" in s.h["d"]:
            tb = (PUSH if push else BACK)[s.h["d"]["kind"]]
            if push != s.push:
                s.push = push; s.t = 0.
                if push and s.f > 0: s.t = tb[1][0]
                for t, f in tb:
                    if f == s.f and f > 0: s.t = t; break
            s.t += F
            for t, f in tb:
                if s.t >= t: s.f = f
        a = s.act; door = s.h["hole"][2] - s.h["hole"][0]; q = s.hole(); x = s.at[0]; w = min(q[2] - q[0], 2 * max(door * .5, min(x - q[0], q[2] - x))); wide = min(door - 1 + (w - door) * .8, 64) if s.open < 1 else 64
        low, high = s.at[1] + 1 - s.h["hole"][1], s.at[1] + 1 - q[1] if s.open < 1 else 999; s.behind = False
        if a is None: return s.her("", 999, 64)
        if s.h["key"] == KILN: high = low
        a[1] += F; t = a[1]
        if a[0] > 0:
            if t < HUSH_: go = t >= HUSH_ - stoop(low) * DOWN; return s.her("fold" if go else "touch" if "kind" in s.h["d"] else "", low if go else 999, 64)
            if t >= FREE and (high >= STOOP[0] and s.di == 0 or s.b.flat >= 1): s.act = None; return s.her("", 999, 64)
            return s.her("fold", high, wide)
        if t < FREE: return s.her("fold", low, wide)      # 先在门洞里弯好，墙从她背后盖回来
        if t > 1.1: s.act = None
        s.her("out", 999, 64)
    def her(s, pose, high, wide):
        """look_hero.gd 的 door_pose 和 _free"""
        b = s.b; go = stoop(high) if pose in ("fold", "out") else 0; s.bt += F
        if b.flat > 0: s.di = go
        elif s.di != go and s.bt >= (DOWN if go > s.di else UP) - 1e-3: s.di += 1 if go > s.di else -1; s.bt = 0.
        i = s.di; b.narrow = min(1, max(.35, wide / 60)) if pose == "fold" else 1.; b.tuck = -float(SQUASH[i]); b.low = LOW.get(s.h["key"], 0.) if s.dim > .3 else 0.
        b.grab = V2(s.at[0] + b.facing * 15, s.at[1] - 27) if pose == "touch" else V2.INF
        if s.h["key"] == KILN:                               # 弯到底过门，进去了再摊平
            b.flat = lay(b.flat, s.on and s.open >= .6); q = s.h["rooms"]; x = s.at[0]; l, e = x - q[0][0], q[-1][2] - x; far = l if b.facing > 0 else e; b.spread = 1. if far >= 36 else .8 if far >= 27 else .6
            if b.flat > 0: b.tuck = 0.; b.narrow = min(1, max(.5, min(l, e) / 30))
            go = min(max(x, q[0][0] + 23), q[-1][2] - 25) - x if b.flat > 0 else 0.; s.kx = to(getattr(s, "kx", 0.), go, .8)      # 摊平了有半件大衣宽，离墙头不够的往里挪，不探到墙外
        b.walk(F, V2(s.at[0] + getattr(s, "kx", 0.), s.at[1]), 0., 0, False); s.anim += F; s.i = i; s.touch = pose == "touch"
    def hole(s):
        k = Y2.clear(s.h, Y2.front(s.open, ease)) if s.open < 1 else 999; a, b = s.h["hole"], s.h["box"]; return [max(b[0], E.rt(a[0] - k)), max(b[1], E.rt(a[1] - k)), min(b[2], E.rt(a[2] + k)), max(a[3], min(b[3], E.rt(a[3] + k)))]
    def keep(s, t):
        b = s.b; o = None
        s.fr[round(t, 3)] = dict(t=t, hush=s.hush, cover=s.cover, open=s.open, dim=s.dim, f=s.f, hole=s.hole(), behind=getattr(s, "behind", False), i=s.i, touch=s.touch, body=freeze(b), anim=s.anim)
def lay(flat, down):
    """窑里缩成一团 ↔ 摊平：中间过两格半摊的（披风那几格本来就有）"""
    if down: return min(max(flat, .55) + F / .3, 1.) if flat < 1 else 1.
    return flat - F / .22 if flat > .55 else 0.
def freeze(b): import copy; return copy.deepcopy(b)
def draw_her(q):
    b = q["body"]
    if q["i"] > 0 and b.flat < .02:
        o = E.legs(b, 0, 6, [0, 1, 2, 3, 4, 5]); L_ = b.facing < 0; return E.over(o, E.coat(b, (q["i"] - 1, 7), (51 if L_ else 54, 30), L_, True))
    return E.frame(b, q["anim"], q["touch"])
# ---------------------------------------------------------------- 拼一刻
G.context()
def wall(h, q, leaf=True):
    """前墙：挖掉洞，画上边和门扇。返回 (前墙, 洞影那几块)"""
    f = pic(h["dir"] / "前墙.png").convert("RGBA"); a = np.array(f)
    if q["open"] >= 1: return Image.new("RGBA", f.size), []
    return parted(h, q, leaf, a)
def shares(h, open_, a, x0, y0, W, H):
    """这块里每个像素的前墙没了几成；整面墙一共没了几成"""
    f = Y2.front(open_, ease); return Y2.gone(Y2.when(h, x0, y0, W, H), f), f
def parted(h, q, leaf, a):
    H, W = a.shape[:2]; o = a.copy().astype(float); part = q["open"] > NONE; g = np.zeros((H, W)); f = 0
    if part: g, f = shares(h, q["open"], a, 0, 0, W, H); x0, y0, x1, y1 = h["d"]["hole"]; g[max(y0, 0):y1, max(x0, 0):x1] = 1
    o[..., 3] *= 1 - g
    for d in h["all"]:
        if "kind" not in d or not leaf: continue
        c = d["cell"]; k = q["f"] if d is h["d"] else 0; t = np.array(LEAF.crop((c[0] + c[2] * k, c[1], c[0] + c[2] * k + c[2], c[1] + c[3]))); Y, X = np.mgrid[:c[3], :c[2]]; Y, X = Y + d["at"][1], X + d["at"][0]; m = t[..., 3] > 0; t = t.astype(float); t[..., 3] *= 1 - (g[Y, X] if d is not h["d"] else float(Y2.gone(Y2.LEAF, f)) if part else 0); o[Y[m], X[m]] = t[m]
    sh = []
    for d in h["all"]:
        if "shade" in d: c = d["shade"]; t = np.array(LEAF.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])).convert("RGBA")).astype(float); t[..., 3] *= min(1, max(0, 1 - grown(q["open"]) * 6)); sh.append((Image.fromarray(t.astype(np.uint8)), h["at"][0] + d["shade_at"][0], h["at"][1] + d["shade_at"][1]))
    return Image.fromarray(o.round().astype(np.uint8)), sh
def dusk(h, cam, q, me):
    """屋外的暗跟着前墙走：墙一共没了几成就暗几成；屋里那块亮，也只亮在墙已经没了的地方。算法在 indoor.gdshader 里"""
    much = Y2.share(h, Y2.front(q["open"], ease)) if NONE < q["open"] < 1 else float(q["open"] >= 1)
    return veil(h, cam, much, me, (Y2.front(q["open"], ease), Y2.reach(h)) if q["open"] < 1 else (9., 1e5)), much
def veil(h, cam, much, me, part=(9., 1e5)):
    """indoor.gdshader。me = 她这一帧画出来的那张和左上角"""
    if much <= 0: return np.ones((270, 480, 3))
    t = str(h["dir"] / "室内.png"); b = h["dir"] / "屋身.png"; b = str(b if b.exists() else h["dir"] / "前墙.png"); s = pic(t).size; box = [float(h["at"][0]), float(h["at"][1]), *map(float, s)]; SOFT = {"sand_qu_x2/tao": .55, "sand_lg_an/quan": .6, "sand_yaopo/yao": .8}
    un = dict(dark=[.34, .255, .2] if EVE else [.27, .2, .155], much=float(much * SOFT.get(h["key"], 1)), room_a=dict(tex=t), room_b=dict(tex=t), body_a=dict(tex=b), body_b=dict(tex=b), box_a=box, gate_a=[float(v) for v in h["hole"]], gate_b=[0.] * 4, part_a=[float(v) for v in part], part_b=[9., 1e5], lit_a=1., lit_b=0., box_b=[0.] * 4, me=dict(tex="art/octo/octo.png"), me_box=[0.] * 4, me_from=[0., 0.], me_flip=0.)
    G.frame(dict(cam=[float(c) for c in cam], items=[dict(z=0, at=[float(c) for c in cam], size=[480, 270], m=dict(shader="res://planets/scripts/indoor.gdshader", add=False, un=un))])); v = G.grab() / 255.
    if me is not None: v[me] = 1.
    return v
def camera(h, q):
    x, y = h["x"], h["y"]; left = x - 240; r = h["rooms"]; a, b = min(p[0] for p in r), max(p[2] for p in r)
    if b - a < 480: left += ((a + b) / 2 - 240 - left) * .55 * sm(0, 1, q["dim"])
    return int(round(max(left, 640) if y < -700 and x < 5700 else max(left, -1960))), int(round(y - 190))
def moment(h, q, her=True, raw=False):
    cam = camera(h, q); f, sh = wall(h, q); full = str(R / h["dir"] / "前墙.png"); PICS.swap = {full: f}; HUSH[:] = [h["key"], q["hush"], q["cover"]]; m = town(cam[1] < -700 and cam[0] < 5700); me = [None]
    a = draw_her(q) if her else None
    def put_her(im):
        if a is None: return
        k = a; b = q["body"]; X, Y = int(b.px) - 92 - cam[0], int(b.py) - 100 - cam[1]; t = Image.fromarray(k.astype(np.uint8)); m.put(im, t, X, Y)
        if not q["behind"]: z = np.zeros((270, 480), bool); ys, xs = np.nonzero(a[..., 3] > 127); ys, xs = ys + Y, xs + X; ok = (ys >= 0) & (ys < 270) & (xs >= 0) & (xs < 480); z[ys[ok], xs[ok]] = True; me[0] = z
    HOOK.clear(); HOOK["洞影"] = lambda im: [m.put(im, t, x - cam[0], y - cam[1]) for t, x, y in sh]; HOOK["屋里" if q["behind"] else "外面"] = put_her
    aw = R / h["dir"] / "前景.png"
    if aw.exists() and q["hush"] > 0:
        t = np.array(pic(aw).convert("RGBA")).astype(float); t[..., 3] *= 1 - sm(0, 1, q["hush"]); PICS.swap[str(aw)] = Image.fromarray(t.astype(np.uint8))
    im = np.array(shot(cam)).astype(float); HOOK.clear(); PICS.swap = {}
    return Image.fromarray((im * dusk(h, cam, q, me[0])[0]).round().clip(0, 255).astype(np.uint8)), cam
SIX = [-9., .26, .6, 1.6, -.38, -.62]
def at(go, t): return go.fr[min(go.fr, key=lambda k: abs(k - t) if (k < 0) == (t < 0) or t == -9 else 99)]
def strip(key, times=SIX, face=1, box=(130, 90, 350, 220)):
    k, n = (key.split("#") + ["0"])[:2]; h = house(k, int(n)); go = Go(h, face); out = []
    for t in times: im, cam = moment(h, at(go, t)); x = int(round(h["x"])) - cam[0]; out.append((im, (x - 110, 86, x + 110, 216)))
    return h, go, out
if __name__ == "__main__":
    import time; out = Path(os.environ.get("PWD", "."), ARGS[0]); out.mkdir(parents=True, exist_ok=True); ts = [float(v) for v in ARGS[ARGS.index("--看") + 1].split(",")] if "--看" in ARGS else SIX
    if "--动" in ARGS:                                      # 从头到尾一段 30 帧的 mp4，每扇半分钟上下
        import subprocess
        for key in [a for a in ARGS[1:] if "/" in a]:
            k, n = (key.split("#") + ["0"])[:2]; h = house(k, int(n)); go = Go(h, wait=1.5, out=1.0); ks = [-9.] * 6 + sorted(t for t in go.fr if t > 0)[::2] + sorted((t for t in go.fr if -9 < t < 0), reverse=True)[::2]; p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "480x270", "-r", "30", "-i", "-", "-vf", "scale=1440:810:flags=neighbor", "-pix_fmt", "yuv420p", "-crf", "16", str(out / (h["name"] + ("" if n == "0" else "东") + ".mp4"))], stdin=subprocess.PIPE)
            for t in ks: p.stdin.write(np.array(moment(h, go.fr[t])[0].convert("RGB")).tobytes())
            p.stdin.close(); p.wait()
        sys.exit()
    for key in [a for a in ARGS[1:] if "/" in a]:
        t0 = time.time(); h, go, s = strip(key, ts); W = Image.new("RGB", (3 * 223, -(-len(s) // 3) * 133)); [W.paste(im.crop(b), (i % 3 * 223, i // 3 * 133)) for i, (im, b) in enumerate(s)]
        W.resize((W.width * 2, W.height * 2), 0).save(out / (h["name"] + ("" if key.endswith("#0") or "#" not in key else "东") + ("_傍晚" if EVE else "") + ".png")); print(h["name"], round(time.time() - t0, 1), "秒")
