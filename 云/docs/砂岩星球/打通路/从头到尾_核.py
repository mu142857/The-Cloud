#!/usr/bin/env python3
"""从出飞船到三台清完、睡一觉、再走一天，一分钟一分钟。python3 -B 打通路/从头到尾_核.py [甲|乙]
路、堵着的地方、谁在哪、天的四段，都读游戏里现在的。赶路照跑 150 再乘 SLOW；每件事做几秒是估的，没人试过。
人：离她走的线左右 240、上下 130 以内，算这一屏看得见。天照 day.gd：第一天每清一台走一段，一段最少待「最少几分钟」，没到先欠着；三台清完走进客栈，一口气补到傍晚。睡过以后「几分钟一段」自己走。光走 60 秒，走完才换人。
「看」开头 = 手上没事；「端」开头 = 路上手里端着东西，赶路不算没事。"""
import heapq, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 路 import E, N, SHUT, STEAM, M, L
SLOW = 1.6; EACH = next((float(a[5:]) for a in sys.argv if a.startswith("--每段=")), None)      # 试一试睡过以后几分钟一段
PART = ["morning", "noon", "afternoon", "evening"]; ZH = dict(zip(PART, ["早上", "晌午", "下午", "傍晚"]))
W = json.loads((STEAM / "data/world.json").read_text())["planets"]["sand"]; DAY = json.loads((STEAM / "data/day.json").read_text())
AT = {b["id"]: b["at"] for b in M["blocks"] + L["blocks"]}
FOLK = [(r["name"], r["at"] + AT[r["area"]][0], r["y"] + AT[r["area"]][1], r.get("when", PART), r.get("if", ""), r.get("unless", ""), r.get("house", "")) for r in W["residents"] + W["patrols"] if r["area"] in AT]
BIG = DAY["大机器"]
def walk(s, t, have):
    d, q, p = {s: 0.}, [(0., s)], {}
    while q:
        c, n = heapq.heappop(q)
        if n == t: break
        if c > d[n]: continue
        for m, w, tag in E.get(n, []):
            k = SHUT.get((n, m)) or SHUT.get((m, n))
            if tag and tag not in have or k and k not in have: continue
            if c + w < d.get(m, 1e9): d[m] = c + w; p[m] = n; heapq.heappush(q, (d[m], m))
    if t not in d: return None
    r = [t]
    while r[-1] != s: r.append(p[r[-1]])
    return [(n, d[n]) for n in r[::-1]]
# 到哪｜做什么（开头「看」= 手上没事）｜几秒｜记了什么
FIRST = [("zhenxi/飞船", "看 出飞船", 3, ""), ("zhenxi/车马店口", "推小门，牛尾巴扫出来", 5, ""), ("huaishu/大台阶脚", "看 坯堵着大台阶", 4, ""),
 ("huaishu/拉坯铺里", "拉一只坯", 50, "拉坯"), ("huaishu/大台阶顶", "拉绳子，坯滑下去", 12, "goods_stairs"), ("huaishu/粮水铺里", "趁大个弯腰，拿一包干粮", 35, "偷干粮"),
 ("tukeng/坑里洞口", "抽断木头，土滑开", 18, "old_tunnel"), ("tukeng/坑壁梯脚", "敲湿墙，听见墙里有水", 12, "敲湿墙")]
ROAD = [("ganji/沟底", "赶集路飞碟：看它钩牛、绑绳、桥底下拽；捡桥底下的罐子", 110, "gj_drone_down")]
SCALE = [("ji_s1/水铺梯脚", "变成罐子排队，摸阿瓢的把手（或者拿罐子换）", 60, "排队的罐子"), ("ji_s1/水铺檐右", "装把手、拧开，大秤摔下来", 25, "ji_scale_gone")]
TOWN = [("ji_s1/活板一", "掀活板", 8, "hatch"), ("ji_s2/活板二", "躲西街飞碟，卖罐子的、卖布的各偷一回", 90, "偷罐子、偷布"), ("ji_s2/糖铺门口", "碰果壳帽，偷一块糖", 50, "偷糖"),      # 糖嫂晌午才出来，先去摊子

 ("ji_s3/鼓楼踏脚", "爬鼓楼，躲东街飞碟", 40, "上鼓楼"), ("ji_x3/下货台上", "拉绳结，粮包落下来", 8, "goods_lift"), ("ji_s4/粮行门口", "骑粮袋，躲粮行街飞碟", 45, "骑粮袋"),
 ("ji_s4/菜铺门口", "喷水那一下偷菜和瓜干", 40, "偷瓜干"), ("ji_x5/菜窖左", "墙洞里的手递腌菜", 15, "没人叫你去：手")]
DOOR = [("ji_x2/窖水路口", "拔门闩，出来是暗渠", 12, "ji_cellar_open")]
CANAL = [("qu_x2/深井脚", "底下那两只小耳朵：等吼声跑，拔接头", 45, "qu_ear_low"), ("qu_x3/旧渠东头", "上面那两只小耳朵，拔接头", 30, "qu_ear_high"),
 ("qu_x3/岔渠口", "抬闸板；罐口贴上去听一句", 30, "wet_wall 罐口"), ("qu_s2/深井口", "推开桌子；跟绳姨要泥袋", 25, "well_lid 泥袋"), ("qu_s4/塌井西沿", "看准它喘气，喂泥或者抢滤网", 60, "pump_gone")]
KID = [("qu_x2/淘家门口", "给小渠一块糖，换一句话", 10, "拿糖换话")]
GULLY = [("lg_yao/水帘台梯脚", "推满缸、拔塞子，大耳朵爬下来扣住", 110, "ear_gone"), ("lg_di/缝脚", "钻石缝，拿蓝石头", 25, "没人叫你去：鸽子窝"), ("lg_yao/沟底梯口", "放沟底的梯子", 8, "gully_ladder"),
 ("lg_kou/葱家门口", "看 葱爷喊别放", 6, ""), ("lg_kou/葡萄桥", "跟在滑子背后过葡萄桥，躲叶帘", 40, "葡萄桥"), ("lg_kou/吊桥西头", "等灯过去，在绳上打结", 12, "top_knot"), ("lg_kou/东崖二台尖", "拽线，风筝起来", 8, "没人叫你去：风筝"), ("lg_kou/葱家门口", "叫葱爷放绳", 10, "top_bridge")]
LIFT = [("lg_di/码头东头", "坐吊篮下集市", 20, "吊篮")]
BELL = [("ji_x3/老瘪的棚里", "踩着鼓点偷铜铃", 45, "偷铜铃")]
BOX = [("qu_x1/下西口", "音乐盒漂过去，跟到渠尾捞起来", 35, "音乐盒"), ("qu_x1/短井脚", "渠尾涨水：一块一块赶石墩往回走", 40, "渠尾涨水")]
BOX_乙 = [("qu_x1/下西口", "音乐盒漂过去，跟到渠尾捞起来（水不涨了）", 15, "音乐盒")]
ASK = [("ji_s3/鼓楼顶右", "咚伯停下鼓槌，说想吃碗热的面", 10, "咚伯要面")]
小职员 = {"morning": "huaishu/银行里", "noon": "huaishu/面铺里", "afternoon": "huaishu/大台阶顶", "evening": "zhenxi/桥西头"}      # 人跟着时辰换地方的，写成表
缸婆 = {"morning": "huaishu/缸婆家门口", "noon": "huaishu/大台阶脚", "afternoon": "huaishu/大台阶脚", "evening": "huaishu/缸婆家里"}
咚伯 = {"morning": "ji_s3/鼓楼顶右", "noon": "ji_s3/敲鼓的家二楼左", "afternoon": "ji_s3/鼓楼顶右", "evening": "ji_s3/鼓楼顶右"}
CLERK = [(小职员, "问小职员怎么了", 10, "小职员丢了章")]
GRAN = [(缸婆, "把铜铃给缸婆，换四串陶片", 8, "缸婆收铃")]
SOUP = [("huaishu/面铺里", "跟蒸姨买一碗面", 10, "买面"), (咚伯, "端着热面送到，咚伯喝干，给一张通勤卡", 15, "一碗热面")]
STAMP = [("ji_s1/活板一", "缩在大缸的棚子底下，跟到桌边解章", 60, "跟着大缸走")]
SWEET = [("ji_s2/糖铺门口", "再偷一回糖", 60, "第二回偷糖")]      # 早上她在屋里，等跟完大缸、过了晌午再去
GIVE = [(小职员, "把章还给小职员，他盖了一串", 12, "还章")]
DUSK = [("huaishu/面铺门口", "看 傍晚收摊：凳子倒扣、缸盖上草盖、瓦坯收成一垛", 10, "收摊三样")]
BED = [("ji_s3/赶集客栈二楼右", "睡一觉", 9, "睡")]
甲 = FIRST + ROAD + SCALE + TOWN + DOOR + BOX + KID + CANAL + GULLY + LIFT + BELL + BED
乙 = FIRST[:5] + [("qu_x1/渠尾", "渠尾涨水：一块一块赶石墩", 40, "渠尾涨水")] + CANAL + GULLY + LIFT + BELL + [("ji_s1/桥头岔", "从背后解开闸绳，大秤摔下来", 15, "ji_scale_gone")] + TOWN[:2] + TOWN[2:3] + TOWN[4:] + BED
AGAIN = [("ji_s4/菜铺门口", "再偷一回卖菜的", 30, "第二回偷菜"), ("ji_x5/菜窖左", "放一样上去，手换一样给你", 12, "手换东西"), ("ji_s2/活板二", "再偷鼾叔、量哥，躲飞碟", 70, "第二回偷罐子、偷布"),
 ("ji_s1/水铺梯脚", "再排一回队（要夹在满的前头）", 50, "第二回排队")]
POT = [("huaishu/拉坯铺里", "再拉一只坯；看见自己上回那只", 50, "第二只坯"), ("huaishu/粮水铺里", "再偷一回干粮", 30, "第二回偷干粮")]
TREE = [("lg_yao/晾叶台左", "看 大树后头，两姐妹分葡萄（只有晌午）", 10, "没人叫你去：树后")]
LIE = [("ji_s3/赶集客栈二楼右", "睡第二觉", 9, "再睡")]
SECOND = ASK + AGAIN + CLERK + GRAN + STAMP + SWEET + GIVE + POT + DUSK + SOUP + LIE      # 面放最后：鼓楼就在客栈旁边，送完就睡，不用空着手跑回来
SECOND_乙 = ASK + AGAIN + DOOR + BOX_乙 + CLERK + GRAN + [FIRST[5], FIRST[6]] + ROAD + STAMP + SWEET + GIVE + POT[:1] + DUSK + SOUP + LIE
def run(plan, name, loud=True):
    t = 0.; have = {"qu_x1"} - {"qu_x1"}; here = "sand_zhenxi/飞船"; part = 0; idle = 0.; idle_from = "飞船"; seen = {}; rows = []; long = []; new = {}; late = []
    slept = 0; met = {}; S = {"step": 0, "from": 0., "turn": 0., "ok": 0., "big": 0}      # 光走到第几段、这一段从几秒算起、正在变就是变完那一秒、清掉那台以后几秒起肯走、清了几台
    def day(b):
        """天走到第 b 秒"""
        nonlocal part
        while True:
            if S["turn"]:
                if b < S["turn"]: return
                part = S["step"]; S["from"] = S["turn"]; S["turn"] = 0.
            if S["step"] >= (3 if slept else S["big"]): return
            go = max(S["from"] + ((EACH or DAY["几分钟一段"]) if slept else DAY["最少几分钟"]) * 60, S["ok"])
            if b < go: return
            S["step"] += 1; S["turn"] = go + DAY["变多久"]
    def tick(a, b, who_at, what):
        """从 a 秒到 b 秒，她在 who_at"""
        day(b)
        x, y = who_at
        for n, fx, fy, when, need, no, house in FOLK:
            if PART[part] in when and (not need or need in have) and (not no or no not in have) and abs(fx - x) < 240 and abs(fy - y) < 130:
                if (n, slept) not in met: met[n, slept] = (b, part); rows.append((b, part, "　　看见 " + n + ("（在屋里）" if house else ""), who_at, 0))
    for at, what, sec, flags in plan:
        if isinstance(at, dict):                                       # 走过去这会儿他要是换了地方，就按到的时候算
            day(t); at = at[PART[part]]
        at = "sand_" + at if not at.startswith("sand_") else at
        way = walk(here, at, have)
        if way is None: sys.exit(f"{name}：{here} 走不到 {at}，前面有 {sorted(have)}")
        go = 0.; was = N[here]
        for n, d in way:
            to = N[n]; far = max(abs(to[0] - was[0]), abs(to[1] - was[1])); k = max(1, int(far // 80))
            for i in range(1, k + 1): tick(t + go, t + go + (d * SLOW - go) * i / k, (was[0] + (to[0] - was[0]) * i / k, was[1] + (to[1] - was[1]) * i / k), "")
            go = d * SLOW; was = to
        if any("渠尾" in n or "短井脚" in n for n, _ in way) and "pump_gone" not in have and way[-1][1] > 1 and any("渠尾" in a[0] for a in way) and any("短井脚" in a[0] for a in way): new.setdefault("渠尾涨水（路过）", (t, part))
        t += go; idle += go
        see = what.startswith("看 "); day(t)
        if "偷" in what and "糖" in what and PART[part] not in ("noon", "afternoon"): sys.exit(f"{name}：{int(t // 60)}:{int(t % 60):02d} {what}，可是{ZH[PART[part]]}糖嫂不在外头")
        if what.startswith("端"): idle = 0.
        if flags == "睡" and part < 3: t += DAY["补到傍晚"]["几秒"]; part = 3
        if flags in ("再睡", "收摊三样") and part < 3:                                          # 还没到傍晚：等
            was_t = t
            while part < 3: t += 1; day(t)
            rows.append((was_t, part, f"　　要等 {t - was_t:.0f} 秒才到傍晚", at, 0)); late.append((what, t - was_t))
        if not see and idle >= 45: long.append((t - idle, idle, idle_from, at))
        rows.append((t, part, f"{at.split('/')[1]}｜{what}", at, go))
        if see: idle += sec
        else: idle = 0.; idle_from = at.split("/")[1]
        t += sec
        for f in flags.split(): have.add(f); new.setdefault(flags, (t - sec, part))
        for f in flags.split():
            if f in BIG and not slept: S["big"] += 1; S["ok"] = t + DAY["再等"][f] + 8      # 8：走出镜头
        if flags == "睡": slept = 1; part = 0; S.update(step=0, turn=0., ok=0.); S["from"] = t
        here = at
    if loud:
        print(f"\n===== {name}：一共 {t / 60:.1f} 分钟")
        for a, p, s, at, g in rows: print(f"{int(a // 60):>3}:{int(a % 60):02d} {ZH[PART[p]]} {'路上 %2.0f 秒｜' % g if g else ''}{s}")
        print("\n手上没事超过 45 秒的："); [print(f"  {int(a // 60)}:{int(a % 60):02d} 起 {b:.0f} 秒，{c} → {d[5:]}") for a, b, c, d in long]
        for a, b in late: print(f"  要等天黑：{a}，{b:.0f} 秒")
        print("\n每样东西头一回在第几分钟：" + "；".join(f"{k} {v[0] / 60:.1f}（{ZH[PART[v[1]]]}）" for k, v in new.items()))
        miss = sorted({f[0] for f in FOLK} - {n for n, _ in met}); print("\n一直没碰上的人：" + "、".join(miss))
    return t, rows, met
PLACE = {"zhenxi": "镇口", "huaishu": "陶瓦镇", "yaopo": "窑坡", "shaichang": "晒场", "tukeng": "土坑", "ganji": "赶集路", "ji_s": "集市街上", "ji_x": "集市街底下", "qu_s": "暗渠上层", "qu_x": "暗渠下层", "lg_": "凉沟"}
def spot(n): return next((v for k, v in PLACE.items() if n[5:].startswith(k)), n[5:].split("/")[0])
def table(plan, name):
    """一分钟一行，贴进 从头到尾一遍.md 的那张表"""
    t, rows, _ = run(plan, name, False); do = [r for r in rows if not r[2].startswith("　")]; sec = [p[2] for p in plan]; out = ["| 分 | 天 | 在哪 | 手上在干什么 | 碰见谁 |", "|---|---|---|---|---|"]
    for k in range(int(t // 60) + 1):
        a, b = k * 60, k * 60 + 60; acts = []; where = []; part = None
        for (at, p, s, node, go), n in zip(do, sec):
            what = s.split("｜")[1]
            if at - go < b and at > a and go >= 15 and min(at, b) - max(at - go, a) >= 8: acts.append(f"赶路 {min(at, b) - max(at - go, a):.0f} 秒"); where.append(spot(node))
            if at < b and at + n > a: acts.append(what[2:] + "（只看）" if what.startswith("看 ") else what); where.append(spot(node)); part = p if part is None else part
        who = [r[2][4:].strip() for r in rows if r[2].startswith("　　看见") and a <= r[0] < b]
        who = [w.replace("（在屋里）", "") for w in who if "屋里" not in w or any("里" in r[3].split("/")[1] and a - 60 <= r[0] < b for r in do) and w[:2] in ("满姨", "大个", "老瘪")]
        who = [w.replace("看见 ", "") for w in who]
        if part is None: part = next((r[1] for r in rows if r[0] >= a), 0)
        out.append(f"| {k} | {ZH[PART[part]]} | {'、'.join(dict.fromkeys(where))} | {'；'.join(dict.fromkeys(acts))} | {'、'.join(who)} |")
    return "\n".join(out)
if __name__ == "__main__":
    pick = [a for a in sys.argv[1:] if a[:2] != "--"] or ["甲", "乙"]
    if "表" in pick: print(table(甲 + SECOND, "甲")); print(); print(table(乙 + SECOND_乙, "乙")); sys.exit()
    if "甲" in pick: run(甲 + SECOND, "甲 往东走")
    if "乙" in pick: run(乙 + SECOND_乙, "乙 往地下走")
