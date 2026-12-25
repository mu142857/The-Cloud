"""拉坯：把 拉坯_泥.py 的泥画进满姨的铺子里，出动图。不开 Godot。
python3 -B 拉坯_画.py 出图的文件夹 [--动]。主角是 hero_sim 那个真会动的身子，满姨用现成的十四格，屋子是 town_map 拼的。"""
import sys, os, math, subprocess
from pathlib import Path
OUT = Path(os.environ.get("PWD", "."), sys.argv[1]).resolve(); OUT.mkdir(parents=True, exist_ok=True); FILM = "--动" in sys.argv; HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
云 = HERE.parents[2]; sys.path[:0] = [str(HERE), str(云 / "tools/beings")]; sys.argv = ["x", "无"]; os.chdir(云 / "tools/beings")
import tou_place as T, crowd_place as CP
from tou_place import *
from 拉坯_泥 import 泥, 人, ROW
hero(); sys.path.insert(0, str(云 / "art/sand_town/主角/_design")); import hero_sim as H; sys.path.pop(0)
CAM, 盘, 盘高, 地 = [540, 215], 686, 20, 400                                       # 镜头、转盘正中、盘面离地、地面
# ---------------------------------------------------------------- 泥
色 = np.array([(38, 18, 20), (62, 31, 29), (90, 49, 40), (120, 68, 53), (152, 92, 69), (190, 127, 92), (232, 180, 134)], np.uint8)      # 湿泥：暗的偏紫红，右边让光柱照出一条亮边
形 = [[(0, 12.5), (.3, 13.5), (.6, 12), (.85, 8), (1, 3)], [(0, 10), (.3, 11.5), (.6, 11.5), (.85, 11), (1, 11.5)], [(0, 7.5), (.25, 10.5), (.55, 12.5), (.85, 12.5), (1, 13.2)], [(0, 7.4), (.18, 10.8), (.4, 13.8), (.56, 13.4), (.7, 10), (.82, 6.3), (.91, 5.9), (1, 8.4)]]
def 半径(q, u): i = min(2, int(q)); f = min(1., q - i); f = f * f * (3 - 2 * f); g = lambda k: np.interp(u, *zip(*形[k])); return g(i) * (1 - f) + g(i + 1) * f
def 样子(m):
    """这一刻每一层的 [正中偏多少, 半径]。存档存的也就是这两串数"""
    h = max(6, int(round(m.H))); u = np.arange(h) / max(1, h - 1); r = 半径(m.q if m.H > 12 else 0, u) * (1 + max(-.1, m.fat * .22) * (1 - u * .6)); d = np.array(m.dent[:h]); c = np.array(m.set[:h]) + np.array(m.o[:h]); k = np.array([1, 2, 3, 4, 3, 2, 1]) / 16
    c = np.convolve(np.pad(c, 3, "edge"), k, "valid"); ecc = (.35 + abs(m.v) * .3) * u * math.sin(m.rot * math.tau) * min(1, m.w); return c + ecc, np.maximum(3, r + d + (.35 * min(1, h / 20)) * np.sin(np.arange(h) * 1.37 - m.rot * math.tau) * min(1, m.w))
def 画泥(a, x, y, c, r, rot, 开=1., 湿=1., 手=None, 深=1.):
    """x、y = 盘面正中。开 = 口开了没有；手指印是一圈螺旋，转着转着往上走"""
    h = len(c)
    for j in range(h):
        Y = y - 1 - j; l, R = x + c[j] - r[j], x + c[j] + r[j]
        for X in range(round(l), round(R)):
            if not (0 <= X < a.shape[1] and 0 <= Y < a.shape[0]): continue
            u = max(-1, min(1, (X + .5 - x - c[j]) / r[j])); th = math.asin(u); 斜 = (r[min(h - 1, j + 1)] - r[max(0, j - 1)]) / 2                       # 往外撇的地方朝下，暗；往里收的朝上，亮
            v = .40 + .27 * u - .16 * 斜 + .08 * math.cos(th); 圈 = math.sin(math.tau * (j / 4.6 + th / math.tau - rot)); 新 = 1. if 手 is None else .45 + .75 * math.exp(-((j - 手) / 7) ** 2); v += .10 * 圈 * 新 * 深 * (1 - .5 * abs(u))
            for h0, t0, w in ((.18, .5, 2), (.4, 2.6, 3), (.62, 4.4, 2), (.8, 1.2, 2), (.3, 5.3, 2)):                                    # 糊在上头的泥点，跟着转，看得出在转
                b = (t0 + rot * math.tau) % math.tau - math.pi
                if abs(b) < 1.45 and abs(j - h0 * h) < 1 and abs(u - math.sin(b)) * r[j] < w * math.cos(b): v += .13
            if X >= round(R) - 1 and j > 1: v = .93 if j > h * .35 else .8                                                                        # 光柱在右边
            elif X >= round(R) - 2 and j > h * .5: v += .16
            if X == round(l): v -= .12
            if j < 2: v -= .16
            if 湿 and abs(u - .42) < .07 and 圈 > .2: v += .17
            a[Y, X, :3] = 色[int(np.clip(v * 7, 0, 6))]
    if 开 > .3:                                                                          # 口：一圈沿，里头黑
        j = h - 1; X0, R = x + c[j], r[j]; ry = 1.6 + .5 * 开
        for Y in range(-3, 3):
            for X in range(round(X0 - R), round(X0 + R)):
                d = ((X + .5 - X0) / R) ** 2 + ((Y + .5) / ry) ** 2; e = ((X + .5 - X0) / (R - 1.7)) ** 2 + ((Y + .2) / (ry - .75)) ** 2
                if d < 1 and 0 <= y - h + Y < a.shape[0]: a[y - h + Y, X, :3] = 色[0] if e < 1 and Y < 1 else 色[1] if e < 1 else 色[6] if X > X0 + R * .25 else 色[5] if Y < 0 or X > X0 - R * .5 else 色[4]
def 画盘(a, rot, x=盘, y=地):
    """转盘：盘面一圈沿、立轴、脚底下那只大木轮。木纹跟着转"""
    X0, Y0 = x - CAM[0], y - CAM[1]; W = [(52, 27, 25), (84, 49, 40), (120, 76, 56), (160, 110, 78), (212, 160, 112)]
    def put(X, Y, c): a[Y, X, :3] = c
    for dx in range(-3, 4):
        for Y in range(Y0 - 盘高 + 4, Y0 - 5): put(X0 + dx if abs(dx) < 3 else X0 + dx * (Y % 9 == 4), Y, W[[0, 1, 1, 2, 2, 3, 0][dx + 3]] if abs(dx) < 3 else W[1])
    for R, top, th, k in ((16, Y0 - 盘高, 3, 1.), (18, Y0 - 6, 4, 1.)):
        for dx in range(-R, R + 1):
            t = math.asin(max(-1, min(1, dx / R))); 纹 = (t + rot * math.tau * k) % (math.tau / 6) < .22
            for j in range(-1, th):
                if j == -1 and abs(dx) > R - 3: continue
                if j == th - 1 and abs(dx) > R - 2: continue
                s = 3 if j == -1 else 2 if j < th - 1 else 0
                if j >= 0 and 纹: s -= 1
                if dx > R * .55: s += 1
                if j <= 0 and dx > R * .7: s = 4
                put(X0 + dx, top + j, W[max(0, s)])
    for dx in range(-22, 23):                                                          # 影子
        for j in range(2):
            if abs(dx) < 22 - j * 5: a[Y0 + j, X0 + dx, :3] = (a[Y0 + j, X0 + dx, :3] * .62).astype(np.uint8)
# ---------------------------------------------------------------- 人
e0 = np.zeros((68, 80, 4), np.uint8); CP.INSIDE = True; CP.SKIP.append("转盘"); T.WHERE = "sand_huaishu"; 底 = shot(CAM, "noon", crowd_new, {"sand_manyi": (e0, 1)}, None)[1]
满x = 盘 + 39; 满 = []
def 去蝇(q):
    """现成那几格是赶苍蝇，这儿没有苍蝇：和身子不挨着的小点去掉"""
    from scipy import ndimage as N; l, n = N.label(q[..., 3] > 127, np.ones((3, 3))); q = q.copy(); q[l != 1 + np.argmax(N.sum(l > 0, l, range(1, n + 1)))] = 0; return q
for i in range(14): z = shine(去蝇(cellof(游 / "art/patrol", "sand_manyi", i)), 满x, 地, True, CAM, "sand_huaishu", 0., "sand_huaishu/pi"); 满.append((z[0], z[1], z[2]))
def 满姨(m):
    """眼睛一直闭着。塌了睁一只眼，伸手，托住，放下，接着睡"""
    if m.state == "托": u = m.st; return 12 if u < .22 else 6 if u < .34 else 7 if u < .5 else 8 if u < 2.6 else 11
    if m.state == "塌" and not m.taught: return 4 if m.st < .3 else 12
    if m.state == "收": return 12 if .9 < m.st < 2.0 else 13 if .7 < m.st < 2.2 else 0
    if m.taught and m.k == 0 and m.st < .4 and m.falls == 1: return 11 if m.st < .2 else 0
    return (0, 1, 2, 3)[int(m.all / .45) % 4]
def 晒(q): Kc = SUN["种类"]["主角"]; z = to_lab(q[..., :3] / 255.); q = q.copy(); q[..., :3] = np.round(to_rgb((tone(z, Kc["晒"]) * .35 + tone(z, Kc["影"]) * .65)) * 255); return q
class 她:
    """站在转盘左边。近的那条触手扶左边，远的那条从后头绕过去扶右边"""
    def __init__(s): s.h = H.Hero(lambda x, y: y >= 地, 盘 - 31, 地 - 1, 1); [s.h.step(1 / 60) for _ in range(60)]; s.近 = s.远 = 0.; s.nl = s.nr = None; s.wet = 0.
    def step(s, m, dt=1 / 60):
        c, r = 样子(m); j = min(len(c) - 1, int(m.hand * len(c))); going = m.state == "拉"; X = 盘 + c[j]; Y = 地 - 盘高 - j; p = m.push
        L = complex(X - r[j] - (0 if p > 0 else 3.4 if p < 0 else 1.6), Y); R = complex(X + r[j] + (0 if p < 0 else 3.4 if p > 0 else 1.6), Y - 2)
        if not going: L = complex(盘 - 21, 地 - 盘高 - 4 - (3 if m.state == "塌" else 0)); R = complex(盘 - 17, 地 - 盘高 - 14)
        k = 1 - math.exp(-dt * 16); s.nl = L if s.nl is None else s.nl + (L - s.nl) * k; s.nr = R if s.nr is None else s.nr + (R - s.nr) * k; s.out = going
        s.h.step(dt); s.h.lean += ((p * 1.6 if going else -1.5 if m.state == "塌" else 0) + m.a * 1.2 - s.h.lean) * (1 - math.exp(-dt * 9))
    def body(s):
        l = s.h.legs; keep = list(l); s.h.legs = [q for i, q in enumerate(keep) if i not in (2, 5)]; q = s.h.paint(1 / 20); s.h.legs = keep; return q
    def arm(s, far, tip=False):
        o = complex(*H.CO) - complex(s.h.px, s.h.py); g = (s.nr if far else s.nl) + o; a = complex(H.CO[0] + (9 if not far else 6), H.CO[1] - 19); im = np.zeros((H.CH, H.CW, 4), np.uint8)
        if far: b, c = a + complex(12, -16), g + complex(-13, -9)                                                # 从泥后头拱过去
        else: b, c = a + complex(9, 8), g + complex(-9, 7)
        P = [H.bez(a, b, c, g, i / 32) for i in range(33)]; e = g
        for i in range(5): w = (.5 + .42 * i) * (1 if far else -1); e += complex(math.cos(w) * (1 if not far else .4), math.sin(w) * (1 if far else 1)) * .9; P.append(e)      # 尖儿贴着泥卷一点
        H.draw_tube(im, P, far, -99, None if not tip else [i > 29 for i in range(len(P))], 1.25); return im
def 贴(A, q, x, y):
    h, w = q.shape[:2]; X, Y = x - CAM[0], y - CAM[1]; x0, y0, x1, y1 = max(0, X), max(0, Y), min(480, X + w), min(270, Y + h); s = q[y0 - Y:y1 - Y, x0 - X:x1 - X]; m = s[..., 3] > 127; A[y0:y1, x0:x1][m] = s[m][:, :3]
class 水:
    def __init__(s): s.p = []; s.r = np.random.default_rng(2)
    def step(s, m, dt=1 / 60):
        c, r = 样子(m); j = int(m.hand * len(c)) if len(c) else 0; j = min(j, len(c) - 1)
        if m.push and s.r.random() < .16: s.p.append([盘 + c[j] - m.push * r[j], 地 - 盘高 - j, -m.push * s.r.uniform(8, 30), s.r.uniform(-34, -6), .8])
        if m.state == "塌" and m.st < .05: s.p += [[盘 + s.r.uniform(-12, 12), 地 - 盘高 - 5, s.r.uniform(-60, 60), s.r.uniform(-90, -30), .8] for _ in range(6)]
        for q in s.p: q[3] += 230 * dt; q[0] += q[2] * dt; q[1] += q[3] * dt; q[4] -= dt
        s.p = [q for q in s.p if q[4] > 0 and q[1] < 地]
def 一格(m, g, w):
    A = 底.copy(); cx, cy = H.CO; hx, hy = g.h.px - cx, g.h.py - cy; c, r = 样子(m)
    贴(A, 晒(g.arm(True)), hx, hy); 画盘(A, m.rot); 贴(A, 晒(g.body()), hx, hy); 开 = max(0., min(1., (m.q - .25) * 2.2)) if m.H > 12.5 else 0.
    画泥(A, 盘 - CAM[0], 地 - 盘高 - CAM[1] - 1, c, r, m.rot, 开, 1., m.hand * m.H if m.state == "拉" else None, 1. if m.state != "收" else max(.6, 1 - m.st * .3))
    if g.out: 贴(A, 晒(g.arm(True, True)), hx, hy)
    贴(A, 晒(g.arm(False)), hx, hy); i = 满姨(m); q, x, y = 满[i]; 贴(A, q, x - (2 if i == 8 and m.a > .1 else 0), y)
    for p in w.p: X, Y = round(p[0]) - CAM[0], round(p[1]) - CAM[1]; A[Y, X] = 色[5]
    return I.fromarray(A)
def 小罐(c, r, 高):
    """同一只，缩小了放到镇上：烧过，干的，颜色浅一档。返回 RGBA，脚底正中在 (15, 底行)"""
    n = len(c); h = max(4, round(n * 高 / 41)); u = np.linspace(0, n - 1, h); k = 高 / 41; q = np.zeros((h + 3, 31, 4), np.uint8); c2, r2 = np.interp(u, range(n), c) * k, np.maximum(1.6, np.interp(u, range(n), r) * k)
    烧 = np.array([(66, 30, 26), (112, 54, 40), (152, 80, 56), (190, 112, 76), (222, 150, 104), (246, 196, 144)], np.uint8)
    for j in range(h):
        Y = h + 2 - j; 斜 = (r2[min(h - 1, j + 1)] - r2[max(0, j - 1)]) / 2
        for X in range(round(15.5 + c2[j] - r2[j]), round(15.5 + c2[j] + r2[j])): t = (X + .5 - 15.5 - c2[j]) / r2[j]; v = .5 - .3 * abs(t + .3) - .1 * 斜 + (.12 if j == round(h * .55) else 0); q[Y, X] = (*烧[int(np.clip(v * 6 + 1, 0, 5))], 255)
        if j: q[Y, round(15.5 + c2[j] + r2[j]) - 1, :3] = 烧[4]
    for X in range(round(15.5 + c2[-1] - r2[-1]), round(15.5 + c2[-1] + r2[-1])): q[2, X] = (*烧[5], 255); q[3, X] = (*(烧[0] if abs(X + .5 - 15.5 - c2[-1]) < r2[-1] - 1 else 烧[4]), 255)
    return q
def 玩(seed, delay, wrong=True, 看=None, 尾=2.6):
    m = 泥(seed, not wrong); g = 她(); p = 人(delay, seed, wrong); w = 水(); o = []; n = 0; end = 0.
    while end < 尾:
        k = p.key(m) if m.all > .3 else 0; m.step(k); g.step(m); w.step(m); n += 1; end += (m.state == "收") / 60
        if 看: 看(m, g, w, n)
    return m
框 = (78, 92, 238, 192)
if __name__ == "__main__":
    F = []; 要 = [("泥往右歪", lambda m: m.state == "拉" and m.a > .3), ("跟着往右按，越扶越歪", lambda m: m.state == "拉" and m.a > .85), ("塌了，满姨睁一只眼", lambda m: m.state == "塌" and m.st > .4), ("伸手在右边一托", lambda m: m.state == "托" and m.st > .75), ("泥正了，她接着睡", lambda m: m.taught and m.st > 1.4), ("第一截：慢慢倒", lambda m: m.k == 0 and m.H > 17 and m.push), ("第二截：两下一停", lambda m: m.k == 1 and m.H > 26 and m.push), ("第三截：手忙脚乱", lambda m: m.k == 2 and m.H > 35 and abs(m.a) > .3 and m.push), ("转盘停了，她看一眼", lambda m: m.state == "收" and m.st > 1.6)]; 刻 = []
    def 看(m, g, w, n):
        if n % 3 == 0 and FILM: F.append(一格(m, g, w).crop(框))
        if len(刻) < len(要) and 要[len(刻)][1](m): 刻.append((要[len(刻)][0], 一格(m, g, w).crop(框)))
    m = 玩(4, .25, True, 看); print(m.名(), round(m.all, 1), "秒", len(刻)); board(刻, OUT / "拉坯九刻.png", cols=3, sc=4)
    if FILM:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "640x400", "-r", "20", "-i", "-", "-filter_complex", "split[a][b];[a]palettegen=max_colors=200:stats_mode=diff[p];[b][p]paletteuse=dither=none", str(OUT / "拉坯.gif")], stdin=subprocess.PIPE)
        for a in F: p.stdin.write(a.resize((640, 400), 0).tobytes())
        p.stdin.close(); p.wait(); print("拉坯.gif", len(F))
