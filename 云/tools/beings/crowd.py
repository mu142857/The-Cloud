"""集市的路人和守摊的（12-25）：14 种身形，铺成 sand_crowd_01～18。一帧 80×68，脚底 (36,63)，朝右，19 格，格数和拍子照旧图。
  python3 -B crowd.py 看 图            18 张站着的、每一帧排开的、鹅，写成 图_*.png
  python3 -B crowd.py                  查一遍，再出 18 张到 art/characters/_新设计/正式/路人/
路人是背景：颜色收在暖褐、陶土、旧麻里，中间偏暗，明暗跨度小，眼睛只有两个点；光从正上方来（街上的人随机左右翻，翻了也对），亮边只在头顶断断续续一点。
身子的点都先过 W()：脚不动，越往上越跟着前倾、下沉，所以每种身形只画一遍。"""
from formal import *
UP = (.12, -.80)
# 色阶：暗到亮。放到街上看过以后整体往陶土红偏、明暗收窄：后头是亮天，太暗反而跳
from kit import ramp as _ramp
def ramp(h, C, Ls, dh=0): return _ramp(24+(h-24)*.76, C*1.25, [.31+(L-.25)*.80 for L in Ls], dh)
MUD = ramp(42, .040, [.27, .33, .39, .45, .51], 14); CLAY = ramp(38, .056, [.28, .35, .42, .48, .54], 14); ROCK = ramp(44, .036, [.29, .36, .43, .49, .55], 14)
HEMP = ramp(60, .044, [.31, .39, .47, .54, .60], 12); BARK = ramp(42, .040, [.25, .31, .37, .43, .49], 14); HUSK = ramp(54, .052, [.30, .37, .44, .51, .57], 14)
ROSE = ramp(30, .050, [.29, .36, .43, .50, .56], 16); LEAF = ramp(66, .046, [.29, .35, .42, .48, .54], -14); SKIN = ramp(34, .054, [.33, .41, .49, .56, .61], 16)
SK2 = ramp(40, .056, [.30, .38, .46, .53, .58], 14); ORED = ramp(30, .062, [.31, .37, .43, .48]); OCH = ramp(68, .070, [.38, .46, .54, .60]); DARK = '#2b1a18'; DOT = '#1f1416'
POSE = [{}, dict(dy=.8), dict(le=3, dy=.4), dict(le=4, dy=1.4, e='-'), dict(bk=1, le=-1.4), dict(arm=1, le=.5), dict(arm=2, le=1.4), dict(arm=3, e='O', dy=-.6), dict(arm=4, le=-1.4), dict(arm=4, le=-2, e='-', bk=.4), dict(arm=2, le=4, dy=1)]+[dict(ph=i, dy=(0, .7, .9, .3)[i % 4]) for i in range(8)]
class B(S):
    """一个路人：带着姿势的画布"""
    def __init__(s, p, v):
        super().__init__(80, 68); s.p = {**dict(le=0, dy=0, bk=0, e='o', arm=0, ph=None), **p}; s.v = v
    def at(s, x, y): x = 36+(x-36)*s.v.get('sx', 1); y = 63.4+(y-63.4)*s.v.get('sy', 1); t = np.clip((60-y)/42, 0, 1.3); return x+s.p['le']*t, y+s.p['dy']*np.clip((61-y)/14, 0, 1)
    def W(s, pts):
        o = []
        for q, c in parse(pts): x, y = s.at(q[0], q[1]); o.append(','.join('%.2f' % k for k in [x, y]+q[2:])+'!'*c)
        return ' '.join(o)
    def b(s, pts, R, r=7, sh=None, bias=0): return v(s, s.W(pts), R, r, bias, sh, light=UP, clean=6)
    def lb(s, pts, R, r=3, sh=None): return v(s, s.limb(s.W(pts)), R, r, 0, sh, light=UP, clean=4)
    def ln(s, m, pts, c): return s.line(m, s.W(pts), c)
    def ct(s, m, pts, c): return s.cut(m, s.W(pts), c)
    def eyes(s, x, y, gap=4, back=None, c=DOT):
        """两个点。bk = 回头：眼睛挪到脸的另一头"""
        if back is not None and s.p['bk']: x += (back-x)*s.p['bk']
        x, y = s.at(x, y); x, y = int(round(x)), int(round(y)); k = {'o': 'd/d', '-': 'dd', 'O': 'dd/dd'}[s.p['e']]
        for i in (0, gap): s.px(x+i, y+(s.p['e'] == '-'), k, {'d': c})
    def legs(s, L, R, foot=2.6, lift=2.6, knee=1.2):
        """L = [(胯x, 胯y, 脚x, 半宽, 错开几成)]。踩着地的脚每帧正好往后退身子往前走的那么多，不打滑"""
        st = s.v['walk']*.4
        for hx, hy, fx, w, off in L:
            fx = 36+(fx-36)*s.v.get('sx', 1); X, Y = fx, 0
            if s.p['ph'] is not None:
                t = (s.p['ph']/8+off) % 1
                if t < .5: X = fx+st/2-st*t*2
                else: u = t*2-1; X = fx-st/2+st*(u*u*(3-2*u)); Y = lift*np.sin(np.pi*u)
            q, r = s.at(hx, hy); f = foot
            lm(s, f'{q},{r},{w} {(q+X)/2+knee},{(r+61.5-Y)/2},{w*.9} {X},{61.4-Y},{w*.85}', R, 3)
            if f: v(s, f'{X-f*.6},{63.4-Y}! {X-f*.6},{61.6-Y} {X+f*.4},{60.8-Y} {X+f*1.3},{62-Y} {X+f*1.3},{63.4-Y}!', R, 2, light=UP)
    def hand(s, x, y, R, w=1.7, rest='hang', sh=None):
        """一只细胳膊。胳膊肘总在手和肩膀的下头，所以怎么伸都是弯的"""
        k = s.p['arm']; x, y = s.at(x, y)
        if s.p['ph'] is not None: d = np.sin(s.p['ph']/8*2*np.pi)*1.6
        else: d = 0
        E, H = {0: {'hang': ((1.5+d*.5, 6), (3+d, 11)), 'hold': ((2, 6), (8, 5)), 'back': ((-4, 5), (-2, 9))}[rest], 1: ((4.5, 7.5), (10.5, 4.4)), 2: ((4, 7), (12, 5)), 3: ((6, 6), (6.5, -2)), 4: ((4, 6), (8, 3))}[k]
        arm(s, f'{x},{y},{w} {x+E[0]},{y+E[1]},{w*.95} {x+H[0]},{y+H[1]},{w*.9}', R, 3, sh=sh)
        if k in (1, 2, 4): X, Y = int(round(x+H[0])), int(round(y+H[1])); s.px(X+1, Y-1, {1: '.a/aa', 2: 'aa/a.', 4: 'a/a'}[k], {'a': R[3]})
        return x+H[0], y+H[1]
    def basket(s, x, y, w=5, h=6, R=HEMP, fill=LEAF):
        x, y = s.at(x, y); s.fill(s.blob(f'{x-w},{y} {x-w*.5},{y-2.6} {x+w*.3},{y-3} {x+w},{y}'), fill[2]); s.fill(s.blob(f'{x-w*.4},{y-.4} {x-w*.2},{y-2.4} {x+w*.4},{y-2.4} {x+w*.5},{y-.4}'), fill[3])
        m = v(s, f'{x-w-.6},{y}! {x+w+.6},{y}! {x+w*.75},{y+h} {x-w*.75},{y+h}', R[:4], 4, light=UP); s.line(m, f'{x-w},{y+1.6} {x+w},{y+1.6}', R[1])
    def pot(s, x, y, w=5, h=8, R=CLAY):
        x, y = s.at(x, y); v(s, f'{x-w*.45},{y-h}! {x+w*.45},{y-h}! {x+w*.4},{y-h*.72} {x+w},{y-h*.45} {x+w*.6},{y}! {x-w*.6},{y}! {x-w},{y-h*.45} {x-w*.4},{y-h*.72}', R, 5, light=UP); s.line(s.a, f'{x-w*.5},{y-h} {x+w*.5},{y-h}', R[4])
    def cloth(s, pts, R): m = s.b(pts, R, 4); return m
def stone(cx, cy, w, h, k):
    r = np.random.RandomState(k); q = [(-1, .1), (-.78, -.8), (-.05, -1), (.72, -.86), (1, -.1), (.84, .8), (0, 1), (-.8, .86)]
    return ' '.join(f'{cx+a*w*(1+r.uniform(-.1, .1)):.2f},{cy+b*h*(1+r.uniform(-.14, .1)):.2f}' for a, b in q)

def cairn(s):
    """石摞：几块扁石头摞成一个人，歪歪扭扭，走起来一块一块跟着晃"""
    o = s.v; R = o.get('R', ROCK); T = o['T']
    s.legs([(31, 55, 31, 2.4, .5), (39, 55, 40, 2.4, 0)], R[:4], 3)
    for i, (x, y, w, h, k) in enumerate(T[:-1]):
        m = s.b(stone(x, y, w, h, k), R if i % 2 else o.get('R2', MUD), 6, sh=DARK if i else None)
        s.ln(m, f'{x-w*.5},{y+h*.2} {x-w*.1},{y+h*.35} {x+w*.2},{y+h*.1}', (R if i % 2 else o.get('R2', MUD))[1])
    x, y, w, h, k = T[-1]; m = s.b(stone(x, y, w, h, k), R, 7, sh=DARK); s.eyes(x+w*.25, y-1, 4, x-w*.8)
    s.ln(m, f'{x-w*.7},{y-h*.3} {x-w*.4},{y+h*.3} {x-w*.5},{y+h*.8}', R[1])
    if o.get('tuft'): [s.ln(None, f'{x-w*.2+i},{y-h+1} {x-w*.2+i*2.2},{y-h-4+abs(i)}', LEAF[2+(i == 0)]) for i in (-1, 0, 1)]
    a = T[-2]; hx, hy = a[0]+a[2]*.3, a[1]+2
    if o.get('basket'): s.basket(a[0]+a[2]+1, a[1]+9, 5, 6)
    s.hand(hx, hy, SK2, 1.7, o.get('rest', 'hang'), DARK)

def crawler(s):
    """背壳的：一只大螺壳，底下六条腿，两根眼柄。走的时候三条三条换"""
    o = s.v; h = o.get('h', 0); R = o.get('R', HUSK); K = SKIN if not o.get('K') else o['K']
    s.legs([(28+i*7, 54, 25+i*8.4, 1.5, .5*((i+1) % 2)) for i in range(3)], K[:3], 1.6, 2, -1.2)
    # 软身子、头、眼柄
    s.b('24,51 34,48 46,46 54,43 58,45 58,50 53,54 42,57 28,56', K, 5); b = s.p['bk']
    for q in (0, 4.5): e = (55+q-b*6, 36-q*.2); s.lb(f'{52+q*.8},46,1.2 {53.4+q-b*2},41,1.1 {e[0]},{e[1]},1.3', K, 2); x, y = s.at(*e); s.px(int(round(x)), int(round(y))-1, 'dd' if s.p['e'] == '-' else 'd/d', {'d': DOT})
    # 壳：一圈套一圈
    m = s.b(f'13,51 11,{42+h} 15,{33+h} 24,{27+h} 34,{28+h} 43,{35+h} 47,45 44,52 30,55', R, 13, sh=K[0])
    s.ln(m, f'46,46 40,50 28,51 19,47 18,{40+h*.6} 24,{34+h} 32,{35+h} 36,{41+h*.5} 32,45 27,44 27,41', R[1]); s.ln(m, f'44,42 38,47 29,48 22,45 21,{40+h*.6} 25,{37+h*.8} 31,{38+h*.8} 33,41', R[3])
    for q in (f'22,{28+h} 17,{36+h} 18,40', f'33,{28+h} 31,{34+h}', '13,46 19,47'): s.ln(m, q, R[1])
    if o.get('load') == 'pots':
        s.ln(None, f'14,{38+h} 20,{30+h} 34,{29+h} 42,{35+h}', HEMP[3]); [s.pot(q, r+h, 3.4, 7, c) for q, r, c in ((17, 45, ORED+ORED[-1:]), (25, 41, CLAY), (40, 45, CLAY))]
    if o.get('load') == 'eggs':
        for q, z in ((22.6, 26), (27.4, 24.6), (32, 26.4), (25, 28), (30, 28)): x, y = s.at(q, z+h); v(s, f'{x-2.4},{y+1} {x-1.6},{y-2} {x+.6},{y-2.8} {x+2.2},{y-.6} {x+1.8},{y+2} {x-1.4},{y+2.2}', OCH if q == 25 else SK2[1:], 3, light=UP, sh=SK2[0])
        k = s.b(f'18,{28.6+h}! 36.6,{28.6+h}! 34,{33.6+h} 20.4,{33.6+h}', HEMP, 4, sh=R[0]); s.ln(k, f'19,{30.6+h} 27,{31.2+h} 36,{30.6+h}', HEMP[1])
    s.legs([(31+i*7, 55, 29+i*8.4, 1.6, .5*(i % 2)) for i in range(3)], K[:4], 1.8, 2, -1.2)
    if s.p['arm']: s.hand(51, 48, K, 1.5)

def wader(s):
    """长腿葫芦：身子是个干葫芦，架在两条长腿上，脖子弯着往前探"""
    o = s.v; R = o.get('R', HUSK); g = o.get('g', 0); b = s.p['bk']; e = s.p['le']
    s.legs([(32, 40, 31, 1.7, .5)], SK2[:3], 2.8, 5, 2.4)
    m = s.b(f'22,34 23,{27+g} 29,{22+g} 37,{23+g} 44,{28+g} 47,34 43,41 34,44 26,41', R, 10)
    s.ln(m, f'25,31 30,{26+g} 36,{26+g}', R[4]); s.ln(m, '26,38 34,41 42,38', R[1]); s.ln(m, f'33,{24+g} 31,32 33,42', R[1])
    s.lb(f'41,31,3.4 47,{26+g},2.4 {47-b*2},{20+g},2.2 {48-b*3},{16+g},2.4', R, 4)
    X = 49-b*5; h = s.b(f'{X-5},{16+g} {X-3},{11+g} {X+2},{10+g} {X+6},{13+g} {X+6},{17+g} {X+1},{20+g} {X-4},{19+g}', R, 6, sh=R[0]); s.lb(f'{X-1},{11+g},1.3 {X-3},{8+g},1.1 {X-5},{8.6+g},1', LEAF, 2)
    s.eyes(X, 14+g, 4, X-4)
    if o.get('cloth'): m = s.cloth(f'27,{23+g} 38,{23+g} 42,{28+g} 41,40 42,48 37,46 33,49 28,45 27,35', o['cloth']); s.ln(m, f'33,{25+g} 32,36 33,47', o['cloth'][0]); s.ln(m, '29,43 35,44 41,45', o['cloth'][1])
    if o.get('bag'): s.ln(None, f'44,{28+g} 38,32 32,35', HEMP[1]); s.b('25,35 34,34 37,39 34,45 27,45 24,40', HEMP[:4], 5, sh=R[0])
    s.legs([(37, 41, 38, 1.8, 0)], SK2[:4], 3, 5, 2.4); s.hand(43, 33, SK2, 1.5, 'hang')

def mover(s):
    """背着家当的：矮身子四条腿，背上摞得比自己还高"""
    o = s.v; K = o.get('R', MUD); L = o['load']
    s.legs([(25, 53, 24, 2.5, .5), (43, 53, 45, 2.4, 0)], K[:3], 3, 1.8, 0)
    m = s.b('15,50 19,44 30,41 43,42 50,46 49,53 41,57 25,57 17,55', K, 8)
    b = s.p['bk']; X = 54-b*3; h = s.b(f'{X-9},46 {X-5},40 {X+1},38 {X+6},41 {X+7},45 {X+2},49 {X-6},51', K, 6, sh=K[0]); s.eyes(X+1, 42, 4, X-5); s.ln(h, f'{X+3},47 {X+6},46', K[0])
    if L == 'sack':
        q = s.b('16,46 12,36 15,25 23,20 33,21 41,28 44,38 41,46 28,49', HEMP, 12, sh=K[0]); s.ln(q, '24,22 22,31 25,40', HEMP[1]); s.ln(q, '35,24 36,34 33,45', HEMP[1]); s.ct(q, '30,34! 38,33! 39,41! 31,42!', CLAY[2]); s.b('20,22 24,16 29,18 33,16 35,22 28,24', HEMP, 4); s.ln(None, '21,22 28,24 35,22', ORED[1])
    if L == 'mats':
        for y, c in ((44, HEMP), (37, OCH+OCH[-1:]), (30, HEMP), (24, HUSK)):
            w = 19-(44-y)*.25; q = s.b(f'{29-w},{y-3} {29+w},{y-4} {30+w},{y} {29+w},{y+3} {29-w},{y+3.6} {28-w},{y}', c[:4], 4, sh=DARK); s.ln(q, f'{31+w-2},{y-2} {29+w-3},{y} {31+w-2},{y+1.6}', c[0])
        s.ln(None, '22,20 20,34 21,47', BARK[1]); s.ln(None, '38,19 40,33 39,46', BARK[1])
    if L == 'home':
        q = s.b('14,46! 14,33! 27,31! 43,33! 43,46! 28,48!', BARK, 6, sh=K[0]); s.ln(q, '15,39 28,38 42,39', BARK[0]); s.ln(q, '28,32 28,47', BARK[0]); s.pot(20, 33, 5, 10, CLAY); s.pot(31, 32, 4, 7, HUSK); q = s.b('33,33 33,24 38,20 43,24 43,33', HEMP, 5); s.ln(q, '34,27 42,27', HEMP[1]); s.ln(None, '15,33 24,20 38,19 44,31', HEMP[1])
    s.legs([(21, 54, 20, 2.7, 0), (39, 54, 41, 2.6, .5)], K[:4], 3.2, 1.8, 0)
    if s.p['arm']: s.hand(47, 49, K, 1.8)

def bulb(s):
    """大叶球根：身子是颗球根，须根当脚，头顶一片干了的大叶子盖下来当凉棚"""
    o = s.v; g = o.get('g', 0); R = o.get('R', ROSE); A = o.get('A', LEAF)
    s.legs([(27, 56, 26, 1.4, .5), (33, 57, 32, 1.4, 0), (39, 57, 38, 1.4, .5), (44, 56, 45, 1.4, 0)], R[:3], 1.6, 2, 0)
    m = s.b(f'25,52 26,44 31,{36+g*.6} 35,{31+g} 39,{36+g*.6} 45,43 47,51 43,58 35,60 28,58', R, 10)
    for q in (f'34,{34+g} 29,44 29,56', f'36,{34+g} 38,45 36,58', f'38,{35+g} 44,46 43,56'): s.ln(m, q, R[1])
    s.lb(f'35,{34+g},2 34,{28+g},1.7 33,{23+g},1.6', A, 2)
    b = s.p['bk']*2
    q = s.b(f'9,{34+g} 13,{26+g} 22,{20+g} 34,{18+g} 47,{20+g} 57,{26+g} 62,{33+g} 58,{33+g}! 55,{36+g} 51,{31+g}! 46,{34+g} 41,{29+g}! 35,{31+g} 29,{28+g}! 24,{32+g} 20,{29+g}! 15,{35+g} 13,{32+g}!', A, 8, sh=R[0])
    s.ln(q, f'11,{31+g} 22,{23+g} 34,{21+g} 47,{23+g} 59,{31+g}', A[1])
    for a_, c_ in ((22, 24), (30, 28), (40, 41), (47, 51)): s.ln(q, f'{(a_+34)/2},{21+g} {a_},{24+g} {c_},{29+g}', A[1])
    s.eyes(38, 41+g*.5, 4, 30)
    if o.get('bird'): s.b('42,48 46,45 51,46 55,43 58,44 56,48 51,51 44,51', HUSK, 4, sh=R[0]); x, y = s.at(56, 44); s.px(int(x), int(y), 'd', {'d': DOT})
    s.hand(42, 48, R, 1.5, 'hold' if o.get('bird') else 'hang', R[0])

def clam(s):
    """扇贝：两片鼓鼓的壳合成一个圆胖子，朝前开着一道缝，眼睛在缝里"""
    o = s.v; R = o.get('R', CLAY); h = o.get('h', 0); b = s.p['bk']; n = 3 if s.p['arm'] in (1, 3) else 0
    s.legs([(31, 55, 30, 2, .5), (40, 55, 41, 2, 0)], SK2[:3], 3, 2, .6)
    s.b(f'28,57 33,{34+h} 46,{32+h} 55,40 54,50 46,57', [DARK, DARK, SK2[0]], 6)
    f = s.b(f'34,58! 38,46 46,{36+h-n*.4} 55,{33+h-n} 58,39 57,49 50,56 41,59!', R, 9)                                   # 前面那片小，露在后头
    s.ct(f, f'36,57 40,46 46,{36+h-n*.4} 54,{33+h-n} 55,41 53,49 47,55 41,58', DARK)
    m = s.b(f'35,59! 26,58 17,51 14,42 17,{33+h} 25,{27+h} 35,{26+h} 45,{29+h} 50,{35+h} 46,42 41,50', R, 13)
    for q in (f'34,58 24,50 16,43', f'35,58 27,44 20,{31+h}', f'35,57 34,42 32,{27+h}', f'36,56 40,42 43,{29+h}'): s.ln(m, q, R[1])
    s.ln(m, f'18,47 20,{37+h} 28,{31+h} 37,{30+h} 45,{34+h}', R[3]); s.ln(m, f'16,44 18,{34+h} 26,{28+h}', R[4])
    s.b(f'{44-b*2},{44+h*.5} {46-b*2},{39+h*.5} {51-b*2},{38+h*.5} {54-b*2},{42+h*.5} {51-b*2},{47+h*.5} {46-b*2},{48+h*.5}', SK2, 5); s.eyes(48-b*2, 41+h*.5, 4)
    if o.get('string'): s.ln(None, f'20,{38+h} 19,46 21,54', HEMP[3]); [s.pot(q, r, 3, 6, c) for q, r, c in ((18, 47, CLAY), (22, 53, OCH+OCH[-1:]), (17, 58, CLAY))]
    if o.get('basket'): s.basket(54, 52, 5, 6)
    s.hand(43, 49, SK2, 1.8, 'hold' if o.get('basket') or o.get('bun') else 'hang', DARK)
    if o.get('bun') and s.p['arm'] == 0: x, y = s.at(52, 52); v(s, f'{x-1},{y+2} {x},{y-2} {x+4},{y-2.4} {x+5},{y+1} {x+2},{y+3}', OCH, 3, light=UP)

def nut(s):
    """小果壳：孩子。圆圆一颗，两条短腿，走路一颠一颠"""
    o = s.v; R = o.get('R', HUSK); hop = 0 if s.p['ph'] is None else -1.2*abs(np.sin(s.p['ph']/8*2*np.pi)); y0 = hop
    s.legs([(33, 55, 32, 1.6, .5), (39, 55, 39, 1.6, 0)], SKIN[:4], 2.4, 2.6, .4)
    m = s.b(f'25,{49+y0} 27,{42+y0} 33,{38+y0} 40,{39+y0} 46,{44+y0} 46,{51+y0} 42,{57+y0} 34,{58.4+y0} 28,{56+y0}', R, 9)
    f = s.ct(m, f'34,{46+y0} 40,{43+y0} 47,{45+y0} 47,{53+y0} 40,{54+y0} 35,{51+y0}', SKIN[3]) if not s.p['bk'] else None
    s.ln(m, f'29,{42+y0} 28,{50+y0} 32,{57+y0}', R[1]); s.eyes(39, 47+y0, 4, 28)
    if o.get('cap'):
        q = s.b(f'24,{47+y0} 23.6,{41+y0} 27,{35.6+y0} 34,{33+y0} 41,{34.4+y0} 46.6,{39+y0} 48,{44.6+y0} 44,{45.4+y0} 36,{44+y0} 29,{45.6+y0} 26,{48+y0}', BARK, 7, sh=R[0]); s.lb(f'35,{34+y0},1.4 34,{30+y0},1.2', BARK, 2); s.ln(q, f'24,{41+y0} 34,{38+y0} 46,{41+y0}', BARK[1]); s.ln(q, f'30,{36+y0} 32,{42+y0}', BARK[1]); s.ln(q, f'41,{36+y0} 40,{42+y0}', BARK[1])
    else: s.lb(f'35,{39+y0},1.3 34,{34+y0},1.1', LEAF, 2); s.b(f'34,{35+y0} 28,{35+y0} 24,{31+y0} 30,{30+y0}', LEAF, 3); s.b(f'34,{35+y0} 38,{31+y0} 43,{32+y0} 39,{35+y0}', LEAF, 3)
    X = s.hand(41, 51+y0, SKIN, 1.4, 'hold')
    if o.get('bun') and s.p['arm'] in (0, 4): v(s, f'{X[0]-1},{X[1]+1} {X[0]},{X[1]-3} {X[0]+4},{X[1]-3} {X[0]+5},{X[1]} {X[0]+2},{X[1]+2}', OCH, 3, light=UP)

def drift(s):
    """枯木：一截拧着长的老木头，两条根当腿，枝杈断了留个茬"""
    o = s.v; R = o.get('R', BARK); g = o.get('g', 0)
    s.legs([(33, 50, 30, 2.6, .5)], R[:3], 3.4, 2.6, 1)
    m = s.b(f'28,54 29,44 27,35 28,{26+g} 31,{20.6+g} 31.6,{16.4+g}! 34,{19.6+g}! 37,{15+g}! 39.4,{18.8+g}! 42.6,{17.4+g}! 44.6,{25+g} 43,34 41,42 44,54 36,57', R, 8)
    for q in (f'32,{22+g} 31,32 34,42 33,54', f'38,{21+g} 39,{30+g*.5} 37,40 39,53'): s.ln(m, q, R[1])
    s.ln(m, f'30,{24+g} 29,34 31,44', R[3]); s.b(f'31,{27+g} 26,{26+g} 24.4,{28.6+g} 26,{31+g} 31,{32+g}', R, 3); s.ct(m, '33,46 36,44 37,48 34,50', R[0])
    s.ln(m, f'33,{31+g} 37,{32.4+g} 42,{31+g}', R[1])
    s.eyes(37, 26+g, 4, 30)
    if o.get('cloth'): C = o['cloth']; q = s.cloth(f'27,35 34,33 44,35 45,40 43,47 45,53 40,51 35,54 30,51 27,53 27,44', C); s.ln(q, '33,36 32,44 33,52', C[0]); s.ln(q, '39,36 40,44 39,50', C[0]); s.ln(q, '28,48 36,49 43,48', C[1])
    s.legs([(39, 50, 40, 2.8, 0)], R[:4], 3.6, 2.6, 1)
    if o.get('jar'): s.b(f'28,{19.5+g} 36,{17+g} 44,{19.5+g} 36,{22+g}', HEMP[:4], 2); J = s.b(f'33,{4+g}! 40,{4+g}! 39,{7+g} 44,{9+g} 46,{13+g} 43,{17.6+g} 37,{18.6+g} 31,{17.6+g} 27,{13+g} 29,{9+g} 34,{7+g}', CLAY, 7); s.ln(J, f'28,{12+g} 36,{14+g} 45,{12+g}', HEMP[2]); s.lb(f'40,{6+g},1 44,{6+g},1 45,{9.6+g},1', CLAY[1:], 2)
    s.hand(41, 38, R, 1.8, o.get('rest', 'hang'), R[0])
def jarcrab(s):
    """罐蟹：住在一只大陶罐里，六条腿和两只钳子从底下伸出来，眼睛从罐口冒出来看路"""
    o = s.v; R = o.get('R', CLAY); K = ORED+ORED[-1:]; b = s.p['bk']
    s.legs([(27+i*7, 54, 22+i*9.6, 1.6, .5*((i+1) % 2)) for i in range(3)], K[:3], 1.8, 2, -1.4)
    for q in (0, 5): x0, y0 = 36+q-b*5, 27-q*.3; s.lb(f'{35+q},33,1.4 {x0+.6},30,1.2 {x0},{y0-3},1.5', SK2, 2); x, y = s.at(x0, y0-4); s.px(int(round(x)), int(round(y)), 'dd' if s.p['e'] == '-' else 'd/d', {'d': DOT})
    m = s.b('27,31! 45,31! 44,35 51,41 53,48 48,57 41,59.4 31,59.4 24,57 19,48 21,41 28,35', R, 13, sh=DARK); s.b('25,29.4 36,28.4 47,29.4 47,32 36,33 25,32', R[1:], 3, sh=R[0])
    s.ln(m, '20.6,43 30,45.6 42,45.6 51.6,43', HEMP[1]); s.ln(m, '20,45 30,47.6 42,47.6 52.6,45', HEMP[2]); s.ln(m, '29,37 26,41 27.6,44', R[0]); s.ct(m, '30,51 37,50 38,56 31,57', R[3])
    s.ln(m, '44,37 47,40 45,43', R[0])
    s.legs([(31+i*7, 56, 28+i*9.6, 1.7, .5*(i % 2)) for i in range(3)], K[:4], 2, 2, -1.4)
    d = {0: (0, 0), 1: (2, -4), 2: (3, -2), 3: (-1, -8), 4: (1, -5)}[s.p['arm']]                             # 两只钳子，举得一高一低
    for (x, y), t, C in (((50, 50), .5, K[:4]), ((54, 53), 1, K)):
        x, y = s.at(x+d[0]*t, y+d[1]*t); lm(s, f'{x-7},{y+4.6},1.6 {x-3},{y+5},1.6 {x},{y+1},1.5', C, 2); v(s, f'{x-2.4},{y+1.4} {x-3.4},{y-2.4} {x-1.6},{y-5.4}! {x-.6},{y-2}! {x+1.6},{y-5.6}! {x+3.4},{y-2.4} {x+2},{y+1.8}', C, 3, light=UP, sh=DARK)

def bolster(s):
    """铺盖卷：一条胖毛虫，身上一节一节裹着旧布，前半截立起来，走起来一拱一拱"""
    o = s.v; Q = [(16, 55.6, 5.4), (22.6, 53.4, 7), (31, 52.4, 7.8), (39.6, 50.4, 7.6), (45.4, 43.4, 6.8)]; C = [HEMP, CLAY, HEMP, OCH+OCH[-1:], HEMP]; b = s.p['bk']; w = lambda i: 0 if s.p['ph'] is None else -1.7*max(0, np.sin(s.p['ph']/8*2*np.pi-i*1.25))
    s.legs([(19+i*6.4, 54, 18+i*6.6, 1.4, (i*.3) % 1) for i in range(5)], SK2[:3], 1.4, 1.6, 0)
    for i, (x, y, r_) in enumerate(Q):
        y += w(i); t = (0, 0, 0, .3, .6)[i]; m = s.b(' '.join(f'{x+r_*(np.cos(a)*.82):.2f},{y+r_*np.sin(a):.2f}' for a in np.linspace(0, 2*np.pi, 11)[:-1]), C[i], 6, sh=DARK); s.ln(m, f'{x-1.6},{y-r_*.8} {x-3},{y} {x-1.6},{y+r_*.8}', C[i][1]); s.ln(m, f'{x+2.4},{y-r_*.7} {x+1.4},{y} {x+2.4},{y+r_*.6}', C[i][3])
    X = 49-b*4; y = 34; h = s.b(f'{X-6},{y+1} {X-4.4},{y-4.6} {X+1},{y-6} {X+6},{y-3} {X+6.6},{y+2} {X+2},{y+5.6} {X-4},{y+5}', SKIN, 6, sh=DARK); s.eyes(X+1, y-1, 4, X-5)
    for q in (-2, 2): s.lb(f'{X+q},{y-5},1 {X+q-1-b*2},{y-9},.9 {X+q+1.4-b*4},{y-11.6},1.2', SK2, 2)
    s.hand(48, 45, SK2, 1.5, 'hold', DARK)

def hay(s):
    """草垛：一垛干草长了脚，腰上扎一根红绳，草缝里两点暖光是眼睛"""
    o = s.v; R = o.get('R', HUSK); b = s.p['bk']*8
    s.legs([(31, 56, 30, 2.2, .5), (41, 56, 42, 2.2, 0)], BARK[:4], 2.6, 2.8, .4)
    m = s.b('29,21! 32,19 32.6,15.4! 35.6,17.6 38.6,14.6! 39.6,18.4 43,18.6! 41.6,23 43.4,29 46,37 50,47 54,57! 50.6,56! 48.6,60! 45,57! 42,60.6! 38.6,57.4! 35,61! 31.6,57.4! 28,60.4! 25,57! 21,59.6! 20.6,55! 17.6,56! 22,46 26,36 28.6,28 30.6,24', R, 14)
    for q in ('35,20 30,33 26,44 24,56', '36,21 35,34 34,45 34,58', '37,22 41,33 44,44 47,56', '33,27 30,40 29,56', '39,29 40,42 40,56'): s.ln(m, q, R[1])
    for q in ('33,24 29,35 27,41', '37,27 38,36', '31,46 30,54', '43,47 45,54'): s.ln(m, q, R[4])
    for q in ('28,33! 23.6,34.6! 27,37!', '45,33! 49,35.6! 46,37.6!'): s.b(q, R[1:], 2)
    s.ct(m, f'{37-b},35.6 {41-b},34.6 {45.4-b*.8},35.8 {44.6-b*.8},38 {39-b},38.2', R[0])
    for q in (39, 43.4): x, y = s.at(q-b, 36.2); x, y = int(round(x)), int(round(y)); s.px(x, y+(s.p['e'] == '-'), 'dd' if s.p['e'] == '-' else 'od/dd', {'o': '#e0a860', 'd': DOT})      # 草缝里两点暖光
    q = s.b('24.4,43.4 36,46 48,42.8 48.8,45.4 36,48.6 23.6,46', ORED+ORED[-1:], 3, sh=R[0]); s.lb('30,46.6,1.2 28,50,1.1 29,53,.9', ORED, 2, R[0]); s.hand(45, 47, BARK, 1.6, 'hang', R[0])

def pouch(s):
    """口袋：一只扎了口的旧布袋，袋口一圈皱褶，肚子上一块补丁"""
    o = s.v; R = o.get('R', HEMP); b = s.p['bk']; k = 0 if s.p['ph'] is None else np.sin(s.p['ph']/8*2*np.pi)
    s.legs([(30, 56, 29, 2.4, .5), (41, 56, 42, 2.4, 0)], ROSE[:4], 3, 3, .4)
    q = s.b(f'31.6,33 27.6,28 {24-k*.6},{25.6+k}! {26-k*.6},{22+k} {30.4},{24.4} {33-k*.4},{20.6}! {37},{23.6} {41+k*.6},{20.8-k}! {43},{24} {48+k*.6},{24-k}! 45,28.6 41,33', R, 5); [s.ln(q, z, R[1]) for z in ('29,25 33,31', '36,24.6 36,31', '43.6,25 39.6,31')]
    m = s.b('33,31 40,31 47,36 52,45 52,54 46,59 36,60 26,59 20,54 20.6,45 26,36', R, 13); s.lb('31,31.6,1.7 36,32.6,1.7 42,31.4,1.7', ORED+ORED[-1:], 2, R[0]); s.lb('33,32.6,1 30,36,.9 31,38.6,.9', ORED, 1, R[0])
    for q in ('33,34 28,42 26,54', '37,34 37,40', '41,34 47,42 48,54'): s.ln(m, q, R[1])
    q = s.ct(m, '23.6,47! 31,45.6! 32,53! 25,54.6!', CLAY[2]); s.ln(q, '24.4,48.6 31,47', CLAY[3])
    s.eyes(41, 42, 5, 28); s.ln(m, f'{42-b*13},47.4 {44-b*13},48.4 {47-b*13},47.4', R[0]); s.hand(47, 47, ROSE, 1.8, 'hold' if o.get('bun') else 'hang', R[0])

def spire(s):
    """尖螺：驮着一根又尖又长的螺塔，斜斜往后仰，脑袋贴着地往前探"""
    o = s.v; R = o.get('R', ROSE); K = SK2; b = s.p['bk']
    s.legs([(33+i*7, 55, 29+i*8.6, 1.5, .5*((i+1) % 2)) for i in range(3)], K[:3], 1.6, 2, -1)
    s.b('28,53 38,49 48,49 55,46 59,48.6 59,53.4 52,57 38,58.4 29,57.4', K, 5); s.eyes(55-b*5, 49.4, 3, 49)
    for q in (0, 4): s.lb(f'{53+q-b*3},47.6,1.1 {53.6+q-b*5},43.4,1 {55+q-b*8},41,1.2', K, 2)
    T = [(17.4, 10.6, 2, 2.6), (19.4, 15.4, 3.6, 3.4), (22, 21.4, 5.6, 4.4), (25.2, 28.6, 7.8, 5.4), (29.2, 37.2, 10.2, 6.6), (34, 47.6, 12.6, 8)]
    for i, (x, y, w, h) in enumerate(T):
        c, z = np.cos(.42), np.sin(.42); m = s.b(' '.join(f'{x+w*u*c+h*v_*z:.2f},{y-w*u*z+h*v_*c:.2f}' for u, v_ in ((-1, .1), (-.8, -.7), (0, -1), (.8, -.75), (1, .1), (.8, .8), (0, 1), (-.8, .85))), R, 6, sh=R[0]); w > 5 and s.ln(m, f'{x-w*.7*c},{y+w*.7*z+1.4} {x+h*.4*z},{y+h*.5} {x+w*.7*c},{y-w*.7*z+1.6}', R[1])
    s.legs([(36+i*7, 56, 33+i*8.6, 1.6, .5*(i % 2)) for i in range(3)], K[:4], 1.8, 2, -1); s.hand(50, 50, K, 1.5, 'hold', K[0])

def scaly(s):
    """披鳞的：穿山甲那样，弓着背，两只手揣在胸前，尾巴拖着当第三条腿，头上扣一顶草帽"""
    o = s.v; R = o.get('R', BARK); b = s.p['bk']; k = 0 if s.p['ph'] is None else np.sin(s.p['ph']/8*2*np.pi)
    s.lb(f'25,51,5.4 18,57,4 {13+k*.6},60.4,2.6 {9+k},61.8,1.4', R, 4); s.legs([(30, 53, 30, 2.6, .5)], SK2[:3], 2.8, 2.8, .4)
    s.b('34,34 42,33 46,39 46,50 42,58 34,59', SK2, 6)                                                       # 肚皮
    m = s.b('43,30 45,34 40,40 38.6,48 38,58 30,60 22,57 20,47 23,38 29,31 36,28', R, 11)
    for i, q in enumerate(('24,38 29,41 34,38 40,37', '21,44 26,47 32,44 38,43', '20,50 25,53 31,50 38,49.6', '23,56 28,57.6 33,55 38,55.6')): s.ln(m, q, R[0]); s.ln(m, ' '.join(f'{float(z.split(",")[0])+1},{float(z.split(",")[1])+1.6}' for z in q.split()), R[3])
    X = 46-b*7; f = 1-2*b*.9; h = s.b(f'{X-6*f},29 {X-4*f},24 {X+2*f},22.6 {X+6*f},26 {X+12*f},31 {X+13*f},33.4 {X+7*f},33.6 {X},34.6 {X-5*f},33', SK2, 5, sh=R[0]); s.eyes(X+2, 28, 3, X-4)
    s.b(f'{X-9},25.6 {X-4},24 {X-3},19.6 {X+3},19.4 {X+4.6},23.6 {X+9},25 {X+4},27 {X-5},27.4', HEMP, 4, sh=SK2[0]); s.ln(None, f'{X-3},23.6 {X+4},23.2', ORED[1])
    s.legs([(37, 54, 39, 2.8, 0)], SK2[:4], 3, 3, .4); s.hand(40, 42, SK2, 1.8, 'hold', SK2[0])
KIND = {'罐蟹': jarcrab, '铺盖卷': bolster, '草垛': hay, '口袋': pouch, '尖螺': spire, '披鳞': scaly, '石摞': cairn, '背壳': crawler, '长腿': wader, '家当': mover, '大叶': bulb, '扇贝': clam, '果壳': nut, '枯木': drift}
T1 = [(36, 52, 13, 5.4, 1), (34, 43, 11, 5.2, 2), (37, 34, 12, 5, 3), (37, 23, 9, 7, 4)]
T2 = [(36, 53, 11, 6, 11), (33, 43, 13, 6, 12), (37, 31, 8.4, 7, 13)]
T3 = [(35, 54, 12, 4.4, 21), (37, 46.6, 10, 4.2, 22), (34.6, 39.4, 11, 4.2, 23), (36.6, 32.6, 8.6, 3.8, 24), (38, 24.6, 7, 5.6, 25)]
# 编号照旧图的个头和营生排：高的还是高的，小孩还是小孩。walk = 旧图走多快，一个不改
WHO = [
    ('石摞', dict(T=T1, tuft=1, sy=.98), '石摞，高个，肩上长着一撮干草'),
    ('扇贝', dict(basket=1, sx=.86), '扇贝，胖，挎一篮菜'),
    ('家当', dict(load='sack', sx=.86, sy=.93), '驮家当的，背一只打补丁的大麻袋'),
    ('背壳', dict(sx=.9, sy=1), '背壳的，六条腿，走得慢'),
    ('枯木', dict(cloth=ORED, g=0), '枯木，身上搭一块旧红布'),
    ('家当', dict(load='mats', R=CLAY, sx=.84, sy=.94), '驮家当的，摞着四卷席子'),
    ('果壳', dict(bun=1, sy=.98), '小果壳，孩子，啃饼'),
    ('枯木', dict(jar=1, g=4, R=BARK), '枯木，头上顶一只罐子'),
    ('大叶', dict(bird=1, sx=.8, sy=.88), '大叶球根，抱着一只小东西'),
    ('长腿', dict(sy=.88, sx=.92), '长腿葫芦，瘦高，慢吞吞'),
    ('罐蟹', dict(sx=.9), '罐蟹，胖，住在一只陶罐里'),
    ('铺盖卷', dict(sx=.88), '铺盖卷，矮，一条裹着旧布的胖毛虫'),
    ('草垛', dict(sx=.92, sy=.95), '草垛，大个，腰上扎一根红绳'),
    ('果壳', dict(cap=1, R=ROSE, sy=.88), '小果壳，孩子，扣着一只大人的壳斗'),
    ('石摞', dict(T=T2, basket=1, R=HUSK, R2=ROCK, sy=1.05), '石摞，矮壮，挎篮子'),
    ('口袋', dict(sx=.9), '口袋，扎了口的旧布袋'),
    ('尖螺', dict(sx=.86, sy=.93), '尖螺，驮着一根螺塔，边走边探头'),
    ('披鳞', dict(sx=.88), '披鳞的，弓着背，戴草帽，抄着手')]
WALK = [18, 14, 20, 11, 16, 20, 22, 16, 20, 18, 14, 11, 20, 22, 20, 18, 14, 16]
SAMPLE = [(k, dict(v_, walk=w)) for (k, v_, _), w in zip(WHO, WALK)]
def rim(a):
    """头顶断断续续一点暖光，别的边都不勾"""
    m = a[..., 3] > 0; t = m & ~np.roll(m, 1, 0); top = np.where(m.any(1))[0][0]; H, W = m.shape; y, x = np.mgrid[0:H, 0:W]; k = t & (y < top+(63-top)*.42) & ((x*7//5) % 5 != 0)
    a[k, :3] = np.round(a[k, :3]*.55+np.array([196, 142, 100])*.45); return a
def draw(kind, v_, p): s = B(p, v_); KIND[kind](s); return rim(np.array(s.tidy().im()))
# ═════ 鹅：集市桥洞里没人要的那只。换成一只陶壶似的长脖子小兽，两片干叶子当翅膀。动作还是那几样
GB = ramp(40, .052, [.33, .41, .49, .56, .62], 14); GL = ramp(62, .050, [.36, .44, .52, .58], -10)
def goose(p=None):
    """n = 脖子和嘴经过的点；wing 0 收着 1 半开 2 张开；turn 0～3 转身"""
    p = {**dict(n='42,50 44.4,45 44,39', head=(45, 37), wing=0, l=(34, 38), up=(0, 0), dy=0, e='o', open=0, flip=0, thin=0), **(p or {})}; s = S(80, 68); d = p['dy']; t = p['thin']
    for x, u, R in ((p['l'][0], p['up'][0], SK2[:3]), (p['l'][1], p['up'][1], SK2[1:4])): lm(s, f'{36+(x-36)*.5},{57+d},1.3 {x},{61.4-u},1.1', R, 2); v(s, f'{x-1.6},{63.4-u}! {x-1},{61.8-u} {x+3},{62-u} {x+3.4},{63.4-u}!', R, 2, light=UP)
    a, b = 26+t*5, 46-t*5
    if p['wing'] == 2: v(s, f'30,{50+d} 27,{42+d} 30,{35+d} 35,{40+d} 37,{49+d}', GL[:3], 4, light=UP)
    q = [q_ for q_, _ in parse(p['n'])]; lm(s, ' '.join(f'{x},{y+d},{w}' for (x, y), w in zip(q, (3, 2.2, 1.9, 1.8))), GB, 4)
    m = v(s, f'{a},{47+d} {a+3},{49+d} 33,{46.4+d} 40,{46+d} {b},{49+d} {b},{54+d} 40,{58.4+d} 32,{58.4+d} {a+2},{54+d}', GB, 8, light=UP); s.line(m, f'{a+2},{54+d} 35,{56.4+d} {b-2},{54+d}', GB[1])
    x, y = p['head']; y += d; hd = v(s, f'{x-3},{y} {x-1.4},{y-2.8} {x+2},{y-2.6} {x+3.2},{y} {x+1.6},{y+2.4} {x-2},{y+2.2}', GB, 4, light=UP)                       # 头像壶嘴，后头一个小把
    k = 1.6 if p['open'] else 0; v(s, f'{x+1.6},{y-1.4} {x+4},{y-1} {x+6},{y-2.6-k} {x+7.4},{y-3-k} {x+7.8},{y+.2} {x+7.2},{y+3.2+k} {x+5.8},{y+2.8+k} {x+4},{y+1.4} {x+1.6},{y+1.4}', OCH[:3], 3, light=UP); s.line(s.a, f'{x+7},{y-1.6-k} {x+7},{y+1.8+k}', DARK)
    s.px(int(round(x)), int(round(y-1)), {'o': 'd', '-': 'dd'}[p['e']], {'d': DOT})
    W = p['wing']; pts = [f'29,{50+d} 34,{48+d} 42,{50+d} 39,{55+d} 31,{55+d} 24,{51+d}', f'41,{52+d} 36,{46+d} 29,{43+d} 24,{45+d} 25,{50+d} 31,{55+d} 38,{56+d}', f'41,{52+d} 36,{44+d} 31,{36+d} 26,{34+d} 23,{40+d} 24,{47+d} 30,{54+d} 37,{56+d}'][W]
    if t < 1: g = v(s, pts, GL, 5, light=UP, sh=GB[1]); s.line(g, [f'27,{52+d} 33,{51.6+d} 39,{51.4+d}', f'27,{46+d} 32,{50+d} 38,{53+d}', f'26,{38+d} 30,{46+d} 38,{53+d}'][W], GL[0]); W and s.line(g, [f'26,{49.6+d} 31,{53+d} 36,{54+d}', f'25,{45+d} 29,{51+d} 36,{54.4+d}'][W-1], GL[0])
    a = np.array(s.tidy().im()); a = rim(a) if p.get('rim', 1) else a
    if p['flip']: o = np.zeros_like(a); o[:, :73] = a[:, 72::-1]; a = o                                                                                        # 绕着脚底 x=36 翻
    return a
GS = dict(n='42,50 45,45 45,37', head=(46, 35)); GH = dict(n='43,51 49,49 56,47', l=(32, 40)); NB = dict(n='42,50 45,45 42.4,39', head=(41, 38))
GP_ = [{}, GS, dict(n='42,50 46,45 45,37', head=(43.4, 35.4), back=1), dict(n='43,51 48,47 45,42 40,44', head=(35.4, 47), e='-', back=1), dict(n='43,51 48,47 45,42 39,45', head=(33.4, 48.6), e='-', back=1),
       dict(GS, wing=1), dict(GH, head=(58, 46), wing=1), dict(GH, head=(59, 46), wing=2, open=1), dict(GH, head=(58, 47), wing=1, open=1)]
for i in range(8):
    L = []; U = []
    for off in (.5, 0):
        t = (i/8+off) % 1
        if t < .5: L.append(36+(off == 0)*2-1+4-8*t*2); U.append(0)
        else: u = t*2-1; L.append(36+(off == 0)*2-1-4+8*(u*u*(3-2*u))); U.append(2*np.sin(np.pi*u))
    GP_.append(dict(n=f'42,50 {44.4+(i % 4 in (1, 2))*.8},45 {44+(i % 4 in (1, 2))*1.6},39', head=(45+(i % 4 in (1, 2))*1.8, 37), l=tuple(L), up=tuple(U), dy=(0, .6, .8, .2)[i % 4]))
GP_ += [dict(n='42,50 46,45 45,37', head=(43.4, 35.4), back=1), dict(n='39,49 42,44 40,37', head=(38, 35), back=1, thin=.8), dict(n='39,49 42,44 40,37', head=(41, 35), thin=.8, flip=1), dict(flip=1)]
def goose_cell(i):
    p = dict(GP_[i]); back = p.pop('back', 0)
    if not back: return goose(p)
    # 回头：头单独翻一面，嘴朝后
    x, y = p['head']; p = dict(p, rim=0); a = goose(p); X = int(round(x))
    bare = goose(dict(p, head=(-20, -20))); h = np.where((a != bare).any(-1)[..., None], a, 0); o = bare.copy()
    ys, xs = np.where(h[..., 3] > 0)
    for yy, xx in zip(ys, xs):
        nx = 2*X-xx
        if 0 <= nx < 80: o[yy, nx] = h[yy, xx]
    return rim(o)
# ═════ 出图
DST2 = OUT+'/正式/路人'
def cells(i): k, v_ = SAMPLE[i]; return [draw(k, v_, q) for q in POSE]
def sheet(n, F, note, com):
    import json
    J = json.load(open(f'{CH}/{n}/{n}.json')); assert J['count'] == len(F) and J['cols'] == 10; d = f'{DST2}/{n}'; os.makedirs(d, exist_ok=True); o = Image.new('RGBA', (800, 68*-(-len(F)//10)))
    for i, q in enumerate(F): o.paste(Image.fromarray(q), (i % 10*80, i//10*68))
    o.save(f'{d}/{n}.png'); t = open(f'{CH}/{n}/{n}.json').read(); t = t.replace(com, 'tools/beings/crowd.py').replace(json.dumps(J['note'], ensure_ascii=False)[1:-1], note, 1); json.loads(t); open(f'{d}/{n}.json', 'w').write(t); return J
BALD = ramp(66, .046, [.62, .74, .83, .90], 14)
def kid(q):
    """盖盖（14 号小果壳）帽子掉了那几套。cap：None 光头，或者 (挪x, 挪y, 转几度)；legs：两只脚 (x, 离地)；near、far：手；el：两个胳膊肘；up：眼睛往上看几格"""
    q = {**dict(cap=None, legs=((32, 0), (39, 0)), near=(38, 57), far=(48, 55), el=((33, 57), (44, 58)), up=0, look=0, y=0, mouth=0, hip=55, sho=(36, 52)), **q}; s = B({k: q[k] for k in ('le', 'dy', 'bk', 'e') if k in q}, SAMPLE[13][1]); R = ROSE; y0 = q['y']
    for hx, (fx, up), C in zip((33, 39), q['legs'], (SKIN[:3], SKIN[:4])):
        X = 36+(fx-36)*s.v.get('sx', 1); a, b = s.at(hx, q['hip']+y0); lm(s, f'{a},{b},1.6 {(a+X)/2+1},{(b+61.5-up)/2},1.5 {X},{61.4-up},1.4', C, 3); v(s, f'{X-1.5},{63.4-up}! {X-1.5},{61.6-up} {X+1},{60.8-up} {X+3.2},{62-up} {X+3.2},{63.4-up}!', C, 2, light=UP)
    def hand(p, e, a, C, sh=None): x, y = s.at(a[0], a[1]+y0); ex, ey = s.at(*e); hx, hy = s.at(*p); arm(s, f'{x},{y},1.4 {ex},{ey},1.4 {hx},{hy},1.3', C, 3, sh=sh); s.b(f'{p[0]-1.6},{p[1]-.4} {p[0]},{p[1]-1.8} {p[0]+1.8},{p[1]-.4} {p[0]},{p[1]+1.7}', C, 2)
    hand(q['far'], q['el'][1], (43, 51), SKIN[:4])
    m = s.b(f'25,{49+y0} 27,{42+y0} 33,{38+y0} 40,{39+y0} 46,{44+y0} 46,{51+y0} 42,{57+y0} 34,{58.4+y0} 28,{56+y0}', R, 9)
    f = None if q.get('bk') else s.ct(m, f'34,{46+y0} 40,{43+y0} 47,{45+y0} 47,{53+y0} 40,{54+y0} 35,{51+y0}', SKIN[3]); s.ln(m, f'29,{42+y0} 28,{50+y0} 32,{57+y0}', R[1])
    if not q['cap'] or q['cap'][:2] != (0, 0):                                                        # 帽子底下从来没晒过：头顶一圈浅的，立着一小撮
        s.ct(m, f'25,{46.4+y0} 25.6,{42+y0} 33,{37+y0} 41,{38+y0} 46.4,{43.4+y0} 40,{43.6+y0} 33,{43.8+y0}', R[0]); s.ct(m, f'26,{44.4+y0} 27.6,{40.6+y0} 33,{37.4+y0} 41,{38.4+y0} 45.4,{42+y0} 40,{42+y0} 33,{42.2+y0}', BALD[1]); s.ct(m, f'28,{42+y0} 30,{39+y0} 34,{37.6+y0} 39.6,{38.4+y0} 38,{40.4+y0} 32,{41+y0}', BALD[2]); s.ct(m, f'31,{39.6+y0} 34,{38+y0} 37,{38.6+y0} 34,{40+y0}', BALD[3]); s.lb(f'34.6,{39+y0},1 33.6,{35.6+y0},.8 36,{34+y0},.7', R[1:], 1)
    s.eyes(39+q['look'], 47+y0-q['up'], 4, 28)
    if q['mouth'] and f is not None: x, y = s.at(42, 51+y0); s.px(int(round(x)), int(round(y)), 'dd' if q['mouth'] == 1 else 'dd/dd', {'d': DARK})
    if q.get('clip'): s.a[:int(q['clip'])] = False                                                     # 帽子扣到底：帽顶以上的身子收掉
    if q['cap']:
        dx, dy, an = q['cap']; c, z = np.cos(np.radians(an)), np.sin(np.radians(an)); T = lambda t: ' '.join(','.join(['%.2f' % (36+dx+(float(a[0])-36)*c-(float(a[1])-42)*z), '%.2f' % (42+dy+y0+(float(a[0])-36)*z+(float(a[1])-42)*c)]+a[2:]) for w in t.split() for a in [w.split(',')])
        (dx, dy) != (0, 0) and not q.get('down') and s.b(T('25,46 34,42 45,44 45,47.4 40,50 33,50 27,49'), [DARK, R[0], R[1]], 3)          # 帽子里头
        k = s.b(T('24,47 23.6,41 27,35.6 34,33 41,34.4 46.6,39 48,44.6 44,45.4 36,44 29,45.6 26,48'), BARK, 7, sh=R[0]); s.lb(T('35,34,1.4 34,30,1.2'), BARK, 2); [s.ln(k, T(t), BARK[1]) for t in ('24,41 34,38 46,41', '30,36 32,42', '41,36 40,42')]
    q['near'] and hand(q['near'], q['el'][0], q['sho'], SKIN, DARK); q.get('both') and hand(q['far'], q['el'][1], (43, 51), SKIN, DARK); return rim(np.array(s.tidy().im()))
def krun(i, w, **k):
    """六格一圈：落脚、蹬、腾空，换脚。w = 一格往前多少，落着地的那只脚正好往后退这么多"""
    a = ((w/2, 0), (-w/2, 0), (-w/2-1.4, 4.4), (-1.6, 5.4), (3.4, 4.6), (w/2+1.6, 2.4)); y = (.8, .2, -2.6)[i % 3]; n, f = a[i], a[(i+3) % 6]; return {**dict(legs=((33+n[0], n[1]), (38+f[0], f[1])), y=y, le=4, look=1), **k}
_HD = dict(near=(30, 39), el=((26.4, 46.6), (49, 46)), far=(42, 38), both=1); _GD = dict(cap=(0, 0, 0), sho=(33, 56), near=(25, 45.6), far=(45.6, 43.6), el=((23.6, 53.4), (49.6, 50.6)), both=1, bk=1)
KID = [ # 19 20 掉了，愣　21 22 23 往头上摸　24 扑出去　25～30 光头追　31～34 蹲着看天　35 弯腰 36 够着 37 拎起来 38 39 拍 40 举过头 41 扣上 42 按一下　43～48 扶着帽子跑　49～54 捂着，扭头
    dict(e='O', dy=-1.4, near=(31, 55), el=((30, 57), (47, 57)), far=(50, 53)), dict(e='O', dy=.6, up=1, near=(30, 52), el=((29, 57), (48, 57)), far=(51, 50), mouth=1), dict(_HD, e='O', up=1, mouth=1), dict(_HD, e='O', near=(33, 38.6), far=(39, 38), dy=1, mouth=1), dict(_HD, e='O', near=(28.6, 41), far=(44, 40), up=1, mouth=2), dict(e='O', le=5, dy=1, legs=((30, 0), (41, 0)), near=(49, 54.4), far=(54.6, 51), el=((42, 58.6), (49.6, 56)), mouth=2, look=1)] \
    + [krun(i, 9, e='O', mouth=(2, 2, 1)[i % 3], near=(49.6+(i % 2), 54+(i % 3)*.9), far=(54.6, 50+((i+1) % 3)*.9), el=((42, 58.6), (49.6, 56))) for i in range(6)] \
    + [dict(e='O', y=4.6+a, hip=56, dy=0, legs=((30, 0), (42, 0)), near=(33+b, 44.6+a), far=(45+b, 44+a), el=((27.6, 53+a), (50, 52+a)), up=1, look=b, both=1) for a, b in ((0, 0), (.5, 0), (0, .8), (.6, -.6))] \
    + [dict(le=6, dy=3, legs=((29, 0), (40, 0)), near=(47, 58), far=(52, 57), el=((40, 58), (47, 59)), look=2), dict(le=8, dy=4.4, legs=((29, 0), (41, 0)), near=(46, 60), far=(52, 59.6), el=((40, 60), (47, 60)), look=2), dict(le=4, dy=2, cap=(17, 9, 14), near=(43.6, 57), far=(57, 57), el=((37, 59), (50, 61)), look=2), dict(cap=(15, 5, -16), near=(44, 53), far=(56, 45), el=((37, 58), (50, 56)), both=0, look=1), dict(cap=(15, 6, -12), near=(50, 44), far=(56, 50), el=((41, 56), (50, 58)), look=1, dy=.6),
       dict(cap=(1, -9, -8), near=(28, 37), far=(47, 35), el=((25.6, 46), (50.6, 45)), both=1, up=1, dy=-.6), dict(cap=(0, -2, -3), near=(27.6, 43), far=(46, 41.6), el=((26, 50), (50, 49)), both=1, e='-', dy=.6), dict(cap=(0, 0, 0), near=(28.6, 41), far=(45, 40), el=((26.6, 49), (50, 48)), both=1, dy=1.6)] \
    + [krun(i, 7, le=2.6, cap=(0, 0, 0), near=(29, 40), el=((26, 48), (46, 58)), far=(50+(1, 0, -2, -4, -2, 0)[i], 54), e='o') for i in range(6)] \
    + [dict(_GD, e=e, dy=d, y=0, le=l) for e, d, l in (('-', 0, -1), ('-', .7, -1), ('-', 1.2, -1.4), ('-', .7, -1.4), ('-', 0, -1), ('o', -.4, -.6))]
KID += [ # 飞碟来了　55 抬头看，手抓住帽沿 56 往下拽 57 扣到底，只剩一顶帽子 58 停：帽子落实了，两只脚收进去 59 帽沿抬一条缝，眼睛先看 60 顶起来一半　光头：61 抱头 62 停：缩成一团 63 睁一只眼
    dict(cap=(0, 0, -4), e='O', up=1, near=(27, 44), far=(46, 42), el=((24.4, 52), (50.6, 50)), both=1, dy=-.6), dict(cap=(0, 4.4, 0), down=1, y=2.4, e='O', up=-3, near=(26, 47), far=(47, 46), el=((24, 54), (50.6, 53)), both=1, legs=((31, 0), (41, 0))),
    dict(cap=(0, 10.6, 0), down=1, y=3, clip=56, near=None, far=(45, 59), el=((29, 59), (46, 59)), legs=((30, 0), (42, 0))), dict(cap=(0, 12.6, 0), down=1, y=3, clip=58, near=None, far=(41, 59.6), el=((32, 59), (44, 59)), legs=((32, 0), (40, 0))),
    dict(cap=(-.6, 7.6, -9), down=1, y=3.6, clip=53, e='o', look=2, up=-6.6, near=None, far=(47, 58), el=((32, 59.6), (48, 59)), legs=((32, 0), (40, 0))), dict(cap=(0, 3, 2), down=1, y=2, e='o', look=1, up=-3, near=(27, 47), far=(47, 46), el=((24.6, 54), (50.4, 53)), both=1, legs=((31, 0), (41, 0))),
    dict(_HD, e='O', near=(29.6, 41), far=(43, 40), up=1, dy=1, mouth=1), dict(e='-', y=5, hip=56, dy=1.6, legs=((31, 0), (41, 0)), near=(33, 45.6), far=(43, 45), el=((26.6, 54), (49.6, 53)), both=1), dict(e='o', y=4.8, hip=56, dy=.8, legs=((31, 0), (41, 0)), near=(32, 44.6), far=(44, 44), el=((26.6, 53.4), (50, 52.4)), up=1, both=1)]
def lid(): return [kid(q) for q in KID]
KID_A = {'lost': ([19, 20, 21, 22, 23, 24], 0, '光头。帽子刚掉，愣一下，两手往头上一摸，没有'), 'run_bare': (list(range(25, 31)), 1, '光头，伸着手追，一格往前 9'), 'crouch_bare': ([31, 32, 33, 34], 1, '光头。蹲在棚子边上，抱着头，抬眼看天上的灯'), 'pick': (list(range(35, 43)), 0, '捡起帽子，拍一下，扣回头上。第 0.2 秒（pluck 2）起帽子画在手里'), 'run': (list(range(43, 49)), 1, '一只手扶着帽子小跑回来，一格往前 7'), 'guard': (list(range(49, 55)), 1, '两手捂紧帽子，扭头不理人'),
    'bow': ([55, 55, 56, 57, 58], 0, '飞碟来了：帽沿往下一拽，地上只剩一顶果壳帽。最后一格停住'), 'unbow': ([59, 59, 59, 59, 60, 60], 0, '灯走了：帽沿先抬一条缝，看一眼，再顶起来'), 'bow_bare': ([61, 61, 62], 0, '光头：抱着头缩成一团'), 'unbow_bare': ([63, 63, 63, 61], 0, '光头：先睁眼，再直起来')}
# 盖盖自己的颜色：奶油果仁身子、手亮一档、深褐帽子、两颊一点红。打光跟糖嫂、老瘪一样，路人 14 还是老样子
NUT = ramp(78, .032, [.50, .60, .70, .79, .87], 26); PAW = ramp(70, .034, [.56, .67, .78, .87, .94], 24); CREAM = ramp(84, .026, [.70, .82, .91, .96], 14); SHELL = BARK; FLUSH = ['#d9826a', '#e79a7c']
def gai_cells():
    """盖盖 55 格，每格 (素, 带光)"""
    import tou
    G = globals(); keep = {k: G[k] for k in ('ROSE', 'SKIN', 'BALD', 'BARK', 'rim')}; G.update(ROSE=NUT, SKIN=PAW, BALD=CREAM, BARK=SHELL, rim=lambda a: a); was = B.eyes
    def eyes(s, x, y, gap=4, back=None, c=DOT):
        was(s, x, y, gap, back, c)
        if s.p['bk'] < .9:                                                                                 # 两颊各一点红，跟着脸走
            x += ((back or x)-x)*s.p['bk']; x, y = s.at(x, y); x, y = int(round(x)), int(round(y)); s.px(x-2, y+2, 'ab', {'a': FLUSH[0], 'b': FLUSH[1]}); s.px(x+gap+1, y+2, 'ba', {'a': FLUSH[0], 'b': FLUSH[1]})
    B.eyes = eyes
    try: k, v_ = SAMPLE[13]; F = [draw(k, {**v_, 'R': NUT}, q) for q in POSE]+[kid(q) for q in KID]
    finally: G.update(keep); B.eyes = was
    return [(q, tou.lit(q, 1, q[..., 3] > 0)) for q in F]
def kid_out():
    """盖盖 = sand_gaigai：前 19 格照路人 14 的动作，后面接 36 格，一行 10 格"""
    import json
    n = 'sand_gaigai'; F = gai_cells(); d = f'{OUT}/正式/三处偷/{n}'; J = json.load(open(f'{CH}/sand_crowd_14/sand_crowd_14.json')); os.makedirs(d, exist_ok=True)
    for k, suf in ((1, ''), (0, '_素')): o = Image.new('RGBA', (800, 68*-(-len(F)//10))); [o.paste(Image.fromarray(q[k]), (i % 10*80, i//10*68)) for i, q in enumerate(F)]; o.save(f'{d}/{n}{suf}.png')
    J.update(_comment='tools/beings/crowd.py 画的', sheet=n+'.png', note='盖盖：小果壳孩子，戴一顶果壳帽。帽子会被拿走', cols=10, count=len(F), pluck=2, eyes=[None]*len(F), look=[0]*len(F)); J.pop('tops', None)
    for k, (f, loop, note) in KID_A.items(): J['anims'][k] = dict(frames=f, loop=bool(loop), note=note)
    json.dump(J, open(f'{d}/{n}.json', 'w'), ensure_ascii=False, indent=1); print(n, len(F), {k: len(a['frames']) for k, a in J['anims'].items()}); return F, J
def look():
    bad = 0; ALL = [cells(i) for i in range(18)]
    for i, F in enumerate(ALL):
        ARMS.clear(); [draw(*SAMPLE[i], q) for q in POSE]
        for a in ARMS:
            a = np.array(a); d = a[-1]-a[0]; L = np.hypot(*d); go = np.hypot(*np.diff(a, axis=0).T).sum(); up = np.degrees(np.arctan2(-d[1], abs(d[0])))
            if L > 10 and L/go > .9 and up > 15: print(i+1, '胳膊伸直斜举', a.round(1).tolist()); bad += 1
    G = [goose_cell(i) for i in range(21)]
    for n, F in [(f'{i+1:02d}', F) for i, F in enumerate(ALL)]+[('鹅', G)]:
        H = []
        for k, q in enumerate(F):
            m = q[..., 3] > 0; ys, xs = np.where(m); w = []; H.append(64-ys.min()); lab, c = ndi.label(m, np.ones((3, 3)))
            if set(np.unique(q[..., 3])) - {0, 255}: w.append('半透明')
            if ys.min() < 1 or xs.min() < 1 or xs.max() > 78: w.append('碰边')
            if ys.max() != 63: w.append(f'脚底 {ys.max()}')
            if c > 1: w.append(f'断开 {sorted(int(z) for z in ndi.sum(m, lab, range(1, c+1)))[:-1]}')
            if w: print(n, k, w); bad += 1
        z = [np.where(q[..., 3] > 0)[1] for q in F]; print(n, '高', H[0], '最高', max(H), 'x', z[0].min()-36, z[0].max()-36)
    print('毛病', bad); return ALL, G
if __name__ == '__main__' and sys.argv[1:2] == ['看']:
    ALL, G = look()
    o = Image.new('RGB', (6*320, 3*272), (206, 150, 120)); [o.paste(q, (i % 6*320, i//6*272), q) for i in range(18) for q in [Image.fromarray(ALL[i][0]).resize((320, 272), 0)]]; o.save(sys.argv[2]+'_18.png')
    for a in range(3):
        o = Image.new('RGB', (19*100, 6*170), (206, 150, 120)); [o.paste(q, (k*100, r_*170), q) for r_ in range(6) for k in range(19) for q in [Image.fromarray(ALL[a*6+r_][k][:, 5:]).crop((3, 0, 70, 68)).resize((134, 136), 0).resize((134, 136))]]; o.save(f'{sys.argv[2]}_帧{a}.png')
    o = Image.new('RGB', (7*270, 3*230), (206, 150, 120)); [o.paste(q, (i % 7*270, i//7*230), q) for i in range(21) for q in [Image.fromarray(G[i]).resize((270, 230), 0)]]; o.save(sys.argv[2]+'_鹅.png')
if __name__ == '__main__' and sys.argv[1:2] == ['换']:                                                  # 只出这几号，别的不动（08 是顶姐，图在 tou.py）
    for i in (int(q) for q in sys.argv[2:]): sheet(f'sand_crowd_{i:02d}', cells(i-1), '路人：'+WHO[i-1][2]+'。不挡路，不抓人', 'tools/sand_crowd_art.py')
if __name__ == '__main__' and sys.argv[1:2] == ['盖盖']: kid_out()
if __name__ == '__main__' and len(sys.argv) == 1:
    import json; ALL, G = look()
    for i, F in enumerate(ALL): sheet(f'sand_crowd_{i+1:02d}', F, '路人：'+WHO[i][2]+'。不挡路，不抓人', 'tools/sand_crowd_art.py')
    sheet('sand_goose', G, '没人要的鹅：长脖子，嘴是一只小喇叭，叶子当翅膀。谁走跟谁，不抓人', 'tools/sand_market_folk_art.py')
    # 样子：18 个站成三排；动图：八种身形各走三遍，再站一会儿、讨价还价一遍
    o = Image.new('RGB', (6*320, 3*272+20), (206, 150, 120)); [o.paste(q, (i % 6*320, i//6*272+10), q) for i in range(18) for q in [Image.fromarray(ALL[i][0]).resize((320, 272), 0)]]; o.save(DST2+'/十八张.png')
    pick = (0, 1, 2, 3, 4, 8, 9, 13); J = json.load(open(f'{CH}/sand_crowd_01/sand_crowd_01.json'))['anims']; seq = J['walk']['frames']*3+J['idle']['frames']+J['haggle']['frames']; I = []
    for f in range(19):
        o = Image.new('RGB', (8*200, 184), (206, 150, 120)); ImageDraw.Draw(o).rectangle([0, 160, 1600, 184], fill=(120, 78, 62))
        for k, i in enumerate(pick): q = Image.fromarray(ALL[i][f]).resize((200, 170), 0); o.paste(q, (k*200, 0), q)
        I.append(o)
    w = Image.new('RGB', (1600, 184*19)); [w.paste(q, (0, 184*k)) for k, q in enumerate(I)]; pal = w.quantize(255, dither=0); I = [q.quantize(palette=pal, dither=0) for q in I]
    I[seq[0]].save(DST2+'/动图_八种身形.gif', save_all=True, append_images=[I[k] for k in seq[1:]], duration=100, loop=0, disposal=1)
