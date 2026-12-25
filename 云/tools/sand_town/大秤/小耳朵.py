"""暗渠洞顶上的小耳朵：一根软管吊着一朵铁皮喇叭花，没有眼睛，靠听。和大秤、飞碟一家：外头黑漆旧铁，里头磨亮的黄铜。
  python3 -B 小耳朵.py 看   → 草稿
  python3 -B 小耳朵.py 交   → art/sand_town/小耳朵/ 里的图、动图和 小耳朵.json"""
from 动 import *; from 笔 import 土 as 沙土, _blur
存 = CLOUD / 'art/sand_town/小耳朵'; 格宽, 格高 = 144, 92; 根 = (72, 8)      # 管子根在格子正中，朝左直接翻
瓣 = 9
def 条管(s, P, w0, w1, z=0., 箍=(), t=0.):
    """软管：一节一节的褶，几道铁箍。"""
    s.tube(P, w0, w1, 漆, z, t); q = np.array(spline(P)); v = np.linspace(0, len(q) - 1, 160); q = np.stack([np.interp(v, np.arange(len(q)), q[:, j]) for j in (0, 1)], 1); d = np.hypot(s.X[..., None] - q[:, 0], s.Y[..., None] - q[:, 1]); i = d.argmin(-1); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; l = L[i]; m = (d.min(-1) < max(w0, w1) / 2 + .3) & (s.M == MATS_(漆)); s.tint(m & (np.mod(l, 4) < 1.2), -.20); s.tint(m & (np.mod(l, 4) > 2), .10)
    for k in 箍: b = (np.abs(l - k * L[-1]) < 1.6) & (d.min(-1) < max(w0, w1) / 2 + .9); s.put(b, z + 6, 锈铁, .12)
def 花(s, c, 朝, r, 扁, 翻=0., 抖=0., 相=0., z=30, 深=None):
    """喇叭花。c 花根，朝 朝哪边（度，0 往右，90 往下），r 口多大，扁 口有多正对着我们，翻 瓣尖往外翻几成，深 花筒多长。"""
    a = math.radians(朝); f = np.array((math.cos(a), math.sin(a))); n = np.array((-f[1], f[0])); 深 = r * 1.2 if 深 is None else 深; 长_ = 深 * math.sqrt(max(1 - 扁 ** 2, .05)); o = np.array(c) + f * 长_; dx, dy = s.X - c[0], s.Y - c[1]; p = dx * f[0] + dy * f[1]; q = dx * n[0] + dy * n[1]
    u = np.clip(p / 长_, 0, 1); w = 3 + (r - 3) * u ** 2.2; 筒 = (p > -1) & (p < 长_ + .5) & (np.abs(q) < w); k = np.clip(q / np.maximum(w, 1), -1, 1); s.put(筒, z + 5 * np.sqrt(1 - k ** 2) + 2 * u, 漆, .05); s.tint(筒 & (np.abs(np.mod(np.arcsin(k) * 瓣 / math.pi + .5, 1) - .5) < .10), -.15); s.tint(筒 & (np.abs(p - 1.5) < 1.2), .12)
    P, Q = (s.X - o[0]) * f[0] + (s.Y - o[1]) * f[1], (s.X - o[0]) * n[0] + (s.Y - o[1]) * n[1]; th = np.arctan2(P / 扁, Q); rho = np.hypot(P / 扁, Q) / r; 波 = 2 * np.abs(np.cos(th * 瓣 / 2 + .2)) ** .7 - 1; 口 = 1 + (.05 + .07 * 翻) * 波 + 抖 * np.sin(th * 3 + 相 * 2 * math.pi) + .03 * np.sin(th * 2 + 1)
    内 = rho < 口; 受 = np.clip((P * f[1] / 扁 + Q * n[1]) / r, -1, 1)      # 受：这一面朝不朝天。喇叭里头，下半边朝天，亮
    s.put(内, z + 9 + 4 * rho - 翻 * 7 * np.clip(rho - .72, 0, 1), 黄铜, -.05); s.T[内] += (.20 * 受 + .16 * np.clip(rho - .45, 0, .6))[内]; s.tint(内 & (波 < -.45) & (rho > .40), -.17 - .06 * 翻); 圈 = 内 & (np.abs(rho - .66) < .9 / r / max(扁, .5)); s.tint(圈, -.10); 沿 = 内 & (rho > 口 - 1.6 / r / max(扁, .5)); s.tint(沿, .22); 锈_ = 内 & (rho > .5) & ~沿 & (s.nz(5, 4, 9) > .27); s.put(锈_, s.Z, 锈铁, .02)
    # 喉咙往花根那边偏一点，看得出是个筒；口上一圈磨亮的
    g = np.hypot((P + 长_ * .10) / 扁, Q) / r; 喉 = 内 & (g < .30); s.tint(内 & (g < .40) & (g > .30), .10); s.cut(喉); s.put(喉, z + 5, 黑洞, .02)
def 苞(s, c, 朝, 长_, w, 拧=0., z=30):
    """捂紧了：花瓣一片压一片，拧成一个尖。"""
    a = math.radians(朝); f = (math.cos(a), math.sin(a)); dx, dy = s.X - c[0], s.Y - c[1]; p = dx * f[0] + dy * f[1]; q = -dx * f[1] + dy * f[0]; u = np.clip(p / 长_, 0, 1); 宽_ = w * (np.sin(np.clip(u * 1.08 + .10, 0, 1) ** .8 * math.pi) ** .8) + 1.0 * (u < .9); m = (p > -.5) & (p < 长_) & (np.abs(q) < 宽_); k = np.clip(q / np.maximum(宽_, 1), -1, 1); s.put(m, z + 6 * np.sqrt(1 - k * k), 漆, .10); 旋 = np.mod(np.arcsin(k) / math.pi * 2.2 + u * 1.5 + 拧, 1); s.Z[m] += (2.2 * 旋)[m]; s.tint(m & (旋 < .16), -.20); s.tint(m & (旋 > .84), .16); 铜 = m & (旋 > .70) & (u > .12); s.put(铜, s.Z + .5, 黄铜, .26); s.tint(铜 & (旋 < .78), -.16); 尖 = m & (u > .80); s.put(尖, s.Z + .8, 黄铜, .22)      # 瓣边上露一线黄铜
def 座(s):
    x, y = 根; s.stone(x, y - 2, 8.5, 4.4, 4, 漆, 18, .06, 3, .1); s.tube([(x, y - 2), (x, y + 3)], 7, 6.4, 锈铁, 24, .08); [铆(s, x + d, y - 2.4, t=.2) for d in (-6, 6)]
态 = dict(      # 花根在哪（离管子根）、朝哪、口多大、多正、翻几成、膝盖往哪拐
    垂=dict(d=(0., 33.), 朝=90., r=11.5, 扁=.40, 翻=0., 膝=(3.5, .5)), 竖=dict(d=(19., 27.), 朝=24., r=16., 扁=.52, 翻=.1, 膝=(-10., .72)), 缩=dict(d=(9., 25.), 朝=30., r=10.5, 扁=.42, 翻=0., 膝=(-14., .80)), 喷=dict(d=(23., 28.), 朝=22., r=22., 扁=.66, 翻=1., 膝=(-9., .66)))
def 混(a, b, k): A, B = 态[a], 态[b]; return {n: tuple(np.array(A[n]) * (1 - k) + np.array(B[n]) * k) if isinstance(A[n], tuple) else A[n] * (1 - k) + B[n] * k for n in A}
def 出(s): return 照(s, 底=.13, 亮=.60, 天=.17, 边=.85)
def 只(v, 垂=44, 抖=0., 相=0., 晃=0., 暗=0.):
    s = F(格宽, 格高, 5); 座(s); g = 垂 / 44; x, y = 根; dx, dy = v['d']; bx, by = x + dx + 晃, y + 2 + dy * (g if dx < 6 else .35 + .65 * g); kx, ky = x + v['膝'][0] + 晃 * .4, y + 2 + (by - y - 2) * v['膝'][1]
    P = [(x, y + 1), (x + (kx - x) * .55, y + 2 + (ky - y) * .45), (kx, ky), (bx, by)] if dx > 6 else [(x, y + 1), (kx, ky), (bx, by)]; 条管(s, P, 6.6, 5.2, 16, (.22, .93)); 花(s, (bx, by), v['朝'] - 晃 * 1.5, v['r'], v['扁'], v['翻'], 抖, 相, 深=v.get('深')); s.tint(s.M >= 0, -暗) if 暗 else None; return 出(s)
def 捂(i, 垂=44):
    """大喝水的在吼：脖子盘上去，花口拧紧，贴着洞顶抖。"""
    s = F(格宽, 格高, 5); 座(s); g = .62 + .38 * 垂 / 44; x, y = 根; j = (0, 1, 0, -1)[i]; e = (0, 0, 1, 0)[i]; P = [(x, y + 1), (x - 8 * g, y + 7 * g), (x - 9 * g, y + 15 * g), (x + 1, y + 17 * g + e), (x + 8 * g + j, y + 11 * g + e), (x + 5 * g + j, y + 6 * g + 3)]; 条管(s, P[:4], 6.6, 6, 16, (.35,)); 条管(s, [P[3], (x + 7 * g + j, y + 19 * g + e), (x + 6 * g + j, y + 24 * g + e)], 6, 5.2, 20, (.8,)); 苞(s, (x + 6 * g + j, y + 23 * g + e), 118 + 5 * j, 17, 7.4, .06 * j, 34); return 出(s)
def 瘪(i, 垂=44):
    """管子断了，没气了：先抽一下，花口缩小、扁下去，脖子从半当中折了，头歪到一边，荡两下，不动了。"""
    k = (.0, .22, .45, .68, .86, .96, 1., 1.)[i]; w = (2.5, -2., 3.5, 1.5, -2.5, 1.6, -.8, 0)[i]; r = (12.8, 11.5, 10.4, 9.6, 9., 8.8, 8.8, 8.8)[i]
    s = F(格宽, 格高, 5); 座(s); g = 垂 / 44; x, y = 根; 折 = (x + 4 + 7 * k + w * .3, y + 2 + (17 - 3 * k) * g); 头 = (x + 5 * k + w, y + 2 + (33 + 2.5 * k) * g + (2 * k if 垂 < 40 else 0)); 条管(s, [(x, y + 1), (x + 2 + 2 * k, y + 2 + 9 * g), 折], 6.6 - .8 * k, 5.6 - 1.4 * k, 16, (.35,)); 条管(s, [折, ((折[0] + 头[0]) / 2 + 2 + .5 * k, (折[1] + 头[1]) / 2), 头], 5.6 - 1.4 * k, 5.2 - k, 15, (.86,)); 花(s, 头, 90 + 16 * k + w * 2, r, .40 - .16 * k, 0., .05 + .10 * k, .2, 深=12.5 - 2 * k); s.tint(s.M >= 0, -.10 * k); return 出(s)
def 动作(垂=44):
    τ = 2 * math.pi; 垂着 = [只(态['垂'], 垂, .05, i / 6, 1.3 * math.sin(τ * i / 6)) for i in range(6)]
    竖起 = [只(混('垂', '竖', k), 垂, .03, k) for k in (.30, .78, 1.12, 1.)]; 听 = [只({**混('竖', '喷', .10 + .10 * math.sin(τ * i / 4)), '翻': .15}, 垂, .035, i / 4) for i in range(4)]
    喷 = [只(混('竖', '缩', .7), 垂), 只(混('竖', '缩', 1.1), 垂), 只(混('缩', '喷', .85), 垂, .03, 0), 只(混('缩', '喷', 1.12), 垂, .07, .2), 只(混('缩', '喷', 1.), 垂, .06, .55), 只(混('缩', '喷', 1.04), 垂, .07, .9), 只(混('喷', '竖', .55), 垂, .03, .3), 只(混('喷', '竖', 1.), 垂)]
    return dict(hang=垂着, perk=竖起, alert=听, puff=喷, deaf=[捂(i, 垂) for i in range(4)], die=[瘪(i, 垂) for i in range(8)])
def 细管(x0, x1, y=6.):
    """洞顶那条：一段段接起来的旧管，几处用铁卡子钉在石头上，有一段往下坠。y 是管子中线。"""
    w = x1 - x0; s = F(w, 28, 9); yy = lambda x: y + (1.6 * math.sin((x + x0) / 37) + 1.2 * math.sin((x + x0) / 13.5)) * min(1, max(0, min(x, w - x)) / 24); s.tube([(x, yy(x)) for x in range(-6, w + 12, 9)], 4.6, None, 漆, 10, .08)
    for k, x in enumerate(range(18, w, 74)): s.poly([(x - 3, yy(x) - 6), (x + 3, yy(x) - 6.4), (x + 2.6, yy(x) + 3.4), (x - 2.6, yy(x) + 3.2)], 18, 锈铁, .06); 铆(s, x, yy(x) - 4, t=.2, r=.9)
    for x in range(52, w, 74): s.tube([(x - 2.4, yy(x)), (x + 2.4, yy(x))], 6.4, None, 锈铁, 14, .02)      # 接头
    掉漆(s, s.M == MATS_(漆), .5, 4); return 照(s, 底=.12, 亮=.42, 天=.12, 边=.5)
def 她(o, x, y, 帧, 左_=False):
    M = json.loads((STEAM / 'art/octo/octo.json').read_text()); q = Image.open(STEAM / 'art/octo/octo.png').convert('RGBA'); w, h = M['frame']; q = q.crop((帧 % M['cols'] * w, 帧 // M['cols'] * h, 帧 % M['cols'] * w + w, 帧 // M['cols'] * h + h)); ax = M['anchor'][0]
    if 左_: q = q.transpose(Image.FLIP_LEFT_RIGHT); ax = w - ax
    o.alpha_composite(q, (max(round(x - ax), 0), round(y - M['anchor'][1])))
def 渠(镜, 名='渠'):
    f = 试 / f'{名}_{镜[0]}_{镜[1]}.png'; f.exists() or subprocess.run([sys.executable, '-B', 'tools/town_map.py', '屏', *map(str, 镜), str(f), '--newlook'], cwd=STEAM, check=True, stdout=subprocess.DEVNULL); return Image.open(f).convert('RGBA')
# ---- 接头：细管从洞顶垂下来一个弯，弯底用一圈箍连着，箍松了
接宽, 接高 = 64, 102; 接心 = (32, 12)      # 格里 (32,12) = 洞顶那条管子的中线，正对 x 3390
def 接头(落, 西=(0., 0.), 东=(0., 0.), 箍=(0., 0., 0.), 断=False):
    """落：弯底离洞顶那条管多远。西、东：两头各自歪开几像素。箍：(往右, 往下, 斜几度)。"""
    s = F(接宽, 接高, 13); y0 = 接心[1]; b = y0 + 落; w, e = np.array(西, float), np.array(东, float); yy = lambda x: y0
    左管 = [(-6, yy(-6)), (10, yy(10)), (18, y0 + 2.5), (20.6, y0 + 9), (20.4 + w[0] * .5, b - 14 + w[1] * .4)] + ([(23.4 + w[0], b - 2.6 + w[1]), (28.6 + w[0] * 1.2, b + .6 + w[1])] if not 断 else [(21 + w[0], b - 5 + w[1]), (24 + w[0] * 1.3, b + w[1])])
    右管 = [(70, yy(70)), (54, yy(54)), (46, y0 + 2.5), (43.4, y0 + 9), (43.6 + e[0] * .5, b - 14 + e[1] * .4)] + ([(40.6 + e[0], b - 2.6 + e[1]), (35.4 + e[0], b + .6 + e[1])] if not 断 else [(43 + e[0], b - 6 + e[1]), (41.6 + e[0] * 1.3, b - 1 + e[1])])
    for P, k in ((左管, .62), (右管, .62)): 条管(s, P, 4.8, 5.2, 14, (k,))
    for P in (左管, 右管):      # 管口：磨亮的一圈
        a, c = np.array(P[-2]), np.array(P[-1]); n = (c - a) / np.hypot(*(c - a)); s.tube([tuple(c - n * 1.6), tuple(c)], 6.4, None, 白铁, 20, -.02)
        if 断: s.stone(*(c + n * .2), 1.7, 1.7, 1, 黑洞, 30, .02, 2, 0)
    gx, gy, 斜 = 箍; a = math.radians(斜 + 14); cx, cy = 32 + gx, b + .4 + gy; dx, dy = s.X - cx, s.Y - cy; u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a); d = np.hypot(u / 3.6, v / 7.4); 环 = (d < 1) & (d > .60); s.tint((d < 1.25) & ~环 & (s.M >= 0), -.14); s.put(环, 34 - 1.2 * np.abs(u), 黄铜, .16); s.stone(cx + 8 * math.sin(a), cy - 8.4 * math.cos(a), 1.5, 2.2, 1.5, 白铁, 38, .16, 2, 0)      # 松了的箍，斜挂着，螺丝冒出来一截
    s.tube([(cx + .4, cy + 6), (cx + 2, cy + 10), (cx + 1, cy + 14)] if gy < 25 else [(cx - 5, cy + 1), (cx - 9, cy + 3), (cx - 14, cy + 2.6)], 2.4, 1.6, 酒, 30, .10); return 照(s, 底=.13, 亮=.56, 天=.16, 边=.7)      # 有人拿红布条缠过，散了
_N = {}
def 汽(w, h, 源, 朝, t, 张=.3, 劲=230., 久=.35, 粗=1., n=22, 种=3, 命=.62, 循环=0.):
    """一股气带着墙灰：出口又快又密，出去就慢、就散，越飘越大越淡。"""
    r = np.random.default_rng(种); y, x = np.mgrid[0:h, 0:w] + .5; N = _N.setdefault((w, h), noise(w, h, 5, 3, 8) - .5); o = np.zeros((h, w, 4), np.uint8); 场 = np.full((h, w), -9.); 龄 = np.ones((h, w)); 色 = np.array([(150, 104, 86), (196, 148, 118), (232, 194, 156)])
    for j in range(n):
        t0 = (j + r.uniform(-.3, .3)) / n * 久; g = 朝 + r.normal(0, 张 * .5); 快 = 劲 * r.uniform(.6, 1.1); 命_ = 命 * r.uniform(.75, 1.1); a = (t - t0) % 循环 if 循环 else t - t0
        if not 0 <= a < 命_: continue
        老 = a / 命_; 走 = 快 / 4.2 * (1 - math.exp(-4.2 * a)); cx, cy = 源[0] + math.cos(g) * 走, 源[1] + math.sin(g) * 走 - 5 * 老 ** 2; R_ = 粗 * (2.2 + 8.5 * 老 ** .7) * r.uniform(.8, 1.1); dx, dy = x - cx, y - cy; u, v = dx * math.cos(g) + dy * math.sin(g), -dx * math.sin(g) + dy * math.cos(g); f = (1 - np.hypot(u / (1 + 1.5 * (1 - 老)), v) / R_) * (1.15 - .5 * 老); q = f > 场; 场[q] = f[q]; 龄[q] = 老      # 连成一股：谁离得近听谁的
    龄 = _blur(龄, 2); m = 场 + N * (.25 + .9 * 龄) > .12 + .42 * 龄 ** 2; m = 长(m, 4); H_ = _blur(np.clip(场, -.5, 1), 1); p = np.pad(H_, 1, 'edge'); 亮_ = (p[2:, 1:-1] - p[:-2, 1:-1]) * 2.6 - (p[1:-1, 2:] - p[1:-1, :-2]) * 1.2 + N * .8 + .3 * (1 - 龄); o[m, :3] = 色[np.clip(np.floor(亮_ * 1.6 + 1.2), 0, 2).astype(int)][m]; o[m, 3] = np.array((200, 160, 118, 78, 44))[np.clip(np.floor(龄 * 5 + N), 0, 4).astype(int)][m]; return o
气宽, 气高, 气源 = 176, 112, (10, 24)      # 花口的喉咙对准格里 (10,24)
def 喷气(): return [汽(气宽, 气高, 气源, .40, .04 + i * .1, .34, 560., .36, 1.15, 46, 命=.50) for i in range(8)]
def 叠小(*L): o = Image.fromarray(L[0]); [o.alpha_composite(Image.fromarray(q)) for q in L[1:]]; return np.array(o)
def 接头组(落):
    b = 接心[1] + 落; 缝 = (32, b - 3); 静 = 接头(落); 拽 = [((0, 0), (0, 0), (0, 1, 6)), ((1.5, 3), (1, 3), (1, 4, 14)), ((0, -1), (0, -1), (0, 0, -4)), ((2, 4), (-1, 5), (1, 6, 22)), ((0, 5), (1, 6), (1, 8, 34))]
    P = [接头(落, *q) for q in 拽] + [接头(落, (-3, 7), (4, -2), (1, 19, 60), True), 接头(落, (-7, 4), (6, 1), (0, 29.6, 95), True), 接头(落, (-4, 5), (4, 2), (0, 29.6, 95), True)]
    P[5] = 叠小(P[5], 汽(接宽, 接高, (32, b), -.2, .08, 2.4, 90, .06, .7, 12, 种=5)); P[6] = 叠小(P[6], 汽(接宽, 接高, (32, b), -.2, .18, 2.4, 90, .06, .7, 12, 种=5)); 断 = [接头(落, (-4 + d, 5), (4 - d * .6, 2), (0, 29.6, 95), True) for d in (0, .8, 0, -.8)]
    漏 = [叠小(静, 汽(接宽, 接高, 缝, -1.2, i * .1, .5, 80, .4, .45, 9, 种=6, 命=.38, 循环=.4), 汽(接宽, 接高, (31, b + 4), 1.9, i * .1, .4, 60, .4, .4, 6, 种=9, 命=.36, 循环=.4)) for i in range(4)]; 喷_ = [叠小(q, 汽(接宽, 接高, (37.5, b + 2), 1.75, i * .1, .45, 150, .4, .75, 14, 种=7, 命=.40, 循环=.4)) for i, q in enumerate(断)]
    return dict(joint_idle=[静], joint_hiss=漏, joint_pull=P, joint_broken=[断[0]], joint_open=喷_)
sys.path.insert(0, str(CLOUD / 'art/sand_town/主角/_design'))
跑, 蜷, 站 = range(8, 14), range(14, 20), range(6)
层们 = dict(下层=dict(顶=-1254, 地=-1141, 垂=44, 落=52, 到=3480), 上层=dict(顶=-1396, 地=-1329, 垂=26, 落=31, 到=3440))      # 镇坐标；落 = 接头离细管多远
def 地们(顶, 镜):      # 从真画面里量不出来的脚底高，照台阶写
    return lambda x: int(round(float(np.interp(x, [3196, 3202, 3214, 3220, 3236, 3242], np.array([-1141, -1149, -1149, -1155, -1155, -1164])))))
def 布景(底, n, 镜):
    v = 层们[n]; a = 底.copy(); y = v['顶'] + 4 - 镜[1]; 贴 = lambda q, X, Y: (lambda im, X, Y: a.alpha_composite(im.crop((max(-X, 0), max(-Y, 0), im.width, im.height)), (max(X, 0), max(Y, 0))) if -im.width < X < 480 and -im.height < Y < 270 else None)(Image.fromarray(q), round(X), round(Y)); 贴(细管(3030, 3358), 3030 - 镜[0], y - 6); 贴(细管(3422, v['到'] + 4), 3422 - 镜[0], y - 6); return a, 贴, y
def 戏们():
    """新主角。她从东边跑过来 → 它听见，竖起来 → 喷，把她吹回去 → 大喝水的吼，它捂紧、接头漏气 → 她趁这时候跑过去。"""
    import hide_sim as HS
    镜 = (2960, -1370); G = 地们(0, 镜); A = 动作(44); J = 接头组(52); 气 = 喷气(); 底 = 渠(镜); h = HS.Hero(lambda x, y: y >= G(x), 3345, G(3345) - 1, -1); L = []; 段 = [('hang', 14), ('perk', 4), ('alert', 7), ('puff', 8), ('hang', 14), ('deaf', 26), ('hang', 8)]; 总 = sum(q[1] for q in 段); 团 = None
    for i in range(总):
        k = i
        for n, m in 段:
            if k < m: break
            k -= m
        a, 贴, y = 布景(底, '下层', 镜); 吼 = n == 'deaf'; 贴(J['joint_hiss'][i % 4] if 吼 else J['joint_idle'][0], 3358 - 镜[0], y - 12); q = A[n][k % len(A[n])]; 贴(q, 3060 - 镜[0] - 根[0], 层们['下层']['顶'] + 6 - 镜[1] - 根[1])
        飞 = i - 28
        if 0 <= 飞 < 11:
            if 团 is None: 团 = HS.Curl(h, G); x0 = h.px
            u = min(飞 / 7, 1); x = x0 + 118 * (1 - (1 - u) ** 1.6); q = 团.paint(1. if 飞 < 8 else 1 - (飞 - 7) / 4); 贴(q, x - 92 - 镜[0], G(x) - 1 - 24 * math.sin(math.pi * u) - 100 - 镜[1])
            if 飞 == 10: h = HS.Hero(lambda x, y: y >= G(x), x, G(x) - 1, -1)
        else:
            h.dir = -1 if 2 <= i < 17 or 48 <= i < 70 else 0
            for _ in range(6): h.step(1 / 60)
            贴(h.paint(.1), h.px - 92 - 镜[0], h.py - 100 - 镜[1])
        if n == 'puff' and k >= 2: 贴(气[k - 2], 3060 + 40 - 镜[0] - 气源[0], 层们['下层']['顶'] + 6 + 37 - 镜[1] - 气源[1])
        if n == 'hang' and i > 30 and k < 2: 贴(气[6 + k], 3060 + 40 - 镜[0] - 气源[0], 层们['下层']['顶'] + 6 + 37 - 镜[1] - 气源[1])
        L.append(a.convert('RGB'))
    return L
def 上层图():
    """新主角站在矮的那层：喇叭在她后头。"""
    import hide_sim as HS
    镜 = (2960, -1530); B = 动作(26); J = 接头组(31); O = []
    for (一, 二, j), 人们 in (((B['hang'][0], B['alert'][1], J['joint_idle'][0]), (3064, 3200, 3392)), ((B['deaf'][0], B['die'][7], J['joint_broken'][0]), (3064, 3352))):
        a, 贴, y = 布景(渠(镜), '上层', 镜); 贴(j, 3358 - 镜[0], y - 12); [贴(q, X - 镜[0] - 根[0], -1390 - 镜[1] - 根[1]) for q, X in ((一, 3060), (二, 3330))]
        for X in 人们: h = HS.Hero(lambda x, y: y >= -1328, X, -1329, -1); [h.step(1 / 60) for _ in range(30)]; 贴(h.paint(.1), h.px - 92 - 镜[0], -1329 - 100 - 镜[1])
        O.append(a.convert('RGB'))
    o = Image.new('RGB', (1440, 1628), (24, 18, 18)); [o.paste(大(q, 3), (0, 814 * i)) for i, q in enumerate(O)]; return o
def 表(A, D, 名):
    L = list(A); o = Image.new('RGBA', (格宽 * max(len(A[n]) for n in L), 格高 * len(L))); [o.paste(Image.fromarray(q), (格宽 * i, 格高 * j)) for j, n in enumerate(L) for i, q in enumerate(A[n])]; o.save(D / f'{名}.png'); return {n: [j, len(A[n])] for j, n in enumerate(L)}
if __name__ == '__main__':
    c = sys.argv[1]
    if c == '看':
        A = 动作(int(sys.argv[2]) if len(sys.argv) > 2 else 44); 行 = [A['hang'][:3] + A['deaf'][:3], A['perk'] + A['alert'][:2], A['puff'][1:7]]; o = Image.new('RGB', (6 * 432, 3 * 276), (72, 34, 30))
        for j, r in enumerate(行):
            for i, q in enumerate(r): q = Image.fromarray(q).resize((432, 276), 0); o.paste(q, (432 * i, 276 * j), q)
        o.save(试 / '耳.png')
    if c in ('戏', '交'):
        L = 戏们(); o = Image.new('RGB', (2 * 964, 3 * 544)); [o.paste(大(L[i], 2), (j % 2 * 964, j // 2 * 544)) for j, i in enumerate((8, 23, 29, 32, 52, 62))]; o.save(试 / '戏.png'); 上 = 上层图(); 上.save(试 / '上.png')
    if c == '交':
        存.mkdir(parents=True, exist_ok=True); J = dict(_说明='小耳朵.py 交 生成，别手改。100 毫秒一格。小耳朵朝右画，左右翻绕 根 的 x', 小耳朵=dict(格=[格宽, 格高], 根=list(根), 循环=['hang', 'alert', 'deaf'], 说明='每个动作 [第几行, 几格]。die 最后一格一直留着'), 层={})
        for n, v in 层们.items():
            行 = 表(动作(v['垂']), 存, f'小耳朵_{n}'); J['小耳朵']['动作'] = 行; G_ = 接头组(v['落']); w = max(map(len, G_.values())); o = Image.new('RGBA', (接宽 * w, 接高 * len(G_))); [o.paste(Image.fromarray(q), (接宽 * i, 接高 * j)) for j, r in enumerate(G_.values()) for i, q in enumerate(r)]; o.save(存 / f'接头_{n}.png')
            段 = {}
            for m, x0, x1 in (('西', 3030, 3358), ('东', 3422, v['到'] + 4)): Image.fromarray(细管(x0, x1)).save(存 / f'细管_{n}_{m}.png'); 段[m] = dict(图=f'细管_{n}_{m}.png', at=[x0, v['顶'] + 4 - 6])
            J['层'][n] = dict(小耳朵=f'小耳朵_{n}.png', 根在=[[x, v['顶'] + 6] for x in (3060, 3330)], 细管=段, 接头=dict(图=f'接头_{n}.png', at=[3358, v['顶'] + 4 - 12], 格=[接宽, 接高], 动作={k: [j, len(r)] for j, (k, r) in enumerate(G_.items())}))
        Q = 喷气(); o = Image.new('RGBA', (气宽 * 8, 气高)); [o.paste(Image.fromarray(q), (气宽 * i, 0)) for i, q in enumerate(Q)]; o.save(存 / '喷气.png'); J['喷气'] = dict(图='喷气.png', 格=[气宽, 气高], 几格=8, 源=list(气源), 用='puff 第 3 格起放一遍；源 对准 根 + (40,37)，上层 根 + (40,30)；朝左整张翻')
        (存 / '小耳朵.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); 样 = Image.new('RGB', (480, 1350)); 样.paste(L[8].crop((275, 135, 335, 210)).resize((480, 270), 0), (0, 1080)); [样.paste(L[i], (0, 270 * j)) for j, i in enumerate((8, 31, 60))]; 样.paste(L[31].crop((95, 125, 175, 185)).resize((480, 270), 0), (0, 810)); pal = 样.quantize(255, dither=0); G = [大(q, 2).quantize(palette=pal, dither=0) for q in L]; G[0].save(存 / '小耳朵_听_喷_捂.gif', save_all=True, append_images=G[1:], duration=100, loop=0, optimize=False, disposal=1); 上.save(存 / '上层_新主角核高矮.png'); (存 / '上层_四个样子.png').unlink(missing_ok=True)
