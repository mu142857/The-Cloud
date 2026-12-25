"""集市后排那一溜帐篷重画（12-25，sand-far）。原来一顶就是一块粉加一道线，像纸片。每顶的位置、高低、大小照原来的总名单，图的框也一样，换图就行。
布怎么走：杆子顶着的地方拱起来，两根杆子当中垂下去；太阳在左，左边亮右边暗；檐口有一线布边的厚度，底下一道影。墙根堆着货。整排还是淡的，深浅只在一小段里走。
  python3 -B -W ignore 后排帐篷.py     → art/sand_town/集市街上/后排帐篷/后摊_*.png、总图.png"""
import sys, json; from pathlib import Path; import numpy as np; from PIL import Image
H = Path(__file__).resolve().parent; 云 = H.parents[2]; 出 = 云 / 'art/sand_town/集市街上/后排帐篷'; sys.path.insert(0, str(H.parent / '凉沟')); from 铺 import rgb2lab, lab2rgb
数 = json.loads((H / '后排帐篷.json').read_text()); X0, Y0, W, HH = 6180, 195, 3560, 215; 街 = np.array(数['街'])      # 街 = 每个 x 街面在第几行，从 X0 起
Y, X = np.mgrid[Y0:Y0 + HH, X0:X0 + W].astype(float); B = 街[None, :W] + 1
L = np.zeros((HH, W)); 料 = np.zeros((HH, W), int); 有 = np.zeros((HH, W), bool)
# 料子：0 粉布 1 土黄布 2 旧红布 3 灰褐布 4 木和绳 5 陶 6 草编 7 洞里
色 = np.array([[.071, 44], [.069, 50], [.073, 41], [.061, 48], [.064, 49], [.074, 44], [.065, 56], [.060, 45]])
def 波(n, 格, sd): r = np.random.default_rng(sd); k = np.r_[-格, np.cumsum(r.uniform(.5, 1.5, int(n / 格 * 3) + 9) * 格)]; return np.interp(np.arange(n), k, r.uniform(-1, 1, len(k)))
def 放(m, l, 材): m = m & (Y <= B); L[m] = np.broadcast_to(l, L.shape)[m]; 料[m] = 材; 有[m] = True; return m
def 加(m, d): m = m & 有; L[m] += np.broadcast_to(d, L.shape)[m]
def 线(x0, y0, x1, y1, l=.56, 材=4, 垂=0., 宽=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) * 2 + 2; u = np.linspace(0, 1, n); x = np.round(x0 + (x1 - x0) * u - X0).astype(int); y = np.round(y0 + (y1 - y0) * u + 垂 * 4 * u * (1 - u) - Y0).astype(int)
    for d in range(宽): i = (x + d >= 0) & (x + d < W) & (y >= 0) & (y < HH); L[y[i], x[i] + d] = l + (.03 if 宽 > 1 and d == 0 else 0); 料[y[i], x[i] + d] = 材; 有[y[i], x[i] + d] = True
def 罐(x, y, r, h, l=.60):
    v = (y - Y) / h; 宽 = r * np.interp(v, [0, .12, .45, .75, .84, .9, 1], [.55, .75, 1, .62, .45, .6, .6]); u = (X - x) / 宽; m = 放((np.abs(u) < 1) & (v >= 0) & (v <= 1), l, 5); 加(m & (u < -.35), .030); 加(m & (u > .30), -.032); 加(m & (v > .82) & (v < .90), -.03)
def 袋(x, y, r, h, l=.63, 材=1):
    v = (y - Y) / h; 宽 = r * np.interp(v, [0, .15, .5, .78, .86, 1], [.9, 1, .92, .5, .28, .55]); u = (X - x - 1.2 * np.sin(v * 3 + x)) / 宽; m = 放((np.abs(u) < 1) & (v >= 0) & (v <= 1), l, 材); 加(m & (u < -.25), .026); 加(m & (u > .40), -.032); 加(m & (np.abs(v - .82) < .06), -.05); 加(m & (np.abs(u - .1 - .5 * (.8 - v)) < .10) & (v < .75), -.022)
def 箱(x, y, w, h, l=.585):
    m = 放((X >= x) & (X < x + w) & (Y > y - h) & (Y <= y), l, 4); 加(m & (Y <= y - h + 1), .045); 加(m & (np.mod(y - Y, 5) < 1), -.035); 加(m & ((X < x + 2) | (X >= x + w - 2)), .018); 加(m & (X >= x + w - 1), -.05)
def 卷(x, y, w, r, l=.65, 材=2):
    m = 放((X >= x) & (X < x + w) & (np.abs(Y - y + r) <= r), l, 材); v = (Y - y + r) / r; 加(m & (v < -.3), .030); 加(m & (v > .35), -.040); 加(m & (np.mod(X - x, max(w // 2, 5)) < 1.5), -.045)
def 篮(x, y, r, h, l=.61):
    v = (y - Y) / h; 宽 = r * (.74 + .26 * np.clip(v, 0, 1)); u = (X - x) / 宽; m = 放((np.abs(u) < 1) & (v >= 0) & (v <= 1), l, 6); 加(m & (np.mod(X + 2 * (np.mod(Y, 4) < 2), 4) < 2) & (v < .85), -.020); 加(m & (v >= .85), .035); 加(m & (u > .45), -.030); 鼓 = ((X - x) / (r * .82)) ** 2 + ((Y - y + h) / 4) ** 2 < 1; q = 放(鼓 & (Y < y - h + 1), .64, 1); 加(q & (X > x + 1), -.025)
def 货(x, y, r, k, 大=1.):
    """k 挑一样货，脚在 y"""
    j = k % 7
    if j == 0: 罐(x, y, 6 * 大, 15 * 大); 罐(x + 9, y, 4 * 大, 10 * 大, .57)
    elif j == 1: 袋(x, y, 7 * 大, 13 * 大); 袋(x + 9, y, 6 * 大, 10 * 大, .60, 3)
    elif j == 2: 箱(int(x - 7), y, 14, 9, .585); 箱(int(x - 4), y - 9, 11, 7, .60)
    elif j == 3: 卷(int(x - 9), y, 18, 3, .63, 2); 卷(int(x - 7), y - 6, 15, 2.6, .66, 1)
    elif j == 4: 篮(x, y, 8 * 大, 9 * 大)
    elif j == 5: 袋(x, y, 8 * 大, 11 * 大, .61, 3); 罐(x - 9, y, 4, 9, .58)
    else: 篮(x - 3, y, 6, 8); 卷(int(x + 2), y, 12, 3, .64, 0)
def 口(m, l=.525):      # 掀开的地方：里头暗，越往下越借到一点地上的光
    m = 放(m, l, 7); 加(m & (Y > B - 5), .020); return m
def 褶(φ, 份, sd, 深=1.):
    """一幅幅布缝起来，每幅当中往里凹：左半幅背着光一点，右半幅吃光；缝上一线亮"""
    缝 = np.cumsum(np.r_[0, np.random.default_rng(sd + 90).uniform(.55, 1.6, 份)]); 缝 = 缝 / 缝[-1]; v = np.clip((φ + 1) / 2, 0, .9999); k = np.searchsorted(缝, v, side='right') - 1; f = (v - 缝[k]) / (缝[k + 1] - 缝[k]); r = np.random.default_rng(sd).uniform(.5, 1.5, 40)[np.clip(k + 5, 0, 39).astype(int)]
    return 深 * r * np.select([f < .10, f < .34, f < .62], [.020, -.004, -.016], .004), f, k
def 垂檐(n, k, f, u):
    """檐口往下坠多少：有的几乎是直的、当中整个沉一点，有的一幅幅垂着，深浅不一，有的磨破了参差不齐"""
    r = np.random.default_rng(n + 40); 深 = r.uniform(.4, 1.5, 12)[np.clip(k, 0, 11).astype(int)]; 样 = n % 4
    if 样 == 0: return 3.0 * np.cos(u * 1.5 + r.uniform(-.5, .5)) + .8 * np.sin(np.pi * f)
    if 样 == 1: return 2.8 * 深 * np.sin(np.pi * f)
    if 样 == 2: return 1.6 * np.sin(u * 4 + n) + 1.4 * 波(W, 4, n)[None] * (np.abs(u) < 1)
    return 1.6 * 深 * np.sin(np.pi * f) + 2.2 * u * (1 if n % 8 < 4 else -1)
def 檐(m, 线y, 厚影=5):
    """布边：一线亮、一线暗的厚度，底下落一道影，影边跟着檐口弯"""
    加(m & (np.abs(Y - 线y) < .5), .034); 加(m & (Y - 线y >= .5) & (Y - 线y < 1.5), -.085); 加(m & (Y - 线y >= 1.5) & (Y - 线y < 厚影), -.040); 加(m & (Y - 线y >= 厚影) & (Y - 线y < 厚影 + 2), -.018)
def 补丁(m, x, y, w, h, 斜, d):
    q = m & (np.abs(X - x + 斜 * (Y - y)) < w) & (np.abs(Y - y - 斜 * (X - x)) < h); 边 = q & ~((np.abs(X - x + 斜 * (Y - y)) < w - 1) & (np.abs(Y - y - 斜 * (X - x)) < h - 1)); 加(q, d); 加(边 & (np.mod(X + Y, 3) < 1.5), -.045)
def 墙褶(m, u, n, hw):
    r = np.random.default_rng(n + 7); 边 = np.cumsum(np.r_[-1.3, r.choice((.10, .17, .30, .46), 14) * r.uniform(.8, 1.25, 14)]); v = u + .03 * np.sin(Y / 9 + n); k = (np.searchsorted(边, v) - 1).clip(0, 13); f = (v - 边[k]) / (边[k + 1] - 边[k]); 深 = r.uniform(.3, 1.3, 14)[k]      # 竖褶宽窄不一，有的深有的浅
    加(m, 深 * np.select([f < .14, f < .60, f < .84], [.022, .002, -.026], -.010)); 加(m & (u > .25), -.018); 加(m & (u < -.55), .014); 加(m & (Y > B - 3), -.030)
def 门脸(q, x, b, 高, 宽, 式, n, 亮):
    """式 0 帘子撩一边 1 垂着留道缝 2 两边拢起 3 往上卷了绑着"""
    w = 宽 * np.clip((Y - (b - 高)) / (高 * .5), 0, 1) ** .5; m = q & (np.abs(X - x) <= w) & (Y > b - 高)
    if 式 == 1: 加(q & (np.abs(X - x - (b - Y) * .08) < .8) & (Y > b - 高), -.075); 加(q & (np.abs(X - x - 1.6 - (b - Y) * .08) < .8) & (Y > b - 高), .030); return
    口(m); 货(x + (3 if n % 2 else -2), b - 1, 5, n * 3 + 式, .72)
    if 式 == 3: 卷r = q & (np.abs(X - x) <= 宽 + 1) & (np.abs(Y - (b - 高 + 1)) <= 2.4); 放(卷r, 亮, n % 3); 加(卷r & (Y > b - 高 + 1.5), -.045); 加(卷r & (np.abs(np.abs(X - x) - 宽 * .5) < .8), -.06); return
    for e in ((-1,) if 式 == 0 else (-1, 1)):
        腰 = np.abs((Y - (b - 高 * .42)) / (高 * .55)); 厚 = 1.4 + 3.0 * np.clip(腰, 0, 1); z = q & (np.abs(X - x - e * 宽 * np.clip(1.05 - .25 * 腰, 0, 1)) < 厚 * .62) & (Y > b - 高); 放(z, 亮, n % 3); 加(z & (X > x + e * 宽), -.030); 加(z & (np.abs(Y - (b - 高 * .42)) < .8), -.055)
def 尖顶(n, c, yp, hw, 歪, b, 材, 花):
    H_ = b - yp; tx = c + 歪; t = (Y - yp) / H_; 檐t = .60; 份 = 5 + n % 2; 中 = c + 歪 * np.clip(1 - t, 0, 1); 宽 = hw * np.where(t < 檐t, .05 + .97 * np.clip(t / 檐t, 0, 1) ** 1.18, 1.02); u = (X - 中) / 宽; φ = np.arcsin(np.clip(u, -1, 1)) / (np.pi / 2); d, f, k = 褶(φ, 份, n)
    角 = 花 == '塌角'; 侧 = 1 if n % 2 else -1; 檐y = yp + H_ * 檐t + 垂檐(n, k, f, φ) + (np.clip((φ * 侧 - .30) / .55, 0, 1) ** 1.4 * H_ * .42 if 角 else 0)
    墙m = (np.abs(X - c) <= hw * .92) & (Y > 檐y) & (Y <= b + 6); 墙m = 放(墙m, .612, 材); 墙褶(墙m, (X - c) / hw, n, hw)
    开 = 花 == '半卷'
    if 开:      # 一段墙卷到檐下绑着，露出里头的货
        a0, a1 = sorted((c + 侧 * hw * .02, c + 侧 * hw * .80)); 口(墙m & (X > a0) & (X < a1)); [货(x, b - 1, 6, n + i, .9) for i, x in enumerate(np.arange(a0 + 8, a1 - 5, 15))]; z = 墙m & (X > a0 - 1) & (X < a1 + 1) & (Y - 檐y > 2) & (Y - 檐y < 7); 放(z, .650, 材); 加(z & (Y - 檐y > 4.6), -.045); 加(z & (np.mod(X - a0, (a1 - a0) / 2.01) < 1.4), -.06); 线(a0, b - H_ * .38, a0, b, .57, 4, 0, 2); 线(a1, b - H_ * .38, a1, b, .55, 4, 0, 2)
    elif n % 3 != 2 or not 角: 门脸(墙m, c - 侧 * hw * .22, b, min(24, H_ * .36), 5 + n % 3, n % 4, n, .655)
    顶 = (np.abs(X - 中) <= 宽) & (Y >= yp) & (Y <= 檐y); 影m = 顶 & (Y <= B); 放(顶, .734, 材); 加(影m, d * np.clip(t / 檐t * 1.3, .25, 1)); 加(影m, np.select([φ < -.62, φ < -.18, φ < .22, φ < .60], [.012, .034, .008, -.022], -.046)); 加(影m & (t < .16), -.012); 加(影m & (t > .16) & (t < .30) & (φ < .2), .012)
    if 花 == '条': 加(影m & (np.mod(k, 2) == 0), -.030)
    if 花 == '补': 补丁(影m, 中 - hw * .26, yp + H_ * .40, 5, 4, .15, .034); 补丁(影m, 中 + hw * .38, yp + H_ * .49, 4, 3.4, -.1, -.034)
    if 角: 加(影m & (φ * 侧 > .30) & (np.mod((Y - 檐y) + 3 * np.sin(X / 6), 7) < 2), -.030); 线(c + 侧 * hw * .55, b - H_ * .30, c + 侧 * hw * 1.02, b - H_ * .44, .56, 4, 0, 2)
    檐((np.abs(X - 中) <= 宽) & 有 & (Y <= B), 檐y); 线(tx - 1, yp - 6, tx - 1, yp + 1, .565, 4, 0, 2); 加((np.abs(Y - yp - 4) < 1) & (np.abs(X - tx) < 4) & 顶, -.060)      # 杆头、顶上扎布的绳
    for e in (-1, 1):
        if not (角 and e == 侧): 线(c + e * hw * .98, yp + H_ * 檐t + 1, c + e * (hw + 9), b, .600, 4, 1.5)
def 长脊(n, c, yp, hw, 歪, b, 材, 花):
    H_ = b - yp; r = .52; t = (Y - yp) / H_; 中 = c + 歪 * np.clip(1 - t, 0, 1); 檐t = .55; 宽 = hw * np.where(t < 檐t, r + (1.02 - r) * np.clip(t / 檐t, 0, 1) ** 1.12, 1.02); u = (X - 中) / 宽; v = (X - 中) / hw; 沉 = 6 + n % 3; 脊y = yp + 沉 * np.clip(1 - (v / r) ** 2, 0, 1); 杆 = [中 - hw * r, 中 + hw * r]
    _, f, k = 褶(np.clip(u, -1, 1), 4, n); 侧 = 1 if n % 2 else -1; 角 = 花 == '塌角'; 檐y = yp + H_ * 檐t + 垂檐(n + 3, k, f, u) + (np.clip((u * 侧 - .25) / .6, 0, 1) ** 1.4 * H_ * .46 if 角 else 0)
    墙m = 放((np.abs(X - c) <= hw * .95) & (Y > 檐y) & (Y <= b + 6), .606, 材); 墙褶(墙m, (X - c) / hw, n, hw)
    if 花 == '半卷':
        a0, a1 = c - hw * .70, c + hw * .55; 口(墙m & (X > a0) & (X < a1)); [货(x, b - 1, 6, n * 2 + i, .9) for i, x in enumerate(np.arange(a0 + 9, a1 - 6, 17))]; z = 墙m & (X > a0 - 1) & (X < a1 + 1) & (Y - 檐y > 2) & (Y - 檐y < 7.5); 放(z, .648, 材); 加(z & (Y - 檐y > 4.8), -.045); 加(z & (np.mod(X - a0, (a1 - a0) / 3.01) < 1.4), -.06); [线(x, b - H_ * .42, x, b, .565, 4, 0, 2) for x in (a0, (a0 + a1) / 2, a1)]
    else: 门脸(墙m, c - 侧 * hw * .30, b, min(27, H_ * .40), 6 + n % 3, n % 4, n, .655)
    顶 = (np.abs(X - 中) <= 宽) & (Y >= 脊y) & (Y <= 檐y); 顶 = 放(顶, .730, 材); 加(顶, np.select([u < -.72, u < -.30, u < .25, u < .66], [.014, .030, .004, -.018], -.046))
    for j, p in enumerate(杆):      # 杆子把布顶起来：从杆头往下散开几道绷紧的褶，离杆头越远越浅
        dx, dy = X - p, Y - yp; a = np.arctan2(dx, dy + 2); s = np.hypot(dx, dy); g = np.mod(a / .30 + n * .3 + j * .5, 1); 近 = np.clip(1.1 - s / (H_ * .72), 0, 1); q = 顶 & (np.abs(a) < 1.05) & ((dx < hw * r) if j == 0 else (dx > -hw * r)); 加(q & (g < .24), .022 * 近); 加(q & (g > .55), -.026 * 近)
    垂 = (Y - 脊y) - 5 * (v / r) ** 2; 加(顶 & (np.abs(v) < r * .86) & (垂 > 5) & (垂 < 8), -.022); 加(顶 & (np.abs(v) < r * .66) & (垂 > 12) & (垂 < 14.5), -.018); 加(顶 & (np.abs(v) < r * .8) & (垂 >= 8) & (垂 < 10), .014)      # 当中兜下来的弧
    if 花 == '条': 加(顶 & (np.mod(np.floor((u + 1) * 5), 2) == 0), -.028)
    if 花 == '补': 补丁(顶, c + hw * .12, yp + H_ * .36, 7, 5, .08, -.030); 补丁(顶, c - hw * .50, yp + H_ * .44, 4, 4, -.12, .034)
    if 角: 加(顶 & (u * 侧 > .25) & (np.mod((Y - 檐y) + 3 * np.sin(X / 7), 8) < 2.2), -.030)
    加(顶 & (Y - 脊y < 1.2), .034); 檐((np.abs(X - 中) <= 宽) & 有 & (Y <= B), 檐y); [线(c + 歪 + e * hw * r - 1, yp - 5, c + 歪 + e * hw * r - 1, yp + 1, .565, 4, 0, 2) for e in (-1, 1)]
    for e in (-1, 1):
        if not (角 and e == 侧): 线(c + e * hw, yp + H_ * 檐t + 1, c + e * (hw + 10), b, .600, 4, 1.5)
def 斜棚(n, c, yp, hw, 歪, b, 材, 花):
    """一头高一头低的棚子，敞着，底下摆货"""
    H_ = b - yp; s = 1 if n % 3 else -1; u = (X - c) / hw; 上 = yp + 2 + (u * s + 1) * .5 * H_ * .30; 杆u = np.array([-1, -.34, .36, 1]); 格 = np.interp(u, 杆u, [0, 1, 2, 3]); f = 格 - np.floor(格); 坠 = np.array([3.0 + n % 3, 6.5 - n % 4, 4.0 + (n * 2) % 4, 0])[np.clip(np.floor(格), 0, 3).astype(int)]; 上 = 上 + 坠 * np.sin(np.pi * f); 下 = 上 + H_ * .20 + 4 - 1.5 * np.sin(np.pi * f)
    里 = 放((np.abs(u) <= .97) & (Y > 下) & (Y <= b + 6), .560, 7); 加(里 & (Y - 下 < 8), -.028); 加(里 & (u * s > .2), -.014); 加(里 & (np.mod(X + 2 * np.sin(Y / 8), 13) < 2), -.018)      # 后墙那块布，在暗里
    架 = b - H_ * .34; z = 放(里 & (np.abs(Y - 架) < 1) & (np.abs(u) < .9), .60, 4); [罐(x, 架 - 1, 3.4, 8, .585) if i % 3 else 篮(x, 架 - 1, 4.5, 5, .60) for i, x in enumerate(np.arange(c - hw * .74, c + hw * .74, 11 + n % 3))] if H_ > 34 else 0
    [货(x, b - 1, 7, n + i * 2, 1.) for i, x in enumerate(np.arange(c - hw * .70, c + hw * .72, 20 + n % 4))]
    [线(c + e * hw * .98 - 1, float(np.interp(c + e * hw * .98, X[0], 上[0] if 上.ndim > 1 else 上)), c + e * hw * .98 - 1, b, .575 if e < 0 else .55, 4, 0, 2) for e in 杆u]
    顶 = 放((np.abs(u) <= 1.02) & (Y >= 上) & (Y <= 下), .726, 材); 加(顶, np.select([f < .12, f < .38, f < .66], [.028, .006, -.024], .004)); 加(顶 & (u > .3), -.020); 加(顶 & (u < -.5), .012); 加(顶 & (Y - 上 < 1.1), .034); 加(顶 & (Y > 上 + (下 - 上) * .62) & (f > .2) & (f < .8), -.022)
    if 花 in ('条', '半卷'): 加(顶 & (np.mod(np.floor((u + 1) * 6), 2) == 0), -.030)
    if 花 == '补': 补丁(顶, c - hw * .1, float(yp + H_ * .30), 6, 3.6, .12 * s, .032)
    if 花 == '塌角': q = (u * s > .55) & (u * s <= 1.05) & (Y > 上) & (Y < 上 + H_ * .52 - 3 * np.sin(X / 3)); q = 放(q, .698, 材); 加(q & (np.mod(X + .4 * Y, 6) < 2), -.032); 加(q & (np.mod(X + .4 * Y, 6) > 5), .020)      # 一头的布掉下来耷拉着
    檐((np.abs(u) <= 1.0) & 有 & (Y <= B), 下, 6)
def 塌(n, c, yp, hw, 歪, b, 材, 花):
    """塌了的：一根歪杆子还撑着一头，布从杆头搭下来，另一头堆在地上，底下鼓着没收走的货"""
    H_ = (b - yp) * .66; s = 1 if n % 3 else -1; px, py = c - .34 * s * hw, b - H_; u = (X - px) / hw * s; 高 = np.where(u < 0, np.clip(1 + u / .62, 0, 1) ** 1.35, .12 + .88 * np.exp(-u / .34) + .26 * np.exp(-((u - .80) / .20) ** 2) + .10 * np.exp(-((u - 1.12) / .10) ** 2)); 高 = 高 * np.clip((1.33 - u) / .12, 0, 1) ** .5; 上 = b - H_ * 高 + .9 * 波(W, 5, n)[None]
    货(c + s * hw * .92, b - 1, 6, n, 1.); m = 放((u > -.64) & (u < 1.33) & (Y >= 上) & (Y <= b + 6), .712, 材); 深 = Y - 上; a = np.arctan2((X - px) * s, Y - py + 4); g = np.mod(a / .26 + n * .2, 1); 近 = np.clip(1.15 - np.hypot(X - px, Y - py) / (H_ * 1.25), 0, 1); 加(m & (g < .22), .024 * 近); 加(m & (g > .52), -.032 * 近)
    加(m, np.where((X - px) < 0, .018, -.012)); 堆 = m & (u > .30); w = 深 + 2.6 * np.sin(X / 7 + n) + 1.2 * np.sin(X / 3.1); 加(堆 & (np.mod(w, 9) < 2), -.036); 加(堆 & (np.mod(w, 9) >= 2) & (np.mod(w, 9) < 3.2), .022); 坡 = np.gradient(上[0]); 加(m & (坡 > .35)[None] & (深 < 12), -.022); 加(m & (坡 < -.35)[None] & (深 < 12), .016); 加(m & (深 < 1.1), .030); 加(m & (Y > B - 3), -.045)
    线(px - 5 * s, py - 13, px + 3 * s, py + 5, .565, 4, 0, 2); 加(m & (np.abs(Y - py - 5) < 1) & (np.abs(X - px) < 5), -.05); 线(px - 4 * s, py - 9, px - hw * .85 * s, b, .600, 4, 2)
    if 花 == '补': 补丁(m, px + s * hw * .22, b - H_ * .28, 6, 4, .3 * s, .034)
def 小棚(x0, x1, y0, y1, n):
    """桥尾散开的两个小遮阴：两根杆子一块布，布在当中兜下去"""
    u = (X - x0) / (x1 - x0); 上 = y0 + (y1 - y0) * u + (x1 - x0) * .17 * 4 * u * (1 - u); 下 = 上 + 5 + 3 * np.sin(np.pi * u); m = (u >= -.03) & (u <= 1.03) & (Y >= 上) & (Y <= 下); f = np.abs(u - .5) * 2
    [线(x, y, x, float(街[int(x - X0)]) + 1, l, 4, 0, 2) for x, y, l in ((x0, y0 - 3, .60), (x1 - 1, y1 - 3, .575))]
    m = 放(m, .735, n % 2); 加(m & (Y - 上 < 1), .030); 加(m & (下 - Y < 1), -.075); 加(m & (下 - Y >= 1) & (下 - Y < 3.4) & (f < .75), -.026); 加(m & (u > .62), -.022); 加(m & (f > .45) & (np.mod((Y - 上) * 1.6 + f * 9, 5) < 1.6), -.026)
def 全画():
    空 = [(6575, 6680), (7530, 7680), (9290, 9400)]; r = np.random.default_rng(4); x = 6206.
    while x < 9556:      # 帐篷缝里：一溜堆着的货，断口里没有
        if not any(a - 6 < x < b + 6 for a, b in 空): 货(x, float(街[int(x - X0)]) - r.integers(0, 3), 7, int(r.integers(0, 7)), r.uniform(.95, 1.3))
        x += r.uniform(13, 22)
    加(有, .012); 底 = 有.copy(); 花样 = ('补', '半卷', '素', '塌角', '条', '半卷', '素', '补', '条', '塌角', '素'); 法 = {'尖': 尖顶, '脊': 长脊, '斜': 斜棚, '塌': 塌}
    for 前 in (0, 1):
        for i, (n, 样, c, yp, hw, 歪) in enumerate(数['名单']):
            n = int(n)
            if n % 2 != 前: continue
            c, yp = c - 1960, yp - 460; b = float(街[int(c - X0)]) + 1; 旧L, 旧有 = L.copy(), 有.copy(); 法[样](n, c, yp, hw, 歪, b, (0, 1, 0, 2, 0, 3, 1)[n % 7], 花样[i % 11])
            新 = (np.abs(L - 旧L) > 1e-9) | (有 & ~旧有); 界 = 新.copy(); 影 = np.zeros_like(新)
            for k in range(1, 5): 影 |= np.roll(np.roll(新, k, 1), k // 2, 0)
            影 &= ~界 & 旧有 & 前 > 0; 加(影, -.030)      # 前头这顶落在后头那顶上的影
    小棚(9578 + 1, 9578 + 47, 291, 299, 0); 货(9596, float(街[9596 - X0]), 8, 2, 1.1); 货(9612, float(街[9612 - X0]), 8, 1, .9); 小棚(9683, 9714, 327, 332, 1); 货(9698, float(街[9698 - X0]), 6, 4, .9)
def 上色():
    q = np.round(np.clip(L, .51, .782) / .017) * .017; c = 色[料]; a = np.stack([q, c[..., 0] * np.cos(np.radians(c[..., 1])), c[..., 0] * np.sin(np.radians(c[..., 1]))], -1); im = np.zeros((HH, W, 4), np.uint8); im[..., :3] = np.asarray(lab2rgb(a.reshape(-1, 3))).reshape(HH, W, 3); im[..., 3] = 255 * (有 & (Y <= B)); im[im[..., 3] == 0] = 0; return im
if __name__ == '__main__':
    全画(); im = 上色(); 出.mkdir(exist_ok=True); Image.fromarray(im).save(出 / '总图.png')
    for n, (x, y, w, h) in 数['框'].items():
        列 = im[:, x - X0:x - X0 + w, 3] > 0; 外 = 列.sum() - 列[y - Y0:y - Y0 + h].sum(); Image.fromarray(im[y - Y0:y - Y0 + h, x - X0:x - X0 + w]).save(出 / f'{n}.png', optimize=True); print(n, (w, h), '框外切掉', int(外))
