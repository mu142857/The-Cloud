"""集市里踩上去会动的：梯子、木廊木台、绳吊着的挂铺、棚顶。画好的几张里不要它们，另外画成零件，由 cloud_steam/scripts/hang.gd 画。
  python3 -B 拆集市.py 底     桥底下的木头层（land/集桥.py）在每架梯子、每个挂铺那一窄条重画一遍，不画它们（约一分钟；集桥.py 改了要重跑）
  python3 -B 拆集市.py        出 art/sand_town/踩上去会动/集市/：图.png、件.json、抠好的/（<块>_lower.png 和 棚架图。cloud_steam/tools/jishi_art.py 读它，没有才用原图）
坐标 = 集市.json 的世界坐标。集桥.py、集市_*.py 一个字不改，只在这儿把画梯子的函数换成空的再叫一遍。"""
import sys, json; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image
H_ = Path(__file__).resolve().parent; sys.path[:0] = [str(H_), str(H_.parent / 'land')]
from 件具 import *
CLOUD_ = H_.parents[2]; 出 = CLOUD_ / 'art/sand_town/踩上去会动/集市'; LAND = CLOUD_ / 'art/sand_town/逆光/集市'; 件夹 = CLOUD_ / 'art/sand_town/沙漠房子/成品/集市'
J = json.loads((CLOUD_ / 'docs/砂岩星球/集市.json').read_text()); 块 = {b['id']: b['rect'] for b in J['blocks']}; X0, Y0, W, H = 7200, 168, 5600, 1640
读 = lambda p: np.array(Image.open(p).convert('RGBA'))
挂铺 = {'挂铺一': (8576, 8704, 952, (8580, 8700), []), '挂铺二': (10330, 10490, 860, (10338, 10484), []), '挂铺三': (10600, 10728, 960, (10604, 10722), [])}
# 棚顶：名、图、走线、抄几行、多软（木梁 1，草棚布棚软一些，粗梁硬一些）
棚顶 = [('停车棚', '棚架_停车棚', [(7420, 760), (7720, 760)], 18, 1.4), ('水铺檐', '棚架_水铺', [(7756, 734), (7890, 734)], 17, 1.4), ('牌坊梁', '牌坊', [(7928, 702), (8092, 702)], 8, .5), ('桥头棚', '棚架_桥头棚', [(8126, 728), (8262, 728)], 4, 1.2), ('皮货棚', '皮货棚', [(8300, 718), (8436, 714)], 14, 1.6),
        ('陶碗棚', '棚架_陶碗棚', [(8468, 704), (8624, 704)], 4, 1.2), ('条纹棚', '棚架_条纹棚', [(8842, 666), (8950, 666)], 4, 1.2), ('晾布架', '棚架_晾布架', [(9132, 656), (9242, 656)], 6, .8), ('横梁', '横梁', [(9272, 670), (9386, 670)], 4, .8), ('干果棚', '棚架_干果', [(9418, 672), (9530, 672)], 4, 1.2), ('草席棚', '棚架_草席', [(9556, 667), (9646, 667)], 15, 1.6),
        ('鼓楼西檐', '鼓楼', [(9846, 564), (9886, 564)], 4, .8), ('鼓楼东檐', '鼓楼', [(10112, 530), (10162, 530)], 4, .8), ('花布棚', '棚架_花布棚', [(10126, 638), (10252, 638)], 4, 1.2), ('伞棚', '棚架_伞架', [(10376, 668), (10436, 668)], 4, 1.2), ('伞架', '棚架_伞架', [(10440, 642), (10488, 642)], 4, 1.), ('灯笼棚', '棚架_灯笼棚', [(10668, 644), (10784, 644)], 4, 1.2),
        ('望台', '望台', [(11012, 514), (11096, 514)], 5, .8), ('烤饼棚', '棚架_烤饼棚', [(11162, 668), (11252, 668)], 4, 1.2), ('帽子棚', '棚架_旧帽子棚', [(11282, 708), (11372, 708)], 4, 1.2), ('小板车棚', '棚架_小板车', [(11400, 746), (11492, 746)], 4, 1.2), ('仓棚', '棚架_仓棚', [(12060, 764), (12320, 764)], 15, 1.4), ('草垛', '草垛', [(12348, 798), (12430, 798)], 3, 1.), ('板车', '板车', [(12462, 832), (12530, 832)], 7, .8)]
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
    def 架梯(名, x, y0, y1, 原色, i, 高, 宽): W_, R_ = 木色(原色); 件.append(N.做梯(名, x, y0, y1, '木', 31 + i, W_, R_, T, -1, 高=高, 宽=宽))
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
        P = np.zeros_like(原); 色 = 原[m][:, :3]; W_, R_ = 木色(色, -.02); g = N.小图(x1 - x0, y - min(顶.values()) + 3); tt = min(顶.values()); r = np.random.RandomState(50 + i)
        for x in 绳x:                                                                   # 绳子重画：两股拧着，下头绕过板边、打个结
            for t in range(顶[x] - 1 - tt, y - tt): k = t % 5; g.点(x - x0, t, R_[3 if k == 0 else 2 if k < 3 else 1]); g.点(x - x0 + 1, t, R_[2 if k in (3, 4) else 1])
            for t in range(4): [g.点(x - x0 + d, y - tt - 5 + t, R_[3 if t == 0 else 2 if (t + d) % 2 else 1]) for d in range(-1, 3)]
        下[m] = 0; f = 底['s' + 名]; fg, fat = 剪(f, f[..., 3] > 0, x0 - 4, 540)
        件.append(dict(type='shed', name=名, x0=x0, x1=x1, y=y, top=int(tt), join=y, back=dict(cell=T.放(g.a[:y - tt]), at=[x0, int(tt)]), floor=dict(cell=T.放(fg), at=fat), riders=跟))
    # ---- 木廊木台：最上面那层板抄一份
    台名 = {8534: '剃头摊', 8490: '坡中台', 8730: '木廊一', 8784: '写信层', 9200: '墩台一', 9600: '台阶中台', 9760: '木廊二', 9700: '墩台二', 9996: '晒药台', 10100: '下货台', 10360: '木廊三', 10772: '木廊四', 11330: '缝补摊', 10816: '茶馆顶', 10756: '墩台四', 8852: '牲口棚顶'}
    for P, s, over in 单['台']:
        x0 = int(P[0][0])
        if x0 in [v[0] for v in 挂铺.values()]: continue
        r = np.random.default_rng(s); e = [P[0][0] - over]
        while e[-1] < P[-1][0] + over: e.append(e[-1] + r.uniform(9, 26))                # 板缝就是原画的板缝
        缝 = [int(x0)] + [round(q) for q in e if x0 + 8 < q < P[-1][0] - 8] + [int(P[-1][0])]
        件.append(抄台(台名[x0], 下, X0, Y0, P, 5, T, 板=[[a, b] for a, b in zip(缝, 缝[1:])]))
    for b, (x, y, w, h) in 块.items():
        a = 下[y - Y0:y - Y0 + h, x - X0:x - X0 + w]
        if (LAND / b / 'lower.png').exists(): Image.fromarray(a).save(出 / f'抠好的/{b}_lower.png', optimize=True)
    # ---- 街面上的棚架：不带梯子重画，梯子另画；棚顶抄一份
    sys.path.insert(0, str(H_.parent / '沙漠房子')); av = sys.argv; sys.argv = ['x']; import 集市_尾 as 尾; sys.argv = av; 旧街 = 尾.旧街; 架 = {}; 位 = json.loads((件夹 / '件.json').read_text())
    家 = [m for m in list(sys.modules.values()) if getattr(m, '梯', None) is not None and '沙漠房子' in str(getattr(m, '__file__', ''))]; 真 = {m: m.梯 for m in 家}
    街梯 = {'棚架_停车棚': [7436], '棚架_水铺': [7840], '棚架_桥头棚': [8162], '棚架_陶碗棚': [8490], '棚架_条纹棚': [8942], '横梁': [9284], '鼓楼': [9894, 9918, 10096], '棚架_灯笼棚': [10755], '望台': [11062], '棚架_仓棚': [12200]}; i = 40
    for 名 in dict.fromkeys(list(街梯) + [q[1] for q in 棚顶]):
        a = 读(件夹 / f'{名}.png'); ax, ay = 位[名]['at']; 架[名] = [a.copy(), ax, ay]
        if 名 not in 街梯: continue
        p = 旧街.件[名]; 旧街.太阳(*p['日'])
        for m in 家: m.梯 = lambda *q, **k: None
        h = p['g'](); b, bx, by = (旧街.图(h, p['air'], p['rim']), h.x0, h.y0) if not isinstance(h, tuple) else (h[0], *h[1])
        for m in 家: m.梯 = 真[m]
        b = b[ay - by:ay - by + a.shape[0], ax - bx:ax - bx + a.shape[1]]; 架[名][0] = b.copy()
        for x in 街梯[名]:
            for k, v in 梯线.items():
                if k[0] != x or k in 用: continue
                用.add(k); (_, y0), (_, y1) = v; m = (a != b).any(-1) & (a[..., 3] > 0); m[:, :max(x - 7 - ax, 0)] = 0; m[:, x + 8 - ax:] = 0; m[:max(round(y0) - ay, 0)] = 0; m[round(y1) - ay:] = 0; 架梯(f'梯{x}_{round(y0)}', x, round(y0), round(y1), a[m][:, :3], i, 11, 5); i += 1
    for 名, 图, P, th, 软 in 棚顶: a, ax, ay = 架[图]; 件.append(抄台(名, a, ax, ay, P, th, T, 软))
    for 名, (a, _, _) in 架.items(): Image.fromarray(a).save(出 / f'抠好的/{名}.png', optimize=True)
    件.sort(key=lambda d: ('deck', 'shed', 'lean').index(d['type']))                        # 梯子画在台子前头
    漏 = [k for k in 梯线 if k not in 用 and k[0] >= X0]; print('没换的梯子', 漏)
    图 = T.图(); Image.fromarray(图).save(出 / '图.png', optimize=True); (出 / '件.json').write_text(json.dumps(dict(_说明='tools/sand_town/踩上去会动/拆集市.py 出的，别手改。坐标 = 集市.json 的世界坐标；corner = 「槐树下」那块的左上角', corner=[1960, 460], things=件), ensure_ascii=False, separators=(',', ':'))); print('图', 图.shape[1::-1], len(件), '样，件.json', (出 / '件.json').stat().st_size // 1024, 'KB')
if __name__ == '__main__': 出底() if sys.argv[1:] == ['底'] else 主()
