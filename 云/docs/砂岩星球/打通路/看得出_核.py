#!/usr/bin/env python3
"""从居民跟前跑过去一趟，正好看见他做招牌动作的机会有几成。给共用笔记夹 交活_看得出谁能动手 用。
她不停步，一秒 150 像素（player.gd）；镜头横着 480，所以人从进画面到出画面 3.2 秒。招牌动作隔几秒来一回，照 world.json 的 idle、times 和 art/patrol 的格数算。
机会 = (3.2 + 动作几秒) / 一圈几秒，最多十成。大概几回 = 机会倒过来。没算飞碟来了人都停住，也没算屏幕上别的东西抢眼。只读。python3 -B 看得出_核.py"""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[4] / "cloud_steam"; W = json.loads((R / "data/world.json").read_text())["planets"]["sand"]; SEE = 480 / 150
ZH = {"morning": "早", "noon": "晌", "afternoon": "下", "evening": "傍"}
rows = {}
for r in W["residents"]:
    f = R / f"art/patrol/{r['who']}/{r['who']}.json"
    if not f.exists(): continue
    A = json.loads(f.read_text())["anims"]; n = lambda a: len(A[a]["frames"]) * .1 if a in A else 0
    base = r.get("base", "idle"); act = r.get("act")
    if act and act in A:
        a = n(act) * r.get("times", 1); T = a + n(base) * r.get("idle", 1); p = min(1, (SEE + a) / T); s = f"{act} {a:.1f}秒，一圈{T:.0f}秒，{p:.0%}，约{1 / p:.1f}回"
    else: s = f"没有招牌动作（{base}）"
    rows.setdefault(r["who"][5:] + " " + r["name"], []).append("".join(ZH[w] for w in r.get("when", ZH)) + ("屋里" if r.get("house") else "") + " " + r["area"][5:] + "：" + s)
for k, v in rows.items(): print(k); [print("   ", x) for x in v]
