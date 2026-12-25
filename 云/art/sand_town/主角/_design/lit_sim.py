"""被飞碟的灯照着：身子和手，80×72 的格子，hero.png 第 15 行（cloud_steam/tools/hero_make.py 装进去）。手套全用现成的。
0 肩膀一缩，两只手抓住帽檐 1、2 把帽子拽下来盖住半张脸，从帽檐底下往上瞄（1、2 换着放就是发抖） 3 灯走了，掀起帽檐斜眼看
python3 -B lit_sim.py 图.png"""
import sys
from carry_sim import *
from climb_sim import FIST
def peek(f, side=0, shut=False):
    """眼珠顶着上眼皮往上看；shut = 眯成一条缝"""
    f = f.copy()
    for x0 in (34, 43):
        f[20:24, x0:x0+4, :3] = SK[1]
        if shut: f[22, x0:x0+4, :3] = GOLD; f[22, x0+1:x0+3, :3] = PUPIL; continue
        f[21:24, x0:x0+4, :3] = GOLD; f[21:23, x0+1+side:x0+3+side, :3] = PUPIL; f[23, x0:x0+4, :3] = AMBER
    return f
def grit(f):
    """嘴抿紧，嘴角往下撇"""
    f = f.copy(); f[26, 37:43, :3] = SK[0]; f[27, 36, :3] = f[27, 43, :3] = SK[0]; return f
def shrink(low_, drop, look_, hands_, sl=0., hat=(0, 0, 0), spread=.3, ph=.1, nod=0):
    """缩着脖子，沉 low_ 格；帽子再往下拽 drop 格。hands_ = (远处, 近处) 手套的左上角和胳膊肘"""
    o = blank(); sh = lambda y: max(PIV-y, 0)*sl; h, f, c = parts(); f = look_(f); t = tilt(np.roll(h, 8, 0), *hat); U_ = lambda z: np.roll(up(z, -sl, PIV, ()), low_, 0); H_ = lambda z, d: np.roll(level(z, -sl, PIV), low_+nod+d, 0)
    b = blank(); skirt(b, ph, spread, top=43, L=11); lay(b, torso()); lay(o, U_(b)); lay(o, H_(f, 0)); lay(o, U_(c)); hat_ = H_(t, -8+drop); lay(o, hat_)
    (fx, fy, fe), (nx, ny, ne) = hands_; far = bez((46+sh(37), 38.+low_), fe, (fx+4, fy+11), (fx+3, fy+5)); near = bez((31+sh(38), 38.5+low_), ne, (nx+2, ny+11) if ny < 30 else (nx-6, ny+8), (nx+3, ny+5) if ny < 30 else (nx+1, ny+3))
    tube(o, far, 2.6, 2.1, M.FAR_); glove(o, FIST, fx, fy, 1); tube(o, near, 2.9, 2.2, M.NEAR); glove(o, FIST, nx, ny)
    o = plug(lone(clean(o)), 10); return o, (hat_[..., 3] > 127) & (o[..., 3] > 127)
def cells():
    return [shrink(1, 1, wide, ((50, 14, (60, 40)), (21, 11, (19, 44)))),
            shrink(5, 2, lambda f: grit(peek(f)), ((50, 20, (60, 45)), (21, 17, (18, 49))), spread=.15, nod=0),
            shrink(6, 3, lambda f: grit(peek(f, 0, True)), ((50, 22, (61, 46)), (21, 19, (17, 50))), spread=.2, ph=.35, nod=0),
            shrink(2, 0, lambda f: gaze(f, 1, 0), ((50, 13, (60, 40)), (37, 36, (20, 54))), spread=.3)]
if __name__ == "__main__":
    from PIL import Image
    L = cells(); Z = 6; o = Image.new("RGB", (4*62*Z, 64*Z), (92, 66, 56))
    for i, (a, _) in enumerate(L): q = Image.fromarray(a.astype(np.uint8)); b = Image.new("RGBA", (80, 72), (92, 66, 56, 255)); b.alpha_composite(q); o.paste(b.crop((8, 0, 70, 64)).convert("RGB").resize((62*Z, 64*Z), 0), (i*62*Z, 0))
    o.save(sys.argv[1])
