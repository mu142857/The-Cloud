"""转身的中间格：头先转正、大衣还朝旧的那边；大衣转正、头已经朝新的那边。一笔一笔画的，不是把图压窄。
make(cell) 吃一个取格子的函数（80×76，脚底在 (38, 70)），返回 6 格：站 0、1，端碗 2、3，走绳子 4、5。双数朝旧的那边画，单数朝新的那边画"""
import numpy as np
C = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in dict(A='64606f', B='4a475c', C='353349', D='262437', E='86383e', F='3a1828', G='958a90', H='5e2434', I='8c4040', J='c26d4b', K='803a3e', L='ddd3bf',
    M='a9553f', N='4a2234', O='8a2c40', Q='1e1424', R='f5c95c', S='dc9632', T='446758', U='253b40', V='32504c', W='5e8168', Y='141c2a', Z='6b2f3c', a='f4efe4', b='c8bea9', c='1b2a35', d='dcb35c', e='bdb2a8', f='efe7d3', P='ecd9b2').items()}
# 都是左半边，从第 23 列到正中的第 38 列；右半边翻过去，暗一档
HAT = (4, """
.........AAAAB..
.......BAAAAAAB.
......BAAAAAAABC
......BAAAAAAABC
.....CBAAAAAAAAC
.....CBAAAAAAAAB
.....CBAAAAAAAAB
.....CBBAAAAAAAA
...BBCBBAAAAAAAA
.BBBBCCBBBAAAAAA
BBBBBCEEBBBBBBBB
BBBBBBBEEEEEEBBB
CBBBBBBBEEEEHHHH
DCBBBBBBBBEHHHHH
.DCCBBBBBBBBHHHH
..DDCCBBBBBBBBBB
....DDCCCBBBBBBB
......DDDCCCCCCC
.........DDDDDDD""")
FACE = (19, """
.....I..........
....JII.........
....JJKIII......
....JMMKKIIIIIII
....JMMMINNNNNIK
....JMMMISQQRNIK
....JJMMISQQSIIK
.....MMMMMIIIIIK
.....MMMMMMMIIKK
......MMIMMMMIII
.......MMMMMMIII
........MMMMMNNN
.........MMMMMII
..........MMMIII
...........MMIII
............MMII
.............IIK
..............KK""")
COAT = (30, """
......TTU.......
......TTTU......
......TTTTW.....
......TTTTTW....
......TTTTTTW...
.......TTTTTTW..
.......WTTTTUUW.
......WWUUTTTTWZ
.....WWUTTTTTTTW
.....WWTTTTTTTTU
.....WTTVTTTTTTU
.....WTTVUVTTTTU
.....WTTVUVVTTTc
.....WTTVUVVTTdd
.....WTTVYccccdc
.....WTTVYccccdd
.....TTTVUVVTVVU
.....TTTVUVVTVVU
.....IIIVUVTTVVU
.....JJJUUVTTVVU
....fffLUUVTTVVU
....ffLLUVVTTVVY
....ffLLUVVTTVVY
.....LLbUVVTTVVY
....TUUUUVTTVVVY
....TTVUUVTTVVVY
...TTTVUUVTTVVVY
.............VVY""")
# 袖子不垂着的：端碗、张着胳膊
BARE = """
.........VUVVTVV
........TVUVVTVV
........TVUVTTVV
........TVUVTTVV
.......TTVUVTTVV
.......TTVUVTTVV
.......TTUUVTTVV
......TTVUUVTTVV
......TTVUUVTTVV
......TTVUUVTTVV
.....TTVUUVTTVVV
.............VVY"""
# 端着碗转：两只手把碗收到身前七格的地方，头转过去的同时碗也换到那一边，一次只挪十来格。整行都写，从第 23 列起
BOWL_ARM = (39, """
....WWTT...............VVUU...
...WWTTT..............cVVVUU..
...WTTTV..............cUVVVU..
..WWTTVUU............UcUUVVUc.
..WTTVUUU............UUcUVVUc.
..WTTVUU..............UccUVVUc
..WTTVUU..............UccUVVUc
..WTTTVUU............UUccUVVUc
...WTTTVVVUUUUU.....UUUcUUVVUc
...VWTTTTTTTTTTTVI.UUIIUUVVUc.
....VVTTTTTTTTTTVIfffLLLIVVUc.
.....VVVTTTTTVVVUHfLfLLLHUUc..
......UUUVVVVVUUUHLbLbbbHcc...""")
DARK = dict(T='V', V='U', U='c', W='T', c='Y', f='L', L='b', b='e', J='M', M='I', I='K', A='B', B='C', C='D')
def half(at, dark):
    top, s = at; o = np.zeros((76, 80, 4), np.uint8)
    for j, r in enumerate(s.strip("\n").split("\n")):
        for i, k in enumerate(r):
            if k == '.': continue
            o[top + j, 23 + i] = (*C[k], 255)
            if i < 15: o[top + j, 53 - i] = (*C[DARK.get(k, k) if dark(k, i) else k], 255)
    return o
def whole(at):
    top, s = at; o = np.zeros((76, 80, 4), np.uint8)
    for j, r in enumerate(s.strip("\n").split("\n")):
        for i, k in enumerate(r):
            if k != '.': o[top + j, 23 + i] = (*C[k], 255)
    return o
def over(*a):
    o = a[0].copy()
    for q in a[1:]: m = q[..., 3] > 0; o[m] = q[m]
    return o
def bright(k, i): return k not in 'AB' or i < 9                    # 帽子只有外圈暗下去
def head():
    """正脸：帽檐放平，两只眼睛一样大"""
    f = half(FACE, lambda k, i: True); h = half(HAT, bright); h[..., 3][h[..., 3] > 0] = 254; return f, h
def tag(o, x, y):
    """牌子：绳头两格，牌子三格宽"""
    for j, r in enumerate(["G", "G", "G", ".LLL", ".LLL", ".LOL", ".LLL"]):
        for i, k in enumerate(r):
            if k != '.': o[y + j, x + i] = (*C[k], 254 if k == 'G' else 253)
def strip_head(a):
    """去掉头和帽子，留着大衣、领子和领口里的脖子"""
    a = a.copy(); rgb = a[..., :3].astype(int); skin = (rgb[..., 0] > rgb[..., 1] * 1.3) & (rgb[..., 0] > 60); hat = a[..., 3] < 255; row = np.arange(76)[:, None]
    top = np.nonzero(((rgb[..., 1] > rgb[..., 0] * 1.2) & (a[..., 3] == 255)).any(1))[0][0]                    # 领子尖在第几行
    a[hat | (row < top)] = 0; a[(row < top + 2) & (skin | (rgb.min(-1) > 200) & (np.arange(80) < 47))] = 0; return a, int(top)
def make(cell):
    f, h = head(); out = []
    def old(c):
        """朝旧的那边的身子，正脸"""
        b, top = strip_head(c); d = top - 30; q = over(np.roll(f, d, 0), b, np.roll(h, d, 0)); tag(q, 51, 19 + d); return q
    def new(coat, c):
        """正面的大衣，头已经转过去"""
        rgb = c[..., :3].astype(int); green = (rgb[..., 1] > rgb[..., 0] * 1.1) & (c[..., 3] == 255); k = c.copy(); k[green] = 0; k[37:] = 0; k[:, 56:] = 0; return over(np.where((k[..., 3:] == 254), 0, k), coat, np.where(k[..., 3:] < 254, 0, np.where(k[..., 3:] == 255, 0, k)), np.where(k[..., 3:] == 253, k, 0))
    coat = half(COAT, lambda k, i: True); s = COAT[1].strip("\n").split("\n")
    bare = half((30, "\n".join([r if j < 9 else '.' * 7 + r[7:] for j, r in enumerate(s[:16])] + BARE.strip("\n").split("\n"))), lambda k, i: True)
    stand, rope = cell(0, 0), cell(6, 5); carry = cell(10, 0)
    out += [old(stand), new(coat, stand)]
    hold = over(bare, whole(BOWL_ARM)); d = int(np.nonzero((carry[..., 3] == 254).any(1))[0][0]) - 4; front = over(np.roll(f, d, 0), hold, np.roll(h, d, 0)); tag(front, 51, 19 + d)      # 端着碗的头低两格
    out += [front, new(hold, carry)]
    arm = rope.copy(); arm[:, 33:] = 0; arm[:36] = 0; arm[53:] = 0; far = np.zeros_like(arm); far[:, 1:77] = arm[:, 76:0:-1]
    back = {C[k]: C[v] for k, v in DARK.items()}; ys, xs = np.nonzero(far[..., 3])
    for y, x in zip(ys, xs): p = tuple(int(v) for v in far[y, x, :3]); far[y, x, :3] = back.get(p, p)
    out += [old(rope), new(over(bare, arm, far), stand)]
    return out
def low(cells):
    """弯着腰转身：正脸、正面的大衣，中间那几行收掉，和弯腰那几格一样高。cells = 第 7 行的头四格"""
    f, h = head(); coat = half(COAT, lambda k, i: True); out = []
    for c in cells:
        top = np.nonzero((c[..., 3] == 254).any(1))[0][0]; foot = np.nonzero((c[..., 3] > 0).any(1))[0][-1]; d = int(top) - 4; keep = foot - 30 - d + 1      # 大衣还剩几行
        o = np.zeros_like(c); rows = list(range(30, 58)); mid = max(min(11, keep - 5), 3); rows = rows[:mid] + rows[len(rows) - (keep - mid):] if keep < 28 else rows
        q = np.zeros_like(c)
        for j, r in enumerate(rows): q[30 + d + j] = coat[r]
        down = lambda a: np.concatenate([np.zeros_like(a[:d]), a[:76 - d]])
        face = down(f); face[foot - 3:] = 0; o = over(face, q, down(h)); tag(o, 51, 19 + d); o[foot + 1:] = 0; out.append(o)
    return out
