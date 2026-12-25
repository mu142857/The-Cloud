"""手里有事的时候被飞碟照到：脖子缩进领子、帽檐压低、眼睛睁圆，腾出一只手按帽子，别的照旧。
走绳子腾近处那只，推东西、抱东西腾远处那只；两只手都拽着、捧着的只缩头。rows(cell) 返回 3 行 × 15 格 = hero.png 第 22、23、24 行，24 行是先缩头、手还没抬的那 0.1 秒；head(cell) = 爬梯子用的头，第 1 行第 14 格"""
import numpy as np
from shy_sim import GOLD, PUPIL, sleeves, mirror, parts, wide, down, over, plug, top_of
FAR = np.array([(0x24, 0x3a, 0x3e), (0x1c, 0x2c, 0x36), (0x25, 0x3b, 0x40), (0x1b, 0x2a, 0x35), (0x14, 0x1c, 0x2a), (0x32, 0x50, 0x4c)])
def is_(c, L): return (np.abs(c[..., None, :3].astype(int) - L).sum(-1) == 0).any(-1)
def pale(c): return (c[..., :3].min(-1) > 105) & (c[..., 3] == 255)
def cuff(c): r = c[..., :3].astype(int); return (r[..., 0] > r[..., 1] * 1.6) & (r[..., 0] > 60) & (c[..., 3] == 255)
Y, X = np.mgrid[:76, :80]
def lean(c):
    """帽子最左边比站着偏几格"""
    return int(np.nonzero((c[..., 3] == 254).any(0))[0][0]) - 23
def shy(c, stand):
    d, e = top_of(c), lean(c); f, _, _ = parts(stand); _, h, b = parts(c); 
    best = (-1, None)
    for q in (0, -1, -2, -3, -4, -5, -6):                                                                        # 帽子歪着压下来会盖住一只眼睛：脸往后让一两格，直到两只都露出来
        for k in (3, 4):
            o = plug(over(np.roll(down(wide(f, 0), d + k), e + q, 1), b, down(h, 4))); gold = (o[..., 0] > 200) & (o[..., 1] > 130) & (o[..., 2] < 100) & (Y < d + 33); n = min(gold[:, :42 + e + q].sum(), gold[:, 42 + e + q:].sum())
            if n > best[0]: best = (n, o)
            if n >= 7: return o
    o = best[1]
    return o
def lone(o):
    """零碎的几点去掉，牌子留着"""
    a = o[..., 3] > 0; seen = np.zeros_like(a)
    for y, x in zip(*np.nonzero(a)):
        if seen[y, x]: continue
        st, g = [(y, x)], []; seen[y, x] = True
        while st:
            u, v = st.pop(); g.append((u, v))
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    q = (u + i, v + j)
                    if 0 <= q[0] < 76 and 0 <= q[1] < 80 and a[q] and not seen[q]: seen[q] = True; st.append(q)
        if len(g) < 12 and not any(o[q][3] in (253, 254) for q in g):
            for q in g: o[q] = 0
    return o
def raise_far(c, stand, cell, cut):
    """远处那只手抬起来按帽檐：原来那截袖子和手拿掉，新的画在身子后头。cut(x, y) = 拿掉哪一片"""
    d, e = top_of(c), lean(c); c = c.copy(); c[cut(X - e, Y - d) & (c[..., 3] == 255) & (pale(c) | cuff(c) | is_(c, FAR))] = 0; o = shy(c, stand); a = sleeves(cell); a[:, :44] = 0; a = np.roll(down(a, d - 3), e, 1)
    q = over(a, o); g = a.copy(); g[(a[..., 3] > 0) & ~(pale(a) | cuff(a)) | (Y > d + 28)] = 0; return lone(over(q, g))
def raise_near(c, stand, cell):
    d = top_of(c); c = c.copy(); c[(X < 28) & ((Y > 32) | (Y > 26) & (pale(c) | cuff(c))) | (X < 22) & (Y > 26)] = 0; a = sleeves(cell); a[:, 40:] = 0; return over(shy(c, stand), down(a, d - 3))
def rows(cell):
    stand = cell(0, 7); o = np.zeros((3, 15, 76, 80, 4), np.uint8)
    for i in range(8): o[0, i] = raise_near(cell(6, 3 + i), stand, cell) if i < 5 else shy(cell(6, 3 + i), stand)
    for i in range(4): o[0, 8 + i] = raise_far(cell(9, i), stand, cell, lambda x, y: (x > (41 if i == 3 else 47)) & (y > (35 if i == 3 else 29)) & (y < 45) | (x > 45) & (y > 36) & (y < 42))
    for i in (0, 2):                                                                                     # 1 和 2 一样：抱着眯眼那格被照到也得睁开
        o[1, i] = raise_far(cell(14, 2 + i), stand, cell, (lambda x, y: (x > 52) & (y > 34) | (x > 47) & (y > 34) & (y < 43)) if i == 0 else lambda x, y: (x > 45) & (y > 28) & (y < 41) | (x > 49) & (y > 28) & (y < 40) | (x > 54) & (y > 28) & (y < 48))
        f = cell(14, 5 + i); r = f[..., 3].any(1); y = np.nonzero(r)[0]; gap = [int(k) for k in range(y[0], y[-1]) if not r[k]]
        if gap: f[:gap[0]] = 0                                                                           # 前头那层只留近处的手
        if i == 0: f[:, 53:] = 0
        o[1, 3 + i] = f
    o[1, 1], o[1, 4] = o[1, 2], o[1, 5]
    for i in range(2): o[1, 6 + i] = shy(cell(10, 10 + i), stand)
    for i in range(4): o[1, 8 + i] = shy(cell(8, i), stand)
    for i in range(5): o[2, i] = shy(cell(6, 3 + i), stand)
    for i in range(4): o[2, 5 + i] = shy(cell(9, i), stand)
    o[2, 9], o[2, 10], o[2, 11] = shy(cell(14, 2), stand), shy(cell(14, 4), stand), shy(cell(14, 4), stand)
    for i in (2, 3): o[1, 10 + i] = strain(cell(8, i), cell(9, 3), i - 2)
    for r in range(3):
        for i in range(15):
            if not (r == 1 and 3 <= i <= 5): o[r, i] = lone(o[r, i])
    return o
def strain(c, hard, back):
    """往后仰着使上劲：换成推东西咬牙眯眼那张脸，连帽子一起往后仰 back 格"""
    d, e = top_of(c) - top_of(hard), lean(c) - lean(hard); f, h, _ = parts(hard); f0, _, b = parts(c); f = np.roll(down(f, d), e - back, 1)
    for y in range(top_of(c) + 25, 76):                                                                  # 下巴往后不超出原来那张脸，免得露一撮毛边
        q = np.nonzero(f0[y, :, 3])[0]; f[y, :(q[0] - back if len(q) else 80)] = 0
    o = plug(over(f0, f, b, np.roll(down(h, d), e - back, 1))); return o
def head(cell):
    c = cell(1, 1); h = c.copy(); h[c[..., 3] == 255] = 0; f = c.copy(); f[c[..., 3] < 255] = 0; bottom = int(np.nonzero(f[..., 3].any(1))[0][-1]); f = down(wide(f, 0), 3); f[bottom + 1:] = 0; return over(f, down(h, 4))
# 弯着腰过矮门时被照到，只缩头：帽子、按着帽子的手和脸一起往领子里沉两三格，眼睛睁圆。放第 14 行 8～13，对着第 7 行 0～5
TOP=[40,43,47,52,55,60]; SINK=[3,3,3,2,2,2]
CHIN=[47,50,52,58,59,63]
def stoop_shy(cell,i):
    c = cell(7, i); r=c[...,:3].astype(int); a=c[...,3]; skin=(r[...,0]>r[...,1]*1.45)&(r[...,0]>90); gold=(r[...,0]>200)&(r[...,1]>130)&(r[...,2]<110)&(Y<TOP[i]+4)
    n=sum(np.roll(gold,(u,v),(0,1)) for u in (-1,0,1) for v in (-1,0,1)); gold&=n>=4                       # 腰带扣、领口漏出来的一点不算眼睛
    eye=np.zeros_like(gold)
    for u in (-1,0,1):
        for v in range(-1,4): eye|=np.roll(gold,(u,v),(0,1))
    eye&=(a==255)&((r.sum(-1)<130)|(r.min(-1)>120)|gold)
    hd=(a>0)&((a==254)|(a==253)|(Y<TOP[i])|(skin&(Y<CHIN[i]))|eye)
    if i==0: hd&=~((Y>=37)&(X>=48)&(a==255)&~skin)
    h=c.copy(); h[~hd]=0; b=c.copy(); b[hd]=0
    for y,x in zip(*np.nonzero(gold)):
        if not gold[y-1,x] and h[y-1,x,3]==255: h[y-1,x,:3]=GOLD
    h=down(h,SINK[i]); lo=int(np.nonzero(b[...,3].any(1))[0][-1]); h[lo+1:]=0; eye=np.roll(eye,SINK[i],0); q=h.copy(); q[(h[...,3]==255)&(b[...,3]>0)&(Y>TOP[i]+SINK[i])&~eye]=0
    o=over(b,q)
    for y in range(TOP[i]-4,lo):                                                                        # 头挪开以后露的缝，用上头那格的颜色补
        for x in range(24,64):
            if not o[y,x,3] and c[y,x,3] and o[y-1,x,3]: o[y,x]=(*o[y-1,x,:3],255)
    return lone(o)
# 蹲着捡东西、端着碗弯腰、在矮门里转身时被照到。放第 25 行
SUNK = {(24, 12): (0, 49, 3, True), (24, 13): (0, 54, 3, True), (24, 14): (0, 53, 3, True), (10, 7): (0, 51, 3, True), (10, 8): (0, 57, 3, True), (7, 10): (36, 47, 3, False), (7, 11): (42, 53, 3, False), (7, 12): (46, 57, 3, False), (7, 13): (52, 62, 3, False), (15, 7): (0, 48, 3, False), (15, 8): (0, 57, 3, False), (15, 9): (0, 65, 3, False)}
def sink(c, top, chin, k, side):
    """整个头（连着按帽子的手）往领子里沉 k 格，眼睛睁圆。top 以上全跟着沉，chin 以上的皮肤算脸"""
    r = c[..., :3].astype(int); a = c[..., 3]; skin = (r[..., 0] > r[..., 1] * 1.45) & (r[..., 0] > 70); d = top_of(c); gold = (r[..., 0] > 180) & (r[..., 1] > 130) & (r[..., 2] < 110) & (Y > d + 16) & (Y < min(chin - 2, d + 33)); eye = gold.copy()
    for v in range(-2, 4): eye |= np.roll(gold, v, 1)
    eye &= (a == 255) & (Y < chin) & ~skin | gold
    if side is None: gy, gx = np.nonzero(gold); eye |= (r == (236, 217, 178)).all(-1) & (Y >= gy.min() - 3) & (Y <= gy.max()) & (X >= gx.min() - 1) & (X <= gx.max() + 4)      # 眼白
    hd = (a > 0) & ((a >= 253) & (a < 255) | (Y < top) | skin & (Y < chin) & (X > 20) & (X < 60) | eye); h = c.copy(); h[~hd] = 0; b = c.copy(); b[hd] = 0
    for y, x in zip(*np.nonzero(eye)) if side is not None else ():      # None：眼睛本来就睁圆了
        if not eye[y-1, x] and h[y-1, x, 3] == 255: h[y-1, x] = c[y, x]
        if not eye[y-1, x] and not eye[y-2, x] and h[y-2, x, 3] == 255: h[y-2, x, :3] = GOLD if gold[y, x] else h[y-2, x, :3]
    if side:                  # 侧着脸的：补上瞳仁，顶着上眼皮
        for lo, hi in ((20, 41), (41, 62)):
            yy, xx = np.nonzero(gold[:, lo:hi])
            if len(yy): u, v = yy.min() - 2, xx.min() + lo; m = h[u:u + 2, v + 1:v + 3]; m[m[..., 3] == 255] = (*PUPIL, 255)
    h = down(h, k); q = h.copy(); q[(h[..., 3] == 255) & (b[..., 3] > 0) & (Y > top + k)] = 0; o = over(b, q); lo = int(np.nonzero(b[..., 3].any(1))[0][-1])
    for y in range(d + 15, lo):
        for x in range(1, 79):
            if not o[y, x, 3] and c[y, x, 3] and o[y-1, x, 3]: o[y, x] = (*o[y-1, x, :3], 255)
    return lone(o)
FEAR = [(17, 2), (17, 6), (24, 12), (24, 13), (24, 14), (10, 6), (10, 7), (10, 8), (7, 10), (7, 11), (7, 12), (7, 13), (15, 7), (15, 8), (15, 9)]      # 第 25 行每一格是照谁画的：蹲下捡、端碗过矮门、弯着腰转身、弯着腰端碗转身
SPILT = [(10, 3), (10, 4), (10, 5), (17, 8), (17, 9), (17, 10)]      # 碗洒到一半，站着三格、弯着腰三格。放第 27 行 8～13
SUNK.update({(10, 4): (0, 46, 3, None), (17, 8): (0, 49, 2, None), (17, 9): (0, 51, 2, None), (17, 10): (0, 57, 1, None)})
def fear(cell, those=FEAR): return [sink(cell(*q), *SUNK[q]) if q in SUNK else lone(shy(cell(*q), cell(0, 7))) for q in those]
