"""拽袋子、往高处够：身子和手，80×72 的格子，hero.png 第 8 行（cloud_steam/tools/hero_make.py 装进去）。触手是 look_hero.gd 现算的。
haul(n)    往后仰着拽，n = 0～3 越仰越多；haul_hand(n) 攥着触手的那只手，画在触手前头
up_body(n) 踮起来往高处够，n = 0 半仰 1 仰足，帽子往后滑
直接跑出一张对照：python3 -B tug_sim.py 图.png"""
import sys
from tumble_sim import *
LEAN = [.0, .08, .16, .24]
PIV = 58                                                          # 从衣摆那儿往后仰，不是从腰
def strain(f):
    """使足了劲的脸：两只眼眯成弯，眉头往中间压，底下咬着牙"""
    f = f.copy(); a = f[..., :3].astype(int); eye = (f[..., 3] > 127) & (((a[..., 0] > 200) & (a[..., 1] > 140)) | (a.sum(-1) < 170)); eye[:, 47:] = False; eye[:18] = False; f[eye, :3] = SK[2]
    def dot(x, y, c):
        if f[y, x, 3]: f[y, x, :3] = c
    for xs_, ys_ in (((32, 33, 34, 35, 36, 37), (23, 22, 21, 21, 22, 23)), ((42, 43, 44, 45, 46), (23, 22, 21, 22, 23))):      # 弯弯的一道，两头往下
        for x, y in zip(xs_, ys_): dot(x, y-1, SK[3]); dot(x, y, SK[0]); dot(x, y+1, SK[0] if y < 23 else SK[2])
        for x in xs_[2:-2]: dot(x, 23, SK[4])
    for x, y in ((38, 20), (39, 21), (41, 21), (41, 20)): dot(x, y, SK[1])                                                     # 眉头挤出来的褶
    for x in range(37, 44): dot(x, 25, SK[0]); dot(x, 26, (236, 217, 178) if x not in (37, 40, 43) else SK[0]); dot(x, 27, SK[0] if 37 < x < 43 else SK[1])
    return f
def grip(n): return 50-n, 51
def haul(n):
    sl = LEAN[n]; sh = lambda y: -max(PIV-y, 0)*sl; o = blank(); h, f, c = parts(); q = blank(); lay(q, f); t = tilt(h, -.05*n, -(n > 1), 0); lay(q, t); b = blank(); skirt(b, .2+.07*n, .6, top=43, L=11); lay(b, torso()); gx, gy = grip(n); U_ = lambda z: up(z, sl, PIV)
    far = blank(); tube(far, bez((46+sh(37), 37.5), (51+sh(42), 45), (54+sh(48), 53), (gx+4, gy-1)), 2.7, 2.3, M.FAR_); lay(o, far)
    lay(o, U_(b)); lay(o, level(q, sl, PIV)); lay(o, U_(c)); glove(o, PRESS, gx+1, gy-5, 1); m = level(t, sl, PIV)[..., 3] > 127
    tube(o, bez((31+sh(38), 38.), (22+sh(45), 44), (27+sh(50), 53), (gx-4, gy)), 2.9, 2.3, M.NEAR); o = lone(clean(o)); return o, m & (o[..., 3] > 127)
def haul_hand(n): o = blank(); gx, gy = grip(n); glove(o, PRESS, gx-5, gy-2); return o, np.zeros((72, 80), bool)
def up_body(n):
    """仰着头，帽子滑到后脑勺；近处的手往后张着稳住，远处的手拢在胸前"""
    sl = [.04, .09][n]; lv = n+1; o = blank(); a = M.HEADS[lv]; hm_ = np.zeros((72, 80), bool); h0 = hm_.copy(); h0[:19] = S.HATS[0]
    for x in range(80):
        k = np.nonzero(h0[:, x])[0]
        if len(k): hm_[np.clip(k+M.rnd((37-x)*lv/11.), 0, 71), x] = True
    h = a.copy(); h[~hm_] = 0; f = a.copy(); f[hm_] = 0; f = dome(f); _, _, c = parts(); b = blank(); skirt(b, .08, .6, top=43, L=11); lay(b, torso()); q = blank(); lay(q, f); t = tilt(h, -.1*lv, -1-2*lv, n); lay(q, t); sh = lambda y: -max(PIV-y, 0)*sl; U_ = lambda z: up(z, sl, PIV)
    far = blank(); tube(far, bez((46+sh(37), 37.5), (53, 41), (54, 47), (47, 45)), 2.7, 2.3, M.FAR_)
    lay(o, U_(b)); lay(o, level(q, sl, PIV)); lay(o, U_(c)); lay(o, far); glove(o, PRESS, 42, 42, 1, True); near = bez((31+sh(38), 38.), (22, 41), (18, 47), (23, 51+n)); tube(o, near, 2.9, 2.3, M.NEAR); glove(o, U, 21, 51+n); o = lone(clean(o)); return o, (level(t, sl, PIV)[..., 3] > 127) & (o[..., 3] > 127)
if __name__ == "__main__":
    from PIL import Image
    o = Image.new("RGB", (80*6, 76), (222, 178, 138))
    for i in range(6):
        a = haul(i)[0] if i < 4 else up_body(i-4)[0]
        if i < 4: lay(a, haul_hand(i)[0])
        im = Image.fromarray(a); o.paste(im, (i*80, 2), im)
    o.resize((o.width*4, o.height*4), 0).save(sys.argv[1])
