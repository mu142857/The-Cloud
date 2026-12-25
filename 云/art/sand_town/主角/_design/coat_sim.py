"""站着把大衣往两边拉开看里子，80×72 的格子，由 cloud_steam/tools/hero_make.py 装进 hero.png。
body(0～2) 捏住衣襟、拉开一半、快拉满，连着头；body(3～6) 全开，没有头，衣摆荡一圈四格，里子不动，挂的东西不会抖
head(0～4) 低头：正中、往左看、往右看、摇头往左、摇头往右，盖在全开的身子上
RECT = 里子上能挂东西的正框（列、行、宽、高；左片、右片）；每格的四个角由 corners() 算，写在 ../大衣里子.json
python3 -B coat_sim.py 图.png    python3 -B coat_sim.py ../大衣里子.json"""
import sys
from carry_sim import *
LIN = [(44, 21, 29), (62, 29, 35), (80, 38, 41), (98, 49, 48), (118, 62, 56)]      # 里子：暗的红褐
VEST = [(56, 43, 42), (82, 66, 57), (108, 89, 72), (134, 112, 88), (158, 135, 105)]; BRASS = [(84, 48, 38), (128, 74, 44), (214, 160, 78)]      # 背心是旧麻色，跟红褐的里子、绿的面子都分得开
MID = 39.5; REACH = 34.5                                         # 身子正中；全开时衣襟外沿离正中多远
RECT = [(9, 36, 24, 26), (47, 36, 24, 26)]
def top_at(u, k): return 30.5+4.*u+3.3*k*np.sin(np.clip(u, 0, 1)*math.pi)-.6*u*u            # 上沿：从领口斜下来，肩膀和手中间坠着
def flap(o, k, near, ph):
    """一片拉开的里子。u = 0 挨着身子，1 = 手捏着的外沿"""
    sg = -1 if near else 1; out = lerp(8, REACH, k); i0 = 5.
    for x in range(80):
        d = (x+.5-MID)*sg
        if d < i0: continue
        u = (d-i0)/(out-i0)
        if u > 1.12: continue
        top = top_at(u, k); low = 62.2+1.2*k*np.sin(np.clip(u, 0, 1)*math.pi)+1.1*k*np.sin(u*9+ph+(0 if near else 1.1))
        for y in range(rnd(top), rnd(low)+1):
            v = (y-top)/(low-top); e = out-np.sin(v*math.pi)*.7*k-1.*k*v+(.9*k*np.sin(ph+v*3) if v > .55 else 0)      # 外沿：手底下往里兜一点，下头荡
            if d > e: continue
            w = e-d; t_ = y-top; q = t_-1.6*np.sin(np.clip(u, 0, 1)*math.pi)                                             # 坠着的褶：一道一道兜着，越往下越散
            s = 2.25-.5*u-.55*v+(.55 if near else 0.)
            s += (.9 if 3 < q < 5.4 else -.9 if 5.4 <= q < 8 else .55 if 10 < q < 12 else -.45 if 12 <= q < 14 else 0)*np.sin(np.clip(u*1.1, 0, 1)*math.pi)**.6
            f = np.sin(u*8.6+v*.9+(.5 if near else 2.)); s += (.75 if f > .72 else -.8 if f < -.78 else 0)*np.clip((v-.42)*3, 0, 1)     # 底下是竖的褶
            if t_ < 1.5: s -= .9
            if d-i0 < 3: s -= 1.1                                             # 背心投在布上的影子
            col = LIN[int(np.clip(np.floor(s+.5), 0, 4))]
            if w < 2.5: col = G[([4, 3, 2] if near else [3, 2, 1])[min(int(w), 2)]]      # 翻过来的面子边
            elif low-y < 1.6: col = G[(3 if f > .3 else 2) if near else (2 if f > .3 else 1)]
            o[y, x] = (*col, 255)
        for y in range(rnd(top)-1, rnd(top)+1):                               # 上沿也有一道面子边
            if u <= 1: o[y, x] = (*G[(4 if near else 3) if y < rnd(top) else (2 if near else 1)], 255)
def vest(o):
    """背心：胸前鼓、腰收，扣子扣好，底下两个尖角；再往下是触手根"""
    for y in range(28, 63):
        v = (y-28)/26; hw = 6.9-1.*np.sin(np.clip(v*1.2, 0, 1)*math.pi)+(.5 if y > 50 else 0)
        for x in range(30, 50):
            u = (x+.5-MID)/hw
            if abs(u) > 1: continue
            hem = 52.5+2.6*(1-abs(abs(u)-.45)/.55)-(1.5 if abs(u) < .1 else 0)
            if y > hem:                                                       # 三条触手根
                q = (u+1)*1.5; r = q-math.floor(q)-.5; s = 3.1-2.4*r-.5*math.floor(q)-(1.5 if abs(r) > .36 and .2 < q < 2.8 else 0)-(1.3 if y < hem+2 else 0); col = [SK[0], SK[1], (128, 58, 62), SK[2], SK[3], SK[4]][int(np.clip(np.floor(s+.5), 0, 5))]
            else:
                s = 2.7-1.5*u-.8*v+(.5 if abs(u+.45) < .18 else 0)-(.9 if abs(u) > .8 else 0)-(1. if y < 33 else 0)
                if abs(y-46-(x-MID)*.1) < .8 and abs(u) > .15: s -= .9                                                     # 腰上一道褶
                if hem-y < 1.2: s -= 1
                col = VEST[int(np.clip(np.floor(s+.5), 0, 4))]
                if y < 38 and abs(abs(x+.5-MID)-(38-y)*.6) < .7: col = VEST[0 if x > 39 else 1]                              # 两片前襟叠在一起的领边，扣到脖子
                if 38 <= y < hem-1 and x == 41: col = VEST[max(0, VEST.index(col)-1)]                                         # 门襟压着的一道
            o[y, x] = (*col, 255)
    for y in (35, 39, 43, 47, 51): o[y, 39, :3] = BRASS[2]; o[y, 40, :3] = BRASS[1]; o[y+1, 39:41, :3] = VEST[0]
    for x, y in ((41, 44), (42, 45), (43, 45), (44, 45), (45, 44)): o[y, x, :3] = BRASS[1] if x < 44 else BRASS[0]          # 表链，一头扣在扣子上
HOLD = ["LLL.", "LLLL", "MLLM", "LLMD", "MMD."]                   # 揪着布边的手
def sleeve(o, ps, r0, r1, cols, fill):
    """只有袖子的胳膊：tube 收尾那一截是袖口的红，这儿看不见袖口，换回袖子的颜色"""
    q = blank(); tube(q, ps, r0, r1, cols)
    for z in M.CUFF: q[(q[..., 3] > 0) & (q[..., :3] == z).all(-1), :3] = fill
    lay(o, q)
def closed(f):
    """闭着眼：眼窝填回皮肤，各一道往下弯的眼皮线"""
    f = f.copy()
    for x0 in (33, 42):
        for y in range(20, 24): f[y, x0+1:x0+5, :3] = SK[2] if y < 23 else SK[1]
        for i, dy in enumerate((0, 1, 2, 2, 1, 0)): f[21+dy, x0+i, :3] = SK[0]
        f[19, x0:x0+6, :3] = SK[0]
    return f
def body(n, no_=None):
    """no_ = 3、4：n 是 0 的那格，换成闭着眼摇头的脸"""
    o = blank(); _, _, c = parts(); no = np.zeros((72, 80), bool)
    if n == 0:
        b = blank(); skirt(b, .1, .5, top=43, L=11); lay(b, torso()); lay(o, b); tube(o, bez((47, 36.), (55, 42), (54, 47), (50, 43)), 2.6, 2.2, M.FAR_); tube(o, bez((31., 36.5), (22, 42), (23, 48), (30, 43)), 2.9, 2.3, M.NEAR); glove(o, HOLD, 31, 40); glove(o, HOLD, 46, 40, 1, True)
    else:
        k = [0, .42, .8, 1, 1, 1, 1][n]; ph = (n-3)*math.pi/2 if n > 2 else 0; out = lerp(8, REACH, k); hy = rnd(lerp(39, 35, k))
        # 胳膊在衣襟后头：肩膀下来，肘朝下、在外沿外头露出一截，小臂再往上回到手里
        ex = min(out+3.4, 36.3); ey = 50
        sleeve(o, bez((47, 34), (lerp(52, 60, k), 42), (MID+ex-1, ey+5), (MID+ex, ey-3)), 2.8, 2.5, M.FAR_, G[1]); sleeve(o, bez((32, 34), (lerp(27, 19, k), 42), (MID-ex+1, ey+5), (MID-ex, ey-3)), 3., 2.6, M.NEAR, G[3])
        q = blank(); tube(q, bez((MID+ex, ey-2), (MID+ex+.6, ey-6), (MID+out+2.4, hy+7), (MID+out+.6, hy+3)), 2.5, 2.1, M.FAR_); lay(o, q); q = blank(); tube(q, bez((MID-ex, ey-2), (MID-ex-.6, ey-6), (MID-out-2.4, hy+7), (MID-out-.6, hy+3)), 2.6, 2.2, M.NEAR); lay(o, q)
        flap(o, k, False, ph); flap(o, k, True, ph); vest(o)
        # 肩膀：袖山从领子底下圆着下来
        sleeve(o, bez((45, 32), (48, 31.4), (51, 32), (lerp(52, 54, k), 34.5)), 2.3, 1.7, M.FAR_, G[2]); sleeve(o, bez((33.5, 32), (31, 31.2), (27, 31.8), (lerp(26, 24, k), 34.5)), 2.5, 1.8, M.NEAR, G[3])
        glove(o, HOLD, rnd(MID-out)-2, hy); glove(o, HOLD, rnd(MID+out)-2, hy, 1, True)
    lay(o, c)
    if n < 3: h, m = head(no_ or 0, n == 0); lay(o, h); lay(o, c) if n == 0 else None; lay(o, h) if n else None; no = m
    o = plug(lone(clean(o))); return o, no & (o[..., 3] > 127)
def head(n, up_=False):
    """0 正中 1 左 2 右 3、4 摇头"""
    h, f, _ = parts(); side = [0, -1, 1, -1, 1][n]; f = closed(f) if n > 2 else gaze(f, side, 0 if up_ else 1); dx = [0, -1, 1, -2, 2][n]; dy = 0 if up_ else 2
    if n > 2: f[25, 38:44, :3] = SK[0]; f[26, 37, :3] = f[26, 44, :3] = SK[0]            # 嘴角往下撇
    t = tilt(np.roll(h, 8, 0), .03+[0, -.05, .05, -.05, .04][n], 0, 0); o = blank(); lay(o, np.roll(f, (dy, dx), (0, 1))); hat = np.roll(t, (dy-8, dx), (0, 1)); lay(o, hat); o[30+dy:] = 0; return o, (hat[..., 3] > 127)
def corners(n):
    """第 n 格两片里子的四个角：里上、外上、外下、里下。从脚底正中量，左是负、上是负，朝右站"""
    k = [0, .42, .8, 1, 1, 1, 1][n]; out = lerp(8, REACH, k)-3.5; y0 = lambda u: rnd(top_at(u, k))+2; m = MID-38
    if n > 2: q = [(7.5, y0(0)), (30.5, 36), (30.5, 61), (7.5, 61)]
    else: q = [(7.5, y0(0)), (out, y0(.95)), (out-k, 61), (7.5, 61)]
    return [[[rnd(m+sg*x-(sg < 0)), y-66] for x, y in q] for sg in (-1, 1)]
def cells(): return [body(n) for n in range(7)]
def heads(): return [head(n) for n in range(5)]+[body(0, 3), body(0, 4)]      # 后两格：大衣合上了，摇头
if __name__ == "__main__" and sys.argv[1].endswith(".json"):
    import json
    J = {"_说明": "coat_sim.py 出的，别手改。拉开大衣，里子上能挂东西的地方。单位是像素，从脚底正中量，左、上是负；写的是她朝右站，朝左就左右翻过来。四角的次序：里上、外上、外下、里下。全开的四格一模一样，挂着的东西不会抖",
         "正框_左上角和宽高": {"左片": [RECT[0][0]-38, RECT[0][1]-66, *RECT[0][2:]], "右片": [RECT[1][0]-38, RECT[1][1]-66, *RECT[1][2:]]},
         "每格": [{"hero.png 第几列第几行": [n, 11], "哪一格": ["捏住衣襟，里子还看不见", "拉开一半", "快拉满", "全开 1", "全开 2", "全开 3", "全开 4"][n], **({} if n == 0 else dict(zip(("左片四角", "右片四角"), corners(n))))} for n in range(7)]}
    open(sys.argv[1], "w", encoding="utf8").write(json.dumps(J, ensure_ascii=False, indent=1)+"\n")
elif __name__ == "__main__":
    from PIL import Image
    B = cells(); H_ = heads(); o = Image.new("RGB", (84*4, 76*3), (222, 178, 138)); L = [B[0][0], B[1][0], B[2][0]]
    for i in range(3, 7): a = B[i][0].copy(); lay(a, H_[[0, 1, 2, 3][i-3]][0]); L.append(a)
    a = B[3][0].copy(); lay(a, H_[4][0]); L.append(a); a = B[3][0].copy(); lay(a, H_[0][0])
    for x, y, w, h in RECT: a[y:y+h, x:x+w, :3] = a[y:y+h, x:x+w, :3]//2+np.array((120, 120, 50), np.uint8)
    L.append(a)
    for i, a in enumerate(L): im = Image.fromarray(a); o.paste(im, (i%4*84+2, i//4*76+4), im); xs = np.nonzero(a[..., 3].any(0))[0]; print(i, "宽", xs[0], xs[-1], end="; ")
    o.resize((o.width*6, o.height*6), 0).save(sys.argv[1])
