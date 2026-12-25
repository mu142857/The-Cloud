"""走着、跳着、端着碗被飞碟照到：脖子缩进领子、帽檐压低、眼睛一睁；跑出灯光：头转正、往背后看一眼、再转回来。
身子照原来那一格不动，只换头，所以步子不断。还有三样转身的正脸：贴地爬、弯腰两只手扶帽檐、矮门里端碗。
rows(cell) 返回 4 行 × 15 格 = hero.png 第 18～21 行；turns(cell) 返回 {(行, 列): 格}"""
import numpy as np
import turn_sim as TU
from turn_sim import C, over, whole, half, strip_head, head, tag, COAT, BARE, BOWL_ARM
GOLD, AMBER, PUPIL, LID = C['R'], C['S'], C['Q'], C['K']
def down(a, d): return np.roll(a, d, 0)
def parts(c):
    """脸、帽子加牌子、身子（领口里的脖子算身子）"""
    b, _ = strip_head(c); r = c.copy(); r[b[..., 3] > 0] = 0; hat = r.copy(); hat[(r[..., 3] == 255)] = 0; face = r.copy(); face[r[..., 3] < 255] = 0; return face, hat, b
def wide(f, d):
    """眼睛睁圆，瞳仁顶着上眼皮往上看。d = 头比站着低几格"""
    f = f.copy()
    for x in (35, 44):
        f[23 + d, x:x + 4, :3] = LID; f[24 + d:26 + d, x:x + 4, :3] = GOLD; f[24 + d:26 + d, x + 1:x + 3, :3] = PUPIL; f[26 + d, x:x + 4, :3] = AMBER
        f[23 + d:27 + d, x:x + 4, 3] = 255
    return f
def top_of(c): return int(np.nonzero((c[..., 3] == 254).any(1))[0][0]) - 4
def plug(o):
    """头换了以后下巴和领子中间漏的洞，用左边的皮肤补"""
    a = o[..., 3] > 0
    for y in range(20, 40):
        for x in range(27, 50):
            if not a[y, x] and a[y, max(x - 5, 0):x].any() and a[y, x + 1:x + 6].any() and a[y - 6:y, x].any() and a[y + 1:y + 7, x].any(): o[y, x] = (*C['K'], 255)
    return o
def mirror(a):
    """近处那条胳膊翻到远处，暗一档"""
    m = flip(a); T = {(0x46, 0x68, 0x56): (0x24, 0x3a, 0x3e), (0x30, 0x50, 0x4a): (0x1c, 0x2c, 0x36), (0x5e, 0x84, 0x68): (0x30, 0x50, 0x4a), (0xf0, 0xe7, 0xd7): (0xdd, 0xd3, 0xbf), (0xdd, 0xd3, 0xbf): (0xb0, 0xa4, 0x98), (0xef, 0xe7, 0xd3): (0xdd, 0xd3, 0xbf)}
    for y, x in zip(*np.nonzero(m[..., 3])): p = tuple(int(v) for v in m[y, x, :3]); m[y, x, :3] = T.get(p, p)
    return m
def flip(a): return np.stack([a[:, 76 - x] if 0 <= 76 - x < 80 else np.zeros_like(a[:, 0]) for x in range(80)], 1)
def shy(c, stand):
    d = top_of(c); f, _, _ = parts(stand); _, h, b = parts(c); return plug(over(down(wide(f, 0), d + 3), b, down(h, 4)))
def front(c):
    d = top_of(c); _, _, b = parts(c); f, h = head(); o = over(down(f, d), b, down(h, d)); tag(o, 51, 19 + d); return plug(o)
def back(c, stand):
    d = top_of(c); f, h, _ = parts(stand); _, _, b = parts(c); return plug(over(down(flip(f), d), b, down(flip(h), d)))
def rows(cell):
    stand = cell(0, 7); o = np.zeros((4, 15, 76, 80, 4), np.uint8)
    for i in range(15): c = cell(0, i); o[0, i], o[1, i], o[2, i] = shy(c, stand), front(c), back(c, stand)
    for i in range(3): o[3, i] = shy(cell(10, i), stand)
    for i in range(3): c = cell(10, i); o[3, 6 + i], o[3, 12 + i] = back(c, stand), front(c)
    for i, k in enumerate((3, 4, 5, 9, 10)): o[3, k] = wide(cell(5, i), 0)                             # 刚被吸住的头半秒：眼睛睁圆
    return o
def bare():
    s = COAT[1].strip("\n").split("\n"); return half((30, "\n".join([r if j < 9 else '.' * 7 + r[7:] for j, r in enumerate(s[:16])] + BARE.strip("\n").split("\n"))), lambda k, i: True)
def sleeves(cell):
    """两只扶着帽檐的胳膊，从被照着那格（第 15 行第 1 格）拿"""
    q = cell(15, 1).copy(); rgb = q[..., :3].astype(int); skin = (rgb[..., 0] > rgb[..., 1] * 1.5) & (rgb[..., 0] > 100); y, x = np.mgrid[:76, :80]
    keep = (q[..., 3] == 255) & ~skin & (y > 20) & (y < 51) & ((x < 27) | (y > 44) & (x < 33)); q[~keep] = 0; return over(mirror(q), q)
def cape(c, foot):
    """蹲低了，大衣往两边摊在地上：照侧面那一格背后的轮廓，两边一样，竖着几道褶"""
    o = np.zeros_like(c); rgb = c[..., :3].astype(int); g = (c[..., 3] == 255) & (rgb[..., 1] > rgb[..., 0] * 1.1)
    for y in range(foot + 1):
        x = np.nonzero(g[y, :34])[0]
        if not len(x): continue
        a = int(x[0]) + 2
        for q in range(a, 38):
            fold = (q + (foot - y) // 5) % 6
            for z, k in ((q, 'T' if q == a else 'U' if fold == 0 else 'W' if fold == 1 and y % 9 > 3 else 'V'), (76 - q, 'U' if q == a or fold == 1 else 'Y' if fold == 0 else 'c')): o[y, z] = (*C[k], 255)
    return o
def stoop(c, arm):
    f, h = head(); coat = bare(); d = top_of(c); foot = int(np.nonzero((c[..., 3] > 0).any(1))[0][-1]); keep = foot - 30 - d + 1; r = list(range(30, 58)); mid = max(min(11, keep - 5), 3); r = r[:mid] + r[len(r) - (keep - mid):] if keep < 28 else r
    q = np.zeros_like(c)
    for j, k in enumerate(r): q[30 + d + j] = coat[k]
    f = down(f, d); f[foot - 1:] = 0; o = over(f, q, down(h, d)); o = arm(o, d, foot); tag(o, 51 if d < 32 else 50, 19 + d); return o
def turns(cell):
    out = {}; s = sleeves(cell)
    def hands(o, d, foot):
        a = s.copy(); cut = max(0, 50 + d - 7 - (foot - 2))                                            # 蹲得低，胳膊短几格
        if cut: a = np.concatenate([np.zeros_like(a[:cut]), a[:34], a[34 + cut:]])
        o = over(o, down(a, d - 7)); o[foot + 1:] = 0; return o
    for i in range(4): out[(7, 10 + i)] = stoop(cell(7, i), hands)
    for i, cut in ((6, 0), (7, 0), (8, 6)):
        def bowl(o, d, foot):
            rows_ = BOWL_ARM[1].strip("\n").split("\n")[cut:]; at = min(39 + d, foot - 12) if not cut else foot - 7
            if i > 6: o = over(cape(cell(10, i), foot), o)
            return over(o, whole((at, "\n".join(rows_))))
        out[(15, 1 + i)] = stoop(cell(10, i), bowl)
    f, h = head(); h[..., 3][h[..., 3] > 0] = 255
    for i in range(3):                                                                                 # 贴地爬：手和袖子留着，头换成正脸
        c = cell(3, 7 + i); y = np.nonzero((c[..., 3] > 0).any(1))[0]; rgb = c[..., :3].astype(int); y2, x2 = np.mgrid[:76, :80]; green = (rgb[..., 1] > rgb[..., 0] * 1.1); white = (rgb.min(-1) > 110)
        arm = c.copy(); arm[~((c[..., 3] > 0) & (green | white) & (x2 < 32))] = 0; d = int(y[0]) - 4; face = np.nonzero(((rgb[..., 0] > rgb[..., 1] * 1.5) & (rgb[..., 0] > 100) & (c[..., 3] > 0)).any(1))[0][-1]; g = down(f, d); g[face + 1:] = 0
        out[(15, 4 + i)] = over(g, down(h, d), mirror(arm), arm)
    return out
