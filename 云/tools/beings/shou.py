"""几位要的手势（12-25，sand-lift 要的）：穿山甲 18 弹火星 spark；三位摊主收着摊摆手、指天 shut。
从装着的那份拿全部格子，新的接在最后面，别的格子一个像素不动。
  python3 -B shou.py 看 图.png 倍 / 动 图.gif 倍 / 查 / 出      写到 art/characters/_新设计/正式/手势/<谁>/"""
import sys, json, numpy as np; from PIL import Image, ImageDraw
_V = sys.argv[:]; sys.argv = _V[:1]
import dong as D, pai5 as P5, tou as T; from pathlib import Path; from scipy import ndimage as ndi
from kit import *; from formal import v, lm, rot; K = P5.K
OUT = Path(__file__).resolve().parents[2]/'art/characters/_新设计/正式/手势'; W = dict(lin='sand_crowd_18', han='sand_potseller', chi='sand_clothseller', cui='sand_greens')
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
        for i, l in ((-2.4, 1.8), (0, 7), (2.4, 1.6)) if up else ((-2.9, 3.6), (-.2, 5.2), (2.6, 4.2)): lm(s, J((i*.6, -1, 1.25), (i*1.1, -l, 1.1)), R[1:], 2, sh=n)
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
P_ = dict(
 han=[dict(head=(43.6, 31), hat=-.3, eyes='s', tilt=-2, sg=((51.6, 47), 58.6, 37.4, -16)), dict(head=(43.8, 31.4), hat=-.2, eyes='s', tilt=1, mouth=1, breath=.3, sg=((51.4, 47.6), 60, 38.4, 24)),
      dict(head=(43, 29.6), hat=-.8, eyes='o', tilt=-14, breath=-.4, sg=((52.4, 45.4), 57, 31.6, 4, 1))],
 chi=[dict(near=((38, 50), (46, 48)), eyes='o', chew=0), dict(near=((38, 50), (46, 48)), eyes='o', brow=1, feel=.6, sway=.4, chew=1, sg=((50.4, 46), 56.6, 35.4, -22)), dict(near=((38, 50), (46, 48.4)), head=(40.6, 27.4), eyes='s', feel=-.6, sway=-.4, breath=.4, sg=((51.4, 46.4), 59.4, 36.4, 24)),
      dict(near=((38, 50), (46, 48)), head=(39.4, 26.4), eyes='o', brow=1, feel=1, breath=-.4, chew=1, sg=((52, 43.6), 56.8, 28, 3, 1), lift=1)],
 cui=[dict(eyes='o', mouth=0, leaf=.5, sg=((52.4, 49), 58.4, 38.6, -20)), dict(eyes='s', mouth=3, leaf=-.5, head=(39.2, 35.3), sg=((53, 49), 61.4, 39, 24)), dict(head=(38.2, 34.2), lean=-.6, eyes='o', gaze=0, mouth=1, leaf=-1, sg=((54, 46.4), 58.6, 31.4, 4, 1))])
def seat(n):
    o = []
    for p in P_[n]:
        q = dict(p); g = q.pop('sg', None); up = q.pop('lift', 0); q.setdefault('head', dict(chi=(40, 27), cui=(39, 35)).get(n)); q.update({} if n == 'chi' else dict(far=((40, 48), (40, 50)))); L = getattr(T, n)(q)
        if up: up_eyes(n, L, *q['head'])
        if g: L.insert(0, limb(n, q, *g))
        o.append(tuple(T.bake(L)))
    return o
def swing(w1, w2, pt, a, m, z): return [a, w1, w1, w2, w2, w1, w1, w2, w2, m]+[pt]*5+[z]
def tip(a, at=(61.4, 29.4)):
    """中间那根爪子的尖：离该在的地方最近、有颜色的那一点"""
    ys, xs = np.where(a[..., 3] > 0); k = np.argmin((xs-at[0])**2+(ys-at[1])**2); return [int(xs[k]), int(ys[k])]
def new(n):
    """回来 (装着的 json, 全部格子 [(素, 带光)])"""
    w = W[n]; j, C = D.load(w); C = [np.array(q) for q in C]; p = D.P[0]/w/f'{w}_素.png'; raw = C
    if p.exists(): im = Image.open(p).convert('RGBA'); c = j['cols']; raw = [np.array(im.crop((k % c*80, k//c*68, k % c*80+80, k//c*68+68))) for k in range(j['count'])]
    b = len(C); N = lin() if n == 'lin' else seat(n); L = list(zip(raw, C))+N; A = j['anims']
    if n == 'lin': A['spark'] = dict(frames=[5, b, b, b, b+1, b+1, 5, 5], loop=False, out=b+1, tip=tip(N[1][1]), note='点灯：捏着一粒火星收在下巴前头，仰头看着灯，往上一弹。out = 弹出去那一格，tip = 那一格爪尖在哪（格子里的像素）。0.8 秒')
    t = '收着摊的时候她来：摆手两下，再指指天。1.6 秒，前后接 idle'
    if n == 'han': A['shut'] = dict(frames=swing(b, b+1, b+2, 8, 8, 12), loop=False, note=t+'。拴线的手不动')
    if n == 'chi': A['shut'] = dict(frames=swing(b+1, b+2, b+3, b, b, b), loop=False, note=t+f'。手里没有布；第 {b} 格是空着手坐着')
    if n == 'cui': A['shut'] = dict(frames=swing(b, b+1, b+2, 0, 0, 0), loop=False, note=t+'。菜叶子还攥在另一只手里')
    j['count'] = len(L); [j.__setitem__(k, (j[k]+[z]*len(L))[:len(L)]) for k, z in (('eyes', None), ('look', 0)) if k in j]
    if 'tops' in j: j['tops'] = [int(np.where(q[1][..., 3].any(1))[0][0]) for q in L]
    return w, j, L, p.exists(), b
def check(n):
    w, j, L, _, b = new(n); bad = 0; o = D.load(w)[1]; assert all((np.array(a) == q[1]).all() for a, q in zip(o, L))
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
    H = 64*z; o = Image.new('RGB', (6*74*z, H*4), D.BG)
    for r, n in enumerate(W):
        w, j, L, _, b = new(n); q = j['anims']['spark' if n == 'lin' else 'shut']['frames']; u = [0]+sorted(set(q), key=q.index)
        for i, k in enumerate(u[:6]): c = Image.fromarray(L[k][1]).crop((3, 2, 77, 66)).resize((74*z, H), 0); o.paste(c, (i*74*z, r*H), c)
    o.save(f)
if __name__ == '__main__':
    if _V[1] == '看': strip(_V[2], int(_V[3]))
    if _V[1] in ('查', '出'): assert not sum(check(n) for n in W)
    if _V[1] == '出': [out(n) for n in W]
    if _V[1] == '动':
        Q = [new(n) for n in W]; D.gif(_V[2], int(_V[3]), [(D.name(q[0], q[1]), q[1], [Image.fromarray(c[1]) for c in q[2]]) for q in Q], ['spark', 'shut', 'shut', 'shut'])
