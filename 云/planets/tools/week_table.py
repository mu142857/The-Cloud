"""第一天到第七天，每天四段，每处有谁：照 data/world.json、day.json、pickings.json、finds.json 排，不开游戏。
  python3 -B tools/week_table.py            查：同一个人同一段在两处；哪一天和前头哪一天一样
  python3 -B tools/week_table.py 表.md      再把大表写出来
标记怎么立照 scripts/day.gd 的 _other()，谁在场照 people.gd 的 specs()。那边改了这里跟着改。
两种人：甲 = 头一天把能做的都做了，乙 = 只清了三台大机器。"""
import itertools, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
J = lambda f: json.loads((ROOT / "data" / f).read_text())
DAY = J("day.json"); PARTS = DAY["段"]; CN = dict(zip(PARTS, ("早上", "晌午", "下午", "傍晚")))
WORLD = J("world.json")["planets"]["sand"]; ALL = WORLD["residents"] + WORLD["patrols"]      # patrols 是会来回走着看东西的：大个、晌午的瞌叔
GOODS = J("pickings.json").get("day_goods", {}); FINDS = {k: v for k, v in J("finds.json").items() if isinstance(v, dict)}
OTHER = DAY["隔天"]; GROW = {k: v for k, v in DAY["攒着"].items() if k != "_"}
PLACE = {"sand_huaishu": "槐树下", "sand_zhenxi": "镇西", "sand_yaopo": "窑坡", "sand_shaichang": "晒场", "sand_tukeng": "土坑", "sand_ganji": "赶集路", "sand_lg_kou": "凉沟口", "sand_lg_yao": "凉沟腰", "sand_lg_di": "凉沟底"}
AFTER = {"tao_told": "pump_gone"}                  # 做了前头那件，后头那件一定早做过了（淘叔收工那段戏在大喝水的清掉以后才演）
HEAD = ("镇西", "槐树下", "窑坡", "晒场", "土坑", "赶集路", "集市", "暗渠", "凉沟")
SAME = {"茶客", "牛", "过路的"}                     # 本来就不止一位的
DERIVED = set(OTHER) | set(GROW) | {"slept_once"}
BASE = sorted({r[k] for r in ALL for k in ("if", "unless") if k in r} | {v for v in OTHER.values() if v} | {v[1] for v in GROW.values()} | {f for q in FINDS.values() for f in q["if"]} | {q["need"] for q in GOODS.values() if q.get("need")})
BASE = [f for f in BASE if f not in DERIVED and not f.startswith("late_")]
place = lambda a: PLACE.get(a, {"ji": "集市", "qu": "暗渠"}.get(a.split("_")[1], a) + a.split("_")[-1])

def flags(base, day):
    """第几天、做过哪些，立起来的全部标记"""
    f = set(base); slept = day - 1
    if slept > 0: f.add("slept_once")
    if slept > 0 and slept % 2 == 0: f |= {k for k, v in OTHER.items() if v == "" or v in base}
    return f | {k for k, (n, after) in GROW.items() if after in base and day >= n}

def here(f, part):
    return [r for r in ALL if part in r.get("when", PARTS) and ("if" not in r or r["if"] in f) and r.get("unless") not in f]

def twice():
    """不管先做哪样后做哪样，只要有一种做法会让同名的两位同一段都在，就算"""
    bad = []
    for a, b in itertools.combinations(ALL, 2):
        if a["name"] != b["name"] or a["name"] in SAME: continue
        both = [p for p in PARTS if p in a["when"] and p in b["when"]]
        if not both: continue
        want = {r[k] for r in (a, b) for k in ("if", "unless") if k in r}
        need = sorted({x for w in want for x in ([w] if w in BASE or w.startswith("late_") else [OTHER.get(w) or ""] if w in OTHER else [GROW[w][1]] if w in GROW else []) if x})
        hit = next(((d, c) for d in range(1, 8) for n in range(len(need) + 1) for c in itertools.combinations(need, n) if all(r in here(flags(set(c), d), both[0]) for r in (a, b)) and all(AFTER.get(x, x) in c for x in c)), None)
        if hit: bad.append((a, b, both, hit))
    return bad

FIRST = [set(), {"ji_scale_gone", "gj_drone_down"}, {"ji_scale_gone", "gj_drone_down", "pump_gone", "ji_cellar_open", "sack_rode", "clerk_asked", "tangsao_box"}, set(BASE)]
def base(who, day, i):
    if who == "乙": return {"ji_scale_gone", "pump_gone", "ear_gone"} if day > 1 else set(("ji_scale_gone", "pump_gone", "ear_gone")[:i])
    return set(BASE) if day > 1 else FIRST[i]

def spot(r): return (place(r["area"]) + ("屋里" if r.get("house") else ""), r["name"], r["at"], r.get("act", ""))
def more(b, day):
    """这天多出来的，不是人"""
    f = flags(b, day); out = []
    out += ["熟人的门推得开：" + {"door_gang": "缸婆家", "door_tao": "淘叔家", "door_che": "车马店"}[k] for k in ("door_gang", "door_tao", "door_che") if k in f]
    out += ["%s多几样货" % {"jar_seller": "罐子摊", "greens_seller": "菜摊"}.get(o, o) for n, q in GOODS.items() if day >= int(n) and (not q.get("need") or q["need"] in b) for o in q if o != "need"]
    if day > 1: out += ["路上：" + k for k, q in FINDS.items() if all(x in f for x in q["if"])]
    return out
def sheet(who): return {(d, p): sorted(map(spot, here(flags(base(who, d, i), d), p))) for d in range(1, 8) for i, p in enumerate(PARTS)}

if __name__ == "__main__":
    bad = twice(); print("同一个人同一段在两处：%d 对" % len(bad))
    for a, b, p, (d, c) in bad: print("  %s：%s %d 和 %s %d，%s，第 %d 天，做过 %s" % (a["name"], place(a["area"]), a["at"], place(b["area"]), b["at"], "、".join(CN[x] for x in p), d, "、".join(c) or "什么都没做"))
    md = ["# 砂岩星球七天大表", "", "tools/week_table.py 照数据排的，不是看游戏记的。甲 = 头一天把能做的都做了；乙 = 只清了三台大机器。街上的路人每天一样，不列。"]
    for who in "甲乙":
        S = sheet(who); M = {d: more(base(who, d, 3), d) for d in range(1, 8)}
        print("\n" + who)
        for d in range(2, 8):
            for e in range(d - 1, 0, -1):
                diff = [p for p in PARTS if S[d, p] != S[e, p]]; add = [x for x in M[d] if x not in M[e]]
                if e == d - 1 or not diff and not add: print("  第 %d 天比第 %d 天：%s%s" % (d, e, "换了人的 " + "、".join(CN[p] for p in diff) if diff else "人一个没换", "；多了 " + "、".join(add) if add else ""))
        W = {k: {} for k in S}
        for k in S:
            for a, n, x, _ in S[k]: W[k].setdefault(a, []).append("%s %d" % (n, x))
        spots = sorted({a for k in W for a in W[k]}, key=lambda a: (next((i for i, h in enumerate(HEAD) if a.startswith(h)), 99), a))
        md += ["", "## %s" % who, "", "人名后头是他站在那一块的第几像素。「同前」= 和前一天这时候一样。", "", "| 在哪 | 时段 | " + " | ".join("第 %d 天" % d for d in range(1, 8)) + " |", "|---|---|" + "---|" * 7]
        for a in spots:
            for p in PARTS:
                row = ["、".join(W[d, p].get(a, [])) or "没人" for d in range(1, 8)]
                if set(row) != {"没人"}: md.append("| %s | %s | %s |" % (a, CN[p], " | ".join("同前" if i and c == row[i - 1] else c for i, c in enumerate(row))))
        md += ["", "**这天多了什么（不算人）**", ""] + ["- 第 %d 天：%s" % (d, "、".join(x for x in M[d] if d == 1 or x not in M[d - 1]) or "没有新的") for d in range(1, 8)]
        md += ["- 路上的几样，前一天捡走了，睡一觉又有；熟人的门和多出来的货，有了以后一直在。"]
    md += ["", "## 摊子开没开（七天一样）", "", "| 摊子 | " + " | ".join(CN.values()) + " |", "|---|---|---|---|---|"]
    late = {"jar_seller": 1, "cloth_seller": 1}
    for q in WORLD["police"]["stalls"]: md.append("| %s | %s |" % (q["id"], " | ".join(("开。第二天起要等他摆好" if p == "morning" and q["owner"] in late else "开") if p in q["when"] else "收" for p in PARTS)))
    md += ["| 面铺 | 桌子摆着，人在屋里 | 开 | 开 | 桌子收了 |", "| 大缸茶铺 | 开。第二天起当面掀盖子 | 开 | 开 | 盖着盖子 |", "| 灯笼棚 | 没挂 | 没挂 | 挂着灯笼 | 点着 |"]
    for q in J("maps/sand_ji.json")["keepers"]: md.append("| %s | %s |" % (q["shop"], " | ".join("开" if p in q["when"] else "没人守" for p in PARTS)))
    if len(sys.argv) > 1: Path(sys.argv[1]).write_text("\n".join(md) + "\n"); print("写好了", len(md), "行")
