"""换姿势中间垫的一格：身子和手，80×72 的格子，hero.png 第 17 行（cloud_steam/tools/hero_make.py 装进去）。手套全用现成的。
0 手抬到一半去抓帽檐（站 ↔ 被灯照） 1 手往前抬到一半（站 ↔ 捧着、递出去） 2 弯下一半，手往下伸（站 ↔ 低着捧、搬坯）
3 推完了收手，身子往回立 4 仰头看着，两只手迎上去（高处拿的 → 抱住） 5 手从罐口收回来一半（站 ↔ 听罐口）
6 半蹲：站和蹲到底的正中间，两头都用（搬坯、放碗、端碗）
python3 -B mid_sim.py 图.png"""
import sys
from soot_sim import *
from carry_sim import lean
def half():
    """膝盖弯下去一半：身子往前探，两只手往下够，衣摆快挨着地"""
    def hands(o, w): glove(o, O, 59, 48, 1) if w else glove(o, O, 48, 53)
    arms = (((55, 49), (55, 53), (60, 51)), ((23, 53), (30, 61), (47, 58)))
    return lean(.20, 7, lambda f: gaze(f, 1), (.10, 0, 0), arms, ph=.15, spread=.75, hands=hands, nod=1, sq=(36, 39, 45, 47))
def cells():
    fwd = lambda f: gaze(f, 1); low = lambda f: gaze(f, 1, 0)
    return [pose(wide, low_=1, far=(FIST, 55, 27, (56, 46), (60, 36)), near=(FIST, 16, 28, (22, 48), (17, 38))),
            pose(fwd, low_=1, sl=.05, far=(FIST, 55, 40, (53, 47), (54, 45)), near=(FIST, 42, 44, (24, 48), (36, 50)), hx=1),
            pose(low, low_=4, sl=.17, far=(FIST, 57, 48, (55, 47), (56, 50)), near=(FIST, 46, 52, (24, 52), (38, 56)), hx=2, hat=(.05, 0, 0)),
            pose(fwd, low_=2, sl=.26, far=(FIST, 56, 33, (56, 48), (58, 42)), near=(FIST, 46, 42, (27, 50), (40, 50)), hx=2, hat=(.05, 0, 0)),
            pose(lambda f: peek(f, 0), low_=2, sl=-.02, far=(FIST, 52, 29, (57, 47), (58, 38)), near=(FIST, 42, 38, (24, 48), (36, 46)), hx=-1, hat=(-.08, 0, 0)),
            pose(fwd, low_=2, sl=.08, far=(FIST, 54, 33, (58, 47), (59, 41)), near=(FIST, 27, 48, (26, 45), (28, 47)), hx=1, hat=(-.05, 0, 0)), half()]
if __name__ == "__main__":
    from PIL import Image
    L = cells(); Z = 5; o = Image.new("RGB", (7*62*Z, 66*Z), (150, 112, 92))
    for i, (a, _) in enumerate(L): q = Image.fromarray(a.astype(np.uint8)); b = Image.new("RGBA", (80, 72), (150, 112, 92, 255)); b.alpha_composite(q); o.paste(b.crop((10, 0, 72, 66)).convert("RGB").resize((62*Z, 66*Z), 0), (i*62*Z, 0))
    o.save(sys.argv[1])
