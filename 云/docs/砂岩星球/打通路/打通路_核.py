#!/usr/bin/env python3
"""核「哪里堵着、怎么打通」：python3 -B 打通路/打通路_核.py（一分钟以内，不开 Godot）。
查：堵着的时候确实少走路或者走不到；每一处都打得开；走到哪一步都回得了飞船、都还有事可做（不会卡死）；先后有几种；同一种堵法别超过三次。"""
import collections, json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
from 路 import N, E, go
B = json.loads((H / "打通路.json").read_text()); LK = B["locks"]; SHIP = B["ship"]; ALL = frozenset(l["id"] for l in LK); bad = []
CUT = {tuple(c): l["id"] for l in LK for c in l["cut"]}; name = {l["id"]: l["name"] for l in LK}
for l in LK:
    for n in l["open_from"] + l["pair"] + [x for c in l["cut"] for x in c]: assert n in N, n
    for a, b in l["cut"]: assert any(m == b for m, *_ in E[a]) or any(m == a for m, *_ in E[b]), (a, b)
# 不用打通什么就能来回走的点并成一团，后面只在团和团之间算，快很多
from collections import defaultdict
fr = {a: [m for m, w, t in E[a] if not t and not CUT.get((a, m)) and not CUT.get((m, a))] for a in E}; bk = defaultdict(list)
for a in fr: [bk[m].append(a) for m in fr[a]]
def flood(s, g):
    seen, q = set(s), list(s)
    while q:
        for m in g.get(q.pop(), []):
            if m not in seen: seen.add(m); q.append(m)
    return seen
team, crowd = {}, []
for n in N:
    if n in team: continue
    c = flood([n], fr) & flood([n], bk)
    for x in c: team[x] = len(crowd)
    crowd.append(c)
W = defaultdict(set)
for a in E:
    for m, w, t in E[a]:
        if team[a] != team[m]: W[team[a]].add((team[m], frozenset(x for x in (t, CUT.get((a, m)) or CUT.get((m, a))) if x)))
def reach(k, have):
    s, q = {k}, [k]
    while q:
        for m, need in W[q.pop()]:
            if m not in s and need <= have: s.add(m); q.append(m)
    return s
HOME, KEY = team[SHIP], {l["id"]: {team[n] for n in l["open_from"]} for l in LK}
seen, todo, ways, stuck, oneway = {frozenset()}, [frozenset()], {}, [], set()
while todo:                                         # 每一种「已经打通了哪些」都查一遍
    s = todo.pop(); d = reach(HOME, s); left = ALL - s; nxt = [x for x in name if x in left and KEY[x] & d]; ways[s] = nxt
    for k in d:                                     # 掉下去回不了飞船的地方：那儿得有别的事可做（打通一处就又多一条路）
        r = reach(k, s)
        if HOME in r: continue
        oneway.add(k)
        if not any(KEY[x] & r for x in left): stuck.append((sorted(s), sorted(crowd[k])[:2]))
    if left and not nxt: stuck.append((sorted(s), "没事可做"))
    for x in nxt:
        if (t := s | {x}) not in seen: seen.add(t); todo.append(t)
full = go(SHIP, ALL, CUT); print(f"五片一共 {len(N)} 个点；一处都没打通走得到 {len(go(SHIP, set(), CUT))} 个，全打通走得到 {len(full)} 个")
print("有时候回不了头、得接着往前走的地方：", "、".join(min(crowd[k]).split("/")[1] for k in oneway) or "没有")
print(f"能出现的局面 {len(seen)} 种，卡死的 {len(stuck)} 种", *stuck[:3]); bad += ["会卡死"] * bool(stuck)
cnt = {}
def orders(s):
    if s == ALL: return 1
    if s not in cnt: cnt[s] = sum(orders(s | {x}) for x in ways[s])
    return cnt[s]
sys.setrecursionlimit(9999); print("先后的走法：", f"{orders(frozenset()):,}", "种；一开始就打得开的：", "、".join(name[x] for x in ways[frozenset()]))
boss = [l["id"] for l in LK if l.get("boss")]; got = set()
def bosses(s, o, memo=set()):
    if (s, o) in memo: return
    memo.add((s, o))
    if len(o) == len(boss): got.add(o); return
    for x in ways[s]: bosses(s | {x}, o + ((x,) if x in boss else ()))
bosses(frozenset(), ()); print("三台大机器的先后：", "；".join("→".join(name[x] for x in o) for o in sorted(got))); bad += ["大机器只有一种先后"] * (len(got) < 2)
print("\n没打它之前、打了它以后（别的全通），pair 两头要走几秒；「第一次」= 走到能打通它的地方，最少得先打通哪些")
for l in LK:
    a, b = l["pair"]; d0 = go(a, ALL - {l["id"]}, CUT).get(b); d1 = go(a, ALL, CUT)[b]
    need = min((s for s in seen if l["id"] in ways[s]), key=len); gain = len(full) - len(go(SHIP, ALL - {l["id"]}, CUT))
    print(f"{l['no']:>2} {l['name']}：{'走不到' if d0 is None else f'{d0:.0f} 秒'} → {d1:.0f} 秒｜先要 {'、'.join(name[x] for x in need) or '什么都不用'}" + (f"｜不打通少 {gain} 个点" if gain else ""))
    if d0 is not None and d0 - d1 < 3: bad.append(l["name"] + "几乎不省路")
for b_ in boss:
    s = next(s for s in sorted(seen, key=len) if b_ in ways[s]); print(name[b_], "清掉的当下多走得到", len(go(SHIP, s | {b_}, CUT)) - len(go(SHIP, s, CUT)), "个点")
k = collections.Counter(l["kind"] for l in LK); print("\n堵法：", dict(k)); bad += ["一种堵法用太多"] * (max(k.values()) > 3)
print("全部通过" if not bad else "没过：" + "、".join(bad)); sys.exit(bool(bad))
