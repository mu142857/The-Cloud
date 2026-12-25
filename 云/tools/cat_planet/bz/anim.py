"""17 包装线 · 会动的部分（背景动画的样片，没接进游戏）。

    python3 anim.py             出静态图、分层、动图到 art/cat_planet/bz/

一拍 3 秒，按 12 分之一秒记拍子（f = 0..36），实际出 24 帧/秒（每拍 72 帧）：
    0–8    带子往前走一格（下层一格 46，上层一格 30），同时小窝顺滑道滑到漏斗边
    8–11   小窝一颠，宝宝被抛起来（拉长），啪地坐在漏斗口上（压扁），弹两下
    15–20  陷到腮帮子卡住，脸鼓出来晃；漏斗又挤它两下
    20–22  往上一拱蓄力，「啵」地整只吞下去；漏斗嘴被撑出一个鼓包往下走
    23–24  从嘴底下挤出来，又细又长，脸一直看得见
    24–34  落到筒底压成一摊，带着胶囊一颠；弹起来耳朵蹿出筒口，再缩回去抖几下
    10–33  旁边那只：软垫猫爪把耳朵按进去 → 抬起来耳朵又弹出来 → 再按一次
    12–20  上层：值班员在胶囊进上膛口之前拍两下
六个宝宝轮着来，六拍（432 帧）正好循环。
"""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene as S
from scene import *

CYC = 36                               # 一拍多少个 1/12 秒
SUB = 2                                # 每个 1/12 秒出几帧（24 帧/秒）
HR = 16                                # 没盖子的胶囊小图上面留多少格给蹿出来的头
ORDER = [2, 3, 0, 8, 5, 9]            # 轮着来的六个宝宝（白、黑、橘、紫、暹罗、金）
K = len(ORDER)
BK, FR = B.make_shell(False, False, None)
BABY = {i: B.make_baby(B.BABIES[i]) for i in ORDER}
SEALED = {i: B.capsule(i, seal=True, tag=True) for i in ORDER}
TAGS = [B.make_tag(k) for k in range(3)]
EMPTY_OPEN = None


def blit(img, spr, x, y, clip=None):
    """把 RGBA 小图贴到 RGB 大图上；clip = (x0, y0, x1, y1)，右下不含。"""
    h, w = spr.shape[:2]
    cx0, cy0, cx1, cy1 = clip or (0, 0, W, H)
    x0, y0 = max(cx0, x, 0), max(cy0, y, 0); x1, y1 = min(cx1, x + w, W), min(cy1, y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    sp = spr[y0 - y:y1 - y, x0 - x:x1 - x].astype(float)
    al = sp[..., 3:4] / 255.
    dst = img[y0:y1, x0:x1].astype(float)
    img[y0:y1, x0:x1] = np.clip(dst * (1 - al) + sp[..., :3] * al, 0, 255).round().astype(np.uint8)


def fill(img, x0, y0, x1, y1, rgb):
    """含两头的实心小块。"""
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    if x1 >= x0 and y1 >= y0:
        img[y0:int(y1) + 1, x0:int(x1) + 1] = rgb


def squish(spr, sx, sy):
    """最近邻拉伸（挤扁、拉长用），不出半透明的边。"""
    h, w = spr.shape[:2]
    nw, nh = max(1, int(round(w * sx))), max(1, int(round(h * sy)))
    return np.array(Image.fromarray(spr).resize((nw, nh), Image.NEAREST))


def jelly(col, sx, sy, lag=None, dx=0):
    """整只拉长压扁以后，耳朵和脸晚半拍：
    lag = 半拍以前的 sy（比现在大，耳朵就还翘在上头；比现在小，耳朵就还压着）；dx = 头和耳朵往旁边甩几格。
    col 最上面 6 行是耳朵、往下 12 行是头。底不动，返回的小图可能比 col 高。"""
    out = squish(col, sx, sy)
    if lag is None and not dx:
        return out
    n_ear = max(2, int(round(6 * sy))); n_head = max(4, int(round(12 * sy)))
    e = int(round(max(-3., min(4., ((lag if lag is not None else sy) - sy) * 14))))
    ears, rest = out[:n_ear], out[n_ear:].copy()
    if e > 0:
        ears = squish(ears, 1, (n_ear + e) / float(n_ear))
    elif e < 0:
        ears = ears[:max(1, n_ear + e)] if n_ear + e >= 2 else ears[:2]
    if dx:
        ears = np.roll(ears, dx, 1); rest[:n_head] = np.roll(rest[:n_head], dx, 1)
        if dx > 0:
            ears[:, :dx] = 0; rest[:n_head, :dx] = 0
        else:
            ears[:, dx:] = 0; rest[:n_head, dx:] = 0
    return np.concatenate([ears, rest])


def body(i):
    """宝宝有东西的那 26 行（耳朵尖到襁褓底）。"""
    return BABY[i][6:32]


def open_capsule(i, off=0, sy=1., sx=1., drop=None, cliptop=0, lag=None, dx=0):
    """没盖子的胶囊（22×(36+HR)）。
    i = 宝宝（None = 空的）；off = 往上顶了几格（负数，-6 是耳朵露在筒口外）；
    sy、sx = 拉长压扁，底不动；
    drop = 还悬在筒底上面几格（从漏斗嘴里挤出来的时候用，这时不接长襁褓）；cliptop = 这一行以上不画（被漏斗嘴挡着）。"""
    hh = B.CH + HR
    out = np.zeros((hh, 22, 4), np.uint8)
    out[HR:] = BK
    if i is not None:
        b = BABY[i]
        col = b[6:32] if drop is not None else np.concatenate([b[6:32]] + [b[31:32]] * (-off))
        if abs(sy - 1) > 1e-3 or abs(sx - 1) > 1e-3 or lag is not None or dx:
            col = jelly(col, min(sx, 1.), sy, lag, dx)
        bot = HR + 32 - int(round(drop or 0))
        top = bot - col.shape[0]
        lay = np.zeros((hh, 22, 4), np.uint8)
        t0 = max(0, top, cliptop)
        x0 = (22 - col.shape[1]) // 2
        if bot > t0:
            lay[t0:bot, x0:x0 + col.shape[1]] = col[t0 - top:bot - top]
        out = B.over(out, lay)
    fr = FR.copy(); fr[:5] = 0
    front = np.zeros((hh, 22, 4), np.uint8); front[HR:] = fr
    return B.over(out, front)


def blob(img, cx, cy, rx, ry, cols):
    """一坨：硬边的椭圆，左上亮、右下暗。cols = (亮, 中, 暗)。"""
    if rx <= 0 or ry <= 0:
        return
    d = ((XC - cx) / rx) ** 2 + ((YC - cy) / ry) ** 2
    m = d <= 1
    img[m] = cols[1]
    img[m & (((XC - cx + rx * .45) / rx) ** 2 + ((YC - cy + ry * .4) / ry) ** 2 <= .22)] = cols[0]
    img[m & (((XC - cx - rx * .2) / rx) ** 2 + ((YC - cy - ry * .25) / ry) ** 2 > .95)] = cols[2]


def spring(t, amp, freq, damp):
    """t ≥ 0（单位 1/12 秒）：从 amp 开始来回弹着衰减到 0。"""
    return amp * math.exp(-damp * t) * math.cos(freq * t) if t >= 0 else 0.


T_SIT, T_G1, T_SLAM, T_OUT, T_LAND = 11., 15., 20., 22.2, 25.2   # 坐下、咽第一口、整只吞下去、从嘴里挤出来、落到筒底


def sunk(ff):
    """宝宝在漏斗口上已经陷下去几格：先陷到腮帮子卡住，蓄一下（往上拱 3 格），再整只吞下去。"""
    d = 12 * ease((ff - T_G1) / 1.6)
    d -= 3 * math.sin(min(1., max(0., (ff - T_SLAM) / 1.)) * math.pi / 2) if ff < T_SLAM + 1 else 3
    d += 22 * ease((ff - T_SLAM - 1) / .7) ** 2
    return d


def ease(p):
    p = min(1., max(0., p))
    return p * p * (3 - 2 * p)


def draw_frame(base, over_rgba, top_rgba, n):
    """n = 第几帧（0..K*CYC*SUB-1）。"""
    img = base.copy()
    c, sub = divmod(n, CYC * SUB)
    ff = sub / float(SUB); f = int(ff)
    mv = ease(ff / 8.) if ff < 8 else 1.                          # 这一拍的带子走了多少
    fx = S.FX; cx = fx + 11
    top, neck = T1 - 82, T1 - 52
    rim = top - 3

    # ---- 带子上的铆钉
    for (x0, x1, y, pitch, sp) in [(T1X[0], T1X[1], T1, S.PITCH1, 23), (T3X[0], T3X[1], T3, S.PITCH3, 10)]:
        o = int(round(pitch * mv)) % sp
        for x in range(x0 + 4 + o, x1 - 3, sp):
            fill(img, x, y + 3, x + 1, y + 4, tuple(MET[2])); fill(img, x, y + 3, x, y + 3, tuple(MET[4]))

    # ---- 值班员往下看的那只手（身子是后面那层的占位图，这里只画会动的几根指头）
    pat = 0 if f in (12, 13, 14, 18, 19, 20) else -3 if 8 <= f <= 24 else -5
    G = np.array([(46, 54, 71), (68, 78, 100), (93, 104, 125), (120, 131, 151)], np.uint8)

    # ---- 上层：封好的胶囊，从罩子里出来，拍一下，进上膛口
    for j in range(4):
        x = 574 + S.PITCH3 * (j - 1 + mv)
        i = ORDER[(c - j - 3) % K]
        blit(img, SEALED[i], int(round(x)), T3 - B.CH, clip=(0, 0, 690, H))
        blit(img, TAGS[(c - j) % 3], int(round(x)) + 19, T3 - B.CH + 9, clip=(0, 0, 690, H))

    # ---- 下层：0 空的，1 漏斗底下，2 按耳朵，3.. 往黑箱走
    wob = spring(ff - 8, .07, 2.4, .55) if ff >= 8 else 0.          # 带子一停，所有人都晃一下
    for j in range(8):
        x = int(round(fx + S.PITCH1 * (j - 2 + mv)))
        i = ORDER[(c - j) % K]
        y = T1 - B.CH - HR
        if j == 0:
            blit(img, open_capsule(None), x, y)
        elif j == 1:
            hop = 1 if T_LAND <= ff < T_LAND + .5 else -1 if T_LAND + .5 <= ff < T_LAND + 1 else 0
            if ff < T_OUT:
                blit(img, open_capsule(None), x, y)
            elif ff < T_LAND:                                        # 从嘴里挤出来：又细又长，脚先到底
                p = (ff - T_OUT) / (T_LAND - T_OUT)
                q = .55 * ease(p / .4) + .45 * ease((p - .5) / .35)            # 挤两下：先出来半截，顿一下，再出来
                blit(img, open_capsule(i, sy=1.5 + .12 * math.sin(p * 9), sx=.62 + .06 * math.sin(p * 9 + 2), drop=33 * (1 - q), cliptop=HR - 1), x, y)
            else:                                                    # 落到底压成一摊，再弹起来（耳朵蹿出筒口），抖几下
                tl = ff - T_LAND
                blit(img, open_capsule(i, -6, sy=1 + spring(tl, -.52, 1.9, .30), lag=1 + spring(tl - .8, -.52, 1.9, .30) if tl > .8 else None,
                                       dx=int(round(spring(tl - .5, 1.6, 3.3, .28))) if tl > .5 else 0), x, y + hop)
        elif j == 2:
            off = -6; sy = 1.; lag2 = None; dx2 = 0
            if ff < 8:
                tl = ff + CYC - T_LAND
                sy = 1 + spring(tl, -.52, 1.9, .30); lag2 = 1 + spring(tl - .8, -.52, 1.9, .30); dx2 = int(round(spring(tl - .5, 1.6, 3.3, .28)))
            if f >= 10:
                off = {10: -4, 11: -2, 22: -2, 23: -4, 24: -4, 25: -2}.get(f, 0)
                if 12 <= ff < 19 or ff >= 26:
                    sy = 1 + spring(ff - (12 if ff < 19 else 26), -.10, 2.4, .5)
            blit(img, open_capsule(i, off, sy=sy, lag=lag2, dx=dx2), x, y)
        else:
            blit(img, open_capsule(i, 0, sy=1 + wob * (1 if j % 2 else -1)), x, y)

    # ---- 漏斗上的那个（漏斗在它前面，只看得见口沿以上的部分）
    who = ORDER[(c - 1) % K]
    nb = body(who)
    if 8 <= ff < T_SLAM + 1.9:
        if ff < T_SIT:                                               # 被小窝颠起来，在空中拉长
            p = (ff - 8) / 3.
            bcx = 44 + 11 + (cx - 55) * p; bot = rim + 2 - 26 * math.sin(p * math.pi) - 6 * (1 - p)
            sy = 1.16 - .1 * abs(p - .5); sx = .9
        else:
            bcx = cx
            sq = spring(ff - T_SIT, -.36, 2.3, .5)                   # 啪地坐下，压扁弹两下
            if T_G1 <= ff < T_G1 + 1.6:
                sq += .14 * math.sin((ff - T_G1) / 1.6 * math.pi)
            sq += spring(ff - T_G1 - 1.6, -.22, 2.8, .45)            # 卡住：腮帮子鼓出来晃
            if T_G1 + 1.6 <= ff < T_SLAM:                            # 漏斗又挤了它两下
                sq -= .10 * max(0., math.sin((ff - T_G1 - 1.6) / (T_SLAM - T_G1 - 1.6) * 2 * math.pi * 1.0)) 
            if T_SLAM <= ff < T_SLAM + 1:
                sq += .22 * (ff - T_SLAM)                            # 蓄力：往上拱、拉长
            if ff >= T_SLAM + 1:
                sq = .3
            sy = 1 + sq; sx = 1 - sq * .85
            bcx += round(1.2 * math.sin((ff - T_G1 - 1.6) * 3.2)) if T_G1 + 1.6 <= ff < T_SLAM else 0
            bot = rim + 2 + sunk(ff)
        lagv = None; dxs = 0
        if ff >= T_SIT + .7:
            lagv = 1 + spring(ff - .7 - T_SIT, -.36, 2.3, .5) + spring(ff - .7 - T_G1 - 1.6, -.22, 2.8, .45)
        s2 = jelly(nb, sx, sy, lagv, dxs)
        blit(img, s2, int(round(bcx - s2.shape[1] / 2.)), int(round(bot - s2.shape[0])), clip=(0, 0, W, rim))
    if T_SLAM + 1.5 <= ff < T_SLAM + 2.7:                            # 「啵」地进去，口沿上溅两下
        k = int((ff - T_SLAM - 1.5) * 3)
        for sgn in (-1, 1):
            fill(img, cx + sgn * (5 + k * 2), rim - 3 - k, cx + sgn * (5 + k * 2), rim - 2 - k, tuple(CRM[6]))
            fill(img, cx + sgn * (10 + k * 2), rim - 2, cx + sgn * (10 + k * 2), rim - 2, tuple(CRM[6]))

    # ---- 前面那一层：漏斗、机架、黑箱、罩子、帘子
    blit(img, over_rgba, 0, 0)

    # ---- 漏斗嘴被撑圆：一个鼓包顺着嘴往下走，到嘴底「啵」地吐出去
    t = ff - T_SLAM - 1.5
    if 0 <= t < T_OUT - T_SLAM - 1.5 + .4:
        p = min(1., t / (T_OUT - T_SLAM - 1.5))
        by = neck + 1 + 10 * p
        blob(img, cx, by, 10.5 - 1.5 * p, 6.5 - 1.5 * p, (tuple(CRM[6]), tuple(CRM[5]), tuple(CRM[3])))
        fill(img, cx - 8, neck + 12, cx + 8, neck + 14, tuple(YEL[3]))
    if T_OUT <= ff < T_OUT + .5:                                     # 嘴口往外翻一下
        fill(img, cx - 10, neck + 12, cx + 10, neck + 15, tuple(YEL[4]))

    # ---- 小窝：顺滑道滑下来，一歪，再退回去
    if ff < 8:
        u = -.45 + 1.13 * ease(ff / 8.)
    elif ff < 14:
        u = .68
    elif ff < 30:
        u = .68 - 1.13 * ease((ff - 14) / 16.)
    else:
        u = -.45
    ncx = u * (cx - 24); nyb = (top - 30) + (26 * u) - 3
    nx, ny = int(round(ncx - 14)), int(round(nyb - 11))
    tilt = int(round(spring(ff - 8, -4, 2.2, .6))) if ff >= 8 else 0     # 往上一颠，再落回去晃两下
    NEST = ramp((.56, .07, 40), (.67, .08, 55), (.77, .08, 68), (.86, .065, 80))
    if ff < 8:                                                    # 窝里的宝宝只露个头
        blit(img, BABY[who][4:24], nx + 3, ny - 15, clip=(0, 0, W, ny + 2))
    nest = np.zeros((14, 28, 4), np.uint8)
    for yy in range(12):
        ins = 3 if yy in (0, 11) else 1 if yy in (1, 10) else 0
        lv = 3 if yy < 4 else 2 if yy < 10 else 0
        nest[yy, ins:28 - ins, :3] = NEST[lv]; nest[yy, ins:28 - ins, 3] = 255
    nest[1, 4:14, :3] = (NEST[3].astype(int) + 10).clip(0, 255)
    for k in range(4, 25, 5):
        nest[7, k, :3] = NEST[0]
    ny += tilt
    blit(img, nest, nx, ny)
    if ff < 8:
        for dx in (5, 19):
            fill(img, nx + dx, ny - 1, nx + dx + 3, ny, tuple(S.SKIN[3])); fill(img, nx + dx, ny + 1, nx + dx + 3, ny + 1, tuple(S.SKIN[1]))

    # ---- 按耳朵的软垫猫爪
    px0 = fx + S.PITCH1
    dy = {10: 2, 11: 4, 19: 4, 20: 2, 21: 0, 22: 0, 23: 0, 24: 0, 25: 3, 31: 4, 32: 2}.get(f, 6 if 12 <= f <= 30 else 0)
    py = T1 - B.CH - 7 + dy
    fill(img, px0 + 9, T1 - 120, px0 + 12, py - 1, tuple(MET[3])); fill(img, px0 + 9, T1 - 120, px0 + 9, py - 1, tuple(MET[5])); fill(img, px0 + 12, T1 - 120, px0 + 12, py - 1, tuple(MET[2]))
    fill(img, px0 + 4, py, px0 + 17, py + 6, tuple(CRM[5])); fill(img, px0 + 3, py + 1, px0 + 18, py + 5, tuple(CRM[5]))
    fill(img, px0 + 4, py, px0 + 17, py, tuple(CRM[6])); fill(img, px0 + 5, py + 6, px0 + 16, py + 6, tuple(CRM[3]))
    fill(img, px0 + 17, py + 1, px0 + 18, py + 5, tuple(CRM[4]))
    for dx in (5, 9, 13):
        fill(img, px0 + dx, py + 1, px0 + dx + 2, py + 2, PINK)
    fill(img, px0 + 7, py + 4, px0 + 13, py + 5, PINK)

    # ---- 值班员的手：拍下去的那几帧，指头搭到筒盖前面来
    if pat == 0:
        hx, hy = 635, 144
        fill(img, hx, hy, hx + 12, hy + 3, tuple(G[2])); fill(img, hx, hy + 3, hx + 12, hy + 3, tuple(G[1]))
        for (p0, p1, ln) in [(0, 2, 5), (4, 6, 6), (8, 10, 6), (12, 12, 5)]:
            fill(img, hx + p0, hy + 4, hx + p1, hy + ln, tuple(G[2]))
        for x in (hx + 3, hx + 7, hx + 11):
            fill(img, x, hy + 2, x, hy + 6, tuple(G[1]))

    # ---- 黑箱：小灯、表针、烟囱冒汽
    x0, y0, x1, y1 = S.BOX
    for k in range(5):
        on = (n // (4 * SUB) + k * 2) % 5 < 2
        fill(img, x0 + 46 + k * 9, y0 + 36, x0 + 49 + k * 9, y0 + 38, CYAN if on else tuple(DARK[2]))
    a = math.radians(-150 + 60 * (1 + math.sin(ff * 2 * math.pi / CYC + 1)) + (8 if f in (8, 9) else 0))
    gx, gy = x0 + 100, y0 + 124
    for r_ in (1, 2.5, 4, 5.5):
        fill(img, gx + r_ * math.cos(a), gy + r_ * math.sin(a), gx + r_ * math.cos(a), gy + r_ * math.sin(a), RED)
    for k, f0 in enumerate((8, 13, 18)):                          # 每吞一只，吐三口汽
        t = f - f0
        if 0 <= t < 14:
            sx = x0 + 25 + (k % 2) * 3 + (t // 5) * (1 if k % 2 else -1); sy = y0 - 27 - t * 2
            sz = 5 if t < 4 else 4 if t < 8 else 3 if t < 11 else 2
            blk = img[sy:sy + sz, sx:sx + sz + 1].astype(float)
            img[sy:sy + sz, sx:sx + sz + 1] = (blk * .35 + np.array((250, 250, 244)) * .65).round().astype(np.uint8)

    # ---- 上膛口：胶囊进去的那一下亮一下
    if f < 8:
        m = (disc(704, T3 - 22, 22) & (XX >= 690)).copy()
        img[m] = (img[m].astype(float) * .7 + np.array((255, 255, 250)) * .3).round().astype(np.uint8)

    # ---- 翻牌人的呼噜
    zx, zy = S.ZZ
    ph = (n // (9 * SUB)) % 4
    for k, (dx, dy_, s_) in enumerate([(19, 6, 0), (24, 0, 1), (30, -7, 1)]):
        if ph == 3 or k > ph:
            continue
        ax, ay, m_ = zx + dx, zy + dy_, 3 + s_
        fill(img, ax, ay, ax + m_, ay, CYAND); fill(img, ax, ay + m_, ax + m_, ay + m_, CYAND)
        for q in range(1, m_):
            fill(img, ax + m_ - q, ay + q, ax + m_ - q, ay + q, CYAND)

    blit(img, top_rgba, 0, 0)
    return img


def main_():
    under, over, topl, place = S.build()
    S.ZZ = next(p for p in place if p['件'] == '翻牌人睡的那一格'); S.ZZ = (S.ZZ['x'], S.ZZ['y'])
    out = S.OUT
    os.makedirs(os.path.join(out, '层'), exist_ok=True); os.makedirs(os.path.join(out, '_preview'), exist_ok=True)
    for old in os.listdir(os.path.join(out, '层')):
        os.remove(os.path.join(out, '层', old))
    for k, l in enumerate(under + [over] + topl):
        l.save(os.path.join(out, '层', '%02d_%s.png' % (k, l.name)))
    base = stack(under)
    over_rgba = over.rgba()
    t = Layer('t')
    for l in topl:
        t.a[l.al] = l.a[l.al]; t.al |= l.al
    top_rgba = t.rgba()
    still = draw_frame(base, over_rgba, top_rgba, int(18.5 * SUB))
    for old in os.listdir(os.path.join(out, '_preview')):
        os.remove(os.path.join(out, '_preview', old))
    Image.fromarray(still).save(os.path.join(out, '_preview', '包装线_静态.png'))
    big(still, 2).save(os.path.join(out, '_preview', '包装线_静态_2倍.png'))
    json.dump({'画布': [W, H], '地面': S.FLOOR, '带面': {'下层': T1, '上层': T3}, '一拍几帧': CYC * SUB, '帧率': 12 * SUB, '几拍循环': K, '东西': place},
              open(os.path.join(out, '位置.json'), 'w'), ensure_ascii=False, indent=1)
    if '--still' in sys.argv:
        return
    frames = [draw_frame(base, over_rgba, top_rgba, n) for n in range(K * CYC * SUB)]
    tmp = '/tmp/bz_frames'; os.makedirs(tmp, exist_ok=True)
    crop = (0, 166, 240, 346)                                   # 漏斗那一块，放大看
    for n, fr in enumerate(frames):
        Image.fromarray(fr).save('%s/a%04d.png' % (tmp, n))
        Image.fromarray(fr[crop[1]:crop[3], crop[0]:crop[2]]).save('%s/b%04d.png' % (tmp, n))
    for pre, name, k in (('a', '包装线_动画_2倍.gif', 2), ('b', '镜头_装胶囊_4倍.gif', 4)):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '25', '-i', '%s/%s%%04d.png' % (tmp, pre),
                        '-vf', 'scale=iw*%d:ih*%d:flags=neighbor,split[a][b];[a]palettegen=max_colors=255:stats_mode=full[p];[b][p]paletteuse=dither=none' % (k, k),
                        os.path.join(out, '_preview', name)], check=True)


if __name__ == '__main__':
    main_()
