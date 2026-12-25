"""赶集路板桥东头：让飞碟缆绳吊着立起来的活板、撑它的横木、带轮子的杆、缆绳、砸下来的土、栽在沟里的残骸、更斜的机身。sand-police 要的。
  python3 -B 活板.py 看|交 → art/sand_town/拴飞碟/，改写 件.json（桥桩、布包、绳子那几样还是 拴飞碟.py 画的，铁栅作废，收在 旧稿/）
  拼图要先拍两张：town_map.py 屏 4640 210，中午和傍晚，存成 场_午.png、场_晚.png
板上的转轴在 (120,208)，就是镇坐标 (4846,411)。板子从侧面看：东面钉着一条条踏板，晒白了的旧木头，比杆亮，看得出是块板；往西倒平以后踏板正好朝上。"""
import 拴飞碟 as T; from 拴飞碟 import *; from 余 import 染; from 底 import _blur
轴 = (120, 208); 板格, 板脚 = (104, 104), (84, 84); 角们 = (0, -6, -48, -90, -86.2); 名们 = ['立着', '往西歪一点', '倒到一半', '落平', '西头弹起']; 长_, 系 = 76, 73      # 缆绳系在离转轴 73 的地方，就是梢头往下 3
剪板 = lambda a: Image.fromarray(np.asarray(a)).crop((左 + 轴[0] - 板脚[0], 上 + 轴[1] - 板脚[1], 左 + 轴[0] - 板脚[0] + 板格[0], 上 + 轴[1] - 板脚[1] + 板格[1]))
@lru_cache(None)
def 活板板():
    s = 板(401); x, y = 轴; s.plank(x - 1.4, y - 2, x - 1.4, y - 长_ + 1, 3.2, 木, 14, .04)      # 一根厚木梁
    for i in range(8): b = y - 5 - i * 9; s.plank(x + 1.9, b, x + 1.9 + (.5 if i == 5 else 0), b - 7.6, 3.2, 席, 17, (.20, .12, .26, .16, .08, .24, .14, .20)[i], grain=0.)      # 八块踏板，中间留缝，有一块翘着
    for v, w in ((长_ - 3, 5.4), (52, 3.4), (27, 3.4), (4, 5)): s.plank(x - 3.2, y - v, x + 3.6, y - v, w, 漆, 24, .06, grain=0.); 铆(s, x + .2, y - v, t=.22, r=.9)      # 包铁：两头和当中两道箍
    s.stone(x - 3.4, y - 系, 2.2, 2.2, 1.6, 黄铜, 27, .10, 2, 0); s.put(np.hypot(s.X - x + 3.4, s.Y - y + 系) < .8, 29, 黑洞); 掉漆(s, s.M == MATS_(漆), .5, 9); return s
def 轴座():      # 不跟着转的那两样：咬在桥头的铁座，和当中那根销子
    s = 板(402); x, y = 轴; q = (np.abs(s.X - x) < np.interp(s.Y, [y - 5, y - 1, y + 4], [3.2, 5.4, 8.4])) & (s.Y > y - 5) & (s.Y < y + 4); s.put(q, 30, 漆, .03); s.stone(x, y - 1, 2.4, 2.4, 1.6, 白铁, 33, .10, 2, 0); [铆(s, x + d, y + 2.2, t=.18, r=.9) for d in (-6, 6)]; return s
def 活板图(k): return 剪板(叠大(照(转(活板板(), 角们[k], 轴)), 照(转(轴座()))))
def 系点(k): p = 点((轴[0] - 3.4 * (k < 3), 轴[1] - 系), 角们[k], 轴, (0, 0)); return [round(p[0] - 轴[0] + 板脚[0]), round(p[1] - 轴[1] + 板脚[1])]
def 横木图(k):
    """抵着；给震得跳开，两头都离了地；滚到桥边的沙坡上躺着。"""
    P = (((-14, 0), (-3, -24)), ((-23, -7), (-13, -31)), ((-30, 13), (-5, 5)))[k]; (a, b), (c, d) = [(轴[0] + u, 轴[1] + v) for u, v in P]; s = 板(410); s.tube([(a, b), ((a + c) / 2 + .6, (b + d) / 2), (c, d)], 4.2, 3.6, 席, 26, .10, rough=.10); n = math.hypot(c - a, d - b); u, v = (c - a) / n, (d - b) / n
    for t, w in ((.07, 5), (.93, 4.6)): x, y = a + (c - a) * t, b + (d - b) * t; s.tube([(x - u * 1.6, y - v * 1.6), (x + u * 1.6, y + v * 1.6)], w, None, 漆, 29, .08)
    s.tube([(a + u * 12 - v * 2, b + v * 12 + u * 2), (a + u * 12 + v * 2, b + v * 12 - u * 2)], 1.8, None, 绳, 30, .10); return 剪板(照(转(s)))
杆格, 杆脚, 轮 = (56, 132), (32, 124), (-11, -105)      # 轮心从杆脚算：挂在杆顶往西伸的一只铁叉上，缆绳从东边下去，不蹭着杆
缆进, 缆出 = [杆脚[0] + 轮[0], 杆脚[1] + 轮[1] - 7], [杆脚[0] + 轮[0] + 6, 杆脚[1] + 轮[1] + 3]
def 杆图():
    s = 板(420); x, y = 脚; 杆_ = lambda P, w, z, m=漆, t=.04: s.tube([(x + a, y + b) for a, b in P], w, None, m, z, t)
    s.tube([(x + .6, y + 2), (x, y - 50), (x + .4, y - 108)], 7.6, 6, 木, 12, .02, rough=.08); s.cut(s.Y > y + 1); s.tint((np.abs(s.X - x + 1 - .6 * np.sin(s.Y * .1)) < .6) & (s.M == MATS_(木)) & (s.Y > y - 96) & (s.Y < y - 14), -.12); s.stone(x + .4, y - 108.6, 4, 2.2, 1.6, 漆, 17, .12, 2.4, 0)
    靴(s, x, 20); [s.plank(x - 4.4, y - v, x + 4.8, y - v + .4, 3, 漆, 20, .05, grain=0.) for v in (34, 82, 101)]; [铆(s, x, y - v, t=.2) for v in (34, 82, 101)]
    杆_([(2, -101), (-6, -103), (-11, -105)], 3.4, 22); 杆_([(1, -84), (-5, -92), (-9, -101)], 2.6, 19, 锈铁); X, Y = s.X - x - 轮[0], s.Y - y - 轮[1]; d = np.hypot(X, Y); a = np.arctan2(Y, X)      # 铁叉、斜撑
    s.put((d < 6.8) & (d > 4.4), 26, 锈铁, .05); s.put((d <= 4.4) & (np.abs(np.sin(a * 2 + .5)) * d < 1.2), 24, 锈铁, -.02); s.put(d < 2, 29, 白铁, .12)      # 轮子：一道圈、四根辐、当中的轴
    s.put((d < 7.9) & (d > 6.2) & (a > -1.75) & (a < .55), 28, 漆, -.06); 掉漆(s, s.M == MATS_(漆), .5, 12); 锈水(s, s.M >= 0, x + 2, y - 99, 9, 3); return Image.fromarray(齐2(照(转(s)))).crop((左 + x - 杆脚[0], 上 + y - 杆脚[1], 左 + x - 杆脚[0] + 杆格[0], 上 + y - 杆脚[1] + 杆格[1]))
def 缆绳段():      # 第 1、2 行是缆绳，0 和 3 空着；比拴布包的麻绳暗两档，隔一截亮一点
    a = np.zeros((4, 64, 4), np.uint8); r = np.asarray(R[id(漆)])
    for x in range(64): a[1, x] = (*r[(3, 3, 2, 3)[x % 4]].astype(int), 255); a[2, x] = (*r[(1, 0, 0, 1)[x % 4]].astype(int), 255)
    a[1, 9:12, :3] = r[5]; return Image.fromarray(a)
土格, 土脚, 土数 = (168, 76), (84, 68), 10
_r = np.random.default_rng(14); 团们 = []
for _k in range(44): _s = 1 if _k % 2 else -1; _低 = _k < 27; 团们.append(dict(s=_s, x=_s * _r.uniform(0, 26 if _低 else 20), 晚=_r.uniform(0, .05) if _低 else _r.uniform(0, .12), 远=_r.uniform(8, 50) if _低 else _r.uniform(2, 20), 高=_r.uniform(0, 4) if _低 else _r.uniform(14, 40), r=_r.uniform(4.5, 8.5) if _低 else _r.uniform(6, 11), 命=_r.uniform(.40, .72) if _低 else _r.uniform(.42, .85)))
def 扬土(k):
    """画法跟大秤倒下来那一片土一样（动.py 土），小一号：贴着地往两边滚，当中的往上翻，越老越鼓越淡，从里头破洞散掉。k 0～9，每格 0.08 秒。"""
    w, h = 土格; y, x = np.mgrid[0:h, 0:w] + .5; u = (k + .7) * .08; N = noise(w, h, 7, 5, 9) * .55 + noise(w, h, 3, 2, 10) * .45; f = np.full((h, w), -9.); g = np.zeros((h, w))
    for q in 团们:
        a = u - q['晚']
        if a <= 0: continue
        老 = a / q['命']; r = q['r'] * (.35 + .75 * (1 - math.exp(-a * 9))) + 2.5 * a; cx = 土脚[0] + q['x'] + q['s'] * q['远'] * (1 - math.exp(-a * 5.5)); cy = 土脚[1] - r * .45 - q['高'] * (1 - math.exp(-a * 5)); d = np.hypot((x - cx) / r, (y - cy) / (r * .78)); v = 1 - d - 1.25 * 老 ** 2.4 - (N - .5) * (.6 + 1.1 * 老); m = v > f; f = np.where(m, v, f); g = np.where(m, ((x - cx) * .45 - (y - cy)) / r * .6 + (土脚[1] - 9 - y) / 40, g)
    淡 = min(u / .8, 1); m = (f > 0) & (y < 土脚[1] + 1); 色 = np.array([(150, 92, 72), (180, 118, 90), (206, 146, 110), (228, 176, 134), (244, 206, 160)]) * (1 - .35 * 淡) + np.array([222, 170, 134]) * .35 * 淡; o = np.zeros((h, w, 4), np.uint8); o[m, :3] = 色[np.clip((g[m] * .85 + .95 + (N[m] - .5) * 1.1) * 2.1, 0, 4).astype(int)]; o[m, 3] = 255; return Image.fromarray(o)
def 拱土():      # 机头犁起来的沙：堆在机身东头脚前，底下不收边，慢慢散进坡里
    o = np.zeros((高, 宽, 4), np.uint8); r = np.random.default_rng(6)
    for x in range(104, 178):
        u = (x - 104) / 74; h = 9 * math.sin(math.pi * u ** 2.1) ** .9 * (.75 + .25 * math.sin(u * 13 + 2)) + 2 * (1 - u) + r.random(); g = 路y(x) - 1
        for y in range(int(g - h), int(g + 6)):
            d = y - (g - h); 底边 = y - g
            if 底边 > 0 and r.random() < 底边 / 6 + .1 * (u < .1): continue
            o[y + 上, x + 左] = (*((222, 178, 132) if d < 1.2 and (x // 5) % 4 and h > 3 else (196, 142, 102) if d < 3.5 + 2 * math.sin(x * .4) else (168, 110, 78) if d < 8 else (150, 94, 66)), 255)
    return Image.fromarray(o)
灯落 = (4790, 430); 骸放 = (灯落[0] - 96, 灯落[1] - 98)
def 桥挡(q):      # 栽在桥后头：桥面那一条（y 410～418）从图上抠掉，露出原来的桥
    a = np.array(q); y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]; X, Y = x + 骸放[0], y + 骸放[1]; a[(Y >= 410) & (Y <= np.interp(X, [4700, 4800, 4828], [418, 417, 412])) & (X < 4829)] = 0; return Image.fromarray(a)
斜们 = (10, 15, 20)
def 图们():
    return dict(活板=[活板图(k) for k in range(5)], 横木=[横木图(k) for k in range(3)], 杆=[杆图()], 缆绳=[缆绳段()], 扬土=[扬土(k) for k in range(土数)], 残骸_后=[桥挡(格(骸图()))], 残骸_前=[格(拱土())])
def 戏2(k, 时段, 人=None, 镜=(4640, 210)):
    """0 飞远了，缆绳绷直；1 飞近了，绳子耷拉；2 倒到一半；3 落平；4 弹起。"""
    a = Image.open(试 / {'noon': '场_午.png', 'evening': '场_晚.png'}[时段]).convert('RGBA'); 晚 = 时段 == 'evening'; f = (lambda q: Image.fromarray(染(q))) if 晚 else (lambda q: q); 贴 = lambda q, x, y: a.alpha_composite(q, (max(round(x - 镜[0]), 0), round(y - 镜[1])), (max(-round(x - 镜[0]), 0), 0)); 倒 = k >= 2; c = np.array(G['缆绳'][0])
    def 绳(p, q, 垂, 图=c, 粗=2):
        n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1])) + 4 * 垂); 平 = abs(q[0] - p[0]) >= abs(q[1] - p[1])
        for i in range(n + 1):
            u = i / n; x = round(p[0] + (q[0] - p[0]) * u) - 镜[0]; y = round(p[1] + (q[1] - p[1]) * u + 4 * 垂 * u * (1 - u)) - 镜[1]
            for j in range(粗): X, Y = (x, y - 1 + j) if 平 else (x - 1 + j, y); 0 <= X < 480 and 0 <= Y < 270 and a.putpixel((X, Y), tuple(int(v) for v in 图[j + 1, i % 64]))
    if 倒: 贴(f(G['残骸_后'][0]), *骸放)
    贴(f(G['杆'][0]), 4858 - 杆脚[0], 409 - 杆脚[1]); 贴(f(G['横木'][0 if not 倒 else 1 if k == 2 else 2]), 4846 - 板脚[0], 411 - 板脚[1]); 贴(f(G['活板'][k]), 4846 - 板脚[0], 411 - 板脚[1]); at = lambda p, 脚_, o: (o[0] - 脚_[0] + p[0], o[1] - 脚_[1] + p[1]); 梢 = at(系点(k), 板脚, (4846, 411)); 绳(at(缆出, 杆脚, (4858, 409)), 梢, 9 if 倒 else 3 * k); 入 = at(缆进, 杆脚, (4858, 409))
    if 倒: 绳((灯落[0] + 24, 灯落[1] - 26), 入, 20)
    else: 灯 = ((4690, 292), (4800, 300))[k]; q = 飞(.7, 0, (0, -4)[k], (.5, .9), 1., 0, 3, 晚); 绳((灯[0] + 38, 灯[1] - 8), 入, (1, 20)[k]); 贴(q, 灯[0] - 62, 灯[1] - 56)
    S0 = T.小图() if not hasattr(T, 'S_') else T.S_; T.S_ = S0; 贴(f(S0['桩'][2 if 倒 else 0]), 4764 - 24, 411 - 44); 贴(f(S0['包'][0]), 4728 - 32, 411 - 60)
    if 人: import hide_sim as HS; g = 408 if 人 < 4846 else round(409 - (人 - 4858) / 7); h = HS.Hero(lambda x, y: y >= g, 人, g - 1, 1); [h.step(1 / 60) for _ in range(40)]; 贴(f(Image.fromarray(np.asarray(h.paint(.1)))), 人 - 92, g - 101)
    if 倒: 贴(f(G['残骸_前'][0]), *骸放)
    if k in (2, 4): 贴(f(G['扬土'][2 if k == 2 else 5]), 4800 - 土脚[0], (436 if k == 2 else 411) - 土脚[1])
    return a.convert('RGB')
if __name__ == '__main__':
    sys.path.insert(0, str(CLOUD / 'art/sand_town/主角/_design')); G = 图们(); T.G = {}
    if sys.argv[1] == '看':
        o = Image.new('RGB', (1920, 1600), (236, 196, 160)); [o.paste(戏2(k, 'noon', p).crop((90, 70, 250, 260)).resize((640, 760), 0), (640 * i, 0)) for i, (k, p) in enumerate(((1, None), (2, None), (3, 4806)))]; x = 0
        for q in (*G['活板'][:2], G['活板'][3], G['横木'][0], G['横木'][2], G['杆'][0]): q = q.crop(q.getbbox()); q = q.resize((q.width * 4, q.height * 4), 0); o.paste(q, (x, 780), q); x += q.width + 20
        for i in range(土数): q = G['扬土'][i]; q = q.resize((q.width * 2, q.height * 2), 0); o.paste(q, (380 * (i % 5), 1260 + 170 * (i // 5)), q)
        o.save(试 / 'q.png')
    if sys.argv[1] == '交':
        旧 = 存 / '旧稿'; 旧.mkdir(exist_ok=True); [(存 / n).rename(旧 / n) for n in ('铁栅_后.png', '铁栅_前.png', '残骸_后.png', '残骸_前.png', '拼_三个时刻_左中午右傍晚.png', '拼_去色缩小和放大.png') if (存 / n).exists() and not (旧 / n).exists()]
        J = json.loads((存 / '件.json').read_text()); (旧 / '件_铁栅.json').exists() or (旧 / '件_铁栅.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); J.pop('铁栅', None); 排 = lambda L: (lambda o: ([o.paste(q, (q.width * i, 0)) for i, q in enumerate(L)], o)[1])(Image.new('RGBA', (L[0].width * len(L), L[0].height)))
        for n, L in G.items(): 排(L).save(存 / f'{n}.png')
        J['_说明'] = '拴飞碟.py 画桥桩、布包、绳子；其余 活板.py 交 生成。别手改。放、注里的坐标是镇坐标，别的点都是格子里的，左上角 (0,0)。傍晚照旧乘时段颜色'
        J['活板'] = dict(格=板格, 格们=名们, 脚=板脚, 缆绳系=[系点(k) for k in range(5)], 注='脚 = 转轴，对着 (4846,411)。落平以后板面 y 408'); J['横木'] = dict(格=板格, 格们=['抵着', '震得跳开', '躺在桥边'], 脚=板脚, 注='跟活板一样大的格子，脚也对着 (4846,411)')
        J['杆'] = dict(格=杆格, 脚=杆脚, 缆绳进=缆进, 缆绳出=缆出, 注='脚对着的点写在 tether.json 的 pole，现在是 (4868,408)。轮子挂在杆的西边，缆绳从轮顶进、东边下去，不蹭着杆'); J['缆绳'] = dict(大小=[64, 4], 行='第 1、2 行是缆绳，0 和 3 空着', 循环=64)
        J['扬土'] = dict(格=土格, 格数=土数, 每格秒=.08, 脚=土脚, 注='脚 = 落点，贴着地。飞碟栽下来放在 (4796,436)，板子落平放在 (4800,411)'); J['残骸'] = dict(格=[190, 130], 放=骸放, 灯心=[96, 98], 歪=骸歪, 注='桥面那一条已经从 残骸_后 上抠掉了，直接画在桥前头那一层也行。先画残骸，再画活板')
        for n, k, w in (('桥桩', 'x', 4764), ('布包', 'x', 4728)): J[n]['放'] = [w - J[n]['脚'][0], 411 - J[n]['脚'][1]]
        表 = lambda 行们: (lambda o: ([o.paste(Image.fromarray(q).crop((左 + 框[0], 上 + 框[1], 左 + 框[2], 上 + 框[3])), (124 * i, 86 * j)) for j, r in enumerate(行们) for i, q in enumerate(r)], o)[1])(Image.new('RGBA', (124 * len(行们[0]), 86 * len(行们))))
        a, b = 表([[身图(1., p / 4, w) for p in range(4)] for w in 斜们]), 表([[眼皮图(z, w) for z in 睁们[1:]] for w in 斜们]); a.save(存 / '机身_斜.png'); b.save(存 / '眼皮_斜.png'); J['机身_斜'] = dict(格=[124, 86], 灯心=[62, 56], 歪=list(斜们), 注='行 = 歪几度，东头低；列跟 机身.png、眼皮.png 一样。接在原来那两张底下就是第 8～10 行'); (存 / '件.json').write_text(json.dumps(J, ensure_ascii=False, indent=1))
        o = Image.new('RGB', (1920, 1620)); [o.paste(戏2(k, t, p).resize((960, 540), 0), (960 * (i % 2), 540 * (i // 2))) for i, (k, t, p) in enumerate(((0, 'noon', 4818), (1, 'noon', None), (2, 'noon', None), (4, 'noon', None), (3, 'noon', 4806), (3, 'evening', None)))]; o.save(存 / '拼_活板_六刻.png')
        o = Image.new('RGB', (1920, 1500), (236, 196, 160)); x = 0
        for q in (*G['活板'][:3], G['杆'][0]): q = q.crop(q.getbbox()); q = q.resize((q.width * 4, q.height * 4), 0); o.paste(q, (x, 10), q); x += q.width + 24
        for i, q in enumerate((G['活板'][3], *G['横木'])): q = q.crop(q.getbbox()); q = q.resize((q.width * 4, q.height * 4), 0); o.paste(q, (1000 + (i > 0) * (160 * (i - 1)), 10 + (i > 0) * 70), q)
        for i in range(土数): q = G['扬土'][i]; q = q.resize((q.width * 2, q.height * 2), 0); o.paste(q, (380 * (i % 5), 560 + 165 * (i // 5)), q)
        for i in range(3): q = Image.fromarray(np.asarray(a.crop((0, 86 * i, 124, 86 * i + 86)))); e = b.crop((124, 86 * i, 248, 86 * i + 86)); q.alpha_composite(e); q = q.resize((620, 430), 0); o.paste(q, (640 * i, 980), q)
        g = 戏2(0, 'noon').convert('L').resize((120, 68), Image.BOX).resize((480, 272), 0); o.paste(g.convert('RGB'), (1440, 200)); o.save(存 / '拼_活板_放大和去色.png')
