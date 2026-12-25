#!/usr/bin/env python3
"""她一局里从每位居民跟前走过几回。给共用笔记夹 交活_光站着的居民 用。假人、走法全用 四十到九十_核.py 的三种人（往东、专门偷、钻洞），90 分钟。
人站在哪、哪段在、带什么 if / unless，照 cloud_steam/data/world.json。走过 = 路线从他左右 80 像素、上下 40 像素以内过一次；在屋里的，要她正好停在那一家才算。
只读。python3 -B 居民路过_核.py"""
import contextlib, io, json, sys, collections
A = sys.argv[:]; sys.argv = [A[0], "--收", "--挪"]
with contextlib.redirect_stdout(io.StringIO()):
    import importlib.util as U
    from pathlib import Path
    q = U.spec_from_file_location("m", Path(__file__).with_name("四十到九十_核.py")); M_ = U.module_from_spec(q); q.loader.exec_module(M_)
import 路 as L
R = L.STEAM; W = json.loads((R / "data/world.json").read_text())["planets"]["sand"]; DAY = json.loads((R / "data/day.json").read_text())
AT = {b["id"]: b["at"] for b in L.M["blocks"] + L.L["blocks"]}
PART = {"早上": "morning", "晌午": "noon", "下午": "afternoon", "傍晚": "evening"}; ORDER = list(PART.values())
class S(M_.S):
    log = None
    def __init__(s): s.log = []; super().__init__()
    def __setattr__(s, k, v):
        if k == "here" and "here" in s.__dict__ and s.here != v:
            try: s.log.append((s.t, s.slept, set(s.have), dict(s.done), PART[s.part] if s.slept else ORDER[min(s.big, 3)], M_.B.way(s.here, v, s.have)))
            except Exception: pass
        object.__setattr__(s, k, v)
def flags(slept, have, done):
    f = set(have); odd = slept >= 2 and slept % 2 == 0
    if slept: f.add("slept_once")
    if "铃给缸婆" in done: f.add("gang_bell_given")
    if "盒子给糖嫂" in done: f.add("tangsao_box")
    if "小职员丢了章" in done: f.add("clerk_asked")
    if "骑粮袋" in done: f.add("sack_rode")
    if "大个的干粮" in done: f.add("robbed_dage")
    if "pump_gone" in f and slept: f.add("tao_told")
    f |= {k for k, n in DAY["隔天"].items() if odd and (not n or n in f)}
    f |= {k for k, v in DAY["攒着"].items() if k[0] != "_" and slept + 1 >= v[0] and (v[1] in f or v[1] == "pots" and "拉坯" in done)}
    return f
RES = [r for r in W["residents"] + W["patrols"]]
cnt = collections.defaultdict(lambda: [0, 0, 0]); names = collections.defaultdict(set); every = collections.Counter()
for i, (who, plan) in enumerate((("甲", M_.B.FINDER), ("乙", M_.B.THIEF), ("丙", M_.B.HOLE[:next(i for i, x in enumerate(M_.B.HOLE) if x[4] == "睡") + 1]))):
    s = S(); M_.first40(s, plan); M_.live(s, who)
    for t, slept, have, done, part, way in s.log:
        f = flags(slept, have, done); hit = set(); pts = [L.N[k] for k in way]
        for r in RES:
            if part not in r.get("when", ORDER): continue
            if "if" in r and not all(x in f for x in ([r["if"]] if isinstance(r["if"], str) else r["if"])): continue
            if "unless" in r and any(x in f for x in ([r["unless"]] if isinstance(r["unless"], str) else r["unless"])): continue
            o = AT[r["area"]]; xs = [r["at"], r.get("from", r["at"]), r.get("to", r["at"])]; x0, x1, y = min(xs) + o[0] - 80, max(xs) + o[0] + 80, r["y"] + o[1]
            if r.get("house"): ok = x0 - 120 <= pts[-1][0] <= x1 + 120 and abs(pts[-1][1] - y) <= 40
            else:
                ok = False
                for a, b in zip(pts, pts[1:]):
                    lo, hi = max(min(a[0], b[0]), x0), min(max(a[0], b[0]), x1)
                    if lo > hi: continue
                    yy = a[1] if a[0] == b[0] else a[1] + (b[1] - a[1]) * ((lo + hi) / 2 - a[0]) / (b[0] - a[0])
                    if (min(a[1], b[1]) - 40 <= y <= max(a[1], b[1]) + 40) if a[0] == b[0] else abs(yy - y) <= 40: ok = True; break
            if ok: hit.add(r["who"])
        for w in hit: cnt[w][i] += 1
for r in RES: names[r["who"]].add(r.get("name", "")); cnt[r["who"]]
for w, c in sorted(cnt.items(), key=lambda z: -sum(z[1])): print(f"{sum(c):4d}  往东{c[0]:3d} 偷{c[1]:3d} 钻洞{c[2]:3d}  {w[5:]:14s}{'/'.join(sorted(names[w]))}")
