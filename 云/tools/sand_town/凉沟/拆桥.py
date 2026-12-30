"""凉沟里踩上去会动的东西：吊桥、梯子、木板台、吊床。画好的几层里不要它们，另外画成零件，由 云/planets/scripts/hang.gd 画。
  python3 -B 拆桥.py 底      先跑一次：四块重画一遍，梯子、绳桥、辣椒、吊床不画，存到 踩上去会动/底/（四十来秒；别的画改了要重跑）
  python3 -B 拆桥.py         出 踩上去会动/图.png（零件）、件.json（位置）、抠好的/（不带它们的几层，云/planets/tools/lianggou_make.py 读它）
桥板、绳、梯子、码头板面在 板.py 里画，每一座、每一架都不一样。别的木台不重画，只把最上面那层板抄一份出来让它沉。"""
import sys; sys.dont_write_bytecode = True
import json, numpy as np; from PIL import Image
import 半腰 as B, 件 as J, 丁九 as D, 板 as N, 沟口 as G
from 件 import 层, 绳, ROOT
O = ROOT / 'art/sand_town/凉沟'; 出 = O / '踩上去会动'; 块们 = dict(沟口=(1000, 0, 1760, 1040), 半腰=(1000, 1040, 1760, 1040), 沟底=(1000, 2080, 1760, 1073)); 全 = (1000, 0, 1760, 3153); DI = 块们['沟底']
暖木 = D.WD; 压 = lambda W, k: [tuple(int(v * k) for v in c[:3]) for c in W]; 绳色 = lambda W: [W[1], W[3], W[4], W[5]]; 桥绳 = [G.桥木[0], G.桥木[2], G.桥木[4], G.桥木[5]]
桥们 = [dict(名='沟口的老吊桥', pts=G.吊, sd=191, W=G.桥木, R=桥绳, 扶=30, 弯=14, 口子=(1546, 1563), 竖距=(34, 56), 桩高=14), dict(名='葡萄桥', pts=G.葡, sd=251, 竖距=(16, 27)), dict(名='菜墙到茶棚', pts=[(1440, 1240), (1590, 1262), (1740, 1250)], sd=81),
       dict(名='茶棚到姐妹家', pts=[(1950, 1250), (2060, 1226), (2160, 1180)], sd=83), dict(名='姥姥家到吊床', pts=[(1660, 1760), (1800, 1706), (1990, 1560)], sd=85)]
梯们 = [(1230, 800, 930, '木'), (2420, 800, 940, '木'), (2490, 940, 1016, '木'), (1160, 930, 1080, '木'), (1350, 1080, 1240, '木'), (2270, 1016, 1100, '木'), (2380, 1100, 1180, '木'), (2424, 1180, 1370, '绳'), (2230, 1370, 1560, '木'), (1200, 1240, 1400, '绳'), (1330, 1400, 1560, '绳'), (1410, 1560, 1680, '木'),
       (1596, 1680, 1760, '木'), (2020, 1560, 1790, '绳'), (2150, 1790, 2010, '木'), (1130, 1900, 2030, '木'), (2000, 2010, 2262, '绳'), (2360, 2261, 2420, '木'), (1150, 2370, 2500, '木'), (1210, 2500, 2660, '木'), (1276, 2660, 2826, '木'), (1670, 2690, 2830, '木')]
名字 = {(2270, 1016): '葱家门前到姐妹家顶', (2380, 1100): '姐妹家顶到门前', (2424, 1180): '姐妹家门前到晾叶台'}
台们 = [dict(名='姐妹家顶', x0=2190, x1=2390, y=1100, th=7), dict(名='晾叶台', x0=2200, x1=2450, y=1370, th=7), dict(名='吊床台', x0=1990, x1=2420, y=1560, th=7), dict(名='姥姥家顶', x0=1390, x1=1606, y=1680, th=7), dict(名='姥姥家门前', x0=1330, x1=1660, y=1760, th=7),
       dict(名='葱家顶', x0=2300, x1=2500, y=940, th=6), dict(名='藤台一', x0=1170, x1=1360, y=1400, th=7, 软=.6), dict(名='藤台二', x0=1180, x1=1430, y=1560, th=7, 软=.6), dict(名='洗衣台', x0=1960, x1=2180, y=1790, th=9, 软=.8), dict(名='根台', x0=1980, x1=2190, y=2010, th=7, 软=.6)]      # 后四块是树根托着的土和苔，沉得少
床们 = [(2060, 2118, '麻', 3), (2146, 2204, '粉', 8), (2262, 2320, '绿', 12)]
读 = lambda f: np.array(Image.open(O / f).convert('RGBA'))
class 图集:
    """先收着，最后按高矮排好再定位置（放() 给出去的那个 [x, y, 宽, 高] 到 图() 才填上）。宽 1600：老吊桥一条就有 1540。"""
    def __init__(s, w=1600): s.w, s.q = w, []
    def 放(s, a): r = [0, 0, a.shape[1], a.shape[0]]; s.q.append((r, a)); return r
    def 图(s):
        x = y = h = 0
        for r, a in sorted(s.q, key=lambda q: (-q[1].shape[0], -q[1].shape[1])):
            if x + r[2] > s.w: x, y, h = 0, y + h + 1, 0
            r[0], r[1] = x, y; x += r[2] + 1; h = max(h, r[3])
        o = np.zeros((y + h, s.w, 4), np.uint8)
        for (x, y, w, h), a in s.q: o[y:y + h, x:x + w] = a
        return o
def 剪(a, m, o=全):
    """m 这些像素从大图 a 里剪成一小张，返回 (小图, 左上角的沟坐标)。"""
    Y, X = np.nonzero(m); y0, y1, x0, x1 = Y.min(), Y.max() + 1, X.min(), X.max() + 1; q = np.where(m[y0:y1, x0:x1, None], a[y0:y1, x0:x1], 0).astype(np.uint8); return q, [int(x0 + o[0]), int(y0 + o[1])]
def 立(a, 柱):
    for g, (x, y) in 柱: k = g[..., 3] > 0; a[y - 全[1]:y - 全[1] + g.shape[0], x - 全[0]:x - 全[0] + g.shape[1]][k] = g[k]
Y, X = np.mgrid[0:全[3], 0:全[2]]; X += 全[0]; Y += 全[1]
def 出底():
    """四块重画一遍，会动的不画。"""
    import 沟底, 瀑布, tempfile; from pathlib import Path
    空 = lambda *a, **k: None; T = Path(tempfile.mkdtemp())
    for M in (B, G, 沟底, 瀑布):
        for k in ('TMP', 'S_'): hasattr(M, k) and setattr(M, k, T)
        for k in ('梯', '桥', '吊桥', '辣椒', '吊床', '茶棚'): hasattr(M, k) and setattr(M, k, 空)
    (出 / '底').mkdir(parents=True, exist_ok=True); 存 = {}
    for f, 做 in (('yao.npz', B.主), ('kou.npz', G.主), ('di.npz', 沟底.主_), ('pu.npz', 瀑布.主2)): R = 做(); R = list(R.values()) if isinstance(R, dict) else R; B.存(R, f); 存[f] = {l.n: l for l in R}
    def c(l, x0, y0, w, h): o = np.zeros((h, w, 4), np.uint8); y, x = y0 - l.y0, x0 - l.x0; a = l.a[max(y, 0):y + h, x:x + w]; o[max(-y, 0):max(-y, 0) + a.shape[0], :a.shape[1]] = a; return o
    for 夹, f in (('沟口', 'kou.npz'), ('半腰', 'yao.npz'), ('沟底', 'pu.npz')):
        for n in ('6_后排', '7_前排', '8_脚下'):
            if n not in 存[f]: continue
            a = c(存[f][n], *块们[夹])
            if 夹 == '半腰' and n in 存['pu.npz']: a[900:] = c(存['pu.npz'][n], *块们[夹])[900:]                     # 沟底有几样东西的上头伸进半腰
            Image.fromarray(a).save(出 / '底' / f'{夹}_{n}.png', optimize=True)
    import shutil; shutil.rmtree(T)
def 拆码头(下, 排, T):
    """丁9 屏幕坐标 + (2280,2059) = 沟坐标。板面在 板.py 重画，这里只管抠掉旧的、补底下的横木，再把搁在上头的几样剪出来。"""
    dx, dy = 2280, 2059; YY, XX = D.YY, D.XX; d = (YY >= 203) & (YY < 215) & (XX >= 126 - (YY - 203) * .4) & (XX < 344 + (YY - 203) * .1)
    b = D.Q('底'); [D.bar(b, *q, 5, 2) for q in ((112, 268, 196, 218), (104, 312, 306, 218))]; [D.bar(b, x, 214, x, 214 + n, 5, 2) for x, n in ((166, 40), (268, 20))]; D.bar(b, 128, 217, 345, 217, 5, 2, False)
    M = np.zeros(下.shape[:2], bool); yy, xx = np.nonzero(d); M[yy - D.MY + dy, xx - D.MX + dx - 全[0]] = True; 底 = np.zeros_like(下); z = d & (b.a[..., 3] > 0); yy, xx = np.nonzero(z); 底[yy - D.MY + dy, xx - D.MX + dx - 全[0]] = b.a[z]
    件们 = {}; 用 = np.zeros(排.shape[:2], bool); 有 = 排[..., 3] > 0
    for n, (x0, y0, x1, y1) in dict(菜筐=(2456, 2229, 2486, 2262), 绳堆=(2522, 2244, 2558, 2262), 绞盘=(2555, 2232, 2588, 2262), 灯=(2456, 2213, 2468, 2227)).items():
        m = 有 & ~用 & (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
        if n == '绳堆': m &= ~((X >= 2555) & (Y < 2249))
        用 |= m; g, at = 剪(排, m); 件们[n] = dict(at=at, cell=T.放(g))
        if n == '灯':                                                                      # 天黑了点着的那张
            亮的 = g.copy(); 亮的[g[..., 3] > 0] = (246, 172, 88, 255); L_ = g[..., :3] @ (.3, .59, .11); 亮的[(g[..., 3] > 0) & (L_ < 40)] = g[(g[..., 3] > 0) & (L_ < 40)]; k = np.abs(np.arange(g.shape[0]) + at[1] - 2219) < 4; q = (g[..., 3] > 0) & (L_ >= 40) & k[:, None]; 亮的[q] = (255, 222, 150, 255); 件们[n]['lit'] = T.放(亮的)
    g, 板 = N.做板面(222, 5, D.WD, lambda u: float(np.clip(u * 1.1 - .05, 0, 1))); 下[M] = 底[M]; 原 = 排.copy(); 排[用] = 0
    for x0, x1, y in ((2450, 2456, 2262), (2602, 2611, 2262), (2568, 2569, 2232)):          # 灯柱、吊架柱子往板后头多插 3 行，绞盘绳往轮子后头多伸 3 行：板和绞盘沉下去时不露缝
        a = 原[y - 1, x0 - 全[0]:x1 - 全[0]]; z = a[:, 3] > 0; 排[y:y + 3, x0 - 全[0]:x1 - 全[0]][:, z] = a[z]
    z = (排[2261, 1396:1406, 3] == 0) & (下[2261, 1396:1406, 3] == 0); 下[2261, 1396:1406][z] = 下[2261, 1393]                                        # 码头左头跟崖之间漏天的四个像素，原画就有
    return dict(type='deck', name='盆码头', y=2262, x0=2402, x1=2624, planks=[[a + 2402, b + 2402] for a, b in 板], deck=T.放(g), deck_top=0, things=件们)
def 抄台(t, 下, 后, T):
    """木台最上面那层板抄一份出来。底下那份留着不动，只把头两行换成再上面一行：搁在上头的东西脚往下接一点，板沉下去时不露缝。"""
    x0, x1, y, th = t['x0'], t['x1'], t['y'], t['th']; i0, i1 = x0 - 全[0], x1 - 全[0]; g = 下[y:y + th, i0:i1].copy()
    for a in (后, 下): a[y:y + 2, i0:i1] = np.where(a[y - 1:y, i0:i1, 3:] > 0, a[y - 1:y, i0:i1], 0 if a is 下 else a[y:y + 2, i0:i1])
    n = max(3, round((x1 - x0) / 12)); e = [round(x0 + (x1 - x0) * k / n) for k in range(n + 1)]; return dict(type='deck', name=t['名'], y=y, x0=x0, x1=x1, planks=[[a, b] for a, b in zip(e, e[1:])], deck=T.放(g), deck_top=0, **({'soft': t['软']} if '软' in t else {}))
def 做床(名, x0, x1, c, sd, T, y=1524):
    """一张吊床，连里头睡着的那位：一列一列跟着往下坠。两边斜着吊上去的绳不动。"""
    l = 层('c', 1, 1, *全); B.吊床(l, x0, x1, y, c, sd); a = l.a; m = a[..., 3] > 0; 身 = m & (X >= x0) & (X <= x1) & (Y > y - 14); 绳_ = m & ~身; g, at = 剪(a, 身); w = g.shape[1]; q = 6
    return dict(type='bridge', name=名, hold=0., soft=2.6, x0=at[0], x1=at[0] + w, line=[[at[0], float(y)], [at[0] + w, float(y)]], planks=[[i, min(i + q, at[0] + w)] for i in range(at[0], at[0] + w, q)], deck=T.放(g), deck_top=at[1] - y, deck_c=[float(y)] * (w + 1), hangers=[], dangle=[], ink=['#000000', '#000000']), 绳_, a
def 做棚(后, 前, T):
    """茶棚：四根绳从葡萄桥上吊下来的一块地板。整座一起沉、一起晃；上头的绳只有下半截跟着偏。凳子、茶罐、碗柜是单独的东西，由 hang.gd 带着走。"""
    原后, 原前 = (np.vstack([读(f'{b}/{n}.png') for b in 块们]) for n in ('6_后排', '8_脚下')); 层1 = lambda f: (lambda l: (f(l), l.a[..., 3] > 0)[1])(层('c', 1, 1, *全))
    m = 层1(lambda l: B.茶棚(l, None)); a = np.where(m[..., None], 原后, 0).astype(np.uint8); 结 = 桥绳
    for x in (1754, 1761, 1930, 1937):                                                       # 绳头往上接到葡萄桥的承重绳上，绕两道、打个结
        ty = int(round(float(np.interp(x, *zip(*G.葡))))) + 9; cs = [c for c in range(x - 7, x + 8) if a[861, c - 全[0], 3]]
        if not cs: continue
        for c in cs[:2]: a[ty:861, c - 全[0]] = a[861 + (np.arange(861 - ty)[::-1] % 4), c - 全[0]]
        c0 = min(cs) - 全[0]
        for k, 色 in enumerate((3, 1, 2, 1, 2)): a[ty - 1 + k, c0 - 1:c0 + 3] = (*绳[色][:3], 255)
    气图 = 读('半腰/6b_气和水.png'); 气 = np.zeros_like(a); 气[1040:1040 + len(气图)] = 气图; k = (气[..., 3] > 0) & (X > 1840) & (X < 1872) & (Y > 1170) & (Y < 1216); a[k] = 0 if 热气会动 else 气[k]; 气图[:] = 0; Image.fromarray(气图).save(出 / '抠好的/半腰_6b_气和水.png', optimize=True)      # 茶壶的白气跟着棚子走。水帘换成会动的了（lianggou_make.py 的 READY），这张就空了
    散 = []
    for x0, x1, y0, hz in ((1768, 1777, 1179, 1.5), (1777, 1784, 1179, 1.35), (1784, 1791, 1179, 1.6), (1792, 1801, 1179, 1.4), (1899, 1930, 1182, 1.1)):      # 挂着的茶碗、布幌：慢半拍跟着晃
        k = (a[..., 3] > 0) & (X >= x0) & (X < x1) & (Y >= y0) & (Y < 1216); q, qa = 剪(a, k); 散.append(dict(cell=T.放(q), at=qa, hz=hz)); a[k] = 0
    m = a[..., 3] > 0; g, at = 剪(a, m); f = 层1(lambda l: J.板台(l, 1740, 1950, 1250, 41, 6, (16, 30), 2)); 前[f & (前 == 原前).all(-1)] = 0; f &= (Y < 1257) | (X > 1754) & (X < 1938); fg, fat = 剪(原前, f)
    def 底下(l):
        for x, n in ((1752, 22), (1838, 40), (1922, 28)): J.绳子(l, [(x, 1254), (x + 1, 1256 + n)], 1, 2)
        B.筐(l, 1839, 1312, 18, 15, 4, 1); K, q = J.窗画(l, 1740, 1270, 1766, 1296); B.罐(q, K, 1753, 1290, 10, 12, B.青陶, .5); l.贴(K, q)
    l = 层('c', 1, 1, *全); 底下(l); u = l.a[..., 3] > 0; ug, uat = 剪(l.a, u); 后[u & (Y > 1256)] = 0
    for c in range(1750 - 全[0], 1800 - 全[0]):                                              # 晾衣杆那四根长绳，头上往板后头接一截
        if 前排_[1263, c, 3]: 前排_[1254:1263, c] = 前排_[1263, c]
    return dict(type='shed', name='茶棚', x0=1740, x1=1950, y=1250, top=850, join=1150, back=dict(cell=T.放(g), at=at, stones=[[57, 11, 8], [117, 11, 8], [174, 9, 8]]), floor=dict(cell=T.放(fg), at=fat), under=dict(cell=T.放(ug), at=uat), loose=散, riders=['茶棚的长凳', '茶棚的大茶罐', '茶棚的碗柜'], glows=['灯_茶灶', '炉火_茶棚', '热气_茶壶'])
热气会动 = True      # 茶壶的热气换成会动的了（lianggou_make.py 的 READY），棚子上画死的那缕不要
def 豆架(T, 切=(54, 105), 叠=3):
    """沟底那面豆架（沟底轮廓.py 画的整张小图，走一遍/豆架.png）：切成三丛，切口在只剩横绳的地方，两边各多留 叠 格。原图不改，lianggou_make.py 看见这里有就不再当死图放。"""
    q = json.loads((O / '走一遍/位置.json').read_text())['豆架']; a = 读('走一遍/豆架.png'); (X, Y), (w, h) = q['沟'], q['大小']; 边 = [0, *切, w]; 丛 = []
    for i, (l, r) in enumerate(zip(边, 边[1:])): l, r = max(l - 叠, 0), min(r + 叠, w); 丛.append(dict(cell=T.放(a[:, l:r]), at=[X + l, Y], period=(2.7, 3.1, 2.9)[i]))
    return dict(type='rooted', name='豆架', foot=Y + h, bits=丛)
前排葡萄 = ((1416, 1.1, 2.2), (1668, 2.0, 2.8), (1838, 1.2, 2.2), (1994, 1.05, 2.0))      # 沟口.py 的 葡萄桥() 画在前排里的四串：梗的 x、一荡几秒、最多几格。1668 是透亮的黄的，大，慢
def 摘(T, 前排):
    """从前排里摘下来。四串都是单独挂着的，左右 16 格里没有别的东西"""
    出_ = []
    for x, 秒, 多 in 前排葡萄:
        m = np.zeros(前排.shape[:2], bool); m[720 - 全[1]:800 - 全[1], x - 16 - 全[0]:x + 17 - 全[0]] = True; m &= 前排[..., 3] > 0; assert m.sum() > 60, x
        g, (l, t) = 剪(前排, m); 前排[m] = 0; 出_.append(dict(kind='摆', cell=T.放(g), at=[int(l), int(t)], hold=int(t), long=g.shape[0], period=秒, most=多, late=0.))
    return 出_
def 垂根(T):
    """木台左头垂下来的断根（沟底轮廓.py 的 垂根()）。上头长在台子里，下头缠着接水的管子，两头都不动，只有当中一段鼓一鼓。pin = 从拴着的那行到缠住的那行多长"""
    q = json.loads((O / '走一遍/位置.json').read_text())['垂根']; a = 读('走一遍/垂根.png'); x, y = q['沟']
    return dict(type='dangle', name='垂根', bits=[dict(kind='摆', cell=T.放(a), at=[x, y], hold=y + 6, long=156, pin=156, period=3.3, most=2.4, late=0.)])
def 葡萄架(T, 切=(66, 122, 178), 叠=3):
    """葡萄桥当中那一架（走一遍.py 的 葡萄()，走一遍/葡萄.png）：三串葡萄各一件，叶子竖着切成四丛，切口两边各多留 叠 格。画不改：照着只画葡萄、不画叶子再出一遍，才知道被叶子盖着的那几颗"""
    import 走一遍 as Z
    q = json.loads((O / '走一遍/位置.json').read_text())['葡萄']; a = 读('走一遍/葡萄.png'); (x0, y0), (w, h) = q['沟'], q['大小']; 收, 旧 = [], (Z.存, Z.团); Z.存 = lambda L, *_, **__: 收.append(L); Z.团 = lambda *_, **__: None
    try: Z.葡萄()
    finally: Z.存, Z.团 = 旧
    L = 收[0]; l = L.a[y0 - L.y0:y0 - L.y0 + h, x0 - L.x0:x0 - L.x0 + w]; 有 = l[..., 3] > 0; 叶 = a.copy(); 叶[有 & (a == l).all(-1)] = 0; 丛 = []
    for n, l0, r0, 秒, 多 in (('小串一', 1764, 1806, 1.25, 2.6), ('大串', 1810, 1866, 2.3, 3.0), ('小串二', 1892, 1926, 1.05, 2.4)):      # 大的慢，小的快
        k = l.copy(); k[:, :l0 - x0] = 0; k[:, r0 - x0:] = 0; ys, xs = np.nonzero(k[..., 3]); t, b, i, j = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; 有[t:b, i:j] = False
        丛.append(dict(kind='摆', cell=T.放(k[t:b, i:j]), at=[int(x0 + i), int(y0 + t)], hold=int(y0 + t), long=int(b - t), period=秒, most=多, late=0.))
    assert not 有.any(), '有葡萄没分到哪一串'
    边 = [0, *切, w]
    for i, (s, e) in enumerate(zip(边, 边[1:])): s, e = max(s - 叠, 0), min(e + 叠, w); 丛.append(dict(kind='布', cell=T.放(叶[:, s:e]), at=[x0 + s, y0], hold=y0 + 8, long=h - 30, period=(1.7, 1.9, 1.8, 1.6)[i], most=2.2, late=0.))
    return dict(type='dangle', name='葡萄', tie='葡萄桥', bits=丛)
def 架叶(T, 后, 叠=3):
    """葡萄桥整条架子上的叶子（沟口.py 的 葡萄桥() 画在后排里的那条）：从后排里摘下来，底下的梁和杆子露出来，竖着切成一丛一丛。
    照着有叶子、没叶子各画一遍，差的就是叶子。切口挑叶子最少的那一列，两边各多留 叠 格；梁底下垂着的不切。当中那架（x 1834）晃得最大，越往两头越小"""
    def 画(有):
        旧 = G.团; G.团 = 旧 if 有 else lambda l, *a, **k: None if l.n == 't' else 旧(l, *a, **k); L = [层(n, 1, 1, *块们['沟口']) for n in 'abc']
        try: G.葡萄桥(*L)
        finally: G.团 = 旧
        G.收青(L[0]); return L[0].a
    a, b = 画(True), 画(False); m = (a != b).any(-1) & (a[..., 3] > 0); d = 后[:a.shape[0]]; assert (d[m] == a[m]).all(), '叶子上头还压着别的'; d[m] = b[m]
    n = m.sum(0); xs = np.nonzero(n)[0]; 边 = [int(xs.min())]; 出_ = []
    while xs.max() + 1 - 边[-1] > 84: c = 边[-1] + 44; 边.append(c + int(np.argmin(n[c:c + 30])))
    边.append(int(xs.max()) + 1); 顶 = np.interp(np.arange(m.shape[1]) + 全[0], [1290, 1560, 1830, 2100, 2390], [716, 738, 750, 740, 716])
    from scipy.ndimage import label
    低, 几 = label(m & (np.arange(m.shape[0])[:, None] > 顶 + 12), np.ones((3, 3))); 归 = [np.nonzero(低 == j + 1)[1].mean() for j in range(几)]      # 梁底下垂着的一条一条：整条归一丛，切开了晃起来边上掉碎点
    for i, (l, r) in enumerate(zip(边, 边[1:])):
        k = m & (低 == 0); k[:, :max(l - 叠, 0)] = 0; k[:, r + 叠:] = 0; k |= np.isin(低, [j + 1 for j, x in enumerate(归) if l <= x < r]); g, (x, y) = 剪(a, k); 梁 = int(np.interp((l + r) / 2 + 全[0], [1290, 1560, 1830, 2100, 2390], [716, 738, 750, 740, 716]))
        出_.append(dict(kind='布', cell=T.放(g), at=[x, y], hold=梁 - 6, long=26, period=(1.7, 1.9, 1.6, 1.8, 2.0)[i % 5], most=round(float(np.interp(abs((l + r) / 2 + 全[0] - 1834), [60, 560], [2.2, 1.2])), 2), late=0.))
    return 出_
def 主():
    global 前排_
    (出 / '抠好的').mkdir(parents=True, exist_ok=True)
    def 接(f):
        o = np.zeros((全[3], 全[2], 4), np.uint8)
        for b, (_, y, _, h) in 块们.items():
            p = f(b); p.exists() and o.__setitem__(slice(y, y + h), np.array(Image.open(p).convert('RGBA')))
        return o
    底 = {n: 接(lambda b: 出 / '底' / f'{b}_{n}.png') for n in ('6_后排', '7_前排', '8_脚下')}; 后, 前排, 前 = 底.values(); 前排_ = 前排; T = 图集(); 件 = []
    for b in 桥们:
        k = {q: b[q] for q in ('扶', '弯', '口子', '竖距', '桩高') if q in b}; W, R = b.get('W', J.W), b.get('R', 绳); mid = (b['pts'][0][0] + b['pts'][-1][0]) / 2; q, 柱 = N.做桥(b['名'], b['pts'], b['sd'], W, R, T, J.朝(mid), **k); 立(后, 柱[:-2]); 立(前, 柱[-2:]); q['wraps'] = []; 件.append(q)
        if b['名'] == '沟口的老吊桥':                                                       # 挂在扶手上的辣椒、断下来还吊着的半块板
            l = 层('c', 1, 1, *全); G.辣椒(l); g, at = 剪(l.a, l.a[..., 3] > 0); q['wraps'].append(dict(cell=T.放(g), at=at, on='rail'))
            l = 层('c', 1, 1, *全); y0 = float(np.interp(1552, *zip(*G.吊))); K, p = J.窗画(l, 1540, y0, 1580, y0 + 50); J.棍(p, K, (1549, y0 + 11), (1561, y0 + 31), 6, 2, 5); p.put(K.line([(1548, y0 + 7), (1549, y0 + 12)]), G.桥木[4]); p.put(K.line([(1562, y0 + 30), (1565, y0 + 36)]), G.桥木[4]); l.贴(K, p); g, at = 剪(l.a, l.a[..., 3] > 0); q['wraps'].append(dict(cell=T.放(g), at=at, on='deck'))
        if b['名'] == '葡萄桥':                                                             # 缠在扶手上的藤；立在桥上的架子杆往板后头接 10 行
            f = lambda x: np.interp(x, *zip(*b['pts'])); u = (X - b['pts'][0][0]) / 1080.; ry = f(X) - 24 + 9 * np.sin(np.pi * np.clip(u, 0, 1)); a = 后[..., :3].astype(int); m = (后[..., 3] > 0) & (X > 2140) & (X < 2366) & (np.abs(Y - ry) < 18) & ((a[..., 1] - a[..., 0] > 4) | (a[..., 1] > 170)); g, at = 剪(后, m); q['wraps'].append(dict(cell=T.放(g), at=at, on='rail')); 旧 = 后.copy(); 后[m] = 0
            for x in (1322, 1452, 1586, 1720, 1858, 1996, 2130, 2262, 2362):
                i = x - 全[0]; y = int(round(float(f(x)))) + 2
                for c in range(i - 3, i + 4):
                    if 后[y - 2, c, 3]: 后[y - 2:y + 9, c] = 后[y - 2, c]
                    for yy in np.nonzero(m[:, c])[0]:                                       # 藤盖着的那截杆子补上
                        if 旧[max(yy - 24, 0):yy, c, 3].any() and abs(c - i) < 2: 后[yy, c] = 后[y - 4, c] if 后[y - 4, c, 3] else 0
    for i, (x, y0, y1, k) in enumerate(梯们):
        W = J.W if y0 < 2200 else 压(暖木, .62) if x < 1300 else 压(暖木, .86); R = 绳 if y0 < 2200 else 绳色(W); 件.append(N.做梯(名字.get((x, y0), f'梯{x}_{y0}'), x, y0, y1, k, 7 + i, W, R, T, J.朝(x)))
        if k == '绳':                                                                      # 绳头不许悬空：上头两根短桩
            r = np.random.RandomState(x); [立(后, [(g, [x + o - gx, y0 - gy])]) for o in (-6, 6) for g, (gx, gy) in (N.拴桩(W, R, J.朝(x), r),)]
    for t in 台们: 件.append(抄台(t, 前, 后, T))
    for i, (x0, x1, c, sd) in enumerate(床们): q, m, a = 做床(f'吊床{i + 1}', x0, x1, c, sd, T); 件.append(q); 后[m] = a[m]
    for x0, x1, *_ in 床们:                                                                  # 绳头在横杆上绕三道
        for cx in (x0 - 14, x1 + 13):
            c = cx - 全[0]; r = np.nonzero(后[1436:1462, c - 3, 3])[0] + 1436; r0, r1 = r.min(), r.max()
            for y in range(r0 - 1, r1 + 2): 后[y, c - 1:c + 2] = (*绳[3 if y < r0 + 1 else (1, 2)[(y - r0) % 2]][:3], 255); 后[y, c + 1] = (*绳[1][:3], 255)
    件.append(做棚(后, 前, T)); 件.append(拆码头(前, 后, T))
    串们 = 架叶(T, 后) + 摘(T, 前排)                                                         # 要在存「抠好的」以前摘。叶子先画，葡萄在它前头
    for n, a in 底.items():
        for b, (_, y, _, h) in 块们.items():
            if (O / b / f'{n}.png').exists(): Image.fromarray(a[y:y + h]).save(出 / '抠好的' / f'{b}_{n}.png', optimize=True)
    件.append(豆架(T)); 件.append(垂根(T)); 架 = 葡萄架(T); 架['bits'] = 串们 + 架['bits']; 件.insert(0, 架)                                                # 葡萄先画，桥的扶手和竖绳在它前头
    台名 = {t['名'] for t in 台们}; 低 = [t for t in 件 if t['name'] in 台名]; 件 = [t for t in 件 if t['name'] not in 台名]; i = next(i for i, t in enumerate(件) if t['type'] in ('lean', 'ropeladder')); 件[i:i] = 低      # hang.gd 照先后画：台子排在梯子前头，不然梯子头搭在台面上那一截给盖掉
    图 = T.图(); Image.fromarray(图).save(出 / '图.png', optimize=True); (出 / '件.json').write_text(json.dumps(dict(_说明='tools/sand_town/凉沟/拆桥.py 出的，别手改。坐标都是沟坐标；cell、deck、rope、rail、side 是 图.png 里的 [x,y,宽,高]。rope_c、rail_c：每一列绳子真正的高度，加上位移再四舍五入就是该画的那一行', things=件), ensure_ascii=False, separators=(',', ':'))); print('图', 图.shape[1::-1], len(件), '样，件.json', (出 / '件.json').stat().st_size // 1024, 'KB')
if __name__ == '__main__': 出底() if sys.argv[1:] == ['底'] else 主()
