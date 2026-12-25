"""蹲下捡东西：触手往两边折开撑着，身子往下坐、往前弯，大衣下摆搭在膝弯上，两只手捧在身前等触手把东西送上来。hero.png 第 24 行 12～14：
0 蹲到一半，手刚伸出来 1 蹲到底，手心朝上等着 2 接住了，往怀里一收。东西的底边正中在哪见 PALM。膝弯是 hero_body.gd 的 squat 画的，不在这里
python3 -B pick_sim.py 图.png"""
import sys
from mid_sim import *
PALM = [(59, 52), (60, 56), (55, 55)]
def flare(o, y0, y1, w0, w1, cx):
    """下摆往两边摊开，搭在膝弯上：中间低、两头让膝盖顶起来一点"""
    for x in range(80):
        u = (x+.5-cx)/w1
        if abs(u) > 1: continue
        v = max(abs(x+.5-cx)-w0, 0)/(w1-w0); top = min(y0+(y1-9.-y0)*v+1.5*v**4, y1-8.5)+2.5*v**5; bot = y1-3.2*abs(u)**3-1.5*abs(u)**12-(.9 if np.sin(x*.85+.5) > .45 else 0)
        for y in range(rnd(top), rnd(bot)+1):
            if not 0 <= y < 72: continue
            f = np.sin(u*8.5+(y-y0)*.12*np.sign(u)); lv = 2.7-1.5*(u*.5+.5)-.8*(y-top)/max(bot-top, 1)+(.9 if f > .68 else -.9 if f < -.7 else 0)+(.7 if y < top+1 and abs(u) > .55 else 0); o[y, x] = (*G[int(np.clip(rnd(lv), 0, 5))], 255)
def squat(sl, low_, nod, hx, sq, cup_, wide_, elbow, hat=(.05, 0, 0), dn=0):
    """照 carry_sim.lean，多两样：脖子也缩下去 dn 格，下摆摊开"""
    o = blank(); sh = lambda y: max(PIV-y, 0)*sl; h, f, c = parts(); f = gaze(f, 1); t = tilt(np.roll(h, 8, 0), *hat); n = low_+len(sq); D_ = lambda z: np.roll(z, low_, 0); U_ = lambda z: D_(up(z, -sl, PIV, sq)); H_ = lambda z, d: np.roll(level(z, -sl, PIV), (n+nod+d, hx), (0, 1))
    b = blank(); skirt(b, .15, .5, top=43, L=11); lay(b, torso()); fs, ns = (46+sh(37), 38.+n), (31+sh(38), 38.5+n); bx, by = cup_
    far = bez(fs, (fs[0]+7, fs[1]+1), (bx-2, by-5), (bx+5, by-2)); near = bez(ns, (ns[0]-5-elbow, ns[1]+6), (bx-20, by+5), (bx-10, by+1))
    tube(o, far, 2.7, 2.2, M.FAR_); lay(o, U_(b)); y1 = 60; flare(o, 43+n-1, y1, 8., wide_, 40.); lay(o, H_(f, 0)); lay(o, np.roll(U_(c), (dn, hx-1), (0, 1))); q = blank(); tube(q, far, 2.6, 2.2, M.FAR_); q[:, :rnd(fs[0])+3] = 0; lay(o, q)
    glove(o, CUP, bx+2, by-4, 1, True); hat_ = H_(t, -8); lay(o, hat_); tube(o, near, 2.9, 2.3, M.NEAR); glove(o, CUP, bx-9, by-4); o = plug(lone(clean(o))); return o, (hat_[..., 3] > 127) & (o[..., 3] > 127)
def cells(): return [squat(.18, 8, 3, 3, (36, 38, 39, 44, 46), PALM[0], 13., 1, dn=1), squat(.24, 9, 5, 5, (35, 36, 37, 39, 40, 44, 46, 48), PALM[1], 14., 2, dn=3), squat(.20, 9, 4, 3, (35, 36, 37, 39, 40, 44, 46, 48), PALM[2], 14., 3, hat=(.08, 0, 0), dn=2)]
if __name__ == "__main__":
    from PIL import Image
    L = [half()]+cells(); Z = 7; o = Image.new("RGB", (64*4, 60), (222, 178, 138))
    for i, (a, _) in enumerate(L): q = Image.fromarray(a.astype(np.uint8)).crop((12, 8, 76, 68)); o.paste(q, (i*64, 0), q); print("高", 66-np.nonzero(a[..., 3].any(1))[0][0])
    o.resize((o.width*Z, o.height*Z), 0).save(sys.argv[1])
