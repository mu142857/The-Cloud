"""偷东西要用的两段（12-25，能偷的人一人一个样.md）：鼾叔睡沉、尺叔量布。接在 正式/说话/ 那版后头，旧格子一个不动。
  python3 -B shui.py 看 图.png han|chi [倍]    新格子一格格排开，上彩下去色
  python3 -B shui.py 查 / 出                  写到 art/characters/_新设计/正式/睡沉量布/<谁>/"""
import sys, json, os, numpy as np; from PIL import Image
_Q = sys.argv[:]; sys.argv = ['x', 'no']; sys.dont_write_bytecode = True
import tou as T
SRC = '../../art/characters/_新设计/正式/说话/'; DST = '../../art/characters/_新设计/正式/睡沉量布/'; W = dict(han='sand_potseller', chi='sand_clothseller')
FAR = dict(far=((49, 52), (56, 53.4)))
SHUI = [ # 0 往前塌到一半　1～4 睡沉：整条脖子软下来，下巴搁在松开的膝盖和手背上；鼻泡从小吹到大，再瘪回去
    dict(head=(50.6, 43.4), tilt=20, hat=1.4, slump=13, breath=.5, far=((48, 51.8), (54, 52))),
    dict(head=(56.4, 47.4), tilt=6, hat=1.6, slump=25, breath=0, bub=1, **FAR), dict(head=(56.4, 47.4), tilt=6, hat=1.7, slump=25, breath=-.6, bub=3, **FAR),
    dict(head=(56.4, 47.4), tilt=6, hat=1.7, slump=25, breath=-.9, bub=4, **FAR), dict(head=(56.4, 47.4), tilt=6, hat=1.7, slump=25, breath=-.5, bub=2, mouth=1, **FAR)]
# ═════ 尺叔量布：整个人背过去，只见后脑勺；布一只手拎着往下坠，另一只手拿木尺贴着布往下挪
from tou import S, v, lm, arm, bend, fist, tube, WORM, SHAWL, TRIM, LINEN, LIPW
RULER = ['#4a2a1c', '#7a4a2a', '#a87044']; RLEN = 18
def drape(P, sway=0, ln=30, wide=1., lift=0):                                 # 拎着一个点往下坠的布：褶从捏住的地方散开，下摆晚半拍
    s = S(80, 68); C = LINEN; at = lambda u, y: (P[0]+3.4*wide*min(1, max(0, y)/ln*2.4)+u*(1.6+7.4*min(1, max(0, y)/ln*1.9)**.7*wide)+sway*(y/ln)**2, P[1]+y*(1+0*u)+abs(u)*2.6*(1-y/ln)-lift*(y/ln)**2*(1+u))
    q = lambda *L: ' '.join('%.2f,%.2f' % at(u, y)+('!' if h else '') for u, y, h in ((*l, 0)[:3] for l in L))
    m = v(s, q((-1, -3.4, 1), (.2, -1.6), (1.2, -4, 1), (1, 3), (1, 10), (1.02, 20), (1.05, ln-1, 1), (.55, ln+1), (.1, ln-.6), (-.4, ln+1.2), (-1.06, ln, 1), (-1, 18), (-1, 8), (-1, 2)), LINEN[1:6], 7, bias=.13)
    s.cut(m, q((-.5, 7), (.1, 6), (.35, 14), (.3, 24), (-.2, 26), (-.55, 16)), C[5])
    for L, k in ((((.1, 1), (.45, 9), (.62, 18), (.6, ln)), 2), (((.2, 2), (.8, 8), (.95, 16)), 1), (((-.1, 1), (-.6, 8), (-.78, 17), (-.7, ln-3)), 2), (((0, 3), (-.12, 11), (.02, 19)), 3), (((-.2, ln-9), (-.14, ln-4), (-.16, ln)), 2)): s.line(m, q(*L), C[k])
    [s.line(m, q((-1, ln-2.2+z), (-.4, ln-.6+z), (.1, ln-2.2+z), (.55, ln-.6+z), (1, ln-2.6+z)), C[1]) for z in ((0, 1.2) if ln < 25 else (0,))]                                    # 卷了边的下摆，比布厚
    e = m & ~np.roll(m, -1, 1); y = np.arange(68)[:, None]; s.rgb[e & (y > P[1]+4) & (y < P[1]+17)] = T.hexc(C[6]); return s, at
def ruler(x, y, tilt=0):                                                      # 木尺：两格宽，磨亮的一边，头上包一小截铜；往下伸的那一头亮，伸出布边才看得见
    s = S(80, 68)
    for k in range(RLEN):
        u = int(round(x+tilt*k/RLEN)); w = int(round(y+k)); s.px(u, w, 'abc', dict(zip('abc', ('#c8903c', '#f0c060', '#ffe496') if k >= RLEN-2 else ('#8a5c2a', '#c08a3e', '#dcaa58') if k == 0 else (RULER[0], RULER[1], RULER[2 if k < 12 else 1]))))
    return s
def back(p):
    p = {**dict(head=(39, 27), nod=0, breath=0, up=0, P=(58, 21), ln=30, sway=0, lift=0, wide=1., rule=None, tilt=0, tail=0, feel=0, near=None, side=1), **p}
    hx, hy = p['head']; b = p['breath']; u = p['up']; q_ = p['tail']; L = []; nx, ny = 34+(hx-39)*.4, 37.4+b-u; P = p['P']
    # 远手：肘压得低低的，小臂竖起来拎着布
    s = S(80, 68); k = min(ny+5, P[1]+17); arm(s, f'{nx+6},{ny+3},3 {nx+12},{k+1.8},2.9 {P[0]-7.4},{k-1.6},2.7 {P[0]-6.2},{(k+P[1])/2+1.6},2.4 {P[0]-3.2},{P[1]+3.4},2.2 {P[0]-.6},{P[1]+.6},2', WORM[:5], 4); L.append(s)
    # 身子一整条，从凳沿淌下去；背着，看不见肚皮和小脚
    s = S(80, 68); tube(s, f'{nx},{ny+2},7 32.4,{44.6+b*.6},8.8 35.6,47.4,8.4 42.4,51,6.6 45.6,57.4,5.8 51,59.4,4.2 56.4,{58.6-q_*.3},3 {59.6-q_*.2},{54.6-q_},1.7', WORM, (.40, .53, .64, .74, .83, .91), 8); s.erase(np.arange(68)[:, None]+np.zeros((68, 80), int) > 63)
    if p['rule'] and p['rule'][1] > 36:                                       # 尺头伸出布边，落在尾巴跟前：尾巴挨着它的那几格压暗
        yy, xx = np.mgrid[:68, :80]; g = np.array([T.hexc(c) for c in WORM], float); z = s.a & (np.hypot(xx-p['rule'][0], (yy-p['rule'][1]-RLEN+1)*.9) < 6.5) & (yy > 52); i = np.abs(s.rgb[z][:, None].astype(float)-g).sum(-1).argmin(1); s.rgb[z] = g[np.maximum(0, np.minimum(i-1, 2))]      # 只降一档，亮块最多到中间那档，纹理留着
    # 披肩整片铺在背上：中间一道脊，两边往下坠
    m = v(s, f'{nx-1},{ny-7} {nx+6.4},{ny-4} {nx+10},{ny+2} {nx+10.6},{ny+9} {nx+8.6},{ny+13.6}! {nx+4.6},{ny+12.6} {nx+1},{ny+15.4}! {nx-4},{ny+14.4} {nx-8},{ny+18}! {nx-11.6},{ny+17} {nx-12.6},{ny+9} {nx-10},{ny+1} {nx-6.4},{ny-4.4}', SHAWL, 7, sh=WORM[0])
    s.cut(m, f'{nx-7},{ny+1} {nx-2.4},{ny-2} {nx-1},{ny+6} {nx-3.6},{ny+13} {nx-8},{ny+13}', SHAWL[3]); s.cut(m, f'{nx+4},{ny-1} {nx+7.6},{ny+3} {nx+8.4},{ny+10} {nx+5},{ny+10}', SHAWL[3])
    for z, k in ((f'{nx+1},{ny-4} {nx+2},{ny+4} {nx+.6},{ny+14}', 0), (f'{nx-6},{ny-2} {nx-9},{ny+6} {nx-9.4},{ny+15}', 1), (f'{nx+5},{ny-2} {nx+9},{ny+5} {nx+8.4},{ny+12}', 1), (f'{nx-1},{ny-3} {nx-.6},{ny+5} {nx-2.4},{ny+12}', 4)): s.line(m, z, SHAWL[k])
    s.line(m, f'{nx-12},{ny+13.6} {nx-7.6},{ny+14.4} {nx-3.6},{ny+11.4} {nx+1},{ny+12} {nx+5},{ny+9.4} {nx+10},{ny+10}', TRIM[1]); L.append(s)
    # 后脑勺：没有脸，只有一节一节的褶，嘴尖从那一边冒出一点
    h = S(80, 68); f = p['feel']; e = p['nod']
    if u > 1.5: lm(h, f'{hx+2},{hy-7},1.3 {hx+3.4},{hy-10.6},1.1 {hx+5.4},{hy-14.4},1', WORM[1:4], 2); lm(h, f'{hx-3.4},{hy-7},1.5 {hx-4.4},{hy-11},1.2 {hx-5},{hy-15.6},1', WORM[1:5], 2)                    # 愣住：两根触角一下竖直
    else: lm(h, f'{hx+3},{hy-7},1.2 {hx+5-f*.4},{hy-10.6},1 {hx+8-f},{hy-12.6+e},1 {hx+10.4-f*1.2},{hy-11+e},1.3', WORM[1:4], 2); lm(h, f'{hx-2},{hy-6.8},1.4 {hx-2.4-f*.4},{hy-11},1.1 {hx-.4-f},{hy-14.4+e*.5},1.1 {hx+2.2-f*1.3},{hy-14+e*.5},1.5', WORM[1:5], 2)
    v(h, f'{hx+6},{hy+1.4+e} {hx+10.4},{hy+1.6+e} {hx+10.8},{hy+4+e} {hx+6},{hy+5.4+e}', LIPW, 2)
    H = v(h, f'{hx-9},{hy+1.6} {hx-8},{hy-5} {hx-2},{hy-8.4} {hx+5},{hy-6.8+e*.3} {hx+9},{hy-1.6+e*.5} {hx+8.6},{hy+4+e*.6} {hx+4},{hy+7.8} {hx-3.6},{hy+7.8} {hx-7.8},{hy+5.6}', WORM, 9, sh=SHAWL[0], bias=.02)
    h.cut(H, f'{hx+6},{hy+1+e*.5} {hx+9.6},{hy+e*.5} {hx+9},{hy+4+e*.5} {hx+6.4},{hy+4.4+e*.5}', '#c98a66')                                                                                                                         # 腮上那块暖的，只露一条边
    h.cut(H, f'{hx-5},{hy-4.4} {hx-.6},{hy-6.8} {hx+3},{hy-5} {hx+1},{hy-2.4} {hx-3.4},{hy-1.6}', WORM[4])
    for z, k in ((f'{hx-8.4},{hy+.6} {hx-5},{hy+2} {hx-1},{hy+2.2}', 2), (f'{hx+2},{hy+1.6} {hx+6},{hy-.4+e*.3}', 2), (f'{hx-7.4},{hy-3} {hx-4},{hy-2} {hx-1},{hy-2}', 2), (f'{hx-5},{hy+5} {hx-1},{hy+5.8} {hx+4},{hy+5}', 1), (f'{hx-4.6},{hy+3.2} {hx-1},{hy+3.6} {hx+2},{hy+3}', 4)): h.line(H, z, WORM[k])      # 后颈一节一节的肉褶：浅，断在两边
    L.append(h)
    c, at = drape(P, p['sway'], p['ln'], p['wide'], p['lift']); L.append(('布', c)); f_ = S(80, 68); fist(f_, P[0], P[1], -1, 'grip'); L.append(f_)
    if p['rule'] is not None: L.append(ruler(*p['rule'], p['tilt']))
    g = p['near'] or ((p['rule'][0]-2.4+p['tilt']*.6, p['rule'][1]+11) if p['rule'] else None)
    if g: a = (nx+2, ny+5); k = bend(a, g, max(24, np.hypot(g[0]-a[0], g[1]-a[1])*1.12), p['side']); s = S(80, 68); T.wormarm(s, a, tuple(k), (g[0]-2.4, g[1]), sh=SHAWL[0]); fist(s, g[0]-1.4, g[1], 1, 'hold' if p['rule'] else 'grip'); L.append(s)
    return L
LIANG = [ # 0 一尺　1 往下挪　2 两尺　3 往下挪　4 三尺，尺子伸出布边　5 愣住　6 歪头想　7 收回来，把布往上一提
    dict(rule=(60, 22), nod=0), dict(rule=(58, 25), nod=.6, sway=1.4, breath=.4), dict(rule=(60, 30), nod=1.4, sway=.4, breath=.5, head=(39.6, 27.6)), dict(rule=(58, 34), nod=2, sway=1.6, breath=.8, head=(40.4, 28.6)),
    dict(rule=(60, 38), nod=2.6, sway=-.4, breath=1, head=(41, 29.6)), dict(rule=(60, 38), up=2.2, head=(38.4, 25), sway=-1, breath=-.6, tail=2), dict(rule=(60, 39), head=(36.4, 26.8), nod=-1.6, sway=0, feel=4, breath=.2, tail=1), dict(rule=(56, 24), P=(58, 18), sway=2.6, ln=30, lift=1, head=(39, 26.4), nod=-1, breath=-.4)]
DUI = [ # 短版：拎起来　对着光比　放下来
    dict(near=(52, 41), P=(56, 30), ln=20, wide=.8, sway=1.6, nod=1), dict(rule=(60, 18), P=(57, 17), ln=26, sway=.6, nod=-2.4, head=(38.4, 26.4), breath=-.4), dict(near=(52, 42), P=(56, 28), ln=20, wide=.9, sway=-1, nod=.6)]
NEW = dict(han=(T.han, SHUI), chi=(back, LIANG+DUI))
BUB = {1: ['.r.', 'rhd', '.d.'], 2: ['.rr.', 'rhmd', 'rmmd', '.dd.'], 3: ['..rrr..', '.rhhmr.', 'rhhmmmd', 'rhmmmmd', 'rmmmmmd', '.rmmmd.', '..ddd..'], 4: ['...rrr...', '.rrmmmrr.', '.rhhmmmr.', 'rmhhmmmmd', 'rmhmmmmmd', 'rmmmmmmmd', '.rmmmmhd.', '.ddmmmdd.', '...ddd...']}      # 鼻泡逐格手写：一圈薄边，中间透着后头的颜色，左上一块接光，右下一点回光
BC = dict(r='#ecd9c0', h='#fff6e4', m='#c4a891', d='#d6bfa8')
def bubble(a, x, y, k):                                                      # x, y 是鼻孔：泡从这儿吹出来，左边贴着鼻尖
    a = a.copy(); G = BUB[k]; y0 = y-len(G)//2
    for j, l in enumerate(G):
        for i, c in enumerate(l):
            if c != '.': a[y0+j, x+i] = [int(BC[c][q:q+2], 16) for q in (1, 3, 5)]+[255]
    return a
def tidy(a):                                                                 # 掉在外头的单粒去掉
    from scipy.ndimage import label
    m, n = label(a[..., 3] > 0, np.ones((3, 3))); a = a.copy(); c = np.bincount(m.ravel()); o = a[..., 3] > 0
    for i in range(1, n+1):
        if c[i] < 5: a[m == i] = 0
    for y, x in zip(*np.nonzero(o)):
        if o[max(0, y-1):y+2, max(0, x-1):x+2].sum() == 2: a[y, x] = 0
    return a
def cells(n):
    f, Q = NEW[n]; R = []
    for q in Q:
        q = dict(q); k = q.pop('bub', 0); R.append(tuple(bubble(c, 62, 47, k) if k else c for c in (tidy(np.array(z)) for z in T.bake(f(q)))))
    return R
def load(n):
    w = W[n]; j = json.load(open(f'{SRC}{w}/{w}.json')); c = j['cols']; g = lambda x: [np.array(Image.open(f'{SRC}{w}/{w}{x}.png').convert('RGBA').crop((i % c*80, i//c*68, i % c*80+80, i//c*68+68))) for i in range(j['count'])]; return j, g('_素'), g('')
if __name__ == '__main__' and _Q[1] == '看':
    n = _Q[3]; z = int(_Q[4]) if len(_Q) > 4 else 5; j, _, O = load(n); L = [O[k] for k in dict(han=(1, 2, 5), chi=(0, 14))[n]]+[c[1] for c in cells(n)]; k = 7; r = -(-len(L)//k)
    o = Image.new('RGB', (k*70*z, r*56*z+128), '#b98f73')
    for i, a in enumerate(L): q = Image.fromarray(a).crop((7, 12, 77, 68)); p = q.resize((70*z, 56*z), 0); o.paste(p, (i % k*70*z, i//k*56*z), p); o.paste(q, (i*70, r*56*z+4), q)
    g = o.crop((0, r*56*z, len(L)*70, r*56*z+62)).convert('L').convert('RGB'); o.paste(g, (0, r*56*z+66)); o.save(_Q[2]); print(o.size)
A = dict(han=lambda b: dict(
    sleep_in=dict(frames=[1, 2, 2, b, b, b+1], loop=False, note='睡沉：头从打盹的地方往下滑，整条脖子软下来搁到膝盖上。接在 idle 后头，放完接 sleep。拴线的手不动'),
    sleep=dict(frames=[b+1]*5+[b+2]*4+[b+3]*9+[b+2]*3+[b+4]*7, loop=True, note='睡沉了：趴着，鼻泡一大一小。2.8 秒一圈，不会自己醒'),
    sleep_out=dict(frames=[b+4, b, b, 2, 2, 3], loop=False, note='睡沉以后慢慢抬回平常打盹，放完接 idle；要是被惊醒，放完前三格就接 startle')),
  chi=lambda b: dict(
    measure_in=dict(frames=[10, 10, b+8, b+8], loop=False, note='转过身去，布拎起来。接 measure'),
    measure_out=dict(frames=[b+10, b+10, 8, 8, 9, 9, 10], loop=False, note='量完了转回来，三下叠好。接 idle'),
    measure=dict(frames=[b, b, b+1, b+2, b+2, b+3, b+4, b+4, b+5, b+5, b+5, b+5, b+6, b+6, b+7, b+7], loop=True, note='背过身量布：木尺贴着布往下挪三下，第三下伸出了布边，愣一下，歪头想想，再从头量。1.6 秒一遍，放两遍就是 3.2 秒。看不见身后'),
    measure_short=dict(frames=[10, b+8, b+8, b+9, b+9, b+9, b+9, b+9, b+10, b+10, 8, 8, 9, 9, 10, 10], loop=False, note='平时偶尔来一下：背过身拎起一块布对着光比比，又叠回去。1.6 秒。前后接 idle')))
def new(n):
    j, R, L = load(n); b = j['count']; C = cells(n); R = R+[c[0] for c in C]; L = L+[c[1] for c in C]; a = A[n](b); j['anims'].update(a); j['count'] = len(L)
    j['tops'] += [int(np.where(c[1][..., 3].any(1))[0][0]) for c in C]; j['eyes'] += [None]*len(C); j['look'] += [0]*len(C); return j, R, L, a, b
def check(n):
    j, R, L, a, b = new(n); o = load(n); bad = []
    for i in range(b): assert (o[2][i] == L[i]).all() and (o[1][i] == R[i]).all()
    for i in range(b, j['count']):
        for q in (R[i], L[i]):
            m = q[..., 3]; ys, xs = np.nonzero(m)
            if set(np.unique(m)) - {0, 255} or ys.max() != 63 or xs.min() < 1 or xs.max() > 78 or ys.min() < 1: bad.append((i, xs.min(), xs.max(), ys.min(), ys.max()))
        if n == 'han' and L[i][T.HOLD[1], T.HOLD[0], 3] == 0: bad.append((i, '手'))
    assert all(max(v['frames']) < j['count'] for v in j['anims'].values()); print(n, '旧格子没变', b, '共', j['count'], '新动作', {k: len(v['frames']) for k, v in a.items()}, '有问题的格', bad); return j, R, L
if __name__ == '__main__' and _Q[1] in ('查', '出'):
    for n in NEW:
        j, R, L = check(n)
        if _Q[1] == '出':
            w = W[n]; os.makedirs(DST+w, exist_ok=True); c = j['cols']
            for x, G in (('_素', R), ('', L)):
                o = Image.new('RGBA', (c*80, 68*-(-len(G)//c))); [o.paste(Image.fromarray(q), (i % c*80, i//c*68)) for i, q in enumerate(G)]; o.save(f'{DST}{w}/{w}{x}.png')
            json.dump(j, open(f'{DST}{w}/{w}.json', 'w'), ensure_ascii=False, indent=1)
