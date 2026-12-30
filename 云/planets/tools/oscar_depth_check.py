"""python3 -B tools/oscar_depth_check.py [--old]：沿全城每条路一格一格走，算每一层在屏幕上挪了多少。
哪一层反着走、比前面的层快、突然跳，就报错。--old 用 12-30 打回的那套公式算一遍，看它错在哪。"""
import math, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from oscar_mall import layout as L
from oscar_look import depth as D
UP = 19
def cam(x, y):                                                         # 和 replay.py、mall.gd 一样；这里不取整，取整只是画的时候最后一步
    cx, cy = min(max(x - 200, 0), 4320), min(max(y - 203, 0), 1590)
    if 1800 < x < 3000: cy -= UP * min(1, max(0, min((1190 - y) / 150, (y - 880) / 110)))
    return cx, cy
def new(cx, cy): return {n: ((D.HOME[0] - cx) * k, (D.HOME[1] - cy) * k) for n, k in D.RATE.items()}
def old(cx, cy):
    sm = lambda a, b, v: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (v - a) / (b - a)))); fy = 987 + (cy - 987) * .22 if cy > 987 else 987 - (987 - cy) * .4 if cy > 787 else cy + 120
    o = {n: (-cx * a, -fy * b) for n, (a, b) in (("天", (.03, .08)), ("远", (.12, .17)), ("中", (.30, .36)), ("近", (.62, .80)))}; q = 2400 - (cx + 240); a = abs(q)
    o["塔"] = (math.copysign(a if a < 150 else 150 + 62 * math.tanh((a - 150) / 62) + (a - 150) * .015, q), -cy + max(0, cy - 294) * max(sm(70, 380, a), sm(830, 940, cy))); o["街"] = (-cx, -cy); o["前"] = (-cx * 1.32, -cy); return o
def roads():
    p = lambda n: tuple(L.N[n][:2]) if isinstance(n, str) else tuple(n)
    for w in L.WALK: yield from ((p(a), p(b)) for a, b in zip(w, w[1:]))
    for a, b, *_ in L.STAIRS + L.CLIMB: yield p(a), p(b)
    for lv in (1190, 1040): x = 2400; yield (x, lv), (x, lv - 60)         # 跳一下
    yield (2400, 1040), (2400, 299)                                      # 抬头看塔顶，镜头一路升上去
def run(f, tol=1e-6):
    bad = {}; steps = 0; top = {}; order = list(f(0, 0))
    for a, b in roads():
        n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])))); last = None
        for i in range(n + 1):
            u = i / n; c = cam(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); s = f(*c)
            if last:
                steps += 1
                for ax in (0, 1):
                    mv = [s[q][ax] - last[1][q][ax] for q in order]; st = -(c[ax] - last[0][ax]); front = 0
                    for q, v in zip(order, mv):
                        k = abs(v / st) if abs(st) > tol else 0; top[q] = max(top.get(q, 0), k); why = None
                        if abs(st) <= tol and abs(v) > 1e-3: why = "街没动它自己动"
                        elif v * st < -tol: why = "反着走"
                        elif abs(v) > abs(st) + tol and q != "前": why = "比街快"
                        elif abs(v) + tol < front: why = "比后面的层慢"
                        if why: e = bad.setdefault((q, "横竖"[ax], why), [0, 0, None]); e[0] += 1; e[1], e[2] = max((e[1], e[2]), (abs(v), tuple(round(z) for z in c)), key=lambda z: z[0])
                        front = max(front, abs(v))
            last = c, s
    return bad, steps, top
def script():
    """sky.gd 里只许有一种算法：乘一个固定的数"""
    t = (Path(__file__).parents[1] / "scripts/oscar_mall/sky.gd").read_text(); e = []
    for w in ("tower_x", "tower_sink", "far_y", "tanh", "smoothstep(70"): w in t and e.append("sky.gd 里还有 " + w)
    m = re.search(r'get\("rate", ([\d.]+)\)', t); (not m or float(m[1]) != D.RATE["塔"]) and e.append("sky.gd 里金楼的倍率和 depth.py 不一样"); m = re.search(r"HOME := Vector2\((\d+), (\d+)\)", t); (not m or (int(m[1]), int(m[2])) != D.HOME) and e.append("sky.gd 的 HOME 和 depth.py 不一样")
    m = re.search(r"CROWN_Y := ([\d.]+)", (Path(__file__).parents[1] / "scripts/oscar_mall/mall.gd").read_text()); (not m or float(m[1]) != D.CROWN) and e.append("mall.gd 的 CROWN_Y 和 depth.py 不一样"); return e
if __name__ == "__main__":
    f = old if "--old" in sys.argv else new; bad, n, top = run(f); print(f"走了 {n} 格。每层最快是街的几倍：", {k: round(v, 2) for k, v in top.items()})
    k = list(D.RATE.values()); err = [] if k == sorted(k) and len(set(k)) == len(k) else ["depth.py 的倍率没有从后往前一层比一层快"]; f is new and err.extend(script())
    for (q, ax, why), (c, v, at) in sorted(bad.items(), key=lambda z: -z[1][0]): err.append(f"{q} {ax}着 {why}：{c} 格，最多一格挪 {v:.2f}，镜头在 {at}")
    print("\n".join(err) or "没有反着走的、没有比前面快的、没有跳的"); sys.exit(bool(err))
