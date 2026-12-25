"""身子擦过去会动的十二处（sand-touch，12-25）：凉沟的葱、三层菜台、晾的衣裳，暗渠的钩子和干高粱，镇西坑里的高粱、装车台的旗。图不重画，从游戏正用着的大图里抠下来，交给 scripts/hang.gd 画。
  python3 -B 出.py       出 云/art/sand_town/擦过去/：图.png、件.json、抠/<块>_<层>.png（抠掉以后的）、原/（抠之前的）
  python3 -B 出.py 装    先出一遍，再把零件拷进 art/newlook/踩上去会动/擦过去/、把抠过的盖到 art/newlook/areas/。排在 newlook_art.py、lianggou_make.py、踩得动/出.py 后头；哪张大图重装过就再跑一遍
大图重装过、忘了再跑：不会缺东西，但零件晃开的时候底下会露出没抠掉的那份（重影）。停着的时候两份一个像素不差。坐标 = 镇坐标（凉沟的 = 沟坐标加 5440、减 3445）。"""
import json, re, sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np; from PIL import Image
C = Path(__file__).resolve().parents[4]; S = C / 'cloud_steam'; O = C / '云/art/sand_town/擦过去'; 沟画 = C / '云/art/sand_town/凉沟'; sys.path.insert(0, str(S / 'tools')); import fresh
读 = lambda p: np.array(Image.open(p).convert('RGBA')); AT = {b['id']: b['at'] for b in fresh.blocks(True)}; G = (5440, -3445)
AT.update({b['id']: b['at'] for b in json.loads((S / 'data/maps/sand_lg.json').read_text())['blocks']})
def 左上(b, l): q = next((q for q in fresh.walk(b, True)['layers'] if q['name'] == l), {}).get('at', (0, 0)) if not b.startswith('sand_lg') else (0, 0); return AT[b][0] + q[0], AT[b][1] + q[1]
图们 = {}
def 图(b, l):
    """[现在的图（要被抠的）, 抠之前的, 左上角]"""
    if (b, l) not in 图们:
        名 = f"{b}_{l.replace('/', '_')}.png"; f, 抠, 原 = S / f'art/newlook/areas/{b}/{l}.png', O / '抠' / 名, O / '原' / 名; a = 读(f)
        if 抠.exists() and 原.exists():                              # 只看自己抠过的那些格：还是抠掉的样子，就把原来的填回去（别的地方照现在的，别人后来改过也留着）
            k, y = 读(抠), 读(原)
            if k.shape == a.shape == y.shape: m = (k != y).any(-1); a[m] = y[m] if m.any() and (a[m] == k[m]).all() else a[m]
        图们[b, l] = [a.copy(), a, 左上(b, l)]
    return 图们[b, l]
先 = eval(re.search(r'^LAST = (\(.*?\))', (S / 'tools/lianggou_make.py').read_text(), re.M)[1])      # 和装图用的同一份次序
def 沟层(b, 层):
    """凉沟的大图是几层压在一起的。照 lianggou_make.py 的 LAST 找这一层最新的那张"""
    段 = {'sand_lg_kou': '沟口', 'sand_lg_yao': '半腰'}[b]
    for d in (*先, '踩上去会动/抠好的', '.'):
        for q in (沟画 / d / 段 / f'{层}.png', 沟画 / d / f'{段}_{层}.png'):
            if q.exists(): return 读(q)
块们 = {'沟': [('sand_lg_kou', 'main'), ('sand_lg_yao', 'main')], 's1': [('sand_qu_s1', 'cliff')], 's3': [('sand_qu_s3', 'cliff')], 's4': [('sand_qu_s4', 'cliff')], '坑': [('sand_zhenxi', 'cliff')], '台': [('sand_zhenxi', 'lower')]}
def 取(哪, 框, 除=(), 色=None, 前='6_后排'):
    """框里的像素抠出来（RGBA，左上 = 框的左上），大图上补成后头的样子。色 = 只要这些颜色的（贴着土坡、崖面的）"""
    x0, y0, x1, y1 = 框; g = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    for b, l in 块们[哪]:
        新, 原, (ax, ay) = 图(b, l); h, w = 原.shape[:2]; l0, t0, r0, d0 = max(x0 - ax, 0), max(y0 - ay, 0), min(x1 - ax, w), min(y1 - ay, h)
        if l0 >= r0 or t0 >= d0: continue
        s = 原[t0:d0, l0:r0]; m = s[..., 3] > 0; Y, X = np.mgrid[t0 + ay:d0 + ay, l0 + ax:r0 + ax]
        for q in 除: m &= ~((X >= q[0]) & (X < q[2]) & (Y >= q[1]) & (Y < q[3]))
        if 哪 == '沟': 底 = 沟层(b, '5_崖身')[t0:d0, l0:r0]; m &= (s == 沟层(b, 前)[t0:d0, l0:r0]).all(-1)      # 只要这一层的，压在它前头的地沿不动
        if 色 is not None: m &= 色(s[..., :3].astype(int))
        g[t0 + ay - y0:d0 + ay - y0, l0 + ax - x0:r0 + ax - x0][m] = s[m]; t = 新[t0:d0, l0:r0]
        if 哪 == '沟': t[m] = 底[m]
        elif 色 is None: t[m] = 0
        else:                                                      # 后头是土：同一行两边最近的那格抄过来，天空那一侧更近就是空的
            宽 = np.zeros((h, w), bool); 宽[t0:d0, l0:r0] = m
            for y, x in zip(*np.nonzero(宽)):
                for k in range(1, 40):
                    c = [q for q in (x - k, x + k) if 0 <= q < w and not 宽[y, q]]
                    if c: 新[y, x] = 原[y, c[0]]; break
    return g
def 比(s): r = np.maximum(s[..., 0], 1); return s[..., 0], s[..., 1] / r, s[..., 2] / r
def 是(s, *色): v = s[..., 0] * 65536 + s[..., 1] * 256 + s[..., 2]; return np.isin(v, [int(c, 16) for c in 色])
def 秆色(s):
    """背后是沙坡：秆子是偏黄的褐，坡是浅的、红的或者发粉的"""
    r, g, b = 比(s); return (r < 0x8c) & ((r < 0x50) | (g > .5) & (b < .5) & ((r <= 0x78) | (g > .66)) | 是(s, '77533f', '8b6850', '623e30'))
def 坑秆色(s): r, g, b = 比(s); return (r < 0x48) | 是(s, 'f7c795') | (g >= .49) & (b < .40) & ~是(s, '6c3729') | (g > .7) & (b < .55)      # 背后是坑壁：坑壁发红，秆子发黄，边上一圈亮
class 集:
    def __init__(s): s.q = []
    def 放(s, a): s.q.append(a); return len(s.q) - 1
    def 拼(s, 宽=360):
        位 = {}; x = y = 行 = 0
        for i in sorted(range(len(s.q)), key=lambda i: -s.q[i].shape[0]):
            h, w = s.q[i].shape[:2]
            if x + w + 1 > 宽: x, y, 行 = 0, y + 行 + 1, 0
            位[i] = (x, y); x += w + 1; 行 = max(行, h)
        o = np.zeros((y + 行, 宽, 4), np.uint8)
        for i, (x, y) in 位.items(): h, w = s.q[i].shape[:2]; o[y:y + h, x:x + w] = s.q[i]
        return o, lambda i: [*位[i], s.q[i].shape[1], s.q[i].shape[0]]
T, 件 = 集(), []
def 剪(g, x, y): v, u = np.flatnonzero(g[..., 3].any(1)), np.flatnonzero(g[..., 3].any(0)); return g[v[0]:v[-1] + 1, u[0]:u[-1] + 1], [int(x + u[0]), int(y + v[0])]
def 沟框(x0, y0, x1, y1): return (x0 + G[0], y0 + G[1], x1 + G[0], y1 + G[1])
def 种(名, 层, 哪, 脚, 丛, 色=None):
    """长在地里的一排。丛 = [(框, 除, 晃一个来回的秒数, 她带多少格, 停得多快, 风里多少格)…]"""
    bits = []
    for 框, 除, 秒, 推, 停, 风 in 丛: g, at = 剪(取(哪, 框, 除, 色), *框[:2]); bits.append(dict(cell=T.放(g), at=at, period=秒 * 1.6, freq=round(1 / 秒, 2), push=推, damp=停, blow=风))
    件.append(dict(type='rooted', name=名, layer=层, foot=脚, bits=bits))
def 吊(名, 层, 哪, 挂, 响=None):
    """挂 = [(画法, 框, 拴在哪一行（叶 = 哪一列）, 晃一个来回几秒, 她带多少格, 风里多少格)…]"""
    bits = []
    for i, (法, 框, 拴, 秒, 多, 风) in enumerate(挂):
        g, at = 剪(取(哪, 框, 前='7_前排'), *框[:2]); h, w = g.shape[:2]; bits.append(dict(kind=法, cell=T.放(g), at=at, hold=拴, long=(at[0] + w if 法 == '叶' else at[1] + h) - 1 - 拴, period=秒, most=多, blow=风, late=round(.09 * i, 2), **({'sound': 响} if 响 else {})))
    件.append(dict(type='dangle', name=名, layer=层, bits=bits))
f = lambda x, y, w, h: 沟框(x, y, x + w, y + h)
许 = {}                                                              # 哪一块有意和原图差几格
def 收(夹):
    图_, 在 = T.拼(); O.mkdir(parents=True, exist_ok=True); [(O / d).mkdir(exist_ok=True) for d in ('抠', '原')]
    for d in 件:
        for g in d['bits']: g['cell'] = 在(g['cell'])
        for q in d.get('dips', {}).values(): q['cells'] = [在(c) for c in q['cells']]
        for g in d['bits']: g.update(eve=[在(c) for c in g['eve']]) if 'eve' in g else None
        for q in (g['lamp'] for g in d['bits'] if 'lamp' in g):
            if 'fire' in q: q['fire']['cells'] = [在(c) for c in q['fire']['cells']]; q['glow']['body'] = [在(c) for c in q['glow']['body']]
            q['glow']['cells'] = [[在(c) for c in r] for r in q['glow']['cells']]
    for k in [k for k, (新, 原, _) in 图们.items() if np.array_equal(新, 原)]: del 图们[k]      # 只看过、没抠的
    for (b, l), (新, 原, at) in 图们.items():                       # 抠过的 + 停着的零件 = 原图，差一格都不许
        o = 新.copy()
        for d in 件:
            for g in d['bits']:
                if d.get('图层', d['layer']) != l or d.get('块') and b not in d['块']: continue
                x, y, w, h = g['cell']; X, Y = g['at'][0] - at[0], g['at'][1] - at[1]; l0, t0, r0, d0 = max(X, 0), max(Y, 0), min(X + w, o.shape[1]), min(Y + h, o.shape[0])
                if l0 < r0 and t0 < d0: s = 图_[y + t0 - Y:y + d0 - Y, x + l0 - X:x + r0 - X]; k = s[..., 3] > 0; o[t0:d0, l0:r0][k] = s[k]
        错 = int((o != 原).any(-1).sum()); print(b, l, '抠掉', int((新 != 原).any(-1).sum()), '格；停着和原图差', 错); assert 错 == 许.get(b, 0) or '看' in sys.argv
        名 = f"{b}_{l.replace('/', '_')}.png"; Image.fromarray(新).save(O / '抠' / 名, optimize=True); Image.fromarray(原).save(O / '原' / 名, optimize=True)
    Image.fromarray(图_).save(O / '图.png', optimize=True)
    (O / '件.json').write_text(json.dumps({'_说明': '云/tools/sand_town/擦过去/ 出的，别手改。坐标 = 镇坐标', 'corner': [0, 0], 'layers': sorted({d['layer'] for d in 件}), 'things': 件}, ensure_ascii=False, indent=1)); print(len(件), '件', sum(len(d['bits']) for d in 件), '样；图', 图_.shape)
    if '装' in sys.argv:
        t = S / f'art/newlook/踩上去会动/{夹}'; t.mkdir(parents=True, exist_ok=True); [(t / n).write_bytes((O / n).read_bytes()) for n in ('图.png', '件.json')]
        for b, l in 图们: (S / f'art/newlook/areas/{b}/{l}.png').write_bytes((O / '抠' / f"{b}_{l.replace('/', '_')}.png").read_bytes())
        print('装好了，要导入')
# ---- 凉沟
葱 = (.42, 3.6, .17, .9); 叶 = (.62, 3., .17, .7); 菜 = (.5, 2., .19, .5); 架 = (1.15, 3.6, .12, 1.3); 麦 = (.55, 3.6, .15, 1.2)      # 秒数、她带几格、停得多快、风里几格
种('葱家顶的葱', 'main', '沟', 934 + G[1], [(沟框(a, 906, b, 934), (), *葱) for a, b in ((2306, 2342), (2342, 2380), (2380, 2422), (2422, 2480))])
种('菜台_上', 'main', '沟', 933 + G[1], [(f(1130, 914, 54, 18), (), *菜), (f(1225, 901, 46, 30), (), *叶), (f(1271, 880, 32, 54), (), *架), (f(1303, 880, 27, 54), (), *架), (f(1330, 916, 49, 16), (), *菜)])
种('菜台_中', 'main', '沟', 1085 + G[1], [(f(1117, 1070, 53, 15), (), *菜), (f(1170, 1024, 9, 61), (), *架), (f(1197, 1024, 28, 61), (), *架), (f(1225, 1064, 50, 21), (), *叶)])
种('菜台_下', 'main', '沟', 1244 + G[1], [(f(1123, 1192, 34, 52), (), *架), (f(1157, 1192, 36, 52), (), *架), (f(1214, 1216, 30, 28), (), *叶), (f(1244, 1214, 35, 30), (), *麦), (f(1279, 1222, 63, 22), (), *菜), (f(1383, 1192, 27, 52), (), *架), (f(1410, 1192, 25, 52), ((1435 + G[0] - 1, 0, 9999, 9999),), *架)])
吊('洗衣台晾的', 'main', '沟', [('布', f(1982, 1719, 26, 42), 1720 + G[1], 1.3, 5.5, 2.2), ('布', f(2029, 1723, 32, 32), 1724 + G[1], 1.0, 4.5, 1.8), ('布', f(2061, 1723, 12, 26), 1724 + G[1], .8, 3.5, 1.6), ('布', f(2080, 1721, 33, 55), 1722 + G[1], 1.8, 6.5, 2.2), ('布', f(2113, 1718, 33, 36), 1720 + G[1], 1.05, 4.5, 1.8)])
吊('桥边晾的', 'main', '沟', [('布', f(1693, 1636, 20, 38), 1636 + G[1], 1.25, 5, 2.2), ('布', f(1713, 1636, 33, 30), 1636 + G[1], .95, 4, 1.8), ('布', f(1747, 1636, 31, 42), 1636 + G[1], 1.4, 5.5, 2.2), ('布', f(1783, 1636, 18, 32), 1636 + G[1], .85, 3.5, 1.6)])
# ---- 暗渠上头那条路
D = lambda b, x0, y0, x1, y1: (AT[b][0] + x0, AT[b][1] + y0, AT[b][0] + x1, AT[b][1] + y1)
吊('汲水杆的钩子', 'cliff', 's3', [('摆', D('sand_qu_s3', 1034, 274, 1048, 366), AT['sand_qu_s3'][1] + 274, 2.3, 7., 2.2)], ['tools_clink', -26, .85])
秆 = (.85, 4., .10, 1.4)
for 名, 哪, b, 脚, 框们 in (('高粱杆_西', 's1', 'sand_qu_s1', 434, ((62, 384, 86, 435), (86, 384, 104, 435))), ('高粱杆_东', 's1', 'sand_qu_s1', 435, ((588, 402, 608, 435), (608, 402, 626, 435))), ('高粱杆_井边', 's3', 'sand_qu_s3', 415, ((578, 380, 601, 415), (601, 380, 617, 415))), ('高粱杆_井边东', 's4', 'sand_qu_s4', 425, ((3, 394, 24, 425),))):
    种(名, 'cliff', 哪, AT[b][1] + 脚, [(D(b, *q), (), *秆) for q in 框们], None if 哪 == 's4' else 秆色)
# ---- 镇西
种('坑里的高粱', 'cliff', '坑', AT['sand_zhenxi'][1] + 550, [(D('sand_zhenxi', 1806, 502, 1846, 550), (), .9, 4., .10, .4)], 坑秆色)
吊('装车台的旗', 'lower', '台', [('叶', D('sand_zhenxi', 758, 314, 784, 341), AT['sand_zhenxi'][0] + 757, 1.0, 5., 2.4), ('叶', D('sand_zhenxi', 844, 310, 861, 344), AT['sand_zhenxi'][0] + 843, 1.35, 4.5, 1.8), ('叶', D('sand_zhenxi', 910, 318, 937, 339), AT['sand_zhenxi'][0] + 909, 1.1, 5., 2.2)])
if __name__ == '__main__': 收('擦过去')
