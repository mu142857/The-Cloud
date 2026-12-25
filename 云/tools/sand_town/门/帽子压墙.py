"""她画在前墙前头，帽子从不被切掉；要量的是反过来：她直腰直早了，帽子叠在还没淡的墙上，像贴在外头。
python3 -B 帽子压墙.py [BAND …] [屋 …] [--凉沟]     每扇门（加 --凉沟 只量凉沟四间：外墙画在崖上，前墙.png 那块是空的，拿屋里那张盖住的地方当墙）：帽子（最上面 14 行）压着还剩一半以上的墙，进、出各最多几格、一共多久；墙半透明（没了 15%～85%）的那一圈平均占整面墙几成"""
from 六刻 import *
NAMES = [a for a in ARGS if a.isalpha() and a.isascii() or "/" in a]; BANDS = [float(a) for a in ARGS if a.replace(".", "").isdigit()] or [Y2.BAND]
def one(k, n):
    h = house(k, n); go = Go(h, wait=.8, out=.56, still=.3); w = np.array(pic(h["dir"] / ("室内.png" if k.startswith("sand_lg") else "前墙.png")).convert("RGBA"))[..., 3] > 127; H, W = w.shape; T = Y2.when(h, 0, 0, W, H); x0, y0, x1, y1 = h["d"]["hole"]; hole = np.zeros((H, W), bool); hole[max(y0, 0):y1, max(x0, 0):x1] = True; wall = w & ~hole; r = {1: [], -1: []}; half = []
    for t, q in list(go.fr.items())[::3]:                # 三帧量一帧，不然太慢
        if t < -8 or not NONE < q["open"] < 1: continue
        g = Y2.gone(T, Y2.front(q["open"], ease)); half.append((wall & (g > .15) & (g < .85)).sum() / wall.sum()); a = draw_her(q)[..., 3] > 127; b = q["body"]; ys, xs = np.nonzero(a); y = ys + int(b.py) - 100 - h["at"][1]; x = xs + int(b.px) - 92 - h["at"][0]
        ok = (ys < ys.min() + 14) & (y >= 0) & (y < H) & (x >= 0) & (x < W); r[1 if t > 0 else -1].append(int((wall[y[ok], x[ok]] & (g[y[ok], x[ok]] < .5)).sum()))
    return h["name"], r, float(np.mean(half))
if __name__ == "__main__":
    for B in BANDS:
        Y2.BAND = B; print("== BAND", B); tot = []
        for k, v in BOOK["houses"].items():
            if ("--凉沟" in ARGS) != k.startswith("sand_lg") or NAMES and k.split("/")[1] not in NAMES: continue
            for i in range(len(v["doors"])):
                n, r, half = one(k, i); tot.append((max(r[1]), max(r[-1]), half)); print(f"{n:　<5} 进 最多 {max(r[1]):3d} 格 {sum(c > 8 for c in r[1]) * F * 3:.2f} 秒 | 出 最多 {max(r[-1]):3d} 格 {sum(c > 8 for c in r[-1]) * F * 3:.2f} 秒 | 半透明 {half:.0%}")
        print("平均", [round(float(np.mean([t[i] for t in tot])), 2) for i in range(3)])
