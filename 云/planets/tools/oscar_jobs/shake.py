"""抖勺：一段演给人看的手法。手停着的时候经理说话，抖得越狠掉得越快，剩得越少越难掉。"""
from .canteen import *
SAY = [(6, "多了。"), (3, "还多。"), (1, "行，这块切一半。")]


def hand():
    """返回 script(t, 勺)。看着剩几块决定抖多狠、什么时候停。"""
    st = dict(n=0, wait=.9, on=0., ph=0., said="", amp=0.)
    def f(t, s):
        dt = 1 / 30
        if st["wait"] > 0:
            st["wait"] -= dt; st["amp"] *= .5
            if st["wait"] <= 0: st["on"], st["ph"], st["said"] = 0., 0., "" if st["n"] < 3 else st["said"]
            return None if st["n"] > 3 and st["wait"] <= 0 else st["amp"] * math.sin(st["ph"])
        st["on"] += dt; full = (20, 25, 27)[st["n"]] + 5.0 * max(0, st["on"] - 1.4); st["amp"] += (full - st["amp"]) * .14; st["ph"] += 2 * math.pi * (1.75, 1.9, 2.0)[st["n"]] * dt
        if s.left() <= SAY[st["n"]][0]: st["said"] = SAY[st["n"]][1]; st["n"] += 1; st["wait"] = 1.35 if st["n"] < 3 else 2.2; st["n"] += st["n"] == 3
        return st["amp"] * math.sin(st["ph"])
    return f, st


def film(seed=3):
    f, st = hand(); says = []
    def g(t, s): v = f(t, s); says.append(st["said"]); return v
    return L.play(g, seed), says


def mood_of(left): return min(4, (9 - left) * .5)
