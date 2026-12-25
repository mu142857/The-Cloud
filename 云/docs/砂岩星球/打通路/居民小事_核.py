#!/usr/bin/env python3
"""六位居民的小事一局里最多多出几斤。给共用笔记夹 交活_光站着的居民 用。假人、路过的算法用 居民路过_核.py。
往多了算：只要那个时段从他跟前走过一次，就当她做成了。只读。python3 -B 居民小事_核.py"""
import contextlib, io
from pathlib import Path
src = Path(__file__).with_name("居民路过_核.py").read_text().split("RES = [r")[0]
buf = io.StringIO()
with contextlib.redirect_stdout(buf): exec(compile(src, str(Path(__file__).with_name("居民路过_核.py")), "exec"))
#      谁            哪几段            几斤  一局最多几回，0 = 天天
GIVE = {"erkeng": (("noon", "afternoon"), 2, 2), "niu_duanjiao": (("morning", "noon"), 2, 1), "dakeng": (("afternoon", "evening"), 0, 0), "cowman": (("morning", "noon"), 1, 0), "healer": (("afternoon",), 1, 0)}
KG = {k: v["weight"] for k, v in ((v["name"]["zh"], v) for v in json.loads((R / "data/economy.json").read_text())["items"].values())}
def passed(r, pts):
    o = AT[r["area"]]; xs = [r["at"], r.get("from", r["at"]), r.get("to", r["at"])]; x0, x1, y = min(xs) + o[0] - 80, max(xs) + o[0] + 80, r["y"] + o[1]
    if r.get("house"): return x0 - 120 <= pts[-1][0] <= x1 + 120 and abs(pts[-1][1] - y) <= 40
    for a, b in zip(pts, pts[1:]):
        lo, hi = max(min(a[0], b[0]), x0), min(max(a[0], b[0]), x1)
        if lo > hi: continue
        yy = a[1] if a[0] == b[0] else a[1] + (b[1] - a[1]) * ((lo + hi) / 2 - a[0]) / (b[0] - a[0])
        if (min(a[1], b[1]) - 40 <= y <= max(a[1], b[1]) + 40) if a[0] == b[0] else abs(yy - y) <= 40: return True
    return False
for zh, who, plan in (("往东", "甲", M_.B.FINDER), ("偷", "乙", M_.B.THIEF), ("钻洞", "丙", M_.B.HOLE[:next(i for i, x in enumerate(M_.B.HOLE) if x[4] == "睡") + 1])):
    s = S(); M_.first40(s, plan); M_.live(s, who); days = {k: set() for k in GIVE}
    for t, slept, have, done, part, way in s.log:
        f = flags(slept, have, done); pts = [L.N[k] for k in way]
        for r in W["residents"]:
            k = r["who"][5:]
            if k not in GIVE or part not in GIVE[k][0] or part not in r.get("when", ORDER): continue
            if "if" in r and r["if"] not in f or "unless" in r and r["unless"] in f: continue
            if passed(r, pts): days[k].add(slept)
    n = {k: min(GIVE[k][2], len(d)) if GIVE[k][2] else len(d) for k, d in days.items()}
    more = sum(GIVE[k][1] * v for k, v in n.items()); had = sum(M_.ZH.get(k, 1) * v for k, v in s.got.items())
    print(f"{zh}：90 分钟睡了 {s.slept} 觉；各做成几回 {n}；多 {more} 斤，原来拿到 {had} 斤，多 {more / had:.1%}；一局烧了 {s.fire} 斤；火盆满在 {s.full / 60:.0f} 分")
