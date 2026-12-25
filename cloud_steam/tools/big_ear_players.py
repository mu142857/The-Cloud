"""大耳朵：三种人各玩四百回，看多久过得去、被吹几回。  python3 -B tools/big_ear_players.py
数从 data/big_ear.json 读，规则照 scripts/big_ear.gd 抄了一份；改了那边这里也要改。只算横着走，不算跳。"""
import json, random
from pathlib import Path
R = Path(__file__).resolve().parent.parent
D = json.loads((R / "data/big_ear.json").read_text()); K = json.loads((R / "art/newlook/big_ear/件.json").read_text())["clips"]
N = {k: v["n"] for k, v in K.items()}; N["探"] = 41;      # 探身子：放到第 16 格，等 8 格，倒着收回去
DT = 1 / 60; V = D["vat"]
class Ear:
    def __init__(s, r): s.act = r.choice(["听_朝下", "转上去", "听_朝上", "转下来"]); s.t = r.uniform(0, N[s.act] * .1); s.turns = 0; s.loud = 0.; s.still = 0.; s.where = ""; s.hits = 0; s.ring = 0; s.angry = ""
    f = property(lambda s: int(s.t * 10 + .001))
    def play(s, n, i=0): s.act, s.t = n, i * .1
    def hears(s, w):
        if w == "home": return s.act == "听_朝上"
        return s.act in ("听_朝下", "听见_朝下", "探") or s.act == "转上去" and s.f < D["deaf"] or s.act == "转下来" and s.f >= D["back"]
    def other(s):
        if s.act == "听_朝下": s.play("听见_朝下"); s.loud = -D["loud"]
        elif s.act == "听见_朝下": s.play("探", 4 if 2 <= s.f < 10 else 0); s.loud = -D["loud"]; s.angry = ""
        elif s.act == "探" and s.ring >= V["ring"] and not s.angry: return True      # 第三声：下来了
    def roar(s, w):
        if s.act == "探":
            if not s.angry:
                s.angry = w
                if s.f < 24: s.t = (40 - min(s.f, 16)) * .1
            return
        i = 2 if s.act == "听见_朝下" and 1 <= s.f <= 8 else 0; s.where = w; s.loud = 0.; s.play("吼_" + {"ledge": "朝下", "pool": "水帘台", "home": "朝上"}[w], i)
    def tick(s, w, loud):
        """返回 这一帧她在听得见的地方、逃不掉了；下来扣缸了"""
        s.t += DT; got = False
        if s.act[:2] == "吼_": got = 6 <= s.f <= 18 and w == s.where
        elif loud and w and s.hears(w):
            s.still = 0.
            if not (s.act == "听见_朝下" and s.f < 3):
                s.loud += DT
                if s.loud >= D["loud"]:
                    if s.act in ("听见_朝下", "探") or w == "home" and s.loud >= 2 * D["loud"]: s.roar(w)
                    elif w != "home": s.loud = 0.; s.play("听见_朝下")
        else:
            s.still += DT
            if s.still >= D["calm"]: s.loud = min(s.loud, 0.)
        if s.f >= N[s.act]:
            a = s.act
            if a == "探" and s.angry: w_, s.angry, s.act = s.angry, "", "听_朝下"; s.roar(w_); return got, False
            if a in ("听_朝下", "听见_朝下") and s.ring >= V["ring"]: return got, True
            if a == "听_朝上": s.turns += 1
            s.play({"听_朝下": "转上去", "听见_朝下": "听_朝下", "探": "听_朝下", "转上去": "听_朝上", "转下来": "听_朝下", "吼_朝上": "转下来", "吼_朝下": "转上去", "吼_水帘台": "转上去"}.get(a) or ("听_朝上" if s.turns < D["up"] else "转下来"), 3 if a == "吼_朝上" else 0)
            if s.act == "听_朝上" and a == "转上去": s.turns = 0
        return got, False
place = lambda n, x: n if D[n][0] <= x <= D[n][2] else ""
def cross(n, a, b, kind, r):
    """从 a 走到 b。直走 / 停停走走 / 小心：它朝下听就站住等"""
    e = Ear(r); x = float(a); t = 0.; hold = 0.; hit = 0; go = 1; left = 0.
    while t < 180:
        t += DT
        if hold > 0: hold -= DT; e.tick("", False); continue
        w = place(n, x); move = True
        if kind == "停停走走":
            left -= DT
            if left <= 0: go = r.random() < .55; left = r.uniform(.15, .8)
            move = go
        elif kind == "小心": move = not e.hears(n) or not place(n, x + (30 if b > a else -30))
        if move: x += (150 if b > a else -150) * DT
        if (x - b) * (b - a) >= 0: return t, hit
        if e.tick(place(n, x), move)[0]: hit += 1; hold = .5 + D["fly"] + D["daze"]; x = float({"ledge": D["to"]["ledge"][0], "home": D["to"]["home"][0]}.get(n, max(x, min(x + D["push"], D["far"]))))
    return None, hit
def vat(kind, r):
    """推缸。满着推 / 空着乱推 / 空着挑它朝上的时候推"""
    e = Ear(r); x = float(V["x"]); full = kind == "满着推"; t = 0.; hold = 0.; hit = 0; beat = 0.; spill = V["spill"] if not full else 0.
    while t < 300:
        t += DT; beat += DT; spill = max(0., spill - DT); there = x <= V["under"] + 2
        if hold > 0: hold -= DT; e.tick("", False); continue
        if there and full: full = False; spill = V["spill"]
        go = not there and (kind != "空着挑时候推" or x <= D["pool"][0] or not e.hears("pool") and (e.act in ("转上去", "听_朝上") and e.turns == 0 or x < V["x"] - 1))
        if go: x -= (V["full"] if full else V["empty"]) * DT
        if beat >= V["every"]:
            beat = 0.
            if there and spill <= 0: e.ring += 1
            if there and spill <= 0 and e.other(): return t, hit
        got, down = e.tick(place("pool", x + V["beside"]) or ("pool" if x > D["pool"][0] else ""), go and not full and x > D["pool"][0])
        if down: return t, hit
        if got: hit += 1; hold = .5 + D["fly"] + D["daze"] + r.uniform(.2, .8); x = min(x + V["back"], V["max"])
    return None, hit
if __name__ == "__main__":
    def say(n, f):
        r = random.Random(7); L = [f(r) for _ in range(400)]; ok = sorted(q[0] for q in L if q[0]); h = sorted(q[1] for q in L)
        print(f"{n}：一半 {ok[len(ok) // 2]:.1f} 秒、九成 {ok[int(len(ok) * .9)]:.1f}；被吹一半 {h[200]} 回、最多 {h[-1]}；没成 {400 - len(ok)}")
    for n, a, b, 名 in (("ledge", 1010, 1130, "崖沿往东到梯子"), ("ledge", 1130, 1010, "梯子回洞口"), ("pool", 1310, 1220, "台阶到水帘"), ("pool", 1220, 1310, "水帘到台阶")):
        for k in ("直走", "停停走走", "小心"): say(f"{名} {k}", lambda r: cross(n, a, b, k, r))
    for k in ("满着推", "空着乱推", "空着挑时候推"): say("推缸 " + k, lambda r: vat(k, r))
