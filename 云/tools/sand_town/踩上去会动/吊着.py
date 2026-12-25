"""屋里挂着、吊着的：从「室内」那张里抠下来，后头的墙补上，一件一条数交给 cloud_steam/scripts/hang.gd 的 Dangle。拆屋里.py 叫它，不单独跑。
一件 = (画法, [左, 上, 右, 下]（那张图里的像素，右下不含）, 拴在哪一行)。画法：摆 整件斜着荡；布 越往下越软。
怎么认出哪些像素是它：一种颜色大半都在框里头（跟框外十来格比，别的吊着的不算）就是它的，连成一片的留着。
大块家具不动。没有的两间：窑洞（没有吊的）、泉眼屋（只有水和石头）。"""
import sys; sys.dont_write_bytecode = True
import hashlib, json
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
from 件具 import ART_, 读, 剪
import 真墙
H_ = Path(__file__).resolve().parent
核 = H_ / '吊着_核过.json'      # 框是照哪一版图量的。图换了框就可能套错，那间先不拆，看过 看吊着.py 的对照再记（看吊着.py 出哪儿 记）
指 = lambda p: hashlib.md5(读(p).tobytes()).hexdigest()[:10]
八 = np.ones((3, 3), int)
响 = {'瓦匠的三片瓦': ['bowl_set', -24, 1.3], '茶馆的一串碗': ['cup_clink', -20, 1.0], '药铺的一串牙': ['small_click', -18, 1.35], '客栈的钥匙牌': ['lid_clink', -28, 1.0]}      # 碰着出什么声，多响，多尖。都是不到一秒的；tools_clink 有五秒、叮当八下，不能用
风口 = {'风口上的布条'}                                  # 不用人碰，一直轻轻飘
def 风筝(a):
    """赶鸟人家那只：和窗玻璃一个粉，靠颜色占多少分不出来，直接认亮的，再加上中间那两根竹条"""
    m = a[..., 0] > 128; m[177:204, 132] = True; m[187, 123:141] = True; return m
单 = {
    'sand_huaishu/gang': [('摆', [69, 78, 74, 92], 78, .3), ('摆', [74, 81, 79, 96], 81, .3), ('摆', [79, 78, 84, 91], 78, .3)],
    'sand_huaishu/pi': [('件', '孩子捏的泥鸟', [('摆', [14, 6, 24, 15], 6), ('摆', [0, 6, 9, 17], 6), ('摆', [6, 6, 17, 21], 6)]), ('布', [41, 90, 56, 114], 91, .3)],
    'sand_huaishu/yan': [('件', '瓦匠的三片瓦', [('摆', [0, 3, 9, 35], 3)]), ('留', [59, 163, 75, 185], 0), ('布', [76, 163, 87, 181], 164)],      # 灶头上那件围裙不拆，瓦匠家的灶.py 会摘掉它
    'sand_huaishu/piao': [('窗', [144, 104, 163, 131], 145, 161), ('布', [147, 100, 162, 129], 101), ('布', [46, 168, 61, 194], 169), ('布', [61, 168, 77, 189], 169)],
    'sand_huaishu/bank': [('布', [93, 117, 115, 146], 118, .45)],
    'sand_huaishu/liang': [('摆', [54, 199, 69, 215], 200), ('摆', [77, 198, 85, 210], 199)],
    'sand_huaishu/tuo': [('留', [106, 81, 126, 103], 0), ('避', [126, 81, 131, 101], 0), ('避', [137, 81, 140, 103], 0), ('布', [131, 81, 137, 98], 82), ('布', [140, 81, 146, 96], 82)],
    'sand_huaishu/shu': [('摆', [122, 176, 143, 227], 177, 风筝), ('留', [144, 188, 186, 218], 0), ('避', [100, 192, 128, 194], 0), ('避', [100, 194, 130, 218], 0)],
    'sand_zhenxi/che': [('件', '风口上的布条', [('布', [0, 0, 5, 26], 0), ('布', [5, 0, 9, 26], 0), ('布', [9, 0, 14, 26], 0)]), ('布', [86, 127, 102, 155], 128), ('布', [121, 118, 138, 159], 120), ('布', [161, 118, 174, 163], 120), ('摆', [191, 175, 205, 202], 178)],
    'sand_yaopo/pu': [('留', [107, 92, 122, 121], 0), ('避', [102, 103, 107, 114], 0), ('避', [105, 92, 107, 103], 0), ('布', [76, 92, 105, 121], 94), ('布', [123, 92, 139, 118], 94), ('布', [160, 92, 171, 116], 93)],
    'sand_yaopo/peng': [('摆', [101, 62, 107, 74], 63), ('摆', [107, 62, 113, 78], 63)],
    'sand_ji_s2/tang': [('摆', [121, 67, 130, 88], 68), ('摆', [131, 67, 142, 95], 68), ('摆', [144, 67, 153, 85], 68)],
    'sand_ji_s2/bu': [('件', '布庄挂着的长布', [('布', [0, 2, 14, 52], 2), ('布', [14, 2, 28, 52], 2)])],
    'sand_ji_s3/guan': [('摆', [60, 32, 69, 49], 32, .2), ('摆', [72, 32, 82, 55], 32, .2), ('摆', [94, 32, 104, 46], 32, .2)],
    'sand_ji_s3/gu': [('件', '敲鼓的小鼓', [('摆', [0, 0, 13, 27], 0)]), ('布', [50, 39, 65, 65], 40)],
    'sand_ji_s3/zhan': [('件', '客栈的钥匙牌', [('摆', [0, 1, 7, 13], 1), ('摆', [7, 1, 14, 13], 1), ('摆', [21, 1, 28, 13], 1), ('摆', [28, 1, 36, 13], 1)])],
    'sand_ji_s4/cai': [('摆', [18, 30, 28, 50], 31), ('摆', [28, 30, 41, 47], 31), ('摆', [42, 30, 54, 53], 31), ('摆', [79, 30, 92, 47], 31)],
    'sand_ji_s4/liang2': [('留', [144, 76, 163, 160], 0), ('布', [164, 38, 182, 88], 39, .3)],
    'sand_ji_x2/xin': [('布', [29, 61, 40, 74], 61, .55, 1), ('布', [41, 61, 52, 77], 61, .55, 1), ('布', [56, 61, 68, 75], 61, .55, 1), ('布', [68, 61, 79, 78], 61, .55, 1)],
    'sand_ji_x3/yao': [('件', '药铺的一串牙', [('摆', q, 2) for q in ([0, 2, 6, 16], [6, 2, 11, 18], [11, 2, 18, 22], [18, 2, 23, 17], [23, 2, 28, 16])]), ('摆', [17, 26, 26, 44], 27), ('摆', [26, 26, 37, 50], 27), ('摆', [38, 26, 47, 42], 27), ('留', [107, 37, 146, 74], 0), ('留', [173, 27, 192, 52], 0), ('留', [173, 78, 207, 88], 0), ('布', [148, 25, 172, 98], 26)],
    'sand_ji_x3/bie': [('摆', [22, 55, 35, 69], 56), ('留', [44, 46, 75, 78], 0), ('摆', [34, 55, 45, 67], 57)],
    'sand_ji_x4/cha': [('件', '茶馆的一串碗', [('摆', q, 3) for q in ([14, 3, 23, 14], [0, 3, 8, 24], [8, 3, 15, 24], [22, 3, 29, 24], [29, 3, 36, 24])]), ('摆', [237, 10, 250, 33], 10)],
    'sand_huaishu/mian': [('件', '面铺挂着的面', [('布', [4, 2, 35, 38], 3), ('布', [38, 8, 64, 38], 9)])],
    'sand_qu_s2/gang': [('摆', [62, 167, 76, 205], 167), ('摆', [98, 167, 108, 197], 167), ('摆', [222, 167, 248, 217], 167), ('布', [94, 235, 129, 262], 235), ('布', [134, 296, 151, 321], 297), ('布', [151, 296, 163, 315], 297)],
    'sand_qu_s3/xie': [('摆', [55, 68, 71, 94], 68)],
    'sand_qu_x2/tao': [('布', [67, 106, 98, 130], 107), ('布', [102, 106, 118, 128], 107)],
    'sand_lg_kou/cong': [('摆', [113, 20, 160, 63], 20)],
    'sand_lg_yao/jie': [('布', [29, 37, 42, 68], 37), ('布', [43, 37, 58, 68], 37), ('布', [60, 37, 73, 68], 37), ('布', [119, 40, 131, 58], 40), ('布', [133, 40, 145, 69], 40), ('布', [144, 40, 161, 54], 40)],
    'sand_lg_yao/lao': [('摆', [124, 50, 133, 66], 50, .55, 1), ('摆', [133, 50, 143, 69], 50, .55, 1), ('摆', [144, 50, 152, 64], 50, .55, 1), ('摆', [153, 50, 164, 67], 50, .55, 1)],
}

def 认(a, 框, 别的, 几=.55, 避=()):
    l, t, r, b = 框; h, w = a.shape[:2]; 键 = a[..., :3].astype(int) @ [65536, 256, 1]; 里 = np.zeros((h, w), bool); 里[t:b, l:r] = True
    for q in 避: 里[q[1]:q[3], q[0]:q[2]] = False
    近 = np.zeros((h, w), bool); 近[max(t - 10, 0):b + 10, max(l - 12, 0):r + 12] = True
    for q in 别的: 近[q[1]:q[3], q[0]:q[2]] &= 里[q[1]:q[3], q[0]:q[2]]
    if callable(几): return 里 & 几(a) & (a[..., 3] > 0)
    色, n = np.unique(键[里 & (a[..., 3] > 0)], return_counts=True); 全 = np.array([(键[近] == c).sum() for c in 色]); m = 里 & np.isin(键, 色[n >= 全 * 几]) & (a[..., 3] > 0)
    q, n = nd.label(m, 八); 大 = np.bincount(q.ravel())[1:]
    if not n: return m
    m = np.isin(q, 1 + np.flatnonzero(大 >= max(4, 大.max() * .12))); return nd.binary_fill_holes(m)

def 补墙(a, m, 框们, 竖=False, 避=(), 顺=999):
    """抠掉的那几行，搬旁边一块接得上的墙来盖（竖 = 照底下最近的一格填：窗玻璃）。东西只荡两三格，露出来的就是边上那一条"""
    m = nd.binary_dilation(m, np.array([[0, 0, 0], [1, 1, 1], [0, 1, 0]])) & (a[..., 3] > 0); 忌 = m.copy()
    for l, t, r, b in 框们: 忌[t:b, l:r] = True
    for l, t, r, b in 避: m[t:b, l:r] = False; 忌[t:b, l:r] = True
    if 竖:
        for x in np.flatnonzero(m.any(0)): y = np.flatnonzero(m[:, x]); a[y, x] = a[y[-1] + 1, x]
        return
    if m.any(): 搬墙(a, m, 忌, 顺)

看搬 = False
def 搬墙(a, m, 忌, 顺):
    """从旁边整块搬一片墙过来盖住：哪一片四边接得最顺就搬哪片，里头不许有附近墙上没有的颜色（草、罐子、窗）。顺 = 接得多差就不搬、改成从边上往里长（一半亮一半暗的墙：两姐妹家、葱家傍晚、数哥家）"""
    H, W = m.shape; 实 = a[..., 3] > 0; 圈 = nd.binary_dilation(m, 八, 2) & ~忌 & 实; 边 = nd.binary_dilation(m, 八, 7) & ~忌 & 实; 键 = a[..., :3].astype(int) @ [65536, 256, 1]; 数_, n = np.unique(键[边], return_counts=True); 墙 = set(数_[n >= max(3, 边.sum() * .012)])
    是墙 = np.isin(键, list(墙)); 坏 = 忌 | ~实; my, mx = np.nonzero(m); ry, rx = np.nonzero(圈); rgb_ = a[..., :3].astype(int); 好 = None
    for dy in range(-40, 41, 2):
        for dx in range(-90, 91, 2):
            y, x = my + dy, mx + dx
            if y.min() < 0 or x.min() < 0 or y.max() >= H or x.max() >= W: continue
            坏们 = 坏[y, x].mean()
            if 坏们 > .12: continue
            y2, x2 = np.clip(ry + dy, 0, H - 1), np.clip(rx + dx, 0, W - 1); p = np.abs(rgb_[y2, x2] - rgb_[ry, rx]).sum(1).mean() + 260 * (~是墙[y, x]).mean() + 300 * 坏们 + .05 * (abs(dx) + 2 * abs(dy))
            if 好 is None or p < 好[0]: 好 = (p, dy, dx)
    剩 = m.copy()
    if 看搬: print('   搬', round(好[0]) if 好 else None, 好[1:] if 好 else '')
    if 好 and 好[0] < 顺:
        _, dy, dx = 好; ok = ~坏[my + dy, mx + dx] & 是墙[my + dy, mx + dx]; 源 = a[my + dy, mx + dx].copy(); a[my[ok], mx[ok]] = 源[ok]; 剩[my[ok], mx[ok]] = False
    if 剩.any():
        能 = (~忌 & 实 & 是墙) | (m & ~剩); iy, ix = nd.distance_transform_edt(~能, return_distances=False, return_indices=True) if 能.any() else np.indices(m.shape); a[剩] = a[iy[剩], ix[剩]]

def 数(图, at, 画法, 拴, dx, dy, T, 底行=None):
    """拴 = 那张图里第几行；长的荡得多一点，都不大。底行 = 它自己到第几行为止，影子不算长"""
    长 = max((at[1] + 图.shape[0] if 底行 is None else 底行) - 1 - 拴, 1); 软 = 画法 == '布'
    return dict(kind=画法, cell=T.放(图), at=[at[0] + dx, at[1] + dy], hold=拴 + dy, long=长, most=round(float(np.clip(长 * (.09 if 软 else .10), 1.4, 3.2 if 软 else 2.6)), 1), period=round(float(np.clip(.32 * 长 ** .5, .9, 2.0)), 2))

def 窗后(原, q):
    """布后头是一扇窗（漂姐家）：每一行一个颜色，照布左边那一列抄；窗框那两列是最上头那行的颜色。('窗', 框, 抄哪一列, 窗框从哪一列起)"""
    l, t, r, b = q[1]; g = 原[t:b, l:r].copy(); g[:, :q[3] - l] = 原[t:b, q[2]][:, None]; g[:, q[3] - l:] = 原[t, q[2]]; return g

def 归影(哪, 原, 换的, 表, 这, 认, 身):
    """这一件落在墙上的影子：换掉的格子里不属于任何一件、离它又最近的那些（四格以内）"""
    框们 = [u[1] for u in 表 if u[0] not in ('件', '避', '窗')]; 避 = [u[1] for u in 表 if u[0] == '避']; 们 = [身 if u is 这 else 认(原, u[1], [v for v in 框们 if v is not u[1]], *(u[3:4] or (.55,)), 避) for u in 表 if u[0] in ('摆', '布')]
    远 = [nd.distance_transform_edt(~m) if m.any() else np.full(m.shape, 999.) for m in 们]; 我 = next(i for i, u in enumerate([u for u in 表 if u[0] in ('摆', '布')]) if u is 这)
    return 换的 & ~np.any(们, 0) & (远[我] <= 4.3) & (np.argmin(远, 0) == 我)

看过 = {}
def 拆(T, 件, 抠, 角, 试=False):
    核过 = json.loads(核.read_text()) if 核.exists() else {}
    sys.path.insert(0, str(ART_.parents[2] / 'cloud_steam/tools')); import fresh
    沟, 角 = {}, {b['id']: b['at'] for b in fresh.blocks(True)}; 审 = ART_ / '沙漠房子/待审/屋里'; 件书 = json.loads((审 / '件.json').read_text())['件']; 市 = json.loads((ART_ / '踩上去会动/集市/件.json').read_text())['corner']; 等 = []
    for 哪, 表 in 单.items():
        b, h = 哪.split('/'); 屋 = fresh.FOLDER.get((b, h), h); lg = b.startswith('sand_lg'); p = f'凉沟/屋里/{h}/室内.png' if lg else f'沙漠房子/成品/{屋}/室内.png'; 新 = 审 / 屋 / '室内.png'; 源 = ART_ / p
        if 试 and '成品' not in sys.argv and not lg and 新.exists() and 指(新) != 指(源): 源 = 新; 抠.pop(p, None)      # 看样子的时候看待审那张；真拆只认成品，待审里正在改不碍事
        if 试: 看过[f'{b}/{h}'] = 指(源)
        elif 指(源) not in 核过.get(f'{b}/{h}', []): 等.append(h); continue
        a = 抠[p] if p in 抠 else 读(源); 原 = a.copy(); 键, n = np.unique(a[a[..., 3] > 0][:, :3].astype(int) @ [65536, 256, 1], return_counts=True); 墙色 = set(键[n > n.sum() * .012]); (hx, hy) = next(q['at'] for q in fresh.walk(b, True)['houses'] if q['id'] == h); dx, dy = 角[b][0] + hx, 角[b][1] + hy; 们 = []; 晚 = 读(ART_ / f'凉沟/傍晚/屋_{h}.png') if lg else None; 晚原 = 晚.copy() if lg else None      # 凉沟三家傍晚另有整间一张，盖在白天上头
        净, 影 = None, 0                                                                              # 净 = 背后真正的墙；影 = 交给会晃的件一共几格（连影子）
        if 哪 in 真墙.表: 净, 换的 = 真墙.换(哪, 原)
        elif 哪 in ('sand_lg_yao/jie', 'sand_lg_yao/lao'): 真 = ART_ / '补墙/真墙'; 净 = 读(真 / f'屋里_{h}_室内.png'); 晚净 = 读(真 / f'傍晚_屋_{h}.png'); 换的 = (净 != 原).any(2) & (原[..., 3] > 0)
        for q in 表:
            if q[0] == '件':
                # 件.json 的 at：集市的是集市坐标，陶瓦镇的是那一块的
                e = 读(审 / '东西' / f'{q[1]}.png'); x, y = 件书[q[1]]['at']; x, y = (x - 市[0] - dx, y - 市[1] - dy) if b.startswith('sand_ji') else (x - hx, y - hy); 剩 = e[..., 3] > 0
                份 = [(k, np.pad(np.ones((d - t, r - l_), bool), ((t, 27 * 9 - d), (l_, 27 * 9 - r)))[:e.shape[0], :e.shape[1]] & 剩, s) for k, (l_, t, r, d), s in q[2]]
                for k, m, s in 份: m = m & 剩; 剩 &= ~m; 图, at = 剪(e, m, x, y); 们.append(数(图, at, k, s + y, dx, dy, T) | ({'sound': 响[q[1]]} if q[1] in 响 else {}) | ({'draft': 1, 'late': round(len(们) * .3, 1)} if q[1] in 风口 else {}))
                for v, u in zip(*np.nonzero(剩)): a[y + v, x + u] = e[v, u]                                     # 杆子、钉子留在墙上
                continue
            if q[0] in ('留', '避', '窗'): continue                                                                  # 占着地方、不拆。留 = 别的框不把它当墙；避 = 压在别的框里的窗框，不许碰
            k, 框, s = q[:3]; 框们 = [u[1] for u in 表 if u[0] not in ('件', '避', '窗')]; 避 = [u[1] for u in 表 if u[0] == '避']; m = 认(原, 框, [u for u in 框们 if u is not 框], *(q[3:4] or (.55,)), 避)
            if not callable((q[3:4] or (0,))[0]):                                                   # 贴着它的零星几格（穗子、辣椒尖），不是墙色的也算它的
                l_, t_, r_, d_ = 框; 里 = np.zeros(m.shape, bool); 里[t_:d_, l_:r_] = True; 里 &= ~np.isin(原[..., :3].astype(int) @ [65536, 256, 1], list(墙色)) & (原[..., 3] > 0)
                for _u in 避: 里[_u[1]:_u[3], _u[0]:_u[2]] = False
                for _ in range(2): m = m | nd.binary_dilation(m, 八) & 里
            if m.sum() < 8: print('✗ 没认出来', 哪, 框); continue
            自 = None; 真的 = 净 is not None and (m & 换的).sum() > .3 * m.sum()
            if 真的: m = m & 换的; 自 = int(np.nonzero(m)[0].max()) + 1; m = m | 归影(哪, 原, 换的, 表, q, 认, m)      # 换的 才真是它，认进来的墙皮剔掉
            窗们 = [u for u in 表 if u[0] == '窗' and u[1][0] < 框[2] and 框[0] < u[1][2] and u[1][1] < 框[3] and 框[1] < u[1][3]]
            for u in 窗们: l_, t_, r_, d_ = u[1]; 异 = (原[t_:d_, l_:r_] != 窗后(原, u)).any(2); m[t_:d_, l_:r_] &= 异; m[t_:d_, l_:u[3]] |= 异[:, :u[3] - l_]      # 布落在窗上的影子跟着布走
            图, at = 剪(原, m, 0, 0); g = 数(图, at, k, s, dx, dy, T, 自); 们.append(g)
            if 晚 is not None: g['eve'] = T.放(np.where(m[at[1]:at[1] + 图.shape[0], at[0]:at[0] + 图.shape[1], None], 晚原[at[1]:at[1] + 图.shape[0], at[0]:at[0] + 图.shape[1]], 0).astype(np.uint8))      # 傍晚那张里同一块，天黑了换成它
            if 真的: 影 += int(m.sum()) ; continue                                              # 墙最后一起换
            m[:s + 1] = False; 补墙(a, m, 框们, len(q) > 4, 避, 26 if h in ('jie', 'shu', 'xie') else 999)
            for u in 窗们: l_, t_, r_, d_ = u[1]; k_ = (a[t_:d_, l_:r_] != 原[t_:d_, l_:r_]).any(2) | m[t_:d_, l_:r_]; a[t_:d_, l_:r_][k_] = 窗后(原, u)[k_]
            if 晚 is not None: 补墙(晚, m, 框们, len(q) > 4, 避, 26 if h in ('jie', 'cong') else 999)      # 拴着的那行不挪，墙上那份留着
        if 净 is not None:
            a[换的] = 净[换的]; print('   换掉', int(换的.sum()), '格，跟着件走的', 影)
            if 晚 is not None: 晚[...] = 晚净
        件.append(dict(type='dangle', name=f'屋里吊着_{h}', house=h, bits=们, layer=f'in@{b}/{h}'))
        if lg: 沟[f'屋里_{h}_室内.png'] = a; 沟[f'傍晚_屋_{h}.png'] = 晚
        else: 抠[p] = a
        print(哪, len(们), '件', [q['cell'][2:] for q in 们])
    if 等: print('✗ 这几间吊着的先不拆（成品里的图换过，框还没核）：', '、'.join(等))
    return 沟

