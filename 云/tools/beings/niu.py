"""牛：一头老瘤牛。一格 100×68，脚底 (50, 63)，朝右画。站着的在 STAND（art/patrol/sand_niu），卧着、起身、吃草的在 DOOR（车马店后门）
python3 -B niu.py 看 站|卧|走 图.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tou; from tou import *
NIU = ramp(58, .044, [.29, .38, .47, .56, .65, .74, .82], 26); BEL = ramp(76, .032, [.50, .61, .71, .80, .88], 12); DUS = ramp(36, .034, [.22, .29, .36, .44, .52], 20); HRN = ramp(84, .028, [.40, .54, .68, .82, .92], 6); MUZ = ramp(26, .034, [.34, .44, .55, .66, .75], 24); MUD = ramp(38, .056, [.27, .34, .42, .50], 14); INK_ = {'k': '#1d110f', 'w': '#ffe8c0', 'b': DUS[1]}
ly = lambda: S(100, 68)
B0 = dict(dy=0, tilt=0, sx=1, br=0, head=(82.4, 27), ht=38, shut=0, ear=0, jaw=0, front=0, tail=((20.4, 31), (16.4, 38), (17, 47), (17.6, 53)), feet=((25, 0), (33, 0), (62, 0), (70, 0)), lie=0, kneel=0, mud=0, neck=0)
def niu(p=None):
    """feet = 近后、远后、近前、远前 (x, 离地)；head = 头顶（角根）；ht = 脸往下几度；lie 卧着 0/1；kneel 前腿跪着；sx 横着压（转身用）"""
    p = {**B0, **(p or {})}; L = []; b = p['br']; an = np.radians(p['tilt']); c, z = np.cos(an), np.sin(an); sx = p['sx']; lie = p['lie']
    def T(x, y): x0, y0 = x-46, y-40; return 50+(46+x0*c-y0*z-50)*sx, 40+x0*z+y0*c+p['dy']
    def t(q): return ' '.join('%.2f,%.2f' % T(a[0], a[1])+(',%.2f' % a[2] if len(a) > 2 else '') for a in q)
    def cut(s): s.a[64:] = False; return s
    def hoof(s, x, y, R):
        v(s, f'{x-2.2},{y} {x-2},{y-2.6} {x+1.6},{y-3} {x+3.4},{y-.4} {x+3.4},{y}', DUS[:3], 1); s.line(s.a, f'{x+1},{y-2.2} {x+1.4},{y-.2}', DUS[0])
    def leg(hip, foot, hind, R, sh=None):
        """后腿：膝朝前鼓、飞节朝后折，大腿一整块肉；前腿：肩窄，膝盖一个疙瘩，差不多是直的。腿抬起来就多弯一点"""
        s = ly(); h = np.array(T(*hip)); f = np.array([50+(foot[0]-50)*sx, 62.8-foot[1]]); d = f-h; n = np.array([-d[1], d[0]])/max(np.hypot(*d), 1); n = n if n[0] > 0 else -n; k = 1+foot[1]*.32+max(0, 27-np.hypot(*d))*.10; P = lambda u, o: h+d*u+n*o*k*min(1, sx+.2)
        if hind:
            a, e, g, m = P(.0, 0), P(.36, 3.6), P(.66, -2.6), P(.9, -.4)
            q = [(*a, 8.4), (*((a+e)/2+n*.6), 7.4), (*e, 5), (*(e*.45+g*.55), 3.3), (*g, 2.7), (*((g+m)/2), 1.9), (*m, 2)]
        else:
            a, e, g, m = P(.02, 0), P(.34, -1.8), P(.64, 1 if not foot[1] else 2.6), P(.9, -.2)
            q = [(*a, 6.6), (*((a+e)/2), 5.6), (*e, 4), (*((e+g)/2), 2.9), (*g, 2.7), (*((g+m)/2), 1.8), (*m, 2)]
        q = ' '.join('%.2f,%.2f,%.2f' % w for w in q); M = lm(s, q, R, 5, sh=sh)
        w = lambda u: f'{u[0]:.2f},{u[1]:.2f}'
        if hind: s.line(M, f'{w(g-n*1.6-d*.05)} {w(g-n*1.2+d*.04)}', R[-1]); s.line(M, f'{w(e+n*2.4)} {w(e*.6+g*.4+n*1.4)} {w(g+n*1.2)}', R[1])
        else: s.line(M, f'{w(g+n*1.2-d*.03)} {w(g+n*1.4+d*.03)}', R[-1]); s.line(M, f'{w(g-n*1.6+d*.02)} {w(m-n*1.2)}', R[1])
        s.cut(M, s_box(m, 5, 5.4), DUS[2]) if not p['mud'] else s.cut(M, s_box(m-d*.06, 6, 7.4), MUD[2]); hoof(s, f[0], f[1]+.8, R); return cut(s)
    def s_box(m, w, h): return f'{m[0]-w},{m[1]-h*.45} {m[0]-1},{m[1]-h*.7} {m[0]+w},{m[1]-h*.3} {m[0]+w},{m[1]+h} {m[0]-w},{m[1]+h}'
    def tail():
        s = ly(); q = [T(*a) if i == 0 else (50+(a[0]-50)*sx, a[1]+(p['dy'] if not lie else 0)) for i, a in enumerate(p['tail'])]; W = (1.7, 1.3, 1.1, 1.3); lm(s, ' '.join(f'{x:.2f},{y:.2f},{w}' for (x, y), w in zip(q, W)), NIU[1:5], 2)
        e = np.array(q[-1]); u = e-np.array(q[-2]); u = u/max(np.hypot(*u), .1); n = np.array([-u[1], u[0]]); w = lambda a, o: f'{(e+u*a+n*o)[0]:.2f},{(e+u*a+n*o)[1]:.2f}'
        v(s, f'{w(-1.6, .8)} {w(1.6, 2)} {w(5, 1.4)} {w(8, -.4)} {w(4.6, -1.6)} {w(1, -1.8)}', DUS[:4], 2); s.line(s.a, f'{w(0, .4)} {w(4, .6)}', DUS[3]); return cut(s)
    fh, bh, ff, bf = p['feet']
    if not lie and not p['front']: L.append(tail())
    # 远的两条腿
    if not lie:
        L.append(leg((31, 33), bh, 1, NIU[:4]))
        if p['kneel']: s = ly(); x, y = T(66, 41); lm(s, f'{x},{y},5 {x+5},{y+8},3.6 {x+7},60.6,2.8 {x+1},61.8,2 {x-4},62.2,1.8', NIU[:4], 4); hoof(s, x-7, 63.4, NIU); L.append(cut(s))
        else: L.append(leg((68, 36), bf, 0, NIU[:4]))
    # 脖子：从肩峰前头伸出去，底下垂一层皮，一直连到胸口
    X, Y = p['head']; X = 50+(X-50)*(sx if not p['front'] else 1); ht = p['ht']; s = ly(); a = np.array(T(64, 28)); e = np.array((X, Y)); m = (a+e)/2+np.array([0, -1.2+p['neck']]); r = lambda q: rot(q, ht, X, Y)
    jx, jy = (float(k) for k in r(f'{X+1},{Y+9.4}').split(',')); cx, cy = T(70, 46)
    D = v(s, f'{jx},{jy} {(jx*.55+cx*.45)+1},{jy*.5+cy*.5+3.4} {cx+3.4},{cy+2.4-lie} {cx-3},{cy+4.2-lie*2} {T(62, 42)[0]},{T(62, 42)[1]} {T(66, 34)[0]},{T(66, 34)[1]}', BEL[:4], 4) if not p['front'] else None
    if D is not None: s.line(D, f'{jx-1.6},{jy+1.4} {(jx+cx)/2-1.4},{(jy+cy)/2+2.6} {cx-1.6},{cy+1.4}', BEL[0]); s.line(D, f'{jx-4},{jy+.6} {(jx+cx)/2-5},{(jy+cy)/2} {cx-6},{cy-2.6}', NIU[2])
    N = lm(s, f'{a[0]},{a[1]+2},10 {m[0]},{m[1]+3.4},8.2 {e[0]-1.4},{e[1]+3.6},6.4', NIU, 8); L.append(cut(s))
    # 身子
    s = ly(); W = [(17.8, 37), (18.8, 30.6), (22.4, 26.6), (26.6, 24.2), (31, 25.4), (38, 27.2-b*.3), (46, 27.4-b*.4), (52, 25), (55.4, 20.6), (59.6, 15.4), (64.4, 14.8), (67.8, 18.4), (69.6, 24), (73, 31), (74, 39), (70.6, 46), (64, 47.6), (56, 48.6+b*.4), (47, 49.8+b), (39, 48+b*.7), (33.4, 44.6), (25, 45), (19.4, 42.6)]
    if lie: W = [(x, min(y, 47.6)) for x, y in W]
    M = v(s, t(W), NIU, 12, bias=.015)
    s.cut(M, t([(52, 25.4), (55.4, 20.6), (59.6, 15), (64.6, 14.4), (68, 18.4), (69.6, 24), (66, 26.6), (60, 24.6), (56, 27)]), NIU[2]); s.cut(M, t([(57, 20.4), (60, 16.2), (64, 15.8), (65.6, 18.6), (61, 19.6), (58.6, 22.4)]), NIU[4]); s.cut(M, t([(60, 16.4), (63.4, 16), (63.6, 17.4), (60.6, 18.2)]), NIU[5])          # 肩峰：颜色深一圈，顶上晒着
    s.cut(M, t([(38, 47+b*.7), (47, 47+b), (57, 46), (64, 46), (58, 50.6), (47, 52), (38, 50)]), NIU[1]); s.cut(M, t([(34, 44.4), (38, 42.6), (39.6, 45.6), (37.6, 48.4)]), NIU[1])          # 肚子底下、腰窝
    s.cut(M, t([(24.4, 26), (27, 24), (30.6, 25.2), (31.6, 28), (28, 28.8), (25.4, 28.4)]), NIU[5]); s.line(M, t([(31.6, 26.4), (33.4, 30.6), (32.6, 36)]), NIU[2])                                                                      # 胯骨支着，后头塌一块
    for q, k in (([(43.6, 32), (42.6, 38-b*.2), (44, 43.6+b*.4)], 2), ([(49, 31.4), (48.4, 37.6), (49.6, 43+b*.4)], 2), ([(53.6, 33), (53.6, 38)], 3), ([(45.4, 33.4), (44.6, 39)], 5), ([(38, 30), (43, 29.6), (49, 29.6)], 6), ([(59, 27), (57, 33), (58.6, 40)], 2), ([(61.6, 28.6), (60, 34)], 5)): s.line(M, t(q), NIU[k])
    s.cut(M, t([(35.6, 35), (39.4, 33.6), (41, 37), (38.4, 40), (35.8, 38.6)]), NIU[3]); L.append(cut(s))
    # 近的两条腿，卧着就叠在身子底下
    if lie:
        s = ly(); x, y = T(29, 40); m = v(s, f'{x-9.6},{y-3} {x-4},{y-8} {x+4},{y-7} {x+9.6},{y-1} {x+11},{y+5.4} {x+4},{y+8} {x-7},{y+8} {x-11},{y+3}', NIU, 8, sh=NIU[1]); s.line(m, f'{x+7.6},{y-1} {x+8.6},{y+4} {x+3},{y+6.6}', NIU[1]); lm(s, f'{x+9},{y+6},3 {x+3},{y+7.8},2.4 {x+15},{y+8.2},1.9', NIU[1:5], 3); hoof(s, x+17.4, 63.4, NIU); L.append(cut(s))
        s = ly(); x, y = T(66, 41); m = lm(s, f'{x-3},{y-3},5.4 {x+1},{y+3.4},4.6 {x+9},{y+5.6},3.4', NIU, 5, sh=NIU[1]); lm(s, f'{x+9},{y+5.8},3 {x+3},{y+7.4},2 {x-3},{y+7.8},1.8', NIU[1:5], 3); hoof(s, x-6, 63.4, NIU); s.line(m, f'{x+6.6},{y+3.6} {x+10},{y+4}', NIU[5]); L.append(cut(s))
    else:
        L.append(leg((28, 34), fh, 1, NIU, NIU[1]))
        if p['kneel']: s = ly(); x, y = T(62, 40); lm(s, f'{x},{y},5.6 {x+4},{y+8},4 {x+6},60.4,3 {x},61.8,2.2 {x-5},62.2,1.8', NIU, 5, sh=NIU[1]); hoof(s, x-8, 63.4, NIU); L.append(cut(s))
        else: L.append(leg((62, 36), ff, 0, NIU, NIU[1]))
    if lie: s = ly(); q = p['tail']; lm(s, f'{T(19, 34)[0]},{T(19, 34)[1]},1.6 {q[1][0]},{q[1][1]},1.4 {q[2][0]},{q[2][1]},1.2', NIU[1:5], 2); lm(s, f'{q[2][0]},{q[2][1]},1.8 {q[3][0]},{q[3][1]},1.2', DUS[:4], 2); L.append(cut(s))
    s = ly(); (head_front if p['front'] else head_side)(s, X, Y, ht, p); L.append(cut(s)); return L
def head_side(s, X, Y, ht, p):
    """X,Y 头顶。长脸，额头平，鼻梁略微鼓，嘴头宽而软；耳朵长，耷拉着；角往上弯出一把琴"""
    r = lambda q: rot(q, ht, X, Y); j = p['jaw']; ln = lambda q: ' '.join('%.2f,%.2f' % (X+a, Y+b) for a, b in q)
    H_ = lambda dx, R: lm(s, f'{X+dx-.4},{Y+.6},1.9 {X+dx-2.8},{Y-3.4},1.8 {X+dx-2.6},{Y-8},1.4 {X+dx+.8},{Y-11.6},.7', R, 2)
    H_(3.4, HRN[:3])
    v(s, r(f'{X+2},{Y+5} {X+9},{Y+6.6+j*.4} {X+15.6},{Y+6.6+j} {X+16.4},{Y+9+j} {X+11},{Y+10.4+j} {X+3},{Y+10}'), MUZ[:4], 2)                                                              # 下巴，嚼的时候横着错
    M = v(s, r(f'{X-4},{Y+1.4} {X-1},{Y-2.2} {X+4},{Y-2} {X+9},{Y-.2} {X+14},{Y+.6} {X+18.4},{Y+2} {X+19},{Y+6} {X+15.6},{Y+8.2} {X+9},{Y+7.6} {X+3},{Y+9.6} {X-3},{Y+8}'), NIU, 6, sh=NIU[1])
    s.cut(M, r(f'{X+13},{Y-1} {X+19.6},{Y} {X+20},{Y+8} {X+14.4},{Y+9} {X+12.6},{Y+4.6}'), MUZ[3]); s.cut(M, r(f'{X+14.6},{Y+.4} {X+18},{Y+1.4} {X+18.6},{Y+3.4} {X+15.4},{Y+3}'), MUZ[4]); n = [int(round(float(k))) for k in r(f'{X+17.2},{Y+3.8}').split(',')]; s.px(n[0]-1, n[1], 'kk', {'k': MUZ[0]}); s.line(M, r(f'{X+18.4},{Y+6.4} {X+14.6},{Y+6.8} {X+12},{Y+6}'), MUZ[0])
    s.cut(M, r(f'{X},{Y-1.8} {X+5},{Y-1.4} {X+12},{Y+.4} {X+11.6},{Y+1.8} {X+4},{Y+.6}'), NIU[5]); s.cut(M, r(f'{X-1},{Y+5.6} {X+3},{Y+4} {X+5.6},{Y+6.4} {X+2.6},{Y+9.4} {X-2},{Y+8}'), NIU[4]); s.line(M, r(f'{X+5},{Y+3} {X+6.4},{Y+5.6} {X+4.4},{Y+8.6}'), NIU[1])
    e = [int(round(float(k))) for k in r(f'{X+5.6},{Y+1.8}').split(',')]; s.px(e[0]-1, e[1]-1, {0: 'bbb/kwk/.k.', 1: '.../kkk', 2: 'bbb/bkk'}[p['shut']], INK_)
    a = p['ear']; q = lambda z: rot(z, 28+a, X-1, Y+2.6); m = v(s, q(f'{X-1},{Y+1.4} {X-6},{Y+1} {X-11},{Y+3.4} {X-12.4},{Y+6} {X-8},{Y+6.6} {X-3},{Y+5}'), NIU[1:6], 2, sh=NIU[1]); s.cut(m, q(f'{X-3},{Y+3} {X-7},{Y+3} {X-10.6},{Y+5} {X-7},{Y+5.4}'), MUZ[2])
    H_(-.6, HRN); v(s, ln([(-3.4, 1.6), (-2.6, -1.6), (.6, -2.6), (3.6, -1.2), (3, 1.4), (.6, 3)]), NIU[2:], 2); s.line(s.a, ln([(-1.4, -.6), (-.4, 2)]), NIU[2])                                                         # 角根一撮卷毛
def head_front(s, X, Y, ht, p):
    """正脸：一把琴似的角，两只耳朵平着耷拉，长脸，嘴头宽"""
    for k, R in ((1, HRN[:4]), (-1, HRN)): lm(s, f'{X+3*k},{Y},2 {X+7*k},{Y-3},1.8 {X+7.4*k},{Y-8},1.4 {X+5*k},{Y-11.6},.7', R, 2)
    for k in (1, -1): m = v(s, f'{X+4*k},{Y+2} {X+9*k},{Y+1.6} {X+14*k},{Y+5} {X+13*k},{Y+7.4} {X+8*k},{Y+6} {X+4*k},{Y+5}', NIU[1:6], 2); s.cut(m, f'{X+7*k},{Y+3.6} {X+12*k},{Y+5} {X+11*k},{Y+6.2} {X+7*k},{Y+5}', MUZ[2])
    M = v(s, f'{X-6},{Y+1} {X-3},{Y-2} {X+3},{Y-2} {X+6},{Y+1} {X+6},{Y+7} {X+4.4},{Y+13} {X+5.6},{Y+17} {X+3},{Y+20.4} {X-3},{Y+20.4} {X-5.6},{Y+17} {X-4.4},{Y+13} {X-6},{Y+7}', NIU, 6, sh=NIU[1])
    s.cut(M, f'{X-2},{Y-.6} {X+2},{Y-.6} {X+1.6},{Y+12} {X-1.6},{Y+12}', NIU[5]); s.cut(M, f'{X-6},{Y+14.6} {X},{Y+13} {X+6},{Y+14.6} {X+6},{Y+21} {X-6},{Y+21}', MUZ[3]); s.cut(M, f'{X-4},{Y+14.8} {X},{Y+13.8} {X+4},{Y+14.8} {X+2},{Y+15.8} {X-2},{Y+15.8}', MUZ[4]); s.line(M, f'{X-3.4},{Y+19} {X},{Y+18.4} {X+3.4},{Y+19}', MUZ[0])
    x, y = int(round(X)), int(round(Y)); s.px(x-4, y+16, 'k......k', {'k': MUZ[0]}); s.px(x-5, y+5, 'bb.....bb/kw.....kw/kk.....kk' if not p['shut'] else '........./kk.....kk', INK_); v(s, f'{X-3},{Y+1} {X-2},{Y-2.8} {X+2},{Y-2.8} {X+3},{Y+1} {X},{Y+4}', NIU[2:], 2)
def bake(L):
    o = np.zeros((68, 100, 4), np.uint8); A = [arr(s.tidy()) for s in L]
    for q in A: o = np.where(q[..., 3:] > 0, q, o)
    m = o[..., 3] > 0; e = o*0
    for q in A: z = tou.lit(q, 1, m); e = np.where(z[..., 3:] > 0, z, e)
    return o, e
TL = lambda *q: tuple(q)
STAND = [ # 0 1 嚼　2 眨眼　3 4 扇耳朵　5～11 甩尾巴　12 收
    {}, dict(jaw=1.2, br=.6), dict(shut=1, br=.4), dict(ear=-26), dict(ear=14),
    dict(tail=((20.4, 31), (14, 36), (12.6, 44), (13, 50))), dict(tail=((20.4, 31), (13, 31), (9, 36), (6.4, 41)), ear=-10), dict(tail=((20.4, 31), (13.4, 25), (8.4, 23), (4, 24)), ear=-20), dict(tail=((20.4, 31), (14.4, 23), (15, 15.6), (19, 10.6)), ear=-20, shut=1),
    dict(tail=((20.4, 31), (17.6, 21.6), (23, 16.4), (29, 18)), shut=1), dict(tail=((20.4, 31), (19.6, 22), (25, 20.4), (31, 24.4)), shut=1, br=.5), dict(tail=((20.4, 31), (14.6, 28), (14, 36), (17, 42)), ear=8), dict(tail=((20.4, 31), (17.6, 38), (19.4, 46), (20.6, 51.6)))]
def step(i):
    f = []
    for x0, ph in ((27, 0), (33, .5), (63, .75), (70, .25)):
        u = (i/12+ph) % 1
        if u < 2/3: f.append((x0+5.6-u*12*1.4, 0))
        else: k = (u-2/3)*3; e = k*k*(3-2*k); f.append((x0-5.6+11.2*e, 4.2*np.sin(np.pi*k)))
    w = np.sin(i/12*4*np.pi); return dict(feet=tuple(f), dy=.5+w*.5, head=(82.4+w*.5, 28+np.sin(i/12*4*np.pi-.9)*1), ht=40, ear=w*7, tail=((20.4, 31), (16.6-w*.6, 38), (17-w*1.6, 46), (17.4-w*2.4, 52)), mud=1)
WALK = [step(i) for i in range(12)]
TF = dict(feet=((37, 0), (40, 0), (58, 0), (63, 0)))
TURN = [dict(front=1, head=(79, 23), ht=0), dict(front=1, sx=.7, head=(70, 23), ht=0), dict(front=1, sx=.42, head=(56, 24), ht=0), dict(front=1, sx=.42, head=(56, 24), ht=0, flip=1), dict(front=1, sx=.7, head=(70, 23), ht=0, flip=1), dict(front=1, head=(79, 23), ht=0, flip=1), dict(flip=1)]
LT_ = ((19, 47), (13, 55), (12, 61), (17, 62.6)); LI = dict(lie=1, dy=15.6, head=(79, 48.4), ht=22, shut=1, tail=LT_, neck=1, ear=-6)
EAT = dict(head=(84, 44), ht=62, neck=-2.4)
DOOR = [ # 0 1 2 卧着喘　3 闻　4 5 晃脑袋　6 抬头　7 抬高　8 屁股撑起来　9 10 前腿跟上　11 站住　12 低头　13 14 15 吃
    LI, {**LI, 'br': .8}, {**LI, 'br': 1.6}, {**LI, 'head': (80.6, 47.4), 'ht': 16, 'jaw': .8, 'shut': 2}, {**LI, 'head': (79.6, 44.4), 'ht': 14, 'ear': -30}, {**LI, 'head': (78.8, 45.4), 'ht': 24, 'ear': 16}, {**LI, 'head': (80, 38), 'ht': 24, 'shut': 0, 'neck': 0}, {**LI, 'head': (80.6, 34), 'ht': 20, 'shut': 0, 'neck': 0, 'ear': -16},
    dict(dy=9, tilt=9, kneel=1, head=(81, 46), ht=26, feet=((24, 0), (33, 0), (62, 0), (70, 0)), tail=((20.4, 31), (15, 36), (13, 43), (14, 48))), dict(dy=5, tilt=11, kneel=1, head=(82, 43), ht=30, tail=((20.4, 31), (15.4, 38), (14.4, 46), (16, 51))), dict(dy=2.4, tilt=5, feet=((25, 0), (33, 0), (66, 3), (70, 0)), head=(82, 34), ht=32), dict(feet=((25, 0), (33, 0), (65, 0), (70, 0)), head=(82.4, 26), ht=34, ear=-14),
    dict(head=(84, 35), ht=48), EAT, {**EAT, 'jaw': 1.4, 'head': (84, 43.4), 'ear': 6}, {**EAT, 'head': (83.6, 42), 'ht': 56, 'jaw': .6, 'ear': -18}]
def cell(p): o = bake(niu(p)); return tuple(np.concatenate([np.zeros_like(q[:, :1]), q[:, :0:-1]], 1) if (p or {}).get('flip') else q for q in o)
def cells(k): return [cell(p) for p in {'站': STAND+WALK+TURN, '卧': DOOR, '走': WALK}[k]]
def check(C):
    bad = 0
    for i, (_, q) in enumerate(C):
        m = q[..., 3] > 0; lab, c = ndi.label(m, np.ones((3, 3))); ys, xs = np.where(m); w = []
        if ys.min() < 1 or xs.min() < 1 or xs.max() > 98: w.append(('碰边', int(ys.min()), int(xs.min()), int(xs.max())))
        if ys.max() != 63: w.append(f'脚底 {ys.max()}')
        if c > 1: w.append(f'断开 {sorted(int(z) for z in ndi.sum(m, lab, range(1, c+1)))[:-1]}')
        if w: print(i, w); bad += 1
    print(len(C), '格，毛病', bad); return bad
if __name__ == '__main__' and sys.argv[1:2] == ['看']:
    C = cells(sys.argv[2]); check(C); k = 5 if len(C) > 16 else 4; o = Image.new('RGB', (k*400, -(-len(C)//k)*272), (206, 156, 128))
    for i, q in enumerate(C): z = Image.fromarray(q[1]).resize((400, 272), 0); o.paste(z, (i % k*400, i//k*272), z)
    o.save(sys.argv[3])
