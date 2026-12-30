"""一脸灰、贴着罐口听：身子和手，80×72 的格子，hero.png 第 16 行（云/planets/tools/hero_make.py 装进去）。手套全用现成的。
0 一脸灰，闭着眼 1 一脸灰，睁眼 2、3 甩头，灰飞出去 4 摘下帽子，灰从里头掉出来 5 倒扣着抖一下，掉完 6 戴回去，脸上还剩一点，眯着眼
10、11 甩头，灰掉了一半 7～9 歪过身子贴着罐口听：眼睛往那边瞟、闭着眼听、睁圆了（罐口正中在她前头 19 格、离地 37 格）
python3 -B soot_sim.py 图.png"""
import sys
from lit_sim import *
from coat_sim import closed
from caught_sim import G
ASH = [(52, 40, 42), (72, 56, 54), (98, 78, 70), (134, 112, 98)]
rng = np.random.default_rng(7); SPOT = rng.random((72, 80))
def soot(f, much=1., eyes="shut"):
    """灰：脸涂暗，眼睛那两块留着；much 小就只剩几块"""
    g = f.copy(); m = f[..., 3] > 127; m[:, 51:] = False; lum = f[..., :3].astype(int).sum(-1)
    lv = np.clip((lum-190)//75, 0, 3); keep = SPOT > much if much < 1 else np.zeros_like(m)
    if .5 < much < 1: keep = (YY_ < 21) & (XX_ > 36) | (YY_ > 26) & (XX_ < 38) | (XX_ > 46)      # 甩掉一半：露出额头、下巴、右脸
    elif much < 1:                                                # 只剩脸颊和鼻梁上三块
        keep[:] = True
        for x, y, r in ((33, 26, 3.2), (47, 25, 2.4), (40, 19, 2.)): keep &= (XX_-x)**2+((YY_-y)*1.3)**2 > r*r
    for i in range(4): k = m & ~keep & (lv == i); g[k, :3] = ASH[min(i, 2)]
    if much > .5:
        for x0 in (34, 43):
            if eyes == "shut": g[21:24, x0:x0+4, :3] = (140, 64, 64); g[23, x0:x0+4, :3] = (74, 34, 52); g[22, x0+3, :3] = (74, 34, 52)
            else: g[20:24, x0:x0+4, :3] = GOLD; g[20, x0:x0+4, :3] = WHITE; g[21:23, x0+1:x0+3, :3] = PUPIL; g[23, x0:x0+4, :3] = AMBER
        g[26, 38:42, :3] = ASH[0]
    return g
YY_, XX_ = np.mgrid[:72, :80]
def puffs(o, L):
    """一小团一小团的灰，左上亮右下暗"""
    for x, y, r in L:
        for yy in range(int(y-r), int(y+r)+1):
            for xx in range(int(x-r), int(x+r)+1):
                if 0 <= xx < 80 and 0 <= yy < 72 and (xx-x)**2*.45+.35*(xx-x)*(yy-y)+(yy-y)**2 <= r*r+.3: o[yy, xx] = (*ASH[3 if xx-x+yy-y < -r*.3 else 2 if xx-x+yy-y < r*.9 else 1], 255)
def pose(look_, low_=2, sl=0., hat=(0, 0, 0), far=None, near=None, hx=0, ph=.1, spread=.35, lift=None, nod=0, fill=10):
    """far、near = (手套, x, y, 肘, 最后一段从哪来)；lift = 帽子拿在手里：挪到哪、转不转。没给胳膊就垂着"""
    o = blank(); sh = lambda y: max(PIV-y, 0)*sl; h, f, c = parts(); f = look_(f); U_ = lambda z: np.roll(up(z, -sl, PIV, ()), low_, 0); H_ = lambda z, d: np.roll(level(z, -sl, PIV), (low_+nod+d, hx), (0, 1))
    far = far or (FIST, 47, 47, (52, 45), (51, 47)); near = near or (FIST, 27, 48, (28, 45), (29, 47))
    b = blank(); skirt(b, ph, spread, top=43, L=11); lay(b, torso()); fa = bez((46+sh(37), 38.+low_), far[3], far[4], (far[1]+3, far[2]+4)); ne = bez((31+sh(38), 38.5+low_), near[3], near[4], (near[1]+3, near[2]+4))
    tube(o, fa, 2.6, 2.1, M.FAR_); lay(o, U_(b)); face = H_(f, 0)
    if lift is not None:                                          # 帽子底下那道影子没有了，头顶重新照光画
        face[:, 52:] = 0; q = H_(np.repeat(np.repeat(np.arange(72)[:, None, None], 80, 1), 4, 2), 0)[..., 0]
        for y, x in zip(*np.nonzero((face[..., 3] > 127) & (q < 18))): z = -.5*(x-39)/12-.5*(q[y, x]-20)/12+.45; face[y, x, :3] = [(107, 47, 60), (128, 58, 62), (140, 64, 64), (169, 85, 63), (194, 109, 75)][int(np.clip(z*4.6, 0, 4))]
    lay(o, face); lay(o, U_(c)); t = tilt(np.roll(h, 8, 0), *hat)
    if lift is None: hat_ = H_(t, -8); lay(o, hat_)
    else:
        q = np.roll(h, 0, 0); q = q[::-1] if lift[2] else q; ys, xs = np.nonzero(q[..., 3] > 127); hat_ = blank(); yy, xx = ys-ys.min()+lift[1], xs-xs.min()+lift[0]; ok = (yy >= 0) & (yy < 72) & (xx >= 0) & (xx < 80); hat_[yy[ok], xx[ok]] = q[ys[ok], xs[ok]]; lay(o, hat_)
    q = blank(); tube(q, fa, 2.6, 2.1, M.FAR_); q[:, :rnd(46+sh(37))+1] = 0; lay(o, q); glove(o, far[0], far[1], far[2], 1); tube(o, ne, 2.9, 2.3, M.NEAR); glove(o, near[0], near[1], near[2])
    o = plug(lone(clean(o)), fill); return o, (hat_[..., 3] > 127) & (o[..., 3] > 127) if lift is None else np.zeros((72, 80), bool)
def ash(q, L): puffs(q[0], L); return q
def cells():
    d = lambda e: (lambda f: soot(f, 1., e)); part = lambda f: soot(gaze(f, 1, 0), .5)
    up_ = (FIST, 50, 13, (60, 40), (55, 24))
    ear = lambda y: (FIST, 53, y, (61, 46), (58, y+11))
    bare = lambda look_: (lambda f: (lambda g: (g.__setitem__((slice(None), slice(51, None)), 0), g)[1])(look_(f)))      # 小牌子让手挡住了
    L = [pose(d("shut")), pose(d("open")),
         ash(pose(d("shut"), hx=-2, hat=(.10, 1, 0), sl=-.05), [(58, 13, 2.6), (64, 19, 1.6), (56, 5, 1.6), (62, 27, 1.2), (19, 28, 1.6)]),
         ash(pose(d("shut"), hx=2, hat=(-.10, -1, 0), sl=.05), [(17, 14, 2.6), (12, 20, 1.6), (20, 6, 1.6), (15, 28, 1.2), (60, 28, 1.6)]),
         ash(pose(lambda f: soot(gaze(f, 1), .5), far=(FIST, 61, 28, (60, 49), (64, 40)), lift=(49, 12, False)), [(58, 36, 2.2), (64, 38, 1.6), (54, 41, 1.6), (62, 44, 1.2), (57, 47, 1.2)]),
         ash(pose(lambda f: soot(gaze(f, 1), .5), far=(FIST, 61, 24, (60, 49), (64, 38)), lift=(49, 8, False)), [(57, 44, 2.6), (64, 49, 2.2), (53, 52, 1.6), (61, 57, 2.2), (55, 62, 1.6), (66, 61, 1.2)]),
         pose(part, far=up_, low_=1)]
    for i in (4, 5, 6):                                           # 前头的胳膊抬走了，下摆往前补到第 52 格，盖住触手根
        o = L[i][0]
        coat = (o[..., 3] > 127) & (o[..., 1] > o[..., 0])            # 只认大衣，灰不算
        for y in range(44, 56):
            xs = np.nonzero(coat[y, 30:53])[0]
            if not len(xs) or xs[-1]+30 >= 52: continue
            e = xs[-1]+30; end = min(52, e+max(1, rnd((52-e)*(.25+.75*((y-44)/7.)**.7))) if y < 51 else 52)      # 从腰上斜着撑开，不是一块方的；褶跟着往外斜，一条暗一条亮
            for x in range(e+1, end+1): f = x-46-(y-44)//3; o[y, x] = (*G[0 if x == end or f in (0, 4) else 2 if f in (1, 5) else 1], 255)
    return L+[pose(bare(lambda f: gaze(f, 1)), low_=2, sl=.16, hat=(-.10, -1, 0), far=ear(20), near=(FIST, 27, 48, (24, 45), (26, 47)), hx=2, fill=40),
              pose(bare(closed), low_=3, sl=.18, hat=(-.10, -1, 0), far=ear(21), near=(FIST, 27, 48, (24, 45), (26, 47)), hx=2, fill=40),
              pose(bare(wide), low_=2, sl=.14, hat=(-.14, -1, -1), far=ear(20), near=(FIST, 27, 48, (24, 45), (26, 47)), hx=2, fill=40),
              ash(pose(lambda f: soot(f, .8), hx=-2, hat=(.10, 1, 0), sl=-.05), [(56, 12, 1.8), (62, 21, 1.4), (19, 30, 1.8)]),
              ash(pose(lambda f: soot(f, .8), hx=2, hat=(-.10, -1, 0), sl=.05), [(17, 13, 1.8), (13, 23, 1.4), (60, 30, 1.8)])]
if __name__ == "__main__":
    from PIL import Image
    L = cells(); Z = 5; o = Image.new("RGB", (5*70*Z, 3*66*Z), (150, 112, 92))
    for i, (a, _) in enumerate(L): q = Image.fromarray(a.astype(np.uint8)); b = Image.new("RGBA", (80, 72), (150, 112, 92, 255)); b.alpha_composite(q); o.paste(b.crop((8, 0, 78, 66)).convert("RGB").resize((70*Z, 66*Z), 0), (i%5*70*Z, i//5*66*Z))
    o.save(sys.argv[1])
