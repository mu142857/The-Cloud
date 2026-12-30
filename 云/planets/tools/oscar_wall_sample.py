"""墙面的样子：全城长图 (1420–1900, 1390–1860)。只拼图看，不写进 art/，游戏里还是旧墙。
python oscar_wall_sample.py 出图.png   （整层街，4800×1860，透明底）"""
import numpy as np; from PIL import Image; 
from oscar_look import rock as R, ground as GR, west as WE, east as EA, parts as PA, stage as ST; from oscar_look.kit import M; from oscar_look.rock import put, step; import oscar_wall_check as W, sys
OX, OY = 1330, 1380
def street_wall(c):
    """典当行这一段。画布 (0,1380)。铺面是磨光石，讲究；过了墙垛，挂梯子走水管的那一角才是抹灰墙"""
    n = lambda *k: R.noise(c, *k); st = c.m == M["stone"]; a = c.box(1400, 32, 1846, 210) & st; hasattr(c, "bx") and c.bx.__setitem__(a, -999.); p = a & (PA.xx < 1704); q = a & ~p; dn = (PA.yy - 32) / 178
    R.smooth(c, p, 2.85 - dn * .5, 41, 72, 46, .34); R.damp(c, p, 199, 9, 46, -.5)
    R.plaster(c, q, 2.6 - dn * .4, 42, ((1744, 36, 20, 10), (1751, 198, 21, 12))); R.streaks(c, 1732, 1826, 41, 8, 43, (12, 46), -.5, q); R.damp(c, q, 199, 13, 47, -.6); R.crack(c, 1766, 44, 34, 48, -.8, q)
    step(c, a & (PA.yy < 41 + n(13, 99, 5) * 1.5), -.6); R.ghost(c, 1773, 43, 1817, 58, 49)
    R.quoins(c, 1700, 1711, 32, 210, 3.2, 50, 0, None, 2)
    z = c.box(1400, 198, 1846, 210) & a; put(c, z, R.half(2.7 - (PA.yy - 198) / 12 * .8 + R.grain(c, 48, .7) + n(30, 9, 49) * .3)); put(c, z & (PA.yy < 199), R.half(4 + n(21, 9, 51) * .7)); put(c, z & (PA.yy < 200) & (PA.yy >= 199), 3); [step(c, c.box(x, 200, x + 1, 210) & a, -.7) for x in (1521, 1583, 1640, 1741, 1807)]      # 墙脚一道压条石
    R.window(c, 1776, 74, 34, 58, 3, 51); R.pipe(c, [(1750, 32), (1750, 210)], 5, "copper", 3.4, 52); put(c, c.box(1747, 32, 1758, 36), 5, "copper"); put(c, c.box(1747, 32, 1758, 33), 7, "copper"); R.quoins(c, 1828, 1846, 32, 210, 3.0, 53, 1, None, 7); R.tidy(c, a); R.soften(c, a)
def under():
    """楼板、台阶、地底下。画布 (1330,1380)"""
    c = PA.room(620, 480); X = lambda v: v - OX; Y = lambda v: v - OY; box = lambda a, b, x, y: c.box(X(a), Y(b), X(x), Y(y)); n = lambda *k: R.noise(c, *k)
    deep = lambda top, l0, k, h=200: l0 - np.clip((PA.yy - Y(top)) / h, 0, 1) * k + n(90, 60, 65) * .3
    # 站厅的墙：磨光石，墙脚一道压条；一只铜的通风口，底下拖着水痕
    h = box(1354, 1611, 1500, 1750); R.smooth(c, h, 2.45 - (PA.yy - Y(1613)) / 137 * .5, 79, 62, 38, .4); step(c, h & (PA.yy < Y(1613) + 5 + n(13, 99, 5) * 2), -.8); R.damp(c, h, Y(1750), 17, 98); R.streaks(c, X(1450), X(1480), Y(1616), 4, 99, (20, 70), -.7, h)
    # 岩层垫底，上头是一层层砌起来的地基
    R.strata(c, box(1354, 1750, 1500, 1860) | box(1500, 1612, 1960, 1860), deep(1700, 1.55, 1.2), 66)
    a = box(1500, 1612, 1810, 1790) & (PA.yy < Y(1764) + n(34, 99, 67) * 12); R.rubble(c, a, deep(1612, 2.1, 1.1), 40, 23, 68, .9, .62)
    cx, cy = X(1650), Y(1752); hole = R.ring(c, cx, cy, 82, 97, 3.1, 69, a, .86) & (PA.yy < cy)
    for p, q in ((1553, 1576), (1724, 1747)): R.quoins(c, X(p), X(q), cy + 4, Y(1812), deep(1740, 2.9, 1.6, 80), p, 0, None, 5); z = c.box(X(p) - 4, cy - 2, X(q) + 4, cy + 5); put(c, z, np.floor(3.2 - (PA.xx - X(p)) / 30 * .7 + R.blots(c, p) + .5)); put(c, z & (PA.yy < cy - 1), 5); put(c, z & (PA.yy >= cy + 4), 2)      # 拱脚石：拱圈坐在上头，两边是墩
    hole |= box(1576, 1752, 1724, 1800); R.rubble(c, hole, 1.35 - (PA.yy - Y(1680)) / 120 * .6, 24, 13, 70, .7, .45, .35); step(c, hole & (PA.xx - X(1584) + (PA.yy - cy) * .25 < n(14, 11, 85) * 13), -.7); r = hole & (PA.yy > Y(1776) + n(15, 99, 71) * 7); R.strata(c, r, .9, 72)
    foot = box(1520, 1786, 1790, 1860) & (PA.yy > Y(1804) + n(19, 99, 86) * 9); R.strata(c, foot, deep(1700, 1.55, 1.2), 66)      # 墩子插进岩层里，岩层盖住它的脚
    # 站厅的地面和它底下
    R.quoins(c, X(1484), X(1510), Y(1612), Y(1800), deep(1612, 3.1, 1.5), 80, 0, None, 7); z = box(1512, 1798, 1480, 1799)
    # 落水管：从街上下来，穿过楼板，让开拱脚，一直插进岩层
    q = c.m.copy(); R.pipe(c, [(X(1750), Y(1613)), (X(1750), Y(1652)), (X(1774), Y(1652)), (X(1774), Y(1870))], 5, "copper", 2.8); z = (c.m == M["copper"]); c.l[z] -= (np.floor(np.clip((PA.yy - Y(1690)) / 170, 0, 1) * 5) / 5 * 2.2)[z]
    # 金库：巨石地基，老街和它之间一道墙角
    R.rubble(c, box(1800, 1646, 1960, 1860), deep(1646, 2.15, 1.5), 58, 34, 74, .8, .7, .6, 3.4); R.strata(c, box(1790, 1800, 1960, 1860) & (PA.yy > Y(1828) + n(28, 99, 88) * 12), deep(1700, 1.55, 1.2), 66); R.quoins(c, X(1798), X(1822), Y(1652), Y(1822), deep(1646, 2.9, 1.8), 76, 0, None, 6); R.slab(c, X(1798), X(1960), Y(1630), 12, 10, 3, 75, (1, 0))
    R.slab(c, X(1354), X(1766), Y(1590), 12, 10, 3, 77, (0, 1)); R.tidy(c, c.m == M["stone"]); R.soften(c, c.m == M["stone"]); q = [z.copy() for z in (c.m, c.l)]; R.slab(c, X(1354), X(1500), Y(1750), 12, 10, 3, 81); z = box(1482, 1740, 1500, 1790); c.m[z], c.l[z] = q[0][z], q[1][z]; put(c, box(1481, 1750, 1482, 1772), 2); R.slab(c, X(1354), X(1766), Y(1590), 12, 10, 3, 77, (0, 1)); R.slab(c, X(1798), X(1960), Y(1630), 12, 10, 3, 75, (1, 0)); c.m[box(1766, 1590, 1811, 1630) & (PA.yy < Y(1590) + np.floor((PA.xx - X(1760)) / 10) * 8)] = 0; R.steps(c, X(1810), Y(1630), X(1760), Y(1590), 5, Y(1650), 3.3, 78)
    vent(c, X(1424), Y(1640), 34, 15); c.m[box(1330, 1380, 1766, 1590)] = 0; c.m[box(1330, 1590, 1354, 1860)] = 0; c.m[box(1846, 1380, 1960, 1630)] = 0; c.m[box(1766, 1380, 1846, 1590)] = 0; c.m[box(1811, 1590, 1960, 1630)] = 0
    return c
def vent(c, x, y, w, h):
    put(c, c.box(x - 3, y - 3, x + w + 3, y + h + 3), 3.4, "copper"); put(c, c.box(x - 3, y - 3, x + w + 3, y - 2), 7, "copper"); put(c, c.box(x - 3, y - 2, x - 2, y + h + 3), 5.4, "copper"); put(c, c.box(x - 3, y + h + 2, x + w + 3, y + h + 3), 2, "copper"); put(c, c.box(x, y, x + w, y + h), 1)
    for t in range(y + 1, y + h, 3): put(c, c.box(x, t, x + w, t + 1), 4.6, "copper"); put(c, c.box(x, t + 1, x + w, t + 2), 2.6, "copper")
    R.streaks(c, x, x + w, y + h + 3, 6, 91, (12, 44))
def build():
    old = GR.storey, GR.wash, GR.column, EA.MA.ashlar, EA.column; more = GR.low_city, GR.fascia, EA.wall, EA.molding
    def low(c, x0, x1, y, G, *k, **q):
        keep = [z.copy() for z in (c.m, c.l, c.r, c.g)]; more[0](c, x0, x1, y, G, *k, **q)
        if x0 == 1494:
            for z, o in zip((c.m, c.l, c.r, c.g), keep): z[:, :x0] = o[:, :x0]; z[:, x1:] = o[:, x1:]      # 后头那栋楼的檐口不许戳到墙外来
        if x0 == 1494: b = c.box(x0, y, x1, G) & (c.m == M["stone"]); R.smooth(c, b, 3.1 - (PA.yy - y) / 14 * .5, 92, 48, 30, .4); step(c, b & (PA.yy < y + 3 + R.noise(c, 9, 99, 93)), -.8)
    def fascia(c, x0, x1, y, h, word, m="wood", at=None):
        if x0 != 1494: return more[1](c, x0, x1, y, h, word, m, at)
        c.rect(x0, y, x1, y + h, m, 3.6 + R.noise(c, 37, 5, 94) * .5 - (PA.yy - y) / h * .7 + (((PA.xx + (PA.yy - y) * 1.5) % 118) < 17) * .5); c.rect(x0, y, x1, y + 1, m, 7); c.rect(x0, y + h - 2, x1, y + h - 1, "gold", 7); c.rect(x0, y + h - 1, x1, y + h, "gold", 3.6); step(c, c.box(x0, y + h, x1, y + h + 5) & (PA.yy < y + h + 3 + R.noise(c, 12, 99, 95) * 2), -.8); GR.text(c, word, at, y + (h - 14) // 2, "gold", 8.4, 12, 4)
    def wall(c, x0, y0, x1, y1, l=4, bw=0, bh=0, seed=0, *k, **q):
        if seed != 79: return more[2](c, x0, y0, x1, y1, l, bw, bh, seed, *k, **q)
        b = c.box(x0, y0, x1, y1); R.rubble(c, b, 2.0 - (PA.yy - y0) / 40 * .4, 34, 17, 78, .7, .5, .4); z = b & (PA.yy < y0 + 4); put(c, z, np.floor(3.4 - (PA.yy - y0) * .5 + R.noise(c, 20, 9, 96) * .3 + .5)); put(c, z & (PA.yy < y0 + 1), 5); step(c, b & (PA.yy >= y0 + 4) & (PA.yy < y0 + 6 + R.noise(c, 8, 99, 90) * 2), -.5); R.damp(c, b, y0 + 40, 9, 97); R.tidy(c, b); R.soften(c, b, 11, .6); R.column(c, 366, 62, 250, 24, 3.3, 366)      # 街面以下露出来的墙脚：一道压条，下头是毛石
    GR.low_city, GR.fascia, EA.wall = low, fascia, wall; st = EA.MA.stairs; EA.MA.stairs = lambda c, q, *k, **v: None if q == 310 else st(c, q, *k, **v); EA.molding = lambda c, x0, x1, y, *k, **q: (more[3](c, 346 if x0 == 366 else x0, x1, y, *k, **{**q, "cast": 3}), R.soften(c, c.box(346, y + 8, x1, y + 18), 11, .7))
    def storey(c, x0, *k, **q): x0 == 700 and street_wall(c); k = list(k); x0 == 1494 and k.__setitem__(3, (1505, 1597, 1694)); return old[0](c, x0, *k, **q)
    def wash(c, x, y, r=34, h=56, k=2., top=0): return R.glow(c, x, y - 6, r * 1.9, h * 1.0, k * 1.3, 7, 0) if x == 1690 else old[1](c, x, y, r, h, k, top)
    def column(c, cx, y0, y1, w, m="stone", l=4.6, *k, **q): return R.column(c, cx, y0, y1, w, 3.3, cx) if 1470 < cx < 1700 and w > 9 else old[2](c, cx, y0, y1, w, m, l, *k, **q)
    def ashlar(c, x0, y0, x1, y1, l=4., kind="big", seed=0, *k, **q):
        if seed == 73: b = c.box(x0, y0, x1, y1); return R.smooth(c, b, 2.45 - PA.yy / 250 * .5, 62, 66, 37, .34)
        return old[3](c, x0, y0, x1, y1, l, kind, seed, *k, **q)
    GR.storey, GR.wash, GR.column = storey, wash, column; GR.RAILS.clear(); m = W.street(); a = GR.arcade()[0]; R.redrim(a, a.box(1486, 24, 1708, 99)); EA.MA.ashlar = ashlar; EA.column = lambda c, cx, y0, y1, w, *k, **q: R.column(c, cx, y0, y1, w, 3.3, cx); v = R.image(ST.dusk(EA.vault_hall()[0])); GR.storey, GR.wash, GR.column, EA.MA.ashlar, EA.column = old; GR.low_city, GR.fascia, EA.wall, EA.molding = more; EA.MA.stairs = st
    s = PA.room(620, 20); R.soffit(s, 0, 570, 3, 10, 3, 61); s = R.image(ST.dusk(s)); im = R.image(ST.dusk(a))
    hole = Image.new("RGBA", (440, 188)); m.paste(hole, (1420, 1402)); m.alpha_composite(im.crop((1420, 22, 1846, 210)), (1420, 1402)); m.paste(Image.new("RGBA", (54, 228)), (1846, 1402)); m.alpha_composite(v.crop((346, 22, 400, 250)), (1846, 1402)); m.paste(Image.new("RGBA", (134, 40)), (1766, 1590)); m.alpha_composite(v.crop((266, 210, 400, 250)), (1766, 1590)); m.alpha_composite(s, (OX, 1390)); m.alpha_composite(R.image(ST.dusk(under())), (OX, OY)); p = PA.room(20, 34); R.quoins(p, 3, 17, 2, 31, 3.5, 100, 0, None, 1); [put(p, p.box(a, b, e, b + 1), l) for a, e, b, l in ((1, 19, 1, 6), (1, 19, 2, 5), (2, 18, 31, 2), (4, 16, 32, 3))]; m.alpha_composite(R.image(ST.dusk(p)), (1836, 1401)); h, x, y = WE.hatch(); m.alpha_composite(R.image(ST.dusk(h)), (x, y)); return m
if __name__ == "__main__":
    m = build(); m.save(sys.argv[1]); b = (1420, 1390, 1900, 1860); print("旧", W.check(W.street().crop(b))[0]); print("新", W.check(m.crop(b))[0])
