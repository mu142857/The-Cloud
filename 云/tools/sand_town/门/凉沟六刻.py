"""凉沟四间的六刻。屋外那面画在崖上，进屋是屋里那张从门边露出来。python3 -B 凉沟六刻.py 出图.png [--旧] [--看 秒,…] 块/屋 …
画面用 cloud_steam/tools/lianggou_look.py，她和门的钟用 六刻.py"""
import sys, os
from pathlib import Path
A = sys.argv[1:]; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.argv = ["x"] + [a for a in A if a == "--旧"]
import 六刻 as S
import numpy as np
from PIL import Image
sys.argv = ["x", "-", "0", "0", "--没吊篮"]; import lianggou_look as L
T = [float(v) for v in A[A.index("--看") + 1].split(",")] if "--看" in A else [-9., .24, .4, 1.6, -.36, -.62]
def bare(h, cam, room): L.CX, L.CY, L.room = cam[0] - L.AT[0], cam[1] - L.AT[1], room; return np.array(L.shot()).astype(float)
def moment(h, q):
    x = h["x"] - 240; r = h["rooms"][0]; cam = [int(round(x + ((r[0] + r[2]) / 2 - 240 - x) * .55 * S.sm(0, 1, q["dim"]))), int(round(h["y"] - 203))]
    out, ins = bare(h, cam, ""), bare(h, cam, h["h"]); room = np.array(S.pic(h["dir"] / "室内.png").convert("RGBA")); fr = np.array(S.pic(h["dir"] / "前墙.png").convert("RGBA")); ox, oy = h["at"][0] - cam[0], h["at"][1] - cam[1]
    def at(img):
        c = Image.new("RGBA", (480, 270)); c.paste(Image.fromarray(img), (ox, oy)); return np.array(c)
    solid = np.maximum(at(room)[..., 3], at(fr)[..., 3]) > 127; x0, y0, x1, y1 = [int(v) - cam[i % 2] for i, v in enumerate(h["hole"])]; hole = np.zeros((270, 480), bool); hole[y0:y1, x0:x1] = True
    a = S.draw_her(q); b = q["body"]; me = Image.new("RGBA", (480, 270)); me.paste(Image.fromarray(a.astype(np.uint8)), (int(b.px) - 92 - cam[0] + int(q["dx"]), int(b.py) - 100 - cam[1])); me = np.array(me); m = me[..., 3] > 127; col = me[..., :3] * q["mul"]
    if q["open"] <= S.NONE: g = np.zeros((270, 480))
    elif q["open"] >= 1: g = np.ones((270, 480))
    elif S.MODE: g = S.shares(h, q["open"], room, -ox, -oy, 480, 270)[0]
    else: k = [int(v) - cam[i % 2] for i, v in enumerate(q["hole"])]; g = np.zeros((270, 480)); g[k[1]:k[3], k[0]:k[2]] = 1
    much = 0. if q["open"] <= S.NONE else float(g[solid].mean()) if S.MODE else S.sm(0, 1, q["dim"])
    if q["behind"]: f = at(fr)[..., 3] > 127; ins[m & ~f] = col[m & ~f]; w = m & hole; out[w] = col[w]
    im = out + (ins - out) * (g * (solid | (ins != out).any(-1)))[..., None]
    if S.MODE:
        full = S.veil(h, cam, 1., None); d = full.min(axis=(0, 1)); light = ((full - d) / np.maximum(1 - d, 1e-6)).clip(0, 1) * np.maximum(g, hole & (q["open"] > S.NONE))[..., None]; v = 1 - much * (1 - d) * (1 - light)
    else: v = S.veil(h, cam, much, None)
    if not q["behind"]: im[m] = col[m]; v[m] = 1
    return (im * v).round().clip(0, 255).astype(np.uint8), cam
rows = []
for key in [a for a in A[1:] if "/" in a]:
    h = S.house(key); go = S.Go(h); r = []
    for t in T: im, cam = moment(h, S.at(go, t)); x = int(h["x"]) - cam[0] - 110; r.append(Image.fromarray(im).crop((x, 86, x + 220, 216)))
    rows.append(r)
W = Image.new("RGB", (len(T) * 223, len(rows) * 133)); [W.paste(im, (i * 223, j * 133)) for j, r in enumerate(rows) for i, im in enumerate(r)]; W.resize((W.width * 2, W.height * 2), 0).save(A[0])
