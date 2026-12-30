#!/usr/bin/env python3
"""金融街的人单独出图（整座城重出要好几分钟，只改人用这个）：路人.png 站着的、赶路.png 来回走的，和 data/oscar_mall_life.json 里 people 那几项。
  python3.11 -B planets/tools/oscar_mall_people.py [走] [站]      不写就两样都出；站着的要算整座城的光，一分钟左右"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from oscar_mall import mapdata as MD
from oscar_look import pack, stage
def main(which):
    p = MD.PL / "data/oscar_mall_life.json"; d = json.loads(p.read_text()); q = d["people"]
    if "走" in which: im, cell, mv = pack.walkers(); im.save(MD.ART / "赶路.png"); q.update(walk_cell=cell, walk=pack.WALK, movers=mv); print("赶路", im.size, cell)
    if "站" in which: im, cell, st = pack.stand(stage.layers()["光照"]); im.save(MD.ART / "路人.png"); q.update(cell=cell, idle=pack.IDLE, cols=pack.COLS, stand=st); print("路人", im.size, cell)
    p.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n")
if __name__ == "__main__": main(sys.argv[1:] or ["走", "站"])
