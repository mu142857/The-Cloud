"""主角说话用的分层立绘：头（真的在转）、口型、帽子、两只手、大衣、地上的腿、背后藏刀的触手，各是一层。

    python3 tools/hero_talk_art.py        → art/characters/hero/talk/*.png 和 talk.json
    python3 tools/hero_talk_art.py body   头不动，只重出脖子以下（大衣、手、腿、刀）

眼睛不在这里：眼珠、眼皮、瞳孔由 scripts/hero_eye.gdshader 现画，才能想看哪儿看哪儿。拼起来的是 scripts/hero_talk.gd。
形状全部来自 hero_art.py 和 hero_head.py，改立绘以后重跑一遍这个脚本就行。
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import hero_art as A
import hero_head as hh

OUT = Path(__file__).resolve().parent.parent / 'art/characters/hero/talk'
YAW, PITCH, ROLL, JAW = (-15, -10, -5, 0, 5, 10, 15), (-5, 0, 5), (-4, 0, 4), (0, 3, 7)       # 头的姿势
MOUTHS = ('smirk', 'sad', 'grin', 'small', 'mid', 'wide', 'round')
DX, DY = 9, -12                                       # 头那张画布放到身子上的位置，同 hero_art.head
CX, CW, CH = 36, 176, 162                             # 头的一格从画布哪一列截起，多大
MW, MH = 60, 44                                       # 嘴的一格


def im(r, l):
    c = A.Cv(r.shape[1], r.shape[0])
    c.r, c.l = r, l
    return c.im()


# ================================================================ 头
def rest():
    if not hasattr(rest, 'p'):
        mat, _, _, _, p, _ = hh.render(CW, 170, A.HX - CX, A.HY)
        m = mat == hh.SKIN
        # 帽子底下也要有点可取：不戴帽子再照一遍
        mat2, _, _, _, p2, _ = hh.render(CW, 170, A.HX - CX, A.HY, hat=False)
        near = ndi.distance_transform_edt(mat2 != hh.SKIN, return_distances=False, return_indices=True)
        rest.p = np.where(m, p, p2), near
    return rest.p


def follow(pose):
    """正面立绘上的一点 → 这个姿势下它转到了哪儿（贴着头的表面走；下巴张开时下半张脸往下掉）"""
    p, near = rest()

    def f(x, y):
        i, j = np.clip([round(y), round(x) - CX], 0, (169, CW - 1))
        i, j = near[:, i, j]
        q = p[:, i, j].copy()
        q[1] += pose[3] * np.clip((q[1] - 38) / 14, 0, 1)
        u = hh.project(q, pose=pose)
        return u[0] + A.HX + x - (j + CX), u[1] + A.HY + y - i
    return f


def head(k):
    yaw, pitch, roll, jaw = pose = k
    mat, lit, sh, q, p, nk = hh.render(CW, 170, A.HX - CX, A.HY, pose=pose)
    pad = lambda a, v=0: np.pad(a, [(0, 0)] * (a.ndim - 1) + [(CX, A.W - CX - CW)], constant_values=v)
    mat, lit, sh, q, p, nk = (pad(a) for a in (mat, lit, sh, q, p, nk))
    c = A.Cv(A.W, 170)
    m = mat == hh.SKIN
    A.skin(c, m, lit, p)
    c.warp = follow(pose)
    A.cheeks(c, m)
    eyes = []
    for x, y, a, b, s in A.EYES:
        ex, ey = c.warp(x, y)
        t = np.cos(np.radians(yaw + 24 * s + (6 if s < 0 else 0)))
        t0 = np.cos(np.radians(24 * s + (6 if s < 0 else 0)))
        eyes.append((ex, ey, a * (.45 + .55 * t / t0), b))
    fx, fy, fa, fb = eyes[1]
    w, c.warp = c.warp, None
    c.put(c.ell(fx, fy, fa + 2.4, fb + 2) & ~m & (mat == 0), 'skin', 1)
    for x, y, a, b in eyes:                                      # 眼窝和眼袋
        c.add(c.ell(x, y, a + 3.4, b + 3.6) & m, -1)
        c.add(c.ell(x, y + b + 3.6, a - 2, 3.2) & m, 1)
    c.warp = w
    A.scar(c, m)
    A.shadows(c, m, lit, sh, nk)
    # 嘴：同一个姿势、同一个下巴的几种口型
    mx, my = (int(round(v)) for v in c.warp(137, 112))
    mouths = {}
    for i, n in enumerate(MOUTHS):
        if (0, 0, 1, 1, 1, 2, 1)[i] != JAW.index(jaw):
            continue
        d = A.Cv(A.W, 170)
        d.warp = c.warp
        d.r[:], d.l[:] = c.r, c.l
        A.mouth(d, m, n)
        ch = (d.r != c.r) | (d.l != c.l)
        d.r = np.where(ch, d.r, -1)
        mouths[i] = im(d.r, d.l).crop((mx - 30, my - 14, mx - 30 + MW, my - 14 + MH))
    # 脖子从领口里长出来
    Y, X = np.mgrid[0:170, 0:A.W]
    hole = np.zeros((170, A.W), bool)
    b = A.Cv(top=A.TOP)
    h = A.collar_hole(b)
    hole[:, :A.W - DX] = h[A.TOP + DY:170 + A.TOP + DY, DX:]
    c.r[~((Y + DY < 108) | hole)] = -1
    skin = im(c.r, c.l).crop((CX, 0, CX + CW, CH))
    felt = tag = None
    if jaw == 0:
        d = A.Cv(A.W, 170)
        tag = A.hat(d, mat, lit, sh, q, pose, False)
        felt = im(d.r, d.l).crop((CX, 0, CX + CW, CH))
    r1 = lambda v: round(float(v), 1)
    info = {'eyes': [[r1(x + DX), r1(y + DY), r1(a), r1(b_)] for x, y, a, b_ in eyes], 'mouth': [mx - 30 + DX, my - 14 + DY]}
    if tag:
        info['tag'] = [int(round(tag[0])) + DX, int(round(tag[1])) + DY]
    return skin, felt, mouths, info


# ================================================================ 胳膊
R_REST, L_REST = (223, 162), (72, 203)                # 两只手腕
# 摆姿势时袖子中线上每一点跟着手腕走多少：肩不动，越往袖口跟得越紧，所以整条是弯过去的，不是从手肘折过去的
R_W = [(x, y, (i / (len(A.R_ARM) - 1)) ** 1.5) for i, (x, y, r) in enumerate(A.R_ARM)]
L_W = [(x, y, (i / (len(A.L_ARM) - 1)) ** 1.5) for i, (x, y, r) in enumerate(A.L_ARM)]
# 右手（拿花）：每格 = 手腕转几度、往右、往下。0 平时，1-3 递出去，4-6 收回来闻，7-8 举高，9-10 垂下去
RIGHT = [(0, 0, 0), (7, 3, 1), (14, 8, 3), (18, 12, 2), (-9, -8, -2), (-18, -17, -4), (-25, -25, -5), (-3, -1, -8), (3, -2, -15), (12, 3, 9), (24, 5, 18),
         (-5, -4, 0), (-2.5, -2, 0), (2.5, 2, 0), (5, 4, 1)]       # 11-14 待机时左右摆
# 左手：0 垂着，1 半路，2-4 摊开
LEFT = [('hang', 0, 0, 0), ('hang', 14, -6, -5), ('open', 16, 2, 11), ('open', 0, 0, 0), ('open', -13, -4, -5),
        ('hang', 7, -6, -1), ('hang', 3.5, -3, 0), ('hang', -3.5, 3, 0), ('hang', -7, 6, -1)]      # 5-8 待机时左右摆


def rigid(o, k):
    t = np.radians(k[0])
    c, s = np.cos(t), np.sin(t)
    return lambda x, y: (o[0] + (x - o[0]) * c - (y - o[1]) * s + k[1], o[1] + (x - o[0]) * s + (y - o[1]) * c + k[2])


def bend(T, wt):
    """袖子：靠肩的不动，靠手的跟着手腕走，中间按远近掺"""
    P = np.array(wt, float)

    def f(x, y):
        d = 1 / ((P[:, 0] - x) ** 2 + (P[:, 1] - y) ** 2 + .01) ** 1.5
        w = (d * P[:, 2]).sum() / d.sum()
        a, b = T(x, y)
        return x + (a - x) * w, y + (b - y) * w
    return f


def open_hand(c):
    """摊开的手：指头松松地往上张着，不并拢也不绷直"""
    A.glove(c, [(38, 126), (50, 124), (56, 132), (54, 142), (47, 147), (39, 144), (35, 135)],
            [[(40, 128, 4.4), (35, 118, 4.3), (30, 111, 4)], [(45, 126, 4.6), (43, 114, 4.5), (41, 105, 4.2)], [(50, 127, 4.4), (51, 116, 4.3), (53, 108, 4)],
             [(52, 137, 4.4), (61, 132, 4.2), (66, 125, 3.8)]],
            [[(41.6, 127), (39.6, 119)], [(47.4, 126), (47.6, 118)], [(54, 129), (57, 131)]], ([(46, 163), (47, 144)], [(40, 148), (47, 149.4), (54, 148)]))


def coat(arm=None):
    c = A.Cv(top=A.TOP)
    A.torso(c, None)
    flip = lambda f: (lambda x, y: (lambda q: (269 - q[0], q[1]))(f(x, y)))
    hand = None
    if arm and arm[0] == 'R':
        T = rigid(R_REST, arm[1])
        c.warp = bend(T, R_W)
        A.right_sleeve(c)
        hand = (lambda q: A.right_hand(q, False)), T
    elif arm and arm[1][0] == 'hang':
        T = rigid(L_REST, arm[1][1:])
        c.warp = bend(T, L_W)
        A.left_sleeve(c)
        hand = A.left_hand, T
    elif arm:                                                    # 摊手：右边袖子照镜子
        T = rigid(R_REST, arm[1][1:])
        c.warp = flip(bend(T, R_W))
        A.right_sleeve(c, 5)
        hand = open_hand, flip(lambda x, y: T(269 - x, y))
    c.warp = None
    A.collar_back(c)
    back = c.r.copy(), c.l.copy()
    A.collar_front(c)
    if hand:
        c.warp = hand[1]
        hand[0](c)
        c.warp = None
    return c, back


# ================================================================ 触手
def legs(i):
    """八格一圈：每条腿只有尖儿在动，压在地上的那段不动"""
    c = A.Cv(top=A.TOP)
    A.lining(c)
    for n, (P, floor, cups, hi) in enumerate(A.LEGS):
        t = i / 8 * 2 * np.pi + n * 2.1
        Q = []
        for k, (x, y, r) in enumerate(P):
            g = max(0, (k - 4) / (len(P) - 5)) ** 1.2
            Q.append((x + g * 4 * np.cos(t - k * .5) * -cups, y - g * 5 * (1 + np.sin(t - k * .5)) / 1.4, r))
        A.leg(c, Q, floor, cups, hi)
    s = np.roll(c.shadow, (3, 4), (0, 1)) & (c.Y >= 262)
    a = np.zeros((A.H, A.W, 4), np.uint8)
    a[s] = (122, 82, 84, 255)
    b = A.Cv(top=A.TOP)                                          # 大衣落在腿上的影子
    ins = A.lining(b)
    b.r[:], b.l[:] = c.r, c.l
    A.torso(b, ins)
    on = coat()[0].r >= 0
    lit = c.l.copy()
    c.l = np.where(on, c.l, b.l)
    # 说话时大衣会往上抬、左右挪，平时被它盖住的那截腿就露出来了：这截也在大衣的影子里，和下摆底下那一圈一样暗（作者 12-25）
    drop = (lit - b.l)[~on & (c.r >= 0)]
    n = int(drop.max()) if drop.size else 2
    c.l = np.where(on & (c.r >= 0), np.maximum(0, c.l - n), c.l)
    return c.im(), Image.fromarray(a)


def knife_arm(i):
    """前八格闲着晃，后八格亢奋：甩得开，刀也跟着转"""
    amp, t = (1, 2.4)[i // 8], i % 8 / 8 * 2 * np.pi
    c = A.Cv(top=A.TOP)
    P = [(172, 218), (214, 222), (243, 202), (252, 172), (247, 142), (250, 122)]
    off = [((k / 5) ** 1.6 * amp * 3.6 * np.sin(t - k * .55), (k / 5) ** 1.6 * amp * 1.6 * np.cos(t - k * .55)) for k in range(6)]
    tip = rigid((250, 122), (amp * 5 * np.sin(t - 3.4), *off[-1]))

    def f(x, y):
        k = int(np.argmin([(x - a) ** 2 + (y - b) ** 2 for a, b in P]))
        return tip(x, y) if (y < 131) else (x + off[k][0], y + off[k][1])
    c.warp = f
    A.knife_arm(c)
    return c.im()


def tag(i):
    c = A.Cv(48, 48)
    c.warp = rigid((24, 6), ((i - 3) * 9, 0, 0))
    c.line([(24, 6), (25, 13), (24, 20)], 'glove', 1)
    t = c.poly([(20, 22), (24, 19), (29, 21), (31, 34), (22, 36)], False)
    c.put(t, 'glove', 3)
    c.put(t & c.poly([(28, 18), (34, 20), (36, 36), (30, 38)], False), 'glove', 2)
    c.put(c.ell(24.6, 22.6, 1, 1), 'glove', 0)
    c.line([(23, 27.6), (28, 27)], 'heart', 1, t, False)
    c.line([(24, 31.6), (29, 31)], 'glove', 0, t, False)
    return c.im()


# ================================================================ 装箱
def pack(name, ims, at=(0, 0), cols=8):
    """裁到这一组共用的框，一格一格排好；返回这一层放在哪儿（立绘坐标）、一格多大、一行几格"""
    a = np.max([np.asarray(i.convert('RGBA'))[..., 3] for i in ims], 0) > 0
    y, x = np.where(a)
    box = x.min(), y.min(), x.max() + 1, y.max() + 1
    w, h = int(box[2] - box[0]), int(box[3] - box[1])
    s = Image.new('RGBA', (w * cols, h * -(-len(ims) // cols)))
    for i, q in enumerate(ims):
        s.paste(q.crop(box), (i % cols * w, i // cols * h))
    s.save(OUT / (name + '.png'))
    return {'at': [int(box[0]) + at[0], int(box[1]) + at[1]], 'size': [w, h], 'cols': cols}


SWING = [-154, -145, -136, -127, -118, -109, -100, -91, -82]      # 花头晃到哪：正中（第 4 格）是平时垂着的样子


def flower(k):
    """花单独一层：一行 = 右手的一格（花梗跟着手歪），一列 = 花头晃到哪。垫在手套下面。"""
    f, w = divmod(k, len(SWING))
    c = A.Cv(top=A.TOP)
    x, y = rigid(R_REST, RIGHT[f])(*A.FLOWER)
    A.flower(c, x, y, RIGHT[f][0], SWING[w])
    return c.im()


def arms(J, base, up):
    for n, side, F in (('right', 'R', RIGHT), ('left', 'L', LEFT)):
        fr = []
        for f in F:
            c, _ = coat((side, f))
            d = (c.r != base.r) | (c.l != base.l)
            fr.append(im(np.where(d, c.r, -1), c.l))
        J[n] = pack(n, fr, up, 6)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    poses = [(y, p, r, j) for p in PITCH for r in ROLL for j in JAW for y in YAW]
    base, (br, bl) = coat()
    up = (0, -A.TOP)
    body = 'body' in sys.argv                                    # 只改了脖子以下：头不用重照（那要四分钟）
    with ProcessPoolExecutor(3) as pool:
        heads = [] if body else pool.map(head, poses, chunksize=4)
        L, K, FL = pool.map(legs, range(8)), pool.map(knife_arm, range(16)), pool.map(flower, range(len(RIGHT) * len(SWING)), chunksize=8)
        heads, L, K, FL = list(heads), list(L), list(K), list(FL)
    J = {'yaw': YAW, 'pitch': PITCH, 'roll': ROLL, 'jaw': JAW, 'mouths': MOUTHS, 'mouth_size': [MW, MH]}
    if body:
        J = json.loads((OUT / 'talk.json').read_text('utf-8'))
    J['knife'] = pack('knife', K, up)
    J['legs'] = pack('legs', [q[0] for q in L], up, 4)
    J['shadow'] = pack('shadow', [q[1] for q in L], up, 4)
    J['coat'] = pack('coat', [im(br, bl)], up, 1)
    ch = (base.r != br) | (base.l != bl)
    J['collar'] = pack('collar', [im(np.where(ch, base.r, -1), base.l)], up, 1)
    J['flower'] = {**pack('flower', FL, up, len(SWING)), 'hand': [[round(v, 1) for v in rigid(R_REST, f)(*A.FLOWER)] for f in RIGHT]}
    arms(J, base, up)
    if body:
        (OUT / 'talk.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')), 'utf-8')
        return
    cols = len(YAW) * len(JAW)
    J['skin'] = pack('skin', [h[0] for h in heads], (CX + DX, DY), cols)
    J['hat'] = pack('hat', [h[1] for h in heads if h[1]], (CX + DX, DY), len(YAW))
    # 嘴：一行一种（俯仰 × 歪头），一列一种（口型 × 左右）
    s = Image.new('RGBA', (MW * len(YAW) * len(MOUTHS), MH * len(PITCH) * len(ROLL)))
    for k, h in zip(poses, heads):
        row = PITCH.index(k[1]) * len(ROLL) + ROLL.index(k[2])
        for i, q in h[2].items():
            s.paste(q, ((i * len(YAW) + YAW.index(k[0])) * MW, row * MH))
    s.save(OUT / 'mouth.png')
    J['tag'] = {**pack('tag', [tag(i) for i in range(7)], (-24, -6), 7)}
    J['poses'] = [h[3] for h in heads]
    (OUT / 'talk.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')), 'utf-8')


if __name__ == '__main__':
    main()
