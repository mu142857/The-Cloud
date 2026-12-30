"""每层横着走一段：从电梯门口走到厅的另一头。  python -B -m oscar_terminal.stroll 层号…  出 整层/{层}_走动.gif（1 倍）、{层}_走动_2倍.mp4，并查视差"""
import sys, subprocess
from .halls import *
from .whole import MOUT
FPS = 25
def cam_(s, x): return int(min(s.w - 480, max(0, round(x) - 240)))
def math_check(f):
    """镜头每走一格：不反着走，不比前面的层快，不一下跳过两格"""
    s = hall(f); k = list(RATE); r = list(RATE.values()); mid = (s.w - 480) / 2; off = lambda n, c: -round((c - mid) * RATE[n]) if n in "天楼" else -round(c * RATE[n]); bad = [] if r == sorted(r) else ["倍率乱了"]
    for c in range(s.w - 480):
        for n in k:
            m = off(n, c) - off(n, c + 1)
            if m < 0 or m > (2 if n == "前" else 1): bad.append(f"{n} 在镜头 {c} 动了 {m}")
    tot = {n: off(n, 0) - off(n, s.w - 480) for n in k}; bad += [f"{a} 走得比 {b} 多" for a, b in zip(k, k[1:]) if tot[a] >= tot[b]]; return bad, {n: round(v / (s.w - 480), 3) for n, v in tot.items()}
def walk(f):
    s = hall(f); d = LAY[f]["side"]; x0 = s.lob + 240; x1 = (s.w - 70) if d > 0 else 70; h = HE.stand(x0, FL, d < 0, lambda _: FL); out = []
    for i in range(FPS * 40):
        h.dir = d if i >= 10 and (x1 - h.x) * d > 26 else 0
        for _ in range(2): h.step(1 / FPS / 2)
        out.append(view(f, cam_(s, h.x), h).convert("RGB"))
        if h.dir == 0 and i > 40 and abs(h.vel) < 1: break
    return out + [out[-1]] * 10
if __name__ == "__main__":
    from .trip import gif
    MOUT.mkdir(exist_ok=True)
    for f in map(int, sys.argv[1:]):
        fr = walk(f); n = LAY[f]["name"]; a = [np.array(i) for i in fr]; gif(a[::2], MOUT / f"{f}层_{n}_走动.gif", ms=80, tol=10 if f in (2, 4) else 6, z=1)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "480x270", "-r", str(FPS), "-i", "-", "-vf", "scale=960:540:flags=neighbor", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(MOUT / f"{f}层_{n}_走动_2倍.mp4")], stdin=subprocess.PIPE); [p.stdin.write(i.tobytes()) for i in a]; p.stdin.close(); p.wait(); print(f, len(fr), "帧", *math_check(f))
