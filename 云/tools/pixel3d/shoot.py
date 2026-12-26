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
    ex, ey = st.project(info["eye"])
    ex, ey = int(ex), int(ey)
    if info["eye_vis"] and c[ey, ex, 3]:
        c[ey, ex] = (*st.palette["eye"], 255)
        if c[ey, ex - 1, 3]:
            c[ey, ex - 1] = (*st.palette["skin_sh"], 255)
    bx, by = (int(v) for v in st.project(info["badge"]))
    cape = np.array(st.palette["cape"])
    for yy in (by, by + 1):
        if (c[yy, bx, :3] == cape).all():
            c[yy, bx] = (*st.palette["gold"], 255)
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
