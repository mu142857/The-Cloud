"""几位要的手势（12-25，sand-lift 要的）：穿山甲 18 弹火星 spark；三位摊主收着摊回她一下 shut：鼾叔只抬一根指头，尺叔叠好布再摆手指天，脆哥拿菜叶挡着摇头。
从装着的那份拿全部格子，新的接在最后面，别的格子一个像素不动。
  python3 -B shou.py 看 图.png 倍 / 动 图.gif 倍 / 查 / 出      写到 art/characters/_新设计/正式/手势/<谁>/"""
import sys, json, numpy as np; from PIL import Image, ImageDraw
_V = sys.argv[:]; sys.argv = _V[:1]
import dong as D, pai5 as P5, tou as T, mian as M_; from pathlib import Path; from scipy import ndimage as ndi
from kit import *; from formal import v, lm, rot; K = P5.K
OUT = Path(__file__).resolve().parents[2]/'art/characters/_新设计/正式/手势'; W = dict(lin='sand_crowd_18', han='sand_potseller', chi='sand_clothseller', cui='sand_greens'); BASE = dict(lin=21, han=20, chi=29, cui=20)      # 装过以后再跑：只拿原来那几格，新的重接，不会接两遍
# ── 穿山甲：两根大爪子。捏着 = 尖对尖夹住一粒火星；弹开 = 爪子朝上散开
def pinch(s, H):
    x, y = H; lm(s, f'{x+.4},{y-1},1.3 {x+2.6},{y-2.8},1.1 {x+4},{y-1.6},.7', P5.PAN[1:5], 2); lm(s, f'{x+.6},{y+.6},1.2 {x+2.6},{y+.8},1 {x+4},{y-.6},.7', P5.PAN[:4], 2)
    X, Y = int(round(x+4)), int(round(y-1.4)); s.px(X, Y-1, 'c./.c', {'c': P5.SCB[0]}); s.px(X+1, Y-1, 'e', {'e': '#ffd27a'})
def flick(s, H):
    x, y = H
    for (a, c), (e, f), R in (((2.4, .2), (4.6, -1), P5.PAN[:4]), ((1.8, -2.4), (3.8, -4.8), P5.PAN[1:5]), ((-.4, -2.8), (-.2, -5.6), P5.PAN[1:5])):
        lm(s, f'{x},{y},1.3 {x+a},{y+c},1.1 {x+e},{y+f},.8', R, 2); s.line(None, f'{x+e},{y+f} {x+e+(e > 1)*1.2},{y+f-1.4}', P5.SCB[0])
def upper(el, H):
    def f(s):
        a = s.at(39.6, 41.6); R = P5.PAN; P5.P.ARMS.append([a, el, H]); lm(s, f'{a[0]},{a[1]},2.7 {(a[0]+el[0])/2},{(a[1]+el[1])/2+.6},2.5 {el[0]},{el[1]},2.2', R, 3, sh=R[0]); lm(s, f'{el[0]},{el[1]},2.2 {(el[0]+H[0])/2+.8},{(el[1]+H[1])/2},1.9 {H[0]},{H[1]},1.6', R[1:], 2, sh=R[0]); v(s, f'{H[0]-1.6},{H[1]+1} {H[0]-1.4},{H[1]-1.2} {H[0]+1},{H[1]-1.8} {H[0]+2.2},{H[1]} {H[0]+1},{H[1]+1.6}', R[1:], 2); return H
    return f
LIN = [dict(limb=upper((48.4, 45.6), (51.8, 39)), fing=pinch, le=-.6, tilt=-12), dict(limb=upper((51.6, 45), (56.4, 35.6)), fing=flick, le=-2.6, dy=-.4, tilt=-34)]
def lin():
    o = []
    for q in LIN: s = K.B(dict(q), {**P5.SAMPLE[17][1], 'sx': 1, 'sy': 1}); P5.lin(s); s.a[64:] = False; a = np.array(P5.rim(np.array(s.tidy().im()))); o.append((a, a))
    return o
# ── 三位摊主：手心朝她摆，再竖起一根指头。各是各的手
def limb(who, p, el, x, y, a, up=0):
    """举起来的那条胳膊连手，画在身子后头。原来那只远手收到身子背后，不然两只手叠在一起。el = 胳膊肘"""
    s = S(80, 68); q = lambda z: rot(z, a, x, y); J = lambda *P: q(' '.join(f'{x+p[0]},{y+p[1]}'+(f',{p[2]}' if len(p) > 2 else '') for p in P))
    R = dict(han=T.SKIN, chi=T.WORM, cui=T.TOAD)[who]; X, Y = p['head']; sh = {'han': (41, 42.6, 3), 'chi': (37+(X-40)*.45, 40+p.get('breath', 0), 3), 'cui': (41, Y+10.6, 3)}[who]; w = q(f'{x},{y+2.4}')
    T.arm(s, f'{sh[0]},{sh[1]},{sh[2]} {el[0]},{el[1]},2.5 {w},2', R[:4], 4); n = R[0]
    if who == 'han':          # 陆龟：厚墩子，三根短粗指头，指甲是浅的
        if up: lm(s, J((.6, -1.6, 1.8), (1, -4.8, 1.6), (1.2, -7, 1.3)), R[1:5], 2); s.line(None, J((.8, -8.4), (1.9, -8.2)), T.PLAS[4])
        for i, l in ((-2.4, 2), (2.8, 1.6)) if up else ((-2.6, 4), (.2, 5), (2.9, 4)): lm(s, J((i*.6, -1, 1.5), (i*1.15, -l, 1.35)), R[1:5], 2, sh=n); up or s.line(None, J((i*1.2-.4, -l-1.4), (i*1.2+.5, -l-1.4)), T.PLAS[4])
        m = v(s, J((-2.8, 2.4), (-3.3, -.4), (-1.8, -2), (1.8, -2), (3.3, -.2), (2.6, 2.4)), R[1:5], 3); s.line(m, J((-1.6, 1), (.2, 1.4), (1.8, .8)), n)
    if who == 'chi':          # 尺蠖：圆手，短指头
        for i, l in {1: ((-2.4, 1.8), (0, 7), (2.4, 1.6)), 2: ((3, 1.4), (-2.8, 6), (1.2, 7.4)), 3: ((-3.2, 5.4), (0, 7.2), (3.2, 5.6))}[up] if up else ((-2.9, 3.6), (-.2, 5.2), (2.6, 4.2)): lm(s, J((i*.6, -1, 1.25), (i*1.1, -l, 1.1)), R[1:], 2, sh=n)
        m = v(s, J((-2.4, 2.4), (-2.9, -.2), (-1.4, -1.8), (1.4, -1.8), (2.9, -.2), (2.2, 2.4)), R[1:5], 3); s.line(m, J((-1.4, .8), (.2, 1.2), (1.6, .6)), R[1])
    if who == 'cui':          # 树蛙：细指头，头上一个圆吸盘
        for i, l in ((-2.6, 2), (.4, 7.6), (3, 1.8)) if up else ((-4, 2.6), (-1.6, 5.6), (1.6, 5.8), (4.2, 3)): lm(s, J((i*.4, -.6, .95), (i*.8, -l*.7, 1.15 if l > 7 else .8), (i, -l, 1.7 if l > 7 else 1.5)), R[1:], 2, sh=n)
        v(s, J((-1.8, 2.4), (-2.3, -.4), (-.8, -1.9), (1.2, -1.9), (2.3, -.2), (1.7, 2.4)), R[1:5], 3)
    return s
def up_eyes(who, L, X, Y):
    """眼珠往上翻一格"""
    s = S(80, 68); X, Y = int(round(X)), int(round(Y)); W_, D_, G = '#fff0d6', '#2a1714', '#8a5a34'
    if who == 'chi': [s.px(x, Y-3, 'wgd/wdd/www', {'w': W_, 'd': D_, 'g': G}) for x in (X-1, X+5)]
    L.append(s); return L
NB = ((38, 51), (46.4, 49.6))                             # 尺叔叠好的那一小包搁在腿上，近手按着，摆完再拿起来
T.BITS[12] = lambda s: T.rag(s, '46.6,48.6! 52,48 57.6,48.8! 58.2,51 57.2,53.4! 52,54 46.8,53.4!', [('46.8,51.2 52,51.6 57.6,51', 1)])
LF = dict(far=((44, 51), (50, 47)), item=None)
P_ = dict(
 han=[dict(head=(44, 35), hat=.7, eyes='-', tilt=5, sg=((51, 50), 55.6, 46, 30, 1)), dict(head=(43.6, 32.4), hat=.1, eyes='s', tilt=-3, breath=-.3, sg=((52.4, 48.6), 57.8, 40.6, 4, 1)),
      dict(head=(44.4, 37), hat=1.1, eyes='-', tilt=10, breath=.2, sg=((52.3, 48.9), 58, 41.2, 9, 1)), dict(head=(44.4, 39), hat=1.5, eyes='-', tilt=14, mouth=1, breath=.6, sg=((51.8, 49.8), 57.6, 44, 26, 1)), dict(head=(44.4, 40.2), hat=1.8, eyes='-', tilt=18, mouth=1, breath=.8, sg=((50.4, 50.6), 55.4, 47.4, 50, 1))],
 chi=[dict(near=NB, bit=12, eyes='^', brow=1, feel=.4, breath=-.3, far=((48, 48), (55, 47))), dict(near=NB, bit=12, eyes='o', brow=1, feel=.6, sway=.4, chew=1, sg=((50.4, 46), 56.4, 35.6, -22)), dict(near=NB, bit=12, head=(40.3, 27.2), eyes='o', brow=1, chew=1, sg=((51.2, 46), 58.6, 34.8, 2)), dict(near=NB, bit=12, head=(40.6, 27.6), eyes='s', feel=-.6, sway=-.4, breath=.4, sg=((51.4, 46.4), 60, 36.8, 26)),
      dict(near=NB, bit=12, head=(39.2, 26), eyes='o', brow=1, feel=1, breath=-.4, chew=1, sg=((52, 43.6), 56.8, 28, 3, 1), lift=1)],
 cui=[dict(LF, near=((39.4, 50), (48.6, 44.6)), big=(49.6, 44, 34, .8), eyes='O', mouth=3, leaf=.8, head=(38.4, 35), lean=-.4), dict(LF, near=((40, 50), (47, 44.4)), big=(46.4, 43.4, -2), eyes='-', mouth=0, leaf=-1, head=(38, 36.6), lean=-1),
      dict(LF, near=((40, 49.6), (47.4, 41.8)), big=(47, 40.8, 2), eyes='o', mouth=0, leaf=.6, head=(36.6, 34.6), lean=-1.4), dict(LF, near=((40, 49.6), (46.8, 41.6)), big=(46.4, 40.6, -1), eyes='o', turn=1, gaze=0, mouth=0, leaf=1.2, head=(37.4, 35), lean=-1.2), dict(LF, near=((40, 49.6), (46.2, 41.8)), big=(45.8, 40.8, -5), eyes='o', turn=2, mouth=0, leaf=-1, head=(37.6, 35.2), lean=-1.2)])
GRS = ['#2f4428', '#43592f', '#58703a', '#6f8648', '#8a9c5a', '#a9b678']
def bigleaf(x, y, a, k=1.):
    """正面朝外的一整片菜叶，(x, y) 是手捏着的梗。边是皱的，两边不一样宽"""
    s = S(80, 68); q = lambda z: rot(' '.join('%.2f,%.2f%s' % (x+float(b.rstrip('!').split(',')[0])*k, y+float(b.rstrip('!').split(',')[1])*k, (','+b.split(',')[2]) if b.count(',') > 1 else '') for b in z.split()), a, x, y)
    m = v(s, q('-1,-1 -4.6,-2.6 -6.6,-6 -5.8,-8 -7.4,-10.4 -5.6,-14 -3,-14.4 -1,-16.6 2,-15.4 5,-15.6 6.4,-12.4 5.8,-10 7.4,-7.4 5.4,-4.6 4.4,-2 1.2,-.8'), GRS[1:], 6, sh=T.TOAD[1])
    for z, c in (('.2,0 0,-6 .6,-13.6', 5), ('0,-4.4 -4.8,-8', 4), ('0,-4 4.4,-7', 4), ('.4,-8.6 -3.6,-12', 4), ('.4,-8 4,-11.6', 4), ('-4.4,-4.6 -5,-6.4', 1), ('4.4,-4 5.4,-6.6', 1), ('-2,-13 -1,-15.4', 1), ('2.6,-12 3,-14.6', 1), ('-3,-9.4 -5.6,-10.4', 1)): s.line(m, q(z), GRS[c])
    lm(s, q('0,-3,1 0,1.6,1.2 -.4,3.4,1'), GRS[3:], 1); return s
def seat(n):
    o = []
    for p in P_[n]:
        q = dict(p); g = q.pop('sg', None); up = q.pop('lift', 0); bl = q.pop('big', None); q.setdefault('head', dict(chi=(40, 27), cui=(39, 35)).get(n)); q.update(dict(far=((40, 48), (40, 50))) if g and n != 'chi' else {}); L = getattr(T, n)(q)
        if up: up_eyes(n, L, *q['head'])
        if g: L.insert(0, limb(n, q, *g))
        if bl: L.insert(-1, bigleaf(*bl))
        o.append(tuple(T.bake(L)))
    return o
def tip(a, at=(61.4, 29.4)):
    """中间那根爪子的尖：离该在的地方最近、有颜色的那一点"""
    ys, xs = np.where(a[..., 3] > 0); k = np.argmin((xs-at[0])**2+(ys-at[1])**2); return [int(xs[k]), int(ys[k])]
def new(n):
    """回来 (装着的 json, 全部格子 [(素, 带光)])"""
    w = W[n]; j, C = D.load(w); C = [np.array(q) for q in C]; p = D.P[0]/w/f'{w}_素.png'; raw = C
    if p.exists(): im = Image.open(p).convert('RGBA'); c = j['cols']; raw = [np.array(im.crop((k % c*80, k//c*68, k % c*80+80, k//c*68+68))) for k in range(j['count'])]
    raw, C = raw[:BASE[n]], C[:BASE[n]]; [j.__setitem__(k, j[k][:BASE[n]]) for k in ('eyes', 'look') if k in j]
    if n in ('han', 'chi'):                                 # 这两位换了颜色（鼾叔皮偏暖、尺叔嘴灰白）：全部格子重出，轮廓一格不许变
        N0 = M_.tou.cells(n); assert len(N0) == len(C) and all((np.array(a)[..., 3] == q[1][..., 3]).all() for a, q in zip(C, N0)); raw, C = [q[0] for q in N0], [q[1] for q in N0]
    b = len(C); N = lin() if n == 'lin' else seat(n); L = list(zip(raw, C))+N; A = j['anims']
    if n == 'lin': A['spark'] = dict(frames=[5, b, b, b, b+1, b+1, 5, 5], loop=False, out=b+1, tip=tip(N[1][1]), note='点灯：捏着一粒火星收在下巴前头，仰头看着灯，往上一弹。out = 弹出去那一格，tip = 那一格爪尖在哪（格子里的像素）。0.8 秒')
    t = '收着摊的时候她来：%s。前后接 idle'
    if n == 'han': A['shut'] = dict(frames=[12, b, b]+[b+1]*5+[b+2]*3+[b+3]*2+[b+4]*2+[2, 1], loop=False, note=t % '半睁着一只眼，抬一根指头指天，指头还没放下就睡着了，手自己慢慢落下来'+'。拴线的手不动')
    if n == 'chi': A['shut'] = dict(frames=[8, 9, 9, 10, b, b+1, b+1, b+2, b+3, b+3, b+2]+[b+4]*5+[b, 10, 9], loop=False, note=t % '先把手里的布叠好搁在腿上，摆一下手，指指天，再把布拿起来')
    if n == 'cui': A['shut'] = dict(frames=[b, b+1, b+1, b+1, b+2, b+2, b+2, b+3, b+4, b+4, b+3, b+2, b+3, b+4, b+3, b+2, b, 0], loop=False, note=t % '拿菜叶子往脸前一挡，从叶子边上露一只眼睛，摇摇头')
    j['count'] = len(L); [j.__setitem__(k, (j[k]+[z]*len(L))[:len(L)]) for k, z in (('eyes', None), ('look', 0)) if k in j]
    if 'tops' in j: j['tops'] = [int(np.where(q[1][..., 3].any(1))[0][0]) for q in L]
    return w, j, L, p.exists(), b
def check(n):
    w, j, L, _, b = new(n); bad = 0; o = D.load(w)[1]; assert all((np.array(a)[..., 3] == q[1][..., 3]).all() if n in ('han', 'chi') else (np.array(a) == q[1]).all() for a, q in zip(o, L))
    for M in (T.ARMS, P5.P.ARMS): M.clear()
    lin() if n == 'lin' else seat(n)
    for a in [*T.ARMS, *P5.P.ARMS]:
        a = np.array(a); d = a[-1]-a[0]; l = np.hypot(*d); go = np.hypot(*np.diff(a, axis=0).T).sum(); up = np.degrees(np.arctan2(-d[1], abs(d[0])))
        if l > 10 and l/go > .9 and 15 < up < 80: print(w, '胳膊伸直斜举', a.round(1).tolist()); bad += 1
    for i in range(b, len(L)):
        a, q = L[i]; m = q[..., 3] > 0; ys, xs = np.where(m); r = []; lab, c = ndi.label(m, np.ones((3, 3))); z = sorted(int(k) for k in ndi.sum(m, lab, range(1, c+1)))[:-1]
        if set(np.unique(q[..., 3]))-{0, 255}: r.append('半透明')
        if ys.min() < 1 or xs.min() < 1 or xs.max() > 78: r.append(f'碰边 {xs.min()} {xs.max()}')
        if ys.max() != 63: r.append(f'脚底 {ys.max()}')
        if z: r.append(f'碎块 {z}')
        if ((a[..., 3] > 0) != m).any(): r.append('素的和带光的轮廓不一样')
        if n == 'lin' and i == b+1 and not m[j['anims']['spark']['tip'][1], j['anims']['spark']['tip'][0]]: r.append('tip 那一点是空的')
        if r: print(w, i, r); bad += 1
    print(w, b, '→', len(L), '格，毛病', bad); return bad
def out(n):
    w, j, L, two, b = new(n); d = OUT/w; d.mkdir(parents=True, exist_ok=True); c = j['cols']
    for k, x in ((1, ''), (0, '_素'))[:1+two]: o = Image.new('RGBA', (c*80, 68*-(-len(L)//c))); [o.paste(Image.fromarray(q[k]), (i % c*80, i//c*68)) for i, q in enumerate(L)]; o.save(d/f'{w}{x}.png')
    json.dump(j, open(d/f'{w}.json', 'w'), ensure_ascii=False, indent=1); print(w, len(L))
def strip(f, z):
    H = 64*z; o = Image.new('RGB', (10*74*z, H*4), D.BG)
    for r, n in enumerate(W):
        w, j, L, _, b = new(n); q = j['anims']['spark' if n == 'lin' else 'shut']['frames']; u = [0]+sorted(set(q), key=q.index)
        for i, k in enumerate(u[:10]): c = Image.fromarray(L[k][1]).crop((3, 2, 77, 66)).resize((74*z, H), 0); o.paste(c, (i*74*z, r*H), c)
    o.save(f)
if __name__ == '__main__':
    if _V[1] == '看': strip(_V[2], int(_V[3]))
    if _V[1] in ('查', '出'): assert not sum(check(n) for n in W)
    if _V[1] == '出': [out(n) for n in W]
    if _V[1] == '动':
        Q = [new(n) for n in W]; D.gif(_V[2], int(_V[3]), [(D.name(q[0], q[1]), q[1], [Image.fromarray(c[1]) for c in q[2]]) for q in Q], ['spark', 'shut', 'shut', 'shut'])
