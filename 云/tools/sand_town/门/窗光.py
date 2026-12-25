"""屋里墙上那几块纯色亮窗（像漏了一块没画）：画上木窗框和一点外头的颜色，压到屋里第二亮。只动那块纯色的格子，画过的认不出来就跳过，重跑不会改第二遍。
葱家、两姐妹家的在「前墙」那圈框上，茶馆的在「室内」东墙。凉沟/屋里.py 重出图以后再跑一次。python3 -B 窗光.py"""
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[4]; A, C = "云/art/sand_town/", "cloud_steam/art/newlook/areas/"
ALL = [((248, 231, 185), "沟", [A + "凉沟/屋里/cong/前墙.png", C + "sand_lg_kou/houses/cong/前墙.png"]), ((248, 231, 185), "绿", [A + "凉沟/屋里/jie/前墙.png", C + "sand_lg_yao/houses/jie/前墙.png"]),
       ((252, 242, 208), "街", [A + "沙漠房子/成品/cha/室内.png", A + "踩上去会动/屋里/抠好的/沙漠房子/成品/cha/室内.png", C + "sand_ji_x4/houses/cha/室内.png"])]
FAR = {"沟": ((176, 140, 92), (142, 108, 68)), "绿": ((150, 146, 92), (112, 112, 66)), "街": ((206, 158, 116), (170, 116, 84))}      # 远的、近的
SKY = [(222, 200, 150), (228, 208, 160), (232, 214, 168), (236, 217, 170)]                                                                # 上头暗一点，贴着远处最亮
WOOD, DARK, LIT = (104, 68, 44), (66, 38, 27), (176, 130, 86)
def paint(a, m, far):
    ys, xs = np.nonzero(m); x0, y0, w, h = xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1; Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; x, y = X - x0, Y - y0; o = a.copy()
    def put(k, c): o[k & m, :3] = c
    line = h * .60 + np.round(np.sin(x * .9 + 1) * 1.1); near = h * .78 + np.round(np.sin(x * .6 + 3) * 1.2)
    for i, c in enumerate(SKY): put(y >= h * .6 * i / 4, c)
    put(y >= line, far[0]); put(y >= near, far[1])
    bars = [h // 3, h * 2 // 3] if h > 20 else []
    put(np.isin(y, bars), WOOD); put(np.isin(y, [b + 1 for b in bars]) & (h > 20), DARK)
    if w > 8: [(put(x == b, WOOD), put((x == b) & (y >= line), DARK)) for b in (3, 6)]      # 两根竖木条
    put((x == 0) | (x == w - 1) & (w > 8), WOOD); put(y == 0, DARK); put(y == 1, WOOD); put(y == h - 2, LIT); put(y == h - 1, DARK)
    return o
if __name__ == "__main__":
    for flat, kind, files in ALL:
        for f in files:
            a = np.array(Image.open(R / f).convert("RGBA")); m = (a[..., :3] == flat).all(-1) & (a[..., 3] > 127)
            if m.sum() < 70: print("画过了", f); continue
            Image.fromarray(paint(a, m, FAR[kind])).save(R / f, optimize=True); print("画了", int(m.sum()), "格", f)
