"""火盆边上的几格：身子和手，80×72 的格子，hero.png 第 14 行（cloud_steam/tools/hero_make.py 装进去）。手套全用现成的。
0 眼睛睁圆 1 低头看着火 2 伸手接回来 3 抱紧，闭着眼 4 抱着，斜眼看火
5～7 是 2～4 盖在东西前头的手和小臂。东西夹在中间，位置在 HUG
python3 -B hug_sim.py 图.png 东西.png"""
import sys
from carry_sim import *
from coat_sim import closed
from climb_sim import FIST
import hero_sim as S
HUG = [(56, 47), (49, 47), (49, 46)]      # 第 2 格是东西的正中，后两格是东西的右下角，贴着手
def plain(face):
    """站着的那格，只换眼睛"""
    a = S.SHEET[:, :80].copy(); f = face(a); m = np.zeros((72, 80), bool); m[:19] = S.HATS[0]; return f, m
ARMS = [(((55, 44), (58, 48), (60, 46)), ((24, 48), (36, 56), (50, 50))),
        (((58, 41), (62, 48), (52, 42)), ((19, 45), (24, 57), (47, 48))),
        (((58, 40), (62, 47), (52, 41)), ((19, 44), (24, 56), (47, 47)))]
LOW = [1, 3, 2]
def hands(k):
    def h(o, w):
        if k == 0: glove(o, CUP, 58, 44, 1, True) if w else glove(o, CUP, 47, 47)
        else: glove(o, FIST, 48, 38-k, 1, True) if w else glove(o, FIST, 47, 46-k)
    return h
def hug(k):
    look_ = [lambda f: gaze(f, 1), closed, lambda f: gaze(f, 1)][k]
    return lean([.08, -.02, -.09][k], LOW[k], look_, [(.05, 0, 0), (.10, 0, 1), (-.04, 0, 0)][k], ARMS[k], ph=[.2, .1, .1][k], spread=[.45, .3, .3][k], hands=hands(k), nod=[1, 2, 1][k], hx=[0, 1, -1][k])
def front(k):
    """只留小臂前半截和两只手"""
    sl = [.08, -.02, -.09][k]; dn = LOW[k]; sh = lambda y: max(PIV-y, 0)*sl; o = blank(); near = bez((31+sh(38), 38.5+dn), *ARMS[k][1])
    tube(o, near, 2.9, 2.3, M.NEAR); o[:, :37] = 0; hands(k)(o, 1); hands(k)(o, 0); return clean(o), np.zeros((72, 80), bool)
def cells(): return [plain(wide), plain(lambda f: gaze(f, 1))]+[hug(k) for k in range(3)]+[front(k) for k in range(3)]
if __name__ == "__main__":
    from PIL import Image
    L = cells(); Z = 6; o = Image.new("RGB", (5*62*Z, 2*66*Z), (222, 178, 138)); its = [Image.open(p).convert("RGBA") for p in sys.argv[2:]]
    for r in range(2):
        for i in range(5):
            q = Image.new("RGBA", (80, 72), (222, 178, 138, 255)); q.alpha_composite(Image.fromarray(L[i][0].astype(np.uint8)))
            if i > 1:
                t = its[r % len(its)]; t = t.crop(t.getbbox()); q.alpha_composite(t, (HUG[i-2][0]-t.width//2, HUG[i-2][1]-t.height//2) if i == 2 else (HUG[i-2][0]-t.width, HUG[i-2][1]-t.height)); q.alpha_composite(Image.fromarray(L[i+3][0].astype(np.uint8)))
            o.paste(q.crop((8, 2, 70, 68)).convert("RGB").resize((62*Z, 66*Z), 0), (i*62*Z, r*66*Z))
    o.save(sys.argv[1])
