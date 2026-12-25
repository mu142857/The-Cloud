#!/usr/bin/env python3
"""第一次玩的人头二十分钟：两条走法，一站一站算赶路几秒，挑出太久没事做的地方。python3 -B 打通路/头二十分钟_核.py
路和堵着的地方读游戏里现在的（路.py）。赶路照跑 150 算，再乘 SLOW：第一次来的人会停下来看，这个倍数和每件事做几秒都是估的，没有人试过。
只算「要动手的」：躲、按、推、偷、换。路过看见的人和风景不算，另外列。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 路 import LATER, SHUT, go
LATER.clear()      # 这一稿比坡顶那只飞碟早，路上没算它；带它的走法看 从头再走_核.py
SLOW, MOST = 1.6, 40
# 走到哪一点｜做什么｜大约几秒｜做完多了哪个 flag
EAST = [("sand_zhenxi/飞船", "出飞船", 0, ""),
 ("sand_zhenxi/车马店口", "看见店嫂和牛（飞碟要等大秤清了才来）", 5, ""),
 ("sand_huaishu/大台阶脚", "看见坯堵着大台阶", 5, ""),
 ("sand_huaishu/大台阶顶", "从屋顶绕上来，抽楔子，坯滑下去", 15, "goods_stairs"),
 ("sand_huaishu/粮水铺门口", "粮水铺：趁大个弯腰摸缸，拿干粮", 40, ""),
 ("sand_yaopo/凉了的窑门口", "钻凉了的窑", 5, ""),
 ("sand_tukeng/坑里洞口", "土坑里抽断木头，土滑开", 20, "old_tunnel"),
 ("sand_ganji/沟底", "赶集路的飞碟：看它钩牛，绕紧绳子，躲桥底下拽，捡罐子", 110, "gj_drone_down"),
 ("sand_ji_s1/水铺梯脚", "看大秤过秤，拿罐子换水嘴把手", 75, ""),
 ("sand_ji_s1/水铺檐右", "上屋顶装把手、拧开，大秤摔下来", 25, "ji_scale_gone"),
 ("sand_ji_s1/活板一", "掀活板，桥上桥下通了", 10, "hatch"),
 ("sand_ji_s2/糖铺门口", "躲西街的飞碟", 25, ""),
 ("sand_ji_s2/活板二", "卖罐子的、卖布的：看准了偷，或者买", 80, ""),
 ("sand_ji_s3/鼓楼踏脚", "爬鼓楼，躲东街的飞碟", 40, ""),
 ("sand_ji_x3/下货台上", "拉绳结，粮包落下来", 10, "goods_lift"),
 ("sand_ji_s4/粮行门口", "骑粮袋，躲粮行街的飞碟，偷一把菜", 90, ""),
 ("sand_ji_x2/窖水路口", "下水井，拔门闩，出来是自己镇子底下", 15, "ji_cellar_open"),
 ("sand_zhenxi/飞船", "回到飞船", 0, "")]
DOWN = [("sand_zhenxi/飞船", "出飞船", 0, ""),
 ("sand_zhenxi/车马店口", "看见店嫂和牛（飞碟要等大秤清了才来）", 5, ""),
 ("sand_zhenxi/绳梯脚", "看见头顶一卷绳梯", 5, ""),
 ("sand_qu_x1/短井脚", "看见梯子只到一半", 5, ""),
 ("sand_qu_x2/深井脚", "底下那只小耳朵：趁吼声跑", 35, ""),
 ("sand_qu_x3/旧渠东头", "上面那只小耳朵：趁吼声跑", 25, ""),
 ("sand_qu_s2/深井口", "推开桌子，井盖开了；绳姨坐在泥袋上，拿不走", 30, "well_lid"),
 ("sand_qu_s4/塌井西沿", "看大喝水的喘气，抢滤网", 60, "pump_gone"),
 ("sand_lg_yao/水帘台梯脚", "出洞看见凉沟；被大耳朵吹下来，推缸，等它套住", 120, "ear_gone"),
 ("sand_lg_yao/沟底梯口", "把沟底的梯子放下去", 10, "gully_ladder"),
 ("sand_lg_kou/葱家门口", "叫葱爷放桥", 15, "top_bridge"),
 ("sand_lg_kou/吊桥西头", "葡萄桥：跟在滑子背后", 30, ""),
 ("sand_lg_di/码头东头", "坐吊篮下去", 25, ""),
 ("sand_ji_s1/桥头岔", "从背后松闸绳，大秤摔下来", 15, "ji_scale_gone"),
 ("sand_ji_x2/窖水路口", "下水井，拔门闩，出来是自己镇子底下", 15, "ji_cellar_open"),
 ("sand_ganji/沟底", "赶集路的飞碟：看它钩牛，绕紧绳子，躲桥底下拽", 110, "gj_drone_down"),
 ("sand_tukeng/坑里洞口", "土坑里抽断木头，土滑开", 20, "old_tunnel"),
 ("sand_huaishu/大台阶顶", "抽楔子，坯滑下去", 15, "goods_stairs"),
 ("sand_zhenxi/飞船", "回到飞船", 0, "")]
for name, walk in (("往东走", EAST), ("往地下走", DOWN)):
    t, have, here, idle, long = 0., set(), walk[0][0], 0., []; last = here
    print(f"\n{name}")
    for at, what, sec, flag in walk:
        d = go(here, have, SHUT).get(at)
        if d is None: sys.exit(f"{here} 走不到 {at}，前面打通了 {have}")
        d *= SLOW; t += d; idle += d
        print(f"  {int(t // 60):>2} 分 {int(t % 60):02d} 秒｜路上 {d:3.0f} 秒｜{at.split('/')[1]}｜{what}（约 {sec} 秒）" + ("　← 太久没事做" if idle > MOST else ""))
        if idle > MOST: long.append(f"{last.split('/')[1]} → {at.split('/')[1]} {idle:.0f} 秒")
        if what.startswith("看见"): idle += sec                                # 只是看见，手上没事，接着算
        else: idle, last = 0., at
        t += sec; here = at; have |= {flag} - {""}
    print(f"  一共约 {t / 60:.0f} 分钟；超过 {MOST} 秒没事做的：", "；".join(long) or "没有")

# 全打通要多久：游戏里现在每一处都打通再回飞船，下一处总挑最近的。只算打通这些要做的事，偷、换、躲街上的飞碟、看风景都不算
from itertools import permutations
from 路 import G, D
BIG = {"ji_scale_gone": "大秤", "pump_gone": "大喝水的", "ear_gone": "大耳朵"}
press = {}
for g in G["actions"]: press.setdefault(g["flag"], []).append(g["at"])
press |= {D["door"]["flag"]: [D["door"]["open_from"]], "gj_drone_down": ["sand_ganji/沟底"], "stable_door": ["sand_qu_s1/上西口"], "ji_scale_gone": [D["tap"]["roof"]["at"], D["brake"]["at"]], "pump_gone": ["sand_qu_s4/塌井西沿"], "ear_gone": ["sand_lg_yao/水帘台梯脚"]}
SEC = {"goods_stairs": 15, "old_tunnel": 20, "ji_cellar_open": 15, "gj_drone_down": 110, "stable_door": 30, "pump_gone": 60, "ear_gone": 120, "ji_scale_gone": 100, "top_bridge": 15, "top_knot": 20}      # 没写的算 10 秒；大秤从背后松闸绳 15 秒
EARS = 60                                                                 # 头一回下暗渠，两只小耳朵
print("\n全打通（只算打通要做的）")
for order in permutations(BIG):
    here, have, t, run, todo = EAST[0][0], set(), float(EARS), 0., list(order)
    left = set(press)
    while left:
        a = go(here, have, SHUT)
        can = [(a[x], f, x) for f in left if f not in BIG or f == todo[0] for x in press[f] if x in a and not (f == "top_bridge" and "top_knot" not in have and "top_knot" in press)]
        if not can: break
        d, f, x = min(can); run += d; t += d * SLOW + (15 if f == "ji_scale_gone" and x == D["brake"]["at"] else SEC.get(f, 10)); have.add(f); left.remove(f); here = x
        if f in BIG: todo.pop(0)
    name = " → ".join(BIG[f] for f in order)
    if left: print(f"  {name}：走不成，{BIG[todo[0]]}这时候还走不到"); continue
    d = go(here, have, SHUT)[EAST[0][0]]; print(f"  {name}：约 {(t + d * SLOW) / 60:.0f} 分钟，光跑 {run + d:.0f} 秒")
