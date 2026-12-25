"""累和怕：站久了、跑久了、端久了、推久了的小动作，飞碟走了以后松下来。80×72 的格子，hero.png 第 26 行。
0、1 叉着腰歪着站，喘一口气 2、3 跑完了喘：呼、吸 4、5 摘下帽子扇风 6 灯走了，肩膀一松，吐口气，手还抓着帽檐 7 帽子歪着，伸手去扶 8 扶正了
9、10 端着碗：近处那只手松开甩一甩 11、12 换远处那只 13、14 推着东西：近处那只手松开甩一甩。碗底在哪跟端着的第 0 格一样
sky(0)、sky(1)：仰起头看天，手还扶着帽檐，放第 27 行 0、1；spots() 放第 27 行 2～7
python3 -B tired_sim.py 图.png"""
import sys
from mid_sim import *
from coat_sim import closed
import push_sim as P, tug_sim as V
OPEN = M.OPEN
def puff(f, eyes=None):
    """嘴张着喘"""
    f = eyes(f) if eyes else f.copy()
    f[25:28, 38:42, :3] = SK[0]; f[26, 39:41, :3] = (60, 22, 36); return f
def narrow_(f):
    """眯着眼，累了"""
    return peek(f, 1, True)
def bowl(k):
    """一只手托着，另一只甩一甩。k = 0、1 近处那只松开，2、3 远处那只"""
    (far, near), _ = cup(BOWL[0]); bx, by = BOWL[0]; up_ = k % 2
    if k < 2: near = ((22, 45), (19, 52-3*up_), (24-2*up_, 53-6*up_))
    else: far = ((57, 43), (62, 42-4*up_), (62+up_, 38-6*up_))
    def hands(o, w):
        if w: glove(o, CUP, bx+2, by-3, 1, True) if k < 2 else glove(o, OPEN, 60+up_, 33-6*up_, 1)
        else: glove(o, OPEN, 21-2*up_, 51-6*up_) if k < 2 else glove(o, CUP, bx-6, by-3)
    if k >= 2: near = (near[0], (30, by+7), (bx-7, by+2))
    return lean(.03, 0, lambda f: gaze(f, -1 if k < 2 else 1), (.05, 0, 0), (far, near), ph=.1, hands=hands, nod=1)
def shove(k):
    """推着：照第 1 格，近处那只手松开，甩两下"""
    sl = P.LEAN_F[1]; o = blank(); sh = lambda y: max(PIV-y, 0)*sl; h, f, c = parts(); f = gaze(f, -1); U_ = lambda z: up(z, -sl, PIV); t = tilt(np.roll(h, 8, 0), .10, 0, 0); H_ = lambda z, d: np.roll(level(z, -sl, PIV), (2+d, 1), (0, 1))
    b = blank(); skirt(b, .25, .5, top=43, L=11); lay(b, torso()); (ex, ey), (hx, hy) = P.HANDS[1]; far = blank(); tube(far, bez((46+sh(37), 38), (ex-6, ey+1), (hx-7, hy+7), (hx-2, hy+1)), 2.7, 2.2, M.FAR_); lay(o, far); glove(o, P.PALM, hx-2, hy-4, 1)
    lay(o, U_(b)); lay(o, H_(f, 0)); lay(o, U_(c)); hat = H_(t, -8); lay(o, hat); gx, gy = (22, 51) if k == 0 else (20, 45); tube(o, bez((31+sh(38), 38.5), (23, 44), (20, 50-3*k), (gx+3, gy+2)), 2.9, 2.2, M.NEAR); glove(o, OPEN, gx, gy); o = plug(lone(clean(o))); return o, (hat[..., 3] > 127) & (o[..., 3] > 127)
def sky(n, hold=True):
    """仰头，照够高处那两格的头，远处的手扶着前头的帽檐，近处的手垂着。hold=False：两只手都垂着"""
    sl = [.04, .09][n]; lv = n+1; o = blank(); a = M.HEADS[lv]; hm_ = np.zeros((72, 80), bool); h0 = hm_.copy(); h0[:19] = S.HATS[0]
    for x in range(80):
        k = np.nonzero(h0[:, x])[0]
        if len(k): hm_[np.clip(k+M.rnd((37-x)*lv/11.), 0, 71), x] = True
    h = a.copy(); h[~hm_] = 0; f = a.copy(); f[hm_] = 0; f = V.dome(f); _, _, c = parts(); b = blank(); skirt(b, .08, .5, top=43, L=11); lay(b, torso()); q = blank(); lay(q, f); t = tilt(h, -.1*lv, -1-2*lv, n); lay(q, t); sh = lambda y: -max(PIV-y, 0)*sl; U_ = lambda z: up(z, sl, PIV)
    hat = level(t, sl, PIV); ys, xs = np.nonzero(hat[..., 3] > 127); ex = xs.max(); ey = int(ys[xs == ex].mean()); gx, gy = ex-3, ey
    far = blank(); hx, hy = (gx, gy) if hold else (46, 47); tube(far, bez((46+sh(37), 38.), (60, 42), (gx+7, gy+15), (gx+4, gy+5)) if hold else bez((46+sh(37), 38.), (52, 43), (52, 46), (49, 50)), 2.6, 2.1, M.FAR_)
    lay(o, U_(b)); lay(o, level(q, sl, PIV)); lay(o, U_(c)); far[:, :rnd(46+sh(37))+1] = 0; lay(o, far); glove(o, FIST, hx, hy, 1); tube(o, bez((31+sh(38), 38.), (25, 43), (25, 46), (28, 51)), 2.9, 2.3, M.NEAR); glove(o, FIST, 25, 48); o = plug(lone(clean(o)))
    if not hold and n:                                       # 帽子翻过去了，小牌子和绳头跟着挪回帽檐底下
        m = (hat[..., 3] > 127) & (o[..., 3] > 127); ys, xs = np.nonzero(m); ex = xs.max(); q = o.copy(); seen = [(y, x) for y in range(28) for x in range(ex+1, 80) if q[y, x, 3] and (tuple(int(v) for v in q[y, x, :3]) in ((221, 211, 191), (138, 44, 64), (149, 138, 144)))]
        for y, x in seen: o[y, x] = 0
        ey = ys[xs == ex].max()
        my, mx = min(y for y, x in seen), min(x for y, x in seen)
        for y, x in seen: o[ey+1+y-my, min(ex-2+x-mx, 79)] = q[y, x]
    return o, (hat[..., 3] > 127) & (o[..., 3] > 127)
def spots():
    """第 27 行 2～7：2、3 仰头，手垂着 4、5 往水里看一眼：身子探出去，一只手背在后头 6、7 看货：头歪过去，再把手托到下巴上"""
    side = lambda k: lambda f: V.tilt(gaze(f, 1, 1), k, 0, 1)
    return [sky(0, False), sky(1, False),
            pose(lambda f: gaze(f, 1, 1), low_=2, sl=.12, hat=(.10, 0, 1), nod=1, far=(FIST, 50, 48, (54, 44), (55, 47)), near=(FIST, 27, 49, (24, 45), (25, 48)), spread=.45),
            pose(lambda f: gaze(f, 1, 1), low_=4, sl=.24, hat=(.18, 1, 2), nod=3, hx=1, far=(FIST, 53, 50, (59, 46), (60, 50)), near=(FIST, 24, 47, (20, 44), (19, 50)), spread=.55),
            pose(side(.10), low_=1, sl=.04, hat=(.12, 0, 1), spread=.4),
            pose(side(.18), low_=2, sl=.07, hat=(.20, 1, 1), hx=1, far=(FIST, 45, 32, (57, 45), (56, 39)), near=(FIST, 44, 44, (22, 46), (32, 51)), spread=.45)]
def cells():
    side = lambda f: gaze(f, 1, 0); hip = lambda y: (FIST, 27, y, (15, 44), (17, 52))
    fan = lambda x, y, r: pose(lambda f: puff(f, narrow_), low_=1, far=(FIST, x, y, (60, 49), (63, 42)), lift=(x-12, y-16, False), sl=r)
    L = [pose(side, low_=1, sl=-.05, near=hip(45), hx=-1, hat=(-.04, 0, 0), spread=.45), pose(side, low_=2, sl=-.05, near=hip(46), hx=-1, hat=(-.04, 0, 0), spread=.45),
         pose(lambda f: puff(f, closed), low_=4, sl=.17, hx=2, hat=(.10, 0, 0), far=(FIST, 55, 50, (55, 47), (56, 51)), near=(FIST, 43, 47, (22, 48), (32, 54)), spread=.6), pose(lambda f: puff(f, narrow_), low_=1, sl=.08, hx=1, hat=(.04, 0, 0), far=(FIST, 52, 49, (54, 45), (54, 49)), near=(FIST, 42, 43, (22, 45), (31, 50)), spread=.5),
         fan(60, 27, .0), fan(57, 33, .02),
         shrink(3, 1, lambda f: puff(f, closed), ((51, 21, (62, 45)), (20, 18, (16, 49))), spread=.3),
         pose(side, low_=1, hat=(.12, 1, 1), far=(FIST, 51, 15, (61, 41), (57, 26)), near=(FIST, 27, 48, (24, 45), (26, 47))), pose(lambda f: peek(f, 1), low_=0, hat=(-.02, 0, 0), far=(FIST, 51, 11, (60, 39), (56, 22)), near=(FIST, 27, 48, (26, 45), (28, 47)))]
    return L+[bowl(k) for k in range(4)]+[shove(0), shove(1)]
if __name__ == "__main__":
    from PIL import Image
    L = cells()+[sky(0), sky(1)]+spots(); Z = 5; o = Image.new("RGB", (8*66, 3*68), (222, 178, 138))
    for i, (a, _) in enumerate(L): q = Image.fromarray(a.astype(np.uint8)).crop((10, 0, 76, 68)); o.paste(q, (i % 8*66, i//8*68), q)
    o.resize((o.width*Z*2//3, o.height*Z*2//3), 0).save(sys.argv[1])
