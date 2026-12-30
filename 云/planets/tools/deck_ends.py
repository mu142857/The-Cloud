"""tools/deck_ends.py：陶瓦镇踩上去会动的板子，板头收干净。拆陶瓦镇.py 重出图以后跑一遍；跑几遍都一样：python3 -B tools/deck_ends.py
沟上板：两处接头，亮边一直画到板头，绳箍箍满一圈，头上几格深浅乱排的去掉。吊床：布角的绳结里漏着两格背景，填实。搭板：伸在拉坯铺斜板底下的那一截晒不到太阳，亮边压成阴影。"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]; HERE = "踩上去会动/陶瓦镇"; h = lambda s: (*(int(s[i:i + 2], 16) for i in (0, 2, 4)), 255)
SUN, TIE = "f7c795", "48271c"
A = {4588: (SUN, "6f3229", "562019", "562019"), 4589: (TIE,) * 4, 4590: (TIE,) * 4, 4591: (SUN, "894539", "562019", "562019"),      # 一格一列，从第 1 行往下
     4594: (SUN, "815945", "532d21", "532d21"), 4595: (SUN, "694333", "532d21", "532d21"), 4596: (TIE,) * 4, 4597: (TIE,) * 4, 4598: (SUN, "694333", "532d21", "532d21"),
     4747: (SUN, "754c3f", "5c352b"), 4748: (SUN, "754c3f", "5c352b"), 4749: (SUN, "754c3f", "5c352b"), 4750: (SUN, "906555", "5c352b"),
     4753: (SUN, "8d4c46", "4b1b16"), 4754: (SUN, "602b25", "4b1b16"), 4755: (SUN, "602b25", "4b1b16"), 4756: (SUN, "602b25", "4b1b16")}
DIM = {"ffead6": "75533b", "8c644a": "75533b", "b2896e": "644531"}
def main():
    for d in (ROOT / "art/newlook" / HERE, ROOT.parent / "art/sand_town" / HERE):
        J = {t["name"]: t for t in json.loads((d / "件.json").read_text())["things"]}; a = np.array(Image.open(d / "图.png").convert("RGBA")); was = a.copy(); cell = lambda n: (J[n]["deck"][0] - J[n]["x0"], J[n]["deck"][1])
        X, Y = cell("沟上板")
        for x, col in A.items():
            for j, c in enumerate(col): a[Y + 1 + j, X + x] = h(c)
        X, Y = cell("搭板")
        for y in range(J["搭板"]["deck"][3]):
            for x in range(863, 881):
                c = "%02x%02x%02x" % tuple(a[Y + y, X + x, :3])
                if a[Y + y, X + x, 3] and c in DIM: a[Y + y, X + x] = h(DIM[c])
        Image.fromarray(a).save(d / "图.png"); print("改了", int((a != was).any(2).sum()), "格", d.parent.parent.name)
    for d in (ROOT / "art/newlook/lianggou/踩上去会动", ROOT.parent / "art/sand_town/凉沟/踩上去会动"):
        a = np.array(Image.open(d / "图.png").convert("RGBA")); n = 0
        for t in json.loads((d / "件.json").read_text())["things"]:
            if t["name"] not in ("吊床1", "吊床2", "吊床3"): continue
            X, Y = t["deck"][:2]
            for x, y, u, v in ((1, 5, 1, 4), (2, 6, 2, 7), (57, 5, 56, 4), (56, 6, 57, 6)):      # 哪一格，照旁边哪一格的颜色
                if not a[Y + y, X + x, 3]: a[Y + y, X + x] = a[Y + v, X + u]; n += 1
        n and Image.fromarray(a).save(d / "图.png"); print("吊床填了", n, "格")
if __name__ == "__main__": main()
