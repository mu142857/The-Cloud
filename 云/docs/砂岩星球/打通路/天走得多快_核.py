#!/usr/bin/env python3
"""天走得多快：同一条路线，三种规矩各走七天。结果在共用笔记夹 审过_天走得多快_第1轮.txt。python3 -B 打通路/天走得多快_核.py [--段=3] [--慢=1.3] [--街]
规矩照抄 cloud_steam/scripts/day.gd（每 0.4 秒看一眼），飞碟照 drone.gd 的 where()、weight()、早上在窝里睡、窝露全了才醒。
  照常 = 以前几份稿子的算法，当成一直安静    旧 = 飞碟在附近就不算安静（air.press > 0）    新 = 只有被照着、被提着才不算
路线和每件事几秒用 从头到尾_核.py、四种人_核.py 的，是我估的，没人试过。假人不会被照着，所以「新」没算被抓的那几秒。睡一觉算 9 秒。"""
import contextlib, io, json, sys
from pathlib import Path
ARGS = sys.argv[:]; sys.argv = [ARGS[0]]
import importlib.util as U
def load(f):
    q = U.spec_from_file_location("m_" + f[:3], Path(__file__).with_name(f)); m = U.module_from_spec(q)
    with contextlib.redirect_stdout(io.StringIO()): q.loader.exec_module(m)
    return m
from 路 import N, STEAM
A = load("从头到尾_核.py"); K = load("四种人_核.py"); walk = A.walk
DAY = json.loads((STEAM / "data/day.json").read_text()); EACH = next((float(a[4:]) for a in ARGS if a.startswith("--段=")), DAY["几分钟一段"]) * 60
LEAST = DAY["最少几分钟"] * 60; TURN = DAY["变多久"]; DT = .4; TARDY = next((float(a[4:]) for a in ARGS if a.startswith("--慢=")), 1.)      # 每件事、每段路都慢几倍
ZH = ["早上", "晌午", "下午", "傍晚"]; EN = DAY["段"]; SLOW = 1.6 * TARDY
BASE = json.loads((STEAM / "data/drone.json").read_text())["drone"]; LIST = json.loads((STEAM / "data/drones.json").read_text())["list"]; NEST = json.loads((STEAM / "art/newlook/nest/件.json").read_text())
EASE = json.loads((STEAM / "data/drone_look.json").read_text())["起停"]; HEAVY = 60
smooth = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(max((x - a) / (b - a), 0), 1))
def lamp(i): return NEST["窝"].get(i, {}).get("灯心")      # 窝里那盏灯在镇坐标哪儿。没有窝的早上也飞
class Saucer:
    def __init__(s, r): s.r = {**BASE, **r}; s.t = 0.; s.press = 0.; s.awake = False; s.nest = lamp(r["id"]); s.leg = (s.r["to"] - s.r["from"]) / s.r["speed"] + s.r.get("ease", EASE)
    def x(s):
        h = s.r["hold"]; t = s.t % (2 * (s.leg + h)); west = t < s.leg + h; u = min((t if west else t - s.leg - h) / s.leg, 1); e = s.r.get("ease", EASE) / s.leg
        k = 0 if u <= 0 else u * u / (2 * e) / (1 - e) if u < e else (u - e / 2) / (1 - e) if u <= 1 - e else 1 - (1 - u) ** 2 / (2 * e) / (1 - e)
        return s.r["to"] + (s.r["from"] - s.r["to"]) * k if west else s.r["from"] + (s.r["to"] - s.r["from"]) * k
    def step(s, part, have, at, inside):
        r = s.r; here = EN[part] in r.get("when", EN) and (not r.get("if") or r["if"] in have) and r.get("gone") not in have
        if part == 0 and s.nest and not s.awake:
            if not inside and abs(at[0] - s.nest[0]) < 182 and abs(at[1] - 60 - s.nest[1]) < 108: s.awake = True
            else: here = False
        if part: s.awake = False
        want = 0.
        if here:
            s.t += DT
            if not inside: want = (1 - smooth(HEAVY, r.get("sky", r["warn"]), abs(s.x() - at[0]))) * (1 - smooth(130, 260, abs(at[1] - r["level"] if "level" in r else at[1] - 400)))
        v = DT * (3 if abs(want - s.press) < .1 else 1.4); s.press += max(-v, min(v, want - s.press)); s.press = max(s.press, 0) if s.press > 1e-6 else 0.
INN = "sand_ji_s3/赶集客栈二楼右"; STALL = ("偷", "买", "换", "卖", "糖")
class Run:
    def __init__(s, mode): s.mode = mode; s.t = 0.; s.step = s.part = s.slept = 0; s.since = s.turn = s.calm = 0.; s.have = set(); s.big = []; s.out = False; s.sky = 0; s.sau = [Saucer(r) for r in LIST]; s.log = []; s.wakes = []; s.spent = [0.] * 4; s.held = 0.; s.lens = []; s.from_ = 0.
    def tick(s, at, inside=False, inn=False, busy=False, stall=False):
        s.t += DT; s.spent[s.part] += DT
        for q in s.sau: q.step(s.part, s.have, at, inside)
        press = max(q.press for q in s.sau) > 0; quiet = not stall and (s.mode != "旧" or not press)
        if s.turn > 0:
            s.turn -= DT
        else: s.since += DT
        if not inn: s.out = True
        if inn and quiet and (s.out and s.step >= 2 if s.slept else len(s.big) >= 3) and (s.step < 3 or s.turn > 0):
            if s.step < 3: s.step = 3; s.since = 0.; s.turn = 4.
            s.turn = min(s.turn, 4.); return
        if s.turn > 0: return
        if s.part != s.step: s.lens.append((s.slept + 1, s.part, s.t - s.from_)); s.part = s.step; s.from_ = s.t; s.log.append((s.t, s.slept + 1, s.part))
        due = min(s.step + (s.since >= (EACH if s.slept else LEAST)), 3 if s.slept else len(s.big))
        if s.step < due:
            last = s.big[-1] if s.big else ""; m = DAY["在哪"].get(last); free = not busy and (s.slept or not m or abs(at[0] - m[0]) > 240 or abs(at[1] - m[1]) > 135)
            s.calm = s.calm + DT if free and quiet else 0.
            if not (free and quiet): s.held += DT
            if s.calm >= DAY["再等"].get(last, 0): s.step += 1; s.calm = 0.; s.since = 0.; s.turn = TURN
    def go(s, here, at):
        way = walk(here, at, s.have); assert way, (here, at, sorted(s.have)); t0 = s.t; w = [(n, d * SLOW) for n, d in way]
        for (a, d0), (b, d1) in zip(w, w[1:]):
            while s.t - t0 < d1:
                k = min(max((s.t - t0 - d0) / max(d1 - d0, .01), 0), 1); inside = indoor(a) and indoor(b); s.tick((N[a][0] + (N[b][0] - N[a][0]) * k, N[a][1] + (N[b][1] - N[a][1]) * k), inside, inside and "客栈" in a)
    def stay(s, at, sec, what=""):
        end = s.t + sec * TARDY; stall = any(w in what for w in STALL) and "偷干粮" not in what
        while s.t < end - 1e-6: s.tick(N[at], indoor(at), "客栈" in at and indoor(at), "拉" in what and "坯" in what, stall)
    def sleep(s):
        t0 = s.t
        while not (s.step == 3 and s.part == 3): s.tick(N[INN], True, True)
        s.waited = s.t - t0; s.t += 9; s.lens.append((s.slept + 1, 3, s.t - s.from_)); s.slept += 1; s.step = s.part = 0; s.since = s.turn = s.calm = 0.; s.out = False; s.from_ = s.t; s.wakes.append((s.t, s.waited))
        for q in s.sau: q.awake = False
def indoor(n): return any(w in n.split("/")[1] for w in ("里", "二楼", "屋")) and "塌井" not in n and "棚里" not in n and "洞" not in n
def do(s, here, plan):
    for q in plan:
        at, what, sec, flag = q[:4] if isinstance(q[2], (int, float)) and isinstance(q[3], str) else (q[0], q[1], q[2], q[4])
        if isinstance(at, dict): at = at[EN[s.part]]
        at = at if at.startswith("sand_") else "sand_" + at
        if "偷卖" in what and s.part == 3 or "糖" in what and s.part in (0, 3): s.log.append((s.t, "扑空", what))
        s.go(here, at); here = at
        if flag in ("睡", "再睡") or "睡一觉" in what: s.go(here, INN); here = INN; s.sleep(); continue
        s.stay(at, sec, what)
        for f in flag.split():
            s.have.add(f)
            if f in DAY["大机器"]: s.big.append(f)
    return here
DAILY = [x for x in A.AGAIN + A.POT + A.SWEET] + [("ji_s4/粮行门口", "骑粮袋", 45, ""), ("ji_s3/鼓楼梯顶", "顺着斜绳过去", 35, "")] + [("ji_s3/赶集客栈二楼右", "睡", 9, "再睡")]      # 第三天以后把每天都有的再做一遍
STREET = [("ji_s2/糖铺门口", "看摊子", 20, ""), ("ji_s2/活板二", "看摊子", 25, ""), ("ji_s3/鼓楼踏脚", "听鼓", 25, ""), ("ji_s4/菜铺门口", "看摊子", 25, ""), ("ji_s4/粮行门口", "骑袋子", 45, "")]
def plan(who):
    second = [x for x in A.SECOND]
    if who == "打通路": return A.甲 + second + DAILY * 5
    if who == "只睡觉": return K.legal("", K.SLEEP + K.DAY * 4)
    return A.甲 + [("ji_s3/赶集客栈门口" if "sand_ji_s3/赶集客栈门口" in N else "ji_s3/鼓楼踏脚", "出门", 2, "")] + (STREET * 60)      # 逛街的：不进屋，不下桥洞
mm = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
FIRES = {"偷的，不够就拉坯": (K.THIEF + [K.POT, K.FIRE(.5)] + K.MORE * 2, 2), "瞎逛的": (K.M.ROAM + [K.pick("鱼干", 11), K.pick("罐子"), K.pick("布"), K.POT, K.POT, K.FIRE(.5)], 2), "买的，一路捡": (K.BUYER, 4), "只睡觉的": (K.SLEEP, 2)}      # 后头那个数 = 四种人_核.py 算出来倒第几趟烧满
def street():
    """站着不动，每隔 80 像素站 10 分钟：一直有飞碟在附近的占几成，连着安静最长几秒"""
    out = []
    for x in range(5920, 9680, 80):
        q = [Saucer(r) for r in LIST]; run = best = n = 0.
        for _ in range(1500):
            for u in q: u.step(1, {"ji_scale_gone", "gj_drone_down"}, (x, 400), False)
            loud = max(u.press for u in q) > 0; run = 0 if loud else run + DT; best = max(best, run); n += loud
        out.append((x, n / 1500, best))
    return out
if __name__ == "__main__":
    if "--街" in ARGS:
        for x, n, b in street(): print(f"  x {x}：有飞碟压着 {n:4.0%}，连着安静最长 {b:3.0f} 秒", "← 天永远不动" if b < 3 else "← 大耳朵最后清的不动" if b < 10 else "")
    for who in ("打通路", "只睡觉", "逛街"):
        print("\n==", who)
        for mode in ("照常", "旧", "新"):
            s = Run(mode)
            try: do(s, "sand_zhenxi/飞船", plan(who))
            except AssertionError as e: print("  走不到", e)
            w = [0.] + [a for a, _ in s.wakes]
            print(f"  {mode}：第七天 " + (mm(w[6]) if len(w) > 6 else "没到") + "；每天几分 " + " ".join(f"{(b - a) / 60:.1f}" for a, b in zip(w, w[1:])) + "；睡前干等 " + " ".join(f"{b:.0f}" for _, b in s.wakes) + "；换段 " + "、".join(f"{d}天{ZH[p]} {mm(t)}" for t, d, p in (x for x in s.log if x[1] != "扑空") if d <= 2) + "；扑空 " + ("、".join(f"{mm(x[0])} {x[2]}" for x in s.log if x[1] == "扑空")[:260] or "没有"))
    print("\n== 火盆几分烧满")
    for k, (q, n) in FIRES.items():
        row = []
        for mode in ("照常", "旧", "新"):
            s = Run(mode); q2 = K.legal("", q); cut = [i for i, x in enumerate(q2) if x[4] == "烧"][n - 1] + 1; do(s, "sand_zhenxi/飞船", q2[:cut]); row.append(f"{mode} {mm(s.t)} 第 {s.slept + 1} 天")
        print(" ", k, "，".join(row))
