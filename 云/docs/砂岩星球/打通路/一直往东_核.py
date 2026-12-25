"""一直按着右往东跑，头一段赶集路给飞碟抓几回。只读 cloud_steam/data，钟照 scripts/drone.gd，机身拖的那点、铃和灯停下等她的都不算，所以比真的多抓一点。
  python3 -B 一直往东_核.py [秒数，不写 90]"""
import json, sys
from pathlib import Path
D = Path(__file__).resolve().parents[4] / "cloud_steam/data"
R = json.loads((D / "drone.json").read_text())["drone"]; T = json.loads((D / "tether.json").read_text()); J = json.loads((D / "jar_show.json").read_text())
EASE = json.loads((D / "drone_look.json").read_text())["起停"]; TO, FR, H = float(T["to"]), float(R["from"]), R["hold"]; HALF = R["light_w"] / 2
L = (TO - FR) / R["speed"] + EASE; LAP = 2 * (L + H); WALL = T["wall"][0] - 10; SHIP = -1630; STOP = R["stops"][0]; DT = 1 / 60
def at(t):
    t %= LAP; w = t < L + H; u = min((t if w else t - L - H) / L, 1); e = EASE / L
    k = u * u / (2 * e) / (1 - e) if u < e else (u - e / 2) / (1 - e) if u <= 1 - e else 1 - (1 - u) ** 2 / (2 * e) / (1 - e)
    return TO - (TO - FR) * k if w else FR + (TO - FR) * k
def cue():                                   # jar_show.gd：她到 cue 那儿，拨成 sec 秒以后灯到罐蟹跟前
    t = 0.
    while t < L and at(t) > J["at"] + HALF: t += DT
    return t - J["sec"]
def sim(v, wait_, secs):
    x, clock, t = float(J["cue"]), cue(), (J["cue"] - SHIP) / v; stop = R["retry"]["first"][0]; hold = wait = truce = seen = dark = 0.; same = [None, 0]; got = []; wall = None
    while t < secs:
        t += DT
        if hold > 0:
            hold -= DT
            if hold <= 0: x, wait, truce = float(stop), wait_ + .5, dark
            continue
        clock += DT; truce = max(0, truce - DT)
        if wait > 0:
            wait -= DT; seen = 0
            continue
        go = x < WALL; x = min(x + v * DT, WALL)
        if not go and wall is None: wall = t
        if abs(x - STOP) < 14: stop = STOP
        if truce <= 0 and abs(at(clock) - x) < HALF: seen += DT / R["seen_move" if go else "seen_still"]
        else: seen = max(0, seen - DT / R["forget"])
        if seen >= 1:
            hold = 4.7 if not got else 2.65; got.append((round(t), round(x))); seen = 0; dark = R["retry"]["dark"]
            same = [stop, same[1] + 1 if same[0] == stop else 1]
            if same[1] >= R["retry"]["mercy"]: dark, same[1] = R["retry"]["mercy_dark"], 0
    return wall, got
S = float(sys.argv[1]) if len(sys.argv) > 1 else 90.
print(f"飞碟来回一趟 {LAP:.1f} 秒")
for v, n in ((225, "一直按 Shift"), (150, "不按 Shift")):
    for w in (.3, 1, 2, 3, 5):
        a, g = sim(v, w, S); print(f"{n}｜放下来以后愣 {w} 秒｜头一回到板子 {a:.0f} 秒｜到板子以前抓 {sum(q[0] < a for q in g)} 回，{S:.0f} 秒里一共 {len(g)} 回｜{g}")
gap = []; on = [abs(at(i * DT) - WALL) < HALF for i in range(int(LAP / DT))]; i0 = on.index(True); on = on[i0:] + on[:i0]; n = 0; prev = True
for q in on + [True]:
    if q != prev:
        gap.append((prev, round(n * DT, 1))); n = 0; prev = q
    n += 1
print("站在板子跟前，(照着没有, 几秒)：", gap)
