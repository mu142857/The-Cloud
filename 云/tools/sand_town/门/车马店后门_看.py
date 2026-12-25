"""把 stable_door.gd 的数搬到真画面里拼：镇上推一下、暗渠喂牛。不开 Godot。python3 -B 车马店后门_看.py 出图的文件夹 [--动]"""
import sys, os, json, math, subprocess
from pathlib import Path
OUT = Path(os.environ.get("PWD", "."), sys.argv[1]); FILM = "--动" in sys.argv; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.argv = ["x"]
import 六刻 as S, 重放洞 as D
from 洞口她 import 她
import numpy as np
from PIL import Image
J = json.load(open(S.R / "data/stable_door.json")); C = json.load(open(S.R / "art/newlook/stable_door.json"))["cells"]; T = Image.open(S.R / "art/newlook/stable_door.png").convert("RGBA")
def pick(l, u): return [q[1] for q in l if u >= q[0]][-1]
def cow(t, clock, nudged=9, done=False):
    rise, w = J["rise"], J["walk"]["sec"]; e = rise[-1][0]; u = t if t >= 0 else 1e9 if done else -1
    if u < 0: return ("cow", 4 + int(nudged * 10) % 2, 0) if nudged < .5 else ("cow", pick(J["sleep"], clock % J["sleep_len"]), 0)
    if u < e: return "cow", pick(rise, u), 0
    if u < e + w: n = int((u - e) * 10); return "walk", n % 12, round(n * 1.4)
    return "cow", pick(J["eat"], clock % J["eat_len"]), round(w * 14)
def tail(pushed, clock): u = pushed - .22 if pushed < 1.2 else clock % J["tail_every"]; return int(u * 10) if 0 <= u < .7 else -1
def draw(im, cam, t=-1., clock=0., pushed=9., nudged=9., done=False):
    def put(n, i, x, y): c = C[n][i]; q = T.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])); im.paste(q, (round(x - cam[0]), round(y - cam[1])), q)
    sw = (0 if not done else 1) if t < 0 else min(1, max(0, (t - J["swing"][0]) / J["swing"][1])); o = min(4, int(sw * 5)); fed = t >= .35 or done
    if o < 4:
        put("town", int(pushed < .16 or .3 < pushed < .4) if o == 0 else 0, *J["town"]); k = tail(pushed, clock) if t < 0 and not done else -1
        if k >= 0: put("tail", k, *J["tail"])
    put("leaf", o, *J["leaf"]); put("grass", 2 if fed else int(clock * 1.6) % 2, J["grass"][0] - 12, J["grass"][1] - 19)
    if fed: put("bunch", 0, *J["bunch"])
    n, i, dx = cow(t, clock, nudged, done); sh = Image.new("RGBA", im.size)
    for q in J["shade"]: x, y = J["cow"][0] + dx + q[0] - cam[0], J["cow"][1] + q[1] - cam[1]; sh.paste((61, 20, 20, 107), (round(x), round(y), round(x) + q[2], round(y) + 1))
    im.paste(sh, (0, 0), sh); put(n, i, J["cow"][0] + dx - 50 - int(nudged < .12), J["cow"][1] - 64)
def her(a, x, y, cam, flip, c=0): t = 她(c, flip); X, Y = int(x) - 92 - cam[0], int(y) - 101 - cam[1]; im = Image.fromarray(t); a.paste(im, (X, Y), im)
def town(pushed, clock=1., done=False): cam = [-960, 215]; im = BG["镇"].copy(); draw(im, cam, -1, clock, pushed, done=done); her(im, J["shut_at"][0] - 4 + J["push_dx"] - 12, 405, cam, False); return im
def canal(t, clock=1., done=False, nudged=9., x=None): cam = [640, -1718]; im = BG["渠"].copy(); draw(im, cam, t, clock, 9, nudged, done); her(im, x or J["pull"][0], -1527, cam, x is None); return im
BG = {"镇": S.shot([-960, 215]), "渠": S.shot([640, -1718])}; OUT.mkdir(parents=True, exist_ok=True)
a = [town(p).crop((190, 95, 340, 225)) for p in (9, .08, .4, .6, .72, .85)] + [town(9, done=True).crop((190, 95, 340, 225))]
b = [canal(t, c, d, x=x).crop((0, 85, 200, 215)) for t, c, d, x in ((-1, .5, False, 850), (-1, 5.6, False, None), (.4, 1, False, None), (1.3, 1, False, None), (1.75, 1, False, None), (1.95, 1, False, None), (2.3, 1, False, None), (3.1, 1, False, None), (-1, .4, True, None))]
W = Image.new("RGB", (4 * 453, 2 * 393)); [W.paste(i.resize((450, 390), 0), (k % 4 * 453, k // 4 * 393)) for k, i in enumerate(a)]; W.save(OUT / "镇上推一下.png")
W = Image.new("RGB", (3 * 603, 3 * 393)); [W.paste(i.resize((600, 390), 0), (k % 3 * 603, k // 3 * 393)) for k, i in enumerate(b)]; W.save(OUT / "暗渠喂牛.png")
if FILM:
    for n, f in (("镇上推一下", [town(9 if k < 20 else (k - 20) / 30, 1 + k / 30) for k in range(75)]), ("暗渠喂牛", [canal(-1 if k < 40 else (k - 40) / 30, k / 30) if k < 230 else canal(9, k / 30) for k in range(270)])):
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "480x270", "-r", "30", "-i", "-", "-vf", "scale=1440:810:flags=neighbor", "-pix_fmt", "yuv420p", "-crf", "16", str(OUT / (n + ".mp4"))], stdin=subprocess.PIPE); [p.stdin.write(np.array(i).tobytes()) for i in f]; p.stdin.close(); p.wait()
