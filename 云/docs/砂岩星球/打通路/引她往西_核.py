#!/usr/bin/env python3
"""核 做法_引她往西.md：从水窖后门（1650）出来往东走，罐子、木板、音乐盒在哪儿碰上她、看得见几秒；掉头追音乐盒追不追得上。python3 -B 打通路/引她往西_核.py
数直接读 cloud_steam/data/flood.json 的 lure。镇坐标，镜头照她在正中、左右各 240 算；窖水路在水渠底下 150，水渠一直在画面里。她走多快：跑着不停 150，边走边看 94。"""
import json
from pathlib import Path
A = json.loads((Path(__file__).resolve().parents[4] / "cloud_steam/data/flood.json").read_text()); Q = A["lure"]
DRIFT, AHEAD, SPRING, FROM, WAVE = Q["speed"], Q["ahead"], Q["spring"], Q["from"], A["speed"]
EDDY, NEAR, WAIT, STUCK, REACH = Q["eddy"], Q["near"], Q["wait"], Q["stuck"], Q["reach"]; POP, BREATH = .9, 9.5      # 冒泡 0.9 秒（music_box.gd 的 POP），两道浪最多隔几秒
def pass_by(v):
    for name, t0, x in [(d["id"], d["after"], None) for d in Q["things"]] + [("盒", (FROM - 1650) / v, SPRING)]:
        me = 1650 + v * t0; x = x or min(me + AHEAD, SPRING); first = x; t = met = seen = 0.; still = POP if name == "盒" else 0
        while x > me - 240 and t < 20:
            t += .01; me += v * .01; x -= DRIFT * .01 if t > still else 0
            if abs(x - me) < 240: seen += .01
            if not met and me >= x: met = t; where = me
        print(f"  {name}：出门 {t0:.1f} 秒，从 {first:.0f} 起漂，{t0 + met:.1f} 秒在 x {where:.0f} 碰上她，她不停的话看得见 {seen:.1f} 秒")
for v in (150, 94): print(f"她走 {v}："); pass_by(v)
print("追：她在哪儿掉头 → 几秒赶上（跑 150）")
for back in (2400, 2600, 2834, 3200, 3700):
    box = lambda t: max(EDDY, SPRING - DRIFT * max(t - POP, 0)); start = (back - FROM) / 150; t = 0.
    while back - 150 * t > box(start + t) + NEAR: t += .05
    print(f"  {back}：{t:.1f} 秒后盒子在 {box(start + t):.0f}" + ("，在回水里打转等着" if box(start + t) == EDDY else ""))
print(f"她靠近到 {NEAR} 以内，盒子从回水漂到 {WAIT}：{(EDDY - WAIT) / DRIFT:.1f} 秒；等下一道浪最多 {BREATH} 秒；浪带到 {STUCK}：{(WAIT - STUCK) / WAVE:.1f} 秒")
print(f"从第一块石墩边上（700）够得着：差 {STUCK - 700}，够 {REACH}")
