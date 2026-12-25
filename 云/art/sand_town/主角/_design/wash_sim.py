"""渠尾被浪卷走：打滚、伸手去够漂走的帽子、甩上石墩趴着喘、甩水、扶正帽子起身。0.1 秒一格，朝右的脸，人往左边（西）走。
wash(i) 返回一整张 150×184，脚底在 (92,100)，水面大约在脚往上 14 格，水由 flood.gd 盖在前头。
  0～5 打滚  6～11 够帽子（这十二格连着循环）  12～14 甩上石墩  15～18 趴着喘，循环  19～28 甩水、扶帽子、起身，一共 1 秒
石墩顶只有 36 格宽，搭到边外的触手往下耷拉。python3 -B wash_sim.py 出图路径"""
import sys
from tumble_sim import *
EDGE = 15; N = 29; WET = [(214, 222, 200), (134, 164, 150)]
flip = lambda o: np.roll(o[:, ::-1], 1, 1)                          # 以 x=92 为轴翻过来
def drops(o, ps):
    for x, y in ps:
        x, y = rnd(x), rnd(y)
        if 0 <= x < W and 1 <= y < H:
            if o[y, x, 3] < 128: o[y, x] = (*WET[1], 255)
            if o[y-1, x, 3] < 128: o[y-1, x] = (*WET[0], 255)
def droop(L, thin=0):
    """搭到石墩边外的那截往下耷拉；thin：站起来了，几条往里收，都踩在石墩上"""
    if thin: return tuple([[(92+(x-92)*thin, y) for x, y in p] for p in q] for q in L)
    def one(p):
        q = []
        for x, y in p:
            d = abs(x-92)-EDGE
            q.append((x, y) if d <= 0 else (92+math.copysign(EDGE+4*(1-math.exp(-d/6)), x-92), min(y, F-1)+min(d*.85, 17)))
        return q
    return [one(p) for p in L[0]], [one(p) for p in L[1]]
def hat_at(x, y, k=0.):
    """漂着的帽子：正中、帽檐底在 (x, y)，歪 k"""
    h = tilt(np.roll(parts()[0], 8, 0), k, 0, 0); ys, xs = np.nonzero(h[:28, :49, 3] > 127); o = pad(); cy = 24; cx = 38
    for j, i in zip(*np.nonzero(h[..., 3] > 127)):
        Y, X = rnd(y)+j-cy, rnd(x)+i-cx
        if 0 <= Y < H and 0 <= X < W: o[Y, X] = h[j, i]
    return o
def bare(eyes=True):
    """没戴帽子的头：吊牌归帽子，去掉；帽檐压出来的那道黑影也去掉"""
    f = parts()[1].copy(); f[:, 49:] = 0; ys, xs = np.mgrid[:72, :80]; dark = f[..., :3].astype(int).sum(-1) < 300; m = (f[..., 3] > 127) & dark & (ys > 13) & (ys < 21); f[m, :3] = np.array(SK)[np.clip(np.floor(3.5-(xs[m]-28)*.075), 1, 3).astype(int)]
    return f if eyes else shut(f)
def hump(x, y, ph):
    """翻到底朝天：只见大衣的背拱在水面上，后脑勺在下风头"""
    o = pad(); Y, X = np.mgrid[:H, :W]; u, v = (X+.5-x)/17., (Y+.5-y)/11.5; m = (u*u+np.abs(v)**2.3 < 1) & (Y <= F); f = np.sin(u*7+v*2+ph); lv = 2.7-1.2*u-1.5*v+.8*(f > .7)-.9*(f < -.72)
    o[m, :3] = np.array(G)[np.clip(np.floor(lv[m]+.5), 0, 5).astype(int)]; o[m, 3] = 255
    return o
def bald(x, y, lit=0.):
    o = pad(); Y, X = np.mgrid[:H, :W]; u, v = (X+.5-x)/11., (Y+.5-y)/9.6; m = (u*u+v*v < 1) & (Y <= F); lv = 2.8+lit-1.2*u-1.3*v+.35*np.sin(X*.9+Y*1.7); o[m, :3] = np.array(SK)[np.clip(np.floor(lv[m]), 0, 4).astype(int)]; o[m, 3] = 255; return o
def arm(o, pts, far, g, fl=False):
    tube_(o, bez(*pts), 2.8 if far else 3., 2.3, M.FAR_ if far else M.NEAR); w = blank(); glove(w, g, 40, 40, int(far), fl); over(o, put_at(w, rnd(pts[-1][0])-43, rnd(pts[-1][1])-43))
O_, U_ = M.OPEN, M.OPEN[::-1]
HATS = [(-36, 0, .05), (-37, 1, .0), (-38, 1, -.08), (-38, 0, -.04), (-37, -1, .04), (-36, 0, .08), (-35, 1, .04), (-34, 0, -.02), (-33, -1, -.06), (-33, 0, -.22), (-37, 1, .16), (-37, 1, .1)]
def roll(i):
    if i == 0: b = fallen(94, 95, 46, -6, True, None, ((74, 82), (68, 72), O_), ((112, 84), (116, 74), O_)); return draw(b, flung(96, 94, 40, 0), (0, 1))
    if i == 1: b = fallen(97, 95, 82, -14, True, None, ((80, 78), (68, 80), O_), ((108, 86), (104, 73), O_)); return draw(b, flung(96, 91, 88, 1), (0, 1))
    if i == 2: o = pad(); L = flung(94, 88, 128, 2); legs(o, L[0], True); over(o, bald(79, 95, -.6), hump(95, 95, 1.)); legs(o, L[1], False); return o
    if i == 3: o = pad(); L = flung(88, 88, 156, 3); legs(o, L[0], True); legs(o, L[1][:2], False); over(o, hump(93, 92, 2.4)); legs(o, L[1][2:], False); return o
    if i == 4:
        o = pad(); L = flung(84, 92, 172, 4); legs(o, L[0], True); legs(o, L[1], False); over(o, hump(91, 93, 3.6), bald(107, 90)); arm(o, ((96, 86), (100, 92), (110, 96), (117, 88)), False, O_); return o
    o = pad(); L = flung(84, 94, 196, 5); legs(o, L[0], True); legs(o, L[1], False); over(o, hump(92, 95, 4.4)); f = pad(); over(f, put(np.roll(bare(False), (30, 6), (0, 1)))); f[F+2:] = 0; return over(o, f)
def bust(sink, sl, eyes, near, far, hx=0):
    """水里立着，脸朝帽子（先朝右画，再翻过来）"""
    b = upright(sl, sink, 0, None, eyes, None, None, .5, head=hx); f = put(level(bare(eyes), sl)); f = np.roll(f, (sink, hx), (0, 1)); old = put(level(parts()[1], sl)); old = np.roll(old, (sink, hx), (0, 1))
    m = old[..., 3] > 127; tag = m & (f[..., 3] < 128); b[tag] = 0; k = m & (f[..., 3] > 127) & (np.arange(H)[:, None] < OY+sink+21); b[k] = f[k]; b[F+2:] = 0; o = pad()
    if far: arm(o, far, True, O_)
    over(o, b)
    if near: arm(o, near, False, O_)
    return o
def reach(i):
    L = seat(92, 97, i*.9); o = pad(); legs(o, L[0], True); legs(o, L[1], False); s = 0
    if i == 0: b = bust(33, 0, False, None, ((98, 90), (108, 88), (110, 82), (106, 76)))
    elif i == 1: b = bust(26, -.05, True, ((87, 90), (84, 99), (100, 100), (108, 88)), ((99, 88), (108, 92), (112, 84), (111, 77)), 1)
    elif i == 2: b = bust(21, -.14, True, ((90, 84), (90, 97), (106, 95), (111, 82)), ((102, 82), (108, 90), (116, 88), (115, 80)), 2)
    elif i == 3: b = bust(20, -.2, True, ((92, 83), (92, 96), (110, 92), (113, 79)), ((104, 82), (110, 90), (117, 90), (118, 84)), 3)
    elif i == 4: b = bust(24, -.18, True, ((91, 87), (92, 99), (108, 99), (114, 88)), ((102, 86), (108, 93), (115, 93), (118, 88)), 3)
    else: b = bust(34, -.1, False, None, ((99, 92), (106, 96), (113, 88), (109, 78)), 2)
    return flip(over(o, b))
def prone(i, k=0., hat=-.24, eyes=None, y=0):
    """趴着：脸贴着石头，背拱在后头，帽子歪扣着，一只手还捂着。i 喘到第几格，先朝右画"""
    up_ = [0, 1, 2, 1][i % 4]; o = pad(); L = seat(90, 97, i*1.1); L = droop(L) if k <= 0 else L; legs(o, L[0], True); legs(o, L[1][:1]+L[1][2:], False)
    Y, X = np.mgrid[:H, :W]; top = 85-up_+y; x0, x1 = 68., 100.; u = (X+.5-x0)/(x1-x0); arch = np.sin(np.clip(u, 0, 1)*np.pi*.86+.12)**.6; t = F+1-(F+1-top)*arch; m = (u > 0) & (u < 1) & (Y >= t) & (Y <= F+y); v = np.clip((Y-t)/(F+1-top), 0, 1); fo = np.sin(u*13-v*3.4+.5)
    lv = 3.5-1.3*u-2.*v+.8*(fo > .7)-.9*(fo < -.72)*(v > .12)+.9*(v < .1); o[m, :3] = np.array(G)[np.clip(np.floor(lv[m]+.5), 0, 5).astype(int)]; o[m, 3] = 255
    f = bare(i % 4 == 0 if eyes is None else eyes)
    q = tilt(np.roll(f, 30, 0), .10, 0, 0); q = put(q); q = np.roll(q, (up_ // 2+y+1, 9), (0, 1)); q[F+1+y:] = 0
    mx, my = 92+9+4, F-7+up_//2+y
    over(o, q)
    a = o[my:my+3, mx-3:mx+3]; a[a[..., 3] > 127] = (*SK[0], 255); o[my+1, mx-2:mx+2] = (*(RED[2] if i % 4 in (1, 2) else SK[0]), 255)      # 张着嘴喘
    g = hat_at(92+4, 83+up_//2+y, hat); over(o, g); arm(o, ((80, 90+y), (73, 84+y), (76, 74+y), (86, 74+up_//2+y)), False, PRESS); return o
def fling(i):
    """从水里甩上石墩：抓住帽子往头上一扣，肚子先着地"""
    if i == 0: o = reach(2); q = flip(hat_at(92+27, 81, .12)); return over(o, q)
    L = flung(90, 92, [205, 190][i-1], 2+i); o = flip(prone(1, 1., [-.34, -.14][i-1], True, 0)); return o
def shake(i):
    """甩水：身子左一拧右一拧，衣摆甩开，水珠一圈往外飞"""
    k = [.26, -.24, .24, -.16][i]; o = draw(upright([.05, -.05, .05, 0][i], [13, 11, 11, 11][i], 0, (k, 0, 2), i > 2, ((25, 41), (31, 47), PRESS), ((53, 41), (46, 47), PRESS), [.9, 1.2, 1.2, .8][i]), droop(seat(92, 95, i*2.1)), (1,))
    o = flip(o) if i % 2 == 0 else o; r = [20, 27, 35, 42][i]; n = [13, 15, 13, 8][i]
    drops(o, [(92+math.cos(a)*r*(1.+.12*math.sin(j*5)), 74-math.sin(a)*r*.8*(1+.15*math.cos(j*3))+i*i*1.3) for j in range(n) for a in [math.radians(-8+196*j/(n-1)+i*9)]]); return o
def fix(i):
    x, y = 92, 94
    if i <= 11:
        k, hd, el, hdy = [(.36, (22, 27), (20, 38), 1), (.36, (26, 9), (19, 24), 1), (.14, (25, 12), (18, 26), 0), (-.05, (27, 9), (19, 25), 1)][i-8]; g = O if i == 8 else PRESS
        o = draw(upright(.02, 12, 0, (k, [3, 3, 1, 0][i-8], hdy), True, (el, hd, g), ((54, 46), (57, 52), U), .8), droop(seat(x, y, i*1.3)), (1,))
    else:
        k, sk, sp, near = [(.35, 10, .6, ((24, 44), (24, 51), U)), (.7, 5, .35, ((24, 45), (25, 52), U))][i-12]
        o = draw(upright(-.04, sk, 0, (.0, 0, 13-i), True, near, ((53, 45), (53, 52), U), sp), droop(seat(x, 87+sk, i*1.3, k), .6), ())
    drops(o, [[(76, 92), (110, 103)], [(110, 95)], [(74, 98)], [(109, 101)], [], []][i-8]); return o
SPLASH = [[(64, 80), (104, 70)], [(58, 74), (100, 66)], [(110, 76), (72, 80)], [(68, 74), (112, 80)], [(120, 78), (76, 82)], [(110, 76)], [(82, 72), (100, 76)], [(84, 78)], [(66, 82)], [(60, 82)], [(62, 76), (56, 80), (68, 78)], [(78, 80), (104, 80)]]
def wash(i):
    if i < 12:
        x, y, k = HATS[i]; h = hat_at(92+x, 87+y, k); o = roll(i) if i < 6 else reach(i-6); hand = i >= 6; o = over(h, o) if hand else over(o, h); drops(o, SPLASH[i]); return o
    if i < 15: return fling(i-12)
    if i < 19: j = i-15; o = flip(prone(j)); drops(o, [[(73, 112)], [(73, 117), (112, 108)], [(112, 114)], [(112, 121)]][j]); return o
    if i < 23: return shake(i-19)
    return fix(8+i-23)
if __name__ == "__main__":
    from PIL import Image
    X0, Y0, w, h = 34, 44, 100, 82; o = Image.new("RGB", (w*6, h*5), (150, 92, 66)); n = 0
    for i in range(N):
        a = wash(i); im = Image.fromarray(a.astype(np.uint8)).crop((X0, Y0, X0+w, Y0+h)); im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 127 else 0)); x, y = i%6*w, i//6*h
        if i >= 13: o.paste((92, 66, 54), (x+92-18-X0, y+100-Y0, x+92+18-X0, y+h))
        o.paste(im, (x, y), im)
        if i < 13: o.paste((40, 66, 58), (x, y+100-14-Y0+12, x+w, y+h)); o.paste((150, 178, 158), (x, y+86-Y0, x+w, y+87-Y0))
    o.resize((o.width*3, o.height*3), 0).save(sys.argv[1])
