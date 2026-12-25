"""端着一碗热面：身子和手，80×72 的格子，hero.png 第 10 行（cloud_steam/tools/hero_make.py 装进去）。碗不画，每一格写出碗底正中在哪（BOWL），碗口往前歪几格（TIP）。
0～2 端着，身子低 0、1、2 格，碗不跟着沉（站着喘气、走路都用这三格）
3～5 洒了：往前一冲、碗歪出去，往回一收，稳住
6～9 放到脚边：弯腰、半蹲、碗着地、松开手；倒着放就是端起来
10～11 递出去：送到一半、送到头
12～14 仰着头挥手：抬手、往后摆、往前摆
python3 -B carry_sim.py 图.png"""
import sys
from toss_sim import *
from crouch_sim import low
CUP = [".LL....", "LLLL...", "LLMLL..", "MLLLLLL", ".MLMLMD", "..DDDD."]     # 手心朝上捧着：大拇指贴着碗边，指头托在底下
WAVE = [["L.LL..", "LLLLL.", ".LLLLL", ".LLLLM", "..LMD."], ["..LLL.", ".LLLLL", "LLLLLM", ".LLLMD", "..MMD."], ["..LL.L", ".LLLLL", "LLLLL.", "MLLLL.", ".DML.."]]
BOWL = [(58, 48), (58, 48), (58, 49), (64, 49), (55, 46), (57, 48), (62, 54), (64, 60), (65, 65), (65, 65), (62, 48), (67, 47)]
TIP = [0, 0, 0, 3, -2, 0, 0, 0, 0, 0, 0, 0]
WHITE, GOLD, AMBER, PUPIL = (236, 217, 178), (245, 201, 92), (220, 150, 50), (30, 20, 36)
def gaze(f, side, down=1):
    """眼珠往哪边：side -1 左 0 正 1 右；down = 往下看，上眼皮盖下来一行，瞳孔落到底"""
    f = f.copy()
    for x0 in (34, 43):
        p = x0+[0, 1, 3][side+1]
        for y in (20, 21, 22):
            for x in range(x0, x0+4):
                if not f[y, x, 3]: continue
                pup = x == p or side == 0 and x == p+1; f[y, x, :3] = (SK[1] if y == 20 else PUPIL if pup else AMBER if y == 22 else GOLD) if down else (SK[0] if y == 20 else PUPIL if pup else AMBER if y == 22 else GOLD)
        for x in range(x0, x0+4): f[23, x, :3] = SK[1] if down and f[23, x, 3] else f[23, x, :3]
    return f
def wide(f):
    """眼睛一下睁圆，嘴张着"""
    f = f.copy()
    for x0 in (34, 43): f[19, x0:x0+4, :3] = SK[0]; f[20:24, x0:x0+4, :3] = GOLD; f[20, x0:x0+4, :3] = WHITE; f[21:23, x0+2:x0+4, :3] = PUPIL; f[23, x0:x0+4, :3] = AMBER
    f[25:27, 39:42, :3] = SK[0]; return f
def plug(o, most=14):
    """胳膊和身子中间漏出来的小窟窿，不到 14 格的补成大衣的暗色"""
    e = o[..., 3] < 128; seen = np.zeros_like(e)
    for y, x in np.argwhere(e):
        if seen[y, x]: continue
        st, all_, edge = [(y, x)], [], False; seen[y, x] = True
        while st:
            a, b = st.pop(); all_.append((a, b))
            for p, q in ((a-1, b), (a+1, b), (a, b-1), (a, b+1)):
                if not (0 <= p < 72 and 0 <= q < 80): edge = True
                elif e[p, q] and not seen[p, q]: seen[p, q] = True; st.append((p, q))
        if not edge and len(all_) < most:
            for a, b in all_: o[a, b] = (*G[1], 255)
    return o
def lean(sl, low, look_, hat, arms, ph=.1, spread=.45, nod=0, hx=0, hands=None, sq=()):
    """往前歪 sl、沉 low 格的身子。arms = (远处的胳膊, 近处的胳膊)，两头自己给；hands(o, 哪只) 画手"""
    o = blank(); sh = lambda y: max(PIV-y, 0)*sl; h, f, c = parts(); f = look_(f); t = tilt(np.roll(h, 8, 0), *hat); D_ = lambda z: np.roll(z, low, 0); U_ = lambda z: D_(up(z, -sl, PIV, sq)); H_ = lambda z, d: np.roll(level(z, -sl, PIV), (low+len(sq)+nod+d, hx), (0, 1))
    b = blank(); skirt(b, ph, spread, top=43, L=11); lay(b, torso()); dn = low+len(sq); fs, ns = (46+sh(37), 38.+dn), (31+sh(38), 38.5+dn); far, near = bez(fs, *arms[0]), bez(ns, *arms[1])
    tube(o, far, 2.7, 2.2, M.FAR_); lay(o, U_(b)); lay(o, H_(f, 0)); lay(o, U_(c)); q = blank(); tube(q, far, 2.6, 2.2, M.FAR_); q[:, :rnd(fs[0])+1] = 0; lay(o, q); hands(o, 1); hat_ = H_(t, -8); lay(o, hat_)      # 小臂在大衣前头，肩膀那头还在大衣后头
    tube(o, near, 2.9, 2.3, M.NEAR); hands(o, 0); o = plug(lone(clean(o))); return o, (hat_[..., 3] > 127) & (o[..., 3] > 127)
def cup(at, elbow=0):
    """两只手从底下托住碗，胳膊弯着"""
    bx, by = at; far = ((52, by-6), (bx-5, by-1), (bx+5, by-2)); near = ((23-elbow, by-3), (28-elbow, by+7), (bx-10, by+2))
    def hands(o, w): glove(o, CUP, bx+2, by-3, 1, True) if w else glove(o, CUP, bx-9, by-3)
    return (far, near), hands
def carry(n):
    a, h = cup(BOWL[n]); return lean(.03, n, lambda f: gaze(f, 1), (.05, 0, 0), a, ph=.1+.04*n, hands=h, nod=1)
def spill(n):
    a, h = cup(BOWL[3+n], [-3, 3, 1][n]); return lean([.16, -.10, .0][n], [1, 1, 1][n], [wide, wide, lambda f: gaze(f, 1)][n], [(.10, 0, -1), (-.14, 0, -2), (.03, 0, 0)][n], a, ph=[.3, .3, .12][n], spread=.6, hands=h, nod=[1, 0, 1][n])
def down(n):
    """放到脚边：0 弯腰 1 半蹲 2 碗着地 3 松手"""
    bx, by = BOWL[6+n]; look_ = lambda f: gaze(f, 1)
    if n == 0: a, h = cup((bx, by)); return lean(.24, 1, look_, (.12, 0, 0), a, ph=.15, hands=h, nod=2, hx=1, sq=(36, 39, 45, 47))
    if n < 3:
        far = ((51, by-6), (bx-6, by-4), (bx+5, by-3)); near = ((25, by-4), (36, min(by+4, 64)), (bx-10, min(by, 63)))
        def hands(o, w): glove(o, CUP, bx+2, by-4, 1, True) if w else glove(o, CUP, bx-9, by-4)
    else:
        far = ((50, 57), (55, 60), (57, 56)); near = ((27, 60), (40, 66), (48, 60))
        def hands(o, w): glove(o, O, 55, 51, 1) if w else glove(o, O, 46, 55)
    return low(0, [None, 20, 30, 29][n], look_, (far, near), hands)
def give(n):
    a, h = cup(BOWL[10+n], [-2, -5][n]); return lean([.10, .18][n], [0, 1][n], lambda f: gaze(f, 1, 0), [(.06, 0, 0), (.08, 0, 0)][n], a, ph=.15, hands=h)
def wave(n):
    """仰着头，近处的手举到帽子边上挥。胳膊肘弯着往外"""
    sl = .05; sh = lambda y: -max(PIV-y, 0)*sl; U_ = lambda z: up(z, sl, PIV); o = blank(); _, _, c = parts(); h, f = looking(2); t = tilt(np.roll(h, 8, 0), -.16, -3, 1); b = blank(); skirt(b, .1, .5, top=43, L=11); lay(b, torso()); s1, s0 = (46+sh(37), 37.5), (31+sh(38), 38.)
    hx, hy = [(15, 33), (9, 24), (16, 22)][n]; el = [(17, 47), (12, 44), (13, 44)][n]
    tube(o, bez(s1, (52, 43), (52, 48), (46, 49)), 2.7, 2.2, M.FAR_); lay(o, U_(b)); lay(o, level(f, sl, PIV)); lay(o, U_(c)); hat = np.roll(level(t, sl, PIV), -8, 0); lay(o, hat); q = blank(); tube(q, bez(s1, (53, 43), (53, 49), (46, 49)), 2.6, 2.2, M.FAR_); q[:, :46] = 0; lay(o, q); glove(o, PRESS, 41, 47, 1, True)
    tube(o, bez(s0, (el[0]+4, el[1]+3), (el[0]-3, el[1]), (hx+3, hy+6)), 2.9, 2.3, M.NEAR); glove(o, WAVE[[1, 0, 2][n]], hx, hy); o = lone(clean(o)); return o, (hat[..., 3] > 127) & (o[..., 3] > 127)
def cells(): return [carry(n) for n in range(3)]+[spill(n) for n in range(3)]+[down(n) for n in range(4)]+[give(n) for n in range(2)]+[wave(n) for n in range(3)]
if __name__ == "__main__":
    from PIL import Image
    v = Image.open("../../热面/碗.png").convert("RGBA").crop((0, 0, 22, 18)); w = Image.open("../../热面/碗.png").size; o = Image.new("RGB", (80*8, 78*2), (222, 178, 138))
    for i, (a, _) in enumerate(cells()):
        X, Y = i%8*80, i//8*78+4; im = Image.fromarray(a); o.paste(im, (X, Y), im)
        if i < 12: o.paste(v, (X+BOWL[i][0]-9, Y+BOWL[i][1]-17), v)
        print(i, "高", 66-np.nonzero(a[..., 3].any(1))[0][0], end="; ")
    o.resize((o.width*4, o.height*4), 0).save(sys.argv[1])
