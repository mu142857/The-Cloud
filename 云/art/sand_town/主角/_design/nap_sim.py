"""在客栈团着睡：两只手把帽子往下拉，盖住眼睛。五格，80×76 的整格（带上头空的四行），接在 hero.png 第 3 行第 13 格后面，放在第 11 行 9～13。
0 先往上提一格 1～3 往下拉 4 拉好，胳膊放松。做法：帽子、脸、手拆开，脸不动、帽子盖下来，胳膊重画
make(团起来那一格) 给 cloud_steam/tools/hero_make.py 用。python3 -B nap_sim.py 图.png"""
import sys
from tug_sim import *
DROP = [-1, 2, 4, 6, 6]; SINK = [0, 0, 0, 1, 1]
def make(src):
    """src = hero.png 第 3 行第 13 格"""
    h = parts()[0]; h = h.copy(); h[:, 50:][h[:, 50:, :3].astype(int).sum(-1) > 420] = 0; best = max(((sum((h[..., 3] > 127)[max(0, -d):72][:76-d][y, x] and (src[y+d, x, :3] == h[y, x, :3]).all() for y in range(2, 19) for x in range(24, 52)), d) for d in range(30, 42)))
    d0 = best[1]; body = src.copy(); out = []; c = src[..., :3].astype(int)
    arm = (src[..., 3] > 127) & ((c.min(-1) > 125) | (c[..., 1] > c[..., 0])); yy, xx = np.mgrid[:76, :80]; side = (xx < 31) | (xx > 47)
    face = src.copy(); face[(yy < 55) | arm | (side & (xx < 25)) | (xx > 48)] = 0
    for n in range(5):
        o = np.zeros((76, 80, 4), np.uint8); d, k = DROP[n], SINK[n]
        f = np.roll(face, k, 0); m = f[..., 3] > 127; o[m] = f[m]
        q = blank(); t = tilt(np.roll(h, 8, 0), [-.02, .0, .03, .05, .05][n], 0, 0); hat = np.zeros((76, 80, 4), np.uint8); r = np.nonzero(t[..., 3].any(1))[0]; hat[d0-8+d+r[0]:d0-8+d+r[-1]+1] = t[r[0]:r[-1]+1]
        # 胳膊：肩膀不动，手跟着帽檐走，胳膊肘往外撑
        def arm_(hand, sh_, el, cols, r0, dim, fl):
            z = blank(); tube(z, bez((sh_[0], sh_[1]-4), (el[0], el[1]-4), (el[0]+(1 if fl else -1), hand[1]+2), (hand[0], hand[1]-2)), r0, 2.3, cols); z = np.roll(np.vstack([np.zeros((4, 80, 4), np.uint8), z]), 0, 0); m = z[..., 3] > 127; o[m] = z[m]
        hy = d0+15+d; e = [0, 1, 2, 3, 2][n]
        arm_((52., hy+3), (50., 64.), (56+e, 63), M.FAR_, 2.6, 1, True); m = hat[..., 3] > 127; o[m] = hat[m]; arm_((24., hy+3), (31., 64.), (20-e, 63), M.NEAR, 2.9, 0, False)
        for g, x, dim, fl in ((PRESS, 49, 1, True), (PRESS, 21, 0, False)):
            for j, row in enumerate([".LLLL.", "LLLLLM", "LLMLMM", "LMLMMD", ".MDDD."]):
                row = row[::-1] if fl else row
                for i, ch in enumerate(row):
                    if ch != ".": o[hy-1+j, x+i] = (*IV[K_[min(3, K_.index(ch)+dim)]], 255)
        out.append(o)
    return out
from caught_sim import IV
K_ = "LMDK"
if __name__ == "__main__":
    from PIL import Image
    s = np.array(Image.open("../../../../../cloud_steam/art/hero/hero.png").convert("RGBA")); s = s[:76*10]; a, b = s[2*76:3*76, 13*80:14*80], s[3*76:4*76, 13*80:14*80]; L = [b]+make(b); o = Image.new("RGB", (64*6, 46), (222, 178, 138))
    for i, f in enumerate(L):
        for z in (a, f): im = Image.fromarray(z).crop((8, 30, 72, 76)); im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 127 else 0)); o.paste(im, (i*64, 0), im)
    o.resize((o.width*5, o.height*5), 0).save(sys.argv[1])
