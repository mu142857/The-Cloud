#!/usr/bin/env python3
"""第 24 趟新加的（掏窝、敲罐子、鞭叔的尾巴、断角牛、郎中、大坑、二坑、哞叔）排进去以后，八十一分钟往后还空不空，哪一段反倒挤。给 审过/交活_八十一分钟以后 和 ../从头到尾一遍.md 第十一节用。
假人、走法、秒数用 后半段_核.py 的，头 44 分用 从头到尾_核.py 的。每件事几秒、想不想做都是估的，没人试过。只读。
  python3 -B 八十一分以后_核.py [--表] [--到=100]"""
import contextlib, io, sys
A = sys.argv[:]; sys.argv = [A[0]]
from pathlib import Path
import importlib.util as U
sys.path.insert(0, str(Path(__file__).resolve().parent))
def load(f):
    q = U.spec_from_file_location("m" + str(len(f)), Path(__file__).with_name(f)); m = U.module_from_spec(q)
    with contextlib.redirect_stdout(io.StringIO()): q.loader.exec_module(m)
    return m
H = load("后半段_核.py"); M_ = H.M_; t, near, mm = M_.t, M_.near, M_.mm; M, D, P, E = "早上", "晌午", "下午", "傍晚"
import 路
from 路 import N, SHUT, go
END = next((float(a[4:]) for a in A if a.startswith("--到=")), 100) * 60; X2 = M_.X2
CART = t(near(1122, 400), 22, "戏", once=True)
NEW24 = {
 "断角牛底下的陶片": t({M: near(1122, 400), D: near(1122, 400)}, 22, "戏", give="陶片", once=True),
 "哞叔塞一根腌菜": t({M: near(7050, 957), D: near(7050, 957)}, 12, "居", lambda s: "陶片" in s.bag, give="腌菜", want=.8),
 "二坑看着面，摸他的陶片": t({D: near(383, 400), P: near(383, 400)}, 14, "戏", lambda s: s.done.get("二坑看着面，摸他的陶片", 0) < 2, give="陶片", want=1.1),
 "买碗面给大坑": t({P: near(370, 400)}, 40, "居", lambda s: s.bag.count("陶片") >= 2, "陶片 陶片", "陶碗", want=.7),
 "敲郎中的箱子": t({P: near(7985, 608)}, 16, "戏", give="药", want=1.1),
 "碰鞭叔的尾巴": t({D: near(-540, 404), E: near(-676, 407)}, 14, "戏", want=.8),
}
SHAFT = {"甲：趁淘叔歇气，爬上竖洞": t({P: near(1680, -971)}, 40, "路", lambda s: s.slept >= 3 and s.big >= 3 and "ji_cellar_open" in s.have, once=True, flag="tao_shaft", want=1.2)}
ROPE = {"乙：趁没风，爬菜绳": t(near(7800, -1184), 60, "路", lambda s: s.slept >= 3 and s.big >= 3, once=True, flag="cai_rope", want=1.2)}
路.edge("sand_qu_x1/窖水路口", "sand_qu_x1/短井脚", 56 / 150 + 155 / 72 + 166 / 150 + .3, "tao_shaft")      # 竖洞在 1706：上头到短井脚 166，底下到窖水路口 56，爬 155
路.edge("sand_lg_di/瀑布梯口", "sand_lg_yao/吊床里头", 701 / 72 + 60 / 150, "cai_rope")                          # 绳在 7800，从吊床台垂到沟底
POT = 3                                      # 敲罐子睡过几觉才有：3 = 第四天起（12-25 定的），2 = 第三天起
n_, x_ = H.NEW["数罐子"]; H.NEW["数罐子"] = (n_, {**x_, "when": lambda s: s.slept >= POT and s.big >= 3 and s.part in (D, P) and "罐子" in s.bag})
BOTH = {k: {**v, "when": lambda s, w=v["when"]: s.slept >= 4 and w(s)} for k, v in ROPE.items()}      # 两个都做，乙晚一天
def run(level, who, plan, end=END):
    M_.THINGS.clear(); M_.THINGS.update(H.base); M_.THINGS.pop("拉坯", None); M_.THINGS.update(H.OK); M_.THINGS.update({n: x for _, (n, x) in H.NEW.items()})
    if level >= 1: M_.THINGS.update(NEW24)
    if level == 2: M_.THINGS.update(SHAFT)
    if level == 3: M_.THINGS.update(ROPE)
    if level == 4: M_.THINGS.update({**SHAFT, **BOTH})
    s = M_.S(); M_.first40(s, plan); M_.live(s, who, end); return s
WHO = (("往东", "甲", M_.B.FINDER), ("专门偷", "乙", M_.B.THIEF), ("钻洞", "丙", H.HOLE))
fresh = lambda r: r[5] == 1 and r[2] in "居戏灯路面" and "捡：" not in r[3] and r[3] not in ("端着面走到鼓楼", "咚伯一口喝干")
hand = lambda r: r[5] == 1 and (r[2] in "戏灯路" or r[3].startswith("偷")) and "捡：" not in r[3]
def gaps(s, f, a0=2400, end=END, least=360):
    ts = [a0] + [r[0] for r in s.rows if f(r) and a0 <= r[0] < end] + [end]
    return [(a, b) for a, b in zip(ts, ts[1:]) if b - a > least]
if __name__ == "__main__":
    if "--比" in A:
        for POT, lv, lab in ((2, 0, "原来那份"), (2, 1, "加六件"), (3, 1, "加六件，敲罐子挪到第四天"), (3, 2, "　再加甲"), (3, 3, "　再加乙（不加甲）"), (3, 4, "　甲、乙都加，乙第五天起")):
            print("\n" + lab)
            for name, who, plan in WHO:
                s = run(lv, who, plan); print(f"  {name}：动手的空 " + "、".join(f"{mm(a)}～{mm(b)}（{(b - a) / 60:.1f}）" for a, b in gaps(s, hand, 4500)) + "｜新的空 " + ("、".join(f"{mm(a)}～{mm(b)}（{(b - a) / 60:.1f}）" for a, b in gaps(s, fresh, 4500)) or "没有") + "｜五分钟几样 " + " ".join(str(sum(fresh(r) and k * 60 <= r[0] < k * 60 + 300 for r in s.rows)) for k in range(60, 100, 5)) + "｜" + "；".join(f"{mm(r[0])} {r[3][:1]}" for r in s.rows if r[3][:2] in ("甲：", "乙：") and r[5] == 1))
        sys.exit()
    for name, who, plan in WHO:
        print("\n==", name)
        for lv, lab in enumerate(("原来那份", "加第 24 趟六件", "再加甲", "再加乙")):
            s = run(lv, who, plan); f = lambda g: "、".join(f"{mm(a)}～{mm(b)}（{(b - a) / 60:.1f}）" for a, b in g) or "没有"
            print(f" {lab}：睡醒 " + " ".join(mm(r[0] + r[1]) for r in s.rows if r[2] == "睡") + f"\n    动手的超过六分钟没有：{f(gaps(s, hand))}\n    什么新的都算：{f(gaps(s, fresh))}")
            if lv: print("    新加的在：" + "；".join(f"{mm(r[0])} {r[3]}" for r in s.rows if r[5] == 1 and r[3] in {**NEW24, **SHAFT, **ROPE, "趁飞碟打呼，掏它的窝": 0, "脚边放一只真罐子，让飞碟敲": 0, "一捆湿菜，送到面铺": 0}))
            print("    五分钟几样头一回：" + " ".join(f"{k}～{sum(fresh(r) and k * 60 <= r[0] < k * 60 + 300 for r in s.rows)}" for k in range(40, int(END // 60), 5)))
            print(f"    走路 60 分以后 {sum(r[1] for r in s.rows if r[2] == '走' and r[0] >= 3600):.0f} 秒")
            if "--表" in A and lv == 1:
                for k in range(40, int(END // 60), 5): print(f"     {k}～{k + 5}  " + "；".join(r[3] + (f"×{r[5]}" if r[5] > 1 and r[2] != "睡" else "★" if fresh(r) else "") for r in s.rows if k * 60 <= r[0] < k * 60 + 300 and r[2] not in "走旧"))
    F = {f for f in SHUT.values()} | {"gj_drone_down", "lg_sluice", "yao_lid_gone"}
    LG = "sand_lg_"
    for lab, fl, prs in (("甲", "tao_shaft", ((M_.INN, M_.NOODLE), (M_.NOODLE, M_.INN), (M_.INN, M_.SHIP), (M_.SHIP, M_.INN))),
                         ("乙", "cai_rope", ((LG + "di/码头东头", LG + "yao/吊床里头"), (LG + "di/码头东头", LG + "kou/葱家门口"), (M_.INN, LG + "kou/葱家门口"), (LG + "kou/葱家门口", LG + "di/码头东头")))):
        print(f"\n== {lab} 通了省多少（秒，乘过 1.6）")
        for a, b in prs: print(f"  {a[5:]} → {b[5:]}：{go(a, F, SHUT)[b] * 1.6:.0f} → {go(a, F | {fl}, SHUT)[b] * 1.6:.0f}")
    print("\n== 两处的窗口（秒）")
    print("  甲：看 竖洞_核.py")
    import json, math
    W = json.loads((Path(__file__).resolve().parents[4] / "cloud_steam/data/wind.json").read_text())
    odd = lambda k: (lambda h: h - math.floor(h))(abs(math.sin(k * 78.233 + 1.3)) * 43758.5)
    size = lambda k: (.55 + .45 * odd(k)) * (1 if k % 2 == 0 else W["小阵"])
    def gust(u):                                                                        # 照 wind.gd 的 gust()，晌午下午
        k = math.floor(u / W["隔"]); a = (u - k * W["隔"] - odd(k) * W["晚"]) / W["长"]
        return 0 if a <= 0 or a >= 1 else math.sin(a * math.pi) ** 2 * size(k)
    for blow in (.2, .35):                                                              # 风大过这么多就把人吹下来
        calm, last = [], 0
        for i in range(1, 72000):
            if gust(i * .05) > blow:
                if i - last > 1: calm.append((i - last) * .05)
                last = i
        calm.sort(); print(f"  乙 风大过 {blow} 就吹下来：两阵当中静 {calm[0]:.1f}～{calm[-1]:.1f} 秒，一半在 {calm[len(calm) // 2]:.1f} 以上；" + "；".join(f"爬 {p} 像素 {p / 72:.1f} 秒，{sum(c >= p / 72 for c in calm) / len(calm):.0%} 的空当够" for p in (206, 200, 165, 130)))
