"""砂岩星球的居民三个方向（12-24，设计小样）。一帧 96×80，脚底第 74 行，朝右。
软的东西用 vol()：按左上的光分几档大面，像章鱼那样；再手放亮块、泥点和干活的家什。"""
from kit import *
INK = '#2b2028'; WH = '#fff6e6'
def eye(s, x, y, k=0, dx=0, dy=0, c=INK):
    """眼睛：小小一块深的，左上一点亮。k=1 闭着，k=2 小眼"""
    s.px(x, y, ['wd/dd/dd', '../dd./.dd', 'wd/dd'][k], {'d': c, 'w': WH}, dx, dy)
def V(s, pts, R, r=7, bias=0, shadow=None, dx=0, dy=0, clean=5):
    m = s.blob(pts, dx, dy) if isinstance(pts, str) else pts
    if shadow: s.cast(m, shadow, 0, 1)
    return s.vol(m, R, round_=r, bias=bias, clean=clean)
def LM(s, pts, R, r=5, bias=0, shadow=None, dx=0, dy=0): return V(s, s.limb(pts, dx, dy), R, r, bias, shadow)
CLAY = ramp(42, .075, [.40, .49, .58, .67, .76], 14)      # 陶
MUD = '#7c4c3c'; WOOD = ramp(62, .045, [.34, .44, .54, .64]); IRON = ramp(270, .015, [.26, .36, .48])
LINEN = ramp(80, .03, [.62, .72, .82, .90]); WICK = ramp(66, .07, [.40, .50, .60, .70, .80], 14)
def cyl(s, pts, R, tones=((-.78, 2), (-.62, 3), (-.3, 4), (.15, 3), (.58, 2), (9, 1)), shadow=None, bend=0., dx=0, dy=0):
    """圆筒：明暗只跟着左右走，一条条竖的色带"""
    m = s.blob(pts, dx, dy)
    if shadow: s.cast(m, shadow, 0, 1)
    for y in np.where(m.any(1))[0]:
        x = np.where(m[y])[0]; a, b = x[0], x[-1]
        for X in x:
            u = 2*(X-a)/max(1, b-a)-1; s.rgb[y, X] = hexc(R[next(t for e, t in tones if u < e)])
    s.a |= m; return m
def tiles(s, region, R, y0, y1, x0, x1, sw=8, sh=6, slope=0., dark=None, dx=0, dy=0):
    """一片压一片的瓦：从下往上画，上面的压住下面的；每片有弧形下沿、一块亮、底下一道暗"""
    row = 0
    for y in np.arange(y1, y0-sh, -sh):
        for x in np.arange(x0-sw+(row % 2)*sw/2, x1+sw, sw):
            Y = y+(x-x0)*slope
            m = s.blob(f'{x},{Y-3} {x+sw/2},{Y-4} {x+sw},{Y-3} {x+sw-.4},{Y+sh*.55} {x+sw/2},{Y+sh} {x+.4},{Y+sh*.55}', dx, dy) & region
            if m.sum() < 5: continue
            k = np.roll(m, 1, 0) & region & ~m; s.rgb[k] = hexc(dark or R[0]); s.fill(m, R[2])
            s.cut(m, f'{x},{Y-4} {x+sw*.45},{Y-4} {x+sw*.45},{Y+sh*.5} {x},{Y+sh*.6}', R[3], dx, dy)
            s.cut(m, f'{x+sw*.72},{Y-4} {x+sw+1},{Y-4} {x+sw+1},{Y+sh} {x+sw*.72},{Y+sh}', R[1], dx, dy)
        row += 1
def basket(s, pts, R=WICK, dx=0, dy=0, step=4):
    """筐：竖篾一根压一根，横着两道箍。不画成网格，只有箍的影子和几处亮篾"""
    m = V(s, pts, R, 9, dx=dx, dy=dy); ys, xs = np.where(m); a, b, c, d = xs.min(), xs.max(), ys.min(), ys.max()
    for i, x in enumerate(range(a+3, b-1, step)):
        for y in range(c+2, d):
            if m[y, x] and (y//5+i) % 2: s.rgb[y, x] = np.clip(s.rgb[y, x].astype(int)-14, 0, 255)
            if m[y, x-1] and (y//5+i) % 2: s.rgb[y, x-1] = np.clip(s.rgb[y, x-1].astype(int)+10, 0, 255)
    return m
def stack(s, x, y, n, R=CLAY, w=7, dx=0, dy=0):
    """一摞弯瓦，立着插在筐里：露出来的是一排弧顶"""
    for i in range(n):
        X = x+i*(w-2); h = [0, -2, 1, -1, 0, -3][i % 6]
        V(s, f'{X},{y+6} {X-.5},{y+h} {X+w/2},{y+h-3} {X+w+.5},{y+h} {X+w},{y+6}', R, 4, bias=.03*(i % 2), shadow=R[0], dx=dx, dy=dy)

# ═════════ 一、红土地上的动物（每种都有一样地球上没有的）
GLZ = ramp(182, .055, [.36, .45, .55, .66, .78], -20)     # 青绿的釉瓦背
TAN = ramp(48, .05, [.40, .49, .58, .67, .77], 22); CREAM = ramp(80, .04, [.70, .79, .87, .93])
def ani_dad(p=None):
    """瓦背兽爸爸：背上长着一层上了釉似的瓦，扁尾巴拿来拍泥。脸让窑熏黑了"""
    s = S()
    V(s, '27,66 16,60 6,62 2,68 5,73 15,74 27,72', TAN[:4], 5)                         # 扁尾
    V(s, '26,68 38,66 42,74.4! 24,74.4!', TAN[:3], 4)                                   # 远脚
    m = V(s, '24,71 15,58 15,40 23,26 37,19 51,23 60,38 62,55 57,69 42,73', TAN, 13)
    r = s.blob('24,72 14,58 14,40 22,26 36,17 46,20 38,34 33,52 34,72') & m
    tiles(s, r, GLZ, 20, 66, 10, 46, 9, 7, .12, GLZ[0])
    V(s, '42,40 58,40 62,50 60,62 46,64 41,52', CREAM, 9)                               # 肚子
    a = V(s, '42,56 52,57 62,54 62,63 58,70 44,71 41,63', ramp(40, .04, [.30, .37, .45, .53]), 9)   # 皮围裙
    s.line(s.a, '42,56 38,53 34,52', '#4a3632'); s.cut(a, '48,60 56,59 56,64 49,65', '#6d4a3e')
    V(s, '44,69 56,68 62,72 62,74.4! 43,74.4!', TAN, 5)                                 # 近脚
    h = V(s, '39,36 38,24 45,14 59,13 69,19 79,27 79,35 68,40 50,41', TAN, 11, shadow=TAN[0])
    r = s.blob('36,34 34,20 42,9 56,10 66,17 60,20 50,20 45,28 44,36'); s.fill(r, GLZ[1]); tiles(s, r, GLZ, 8, 36, 33, 66, 8, 6, .1, GLZ[0])   # 瓦一直长到眉毛上
    V(s, '44,14 41,5 45,3 50,11', GLZ[1:], 3); V(s, '53,12 53,4 57,4 59,12', GLZ[1:], 3)      # 两只瓦角
    s.cut(h, '63,24 72,24 79,29 78,36 68,41 62,36', '#5c4a48'); s.cut(h, '66,25 72,26 77,30 74,31 67,29', '#75605a')  # 熏黑的嘴脸
    s.px(77, 28, 'kk/kk', {'k': INK}); s.px(70, 38, 'w.w/w.w', {'w': LINEN[3]}); s.line(h, '69,36 73,37 77,35', INK); eye(s, 60, 23)
    s.line(None, '73,45! 73,74!', IRON[1])                                          # 捅火的铁钎
    s.line(None, '74,45! 74,74!', IRON[2]); s.px(72, 41, '.a/aa/ab/bb', {'a': '#f3b25c', 'b': '#d8693c'})
    LM(s, '44,43,5.5 47,53,5 60,56,4.5 71,54,4', TAN, 5, shadow=TAN[0]); s.px(62, 57, 'mm./.mm', {'m': MUD})
    return s.tidy()
def ani_kid(p=None):
    """瓦背兽小孩：背上才长了三片瓦，还是软的；抱着一个捏歪的小罐"""
    p = {**dict(dy=0, sq=0), **(p or {})}; s = S(dy=p['dy'])
    V(s, '36,71 29,69 25,72 28,74 37,74', TAN[1:4], 3)
    m = V(s, '35,73 33,64 39,58 48,60 52,68 50,74 42,74.4', TAN[1:], 7)
    for q in ('33,72 32,68 37,67 39,72 36,74', '33,67 34,62 39,61 41,66 37,69', '37,62 39,58 44,58 45,62 41,64'): V(s, q, GLZ[2:], 3, shadow=GLZ[1])
    h = V(s, '38,62 38,54 45,50 53,51 60,57 60,62 53,65 44,65', TAN[1:], 7, shadow=TAN[1])
    V(s, '38,57 38,52 44,48 52,49 55,52 47,53 43,58', GLZ[2:], 3); V(s, '42,51 40,46 43,45 46,49', GLZ[2:], 2); V(s, '48,49 49,45 51,45 52,50', GLZ[2:], 2); s.cut(h, '54,58 60,58 61,62 55,64', CREAM[1]); s.px(59, 56, 'kk/k.', {'k': INK}); eye(s, 51, 56)
    V(s, '50,69 50,66 54,65 58,66 58,71 54,73 51,72', CLAY, 3, shadow=CLAY[0]); s.px(52, 64, 'dddd', {'d': CLAY[0]}); LM(s, '45,67,2 50,70,2 54,70,1.8', TAN[1:], 3, shadow=TAN[1])
    V(s, '37,72 43,72 45,74.4! 36,74.4!', TAN[1:], 2); V(s, '46,72 52,72 54,74.4! 45,74.4!', TAN[1:], 2)
    return s.tidy()
ROSE = ramp(18, .055, [.46, .55, .65, .74, .83], 20)
def ani_lady(p=None):
    """面铺老板娘：又宽又矮，嘴比脸还宽；四只眼，两只看锅，两只看客人"""
    p = {**dict(lift=0, dy=0, eyes=0), **(p or {})}; s = S(dy=p['dy']); L = p['lift']
    V(s, '17,69 25,66 31,74.4! 14,74.4!', ROSE[:4], 4); V(s, '58,69 66,66 73,72 73,74.4! 55,74.4!', ROSE[:4], 4)
    m = V(s, '14,72 11,60 16,48 28,41 48,41 62,48 68,60 65,71 52,74 28,74', ROSE, 14)
    V(s, '24,42 22,34 28,29 35,33 36,42', ROSE, 5); V(s, '46,42 47,33 54,30 60,35 58,45', ROSE, 5)       # 两个大眼包
    k = V(s, '19,45 24,36 34,31 46,31 57,37 62,46 52,42 40,40 28,42', ramp(150, .05, [.44, .53, .63, .72], 10), 6)       # 头巾
    V(s, '19,44 12,42 9,47 14,49 20,47', ramp(150, .05, [.44, .53, .63, .72], 10), 3)
    s.fill(s.blob('26,36 29,31 34,33 34,39 29,40'), LINEN[3]); s.fill(s.blob('48,37 51,32 57,34 57,40 51,41'), LINEN[3])
    if p['eyes'] == 0: s.px(31, 34, 'dd/dd/dd', {'d': INK}); s.px(54, 35, 'dd/dd/dd', {'d': INK})
    else: s.cut(s.a, '24,31 35,30 36,41 25,41', ROSE[3]); s.cut(s.a, '46,32 58,32 58,42 47,42', ROSE[3]); s.px(27, 36, 'd...d/.ddd.', {'d': INK}); s.px(50, 37, 'd...d/.ddd.', {'d': INK})
    eye(s, 37, 43); eye(s, 47, 43)
    s.line(m, '20,51 30,56 44,57 58,54 63,49', '#7c4146'); s.px(19, 50, 'k', {'k': '#7c4146'}); s.cut(m, '22,54 27,55 26,57 22,57', ROSE[4])
    a = V(s, '26,60 40,58 54,60 57,72 42,74.4 26,72', LINEN, 9); s.cut(a, '34,64 40,64 39,69 35,68', '#c08a66')
    LM(s, '17,56,4.5 14,64,4 22,68,3.6', ROSE, 4, shadow=ROSE[0])
    y = 50-L                                                                             # 右手拎着一筷子面
    for i, x in enumerate((70, 72, 74, 76)): s.line(None, f'{x},{y+1} {x+(i % 2)*.6},{y+12} {x-.4},{y+16+(i*2) % 5}', [LINEN[3], '#ead9a4', LINEN[3], '#d8c088'][i])
    s.line(None, f'{62},{y+5}! {81},{y}!', WOOD[1]); LM(s, f'59,58,4.5 66,{y+11},4 67,{y+4},3.6', ROSE, 4, shadow=ROSE[0])
    return s.tidy()
SAND = ramp(320, .03, [.43, .50, .58, .67, .77], 40); EAR = ramp(30, .06, [.50, .60, .70, .80], 10)
def ani_porter(p=None):
    """背瓦的：小个子，两只长耳朵绕到背后把筐捆住，两只手空出来揣着"""
    p = {**dict(f=0), **(p or {})}; s = S()
    LM(s, '43,67,2 34,69,2 24,70,1.6 14,64,1.4 10,66,2.4', SAND[:4], 3)
    basket(s, '18,20 34,15 50,18 48,40 44,60 32,64 22,60')
    s.fill(s.blob('18,20 34,15 50,18 49,23 34,21 19,25'), WICK[0]); stack(s, 18, 15, 6)
    s.cut(s.a, '17,21 33,20 51,18 51,22 34,24 18,25', WICK[4]); s.cut(s.a, '18,24 34,23 51,21 51,23 34,25 18,26', WICK[1])
    V(s, '38,68 46,68 47,72 52,74.4! 36,74.4!', SAND[:3], 3); 
    m = V(s, '40,71 38,60 43,53 54,54 60,62 59,71 50,73.5', SAND, 8); s.cut(m, '52,60 59,61 59,71 52,72', CREAM[2])
    V(s, '50,70 59,69 60,72 67,74.4! 48,74.4!', SAND, 3, shadow=SAND[0])
    e = LM(s, '53,45,3 45,36,3.4 32,34,3.2 18,40,2.6', SAND, 4, shadow=WICK[0]); s.line(e, '52,44 44,36 32,34 21,38', EAR[2]); s.line(e, '51,45 44,37 32,35 22,39', EAR[1])
    e2 = LM(s, '56,43,2.8 50,32,3.2 38,27,3 20,29,2.4', SAND, 4, shadow=WICK[0]); s.line(e2, '55,42 49,32 38,27 24,28', EAR[2]); s.line(e2, '54,43 48,33 38,28 25,29', EAR[1])
    s.px(16, 38, 'll/ll/.l', {'l': SAND[3]})
    h = V(s, '46,54 45,46 52,41 61,42 67,49 68,54 62,58 52,58', SAND, 8, shadow=SAND[0]); s.cut(h, '60,50 68,49 69,55 62,58', CREAM[3])
    s.px(67, 48, 'kk/.k', {'k': '#8a4a48'}); eye(s, 58, 46); eye(s, 63, 46, 2); s.px(61, 52, 'd.d', {'d': '#8a7a70'}); V(s, '53,62 59,60 63,63 60,67 54,67', SAND[1:], 3, shadow=SAND[0])
    s.px(42, 70, 'mm./.mm', {'m': MUD}); return s.tidy()

# ═════════ 二、层岩：一年长一层。硬层支出来，软层凹进去
B = {'奶': ramp(80, .035, [.58, .68, .78, .86]), '赭': ramp(66, .07, [.46, .55, .64, .73]), '锈': ramp(38, .08, [.36, .44, .53, .62]),
     '紫': ramp(8, .04, [.32, .39, .47, .56]), '灰绿': ramp(150, .02, [.44, .53, .62, .71]), '粉': ramp(36, .055, [.52, .61, .70, .79])}
def strata(s, pts, bands, wave=(1.1, .16, 0.), tilt=0., dx=0, dy=0, r=7, seed=3):
    """bands = [(厚, 色, 往里缩几格), …] 从上往下。每层上沿亮一格、下沿压一道暗，偶尔有断口错开"""
    m0 = s.blob(' '.join(q if q.endswith('!') else (q[:-1] if q.endswith('~') else q+'!') for q in pts.split()), dx, dy); ys, xs = np.where(m0); top = ys.min(); X, Y = np.meshgrid(np.arange(s.w), np.arange(s.h)); rng = np.random.default_rng(seed)
    cx = xs.min(); W = xs.max()-cx+1; cuts = sorted(rng.choice(np.arange(6, max(8, W-5)), 2, replace=False)); off = np.zeros(s.w)
    for c, o in zip(cuts, (1, -1)): off[cx+c:] += o
    yy = Y-top-tilt*(X-cx)-wave[0]*np.sin(X*wave[1]+wave[2])-off[X]
    idx = np.full(m0.shape, len(bands)-1); acc = 0; first = np.zeros(m0.shape, bool); last = np.zeros(m0.shape, bool)
    for i, (t, c, ins) in enumerate(bands):
        k = (yy >= acc) & (yy < acc+t) if i else yy < t
        if i == len(bands)-1: k = yy >= acc
        idx[k] = i; first |= k & (yy < acc+1) & (i > 0); last |= k & (yy >= acc+t-1) & (i < len(bands)-1); acc += t
    m = m0.copy()
    for y in range(s.h):                                                                  # 软层两边往里缩
        x = np.where(m0[y])[0]
        if not len(x): continue
        for side in (x[0], x[-1]):
            n = bands[idx[y, side]][2]
            for j in range(n): m[y, side+j if side == x[0] else side-j] = False
    d = ndi.distance_transform_edt(np.pad(m0, 1))[1:-1, 1:-1]; h = ndi.gaussian_filter(np.sqrt(np.clip(1-(1-np.clip(d/r, 0, 1))**2, 0, 1))*r, 1.4)
    gy, gx = np.gradient(h); v = (.62*gx+.55*gy+.62)/np.sqrt(gx**2+gy**2+1); q = np.clip((v*3.6).astype(int), 0, 3)
    q = np.where(first, np.minimum(q+1, 3), q); q = np.where(last, np.maximum(q-1, 0), q)
    for i, (t, c, ins) in enumerate(bands):
        for lv in range(4): s.rgb[m & (idx == i) & (q == lv)] = hexc(B[c][lv])
    s.a |= m; 
    for c in cuts:                                                                         # 断口：两段短短的裂缝
        y0 = top+int(rng.integers(8, 14)); 
        for y in range(y0, y0+int(rng.integers(5, 9))):
            if y < s.h and m[y, cx+c]: s.rgb[y, cx+c] = hexc(B[bands[idx[y, cx+c]][1]][0])
    return m
def hole(s, x, y, dx=0, dy=0, blink=0):
    """眼睛是风蚀的两个小洞，洞底有一点光"""
    s.px(x, y, '.kk./kkkk/kkwk/.kk.' if not blink else '..../kkkk/....', {'k': '#33202a', 'w': '#ffe9b8'}, dx, dy)
def rock_dad(p=None):
    """看窑的：窑口烤了二十年，肚子上化出一层青绿的釉"""
    s = S()
    strata(s, '26,64 40,63 41,74.4! 24,74.4!', [(4, '紫', 0), (9, '锈', 0)]); 
    b = strata(s, '19,66 17,56 21,51 20,44 17,37 23,27 59,26 63,34 60,41 60,47 65,53 63,61 59,69 38,68 34,70', [(9, '赭', 0), (5, '奶', 2), (8, '锈', 0), (4, '紫', 2), (9, '粉', 0), (4, '灰绿', 1), (9, '锈', 0)], tilt=.03, seed=21)
    strata(s, '45,64 60,64 62,74.4! 44,74.4!', [(4, '锈', 0), (9, '紫', 0)], seed=2)
    g = s.fill(s.blob('41,45! 47,44 55,45 62,43! 63,50 61,55 61,64 59,65 58,57 55,55 54,61 52,61 51,56 48,57 48,67 46,68 45,58 42,54'), GLZ[2])
    s.cut(g, '41,44 50,44 47,50 46,57 42,55', GLZ[3]); s.cut(g, '57,43 64,43 63,66 59,66 58,54', GLZ[1]); s.line(g, '41,45 48,44 55,45 62,43', GLZ[4]); s.px(46, 47, 'ww/w', {'w': '#e6f7ee'}); s.px(47, 64, 'l/l', {'l': GLZ[4]}); s.px(60, 61, 'l/l', {'l': GLZ[3]})   # 流釉
    c = strata(s, '15,27 13,20 19,14 31,13 34,10 52,11 57,14 66,15 71,21 66,24 67,28 58,30 51,27 38,29 30,27 22,30', [(6, '奶', 0), (5, '赭', 2), (12, '紫', 1)], tilt=.02, seed=9)
    s.cut(s.a, '19,27! 63,26! 62,31! 40,30! 20,31!', B['紫'][0])
    hole(s, 48, 32); hole(s, 56, 32); s.line(s.a, '50,39 53,40 56,39', '#33202a')
    s.line(None, '70,38! 70,74!', IRON[1]); s.line(None, '71,38! 71,74!', IRON[2]); s.px(69, 34, '.a./aab/abb/.b.', {'a': '#f3b25c', 'b': '#d8693c'})
    strata(s, '22,42 30,40 33,50 40,55 40,62 30,62 23,54', [(7, '粉', 0), (5, '奶', 0), (12, '赭', 0)], seed=4)
    strata(s, '58,47 67,49 74,52 74,59 66,60 58,57', [(5, '赭', 0), (12, '粉', 0)], seed=6)
    return s.tidy()
def rock_kid(p=None):
    """才两层，泥还没干透；头上刚冒一棵芽"""
    p = {**dict(dy=0), **(p or {})}; s = S(dy=p['dy'])
    strata(s, '34,72~ 33,63~ 41,58~ 52,58~ 59,64~ 58,72~ 46,74.4~', [(7, '粉', 0), (12, '锈', 0)], seed=1); s.px(39, 61, 'ww/w', {'w': '#ffe6cf'})
    strata(s, '37,71 43,71 43,74.4! 36,74.4!', [(9, '锈', 0)]); strata(s, '49,71 55,71 56,74.4! 49,74.4!', [(9, '锈', 0)])
    hole(s, 47, 63); hole(s, 53, 63); s.line(None, '45,58 45,54 46,52', '#6f8a4a'); s.px(41, 49, '.ll...ll/llll.lll/.lllllm./...mm...', {'l': '#8fae5c', 'm': '#6f8a4a'})
    strata(s, '57,68 61,66 63,69 60,72', [(9, '粉', 0)]); return s.tidy()
def bowl(s, x, y, noodle=True, dx=0, dy=0):
    V(s, f'{x},{y} {x+12},{y} {x+10},{y+5} {x+8},{y+6} {x+4},{y+6} {x+2},{y+5}', GLZ[1:], 4, dx=dx, dy=dy)
    if noodle: s.px(x+1, y-2, '..nnnnnn../nnmnnmnnnn/mnnmnnmnnm', {'n': '#f0dfae', 'm': '#cfae74'}, dx, dy)
def rock_lady(p=None):
    """头顶是一整块平石板，正好当柜台：三碗面在上面晾着"""
    p = {**dict(dy=0, bowls=(0, 0, 0), blink=0, arm=0), **(p or {})}; D = p['dy']; A = p['arm']
    s = S(); strata(s, '20,66 32,66 33,74.4! 18,74.4!', [(4, '赭', 0), (9, '锈', 0)]); strata(s, '52,66 64,66 66,74.4! 51,74.4!', [(4, '赭', 0), (9, '锈', 0)])
    strata(s, '15,70 12,60 14,55 19,51 17,44 66,44 65,50 70,55 72,61 68,70 50,72 34,71', [(6, '粉', 1), (5, '奶', 3), (8, '赭', 0), (3, '灰绿', 1), (9, '粉', 0)], seed=8, dy=D)
    a = V(s, '28,58 42,56 57,58 59,70 42,72 27,70', LINEN, 9, dy=D); s.cut(a, '45,63 51,62 51,67 46,68', '#c08a66', dy=D)
    strata(s, '3,40 6,35 30,34 33,33 60,33 64,35 77,35 80,39 74,41 75,44 60,46 54,44 36,46 26,44 12,47 9,42', [(4, '奶', 0), (4, '赭', 2), (12, '锈', 1)], seed=7, dy=D)
    s.cut(s.a, '16,47 40,46 66,46 66,48 40,48 16,49', B['紫'][0], dy=D)
    for x, u in zip((14, 33, 53), p['bowls']): bowl(s, x, 28, dy=D-u)
    hole(s, 46, 49, dy=D, blink=p['blink']); hole(s, 55, 49, dy=D, blink=p['blink']); s.line(s.a, '49,55 52,56 55,55', '#33202a', dy=D)
    strata(s, '10,54 18,53 21,60 24,66 17,69 11,63', [(6, '赭', 0), (12, '粉', 0)], seed=3, dy=D-A); strata(s, '64,54 72,54 75,61 70,68 63,66', [(6, '赭', 0), (12, '粉', 0)], seed=3, dy=D-A)
    return s.tidy()
def rock_porter(p=None):
    """年纪最大，层数最多，走得最慢；头上长了一丛草，鸟以为是山"""
    s = S(); basket(s, '9,26 24,23 34,26 33,46 30,60 14,60'); s.fill(s.blob('9,26 24,23 35,26 34,30 22,28 10,31'), WICK[0]); stack(s, 9, 21, 4); s.cut(s.a, '8,27 22,26 35,27 35,30 22,29 9,31', WICK[4])
    strata(s, '33,64 44,63 46,74.4! 31,74.4!', [(4, '紫', 0), (9, '锈', 0)])
    strata(s, '27,67 29,56 25,48 29,39 27,30 31,20 56,20 60,29 57,38 62,48 58,57 61,67 44,69', [(6, '赭', 1), (6, '奶', 0), (4, '锈', 2), (7, '粉', 0), (3, '灰绿', 2), (6, '赭', 0), (5, '紫', 2), (6, '奶', 0), (9, '锈', 0)], tilt=.05, seed=11)
    strata(s, '48,64 60,64 66,74.4! 47,74.4!', [(4, '锈', 0), (9, '紫', 0)], seed=2)
    strata(s, '20,19 23,13 28,12 30,8 55,8 58,11 66,13 65,17 67,20 58,23 48,21 36,24 28,22', [(5, '锈', 0), (5, '奶', 2), (12, '赭', 1)], tilt=.03, seed=12); s.cut(s.a, '28,24 44,23 58,23 58,25 44,25 28,26', B['紫'][0])
    for x, h, k in ((30, 5, -1), (33, 8, -1), (36, 6, 1), (39, 9, 1), (43, 5, 1), (47, 7, 2)): s.line(None, f'{x},10 {x+k*.4},{10-h*.6} {x+k*1.6},{10-h}', ['#8fae5c', '#6f8a4a'][x % 2]); s.line(None, f'{x+1},10 {x+1+k*.3},{10-h*.5}', '#6f8a4a')
    hole(s, 46, 26); hole(s, 54, 26); s.line(s.a, '49,33 53,33', '#33202a')
    s.line(s.a, '31,31 40,36 44,44 40,54 32,58', '#5a4238'); s.line(s.a, '32,31 41,36 45,44 41,54 33,58', '#8a6a4c')
    strata(s, '46,42 54,41 58,48 57,55 49,56 45,49', [(6, '粉', 0), (12, '赭', 0)], seed=5); return s.tidy()

# ═════════ 三、借壳：身子是一团软的，捡到什么就住进什么
BUFF = ramp(48, .065, [.38, .48, .58, .68, .79], 20)
SOFT = ramp(330, .035, [.44, .53, .63, .73, .82], 40); SD = SOFT[0]
JAR = ramp(44, .06, [.28, .36, .45, .54, .65], 16)        # 酱釉缸
def tentfoot(s, x, y=74, R=SOFT, w=3.2, l=6, dx=0): LM(s, f'{x},{y-l},{w} {x+.6},{y-2.6},{w-.4}', R, 4); V(s, f'{x-w},{y-2} {x+1},{y-3.4} {x+w+2.4},{y-1} {x+w+2},{y+.4}! {x-w},{y+.4}!', R, 3)
def shell_dad(p=None):
    """住在窑上拆下来的三节瓦筒里，头顶还冒烟；从破口往外看火"""
    s = S()
    for x in (31, 40, 51): tentfoot(s, x)
    for y0, y1, w0, w1 in ((50, 70.4, 13, 14), (30, 51, 12, 13), (11, 31, 11, 12)):               # 三节瓦筒，一节套一节
        c = 42; cyl(s, f'{c-w0},{y0}! {c+w0},{y0}! {c+w1},{y1}! {c-w1},{y1}!', BUFF)
        s.cut(s.a, f'{c-w0},{y0+2}! {c+w0},{y0+2}! {c+w0},{y0+5}! {c-w0},{y0+5}!', BUFF[1])
        k = cyl(s, f'{c-w0-3},{y0-2}! {c+w0+3},{y0-2}! {c+w0+3},{y0+3}! {c-w0-3},{y0+3}!', BUFF, ((-.8, 2), (-.6, 3), (-.2, 4), (.2, 3), (.6, 2), (9, 1))); s.cut(k, f'{c-w0-3},{y0+3}! {c+w0+3},{y0+3}! {c+w0+3},{y0+4}! {c-w0-3},{y0+4}!', BUFF[2])
    s.px(30, 57, '.g/g./g./.g', {'g': BUFF[1]}); s.line(s.a, '46,60 48,64 47,68', BUFF[1])
    s.cut(s.a, '27,8 57,8 57,12 53,16 50,13 46,20 42,14 38,18 34,14 32,24 29,16 27,13', '#5a443f'); s.cut(s.a, '27,8! 57,8! 57,10! 27,10!', '#3f2e2e')
    m = s.fill(s.blob('40,40! 38,33! 41,30! 40,26! 46,23! 50,25! 54,22! 54,46! 47,46! 45,42!'), '#6a4538'); s.cut(m, '40,40! 38,33! 41,30! 40,26! 46,23! 50,25! 54,22! 54,25! 47,27! 43,31! 42,36! 43,41!', BUFF[4]); f = V(s, '46,44 45,35 49,29 57,28 62,34 61,42 53,46', SOFT, 7)
    eye(s, 52, 33); eye(s, 58, 33); s.px(54, 39, 'dd', {'d': '#7a4a5c'}); s.px(49, 38, 'cc', {'c': '#dba0a4'})
    s.line(s.a, '39,33! 36,36! 37,40!', BUFF[1]); s.line(s.a, '46,46! 44,49!', BUFF[1])
    s.line(None, '70,42! 70,74!', IRON[1]); s.line(None, '71,42! 71,74!', IRON[2]); s.px(69, 38, '.a./aab/abb/.b.', {'a': '#f3b25c', 'b': '#d8693c'})
    s.fill(s.blob('50,53 55,51 57,56 52,58'), '#3b2529'); LM(s, '54,55,3 62,59,3 69,57,3.2', SOFT, 4, shadow=BUFF[0])
    s.fill(s.blob('29,54 34,52 36,57 31,59'), '#3b2529'); LM(s, '32,56,2.8 28,62,2.8 32,66,3', SOFT, 4, shadow=BUFF[0])
    return s.tidy()
def shell_kid(p=None):
    """先住一只缺口茶杯，长大了再换"""
    p = {**dict(dy=0, up=0, eyes=0, feet=1), **(p or {})}; s = S(dy=p['dy']); U = p['up']
    if p['feet']: [tentfoot(s, x, l=4, w=2.2) for x in (39, 49)]
    LM(s, '53,63,1.6 59,64,1.5 58,69,1.5 52,70,1.6', LINEN, 3)
    s.fill(s.blob('35,60 45,59 54,60 53,64 36,64'), LINEN[0])
    f = V(s, f'36,{min(68, 66-min(U,0))} 36,{57-U} 41,{52-U} 48,{52-U} 53,{57-U} 53,{min(68, 66-min(U,0))}', SOFT, 7); eye(s, 45, 56-U, p['eyes']); eye(s, 50, 56-U, p['eyes']); s.px(42, 59-U, 'cc', {'c': '#dba0a4'})
    c = V(s, '34,60! 40,61! 42,63! 45,61! 55,60! 54,68 50,72 39,72 35,68', LINEN, 7, shadow=SD); s.a[73+p['dy']:] &= ~s.blob('30,73! 60,73! 60,90! 30,90!')[73+p['dy']:] if not p['feet'] else True; s.cut(c, '35,65 45,66 55,65 55,67 45,68 35,67', '#6f9a94')
    return s.tidy()
def shell_lady(p=None):
    """住在一口酱釉大水缸里，缸里自己煮自己的面"""
    p = {**dict(lift=0, dy=0, eyes=0), **(p or {})}; s = S(dy=p['dy']); L = p['lift']
    for x in (28, 40, 53): tentfoot(s, x, w=3.8)
    f = V(s, '20,48 20,36 27,27 42,24 56,28 62,37 61,48', SOFT, 12)
    KE = ramp(84, .03, [.62, .72, .82, .90]); K1 = V(s, '18,38 21,28 32,21 50,20 61,28 64,37 56,33 42,31 28,33', KE, 6, shadow=SD); K2 = V(s, '20,35 13,30 9,36 12,42 20,39', KE, 3)
    for q in ('27,26', '35,24', '43,26', '51,23', '57,29', '31,30', '13,35'): a, b = map(int, q.split(',')); s.px(a, b, '.r/rrr/.r', {'r': '#a8503f'})      # 白头巾，红花点
    if p['eyes'] == 0: eye(s, 47, 35); eye(s, 56, 35)
    else: s.px(46, 36, '.dd./d..d', {'d': INK}); s.px(55, 36, '.dd./d..d', {'d': INK})
    s.px(42, 39, 'ccc', {'c': '#dba0a4'}); s.px(59, 39, 'cc', {'c': '#dba0a4'}); s.px(50, 40, 'd..d/.dd.', {'d': '#7a4a5c'})
    m = V(s, '14,47! 68,47! 71,54 68,62 60,70 52,71! 30,71! 22,70 14,62 11,54', JAR, 15, shadow=SD)
    V(s, '11,44! 71,44! 71,48! 41,50 11,48!', JAR[1:], 4); s.line(s.a, '12,49 41,51 70,49', JAR[0])
    s.cut(m, '18,51 24,51 22,60 18,58', '#c48a66'); s.cut(m, '19,52 21,52 20,56 18,55', '#f0cfa8')
    s.cut(m, '26,51 34,52 33,60 31,66 29,58 27,57', '#5f8a7c'); s.cut(m, '44,52 60,51 58,58 55,57 53,66 50,58 46,59', '#5f8a7c'); s.cut(m, '27,52 30,52 29,57', '#8ab3a2')   # 流下来的绿釉
    y = 42-L
    for i, x in enumerate((74, 76, 78, 80)): s.line(None, f'{x},{y+0} {x+(i % 2)*.6},{y+12} {x-.4},{y+21+(i*2) % 5}', [LINEN[3], '#ead9a4', LINEN[3], '#d8c088'][i])
    s.line(None, f'{66},{y+5}! {85},{y-1}!', WOOD[1]); LM(s, f'59,46,3.6 68,{y+8},3.4 71,{y+3},3.2', SOFT, 4, shadow=JAR[0]); LM(s, '22,46,3.6 14,50,3.2 15,56,3.2', SOFT, 4, shadow=JAR[0])
    return s.tidy()
def shell_porter(p=None):
    """横着住在一只双耳大罐里，像寄居蟹；瓦用绳子捆在罐顶上"""
    s = S()
    for x in (26, 38, 50): tentfoot(s, x, w=3.4, l=9)
    J = ramp(200, .02, [.40, .49, .58, .68, .78], -30)
    LM(s, '20,46,2 26,40,1.8 33,43,1.8', J, 3)
    m = V(s, '10,56 13,46 24,40 40,40 52,45 58,46! 58,67! 51,68 38,71 22,70 13,65', J, 15)
    s.cut(m, '13,53 24,51 40,52 53,54 53,57 40,55 24,54 13,56', '#b0683f'); s.cut(m, '13,58 24,57 40,58 53,59 53,60 40,59 24,58 13,59', '#b0683f')
    f = V(s, '55,48 63,47 71,52 73,59 69,66 60,68 54,66', SOFT, 9); V(s, '53,43! 58,42! 60,56 58,70! 53,69! 55,56', J[1:], 3, shadow=None)
    eye(s, 64, 54); eye(s, 70, 54); s.px(66, 61, 'dd', {'d': '#7a4a5c'}); s.px(61, 59, 'cc', {'c': '#dba0a4'})
    LM(s, '62,65,3 66,70,2.6 70,72,2.6', SOFT, 3, shadow=SD)
    for k, (X, n, R) in enumerate(((16, 7, CLAY), (27, 8, BUFF), (38, 7, ramp(30, .055, [.36, .45, .54, .63, .72])))):   # 三摞弯瓦，一片扣一片
        for i in range(n):
            y = 38-i*3+(i == 0); o = [0, 1, 0, -1, 0, 1, 0, 0][(i+k*2) % 8]
            q = s.blob(f'{X+o},{y+3}! {X+o},{y} {X+5.5+o},{y-2.4} {X+11+o},{y} {X+11+o},{y+3}! {X+5.5+o},{y+1}'); s.fill(q, R[2]); s.cut(q, f'{X+o-1},{y+4} {X+o-1},{y-4} {X+4+o},{y-4} {X+4+o},{y+4}', R[3])
            s.line(None, f'{X+o},{y} {X+5.5+o},{y-2.6} {X+11+o},{y}', R[4]); s.line(q, f'{X+o},{y+3} {X+5.5+o},{y+1} {X+11+o},{y+3}', R[0])
    for d, c in ((0, '#5a4238'), (1, '#b08d62')): s.line(None, f'{14+d},62! {13+d},40 {19+d},24 {24+d},20! {44+d},20! {50+d},30 {53+d},44 {52+d},64!', c)
    return s.tidy()
ALL = {'动物': (ani_dad, ani_kid, ani_lady, ani_porter), '层岩': (rock_dad, rock_kid, rock_lady, rock_porter), '借壳': (shell_dad, shell_kid, shell_lady, shell_porter)}
if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2:
        lineup([f().im() for f in ALL[sys.argv[2]]], 7).save(sys.argv[1]); sys.exit()
    I = [lineup([f().im() for f in ALL[k]]+[ref('octo'), ref('deer'), ref('rat_chef'), ref('snake')], 5) for k in ALL]; o = Image.new('RGB', (max(i.width for i in I), sum(i.height for i in I)), (205, 165, 140)); y = 0
    for i in I: o.paste(i, (0, y)); y += i.height
    o.save(sys.argv[1]); print(o.size)
