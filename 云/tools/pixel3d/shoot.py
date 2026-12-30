"""出巡警的帧：python3 shoot.py 动作名 [输出目录]"""
import sys, json, os
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import p3d, cop, poses

W, H, ANCHOR = 80, 72, (36, 67)


def frame(st, pose):
    info = cop.build(st, pose)
    c, n, ids = st.shoot()
    ex, ey = map(int, st.project(info["eye"]))
    for j, row in enumerate(("ab.......", "bbccbaa..", "bcceeecca", "acceeecba", ".bccccba.", "..abba...")):
        for i, key in enumerate(row):
            x, y = ex+i-4, ey+j-2
            if key != "." and c[y,x,3]:
                color = {"a":(163,83,32), "b":(235,154,46), "c":st.palette["eye"], "e":st.palette["shadow"]}[key]
                c[y,x] = (*color,255)
    return c, n


def sheet(name, out):
    st = p3d.Stage(W, H, ANCHOR)
    cop.materials(st)
    fr = poses.ANIMS[name]()
    C = Image.new("RGBA", (W * len(fr), H))
    N = Image.new("RGBA", (W * len(fr), H))
    for i, p in enumerate(fr):
        c, n = frame(st, p)
        C.paste(Image.fromarray(c), (i * W, 0))
        N.paste(Image.fromarray(n), (i * W, 0))
    os.makedirs(out, exist_ok=True)
    C.save(f"{out}/{name}.png")
    N.save(f"{out}/{name}_n.png")
    print(name, len(fr), "帧")


if __name__ == "__main__":
    out = sys.argv[2] if len(sys.argv) > 2 else str(Path(__file__).resolve().parents[2] / "art/characters/police_3d")
    for nm in sys.argv[1].split(","):
        sheet(nm, out)
