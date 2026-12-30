"""地铁一整趟的离线画面：窗外用 oscar_metro_fast（和游戏同一套算法），车厢只读调用 oscar_car/shot.py。不开 Godot。
python -B tools/oscar_metro_trip.py 帧 起点 终点 秒 输出.png [cam]
python -B tools/oscar_metro_trip.py 片 起点 终点 输出.mp4 [每秒几张=30] [几个进程=3]，旁边另写一份 _亮度.csv"""
import math, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import oscar_metro_preview as mp, oscar_metro_fast as F
from oscar_car import shot as SH
SPOTS = (84, 263, 390, 637); _out = mp.outside
ss = F.ss


def steady(v): return ss(200, 440, v)
def inside(s): return max([max(0, min(1, (s["past"] - a) / 480)) * max(0, min(1, (b - s["past"]) / 480 + .1)) for a, b in s["S"].get("dark", s["R"]["dark"])] + [0])
def shake(t, go): return ss(.35, .95, go) * (.5 * math.sin(t * 17.3) + .3 * math.sin(t * 26.1 + 1) + .2 * math.sin(t * 9.7 + 2))


def beads(o, cam, wet):
    """停在玻璃上的水珠，和 shot.py 的 glass() 同一批"""
    h = SH.holes()[:, cam:cam + 480]
    for i, (x0, x1) in enumerate(SH.S.WINS):
        r = SH.rng(300, i); W = x1 - x0
        for _ in range(int(W * .95)):
            x = x0 + 5 + int(r.beta(.8, .8) * (W - 11)) - cam; y = 63 + int(r.beta(1.5, .95) * 97); big = r.random() < .22; lv = r.uniform(.14, .4) * wet
            if not (1 <= x < 479) or not h[y, x]: continue
            o[y, x] += (np.array((150, 182, 170)) - o[y, x]) * lv
            if big and y < 160: o[y + 1, x:x + 2] += (np.array((190, 214, 204)) - o[y + 1, x:x + 2]) * min(.75, lv * 2); o[y, x:x + 2] *= .8


def water(o, cam, t, wet, v, way):
    """窗玻璃上往后淌的水，和 ride.gd 的 _draw_drops() 一样：一行一段短横，接着上一行，越快越平"""
    n = 0; d = F.dice; h = SH.holes()[:, cam:cam + 480]
    for a, b in SH.S.WINS:
        for i in range(int((b - a) / 9)):
            n += 1; y = (d(n, 6) * 130 + t * (12 + 18 * d(n, 7))) % 130 + 48; sl = .12 + (.9 * min(1, v / 320) + 5 * ss(300, 2600, v)) * way * (.7 + .4 * d(n, 8)); L = 5 + int(10 * d(n, 10)); rows = max(2, int(L / max(1, abs(sl) * .45))); x = a - 10 + d(n, 9) * (b - a + 50) - max(-60, min(60, (y - 60) * sl * .5))
            for j in range(rows):
                p, q = sorted((x + j * sl, x + (j + 1) * sl)); p = round(p); q = max(p + 1, round(q)); p, q, Y = max(p, a + 5) - cam, min(q, b - 5) - cam, round(y - j); p, q = max(0, p), min(480, q)
                if q > p and 60 <= Y < 162: m = h[Y, p:q, None]; o[Y, p:q] += (np.array((168, 198, 186)) - o[Y, p:q]) * m * (.62 if j == 0 else .30 * (1 - j / rows)) * wet


def frame(a, b, t, cam=130, who=None):
    """和 ride.gd 的 _process、_glow 同一套：灯分跟着走的和停在窗前的，倒多少照加速度，灯按 blinks 闪"""
    S = mp.route(a, b); way = mp.heading(a, b); tt = min(max(t, 0), S["total"]); side = S["right" if way > 0 else "left"]
    o, s = F.window(mp.D, a, b, tt, cam - 240, words=mp.words(1)); go = s["speed"]; w = steady(s["v"]); I = inside(s)
    near = sorted([(x - s["pos"], p * (1 - w), c) for x, p, c, _ in F.stand_lamps(mp.D, s) + F.tunnel_lamps(mp.D, s) if -160 < x - s["pos"] < 640], key=lambda l: abs(l[0] - 240))[:4]
    if w > 0: near += [(x - cam, w * I * (.62 + .035 * math.sin(tt * 2.3) + .02 * math.sin(tt * 3.7 + 1)), (255, 184, 104)) for x in SPOTS]
    near = [n for n in near if n[1] > .004]; k = 1.0
    for t0, long, dim in side["blinks"]:
        if t0 <= t < t0 + long: k = 1 - dim
    mx = min(1, s["total"]) if a == "law" else max(0, s["total"] - len(s["stops"]) + 2)
    keep = {q: mp.D[q] for q in ("dark", "total", "right", "left")}; pull = mp.pull; push = -way * max(-1, min(1, s["acc"] / 300))
    mp.D.update(dark=[0, 1e9], total=S["total"]); mp.outside = lambda *_: (o, 120 + 160 * F.gloom(s), go, mx, near); mp.pull = lambda *_: push * .8 + shake(tt, go) * .16
    glass = SH.glass
    def pane(o, cam, t, wet, dark, v, way, g, k):
        glass(o, cam, t, 0, dark, v, way, g, k)
        if wet > .05: beads(o, cam, wet); water(o, cam, t, wet, s["v"], way)
    SH.glass = pane
    try: return SH.frame(t, cam, who, a=a, b=b, k=k), s
    finally: mp.D.update(keep); mp.outside = _out; mp.pull = pull; SH.glass = glass


def _one(job): a, b, t, cam = job; return np.asarray(frame(a, b, t, cam)[0].convert("RGB")).tobytes()


def film(a, b, out, fps=30, jobs=3):
    T = mp.route(a, b)["total"]; n = int((T + 2.6) * fps); L = [(a, b, -1.2 + i / fps, 130) for i in range(n)]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "480x270", "-r", str(fps), "-i", "-", "-vf", "scale=1440:810:flags=neighbor", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE); lum = []
    with ProcessPoolExecutor(jobs) as ex:
        for i, q in enumerate(ex.map(_one, L, chunksize=8)): p.stdin.write(q); f = np.frombuffer(q, np.uint8).reshape(270, 480, 3); lum.append((L[i][2], *(f @ np.array([.2126, .7152, .0722])).reshape(270, 2, 240).mean((0, 2)), (f[58:162] @ np.array([.2126, .7152, .0722])).mean()))
    p.stdin.close(); p.wait(); np.savetxt(out[:-4] + "_亮度.csv", lum, "%.4f", ",", header="秒,左半屏,右半屏,车窗那一条", comments="")


if __name__ == "__main__":
    k, *v = sys.argv[1:]
    if k == "帧": frame(v[0], v[1], float(v[2]), int(v[4]) if len(v) > 4 else 130)[0].resize((1920, 1080), 0).save(v[3])
    if k == "片": film(v[0], v[1], v[2], int(v[3]) if len(v) > 3 else 30, int(v[4]) if len(v) > 4 else 3)
