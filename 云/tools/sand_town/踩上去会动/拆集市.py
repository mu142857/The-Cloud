"""集市里踩上去会动的：梯子、木廊木台、绳吊着的挂铺、棚顶。画好的几张里不要它们，另外画成零件，由 cloud_steam/scripts/hang.gd 画。
  python3 -B 拆集市.py 底     桥底下的木头层（land/集桥.py）在每架梯子、每个挂铺那一窄条重画一遍，不画它们（约一分钟；集桥.py 改了要重跑）
  python3 -B 拆集市.py        出 art/sand_town/踩上去会动/集市/：图.png、件.json、抠好的/（<块>_lower.png 和 棚架图。cloud_steam/tools/jishi_art.py 读它，没有才用原图）
坐标 = 集市.json 的世界坐标。集桥.py、集市_*.py 一个字不改，只在这儿把画梯子的函数换成空的再叫一遍。"""
import sys, json; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image; from scipy import ndimage as nd
H_ = Path(__file__).resolve().parent; sys.path[:0] = [str(H_), str(H_.parent / 'land')]
from 件具 import *
CLOUD_ = H_.parents[2]; 出 = CLOUD_ / 'art/sand_town/踩上去会动/集市'; LAND = CLOUD_ / 'art/sand_town/逆光/集市'; 件夹 = CLOUD_ / 'art/sand_town/沙漠房子/成品/集市'
J = json.loads((CLOUD_ / 'docs/砂岩星球/集市.json').read_text()); 块 = {b['id']: b['rect'] for b in J['blocks']}; X0, Y0, W, H = 7200, 168, 5600, 1640
读 = lambda p: np.array(Image.open(p).convert('RGBA'))
挂铺 = {'挂铺一': (8576, 8704, 952, (8580, 8700), ['摊_挂铺糖水', '摊_挂铺糖水_收', '糖水罐']), '挂铺二': (10330, 10490, 860, (10338, 10484), ['挂铺二的筐']), '挂铺三': (10600, 10728, 960, (10604, 10722), ['摊_挂铺鸟笼', '摊_挂铺鸟笼_收', '鸟笼架'])}
# 棚顶：名、图、走线、抄几行、多软（木梁 1，草棚布棚软一些，粗梁硬一些）
贴地 = {'鼓楼顶': [(9890, 9891, "56332a"), (9891, 9892, "422520"), (9892, 9893, "4b2b24"), (9893, 9894, "39201d"), (10027, 10028, "56332a"), (10028, 10030, "4b2b24"), (10030, 10031, "39201d"), (10037, 10042, "6d4335"), (10042, 10055, "7b4d3c"), (10055, 10056, "4e3029"), (10056, 10057, "56362c"), (10057, 10058, "613e32"), (10058, 10059, "765040"), (10059, 10066, "6d4335"), (10066, 10076, "7b4d3c"), (10076, 10079, "6d4335"), (10079, 10081, "613930"), (10081, 10091, "6d4335"), (10094, 10096, "6d4335")]}      # 箱子、棚柱、麻袋贴着板面的那一格：板子画在它们前头，把这一格印在板面上，跟着沉
棚顶 = [('停车棚', '棚架_停车棚', [(7420, 760), (7720, 760)], 18, 1.4), ('水铺檐', '棚架_水铺', [(7756, 734), (7890, 734)], 17, 1.4), ('牌坊梁', '牌坊', [(7928, 702), (8092, 702)], 8, .5), ('桥头棚', '棚架_桥头棚', [(8126, 728), (8262, 728)], 4, 1.2), ('皮货棚', '皮货棚', [(8300, 718), (8436, 714)], 6, 1.6),
        ('陶碗棚', '棚架_陶碗棚', [(8468, 704), (8624, 704)], 4, 1.2), ('条纹棚', '棚架_条纹棚', [(8842, 666), (8950, 666)], 4, 1.2), ('晾布架', '棚架_晾布架', [(9132, 656), (9242, 656)], 6, .8), ('横梁', '横梁', [(9272, 670), (9386, 670)], 4, .8), ('干果棚', '棚架_干果', [(9418, 672), (9530, 672)], 4, 1.2), ('草席棚', '棚架_草席', [(9556, 667), (9646, 667)], 15, 1.6),
        ('鼓楼西檐', '鼓楼', [(9846, 564), (9943, 564)], 4, .8), ('鼓楼东檐', '鼓楼', [(10074, 530), (10162, 530)], 4, .8), ('鼓楼顶', '鼓楼', [(9888, 372), (10106, 372)], 6, .5), ('花布棚', '棚架_花布棚', [(10126, 638), (10252, 638)], 4, 1.2), ('伞棚', '棚架_伞架', [(10376, 668), (10436, 668)], 4, 1.2), ('伞架', '棚架_伞架', [(10440, 642), (10488, 642)], 4, 1.), ('灯笼棚', '棚架_灯笼棚', [(10668, 644), (10784, 644)], 4, 1.2),
        ('望台', '望台', [(11012, 514), (11096, 514)], 5, .8), ('烤饼棚', '棚架_烤饼棚', [(11162, 668), (11252, 668)], 4, 1.2), ('帽子棚', '棚架_旧帽子棚', [(11282, 708), (11372, 708)], 4, 1.2), ('小板车棚', '棚架_小板车', [(11400, 746), (11492, 746)], 4, 1.2), ('仓棚', '棚架_仓棚', [(12060, 764), (12320, 764)], 15, 1.4), ('草垛', '草垛', [(12348, 798), (12430, 798)], 3, 1.), ('板车', '板车', [(12462, 832), (12530, 832)], 7, .8)]
遮 = CLOUD_ / 'art/sand_town/集市街上/遮挡三样'; 换图 = {'皮货棚': 遮 / '皮货棚_没拆横杆.png'}; 净图 = {'皮货棚': 遮 / '皮货棚.png'}        # 不照 件夹 里那张，照 sand-far 新画的：横杆从 换图 抄 6 行，剩下的用 净图（绳子断头清干净了的）；底下的皮子归 swing.py
def 出底():
    import 集桥 as K; 梯, 台, 记 = K.ladder, K.deck, dict(梯=[], 台=[]); 空 = lambda *a, **k: None
    def 画(x0, x1, 不要):
        K.ladder = (lambda B, x, a, b, s, **k: None if 不要 else 梯(B, x, a, b, s, **k)); K.deck = (lambda B, P, s, **k: None if 不要 and P[0][0] in [q[0] for q in 挂铺.values()] else 台(B, P, s, **k))
        A = K.Board(x0 - 60, K.Y0, x1 - x0 + 120, K.Y1 - K.Y0); K.woods(A); K.east(A); K.trim(A); return A.a[:, 60:-60]
    K.ladder = lambda B, x, a, b, s, **k: 记['梯'].append([x, a, b]); K.deck = lambda B, P, s, l=.37, over=3: 记['台'].append([[list(map(float, p)) for p in P], s, over])
    A = K.Board(8000, K.Y0, 40, 40); K.woods(A); K.east(A); 条 = [(x - 12, x + 12) for x, _, _ in 记['梯']] + [(v[0] - 4, v[1] + 4) for v in 挂铺.values()]; 条.sort(); 并 = []
    for a, b in 条:
        if 并 and a < 并[-1][1] + 130: 并[-1][1] = max(b, 并[-1][1])
        else: 并.append([a, b])
    存 = {}
    for a, b in 并: 有, 无 = 画(a, b, False), 画(a, b, True); 存[f'm{a}'] = (有 != 无).any(-1); 存[f'a{a}'] = 无; print(a, b, int(存[f'm{a}'].sum()), flush=True)
    for n, v in 挂铺.items():                                                             # 挂铺的板：单画一遍，不带梯子
        a, b = v[0] - 4, v[1] + 4; K.ladder = lambda *q, **k: None; 图 = []
        for 要 in (True, False):
            K.deck = lambda B, P, s, **k: 台(B, P, s, **k) if 要 or P[0][0] != v[0] else None; A = K.Board(a - 60, K.Y0, b - a + 120, K.Y1 - K.Y0); K.woods(A); K.east(A); K.trim(A); 图.append(A.a[:, 60:-60])
        d = (图[0] != 图[1]).any(-1) & (np.arange(len(图[0]))[:, None] + K.Y0 >= v[2]); 存['s' + n] = np.where(d[..., None], 图[0], 0).astype(np.uint8)
    (出 / '底').mkdir(parents=True, exist_ok=True); np.savez_compressed(出 / '底/lower.npz', **存); (出 / '底/单.json').write_text(json.dumps(记))
def 主():
    (出 / '抠好的').mkdir(parents=True, exist_ok=True); [f.unlink() for f in (出 / '抠好的').glob('*.png')]
    下 = np.zeros((H, W, 4), np.uint8)
    for b, (x, y, w, h) in 块.items():
        if (LAND / b / 'lower.png').exists(): 下[y - Y0:y - Y0 + h, x - X0:x - X0 + w] = 读(LAND / b / 'lower.png')
    原 = 下.copy(); 底 = np.load(出 / '底/lower.npz'); 单 = json.loads((出 / '底/单.json').read_text()); T = 图集(); 件 = []; 梯线 = {(p['points'][0][0], round(p['points'][0][1])): p['points'] for p in J['paths'] if p['kind'] == 'ladder'}
    for k in 底.files:
        if k[0] == 'm': x = int(k[1:]) - X0; m, a = 底[k], 底['a' + k[1:]]; q = 下[540 - Y0:540 - Y0 + len(m), x:x + m.shape[1]]; q[m] = a[m]
    def 架梯(名, x, y0, y1, 原色, i, 高, 宽):                                                  # 三种样子：街面棚架对着亮天，多用齐头的方梯和竹梯，绑绳的留给桥底和鼓楼
        样 = {8616: '', 8680: '竹', 9000: '齐', 9784: '', 9720: '竹', 9450: '齐', 10140: '齐', 10230: '', 10032: '竹', 10088: '', 10380: '竹', 10680: '齐', 10804: '', 12550: '齐', 9900: '', 7436: '竹', 7840: '齐', 8162: '齐', 8490: '竹', 8942: '齐', 9284: '竹', 9894: '', 9918: '齐', 10096: '齐', 10755: '竹', 11062: '齐', 12200: '竹'}[x]
        W_, R_ = 木色(原色, -.025); 件.append(N.做梯(名, x, y0, y1, '木', 31 + i, W_, R_, T, -1, 高=高, 宽=宽, 样=样))
    # ---- 桥底下的梯子
    用 = set()
    for i, (x, a, b) in enumerate(单['梯']):
        k = min((q for q in 梯线 if q[0] == x), key=lambda q: abs(q[1] - a)); 用.add(k); (_, y0), (_, y1) = 梯线[k]; m = np.zeros(下.shape[:2], bool); s = np.s_[a - Y0:b - Y0, x - 8 - X0:x + 9 - X0]; m[s] = (原[s] != 下[s]).any(-1) & (原[s][..., 3] > 0); 井 = x in (9450, 9900)
        架梯(f'梯{x}_{round(y0)}', x, round(y0), round(y1), 原[m][:, :3], i, 0 if 井 else 11, 6)
    # ---- 吊着的铺子：两根绳、一块板。绳头上的木楔留在桥墙上
    for i, (名, (x0, x1, y, 绳x, 跟)) in enumerate(挂铺.items()):
        m = np.zeros(下.shape[:2], bool); yy, xx = np.mgrid[0:H, 0:W]; xx += X0; yy += Y0; z = 原[..., 3] > 0; 顶 = {}
        for x in 绳x:
            c = np.nonzero(z[:, x - X0] & (yy[:, 0] > 680) & (yy[:, 0] < y))[0]; t = c.min() + Y0; 顶[x] = t + 7; m |= z & (np.abs(xx - x) <= 2) & (yy >= t + 7) & (yy < y)
        W_, R_ = 木色(原[m][:, :3], -.02); g = N.小图(x1 - x0, y - min(顶.values()) + 3); tt = min(顶.values()); r = np.random.RandomState(50 + i); 下[m] = 0
        f = 底['s' + 名]; fg, fat = 剪(f, f[..., 3] > 0, x0 - 4, 540); fg = np.pad(fg, ((0, 0), (5, 5), (0, 0))); fat[0] -= 5; 梁 = np.array([(58, 38, 32), (70, 47, 39), (84, 57, 46)])
        for j in range(5, len(fg)):                                                    # 板底下那根粗梁：原来和桥墙一个颜色，看不见；压深一档，下沿最暗
            q = fg[j, :, 3] > 0; fg[j, q, :3] = 梁[2 if j == 5 else 0 if j >= 8 else 1]
        def 股(b, x, t, k): b.点(x, t, R_[(2, 1, 1, 2)[k % 4]]); b.点(x + 1, t, R_[(2, 2, 1, 1)[k % 4]])          # 两股拧着的绳，两像素宽
        旧绳 = R_
        for n, x in enumerate(绳x):
            R_ = [tuple(rgb(lab(c) + np.array([.10, .004, .012]))) for c in 旧绳] if (i, n) == (1, 1) else 旧绳                                                   # 有一根是新换的，颜色浅一点
            for t in range(顶[x] - 1 - tt, y - tt): 股(g, x - x0, t, t)
            b = N.小图(8, 14)                                                          # 兜到梁底：贴着板边、梁面下来，在梁底打个结，留一截绳头
            for t in range(9): 股(b, 2, t, t + y - tt)
            for u, v, c in ((1, 8, 2), (2, 8, 3), (3, 8, 3), (4, 8, 1), (1, 9, 1), (2, 9, 2), (3, 9, 1), (4, 9, 0), (1, 10, 1), (0, 11, 1), (4, 10, 1), (4, 11, 2), (5, 12, 1)): b.点(u, v, R_[c])
            u, v = x - 2 - fat[0], y - fat[1]; need = v + 14 - len(fg)
            if need > 0: fg = np.pad(fg, ((0, need), (0, 0), (0, 0)))
            z = b.a[..., 3] > 0; fg[v:v + 14, u:u + 8][z] = b.a[z]
            头 = N.横木头(W_, R_, -1, r, ((1, 0), (2, 1), (0, 2))[i][n], 1 if n else -1); j, k = 顶[x] - 9 - Y0, x - 6 - X0; z = 头[..., 3] > 0; 下[j:j + 17, k:k + 15][z] = 头[z]                  # 上头：插进墙里的一截圆木，绳绕在上头
        件.append(dict(type='shed', name=名, x0=x0, x1=x1, y=y, top=int(tt), join=y, back=dict(cell=T.放(g.a[:y - tt]), at=[x0, int(tt)]), floor=dict(cell=T.放(fg), at=fat), riders=跟))
    x = 10106; c = np.nonzero((原[:, x - X0, 3] > 0) & (np.arange(H) + Y0 > 680) & (np.arange(H) + Y0 < 900))[0].min(); W_, R_ = 木色(原[c + 20:c + 80, x - X0, :3], -.02); b = 906 - Y0      # 下货台那根绳：照挂铺那样画，上头绕在圆木上，下头兜到梁底；圆木底下露出来的跟着台子坠
    下[c + 7:b, x - 2 - X0:x + 3 - X0] = 0; 前 = 下.copy()
    for t in range(c + 7, b + 9): 下[t, x - X0:x + 2 - X0] = [N.A(R_[(2, 1, 1, 2)[t % 4]]), N.A(R_[(2, 2, 1, 1)[t % 4]])]
    for u, v, k in ((-1, 8, 2), (0, 8, 3), (1, 8, 3), (2, 8, 1), (-1, 9, 1), (0, 9, 2), (1, 9, 1), (-1, 10, 1), (-2, 11, 1), (2, 10, 1), (2, 11, 2)): 下[b + v, x + u - X0] = N.A(R_[k])
    t, k = c + 15, x - 2 - X0; 绳剪 = 下[t:b + 13, k:k + 5].copy(); 绳剪[~((绳剪 != 前[t:b + 13, k:k + 5]).any(-1) & (绳剪[..., 3] > 0))] = 0; 下[t + 3:b + 13, k:k + 5] = 前[t + 3:b + 13, k:k + 5]; 坠 = dict(cell=T.放(绳剪), at=[x - 2, int(t + Y0)], x=x + .5)
    头 = N.横木头(W_, R_, -1, r, 0, 1); z = 头[..., 3] > 0; 下[c - 2:c + 15, x - 6 - X0:x + 9 - X0][z] = 头[z]
    # ---- 木廊木台：最上面那层板抄一份
    台名 = {8534: '剃头摊', 8490: '坡中台', 8730: '木廊一', 8784: '写信层', 9200: '墩台一', 9600: '台阶中台', 9760: '木廊二', 9700: '墩台二', 9996: '晒药台', 10100: '下货台', 10360: '木廊三', 10772: '木廊四', 11330: '缝补摊', 10816: '茶馆顶', 10756: '墩台四', 8852: '牲口棚顶'}
    for P, s, over in 单['台']:
        x0 = int(P[0][0])
        if x0 in [v[0] for v in 挂铺.values()]: continue
        r = np.random.default_rng(s); e = [P[0][0] - over]
        while e[-1] < P[-1][0] + over: e.append(e[-1] + r.uniform(9, 26))                # 板缝就是原画的板缝
        缝 = [int(x0)] + [round(q) for q in e if x0 + 8 < q < P[-1][0] - 8] + [int(P[-1][0])]
        件.append(抄台(台名[x0], 下, X0, Y0, P, 5, T, 板=[[a, b] for a, b in zip(缝, 缝[1:])]))
        if x0 == 10100: 件[-1]['cord'] = 坠
    for b, (x, y, w, h) in 块.items():
        a = 下[y - Y0:y - Y0 + h, x - X0:x - X0 + w]
        if (LAND / b / 'lower.png').exists(): Image.fromarray(a).save(出 / f'抠好的/{b}_lower.png', optimize=True)
    桥数 = len(件)
    # ---- 街面上的棚架：不带梯子重画，梯子另画；棚顶抄一份
    sys.path.insert(0, str(H_.parent / '沙漠房子')); av = sys.argv; sys.argv = ['x']; import 集市_尾 as 尾; sys.argv = av; 旧街 = 尾.旧街; 架 = {}; 位 = json.loads((件夹 / '件.json').read_text())
    家 = [m for m in list(sys.modules.values()) if getattr(m, '梯', None) is not None and '沙漠房子' in str(getattr(m, '__file__', ''))]; 真 = {m: m.梯 for m in 家}
    街梯 = {'棚架_停车棚': [7436], '棚架_水铺': [7840], '棚架_桥头棚': [8162], '棚架_陶碗棚': [8490], '棚架_条纹棚': [8942], '横梁': [9284], '鼓楼': [9894, 9918, 10096], '棚架_灯笼棚': [10755], '望台': [11062], '棚架_仓棚': [12200]}; i = 40
    for 名 in dict.fromkeys(list(街梯) + [q[1] for q in 棚顶]):
        a = 读(换图.get(名, 件夹 / f'{名}.png')); ax, ay = 位[名]['at']; 架[名] = [a.copy(), ax, ay]
        if 名 not in 街梯: continue
        p = 旧街.件[名]; 旧街.太阳(*p['日'])
        for m in 家: m.梯 = lambda *q, **k: None
        h = p['g'](); b, bx, by = (旧街.图(h, p['air'], p['rim']), h.x0, h.y0) if not isinstance(h, tuple) else (h[0], *h[1])
        for m in 家: m.梯 = 真[m]
        b = b[ay - by:ay - by + a.shape[0], ax - bx:ax - bx + a.shape[1]]; 架[名][0] = b.copy()
        for x in 街梯[名]:
            for k, v in 梯线.items():
                if k[0] != x or k in 用: continue
                用.add(k); (_, y0), (_, y1) = v; m = (a != b).any(-1) & (a[..., 3] > 0); m[:, :max(x - 7 - ax, 0)] = 0; m[:, x + 8 - ax:] = 0; m[:max(round(y0) - ay, 0)] = 0; m[round(y1) - ay:] = 0; 架梯(f'梯{x}_{round(y0)}', x, round(y0), round(y1), a[m][:, :3], i, (9, 7, 11)[i % 3], 5); i += 1
    for 名, 图, P, th, 软 in 棚顶:
        a, ax, ay = 架[图]
        for l, r, c in 贴地.get(名, ()): a[P[0][1] - ay, l - ax:r - ax] = [int(c[k:k + 2], 16) for k in (0, 2, 4)] + [255]
        件.append(抄台(名, a, ax, ay, P, th, T, 软))
    远 = [n for n in 架 if 位[n]['先后'] < 54]; 远名 = [q[0] for q in 棚顶 if q[1] in 远] + [f'梯{x}_' for n in 远 for x in 街梯.get(n, [])]              # 鼓楼、皮货棚、陶碗棚在崖和桥中间，它们的梯子和顶也得排在那儿
    sys.path.insert(0, str(H_.parent / '门')); from 井口画 import 收车辕; 架['板车'][0] = np.array(收车辕(Image.fromarray(架['板车'][0])))      # 镇外那辆板车的车辕放下来，让开菜窖口（sand-air）
    for 名, p in 净图.items():
        a = 读(p); 号, n = nd.label(a[..., 3] > 0, np.ones((3, 3))); a[np.isin(号, [k for k in range(1, n + 1) if (号 == k).sum() <= 4])] = 0; 架[名][0] = a          # 几格飘着的点不要
    for 名, (a, _, _) in 架.items(): Image.fromarray(a).save(出 / f'抠好的/{名}.png', optimize=True)
    for k, d in enumerate(件): d['layer'] = 'main' if k < 桥数 else 'cliff' if any(d['name'].startswith(q) for q in 远名) else 'front'      # 画在哪一层：桥（吊罐、翻板压在它前头）、崖和桥中间、棚架那一层
    # ---- 搁在板上、棚顶上的小物件（town.gd 管的）：[名字, 中间在哪]，跟着那儿的板子高低
    小夹 = CLOUD_ / 'art/sand_town/逆光/集市小件'; 小 = json.loads((小夹 / '件.json').read_text()); 摆 = [(n, 块[q['块']][0] + q['本地'][0], 块[q['块']][1] + q['本地'][1], 小夹 / f'{n}.png') for n, q in 小.items()] + [(n, *q['at'], 件夹 / f'{n}.png') for n, q in 位.items() if q['层'] == '小物件']
    sys.path.insert(0, str(CLOUD_.parent / 'cloud_steam/tools')); import fresh      # 写信屋、药铺、茶馆的地面就是木廊的板：屋里楼下的桌柜也跟着沉（楼上的地板画在屋里那张上，不沉）
    for b in fresh.blocks(True):
        for q in fresh.walk(b['id'], True)['props']:
            f = CLOUD_.parent / f"cloud_steam/art/newlook/areas/{b['id']}/props/{q.get('file', q['id'])}.png"
            if q.get('house') and b['id'] in 块 and f.exists(): 摆.append((q['id'], 块[b['id']][0] + q['at'][0], 块[b['id']][1] + q['at'][1], f))
    摆 += [(n, x, y, CLOUD_ / f'art/sand_town/沙漠房子/待审/屋顶/小物件/{n}.png') for n, x, y in (('车棚顶的铺盖', 7505, 743), ('牲口棚顶的补片', 8860, 1326), ('牲口棚顶接雨的盆', 8950, 1318))]      # sand-houses 画的，在 walk.json 里由 sand-build 加
    for n, x, y, f in 摆:
        l, _, r_, b = Image.open(f).convert('RGBA').getbbox(); 中 = x + (l + r_) / 2
        for d in 件:
            if d['type'] == 'deck' and d['x0'] <= 中 < d['x1'] and abs(y + b - np.interp(中, *zip(*d.get('line', [[d['x0'], d['y']], [d['x1'], d['y']]])))) <= (3 if r_ - l <= 80 else 8): d.setdefault('riders', []).append([n, 中]); break
    print('板上搁着的', {d['name']: [q[0] for q in d['riders']] for d in 件 if d['type'] == 'deck' and 'riders' in d})
    # ---- 搁在板上、挂在梁上的跨块大图（stream.gd 的 wides，sand_jing.json 里的）：[层名或者图名, 中间在哪]。脚踩在地上的（柱子、摆在地上的货）不在里头
    挂 = {'木廊一': ['织毯架', '面摊_火和气', '面摊_火和气_晚'], '伞棚': ['摊_伞_小', '伞棚的草席', '伞棚的伞捆'], '伞架': ['摊_伞_大', '收摊_伞架_动'], '桥头棚': ['摊_桥头早饭_布', '收摊_桥头棚', '棚顶_桥头'], '干果棚': ['摊_干果_布', '收摊_干果棚'], '陶碗棚': ['摊_陶碗_布'], '条纹棚': ['摊_卖罐子的_布'],
          '晾布架': ['摊_卖布的_动', '收摊_晾布架_动'], '花布棚': ['摊_花布_动', '棚顶_花布'], '灯笼棚': ['摊_灯笼_动', '摊_灯笼_点着_动', '棚顶_灯笼'], '烤饼棚': ['摊_烤饼_布'],
          '帽子棚': ['棚顶_旧帽子'], '鼓楼东檐': ['檐上_鼓楼东'], '鼓楼西檐': ['檐上_鼓楼西'], '晒药台': ['台上_晒药']}      # 棚顶_、檐上_、台上_ 开头的是 sand-land 画的（空棚顶.py）
    景 = json.loads((CLOUD_.parent / 'cloud_steam/data/maps/sand_jing.json').read_text())['wide']
    for d in 件:
        for n in 挂.get(d['name'], []) if d['type'] == 'deck' else []:
            w = [q for q in 景 if n in (q['layer'], Path(q['pic']).stem)]
            if not w: print('没有这张大图', n); continue
            l, r_ = min(q['at'][0] for q in w), max(q['at'][0] + q['size'][0] for q in w); 中 = next(q[1] for q in d['riders'] if q[0] == '摊_木廊里的面') if n.startswith('面摊_火') else min(max((l + r_) / 2 + 1960, d['x0']), d['x1'] - 1)      # 灶里的火跟摊子一起沉，不许差一格
            d.setdefault('hold', []).append([n, 中])
    print('跟着板子的大图', {d['name']: d['hold'] for d in 件 if 'hold' in d})
    for d in 件: d.update(layer='prop') if d['name'] == '梯9894_564' else None                # 鼓楼左边那架：靠在敲鼓家的墙角上，画在墙前头，不然左边那根给墙盖住
    件.sort(key=lambda d: ('deck', 'shed', 'lean').index(d['type']))                        # 梯子画在台子前头
    漏 = [k for k in 梯线 if k not in 用 and k[0] >= X0]; print('没换的梯子', 漏)
    图 = T.图(); Image.fromarray(图).save(出 / '图.png', optimize=True); (出 / '件.json').write_text(json.dumps(dict(_说明='tools/sand_town/踩上去会动/拆集市.py 出的，别手改。坐标 = 集市.json 的世界坐标；corner = 「槐树下」那块的左上角', corner=[1960, 460], layers=['cliff', 'main', 'front', 'prop'], things=件), ensure_ascii=False, separators=(',', ':'))); print('图', 图.shape[1::-1], len(件), '样，件.json', (出 / '件.json').stat().st_size // 1024, 'KB')
if __name__ == '__main__': 出底() if sys.argv[1:] == ['底'] else 主()
