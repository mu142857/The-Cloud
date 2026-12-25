# 抄自暖管道线程（分支 claude/project-thread-3ifxgz 的 tools/cat_planet/ng/people.py），那边合进来以后改成直接 import。
"""暖管道里睡觉的小个子（占位）：头是一格一格写的，身子用形状搭，画在小画布上再贴进场景。

造型还没定（人物线程在挑），这里只管姿势和大小：站着约 50 格高，和男性小样一个量级。
都穿着衣服，闭眼。贴的时候可以翻面、转 90 度、歪一点。
"""
import numpy as np
from scipy import ndimage as ndi
from ngkit import *

T = 72                                                    # 小画布边长；脚底在 y=70，中线 x=36

SKIN = Mat(.77, .055, 58, lo=-3, hi=2)
BLUSH = Mat(.70, .085, 22, lo=-1, hi=1)
EARP = Mat(.68, .075, 12, lo=-2, hi=1)
LASH = Mat(.30, .035, 320, lo=-1, hi=1)
SOCK = Mat(.84, .020, 90, lo=-4, hi=2)
SHOE = Mat(.42, .055, 50, lo=-3, hi=3)
PILLOW = Mat(.82, .030, 88, lo=-5, hi=3)
TICKET = Mat(.90, .020, 95, lo=-3, hi=1)

HAIRS = dict(
    ink=Mat(.31, .030, 280, lo=-3, hi=4), ginger=Mat(.55, .085, 52, lo=-4, hi=3),
    ash=Mat(.47, .038, 292, lo=-4, hi=3), cream=Mat(.74, .050, 84, lo=-5, hi=2),
    brown=Mat(.42, .050, 44, lo=-4, hi=3), silver=Mat(.66, .020, 250, lo=-5, hi=2),
)
CLOTH = dict(
    teal=Mat(.44, .050, 205, lo=-4, hi=4), navy=Mat(.37, .048, 258, lo=-3, hi=4),
    yellow=Mat(.73, .095, 88, lo=-5, hi=3), pink=Mat(.72, .052, 20, lo=-5, hi=3),
    cream=Mat(.80, .030, 86, lo=-5, hi=2), lilac=Mat(.62, .045, 300, lo=-5, hi=3),
    moss=Mat(.52, .050, 128, lo=-4, hi=3), rust=Mat(.54, .075, 42, lo=-4, hi=3),
)
LEGS = dict(dark=Mat(.33, .035, 295, lo=-3, hi=3), white=SOCK, skin=SKIN, navy=CLOTH['navy'])

HEAD = [
    "...h..........h...",
    "..hHh........hHh..",
    "..hPHh......hPHh..",
    ".hHPPHhhhhhhHPPHh.",
    ".hHHHJJJHHHHHHHHh.",
    "hHHJJJHHHHHHHHHHHh",
    "hHJJHHHHHHHHHHHHHh",
    "hHHHHHHHHHHHHHHHHh",
    "hHHHSHHHHSSHHHSHHh",
    "hHHSSSHHSSSSHSSSHh",
    "hHSESSSESSSESSSEHh",
    "hhSSEEESSSSSEEESSh",
    ".hSbbSSSSSSSSbbSh.",
    ".hSSSSSSSmSSSSSSh.",
    "..sSSSSSSSSSSSSs..",
    "...sSSSSSSSSSSs...",
    ".....ssssssss.....",
]
HEAD_OPEN = HEAD[:13] + [                                  # 张着嘴睡，流一点口水
    ".hSSSSSSMMSSSSSSh.",
    "..sSSSSSMMdSSSSs..",
    "...sSSSSSSdSSSs...",
    ".....ssssssss.....",
]
HEAD_BACK = HEAD[:8] + [                                   # 后脑勺
    "hHHHHHHHHHHHHHHHHh",
    "hHHHHHHHHJHHHHHHHh",
    "hHHHHHHHHHHHHHHHHh",
    "hhHHHHHHHHHHHHHHhh",
    ".hHHHHHHHHHHHHHHh.",
    ".hhHHHHHHHHHHHHhh.",
    "..hhHHHHHHHHHHhh..",
    "...hhhHHHHHHhhh...",
    ".....hhhhhhhh.....",
]
HEADS = dict(front=HEAD, open=HEAD_OPEN, back=HEAD_BACK)


def stamp(c, rows, x, y, hair, rot=0, flip=False):
    """rot：逆时针转几个 90 度（1 = 头顶朝左，3 = 头顶朝右）。"""
    a = np.array([list(r) for r in rows])
    if flip: a = a[:, ::-1]
    a = np.rot90(a, rot)
    leg = dict(h=(hair, -2), H=(hair, 0), J=(hair, 2), P=(EARP, 0), S=(SKIN, 0), s=(SKIN, -2), E=(LASH, 0),
               b=(BLUSH, 0), m=(BLUSH, -1), M=(LASH, 1), d=(TICKET, 0))
    for ch, (mat, k) in leg.items():
        ys, xs = np.nonzero(a == ch)
        if len(ys): c.put(c.pts(list(zip(xs + x, ys + y))), mat, k)


def limb(c, P, w, mat, k0=0.):
    m = c.curve(P, w, 8) if len(P) > 2 else c.line(P, w)
    c.put(m, mat, k0)
    c.add(edge(m, 0, -1) | edge(m, -1, 0), 1.); c.add(edge(m, 0, 1) | edge(m, 1, 0), -1.)
    return m


def body(c, m, mat, seed, trim=None):
    k = q2(1.6 * relief(m, 5.)) - 1. * spots(c.XX, c.YY, 7, 5, seed, .6)
    c.put(m, mat, k)
    return m


def q2(x):
    return np.rint(x)


def new():
    return Lay(T, T)


def stand(hair='ink', cloth='teal', legs='dark', arms='down', head='front', seed=1, ticket=True, shoes=True):
    c = new(); H, C, Lg = HAIRS[hair], CLOTH[cloth], LEGS[legs]
    limb(c, [(49, 49), (53, 55), (50, 62)], 2, H, -1)                       # 尾巴，垂着
    for x in (31, 37):                                                       # 腿
        m = c.rect(x, 56, x + 3, 67); c.put(m, Lg, np.where(c.XX == x, 1., np.where(c.XX == x + 3, -1., 0.)))
        if legs != 'white': c.put(c.rect(x, 63, x + 3, 67), SOCK, np.where(c.XX == x + 3, -2., 0.))
        f = c.rect(x - 1, 68, x + 4, 70)
        c.put(f, SHOE if shoes else SOCK, np.where(c.YY == 68, 1., np.where(c.YY == 70, -2., 0.)))
    t = c.poly([(30, 39), (41, 39), (43, 46), (44, 57), (27, 57), (28, 46)])  # 衣服，下摆撒开一点
    body(c, t, C, seed)
    c.add(c.rect(27, 56, 44, 57) & t, -2.)                                    # 下摆的边
    c.add(c.rect(35, 40, 36, 44) & t, 2.)                                     # 领口
    if arms == 'down':
        for x, d in ((26, -1), (43, 1)):
            limb(c, [(x + 1, 41), (x + 1 + d, 53)], 3, C, -1 if d > 0 else 0)
            c.put(c.rect(x + d, 51, x + d + 2, 54), SKIN, -1 if d > 0 else 0)
        if ticket: c.put(c.rect(45, 53, 47, 57), TICKET, np.where(c.YY == 57, -1., 0.))
    elif arms == 'pillow':
        p = c.blob([(27, 43), (36, 41), (45, 44), (46, 52), (37, 56), (27, 53)])
        c.put(p, PILLOW, q2(1.8 * relief(p, 5.)) - 1. * (cellrand(c.XX, c.YY, seed) < .05))
        c.add(c.line([(30, 47), (42, 48)], 1) & p, -1.)
        limb(c, [(27, 42), (30, 50), (38, 51)], 3, C)
        limb(c, [(44, 42), (43, 49), (38, 51)], 3, C, -1)
        c.put(c.rect(36, 50, 39, 52), SKIN, 0)
    elif arms == 'up':
        limb(c, [(27, 41), (26, 53)], 3, C); c.put(c.rect(25, 51, 27, 54), SKIN, 0)
        limb(c, [(43, 41), (46, 33), (45, 25)], 3, C, -1); c.put(c.rect(44, 22, 46, 25), SKIN, 0)
    dy = 2 if head != 'back' else 0
    stamp(c, HEADS[head], 27, 22 + dy, H)
    c.cast(c.rect(27, 38 + dy, 44, 39 + dy), 0, 1, 1., on=t)
    return c


def sit(hair='ginger', cloth='navy', legs='dark', head='front', seed=2, shoes=True):
    """抱着膝盖坐，脸埋下来。朝右。"""
    c = new(); H, C, Lg = HAIRS[hair], CLOTH[cloth], LEGS[legs]
    limb(c, [(27, 67), (20, 69), (15, 66), (16, 62)], 2, H, -1)
    t = c.blob([(27, 50), (33, 45), (39, 49), (40, 60), (38, 69), (28, 69), (26, 60)])
    body(c, t, C, seed)
    limb(c, [(36, 66), (46, 57)], 5, Lg)                                      # 大腿
    limb(c, [(46, 57), (47, 67)], 4, Lg, -1)                                  # 小腿
    f = c.rect(45, 68, 51, 70); c.put(f, SHOE if shoes else SOCK, np.where(c.YY == 68, 1., np.where(c.YY == 70, -2., 0.)))
    limb(c, [(35, 49), (41, 55), (47, 55)], 3, C)                             # 胳膊搭在膝盖上
    c.put(c.rect(46, 54, 48, 56), SKIN, 0)
    stamp(c, HEADS[head], 30, 34, H)
    return c


def curl(hair='ash', cloth='pink', legs='white', head='front', seed=3):
    """侧躺，脸朝外，头在左。"""
    c = new(); H, C, Lg = HAIRS[hair], CLOTH[cloth], LEGS[legs]
    limb(c, [(50, 66), (56, 59), (62, 60), (64, 64)], 2, H, -1)
    limb(c, [(48, 65), (58, 63), (66, 67)], 4, Lg, -1)                        # 腿，稍微弯着
    c.put(c.rect(65, 65, 69, 69), SOCK, np.where(c.YY >= 68, -2., 0.))
    t = c.blob([(28, 62), (33, 56), (44, 56), (51, 60), (51, 68), (44, 70), (30, 70)])
    body(c, t, C, seed)
    limb(c, [(37, 58), (41, 64), (35, 68)], 3, C)                             # 上面那条胳膊垂下来
    c.put(c.rect(33, 67, 35, 69), SKIN, 0)
    stamp(c, HEADS[head], 12, 52, H, rot=1)
    return c


def sprawl(hair='cream', cloth='yellow', legs='dark', head='open', seed=4, arm_up=True):
    """仰着摊开，头在右，一只手举在半空。"""
    c = new(); H, C, Lg = HAIRS[hair], CLOTH[cloth], LEGS[legs]
    limb(c, [(24, 66), (14, 67), (7, 66)], 4, Lg, -1)                         # 平放的腿
    c.put(c.rect(3, 64, 7, 68), SOCK, np.where(c.YY >= 67, -2., 0.))
    limb(c, [(25, 63), (17, 55)], 5, Lg)                                      # 支起来的腿
    limb(c, [(17, 55), (13, 66)], 4, Lg, -1)
    c.put(c.rect(10, 66, 15, 69), SOCK, np.where(c.YY >= 68, -2., 0.))
    t = c.blob([(22, 63), (27, 59), (40, 59), (46, 62), (46, 68), (40, 70), (26, 70)])
    body(c, t, C, seed)
    if arm_up:
        limb(c, [(39, 61), (37, 53), (41, 47)], 3, C); c.put(c.rect(40, 44, 42, 47), SKIN, 0)
    else:
        limb(c, [(39, 61), (34, 66), (30, 69)], 3, C); c.put(c.rect(28, 68, 30, 70), SKIN, 0)
    stamp(c, HEADS[head], 45, 52, H, rot=3)
    return c


def paste(dst, src, x, y, flip=False, rot=0, shear=0., shadow_on=None, sh=(2, 1, 1.), ang=0.):
    """把小画布贴进场景：变换后外框的底边中点落在 (x, y)。shear：每往上一格往右歪多少。返回贴上去的掩码。"""
    mid, lev = src.mid.copy(), src.lev.copy()
    if flip: mid, lev = mid[:, ::-1], lev[:, ::-1]
    if rot: mid, lev = np.rot90(mid, rot), np.rot90(lev, rot)
    if ang:                                                  # 歪任意角度：最近邻转，不出半透明
        pad = 24
        mid = ndi.rotate(np.pad(mid, pad, constant_values=-1), ang, order=0, reshape=False, cval=-1)
        lev = ndi.rotate(np.pad(lev, pad, constant_values=0), ang, order=0, reshape=False, cval=0)
    ys, xs = np.nonzero(mid >= 0)
    y1 = ys.max(); xs2 = xs + np.rint((y1 - ys) * shear).astype(int)
    cx = (xs2.min() + xs2.max()) // 2
    X, Y = xs2 - cx + int(x), ys - y1 + int(y)
    ok = (X >= 0) & (X < dst.W) & (Y >= 0) & (Y < dst.H)
    m = np.zeros((dst.H, dst.W), bool); m[Y[ok], X[ok]] = True
    if shadow_on is not None: dst.cast(m, sh[0], sh[1], sh[2], on=shadow_on, grow=sh[3] if len(sh) > 3 else 0)
    dst.mid[Y[ok], X[ok]] = mid[ys[ok], xs[ok]]; dst.lev[Y[ok], X[ok]] = lev[ys[ok], xs[ok]]
    return m


# ---------------------------------------------------------------- 普通的猫（混在人堆里睡）
FUR = dict(
    orange=Mat(.67, .095, 62, lo=-4, hi=3), black=Mat(.31, .022, 285, lo=-2, hi=4), white=Mat(.86, .016, 90, lo=-5, hi=1),
    grey=Mat(.57, .022, 250, lo=-4, hi=3), brown=Mat(.48, .050, 50, lo=-4, hi=3),
)
CAT_HEAD = [
    ".f.....f.",
    "fPf...fPf",
    "fFFfffFFf",
    "fFFFFFFFf",
    "fEEFFFEEf",
    "fFFFnFFFf",
    ".fFFFFFf.",
    "..fffff..",
]


def cat_head(c, x, y, fur, flip=False, rot=0):
    a = np.array([list(r) for r in CAT_HEAD])
    if flip: a = a[:, ::-1]
    a = np.rot90(a, rot)
    for ch, (mat, k) in dict(f=(fur, -2), F=(fur, 0), P=(EARP, 0), E=(LASH, 0), n=(EARP, -1)).items():
        ys, xs = np.nonzero(a == ch)
        if len(ys): c.put(c.pts(list(zip(xs + x, ys + y))), mat, k)


def _fur(c, m, fur, seed, tabby=False, patch=None):
    k = q2(1.7 * relief(m, 4.))
    if tabby: k = k - 1. * ((((c.XX + .5 * c.YY).astype(int)) % 4 == 0) & (c.YY < 66))
    c.put(m, fur, k)
    if patch is not None:                                   # 三花：白底上两块别的颜色
        for i, pf in enumerate(patch):
            z = m & spots(c.XX, c.YY, 6, 5, seed + i * 7, .15)
            c.put(z, pf, q2(1.7 * relief(m, 4.)))


def cat_loaf(fur='orange', seed=1, tabby=True, patch=None):
    """揣着手趴着，头在左。"""
    c = new(); F = FUR[fur]
    m = c.blob([(28, 70), (27, 64), (32, 60), (42, 59), (48, 62), (50, 70)])
    _fur(c, m, F, seed, tabby, [FUR[p] for p in patch] if patch else None)
    limb(c, [(48, 68), (53, 69), (55, 66)], 2, F, -1)
    cat_head(c, 23, 59, F)
    return c


def cat_curl(fur='grey', seed=2, tabby=False, patch=None):
    """团成一个圈，尾巴绕到脸前面。"""
    c = new(); F = FUR[fur]
    m = c.ell(27, 58, 46, 70)
    _fur(c, m, F, seed, tabby, [FUR[p] for p in patch] if patch else None)
    cat_head(c, 26, 62, F)
    limb(c, [(45, 66), (42, 70), (34, 70)], 2, F, -2)
    return c


def cat_flop(fur='black', seed=3, tabby=False, patch=None):
    """侧着摊开，四条腿伸直，头在右。"""
    c = new(); F = FUR[fur]
    limb(c, [(24, 66), (18, 64), (15, 67)], 2, F, -1)
    m = c.blob([(23, 68), (24, 63), (32, 61), (42, 62), (46, 66), (44, 70), (26, 70)])
    _fur(c, m, F, seed, tabby, [FUR[p] for p in patch] if patch else None)
    for x0, y0, x1, y1 in ((28, 68, 24, 71), (31, 69, 28, 71), (40, 69, 44, 71), (43, 68, 48, 70)):
        limb(c, [(x0, y0), (x1, y1)], 2, F, -1)
    cat_head(c, 44, 59, F, rot=3)
    return c
