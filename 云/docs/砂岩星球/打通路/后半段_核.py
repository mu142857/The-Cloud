#!/usr/bin/env python3
"""第 60 分钟以后。给 ../后半段.md 用。假人、走法、秒数全用 四十到九十_核.py 的（火盆烧满照旧收，小职员下午站集市西口，现在工程就是这样），这里只往单子里添东西：
  现在 = 工程里有的；点头 = 加上第 23 趟的四样东西、拉坯三只破罐子、大缸往东推；加件 = 再加这份稿子写的几件。
「新鲜事」= 头一回做的事，早上路边捡的不算；「动手的」= 里头手上要玩一下的，递一样东西、听一句话不算。几秒、想不想做都是估的，没人试过。
  python3 -B 后半段_核.py [--表] [--去=飞碟,湿菜,数罐子]"""
import contextlib, io, sys
A = sys.argv[:]; sys.argv = [A[0], "--收", "--挪"]
with contextlib.redirect_stdout(io.StringIO()):
    import importlib.util as U
    from pathlib import Path
    q = U.spec_from_file_location("m", Path(__file__).with_name("四十到九十_核.py")); M_ = U.module_from_spec(q); q.loader.exec_module(M_)
t, near, THINGS, S = M_.t, M_.near, M_.THINGS, M_.S
D, P, E, M = M_.D, M_.P, M_.E, M_.M
CUT = next((a[4:].split(",") for a in A if a.startswith("--去=")), [])
day = lambda s: s.slept + 1
OK = {
 "瓜干给卖罐子的": t(M_.K + "糖铺梯脚", 10, "居", lambda s: s.part != E, "瓜干", once=True),
 "木勺给店嫂": t({D: near(-810, 407), P: near(-792, 407), E: near(-810, 407)}, 12, "居", take="勺", once=True),
 "陶碗给小果壳": t({M: M_.S4 + "粮行门口", P: M_.S4 + "粮行门口"}, 10, "居", lambda s: "骑粮袋" in s.done, "陶碗", once=True),
 "腌菜给说书的": t({D: M_.X4 + "茶馆二楼梯口", P: M_.X4 + "茶馆二楼梯口"}, 12, "居", take="腌菜", once=True),
 "鱼干给漂姐": t(near(104, 180), 8, "居", take="鱼干", once=True, want=.6),
 "跟大缸往东，去偷": t(M_.J + "活板一", 75, "灯", lambda s: "还章，他盖一串陶片" in s.done and s.part in (D, P), give="偷罐", want=1.2),
 **{f"照{w}的破罐子拉坯": t(M_.H + "拉坯铺门口", 55, "戏", lambda s, n=n: s.slept >= 1 and s.slept % 3 == n, give="罐子", once=True) for n, w in ((1, "店嫂"), (2, "阿瓢"), (0, "缸婆"))},
}
NEW = {
 "飞碟": ("趁飞碟打呼，掏它的窝", t({M: M_.S3 + "客栈顶左"}, 35, "灯", lambda s: day(s) >= 3 and s.big >= 3, give="布 陶片", want=1.1)),
 "数罐子": ("脚边放一只真罐子，让飞碟敲", t(M_.K + "糖铺梯脚", 30, "灯", lambda s: day(s) >= 3 and s.big >= 3 and s.part in (D, P) and "罐子" in s.bag, want=1.)),
 "湿菜": ("一捆湿菜，送到面铺", t({M: "sand_lg_kou/菜台一左", P: "sand_lg_yao/姥姥家门口"}, 0, "戏", lambda s: day(s) >= 4 and {"pump_gone", "ear_gone"} <= s.have, want=1.1)),
}
old = M_.act
def act(s, name, x, d, lamp):
    old(s, name, x, d, lamp)
    if "湿菜" in name:                                  # 送到面铺：闸开着坐盆 54 秒，没开走地面 138 秒，都再慢两成；人留在面铺
        sec = (54 if "lg_sluice" in s.have else 138) * 1.2 + 10; r = s.rows.pop(); s.rows.append((r[0], sec, *r[2:])); s.t += sec; s.here = M_.NOODLE; s.clock()
M_.act = act
base = dict(THINGS); mm = M_.mm
def run(level, who, plan):
    THINGS.clear(); THINGS.update(base)
    if level >= 1: THINGS.pop("拉坯", None); THINGS.update(OK)
    if level >= 2: THINGS.update({n: x for k, (n, x) in NEW.items() if k not in CUT})
    s = S(); M_.first40(s, plan); M_.live(s, who); return s
HOLE = M_.B.HOLE[:next(i for i, x in enumerate(M_.B.HOLE) if x[4] == "睡") + 1]
for name, who, plan in (("往东", "甲", M_.B.FINDER), ("专门偷", "乙", M_.B.THIEF), ("钻洞", "丙", HOLE)):
    print(f"\n== {name}")
    for lv, lab in enumerate(("现在", "点头", "加件")):
        s = run(lv, who, plan); hit = [(r[0], r[3]) for r in s.rows if r[5] == 1 and r[2] in "居戏灯路面" and "捡：" not in r[3] and r[3] != "端着面走到鼓楼" and r[3] != "咚伯一口喝干"]
        last = max((a for a, _ in hit if a < 3600), default=3600); ts = [last] + [a for a, _ in hit if 3600 <= a < 5400] + [5400]
        gap = [(b - a, a, b) for a, b in zip(ts, ts[1:]) if b - a > 360]
        busy = {r[0] for r in s.rows if r[5] == 1 and (r[2] in "戏灯路" or r[3].startswith("偷")) and "捡：" not in r[3]}; ts2 = [max((a for a in busy if a < 3600), default=3600)] + sorted(a for a in busy if 3600 <= a < 5400) + [5400]
        gap2 = [(b - a, a, b) for a, b in zip(ts2, ts2[1:]) if b - a > 360]
        print(f"  {lab}：{mm(s.full) if s.full else '没'} 烧满；60 分以后新鲜事 {len(ts) - 2} 件；超过六分钟没有的：" + ("、".join(f"{mm(a)}～{mm(b)}（{g / 60:.1f}）" for g, a, b in gap) or "没有") + f"\n        动手的 {len(ts2) - 2} 件；超过六分钟没有的：" + ("、".join(f"{mm(a)}～{mm(b)}（{g / 60:.1f}）" for g, a, b in gap2) or "没有"))
        if "--表" in A:
            for k in range(60, 90, 5):
                a, b = k * 60, k * 60 + 300; do = [r[3] + (f"×{r[5]}" if r[5] > 1 and r[2] != "睡" else "★" if r[2] in "居戏灯路面" and "捡" not in r[3] else "") for r in s.rows if a <= r[0] < b and r[2] != "走"]
                print(f"     {k}～{k + 5}  " + "；".join(do))
