"""第二段 CG「有人越狱」：逐帧算出来，存成一串 480×270 的图（2026-12-30）。
    python3 -B tools/escape_cg/cg2.py 输出目录 [--only=起,止] [--lang=zh|en|fr]      # 30 帧 / 秒，起止是帧号，止不算
作者：「一个逼仄的小房间，不同的警察（飞碟，走路的，狗）聚在一起睡觉，然后被一个boss一样的巨大的黄眼睛的人惊醒，说监狱有人越狱，
然后点开监控，然后屏幕变成全是小屏幕的，小屏幕是各个星球的监控，然后屏幕错误闪烁，然后一下变黑，然后出现标题，然后显示制作人员，就是森林大火工作室」
接在第一段（cg.py，破墙而出）后面：最大那块屏幕就是他撞开的那堵墙，错误从那块开始往外传。
镜头：屋里全睡着，门外脚步三下 → 铁门弹上去，他弯下腰，门框里亮起一只眼，光扫过去一个个惊醒 → 大特写，说话 → 屋子挤得他进不来，
胳膊越过所有人头顶按下去 → 监控墙（35 块大小不一，镜头慢慢扫过去，停在最大那块）→ 出错 → 黑 → 标题 → 工作室。
每一帧只看时间，不看上一帧，所以可以分几段同时出（render2.sh）。图在 art2.py，监控画面在 feeds.py。
"""
import math
import sys
from functools import lru_cache
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import art2 as A
from art2 import CEIL, DOOR, FLOOR, H, KNOB, LW, ROOT, RW, RW_, W

FPS = 30
THUDS = (3.2, 4.3, 5.3)              # 门外的脚步
T_OPEN = 6.2                         # 铁门弹上去
T_BEND = 6.75                        # 弯腰，眼睛落进门框
T_LID = 7.35                         # 眼皮抬起来
T_GRAB = 7.7                         # 手扒住门框
T_SWEEP, T_SWEPT = 7.9, 9.0          # 眼里的光从右扫到左
T_FACE = 10.2
T_SAY = 11.3
T_ARM = 13.7
T_REACH, T_PRESS = 13.95, 15.15
T_ON = 15.3
T_WALL = 16.1
T_PAN, T_STOP = 17.3, 24.8           # 镜头扫过整面墙
T_ERR = 26.0                         # 最大那块先出错
T_BLACK = 29.4
T_TITLE = 30.4
T_TITLE_OUT = 34.8
T_STUDIO = 35.8
T_OUT = 40.2
T_END = 41.2

LANG = next((a[7:] for a in sys.argv if a.startswith("--lang=")), "zh")
# 工作室的英文、法文名是暂译，等作者定
SAY = dict(zh="监狱有人越狱！", en="SOMEONE BROKE OUT!", fr="ÉVASION À LA PRISON !")[LANG]
TITLE, SUB = dict(zh=("云", "THE CLOUD"), en=("The Cloud", "云"), fr=("Le Nuage", "THE CLOUD"))[LANG]
STUDIO = dict(zh="森林大火工作室", en="Forest Fire Studio", fr="Studio Feu de Forêt")[LANG]
MADE = dict(zh="制作", en="A game by", fr="Un jeu de")[LANG]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def span(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def rnd(*k):
    return np.random.default_rng([int(v) & 0xffffffff for v in k])


# ---------------------------------------------------------------- 图：第一次用到才画
COLD = dict(cold=True, 底=.12, 亮=.50, 天=.18, 面=.22, 反=.10)


@lru_cache(None)
def pic(name, *k):
    f = dict(room=lambda: A.shade(A.room(), **COLD), door=lambda: A.shade(A.door(), **COLD), console=lambda: A.shade(A.console(), **COLD),
             shell=lambda: A.shade(A.shell(), **COLD), knob=lambda: A.shade(A.knob()), crate=lambda *q: A.shade(A.crate(*q), **COLD),
             blanket=lambda: A.shade(A.blanket())[:, ::-1], heap=lambda: A.shade(A.blanket_down()),
             dog=lambda *q: A.shade(A.dog_lie(*q), light=(-.5, -.8, .2))[:, ::-1], boss=lambda lid, bow, lx, ly, shr, pw: A.boss(lid, bow, (lx, ly), shr, pw)[0],
             face=lambda lid, fr: A.face(lid, fr), arm=arm,
             hand=hand)[name]
    return f(*k)


def arm(t, p):
    a = A.shade(A.long_arm(t, p)[0], light=(-.15, -.9, .25), 底=.03, 亮=.55, 边=1.2)
    a[FLOOR + 1:] = 0
    return a


def hand(t):
    return A.shade(A.grip(t), light=(-.3, -.85, .2), 底=.05, 亮=.55, 边=1.3)


@lru_cache(None)
def cop(n):
    return A.Cop("empire_" + n)


@lru_cache(None)
def drone(k):
    return A.Drone(k)


# ---------------------------------------------------------------- 一屏屋子：东西一件件放，灯眼另外记着，压暗以后再亮回来
class Stage:
    def __init__(self):
        self.c = np.zeros((H, RW_, 3), np.float32)
        self.e = np.zeros((H, RW_), bool)

    def put(self, a, x, y, clip=None, eye=False):
        x, y = int(round(x)), int(round(y))
        h, w = a.shape[:2]
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, RW_), min(y + h, H)
        if x1 <= x0 or y1 <= y0:
            return
        c = a[y0 - y:y1 - y, x0 - x:x1 - x]
        m = c[..., 3] > 0
        if clip is not None:
            m = m & clip[y0:y1, x0:x1]
        self.c[y0:y1, x0:x1][m] = c[m][:, :3]
        r, g, b = (c[..., i].astype(int) for i in range(3))
        self.e[y0:y1, x0:x1][m] = (eye & (r > 170) & (g > 90) & (r - b > 90))[m]


Y, X = np.mgrid[0:H, 0:RW_] + .5
DOORWAY = (X > DOOR[0]) & (X < DOOR[1]) & (Y > DOOR[2]) & (Y < FLOOR + 1)
SOLID = ~((X > LW) & (X < RW) & (Y > CEIL) & (Y < FLOOR + 1))           # 剖开的墙和地：灯照不进去，只有地面那一条吃光
TOPLIP = np.where((X > LW) & (X < RW) & (Y > FLOOR), np.clip(1 - np.floor((Y - FLOOR) / 4) * .28, 0, 1), 0)
INSIDE = (X > LW) & (X < RW) & (Y > CEIL) & (Y < FLOOR + 6)


def step(v, n=9.0):
    return np.floor(np.clip(v, 0, 9) * n + .5) / n


def fall(cx, cy, r, sq=1.0):
    return np.clip(1 - np.hypot(X - cx, (Y - cy) * sq) / r, 0, 1)


def shake(t):
    """门外的脚步、门弹开、手砸在门框上：一下一下震，很快停。"""
    v = 0.0
    for a, k in ((THUDS[0], 1.2), (THUDS[1], 2.0), (THUDS[2], 3.0), (T_OPEN, 4.5), (T_GRAB, 3.0), (T_PRESS, 1.6)):
        if t >= a:
            v += k * math.exp(-(t - a) * 8.5)
    r = rnd(int(t * FPS), 7)
    return (int(round(r.uniform(-v, v))), int(round(r.uniform(-v, v) * .8))) if v > .35 else (0, 0)


def dust(t):
    """每震一下，顶上掉一批灰：大颗的先落，细的飘一会儿。返回 [(x, y, 亮不亮)]。"""
    o = []
    for i, (a, n) in enumerate(((THUDS[0], 26), (THUDS[1], 44), (THUDS[2], 70), (T_OPEN, 110), (T_GRAB, 60), (T_PRESS, 20))):
        if not a <= t < a + 2.6:
            continue
        r = rnd(91, i)
        x = r.uniform(LW + 4, RW - 4, n)
        if a == T_GRAB:
            x = r.normal(362, 14, n)
        g, d, w = r.uniform(26, 210, n), r.uniform(0, .25, n), r.uniform(0, 6.3, n)
        for j in range(n):
            q = t - a - d[j]
            if q > 0:
                y = CEIL + 3 + .5 * g[j] * q * q + 6 * q
                if y < FLOOR:
                    o.append((x[j] + 2.2 * math.sin(w[j] + q * 3) * (g[j] < 90), y, g[j] > 120))
    return o


# 谁在哪、光扫到的时候几点醒
WAKE = dict(nan=8.05, bug=8.12, kiln=8.2, nest=8.42, nv=8.5, dog=8.6, saucer=8.78, cha=8.86)


def slow_breath(a, t, period, row):
    """睡着的人：上半身起伏一格，脚不动。"""
    if (t % period) / period < .5:
        return a
    o = a.copy()
    o[1:row] = a[:row - 1]
    o[0] = 0
    return o


def draw_drone(s, t, kind, x, y, wake, look_left_at, seed):
    """x y 是眼窝在世界里的位置。睡着：眼皮全闭，桨慢慢晃；醒：一片片掀开，蹿起来撞到顶，再悬住。"""
    d = drone(kind)
    q = t - wake
    if q < 0:
        spin = int(t * 1.4 + seed) % 4 if kind == "壳" else 0
        lid, dy, lean = 4, (1 if (t + seed) % 3.4 < 1.7 else 0), 3
        # 第二下脚步，趴在墙上的那只眯开一条缝，看看没事，又闭上
        if kind == "虫" and THUDS[1] + .25 < t < THUDS[1] + 1.0:
            lid = 3
        eye = 7
    else:
        spin = int(t * 12) % 4
        lid = max(0, 4 - int(q * 22))
        dy = -8 * math.sin(math.pi * min(1, q / .30)) + 1.6 * math.sin(q * 4.2 + seed) * (q > .3)
        if kind == "窑":                                              # 本来坐在地上，醒了升起来，眼睛从人堆里露出来
            dy = -25 * smooth(q / .45) + 1.6 * math.sin(q * 4.2 + seed) * (q > .45)
        elif t > T_ARM and kind in ("壳", "虫", None):                      # 胳膊伸过来，往上一让，贴着顶
            h, a = {"壳": (15, .22), "虫": (9, .02), None: (11, .48)}[kind]
            dy -= h * smooth(span(t, T_REACH + a, T_REACH + a + .32))
        lean = 3 + int(round(1.6 * math.sin(q * 26) * math.exp(-q * 5)))
        eye = 9 if t < look_left_at else (5 if x > 150 else 6)
    s.put(d.draw(spin, lean, lid, eye, 1 if q > 0 else 0), x - 62, y - 57 + dy, eye=True)
    return (x, y + dy) if q > .12 else None


def draw_cop(s, t, name, x, y, asleep, wake, first, turn_at, flip_asleep=False, row=40):
    """x y 是脚底。asleep(t) 睡着时第几格；first 惊醒的那套动作；turn_at 几点扭过去看屏幕。"""
    c = cop(name)
    q = t - wake
    flip = False
    if q < 0:
        a, flip = asleep(t), flip_asleep
        im = slow_breath(c.cell(a, flip), t + x, 3.0, row) if name != "cha" else c.cell(a, flip)
    else:
        seq, n = first
        k = len(c.d["anims"][seq]["frames"]) * .1
        j = turn_at
        if q < k:
            a = c.frame(seq, q)
        elif t < j:
            a = c.frame("idle", q - k)
        else:
            tk = len(c.d["anims"]["turn"]["frames"]) * .1
            if t < j + tk:
                a = c.frame("turn", t - j)
            else:
                a, flip = c.frame("idle", t - j - tk), True
        im = c.cell(a, flip)
        if q < .5:
            x += int(round(1.3 * math.sin(q * 60)))
    ax = c.w - 1 - c.ax if flip else c.ax
    s.put(im, x - ax, y - c.ay, eye=True)
    e = c.d["eyes"][a]
    return (x - ax + (c.w - 1 - e[0] if flip else e[0]), y - c.ay + e[1]) if e and q >= 0 else None


def corridor(t):
    """门外的走廊：一片冷白的雾光，中间亮，几道竖着的墙缝。"""
    o = np.zeros((H, RW_, 4), np.uint8)
    cx = (DOOR[0] + DOOR[1]) / 2
    v = 1 - np.hypot((X - cx) / 66, (Y - 138) / 104) + .10 * np.sin(X * .22) * (Y < 190)
    i = np.clip(np.floor(v * 6), 0, 4).astype(int)
    ramp = np.array([(58, 74, 78), (82, 102, 104), (110, 133, 131), (142, 164, 156), (178, 194, 180)], np.uint8)
    o[..., :3] = ramp[i]
    o[..., 3] = 255
    k = Y > 208
    o[k, :3] = (o[k, :3] * .72).astype(np.uint8)
    return o


def lamp(s, t):
    """顶上吊着的一盏小灯：一根线，一只搪瓷罩。震的时候晃。返回灯泡在哪。"""
    a = 0.0
    for b, k in ((THUDS[0], .10), (THUDS[1], .17), (THUDS[2], .24), (T_OPEN, .42)):
        if t > b:
            a += k * math.exp(-(t - b) * .9) * math.sin((t - b) * 5.4)
    n = 24
    x0, y0 = 209, CEIL + 13
    x1, y1 = x0 + n * math.sin(a), y0 + n * math.cos(a)
    im = np.zeros((H, RW_, 4), np.uint8)
    for j in range(n * 2 + 1):
        px, py = x0 + (x1 - x0) * j / (n * 2), y0 + (y1 - y0) * j / (n * 2)
        im[int(py), int(px)] = (16, 20, 22, 255)
    ux, uy = math.sin(a), math.cos(a)
    b = (X - x1) * ux + (Y - y1) * uy
    c = (X - x1) * uy - (Y - y1) * ux
    m = (b > -3) & (b < 4.6) & (np.abs(c) < 2.4 + np.clip(b, 0, 5) * 1.7)
    im[m] = (44, 58, 60, 255)
    im[m & (c > 2.2 + b * .8)] = (74, 92, 90, 255)
    im[m & (b > 3.4)] = (92, 104, 96, 255)
    g = (np.hypot(b - 5.6, c) < 2.7) & (b > 4.4)
    im[g] = (246, 186, 78, 255)
    s.put(im, 0, 0, eye=True)
    return x1 + ux * 6, y1 + uy * 6


BEAM0, BEAM1 = 108, 173                                              # 光往哪照（度）：先照脚底下，再往左扫


def boss_state(t):
    bow = 34 * smooth(span(t, T_BEND, T_BEND + .55))
    lid = .0
    if t > T_LID:
        lid = .34 if t < T_LID + .28 else .34 + .66 * smooth(span(t, T_LID + .28, T_LID + .42))
        lid = 1 - .16 * smooth(span(t, T_LID + .7, T_LID + .9)) if t > T_LID + .42 else lid
    sw = smooth(span(t, T_SWEEP, T_SWEPT))
    look = (.15 - 1.05 * sw, .75 - .2 * sw)
    if t >= T_ARM:
        look = (-1.0, .5)
    return round(bow), round(lid * 12) / 12, (round(look[0] * 5) / 5, round(look[1] * 5) / 5), sw


def room_frame(t):
    s = Stage()
    late = t >= T_ARM
    on = t >= T_ON
    op = smooth(span(t, T_OPEN, T_OPEN + .18))
    c0 = (DOOR[0] + DOOR[1]) / 2
    s.put(corridor(t), 0, 0, DOORWAY)
    eyes = []
    # 门外的他：站直了，门框里只看得见胸口和一串钥匙，头在门楣上头
    boss_eye = None
    if t > THUDS[2] - .3:
        bow, lid, look, sw = boss_state(t)
        back = smooth(span(t, T_OPEN - .2, T_OPEN + .1))
        s.put(pic("boss", lid, bow, look[0], look[1], 1.0 if t < T_LID + 1 else .8, 1.0), c0 - 150, FLOOR - 236 + (1 if int(t * 1.6) % 2 and t > T_LID else 0), DOORWAY, eye=True)
        if lid > .05:
            boss_eye = (c0, FLOOR - 236 + 236 - 104 - 26 + 2 + bow, lid, sw)
    # 铁门：往上抽
    if op < 1:
        d = pic("door")
        n = int(round(d.shape[0] * op))
        s.put(d[n:] if n else d, DOOR[0], DOOR[2], DOORWAY)
    s.put(pic("room"), 0, 0)
    # 台子
    s.put(pic("console"), 0, 0)
    press = span(t, T_PRESS, T_PRESS + .07) if late else 0
    k = pic("knob")
    s.put(k[:10 - int(press * 3)], KNOB[0] - 12, KNOB[1] - 5 + int(press * 3))
    lx, ly = lamp(s, t)
    # ---- 后一排
    turn = T_ON + .15
    for kind, x, y, n, sd in (("窑", 303, 201, "kiln", 1), ("虫", 317, 116, "bug", 2), ("壳", 249, 125, "nest", 0), (None, 168, 122, "saucer", 3)):
        if kind is None and t < WAKE[n]:                             # 大飞碟用一根链子拴在管子上睡
            for yy_ in range(77, 98):
                s.c[yy_, 166 + (yy_ // 3 % 2)] = (58, 44, 36)
                s.c[yy_, 178 + (yy_ // 3 % 2)] = (58, 44, 36)
        e = draw_drone(s, t, kind, x, y, WAKE[n], turn + .1 * sd, sd * 1.3)
        eyes.append(e)
    s.put(pic("crate", 24, 14, 3), 226, FLOOR - 17)
    eyes.append(draw_cop(s, t, "xun_nv", 246, FLOOR - 13 if t < WAKE["nv"] else FLOOR - 2, lambda u: 75, WAKE["nv"], ("recover", 0), turn + .22, False))
    # ---- 狗和毯子
    w = WAKE["dog"]
    if t < w:
        b = (0, 1, 2, 1)[int(t / .55) % 4]
        tw = (0, 1, 2, 1, 0, 2)[int(t * 10) % 6] if 1.6 < t % 4.4 < 2.2 else 0
        s.put(pic("dog", b, 0.0, tw), 178, FLOOR - 64)
        s.put(pic("blanket"), 188, FLOOR - 34 - b // 2)
    else:
        q = t - w
        s.put(pic("dog", 0, round(min(1.0, q / .22) * 4) / 4, 0), 178, FLOOR - 64 - int(5 * math.sin(math.pi * min(1, q / .25))))
        fy = min(1, q / .3)
        if fy < 1:
            s.put(pic("blanket"), 188 - 14 * fy, FLOOR - 34 + 18 * fy * fy)
        else:
            s.put(pic("heap"), 172, FLOOR - 16)
    # ---- 前一排
    s.put(pic("crate", 22, 17, 4), 137, FLOOR - 20)
    eyes.append(draw_cop(s, t, "cha", 157, FLOOR, lambda u: cop("cha").frame("sleep", u), WAKE["cha"], ("wake", 0), turn))
    eyes.append(draw_cop(s, t, "xun_nan", 341, FLOOR, lambda u: 77, WAKE["nan"], ("recover", 0), turn + .34, True))
    # ---- 扒住门框的手；后来就是这只手伸出去
    if T_GRAB <= t < T_REACH and not late or (late and t < T_REACH):
        s.put(pic("hand", round(min(.3, t - T_GRAB), 2)), DOOR[0] - 32, 106)
    if late and t >= T_REACH:
        k_ = span(t, T_REACH, T_PRESS)
        s.put(pic("arm", round(k_ * 34) / 34, round(press, 1)), 0, 0)
    # ---- 台上的小屏幕
    if on:
        for i, (x, y, w_, h_) in enumerate(A.DESK_SCREENS):
            a = T_ON + (.0, .12, .05, .2, .02, .16, .1, .26, .08)[i]
            if t < a:
                continue
            q = t - a
            r = rnd(int(t * 20), i)
            n = r.random((h_, w_))
            f = np.where(n > .62, 1.0, np.where(n > .3, .62, .34)) * (1.25 if q < .07 else .9)
            f *= np.where(np.arange(h_) % 2 == 0, 1.08, .82)[:, None]
            b = int(q * 26) % (h_ + 6)
            f[max(0, b - 3):b] *= 1.5
            p = np.clip(f[..., None] * np.array((118, 176, 178)), 0, 236)
            z = s.c[y + 1:y + h_ - 1, x + 1:x + w_ - 1]
            z[:] = np.floor(p[1:-1, 1:-1] / 12) * 12
            s.e[y + 1:y + h_ - 1, x + 1:x + w_ - 1] = True
        arm = pic("arm", 1.0, round(press, 1))                       # 胳膊还是在屏幕前头
        if t >= T_PRESS:
            m = arm[..., 3] > 0
            s.c[m] = arm[m][:, :3]
            s.e[m] = False
    s.put(pic("shell"), 0, 0)

    # ================ 光
    L = np.zeros((H, RW_, 3), np.float32) + np.array((.42, .50, .55), np.float32)
    flick = 1 - .22 * (rnd(int(t * 12), 3).random() < .07) - .30 * sum(math.exp(-(t - a) * 9) for a in THUDS if t > a)
    d = np.hypot(X - lx, (Y - ly) * 1.0)
    cone = np.clip(1.25 - np.abs(X - lx) / (18 + np.clip(Y - ly, 0, 200) * .95), 0, 1) * (Y > ly - 2)
    L += (step(np.clip(1 - d / 170, 0, 1) * (.35 + .65 * cone), 7) * 1.25 * flick)[..., None] * np.array((1.12, .80, .46), np.float32)
    if op > 0:                                                       # 门开了：冷白的光从门口涌进来，他站在当中挡掉一半
        g = fall(c0, 150, 330) ** 1.25
        strip = np.clip(1 - np.abs(X - c0) / (60 + (Y > FLOOR) * 40), 0, 1) * (Y > FLOOR - 1)
        L += (step(g * .85 + strip * .9, 7) * op)[..., None] * np.array((.70, .86, .84), np.float32)
        L[DOORWAY] = 1.0
    if boss_eye:                                                     # 他眼里打出来的光
        ex, ey, lid, sw = boss_eye
        a0 = math.radians(BEAM0 + (BEAM1 - BEAM0) * sw)
        ang = np.arctan2(Y - ey, X - ex)
        da = np.abs(np.mod(ang - a0 + math.pi, 2 * math.pi) - math.pi)
        r_ = np.hypot(X - ex, Y - ey)
        core = (da < .11) * 1.0 + (da < .20) * 1.0
        kb = lid * (0 if t < T_LID + .42 else 1) * (1 - .6 * smooth(span(t, T_SWEPT + .3, T_SWEPT + .8)))
        core = core * kb * (r_ > 20) * np.clip(1.15 - r_ / 420, .3, 1)
        L += (core * .46)[..., None] * np.array((1.25, .92, .44), np.float32)
    if on:
        g = fall(95, 128, 420) ** 1.5 * min(1, (t - T_ON) * 6) * (.92 + .08 * math.sin(int(t * 20) * 2.1))
        L += (step(g * 1.15, 7))[..., None] * np.array((.50, .92, .96), np.float32)
    for e in eyes:                                                   # 每只睁开的眼，照亮自己周围一小圈
        if e:
            L += (step(fall(e[0], e[1], 26), 3) * .34)[..., None] * np.array((1.2, .8, .34), np.float32)
    if t > T_OPEN + .1:                                              # 警报灯转起来
        ph = (t - T_OPEN) * 5.2
        L += (step(fall(c0, DOOR[2] - 16, 120) * (.5 + .5 * math.sin(ph)), 5) * .75)[..., None] * np.array((1.25, .22, .16), np.float32)
    L = np.where(SOLID[..., None], np.minimum(L, (.42, .50, .55)) + np.maximum(L - (.42, .50, .55), 0) * TOPLIP[..., None], L)
    o = s.c * np.minimum(L, 1.62)
    o[s.e] = s.c[s.e]
    if t < T_OPEN and t > 2.2:                                       # 门缝底下漏进来的光；他走到门口，两只脚把光挡住
        y = FLOOR - 1
        m = (X > DOOR[0] + 3) & (X < DOOR[1] - 3) & (np.abs(Y - y) < 1.2)
        if t > THUDS[2]:
            m &= (np.abs(np.abs(X - c0) - 22) > 17)
        o[m] = (150, 168, 158)
        m = (X > DOOR[0] - 4) & (X < DOOR[1] + 4) & (Y > FLOOR + .5) & (Y < FLOOR + 5)
        if t > THUDS[2]:
            m &= (np.abs(np.abs(X - c0) - 22) > 15)
        o[m] += np.array((26, 32, 30))
    if boss_eye and t > T_LID + .42:                                 # 空气里看得见的那一道
        o += (core * 15)[..., None] * np.array((1.2, .85, .38)) * INSIDE[..., None] * ~s.e[..., None]
    if op > 0 and t < T_OPEN + .5:
        o += 26 * (1 - (t - T_OPEN) / .5) * (step(fall(c0, 150, 200), 5) * ~SOLID)[..., None]
    for x, y, big in dust(t):
        xi, yi = int(x), int(y)
        if INSIDE[yi, min(RW_ - 1, xi)]:
            c = np.clip(np.array((92, 104, 102)) * np.clip(L[yi, xi], .5, 1.5), 0, 200)
            o[yi, xi] = c
            if big:
                o[yi - 1, xi] = c * .8
    # ================ 镜头
    cam = 40 * smooth(span(t, .4, 6.0)) if not late else 40 * (1 - smooth(span(t, T_ARM + .15, T_PRESS)))
    sx, sy = shake(t)
    xi = np.clip(np.arange(W) + int(round(cam)) + sx, 0, RW_ - 1)
    yi = np.clip(np.arange(H) + sy, 0, H - 1)
    f = o[yi][:, xi]
    f = f * front_dark(int(round(cam * .5)))[..., None]
    if t < 1.1:
        f = f * smooth(t / 1.1)
    return f


@lru_cache(None)
def front_dark(cx):
    """最前头的几样：近黑，比屋子走得快一点（管子、垂下来的线）。返回乘数。"""
    m = np.ones((H, W), np.float32)
    yy, xx = np.mgrid[0:H, 0:W] + .5
    x0 = 34 - cx * 1.0
    m[np.abs(xx - x0 - .02 * yy) < 7] = .30
    m[np.abs(xx - x0 - .02 * yy - 4.6) < 1.1] = .52
    for y in (58, 196):
        m[(np.abs(xx - x0 - .02 * yy) < 10) & (np.abs(yy - y) < 4)] = .26
    x1 = 478 - cx * 1.0
    sag = 30 * np.sin(np.clip((xx - x1 + 90) / 130, 0, 1) * np.pi)
    m[(np.abs(yy - 22 - sag - (xx - x1) * .10) < 2.0) & (xx > x1 - 90)] = .34
    return m


# ---------------------------------------------------------------- 大特写
@lru_cache(None)
def font(k):
    return ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), 14 * k)


def words(txt, k, gap=0):
    """一行字的格子图（True = 有字），每个字左边在哪。按 1 倍画好再整数倍放大，格子不会歪。"""
    f = font(1)
    xs, x = [], 0
    for ch in txt:
        xs.append(x * k)
        x += int(round(f.getlength(ch))) + gap
    im = Image.new("L", (max(1, x - gap) + 2, 18), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    for ch, a in zip(txt, xs):
        d.text((a // k, 1), ch, font=f, fill=255)
    a = np.array(im) > 127
    return np.kron(a, np.ones((k, k), bool)), xs + [(x - gap) * k]


def face_frame(t):
    u = t - T_FACE
    lid = .18 + .82 * smooth(span(u, .15, .36))
    frown = smooth(span(t, T_SAY - .35, T_SAY - .1))
    lid = lid - .30 * frown
    # 眨一下
    b = abs(u - .85)
    if b < .09:
        lid *= b / .09
    lid = max(0.0, round(lid * 14) / 14)
    a, see = pic("face", lid, round(frown * 5) / 5)
    f = a[..., :3].astype(np.float32)
    lx = -.75 + 1.5 * smooth(span(u, .42, .62)) if u < .85 else .75 - .75 * smooth(span(u, .92, 1.05))
    r = rnd(int(t * 15), 5)
    look = (lx + r.uniform(-.03, .03), .12)
    shr = 1.3 - .75 * smooth(span(u, .2, .5)) + .25 * frown
    g = A.glass(W, H, A.FX, A.FY, A.FR, look, shr, 1.0)[..., :3].astype(np.float32)
    # 灯是唯一的光：眼睛自己照亮灯座和眉骨底下，四角沉下去；右边留一点走廊的冷光
    yy, xx = np.mgrid[0:H, 0:W] + .5
    d = np.hypot(xx - A.FX, yy - A.FY)
    open_ = min(1, lid * 1.4)
    k = .50 + step(np.clip(1.35 - d / 235, 0, 1), 8) * (.35 + .55 * open_)
    L = np.stack([k * 1.05, k * .97, k * .92], -1)
    L += (step(np.clip((xx - 330) / 200, 0, 1), 5) * .32)[..., None] * np.array((.7, 1.0, 1.05))
    f = f * L
    # 出气的格栅：说话的时候一个字亮一下
    n = len(SAY)
    q = (t - T_SAY) / (1.25 / n)
    talk = 0.0
    if 0 <= q < n:
        talk = max(0.0, 1 - (q % 1) * 1.1)
        m = np.zeros((H, W), bool)
        for j in range(-7, 8):
            x = 240 + j * 15
            m |= (np.abs(xx - x) < 4.2) & (yy > 239 + .05 * j * j) & (abs(j) < 3 + 5 * talk)
        f[m] = np.where((yy[m] > 252)[:, None], np.array((178, 98, 34)), np.array((122, 62, 30))) * (.4 + .6 * talk)
    # 眼皮在玻璃上的影子
    top = np.where(see, yy, 999).min(0)
    sh = (yy - top[None] < 9) & see
    g[sh] *= .66
    f[see] = g[see]
    if t >= T_SAY - .02:                                             # 字：两倍大，一个个砸出来
        a, xs = words(SAY, 2, 2)
        shown = min(n, int(max(0, q)) + 1)
        x0, y0 = (W - a.shape[1]) // 2, 206
        # 字底下压暗一条，边上断开一点，像铁上蹭出来的
        lo, hi = x0 - 14, x0 + a.shape[1] + 14
        edge = 4 * np.sin(np.arange(H) * 1.1)[:, None]
        m = (xx > lo + edge) & (xx < hi - edge) & (yy > y0 - 1) & (yy < y0 + 33)
        f[m] *= .26
        a = a.copy()
        a[:, xs[shown]:] = False
        for i in range(shown):
            dy = int(round(4 * max(0, 1 - (q - i) * 3)))
            c = a[:, xs[i]:xs[i + 1]]
            h, w = c.shape
            yy0 = y0 - dy
            z = f[yy0 + 2:yy0 + 2 + h, x0 + xs[i]:x0 + xs[i] + w]
            z[c[:z.shape[0]]] = (30, 16, 14)
            z = f[yy0:yy0 + h, x0 + xs[i]:x0 + xs[i] + w]
            z[c] = (255, 222, 132)
    amp = 1.5 * talk + 3 * math.exp(-u * 9)
    dx, dy = (int(round(r.uniform(-amp, amp))), int(round(r.uniform(-amp, amp) * .7))) if amp > .5 else (0, 0)
    f = np.roll(np.roll(f, dy, 0), dx, 1)
    if dy > 0: f[:dy] = f[dy]
    if dy < 0: f[dy:] = f[dy - 1]
    if dx > 0: f[:, :dx] = f[:, dx:dx + 1]
    if dx < 0: f[:, dx:] = f[:, dx - 1:dx]
    return f


# ---------------------------------------------------------------- 监控墙
WW, WH = 776, 400                                                    # 墙比画面大，镜头扫过去
# 外框 x, y, 宽, 高；看哪；放大几倍的取景（2 = 近，3 = 远）；过一会儿切到哪；颜色（g 绿屏、a 琥珀屏）
WALL = [
    (0, 0, 118, 66, "城", 3, None, ""), (0, 66, 118, 100, "芦苇", 2, "森林", ""), (0, 166, 118, 62, "地铁", 3, None, ""), (0, 228, 118, 102, "冰瀑", 2, None, ""), (0, 330, 118, 70, "菌甲", 3, None, ""),
    (118, 0, 144, 84, "砂岩", 2, None, ""), (118, 84, 72, 54, "列车", 3, None, "g"), (190, 84, 72, 54, "猫屋", 3, None, ""), (118, 138, 144, 100, "森林", 2, "河岸", ""),
    (118, 238, 60, 54, "发射", 3, None, ""), (178, 238, 84, 54, "法务街", 3, None, ""), (118, 292, 144, 108, "菌乙", 2, None, ""),
    (262, 0, 78, 56, "菌筏", 3, None, ""), (340, 0, 90, 56, "河岸", 3, None, "g"), (262, 56, 168, 94, "云", 2, "冰瀑", ""), (262, 150, 96, 54, "峡谷", 3, None, ""), (358, 150, 72, 54, "法院", 3, None, ""),
    (262, 204, 168, 110, "小镇", 2, "水底", ""), (262, 314, 96, 86, "日光房", 2, None, ""), (358, 314, 72, 86, "雪原", 3, None, ""),
    (430, 0, 90, 80, "猫室", 2, None, ""), (520, 0, 120, 80, "金楼", 2, None, ""), (430, 80, 130, 70, "市集", 2, None, ""), (560, 80, 80, 70, "森林", 3, None, "g"),
    (430, 150, 210, 122, "墙", 2, None, ""), (430, 272, 75, 58, "芦苇", 3, None, ""), (505, 272, 70, 58, "城", 3, "地铁", ""), (575, 272, 65, 58, "水底", 3, None, ""),
    (430, 330, 120, 70, "落地", 2, None, ""), (550, 330, 90, 70, "菌乙", 3, None, "a"),
    (640, 0, 136, 96, "雪原", 2, None, ""), (640, 96, 136, 54, "列车", 3, None, ""), (640, 150, 136, 64, "砂岩", 2, "金楼", ""), (640, 214, 136, 92, "峡谷", 2, None, ""), (640, 306, 136, 46, "云", 3, None, ""), (640, 352, 136, 48, "小镇", 3, None, ""),
]
BIG = (535, 211)                                                     # 最大那块的正中
DIG = {c: [int(v, 2) for v in r.split()] for c, r in {
    "0": "111 101 101 101 111", "1": "010 110 010 010 111", "2": "111 001 111 100 111", "3": "111 001 111 001 111", "4": "101 101 111 001 001",
    "5": "111 100 111 001 111", "6": "111 100 111 101 111", "7": "111 001 010 010 010", "8": "111 101 111 101 111", "9": "111 101 111 001 111"}.items()}


@lru_cache(None)
def screen(i):
    """第 i 台的玻璃：左上角、宽、高、哪些格子是玻璃、右边留多宽的操作面板。"""
    x, y, w, h = WALL[i][:4]
    r = rnd(i, 72)
    side = int(r.integers(13, 17)) if w > 116 and i not in (24, 0) and r.random() < .55 else 0
    b = int(r.integers(4, 7)) if w > 100 else 4
    sw, sh = w - 2 * b - side, h - 7 - (b > 4)
    yy, xx = np.mgrid[0:sh, 0:sw] + .5
    k = (4, 6, 9)[int(r.integers(0, 3))] if w > 80 else 5                # 老的那几台角更圆
    g = np.hypot(np.clip(np.abs(xx - sw / 2) - sw / 2 + k, 0, 19), np.clip(np.abs(yy - sh / 2) - sh / 2 + k, 0, 19)) < k + .2
    return x + b, y + 2 + (b > 4), sw, sh, g, side


@lru_cache(None)
def casing():
    """一墙的壳子：每台外壳大小、新旧都不一样，缝里黑；宽的几台右边带一条面板，旋钮和散热口。"""
    s = A.F(WW, WH, 71)
    s.put(s.X > -1, 1, A.冷铁, -.20)
    for i, (x, y, w, h, *_) in enumerate(WALL):
        r = rnd(i, 71)
        d = np.maximum(np.abs(s.X - x - w / 2) - w / 2, np.abs(s.Y - y - h / 2) - h / 2)
        c = np.hypot(np.clip(np.abs(s.X - x - w / 2) - w / 2 + 5, 0, 9), np.clip(np.abs(s.Y - y - h / 2) - h / 2 + 5, 0, 9)) < 4.8
        m = (d < -.4) & c
        mt = A.漆 if i in (3, 11, 18, 21, 28, 33) else A.冷铁
        z = 6 + float(r.uniform(0, 3))
        s.put(m, z + np.clip(-d, 0, 3) * .9, mt, float(r.uniform(-.07, .06)))
        A.掉漆(s, m, .22, i)
        gx, gy, sw, sh, g, side = screen(i)
        if side:
            px = gx + sw + side / 2 + 1
            for j in range(2):
                s.stone(px, gy + 7 + j * 11, 3.6, 3.6, 2.4, A.白铁, z + 4, -.06, 2, 0)
                a = float(r.uniform(-2.4, 2.4))
                s.tube([(px, gy + 7 + j * 11), (px + 2.6 * math.sin(a), gy + 7 + j * 11 - 2.6 * math.cos(a))], 1.2, None, A.黑洞, z + 8)
            y_ = gy + 26
            while y_ < gy + sh - 4:
                s.put(A.rect(s, px - 4, y_, px + 4, y_ + 1.4), z + 3.6, A.黑洞, 0, 0)
                y_ += 4
    return A.shade(s, cold=True, 底=.10, 亮=.46, 天=.16, 面=.18, 反=.1)[..., :3].astype(np.float32)


@lru_cache(None)
def feed(n):
    import feeds
    return feeds.Cam(n)


WALL_CAM, LAND_CAM = (150, 130), (190, 190)                          # 取景的中心


def cut(f, i, c):
    _, _, sw, sh, _, _ = screen(i)
    k = WALL[i][5]
    x, y = max(0, min(W - sw * k, c[0] - sw * k // 2)), max(0, min(H - sh * k, c[1] - sh * k // 2))
    return np.asarray(f, np.float32)[y:y + sh * k, x:x + sw * k].reshape(sh, k, sw, k, 3).mean((1, 3))


@lru_cache(None)
def first_cg():
    """第一段 CG 里的两个画面：撞开的墙（警报灯还在转）、停在林子里的飞船（舱门开着）。"""
    import cg
    wall, land = [], []
    n0 = int((cg.T0 - .1) * FPS)
    for i in range(n0, int((cg.T_BACK + 6.5) * FPS)):
        t = i / FPS
        w = cg.world_time(t)
        if t >= cg.T0 and not cg.CHUNKS:
            cg.burst()
        f = cg.wide(t, w, 1 / FPS)
        if t > cg.T_BACK + .8 and i % 3 == 0:
            wall.append(cut(f, 24, WALL_CAM))
    for i in range(int(cg.T_SKID * FPS)):
        f = cg.skid(i / FPS, 1 / FPS)
        if i > (cg.T_SKID - 1.6) * FPS and i % 3 == 0:
            land.append(cut(f, 28, LAND_CAM))
    return wall, land


def snow(r, SH, SW, k=1.0):
    n = r.random((SH, SW))
    v = np.where(n > .7, 176, np.where(n > .42, 104, 46)) * k
    v = v * np.where(np.arange(SH) % 2 == 0, 1.05, .82)[:, None]
    return v[..., None] * np.array((.80, 1.0, .98))


def bars(SH, SW):
    _yy, _xx = np.mgrid[0:SH, 0:SW] + .5
    c = np.array([(150, 156, 150), (156, 150, 62), (60, 146, 146), (62, 140, 70), (142, 64, 136), (150, 52, 48), (48, 58, 138)], float)
    f = c[np.minimum((_xx * 7 / SW).astype(int), 6)]
    f[_yy > SH * .74] *= .35
    return f


def broken(f, r, k, i):
    """k 坏到几成。撕开、错色、竖着滚、雪花、彩条、只剩一条亮线。"""
    if k <= 0:
        return f
    SH, SW = f.shape[:2]
    o = f.copy()
    y = 0
    while y < SH:                                                    # 一条一条往旁边错
        n = int(r.integers(1, 9))
        if r.random() < .25 + .6 * k:
            o[y:y + n] = np.roll(o[y:y + n], int(r.normal(0, 2 + 22 * k)), 1)
        y += n
    c = int(1 + 5 * k * r.random())
    o[..., 0] = np.roll(o[..., 0], c, 1)
    o[..., 2] = np.roll(o[..., 2], -c, 1)
    if r.random() < .5 * k:
        o = np.roll(o, int(r.integers(0, SH)), 0)
        b = int(r.integers(0, SH - 5))
        o[b:b + 5] = 8
    if r.random() < k * .9:                                          # 一块块花掉
        for _ in range(int(3 + 12 * k)):
            a, b, w, h = int(r.integers(0, SW - 8)), int(r.integers(0, SH - 4)), int(r.integers(5, 30)), int(r.integers(2, 8))
            o[b:b + h, a:a + w] = o[b, a] * r.uniform(.4, 1.5) if r.random() < .6 else 255 - o[b:b + h, a:a + w]
    z = r.random()
    if z < (k - .35) * .5:
        o = snow(r, SH, SW, .9)
    elif z > 1 - (k - .5) * .34:
        o = bars(SH, SW)
    return np.clip(o, 0, 235)


def wall_cam(t):
    """镜头：先看左上一角一台台亮起来，再慢慢往右下扫，最后停在最大那块。"""
    k = span(t, T_PAN, T_STOP)
    k = k * k * k * (k * (6 * k - 15) + 10)                              # 起步和停下都是慢慢的
    return int(round((WW - W) * k)), int(round(8 + 68 * k - 34 * math.sin(math.pi * k) * (1 - k)))


def wall_frame(t):
    f = casing().copy()
    u = t - T_WALL
    tick = int(t * 15)
    cx, cy = wall_cam(t)
    import feeds
    for i, (ox, oy, ow, oh, n, zoom, n2, tint) in enumerate(WALL):
        if ox + ow <= cx or ox >= cx + W or oy + oh <= cy or oy >= cy + H:
            continue
        x, y, SW, SH, GLASS, side = screen(i)
        r0 = rnd(i, 5)
        a = .10 + .16 * math.hypot(x + SW / 2 - 240, (y + SH / 2 - 143) * 1.4) / 96 + float(r0.uniform(0, .16))       # 从正中往外一台台亮
        dist = math.hypot(x + SW / 2 - BIG[0], (y + SH / 2 - BIG[1]) * 1.5) / 96
        jit = float(r0.uniform(0, .07))
        q = u - a
        r = rnd(tick, i, 11)
        led = (58, 24, 20)
        sw_t = T_PAN + 1.2 + float(r0.uniform(0, 4.2)) if n2 else 1e9      # 有几台看着看着切到另一颗星球
        if q < 0:
            p = np.zeros((SH, SW, 3)) + (9, 13, 15)
        elif q < .07:                                                # 开机：一条横线撑开
            h = 1 + int(q / .07 * SH * .3)
            p = np.zeros((SH, SW, 3)) + (12, 18, 20)
            p[SH // 2 - h:SH // 2 + h] = (190, 214, 204)
        elif q < .07 + .13 + jit * 2 or 0 <= t - sw_t < .16:
            p = snow(r, SH, SW)
        else:
            led = (76, 190, 128)
            tt = math.floor((t + jit) * 10) / 10                     # 监控一秒十格，各台不同步
            if n in ("墙", "落地"):
                L = first_cg()[n == "落地"]
                p = feeds.cctv(L[int((tt - T_WALL) * 10) % len(L)], .2, 1.0)
                if n == "墙":
                    led = (224, 66, 48) if int(t * 4) % 2 else (90, 26, 22)
            else:
                p = feeds.cctv(feed(n2 if t > sw_t else n).shot(tt * 1.3 + i * 3.1, SW, SH, zoom))
            if tint:                                                 # 老的单色屏
                g = p @ np.array((.3, .59, .11))
                p = np.floor(g[..., None] * np.array({"g": (.50, .98, .66), "a": (1.22, .80, .30)}[tint]) / 10) * 10
            e = t - T_ERR - .30 * dist - float(r0.uniform(0, .25)) * (n != "墙")
            if e > 0:
                p = broken(p, r, min(1.0, .28 + e * .50), i)
                led = (224, 66, 48)
            if n == "墙" and T_ERR - .9 < t < T_ERR and int(t * 9) % 4 == 0:      # 先抖一两下，像接触不好
                p = np.roll(p, int(r.integers(-9, 9)), 1)
        gl = p * 1.0
        yy, xx = np.mgrid[0:SH, 0:SW] + .5
        o = SH * .28
        k = (xx + yy * .8 > o) & (xx + yy * .8 < o + 3 + SH * .05) & (yy < o)
        gl[k] += 12
        f[y:y + SH, x:x + SW][GLASS] = gl[GLASS]
        # 亮着的屏幕把自己的壳子内沿照亮一圈
        c = p.mean((0, 1)) * .30
        f[y - 1, x + 4:x + SW - 4] += c
        f[y + SH, x + 4:x + SW - 4] += c * 1.2
        f[y + 4:y + SH - 4, x - 1] += c
        f[y + 4:y + SH - 4, x + SW] += c
        # 编号和小灯
        yb = oy + oh - 5
        for j, ch in enumerate("%02d" % (i + 1)):
            for ry, row in enumerate(DIG[ch]):
                for rx in range(3):
                    if row >> (2 - rx) & 1 and yb + ry < WH - 0:
                        f[yb + ry, x + 5 + j * 4 + rx] = (108, 122, 116)
        f[yb + 1:yb + 3, x + SW - 9:x + SW - 6] = led
    f = f[cy:cy + H, cx:cx + W].copy()
    # 整墙一起坏：横着撕、三色分家、一块块错位。全屏明暗的闪每秒不超过三次
    k = span(t, T_ERR + 1.9, T_BLACK)
    if k > 0:
        r = rnd(tick, 99)
        y = 0
        while y < H:
            n = int(r.integers(2, 26))
            if r.random() < .15 + .75 * k:
                f[y:y + n] = np.roll(f[y:y + n], int(r.normal(0, 3 + 46 * k * k)), 1)
            y += n
        c = int(round(1 + 6 * k * r.random()))
        f[..., 0] = np.roll(f[..., 0], c, 1)
        f[..., 2] = np.roll(f[..., 2], -c, 1)
        for _ in range(int(16 * k)):
            a, b, w, h = int(r.integers(0, W - 60)), int(r.integers(0, H - 24)), int(r.integers(20, 120)), int(r.integers(3, 22))
            a2, b2 = int(r.integers(0, W - w)), int(r.integers(0, H - h))
            w = min(w, W - a)
            h = min(h, H - b)
            f[b:b + h, a:a + w] = f[b2:b2 + h, a2:a2 + w]
        if int((t - T_ERR) * 2.6) != int((t - T_ERR - .06) * 2.6):
            f *= .30
    return f


# ---------------------------------------------------------------- 标题、工作室
INK = np.array((6, 8, 11), np.float32)


@lru_cache(None)
def mist_noise(seed):
    return A.noise(W * 2, H * 3, 74, 20, seed), A.noise(W * 2, H * 3, 26, 9, seed + 1)      # 够大，飘的时候不用绕回去，没有接缝


@lru_cache(None)
def title_mask():
    k = 7 if LANG == "zh" else 4
    a, _ = words(TITLE, k, 1)
    b, _ = words(SUB, 1, 4)
    big = np.zeros((H, W), bool)
    small = np.zeros((H, W), bool)
    y0, x0 = 66 if LANG == "zh" else 84, (W - a.shape[1] + 2 * k) // 2
    big[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
    y1, x1 = y0 + 14 * k + 18, (W - b.shape[1] + 2) // 2
    small[y1:y1 + b.shape[0], x1:x1 + b.shape[1]] = b
    ym = y1 + 7
    small[ym, x1 - 30:x1 - 12] = True
    small[ym, x1 + b.shape[1] + 9:x1 + b.shape[1] + 27] = True
    return big, small, y0, 14 * k


def title_frame(t):
    f = np.zeros((H, W, 3), np.float32) + INK
    u = t - T_TITLE
    out = span(t, T_TITLE_OUT, T_TITLE_OUT + .9)
    n1, n2 = mist_noise(3)
    big, small, y0, h = title_mask()
    yy, xx = np.mgrid[0:H, 0:W]
    a = np.arange(W)
    wy = yy + 40 + (11 * np.sin(xx / 47 + 1) + 6 * np.sin(xx / 21)).astype(int)        # 一行一行错开，云边才不会是平的
    v = .62 * n1[wy, xx + 20 + int(u * 9)] + .38 * n2[wy, xx + 90 + int(u * 19)]
    # 云：一条，从字后头慢慢淌过去
    band = np.clip(1 - np.abs(yy - y0 - h * .62) / 62, 0, 1)
    d = v * .9 + band * .55 - .62
    d = d * smooth(span(u, -.2, 1.4)) * (1 - out)
    lv = np.clip(np.floor(d * 13), 0, 4).astype(int)
    f[:] = np.array([(6, 8, 11), (14, 15, 22), (22, 22, 33), (32, 30, 46), (44, 40, 60)], np.float32)[lv]
    # 字从云里凝出来：先是云浓的地方
    g = smooth(span(u, .15, 1.75))
    m = big & (v * .8 + .1 < g * 1.12 - out * 1.2)
    c = np.array([(154, 143, 180), (186, 175, 206), (216, 207, 226)], np.float32)
    s = np.roll(big, 3, 0) & ~big & (g > .7) & (out < .4)
    f[s] = (4, 5, 8)
    tone = np.clip(np.floor((1 - (yy - y0) / h) * 2.2 + n2[:H, :W] * 1.2 + (g - 1) * 4), 0, 2).astype(int)
    f[m] = c[tone[m]]
    k = smooth(span(u, 1.5, 2.3)) * (1 - out)
    k = math.floor(k * 5) / 5
    f[small] = f[small] * (1 - k) + np.array((154, 143, 180)) * k
    return f


@lru_cache(None)
def trees():
    import art
    o = []
    for sd, a, b, st, fog in ((31, 40, 74, 15, .30), (32, 62, 112, 24, .0)):
        q = art.forest_layer(620, sd, a, b, st, fog)
        o.append(q[..., 3] > 0)
    return o


def studio_frame(t):
    f = np.zeros((H, W, 3), np.float32) + INK
    u = t - T_STUDIO
    k = smooth(span(u, 0, 1.3)) * (1 - smooth(span(t, T_OUT, T_OUT + .8)))
    yy, xx = np.mgrid[0:H, 0:W]
    n1, n2 = mist_noise(8)
    a = np.arange(W)
    v = .5 * n1[yy + int(u * 34), xx] + .5 * n2[yy + int(u * 58), xx + 20 + int(6 * math.sin(t))]
    # 林子后头的火：从地平线往上烧，一档一档，没有平滑的过渡
    q = (yy - 112) / 88 + .62 * (v - .5) + .05 * math.sin(t * 7)
    lv = np.clip(np.floor((q * 1.0 * k) * 6), 0, 6).astype(int)
    f[:] = np.array([(6, 8, 11), (22, 13, 14), (46, 20, 17), (84, 34, 22), (138, 58, 34), (208, 120, 46), (240, 192, 112)], np.float32)[lv]
    far, near = trees()
    m = far[:, 20:20 + W]
    f[m] = np.where((lv[m] > 3)[:, None], np.array((40, 19, 18)), np.array((18, 14, 16)))
    # 近处的树：被烤着的一侧有一条暗红
    m = near[:, 60:60 + W].copy()
    x_ = np.arange(W)
    m |= yy > 217 + 5 * np.sin(x_ / 39 + 2) + 3 * np.sin(x_ / 13) + 1.6 * np.sin(x_ / 4.1)      # 地是起伏的，把树根那一排亮点盖住
    f[m] = (6, 8, 10)
    # 火星：往上飘，左右晃，越高越暗
    r = rnd(77)
    N = 90
    x0, sp, ph, st, amp = r.uniform(0, W, N), r.uniform(22, 60, N), r.uniform(0, 6.3, N), r.uniform(0, 5, N), r.uniform(3, 12, N)
    for i in range(N):
        q = (t - T_STUDIO + st[i]) % 5
        y = 236 - sp[i] * q
        x = x0[i] + amp[i] * math.sin(q * 1.7 + ph[i]) + 7 * q
        if 4 < y < 230 and 0 <= x < W - 1:
            c = ((240, 192, 112), (208, 120, 46), (138, 58, 34), (84, 34, 22))[min(3, int(q / 5 * 5.2))]
            if k > .25:
                f[int(y), int(x)] = c
                if sp[i] > 46:
                    f[int(y) + 1, int(x)] = np.array(c) * .6
    w, _ = words(STUDIO, 2, 2)
    s, _ = words(MADE, 1, 4 if LANG == "zh" else 1)
    y, x = 92, (W - w.shape[1] + 4) // 2
    g = smooth(span(u, .7, 1.7)) * (1 - smooth(span(t, T_OUT, T_OUT + .6)))
    big = np.zeros((H, W), bool)
    big[y:y + w.shape[0], x:x + w.shape[1]] = w
    sh = np.roll(big, 2, 0) & ~big
    if g > .5:
        f[sh] = (6, 8, 11)
    # 字像烧着的炭：下半边亮，跟着火一明一暗
    heat = np.clip(np.floor(((yy - y) / 28 * 1.5 + v * 1.9 - .7) + (g - 1) * 3.4 + 1.2), -1, 3).astype(int)
    c = np.array([(178, 98, 34), (222, 144, 48), (246, 186, 78), (255, 222, 132)], np.float32)
    m = big & (heat >= 0)
    f[m] = c[heat[m]]
    q = math.floor(smooth(span(u, .4, 1.2)) * (1 - smooth(span(t, T_OUT, T_OUT + .5))) * 5) / 5
    z = f[y - 26:y - 26 + s.shape[0], (W - s.shape[1]) // 2:(W - s.shape[1]) // 2 + s.shape[1]]
    z[s] = z[s] * (1 - q) + np.array((150, 128, 104)) * q
    return f


# ---------------------------------------------------------------- 整段
def frame(i):
    t = i / FPS
    if t < T_FACE:
        f = room_frame(t)
    elif t < T_ARM:
        f = face_frame(t)
    elif t < T_WALL:
        f = room_frame(t)
    elif t < T_BLACK:
        f = wall_frame(t)
    elif t < T_TITLE - .2:
        f = np.zeros((H, W, 3), np.float32) + INK
    elif t < T_STUDIO:
        f = title_frame(t)
    else:
        f = studio_frame(t)
    return np.clip(f, 0, 255).astype(np.uint8)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    a, b, st = 0, int(T_END * FPS), 1
    for q in sys.argv[2:]:
        if q.startswith("--only="):
            v = [int(x) for x in q[7:].split(",")]
            a, b = v[0], min(b, v[1])
            st = v[2] if len(v) > 2 else 1
    for i in range(a, b, st):
        Image.fromarray(frame(i)).save(out / ("%04d.png" % i))
    print("frames", a, b)


if __name__ == "__main__":
    main()
