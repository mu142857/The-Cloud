"""仰着往后拽布包：两只手攥着布角，人往后倒。80×72，hero.png 第 28 行 8～13；触手是 hero_body.gd 现算的。
0 攥住 1 绷紧 2 仰到底 3 松了一截，一趔趄 4 再仰到底，更低更斜 5 整只出来，一屁股坐下，抱着
过渡：6 倒到一半（第 28 行 14，接 2）7 倒到一半（第 27 行 14，接 4）8 正往下跌（第 23 行 14，接 5）。手已经在下一格的地方，布不用另画
hand(n) 近处那只手和半截袖子，盖在布的前头。手心在 AT，布角的尖就画到这一点。y 按脚底在第 66 行算，装进 hero.png 以后往下 4 行
python3 -B yank_sim.py 图.png"""
import sys
from tired_sim import *
AT = [(50, 42), (46, 43), (38, 45), (43, 43), (34, 48), (42, 47), (38, 45), (34, 48), (42, 47)]          # 从脚心在第 38 列算
BACK = [2, 4, 9, 7, 11, 4, 7, 9, 8]                                                 # 脚不动，身子往后撤几格（look_hero.gd 挪）；格子里的手就得往前画这么多
def move(z, dy, dx):
    """挪一挪，出了格子的不从另一头冒出来"""
    q = np.pad(z, ((20, 20), (20, 20), (0, 0))); return np.roll(q, (dy, dx), (0, 1))[20:92, 20:100]
def at(n): return AT[n][0]+BACK[n], AT[n][1]
def shut_hard(f):
    """闭着眼使劲：眼睛挤成一道，嘴咧着咬牙"""
    f = V.strain(f)
    for x0, x1 in ((31, 38), (41, 47)):
        for x in range(x0, x1):
            for y in (20, 21, 22, 23):
                if f[y, x, 3]: f[y, x, :3] = SK[2] if y != 22 else SK[0]
    for x in range(36, 45):
        for y, c in ((25, SK[0]), (26, (236, 217, 178) if x not in (36, 39, 42) else SK[0]), (27, (206, 178, 142) if x not in (36, 39, 42, 44) else SK[0]), (28, SK[0] if 37 < x < 43 else SK[1])):
            if f[y, x, 3]: f[y, x, :3] = c
    return f
#        往后仰 低头 往后挪 往下 脸                        帽子          下摆飘
POSE = [(.00, 1, 0, 0, lambda f: gaze(f, 1, 1), (.02, 0, 0), .10),
        (.11, 1, 0, 2, lambda f: narrow_(gaze(f, 1)), (-.03, 0, 0), .18),
        (.30, 1, 0, 4, V.strain, (-.12, -3, 0), .30),
        (.13, 1, 0, 1, lambda f: wide(gaze(f, 1, 1)), (.10, 1, -1), .35),
        (.38, 1, 0, 8, shut_hard, (-.16, -4, 1), .36),
        (.06, 1, -2, 12, lambda f: gaze(f, 1, 1), (.06, 0, 0), .30),
        (.20, 1, 0, 3, lambda f: narrow_(gaze(f, 1)), (-.08, -2, 0), .26),
        (.24, 1, 0, 5, V.strain, (-.10, -2, 0), .30),
        (.30, 1, 0, 10, lambda f: wide(gaze(f, 1, 1)), (.02, 0, -2), .50)]
def arms(n):
    sl, nod, hx, dn = POSE[n][:4]; sh = lambda y: -max(PIV-y, 0)*sl; x, y = at(n); fs = (46+sh(37)+hx, 38.+dn); ns = (31+sh(38)+hx, 38.5+dn)
    w = (x-3, y+1); el = (ns[0]-3.5, max(ns[1]+9, y+3.5)); fe = (fs[0]+.5, y+5)     # 手攥在胸口下头，肘子夹在身子两边，前臂横着；仰得越多手离肚子越近
    if n in (5, 8):                                                             # 抱在怀里
        mid = lambda a, b, u, d: (a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u+d); k = 3 if n == 5 else 6; w = (x-3, y+2)
        return bez(fs, mid(fs, w, .3, k), mid(fs, w, .7, k), (x, y+2)), bez(ns, mid(ns, w, .2, k*1.7), mid(ns, w, .95, k*1.5), w)
    bend = lambda s_, e, h, m: bez(s_, (s_[0]-m, s_[1]+4), (e[0]-1, e[1]), e)[:-1]+bez(e, (e[0]+3, e[1]+1.5), (h[0]-5, h[1]+1), h)
    return bend(fs, fe, (x, y+1), 0), bend(ns, el, w, 2)
def yank(n):
    sl, nod, hx, dn, face, hat, ph = POSE[n]; o = blank(); h, f, c = parts(); f = face(f); mv = lambda z, d=0: move(z, dn+d, hx); U_ = lambda z: mv(up(z, sl, PIV)); H_ = lambda z, d: mv(level(z, sl, PIV), nod+d)
    b = blank(); skirt(b, ph, .5, top=43, L=11); lay(b, torso()); fa, ne = arms(n); x, y = at(n)
    tube(o, fa, 2.7, 2.2, M.FAR_); lay(o, U_(b)); lay(o, H_(f, 0)); lay(o, U_(c)); hat_ = H_(tilt(np.roll(h, 8, 0), *hat), -8); lay(o, hat_)
    q = blank(); tube(q, fa, 2.6, 2.2, M.FAR_); q[:, :rnd(fa[0][0])+3] = 0; lay(o, q); glove(o, FIST, x-1, y-4, 1); tube(o, ne, 2.9, 2.3, M.NEAR); glove(o, FIST, x-3, y-2); o = plug(lone(clean(o))); return o, (hat_[..., 3] > 127) & (o[..., 3] > 127)
def hand(n):
    o = blank(); _, ne = arms(n); x, y = at(n); tube(o, ne[6:], 2.6, 2.3, M.NEAR); glove(o, FIST, x-3, y-2); return clean(o)
def cells(): return [yank(n) for n in range(9)]
if __name__ == "__main__":
    from PIL import Image
    Z = 5; o = Image.new("RGB", (3*80, 6*72), (222, 178, 138))
    for i, (a, _) in enumerate(cells()):
        for j, q in enumerate((a, hand(i))): q = Image.fromarray(move(q, 0, -BACK[i]).astype(np.uint8)); o.paste(q, (i%3*80, (i//3*2+j)*72), q); o.putpixel((i%3*80+AT[i][0], (i//3*2+j)*72+AT[i][1]), (0, 160, 255))
    o.resize((o.width*Z, o.height*Z), 0).save(sys.argv[1])
