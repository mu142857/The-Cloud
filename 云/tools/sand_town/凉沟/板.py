"""会动的吊桥和码头板面，画成零件。拆桥.py 叫它；别处的吊桥换一套木头色、绳色也用这个。
一块板一个样：宽窄、厚薄、颜色、磨损、歪不歪都不同，看得见板头；每块用绳缠在承重绳上。"""
import numpy as np
A = lambda c: (*[int(v) for v in c[:3]], 255)
def 粗(W, i): return W[int(np.clip(i, 0, len(W) - 1))]
class 小图:
    def __init__(s, w, h): s.a = np.zeros((h, w, 4), np.uint8)
    def 点(s, x, y, c):
        if 0 <= x < s.a.shape[1] and 0 <= y < s.a.shape[0]: s.a[y, x] = A(c)
def 一块(g, x, w, th, c, W, r, 朝, 新=False, 裂=False, top=0):
    """一块板的板头，正面看。同一批锯的，一样厚；最右一列是跟下一块之间的缝，暗的，不漏天。"""
    e = r.uniform(.25, .75) * w; 圈 = r.uniform(3.4, 4.6) if r.rand() < .45 else 99; 亮边 = 0 if 朝 < 0 else w - 2
    for i in range(w):
        for k in range(th):
            q = c
            if 圈 <= np.hypot((i - e) / 1.5, k - th) < 圈 + 1: q = c - 1                          # 年轮露出来的一道弯
            if k == 1 and not (i + int(e)) % 7 < 2: q = c + 1
            if k >= th - 2: q = c - 1
            if i == 亮边 and 0 < k < th - 2: q = c + 1
            if k == 0: q = 5
            if i == w - 1: q = 1 if k else 3                                                        # 缝
            g.点(x + i, top + k, 粗(W, max(q, 1)))
    if 裂:                                                                                          # 裂掉一角的那块：从中间斜着劈开，右边半截底下没了
        i = int(w * .45); [g.点(x + i + k // 2, top + k, W[1]) for k in range(1, th)]; g.a[top + th - 3:top + th, x + i + 3:x + w - 1] = 0; g.点(x + i + 3, top + th - 3, W[1]); g.点(x + w - 3, top + th - 4, W[1])
    if 新: [g.点(x + i, top + 2, W[1]) for i in (1, w - 3)]                                          # 新补的：两个钉眼
def 缠(g, x, n, R, r, 宽=2, 尾=False, top=0):
    """板头上绕着的绳：一道斜一道，兜到底下的承重绳上。"""
    for k in range(n):
        for i in range(宽): g.点(x + i, top + k, R[3] if k == 0 else R[1] if k % 4 == 3 or i == 0 and k > 1 else R[2])
    for i in range(宽): g.点(x + i, top + n, R[0])
    if 尾: [g.点(x + 宽 - 1 + (k > 1), top + n + 1 + k, R[1]) for k in range(int(r.uniform(2, 5)))]
def 横木头(W, R, 朝, r, 式=0, 边=1):
    """桥头底下伸出来的一根圆木，正对着人：中间是锯开的木头面，看得见年轮；两根承重绳从桥那边来，在圆木上缠几道。返回 15×17 的图，圆木的中心在 (7, 7)。
    式：0 绳绕满一圈，外头再压半圈；1 只绕底下和桥那边，上头露着木头皮，垂一截绳尾巴；2 绕满一圈，靠外头打个结。边：桥在它右边 1、左边 -1。"""
    p = 小图(15, 17); c = 7; 心x, 心y = r.uniform(-.6, .6), r.uniform(-.4, .6)
    for y in range(17):
        for x in range(15):
            u, v = x - c, y - c; d = np.hypot(u, v); 角 = np.degrees(np.arctan2(v, u * 边)) % 360                    # 0 朝桥，90 朝下，180 朝外，270 朝上
            绕 = {0: True, 1: not 200 < 角 < 330, 2: True}[式]; 外 = {0: 20 < 角 < 190, 1: 40 < 角 < 120, 2: False}[式]
            if d < 3.6: e = np.hypot(u - 心x, v - 心y); p.点(x, y, W[2 if e < .8 else 3 if 1.7 <= e < 2.5 else 5 if v < -2 else 4])
            elif d < 4.4: p.点(x, y, W[1] if 绕 else W[4 if v < 0 else 2])
            elif d < 6.0 and 绕: 纹 = int(角 + d * 14) % 60 < 14; p.点(x, y, R[0] if 纹 else R[3] if v < -3 else R[2] if v < 3 else R[1])
            elif d < 5.3: p.点(x, y, W[5 if v < 0 else 2])
            elif 6.0 <= d < 7.3 and 外: 纹 = int(角 + d * 14 + 30) % 60 < 14; p.点(x, y, R[0] if 纹 else R[2] if v < 2 else R[1])
    if 式 == 1:
        x = c - 边 * 3
        for t in range(7): q = x - 边 * (t > 3); p.点(q, c + 5 + t - 2 * (t > 8), R[1 if t % 3 == 2 else 2]); p.点(q + 1, c + 5 + t, R[1])
    if 式 == 2:
        x, y = c - 边 * 5, c + 1
        for i in range(-2, 3):
            for j in range(-2, 3):
                if abs(i) + abs(j) < 4: p.点(x + i, y + j, R[3 if j == -2 or (i, j) == (-边, -1) else 0 if i == j * 边 and j else 1 if j == 2 else 2])
        [p.点(x - 边, y + 3 + t, R[2 if t < 2 else 1]) for t in range(3)]
    return p.a
def 拴桩(W, R, 朝, r, h=15):
    """绳梯顶上的一根短桩，钉在地里，梯绳在上头绕三圈打个结。返回 (图, 桩脚在图里的位置)。"""
    p = 小图(7, h + 2)
    for y in range(h + 2):
        for x in range(2, 5): p.点(x, y, W[5 if x == (2 if 朝 < 0 else 4) and y < h - 3 else 2 if x == (4 if 朝 < 0 else 2) else 3])
    [p.点(x, 0, W[5]) for x in range(2, 5)]; p.a[0, 2 if r.rand() < .5 else 4] = 0
    for k, y in enumerate((3, 4, 5, 6, 7)): [p.点(x, y, R[1] if k in (1, 3) else R[3] if x == 3 else R[2]) for x in range(1, 6)]
    p.点(5 if 朝 < 0 else 1, 8, R[2]); p.点(5 if 朝 < 0 else 1, 9, R[1])                                 # 结子底下露的绳头
    return p.a, (3, h)
def 做梯(名, x, y0, y1, k, sd, W, R, T, 朝=1, 高=11, 宽=6, 样=''):
    """一架梯子，每架都不一样：两根杆子粗细弯直不同，横档长短、斜度、新旧不同，绑绳的、接过的各有几处。
    k='木' 靠着的，k='绳' 吊着的。样：'' 横档出头、绑绳的；'齐' 木方梯，横档卯在两根杆子里头，不出头；'竹' 竹子的，杆上有节，横档短。返回 件.json 里的那一项。"""
    r = np.random.RandomState(sd * 131 + abs(int(x))); 顶 = y0 - 高 - 3; n = int(y1 - 顶); g = 小图(宽 * 2 + 13, n); mx = 宽 + 6; 绳 = k == '绳'; ph = r.uniform(0, 6, 4); 档 = []; 杆 = []
    for j, s in enumerate((-1, 1)):
        头 = int(r.uniform(0, 3.4)) if not 绳 else 3; 弯 = (lambda t, j=j: .7 * np.sin((t + ph[j] * 40) / 31) + .35 * np.sin(t / 13 + ph[j + 2])) if not 绳 else (lambda t: 0.)
        cs = [mx + s * 宽 + int(round(弯(t))) for t in range(n)]; 杆.append(cs)
        for t in range(头, n):
            c = cs[t]; 粗细 = 3 if not 绳 else 2
            if 绳: g.点(c, t, R[3 if t % 5 == 0 else 2 if t % 5 < 3 else 1]); g.点(c + 1, t, R[2 if t % 5 in (3, 4) else 1])
            else:
                L_ = 5 if t == 头 else 4 if r.rand() < .82 else 3; 里 = [L_, 3, 1]; 里 = 里 if 朝 < 0 else 里[::-1]
                for i in range(粗细): g.点(c - 1 + i, t, W[5] if t == 头 else W[里[i]])
                if t in (头 + 1,) and r.rand() < .5: g.a[头, c - 1 if s < 0 else c + 1] = 0
        if not 绳 and y1 - y0 > 90 and r.rand() < .55:                                              # 杆子断过，绑了一截新木头接上
            t0 = int(r.uniform(.3, .7) * n); [[g.点(cs[t] - 1 + i, t, W[5 if i == (0 if 朝 < 0 else 2) else 4]) for i in range(3)] for t in range(t0, t0 + 13)]
            for q in (t0 + 1, t0 + 3, t0 + 9, t0 + 11): [g.点(cs[q] - 2 + i, q + d, R[3 if d == 0 and i in (2, 3) else 2 - d]) for i in range(5) for d in range(2)]
    if 样 == '竹':                                                                              # 竹节：一道暗、上头一道亮，两根杆错开
        for j, cs in enumerate(杆):
            t = int(r.uniform(9, 16))
            while t < n - 3: [g.点(cs[t] - 1 + i, t, W[1]) for i in range(3)]; [g.点(cs[t] - 1 + i, t - 1, W[5 if i < 2 else 4]) for i in range(3)]; t += int(r.uniform(13, 18))
    y = y0 + 3.; 步 = []
    while y < y1 - 4: 步.append(y); y += r.uniform(8.7, 9.3) if 样 == '齐' else r.uniform(8.4, 9.8) if 样 else r.uniform(7.4, 9.4) if not 绳 else r.uniform(8.6, 10.2)
    新 = set(r.choice(len(步), max(1, len(步) // 8), replace=False).tolist()) if len(步) > 3 else set()
    for i, y in enumerate(步):
        t = int(round(y)) - 顶; a, b = 杆[0][min(t, n - 1)], 杆[1][min(t, n - 1)]; l, h = int(r.choice([2, 2, 3, 4])), int(r.choice([2, 2, 3, 4])); 斜 = int(r.choice([0, 0, 0, 1, -1])) if i else 0; th = int(r.choice([2, 3, 3])) if i else 3
        if 样: l = h = -2 if 样 == '齐' else 1; th = 2 if i else 3; 斜 = 0 if r.rand() < .85 else 斜
        w = b - a + l + h + 1; q = 小图(w, th + 5); c = 5 if i in 新 else int(r.choice([3, 3, 4, 2])); 磨 = r.uniform(.3, .7)
        for u in range(w):
            d = 2 + (int(round(斜 * (u / w - .5) * 2)) if 斜 else 0); 亮 = abs(u / w - 磨) < .20                             # 中间踩亮了
            for v in range(th): q.点(u, d + v, W[int(np.clip((c + 1 + 亮 if v == 0 else c - 1 if v < th - 1 or th == 2 else c - 2), 1, 5))])
        for e in ((0, 0), (0, 1)) if r.rand() < .4 else (): q.a[2 + e[0], e[1] - 1 if e[1] else 0] = 0
        绑 = r.rand() < (.95 if 绳 else .5 if not 样 else .3 if 样 == '竹' else 0)
        for p, 有 in ((l, 绑), (l + b - a, 绑 if 绳 or 样 else r.rand() < .45)):                                        # 绑在杆子上的绳；没绑的露一个木钉
            if 绳: [q.点(p - 1 + i_, v, R[3 if v == 1 and i_ == 1 else 2 if v < 3 else 1]) for v in range(1, th + 4) for i_ in range(4) if not (v in (1, th + 3) and i_ in (0, 3))]
            elif 有: [q.点(p - 2 + i_, v, R[2 if (i_ + v) % 3 else 3] if v < th + 1 else R[1]) for v in range(1, th + 2) for i_ in range(5) if abs(i_ - 2) < 2 or v in (2, 3)]
            elif 样 != '齐': q.点(p, 2 + th // 2, W[1]); q.点(p, 2 + th // 2 - 1, W[4])
        档.append(dict(y=round(float(y), 2), at=[int(x - mx + a - l), int(顶 + t - 2)], cell=T.放(q.a)))
    return dict(type='ropeladder' if 绳 else 'lean', name=名, x=x, y0=y0, y1=y1, side=T.放(g.a), side_at=[int(x - mx), int(顶)], rungs=档)
def 做桥(名, pts, sd, W, R, T, 朝=1, 扶=24, 桩=True, 弯=9, 新=None, 口子=None, 竖距=(15, 25), 桩高=5):
    """返回 (件.json 里的那一项, 不会动的桩子 [(图, 左上角)…])。口子：(x0, x1) 那儿本来就断了一截，不再另外挑一块掉的。
    长桥给一点 hold（底下好像有东西托着）：不然一千多像素的绳子踩上去要沉五十像素；这样坑只有前后一百来像素。"""
    r = np.random.RandomState(sd); x0, x1 = int(pts[0][0]), int(pts[-1][0]); n = x1 - x0; f = lambda x: float(np.interp(x, *zip(*pts))); S = lambda x: float(np.sin(np.pi * (x - x0) / n)); 板 = []; x = x0
    while x < x1: w = int(r.choice([9, 10, 11], p=[.3, .45, .25])); w = x1 - x if x1 - x < w + 7 else w; 板.append([x, x + w]); x += w
    if 口子: 板 = [[a, min(b, 口子[0])] if a < 口子[0] else [max(a, 口子[1]), b] for a, b in 板 if a < 口子[0] - 3 or b > 口子[1] + 3]
    m = len(板); 挑 = [int(m * u) for u in (r.uniform(.12, .3), r.uniform(.40, .52), r.uniform(.62, .72), r.uniform(.78, .9))]; r.shuffle(挑); 新, 裂, 缺 = 新 or 挑[:1 + (m > 24)], 挑[2:3], 挑[3:4] if m > 12 and not 口子 else []
    for j in 缺: 板[j - 1][1] += 2; 板[j + 1][0] -= 2                                              # 掉了一块的那个口子：两边的板各宽一点，口子剩六像素，脚跨得住
    H, 上, th = 20, 1, 7; g = 小图(n, H); dc = [0.] * (n + 1); 挂 = []; c = 3
    for x in range(x0, x1 + 1): dc[x - x0] = round(f(x), 2)
    for j, (a, b) in enumerate(板):
        w = b - a; c = 4 if j in 新 else 3 if c != 3 or r.rand() < .55 else 2
        if j in 缺: continue                                                                      # 掉了一块，只剩绳子
        一块(g, a - x0, w, th, c, W, r, 朝, j in 新, j in 裂, 上); 缠(g, a - x0 + w // 2 - 1, 4, R, r, 2, r.rand() < .2, 上 + th - 2); 挂.append(a + w // 2 - 1)
    板 = [q for j, q in enumerate(板) if j not in 缺]
    # 两根承重绳：近的一根两像素粗、有扭纹，远的一根细、暗、多垂一点
    绳 = 小图(n + 1, 8); oc = [round(f(x) + 8 + 1.2 * S(x), 2) for x in range(x0, x1 + 1)]
    for i in range(n + 1):
        绳.点(i, 0, R[2] if i % 4 < 2 else R[1]); 绳.点(i, 1, R[1] if i % 4 in (1, 2) else R[0]); 绳.点(i, 4 + int(round(1.4 * S(x0 + i))), R[1] if i % 5 else R[0])
    扶手 = 小图(n + 1, 3); rc = [round(f(x) - 扶 + 弯 * S(x), 2) for x in range(x0, x1 + 1)]
    for i in range(n + 1): 扶手.点(i, 0, R[3] if (i // 2) % 3 else R[2]); 扶手.点(i, 1, R[1] if (i // 2) % 3 else R[2])
    H_ = []; x = x0 + 9
    while x < x1 - 7:                                                                         # 竖绳：从扶手拴到最近那块板的缠绳上
        bx = min(挂, key=lambda q: abs(q - x)); gx = bx + int(r.choice([-1, 0, 0, 1])); y0_, y1_ = int(round(rc[gx - x0])) + 1, int(round(f(bx))) + 1; m = max(y1_ - y0_, 3)
        if not H_ or gx - H_[-1]['x'] > 9: H_.append(dict(x=gx, bx=bx, top=y0_, xs=[int(round(gx + (bx - gx) * k / (m - 1))) for k in range(m)], knot=[gx - 1, y0_ - 2, 3, 3]))
        x += r.uniform(*竖距)
    G = [dict(x=int(q), w=1, tops=[int(round(f(q))) + 10], ns=[int(r.uniform(4, 10))]) for q in r.choice(挂[2:-2], max(len(挂) // 9, 1), replace=False)]; hx = lambda c: '#%02x%02x%02x' % A(c)[:3]
    柱 = []
    for e, s in ((x0, -1), (x1, 1)):                                                          # 桥头的桩子，扶手绳绕在上头
        if not 桩: break
        h = 扶 + 桩高; p = 小图(9, h + 2)
        for k in range(h + 2):
            for i in range(2, 7): p.点(i, k, W[1 if i == (6 if 朝 < 0 else 2) else 5 if i == (2 if 朝 < 0 else 6) else 2 if i == 4 and k % 13 < 8 else 3])
        [p.点(i, 0, W[5]) for i in range(2, 7)]; p.a[0, 2 if r.rand() < .5 else 6] = 0
        for k, y in enumerate([桩高 - 1 + v for v in (0, 1, 2, 3, 5, 6)]): [p.点(i, y, R[1] if k in (1, 3, 5) else R[3] if i in (3, 4) else R[2]) for i in range(1, 8)]
        柱.append((p.a, [e - 4 + s * 2, int(round(f(e))) - h]))
    式 = sd % 3
    for k, (e, s) in enumerate(((x0, -1), (x1, 1))): 柱.append((横木头(W, R, 朝, r, (式 + k) % 3, -s), [e - 7 + (6 if s > 0 else -4), int(round(f(e))) + 2]))
    return dict(type='bridge', name=名, hold=round(max(0., 7.6 * (1 - 230 / n)), 2) if n > 230 else 0., x0=x0, x1=x1, line=[[float(a), float(b)] for a, b in pts], planks=板, deck=T.放(g.a), deck_top=-上, deck_c=dc, rope=T.放(绳.a), rope_top=0, rope_c=oc, rail=T.放(扶手.a), rail_top=0, rail_c=rc, hangers=H_, dangle=sorted(G, key=lambda q: q['x']), ink=[hx(R[1]), hx(R[2])]), 柱
def 做板面(w, sd, W, 亮, 面=8, 沿=5, 斜=5):
    """码头、木台的板面：上头是走的面，木纹顺着板往里走，中间一条被脚磨亮的路横着穿过每一块；下头是一排板头，看得见年轮和裂口。
    亮(u)：0～1 从左到右有多亮。返回 (图, 每块 [x0,x1])。"""
    r = np.random.RandomState(sd); h = 面 + 沿; g = 小图(w, h); x = 0; 板 = []; 补 = {int(w / 11 * .38)}
    宽窄 = np.convolve(r.uniform(-1, 1, w + 16), np.ones(9) / 9, 'same') * 2.2; 上沿, 下沿 = 2.1 + 宽窄, 5.6 + np.roll(宽窄, 31)                        # 磨亮的那条，边上不齐
    while x < w:
        n = int(r.choice([10, 11, 12, 13])); n = w - x if w - x < n + 7 else n; j = len(板); u = 亮(x / w); c = 3 + int(u > .35); 深 = r.rand() < .3; 新 = j in 补
        纹 = {int(i): (int(r.uniform(1, 4)), int(r.uniform(6, 面 + 1)), -1) for i in r.choice(range(1, n - 2), int(r.choice([1, 2, 2])), replace=False)}; e = r.uniform(.3, .7) * n; 圈 = r.uniform(1.6, 2.6) if r.rand() < .5 else 99
        for k in range(h):
            for i in range(n):
                if k < 面:
                    走 = 上沿[x + i] <= k <= 下沿[x + i]; q = c + (1 if 走 else 0) - (1 if 深 and not 走 else 0)
                    if i in 纹 and 纹[i][0] <= k < 纹[i][1] and (not 走 or 纹[i][2] < 0): q += 纹[i][2]                                        # 木纹
                    if 新: q = min(q + 1, 5)
                    if k == 0: q = 6 if u > .5 else 5
                    if i == n - 1 and k: q = 2 if k < 面 - 1 else 1                                                                    # 板缝
                else:
                    m = k - 面; d = np.hypot((i - e) / 1.7, m - 沿 + 1); q = 3 if u > .35 or 新 else 2
                    if 圈 <= d < 圈 + .9: q -= 1                                                                              # 年轮
                    if m == 0: q = min(q + 1, 4)
                    if m == 沿 - 1: q = 1
                    if i == n - 1: q = 1
                g.点(x + i, k, W[int(np.clip(q, 1, 6))])
        for i in (2, n - 4): r.rand() < .6 and g.点(x + i, 1, W[2])                                                                                  # 一头两个钉子
        if r.rand() < .3: i = int(r.uniform(3, n - 3)); [g.点(x + i + (k > 面 + 1), k, W[1]) for k in range(面 - 1, h - 1)]              # 板头裂了
        if r.rand() < .3: g.a[h - 1, x:x + 2] = 0
        板.append([x, x + n]); x += n
    return g.a, 板
if __name__ == '__main__':
    from PIL import Image
    import 件 as J, 丁九 as D, 拆桥 as C
    S = '/private/tmp/claude-501/s/683269867883/scratchpad/hang/'; T = C.图集(); d, 柱 = 做桥('试', [(1950, 1250), (2060, 1226), (2160, 1180)], 83, J.W, J.绳, T); 图 = T.图(); im = Image.new('RGBA', (260, 124), (244, 234, 200, 255)); ox, oy = 1925, 1150
    def 放(c, top, ys):
        for i in range(min(c[2], len(ys))):
            if ys[i] is not None: q = Image.fromarray(图[c[1]:c[1] + c[3], c[0] + i:c[0] + i + 1]); im.alpha_composite(q, (d['x0'] + i - ox, ys[i] + top - oy))
    rd = lambda v: int(np.floor(v + .5)); [im.alpha_composite(Image.fromarray(a), (p[0] - ox, p[1] - oy)) for a, p in 柱]; 放(d['rail'], 0, [rd(v) for v in d['rail_c']])
    for h in d['hangers']: [im.putpixel((x - ox, h['top'] + k - oy), A(J.绳[1])) for k, x in enumerate(h['xs'])]; [im.putpixel((h['knot'][0] + i - ox, h['knot'][1] + k - oy), A(J.绳[2])) for i in range(3) for k in range(3)]
    放(d['rope'], 0, [rd(v) for v in d['rope_c']]); 放(d['deck'], d['deck_top'], [rd(v) for v in d['deck_c']]); a, _ = 做板面(218, 5, D.WD, lambda u: u); im.alpha_composite(Image.fromarray(a), (30, 104)); im.resize((1820, 868), 0).save(S + 'b1.png')
