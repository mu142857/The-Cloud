"""大喝水的：把 云/art/sand_town/大喝水的/动/ 的几百张裁掉空的、重复的只留一张，拼成一张大图给 scripts/drinker.gd。
写 art/newlook/drinker/图.png 和 件.json。那边重出了图就再跑一次。用法：python3 -B tools/drinker_pack.py [写到哪个文件夹]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FROM = ROOT.parent / "云/art/sand_town/大喝水的/动"
TO = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "art/newlook/drinker"
WIDE = 2048
parts, seen, cut = [], {}, []

def add(f, corner):
    """一张图 → 第几件；全空的是 -1"""
    a = np.array(Image.open(f).convert("RGBA")); ys, xs = np.nonzero(a[..., 3])
    if not len(ys): return -1
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; c = a[y0:y1, x0:x1]
    key = (c.tobytes(), c.shape, corner[0] + x0, corner[1] + y0)
    if key not in seen:
        seen[key] = len(cut); cut.append(c); parts.append([0, 0, int(x1 - x0), int(y1 - y0), int(corner[0] + x0), int(corner[1] + y0)])
    return seen[key]

clips = {}
for n in ("喝", "停", "吼", "塞", "崩"):
    q = json.loads((FROM / f"{n}.json").read_text()); body, drain = q["左上"], q["泄左上"]; clips[n] = {}
    for l in ("后", "身", "网", "板", "泄"):
        fs = [FROM / n / f"{l}_{i:02}.png" for i in range(len(q["格"]))]
        if l == "泄" and not fs[0].exists(): fs = [FROM / "泄_不动.png"] * len(fs)
        lost = [f.name for f in fs if not f.exists()]
        if lost: sys.exit(f"{n} 还缺 {len(lost)} 张（{lost[0]}……），是不是正在重出？什么都没写")
        clips[n][l] = [add(f, drain if l == "泄" else body) for f in fs]
water = {n: {l: [add(FROM / "水" / f"{n}_{l}_{i}.png", (4466, -1482)) for i in range(8)] for l in ("后", "前")} for n in ("吸", "停", "吐")}
x = y = tall = 0
for i in sorted(range(len(cut)), key=lambda i: -cut[i].shape[0]):
    h, w = cut[i].shape[:2]
    if x + w > WIDE: x, y, tall = 0, y + tall, 0
    parts[i][:2] = [x, y]; x += w; tall = max(tall, h)
im = np.zeros((y + tall, WIDE, 4), np.uint8)
for (sx, sy, w, h, *_), c in zip(parts, cut): im[sy:sy + h, sx:sx + w] = c
TO.mkdir(parents=True, exist_ok=True); Image.fromarray(im).save(TO / "图.png")
(TO / "件.json").write_text(json.dumps({"_": "tools/drinker_pack.py 出的，别手改。parts：图里 x y 宽 高，镇坐标 x y。clips：每段每层每格是第几件，-1 是空的。上沿：摊平以后能走的那条线", "parts": parts, "clips": clips, "water": water,
    "上沿": json.loads((FROM / "残骸.json").read_text())["上沿"]}, ensure_ascii=False, separators=(",", ":")))
sys.path.insert(0, str(ROOT.parent / "云/tools/sand_town/大喝水的"))
from 画 import 石头
Image.fromarray(np.array(石头()).astype("uint8")).save(TO / "石头.png")
print(len(cut), "件", im.shape[1], "×", im.shape[0], f"{im.nbytes / 1e6:.0f} MB")
