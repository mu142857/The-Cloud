#!/usr/bin/env python3
"""核 做法_引她往西.md：从水窖后门（1650）出来往东走，三样东西从东头漂过来，在哪儿碰上她、看得见几秒；掉头追音乐盒追不追得上。python3 -B 打通路/引她往西_核.py
镇坐标，镜头照她在正中、左右各 240 算；窖水路在水渠底下 150，水渠一直在画面里。她走多快：跑着不停 150，边走边看 94。"""
DRIFT = 70; AHEAD = 300; START = {"空罐子": ("s", 0.5), "木板上的螃蟹": ("s", 3.0), "音乐盒": ("x", 2350)}      # s = 出门几秒，x = 她走到哪儿
EDDY, NEAR, WAIT, STUCK, WAVE, BREATH = 1700, 260, 1556, 724, 420, 9.5
def pass_by(v):
    for name, (k, a) in START.items():
        t0 = a if k == "s" else (a - 1650) / v; me = 1650 + v * t0; thing = me + AHEAD
        meet = (thing - me) / (v + DRIFT); seen = 480 / (v + DRIFT)
        print(f"  {name}：出门 {t0:.1f} 秒起漂，{t0 + meet:.1f} 秒在 x {me + v * meet:.0f} 碰上她，看得见 {seen:.1f} 秒")
for v in (150, 94): print(f"她走 {v}："); pass_by(v)
print("追：她在哪儿掉头 → 几秒赶上（跑 150）")
for back in (2600, 2834, 3200, 3700):
    box = lambda t: max(EDDY, 2650 - DRIFT * t); start = (back - 2350) / 150; t = 0.
    while back - 150 * t > box(start + t) + NEAR: t += .05
    print(f"  {back}：{t:.1f} 秒后盒子在 {box(start + t):.0f}" + ("，在回水里打转等着" if box(start + t) == EDDY else ""))
print(f"她靠近到 {NEAR} 以内，盒子从回水漂到 {WAIT}：{(EDDY - WAIT) / DRIFT:.1f} 秒；等下一道浪最多 {BREATH} 秒；浪带到 {STUCK}：{(WAIT - STUCK) / WAVE:.1f} 秒")
print(f"从第一块石墩边上（700）够得着：差 {STUCK - 700}，够 28")
