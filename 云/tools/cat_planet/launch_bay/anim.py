"""地下发射场的自动化循环动画。

    python3 anim.py            出 3 个循环的视频（2 倍）和 1 个循环的动图
    python3 anim.py sheet      只出几张检查用的静帧

一个循环 144 帧、每秒 20 帧（7.2 秒）：
  0–19   带子走一格（50 格），新的一只从罩子里出来
  22–40  过秤、扣筒、盖章同时干；翻倒臂把排头那只放倒
  44–62  推板把它推进转轮正左的空格
  66–69  炮闩松锁（灯变粉），70–92 电机带着三只齿轮把轮子转一格，93 锁上
  0–95   气罐慢慢加压
  96–123 蓄力：大炮往里吸一口长气（周围的汽和灰被吸向炮闩，炮管慢慢往后缩 3 格，灯越来越亮，表针顶进红区发抖），124–125 憋住
  126    开炮：炮管后坐、漏一圈蒸汽、屋顶掉灰
  132–135 计数牌翻一位
"""
import os, sys, math, subprocess
import numpy as np
from PIL import Image
import scene as S
from kit import W, H, XC, YC

FPS, N = 20, 144
CH0, FIRE = 96, 126                     # 蓄力（吸气）从哪一帧开始、哪一帧开炮
OUT = os.path.join(S.OUT, '动画')
REC = [6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 1, 0]
SHAKE = [(2, 2), (-2, -1), (1, 1), (-1, -1), (0, 1), (0, 0)]
FLASH = [.55, .38, .22, .1]


def sm(x):
    x = min(1., max(0., x)); return x * x * (3 - 2 * x)


def seg(f, a, b):
    return min(1., max(0., (f - a) / float(b - a)))


def weight(i):
    """每只宝宝的分量不一样，秤的指针停在不一样的地方。"""
    return -50. + (i * 37 % 11) * 9.


def state(F):
    n, f = divmod(F, N)
    st = dict(n=n)
    st['adv'] = sm(seg(f, 0, 20)); st['belt'] = 50. * (n + st['adv'])
    # 秤：宝宝一上来指针甩过头再回来；走带的时候回零
    w = weight(n + 4)
    if f < 20:
        st['needle'] = -70 + (weight(n + 3) + 70) * (1 - sm(seg(f, 0, 8)))
    else:
        t = f - 20
        st['needle'] = -70 + (w + 70) * (1 - math.exp(-t / 3.) * math.cos(t * 1.1))
    st['scan'] = 24 <= f < 38 and f % 4 != 3
    ch = seg(f, CH0, FIRE - 3)                                   # 蓄力走到哪了，0 到 1
    st['charge'] = ch if f < FIRE else 0.
    if f < CH0:
        st['gauge'] = .12 + .52 * seg(f, 0, CH0) ** .8
    elif f < FIRE:
        st['gauge'] = .64 + .34 * sm(ch) + (.02 if ch > .6 and f % 2 else 0.)    # 顶进红区以后表针发抖
    else:
        st['gauge'] = .98 - .86 * sm(seg(f, FIRE, FIRE + 6))
    # 扣筒
    if f < 22:
        st.update(held=38., capped=False, clamp=S.BTOP - 69, clamp_closed=True, tube=0.)
    elif f < 36:
        h = 38. * (1 - seg(f, 22, 35) ** 1.6)
        st.update(held=h, capped=False, clamp=S.BTOP - 31 - h, clamp_closed=True, tube=0.)
    elif f < 60:
        st.update(held=None, capped=True, clamp=S.BTOP - 31 - 38. * sm(seg(f, 38, 48)), clamp_closed=False,
                  tube=37. * sm(seg(f, 50, 59)))
    else:
        st.update(held=38., capped=True, clamp=S.BTOP - 69, clamp_closed=True, tube=0.)
    # 盖章
    st['stamp'] = sm(seg(f, 25, 30)) - sm(seg(f, 33, 40))
    st['sealed'] = f >= 30
    # 翻倒、推进
    st['at_u'] = 20 <= f < 43
    st['grip'] = 22 <= f < 43
    st['tilt'] = 90. * sm(seg(f, 24, 42)) - 90. * sm(seg(f, 47, 62))
    st['lying'] = 413 + 73 * sm(seg(f, 44, 62)) if 43 <= f < 62 else None
    st['push'] = 392 + 74 * sm(seg(f, 44, 62)) - 74 * sm(seg(f, 62, 74))
    st['loaded'] = f >= 62
    # 转轮
    st['wheel'] = sm(seg(f, 70, 92))
    st['locked'] = not (66 <= f < 93)
    st['jit'] = (1 if f % 2 else 0) if 69 <= f < 93 else 0
    st['fired'] = f >= FIRE
    if f >= FIRE:
        st['rec'] = REC[f - FIRE] if f < FIRE + len(REC) else 0
    else:
        st['rec'] = int(round(3 * sm(ch)))                       # 吸气的时候炮管慢慢往后缩，像憋着一口气
    st['flash'] = FLASH[f - FIRE] if FIRE <= f < FIRE + len(FLASH) else 0.
    if FIRE <= f < FIRE + len(SHAKE):
        st['shake'] = SHAKE[f - FIRE]
    elif f == 93:
        st['shake'] = (0, 1)
    elif CH0 + 14 <= f < FIRE - 2 and (f % 3 == 0 if f < FIRE - 10 else f % 2 == 0):
        st['shake'] = (1, 0) if f % 4 < 2 else (-1, 0)           # 越憋越抖
    else:
        st['shake'] = (0, 0)
    a, b = 428 + n, 9572 - n
    if f < FIRE + 6:
        st.update(top='%04d' % a, bot='%04d' % b, blank=())
    else:
        ta, tb = '%04d' % (a + 1), '%04d' % (b - 1)
        bl = () if f >= FIRE + 10 else tuple(['t%d' % i for i in range(4) if ta[i] != ('%04d' % a)[i]] + ['b%d' % i for i in range(4) if tb[i] != ('%04d' % b)[i]])
        st.update(top=ta if f >= FIRE + 8 else '%04d' % a, bot=tb if f >= FIRE + 8 else '%04d' % b, blank=bl)
    return st


# ---------------------------------------------------------------- 蒸汽、灰
def rnd(*k):
    x = math.sin(sum((i + 1) * 12.9898 * v for i, v in enumerate(k))) * 43758.5453
    return x - math.floor(x)


BRX, BRY = S.WCX - 96 * S.D, S.WCY - 96 * S.D      # 炮闩和炮管接缝的中点


def emitters():
    """一个循环里所有冒气的地方：(哪一帧, x, y, 速度x, 速度y, 大小, 活多少帧)。"""
    E = []
    for f in range(70, 93, 3):                                   # 电机的排气管，一下一下地喘
        E.append((f, S.EXHAUST[0], S.EXHAUST[1], -.15 - .3 * rnd(f, 2), -1.3, 4.2, 22))
    for sgn in (-1, 1):                                          # 松锁：接缝两边各漏一小口
        for k in range(3):
            E.append((66 + k, BRX + sgn * 24 * S.D, BRY - sgn * 24 * S.D, sgn * 1.5 + rnd(k, 1) - .5, -sgn * 1.5 - .4, 4.2, 18))
    for sgn in (-1, 1):                                          # 开炮：接缝两边喷一大口
        for k in range(16):
            sp = 1.4 + 3.6 * rnd(k, sgn, 3)
            E.append((FIRE + k // 4, BRX + sgn * 24 * S.D, BRY - sgn * 24 * S.D,
                      sgn * sp * .8 + (rnd(k, 5) - .5), -sgn * sp * .7 - .3 + (rnd(k, 6) - .5), 5.5 + 4.5 * rnd(k, 7), 26 + int(16 * rnd(k, 8))))
    for k in range(5):                                           # 进气阀回一口气
        E.append((FIRE + 1 + k, 646, 214, .5 + rnd(k, 11), -1.2 - rnd(k, 12), 3.5 + 2 * rnd(k, 13), 18))
    for k in range(4):                                           # 轮子的轴心
        E.append((FIRE + 1 + k, S.WCX + 8, S.WCY - 6, .6 * (rnd(k, 21) - .3), -1.1, 3. + rnd(k, 22), 16))
    for k in range(12):                                          # 底座底下也挤出一圈，贴着地往两边跑
        sgn = 1 if k % 2 else -1
        E.append((FIRE + 1 + k // 4, S.WCX + sgn * (30 + 40 * rnd(k, 41)), 338, sgn * (1.5 + 2.5 * rnd(k, 42)), .35, 4. + 3 * rnd(k, 43), 24 + int(10 * rnd(k, 44))))
    for f in range(CH0 + 10, FIRE - 2, 3):                                  # 快到压力了，罐顶的安全阀先嘶几下
        E.append((f, 688, 152, .4, -1.1, 3., 14))
    E.append((33, 352, 222, .2, -.9, 2.4, 10)); E.append((34, 352, 222, -.3, -.8, 2., 10))    # 盖章臂收回去的时候放气
    E.append((37, S.CX2 + 17, 196, .7, -.6, 2.4, 10)); E.append((37, S.CX2 - 17, 196, -.7, -.6, 2.4, 10))   # 夹子松开
    for f in range(4, N, 8):                                     # 管子接头常年漏着一点
        E.append((f, 612, 128, .1 + .3 * rnd(f, 51), -.7, 2.6, 18))
    return E


EM = emitters()
ST1, ST2 = np.array((214, 222, 230), float), np.array((240, 244, 246), float)
DUST = [(300 + int(360 * rnd(k, 31)), 56 + int(60 * rnd(k, 32)), int(6 * rnd(k, 33)), 1.2 + 1.4 * rnd(k, 34)) for k in range(26)]


def draw_fx(img, F):
    f = F % N
    live = []
    for (f0, x, y, vx, vy, r, life) in EM:
        age = (f - f0) % N
        if age < life and (F >= f0 or F >= N):
            live.append((age / life, age, x, y, vx, vy, r))
    for (u, age, x, y, vx, vy, r) in sorted(live, reverse=True):          # 老的先画，新的盖在上面
        d = (1 - .86 ** age) / .14                                        # 速度一点点泄掉
        px, py = x + vx * d, y + vy * d - .012 * age * age - .25 * age    # 泄完了就往上飘
        rr = r * (.55 + 1.1 * min(1., u * 2.2)) * (1. if u < .7 else 1 - (u - .7) * 1.6)
        al = .82 if u < .35 else (.6 if u < .7 else .36)
        x0, x1, y0, y1 = int(px - rr * 1.8 - 2), int(px + rr * 1.8 + 3), int(py - rr * 1.8 - 2), int(py + rr * 1.8 + 3)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x1 <= x0 or y1 <= y0:
            continue
        xs, ys = XC[y0:y1, x0:x1], YC[y0:y1, x0:x1]
        m = (xs - px) ** 2 + (ys - py) ** 2 <= rr * rr
        if rr > 3.4:                                                      # 大一点的一团再鼓出两个包，才像一朵汽
            for j in (1, 2):
                ox, oy = (rnd(x, y, j) - .5) * rr * 1.5, (rnd(y, vx, j) - .6) * rr * 1.1
                m |= (xs - px - ox) ** 2 + (ys - py - oy) ** 2 <= (rr * .68) ** 2
        m2 = (xs - px + rr * .28) ** 2 + (ys - py + rr * .3) ** 2 <= (rr * .55) ** 2
        reg = img[y0:y1, x0:x1].astype(float)
        reg[m] = reg[m] * (1 - al) + ST1 * al
        reg[m & m2] = reg[m & m2] * (1 - al) + ST2 * al
        img[y0:y1, x0:x1] = reg.round().astype(np.uint8)
    if CH0 + 2 <= f < FIRE - 1:                                            # 吸气：周围的汽丝和灰被吸向炮闩两边的进气缝
        for k in range(40):
            t0 = CH0 + 2 + int(19 * rnd(k, 61)); dur = 8 + int(4 * rnd(k, 62))
            u = (f - t0) / float(dur)
            if not 0 <= u < 1:
                continue
            sgn = 1 if k % 2 else -1
            tx, ty = BRX + sgn * 24 * S.D, BRY - sgn * 24 * S.D
            ang = math.radians(-45 + sgn * 90 + (rnd(k, 63) - .5) * 150)      # 各从自己那一侧的半圈里来
            R = 38 + 50 * rnd(k, 64)
            sx_, sy_ = tx + math.sin(ang) * R, ty - math.cos(ang) * R
            if k % 3 == 0:                                                    # 三道里有一道是一小团汽，越吸越小
                uu = u ** 1.6
                px, py = sx_ + (tx - sx_) * uu, sy_ + (ty - sy_) * uu
                rr = 3.6 * (1 - u) + 1.2
                x0, y0, x1, y1 = max(0, int(px - rr - 1)), max(0, int(py - rr - 1)), min(W, int(px + rr + 2)), min(H, int(py + rr + 2))
                m = (XC[y0:y1, x0:x1] - px) ** 2 + (YC[y0:y1, x0:x1] - py) ** 2 <= rr * rr
                reg = img[y0:y1, x0:x1].astype(float); reg[m] = reg[m] * .3 + ST1 * .7
                img[y0:y1, x0:x1] = reg.round().astype(np.uint8)
            n_ = 18                                                           # 越近越快，拖出来的道越长
            for j in range(n_):
                uu = max(0., u - j * (.03 + .09 * u) / n_) ** 2
                x, y = int(round(sx_ + (tx - sx_) * uu)), int(round(sy_ + (ty - sy_) * uu))
                if 0 <= x < W and 0 <= y < H:
                    al = .85 * (1 - j / float(n_))
                    img[y, x] = (img[y, x] * (1 - al) + ST2 * al).astype(np.uint8)
    age = (f - FIRE) % N                                                   # 屋顶震下来的灰
    if age < 34 and F >= FIRE:
        for (x, y, dl, v) in DUST:
            a = age - dl
            if 0 <= a < 26:
                yy = int(y + v * a + .04 * a * a)
                if yy < S.FLOOR:
                    img[yy:yy + (2 if v > 2 else 1), x] = (img[yy:yy + (2 if v > 2 else 1), x] * .45 + np.array((60, 56, 76)) * .55).astype(np.uint8)
    return img


def shake(img, d):
    dx, dy = d
    if not (dx or dy):
        return img
    p = np.pad(img, ((2, 2), (2, 2), (0, 0)), mode='edge')
    return p[2 - dy:2 - dy + H, 2 - dx:2 - dx + W]


def render(stage, F):
    st = state(F)
    return shake(draw_fx(stage.frame(st), F), st['shake'])


def main_():
    os.makedirs(OUT, exist_ok=True)
    stage = S.Stage()
    if len(sys.argv) > 1 and sys.argv[1] == 'sheet':
        fs = [int(a) for a in sys.argv[2:]] or [0, 10, 28, 34, 40, 52, 62, 68, 80, 96, 110, 122, 126, 129, 134, 142]
        for F in fs:
            Image.fromarray(render(stage, F)).save('/tmp/lb_f%03d.png' % F)
        return
    cycles = 3
    mp4 = os.path.join(OUT, '发射场_循环_2倍.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                           '-vf', 'scale=%d:%d:flags=neighbor' % (W * 2, H * 2), '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', mp4], stdin=subprocess.PIPE)
    gif = []
    for F in range(N, N * (cycles + 1)):                  # 从第二个循环开始录，蒸汽是接着上一炮的
        img = render(stage, F)
        ff.stdin.write(np.ascontiguousarray(img).tobytes())
        if F < 2 * N:
            gif.append(Image.fromarray(img))
    ff.stdin.close(); ff.wait()
    pal = Image.fromarray(np.concatenate([np.asarray(g) for g in gif[::12]], 0)).quantize(255, method=Image.MEDIANCUT, dither=Image.NONE)
    q = [g.quantize(palette=pal, dither=Image.NONE) for g in gif]
    q[0].save(os.path.join(OUT, '发射场_循环.gif'), save_all=True, append_images=q[1:], duration=1000 // FPS, loop=0, disposal=1)
    print('ok', mp4)


if __name__ == '__main__':
    main_()
