"""大喝水的：把 云/art/sand_town/大喝水的/动/ 的几百张裁掉空的、重复的只留一张，拼成一张大图给 scripts/drinker.gd。
写 art/newlook/drinker/图.png、件.json、小件.png（泥袋、拧着的网）、石头.png。松了一扣、两扣的网也是一格一格出的：用 sand-key 的画法，照那一格的脏和歪，再多歪 8 度、16 度。那边重出了图就再跑一次。用法：python3 -B tools/drinker_pack.py [写到哪个文件夹]"""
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
    a = f if isinstance(f, np.ndarray) else np.array(Image.open(f).convert("RGBA")); ys, xs = np.nonzero(a[..., 3])
    if not len(ys): return -1
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; c = a[y0:y1, x0:x1]
    key = (c.tobytes(), c.shape, corner[0] + x0, corner[1] + y0)
    if key not in seen:
        seen[key] = len(cut); cut.append(c); parts.append([0, 0, int(x1 - x0), int(y1 - y0), int(corner[0] + x0), int(corner[1] + y0)])
    return seen[key]

sys.path.insert(0, str(ROOT.parent / "云/tools/sand_town/大喝水的"))
import 动 as MOVE, 小件 as SMALL
def loose(n, i, k):
    """第 n 段第 i 格，网松了 k 扣的样子"""
    p = MOVE.段[n](i / 10); at = p.get("网位", (4500, -1470))
    return SMALL.单网(p.get("糊", .1), p.get("网歪", 0) + 8 * k, k), (4480 + round(at[0] - 4500), -1490 + round(at[1] + 1470))

clips = {}
for n in ("喝", "停", "吼", "塞", "崩", "睡"):
    q = json.loads((FROM / f"{n}.json").read_text()); body, drain = q["左上"], q["泄左上"]; clips[n] = {}
    for l in ("后", "身", "网", "板", "泄"):
        fs = [FROM / n / f"{l}_{i:02}.png" for i in range(q["格"] if isinstance(q["格"], int) else len(q["格"]))]
        if l == "泄" and not fs[0].exists(): fs = [FROM / "泄_不动.png"] * len(fs)
        lost = [f.name for f in fs if not f.exists()]
        if lost: sys.exit(f"{n} 还缺 {len(lost)} 张（{lost[0]}……），是不是正在重出？什么都没写")
        clips[n][l] = [add(f, drain if l == "泄" else body) for f in fs]
    for k in (1, 2): clips[n][f"网{k}"] = [add(*loose(n, i, k)) for i in range(len(clips[n]["网"]))]
    if n in ("塞", "崩"): clips[n]["泥"] = [add(FROM.parent / f"小件/泥袋塞住/{n}_{i:02}.png", {"塞": (4464, -1506), "崩": (4400, -1570)}[n]) for i in range(len(clips[n]["网"]))]
wreck = {n: add(FROM / f"残骸_{n}.png", drain if n == "泄" else body) for n in ("身", "泄", "前", "晾布")}
water = {n: {l: [add(FROM / "水" / f"{n}_{l}_{i}.png", (4466, -1482)) for i in range(8)] for l in ("后", "前")} for n in ("吸", "停", "吐")}
x = y = tall = 0
for i in sorted(range(len(cut)), key=lambda i: -cut[i].shape[0]):
    h, w = cut[i].shape[:2]
    if x + w > WIDE: x, y, tall = 0, y + tall, 0
    parts[i][:2] = [x, y]; x += w; tall = max(tall, h)
im = np.zeros((y + tall, WIDE, 4), np.uint8)
for (sx, sy, w, h, *_), c in zip(parts, cut): im[sy:sy + h, sx:sx + w] = c
TO.mkdir(parents=True, exist_ok=True); Image.fromarray(im).save(TO / "图.png")
(TO / "件.json").write_text(json.dumps({"_": "tools/drinker_pack.py 出的，别手改。parts：图里 x y 宽 高，镇坐标 x y。clips：每段每层每格是第几件，-1 是空的；网1、网2 是松了一扣、两扣的，泥 是塞住的泥袋。残骸：身 在人后头，前、晾布 在人前头。小件.png 一格 40×40：第一行 立着、坐扁、躺着、滚 0～7，第二行 拧 0～7、掉地上（一头靠着管子）、松两扣、平放。上沿：摊平以后能走的那条线", "parts": parts, "clips": clips, "water": water, "残骸": wreck,
    "上沿": json.loads((FROM / "残骸.json").read_text())["上沿"]}, ensure_ascii=False, separators=(",", ":")))
from 画 import 石头
Image.fromarray(np.array(石头()).astype("uint8")).save(TO / "石头.png")
row = [["泥袋_立着", "泥袋_坐扁", "泥袋_躺着"] + [f"泥袋_滚_{i}" for i in range(8)], [f"滤网_拧_{i}" for i in range(8)] + ["滤网_掉地上", "滤网_松两扣", "滤网_三成"]]
small = Image.new("RGBA", (440, 80))
for j, ns in enumerate(row):
    for i, n in enumerate(ns): small.paste(Image.open(FROM.parent / f"小件/{n}.png").convert("RGBA"), (i * 40, j * 40))
small.save(TO / "小件.png")
print(len(cut), "件", im.shape[1], "×", im.shape[0], f"{im.nbytes / 1e6:.0f} MB")
