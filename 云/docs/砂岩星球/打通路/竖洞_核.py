#!/usr/bin/env python3
"""淘叔的竖洞：一拍一拍的时间表，和「第几秒动身爬得上去」。给笔记夹 稿_淘叔的竖洞.md 用。
拍子从淘叔的图里读（dredge、listen、look、idle），爬多快、落多快从 player.gd 读。没进游戏试过。只读。python3 -B 竖洞_核.py"""
import json, re
from pathlib import Path
G = Path(__file__).resolve().parents[4] / "cloud_steam"
B = json.loads((G / "art/patrol/sand_dredger/sand_dredger.json").read_text())["anims"]; P = (G / "scripts/player.gd").read_text()
num = lambda k: float(re.search(rf"const {k} := ([\d.]+)", P)[1])
CLIMB, FALL_G, MAX, JUMP = num("CLIMB_SPEED"), num("GRAVITY"), num("MAX_FALL"), num("JUMP_V")
DEEP = 155                       # 渠边 -1127.4 到窖水路 -972.6
V0 = 280                         # 泥到洞口那一下往下的快慢：图里 0.1 秒从离地 35 落到 9
BETWEEN = .2                     # 两勺当中，固定
TAIL = .3                        # 第一、二勺后头拖的稀泥多久；第三勺没有
AT, DARK, LIGHT = 8, 7, 18       # dredge 第几拍（从 0 数）：泥到洞口、头灯灭、头灯亮
GRACE = 8                        # 脚离洞沿这么近就算上来了
one = len(B["dredge"]["frames"]) / 10; REST = (len(B["listen"]["frames"]) + len(B["look"]["frames"])) / 10; LONG = len(B["idle"]["frames"]) / 10
land = (-V0 + (V0 ** 2 + 2 * FALL_G * DEEP) ** .5) / FALL_G
def muds(rest):
    """[(到洞口第几秒, 拖多久)]，一轮多长"""
    return [(k * (one + BETWEEN) + AT / 10, TAIL if k < 2 else 0) for k in range(3)], 3 * one + 2 * BETWEEN + rest
def high(t, jump):
    """动身 t 秒以后脚离底多高。jump = 先跳起来再抓梯子（起跳前蹲 0.1 秒）"""
    if not jump: return CLIMB * t
    if t < .1: return 0
    k = (JUMP - CLIMB) / FALL_G; u = t - .1
    return JUMP * u - FALL_G * u * u / 2 if u < k else JUMP * k - FALL_G * k * k / 2 + CLIMB * (u - k)
def try_at(s, rest, jump, tall=62):
    """第 s 秒动身：None = 上来了，不然 (第几秒挨砸, 那时脚多高)。她在梯子上，从脚到头 62"""
    m, turn = muds(rest); t = s
    drops = [(a + r * turn, w) for r in range(-1, 3) for a, w in m]
    while True:
        h = high(t - s, jump)
        if h >= DEEP - GRACE: return None
        for a, w in drops:
            top = V0 * (t - a) + FALL_G * (t - a) ** 2 / 2 if t >= a else -1                       # 泥头离洞口多深
            end = V0 * (t - a - w) + FALL_G * (t - a - w) ** 2 / 2 if t >= a + w else 0             # 泥尾
            if t >= a and top >= max(DEEP - h - tall, 0) and end <= DEEP - h: return t, h
        t += .01
def windows(rest, jump):
    turn = muds(rest)[1]; good = [i * .02 for i in range(int(turn / .02)) if try_at(i * .02, rest, jump) is None]; out = []
    for g in good:
        if out and g - out[-1][1] < .03: out[-1][1] = g
        else: out.append([g, g])
    return out, turn
def drop(h):
    v = y = t = 0
    while y < h: v = min(v + FALL_G * .01, MAX); y += v * .01; t += .01
    return t
if __name__ == "__main__":
    print(f"一勺 {one}，歇一口 {REST}，放宽 {LONG}；泥从洞口到底 {land:.2f} 秒；老实爬 {DEEP / CLIMB:.2f} 秒")
    for lab, rest in (("平时", REST), ("错过三回", LONG)):
        m, turn = muds(rest); print(f"\n{lab}，一轮 {turn:.1f} 秒")
        for k, (a, w) in enumerate(m):
            s = a - AT / 10; print(f"  第 {k + 1} 勺：{s:.1f} 下勺，{s + DARK / 10:.1f} 灯灭，{a:.1f} 泥到洞口，{a + land:.2f} 落地" + (f"，稀的滴到 {a + land + w:.2f}" if w else "，不拖稀的") + f"，{s + LIGHT / 10:.1f} 灯亮，{s + one:.1f} 放完")
        print(f"  歇：{3 * one + 2 * BETWEEN:.1f}～{turn:.1f}")
        for j, n in ((0, "走过去按 ↑"), (1, "先跳再抓")):
            w, _ = windows(rest, j); print(f"  {n}，动身爬得上去的：" + "、".join(f"{a:.2f}～{b:.2f}（{b - a:.2f} 秒）" for a, b in w))
        w = windows(rest, 0)[0][0]; lose = []
        for i in range(int(turn / .02)):
            r = try_at(i * .02, rest, 0)
            if r is None: continue
            t, h = r; up = t + drop(h) + 1.0; k = 0
            while w[1] + k * turn < up: k += 1
            lose.append((max(w[0] + k * turn, up) - i * .02, i * .02, t, h))
        a, b = min(lose), max(lose); print(f"  错了，从动身到下一回能动身：{a[0]:.1f}～{b[0]:.1f} 秒。最亏的是第 {b[1]:.2f} 秒动身，第 {b[2]:.2f} 秒挨砸，脚离底 {b[3]:.0f}，掉 {drop(b[3]):.2f} 秒")
        for s in (m[0][0] + land, m[1][0] + land, m[2][0] + land): r = try_at(s, rest, 0); print(f"  泥一落地（{s:.2f}）就爬：" + ("上得去" if r is None else f"第 {r[0]:.2f} 秒挨砸，脚离底 {r[1]:.0f}，也就是爬了 {r[0] - s:.2f} 秒"))
        for s in (m[0][0] + 1.0, m[1][0] + 1.0, m[2][0] + 1.0): r = try_at(s + .25, rest, 0); print(f"  等灯亮，再慢 0.25 秒（{s + .25:.2f}）：" + ("上得去" if r is None else f"第 {r[0]:.2f} 秒挨砸"))
