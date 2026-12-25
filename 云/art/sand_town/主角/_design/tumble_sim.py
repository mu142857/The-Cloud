"""被吹落地：屁股着地、往背后仰过去、弹回来坐住、帽子歪着、伸手扶正、站起来。十四格，0.1 秒一格。朝右，身子往左边（背后）滚。
tumble(i) 返回一整张 150×184，脚底在 (92,100)，和 ride_sim.py 同一块画布。躺着的那几格光重新打过，不是把站着的图转过来。
python3 -B tumble_sim.py 出图路径"""
import sys, math
import numpy as np
import hero_sim as S, climb_sim as M
from caught_sim import skirt, tube, bez, glove, PRESS, clean, blank, lerp, rnd, G
from ride_sim import pad, over, put, leg, spiral, torso, OX, OY, H, W
HAT = [(38,36,55),(53,51,73),(74,71,92),(100,96,111),(149,138,144)]; RED = [(58,24,40),(94,36,52),(134,56,62)]; SK = [(74,34,52),(107,47,60),(140,64,64),(169,85,63),(194,109,75)]
F = 99
hm = np.zeros((72, 80), bool); hm[:19] = S.HATS[0]
def dome(face):
    """帽子歪开以后露出来的后脑勺：圆的，光头"""
    ys, xs = np.mgrid[:72, :80]; u, v = (xs+.5-37.5)/11.8, (ys+.5-18.5)/10.; m = (u*u+v*v < 1) & (ys < 20); o = blank(); lv = np.clip(np.floor(2.9-1.3*u-1.0*v+.3*np.sin(xs*.9+ys*1.7)), 1, 4).astype(int); o[m, :3] = np.array(SK)[lv[m]]; o[m, 3] = 255; k = face[..., 3] > 127; o[k] = face[k]; return o
def parts():
    h = M.HEADS[0]; hat = h.copy(); hat[~hm] = 0; face = h.copy(); face[hm] = 0; c = S.SHEET[:, :80]; m = (c[..., 3] > 127) & (c[..., 1] > c[..., 0]); m[:26] = m[33:] = False; col = blank(); col[m] = c[m]; return hat, dome(face), col
def shut(f):
    """眼睛眯紧：两道往上拱的弯"""
    f = f.copy(); a = f[..., :3].astype(int); eye = (f[..., 3] > 127) & (((a[..., 0] > 200) & (a[..., 1] > 140)) | (a.sum(-1) < 90)); eye[:, 50:] = False; ys, xs = np.nonzero(eye)
    if not len(ys): return f
    f[eye, :3] = SK[3]; y = int(ys.max())-1; mid = (xs.min()+xs.max())/2
    for part in (xs[xs < mid], xs[xs >= mid]):
        cx = int(round(part.mean()))
        for d, up_ in ((-3, 0), (-2, 1), (-1, 2), (0, 2), (1, 2), (2, 1), (3, 0)):
            if f[y-up_, cx+d, 3]: f[y-up_, cx+d, :3] = SK[0]
    return f
def tilt(q, k, dx, dy, cx=38):
    """整顶歪过去：一列一列错开，横的地方还是横的"""
    o = blank()
    for x in range(80):
        n = x+dx
        if 0 <= n < 80:
            s = rnd((x-cx)*k)+dy
            for y in range(72):
                if q[y, x, 3] > 127 and 0 <= y+s < 72: o[y+s, n] = q[y, x]
            on = np.nonzero(o[:, n, 3])[0]
            for y in range(on[0], on[-1]) if len(on) else (): o[y, n] = o[y, n] if o[y, n, 3] else o[y-1, n]      # 帽箍底下别漏缝
    return o
def lay(o, q): m = q[..., 3] > 127; o[m] = q[m]
def up(cell, sl, y0=44, sq=()):
    """上半身往背后靠：越往上错得越多；sq = 叠掉哪几行（坐实了压短）"""
    o = blank(); keep = [y for y in range(72) if y not in sq]
    for n, y in enumerate(keep): s = rnd(-max(y0-y, 0)*sl); t = n+72-len(keep); z = np.roll(cell[y], s, 0); m = z[:, 3] > 127; o[t, m] = z[m]
    return o
def level(cell, sl, y0=44):
    """脑袋跟着身子往后，整个平移，脸不推斜"""
    return np.roll(cell, rnd(-max(y0-27, 0)*sl), 1)
def upright(sl=0., sink=10, dx=0, hat=(.0, 0, 0), eyes=True, near=None, far=None, spread=.5, sq=(), front=False, head=0):
    """坐着、蹲着、站着。near、far = (肘, 手, 手势)，格子里的坐标，身子歪了自己跟着错"""
    h, f, c = parts(); o = blank(); sh = lambda y: -max(44-y, 0)*sl; f = f if eyes else shut(f); h = tilt(np.roll(h, 8, 0), *hat) if hat else blank()      # hat=None 光着头。 帽子往下挪八行再歪，歪上去的那边不会被格子边切掉，最后挪回来
    b = blank(); skirt(b, spread, .6, top=43, L=11); lay(b, torso())
    def arm(p, a, cols, r, dim, fl):
        el, e, g = p; tube(o, bez((a[0]+sh(a[1]), a[1]), ((a[0]+sh(a[1])+el[0])/2, (a[1]+el[1])/2+2), el, e), r, 2.3, cols); glove(o, g, rnd(e[0])-3, rnd(e[1])-3, dim, fl)
    if far and not front: arm(far, (46.5, 37.5), M.FAR_, 2.7, 1, False)
    lay(o, up(b, sl)); lay(o, np.roll(level(f, sl), head, 1)); h = np.roll(level(h, sl), head, 1); body, o = clean(o), blank(); lay(o, up(c, sl))
    if far and front: arm(far, (47.5, 37.5), M.FAR_, 2.7, 1, True)
    if near: arm(near, (33.5, 38.), M.NEAR, 2.9, 0, True)
    at = lambda z, d: np.roll(put(z), (d, dx), (0, 1)); return over(at(body, sink), at(h, sink-8), at(o, sink))
def relight(o, m, ramp, lo, hi, lift=0.):
    """这一块按上头亮、底下暗重新打光，原来的褶子留一点"""
    ys, xs = np.nonzero(m); t, d = ys.min(), max(ys.max()-ys.min(), 1); old = o[m][:, :3].astype(int).sum(-1); old = (old-old.mean())/(old.std()+1e-6)
    v = hi-(hi-lo)*((ys-t)/d)-.35*((xs-xs.min())/max(xs.max()-xs.min(), 1))+.45*old+lift; o[ys, xs, :3] = np.array(ramp)[np.clip(np.floor(v+.5), 0, len(ramp)-1).astype(int)]
def lying(x, y, hat=(0, 0), arms=0):
    """躺着，头朝左、脸朝上，下巴收着。(x, y) = 屁股在画布哪儿。hat = 帽子离开脑袋几格"""
    h, f, c = parts(); f = shut(f); t = torso(); sk = blank(); skirt(sk, .25, .4, top=43, L=8); lay(sk, t); o = pad()
    keep = [r for r in range(26, 56) if r not in (35, 38, 41, 45, 49)]      # 蜷着，身子短
    def turn(cell, rows, ox, oy, skip=()):
        q = pad()
        for n, r in enumerate(rows):
            for k in range(80):
                if cell[r, k, 3] > 127 and k not in skip:
                    X, Y = ox+n, oy-k
                    if 0 <= X < W and 0 <= Y < H: q[Y, X] = cell[r, k]
        return q
    x0 = x-len(keep); b = turn(sk, keep, x0, F+y+28); m = b[..., 3] > 127; relight(b, m, G, .6, 4.4)
    a = turn(f, range(9, 28), x0-15, F+y+23, range(50, 80)); m = a[..., 3] > 127; dark = m & (a[..., :3].astype(int).sum(-1) == sum(SK[0])); relight(a, m, SK, .8, 3.8); a[dark, :3] = SK[0]
    h = tilt(h, 0, 0, 0); k = turn(h, range(19), x0-24+hat[0], F+y+21+hat[1]); m = k[..., 3] > 127; r = k[..., 0].astype(int) > k[..., 2].astype(int)+12; relight(k, m & ~r, HAT, .3, 3.3); relight(k, m & r, RED, .2, 1.8)
    e = turn(c, range(26, 33), x0-2, F+y+27); m = e[..., 3] > 127
    if m.any(): relight(e, m, G, 1.2, 4.6)
    q = blank(); s = (x0+7-OX, F+y-13-OY)      # 近处那只胳膊甩着
    ends = [((s[0]+1, s[1]-9), (s[0]-7, s[1]-15)), ((s[0]-5, s[1]-7), (s[0]-15, s[1]-9))][arms]; tube(q, bez(s, (s[0]+1, s[1]-5), *ends), 2.9, 2.3, M.NEAR); glove(q, M.OPEN, rnd(ends[1][0])-3, rnd(ends[1][1])-4, 0, True)
    over(o, b, a, k, e, put(q)); return o
def legs(o, L, far):
    for p in L: leg(o, p, far, 4.2, 1.2)
# 坐着时六条怎么摊：前头两长一短、背后两条撑着
def seat(x, y, ph=0., k=0.):
    """k：0 坐着摊开 ～ 1 踩实站着。返回 远三条、近三条"""
    g = lambda *a: [(px, min(py, F)) for px, py in a]; w = 1.2*math.sin(ph)
    far = [g((x-5, y), (x-15, y-4), (x-24, F-3), (x-31, F-1), (x-36, F-3)), g((x+3, y), (x+12, y-9), (x+20, y-1), (x+25, F-1), (x+32, F), (x+36, F-4+w)), g((x+6, y), (x+17, y-6), (x+28, F-4), (x+37, F), (x+43, F-3-w), (x+42, F-7-w))]
    near = [g((x-4, y+1), (x-12, y), (x-19, F-1), (x-26, F), (x-30, F-4+w), (x-27, F-6+w)), g((x-2, y-1), (x+1, y-3), (x+7, F-4), (x+13, F), (x+19, F-1), (x+20, F-5-w), (x+17, F-6-w)), g((x+6, y+1), (x+14, y-5), (x+22, F-5), (x+30, F), (x+36, F-1), (x+38, F-5+w))]
    if k <= 0: return far, near
    y1 = y; st = [-8, 0, 8, -6, 2, 9]; at = [-17, -4, 12, -12, 5, 19]; out = []
    from ride_sim import _same
    for i, p in enumerate(far+near):
        s = 1 if at[i] > 0 else -1; q = [(x+st[i], y1), (x+at[i]*1.05, lerp(y1, F, .3)), (x+at[i]*1.15, lerp(y1, F, .7)), (x+at[i]+s*2, F-1), (x+at[i]+s*7, F)]; a = _same(p)*(1-k)+_same(q)*k; a[:, 1] = np.minimum(a[:, 1], F); out.append(a)
    return out[:3], out[3:]
def flung(x, y, a, ph):
    """躺着时六条甩在上头。a = 从屁股往哪边去：0 朝右平伸，90 朝天，130 甩过头顶"""
    out = []
    for i in range(6):
        th = math.radians(a+[38, 6, -30, 24, -10, -44][i]*(1 if a > 50 else .5)); L = [27, 38, 30, 33, 40, 27][i]; way = -1 if a > 50 else 1; p = [(x+[-4, 0, 4, -5, 1, 5][i], y)]
        for j in range(7): s_ = th+math.radians(way*(-20+[10, 13, 9, 15, 11, 8][i]*j)+13*math.sin(ph*2+i*1.9+j)); p.append((p[-1][0]+math.cos(s_)*L/7, min(p[-1][1]-math.sin(s_)*L/7, F)))
        out.append(p)
    return out[:3], out[3:]
def fallen(hx, hy, th, neck=0, wide=True, hat=(0, 0, 10), near=None, far=None):
    """往后仰着的上半身，按仰着的角度重新画的，不是推斜的。(hx, hy) 屁股在画布哪儿，th 身子仰几度，neck 头比身子再多仰几度；
    wide 眼睛睁圆，不然眯成弯的；hat = 帽子离开头顶 (往前, 往上, 再歪几度)；near、far = (肘, 手, 手势)，画布坐标"""
    o = pad(); Y, X = np.mgrid[:H, :W]; X, Y = X+.5, Y+.5
    def axes(x, y, d): s, c = math.sin(math.radians(d)), math.cos(math.radians(d)); dx, dy = X-x, Y-y; return dx*c-dy*s, -dx*s-dy*c, lambda a, b: (x+a*c-b*s, y-a*s-b*c)
    def paint(m, lv, cols): o[m, :3] = np.array(cols)[np.clip(np.floor(lv), 0, len(cols)-1).astype(int)][m]; o[m, 3] = 255
    lit = lambda nx, ny, d: (lambda s, c: -.62*(nx*c-ny*s)+.70*(nx*s+ny*c))(math.sin(math.radians(d)), math.cos(math.radians(d)))      # nx 往前、ny 往头顶，光从左上来
    A, B, at = axes(hx, hy, th); a0 = np.clip(A/8.6, -1, 1)
    def arm(p, sh, cols, r, dim):
        el, e, g = p; sx, sy = at(*sh); tube_(o, bez((sx, sy), ((sx+el[0])/2+(1 if dim else -1), (sy+el[1])/2), el, e), r, 2.4, cols); w = blank(); glove(w, g, 40, 40, dim, not dim); hh = put_at(w, rnd(e[0])-3-40, rnd(e[1])-3-40); over(o, hh)
    sk_ = poly_([at(-8.4, 7), (hx-15, hy+4), (hx-13, F+.5), (hx-8, F-1), (hx-3, F+.5), (hx+4, F-1), (hx+9, F+.5), at(8.4, 3)], X, Y); paint(sk_, 2.6-.08*(X-hx)-.10*(Y-hy)+.9*(np.sin((X-hx)*.95+(Y-hy)*.25) > .7)-.9*(np.sin((X-hx)*.95+(Y-hy)*.25) < -.75), G)
    if far: arm(far, (6.5, 15), M.FAR_, 2.8, 1)
    half = np.where(B < 3, 9.2-B*.2, 8.4-np.clip(B-14, 0, 6)**2*.16); m = (B > -4) & (B < 19) & (np.abs(A) < half); fold = np.sin(A*1.25+.5+B*.05)
    paint(m, 2.7+1.5*lit(a0, .25, th)+.7*(fold > .75)-.8*(fold < -.8), G); q = m & (B > 5) & (B < 7); paint(q, 0*A+.6, G)
    bx, by = at(3, 6); o[rnd(by)-1:rnd(by)+2, rnd(bx)-1:rnd(bx)+2] = (*GOLD[1], 255); o[rnd(by), rnd(bx)] = (*GOLD[0], 255)
    nx, ny = at(.6, 17.5); d = th+neck; C, E_, to = axes(nx, ny, d)
    paint((np.abs(C) < 5.2) & (E_ > -5) & (E_ < 6), 1.4-.12*C, SK)
    v = (B > 9.5) & (B < 19) & (np.abs(A-1) < (B-9.5)*.52); paint(v & m, 1.6-.1*A, SK)
    # 头：上头圆圆的后脑勺，下头两腮和下巴；下巴底下那一弯露出来，暗一档
    top = (C/11.6)**2+((E_-15.5)/9.8)**2; jaw = ((C-1.2)/10.2)**2+((E_-9.3)/7.6)**2; hd = np.minimum(top, jaw) < 1; u = np.clip((C-.5)/11.5, -1, 1); w_ = np.clip((E_-12)/12, -1, 1)
    paint(hd, 3.05+1.6*lit(u, w_, d)+.3*np.sin(X*.9+Y*1.7)-.5*(E_ > 14), SK); chin = 9.3-7.6*np.sqrt(np.clip(1-((C-1.2)/10.2)**2, 0, 1)); under = hd & (E_ < chin+3.6) & (np.abs(C-1.2) < 9.4); paint(under, .9+.8*lit(u, 0, d), SK)
    EY, DK, WH = (245, 201, 92), SK[0], (236, 217, 178)
    for k, (ex, ey) in enumerate(((-2.2, 12.6), (6.2, 12.6))):
        cx, cy = to(ex, ey); r = 2.7-.4*k
        if wide:
            z = np.hypot(X-cx, Y-cy); paint(z < r+.7, 0*X, [DK]); paint(z < r, 0*X, [EY]); paint((np.abs(X-cx-.4) < .9) & (np.abs(Y-cy+.2) < .9), 0*X, [(38, 28, 40)]); o[int(cy-1.2), int(cx-1.2)] = (*WH, 255)
        else:
            z = np.zeros((H, W), bool)                                # 一道弯，中间粗两头细，底下垫一块亮的眼皮
            for s in np.linspace(-1, 1, 40): qx, qy = to(ex+s*(3.4-.5*k), ey+2.2*(1-s*s)-1.2); z |= np.hypot(X-qx, Y-qy) < .95-.3*abs(s)
            ux, uy = to(ex, ey-.9); lid = (np.hypot(X-ux, Y-uy) < 3.1) & hd; paint(lid, 0*X, [SK[3]]); paint(z, 0*X, [DK])
    mx, my = to(3.4, 6.6); mo = np.hypot((X-mx)/2.1, (Y-my)/(1.9 if wide else 1.2)) < 1; paint(mo, 0*X, [(58, 24, 40)]); o[int(my)-1, int(mx)+1] = (*WH, 255)
    # 领子：两片，立在脖子两边
    for sg, lo, cols in ((1, 0, 1.2), (-1, 0, 3.4)):
        P = [at(sg*1.2+1, 9.5), at(sg*8.8, 13), at(sg*10.6, 20.5), at(sg*6.2, 21.5), at(sg*3.4+1, 15)]; paint(poly_(P, X, Y), cols+.7*(fold > .2), G)
    if near: arm(near, (-6.6, 14.5), M.NEAR, 3., 0)
    if hat is None: return clean_(o)
    # 帽子：还扣在头上，往后掀。帽檐是个扁圆，朝我们这边翻起来看得见一点里子
    hx_, hy_ = to(-1+hat[0], 18.6+hat[1]); d2 = d+hat[2]; P_, Q_, tq = axes(hx_, hy_, d2); bw = 9.9-np.clip(Q_-2, 0, 20)*.14; tp = 13.2-1.7*np.exp(-((P_-.5)/2.6)**2)-np.clip(np.abs(P_)-5.5, 0, 9)**2*.22
    brim = (P_/16.8)**2+((Q_+.4-.012*P_*P_)/3.5)**2 < 1; lt = lit(np.clip(P_/11, -1, 1), .3, d2)
    paint(brim, 2.1+1.1*lit(P_/17, .6, d2)-1.2*(Q_ < -1.1+.012*P_*P_), HAT); crown = (Q_ > .4) & (Q_ < tp) & (np.abs(P_) < bw); paint(crown, 2.75+1.9*lt+.5*np.sin(P_*.55+Q_*.35)-.9*(np.abs(P_-.5) < 1.6)*(Q_ > 8), HAT[:4]); band = crown & (Q_ < 3.9); paint(band, 1.4+1.2*lt, RED)
    tx, ty = tq(16.2, .8); tx, ty = int(tx), int(ty)
    s_ = -1 if d2 > 50 else 1                                          # 躺平的时候吊牌甩在上头，不挡脸
    for k in range(4): o[ty+s_*k, tx] = (150, 128, 138, 255)
    y0 = ty+4 if s_ > 0 else ty-7; o[y0:y0+4, tx-1:tx+2] = (*WH, 255); o[y0+2, tx] = (*RED[2], 255)
    return clean_(o)
def poly_(P, X, Y):
    m = np.zeros(X.shape, bool); n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i+1) % n]; c = ((y1 > Y) != (y2 > Y)); m ^= c & (X < (x2-x1)*(Y-y1)/((y2-y1) or 1e-9)+x1)
    return m
def tube_(o, ps, r0, r1, cols):
    """和 tube 一样，画在大画布上"""
    q = blank(); tube(q, [(x-OX, y-OY) for x, y in ps], r0, r1, cols); over(o, put(q))
def put_at(w, dx, dy):
    q = pad(); ys, xs = np.nonzero(w[..., 3] > 127); q[ys+dy, xs+dx] = w[ys, xs]; return q
def clean_(o):
    """压在地上的帽檐、衣摆贴着地，不陷进去"""
    o[F+2:] = 0; return o
GOLD = [(116, 78, 40), (226, 178, 74)]
def draw(body, L, front=(0, 1, 2)):
    """front = 近处哪几条画在大衣前头，别的从衣摆底下伸出来"""
    o = pad(); legs(o, L[0], True); q = pad(); legs(q, [p for n, p in enumerate(L[1]) if n not in front], False); over(o, q, body); L = L[0], [L[1][n] for n in front]; q = pad(); legs(q, L[1], False); return over(o, q)
O, U = M.OPEN, M.OPEN[::-1]
def tumble(i):
    if i == 0: return draw(fallen(91, 91, 24, 5, True, (0, 0, 3), ((68, 80), (63, 88), O), ((108, 82), (111, 72), O)), flung(93, 92, 22, 0))
    if i == 1: return draw(fallen(97, 94, 74, 0, False, (0, 0, 2), ((76, 78), (83, 69), O), ((109, 86), (106, 73), O)), flung(96, 90, 62, 1))
    if i == 2: return draw(fallen(95, 93, 80, -4, True, (-1, 1, 4), ((82, 96), (71, 97), U), ((98, 76), (93, 68), O)), flung(94, 87, 108, 2))
    if i == 3: return draw(fallen(89, 91, 19, 7, False, (-1, 0, 5), ((67, 84), (71, 97), U), ((106, 84), (108, 74), O)), flung(90, 92, 42, 3))
    x, y = 92, 94
    # 坐实了：往前一栽，帽子滑下来盖住一只眼；晕着左右晃两下
    if i <= 7:
        sl, sk, hx, k = [(-.10, 13, 1, .30), (.06, 12, 0, .36), (.0, 12, -1, .36), (.04, 12, 0, .36)][i-4]
        return draw(upright(sl, sk, 0, (k, 3, 1+(i == 4)), i != 5, ((25, 46), (22, 53), U), ((54, 46), (57, 52), U), .8, head=hx), seat(x, y+(i == 4), i*1.3), (1,))
    # 近处那只手抬起来，捏住后帽檐，往下一扳就正了，再按一按
    if i <= 11:
        k, hd, el, hdy = [(.36, (22, 27), (20, 38), 1), (.36, (26, 9), (19, 24), 1), (.14, (25, 12), (18, 26), 0), (-.05, (27, 9), (19, 25), 1)][i-8]; g = O if i == 8 else PRESS
        return draw(upright(.02, 12, 0, (k, [3, 3, 1, 0][i-8], hdy), True, (el, hd, g), ((54, 46), (57, 52), U), .8), seat(x, y, i*1.3), (1,))
    # 收腿，撑起来。再往后（1.4 秒起）是 look_hero.gd 里她平时那套自己站直
    k, sk, sp, near = [(.35, 10, .6, ((24, 44), (24, 51), U)), (.7, 5, .35, ((24, 45), (25, 52), U))][i-12]
    return draw(upright(-.04, sk, 0, (.0, 0, 13-i), True, near, ((53, 45), (53, 52), U), sp), seat(x, 87+sk, i*1.3, k), ())
def lone(o, least=9):
    """掉在外头、不挨着身子的碎点去掉"""
    m = o[..., 3] > 127; seen = np.zeros_like(m)
    for y, x in zip(*np.nonzero(m)):
        if seen[y, x]: continue
        st = [(y, x)]; seen[y, x] = True; got = []
        while st:
            a, b = st.pop(); got.append((a, b))
            for c in range(max(a-1, 0), min(a+2, 72)):
                for d in range(max(b-1, 0), min(b+2, 80)):
                    if m[c, d] and not seen[c, d]: seen[c, d] = True; st.append((c, d))
        if len(got) < least:
            for a, b in got: o[a, b] = 0
    return o
def sucked(n):
    """大耳朵吸气：风把大衣和帽檐往前扯，她往后坐着顶住，近处的手按帽子，远处的手拢着领口。四格一圈，80×72 的格子，hero.png 第 7 行第 6～9 格。返回 (图, 帽子)"""
    from ride_sim import flag
    ph = n*math.pi/2; w = math.sin(ph); h, f, c = parts(); o = blank(); b = blank(); skirt(b, .15, .6, top=43, L=9); flag(b, 40.5, 42, 8.2, 14, -50-5*w, ph, .7); lay(b, torso()); sl = .14
    lay(o, up(b, sl)); q = blank(); lay(q, f); k = -.17-.05*(n % 2); h = tilt(h, k, 2, 4, 28); q2 = blank(); lay(q2, h)
    m = q2[..., 3] > 127; lo = m.copy(); lo[:, :50] = False; gap = [y for y in range(1, 71) if lo[y].any() and not lo[y-1].any() and lo[:y].any()]
    if gap:                                                         # 吊牌：帽檐翘起来了，牌子跟着往前飘，绳子接长
        y0 = gap[-1]; tag = q2[y0:y0+8, 50:].copy(); q2[y0:y0+8, 50:] = 0; e = 2+n % 2; tag = np.roll(tag, e, 1); a = tag[..., 3] > 127; q2[y0-1:y0+7, 50:][a] = tag[a]
        x1 = 50+int(np.median(np.nonzero(a[0])[0])); ys, xs = np.nonzero(m[:y0, 50:]); y2 = ys.max(); x2 = 50+xs[ys == y2].max()
        for s in np.linspace(0, 1, 12):
            y, x = rnd(lerp(y2, y0-1, s)), rnd(lerp(x2, x1, s))
            if q2[y, x, 3] < 128: q2[y, x] = (150, 128, 138, 255)
    lay(q, q2); q = level(q, sl); lay(o, q); cc = np.roll(up(c, sl), 1, 1); lay(o, cc)
    r = blank(); tube(r, bez((44.5, 38), (51, 41), (53, 46), (48, 39+rnd(.6*w))), 2.7, 2.3, M.FAR_); glove(r, PRESS, 44, 35+rnd(.6*w), 1, True); lay(o, r)
    tube(o, bez((30.5, 38.), (19, 37), (16, 24), (21.5, 13)), 2.9, 2.3, M.NEAR); glove(o, PRESS, 20, 8+(n % 2)); o = lone(clean(o)); hat = level(q2, sl)[..., 3] > 127; return np.roll(o, 2, 0), np.roll(hat, 2, 0)
# 游戏里只放其中十格，写在 look_hero.gd 的 TUMBLE：一共 1 秒，再加 0.2 秒自己站直
N = 14
if __name__ == "__main__":
    from PIL import Image
    o = Image.new("RGB", (112*4, 86*4), (214, 168, 126))
    for i in range(N): im = Image.fromarray(tumble(i)).crop((34, 20, 146, 106)); q = Image.new("RGB", (112, 86), (222, 178, 138)); q.paste((176, 128, 92), (0, 80, 112, 86)); q.paste(im, (0, 0), im); o.paste(q, (i % 4*112, i//4*86))
    o.resize((o.width*4, o.height*4), 0).save(sys.argv[1])
