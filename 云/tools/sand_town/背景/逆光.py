"""陶瓦镇的背景，照 art/sand_town/定调一屏/定调说明.md 重画：大太阳在后头照过来，粉橙黄米红的粘土山。
python3 逆光.py [天 远山 沙尘 远坡 光晕 近坡]   不写 = 全画。出图在 art/sand_town/背景/逆光/，位置和速度在同一处的 层.json。
每层的 x 从镜头最西头（cx=-2060）那一屏的左边算起；y 是 cy=181（下街，脚在屏幕 224）那一屏的行。
屏幕 x = x - round((cx+2060)*横)，屏幕 y = y - round((cy-181)*竖)。"""
import sys, json; from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / '定调一屏'))
from 定稿 import *
OUT_ = ROOT / 'art/sand_town/背景/逆光'; CX0, CX1, CY0 = -2060, 4140, 181; LOW = 480 - CY0   # 陶瓦镇镜头到 3660，往东多画一屏好接集市；镜头最低时离 cy=181 多远
SPD = dict(天=(.02, .02), 云丝=(.07, .04), 远山=(.08, .06), 沙尘=(.22, .12), 远坡=(.42, .25), 光晕=(.02, .02), 近坡=(.70, .38))
SUN0 = 327                                            # 镜头在最西头时太阳的屏幕 x；往东走每 50 像素退 1
def sun(v, cx): return SUN0 - .02 * (cx - CX0) + v * (cx - CX0)      # 镜头在 cx 时，太阳落在速度 v 那层的哪个 x
class B(Lay):
    """一整层，或者层里的一扇窗（x0..x1）。行号就是 y。"""
    def __init__(s, n, x0=0, x1=None): s.v, s.vy = SPD[n]; s.n = n; s.w = int(np.ceil(480 + (CX1 - CX0) * s.v)) + 1 if x1 is None else int(x1 - x0); s.h = H + int(np.ceil(LOW * s.vy)) + 1; s.a = np.zeros((s.h, s.w, 4), np.uint8); s.off = -x0
    def win(s, x0, x1): return B(s.n, int(x0), int(x1))
    def lay(s, o): s.paste(o.a, -o.off, 0)
def tie(l, im, x, y):
    """把 集市.py 画好的一张图贴到层上，左上角在层里的 (x, y)。"""
    t = Image.new('RGBA', (l.w, l.h)); t.paste(Image.fromarray(im), (int(x + l.off), int(y))); t = np.array(t); m = t[..., 3] > 0; l.a[m] = t[m]
mix = lambda c, air: (np.array(c, float) * (1 - air) + AIR.reshape(3) * air).round()
# ---------------------------------------------------------------- 天、光晕
UPG = 20                                              # 光晕往上多画几行，光圈在图里自己收完
UPY = 12                                              # 天往上多画几行，镜头升到晒场时顶上不漏
def tian():
    l = B('天'); l.h += UPY; l.a = np.zeros((l.h, l.w, 4), np.uint8); X, Y = l.grid(); Y = Y - UPY; d = glow(X, Y, SUN0) + (fbm(l.w, l.h, 90, 14, 3) - .5) * 26; v = 1 - np.clip((d - SR) / 330, 0, 1)**.80
    l.idx(Y > -99, clean(tone(np.clip(v, 0, .999), 17), 3), SKY); l.put(np.hypot(X - SUN0, Y - SY) < SR + 4, lch(.975, .045, 96)); l.put(np.hypot(X - SUN0, Y - SY) < SR, (255, 254, 246)); return l, -UPY
def yunsi():
    """薄云丝，加法叠亮，只比天亮一点点。全是横的、断断续续、两头和上下边都虚。只在镇西和最东头各有两三丝，中间一大半的屏干净。比远山走得还慢，因为它在最后头。"""
    l = B('云丝'); l.add = True; X, Y = l.grid(); V = np.zeros(X.shape); n = fbm(l.w, l.h, 64, 2.6, 5, 3); n2 = fbm(l.w, l.h, 19, 1.6, 9, 2)
    for x, y, L_, th in ((-60, 47, 210, 3.4), (18, 66, 120, 2.4), (-30, 91, 100, 2.0), (716, 39, 190, 3.2), (772, 58, 150, 2.6), (740, 84, 90, 1.8)):      # 左头, 高, 长, 半厚
        t = np.clip((X - x) / L_, 0, 1); yc = y + (line1(l.w, 90, int(y), 2) - .5)[None] * 4; k = np.sin(np.pi * t)**.8 * np.clip(1 - np.abs(Y - yc) / th, 0, 1); V = np.maximum(V, k * (.35 + 1.3 * n) + (n2 - .5) * .5 * (k > 0))
    for lo, hi, c in ((.24, .52, (3, 4, 3)), (.52, 9, (7, 8, 6))): m = (V > lo) & (V <= hi); l.a[m, :3] = c; l.a[m, 3] = 255
    return l, 0
def guangyun():
    l = B('光晕'); l.add = True; n = noise(l.w, l.h, 34, 16, 2); l.h += UPG; l.a = np.zeros((l.h, l.w, 4), np.uint8); X, Y = l.grid(); Y = Y - UPG; d = glow(X, Y, SUN0, 1, 1.05) + (np.concatenate([n[1:UPG + 1][::-1], n]) - .5) * 12      # 上面多画的几行把噪声倒着接，原来的行一格不变
    for R, c in ((118, (8, 6, 3)), (82, (9, 7, 4))): m = (d < R) & (Y < 214); l.a[m, :3] += np.array(c, np.uint8); l.a[m, 3] = 255
    return l, -UPG
# ---------------------------------------------------------------- 远山：平顶山和晒白的盐滩
HZ = 184
MESA = [(-120, 34, 128, 21), (402, 498, 139, 24), (602, 646, 140, 29)]          # x0 x1 顶 种子
def yuanshan():
    l = B('远山'); X, Y = l.grid()
    for x0, x1, top, sd in MESA:
        w = l.win(x0 - 6, x1 + 6); wx, wy = w.grid(); sx = sun(.08, ((x0 + x1) / 2 - 240) / .08 + CX0); m, v = mesa(w, x0, x1, HZ + 2, top, sd, light=1 if (x0 + x1) / 2 < sx else -1); b = bands(w, sd + 40, (4, 11), 2.); clay(w, m, .52 + (box(v, 2) - .5) * .42, b, .40 + .16 * min(1, max(0, (top - 100) / 60))); l.lay(w)
    m = Y >= HZ; q = np.clip(.95 - (Y - HZ) * .010 + (noise(l.w, l.h, 80, 2.2, 6) - .5) * .16, 0, .999); l.idx(m, clean(tone(q, 6), 1), ramp([(.80, .06, 45), (.87, .055, 62), (.93, .045, 78), (.975, .025, 90)], 6))
    src = l.a.copy(); k = noise(l.w, l.h, 46, 1.7, 61)
    for y in range(HZ + 1, HZ + 13): s = HZ - int((y - HZ) * 2.1); row = np.roll(src[s], int(round(np.sin(y * 2.1) * 2)), 0); u = (src[s, :, 3] > 0) & (k[y] > .36 + .03 * (y - HZ)); l.a[y, u, :3] = np.round(row[u, :3] * .55 + AIR.reshape(3) * .45)
    shimmer(l, 146, 200, 2.2, 5); return l, 0
# ---------------------------------------------------------------- 沙尘：贴地的扁沙
def lu(w): return 195 + (line1(w, 60, 7) - .5) * 6          # 赶集路：牛车踩的那条线
HOU = [(-20, 193), (330, 192), (430, 180), (520, 166), (590, 170), (650, 178), (720, 163), (790, 166), (860, 174), (930, 179), (1000, 177), (1070, 171), (1120, 168), (1165, 172), (1230, 178), (1300, 191), (1480, 190), (1600, 172), (1740, 164), (1860, 184)]        # 沙尘的顶有多高：小 = 厚。12-25 把当中那段从 111 压到 177，平顶山的脚露出来，站在盐滩上：原来顶上平着一刀、两头像梳子，正好切在太阳底下
def shachen():
    """贴地的热沙尘，一段厚一段薄。厚的地方是一缕缕平的沙帘叠起来，越往上越淡；两头往外抽成长丝，不是一个鼓包。厚的那段把平顶山整座盖住。"""
    l = B('沙尘'); X, Y = l.grid(); r = np.random.RandomState(41); n2 = fbm(l.w, l.h, 60, 3.2, 35, 3)
    C = ramp([(.905, .052, 66), (.88, .056, 60), (.85, .060, 52), (.80, .064, 46), (.755, .070, 42)], 7); xs = np.arange(-400, l.w + 400); H = curve(xs, [(-400, 193)] + HOU + [(2300, 188)])
    lvl = np.full(X.shape, -1); y = 104
    while y < 216:                                                              # 一缕一缕往下排：每缕 2～4 行，左右各错开一截，两头各自收尖
        k = r.randint(2, 5); dx = int(r.uniform(-30, 30)); wob = (line1(l.w, 34, int(r.randint(9999)), 2) - .5) * 5
        for j in range(k):
            if y + j >= l.h: continue
            xx = X[0].astype(int); h = H[np.clip(xx + dx + (j - k // 2) * 7 + 400, 0, len(H) - 1)] + wob; d = (y + j - h) / np.clip(200 - h, 8, 99); lvl[y + j] = np.where(d >= 0, np.clip((d + (n2[y + j] - .5) * .16) * 7, 0, 6), -1)
        y += k
    on = lvl >= 0; on |= (np.cumsum(on, 0) >= 7) & (Y < 216); on = despeck(on, 4); lvl = np.where(on, np.maximum(lvl, 0), -1)      # 一列里有过 7 行沙，下面就全是沙，不留小洞
    for i in range(7): l.put(on & (lvl >= i), C[i])
    m = (Y > 186) & (Y < 216) & (n2 > .56); l.put(m, C[3])
    qiao(l, 1456, 201, sun(.22, 3500)); yao(l, YX, 198, sun(.22, -800))
    c = lu(l.w); m = Y >= c[None]; gl, fc = gullies(l, c[None], 12, 30); clay(l, m, .50 + (fbm(l.w, l.h, 50, 3, 13) - .5) * .34, bands(l, 33, (1.5, 4), 1.5, gl * .2), .34); return l, 0
# ---------------------------------------------------------------- 粘土山
def gou(w, c, seed, s, peak):
    """雨水冲的沟：直边的 V，从山顶往两边岔开，越往下越密。返回（0 沟底…1 脊上，朝右的一面 +1 朝左 -1，有多深）。山顶那几行还没有沟。"""
    X, Y = w.grid(); D = np.clip(Y - c[None], 0, 200); xs = X - peak; xs = xs / (1 + D * .007) + (noise(w.w, w.h, 40, 30, seed + 3) - .5) * 10 + (noise(w.w, w.h, 7, 9, seed + 4) - .5) * 4; h = np.ones(X.shape); f = np.zeros(X.shape); dp = h * 0
    for i, (k, d0) in enumerate(((1.5, 3), (.62, 22))):
        r = np.random.RandomState(seed + i); e = [-w.w * 1.4]
        while e[-1] < w.w * 1.4: e.append(e[-1] + s * k * r.uniform(.5, 1.6))
        e = np.array(e); j = np.clip(np.searchsorted(e, xs) - 1, 0, len(e) - 2); t = (xs - e[j]) / (e[j + 1] - e[j]); mid = r.uniform(.32, .68, len(e))[j]; start = r.uniform(.4, 2.2, len(e))[j] * d0; q = np.where(t < mid, t / mid, (1 - t) / (1 - mid)); g = np.clip((D - start) / 20, 0, 1); z = g > (0 if i == 0 else .15)
        f = np.where(z & ((i == 0) | (q < .75)), np.where(t < mid, -1., 1.) * (.4 + .6 * g), f); h = np.where(z, np.minimum(h, 1 - (1 - q) * g), h); dp = np.maximum(dp, g * (1 if i == 0 else .6))
    return h, f, dp
def shan(l, pts, seed, sx, v0=.50, near=.30, air=.15, th=(3.5, 10), s=24, fold=4., jag=8, dark=.20, R=130, step=0, rim=.52, side=.13, cut=6., cap=None, dip=0.):
    """一座山：自己的轮廓、夹层、沟。step：硬层撑出来的台阶有多高；cap：山顶压一层硬石头，几像素厚。只在自己的窗里画，叠在后面的山前头。"""
    a, b = pts[0][0], pts[-1][0]; w = l.win(a, b); X, Y = w.grid(); xs = X[0]; c = curve(xs, pts) + (line1(w.w, 22, seed + 1) - .5) * jag
    if step: k = c / step; c = (np.floor(k) + np.clip((k - np.floor(k) - .72) / .28, 0, 1)) * step
    for z in ((xs - a) if a > 0 else None, (b - 1 - xs) if b < l.w else None):          # 两头斜着收进地里，不留竖着的切口
        if z is not None: c = c + np.clip(1 - (z + (line1(w.w, 14, seed + 21) - .5) * 14) / 70, 0, 1)**1.4 * (w.h - c)
    m = Y >= c[None]; peak = xs[int(np.argmin(c))]; h, f, dp = gou(w, c, seed, s, peak); bb = bands(w, seed + 5, th, fold, (h - .5) * dp * cut + dip * (X - peak)); o = np.clip((sx - X) / 60, -1, 1)
    if cap: bb = np.where(Y < c.min() + cap + (line1(w.w, 26, seed + 6) - .5) * 5 + (h - .5) * dp * cut, 3, bb)      # 硬石头是平的一层，只在山尖露出来
    q = v0 + near * np.exp(-glow(X, Y, sx, 1, .8) / R) + f * o * side - np.where(h < .16, .13, 0) * dp + np.where(h > .86, .05, 0) * dp + (fbm(w.w, w.h, 26, 5, seed + 7) - .5) * .12; clay(w, m, np.where(bb == 3, q - .03, q), bb, air, 1., dark, 1)
    g = np.gradient(box(c[None], 3)[0]) * np.sign(sx - xs)                    # 坡面朝着太阳 g>0
    e = m & (Y < c[None] + 1.2); hot = np.exp(-np.abs(X - sx) / 190) * .7 + (noise(w.w, 1, 11, 9, seed + 9) - .5) * 1.1 + np.clip(g, -.4, .4)[None] * .5; l.lay(w)
    return w, e, hot, rim, air
def liang(l, w, e, hot, rim, air): f = w.a.copy(); w.put(e & (hot > rim) & (hot < rim + .24), mix(GLOW, air)); w.put(e & (hot >= rim + .24), mix(RIM, air)); l.lay(w)
HARD = np.array([-.10, .10, -.30, .30, .02, .18])       # 六种夹层谁硬谁软：砖红、灰玫瑰顶得住风，鼓出来；米、粉软，凹进去
def zhu(l, x, ft, top, rw, sd, sx, v0=.42, near=.25, air=.16, dark=.20, lean=0., bite=(.55, .5, .16), wind=-1, cap=(1.3, .12, .3), foot=1.0, thin=.0):
    """风蚀石柱，每根都不一样。bite=(凹多深, 在多高 0顶..1脚, 上下多宽)，凹在迎风那侧 wind（-1 左）；cap=(半宽÷rw, 厚÷高, 往背风侧探多少)，None = 帽石掉了，顶是斜的尖；thin：越往上越细。
    夹层厚薄差得很多，有的硬层几乎不鼓，所以不会一节一节像珠子。"""
    w = l.win(x - rw * 4 - abs(lean) * (ft - top) - 12, x + rw * 4 + abs(lean) * (ft - top) + 12); X, Y = w.grid(); r = np.random.RandomState(sd); hh = ft - top; ys = np.arange(w.h); u = np.clip((ys - top) / hh, 0, 1); cp = max(int(hh * cap[1]), 4) if cap else 0
    e, k, last = [top + cp], [], 3 if cap else -1
    while e[-1] < ft + 9:
        n = r.choice(6, p=[.2, .2, .16, .14, .16, .14])
        if n != last: e.append(e[-1] + r.choice([2.5, 4, 6, 10, 17, 26], p=[.2, .2, .2, .18, .14, .08]) * max(hh / 120, .55) * (.6 if n in (2, 3) else 1)); k.append(n); last = n
    row = np.array(k)[np.clip(np.searchsorted(e, ys) - 1, 0, len(k) - 1)]; am = np.clip((noise(w.h, 1, hh / 5, 9, sd + 11)[0] - .3) * 1.7, .0, 1.)           # 这一段鼓不鼓
    body = .74 + (noise(w.h, 1, hh / 2.6, 9, sd + 12)[0] - .5) * .55 - thin * (1 - u) + foot * np.clip((u - .78) / .22, 0, 1)**1.7; h_ = box(HARD[row][:, None], 1)[:, 0] * am
    g = bite[0] * np.exp(-((u - bite[1]) / bite[2])**2); side = lambda q, i, on: rw * np.maximum(body + h_ * (1.15 if on else .6) - g * (1 if on else -.12), .20) + (noise(w.h, 1, 8, 9, sd + i)[0] - .5) * rw * .34 + (noise(w.h, 1, 2.5, 9, sd + i + 1)[0] - .5) * 2
    RL, RR = side(0, 2, wind < 0), side(0, 4, wind > 0); C = x + lean * (1 - u) * hh + (noise(w.h, 1, hh / 2.2, 9, sd + 1)[0] - .5) * rw * .9
    if not cap: z = np.clip((ys - top) / (rw * 1.6), 0, 1); RL = RL * z**.5; RR = RR * z**1.3
    m = (X > (C - RL)[:, None]) & (X < (C + RR)[:, None]) & (Y >= top + (2 if cap else 0)) & (Y <= ft); o = 1 if x < sx else -1; mid = ((C + (RR - RL) / 2)[:, None]); hw = np.maximum((RL + RR) / 2, 1)[:, None]; t = np.clip((X - mid) / hw, -1.2, 1.2); cm = np.zeros_like(m)
    if cap:
        a, s = rw * cap[0], -wind; cx = C[top + cp] + s * a * cap[2]; P = [(-.92, .30), (-.55, .08), (.1, 0), (.62, .10), (.98, .42), (1.02, .70), (.60, .98), (-.40, 1.02), (-.86, .78)]; P = [(cx + s * px * a + r.uniform(-1, 1), top + py * cp) for px, py in P]; cm = poly(w.w, w.h, [(px + w.off, py) for px, py in P]); m |= cm; t = np.where(cm, (X - cx) / a, t)
    t = t + (noise(w.w, w.h, 5, 14, sd + 6) - .5) * .8; bb = np.where(cm, 3, np.broadcast_to(row[:, None], m.shape)); d = np.gradient(RL + RR)[:, None] / 2
    q = v0 + near * np.exp(-glow(X, Y, sx, 1, .8) / 120) + np.where(t * o > .45, .15, np.where(t * o < -.35, -.13, 0)) - np.clip(-d, 0, 1) * .16 - np.where(~cm & (Y < top + cp + 4) & (cp > 0), .16, 0) + (fbm(w.w, w.h, 8, 4, sd + 7) - .5) * .16
    ck = (np.abs(X - mid - (noise(w.h, 1, 14, 9, sd + 9)[0][:, None] - .5) * rw * 1.4) < .7) & (noise(w.h, 1, hh / 4, 9, sd + 10)[0][:, None] > .55); q = q - ck * .16
    clay(w, m, q, bb, air, 1., dark); g = edge(m, -o, 0) & (line1(w.h, 11, sd + 7, 2)[:, None] + (top + 40 - Y) * .004 > .46); w.put(g, mix(RIM2, air)); g = edge(cm) & (noise(w.w, 1, 7, 9, sd + 8) > .4); w.put(g, mix(RIM2, air)); l.lay(w)
# ---------------------------------------------------------------- 大地标
SALT = ramp([(.50, .055, 27), (.63, .058, 34), (.745, .052, 48), (.845, .046, 64), (.925, .040, 80), (.965, .026, 88)], 10)
def lit(im_m, w, q, pal, air, cl=1): w.idx(im_m, clean(tone(np.clip(q, 0, .999), len(pal)), cl, im_m), np.array([mix(c, air) for c in pal]).astype(np.uint8))
def bian(w, m, sx, air, sd, th=.42, up=True):
    """朝太阳那侧和顶上的亮边，断断续续。"""
    X, Y = w.grid(); n = noise(w.w, w.h, 9, 7, sd); e = (edge(m, -1, 0) & (X < sx)) | (edge(m, 1, 0) & (X > sx)); w.put(e & (n > th), mix(RIM2, air)); 
    if up: w.put(edge(m) & (n > th + .06), mix(RIM, air))
def yandui(l, x, y, sx, k=1., air=.12):
    """大盐堆：几筐几筐往上倒的，直坡钝尖。太阳从背后透过来：芯子是灰玫瑰色，薄的边和尖发亮。"""
    w = l.win(x - 150 * k, x + 150 * k); X, Y = w.grid(); 
    for cx, h, wl, wr, sd in ((x + 62 * k, 40 * k, 44 * k, 56 * k, 3), (x - 60 * k, 52 * k, 60 * k, 52 * k, 1), (x, 98 * k, 86 * k, 78 * k, 2)):
        q = X - cx; t = np.abs(q) / np.where(q < 0, wl, wr); pr = np.clip(1.05 - t, 0, 1) - .06 * np.exp(-(t / .09)**2) + .035 * np.sin(np.clip(t, 0, 1) * 7 + sd); top = y - h * np.clip(pr, 0, 1) - (line1(w.w, 9, 440 + sd, 2) - .5) * 3 * (t < .95); m = (Y > top) & (Y < y + 5 * np.sqrt(np.clip(1 - t * t, 0, 1)) + 2) & (t < 1.04); d = np.clip((Y - y + h) / h, 0, 1); dp = Y - top
        rg = cx + 4 + 20 * d * (noise(w.h, 1, 24, 9, 470 + sd)[0][:, None] - .5) - 12 * d; o = np.sign(sx - cx); s_ = np.where((X - rg) * o > 0, 1, -1)
        v = .40 + s_ * .12 + .36 * np.exp(-dp / (6 * k)) + .16 * np.exp(-np.abs(X - sx) / 90) - d * .10 + (fbm(w.w, w.h, 24, 4, 450 + sd) - .5) * .10
        a = noise(w.w * 2, w.h, 11, 60, 460 + sd); sk = np.clip((X - w.grid()[0][0, 0] + (Y - y) * np.sign(q) * -.62 + w.w * .5).astype(int), 0, w.w * 2 - 1); st = a[np.arange(w.h)[:, None], sk]; v = v + np.where(st > .70, .08, np.where(st < .26, -.09, 0)) * np.clip(dp / 10, 0, 1)      # 顺着坡滑下来的一道道
        for px, py, pw in ((-.30, .50, 15), (.34, .62, 13), (-.58, .80, 12)): c = Y - (y - h + h * py) - .07 * (X - cx - px * wl)**2 / k; z = (np.abs(X - cx - px * wl) < pw * h / 98) & (c > 0) & (dp > 5); v = v - np.where(z & (c < 2), .20, 0) + np.where(z & (c >= 2) & (c < 9), .07, 0)
        lit(m, w, v, SALT, air); bian(w, m, sx, air, 480 + sd, .34)
    D = [mix(G[i], air) for i in (3, 5, 7)]      # 坡脚：一架搭上去的长跳板；两间土屋在 集市.py 的 盐屋()
    im = Image.new('1', (w.w, w.h)); dr = ImageDraw.Draw(im); X0, Y0, X1, Y1 = x - 96 * k, y + 3, x - 26 * k, y - 60 * k; dr.line([(X0 + w.off, Y0), (X1 + w.off, Y1)], fill=1, width=2)
    for t in (.25, .5, .75, .97): px, py = X0 + (X1 - X0) * t, Y0 + (Y1 - Y0) * t; dr.line([(px + w.off, py), (px + w.off - 2, y + 3 - (y + 3 - py) * .42)], fill=1)
    w.put(np.array(im), D[1]); l.lay(w); import 集市 as J; tie(l, J.盐屋(), x + 92 * k + J.SALTY[0], y + 5 + J.V0)
def dagang(l, x, y, sx, k=3., air=.14):
    """暗渠上头那口房子高的大缸：裂了一道，拿铁箍箍着，右边搭着架子，底下开了门洞。背着太阳，朝太阳那侧亮。"""
    w = l.win(x - 30 * k, x + 34 * k); X, Y = w.grid(); v = (y - Y) / k; q = (X - x) / k; R = np.interp(v[:, 0], [0, 1.5, 6, 12, 18, 23, 27, 30, 32, 33.4, 34, 35.6, 37], [9.6, 10.6, 14.2, 16.6, 17.2, 16.2, 13.6, 10.8, 9.6, 9.5, 11.4, 11.9, 11.3])[:, None] + (noise(w.h, 1, 9, 9, 85)[0][:, None] - .5) * .5
    m = (v > 0) & (v < 37 + (noise(w.w, 1, 9, 9, 90) - .5) * .5) & (np.abs(q) < R); u = np.clip(q / R, -1, 1); o = int(np.sign(sx - x)); f = u * o; T = table(air); n = fbm(w.w, w.h, 30, 9, 87)
    a = .40 + np.where(f > .80, .30, np.where(f > .5, .14, np.where(f < -.78, -.30, np.where(f < -.50, -.20, np.where(f < -.22, -.08, 0))))) + (n - .5) * .22 + .05 * np.sin(Y * 1.15 + n * 5) + np.clip(v / 37, 0, 1) * .10 - np.where((v > 30) & (v < 33.6), .14, 0) + np.where(v < 5, .04, 0); b = np.where(n > .56, 0, 1); b = np.where(v > 33.8, 3, b); b = np.where(v < 4.5 + (noise(w.w, 1, 15, 9, 86) - .5) * 2, 5, b)
    uu = np.arcsin(np.clip(u, -.999, .999)) * 11; zz = np.abs((uu / 1.7) % 2 - 1) * 1.7; b = np.where((np.abs(v - 24.6 - zz) < .5) | (np.abs(v - 23.6) < .3) | (np.abs(v - 27.4) < .3), 2, b); clay(w, m, a, b, air, 1., .20)
    cr = X - x - 5 * k - (line1(w.h, 17, 91)[:, None] - .5) * 13; z = m & (np.abs(cr) < np.interp(v, [7, 14, 33.5], [.6, 1.2, 3.])) & (v > 7); K = [mix(G[i], air) for i in (2, 4, 6)]; w.put(z, K[0]); w.put((shift(z, int(-o), 0, False) & m & ~z & (n > .45)), T[1, 5])
    cx_ = x + 5 * k + (line1(w.h, 17, 91) - .5) * 13                            # 裂缝在每一行的正中
    for c, a0, a1, tl in ((10.4, -4, 7, -1), (15.8, -8, 5, 2), (22.6, -5, 9, 1), (28.8, -9, 6, -2)):      # 锔钉：长短不一，有点歪，两头钉进缸里，底下一道影
        yy = int(round(y - c * k)); t = np.clip((X - cx_[yy] - a0) / (a1 - a0), 0, 1); q_ = (X >= cx_[yy] + a0) & (X <= cx_[yy] + a1); r_ = np.round(yy + tl * t); z = q_ & (Y >= r_) & (Y < r_ + 2) & m; w.put(q_ & (Y == r_ + 2) & m, T[0, 1]); w.put(z, K[0]); w.put(z & (Y == r_), T[3, 5])
        for e in (a0, a1): z = (np.abs(X - np.round(cx_[yy] + e)) < 1.1) & (np.abs(Y - yy - (tl if e == a1 else 0) - .5) < 1.6) & m; w.put(z, K[0]); w.put(z & (Y < yy + (tl if e == a1 else 0)), T[3, 6])
    # 门洞：一圈抹出来的泥边，左边接着光；往里先是墙的厚，再往里更深，看得见半只缸和一架梯子
    ar = lambda g_: (((X - x + 4 * k) / (3.8 * k + g_))**2 + (np.minimum(Y - y + 4.4 * k, 0) / (3.6 * k + g_))**2 < 1) & (v > 0)
    z = ar(0); z2 = ar(4) & m & ~z; dx_ = (X - x + 4 * k) / (3.8 * k); w.put(z2, T[3, 4]); w.put(z2 & (dx_ > .35), T[3, 2]); w.put(z2 & (dx_ < -.55), T[3, 6]); w.put(z2 & ~shift(z2, 1, 0, False) & (dx_ < 0), mix(RIM2, air)); w.put(z2 & shift(z, 1, 0, False) & (dx_ > 0), T[3, 1]); w.put(shift(ar(4), 2, 1, False) & m & ~ar(4), T[0, 2])
    in_ = ar(-3) & (Y < y + 9); w.put(z, mix(G[4], air)); w.put(z & (dx_ < -.1) & ~in_ & (Y > y - 5 * k), mix(G[6], air)); w.put(in_, mix(G[1], air)); w.put(in_ & (Y > y - 2.4 * k), mix(G[2], air)); w.put(in_ & (Y > y - .8 * k), mix(G[3], air))
    q_ = in_ & (((X - x + 1.6 * k) / 4.2)**2 + ((Y - y + 1.9 * k) / 4.6)**2 < 1); w.put(q_, mix(G[4], air)); w.put(q_ & ~shift(q_, 1, 0, False), mix(G[7], air))
    for a_ in (-6.4, -4.9): w.put(in_ & (np.abs(X - x - a_ * k - (y - Y) * .10) < .6), mix(G[4], air))
    w.put(in_ & (np.abs(X - x + 5.65 * k - (y - Y) * .10) < 2.2) & (np.mod(Y - y, 4) == 0), mix(G[4], air))
    # 缸口：前头一圈厚唇，上沿接光，底下压着影；里头是空的，黑，后沿只露一条；裂缝顶上磕掉一块
    LR = 11.9 * k; ql = (X - x) / LR; ei = np.sqrt(np.clip(1 - ql * ql, 0, 1)); yc = y - 36.4 * k; top_ = np.round(yc + 2.4 * ei); bot = np.round(yc + 9 + 1.6 * ei)
    lip = (np.abs(ql) < 1) & (Y >= np.round(yc - 3 * ei)) & (Y <= bot); w.a[(Y < yc + 6) & (np.abs(X - x) < LR + 6)] = 0; fl = ql * o; tn = np.clip(4 + (fl > .3) + (fl > .78) - (fl < -.15) - (fl < -.55) - (fl < -.84), 1, 6).astype(int)
    w.put(lip, T[3, 4]); [w.put(lip & (tn == i), T[3, i]) for i in range(1, 7)]; h_ = Y - top_; w.put(lip & (h_ >= 0) & (h_ < 2), T[3, 6]); w.put(lip & (h_ >= 0) & (h_ < 2) & (fl < -.3), T[3, 5]); [w.put(lip & (Y > bot - 3) & (tn == i), T[3, max(i - 2, 0)]) for i in range(1, 7)]
    hole = (np.hypot(ql / .93, (Y - yc) / 2.6) < 1) & (Y < top_); w.put(lip & (Y < top_), mix(RIM2, air)); w.put(hole, K[0]); w.put(lip & (Y == np.round(yc - 3 * ei)), mix(RIM, air)); nk = m & (Y > bot) & (Y <= bot + 3 + (n > .47) * 2); w.put(nk, T[0, 2]); w.put(nk & (fl > .45), T[0, 3]); w.put(nk & (fl < -.3), T[0, 1]); z = m & (Y > bot - 3) & (Y < bot + 9) & (np.abs(X - x - 5 * k - (line1(w.h, 17, 91)[:, None] - .5) * 13) < 2.6); w.put(z, K[0]); w.put(z & ~shift(z, -1, 0, False), T[1, 4])
    ch = x + 5.6 * k; z = lip & (Y >= top_ - 1) & (Y < top_ + 7) & (np.abs(X - ch - (noise(w.h, 1, 3, 9, 14)[0][:, None] - .5) * 2) < 7.5 - (Y - top_) * .75); w.put(z, K[0]); w.put(z & ~shift(z, -1, 0, False), T[3, 6]); w.put(z & ~shift(z, 0, -1, False) & (Y > top_ + 1), T[3, 3]); m = m & (Y > yc + 6) | lip
    bian(w, m, sx, air, 88, .30)
    ys = Y[:, :1]; Rm = lambda c, W_, y0, y1, v_, sd: _gan(w, x + np.interp((y - Y) / k, *zip(*c)) * k + (noise(w.h, 1, 13, 9, sd)[0][:, None] - .5) * 2.4, W_, y - y1 * k, y - y0 * k, K[v_], mix(RIM2, air), o)      # 架子：三根粗细不一的弯木杆，横档有长有短、有的歪了，绳子一道道缠着，搭一条板到缸口，挂着半张席子
    Rm([(0, 21.6), (18, 22.4), (36, 21.2)], 2, 0, 34, 2, 5); im = Image.new('L', (w.w, w.h)); dr = ImageDraw.Draw(im); P = lambda a, b: (x + a * k + w.off, y - b * k)
    for c, a0, a1, tl, W_ in ((3.2, 18.4, 26, .5, 2), (8.6, 17.6, 25.2, -.9, 1), (12.4, 19, 27, .3, 2), (17.8, 18, 25.6, 1.2, 1), (21.6, 18.6, 26.4, -.3, 2), (28.2, 17.4, 25, .6, 1), (32.6, 18.4, 26.6, -.8, 2)): dr.line([P(a0, c), P(a1, c + tl)], fill=1, width=W_)
    dr.line([P(6.6, 36.4), P(17, 36.6), P(26.6, 38.2)], fill=1, width=3); dr.line([P(24.6, 13), P(19, 21.8)], fill=1, width=1)
    for a, b_, c, d_, sg in ((19, 15.4, 25, 14.6, 1.6), (18.8, 25.6, 24.8, 26.4, 1.8), (19, 36, 24.6, 31, 1.2)): dr.line([P(a + (c - a) * t, b_ + (d_ - b_) * t - sg * 4 * t * (1 - t)) for t in np.linspace(0, 1, 9)], fill=2, width=1)
    z = np.array(im); w.put(z == 1, K[1]); w.put(edge(z == 1, 0, 1) & (noise(w.w, w.h, 7, 5, 8) > .42), mix(G[9], air)); w.put(z == 2, K[2])
    Rm([(0, 18.6), (14, 19.6), (28, 18.8), (40, 19.8)], 4, 0, 40, 1, 3); Rm([(0, 25.6), (12, 24.8), (26, 25.2), (37.4, 24)], 3, 0, 38, 1, 4)
    for a, b_ in ((19, 3.4), (25.4, 3.6), (19.6, 12.6), (24.8, 12.6), (19.2, 21.7), (25.2, 21.5), (19.2, 32.5), (24.6, 32), (19.6, 37), (24.2, 37.6)): q_ = (np.abs(X - x - a * k) < 2.4) & (np.abs(Y - y + b_ * k) < 1.6); w.put(q_, mix(lch(.60, .07, 62), air)); w.put(q_ & ~shift(q_, 0, 1, False), mix(lch(.76, .06, 72), air))      # 缠的绳
    q_ = (X > x + 19.6 * k) & (X < x + 27.6 * k) & (Y > y - 31.4 * k + (X - x - 20 * k) * .06) & (Y < y - 23.6 * k + 3 * np.sin(X * 1.7) - (X - x - 20 * k) * .22); g_ = noise(w.w, w.h, 1.6, 30, 12); w.put(q_, mix(lch(.60, .07, 64), air)); w.put(q_ & (g_ > .55), mix(lch(.68, .07, 68), air)); w.put(q_ & ((g_ < .3) | (X > x + 25.4 * k)), mix(lch(.48, .07, 56), air)); w.put(q_ & edge(q_, 0, 1), mix(RIM2, air)); l.lay(w)
def _gan(w, cx, W_, y0, y1, c, hi, o):
    """一根竖木杆：cx 是每行的中线，W_ 是粗细（下头粗一点），朝太阳那边一条亮。"""
    X, Y = w.grid(); r = np.maximum(1, np.round(W_ - (1 - np.clip((Y - y0) / (y1 - y0), 0, 1)) * W_ * .4)); a = np.round(cx - r / 2); z = (Y >= y0) & (Y <= y1) & (X >= a) & (X < a + r); w.put(z, c); w.put(z & ((X == a) if o < 0 else (X == a + r - 1)) & (r > 1), hi)
def dashi(l, x, y, sx, k=1.7, air=.42):
    """条纹大石头：一整块翻起来的彩色石头，夹层是弯的，右边悬着，底下掏空看得见后头；一道裂口，太阳从里头透过来。"""
    w = l.win(x - 105 * k, x + 92 * k); X, Y = w.grid(); u, v = (X - x) / k, (Y - y) / k; P = [(-98, 2), (-88, -9), (-70, -15), (-60, -27), (-44, -33), (-36, -47), (-14, -62), (12, -70), (38, -67), (60, -55), (76, -38), (82, -24), (84, -10)]
    top = np.interp(u[0], *zip(*P))[None] + ((line1(w.w, 13, 71) - .5) * 5 / k)[None]; low = np.interp(u[0], [-98, -52, -40, -18, 8, 30, 44, 58, 70, 83], [3, 3, -4, -14, -18, -14, -3, 5, -9, -25])[None] + (line1(w.w, 9, 73) - .5)[None] * 3; m = (u > -98) & (u < 82 + (line1(w.h, 7, 74)[:, None] - .5) * 5) & (v > top) & (v < low)
    q1 = np.hypot((u - 40) * .9, (v + 8) * 1.25); q2 = np.hypot((u + 52) * .85, (v - 4) * 1.5); q = np.where(q1 < q2 + 22, q1, q2 + 400) + (noise(w.w, w.h, 53, 25, 75) - .5) * 5; r = np.random.RandomState(76); e, c, last = [-20.], [], -1
    while e[-1] < 620:
        n = r.choice(6, p=[.22, .18, .2, .16, .12, .12])
        if n != last: e.append(e[-1] + r.uniform(2, 8.5) * (.6 if n in (2, 3) else 1.1)); c.append(n); last = n
    j = np.clip(np.searchsorted(e, q) - 1, 0, len(c) - 1); b = np.array(c)[j]; fr = (q - np.array(e)[j]); dt = (v - top) * k; o = np.sign(sx - x); g = noise(w.w, w.h, 15, 46, 81)
    a = .42 + .20 * np.exp(-dt / 16) + .16 * np.exp(-glow(X, Y, sx, 1, .8) / 120) + o * np.clip(u / 80, -1, 1) * .10 - np.where(fr < .8, .10, 0) + np.where(g > .66, .07, np.where(g < .33, -.08, 0)) + (fbm(w.w, w.h, 20, 7, 80) - .5) * .12 - np.clip(1 - (low - v) / 7, 0, 1) * .24
    z = np.abs(u - 13 - .10 * (v + 30) - (line1(w.h, 13, 77)[:, None] - .5) * 3.5); s = m & (z < 3.4 - np.clip((v + 50) / 40, 0, 1) * 3.0) & (v < -12); m &= ~s; clay(w, m, np.where(z < 5.5, a - .08, a), b, air, 1., .20, 2); w.put(shift(s, int(-o), 0, False) & m, mix(RIM, air)); w.put(shift(s, int(o), 0, False) & m, mix(RIM2, air)); bian(w, m, sx, air, 82, .44)
    e_ = (((X - x - 8 * k) / (74 * k))**2 + ((Y - y - 4 * k) / (4.6 * k))**2 + (noise(w.w, w.h, 13, 3, 78) - .5) * .5 < 1) & ~m; w.put(e_, mix(G[6], air)); D = mix(G[4], air)
    im = Image.new('1', (w.w, w.h)); dr = ImageDraw.Draw(im); fx, fy = x + 22 * k + w.off, y - 69 * k; dr.line([(fx, fy + 4), (fx, fy - 17)], fill=1); w.put(np.array(im), D)      # 旗会动，在 件.json 里（石旗）
    for q_, p in ((-26, 0), (-20, 1.8), (-15, .2), (2, 1.4), (7, .3), (31, 1.2), (37, 2.4)): z = ((X - x - q_ * k) / 3.4)**2 + ((Y - y - 1 - p * k) / 2.3)**2 < 1; z |= (np.abs(X - x - q_ * k + 3.4) < 1.2) & (np.abs(Y - y - p * k) < 1.2); w.put(z, D); w.put(edge(z), mix(RIM2, air))       # 荫里歇着的羊
    l.lay(w)
def qiao(l, x, y, sx, k=1.35, air=.32, east=False):
    """远处的集市，只在东头看见。画在 集市.py 的 远()；旗绳和炊烟会动，在 件.json 里。east = 只画石头东边那几间散开的土屋（沙尘_没有小集市 用）。"""
    import 集市 as J; m = J.远()
    if east: m[:, :134 - J.FAR[0]] = 0
    tie(l, m, FX + J.FAR[0], FY + J.V0)
FX, FY = 1314, 197                                    # 远处集市的 u=0, v=0 落在沙尘层的哪里
def maisha(l, x, y, sx, air=.22):
    """埋沙村：沙海里露出来的楼顶。画在 集市.py 的 村()，村子正中在 x。"""
    import 集市 as J; tie(l, J.村(), x - 95 + J.VIL[0], y + J.V0)
def yao(l, x, y, sx, air=.30):
    """两口馒头窑，一高一矮两根烟囱。烟是单独的图。"""
    w = l.win(x - 60, x + 60); X, Y = w.grid()
    for a, ww, h, sd in ((20, 15, 13, 3), (-12, 23, 20, 4)):
        cx = x + a; f = (X - cx) / ww * np.sign(sx - x); z = (np.hypot((X - cx) / ww, np.minimum(Y - y, 0) / h) < 1 + (noise(w.w, w.h, 6, 5, sd) - .5) * .06) & (Y < y + 4); ch = (np.abs(X - cx - ww * .62) < 2.6 - (y - Y) / h * .5) & (Y > y - h * YAN) & (Y < y + 3); cap = (np.abs(X - cx - ww * .62) < 3.4) & (np.abs(Y - y + h * YAN) < 1.3); al = z | ch | cap
        clay(w, al, .44 + np.where(f > .5, .15, np.where(f < -.4, -.10, 0)) + (fbm(w.w, w.h, 9, 4, sd) - .5) * .24, bands(w, sd + 60, (3, 6), 1.), air, 1., .2); w.put(cap, mix(G[6], air)); w.put(np.hypot((X - cx + ww * .15) / (ww * .26), np.minimum(Y - y, 0) / (h * .5)) < np.where(Y < y + 3, 1, 0), mix(G[2], air)); bian(w, al, sx, air, sd + 20, .36)
    l.lay(w)
YAN = 1.75; YX = 624; ZUI = [(YX - 12 + 14.3, 198 - 20 * YAN), (YX + 20 + 9.3, 198 - 13 * YAN)]            # 烟囱口在沙尘层的哪里
# ---------------------------------------------------------------- 整条的布置
# 放风筝的：大石头顶上那段平的，旗子右边。三个居民（头上长芽的小孩、叠石头的、背壳的）和一根木桩，手都收在身前。名 | 站在哪个 x | 图（h 亮边 b 身 d 暗 k 缝 s 线轴 l 叶子） | 线从图里哪一格出去
FANG = {'粉': (2269, ['l...l', '.lkl.', '.hbb.', 'hbbbd', 'bbbss', '.bbds', '.d.d.'], (4, 4)),
        '红': (2256, ['..hhb..', '.hbbbd.', '.bbbdd.', '..kkk..', 'hhbbbd.', '.bbbbss', '..kkkss', '.hbbbd.', 'hbbbbdd', '.ddddd.', '..d.d..'], (6, 5)),
        '橙': (2279, ['.h', '.b', 'ss', '.b', 'sb', 'ss', '.b', '.d'], (1, 2)),
        '黄': (2289, ['...hhhb...', '..hbkbbd..', '.hbbkbbdhb', '.bbkbbbkbb', 'hbbkbbkkbd', 'bbkbbbkbss', 'bbbbbdddss', '.dddddd...', '..d...d...'], (9, 5))}
FY = {}                                               # 每根线从层里哪一格出去
def fang(l, air=.30):
    C = dict(h=mix(RIM, air * .6), b=mix(G[7], air), d=mix(G[4], air), k=mix(G[3], air), s=mix(G[13], air), l=mix(G[9], air)); up = l.a[..., 3] > 0
    for n, (x, P, (i, j)) in FANG.items():
        x0 = x - len(P[0]) // 2; foot = [int(np.nonzero(up[:, x0 + c])[0][0]) for c in range(len(P[0])) if P[-1][c] != '.']; y0 = max(foot) - len(P) + 1; FY[n] = x0 + i, y0 + j      # 脚踩在石头上，低的那只脚也不悬空
        for r, w in enumerate(P):
            for c, ch in enumerate(w):
                if ch != '.': l.a[y0 + r, x0 + c] = (*C[ch], 255)
        for c in range(len(P[0])):                      # 坡上高的那只脚下头不留缝
            if P[-1][c] != '.':
                q = int(np.nonzero(up[:, x0 + c])[0][0])
                if q < y0 + len(P) - 1: l.a[q:y0 + len(P), x0 + c] = l.a[y0 + len(P) - 1, x0 + c]
def yuanpo():
    l = B('远坡'); S = lambda cx: sun(.42, cx); P = lambda *a, **k: liang(l, *shan(l, *a, **k))
    # ---- 镇西 cx -2060～-1700：冲满沟的大粘土山，山脚三根石柱
    s = S(-1960)
    P([(-60, 150), (0, 134), (30, 124), (58, 104), (84, 96), (106, 101), (128, 122), (160, 142), (184, 164), (214, 178), (250, 192), (300, 206)], 12, s, cap=6)
    zhu(l, 236, 190, 64, 14, 24, s, lean=.04, bite=(.44, .60, .14), cap=(1.35, .11, .32), foot=.95); zhu(l, 280, 198, 112, 8.5, 9, s, lean=-.15, bite=(.45, .35, .2), cap=None, thin=.22); zhu(l, 198, 192, 150, 9, 5, s, lean=.05, bite=(.70, .55, .25), cap=(1.7, .26, .15))
    P([(110, 214), (150, 194), (186, 180), (214, 177), (244, 186), (290, 194), (340, 204), (380, 205), (470, 209), (560, 210)], 47, s, v0=.44, th=(3, 7), s=20)
    # ---- 装车台、车马店 cx -1600～-950：大盐堆，后头一道斜着翻起来的矮梁
    P([(700, 212), (760, 196), (806, 176), (842, 170), (870, 180), (905, 186), (940, 196), (1010, 206), (1080, 212)], 63, S(-900), s=22, dip=-.20, air=.20, jag=6, v0=.48)
    yandui(l, 640, 203, S(-1300))
    # ---- 吊水架、河沟 cx -800～-250：大陶缸
    dagang(l, 930, 206, S(-650)); P([(820, 214), (880, 208), (930, 205), (990, 208), (1050, 202), (1110, 198), (1170, 204), (1260, 210), (1360, 214)], 71, S(-600), v0=.44, th=(3, 6), s=18, jag=5)
    # ---- 上街 cx -60～700：一座淡的尖山
    s = S(200); P([(1080, 214), (1160, 204), (1240, 190), (1290, 166), (1326, 120), (1346, 82), (1368, 58), (1392, 48), (1412, 52), (1440, 78), (1480, 122), (1540, 160), (1620, 192), (1720, 212)], 88, s, v0=.50, air=.26, th=(4, 10), s=30, cap=8)
    # ---- 晒场 cx 900～1500：埋在沙里的土楼
    maisha(l, 1872, 142, S(1450)); P([(1640, 214), (1706, 184), (1762, 140), (1804, 121), (1842, 132), (1880, 141), (1922, 134), (1960, 142), (2034, 184), (2104, 212)], 104, S(1300), v0=.62, air=.24, th=(9, 20), s=60, side=.08, cut=3, jag=3)
    # ---- 窑坡、烟囱、碎瓦坡 cx 1750～2800：条纹大石头
    P([(1930, 212), (2020, 200), (2120, 197), (2230, 198), (2360, 199), (2430, 201), (2500, 205), (2580, 211)], 121, S(2400), v0=.70, near=.18, air=.22, th=(6, 14), s=40, jag=3, side=.06, cut=3); dashi(l, 2206, 199, S(2420))
    P([(1900, 214), (1990, 208), (2060, 213), (2140, 214), (2300, 216), (2420, 212)], 125, S(2400), v0=.46, th=(3, 6), s=18, jag=4)
    # ---- 土坑、瓜地 cx 2900～3660：矮下去，给桥和钟楼让开；再往东一直是平的，接集市
    P([(2440, 214), (2530, 206), (2580, 196), (2624, 192), (2650, 199), (2710, 206), (2800, 209), (2900, 210), (l.w + 60, 210)], 133, S(3300), v0=.48, th=(3, 7), s=24, step=5, jag=5)
    fang(l); return l, 0
def jinpo():
    l = B('近坡'); S = lambda cx: sun(.70, cx); g = Tone(l.w, l.h); r = np.random.RandomState(7)
    M = [([(-40, 184), (30, 176), (74, 174), (104, 186), (150, 190), (180, 186), (226, 199), (295, 210), (375, 216), (475, 219), (600, 214), (740, 208), (820, 210)], 15, -1960, {}),
         ([(580, 216), (640, 210), (740, 204), (850, 196), (930, 186), (985, 184), (1030, 192), (1090, 206), (1180, 212), (1340, 214)], 29, -950, dict(dip=.22, s=30)),
         ([(1160, 216), (1290, 213), (1400, 213), (1480, 207), (1560, 200), (1600, 202), (1660, 208), (1840, 212)], 37, -350, dict(s=18)),
         ([(1680, 218), (1780, 206), (1880, 200), (1990, 204), (2120, 196), (2240, 203), (2380, 208), (2570, 212)], 43, 300, dict(step=6)),
         ([(2400, 218), (2540, 208), (2680, 200), (2800, 206), (2960, 198), (3100, 204), (3240, 209), (3460, 214)], 51, 1500, dict(dip=-.18, s=26)),
         ([(3280, 217), (3480, 214), (3640, 216), (3800, 213), (3960, 216), (4080, 210), (4170, 203), (4230, 202), (4300, 209), (4420, 214), (4600, 214), (l.w + 60, 214)], 59, 3300, dict(s=78, jag=4, th=(9, 19), fold=2., cut=1.2, side=.05, near=.17, v0=.27))]
    for pts, sd, cx, k in M:
        for x in np.arange(pts[0][0] + 60, pts[-1][0] - 30, 85) + r.uniform(-30, 30, len(np.arange(pts[0][0] + 60, pts[-1][0] - 30, 85))): 
            if x < l.w - 10: q = B('近坡', x - 40, x + 40); t = Tone(q.w, q.h); tuft(t, 40, np.interp(x, *zip(*pts)) + 2, 5, r.uniform(6, 12), 4, int(x) + 500, w0=1.8); q.put(t.M, G[3]); l.lay(q)
        liang(l, *shan(l, pts, sd, S(cx), **{**dict(v0=.22, near=.30, air=.05, th=(3, 7), s=22, fold=4., jag=7, R=120, side=.13), **k}))
    return l, 0
# ---------------------------------------------------------------- 能动的：各自成图，不画死在层上
def strip_(fs): return np.concatenate(fs, 1)
def che():
    """牛车：旧的剪影换成逆光。每张 4 帧，脸朝左。"""
    for n in '一二三':
        o = load(f'art/sand_town/背景/牛车{n}.png'); k = o[..., 3] > 127; L = rgb2lab(o[..., :3])[..., 0]; q = np.zeros(o.shape, np.uint8); C = [mix(G[i], .14) for i in (4, 5, 7, 9)]; i = np.digitize(L, (.50, .64, .80)); q[k] = np.concatenate([np.array(C, np.uint8), np.full((4, 1), 255, np.uint8)], 1)[i[k]]; q[k, 3] = 255; e = edge(k) & shift(k, 0, -1, False) & shift(k, 0, -2, False) & (np.arange(o.shape[1])[None] % 52 > 1); q[e, :3] = mix(lch(.84, .085, 64), .14); Image.fromarray(q).save(OUT_ / f'牛车{n}.png')
CW, CH = 84, 20
def chen():
    """车后头扬起来的沙：8 帧一圈。右下角贴着车轮，越往后越高、越散、越淡，到头碎成几片。"""
    D = [mix(c, 0) for c in ramp([(.68, .075, 38), (.77, .075, 50), (.88, .06, 68)], 3)]; F = []
    for f in range(8):
        im = np.zeros((CH, CW, 4), np.uint8); X, Y = np.meshgrid(np.arange(CW), np.arange(CH)); H_ = np.full((CH, CW), -9.); 
        for i in range(9):
            t = (i + f / 8) / 9; r_ = np.random.RandomState(i + 40); R = 1.4 + 6.2 * t**.7 * r_.uniform(.8, 1.15); cx = 3 + t * 74; cy = CH - 1 - R * .45 - 6 * t * r_.uniform(.5, 1.1); H_ = np.maximum(H_, (1 - np.hypot((X - cx) / (R * 1.5), (Y - cy) / R)) - np.clip(t - .55, 0, 1) * 1.1 * noise(CW, CH, 5, 3, i + 60))
        m = despeck(H_ > .06, 3); v = noise(CW, CH, 9, 3, 77) * .7 + (CH - Y) / CH * .5 - X / CW * .1; im[m, :3] = np.array(D, np.uint8)[np.digitize(v, (.40, .66))][m]; im[m, 3] = 255; F.append(im)
    Image.fromarray(strip_(F)).save(OUT_ / '牛车_沙.png')
SW, SH = 74, 112
def yan():
    """窑烟：16 帧一圈，一整股往上走，不是一粒一粒的。出口细，被风带着往右歪，越高越散，边是碎的，过半就断成一片片，到头没了。只比后头的天深一点点，别抢。位置在太阳东边：装车台到桥西头都不压太阳。"""
    D = np.array([mix(c, .30) for c in ramp([(.80, .055, 48), (.835, .055, 56), (.87, .055, 64), (.90, .052, 72)], 4)], np.uint8); N = 16
    for nm, k, sd in (('窑烟', 1., 3), ('窑烟_小', .62, 8)):
        F = []; P1, P2 = 56, 28; g1, g2 = [np.random.RandomState(sd + i).rand(n, 12) for i, n in enumerate((4, 4))]; g3 = np.random.RandomState(sd + 5).rand(8, 34)
        def per(g, per_, x, y, sx):                                              # 上下循环的噪声，每圈正好接上
            n = len(g); t = (y / per_ * n) % n; i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); u = np.clip(x / sx + (5 if g.shape[1] < 20 else 16), 0, g.shape[1] - 1.01); j = u.astype(int); h = u - j; h = h * h * (3 - 2 * h); return (g[i, j] * (1 - h) + g[i, j + 1] * h) * (1 - f) + (g[(i + 1) % n, j] * (1 - h) + g[(i + 1) % n, j + 1] * h) * f
        for f in range(N):
            X, Y = np.meshgrid(np.arange(SW) * 1., np.arange(SH) * 1.); up = (SH - 2 - Y) / k; t = np.clip(up / 104, 0, 1.2); a, b = Y + f * P1 / N, Y + f * P1 / N; c = 7 + (34 * t**1.7) * k + (per(g1, P1, X * 0 + 3, a, 9) - .5) * 15 * t; W_ = (1.7 + 11.5 * t**.85) * k * (.72 + .7 * per(g2, P2, X * 0 - 9, b, 9)); q = (X - c) / W_; e = per(g1, P1, X - c, a, 7) * .6 + per(g2, P2, X - c, b, 4) * .4; fi = per(g3, P2, X - c, b, 2.6)
            m = despeck((np.abs(q) + (e - .5) * 1.1 + (fi - .5) * (.35 + .9 * t) < 1 - np.clip(t - .34, 0, 1) * (.35 + 2.1 * e)) & (up >= 0) & (t < 1.02), 4); V = .34 + q * .22 + (e - .5) * .8 + t * .42; im = np.zeros((SH, SW, 4), np.uint8); im[m, :3] = D[clean(tone(np.clip(V, 0, .99), 4), 1, m)][m]; im[m, 3] = 255; F.append(im)
        Image.fromarray(strip_(F)).save(OUT_ / f'{nm}.png')
KN = 20                                               # 一圈多少帧
# 名 颜色 | 风筝心 | 线头在谁手里（FANG 里的名字，就是它自己的颜色） | 半长 半宽 | 头朝哪（度，0 朝上，正的往右倒） | 线垂多少 | 晃 (左右, 上下, 度) | 样子 | 尾巴几格、飘还是拖
KITE = [('红', (.66, .165, 32), (2332, 36), None, 10, 6.6, -14, 4, (2.2, 1.6, 5), '菱', 17, .5),
        ('黄', (.80, .13, 78), (2381, 71), None, 6.2, 4.6, 74, 4, (1.6, 2.4, 8), '菱', 10, .2),      # 侧过来了
        ('粉', (.74, .11, 12), (2394, 13), None, 7.4, 8.6, 20, 6, (2.6, 1.4, 4), '燕', 13, .75),
        ('橙', (.74, .14, 55), (2424, 38), None, 8.4, 5.4, 152, 8, (2.4, 3.2, 9), '菱', 15, -1.1)]     # 正往下栽，线松了
def zheng():
    """风筝：太阳从背后透过来，四只大小、朝向、样子都不一样。线从风筝一直拉到大石头顶上放风筝的手里（橙的那根拴在木桩上）；线头钉死，晃的是风筝，所以 件.json 里不再写「晃」。返回每只的位置。"""
    J = []
    if not FY: yuanpo()
    for i, (n, (L_, C_, h), (kx, ky), ax, a_, b_, deg, sag, (sx, sy, sd), kind, tn, tu) in enumerate(KITE):
        ax, ay = FY[n]; X0, Y0, W_, H_ = ax - 4, ky - 28, kx - ax + 34, abs(ay - ky) + 30 + sag * 2; F = []; col = [np.array(mix(lch(L_ + d, C_ * k, h), .06), np.uint8) for d, k in ((-.14, 1), (-.05, 1), (.05, .95), (.13, .7))]; ln = np.array(mix(G[5], .34), np.uint8); X, Y = np.meshgrid(np.arange(W_) + X0 + .5, np.arange(H_) + Y0 + .5)
        for f in range(KN):
            t = 2 * np.pi * f / KN; im = np.zeros((H_, W_, 4), np.uint8); cx, cy = kx + sx * np.sin(t + i), ky + sy * np.sin(2 * t + i * 1.7); A = np.radians(deg + sd * np.sin(t + i + 1.2)); nx, ny = np.sin(A), -np.cos(A)
            def dot(P, c):
                for x, y in P:
                    x, y = int(np.floor(x)) - X0, int(np.floor(y)) - Y0
                    if 0 <= x < W_ and 0 <= y < H_: im[y, x] = (*c, 255)
            T = np.linspace(0, 1, 260); s_ = sag * (1 + .10 * np.sin(t + i + .6)); dot(zip(ax + (cx - ax) * T + s_ * .35 * T * (1 - T) * 4, ay + (cy - ay) * T + s_ * T * (1 - T) * 4 * .8), ln)   # 线：往下坠一点弧
            u, v = (X - cx) * nx + (Y - cy) * ny, (X - cx) * -ny + (Y - cy) * nx                                            # u 朝头，v 朝右
            if kind == '菱': w = np.where(u > a_ * .28, (a_ - u) / (a_ * .72), (u + a_) / (a_ * 1.28)) * b_; m = (np.abs(v) < w) & (np.abs(u) < a_)
            else: q = np.clip(np.abs(v) / b_, 0, 1); m = (np.abs(v) < b_) & (u < a_ * (1 - 1.05 * q)) & (u > -a_ * .55 + a_ * .55 * np.abs(np.sin(q * np.pi * 1.0)) - a_ * .3 * q)      # 燕子：两翼往后掠，后沿有缺
            tx, ty = cx - nx * a_ * (.95 if kind == '菱' else .5), cy - ny * a_ * (.95 if kind == '菱' else .5); r = np.arange(0, tn, .5); wv = np.sin(r * .62 - t * 2 + i) * np.minimum(r * .16, 1.7); gx, gy = (tu, 1 - .35 * abs(tu)) if tu > -1 else (.42, -.95); z = np.hypot(gx, gy); gx, gy = gx / z, gy / z; k0 = np.exp(-r / 4.); px_, py_ = tx + gx * r - gy * wv - nx * 2 * (1 - k0), ty + gy * r + gx * wv - ny * 2 * (1 - k0); dot(zip(px_, py_), col[0])
            for j in range(8, len(r), 9): dot([(px_[j] + gy * d, py_[j] - gx * d) for d in (-1.4, 0, 1.4)], col[1 + j // 9 % 2])
            im[m, :3] = np.where((v < 0)[..., None], col[1], col[2])[m]; im[m, 3] = 255; im[m & (np.abs(v) < .55), :3] = col[0]
            if kind == '菱': im[m & (np.abs(u - a_ * .28) < .5) & (v < 0), :3] = col[0]
            e = edge(m) & (v * (1 if deg < 90 else -1) > 0) & (shift(m, 0, 1, False) != m); im[e & m, :3] = col[3]; F.append(im)
        o = np.stack(F)[..., 3].any(0); ys, xs = np.nonzero(o); x1, x2, y1, y2 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; assert y1 > 0 and x2 < W_, (n, '框小了'); Image.fromarray(strip_([q[y1:y2, x1:x2] for q in F])).save(OUT_ / f'风筝_{n}.png'); J.append(dict(名=f'风筝_{n}', 层='远坡', 帧宽=int(x2 - x1), 帧高=int(y2 - y1), 帧数=KN, 毫秒=150, x=int(X0 + x1), y=int(Y0 + y1), 开始帧=i * 5))
    return J
def niao():
    """很远的鸟，6 帧：扇四下、滑两下。脸朝右，往左飞要翻。"""
    F = ['.#...#.|..#.#..|...##..|.......', '.......|##.#.##|..###..|.......', '.......|...##..|.##.##.|#.....#', '.......|##.#.##|..###..|.......', '.......|#.....#|.#####.|.......', '.......|#.....#|.#####.|.......']; c = mix(G[4], .12); o = []
    for f in F: im = np.zeros((4, 7, 4), np.uint8); [im.__setitem__((y, x), (*[int(v) for v in c], 255)) for y, w in enumerate(f.split('|')) for x, ch in enumerate(w) if ch == '#']; o.append(im)
    Image.fromarray(strip_(o)).save(OUT_ / '远鸟.png')
def ren():
    """赶路的人和牵驴的、近处和远处集市的旗、远处的炊烟、大石头上的旗。画在 集市.py，这里裁掉空边、拼成横条。返回 (跟着层走的, 要跟着沙尘一起淡的)。"""
    import 集市 as J
    def cut(fs, nm):
        a = np.stack(fs); on = a[..., 3].any(0); ys, xs = np.nonzero(on); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; Image.fromarray(strip_([f[y0:y1, x0:x1] for f in fs])).save(OUT_ / f'{nm}.png'); return dict(名=nm, 帧宽=int(x1 - x0), 帧高=int(y1 - y0), 帧数=len(fs)), int(x0), int(y0)
    A, C = [], []; d, a, b = cut([J.旗(f) for f in range(J.NF)], '集市_旗'); A.append(dict(**d, 层='远坡_东', 毫秒=110, x=NX + J.U0 + a, y=NY + J.V0 + b, 开始帧=0))
    d, a, b = cut([J.石旗(f) for f in range(J.NF)], '石头_旗'); A.append(dict(**d, 层='远坡', 毫秒=110, x=2244 + a, y=62 + b, 开始帧=0))
    d, a, b = cut([J.远旗(f) for f in range(J.NF)], '远集市_旗和烟'); C.append(dict(**d, 层='沙尘', 毫秒=130, x=FX + J.FAR[0] + a, y=FY + J.V0 + b, 开始帧=0))
    for n, u, v, fl, ms in (('牵驴', -96, 1.6, 1, 300), ('袍子', -40, 2.1, 1, 240), ('挑担', 20, 1.8, 0, 260), ('背筐', 104, 1.4, 0, 320), ('牛车', -10, 3.0, 1, 280), ('牛车', 168, 2.4, 0, 300)):      # 快慢不一样，走着走着前后就变了
        f = J.路人(n); Image.fromarray(strip_(f)).save(OUT_ / f'赶路_{n}.png'); C.append(dict(名=f'赶路_{n}', 帧宽=f[0].shape[1], 帧高=8, 帧数=4, 层='沙尘', 毫秒=ms, 像素每秒=v, 走='桥路', 从到=[FX - 148, FX + 240], 翻=fl, 例x=FX + u, 开始帧=len(C)))
    P = [[int(FX + u), round(float(FY + J.t2(u) - 2.2 * (-8 < u < 100)) - 1, 1)] for u in range(-150, 251, 4)]; return A, C, P
NX, NY = 3236, 207                                    # 近处集市的 u=0, v=0 落在远坡层的哪里（赶集.py 的 远坡_东）
def jian():
    """能动的件和路，写进 件.json、路.json。"""
    che(); chen(); yan(); Z_ = zheng(); niao(); A_, C_, P_ = ren(); w = B('沙尘').w; c = lu(w); X = lambda cx, sx: int((cx - CX0) * .22 + sx); J = []
    for n, x, fl in (('一', 300, 0), ('三', 372, 0)):      # 只剩西边去盐堆的。东边的比新集市的桥洞还高，换成 路人() 里的小牛车
        k = dict(层='沙尘', 毫秒=240, 像素每秒=5, 走='路', 从到=[-60, 860] if not fl else [900, w - 60], 翻=fl, 例x=x); J.append(dict(名='牛车_沙', 帧宽=CW, 帧高=CH, 帧数=8, **{**k, '毫秒': 130}, 跟着=f'牛车{n}', 差x=44 if not fl else 8 - CW)); J.append(dict(名=f'牛车{n}', 帧宽=52, 帧高=24, 帧数=4, **k))
    J.sort(key=lambda q: q['名'] != '牛车_沙')                                  # 沙都画在车后头，不盖住后面那辆
    for i, (x, y) in enumerate(ZUI): J.append(dict(名=('窑烟', '窑烟_小')[i], 层='沙尘', 帧宽=SW, 帧高=SH, 帧数=16, 毫秒=150, x=round(x) - 7, y=round(y) - SH + 2, 开始帧=i * 5))
    J += Z_
    r = np.random.RandomState(5)
    for i in range(9): J.append(dict(名='远鸟', 层='远坡', 帧宽=7, 帧高=4, 帧数=6, 毫秒=130 + int(r.randint(0, 5)) * 10, 开始帧=int(r.randint(0, 6)), 绕=dict(心=[int(972 + r.uniform(-5, 5)), int(68 + r.uniform(-24, 22))], 半径=[int(r.uniform(36, 62)), int(r.uniform(9, 24))], 几秒一圈=round(float(r.uniform(17, 24)), 1), 起点=round(float((r.uniform(0, 1)) % 1), 3))))
    (OUT_ / '件.json').write_text(json.dumps(dict(说明='层 = 贴在哪一层前面，速度跟那层一样；写了「速」的用自己的。走=路 的 x 从「从到」一头到另一头再绕回来，脚底查 路.json；翻=1 往右走，图左右翻。牛车_沙 跟着前面那辆车，x = 车的 x + 差x，沙全部先画、车后画，翻的规矩一样。晃 = [左右像素, 上下像素, 几秒一圈]。绕 = 沿扁圆飞：t = 起点 + 秒/几秒一圈，x = 心x + 半径x·cos(2πt)，y = 心y + 半径y·sin(2πt)，这是图的正中；sin<0 是后半圈，画在这一层的后面，会被大缸挡住；cos 在变小就是往左飞，图左右翻。例x 只是拼图时摆的位置。件_跟着淡 = 格式一样，但是这几件属于远处那座小集市，它那一层（沙尘）淡掉时要跟着一起淡，不然旗和人会悬在空地上；走=桥路 查 路.json 的「桥路」。', 件=J + A_, 件_跟着淡=C_), ensure_ascii=False, indent=1))
    (OUT_ / '路.json').write_text(json.dumps(dict(说明='沙尘层图里的坐标 [x, y]。路 = 赶集路，牛车走；桥路 = 上桥、过桥、下桥，赶路的人走。y 是脚底踩的那一行（按 cy=181 的行号，不用再减 层.y）', 路=[[int(x), round(float(c[x]), 1)] for x in range(0, w, 10)], 桥路=P_), ensure_ascii=False))
LAY = dict(天=tian, 云丝=yunsi, 远山=yuanshan, 沙尘=shachen, 远坡=yuanpo, 光晕=guangyun, 近坡=jinpo)
def one(n): l, y = LAY[n](); a = l.a; ys = np.nonzero(a[..., 3].any(1))[0]; t = 0 if n in ('天', '光晕', '云丝') else int(ys[0]); a = a[t:]; assert set(np.unique(a[..., 3])) <= {0, 255}; Image.fromarray(a).save(OUT_ / f'{n}.png'); return n, y + t, a.shape
if __name__ == '__main__':
    OUT_.mkdir(parents=True, exist_ok=True); w = [n for n in LAY if n in sys.argv[1:]] or list(LAY)
    from multiprocessing import get_context
    with get_context('fork').Pool(4) as p: R = {n: (y, s) for n, y, s in p.map(one, w)}
    jian()
    f = OUT_ / '层.json'; old = {q['名']: q for q in json.loads(f.read_text())['层']} if f.exists() else {}
    for n, (y, s) in R.items(): old[n] = dict(名=n, 速=SPD[n], x=0, y=y, 宽=s[1], 高=s[0], **({'叠亮': True} if n in ('光晕', '云丝') else {}))
    f.write_text(json.dumps(dict(说明='屏幕位置 = (x - round((cx+2060)*横), y - round((cy-181)*竖))。cx cy 是镜头左上角（槐树下坐标）。从后往前；叠亮 = 加法。', 层=[old[n] for n in LAY if n in old]), ensure_ascii=False, indent=1)); print(R)
