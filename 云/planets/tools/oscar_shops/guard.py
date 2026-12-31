"""商场保安：还是画里那几只犀牛，脸、制服、帽子一笔没换（oscar_look/folk.py 的 rhino），这里只加动作。
走和跑的骨架是 folk3d 算的；跑起来步子大、落地往下一沉、肚子晚半拍再颠一下，看得出重。站着的几套两只脚都踩在地上，只有身子、头和胳膊动。
frames() → [(动作, 第几格, 图)]；pack() 出 art/oscar/shops/保安.png：一行一套动作，上半张光从左边来，下半张从右边来，和赶路的路人同一个 folk.gdshader。"""
import math, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image
from oscar_look import folk as FK
from oscar_look.folk import F, suit, hat
from folk3d.stride import Bone, WALK
from folk3d.bones import knee
from folk3d.solid import V
RUN = dict(hip=31, stride=27, lift=9, bob=3.4, sway=2.4, lean=15, twist=9, swing=50, stance=.36, wide=6.5, roll=2.8, soft=1.5)
NEAR, FAR = [(-11.9, 56), (-16.1, 45), (-13, 34)], [(16, 56), (21, 44), (18, 32)]                # 两只胳膊垂着
MIX = lambda a, b, u: a + (b - a) * u
def pts(a, b, u): return [(MIX(p[0], q[0], u), MIX(p[1], q[1], u)) for p, q in zip(a, b)]
def bend(b, lean=0.0, dip=0.0, feet=(-1.2, 1.2), shift=0.0):
    """站着的：两只脚钉在 feet，身子蹲低 dip、往前倾 lean 度、往前挪 shift"""
    b.ra = math.radians(-lean); b.o["bob"] -= dip; was = b.warp; b.warp = lambda x, y: (lambda q: (q[0] + shift * min(1, max(0, y) / 31), q[1]))(was(x, y)); L = (b.g.hip - b.g.foot) * .985; legs = []
    for (side, h, k, a, tilt), fx in zip(b.o["legs"], feet):
        h = h + V(shift, -dip, 0); a = V(fx + .6, b.g.foot, a[2]); legs.append((side, h, *knee(h, a, L), 0))
    b.o["legs"] = legs
def limb(f, p, l, hand="cloth", hl=8, still=True, shade=False):
    """shade：胳膊横在身前，底下压一道影，不和衣服糊在一起"""
    if not shade: return f.bone.limb(f, p, "stone", l, 7, hand, hl, "up" if still else None)
    c = f.c; m, q = c.m.copy(), c.l.copy(); f.bone.limb(f, p, "stone", l, 7, hand, hl, "up"); new = (c.m != m) | (np.abs(c.l - q) > .01); s = np.zeros_like(new); s[2:, 1:] = new[:-2, :-1]; s[1:] |= new[:-1]; z = s & ~new & (m > 0); c.l[z] = np.maximum(c.l[z] - 2.0, 0)
def pump(b, near):
    """跑的时候胳膊肘弯着，前后抡"""
    a = math.radians(b.g.swing * math.cos(math.tau * b.t) * (1 if near else -1)); x, y = (NEAR if near else FAR)[0]; e = (x + 13 * math.sin(a) - 1, y - 13 * math.cos(a)); k = a + math.radians(78 + 14 * math.sin(a)); return [(x, y), e, (e[0] + 12 * math.sin(k), e[1] - 12 * math.cos(k))]
def keys(f, x, y):
    """腰上一串钥匙，跟着晃"""
    d = f.bone.lag(2.2, 1) * 2.2; f.n([(x, y), (x + d * .5, y - 4)], "gold", 6); f.o(x + d * .6, y - 5.6, 2.2, 2.2, "gold", 7); f.o(x + d * .6, y - 5.6, 1, 1, "stone", 2)
    for k, l in ((-1.6, 8.6), (.4, 6.4), (2, 7.6)): f.n([(x + d * .7 + k * .6, y - 7), (x + d + k * 1.2, y - 11.4 + abs(k) * .6)], "gold", l)
def rhino(b, near=None, far=None, head=(0, 0, 0), mouth=0.0, squint=0, brow=0.0, ear=0.0, over=False, flat=0.0, front=False):
    """head：头转几度、往前几格、往上几格。mouth 嘴张几成，squint 眯眼，brow 眉头压下来，ear 耳朵竖起来，over：近处那只手盖在脸前头，flat：帽子颠起来几格"""
    f = F(); f.bone = b; m, l = "stone", 2.6; free = near is None
    limb(f, far or FAR, l - (1.2 if far is None else .2), "cloth", 7 if far is None else 9, far is not None); suit(f, 61, 31, 17, 13, m, l, 0, m, None, 3)
    f.p([(-16, 60), (-6, 64), (9, 64), (17, 60), (17, 57), (9, 60), (-6, 60), (-16, 56)], "gold", 6)
    for x in ((0, 6) if not front else (-4, 4)):
        for y in (54, 47, 40): f.o(x, y, 1.2, 1.2, "gold", 9)
    f.p([(-13, 36), (14, 36), (14, 32), (-13, 32)], "cloth", 1.6); f.o(4 if not front else 0, 34, 2, 2, "gold", 8.6); keys(f, -9, 32)
    arm = lambda: limb(f, near or NEAR, l + 1.6, hl=9.6, still=not free, shade=not free)
    if not over: arm()
    a, dx, dy = head; r = math.radians(a)
    def turn(x, y):
        u = min(1, max(0, (y - 55) / 7)); u = u * u * (3 - 2 * u); X, Y = 2 + (x - 2) * math.cos(r) - (y - 60) * math.sin(r), 60 + (x - 2) * math.sin(r) + (y - 60) * math.cos(r); return b.warp(x + (X - x + dx) * u, y + (Y - y + dy) * u)
    f.map = turn
    if front: face(f)
    else:
        f.p([(-8, 60), (-9, 69), (-3, 76), (6, 76), (14, 71), (21, 66), (21, 61), (13, 58), (2, 58)], "cloth", 5.6)
        if mouth: f.p([(2, 58), (12, 58.4), (19, 60), (18, 60 - 6 * mouth), (10, 57 - 6 * mouth), (3, 56)], "cloth", 3); f.p([(8, 60.4), (20, 62), (18.4, 61 - 5 * mouth), (10, 59.4 - 4.6 * mouth)], "wine", 2.4); f.p([(12, 57.6 - 4 * mouth), (17, 59.4 - 4.4 * mouth), (16.4, 60.4 - 4 * mouth), (12.4, 59 - 3.6 * mouth)], "wine", 6)
        f.p([(21, 61.4), (13, 58.4), (2, 58), (-4, 60), (9, 63), (20, 64)], "cloth", 3.8); f.p([(-8, 60), (-9, 69), (-3, 76), (1, 76), (-4, 69), (-3, 60)], "cloth", 7.4); f.p([(18, 67), (21, 66), (25, 77)], "skin", 9); f.p([(12, 71), (15, 70), (16, 75)], "skin", 8)
        if squint: f.n([(6.4, 69.4), (9.6, 69)], "cloth", .4)
        else: f.o(8, 69.6, 1 + .3 * ear, 1.1 + .4 * ear, "cloth", .6)
        if brow: f.p([(4.4, 73 + .4 * brow), (11.4, 71.6 - 1.2 * brow), (11.4, 70.4 - 1.2 * brow), (4.4, 71.6)], "cloth", 2)
        f.p([(-6, 75), (-8 - ear, 80 + 2.6 * ear), (-2, 77)], "cloth", 5)
    hat(f, "卫", 0, 75 + flat, 7)
    if over: f.map = None; arm()
    f.map = None; return f
def face(f):
    """转身当中那一格：正脸，两只角一前一后叠着"""
    f.p([(-9, 60), (-10, 69), (-5, 76), (5, 76), (10, 69), (9, 60), (5, 56), (-5, 56)], "cloth", 5.6); f.p([(-9, 60), (-10, 69), (-5, 76), (-1, 76), (-5, 68), (-5, 58)], "cloth", 7.4); f.p([(9, 60), (10, 69), (5, 76), (4, 72), (6, 66), (5, 57)], "cloth", 3.8)
    f.p([(-6, 62), (6, 62), (7, 58), (4, 55), (-4, 55), (-7, 58)], "cloth", 6.4); f.p([(6, 62), (7, 58), (4, 55), (-1, 55), (3, 58)], "cloth", 4.2); [f.o(x, 58.6, .9, .8, "cloth", 1.6) for x in (-3, 3)]
    f.p([(-2.6, 63), (2.6, 63), (.4, 74)], "skin", 8.6); f.p([(.6, 63), (2.6, 63), (.4, 74)], "skin", 6.4); [f.o(x, 68.6, 1, 1.1, "cloth", .6) for x in (-6.4, 6.4)]; f.p([(-8, 74), (-11, 79), (-5, 77)], "cloth", 6); f.p([(8, 74), (11, 79), (5, 77)], "cloth", 4)
BROW = [(-11.9, 56), (0, 53), (10, 69)]; POINT = [(16, 56), (28, 57), (41, 60)]; FIST = [(-11.9, 56), (-21, 47), (-11, 41)]; CATCH = [(-8, 55), (9, 45), (28, 48)]; CATCH2 = [(16, 56), (27, 52), (36, 54)]; SCRATCH = [(-11.9, 56), (-21, 65), (-8, 74)]; WAVE = [(16, 56), (26, 47), (36, 53)]
WIDE = (-6.0, 5.0)                                                                           # 近侧脚在后、远侧脚在前
def still(t=0.0, **k): b = Bone("犀", t, still=True); bend(b, **k); return b
def acts(lit):
    """每套动作：一串还没上光的人"""
    B = lambda kind, t: Bone(dict(kind) if isinstance(kind, dict) else kind, t, lit); st = lambda *a, **k: (lambda b: (setattr(b, "lit", lit), b)[1])(still(*a, **k)); o = {}
    o["站"] = [lambda i=i: rhino((lambda b: b)(Bone("犀", i / 8, lit, True))) for i in range(8)]
    o["走"] = [lambda i=i: rhino(B("犀", i / 12)) for i in range(12)]
    o["跑"] = [lambda i=i: (lambda b: rhino(b, head=(9, 1, 0), brow=1, mouth=.5, flat=max(0, b.o["bob"] - 1.6) * .9, near=pump(b, 1), far=pump(b, 0)))(B(RUN, i / 10)) for i in range(10)]
    # 起疑：耳朵先竖，头伸出去，手搭到帽檐底下；后四格来回放，脖子一点一点往前探
    k = [(.15, 2), (.5, 5), (.85, 8), (1, 9)]; o["疑"] = [lambda u=u, n=n: rhino(st(0, lean=n, dip=1.2 * u, shift=2 * u), near=pts(NEAR, BROW, u), head=(-4 * u, 3 * u, 0), squint=u > .6, ear=1, over=u > .4) for u, n in k]
    o["疑"] += [lambda a=a: rhino(st(0, lean=9 + a, dip=1.2 + .3 * a, shift=2 + .5 * a), near=[BROW[0], BROW[1], (BROW[2][0] + .7 * a, 69)], head=(-4 - 2 * a, 3 + 1.2 * a, 0), squint=1, ear=1, over=True) for a in (.6, 1.4, 1.4, .6)]
    # 喊：胳膊甩出去指着，嘴张到最大，脚往前迈开
    o["喊"] = [lambda u=u, w=w, q=q: rhino(st(0, lean=6 + 5 * w, dip=2.4 * w, feet=(MIX(-1.2, WIDE[0], w), MIX(1.2, WIDE[1], w)), shift=2 * w), near=pts(BROW, FIST, min(1, u)), far=pts(FAR, POINT, u), over=u < .4, head=(5 * w, 1, 0), brow=1, mouth=q) for u, w, q in ((.3, .3, .3), (1.08, 1, 1), (1, .9, .7), (1, .9, 1))]
    # 刹住、抓：一脚蹬出去，两只手合过去攥住，往回一带
    o["抓"] = [lambda u=u, n=n, d=d, h=h: rhino(st(0, lean=n, dip=d, feet=(-8, 6), shift=h), near=pts(NEAR, CATCH, u), far=pts(FAR, CATCH2, u), head=(6, 1, 0), brow=1, mouth=0) for u, n, d, h in ((.35, -4, 3, -2), (.8, 12, 4, 3), (1.05, 17, 5, 5), (1, 9, 4, 1.5), (1, 6, 3, .5))]
    # 跟丢：往前看、回头看，挠挠帽子底下
    o["丢"] = [lambda u=u, h=h, s=s: rhino(st(0, lean=3, dip=.4), near=[SCRATCH[0], SCRATCH[1], (SCRATCH[2][0] + s, SCRATCH[2][1] + abs(s) * .5)] if u > .9 else pts(NEAR, SCRATCH, u), head=(h, 0, 0), over=u > .4, flat=.8 * (u > .9)) for u, h, s in ((.3, 2, 0), (.7, 5, 0), (1, 7, 0), (1, 7, 1.6), (1, 7, 0), (1, 7, 1.6))]
    o["转"] = [lambda: rhino(st(0, dip=.4), front=True, near=[(-15, 56), (-19, 45), (-16, 34)])]
    # 送到门口：手往外让一让
    o["请"] = [lambda u=u: rhino(st(0, lean=2 * u), far=pts(FAR, WAVE, u), head=(4 * u, 0, 0), mouth=.35 * (u > .9)) for u in (.4, .9, 1.06, 1)]
    return o
ORDER = ("站", "走", "跑", "疑", "喊", "抓", "丢", "转", "请")
def light(make, lit, warm=.4, dark=.5, face_=1):
    FK.KIND["保安"] = lambda step=0: make(); return FK.person("保安", 0, face_, lit, warm, .1, dark).image()
def sheet(lit, **k): o = acts(lit); return {n: [light(q, lit, **k) for q in o[n]] for n in ORDER}
STEP = {"走": Bone("犀", 0).step / 12, "跑": Bone(dict(RUN), 0).step / 10}
def pack(where):
    """12 列；一行一套动作，上半张光从左边来，下半张从右边来。返回游戏要的数"""
    a = [im for lit in "lr" for q in [sheet(lit)] for n in ORDER for im in q[n]]; w = h = 0
    for im in a: x0, y0, x1, y1 = im.getbbox(); w = max(w, 48 - x0, x1 - 48); h = max(h, 98 - y0)
    w, h = (w + 1) * 2, h + 1; o = Image.new("RGBA", (w * 12, h * len(ORDER) * 2)); n = 0; book = {}
    for k in range(2):
        for j, name in enumerate(ORDER):
            m = len(acts("l")[name]); book[name] = [j, m]
            for i in range(m): o.paste(a[n].crop((48 - w // 2, 98 - h, 48 + w // 2, 99)), (i * w, (k * len(ORDER) + j) * h)); n += 1
    o.save(where); return {"cell": [w, h], "rows": len(ORDER), "acts": book, "step": {k: round(v, 3) for k, v in STEP.items()}, "stand": 3}
def desk():
    """后门的失物台：旧木桌，桌面磨亮了一截，腿朝里收，底下一根横撑；桌沿挂一块铜牌，右头搁着一本登记簿。东西由游戏摆在上头，脚底线在第 30 行"""
    from oscar_shops.scene import K
    c = K(72, 54); P = c.poly
    for x, d, l in ((8, 1, 4.6), (59, -1, 3)): P([(x, 36), (x + 5, 36), (x + 4 + d, 53), (x + 1 + d, 53)], "wood", l); c.line([(x + (0 if d > 0 else 1), 36), (x + 1 + d, 52)], "wood", l + 2.4)
    P([(13, 45), (59, 45), (59, 47), (13, 47)], "wood", 2.6); c.line([(13, 45), (40, 45)], "wood", 4.4)
    P([(2, 30), (70, 30), (69, 34), (3, 34)], "wood", 5.4); P([(5, 34), (67, 34), (66, 40), (6, 40)], "wood", 3.2); P([(5, 34), (28, 34), (22, 40), (6, 40)], "wood", 4.2); P([(52, 34), (67, 34), (66, 40), (57, 40)], "wood", 2.2)
    c.line([(3, 30), (48, 30)], "wood", 8.6); c.line([(48, 30), (69, 30)], "wood", 7); P([(16, 31), (33, 31), (30, 33), (19, 33)], "wood", 6.6); c.line([(5, 35), (66, 35)], "wood", 1.4)
    P([(25, 35), (47, 35), (46, 42), (26, 42)], "gold", 5.6); P([(25, 35), (35, 35), (33, 42), (26, 42)], "gold", 7.4); c.line([(26, 35), (45, 35)], "gold", 9.4); c.line([(27, 41), (45, 41)], "gold", 4)
    P([(56, 26), (67, 26), (68, 30), (55, 30)], "wine", 4); P([(56, 26), (61, 26), (61, 30), (55, 30)], "wine", 5.6); P([(57, 24.6), (62, 25.6), (66, 24.8), (67, 26.4), (56, 26.4)], "cloth", 8.6); [c.rect(*q, "gold", 8) for q in ((62, 23, 63, 26), (63, 21, 64, 24), (64, 19, 65, 22))]
    return c.image()
if __name__ == "__main__":
    o = sheet("l", warm=.5, dark=0); im = Image.new("RGB", (12 * 84, len(ORDER) * 92), (47, 55, 70))
    for j, n in enumerate(ORDER): [im.paste(q, (i * 84 - 6, j * 92 - 8), q) for i, q in enumerate(o[n])]
    im.resize((im.width * 2, im.height * 2), 0).save(os.environ["S"] + "/guard.png"); print(pack(os.environ["S"] + "/保安.png")); d = desk(); b = Image.new("RGB", d.size, (47, 55, 70)); b.paste(d, (0, 0), d); [b.paste(q, (4 + i * 17, 31 - q.height), q) for i, n in enumerate(("man_jar", "gold_watch", "old_bowl")) for q in [(lambda a: a.crop(a.getbbox()))(Image.open(Path(__file__).resolve().parents[2] / f"art/oscar/bag/{n}.png").convert("RGBA"))]]; b.resize((720, 540), 0).save(os.environ["S"] + "/desk.png")
