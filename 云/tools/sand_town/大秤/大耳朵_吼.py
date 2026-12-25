"""大耳朵听见她了：先吸一口，再把她吹回去。坐标全用沟坐标。
  python3 -B 大耳朵_吼.py 看 秒 秒 …  → 草稿    |  交  → art/sand_town/大耳朵/大耳朵_吸一口吹回去.gif"""
import 大耳朵 as E_; from 大耳朵 import *
import hide_sim as HS, caught_sim as CS
镜x, 镜_y, 沿y = 925, 1660, 1900; 吹起, 吹停 = 2.4, 3.5; 画高 = 270
def 地(向上):
    if 向上 == 'b': return lambda x: np.where(np.asarray(x) < 1239, float(沿y), 2030.)      # 水帘台：风翻过崖沿掉下去
    return (lambda x: np.where(np.asarray(x) < 1322, 1890 - 9.2 * (np.asarray(x) - 1184) / 10.1, 1761.)) if 向上 else (lambda x: np.full(np.shape(x), float(沿y)))
# ------------------------------------------------ 风：从花口出来，散开，碰到地就贴着地走
def 口在(k, 偏, 探):
    P, 根, 朝, 扁 = 势(k); a = math.radians(朝 + 偏); d = np.array((math.cos(a), math.sin(a))); return np.array((1080., 1660.)) + 根 + d * (探 + 33), 朝 + 偏
@functools.lru_cache(None)
def 流(k, 偏, 探, o, 台=False):
    """o：-1～1，从花口哪一边出来的。每一步 2 像素。"""
    if 台:
        p, 朝 = 口在(k, 偏, 探); n = np.array((-math.sin(math.radians(朝)), math.cos(math.radians(朝)))); p = p + n * 24 * o; a = 朝 + 9 * o; L = [p]; 高 = 7 + 11 * (o + 1) / 2; 沿 = 1244 + 13 * (o + 1) + 3 * math.sin(o * 9)
        for i in range(230):
            目 = 90. if p[0] > 沿 - 10 and p[1] < 2030 - 高 - 26 else 0. + 5 * math.sin(i / 13 + o * 5); 弯 = 1. if p[0] > 沿 - 10 else float(阶(46, 0, 沿y - p[1] - 高)); d = (目 - a + 180) % 360 - 180; a += d * .15 * 弯; p = p + 2 * np.array((math.cos(math.radians(a)), math.sin(math.radians(a)))); p[1] = min(p[1], (沿y if p[0] < 1239 else 2030) - 3); L.append(p)
        return np.array(L)
    p, 朝 = 口在(k, 偏, 探); 上 = k > 1; g = 地(上); 平 = 0. if 上 else 180.; a = 朝 + 11 * o; n = np.array((-math.sin(math.radians(朝)), math.cos(math.radians(朝)))); p = p + n * 24 * o; L = [p]; 高 = 6 + (26 if 上 else 15) * (o * (1 if 上 else -1) * -1 + 1) / 2 + 4 * math.sin(o * 9)
    for i in range(150):
        离 = float(g(p[0])) - p[1]; 弯 = float(阶(46, 0, 离 - 高)); 目 = 平 + (-1 if 上 else 1) * 5 * math.sin(i / 13 + o * 5) + (3 if 离 < 高 else 0) * (-1 if 上 else 1); d = (目 - a + 180) % 360 - 180; a += d * .16 * 弯; p = p + 2 * np.array((math.cos(math.radians(a)), math.sin(math.radians(a)))); p[1] = min(p[1], float(g(p[0])) - 3); L.append(p)
    return np.array(L)
叶形 = [["...11", ".1122", "1223.", ".33.."], [".11.", "112.", "1223", ".23."], ["1112..", ".12233"], [".1.", "112", "122", "233", ".3."], ["..11", ".122", "1223", "33.."], ["11...", ".1222", "...33"]]
叶色 = [[底.R[id(藤料)][i] for i in (4, 6, 8)], [np.array(c) for c in ((206, 190, 104), (170, 146, 74), (122, 98, 52))], [np.array(c) for c in ((188, 196, 112), (136, 156, 84), (84, 112, 62))]]
def 风(t, k=0., 偏=12., 探=13., 长=吹停 - 吹起, 前=True, 台=False):
    """t：从吹起算的秒。出一张 480×270 的透明图，左上角是镜头。吸的时候 t 是负的：草籽往口里飘。"""
    末 = 229 if 台 else 149; 命 = 1.05 if 台 else .85; o = np.zeros((画高, 480, 4), np.uint8); g = np.random.default_rng(11 if 前 else 12); 原 = np.array((镜x, 镜_y)); G = 地('b' if 台 else k > 1)
    def 点(x, y, c, a=255):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < 480 and 0 <= y < 画高 and o[y, x, 3] <= a: o[y, x] = (*np.asarray(c).astype(int), a)
    if t >= 0:
        for j in range(30):      # 一股一股的气：头几股宽的淡的打底，后头细的亮的
            宽 = [5, 4, 3][j % 3] if j < 12 else 1 + (j % 4 == 0); t0, 边, 速, 长_, 重 = g.uniform(-.06, 长 - .1), g.uniform(-1, 1), g.uniform(380, 560), g.uniform(34, 80) * (1.3 if j < 12 else 1), g.uniform(.6, 1); q = 流(k, 偏, 探, round(边, 1), 台); u = t - t0; 头 = u * 速 / 2 * (1 - .28 * u)
            if u < 0 or u > 命: continue
            for s_ in np.arange(max(头 - 长_ / 2, 0), min(头, 末), .25):
                n0 = int(s_); p = q[n0] + (q[n0 + 1] - q[n0]) * (s_ - n0) - 原; w = np.clip((头 - s_) / 5, 0, 1) * np.clip((s_ - 头 + 长_ / 2) / (长_ / 3), 0, 1); a = (40 if j < 12 else 104) * 重 * w * (math.sin(s_ * .31 + j * 2.1) + math.sin(s_ * .117 + j * 1.3) > -.55) * np.clip((命 - u) / .3, 0, 1); a = int(a // 13 * 13); h_ = max(int(round(宽 * min(1, .3 + w))), 1)
                for z in range(h_): a > 12 and 点(p[0], p[1] - h_ / 2 + z, (222, 228, 172) if j < 12 else (244, 242, 200), a)
        for j in range(34):      # 叶子
            t0, 边, 速, 形, 色, 落 = g.uniform(0, 长 - .1), g.uniform(-1, 1), g.uniform(190, 300), g.integers(0, 6), g.integers(0, 3), g.uniform(.5, 1.0); q = 流(k, 偏, 探, round(边, 1), 台); u = t - t0
            if u < 0: continue
            v = min(u, 落 + .3); s_ = min(速 / 2 * (v - .30 * v * v), 末); p = q[int(s_)].copy(); p[1] += 4 * math.sin(u * 11 + j) * (u < 落); 地y = float(G(p[0])) - 1; 沉 = max(u - 落, 0); p[1] = min(p[1] + 沉 * 34, 地y - 1); 停 = p[1] >= 地y - 1.5 and u > 落
            if u > 落 + 1.1: continue
            F_ = 叶形[(形 + (0 if 停 else int(u * 10))) % 6]; [点(p[0] - 原[0] + x - 2, p[1] - 原[1] + y - len(F_) + 1, 叶色[色][int(ch) - 1]) for y, r in enumerate(F_) for x, ch in enumerate(r) if ch != '.']
        for j in range(46):      # 草籽：一格，后头拖半格淡的
            t0, 边, 速 = g.uniform(0, 长), g.uniform(-1, 1), g.uniform(240, 400); q = 流(k, 偏, 探, round(边, 1), 台); u = t - t0; s_ = 速 / 2 * (u - .3 * u * u)
            if u < 0 or u > .75 or s_ > 末 - 1: continue
            p = q[int(s_)] - 原 + (0, 4 * math.sin(j * 7 + u * 9)); r = q[max(int(s_) - 2, 0)] - 原 + (0, 3 * math.sin(j * 7 + u * 9)); 点(*p, (244, 238, 190)); 点(*r, (214, 212, 150), 150)
    else:
        for j in range(22):      # 吸：四下的草籽、两三片叶子慢慢飘过去，越近越快
            边, 起, 形 = g.uniform(-1, 1), g.uniform(26, 74), g.integers(0, 6); u = (t + .55) / .55; e = float(np.clip(u * 1.2 - g.uniform(0, .25), 0, 1)) ** 2.2; q = 流(k, 偏, -7, round(边, 1), 台)
            if u <= 0 or e >= .97: continue
            p = q[int(起 * (1 - e))] - 原 + (0, 3 * math.sin(j * 5 + t * 6))
            if j % 7 == 0: F_ = 叶形[(形 + int(u * 6)) % 6]; [点(p[0] + x, p[1] + y, 叶色[j % 3][int(ch) - 1]) for y, r in enumerate(F_) for x, ch in enumerate(r) if ch != '.']
            else: 点(*p, (240, 234, 186)); 点(*(q[min(int(起 * (1 - e)) + 2, 149)] - 原 + (0, 3 * math.sin(j * 5 + t * 6))), (214, 212, 150), 120)
    return o
# ------------------------------------------------ 它
def 吼(t, 上=False, 台=False):
    """t 从听见「嗒」那一下算起：0 猛地探过去 → .6 吸，花瓣往里收、壳鼓起来 → 1.1 张开，吹 1.1 秒 → 2.2 收 → 3.1 回到听着的样子。31 格。"""
    K = lambda *q: 键_(t, [(-1, q[0][1]), *q, (99, q[-1][1])]); 吹 = 1.1 <= t < 2.2; 底偏 = 60. if 上 else -24. if 台 else 12.
    return dict(k=2. if 上 else 0., 张=K((0, 0), (.1, .75), (.6, .75), (1.0, -.62), (1.02, -.62), (1.1, 1.28), (2.15, 1.1), (2.6, -.12), (2.9, 0)), 探=K((0, 0), (.1, 9), (.6, 9), (1.0, -9), (1.02, -9), (1.1, 13), (2.15, 11), (2.6, -3), (3.0, 0)), 直=K((0, 0), (.1, 1), (.6, .9), (1.0, 0), (1.1, .9), (2.15, .8), (2.6, 0)), 气=K((0, 0), (.6, 0), (1.02, 4.6), (1.25, 1.5), (2.15, -2.5), (2.7, .6), (3.1, 0)), 偏=K((0, 0), (.1, 底偏), (2.15, 底偏), (2.8, 0)) + (1.6 * (-1) ** int(round(t * 10)) if 吹 else 0), 抖=.016 + .03 * math.exp(-max(t, 0) * 6) + (.05 if 吹 else 0) + (.02 if .6 < t < 1.1 else 0), 相=t * (5.3 if 吹 else 1.43), 波=0.)
# ------------------------------------------------ 她
格们 = CS.cells()
class 她(HS.Hero):
    """被吹着的时候换成「被吸」那几格，上身往后仰、下摆往后甩：一行一行整行挪，像素不动。"""
    换格 = None; 仰 = 0.; 甩 = 0.; 提 = 7
    def hem(s): return super().hem() - (s.提 if s.换格 is not None and s.mode == 'air' else 0)
    def tube(s, im, l):      # 「被吸」那几格的大衣短，脚跟着往上提，不然中间断开
        k = s.换格 is not None and s.mode == 'air'; s.py += s.提 * k; s.px += 2 * k; super().tube(im, l); s.py -= s.提 * k; s.px -= 2 * k
    def coat(s, im, fr):
        if s.换格 is None: return super().coat(im, fr)
        c, 帽 = 格们[s.换格]; c = c.copy(); 帽 = 帽 & (c[..., 3] > 127); 倒 = s.仰 / 9; 顶 = c.copy(); c[帽] = 0      # 帽子往后倒：前沿翘起来，后沿压下去
        for y in range(18, 9, -1): b = 帽[y] & (c[y, :, 3] == 0) & (c[y + 1, :, 3] > 0); c[y, b] = c[y + 1, b]
        for y, x in np.argwhere(帽): Y, X = int(round(y - 倒 * (x - 36) / 5.5)) + 1, x - int(round(2 * 倒)); c[max(Y, 0), X] = 顶[y, x]; Y < 71 and 倒 > .3 and c[Y + 1, X, 3] == 0 and c.__setitem__((Y + 1, X), 顶[y, x])
        out = np.zeros_like(c)
        for y in range(72): d = int(round(-s.仰 * np.clip((52 - y) / 40, 0, 1) - s.甩 * np.clip((y - 41) / 12, 0, 1) ** 1.3)); out[y] = np.roll(c[y], d, 0)
        if s.facing < 0: out = out[:, ::-1]
        F_ = 39; x = HS.CO[0] - F_ if hasattr(HS, 'CO') else 92 - F_; import hero_sim as S; x = S.CO[0] + (-(S.FW - 1 - S.FOOT[0]) if s.facing < 0 else -S.FOOT[0]); y = S.CO[1] - S.FOOT[1]; h_ = min(72, im.shape[0] - y); m = out[:h_, :, 3] > 127; im[y:y + h_, x:x + out.shape[1]][m] = out[:h_][m]
def 戏(秒=6.4):
    h = 她(lambda x, y: y >= 沿y, 1006, 沿y - 1, 1); [h.step(1 / 60) for _ in range(20)]; O = []; x0 = 0.; 听 = 吹起 - 1.1
    for i in range(int(秒 * 10)):
        t = i / 10; u = t - 吹起
        if u < .2 or u >= 1.0:
            if .95 < u < 1.05: h.land(200)
            h.dir = 1 if t < 听 and h.x < 1112 else 0
            for _ in range(6): h.step(1 / 60)
        else:
            if x0 == 0: x0 = h.x
            a, b = (u - .2 - .1) / .8, (u - .2) / .8; 位 = lambda v: (x0 - 88 * (1 - (1 - np.clip(v, 0, 1)) ** 1.7), 沿y - 1 - 21 * math.sin(math.pi * np.clip(v, 0, 1) ** .8))
            for j in range(6): v = b + (j + 1) / 6 * .1 / .8 - .1 / .8; X, Y = 位(v); h.fly(1 / 60, X, Y, (Y - h.y) * 60)
        if -.45 <= u < 0: h.lean, h.换格, h.仰, h.甩 = 1.5 * (u + .5) * 2, None, 0, 0; h.hem_x = 3 * (u + .5) * 2      # 被吸得往前倾一点
        elif 0 <= u < 1.0: h.换格 = 0 if u < .05 else 1 if u < .15 else 2 + i % 6; h.仰 = float(np.interp(u, [0, .1, .3, .7, 1.], [3, 7, 9, 7, 3])); h.甩 = float(np.interp(u, [0, .1, .3, .8, 1.], [4, 8, 9, 7, 3]))
        else: h.换格 = None
        坐 = 键_(u, [(-9, 0), (.95, 0), (1.05, 7), (1.3, 6), (2.5, 7), (2.9, 0), (99, 0)])
        if u >= 1.0: h.sit = max(h.sit, 坐) if 坐 > .5 else h.sit; h.hx = 1.4 * math.sin(u * 9) * (1.3 < u < 2.4)
        if u > 3.1: h.dir = 0
        O.append((h.paint(.1), h.px, h.py))
    return O
@functools.lru_cache(None)
def 景_(晚=0): f = 试 / '吼底.png'; subprocess.run([sys.executable, '-B', 'tools/lianggou_look.py', str(f), str(镜x), str(镜_y), *(['--晚', '1'] if 晚 else [])], cwd=STEAM, check=True, stdout=subprocess.DEVNULL); o = Image.open(f).convert('RGBA'); o.load(); return o
def 贴(o, a, x, y): c = Image.new('RGBA', o.size); c.paste(Image.fromarray(a) if isinstance(a, np.ndarray) else a, (int(x), int(y))); o.alpha_composite(c)
def 压_(o):
    a = np.array(o); b = a.copy()
    for i in range(2, 12):
        x, y = int(round(1179 - 镜x + 10.1 * i)), int(round(230 - 9.2 * i)); q = a[y - 1:y + 5, x:x + 20]; w = (q[..., :3].astype(int).sum(-1) < 250) | ((q[..., 0].astype(int) - q[..., 2] > 60) & (np.arange(6)[:, None] < 2)); t = b[y:y + 6, x:x + 20]; t[w] = q[w]
    return Image.fromarray(b)
def 土(o, t):
    """她落地蹭出去那一溜。"""
    a = np.array(o); g = np.random.default_rng(8)
    for j in range(16):
        x, v, h, 命, r = g.uniform(1020, 1052), g.uniform(-46, 6), g.uniform(4, 15), g.uniform(.35, .8), g.uniform(1, 2.6); u = t - 吹起 - .92 - j * .012
        if not 0 <= u < 命: continue
        X, Y = x - 镜x + v * u, 沿y - 1 - 镜_y - h * u * (1.8 - u); yy, xx = np.mgrid[0:270, 0:480]; m = (np.hypot(xx - X, (yy - Y) * 1.3) < r * (1 + u)) & (yy < 沿y - 镜_y); k = .7 * (1 - u / 命); a[m, :3] = np.round(a[m, :3] * (1 - k) + np.array((170, 162, 112)) * k)
    return Image.fromarray(a)
def 画(t, 人):
    o = 压_(景_()).copy(); u = t - 吹起; s_ = t - (吹起 - 1.1); e = 只(**(吼(s_) if s_ >= 0 else dict(k=0., 相=t * 1.43, 抖=.016, 偏=5 * math.sin(s_ * 1.8), 气=math.sin(s_ * 1.8), 波=0.)))
    贴(o, 风(u, 前=False), 0, 0); a, x, y = 人; 贴(o, e, 1080 - 镜x, 0); 贴(o, a, x - 92 - 镜x, y - 100 - 镜_y); 贴(o, 风(u), 0, 0); return 土(o, t).convert('RGB')
if __name__ == '__main__':
    A = 戏()
    if sys.argv[1] == '看': T = [float(x) for x in sys.argv[2:]]; o = Image.new('RGB', (1448, 406 * math.ceil(len(T) / 3))); [o.paste(画(t, A[int(round(t * 10))]).crop((60, 60, 420, 270)).resize((480, 280), 0).crop((0, 0, 480, 280)) if 0 else 画(t, A[int(round(t * 10))]).crop((80, 68, 400, 270)).resize((640, 404), 0).crop((40, 0, 520, 404)), (j % 3 * 484, j // 3 * 406)) for j, t in enumerate(T)]; o.save(试 / '耳吼.png')
    if sys.argv[1] == '交':
        L = [画(i / 10, a) for i, a in enumerate(A)]; P = Image.new('RGB', (480, 270 * 6)); [P.paste(L[i], (0, 270 * j)) for j, i in enumerate((0, 14, 23, 25, 29, 40))]; E_.补色(P); q_ = np.array([c for a_, _ in 格们[:8] for c in a_[a_[..., 3] > 127][:, :3]]); v_, n_ = np.unique(q_, axis=0, return_counts=True); [P.paste(tuple(int(z) for z in v_[j]), (i % 20 * 24, 400 + i // 20 * 60, i % 20 * 24 + 24, 460 + i // 20 * 60)) for i, j in enumerate(np.argsort(-n_)[:40])]; P = P.quantize(255, dither=0); G = [q.resize((960, 540), 0).quantize(palette=P, dither=0) for q in L]; G[0].save(存 / '大耳朵_吸一口吹回去.gif', save_all=True, append_images=G[1:], duration=[100] * (len(G) - 1) + [700], loop=0, disposal=1)
