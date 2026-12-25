"""停车棚（集市西头）里往后退的三辆牛车，顶替 棚架_停车棚.png 里那一整块平褐色：带席篷的、翘着车辕靠在柱子上的、装着陶罐的。
  python3 -B 车.py 看 | 交   → art/sand_town/停车棚/"""
from 动 import *
from 余 import 晚色
存 = CLOUD / 'art/sand_town/停车棚'; 棚图 = STEAM / 'art/jing/新/集/棚架_停车棚.png'; 平 = (118, 70, 58)
偏 = (130, -100)      # 板上的坐标 + 偏 = 棚图里的坐标；棚图左上角在镇上 (5447,300)
地 = lambda x: 208.9 - (x - 51) * .045
def 车轮(s, x, r, z, 转_=0., 辐=9, T=0.):
    """木圈一段一段拼的，外头箍铁，毂上糊着黑油。"""
    y = 地(x) - r; dx, dy = s.X - x, s.Y - y; d = np.hypot(dx, dy); a = np.arctan2(dy, dx) + 转_
    for i in range(辐): t = i * 2 * math.pi / 辐 - 转_; s.tube([(x + 2 * math.cos(t), y + 2 * math.sin(t)), (x + (r - 2) * math.cos(t), y + (r - 2) * math.sin(t))], 2.3, 1.7, 木, z, T + .02 - .06 * (i % 3 == 1))
    s.tint((d < r + 1.6) & (s.Z < z) & (s.M >= 0), -.09); 圈 = (d > r - 3.4) & (d < r + .4); s.put(圈, z + 3 + 1.4 * np.sqrt(np.clip(1 - ((d - r + 1.6) / 2) ** 2, 0, 1)), 木, T + .05); s.tint(圈 & (np.mod(a, math.pi / 3) < .09), -.16); s.put(圈 & (d > r - .8), z + 4.8, 白铁, T); s.tint(圈 & (dy > r * .55), -.05)
    s.put(d < 3.6, z + 4 + 1.5 * np.sqrt(np.clip(1 - (d / 3.6) ** 2, 0, 1)), 木, T + .04); s.put(d < 1.6, z + 7, 锈铁, T + .04)
def 席篷(s):
    """一：席子扎的篷，四道竹箍，前头那片掀起来搭在顶上，里头黑。补过一块酒红的布。"""
    x = 51; g = 地(x); 底_ = g - 19
    s.plank(24, 底_ + 5, 80, 底_ + 2.6, 5, 木, 6, .06); s.plank(26, 底_ + .4, 79, 底_ - 1.6, 4, 木, 7.4, .13); [s.plank(q, 底_ - 4, q, 底_ + 8, 2.6, 木, 9.6, .08) for q in (27.5, 45, 62, 77.5)]; s.plank(21, 底_ + 8.6, 72, 底_ + 7, 3, 木, 5, -.04); s.tube([(25, 底_ + 6), (14, 底_ + 13), (4, g - 2)], 2.8, 2.2, 木, 5, .02)
    X, Y = s.X, s.Y; 顶 = 底_ - 25 + 1.6 * np.cos((X - 50) / 7.3) + .0035 * (X - 52) ** 2; 左_, 右_ = 29 - .16 * (底_ - Y), 75 + .14 * (底_ - Y); m = (X > 左_) & (X < 右_) & (Y > 顶) & (Y < 底_ - .5 + 1.2 * np.sin(X * .8)); u = np.clip((Y - 顶) / 25, 0, 1); s.put(m, 10 + 11 * np.sqrt(np.clip(1 - (1 - u * 1.05) ** 2, 0, 1)), 席, .02 + .10 * (s.nz(7, 5, 3) - .5))
    s.tint(m & (np.mod(X + 2 * np.floor(Y / 3), 6) < 2.4) & (np.mod(Y, 3) < 2), -.055); s.tint(m & (u > .62), -.07); s.tint(m & (u < .16), .06)
    for q in (33, 45.5, 58, 70.5): b = m & (np.abs(X - q - (q - 52) * .012 * (底_ - Y)) < 1.0); s.put(b, s.Z + 1.4, 木, .07); s.tint(shift(b, 1, 0, False) & m & ~b, -.12)
    口 = m & (X > 70.5 + .14 * (底_ - Y) + 1.2) & (Y > 顶 + 5); s.cut(口); s.put(口, 3, 黑洞, .05)      # 右头开着口
    补 = s.poly([(47.5, 底_ - 17), (56, 底_ - 18.4), (57, 底_ - 8.6), (48.6, 底_ - 7.4)], 0, 酒) & m; s.put(补, 23.4, 酒, .12 + .06 * (s.nz(5, 4, 8) - .5)); [s.stone(a, 底_ - b, 1, 1, 1, 绳, 25, .16) for a, b in ((48.6, 16), (55.4, 17), (56, 9.6), (49.6, 8.6))]
    s.tube([(62, 底_ + 5), (63, 底_ + 11), (65.5, 底_ + 5.4)], 1.4, None, 绳, 12, .06); 车轮(s, x, 14.4, 12, .3, T=.10)
def 翘辕(s):
    """二：空板车往后坐，两根车辕冲天，靠在后头，轭还拴在上头晃着。"""
    x = 99; g = 地(x); a, b = np.array((85., g - 5)), np.array((111., g - 33)); n = (b - a) / np.hypot(*(b - a)); v = np.array((-n[1], n[0]))
    L = lambda t, q: tuple(a + n * t + v * q); s.tube([L(28, 2), L(46, 1.4), L(63, -1.4)], 3.2, 2.3, 木, 2, -.02); s.tube([L(28, -2), L(47, -3.6), L(66, -7)], 3.2, 2.3, 木, 4, .07)
    for k, t in enumerate(range(0, 38, 6)): s.tube([L(t + 1, -5.5), L(t + 1.6, 3.5)], 5.2, None, 木, 3 + .4 * (k % 2), .02 + .05 * (k % 3) - .03 * (k == 4))
    s.plank(*L(-3, 3.4), *L(39, 3), 3.6, 木, 9, .05); s.plank(*L(-2, -5.6), *L(38, -6), 2.6, 木, 9, .10); [s.plank(*L(t, -7.4), *L(t, 5), 2.2, 木, 11, .06) for t in (4, 20, 35)]
    p = L(60, -4); s.tube([(p[0] - 6, p[1] + 2), (p[0], p[1] + .4), (p[0] + 7, p[1] + 3)], 3.4, 2.8, 木, 9, .12); s.tube([p, (p[0] + 1.6, p[1] + 9), (p[0] + .4, p[1] + 15)], 1.6, None, 绳, 11, .08); s.stone(p[0] + .4, p[1] + 16.6, 2, 2.2, 2, 锈铁, 11, .08); 车轮(s, x, 13, 12, .05, 8, -.02)
def 罐车(s):
    """三：高栏的拉货车，塞着草，三只大小不一的陶罐，一只歪着。栏板掉了一根，拿绳子拦着。"""
    x = 138; g = 地(x); 底_ = g - 19
    def 罐_(cx, cy, rx, ry, 歪, T, z):
        c, d = math.cos(歪), math.sin(歪); dx, dy = s.X - cx, s.Y - cy; u, w = dx * c + dy * d, -dx * d + dy * c; q = np.hypot(u / (rx * (1 - .16 * np.clip(w / ry, 0, 1))), w / ry); m = q < 1; s.put(m, z + rx * .9 * np.sqrt(np.clip(1 - q ** 2, 0, 1)), 陶, T + .05 * (s.nz(8, 5, int(cx)) - .5)); s.tint(m & (np.abs(w + ry * .30) < .8), -.10); 颈 = (np.abs(u) < rx * .40) & (w < -ry * .82) & (w > -ry - 3); s.put(颈, z + rx * .8 - .10 * u * u, 陶, T + .02); 沿 = (np.abs(u) < rx * .56) & (w < -ry - 1.4) & (w > -ry - 4); s.put(沿, z + rx * .95 - .06 * u * u, 陶, T + .12); s.put((np.abs(u) < rx * .34) & (w < -ry - 3) & (w > -ry - 4.2), z + rx, 黑洞, .1)
    罐_(125.5, 底_ - 10, 8.6, 10.5, -.06, .06, 6); 罐_(151, 底_ - 7.6, 7, 8, .34, .10, 7); 罐_(139, 底_ - 10.5, 8, 12, .05, -.03, 3)
    X, Y = s.X, s.Y; 草 = (X > 117) & (X < 159) & (Y > 底_ - 7 + 2.4 * np.sin(X * .55) + 1.5 * np.sin(X * 1.7)) & (Y < 底_); s.put(草, 13, 席, .10 * (s.nz(3, 6, 4) - .5) + .02); s.tint(草 & (np.mod(X * 1.0 + Y * .5, 4) < 1.2), -.10)
    for k, y in enumerate((-2, -8.4)): s.plank(115, 底_ + y + .8, 161, 底_ + y - 1.2, 3.2, 木, 16.5, .10 - .05 * k)
    [s.plank(q, 底_ - h, q + .4, 底_ + 4, 2.6, 木, 19, .05 + .04 * (k % 2)) for k, (q, h) in enumerate(((116.6, 14), (125, 11), (134, 11.6), (151, 11), (159.6, 14.6)))]; s.tube([(134.6, 底_ - 9), (142, 底_ - 5.6), (151, 底_ - 9)], 1.5, None, 绳, 21, .12)
    s.plank(113, 底_ + 4.6, 163, 底_ + 2.4, 4.6, 木, 14, .04); s.plank(118, 底_ + 8.4, 158, 底_ + 7, 2.8, 木, 9, -.04); s.tube([(156, 底_ + 6), (156.6, 底_ + 10)], 1.4, None, 绳, 12, .06); s.stone(156.6, 底_ + 13.4, 2.8, 3.4, 3, 陶, 12, .10); s.stone(156.6, 底_ + 9.6, 1.5, 1.6, 2, 陶, 12, .10); 车轮(s, x, 14, 14, .12, 10, .10)
@lru_cache(None)
def 三辆():
    o = np.zeros((130, 170, 4), np.uint8)
    for f, k in ((翘辕, .46), (席篷, .30), (罐车, .30)):      # 往雾里退几成：二停在最里头
        s = 板(91); f(s); g = (s.M >= 0) & (s.Y > 地(s.X) + .6); s.cut(g); q = 照(s, 底=.08, 亮=.44, 天=.16, 面=.13, 边=.36); q = np.array(Image.fromarray(q).crop((0, 120, 170, 250))); q[..., :3] = np.clip((q[..., :3] * .84 + q[..., :3].mean(-1, keepdims=True) * np.array((1.12, .98, .90)) * .16) * (1.16 - k) + np.array((140, 90, 70)) * k, 0, 255); o = np.array(Image.alpha_composite(Image.fromarray(o), Image.fromarray(q)))
    return o
def 新棚():
    a = np.array(Image.open(棚图).convert('RGBA')); h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w]; 区 = (Y > 54) & (X > 150) & (X < 290); 柱_ = 区 & (a[..., 3] > 0) & (np.abs(a[..., :3].astype(int) - 平).sum(-1) > 6) & (((X >= 212) & (X <= 218)) | ((X >= 253) & (X <= 256))); 前 = a.copy(); 前[~(柱_ | ~区)] = 0; o = Image.new('RGBA', (w, h)); o.alpha_composite(Image.fromarray(三辆()).crop((0, 0, 170, 93)), (130, 20)); 单 = o.copy(); o.alpha_composite(Image.fromarray(前)); return o, 单
def 景(时段, 盖=None):
    """真画面：借 town_map.py 拼一屏，读到棚图的时候换成新的。"""
    f = 试 / f'车棚_{时段}.png'; 盖.save(试 / '新棚.png')
    跑码 = "import sys, runpy; from PIL import Image; _o = Image.open; N = sys.argv[1]; sys.argv = ['tools/town_map.py'] + sys.argv[2:]; sys.path.insert(0, 'tools')\ndef 开(p, *a, **k): return _o(N if str(p).endswith('棚架_停车棚.png') else p, *a, **k)\nImage.open = 开; runpy.run_path('tools/town_map.py', run_name='__main__')"
    subprocess.run([sys.executable, '-B', '-c', 跑码, str(试 / '新棚.png'), '屏', '5400', '170', str(f), '--newlook', '--时段', 时段], cwd=STEAM, check=True, stdout=subprocess.DEVNULL); return Image.open(f).convert('RGB')
if __name__ == '__main__':
    o, 单 = 新棚(); b = Image.new('RGBA', (170, 93), (222, 176, 140, 255)); b.alpha_composite(o.crop((130, 20, 300, 113))); b.resize((1700, 930), 0).convert('RGB').save(试 / '车.png')
    S = [景(t, o) for t in ('afternoon', 'evening')]; 旧 = Image.open(试 / '棚_afternoon.png').convert('RGB'); 裁_ = (120, 110, 360, 245); q = Image.new('RGB', (1448, 814 + 272 * 2), (24, 18, 18)); [q.paste(大(k.crop(裁_), 3), (724 * (i % 2), 408 * (i // 2))) for i, k in enumerate((S[0], S[1], 旧))]; q.paste(大(S[0].convert('L').resize((120, 68), Image.BOX), 6).convert('RGB').crop((0, 0, 720, 405)), (724, 408)); q.paste(S[0], (0, 820)); q.paste(S[1], (484, 820)); q.save(试 / '车景.png')
    if sys.argv[1] == '交': 存.mkdir(parents=True, exist_ok=True); o.save(存 / '棚架_停车棚.png'); 单.save(存 / '只有三辆车.png'); q.save(存 / '真画面_白天_傍晚_旧的_去色.png')
