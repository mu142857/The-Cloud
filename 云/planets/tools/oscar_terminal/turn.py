"""主角的正面和背影。正面是 hero.png 第 20 行现成的；背影照正面逐帧推：帽子不动，脸换成后脑勺，领口、腰带、口袋巾换成大衣背面，吊牌换到左边。
另存 docs/奥斯卡折跃站/电梯/第三版/主角_背身.png，hero.png 只读。"""
import numpy as np
from PIL import Image
import oscar_station_exit as E
from . import hero as HE
from .kit import ROOT
OUT = ROOT / "docs/奥斯卡折跃站/电梯/第三版"
C = lambda *a: np.array(a + (255,), np.uint8)
SK = [C(74, 34, 52), C(94, 36, 52), C(128, 58, 62), C(140, 64, 64), C(169, 85, 63), C(194, 109, 75)]; GR = [C(20, 28, 42), C(27, 42, 53), C(37, 59, 64), C(50, 80, 76), C(68, 103, 88), C(94, 129, 104)]
def front(): a = np.array(Image.open(ROOT / "planets/art/hero/hero.png").convert("RGBA")); return a[19 * 76 + 4:20 * 76, :1200].copy()
def back():
    a = front()
    for k in range(15):
        q = a[:, k * 80:k * 80 + 80]; o = q.copy(); on = q[..., 3] > 0; r, g, b = (q[..., i].astype(int) for i in range(3))
        tag = on & (np.arange(80)[None] >= 48) & (np.arange(72)[:, None] >= 14) & (np.arange(72)[:, None] < 23) & (r > 140) & (abs(r - g) < 40) | on & (np.arange(80)[None] >= 51) & (np.arange(72)[:, None] >= 18) & (np.arange(72)[:, None] < 23)
        ys, xs = np.nonzero(tag); px = q[ys, xs].copy(); o[tag] = 0
        for y in range(17, 28):                                            # 后脑勺：帽檐底下暗，左边受光
            for x in range(26, 51):
                if not on[y, x] or (r[y, x] < 60 and y < 20) or tag[y, x]: continue
                if y < 20 and r[y, x] - b[y, x] < -5 and r[y, x] < 80: continue       # 帽子留着
                v = 4 if x < 33 else 3 if x < 41 else 2 if x < 47 else 1; v += (x in (28, 29) and 19 < y < 25) - (y < 19) - (y > 25 and x > 34) - (x + y // 2 in (47, 48) and y > 20); o[y, x] = SK[max(0, min(5, v))]
        for y in range(26, 40):                                            # 立起来的后领，底下一道影子，再往下是背
            for x in range(31, 48):
                if not on[y, x] and not (26 <= y < 31 and 32 <= x < 47): continue
                if y < 31: v = (5 if x < 36 else 4 if x < 41 else 3 if x < 45 else 2) - (y > 28) + (y == 26 and x < 44)
                elif y == 31: v = 1
                else: v = (4 if x < 37 else 3 if x < 43 else 2) - (x == 40)
                if y >= 26: o[y, x] = GR[max(0, min(5, v))]
        for y in range(32, 40):                                            # 右边口袋巾
            for x in range(45, 50):
                if on[y, x] and r[y, x] > 130: o[y, x] = GR[2 if x < 47 else 1]
        for y in range(38, 44):                                            # 腰带扣没有了，换成两粒扣子
            for x in range(39, 45):
                if on[y, x]: o[y, x] = GR[1] if 40 <= y < 42 else GR[3 if x < 43 else 2]
        for x in (36, 45): o[41, x] = C(220, 179, 92)
        for y in range(42, 54): o[y, 40] = GR[1] if on[y, 40] else o[y, 40]                        # 后开衩
        X = 76 - xs; ok = (X >= 0) & (o[ys, np.clip(X, 0, 79), 3] == 0); o[ys[ok], X[ok]] = px[ok]; a[:, k * 80:k * 80 + 80] = o
    return a
_s = {}
def sheet(v):
    if v not in _s: _s[v] = front() if v == "front" else back() if v == "back" else np.array(Image.open(ROOT / "art/characters/hero/hero_small.png").convert("RGBA"))
    return _s[v]
def pose(h, view="side"):
    """HE.pose 换一张皮。正面、背面没有左右之分"""
    old = E.pv.load; f = h.facing; E.pv.load = lambda p: sheet(view) if p.endswith("hero_small.png") else old(p)
    if view != "side": h.facing = 1
    try: return HE.pose(h)
    finally: E.pv.load = old; h.facing = f
if __name__ == "__main__": Image.fromarray(back()).save(OUT / "主角_背身.png")
