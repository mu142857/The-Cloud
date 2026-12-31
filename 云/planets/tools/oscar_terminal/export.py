"""把折跃站导出成游戏图。画面全从 halls.py、trip.py、cab.py、floors.py 来，这里只拆层、裁边、排帧，不画新东西。
出到 planets/art/oscar/terminal/ 和 planets/data/oscar_terminal.json；尺寸、楼层、速度都写进那份 json，脚本里不另抄一遍。
  python -B -m oscar_terminal.export 层 1 2 3 4 5 6 | 梯 | 客 | 主角 | 数       （分开跑，互不等）"""
import sys, json, math, shutil, numpy as np
from PIL import Image
from .halls import *
from .halls import _h
from . import halls as HL, trip as T, cab as C, beats, turn, shot1 as S1, shot2 as S2, shot3 as S3, floors as W, folk2, layout as Y
from .cab import LAMP, dup, light, noise, lamp_, panel_, base, slit, inside, big, G0, G1, GT, GW
from .ride import squash
OUT = HE.ROOT / "planets/art/oscar/terminal"; DATA = HE.ROOT / "planets/data"; PART = __import__("pathlib").Path("/tmp/oscar_terminal_part")       # 各步算出来的数先放这儿，最后「数」那一步合成一份
LOOP = 72                                                                  # 一个人的动作循环几拍，一拍 100 毫秒
WHO_WAIT = {1: ("stilt", 372, 204), 2: ("yak", 368, 196), 3: ("kettle", 372, 206), 4: ("moth", 122, 292), 5: ("angler", 402, 216)}      # 电梯口等着的人：谁、厅里站在电梯间第几列、从轿厢里看在屏幕第几列
RIDERS = ("cairn", "snail", "cactus", "trio", "hermit_sit", "bat", "puff") # 随机旅客。等电梯的那五位不在里头，所以不会撞见两个一样的
STAY = ("hermit_sit", "bat", "puff")                                       # 坐着、挂着、贴着顶的，中途不上不下
REACT = {"cairn": ("jolt", 12), "hermit_sit": ("jolt", 14), "snail": ("jolt", 9), "kettle": ("huff", 13), "bat": ("woke", 34)}
def save(im, name): p = OUT / name; p.parent.mkdir(parents=True, exist_ok=True); im = im if isinstance(im, Image.Image) else Image.fromarray(im); im.save(p, optimize=True); return im
def part(name, d): PART.mkdir(parents=True, exist_ok=True); (PART / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False))
def differ(a, b):
    """b 比 a 多画、改画的那些格"""
    a, b = np.array(a), np.array(b); q = (a != b).any(2); o = np.zeros_like(b); o[q] = b[q]; return o
class Sheet:
    """一位的全部帧：一样的只留一张，四周空白裁掉。at：人的脚底正中在原图哪一格"""
    def __init__(s, at): s.at, s.f, s.k = at, [], {}
    def add(s, a):
        k = a.tobytes()
        if k not in s.k: s.k[k] = len(s.f); s.f.append(a)
        return s.k[k]
    def write(s, name):
        m = np.max([f[..., 3] for f in s.f], 0) > 0; ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]; y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1; w, h = int(x1 - x0), int(y1 - y0); n = len(s.f); cols = max(1, min(n, 2000 // w)); o = np.zeros((h * -(-n // cols), w * cols, 4), np.uint8)
        for i, f in enumerate(s.f): o[i // cols * h:(i // cols + 1) * h, i % cols * w:(i % cols + 1) * w] = f[y0:y1, x0:x1]
        save(o, name); return dict(tex=name, w=w, h=h, cols=cols, n=n, ox=int(x0 - s.at[0]), oy=int(y0 - s.at[1]))
def breath_(a, fy):
    q = np.nonzero(a[..., 3].any(1))[0]; return squash(a, fy, min(66, fy - q[0]), -1)
shift = lambda L, dx, dy=0: [_mv(g, dx, dy) for g in L]
def _mv(g, dx, dy): o = Light(g.x + dx, g.y + dy, g.p, g.r, g.z, g.tint, g.cone, g.spill, g.wide); o.end = None if not g.end else g.end + dx; o.soft = g.soft; return o
# ---- 厅里的人：画墙的时候只记下来，另外一帧一帧出 ----
class Rec(list): dx = 0; dy = 0
REC = Rec(); _p, _pp, _go = HL.person, S1.put_person, S3.going
def rec_person(c, who, x, L, y=FL, flip=False, **o): c.shade(c.disc(x, FL + 2, 22, 2) & (c.Y > FL + 2), -.9); REC.append(dict(kind="整", who=who, x=x + REC.dx, y=y + REC.dy, L=shift(L, REC.dx, REC.dy), flip=flip, o=o))
def rec_put(c, who, x, y, L, flip=False, **o): REC.append(dict(kind="摆", who=who, x=x + REC.dx, y=y + REC.dy, L=shift(L, REC.dx, REC.dy), flip=flip, o=o))
def rec_go(c, who, x, y): REC.append(dict(kind="散", who=who, x=x, y=y, L=[], flip=False, o={}))
def hook(on):
    from . import worlds as WL; WL.person = rec_person if on else _p
    HL.person = rec_person if on else _p; HL.put_person = S1.put_person = S2.put_person = S3.put_person = rec_put if on else _pp; S3.going = rec_go if on else _go
def frames(r, name):
    """一位在厅里的人，自己的灯底下，动作一拍一帧"""
    who, x, y = r["who"], r["x"], r["y"]; L = shift(r["L"], 120 - x); s = Sheet((120, y)); seq = []; sd = (x * 7) % 60; walk = False; o = {k: v for k, v in r["o"].items() if k != "phase"}; rest = o.get("sleep")
    for b in range(LOOP if r["kind"] != "散" else 24):
        c = K(240, H)
        if r["kind"] == "散": vanish(c, who, 120, y, b)
        elif r["kind"] == "整": _p(c, who, 120, L, y=y, flip=r["flip"], **{**({} if rest else beats.pose(who, b / 10, sd)), **o})
        else: _pp(c, who, 120, y, L, r["flip"], **{**beats.pose(who, b / 10, sd), **o})
        a = c.arr()
        if r["kind"] != "散" and not walk and beats.breath(who, b / 10 * (.6 if rest else 1), sd): a = breath_(a, y)
        seq.append(s.add(a))
    return dict(who=who, x=int(x), y=int(y), **s.write(name), seq=pack(seq))
def pack(seq):
    """每拍第几帧；连着一样的并成 [帧, 拍数]"""
    o = []
    for q in seq:
        if o and o[-1][0] == q: o[-1][1] += 1
        else: o.append([q, 1])
    return o
def vanish(c, who, x, y, b):
    """正在走的那位：身子照 shot3.going，散上去的光点一拍一拍往上走，走到头从断口重新出来"""
    p, f = folk.person(who); light(p, [Light(60, 40, 1.4, 60, 40, "q")], .3, 1.1, .5); r = rng(9); cut = np.zeros(120); i = 0
    while i < 120: q = int(r.integers(1, 5)); cut[i:i + q] = r.integers(0, 12); i += q
    lift = np.round(np.sin(np.arange(120) * .7 + b / 24 * math.tau) * 1.2); cut = cut + lift; gone = p.Y < 108 - 38 + cut[None] - 6; edge = (p.m > 0) & ~gone & (p.Y < 108 - 38 + cut[None] - 1); p.m[gone] = 0; p.put(edge, "warp", 9, 0); c.over(p, x - 60, y - 108)
    for i in range(16): X, d, n, v = x + int(r.normal(0, 9)), int(r.integers(0, 40)), 1 + (r.random() < .4), int(r.integers(1, 3)); k = (d + b * v * 40 // 24) % 40; X += (0, 0, 1, 1, 0, -1)[(k // 7 + i) % 6]; c.rect(X, y - 34 - k, X + 1, y - 34 - k + n, "warp", 9.6 - k * .09, 0)
def lobby_(f, s=None):
    """电梯间那一屏，轿厢到了没到各一张"""
    if s is not None: c = W.V.sub(s.canvas, s.lob, s.lob + 480) if s.canvas.w > 480 else s.canvas; W._c["HL", f] = [Light(g.x - s.lob, g.y, g.p, g.r, g.z, g.tint) for g in s.L]; z = dup(c); light(z, [Light(240, 176, 2.4, 46, 14, "a", None, 1, 60)], .25, 1.2, .45); q = dup(c); q.l = np.maximum(q.l, z.l); q.a = np.maximum(q.a, z.a); W.V.pool(q, 240, FL, 74, 1); return c, q
    HL.gate(f); c = W.lobby(f); z = dup(c); light(z, [Light(240, 176, 2.4, 46, 14, "a", None, 1, 60)], .25, 1.2, .45); q = dup(c); q.l = np.maximum(q.l, z.l); q.a = np.maximum(q.a, z.a); W.V.pool(q, 240, FL, 74, 1); return c, q
def gates(L):
    """折门 33 格开合，从关严到开足"""
    n = 33; cols = 9; w, h = GW, 230 - GT; o = np.zeros((h * 4, w * cols, 4), np.uint8)
    for i in range(n): g = dup(C.gate(i / (n - 1))); light(g, L, .35, 1.2, .5); o[i // cols * h:(i // cols + 1) * h, i % cols * w:(i % cols + 1) * w] = g.arr()[GT:230, G0:G1]
    return o
def bake(im, rays):
    """灯拉在楼面上的几条长光长在楼面上，直接画进墙图；人的影子由 floor.gdshader 每帧算"""
    a = np.array(im); al = a[..., 3].copy(); q = reflect(a, FL + 3, H, rays, 0, 0, a.shape[1]); q[..., 3] = al; return Image.fromarray(q)
def lamps_(L): return [[round(g.x), round(g.y), round(g.r * 2.1), "#ffcd82" if g.tint == "a" else "#8fe6d2"] for g in L if g.p > .7]
def floor(f):
    if f > 2: return world_(f)
    REC.clear(); REC.dx = REC.dy = 0; hook(True); d = f"{f}/"; heap_ = None
    if f == 2:
        old, hp = S1.hall, S1.heap; REC.dx = 66; S1.hall = lambda *a, **k: old(None, True, 1.0, False, False); S1.heap = lambda *a, **k: None; s = hall(2); bare = s.wall; got = list(REC)
        REC.clear(); S1.heap = hp; S1._h.clear(); _h.pop(2); full = hall(2).wall; heap_ = differ(bare, full); s.wall = bare; _h[2] = s; REC[:] = got; S1.hall = old
    elif f == 4: REC.dx, REC.dy = -14, 8; s = hall(4)
    else: s = hall(f)
    hook(False); r = dict(f=f, w=s.w, lob=s.lob, name=LAY[f]["name"], rooms=[], people=[], lamps=lamps_(s.L), spots=[[n, spot(f, n), k] for n, _, k in LAY[f]["spots"]])
    save(bake(s.wall, s.rays), d + "wall.png"); save(s.front, d + "front.png"); r["pf"] = PF
    if s.sky: save(s.sky[0], d + "sky.png"); save(s.sky[1], d + "far.png"); r["sky"] = True
    for k in ("behind", "gl"):
        if getattr(s, k, None): save(getattr(s, k), d + k + ".png"); r[k] = True
    if heap_ is not None: heap_[FL:] = 0; save(heap_, d + "heap.png"); r["heap"] = True
    for i, (im, hx, y, half) in enumerate(s.rooms): save(im, d + f"room{i}.png"); r["rooms"].append([im.width, im.height, hx, y, half])
    c, q = lobby_(f); save(differ(c.image(), q.image()), d + "glow.png"); L = W._c["HL", f]; save(gates(L + [Light(170, 120, 1.7, 70, 34, "a")]), d + "gate.png")
    for i, p in enumerate(REC): r["people"].append(frames(p, d + f"p{i}_{p['who']}.png")); print(f, p["who"], p["x"], p["y"], r["people"][-1]["n"], "帧", flush=True)
    if f in WHO_WAIT:                                                      # 电梯口等着的那位
        who, x, _ = WHO_WAIT[f]; r["wait"] = frames(dict(kind="整", who=who, x=s.lob + x, y=FL, L=s.L, flip=x > 240, o=dict(look=1) if who == "moth" else {}), d + "wait.png"); r["wait"]["cab"] = WHO_WAIT[f][2]
    part(f"层{f}", r); print(f, "层好了", s.w, flush=True)
def crop_(im):
    b = im.getbbox(); return im.crop(b), b
def world_(f):
    """3 到 6 层（worlds.py）：窗外直接用 art/city/ 那四张，这里只写挪几行、从哪儿看起；门里那间带一张门洞的形状；会动的单独出帧"""
    from . import worlds as WL
    REC.clear(); REC.dx = REC.dy = 0; hook(True); d = f"{f}/"; s = WL.floor(f); hook(False)
    r = dict(f=f, w=s.w, lob=s.lob, name=LAY[f]["name"], rooms=[], people=[], lamps=lamps_(s.L), spots=WL.MOVED[f], pf=PF, city=dict(dy=s.dy, phase=s.phase))
    save(bake(s.wall, s.rays), d + "wall.png"); save(WL.front_im(s, False), d + "front.png")
    for k in ("behind", "gl"):
        if getattr(s, k, None): save(getattr(s, k), d + k + ".png"); r[k] = True
    for i, (im, hx, y, half, *hole) in enumerate(s.rooms):                 # 门洞的形状：白的地方才看得见门里
        if not hole: save(im, d + f"room{i}.png"); r["rooms"].append([im.width, im.height, hx, y, half]); continue
        a, b = max(0, hx - half - 30), min(s.w, hx + half + 30); m = np.zeros((im.height, b - a, 4), np.uint8); h = hole[0][y:y + im.height, a:b]; m[:h.shape[0]][h] = 255; save(im, d + f"room{i}.png"); save(m, d + f"hole{i}.png"); r["rooms"].append([im.width, im.height, hx, y, half, a])
    g = WL.ground(s)
    if s.mounds:
        im, b = crop_(WL.lip(s)); save(im, d + "lip.png"); r["lip"] = [b[0], b[1]]; r["ground"] = [int(v) for v in g]
    solid = np.isin(s.top.m, [M["snow"], M["dune"]]); seen = {q.id: [np.nonzero(h[4][:, h[1]] & ~solid[:, h[1]])[0] for h in s.rooms if h[1] == q.x and len(h) > 4][0] for q in s.gates}
    r["doors"] = [dict(id=q.id, x=q.x, half=int(q.half), foot=int(g[q.x]), edge=int(seen[q.id][-1]) + 1, deep=WL.G.INSIDE.get(q.id, 231)) for q in s.gates]; print(r["doors"])
    r["live"] = []; r["motes"] = WL.motes(s)
    for q in s.gates:
        if q.id not in WL.TURNS: continue
        F_ = [WL.live_im(s, q.id, i) for i in range(WL.TURNS[q.id])]
        for j, (w, _) in enumerate(F_[0]):
            A = [np.array(e[j][1]) for e in F_]; on = np.max([a[..., 3] for a in A], 0) > 0; ys, xs = np.nonzero(on.any(1))[0], np.nonzero(on.any(0))[0]; y0, y1, x0, x1 = int(ys[0]), int(ys[-1]) + 1, int(xs[0]), int(xs[-1]) + 1; cols = max(1, 2000 // (x1 - x0)); n = len(A); o = np.zeros(((y1 - y0) * -(-n // cols), (x1 - x0) * min(n, cols), 4), np.uint8)
            for i, a in enumerate(A): o[i // cols * (y1 - y0):(i // cols + 1) * (y1 - y0), i % cols * (x1 - x0):(i % cols + 1) * (x1 - x0)] = a[y0:y1, x0:x1]
            nm = f"live_{q.id}" + ("_front" if w == "前" else ""); save(o, d + nm + ".png"); r["live"].append(dict(id=q.id, tex=nm, x=x0, y=y0, w=x1 - x0, h=y1 - y0, cols=cols, n=n, front=w == "前")); print(f, nm, o.shape, flush=True)
    c, q = lobby_(f, s); save(differ(c.image(), q.image()), d + "glow.png"); save(gates(W._c["HL", f] + [Light(170, 120, 1.7, 70, 34, "a")]), d + "gate.png")
    for i, p in enumerate(REC): r["people"].append(frames(p, d + f"p{i}_{p['who']}.png")); print(f, p["who"], p["x"], p["y"], r["people"][-1]["n"], "帧", flush=True)
    if f in WHO_WAIT:
        who, x, _ = WHO_WAIT[f]; r["wait"] = frames(dict(kind="整", who=who, x=s.lob + x, y=FL, L=s.L, flip=x > 240, o=dict(look=1) if who == "moth" else {}), d + "wait.png"); r["wait"]["cab"] = WHO_WAIT[f][2]
    if hasattr(s, "sign"): r["sign"] = s.sign
    part(f"层{f}", r); print(f, "层好了", s.w, flush=True)
# ---- 电梯 ----
def lift():
    hook(True); [__import__("oscar_terminal.worlds", fromlist=["floor"]).floor(f) for f in (3, 4, 5, 6)]; hook(False); REC.clear()      # 栅门外看见的厅里没有人
    d = "cab/"; r = {}; b = base(); save(b.image().crop((0, 0, 480, 270)), d + "base.png")
    o = np.zeros((3 * 60, 5 * 60, 4), np.uint8)                            # 顶灯：左右 5 格、上下 3 格
    for i in range(5):
        for j in range(3): q = light(lamp_(i - 2, j - 1), [], .3, 1, .3).arr(); o[j * 60:j * 60 + 60, i * 60:i * 60 + 60] = q[20:80, C.LX - 30:C.LX + 30]
    save(o, d + "lamp.png"); r["lamp"] = [C.LX - 30, 20, 60, 60]
    n = 51; o = np.zeros((24, n * 40, 4), np.uint8)
    for i in range(n): q = K(40, 24); T.A.needle(q, 20, 21, 16, 1 + i / 10); o[:, i * 40:i * 40 + 40] = q.arr()
    save(o, d + "needle.png"); r["needle"] = dict(w=40, h=24, n=n, cab=[220, GT - 24], hall=[220, GT - 40])
    x, y = 340, 92; o = np.zeros((6 * 9, 4 * 20, 4), np.uint8)               # 按钮：平时、正经过、要去、去不了
    for i in range(6):
        for k, a in enumerate((dict(now=0, to=None, top=True), dict(now=6 - i, to=None, top=True), dict(now=0, to=6 - i, top=True), dict(now=0, to=None, top=False))): q = K(); panel_(q, **a); o[i * 9:i * 9 + 9, k * 20:k * 20 + 20] = q.arr()[y + 4 + i * 9:y + 13 + i * 9, x + 3:x + 23]
    save(o, d + "buttons.png"); r["buttons"] = [x + 3, y + 4, 20, 9]
    save(gates([LAMP, Light(240, 150, .8, 60, 10, "a", None, 1, 60)]), d + "gate.png")
    for k, im in zip("lr", slit()): save(im, d + f"slit_{k}.png")
    save(big(), d + "big.png"); save(big().transpose(Image.FLIP_LEFT_RIGHT), d + "big_flip.png")
    save(W.strip(), d + "strip.png"); a, p = W.pipe(); save(a, d + "pipe_back.png"); save(p, d + "pipe.png"); save(a.transpose(Image.FLIP_LEFT_RIGHT), d + "pipe_back_flip.png"); save(p.transpose(Image.FLIP_LEFT_RIGHT), d + "pipe_flip.png")
    for k, im in zip(("trio", "箱", "angler"), T.FALL()): save(im, d + f"fall_{'bag' if k == '箱' else k}.png")
    for f in range(1, 7): save(W.beyond(f), d + f"out{f}.png")
    for f in W.UP: save(W.upper(f), d + f"up{f}.png")
    save(inside(), d + "inside.png"); t = T.S(2, "厅", 100, [], []); t.h = HE.stand(-400, FL + 2, False); t.hall(); a = np.array(T._g["sh"]).astype(float); a[..., :3] = np.clip(a[..., :3] * 1.2, 0, 255); save(a.astype(np.uint8), d + "shaft.png")
    for f in range(1, 7):                                                  # 外头漏进来的光照在轿厢里的那一片：全亮的一张，游戏里按露出多少调浓淡
        t = T.S(f, "车", 386, [], []); t.h = HE.stand(-400, FL + 2, False); t.out = lambda: Image.new("RGBA", (480, 270), (4, 7, 6, 255)); a = t.cab(); t.rays = lambda: []; e = t.cab(); q = differ(e, a); q[:, :20] = 0; q[:, 460:] = 0; q[GT:230, G0:G1] = 0; save(q, d + f"light{f}.png")
    q = Image.new("L", (56, 8)); m = K(56, 8); b = np.zeros((8, 56, 4), np.uint8); b[m.disc(28, 4, 27, 3.4)] = (6, 5, 3, 74); b[m.disc(28, 4, 21, 2.4)] = (6, 5, 3, 120); save(b, d + "foot.png")
    r.update(up={str(k): v for k, v in W.UP.items()}, open=W.OPEN, glow={str(k): [v[0], v[1]] for k, v in W.GLOW.items()}); part("梯", r); print("电梯好了")
def riders():
    """坐电梯的人。站着的动作在灯左、灯右各出一套，走路朝左朝右各一套；外头那层里用同一套，压暗"""
    r = {}
    for who in dict.fromkeys(RIDERS + tuple(v[0] for v in WHO_WAIT.values())):
        hang = who == "bat"; tall = 216 if who == "puff" else 0; fy0 = 216 if tall else 108; Hh = fy0 + 8 if not hang else 130; s = Sheet((60, 0 if hang else fy0)); e = {}
        def shot(x, flip, ph=None, **o):
            if who == "puff": o["up"] = 104
            c, fy = folk2.person(who, flip, ph if who in folk2.CYCLE else None, hang, tall, **o); Y_ = 46 if hang else FL + 2 - fy; c.cx += x - 60; c.cy += Y_; light(c, [LAMP], .42, 1.35, .5, .4); a = c.arr(); q = np.zeros((Hh, 120, 4), np.uint8); t = 0 if hang else fy0 - fy; h = min(a.shape[0], Hh - t); q[t:t + h] = a[:h]; return q, (fy if hang else fy0)
        for k, x, flip in (("L", 100, False), ("R", 432, True)):
            seq = []
            for b in range(LOOP):
                a, fy = shot(x, flip, **beats.pose(who, b / 10, 0)); a = breath_(a, fy) if beats.breath(who, b / 10) else a; seq.append(s.add(a))
            e["idle" + k] = pack(seq)
            if who in REACT: n, m = REACT[who]; e["act" + k] = pack([s.add(shot(x, flip, **beats.pose(who, b / 10, 0, **{n: b / 10}))[0]) for b in range(m)])
        if who not in STAY:
            for k, flip in (("0", False), ("1", True)): e["walk" + k] = [s.add(shot(180, flip, (i + .5) / folk2.N, **({} if who in folk2.GAIT or who == "cactus" else beats.pose(who, 0, 0)))[0]) for i in range(folk2.N)]
        r[who] = dict(**s.write(f"riders/{who}.png"), **e, step=folk2.STEP.get(who, 4), speed=T.SPEED.get(who, 50), stay=who in STAY, hang=hang, k=80 + 12 * (len(who) % 4), hgt=int(min(66, 100)), rope=who == "puff", hop=who == "cactus"); print(who, len(s.f), "帧", r[who]["w"], r[who]["h"], flush=True)
    part("客", r)
def drops():
    """接收机里掉下来的：倒栽葱的旅客和箱子，打的是机器那束光"""
    L = S1.lamps(); r = []
    for i, who in enumerate(("cairn", "hermit", "kettle", "yak")): c = K(120, 120); p, f = folk.person(who); p.upend(); p.cx += S1.MX - 60; p.cy += 60; light(p, L, .42, 1.3, .55, .45); im = p.image(); im = im.crop(im.getbbox()); save(im, f"2/drop{i}.png"); r.append([im.width, im.height])
    from .things import bag
    for j, (w, h, a, m, sd, kd) in enumerate(((26, 17, .7, "red", 1, "箱"), (24, 15, -.5, "teal", 6, "箱"), (20, 13, 1.1, "ochre", 2, "布"))): c = K(); bag(c, S1.MX, 150, w, h, a, m, 4.6, sd, kd); light(c, L, .4, 1.35, .5); im = c.image(); im = im.crop(im.getbbox()); save(im, f"2/drop{4 + j}.png"); r.append([im.width, im.height])
    im, (x, y) = HE.falling(); im = HE.lit(im, L, S1.MX - x, 149 - y, .8); save(im, "2/hero_fall.png"); part("掉", dict(list=r, hero=[x, y], mouth=[S1.MX + 66, S1.MY + 2, 82]))
def hero():
    """主角的背影：大衣照 turn.py 推的那张；律师袍把兜帽开口补成后脑勺。排法和 hero.png 一行一样，15 格"""
    b = turn.back(); a = np.zeros((76, 1200, 4), np.uint8); a[4:] = b; save(a, "hero_back.png")
    for k in "BC":
        src = np.array(Image.open(HE.ROOT / f"planets/art/oscar/robe/robe_{k}.png").convert("RGBA"))[19 * 76:20 * 76].copy()
        for i in range(15): q = src[:, i * 80:i * 80 + 80]; q[:] = robe_back(q, k, a[:, i * 80:i * 80 + 80])
        save(src, f"robe_back_{k}.png")
def robe_back(q, k, bk=None):
    """律师袍背面。C：兜帽开口按兜帽自己的明暗补满，左亮右暗，后脑勺中间一道缝；B：礼帽底下的脸换成后脑勺"""
    if k == "B":                                                           # 头和帽子用大衣那张背影的；领口露出来的脸和衬衫换成背上垂着的兜帽
        o = q.copy(); h = bk; w = h[..., :3].astype(int); y = np.arange(76)[:, None]; head = (h[..., 3] > 0) & ((y < 24) | ((y < 31) & (w[..., 0] > w[..., 1] + 14))); o[:24] = 0; o[:28, 50:] = 0; o[:28, :33] = 0; head |= (h[..., 3] > 0) & (y < 31) & (np.arange(80)[None] < 33); v = q[..., :3].astype(int); op = (q[..., 3] > 0) & (y >= 24) & (y < 42) & ((v[..., 0] > v[..., 1] + 10) | (v.min(2) > 150)); xs = np.arange(80)[None]; cloth = np.array([[44, 50, 57], [32, 36, 42], [23, 25, 31]])[np.clip((xs - 34) // 5, 0, 2) + 0 * y]; o[op, :3] = cloth[op]; o[(y < 31) & op] = 0; o[head] = h[head]
        gap = (o[..., 3] == 0) & (y >= 28) & (y < 34) & (xs >= 33) & (xs < 47); o[gap] = np.concatenate([cloth, np.full((76, 80, 1), 255)], 2)[gap]; return o
    o = q.copy(); on = q[..., 3] > 0; pal = np.array([[23, 25, 31], [32, 36, 42], [44, 50, 57], [57, 66, 74], [72, 83, 90], [92, 105, 110]])
    for y in range(12, 43):
        xs = np.nonzero(on[y])[0]
        if not len(xs): continue
        a, b = xs[0], xs[-1]; m = (a + b) / 2 - 1
        for x in range(a + 2, b - 1):
            u = (x - a) / max(1, b - a)
            if y > 36 and abs(x - m) > (43 - y) * 1.9 + 3: continue          # 往脖子那儿收，两边留着原来的肩
            t = 4.1 - u * 3.7 - max(0, y - 33) * .08 + (.45 if .1 < u < .26 else 0) - (.9 if y > 17 and abs(x - m - (0, 0, 1, 1, 0, -1)[(y // 5) % 6]) < .8 else 0) - (.7 if .62 < u < .7 and y > 22 else 0); o[y, x, :3] = pal[int(np.clip(round(t), 0, 5))]
    return o
def data():
    r = dict(floors={str(f): json.loads((PART / f"层{f}.json").read_text()) for f in range(1, 7)}, lift=json.loads((PART / "梯.json").read_text()), riders=json.loads((PART / "客.json").read_text()), drops=json.loads((PART / "掉.json").read_text()))
    for f, d in LAY.items(): r["floors"][str(f)].update(y=d["y"], side=d["side"])
    r["ride"] = dict(cruise=Y.CRUISE, ease=Y.EASE, longest=7.0, deep=T.DEEP, top=Y.TOP, pipe=list(Y.PIPE), always=[1, 2, 3, 4, 5, 6], pool=list(RIDERS), spots=[64, 124, 432], under=386, fall=330, sweep=56 / T.DT, wide=C.BIGW); r["rate"] = dict(city=[[n, k] for n, k in __import__("oscar_terminal.far", fromlist=["CITY"]).CITY], room=RATE["里"], front=RATE["前"]); r["sign"] = r["floors"]["4"].pop("sign")
    chk = {f"{a}-{b}": [round(float(v), 3) for v in T.profile(a, b, 1 / 60)[::30]] for a in range(1, 7) for b in range(1, 7) if a != b}; r["check"] = chk      # 离线算的位置，每半秒一个；游戏里的检查拿它对
    (DATA / "oscar_terminal.json").write_text(json.dumps(r, ensure_ascii=False, separators=(",", ":"))); print("数写好了", (DATA / "oscar_terminal.json").stat().st_size)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "层": [floor(int(f)) for f in a[1:]]
    if a[0] == "梯": lift()
    if a[0] == "客": riders(); drops()
    if a[0] == "主角": hero()
    if a[0] == "数": data()
