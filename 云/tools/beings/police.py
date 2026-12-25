"""帝国警察三套装甲（12-24，设计小样）。一帧 96×80，脚底第 74 行，朝右。
硬甲的画法：轮廓用直边和硬折角；每片甲三个平面（顶上亮、正面中、背光暗），下沿一道亮唇，唇下压一道最深的影。
黑甲在亮红土地上不糊：顶面接天光（冷灰蓝），最底下接一点红土反光。同一套的三个职务共用头盔和甲片的函数，只改一两处。"""
from kit import *
K = ramp(270, .016, [.175, .235, .295, .365, .45, .56], 12)      # 甲：暗→亮
SKY = '#a3b1c2'; GAP = '#0f0e14'; EARTH = '#3b2a2e'
GLASS = '#16151d'

def hard(pts):
    """默认每个点都是硬角；点后面写 ~ 才是弯的"""
    return ' '.join(t[:-1] if t.endswith('~') else t+'!' for t in pts.split())
def slab(x0, y0, w0, x1, y1, w1):
    """两点之间一截有棱的甲，两头宽度可以不一样"""
    a = np.array([x1-x0, y1-y0], float); a /= np.linalg.norm(a); nx, ny = -a[1], a[0]
    return ' '.join(f'{x:.2f},{y:.2f}' for x, y in [(x0+nx*w0, y0+ny*w0), (x1+nx*w1, y1+ny*w1), (x1-nx*w1, y1-ny*w1), (x0-nx*w0, y0-ny*w0)])
def P(s, pts, t=2, hi=None, lo=None, lip=True, top=True, sh=2, R=K, dx=0, dy=0, edge=SKY):
    """一片硬甲。t 正面用第几档，hi / lo = 亮面、暗面的多边形"""
    m = s.blob(hard(pts), dx, dy)
    for k in range(sh, 0, -1): s.cast(m, GAP, 0, k)
    s.fill(m, R[t]); up = min(t+2, 5)
    if hi: s.cut(m, hard(hi), R[min(t+1, 5)], dx, dy)
    if lo: s.cut(m, hard(lo), R[max(t-1, 0)], dx, dy)
    xs = np.where(m.any(0))[0]; mid = xs[0]+(xs[-1]-xs[0])*.62; X = np.arange(s.w)[None, :]
    if lip:
        e = m & ~np.roll(m, -1, 0); s.rgb[e & (X < mid)] = hexc(R[min(t+1, 5)]); s.rgb[e & (X >= mid)] = hexc(R[t])
    if top:
        e = m & ~np.roll(m, 1, 0); s.rgb[e & (X < mid)] = hexc(R[up]); s.rgb[e & (X >= mid)] = hexc(R[min(t+1, 5)])
        if top == 2: s.rgb[e & (X < mid)] = hexc(edge)
    return m
def seam(s, m, pts, dx=0, dy=0, light=None, R=K):
    """甲片接缝：一条最深的线，受光那边挨着一条亮的"""
    if light: s.line(m, pts, R[light], dx-1, dy)
    s.line(m, pts, GAP, dx, dy)
FIST = '.44433.../4443332../44333322./3g33g322./3g33g321./.2g22g11./..1.11.../'
def fist(s, x, y, R=K, d=0):
    """铁手套：手背一整块，三节手指有缝"""
    pal = {str(i): R[max(0, min(5, i-d))] for i in range(6)}; pal['g'] = GAP; s.px(x, y, FIST.rstrip('/'), pal)
def boot(s, x, y, R=K, d=0, w=0):
    """铁靴，脚尖朝右；x = 脚踝中间，y = 鞋底那一行"""
    P(s, f'{x-6},{y-7} {x+3},{y-7} {x+5},{y-4} {x+10+w},{y-2} {x+10+w},{y+.4} {x-6},{y+.4}', 2-d, hi=f'{x-6},{y-7} {x},{y-7} {x},{y+1} {x-6},{y+1}', lip=False, R=R, sh=1)
def leg(s, hip, foot, lift=0, R=K, d=0, w=5):
    """直腿或弯腿：大腿、胫甲、靴。膝盖永远往前弯"""
    hx, hy = hip; fx, fy = foot[0], foot[1]-lift; kx = (hx+fx)/2+(2.5 if lift else 1.2); ky = (hy+fy-6)/2
    P(s, slab(hx, hy, w-.4, kx, ky+2, w-1), 1-d if d else 1, lip=False, top=False, sh=0, R=R)
    P(s, slab(kx, ky-1, w, fx-1, fy-5, w-.8), 2-d, lip=False, sh=1, R=R)
    boot(s, fx, fy, R, d)
def slit(s, m, pts, glow, spot, look=1, g=GLASS, dx=0, dy=0):
    """目镜：深槽里一条暗光，朝着看的那头是最亮的一块。亮块在哪头就是往哪看"""
    s.cut(m, hard(pts), g, dx, dy); (x0, x1, y) = glow
    for x in range(x0, x1+1): s.px(x, y, 'a', {'a': spot[0]})
    n = 5; xs = range(x1-n+1, x1+1) if look > 0 else range(x0, x0+n)
    for x in xs: s.px(x, y, 'a/a', {'a': spot[1]})

# ───────── 一、甲虫（全黑）：头盔和背甲是一条往前压的硬壳
ICE = ('#6f97a8', '#eafaff')
def b_back(s, k=0, dx=0, dy=0, n=3):
    """背甲：下面的先画，上面的压下来。每片下沿平直，后角往外支出去，轮廓是一级一级的"""
    L = [('10,70 17,57 24,51 42,51 45,62 43,70', '10,70 17,57 24,51 31,51 24,71'),
         ('12,60 19,47 27,41 46,41 50,52 48,60', '12,60 19,47 27,41 34,41 27,61'),
         ('16,50 24,37 32,30 49,32 54,42 52,50', '16,50 24,37 32,30 39,30 31,51')][3-n:]
    for a, h in L: P(s, a, 2, hi=h, dx=dx, dy=dy, top=2)
def b_helm(s, dx=0, dy=0, eye=True, look=1, crest=0):
    """盔：一整块楔形的铁，上下两个斜面在前头收成一道钝棱，目缝就开在棱上。后脑直着压到背甲，没有外张的檐"""
    P(s, '30,30 70,30 70,35 60,42 34,42 28,38', 1, hi='30,30 45,30 48,42 34,42 28,38', dx=dx, dy=dy, top=0)     # 下斜面
    m = P(s, '27,33 32,20 37,15 55,15 70,26 70,30 27,30', 2, hi='27,33 32,20 37,15 47,15 41,23 38,33', lo='55,15 71,26 71,31 58,31 52,22', dx=dx, dy=dy, top=2, sh=0)
    if crest:
        P(s, '20,15 27,8 49,10 65,21 60,22 48,16 35,15 31,19', 3, hi='20,15 27,8 38,8 35,15 31,19', dx=dx, dy=dy, top=2, sh=2)
    s.cut(s.a, hard('27,30 48,30 48,31 27,31'), GAP, dx, dy)
    if eye: slit(s, s.a, '45,26 70,26 70,32 48,32', (49+dx, 69+dx, 28+dy), ICE, look, dx=dx, dy=dy)
    s.px(46, 35, 'g.g.g.g/g.g.g.g/g.g.g.g', {'g': GAP}, dx, dy)                       # 出声的格栅
    return m
def b_arm(s, x, y, hx, hy, R=K, d=0):
    ex, ey = (x+hx)/2-3, max(y, hy)-2
    P(s, slab(x, y, 4, ex, ey, 4), 1, lip=False, R=R, sh=1); P(s, slab(ex-1, ey, 4, hx-3, hy, 5), 3-d, lo=None, R=R, sh=1); fist(s, hx-3, hy-4, R, d)
def beetle_xun(p=None):
    p = {**dict(f1=(47, 74), l1=0, f2=(31, 74), l2=0, bob=0, arm=(57, 56), look=1, sway=0), **(p or {})}; b = p['bob']
    s = S(); leg(s, (34, 60+b), p['f2'], p['l2'], d=1)
    P(s, '38,42 57,40 60,50 57,60 50,65 38,65', 1, hi='38,42 48,41 48,65 38,65', dy=b, lip=False)   # 肚甲
    seam(s, s.a, '40,52! 60,50!', 0, b, None); seam(s, s.a, '40,58! 58,57!', 0, b)
    leg(s, (44, 60+b), p['f1'], p['l1']); b_back(s, dy=p.get('lag', b))
    b_helm(s, dy=b, look=p['look']); b_arm(s, 45, 46+b, p['arm'][0], p['arm'][1]+b)
    return s.tidy()
def beetle_cha(p=None):
    """查人的：同一顶盔，目缝换成一只伸出来的镜筒；另一只手端着托盘"""
    s = S(); leg(s, (34, 60), (31, 74), d=1)
    P(s, '38,42 57,40 60,50 57,60 50,65 38,65', 1, hi='38,42 48,41 48,65 38,65', lip=False)
    seam(s, s.a, '40,58! 58,57!'); leg(s, (44, 60), (47, 74)); b_back(s)
    m = b_helm(s, eye=False)
    P(s, '56,22 66,22 66,35 56,35', 1, top=1); c = P(s, '65,20 74,20 76,22 76,34 74,36 65,36', 3, lo='65,29 77,29 77,37 65,37', top=2)
    s.cut(c, hard('72,22 77,22 77,34 72,34'), GLASS); s.px(73, 25, 'ab/ab/ab/bb/aa/aa/aa', {'a': ICE[0], 'b': ICE[1]})
    P(s, '56,54 80,54 80,57 56,57', 3, top=2, lip=False); s.px(66, 49, '.334./33433/32332/33322/.322.', {'2': '#8d4f38', '3': '#b06a48', '4': '#cd8a60'})  # 盘里一只没收的小罐
    b_arm(s, 45, 46, 57, 58)
    return s.tidy()
def beetle_guan(p=None):
    """管事的：盔顶多一片往后掠的脊，背甲多一片，整个大一圈；两只手从甲底下伸出来"""
    s = S(); boot(s, 34, 74, d=1); boot(s, 56, 74, w=1)
    P(s, '44,40 64,40 67,52 64,66 44,68', 1, hi='44,40 54,40 54,68 44,68', lip=False); seam(s, s.a, '46,60! 66,58!')
    for a, h in (('4,71 12,58 20,52 50,52 54,64 52,71', '4,71 12,58 20,52 28,52 20,72'), ('6,61 14,48 23,42 53,42 58,54 56,61', '6,61 14,48 23,42 31,42 23,62'),
                 ('10,51 18,38 27,31 55,32 61,44 59,51', '10,51 18,38 27,31 35,31 26,52'), ('15,40 21,29 31,22 56,24 62,34 60,40', '15,40 21,29 31,22 39,22 31,41')):
        P(s, a, 2, hi=h, top=2)
    b_helm(s, 4, -7, crest=1); b_arm(s, 54, 48, 68, 59); return s.tidy()

# ───────── 二、立碑（黑 + 青绿）：直背、平顶、方肩，甲片一条条垂着，腿露出来
T = ramp(188, .07, [.34, .50, .68, .86], -14); TV = (T[1], T[3])
def t_helm(s, dx=0, dy=0, h=0, look=1, visor=True):
    m = P(s, f'36,33 33,{7-h} 35,{5-h} 58,{5-h} 60,{7-h} 60,17 62,19 60,26 58,33 54,35 39,35', 2,
          hi=f'36,33 33,{7-h} 35,{5-h} 44,{5-h} 44,35 39,35', lo='53,24 63,24 63,36 53,36', dx=dx, dy=dy, top=2)
    seam(s, m, f'44,35! 44,{5-h}!', dx, dy, 4)
    if visor:
        s.cut(m, hard('46,19 59,19 59,26 46,26'), GLASS, dx, dy)
        x0, x1 = 48+dx, 58+dx
        for x in range(x0, x1+1): s.px(x, 22+dy, 'a/a', {'a': T[1]})
        for x in (range(x1-4, x1+1) if look > 0 else range(x0, x0+5)): s.px(x, 22+dy, 'a/a', {'a': T[3]})
        s.line(m, '46,18! 61,18!', K[5], dx, dy)
    s.px(47, 29, 'gggg/..../gggg', {'g': GAP}, dx, dy)
    return m
def t_body(s, dy=0, w=0, skirt=0):
    # 里层，从甲片缝里露一点青绿
    s.fill(s.blob(hard(f'34,52 56,52 56,{60+skirt} 34,{60+skirt}'), 0, dy), T[0])
    P(s, f'33,35 54,35 59,41 57,54 34,54 32,43', 2, hi='33,35 42,35 42,54 34,54 32,43', lo='54,35 60,41 58,55 53,55', dy=dy)
    seam(s, s.a, '42,36! 42,53!', 0, dy, 4)
    for x0, x1, t in ((31-w, 39, 3), (41, 48, 2), (50, 58+w, 1)):
        P(s, f'{x0},53 {x1},53 {x1},{62+skirt} {x1-2},{64+skirt} {x0},{64+skirt}', t, dy=dy, sh=1)
def t_shoulder(s, dx=0, dy=0, w=0):
    m = P(s, f'{22-w},29 {23-w},28 43,28 44,29 43,43 {23-w},43', 3, hi=f'{22-w},31 {24-w},28 32,28 32,44 {23-w},44', dx=dx, dy=dy, top=2)
    s.line(m, f'{23-w},39! 43,39!', T[2], dx, dy); return m
def t_arm(s, x, y, hx, hy, d=0):
    ex, ey = x-1, y+11
    P(s, slab(x, y, 3.6, ex, ey, 3.4), 1, lip=False, sh=0); P(s, slab(ex-1, ey-2, 3.4, hx-2, hy, 3.8), 3-d, sh=1); fist(s, hx-3, hy-4, d=d)
def t_hang(s, x, y, hx, hy, d=0):
    """胳膊贴着身子垂下来：前臂一整截方甲，手握着"""
    P(s, slab(x, y, 4, (x+hx)/2, y+9, 4), 0, lip=False, top=False, sh=0)
    P(s, slab(hx+(x-hx)*.5, y+5, 4.2, hx, hy, 4.8), 3-d, hi=slab(hx+(x-hx)*.5-2.6, y+5, 1.6, hx-3, hy, 1.8), sh=1)
    pal = {str(i): K[max(0, i-d)] for i in range(6)}; pal['g'] = GAP; s.px(hx-5, hy+1, '.4444332./444333322/44g33g222/33g33g221/.3g32g21.', pal)
def tall_xun(p=None):
    p = {**dict(f1=(49, 74), l1=0, f2=(36, 74), l2=0, bob=0, arm=(33, 58), look=1), **(p or {})}; b = p['bob']
    s = S(); leg(s, (38, 60+b), p['f2'], p['l2'], d=1, w=4.4); leg(s, (48, 60+b), p['f1'], p['l1'], w=4.4)
    t_body(s, b); t_helm(s, 0, b, look=p['look']); t_hang(s, 33, 42+b, p['arm'][0], p['arm'][1]+b); t_shoulder(s, 0, b)
    return s.tidy()
def tall_cha(p=None):
    """查人的：同一顶盔，前面翻下来一块青绿的验货镜片；手里一块铁板"""
    s = S(); leg(s, (38, 60), (36, 74), d=1, w=4.4); leg(s, (48, 60), (49, 74), w=4.4); t_body(s); m = t_helm(s)
    P(s, '53,16 57,14 66,14 66,17', 3, lip=False, top=2)
    g = s.fill(s.blob(hard('61,17 67,17 67,31 61,29')), T[2]); s.cut(g, hard('61,17 64,17 64,31 61,31'), T[1]); s.px(64, 21, 'ww/ww/ww/ww', {'w': T[3]})
    P(s, '54,47 74,43 75,46 55,59', 3, top=2); s.line(s.a, '58,51! 72,46!', T[2])
    t_arm(s, 32, 42, 56, 55); t_shoulder(s); return s.tidy()
def tall_guan(p=None):
    """管事的：盔再高出一截，肩甲宽一倍，前面两只手叠着"""
    s = S(dy=2); leg(s, (38, 60), (35, 72), d=1, w=5); leg(s, (50, 60), (51, 72), w=5)
    P(s, '52,30 68,30 69,31 68,45 54,45', 1, top=1); t_body(s, 0, 4, 1); t_helm(s, 0, 0, h=5)
    s.cut(s.a, hard('46,3 49,3 49,14 46,14'), T[2]); s.cut(s.a, hard('46,3 47,3 47,14 46,14'), T[3])
    P(s, '62,54 72,54 72,72.4 62,72.4', 1, hi='62,54 65,54 65,73 62,73', top=2)                # 面前立着的一块铁牌
    P(s, slab(65, 45, 3.6, 66, 50, 3.8), 1, lip=False, sh=0); t_arm(s, 28, 42, 66, 52); t_shoulder(s, 0, 0, 7); return s.tidy()

# ───────── 三、沉球（黑 + 骨白）：身子是一只带棱的铁舱，头是陷在领圈里的一截炮塔，两条胳膊拖到膝盖
W_ = ramp(88, .022, [.44, .56, .68, .79, .87, .93], -10); AM = ('#a98a4e', '#fff2c8')
def o_body(s, dy=0, dx=0):
    m = P(s, '23,40 27,29 34,24 60,24 67,29 70,40 64,55 56,61 37,61 28,55', 2, hi='23,40 27,29 34,24 43,24 38,34 38,61 28,55', lo='38,46 70,41 64,55 56,61 38,61', dx=dx, dy=dy, top=2, lip=False)
    seam(s, m, '38,61! 38,34! 43,24!', dx, dy, 4); seam(s, m, '38,45! 69,41!', dx, dy)
    k = P(s, '45,30 62,30 63,37 46,39', 4, dx=dx, dy=dy, top=1, sh=1, R=W_)            # 骨白的胸牌，三道竖槽是响警报的地方
    for x in (49, 53, 57): s.cut(s.a, hard(f'{x},32 {x+1},32 {x+1},36 {x},36'), GAP, dx, dy)
    return m
def o_collar(s, dx=0, dy=0): return P(s, '37,25 38,21 63,21 65,25', 3, hi='37,25 38,21 46,21 46,25', dx=dx, dy=dy, R=W_, top=2, edge=W_[5], lip=False)
def o_head(s, dx=0, dy=0, look=1, lens=False):
    m = P(s, '40,23 40,13 44,8 58,8 62,13 63,23', 3, hi='40,23 40,13 44,8 48,8 47,23', lo='47,16 64,16 64,24 47,24', dx=dx, dy=dy, top=2, lip=False)
    if not lens: slit(s, m, '47,13 64,13 64,19 47,19', (49+dx, 62+dx, 16+dy), AM, look, dx=dx, dy=dy)
    return m
def o_arm(s, x, y, hx, hy, d=0, far=False):
    """胳膊 = 肩轴 + 一段细活塞 + 一大块方前臂 + 铁手"""
    ex, ey = x+(3 if far else -4), y+11; F = K
    P(s, slab(x, y, 4, ex, ey, 3), 1, lip=False, sh=1, top=False)
    P(s, slab(ex, ey-2, 5.6, hx, hy, 6.6), 3-d, hi=slab(ex-3.4, ey-2, 2.2, hx-4, hy, 2.6), sh=1)
    s.cut(s.a, hard(slab(ex+(hx-ex)*.62, ey-2+(hy-ey+2)*.62, 6.2, ex+(hx-ex)*.8, ey-2+(hy-ey+2)*.8, 6.4)), W_[3 if not d else 1])
    pal = {str(i): F[max(0, i-d)] for i in range(6)}; pal['g'] = GAP
    s.px(hx-6, hy, '.4444333322./444433333222/44g333g33g22/44g333g33g21/33g333g22g21/.3g.33g.2g1.', pal)
    P(s, f'{x-5},{y-5} {x+3},{y-6} {x+6},{y-2} {x+5},{y+4} {x-3},{y+5} {x-6},{y+1}', 3-d, hi=f'{x-5},{y-5} {x},{y-6} {x-1},{y+5} {x-6},{y+1}', sh=1, top=2 if not d else 1)
def ball_xun(p=None):
    p = {**dict(f1=(55, 74), l1=0, f2=(36, 74), l2=0, bob=0, a1=(19, 60), a2=(75, 58), look=1), **(p or {})}; b = p['bob']
    s = S(); o_arm(s, 65, 35+b, p['a2'][0], p['a2'][1]+b, 1, True); leg(s, (38, 56+b), p['f2'], p['l2'], d=1, w=6); leg(s, (54, 56+b), p['f1'], p['l1'], w=6)
    o_body(s, b); o_head(s, 0, b, p['look']); o_collar(s, 0, b); s.over(_front(s, b, p)) ; o_arm(s, 29, 36+b, p['a1'][0], p['a1'][1]+b)
    return s.tidy()
def _front(s, b, p):
    o = S(); return o
def ball_cha(p=None):
    """查人的：炮塔上换一只大圆镜；一只手拎着没收东西的铁笼"""
    s = S(); o_arm(s, 65, 35, 77, 54, 1, True); leg(s, (38, 56), (36, 74), d=1, w=6); leg(s, (54, 56), (55, 74), w=6)
    o_body(s); m = o_head(s, lens=True); c = P(s, '50,10 63,9 68,12 68,20 64,22 50,21', 3, R=W_, top=2, edge=W_[5])
    g = s.cut(c, '57,15 61,10 66,15 61,20', GLASS); s.px(60, 13, '.aa./abba/abba/.aa.', {'a': AM[0], 'b': AM[1]})
    o_collar(s); o_arm(s, 29, 36, 19, 60)
    P(s, '70,60 86,60 86,74 70,74', 1, top=2)
    for x in (73, 77, 81): s.cut(s.a, hard(f'{x},63 {x+1.6},63 {x+1.6},72 {x},72'), GAP)
    return s.tidy()
def ball_guan(p=None):
    """管事的：铁舱大一圈，直接坐在地上，领圈两头竖起两片白板"""
    s = S(dy=1); o_arm(s, 73, 40, 79, 62, 1, True)
    m = P(s, '14,56 18,38 28,28 64,28 76,38 78,56 70,73.4 22,73.4', 2, hi='14,56 18,38 28,28 40,28 33,41 33,73.4 22,73.4', lo='33,58 78,54 70,74 33,74', top=2, lip=False)
    seam(s, m, '33,73! 33,41! 40,28!', light=4); seam(s, m, '33,57! 77,53!')
    P(s, '43,35 68,35 69,46 44,48', 4, R=W_, top=1, sh=1)
    for x in (47, 51, 55, 59, 63): s.cut(s.a, hard(f'{x},38 {x+1},38 {x+1},44 {x},44'), GAP)
    o_head(s, 1, 4); P(s, '41,27 41,17 45,12 57,12 54,17 48,18 48,27', 3, hi='41,27 41,17 45,12 48,12 45,18 45,27', R=W_, top=2, edge=W_[5], sh=0, lip=False); P(s, '35,29 36,24 67,24 69,29', 3, hi='35,29 36,24 46,24 46,29', R=W_, top=2, edge=W_[5], lip=False)
    o_arm(s, 23, 41, 19, 62); return s.tidy()
# ───────── 两只手抓住章鱼拖走：攥着的地方都在胸前，手肘弯着
def grab(kind):
    from PIL import Image
    J = __import__('json').load(open(CH+'/octo/octo.json')); fr = J['anims']['held_walk']['frames'][1]; gx, gy = J['anims']['held_walk']['grip'][1]
    oc = Image.open(CH+'/octo/octo.png').convert('RGBA').crop((96*fr, 0, 96*fr+96, 80)); s = S(130, 80)
    hx, hy = {'甲虫': (66, 47), '立碑': (62, 52), '沉球': (76, 50)}[kind]; o = S(130, 80); far = S(130, 80)
    if kind == '甲虫':
        leg(s, (34, 60), (27, 74), d=1); P(s, '38,42 57,40 60,50 57,60 50,65 38,65', 1, hi='38,42 48,41 48,65 38,65', lip=False); leg(s, (44, 60), (49, 74)); b_back(s); b_helm(s); near = lambda: b_arm(s, 47, 47, hx-1, hy); b_arm(far, 56, 46, hx+6, hy-4, d=1)
    if kind == '立碑':
        leg(s, (38, 60), (31, 74), d=1, w=4.4); leg(s, (48, 60), (52, 74), w=4.4); t_body(s); t_helm(s); near = lambda: (t_arm(s, 33, 40, hx-1, hy), t_shoulder(s)); P(far, slab(54, 47, 3.4, hx+3, hy-2, 3.8), 1, lip=False); fist(far, hx+3, hy-7, d=1)
    if kind == '沉球':
        leg(s, (38, 56), (32, 74), d=1, w=6); leg(s, (54, 56), (58, 74), w=6); o_body(s); o_head(s); o_collar(s)
        P(far, slab(62, 40, 5, hx+2, hy-3, 6), 1); fist(far, hx+3, hy-7, d=1)
        def near():
            P(s, slab(30, 38, 4, 37, 48, 3.6), 1, lip=False); P(s, slab(35, 46, 5.6, hx-4, hy+1, 6.4), 3, hi=slab(35, 43, 2.4, hx-4, hy-2, 2.8)); s.cut(s.a, hard(slab(57, 48.8, 6.1, 62, 49.4, 6.3)), W_[3])
            s.px(hx-5, hy-5, '.44443332../444433333222/44433g333g22/444333332222/33g333g333g2/33g22g222g1/.2222g22211/..1111g11..', {**{str(i): K[i] for i in range(6)}, 'g': GAP}); P(s, '25,30 33,29 36,33 35,39 27,40 24,36', 3, hi='25,30 30,29 29,40 24,36', sh=1, top=2)
    near(); im = Image.new('RGBA', (150, 80)); im.alpha_composite(far.im()); q2 = Image.new('RGBA', im.size); q2.paste(oc, (hx+5-gx, 75-oc.getbbox()[3]))   # 章鱼贴着地拖，两只手一前一后按在脑袋上
    im = Image.alpha_composite(q2, im); im.alpha_composite(s.im()); return im
ALL = {'甲虫': (beetle_xun, beetle_cha, beetle_guan), '立碑': (tall_xun, tall_cha, tall_guan), '沉球': (ball_xun, ball_cha, ball_guan)}
if __name__ == '__main__':
    import sys
    t = sys.argv[1]
    I = [lineup([f().im() for f in ALL[k]]+[ref('octo')], 6) for k in ALL]; o = Image.new('RGB', (max(i.width for i in I), sum(i.height for i in I)), (205, 165, 140)); y = 0
    for i in I: o.paste(i, (0, y)); y += i.height
    o.save(t)
