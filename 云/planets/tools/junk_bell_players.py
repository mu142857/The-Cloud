#!/usr/bin/env python3
"""老瘪的铃：站着乱按能不能过。拍子和判定照 scripts/junk_bell.gd，改那边要改这边。python3 -B tools/junk_bell_players.py"""
import random
H = (.3, .8, 1.4); R = 8.5; SLACK = .22; LEAD = 1.6; LISTEN = 2.0; PERK = .2; OUT = 4.1      # OUT = 摘下来到挂回去
ap = lambda a, b: min((a - b) % R, R - (a - b) % R)
def play(presses, beat, once=True, twice=True, still=True):
    """presses 一串按键时刻。once = 搭手只有头一下不算错；twice = 同一下鼓里按第二下算错；still = 他正听着的时候踩中了也不松。返回第几秒拿到，没拿到 None"""
    done = 0; used = None; heard = -9; busy = -9; rest = None
    for t in presses:
        b = (beat + t) % R
        if t < busy: continue
        ear = max(heard + LISTEN - t, 0)
        if ear > LISTEN - PERK: continue
        h = min(H, key=lambda q: ap(b, q)); n = round((beat + t - h) / R); bad = ap(b, h) > SLACK
        if bad and (.3 - b) % R <= LEAD and not (once and rest == n): rest = n; continue
        if not bad and used == (n, h):
            if not twice: continue
            bad = True
        if bad:
            if ear <= 0: heard = t
            else: heard = -9; busy = t + OUT; done = max(done - 1, 0)
            continue
        used = (n, h)
        if still and ear > 0: continue
        if done >= 2: return t
        done += 1
def mash(gap, sec, beat=None, **k):
    t = random.uniform(0, gap); p = []
    while t < sec: p.append(t); t += max(gap + random.uniform(-.04, .04), .05)
    return play(p, random.uniform(0, R) if beat is None else beat, **k)
def aim(err, early, rounds, **k):
    """看着灰搭一下手，再照三下鼓按，每下偏 err"""
    p = []
    for n in range(rounds): p += ([R * n + .3 + random.uniform(.1, .6)] if early else []) + [R * n + 1.0 + h + random.gauss(0.03, err) - 0 for h in H]
    return play(p, R - 1.0, **k)
if __name__ == "__main__":
    random.seed(1); N = 6000; rate = lambda f: 100 * sum(f() is not None for _ in range(N)) / N
    for name, k in (("只有搭手不算错，别的都不管", dict(once=False, twice=False, still=False)), ("搭手只一下、同一下鼓按两下算错", dict(once=True, twice=True, still=False)), ("现在：再加他听着的时候不松", dict())):
        print(name)
        for g in (.12, .2, .3, .45, .6, 1.): print("  隔 %.2f 秒乱按：听见梁响才开始，这一轮 %2.0f%%；一直按，一轮内 %2.0f%%，一分钟内 %2.0f%%" % (g, rate(lambda: mash(g, LEAD + 1.7, R + .3 - LEAD + random.uniform(0, .3), **k)), rate(lambda: mash(g, R, **k)), rate(lambda: mash(g, 60, **k))))
        for e in (.06, .1, .14): print("  跟着鼓按，偏 %.2f 秒：一轮 %2.0f%%，两轮 %2.0f%%；没搭手 一轮 %2.0f%%" % (e, rate(lambda: aim(e, True, 1, **k)), rate(lambda: aim(e, True, 2, **k)), rate(lambda: aim(e, False, 1, **k))))
