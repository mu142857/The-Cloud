"""17 包装线 · 会动的部分（背景动画的样片，没接进游戏）。

    python3 anim.py             出静态图、分层、动图到 art/cat_planet/bz/

一拍 3 秒，按 12 分之一秒记拍子（f = 0..36），实际出 24 帧/秒（每拍 72 帧）：
    0–8    带子往前走一格（下层一格 46，上层一格 30）
    0–7    托盘载着小窝从静止顺滚轮滑道加速滚下来（s = ½at²），压到哪只滚轮哪只转
    7–8    前沿撞上挡块，后沿靠惯性翻起来，宝宝滑出去，在空中拉长，啪地坐在漏斗口上（压扁），弹两下
    9–11   托盘落回滚轮上弹两下；13 起钢索匀速把它拉回去
    8–13   黑箱吞进一只：抖得厉害，烟囱连喷几大口，进口缝里嗤一股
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


TRAY_L = 30                            # 托盘长
TP = 40                                # 托盘小图里前沿底角（转轴）的位置
SLOPE_DEG = math.degrees(math.atan(S.SLOPE))
T_HIT = 7.                             # 托盘撞上挡块的时刻
STOP_X = S.FX + 11 - 28                # 挡块左边
T_FLY = 7.8                            # 宝宝离开托盘的时刻


def make_tray(i):
    """托盘（朝右）：底板、前后两道沿、上面一只小窝，窝里的宝宝只露头。转轴在 (TP, TP)。"""
    im = np.zeros((TP * 2, TP * 2, 4), np.uint8)
    def box_(x0, y0, x1, y1, rgb):
        im[TP + y0:TP + y1 + 1, TP + x0:TP + x1 + 1, :3] = rgb; im[TP + y0:TP + y1 + 1, TP + x0:TP + x1 + 1, 3] = 255
    NEST = ramp((.56, .07, 40), (.67, .08, 55), (.77, .08, 68), (.86, .065, 80))
    if i is not None:
        b = BABY[i][6:24]
        h, w = b.shape[:2]
        reg = im[TP - 12 - h + 6:TP - 12 + 6, TP - 27:TP - 27 + w]
        reg[b[..., 3] > 0] = b[b[..., 3] > 0]
    box_(-27, -12, -3, -4, NEST[2]); box_(-26, -13, -4, -13, NEST[3]); box_(-27, -12, -3, -10, NEST[3]); box_(-26, -4, -4, -4, NEST[0])
    for k in range(-24, -4, 5):
        box_(k, -7, k, -7, NEST[0])
    if i is not None:
        for dx in (-22, -9):
            box_(dx, -14, dx + 3, -12, S.SKIN[3]); box_(dx, -12, dx + 3, -12, S.SKIN[1])
    box_(-TRAY_L, -3, 0, 0, MET[3]); box_(-TRAY_L, -3, 0, -3, MET[5]); box_(-TRAY_L, 0, 0, 0, MET[1])
    box_(-2, -8, 0, -4, MET[3]); box_(-2, -8, -2, -4, MET[5])
    box_(-TRAY_L, -10, -TRAY_L + 2, -4, MET[3]); box_(-TRAY_L, -10, -TRAY_L, -4, MET[5])
    box_(-TRAY_L - 1, -9, -TRAY_L - 1, -8, YEL[3])
    return Image.fromarray(im)


TRAYS = {i: make_tray(i) for i in ORDER + [None]}


def tray_state(ff):
    """返回 (前沿底角的 x, 顺时针转了多少度, 宝宝还在不在上面)。
    0–7 从静止加速滚下来（s = ½at²）；7 撞挡块，前沿被挡住、后沿靠惯性翻起来；
    落回去弹两下；13 起钢索匀速把它拉回去。"""
    x0 = -40.
    if ff < T_HIT:
        x = x0 + (STOP_X - x0) * (ff / T_HIT) ** 2
        return x, SLOPE_DEG, True
    if ff < 13:
        t = ff - T_HIT
        if t < 1.3:                                                  # 翻起来：先快后慢
            up = 1 - (1 - t / 1.3) ** 2
        elif t < 2.0:
            up = 1.
        else:                                                        # 落回去：越落越快，砸在滚轮上弹两下
            up = max(0., 1 - ((t - 2.0) / 1.2) ** 2)
            if t >= 3.2:
                up = abs(spring(t - 3.2, .16, 3.0, .9))
        return STOP_X, SLOPE_DEG + 56 * up, ff < T_FLY
    t = ff - 13
    x = STOP_X - 5.2 * max(0., t - .5) - 2.6 * min(t, .5) ** 2 * 2      # 钢索一绷，匀速往回拉
    return max(x, x0), SLOPE_DEG, False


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


def draw_frame(base, over_rgba, box_rgba, top_rgba, n):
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
    if T_FLY <= ff < T_SLAM + 1.9:
        if ff < T_SIT:                                               # 从翻起来的托盘上滑出去，在空中拉长
            p = (ff - T_FLY) / (T_SIT - T_FLY)
            ys0 = top - 34 + STOP_X * S.SLOPE
            bcx = STOP_X + 6 + (cx - STOP_X - 6) * p
            bot = (ys0 - 10) * (1 - p) + (rim + 2) * p - 15 * math.sin(p * math.pi)
            sy = 1.14 - .08 * abs(p - .5); sx = .9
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

    # ---- 黑箱：平时轻轻地抖，吞进一只的时候抖得厉害
    hard = 7.5 <= ff < 13
    k2 = n % 4
    if hard:
        qx, qy = ((1, 0), (0, 1), (-1, 0), (0, 0))[k2]
    else:
        qx, qy = (0, 1 if (n // 3) % 4 == 0 else 0)
    blit(img, box_rgba, qx, qy)
    # ---- 前面那一层：漏斗、机架、管道、罩子、帘子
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

    # ---- 托盘：压着滚轮滚下来，撞挡块，翻起来把宝宝倒出去，落回去，被钢索拉回去
    px_, ang, loaded = tray_state(ff)
    ys = top - 34 + px_ * S.SLOPE                                    # 托盘前沿底角落在滚轮顶上
    for (rx, ry) in S.ROLLERS:                                       # 被托盘压着的滚轮跟着转（不打滑）
        over_len = min(max(px_ - (rx - 3), 0), TRAY_L + 6)
        phi = over_len / 3.0
        sx_, sy_ = int(round(rx + 1.6 * math.cos(phi))), int(round(ry + 1.6 * math.sin(phi)))
        fill(img, sx_, sy_, sx_, sy_, tuple(MET[1]))
        fill(img, rx, ry, rx, ry, tuple(MET[3]))
    rear = (px_ - TRAY_L * math.cos(math.radians(ang)), ys - TRAY_L * math.sin(math.radians(ang)) - 3)
    if rear[0] > 0:                                                  # 钢索：从托盘后沿拉到左边画面外
        n_ = int(rear[0]) + 1
        for q in range(n_):
            t_ = q / float(max(1, n_ - 1))
            yy = (top - 34 - 12 * S.SLOPE - 3) * (1 - t_) + rear[1] * t_ + (2.5 * math.sin(t_ * math.pi) if ang > SLOPE_DEG + 2 else 0)
            fill(img, q, yy, q, yy, tuple(MET[1]))
    spr_ = TRAYS[who if loaded else None].rotate(-ang, Image.NEAREST, center=(TP, TP))
    blit(img, np.array(spr_), int(round(px_)) - TP, int(round(ys)) - TP)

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

    # ---- 黑箱：小灯、表针、蒸汽
    x0, y0, x1, y1 = S.BOX
    x0 += qx; y0 += qy
    for k in range(5):
        on = (n // (4 * SUB) + k * 2) % 5 < 2 or (hard and (n // 2 + k) % 2 == 0)
        fill(img, x0 + 46 + k * 9, y0 + 36, x0 + 49 + k * 9, y0 + 38, CYAN if on else tuple(DARK[2]))
    a_ = math.radians(-150 + 60 * (1 + math.sin(ff * 2 * math.pi / CYC + 1)) + ((n % 3 - 1) * 14 if hard else 0))
    gx, gy = x0 + 100, y0 + 124
    for r_ in (1, 2.5, 4, 5.5):
        fill(img, gx + r_ * math.cos(a_), gy + r_ * math.sin(a_), gx + r_ * math.cos(a_), gy + r_ * math.sin(a_), RED)

    def puff(pxc, pyc, r, al):
        if r < 1:
            return
        m = ((XC - pxc) ** 2 + (YC - pyc) ** 2 <= r * r) | ((XC - pxc - r * .8) ** 2 + (YC - pyc - r * .3) ** 2 <= (r * .7) ** 2) | ((XC - pxc + r * .7) ** 2 + (YC - pyc - r * .4) ** 2 <= (r * .6) ** 2)
        m &= ~((XX >= 262) & (XX <= 458) & (YY >= 42) & (YY <= 130))      # 汽从指标牌后面过，不挡数字
        img[m] = (img[m].astype(float) * (1 - al) + np.array((250, 250, 244)) * al).round().astype(np.uint8)

    # 烟囱：平时一小口一小口，吞进一只以后连着喷几大口
    for k, (f0, big_) in enumerate([(0, 0), (4, 0), (8.2, 1), (9.4, 1), (10.6, 1), (12, 1), (14.5, 0), (19, 0), (23.5, 0), (28, 0), (32, 0)]):
        t = ff - f0
        if 0 <= t < (11 if big_ else 7):
            life = t / (11. if big_ else 7.)
            pxc = S.BOX[0] + 28 + (1 if k % 2 else -1) * (2 + t * (.9 if big_ else .5)) + 2 * math.sin(t * .9 + k)
            pyc = S.BOX[1] - 26 - t * (3.4 if big_ else 2.2) * (1 - life * .35)
            r = ((4.5 + t * 1.0) if big_ else (2 + t * .5)) * (1 if life < .7 else (1 - life) / .3)
            puff(pxc, pyc, r, .72 if life < .4 else .5 if life < .75 else .3)
    # 进口的缝里往外嗤一股
    for k in range(4):
        t = ff - 8 - k * .6
        if 0 <= t < 5:
            puff(S.BOX[0] - 2 - t * 4.5, T1 - 30 - k * 3 - t * 1.6, 1.8 + t * .9 if t < 3 else (5 - t) * 2.2, .6 if t < 2 else .38)
    # 管道接缝漏一点
    for k, f0 in enumerate((9, 10.2, 21, 30)):
        t = ff - f0
        if 0 <= t < 6:
            puff(S.BOX[2] + 16 + t * .8, T3 - 44 - t * 2.4, 1.6 + t * .55 if t < 4 else (6 - t) * 1.6, .6 if t < 2.5 else .35)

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
    return lit(img)


def light_map(flat_masks):
    """整间压暗，吊灯往下照出一档一档硬边的暖光，上膛口漏一点冷白。返回每格乘多少（H×W×3）。
    flat_masks 里的东西（人物）不吃光圈的边：整块用它自己的平均亮度。自己发光的格子不乘。"""
    amb = np.array((.47, .41, .57)); warm = np.array((1.12, 1.01, .82)); cool = np.array((.95, 1.02, 1.08))
    q = np.zeros((H, W))
    # 每盏灯：灯罩往下一个锥，里外两档（外锥、内锥各一个亮度）；几盏之间取最亮的，不相加，不叠花
    spec = {S.LAMPS[0]: ((.62, .55), (.30, 1.0)),                 # 漏斗这盏最亮，一直照到正在装的胶囊
            S.LAMPS[1]: ((.44, .55),),                            # 带子上这盏和漏斗的外锥接成一片，边不切在宝宝身上
            S.LAMPS[2]: ((.40, .22), (.20, .42)),
            S.LAMPS[3]: ((.40, .22), (.20, .42))}
    for lx, bands in spec.items():
        dx, dy = np.abs(XC - lx), YC - 52.
        for tan, lv in bands:
            q = np.maximum(q, np.where((dy > 0) & (dx < 5 + dy * tan), lv, 0.))
    for m in flat_masks:
        if m.any():
            q[m] = np.percentile(q[m], 80)
    L = amb[None, None] + (warm - amb)[None, None] * q[..., None]
    d2 = np.hypot(XC - 704, YC - (T3 - 22))
    c = np.where(d2 < 30, .55, np.where(d2 < 52, .32, np.where(d2 < 78, .14, 0.)))
    L = L * (1 - c[..., None]) + np.maximum(L, cool[None, None]) * c[..., None]
    glow = disc(704, T3 - 22, 22)                                 # 自己发光的：上膛口、灯泡、几块小屏
    for lx in S.LAMPS:
        glow |= rect(lx - 3, 48, lx + 3, 49)
    glow |= rect(651, 244, 685, 258) | rect(688, T3 - 72, 691, T3 - 68)
    glow |= rect(S.BOX[0] + 44, S.BOX[1] + 35, S.BOX[0] + 88, S.BOX[1] + 40)
    L[glow] = 1.
    return L.astype(np.float32)


LIGHT = None


def lit(img):
    return np.clip(img.astype(np.float32) * LIGHT, 0, 255).round().astype(np.uint8)


def main_():
    under, over, boxl, topl, place = S.build()
    S.ZZ = next(p for p in place if p['件'] == '翻牌人睡的那一格'); S.ZZ = (S.ZZ['x'], S.ZZ['y'])
    out = S.OUT
    os.makedirs(os.path.join(out, '层'), exist_ok=True); os.makedirs(os.path.join(out, '_preview'), exist_ok=True)
    for old in os.listdir(os.path.join(out, '层')):
        os.remove(os.path.join(out, '层', old))
    for k, l in enumerate(under + [boxl, over] + topl):
        l.save(os.path.join(out, '层', '%02d_%s.png' % (k, l.name)))
    base = stack(under)
    global LIGHT
    LIGHT = light_map([l.al for l in under if l.name == 'folk'] + [l.al for l in topl if l.name == 'clerk'])
    Image.fromarray((np.clip(LIGHT, 0, 1.1) / 1.1 * 255).astype(np.uint8)).save(os.path.join(out, '层', '光照.png'))
    over_rgba = over.rgba(); box_rgba = boxl.rgba()
    t = Layer('t')
    for l in topl:
        t.a[l.al] = l.a[l.al]; t.al |= l.al
    top_rgba = t.rgba()
    still = draw_frame(base, over_rgba, box_rgba, top_rgba, int(18.5 * SUB))
    for old in os.listdir(os.path.join(out, '_preview')):
        os.remove(os.path.join(out, '_preview', old))
    Image.fromarray(still).save(os.path.join(out, '_preview', '包装线_静态.png'))
    big(still, 2).save(os.path.join(out, '_preview', '包装线_静态_2倍.png'))
    json.dump({'画布': [W, H], '地面': S.FLOOR, '带面': {'下层': T1, '上层': T3}, '一拍几帧': CYC * SUB, '帧率': 12 * SUB, '几拍循环': K, '东西': place},
              open(os.path.join(out, '位置.json'), 'w'), ensure_ascii=False, indent=1)
    if '--still' in sys.argv:
        return
    frames = [draw_frame(base, over_rgba, box_rgba, top_rgba, n) for n in range(K * CYC * SUB)]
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
