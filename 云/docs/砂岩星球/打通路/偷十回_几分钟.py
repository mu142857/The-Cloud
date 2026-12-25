#!/usr/bin/env python3
"""偷的人几分钟烧满火盆：三家改完以后，灯也算进去。python3 -B 偷十回_几分钟.py（几秒，只读）。路和每件事几秒全用 从头再走_核.py 的；每家一回拿什么，照 偷十回_量.py 的中等手凑成整件"""
import contextlib, copy, importlib.util, io, re
from pathlib import Path
q = importlib.util.spec_from_file_location("zou", Path(__file__).with_name("从头再走_核.py")); M = importlib.util.module_from_spec(q); q.loader.exec_module(M)
KEEP, W0 = copy.deepcopy(M.ECO), dict(M.W); C = lambda: M.ECO["planets"]["canyon"]["people"]["cloth_seller"]
def go(name, take, again, new=False, shard=2, full=24, times=6):
    """take = 每家一回拿哪几件；again = 火没满，回去再做什么（一轮一轮）"""
    M.ECO = copy.deepcopy(KEEP); M.W = {**W0, "shard": shard, "button": 1}; M.FULL = full
    if new: C()["stock"] = {"cloth": 3, "button": 1}; C()["purse"] = {"shard": 8}
    def grab(box, most=4):
        k = "菜" if "greens" in box else "布" if "cloth" in box else "罐"; out = []
        for i in take[k]:
            i = i if box.get(i, 0) > 0 else next((j for j in box if box[j] > 0), None)
            if i: box[i] -= 1; out.append(i)
        return out
    M.grab = grab; plan = M.THIEF + again * times; o = io.StringIO()
    M.run.__globals__["go"] = M.go
    with contextlib.redirect_stdout(o): M.run("偷的", plan)
    t = o.getvalue(); fires = re.findall(r"（(\d+) 斤，火 (\d+)）", t); m = re.search(r"(\d+:\d\d) 烧满", t)
    if times == 1: print(f"{name}：做完是 {re.search(r'到 (.+?)，火', t).group(1)}"); return
    need = next((i + 1 for i, f in enumerate(fires) if int(f[1]) >= full), 0)
    print(f"{name}：{m.group(1) if m else '没烧满'}，倒了 {need} 趟，头一趟 {fires[0][0]} 斤")
NOW = {"罐": ["shard"], "布": ["shard", "shard"], "菜": ["shard", "greens", "melon_strip", "shard", "greens", "shard"]}
NEW = {"罐": ["jar", "salt"], "布": ["cloth", "button", "shard"], "菜": NOW["菜"]}
GOOD = {"罐": ["jar", "clay_bowl", "salt"], "布": ["cloth", "cloth", "button", "shard"], "菜": NOW["菜"]}
pot, steal = [M.POT, M.FIRE(.5)], [M.rob("菜", .5), M.rob("罐", 1), M.FIRE(0)]
if __name__ == "__main__":
    old = {k: ["shard"] * 4 for k in "罐布"} | {"菜": ["shard", "greens", "melon_strip", "shard"]}
    go("原来估的（一回四件，不算灯）", old, pot)
    for n, a in (("不够就去拉坯", pot), ("不够就回去再偷", steal)):
        go(f"现在，{n}", NOW, a); go(f"改完，{n}", NEW, a, True); go(f"改完，手好的，{n}", GOOD, a, True)
        go(f"改完，陶片在火盆里只算 1 斤，{n}", NEW, a, True, 1)
    go("改完，要是火盆得等三台大机器都清了才点得满", NEW, M.WELL + M.CANAL + [M.GATE] + M.PUMP + M.EAR + [M.FIRE(.5)], True, times=1)
