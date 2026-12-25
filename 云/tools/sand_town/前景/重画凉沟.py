"""凉沟近处的石头和大叶子重画（平色单子「近处的前景」2、3 两条）。
  python3 -B 重画凉沟.py 看 图.png [石|叶]     放大看，左原来右新画
  python3 -B 重画凉沟.py 出                    写到 art/sand_town/前景/重画/凉沟/{沟口,半腰,沟底}/，文件名、大小、左上角都和 art/sand_town/凉沟/ 里那几张一样，盖过去再跑 lianggou_make.py 就行
只读 凉沟/ 的原图，不改那边。石头：坎一、坎二、坎三、瀑布底 一共十五块，加 石头缝 右边和 10_前景远 左边那两截探进来的石壁；叶子：半腰那两丛（垂芋、鸟巢藤）、沟口的葫芦藤；沟口、半腰其余的叶子只把戳在半空的叶柄接回藤上（柄表）。"""
import sys, json, re; _A = sys.argv[1:]; sys.argv = ['x']
from 重画 import *
沟 = CLOUD / 'art/sand_town/凉沟'; 出处 = CLOUD / 'art/sand_town/前景/重画/凉沟'
_绿 = eval(re.search(r'^绿 = (.*)$', (CLOUD / 'tools/sand_town/凉沟/前景.py').read_text(), re.M)[1].split('      #')[0], dict(lch=lch))[1.6]; EDGE['沟'] = [np.array(lch(*_绿[k]), np.uint8) for k in (8, 7)]      # 沟里的亮边是绿的，和 凉沟/补前景.py 一样
石色 = ramp9([(.165, .026, 48), (.225, .033, 52), (.292, .041, 55), (.368, .048, 58), (.455, .053, 62)])
沟换 = {**渠罐换, id(石): 石色, id(土): ramp9([(.165, .030, 42), (.220, .038, 46), (.280, .046, 50), (.345, .053, 54), (.425, .058, 58)]), id(木): ramp9([(.165, .028, 48), (.225, .038, 50), (.292, .047, 53), (.365, .055, 57), (.450, .060, 62)]), id(叶): ramp9([(.175, .032, 120), (.230, .042, 120), (.292, .052, 118), (.362, .062, 115), (.448, .070, 110)])}

def 棱石(s, cx, 底y, rx, ry, seed, z, t=0., 斜=0., mat=石):
    """一块崩下来的石头：好些个平面切出来的，棱是真棱，不是圆的。底y 以下埋着。"""
    r = np.random.default_rng(seed); w, h = s.w, s.h; X = s.X + 5 * (noise(w, h, 13, 13, seed + 1) - .5) + 2.4 * (noise(w, h, 4, 4, seed + 2) - .5); Y = s.Y + 5 * (noise(w, h, 13, 11, seed + 3) - .5) + 2 * (noise(w, h, 4, 4, seed + 4) - .5)
    u, v = (X - cx) / rx + 斜 * (s.Y - 底y) / ry, (Y - 底y) / ry; H = []
    for k in range(9): a = -math.pi * (k + r.uniform(-.28, .28)) / 8; k_ = r.uniform(1.0, 2.2); H.append(k_ * (r.uniform(.86, 1.04) - (math.cos(a) * u + math.sin(a) * v)))
    for k in range(5): a = r.uniform(-math.pi, 0); q = r.uniform(.12, .42); H.append(r.uniform(.42, .62) - q * (math.cos(a) * u + math.sin(a) * v + .45))
    H = np.array(H); o = np.sort(H, 0); i = H.argmin(0); m = o[0] > 0; m = s.put(m, z + o[0] * min(rx, ry) * .80, mat, t); m &= np.abs(s.Z - z - o[0] * min(rx, ry) * .80) < 1e-6
    s.tint(m, np.array([r.uniform(-.065, .065) for _ in H])[i]); 棱 = m & (o[1] - o[0] < .030); s.tint(棱 & (noise(w, h, 13, 9, seed + 5) > .36), .11); s.tint(m & ~棱 & (o[1] - o[0] < .075) & (noise(w, h, 15, 11, seed + 6) > .5), -.06)
    层 = np.mod((s.Y + .22 * (s.X - cx) * (1 if seed % 2 else -1) + 6 * noise(w, h, 40, 16, seed + 7)) / 11, 1); s.tint(m & (层 < .11) & (noise(w, h, 19, 6, seed + 8) > .44), -.15); s.tint(m & (层 > .11) & (层 < .22) & (noise(w, h, 19, 6, seed + 8) > .50), .07)      # 岩层
    s.tint(m, .11 * (noise(w, h, 6, 4, seed + 9) - .5) + .09 * (noise(w, h, 17, 11, seed + 10) - .5)); 坑 = m & (noise(w, h, 4, 3, seed + 11) > .83); s.tint(坑, -.10); return m
def 石堆(w, h, seed, 朝=1):
    """脚前头的一堆：一块大的、一块靠着它的、几块碎的，缝里长草。画布 = 宽 w、露出来 h，底下切平（贴着屏幕底）。"""
    s = F(w, h, seed); r = np.random.default_rng(seed * 7); X, Y = s.X, s.Y; 式 = seed % 3; 大 = w * (.42, .57, .50)[式]
    def 到(cx, rx, 顶, sd, z, tt, 斜):                       # 顶正好到「顶」那一行：先试画一块量一量，再按比例拉高（画面里只露上头四十来行）
        ry = h - 顶 + 10.
        for _ in range(3): q = F(w, h, seed); 棱石(q, cx, h + 10, rx, ry, sd, 0, 0, 斜); y = np.flatnonzero((q.M >= 0).sum(1) > 3)[0]; ry *= (h + 10 - 顶) / (h + 10 - y)
        return 棱石(s, cx, h + 10, rx, ry, sd, z, tt, 斜)
    到(w - w * .19 if 式 != 1 else w * .19, w * .21, h * r.uniform(.24, .34), seed + 60, -14, -.05, .1)
    a = 到(大, w * (.36, .33, .30)[式], 3, seed, 0, .02, (.08, -.10, .05)[式])
    b = 到(w * (.79, .23, .22)[式], w * (.25, .27, .26)[式], h * r.uniform(.15, .24), seed + 20, 14, .0, (-.14, .12, .1)[式])
    if 式 == 2: 到(w * .77, w * .25, h * r.uniform(.24, .30), seed + 30, 10, .02, -.1)
    for k in range(4):                                      # 卡在肩膀窝里的小石头
        x = r.uniform(w * .2, w * .8); 列 = np.flatnonzero(s.M[:, int(x)] >= 0); y = (列[0] if len(列) else h) + r.uniform(6, 12); R_ = r.uniform(5, 9); y > h * .30 and 棱石(s, x, y, R_ * 1.4, R_ * 1.2, seed + 80 + k, 44 + k * 3, r.uniform(-.02, .06))
    if 式 != 1:                                             # 裂口：有的从肩上斜劈下来，有的横着错开一层，有的没有
        x0, d = 大 + r.uniform(-w * .14, w * .14), r.choice((-1, 1)); P = [(x0 + d * q * w * .16 + r.uniform(-4, 4), h * (.14 + .17 * q * 3)) for q in np.linspace(0, 1, 5)]; crack(s, a & (s.M >= 0), P, (1.5, .5), -.26); crack(s, a, [P[2], (P[2][0] - d * r.uniform(9, 20), P[2][1] + r.uniform(2, 9))], (1, .4), -.20)
    for k in range(15): x = r.uniform(w * .06, w * .95); R_ = r.uniform(2.5, 9) * (1 - .35 * abs(x / w - .5)); 棱石(s, x, h + 2 - r.uniform(0, 7), R_ * r.uniform(1.1, 1.7), R_ * r.uniform(.9, 1.4), seed + 40 + k, 26 + k, r.uniform(-.05, .09))
    高 = h - 2 - 7 * np.clip(1 - np.abs(X[0] / w - r.uniform(.35, .65)) * 2.1, 0, 1) - 5 * (line1(w, 23, seed + 70) - .4) - 3 * (line1(w, 7, seed + 72) - .5); s.put((Y > 高[None]) & (np.abs(X / w - .5) < .485), 38, 土, -.03 + .12 * (noise(w, h, 7, 4, seed + 71) - .5))
    for q in r.permutation(5)[:int(r.integers(2, 4))]: x = w * (.10 + .20 * q + r.uniform(-.05, .05)); l = r.uniform(11, 27); s.tuft(x, h + 1, int(r.integers(5, 11)), l, l * r.uniform(.5, .95), 2.3, 草, 72, r.uniform(-.25, .25), seeds=int(r.integers(1, 3)) if r.random() < .3 else 0)
    for q in range(3):                                      # 石头缝里长出来的干草，长在露得见的那一截
        x = w * (.20 + .27 * q + r.uniform(-.08, .08)); 列 = np.flatnonzero(s.M[:, int(x)] >= 0); y = (列[0] if len(列) else h) + r.uniform(2, 14); l = r.uniform(9, 17); y > 16 and s.tuft(x, y, int(r.integers(4, 8)), l, l * .8, 2.1, 草, 90, r.uniform(-.3, .3))
    return lit(s, (.52 * 朝, -.74, .46), 底=.25, 亮=.50, 沉=.10, 边=.95, 换=沟换, 缘='天')
def 石壁(形, seed, 右):
    """从画面旁边探进来的一截石壁。形 = 原来那块占的格子，轮廓就照它，里头画成一层压一层的岩。"""
    h, w = 形.shape; s = F(w, h, seed); X, Y = s.X, s.Y; d = np.cumsum(形 if 右 else 形[:, ::-1], 1); d = d if 右 else d[:, ::-1]; 层 = Y + .20 * X * (1 if 右 else -1) + 13 * (noise(w, h, 60, 34, seed) - .5) + 5 * (noise(w, h, 14, 12, seed + 1) - .5); k = np.floor(层 / 19); q = np.mod(层 / 19, 1); r = np.random.default_rng(seed).uniform(-1, 1, 400); kk = r[(k.astype(int) + 90) % 400]
    s.put(形, 16 * np.clip(d / 26, 0, 1) ** .6 + 4 * kk + 5 * np.sqrt(np.clip(1 - (q * 2 - 1) ** 4, 0, 1)), 石, -.03 + .06 * kk); s.tint(形 & (q < .13), -.17); s.tint(形 & (q > .13) & (q < .26) & (noise(w, h, 17, 7, seed + 2) > .42), .09)
    竖 = np.mod(X / 23 + 1.7 * kk + .4 * noise(w, h, 9, 14, seed + 3), 1); s.tint(形 & (竖 < .075) & (noise(w, h, 9, 26, seed + 4) > .46), -.15); s.tint(形, .12 * (noise(w, h, 7, 4, seed + 5) - .5) + .10 * (noise(w, h, 21, 13, seed + 6) - .5)); s.tint(形 & (noise(w, h, 4, 3, seed + 7) > .83), -.09)
    return lit(s, (.52, -.74, .46), 底=.24, 亮=.46, 沉=.05, 边=1.1, 换=沟换)

def 芋叶(s, x, y, a, ln, z, t=0., 透=0., 卷=0, seed=1, 洞=()):
    """一片芋叶：大心形，两只耳朵往后翘。主脉一条亮棱，侧脉弯着往边上走、快到边时连起来；脉和脉之间鼓着，边是波的。卷 = 哪半边（±1）的边翻过来露出浅色的背。洞 = 虫咬的 [(u, g, 多大)…]。"""
    r = math.radians(a); c, e = math.cos(r), math.sin(r); u = ((s.X - x) * c + (s.Y - y) * e) / ln; g = (-(s.X - x) * e + (s.Y - y) * c) / ln; 弯 = .10 * math.sin(seed * 1.7) + .05; g = g - 弯 * np.sin(np.clip(u, 0, 1.1) * 2.9); U = np.clip(u, 0, 1); A = np.abs(g)
    w = np.where(u > 0, .50 * (1 - U) ** 1.35 * (1 + 2.1 * U) + .012, .50 * np.sqrt(np.clip(1 - (u / .30) ** 2, 0, 1))) * (1 + .035 * np.sin(u * 21 + seed * 3) + .02 * np.sin(u * 47 + seed)); m = (A < w) & (u > -.30) & (u < 1.0) & (A > np.clip(-u, 0, 1) * .46)
    for p, q, R in 洞: m &= np.hypot((u - p) * .72, g - q) * (1 + .22 * np.sin(3 * np.arctan2(g - q, u - p) + seed)) > R * 1.15
    v = A / np.maximum(w, .02); f = np.where(u > 0, u - A * .62 - A * A * .55, 0); 脉 = np.mod(f / .128 + .35 * (g > 0) + .11 * seed, 1); 后 = np.abs(np.abs(np.degrees(np.arctan2(g, u - .02))) - 118); 亮边 = np.sign(g) == (1 if (e * .5 + c * .8) < 0 else -1)
    s.put(m, z + ln * .07 * (1 - v ** 2) + ln * .022 * np.abs(np.sin(np.pi * 脉)) * np.clip(v * 4, 0, 1) - ln * .05 * np.clip(-u, 0, 1), 叶, t + np.where(亮边, .11, -.07) + .10 * 透); n = m & (np.abs(s.Z - z) < ln * .2)
    px = 1 / ln; 侧 = n & (np.minimum(脉, 1 - 脉) * .128 < .72 * px * (1.25 - .5 * v)) & (v > .05) & (v < .90) & (f > .01) & (u < .93); s.tint(侧, -.14 if 透 else .13); s.tint(n & (np.abs(脉 - .13) < .05) & (v > .06) & (v < .8) & (u > .05), -.055)
    s.tint(n & (u < .10) & (后 < 2.4) & (v < .9), -.12 if 透 else .13); s.tint(n & (A < (1.5 - U) * px * 1.0) & (u > -.02), -.16 if 透 else .19); s.tint(n & (g < -1.2 * px) & (g > -3.0 * px) & (u > 0) & (u < .9), -.08)
    细 = n & (np.abs(np.mod(脉 * 3 + 5 * v + .6 * np.sin(u * 40), 1) - .5) < .09) & (noise(s.w, s.h, 7, 5, seed + 3) > .55); s.tint(细, -.05); s.tint(n & (v > .86) & (noise(s.w, s.h, 9, 9, seed + 5) > .55), -.08 if not 透 else .06)      # 小脉、焦边
    黄 = n & (np.hypot((u - .62) / .20, (g - .10 * (1 if seed % 2 else -1)) / .13) + .9 * (noise(s.w, s.h, 9, 9, seed + 9) - .5) < .62); s.tint(黄, .05)
    if 卷: k = n & (np.sign(g) == 卷) & (v > .74 - .10 * np.sin(u * 9 + seed)) & (u > .16) & (u < .80); s.put(k, s.Z + 1.8, 叶, t + .20); s.tint(k & (np.mod(脉, 1) < .16), -.08); s.tint(n & ~k & (np.sign(g) == 卷) & (v > .62 - .10 * np.sin(u * 9 + seed)) & (u > .16) & (u < .80), -.15)
    return n
def 缠(s, x, y): [s.tube([(x + d - 9, y - 7), (x + d + 3, y), (x + d - 5, y + 9)], 5, 4, 木, 34, .03 * (n % 2), .15) for n, d in enumerate((-8, 0, 8, 15))]
def 垂芋(w=330, h=290):
    s = F(w, h, 811, 44); s.tube([(58, -10), (100, -4), (140, 6), (180, 9), (221, 18), (262, 19), (300, 26)], 4, 7, 木, 6, .02, .2, twist=5); [缠(s, x, y) for x, y in ((66, -12), (136, 4), (238, 19))]; s.tube([(62, -12), (54, 4), (60, 18), (52, 30)], 3, 1.4, 木, 6, .04)
    s.tube([(130, 6), (116, 44), (120, 84)], 8, 5, 木, 5, .0, .2); s.tube([(202, 14), (216, 80), (204, 168)], 10, 5, 木, 5, .0, .2); s.tube([(272, 22), (256, 60), (264, 120)], 9, 5, 木, 5, .0, .2)
    for i, (x, y, a, l, z, 透, 卷, 洞) in enumerate(((270, 78, 100, 70, 8, .0, 0, ()), (206, 158, 80, 116, 14, .0, -1, ((.55, .13, .030), (.61, .19, .018))), (262, 118, 72, 100, 24, .7, 0, ()), (160, 76, 98, 112, 34, .0, 1, ()), (120, 66, 108, 84, 46, .7, 0, ((.40, -.20, .028),)), (194, 116, 122, 82, 56, .0, 0, ()), (222, 84, 66, 88, 66, .0, 1, ((.48, .16, .024),)))):
        芋叶(s, x, y, a, l, z, .04 * ((x // 9) % 3 - 1), 透, 卷, 5 + i, 洞)
    return lit(s, (-.45, -.80, .46), 底=.26, 亮=.48, 沉=.10, 边=1.1, 换=沟换, 缘='沟')
def 鸟巢藤(w=240, h=420):
    s = F(w, h, 821, 44); f = lambda y, d: 120 + 12 * math.sin(y / 62) + d * 9 * math.sin(y / 27 + 1); 缠(s, 120, 4)
    for d in (1, -1): s.tube([(f(y, d), y) for y in range(-14, h - 126, 12)], 11, 7, 木, 10 + 3 * d, .02 * d, .2)
    y0 = h - 142; x = f(y0, 0); u = np.clip((s.Y - y0) / 128, 0, 1); r = np.interp(u, [0, .10, .30, .55, .80, .94, 1], [5, 15, 32, 46, 48, 35, 14]) + 1.6 * np.sin(s.Y * .9 + s.X * .2); m = (s.Y >= y0) & (s.Y < y0 + 128) & (np.abs(s.X - x - 5 * u) < r); e = (s.X - x - 5 * u) / r
    s.put(m, 20 + 24 * np.sqrt(np.clip(1 - e * e, 0, 1)), 木, .08); a_, b_ = s.Y * .55 + s.X * .30 + 3 * np.sin(s.X * .16) + 3 * e * e, s.Y * .46 - s.X * .42 + 2.5 * np.sin(s.Y * .11); 上_ = np.mod(np.floor(a_ / 6) + np.floor(b_ / 7), 2) < 1; s.tint(m & (np.mod(a_, 6) < 1.5), -.15); s.tint(m & (np.mod(b_, 7) < 1.3), -.12); s.tint(m & 上_ & (np.mod(a_, 6) > 1.5) & (np.mod(a_, 6) < 3.2), .12); s.tint(m & ~上_ & (np.mod(b_, 7) > 1.3) & (np.mod(b_, 7) < 2.8), .09); s.tint(m, .10 * (noise(w, s.h, 9, 5, 91) - .5))
    g = (((s.X - x + 13) / 14) ** 2 + ((s.Y - y0 - 84) / 17) ** 2) + .25 * (noise(w, s.h, 4, 4, 92) - .5); s.tint(m & (g < 1), -.6); s.tint(m & (g >= 1) & (g < 1.6), .13); rng = np.random.default_rng(93)
    for n in range(26): q = rng.uniform(.12, .97); R = np.interp(q, [0, .10, .30, .55, .80, .94, 1], [5, 15, 32, 46, 48, 35, 14]); sd = 1 if n % 2 else -1; X0, Y0 = x + 5 * q + sd * R * .93, y0 + 128 * q; s.tube([(X0, Y0), (X0 + sd * rng.uniform(3, 7), Y0 + rng.uniform(1, 6))], 1.8, 1.1, 木, 22, rng.uniform(-.04, .10), e=.3)      # 炸出来的草茎
    for n in range(11): a = x - 27 + n * 5.6; s.tube([(a, y0 + 116), (a + (n % 3 - 1) * 4, y0 + 130 + (n * 5) % 11)], 2.2, 1.1, 木, 12, .04 * (n % 3))
    for i, (y, sd, l) in enumerate(((70, -1, 90), (112, 1, 86), (160, -1, 92), (210, 1, 84), (h - 176, -1, 78), (h - 156, 1, 66))): 芋叶(s, f(y, 0) + sd * 5, y, 90 - sd * 38, l, 30 + i * 9, .04 * ((y // 7) % 3 - 1), .7 if i in (1, 4) else 0, (0, 0, 1, 0, 0, -1)[i], 20 + i, (((.5, .14, .026),), (), (), ((.42, -.16, .03), (.50, -.20, .016)), (), ())[i])
    return lit(s, (.50, -.76, .44), 底=.26, 亮=.48, 沉=.08, 边=1.1, 换=沟换, 缘='沟')
def 葫芦(s, P, r, z, seed, t=0.):
    """一只还没老透的葫芦：青皮上一片片的浅花斑，肚子鼓、腰细，把儿是干的，底下一点花脐。"""
    x, y = P[-1]; s.tube(P, 3.4, 2.6, 叶, z - 3, -.02, twist=6); X, Y = s.X - x, s.Y - y; H = r * 3.1; u = np.clip(Y / H, 0, 1); R = r * np.interp(u, [0, .04, .10, .18, .28, .36, .43, .50, .58, .68, .80, .90, .96, 1], [.10, .22, .38, .50, .53, .49, .45, .55, .78, .95, 1.0, .86, .58, .10]); 歪 = r * .10 * np.sin(u * 3.2 + seed); e = (X - 歪) / np.maximum(R, .5); m = (Y > 0) & (Y < H) & (np.abs(e) < 1)
    s.put(m, z + R * np.sqrt(np.clip(1 - e * e, 0, 1)) * .8, 叶, t); m &= s.Z >= z; 经 = np.arcsin(np.clip(e, -1, 1)); 斑 = noise(s.w, s.h, 7, 6, seed + 1) * .6 + noise(s.w, s.h, 3, 3, seed + 2) * .4; s.tint(m & (斑 > .60), .10); s.tint(m & (斑 > .72), .07); s.tint(m & (斑 < .36), -.07); s.tint(m & (np.abs(np.mod(经 * 2.2 + .1 * np.sin(Y / 9), 1) - .5) < .07), -.05)
    s.tint(m & (u < .07), -.16); s.tint(m & (np.hypot(X - 歪 - r * .05, Y - H + 4) < 3.4), -.20); s.tint(m & (np.hypot((e + .35 * -1) / .16, (u - .68) / .10) < 1), .10)
def 葫芦藤(w=230, h=270):
    """崖边那根葫芦藤整丛重画：每片叶子都有柄，柄长在藤上；两只葫芦一大一小，藤梢打着卷。大概的位置和原来一样，绳子上只露几圈藤。"""
    s = F(w, h, 801, 44); s.tube([(26, 2), (110, 3), (228, -4)], 4, 9, 木, 10, .02, .22); [缠(s, x, 2) for x in (62, 150)]; A, B = [(58, 0), (46, 46), (62, 96), (50, 150), (60, 214), (52, 240)], [(146, 0), (150, 50), (134, 104), (146, 160), (138, 186)]
    s.tube(A, 6.5, 2, 木, 6, .0, .18); s.tube(B, 7.5, 2.4, 木, 6, .0, .18); La, Lb = spline(A), spline(B); 葫芦(s, [(50, 62), (76, 66), (90, 84), (91, 100)], 25, 20, 31, .02); 葫芦(s, [(136, 98), (126, 108), (123, 140), (125, 168)], 17, 14, 47, -.02)
    for n, (x, y, r, a) in enumerate(((34, 30, 21, 128), (74, 30, 19, 52), (30, 116, 22, 150), (78, 200, 19, 40), (32, 166, 20, 140), (64, 236, 15, 84), (116, 36, 23, 118), (172, 44, 27, 60), (112, 80, 19, 150), (176, 104, 25, 50), (160, 176, 21, 80), (200, 26, 23, 100), (206, 76, 20, 66))):
        L = La if x < 95 else Lb; k = np.argmin(np.hypot(L[:, 0] - x, L[:, 1] - (y - r * 1.1))); q = L[k, :2] if n != 11 else np.array((196., -1.)); mx, my = (q[0] + x) / 2, min(q[1], y) - 4; s.tube([tuple(q), (mx, my), (x, y)], 2.6, 1.7, 叶, 24 + n % 4 * 3, .06, flat=.5); vine(s, x, y, r * 1.12, a, 26 + n % 4 * 4, .03 * (n % 3 - 1), .7 if n == 3 else 0, n + 3)
    for x, y, k, l in ((54, 128, -1, 1.1), (142, 140, 1, 1.0), (52, 238, -1, .8)): s.tube([(x, y), (x + 6 * k, y + 7 * l), (x + 13 * k, y + 5 * l), (x + 14 * k, y - 2 * l), (x + 8 * k, y - 3 * l), (x + 8 * k, y + 2 * l)], 1.8, 1.2, 叶, 22, .10, e=.2)
    return lit(s, (.50, -.76, .44), 底=.26, 亮=.48, 沉=.08, 边=1.1, 换=沟换, 缘='沟')

# ---------------------------------------------------------------- 叶柄：原来是一根根直棍戳在半空，擦掉，弯着接回旁边的藤上（踩上去会动/线头.py 查出来的）
柄表 = {      # 图: [(框左上, 框宽高, 要擦的棍子尖, [叶柄 (从藤上哪点, 到叶心)…], [补的藤 (点…, 粗, 梢粗)])…]，坐标都是图里的格子
    '沟口/10_前景远': [((20, 660), (110, 60), ((67, 674), (76, 674), (100, 696)), (), ()),
                 ((850, 700), (120, 70), ((878, 725), (911, 723), (943, 729)), (((891, 731), (877, 738)), ((915, 733), (904, 742)), ((915, 730), (933, 743))), (((890, 726), (889, 717), (892, 711), (897, 713)), ((915, 727), (916, 718), (913, 711), (908, 714)))),
                 ((1455, 790), (130, 70), ((1479, 820), (1526, 817), (1564, 821)), (((1500, 824), (1481, 840)), ((1534, 816), (1518, 843)), ((1535, 812), (1549, 839))), ())],
    '沟口/12_前景近': [((1610, 790), (150, 80), ((1641, 831), (1691, 818), (1730, 836)), (((1661, 826), (1642, 850)), ((1663, 818), (1681, 846)), ((1710, 826), (1715, 855))), ()), ((850, 820), (120, 80), ((904, 861),), (((867, 850), (891, 877)),), ())],
    '半腰/10_前景远': [((80, 230), (50, 50), (), (((113, 256), (102, 266)),), ()), ((0, 580), (130, 90), ((40, 602), (57, 604), (76, 611), (105, 631)), (((18, 606), (26, 635)), ((44, 608), (54, 635)), ((68, 614), (79, 630)), ((98, 630), (108, 652))), (((-6, 616), (18, 606), (46, 608), (72, 615), (96, 628), (112, 640), (121, 655)),))]}
def 接柄(im, 表):
    from scipy import ndimage as N
    q = np.array(im); m = q[..., 3] > 0; 细 = m & ~N.binary_dilation(N.binary_opening(m, np.ones((4, 4)))); l, _ = N.label(细, np.ones((3, 3)))
    for (x0, y0), (w, h), 尖, 柄, 藤 in 表:
        for tx, ty in 尖:
            ks = set(np.unique(l[max(0, ty - 3):ty + 5, max(0, tx - 4):tx + 5])) - {0}; assert ks, (tx, ty)
            for k in ks: q[l == k] = 0
        if not 柄 and not 藤: continue
        s = F(w, h, x0 + 5); g = lambda p: (p[0] - x0 + .5, p[1] - y0 + .5)
        for P in 藤: s.tube([g(p) for p in P], 5 if len(P) > 5 else 3.6, 2.6, 木, 4, .02, .12)
        for a, b in 柄: a, b = g(a), g(b); d = 1 if b[0] > a[0] else -1; s.tube([a, (a[0] + (b[0] - a[0]) * .45, min(a[1], b[1]) + abs(b[1] - a[1]) * .10 - 2), (b[0] - d * .5, b[1] - 6), b], 2.6, 1.7, 叶, 8, .02, flat=.5, e=.4); s.stone(a[0], a[1], 2.4, 2.2, 2, 木, 9, .04, 2, 0)      # 柄根有个小节
        o = Image.fromarray(lit(s, (.4, -.8, .44), 底=.28, 亮=.46, 沉=0, 边=.8, 换=沟换, 缘='沟')); 背 = Image.new('RGBA', im.size); 背.paste(o, (x0, y0)); b = Image.fromarray(q); 藤在前 = np.array(背); 背.alpha_composite(b); q = np.array(背)
        for a, _b2 in 柄: X, Y = int(a[0]) - 2, int(a[1]) - 2; f = 藤在前[Y:Y + 6, X:X + 6]; n = f[..., 3] > 0; q[Y:Y + 6, X:X + 6][n] = f[n]      # 节压在藤前头
    return Image.fromarray(q)
叶丛 = {'沟口': (0, [(葫芦藤, (2180, 597), (372, 66))]), '半腰': (1040, [(垂芋, (1110, 1357), (230, -119)), (鸟巢藤, (1310, 1557), (290, -293))])}      # 和 凉沟/补前景.py 的「放」同一个位置
# 图, [(石头正中 x, 顶 y, 宽, 露出多高, 种子)]，照 凉沟/瀑布前景.py
石表 = {'10_前景远_瀑布底': [(96, 2858, 150, 90, 103), (444, 2862, 120, 90, 104), (494, 2850, 96, 90, 105), (786, 2858, 150, 90, 106), (1110, 2860, 130, 90, 107), (1352, 2850, 130, 90, 108)], '12_前景近_瀑布底': [(716, 2868, 190, 90, 109), (1660, 2856, 170, 90, 110)],
      '10_前景远_坎三': [(540, 2722, 160, 80, 112)], '12_前景近_坎三': [(1130, 2716, 200, 90, 116)], '10_前景远_坎二': [(850, 2592, 170, 80, 113), (912, 2578, 90, 90, 117)], '12_前景近_坎二': [(1660, 2590, 210, 90, 118)], '10_前景远_坎一': [(1220, 2462, 150, 80, 114), (1760, 2464, 130, 80, 120)], '12_前景近_坎一': [(1740, 2456, 180, 90, 119)]}
def 摆石():
    左上 = {q['名']: q['左上'] for q in json.loads((沟 / '沟底/层.json').read_text())['从后往前'] if '左上' in q and '名' in q}
    for n, T in 石表.items():
        旧 = Image.open(沟 / f'沟底/{n}.png').convert('RGBA'); 新 = Image.new('RGBA', 旧.size); x0, y0 = 左上[n]
        for i, (x, y, w, h, sd) in enumerate(T): a = Image.fromarray(石堆(w, h + 1, sd, 1)); 新.alpha_composite(a.crop((0, 0, w, h + 1)), (max(0, x - w // 2 - x0), y - y0 if y - y0 + h + 1 <= 旧.height else 旧.height - h - 1))
        yield f'沟底/{n}.png', 旧, 新
    for n, 右, 块 in (('10_前景远_石头缝', True, None), ('10_前景远', False, (0, 441, 102, 676))):
        旧 = Image.open(沟 / f'沟底/{n}.png').convert('RGBA'); 新 = 旧.copy(); b = 块 or (0, 0, *旧.size); q = np.array(旧.crop(b)); 新.paste(Image.fromarray(石壁(q[..., 3] > 0, 101 if 右 else 102, 右)), b[:2]); yield f'沟底/{n}.png', 旧, 新
def 摆叶():
    for d, (底, 丛) in 叶丛.items():
        旧 = Image.open(沟 / d / '12_前景近.png').convert('RGBA'); 新 = Image.open(沟 / '补前_原图' / d / '12_前景近.png').convert('RGBA'); 新 = 接柄(新, 柄表.get(f'{d}/12_前景近', ()))
        for f, (cx, cy), (x, y) in 丛:
            a = Image.fromarray(f()); X, Y = x + round(1.6 * (cx - 1000)) + 60, y + cy - 底; 新.alpha_composite(a.crop((max(0, -X), max(0, -Y), *a.size)), (max(0, X), max(0, Y)))
        yield f'{d}/12_前景近.png', 旧, 新
        旧 = Image.open(沟 / d / '10_前景远.png').convert('RGBA'); yield f'{d}/10_前景远.png', 旧, 接柄(旧, 柄表[f'{d}/10_前景远'])
if __name__ == '__main__':
    做 = [摆石, 摆叶] if '石' not in _A and '叶' not in _A else [摆石] if '石' in _A else [摆叶]; R = [r for f in 做 for r in f()]
    if _A[0] == '出':
        for n, 旧, 新 in R: assert 旧.size == 新.size; p = 出处 / n; p.parent.mkdir(parents=True, exist_ok=True); 新.save(p, optimize=True)
        sys.exit(print('写好了', len(R), '张'))
    I = []
    for n, 旧, 新 in R:
        k = 2 if '半腰' in n else 3; b = Image.new('RGBA', 旧.size); b.alpha_composite(旧); b.alpha_composite(新); b = b.getbbox()
        if 'n' and n.endswith('10_前景远.png'): b = (0, 430, 110, 690)
        if '瀑布底' in n: b = (b[0], b[1], b[0] + 540, b[3])
        for a in (旧, 新): a = a.crop(b); I.append(a.resize((a.width * k, a.height * k), 0))
    W = Image.new('RGB', (max(I[i].width + I[i + 1].width + 12 for i in range(0, len(I), 2)), sum(max(I[i].height, I[i + 1].height) + 12 for i in range(0, len(I), 2))), (222, 186, 160)); y = 0
    for i in range(0, len(I), 2): W.paste(I[i], (0, y), I[i]); W.paste(I[i + 1], (I[i].width + 12, y), I[i + 1]); y += max(I[i].height, I[i + 1].height) + 12
    W.save(_A[1]); print(W.size)
