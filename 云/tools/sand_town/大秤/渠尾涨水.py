"""渠尾涨水（sand-things）：四块石墩、浪头、涨起来的水。时刻和 docs/砂岩星球/打通路/涨水_核.py 一样。
  python3 -B 渠尾涨水.py 底图夹 看|出      底图用 暗渠整段/看.py 拍 640、1100、1400 三屏（拿掉木盆、草堆、木箱、罐子），名字 底_noon_840.png 这样
水不是另调的颜色：把渠里原来那张水整个往上抬。浪过哪儿、过了几秒，决定那一列抬多高。"""
from 动 import *; from 底 import _blur
sys.path.insert(0, str(CLOUD / 'art/sand_town/主角/_design')); import hide_sim as HS
夹 = Path(sys.argv[1]); 存 = CLOUD / 'art/sand_town/大秤_小件/渠尾涨水'; 存.mkdir(parents=True, exist_ok=True); 件夹 = STEAM / 'art/newlook/areas/sand_qu_x1/props'; 件图夹 = STEAM / 'art/newlook/flood'
左界, 右界, 顶界 = 640, 1880, -1326; 东, 浪速, 到, 干, 口 = 1524, 420, 7.0, 3.9, 9.5; 满 = -1133
地 = lambda x: np.interp(x, [664, 1200, 1540, 1840], [-1118, -1122, -1126, -1129]); 列 = np.arange(左界, 右界); 地列 = np.round(地(列)).astype(int) - 顶界
def 底图(时):
    o = Image.new('RGB', (右界 - 左界, 270)); [o.paste(Image.open(夹 / f'底_{时}_{f}.png').convert('RGB'), (x - 左界, y - 顶界)) for f, x, y in ((840, 640, -1322), (1600, 1400, -1330), (1300, 1100, -1326))]; return np.array(o)
# ---------------------------------------------------------------- 四块石墩：一处一个来历。顶都高 22，发绿的水线都在同一条平线上
墩位 = [(662, 700), (940, 970), (1250, 1284), (1524, 1560)]
def 墩板(k):
    s = 板(201 + k); a, b = 墩位[k]; 半 = (b - a) / 2; cx, 底_ = 60, 80; 顶 = 底_ - 24; X, Y = s.X - cx, s.Y - 底_
    if k == 0:      # 渠口倒下来的一截柱子鼓，横躺着，一道道竖槽变成了横槽；东头断茬
        m = (X > -半 - 3) & (X < 半 + 2 + 1.6 * np.sin(s.Y * .9) + 1.2 * np.sin(s.Y * .37)) & (Y > -24) & (Y < 2); v = (Y + 11) / 13; s.put(m, 10 + 9 * np.sqrt(np.clip(1 - v ** 2, 0, 1)), 石, .02); 槽 = np.mod(np.arcsin(np.clip(v, -1, 1)) * 3.1 + .2, 1); s.tint(m & (槽 < .22), -.15); s.tint(m & (槽 > .80), .06)
        箍 = m & (X < -半 + 4); s.Z[箍] += 1.8; s.tint(箍, .05); s.tint(m & (np.abs(X + 半 - 4.6) < .7), -.18); 缝(s, m, X - 5 - 2.5 * np.sin(s.Y * .5), 2.2); s.put(m & (Y < -22.4) & (np.abs(X) < 半 - 2), 17, 石, .10)
        [s.stone(cx + 半 + d, 底_ - h, w, h, h, 石, 16, -.02, 2.5, .2, j) for j, (d, w, h) in enumerate(((3, 4.4, 3.6), (9, 3, 2)))]
    if k == 1:      # 从前拴船的石头：整块凿的，中间让缆绳勒细了，还套着半个铁环
        w = np.interp(s.Y, [底_ - 24, 底_ - 22, 底_ - 17, 底_ - 13, 底_ - 8, 底_ - 3, 底_ + 2], [半 - 1, 半 + 1.4, 半 + 1, 半 - 4, 半 - 4.6, 半 + 1, 半 + 4]); m = (np.abs(X + .4 * np.sin(s.Y)) < w) & (Y > -24) & (Y < 2); u = X / np.maximum(w, 1); s.put(m, 9 + 10 * np.sqrt(np.clip(1 - u ** 2, 0, 1)), 石, .05); [s.tint(m & (np.abs(Y - y - .06 * X) < .7), -.17) for y in (-13.4, -11, -8.6)]; [s.tint(m & (np.abs(Y - y - .06 * X) < .6), .07) for y in (-12.2, -9.8)]
        s.put(m & (Y < -22), 19, 石, .12); 缝(s, m & (X > 2), X - 7 + .5 * Y + 6, 1.6); s.tube([(cx - 7, 底_ - 17), (cx - 11, 底_ - 13), (cx - 9, 底_ - 8), (cx - 5, 底_ - 9)], 2.3, None, 锈铁, 22, .10); s.stone(cx - 6.6, 底_ - 17.4, 2.2, 2.2, 2, 锈铁, 23, .08, 2, 0)
    if k == 2:      # 挖土的人自己垒的：大小不一，顶上压一块平的，好搁筐
        for j, (x, y, rx, ry, t) in enumerate(((-13, -4, 8.4, 5.4, -.02), (2, -3.6, 8, 5, .04), (15, -4.4, 6.6, 5.6, -.05), (-7.6, -12, 9, 4.6, .05), (8.6, -12.4, 9.6, 5, 0), (-17, -11.6, 4, 3.4, -.04))): s.stone(cx + x, 底_ + y, rx, ry, 4, 石, 12 + j * .7, t, 2.7, .16, j)
        s.poly([(cx - 半 - 1, 底_ - 21.4), (cx - 半 + 4, 底_ - 24), (cx + 半 - 1, 底_ - 24), (cx + 半 + 1.6, 底_ - 21), (cx + 半 - 3, 底_ - 16.6), (cx - 半 + 1, 底_ - 17)], 19, 石, .06); s.tint((np.abs(Y + 17.4) < .8) & (np.abs(X) < 半), -.14); [s.tube([(cx + x, 底_ + 1), (cx + x + d, 底_ - 6)], 1.2, .6, 席, 22, .05) for x, d in ((-21, -2), (-19.6, 1), (21, 2))]
    if k == 3:      # 梯脚的石台：正经砌的，两层，顶上一圈出檐
        for j, y in enumerate((-6, -14)):
            for i in range(-3, 4): x0 = i * 13 + (j % 2) * 6.5 - 6; x1 = x0 + 12.4; a_, b_ = max(x0, -半 - 1), min(x1, 半 + 1); b_ > a_ + 2 and s.poly([(cx + a_, 底_ + y - 3.6), (cx + b_, 底_ + y - 3.6), (cx + b_, 底_ + y + (8 if j == 0 else 3.6)), (cx + a_, 底_ + y + (8 if j == 0 else 3.6))], 12 + ((i * 7 + j * 3) % 3) * .5, 石, .05 * ((i * 5 + j) % 3 - 1))
        s.poly([(cx - 半 - 3, 底_ - 24), (cx + 半 + 3, 底_ - 24), (cx + 半 + 2.4, 底_ - 18.4), (cx - 半 - 2.4, 底_ - 18.4)], 17, 石, .08); s.tint((np.abs(Y + 17.6) < .7) & (np.abs(X) < 半 + 2), -.16); 缝(s, (np.abs(X) < 半 + 2) & (Y < -18), X - 4, 1.4)
    s.cut(Y > 1.4); return s
def 墩图(k):
    s = 墩板(k); a = 照(s, 光=(-.62, -.72, .30) if k < 2 else (.2, -.9, .3), 边=.55, 沉=0.); m = a[..., 3] > 0; b = a[..., :3].astype(float) * ((.96, .80, .74) if k else (1.0, .80, .68)); cx = (墩位[k][0] + 墩位[k][1]) / 2; 水线 = 80 - (round(地(cx)) - 满)      # 板上哪一行是最高水位
    q = np.random.default_rng(k); 湿 = m & (s.Y > 水线); b[湿] *= .74; r = noise(s.w, s.h, 7, 4, 31 + k); 苔 = 湿 & (r > .40) & (s.Y < 水线 + 14); g = b.mean(-1); b[苔] = np.stack([g * 1.0, g * 1.0, g * .60], -1)[苔]; 线 = m & (np.abs(s.Y - 水线 - .5) < .6) & (r > .30); b[线] = np.stack([g * 1.15 + 8, g * 1.2 + 8, g * .70 + 4], -1)[线]; a[..., :3] = np.clip(b, 0, 255); return Image.fromarray(a), cx
# ---------------------------------------------------------------- 水
走快 = 16
def 起伏(w, t):
    """w = 浪头过梯脚几秒。→ 每一列水面在哪、离浪头几像素（正 = 浪已经过去）、涨出渠来几成。和 flood.gdshader 的 vertex_y 一样，改一边要改另一边。"""
    d = w * 浪速 - (东 - 列); 路 = 地(列) + 1; E = np.clip((1690 - 列) / 80, 0, 1); E = E * E * (3 - 2 * E); 平 = 满 + 23 * np.clip((w - 3.3) / 3.1, 0, 1.15) ** 1.25
    形 = np.interp(d, [0, 14, 28, 36, 42, 52, 70, 100], [0, .16, .40, .72, 1.12, 1.34, 1.12, 1.]); s = np.maximum(d, 0) / 浪速; 晃 = -3.6 * np.exp(-s / .75) * np.sin(2 * np.pi * s / .95) * np.clip((d - 60) / 40, 0, 1); 前 = (d >= 0) & (d < 84)
    y = 路 - (路 - 平) * 形 + 晃 + .8 * np.sin(列 * .11 + t * 5) * ~前; 渠 = 地(列) + 12; y = 渠 + 1 - (渠 + 1 - y) * E; return np.where(d >= 0, np.floor(y + .5), 9999.), d, E
def 水面(t):      # 给别处用的：t = 从头数的秒
    u = t % 口; w = u - 到 if u >= 到 - .3 else u + 口 - 到 if t >= 口 else -9; y, d, _ = 起伏(w, t); return np.minimum(y, -1100), d
噪 = np.asarray(Image.open(件图夹 / '渠_噪.png').convert('RGB')).astype(float) / 255 if (件图夹 / '渠_噪.png').exists() else None; 纹们 = np.asarray(Image.open(件图夹 / '渠_纹.png').convert('RGB')).astype(float) if 噪 is not None else None
def 烤():      # 渠里挑一段没有草、桩子、石头的水，来回接着铺，中午一份傍晚一份；再一张杂点。脚本和 flood.gdshader 都读这两张
    件图夹.mkdir(parents=True, exist_ok=True); L = []
    for 时 in ('noon', 'evening'): 原 = 底图(时); q = np.stack([原[地列[360 + i] + 13:地列[360 + i] + 41, 360 + i] for i in range(62)], 1); L.append(np.concatenate([q, q[:, ::-1]], 1))
    Image.fromarray(np.concatenate(L).astype(np.uint8)).save(件图夹 / '渠_纹.png'); o = np.zeros((92, 512, 3)); o[..., 0] = noise(512, 3, 15, 2, 9)[1]; o[..., 1] = noise(512, 3, 4, 2, 12)[1]; o[46:, :, 2] = noise(512, 46, 11, 2, 3)
    for k in range(46): o[k, :, 2] = np.roll(noise(512, 3, 7 + k % 4, 2, 21)[1], k * 173)
    Image.fromarray(np.clip(o * 255, 0, 255).astype(np.uint8)).save(件图夹 / '渠_噪.png')
色 = {'noon': ((206, 190, 148), (222, 208, 172), (58, 80, 62), (92, 118, 92)), 'evening': ((226, 154, 100), (238, 182, 132), (80, 74, 54), (150, 112, 76))}; 暗 = np.array((18, 30, 26.))
水顶, 水高 = -1176, 108
def 水层(w, t, 时, 吼=-1):
    """那一整片水，108 × 1240 的 RGBA（0～1 的 alpha）。每一步都照 flood.gdshader 的次序。"""
    亮, 沫, 中, 细纹 = (np.array(c, float) for c in 色[时]); Y = np.arange(水顶, 水顶 + 水高)[:, None]; X = 列[None]; y, d, E = 起伏(w, t); y, d, E = (np.broadcast_to(q, (水高, len(列))) for q in (y, d, E)); 渠 = np.floor(地(列) + .5)[None] + 12; 走 = int(t * 走快)
    R = lambda i: 噪[0, np.mod(i, 512).astype(int), 0]; G = lambda i: 噪[0, np.mod(i, 512).astype(int), 1]; B = lambda k, i: 噪[np.mod(k, 46).astype(int), np.mod(i, 512).astype(int), 2]; 掷 = lambda i, j: np.mod(np.sin(i * 12.9898 + j * 78.233 + math.floor(t * 12) * 3.7) * 43758.5453, 1)
    XX, YY = np.broadcast_arrays(X, Y); k = YY - y; 里 = (d >= 0) & (k >= 0) & (YY < 渠 + 18) & (y < 渠 + 2); o = np.zeros((水高, len(列), 3)); a = np.zeros((水高, len(列))); 前 = (d >= 0) & (d < 84); 厚 = np.clip((130 - d) / 50, 0, 1)
    c = 纹们[(np.mod(k, 28) + (28 if 时 == 'evening' else 0)).astype(int) % 56, np.mod(XX + 走 // 2, 124).astype(int)] * (1.10 - .26 * np.clip(k / 26, 0, 1))[..., None]
    def 涂(m, q, 浓=1.): o[m] = q[m] if isinstance(q, np.ndarray) and q.ndim == 3 else q; a[m] = 浓[m] if isinstance(浓, np.ndarray) else 浓
    涂(里, c, np.clip(np.minimum(.44 + .022 * k, .82) * (1 - 厚) + .95 * 厚, 0, .95) * np.clip(1 - (YY - 渠) / 18, 0, 1))      # 面上透，越深越暗；渠里原来那道水边在 18 格里化开
    西亮 = np.clip(1 - (XX - 左界) / 130, 0, 1); 闪 = 里 & (k > 0) & (k < 10 + 30 * 西亮) & ~前 & (B(k, XX + 走) > .86 - .34 * 西亮 ** 1.5); 涂(闪, np.where((西亮 > .2)[..., None], 亮, 中 * 1.15), .8)
    面 = 里 & (k == 0) & ~前; r1, g1 = R(XX + 走), G(XX + 走); 涂(面, np.where(((r1 > .62) & (g1 > .30))[..., None], 亮, np.where((r1 > .40)[..., None], 中 * 1.15, 中 * .8)), .9)
    z = np.sin(d * .42 - k * .9 + 走 * .7); 淡 = np.clip((d - 42) / 42, 0, 1); 脸 = 里 & 前 & (YY < 渠); 涂(脸 & (z > .70) & (G(XX + YY * 7) > .30 + .7 * 淡), 中 * 1.25); 涂(脸 & (z < -.82) & (k > 1) & (G(XX * 2 + YY * 5) > 淡), 暗)
    涂(里 & 前 & (k == 0), np.where((((d > 30) & (d < 62)) | (d <= 30) & (G(XX * 2 + 走) > .46))[..., None], 沫, 中 * 1.3)); 沫厚 = 1 + np.floor(4.6 * G(XX * 2 + 走 * 3) * (1 - np.abs(d - 46) / 14) + .6); 顶沫 = 里 & (d > 33) & (d < 58) & (k > 0) & (k < 沫厚); 涂(顶沫, np.where((掷(XX, YY) < .78)[..., None], 沫, 中 * 1.5))
    涂((d > 26) & (d < 56) & (k < -1) & (k > -7) & (E > .5) & (掷(XX, YY) > .975), 沫)      # 甩出来的水珠
    j = np.floor(41 - d); 口_ = (j >= 0) & (j < 7) & (E > .3); q = np.floor(地(列) + 1 - (地(列) + 1 - 满) * 1.18 + .5)[None] + 1 + np.floor(j * j / 9); 涂(口_ & ((YY == q) | (YY == q + 1)), 沫); 涂(口_ & (YY == q + 2), 暗)      # 顶上卷过来的那一口
    p = -d / 26; 脚 = (d < 0) & (d > -26) & (E > .3); g = 渠 - 12; 涂(脚 & (G(XX + 走) > p * .75) & (YY >= g) & (YY < g + 2), 中); 涂(脚 & (G(XX * 2 + 走) > .6) & (YY == g - 1), 沫)      # 脚：薄薄一片先铺过来
    j = YY - 渠; 斜 = d - 10 - j * .9 - 1.3 * np.sin(j * .45 + t * 9); 涂((j >= 0) & (j < 30) & (斜 >= 0) & (斜 < 1 + 6 * G(j * 5 + 走)) & (G(j * 9 + 走) > .5), np.where((j < 16)[..., None], 沫, 中 * 1.5))      # 渠里那一头也有浪过来
    if 0 < 吼 < 3.4: j = YY - 渠; m = (j > 0) & (j < 36) & (XX > 1880 - 吼 * 1500); jj = np.clip(j, 0, 45); 涂(m & (a < .3) & (噪[46 + jj.astype(int), np.mod(XX + int(t * 26), 512).astype(int), 2] > .68) & (np.mod(jj + int(t * 10) % 2, 3) == 0), 细纹)
    return o, a
像水 = lambda c: (c[..., 1].astype(int) >= c[..., 0].astype(int) - 6) & (c.mean(-1) < 90)      # 近岸的草、桩子在水前头（游戏里它们本来就在上一层）
def 画水(a, 原, t, 时):
    u = t % 口; w = u - 到 if u >= 到 - .3 else u + 口 - 到 if t >= 口 else -9; o, m = 水层(w, t, 时, u - 5.5); y0 = 水顶 - 顶界; h = min(水高, a.shape[0] - y0); 原块 = 原[y0:y0 + h]; Y = np.arange(水顶, 水顶 + h)[:, None]; m = m[:h] * np.where((Y > 地(列)[None] + 14) & ~像水(原块), 0, 1); a[y0:y0 + h] = np.clip(a[y0:y0 + h] * (1 - m[..., None]) + o[:h] * m[..., None], 0, 255)
def 起纹(a, t, 时):      # 吼起来顶上滴水（渠面的细纹在 水层 里）
    u = t % 口 - 5.5
    if 0 < u < 3.4:
        for x in 滴在: v = u - (x * 13 % 70) / 70; y = int(70 + (x * 7) % 40 + 260 * v * v) if 0 < v < .7 else -1; 0 < y < 地列[x - 左界] - 4 and a.__setitem__((slice(y, y + 4), x - 左界), np.array((214, 200, 160)))
滴在 = (742, 868, 1026, 1106, 1206, 1390, 1462, 1606)
def 湿路(a, t):      # 水刚退下去，路面还是湿的，几摊亮
    u = t % 口
    if t > 口 and 干 - 1 < u < 到: k = np.clip((到 - u) / 2, 0, 1); n = noise(len(列), 3, 21, 2, 8)[1]; y, _ = 水面(t); m = y - 顶界 > 地列 + 1; [a.__setitem__((slice(g, g + 5), i), a[g:g + 5, i] * (1 - .30 * k)) or (n[i] > .62 and u < 到 - 1 and a.__setitem__((g, i), a[g, i] * .4 + np.array((120, 116, 88)) * .6)) for i, g in enumerate(地列) if m[i]]
蟹家 = [(884, 1, -9), (906, 1, 9), (1034, 1, 3), (1128, 2, -8), (1330, 2, 9), (1352, 2, -2), (1450, 3, -9), (1486, 3, 5)]
蟹点 = lambda 动_: ((-1, -2, 3), (0, -2, 4), (1, -2, 3), (-2, -1, 2), (-1, -1, 2), (0, -1, 2), (1, -1, 2), (2, -1, 2), (-3, -2 - 动_, 3), (3, -3 + 动_, 3), (-2 - 动_, 0, 1), (2 + 动_, 0, 1), (-1 + 动_, 0, 1), (1 - 动_, 0, 1))
蟹色 = [(60, 24, 18), (112, 44, 28), (164, 68, 38), (206, 104, 58), (240, 160, 96)]
def 蟹们(a, t):
    u = t % 口
    for n, (家, k, 挪) in enumerate(蟹家):
        c = sum(墩位[k]) / 2 + 挪; 起 = 5.0 + (n * 37 % 20) / 60; 下 = 干 - .15 + (n * 53 % 20) / 60; 边 = 墩位[k][0] - 4 if 家 < c else 墩位[k][1] + 4; 高台 = 地(c) - 22.5
        路程 = abs(边 - 家) / 95; f = lambda s: (家 + (边 - 家) * min(s / 路程, 1), 地(家)) if s < 路程 else (边, 地(边) - 22.5 * (s - 路程) / .3) if s < 路程 + .3 else (边 + (c - 边) * min((s - 路程 - .3) / .15, 1), 高台)
        if t < 口 and u < 起: x, y = 家, 地(家)
        elif u < 下: x, y = c, 高台
        elif u < 起: s = u - 下; x, y = f(路程 + .45 - s) if s < 路程 + .45 else (家, 地(家))
        else: x, y = f(u - 起)
        动_ = int(t * 12 + n) % 2; x, y = int(round(x)) - 左界, int(round(y)) - 顶界
        for dx, dy, q in 蟹点(动_):
            if 0 <= x + dx < a.shape[1]: a[y + dy, x + dx] = 蟹色[q]
def 贴(a, q, x, y):      # 图、镇坐标左上角
    q = np.asarray(q); X, Y = int(round(x)) - 左界, int(round(y)) - 顶界; h, w = q.shape[:2]; x0, x1, y0, y1 = max(X, 0), min(X + w, a.shape[1]), max(Y, 0), min(Y + h, a.shape[0])
    if x1 > x0 and y1 > y0: p = q[y0 - Y:y1 - Y, x0 - X:x1 - X]; m = p[..., 3] > 0; a[y0:y1, x0:x1][m] = p[..., :3][m]
木盆, 草堆 = (Image.open(件夹 / f'渠尾的{n}.png').convert('RGBA') for n in ('木盆', '水草堆'))
墩们 = [墩图(k) for k in range(4)]
def 出gif(L, f, ms, k=2, 人=None):      # 调色板里单给她留一份，不然帽子和大衣会并进水的绿里
    取 = [L[int(i * (len(L) - 1) / 5)] for i in range(6)]; w, h = L[0].size; 板_ = Image.new('RGB', (w, h * 6 + 200)); [板_.paste(q, (0, h * i)) for i, q in enumerate(取)]; 人 and [板_.paste(人.resize((80, 100), 0), (80 * i, h * 6 + 100 * j)) for i in range(w // 80) for j in range(2)]; pal = 板_.quantize(255, dither=0); P = [q.resize((q.width * k, q.height * k), 0).quantize(palette=pal, dither=0) for q in L]; P[0].save(f, save_all=True, append_images=P[1:], duration=ms, loop=0)
def 漂(a, t):      # 木盆拴着绳子：浪一到被推出去，绷住，水晃回来又荡回来；草堆散掉一半跟着浪头走
    y, d = 水面(t); u = t % 口; r = np.random.default_rng(3)
    for q, 家, 远, 沉 in ((草堆, 750, 46, 7), (木盆, 798, 40, 6)):
        过 = u - (到 + (东 - 家) / 浪速); 过 = 过 if 过 > 0 else 过 + 口 if t >= 口 else -1
        推 = 远 * (1 - math.exp(-过 / .35)) * math.exp(-max(过 - .8, 0) / 1.6) if 过 > 0 else 0; x = 家 - 推; i = int(round(x)) - 左界; 浮 = min(y[i] + 沉, 地(x) + 1); 歪 = 9 * math.exp(-过 / .9) * math.sin(过 * 7) + 1.6 * math.sin(t * 3 + 家) if 过 > 0 and 浮 < 地(x) else 0
        if 5.5 < u < 7.4 and 浮 >= 地(x): x += .8 * math.sin(t * 40) * (q is 木盆)      # 吼的时候在墙根一碰一碰
        g = np.asarray(q.rotate(歪, Image.NEAREST, expand=False)); 贴(a, g, x - q.width / 2, 浮 - q.height + 1)
    头 = 东 - (u - 到) * 浪速
    if 到 < u and 头 > 左界 - 60:
        for n in range(16):
            x = 头 + 8 + r.random() * 46 + 5 * math.sin(t * 6 + n); i = int(x) - 左界
            if 0 <= i < len(列) - 5: y0 = int(round(y[i])) - 顶界 - 1; c = [(150, 112, 66), (112, 78, 48), (186, 146, 90)][n % 3]; [a.__setitem__((y0 - (j * (n % 3 - 1)) // 2, i + j), np.array(c)) for j in range(2 + n % 4)]
class 她:
    """跑、跳上石墩、被冲。走的是主角自己的步子（hero_sim），只有换石墩那一下照抛物线。"""
    def __init__(s, x, 台): s.台 = 台; s.h = HS.Hero(s.实, x, s.高(x) - 1, 1); [s.h.step(1 / 60) for _ in range(40)]; s.飞 = None; s.团 = None
    def 高(s, x): return round(地(x)) - (22 if s.台 is not None and 墩位[s.台][0] - 8 <= x <= 墩位[s.台][1] + 8 else 0)
    def 实(s, x, y): return y >= s.高(x)
    def 跳(s, x1, 台): s.飞 = [0., s.h.px, s.h.py, x1, 台]
    def 走(s, dt, 向):
        if s.飞:
            f = s.飞; f[0] += dt; u = min(f[0] / .42, 1); y1 = round(地(f[3])) - (22 if f[4] is not None else 0) - 1; y = f[2] + (y1 - f[2]) * u - 62 * u * (1 - u); s.h.fly(dt, f[1] + (f[3] - f[1]) * u, y, (y1 - f[2] - 62 * (1 - 2 * u)) / .42)
            if u >= 1: s.台 = f[4]; s.飞 = None; s.h.land(120)
        else: s.h.dir = 向; s.h.step(dt)
def 演(t0, t1, 戏本, 时='noon', 步=.05, x0=681, 台=0):
    """戏本 = [(到几秒, 做什么, …)]。做什么：('等',)、('跑', 到哪)、('跳', 到哪, 哪块)、('冲', 到哪)。"""
    原 = 底图(时); 净 = 原.copy(); [贴(净, np.asarray(q) if 时 == 'noon' else 染(q), cx - 60, 地(cx) - 80 + 1) for q, cx in 墩们]; h = 她(x0, 台); L = []; n = 0; 镜 = None; t = t0; 卷 = None
    while t < t1 - 1e-6:
        while n < len(戏本) and t >= 戏本[n][0] - 1e-6: 做 = list(戏本[n][1:]); 起 = t; 卷 = None if 做[0] != '冲' else HS.Curl(h.h, lambda x: 地(x)); 冲x = h.h.px; 做[0] == '跳' and h.跳(*做[1:]); n += 1
        y, _ = 水面(t); a = 净.copy(); 湿路(a, t); 起纹(a, t, 时); 蟹们(a, t); 漂(a, t); 画 = lambda q, x, yy: 贴(a, 染(q) if 时 == 'evening' else q, x - 92, yy - 100)
        if 做[0] == '冲':
            s = t - 起; x = max(冲x - 260 * s, 做[1]); i = int(x) - 左界; 台高 = 地(x) - 22; 上了 = x <= 做[1] + 1; yy = (台高 - 1) if 上了 else min(y[i] + 5, 地(x)) - 7 * math.sin(math.pi * min(s / .4, 1)); k = 1 - np.clip((t % 口 - 干) / 1., 0, 1) if 上了 and t % 口 < 到 else 1.; 画(卷.paint(float(k)), x, yy); px = x
        else:
            for _ in range(round(步 * 60)): h.走(1 / 60, (1 if 做[1] > h.h.px else -1) if 做[0] == '跑' and abs(做[1] - h.h.px) > 3 else 0)
            画(h.h.paint(步), h.h.px, h.h.py); px = h.h.px
        画水(a, 原, t, 时); c = np.clip(px - 240, 左界, 1400); 镜 = c if 镜 is None else 镜 + (c - 镜) * .16; i = int(镜) - 左界; L.append((t, Image.fromarray(a[:, i:i + 480]), Image.fromarray(a))); t += 步
    return L
看懂 = [(0, '等'), (13.75, '跳', 712, None), (14.2, '跑', 924), (15.62, '跳', 955, 1), (16.2, '等')]
赶上 = [(0, '等'), (25.45, '跳', 984, None), (25.9, '跑', 1400), (27., '冲', 681)]
if __name__ == '__main__':
    from 余 import 染; c = sys.argv[2]
    if c == '烤': 烤()
    if c == '件':      # 四块石墩、小螃蟹两格，给 scripts/flood.gd
        o = Image.new('RGBA', (76 * 4, 38)); [o.paste(q.crop((22, 48, 98, 86)), (76 * k, 0)) for k, (q, _) in enumerate(墩们)]; o.save(件图夹 / '石墩.png'); o = Image.new('RGBA', (22, 7))
        for f in (0, 1): [o.putpixel((11 * f + 5 + dx, 5 + dy), 蟹色[q] + (255,)) for dx, dy, q in 蟹点(f)]
        o.save(件图夹 / '螃蟹.png'); print(o.size, [round(地(cx)) for _, cx in 墩们])
    if c == '墩':
        o = Image.new('RGB', (1440, 900), (74, 34, 30))
        for i, (q, _) in enumerate(墩们): g = q.crop((22, 48, 98, 86)).resize((76 * 9, 38 * 9), 0); o.paste(g, (720 * (i % 2), 400 * (i // 2)), g)
        o.save(试 / 'q.png')
    if c == '看':
        T = [float(v) for v in sys.argv[4:]]; 哪 = sys.argv[3]; L = 演(4.6, max(T) + .06, 看懂) if 哪 == '懂' else 演(24.6, max(T) + .06, 赶上, x0=955, 台=1); o = Image.new('RGB', (1440, 270 * 2 * ((len(T) + 1) // 2)))
        for i, v in enumerate(T): q = min(L, key=lambda z: abs(z[0] - v))[1]; o.paste(q.crop((60 if 哪 != '懂' else 0, 110, 420 if 哪 != '懂' else 360, 270)).resize((720, 320), 0), (720 * (i % 2), 330 * (i // 2)))
        o.crop((0, 0, 1440, 330 * ((len(T) + 1) // 2))).save(试 / 'q.png')
    if c == '出':
        裁 = lambda q: q.crop((0, 100, 480, 270)); 甲 = 演(4.6, 18.9, 看懂); 脸 = 甲[0][1].crop((16, 122, 66, 180)); 出gif([裁(q) for _, q, _ in 甲], 存 / '浪_看懂了的.gif', 50, 人=脸); 乙 = 演(24.6, 34.2, 赶上, x0=955, 台=1); 出gif([裁(q) for _, q, _ in 乙], 存 / '浪_被赶上的.gif', 50, 人=脸)
        丙 = 演(7.4, 8.9, [(0, '等')], 步=1 / 60); 出gif([w.crop((780 - 左界, 130, 1100 - 左界, 250)) for _, _, w in 丙[20:]], 存 / '浪_近看_慢三倍.gif', 50, 3)
        晚 = 演(4.6, 12.1, 看懂, 'evening'); 取 = lambda L, v: min(L, key=lambda z: abs(z[0] - v))[2]; o = Image.new('RGB', (1000 * 2, 7 * 300), (18, 14, 14))
        for i, (L, v) in enumerate(((甲, 5.0), (甲, 6.6), (甲, 8.0), (甲, 8.4), (甲, 11.0), (甲, 12.7), (晚, 8.2))): o.paste(取(L, v).crop((0, 118, 1000, 266)).resize((2000, 296), 0), (0, 300 * i))
        o.save(存 / '浪_长条_六刻_末行傍晚.png'); [(墩图(k)[0].crop((22, 48, 98, 86))).save(存 / f'石墩_{n}.png') for k, n in enumerate(('柱子鼓', '拴船石', '垒石', '石台'))]
