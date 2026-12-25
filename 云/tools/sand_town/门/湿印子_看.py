"""把 wet_gate.gd 的数搬到真画面里拼：岔渠抬闸板、土坑敲墙和放梯子。不开 Godot。她是站着的那张图，伸出去那条触手照 look_hero 的 hauling 画个大概。
python3 -B 湿印子_看.py 出图的文件夹 [--动]"""
import sys, os, json, math, subprocess
from pathlib import Path
OUT = Path(os.environ.get("PWD", "."), sys.argv[1]).resolve(); FILM = "--动" in sys.argv; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.argv = ["x"]
import 六刻 as S
from 洞口她 import 她
import numpy as np
from PIL import Image, ImageDraw, ImageFont
J = json.load(open(S.R / "data/wet_gate.json")); B = json.load(open(HERE.parents[2] / "art/sand_town/门/湿印子/wet_gate.json")); C = B["cells"]; T = Image.open(HERE.parents[2] / "art/sand_town/门/湿印子/wet_gate.png").convert("RGBA"); TOP = B["up"][-1]
A = HERE.parents[2] / "art/sand_town"; 渠机, 坑机 = [3560, -1200], [3320, 420]; BG = [S.shot(坑机), S.shot(渠机)]
崖 = Image.open(next((A / "踩上去会动/陶瓦镇/抠好的").rglob("sand_tukeng/cliff.png"))).convert("RGBA"); 块 = 崖.crop((430, 320, 494, 420)); BG[0].paste(块, (3530 - 3320, 540 - 420), 块)      # 梯子收起来了的那张
def put(im, cam, n, i=0, dx=0, dy=0, a=1., x0=0, y0=0):
    c = C[n][i % len(C[n])]; q = T.crop((c[0] + x0, c[1] + y0, c[0] + c[2], c[1] + c[3])); at = B["at"]["ditch" if n in ("dry", "run") else n]
    if a < 1: q.putalpha(q.getchannel("A").point(lambda v: int(v * a)))
    im.paste(q, (round(at[0] + dx + x0 - cam[0]), round(at[1] + dy + y0 - cam[1])), q)
_她 = {}
def her(im, cam, x, y, flip, 弯=0):
    if (弯, flip) not in _她: _她[弯, flip] = Image.fromarray(她(弯, flip))
    a = _她[弯, flip]; im.paste(a, (round(x) - 92 - cam[0], round(y) - 101 - cam[1]), a)
def arm(im, cam, x, y, goal, k, lean):
    if k <= 0: return
    e = k * k * (3 - 2 * k); f = np.array([x + 12, y - 16]); tip = (1 - e) * np.array([x + 15, y - 5]) + e * np.array(goal); sag = 7 - 6 * min(1, max(0, lean / 1.5)); d = ImageDraw.Draw(im)
    for i in range(60): u = i / 59; p = f + (tip - f) * u + [0, math.sin(u * math.pi) * sag]; w = 2 if u < .6 else 1; X, Y = p[0] - cam[0], min(p[1], y - 2) - cam[1]; d.rectangle((round(X), round(Y) - w + 1, round(X) + 1, round(Y) + 1), fill=(203, 98, 66) if w > 1 else (226, 128, 84)); im.putpixel((round(X), round(Y) + 1), (132, 58, 58))
class 渠:                                                                         # 一格一格照 wet_gate.gd 走
    def __init__(s): s.up = s.vel = s.hold = s.clock = s.k = 0.; s.t = -1.; s.x = 3851.; s.open = False; s.lean = 0; s.log = []
    def step(s, press, dt=1 / 60):
        s.clock += dt; want = 0; at = None
        if s.t >= 0:
            s.t += dt
            if s.t > J["flinch"] and s.t < J["free"]: s.x = max(s.x - 42 * dt, J["stand"][0] - J["step_back"])
            elif s.t <= J["flinch"]: want = 1; s.lean = .9
        elif press:
            s.hold += dt; s.x = min(J["stand"][0], s.x + 70 * dt)
            if abs(s.x - J["stand"][0]) <= 1:
                want = 1; on = s.hold - .45; pull = 0
                if on <= 0: s.slip(dt)
                else: pull = 1 + J["heave"][1] * math.sin(on / J["heave"][0] * math.tau - math.pi / 2); s.up = min(TOP, s.up + TOP / J["hold"] * pull * dt); s.vel = 0
                s.lean = 3 * min(1, .35 + pull * .4) if on > 0 else 0
                if s.up >= TOP: s.t = 0.; s.open = True
        else: s.hold = 0; s.slip(dt)
        s.k = min(1, s.k + dt / .5) if want else max(0, s.k - dt / .22)
    def slip(s, dt):
        if s.up <= 0 and s.vel == 0: return
        s.vel += J["fall"] * dt; s.up -= s.vel * dt
        if s.up <= 0: s.up = 0.; s.vel = s.vel * -.22 if s.vel > 30 else 0.
    def draw(s):
        im = BG[1].copy(); c = 渠机; put(im, c, "frame"); put(im, c, "board", 0, 0, -round(s.up)); put(im, c, "dry"); W = C["dry"][0][2]
        if s.t >= 0:
            cut = max(0, round(W - max(0, s.t - J["run_from"]) * J["run_speed"]))
            if cut < W: put(im, c, "run", int(s.clock / J["run_beat"]), x0=cut)
        if s.t < 0 and s.up < 4: put(im, c, "seep", int(s.clock / J["seep_beat"]))
        her(im, c, s.x, J["stand"][1], False); arm(im, c, s.x, J["stand"][1], (J["notch"][0], J["notch"][1] - round(s.up)), s.k, s.lean)
        k = J["burst"] + int(s.t / J["beat"]) if s.t >= 0 else -1 if s.up < 4 else 2 if s.up < 15 else 2 + int(s.clock / .16) % 2
        if k >= 0: put(im, c, "surge", min(k, len(C["surge"]) - 1))
        return im
def 垮(t):
    u = min(1, max(0, (t - J["ladder_wait"]) / J["ladder_sec"])); q = u ** 1.5 * J["ladder_steps"]; f = min(1, q % 1 / .55); return min(1, (int(q) + f * f * (3 - 2 * f)) / J["ladder_steps"])
def 坑(clock, open=False, bits=(), ladder=-1., x=None, y=None, flip=False, 弯=0):
    im = BG[0].copy(); c = 坑机; put(im, c, "stain", a=J["dried"] if open else 1.)
    if not open: put(im, c, "fall", int(clock / J["fall_beat"]))
    if ladder >= 0:
        u = 垮(ladder); h = C["ladder"][0][3]; off = round((1 - u) * h); z = ladder - J["ladder_wait"] - J["ladder_sec"]
        if z > 0: off = round(J["ladder_hop"] * abs(math.sin(z * 15)) * math.exp(-z * 8))
        cut = max(J["ladder_clip"] - B["at"]["ladder"][1] + off, 0)
        if cut < h: put(im, c, "ladder", dx=0 if u in (0, 1) else int(u * J["ladder_steps"]) % 2, dy=-off, y0=cut)
    if x: her(im, c, x, y, flip, 弯)
    if 0 < ladder < 1: k = min(1, ladder / .45) if ladder < .5 else max(0, 1 - (ladder - .5) / .3); arm(im, c, x - 4, y, (J['ladder_kick'][0] + 6, J['ladder_kick'][1]), k, 1.5)
    for q in bits: X, Y = round(q[0] - c[0]), round(q[1] - c[1]); [im.putpixel((X, Y + j), q[4]) for j in range(2 if q[3] > 60 else 1) if 0 <= Y + j < 270]
    return im
珠, 灰 = [(150, 176, 156), (92, 124, 108)], [(196, 140, 104), (150, 92, 68)]
def 敲(q, wet, r): return [[q[0] + r.uniform(-13, 13), q[1] + r.uniform(-16, 10), r.uniform(-5, 5), r.uniform(0, 12), (珠 if wet else 灰)[i % 2], r.uniform(.5, .95) + (i * .02 if wet else 0)] for i in range(22 if wet else 16)]
def 落(b, dt=1 / 60):
    for q in b: q[3] += 210 * dt; q[0] += q[2] * dt; q[1] += q[3] * dt; q[5] -= dt
    return [q for q in b if q[5] > 0]
def 片渠():
    g = 渠(); f = []                                                              # 先抬到一半松手，再抬到头
    for i in range(int(12.5 * 60)):
        t = i / 60; g.step(.8 <= t < 2.45 or t >= 3.4 and not g.open)
        if i % 3 == 0: f.append(g.draw())
        if g.open and g.t > 7.2: break
    return f
def 片坑():
    r = np.random.default_rng(3); f = []; b = []; x = 3580.; 听 = -9.
    for i in range(int(8.6 * 60)):                                                 # 敲三下湿墙，第三下以后贴上去听；再去旁边敲一下
        t = i / 60
        if i in (40, 90, 140): b += 敲(J["knock"][0]["wall"], True, r)
        on = t - 140 / 60 - J["ear_wait"]; 贴 = 0 <= on < J["ear_sec"] - .25
        if 0 <= on < J["ear_sec"]: x = max(J["ear_at"][0], x - 40 / 60)
        elif on > J["ear_sec"] + .2: x = min(3624, x + 55 / 60)
        if i == int(60 * 7.6): b += 敲(J["knock"][1]["wall"], False, r)
        b = 落(b)
        if i % 3 == 0: f.append(坑(t, bits=b, x=x, y=634 if x < 3585 else 632, flip=on < J["ear_sec"] + .2 or t > 7.1, 弯=(1 if on < .05 or on > J["ear_sec"] - .3 else 2) if 贴 else 0))
    was = 0.
    for i in range(int(3.2 * 60)):
        z = i / 60 - .4
        if z > 0 and 垮(was) < 1 <= 垮(z): b += [[J["ladder_foot"][0] + r.uniform(-11, 11), J["ladder_foot"][1] - r.uniform(0, 2), r.uniform(-26, 26), r.uniform(-52, -12), 灰[k % 2], r.uniform(.3, .55)] for k in range(16)]
        was = z; b = 落(b)
        if i % 3 == 0: f.append(坑(i / 60, True, bits=b, ladder=z, x=3561, y=561))
    return f
def 存(f, 名, box):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{(box[2]-box[0])*3}x{(box[3]-box[1])*3}", "-r", "20", "-i", "-", "-filter_complex", "split[a][b];[a]palettegen=max_colors=160:stats_mode=diff[p];[b][p]paletteuse=dither=none", str(OUT / 名)], stdin=subprocess.PIPE)
    for a in f: a = a.convert("RGB").crop(box); p.stdin.write(a.resize((a.width * 3, a.height * 3), 0).tobytes())
    p.stdin.close(); p.wait(); print(名, len(f), "格")
渠框, 坑框 = (130, 60, 370, 215), (120, 70, 360, 225)
def 拼(l, 名, 列):
    F = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 20); W = Image.new("RGB", (列 * 730, -(-len(l) // 列) * 500), (24, 16, 14)); D = ImageDraw.Draw(W)
    for i, (t, a) in enumerate(l): x, y = i % 列 * 730, i // 列 * 500; D.text((x + 6, y + 5), t, (240, 220, 190), font=F); a = a.convert("RGB"); W.paste(a.resize((720, 465), 0), (x, y + 32))
    W.save(OUT / 名); print(名, W.size)
g = 渠(); 刻 = []; 要 = [("关着，板缝渗水", lambda: g.clock >= .5), ("按住往上抬，抬到一半", lambda: g.up > 13), ("松手，板子往下滑", lambda: g.vel > 25 and g.up > 4), ("抬到头，水涌出来", lambda: g.t > .3), ("水冲到脚边，往后缩一下", lambda: g.t > .62), ("水退了，剩两小滩", lambda: g.t > 1.35), ("干沟慢慢来水", lambda: g.t > 3.6), ("一沟水，洞空了", lambda: g.t > 7)]
while len(刻) < 8:
    n = len(刻); g.step(n == 1 or n >= 3 and not g.open)
    if 要[n][1](): 刻.append((f"{n+1} {要[n][0]}", g.draw().crop(渠框)))
拼(刻, "岔渠八刻.png", 2); r = np.random.default_rng(3); b = 敲(J["knock"][0]["wall"], True, r); d = 敲(J["knock"][1]["wall"], False, r)
for _ in range(14): b = 落(b); d = 落(d)
拼([(t, a.crop(坑框)) for t, a in [("1 坑里就这一块湿着，水盖住洞", 坑(0)), ("2 敲湿墙：渗水珠", 坑(.3, bits=b, x=3580, y=634, flip=True)), ("3 敲到第三下，贴上去听：里头有水声", 坑(.6, x=J["ear_at"][0], y=634, flip=True, 弯=2)), ("4 水没了，洞露出来", 坑(0, True)), ("5 头一回钻出来，顺脚踢下去，一格格垮", 坑(0, True, ladder=1.12, x=3561, y=561)), ("6 放到底，以后一直搭着", 坑(0, True, ladder=2, x=3561, y=561))]], "土坑六刻.png", 2)
if FILM: 存(片渠(), "岔渠_抬闸板.gif", 渠框); 存(片坑(), "土坑_敲墙放梯子.gif", 坑框)
