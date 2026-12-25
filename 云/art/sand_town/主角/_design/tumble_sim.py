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
    """眼睛闭紧"""
    f = f.copy(); a = f[..., :3].astype(int); eye = (f[..., 3] > 127) & (((a[..., 0] > 200) & (a[..., 1] > 140)) | (a.sum(-1) < 90)); eye[:, 50:] = False; f[eye, :3] = SK[2]; ys, xs = np.nonzero(eye)
    if len(ys):
        y = ys.max()-1
        for x in np.unique(xs): f[y, x, :3] = SK[0]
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
def upright(sl=0., sink=10, dx=0, hat=(.0, 0, 0), eyes=True, near=None, far=None, spread=.5, sq=(), front=False, head=0):
    """坐着、蹲着、站着。near、far = (肘, 手, 手势)，格子里的坐标，身子歪了自己跟着错"""
    h, f, c = parts(); o = blank(); sh = lambda y: -max(44-y, 0)*sl; f = f if eyes else shut(f); h = tilt(h, *hat)
    b = blank(); skirt(b, spread, .6, top=43, L=11); lay(b, torso())
    def arm(p, a, cols, r, dim, fl):
        el, e, g = p; tube(o, bez((a[0]+sh(a[1]), a[1]), ((a[0]+sh(a[1])+el[0])/2, (a[1]+el[1])/2+2), el, e), r, 2.3, cols); glove(o, g, rnd(e[0])-3, rnd(e[1])-3, dim, fl)
    if far and not front: arm(far, (46.5, 37.5), M.FAR_, 2.7, 1, False)
    lay(o, up(b, sl)); q = blank(); lay(q, f); lay(q, h); q = np.roll(up(q, sl), head, 1); cc = up(c, sl); lay(o, q); lay(o, cc)
    if far and front: arm(far, (47.5, 37.5), M.FAR_, 2.7, 1, True)
    if near: arm(near, (33.5, 38.), M.NEAR, 2.9, 0, True)
    o = clean(o); q = pad(); s = put(o); q[:] = np.roll(s, (sink, dx), (0, 1)); q[:max(sink, 0)] = 0; return q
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
def draw(body, L, front=(0, 1, 2)):
    """front = 近处哪几条画在大衣前头，别的从衣摆底下伸出来"""
    o = pad(); legs(o, L[0], True); q = pad(); legs(q, [p for n, p in enumerate(L[1]) if n not in front], False); over(o, q, body); L = L[0], [L[1][n] for n in front]; q = pad(); legs(q, L[1], False); return over(o, q)
O, U = M.OPEN, M.OPEN[::-1]
def tumble(i):
    if i == 0: return draw(upright(.42, 9, 0, (-.12, -3, -4), False, ((20, 36), (15, 29), O), ((58, 36), (64, 29), O), .9), flung(93, 92, 22, 0))
    if i == 1: return draw(lying(96, 0, (-4, 0), 0), flung(95, 89, 66, 1))
    if i == 2: return draw(lying(92, -1, (-1, 0), 1), flung(91, 86, 112, 2))
    if i == 3: return draw(upright(.46, 10, -3, (.0, -2, -1), False, ((20, 45), (12, 50), U), ((57, 42), (62, 37), O), .7), flung(90, 92, 42, 3))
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
N = 14
if __name__ == "__main__":
    from PIL import Image
    o = Image.new("RGB", (112*4, 86*4), (214, 168, 126))
    for i in range(N): im = Image.fromarray(tumble(i)).crop((34, 20, 146, 106)); q = Image.new("RGB", (112, 86), (222, 178, 138)); q.paste((176, 128, 92), (0, 80, 112, 86)); q.paste(im, (0, 0), im); o.paste(q, (i % 4*112, i//4*86))
    o.resize((o.width*4, o.height*4), 0).save(sys.argv[1])
