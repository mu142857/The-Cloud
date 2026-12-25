"""「跟着大缸走」要的几件（sand-things，做法见 docs/砂岩星球/做法_跟着大缸走.md）：带布棚的大缸、桌上的章、绳扣。scripts/jar_cart.gd 读。
  python3 -B 布棚大缸.py 看|交 底图夹      底图 = town_map.py 屏 6240 170 拍的 街_noon.png、街_evening.png
→ cloud_steam/art/newlook/cart/ 大缸.png（两行：上一行画在她后头，下一行画在她前头；九列：头七列棚子从正着到往西歪到底，后两列是街面半平、全平的时候）、大缸.json、绳扣.png（三格）、轮.png（八格，往西滚一圈），cloud_steam/art/items/stamp.png"""
from 动 import *; from 底 import _blur; from 余 import 染
件夹 = STEAM / 'art/newlook/cart'; 存 = CLOUD / 'art/sand_town/跟着大缸走'; CX, 地y, 坡, 列数 = 130, 200, 1 / 6, 7; 框 = (56, 104, 176, 212); 脚 = (CX - 框[0], 地y - 框[1]); 斜 = lambda x, p=坡: 地y - p * (x - CX)      # 街面往东高；p 小了就是平一点的地
棚顶, 半宽 = 地y - 92, 26
def 棚点(k, u, dy=0.):      # 棚子上的一点：u 从 -1（西）到 1，k = 歪了几成。脚在车板上，歪的时候往西倒、往下沉，西边沉得多
    return CX - 30 * k + 半宽 * u, 棚顶 + 6 * k * k - 5 * k * u + dy
轮x, 轮半 = (-17, 17), 6.5
轮在 = lambda p: [(d - 7, round(斜(CX + d, p) - 地y - 轮半) - 7) for d in 轮x]      # 两只轮子那一格的左上角，离脚多远
def 轮(i):
    """实心木轮，三块板拼的，外头箍一圈铁；一块板上钉着补丁铁片，看得出在转。i = 第几格，往西滚，逆时针"""
    s = 板(420); cx = cy = 100; t = -i * math.pi / 4; X, Y = s.X - cx, s.Y - cy; d = np.hypot(X, Y); u, v = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t)
    s.put(d < 轮半, 31 + .5 * (轮半 - d), 锈铁, -.02); s.put(d < 轮半 - 1.4, 33, 木, .04); s.tint((d < 轮半 - 1.4) & (np.abs(np.abs(u) - 2.1) < .5), -.15); s.put((d < 轮半 - 1.2) & (np.abs(u - .2) < 1.7) & (v < -2.3), 34, 白铁, .22); s.put(d < 1.6, 36, 锈铁, .10); return Image.fromarray(照(s, 边=.8)).crop((cx - 7, cy - 7, cx + 7, cy + 7))
def 后(k, p=坡):
    s = 板(411); 板y = lambda x: 斜(x, p) - 9
    m = (np.abs(s.X - (CX - 30 * k)) < 27 - 1.5 * np.sin(s.Y)) & (np.abs(s.Y - 斜(s.X, p) - 1.2) < 2.1); 影 = m      # 地上那一片影子，单独叠
    for u in (-1, 1): x0 = CX + 19 * u; x1, y1 = 棚点(k, .80 * u, 3); s.tube([(x0, 板y(x0) + 2), ((x0 + x1) / 2 + 1.2 * u, (板y(x0) + y1) / 2), (x1, y1)], 3.1, 2.5, 木, 4, .02, rough=.12); s.tube([(x0 - 2.4, 板y(x0) - 4), (x0 + 2.4, 板y(x0) - 5)], 2., None, 绳, 9, .06, twist=3)
    x0, y0 = 棚点(k, -.86, 9); x1, y1 = 棚点(k, .86, 9); s.tube([(x0, y0), (x1, y1)], 2., None, 木, 3, -.04)
    a, b = 棚点(k, .82, 6); s.tube([(a, b), ((a + CX + 27) / 2 + 3 * (1 - k), (b + 板y(CX + 27)) / 2 + 5 * (1 - k)), (CX + 27, 板y(CX + 27))], 1.4, None, 绳, 2, .08, twist=3)      # 东边拉着的绳：正着的时候松，歪过去就绷直
    s.pot(CX - 1, 地y - 58, [(0, 11.5), (3, 11), (7, 14.5), (17, 18.6), (25, 18.8), (36, 15.6), (47, 11.6)], 陶, 6, .02, lip=4, seed=3, bands=((9, -.09), (11.5, .07)), dark=True)
    s.tube([(CX - 19, 地y - 34), (CX - 8, 地y - 29.6), (CX + 6, 地y - 29.8), (CX + 17.4, 地y - 35)], 2., None, 绳, 26, .08, twist=3); s.tube([(CX - 19, 地y - 34), (CX - 22, 板y(CX - 22))], 1.6, None, 绳, 9, .06, twist=3); s.tube([(CX + 17.4, 地y - 35), (CX + 23, 板y(CX + 23))], 1.6, None, 绳, 9, .06, twist=3)
    s.plank(CX - 29, 板y(CX - 29), CX + 30, 板y(CX + 30), 4.4, 木, 27, .06); s.poly([(CX - 14, 板y(CX - 14) - 2), (CX - 4, 板y(CX - 4) - 2), (CX - 14, 板y(CX - 14) - 6)], 29, 木, .08)      # 车板，西边垫块木楔
    a = 照(s, 边=1.); o = np.zeros_like(a); o[影] = (62, 28, 26, 150); o = Image.fromarray(o); o.alpha_composite(Image.fromarray(a)); [o.alpha_composite(轮(0), (CX + x, 地y + y)) for x, y in 轮在(p)]; return np.asarray(o)
def 前(k):
    s = 板(412); U = np.linspace(-1, 1, 25); 沉 = lambda u: 3.2 * (1 - u * u); r = np.random.default_rng(8)
    上 = [棚点(k, u, 沉(u)) for u in U]; 下 = [棚点(k, u * 1.03, 沉(u) * .8 + 13 + (3.2 * abs(math.sin(u * 2.5 * math.pi))) + r.random() * .9) for u in U]
    m = s.poly(上 + 下[::-1], 30, 布米, .12); u = (s.X - CX + 30 * k) / 半宽; 顶y = np.interp(s.X, [p[0] for p in 上], [p[1] for p in 上]); v = s.Y - 顶y      # 一条短短的布檐，底下一兜一兜的
    s.Z[m] += (1.8 * np.sin(u * 5 * math.pi + .4) + np.clip(3 - v, 0, 3) * .8)[m]; s.tint(m & (np.mod(u * 2.5 + 3, 1) < .13), -.10); s.tint(m & (v > 9.6) & (v < 11.6), -.20); s.tint(m & (v < 2.4), .08)
    补 = m & (np.abs(u - .38) < .15) & (v > 3) & (v < 8.4); s.put(补, 34, 酒, .02)      # 一块补丁
    for t in (-.80, .80): x, y = 棚点(k, t, 沉(t)); s.tube([(x - 1.6, y - 1.6), (x + 1.8, y + 3)], 2.2, None, 绳, 38, .08, twist=3)
    x, y = 棚点(k, -.96, 9); s.tube([(x, y), (x + 3 * k - 1, y + 6), (x + 5 * k, y + 11)], 1.3, None, 绳, 28, .08, twist=3); return 照(s, 边=1.)
裁格 = lambda a: Image.fromarray(np.asarray(a)).crop(框)
板子 = {'.': None, 'o': (70, 40, 30), 'b': (128, 84, 50), 'B': (178, 124, 72), 'L': (236, 190, 126), 'r': (104, 38, 36), 'R': (150, 58, 46), 'g': (150, 112, 60), 'd': (64, 38, 30), 's': (110, 76, 46), 'S': (168, 124, 76), 'H': (222, 180, 118), 'k': (52, 30, 26)}
def 字图(t): L = t.strip('\n').split('\n'); w = max(map(len, L)); o = Image.new('RGBA', (w, len(L))); [o.putpixel((x, y), 板子[c] + (255,)) for y, l in enumerate(L) for x, c in enumerate(l) if 板子[c]]; return o
章 = '''
...LL...
..LBBb..
..BBbb..
...Bb...
...bo...
..LBbo..
.LBBBbo.
.BBBbbo.
.rRRRrr.
..rrrr..'''
扣 = ['''
..........HH....HH..........
.........H.sS..Ss.S.........
..........s..Ss..s..........
......HHHHHSSkkSSSHSSs......
.....Ss...........ssss......
....Ss................Ss....
...HSSHSSHSSSkSSsSSsSSsSs...
.kSs.ssssssssSsssssssss.Ssk.
kk....................s..skk
.k...................s...k..''', '''
............................
............................
.........HH.................
........H..S......HSs.......
.......S....Ss..HS..s.......
......Ss......kkS...s.......
.....HSSHSSs.SkkSs.s........
.kSSs.ssssSSSSssSSSs.SSs....
kk.........sss....sSSs.sSSkk
.k..........................''', '''
............................
............................
............................
............................
............................
............................
...................HSS......
.kSSs.....HHSs....S...s.....
kk..sSSSSS..ssSSSS....sSSskk
.k....sss.......s........sk.''']
def 件():
    L = [(裁格(后(i / (列数 - 1))), 裁格(前(i / (列数 - 1)))) for i in range(列数)] + [(裁格(后(0, p)), 裁格(前(0))) for p in (1 / 12, 0)]; w, h = L[0][0].size; o = Image.new('RGBA', (w * len(L), h * 2)); [(o.paste(a, (w * i, 0)), o.paste(b, (w * i, h))) for i, (a, b) in enumerate(L)]
    K = [字图(t) for t in 扣]; q = Image.new('RGBA', (28 * 3, 10)); [q.paste(z, (28 * i, 0)) for i, z in enumerate(K)]; return L, o, 字图(章), q, K
if __name__ == '__main__':
    做 = sys.argv[1]; 夹 = Path(sys.argv[2]); L, 图, 印, 绳图, K = 件(); w, h = L[0][0].size
    sys.path.insert(0, str(CLOUD / 'art/sand_town/主角/_design')); import hide_sim as HS
    def 路人(id, 动, i): J = json.load(open(STEAM / f'art/patrol/{id}/{id}.json')); return J
    地 = lambda x: round(360 - (x - 6400) * 坡)
    def 场(时, x, k, 人x, 朝=-1):
        a = Image.open(夹 / f'街_{时}.png').convert('RGBA'); f = (lambda q: q) if 时 == 'noon' else (lambda q: Image.fromarray(染(q))); 位 = (x - 6240 - 脚[0], 地(x) - 170 - 脚[1]); i = round(k * (列数 - 1)); a.alpha_composite(f(L[i][0]), 位)
        if 人x: g = 地(人x); t = HS.Hero(lambda X, Y: Y >= g, 人x, g - 1, 朝); [t.step(1 / 60) for _ in range(40)]; a.alpha_composite(f(Image.fromarray(np.asarray(t.paint(.1)))), (人x - 92 - 6240, g - 101 - 170))
        a.alpha_composite(f(L[i][1]), 位); return a.convert('RGB')
    if 做 == '看':
        o = Image.new('RGB', (1440, 1230), (120, 80, 64)); o.paste(场('noon', 6480, 0, 0).crop((140, 0, 380, 203)).resize((720, 609), 0), (0, 0)); o.paste(场('noon', 6480, 1, 6450).crop((140, 0, 380, 203)).resize((720, 609), 0), (720, 0)); o.paste(场('evening', 6480, 0, 6480).resize((720, 405), 0), (0, 615))
        q = 印.resize((80, 100), 0); o.paste(q, (760, 640), q)
        for i, z in enumerate(K): b = Image.new('RGBA', (28, 12)); b.alpha_composite(印, (10, 0)); b.alpha_composite(z, (0, 0)); b = b.resize((224, 96), 0); o.paste(b, (760 + 226 * i, 780), b)
        o.paste(场('noon', 6480, 0, 6480).convert('L').convert('RGB').resize((640, 360), 0), (740, 880)); o.save(试 / 'q.png')
    if 做 == '交':
        件夹.mkdir(parents=True, exist_ok=True); 存.mkdir(parents=True, exist_ok=True); 图.save(件夹 / '大缸.png'); 绳图.save(件夹 / '绳扣.png'); 轮图 = Image.new('RGBA', (14 * 8, 14)); [轮图.paste(轮(i), (14 * i, 0)) for i in range(8)]; 轮图.save(件夹 / '轮.png'); 印.save(STEAM / 'art/items/stamp.png')
        (件夹 / '大缸.json').write_text(json.dumps({'_说明': '布棚大缸.py 出的。上一行画在她后头（影子、缸、车、杆），下一行画在她前头（布檐）。头「歪几列」列 = 棚子从正着到往西歪到底；「平」= 街面半平、全平时用的列。轮.png 往西滚，一格走几像素写在「轮」里', '格': [w, h], '脚': list(脚), '歪几列': 列数, '平': [列数, 列数 + 1], '轮': {'格': [14, 14], '在': [list(q) for q in 轮在(坡)], '几格': 8, '一格走': round(2 * math.pi * 轮半 / 8, 2)}}, ensure_ascii=False, indent=1))
        F = [场('noon', x, k, p, d) for x, k, p, d in [(6500 - i * 5, 0, 6502 - i * 5, -1) for i in range(5)] + [(6480, min(i / 3, 1), 6480 - min(i, 4) * 7, -1) for i in range(12)] + [(6480, 1 - i / 4, 6452, -1) for i in range(5)]]; F = [q.crop((120, 0, 380, 203)).resize((780, 609), 0) for q in F]; F[0].save(存 / '动图.gif', save_all=True, append_images=F[1:], duration=110, loop=0); 场('evening', 6480, 0, 6480).resize((1440, 810), 0).save(存 / '傍晚一屏.png')
