"""推不动：两只手掌平贴在东西上，身子压上去，使两下劲，松下来。80×72，hero.png 第 29 行。触手（后腿蹬开）是 hero_body.gd 现算的。
齐胸 0 手搭上 1 压上去 2、3 使足了劲，来回换 4 松下来喘　齐膝 5～9 一样　齐眉 10～14 一样，往斜上方顶
手掌的右边沿十五格都在第 EDGE 列，东西的面就贴着这一列；画的时候整格要往下放 DROP 格（b.tuck 是负的 DROP），手掌离脚底一直是 HIGH 那么高
python3 -B stuck_sim.py 图.png"""
import sys
from tired_sim import *
EDGE = 67
DROP = [0, 1, 3, 4, 1, 7, 8, 9, 10, 7, 0, 1, 3, 4, 1]
HIGH = [(33, 22), (14, 6), (47, 37)]                                        # 远处、近处那只手掌正中离脚底几格：齐胸、齐膝、齐眉。脚底在第 66 行
def clench(f):
    """咬着牙又往上顶一口：眼睛还眯着，嘴咧大一圈，腮帮子鼓起来，颧骨下挤出一道褶"""
    f = V.strain(f)
    def dot(x, y, c):
        if f[y, x, 3]: f[y, x, :3] = c
    for x in range(36, 45): dot(x, 24, SK[1]); dot(x, 25, SK[0]); dot(x, 26, (236, 217, 178) if x not in (36, 39, 42) else SK[0]); dot(x, 27, (206, 178, 142) if x not in (36, 39, 42, 44) else SK[0]); dot(x, 28, SK[0] if 37 < x < 43 else SK[1])
    for x, y in ((34, 25), (34, 26), (35, 27)): dot(x, y, SK[4])
    return f
#        往前压 点头 往前挪 脸                                       帽子        下摆飘 
POSE = [(.10, 1, 1, lambda f: gaze(f, 1, 1), (.04, 0, 0), .15),
        (.20, 1, 1, lambda f: narrow_(gaze(f, 1)), (.07, 0, 0), .25),
        (.36, 2, 0, V.strain, (.10, 1, -1), .42),
        (.42, 2, -1, clench, (.13, 1, -1), .50),
        (.14, 3, 1, lambda f: puff(f, closed), (.12, 0, 0), .20),
        (.20, 2, 0, lambda f: gaze(f, 1, 1), (.07, 0, 0), .20),
        (.36, 2, 1, lambda f: narrow_(gaze(f, 1)), (.09, 0, 0), .30),
        (.44, 2, -1, V.strain, (.11, 1, -1), .45),
        (.49, 2, -2, clench, (.14, 1, -1), .52),
        (.24, 3, 0, lambda f: puff(f, closed), (.10, 0, 0), .25),
        (.06, 0, 0, lambda f: gaze(f, 1, 0), (.0, 0, 0), .15),
        (.15, 1, 0, lambda f: narrow_(gaze(f, 1, 0)), (.03, 0, 0), .25),
        (.27, 2, -2, V.strain, (.06, 0, 0), .40),
        (.32, 2, -3, clench, (.08, 0, 0), .48),
        (.12, 3, 0, lambda f: puff(f, closed), (.10, 0, 0), .20)]
def stuck(n):
    sl, nod, hx, face, hat, ph = POSE[n]; low = n//5 == 1; high = n > 9; o = blank(); sh = lambda y: max(PIV-y, 0)*sl; h, f, c = parts(); f = face(f); U_ = lambda z: up(z, -sl, PIV)
    H_ = lambda z, d: np.roll(level(z, -sl, PIV), (nod+d, hx), (0, 1)); t = tilt(np.roll(h, 8, 0), *hat); b = blank(); skirt(b, ph, .5, top=43, L=11); lay(b, torso())
    fy, ny = (66-DROP[n]-k for k in HIGH[n//5]); px = EDGE-5; fs, ns = (46+sh(37), 38.), (31+sh(38), 38.5)
    dip = [15, 17, 18, 18, 16, 8, 9, 9, 9, 9, 17, 18, 19, 19, 18][n]                      # 胳膊肘往下坠多少：越压得近弯得越厉害
    fa = bez(fs, (fs[0]+(px-fs[0])*.35, max(fs[1], fy)+dip*.7), (px-6, fy+dip*.75), (px+1, fy+4)); ne = bez(ns, (ns[0]-8, ns[1]+13), (px-17, ny+4), (px, ny+4)) if low else bez(ns, (ns[0]-5, ns[1]+dip*.8), (px-15, min(ny+dip, 60-DROP[n])), (px, ny+4))
    if high:                                                          # 肘沉在胸口高，小臂立起来往上顶，别伸直斜举
        fa = bez(fs, (fs[0]+8, fs[1]+6), (px-6, fy+24), (px, fy+4)); ne = bez(ns, (ns[0]+12, ns[1]+13), (px+3, ny+23), (px, ny+4))
    far = blank(); tube(far, fa, 2.7, 2.2, M.FAR_); lay(o, far); lay(o, U_(b)); lay(o, H_(f, 0)); lay(o, U_(c)); hat_ = H_(t, -8); lay(o, hat_)
    q = blank(); tube(q, fa, 2.6, 2.2, M.FAR_); q[:, :rnd(fs[0])+4] = 0; q[:rnd(fs[1])] = 0; lay(o, q); glove(o, P.PALM, px, fy-3, 1)
    tube(o, ne, 2.9, 2.2, M.NEAR); glove(o, P.PALM, px, ny-3); o = plug(lone(clean(o))); return o, (hat_[..., 3] > 127) & (o[..., 3] > 127)
def cells(): return [stuck(n) for n in range(15)]
HALF_LOW = [1, 6, 1, 3]                                                       # half() 每一格衣摆低几格
def half():
    """手伸到一半，放第 28 行 4～7：4 齐胸 5 齐膝 6 齐眉，抬上去、收回来都用；7 两只手快放回身边了"""
    W1 = lambda f: narrow_(gaze(f, 1))
    down = lambda q: tuple(np.roll(z, 3, 0) for z in q)                      # 蹲着的那格整个往下放三行
    return [pose(W1, low_=1, sl=.09, far=(P.PALM, 58, 30, (53, 48), (57, 42)), near=(FIST, 54, 41, (24, 49), (42, 54)), hx=1, hat=(.03, 0, 0), nod=1),
            down(pose(W1, low_=3, sl=.20, far=(P.PALM, 60, 42, (55, 45), (58, 50)), near=(FIST, 55, 50, (23, 50), (38, 59)), hx=2, hat=(.06, 0, 0), nod=1)),
            pose(lambda f: gaze(f, 1, 0), low_=1, sl=.05, far=(P.PALM, 59, 27, (53, 49), (62, 47)), near=(FIST, 53, 35, (36, 54), (55, 52)), hx=1, hat=(.0, 0, 0)),
            pose(lambda f: gaze(f, 1, 0), low_=3, sl=.05, far=(FIST, 53, 46, (52, 43), (55, 48)), near=(FIST, 36, 50, (22, 47), (26, 55)), hx=1, hat=(.02, 0, 0), nod=1)]
if __name__ == "__main__":
    from PIL import Image
    Z = 5; o = Image.new("RGB", (5*72, 3*76), (222, 178, 138))
    for i, (a, _) in enumerate(cells()):
        q = Image.fromarray(a.astype(np.uint8)); x, y = i%5*72, i//5*76; w = Image.new("RGB", (8, 60), (150, 106, 70)); o.paste(w, (x+EDGE-8+1, y+14)); o.paste(q.crop((8, 0, 80, 72-DROP[i])), (x, y+DROP[i]), q.crop((8, 0, 80, 72-DROP[i]))); e = np.nonzero(a[..., 3])[1].max(); print(i, "最右", e, end="　")
    o.resize((o.width*Z, o.height*Z), 0).save(sys.argv[1])
