"""凉了的窑（能走进去）→ art/sand_town/yao/{屋身,室内,前墙}.png。画布 650×320，左上角 (3770, 540)。
外面整条一次画完：窑背的边（窑背线往下 6 格）算屋身，下面算前墙；屋里另画。窑背线、坡面线一格不能动。"""
from 窑库 import *
X0, Y0, W, H = 3770, 540, 650, 320; XL, XR = 3774, 4409
def top(x): x = np.asarray(x, float); return np.where(x < 3796, 788 + .055 * np.clip(3796 - x, 0, 99) ** 1.75, np.where(x > 4392, 564.5 + .045 * np.clip(x - 4392, 0, 99) ** 1.8, KB(x)))
E = [3820, 3884, 3962, 4024, 4087, 4156, 4215, 4283, 4331, 4373]      # 一节一节的分界
KIND = ['mud', 'mud', 'sag', 'mud', 'brick', 'mud', 'rub', 'brick', 'mud']
STOKE = [3846, 3902, 3986, 4064, 4141, 4186, 4240, 4312, 4350]; DOOR = {1: (3930, 26, 36, 'half'), 3: (4048, 22, 33, 'shut'), 4: (4120, 26, 37, 'half'), 6: (4259, 22, 34, 'shut'), 8: None}
def arch(s, cx, w, h, grow=0): hw = w / 2 + grow; v = G(cx) - s.Y; r = hw; sp = h - w / 2 + 2; return (np.abs(s.X - cx) < hw) & ((v < sp) | (np.hypot((s.X - cx) / hw, (v - sp) / (w / 2 - 2 + grow)) < 1))
def ring(s, cx, w, h, t, mat, z, seed):                  # 一圈立着的券砖：每块深浅不一，缝朝着圆心
    m = arch(s, cx, w, h, t) & ~arch(s, cx, w, h); v = G(cx) - s.Y; sp = h - w / 2 + 2; a = np.where(v > sp, np.arctan2(v - sp, s.X - cx) * (w / 2 + t / 2) / 4.4, np.where(s.X > cx, -1, 9) + (v - sp) / 4.6 * np.where(s.X > cx, 1, -1) ); i = np.floor(a); f = a - i; r = cellrand(i.astype(int) + 20, 3, seed); s.put(z + r * .8, m, mat, (r - .5) * 2 - .8 * (f < .2), over=True); return m
def outside():
    s = Relief(X0, Y0, W, H, 0); X, Y = s.X, s.Y; T = top(X); g = G(X); v = g - Y; h = g - T; body = (X > XL) & (X < XR) & (Y >= T) & (Y < g + 1)
    n = np.clip(np.searchsorted(E, X, 'right') - 1, -1, 8); a = np.array(E + [4409])[np.clip(n, 0, 9)]; b = np.array(E + [4409])[np.clip(n + 1, 0, 9)]; t = np.clip((X - a) / (b - a) * 2 - 1, -1, 1); rel = np.clip(v / h, 0, 1)
    z = 9 * np.sqrt(np.clip(1 - .72 * t * t, 0, 1)) * np.where(rel < .5, 1, np.sqrt(np.clip(1 - ((rel - .5) / .56) ** 2, 0, 1))) + 3.4 * np.clip(1 - v / 9, 0, 1) ** 1.5; z = z + .5 * bnoise(X, v, 19, 13, 5)
    s.put(z, body, MUD)
    # ---- 每一节的墙：哪年修的，用什么修的
    for i, kd in enumerate(KIND):
        c = body & (n == i); q = lambda: (n == i)
        if kd == 'brick': s.put(z + .2, c, BRK)
        if kd == 'rub': s.put(z + .6, c & (v < 24 + 3 * wave(X, 9, 4)), STN)
        if kd == 'sag':                                  # 拿烧坏的匣钵垒的一节：一个个圆筒底朝外，缝里塞泥
            s.put(z - 1.6, c, MUD, -.7); R = 5.7; rr = np.random.default_rng(6); y = 5.6; row = 0
            while y < 46:
                x = E[i] + 9 + (row % 2) * 5.6
                while x < E[i + 1] - 5:
                    cy = G(x) - y; r = R + rr.uniform(-.7, .3); m = np.hypot(X - x, Y - cy); zz = float(z[int(np.clip(cy - Y0, 0, H - 1)), int(x - X0)]); M = (SAG, SAG2, SAG3, SAG)[rr.integers(0, 4)]; ok = c & (cy - r > T + 4)
                    if rr.random() > .06: s.put(zz + 1.8 + 0 * X, ok & (m < r), M, rr.uniform(-.5, .5) + .1 * (m > r - 1.3)); s.dig(ok & (m < r - 1.7), 1.7, None, -.9 + rr.uniform(-.3, .3)); (rr.random() < .3) and s.dig(ok & (m < r - 1.8), 2.2, SAG3.new(L=.42), -.6)
                    x += 2 * R - .2
                y += 9.9; row += 1
    # 掉了泥皮，露出里面的窑砖；新补的一块块浅色的泥，边上看得见厚薄
    for cx, cy, rx, ry, k in ((3866, 20, 15, 9, 0), (3906, 41, 13, 6, 1), (4032, 12, 11, 8, 2), (4076, 37, 12, 7, 3), (4171, 15, 13, 10, 4), (4205, 40, 9, 6, 5), (4344, 17, 11, 9, 6), (4364, 40, 8, 6, 7)):
        e = np.hypot((X - cx) / rx, (v - cy) / ry) + .42 * bnoise(X, v, 7, 5, 40 + k) + .13 * wave(X + v, 2.4, k); m = body & (e < 1) & (v < h - 4); s.put(z - 1.1, m, BRK, -.2, over=True); s.stain(body & (e >= 1) & (e < 1.16) & (X < cx + 3) & (s.I == s.mi(MUD)), None, .8)
    for cx, cy, rx, ry, k in ((3853, 31, 12, 8, 0), (3951, 17, 9, 11, 1), (4014, 36, 8, 7, 2), (4103, 22, 8, 12, 3), (4197, 22, 11, 8, 4), (4274, 40, 10, 6, 5), (4300, 16, 14, 9, 6)):
        e = np.hypot((X - cx) / rx, (v - cy) / ry) + .22 * bnoise(X, v, 8, 6, 60 + k); s.put(z + 1.3 * np.clip((1 - e) * 5, 0, 1), body & (e < 1) & (v < h - 3), MUD2, .3 * np.sign(np.sin((X * .8 + v * 1.5) / 2.6)) * (wave(X, 7, k) > 0), over=True)
    # 裂缝，拿湿泥抹住一半
    for x0, y0_, pts in ((4180, 47, ((3, -8), (-3, -8), (4, -7), (-1, -7), (3, -6))), (4318, 44, ((-3, -7), (2, -8), (-3, -8), (3, -6))), (3834, 40, ((3, -7), (-2, -7), (3, -6)))):
        x, y = x0, G(x0) - y0_
        for dx, dy in pts: s.rod(x, y, x + dx, y - dy, 1.3, HOLE.new(L=.36), float(s.under(x, y)) - .8, grain=False); x += dx; y -= dy
    # ---- 扶壁：每节之间顶着一根，石头打底，上面砌砖；下面宽、上面窄，高矮不一
    for i, x in enumerate(E[1:9]):
        hh = (1., .80, .92, .72, 1., .84, .70, .95)[i]; wd = (12, 10, 13, 11, 12, 10, 12, 10)[i]; hi = h * hh - (2 if hh == 1 else 0); w = wd / 2 + 2.6 * np.clip(1 - v / np.maximum(hi, 1), 0, 1) ** 1.4 + .6 * wave(v, 6, i + 3); m = body & (np.abs(X - x) < w) & (v < hi); u = (X - x) / w; zb = 14 + 2.2 * np.sqrt(np.clip(1 - u ** 4, 0, 1)) - 6 * np.clip((v - hi + 9) / 9, 0, 1) ** 1.6 - 1.5 * rel; M = (STN, BRK, STN, SAG.new(tex=sk(t_kbrick)), BRK, STN, BRK, STN)[i]
        s.put(zb, m, M, .2, over=True); s.put(zb + .7, m & (v < 11 + 2 * wave(X, 5, i)), STN, 0, over=True)
        if hh < 1: s.stain(m & (v > hi - 2.2), None, .9)
    # ---- 门：窑口、拆了一半的、还封着的
    def doorway(cx, w, hgt, kd, t=4.6, M=BRK, seed=0):
        zz = 15.; ring(s, cx, w, hgt, t, M.new(tex=None, L=M.L + .03), zz, seed + 11); m = arch(s, cx, w, hgt) & (Y < g + 1); v_ = G(cx) - Y; s.put(0 * X - 2, m, BRK.new(L=.44, C=.05), -.6, over=True); m2 = arch(s, cx + 2.4, w - 3.4, hgt - 3) & m; s.put(0 * X - 12, m2, HOLE, .3 + .8 * bnoise(X, v_, 9, 11, 7), over=True); s.put(0 * X - 7 + .3 * v, m2 & (v < 6.5 - .5 * np.abs(X - cx - 2) + 1.2 * wave(X, 4, 5)), Mat(.52, .022, 50, .5, (4, 3)), -1.2, over=True)
        if kd != 'open':                                  # 封门的砖：干摞着，不抹泥，边上不齐
            hi = (14 + 2.6 * np.floor(2.2 * (wave(np.floor(X / 5.5), 1.4, seed) + .2))) if kd == 'half' else 99; j = np.floor(v_ / 4.6); x = X + (j % 2) * 4.4 + 3 * cellrand(j.astype(int), 1, seed); i = np.floor(x / 8.8); r = cellrand(i.astype(int), j.astype(int), seed + 5); f, q = v_ - j * 4.6, x - i * 8.8
            s.put(9 + r * 1.6 - 1.5 * ((f < .9) | (q < .9)), m & (v_ < hi), BRK.new(tex=None, L=.60, C=.070), (r - .5) * 2.1 - .8 * ((f < .9) | (q < .9)), over=True)
            if kd == 'shut': e = np.hypot((X - cx - 2) / (w * .36), (v_ - hgt * .52) / (hgt * .30)) + .3 * bnoise(X, v_, 6, 5, seed + 2); s.put(0 * X + 11.6, m & (e < 1), MUD2, -.2, over=True)
        return m & (Y < g + 1)
    CLR = np.zeros(X.shape, bool); C2 = np.zeros(X.shape, bool)
    for i, q in DOOR.items():
        if q: m = doorway(*q, seed=i * 3); q[3] == 'half' and CLR.__ior__(m & (s.Z < -5))
    portal = body & (X < 3820); zp = 17 - 5 * np.clip((X - 3812) / 8, 0, 1) ** 2 - 3 * np.clip((3780 - X) / 6, 0, 1) ** 2 - 3.6 * np.clip((rel - .86) / .14, 0, 1); s.put(zp, portal, BRK, -.4, over=True); s.put(zp + .8, portal & (v < 10 + 2 * wave(X, 6, 8)), STN, -.5, over=True); doorway(3794, 25, 41, 'open', 4.8, BRK.new(L=.57), 3)
    tail = body & (X > 4370); zt = 16 - 4 * np.clip((4375 - X) / 5, 0, 1) - 3.6 * np.clip((rel - .88) / .12, 0, 1); s.put(zt, tail, MUD2.new(L=.645), 0, over=True); s.put(zt + .8, tail & (v < 9 + 1.5 * wave(X, 6, 9)), STN, .2, over=True); doorway(4392, 24, 44, 'open', 4.6, BRK.new(L=.60, C=.070), 4)
    # ---- 投柴孔：四块石头围一个小方口，有的塞着砖，有的半开
    for i, x in enumerate(STOKE):
        vv = (27, 30, 24, 33, 31, 29, 33, 30, 31)[i]; cy = G(x) - vv; zz = s.under(x, cy, 3) + 2.4; SF = BRK.new(tex=None, L=.565, C=.062, amp=.8, cell=(5, 4)); s.slab(x - 7.6 - i % 2, cy - 7.4, x + 7.2, cy - 3.6, 0, SF, zz, .3, seed=i, rough=1.1); s.slab(x - 6.2, cy - 4, x - 3.4, cy + 4.6 - i % 3, 0, SF, zz - .8, -.2, seed=i + 1, rough=.9); s.slab(x + 3.4, cy - 4, x + 6.4, cy + 5, 0, SF, zz - .8, -.7, seed=i + 2, rough=.9); s.slab(x - 5.4 + i % 2, cy + 3.8, x + 7.4, cy + 6.6, 0, SF, zz - .2, .2, seed=i + 3, rough=1.)
        m = (np.abs(X - x) < 3.7) & (np.abs(Y - cy) < 4.2); s.put(0 * X + zz - 9, m, HOLE, 0, over=True); i in (2, 5, 8) and s.slab(x - 3.4, cy - 2.6 + (i == 5), x + 3.4, cy + 4.4, 0, BRK.new(tex=None), zz - 1.4, .2, seed=i)
    s.I[~body] = -1; s.light(); s.k = s.k + body * (1.1 * np.clip((rel - .45) / .5, 0, 1) - 1.5 * np.clip(1 - v / 20, 0, 1) - .9 * np.clip(1 - v / 6, 0, 1))
    # 烟黑和火色：越靠窑口越黑、越紫；每个孔往上拖一道，到窑背
    s.k = s.k - (4.4 * np.clip(1.1 - (X - 3774) / 95, 0, 1) + 1. * np.clip(1.1 - (X - 3774) / 330, 0, 1)) * (.55 + .45 * rel) * body * (1 + .25 * bnoise(X, v, 13, 9, 71))
    s.k = s.k - body * (2.6 * np.clip(1 - np.abs(X - 3797) / 27, 0, 1) ** .7 * np.clip((v - 8) / 26, 0, 1) + 1.5 * (X > 4372) * np.clip((v - 26) / 16, 0, 1) + .5 * (X > 4372))      # 窑口熏得最黑，窑尾也挂着烟
    for i, x in enumerate(STOKE): cy = G(x) - (27, 30, 24, 33, 31, 29, 33, 30, 31)[i]; s.soot(x, cy - 7, float(top(x)) + 1, 11 if i % 3 else 14, (4.6, 4., 3.2, 4.4, 3.4, 4.6, 3.8, 3.2, 3.6)[i], i); s.soot(x, cy + 14, cy - 9, 7, 1.6, i + 30)
    for cx, w, hgt, k in ((3794, 25, 41, 3.4), (3930, 26, 36, 2.8), (4048, 22, 33, 2.), (4120, 26, 37, 2.6), (4259, 22, 34, 1.8), (4392, 24, 44, 1.6)): s.soot(cx, G(cx) - hgt + 3, float(top(cx)), w * .8, k, int(cx))
    s.k = s.k - .5 * splash_(X, v)                       # 墙脚溅上来的红土
    s.k = np.where(body & (Y < T + 1.6), np.maximum(s.k, .2) + 2.1, s.k); s.k = np.where(body & (Y >= T + 1.6) & (Y < T + 3.4), s.k + 1., s.k)      # 窑背：踩得发亮的一道边
    img = s.paint(None, hue=5); return s, img, CLR, T, body
def splash_(X, v): e = 7 * (.7 + .3 * wave(X, 23, 8) + .2 * wave(X, 5, 9)); return np.clip(1.3 - v / e, 0, 1)
def inside(CLR):
    """窑里：一条往上爬的拱道。后壁挂着火灰烧出来的一层釉，亮晶晶往下淌；每节之间一道矮隔墙的墙垛；地上铺沙。"""
    s = Relief(X0, Y0, W, H, 0); X, Y = s.X, s.Y; T = top(X); g = G(X); v = g - Y; h = g - T; body = (X > XL + 4) & (X < XR - 4) & (Y >= T + 5) & (Y < g + 1); rel = v / h; IB = Mat(.435, .044, 38, .4, (9, 6), sk(lambda u, w, q: t_kbrick(u, w, q, 12, 5.4, Mat(.415, .034, 20, 0), Mat(.46, .044, 48, 0)))); GLZ = Mat(.425, .034, 74, .3, (6, 11)); GLZ2 = Mat(.50, .042, 76, .2)
    n = np.clip(np.searchsorted(E, X, 'right') - 1, -1, 8)
    z = -10 * np.sqrt(np.clip(1 - np.clip((rel - .45) / .62, 0, 1) ** 2, 0, 1)) + 1.2 * bnoise(X, v, 26, 15, 3); s.put(z, body, IB); dr = (wave(X, 3.4, 21) + .7 * wave(X, 11, 22)) * 11 + 24; gl = body & (v > dr * .8 + 8) & (v < h - 9) & (bnoise(X, v, 31, 19, 23) > -.05); s.put(z + .5 + .5 * wave(X, 2.6, 24), gl, GLZ, .5 * (wave(X, 2.6, 24) > .45)); s.stain(gl & (v < dr + 1.6), GLZ2, .9)
    for i, x in enumerate(E):                            # 每节之间收一道拱：墙垛贴着后壁，拱脚往外撑
        w = 4.6 + 2.4 * np.clip((rel - .62) / .3, 0, 1) ** 2 + .5 * wave(v, 5, i); m = body & (np.abs(X - x) < w); s.put(-3 + 1.4 * np.sqrt(np.clip(1 - ((X - x) / w) ** 2, 0, 1)), m, IB.new(L=.475), .2, over=True)
    for i, x in enumerate(STOKE): vv = (27, 30, 24, 33, 31, 29, 33, 30, 31)[i]; m = (np.abs(X - x - 3) < 3.4) & (np.abs(Y - G(x) + vv) < 3.4); s.put(-6 + 0 * X, (np.abs(X - x - 3) < 5.2 + .5 * wave(Y, 3, i)) & (np.abs(Y - G(x) + vv) < 5 + .5 * wave(X, 3, i)), IB.new(tex=None, L=.49), .2, over=True); s.put(0 * X - 14, m & ((np.abs(X - x - 3) < 2.4) | (Y > G(x) - vv - 2.2)), HOLE, .4 + 1.2 * (Y > G(x) - vv + 1.6), over=True)      # 后壁上对着的投柴孔
    # 地：细沙，踩出一条道；几只垫脚的窑柱、碎匣钵靠着后壁
    fl = body & (v < 5 + .8 * wave(X, 7, 31)); s.put(3 + .4 * v, fl, SANDK.new(L=.545), .3 * wave(X, 9, 32), over=True); s.stain(body & (v < 1.5), None, .9); r = np.random.default_rng(3)
    def sagpile(x, k, seed):                              # 摞着的匣钵，贴后壁
        rr = np.random.default_rng(seed)
        for a in range(k):
            y = G(x) - 4; w = 0
            for q in range(rr.integers(1, 4) if a else 3): ww = rr.uniform(11, 13); hh = rr.uniform(6, 7.4); M = (SAG, SAG3, SAG)[rr.integers(0, 3)].new(L=.50); xx = x + rr.uniform(-.8, .8); u = (X - xx) / (ww / 2); m = (np.abs(u) < 1) & (Y <= y) & (Y > y - hh); s.put(1 + 4 * np.sqrt(np.clip(1 - u * u, 0, 1)), m, M, .7 * (Y < y - hh + 1.4) - .7 * (Y > y - 1), over=True); y -= hh
            x += 13
    for x, k, q in ((3862, 2, 1), (4032, 3, 2), (4176, 2, 5), (4300, 2, 4)): sagpile(x, k, q)
    # 通风井的口：四根粗木头框着，盖板掀在一边，梯子头露出来
    gx = float(G(3990)); s.put(0 * X - 16, body & (np.abs(X - 3990.5) < 11) & (Y > gx - 1 - (X - 3990) * .33) , HOLE, -.6, over=True); [s.rod(3990.5 + d, gx + 3, 3990.5 + d, gx - 12, 2.6, WOODK, 4., .5, seed=4) for d in (-4.6, 4.6)]; [s.rod(3985, gx - q, 3996, gx - q, 1.8, WOODK, 5., .6) for q in (3, 9)]
    s.rod(3978, G(3978) - 1.2, 4003, G(4003) - 1.2, 3.4, WOODK.new(L=.56), 7., .4); s.slab(4006, G(4012) - 23, 4010, G(4012) - 2, 1.4, WOODK.new(L=.54), 3., .4)
    s.I[~body] = -1; s.light(gain=.75, amb=-.2); dp = np.clip((rel - .55) / .5, 0, 1); s.k = s.k - 2.2 * dp - .5
    # 光：从窑口、两扇拆了一半的门、窑尾照进来，一块一块落在后壁和沙地上
    for cx, w, k in ((3794, 26, 2.1), (3930, 22, 1.9), (4120, 22, 1.9), (4392, 24, 2.1)):
        a = X - cx - (v - 4) * -.35 - 10; m = body & (np.abs(a) < w / 2 + 2.5 * wave(v, 7, int(cx))) & (v < h - 12); s.k = s.k + k * m * np.clip(1.2 - v / 44, .25, 1)
    for i, x in enumerate(STOKE): vv = (27, 30, 24, 33, 31, 29, 33, 30, 31)[i]; q = np.maximum(np.abs(X - x - 12 - (vv - 13 - v) * .3) / 4.4, np.abs(v - vv + 13) / 5); s.k = s.k + 1.7 * (body & (q < 1) & (i not in (2, 5, 8)))
    return s.paint(None, hue=4)
def main():
    s, img, CLR, T, body = outside(); inn = inside(CLR); rim = body & (s.Y < T + 6) & ~CLR; d = OUT / 'yao'; d.mkdir(exist_ok=True); ol = lambda a, m: np.where(m[..., None], a, 0).astype(np.uint8)
    out = {'屋身': ol(img, rim), '前墙': ol(img, body & ~rim & ~CLR), '室内': ol(inn, ~rim)}
    for n, a in out.items(): Image.fromarray(a).save(d / f'{n}.png'); print('yao', n, a.shape[1], a.shape[0], '半透明', ((a[..., 3] > 0) & (a[..., 3] < 255)).sum())
    (d / 'yao.json').write_text(json.dumps(dict(id='yao', name='凉了的窑', w=W, h=H, at=[X0 - BX, Y0 - BY], x0=12), ensure_ascii=False, indent=1))
if __name__ == '__main__': main()
