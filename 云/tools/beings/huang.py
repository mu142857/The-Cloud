"""动起来第 1 轮（12-25）：平时站着、走着，让身上挂的东西晚一格到两格跟上，停下时再荡一下。大个、驼叔、路人03、顶姐、枯木、路人13、茶客16、盖盖。
原来的格号、动作名、格子大小、脚的位置不动。走路那 8 格原地重画；站着的过渡格接在图的最后面，只把 idle（大个还有 watch）里每次换姿势的头一格换成过渡格，总长不变。
  python3 -B huang.py 比 [谁…]                 和现在的（装着的，或审过等着装的）比：哪几格变了、脚对不对、有没有掉渣
  python3 -B huang.py 看 图.png 倍 谁 [格…]    旧的在上，新的在下
  python3 -B huang.py 出 [谁…]                 写到 art/characters/_新设计/正式/平时动作/<谁>/"""
import sys, json, os, numpy as np; from PIL import Image; from scipy import ndimage as ndi
_Q = sys.argv[:]; sys.argv = ['x', 'no']
import si, lian, ping, pai3 as P3, pai4 as P4, pai5 as P5, pai as PA, tou as T, ju as J, crowd as K, dong8 as E8
W = dict(daz='sand_sentry', tuo='sand_porter', mo='sand_crowd_03', ding='sand_crowd_08', mu='sand_crowd_05', duo='sand_crowd_13', dai='sand_crowd_16', gai='sand_gaigai')
Z = '../../art/characters/_新设计/正式/平时动作'
def P(le=0, dy=0, was=None, sw=(0, 0), **k): return dict(le=le, dy=dy, was=was or (le, dy), swing=sw, **k)
# 路人共用的过渡格。was = 上一格身子在哪，挂着的东西还留在那儿；sw = 荡出去几像素；hl hd = 头比身子早到、晚到
CROWD = dict(停1=P(.8, 1.3, (2, .2), (2.2, .9), hl=.5, hd=.4), 停2=P(-.3, .4, (.4, .8), (-1.5, -.4), hl=-.4), 沉=P(0, .5, (0, 0), (0, -.3), hd=-.5), 起=P(0, .3, (0, .8), (0, .6), hd=.5),
             探=P(1.8, .7, (0, 0), (-1.4, 0), hl=1.3), 收=P(1.6, .6, (4, 1.4), (1.5, 0), hl=-.8, e='-'), 回头=P(-.7, .2, (0, .6), (.9, 0), bk=.5), 转回=P(.4, .3, (-1.4, 0), (-1.5, .2), hl=.4))
def trans(F, n):
    """[0,0,2,2,2,…] → 每次换姿势，新姿势的头一格换成过渡格。n = {名字: 格号}。只有一格的不换；总长不变"""
    o = list(F); o[1:3] = n['停1'], n['停2']
    for i in range(3, len(F)):
        a, b = F[i-1], F[i]
        if a == b or i+1 >= len(F) or F[i+1] != b: continue
        k = {(0, 1): '沉', (4, 1): '沉', (1, 0): '起', (0, 2): '探', (1, 2): '探', (3, 0): '收', (2, 0): '收', (0, 4): '回头', (1, 4): '回头', (4, 0): '转回'}.get((a, b))
        if k: o[i] = n[k]
    return o
HD = dict(jar='head')
DING = dict(停1=dict(HD, hip=(34.6, 50.9), neck=(36.4, 39.4), skirt=-1.7, leaf=1.6), 停2=dict(HD, hip=(34.2, 50.3), neck=(35.2, 38.7), skirt=1.4, leaf=-1.2), 沉=dict(HD, hip=(34.4, 50.1), neck=(35.6, 38.9), leaf=-.6, skirt=.3), 起=dict(HD, hip=(34.4, 50.4), neck=(35.6, 38.5), leaf=.8, skirt=-.3),
            探=dict(HD, neck=(36.9, 38.6), skirt=1.2, leaf=-1.4, eyes='s'), 收=dict(HD, neck=(36.4, 39), skirt=-1.3, leaf=1.4, eyes='-'), 回头=dict(HD, neck=(35, 38.5), skirt=-1, leaf=1, eyes='-'), 转回=dict(HD, neck=(35.4, 38.5), skirt=1, leaf=-1))
N1 = ((30, 27.6), (26.4, 38.8), (37, 41.8))
DAZ = dict(停1=dict(dy=1.2, sag=-.6, sway=-1.9, tail=-2.2, head=(44.6, 20.8), tilt=8, near=((30, 27.6), (26, 39), (37, 42.2)), ear=-6), 停2=dict(dy=.7, sag=1.5, sway=1.4, tail=.4, head=(44, 21), tilt=7, near=((30, 27.6), (26.2, 38.8), (37, 42)), ear=12), 停3=dict(dy=.1, sag=.2, sway=-.7, tail=1.4, tilt=6),
           沉=dict(dy=.5, sag=-.3, head=(44, 20.1), near=((30, 27.6), (26.5, 38.4), (37, 41.4)), sway=.4), 起=dict(dy=.4, sag=.9, head=(44, 20.8), near=((30, 27.6), (26.4, 38.4), (37, 41.4)), sway=-.4),
           甩=dict(tail=2.6, ear=-30, sway=.3), 甩2=dict(tail=-1.8, ear=16, dy=.2, shut=1))
TUO = dict(停1=dict(dy=1.2, k=.7, head=(57.8, 27.6), tilt=7, bask=(.6, -1.4, 2.6), hop=.9, sway=-1.6, tail=-1.6, near=((39.8, 46.6), (47.8, 43))), 停2=dict(dy=2.1, k=1.2, head=(57, 29.4), tilt=9, shut=1, lip=1, bask=(0, 1, -1.8), sway=1.3, tail=.6, near=((39.4, 47.4), (47.4, 42.6)), far=((49, 46.4), (53, 41.6))), 停3=dict(dy=.9, k=.4, head=(56.8, 28.2), tilt=6, lip=.3, bask=(0, .3, 1), sway=-.6, tail=1.5),
           沉=dict(dy=.6, head=(57, 27.2), tilt=6, bask=(0, -.6, -.3), lip=.4, sway=.3), 起=dict(dy=.5, head=(56.7, 28.4), tilt=8, bask=(0, .7, .6), lip=.2, sway=-.3), 甩=dict(ear=-26, tail=2.6, dy=.2), 甩2=dict(ear=14, tail=-1.6, shut=1))
CELLS = {}
def cells(n):
    """[(素, 带光)]，过渡格在后头；和过渡格的 {名字: 第几格}"""
    if n in CELLS: return CELLS[n]
    c = si.clean
    if n in ('daz', 'tuo', 'ding'):
        f, Q, X = {'daz': (T.daz, T.DAZ, DAZ), 'tuo': (J.tuo, J.TUO, TUO), 'ding': (T.ding, None, DING)}[n]; A = [T.bake(f(q)) for q in Q] if Q else list(T.cells('ding')); B_ = [T.bake(f(q)) for q in X.values()]
    elif n == 'gai':
        R, L = si.cells('gai'); A = list(zip(R, L)); g = P3.gai_ns(); _, v_ = K.SAMPLE[13]; X = CROWD; B_ = []
        for q in X.values(): s = g['B'](q, {**v_, 'R': P3.GNU, 'mv': K.MV_GAI}); g['nut'](s); a = np.array(s.tidy().im()); B_.append((a, T.lit(a, 1, a[..., 3] > 0)))
    else:
        M, i = {'mo': (P5, 2), 'duo': (P4, 12), 'dai': (P4, 15), 'mu': (None, 4)}[n]; X = CROWD
        if n == 'mu': A = si.cells('mu')[0]; f, V = si.STR['mu'][1], K.SAMPLE[si.STR['mu'][3]][1]; S_, rim = PA.B, PA.rim
        else: A = (M.bake5 if n == 'mo' else M.bake4)(n)[0]; f, _h, i = {'mo': getattr(P5, 'ST5', {}), 'duo': P4.ST4, 'dai': P4.ST4}[n][n][1:4]; V = K.SAMPLE[i][1]; S_, rim = M.B, M.rim
        B_ = []
        for q in X.values(): s = S_(dict(q), V); f(s); s.a[64:] = False; B_.append(rim(np.array(s.tidy().im())))
        B_ = lian.FIX(W[n][-2:], [*map(c, A)]+[*map(c, B_)]) if n != 'mu' else [*map(c, A)]+lian.FIX('05', [c(A[0])]+[*map(c, B_)])[1:]
        A = [(a, a) for a in B_[:len(A)]]; B_ = [(a, a) for a in B_[len(A):]]
    CELLS[n] = [(c(a), c(b)) for a, b in A+B_], {k: len(A)+i for i, k in enumerate(X)}; return CELLS[n]
def anims(n, j, N):
    A = j['anims']; F = A['idle']['frames']
    if n == 'daz':
        a, b, c, d, e, x, y = (N[k] for k in DAZ); A['idle']['frames'] = [0, 0, d, 1, 1, 1, 1, e, 0, 0, 0, 0]      # 站着喘：原来两格来回，一共还是 1.2 秒
        w = A['watch']['frames']; w[:18] = [0, 0, d, 1, 1, 1, 1, e, 0, 0, x, y, 0, d, 1, 1, e, 0]; A['settle'] = dict(frames=[a, b, c], loop=False, note='走过来刚站住：肚皮、围布、尾巴晚一格荡过去再荡回来。要接在 walk 后头放一遍，不接也不影响')
    elif n == 'tuo':
        a, b, c, d, e, x, y = (N[k] for k in TUO); A['idle']['frames'] = [0, a, b, c, 0, d, 1, 1, e, 0, 0, x, y, d, 1, 1, 1, e]
    else: A['idle']['frames'] = trans(F, N)
    A['idle']['note'] += '。换姿势那一格，挂着的东西晚一格跟上'
def make(n):
    w = W[n]; j, O = ping.load(w, 1 if n == 'gai' else True) if 0 else OLD(n); C, N = cells(n); j = json.loads(json.dumps(j)); k0 = j['count']; assert len(C) == k0+len(N), (len(C), k0); anims(n, j, N); j['count'] = len(C)
    for k, z in (('eyes', None), ('look', 0)):
        if k in j: j[k] = j[k]+[z]*len(N)
    if n == 'daz': T.EYE.clear(); [T.daz(q) for q in DAZ.values()]; j['eyes'][k0:] = list(T.EYE); T.EYE.clear(); [T.daz(q) for q in T.DAZ[15:23]]; j['eyes'][15:23] = list(T.EYE)
    if 'tops' in j: j['tops'] = [int(np.where(q[1][..., 3].any(1))[0][0]) for q in C]
    return j, O, C
def OLD(n):
    """拿来比的旧图：审过等着装的优先，再是装着的；不看这轮自己出的"""
    return ping.load(W[n], False if not os.path.exists(f'../../art/characters/_新设计/正式/重画/{W[n]}') else 2)
foot = lambda a: (lambda y, x: (int(y.max()), int(x[y == y.max()].min()), int(x[y == y.max()].max())))(*np.nonzero(a[..., 3]))
def crumbs(a): l, c = ndi.label(a[..., 3] > 0, np.ones((3, 3))); return sorted(int(z) for z in ndi.sum(a[..., 3] > 0, l, range(1, c+1)))[:-1]
def cmp(n):
    j, O, C = make(n); d = [i for i, a in enumerate(O) if (si.clean(a) != C[i][1]).any()]; bad = []
    for i, (_, b) in enumerate(C):
        p = foot(O[i] if i < len(O) else O[0]); q = foot(b); xs = np.nonzero(b[..., 3])[1]
        if p[0] != q[0] or abs(p[1]-q[1]) > 2 or abs(p[2]-q[2]) > 2: bad.append((i, '脚', p, q))
        if set(np.unique(b[..., 3]))-{0, 255} or xs.min() < 1 or xs.max() > 78 or b[0, :, 3].any(): bad.append((i, '半透明或碰边'))
        if len(crumbs(b)) > len(crumbs(O[i] if i < len(O) else O[0])): bad.append((i, '掉渣', crumbs(b)))
    print(n, W[n], len(O), '→', len(C), '变了的旧格', d, '毛病', bad); return bad
if __name__ == '__main__':
    if _Q[1] == '比': [cmp(n) for n in _Q[2:] or W]
    if _Q[1] == '看':
        z, n = int(_Q[3]), _Q[4]; j, O, C = make(n); F = [int(k) for k in _Q[5:]] or [15+i for i in range(8)]; A0 = OLD(n)[0]['anims']
        rows = [[O[i] for i in F], [C[i][1] for i in F]] if not _Q[5:] or _Q[5].isdigit() else 0; o = Image.new('RGB', (len(F)*62*z, 2*68*z), '#b98f73')
        for h, r in enumerate(rows):
            for k, a in enumerate(r): q = Image.fromarray(a[:, 9:71].copy()).resize((62*z, 68*z), 0); o.paste(q, (k*62*z, h*68*z), q)
        o.save(_Q[2])
    if _Q[1] == '出':
        for n in _Q[2:] or W:
            assert not cmp(n), n; j, O, C = make(n); w = W[n]; c = j['cols']; d = f'{Z}/{w}'; os.makedirs(d, exist_ok=True)
            for k, x in ((1, ''), (0, '_素')):
                if not os.path.exists(f'{si.G}{w}/{w}{x}.png'): continue
                o = Image.new('RGBA', (c*80, 68*-(-len(C)//c))); [o.paste(Image.fromarray(q[k]), (i % c*80, i//c*68)) for i, q in enumerate(C)]; o.save(f'{d}/{w}{x}.png')
            json.dump(j, open(f'{d}/{w}.json', 'w'), ensure_ascii=False, indent=1); print('写了', d)
