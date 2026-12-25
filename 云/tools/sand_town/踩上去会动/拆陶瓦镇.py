"""陶瓦镇、赶集路里踩上去会动的：上街的长斜板、靠着的木梯、木桥、竹架、草棚顶、瓜棚、坑上沟上架的板、吊水架的台子。画好的几张里拆掉它们，另外画成零件，由 cloud_steam/scripts/hang.gd 画。
  "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B 拆陶瓦镇.py      出 art/sand_town/踩上去会动/陶瓦镇/：图.png、件.json、抠好的/
坐标 = 镇上大图（「槐树下」那块的左上角是 0,0）。land/ 里画土的脚本一个字不改，只借它们认出哪些像素是梯子。土崖、坡重出过以后，这个也要重跑一遍。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
H_ = Path(__file__).resolve().parent; sys.path[:0] = [str(H_)]
from 件具 import *
sys.path.insert(0, str(H_.parent / 'land')); import 出, 梯和树 as TS, 背崖; YA = 背崖.YA
RECT = {b['id']: b['at'] for b in json.loads((CLOUD_.parent / 'cloud_steam/data/maps/sand.json').read_text())['blocks']}; 件, 抠, T = [], {}, 图集()
def 图(b, n):
    p = f'逆光/{"槐树下" if b == "sand_huaishu" else "陶瓦镇/" + b}/{n}.png'
    if p not in 抠: 抠[p] = 读(ART_ / p)
    return 抠[p], *RECT[b][:2]
def 换梯(名, b, n, x, y0, y1, 顶, sd, 样, 高, layer, m=None, 亮=-.01, 底=None):
    """把原来那架抠掉，照它的颜色画一架新的。m = 哪些像素是梯子（那一层整张的），不写 = 中线两边 8 像素全是"""
    a, X, Y = 图(b, n); 透 = m is None
    if 透: m = np.zeros(a.shape[:2], bool); m[顶 - Y:(底 or round(y1)) - Y, x - 8 - X:x + 9 - X] = True; m &= a[..., 3] > 0
    t, l = max(0, 顶 - 4 - Y), x - 30 - X; q = np.s_[t:round(y1) + 2 - Y, max(l, 0):x + 31 - X]; 原, mm = a[q].copy(), m[q]; W, R = 木色(原[mm][:, :3], 亮); d = N.做梯(名, x, round(y0), round(y1), '木', sd, W, R, T, -1, 高=高, 宽=6, 样=样); d['layer'] = layer
    if 透: a[m] = 0
    else: 补(a, m); 跟光(T, d, 原, mm, t + Y)
    件.append(d); return d
# ---- 晒场下上街的长斜板：样子、影子都不动，把那块板和钉在上头的横木条从崖上揭下来。撑着的短木头、顶脚的石头留在崖上
class 挑:                                                                                  # 只画第几笔（relic 里那三种：板、横木条、短木头；石头是 dome）
    def __init__(s, S, 要): s.__dict__.update(S=S, 要=要, i=0)
    def __getattr__(s, k): return getattr(s.S, k)
    def rod(s, *a, **k): z = k['seed']; return s.S.rod(*a, **k) if (z < 960 and '板' in s.要 or 960 <= z < 980 and ('条' in s.要 or z - 960 in s.要)) else None
    def dome(s, *a, **k): return None
def 斜(要):
    B = 出.Board(945, -40, 170, 260); 真 = TS.relic; O = {}
    def 假(B, f, **k): u = B.a.copy(); 真(B, lambda S: f(挑(S, 要)), **k); O['m'], O['a'] = (B.a != u).any(-1), B.a.copy()
    TS.relic = 假; B.a[:] = (1, 2, 3, 255); TS.slant(B, np.ones((B.h, B.w), bool)); TS.relic = 真; return O['m'][40:], O['a'][40:]
崖, X, Y = 图('sand_huaishu', 'cliff'); 窗 = np.s_[0:220, 945:1115]; 原 = 崖[窗].copy(); (xa, ya), (xb, yb) = TS.PLANK['top'], TS.PLANK['foot']; 板m, 板a = 斜({'板'}); 全m, _ = 斜({'板', '条'}); 档 = []
板m &= 原[..., 3] > 0; 全m &= 原[..., 3] > 0; k = lab(原[板m & 全m][:, :3]).mean(0) - lab(板a[板m & 全m][:, :3]).mean(0); 底板 = 板a.copy(); 底板[~板m] = 0
条们 = [斜({i})[0] & 全m for i in range(17)]; 条m = np.any(条们, 0); 露 = 板m & ~条m; 底板[露] = 原[露]; 边, at = 剪(底板, 板m, 945, 0)
for i, m in enumerate(条们):
    if not m.any(): continue
    c, p = 剪(原, m, 945, 0); 档.append(dict(y=round(float(ya + (yb - ya) * (9 + 10 * i) / np.hypot(xb - xa, yb - ya)), 2), at=p, cell=T.放(c)))
件.append(dict(type='lean', name='上街斜板', x=1013, y0=10, y1=180, slope=round((xb - xa) / (yb - ya), 5), side=T.放(边), side_at=at, rungs=档, layer='cliff')); m = np.zeros(崖.shape[:2], bool); m[窗] = 全m; 补(崖, m); print('斜板', int(全m.sum()), '像素', len(档), '条')
# ---- 崖上、洞里的木梯：借 land/ 的脚本认出哪些像素是梯子（有梯子画一遍、没梯子画一遍，比）
def 认(b, n, 块):
    真梯, 真件 = YA.ladder_, TS.relic; g = lambda: 出.one(块)[2][n]; 有 = g(); YA.ladder_ = lambda *a, **k: None; TS.relic = lambda *a, **k: None; 无 = g(); YA.ladder_, TS.relic = 真梯, 真件
    a, X, Y = 图(b, n); m = np.zeros(a.shape[:2], bool); _, _, x, y, w, h = 块; o = (有 != 无).any(-1); t, l = y - Y, x - X; m[t:t + h, l:l + w] = o[:max(0, a.shape[0] - t), :max(0, a.shape[1] - l)]; return m & (a[..., 3] > 0)
土 = lambda x, y, w, h: ('铺地', 'soil', x, y, w, h)
换梯('泥场梯', 'sand_huaishu', 'cliff', 1330, 399.8, 511.5, 402, 41, '竹', 5, 'cliff', 认('sand_huaishu', 'cliff', 土(1300, 370, 60, 170)))
换梯('泥窖梯', 'sand_huaishu', 'cliff', 830, 398.6, 506.7, 402, 42, '', 5, 'cliff', 认('sand_huaishu', 'cliff', 土(800, 370, 60, 170)))
换梯('坑壁梯', 'sand_tukeng', 'cliff', 3559, 561, 635.2, 548, 43, '', 11, 'cliff', 认('sand_tukeng', 'cliff', 土(3520, 540, 90, 110)))
# 老窑的井身：sand-air 重画过上半截（门/井口/老窑.png，装门.py 贴），先贴上再抠；抠完那一截另存 老窑_后壁.png 给装门.py
井 = json.loads((ART_ / '门/井口/位置.json').read_text())['老窑']['at']; 井图 = 读(ART_ / '门/井口/老窑.png'); a, X, Y = 图('sand_yaopo', 'cliff'); h, w = 井图.shape[:2]; 井m = 井图[..., 3] > 0; a[井[1]:井[1] + h, 井[0]:井[0] + w][井m] = 井图[井m]
m = 认('sand_yaopo', 'cliff', 土(2000, 290, 60, 330)); 老 = a.copy(); 换梯('老窑井梯', 'sand_yaopo', 'cliff', 2030, 303.8, 607.5, 300, 44, '齐', 5, 'cliff', m); 后 = a[井[1]:井[1] + h, 井[0]:井[0] + w].copy(); 后[~井m] = 0; Image.fromarray(后).save(ART_ / '门/井口/老窑_后壁.png', optimize=True)
# ---- 透空那几层上的木梯
换梯('屋顶梯', 'sand_huaishu', 'lower', 886, 180, 276, 176, 45, '', 8, 'lower', 底=273)
a, X, Y = 图('sand_tukeng', 'lower'); 板后 = a[327 - Y:337 - Y, 3904 - X:3921 - X].copy(); 换梯('瓜棚梯', 'sand_tukeng', 'lower', 3930, 328, 408.4, 318, 46, '竹', 9, 'lower', 底=410); a[327 - Y:337 - Y, 3922 - X:3939 - X] = 板后      # 梯子挡着的那截台板，照左边那截补上
p = '逆光/小物件/瓦匠家靠墙的长梯.png'; 原 = 读(ART_ / p); W, R = 木色(原[原[..., 3] > 0][:, :3], 0); d = N.做梯('瓦匠长梯', 1020, 256, 399, '木', 47, W, R, T, -1, 高=8, 宽=6, 样='齐'); d['layer'] = 'front@sand_huaishu/yan'; 件.append(d); 抠[p] = np.zeros_like(原)
# ---- 挂在草棚底下的：从图里揭下来，拴着的地方不动，底下会晃
def 挂(b, n, 框, x, y, 换=None):
    a, X, Y = 图(b, n); l, t, r, u = 框; m = np.zeros(a.shape[:2], bool); m[t - Y:u - Y, l - X:r - X] = True; m &= a[..., 3] > 0
    if 换 is not None: m &= 换(a)
    c, at = 剪(a, m, X, Y); a[m] = 0; return dict(cell=T.放(c), at=at, x=x, y=y, long=at[1] + len(c) - y)
def 台(名, b, n, P, th, soft=1., 板=None, layer=None, 挂着=(), 搁=()):
    a, X, Y = 图(b, n); d = 抄台(名, a, X, Y, P, th, T, soft, 板); d['layer'] = layer or n
    if 挂着: d['hang'] = list(挂着)
    if 搁: d['riders'] = [[k, x] for k, x in 搁]
    件.append(d)
板边 = lambda *e: [[a, b] for a, b in zip(e, e[1:])]
台('竹架', 'sand_huaishu', 'lower', [(1030, 280), (1440, 280)], 8, 1., None, None, (), (('竹架上的罐一', 1090), ('竹架上的罐二', 1113), ('竹架上的罐三', 1313), ('竹架上的瓦坯', 1340)))
台('搭板', 'sand_huaishu', 'lower', [(857, 271.6), (912, 280.2)], 4, .8)
台('横板', 'sand_huaishu', 'lower', [(158, 312), (240, 312)], 4, .9, None, None, (), (('横过来的瓦', 234),))
台('高台东', 'sand_huaishu', 'upper', [(0, 180), (192, 180)], 5, .8)
绳 = 挂('sand_zhenxi', 'upper', (-190, 149, -175, 540), -183, 147)
台('高台西', 'sand_zhenxi', 'upper', [(-170, 180), (0, 180)], 6, .8, None, None, [绳])
台('镇口木桥', 'sand_zhenxi', 'lower', [(-480, 400.4), (-460, 396), (-20, 396), (-10, 402)], 5, 1.1)
台('装车台', 'sand_zhenxi', 'lower', [(-1260, 382), (-1040, 382)], 5, .8, None, None, (), (('装车台的瓦垛', -1225), ('装车台的罐一', -1172), ('装车台的罐二', -1144), ('装车台的罐三', -1116), ('装车台的盐袋', -1086), ('装车台的面袋', -1056)))
台('瓜棚', 'sand_tukeng', 'lower', [(3833, 328), (3938, 328)], 5, .9, None, None, [挂('sand_tukeng', 'lower', (3889, 300, 3902, 311), 3896, 299)], (('瓜棚上的筐', 3902),))
台('坑上长板', 'sand_tukeng', 'lower', [(3100, 401), (3116, 398), (3758, 398), (3768, 406.1)], 4, 1.4)
台('沟上板', 'sand_ganji', 'lower', [(4520, 412.8), (4840, 410.5)], 4, 1.1)
台('翻了的车', 'sand_ganji', 'lower', [(4254, 370), (4330, 370)], 4, .6)
台('窑棚顶', 'sand_yaopo', 'lower', [(1627, 304), (1803, 304)], 6, 1.5, None, None, [挂('sand_yaopo', 'lower', (1728, 342, 1738, 364), 1733, 341), 挂('sand_yaopo', 'lower', (1762, 342, 1784, 373), 1773, 341)])
# ---- 大树平着伸出去、能站的那根树枝（land/架和树.py 画的）：枝子整条揭下来；梢上那团叶子的下半截揭下来盖在原画上，沉的时候露出来的是没动过的上半截
def 树枝(梢=458, 根=524, y=280, 叶=(436, 506)):
    a, X, Y = 图('sand_huaishu', 'lower'); c = a[..., :3].astype(int); 实 = a[..., 3] > 0; 绿 = 实 & (c[..., 1] * 100 > c[..., 0] * 82); m = np.zeros(实.shape, bool); f = m.copy()
    for x in range(梢, 根):
        r = y - 1 - Y
        while not (实[r, x - X] and not 绿[r, x - X]) and r < y + 8 - Y: r += 1
        while 实[r, x - X] and not 绿[r, x - X]: m[r, x - X] = True; r += 1
    for x in range(*叶):
        列 = np.flatnonzero((实 & ~m)[238 - Y:296 - Y, x - X]) + 238 - Y
        if len(列): b = 列[-1]; f[max(b - 15, 列[0]):b + 1, x - X] = True
    f &= 实 & ~m; 枝, at = 剪(a, m, X, Y); 团, lat = 剪(a, f, X, Y); 绿色 = [tuple(int(v) for v in q) for q in np.unique(a[f & 绿][:, :3], axis=0)]; 绿色.sort(key=sum); a[m] = 0
    for x in range(*叶):                                                               # 叶子最底下那几行从原画里拿掉（盖着的那张里有），弹起来时不会露出老边
        列 = np.flatnonzero(f[:, x - X])
        if len(列) > 9: a[列[-8:], x - X] = 0
    n = len(绿色); 件.append(dict(type='bough', name='大树枝', x0=465, x1=536, y=y, tip=梢, root=根 + 6, bough=T.放(枝), bough_at=at, leaf=T.放(团), leaf_at=lat, leaf_to=叶[1], ground=399, green=['#%02x%02x%02x' % 绿色[int(n * k)] for k in (.72, .82, .9, .97)],
                       hold=[['秋千', 480], ['陶铃一', 504], ['陶铃二', 511], ['陶铃三', 525]], layer='lower')); print('树枝', int(m.sum()), '叶子', int(f.sum()), 件[-1]['green'])
树枝()
# ---- 赶集路口那块路牌上吊着的：红布、罐子、靴子。横杆留在原图里。露天的，风和人带的都在 hang.gd 的 Dangle 里
def 吊(b, n, 名, 们):
    X, Y = RECT[b][:2]; 出 = []
    for i, (k, (l, t, r, u), most, period) in enumerate(们): g = 挂(b, n, (l + X, t + Y, r + X, u + Y), 0, t + Y); 出.append(dict(kind=k, cell=g['cell'], at=g['at'], hold=t + Y, long=g['long'] - 1, most=most, period=period, late=round(i * .23 * period, 2)))
    件.append(dict(type='dangle', name=名, bits=出, layer=n))
吊('sand_ganji', 'lower', '赶集路口的路牌', [('布', (844, 288, 853, 308), 2., 2.2), ('摆', (869, 285, 877, 305), 1.4, 2.4), ('摆', (878, 285, 888, 307), 1.4, 2.5)])
吊桶过审 = True      # 房子上吊着的第 2 轮。过审了改成 True 再重跑；没过审先不拆，免得谁一装图就装进去
if 吊桶过审: 吊('sand_huaishu', 'upper', '缸婆家的吊桶', [('摆', (73, 191, 89, 292), 2.6, 2.6)])      # 桶绳从高台的洞里穿下来，在洞口那儿晃，上头那截不动
# ---- 镇口高台上卷着的绳梯：sand-buildings 画的（堵着的九处·2，已过审），整架放下来的那张拆成两根绳和一档一档。堵着时是卷着的，所以写进 locked；底图里那架归 locks_make.py 的 lift() 剪
def 拆绳梯(名, x):
    夹 = next(q for q in (ART_ / f'沙漠房子/{k}/堵路/2_绳梯' for k in ('成品', '待审')) if q.exists()); J = json.loads((夹 / '件.json').read_text()); a = 读(夹 / J['零件']['整架梯子']['图']); X, Y = (-v for v in J['零件']['整架梯子']['脚']); 边, 档 = a.copy(), []
    范 = [(round(y) - Y - 3, min(round(y) - Y + 5, len(a))) for y in J['横档y']]
    for y, (t, b) in zip(J['横档y'], 范):
        c, at = 剪(a, (a[..., 3] > 0) & (np.arange(len(a))[:, None] >= t) & (np.arange(len(a))[:, None] < b), X, Y); 档.append(dict(y=y, at=at, cell=T.放(c)))
        上 = a[t - 1].copy(); 下 = a[b].copy() if b < len(a) else 上                             # 横档后头补上绳子：上半照上一行，下半照下一行，横档往下沉的时候绳子不断
        for r in range(t, b): 边[r] = 上 if r < (t + b) // 2 else 下
    return dict(type='ropeladder', name=名, x=x, y0=180, y1=554, side=T.放(边), side_at=[X, Y], rungs=档, layer='upper')
梯 = 拆绳梯('镇口绳梯', -148)
坑 = 件.pop(next(i for i, d in enumerate(件) if d['name'] == '坑壁梯'))      # 湿印子那个洞（第 7 处）开了才搭上，以前收着：搭着像现在就能进
交('陶瓦镇', T, 件, 抠, [0, 0], ['cliff', 'upper', 'lower', 'front@sand_huaishu/yan'], '拆陶瓦镇.py', '镇上大图（「槐树下」那块的左上角是 0,0）', [梯, 坑])
