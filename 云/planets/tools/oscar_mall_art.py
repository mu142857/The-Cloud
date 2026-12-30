#!/usr/bin/env python3
"""奥斯卡星商业城：画图、切块、出地图数据，一条命令全出。布局只在 oscar_mall/layout.py 改。
  "/…/AI Oscar/.venv/bin/python" -B planets/tools/oscar_mall_art.py          全部
  … oscar_mall_art.py --data                                                 只出数据（图没变的时候）
出：planets/art/oscar/mall/（blocks/ 是每块的 main、near，其余是远景、金楼、水、人、前景）、planets/data/maps/oscar_mall.json、planets/data/oscar_mall_life.json"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from oscar_mall import build, layout as L, mapdata as MD, lift
def dump(p, d): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n")
def main():
    i = build.images(); blocks, m = MD.maps(); data = "--data" in sys.argv
    for (c, r), w in blocks.items():
        d = MD.ART / "blocks" / MD.bid((c, r)); dump(d / "walk.json", w)
        if not data:
            for n in ("main", "near"): i[n].crop((c * L.COL, r * L.ROW, c * L.COL + L.COL, r * L.ROW + L.ROW)).save(d / f"{n}.png")
    dump(MD.MAPS / "oscar_mall.json", m); dump(MD.PL / "data/oscar_mall_life.json", MD.life(i)[0])
    if data: return
    for n in ("天", "远", "中", "后", "塔", "水"): i[n].save(MD.ART / f"{n}.png")
    i["人"].save(MD.ART / "路人.png"); i["律"].save(MD.ART / "律师.png"); MD.dyes(i).save(MD.ART / "路人色.png")
    for n, im in i.items():
        if n.startswith("前_"): im.save(MD.ART / f"{n}.png")
    for n, f in {"轿厢": lift.cab, "轿厢_前": lift.cab_front, "配重": lift.weight, "闸门": lift.gate}.items(): f().image().save(MD.ART / f"{n}.png")
    print("ok", {n: im.size for n, im in i.items()})
if __name__ == "__main__": main()
