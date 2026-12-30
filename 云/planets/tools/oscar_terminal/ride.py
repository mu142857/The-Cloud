"""坐一趟电梯：运动、惯性、旅客、过场，一帧帧拼。 python -B -m oscar_terminal.ride 图 | 上 | 下 | 查（在 planets/tools 下）
全程一个镜头、一套坐标，没有切换：主角从厅里走进轿厢，镜头跟着挪到轿厢正中，再跟着轿厢上下。"""
import sys, math, numpy as np
from PIL import Image
from .tower import *
DT = .04
ss = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, t)))
def profile(a, b, dt=DT, ta=1.15):
    """一趟怎么走：慢慢起、匀速、慢慢停。返回每帧的位置"""
    T = Y.seconds(a, b); n = round(T / dt); ta = min(ta, T * .42); v = np.array([ss((i + .5) * dt / ta) * ss((T - (i + .5) * dt) / ta) for i in range(n)]); y0, y1 = F[a]["y"], F[b]["y"]; return y0 + (y1 - y0) * np.cumsum(v) / v.sum()
class Spring:
    """跟着惯性动的东西：k 硬不硬，c 收得快不快"""
    def __init__(s, k=90, c=9, g=1.0): s.x = s.v = 0.; s.k, s.c, s.g = k, c, g
    def step(s, acc, dt=DT):
        for _ in range(4): s.v += (acc * s.g - s.k * s.x - s.c * s.v) * dt / 4; s.x += s.v * dt / 4
        return s.x
def squash(a, foot, hgt, d):
    """身子往下一沉（d>0）或往上一提（d<0）：脚不动，腿和腰里抽掉或添上几行，整行整行地动"""
    if not d: return a
    o = a.copy(); n = abs(d); rows = [foot - int(hgt * (.16 + .5 * (i + .5) / n)) for i in range(n)]; idx = list(range(foot)); 
    for r in rows: (idx.remove(r) if d > 0 else idx.insert(idx.index(r), r))
    idx = [0] * (foot - len(idx)) + idx if d > 0 else idx[len(idx) - foot:]; o[:foot] = a[idx]
    if d > 0: o[:d] = 0
    return o
SPEED = dict(cairn=68, snail=26, kettle=62, moth=40, cactus=36, hermit=40); WEIGH = dict(cairn=3.4, kettle=1.6, yak=2.2, snail=1.8, hermit_sit=1.2, bat=.3, puff=0, moth=.4)
class P:
    """一位旅客。at：'车' 或者在第几层；x：离井正中多远"""
    def __init__(s, who, x, at="车", flip=False, hang=False, **o): s.who, s.x, s.at, s.flip, s.hang, s.o = who, float(x), at, flip, hang, o; s.goal = None; s.d = 0.; s.v = 0.; s.sp = Spring(80 + 12 * (len(who) % 4), 8, .66)
    def step(s, acc):
        s.sp.step(acc)
        if s.goal is not None:
            g = s.goal - s.x; top = SPEED.get(s.who, 40); w = math.copysign(min(top, math.sqrt(2 * 130 * abs(g))), g); s.v += max(-160 * DT, min(160 * DT, w - s.v)); s.x += s.v * DT; s.d += abs(s.v) * DT
            if abs(g) < .8 and abs(s.v) < 12: s.x = float(s.goal); s.goal = None; s.v = 0.
    def image(s, x, y, L):
        hang = s.hang and s.who == "bat"; o = dict(s.o); 
        if s.who == "puff" and s.hang: o["up"] = 60 + max(-3, min(0, round(s.sp.x * -1)))
        ph = None if s.goal is None else (s.d / (4 * folk2.STEP.get(s.who, 4))) % 1; c, fy = folk2.person(s.who, s.flip, ph if s.who in folk2.CYCLE else None, hang, 164 if s.who == "puff" else 0, **o); hop = round(abs(math.sin(s.d / 13 * math.pi)) * 5) if s.who == "cactus" and s.goal is not None else 0
        X, Y_ = x - 60, (y - A.CEIL + 0 if hang else y - fy - hop); lit(c, X, Y_, L, .42, 1.3, .5, .5); a = c.arr(); H_ = np.nonzero(a[..., 3].any(1))[0]; hgt = fy - H_[0] if len(H_) else 60
        return (a if hang or (s.who == "puff" and s.hang) else squash(a, fy, hgt, int(max(-3, min(3, round(s.sp.x)))))), X, Y_
class Sim:
    def __init__(s, cab=2, hero=0., at="车", left=False, t=0.):
        s.t = t; s.y = float(F[cab]["y"]); s.pv = s.v = 0.; s.acc = 0.; s.gate = {f: 0. for f in F}; s.people = []; s.h = HE.stand(hero, 0, left); s.at = at; s.pick = None; s.bob = Spring(150, 11); s.lamp = Spring(120, 7, .66); s.body = Spring(90, 8.5, .66); s.cx = 0. if at == "车" else -120.; s.cv = 0.; s.fl = cab if at == "车" else at; s.cy = float(F[s.fl]["y"]); s.bg = []; s.want = None; s.camgoal = None; s.log = []; s.hero_on = True
    # —— 做动作，每一步 yield 一帧
    def wait(s, sec):
        for _ in range(round(sec / DT)): yield
    def door(s, f, up, sec=.6):
        n = round(sec / DT); a = s.gate[f]
        for i in range(n): s.gate[f] = a + ((1. if up else 0.) - a) * ss((i + 1) / n); yield
        if not up: s.bob.v += 5
    def ride(s, a, b):
        for y in profile(a, b): s.y = float(y); yield
        s.bob.v += 26 if b < a else -26                                    # 停下来轻轻弹一下
    def walk(s, x):
        s.h.dir = 1 if x > s.h.x else -1
        while (x - s.h.x) * s.h.dir > 5: yield
        s.h.dir = 0; yield from s.wait(.25)
    def go(s, g): s.bg.append(g)
    def tick(s):
        for g in list(s.bg):
            try: next(g)
            except StopIteration: s.bg.remove(g)
        v = (s.y - s.pv) / DT if s.pv else 0.; acc = 0. if not s.pv else (v - s.v) / DT; s.pv = s.y; s.acc += (acc - s.acc) * .5; s.v = v; feel = -s.acc                              # 往上加速（y 变小）人往下沉，feel 为正
        s.bob.step(0); s.lamp.step(feel); s.body.step(feel if s.at == "车" else 0)
        for p in s.people: p.step(feel if p.at == "车" else 0)
        for _ in range(2): s.h.step(DT / 2)
        if s.at == "车": s.cy = s.y
        g = s.camgoal(s.h.x) if callable(s.camgoal) else 0. if s.camgoal is None else s.camgoal
        for _ in range(4): s.cv += ((g - s.cx) * 14 - 7.5 * s.cv) * DT / 4; s.cx += s.cv * DT / 4
        s.t += DT
    def now(s):
        k = sorted(F, reverse=True); ys = [F[f]["y"] for f in k]; return float(np.interp(s.y, ys, k))
def frame(s, people=True):
    """把现在这一刻拼成 480×270"""
    cx, cy = round(s.cx), round(s.cy); bob = round(s.bob.x + sum(0 for _ in s.people)); cab = S_ + round(s.y) - cy + bob; near = [f for f in F if abs(F[f]["y"] - cy) < 330 or abs(F[f]["y"] - s.y) < 330]; ox = 240 - cx; seen = -430 < cab < 700
    lv = int(max(-2, min(2, round(s.lamp.x)))); lamp = dict(p=2.0, r=62, z=26); Lc = Inside(ox + 12, cab - 124 + lv, 2.0, 66, 26, "a"); Lc.ox = ox; cabL = [Lc] if seen else []; outL = {}; g_ = min(1, max(0, (1590 - s.y) / 90))
    if seen and g_ > 0: q = Inside(ox + PIPE_X, cab - 72, .75 * g_, 44, 18, "q"); q.ox = ox; cabL.append(q)              # 管子透过栏杆照进来的一点青
    for f in near:
        d = F[f]; sd = d["side"]; gy = S_ + d["y"] - cy; tint, p = d["glow"]; l = Inside(ox + sd * 186, gy - 122, 1.5 * p ** .6, 46, 22, tint); l.side = sd; l.ox = ox; outL[f] = [l]
        z = A.Slit(ox + sd * 196, gy - 76, 1.7 * p ** .7, 88, 24, tint); z.gx, z.gy, z.f = ox + sd * G, gy, s.gate[f]; seen and cabL.append(z)
        if seen: q = A.Slit(ox + 12, cab - 110, 2.2, 88, 24, "a"); q.gx, q.gy, q.f = ox + sd * G, gy, s.gate[f]; outL[f].append(q)
    im = shaft(cx, cy, cab if seen else None, 2 * 1320 - s.y, s.t, tuple(sorted({p.who for p in s.people} & {"angler", "cactus", "moth", "snail"}))) if cx > -455 else Image.new("RGBA", (480, 270), HOLE[0]); d = np.array(im); X = np.arange(480) - ox; d[:, np.abs(X) > Y.SHAFT] = HOLE[0]; im = Image.fromarray(d)
    if seen:
        k = (round(s.now()), s.pick)
        if k not in _car: c = A.car_back(); A.panel(c, k[0], k[1]); _car[k] = c
        c = dup(_car[k]); A.needle(c, A.CX0 + A.DIAL[0], A.CY0 + A.DIAL[1], 18, s.now()); lit(c, ox - A.CX0, cab - A.CY0, cabL, .5, 1.2, .5); HE.paste(im, c.image(), ox - A.CX0, cab - A.CY0)
    for side in (-1, 1): HE.paste(im, strip(side), ox + (Y.SHAFT if side > 0 else -240), S_ + Y.TOP - cy)
    for f in near:
        if f in (2, 4) and abs(F[f]["y"] - cy) < 300: im.alpha_composite(beyond(cx, cy, f, people))
        c = dup(alcove(f)); A.needle(c, *dial_at(f), 13, s.now()); x, y = ox + alcove_x(f), S_ + F[f]["y"] - cy - AF
        if -AW < x < 480 and -AH < y < 270: lit(c, x, y, outL[f], .5, 1.2, .55); HE.paste(im, c.image(), x, y)
    act = [(p, None) for p in s.people] if people else []
    for p, _ in act:
        if p.at == "车": y = cab; L = cabL + [q for f in near for q in outL[f] if s.gate[f] > 0]
        else: y = S_ + F[p.at]["y"] - cy; L = outL.get(p.at, []) + (cabL if s.gate[p.at] > 0 else [])
        if not -40 < y < 420: continue
        a, X_, Y_ = p.image(ox + round(p.x), y, L)
        if p.at != "车" and s.gate[p.at] < 1 and abs(cx) < 60: a[..., :3] = (a[..., :3] * (.3 + .7 * s.gate[p.at])).astype(np.uint8)               # 门没开：站在外头等的人背着光，只是个影子
        HE.paste(im, Image.fromarray(a), X_, Y_)
    if people and s.hero_on:
        g, (hx, hy) = HE.pose(s.h); y = cab if s.at == "车" else S_ + F[s.at]["y"] - cy; L = (cabL if s.at == "车" or s.gate.get(s.at, 0) > 0 else []) + [q for f in near for q in outL[f]] + (HALL[s.fl](ox) if s.fl in HALL else []); hx += ox; hy += y; g = np.array(HE.lit(g, L, hx, hy, .74)); g = squash(g, 100, 62, int(max(-3, min(3, round(s.body.x))))); HE.paste(im, Image.fromarray(g), hx, hy)
    if seen:
        c = dup(A.car_front.c); A.car_lamp(c, lv); lit(c, ox - A.CX0, cab - A.CY0, [Light(ox + 12, cab - 128, 1.1, 60, 26, "a")] + [q for q in cabL if isinstance(q, A.Slit)], .2, 1.2, .4); e = cab - A.CY0; q = np.array(im)
        for x_ in (-13, -5, 3, 11): w = q[:max(0, e), max(0, ox + x_):max(0, ox + x_ + 2), :3]; w[:, :1] = (108, 118, 110); w[:, 1:] = (46, 54, 52)
        im = Image.fromarray(q); HE.paste(im, c.image(), ox - A.CX0, e)
    for f in near:
        y = S_ + F[f]["y"] - cy
        if not -60 < y < 420: continue
        c = K(36, 130); sd = F[f]["side"]; A.gate(c, 18, 120, sd, s.gate[f]); lit(c, ox + sd * (G + 3) - 18, y - 120, [Light(ox + sd * 196, y - 80, 1.2, 60, 24, F[f]["glow"][0])] + ([Light(ox + 12, cab - 110, 1.6, 80, 24, "a")] if seen else []), .25, 1.2, .5); HE.paste(im, c.image(), ox + sd * (G + 3) - 18, y - 120)
    for f in near: q = R["前"]; HE.paste(im, post(f), 240 + F[f]["side"] * 158 - round(cx * q) - 15, S_ + round((F[f]["y"] - cy) * q) - POST_FOOT)
    return im
_car = {}; A.car_front.c = A.car_front()
def _h2(ox): return [Light(ox - 226 - S1.W1 + q.x, q.y - 8, q.p, q.r, q.z, q.tint, q.cone, q.spill, q.wide) for q in S1.lamps() + [S1.WARM, S1.WARM2]]
def _h4(ox): return [Light(ox - 226 - S2.WIDE + q.x, q.y, q.p, q.r, q.z, q.tint, q.cone, q.spill, q.wide) for q in S2.L]
HALL = {2: _h2, 4: _h4}

# ———— 两趟
HALLCAM = lambda x: float(np.interp(x, [-318, -200, -185, -74], [-318, -118, -118, 0]))      # 镜头跟着主角：在门口停一停，跨进去时正好挪到轿厢正中
def up():
    """从接收大厅叫电梯，上到候车厅，走出来"""
    s = Sim(2, -318, 2); s.y = float(F[3]["y"]); s.cx = -318.; s.people = [P("moth", -34, look=1)]; s.t = 2.0
    def play():
        s.camgoal = HALLCAM; yield from s.wait(.3); yield from s.walk(-192); yield from s.wait(.25); s.go(s.ride(3, 2)); yield from s.wait(Y.seconds(3, 2) + .35)
        yield from s.door(2, True); s.people[0].flip = True; w = s.walk(36); n = 0
        for _ in w:
            n += 1
            if n == 22: s.people[0].goal = -84.
            if s.h.x > -G + 4: s.at = "车"
            yield
        s.people[0].flip = False; s.pick = 3; yield from s.wait(.3); s.pick = 4; yield from s.wait(.4); s.go(s.door(2, False)); yield from s.wait(.95); s.pick = None
        yield from s.ride(2, 4); s.fl = 4; yield from s.wait(.4); yield from s.door(4, True); s.camgoal = lambda x: max(-300., min(0., x + 20)); w = s.walk(-292)
        for _ in w:
            if s.h.x < -G - 4: s.at = 4; s.cy = float(F[4]["y"])
            yield
        yield from s.wait(.7)
    return s, play()
def down():
    """从过夜廊往下，石头人在柜台下、铜壶上来，蝙蝠坐过了站，到接收大厅"""
    s = Sim(5, 6); s.people = [P("bat", -88, hang=True), P("cairn", 66)]; s.t = 5.1; bat, st = s.people; kt = P("kettle", 184, 3, True)
    def play():
        s.gate[5] = 1.; s.pick = 2; yield from s.wait(.5); s.pick = None; yield from s.door(5, False); yield from s.wait(.3); s.people.insert(0, kt); yield from s.ride(5, 3); yield from s.wait(.35)
        yield from s.door(3, True); kt.goal = 204.; yield from s.wait(.25); st.goal = 300.; gone = False
        for _ in range(400):
            if st.at == "车" and st.x > G: st.at = 3; s.bob.v -= 34                # 石头人一下去，轿厢往上一松
            if st.x > 206 and not gone: gone = True; kt.goal = 68.
            if kt.at == 3 and kt.x < G and gone: kt.at = "车"; s.bob.v += 14
            if gone and kt.x < 112: break
            yield
        yield from s.door(3, False); s.people.remove(st); kt.flip = False; bat.o = dict(wake=1); yield from s.wait(.5); yield from s.ride(3, 2); s.fl = 2; kt.o = dict(puff=1); yield from s.wait(.2); kt.o = dict(puff=2); yield from s.wait(.2); kt.o = dict(puff=3); s.go(s.door(2, True)); yield from s.wait(.3); kt.o = {}; yield from s.wait(.35); s.camgoal = lambda x: max(-150., min(0., x + 52))
        for _ in s.walk(-250):
            if s.h.x < -G - 4: s.at = 2; s.cy = float(F[2]["y"])
            yield
        yield from s.wait(.6)
    return s, play()
D = ROOT / "docs/奥斯卡折跃站/电梯"
def film(make):
    s, g = make(); fr = []; log = []
    for _ in g: s.tick(); fr.append(frame(s).convert("RGB")); log.append(dict(t=s.t, y=s.y, cx=s.cx, cy=s.cy, hero=s.h.x, at=s.at, v=s.v, gate=dict(s.gate), ppl=[(p.who, p.x, p.at) for p in s.people], bob=s.bob.x, body=s.body.x))
    return fr, log
def gif(fr, name):
    k = [fr[int(i * (len(fr) - 1) / 11)] for i in range(12)]; pal = Image.new("RGB", (480 * 4, 810)); [pal.paste(im, (i % 4 * 480, i // 4 * 270)) for i, im in enumerate(k)]; pal = pal.quantize(255, dither=0); q = [im.quantize(palette=pal, dither=0).resize((960, 540), 0) for im in fr]; q[0].save(D / f"{name}_2倍.gif", save_all=True, append_images=q[1:], duration=int(DT * 1000), loop=0, optimize=False)
def stills():
    from .make import save
    def out(im, n): im = im.convert("RGB"); im.save(D / f"{n}.png"); im.resize((1920, 1080), 0).save(D / f"{n}_4倍.png")
    s = Sim(3, 44); s.y = s.cy = 1262.; s.t = 1.76; s.body.x = 2; out(frame(s), "一_空着往上走")
    s = Sim(3, 24, left=True); s.y = s.cy = 1322.; s.t = 3.02; s.people = [P("cairn", -84), P("puff", -24, hang=True), P("hermit_sit", 80, flip=True)]; [setattr(p.sp, "x", -1) for p in s.people]; s.body.x = -1; out(frame(s), "二_挤了三位往下走")
    s = Sim(4, -196, 4); s.cx = -122.; s.y = 1080. - 9; s.gate[4] = 0.; s.t = .7; s.people = [P("moth", 10, look=1)]; out(frame(s), "三_电梯门口_正到站")
def check(name, make):
    """逐帧查：漏底、层与层的先后、方向、跳帧、主角和旅客的位置连不连"""
    HOLE[0] = (255, 0, 255, 255); s, g = make(); prev = None; bad = []; rows = []; hole = 0; per = dict(井壁=22 / R["井壁"], 管=88 / R["管"])
    for i, _ in enumerate(g):
        s.tick(); im = np.array(frame(s).convert("RGB")).astype(int); h = ((im[..., 0] > 200) & (im[..., 1] < 90) & (im[..., 2] > 200)).sum(); hole += h
        if h: bad.append(f"第{i}帧 漏底 {h} 格")
        cx, cy = round(s.cx), round(s.cy); st = dict(cx=cx, cy=cy, im=im, hero=240 + s.h.x - cx, heroy=S_ + (s.y if s.at == "车" else F[s.at]["y"]) - s.cy, off={k: (-round(cx * v), -round((cy - Y.TOP) * v)) for k, v in R.items()}, ppl={id(p): (p.who, p.x) for p in s.people}, w=-round((cy - (2640 - s.y)) * R["管"]), fall=FALL_V * s.t - (cy - Y.TOP) * R["管"])
        if prev:
            dc = (cx - prev["cx"], cy - prev["cy"]); m = [[st["off"][k][a] - prev["off"][k][a] for k in R] for a in (0, 1)]
            for a in (0, 1):
                if any(q * dc[a] > 0 for q in m[a]): bad.append(f"第{i}帧 有一层反着走 {m[a]}")
                z = [abs(q) for q in m[a]]
                if any(z[j] > z[j + 1] + 1 for j in range(3)): bad.append(f"第{i}帧 后层比前层快 {z}")
            if abs(m[1][0]) >= per["井壁"] * R["井壁"] / 2: bad.append(f"第{i}帧 井壁一帧走了 {m[1][0]} 格，超过半块砖，看着会倒转")
            if abs(st["hero"] - prev["hero"]) > 9 or abs(st["heroy"] - prev["heroy"]) > .5: bad.append(f"第{i}帧 主角在屏幕上跳了 {st['hero'] - prev['hero']:.1f}, {st['heroy'] - prev['heroy']:.1f}")
            [bad.append(f"第{i}帧 {v[0]} 跳了") for k, v in st["ppl"].items() if k in prev["ppl"] and abs(v[1] - prev["ppl"][k][1]) > 4]
            rows.append((i, dc[0], dc[1], m[1][0], st["w"] - prev["w"], st["fall"] - prev["fall"], np.abs(im - prev["im"]).mean()))
        prev = st
    HOLE[0] = (3, 6, 5, 255); r = np.array(rows); d = r[:, 6]; mv = np.abs(r[:, 2]) > 6; still = (r[:, 2] == 0) & (r[:, 1] == 0); med = np.array([np.median(d[max(0, i - 4):i + 5]) for i in range(len(d))]); sp = [int(r[i, 0]) for i in range(len(d)) if d[i] > med[i] * 1.8 + 1.2]
    print(f"{name}：{len(r) + 1} 帧，漏底 {hole} 格；匀速那段 镜头每帧 {r[mv, 2].mean():.1f}，井壁 {r[mv, 3].mean():.1f}，配重 {r[mv, 4].mean():.1f}，旁边掉的人 {r[mv, 5].mean():.1f}（停着时 {r[still, 5].mean():.1f}）；突然变很多的帧 {sp}"); print("\n".join(bad[:12]) or "没有漏底、反走、跳动"); return bad, sp
def seen(fr, log, name):
    """从画好的画面里量：隔 1 帧，井壁那块（井的右边空档）和各层那块（最右 14 格）上下错开几格最对得上，跟镜头比"""
    o = {}
    for k, x0, x1 in (("井壁", 404, 446), ("各层", 466, 480)):
        got = []; back = 0
        for a, b in zip(range(len(fr) - 1), range(1, len(fr))):
            d = round(log[b]["cy"]) - round(log[a]["cy"])
            if abs(d) < 8 or log[a]["cx"] < -1: continue
            P_, Q_ = (np.diff(np.array(fr[i]).astype(int)[:, x0:x1].sum(2), axis=0) for i in (a, b)); best = (9, 0)
            for u in range(-16, 17):
                p, q = P_[max(0, u):269 + min(0, u)], Q_[max(0, -u):269 - max(0, u)]; w = (np.abs(p) > 24) | (np.abs(q) > 24)      # 只看有纹理的格，暗处一片平的不算
                if w.sum() > 40: best = min(best, ((np.abs(p - q)[w] > 24).mean(), u))
            if best[0] < .4: got.append((d, best[1])); back += best[1] * d < 0
        o[k] = (len(got), round(sum(abs(u) for _, u in got) / max(1, sum(abs(d) for d, _ in got)), 3), back)
    print(name, "画面里量出来（几对，是镜头的几倍，反着的几对）", o)
if __name__ == "__main__":
    D.mkdir(exist_ok=True)
    for k in sys.argv[1:]:
        if k == "图": stills()
        if k == "查": check("上", up); check("下", down)
        if k in "上下": fr, log = film(up if k == "上" else down); seen(fr, log, k); gif(fr, "四_接收大厅上到候车厅" if k == "上" else "五_往下坐_中途换人"); print(k, len(fr), "帧", round(len(fr) * DT, 1), "秒")
