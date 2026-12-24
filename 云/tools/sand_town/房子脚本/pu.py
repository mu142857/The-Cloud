import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 房库 import *
"""通铺：挖土的双胞胎大坑、二坑住的。一张能睡六个人的长铺，两个人偏要一人睡一头，中间拿卷起来的席子隔开，墙上还画了一道线。两扇门，一人走一扇。
196 × 64 + 32，一层，又矮又长。西头檐口压着「槐树下」画过的那一条，要盖得严。"""
W, WH, RH = 196, 64, 32; b = Home('pu', '通铺', W, WH, RH); b.topm = 10
WL = Mat(.745, .044, 52, .6, (17, 12), t_lime(.52, 13, 4)); INR = Mat(.690, .042, 62, .7, (15, 11), t_lime(.66, 0, 12)); DA, DB = Mat(.60, .046, 60, .5, (6, 14), t_wood), Mat(.565, .052, 44, .5, (6, 14), t_wood); GT = T_OLD.new(L=.665, C=.036, h=50)
b.shell_(CUT, INR); b.froof(tile(GT, old=.42, fresh=[(150, 22, 10, 7)], row=9), e0=-7, e1=W + 7, r0=-6, r1=W + 5, seed=6, ridge=T_OLD, dep=.95, rup=.7)
with b.on('facade'):
    f = b.wallf(0, W, 0, WH - 3, Z0, Z0 + 7, WL); b.rafters(WH - 7., seed=11, lo=15, hi=24, z=Z0 - 8)
    for u, D, k in ((20, DA, 0), (158, DB, 1)):          # 两扇门：一扇擦得干净，一扇门槛上全是泥
        b.hole(f, u, 1.2, 28, 54, b=2.4); b.leaf(f, u, 0, 28, 55, D, bands=(.12, .72) if k else (.12, .46, .80)); b.disc(u + (6 if k else 22), 26, Z0 + .6, 1.5, SOOT.new(L=.44)); b.bbox(u - 4, u + 32, -.5, 2.4, Z0 - 5, Z0 + 1, Mat(.70, .028, 66, .7, (7, 3)), b=1.); b.bbox(u - 5, u + 33, 55, 58.6, Z0 - 3, Z0 + 1, OAK.new(L=.53), b=1.)
    MUDDY = Mat(.52, .075, 38, 0); p = Pad(34, 20); p.put((np.hypot((p.X - 17) / 14, p.Y / 13) + .25 * wave(p.X, 3, 3) + .2 * wave(p.X + p.Y, 5, 4) < 1), MUDDY, .4 * wave(p.X, 4, 5)); q = p.spr(); q['i'][:, :] = np.where((wave(np.arange(34)[None, :] * 1. + 0 * q['k'], 2.7, 9) > -.1), q['i'], -1); b.sprite(172, 2.4, Z0 + .8, q)
    for i, u in enumerate((66, 112)): b.hole(f, u, 28, 20, 18); b.grille(f, u, 28, 20, 18, 1, 4, bar=1.8); b.bbox(u - 4, u + 24, 24.6, 28, Z0 - 4, Z0 + 1, OLD_.new(L=.66), b=.9); b.shutter(f, u + (21 if i else -11), 28, 10, 18, Mat(.63, .034, 262, .5, (6, 14), t_wood))
    # 两把铲子各靠各的门边；檐下一只燕子窝；一溜鞋：左边两只摆得齐，右边东一只西一只
    for x, ln, m, t in ((55, 45, OLD_, 1.6), (151, 43, OLD_.new(L=.60), -1.4)):
        p = Pad(16, 50); p.bar(8, 12, 8 + t, ln, 2., m, .4); p.bar(8 + t - 2.6, ln, 8 + t + 2.6, ln, 2., m, .4); p.put((np.abs(p.X - 8) < 4.2 - .9 * np.clip(4 - p.Y, 0, 4)) & (p.Y > .4) & (p.Y < 13.6), Mat(.58, .016, 260, 0), .9 - 1.5 * (p.X > 9)); p.put((np.abs(p.X - 8) < 4.2 - .9 * np.clip(4 - p.Y, 0, 4)) & (p.Y > .4) & (p.Y < 6 + 1.5 * wave(p.X, 2, 3)), MUDDY, .4); b.sprite(x, .4, Z0 - 5, p.spr())
    SH = [(97.6, 0, OAK.new(L=.47, **NT)), (102.4, 0, OAK.new(L=.50, **NT)), (130, 0, MUDDY.new(L=.43)), (139, 0, MUDDY.new(L=.46))]
    for x, a, m in SH: p = Pad(12, 8); p.put((p.X > 2) & (p.X < 5.6) & (p.Y < 5.6), m, .8 - 1.2 * (p.X > 4)); p.put((p.X > 2) & (p.X < 9.6) & (p.Y < 3 - .12 * (p.X - 5)), m, .4 - .8 * (p.Y < 1)); b.sprite(x + 2, .4, Z0 - 6, p.spr())
    b.skirt(0, W, Z0, 6, 3, WL.new(L=.65, C=.058, h=46, tex=None), 5, gaps=((17, 51), (155, 189)))
with b.on('room'):
    [b.light(u, u + 20, 28, 46) for u in (66, 112)]; b.skirt(7, W - 7, ZB, 6, 3, INR.new(L=.63, **NT), 5)
    # 一条长铺：砖砌的矮台，前面留着塞东西的黑洞，上面铺板
    b.bbox(9, W - 9, 0, 13, 43, 57, ADOBE.new(L=.60, tex=lambda u, v, s: .9 * t_brick_adobe(u, v, s, 13, 6)), b=1.2); b.bbox(8, W - 8, 12.4, 15.6, 41.6, 57, OLDW.new(L=.62, tex=lambda u, v, s: .6 * wave(u, 13, s)), b=.9)
    for x in (30, 94, 128): p = Pad(20, 12); p.put((np.abs(p.X - 10) < 7.6) & (p.Y > .6) & (p.Y < 8.6 - .05 * (p.X - 10) ** 2), DARK.new(L=.40), .4 - .6 * (p.Y > 6)); b.sprite(x, .6, 42.4, p.spr())
    def quilt(x0, x1, m, st, pil, head):                 # 铺盖：被子摊着，枕头在外头那一端
        w = x1 - x0; p = Pad(w + 6, 16); X, Y = p.X - 3, p.Y; top = 6.4 + 1.8 * np.exp(-((X - w * .5) / (w * .24)) ** 2) + .7 * wave(X, 6, w); q = (X > 0) & (X < w) & (Y < top) & (Y > .3 + .6 * wave(X, 6, 2)); p.put(q, m, np.round(1.2 * wave(X + .4 * Y, 5, 3) + .9 * (Y > top - 1.8) - .9 * (Y < 2)))
        p.put(q & (np.mod(X + .6 * Y, 9) < 2.4), st, .8 * wave(X, 5, 4)); cx = 6 if head < 0 else w - 6; p.put(((X - cx) / 6) ** 2 + ((Y - 6.4) / 3.2) ** 2 < 1, pil, 1. - 1.6 * (X - cx > Y - 5)); b.sprite((x0 + x1) / 2, 15.4, 41.6, p.spr())
    quilt(12, 56, Mat(.60, .055, 34, .3), LINEN.new(L=.72), LINEN.new(L=.80), -1); quilt(140, 184, Mat(.57, .036, 268, .3), LINEN.new(L=.72), LINEN.new(L=.77), 1)
    p = Pad(46, 28)                                       # 中间：没人睡的席子卷起来，码成一堵墙
    for x, y, r in ((9, 6, 5.4), (20, 6, 5.6), (31, 6, 5.2), (14.6, 15, 5.2), (25.6, 15.2, 5.4), (20, 23, 4.4)): q = np.hypot(p.X - x, p.Y - y) / r; m = [STRAW_.new(L=.70), STRAW_.new(L=.66, C=.06), Mat(.68, .045, 60, .3)][int(x + y) % 3]; p.put(q < 1, m, .9 - 1.6 * (p.X - x > p.Y - y + 1)); p.put((q < .72) & (q > .5), m, -1.); p.put(q < .24, m, -1.4)
    b.sprite(97, 15.4, 43, p.spr())
    # 墙上一道石灰线，从席子顶上一直画到梁；两边各挂各的：帽子、褂子、杯子，样样都是一对，颜色不一样
    p = Pad(6, 24); p.put((np.abs(p.X - 3 - .7 * wave(p.Y, 9, 2)) < 1.1) & (p.Y < 23), LINEN.new(L=.86, C=.02), .2); b.sprite(98, 40, ZB - 1.4, p.spr())
    for sg, cx, m, hat in ((-1, 32, Mat(.61, .058, 34, .3), STRAW_), (1, 164, Mat(.565, .036, 268, .3), STRAW_.new(L=.67, C=.058))):
        b.bbox(cx - 20, cx + 20, 52, 54.4, ZB - 3, ZB, OK_, b=.7); b.sprite(cx + 11 * sg, 25, ZB - 3.4, coat(m, 14, 25, cx).spr())
        p = Pad(20, 18); p.put(np.hypot((p.X - 10) / 7.4, (p.Y - 8) / 7.4) < 1, hat, .8 - 1.5 * (p.X - 10 > p.Y - 7)); p.put(np.hypot((p.X - 10) / 3.4, (p.Y - 8.4) / 3.4) < 1, hat, 1.); p.put((np.abs(np.hypot((p.X - 10) / 3.6, (p.Y - 8.4) / 3.6) - 1) < .16), m, 0); b.sprite(cx - 7 * sg, 38, ZB - 3.4, p.spr())
    b.board(70, 88, 38, ZB - 9, ZB); b.sprite(79, 38, 50, jar(4, 8, CLAY.new(**NT), P_JUG)); b.board(108, 126, 38, ZB - 9, ZB); b.sprite(117, 38, 50, jar(4, 8, T_BUFF.new(**NT), P_JUG))
if __name__ == '__main__': b.export2()
