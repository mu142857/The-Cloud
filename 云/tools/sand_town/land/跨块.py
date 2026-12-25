"""好几块拼成一张来画：给世界坐标的框，把压着框的各块 main 拼到一张板上，画完再切回各块。只改颜色，透明不动。"""
from 埋石 import *
位 = dict(sand_qu_s2=(1840, -1960), sand_qu_s3=(3040, -1960), sand_qu_x2=(1840, -1400), sand_qu_x3=(3040, -1400), sand_ji_x2=(6670, 420), sand_ji_x3=(7695, 420), sand_ji_x4=(8780, 420), sand_ji_x5=(9940, 420))
def 开(原, 出, 名们, X0, Y0, W, H, f):
    B = Board(X0, Y0, W, H); B.a[...] = 0; 全 = []
    for 名 in 名们:
        p = 出 / 名 / 'main.png'; a = np.array(Image.open(p if p.exists() else 原 / 名 / 'main.png').convert('RGBA')); ax, ay = 位[名]; x0, y0, x1, y1 = max(X0, ax), max(Y0, ay), min(X0 + W, ax + a.shape[1]), min(Y0 + H, ay + a.shape[0]); 板 = (slice(y0 - Y0, y1 - Y0), slice(x0 - X0, x1 - X0)); 图 = (slice(y0 - ay, y1 - ay), slice(x0 - ax, x1 - ax)); B.a[板] = a[图]; 全.append((名, p, a, 板, 图))
    旧 = B.a.copy(); m = 旧[..., 3] > 0; f(B, m); B.a[..., 3] = 旧[..., 3]; B.a[~m] = 旧[~m]
    for 名, p, a, 板, 图 in 全: n = a.copy(); n[图] = B.a[板]; p.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(n).save(p); print(名, '改', int((n != a).any(-1).sum()))
