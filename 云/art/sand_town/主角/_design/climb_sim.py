"""爬梯子：身子挂在梯子一边、脸朝着梯子往上看，两只手一上一下抓横档，触手缠住立杆和横档。图从 hero_small.png 第 0、7 张拆开重拼，朝左整个翻过来。"""
from hero_sim import *
OFF = 13                                                         # 身子正中离梯子正中多远
NEAR, FAR_ = [(36, 58, 62), (48, 80, 74), (70, 104, 86), (94, 132, 104)], [(20, 28, 42), (28, 44, 54), (36, 58, 62), (50, 80, 76)]
IVORY = {"L": (240, 231, 215), "M": (221, 211, 191), "D": (176, 164, 152), "K": (128, 112, 112)}; CUFF = [(140, 64, 64), (94, 36, 52)]
FIST = [".LLLL.", "LLLLLM", "LMLMLM", "LMLMMD", ".DMDD."]; OPEN = ["L.L.L.", "L.LLLM", "LLLLLM", ".LLLMD", "..MMD."]      # 握住横档的拳头；松开去够下一档的手
def torso():
    """没有胳膊的身子：第 7 张两只手甩开了，腰和下摆都露着；肩膀用第 0 张"""
    a, b = SHEET[:, :FW], SHEET[:, 7 * FW:8 * FW]; o = np.zeros_like(a)
    left = {**{y: 32 for y in range(33, 36)}, **{y: 33 for y in range(36, 44)}, 44: 32, 45: 32, 46: 31, 47: 31, 48: 30, 49: 30, 50: 29, 51: 28, 52: 28, 53: 28}
    for y in range(26, FH):
        src = a if y < 36 else b
        for x in range(FW):
            c = src[y, x]
            if c[3] < 128 or y >= 33 and not left.get(y, 28) <= x <= (47 if y < 45 else 49 + (y - 45) // 3): continue
            o[y, x] = c
        if y >= 36:                                               # 甩出去的袖子压着的地方，用旁边那一列的布补上
            xs = np.nonzero(o[y, :, 3])[0]
            if len(xs):
                for x in range(left.get(y, 28), xs[0]): o[y, x] = o[y, xs[0]]
    o[33:38, 45:49][np.all(o[33:38, 45:49, :3] > 170, -1)] = (36, 58, 62, 255)      # 侧着身，胸口那块白手绢看不见，留着像多出一根手指
    for y in range(26, 29):
        for x in range(34, 46):
            if o[y, x, 3] and tuple(o[y, x, :3]) in {(74, 34, 52), (248, 239, 212)}: o[y, x, :3] = (128, 58, 62)      # 嘴归脑袋那一层
    return o
def head(lv):
    """抬头：帽子和脸一列一列错开（前头往上、后脑勺往下），五官另画，往上、往前挪。lv = 0 平视 1 抬一半 2 抬足"""
    a = SHEET[:, :FW].copy(); a[28:] = 0; c = a[..., :3].astype(int); skin = (c[..., 0] > c[..., 1] * 1.35) & (c[..., 0] > 90) | (np.arange(FH)[:, None] < 26); a[(np.arange(FH)[:, None] >= 26) & ~skin] = 0
    if lv:
        for y in range(19, 24):                                   # 先把眼睛、眉头抹掉
            for x in range(33, 48):
                if a[y, x, 3] and (tuple(a[y, x, :3]) in {(236, 217, 178), (30, 20, 36), (74, 34, 52), (245, 201, 92), (220, 150, 50)}): a[y, x, :3] = (128, 58, 62) if x > 36 else (140, 64, 64)
        for y in range(25, 28):
            for x in range(36, 46):
                if a[y, x, 3] and tuple(a[y, x, :3]) in {(74, 34, 52), (248, 239, 212)}: a[y, x, :3] = (140, 64, 64)
    o = np.zeros_like(a)
    for x in range(FW):
        d = rnd((37 - x) * lv / 11.); j = np.nonzero(a[:, x, 3])[0]
        if len(j): o[np.clip(j + d, 0, FH - 1), x] = a[j, x]
    if lv:
        up = lv; W, Yl, Yd, K, B = (236, 217, 178), (245, 201, 92), (220, 150, 50), (30, 20, 36), (74, 34, 52)
        def put(x, y, q): o[y, x] = (*q, 255)
        for ex, n in ((36, 4), (45, 3)):                          # 眼睛：黑眼珠顶在前上角
            y = 21 - up - (1 if ex > 40 else 0) + (lv == 1)
            for i in range(n): put(ex + i, y, (W, Yl, Yl, K)[i + (4 - n)] if n == 4 else (Yl, Yl, K)[i]); put(ex + i, y + 1, (Yd, Yd, K, K)[i] if n == 4 else (Yd, K, K)[i])
        y = 26 - up
        for x in range(40, 45): put(x, y - (x > 42), B)
        put(44, y - 2, (248, 239, 212))
    return o
TORSO, HEADS = torso(), [head(i) for i in range(3)]
def ik(a, b, l1, l2, side):
    """胳膊肘在哪：肩、手、两截多长，肘往哪边弯。够不着就不会发生（手的范围比胳膊短）"""
    v = b - a; d = min(abs(v), l1 + l2 - 1.5); k = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(l1 * l1 - k * k, 0)); u = v / abs(v); return a + u * k + u * 1j * h * side
class Hand: pass
class Climber(Hero):
    def climb(s, dt, x, y, look=2.):
        """x = 身子正中（离梯子 OFF），y = 脚底。s.lx = 梯子正中，s.rungs = 横档的 y"""
        f = s.facing
        if s.mode != "climb":
            s.mode = "climb"; s.pull = {}; s.look = 0.; s.hands = []
            for i in range(2): h = Hand(); h.near = i == 0; h.at = h.frm = h.goal = V(x + f * (6 if h.near else 14), y - 34); h.t = 1.; h.hold = False; h.dur = .14; s.hands.append(h)
            for l in s.legs: l.coil = 0.; l.st = GROPE; l.anchor = l.goal_a = None; l.t = 1.; l.from_ = [p for p in s.shape(l)]
        s.clock += dt; s.adv = V(x - s.x, y - s.y); s.x, s.y = x, y; s.vel = 0.; s.place(); s.springs(dt); s.cloth(dt, 0); go = s.adv.imag / dt; s.look += ((look if go < 5 else 0) - s.look) * (1 - math.exp(-dt * 9)); s.lean *= 1 - dt * 8; s.breath = math.sin(s.clock * 2.4) * .8 if abs(go) < 5 else 0.
        # 手：近的在脸前头，远的在帽檐外边。掉到下限（往下爬是顶到上限）就换到两档以外，另一只手一定抓着
        for h in s.hands:
            lo, hi = (-26, -45) if h.near else (-36, -56); d = h.at.imag - y
            if h.t < 1:
                h.t = min(1, h.t + dt / h.dur); k = h.t * h.t * (3 - 2 * h.t); w = math.sin(k * math.pi); h.at = lerp(h.frm, h.goal, k) + V(f * w * 3, -w * 2)
                if h.t >= 1: h.at = h.goal; h.hold = True; s.pull[h.rung] = 1.; s.bob_v += 14; s.hat_v -= 4
                continue
            o = s.hands[h.near]; bad = not h.hold or d > lo or d < hi
            if bad and (o.hold and o.t >= 1 or not h.hold):
                want = y + (hi + 2 if go < -5 else lo - 2 if go > 5 else (lo + hi) / 2); q = min((r for r in s.rungs if (r != getattr(o, "rung", None) or r == s.rungs[0]) and hi - 6 <= r - y <= lo + 4), key=lambda r: abs(r - want), default=None)
                if q is not None: h.rung = q; h.frm = h.at; h.goal = V(s.lx + f * (-2 if h.near else 3), q); h.t = 0.; h.hold = False
        busy = sum(l.t < 1 for l in s.legs); worst, wk = None, 0.
        for i, l in enumerate(s.legs):
            kind = "hang" if i < 3 else "rail" if i == 4 else "rung"; l.kind = kind
            if kind == "rail": l.t = 1.; l.anchor = min(y + REACHES[i], s.rungs[-1] - 19)
            if kind != "rung": continue
            a, b = REACHES[i]
            if l.t < 1:
                l.t = min(1, l.t + dt / l.dur)
                if l.t >= 1: l.anchor = l.goal_a; s.pull[min(s.rungs, key=lambda r: abs(r - l.anchor))] = .7; s.bob_v += 8; s.hem_v += f * 6
                continue
            d = None if l.anchor is None else l.anchor - y; k = 99 if d is None else max(d - b, a - d)
            if k > wk: worst, wk = i, k
        if worst is not None and (busy < 1 or wk > 6 and busy < 2):
            i = worst; l = s.legs[i]; a, b = REACHES[i]; want = y + (a + 3 if go < -5 else b - 3 if go > 5 else (a + b) / 2)
            if l.kind == "rung": used = [q.goal_a for q in s.legs if q is not l and getattr(q, "kind", 0) == "rung"]; want = min(s.rungs, key=lambda r: abs(r - want) + 20 * (r in used))
            l.from_ = [p for p in l.nodes]; l.goal_a = want; l.t = 0.; l.dur = .15
        for r in list(s.pull): s.pull[r] -= dt * 3.5
        s.pull = {r: v for r, v in s.pull.items() if v > 0}
        for i, l in enumerate(s.legs): s.wind(i, l, dt)
        s.legs[0].tip = s.legs[0].nodes[-1]
    def shape_on(s, i, l, A):
        """缠好的样子：一串点，和每一点在梯子前头还是后头。A = 缠在多高"""
        f = s.facing; r = s.root(l) + 1j * s.bob; X = lambda k: s.lx + f * k; n = M
        if l.kind == "hang":                                      # 不出力的两条：松松垂着，尖儿卷起来，跟着身子晃慢半拍
            q = math.sin(s.clock * 2.1 + l.seed) * 3 + s.hem_x * .8; L = (17, 23, 15)[i]; P = [r, r + V(-f * (3 - i * 2) + q * .3, L * .3), r + V(-f * (4 - i * 3) + q * .7, L * .62), r + V(-f * (2 - i * 2) + q, L * .88), r + V(f * (1 + i) + q, L), r + V(f * (4 + i) + q, L - 3), r + V(f * (3.4 + i) + q, L - 6)]; Z = [0] * 7
        elif l.kind == "rail":                                    # 立杆：转着圈往下缠。前、后、前、后
            c = -5.2 if i == 4 else 5.2; P = [r, lerp(r, V(X(c), A), .5) + V(0, 5 if i == 4 else 2.5)]; Z = [0, 0]
            for j in range(17):                                   # 圈是钉在杆子上的：身子往上走，触手顺着自己的圈一路旋上去，不是整条平移
                yy = A + j * 1.05; p = yy * math.tau / 10.6 + i; P.append(V(X(c) + f * math.sin(p) * 4.3, yy)); Z.append(int(math.cos(p) < 0))
            while len(P) > 8 and (P[-1].real - X(c)) * f < 1: P.pop(); Z.pop()      # 尖儿不许孤零零露在杆子另一边：绕到后面又没绕回来的，藏在杆子后头
        else:                                                     # 横档：从上头搭过去，绕到后面，尖儿从前面卷上来
            c = 2.2 if i == 5 else -1.8; d = X(c); P = [r, lerp(r, V(d, A), .45) + V(-f * 1, 5 if A > r.imag + 8 else 9), V(d - f * 5, A - 3.5), V(d - f * 1, A - 3.2), V(d + f * 1.6, A - .4), V(d + f * 1.2, A + 3.4), V(d + f * 3.4, A + 4.6), V(d + f * 5.4, A + 1.4), V(d + f * 5.6, A - 2.6), V(d + f * 4., A - 5.4), V(d + f * 2.4, A - 5)]; Z = [0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0]
        d = np.r_[0, np.cumsum(np.abs(np.diff(np.array(P))))]; out, zs = [], []
        for j in range(n):
            q = d[-1] * j / (n - 1); k = min(int(np.searchsorted(d, q, "right")) - 1, len(P) - 2); t = (q - d[k]) / max(d[k + 1] - d[k], 1e-6); out.append(cubic(P[k], P[k + 1], P[max(k - 1, 0)], P[min(k + 2, len(P) - 1)], t)); zs.append(Z[k] if t < .5 else Z[k + 1])
        return out, zs
    def wind(s, i, l, dt):
        f = s.facing
        if len(l.from_) != M: q = np.array(l.from_); t = np.linspace(0, len(q) - 1, M); l.from_ = list(np.interp(t, range(len(q)), q.real) + 1j * np.interp(t, range(len(q)), q.imag))
        if l.kind == "hang":
            P, l.z = s.shape_on(i, l, 0); k = 1 - math.exp(-dt * 9); l.nodes = [lerp(a + s.adv * (1 - .35 * j / M), b, k) for j, (a, b) in enumerate(zip(l.nodes if len(l.nodes) == M else l.from_, P))]; l.nodes[0] = P[0]; return
        if l.t >= 1 and l.anchor is not None: l.nodes, l.z = s.shape_on(i, l, l.anchor); return
        if l.goal_a is None: l.nodes = list(l.from_); l.z = [0] * M; l.from_ = [p + s.adv for p in l.from_]; return
        P, z = s.shape_on(i, l, l.goal_a); r = s.root(l) + 1j * s.bob; k = l.t; w = math.sin(k * math.pi)      # 换档：先从尖儿松开，往外兜一下，再从根到尖儿一圈圈贴上去
        nodes = []
        for j in range(M):
            u = j / (M - 1); q = sm(clamp(k * 1.7 - u * .7, 0, 1)); p = lerp(l.from_[j], P[j], q) + V(-f * 4 if i == 4 else f * 1.5, -1.5) * w * math.sin(u * math.pi); nodes.append(p)
        nodes[0] = r; l.nodes = nodes; l.z = z if k > .72 else [0] * M
    def paint(s, dt):
        if s.mode != "climb": return super().paint(dt)
        im = np.zeros((CH, CW, 4), np.uint8); f = s.facing; o = V(*CO) - V(s.px, s.py); lad = s.ladder() if hasattr(s, "ladder") else None
        hem = CO[1] - 13 + rnd(s.bob + s.breath); rail = np.arange(CW) - CO[0] + s.px - s.lx; rail = np.abs(rail) > 3
        for i in (0, 1, 2, 4, 3, 5):
            l = s.legs[i]; pts = [p + o for p in l.nodes]
            for back in (1, 0):                                  # 腿只从大衣底下出来
                t = np.zeros_like(im); draw_tube(t, pts, i < 3, hem, [z == back for z in l.z], 2.1 if i == 4 else 1.6); t[:hem] = 0; m = t[..., 3] > 0
                if back: t[..., :3] = (t[..., :3] * .74).astype(np.uint8)      # 绕到后面的那半圈暗一档，再被木头挡住
                if back and lad is not None: m &= ~(lad & rail if i == 4 else lad)      # 绕立杆的那条不会被横档挡住
                im[m] = t[m]
        c = np.zeros((FH, FW, 4), np.uint8); lift = rnd(s.bob + s.breath); s.arm(c, s.hands[1], lift); t = np.arange(FH) - 41
        for y in range(FH): k = clamp(t[y] / 13, 0, 1); d = rnd(s.hem_x * f * k * k); q = np.roll(TORSO[y], d, 0); m = q[:, 3] > 127; c[y][m] = q[m]
        h = HEADS[int(clamp(rnd(s.look), 0, 2))]; hy = clamp(rnd(s.hat), -1, 1); h = np.roll(h, (hy if s.look < 1 else 0, 0), (0, 1)); m = h[..., 3] > 127; c[m] = h[m]
        cm = SHEET[26:33, :FW]; m = (cm[..., 3] > 127) & (cm[..., 1] > cm[..., 0]); c[26:33][m] = cm[m]      # 衣领压在下巴前头
        s.arm(c, s.hands[0], lift)
        if f < 0: c = c[:, ::-1]
        x = CO[0] + (-(FW - 1 - FOOT[0]) if f < 0 else -FOOT[0]); y = CO[1] - FOOT[1] + lift; m = c[..., 3] > 127; im[y:y + FH, x:x + FW][m] = c[m]; return im
    def arm(s, c, h, lift):
        p = V((h.at.real - s.px) * s.facing + FOOT[0], h.at.imag - s.py + FOOT[1] - lift); a = V(34, 35) if h.near else V(46, 35); pal = NEAR if h.near else FAR_; w = p + V(-2.5, 3.5) if h.near else p + V(-.5, 4.5); e = ik(a, w, 11, 12.5, 1) if h.near else ik(a, w, 11.5, 14, 1 if w.real > a.real else -1)
        pts = [bez(a, lerp(a, e, .75), lerp(w, e, .75), w, i / 60) for i in range(61)]; yy, xx = np.mgrid[:FH, :FW]; P = np.array(pts); d = np.hypot(xx[..., None] - P.real, yy[..., None] - P.imag); i = d.argmin(-1); r = 2.9 - i / 60 * .55; m = d.min(-1) <= r; q = P[i]; v = ((xx - q.real) * -.55 + (yy - q.imag) * -.8) / r
        lv = np.clip(np.floor(v * 1.7 + 1.9), 0, 3).astype(int); c[m] = np.dstack([np.array(pal, np.uint8)[lv], np.full(lv.shape, 255, np.uint8)])[m]; k = m & (i >= 54); c[k, :3] = np.where((v > 0)[..., None], CUFF[0], CUFF[1])[k]
        g = FIST if h.t >= 1 and h.hold else OPEN; x0, y0 = rnd(p.real) - 3, rnd(p.imag) - 2
        for y, row in enumerate(g):
            for x, ch in enumerate(row):
                if ch != "." and 0 <= y0 + y < FH and 0 <= x0 + x < FW: c[y0 + y, x0 + x] = (*(IVORY[ch] if h.near else IVORY["LMDK"[min("LMDK".index(ch) + 1, 3)]]), 255)
M = 26
REACHES = {4: 5, 5: (-16, -3), 3: (3, 16)}      # 4 缠着近处那根立杆一路旋上去（一个数：缠在脚底上下哪儿）；5、3 轮流搭横档（一段：过了下限就松开往上换）
sm = lambda t: t * t * (3 - 2 * t)
