"""猫娘星球的女性居民：巨大、全身是毛、半兽人的骨架、呆呆的。重画的体格方案（12-25，等作者挑）。

    python3 tools/cat_planet/giantess.py        → art/cat_planet/_concept/女性/

画法在 furkit.py。每个方案是一组骨架参数（B）加衣服和脸，一帧 136×140，脚底在第 134 行。
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from furkit import Fig, fur_ramp, ramp, oklch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'art', 'cat_planet', '_concept', '女性')
FW, FH, FLOOR = 136, 140, 134

COATS = {
    '橘':  dict(fur=(.66, .135, 58), dark=(.50, .12, 42), pale=(.90, .035, 85)),
    '灰蓝': dict(fur=(.60, .035, 262), dark=(.46, .04, 268), pale=(.88, .02, 90)),
    '奶咖': dict(fur=(.74, .06, 72), dark=(.52, .07, 50), pale=(.92, .025, 90)),
}


def palette(f, coat, cloth, cloth2=None, cloth_cool=270):
    c = COATS[coat]
    f.ramp('fur', fur_ramp(*c['fur']))
    f.ramp('dark', fur_ramp(*c['dark']))
    f.ramp('pale', fur_ramp(*c['pale'], cool=300))
    f.ramp('cloth', fur_ramp(*cloth, cool=cloth_cool))
    f.ramp('cloth2', fur_ramp(*(cloth2 or (.80, .03, 85)), cool=280))
    f.ramp('eye', ramp((.62, .08, 100), (.80, .11, 100), (.90, .10, 102)))
    f.ramp('ink', ramp((.22, .04, 300), (.30, .05, 300), (.40, .05, 290)))          # 眼睛、鼻孔、项圈
    f.ramp('pink', ramp((.52, .09, 15), (.66, .10, 18), (.76, .09, 22)))
    f.ramp('tech', ramp((.42, .07, 215), (.58, .10, 205), (.76, .11, 195), (.90, .07, 190)))
    f.ramp('bone', ramp((.70, .03, 80), (.84, .03, 88), (.94, .02, 95)))
    f.ramp('metal', ramp((.36, .03, 270), (.50, .03, 260), (.68, .03, 250), (.84, .02, 240)))


def arm(f, P, sh, el, wr, r, delt, tag, z, B, near=True):
    """肩、上臂、小臂分三块，每块中间鼓、关节收：三角肌盖住上臂，小臂靠肘那头最粗。"""
    sx = -1 if near else 1
    ux, uy = el[0] - sh[0], el[1] - sh[1]
    f.cap(P(sh[0], sh[1] - 2), P(*el), r[0] * .82, r[1] * .8, 'fur', tag, z, z + 1)
    mid = (sh[0] + ux * .48 + sx * 1.2, sh[1] + uy * .48)
    f.ell(P(*mid), r[0] * 1.02, abs(uy) * .40, 90 + math.degrees(math.atan2(ux, -uy)) - 90, 'fur', tag, z + 1.5, .75, flow=(ux * .2, 1))
    f.ell(P(*sh), delt, delt * .95, 0, 'fur', tag, z + (2.5 if near else .5), .8, flow=(sx * .45, .9))
    vx, vy = wr[0] - el[0], wr[1] - el[1]
    ftag = 'forearm' if near else tag
    f.cap(P(*el), P(*wr), r[2] * .8, r[3], 'fur', ftag, z + 1, z + 3)
    top = (el[0] + vx * .30 + sx * 1.0, el[1] + vy * .30)
    f.ell(P(*top), r[2] * 1.08, abs(vy) * .36, 0, 'fur', ftag, z + 3, .75, flow=(vx * .2, 1))


def body(f, B):
    """骨架。B 里的数都是相对脚底中点 (cx, FLOOR) 的，y 往上。朝右前方站着，画面左边那条胳膊近。"""
    cx, fl = B['cx'], FLOOR
    P = lambda x, y: (cx + x, fl - y)
    g = B.get
    for (a, b, ra, rb) in g('tail', ()):
        f.cap(P(*a), P(*b), ra, rb, 'fur', 'tail', -14, -14)
    arm(f, P, B['far_sh'], B['far_el'], B['far_wr'], [x - 1 for x in B['arm_r']], B['delt'] - 2, 'far_arm', -4, B, False)
    hand(f, P(*B['far_wr']), B['hand'] - 1, 'far_hand', 0, side=1)
    for hip, kn, an, z, tg in ((B['far_hip'], B['far_kn'], B['far_an'], -4, 'far_leg'), (B['hip'], B['kn'], B['an'], 2, 'leg')):
        r = B['leg_r']
        f.cap(P(*hip), P(*kn), r[0], r[1], 'fur', tg, z, z + 2)
        f.cap(P(*kn), P(*an), r[1], r[2], 'fur', tg, z + 2, z + 1)
        fx, fy = P(an[0] + 3, 3.6)
        f.ell((fx, fy), B['foot'], 4.4, 0, 'fur', tg + '_foot', z + 5, .8, flow=(1, .3))
        for i in range(3):                                       # 三个圆脚趾，各带一点爪尖
            tx = fx + B['foot'] - 2.5 - i * 4.6
            f.ell((tx, fy + 1.4), 2.7, 2.6, 0, 'fur', tg + '_toe', z + 8 - i * .3, 1, flow=(1, .3))
    if getattr(f, 'skirt', None):                                 # 围裙的下摆是真的一片布，挡在两条腿前面
        f.poly(f.skirt, 'cloth', 'skirt', 8, bulge=3)
    f.ell(P(*B['pelvis'][:2]), *B['pelvis'][2:], 0, 'fur', 'pelvis', 0, .7)
    f.ell(P(*B['belly'][:2]), *B['belly'][2:], 0, 'fur', 'belly', 3, .7)
    f.ell(P(*B['chest'][:2]), *B['chest'][2:], g('chest_deg', 0), 'fur', 'chest', 5, .6)
    nk = B['neck']; tr = g('trap', 8)
    f.cap(P(nk[0] - 3, nk[1] - 2), P(B['sh'][0] + 4, B['sh'][1] + 3), tr, tr - 1, 'fur', 'trap', 4, 6, .8, flow=(-.6, .8))
    f.cap(P(nk[0] + 3, nk[1] - 2), P(B['far_sh'][0] - 4, B['far_sh'][1] + 3), tr - 1, tr - 2, 'fur', 'trap', 2, 0, .8, flow=(.6, .8))
    f.cap(P(nk[0], nk[1] - 4), P(nk[0] + 1, nk[1] + 5), nk[2], nk[2] - 1, 'fur', 'neck', 6, 8, .8)
    for m in g('mane', ()):                                      # 脖子一圈鬃毛
        f.ell(P(*m[:2]), m[2], m[3], m[4], 'fur', 'mane', 8 + m[5], .7, flow=(m[6], 1))
    head(f, B, P)
    arm(f, P, B['sh'], B['el'], B['wr'], B['arm_r'], B['delt'], 'arm', 8, B, True)
    hand(f, P(*B['wr']), B['hand'], 'hand', 13, side=-1)


def hand(f, w, r, tag, z, side=-1):
    """大手：一块厚掌，四根粗指头垂着，拇指在朝身子的一侧。指缝在打光之后另画（fingers）。"""
    x, y = w
    f.ell((x, y + r * .7), r, r * .88, 0, 'fur', tag, z, .8)
    sp = (2 * r - 3.2) / 3
    for i in range(4):
        t = (i - 1.5) / 1.5
        fx = x + (i - 1.5) * sp
        ln = r * (.62 - .16 * abs(t))
        f.cap((fx, y + r * 1.2), (fx, y + r * 1.2 + ln), sp * .62, sp * .56, 'fur', tag + '_f', z + 1.5 - abs(t) * .5, z + 1, 1, flow=(0, 1))
    tx = x - side * (r - .2)
    f.cap((tx, y + r * .35), (tx - side * 1.2, y + r * 1.3), sp * .66, sp * .58, 'fur', tag + '_th', z + 2.5, z + 3, 1, flow=(0, 1))
    f.hands = getattr(f, 'hands', []) + [(x, y, r, sp, tag)]


def fingers(f):
    """指缝压一道暗线，指尖一点爪。"""
    for x, y, r, sp, tag in getattr(f, 'hands', []):
        m = f.mask(tag + '_f')
        for i in range(3):
            gx = int(round(x + (i - 1) * sp))
            col = m & (f.X == gx) & (f.Y > y + r * 1.25)
            f.lv[col] = np.maximum(f.lv[col] - 2, 0)
        ys, xs = np.nonzero(m)
        for i in range(4):
            fx = int(round(x + (i - 1.5) * sp))
            k = (xs == fx)
            if k.any():
                by = ys[k].max()
                f.px([(fx, by)], 'bone', 1)


def head(f, B, P):
    hx, hy, ha, hb = B['head']
    hz = 12
    for ex, ey, w, h, tilt, tg in B['ears']:
        base = P(hx + ex, hy + ey)
        tip = (base[0] + tilt, base[1] - h)
        f.poly([(base[0] - w, base[1] + 4), tip, (base[0] + w, base[1] + 4)], 'fur', tg, hz - 3, bulge=2.5, flow=(0, -1))
        f.poly([(base[0] - w + 2.4, base[1] + 4), (tip[0] + .2, tip[1] + 3.4), (base[0] + w - 1.8, base[1] + 4)], 'pink', tg + '_in', hz - 2, flow=(0, -1))
    f.ell(P(hx, hy), ha, hb, 0, 'fur', 'head', hz, 1.15)
    for ch in B.get('cheeks', ()):
        f.ell(P(hx + ch[0], hy + ch[1]), ch[2], ch[3], ch[4], 'fur', 'cheek', hz + 4 + ch[5], .8, flow=(ch[6], 1))
    jw = B['jaw']
    f.ell(P(hx + jw[0], hy + jw[1]), jw[2], jw[3], 0, 'fur', 'jaw', hz + 8, .75)
    mz = B['muzzle']
    f.ell(P(hx + mz[0], hy + mz[1]), mz[2], mz[3], 0, 'pale', 'muzzle', hz + 15, .7)
    br = B.get('brow')
    if br:
        f.cap(P(hx + br[0], hy + br[1]), P(hx + br[2], hy + br[3]), br[4], br[4], 'fur', 'brow', hz + 13, hz + 12, .7, flow=(0, 1))


def stripes(f, tags, n=3, w=.5, reach=.2):
    """虎斑：从胳膊、腿、尾巴的外侧往里收的楔形纹，比底色暗一级。"""
    m = f.mask(*tags) & (f.mat == f.R('fur'))
    ph = (f.ta * n + .25) % 1
    depth = np.clip((reach - f.td) / (1 + reach), 0, 1)
    k = m & (np.abs(ph - .5) < w * depth * .5) & (depth > .2) & (f.lv > 1)
    f.lv[k] -= 1


def face(f, B):
    """五官直接点格子。呆：眼睛圆、分得开、上眼皮平平地盖下来一截，两个瞳孔各看各的；
    嘴微张，舌头尖忘了收，两颗下牙从嘴角龇上来。"""
    cx = B['cx']
    hx, hy = B['head'][0], B['head'][1]
    X = lambda x: int(round(cx + hx + x)); Y = lambda y: int(round(FLOOR - hy - y))
    hm = f.mask('head', 'cheek', 'brow', 'jaw') & (f.Y < FLOOR - hy + B['head'][3] * .55)
    f.lv[hm] = np.maximum(f.lv[hm], 2)                              # 脸上不要大片死黑
    e = B['eyes']
    for i, ex in enumerate(e[:2]):
        x, y = X(ex), Y(e[2])
        f.px([(x + xx, y + yy) for xx in range(4) for yy in range(2, 5)], 'bone', 2)
        f.px([(x + xx, y + 4) for xx in range(1, 3)], 'bone', 1)
        f.px([(x, y + 4), (x + 3, y + 4)], 'fur', 2)
        px_, py_ = ((0, 3), (2, 2))[i] if B.get('derp', True) else (1, 2)
        f.px([(x + px_, y + py_), (x + px_ + 1, y + py_), (x + px_, y + py_ + 1), (x + px_ + 1, y + py_ + 1)], 'ink', 0)
        f.px([(x + xx, y) for xx in range(0, 4)], 'fur', 3)        # 眼皮：盖下来一截，下沿压一道暗线
        f.px([(x + xx, y + 1) for xx in range(-1, 5)], 'fur', 1)
        f.px([(x - 1, y + 2), (x + 4, y + 2)], 'fur', 2)
    mz = B['muzzle']
    nx, ny = X(mz[0]), Y(mz[1] + mz[3] - 2.4)
    f.px([(nx - 1, ny), (nx, ny), (nx + 1, ny), (nx, ny + 1)], 'pink', 1)
    f.px([(nx - 1, ny)], 'pink', 2)
    my = ny + 3
    mw = B.get('mouth_w', int(mz[2]) - 1)
    f.px([(nx, ny + 2)], 'ink', 2)
    f.px([(nx + d, my + (0 if abs(d) == mw else 1)) for d in range(-mw, mw + 1)], 'ink', 1)
    if B.get('tongue', True):
        f.px([(nx, my + 2), (nx + 1, my + 2), (nx, my + 3), (nx + 1, my + 3)], 'pink', 2)
        f.px([(nx + 1, my + 3)], 'pink', 1)
    if B.get('tusks', True):
        for sd in (-1, 1):
            d = sd * (mw + 1)
            f.px([(nx + d, my), (nx + d, my - 1), (nx + d, my - 2), (nx + d - sd, my - 1)], 'bone', 2)
            f.px([(nx + d, my + 1), (nx + d - sd, my)], 'ink', 1)
            f.px([(nx + d + sd, my - 1), (nx + d + sd, my), (nx + d, my - 3)], 'fur', 1)
    for sd, x0, ln in ((-1, nx - mz[2] - 1, 8), (1, nx + mz[2] + 1, 5)):   # 胡子
        ln -= 2
        f.line((x0, my - 2), (x0 + sd * ln, my - 3), 'pale', 4)
        f.line((x0, my + 1), (x0 + sd * ln, my + 2), 'pale', 4)
    for d in B.get('brow_marks', (-3, 0, 3)):
        x, y = X(1 + d), Y(B['head'][3] - 2)
        f.px([(x, y), (x, y + 1)] + ([(x, y + 2)] if d == 0 else []), 'fur', 2)


def collar(f, B, on=True):
    """项圈：一道金属环箍在脖子上，正面一颗青色的灯。"""
    if not on:
        return
    cx = B['cx']; nk = B['neck']
    x0, y0, r = cx + nk[0] + 1, FLOOR - nk[1] + B.get('collar_dy', 0), nk[2] + B.get('collar_w', 1)
    ok = f.mask('neck', 'chest', 'trap', 'mane')
    for dx in range(-int(r), int(r) + 1):
        yy = y0 + 2.4 * math.sqrt(max(0, 1 - (dx / r) ** 2))
        for t in range(3):
            x, y = int(x0 + dx), int(round(yy)) + t
            if ok[y, x]:
                f.mat[y, x] = f.R('metal'); f.lv[y, x] = (2 if dx < -r * .3 else 1) if t < 2 else 0
                if t == 0 and -r * .7 < dx < -r * .2:
                    f.lv[y, x] = 3
    x, y = int(x0 + 1), int(round(y0 + 2.4))
    f.px([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], 'tech', 3)
    f.px([(x - 1, y), (x + 2, y + 1), (x - 1, y + 1), (x + 2, y)], 'tech', 1)


def scouter(f, B, on=True):
    """战斗力探测器那种单片目镜：耳朵边一个小机盒，一条细臂伸到眼前，半透明的青色镜片罩住远的那只眼。"""
    if not on:
        return
    cx = B['cx']; hx, hy = B['head'][0], B['head'][1]; e = B['eyes']
    x0, y0 = int(cx + hx + e[1] - 1), int(FLOOR - hy - e[2])
    lens = np.zeros((f.h, f.w), bool); lens[y0:y0 + 7, x0:x0 + 7] = True
    lens[y0, x0] = lens[y0 + 6, x0] = lens[y0 + 6, x0 + 6] = False
    eye = lens & np.isin(f.mat, [f.R('bone'), f.R('ink')])
    f.over.append((lens & ~eye, (86, 222, 228), .68))
    f.over.append((eye, (86, 222, 228), .3))
    hl = np.zeros_like(lens)
    for k in range(3):
        hl[y0 + 1 + k, x0 + 4 - k] = True
    hl[y0 + 5, x0 + 1] = True
    f.over.append((hl, (225, 255, 250), .6))
    for x in range(x0 + 1, x0 + 8):
        f.px([(x, y0 - 1)], 'metal', 2)
    ex = int(cx + hx + B['head'][2] - 2)
    f.line((x0 + 7, y0 - 1), (ex, y0 - 1), 'metal', 1)
    for yy in range(-3, 2):
        for xx in range(0, 3):
            f.px([(ex + xx, y0 + yy)], 'metal', 2 if xx == 0 else 1)
    f.px([(ex + 1, y0 - 1)], 'tech', 3)


# ------------------------------------------------------------------ 三种体格
A = dict(  # 一、大猩猩架子：肩最宽，胳膊垂到膝盖，腿短，头陷在肩膀里
    cx=68,
    hip=(-13, 30), kn=(-18, 15), an=(-17, 6), far_hip=(12, 30), far_kn=(16, 15), far_an=(15, 6),
    leg_r=(11, 8.5, 6.5), foot=10,
    pelvis=(0, 32, 22, 12), belly=(1, 45, 24, 16), chest=(0, 64, 30, 18),
    neck=(2, 80, 12), trap=9, delt=12,
    sh=(-33, 70), el=(-41, 46), wr=(-37, 22), far_sh=(31, 70), far_el=(38, 47), far_wr=(35, 24),
    arm_r=(10.5, 9.5, 10.5, 8.5), hand=9,
    head=(3, 93, 18, 14.5), jaw=(1, -7, 16, 9), muzzle=(3, -6, 8, 6),
    ears=((-12, 8, 7, 12, -3, 'ear'), (13, 8, 6.5, 12, 3, 'ear2')), brow=(-12, 5, 14, 5, 2.6),
    cheeks=((-16, -7, 6, 7, 20, -1, -.6), (17, -7, 5, 6, -20, -2, .6)),
    eyes=(-11, 8, 7),
    folds=((-3, 27, -9, 31), (3, 27, 9, 31), (-22, 17, -15, 16), (11, 17, 18, 16), (-6, 36, 6, 36)),
    tail=(((20, 30), (36, 22), 5, 5), ((36, 22), (44, 34), 5, 4.5), ((44, 34), (41, 48), 4.5, 4)),
)


def overalls(f, B, bib_top, bib_w, waist, mat='cloth'):
    """背带工装裤：胸前一块布，两条背带过肩。腿上是裤腿，脚踝以上收住。"""
    cx = B['cx']
    X, Y = f.X - cx, FLOOR - f.Y
    torso = f.mask('chest', 'belly', 'pelvis')
    legs = f.mask('leg', 'far_leg')
    bib = torso & (Y <= bib_top) & (np.abs(X - 1) <= bib_w + (bib_top - Y) * .12) & (Y > waist)
    low = torso & (Y <= waist)
    pants = legs & (Y > B['an'][1] + 3)
    strap = np.zeros_like(bib)
    for sx, tx in ((-bib_w + 1, B['sh'][0] + 12), (bib_w - 1, B['far_sh'][0] - 11)):
        t = (Y - bib_top) / max(1, (B['neck'][1] - 2 - bib_top))
        strap |= f.mask('chest', 'trap') & (Y > bib_top) & (np.abs(X - (sx + (tx - sx) * np.clip(t, 0, 1))) <= 2.2)
    m = bib | low | pants | strap
    f.paint(m, mat)
    return m, bib, strap


def overalls_detail(f, B, m, bib, strap, bib_top, bib_w, waist):
    cx = B['cx']
    X, Y = f.X - cx, FLOOR - f.Y
    c = f.mat == f.R('cloth')
    f.add(bib & ~np.roll(bib, 1, 0), 1)                               # 胸片上沿翻出来的一道边
    f.add(c & (np.abs(Y - waist) < .6), -1)                           # 腰线
    pk = bib & (np.abs(X - 1) <= 6) & (Y < bib_top - 5) & (Y > bib_top - 14)
    f.add(pk & ~(np.roll(pk, 1, 0) & np.roll(pk, -1, 1) & np.roll(pk, 1, 1)), -1)      # 口袋：三边压线
    for sx in (-bib_w + 1, bib_w - 1):                                # 背带扣
        x, y = int(cx + sx + 1), int(FLOOR - bib_top + 1)
        f.px([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], 'bone', 1); f.px([(x, y)], 'bone', 2)
    legs = c & f.mask('leg', 'far_leg')
    cuff = legs & (Y < B['an'][1] + 6.5)
    f.recolor(cuff, 'cloth2')                                         # 卷起来的裤脚
    for (x0, y0, x1, y1) in B.get('folds', ()):                       # 裆和膝盖的几道褶
        f.line((cx + x0, FLOOR - y0), (cx + x1, FLOOR - y1), 'cloth', 1, clip=c & ~cuff)


B_ = dict(  # 二、高个驼背：最高，胳膊长到小腿，脖子往前探，下巴比脑门大
    cx=62,
    hip=(-10, 50), kn=(-13, 27), an=(-12, 7), far_hip=(9, 50), far_kn=(13, 27), far_an=(12, 7),
    leg_r=(9.5, 7.5, 6), foot=10,
    pelvis=(0, 52, 17, 11), belly=(1, 66, 18, 15), chest=(3, 86, 23, 16),
    neck=(8, 100, 10), trap=8, delt=10,
    sh=(-22, 92), el=(-29, 62), wr=(-25, 33), far_sh=(28, 90), far_el=(34, 62), far_wr=(31, 35),
    arm_r=(9, 8, 9.5, 7.5), hand=9,
    head=(13, 108, 15, 12.5), jaw=(1, -8, 15.5, 9.5), muzzle=(3, -8, 9, 6.5),
    ears=((-11, 6, 5.5, 9, -5, 'ear'), (10, 7, 5, 9, 4, 'ear2')), brow=(-11, 4, 13, 4, 2.6),
    cheeks=((-14, -8, 5, 6, 20, -1, -.6), (15, -8, 4, 5, -20, -2, .6)),
    eyes=(-10, 7, 6),
    folds=(),
    collar_dy=4, collar_w=3,
    tail=(((14, 50), (24, 36), 4, 4), ((24, 36), (22, 18), 4, 3.5), ((22, 18), (27, 8), 3.5, 3)),
)

C_ = dict(  # 三、大力士：桶一样的胸和肚子，脖子一圈鬃毛，胳膊被肚子撑开放不下来
    cx=68,
    hip=(-14, 26), kn=(-17, 13), an=(-16, 6), far_hip=(14, 26), far_kn=(17, 13), far_an=(16, 6),
    leg_r=(12, 9, 7), foot=10,
    pelvis=(0, 30, 25, 12), belly=(1, 47, 30, 21), chest=(0, 69, 31, 18),
    neck=(1, 85, 13), trap=9, delt=12,
    sh=(-34, 73), el=(-45, 53), wr=(-45, 33), far_sh=(33, 73), far_el=(43, 54), far_wr=(43, 35),
    arm_r=(10.5, 9, 10, 8), hand=8.5,
    head=(2, 97, 19, 15.5), jaw=(0, -7, 17, 10), muzzle=(2, -6, 8, 6),
    ears=((-13, 9, 7, 11, -3, 'ear'), (13, 9, 6.5, 11, 3, 'ear2')), brow=(-13, 6, 15, 6, 2.6),
    cheeks=((-18, -6, 6, 8, 20, -1, -.7), (19, -6, 5, 7, -20, -2, .7)),
    mane=((-14, 83, 9, 7, 25, 0, -.6), (15, 83, 8, 7, -25, -1, .6), (1, 79, 13, 7, 0, 1, 0)),
    eyes=(-12, 8, 7),
    folds=(),
    tail=(((22, 28), (40, 22), 5.5, 5.5), ((40, 22), (48, 32), 5.5, 5)),
)


def apron(f, B, top, w, hem):
    """围裙：胸前一片，腰上系带，下摆盖到膝盖上面。"""
    cx = B['cx']
    X, Y = f.X - cx, FLOOR - f.Y
    torso = f.mask('chest', 'belly', 'pelvis'); legs = f.mask('leg', 'far_leg')
    waist = B['belly'][1] - 2
    bib = torso & (Y <= top) & (Y > waist) & (np.abs(X - 2) <= w)
    skirt = f.mask('skirt') | (torso & (Y <= waist) & (Y > hem) & (np.abs(X - 1) <= w + 3 + (waist - Y) * .22))
    tie = torso & (np.abs(Y - waist) <= 1.2)
    strap = np.zeros_like(bib)
    for sx, tx in ((-w + 1, B['neck'][0] - B['neck'][2] + 2), (w + 1, B['neck'][0] + B['neck'][2] - 1)):
        t = np.clip((Y - top) / max(1, B['neck'][1] - 3 - top), 0, 1)
        strap |= f.mask('chest', 'trap', 'neck') & (Y > top) & (np.abs(X - (sx + (tx - sx) * t)) <= 1.6)
    f.paint(bib | skirt | strap, 'cloth'); f.paint(tie, 'cloth2')
    return bib, skirt, tie, waist


def apron_detail(f, B, bib, skirt, tie, waist, top, hem):
    cx = B['cx']
    X, Y = f.X - cx, FLOOR - f.Y
    c = f.mat == f.R('cloth')
    f.add(bib & ~np.roll(bib, 1, 0), 1)
    f.add(skirt & ~np.roll(skirt, -1, 0), -1)                         # 下摆压一道
    pk = skirt & (np.abs(X - 2) <= 7) & (Y < waist - 5) & (Y > waist - 14)
    f.add(pk & ~(np.roll(pk, 1, 0) & np.roll(pk, -1, 1) & np.roll(pk, 1, 1)), -1)
    for dx in (-9, 0, 10):                                            # 下摆的三道竖褶
        f.line((cx + dx, FLOOR - hem - 1), (cx + dx * .8, FLOOR - hem - 9), 'cloth', 1, clip=skirt & c)
    x, y = int(cx + 2), int(FLOOR - top + 5)                          # 胸口印的爪印
    f.px([(x, y + 2), (x + 1, y + 2), (x - 1, y + 3), (x, y + 3), (x + 1, y + 3), (x + 2, y + 3), (x - 1, y), (x + 2, y), (x, y - 1), (x + 1, y - 1)], 'cloth2', 4)


def tshirt(f, B, hem, sleeve):
    """小一号的短袖：领口被脖子撑成一道弧，下摆盖不住肚子。"""
    cx = B['cx']
    X, Y = f.X - cx, FLOOR - f.Y
    nk = B['neck']
    neckline = nk[1] - 7 - (1 - np.clip(np.abs(X - nk[0]) / (nk[2] + 4), 0, 1) ** 2) * 6
    torso = f.mask('chest', 'belly', 'trap', 'pelvis')
    hemy = hem + (np.abs(X) / 30) ** 2 * 5
    shirt = torso & (Y > hemy) & (Y < neckline + 6 + 99 * (np.abs(X - nk[0]) > nk[2] + 4)) & ~((Y > neckline) & (np.abs(X - nk[0]) <= nk[2] + 4))
    slv = f.mask('arm', 'far_arm') & (Y > sleeve)
    f.paint(shirt | slv, 'cloth')
    rim = (shirt & (Y < hemy + 2)) | (slv & (Y < sleeve + 2)) | (shirt & (np.abs(X - nk[0]) <= nk[2] + 5.5) & (Y > neckline - 2.2) & (Y <= neckline + 1))
    f.paint(rim, 'cloth2')
    return shirt, slv


def shorts(f, B, top, hem):
    cx = B['cx']
    X, Y = f.X - cx, FLOOR - f.Y
    m = (f.mask('pelvis', 'belly') & (Y < top)) | (f.mask('leg', 'far_leg') & (Y > hem))
    f.paint(m, 'cloth3')
    return m


def finish(f, B, devices=True, tuft_tags=('arm', 'forearm', 'far_arm', 'cheek', 'jaw', 'belly', 'trap', 'mane')):
    fingers(f)
    f.tufts(tuft_tags, seed=3)
    face(f, B); collar(f, B, devices); scouter(f, B, devices)
    return f


def variant_a(coat='橘'):
    B = A
    f = Fig(FW, FH)
    palette(f, coat, (.56, .075, 225))
    body(f, B)
    m, bib, strap = overalls(f, B, 66, 13, 40)
    f.light(tooth=(4, .13), fur=('fur', 'pale', 'dark'), seed=1)
    stripes(f, ('tail',))
    overalls_detail(f, B, m, bib, strap, 66, 13, 40)
    finish(f, B)
    x, y = B['cx'] + B['head'][0] - 13, FLOOR - B['head'][1] - 13       # 耳朵根上一只小蝴蝶结
    f.px([(x - 3, y - 2), (x - 3, y - 1), (x - 3, y), (x - 2, y - 2), (x - 2, y - 1), (x - 2, y), (x - 1, y - 1),
          (x + 1, y - 1), (x + 2, y - 2), (x + 2, y - 1), (x + 2, y), (x + 3, y - 2), (x + 3, y - 1), (x + 3, y)], 'pink', 2)
    f.px([(x, y - 1), (x - 3, y), (x + 3, y), (x - 2, y), (x + 2, y)], 'pink', 1)
    f.px([(x, y - 1)], 'pink', 0)
    return f


def variant_b(coat='灰蓝'):
    B = B_
    f = Fig(FW, FH)
    palette(f, coat, (.84, .11, 92), (.62, .10, 25), cloth_cool=55)
    palette_fix = None
    cx = B['cx']
    hem0 = 30
    f.skirt = [(cx - 15, FLOOR - 63), (cx + 17, FLOOR - 63), (cx + 23, FLOOR - hem0), (cx - 20, FLOOR - hem0)]
    body(f, B)
    top, hem = 90, 30
    bib, skirt, tie, waist = apron(f, B, top, 11, hem)
    f.light(tooth=(4, .13), fur=('fur', 'pale', 'dark'), seed=2)
    apron_detail(f, B, bib, skirt, tie, waist, top, hem)
    return finish(f, B)


def variant_c(coat='奶咖'):
    B = C_
    f = Fig(FW, FH)
    palette(f, coat, (.60, .12, 22), (.90, .03, 90))
    f.ramp('cloth3', fur_ramp(.46, .05, 255))
    body(f, B)
    f.paint(f.mask('ear', 'ear2', 'hand', 'hand_f', 'hand_th', 'far_hand', 'far_hand_f', 'far_hand_th', 'tail',
                   'leg_foot', 'leg_toe', 'far_leg_foot', 'far_leg_toe'), 'dark')          # 重点色：耳朵、手脚、尾巴是深的
    tshirt(f, B, 46, 62); shorts(f, B, 33, 14)
    f.light(tooth=(4, .13), fur=('fur', 'pale', 'dark'), seed=4)
    cx = B['cx']; c = f.mat == f.R('cloth')
    for x0, y0, x1, y1 in ((-22, 66, -10, 62), (-20, 60, -11, 58), (21, 66, 11, 62), (20, 60, 12, 58), (-8, 52, 8, 52)):   # 绷出来的横褶
        f.line((cx + x0, FLOOR - y0), (cx + x1, FLOOR - y1), 'cloth', 1, clip=c)
    c3 = f.mat == f.R('cloth3')
    f.line((cx + 1, FLOOR - 31), (cx + 1, FLOOR - 20), 'cloth3', 1, clip=c3)
    f.add(c3 & (FLOOR - f.Y < 15.5), 1)
    return finish(f, B, devices=False)


VARIANTS = (('一、大猩猩架子', '肩最宽，胳膊垂到膝盖，腿短，头陷在肩膀里。工装背带裤', variant_a),
            ('二、高个驼背', '最高，探着脖子，胳膊长到小腿，下巴比脑门大。围裙', variant_b),
            ('三、大力士', '桶一样的胸和肚子，一圈鬃毛，胳膊放不下来。小一号的短袖；不戴项圈和目镜的那种人', variant_c))


def hero_frame():
    im = Image.open(os.path.join(ROOT, 'art', 'characters', 'hero', 'hero_small.png')).convert('RGBA')
    fr = im.crop((0, 0, 75, 72))
    bb = fr.getbbox()
    return fr.crop(bb)


def sheet():
    os.makedirs(OUT, exist_ok=True)
    BG, GR, INK = (226, 214, 190, 255), (176, 158, 150, 255), (70, 52, 70)
    K = 4
    hero = hero_frame()
    gap = 44
    cw = FW + gap
    W, H = cw * 3 + 8, FH + 8
    im = Image.new('RGBA', (W, H), BG)
    ImageDraw.Draw(im).rectangle((0, FLOOR + 4, W, H), fill=GR)
    faces = []
    for i, (name, note, fn) in enumerate(VARIANTS):
        f = fn(); g = f.rgba()
        g.save(os.path.join(OUT, '体格%d.png' % (i + 1)))
        x = 4 + i * cw
        im.alpha_composite(g, (x, 4))
        im.alpha_composite(hero, (x + FW + 2, FLOOR + 4 - hero.height))
        B = (A, B_, C_)[i]
        hx, hy = B['cx'] + B['head'][0], FLOOR - B['head'][1]
        fc = Image.new('RGBA', (48, 40), BG); fc.alpha_composite(g, (24 - int(hx), 19 - int(hy)))
        faces.append(fc)
    big = im.resize((W * K, H * K), Image.NEAREST)
    FK = 10
    out = Image.new('RGBA', (big.width, big.height + 40 * FK + 150), (244, 236, 222, 255))
    out.paste(big, (0, 70))
    d = ImageDraw.Draw(out)
    f1 = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'PixelFont_ui.ttf'), 30)
    f2 = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'PixelFont_ui.ttf'), 20)
    for i, (name, note, fn) in enumerate(VARIANTS):
        x = (4 + i * cw) * K
        d.text((x + 16, 14), name, INK, font=f1)
        d.text((x + 16, 78 + H * K), note[:22], INK, font=f2)
        d.text((x + 16, 104 + H * K), note[22:], INK, font=f2)
        out.paste(faces[i].resize((48 * FK, 40 * FK), Image.NEAREST), (x + 16, 140 + H * K))
        d.text((x + FW * K + 40, 70 + (FLOOR - 66) * K), '主角', INK, font=f2)
    out.convert('RGB').save(os.path.join(OUT, '对照_三种体格_4倍.png'))


if __name__ == '__main__':
    sheet()
