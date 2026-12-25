"""小耳朵那一段的老鼠：28×16 一格，脚底在图里 (14, 15)，朝右，100 毫秒一格，纯正面，不描边。python3 -B shu.py 看 图.png | 出
wait 6 / run 4 / blown 6 / shiver 2 / sit 6。暗渠里暗，毛色取浅灰褐，头顶和背上接一点洞口的暖光"""
import sys, os, json; sys.dont_write_bytecode = True
from formal import *; from kit import *; import numpy as np; from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); DST = HERE+'/../../art/characters/_新设计/正式/老鼠'
FUR = ramp(48, .038, [.38, .48, .58, .67, .76], 18); BEL = ramp(66, .034, [.62, .71, .79], 10); PINK = ramp(24, .080, [.50, .60, .70], 10); D = '#1e1214'
def mou(p):
    """b 身子(中心,半宽,半高) h 头(中心) ear 耳朵(往后倒多少) tail 尾巴的点 legs 四只脚 [(x, 抬多高)] paw 手举在脸边 spin 整只转多少度"""
    p = {**dict(b=(12, 10.6, 6, 4.6), h=(18.4, 9.6), ear=0, tail='7,13.4 3.6,14.2 1.6,12.6 2.6,10.8', legs=((9.4, 0), (16.4, 0)), paw=None, eye='o', spin=0, nose=0, c=(14, 9.6), hump=0), **p}; s = S(28, 16); R = lambda q: rot(q, p['spin'], *p['c']) if p['spin'] else q
    (x, y, a, b), (hx, hy), e = p['b'], p['h'], p['ear']; pts = lambda q: R(' '.join(f'{u:.2f},{w:.2f}' for u, w in q)); line = lambda m, q, c: s.line(m, R(q), c)
    q = [z for z, _ in parse(p['tail'])]; lm(s, R(' '.join(f'{u},{w},{r}' for (u, w), r in zip(q, (1, .8, .7, .55)))), PINK[:2], 1)
    lm(s, R(f'{hx-1.4},{hy-2} {hx-2-e*1.2},{hy-4.4+e*1.2}'.replace(' ', ',1.5 ')+',1.9'), FUR[:3], 2)                                                             # 远处那只耳朵
    for i, (fx, up) in enumerate(p['legs']): v(s, pts(((fx-1.4, 15.2-up), (fx-1, 13.4-up), (fx+1, 13.2-up), (fx+2.8, 14.4-up), (fx+3, 15.2-up))), PINK, 1)
    m = v(s, pts(((x-a, y+1.6), (x-a*.86, y-b*.5), (x-a*.3, y-b-p['hump']), (x+a*.4, y-b*.86), (x+a*.95, y-b*.2), (x+a, y+b*.5), (x+a*.5, y+b*.96), (x-a*.6, y+b*.96))), FUR, 4)
    s.cut(m, pts(((x-a*.2, y+b*.5), (x+a*.9, y+b*.3), (x+a*.8, y+b), (x-a*.2, y+b))), BEL[1])
    h = v(s, pts(((hx-3.6, hy), (hx-2.4, hy-2.8), (hx+.4, hy-3.2), (hx+3, hy-1.2), (hx+5.2, hy+.8+p['nose']*.5), (hx+4.4, hy+2), (hx+.8, hy+2.8), (hx-2.6, hy+2.4))), FUR[1:], 3); s.cut(h, pts(((hx+.6, hy+1.2), (hx+4.6, hy+1), (hx+4, hy+2.8), (hx+.4, hy+3))), BEL[1])
    r = v(s, pts(((hx-2.6, hy-1.6), (hx-4-e*1.4, hy-3.6+e), (hx-2.6-e*1.6, hy-5.6+e*2), (hx-.2-e, hy-5+e*1.6), (hx+.2, hy-2.4))), FUR[1:], 2); s.cut(r, pts(((hx-2.2-e*.6, hy-2.4), (hx-2.8-e*1.4, hy-4+e*1.2), (hx-1-e, hy-4.2+e*1.4), (hx-.6, hy-2.6))), PINK[1])
    f = lambda u, w: tuple(float(k) for k in R(f'{u},{w}').split(','))
    u, w = f(hx+1.8, hy-.6); u, w = int(u), int(w)
    if p['eye'] == 'o': s.px(u, w, 'd/d', {'d': D})
    elif p['eye'] == 'O': s.px(u-1, w-1, 'wd/dd', {'d': D, 'w': '#fbeacb'})
    else: s.px(u-1, w, 'dd', {'d': '#4a2c2a'})
    u, w = f(hx+4.8, hy+.8+p['nose']*.5); s.px(int(u), int(w), 'p', {'p': PINK[2]})
    if p['paw']:
        for (u, w), c in zip(p['paw'], (FUR[:3], FUR[1:4])): lm(s, f'{x+a*.5},{y-b*.1},1.3 {(x+a*.5+u)/2+.8},{(y+w)/2+1.2},1.1 {u},{w},1', c, 2); s.cut(s.a, f'{u-.8},{w-.8} {u+.9},{w-.8} {u+.9},{w+.8} {u-.8},{w+.8}', PINK[2])
    A = np.array(s.tidy().im()); k = A[..., 3] > 0; t = k & ~np.vstack([np.zeros((1, 28), bool), k[:-1]]) & (np.mgrid[0:16, 0:28][0] < 9); A[t, :3] = np.round(A[t, :3]*.55+np.array([252, 206, 152])*.45); return A
def T(k): return ('7,13.4 3.6,14.4 1.4,13.2 2,11', '7,13.4 3.8,14.4 1.4,13.8 1.2,11.6', '7,13.4 4,14.2 2,13 3,11')[k]
W = lambda k, **q: dict(b=(12, 10.6-k*.35, 6+k*.15, 4.4+k*.4), h=(18.4, 9.4-k*.3), **q)
wait = [W(0, tail=T(0)), W(.5, tail=T(0), nose=1), W(1, tail=T(2)), W(1, tail=T(2), nose=1, ear=-.3), W(.5, tail=T(1), ear=.4), W(0, tail=T(1), eye='-')]
run = [dict(b=(12.4, 9.8, 7, 3.6), h=(20, 8.8), ear=.8, tail='6,10 3.4,9.4 1.6,10.4 .8,9.4', legs=((5.4, .8), (19.4, .6))), dict(b=(12.6, 9.4, 6, 4.2), h=(19.2, 9), ear=.5, tail='7,10 4,9 2,9.8 .8,8.6', legs=((9, 1.4), (16.4, 0)), hump=.2), dict(b=(12.8, 9.6, 5.2, 4.6), h=(18.6, 9.8), ear=.3, tail='8,11 5,11.6 2.6,10.4 1.4,11', legs=((14, 0), (12, .4)), hump=.3), dict(b=(12.6, 10, 6, 4), h=(19.2, 9.4), ear=.6, tail='7,11 4,11.4 2,10 .8,10.8', legs=((8, 0), (17.8, 1.4)))]
blown = [dict(b=(12.6, 9.4, 5.4, 4.2), h=(17.4, 7.4), ear=1, eye='O', tail='8,12 5,13 3,12 2,13.4', legs=((13, 2), (17.6, 3)), spin=-28, c=(13, 10))]+[dict(b=(13.6, 8.6, 4.6, 4.1), h=(16, 8), ear=.9, eye='O' if i % 2 else '-', tail='9.8,9.6 8.4,11.4 9,13 10.6,13.4', legs=((12, 2.8), (15.4, 3.6)), spin=-28-72*i, c=(14.4, 8.2)) for i in range(1, 5)]+[dict(b=(12.6, 11.2, 6, 3.6), h=(17.6, 11.6), ear=1.1, eye='-', tail='7,13.4 4,14.4 2,14 .8,14.6', legs=((8, 0), (17, 0)))]
shiver = [dict(b=(12.4+i, 11.4, 5.4, 3.8), h=(16.6+i, 11.2), ear=1.2, eye='O', tail=f'{8+i},13.8 {5.4+i},14.6 {4.4+i},13 {6+i},12', legs=((10+i, 0), (15+i, 0)), hump=0) for i in (0, .9)]
SIT = dict(b=(12, 10.4, 4.6, 4.8), legs=((8.6, 0), (12.4, 0)), tail='8,13.6 4.6,14.6 2.4,13.8 2.4,11.8', eye='-')
sit = [dict(SIT, h=(14.6, 6.8), paw=((18.4, 9), (17.8, 9.6))), dict(SIT, h=(14.6, 7), paw=((18, 7.4), (17.4, 7.6))), dict(SIT, h=(14.2, 7.2), paw=((16.8, 5), (16, 4.8)), ear=.5), dict(SIT, h=(14, 7.4), paw=((14.6, 3.6), (13.8, 3.6)), ear=1, tail='8,13.6 4.6,14.6 2,14.2 1.4,12.4'), dict(SIT, h=(14.2, 7.2), paw=((17, 5.6), (16.2, 5.6)), ear=.5), dict(SIT, h=(14.6, 6.8), paw=((18.4, 8.4), (17.6, 8.8)), eye='o')]
ACT = {'wait': (wait, 1, '蹲着，肚子一鼓一鼓，鼻子抽'), 'run': (run, 1, '跑，一伸一缩'), 'blown': (blown, 0, '被喷回来：掀起来，往后翻一圈，趴在地上'), 'shiver': (shiver, 1, '耳朵贴着，缩成一团抖'), 'sit': (sit, 1, '坐着洗脸，手从鼻子抹到耳朵后头')}
def cells(): return {k: [mou(q) for q in a[0]] for k, a in ACT.items()}
if __name__ == '__main__':
    C = cells(); bad = 0
    for k, F in C.items():
        for i, a in enumerate(F):
            m = a[..., 3] > 0; ys, xs = np.where(m); lab, n = ndi.label(m, np.ones((3, 3))); w = []
            if n > 1: w.append(f'{n} 块')
            if xs.min() == 0 or xs.max() == 27 or ys.min() == 0: w.append(f'碰边 {xs.min()} {xs.max()} {ys.min()}')
            if ys.max() != 15 and k not in ('blown', 'run'): w.append(f'脚底 {ys.max()}')
            if w: print(k, i, w); bad += 1
    print('老鼠', sum(map(len, C.values())), '格，毛病', bad)
    if sys.argv[1] == '看':
        o = Image.new('RGB', (6*28*12, 5*16*12+40), (74, 38, 34))
        for j, F in enumerate(C.values()):
            for i, a in enumerate(F): q = Image.fromarray(a).resize((336, 192), 0); o.paste(q, (i*336, j*200), q)
        o.save(sys.argv[2])
    else:
        os.makedirs(DST, exist_ok=True); L = [a for F in C.values() for a in F]; o = Image.new('RGBA', (6*28, -(-len(L)//6)*16)); [o.paste(Image.fromarray(a), (i % 6*28, i//6*16)) for i, a in enumerate(L)]; o.save(DST+'/老鼠.png'); n = 0; A = {}
        for k, F in C.items(): A[k] = dict(frames=list(range(n, n+len(F))), loop=bool(ACT[k][1]), note=ACT[k][2]); n += len(F)
        json.dump(dict(_comment='tools/beings/shu.py 生成，别手改。图里朝右，100ms 一帧，一行 cols 帧', frame=[28, 16], sheet='老鼠.png', count=n, cols=6, anchor=[14, 15], faces='right', ms=100, note='小耳朵那一段的老鼠', anims=A), open(DST+'/老鼠.json', 'w'), ensure_ascii=False, indent=1); print(DST, n)
