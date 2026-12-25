"""路上最常见的那台警察：飞碟。和大秤一家：黑漆旧铁、压边的一圈、铆钉、厚玻璃灯眼。机身、底下一圈会转的叶子、眼、眼皮、断线分开出，灯心都对着同一个点。
  python3 -B 飞碟.py 看      → 草稿
  python3 -B 飞碟.py 交      → art/sand_town/飞碟/ 里的图、动图和 飞碟.json"""
from 动 import *; from 笔 import 土 as 沙土
存 = CLOUD / 'art/sand_town/飞碟'; CX, CY = 120, 150; 框 = (CX - 62, CY - 56, CX + 62, CY + 30)      # 灯心在图里 (62,56)
@lru_cache(None)
def 壳身(睁=.7, 相=0.):
    """不是一只扣着的碗：后脑勺高、前头低，像被人一锤一锤敲出来的。东边补过一块锈皮，西边一截排气管，顶上一根撞弯的天线。相 = 底下那圈叶子转到第几成。"""
    s = 板(61); X, Y = s.X - CX, s.Y - CY; Q = lambda L: [(CY + y, CX + x) for y, x in L]
    # 底下的斜肚子：先画，压在边圈后头。一圈斜叶子慢慢转
    b, u = 壳(s, Q([(-12, -41), (-7, -33), (-2, -23), (4, -16)]), Q([(-12, 41), (-7, 33), (-2, 23), (4, 16)]), CY - 12, CY + 4, 20, 2, t=-.02); a = np.arcsin(np.clip(u, -1, 1)); 叶 = np.mod((a + .05 * (Y + 4)) * 16 / (2 * math.pi) - 相, 1); 带 = b & (Y > -9) & (Y < 0); s.Z[带] += (2.4 * (叶 - .5))[带]; s.tint(带 & (叶 > .55), .13); s.tint(带 & (叶 > .80), .20); s.tint(带 & (叶 < .24), -.17); s.tint(b & (np.abs(Y + .4) < .7), .09)
    # 锅身
    m, u = 壳(s, Q([(-36, 2), (-34, -8), (-30, -16), (-25, -22), (-19, -25)]), Q([(-36, 11), (-34, 18), (-30, 24), (-25, 28), (-19, 30)]), CY - 36.6, CY - 17, 21, 6); a = np.arcsin(np.clip(u, -1, 1)); s.Z += np.where(m, 1.2 * s.nz(18, 12, 4) - .42 * np.clip(-20 - Y, 0, 99), 0); 环 = -27 + 2.4 * u ** 2; 下 = m & (Y > 环); s.Z[下] += 1.6; s.tint(m & (np.abs(Y - 环 + .3) < .7), -.14); s.tint(下 & (Y < 环 + 1.5), .09)
    for k in (-.62, .20, .86): 缝(s, m & ~下, (a - k) * 26)
    for k in (-1.0, -.35, .42, 1.05): 缝(s, 下, (a - k) * 28, 1.8)
    棱 = -30 + .55 * (-4 - X); 左面 = m & (X < -2); s.tint(左面 & (Y < 棱), .13); s.tint(左面 & (Y > 棱) & (Y < 棱 + 1.6), .10); s.tint(左面 & (Y > 棱 + 1.6), -.03)      # 和大秤一样：左半边一条斜着的明暗转折
    for k in range(3): q = 下 & (np.abs(X + 12) < 5) & (np.abs(Y + 23.4 - k * 2.2) < .9); s.tint(q, -.20); s.tint(shift(q, 0, 1, False) & 下, .12)      # 三道散热缝
    掉漆(s, m, .55, 2); 补丁(s, m, [(CX + 8, CY - 33), (CX + 21, CY - 31), (CX + 22, CY - 22), (CX + 9, CY - 23)], 锈铁, .02); [铆(s, CX + x, CY + y, t=.16) for x, y in ((10, -31), (15, -30.4), (19.6, -29.6), (20.4, -24), (11, -24.6))]; [锈水(s, m, CX + x, CY + y, l, x) for x, y, l in ((13, -22, 5), (-18, -22, 5))]
    [铆(s, CX + x, CY - 21.5 + .003 * x * x, t=.12, r=.9) for x in (-21, -4, 3, 26)]
    # 西边的排气管：从锅身里出来，拐一下贴着边圈，管口朝后
    s.tube([(CX - 20, CY - 26), (CX - 27, CY - 27), (CX - 33, CY - 24.5), (CX - 39, CY - 25)], 5.6, 5, 锈铁, 22, .04); s.tube([(CX - 37.5, CY - 25), (CX - 40.5, CY - 25)], 6.6, None, 漆, 25, .10); s.stone(CX - 41, CY - 25, 1.2, 2.3, 1, 黑洞, 30, 0, 2, 0); s.tube([(CX - 29, CY - 30.4), (CX - 28.6, CY - 21)], 1.8, None, 绳, 28, .10, twist=3)
    # 边圈：最宽的一道，飞过来先看见它。东头磕掉一口，西头卷了
    帽檐(s, CY - 21, CX - 48, CX + 48, 11, 24); 口 = ((X - 47) / 5) ** 2 + ((Y + 21) / 3.2) ** 2 < 1; s.cut(口 & (s.M == MATS_(漆))); 边 = (s.M == MATS_(漆)) & (Y > -22) & (Y < -9); 掉漆(s, 边, .42, 7); [s.tint(边 & (np.abs(X - x) < .7 + .5 * s.nz(3, 3, x + 90)) & (Y > -16), -.11) for x in (-31, 14, 37)]
    s.poly([(CX + 27, CY - 20.4), (CX + 39, CY - 19.6), (CX + 38.4, CY - 12), (CX + 27.4, CY - 12.4)], 42, 白铁, -.10); [铆(s, CX + x, CY + y, t=.18, r=.9) for x, y in ((28.6, -18.8), (37, -18.2), (37, -13.8), (28.8, -14.2))]      # 边上打的一块铁箍
    # 顶：舱盖、撞弯的天线、短桅
    s.stone(CX + 5, CY - 36.4, 7, 2.6, 2.4, 漆, 24, .12, 3, 0); s.tube([(CX - 9, CY - 33), (CX - 10, CY - 41), (CX - 8.4, CY - 46), (CX - 12, CY - 52)], 2.2, 1.6, 漆, 14, .12); s.stone(CX - 12.4, CY - 52.6, 2, 2, 2, 黄铜, 16, .16, 2, 0); s.tube([(CX - 13, CY - 41.6), (CX - 6.6, CY - 41)], 1.6, None, 漆, 17, .10); s.tube([(CX + 12, CY - 35), (CX + 13, CY - 40.5)], 3, None, 锈铁, 14, .06); s.stone(CX + 13, CY - 41, 2.6, 1.3, 2, 漆, 17, .14, 2, 0)
    # 眼座和眼皮
    眼座(s, CX, CY, 15.6, 40); d = np.hypot(X, Y); 皮 = -12.4 + 25 * (1 - 睁) * .92 + .12 * X; q = (d < 13) & (Y < 皮); s.put(q, 52 + 5 * np.sqrt(np.clip(1 - (d / 13) ** 2, 0, 1)), 漆, .04); s.put(q & (Y > 皮 - 1.8), 59, 漆, .13); q = (np.hypot(X / 18.4, (Y + 1) / 17) < 1) & (np.hypot(X / 18.4, (Y + 1) / 17) > .86) & (Y < -6); s.put(q, 62, 漆, .08); s.tint(shift(q, 0, 1, False) & ~q, -.12)
    积沙(s, .9); return s
def 眼片(看=(0, .9), 缩=1., 红=0.):
    """透亮的厚玻璃灯。红：快看见她了，光往红里走。"""
    e = 眼(看, cx=CX, cy=CY, r=11.2, 缩=缩, 比=.70); m = e[..., 3] > 0
    if 红: l = e[..., :3].astype(float); g = l.mean(-1, keepdims=True); c = np.clip(np.concatenate([g * 1.42 + 18, g * .56, g * .34], -1), 0, 255); e[m, :3] = (l * (1 - 红) + c * 红)[m]
    return e
def 断线(歪=0.):
    """拖着的两样：西边一截扯断的缆绳，头上散了；东边是从哪家驼队身上刮走的，红布条拴着一只陶铃。歪：被甩到后头几像素。"""
    s = 板(64); f = lambda k: 歪 * k ** 1.5; s.tube([(CX - 31, CY - 11), (CX - 31.6 + f(.4), CY - 3), (CX - 30.4 + f(.8), CY + 5), (CX - 31.6 + f(1.1), CY + 12)], 2, 1.6, 绳, 20, .04, twist=3); [s.tube([(CX - 31.6 + f(1.1), CY + 11.4), (CX - 31.6 + f(1.25) + d, CY + 15.6)], 1, .8, 绳, 20, .12) for d in (-2, 0, 1.8)]
    s.tube([(CX + 33, CY - 11), (CX + 33.6 + f(.35), CY - 5), (CX + 33 + f(.6), CY + 1)], 1.8, None, 绳, 20, .06, twist=3); x, y = CX + 33 + f(.7), CY + 1; s.pot(x, y, [(0, 1.4), (2, 2.8), (6, 3.8), (7.4, 4.4)], 陶, 22, .14, 1.4, dark=False); s.stone(x + .2, y + 8.4, 1.2, 1.4, 1, 黑洞, 21, .1, 2, 0); s.tube([(CX + 33, CY - 8), (CX + 36 + f(.3), CY - 4), (CX + 37 + f(.7), CY + 3)], 2.6, 1.6, 酒, 19, .14); return 照(s, 边=.7)
@lru_cache(None)
def 身图(睁=.7, 相=0., 歪=0):
    s = 壳身(睁, 相); g = 转(s, 歪, (CX, CY - 16), (0, 0)) if 歪 else 转(s); a = 照(g); e = np.zeros((H, W), bool); e = (np.hypot(s.X - CX, s.Y - CY) < 11.6) & (s.Z < 40); a[转图(np.stack([e * 255] * 4, -1).astype(np.uint8), 歪, (CX, CY - 16), (0, 0))[..., 3] > 0] = 0; return a
def 飞(睁=.7, 相=0., 歪=0, 看=(0, .9), 缩=1., 红=0., 甩=0., 晚=False):
    """整台，从后到前：断线 → 眼 → 身（眼窝是空的）。"""
    from 余 import 染
    色 = 染 if 晚 else np.array; return 叠大(色(转图(断线(甩), 歪, (CX, CY - 16), (0, 0))), 转图(眼片(看, 缩, 红), 歪, (CX, CY - 16), (0, 0)), 色(身图(睁, 相, 歪))).crop((左 + 框[0], 上 + 框[1], 左 + 框[2], 上 + 框[3]))
def 路(镜, 时段='afternoon', 存名='路'):
    f = 试 / f'{存名}_{镜[0]}_{时段}.png'; f.exists() or subprocess.run([sys.executable, '-B', 'tools/town_map.py', '屏', *map(str, 镜), str(f), '--newlook', '--时段', 时段], cwd=STEAM, check=True, stdout=subprocess.DEVNULL); return Image.open(f).convert('RGB')
歪们 = (-6, -4, -2, 0, 2, 4, 6); 睁们 = (1., .84, .7, .55, .4, .06)
def 眼皮图(睁, 歪):      # 盖在睁满的机身上头
    a, b = 身图(睁, 0., 歪), 身图(1., 0., 歪); m = (a != b).any(-1); o = a.copy(); o[~m] = 0; return o
def 光柱(o, x, y, 地y, 半=60, 强=1.):      # 给人看个大概，游戏里的灯归 drone_beam.gdshader
    a = np.array(o).astype(float); Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]] + .5; k = np.clip((Y - y) / (地y - y), 0, 1); w = 14 + (半 - 14) * np.minimum(k * 1.6, 1); m = (Y > y + 6) & (Y < 地y + 6) & (np.abs(X - x) < w); 芯 = .45 + .55 * (np.abs(X - x) < w * .55); a[m] += (np.array((88, 62, 24)) * (芯 * (.75 - .25 * k) * 强)[..., None])[m]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def 巡(t):
    """从东边飞来 → 刹住，机头一扬，慢慢沉下来 → 停在她头上眯着眼看这只罐子，瞳仁缩小，左右各瞟一下 → 没看出来，往西一歪走了。"""
    x = float(键(t, [(0, 5150), (.6, 5110), (2.6, 4930), (3.3, 4884), (3.9, 4870), (4.4, 4866), (6.8, 4866), (7.2, 4858), (7.6, 4836), (8.2, 4790), (10, 4610)])); 近 = 滑(缓(t, 2.2, 4.4)) * (1 - 滑(缓(t, 6.8, 8.6))); y = 272 - 14 + 26 * 近 + 2 * math.sin(t * 2.1) * (1 - .5 * 近); 歪 = float(键(t, [(0, -4), (2.4, -4), (3.0, 4), (3.5, 6), (4.2, 1), (4.6, -1), (5, 0), (6.7, 0), (7.0, 2), (7.3, -4), (7.8, -6), (9, -4), (10, -4)])); 歪 = 歪们[int(np.argmin([abs(歪 - q) for q in 歪们]))]
    睁 = 睁们[int(np.argmin([abs(float(键(t, [(0, .7), (3.6, .7), (4.4, .4), (5.4, .4), (5.5, .06), (5.6, .4), (6.7, .4), (7, .84), (7.6, .7), (10, .7)])) - q) for q in 睁们]))]; 看 = 键(t, [(0, (-.85, .5)), (1.6, (-.85, .5)), (1.8, (-.2, .95)), (2.6, (-.9, .6)), (4, (-.1, .95)), (4.7, (-.1, .95)), (4.85, (-.7, .8)), (5.2, (-.7, .8)), (5.8, (.7, .8)), (6.3, (.7, .8)), (6.5, (0, .95)), (7, (0, .95)), (7.3, (-.9, .4)), (10, (-.9, .4))]); 缩 = float(键(t, [(0, 1), (4, 1), (4.4, .5), (6.6, .5), (7, 1), (10, 1)])); 甩 = float(键(t, [(0, 7), (2.4, 7), (3.2, -2), (3.8, -6), (4.3, 3), (4.8, -2), (5.3, 1), (5.8, 0), (7.0, 0), (7.5, 6), (8.2, 10), (10, 7)]));
    for t0, 抖们 in ((3.3, ((1, -1), (-1, 1), (1, 0))), (8.7, ((0, -1), (1, 1)))):      # 急刹那一下抖三格；飞过陶铃，铃一响，抖两格
        k = int((t - t0 + 1e-6) / .05)
        if 0 <= k < len(抖们): x += 抖们[k][0]; y += 抖们[k][1]
    return x, y, 睁, (int(t * 10) % 4) / 4, 歪, 看, 缩, 甩
def 巡图(t, 镜=(4666, 190), 时段='afternoon'):
    x, y, 睁, 相, 歪, 看, 缩, 甩 = 巡(t); o = 路(镜, 时段); M = json.loads((STEAM / 'art/octo/octo.json').read_text()); A = M['anims']; 蜷 = A['curl']['frames']; f = A['idle']['frames'][int(t * 5) % 6] if t < 1.7 else 蜷[min(int((t - 1.7) * 10), len(蜷) - 1)]; q = Image.open(STEAM / 'art/octo/octo.png').convert('RGBA'); w, h = M['frame']; q = q.crop((f % M['cols'] * w, f // M['cols'] * h, f % M['cols'] * w + w, f // M['cols'] * h + h)); a = o.convert('RGBA'); c = Image.new('RGBA', a.size); c.paste(q, (4866 - 镜[0] - M['anchor'][0], 脚y - 镜[1] - M['anchor'][1])); a.alpha_composite(c)
    a = 光柱(a.convert('RGB'), round(x) - 镜[0], round(y) - 镜[1], 脚y - 镜[1]).convert('RGBA'); c = Image.new('RGBA', a.size); c.paste(飞(睁, 相, 歪, 看, 缩, 0, 甩, 时段 == 'evening'), (round(x) - 镜[0] + 框[0] - CX, round(y) - 镜[1] + 框[1] - CY)); a.alpha_composite(c); return a.convert('RGB')
脚y = 409
def 交():
    D = 存; D.mkdir(exist_ok=True); J = dict(_说明='飞碟.py 交 生成，别手改。每格 124×86，灯心在格里 (62,56)。先画断线，再画眼，再画机身（眼窝是空的），最后眼皮；眼自己发光，不乘时段颜色', 格=[124, 86], 灯心=[62, 56], 图={}); 剪_ = lambda q: Image.fromarray(q).crop((左 + 框[0], 上 + 框[1], 左 + 框[2], 上 + 框[3])) if q.shape[0] != H else Image.fromarray(q).crop(框)
    def 表(n, 行们, **k):
        o = Image.new('RGBA', (124 * max(map(len, 行们)), 86 * len(行们))); [o.paste(剪_(q), (124 * i, 86 * j)) for j, r in enumerate(行们) for i, q in enumerate(r)]; o.save(D / f'{n}.png'); J['图'][n] = k
    表('机身', [[身图(1., p / 4, w) for p in range(4)] for w in 歪们], 行='歪几度，负的 = 西头低：' + str(list(歪们)), 列='底下叶子转的 4 格，100 毫秒一格'); 表('眼皮', [[眼皮图(z, w) for z in 睁们[1:]] for w in 歪们], 行='同机身', 列='睁多少：' + str(list(睁们[1:])) + '，平常 .7，盯人 .4，眨 .06')
    看们 = [(x, y) for y in (.35, .65, .95) for x in (-.9, -.45, 0, .45, .9)]; 表('眼', [[眼片(g, c, r) for g in 看们] for r in (0, .5, 1.) for c in (1., .5)], 行='[红几成, 瞳仁] = ' + str([[r, c] for r in (0, .5, 1.) for c in (1., .5)]), 列='看哪儿 (x, y) = ' + str(看们)); 表('断线', [[断线(k) for k in range(-10, 11, 2)]], 列='甩到后头几像素：-10 到 10，每格 2'); (D / '飞碟.json').write_text(json.dumps(J, ensure_ascii=False, indent=1))
def 摆(镜, x, y, 时段='afternoon', **k):
    a = 路(镜, 时段, '摆')
    a = a.convert('RGBA'); c = Image.new('RGBA', a.size); c.paste(飞(晚=时段 == 'evening', **k), (x + 框[0] - CX, y + 框[1] - CY)); a.alpha_composite(c); return a.convert('RGB')
if __name__ == '__main__':
    c = sys.argv[1]
    if c == '看': o = Image.new('RGB', (2 * 964, 3 * 544)); [o.paste(大(巡图(t), 2), (i % 2 * 964, i // 2 * 544)) for i, t in enumerate((1.4, 3.3, 4.6, 5.9, 7.4, 8.4))]; o.save(试 / '巡.png')
    if c == '交':
        交(); L = [巡图(i / 20) for i in range(196)]; 出gif(L, 存 / '巡路_盯罐子.gif', 50)
        a, b = 巡图(4.7), 巡图(4.7, 时段='evening'); o = Image.new('RGB', (480 * 3, 270 * 3 * 2 + 280), (24, 18, 18)); o.paste(大(a, 3), (0, 0)); o.paste(大(b, 3), (0, 815)); g = a.convert('L').resize((120, 68), Image.BOX); o.paste(大(g, 4).convert('RGB').crop((0, 0, 480, 270)), (0, 1630)); o.paste(a, (485, 1630)); o.save(存 / '机身_赶集路_白天傍晚_去色.png')
        底 = Image.new('RGBA', (124, 86), (236, 196, 160, 255)); G = [飞(), 飞(.84, .5, 6, (-.9, .5), 1., 0, -5), 飞(.4, .25, 0, (.4, .9), .5), 飞(1., .25, -4, (0, .9), .5, 1., 4)]; o = Image.new('RGB', (124 * 12, 86 * 12)); 
        for i, q in enumerate(G): e = 底.copy(); e.alpha_composite(q); o.paste(大(e, 6).convert('RGB'), (744 * (i % 2), 516 * (i // 2)))
        o.save(存 / '机身_6倍.png')
    if c == '两屏':
        P = [((6700, 90), 200, 96), ((8270, -20), 230, 118)]; o = Image.new('RGB', (2 * 964, 2 * 544 + 272), (24, 18, 18))
        for j, (镜, x, y) in enumerate(P):
            for i, w in enumerate(('afternoon', 'evening')): a = 摆(镜, x, y, w, 看=(-.6, .8)); o.paste(大(a, 2), (964 * j, 544 * i)); o.paste(大(a.convert('L').resize((120, 68), Image.BOX), 4).convert('RGB').crop((0, 0, 480, 270)), (482 * (2 * j + i), 1088))
        o.save(存 / '机身_集市主街_鼓楼屋顶.png')
