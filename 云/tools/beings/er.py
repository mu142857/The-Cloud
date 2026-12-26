"""两个人的事（12-25）：街上两位凑成一件小事，这里只画新格。原来的格子一个不动，新格接在图的最后头。
  python3 -B er.py 看 图.png 倍 谁 [名字…]      谁：dai ke mo gui（16 14 03 06）
  python3 -B er.py 出 [谁…]                    写到 art/characters/_新设计/正式/两个人的事/<谁>/
放成动图、摆到街上：er_place.py"""
import sys, json, os, numpy as np; from PIL import Image
_Q = sys.argv[:]; sys.argv = ['x', 'no']
import huang as H, liang as L, lian, si, crowd as K, pai4 as P4, pai5 as P5
from pai4 import QQ, pt, lm, v, lk, sleeve, shin, gait, face_f, UP, PUP, WHITE
Z = '../../art/characters/_新设计/正式/两个人的事'
T_ = lambda t, f: ' '.join(','.join('%.2f' % k for k in [*f(q[0], q[1]), *q[2:]])+'!'*c for q, c in P4.parse(t))      # 一串点挨个过一遍 f
# ═════ 16 口袋：鼻子一痒，整只口袋鼓起来
SAK, SHR, CRD, PCH = P4.SAK, P4.SHR, P4.CRD, P4.PCH; DUS = ['#7d5c4b', '#97745c', '#b08d70']
def warp(p, cx=36, cy=46, sx=1., sy=1., le=0):
    """口袋上的点：p = 鼓了几号（0 没鼓，3 鼓到顶）。越鼓越圆，褶都绷开；sx sy 另外压扁拉长"""
    rx, ry, up = 17+5.4*p, 15+3.1*p, 1.5*(p > 0)-3.5*p
    def f(x, y):
        a = np.arctan2(y-46, x-36); r = np.hypot(x-36, y-46); e = lambda A, B: A*B/np.hypot(B*np.cos(a), A*np.sin(a)); k = r/e(16.5, 14.5); m = min(1, p); k += (1-k)*.55*min(p/2, 1)*(k > .82)
        r = k*(e(16.5, 14.5)*(1-m)+e(rx, ry)*m); y_ = cy+up+r*np.sin(a)*sy; return cx+r*np.cos(a)*sx+le*np.clip((62-y_)/30, 0, 1.4), min(63.2, y_)
    return f
def frill(s, x, y, h=11, w=1., tilt=0, op=0):
    """袋口：扎绳上头那一圈布。h 多高，w 多宽，tilt 往哪边倒，op 张开露出黑口"""
    T = lambda t: K._turn(T_(t, lambda a, b: (x+(a-36)*w, y+(b-32)*h/11)), tilt, x, y)
    s.b(T('31.6,33 28,28.6 24.6,27.6! 26.4,23 30.4,25 33.4,21! 37,24 41,21.6! 43,24.6 48,25.4! 44.6,29 40.6,33'), SAK, 5); s.ct(s.a, T('28.6,25.6 33,24.4 37,26 42,24.6 45,26 41,28 33,28.4') if not op else T('27,25 33,22.6 37,24.6 42,23 46,25.6 42,29 32,29.4'), SAK[0]); [s.ln(None, T(z), SAK[c]) for z, c in (('29.6,27 33,32', 1), ('34.6,28 35.4,32', 4), ('38.6,28 38,32', 1), ('43.6,27.4 40,32', 4))]
def ti(s):
    q = s.p; p = q.get('p', 0); fx = q.get('fx', (29.6, 41)); W = warp(p, q.get('cx', 36), q.get('cy', 46), q.get('sx', 1), q.get('sy', 1), q.get('lean', 0)); w = lambda t: T_(t, W)
    for i, (hx, x) in enumerate(zip((30, 41), fx)): shin(s, hx+(x-(29.6, 41)[i])*.4, 56, x, q.get('ly', (0, 0))[i], SHR[:4] if not i else SHR, SAK[0], 2.1+.2*i)
    tx, ty = W(36, 32); frill(s, tx+q.get('fdx', 0), ty+.6, q.get('fh', 11), q.get('fw', 1), q.get('ft', 0), q.get('op', 0))
    m = s.b(w('32,31 41,31 47,36.6 52,45 52.6,53 49,58.6 43,60 40,58.8 35,61 30,59.6 24.6,60 20,55 20,46 25.4,37'), SAK, 13+p*5)
    if p < 1.6: F = [('31,34.6 26.4,40 23,47 23,55.4 26.6,52 29.6,43 34.4,36', 1), ('36,34.4 36.6,42 34.6,50 37.6,47 38.4,40 37.6,34.6', 1), ('41,34 46,39.4 50,47 50.6,55 48,49 44.6,41', 1), ('32,37 30.4,43 28.6,50 31.6,48 34,42 34,37.6', 4), ('21,55 28,57.6 36,58.4 44,57.4 52,54 50,60 24,62', 1)]
    else: F = [('32.6,33.6 28,38 25.6,43 27.6,42.4 30.6,38 33.6,34.6', 1), ('36.4,33.4 36.6,38 36,42 37.4,40.6 37.8,37 37.4,33.6', 1), ('26,38.6 23.4,43 23,48 25,46.6 26.4,42.4 28,39.6', 5), ('40,33.4 44,37 46,40 45.6,37.6 42.6,34', 1), ('20,52 26,55 36,56.6 46,55 52.4,51 51,57 44,60.4 36,62 27,60.6 21,57', 1), ('24,58 30,59.4 37,60 44,58.6 48,56.6 45,60 37,61.6 29,60.8', 2), ('28.6,35.6 25.4,39.6 24,43.6 26.4,43 28,39.6 31,36.6', 5), ('43.4,53 46,50 49.6,48.4 50,51.6 47,54.4', 2)]      # 绷紧了：只剩袋口几道短褶，身上一块亮
    [s.ct(m, w(z), SAK[c]) for z, c in F]
    for z, c in q.get('wr', ()): s.ln(m, w(z), SAK[c])
    x, y = W(36, 32); s.lb(f'{x-5.4*(1-.12*p)},{y},1.5 {x},{y+1.1},1.7 {x+5.6*(1-.12*p)},{y-.2},1.5', CRD, 2, SAK[0]); t_ = q.get('cord', 0); s.lb(f'{x-3},{y+.8},1.3 {x-6.4+t_*.5},{y+2.6-abs(t_)*.3},1.2 {x-7.6+t_},{y+5.6-abs(t_)*.7},.8', CRD, 1, SAK[0])
    k = s.ct(m, w('22.6,48.6! 29.4,47! 31,54.4! 24,56!'), PCH[2]); [s.ln(k, w(z), PCH[c]) for z, c in (('23.6,49.6 29,48.4', 3), ('24.6,54.6 30.4,53.2', 1), ('26,49.4 27,54.4', 1))]
    fx_, fy_ = W(43.6, 44.6); X, Y = s.at(fx_+q.get('nd', 0), fy_+q.get('ny', 0)); g = q.get('n', 0); P4.snout(s, X, Y, 0, q['e'], g=g, sniff=q.get('sn', 0)); Q_ = QQ(X, Y, 1., g)
    if q.get('ck'): s.cut(s.a, Q_('-3.4,1.8 -.6,1.4 0,3.6 -2.4,4.4'), SHR[4])                                # 憋红的腮
    a, b = s.at(*W(46, 51.4)); h = q.get('h', (4.6, 4.4))
    if q.get('grip'):                                                                              # 两只手一上一下捂住鼻子
        n = pt(Q_(f"9,{2.6-q.get('sn', 0)*1.6}")); sleeve(s, *W(47.6, 49), SHR[:4], to=(n[0]-1, n[1]+3), sh=SAK[0], w=2, k=0); v(s, f'{n[0]-3.4},{n[1]-1.4} {n[0]-1},{n[1]-3.6} {n[0]+2.4},{n[1]-3} {n[0]+3.6},{n[1]} {n[0]+2},{n[1]+2.8} {n[0]-2},{n[1]+2.6}', SHR[1:], 3, light=UP, sh=SHR[0]); [s.line(s.a, f'{n[0]+i},{n[1]-2.4} {n[0]+i+.6},{n[1]+1.6}', SHR[1]) for i in (-1, 1.4)]
    else: sleeve(s, *W(46, 51.4), SHR, to=(a+h[0], b+h[1]), sh=SAK[0], w=2, k=0)
DAI = {
 '抽1': dict(p=0, n=-16, sn=1.4, ny=-1, cy=45.4, sy=1.03, fh=12, e='o', h=(4, 4.6), cord=1),
 '抽2': dict(p=.25, n=-26, sn=1.9, ny=-2.2, nd=-1, cy=45, sy=1.05, fh=13, e='-', h=(3, 2.6), lean=-1.6, cord=-1),
 '鼓1': dict(p=1, n=-20, sn=1.6, ny=-1.6, nd=1, fh=12, fw=.9, e='O', h=(4.6, 1.6), cord=1),
 '鼓2': dict(p=2, n=-24, sn=1.8, ny=-2, nd=1.6, fh=11.6, fw=.82, e='O', h=(4.6, -.6), cord=-1.6, ck=1),
 '鼓3': dict(p=3, n=-32, sn=2.2, ny=-3, nd=1, fh=10.4, fw=.74, e='-', h=(4.4, -2), cord=-3, ck=1, ly=(.6, 0), lean=-1),
 '鼓颤': dict(p=2.9, n=-38, sn=2.4, ny=-3.4, nd=.4, fh=11.6, fw=.72, e='-', h=(4.4, -3), cord=2, ck=1, ly=(0, .8), lean=1.4),
 '喷1': dict(p=.2, cx=31, cy=49.6, sx=1.14, sy=.82, lean=9, fh=13, fw=1.3, ft=44, op=1, n=4, sn=-.1, nd=5, ny=1, e='-', h=(-6, 6), cord=-6, fx=(25, 38)),
 '喷2': dict(p=0, cx=32, cy=49, sx=1.08, sy=.86, lean=8, fh=12, fw=1.2, ft=34, op=1, n=9, sn=-.3, nd=4, ny=1.6, e='-', h=(-4, 6.4), cord=-4, fx=(26, 38.6)),
 '喷3': dict(p=0, cx=34, cy=48.4, sx=1.02, sy=.92, lean=5, fh=11, fw=1.04, ft=20, n=14, sn=-.4, nd=2, ny=2, e='-', h=(-1, 6.4), cord=-2, fx=(28, 40)),
 '瘪': dict(p=0, cx=35, cy=50, sx=.8, sy=.8, lean=1.4, fh=13, fw=.96, ft=74, op=0, n=26, sn=-.8, nd=1.4, ny=3, e='-', h=(2, 9), cord=2,
          wr=(('25,42 30,47 26,53', 0), ('46,40 41,46 47,52', 0), ('24,56 34,54.6 47,57', 0), ('33,38 35,46 32,55', 5))),
 '缓': dict(p=0, cy=47.6, sy=.94, sx=.95, fh=10.4, ft=20, n=10, sn=0, ny=1.6, e='o', h=(3.4, 6), cord=1),
 '乐1': dict(p=0, cy=48.6, sy=.88, sx=1.1, fh=8.6, n=-14, sn=1, ny=-.4, nd=-1, e='-', h=(-2.4, 3), cord=-2, lean=-2, ck=1),
 '乐2': dict(p=.35, cy=44.6, sy=1.08, fh=14, n=-20, sn=1.3, ny=-1.6, nd=-1.4, e='-', h=(-2.6, 1.6), cord=2, lean=-2.6, ck=1),
 '捂1': dict(p=1, n=-6, sn=.4, ny=-.4, nd=.6, fh=12, fw=.9, e='O', grip=1, cord=1),
 '捂2': dict(p=2.1, n=-10, sn=.6, ny=-1, nd=1, fh=11.6, fw=.8, e='-', grip=1, cord=-2, ck=1),
 '捂回': dict(p=.5, n=2, sn=.2, ny=.6, fh=10.4, fw=.96, e='o', grip=1, cord=1)}
# ═════ 14 豆荚小孩：手里一根草，踮着脚去挠
DOR, NUTS = P4.DOR, P4.NUTS; STRAW = ['#6d6336', '#9a8a4c', '#c4b06a']
def straw(s, x, y, g, l=12, bend=0):
    """一根草，头上带穗：杆子两格粗，穗子四格"""
    a, c = np.radians(g), np.radians(g+bend); m = (x+np.cos(a)*l*.5, y+np.sin(a)*l*.5); e = (m[0]+np.cos(c)*l*.5, m[1]+np.sin(c)*l*.5); s.line(None, f'{x-np.cos(a)*3},{y-np.sin(a)*3+1} {m[0]},{m[1]+1} {e[0]},{e[1]+1}', STRAW[0]); s.line(None, f'{x-np.cos(a)*3},{y-np.sin(a)*3} {m[0]},{m[1]} {e[0]},{e[1]}', STRAW[1])
    lm(s, f'{e[0]-np.cos(c)*3},{e[1]-np.sin(c)*3},1.3 {e[0]},{e[1]},1.8 {e[0]+np.cos(c)*2.4},{e[1]+np.sin(c)*2.4},1', STRAW, 2)
def nao(s):
    """跟 pai4 的 ke 同一只：脚、身子、脸、帽子、手都能单独挪"""
    q = s.p; y = q.get('y', 0); fx = q.get('fx', (32, 39.6)); ly = q.get('ly', (0, 0)); c = q.get('cap', (0, 0, 0)); by = y
    for i, (hx, x) in enumerate(zip((33, 39.6), fx)): shin(s, hx, 55+y, x, ly[i], DOR[:4] if not i else DOR, NUTS[0], 1.9)
    P4.ke_body(s, y, q.get('tail', 0)); x, z = s.at(40.6+q.get('hx', 0), 49.2+y+q.get('hy', 0)); g = q.get('g', 0); C = lambda: P4.cap(s, lambda t: K._turn(t, c[0], c[3] if len(c) > 3 else 36, 44, c[1], c[2]+y))
    if c[0] < -20: C()
    P4.dorface(s, x, z, 0, q['e'], q.get('m', 0), g)
    if c[0] >= -20: C()
    a, b = s.at(41, 52.6+y); h = q.get('h', (5, 1)); X, Y = a+h[0], b+h[1]
    if q.get('st') is not None: straw(s, X+.6, Y-.6, *q['st'])
    sleeve(s, 41, 52.6+y, DOR, to=(X, Y), sh=NUTS[0], k=3 if h[1] < -2 else 0)
    if 'h2' in q: s_ = s.at(35, 52+y); sleeve(s, 35, 52+y, DOR[:5], to=(s_[0]+q['h2'][0], s_[1]+q['h2'][1]), sh=NUTS[0], k=3)
    for blob in q.get('pu', ()): v(s, blob, DUS, 3, light=UP)
def CAO(s): P4.ke(s); X, Y = K_HAND(s); straw(s, X, Y, -62, 11, 14)
def K_HAND(s):
    a = P4.ARMS[-1][2] if hasattr(P4, 'ARMS') else (46, 54); return a[0]+.6, a[1]-.6
KE = {
 '挠1': dict(y=-1.6, le=2, cap=(-3, 0, 0), h=(7, -3), st=(-8, 12, -8), e='o', tail=1, m=1),
 '挠2': dict(y=-2.2, le=2.6, cap=(-5, 0, -.6), h=(7.6, -5), st=(-2, 12, -22), e='-', tail=3, m=1),
 '挠3': dict(y=-1.4, le=2.4, cap=(-2, 0, .4), h=(7.4, -2.4), st=(-14, 12, 12), e='o', tail=5, m=1),
 '蹲': dict(y=2.8, le=-1, cap=(3, 0, .8), h=(3.4, -7), h2=(-3, -7), e='-', tail=2, fx=(30.6, 41.4), st=(-52, 9, 16)),
 '滑1': dict(y=.4, le=-9, fx=(38.6, 47), cap=(-46, -3.6, -4, 28), h=(9.6, 1), st=(158, 9, 30), e='-', m=2, g=-12, hx=1, hy=-1, tail=6, pu=('47.6,63.2 48.6,60.6 51,61 52.6,57.6 55.4,59.4 57,57 59.6,60 62,59.6 63,63.2',)),
 '滑2': dict(y=1, le=-10, fx=(39.6, 48), cap=(-62, -5, -4, 28), h=(10, 2.2), st=(170, 9, 24), e='O', m=2, g=-16, hx=1, hy=-1, tail=5, pu=('48.6,63.2 50,59.6 52.6,60.6 54.4,56 57.6,57.4 59.6,54.6 62,58.4 65.4,57 67,60.4 69,63.2',)),
 '站稳': dict(y=1.2, le=3, cap=(9, 1, .6), h=(8, 1), h2=(-6, 0), st=(-20, 11, 14), e='-', m=1, tail=1),
 '蹦1': dict(y=2, le=0, cap=(2, 0, -.4), h=(7, -2), h2=(-6, -1), st=(-60, 11, 12), e='-', m=2, tail=2),
 '蹦2': dict(y=-6, le=0, ly=(5.4, 6.2), fx=(30, 42), cap=(-6, 0, -3.4), h=(5, -8), h2=(-3.4, -8), st=(-70, 11, -14), e='-', m=2, tail=5),
 '凑近': dict(y=-.4, le=5, cap=(-7, 0, -.6), h=(1.6, 3.6), st=(-48, 11, 14), e='O', tail=3, m=1)}
# ═════ 03 背大麻袋：让一步。脚真迈开，麻袋往反方向甩
TAP, TPB, GUN, STP, TOR, CAR, MT, RUG = P5.TAP, P5.TPB, P5.GUN, P5.STP, P5.TOR, P5.CAR, P5.MT, P5.RUG
def rang(s):
    q = s.p; y0 = q.get('y', 0); fx = q.get('fx', (27, 39)); ly = q.get('ly', (0, 0)); g, dx, dy, sq = q.get('sk', (0, 0, 0, 0)); st = q.get('sit', 0)
    T0 = lambda t: K._turn(t, g, 30, 46, dx, dy+y0*.8); T = lambda t: T_(T0(t), lambda x, y: (27+(x-27)*(1+.035*sq), 47+(y-47)*(1-.05*sq)))
    shin(s, 29+(fx[0]-27)*.4, 54+y0, fx[0], ly[0], TAP[:4], TAP[0], 2.7); P5.gunny(s, T); LT = s.W(T('35,22')), s.W(T('38.6,34'))
    if not st: shin(s, 39+(fx[1]-39)*.4, 54+y0, fx[1], ly[1], TAP[:5], TAP[0], 2.9)
    P = lambda t: T_(t, lambda x, y: (x+q.get('bx', 0)*np.clip((60-y)/20, 0, 1), y+y0*np.clip((63-y)/9, 0, 1)))
    m = s.b(P('23,56 23,49 28,43 35,39.6 42,38 47,41 47.4,47 45,54 40,58 30,58.4') if not st else P('21,60 22,51 28,44 35,40 42,38.6 47,41 48,48 48,55 45,61.6 32,62.6'), TPB, 9, sh=GUN[0])
    for z, c in (('37,37 48,37 49,48 46,55 42,51 39,46', TAP[2]), ('41,38 47,40 47,46 44,43', TAP[3]), ('22,54 30,56.4 40,56 45,53 42,60 28,60', TPB[0]), ('33,54 38,52 42,53 40,57 34,57', TPB[1]), ('36,40 39,45 40,51 37.6,47 34.6,42', TPB[1])): s.ct(m, P(z), c)
    for z, c in (('24.6,49 28,46.4 32,47.6 34,51.4 33,56', TPB[1]), ('26,48.6 28.6,47.4 31.4,48.6', TPB[4])): s.ln(m, P(z), c)
    if st:                                                                                         # 坐着：两条腿往前伸，脚底朝前
        for i, (a, b, c) in enumerate(((33, 60, 45.6), (39, 60.6, 51))): u, w_ = s.at(a, b); lm(s, f'{u},{w_-1},3.1 {(u+c)/2},{w_-1.6},2.8 {c},61,2.2', TAP[:4] if not i else TAP[:5], 3, sh=TAP[0]); v(s, f'{c+.4},{62.8} {c-.2},{58.6} {c+2},{57} {c+3.6},{58.8} {c+3.6},{63}', TAP[1:6], 2, light=UP, sh=TAP[0])
    x, y = s.at(48.6+q.get('hx', 0)+q.get('bx', 0), 37+y0+q.get('hy', 0)); b = q.get('bk', 0); k = pt(QQ(x, y, face_f(b))('.6,-4.6')); p0, p1 = (P4.parse(z)[0][0] for z in LT)
    far = abs(p0[0]-k[0]) > 11; r = 1.75 if far else 1.2                                          # 麻袋甩远了：背带悬空，画厚一点，不然亮边把它刷成一根白线
    lm(s, f'{p0[0]},{p0[1]},{r} {(p0[0]+k[0])/2+.6},{(p0[1]+k[1])/2+.8},{r-.1} {k[0]},{k[1]},{r-.3}', STP, 2 if far else 1, sh=GUN[0])
    if not far: lm(s, f'{p1[0]},{p1[1]},1.2 {(p1[0]+k[0])/2},{(p1[1]+k[1])/2+1.4},1 {k[0]-1},{k[1]+.6},1', STP[:3], 1)
    P5.tapir(s, x, y, b, q['e'], q.get('n', 0), q.get('sn', 0))
    a, c = s.at(*P4.parse(P('41.6,46.4'))[0][0]); h = q.get('h'); sleeve(s, *P4.parse(P('41.6,46.4'))[0][0], TAP[:5], to=(a+h[0], c+h[1]) if h else None, sh=TAP[0], w=2.4, k=0)
MO = {      # sk = 麻袋 (转几度, 挪 x, 挪 y, 压扁)。让的时候身子先走，麻袋留在后头；脚踩实了，麻袋才整个甩过来
 '里1': dict(fx=(26, 45), ly=(0, 6), y=-1, bx=-1, sk=(9, 3, 0, -.6), hx=-1, hy=-1, n=-6, e='o', h=(8, -1)),
 '里2': dict(fx=(23, 45), ly=(0, 0), y=3, bx=2.4, sk=(-17, -3, 1.6, 1.4), hx=1.6, hy=1, n=6, e='-', h=(9, 3)),
 '里稳': dict(fx=(25, 42), y=1.2, bx=.8, sk=(6, 1.4, 0, .6), hx=.4, hy=.2, n=2, e='o', h=(6, 4)),
 '外1': dict(fx=(20, 39), ly=(5.6, 0), y=-1, bx=2, sk=(-10, -3, -1, -.6), hx=.4, hy=-1.4, n=-4, e='o', h=(2, 5)),
 '外2': dict(fx=(20, 41), ly=(0, 0), y=3, bx=-2, sk=(18, 5, 2, 1.4), hx=-2.4, hy=1.6, n=9, e='-', h=(0, 6)),
 '外稳': dict(fx=(23.6, 40), y=1.2, bx=-.6, sk=(-6, -1, 0, .6), hx=-.4, hy=.2, n=2, e='o', h=(4, 5)),
 '愣': dict(y=.4, hx=-1.6, hy=-1.4, n=-9, sn=.7, e='O', sk=(3, 0, 0, .3), h=(3, 6)),
 '坐1': dict(y=4, fx=(25, 44), bx=-1, sk=(9, 1, 3, .4), hx=-1, hy=1, n=4, e='-', h=(6, 5)),
 '坐2': dict(sit=1, y=8, bx=0, sk=(-5, -4, 4.4, 3), hx=-1, hy=1.6, n=-3, e='o', h=(6, 6)),
 '坐看': dict(sit=1, y=8, bx=0, sk=(-3, -4, 4.2, 2.4), hx=.6, hy=.4, n=-10, sn=.6, e='O', h=(6, 6))}
# ═════ 06 驮四卷席：让一步，三卷席子歪着晃
def gun3(s, g=0, dy=0, j=0, k=0):
    """三卷席子和捆绳：整摞转 g 度，最上头那卷另外滑 j，k = 滚了几度"""
    F = lambda x, y: P4.parse(K._turn(f'{x+(j if y < 30 else 0)},{y}', g, 30, 44, 0, dy))[0][0]; W = lambda t: T_(t, lambda x, y: F(x, y)); s.b(W('22,34 30,24 37,34 36,42 23,42'), [MT[1][0]]*2, 3)
    for x, y, r, R, a in ((22.4, 36, 7.4, MT[1], 200), (36.8, 36.2, 7.2, MT[2], 320), (29.8, 24.6, 7.4, MT[0], 40)): P5.roll(s, *s.at(*F(x, y)), r, R, a+k*(y < 30)+g)
    for z in ('27.4,17.4 23.4,22 18.6,30 15.6,34.6 15,39.4 16.6,44', '32,17.4 36.4,22 40.6,30 43.4,34.6 44,39 42.6,44'): s.lb(' '.join(f'{p},.9' for p in W(z).split()), CRD, 1, MT[1][0])
def gui2(s):
    q = s.p; y0 = q.get('y', 0); fx = q.get('fx', (25, 47, 18, 39)); ly = q.get('ly', (0, 0, 0, 0)); D = lambda t, k=1.: T_(t, lambda x, y: (x+q.get('bx', 0), y+y0*k)); st = q.get('sit', 0)
    for hx, x, h in ((25, fx[0], ly[0]), (44, fx[1], ly[1])):
        if not st: P5.tleg(s, hx+q.get('bx', 0)*.6, 54+y0, x, h, TOR[:3], CAR[0])
    nx, ny = q.get('nk', (55.4, 43.4)); x, y = s.at(nx, ny); a, c = s.at(43+q.get('bx', 0), 51+y0); b = q.get('bk', 0); up = max(0, (43-ny)/8)
    n = lm(s, f'{a},{c},4 {(a+x)/2+1+up*1.4},{(c+y)/2+3},3.3 {x-1.4*face_f(b)},{y+2.4},2.7', TOR, 4, sh=CAR[0])
    for t in (.24, .44, .64, .84): px_, py_ = a+(x-a)*t, c+(y-c)*t; s.line(n, f'{px_-1.4},{py_-2} {px_+.8},{py_+1.4} {px_+1.6},{py_+5}', TOR[1])
    P5.torhead(s, x, y, b, q['e'], q.get('n', 0))
    m = s.b(D('12.6,53 13.4,47 20,43 32,41.6 43,43.6 48,48.6 47.6,53 42,56 30,57.4 18,56.4'), CAR, 8, sh=TOR[0]); s.ln(m, D('13,53.4 22,55 34,55.2 47.4,52.4'), CAR[4]); [s.ln(m, D(z), CAR[0]) for z in ('19,54.6 18.4,57', '27,55 27,57.6', '35,55 35.4,57.4', '42,53.6 43,56', '17,49 15,53', '24,50 23,54.6', '31,50 31,55', '38,50 39,54.6', '43.6,49 46,52.6')]
    gun3(s, *(lambda g, dy, j, k: (g, dy+y0, j, k))(*q.get('mt', (0, 0, 0, 0)))); P5.rug(s, lambda t: T_(t, lambda x, y: (x+q.get('bx', 0)*.6-q.get('rs', 0)*np.clip((y-45)/6, 0, 1), y+y0)))
    if st:                                                                                         # 坐下：四条腿收在壳底下，前面两只脚掌伸出来
        for i, (a, l) in enumerate(((12.6, 0), (39.6, 1))): u = 36+(a-36)*s.v.get('sx', 1); v(s, f'{u},{63.4}! {u+.4},{60.4} {u+4},{58.8} {u+8},{60} {u+9.6},{62} {u+9.4},{63.4}!', TOR[:5], 3, light=UP, sh=CAR[0]); [s.px(int(u+7+i_), 62, 'a', {'a': TOR[5]}) for i_ in (0, 2)]
        return
    for hx, x, h in ((19, fx[2], ly[2]), (39, fx[3], ly[3])): P5.tleg(s, hx+q.get('bx', 0)*.6, 55+y0, x, h, TOR[:5], CAR[0])
GUI = {      # mt = 席子 (整摞转几度, 高低, 最上头那卷滑几格, 滚几度)；fx = 后远、前远、后近、前近四只脚
 '里1': dict(fx=(25, 52, 18, 40), ly=(0, 5.6, 0, 0), y=-1.4, bx=-1, mt=(5, 0, 2, 20), rs=-2, nk=(54, 40), n=-8, e='o'),
 '里2': dict(fx=(21, 52, 17, 44), y=2, bx=2.6, mt=(-13, 1, -5, -50), rs=3, nk=(58, 45), n=4, e='-'),
 '里稳': dict(fx=(23, 49, 18, 41), y=.8, bx=1, mt=(5, 0, 2, 0), rs=-1, nk=(56.4, 43.6), e='o'),
 '外1': dict(fx=(25, 45, 13, 39), ly=(0, 0, 5.4, 0), y=-1.4, bx=1.6, mt=(-6, 0, -2, -20), rs=2, nk=(56.6, 40.6), n=-6, e='o'),
 '外2': dict(fx=(22, 46, 13, 38), y=2, bx=-2, mt=(13, 1, 5, 50), rs=-3, nk=(52.6, 45.6), n=8, e='-'),
 '外稳': dict(fx=(24, 46, 16, 39), y=.8, bx=-.6, mt=(-5, 0, -2, 0), rs=1, nk=(54.6, 43.8), e='o'),
 '伸': dict(y=-.6, nk=(57.4, 31.4), n=-8, e='O', mt=(-3, 0, -1, 0)),
 '伸回': dict(y=-.6, nk=(52.4, 32), bk=1, n=4, e='O', mt=(-2, 0, 0, 0)),
 '坐1': dict(y=3, fx=(23, 49, 15, 42), mt=(4, -.6, 2, 20), rs=-1, nk=(54.6, 45), n=4, e='-'),
 '坐2': dict(sit=1, y=6.4, mt=(-4, .8, -3, -30), rs=2, nk=(57, 41.6), n=-4, e='o'),
 '点头': dict(sit=1, y=6.4, mt=(1, 0, 0, 0), nk=(58, 50), n=20, e='-'),
 '蹭': dict(sit=1, y=6.4, mt=(6, 0, 6, 70), rs=0, nk=(56, 43), n=-2, e='-')}
ANI = dict(      # 动作：放哪几格，一格 0.1 秒
 dai=dict(itch='抽1 抽1 抽2 抽2 抽1 抽2', swell='鼓1 鼓1 鼓1 鼓2 鼓2 鼓2 鼓3 鼓颤 鼓3 鼓颤 鼓3 鼓颤', sneeze='喷1 喷1 喷2 喷2 喷3 瘪 瘪 瘪 瘪 瘪 缓 缓', giggle='乐1 乐1 乐2 乐2 乐1 乐1 乐2 乐2 乐1 乐1 0 0', hold='捂1 捂1 捂1 捂2 捂2 捂2 捂2 捂2 捂1 捂1 捂回 捂回 捂回 捂回', burst='鼓1 鼓3 鼓颤'),
 ke=dict(tickle='挠1 挠1 挠2 挠2 挠3 挠3 挠2 挠2', brace='蹲', slide='滑1 滑2 滑1 滑2 滑1 滑2 滑1 滑2', land='站稳 站稳 站稳', hop='蹦1 蹦1 蹦2 蹦2 蹦1 蹦1 蹦2 蹦2 蹦1', peer='凑近'),
 mo=dict({'in': '里1 里1 里2 里2 里2 里稳', 'out': '外1 外1 外2 外2 外2 外稳'}, gawk='愣', sit='坐1 坐1', seat='坐2 坐2 坐2 坐2 坐2 坐看 坐看 坐看 坐看', up='坐1 坐1'),
 gui=dict({'in': '里1 里1 里2 里2 里2 里稳', 'out': '外1 外1 外2 外2 外2 外稳'}, crane='伸 伸 伸 伸 伸回 伸回 伸回 伸回 伸', sit='坐1 坐1', seat='坐2', nod='点头 点头 点头 坐2', brush='蹭 蹭 蹭 坐1 坐2' if 0 else '蹭 蹭 蹭 蹭 坐2', up='坐1 坐1'))
LOOP = ('seat', 'brace', 'gawk', 'peer', 'walk_cao', 'idle_cao', 'slide')
WHO = dict(dai=(ti, DAI), ke=(nao, KE), mo=(rang, MO), gui=(gui2, GUI))
import er2 as E2; WHO.update(E2.WHO2); ANI.update(E2.ANI2); LOOP += E2.LOOP2      # 后三件的新格在 er2.py
def SRC(n):
    """(画法, 哪个文件的画布, 高矮胖瘦)"""
    M, d = next((M, S[n]) for M, S in ((P5, P5.ST5), (P4, P4.ST4), (H.P3, H.P3.ST3), (H.PA, si.STR)) if n in S); return d[1], M, {**K.SAMPLE[d[3]][1], **(dict(sx=1, sy=1) if M is P5 else {})}
def draw(n, q, f): _, M, V = SRC(n); s = (P4 if M is P5 else M).B(dict(q), V); f(s); s.a[64:] = False; return si.clean((P4 if M is P5 else M).rim(np.array(s.tidy().im())))
def fix(n, L_):
    o = draw(n, {}, SRC(n)[0]); plain = H.PIN[n][1] if n in H.PIN else (o == BASE(n)[1][0]).all(); return L_ if plain else lian.FIX(H.W[n][-2:], [o]+L_)[1:]
_B = {}
def BASE(n):
    if n not in _B: j, d, C = L.load(H.W[n], ('两个人的事',)); _B[n] = j, [si.clean(q) for q in C]
    return _B[n]
def new(n): f, X = WHO[n]; return dict(zip(X, fix(n, [draw(n, q, f) for q in X.values()])))
def cao(n='ke'):
    """14 站着、走着、躲灯的那几格，手里添一根草。原来那一格不重画，只把草盖上去"""
    j, C = BASE(n); A = j['anims']; w, f, h, i = P4.ST4[n]; F = sorted({*A['idle']['frames'], *A['walk']['frames'], *A['bow']['frames'], *A['unbow']['frames']}); PO = P4.POSE+[dict(e='O', hush=0), dict(e='o', hush=1), dict(do=1), dict(do=2)]; V = K.SAMPLE[i][1]; o = {}
    for k in F:
        R = []
        for on in (0, 1):
            q = dict(PO[k]); u = q.pop('hush', None); s = P4.B(q, V); P4.ARMS.clear(); f(s) if u is None else h(s, u); X, Y = P4.ARMS[-1][2]
            if on:
                b = s.a.copy(), s.rgb.copy(); s.a[:] = False; straw(s, X+.6, Y-.6, -58, 12, 16); R = s.a.copy(), s.rgb.copy()
        a = C[k].copy(); hand = np.zeros((68, 80), bool); hand[int(Y)-1:int(Y)+2, int(X)-1:int(X)+3] = a[int(Y)-1:int(Y)+2, int(X)-1:int(X)+3, 3] > 0; m = R[0] & ~hand; m[64:] = False; a[m, :3] = R[1][m]; a[m, 3] = 255; o[f'草{k}'] = a
    return o, {t+('_cao' if t in ('idle', 'walk') else '_bare'): [f'草{k}' for k in A[t]['frames']] for t in ('idle', 'walk', 'bow', 'unbow')}
def make(n):
    j, C = BASE(n); j = json.loads(json.dumps(j)); N = new(n); X = {k: v_.split() for k, v_ in ANI[n].items()}
    if n == 'ke': o, a = cao(); N.update(o); X.update(a)
    k0 = len(C); ix = {k: k0+i for i, k in enumerate(N)}; C = C+list(N.values())
    if n in ('guo', 'xie'): C = [E2.white(q) for q in C]
    for a, F in X.items(): j['anims'][a] = dict(frames=[int(k) if k.isdigit() else ix[k] for k in F], loop=a in LOOP, note='两个人的事')
    if n == 'ke': j['anims']['bow']['bare'] = sorted({*j['anims']['idle_cao']['frames'], *j['anims']['walk_cao']['frames'], *ix.values()})      # 手里拿着草的时候飞碟来了：缩着也还拿着（resident.gd 的 _ducks()）
    if n in E2.BARE: j['anims']['bow']['bare'] = sorted({*(ix[k] for k in E2.BARE[n])})      # 手里没包子的、头上顶着草的，飞碟来了也照那样缩
    j['count'] = len(C); j['tops'] = [int(np.where(q[..., 3].any(1))[0][0]) for q in C]
    for k, z in (('eyes', None), ('look', 0)):
        if k in j: j[k] = j[k]+[z]*(len(C)-len(j[k]))
    return j, C, ix
if __name__ == '__main__':
    if _Q[1] == '出':
        for n in _Q[2:] or WHO:
            j, C, ix = make(n); w = H.W[n]; c = j['cols']; d = f'{Z}/{w}'; os.makedirs(d, exist_ok=True); bad = []
            for i, a in enumerate(C):
                ys, xs = np.nonzero(a[..., 3]); (set(np.unique(a[..., 3]))-{0, 255} or xs.min() < 1 or xs.max() > 78 or ys.min() < 1 or ys.max() > 63) and bad.append((i, [k for k, z in ix.items() if z == i], int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())))
                if i >= len(BASE(n)[1]) and ys.max() != 63: print('  脚离地', [k for k, z in ix.items() if z == i], ys.max())
            for x in [''] + ['_素']*os.path.exists(L.path(w, ('两个人的事',))[0]+'_素.png'):
                o = Image.new('RGBA', (c*80, 68*-(-len(C)//c))); [o.paste(Image.fromarray(q), (i % c*80, i//c*68)) for i, q in enumerate(C)]; o.save(f'{d}/{w}{x}.png')
            json.dump(j, open(f'{d}/{w}.json', 'w'), ensure_ascii=False, indent=1); print(n, w, '新格', len(ix), '毛病', bad)
    if _Q[1] == '看':
        z, n = int(_Q[3]), _Q[4]; N = new(n); N = {k: N[k] for k in _Q[5:] or N}; A = [BASE(n)[1][0]]+list(N.values()); o = Image.new('RGB', (-(-len(A)//2)*80*z, 2*68*z), '#b98f73')
        for i, a in enumerate(A): q = Image.fromarray(a).resize((80*z, 68*z), 0); o.paste(q, (i % -(-len(A)//2)*80*z, i//-(-len(A)//2)*68*z), q)
        o.save(_Q[2]); print(['0', *N])
