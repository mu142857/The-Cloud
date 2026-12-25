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
# 门洞里只有一只、烟憋着的那几秒，罐子往外退，顶着她退（lid.gd 的 _squeeze）：她会不会给挤进那堵墙。数全读 lid.json，动法照抄
import json
from 路 import STEAM
L_ = json.loads((STEAM / "data/lid.json").read_text()); (x0, _, x1, _), (FULL_, KEEP), GRACE, SEAT = L_["walls"][0], L_["slip"], L_["grace"], L_["door"][0]
WIDE, HALF = {-1: 18, 1: 26}, 5                                            # 歪罐、裂罐身子多宽（touch_suiwapo_new.json 的 tight）；她半个身子
def squeeze(out, x, press, dt=1 / 60, late=0.):
    """从 x 站着，烟憋 GRACE 秒。press：几秒以后开始往里顶（None = 不动）。回：离墙最近几像素、一帧最多挪几像素、最后站哪、给往里拽过几像素"""
    slip, t, near, hop, pulled, side, v = 0., late, 1e9, 0., 0., 1. if out > 0 else .5, 0.
    edge = x1 + HALF if out > 0 else x0 - HALF
    while t < GRACE:
        t += dt; was = x
        if press is not None and t > press: v = min(v + 500 * dt, 150); x -= out * v * dt
        if (x - edge) * out < 0: x, v = edge, 0.                           # 撞着墙：player 自己走不进去
        step = FULL_ / GRACE * 2 * dt if t % .4 < .2 else 0.; d = (x - SEAT) * out; room = (d - WIDE[out] / 2 - 3) / side
        high = out > 0 or L_['door'][1] - 14 * slip / FULL_ - 20 < 125.6 - 2      # 西边那只还没从洞里露出来，够不着她（她站的坡面 125.6，歪罐高 20）
        if high and slip + step >= room - 1 and room > -10:
            if v: step *= KEEP
            to = SEAT + out * ((slip + step) * side + WIDE[out] / 2 + 3); hop, v = max(hop, abs(to - x)), 0.
            pulled = max(pulled, (x - to) * out); x = to
        slip = min(slip + step, FULL_); near = min(near, (x - edge) * out)
    return near, hop, x, pulled
print(f"罐子顶着她退：墙 {x0}～{x1}，烟憋 {GRACE} 秒")
for out, name in ((1, "东边，裂罐"), (-1, "西边，歪罐")):
    edge = x1 + HALF if out > 0 else x0 - HALF; got = [squeeze(out, edge + out * k / 4, pr, dt, late) for k in range(0, 200) for pr in (None, 0, .3, .8, 1.5) for dt in (1 / 60, 1 / 30) for late in (0., .1)]
    n = min(g[0] for g in got); print(f"  {name}：试了 {len(got)} 种站法，身子离墙最近 {n:.1f} 像素（0 = 贴着，负的 = 挤进去了），{'没挤进去' if n >= 0 else '挤进去了！'}；一帧最多挪 {max(g[1] for g in got):.1f}；往里带过最多 {max(g[3] for g in got):.1f}；退完离门洞 {max(abs(squeeze(out, edge + out * 3, pr)[2] - SEAT) for pr in (None, 0)):.0f}（变身要在 {L_['near']} 以内）")
print(f"  从烟开始憋算，{GRACE} 秒内开始变身都来得及（正变到一半它等她）")
