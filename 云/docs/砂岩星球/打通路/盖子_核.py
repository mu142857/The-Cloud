#!/usr/bin/env python3
"""窑坡烟囱上那只飞碟：烟堵上以后谁过不去、清了以后近路省多少、一口烟里来不来得及。给 ../做法_第二只卡路口的飞碟.md 用，只读。python3 -B 盖子_核.py"""
from 路 import N, E, SHUT, LATER, go
LATER.clear()                                                             # 这里比的是「有它」和「没它」，烟自己画（WALL）。lid.json 的开关开着的时候，路.py 会先堵上一遍，撤掉
DOOR, SHAFT = 2461, 2030                                                  # 矮烟囱的门洞；通风井底下
ALL = set(SHUT.values()) | {t for a in E for _, _, t in E[a] if t} - {"yao_lid_gone"}      # 冲开砖墙那条近路不算在平常里，下面单独加
def smoke(x, lo, hi): return {(a, m): "烟" for a in E for m, _, _ in E[a] if N[a][1] > -300 and N[m][1] > -300 and min(N[a][0], N[m][0]) <= x <= max(N[a][0], N[m][0]) and N[a][0] != N[m][0] and max(N[a][1], N[m][1]) >= lo and min(N[a][1], N[m][1]) <= hi}
WALL = smoke(DOOR, -60, 200) | smoke(SHAFT, 480, 680)                      # 坡顶那团烟，土洞里那团烟
SHIP, SHOP = "sand_zhenxi/飞船", "sand_ji_s2/糖铺梯脚"
HAVE = {"大秤刚倒，后门没开": {"goods_stairs", "old_tunnel", "gj_drone_down", "ji_scale_gone"}}
HAVE["后门开了"] = HAVE["大秤刚倒，后门没开"] | {"hatch", "goods_lift", "ji_cellar_open"}
HAVE["全通"] = ALL
sec = lambda d, k: f"{d[k]:.0f} 秒" if k in d else "过不去"
print("糖铺到飞船，光跑")
for k, h in HAVE.items(): print(f"  {k}：平常 {sec(go(SHOP, h, SHUT), SHIP)}，堵着 {sec(go(SHOP, h, SHUT | WALL), SHIP)}")
c = {(a, m): "墙" for a in E for m, _, _ in E[a] if {"晾叶台梯口", "晾叶台梯脚"} == {a.split("/")[1], m.split("/")[1]}}
a, b = "sand_lg_di/码头东头", "sand_lg_kou/葱家门口"; print(f"备选：码头到葱家，平常 {sec(go(a, ALL, SHUT), b)}，姐妹家门口堵着 {sec(go(a, ALL, SHUT | c), b)}")
print("近路：老窑井脚 ↔ 旧渠西头，算 5 秒")
A, B = "sand_yaopo/老窑井脚", "sand_qu_x2/旧渠西头"
for k, h in HAVE.items():
    for s, t in (("sand_yaopo/坡顶", "sand_qu_s4/塌井西沿"), ("sand_yaopo/坡顶", B), (SHIP, "sand_qu_s4/塌井西沿"), (SHOP, B)):
        d, f = go(s, h, SHUT), go(B, h, SHUT); new = min(d.get(t, 1e9), d[A] + 5 + f.get(t, 1e9)); print(f"  {k} {s.split('/')[1]}→{t.split('/')[1]}：{sec(d, t)} → {new:.0f} 秒")
PUFF, LOOK, NAP, RATTLE = 2.5, 3.0, 5.5, 1.0                                # 一口烟：喷、它睁眼往下照、它睡、盖子先响（算在睡里）
TURN, EDGE = 1.1, 60                                                      # 变身；烟边到门洞几像素
print(f"一圈 {PUFF + LOOK + NAP:.0f} 秒")
for jar, x in (("裂罐子", 2550), ("歪罐子", 2400)):
    push = (abs(x - DOOR) - 26) / 45; print(f"  {jar}从 {x} 推到门洞 {push:.1f} 秒")
print(f"  罐子已经在门洞边上：走过去 {EDGE / 150:.1f} + 变身 {TURN} = {EDGE / 150 + TURN:.1f} 秒，空当 {NAP} 秒；听见盖子响才动，剩 {RATTLE} 秒，来不及")
