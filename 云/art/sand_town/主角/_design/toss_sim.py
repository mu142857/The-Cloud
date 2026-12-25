"""甩绳套绳结：身子和手，80×72 的格子，hero.png 第 9 行 4～9（cloud_steam/tools/hero_make.py 装进去）。触手是 look_hero.gd 现算的。
toss(n)       0 蹲下、往后收 1 弹上去、仰头看 2 两只手攥住触手 3 往后坐着使劲拽
toss_hand(n)  2、3 攥着触手的两只手，画在触手前头
直接跑出一张对照：python3 -B toss_sim.py 图.png"""
import sys
from tug_sim import *
SL_T = [.13, -.10, .05, .20]
GRIPS = [None, None, ((61, 31), (60, 40)), ((60, 38), (59, 47))]          # 远处的手、近处的手
def looking(lv):
    """仰着的头，拆成帽子和脸：和 up_body 一样"""
    a = M.HEADS[lv]; hm_ = np.zeros((72, 80), bool); h0 = hm_.copy(); h0[:19] = S.HATS[0]
    for x in range(80):
        k = np.nonzero(h0[:, x])[0]
        if len(k): hm_[np.clip(k+M.rnd((37-x)*lv/11.), 0, 71), x] = True
    h = a.copy(); h[~hm_] = 0; f = a.copy(); f[hm_] = 0; return h, dome(f)
def toss(n):
    sl = SL_T[n]; sh = lambda y: -max(PIV-y, 0)*sl; U_ = lambda z: up(z, sl, PIV); o = blank(); _, f3, c = parts()
    if n == 3: h, f = parts()[0], strain(f3); t = tilt(np.roll(h, 8, 0), -.16, -1, 0)
    else: lv = [1, 2, 2][n]; h, f = looking(lv); t = tilt(np.roll(h, 8, 0), -.1*lv, -1-2*lv, lv-1)
    b = blank(); skirt(b, [.3, .05, .15, .3][n], .6, top=43, L=11); lay(b, torso()); s1, s0 = (46+sh(37), 37.5), (31+sh(38), 38.)
    if n < 2:
        far = [((53, 45), (59, 47), (57, 38)), ((56, 42), (62, 37), (58, 28))][n]; near = [((20, 41), (15, 49), (22, 54)), ((22, 43), (16, 48), (19, 56))][n]
    else:
        (fx, fy), (nx_, ny_) = GRIPS[n]; far = ((55, 46), (62, fy+10), (fx+2, fy+4)); near = ((27+sh(48), 50), (42, ny_+10), (nx_-4, ny_+2))
    if n != 1: tube(o, bez(s1, *far), 2.7, 2.3, M.FAR_)
    lay(o, U_(b)); lay(o, level(f, sl, PIV)); lay(o, U_(c))
    if n == 1: tube(o, bez(s1, *far), 2.7, 2.3, M.FAR_)
    if n < 2: glove(o, O, far[2][0]-3, far[2][1]-5, 1, n == 0)
    hat = np.roll(level(t, sl, PIV), -8, 0); lay(o, hat); tube(o, bez(s0, *near), 2.9, 2.3, M.NEAR)
    if n < 2: glove(o, U, near[2][0]-3, near[2][1]-1)
    o = lone(clean(o)); return o, (hat[..., 3] > 127) & (o[..., 3] > 127)
def toss_hand(n):
    o = blank(); (fx, fy), (nx_, ny_) = GRIPS[n]; glove(o, PRESS, fx-3, fy-2, 1); glove(o, PRESS, nx_-4, ny_-2); return o, np.zeros((72, 80), bool)
if __name__ == "__main__":
    from PIL import Image
    o = Image.new("RGB", (80*4, 80), (222, 178, 138))
    for i in range(4):
        a = toss(i)[0]
        if i > 1: lay(a, toss_hand(i)[0])
        im = Image.fromarray(a); o.paste(im, (i*80, 6), im)
    o.resize((o.width*5, o.height*5), 0).save(sys.argv[1])
