"""街上的路人站在哪、第几秒放第几格：照抄 scripts/crowd.gd 的 reset() 和 _now()，给拼图用（tools/town_map.py）。那边改了这里跟着改。
  python3 -B tools/crowd_spots.py    每段几个人、站着的两个人最近隔多远
people(part, gone)  gone = 大秤已经砸下来、路通了（big_scale.gd 的 AFTER），不写就是一开始的样子（BEFORE）"""
import json, re, sys
import feet_check
from pathlib import Path
import fresh
ROOT = Path(__file__).resolve().parent.parent
J = lambda f: json.loads((ROOT / f).read_text())
PARTS = ["morning", "noon", "afternoon", "evening"]
GD = (ROOT / "scripts/crowd.gd").read_text()
KNOT = json.loads(re.search(r"const KNOT := (\[.*?\]\])", GD)[1]); APART = float(re.search(r"const APART := ([\d.]+)", GD)[1]); WHO = int(re.search(r"const WHO := (\d+)", GD)[1])
KIN = json.loads(re.search(r"const KIN := (\[.*?\])", GD)[1])
OVER = {k: json.loads(re.search(r"const %s := (\{.*\})" % k, (ROOT / "scripts/big_scale.gd").read_text())[1]) for k in ("BEFORE", "AFTER")}
SCREEN = [float(v) for v in re.search(r"const SCREEN := Vector2\(([\d.]+), ([\d.]+)\)", GD).groups()]
SHUT = (ROOT / "art/newlook/tether/活板.png").exists() or "--活板" in sys.argv      # 赶集路的活板立着：人在桥西头排队（crowd.gd 的 _watch_gate）
BOOK = {}
S = [1]

def num(s):
    h = 7
    for b in s.encode(): h = (h * 31 + b) % 2147483647
    return max(h, 1)
def pick(n): n %= WHO - 1; return n + (n >= 7)              # 跳过 sand_crowd_08：那是顶姐
def apart(p, q):
    """_apart()"""
    return max((min(p["x0"], p["x1"]) - max(q["x0"], q["x1"])) / SCREEN[0], (min(q["x0"], q["x1"]) - max(p["x0"], p["x1"])) / SCREEN[0], abs(level_y(p["line"], p["x0"]) - level_y(q["line"], q["x0"])) / SCREEN[1])
NAMED = set()              # crowd.gd 的 _named：命令行写 --骑过粮袋 才算有名字的，现在集市里只有小果壳
def unlike(p, done):
    """_unlike()：一屏里不出现两个一样的，模样差不多的也算"""
    best, most = 0, -9.
    for i in range(WHO - 1):
        who = pick(p["who"] % (WHO - 1) + i * 7)
        if who in NAMED: continue
        far = far_of(who, p, done)
        if far > most: best, most = who, far
        if far >= 1: break
    return best
def far_of(who, p, all_):
    """_far()"""
    return min([9.] + [d - (q["who"] == who and d < 1) for q in all_ if q is not p and KIN[q["who"]] == KIN[who] for d in [apart(p, q)]])
def sort_out(all_):
    """_sort_out()、_trade()：还有像的两个同屏，换一换"""
    for _ in range(2):
        for p in all_:
            now_ = far_of(p["who"], p, all_)
            if not p["id"] or now_ >= 1: continue
            who = unlike(p, all_)
            if far_of(who, p, all_) > now_: p["who"] = who; continue
            was = p["who"]; most = now_; best = None
            for i in range(WHO - 1):
                who = pick(i)
                if who in NAMED or who == was: continue
                by = [q for q in all_ if q is not p and KIN[q["who"]] == KIN[who] and apart(p, q) < 1]
                if len(by) != 1 or not by[0]["id"]: continue
                q = by[0]; his = q["who"]; p["who"] = who; q["who"] = unlike(q, all_)
                far = min(far_of(q["who"], q, all_), far_of(who, p, all_))
                if far > most: most = far; best = (who, q, q["who"])
                q["who"] = his; p["who"] = was
                if most >= 1: break
            if best: p["who"] = best[0]; best[1]["who"] = best[2]
def die(): S[0] = S[0] * 48271 % 2147483647; return S[0] / 2147483647.0
def level_y(line, x):
    if x <= line[0][0]: return line[0][1]
    for p, q in zip(line, line[1:]):
        if x <= q[0]: return p[1] + (q[1] - p[1]) * ((x - p[0]) / max(q[0] - p[0], .001))
    return line[-1][1]

def busy(part, at):
    """_busy_spots()：警察、摊主、有名字的人、梯口、能按的地方"""
    P = J("data/world.json")["planets"]["sand"]; O = {b["id"]: b["at"] for b in fresh.blocks(True)}; out = []
    def spot(s, x, y, d):
        if s["area"] in O: out.append((O[s["area"]][0] + x - at[0], O[s["area"]][1] + y - at[1], d))
    for s in P["residents"]:
        if part in s.get("when", [part]): spot(s, s["at"], s["y"], 40.)
    for o in P["police"]["officers"]:
        for s in o["posts"]:
            if part in s["when"] and s["act"] != "walk": spot(s, s["at"], s["y"], 46.)
    for s in P["police"]["stalls"]: spot(s, s["stand"], s["y"], 26.)
    N = {}
    for b, o in O.items():
        try: w = fresh.walk(b, True)
        except FileNotFoundError: continue
        for k, v in w["nodes"].items(): N[b + "/" + k] = (o[0] + v[0] - at[0], o[1] + v[1] - at[1])
        for l in w["paths"]:
            if l.get("kind") == "ladder": out += [(*N[b + "/" + l[e]], 22.) for e in "ab"]
    for f in ("data/maps/sand_locks.json",):
        for a in J(f).get("actions", []):
            if a["at"] in N: out.append((N[a["at"]][0] + a.get("dx", 0), N[a["at"]][1], 22.))
    return out

def close(s, spec, at):
    """_close()：离集市很远的有名字的人，不占路人的脸"""
    o = {b["id"]: b["at"] for b in fresh.blocks(True)}.get(s["area"])
    if o is None: return False
    x, y = o[0] + s["at"] - at[0], o[1] + s["y"] - at[1]; one = dict(x0=x, x1=x + s.get("to", s["at"]) - s["at"], line=[[x, y]])
    return any(apart(one, dict(x0=f["a"], x1=f["b"], line=f["line"])) < 1 for f in spec["flow"])

def people(part, gone=False):
    spec = J("data/maps/sand_ji.json"); at = next(b["at"] for b in fresh.blocks(True) if b["id"] == spec["block"]); off = busy(part, at) + [((q[0] + q[1]) / 2, level_y(f["line"], (q[0] + q[1]) / 2), (q[1] - q[0]) / 2) for f in spec["flow"] for q in f.get("clear", [])]; mine, out, keep = [], [], []; over = OVER["AFTER" if gone else "BEFORE"]
    taken = lambda x, y: any(abs(q[0] - x) < q[2] and abs(q[1] - y) < 30 for q in off) or any(abs(q[0] - x) < APART and abs(q[1] - y) < 30 for q in mine)
    home = lambda x, y: next((h["id"] for h in spec["houses"] if h["x0"] - 12 < x < h["x1"] + 12 and abs(y - h["y"]) < 14), "")
    O = {b["id"]: b["at"] for b in fresh.blocks(True)}
    every = [dict(who=int(s["who"][-2:]) - 1, x0=x, x1=x, line=[[x, y]]) for s in J("data/world.json")["planets"]["sand"]["residents"] if "only" in s for x, y in [(O[s["area"]][0] + s["at"] - at[0], O[s["area"]][1] + s["y"] - at[1])]]
    for k in spec["keepers"]:
        no = num(k["shop"]); q = dict(who=no, x0=k["x"], x1=k["x"], line=[[k["x"], k["y"]]]); q["who"] = k["look"] - 1 if "look" in k else unlike(q, every); every.append(q)
        if part not in k["when"]: continue
        keep.append(dict(id="", who=q["who"], x0=k["x"], x1=k["x"], line=[[k["x"], k["y"]]], facing=int(k["facing"]), t0=float(no % 50), act="haggle", home=k.get("house", ""))); mine.append((k["x"], k["y"]))
    for n, f in enumerate(spec["flow"]):
        if SHUT and not gone and "gate" in f: f = f | f["gate"]
        lv = f["crowd"][part]
        if f["id"] in over: lv = over[f["id"]]["crowd"][PARTS.index(part)]; f = f | over[f["id"]]
        if not lv: continue
        S[0] = num(f"{f['id']}{part}{n}"); [die() for _ in range(3)]
        k = KNOT[lv]; x = f["a"] + die() * min(k[4] * .6, (f["b"] - f["a"]) * .4); owed = 0.
        def stroll(p, far):
            x = p["x0"] + far
            if p["x1"] != p["x0"] or abs(far) < APART or x < f["a"] or x > f["b"] or taken(x, level_y(f["line"], x)): return
            p["x1"] = x; mine.append((x, level_y(f["line"], x)))
        while x < f["b"]:
            many = k[0] + int(die() * (k[1] - k[0] + 1)); gap = k[4] + die() * (k[5] - k[4]); knot = []
            for i in range(many):
                while x < f["b"] and taken(x, level_y(f["line"], x)): x += 4.
                if x >= f["b"]: break
                who = int(die() * (WHO - 1))
                y = level_y(f["line"], x); right = die() < (.8 if f["way"] == "往右" else .75 if i * 2 < many else .25); t0 = die() * 60; die()
                knot.append(dict(id=f["id"], who=who, x0=x, x1=x, line=f["line"], facing=1 if right else -1, t0=t0, act="haggle" if die() < .45 else "idle", home=home(x, y))); mine.append((x, y)); x += k[2] + die() * (k[3] - k[2])
            if not knot: break
            out += knot
            if owed > 0: stroll(knot[0], -owed)
            owed = 0.; far = min(APART + die() * 154, gap - APART); to_right = die() < .5
            if f["way"] != "坐着" and die() < .9:
                if to_right: stroll(knot[-1], far)
                else: owed = far
            x = knot[-1]["x0"] + gap
        for gone_ in f.get("empty", {}).get(part, []): out = [p for p in out if not (p["id"] == f["id"] and p["line"] == f["line"] and abs(p["x0"] - gone_) < 10)]
        if "ahead" in f and f["b"] < f["ahead"]: out.append(dict(id=f["id"], who=num(f["id"]), x0=f["ahead"], x1=f["ahead"], line=f["line"], facing=1, t0=0., act="haggle", home=""))
    done = list(keep)
    if "--骑过粮袋" in sys.argv: NAMED.update(int(s["who"][-2:]) - 1 for s in J("data/world.json")["planets"]["sand"]["residents"] if "only" in s and part in s["when"] and close(s, spec, at))
    for p in out: p["who"] = unlike(p, done); done.append(p)
    sort_out(done); NAMED.clear()
    return out + keep

def book(who):
    n = f"sand_crowd_{who + 1:02d}"
    if n not in BOOK: BOOK[n] = J(f"art/patrol/{n}/{n}.json")
    return n, BOOK[n]
def now(p, clock):
    """_now()：(哪张图, 第几格, 朝哪, x, y)。x y 从 spec.block 的左上角算"""
    n, b = book(p["who"]); A = {k: v["frames"] for k, v in b["anims"].items()}; t = clock + p["t0"]; idle = A["idle"]
    if p["x0"] == p["x1"]:
        k = int(t / .1) % (len(idle) if p["act"] == "idle" else len(idle) * 2 + len(A["haggle"])); q = idle[k % len(idle)] if p["act"] == "idle" or k < len(idle) * 2 else A["haggle"][k - len(idle) * 2]
        return n, q, p["facing"], p["x0"], level_y(p["line"], p["x0"])
    W = len(A["walk"]); go = feet_check.stride(n, "walk", W, abs(p["x1"] - p["x0"]) / b["walk"]); rest = len(idle) * .1; turn = A.get("turn"); lap = go + rest + (len(turn) * .1 if turn else .5); d = 1 if p["x1"] > p["x0"] else -1; t %= lap * 2; back = t >= lap; t -= lap * back; a, z = (p["x1"], p["x0"]) if back else (p["x0"], p["x1"]); d = -d if back else d
    x = a + (z - a) * min(t / go, 1); u = t - go - rest
    q = A["walk"][feet_check.foot(n, "walk", W, t)] if t < go else idle[min(int((t - go) / .1), len(idle) - 1)] if u < 0 else turn[min(int(u / .1), len(turn) - 1)] if turn else idle[0]
    return n, q, -d if u >= .3 and not turn else d, x, level_y(p["line"], x)

if __name__ == "__main__":
    old = [0, 190, 91.2, 43.7, 28.5]; spec = J("data/maps/sand_ji.json")
    for gone in (False, True):
        for part in PARTS:
            P = people(part, gone); fl = [p for p in P if p["id"]]; ov = OVER["AFTER" if gone else "BEFORE"]; was = 0; near = 999
            for f in spec["flow"]:
                q = f | {k: v for k, v in ov.get(f["id"], {}).items() if k != "crowd"}; lv = ov[f["id"]]["crowd"][PARTS.index(part)] if f["id"] in ov else f["crowd"][part]; was += (q["b"] - q["a"]) / old[lv] if lv else 0
            st = [p for p in P if p["x0"] == p["x1"]]
            for i, p in enumerate(st):
                for q in st[:i]:
                    if abs(level_y(p["line"], p["x0"]) - level_y(q["line"], q["x0"])) < 30: near = min(near, abs(p["x0"] - q["x0"]))
            print("路通了" if gone else "秤立着", part, f"路人 {len(fl)}（原来约 {was:.0f}）走动 {sum(p['x0'] != p['x1'] for p in fl)} 守摊 {len(P) - len(fl)} 站着的最近隔 {near:.0f} 会一起进镜头的同样两个 {sum(p["who"] == q["who"] and apart(p, q) < 1 for i, p in enumerate(P) for q in P[:i])} 对，模样差不多的 {sum(KIN[p["who"]] == KIN[q["who"]] and apart(p, q) < 1 for i, p in enumerate(P) for q in P[:i])} 对")
