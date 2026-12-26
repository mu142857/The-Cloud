"""两个人的事，后三件的新格（12-25）：背上的草 niao×lei、矮棚 hu×shi、包子 guo×xie。er.py 读这里，看图、出图都用 er.py。
原来的画法在 pai.py、pai3.py、pai4.py，这里只是让脖子、身子、手能单独挪；什么都不给的时候跟原来那一格一模一样（er.py 会核对）。"""
import sys; _Q = sys.argv[:]; sys.argv = ['x', 'no']
import numpy as np, crowd as K, pai as PA, pai3 as P3, pai4 as P4
from pai4 import QQ, pt, lm, v, UP, PUP, WHITE, parse
from pai3 import gait, shank, bird, gourd, towel, hand7, LEAF, BUFFS, block, moss, toadface, crate, stonearm, GAP, FC7, GR7, SH7, FL7, TW7
sys.argv = _Q
T_ = lambda t, f: ' '.join(','.join('%.2f' % k for k in [*f(q[0], q[1]), *q[2:]])+'!'*c for q, c in parse(t))
GRS = PA.kr(94, .062, [.36, .45, .54, .63], 14) if hasattr(PA, 'kr') else LEAF[1:5]; DGR = PA.kr(94, .05, [.27])[0]
def grass(s, pts, tip=0, back=0):
    """嘴里叼的草、拽出来的草：至少三格粗，外头亮一条，底下暗。tip = 头上再长一片叶"""
    m = lm(s, pts, GRS, 2, sh=DGR); P = [q[0] for q in parse(pts)]
    if tip: a, b = P[-2], P[-1]; u = np.array(b[:2])-np.array(a[:2]); u = u/max(np.hypot(*u), .1); lm(s, f'{b[0]-u[0]*2},{b[1]-u[1]*2},1.2 {b[0]+u[1]*2.6+u[0]},{b[1]-u[0]*2.6+u[1]},.9', GRS[1:], 1)
    return m
# ═════ 10 长腿葫芦：脖子能伸、能缩、能给人拽着
def niao2(s):
    """hp = 头挪到哪（原来在 49,12.6），g 往下点几度，c = 脖子拱多少，sw = 葫芦歪几度，bx = 身子往后坐几格，m = 嘴里几根草，ft = 前后脚，fy = 抬脚"""
    q = s.p; X, Y = q.get('hp', (49, 12.6)); g = q.get('g', 0); fx = q.get('fx', (32, 39)); fy = q.get('fy', (0, 0)); sw = q.get('sw', 0); bx = q.get('bx', 0); I = lambda t: K._turn(t, sw, 32, 41, bx, 0)
    shank(s, 30+bx, 41, fx[0], fy[0], SH7[:4], back=1)
    if 'hp' not in q: s.lb('42,33,4.4 47.6,30,3.4 48.6,24.6,2.5 46.6,19.4,2.1 48,14.6,2.4', FC7[:5], 4)
    else:                                                                                            # 从胸口到后脑勺一条顺的弯；伸得越长越细
        B, E = np.array([42.+bx, 33.]), np.array([X-2.4, Y+2.6]); D = np.hypot(*(E-B)); r = np.clip(24/max(D, 1), .72, 1.06); C1 = np.array([48.4+bx, 32+q.get('c1', 0)]); C2 = np.array(q.get('c2', (E[0]-1.4, E[1]+6)))
        o = [(1-t)**3*B+3*t*(1-t)**2*C1+3*t*t*(1-t)*C2+t**3*E for t in np.linspace(0, 1, 7)]; s.lb(' '.join(f'{p[0]:.2f},{p[1]:.2f},{w:.2f}' for p, w in zip(o, (4.4, 3.8*r, 3.2*r, 2.8*r, 2.6*r, 2.4*r, 2.4))), FC7[:5] if D < 30 else FC7[1:], 4 if D < 30 else 3)
    gourd(s, I); x, y = s.at(X, Y); f = q.get('f', 1.); Q_ = QQ(x, y, f, g); m = q.get('m', 0)
    if m >= 3: grass(s, Q_('8,3.4,1.3 9.4,7,1.5 7,10.4,1'), 1); grass(s, Q_('6,3,1.3 5,7.4,1.5 1.6,9.6,1'))
    bird(s, x, y, q['e'], f, g)
    if m == 1: grass(s, Q_('9.6,2.4,1.2 13,4.4,1.4 14.4,8,1'), 1)
    if m == 2: grass(s, Q_('8.6,2.8,1.4 11,6,1.6 10,9.6,1.1'), 1); grass(s, Q_('10.4,2,1.2 14.4,2.6,1.3 17,5.4,.9'))
    if m >= 3:                                                                                       # 满嘴：腮鼓一块，草从嘴缝两头支出来
        grass(s, Q_('9,2.4,1.6 13.4,1.4,1.6 17,3.4,1'), 1); grass(s, Q_('9.4,3,1.5 13,6,1.6 14,9.6,1')); v(s, Q_('2,.6 5,-.2 6.8,1.6 5.4,4 2.4,3.8'), FC7[2:], 3, light=UP)
    if q.get('ck'): v(s, Q_('1.6,.6 4.8,-.6 7,1.4 5.6,4.4 2.2,4.2'), FC7[2:], 3, light=UP); grass(s, Q_('8.4,3.2,1.4 8,6.6,1.5 5.4,9.4,1'), 1)
    towel(s, lambda t: s.W(I(t)), q.get('tw', 0)); shank(s, 36+bx, 42, fx[1], fy[1], SH7, GR7[0]); hand7(s, 40.4+bx, 35.4, FC7[:5], GR7[0], 1.5, 'hang')
NIAO = {
 '看草': dict(hp=(53, 17), g=22, e='o', le=.6),
 '伸1': dict(hp=(57.6, 21), g=16, e='o', le=2, c2=(53, 22), tw=-1),
 '伸2': dict(hp=(62.6, 25.4), g=8, e='o', le=3, c2=(54, 24), tw=-2, sw=2),
 '叼1': dict(hp=(60, 23), g=2, e='-', le=1.4, c2=(52, 24), m=1, tw=1),
 '叼2': dict(hp=(56.6, 19.6), g=-6, e='-', le=-.6, c2=(50, 23), m=1, tw=2, sw=-2),
 '看天1': dict(hp=(45, 11), g=-46, e='o', le=-1, c2=(47.4, 19), tw=.6),
 '看天2': dict(hp=(43.6, 10.6), g=-52, e='-', le=-1.4, c2=(46.6, 18.6), tw=-.4, fy=(0, 4), fx=(32, 38)),
 '看天草1': dict(hp=(45, 11), g=-40, e='o', le=-1, c2=(47.4, 19), m=1),
 '看天草2': dict(hp=(43.6, 10.6), g=-46, e='O', le=-1.4, c2=(46.6, 18.6), m=1, tw=-1),
 '咬': dict(hp=(61.4, 27), g=12, e='O', le=3.6, c2=(54, 25), m=2, tw=-2, sw=2),
 '拽长1': dict(hp=(64.6, 25.4), g=-6, e='O', le=3.6, c2=(52, 31), ck=1, sw=4, tw=-3, bx=-6, fx=(25, 41)),
 '拽长2': dict(hp=(66, 26.6), g=2, e='-', le=4.4, c2=(52, 33), ck=1, sw=7, tw=2, bx=-8.4, fx=(24, 40)),
 '仰1': dict(hp=(41, 12), g=-34, e='-', le=-6, c2=(47, 20), m=3, sw=-12, tw=6, fx=(30, 45), fy=(0, 9)),
 '仰2': dict(hp=(44, 14), g=-16, e='O', le=-3, c2=(47, 20), m=3, sw=-5, tw=-3, fx=(30, 41)),
 '僵': dict(hp=(47.6, 12), g=2, e='O', le=-1, m=3, c2=(47, 19)),
 '嚼1': dict(hp=(48.6, 14), g=6, e='o', m=2, c2=(47.6, 20)),
 '嚼2': dict(hp=(48.2, 12.6), g=-3, e='-', m=2, c2=(47.4, 19)),
 '啃': dict(hp=(61.6, 30), g=26, e='-', le=3, c2=(56, 24), m=2, tw=-2, sw=2)}
# ═════ 15 背上长草的石摞：回头、被拽、蹲下
def tuft(s, g_=0, f_=0, pull=None):
    """背上那撮草；pull = 给叼住的那一把拉到哪（画布上的点，没缩放的数）"""
    if pull:                                                                                         # 一把草：根散着，越往嘴那头越攥成一股
        x, y = pull
        for (a, b), k, R in (((23.4, 30.4), 1.8, GRS[:3]), ((26.4, 27.4), .4, GRS), ((30.4, 25.6), -1.6, GRS[1:])): s.lb(f'{a},{b},1.5 {(a+x)/2+.6:.2f},{(b+y)/2+k*.5-.6:.2f},1.5 {x+1.4},{y+k*.3:.2f},1.1', R, 1, DGR)
    t_ = s.b(f'23.6,29.4 {24+g_*.3:.2f},{25.8+f_*.4:.2f} {24.6+g_*.7:.2f},{23+f_*.7:.2f}! {27.4+g_*.4:.2f},{23.8+f_*.5:.2f} {29.6+g_:.2f},{19.8+f_:.2f}! {31.4+g_*.6:.2f},{22.4+f_*.6:.2f} {34.8+g_:.2f},{20.8+f_:.2f}! {35+g_*.5:.2f},{23+f_*.5:.2f} {39.4+g_*.8:.2f},{22.8+f_*.7:.2f}! 38.6,26.6 34,26 28.6,27.4', GRS, 3)
    [s.ln(t_, z, LEAF[1]) for z in (f'27.4,27 {27.6+g_*.4:.2f},{24+f_*.5:.2f}', f'32,25.6 {32+g_*.6:.2f},{22.8+f_*.6:.2f}', f'35.4,25.6 {36+g_*.5:.2f},{23.6+f_*.5:.2f}')]
def lei2(s):
    """dn = 往下蹲几格，jl = 压扁，hx hy = 头挪多少，bk = 1 回头（头整个转到背后那边），gr = 草 (往前偏, 往下趴)，pull = 草给拉到哪，bw = 瞪眼的眉"""
    q = s.p; dn = q.get('dn', 0); fx = q.get('fx', (30, 41)); fy = q.get('fy', (0, 0)); N = K.warp(s, (lambda x, y: (x, y+dn)) if dn else None)
    block(s, 31, 55+dn, fx[0], fy[0], BUFFS[:4], 3.2); block(s, 40, 55+dn, fx[1], fy[1], BUFFS, 3.8)
    if dn > 4: s.a[63:] = False
    with N, K.warp(s, K.jelly(q.get('jl', 0), 34, 58)):
        m = s.b('19.6,46 20,37 24.4,29 32,24.6 40,25.4 46,30 49.4,38 48.4,47 45,54 36,57.6 26,56 21,51.6', BUFFS, 15)
        for z, c in (('23,33 28,36.6 27,43 31,48', 1), ('28,36.6 34,35', 1), ('24.4,47 30,51 38,52.6', 0), ('22.4,36 26,29.6 32,26', 5), ('32,48.6 36,46 41,47.4', 1), ('24.4,34 28.8,37.6', 4)): s.ln(m, z, BUFFS[c])
        s.ct(m, '21,40 24,39 25.4,43 23,46 20,45', BUFFS[1]); s.ct(m, '33,28 37,27.4 38.4,30 35,31.6', BUFFS[4]); s.ct(m, '24,52 34,55 45,51 44,56 34,59 25,57', BUFFS[1])
        moss(s, '21.6,34.6 24,28.4 30,24.4 37,23.6 42,25.8 39.6,28 36,26.8 33.6,30 30,28.4 27.6,32.6 25,31.6 23.6,36', ()); tuft(s, *q.get('gr', (0, 0)), q.get('pull'))
        b = q['bk']; X, Y = 42-b*11+q.get('hx', 0), 36.6+q.get('hy', 0); toadface(s, X, Y, BUFFS, q['e'], b)
        if q.get('bw'):
            for x0 in (-3, 6.4): a, c = parse(s.W(f'{X+x0+.4},{Y-5.6}'))[0][0]; a, c = int(round(a-.5)), int(round(c)); s.px(a-2, c-2, 'dd../.ddd', {'d': BUFFS[0]})
    x, y = s.at(50, 53+min(dn, 3.6)); y = min(y, 56.4); crate(s, x+q.get('hx', 0)*.3, y, q.get('ct', 0)); stonearm(s, 45, 43+dn, BUFFS, GAP, to=(x-3+q.get('hx', 0)*.3, y-3.4))
LEI = {
 '草弯1': dict(gr=(-2, .4), pull=(21.4, 22.6)),
 '草弯2': dict(gr=(-3, 1), pull=(15.4, 19.6), e='O', hy=-1),
 '痒': dict(gr=(2.4, 0), e='O', hy=-2, hx=1, dy=-1.4, jl=-.7),
 '回头1': dict(bk=.45, e='-', hy=.6, le=-.6),
 '回头2': dict(bk=1, e='O', le=-1.6, hy=.6, gr=(-1, 0), ct=1),
 '拽1': dict(le=5, e='-', hx=3, hy=1.4, pull=(6.4, 25), gr=(-4, 1.6), fx=(25, 45), ct=-2),
 '拽2': dict(le=7, e='-', hx=4, hy=2.4, pull=(3.4, 25.6), gr=(-5, 2), fx=(25, 45), ct=2, jl=.5),
 '拽0': dict(le=3, e='-', hx=2, pull=(13, 23), gr=(-3, 1), fx=(28, 45), ct=-1),
 '冲': dict(le=8, e='O', hx=5, hy=3, gr=(5, 1.4), fx=(27, 47), fy=(3, 0), ct=-4, dy=1.4),
 '瞪1': dict(le=3, hx=3, hy=-1, e='o', bw=1, gr=(-1, 0)),
 '瞪2': dict(le=5, hx=5, hy=.4, e='o', bw=1, gr=(1.6, 0), jl=.4),
 '蹲1': dict(dn=3.4, jl=.6, e='-', gr=(0, .6), hy=.6),
 '蹲2': dict(dn=7, jl=1.6, e='-', hx=1, hy=1.6, gr=(-1.4, -.6), le=-1),
 '蹲看': dict(dn=7, jl=1.4, e='o', bk=1, hy=0, gr=(-1, -.6), le=-1)}
# ═════ 17 高螺壳：卡在矮棚的草檐上。壳是硬的，不弯；要矮下去只能整个人趴低，壳跟着斜
from pai3 import gleg, geck, GEC, SHEL, kr
RAG = (0, 1, 1, 0, -1, 0, 2, 1, 0, 0, 1, -1)      # 檐底下的草长短不齐
def hu2(s):
    """dn = 趴低几格，sg = 壳往前歪几度，sx_ = 壳挪几格，hp = 头挪多少，nk 1 = 扭头往后看，fx fy = 四只脚（后远 前远 后近 前近），cut = 壳尖扎进草里：这一行往上不画"""
    q = s.p; dn = q.get('dn', 0); fx = q.get('fx', (36, 53, 31, 48)); fy = q.get('fy', (0,)*4); D = lambda y, k=1.: y+dn*k; tl = q.get('tl', 0); hx, hy = q.get('hp', (0, 0)); b = q['bk']
    s.lb(f'30,{min(D(56), 60.4)},2.6 23,{59.4+dn*.1},1.9 {17.6-abs(tl)*.3},{min(59.6+tl, 61.4)},1.3 {14.6-tl*.4},{min(56.6+tl, 60.6)},.9', GEC[:5], 3)
    gleg(s, 35, min(D(54), 59), fx[0], fy[0], GEC[:4], 1); gleg(s, 48, min(D(53), 58.4), fx[1], fy[1], GEC[:4])
    P = lambda t: T_(t, lambda x, y: (x, y+dn*np.clip((63.6-y)/9, 0, 1)))
    m = s.b(P('28,55 34,50 44,48.4 51,47 55,49.6 53,54.4 46,57.8 34,58.8'), GEC, 6); s.ct(m, P('30,57 38,56.4 47,55.6 53,51.6 54,55 46,59 34,60'), GEC[4]); s.ln(m, P('33,56 42,55.6 50,53'), GEC[1]); keep = s.a.copy()
    with K.warp(s, K.rock(q.get('sg', 0), 36, 54, q.get('sx_', 0), dn)):
        T = [(17, 10.4, 2, 2.6), (19.2, 15, 3.4, 3.4), (21.6, 21, 5.4, 4.6), (25, 28.4, 7.8, 5.6), (29, 37.4, 10.2, 6.8), (33.4, 47.4, 12.4, 7.8)]; c, z = np.cos(.42), np.sin(.42); s.tip = s.at(17, 8)
        for i, (x, y, w_, h_) in enumerate(T):
            p = lambda u, r: f'{x+w_*u*c+h_*r*z:.2f},{y-w_*u*z+h_*r*c:.2f}'; m = s.b(' '.join(p(u, r) for u, r in ((-1, .1), (-.86, -.7), (-.1, -1), (.8, -.8), (1.04, .1), (.8, .8), (0, 1), (-.8, .85))), SHEL, 6, sh=SHEL[0])
            if w_ > 5: s.ln(m, ' '.join(p(u, r) for u, r in ((-.9, .42), (-.2, .5), (.6, .4), (.96, .1))), SHEL[1]); s.ln(m, ' '.join(p(u, r) for u, r in ((-.7, -.36), (0, -.5), (.7, -.4))), SHEL[4]); [s.ct(m, f'{p(u, -.9)} {p(u+.2, -.3)} {p(u+.12, .5)} {p(u-.06, .5)} {p(u, -.3)}', SHEL[2]) for u in ((-.3+i*.07,) if i < 5 else (-.5, .22))]
        s.ct(s.a, '18,18.4! 21,17 21.6,20 19,21', SHEL[1]); m = s.b('42.4,42 45.6,43.6 47.6,48 46.6,53 43.6,55.6 44.4,49', kr(40, .050, [.40, .48, .56, .62], 10), 3, sh=SHEL[0]); s.ln(m, '43.6,43.4 45.8,48.6 44.6,54', SHEL[1])
    if 'cut' in q:
        for x in range(80): s.a[:q['cut']+RAG[x % 12], x] = False
    if dn > 4: s.a[63:] = False
    gleg(s, 30, min(D(55.4), 59.6), fx[2], fy[2], GEC, 1, SHEL[0]); s.lb(f'47,{D(50.4)},3.4 52,{D(48.6)+hy*.4},3.2 {55-b*3+hx},{D(46.6)+hy},3', GEC, 3, SHEL[0]); s.ln(None, f'48,{D(52.6)} 52.4,{D(51)}', GEC[1])
    gleg(s, 48.6, min(D(52.6), 58), fx[3], fy[3], GEC, 0, GEC[0]); x, y = s.at(57-b*3.4+hx, D(44.4)+hy); geck(s, x, min(y, 58.4), q['e'], P4.face_f(b), q.get('tg', 0))
def crawl(k, **o):
    """趴低了往前挤：四只脚照平常走路那条式子挪"""
    f, h = [], []
    for x, off in ((36, 0), (53, .5), (31, .5), (48, 0)):
        t = (k/8+off) % 1; st = 5.6
        if t < .5: f.append(x+st/2-st*t*2); h.append(0)
        else: u = t*2-1; f.append(x-st/2+st*(u*u*(3-2*u))); h.append(2*np.sin(np.pi*u))
    w = np.sin(k/4*np.pi); return dict(dict(dn=6+.5*w, sg=4+1.4*w, hp=(1+w, 2), e='-', fx=f, fy=h, tl=w*1.6), **o)
HU = {
 '磕': dict(dn=.6, sg=-9, sx_=-2.4, hp=(4.4, -2.4), e='O', tl=-3, le=1.4, fy=(0, 2, 0, 3)),
 '磕回': dict(dn=1.4, sg=3, sx_=-1, hp=(-3, 1.4), e='-', tl=2),
 '顶1': dict(dn=1, sg=-5, sx_=-.6, hp=(3.6, 1), e='-', tl=-1, fx=(33, 55, 27, 51)),
 '顶2': dict(dn=2.4, sg=-8, sx_=.4, hp=(5, 2.4), e='-', tl=2, fx=(33, 55, 27, 51)),
 '愣': dict(bk=1, hp=(-2, -2.6), e='O', tl=1),
 '压1': dict(dn=3.4, sg=2, hp=(1.4, 2.4), e='O', fx=(34, 55, 29, 50), tl=1),
 '压2': dict(dn=6.4, sg=5, hp=(2.4, 3.6), e='-', fx=(33, 57, 27, 52), tl=2),
 **{f'挤{k+1}': crawl(k) for k in range(8)},
 '弹': dict(dn=-2.6, sg=-3, hp=(1.4, -3.6), e='O', tl=-4, cut=15, fy=(0, 2, 0, 2)),
 '里1': dict(hp=(.6, -1), e='-', cut=15), '里2': dict(hp=(1, -.4), e='o', cut=15, tl=1, dn=.4),
 '里卡1': dict(dn=1.6, sg=6, sx_=1, hp=(-2.4, 1), e='-', cut=15, tl=-1, fx=(33, 55, 27, 51)),
 '里卡2': dict(dn=2.6, sg=9, sx_=.6, hp=(-3.6, 2), e='O', cut=15, tl=2, fx=(33, 55, 27, 51)),
 '松快': dict(dn=-1.4, sg=-2, hp=(1, -2.4), e='-', tl=-3)}
# ═════ 01 石摞：伸手把那截壳尖按下去，头上落一撮草
from pai3 import foot7, belly7, rug7, slab7, head7, rock7, ST7, HD7, RD7, QT
def wisp(s, X, Y, g, k=0):
    """落在羽冠上的那撮草：一小捆，两头毛；k = 甩到哪边"""
    q = lambda t: QT(X, Y, g)(t); HAY = kr(88, .078, [.50, .62, .72, .80], 10); m = v(s, q(f'-8,1.6 {-13-k},.4! -8,-2 {-11.4-k},-5.4! -5,-4.6 {-3-k*.6},-7.4! 0,-5 {5-k},-8! 5,-4.4 {11-k},-6! 8.4,-2.4 {14.4-k},.4! 9.4,1 {13-k},5.4! 7.4,2.6 {8.4-k},6.4! 4.4,2.8 0,2.6 -5,2.6'), HAY, 3, light=UP, sh=HD7[0]); [s.line(m, q(z), HAY[0]) for z in ('-7,-.4 1,-2.6', '-1,1 7,-1.8', '5,1.6 9,2.6')]; s.line(m, q('-5,-3 2,-3.8'), HAY[3])
def reach7(s, e, H, palm=0):
    """往上够的胳膊：上臂往前、肘朝外弯着，小臂竖起来，手掌平着盖在上头。e H = 肘和手（画布上的点），palm = 手往下扣几度"""
    A = np.array(s.at(44, 34.4)); E, Q = np.array(e, float), np.array(H, float); P4.ARMS.append([tuple(A), tuple(E), tuple(Q)]); g = lambda p, r: f'{p[0]:.2f},{p[1]:.2f},{r}'; w = Q-E; R = P3.AR7
    lm(s, g(A, 3.3)+' '+g((A+E)/2+[0, .6], 3)+' '+g(E, 2.3), R, 4, sh=GAP); lm(s, g(E, 2.5)+' '+g(E+w*.4, 2.7)+' '+g(E+w*.86, 1.8), R[1:], 3, sh=GAP); lm(s, g(E+[.3, .3], 1.7)+' '+g(E+w*.08, 1.6), HD7[:5], 2)
    v(s, QT(Q[0], Q[1], palm)('-2.6,-.6 -.6,-2.2 3,-1.8 5.4,-.2 6,2.2 4.4,1.8 3.2,1.2 2.8,2.8 1.4,1.4 -1.6,1.8'), HD7[1:], 2, light=UP, sh=RD7[0])
def shi2(s):
    if 'hush' in s.p: P3.shi_h(s, s.p['hush']); y, a, x = ((27.6, 5, 35), (41, 14, 37))[s.p['hush']]; u = pt(QT(x, y, a)('-4,-9.4')); return wisp(s, *s.at(*u), a+6)
    """le dy 照旧；hx hy g = 头挪多少、低几度；to = 手搁哪（画布上的点），hay = 头上那撮草歪几度，up = 眼睛往上瞟"""
    q = s.p; I = lambda t: t; fx = q.get('fx', (31, 40.6)); sl = q.get('sl', 0); foot7(s, 31, 55, fx[0], 0, ST7[:5]); foot7(s, 40, 55, fx[1], q.get('fy', 0), ST7); belly7(s, I, ST7); moss(s, '24,52 27,50 29.4,52.6 28,56 24.6,55')
    rug7(s, s.W, q.get('rg', 0))
    with K.warp(s, K.rock(sl, 36, 40)): slab7(s, I, RD7)
    b = q['bk']; f = P4.face_f(b); lm(s, s.W('32,29.4,3 39,29.2,3'), ST7[:3], 2, sh=GAP); x, y = s.at(34-b*2.4+q.get('hx', 0), 20.2+q.get('hy', 0)); g = q.get('g', 0)
    if g or f == 1: Q_ = QT(x, y, g)
    else: Q_ = lambda t: T_(t, lambda a, c: (x+a*f, y+c))
    head7(s, Q_, q['e'], 1. if g else f, q.get('tu', 0))
    if q.get('up'): a, c = pt(Q_('2.2,-2.4')); a, c = int(round(a-1.4)), int(round(c)); s.px(a, c-1, 'wdd/wdd/www', {'w': '#efd8b4', 'd': PUP})
    if 'hay' in q: u = pt(Q_('-4,-9.4')); wisp(s, u[0], u[1], g+q['hay'], q.get('hk', 0))
    if 'el' in q: reach7(s, q['el'], q['to'], q.get('pm', 0))
    elif 'to' in q: rock7(s, 44, 34.4, to=q['to'])
    else: rock7(s, 44, 34.4)
SHI = {
 '歪头': dict(g=13, hx=3, hy=1.4, e='o', le=1, sl=2),
 '歪头2': dict(g=-9, hx=2, hy=-.6, e='o', le=.6, sl=-1),
 '伸手': dict(g=-6, hx=0, e='o', le=.6, el=(53.4, 33), to=(57, 21), pm=-20, rg=1),
 '搭': dict(g=-7, hx=-1, e='o', le=1, el=(54.6, 27.4), to=(56, 11), pm=8, sl=-2, rg=1.6),
 '按1': dict(g=2, hx=0, hy=1, e='-', le=2.4, dy=.8, el=(57, 30), to=(57, 14), pm=14, sl=3, rg=-1),
 '按2': dict(g=9, hx=.6, hy=2.4, e='-', le=4, dy=2, el=(60, 33), to=(58.6, 17.6), pm=20, sl=6, rg=-2.4, fx=(28, 42)),
 '松手': dict(g=-24, hx=-3, hy=0, e='O', le=-5, dy=-.6, el=(48.6, 35), to=(52.4, 23), pm=-30, sl=-6, rg=4, tu=-3, fx=(29, 42), fy=2),
 '搭回': dict(g=-6, hx=-1, e='o', le=-1, el=(48.6, 41), to=(55, 36), rg=-1),
 '接草': dict(g=-15, hx=-2, hy=1.4, e='-', le=-3, dy=1, el=(48.4, 41), to=(55, 35), pm=0, sl=-3, rg=-3, hay=6),
 '顶草1': dict(e='O', up=1, hay=4), '顶草2': dict(e='O', up=1, hay=1, hy=.6, g=2),
 '甩1': dict(g=22, hx=4, hy=2, e='-', le=2, sl=5, hay=-24, hk=4, rg=3), '甩2': dict(g=-20, hx=-4, hy=1, e='-', le=-2, sl=-5, hay=26, hk=-5, rg=-3),
 '甩掉': dict(g=16, hx=3, hy=2, e='-', le=1.4, sl=3, rg=2),
 '草躲1': dict(e='O', hush=0), '草躲2': dict(e='-', hush=1),
 '叹1': dict(g=-7, hy=-1.6, e='-', dy=-1, sl=-1), '叹2': dict(g=17, hx=2, hy=3.4, e='-', dy=1.6, sl=3, rg=1.4)}
# ═════ 07 灯笼壳孩子：手里的包子没了
from pai3 import guo, guo_h, guo_back, guo_front, guo_stem, berry, bun, shin7, sleeve7, BERRY, PAPER
NIL = lambda *a, **k: None
def bare(f, *a):
    """原来那几格，手里不画包子"""
    old = P3.bun; P3.bun = NIL
    try: f(*a)
    finally: P3.bun = old
def guo2(s):
    """no = 照平常画、手空着；hush = 空手躲灯；其余自己摆：y 整个人高低，p 灯笼壳鼓多圆，lf 叶子竖几档，fl 叶尖往下耷拉，bx by 果子脸挪多少，m 嘴，h 手，bn 手里有没有包子"""
    q = s.p
    if q.get('no'): return bare(guo, s)
    if 'hush' in q: return bare(guo_h, s, q['hush'])
    if 'fx' not in q: return guo(s)
    y0 = q.get('y', 0); fx, fy = q['fx'], q.get('fy', (0, 0)); pf = q.get('p', 0); fl = q.get('fl', 0)
    shin7(s, 33, 55+y0, fx[0], fy[0], BERRY[:4], PAPER[0]); shin7(s, 39, 55+y0, fx[1], fy[1], BERRY, PAPER[0])
    J_ = K.warp(s, lambda x, y: (36+(x-36)*(1+.05*pf*np.clip(1-((y-46)/17)**2, .1, 1)), 57+(y-57)*(1+.03*pf)))
    with J_: guo_back(s, y0)
    with K.warp(s, lambda x, y: (x+q.get('lx', 0)*np.clip((34-y)/14, 0, 1.2), y+fl*np.clip(abs(x-35)/12, 0, 1)**1.3)): guo_stem(s, y0-pf*.75, q.get('lf', 0))
    b = q['bk']; x, y = s.at(39.4-b*3.4, 45.4+y0); berry(s, x+q.get('bx', 0), y+q.get('by', 0), q['e'], P4.face_f(b), mouth=q.get('m', 0))
    with J_: guo_front(s, y0, b)
    h = q.get('h', (5, 4)); a_, c_ = s.at(43, 53+y0); H = sleeve7(s, 43, 53+y0, BERRY, to=(a_+h[0], c_+h[1]), sh=PAPER[0], k=0)
    if q.get('h2'): a_, c_ = s.at(34, 53+y0); sleeve7(s, 34, 53+y0, BERRY[:5], to=(a_+q['h2'][0], c_+q['h2'][1]), sh=PAPER[0], k=0)
    if q.get('bn'): bun(s, H[0]+3, H[1]-1.6, q['bn'] > 1); s.px(int(round(H[0])), int(round(H[1])), 'aa', {'a': BERRY[3]})
def dash(k):
    """跑：四格一个来回，脚踩地那两格正好往后退一步；人离地的时候壳拉长，落下来压扁"""
    f, h = [], []
    for x, off in ((33, .5), (38, 0)):
        t = (k/4+off) % 1; st = 9
        if t < .5: f.append(x+st/2-st*t*2); h.append(0)
        else: u = t*2-1; f.append(x-st/2+st*u); h.append(6*np.sin(np.pi*(u*.8+.1)))
    up = (k % 2)*1.; return dict(fx=f, fy=h, y=-3.4 if up else -.6, le=5, p=1.4 if up else -1.6, lf=2, lx=-9, fl=-2 if up else 3, bx=2, e='O', m=3, h=(6, -4) if k < 2 else (3, 1), h2=(-8, -3) if k < 2 else (-7, 1))
GUO = {
 **{f'空走{k+1}': dict(no=1, ph=k) for k in range(8)}, '空站': dict(no=1), '空眨': dict(no=1, e='-'), '空躲1': dict(e='O', hush=0), '空躲2': dict(e='O', hush=1),
 '咬空1': dict(fx=(32, 39), e='-', m=3, h=(6.4, -5), by=-.6, bx=1), '咬空2': dict(fx=(32, 39), e='O', m=0, h=(6.6, -3), by=.4, bx=1, fl=2),
 '看手': dict(fx=(32, 39), e='o', m=2, h=(9, 1), by=1.4, bx=1.6, fl=3.4, le=1.4),
 '吓1': dict(fx=(30, 41), y=-5, fy=(6, 4), p=3.4, lf=2, e='O', m=3, h=(9, -5), h2=(-9, -4), bx=-1, by=-1),
 '吓2': dict(fx=(31, 40), y=.8, p=-3.4, lf=2, lx=-3, e='O', m=3, h=(7, -3), h2=(-7, -2), bx=-1.4, by=1.6, le=-3),
 **{f'跑{k+1}': dash(k) for k in range(4)},
 '探头': dict(fx=(31, 40), p=-1.6, lf=1, e='O', le=6, bx=3.4, by=.6, h=(3.4, 3), y=.6), '探头2': dict(fx=(31, 40), p=-2.2, lf=1, e='o', le=2, bx=1, by=1, h=(3, 3.6), y=.6),
 '捡1': dict(fx=(30, 41), y=3.6, p=-3, e='o', le=5, bx=3.4, by=2.6, h=(10, 6), fl=3, lf=1),
 '捡2': dict(fx=(31, 40), y=1.4, p=.6, e='-', m=1, le=1, h=(4, -.6), bn=1, fl=-2, lf=1), '抱': dict(fx=(32, 39), p=1.8, e='-', m=1, h=(3, -1.6), bn=1, fl=-3, lf=1)}
# ═════ 11 戴胜：嘴里叼着人家的包子
from pai4 import xie, hoopoe, wing7, legj, HP7, JR7, NEB, RAGJ, LICH, INK7, DARK
def nip(s, x, y, f, g): p = pt(QQ(x, y, f, g)('15,7.6')); bun(s, p[0], p[1])
def xie2(s):
    """no = 照平常画，嘴尖上多叼一个包子；其余自己摆：rk 罐子连身子往前栽几度，hp 头搁哪（转之前的点），g 头低几度，fan 冠羽，bn 叼着没有，op 张嘴，w 翅膀尖"""
    q = s.p
    if q.get('no'):
        old = P4.hoopoe
        def h2(s_, x, y, e, f=1., g=0, fan=0.): old(s_, x, y, e, f, g, fan); s_.beak = (x, y, f, g)
        P4.hoopoe = h2
        try: xie(s)
        finally: P4.hoopoe = old
        return nip(s, *s.beak)
    if 'hp' not in q: return xie(s)
    rk = q.get('rk', 0); f = P4.face_f(q['bk']); fx = q.get('fx', (28, 38.6)); g = q.get('g', 0); cr = q.get('cr', 0)
    legj(s, 31, 56+cr, fx[0], 0, NEB[:3]); legj(s, 39.6, 56+cr, fx[1], q.get('fy', 0), NEB[1:])
    with K.warp(s, K.rock(rk, 36, 54, 0, cr)):
        m = s.b('26.6,33 36,31.6 47,33 47,36 36,37 26.4,36', JR7[:2], 2); s.ct(m, '28,33.4 36,32.4 45.6,33.4 45,36 28,36', DARK); N0 = s.at(36.8, 37)
    X, Y = s.at(*q['hp']); c = q.get('nk', (0, 0)); lm(s, f'{N0[0]},{N0[1]},4.2 {(N0[0]+X)/2+c[0]},{(N0[1]+Y)/2+c[1]+1},3.6 {X-1.4*f},{Y+3},3.3', HP7[:4], 3)
    if q.get('op'):                                                                                  # 嘴张开：下半片往下撇，中间是黑的
        Q_ = QQ(X, Y, f, g); v(s, Q_('3,1.4 8,3 12.4,8 12,11.4! 8.6,8.4 3.4,4'), NEB[:3], 1, light=UP, sh=HP7[0]); s.fill(s.blob(Q_('4,.6 9,1 13,5 11,7 7.6,4 4,2.6')), '#4a1f1c') if hasattr(s, 'fill') else None
    hoopoe(s, X, Y, q['e'], f, g-(8 if q.get('op') else 0), q.get('fan', .12))
    with K.warp(s, K.rock(rk, 36, 54, 0, cr)):
        j = s.b('28.8,35.6! 45.2,35.6! 44.6,38.8 50,42.6 52,48.6 49.4,54.6 43.6,58.6 30,58.6 24,54.6 20.6,48.6 22.4,42.6 28.8,38.8', JR7, 12, sh=DARK)
        s.ct(j, '23.6,46.4 25.6,42.6 30,40 34,39.8 30.6,42.6 27.4,47.4 24.8,50.6', JR7[5]); s.ct(j, '21,51 27,54.4 36,56 45,54.6 52,50 50,58 44,60 28,60', JR7[1]); s.ct(j, '43,39.6 48,42.4 50.6,47 49.6,51 46.6,46', JR7[3]); s.ln(j, '31.6,44.6 29.4,48 31.4,50.6 29.6,53.6', JR7[1]); s.ct(j, '24.4,50.6 28,49.6 29,52 26,53.6', LICH[1])
        s.ct(j, '43,41 47.6,41.6 49.4,45 47,48.4 43,47.4 41.4,44', DARK); s.ln(j, '42.6,48.4 47.4,49.2 50,45.6', JR7[5])
        r = s.b('25.4,33.4! 26.4,35.4 36,36.4 47,35.4 48,33.4! 48.4,36.4 45,38.6 36,39.4 28,38.6 25,36.4', JR7[1:], 2, sh=JR7[0]); s.ln(r, '27,36.4 36,37.4 46,36.4', JR7[5])
        m = s.b('27.6,38.4 36,39.6 45.6,38.2 46.4,41 37,42.6 27,41.4', RAGJ, 2, sh=JR7[0]); s.ln(m, '29,40.4 36.6,41.4 44.6,40', RAGJ[1]); x = q.get('rg', 0)+rk*.12
        m = s.b(f'33,41 37.4,41.4 {38+x*.5:.2f},45.4 {39+x:.2f},50.4! {36.4+x:.2f},49 {33.6+x:.2f},51.6! {32.6+x*.5:.2f},46', RAGJ, 2, sh=JR7[0]); s.ln(m, f'35.4,42.6 {35.6+x*.5:.2f},46 {36+x:.2f},49', RAGJ[1]); s.b('33,39.4 36.4,38.8 38,41 36,43 33.2,42.4', RAGJ[2:], 2, sh=RAGJ[0]); A = s.at(45, 44.6)
    w = q.get('w', (-.6, 9.8)); H = (A[0]+w[0], A[1]+w[1]); up = w[1] < 0; wing7(s, A, ((A[0]+H[0])/2+(3 if up else 4.2), max(A[1]+2, (A[1]+H[1])/2+1.4) if up else A[1]+w[1]*.42), H)
    if q.get('bn'): nip(s, X, Y, f, g)
XIE = {
 **{f'叼走{k+1}': dict(no=1, ph=k) for k in range(8)}, '叼站': dict(no=1), '叼眨': dict(no=1, e='-'),
 '瞧': dict(hp=(41, 27), g=34, e='O', fan=.7, rk=5), 
 '弯1': dict(hp=(47, 34), g=44, e='o', fan=.3, rk=16, nk=(1, -2), w=(-5, 8)), '弯2': dict(hp=(51, 44.6), g=58, e='-', fan=.2, rk=30, nk=(3, -3), w=(-9, 5), cr=1),
 '叼起': dict(hp=(47, 32), g=30, e='o', fan=.5, rk=14, nk=(1, -2), w=(-5, 8), bn=1), '低叼': dict(hp=(51, 44), g=54, e='o', fan=.2, rk=30, nk=(3, -3), w=(-9, 5), cr=1, bn=1),
 '喊1': dict(hp=(39.4, 22.6), g=-16, e='O', fan=1, op=1, w=(11, -8), rk=-3, rg=1), '喊2': dict(hp=(41.4, 23.6), g=-6, e='O', fan=.9, op=1, w=(13, -3), rk=4, rg=-1.4),
 '低头': dict(hp=(42, 28.6), g=46, e='o', fan=.5, rk=7, w=(2, 9)), '远望': dict(hp=(40.6, 23), g=-4, e='O', fan=.8, rk=3, w=(1, 9.4)),
 '看天1': dict(hp=(36.6, 24), g=-46, e='o', fan=.05, rk=-4, w=(-2, 9.6)), '看天2': dict(hp=(36, 23.4), g=-52, e='-', fan=.1, rk=-5, w=(-2, 9.6), fy=3),
 '偷看': dict(hp=(36.4, 24.6), g=0, e='o', bk=1, fan=.45, rk=-1)}
ANI2 = dict(
 niao=dict(eye_grass='看草', reach='伸1 伸1 伸2 伸2 伸2 伸2', pluck='叼1 叼1 叼2 叼2', sky='看天1 看天1 看天1 看天1 看天1 看天2 看天2 看天2', skyg='看天草1 看天草1 看天草1 看天草2 看天草2 看天草1', snap='伸2 咬 咬', hang='咬 拽长1 拽长1 拽长2 拽长2 拽长1 拽长1 拽长2 拽长2 拽长1 拽长2 拽长2', pop='仰1 仰1 仰1 仰2 仰2 仰2', freeze='僵', nibble='啃 啃 啃 啃', chew='嚼1 嚼1 嚼1 嚼2 嚼2 嚼2'),
 lei=dict(bent='草弯1 草弯1 草弯2 草弯2', itchy='痒 痒 痒', back='回头1 回头1 回头2 回头2 回头2 回头2 回头2 回头2 回头2 回头2 回头1 回头1', quick='回头1 回头2 回头2 回头2 回头2 回头2 回头2 回头1', haul='拽0 拽0 拽0 拽0 拽0 拽0 拽0 拽0', drag='拽1 拽1 拽2 拽2 拽1 拽1 拽2 拽2 拽2', lurch='冲 冲 冲', glare='瞪1 瞪1 瞪1 瞪1 瞪1 瞪1 瞪1 瞪2 瞪2 瞪2 瞪2 瞪2 瞪2', squat='蹲1 蹲1', offer='蹲2', peek='蹲看', rise='蹲1 蹲1'),
 hu=dict(bonk='磕 磕 磕 磕回 磕回 磕回', shove='顶1 顶1 顶2 顶2 顶2 顶1', huh='愣', huh2='里卡1', pressed='压1 压1 压2', low='压2', squeeze=' '.join(f'挤{k}' for k in (3, 4, 5, 6, 7, 8, 1, 2)), spring='弹 弹 弹', proud='里1 里1 里1 里1 里1 里1 里1 里1 里1 里1 里2 里2 里2 里2', stuck='里卡1 里卡1 里卡2 里卡2 里卡2 里卡1', pressed_in='压1 压1 压2', free='松快 松快 松快 松快'),
 shi=dict(tilt='歪头 歪头 歪头 歪头 歪头 歪头 歪头2 歪头2 歪头2 歪头2 歪头2', rest='伸手 伸手 搭 搭 搭', press='按1 按1 按2', hold='按2', let2='松手 松手 搭回 搭回', let='松手 松手 松手 接草 接草 接草', bow_bare='草躲1 草躲2', unbow_bare='草躲1', hay='顶草1 顶草1 顶草1 顶草1 顶草1 顶草1 顶草2 顶草2', shake='甩1 甩1 甩2 甩2 甩1 甩1 甩2 甩2 甩掉 甩掉', sigh='叹1 叹1 叹1 叹1 叹2 叹2 叹2 叹2 叹2', off='伸手 伸手'),
 guo=dict(walk_no=' '.join(f'空走{k}' for k in (3, 4, 5, 6, 7, 8, 1, 2)), idle_no='空站 '*16+'空眨 空眨', bow_bare='空躲1 空躲2', unbow_bare='空躲1', miss='咬空1 咬空1 咬空1 咬空2 咬空2 咬空2 看手 看手 看手 看手 看手 看手', jump='吓1 吓1 吓2 吓2', run='跑1 跑2 跑3 跑4 跑1 跑2 跑3 跑4', peep='探头 探头 探头 探头 探头 探头 探头2 探头2 探头2', grab='捡1 捡1 捡1 捡2 捡2 捡2', hug='抱 抱 抱 抱 抱 抱 抱 抱', munch='21 21 22 22 21 22 22 21 22 22'),
 xie=dict(walk_bun=' '.join(f'叼走{k+1}' for k in range(8)), idle_bun='叼站 '*14+'叼眨 叼眨', notice='瞧 瞧 瞧 瞧 瞧 瞧', pick='弯1 弯1 弯2 弯2 低叼 低叼 叼起 叼起', yell='喊1 喊1 喊2 喊1 喊2 喊2', oops='低头 低头 低头 低头 低头 远望 远望 远望 远望 远望', put='叼起 叼起 低叼 低叼 低叼 弯2 弯1 弯1', whistle='看天1 看天1 看天1 看天1 看天1 看天1 看天2 看天2 看天2 看天1', glance='偷看 偷看 偷看 偷看 偷看 偷看 偷看'))
BARE = dict(guo=[*(f'空走{k+1}' for k in range(8)), '空站', '空眨', '空躲1', '空躲2', '咬空1', '咬空2', '看手', '吓1', '吓2', *(f'跑{k+1}' for k in range(4)), '探头', '探头2', '捡1'], shi=['接草', '顶草1', '顶草2', '甩1', '甩2', '草躲1', '草躲2'])
LOOP2 = ('eye_grass', 'freeze', 'chew', 'offer', 'sky', 'skyg', 'huh', 'huh2', 'low', 'squeeze', 'proud', 'hold', 'hay', 'walk_no', 'idle_no', 'run', 'peep', 'walk_bun', 'idle_bun', 'whistle')
WHO2 = dict(niao=(niao2, NIAO), lei=(lei2, LEI), hu=(hu2, HU), shi=(shi2, SHI), guo=(guo2, GUO), xie=(xie2, XIE))
def eave():
    """矮棚檐口给壳尖顶得垂下来的一撮草，盖在壳尖外头（pairs.gd 的 cover）。一片片叶子，长短、粗细不一样"""
    from PIL import Image, ImageDraw; a = Image.new('RGBA', (19, 16)); d = ImageDraw.Draw(a); C = ['#421b17', '#52251e', '#743f2d', '#885137', '#ab6f4d']
    for x, l, k, c, w in ((2, 6, -1, 1, 2), (6, 10, -2, 0, 3), (11, 12, 1, 1, 3), (15, 7, 2, 0, 2), (4, 8, 0, 2, 2), (9, 14, 0, 2, 2), (13, 9, 1, 2, 2), (7, 7, -1, 3, 1), (11, 9, 1, 3, 1), (16, 5, 1, 3, 1), (2, 4, 0, 3, 1)):
        for y in range(l): d.line([(x+round(k*y/l), y), (x+round(k*y/l)+max(0, w-1-(y > l*.7)), y)], fill=C[c])
    for x in (3, 8, 12): d.point((x, 1), fill=C[4])
    a.save('../../art/characters/_新设计/正式/两个人的事/檐草.png')
BUN2 = K.ramp(78, .050, [.47, .62, .76, .87, .94], 6)
def white(a):
    """包子提亮：原来和手一个颜色，掉在地上找不着。五个颜色只有包子在用，整条换掉"""
    a = a.copy()
    for o, n in zip(P3.BUN, BUN2): m = (a[..., :3] == [int(o[i:i+2], 16) for i in (1, 3, 5)]).all(2) & (a[..., 3] > 0); a[m, :3] = [int(n[i:i+2], 16) for i in (1, 3, 5)]
    return a
def baozi():
    """掉在地上那只：跟手里那只同一张画法，咬过一口"""
    from PIL import Image; s = K.B({}, {}); bun(s, 40, 40, 1); a = np.array(s.tidy().im()); y, x = np.where(a[..., 3] > 0); Image.fromarray(white(a)[y.min():y.max()+1, x.min():x.max()+1]).save('../../art/characters/_新设计/正式/两个人的事/包子.png'); print(x.max()-x.min()+1, y.max()-y.min()+1)
