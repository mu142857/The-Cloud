"""17 包装线 · 会动的部分（背景动画的样片，没接进游戏）。

    python3 anim.py             出静态图、分层、动图到 art/cat_planet/bz/

一拍 36 帧（12 帧/秒，3 秒）：
    0–7   带子往前走一格（下层一格 46，上层一格 30），同时小窝顺滑道滑到漏斗边
    8–9   小窝一歪，宝宝滑进漏斗
    10–24 宝宝脚朝下沉进漏斗；嘴底下拉出一股，胶囊里从底往上涨
    25–29 头最后涨出筒口，耳朵露在外面
    10–33 旁边那只：软垫猫爪把耳朵按进去 → 抬起来耳朵又弹出来 → 再按一次
    12–22 上层：值班员在胶囊进上膛口之前拍两下
六个宝宝轮着来，六拍（216 帧）正好循环。
"""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene as S
from scene import *

CYC = 36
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


def open_capsule(i, off=0, reveal=None):
    """没盖子的胶囊（22×44，上面多留 8 格给露出来的头）。
    i = 宝宝（None = 空的）；off = 宝宝往上顶了几格（负数）；reveal = 只露出底下多少行（涨上来的时候用）。"""
    out = np.zeros((44, 22, 4), np.uint8)
    out[8:] = BK
    if i is not None:
        b = BABY[i]
        ext = np.concatenate([b[:32]] + [b[31:32]] * 8)          # 襁褓往下接长，筒底不留空
        lay = np.zeros((44, 22, 4), np.uint8)
        y = 8 + off
        hgt = min(40, 40 - y)                                     # 只到筒底（第 39 行）
        lay[y:y + hgt] = ext[:hgt]
        if reveal is not None:
            lay[:max(0, 40 - reveal)] = 0
        out = B.over(out, lay)
    fr = FR.copy(); fr[:5] = 0
    front = np.zeros((44, 22, 4), np.uint8); front[8:] = fr
    return B.over(out, front)


def ease(p):
    p = min(1., max(0., p))
    return p * p * (3 - 2 * p)


def draw_frame(base, over_rgba, top_rgba, n):
    """n = 第几帧（0..K*CYC-1）。"""
    img = base.copy()
    c, f = divmod(n, CYC)
    mv = ease((f + 1) / 8.) if f < 8 else 1.                      # 这一拍的带子走了多少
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
    for j in range(8):
        x = int(round(fx + S.PITCH1 * (j - 2 + mv)))
        i = ORDER[(c - j) % K]
        y = T1 - B.CH - 8
        if j == 0:
            blit(img, open_capsule(None), x, y)
        elif j == 1:
            if f < 13:
                blit(img, open_capsule(None), x, y)
            else:
                blit(img, open_capsule(i, -6, reveal=int(round((f - 12) * 40 / 17.))), x, y)
        elif j == 2:
            off = -6
            if f >= 10:
                off = {10: -4, 11: -2, 22: -2, 23: -3, 24: -3, 25: -2}.get(f, 0)
            blit(img, open_capsule(i, off), x, y)
        else:
            blit(img, open_capsule(i, 0), x, y)

    # ---- 正沉进漏斗的那个（漏斗在它前面，只看得见口沿以上的部分）
    nb = BABY[ORDER[(c - 1) % K]]
    if 8 <= f <= 25:
        if f < 10:
            p = (f - 7) / 3.
            bx = int(round(44 + (cx - 11 - 44) * p)); by = int(round(rim - 32 - 10 * math.sin(p * math.pi)))
        else:
            bx = cx - 11; by = rim - 32 + int(round(max(0, f - 12) * 28 / 12.))
        blit(img, nb, bx, by, clip=(0, 0, W, rim))

    # ---- 前面那一层：漏斗、机架、黑箱、罩子、帘子
    blit(img, over_rgba, 0, 0)

    # ---- 嘴底下拉出来的一股
    if 12 <= f <= 28:
        bb = B.BABIES[ORDER[(c - 1) % K]]
        wrap = ramp((.62, .07, bb['wrap']), (.74, .065, bb['wrap']), (.83, .05, bb['wrap']))
        lvl = T1 - 4 - int(round((f - 12) * 40 / 17.)) if f >= 13 else T1 - 6
        y0, y1 = neck + 15, min(lvl, T1 - 5)
        hw = 4 if f <= 25 else 3 if f == 26 else 2 if f == 27 else 1
        if f <= 21:
            cols = (wrap[2], wrap[1], wrap[0])
        else:
            cols = (S.SKIN[4], S.SKIN[3], S.SKIN[2])
        if y1 >= y0:
            fill(img, cx - hw, y0, cx + hw - 1, y1, tuple(cols[1]))
            fill(img, cx - hw, y0, cx - hw + (1 if hw > 2 else 0), y1, tuple(cols[0]))
            fill(img, cx + hw - 1, y0, cx + hw - 1, y1, tuple(cols[2]))

    # ---- 小窝：顺滑道滑下来，一歪，再退回去
    if f < 8:
        u = -.45 + 1.13 * ease((f + 1) / 8.)
    elif f < 14:
        u = .68
    elif f < 30:
        u = .68 - 1.13 * ease((f - 13) / 16.)
    else:
        u = -.45
    ncx = u * (cx - 24); nyb = (top - 30) + (26 * u) - 3
    nx, ny = int(round(ncx - 14)), int(round(nyb - 11))
    tilt = 2 if 8 <= f < 14 else 0
    NEST = ramp((.56, .07, 40), (.67, .08, 55), (.77, .08, 68), (.86, .065, 80))
    if f < 8:                                                     # 窝里的宝宝只露个头
        blit(img, nb[4:24], nx + 3, ny - 15, clip=(0, 0, W, ny + 2))
    nest = np.zeros((14, 28, 4), np.uint8)
    for yy in range(12):
        ins = 3 if yy in (0, 11) else 1 if yy in (1, 10) else 0
        lv = 3 if yy < 4 else 2 if yy < 10 else 0
        nest[yy, ins:28 - ins, :3] = NEST[lv]; nest[yy, ins:28 - ins, 3] = 255
    nest[1, 4:14, :3] = (NEST[3].astype(int) + 10).clip(0, 255)
    for k in range(4, 25, 5):
        nest[7, k, :3] = NEST[0]
    nx += tilt; ny += tilt // 2
    blit(img, nest, nx, ny)
    if f < 8:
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
        on = (n // 4 + k * 2) % 5 < 2
        fill(img, x0 + 46 + k * 9, y0 + 36, x0 + 49 + k * 9, y0 + 38, CYAN if on else tuple(DARK[2]))
    a = math.radians(-150 + 60 * (1 + math.sin(n * 2 * math.pi / CYC + 1)) + (8 if f in (8, 9) else 0))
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
    ph = (n // 9) % 4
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
    still = draw_frame(base, over_rgba, top_rgba, 18)
    for old in os.listdir(os.path.join(out, '_preview')):
        os.remove(os.path.join(out, '_preview', old))
    Image.fromarray(still).save(os.path.join(out, '_preview', '包装线_静态.png'))
    big(still, 2).save(os.path.join(out, '_preview', '包装线_静态_2倍.png'))
    json.dump({'画布': [W, H], '地面': S.FLOOR, '带面': {'下层': T1, '上层': T3}, '一拍几帧': CYC, '帧率': 12, '几拍循环': K, '东西': place},
              open(os.path.join(out, '位置.json'), 'w'), ensure_ascii=False, indent=1)
    if '--still' in sys.argv:
        return
    frames = [draw_frame(base, over_rgba, top_rgba, n) for n in range(K * CYC)]
    tmp = '/tmp/bz_frames'; os.makedirs(tmp, exist_ok=True)
    crop = (0, 166, 240, 346)                                   # 漏斗那一块，放大看
    for n, fr in enumerate(frames):
        Image.fromarray(fr).save('%s/a%04d.png' % (tmp, n))
        Image.fromarray(fr[crop[1]:crop[3], crop[0]:crop[2]]).save('%s/b%04d.png' % (tmp, n))
    for pre, name, k in (('a', '包装线_动画_2倍.gif', 2), ('b', '镜头_装胶囊_4倍.gif', 4)):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '12', '-i', '%s/%s%%04d.png' % (tmp, pre),
                        '-vf', 'scale=iw*%d:ih*%d:flags=neighbor,split[a][b];[a]palettegen=max_colors=255:stats_mode=full[p];[b][p]paletteuse=dither=none' % (k, k),
                        os.path.join(out, '_preview', name)], check=True)


if __name__ == '__main__':
    main_()
