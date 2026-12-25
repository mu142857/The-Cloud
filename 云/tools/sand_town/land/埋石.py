"""镇子地底下散在土里的石头（陶瓦镇 sand_yaopo、sand_tu_zhong、sand_tu_dong 和槐树下的 main）。洞顶.py、地底.py 画的是光滑的鹅蛋，还总是一大带两小。
换成有棱面、有裂、下半截埋在土里的，每处摆法不一样：整块的、裂成两半的、一溜崩下来的、斜插的石板。老窑底外头那圈发红的边（像描出来的）换回土，只在窑底正下方留几片断续的焦土。
在 洞顶、地底、斜洞 之后跑，从 地面_新/打磨前/埋石/ 的原样重画。轮廓、走线、别的埋着的东西不动。"""
from 埋物 import *; import shutil, 崖石; from 地底 import 涂色, lab_, 块, T; from 洞顶 import 里, shrink; from pathlib import Path
import re
CL = Path(__file__).resolve().parents[4]; S = CL / '云/art/sand_town/地面_新/打磨前/埋石'
def 崩石(B, m, cx, cy, w, h, sd, 斜=0., l=.300, 埋=.30, 色=(.047, .034), 裂=1):
    """一块崩下来的石头：六到八个角，三个面，一条裂，下头让土盖住一截。"""
    X, Y = B.X, B.Y; r = np.random.default_rng(sd); n = r.integers(6, 9); th = np.sort((np.arange(n) + r.uniform(-.33, .33, n)) * 2 * np.pi / n); rr = r.uniform(.80, 1.08, n); c, s = math.cos(斜), math.sin(斜)
    P = [(cx + (a * c - b * s), cy + (a * s + b * c)) for a, b in ((w / 2 * q * np.sign(math.cos(t)) * abs(math.cos(t)) ** .8, h / 2 * q * np.sign(math.sin(t)) * abs(math.sin(t)) ** .8) for t, q in zip(th, rr))]
    z = m & 里(X + .8 * bn(X, Y, 5, 4, sd + 1), Y + .8 * bn(X, Y, 5, 4, sd + 2), P); 土线 = cy + h * (.5 - 埋) + 2.4 * bn(X, 0 * Y, 9, 9, sd + 3) + 1.2 * bn(X, 0 * Y, 4, 4, sd + 4) + .22 * (X - cx) * r.choice([-1, 1]); z &= Y < 土线
    u, v = (X - cx) * c + (Y - cy) * s, -(X - cx) * s + (Y - cy) * c; 棱y = -h * r.uniform(.02, .16) + r.uniform(-.25, .25) * u + .9 * wave(u, 7, sd + 5); 棱x = w * r.uniform(-.12, .22) + r.uniform(-.5, .5) * v + .9 * wave(v, 5, sd + 6)
    L = np.where(v < 棱y, l + .034, np.where(u < 棱x, l + .004, l - .026)); L = L + .016 * ((v >= 棱y) & (v < 棱y + 1.2) & (bn(X, Y, 7, 5, sd + 7) > -.2)) - .014 * ((v < 棱y) & (u > w * .22)) + .010 * (bn(u, v, 11, 3, sd + 8) > .25) - .012 * (bn(u, v, 9, 3, sd + 9) > .32)
    if 裂: k = w * r.uniform(-.22, .1) + r.uniform(-.5, .5) * v + 1.4 * wave(v, 5, sd + 10); 有 = (v > -h * .5) & (v < h * r.uniform(.05, .3)); L = L - .050 * (有 & (np.abs(u - k) < .75)) + .020 * (有 & (u - k >= .75) & (u - k < 1.9))
    崖石.调(B, m & ~z & (np.roll(np.roll(z, 2, 0), 1, 1) | np.roll(z, 1, 1)) & (Y < 土线 + 2), -.026); 崖石.调(B, m & ~z & np.roll(z, -2, 0), -.012); 涂色(B, z, L, *色); 盖 = m & ~z & (Y >= 土线) & (Y < 土线 + 1.6) & np.roll(np.roll(z, 1, 0) | np.roll(z, 2, 0), 0, 1); 崖石.调(B, 盖, .014); return z
def 重出(名, 换, 按名=None):
    """把 洞顶.py / 地底.py 照原样跑一遍，只在内存里接住它要存的图；换：几处替换（比如不画石头）。"""
    p = Path(__file__).with_name(名 + '.py'); t = p.read_text()
    for a, b in 换: assert len(re.findall(a, t)) == 1, a; t = re.sub(a, lambda _: b, t)
    接, 旧存 = {}, Image.Image.save; Image.Image.save = lambda im, f, *k, **kk: 接.__setitem__(Path(f).name if 按名 else Path(f).parent.name, np.array(im.convert('RGBA')))
    try: exec(compile(t, str(p), 'exec'), {'__name__': '__main__', '__file__': str(p)})
    finally: Image.Image.save = 旧存
    return 接
def 画():
    x0, y0, x1, y1 = 300, 300, 3110, 760; B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = 0; 存 = []
    for k, (px, py) in 块.items():
        if k.endswith(('zhenxi', 'tukeng')): continue
        f = T / k / 'main.png'; o = S / k.split('/')[-1] / 'main.png'
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
        a = np.array(Image.open(o).convert('RGBA')); X0, X1, Y0, Y1 = max(px, x0), min(px + a.shape[1], x1), max(py, y0), min(py + a.shape[0], y1); g = (np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0], np.s_[Y0 - py:Y1 - py, X0 - px:X1 - px]); v = a[g[1]]; z = v[..., 3] > 0; B.a[g[0]][z] = v[z]; 存.append((f, a, g, z))
    X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; 原 = B.a.copy(); lab = lab_(B); l0 = lab[..., 0]
    # 旧石头和红圈：原脚本画石头、不画石头各出一遍，两遍不一样的格子就是；现在的图上还是那个颜色的才换回去
    旧 = np.zeros(ok.shape, bool)
    for 名, 换 in (('洞顶', ((r"for cx, cy, R, n in \(\(1690.*?\)\):", "for cx, cy, R, n in ():"),)), ('地底', ((r"for cx, cy, n in \(\(392.*?\)\):", "for cx, cy, n in ():"), (r"for a, b, l, ca, cb in \(\(8, 15.*?\)\):", "for a, b, l, ca, cb in ():")))):
        有, 无 = 重出(名, ()), 重出(名, 换)
        for f, a, g, z in 存:
            k = f.parent.name
            if k not in 有: continue
            p, q, 今 = 有[k][g[1]], 无[k][g[1]], a[g[1]]; e = z & (p != q).any(-1) & (今 == p).all(-1); B.a[g[0]][e] = q[e]; 旧[g[0]] |= e
    L, R = 1905 - 34, 1905 + 40; q = lab_(B); 底y = np.full(X.shape, 641.) + .06 * (X - 1905); d = Y - 底y; 焦 = ok & (X > L + 3) & (X < R - 3) & (d > 0) & (d < 5 + 5 * bn(X, 0 * Y, 13, 9, 8901)) & (bn(X, Y, 15, 5, 8902) > -.1); 涂色(B, 焦, q[..., 0] + .010 * (bn(X, Y, 7, 4, 8903) > .1) - .010 * (d < 1.5), .058, .037)
    m = ok & (l0 < .36) | 旧
    # 每处摆法不一样
    for t in ((2084, 360, 34, 21, 8910, -.12), (2110, 368, 9, 6, 8911, .3),                                              # 整块一块，脚边一小片
              (2226, 452, 40, 27, 8920, .10), (2259, 459, 25, 20, 8921, .28), (2247, 473, 11, 7, 8922, -.2),               # 一块裂成两半，中间错开
              (2470, 331, 17, 9, 8930, -.35),                                                                             # 斜插的石板
              (2556, 388, 21, 14, 8940, .2), (2577, 395, 15, 10, 8941, -.3), (2594, 403, 11, 7, 8942, .3), (2608, 412, 6, 5, 8943, 0.),      # 一溜崩下来的，越滚越小
              (3014, 481, 30, 15, 8950, -.22)): 崩石(B, m, *t, 裂=t[2] > 20)
    for t in ((394, 549, 24, 14, 8960, .15), (980, 573, 30, 18, 8970, -.18), (1003, 580, 9, 6, 8971, .3), (1334, 553, 22, 9, 8980, -.2), (1622, 601, 26, 17, 8990, .12), (1786, 642, 15, 10, 9000, -.3), (1801, 646, 10, 7, 9001, .2), (2074, 651, 28, 15, 9010, .14), (2392, 692, 18, 12, 9020, -.12), (2474, 693, 26, 12, 9030, .2)): 崩石(B, m, *t, l=.288, 色=(.044, .028), 裂=t[2] > 20)
    B.a[~ok] = 原[~ok]; assert (B.a[..., 3] == 原[..., 3]).all()
    for f, a, g, z in 存: a[g[1]][z] = B.a[g[0]][z]; Image.fromarray(a).save(f)
    print('埋石', int((B.a != 原).any(-1).sum()), int(旧.sum()), int(焦.sum())); return B
if __name__ == '__main__': 画()
