#!/usr/bin/env python3
"""掏窝、敲罐子、湿菜三件的秒数。给 ../后半段.md 和共用笔记夹里的 交活_后半段抠细 用。只读，几秒跑完：python3 -B 后半段抠细_核.py
没进游戏跑过。人的反应、手按多久是估的，别的数从 cloud_steam 现在的数据里读。走路 150 像素一秒，再慢两成。"""
import json, random, sys
from pathlib import Path
from PIL import Image
sys.argv = ["x"]; import 路 as L
import fresh
R, N, SLOW = L.STEAM, L.N, 1.2
ALL = set(L.SHUT.values()) | {t for v in L.E.values() for _, _, t in v if t}
BIG = {"ji_scale_gone", "pump_gone", "ear_gone", "gj_drone_down"}
AT = next(b["at"] for b in L.M["blocks"] if b["id"] == "sand_qu_s1"); TUB = json.loads((R / "data/maps/sand_qu_new.json").read_text())["tub"]; V = TUB["speed"]
SP, WATER, HOME = "sand_lg_di/泉眼", "sand_ji_s1/水铺梯脚", "sand_huaishu/面铺门口"
END, TOP = AT[0] + TUB["path"][-1][0], AT[0] + TUB["path"][0][0]; drift = lambda a, b: (a - b) / V + V / 110 / 2
near = lambda d, x: min((d[k] + abs(N[k][0] - x) / 150 for k in d if k.startswith("sand_qu_x") and -1160 < N[k][1] < -1100), default=None)
def back(x, have):                       # 盆边走回面铺：图里的路两头一样，掉下去的不一样，所以从最近的点正着算
    ks = sorted((k for k in N if k.startswith("sand_qu_x") and -1160 < N[k][1] < -1100), key=lambda k: abs(N[k][0] - x))[:3]
    return min(abs(N[k][0] - x) / 150 + L.go(k, have).get(HOME, 1e9) for k in ks)
print(f"== 湿菜。木盆从 x {TOP:.0f} 漂到渠尾 x {END:.0f}，{drift(TOP, END):.0f} 秒")
for lab, s in (("第四、六天早上（菜台一左）", "sand_lg_kou/菜台一左"), ("第五、七天早上（吊篮码头边）", "sand_lg_di/筐绞盘"), ("下午（姥姥家门口）", "sand_lg_yao/姥姥家门口")):
    a = L.go(s, ALL)[SP] * SLOW; b = back(END, ALL) * SLOW; print(f"   {lab}·坐盆，闸开着：走 {a:.0f} + 漂 {drift(TOP, END):.0f} + 走 {b:.0f} = {a + b + drift(TOP, END):.0f} 秒，离水 {a + b:.0f}")
    h = ALL - {"lg_sluice"}; o = []
    for bx in TUB["berths"]:
        x = bx + AT[0]; a = near(L.go(s, h), x)
        if a: o.append((a * SLOW + drift(x, END) + b, a * SLOW, x))
    t, a, x = min(o); print(f"      闸没开，走到暗渠 x {x:.0f} 再坐盆：走 {a:.0f} + 漂 {drift(x, END):.0f} + 走 {b:.0f} = {t:.0f} 秒，离水 {a + b:.0f}")
    for nm, h in (("路全通", ALL), ("坡顶那只飞碟还没赶走", ALL - {"yao_lid_gone"}), ("只清了四台大的", BIG)):
        p, q = L.go(s, h).get(WATER), L.go(WATER, h).get(HOME); print(f"      走街上，{nm}：到水铺 {p * SLOW:.0f}，水铺到面铺 {q * SLOW:.0f}，一共 {(p + q) * SLOW:.0f}")
print("== 敲罐子：罐子摊一带能变成什么（town.gd 的 nearest；屋里的东西站在街上变不成，不算）")
P = []
for b in fresh.blocks(True):
    if b["id"].startswith("sand_ji_"):
        for p in fresh.walk(b["id"], True)["props"]:
            f = next((q for q in (R / f"art/newlook/areas/{b['id']}/props/{p['id']}.png", R / f"art/areas/{b['id']}/props/{p['id']}.png") if q.exists()), None)
            if f and p.get("mimic", True) and p.get("zone") != "indoor" and ("when" not in p or "noon" in p["when"]): w, h = Image.open(f).size; P.append((p["id"], p["at"][0] + b["at"][0], p["at"][1] + b["at"][1], w, h))
pts = [(6724, 317), (6982, 306), (7040, 304), (7110, 301), (7324, 293)]
ground = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= x <= b[0]); last = None
for x in range(6760, 7320, 2):
    c = [(max(0, px - x, x - px - w) + abs(px + w / 2 - x) * .05, i) for i, px, py, w, h in P if max(0, px - x, x - px - w) <= 56 and 6724 <= px + w / 2 <= 7324 and abs(py + h - ground(px + w / 2)) <= 8]
    n = min(c)[1] if c else "（鼓包）"
    if n != last: print(f"   x {x} 起：{n}"); last = n
print("== 掏窝：响 A 秒、静 B 秒；按住 E，手够到 0.3 + 拽 0.8，拽两下；静里动满 0.35 秒算惊一下，惊两下就醒")
def go(A, B, react, late, greedy, n=6000):
    random.seed(5); ok = clean = 0; ts = []
    for _ in range(n):
        C = A + B; t = t0 = random.uniform(0, C); hits = tugs = 0
        while tugs < 2 and hits < 2 and t - t0 < 60:
            r = max(.12, random.gauss(react, .08)); k = t % C
            t += r if greedy and k < A else C - k + r            # greedy：正响着就按；不然等下一回开头
            left = A - t % C
            if left <= 0: continue
            if left >= 1.1: t += 1.1; tugs += 1; continue
            hits += min(1.1 - left, max(0, random.gauss(late, .1))) > .35; t += left + .4
        if tugs == 2: ok += 1; clean += hits == 0; ts.append(t - t0)
    return f"成 {ok / n:.0%}（没惊着 {clean / n:.0%}）{sum(ts) / max(1, len(ts)):.0f} 秒"
for A, B in ((1.6, 1.6), (2.0, 1.2), (2.2, 1.4), (2.6, 1.4)):
    print(f"   响 {A} 静 {B}")
    for w, r, l in (("手快", .3, .25), ("平常", .45, .35), ("手慢", .7, .5)): print(f"      {w}：等开头才按 {go(A, B, r, l, False)}；听见响就按 {go(A, B, r, l, True)}")
