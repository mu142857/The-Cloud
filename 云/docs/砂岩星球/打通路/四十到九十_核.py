#!/usr/bin/env python3
"""头一回玩的人第 40 到 90 分钟。给 ../四十到九十分钟.md 用。前 40 分钟用 十五到四十_核.py 照定下来的五处改法走，后头不再手排：
街上现在能做的事写成一张单子（THINGS），假人每回挑一样「没做过的、近的」，都做过了就挑他那一类最爱的。谁几点在哪照 world.json，天照 day.json。
每件事几秒、有多想做，都是我估的，没人试过。分四类：居（买、偷、换、说话）戏（拉坯、端面、领鹅这类）灯（躲飞碟、跟大缸）路（开新路、角落）。
包 16 格，陶片四串一格，装不下就不拿。
  python3 -B 四十到九十_核.py [--细] [--火=36] [--收] [--岔开] [--挪] [--表]
  --火= 烧满要几斤   --收 = 烧满以后火盆照旧收   --岔开 = 小职员的章挪到第三天才开口、试过，不比原来好   --挪 = 小职员下午站到集市西口等他的章"""
import contextlib, io, sys
A = sys.argv[:]; sys.argv = [A[0], "--改"]
with contextlib.redirect_stdout(io.StringIO()):
    import importlib.util as U
    from pathlib import Path
    q = U.spec_from_file_location("b", Path(__file__).with_name("十五到四十_核.py")); B = U.module_from_spec(q); q.loader.exec_module(B)
sys.argv = A
from 路 import N, SHUT, go
from 从头再走_核 import DAY, ECO, F, G, H, J, K, S3, S4, X1, X2, X3, X4, Q1, Q2, LY, LK, LD, T, Y
BURN = "--收" in A; LATER = "--岔开" in A; ROOM = ECO["bag"]["slots"]; FULL = next((int(a[4:]) for a in A if a.startswith("--火=")), ECO["planets"]["canyon"]["fuel_to_leave"])
ZH = {"罐子": 3, "陶片": 2, "陶碗": 2, "铃": 4, "音乐盒": 3, "热面": 2, "把手": 2}; kg = lambda b: sum(ZH.get(i, 1) for i in b)
near = lambda x, y: min(N, key=lambda k: (N[k][0] - x) ** 2 + 3 * (N[k][1] - y) ** 2)
M, D, P, E = "早上", "晌午", "下午", "傍晚"; SMALL = ["陶碗", "盐", "菜", "陶片", "布", "瓜干", "干粮", "糖"]      # 菜窖的手肯收的，照 cellar_hand.gd 的 SPARE
CLERK = {M: near(552, 180), D: near(409, 400), P: near(540, 180), E: near(-568, 403)}; CLERK = {**CLERK, P: near(6170, 395)} if "--挪" in A else CLERK; GANG = {M: near(196, 400), D: near(516, 400), P: near(516, 400), E: near(112, 400)}
INN = S3 + "赶集客栈里"; NOODLE = H + "面铺门口"; DRUM = S3 + "鼓楼梯顶"; SHED = near(8487, 958); SHIP = F + "飞船"
# 名字: (在哪 或 {段: 在哪}, 几秒, 哪一类, 什么时候才有(状态) → 真假, 拿走, 得到, 有多想做)。后面 once = 一辈子一回，day = 一天几回
slots = lambda b: sum(1 for i in b if i != "陶片") + -(-b.count("陶片") // 4)
def t(at, sec, kind, when=lambda s: True, take="", give="", want=1., once=False, day=1, flag=""): return dict(at=at if isinstance(at, dict) else dict.fromkeys((M, D, P, E), at), sec=sec, kind=kind, when=when, take=take.split(), give=give, want=want, once=once, day=day, flag=flag)
stall = lambda s, k: s.part in (D, P) or s.part == M and k not in s.dry
odd = lambda s: s.slept >= 2 and s.slept % 2 == 0
pay = lambda s: next((x for x in (["陶片"] * 2, ["菜"], ["盐"], ["罐子"]) if s.has(x)), None)
THINGS = {
 "偷卖罐子的": t(K + "糖铺梯脚", 50, "居", lambda s: stall(s, "罐"), give="偷罐", day=2, want=1.6), "偷卖布的": t(K + "活板二", 50, "居", lambda s: stall(s, "布"), give="偷布", day=2, want=1.6), "偷卖菜的": t(S4 + "菜铺门口", 50, "居", lambda s: s.part in (D, P) or s.part == M and "菜" not in s.dry, give="偷菜", day=2, want=1.6),
 "偷糖": t(K + "糖铺门口", 50, "居", lambda s: s.part in (D, P) and "盒子给糖嫂" not in s.done, give="糖", want=1.2), "盒子给糖嫂": t(K + "糖铺门口", 15, "居", lambda s: s.part in (D, P), "音乐盒", "糖", once=True), "糖嫂每天送的糖": t(K + "糖铺门口", 8, "居", lambda s: s.part in (D, P) and "盒子给糖嫂" in s.done and s.last.get("盒子给糖嫂") != s.slept, give="糖"),
 "大个的干粮": t(H + "粮水铺门口", 35, "居", lambda s: s.part != E, give="干粮", want=.8), "罐子给缸婆换陶片": t(GANG, 12, "居", lambda s: s.part != P or True, "罐子", "陶片 陶片", want=.8),
 "咚伯要一碗热面": t(DRUM, 15, "居", lambda s: s.slept, once=True), "买一碗热面，端上鼓楼": t(NOODLE, 12, "面", lambda s: s.slept and "咚伯要一碗热面" in s.done and pay(s), want=.9),
 "小职员丢了章": t(CLERK, 12, "居", lambda s: s.slept >= 1 + LATER and "ji_scale_gone" in s.have, once=True), "跟着大缸走，解章": t(J + "活板一", 70, "灯", lambda s: "小职员丢了章" in s.done and s.part in (D, P), give="章", once=True), "还章，他盖一串陶片": t(CLERK, 12, "居", lambda s: s.has(["陶片"]), "章", once=True),
 "踩着鼓点松老瘪的铃": t(SHED, 60, "戏", lambda s: s.part in (P, E), give="铃", once=True, want=1.2), "拿那只塞了布的铃": t(SHED, 10, "居", lambda s: s.part in (P, E) and "踩着鼓点松老瘪的铃" in s.done and s.last["踩着鼓点松老瘪的铃"] != s.slept, give="铃", once=True), "铃给缸婆": t(GANG, 12, "居", lambda s: True, "铃", "陶片 陶片 陶片 陶片", once=True),
 "拉坯": t(H + "拉坯铺门口", 50, "戏", lambda s: s.pots < 1 + s.big + 2 * s.slept, give="罐子", day=2, want=1.), "说书的卖关子，变一下身": t({D: X4 + "茶馆二楼梯口", P: X4 + "茶馆二楼梯口"}, 25, "居", want=.8),
 "菜窖的手": t("sand_ji_x5/菜窖左", 15, "居", lambda s: any(i in s.bag for i in SMALL), "小", "手给的", want=.8, day=1), "摸睡着的快手": t({E: X4 + "茶馆二楼梯口"}, 35, "戏", odd, give="陶片"), "干粮还给数哥": t({D: H + "粮水铺门口"}, 20, "居", lambda s: odd(s), "干粮", once=True), "领鹅回菜摊": t({D: near(8245, 275), P: near(8245, 275)}, 60, "戏", lambda s: odd(s) and "菜" in s.bag),
 "骑粮袋": t(S4 + "粮行门口", 45, "戏", want=.7), "鼓楼的斜绳，躲滑子和灯": t(S3 + "鼓楼梯顶", 35, "灯", want=.7), "鸽子窝": t(near(6690, -619), 40, "路", lambda s: "ear_gone" in s.have, "铜珠子", "蓝石头", once=True), "蓝石头换布": t(K + "活板二", 12, "居", lambda s: stall(s, "布"), "蓝石头", "布", once=True), "风筝": t(near(7862, -2912), 25, "戏", lambda s: "ear_gone" in s.have, once=True),
 "桥墩红门": t("sand_ji_x3/药铺门口", 30, "路", once=True), "掀筐，鹅啄": t(J + "车棚梯顶", 20, "路", once=True), "湿墙后头的闸板": t(X3 + "岔渠口", 40, "路", once=True, flag="wet_wall"), "渠头水闸": t("sand_lg_an/绞盘", 30, "路", lambda s: "pump_gone" in s.have, once=True, flag="lg_sluice"),
 "坡顶那只飞碟": t(Y + "凉了的窑后门口", 75, "灯", lambda s: "ji_scale_gone" in s.have, once=True, flag="yao_lid_gone"), "抽断木头，旧土洞": t(T + "坑里洞口", 25, "路", once=True, flag="old_tunnel"),
}
FIND = {"干粮": ("sand_ji_x3/下货台左", "goods_lift"), "陶碗": ("sand_ji_x1/挂铺一上", "hatch"), "鱼干": (X1 + "短井脚", "short_well"), "罐子": (Q2 + "大缸门口", "well_lid"), "布": (F + "绳梯脚", "rope_ladder")}
for k, (at, f) in FIND.items(): THINGS["捡：" + k] = t(at, 6, "路", lambda s, f=f: s.slept and f in s.have, give=k, want=.5)
# 灯照得到的那一截路：[左, 右, 上, 下, 哪几段没有]
LAMPS = [(-780, -490, 300, 480, "ji_scale_gone", ()), (6380, 7300, 180, 420, "", (E,)), (8300, 8640, 180, 420, "", ()), (9150, 9350, 180, 480, "", ())]
LIKE = {"甲": {"路": 1.4, "戏": 1.1, "居": .9, "灯": 1.}, "乙": {"居": 1.5, "戏": .8, "路": .8, "灯": .9}, "丙": {"路": 1.3, "戏": 1.2, "居": 1., "灯": 1.}}
class S:
    def __init__(s): s.t = 0.; s.here = B.H2[0][0]; s.have = set(); s.bag = []; s.done = {}; s.last = {}; s.today = {}; s.slept = s.big = s.pots = s.fire = 0; s.wake = 0.; s.part = M; s.dry = set(); s.robs = {}; s.left = {}; s.rows = []; s.full = None; s.hand = 0; s.used = {}; s.got = {}; s.snap = []; s.choke = None; s.opened = []; s.lost = 0
    def has(s, x): return all(s.bag.count(i) >= x.count(i) for i in set(x))
    def put(s, i):
        if slots(s.bag + [i]) > ROOM: s.lost += 1; s.choke = s.choke or s.t; return
        s.bag.append(i); s.got[i] = s.got.get(i, 0) + 1
    def out(s, i, how): s.bag.remove(i); s.used.setdefault(i, {}); s.used[i][how] = s.used[i].get(how, 0) + 1
    def clock(s):
        if s.slept: x = s.t - s.wake; s.part = M if x < 180 else D if x < 420 else P if x < 660 else E
    def walk(s, at):
        path = B.way(s.here, at, s.have); d = go(s.here, s.have, SHUT)[at] * B.SLOW; lamp = 0
        for x0, x1, y0, y1, need, no in LAMPS:
            if need and need not in s.have or s.part in no: continue
            w = 0
            for a, b in zip(path, path[1:]):
                (ax, ay), (bx, by) = N[a], N[b]
                if y0 <= ay <= y1 and y0 <= by <= y1: w += max(0, min(max(ax, bx), x1) - max(min(ax, bx), x0))
            if w > 60: lamp += w / 150 * B.SLOW + 5                       # 5 = 停一下、变一下
        return d, min(lamp, d + 20)
AREA = {"huaishu": "槐树下", "zhenxi": "镇西", "yaopo": "窑坡", "shaichang": "晒场", "tukeng": "土坑", "ganji": "赶集路", "ji_s1": "集市口", "ji_s2": "西街", "ji_s3": "鼓楼", "ji_s4": "粮行街", "ji_s5": "集市东头", "ji_x": "集市底下", "qu_": "暗渠", "lg_": "凉沟"}
place = lambda at: next(v for k, v in AREA.items() if k in at)
# 想干什么，碰上谁
SAY = {"偷卖罐子的": ("偷罐子摊", "卖罐子的，西街飞碟"), "偷卖布的": ("偷布摊", "卖布的，西街飞碟"), "偷卖菜的": ("偷菜摊", "卖菜的"), "偷糖": ("碰帽子，趁她转头拿糖", "糖嫂、盖盖"), "盒子给糖嫂": ("把音乐盒给她", "糖嫂"), "糖嫂每天送的糖": ("拿今天那块糖", "糖嫂"), "大个的干粮": ("他弯腰时拿一包干粮", "大个"), "罐子给缸婆换陶片": ("罐子换陶片", "缸婆"), "咚伯要一碗热面": ("听他说想吃面", "咚伯"), "买一碗热面": ("买一碗热面", "蒸姨"), "端着面走到鼓楼": ("趁热端上鼓楼", "路人"), "咚伯一口喝干": ("看他喝面", "咚伯"), "小职员丢了章": ("听他说章没了", "小职员"), "跟着大缸走，解章": ("躲在缸影里，去桌上解章", "滚叔，西街飞碟"), "还章，他盖一串陶片": ("把章还他", "小职员"), "踩着鼓点松老瘪的铃": ("跟着鼓点松绳子", "老瘪、咚伯"), "拿那只塞了布的铃": ("拿第二只铃", "老瘪"), "铃给缸婆": ("铃换四串陶片", "缸婆"), "拉坯": ("拉一只坯", "满姨"), "说书的卖关子，变一下身": ("在台前变一下", "说书的、两位茶客"), "菜窖的手": ("放一样小东西，看它换什么", "只看见手"), "摸睡着的快手": ("他吸气就停，呼气就抽", "快手"), "干粮还给数哥": ("干粮放他脚边", "数哥"), "领鹅回菜摊": ("拿着菜领鹅", "没人要的鹅"), "骑粮袋": ("骑粮袋上房", "粮行街飞碟"), "鼓楼的斜绳，躲滑子和灯": ("顺着斜绳过去", "上头那只飞碟"), "鸽子窝": ("铜珠子换蓝石头", "鸽子"), "蓝石头换布": ("蓝石头换一块布", "卖布的"), "风筝": ("看那根线拴着什么", "没有人"), "桥墩红门": ("门缝漏光，爬进去", "郎中"), "掀筐，鹅啄": ("掀开筐", "鹅"), "湿墙后头的闸板": ("墙里有水声，抬闸板", "没有人"), "渠头水闸": ("摇绞盘开闸", "没有人"), "坡顶那只飞碟": ("堵门洞，变罐子顶住", "坡顶飞碟"), "抽断木头，旧土洞": ("抽掉断木头", "没有人")}
def table(s):
    prev = None
    print("| 分 | 在哪 | 想干什么 | 手里有什么 | 碰上谁 | 动手 |\n|---|---|---|---|---|---|")
    for k in range(40, 90):
        a, b = k * 60, k * 60 + 60; hit = [r for r in s.rows if r[2] != "走" and r[0] < b and r[0] + r[1] > a]; hand = sum(min(b, r[0] + r[1]) - max(a, r[0]) for r in hit if r[2] != "等")
        pl, do, who = [], [], []
        for r in hit:
            at = next(q[1] for q in reversed(s.snap) if q[0] <= r[0] + .01) if s.snap and r[0] >= s.snap[0][0] - .01 else ""
            if at and (not pl or pl[-1] != place(at)): pl.append(place(at))
            w, h = SAY.get(r[3], (r[3], "")); again = f"（第 {r[5]} 回）" if r[5] > 1 and r[2] not in "睡火" else ""; do.append(w + again); who += [i for i in h.split("，") if i and i not in who]
        bag = next((q[2] for q in reversed(s.snap) if q[0] < b), s.snap[0][2]); n = lambda i: bag.count(i)
        has = "、".join(i + (f"×{n(i)}" if n(i) > 1 else "") for i in dict.fromkeys(bag)) or "空"; tell = "一样" if has == prev else has; prev = has; who = [i for i in who if i != "没有人"]
        print(f"| {k} | {'、'.join(dict.fromkeys(pl)) or '路上'} | {'；'.join(do) or '赶路'} | {tell}{'。**满了**' if slots(bag) >= ROOM else ''} | {'，'.join(who)} | {f'**{hand:.0f} ←**' if hand < 20 else f'{hand:.0f}'} |")
def loot(s, k):
    n = s.robs[k] = s.robs.get(k, 0) + 1; left = s.left.setdefault(k, {"罐": ["罐子", "盐", "罐子", "陶碗"], "布": ["布", "扣子", "布", "布"] if n == 1 else ["布", "布", "布"], "菜": ["菜", "瓜干", "菜", "菜"]}[k][:])
    got = [left.pop(0) for _ in range(min(2 if k != "菜" else 3, len(left)))] + ["陶片"] * {"罐": 0, "布": 1, "菜": 3 if n < 3 else 1}[k]
    if not left: s.dry.add(k + "明")
    return got
def act(s, name, x, d, lamp):
    s.rows.append((s.t, d, "走", "去 " + x["at"][s.part].split("/")[1], lamp, 0)); s.t += d; s.here = x["at"][s.part]; new = name not in s.done; times = s.done.get(name, 0) + 1
    if name.startswith("买一碗热面"):
        for i in pay(s): s.out(i, "热面")
        s.snap.append((s.t, NOODLE, list(s.bag) + ["热面"])); s.rows.append((s.t, 12, "居", "买一碗热面", 0, times)); s.t += 12; d2, l2 = s.walk(DRUM); d2 *= 1.2; s.rows.append((s.t, d2, "戏", "端着面走到鼓楼", l2, times)); s.t += d2; s.rows.append((s.t, 10, "居", "咚伯一口喝干", 0, times)); s.t += 10; s.here = DRUM
    else:
        for i in x["take"]:
            if i == "小": i = next(j for j in SMALL if j in s.bag)
            s.out(i, name)
        g = x["give"]
        if g.startswith("偷") and len(g) == 2: got = loot(s, g[1])
        elif g == "手给的": got = [["勺", "铜珠子", "鱼干", "袜子", "腌菜"][min(s.hand, 4)]]; s.hand += 1
        else: got = g.split()
        for i in got: s.put(i)
        if name == "拉坯": s.pots += 1
        if x["flag"]: s.have.add(x["flag"])
        s.rows.append((s.t, x["sec"], x["kind"], name, 0, times)); s.t += x["sec"]
    if x["flag"]:
        q = next((g for g in B.G["actions"] if g["flag"] == x["flag"] and "of" not in g), {}); s.opened.append((s.t, name, bool(q.get("look"))))
    s.snap.append((s.rows[-1][0], s.here, list(s.bag))); s.done[name] = times; s.last[name] = s.slept; s.today[name] = s.today.get(name, 0) + 1; s.clock()
SAME = {"偷糖": "偷糖", "两个摊子": "偷卖布的", "偷卖罐": "偷卖罐子的", "偷卖布": "偷卖布的", "偷卖菜": "偷卖菜的", "骑粮袋": "骑粮袋", "掀筐": "掀筐，鹅啄", "车棚顶乱看": "掀筐，鹅啄", "说书的": "说书的卖关子，变一下身", "红门": "桥墩红门", "抽断木头": "抽断木头，旧土洞", "只坯": "拉坯", "墙洞": "菜窖的手", "撞出来": "大个的干粮", "给缸婆": "罐子给缸婆换陶片"}
def first40(s, plan):
    """照稿子走到头一觉"""
    for at, what, sec, busy, flag, test, got in [B.tag(x) for x in B.H2] + plan:
        d = go(s.here, s.have, SHUT)[at] * B.SLOW; s.t += d; s.here = at
        for g in got.replace("陶片×2", "陶片 陶片").split():
            if g == "-":
                for i in [i for i in s.bag if i not in ("音乐盒", "铜珠子")]: s.fire += ZH.get(i, 1); s.out(i, "烧")
            elif g[0] == "-":
                if g[1:] in s.bag: s.out(g[1:], "用")
            else: s.put(g)
        if s.fire >= FULL and s.full is None: s.full = s.t
        s.rows.append((s.t, sec, "旧", what, 0, 1)); s.t += sec
        for k, n in SAME.items():
            if k in what and busy: s.done[n] = s.done.get(n, 0) + 1; s.pots += n == "拉坯"; s.hand += (n == "菜窖的手") * 2
        for k, w in (("罐", "偷卖罐"), ("布", "偷卖布"), ("菜", "偷卖菜")):
            if w in what: s.robs[k] = s.robs.get(k, 0) + 1
        if flag in B.DAY["大机器"]: s.big += 1
        if flag and flag not in ("烧", "睡"): s.have.add(flag)
        if flag == "睡": s.slept = 1; s.wake = s.t; s.clock(); return
def live(s, who, end=90 * 60):
    guard = 0
    while s.t < end and guard < 400:
        guard += 1; s.clock(); reach = go(s.here, s.have, SHUT); best = None; heavy = kg([i for i in s.bag if i not in ("音乐盒", "铃", "章", "铜珠子", "蓝石头")])
        for n, x in THINGS.items():
            at = x["at"].get(s.part)
            if at is None or at not in reach or x["once"] and n in s.done or s.today.get(n, 0) >= x["day"] or not x["when"](s): continue
            if x["take"] and x["take"] != ["小"] and not s.has(x["take"]): continue
            if x["give"] and not x["take"] and slots(s.bag) >= ROOM: s.choke = s.choke or s.t; continue
            if n == "罐子给缸婆换陶片" and s.fire < FULL and who != "丙": continue
            times = s.done.get(n, 0); val = x["want"] * LIKE[who][{"面": "戏"}.get(x["kind"], x["kind"])] * (4 if not times else 1 / times ** .5)
            sc = val / (reach[at] * B.SLOW + 25)
            if best is None or sc > best[0]: best = (sc, n, x, val)
        if (s.fire < FULL and (heavy >= 12 or heavy >= 6 and reach.get(SHIP, 99) * B.SLOW < 25 or s.fire + heavy >= FULL) or s.fire >= FULL and BURN and slots(s.bag) >= ROOM - 2):
            d, l = s.walk(SHIP); s.rows.append((s.t, d, "走", "去飞船", l, 0)); s.t += d; s.here = SHIP; put = 0
            for i in [i for i in s.bag if i not in ("音乐盒", "铃", "章", "铜珠子", "蓝石头")]: put += ZH.get(i, 1); s.out(i, "烧")
            s.fire += put; s.rows.append((s.t, 25, "火", f"倒火盆（{put} 斤，火 {s.fire}/{FULL}）", 0, 1)); s.t += 25
            s.snap.append((s.t - 25, SHIP, list(s.bag)))
            if s.fire >= FULL and s.full is None: s.full = s.t
            continue
        if s.part != M and (best is None or best[3] < (.75 if s.part == E else .55)) or best is None and s.part != M:
            d, l = s.walk(INN); s.rows.append((s.t, d, "走", "去客栈", l, 0)); s.t += d + (4 if s.part != E else 0); s.rows.append((s.t, 15, "睡", f"睡第 {s.slept + 1} 觉", 0, s.slept + 1)); s.t += 15
            s.snap.append((s.t - 15, INN, list(s.bag))); s.here = INN; s.slept += 1; s.wake = s.t; s.today = {}; s.left = {}; s.dry = {k[0] for k in s.dry if k.endswith("明")}; s.dry = set(list(s.dry)[:2]); s.clock(); continue
        if best is None: s.rows.append((s.t, 20, "等", "没事做，闲逛", 0, 1)); s.t += 20; continue
        d, l = s.walk(best[2]["at"][s.part]); act(s, best[1], best[2], d, l)
mm = B.mm
def show(name, who, plan):
    s = S(); first40(s, plan); print(f"\n{name}：头一觉 {mm(s.t)}，火 {s.fire}/{FULL}{'，' + mm(s.full) + ' 烧满' if s.full else ''}，醒来包里：{' '.join(s.bag) or '空'}"); n0 = len(s.rows); bags = {}
    s.snap.append((s.t - 15, INN, list(s.bag))); live(s, who); a0 = 40
    if "--表" in A: table(s)
    print(f"  {mm(s.full) + ' 烧满' if s.full else '没烧满'}；90 分睡了 {s.slept} 觉")
    for k in range(a0, 90):
        a, b = k * 60, k * 60 + 60; hit = [r for r in s.rows if r[2] != "走" and r[0] < b and r[0] + r[1] > a]
        if "--细" in A: print(f"  {k} 分 " + "；".join(r[3] + (f"（第 {r[5]} 回）" if r[5] > 1 and r[2] not in "睡火" else "") for r in hit) + ("" if hit else "只在走路"))
    print("  十分钟   居   戏   灯   路  火盆  空走  头一回的事")
    for k in range(40, 90, 10):
        a, b = k * 60, k * 60 + 600; c = dict.fromkeys("居戏灯路火睡走", 0.); fresh = 0
        for x, n, kd, w, lamp, times in s.rows:
            o = max(0, min(b, x + n) - max(a, x))
            if not o: continue
            f = o / n if n else 0
            if kd == "走": c["灯"] += lamp * f; c["走"] += o - min(o, lamp * f)
            elif kd in c: c[kd] += o - lamp * f; c["灯"] += lamp * f
            fresh += times == 1 and kd in "居戏灯路" and a <= x < b and "捡：" not in w
        print(f"  {k}～{k+10}  " + " ".join(f"{c[q] / 60:4.1f}" for q in "居戏灯路火走") + f"   {fresh}")
    again = {k: v for k, v in s.done.items() if v >= 4}; print("  做了四回以上：" + "，".join(f"{k} {v}" for k, v in sorted(again.items(), key=lambda q: -q[1])))
    print("  最后包里：" + " ".join(f"{i}×{s.bag.count(i)}" for i in sorted(set(s.bag), key=lambda i: -s.bag.count(i))) + f"（{kg(s.bag)} 斤）")
    print("  花在哪：" + "；".join(f"{i} 得 {n}：" + "、".join(f"{h.split('，')[0]} {c}" for h, c in s.used.get(i, {}).items()) for i, n in s.got.items()))
    last = max((r for r in s.rows[n0:] if r[5] == 1 and r[2] in "居戏灯路" and "捡：" not in r[3]), key=lambda r: r[0], default=None); print("  最后一件头一回做的事：" + (f"{mm(last[0])} {last[3]}" if last else "没有"))
    g = []; z = None
    for x, n, kd, *_ in s.rows[n0:]:
        if kd not in "走等": 
            if z is not None and x - z > 45: g.append(f"{mm(z)} {x - z:.0f} 秒")
            z = x + n
    print("  空路超过 45 秒：" + "、".join(g))
    print("  包满了：" + (f"{mm(s.choke)} 起，偷到手装不下的 {s.lost} 件" if s.choke else "没有") + "；新开的路：" + "、".join(f"{mm(a)} {b}" for a, b, _ in s.opened))
    hand = [sum(max(0, min(k * 60 + 60, x + n) - max(k * 60, x)) for x, n, kd, *_ in s.rows if kd in "居戏灯路火睡旧" or kd == "旧") for k in range(40, 90)]
    tot = {q: sum(o[1] - o[4] * (o[2] != "走") for o in s.rows[n0:] if o[2] == q) / 60 for q in "居戏路"}; print("  头一觉以后一共：" + "，".join(f"{q} {v:.0f} 分" for q, v in tot.items()) + f"，灯 {sum(o[4] for o in s.rows[n0:]) / 60 + sum(o[1] for o in s.rows[n0:] if o[2] == chr(28783)) / 60:.0f} 分")
    print("  连着两分钟动手都不到 20 秒：" + ("、".join(f"{40+i}～{41+i} 分" for i in range(49) if hand[i] < 20 and hand[i + 1] < 20) or "没有"))
    run = []; best = []
    for x, n, kd, w, *_ in s.rows[n0:]:
        if kd in "走火睡" or w.startswith("捡："): continue
        if w.startswith("偷卖"): run.append((x, w))
        else: best.append(run); run = []
    best.append(run); print("  连着偷摊子四回以上：" + ("；".join(f"{mm(b[0][0])}～{mm(b[-1][0])} {len(b)} 回" for b in best if len(b) >= 4) or "没有")); return s
if __name__ == "__main__":
    cut = next(i for i, x in enumerate(B.HOLE) if x[4] == "睡") + 1
    show("甲，找路的", "甲", B.FINDER); show("乙，偷的", "乙", B.THIEF); show("丙，钻洞的", "丙", B.HOLE[:cut])
