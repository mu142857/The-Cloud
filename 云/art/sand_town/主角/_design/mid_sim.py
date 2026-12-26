"""换姿势中间垫的一格：身子和手，80×72 的格子，hero.png 第 17 行（cloud_steam/tools/hero_make.py 装进去）。手套全用现成的。
0 手抬到一半去抓帽檐（站 ↔ 被灯照） 1 手往前抬到一半（站 ↔ 捧着、递出去） 2 弯下一半，手往下伸（站 ↔ 低着捧、搬坯）
3 推完了收手，身子往回立 4 仰头看着，两只手迎上去（高处拿的 → 抱住） 5 手从罐口收回来一半（站 ↔ 听罐口）
6 半蹲：站和蹲到底的正中间，两头都用（搬坯、放碗、端碗）
7 拉大衣：两只手攥住衣襟刚往外带，上头敞开一个尖口，衣摆还合着（接在第 11 行 0 和 1 中间）
8～10 顶着矮顶洒了面，吓一跳：帽子往下一压、两只手一缩。三种弯法各一格，跟第 10 行 6、7、8 一样高。碗底在哪见 FLINCH
11 捧着碗半蹲，跟 6 一样高
python3 -B mid_sim.py 图.png"""
import sys
from soot_sim import *
from carry_sim import lean, cup, CUP, wide, low
import coat_sim as C0
def half():
    """膝盖弯下去一半：身子往前探，两只手往下够，衣摆快挨着地"""
    def hands(o, w): glove(o, O, 59, 48, 1) if w else glove(o, O, 48, 53)
    arms = (((55, 49), (55, 53), (60, 51)), ((23, 53), (30, 61), (47, 58)))
    return lean(.20, 7, lambda f: gaze(f, 1), (.10, 0, 0), arms, ph=.15, spread=.75, hands=hands, nod=1, sq=(36, 39, 45, 47))
def half_cup():
    """跟 6 一样高，两只手捧着碗：放碗、端碗，弯腰和蹲下中间那一格。碗底正中在 CUP_AT"""
    a, h = cup(CUP_AT); return lean(.20, 7, lambda f: gaze(f, 1), (.10, 0, 0), a, ph=.15, spread=.75, hands=h, nod=1, sq=(36, 39, 45, 47))
CUP_AT = (63, 57)
def rise():
    """蹲到底往起站的头一格：近处那只手撑着膝盖把自己顶起来，远处那只往前带。帽子在蹲到底和弯腰的正中间，走开、起跳都垫它"""
    def hands(o, w): glove(o, FIST, 56, 51, 1) if w else glove(o, PRESS, 43, 58)
    arms = (((54, 55), (56, 58), (58, 54)), ((22, 55), (27, 65), (43, 61)))
    return lean(.17, 11, lambda f: gaze(f, 1), (.08, 0, 0), arms, ph=.2, spread=.85, hands=hands, nod=1, hx=1, sq=(36, 39, 45, 47))
def grab():
    """上头拉开、底下还合着：里头先画敞着的，外头盖上合着的大衣，中间留一个往下收的尖口"""
    MID = C0.MID; k = .2; inn = blank(); C0.flap(inn, .42, False, 0); C0.flap(inn, .42, True, 0); C0.vest(inn); _, _, c = parts()
    o = blank(); b = blank(); skirt(b, .1, .5, top=43, L=11); lay(b, torso()); lay(o, b); hy = 38; R_ = 13.
    C0.sleeve(o, bez((47, 35), (56, 42), (60, 48), (MID+R_+3, 45)), 2.7, 2.4, M.FAR_, G[1]); C0.sleeve(o, bez((32, 35), (23, 42), (18, 48), (MID-R_-3, 45)), 2.9, 2.5, M.NEAR, G[3])
    tube(o, bez((MID+R_+5, 47), (MID+R_+5, 44), (MID+R_+4, 43), (MID+R_+1, 41)), 2.4, 2., M.FAR_); tube(o, bez((MID-R_-5, 47), (MID-R_-5, 44), (MID-R_-4, 43), (MID-R_-1, 41)), 2.5, 2.1, M.NEAR)
    for y in range(31, 60):
        e = lerp(5.5, R_, ((y-31)/7)**.7) if y < hy else R_*(1-((y-hy)/21.)**.75)          # 尖口的半边宽：领口窄，手那儿最宽，往下收拢
        cloth = max(e+1.5, lerp(R_+1.5, 10.5, min(max(y-hy, 0)/9., 1))) if y >= hy-2 else 0     # 手底下被带出去的那块布
        for x in range(18, 62):
            d = abs(x+.5-MID); left = x+.5 < MID
            if d < e-2.2 and inn[y, x, 3] > 127: o[y, x] = inn[y, x]
            elif d < e and e > 1.2: o[y, x] = (*G[([3, 4, 5] if left else [1, 2, 3])[min(int(max(e-d, 0)), 2)]], 255)      # 翻过来的衣襟边
            elif d < cloth: f = np.sin((d-e)*1.5-(y-hy)*.3); o[y, x] = (*G[(3 if f > .2 else 2) if left else (2 if f > .5 else 1)], 255)      # 从手底下拽出来的斜褶
    for x in range(80):                                                                      # 衣摆边有高有低，不切成一条直线
        cut = rnd(59.4+1.1*np.sin(x*.8+.6)-.6*(abs(x-MID) > 8)); o[cut:] = np.where((np.arange(80) == x)[None, :, None], 0, o[cut:])
    glove(o, C0.HOLD, rnd(MID-R_)-2, hy-1); glove(o, C0.HOLD, rnd(MID+R_)-2, hy-1, 1, True)
    h, m = C0.head(0); lay(o, c); lay(o, h); o = plug(lone(clean(o))); return o, m & (o[..., 3] > 127)
FLINCH = [(55, 52), (57, 59), (58, 65)]                          # 吓一跳那三格，碗底正中
def flinch(n):
    """跟端着弯腰的那格同样高，帽子再往下压三行，眼睛睁圆，碗搂回怀里"""
    bx, by = FLINCH[n]; look_ = wide
    if n == 0: a, h = cup((bx, by), 4); return lean(.17, 4, look_, (.16, 0, 0), a, ph=.3, spread=.6, hands=h, nod=2, hx=-1, sq=(36, 39, 45, 47))
    far = ((52, by-9), (bx+9, by-4), (bx+4, by-3)); near = ((22, by-5), (27, min(by+4, 64)), (bx-10, min(by, 63)))
    def hands(o, w): glove(o, CUP, bx+2, by-4, 1, True) if w else glove(o, CUP, bx-9, by-4)
    return low(0, [None, 23, 33][n], look_, (far, near), hands)
def wipes():
    """挨了一坨泥，坐在泥堆上抹脸：近处那只手从眼睛上抹到腮帮子，两格。跟吓一跳最矮那格（10）一样高"""
    out = []
    for hx_, hy_, kind in ((31, 46, PRESS), (40, 53, PRESS)):
        far = ((52, 56), (66, 61), (61, 62)); near = ((14, 56), (18, 67), (hx_-3, hy_+4))
        def hands(o, w, hx_=hx_, hy_=hy_, kind=kind): glove(o, CUP, 59, 61, 1, True) if w else glove(o, kind, hx_, hy_)
        out.append(low(0, 33, lambda f: C0.closed(f), (far, near), hands))
    return out
def cells():
    fwd = lambda f: gaze(f, 1); low = lambda f: gaze(f, 1, 0)
    return [pose(wide, low_=1, far=(FIST, 55, 27, (56, 46), (60, 36)), near=(FIST, 16, 28, (22, 48), (17, 38))),
            pose(fwd, low_=1, sl=.05, far=(FIST, 55, 40, (53, 47), (54, 45)), near=(FIST, 42, 44, (24, 48), (36, 50)), hx=1),
            pose(low, low_=4, sl=.17, far=(FIST, 57, 48, (55, 47), (56, 50)), near=(FIST, 46, 52, (24, 52), (38, 56)), hx=2, hat=(.05, 0, 0)),
            pose(fwd, low_=2, sl=.26, far=(FIST, 56, 33, (56, 48), (58, 42)), near=(FIST, 46, 42, (27, 50), (40, 50)), hx=2, hat=(.05, 0, 0)),
            pose(lambda f: peek(f, 0), low_=2, sl=-.02, far=(FIST, 52, 29, (57, 47), (58, 38)), near=(FIST, 42, 38, (24, 48), (36, 46)), hx=-1, hat=(-.08, 0, 0)),
            pose(fwd, low_=2, sl=.08, far=(FIST, 54, 33, (58, 47), (59, 41)), near=(FIST, 27, 48, (26, 45), (28, 47)), hx=1, hat=(-.05, 0, 0)), half(), grab(), *[flinch(n) for n in range(3)], half_cup(), rise()]
if __name__ == "__main__":
    from PIL import Image
    L = cells(); Z = 5; o = Image.new("RGB", (6*62*Z, 66*Z*2), (150, 112, 92))
    for i, (a, _) in enumerate(L): q = Image.fromarray(a.astype(np.uint8)); b = Image.new("RGBA", (80, 72), (150, 112, 92, 255)); b.alpha_composite(q); o.paste(b.crop((10, 0, 72, 66)).convert("RGB").resize((62*Z, 66*Z), 0), (i%6*62*Z, i//6*66*Z))
    o.save(sys.argv[1])
