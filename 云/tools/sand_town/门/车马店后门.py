"""车马店那扇小门：镇上那头推不动，暗渠那头有头牛卧着顶住它。喂一把草，牛起身走开，门就通了（cloud_steam/scripts/stable_door.gd 放）。
牛用 sand_town_folk_art.py 的骨架，只多几个姿势；门板用 门画.py 的。出 art/sand_town/门/车马店后门/ 的 门牛.png、门牛.json、看图.png；--装 = 连 cloud_steam/art/newlook/stable_door.* 一起写
"/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B tools/sand_town/门/车马店后门.py"""
import sys, json, math
from pathlib import Path
R = Path(__file__).resolve().parents[4]; sys.path[:0] = [str(R / "云/tools"), str(Path(__file__).resolve().parent)]
import numpy as np
from PIL import Image
import sand_town_folk_art as F, sand_folk_art as A
from 门画 import 木板门, 木
MID, Cel, ell = F.MID, F.Cel, None
OUT = R / "云/art/sand_town/门/车马店后门"

# ---------------------------------------------------------------- 牛
def head(c, hd, ang, shut, jaw=0., ear=0., neck=(15, 20), lift=0., asleep=False):
    """头朝哪边低都行：ang = 鼻子往下多少度"""
    s, k = math.sin(math.radians(ang)), math.cos(math.radians(ang)); U = lambda x, h: (hd[0] + x * k + h * s, hd[1] - x * s + h * k)      # 头自己的坐标：x 往鼻子、h 往角
    c.ribbon([U(-3.5, 2), U(-6, 7), U(-11.5, 8)], lambda t: 1.6 - .9 * t, lambda t: 1.6 - .9 * t, "horn", -.24)
    c.ribbon([neck, ((neck[0] + hd[0]) / 2, (neck[1] + hd[1]) / 2 + lift), U(-1, .5)], lambda t: 9.0 - 3.8 * t, lambda t: 7.4 - 2.8 * t, "ox", 0)
    c.ribbon([U(-4, 0), U(3, .2), U(10, 0), U(13.4, -.2 - jaw * .7)], lambda t: 5.2 - 1.9 * t, lambda t: 4.6 - 1.3 * t + jaw * .5 * t, lambda a, t: np.where(t > .74, MID["horn"], MID["ox"]), .02)
    n, e = U(12.4, 1.6), U(2., 2.); near = F.near; c.cell(A.FX + near(n[0]), A.FY - near(n[1]), "mud", 0); ex, ey = A.FX + near(e[0]), A.FY - near(e[1])
    for i in (0, 1):
        if shut: c.cell(ex + i, ey + 1, "dark", 0)
        else: c.cell(ex, ey + i, "eye", 3); c.cell(ex + 1, ey + i, "eye", 0)
    c.ribbon([U(-4.4, .6), U(-7, -1 + ear), U(-9, -3.6 + ear * 2)], lambda t: .8 + 1.3 * math.sin(t * 3), lambda t: .8 + 1. * math.sin(t * 3), "ox", .5)
    c.ribbon([U(-4, 3), U(-7, 7.5), U(-14, 8.5)], lambda t: 2. - 1.2 * t, lambda t: 2. - 1.2 * t, "horn", .05)

def lie(br=0., **h):
    """卧着：屁股顶着门（左边），前腿跪在胸底下，后腿往前伸。br = 吸气时肚子鼓多少"""
    c = Cel()
    c.ribbon([(8, 7), (18, 3.4), (10, 2.4)], lambda t: 3.6 - 1. * t, lambda t: 3. - .8 * t, "ox", -.3)      # 远处那条前腿
    c.ribbon([(-24, 17), (-28.5, 13), (-31.5, 15)], 1.3, 1.3, "ox", -.1)                                       # 尾巴根，往门缝里去
    c.ribbon([(19, 13.6), (8, 12.6 + br * .4), (-8, 11.8 + br * .5), (-19, 13)], lambda t: 9.2 + br + 3. * math.sin(t * 3.), lambda t: 9.6 + 1.6 * math.sin(t * 3.1), "ox", 0)
    c.ell(14, 14., 7.6, 9.4, "ox", .05)
    c.ell(-17.5, 11.6, 10.4, 10.4, "ox", .06)                                                                  # 大腿
    c.ribbon([(-13, 6.5), (-4, 3.4), (4, 2.6)], lambda t: 3.8 - 1.5 * t, lambda t: 3.4 - 1.2 * t, lambda a, t: np.where(t > .55, MID["mud"], MID["ox"]), .02); c.poly([(3, 4.4), (8.6, 3.2), (9.4, .2), (3, .2)], "mud", 1)
    c.ribbon([(13, 8), (24, 3.6), (15, 2.4)], lambda t: 4. - 1.2 * t, lambda t: 3.2 - .9 * t, lambda a, t: np.where(t > .6, MID["mud"], MID["ox"]), .04)      # 近处那条，跪着
    head(c, **h); return c.down()

def up_(ur, uf, legs, tail=((-29, 25), (-29, 13)), **h):
    """站起来的几格：牛先抬屁股，前腿还跪着。ur、uf = 后半身、前半身比站着低多少"""
    c = Cel(); q = lambda x: uf + (ur - uf) * min(1, max(0, (20 - x) / 41)); L = legs
    F.oxleg(c, (14, 23 + uf), L[0], False, False); F.oxleg(c, (-14, 23 + ur), L[1], False, True)
    c.ribbon([(-23, 35 + ur), (tail[0][0], tail[0][1] + ur), (tail[1][0], tail[1][1] + ur)], 1.3, 1.3, "ox", -.1); c.ell(tail[1][0], tail[1][1] - 1.2 + ur, 1.9, 3., "dark", 0)
    c.ribbon([(20, 32.5 + q(20)), (9, 29.6 + q(9)), (-7, 27.6 + q(-7)), (-21, 30 + q(-21))], lambda t: 9.6 + 3.2 * math.sin(t * 3.), lambda t: 7.6 + .9 * math.sin(t * 6.2), "ox", 0)
    c.ell(-20, 30.5 + ur, 8.2, 9., "ox", .06); c.ell(14.5, 30.5 + uf, 7.6, 10.4, "ox", .05)
    F.oxleg(c, (13, 22.5 + uf), L[2], True, False); F.oxleg(c, (-18, 24 + ur), L[3], True, True); head(c, **h); return c.down()

STAND = [(20, 0, 0), (-11.5, 0, 0), (11.5, 0, 0), (-20, 0, 0)]; KNEEL = [(12, 0, 70), (-11.5, 0, 0), (5, 0, 70), (-20, 0, 0)]
SLEEP = dict(hd=(34.5, 7.2), ang=16, shut=True, neck=(16, 17))
def walk():
    """走的十二格借原来那头牛的"""
    F.canvas("niu"); fs = F.niu_anims()["walk"][0]; return [F.render(("niu", q))[0] for q in fs]
def cow():
    F.canvas("niu"); f = []
    for br, e in ((0, 0), (.5, 0), (1., 0), (.5, .9)): f.append(lie(br, **{**SLEEP, "ear": e}))                                    # 0-3 睡着喘气
    f.append(lie(.6, hd=(35, 10.5), ang=4, shut=True, ear=.6, neck=(16, 18)))                                                      # 4 闭着眼闻一下
    f.append(lie(.6, hd=(35, 11.5), ang=-4, shut=True, ear=1., jaw=1, neck=(16, 18)))                                             # 5 鼻子往草那边伸
    f.append(lie(.4, hd=(33, 20), ang=22, shut=False, ear=1.4, neck=(16, 20), lift=1))                                            # 6 醒了
    f.append(lie(.8, hd=(33.5, 23), ang=34, shut=False, ear=0, neck=(16, 21), lift=1))                                            # 7
    f.append(up_(-10, -16, [(14, 0, 70), (-9, 0, 0), (7, 0, 70), (-15, 0, 0)], hd=(36, 13), ang=30, shut=False, neck=(17, 18)))       # 8 屁股先起
    f.append(up_(-3.5, -14, KNEEL, hd=(36, 14), ang=34, shut=False, neck=(17, 20), ear=1))                                         # 9
    f.append(up_(0, -9, [(20, 0, 0), (-11.5, 0, 0), (8, 0, 60), (-20, 0, 0)], hd=(35, 22), ang=40, shut=False, neck=(17, 26)))      # 10 一条前腿踩实
    f.append(up_(.3, -3, STAND, hd=(34, 29), ang=46, shut=False, neck=(16, 31), ear=-1))                                         # 11
    f.append(up_(0, -1, STAND, hd=(35, 22), ang=56, shut=False, neck=(17, 28)))                                                 # 12 低头
    for j, e in ((0, 0), (1.2, 0), (0, 1.)): f.append(up_(0, -2, STAND, hd=(36.5, 13.5), ang=66, shut=j > 0, jaw=j, ear=e, neck=(18, 25)))      # 13-15 吃
    for a in f: a[A.FY + 1:] = 0
    return f

# ---------------------------------------------------------------- 门板、尾巴、草
def 拱(w, h):
    m = np.zeros((h, w), bool); c = (w - 1) / 2; r = w / 2
    for y in range(h):
        for x in range(w): m[y, x] = y >= r or math.hypot(x - c, y - r) < r + .2
    return m
HAIR = [(48, 36, 33), (74, 56, 48), (98, 77, 66), (122, 100, 86)]
def town(gap=2, push=0):
    """镇上那头的门板 13×36，右边留一条缝，缝里露着牛毛。push = 推了一下，板往里歪"""
    w, h = 13, 36; a = np.zeros((h, w, 4), np.uint8); d = 木板门(w - gap, h, (4, 4, 3), 7, 磨=(.7, .5), 横=(.22, .7)); d[..., :3] = (d[..., :3] * np.array([.80, .70, .66])).round()
    a[...] = (22, 11, 9, 255); a[:, :w - gap] = d
    if push: a[:, 0] = (22, 11, 9, 255); a[0:1, :] = (22, 11, 9, 255)
    for y in range(17, 34):                                          # 牛顶在后头：缝里一溜毛，一撮撮戳出来
        for x in range(w - gap, w): a[y, x, :3] = HAIR[(1 if x == w - gap else 2) + (y * 7 + x) % 3 // 2]
        if y % 4 == 1: a[y, w - gap - 1, :3] = HAIR[2]
    a[~拱(w, h)] = 0; return a
def leaf(w, open_=0.):
    """暗渠那头的门板 19×37。open_ = 往外开了几成：正面看着越来越窄，露出后头的黑"""
    W, h = 19, 37; m = 拱(W, h); d = 木板门(W, h, (5, 5, 5, 4), 12, 磨=(.3, .5), 横=(.25, .72)); d[..., :3] = (d[..., :3] * np.array([.84, .74, .68])).round(); d[~m] = 0
    if open_ <= 0: return d
    a = np.zeros((h, W, 4), np.uint8); n = max(3, round(W * math.cos(open_ * math.pi / 2)))
    for x in range(n): s = d[:, min(W - 1, int(x * W / n))].copy(); s[:, :3] = (s[:, :3] * (1 - .3 * open_)).astype(np.uint8); a[:, x] = s
    e = a[:, n - 1]; e[e[:, 3] > 0, :3] = 木[4]; return a          # 门边朝着太阳，一线亮
def tail(k):
    """从门缝里扫出来的尾巴，42×38，缝在 (10, 10)。k 0～6：探出来、往外甩开、落下来、扫过门板、收回去"""
    a = np.zeros((38, 42, 4), np.uint8); G = (10, 10); P = [[G, (13, 10), (16, 13)], [G, (16, 3), (25, 5)], [G, (22, 5), (31, 14)], [G, (22, 14), (27, 25)], [G, (15, 20), (16, 29)], [G, (12, 18), (5, 25)], [G, (12, 14), (13, 18)]][k]
    B = lambda t: tuple((1 - t) ** 2 * P[0][i] + 2 * t * (1 - t) * P[1][i] + t * t * P[2][i] for i in (0, 1))
    def dot(x, y, c):
        if 0 <= x < 42 and 0 <= y < 38: a[y, x] = (*c, 255)
    for i in range(61):
        t = i / 60; x, y = map(round, B(t)); w = 3 if t < .45 else 2
        for d in range(w):
            for e in range(2): dot(x + e, y + d, (150, 128, 110) if d == 0 else HAIR[2] if d < w - 1 else HAIR[1])
    (x0, y0), (x1, y1) = B(.86), B(1.); L = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / L, (y1 - y0) / L; n = 5 if k in (0, 6) else 10
    for i in range(n * 2):                                           # 尾巴尖那撮毛：中间鼓、末梢散
        r = i / (n * 2); wide = 2.6 * math.sin(min(1, r * 1.5 + .25) * math.pi * .75)
        for q in range(-3, 4):
            if abs(q) <= wide and not (r > .7 and (q + k) % 2): dot(round(x1 + ux * r * n - uy * q), round(y1 + uy * r * n + ux * q), HAIR[1] if q <= -1 and abs(ux) > .4 or q >= 2 else (40, 28, 27))
    return a
GREEN = [(58, 62, 36), (86, 90, 44), (122, 122, 56), (164, 156, 78), (206, 190, 112)]
def grass(k, w=24, h=20):
    """水边那丛草。k 0/1 = 风里两格，2 = 拔走一把以后（右半边矮了）"""
    a = np.zeros((h, w, 4), np.uint8); r = np.random.default_rng(5)
    for i in range(17):
        x = 3 + r.random() * (w - 7); H = 8 + r.random() * 10; lean = (x - w / 2) * .45 + r.normal() * 1.2 + (1 if k == 1 else 0); tone = int(r.integers(0, 3)); n = int(H * (.35 if k == 2 and x > w * .5 else 1))
        for j in range(n):
            t = j / H; X, Y = round(x + lean * t * t), h - 1 - j
            if 0 <= X < w and 0 <= Y < h: a[Y, X] = (*GREEN[min(4, tone + (1 if t > .5 else 0) + (1 if t > .85 else 0))], 255)
    return a
def bunch():
    """她拔起来的那把，扔在牛嘴边"""
    a = np.zeros((7, 16, 4), np.uint8); r = np.random.default_rng(9)
    for i in range(22):
        x, y, L = r.integers(0, 9), r.integers(1, 7), r.integers(4, 9)
        for j in range(L): X, Y = x + j, y - (j > L * .6); X < 16 and a.__setitem__((max(0, Y), X), (*GREEN[int(r.integers(0, 4))], 255))
    return a

def sheet():
    parts = {"cow": cow(), "walk": walk(), "town": [town(), town(3, 1)], "leaf": [leaf(19, v) for v in (0, .3, .62, .86, .97)], "tail": [tail(k) for k in range(7)], "grass": [grass(k) for k in range(3)], "bunch": [bunch()]}
    W = 800; x = y = row = 0; at = {}; A_ = Image.new("RGBA", (W, 600))
    for n, fs in parts.items():
        at[n] = []
        for f in fs:
            im = Image.fromarray(f.astype(np.uint8)); w, h = im.size
            if x + w > W: x, y, row = 0, y + row, 0
            A_.paste(im, (x, y)); at[n].append([x, y, w, h]); x += w; row = max(row, h)
    return A_.crop((0, 0, W, y + row)), at
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); im, at = sheet(); im.save(OUT / "门牛.png"); J = dict(_comment="云/tools/sand_town/门/车马店后门.py 出的，别手改。每件一格一格的 [x, y, 宽, 高]", cells=at); (OUT / "门牛.json").write_text(json.dumps(J, ensure_ascii=False))
    if "--装" in sys.argv: im.save(R / "cloud_steam/art/newlook/stable_door.png"); (R / "cloud_steam/art/newlook/stable_door.json").write_text(json.dumps(J, ensure_ascii=False))
    b = Image.new("RGBA", im.size, (206, 150, 106, 255)); b.alpha_composite(im); b.resize((b.width * 2, b.height * 2), 0).save(OUT / "看图.png"); print(im.size)
