"""每扇门从头到尾逐帧量：她在墙后面的时候被墙切掉几格、帽子切掉几格，高矮一帧里跳几格。python3 -B 切掉多少.py [块/屋#n …]"""
from 六刻 import *
def cut(h, q):
    """被墙挡住的：全部几格、帽子（最上面 14 行）几格、最高被切掉几行"""
    a = draw_her(q)[..., 3] > 127; b = q["body"]; X, Y = int(b.px) - 92 + int(q["dx"]), int(b.py) - 100; f = np.array(wall(h, q, False)[0])[..., 3] > 127; ys, xs = np.nonzero(a); top = ys.min(); y, x = ys + Y - h["at"][1], xs + X - h["at"][0]
    ok = (y >= 0) & (y < f.shape[0]) & (x >= 0) & (x < f.shape[1]); hid = np.zeros(len(ys), bool); hid[ok] = f[y[ok], x[ok]]; d = h["d"]
    return int(hid.sum()), int((hid & (ys < top + 14)).sum()), 101 - int(top), int(xs.max() - xs.min() + 1)
def run(key):
    k, n = (key.split("#") + ["0"])[:2]; h = house(k, int(n)); go = Go(h, wait=.8, out=.56, still=.3); R_ = []; TALL = [66, 57, 46, 37]
    for j, t in enumerate(sorted(go.fr, key=lambda t: (t < 0 and t > -9, abs(t)) if t > -9 else (False, -1))):
        q = go.fr[t]
        if q["behind"]: 
            if j % 2 == 0: R_.append((t, *cut(h, q), q["i"]))
        elif q["body"].flat > .02:                                            # 摊平着的（凉了的窑）：照画出来的量
            if j % 2 == 0: R_.append((t, 0, 0, 101 - int(np.nonzero(draw_her(q)[..., 3] > 127)[0].min()), 0, q["i"]))
        else: R_.append((t, 0, 0, TALL[q["i"]], 0, q["i"]))
    return h, R_
if __name__ == "__main__":
    KEYS = [a for a in ARGS if "/" in a] or [k + (f"#{i}" if i else "") for k, v in BOOK["houses"].items() if not k.startswith("sand_lg") for i in range(len(v["doors"]))]
    for k in KEYS:
        h, r = run(k); a = [q for q in r if q[0] > 0]; b = [q for q in r if -9 < q[0] < 0]; m = lambda s: max(s, key=lambda q: q[2]); j = max(((abs(p[3] - q[3]), q[0]) for p, q in zip(r, r[1:]) if p[0] * q[0] > 0), key=lambda v: v[0])
        d = h["d"]["hole"]; print(f"{h['name']:　<5} 门洞 {d[2]-d[0]}×{d[3]-d[1]} | 进 最多切 {max(q[1] for q in a):4d} 帽子 {m(a)[2]:3d} 在 {m(a)[0]:.2f} | 出 最多切 {max(q[1] for q in b):4d} 帽子 {m(b)[2]:3d} 在 {-m(b)[0]:.2f} | 一帧里高矮最多跳 {j[0]} 在 {j[1]:.2f}")
