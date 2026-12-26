#!/usr/bin/env python3
"""把第 24 趟新加的六件塞进 从头到尾_核.py 的头两天：每一件试遍每个空当，时辰对得上、多走的路最少的那个就是它的位置。再数每五分钟几样头一回。只读。python3 -B 头两天_加第24趟_核.py"""
import contextlib, importlib.util as U, io, sys
from pathlib import Path
A = sys.argv[:]; sys.argv = [A[0]]; sys.path.insert(0, str(Path(__file__).resolve().parent))
q = U.spec_from_file_location("c", Path(__file__).with_name("从头到尾_核.py")); C = U.module_from_spec(q); q.loader.exec_module(C)
def near(x, y): return min((k for k in C.N if "长凳" not in k), key=lambda k: abs(C.N[k][0] - x) + 3 * abs(C.N[k][1] - y))
M, D, P, E = 0, 1, 2, 3
SIX = [("断角牛底下的陶片", {M: near(1122, 400), D: near(1122, 400)}, 22), ("哞叔塞一根腌菜", {M: near(7050, 957), D: near(7050, 957)}, 12), ("二坑看着面，摸他的陶片", {D: near(383, 400), P: near(383, 400)}, 14),
       ("买碗面给大坑", {P: near(370, 400)}, 40), ("敲郎中的箱子", {P: near(7985, 608)}, 16), ("碰鞭叔的尾巴", {D: near(-540, 404), E: near(-676, 407)}, 14)]
def go(plan):
    try: return C.run(plan, "", False)
    except SystemExit as e: go.why = str(e); return None
def main():
    for name, plan, n1 in (("往东", C.甲 + C.SECOND, len(C.甲)), ("往地下", C.乙 + C.SECOND_乙, len(C.乙))):
        t0 = go(plan)[0]; print(f"\n== {name}，原来 {t0 / 60:.1f} 分"); put = []
        for what, spots, sec in SIX:
            best = {}
            for i in range(1, len(plan)):
                for part, at in spots.items():
                    if (r := go(plan[:i] + [(at, what, sec, "")] + plan[i:])) is None: continue
                    row = next(x for x in r[1] if x[2].endswith("｜" + what)); day = 1 if i < n1 else 2
                    if row[1] != part or what.startswith("哞叔") and i < 6: continue
                    c = r[0] - t0 - sec
                    if day not in best or c < best[day][0] - .5: best[day] = (c, i, at, row[0], C.ZH[C.PART[part]])
            print(f"  {what}：" + ("；".join(f"第 {d} 天 {int(b[3] // 60)}:{int(b[3] % 60):02d}（{b[4]}），多走 {b[0]:.0f} 秒" for d, b in sorted(best.items())) or "碰不到"))
            ok = [b for d, b in sorted(best.items()) if b[0] <= 25]
            if ok: put.append((ok[0][1], ok[0][2], what, sec))
        full = plan[:]
        for i, at, what, sec in sorted(put, key=lambda p: -p[0]): full.insert(i, (at, what, sec, ""))
        for lab, p in (("原来", plan), ("加上（多走不超过 25 秒的才算）", full)):
            r = go(p)
            if r is None: print("  一起塞进去走不通：" + go.why); continue
            at = [(x[0], x[2].split("｜")[1]) for x in r[1] if not x[2].startswith("　")]; do = [a for a, w in at if not w.startswith("看 ") and "再偷" not in w and "睡" not in w]
            print(f"  {lab}：{r[0] / 60:.1f} 分。五分钟几样：" + " ".join(f"{k}～{sum(k * 60 <= a < k * 60 + 300 for a in do)}" for k in range(0, int(r[0] // 60) + 1, 5)))
            if p is full: print("  位置：" + "；".join(f"{int(a // 60)}:{int(a % 60):02d} {w}" for a, w in at if w in [s[0] for s in SIX]))
main()
