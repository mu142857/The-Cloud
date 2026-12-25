#!/usr/bin/env python3
"""核「哪里堵着、怎么打通」：python3 -B 打通路/打通路_核.py（一分钟以内，不开 Godot）。
不带参数核的是稿子（打通路.json，十六处全算上）；带 --游戏 核的是游戏里现在真有的：堵哪条路、站在哪按都从 cloud_steam 的 data/maps/sand_locks.json 和 data/drone.json 读，还没做的那几处算没堵。
查：堵着的时候确实少走路或者走不到；每一处都打得开；走到哪一步都回得了飞船、都还有事可做（不会卡死）；先后有几种；同一种堵法别超过三次。"""
import collections, json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
from 路 import N, E, G, D, M, L, STEAM, SHUT, LATER, go
MOST = .4                                                                  # 一处都没打通就走得到的，超过这么多算没堵严。作者定的：不许随便走通全图
B = json.loads((H / "打通路.json").read_text()); LK = B["locks"]; SHIP = B["ship"]; GAME = "--游戏" in sys.argv
shut, press = {}, {}                                                       # 游戏里：flag → 堵住的路（路.py 从 sand_locks.json、后门和几堵墙算出来的）、站在哪能打通
for c, f in SHUT.items():
    if frozenset(c) not in {frozenset(q) for q in shut.get(f, [])}: shut.setdefault(f, []).append(list(c))
for g in G["actions"]: press.setdefault(g["flag"], []).append(g["at"])
door, sc = D["door"], D["scale"]; press[door["flag"]] = [door["open_from"]]; press[sc["flag"]] = [D["tap"]["roof"]["at"], D["brake"]["at"]]
for l in LK:                                                               # 墙是大机器自己立的，没写站在哪按，照稿子
    if l["id"] in shut and l["id"] not in press: press[l["id"]] = l["open_from"]
READY = {"lg_sluice"}                                                      # 凉沟早就做好的一处，条件写在 sand_lg.json 和 lianggou.gd 里
bad = []
for l in LK:                                                               # 游戏和稿子对一对
    if l["id"] not in shut: continue
    # 两头焊在一起的同一点（旧土洞东）不用堵，稿子里算一条
    same = lambda c: abs(N[c[0]][0] - N[c[1]][0]) <= 12 and abs(N[c[0]][1] - N[c[1]][1]) <= 4
    wreck = lambda c: "残骸" in c[0] + c[1]                                # 倒了以后才有的，不算堵
    if {frozenset(c) for c in l["cut"] if not same(c)} != {frozenset(c) for c in shut[l["id"]] if not wreck(c)} or not set(press[l["id"]]) <= set(l["open_from"]): bad.append(f"{l['name']}：游戏里堵的路或者按的地方和稿子不一样")
if GAME:
    LK = [l | ({"cut": shut[l["id"]], "open_from": press[l["id"]]} if l["id"] in shut else {}) for l in LK if l["id"] in shut or l["id"] in READY]
    print("游戏里现在有的：", "、".join(l["name"] for l in LK)); print("还没做、现在不堵的：", "、".join(l["name"] for l in B["locks"] if l["id"] not in {q["id"] for q in LK} and l["id"] != "wet_wall"), "；湿印子那条路加上了，等能打开它的那个阀门")
LID = next(iter(LATER.values()), None)                                      # 坡顶那只飞碟：(清了哪台才来, 它自己的标记)。开关关着就没有，加 --盖子 当它开着
if LID: LK = LK + [{"id": LID[1], "no": 17, "name": "坡顶的飞碟", "kind": "堵烟", "cut": [], "open_from": ["sand_yaopo/凉了的窑后门口", "sand_yaopo/坡顶"], "pair": ["sand_yaopo/坡顶", "sand_qu_x2/旧渠西头"], "see": "sand_yaopo/坡顶"}]      # 门洞两边各有一只罐子，哪边都清得掉
can = lambda x, have: not LID or x != LID[1] or LID[0] in have             # 它还没来，就没得清
ALL = frozenset(l["id"] for l in LK)
CUT = {tuple(c): l["id"] for l in LK for c in l["cut"]}; name = {l["id"]: l["name"] for l in LK}
for l in LK:
    for n in l["open_from"] + l["pair"] + [x for c in l["cut"] for x in c]: assert n in N, n
    for a, b in l["cut"]: assert any(m == b for m, *_ in E[a]) or any(m == a for m, *_ in E[b]), (a, b)
# 不用打通什么就能来回走的点并成一团，后面只在团和团之间算，快很多
from collections import defaultdict
fr = {a: [m for m, w, t in E[a] if not t and not CUT.get((a, m)) and not CUT.get((m, a)) and (a, m) not in LATER and (m, a) not in LATER] for a in E}; bk = defaultdict(list)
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
        if team[a] != team[m]: W[team[a]].add((team[m], frozenset(x for x in (t, CUT.get((a, m)) or CUT.get((m, a)), "没烟" if (a, m) in LATER or (m, a) in LATER else "") if x)))
def reach(k, have):
    if LID and (LID[0] not in have or LID[1] in have): have = have | {"没烟"}
    s, q = {k}, [k]
    while q:
        for m, need in W[q.pop()]:
            if m not in s and need <= have: s.add(m); q.append(m)
    return s
HOME, KEY = team[SHIP], {l["id"]: {team[n] for n in l["open_from"]} for l in LK}
seen, todo, ways, stuck, oneway = {frozenset()}, [frozenset()], {}, [], set()
while todo:                                         # 每一种「已经打通了哪些」都查一遍
    s = todo.pop(); d = reach(HOME, s); left = ALL - s; nxt = [x for x in name if x in left and KEY[x] & d and can(x, s)]; ways[s] = nxt
    for k in d:                                     # 掉下去回不了飞船的地方：那儿得有别的事可做（打通一处就又多一条路）
        r = reach(k, s)
        if HOME in r: continue
        oneway.add(k)
        if not any(KEY[x] & r and can(x, s) for x in left): stuck.append((sorted(s), sorted(crowd[k])[:2]))
    if left and not nxt: stuck.append((sorted(s), "没事可做"))
    for x in nxt:
        if (t := s | {x}) not in seen: seen.add(t); todo.append(t)
full = go(SHIP, ALL, CUT); none = len(go(SHIP, set(), CUT)); print(f"五片一共 {len(N)} 个点；一处都没打通走得到 {none} 个（{100 * none // len(N)}%，不许超过 {MOST * 100:.0f}%），全打通走得到 {len(full)} 个"); bad += ["没堵严，一上来就走得到太多"] * (none > MOST * len(N))
print("有时候回不了头、得接着往前走的地方：", "、".join(min(crowd[k]).split("/")[1] for k in oneway) or "没有")
print(f"能出现的局面 {len(seen)} 种，卡死的 {len(stuck)} 种", *stuck[:3]); bad += ["会卡死"] * bool(stuck)
# 被警察送到片外、被飞碟放下来的地方：那时候已经打通了哪些，从那儿都得回得了飞船；回不了的，在那儿得有东西能打通，一路打通到能回去
AT = {b["id"]: b["at"] for b in M["blocks"] + L["blocks"]}; world = json.loads((STEAM / "data/world.json").read_text())["planets"]["sand"]["police"]["out"]
down = [(o["zone"] + "片外", AT[o["area"]][0] + o["at"], AT[o["area"]][1] + o["y"], "sand_ji_s1/桥头棚梯脚" if "集市" in o["zone"] else SHIP) for o in world]      # 最后一样 = 在哪一片给抓的
for k in json.loads((STEAM / "data/drones.json").read_text())["list"]:
    for q in k.get("stops", D["drone"]["stops"] if "赶集路" in k["id"] else []):
        x, y = q if isinstance(q, list) else (q, k.get("level", 405)); down.append((k["id"] + "放下", x, y, ""))
lost, slow = {}, {}
for n, x, y, where in down:
    spot = sorted((q for q in N if abs(N[q][1] - y) < 40), key=lambda q: abs(N[q][0] - x))[0]; there = team[where or spot]
    for s in seen:
        if there not in reach(HOME, s): continue
        have, first = set(s), []
        while HOME not in (r := reach(team[spot], frozenset(have))):
            more = [f for f in name if f not in have and KEY[f] & r and can(f, have)]
            if not more: lost[n, spot] = s; break
            have |= set(more); first += more
        if first and HOME in r: slow[n] = min(slow.get(n, first), first, key=len)
print(f"被抓以后放下的 {len(down)} 处，回不了飞船的：", "、".join(f"{a}（{b.split('/')[1]}）" for a, b in lost) or "没有"); bad += ["放下来回不去"] * bool(lost)
for n, f in slow.items(): print(f"  {n}：有时候得先打通 {'、'.join(name[x] for x in f)} 才回得去")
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
bosses(frozenset(), ()); print("三台大机器的先后：", "；".join("→".join(name[x] for x in o) for o in sorted(got))); bad += ["大机器只有一种先后"] * (len(got) < 2 and not GAME)
print("\n没打它之前、打了它以后（别的全通），pair 两头要走几秒；「第一次」= 走到能打通它的地方，最少得先打通哪些")
for l in LK:
    a, b = l["pair"]; d0 = go(a, ALL - {l["id"]}, CUT).get(b); d1 = go(a, ALL, CUT)[b]
    need = min((s for s in seen if l["id"] in ways[s]), key=len); gain = len(full) - len(go(SHIP, ALL - {l["id"]}, CUT))
    print(f"{l['no']:>2} {l['name']}：{'走不到' if d0 is None else f'{d0:.0f} 秒'} → {d1:.0f} 秒｜先要 {'、'.join(name[x] for x in need) or '什么都不用'}" + (f"｜不打通少 {gain} 个点" if gain else ""))
    if d0 is not None and d0 - d1 < 3: bad.append(l["name"] + "几乎不省路")
for b_ in boss:
    s = next(s for s in sorted(seen, key=len) if b_ in ways[s]); print(name[b_], "清掉的当下多走得到", len(go(SHIP, s | {b_}, CUT)) - len(go(SHIP, s, CUT)), "个点")
k = collections.Counter(l["kind"] for l in LK); print("\n堵法：", dict(k)); bad += ["一种堵法用太多"] * (max(k.values()) > 3)
print("\n撞见它的时候，走到能打通它的地方要几秒（先什么都没打通；走不到的，写最少先打通哪几处、打通以后几秒）")
for l in B["locks"]:
    if l["id"] not in name: continue
    d = go(l["see"], set(), CUT); at = [d[n] for n in l["open_from"] if n in d]; need = ()
    if not at:
        need = min((s for s in seen if l["id"] not in s and any(n in go(l["see"], s, CUT) for n in l["open_from"])), key=lambda s: (len(s), sorted(s)), default=()); d = go(l["see"], need, CUT); at = [d[n] for n in l["open_from"] if n in d]
    print(f"{l['no']:>2} {l['name']}：{min(at):.0f} 秒" + (f"，先要 {'、'.join(name[x] for x in need)}" if need else "") if at else f"{l['no']:>2} {l['name']}：走不到")
print("全部通过" if not bad else "没过：" + "、".join(bad)); sys.exit(bool(bad))
