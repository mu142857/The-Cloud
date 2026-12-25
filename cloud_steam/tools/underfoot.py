#!/usr/bin/env python3
"""每条路是什么料子：沙（松的，踩上去陷一点、留脚印）、土（踩实的街）、石（石板、石台阶）。
  python3 -B tools/underfoot.py      写 data/underfoot.json，scripts/underfoot.gd 读；再念一遍各种料子有多长、哪些路没管
路的号 = 块#第几条，和 data/ground_new.json 一样。没写进来的（木板、屋顶、屋里、桥）脚底下没有反应，它们有自己的那一套（hang.gd、touch.gd）。
哪条是哪种是照着图一条条看的：重画了地面、改了走线，要重看重跑。"""
import collections, json
from pathlib import Path
import fresh
R = Path(__file__).resolve().parents[1]
# 块: (这一块里没点名的是什么, {料子: [点名的几条]})。料子写 None = 不管
T = {
    "sand_ganji": ("沙", {}), "sand_ji_s5": ("沙", {}), "sand_qu_s1": ("沙", {}), "sand_qu_s2": ("沙", {}), "sand_qu_s3": ("沙", {}), "sand_qu_s4": ("沙", {}),
    "sand_zhenxi": ("土", {"沙": [0, 1, 2, 14]}), "sand_huaishu": ("土", {None: [6, 9, 39, 42, 45, 46, 47]}), "sand_yaopo": ("土", {None: [3, 5, 14]}), "sand_tukeng": ("土", {None: [1]}),
    "sand_ji_s1": ("石", {"沙": [0, 1, 2]}), "sand_ji_s2": ("石", {}), "sand_ji_s3": ("石", {}), "sand_ji_s4": ("石", {}),
    "sand_ji_x2": ("沙", {"石": [22]}), "sand_ji_x3": ("沙", {"石": [34, 35, 39]}), "sand_ji_x4": ("沙", {}),
    "sand_qu_x1": ("石", {"土": [6]}), "sand_qu_x2": ("石", {"土": [5, 6, 10, 11]}), "sand_qu_x3": ("石", {"土": [6, 12]}), "sand_qu_x4": ("石", {"土": [5]}),
}
if __name__ == "__main__":
    G = json.loads((R / "data/ground_new.json").read_text())["paths"]; out, L, skip = {}, collections.Counter(), collections.Counter()
    for b in fresh.blocks(True):
        base, named = T.get(b["id"], (None, {})); who = {i: k for k, q in named.items() for i in q}
        for i, p in enumerate(fresh.walk(b["id"], True)["paths"]):
            q = p["points"]; n = abs(q[-1][0] - q[0][0]); uid = f"{b['id']}#{int(p.get('no', i))}"
            if p["kind"] not in ("walk", "stairs") or p.get("house"): skip[p["kind"] + ("（屋里）" if p.get("house") else "")] += n; continue
            k = who.get(i, base)
            if p["kind"] == "stairs" and k == "沙": k = "石"                  # 沙地上的台阶是石头砌的
            if k is None: skip[b["id"] + " 没点名"] += n; continue
            assert uid in G, uid; out[uid] = k; L[k] += n
    (R / "data/underfoot.json").write_text(json.dumps({"_comment": "tools/underfoot.py 写的，别手改。每条路脚底下是什么料子，scripts/underfoot.gd 读", "paths": out}, ensure_ascii=False, indent=0) + "\n")
    print("管了", {k: round(v) for k, v in L.items()}, len(out), "条"); print("没管", {k: round(v) for k, v in skip.items() if v})
