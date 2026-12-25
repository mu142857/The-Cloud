#!/usr/bin/env python3
"""核「跟着大缸走」（玩法_加厚五件.md 第四件）：python3 -B 打通路/大缸_核.py。飞碟的数现读 cloud_steam/data，不开 Godot。
往西走，罐子摊 → 扣东西的桌子。先核飞碟照现在这样飞行不行（不行，用不着缸），再核改过的：飞碟只守桌子这一小段，解绳扣要按住 4.5 秒、松手就缩回去。"""
import json
from pathlib import Path
C = Path(__file__).resolve().parents[4] / "cloud_steam/data"
D = next(d for v in json.loads((C / "drones.json").read_text()).values() if isinstance(v, list) for d in v if isinstance(d, dict) and d.get("id") == "西街的飞碟"); S = json.loads((C / "drone.json").read_text())["drone"]
V, DT, A, B = 150., .02, 7000., 6355.; SP = D.get("speed", S["speed"]); L = S["light_w"] / 2; SEE = S["seen_move"]
LEG = (D["to"] - D["from"]) / SP; LAP = 2 * (LEG + D["hold"]); c = D["cover"][0]; roof = lambda x: c["x0"] <= x <= c["x1"]
def fly(t, hold=None):
    h = D["hold"] if hold is None else hold; t %= 2 * LEG + D["hold"] + h                 # 0 = 从东头出发；hold 是西头停多久
    if t < LEG: return D["to"] - SP * t
    if t < LEG + h: return D["from"]
    return min(D["to"], D["from"] + SP * (t - LEG - h))
lit = lambda t, x, h=None: abs(fly(t, h) - x) < L and not roof(x)
def gaps(ok, P):
    g = [ok(k * DT) for k in range(int(P / DT))]
    if all(g) or not any(g): return [], 0.
    i = g.index(False); g = g[i:] + g[:i] + [False]; r, w, m, n = [], 0, 0, 0
    for x in g:
        if x: n += 1; m = max(m, w); w = 0
        else:
            if n: r.append(round(n * DT, 1)); n = 0
            w += 1
    return r, max(m, w) * DT
def run(t, a, b, h=None):
    """从 a 跑到 b，被照满 SEE 秒算抓住"""
    s = 0.; k = 0
    while k * DT * V <= abs(b - a):
        s = s + DT if lit(t + k * DT, a + (b - a) / abs(b - a) * V * k * DT, h) else 0.; k += 1
        if s >= SEE: return False
    return True
pct = lambda f, P: 100 * sum(f(k * .1) for k in range(int(P * 10))) // int(P * 10)
print(f"飞碟 {D['from']}～{D['to']}，一趟 {LAP:.1f} 秒；陶碗棚 {c['x0']}～{c['x1']}")
print(f"不要缸：罐子摊一口气跑到桌子 {pct(lambda t: run(t, A, B), LAP)}% 能过；先跑到陶碗棚 {pct(lambda t: run(t, A, c['x1']), LAP)}%；棚子到桌子 {pct(lambda t: run(t, c['x0'], B), LAP)}%")
for need in (1.0, 2.0, 3.0): print(f"桌边站 {need} 秒：空当 {gaps(lambda t: not any(lit(t + k * .05, B) for k in range(int(need / .05) + 1)), LAP)}")
print("  → 桌边一空就是 21 秒以上，用不着缸\n")
# 改过的：没清大喝水的之前不变；小职员托了她以后，到她拿到章为止，西街这只只守桌子
A0, B0, SP2, H2 = 6320, 6540, 75., .5; TAKE, STOP, GOOSE, WEST = 4.5, 6375., 6440., A0 - 62.; CART, SHADE = [6534., 6480., 6425., 6395.], 26.; LEG2 = (B0 - A0) / SP2; P2 = 2 * (LEG2 + H2)     # CART 缸停哪几处，最后一处在桌边；STOP 她在棚子边上站的地方
def fly2(t):
    t %= P2
    if t < LEG2: return B0 - SP2 * t
    if t < LEG2 + H2: return A0
    return min(B0, A0 + SP2 * (t - LEG2 - H2))
def safe(t, legs):
    """legs = [(从, 到) 跑过去, 或 (站在, 秒数, "站")]。动着照满 0.35 秒、站着照满 1.5 秒算抓住，出了灯按 forget 慢慢消"""
    m = 0.
    for g in legs:
        n = int((g[1] if len(g) == 3 else abs(g[1] - g[0]) / V) / DT)
        for k in range(n + 1):
            x = g[0] if len(g) == 3 else g[0] + (g[1] - g[0]) * k / max(n, 1); m = m + DT / (S["seen_still"] if len(g) == 3 else SEE) if abs(fly2(t) - x) < L and not roof(x) else max(0., m - DT / S["forget"]); t += DT
            if m >= 1: return False
    return True
bad = []
def say(n, legs, lo=None, hi=None):
    r, w = gaps(lambda t: safe(t, legs), P2); b = max(r, default=0.); print(f"{n}：最宽的空当 {b:.1f} 秒" + (f"，最多等 {w:.1f} 秒" if r else ""))
    if lo and (b < lo or w > 8) or hi is not None and b > hi: bad.append(n)
at = (B, TAKE, "站"); E = c["x0"]
print(f"改过的：飞碟 {A0}～{B0}，一趟 {P2:.1f} 秒；解绳扣 {TAKE} 秒；缸最后停在 {CART[-1]:.0f}，棚子罩 {CART[-1] - SHADE:.0f}～{CART[-1] + SHADE:.0f}，等她回来才走")
if not (B < CART[-1] - SHADE <= STOP): bad.append("棚子把桌子也罩住了")
print(f"缸一共停 {len(CART)} 处：{CART}")
say("没缸，从陶碗棚去、回陶碗棚", [(E, B), at, (B, E)], hi=.2); say("没缸，从西头去、回西头", [(WEST, B), at, (B, WEST)], hi=.2)
say("没缸，西头进东头出", [(WEST, B), at, (B, E)], hi=.2); say("没缸，东头进西头出", [(E, B), at, (B, WEST)], hi=.2)
say("只是过街，往东", [(WEST, E)], lo=1.); say("只是过街，往西", [(E, WEST)], lo=1.)
say("有缸，从棚子底下出去拿、再回来", [(STOP, B), at, (B, STOP)], lo=1.)
TILT = 2.2; g = GOOSE + 10; r = [t * DT for t in range(int(P2 / DT)) if abs(fly2(t * DT) - g) < L]; run_, w = gaps(lambda t: abs(fly2(t) - g) < L, P2)
print(f"赶鹅：灯扫过缸和鹅中间（{g:.0f}）一次 {max(run_):.1f} 秒，棚子往前歪 {TILT} 秒；从停下到灯来最多等 {w:.1f} 秒")
if max(run_) > TILT - .3: bad.append("赶鹅那一下棚子歪得不够久")
r, w = gaps(lambda t: abs(fly2(t) - B) >= L, P2); left = max(r) + S["seen_still"]; print(f"不要缸，先在桌边变成东西等灯过去：灯不在 {max(r):.1f} 秒，照上还能撑 {S['seen_still']} 秒，变回来 1.1 秒再解 {TAKE} 秒，差 {1.1 + TAKE - left:.1f} 秒")
if 1.1 + TAKE <= left: bad.append("变身能混过去")
print("没过：" + "、".join(bad) if bad else "都过了")
