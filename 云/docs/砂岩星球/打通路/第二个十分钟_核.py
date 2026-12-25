"""一直往前冲的人，大秤倒了以后。给 ../第二个十分钟.md 用。
  python3 -B 第二个十分钟_核.py          街上三只飞碟、斜绳上那只滑子，按着 Shift 直冲过去给抓几回、抓在哪
  python3 -B 第二个十分钟_核.py 改      粮行街那只，跑着来的人单给一段松的时候（easy_run），前后各抓几回
  python3 -B 第二个十分钟_核.py 三条路    三条路一步一步的钟：路照地图量（225 一秒），每件事几秒是估的
飞碟的钟借 cloud_steam/tools/drone_trip.py，它照抄 drone.gd。抓完放回哪、灯灭多久照 drone.gd 的 _take()；放下来以后愣几秒再跑是假设的。"""
import json, random, sys, statistics as st
from pathlib import Path
STEAM = Path(__file__).resolve().parents[4] / "cloud_steam"
WAY3, NEW = "三条路" in sys.argv, "改" in sys.argv; sys.argv = sys.argv[:1]
sys.path.insert(0, str(STEAM / "tools"))
import drone_trip as T
V, DT = 225., 1 / 60
NAMES = {2: "西街", 3: "东街", 4: "粮行街"}
def cover(o, x): return any(c["x0"] <= x <= c["x1"] for c in o.get("cover", []))
def dash(seed, x0, x1, wait_, easy=True):
    """从 x0 冲到 x1。返回 用了几秒、每回 [哪只, 在哪抓的, 放回哪, 离上回放开几秒]"""
    dice = random.Random(seed); D = []; way = 1 if x1 > x0 else -1
    for i in NAMES:
        o = {**T.B, **T.LS[i]}; d = T.Dr(o, x0, False, False, (), 0. if "sync" in o else None); lap = 2 * (d.leg() + o["hold"])
        if d.wire is not None: d.wire = dice.random() * lap; d.t = (d.wire + o["lead"]) % lap
        else: d.t = dice.random() * lap
        d.place(); D.append([i, o, d, None, [None, 0], False])      # 编号 规矩 钟 记着的躲处 [同一处, 第几回] 拨过没有
    x, t, seen, hold, wait, truce, got, free = x0, 0., 0., 0., 0., 0., [], -99.; busy = None
    while (x1 - x) * way > 0 and t < 300:
        t += DT
        if hold > 0:                                               # 给拎着，它自己的钟停着，别的照走
            hold -= DT
            if hold <= 0: x = float(busy[1]); wait = wait_; truce = busy[2]; free = t
            for q in D:
                if q[0] != busy[0]: q[2].x = x; q[2].step()
            continue
        truce = max(0., truce - DT); go = wait <= 0
        if go: x += V * DT * way
        else: wait -= DT
        for q in D:
            i, o, d = q[:3]
            for s in o["stops"]:
                if not isinstance(s, list) and abs(x - s) < 14: q[3] = s
            if easy and "easy" in o and not q[5] and (x >= o["from"] - 390 if way > 0 else x <= o["to"] + 390):
                q[5] = True; lap = 2 * (d.leg() + o["hold"]); a = o["easy"][0] + (0 if way > 0 else lap / 2)
                if (d.t - a) % lap > o["easy"][1] - o["easy"][0]: d.t = (dice.choice(o["easy_to"]) + (0 if way > 0 else lap / 2)) % lap if "easy_to" in o else (a + (o["easy"][1] - o["easy"][0]) / 2) % lap
                d.place()
            d.x = x; d.hid = not go
            if go: d.late(o["from"] - 60 < x < o["to"] + 60 and not cover(o, x))
            on = d.step() and abs(d.at - x) < 60 and not cover(o, x)
            if on and go and truce <= 0:
                seen += DT / T.B["seen_move"]
                if seen >= 1:
                    first = not got; back = q[3] if q[3] is not None else o["first"][0]
                    q[4] = [back, q[4][1] + 1 if q[4][0] == back else 1]; dark = T.B["retry"]["dark"]
                    if q[4][1] >= T.B["retry"]["mercy"]: dark = T.B["retry"]["mercy_dark"]; q[4][1] = 0
                    got.append((NAMES[i], round(x), back, round(t - free, 1))); hold = 4.7 if first or got[-1][0] != (got[-2][0] if len(got) > 1 else "") else 4.15; busy = (i, back, dark); seen = 0; break
        if seen > 0 and not any(abs(q[2].at - x) < 60 for q in D): seen = max(0, seen - DT)
    return t, got
def wire(seed, up, wait_):
    """斜绳：up = 从客栈往鼓楼跑。滑子在前头亮 16～150 像素。没算绳子坠、没算跳。"""
    w = json.loads((STEAM / "data/slider.json").read_text())["wire"]; a, b = w["from"], w["to"]; dn, u, h = w["sec"][0], w["sec"][1], w["hold"]; lap = dn + u + 2 * h
    t = random.Random(seed).random() * lap; x = b if up else a; end = a if up else b; seen = wait = 0.; clock = 0.; n = 0; same = 0; off = 0.
    while (end - x) * (-1 if up else 1) > 0 and clock < 200:
        clock += DT; t += DT; q = t % lap; off -= DT
        if q < dn: at, face = a + (b - a) * q / dn, 1
        elif q < dn + h: at, face = b, 0
        elif q < dn + h + u: at, face = b - (b - a) * (q - dn - h) / u, -1
        else: at, face = a, 0
        if wait > 0: wait -= DT; continue
        x += V * DT * (-1 if up else 1); g = (x - at) * face
        if face and w["see"][0] <= g <= w["see"][1] and off <= 0: seen += DT / w["seen_move"]
        else: seen = max(0, seen - DT / w["forget"])
        if seen >= 1: n += 1; same += 1; seen = 0; x = b if up else a; wait = 1.7 + wait_; off = 2 + wait if same % 3 == 0 else 0
    return clock, n
def street():
    for n, x0, x1 in (("往东，桥头跑到头", 6170, 10832), ("掉头往西，跑回桥头", 10832, 6170)):
        for w in (.3, 1, 2):
            R = [dash(s, x0, x1, w) for s in range(200)]; c = [len(g) for _, g in R]; per = {k: st.mean(sum(q[0] == k for q in g) for _, g in R) for k in NAMES.values()}; most = {k: max(sum(q[0] == k for q in g) for _, g in R) for k in NAMES.values()}
            quick = {k: sum(q[0] == k and q[3] < w + 2 for _, g in R for q in g) / 200 for k in NAMES.values()}
            print(f"{n}｜愣 {w} 秒｜几秒跑完：中间数 {st.median(t for t, _ in R):.0f}，最慢 {max(t for t, _ in R):.0f}｜抓几回：中间数 {st.median(c)}，最多 {max(c)}，一回没抓 {c.count(0) / 2:.0f}%｜平均每只 " + "、".join(f"{k} {v:.1f}（最多 {most[k]}）" for k, v in per.items()) + "｜刚放开 2 秒里又抓 " + "、".join(f"{k} {v:.2f}" for k, v in quick.items()))
        where = {}
        for s in range(200):
            for q in dash(s, x0, x1, 1)[1]: k = (q[0], q[2]); where.setdefault(k, []).append(q[1])
        print("   抓在哪 → 放回哪：", "；".join(f"{k[0]} {min(v)}～{max(v)} → {k[1]}，{len(v) / 200:.2f} 回" for k, v in sorted(where.items(), key=lambda q: -len(q[1]))))
    for up in (True, False):
        R = [wire(s, up, 1) for s in range(400)]; c = [n for _, n in R]; print(f"斜绳{'往上' if up else '往下'}｜抓：平均 {st.mean(c):.1f}，最多 {max(c)}，一回没抓 {c.count(0) / 4:.0f}%｜几秒过去：中间数 {st.median(t for t, _ in R):.0f}")
# ---------------------------------------------------------------- 三条路
# 一步 = (去哪, 干什么, 动手几秒, 头一回碰上的, 路上给抓耽误几秒)。去哪写 "" = 就在原地。动手几秒照旧稿估，没人试过
J, S3, S4, S5, X1 = "sand_ji_s1/", "sand_ji_s3/", "sand_ji_s4/", "sand_ji_s5/", "sand_qu_x1/"; K = "sand_ji_s2/"; Y = "sand_yaopo/坡顶"; SHIP = "sand_zhenxi/飞船"
RUNEAST = (S5 + "东口", "一口气跑到集市最东头", 3, "糖铺 布摊 罐子摊 西街飞碟 鼓楼 东街飞碟 菜摊和鹅 粮行街飞碟", 24)
LID = (Y, "坡顶给烟堵了，推罐子堵门洞，自己顶住", 75, "冒烟的坡顶", 5); HOME = (SHIP, "回飞船，看一眼火盆", 15, "陶瓦镇飞碟", 5)
BACK2 = (J + "桥头岔", "又往东，跑回集市口", 0, "", 0); EAST2 = (S5 + "东口", "又一口气跑到东头", 0, "", 24)
ROAD = {"甲 街上": [RUNEAST, (S4 + "菜铺门口", "掉头，菜摊前头试一试：偷", 45, "偷东西", 5), (K + "活板二", "再试布摊", 45, "举着的布", 8), (K + "糖铺门口", "偷罐子摊，再碰帽子偷糖", 90, "打盹的 滚走的帽子", 5),
  (J + "活板一", "掀活板，下去看一眼", 20, "桥面底下的铺子", 0), (J + "桥头岔", "桌上摆着自己给扣的东西，拿回来", 30, "扣东西的桌子", 5), LID, HOME, BACK2, EAST2],
 "乙 菜窖往下": [RUNEAST, ("sand_ji_x5/菜窖左", "钻进菜窖，墙洞里伸出一只手，递一根腌菜", 15, "那只手", 0), ("sand_ji_x4/旧货滩东", "上来，从东桥头下到河床", 0, "河床", 0), ("sand_ji_x2/窖水路口", "跑到井底，门在跳，拔门闩", 25, "吼的井 后门", 0),
  (X1 + "短井脚", "看见水退水涨，追那只漂走的盒子", 20, "音乐盒 涨水", 0, "ji_cellar_open"), (X1 + "下西口", "给冲回来两回，到头捞起盒子", 75, "冲回去", 0), HOME, LID, BACK2, EAST2],
 "丙 回头往上": [RUNEAST, (S4 + "菜铺梯顶", "掉头，见梯子就上，跑到房顶上", 0, "房顶", 5), (S3 + "客栈顶左", "斜绳，上头一只滑子，撞上它的灯", 12, "滑子", 0), (S3 + "鼓楼筐口", "鼓楼顶，拉一下红拉手，铃响了，什么都没来", 12, "鼓楼顶 红拉手", 5),
  (J + "桥头岔", "下来，往西", 0, "", 6), LID, HOME, BACK2, EAST2]}
def road():
    from 路 import go, SHUT
    from collections import Counter
    mm = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
    for name, plan in ROAD.items():
        have = {"gj_drone_down", "ji_scale_gone"}; here = J + "桥头岔"; t = 450.; rows = []; new = [(t, "大秤倒了")]
        for at, what, sec, fresh, held, *more in plan:
            d = go(here, have, SHUT)
            if what.startswith("坡顶"): d = go(here, have | {"yao_lid_gone"}, SHUT)      # 走到烟跟前就算到
            if at not in d: d = go(here, have | {"yao_lid_gone"}, SHUT)
            if at not in d: sys.exit(f"{name}：{here} 走不到 {at}")
            a = t; t += d[at] * 150 / V + held; f = fresh.split(); rows.append((a, t, sec, what, f)); 
            for i, q in enumerate(f): new.append((t if sec else a + (t - a) * (i + 1) / (len(f) + 1), q) if what[:4] != "一口气跑" else (a + (t - a) * (i + 1) / (len(f) + 1), q))
            if more: have.add(more[0])
            if at.startswith("sand_ji_x2/窖"): have.add("ji_cellar_open")
            if what.startswith("坡顶"): have.add("yao_lid_gone")
            t += sec; here = at
        print("\n" + name)
        for a, b, n, w, f in rows: print(f"  {mm(a)} 动身，{mm(b)} 到，待 {n} 秒｜{w}｜头一回：{'、'.join(f) or '没有'}")
        new.sort(); print(f"  到 {mm(t)}。10:00 以前碰上 {sum(q[0] < 600 for q in new) - 1} 样，10:00 到 20:00 {sum(600 <= q[0] < 1200 for q in new)} 样。按分钟：", dict(sorted(Counter(int(q[0] // 60) for q in new[1:]).items())))
        ends = [(a, b, w) for a, b, n, w, f in rows]; gap = []
        last = new[0][0]
        for q in [x[0] for x in new[1:]] + [t]:
            busy = sum(max(0, min(q, b + n) - max(last, b)) for a, b, n, w, f in rows)
            if q - last - busy > 40: gap.append(f"{mm(last)} 到 {mm(q)}，{q - last - busy:.0f} 秒没有新东西也没动手")
            last = q
        print("  超过 40 秒什么都没有：", "；".join(gap) or "没有")
def new():
    q = T.LS[4]; NAMES.clear(); NAMES[4] = "粮行街"; old = list(q["easy"])
    for what in ("现在", "改后"):
        if what == "改后": q["easy"], q["easy_to"] = [5.7, 6.8], [5.8, 6.25, 6.7]
        for n, a, b in (("往东", 8700, 9500), ("往西", 9800, 9000)):
            c = [len(dash(s, a, b, 1)[1]) for s in range(100)]; print(f"按着 Shift 跑过粮行街｜{what}｜{n}｜一百回里给抓 {100 - c.count(0)} 回")
    q["easy"] = old; q.pop("easy_to")
if __name__ == "__main__": road() if WAY3 else new() if NEW else street()
