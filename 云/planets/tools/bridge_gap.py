"""tools/bridge_gap.py：凉沟四座吊桥各掉了一块板（板.py 的「缺」，故意的），口子两边原来是齐刀切。这里把两边板头咬成参差的断茬，口子里挂一截断板，跟着桥绳动。
板占哪几列一个不改，所以能走的地方、站的高度都不变。拆桥.py 重出图以后跑一遍：python3 -B tools/bridge_gap.py   （件.json 里有 "snapped" 的不再改）"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
INK = {"L": "b7ac6f", "M": "817443", "m": "584c27", "d": "3d3115", "k": "271e09", "R": "ddd29c", "r": "88794c", "q": "4d4122"}
rgb = lambda c: (*(int(INK[c][i:i + 2], 16) for i in (0, 2, 4)), 255)
# left / right：板头第 1～7 行各咬掉几格，后面的字 = 剩下的最外一格什么颜色（断口是新茬，比板面亮）；piece：挂着的那截；at：离口子左边、离桥绳几格
JOBS = {"葡萄桥": dict(left=([0, 1, 0, 2, 3, 2, 4], "LRMMrmk"), right=([1, 0, 2, 3, 1, 2, 3], "LMRMmrk"), at=(1, -1), piece=["rR...", "qRr..", ".LMd.", ".LMmk", "..LMk", "..Lmd", "..M.k", "....d"]),
        "菜墙到茶棚": dict(left=([1, 0, 2, 1, 3, 4, 3], "LMRMrmk"), right=([0, 2, 1, 3, 2, 0, 1], "LMRrMmk"), at=(-1, -2), piece=["..rR.....", ".LMRr....", ".LMmqd...", "..LMmd...", "..LMmdk..", "..LMmddk.", "...LMmdk.", "...LMmdk.", "...LMmddk", "....LMmdk", "....LM.dk", "....L..dk", ".......d."]),
        "茶棚到姐妹家": dict(left=([0, 2, 1, 3, 2, 4, 3], "LMRrMmk"), right=([2, 1, 3, 2, 0, 1, 2], "LMMRrmk"), at=(0, -3), piece=["...LL", ".LLMm", "LMmdd", "Mmdkk", "d.k.."]),
        "姥姥家到吊床": dict(left=([1, 0, 1, 3, 2, 3, 4], "LMRMrmk"), right=([0, 1, 3, 2, 3, 1, 2], "LRMrMmk"), at=(-2, -1), piece=["......Rr.", ".....rRL.", ".....dmML", "....kdML.", "....dmML.", "...kdmML.", "...kdML..", "..kdmML..", "..kd.ML..", "..k..M...", "..d......"])}
def main():
    for d in (ROOT / "art/newlook/lianggou/踩上去会动", ROOT.parent / "art/sand_town/凉沟/踩上去会动"):
        text = (d / "件.json").read_text(); J = json.loads(text); a = np.array(Image.open(d / "图.png").convert("RGBA")); tray = np.zeros((14, a.shape[1], 4), np.uint8); X = 0; n = 0
        for t in J["things"]:
            job = JOBS.get(t["name"])
            if t["type"] != "bridge" or not job or t.get("snapped"): continue
            g0, g1 = next((p[1], q[0]) for p, q in zip(t["planks"], t["planks"][1:]) if q[0] - p[1] > 3); cx, cy = t["deck"][0] - t["x0"], t["deck"][1]
            for side, x, way in (("left", g0 - 1, -1), ("right", g1, 1)):
                for j, (k, c) in enumerate(zip(*job[side])):
                    a[cy + 1 + j, [cx + x + way * i for i in range(k)]] = 0; a[cy + 1 + j, cx + x + way * k] = rgb(c)
            P = job["piece"]; w = len(P[0])
            for y, row in enumerate(P):
                for x, c in enumerate(row):
                    if c != ".": tray[y, X + x] = rgb(c)
            x = g0 + job["at"][0]; t["wraps"].append({"cell": [X, len(a), w, len(P)], "at": [x, round(t["rope_c"][g0 + 3 - t["x0"]]) + job["at"][1]], "on": "deck"}); t["snapped"] = True; X += w + 1; n += 1
        if n: Image.fromarray(np.concatenate([a, tray])).save(d / "图.png"); (d / "件.json").write_text(json.dumps(J, ensure_ascii=False, separators=(", ", ": ") if '"type": ' in text else (",", ":")) + ("\n" if text.endswith("\n") else ""))
        print("改了", n, "座", d.parent.name)
if __name__ == "__main__": main()
