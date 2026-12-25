"""凉沟木楼梯上的大耳朵：一根铁管盘成壳，外头那一圈伸出去就是脖子，顶着一朵又薄又大的喇叭花。没有眼睛。
  python3 -B 大耳朵.py 看 | 交   → art/sand_town/大耳朵/
板子 270×240，左上角 = 沟坐标 (1080,1660) = 镇坐标 (6520,-1785)。"""
import 底; from 底 import *; import json, subprocess, functools
存 = CLOUD / 'art/sand_town/大耳朵'; 试 = Path('/private/tmp/claude-501/s/328603083960/scratchpad/秤'); 宽_, 高_ = 270, 240; 镜 = (1000, 1660)
# 沟里的光：右边那道亮口照过来，四周是绿的。漆还是那身黑漆，只是受光的面偏橄榄，底下反上来的是叶子的绿
膜 = np.zeros((7, 3)) + 9; MATS += [膜]
底.R[id(漆)] = ramp9([(.190, .022, 24), (.222, .024, 28), (.262, .026, 40), (.318, .030, 62), (.395, .040, 88), (.510, .058, 104)])
底.暖[id(漆)] = ramp9([(.200, .024, 50), (.236, .030, 80), (.284, .040, 105), (.340, .050, 118), (.410, .058, 124)])
底.R[id(膜)] = ramp9([(.215, .040, 24), (.285, .062, 30), (.370, .084, 40), (.470, .098, 54), (.590, .104, 70), (.730, .100, 88), (.860, .076, 102)])
底.亮边[:] = [np.array(c, np.uint8) for c in ((240, 240, 192), (190, 188, 122), (122, 122, 76))]
心 = np.array((172., 137.)); 瓣数 = 11; 级 = lambda x: 230 - 9.2 * np.floor((x - 99) / 10.1); 坡 = lambda x: 230 - 9.2 * (x - 104) / 10.1
阶 = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
def 足(s, 波=0.):
    """趴在楼梯上的那片脚：底下照着台阶一级一级搭下去，前头圆，后头收成一条尾巴。"""
    x0, x1 = 112., 236.; u = (s.X - x0) / (x1 - x0); 厚 = 20 * np.clip(u / .10, 0, 1) ** .5 * np.clip((1 - u) / .55, 0, 1) ** .7 + .8 * np.sin(s.X / 9 - 波 * 2 * math.pi) * (u < .8); 顶 = 坡(s.X) - 厚 - 2; m = (u > 0) & (u < 1) & (s.Y > 顶) & (s.Y < 级(s.X) + .5)
    k = np.clip((s.Y - 顶) / np.maximum(厚 + 4, 1), 0, 1); s.put(m, 8 + 9 * np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)) - 3 * k, 漆, -.02); l = s.X * .74 - s.Y * .67; 褶 = np.mod(l + 1.5 * k, 8.5); s.tint(m & (褶 < 1.5), -.13); s.tint(m & (褶 > 5.5) & (k < .5), .07); s.tint(m & (k > .72), -.06); s.E[m & (s.Y > 级(s.X) - 10)] = 0
    for i in range(2, 12):      # 每一级上扒着一只脚趾头
        x, y = 99 + 10.1 * i + 2.5, 230 - 9.2 * i; s.stone(x, y - 2.2, 3.4, 2.6, 2, 锈铁 if i in (4, 9) else 漆, 19, .07, 2, .10, i)
def 壳(s, 气=0.):
    """盘三圈，越往外越粗。返回最外头那一圈的头在哪，脖子从那儿接着走，是同一根。"""
    P = [];
    for k in np.linspace(0, 1, 30): a = math.radians(-90 + 900 * (1 - k)); r = (2.5 + 23.5 * k ** .85) * (1 + .018 * 气); P.append((心[0] + r * math.cos(a), 心[1] + r * .94 * math.sin(a), k))
    n = len(P); s.put(np.hypot(s.X - 心[0], s.Y - 心[1]) < 17, 26, 漆, -.12)
    for i in range(n - 1):      # 里头的圈往外鼓，盖着外头的圈
        k = P[i][2]; w = 6 + 11.5 * k; s.tube([P[i][:2], P[i + 1][:2]], w, w + .4, 漆, 38 - 15 * k, .03 - .05 * (1 - k))
    q = np.array([p[:2] for p in P]); v = np.linspace(0, n - 1, 420); q = np.stack([np.interp(v, np.arange(n), q[:, j]) for j in (0, 1)], 1); K = v / (n - 1); d = np.hypot(s.X[..., None] - q[:, 0], s.Y[..., None] - q[:, 1]) - (3 + 5.75 * K); i = d.argmin(-1); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; 里 = (d.min(-1) < .3) & (s.M == MATS_(漆)) & (s.Z > 20)
    s.tint(里 & (np.mod(L[i], 21) < 1.3), -.17); s.tint(里 & (np.mod(L[i], 21) > 1.3) & (np.mod(L[i], 21) < 3), .09)      # 一节一节的接缝
    for a in (62, 116, 204, 262): j = int(np.abs(L - a).argmin()) if a < L[-1] else -1; s.stone(*(q[j] if j >= 0 else q[-6]), 1.2, 1.2, 1, 白铁, 44, .12, 2, 0)
    s.stone(*心, 4.2, 4, 2, 黄铜, 41, .02, 2, 0); s.stone(*心, 1.7, 1.7, 1, 黑洞, 46, 0, 2, 0)
    e = (q[i] - 心); e = e / np.maximum(np.hypot(e[..., 0], e[..., 1]), 1)[..., None]; 横 = ((s.X - q[i][..., 0]) * e[..., 0] + (s.Y - q[i][..., 1]) * e[..., 1]) / (3 + 5.75 * K[i]); 迎 = e[..., 0] * .68 - e[..., 1] * .72; s.tint(里 & (横 < -.55), -.16); s.tint(里 & (横 > .1) & (横 < .72), .17 * np.clip(迎 + .25, 0, 1.1)); s.tint(里 & (横 > .2), -.05 * (迎 < -.4))      # 每一圈的肩膀吃光，两圈挨着的缝压暗
    补 = 里 & (np.abs(s.X - 191) < 8) & (np.abs(s.Y - 147) < 6.5) & (K[i] > .62); s.put(补, s.Z + .6, 锈铁, .03); 掉漆(s, 里 & ~补, .55, 3); return P
def 裙(s, 波=0.):
    """脚上翻起来的一道厚边，裹着壳的下半边：壳是坐进去的，不是搁在上头的。"""
    Q = [(133, 184), (143, 173), (152, 167), (166, 165), (180, 160), (191, 151), (199, 139), (207, 131), (218, 124)]; Q = [(x, y + .7 * math.sin(i * 1.3 - 波 * 2 * math.pi)) for i, (x, y) in enumerate(Q)]; m = s.tube(Q[:5], 5, 13, 漆, 30, .02) | s.tube(Q[4:], 13, 4, 漆, 30, .02); l = s.X * .8 - s.Y * .6; m &= s.Z > 29; s.tint(m & (np.mod(l + 2 * np.sin(s.Y / 5), 7) < 1.3), -.15); s.tint(m & (np.mod(l, 7) > 4.5), .06)
def 鞍(s):
    for x in (143., 211.):      # 两道铁箍把壳扣在脚上
        y = float(坡(np.array(x))); 有 = s.M >= 0; s.tube([(x - 7, y - 19), (x + 1, y - 10), (x + 6, y - 1)], 3.4, 3, 锈铁, 38, .02); s.cut(~有); s.stone(x + 1, y - 10, 1.2, 1.2, 1, 白铁, 45, .1, 2, 0)
# 三个架势：朝下听、甩过来的半道、朝上听姥姥家。脖子的拐点、花根、花朝哪、口正不正
架 = [([(152, 107), (133, 108), (121, 120)], (117, 131), 122., .46), ([(151, 107), (133, 104), (121, 100)], (111, 97), 205., .60), ([(150, 107), (134, 100), (130, 82)], (139, 68), 306., .46)]
def 势(k):
    k = float(np.clip(k, -.12, 2.12)); w = [(k - 1) * (k - 2) / 2, -k * (k - 2), k * (k - 1) / 2]; g = lambda f: sum(q * np.array(f(a), float) for q, a in zip(w, 架)); return [tuple(p) for p in g(lambda a: a[0])], tuple(g(lambda a: a[1])), float(g(lambda a: a[2])), float(g(lambda a: a[3]))
def 脖子(s, P, 根, 圈):
    Q = [圈[-3][:2], 圈[-1][:2]] + P + [根]; s.tube(Q, 17.6, 8.5, 漆, 23.2, .03, pw=.8); q = np.array(spline(Q))[:, :2]; v = np.linspace(0, len(q) - 1, 260); q = np.stack([np.interp(v, np.arange(len(q)), q[:, j]) for j in (0, 1)], 1); d = np.hypot(s.X[..., None] - q[:, 0], s.Y[..., None] - q[:, 1]); i = d.argmin(-1); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; l = L[i]; m = (d.min(-1) < 8.8 - 4.4 * i / 260) & (s.M == MATS_(漆)) & (l > 22) & (s.Z > 20)
    s.tint(m & (np.mod(l, 5) < 1.4), -.17); s.tint(m & (np.mod(l, 5) > 2.6), .07)
    for a in (22, L[-1] - 3): b = (np.abs(l - a) < 1.7) & (d.min(-1) < 9.6 - 4.4 * i / 260); s.put(b, 36, 锈铁, .10)
def 大花(s, c, 朝, r, 扁, 相=0., 抖=.02, 深=36, z=34):
    """薄的：越靠边越透光。一褶亮一褶暗，褶尖上一根铁骨。边上的抖是一圈一圈跑的。"""
    a = math.radians(朝); f = np.array((math.cos(a), math.sin(a))); n = np.array((-f[1], f[0])); 长_ = 深 * math.sqrt(1 - 扁 ** 2); o = np.array(c) + f * 长_; dx, dy = s.X - c[0], s.Y - c[1]; p, q = dx * f[0] + dy * f[1], dx * n[0] + dy * n[1]
    u = np.clip(p / 长_, 0, 1); w = 4.6 + (r * .97 - 4.6) * u ** 2.5; 筒 = (p > -1) & (p < 长_ + 1) & (np.abs(q) < w); k = np.clip(q / w, -1, 1); 褶 = np.mod(np.arcsin(k) * 瓣数 / math.pi + .5, 1); s.put(筒 & (u < .52), z + 5 * np.sqrt(1 - k ** 2), 漆, .04); s.put(筒 & (u >= .52), z + 3 + 3 * np.sqrt(1 - k ** 2), 膜, -.08); s.T[筒] += np.where(褶 < .5, .05, -.08)[筒]; s.tint(筒 & (np.abs(u - .52) < .03), -.15); s.tint(筒 & (np.abs(褶 - .5) < .09) & (u > .1), .08)
    P, Q = (s.X - o[0]) * f[0] + (s.Y - o[1]) * f[1], (s.X - o[0]) * n[0] + (s.Y - o[1]) * n[1]; th = np.arctan2(P / 扁, Q); rho = np.hypot(P / 扁, Q) / r; t2 = 2 * math.pi
    φ = np.mod(th / t2 * 瓣数 + .06 * np.sin(th * 2 + 1), 1); 尖 = 1 - np.abs(2 * φ - 1); 口 = .90 + .13 * 尖 ** .7 + .03 * np.sin(th * 2 + 1) + 抖 * (np.sin(th * 5 - 相 * t2) + .6 * np.sin(th * 8 + 相 * 2 * t2)); 内 = rho < 口
    s.cut(内); 光向 = np.array((.70, -.72)); 向 = ((s.X - o[0]) * 光向[0] + (s.Y - o[1]) * 光向[1]) / r; 透 = 阶(.42, .98, rho); 面 = np.where(φ < .5, .12, -.12) * 阶(.22, .6, rho)
    s.put(内, z + 8 + 3 * rho, 膜, -.17); s.T[内] += (.62 * 透 * (.74 + .5 * np.clip(向, -.7, 1)) + 面 + .05 * s.nz(9, 6, 5))[内]
    s.tint(内 & (尖 < .10) & (rho > .30), -.12); s.tint(内 & (尖 > .93) & (rho > .34) & (rho < .92), -.17); 沿 = 内 & (rho > 口 - 1.3 / r / np.maximum(np.hypot(np.sin(th) * 扁, np.cos(th)), .4)); s.tint(沿, .16)
    s.tint(内 & (np.abs(rho - .62) < .022 + .008 / 扁), -.07); 补 = 内 & (φ > .12) & (φ < .86) & (np.floor(np.mod(th / t2, 1) * 瓣数) == 3) & (rho > .52) & (rho < .80); s.tint(补, -.13)
    s.put(内 & (rho < .40) & (rho > .25) & (s.nz(5, 4, 8) > -.05), s.Z, 锈铁, .03); g = np.hypot((P + 长_ * .12) / 扁, Q) / r; s.tint(内 & (g < .30) & (g > .23), .12); 喉 = 内 & (g < .235); s.cut(喉); s.put(喉, z + 4, 黑洞, 0)
def 只(k, 相=0., 抖=.02, 偏=0., 探=0., 气=0., 波=0.):
    """k：0 朝下，2 朝上。偏：花口多转几度。探：往听见的那边伸几像素。"""
    P, 根, 朝, 扁 = 势(k); a = math.radians(朝 + 偏); d = np.array((math.cos(a), math.sin(a))) * 探; P = [tuple(np.array(p) + d * j) for p, j in zip(P, (.2, .5, .85))]; 根 = tuple(np.array(根) + d); s = F(宽_, 高_, 71); 足(s, 波); 圈 = 壳(s, 气); 裙(s, 波); 脖子(s, P, 根, 圈); 鞍(s); 大花(s, 根, 朝 + 偏, 39, 扁, 相, 抖); return 照(s, 光=(.68, -.66, .20), 底=.12, 亮=.60, 天=.15, 反=.26, 边=1.15)
@functools.lru_cache(None)
def 底片(): f = 试 / '耳底.png'; subprocess.run([sys.executable, '-B', 'tools/lianggou_look.py', str(f), *map(str, 镜)], cwd=STEAM, check=True, stdout=subprocess.DEVNULL); return Image.open(f).convert('RGBA')
def 章(o, x, y, 帧=0):
    m = json.loads((STEAM / 'art/octo/octo.json').read_text()); w, h = m['frame']; i = m['anims']['idle']['frames'][帧 % 6]; q = Image.open(STEAM / 'art/octo/octo.png').convert('RGBA').crop((i % m['cols'] * w, i // m['cols'] * h, i % m['cols'] * w + w, i // m['cols'] * h + h)); c = Image.new('RGBA', o.size); c.paste(q, (x - m['anchor'][0], y - m['anchor'][1])); o.alpha_composite(c)
def 摆(a, 她=(150, 240), 帧=0): o = 底片().copy(); c = Image.new('RGBA', o.size); c.paste(Image.fromarray(a), (80, 0)); o.alpha_composite(c); 她 and 章(o, *她, 帧); return o.convert('RGB')
if __name__ == '__main__' and sys.argv[1] == '看':
    L = [摆(只(k)) for k in (0, 1, 2)]; g = L[0].convert('L').convert('RGB'); o = Image.new('RGB', (1930, 1090)); [o.paste(q.crop((60, 0, 380, 270)).resize((960, 810), 0).crop((0, 0, 960, 540)) if 0 else q.resize((960, 540), 0), (i % 2 * 965, i // 2 * 545)) for i, q in enumerate(L + [g])]; o.save(试 / '耳.png'); L[0].crop((130, 60, 370, 250)).resize((1440, 1140), 0).save(试 / '耳大.png')
def 键_(t, K):
    for (a, x), (b, y) in zip(K, K[1:]):
        if t <= b: return x + (y - x) * float(阶(a, b, t))
    return K[-1][1]
一圈 = 7.0
def 演(t):
    """7 秒一圈：朝下 4 秒（1.7 秒听见「嗒」一声，猛地探过去，没有第二声，慢慢缩回来），朝上 3 秒。转头先往反方向收一点，到了冲过头再回来。"""
    k = 键_(t, [(0, 0), (3.5, 0), (3.65, -.10), (4.1, 2.10), (4.35, 1.96), (4.55, 2), (6.4, 2), (6.52, 2.08), (6.9, -.08), (7, 0)]); 听 = 键_(t, [(0, 0), (1.7, 0), (1.8, 1), (2.3, 1), (3.0, 0), (7, 0)])
    偏 = 5 * math.sin(2 * math.pi * t / 3.5) * (1 - 听) * (k < .2) + 6 * math.sin(2 * math.pi * (t - 4.55) / 1.85) * (4.55 < t < 6.4) - 9 * 听; 颤 = .030 * math.exp(-max(t - 1.8, 0) * 1.6) * (t >= 1.8) + .030 * math.exp(-max(t - 4.1, 0) * 3) * (t >= 4.1)
    return dict(k=k, 相=t * 10 / 7 * 2, 抖=.016 + 颤, 偏=偏, 探=9 * 听, 气=math.sin(2 * math.pi * t / 3.5), 波=t / 7)
if __name__ == '__main__' and sys.argv[1] == '交':
    存.mkdir(parents=True, exist_ok=True); A = [只(**演(i / 10)) for i in range(70)]; L = [摆(a, 帧=int(i / 2) % 6) for i, a in enumerate(A)]; P = Image.new('RGB', (480, 270 * 4)); [P.paste(L[i], (0, 270 * j)) for j, i in enumerate((0, 20, 41, 55))]; P = P.quantize(255, dither=0); G = [q.resize((960, 540), 0).quantize(palette=P, dither=0) for q in L]
    G[0].save(存 / '大耳朵_一圈_7秒.gif', save_all=True, append_images=G[1:], duration=100, loop=0, disposal=1); a, b = 摆(只(0)), 摆(只(2)); o = Image.new('RGB', (1448, 1084), (24, 18, 18)); 灰 = a.convert('L').resize((120, 68), Image.BOX).resize((720, 408), 0).convert('RGB')
    o.paste(a.resize((720, 405), 0), (0, 0)); o.paste(b.resize((720, 405), 0), (728, 0)); o.paste(a.crop((130, 60, 370, 222)).resize((960, 648), 0), (0, 413)); o.paste(灰.crop((116, 0, 596, 408)), (968, 413)); o.save(存 / '大耳朵_朝下_朝上_4倍_去色.png')
    q = Image.new('RGB', (1448, 1636)); [q.paste(L[i].crop((120, 0, 420, 270)).resize((480, 432), 0), (j % 3 * 484, j // 3 * 408)) for j, i in enumerate((0, 16, 18, 26, 36, 38, 40, 42, 52, 66, 68, 69))]; q.save(试 / '耳格.png')
