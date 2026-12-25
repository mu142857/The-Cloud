#!/usr/bin/env python3
"""飞碟一来，街上的人都停住。要等居民走动、转身才能做的事，真要等几秒。python3 -B 等人走动_核.py（约半分钟）
照 cloud_steam/scripts/drone.gd 的 where()、press、ebb、quiet，resident.gd 的 _slow()、_ducks()，pickings.gd 的 _man()、_carry()，law.gd 的 lamp_soon() 写的。飞碟的数现读。
没算：她被抓、铃响以后灯顿一下、刚走近时把飞碟拨到松的那一刻。所以这里的数是「随便哪一刻走到」。表 → ../等人走动的事.md"""
import json
from pathlib import Path
C = Path(__file__).resolve().parents[4] / "cloud_steam/data"; J = lambda n: json.loads((C / n).read_text())
L = J("drone_look.json"); HEAVY, Q, E0 = float(L["最重"]), L["先后"], float(L["起停"]); D0 = J("drone.json")["drone"]; ALL = {d["id"]: dict(D0, **d) for d in J("drones.json")["list"]}; DT = 1 / 30
ALL = {k: dict(d, ease=d.get("ease", E0)) for k, d in ALL.items()}
def ss(a, b, x): u = min(max((x - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)
def mt(a, b, d): return b if abs(b - a) <= d else a + (d if b > a else -d)
def where(d, t):
    fr, to, ho = float(d["from"]), float(d["to"]), float(d["hold"]); leg = (to - fr) / float(d["speed"]) + d["ease"]; t %= 2 * (leg + ho); west = t < leg + ho
    s = t if west else t - leg - ho; u = min(s / leg, 1.); e = max(d["ease"] / leg, 1e-9)
    k = u * u / (2 * e) / (1 - e) if u < e else (u - e / 2) / (1 - e) if u <= 1 - e else 1 - (1 - u) ** 2 / (2 * e) / (1 - e)
    return (to + (fr - to) * k, -1, s - leg) if west else (fr + (to - fr) * k, 1, s - leg)
def lap(d): return 2 * ((d["to"] - d["from"]) / d["speed"] + d["ease"] + d["hold"])
def track(names, desk=False):
    """一段时间里每只飞碟在哪：f(t) → [(d, x, way, 停稳几秒)]。desk = 桌上有赃物，西街那只巡一趟、守两趟"""
    ds = [ALL[n] for n in names]; W = ALL["西街的飞碟"]; g = dict(W, **{k: W["watch"][k] for k in ("from", "to", "hold")}); a, b = lap(W), lap(g) * W["watch"]["laps"]
    def f(t):
        out = []
        for d in ds:
            if desk and d is W: u = t % (a + b); out.append((d,) + (where(W, u) if u < a else where(g, u - a)))
            else: out.append((d,) + where(d, t))
        return out
    return f, (a + b if desk else max(map(lap, ds)))
class Hush:
    """她站在 px：每一拍人停没停"""
    def __init__(s): s.m = {}
    def step(s, now, px):
        hush = 0.
        for d, x, way, park in now:
            m = s.m.setdefault(d["id"], [0., 0., 0.]); far = float(d.get("sky", d["warn"])); w = 1 - ss(HEAVY, far, abs(x - px)); power = 1.
            if "shut" in d: power = ss(d["shut"]["warn"] - .1, d["shut"]["warn"], park) if park >= 0 else 0.; w *= .25 + .75 * power
            m[0] = mt(m[0], w, DT * (3 if abs(w - m[0]) < .1 else 1.4)); m[1] = mt(m[1], ss(0, 130, (x - px) * way), DT * .8)
            still = ss(0, Q["布"], m[0]) * (1 - m[1]) + ss(*Q["布回"], m[0]) * m[1]
            if "shut" in d: still = mt(m[2], 0. if park < 0 else ss(0, Q["布"], m[0]), DT * 5)
            elif "hush" in d: gap = (x - px) * way; still = mt(m[2], 1. if m[0] > .05 and -d["hush"][0] < gap < d["hush"][1] else 0., DT * 5)
            m[2] = still; hush = max(hush, still)
        return hush >= .6, hush
def looms(now, x): return any(d["from"] - 60 <= x <= d["to"] + 60 and -330 < (X - x) * w < 130 for d, X, w, _ in now)
def soon(now, x, far):
    for d, X, w, _ in now:
        e, o = (d["to"], d["from"]) if w > 0 else (d["from"], d["to"]); g = (X - x) * w
        if -far < g < 0 and (e - x) * w > -60: return True
        if g >= 0 and (x - o) * w >= 0 and abs(e - X) + abs(e - x) < far: return True
    return False
def pct(a): a = sorted(a); return "最短 %.1f  常见 %.1f  九成以内 %.1f  最长 %.1f" % (a[0], a[len(a) // 2], a[int(len(a) * .9)], a[-1])
def drive(names, px, make, desk=False, n=40, most=240., start=lambda now: True, warm=6.):
    """make(i) → 一个 fn(now, 停没停, hush) → True = 等到了。返回等了几秒"""
    f, T = track(names, desk); out = []
    for i in range(n):
        h = Hush(); t = T * i / n - warm; fn = make(i); w = None
        while True:
            now = f(t); still, hv = h.step(now, px); t += DT
            if t < T * i / n: continue
            if w is None:
                w = 0.
            w += DT
            if fn(now, still, hv) or w > most: out.append(w); break
    return out
def need(sec, tail=0.):      # 人要能动 sec 秒；tail = 飞碟走了以后多久才缓过来
    def make(i):
        s = {"t": 0., "k": 0.}
        def fn(now, still, hv):
            s["k"] = tail if still else max(s["k"] - DT, 0)
            if not still and s["k"] <= 0: s["t"] += DT
            return s["t"] >= sec
        return fn
    return make
def show(name, plain, real, more=""): print(f"{name}\n   没停过：{plain}\n   真的：  {pct(real)}{more}")
WEST, GRAIN, EASTD = ["西街的飞碟"], ["粮行街的飞碟"], ["东街的飞碟"]; P = J("pickings.json")
if __name__ == "__main__":
    print("每只飞碟，她站在哪，人停几成时间")
    for n, xs in (("西街的飞碟", (5860, 6230, 6580, 6836, 6974, 7138, 7304, 7660, 7780)), ("粮行街的飞碟", (8630, 8780, 8984, 9240, 9510)), ("东街的飞碟", (8206, 8305, 8446, 8640)), ("赶集路的飞碟", (4100, 4370, 4660, 5100, 5470, 5860)), ("陶瓦镇的飞碟", (-860, -690, -430))):
        f, T = track([n]); row = []
        for x in xs:
            h = Hush(); k = c = 0
            for i in range(int(2 * T / DT)):
                s, _ = h.step(f(i * DT), x)
                if i * DT >= T: k += s; c += 1
            row.append(f"{x}:{k / c:.0%}")
        print(f"  {n}，来回 {T:.1f} 秒 ", " ".join(row))
    # 阿瓢：变好以后 3.6 秒（头一回）、9 秒（跑来马上变）
    for sec in (3.6, 9.): show(f"排队的罐子，变好以后 {sec} 秒（两只飞碟都在）", sec, drive(["西街的飞碟", "赶集路的飞碟"], 5850, need(sec))); print("   桌上有赃物：", pct(drive(WEST, 5850, need(sec), desk=True)))
    # 摊主：能开包；再等到他看不见她
    def stall(o, x, far, blind, cyc, cower):
        def make(i):
            s = {"t": cyc * ((i * 7) % 40) / 40, "k": 0., "o": None, "w": 0.}
            def fn(now, still, hv):
                s["w"] += DT; cow = cower and looms(now, x); s["k"] = .7 if cow else max(s["k"] - DT, 0)
                if not still and not cow and s["k"] <= 0: s["t"] = (s["t"] + DT) % cyc
                ok = not soon(now, x, far)
                if blind is None: return ok
                return ok and (cow or blind[0] <= s["t"] < blind[1])
            return fn
        return make
    for nm, o, x, names, cower in (("卖罐子的", "jar_seller", 6974, WEST, True), ("卖布的", "cloth_seller", 7304, WEST, True), ("卖菜的", "greens_seller", 8984, GRAIN, False)):
        for far in (500, 400): show(f"{nm}：灯没在来，肯开包（{'头两回' if far == 500 else '第三回起'}）", "0", drive(names, x, stall(o, x, far, None, 1., cower)))
        b = P[o].get("wise_ten", P[o].get("wise", P[o])); st = b.get("steps", P[o]["steps"]); cyc = sum(q[1] for q in st)
        if b.get("blind"): show(f"{nm}：肯开包，还正看不见她（第三回起）", f"一轮 {cyc:.1f} 秒，看不见 {b['blind']}", drive(names, x, stall(o, x, 400, b["blind"], cyc, cower)))
    # 顶罐子的放下一只，咚一声
    po = P["jar_seller"]["porter"]; loop = po["put"] + po["rest"] + po["put"] + po["put"] + 2 * 30 / 40
    show("顶罐子的放下一只（咚）", f"约 {loop:.0f} 秒一回", drive(WEST, 6974, lambda i: need(loop * (((i * 7) % 40) + 1) / 40, 1.6)(i)))
    def thud(i):
        s = {"t": loop * ((i * 7) % 40) / 40, "k": 0.}
        def fn(now, still, hv):
            s["k"] = 1.6 if still else max(s["k"] - DT, 0)
            if not still and s["k"] <= 0: s["t"] = (s["t"] + DT) % loop
            return s["t"] < 1. and not soon(now, 6974, 400) and not still
        return fn
    show("卖罐子的：等咚那一声，灯又没在来", f"约 {loop:.0f} 秒一回", drive(WEST, 6974, thud))
    # 罐子摊、布摊当着她的面开张。西街那只早上趴在 7368 的窝里睡，窝整个进了画面才醒，3 秒以后从 7300 往西飞
    S = J("shift.json")["shows"]
    def opening(px, sec, wake):
        """wake = 开张以后几秒它起飞；INF = 一直睡"""
        h = Hush(); t = w = 0.; d = ALL["西街的飞碟"]
        while t < sec:
            w += DT; now = [(d,) + where(d, w - wake)] if w >= wake else []
            if not h.step(now, px)[0]: t += DT
        return w
    for nm, x in (("罐子摊", 6974), ("布摊", 7304)):
        sec = float(S[nm]["开"]["len"])
        print(f"早上{nm}开张：没停过 {sec:.1f}；从西边来，它还睡着 {opening(x, sec, 1e9):.1f}；刚把它看醒 {opening(x, sec, 3.):.1f}")
        def make(i, k=sec):
            s = {"t": -1.}
            def fn(now, still, hv):
                if s["t"] < 0:
                    if hv > 0: return False
                    s["t"] = 0.
                if not still: s["t"] += DT
                return s["t"] >= k
            return fn
        print("   它早就在飞了：", pct(drive(WEST, x, make, most=600.)))
    # 改法：罐子摊开张跟着他自己缩不缩停（灯来 330、过去 130，加睁眼 0.7），顶罐子的只在灯来 130、过去 60 才停（缓 0.5）
    def near(sec, x, a, b, tail):
        def make(i):
            s = {"t": 0., "k": 0.}
            def fn(now, still, hv):
                on = any(-a < (X - x) * w < b for _, X, w, _ in now); s["k"] = tail if on else max(s["k"] - DT, 0)
                if not on and s["k"] <= 0: s["t"] += DT
                return s["t"] >= sec
            return fn
        return make
    print("改以后，罐子摊开张：", pct(drive(WEST, 6974, near(float(S["罐子摊"]["开"]["len"]), 6974, 330, 130, .7))))
    print("改以后，顶罐子的放下一只：", pct(drive(WEST, 6974, lambda i: near(loop * (((i * 7) % 40) + 1) / 40, 6900, 130, 60, .5)(i))))
    # 领鹅：她一直在鹅前头三十来步，鹅一秒 40；两处啄，她走近了 1.2 秒就跟
    def goose(names, pace=40.):
        out = []; f, T = track(names)
        for i in range(40):
            h = Hush(); t = T * i / 40; x = 8206.; w = 0.; hold = 1.; done = set()
            while x < 8780 and w < 300:
                now = f(t); still, _ = h.step(now, x + 40); t += DT; w += DT
                if still: continue
                if hold > 0: hold -= DT; continue
                x += pace * DT
                for q in (8336., 8652.):
                    if x >= q and q not in done: done.add(q); hold = 1.2 + .4
            out.append(w)
        return out
    show("把鹅领回菜摊", "%.0f 秒" % (574 / 40 + 1 + 3.2), goose(EASTD + GRAIN))
