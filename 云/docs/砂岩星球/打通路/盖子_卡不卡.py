#!/usr/bin/env python3
"""坡顶烟囱上那只飞碟打开以后：不管按什么次序打通、人这会儿站在哪，走不走得到坡顶（哪一边都行）把它清掉；老窑井底通旧渠的近路会不会让人提前到了不该到的地方。
跟 打通路_核.py 不一样的地方：那份只从飞船出发，这份记着人打通上一处时站在哪，烟一堵回不了飞船的也算。python3 -B 盖子_卡不卡.py"""
import sys
from pathlib import Path
sys.argv = [sys.argv[0], "--游戏", "--盖子"]; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
src = (H / "打通路_核.py").read_text(); exec(src[:src.index("seen, todo, ways")].replace("__file__", repr(str(H / "打通路_核.py"))))
AFTER, FLAG = LID; spot = lambda k: min(crowd[k]); at = {frozenset(): reach(HOME, frozenset())}; layer = [frozenset()]; n = act = far = 0; far_from, dead, early = {}, [], {}
memo = {}
def r(k, s):
    if (k, s) not in memo: memo[k, s] = reach(k, s)
    return memo[k, s]
road = {frozenset(c) for c in (("sand_yaopo/老窑井脚", "sand_qu_x2/旧渠西头"),)}; RT = {(team[a], team[b]) for c in road for a, b in (tuple(c), tuple(c)[::-1])}
def noroad(k, have):
    have = have | {"没烟"}; seen, q = {k}, [k]
    while q:
        i = q.pop()
        for m, need in W[i]:
            if m not in seen and need <= have and not ((i, m) in RT and FLAG in need): seen.add(m); q.append(m)
    return seen
while layer:
    nxt = {}
    for s in layer:
        n += 1; P = at[s]
        if AFTER in s and FLAG not in s:
            act += 1
            for k in P:
                if KEY[FLAG] & r(k, s): continue
                far += 1; more = [x for x in ALL - s if KEY[x] & r(k, s) and can(x, s)]; far_from.setdefault(spot(k), (len(s), sorted(s), [name[x] for x in more]))
                if not more: dead.append((spot(k), sorted(s)))
        if FLAG in s:
            for k in {HOME} | KEY[FLAG]:
                for m in reach(k, s) - noroad(k, s): early.setdefault(spot(m), set()).add(s)
        for x in ALL - s:
            if not can(x, s): continue
            K = KEY[x] & P
            if not K: continue
            t = s | {x}; Q = set(reach(HOME, t))                       # 读档从飞船开始
            for k in K: Q |= reach(k, t)
            nxt.setdefault(t, set()).update(Q)
    memo.clear(); at = nxt; layer = list(nxt)
print(f"局面 {n} 种，其中飞碟堵着的 {act} 种")
print("人站的地方走不到坡顶哪一边的：", "没有" if not far_from else f"{far} 回"); [print("  ", a, c, "｜那儿还能打通：", "、".join(m) or "什么都没有") for a, (_, c, m) in far_from.items()]
print("彻底卡死的：", len(dead), dead[:3])
print("只有靠近路才到得了的地方：", "没有" if not early else ""); [print("  ", a, len(v), "种局面，最少打通了：", "、".join(name[x] for x in min(v, key=lambda q: (len(q), sorted(q))))) for a, v in early.items()]
