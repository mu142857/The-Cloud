"""找横线的断头：楼板、檐口、线脚、金线是一组平行的横线，一起在同一列停下来的地方就是一个头。
每个头要么顶在实物上，要么有收头；脚本只负责找全，像不像样要放大看。
用法：python oscar_ends_check.py 街面.png [出图文件夹]      街面.png 是 oscar_look.stage.layers() 的 main，或者从游戏的块拼回来的"""
import sys, json, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
LONG, TOGETHER = 40, 3                    # 横线至少多长；几条一起停才算一个头
def ends(im):
    a = np.array(im.convert("RGBA")).astype(int); a[a[..., 3] == 0] = (10, 10, 14, 255); g = a[..., :3]; e = np.abs(np.diff(g, axis=0)).sum(2) > 26; Q = []
    for y in range(e.shape[0]):
        d = np.flatnonzero(np.diff(np.concatenate(([0], e[y].astype(int), [0]))))
        runs = []
        for p, q in zip(d[::2], d[1::2]):
            if runs and p - runs[-1][1] <= 2: runs[-1][1] = q
            else: runs.append([p, q])
        for p, q in runs:
            if q - p >= LONG: Q += [(int(p), y, 1), (int(q), y, 2)]
    out = []
    for k in (1, 2):
        L = sorted(q for q in Q if q[2] == k); used = set()
        for i, (x, y, _) in enumerate(L):
            if i in used: continue
            z = [j for j in range(i, len(L)) if j not in used and L[j][0] - x <= 6 and L[j][0] >= x]; z.sort(key=lambda j: L[j][1]); grp = []
            for j in z:
                if grp and L[j][1] - L[grp[-1]][1] > 14:
                    if len(grp) >= TOGETHER: out.append((k, [L[t] for t in grp]))
                    used.update(grp); grp = []
                grp.append(j)
            if len(grp) >= TOGETHER: out.append((k, [L[t] for t in grp]))
            used.update(grp)
    R = [(k, round(np.median([q[0] for q in z])), z[0][1], z[-1][1] + 1, len(z)) for k, z in out]
    def stone(k, x, y0, y1, n):                                           # 只要石头和金线的：柜台、书架、窗里的东西不算
        q = g[y0:y1 + 1, x + (2 if k == 1 else -12):x + (12 if k == 1 else -2)].reshape(-1, 3); return len(q) and np.mean(q[:, 2] > q[:, 0] * 1.05) > .6
    return sorted((q for q in R if stone(*q)), key=lambda q: (q[2] // 60, q[1]))
if __name__ == "__main__":
    im = Image.open(sys.argv[1]).convert("RGBA"); E = ends(im); print(len(E), "个头")
    if len(sys.argv) > 2:
        D = Path(sys.argv[2]); D.mkdir(parents=True, exist_ok=True); bg = Image.new("RGBA", im.size, (31, 24, 34, 255)); bg.alpha_composite(im); im = bg.convert("RGB"); W, H, Z, N = 64, 56, 4, 45
        for k in range(0, len(E), N):
            o = Image.new("RGB", (9 * (W * Z + 6), 5 * (H * Z + 16)), (0, 0, 0)); d = ImageDraw.Draw(o)
            for i, (s, x, y0, y1, n) in enumerate(E[k:k + N]):
                X, Y = i % 9 * (W * Z + 6), i // 9 * (H * Z + 16); cy = (y0 + y1) // 2; o.paste(im.crop((x - W // 2, cy - H // 2, x + W // 2, cy + H // 2)).resize((W * Z, H * Z), 0), (X, Y + 14)); d.text((X + 2, Y + 1), f"{k + i} {'西' if s == 1 else '东'} {x},{y0}-{y1}".replace("西", "W").replace("东", "E"), fill=(235, 225, 200)); d.line([(X + W * Z // 2, Y + 14), (X + W * Z // 2, Y + 20)], fill=(255, 40, 40), width=2)
            o.save(D / f"{k // N + 1:02}.png")
        (D / "头.json").write_text(json.dumps(E))
