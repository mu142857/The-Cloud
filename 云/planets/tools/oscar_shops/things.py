"""偷得到、卖得掉的东西，一样一张（界面里按一半大小画，和 art/steal/item_*.png 同一套）。陶碗、陶片、铜铃、零钱用砂岩星现成的那几张。"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oscar_shops.faces import Cv, R, shape, cord, fold, ring, eye, jar, lens, frame, tuft, RIM, DARK, CREAM, WINE, GOLD, BRASS, WOOD, INK, STONE, GLASS, SKIN, CLAY, FK_
P = Path(__file__).resolve().parents[2]
OLD = {"old_bowl": "item_clay_bowl", "dug_shard": "item_shard_scrap", "shop_bell": "item_copper_bell", "small_change": "item_coin"}
def cv(w, h): return Cv(w, h)
def man_jar(): c = cv(48, 50); jar(c, 24, 26, .54); return c
def spare_lens(): c = cv(40, 40); g = lens(c, 24, 15, 10, (-.7, .71), 20); c.add(c.mask("18,10 23,7 20,18 16,18") & g, 1); frame(c, 24, 15, 10); return c
def price_tags():
    c = cv(40, 34)
    for i, a in enumerate((-22, -4, 14)): t = np.radians(a); r = lambda x, y: (17 + i * 2 + x * np.cos(t) - y * np.sin(t), 18 + x * np.sin(t) + y * np.cos(t)); m = shape(c, [(*r(*q),) for q in ((-11, 0), (-6, -7), (14, -7), (14, 7), (-6, 7))] , CREAM, .2, -1 + i * .7); c.flat(c.mask(ring(*r(-6, 0), 1.6, 1.6, 8)), DARK); i == 2 and [cord(c, [(*r(x - 1.6, 0), 1), (*r(x, -3), 1), (*r(x + 1.6, 0), 1), (*r(x, 3), 1), (*r(x - 1.6, 0), 1)], WINE, .4) for x in (1, 6, 11)]
    cord(c, [(12, 14, 1), (4, 9, 1), (3, 3, 1), (9, 2, 1)], WINE, .6); return c
def top_hat():
    c = cv(52, 26); shape(c, "11,18 12,9 26,7 40,9 41,18", INK, .5, .4); cord(c, [(12, 12, 2.6), (26, 10.6, 2.8), (40, 12, 2.6)], WINE, .4); cord(c, [(3, 17, 2.4), (12, 20.4, 3), (26, 21.6, 3.2), (40, 20.4, 3), (49, 17, 2.4)], INK, 1.6); return c
def hat_pin(): c = cv(40, 40); cord(c, [(5, 35, 1), (18, 22, 1.2), (30, 10, 1.4)], BRASS, 1.4); shape(c, ring(31, 9, 6.4, 6.4, 12), CREAM, 1, .8); c.flat(c.mask(ring(32.6, 6.8, 1.6, 1.4, 8)), (255, 250, 236)); return c
def feather():
    c = cv(46, 40); m = shape(c, "8,34 10,24 18,13 30,5 42,3 40,14 31,24 20,30 12,33", R("wine", 2, 9.6), .4, .3); cord(c, [(3, 38, 1.2), (12, 29, 1.3), (25, 16, 1.1), (39, 6, .8)], CREAM, .8)
    for t in (.2, .35, .5, .65, .8): x, y = 8 + 32 * t, 33 - 28 * t; c.line([(x, y), (x + 5, y - .6 - 4 * t)], -2, m); c.line([(x, y), (x - 1, y - 6)], -1, m)
    return c
def ribbon():
    c = cv(40, 36); shape(c, ring(18, 19, 14, 13, 16), WINE, .7, .4); [cord(c, [(u, v, 1) for u, v in ring(18, 19, r, r * .92, 14)[:12]], WINE, 1.8) for r in (10, 6)]; c.flat(c.mask(ring(18, 19, 2.6, 2.4, 9)), DARK); shape(c, "28,26 37,30 38,34! 34,32! 31,35! 24,31", WINE, .4, 1); return c
def tape():
    c = cv(42, 34); shape(c, ring(16, 18, 13, 12, 16), GOLD, .6, -.2); [cord(c, [(u, v, 1) for u, v in ring(16, 18, r, r * .92, 14)[:12]], GOLD, 1.6) for r in (9, 5)]; c.flat(c.mask(ring(16, 18, 2.2, 2, 9)), DARK); m = shape(c, "16,24 38,25 39,30 16,31", GOLD, .3, .8); [c.line([(x, 26), (x, 28 + (i % 2) * 2)], GOLD[1], m) for i, x in enumerate((23, 27, 31, 35))]; return c
def deposit():
    c = cv(42, 32); shape(c, "10,4! 30,1! 33,14! 12,16!", R("glass", 3, 9), .2, .3); m = shape(c, "3,9! 38,8! 39,29! 4,30!", CREAM, .25, -.2); fold(c, [(4, 10), (20, 21), (38, 9)], m, -2); shape(c, ring(21, 20, 4.4, 4.2, 10), WINE, .9, .6); return c
def gold_watch():
    c = cv(44, 50); cord(c, [(22, 13, 1.6), (16, 7, 1.6), (8, 6, 1.6), (4, 13, 1.6), (6, 22, 1.6)], GOLD, .6); shape(c, "18,8 26,8 27,15 17,15", GOLD, .7); shape(c, ring(22, 31, 16, 16, 18), GOLD, .8, .2); m = c.mask(ring(22, 31, 11.6, 11.6, 18)); c.paint(m, c.puff(m, .2, 1), CREAM, tone=1, rim=None, edge=0)
    for t in range(12): a = t * np.pi / 6; r = 8 if t % 3 == 0 else 9; c.line([(22 + np.sin(a) * r, 31 - np.cos(a) * r), (22 + np.sin(a) * 10, 31 - np.cos(a) * 10)], WOOD[2])
    c.line([(22, 31), (22, 24)], DARK); c.line([(22, 31), (17, 28)], DARK); return c
def cigar(): c = cv(46, 26); cord(c, [(6, 20, 4), (22, 14, 5.4), (38, 7, 4)], WOOD, -.6); cord(c, [(26, 12.4, 5.6), (31, 10.4, 5.6)], WINE, .6); cord(c, [(28, 11.6, 5.7), (29, 11.2, 5.7)], GOLD, 1); return c
def stock():
    c = cv(44, 36); m = shape(c, "3,7! 14,5! 27,7! 41,4! 40,29! 27,32! 15,30! 4,32!", CREAM, .2, .1); q = "8,11 20,10 36,9 35,25 22,27 9,27".split(); q = [tuple(map(float, a.split(","))) for a in q]; c.line(q + q[:1], R("leaf", 2, 6, 3)[1], m, False); [c.line([(13, y), (30, y - 1)], CREAM[3], m) for y in (15, 19)]; shape(c, ring(30, 24, 4.6, 4.4, 10), WINE, .8, .6); fold(c, [(22, 7), (22, 31)], m, -1); return c
def card(col, done=False):
    c = cv(42, 30); m = shape(c, "4,6 6,4 36,4 38,6 38,24 36,26 6,26 4,24", col, .2, .3)
    if done: [c.flat(c.mask(ring(9 + i * 6, 9 + j * 6, 1.8, 1.8, 8)), DARK) for i in range(5) for j in range(3)]
    else: shape(c, "9,9 13,6 17,9 21,6 25,9 24,17 10,17", GOLD, .6, .6); c.line([(10, 21), (32, 21)], GOLD[6], m); c.line([(28, 9), (33, 9)], GOLD[6], m)
    return c
def full_card(): return card(R("wine", 1, 8), True)
def member(): return card(R("wine", 1, 8))
def hanky():
    c = cv(42, 38); shape(c, "5,14 14,6 24,10 34,5 38,16 33,24 36,33 22,30 12,34 9,24", CREAM, .6, .2, .5); [fold(c, q, c.rid >= 0, -2) for q in ([(12, 12), (20, 19), (18, 30)], [(32, 10), (26, 18), (30, 28)])]; m = c.mask("6,15 14,7 17,9 8,18"); c.add(m & (c.rid >= 0), -1); return c
def bottle(w, h, big):
    c = cv(w, h); x = w / 2; n = w * .17; m = shape(c, [(x - n, h * .26), (x - n, h * .38), (w * .1, h * .52), (w * .08, h * .93), (w * .92, h * .93), (w * .9, h * .52), (x + n, h * .38), (x + n, h * .26)], GLASS, .7, -.2); shape(c, [(x - n - 1, h * .08), (x + n + 1, h * .08), (x + n + 1, h * .27), (x - n - 1, h * .27)], GOLD, .7, .2); c.add(c.mask([(w * .16, h * .56), (w * .28, h * .5), (w * .24, h * .86), (w * .16, h * .86)]) & m, 2)
    big and (shape(c, [(w * .26, h * .58), (w * .8, h * .58), (w * .8, h * .84), (w * .26, h * .84)], WINE, .2, .4), shape(c, ring(w * .53, h * .71, 5, 4.4, 10), GOLD, .7, .6)); return c
def bathwater(): return bottle(38, 54, True)
def sample(): return bottle(24, 32, False)
ALL = dict(man_jar=man_jar, spare_lens=spare_lens, price_tags=price_tags, top_hat=top_hat, hat_pin=hat_pin, feather=feather, ribbon=ribbon, tape=tape, deposit=deposit, gold_watch=gold_watch, cigar=cigar, stock=stock, full_card=full_card, member=member, hanky=hanky, bathwater=bathwater, sample=sample)
def icon(n): return Image.open(P / f"art/steal/{OLD[n]}.png").convert("RGBA") if n in OLD else ALL[n]().out()
if __name__ == "__main__":
    import os
    L = list(ALL) + list(OLD); o = Image.new("RGB", (11 * 60, 2 * 60), (58, 40, 40)); [o.paste(q := icon(n), (i % 11 * 60 + 30 - q.width // 2, i // 11 * 60 + 30 - q.height // 2), q) for i, n in enumerate(L)]; o.resize((o.width * 3, o.height * 3), 0).save(os.environ["S"] + "/th.png")
