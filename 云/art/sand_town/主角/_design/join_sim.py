"""动作之间垫的中间格，80×72，放 hero.png 第 28 行。
0 爬到梯子顶，两只手在地沿上撑一把 1 弯着腰直起来，手刚离开帽子
python3 -B join_sim.py 图.png"""
import sys
from tired_sim import *
FLAT = [".LLLL.", "LLLLLM", "LMLMMD", "DMDMMD"]                          # 手掌平按在地上，手指朝前
def prop():
    """两只手直着往下按在地沿上，把身子撑起来：肩膀耸到领子两边，头缩下去，胳膊肘微微往外绷。手掌底边在第 64 行，就是地面"""
    o = blank(); h, f, c = parts(); f = V.strain(gaze(f, 1, 1)); mv = lambda z, y, x=-1: np.roll(z, (y, x), (0, 1)); t = tilt(np.roll(h, 8, 0), .03, 0, 0); b = blank(); skirt(b, .1, .5, top=43, L=11); lay(b, torso())
    fs, ns = (44, 37.), (28, 37.5); fa = bez(fs, (50.5, 42), (52, 50), (51.5, 60)); ne = bez(ns, (22, 43), (21.5, 51), (23.5, 60))
    tube(o, fa, 3.1, 2.2, M.FAR_); glove(o, FLAT, 49, 61, 1); lay(o, mv(b, 0)); lay(o, mv(f, 3)); lay(o, mv(c, 1)); hat_ = mv(t, -5); lay(o, hat_)
    tube(o, ne, 3.3, 2.3, M.NEAR); glove(o, FLAT, 21, 61); o = plug(lone(clean(o))); return o, (hat_[..., 3] > 127) & (o[..., 3] > 127)
def cells():
    return [prop(),
            pose(lambda f: gaze(f, 1, 1), low_=3, sl=.04, hat=(.05, 0, 0), nod=1, near=(FIST, 22, 32, (16, 45), (17, 41)), spread=.35),
            bowl(26, 46, (17, 44), (18, 53)), bowl(43, 47, (18, 48), (30, 56))]
SWING = [(26, 46), (43, 47)]                                            # 碗底正中：爬完梯子，碗从身后绕回身前
def bowl(x, y, c1, c2):
    """爬完梯子：身后那只手托着碗，从身子边上绕回身前。碗不在图里"""
    return pose(lambda f: gaze(f, -1 if x < 34 else 0, 1), low_=1, sl=.02, hat=(.03, 0, 0), nod=1, near=(FIST, x-3, y+2, c1, c2), spread=.35)
if __name__ == "__main__":
    from PIL import Image
    L = [cup(BOWL[0])[1] if 0 else sky(0, False)]+cells(); Z = 6; o = Image.new("RGB", (len(L)*66, 68), (222, 178, 138))
    for i, (a, _) in enumerate(L): q = Image.fromarray(a.astype(np.uint8)).crop((10, 0, 76, 68)); o.paste(q, (i*66, 0), q)
    o.resize((o.width*Z, o.height*Z), 0).save(sys.argv[1])
