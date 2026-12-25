"""大秤倒下来扬的灰，左边顶到图的边上，切成一条直线。这里把靠边的那一截啃成一团一团的弧，再拷进游戏。
从 云/art/sand_town/大秤/零件/ 读，写到 art/newlook/scale/。云 里重出了 倒_后、倒_前 就再跑一次。用法：python3 -B tools/scale_dust.py [写到哪个文件夹]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FROM = ROOT.parent / "云/art/sand_town/大秤/零件"
TO = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "art/newlook/scale"
KIT = json.loads((FROM / "零件.json").read_text())["件"]

def edge(y, i, side):
    """第 i 格第 y 行，离边几像素以内不要。慢慢往上爬，和灰一起走"""
    v = y + i * 0.6 + side * 17
    return np.floor(12 + 7 * np.abs(np.sin(v / 6.5)) + 5 * np.sin(v / 15.0 + 1.3) + 0.5)

for name, low in (("倒_后", 212), ("倒_前", 999)):          # low：这一行往下是碎坛子，不啃
    q = KIT[name]; w, h = q["格"]; im = np.array(Image.open(FROM / f"{name}.png").convert("RGBA"))
    y, x = np.mgrid[0:h, 0:w]
    for i in range(q["几格"]):
        r, c = divmod(i, q["列"]); cell = im[r * h:r * h + h, c * w:c * w + w]
        cell[(x < edge(y, i, 0)) & (y < low)] = 0
        if name == "倒_前": cell[(w - 1 - x < edge(y, i, 1)) & (cell[..., :3].sum(-1) > 330)] = 0          # 右边只啃亮的灰，铁链不动
    Image.fromarray(im).save(TO / f"{name}.png")
