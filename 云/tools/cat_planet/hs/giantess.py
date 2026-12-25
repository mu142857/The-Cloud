"""【抄来的一份】原件在 PR 15（claude/project-thread-4dr9qo）的 tools/cat_planet/，那边合并以后这份可以删，改成直接 import。

猫娘星球的女性居民：巨大、全身是毛、半兽人的骨架、呆呆的。重画的体格方案（12-25，等作者挑）。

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
FW, FH, FLOOR = 152, 140, 134
THIGH, SHIN = ('leg', 'far_leg'), ('leg_shin', 'far_leg_shin')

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
    f.ramp('pencil', ramp((.60, .12, 85), (.82, .15, 95)))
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


def tail(f, B, P):
    """尾巴从尾巴根往身后（画面左边，人朝右）出去，靠自己的分量垂下来，尖上翘一点。
    一串小胶囊连成的。走路时 B['tail_p'] 是走到一圈的哪儿，越靠尖摆得越大、越晚。"""
    T = B.get('tail')
    if not T:
        return
    from furkit import spline_open
    pts = spline_open(T['pts'], 5)
    n = len(pts) - 1
    p = B.get('tail_p')
    out = []
    for k, (x, y) in enumerate(pts):
        t = k / n
        if p is not None:
            a = T.get('sway', 3.) * t ** 1.5
            x += a * math.sin(2 * math.pi * p - 2.4 * t) * .5
            y += a * math.sin(2 * math.pi * p - 2.4 * t + 1.2)
        out.append((x, y))
    r0, r1 = T['r']
    for k in range(n):
        ra = r0 + (r1 - r0) * (k / n) ** 1.3; rb = r0 + (r1 - r0) * ((k + 1) / n) ** 1.3
        m = f.cap(P(*out[k]), P(*out[k + 1]), ra, rb, 'fur', 'tail', -16, -16, .9)
        f.ta[m] = (k + f.ta[m]) / n


def body(f, B):
    """骨架。B 里的数都是相对脚底中点 (cx, FLOOR) 的，y 往上。朝右前方站着，画面左边那条胳膊近。"""
    cx, fl = B['cx'], FLOOR
    P = lambda x, y: (cx + x, fl - y)
    g = B.get
    tail(f, B, P)
    arm(f, P, B['far_sh'], B['far_el'], B['far_wr'], [x - 1 for x in B['arm_r']], B['delt'] - 2, 'far_arm', -4, B, False)
    hand(f, P(*B['far_wr']), B['hand'] - 1, 'far_hand', 0, side=1)
    for hip, kn, an, z, tg in ((B['far_hip'], B['far_kn'], B['far_an'], -4, 'far_leg'), (B['hip'], B['kn'], B['an'], 2, 'leg')):
        r = B['leg_r']
        f.cap(P(*hip), P(*kn), r[0], r[1], 'fur', tg, z, z + 2)
        f.cap(P(*kn), P(*an), r[1], r[2], 'fur', tg + '_shin', z + 2, z + 1)
        fx, fy = P(an[0] + 3, an[1] - 2.4)
        f.ell((fx, fy), B['foot'], 4.4, 0, 'fur', tg + '_foot', z + 5, .8, flow=(1, .3))
        for i in range(3):                                       # 三个圆脚趾，各带一点爪尖
            tx = fx + B['foot'] - 2.5 - i * 4.6
            f.ell((tx, fy + 1.4), 2.7, 2.6, 0, 'fur', tg + '_toe', z + 8 - i * .3, 1, flow=(1, .3))
    ap = g('apron')
    if ap:                                                        # 围裙下摆：一排从腰带垂下来的褶，每道褶都有厚度，
        n = ap['n']                                               # 所以明暗是褶自己的；哪条腿往前迈，那一侧的褶就被顶出去一点
        ndx, fdx = g('leg_dx', (0, 0))
        TS = (0, .17, .41, .60, .82, 1)                           # 褶不等宽、不等长：手抓出来的，不是机器压的
        RB = (4.4, 5.6, 4.0, 5.8, 4.6, 5.0)
        DH = (1, 0, 1.5, 0, .5, 1.5)
        for i, t in enumerate(TS):
            xt = ap['top'][0] + (ap['top'][1] - ap['top'][0]) * t
            xb = ap['bot'][0] + (ap['bot'][1] - ap['bot'][0]) * t
            push = (1 - t) * ndx + t * fdx
            mid = 1 - abs(t * 2 - 1)
            f.cap(P(xt, ap['waist']), P(xb + push * .3, ap['hem'] + RB[i] + DH[i] + max(0, push) / 5), 3.6, RB[i], 'cloth', 'skirt',
                  14 + mid * 2 + (i % 2) * 1.2, 15 + mid * 2 + (i % 2) * 1.6 + max(0, push) * .3, .55, flow=(0, 1))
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


def closed_spline(P, n=6):
    P = np.array(P, float); m, out = len(P), []
    for i in range(m):
        a, b, c, d = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for t in np.arange(n) / n:
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out


def ears_detail(f, B):
    """耳朵里面：外缘留一圈毛边（外侧宽、内侧窄），里面是粉的，越往耳根越深；耳根一簇浅色的毛把接缝盖住。
    打光之后画。"""
    from scipy import ndimage as ndi
    for c, by, w, h, tilt, sg, tg in getattr(f, 'ears', []):
        m = f.mask(tg)
        if not m.any():
            continue
        inner = ndi.binary_erosion(m, iterations=2)
        inner &= np.roll(m, int(sg * 2), 1) & np.roll(m, int(sg * 1), 1)        # 外侧的毛边宽一格
        inner &= np.roll(m, 2, 0)                                                # 尖上多留一点
        inner &= f.Y <= by + 1
        rel = (by + 1 - f.Y) / max(1, h)                                         # 0 耳根 → 1 耳尖
        f.mat[inner] = f.R('pink')
        f.lv[inner] = np.where(rel > .55, 2, np.where(rel > .22, 1, 0))[inner]
        # 朝外的那道毛边受光亮一级，耳内靠外缘压一道影子
        rim = m & ~inner & (f.mat == f.R(B.get('ear_mat', 'fur')))
        f.add(inner & ~np.roll(inner, int(sg), 1) & (rel > .2), -1) if sg > 0 else None
        # 耳根的一簇毛：三撮，从耳根内侧斜着往上往外
        cx_, cy_ = int(round(c)), int(round(by))
        tuft = [(-sg * 3, 1), (-sg * 3, 0), (-sg * 2, -1), (-sg * 2, -2), (-sg * 1, 1), (-sg * 1, 0), (0, -1), (0, -2), (sg * 1, -3),
                (sg * 1, 1), (sg * 2, 0), (sg * 2, -1), (0, 1), (0, 0), (-sg * 2, 1), (-sg * 2, 0), (sg * 3, 1)]
        tm = B.get('ear_mat', 'fur')
        for dx, dy in tuft:
            x, y = cx_ + dx, cy_ + dy
            if m[y, x] or f.mat[y, x] >= 0:
                f.mat[y, x] = f.R(tm); f.lv[y, x] = 5 if dy < 0 else 4
        for k in range(3):                                               # 耳朵里面往外支出来的三根浅色长毛，压在粉色上
            x0 = cx_ - sg * (2 - k * 2)
            for j in range(3 + (k == 1)):
                x, y = x0 + sg * (j // 2), cy_ - 2 - j
                if inner[y, x]:
                    f.mat[y, x] = f.R('pale'); f.lv[y, x] = 4


def head(f, B, P):
    hx, hy, ha, hb = B['head']
    hz = 12
    f.ears = []
    for ex, ey, w, h, tilt, tg in B['ears']:
        # 耳朵坐在头顶两侧：耳根宽，压着头顶的弧线；外缘往外鼓一点，尖是钝的
        top = hb * math.sqrt(max(0, 1 - (ex / ha) ** 2))
        c, by = P(hx + ex, hy + top - 3.5)
        sg = -1 if ex < 0 else 1                                  # 外侧在哪边
        out = [(c + sg * w, by + 3), (c + sg * (w + .9), by - h * .45), (c + tilt + sg * 1.3, by - h + 1.4), (c + tilt, by - h),
               (c + tilt - sg * 1.4, by - h + 1.6), (c - sg * w * .8, by - h * .38), (c - sg * w, by + 3)]
        pts = closed_spline(out)
        f.poly(pts, 'fur', tg, hz + 3, bulge=3, flow=(0, -1))
        f.ears.append((c, by, w, h, tilt, sg, tg))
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
    """五官直接点格子，每个人一套（B['face']）：
    eye=(宽, 高)  lid 上眼皮盖不盖  pup 两个瞳孔各在眼眶里哪一格（斜视就是两边不一样）
    mouth: wide 咧到两腮的一道 / frown 往下撇的地包天 / w 小猫嘴   tusk 下牙多高   tongue 舌头尖"""
    cx = B['cx']
    F = B.get('face', {})
    hx, hy = B['head'][0], B['head'][1]
    X = lambda x: int(round(cx + hx + x)); Y = lambda y: int(round(FLOOR - hy - y))
    hm = f.mask('head', 'cheek', 'brow', 'jaw') & (f.Y < FLOOR - hy + B['head'][3] * .55)
    f.lv[hm] = np.maximum(f.lv[hm], 2)                              # 脸上不要大片死黑
    e = B['eyes']
    ew, eh = F.get('eye', (4, 3))
    lid = F.get('lid', True)
    pups = F.get('pup', ((0, 1), (2, 0)))
    ps = F.get('pupil', 2)
    skin = F.get('skin', 'fur')
    for i, ex in enumerate(e[:2]):
        x, y = X(ex), Y(e[2]) + 2
        f.px([(x + xx, y + yy) for xx in range(ew) for yy in range(eh)], 'bone', 2)
        if eh >= 3:                                              # 下沿两角收圆
            f.px([(x + xx, y + eh - 1) for xx in range(1, ew - 1)], 'bone', 1)
            f.px([(x, y + eh - 1), (x + ew - 1, y + eh - 1)], skin, 2)
        if not lid and eh >= 4:
            f.px([(x, y), (x + ew - 1, y)], skin, 2)
        px_, py_ = pups[i]
        f.px([(x + px_ + a, y + py_ + b) for a in range(ps) for b in range(2)], 'ink', 0)
        if lid:
            f.px([(x + xx, y - 2) for xx in range(0, ew)], skin, 3)    # 眼皮：盖下来一截，下沿压一道暗线
            f.px([(x + xx, y - 1) for xx in range(-1, ew + 1)], skin, 1)
            f.px([(x - 1, y), (x + ew, y)], skin, 2)
        else:
            f.px([(x + xx, y - 1) for xx in range(0, ew)], skin, 1)
    mz = B['muzzle']
    nx, ny = X(mz[0]), Y(mz[1] + mz[3] - 2.4)
    f.px([(nx - 1, ny), (nx, ny), (nx + 1, ny), (nx, ny + 1)], 'pink', 1)
    f.px([(nx - 1, ny)], 'pink', 2)
    my = ny + 3 + F.get('mouth_dy', 0)
    mw = F.get('mouth_w', int(mz[2]) - 1)
    kind = F.get('mouth', 'wide')
    for yy in range(ny + 2, my):
        f.px([(nx, yy)], 'ink', 2)
    if kind == 'wide':
        f.px([(nx + d, my + (0 if abs(d) == mw else 1)) for d in range(-mw, mw + 1)], 'ink', 1)
    elif kind == 'frown':
        f.px([(nx + d, my + (2 if abs(d) == mw else 1 if abs(d) >= mw - 2 else 0)) for d in range(-mw, mw + 1)], 'ink', 1)
    else:                                                        # w
        f.px([(nx - 3, my - 1), (nx - 2, my), (nx - 1, my), (nx, my - 1), (nx + 1, my), (nx + 2, my), (nx + 3, my - 1)], 'ink', 1)
        f.px([(nx - 1, my + 1), (nx, my + 1), (nx + 1, my + 1)], 'ink', 0)
    if F.get('tongue', True):
        ty = my + (2 if kind != 'w' else 2)
        f.px([(nx, ty), (nx + 1, ty), (nx, ty + 1), (nx + 1, ty + 1)], 'pink', 2)
        f.px([(nx + 1, ty + 1)], 'pink', 1)
    th = F.get('tusk', 2)
    if th:
        base = my + (1 if kind == 'frown' else 0)
        for sd in (-1, 1):
            d = sd * (mw + (1 if kind == 'wide' else -1))
            f.px([(nx + d, base - k) for k in range(th + 1)] + [(nx + d - sd, base - 1)], 'bone', 2)
            f.px([(nx + d, base + 1), (nx + d - sd, base)], 'ink', 1)
            f.px([(nx + d + sd, base - 1), (nx + d + sd, base), (nx + d, base - th - 1)], skin, 1)
    wl = F.get('whisker', (6, 3))
    for sd, x0, ln in ((-1, nx - mz[2] - 1, wl[0]), (1, nx + mz[2] + 1, wl[1])):   # 胡子
        if ln:
            f.line((x0, my - 2), (x0 + sd * ln, my - 3), 'pale', 4)
            f.line((x0, my + 1), (x0 + sd * ln, my + 2), 'pale', 4)
    for d in F.get('marks', (-3, 0, 3)):
        x, y = X(1 + d), Y(B['head'][3] - 2)
        f.px([(x, y), (x, y + 1)] + ([(x, y + 2)] if d == 0 else []), 'fur', 2)
    for bx, by in F.get('blush', ()):                               # 腮红
        x, y = X(bx), Y(by)
        f.px([(x, y), (x + 1, y), (x + 2, y)], 'pink', 2)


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
    x0, y0 = int(round(cx + hx + e[1])) - 1, int(round(FLOOR - hy - e[2])) + 0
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
    f.line((x0 + 7, y0 + 2), (ex, y0 + 2), 'metal', 1)                # 机盒挂在太阳穴，耳朵下面，不挡耳朵
    for yy in range(0, 5):
        for xx in range(0, 3):
            f.px([(ex + xx, y0 + yy)], 'metal', 2 if xx == 0 else 1)
    f.px([(ex + 1, y0 + 2)], 'tech', 3)


# ------------------------------------------------------------------ 三种体格
A = dict(  # 一、大猩猩架子：肩最宽，胳膊垂到膝盖，腿短，头陷在肩膀里
    cx=82,
    hip=(-13, 30), kn=(-18, 15), an=(-17, 6), far_hip=(12, 30), far_kn=(16, 15), far_an=(15, 6),
    leg_r=(11, 8.5, 6.5), foot=10,
    pelvis=(0, 32, 22, 12), belly=(1, 45, 24, 16), chest=(0, 64, 30, 18),
    neck=(2, 80, 12), trap=9, delt=12,
    sh=(-33, 70), el=(-41, 46), wr=(-37, 22), far_sh=(31, 70), far_el=(38, 47), far_wr=(35, 24),
    arm_r=(10.5, 9.5, 10.5, 8.5), hand=9,
    head=(3, 93, 18, 14.5), jaw=(1, -7, 16, 9), muzzle=(3, -6, 8, 6),
    ears=((-10, 0, 7, 13, -2, 'ear'), (11, 0, 6, 13, 2, 'ear2')), brow=(-12, 5, 14, 5, 2.6),
    cheeks=((-16, -7, 6, 7, 20, -1, -.6), (17, -7, 5, 6, -20, -2, .6)),
    eyes=(-11, 8, 7),
    face=dict(eye=(4, 3), lid=True, pup=((0, 1), (2, 0)), mouth='wide', tusk=2, tongue=True, whisker=(6, 3)),
    tail=dict(pts=((-8, 33), (-34, 31), (-55, 22), (-64, 11), (-71, 8), (-76, 13)), r=(5.5, 3.6), sway=3.),
)


def overalls(f, B, bib_top, bib_w, waist, mat='cloth'):
    """背带工装裤：胸前一块布，两条背带过肩。腿上是裤腿，脚踝以上收住。"""
    cx = B['cx']
    X, Y = f.X - cx, FLOOR - f.Y
    torso = f.mask('chest', 'belly', 'pelvis')
    legs = f.mask(*THIGH, *SHIN)
    bib = torso & (Y <= bib_top) & (np.abs(X - 1) <= bib_w + (bib_top - Y) * .12) & (Y > waist)
    low = torso & (Y <= waist)
    pants = legs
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
    # 裤腿上的东西都按「在这条腿上的位置」画（ta 顺着腿、td 横着腿），腿迈到哪跟到哪
    thigh, shin = c & f.mask(*THIGH), c & f.mask(*SHIN)
    cuff = shin & (f.ta > .76)
    f.recolor(cuff, 'cloth2')                                         # 卷起来的裤脚
    f.add(shin & (f.ta > .66) & (f.ta <= .76), -1)                      # 裤脚上面压出来的一道影子
    f.add(thigh & (f.ta > .80) & (f.ta < .90) & (f.td > -.35), -1)    # 膝盖前面堆的一道褶
    f.add(shin & (f.ta > .10) & (f.ta < .19) & (f.td < .5) & (f.td > -.6), -1)   # 膝弯下面一道
    f.add(shin & (f.ta > .30) & (f.ta < .38) & (f.td > .0), -1)       # 小腿前面松下来的一道
    drag = thigh & (np.abs(f.ta - .28 - .30 * f.td) < .05) & (f.td > -.5) & (f.td < .75)
    f.add(drag, -1)                                                   # 从裆斜着拉到大腿外侧的褶
    f.add(np.roll(drag, -1, 0) & thigh & ~drag & (f.td < .2), 1)     # 褶上沿受光的一线
    for hip, kn, sg in ((B['hip'], B['kn'], -1), (B['far_hip'], B['far_kn'], 1)):   # 裆下往两条大腿放射的短褶
        x0, y0 = cx + (B['hip'][0] + B['far_hip'][0]) / 2, FLOOR - B['hip'][1] + 9
        x1, y1 = cx + hip[0] + (kn[0] - hip[0]) * .45 - sg * 1, FLOOR - (hip[1] + (kn[1] - hip[1]) * .45) - 2
        f.line((x0 + sg * 2, y0), (x1, y1), 'cloth', 1, clip=c & ~cuff)
    for sx in (-bib_w + 1, bib_w - 1):                                # 背带扣换成金属的日字扣
        x, y = int(cx + sx + 1), int(FLOOR - bib_top + 1)
        f.px([(x - 1, y - 1), (x, y - 1), (x + 1, y - 1), (x + 2, y - 1), (x - 1, y + 2), (x, y + 2), (x + 1, y + 2), (x + 2, y + 2),
              (x - 1, y), (x - 1, y + 1), (x + 2, y), (x + 2, y + 1)], 'metal', 2)
        f.px([(x - 1, y - 1), (x, y - 1)], 'metal', 3)
    # 胸袋里插着一支笔和一张发货单
    x, y = int(cx - 3), int(FLOOR - bib_top + 5)
    f.px([(x, y - 3), (x, y - 2), (x, y - 1), (x, y)], 'pencil', 1); f.px([(x, y - 4)], 'pink', 1)
    f.px([(x + 3 + a, y - 2 + b) for a in range(4) for b in range(3)], 'bone', 2)
    f.px([(x + 4, y - 1), (x + 5, y - 1)], 'metal', 2)
    # 胸片右下角的工牌，会亮
    x, y = int(cx + 8), int(FLOOR - bib_top + 16)
    f.px([(x + a, y + b) for a in range(4) for b in range(3)], 'metal', 1)
    f.px([(x + 1, y + 1), (x + 2, y + 1)], 'tech', 3)
    # 近的那条腿膝盖上面的补丁
    nt = c & f.mask('leg')
    patch = nt & (f.ta > .52) & (f.ta < .78) & (f.td > -.45) & (f.td < .35)
    f.recolor(patch, 'cloth2')
    f.add(patch & ~(np.roll(patch, 1, 0) & np.roll(patch, -1, 0) & np.roll(patch, 1, 1) & np.roll(patch, -1, 1)) & ((f.X.astype(int) + f.Y.astype(int)) % 2 == 0), -2)   # 一圈线脚
    # 裤子外侧一道明线
    for mm, k in ((nt, 7), (c & f.mask('leg_shin') & ~cuff, 5)):
        f.add(mm & (f.td < -.52) & (f.td > -.74) & ((f.ta * k) % 1 < .6), 1)
    # 腰两侧的扣子
    for bx in (-17, 17):
        x, y = int(cx + bx), int(FLOOR - waist + 2)
        if c[y, x]:
            f.px([(x, y), (x, y + 3)], 'metal', 3)


B_ = dict(  # 二、高个驼背：最高，胳膊长到小腿，脖子往前探，下巴比脑门大
    cx=72,
    hip=(-10, 50), kn=(-13, 27), an=(-12, 7), far_hip=(9, 50), far_kn=(13, 27), far_an=(12, 7),
    leg_r=(9.5, 7.5, 6), foot=10,
    pelvis=(0, 52, 17, 11), belly=(1, 66, 18, 15), chest=(3, 86, 23, 16),
    neck=(8, 100, 10), trap=8, delt=10,
    sh=(-22, 92), el=(-29, 62), wr=(-25, 33), far_sh=(28, 90), far_el=(34, 62), far_wr=(31, 35),
    arm_r=(9, 8, 9.5, 7.5), hand=9,
    head=(13, 110, 13, 12), jaw=(1, -11, 13, 11), muzzle=(3, -11, 8, 8),
    ears=((-8, 0, 5, 10, -3, 'ear'), (8, 0, 4.5, 10, 3, 'ear2')), brow=(-10, 3, 12, 3, 3.0),
    cheeks=((-12, -13, 4, 5, 20, -1, -.6), (13, -13, 3.5, 4, -20, -2, .6)),
    eyes=(-7, 6, 3),
    face=dict(eye=(3, 2), lid=False, pup=((1, 0), (1, 0)), pupil=1, mouth='frown', mouth_w=8, mouth_dy=2, tusk=3, tongue=False, whisker=(7, 4), marks=()),
    apron=dict(n=6, top=(-12, 15), bot=(-19, 22), waist=64, hem=30),
    collar_dy=5, collar_w=2,
    tail=dict(pts=((-6, 52), (-26, 49), (-43, 36), (-50, 20), (-56, 9), (-63, 7), (-67, 12)), r=(4.2, 2.4), sway=3.5),
)

C_ = dict(  # 三、大力士：桶一样的胸和肚子，脖子一圈鬃毛，胳膊被肚子撑开放不下来
    cx=84,
    hip=(-14, 26), kn=(-17, 13), an=(-16, 6), far_hip=(14, 26), far_kn=(17, 13), far_an=(16, 6),
    leg_r=(12, 9, 7), foot=10,
    pelvis=(0, 30, 25, 12), belly=(1, 47, 30, 21), chest=(0, 69, 31, 18),
    neck=(1, 85, 13), trap=9, delt=12,
    sh=(-34, 73), el=(-45, 53), wr=(-45, 33), far_sh=(33, 73), far_el=(43, 54), far_wr=(43, 35),
    arm_r=(10.5, 9, 10, 8), hand=8.5,
    head=(2, 97, 19, 15.5), jaw=(0, -7, 17, 10), muzzle=(2, -6, 8, 6),
    ears=((-11, 0, 7.5, 13, -2, 'ear'), (12, 0, 6.5, 13, 2, 'ear2')), ear_mat='dark', brow=(-13, 6, 15, 6, 2.6),
    cheeks=((-18, -6, 6, 8, 20, -1, -.7), (19, -6, 5, 7, -20, -2, .7)),
    mane=((-14, 83, 9, 7, 25, 0, -.6), (15, 83, 8, 7, -25, -1, .6), (1, 79, 13, 7, 0, 1, 0)),
    eyes=(-13, 9, 6),
    face=dict(eye=(4, 4), lid=False, pup=((2, 2), (0, 0)), mouth='w', tusk=0, tongue=True, whisker=(5, 3), marks=(), skin='dark', blush=((-15, -2), (13, -2))),
    folds=(),
    tail=dict(pts=((-10, 31), (-40, 30), (-58, 23), (-66, 12), (-72, 7), (-78, 9), (-80, 16)), r=(6.4, 3.4), sway=3.),
)


def apron(f, B, top, w):
    """围裙：胸前一片上窄下宽的布，挂脖带，腰带，下摆是 body() 里那排褶。"""
    cx = B['cx']
    X, Y = f.X - cx, FLOOR - f.Y
    torso = f.mask('chest', 'belly', 'pelvis')
    waist = B['apron']['waist']
    half = w - (Y - waist) / max(1, top - waist) * 3.5
    bib = torso & (Y <= top) & (Y > waist) & (np.abs(X - 2) <= half)
    tie = (torso | f.mask('skirt')) & (np.abs(Y - waist) <= 1.3)
    strap = np.zeros_like(bib)
    for sx, tx in ((-w + 4.5, B['neck'][0] - B['neck'][2] + 1), (w - .5, B['neck'][0] + B['neck'][2])):
        t = np.clip((Y - top) / max(1, B['neck'][1] - 2 - top), 0, 1)
        strap |= f.mask('chest', 'trap', 'neck') & (Y > top) & (np.abs(X - (sx + (tx - sx) * t)) <= 1.3)
    f.paint(bib, 'cloth'); f.paint(tie | strap, 'cloth2')
    return bib, f.mask('skirt'), tie, waist


def apron_detail(f, B, bib, skirt, tie, waist, top):
    from scipy import ndimage as ndi
    cx = B['cx']
    c = f.mat == f.R('cloth')
    sk = skirt & c
    # 胸片滚一圈边
    f.recolor(bib & c & ~ndi.binary_erosion(bib | tie | skirt, iterations=1), 'cloth2')
    # 下摆滚边：每一列最底下两格，所以跟着褶一起一伏
    hemband = sk & ~np.roll(sk, -2, 0)
    f.recolor(hemband, 'cloth2')
    f.add(sk & np.roll(hemband, -1, 0) & ~hemband, -1)
    # 腰带下面收褶的一排小影子
    f.add(sk & (FLOOR - f.Y < waist - 1.3) & (FLOOR - f.Y > waist - 3.5) & ((f.X.astype(int) - int(cx)) % 4 == 0), -1)
    # 前面一只大口袋：上沿翻边，三边压线
    px0, py0 = int(cx - 7), int(FLOOR - waist + 7)
    pk = np.zeros_like(c); pk[py0:py0 + 11, px0:px0 + 17] = True
    pk[py0 + 10, px0] = pk[py0 + 10, px0 + 16] = False
    pk &= sk
    f.lv[pk] = np.clip(f.lv[pk], 3, 4)                                # 口袋是平平的一块，压在褶上
    f.add(pk & ~(np.roll(pk, -1, 0) & np.roll(pk, -1, 1) & np.roll(pk, 1, 1)), -2)
    f.add(pk & ~np.roll(pk, 1, 0), 1)
    f.add(pk & np.roll(pk & ~np.roll(pk, 1, 0), 1, 0), -1)
    # 口袋里：一只奶瓶（瓶身、刻度、奶嘴）和搭出来的一角抹布
    bx, by = px0 + 11, py0 - 6
    f.px([(bx + a, by + b) for a in range(4) for b in range(2, 7)], 'bone', 2)
    f.px([(bx + 3, by + b) for b in range(2, 7)], 'bone', 1)
    f.px([(bx, by + 3), (bx + 1, by + 3), (bx, by + 5), (bx + 1, by + 5)], 'bone', 0)
    f.px([(bx, by + 1), (bx + 1, by + 1), (bx + 2, by + 1), (bx + 3, by + 1)], 'cloth2', 2)
    f.px([(bx + 1, by - 1), (bx + 2, by - 1), (bx + 1, by), (bx + 2, by)], 'pink', 2); f.px([(bx + 2, by)], 'pink', 1)
    rx, ry = px0 + 2, py0
    f.px([(rx + a, ry + b) for a in range(5) for b in range(0, 4) if a + b < 6], 'tech', 2)
    f.px([(rx + a, ry + 1) for a in range(0, 5, 2)], 'tech', 3)
    # 胸口一只爪印
    x, y = int(cx + 1), int(FLOOR - top + 8)
    f.px([(x + a, y + b) for a in range(0, 4) for b in range(3, 6)] + [(x - 1, y + 4), (x + 4, y + 4)]
         + [(x - 2, y + 1), (x - 2, y + 2), (x, y - 1), (x, y), (x + 3, y - 1), (x + 3, y), (x + 5, y + 1), (x + 5, y + 2)], 'cloth2', 3)
    # 腰带在近的那一侧打的蝴蝶结，垂下两条
    x, y = int(cx + B['apron']['top'][0] - 3), int(FLOOR - waist)
    f.px([(x - 3, y - 2), (x - 2, y - 2), (x - 3, y - 1), (x - 2, y - 1), (x - 1, y - 1), (x - 3, y), (x - 2, y), (x - 1, y),
          (x + 1, y - 1), (x + 2, y - 2), (x + 2, y - 1), (x + 3, y - 2), (x + 1, y), (x + 2, y), (x + 3, y - 1), (x + 3, y)], 'cloth2', 3)
    f.px([(x, y - 1), (x, y)], 'cloth2', 1)
    f.px([(x - 1, y + 1), (x - 1, y + 2), (x - 2, y + 3), (x - 2, y + 4), (x - 2, y + 5), (x + 1, y + 1), (x + 1, y + 2), (x + 1, y + 3), (x + 2, y + 4)], 'cloth2', 2)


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
    m = (f.mask('pelvis', 'belly') & (Y < top)) | f.mask(*THIGH)
    f.paint(m, 'cloth3')
    return m


def finish(f, B, devices=True, tuft_tags=('arm', 'forearm', 'far_arm', 'cheek', 'jaw', 'belly', 'trap', 'mane', 'tail')):
    fingers(f)
    ears_detail(f, B)
    f.tufts(tuft_tags, seed=3)
    face(f, B); collar(f, B, devices); scouter(f, B, devices)
    return f


def variant_a(B=None, coat='橘'):
    B = B or A
    f = Fig(FW, FH)
    palette(f, coat, (.56, .075, 225))
    body(f, B)
    m, bib, strap = overalls(f, B, 66, 13, 40)
    f.light(tooth=(4, .13), fur=('fur', 'pale', 'dark'), seed=1)
    stripes(f, ('tail',), n=6)
    overalls_detail(f, B, m, bib, strap, 66, 13, 40)
    finish(f, B)
    return f


def variant_b(B=None, coat='灰蓝'):
    B = B or B_
    f = Fig(FW, FH)
    palette(f, coat, (.84, .11, 92), (.62, .10, 25), cloth_cool=55)
    cx = B['cx']
    body(f, B)
    top = 90
    hx = cx + B['head'][0]
    f.paint(f.mask('head', 'brow') & (np.abs(f.X - hx - 2.5) < 2.2), 'pale')          # 脑门到鼻梁一道白
    bib, skirt, tie, waist = apron(f, B, top, 12)
    f.light(tooth=(4, .13), fur=('fur', 'pale', 'dark'), seed=2)
    apron_detail(f, B, bib, skirt, tie, waist, top)
    stripes(f, ('tail',), n=5)
    return finish(f, B)


def variant_c(B=None, coat='奶咖'):
    B = B or C_
    f = Fig(FW, FH)
    palette(f, coat, (.60, .12, 22), (.90, .03, 90))
    f.ramp('cloth3', fur_ramp(.46, .05, 255))
    body(f, B)
    f.paint(f.mask('ear', 'ear2', 'hand', 'hand_f', 'hand_th', 'far_hand', 'far_hand_f', 'far_hand_th', 'tail',
                   'leg_foot', 'leg_toe', 'far_leg_foot', 'far_leg_toe'), 'dark')          # 重点色：耳朵、手脚、尾巴是深的
    hx, hy = B['cx'] + B['head'][0], FLOOR - B['head'][1]
    f.paint(f.mask('head', 'brow', 'jaw', 'cheek') & (((f.X - hx - 1.5) / 15) ** 2 + ((f.Y - hy - 2) / 10) ** 2 < 1), 'dark')   # 脸中间一块深色面罩
    tshirt(f, B, 46, 62); shorts(f, B, 33, 14)
    f.light(tooth=(4, .13), fur=('fur', 'pale', 'dark'), seed=4)
    cx = B['cx']; c = f.mat == f.R('cloth')
    # 短袖上不画褶：作者 12-25 看了说「这个褶皱细节不如不加，还是去掉吧」
    c3 = f.mat == f.R('cloth3')
    f.line((cx + 1, FLOOR - 31), (cx + 1, FLOOR - 20), 'cloth3', 1, clip=c3)
    th = c3 & f.mask(*THIGH)
    f.recolor(th & (f.ta > .84), 'cloth2')                             # 裤脚一道白边，跟着大腿
    f.recolor((c3 & f.mask('leg') & (f.td < -.45) & (f.td > -.72)) | (c3 & f.mask('pelvis', 'belly') & (f.X < cx - 17) & (f.X > cx - 21)), 'cloth2')   # 外侧的白条
    f.add(th & (f.ta > .74) & (f.ta <= .84), -1)
    x, y = int(cx + 1), int(FLOOR - 32)                                  # 抽绳：打了结垂下来两根
    f.px([(x - 1, y), (x + 1, y), (x - 2, y + 1), (x + 2, y + 1), (x - 2, y + 2), (x + 2, y + 2), (x - 2, y + 3), (x + 3, y + 3)], 'bone', 2)
    f.px([(x, y)], 'bone', 1)
    # 胸口印的大号鱼骨头，被撑得有点裂
    x, y = int(cx - 9), int(FLOOR - 63)
    pr = [(x + a, y + 3) for a in range(3, 17)]
    for a in (5, 8, 11, 14):
        pr += [(x + a, y + 1), (x + a, y + 2), (x + a, y + 4), (x + a, y + 5)]
    pr += [(x + 17, y + 2), (x + 18, y + 1), (x + 18, y + 2), (x + 18, y + 3), (x + 18, y + 4), (x + 18, y + 5), (x + 17, y + 4), (x + 19, y + 2), (x + 19, y + 3), (x + 19, y + 4), (x + 20, y + 3)]
    pr += [(x + 2, y + 2), (x + 1, y + 1), (x, y), (x + 2, y + 4), (x + 1, y + 5), (x, y + 6), (x, y + 1), (x, y + 5)]
    pr = [q for q in pr if c[q[1], q[0]] and (q[0] * 3 + q[1] * 5) % 11 != 0]
    f.px(pr, 'cloth2', 4)
    f.px([(x + 18, y + 2)], 'cloth', 2)
    return finish(f, B, devices=False)


VARIANTS = (('一、大猩猩架子', '肩最宽，胳膊垂到膝盖，腿短，头陷在肩膀里。工装背带裤', variant_a),
            ('二、高个驼背', '最高，探着脖子，胳膊长到小腿，下巴比脑门大。围裙', variant_b),
            ('三、大力士', '桶一样的胸和肚子，一圈鬃毛，胳膊放不下来。小一号的短袖；不戴项圈和目镜的那种人', variant_c))


def hero_frame():
    im = Image.open(os.path.join(ROOT, 'art', 'characters', 'hero', 'hero_small.png')).convert('RGBA')
    fr = im.crop((0, 0, 75, 72))
    bb = fr.getbbox()
    return fr.crop(bb)


# ------------------------------------------------------------------ 走路
WALK_N, STRIDE = 8, 6          # 8 帧，100 毫秒一帧；着地的脚每帧往后 3 格，所以每秒走 30 格，脚不滑


def _ik(hip, an, l1, l2):
    """两节腿：知道胯和脚踝，求膝盖。膝盖朝前（+x）弯。"""
    dx, dy = an[0] - hip[0], an[1] - hip[1]
    d = min(math.hypot(dx, dy), l1 + l2 - .01)
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0, l1 * l1 - a * a))
    ux, uy = dx / (math.hypot(dx, dy) or 1), dy / (math.hypot(dx, dy) or 1)
    return (hip[0] + ux * a + (-uy) * h * (1 if -uy * 1 >= 0 else -1), hip[1] + uy * a + ux * h * (1 if -uy >= 0 else -1))


def walk_pose(B0, i):
    """第 i 帧的骨架。又重又慢：脚抬得低，落地时整个人沉一格，胳膊跟腿反着甩，头晚一拍点一下。
    返回 (骨架, 这一帧整个人往下沉几格)。"""
    B = dict(B0)
    p = i / WALK_N
    bob = 1 if i % 4 == 0 else 0
    for hip, kn, an, ph in (('hip', 'kn', 'an', p), ('far_hip', 'far_kn', 'far_an', (p + .5) % 1)):
        h0, k0, a0 = B0[hip], B0[kn], B0[an]
        l1, l2 = math.dist(h0, k0), math.dist(k0, a0)
        if ph < .5:
            x, lift = STRIDE * (1 - 4 * ph), 0
        else:
            u = (ph - .5) * 2
            x, lift = STRIDE * (-1 + 2 * u), 3.2 * math.sin(math.pi * u)
        an_ = (a0[0] + x, a0[1] + lift + bob)
        B[an] = an_
        B[kn] = _ik(h0, an_, l1 + .6, l2 + .6)
    B['leg_dx'] = (B['an'][0] - B0['an'][0], B['far_an'][0] - B0['far_an'][0])
    c = math.cos(2 * math.pi * p)
    for sh, el, wr, sg in (('sh', 'el', 'wr', -1), ('far_sh', 'far_el', 'far_wr', 1)):
        B[el] = (B0[el][0] + sg * 2 * c, B0[el][1])
        B[wr] = (B0[wr][0] + sg * 5 * c, B0[wr][1] + abs(c) * 1.2)
        B[sh] = (B0[sh][0], B0[sh][1] + (1 if sg * c > .5 else 0))
    hd = list(B0['head']); hd[1] -= 1 if i % 4 == 1 else 0
    B['head'] = tuple(hd)
    if B0.get('tail'):
        B['tail_p'] = p
    return B, bob


def walk_frames(fn, B0):
    global FLOOR
    out = []
    for i in range(WALK_N):
        B, bob = walk_pose(B0, i)
        FLOOR = 134 + bob
        try:
            out.append(fn(B).rgba())
        finally:
            FLOOR = 134
    return out


def walks():
    os.makedirs(OUT, exist_ok=True)
    BG, GR, TK = (226, 214, 190, 255), (176, 158, 150, 255), (156, 138, 134, 255)
    K = 4
    allf = []
    for n, (fn, B0, name) in enumerate(((variant_a, A, '走路1_大猩猩架子'), (variant_b, B_, '走路2_高个驼背'), (variant_c, C_, '走路3_大力士'))):
        fr = walk_frames(fn, B0)
        allf.append(fr)
        sh = Image.new('RGBA', (FW * WALK_N, FH))
        for i, g in enumerate(fr):
            sh.alpha_composite(g, (i * FW, 0))
        sh.save(os.path.join(OUT, name + '.png'))
    W, H = FW * 3 + 8, FH + 4
    gif = []
    for i in range(WALK_N):
        im = Image.new('RGBA', (W, H), BG)
        d = ImageDraw.Draw(im)
        d.rectangle((0, FLOOR, W, H), fill=GR)
        for x in range(-24, W + 24, 24):                              # 地上的砖缝跟着往后走，看脚滑不滑
            xx = x - (i * STRIDE // 2) % 24
            d.line((xx, FLOOR + 2, xx, H), fill=TK)
        for n in range(3):
            im.alpha_composite(allf[n][i], (4 + n * FW, 0))
        gif.append(im.convert('RGB').resize((W * K, H * K), Image.NEAREST))
    gif[0].save(os.path.join(OUT, '走路_三个人_4倍.gif'), save_all=True, append_images=gif[1:], duration=100, loop=0)
    strip = Image.new('RGB', (W * 2 * 4, H * 2 * 2))
    for i in range(WALK_N):
        strip.paste(gif[i].resize((W * 2, H * 2), Image.NEAREST), ((i % 4) * W * 2, (i // 4) * H * 2))
    strip.save('/tmp/walk_strip.png')


def faces20():
    for i, (fn, B) in enumerate(((variant_a, A), (variant_b, B_), (variant_c, C_))):
        g = fn().rgba()
        hx, hy = B['cx'] + B['head'][0], FLOOR - B['head'][1]
        bg = Image.new('RGBA', g.size, (226, 214, 190, 255)); bg.alpha_composite(g)
        bg.crop((int(hx) - 22, int(hy) - 20, int(hx) + 24, int(hy) + 22)).resize((46 * 16, 42 * 16), Image.NEAREST).save('/tmp/face%d.png' % (i + 1))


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
    if 'faces' in sys.argv:
        faces20()
    elif 'walk' in sys.argv:
        walks()
    else:
        sheet()
