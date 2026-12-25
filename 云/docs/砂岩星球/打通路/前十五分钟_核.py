#!/usr/bin/env python3
"""头一回玩的人前十五分钟，每一分钟站在哪、动手几秒、光走路几秒。给 ../前十五分钟.md 用。
路照 路.py 量，走法和秒数用 头回玩_核.py 的，加上后来做好的：火盆、塌石、鞭叔和驼叔开口、矮烟囱里的豆子。都是估的，没人试过。
  python3 -B 前十五分钟_核.py"""
import io, contextlib
from 头回玩_核 import run, HEAD, EAST, DOWN, F, H, Y
H2 = [(F + "飞船", "落地，火盆蹦一颗火星，烤一下", 14, 1, ""), (F + "西边", "往左走到头，推塌石", 5, 1, ""), HEAD[2], HEAD[3],
 (F + "车马店口", "鞭叔：集市往东。桥头要排队。", 3, 0, "")] + HEAD[4:11] + [(H + "大台阶顶", "驼叔：赶集路桥上那只飞碟，见包就钩。", 3, 0, "")] + HEAD[11:]
JAR = (H + "缸婆家门口", "包里有罐子，按 E 给缸婆，换两串陶片", 12, 1, "")
BEAN = (Y + "凉了的窑后门口", "矮烟囱里传出掂陶片的声音，钻进去，豆子", 20, 1, "")
def minutes(name, walk, start=None):
    buf = io.StringIO()
    t0, here, have = start or (0., None, ())
    with contextlib.redirect_stdout(buf): end = run(name, walk, t0, here, have)
    import re
    rows = []
    for l in buf.getvalue().splitlines():
        m = re.match(r"\s*(\d+):(\d+)\s+路上\s+(\d+)\s+(\S+?)（.*?）\s+(.*)，(\d+) 秒$", l)
        if m: rows.append((int(m[1]) * 60 + int(m[2]), m[4], m[5], int(m[6]), [x[3] for x in walk if x[1] == m[5]][0]))
    print("\n" + name)
    for k in range(int(t0 // 60), min(15, int(end[0] // 60) + 1)):
        a, b = max(k * 60, t0), k * 60 + 60
        hand = sum(max(0, min(b, s + d) - max(a, s)) for s, _, _, d, busy in rows if busy)
        what = "；".join(f"{at} {w}" for s, at, w, d, _ in rows if s < b and s + max(d, 1) > a)
        print(f"  {k:>2} 分  动手 {hand:2.0f} / {b - a:.0f} 秒{'　←' if hand < 20 else '　 '} {what}")
    return end
if __name__ == "__main__":
    at = minutes("头五分钟", H2)
    minutes("往东，钻了烟囱", [JAR] + EAST[:4] + [BEAN] + EAST[4:], at)
    minutes("往东，没理缸婆，也没听见豆子", EAST, at)
    minutes("钻黑门洞", DOWN, at)
