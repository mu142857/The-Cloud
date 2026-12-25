#!/usr/bin/env python3
"""头一回玩的人第 15 到 40 分钟，每一分钟在哪、动手几秒、包里有什么。给 ../十五到四十分钟.md 用。
接着 前十五分钟_核.py 的两条走法往下走。路照 路.py 量（光跑 150，乘 1.6），走法和每件事几秒是排的、估的，没人试过。
另外查三样：连着只在走路的；连着考同一件事的；每打通一处，那一头当时在不在画面里、她来没来过、离她认得的地方几秒。
  python3 -B 十五到四十_核.py [--改]      --改 = 照稿子里建议的改法再走一遍（钻洞的人第二天早上顺路偷一回罐子摊，那一条不是改游戏，是换个走法）"""
import heapq, sys
from 路 import E, G, N, SHUT, go, late
from 前十五分钟_核 import BEAN, H2, JAR
from 头回玩_核 import DOWN, EAST
from 从头再走_核 import DAY, FIRE, POT, rob, F, G as GJ, H, J, K, T, S3, S4, X1, X2, X3, X4, Q1, Q2, Q4, LY, LK, LD, Y
SLOW = 1.6; FIX = "--改" in sys.argv
PART = ["早上", "晌午", "下午", "傍晚"]; LEAST, TURN = DAY["最少几分钟"] * 60, DAY["变多久"]
# 一步 = (在哪, 干什么, 几秒, 动没动手, 打通了什么, 考什么, 包里多了少了什么)
def s(at, what, sec, busy=1, flag="", test="", bag=""): return (at, what, sec, busy, flag, test, bag)
def old(x, test="", bag=""): return (*x[:5], test, bag)
EYE, LAMP, BLINK, HAT, ROAR, BACK = "盯着摊主，挑他看不见的几秒", "躲来回扫的灯", "等它闭眼", "弄出动静把他引开", "等那口吼声", "跟在滑子背后"

TAG = {"排队": ("躲在罐子里", "把手"), "灯钩牛": (LAMP, ""), "布包": ("绕绳再拽", ""), "阿瓢": ("躲在罐子里", "把手"), "大秤摔下来": ("", "-把手"), "偷糖": (HAT, "糖"), "两个摊子": (EYE, "罐子 布"), "东街的飞碟": (LAMP, ""),
 "冲回去": ("抢水退那几秒", ""), "老鼠": (ROAR, ""), "第二只": (ROAR, "铜珠子"), "等吼声放": (ROAR, ""), "稀泥": ("", "稀泥"), "再推": ("等它吸气", "-稀泥"), "套住它": ("听它的声音，站住", ""), "撞出来": (EYE, "干粮"), "只坯": ("手稳", "罐子"), "给缸婆": ("", "-罐子 陶片×2"), "豆子": ("", "")}
def tag(x):
    for k, (t, b) in TAG.items():
        if k in x[1] and x[3]: return old(x, t, b)
    return old(x)
CELLAR = s("sand_ji_x5/菜窖左", "墙洞里伸出一只手，递一颗铜珠子", 15, bag="铜珠子")
WELL = s("sand_ji_x2/窖水路口", "井里在吼，后门咚咚跳，拔门闩", 25, flag="ji_cellar_open")
SACK = s(S4 + "粮行门口", "骑粮袋上房，看粮行街的飞碟睁眼闭眼", 45, test=BLINK)
CANAL = [s(X1 + "下西口", "跟着音乐盒跑到渠尾，捞起来", 40, bag="音乐盒"), s(X1 + "短井脚", "渠尾涨水，一块一块赶回去", 55, test="抢水退那几秒"), s(X1 + "短井脚", "梯子只到一半，推推看", 8),
 s(X2 + "旧渠西头", "老鼠、头一只小耳朵", 45, test=ROAR), s(X3 + "旧渠东头", "过第二只，拔接头，吐出一颗铜珠子", 40, test=ROAR, bag="铜珠子"), s(Q2 + "深井口", "推开桌子，底下就是刚才那口井", 25, flag="well_lid"),
 s(X1 + "灯洞", "短井上头，等吼声放梯子", 25 - 8 * FIX, flag="short_well", test="" if FIX else ROAR)]
GATE = s(Q1 + "上西口", "拔草喂牛，小门开了，外头是车马店", 20, flag="stable_door")
MUD = [s(X1 + "灯洞", "绳姨在拉绳子，拽过一袋稀泥", 30, bag="稀泥"), s(Q4 + "塌井西沿", "看大喝水的吸、停、吼", 30), s(Q4 + "塌井西沿", "推泥袋，早了喷回来，再推，它崩了", 45, flag="pump_gone", test="等它吸气", bag="-稀泥")]
NET = [s(Q4 + "塌井西沿", "上头两只小耳朵，拔接头，看大喝水的", 60, test=ROAR), s(Q4 + "塌井西沿", "抢滤网，三回，它崩了", 75, flag="pump_gone", test="等它停")]
EAR = [s(LY + "水帘台梯脚", "出洞是大沟；大耳朵吹她下来，推缸套住它", 150, flag="ear_gone", test="听它的声音，站住"), s(LY + "沟底梯口", "把沟底的梯子放下去", 10, flag="gully_ladder")]
TREE = [s(LY + "吊床里头", "吊床边上掉葡萄皮，钻到树后头，两姐妹", 20)] if FIX else []
BRIDGE = TREE + [s(LK + "葱家门口", "葱爷喊别放", 8, 0), s(LK + "吊桥西头", "跟在滑子背后过葡萄桥，再等上头那只，打结", 75, flag="top_knot", test=BACK), s(LK + ("吊桥西头" if FIX else "葱家门口"), "叫葱爷放绳，桥通了", 20, flag="top_bridge")] + ([s(LK + "吊桥东头", "从新放下来的桥上走过去", 0, 0)] if FIX else [])
LIFT, BED = s(LD + "码头东头", "坐吊篮下集市", 25), s(S3 + "赶集客栈里", "睡一觉", 15, flag="睡")
LIDS = s(Y + "坡顶", "坡顶给烟堵了：推罐子堵门洞，自己变罐子顶住", 75, flag="yao_lid_gone", test="挨着它变罐子")
fire = lambda: s(F + "飞船", "往火盆里倒", 25, flag="烧", bag="-")
R = lambda k: s(*rob(k)[:4], test=EYE, bag={"罐": "罐子 盐", "布": "布 陶片", "菜": "菜 瓜干"}[k])
EASTW = [tag(x) for x in [JAR] + EAST[:4] + [BEAN] + EAST[4:]]
FINDER = EASTW + [SACK, R("菜"), CELLAR, WELL] + CANAL + [GATE, fire()] + MUD + EAR + BRIDGE + [LIFT, BED]
HOME = [WELL, s(X1 + "下西口", "跟着音乐盒跑到渠尾，捞起来", 40, bag="音乐盒"), fire(), POT_ := s(H + "拉坯铺门口", "再拉一只坯", 50, test="手稳", bag="罐子")] + CANAL[1:]      # 改了以后：偷完听见井里吼，揣着东西走后门回家
THIEF = EASTW + [SACK, R("菜"), R("罐")] + (HOME if FIX else [LIDS, fire(), POT_, s(K + "活板二", "回来再偷卖布的，布底下露着眼睛", 50, test=EYE, bag="布"), CELLAR, WELL] + CANAL) + [GATE, fire()] + MUD + EAR + BRIDGE + [LIFT, BED]
HOLE = [tag(x) for x in DOWN[:-1]] + BRIDGE + [LIFT, s("sand_ji_x3/药铺门口", "桥墩红门，爬进罐子铺", 30), s(X4 + "茶馆二楼梯口", "听说书的，变一下身，他指她", 25), s(K + "糖铺门口", "碰帽子偷糖", 50, test=HAT, bag="糖"),
 s(K + "活板二", "偷卖布的", 50, test=EYE, bag="布 陶片"), s(J + "活板一", "从背后解闸绳，绕了三道，大秤摔下来", 45, flag="ji_scale_gone", test="挑盘子空的那几秒"), s(J + "车棚梯顶", "掀筐，鹅啄一口", 20),
 s("sand_ji_x2/窖水路口", "下到井底，拔门闩，就是早先推不动的那扇门", 25, flag="ji_cellar_open"), s(X1 + "下西口", "跟着音乐盒走到渠尾，捞起来（没有浪了）", 25, bag="音乐盒"), fire(), POT_, s(Y + "凉了的窑后门口", *LIDS[1:4], flag=LIDS[4], test=LIDS[5]), s(T + "坑里洞口", "抽断木头，土滑开", 25, flag="old_tunnel"), s(GJ + "沟西沿", "看飞碟的灯钩牛；自己被抓一回", 45, test=LAMP),
 s(GJ + "沟东沿", "钻桥底过去，板子立着，过不去", 15), s(GJ + "沟底", "绕绳、拽布包，没绕紧重来", 100, flag="gj_drone_down", test="绕绳再拽"), BED, s(S3 + "鼓楼梯顶", "第二天：咚伯要一碗热面", 15), s("sand_ji_x3/下货台上", "粮包蹭破了角，捡一包干粮", 4, bag="干粮"), *([R("罐")] if FIX else []), s(J + "活板一", "碗滚下活板洞，跟下去捡", 8, bag="陶碗"), s(X1 + "短井脚", "渠边等鱼干转到跟前，捞起来", 10, bag="鱼干"), s(H + "面铺门口", "拿罐子换一碗热面", 12, bag="-罐子 热面"), s(S3 + "鼓楼梯顶", "一路端着面，给咚伯（路上会凉、会洒）", 40, bag="-热面 欠一回鼓")]
def way(a, b, have):
    """最快的那条路经过哪些点"""
    d, q, up = {a: 0.}, [(0., a)], {}
    while q:
        c, n = heapq.heappop(q)
        if c > d[n]: continue
        if n == b: break
        for m, w, t in E.get(n, []):
            k = SHUT.get((n, m)) or SHUT.get((m, n))
            if t and t not in have or k and k not in have or late(n, m, have): continue
            if c + w < d.get(m, 1e9): d[m] = c + w; up[m] = n; heapq.heappush(q, (d[m], m))
    out = [b]
    while out[-1] != a: out.append(up[out[-1]])
    return out[::-1]
mm = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
def walk(name, plan, frm=15, to=40):
    t, here, have, bag, seen, rows, opened = 0., H2[0][0], set(), [], set(), [], []
    step, base, ok, big, stop, turns = 0, 0., 1e9, 0, None, []
    for at, what, sec, busy, flag, test, got in [tag(x) for x in H2] + plan:
        if at not in go(here, have, SHUT): sys.exit(f"{name}：{here} 走不到 {at}（{what}），有 {sorted(have)}")
        path = way(here, at, have); seen |= set(path); d = go(here, have, SHUT)[at] * SLOW; rows.append((t, d, 0, "路上", "", list(bag), at)); t += d
        while step < big and t >= max(base + LEAST, ok): step += 1; turns.append(max(base + LEAST, ok)); base = turns[-1] + TURN
        wait = 0.
        if flag == "睡" and step < 3: wait = max(0, base + LEAST * (3 - step) + TURN * (2 - step) - t) if big >= 3 else 0; what += f"（要等天黑 {wait:.0f} 秒；进客栈会一口气补到傍晚）" if wait else ""
        for g in got.split():
            if g == "-": bag = [b for b in bag if b in ("音乐盒", "铜珠子")]
            elif g[0] == "-": bag = [b for i, b in enumerate(bag) if b != g[1:] or g[1:] in bag[:i]]
            else: bag.append(g)
        rows.append((t, sec, busy, what, test, list(bag), at)); t += sec
        if flag and flag not in ("烧", "睡"):
            ends = [k for k, v in SHUT.items() if v == flag]; before = set(have); have |= {flag}
            d0, d1 = go(at, before, SHUT), go(at, have, SHUT); far = max((x for k in ends for x in k), key=lambda k: abs(N[k][0] - N[at][0]) + abs(N[k][1] - N[at][1]), default=at)
            known = min(((v * SLOW, k) for k, v in go(far, before, SHUT).items() if k in seen), default=(None, ""))      # 从那一头，不走这个新口子，到最近一个她来过的地方
            up = go(far, before, SHUT).get(at); opened.append((t, flag, at, far, far in seen, known, (up or 0) * SLOW, go(far, have, SHUT).get(at, 0) * SLOW, len(d1) - len(d0)))
        if flag in ("ji_scale_gone", "pump_gone", "ear_gone"): big += 1; ok = t + 10
        here = at; seen.add(at)
        if flag == "睡": stop = t; 
    print(f"\n{name}" + (f"（{mm(stop)} 睡下）" if stop else ""))
    empty = []; day = lambda x: "第二天" if stop and x >= stop - 30 else PART[sum(x >= q for q in turns)]
    for k in range(frm, min(to, int(t // 60) + (t % 60 > 30))):
        a, b = k * 60, k * 60 + 60; hand = sum(max(0, min(b, x + n) - max(a, x)) for x, n, y, *_ in rows if y); empty.append(hand)
        what = "；".join(f"{r[6].split('/')[1]} {r[3]}" for r in rows if r[3] != "路上" and r[0] < b and r[0] + max(r[1], 1) > a); has = [r[5] for r in rows if r[0] < b][-1]
        print(f"  {k} 分 {day(a)} 动手 {hand:2.0f}{' ←' if hand < 20 else '  '} {what or '只在走路'}  ｜包：{' '.join(has) or '空'}")
    print("  连着没动手超过 40 秒：", end=""); last = None; gap = []
    for x, n, y, w, *_ in rows:
        if y:
            if last is not None and x - last > 40 and x > frm * 60 and last < to * 60: gap.append(f"{mm(last)} 起 {x - last:.0f} 秒，到「{w}」")
            last = x + n
    print("；".join(gap) or "没有", f"｜连着两分钟动手都不到 20 秒：{[f'{frm+i}、{frm+i+1}' for i in range(len(empty)-1) if empty[i] < 20 and empty[i+1] < 20] or '没有'}")
    ts = [(r[0], r[4], r[3]) for r in rows if r[4]]; print("  连着考同一件事："); i = 0
    while i < len(ts):
        j = i
        while j + 1 < len(ts) and ts[j + 1][1] == ts[i][1]: j += 1
        if j > i and ts[j][0] > frm * 60 and ts[i][0] < to * 60: print(f"    {mm(ts[i][0])}～{mm(ts[j][0])} {j - i + 1} 回「{ts[i][1]}」：" + " → ".join(x[2].split("，")[0] for x in ts[i:j + 1]))
        i = j + 1
    print("  打通的地方：")
    for x, flag, at, far, been, known, d0, d1, more in opened:
        if not frm * 60 <= x < to * 60: continue
        q = next((g for g in G["actions"] if g["flag"] == flag and "of" not in g), {}); dx, dy = N[far][0] - N[at][0], N[far][1] - N[at][1]; look = q.get("look")
        if flag == "well_lid" and FIX: look = [2940, -1430]
        if flag == "hatch" and FIX: look = [6656, 420]
        sees = abs(N[far][0] - look[0]) <= 240 and abs(N[far][1] - look[1]) <= 135 if look else -200 <= dx <= 280 and -203 <= dy <= 67
        print(f"    {mm(x)} {flag:<15} 那一头 {far.split('/')[1]}（右 {dx:.0f}，下 {dy:.0f}）{'镜头会过去' if look else '镜头不动'}，{'看得见' if sees else '看不见'}；{'来过' if been else '没来过，离认得的 ' + (f'{known[0]:.0f} 秒（{known[1].split("/")[1]}）' if known[0] is not None else '……接不上')}；从那头回来 {f'{d0:.0f}' if d0 else '走不到'} → {d1:.0f} 秒" + (f"；新走得到 {more} 处" if more > 0 else ""))
if __name__ == "__main__":
    walk("往东，然后找路", FINDER); walk("往东，然后偷", THIEF); walk("钻黑门洞", HOLE)
