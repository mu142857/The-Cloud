"""滚叔（推大缸的老伞蜥），咚伯喝面。看：python3 -B gun.py 看 gun 图.png [从第几格 到第几格]；放进画面：gun_place.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tou, yu, liu; from tou import *
from liu import feetcut, rot_, OLD
ly = lambda: S(80, 68)
# ═════ 滚叔：推大缸的，一头老伞蜥。脖子上那圈皮平时耷拉着像条旧披肩；一咳就啪地撑开，里头是亮橙的，老远看得见。赶鹅也靠它
LIZ = ramp(62, .038, [.27, .35, .43, .51, .60, .69, .78], 22); LIB = ramp(80, .034, [.55, .65, .75, .84, .91], 8); FRO = ramp(48, .050, [.28, .36, .45, .54, .63], 20)
FRI = ramp(44, .135, [.44, .54, .64, .74, .83], 26); FRC = ramp(86, .080, [.72, .82, .90], 6); VES = ramp(128, .042, [.28, .36, .44, .52, .60, .68], -22); PAD = ramp(56, .046, [.30, .39, .48, .57], 16); TRO = ramp(76, .034, [.44, .54, .64, .74, .82, .89], 14); CLO = ramp(78, .030, [.52, .63, .74, .84, .91], 10); MTH = ('#4c1a1c', '#b85a50')
G0 = dict(hip=(32, 49), sh=(37, 34), head=(43, 23), t=6, fr=0, shut=0, mouth=0, near=((33, 44), (41, 45)), far=((44, 42), (46, 45)), feet=((31, 0), (41, 0)), tail=0, br=0, cloth=None, brow=0, puff=0, prop=0, knee=0)
def bez(P, n=40):
    t = np.linspace(0, len(P)-1, n); P = np.array(P, float); i = np.minimum(t.astype(int), len(P)-2); return P[i]+(P[i+1]-P[i])*(t-i)[:, None]
def gun(p=None):
    """hip、sh = 胯、肩；near、far = (肘, 手)；feet = 近、远两只脚 (x, 抬多高)；fr 颈圈撑开几成（0～1.1）；cloth 手里的布抖到哪；puff 喉咙鼓多大"""
    p = {**G0, **(p or {})}; L = []; hx, hy = p['hip']; sx, sy = p['sh']; X, Y = p['head']; f = p['fr']; k = p['tail']; u = np.array([sx-hx, sy-hy], float); ln = np.hypot(*u); u /= ln; n = np.array([-u[1], u[0]])          # n 朝前
    at = lambda t, o: (hx+(sx-hx)*t+n[0]*o, hy+(sy-hy)*t+n[1]*o); P = lambda *q: ' '.join('%.2f,%.2f' % at(*z) for z in q)
    r = lambda z: rot(z, p['t'], X, Y)
    # 尾巴：粗，拖在身后，尖上往上一挑
    s = ly(); z = min(1, (hx-1.6)/28.4); up = p['prop']; m = lm(s, f'{hx-2},{hy+1},5 {hx-9*z},{hy+6-up*.4},4.2 {hx-17*z},{60.4-k*.3-up},3 {hx-24*z},{60.6-k-up*1.7},2 {hx-28.4*z},{57.4-k*2-up*2},1', LIZ, 5)
    for a in (8, 12, 16, 20): s.line(m, f'{hx-a},{hy+4+a*.12} {hx-a-1.4},{hy+9+a*.16}', LIZ[1])
    L.append(feetcut(s))
    def leg(ft, R, near):
        s = ly(); fx, up = ft; ax, ay = hx+(0 if near else 2.6), hy+2; kn = p['knee']; he = kn*np.clip((ax-fx-1)/6, 0, 1)*2.6; fy = 61.2-up; fx0 = fx; fx -= he*.5; fy -= he; d = np.array([fx-ax, fy-ay]); g = max(17.6-np.hypot(*d), 0)*.55+1.6; q = np.array([d[1], -d[0]])/max(np.hypot(*d), 1)*g; kx, ky = ax+d[0]*.5+q[0], ay+d[1]*.5+q[1]
        if kn: kx, ky = (ax+fx)/2+np.clip(5.6+.35*(fx-ax), 2.2, 5.6), (ay+fy)/2-1.2+max(0, ax-fx)*.12            # 使劲蹬地的时候膝盖在前头，不许往地里折
        flesh(s, ((ax, ay, 5), ((ax+kx)/2+.4, (ay+ky)/2, 4.8), (kx, ky, 3.7-kn*.5), ((kx+fx)/2-.6-kn*.5, (ky+fy)/2, 2.7-kn*.3), (fx-.6, fy-1, 2.2-kn*.4)), R, 5, sh=R[0], inner=200 if near else None, limb=0)
        w = np.array([kx-ax, ky-ay]); T_ = TRO if near else TRO[:4]; bx, by = kx+(fx-kx)*(.42-kn*.12), ky+(fy-ky)*(.42-kn*.12)
        m = lm(s, f'{ax-.6},{ay-1.6},{5.6-kn*.4} {(ax+kx)/2-.4},{(ay+ky)/2+.6-kn*.6},{5.7-kn*1.1} {kx-.6-kn*.4},{ky+.6},{4.8-kn*1.1} {bx-.8-kn*.4},{by+.4},{3.9-kn*.7}', T_, 5, sh=T_[0]); s.line(m, f'{ax+1.4},{ay+1} {kx+.6},{ky-1.4} {kx+2},{ky+1.6}', T_[-1]); s.line(m, f'{ax-2.6},{ay+2.4} {kx-2.4},{ky+.4} {bx-1.6},{by-1}', T_[1]); s.line(m, f'{kx-.4},{ky-.4} {bx+.6},{by-.4}', T_[1]); lm(s, f'{bx-3},{by+2.6},.9 {bx+1.6},{by+2.8},.9', PAD[:3] if near else PAD[:2], 1)
        fx = fx0; fy = 61.2-up; he > .4 and lm(s, f'{fx-he*.5-.8},{fy-he-.6},1.9 {fx},{fy+.2},1.6', R, 2); t = min(up*3, 24); q2 = lambda z: rot(z, t, fx, fy)
        for o, l in ((-.6, 5.4), (.5, 7.4), (1.4, 5.6)): lm(s, rot_(f'{fx-1.6},{fy+.2},1.8 {fx+l*.5},{fy+.6+o*.3},1.3 {fx+l},{fy+1.5},.8', q2), R[1:] if o < 1 else R, 1)
        s.line(s.a, q2(f'{fx+1},{fy+1.6} {fx+5},{fy+1.9}'), R[0]); return feetcut(s)
    def arm(a, e, h, R, near):
        s = ly(); w = np.array(h, float)-np.array(e, float); w /= max(np.hypot(*w), .1); q = np.array([-w[1], w[0]])
        flesh(s, ((*a, 3.2), ((a[0]+e[0])/2, (a[1]+e[1])/2, 3), (*e, 2.7), ((e[0]+h[0])/2, (e[1]+h[1])/2, 2.5), (*h, 1.8)), R, 4, sh=R[0], inner=np.degrees(np.arctan2((a[1]+h[1])/2-e[1], (a[0]+h[0])/2-e[0])) if near else None, limb=0)
        for o, l in ((-1.7, 2.8), (0, 3.6), (1.7, 2.8)): lm(s, f'{h[0]+q[0]*o*.5},{h[1]+q[1]*o*.5},1.3 {h[0]+w[0]*l+q[0]*o},{h[1]+w[1]*l+q[1]*o},.9', R[2:] if near else R[1:], 1)
        c = np.array(h)-w*2.4; s.cut(s.a.copy(), f'{c[0]+q[0]*4-w[0]},{c[1]+q[1]*4-w[1]} {c[0]-q[0]*4-w[0]},{c[1]-q[1]*4-w[1]} {c[0]-q[0]*4+w[0]},{c[1]-q[1]*4+w[1]} {c[0]+q[0]*4+w[0]},{c[1]+q[1]*4+w[1]}', CLO[1 if near else 0]); return s
    L.append(leg(p['feet'][1], LIZ[:5], 0)); far = arm(at(.9, 2.4), *p['far'], LIZ[:5], 0); L.append(far)
    # 身子：胸厚，肚子软，背有点驼；没袖的旧坎肩，腰里一道布
    s = ly(); b = p['br']; g = p['puff']
    M = v(s, P((-.18, -5.4), (.2, -6.6), (.62, -7.4), (.98, -5.4), (1.16, -.6), (1.04, 4.2), (.7, 6.4+b*.5), (.34, 7.6+b), (0, 6.6+b*.6), (-.24, 2.6), (-.28, -2)), LIZ, 8)
    s.cut(M, P((.98, 1.4), (1.06, 5), (.7, 8), (.3, 9), (-.1, 8), (.1, 3.6), (.5, 3)), LIB[1]); s.cut(M, P((.9, 3), (.68, 7), (.34, 8.4), (.1, 7.4), (.36, 5), (.66, 4.4)), LIB[2])
    for t in (.16, .36, .56): s.line(M, P((t, 3.6), (t-.03, 7.4+b)), LIB[0])
    K_ = v(s, P((-.1, -6), (.24, -7.2), (.62, -8), (1.0, -6), (1.14, -1), (.98, 2), (.56, 2.4), (.2, 3), (-.08, 3.2), (-.12, -1)), VES, 6, sh=LIZ[0]); s.line(K_, P((.96, 1), (.5, 1.4), (.02, 2)), VES[4]); s.line(K_, P((.7, -4), (.42, -3), (.1, -3.6)), VES[1]); s.line(K_, P((.6, -1), (.3, -.4), (.06, -.8)), VES[1]); s.cut(K_, P((.3, -6), (.52, -6.2), (.5, -3.4), (.28, -3.2)), PAD[2]); s.line(K_, P((.3, -5.8), (.5, -6)), PAD[0])
    m = v(s, P((-.02, -6.6), (.14, -7), (.1, 0), (.14, 8.2+b), (0, 7.8+b), (-.08, 0)), PAD, 2); s.line(m, P((-.02, -5), (-.03, 1), (.02, 7)), PAD[0]); lm(s, ' '.join('%.2f,%.2f,%s' % (*at(*q), w) for q, w in (((.02, -4), 1.4), ((-.14, -5.4), 1.3), ((-.34, -4.6), .9))), PAD, 1); L.append(feetcut(s))
    L.append(leg(p['feet'][0], LIZ, 1))
    # 颈圈在头后头：收着是披肩，撑开是一面扇子，边上一个一个小尖
    s = ly(); cx, cy = X-3.4, Y+3.6
    R0 = np.array([(-52, 5.4, 17), (-80, 6, 20.4), (-107, 7, 21.6), (-134, 8.4, 21.4), (-162, 10.4, 20.8), (170, 13, 20.6), (142, 14.4, 20.4), (114, 13.4, 20), (87, 11, 18.6), (62, 7.6, 16)]); T = []
    e = min(f, 1.15)
    for i, (a, r0, r1) in enumerate(R0):
        a = a+p['t']*.6+(a*0+(8 if i % 2 else -6)*(1-min(e, 1))); d = r0+(r1-r0)*e; T.append((cx+np.cos(np.radians(a))*d*(.86+.06*min(e, 1)), cy+np.sin(np.radians(a))*d)); 
        if i < 9: a2 = (R0[i][0]+((R0[i+1][0]-R0[i][0]+180) % 360-180)/2)+p['t']*.6; d2 = (r0+R0[i+1][1])/2*(1-e)+(r1+R0[i+1][2])/2*e-1.7; T.append((cx+np.cos(np.radians(a2))*d2*.9, cy+np.sin(np.radians(a2))*d2))
    pts = ' '.join('%.2f,%.2f' % q for q in T)+f' {cx+3},{cy+3} {cx+3},{cy-3}'
    if e > .3:
        m = v(s, pts, FRI, 7); I_ = ' '.join('%.2f,%.2f' % (cx+(x-cx)*.62, cy+(y-cy)*.62) for x, y in T)+f' {cx+3},{cy}'; s.cut(m, I_, FRI[4]); J_ = ' '.join('%.2f,%.2f' % (cx+(x-cx)*.4, cy+(y-cy)*.4) for x, y in T)+f' {cx+3},{cy}'; s.cut(m, J_, FRC[1])
        for x, y in T[::2]: s.line(m, f'{cx+(x-cx)*.3},{cy+(y-cy)*.3} {cx+(x-cx)*.66},{cy+(y-cy)*.62} {x},{y}', FRI[1])
        q = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); s.rgb[q] = hexc(FRI[0])[:3]
    else:
        m = v(s, pts, FRO, 5)
        for j, (x, y) in enumerate(T[4:18:2]): s.line(m, f'{cx+(x-cx)*.35},{cy+(y-cy)*.35} {cx+(x-cx)*.74},{cy+(y-cy)*.7} {x},{y}', FRO[1 if j % 2 else 3])
        s.line(m, ' '.join('%.2f,%.2f' % (cx+(x-cx)*.94, cy+(y-cy)*.93) for x, y in T[8:17]), FRI[1])
    fr = feetcut(s)
    na = arm(at(.86, -1.6), *p['near'], LIZ, 1); low = p['near'][1][1] > Y+13
    if low: L.append(na)
    neck = len(L); s = ly(); lm(s, f'{at(1, 0)[0]},{at(1, 0)[1]},5.8 {(at(1, 0)[0]+X)/2-1},{(at(1, 0)[1]+Y)/2+2},5.2 {X-2},{Y+3},5', LIZ, 4)
    if g: v(s, f'{X-1},{Y+4} {X+5},{Y+5} {X+5+g},{Y+8+g} {X+2+g*.4},{Y+11+g} {X-3},{Y+10}', LIB, 3)
    L.append(s); L.append(fr) if e <= .3 else L.append(fr)
    if g and e > .3: t_ = ly(); v(t_, f'{X-1},{Y+4} {X+5},{Y+5} {X+5+g},{Y+8+g} {X+2+g*.4},{Y+11+g} {X-3},{Y+10}', LIB, 3); L.append(t_)
    # 头：短脸，方下巴，眉骨压着眼睛，嘴边几道老褶
    h = ly(); o = p['mouth']
    J = v(h, r(f'{X-5},{Y+2} {X+2},{Y+2.4} {X+11.4},{Y+2} {X+11.8},{Y+4+o*.9} {X+8.6},{Y+6.6+o} {X+2},{Y+7.4+o*.7} {X-4},{Y+6.6}'), LIB, 3); h.line(J, r(f'{X-2},{Y+6} {X+3},{Y+6.6+o*.6} {X+8},{Y+5.8+o*.8}'), LIB[1])
    if o: h.fill(h.blob(r(f'{X+1},{Y+1.8} {X+11},{Y+1.4} {X+10.6},{Y+2.8+o*.8} {X+6},{Y+4.4+o*.8} {X+2},{Y+3.6+o*.4}')), MTH[0]); h.cut(h.a.copy(), r(f'{X+3},{Y+3+o*.5} {X+8},{Y+2.6+o*.6} {X+8.6},{Y+3.8+o*.7} {X+4},{Y+4.4+o*.6}'), MTH[1])
    M = v(h, r(f'{X-6.4},{Y+3} {X-6.6},{Y-2} {X-3.6},{Y-5.8} {X+1.6},{Y-6.8} {X+5.6},{Y-5.2} {X+9.4},{Y-2.6} {X+12.6},{Y-.6} {X+12.8},{Y+1.6} {X+11},{Y+2.6} {X+4},{Y+2.8} {X},{Y+4} {X-3},{Y+5}'), LIZ, 6, bias=.05)
    h.cut(M, r(f'{X+3},{Y+.8} {X+8},{Y} {X+12.8},{Y+.6} {X+12},{Y+3} {X+4},{Y+3.2}'), LIB[1]); h.line(h.a, r(f'{X+12},{Y+2.2} {X+7},{Y+2.8} {X+2},{Y+2.6} {X-1.4},{Y+3.8}'), LIZ[0]); h.cut(M, r(f'{X-5.4},{Y-1.4} {X-2.4},{Y-2} {X-1.6},{Y+1.6} {X-4.4},{Y+2.4}'), LIZ[2]); h.line(M, r(f'{X-1.4},{Y+.6} {X-.4},{Y+2}'), LIZ[1])
    h.line(M, r(f'{X-4},{Y-5} {X-.4},{Y-6.2} {X+3},{Y-5.8}'), LIZ[6]); c = [int(round(float(i))) for i in r(f'{X+11},{Y-.4}').split(',')]; h.px(c[0], c[1], 'k', {'k': LIZ[0]})
    c = [int(round(float(i))) for i in r(f'{X+4},{Y-1.8}').split(',')]
    h.px(c[0]-1, c[1]-1, {0: 'yyy/ykw/.yy', 1: '.../kkk/...', 2: 'yyyy/ykwy/ykky/.yy.'}[p['shut']], {'y': '#e2b45c', 'k': '#170f0c', 'w': '#fff0c8'}); w = p['brow']; h.line(h.a, r(f'{X+.6},{Y-3.6-w} {X+4},{Y-4-w} {X+7.4},{Y-2.2-w*.3}'), LIZ[5]); L.append(h)
    if p['cloth']:
        a, wv, *K = p['cloth']; K = K[0] if K else 1; x, y = p['near'][1]; s = ly(); q2 = lambda z: rot(' '.join('%.2f,%.2f' % (x+float(i.split(',')[0])*K, y+float(i.split(',')[1])*K) for i in z.split()), a, x, y)
        m = v(s, q2(f'0,-1.4 4,{-3.4+wv} 9,{-3-wv} 14,{-4.4+wv*1.4} 15.4,{-1+wv} 13.4,{2+wv*1.2} 15,{5+wv} 9.4,{5-wv*.8} 4,{4.4+wv*.6} 0,1.8'), CLO, 4); s.line(m, q2(f'1,0 6,{.6-wv*.5} 12,{wv}'), CLO[1]); s.line(m, q2(f'2,2 7,{3-wv*.6} 12.6,{3.4+wv}'), CLO[1]); s.line(m, q2(f'12,{-3+wv} 12.6,{3+wv}'), FRI[1]); L.append(s)
    if not low: L.append(na)
    return L
# 推：身子压在两只手上，八格一圈，一格往前 5 像素
def push(i):
    a, b = gait(i, 8, 5, 26, 4.4), gait(i+4, 8, 5, 27.4, 4.4); d = (0, .8, .4, -.3)[i % 4]
    return dict(hip=(25.6, 50+d), sh=(35.4, 40+d*.7), head=(40.6+(.6 if i % 4 == 1 else 0), 29.6+d), t=18, near=((35, 49.4+d), (42.4, 41.6)), far=((43, 47), (44, 36)), feet=(a, b), tail=(0, 1, 2, 2, 1, 0, -.6, -.6)[i], shut=1 if i in (1, 5) else 0, brow=-.4, off=1, knee=1)
# 往回拖：脸还朝着缸，屁股坐下去往后仰，两只手扒着缸沿，倒着走，一格往后 5 像素；一圈里拽两把，每把先攒劲再一挣
def pull(i):
    a, b = gait((8-i) % 8, 8, 5, 34.4, 4.2), gait((12-i) % 8, 8, 5, 36, 4.2); w = (0, .5, 1, .6, 0, .5, 1, .6)[i]; j = (.6, 0, -1, -.2)[i % 4]
    return dict(hip=(28-w*.6, 50+j*.6), sh=(25.6-w*1.6, 37.6+w*.8+j*.5), head=(28.4-w*2.2, 26.4+w*1.2+j*.4), t=-8-w*7, near=((33.4-w*1.2, 48.4+w*.4), (42.6, 43)), far=((35-w*.8, 41-w*.6), (44, 37.4)), feet=(a, b), tail=(2, 3, 4, 3, 2, 3, 4, 3)[i], shut=1 if w == 1 else 0, brow=-.6, mouth=1.6*(w == 1), br=w, off=1, knee=1)
# 咳：身子往后一收，整个人往前一冲，颈圈跟着弹开；连着两声，后一声大
_CO = dict(near=((38, 46), (46.6, 38)), far=((44, 43), (47, 41)), shut=1)
CO = lambda f, m, dx=0, **q: {**_CO, **dict(fr=f, mouth=m, head=(46+dx, 27+dx*.5), sh=(39+dx*.5, 36), hip=(31, 49.6), t=16+dx, tail=2+dx*.4), **q}
# 赶鹅：手撑着缸，身子探出去，颈圈全撑开，抖布
_SH = dict(hip=(33.4, 50.4), sh=(45, 39), feet=((29, 0), (41, 0)), far=((52, 37), (45.4, 45)), prop=5)
SH_ = lambda c, w, m, y=0, **q: {**_SH, **dict(head=(55+y*.5, 29+y*.4), t=10+y, fr=1.05, mouth=m, near=((50, 50-y), (59.6, 47.6-y*2)), cloth=(c, w), shut=2, tail=y), **q}
GUN = [ # 0～2 站着喘　3 4 捶腰　5～12 推　13 一缩　14 15 咳　16 收一半　17 18 又一声　19 20 合下来　21 擦擦嘴　22 23 探出去　24～27 抖布　28 缩回来
    {}, dict(br=1, head=(43, 22.6), sh=(37, 33.6)), dict(shut=1, br=.6), dict(near=((24.6, 42), (27, 48.6)), head=(42, 21.8), t=-10, shut=1, br=1.4, sh=(37.4, 33.4), tail=1), dict(near=((23.6, 43), (27.4, 47)), head=(41.6, 21.4), t=-14, shut=1, mouth=1.4, br=1.8, sh=(37.8, 33.2), tail=1.6)] + [push(i) for i in range(8)] + [
    dict(near=((38, 47), (46, 40)), head=(41, 23.6), sh=(35.6, 34.4), t=-6, puff=2.4, shut=2, fr=.12, br=1.4), CO(.8, 4), CO(1, 3, 1), CO(.55, 1, -1), CO(1.12, 5, 2), CO(1.08, 3.4, 2.4), CO(.7, 1, 0), CO(.4, 0, -1.6, shut=0), dict(near=((44.6, 42), (52, 31.4)), shut=1, t=8, head=(43, 24), fr=.1, br=.4),
    dict(_SH, hip=(32.6, 49.6), sh=(41, 36), head=(48, 25.6), t=6, fr=.5, mouth=1, near=((44, 48), (52, 47)), cloth=(40, 0), shut=2, prop=2), SH_(-30, -2, 3, 1), SH_(-24, -1.6, 4, 1.4), SH_(14, 1.8, 5, -.6), SH_(36, 1, 3, -1), SH_(-4, -2.4, 4, .4), dict(_SH, hip=(32.6, 49.6), sh=(41, 36), head=(48, 25.6), t=8, fr=.45, near=((44, 48), (51, 46)), cloth=(64, 0, .8), prop=2)] + [pull(i) for i in range(8)]          # 29～36 往回拖
tou.WHO3['gun'] = (gun, GUN)
IDLE = [0]*4+[1]*4+[0]*2+[2]+[0]*3+[1]*4+[0]*2+[3, 3, 4, 3, 4, 3, 3]+[2]+[0]*2
tou.NAME['gun'] = ('sand_gunshu', '滚叔：推大缸的老伞蜥，走一段歇一段，咳得老远都听得见。不抓人', {
    'idle': dict(frames=IDLE, loop=True, note='站着喘，捶两下腰'), 'push': dict(frames=list(range(5, 13)), loop=True, note='推着缸走，一格 5 像素。手在脚往前 7 格'),
    'pull': dict(frames=list(range(36, 28, -1)), loop=True, note='往回拖：脸朝着缸，往后仰着倒着走，一格往后 5 像素。次序是反着写的，照 push 那样按缸的位置倒着取就对。手在脚往前 7～9 格，和 push 一样'),
    'cough': dict(frames=[13, 14, 15, 15, 16, 17, 18, 18, 19, 20, 20, 21, 21, 0], loop=False, note='咳两声，1.4 秒。第 1 格起颈圈撑开，第 5 格再撑一次'),
    'shoo': dict(frames=[22, 23]+[24, 25, 26, 27]*6+[24, 28, 28, 0], loop=False, note='探出去抖布赶鹅，3 秒：头 0.2 秒探到头，2.7 秒缩回来')}); tou.ONLY.add('gun')
if __name__ == '__main__' and sys.argv[1:2] == ['看']: n = sys.argv[2]; tou.check(n); tou.look(n, sys.argv[3], cols=int(sys.argv[4]) if len(sys.argv) > 4 else 8)
