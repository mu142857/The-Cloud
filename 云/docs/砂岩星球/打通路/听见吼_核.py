#!/usr/bin/env python3
"""井里传上来的吼声：从街上走到井边、走到大喝水的跟前，一路几分贝，路上碰得上几声。给 ../偷的人往哪儿走.md 用。
路和钟照 路.py、ears.json；井那一段的响度是建议的，暗渠里那一段照 ears.gd 的 _sing() 抄。python3 -B 听见吼_核.py"""
import json, math
from pathlib import Path
from 路 import N, E, SHUT
import heapq
B = json.loads((Path(__file__).resolve().parents[4] / "cloud_steam/data/ears.json").read_text())["breath"]; LOOP = B["suck"] + B["stop"] + B["blow"]; ON = B["blow"]
WELL, LOUD, SOFT, FAR = (7490, 1192), -18, -34, 700                 # 井底，井底多响，最远多响，多远以外没有
HAVE = {"goods_stairs", "rope_ladder", "old_tunnel", "gj_drone_down", "ji_scale_gone", "hatch", "goods_lift", "ji_cellar_open"}
def way(s, t):
    d, q, p = {s: 0.}, [(0., s)], {}
    while q:
        c, n = heapq.heappop(q)
        for m, w, tag in E.get(n, []) if c <= d[n] else []:
            k = SHUT.get((n, m)) or SHUT.get((m, n))
            if (not tag or tag in HAVE) and (not k or k in HAVE) and c + w < d.get(m, 1e9): d[m] = c + w; p[m] = n; heapq.heappush(q, (d[m], m))
    r = [t]
    while r[-1] != s: r.append(p[r[-1]])
    return [(n, d[n] * 1.6) for n in r[::-1]]
def db(x, y):
    if y > 0:
        far = math.hypot(x - WELL[0], y - WELL[1])
        return None if far > FAR else LOUD + (SOFT - LOUD) * far / FAR
    s = lambda a, b, v: (lambda k: k * k * (3 - 2 * k))(min(max((v - a) / (b - a), 0), 1))
    much = (1 - s(-1040, -900, y)) * s(-1900, -1700, y); far = math.hypot(x - B["at"][0], y - B["at"][1])
    return -3 - 12 * min(far / 3600, 1) + 20 * math.log10(max(much, 1e-4))
for s in ("sand_ji_s2/糖铺梯脚", "sand_ji_s4/菜铺门口", "sand_ji_s3/赶集客栈里"):
    r = way(s, "sand_ji_x2/井底"); on = next(t for n, t in r if db(*N[n]) is not None); end = r[-1][1]
    print(f"{s[5:]} → 井底 {end:.0f} 秒，最后 {end - on:.0f} 秒听得见；走着就碰上一声的机会 {min((end - on + ON) / LOOP, 1):.0%}，没碰上最多再等 {max(LOOP - ON - (end - on), 0):.1f} 秒")
print("井底到大喝水的：", "，".join(f"{n.split('/')[1]} {t:.0f} 秒 {db(*N[n]):.0f} 分贝" for n, t in way("sand_ji_x2/井底", "sand_qu_s4/塌井西沿") if "接缝" not in n))
