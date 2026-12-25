#!/usr/bin/env python3
"""打通以后的回头路，给 ../回头路.md 用。路照现在的地图量（路.py，光跑 150 一秒），乘 1.6。
一、三种人每打通一处，那一刻从最远的地方回飞船几秒，打通以前几秒。
二、全打通以后，拿掉一处，要紧的地方两两之间有多少对要多走 4 秒以上；一对都没有 = 通了等于没通。
三、三种人打通以后，后面的路里又用上几回。
  python3 -B 回头路_核.py"""
import contextlib, io, sys
from 路 import N, SHUT, LATER, go
with contextlib.redirect_stdout(io.StringIO()): from 从头再走_核 import THIEF, BUYER, ROAM, SLOW, near
SHIP = "sand_zhenxi/飞船"
NAME = {"goods_stairs": "大台阶的坯", "rope_ladder": "镇口绳梯", "old_tunnel": "旧土洞", "stable_door": "车马店小门", "short_well": "短井梯子", "well_lid": "深井盖子", "wet_wall": "坑壁湿墙", "wet_ladder": "坑壁梯子",
 "gj_drone_down": "赶集路飞碟", "ji_scale_gone": "大秤", "ji_cellar_open": "水窖后门", "hatch": "桥面活板", "goods_lift": "卡住的粮包", "pump_gone": "大喝水的", "lg_sluice": "渠头水闸", "ear_gone": "大耳朵", "gully_ladder": "沟底梯子",
 "top_bridge": "沟口吊桥", "yao_lid_gone": "坡顶飞碟"}
ALL = set(NAME)
S = {"飞船": SHIP, "拉坯铺": "sand_huaishu/拉坯铺门口", "面铺": "sand_huaishu/面铺门口", "粮水铺": "sand_huaishu/粮水铺门口", "小职员": "sand_huaishu/大台阶顶", "缸婆": near(196, 400), "坡顶": "sand_yaopo/坡顶", "土坑": "sand_tukeng/坑底", "瓜棚": "sand_tukeng/瓜棚右",
 "赶集路": "sand_ganji/歇脚石左", "水铺": "sand_ji_s1/水铺梯脚", "糖铺": "sand_ji_s2/糖铺门口", "布摊": "sand_ji_s2/活板二", "罐子摊": "sand_ji_s2/糖铺梯脚", "鼓楼": "sand_ji_s3/鼓楼梯顶", "客栈": "sand_ji_s3/赶集客栈里", "菜铺": "sand_ji_s4/菜铺门口", "茶馆": "sand_ji_x4/茶馆二楼左",
 "老瘪的棚": "sand_ji_x3/老瘪的棚里", "药铺": "sand_ji_x3/药铺门口", "剃头摊": "sand_ji_x1/剃头摊西", "挂铺一": "sand_ji_x1/挂铺一上", "写信的": "sand_ji_x2/写信的门口", "菜窖": "sand_ji_x5/菜窖左", "集市井底": "sand_ji_x2/井底", "渠尾": "sand_qu_x1/渠尾", "淘渠人家": "sand_qu_x2/淘家门口", "绳姨": "sand_qu_x1/灯洞",
 "大缸茶铺": "sand_qu_s2/大缸门口", "歇脚屋": "sand_qu_s3/歇脚屋门口", "塌井": "sand_qu_s4/塌井西沿", "渠头": "sand_qu_x4/渠头", "水帘台": "sand_lg_yao/水帘台左", "姥姥家": "sand_lg_yao/姥姥家门口", "姐妹家": "sand_lg_yao/两姐妹家门口", "葱家": "sand_lg_kou/葱家门口", "东沟口": "sand_lg_kou/东沟口", "西沟口": "sand_lg_kou/西沟口", "沟底": "sand_lg_di/沟底", "码头": "sand_lg_di/码头东头"}
miss = [k for k, v in S.items() if v not in N]; assert not miss, miss
WHO = {v: k for k, v in S.items()}
def back(have):
    """每个从飞船去得了的地方，回飞船几秒"""
    out = go(SHIP, have, SHUT); far = {}
    for k, v in S.items():
        if v in out: far[k] = go(v, have, SHUT).get(SHIP, float('inf')) * SLOW
    return far
def walk(name, plan):
    print("\n" + name); have = set(); old = back(have); top = max(old, key=old.get); print(f"  落地：去得了 {len(old)} 处，最远 {top} {old[top]:.0f} 秒")
    for at, what, sec, busy, flag, got, see in plan:
        if flag not in NAME and flag not in {"top_knot"}: continue
        was = go(at, have, SHUT).get(SHIP, 1e9 / SLOW) * SLOW; have.add(flag); now = back(have); top = max(now, key=now.get); here = go(at, have, SHUT).get(SHIP, float('inf')) * SLOW
        new = [k for k in now if k not in old]; less = sorted(((old[k] - now[k], k) for k in now if k in old and old[k] - now[k] > 4), reverse=True)
        print(f"  {NAME.get(flag, flag):<6} 这儿回飞船 {was:3.0f} → {here:3.0f}；最远 {top} {now[top]:.0f}；新去得了 {'、'.join(new) or '没有'}；变近 {'、'.join(f'{k} {old[k]:.0f}→{now[k]:.0f}' for _, k in less[:5]) or '没有'}")
        old = now
# 《回头路.md》第三节放的东西：叫什么、放哪、几斤（账本里的重量）。睡过一觉才有，每天早上一样
PUT = {"掉的干粮": ("sand_ji_x3/下货台左", "ration"), "滚下去的碗": ("sand_ji_x1/挂铺一上", "clay_bowl"), "缸掌柜的裂罐": ("sand_qu_s2/大缸门口", "jar"), "冲上来的鱼干": ("sand_qu_x1/短井脚", "dried_fish"),
 "瓜干": ("sand_tukeng/瓜棚右", "melon_strip"), "吹下来的布": ("sand_zhenxi/绳梯脚", "cloth"), "掉的袜子": ("sand_lg_yao/根台左", "odd_sock"), "掉的菜": ("sand_lg_kou/西沟口", "greens")}
assert all(v[0] in N for v in PUT.values())
def lap(plan):
    """买的人第三天傍晚倒完那回（火 15）以后，换成睡一觉、照这一圈走回来，中间只拉一只坯"""
    from 从头再走_核 import s, POT, FIRE
    cut = [i for i, x in enumerate(plan) if x[4] == "烧"][2] + 1; sleep = next(x for x in plan[cut:] if x[4] == "睡")
    pick = lambda k: s(PUT[k][0], "捡：" + k, 6, got=PUT[k][1], see=1)
    return plan[:cut] + [sleep, pick("掉的干粮"), s("sand_ji_s1/活板一", "碰到碗，它滚进活板洞", 3), pick("滚下去的碗"), s(PUT["冲上来的鱼干"][0], "鱼干在回水里转，等它转到渠边，捡", 11, got="dried_fish", see=1), pick("缸掌柜的裂罐"), POT, FIRE(1)]
def used(plan):
    """打通以后，后面每一段路，少了它要多走 1 秒以上的算用上了一回。清了机器才进得去的那一片，每回进出都算"""
    have, here, n, legs = set(), plan[0][0], {}, 0
    for at, what, sec, busy, flag, got, see in plan:
        t = go(here, have, SHUT).get(at); legs += here != at
        for f in have & ALL:
            if here != at and go(here, have - {f}, SHUT).get(at, 1e9) - t > 1: n[f] = n.get(f, 0) + 1
        here = at; have.add(flag)
    return n, {f for f in have if f in ALL}, legs
if __name__ == "__main__":
    print("打通以后又用上几回（不算打通那一下）")
    for nm, p in (("偷的", THIEF), ("买的", BUYER), ("瞎逛的", ROAM), ("买的，最后一圈换掉", lap(BUYER))):
        n, got, legs = used(p); print(f"  {nm}（{legs} 段路）：" + "、".join(f"{NAME[f]} {n.get(f, 0)}" for f in NAME if f in got))
    print("\n最多能省几秒（全图哪两点都算）")
    G0 = {a: go(a, ALL | {"top_knot"}, SHUT) for a in N}
    for f in NAME:
        best = (0, "", "")
        for a in N:
            c = go(a, (ALL | {"top_knot"}) - {f}, SHUT)
            best = max([best] + [((c[b] - d) * SLOW, a, b) for b, d in G0[a].items() if b in c])
        print(f"  {NAME[f]:<6} {best[0]:.0f} 秒：{best[1]} → {best[2]}")
    print()
    for n, p in (("偷的", THIEF), ("买的", BUYER), ("瞎逛的", ROAM)): walk(n, p)
    full = {k: go(v, ALL | {"top_knot"}, SHUT) for k, v in S.items()}; print("\n全打通：回飞船"); print("  " + "、".join(f"{k} {full[k][SHIP]*SLOW:.0f}" for k in sorted(S, key=lambda k: -full[k][SHIP])))
    print("\n全打通以后拿掉一处（两两之间一共 %d 对）" % (len(S) * (len(S) - 1) // 2))
    for f in NAME:
        cut = {k: go(v, (ALL | {"top_knot"}) - {f}, SHUT) for k, v in S.items()}; hit = []
        for i, a in enumerate(S):
            for b in list(S)[i + 1:]:
                more = (cut[a].get(S[b], 1e9) - full[a][S[b]]) * SLOW
                if more > 4: hit.append((more, a, b))
        hit.sort(reverse=True); ship = [f"{a if b == '飞船' else b} +{m:.0f}" for m, a, b in hit if "飞船" in (a, b)]
        print(f"  {NAME[f]:<6} {len(hit):>3} 对；最多 {'去不了' if hit and hit[0][0] > 1e6 else f'{hit[0][0]:.0f} 秒' if hit else '-'}；连着飞船的 {len(ship)}：{'、'.join(ship[:5])}；例 {'、'.join(f'{a}–{b} +{m:.0f}' for m, a, b in hit[:4])}")
    W = {"布": PUT["吹下来的布"][0], "瓜干": PUT["瓜干"][0], "袜子": PUT["掉的袜子"][0], "菜": PUT["掉的菜"][0], "碗": PUT["滚下去的碗"][0], "干粮": PUT["掉的干粮"][0], "裂罐": PUT["缸掌柜的裂罐"][0], "鱼干": PUT["冲上来的鱼干"][0], "漂姐": "sand_zhenxi/绳梯顶", "风筝": near(7862, -2912), "水窖后门": "sand_qu_x1/窖水路口", "活板": "sand_ji_s1/活板一", **S}
    print("\n每样东西，从他本来就在的地方去拿、拿了去下一处：几秒，少了哪条打通的路要多走几秒")
    for a, b, no in (("布", "漂姐", ()), ("布", "小职员", ()), ("瓜干", "绳姨", ("wet_wall", "wet_ladder")), ("瓜干", "绳姨", ()), ("鱼干", "裂罐", ()), ("水窖后门", "裂罐", ()), ("淘渠人家", "裂罐", ()), ("裂罐", "飞船", ()), ("糖铺", "碗", ()), ("客栈", "碗", ()), ("鼓楼", "干粮", ()), ("客栈", "干粮", ()), ("码头", "袜子", ()), ("客栈", "袜子", ()), ("袜子", "风筝", ()), ("风筝", "菜", ())):
        A = (ALL | {"top_knot"}) - set(no); t = go(W[a], A, SHUT)[W[b]] * SLOW; more = {NAME[f]: go(W[a], A - {f}, SHUT).get(W[b], 1e9) * SLOW - t for f in A & ALL}
        print(f"  {a} → {b}{'（湿墙没开）' if no else ''} {t:.0f} 秒；" + ("、".join(f"{k} {'去不了' if v > 1e6 else f'+{v:.0f}'}" for k, v in more.items() if v > 1) or "一条都没用上"))
    from 从头再走_核 import run
    out = io.StringIO()
    with contextlib.redirect_stdout(out): run("买的，最后一圈换掉", lap(BUYER))
    t = out.getvalue().splitlines(); print("\n买的，最后一圈换掉"); print("\n".join(x for x in t if x[2:7].strip()[:2].isdigit() and int(x.split(":")[0]) >= 48)); print("\n".join(x for x in t if "烧满；" in x or " 起 " in x))
