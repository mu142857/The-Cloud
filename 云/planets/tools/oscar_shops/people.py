"""店里这几位站在街上的样子。身子全用 oscar_look/folk.py 里原来那些，只换姿势和手里的东西。
每位两张：平时、看不见你的时候（鼹老板举放大镜、企鹅师傅帽子盖住眼、长颈鹿先生抬头、鸮先生把头转到后面）。
sprite(名字, face, lit, warm) → RGBA。名字后面带「忙」的是看不见你那张。"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from oscar_look import folk as FK
from oscar_look.folk import F, arm, suit, tophat, hat
from oscar_look.kit import K
class Pose(F):
    """姿势里的 u：0 = 平时，1 = 看不见你，中间是换过去的那几格。抬高 up：脚底下垫了东西；nod=(支点x, 支点y, 几度, 从多高往上)：头单独转，脖子顺着弯，不是一刀切开"""
    def __init__(s, up=0, nod=None, air=0.0): super().__init__(); s.up = up; s.nod = nod; s.air = air
    def at(s, x, y):
        if s.nod:
            px, py, deg, y0 = s.nod; u = min(1, max(0, (y - y0) / max(1, py - y0))); a = math.radians(deg) * u * u * (3 - 2 * u)
            x, y = px + (x - px) * math.cos(a) - (y - py) * math.sin(a), py + (x - px) * math.sin(a) + (y - py) * math.cos(a)
        x, y = super().at(x, y); u = min(1, max(0, (y - 20) / 16)); return x, y + s.up + s.air * u * u * (3 - 2 * u)      # air：吸一口气，肩和头跟着起来，脚不动
def jar(f, x, y, k=1.0):
    """满姨的罐子：红土、短颈、鼓肚子，一条旧麻绳"""
    q = lambda *a: [(x + u * k, y + v * k) for u, v in a]
    f.p(q((-3, 0), (3, 0), (7, 5), (7.4, 9), (4, 13), (-4, 13), (-7.4, 9), (-7, 5)), "leaf", 6); f.p(q((-3, 0), (0, 0), (-1, 13), (-4, 13), (-7.4, 9), (-7, 5)), "leaf", 8); f.p(q((3, 0), (7, 5), (7.4, 9), (4, 13), (2.6, 13), (4.4, 7), (1.6, 0)), "leaf", 4)
    f.p(q((-3.4, 12.6), (3.4, 12.6), (3.6, 14.4), (4.8, 16), (-4.8, 16), (-3.6, 14.4)), "leaf", 7); f.n(q((-4.6, 16), (3.6, 16)), "leaf", 9.4); f.n(q((-3.6, 12.6), (3.6, 12.6)), "cloth", 7)
def lens(f, x, y, r=5):
    """放大镜：铜圈，厚玻璃，把手捏在爪子里"""
    f.n([(x - 1, y - r), (x - 3.4, y - r - 7)], "wood", 5, 2); f.o(x, y, r, r, "gold", 8); f.o(x, y, r - 1.5, r - 1.5, "glass", 8.6); f.n([(x - 2, y + 1), (x + .6, y + 2.6)], "glass", 11)
MIX = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b))
def mole(f, u=0):
    busy = u > .5
    f.k = .86; o = {"coat": ("wine", 3.6), "vest": "gold", "hat": "", "dn": "", "up": ""}
    m, l = o["coat"]; arm(f, [(9, 32), (14, 29), (15, 26)], m, l - 1, 5, "leaf", 7); suit(f, 34, 15, 10, 9.4, m, l, 0, "stone", "gold", 3)
    # 秃脑门，两边一圈灰毛；鼻子比脸还长
    f.p([(-9, 34), (-11, 43), (-6, 51), (3, 53), (9, 49), (18, 42), (17, 39), (9, 37), (4, 33)], "cloth", 3.6); f.p([(-9, 34), (-11, 43), (-6, 51), (2, 52), (-3, 45), (-3, 35)], "cloth", 5.4); f.p([(4, 33), (9, 37), (17, 39), (18, 42), (8, 42), (0, 38)], "cloth", 2.4)
    f.p([(-11, 38), (-13, 43), (-10, 48), (-6, 47), (-5, 41), (-7, 37)], "cloth", 8); f.p([(-7, 37), (-5, 41), (-6, 47), (-4, 45), (-3, 40)], "cloth", 6.4); f.n([(-5, 51), (1, 53)], "skin", 9)
    f.o(18, 41, 2.6, 2.4, "leaf", 9)
    if not busy: f.o(5, 46, 2.4, 1.4, "cloth", 1)
    if u < .3: f.o(3, 51.4, 3.2, 2, "gold", 8); f.o(3, 51.6, 2, 1, "glass", 9.4); f.n([(-6, 47), (1, 50.6)], "gold", 6)
    jar(f, *MIX((14, 17), (20, 25), u), 1 - .05 * u)
    if u: x, y = MIX((-3, 26), (8.4, 46.4), u); lens(f, x, y, 5.4); arm(f, [(-8, 32), (-2 - 3 * (1 - u), 27 - 4 * (1 - u)), (x - 3.8, y - 11.4)], m, l + 1.6, 5, "leaf", 8); arm(f, [(8, 31), MIX((11, 22), (12, 24), u), MIX((11, 19), (17, 26), u)], m, l - .4, 5, "leaf", 7)
    else: arm(f, [(-8, 32), (-7, 22), (7, 21)], m, l + 1.6, 5, "leaf", 8)
def boxes(f, h=34):
    """他脚底下那摞帽盒：圆的，一只比一只小，颜色不一样，最底下那只被踩扁了一点"""
    y = 0
    for w, t, m, l in ((15, 11, "wine", 4), (13, 10, "stone", 6), (11.4, 9, "cloth", 7.4)):
        f.p([(-w, y), (w, y), (w - .4, y + t - 2.6), (-w + .4, y + t - 2.6)], m, l); f.p([(-w, y), (-w * .5, y), (-w * .5, y + t - 2.6), (-w + .4, y + t - 2.6)], m, l + 1.6); f.p([(w * .5, y), (w, y), (w - .4, y + t - 2.6), (w * .56, y + t - 2.6)], m, l - 1.4)
        f.p([(-w - .8, y + t - 3.6), (w + .8, y + t - 3.6), (w + .4, y + t), (-w - .4, y + t)], m, l + .8); f.n([(-w - .4, y + t - .4), (w * .4, y + t - .4)], m, l + 3); f.p([(-1.6, y), (1.4, y), (1.4, y + t), (-1.6, y + t)], "gold", 6.4); y += t
    for sx in (-1, 1): f.p([(0, y), (sx * 5, y + 2.6), (sx * 6, y + .4), (sx * 2, y - .8)], "gold", 7 - sx)
    return y
def penguin(f, u=0):
    hold = f.air; f.air = f.up = 0; y = boxes(f); f.air = hold; f.up = y + 1; m, l = "cloth", 2.2
    for x in (-4, 3): f.p([(x - 3, 2.4), (x + 4, 2.4), (x + 6, 0), (x - 3, 0)], "gold", 6.4)
    f.p([(-9, 30), (-11, 16), (-8, 3), (6, 3), (10, 14), (8, 30)], m, l); f.p([(-9, 30), (-11, 16), (-8, 3), (-4, 3), (-6, 16), (-4, 30)], m, l + 2); f.p([(-1, 29), (7, 29), (9, 14), (5, 4), (-2, 4), (-4, 15)], "cloth", 8.6); f.p([(4, 29), (7, 29), (9, 14), (5, 4), (3, 14)], "cloth", 6.6)
    f.p([(-5, 29), (-2, 30), (0, 16), (-1, 5), (-5, 5), (-7, 16)], "wine", 4.6); f.p([(0, 28), (6, 28), (5, 25), (1, 25)], "gold", 7)          # 小马甲、领结
    f.p([(-8, 30), (-9, 39), (-3, 45), (5, 44), (8, 38), (7, 30)], m, l + .6); f.p([(-8, 30), (-9, 39), (-3, 45), (0, 44), (-4, 38), (-3, 30)], m, l + 2.6); f.p([(1, 41), (6, 42), (8, 38), (6, 33), (0, 32), (-2, 36)], "cloth", 8.8); f.p([(1, 34.6), (6, 35), (6, 33), (0, 32), (-2, 35)], "cloth", 6.8); f.p([(6, 40), (17, 36.6), (6, 34.4)], "gold", 8.6); f.p([(6, 36), (16, 36.4), (6, 34.4)], "gold", 6)
    if u < .9: f.o(4, 39.4, 1.4, 1.5, "cloth", 9); f.o(4.4, 39.4, .7, .8, "cloth", 0)
    tophat(f, -1 + 2 * u, 43.4 - 6 * u, 7 + 2 * u, 17, "cloth", 2.2, "wine", -1.4 + 2.8 * u)                          # 帽子一格一格滑下来，最后只剩嘴
    # 两只翅膀：抻着一条软尺
    f.p([(-7, 28), (-3, 29), (12, 34), (15, 32), (12, 30), (-5, 21)], m, l + 1.8); f.p([(5, 27), (8, 28), (17, 26), (19, 24), (16, 23), (6, 23)], m, l + .6)
def tape(c, pts):
    """软尺：两格宽的一条黄带子，垂下来的那头卷着"""
    c.line(pts, "gold", 8.6, 2); c.line([(x, y + 1) for x, y in pts], "gold", 6)
def moose(f, busy=False):
    """量头的那位：角太大，什么帽子都戴不进去。缩着脖子不敢动"""
    FK.bull(f, 0, {"coat": ("stone", 3.4), "vest": "wine", "hat": "", "dn": "杖"})
def giraffe(f, u=0):
    busy = u > .5; f.nod = (4, 95, 50 * u, 66) if u else None
    FK.giraffe(f, 0, {"coat": ("wood", 4.4), "dn": "", "up": "报" if not busy else ""})
    if busy: hold = f.nod; f.nod = None; arm(f, [(-7, 57), (-10, 46), (-3, 40)], "wood", 5.8, 4); f.p([(6, 44), (14, 46), (15, 35), (7, 33)], "wine", 2); f.p([(6, 44), (14, 46), (14, 43.6), (6.4, 41.6)], "wine", 5); f.nod = hold      # 大衣口袋豁着
def owl(f, u=0):
    """典当行老板：深绿……没有绿，石青马甲、金链子。1：整个头转到后面，只看见后脑勺；中间两格是侧脸、半个后脑勺"""
    FK.owl(f, 0, {"coat": ("stone", 3.4), "hat": "圆" if not u else ""})
    if u:
        d = 0 if u > .9 else 3 if u > .5 else 7                                                                  # 脸往右边转走，露出多少后脑勺
        f.p([(-13, 46), (-14, 58), (-12, 67), (-6, 62), (6, 62), (13, 67), (14, 57), (12, 46), (0, 43)], "wood", 5.2); f.p([(-13, 46), (-14, 58), (-12, 67), (-6, 62), (-7, 46)], "wood", 7); f.p([(13, 67), (14, 57), (12, 46), (7, 45), (9, 62)], "wood", 3.6)
        for y, w in ((58, 7), (53.4, 8), (49, 7)): [f.p([(x - 1.8, y), (x + 1.8, y), (x, y - 3)], "wood", 7.4 - (x > 0) * 1.6) for x in np.linspace(-w, w, 4) if x < 10 - d * 1.6]
        if d: f.p([(14 - d * 1.5, 46), (13 - d * 1.5, 54), (14 - d * 1.5, 61), (13, 62), (14.6, 57), (13, 47)], "cloth", 8); f.p([(12, 56), (17.6, 53), (12.6, 50.4)], "gold", 7)
        if d > 5: f.o(9.6, 56, 2.6, 2.8, "gold", 8.6); f.o(10.6, 56, 1.2, 1.6, "cloth", .6)
        hat(f, "圆", 0, 63, 7)
def hippo(f, busy=False): FK.hippo(f, 0, {"coat": ("cloth", 7.6), "hat": "", "up": "", "dn": ""}); f.p([(6, 38), (20, 38), (20, 33), (6, 33)], "cloth", 9); f.p([(10, 38), (17, 38), (17, 48), (15, 50), (15, 54), (12, 54), (12, 50), (10, 48)], "glass", 7); f.p([(10, 38), (13, 38), (13, 50), (12, 54), (12, 50), (10, 48)], "glass", 9); f.p([(11, 54), (16, 54), (16, 57), (11, 57)], "gold", 7); arm(f, [(-12, 48), (-13, 38), (8, 36)], "skin", 6.6, 6)
def bare(who, f, o):
    """原来那位，手先空着，手里的东西下面自己画"""
    was = FK.hands; FK.hands = lambda *a, **k: None
    try: who(f, 0, o)
    finally: FK.hands = was
def snail(f, busy=False):
    """擦鞋的：一手鞋刷，一手拎着一只擦得发亮的靴子"""
    m, l = "cloth", 3.6; bare(FK.snail, f, {"coat": (m, l), "shell": "copper", "hat": "舌"}); f.p([(-4, 46), (6, 46), (7, 26), (4, 18), (-3, 18), (-5, 30)], "wood", 5); f.p([(-4, 46), (0, 46), (0, 18), (-3, 18), (-5, 30)], "wood", 7)      # 皮围裙
    f.p([(9, 34), (15, 34), (15, 27), (21, 25), (22, 22), (9, 22)], "wine", 4.4); f.p([(9, 34), (11, 34), (11, 22), (9, 22)], "wine", 7); f.n([(9, 21), (22, 21)], "cloth", 1.6); f.n([(17, 25), (20, 24.4)], "wine", 11)
    arm(f, [(5, 47), (12, 42), (12, 35)], m, l - .6, 4, "skin", 7); arm(f, [(-5, 47), (-3, 36), (8, 37)], m, l + 1.6, 4, "skin", 8); f.p([(8, 40), (17, 40), (17, 37.6), (8, 37.6)], "wood", 7); f.n([(8, 36.6), (17, 36.6)], "cloth", 9)
def rhino(f, busy=False):
    """保安：忙 = 看见你了，胳膊抬起来指着"""
    if busy: bare(FK.rhino, f, {}); arm(f, [(4, 56), (16, 51), (30, 61)], "stone", 6.4, 7.4, "skin", 9); f.n([(31, 62), (36, 64)], "skin", 9.6, 2)
    else: FK.rhino(f, 0, {})
WHO = {"鼹": mole, "企鹅": penguin, "麋": moose, "长颈": giraffe, "鸮": owl, "河马": hippo, "蜗牛": snail, "犀": rhino}
def make(kind, busy=0, air=0.0): f = Pose(air=air); WHO[kind](f, busy); return f
def sprite(kind, busy=0, face=1, lit="l", warm=.5, red=.1, dark=0.0, air=0.0):
    busy = float(busy); k = "店_" + kind; FK.KIND[k] = lambda step=0: make(kind, busy, air); return Image_(FK.person(k, 0, face, lit, warm, red, dark))
def Image_(c): return (c if hasattr(c, "image") else c.c).image()
if __name__ == "__main__":
    from PIL import Image; import os
    U = (0, .35, .7, 1); o = Image.new("RGB", (4 * 84 * 2, 4 * 96), (47, 55, 70))
    for i, n in enumerate(("鼹", "企鹅", "长颈", "鸮")): [o.paste(q := sprite(n, b), (j * 84 + i % 2 * 336, i // 2 * 96), q) for j, b in enumerate(U)]
    for i, n in enumerate(("河马", "蜗牛", "麋", "犀")): [o.paste(q := sprite(n, 0, air=b), (j * 84 + i % 2 * 336, 192 + i // 2 * 96), q) for j, b in enumerate((0, .7, 1.4, .7))]
    o.resize((o.width * 3, o.height * 3), 0).save(os.environ["S"] + "/pp.png")
