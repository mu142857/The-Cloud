#!/usr/bin/env python3
"""四种人（偷的、瞎逛的、买的、只睡觉不偷不买的）火盆几分钟烧满，照改过的偷东西算。python3 -B 四种人_核.py [--细]（十几秒，只读）给 ../四种人重算.md 用。
路和每件事几秒全用 从头再走_核.py 的；一回偷到什么照 偷十回_量.py 的中等手；路上捡的照 cloud_steam/data/finds.json"""
import contextlib, copy, io, json, re, sys
with contextlib.redirect_stdout(io.StringIO()):
    import importlib.util as U
    from pathlib import Path
    q = U.spec_from_file_location("zou", Path(__file__).with_name("从头再走_核.py")); M = U.module_from_spec(q); q.loader.exec_module(M)
s, near = M.s, M.near; P = M.ECO["planets"]["canyon"]["people"]; M.W["button"] = 1
P["cloth_seller"]["stock"] = {"cloth": 3, "button": 1}; P["cloth_seller"]["purse"] = {"shard": 8}      # 主对话定的：布三块、扣子一颗
SIX = ["shard", "greens", "melon_strip", "shard", "greens", "shard"]
# 头一回各拿什么：偷十回_量.py 算的平均件数、斤数凑成整件。游戏里 = pickings.json 现在的数；稿子 = 偷十回.md（好东西摆包口，灯近了不开包）
SETS = {"游戏里": {"生手": {"罐": [], "布": ["shard"], "菜": SIX[:5]}, "中等": {"罐": ["shard"], "布": ["cloth", "button", "shard"], "菜": SIX}, "熟手": {"罐": ["shard", "salt"], "布": ["cloth", "button", "shard", "shard"], "菜": SIX}},
 "稿子": {"生手": {"罐": ["jar"], "布": ["cloth", "button"], "菜": SIX}, "中等": {"罐": ["jar", "salt"], "布": ["cloth", "button", "shard"], "菜": SIX}, "熟手": {"罐": ["jar", "clay_bowl", "salt"], "布": ["cloth", "cloth", "button", "shard"], "菜": SIX}}}
TAKE = SETS["游戏里"]["中等"]
take = TAKE
def grab(box, most=4):
    k = "菜" if "greens" in box else "布" if "cloth" in box else "罐"; out = []
    for i in take[k]:
        i = i if box.get(i, 0) > 0 else next((j for j in box if box[j] > 0), None)
        if i: box[i] -= 1; out.append(i)
    return out
M.grab = grab
F = json.loads((M.STEAM / "finds.json").read_text())
SPOT = {"干粮": "sand_ji_x3/下货台左", "碗": "sand_ji_x1/挂铺一上", "鱼干": "sand_qu_x1/短井脚", "罐子": "sand_qu_s2/大缸门口", "布": "sand_zhenxi/绳梯脚"}
pick = lambda k, sec=6: s(SPOT[k], "捡：" + k, sec, got=F[k]["item"], see=1)
FINDS = [pick("干粮"), pick("碗", 9), pick("鱼干", 11), pick("罐子"), pick("布")]
BACK = s("sand_ji_s3/赶集客栈里", "过了晌午进客栈，再睡一觉", 15, 1, "睡", see=.5)
OVER = [s("sand_ji_s1/活板一", "看见木闸上的绳子，解开，大秤从背后摔下来", 25, 1, "ji_scale_gone", see=.5), s("sand_ji_x2/窖水路口", "拔门闩", 20, 1, "ji_cellar_open")]
def legal(name, plan):
    """照游戏里的规矩筛一遍：坯一共拉得了几只看清了几台、睡了几觉（pot_wheel.gd 的 can_make）；路没打通，那样东西就没有（finds.json 的 if）；睡过才有"""
    have, big, slept, pots, out, no = set(), 0, 0, 0, [], []
    for x in plan:
        if "坯" in x[1] and "jar" in x[5]:
            if pots > big + 2 * slept: no.append("坯"); continue
            pots += 1
        if x[1].startswith("捡：") and (not slept or not set(F[x[1][2:]]["if"]) <= have): no.append(x[1][2:]); continue
        have.add(x[4]); big += x[4] in M.BIG; slept += x[4] == "睡"; out.append(x)
    if "--细" in sys.argv and no: print("  拿不着，去掉了：", "、".join(sorted(set(no))))
    return out
def show(name, plan, who="买的"):      # 名字写「买的」，从头再走_核.py 才会烧满就停
    o = io.StringIO(); plan = legal(name, plan)
    with contextlib.redirect_stdout(o): M.run(who, plan)
    t = o.getvalue(); f = re.findall(r"（(\d+) 斤，火 (\d+)）", t); m = re.search(r"(\d+:\d\d) 烧满", t); n = next((i + 1 for i, x in enumerate(f) if int(x[1]) >= M.FULL), 0); b = re.search(r"到 (\d+:\d\d)", t)
    print(f"{name}：{(m.group(1) + ' 烧满') if m else '没烧满，做完是 ' + b.group(1)}，倒了 {n or len(f)} 趟（{'、'.join(x[0] for x in f[:n or None])} 斤），睡了 {t.split(' 烧满')[0].count('睡一觉，')} 觉")
    if "--细" in sys.argv: print(t)
POT, FIRE, rob = M.POT, M.FIRE, M.rob
THIEF = M.THIEF; MORE = [rob("菜", .5), rob("罐", 1), FIRE(0)]
DAY = [BACK] + FINDS + [POT, POT, FIRE(.5)]                          # 睡醒，一路捡回飞船，拉两只坯，倒，再回去睡
SLEEP = M.LAND + M.SHOP(0) + M.UP + [x for x in M.ROAM[len(M.LAND + M.SHOP(1) + M.UP):] if "稀泥" not in x[1] and "推泥袋" not in x[1]]
cut = next(i for i, x in enumerate(SLEEP) if x[4] == "ear_gone"); SLEEP = SLEEP[:cut]
SLEEP = SLEEP + M.PUMP + M.EAR + [M.LIFT] + OVER + [M.s("sand_ji_s3/赶集客栈里", "铺盖铺开了，睡一觉", 15, 1, "睡", see=.5)] + DAY[1:] + DAY * 4
cutb = [i for i, x in enumerate(M.BUYER) if x[4] == "烧"][2] + 1; BUYER = M.BUYER[:cutb] + DAY * 4
WELL2 = THIEF[:-len(M.LIDS) - 1] + M.WELL + M.CANAL + M.PUMP + [M.GATE, FIRE(.5)]
if __name__ == "__main__":
    for which, T in SETS.items():
        for nm, take in T.items():
            show(f"偷的，{which}，{nm}，不够就去拉坯", THIEF + [POT, FIRE(.5)] + MORE * 2); show(f"偷的，{which}，{nm}，不够就回去再偷", THIEF + MORE * 2); show(f"瞎逛的，{which}，{nm}", M.ROAM + [pick("鱼干", 11), pick("罐子"), pick("布"), POT, POT, FIRE(.5)] + MORE)
    take = TAKE
    show("买的，不捡路上的", M.BUYER); show("买的，睡醒一路捡", BUYER)
    show("只睡觉的，拉坯，路上看见就捡", SLEEP); show("只睡觉的，只捡不拉坯", [x for x in SLEEP if x is not POT]); show("只睡觉的，只拉坯不捡", [x for x in SLEEP if "捡：" not in x[1]])
    print("\n让偷的人长一点")
    show("听见井里吼，先走一趟暗渠再回来", WELL2 + [POT, FIRE(.5)]); FULL_ = M.FULL; M.FULL = 999
    show("大机器倒一台，窗露一扇：三台都清完", THIEF + M.WELL + M.CANAL + [M.GATE] + M.PUMP + M.EAR + [M.LIFT, BACK, FIRE(.5)]); M.FULL = FULL_
