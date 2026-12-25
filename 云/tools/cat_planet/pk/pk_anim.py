"""炮口广场 · 发射的那一下，逐帧样片（2026-12-25，Claude 云端会话）。只是给人看节奏和冲击感的，不是游戏里的实现。

怎么跑：python3 tools/cat_planet/pk/pk_anim.py   → art/cat_planet/pk/_preview/发射样片.gif、.mp4 和几张关键帧

一次发射的节奏（20 帧每秒，FIRE 是开火那一帧）：
  之前      转灯一闪一闪，晾的衣服垂着，鸟蹲在窝里
  0         全屏白一下；炮口喷出一道火；炮身往后坐 8 格；一条亮线直冲出画
  0–10      气浪一圈圈扫过广场；扫到哪，哪的地缝就喷灰；衣服被掀平；人被震得离地 4 格
  0–16      整个画面上下抖，从 7 格慢慢收住；前景抖得更厉害
  1–50      烟环离开炮口，越飘越大，散掉；鸟全家炸出去，转一圈，落回窝里
  观礼台上睡着的那位一格都不动。
"""
import sys, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pk_art as A
from pk_art import Lay, G, MW, MX, MY, UX, UY, NX, NY, HW, q, relief

OUT = A.OUT / '_preview'
N, FIRE, FPS = 84, 18, 20                    # 一发 84 帧；样片连打两发
AWAY = False                                 # 这一发鸟巢是不是整个飞走（少见）。平时只是被震到上方再落回来
RECOIL = [8, 9, 8, 6, 5, 4, 3, 2, 2, 1, 1]
SHAKE = [(0, 8), (3, -7), (-3, 6), (2, -5), (-1, 4), (1, -3), (0, 3), (-1, -2), (0, 2), (1, -2), (0, 1), (0, -1), (0, 1), (0, -1), (0, 1), (0, 0), (0, -1)]
NEST_X, NEST_Y = 211, 40                     # 窝那一块的中心（平时搭在炮口最高的角上）
CATCH, HOME = 20, 56                         # 开火后第几帧被鸟接住、第几帧放回去
HOP = [0, 4, 6, 6, 5, 3, 1]

col = lambda m, k=0: tuple(int(v) for v in m.col(k))
WHITE, GREY, BEAK = col(A.WHITE, 1), col(A.TECHD, 0), col(A.YELD, 0)
DUST = [col(A.CONC, 2), col(A.CONC, 0), col(A.CONCD, -1)]
FLASH = [(255, 250, 232), col(A.WARM), col(A.WARMD), col(A.ORG)]


def over(dst, src, dx=0, dy=0):
    """src（RGBA，同样大）挪 (dx,dy) 以后盖到 dst 上。挪出去的不要，空出来的不补。"""
    H, W = dst.shape[:2]
    x0, x1, y0, y1 = max(0, dx), min(W, W + dx), max(0, dy), min(H, H + dy)
    s = src[y0 - dy:y1 - dy, x0 - dx:x1 - dx]; d = dst[y0:y1, x0:x1]
    a = s[..., 3] > 0; d[a] = s[a]


def tint(img, mask, rgb, t):
    img[mask, :3] = (img[mask, :3].astype(np.float32) * (1 - t) + np.array(rgb, np.float32) * t).round().astype(np.uint8)


def static_layers():
    L = {'sky': A.build_sky(), 'far': A.build_far(), 'mid': A.build_mid(), 'front': A.build_front()}
    L['base'] = A.build_main(anim=True).render()
    b = Lay(MW, 270); A.cannon(b, 'barrel'); A.nest_and_mast(b, nest=False); L['barrel'] = b.render()
    nl = Lay(MW, 270); A.nest_and_mast(nl, mast=False); L['nest'] = nl.render()[NEST_Y - 12:NEST_Y + 12, NEST_X - 12:NEST_X + 12].copy()   # 窝单独一块 24×24
    # 硬地的切面要挡在炮身前面：从 base 里把那一条抠出来单独盖
    strip = np.zeros_like(L['base']); strip[G:G + 9, :170] = L['base'][G:G + 9, :170]
    cl = Lay(MW, 270); A.cannon(cl, 'collar'); cr = cl.render(); a = cr[..., 3] > 0; strip[a] = cr[a]
    L['collar'] = strip
    hole = L['base'].copy()                         # base 里炮身穿过的地方（地下那段）得挖空，不然挡住炮身
    YY, XX = np.mgrid[0:270, 0:MW]
    b_ = (XX - MX) * NX + (YY - MY) * NY
    hole[(np.abs(b_) < HW + 7) & (YY > G + 8)] = 0
    L['base'] = hole
    L['awake'] = A.build_people('awake').render(); L['sleeper'] = A.build_people('sleeper').render()
    return L


def laundry_layer(sh, rec, cache={}):
    key = (round(sh * 12), rec)
    if key not in cache:
        c = Lay(MW, 270)
        p0 = (MX + UX * -60 + NX * (HW + 1) - .7 * rec, MY + UY * -60 + NY * (HW + 1) + .7 * rec)
        A.laundry(c, p0, (398, G - 126), sh=key[0] / 12., fly=False)
        cache[key] = c.render()
    return cache[key]


def smoke_layer(f):
    """f = 开火以后第几帧。烟环往外走、变大、散掉。"""
    c = Lay(MW, 270); X, Y = c.XX, c.YY
    r = np.random.default_rng(66)
    grown = 1 - math.exp(-f / 9.)
    for d0, d1, rb0, rb1, rr0, rr1, k0 in ((12, 62, 16, 36, 5., 8., 0), (6, 26, 10, 22, 3.5, 5., -1)):
        d, rb, rr_ = d0 + (d1 - d0) * grown, rb0 + (rb1 - rb0) * grown, rr0 + (rr1 - rr0) * grown
        cx, cy = MX + UX * d, MY + UY * d - f * .12
        m = np.zeros((c.H, c.W), bool)
        for b0 in np.arange(-rb, rb + 1, rr_ * 1.1):
            rad = rr_ * (1. - .35 * (abs(b0) / rb) ** 2) * r.uniform(.85, 1.15); a0 = r.uniform(-1.5, 1.5) - 3 * (abs(b0) / rb) ** 2
            px, py = cx + UX * a0 + NX * b0, cy + UY * a0 + NY * b0
            m |= c.ell(px - rad, py - rad, px + rad, py + rad)
        a_ = (X - cx) * UX + (Y - cy) * UY; b_ = (X - cx) * NX + (Y - cy) * NY
        if f > 26:                                        # 散：一格一格地漏掉
            m &= A.cellrand(np.floor(X / 2), np.floor(Y / 2), 67) > (f - 26) / 22.
        c.put(m, A.SMOKE, k0 + q(1.3 * relief(m, rr_ * .8)) - 1. * (b_ > rb * .5))
        c.put(m & (np.abs(a_ + 1) < 1.2) & (np.abs(b_) < rb * .55), A.SMOKE, k0 - 2)
    if f < 30:                                            # 口上还在冒的几团
        for i in range(4):
            age = f - i * 3
            if age < 0 or age > 16: continue
            rad = 3 + age * .25 - max(0, age - 10) * .7
            if rad < 1: continue
            px, py = MX + UX * (4 + age * 1.6) + NX * (i * 9 - 14), MY + UY * (4 + age * 1.6) + NY * (i * 9 - 14) - age * .5
            m = c.ell(px - rad, py - rad * .8, px + rad, py + rad * .8); c.put(m, A.SMOKE, q(1.1 * relief(m, rad * .7)) - (i % 2))
    return c.render()


def bird(img, x, y, wing, face, small=False):
    x, y, f = int(round(x)), int(round(y)), face
    P = lambda pts, rgb: [img.__setitem__((py, px), (*rgb, 255)) for px, py in pts if 0 <= px < MW and 0 <= py < 270]
    P([(x, y), (x + f, y)] + ([] if small else [(x + 2 * f, y)]), WHITE)
    P([(x + (2 if small else 3) * f, y - 1)], WHITE); P([(x + (3 if small else 4) * f, y - 1)], BEAK)
    P([(x - f, y)] + ([] if small else [(x - 2 * f, y + 1)]), GREY)
    if wing > 0: w = [(x, y - 1), (x + f, y - 1), (x, y - 2), (x - f, y - 2), (x - f, y - 3), (x - 2 * f, y - 4)]
    elif wing == 0: w = [(x - f, y - 1), (x, y - 1), (x + f, y - 1), (x - 2 * f, y - 1), (x - 3 * f, y - 2)]
    else: w = [(x, y + 1), (x + f, y + 1), (x - f, y + 2), (x, y + 2), (x - f, y + 3), (x - 2 * f, y + 4)]
    P(w[:4] if small else w, GREY)


BIRDS = [(-50, -8, 0, 0), (-28, -24, 3, 0), (14, -26, 1, 0), (-62, 6, 5, 0), (0, -30, 2, 0), (-40, -16, 4, 1), (-18, -10, 6, 1), (-70, -22, 7, 1)]


def nest_pos(f):
    """窝的中心和转了几个 90 度。震飞：往左上抛出去打转；被鸟接住以后拎回来。"""
    fly = lambda t: (NEST_X - 2.6 * t, NEST_Y - 3.2 * t + .16 * t * t)
    if not AWAY:                                          # 常见：直直弹起来 25 格，落回原位，再颠两下
        if f < 0: return NEST_X, NEST_Y, 0
        if f <= 22: return NEST_X + (1 if 4 < f < 18 else 0), NEST_Y - 4.6 * f + .21 * f * f, 0
        return NEST_X, NEST_Y - (3, 4, 3, 0, 1, 1, 0)[f - 23] if f < 30 else NEST_Y, 0
    if f < 0 or f >= HOME: return NEST_X, NEST_Y, 0
    if f < CATCH: return (*fly(f), (f + 1) // 2)
    x0, y0 = fly(CATCH); t = (f - CATCH) / (HOME - CATCH); e = t * t * (3 - 2 * t)
    return x0 + (NEST_X - x0) * e, y0 + (NEST_Y - y0) * e - 10 * math.sin(math.pi * t) + 1.2 * math.sin(f * .9), 0


def draw_nest(img, L, f, rec):
    x, y, rot = nest_pos(f)
    if f < 0 or (AWAY and f >= HOME): x, y = x - .707 * rec, y + .707 * rec
    sp = np.rot90(L['nest'], -rot)
    x0, y0 = int(round(x)) - 12, int(round(y)) - 12
    for yy in range(24):
        for xx in range(24):
            if sp[yy, xx, 3] and 0 <= y0 + yy < 270 and 0 <= x0 + xx < MW: img[y0 + yy, x0 + xx] = sp[yy, xx]


def birds(img, f):
    nx, ny = 211, 35
    if f < 0 or f >= (HOME + 7 if AWAY else 54):                                   # 蹲在窝里：只露两个头
        for dx in (-3, 4): img[ny - 1, nx + dx] = (*WHITE, 255); img[ny - 1, nx + dx + 1] = (*BEAK, 255)
        return
    for i, (tx, ty, ph, small) in enumerate(BIRDS):
        dur = (HOME + ph) if AWAY else 40 + ph * 2
        t = min(1., f / dur)
        if t >= 1: continue
        out = math.sin(math.pi * min(1., t * 1.15) ** .6) if t < .87 else math.sin(math.pi * 1. ** .6) + (1 - t) / .13 * 0
        out = math.sin(math.pi * t ** .55)
        ang = (t - .3) * 2.2 * (1 if i % 2 else -1)        # 出去以后绕半圈再回来
        ca, sa = math.cos(ang), math.sin(ang)
        x = nx + (tx * ca - ty * sa) * out; y = ny - 3 + (tx * sa + ty * ca) * out * .9 - 6 * out
        vx = (tx * ca - ty * sa) * (1 if t < .45 else -1)
        if AWAY and f >= CATCH - 8:                                # 去追窝：四只大的叼着边拎回来，小的跟在后面
            gx, gy, _ = nest_pos(max(f, CATCH))
            ox, oy = ((-9, -7), (9, -8), (-4, -10), (5, -11), (0, -15), (-14, -3), (14, -4), (-19, 2))[i]
            w_ = min(1., (f - (CATCH - 8)) / 8.)
            x, y = x * (1 - w_) + (gx + ox) * w_, y * (1 - w_) + (gy + oy + (1 if (f + i) % 4 < 2 else 0)) * w_
            vx = 1 if f >= CATCH else gx + ox - x
        bird(img, x, y, ((f + ph) // 2) % 3 - 1, 1 if vx > 0 else -1, bool(small))


def frame(L, i):
    f = i - FIRE
    rec = RECOIL[f] if 0 <= f < len(RECOIL) else 0
    sx, sy = SHAKE[f] if 0 <= f < len(SHAKE) else (0, 0)
    hop = HOP[f] if 0 <= f < len(HOP) else 0
    # 晾的衣服：平时垂着微微晃；气浪到的时候掀平，再甩回来几下
    if f < 2: sh = -.36 + .03 * math.sin(i * .5)
    else: sh = -.36 + 1.25 * math.exp(-(f - 2) / 11.) * math.cos((f - 2) / 3.6)
    img = L['sky'].copy()
    over(img, L['far'], sx // 3, sy // 3); over(img, L['mid'], sx // 2, sy // 2)
    w = np.zeros_like(img)                                # 主层这一组一起抖
    over(w, L['base']); over(w, L['barrel'], -int(round(.707 * rec)), int(round(.707 * rec)))
    over(w, L['collar']); over(w, laundry_layer(sh, rec))
    if f >= 0 and f < 50: over(w, smoke_layer(f))
    if 0 <= f < 40:                                       # 那件被吹跑的衬衫：往右上飞出画
        x0, y0 = 392 + f * 9, G - 124 - f * 2.2 + .05 * f * f
        d = ImageDraw.Draw(im := Image.fromarray(w))
        r_ = f * .5
        pts = [(0, 0), (10, -4), (13, 2), (20, 3), (16, 8), (6, 9)]
        d.polygon([(x0 + px * math.cos(r_) - py * math.sin(r_), y0 + px * math.sin(r_) + py * math.cos(r_)) for px, py in pts], fill=(*col(A.CREAM, 0), 255))
        w = np.array(im)
    # 跳起来的杯子
    cy = [0, 4, 7, 8, 8, 7, 5, 2][f] if 0 <= f < 8 else 0
    cx0, cy0 = 665 + A.SX, G - 31 - cy
    w[cy0 - 5:cy0 + 1, cx0:cx0 + 5] = (*col(A.WHITE, 0), 255); w[cy0 - 5:cy0 + 1, cx0] = (*col(A.WHITE, 1), 255); w[cy0 - 5:cy0 + 1, cx0 + 4] = (*col(A.WHITE, -2), 255)
    w[cy0 - 5, cx0 + 1:cx0 + 4] = (*col(A.CREAM, 2), 255)
    if cy > 3:
        for px, py in ((1, -8), (3, -10), (6, -8), (-1, -6)): w[cy0 + py - (cy - 4), cx0 + px] = (*col(A.WHITE, 1), 255)
    draw_nest(w, L, f, rec)
    birds(w, f)
    # 地缝喷灰：气浪扫到哪，哪喷。离炮越远越晚、越小
    d = ImageDraw.Draw(im := Image.fromarray(w))
    rng = np.random.default_rng(5)
    for x in list(range(8, 20, 10)) + list(range(118, MW, 15)):
        x += int(rng.integers(-6, 7)); big = float(rng.uniform(.7, 1.3)) * (1.5 if abs(x - 70) < 110 else 1.)
        age = f - abs(x - 70) / 42.
        if age < 0 or age > 22: continue
        h = (24 * big) * (1 - math.exp(-age / 4.)); r_ = (3. + 4.5 * big) * (1 - age / 22.) ** .7 * min(1., age / 2. + .4)
        if r_ < .8: continue
        for j, (ox, oy, k) in enumerate(((0, 0, 1), (-r_ * .9, r_ * .5, 2), (r_ * .8, r_ * .3, 0))):
            cx_, cy_ = x + ox + age * .25 * (1 if x > 70 else -1), G - 2 - h + oy
            d.ellipse((cx_ - r_, cy_ - r_ * .8, cx_ + r_, cy_ + r_ * .8), fill=(*DUST[k], 255))
        if age < 5:                                       # 刚喷出来的那一下：一道细的灰柱
            d.line([(x, G - 1), (x, G - 2 - h)], fill=(*DUST[1], 255))
    # 被震起来的碎石子：一格一粒，抛起来再落回去
    for j in range(70):
        x = float(rng.uniform(0, MW)); v = float(rng.uniform(2.2, 5.5)) * (1.5 if abs(x - 70) < 120 else 1.); vx = float(rng.uniform(-.8, .8))
        age = f - abs(x - 70) / 42.
        if age < 0: continue
        y = G - 1 - (v * age - .32 * age * age)
        if y < G - 1: im.putpixel((int(x + vx * age) % MW, int(y)), (*col(A.CONCD, -2 if j % 2 else 0), 255))
    # 炮口的火
    if 0 <= f < 7:
        ln, wd = (120, 104, 80, 56, 36, 20, 9)[f], (34, 30, 24, 17, 11, 6, 3)[f]
        P = lambda a, b: (MX + UX * a + NX * b, MY + UY * a + NY * b)
        for s_, rgb in ((1., FLASH[3]), (.72, FLASH[2]), (.45, FLASH[1]), (.22, FLASH[0])):
            if f > 4 and s_ < .3: continue
            d.polygon([P(-2, -wd * s_), P(ln * .3 * s_, -wd * 1.5 * s_), P(ln * .45 * s_, -wd * .7 * s_), P(ln * s_, 0), P(ln * .45 * s_, wd * .7 * s_), P(ln * .3 * s_, wd * 1.5 * s_), P(-2, wd * s_)], fill=(*rgb, 255))
    # 胶囊：一条亮线直冲出画，尾巴留一会儿
    if 0 <= f < 16:
        a0 = 20 + f * 4; t_ = 1 - f / 16.
        for a in range(int(a0), 140, 1):
            if f > 1 and (a // 3) % 2: continue
            x, y = MX + UX * a, MY + UY * a
            for o in ((0,) if f > 1 else (-1, 0, 1)):
                xx, yy = int(x + NX * o), int(y + NY * o)
                if 0 <= xx < MW and 0 <= yy < 270: im.putpixel((xx, yy), tuple(int(c0 * (1 - t_) + c1 * t_) for c0, c1 in zip(im.getpixel((xx, yy))[:3], (235, 252, 250))) + (255,))
    w = np.array(im)
    over(img, w, sx, sy)
    over(img, L['awake'], sx, sy - hop); over(img, L['sleeper'], sx, sy)
    # 气浪：从炮口往外的一圈圈硬边亮弧
    if 0 <= f < 11:
        YY, XX = np.mgrid[0:270, 0:MW]
        dist = np.hypot(XX - MX, YY - MY)
        for k, (r0, t0) in enumerate(((26 + f * 52, .34), (26 + (f - 2) * 52, .2))):
            if r0 < 26: continue
            tint(img, (np.abs(dist - r0) < 4. - .25 * f) & (YY < G + 2), (255, 250, 238), (t0 + .2) * (1 - f / 12.))
    fr = np.zeros_like(img); over(fr, L['front'], int(sx * 1.6), int(sy * 1.6)); a = fr[..., 3] > 0; img[a] = fr[a]
    # 全屏白一下，再暖一下
    if 0 <= f < 7:                                        # 炮口周围一圈圈硬边的暖光
        YY, XX = np.mgrid[0:270, 0:MW]; dist = np.hypot(XX - (MX + 14), YY - (MY - 14))
        for r0, t0 in ((230, .10), (150, .13), (90, .16)): tint(img, dist < r0 * (1 - f / 9.), (255, 226, 170), t0 * (1 - f / 7.))
    if f == 0: tint(img, np.ones(img.shape[:2], bool), (255, 252, 240), .82)
    elif f == 1:                                          # 白完以后压一帧暗的：离炮口远的地方一下子暗下去，反差才出得来
        YY, XX = np.mgrid[0:270, 0:MW]; tint(img, np.hypot(XX - MX, YY - MY) > 150, (52, 40, 62), .34)
    elif f == 2: tint(img, np.ones(img.shape[:2], bool), (255, 236, 200), .14)
    # 转灯：开火前闪
    if f < 0 and (i // 3) % 2 == 0:
        YY, XX = np.mgrid[0:270, 0:MW]
        tint(img, np.hypot(XX - 398, YY - (G - 140)) < 5, (40, 36, 48), .55)
    return img[8:262, 8:MW - 8, :3]                       # 四边各裁 8 格，抖的时候不露边


if __name__ == '__main__':
    only = [int(a) for a in sys.argv[1:]]
    L = static_layers()
    if only:
        for i in only: globals()['AWAY'] = i >= N; Image.fromarray(frame(L, i % N)).resize(((MW - 16) * 3, 254 * 3), Image.NEAREST).save(f'/tmp/pk_f{i:02d}.png')
        sys.exit()
    tmp = Path('/tmp/pk_frames'); tmp.mkdir(exist_ok=True)
    for shot, away in enumerate((False, True)):
        globals()['AWAY'] = away
        for i in range(N):
            Image.fromarray(frame(L, i)).save(tmp / f'{shot * N + i:03d}.png')
    for i, name in ((FIRE, '开火那一帧'), (FIRE + 3, '开火后第3帧'), (FIRE + 12, '开火后第12帧')):
        Image.open(tmp / f'{i:03d}.png').resize(((MW - 16) * 3, 254 * 3), Image.NEAREST).save(OUT / f'发射_{name}_3倍.png')
    ff = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(tmp / '%03d.png')]
    subprocess.run(ff + ['-vf', 'scale=iw*2:ih*2:flags=neighbor,split[a][b];[a]palettegen=max_colors=200:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', str(OUT / '发射样片.gif')], check=True)
    subprocess.run(ff + ['-stream_loop', '2', '-i', str(tmp / '%03d.png'), '-map', '1', '-vf', 'scale=iw*3:ih*3:flags=neighbor,pad=ceil(iw/2)*2:ceil(ih/2)*2', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '14', str(OUT / '发射样片.mp4')], check=True)
