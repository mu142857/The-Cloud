"""动作之间垫的中间格，80×72，放 hero.png 第 28 行。
0 爬到梯子顶，两只手在地沿上撑一把 1 弯着腰直起来，手刚离开帽子
python3 -B join_sim.py 图.png"""
import sys
from tired_sim import *
def cells():
    return [pose(lambda f: gaze(f, 1, 1), low_=1, sl=.0, hx=-3, hat=(.03, 0, 0), nod=1, far=(FIST, 50, 55, (57, 44), (56, 50)), near=(FIST, 35, 56, (21, 45), (25, 53)), spread=.5),
            pose(lambda f: gaze(f, 1, 1), low_=3, sl=.04, hat=(.05, 0, 0), nod=1, near=(FIST, 22, 32, (16, 45), (17, 41)), spread=.35)]
if __name__ == "__main__":
    from PIL import Image
    L = [cup(BOWL[0])[1] if 0 else sky(0, False)]+cells(); Z = 6; o = Image.new("RGB", (len(L)*66, 68), (222, 178, 138))
    for i, (a, _) in enumerate(L): q = Image.fromarray(a.astype(np.uint8)).crop((10, 0, 76, 68)); o.paste(q, (i*66, 0), q)
    o.resize((o.width*Z, o.height*Z), 0).save(sys.argv[1])
