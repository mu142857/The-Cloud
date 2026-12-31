#!/usr/bin/env python3
"""奥斯卡星商业城：画图、切块、出地图数据，一条命令全出。走路的布局只在 oscar_mall/layout.py 改，画面在 oscar_look/（west 西边、ground 街和广场、east 东边和下层）。
  python3 -B planets/tools/oscar_mall_art.py          全部（人物走路要 scipy，AI Oscar 的 .venv 里没有，用系统的 python3）
出：planets/art/oscar/mall/（blocks/ 是每块的 main、near，其余是远景、金楼、水、人、前景、会动的小东西）、planets/data/maps/oscar_mall.json、planets/data/oscar_mall_life.json
2026-12-30 以前的旧画法（oscar_mall/build.py 那一批）不再用，旧图在 art/oscar/mall/_旧版/。"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from oscar_mall import layout as L, mapdata as MD
from oscar_look import pack
def dump(p, d): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n")
def main():
    i = pack.images(); blocks, m = MD.maps()
    for (c, r), w in blocks.items():
        d = MD.ART / "blocks" / MD.bid((c, r)); dump(d / "walk.json", w)
        for n in ("main", "near"): i[n].crop((c * L.COL, r * L.ROW, c * L.COL + L.COL, r * L.ROW + L.ROW)).save(d / f"{n}.png")
    dump(MD.MAPS / "oscar_mall.json", m); dump(MD.PL / "data/oscar_mall_life.json", MD.life(pack.life(i)))
    f = pack.files(i); [im.save(MD.ART / f"{n}.png") for n, im in f.items()]
    print("ok", {n: im.size for n, im in f.items()})
if __name__ == "__main__": main()
