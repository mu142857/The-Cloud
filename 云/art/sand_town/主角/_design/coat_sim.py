"""站着把大衣往两边拉开看里子，80×72 的格子，hero.png 第 11 行（cloud_steam/tools/hero_make.py 装进去）。
0～2 捏住衣襟、拉开一半、快拉满；3～8 全开：两格喘气 × 眼睛看左、平视、看右（3 + 喘气×3 + 看哪边）
里子那一片全开的六格都一样，喘气的时候整片低一格。挂的东西不画，框写在 BOX（左片、右片：左上角列、行，宽，高）
python3 -B coat_sim.py 图.png"""
import sys
from carry_sim import *
LIN = [(46, 22, 30), (66, 30, 36), (84, 40, 42), (102, 51, 49), (122, 64, 57)]      # 里子：暗的红褐
BOX = [(6, 33, 26, 26), (48, 33, 26, 26)]
def edge(k, y, near):
    """衣襟外沿在这一行往外伸到哪：手捏着的那点最外，底下往里收，带一点起伏"""
    out = lerp(9, 36.5, k); v = np.clip((y-33)/27, 0, 1); return out-v**1.6*4.5*k+np.sin(v*5+(0 if near else 1))*.9*v
def flap(o, x0, k, near):
    """一片拉开的衣襟。x0 = 身子那边从哪列起；手捏在上头外角，褶从手那儿往下摆散开"""
    sg = -1 if near else 1; mid = 39.5; hx = lerp(9, 36.5, k)
    for x in range(80):
        d = (x+.5-mid)*sg; i0 = (x0-mid)*sg
        if d < i0-1: continue
        u = (d-i0)/max(hx-i0, 1); low = 58.8+1.5*np.sin(u*8.2+(.4 if near else 1.2))*k-.8*u; top = 29-2.*np.sin(np.clip(u, 0, 1)*math.pi)*k+2.5*u
        for y in range(rnd(top), rnd(low)+1):
            e = edge(k, y, near)
            if d > e: continue
            w = e-d; ang = math.atan2(y-26, hx+5-d); f = np.sin(ang*10.5+(.3 if near else 1.4)); v = (y-top)/(low-top)
            s = 2.45-.55*u-.75*v+(.6 if near else -.05)+(.8 if f > .74 else -.85 if f < -.8 else 0)
            if y-top < 4+2*np.sin(np.clip(u, 0, 1)*math.pi): s -= 1                                              # 袖子底下压着的暗
            if d-i0 < 2: s -= 1                                               # 挨着身子
            col = LIN[int(np.clip(np.floor(s+.5), 0, 4))]
            if w < 2.6: col = G[([4, 3, 2] if near else [3, 2, 1])[min(int(w), 2)]]        # 翻出来的面子边
            elif rnd(low)-y < 2: col = G[(3 if f > .2 else 2) if near else (2 if f > .2 else 1)] if y == rnd(low)-1 else G[1 if near else 0]
            o[y, x] = (*col, 255)
def inner(o, half):
    """敞开的怀里：胸脯是圆的，往下收一点，再分成三条触手根"""
    R_ = [SK[0], SK[1], (128, 58, 62), SK[2], SK[3], SK[4]]
    for y in range(27, 60):
        v = (y-27)/33; h_ = half*(1-.2*np.sin(min(v*1.5, 1)*math.pi)+.06*v)
        for x in range(80):
            u = (x+.5-39.5)/h_
            if abs(u) > 1: continue
            s = 3.5-1.5*u-.5*v-(1. if u > .72 else 0)-(1.2 if y < 33-3*abs(u) else 0)
            k_ = np.clip((y-43)/6, 0, 1)
            if k_ > 0:                                                    # 三条圆的，中间两道缝越往下越开
                w = (u+1)*1.5; q = w-math.floor(w)-.5; t_ = 3.6-2.6*q-.8*v-.5*math.floor(w); s = lerp(s, t_-(1.6 if abs(q) > .36 and .2 < w < 2.8 else 0), k_)
            o[y, x] = (*R_[int(np.clip(np.floor(s+.5), 0, 5))], 255)
    for x, y in ((35, 37), (36, 37), (38, 42), (35, 43), (41, 36), (42, 41)):
        if half > 6: o[y, x, :3] = SK[4] if x < 40 else SK[3]
def coat(k, side, low=0):
    o = blank(); h, f, c = parts(); f = gaze(f, side, 1 if k > .2 else 0); P1 = ["LLL.", "LLLL", "MLLM", "LLMD", "MMD."]                   # 捏着布边的手
    t = tilt(np.roll(h, 8, 0), .02+.05*side, 0, 1); hat = np.roll(t, -8, 0)
    if k < .2:                                                    # 两只手刚捏住衣襟
        b = blank(); skirt(b, .1, .5, top=43, L=11); lay(b, torso()); lay(o, b); tube(o, bez((47, 36.), (55, 42), (54, 47), (50, 43)), 2.6, 2.2, M.FAR_); tube(o, bez((31., 36.5), (22, 42), (23, 48), (30, 43)), 2.9, 2.3, M.NEAR); glove(o, P1, 31, 40); glove(o, P1, 46, 40, 1, True)
    else:
        half = lerp(3.5, 7, k); flap(o, 39.5+half-1, k, False); flap(o, 39.5-half+1, k, True); inner(o, half); xl, xr = 39.5-lerp(9, 36.5, k), 39.5+lerp(9, 36.5, k); hy = 32
        # 袖子：从肩膀拱着往外，胳膊肘比手高，手在外角上往下捏
        tube(o, bez((46, 32.5), (lerp(54, 55, k), 26), (lerp(60, 70, k), 24.5), (xr-.5, hy-1)), 2.8, 2.2, M.FAR_); tube(o, bez((32, 32.5), (lerp(25, 24, k), 26), (lerp(19, 9, k), 24.5), (xl+.5, hy-1)), 3., 2.3, M.NEAR)
        glove(o, P1, rnd(xl)-1, hy); glove(o, P1, rnd(xr)-3, hy, 1, True)
    lay(o, c); lay(o, np.roll(f, 1, 0)); lay(o, c); lay(o, hat); o = lone(clean(o)); q = (hat[..., 3] > 127) & (o[..., 3] > 127)
    return (np.roll(o, low, 0), np.roll(q, low, 0)) if low else (o, q)
def cells(): return [coat(.1, 0), coat(.45, 0), coat(.8, 0)]+[coat(1., s, l) for l in range(2) for s in (-1, 0, 1)]
if __name__ == "__main__":
    from PIL import Image
    o = Image.new("RGB", (84*5, 76*2), (222, 178, 138)); C_ = cells()
    for i, (a, _) in enumerate(C_):
        im = Image.fromarray(a); o.paste(im, (i%5*84+2, i//5*76+4), im)
        if i == 8: [o.paste((235, 235, 120), (i%5*84+2+x+j%3*9, i//5*76+5+y+j//3*9, i%5*84+2+x+j%3*9+7, i//5*76+5+y+j//3*9+7)) for x, y, w, h in BOX for j in range(8)]
        xs = np.nonzero(a[..., 3].any(0))[0]; print(i, "宽", xs[0], xs[-1], end="; ")
    o.resize((o.width*5, o.height*5), 0).save(sys.argv[1])
