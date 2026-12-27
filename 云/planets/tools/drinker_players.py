#!/usr/bin/env python3
"""三种人清大喝水的，各 400 次，不开 Godot：python3 -B tools/drinker_players.py。规矩和 scripts/drinker.gd 一样，数读 data/drinker.json、data/ears.json，改一边要改另一边。
打瞌睡（nap）没算进来：它只会让人更容易，不会更难。"""
import json, random
from pathlib import Path
P = Path(__file__).resolve().parents[1] / "data"; D = json.loads((P / "drinker.json").read_text()); B = json.loads((P / "ears.json").read_text())["breath"]
SUCK, CALM = B["suck"], B["suck"] + B["stop"]; T = CALM + B["blow"]; DT = 1 / 60; RIM, STONE, MOUTH, OPEN = D["rim"][0], D["stone"][0], D["mouth"][0], D["open"][0]
W = D["wad"]; PUFF = W["cough"] + W["puff"]
def net(kind, r, limit=300):
    """抢滤网。小心 = 看过一回再去，看草在哪；不看草 = 看过一回，但是一停就跑。从西沿算起，返回 (几秒网下来了, 被吸或者被吹几次, 是不是抱着网飞出来的)"""
    clock = r.uniform(0, T); t = 0.; x = float(RIM); v = 0.; hold = 0.; g = 0.; b = 0.; twist = 0.; caught = sucks = 0; seen = kind not in ("小心", "不看草"); react = r.uniform(.2, .6); act = [0, 0., False]; spot = STONE - r.uniform(0, 12); wait = 0.; near = True; n = 0; wad = False; planned = False
    while t < limit:
        u = clock % T; sk, bl = u < SUCK, u >= CALM; clock += DT; t += DT; q = u - SUCK
        if u < W["up"][0] and not planned: planned = True; wad = near; near = True            # 这一口草团进不进网；没进的滚到石头跟前
        if u >= CALM and planned:
            planned = False
            if wad: near = W["land"][n % len(W["land"])] == "near"; n += 1; wad = False
        stuffed = wad and 0 <= q < W["cough"]; bl = bl or wad and W["cough"] <= q < PUFF
        if hold > 0: hold -= DT; continue
        press = False
        if kind in ("小心", "不看草"):                       # 蹲在石头后面看完一回「停」，下一回停了再去
            at_stone = x >= spot - 1
            if at_stone and not sk and not bl and u - SUCK > 1.: seen = True; wait = wait or t
            go = seen and t - wait > 1.6 and react < (q - PUFF if wad and kind == "小心" else q) and not bl and not sk and (q < (1.65 if kind == "小心" else 1.2) or x > OPEN)
            v = 150. if go and x < MOUTH - 8 else 150. if not at_stone else 0.; press = x >= MOUTH - 12 and not bl and not sk
        elif kind == "莽撞": v = 150. if x < MOUTH - 6 else 0.; press = x >= MOUTH - 14
        else:
            act[1] -= DT
            if act[1] <= 0: act = [r.choices([1, -1, 0], [5, 3, 3])[0], r.uniform(.2, 1.4), r.random() < .35]
            v = 0. if twist > 0 else 150. * act[0]; press = act[2] and x >= MOUTH - 16
        x = min(max(x + v * DT, RIM - 60), 4510)
        if press and not bl and not sk or twist > 0: twist = min(twist + DT, .15) if stuffed else twist + DT; v = 0.
        if twist >= D["twist"]: return t, caught, False
        g = g + DT if sk and x > OPEN else 0.; b = b + DT if bl and x > OPEN else 0.
        if g >= D["grab"]:
            caught += 1; sucks += 1; x = float(RIM); g = 0.; twist = 0.
            if sucks >= D["loose"]: return t + D["pull"] + D["stuck"] + D["fly"], caught, True
            hold = D["pull"] + D["stuck"] + D["fly"] + D["early"] + r.uniform(.1, .5)
        elif b >= D["blown"]: caught += 1; x = float(RIM); b = 0.; twist = 0.; hold = D["fly"] + D["early"] + r.uniform(.1, .5)
    return None, caught, False
def mud(kind, r, limit=300):
    """喂泥。站在西沿，手里有泥袋"""
    clock = r.uniform(0, T); t = 0.; bad = 0; roll = 0.; wait = r.uniform(.3, 1.) if kind != "小心" else 99.; saw = 0.
    while t < limit:
        u = clock % T; clock += DT; t += DT
        if roll > 0: roll -= DT; continue
        if kind == "小心":                                  # 看过它吸一回，下一回一吸就推
            if u < SUCK: saw += DT
            push = saw > 1.5 and .25 < u < SUCK - D["mud"]["slide"] and (saw > SUCK or saw > 1.5 and u < 1.6)
        else: wait -= DT; push = wait <= 0
        if not push: continue
        w = (clock + D["mud"]["slide"]) % T
        if w < SUCK: return t + D["mud"]["slide"], bad, False
        bad += 1; roll = D["mud"]["slide"] + (T - B["blow"] - w if w < CALM else 0.) + D["mud"]["back"]; wait = r.uniform(.2, .6) if kind == "莽撞" else r.uniform(.5, 4.)
    return None, bad, False
if __name__ == "__main__":
    for name, play in (("抢滤网", net), ("喂泥", mud)):
        for kind in ("小心", "不看草", "莽撞", "乱点") if play is net else ("小心", "莽撞", "乱点"):
            r = random.Random(5); R = [play(kind, r) for _ in range(400)]; ok = sorted(q[0] for q in R if q[0]); c = sorted(q[1] for q in R)
            print(f"{name} {kind}：一半 {ok[len(ok) // 2]:.0f} 秒，九成 {ok[int(len(ok) * .9)]:.0f}，最久 {ok[-1]:.0f}；失手一半 {c[200]} 次、最多 {c[-1]} 次；五分钟没成 {400 - len(ok)} 个" + (f"；抱着网飞出来的 {sum(q[2] for q in R)} 个" if play is net else ""))
