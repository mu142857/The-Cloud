"""定调图一：主街，下午最挤的时候。"""
from 集库 import *; from 桥 import bridge, weeds
P = Pic(8824, 594); BASE = 763; import random
vt = lambda f, off=BASE: (lambda u, v, s: f(u, v + off, s))      # 墙的花纹：v 从墙脚往上量
# ------------------------------------------------ 天和远处
def back():
    sky = Image.open(CLOUD / 'art/sand_town/背景/天.png').convert('RGBA'); q = Image.new('RGBA', (480, 270)); q.paste(sky.resize((480, 270), 0) if sky.size != (480, 270) else sky, (0, 0)); P.im.alpha_composite(q)
# ------------------------------------------------ 后排：桥那一边的房子，窄、高、歪
def rear():
    s = P.board(); B = [(8798, 8836, 652, .10, 0), (8832, 8876, 616, -.09, 1), (8876, 8922, 660, .10, 2), (8922, 8962, 628, -.06, 0), (9092, 9126, 610, .11, 1), (9128, 9178, 652, -.07, 2), (9180, 9216, 616, -.12, 0), (9210, 9256, 662, .08, 1), (9258, 9290, 630, .12, 2), (9288, 9340, 668, -.06, 0)]
    MS = [Mat(.70, .036, 62, .4, tex=vt(t_lime(.55, 0, 3))), Mat(.665, .042, 52, .4, tex=vt(t_rammed)), Mat(.725, .022, 84, .4, tex=vt(t_lime(.62, 0, 40)))]
    for n, (a, b, y, ln, t) in enumerate(B):
        z = (n % 3) * 3.; xx = s.X - (BASE - s.Y) * ln * .5; top = y + .8 * wave(s.X, 13, n) + (s.X - a) * ln * .6; m = (xx > a) & (xx < b) & (s.Y > top) & (s.Y < 775); s.put(z + .4 * bnoise(s.X, s.Y, 12, 9, n), m, MS[t]); s.put(z + 3.4, m & (s.Y < top + 3.6), ST2 if n % 2 else PLK, .6)
        r = np.random.default_rng(n + 4)
        for k in range(3):                                # 小窗，大小、高低都不同；有的挂草帘，有的开着一扇板
            w, h = r.uniform(7, 11), r.uniform(9, 15); wx, wy = r.uniform(a + 6, b - 7 - w), y + 14 + k * 30 + r.uniform(-4, 5); dx = (BASE - wy) * ln * .5; q = (s.X > wx + dx) & (s.X < wx + dx + w) & (s.Y > wy) & (s.Y < wy + h) & m; s.dig(q, 5, DARKI, .9); s.put(z + 1.8, (s.X > wx + dx - 2) & (s.X < wx + dx + w + 2) & (s.Y >= wy + h) & (s.Y < wy + h + 2.2) & m, PLK, .8); s.put(z + 1.3, (s.X > wx + dx - 1) & (s.X < wx + dx + w + 1) & (s.Y >= wy - 2.4) & (s.Y < wy) & m, PLK, .2)
            if r.uniform() < .5: s.cloth(wx + dx - .5, wx + dx + w + .5, wy - 1, h * r.uniform(.5, .9), STRAWM if k % 2 else RAW, z + .5, seed=n * 3 + k, amp=.8, sag=0)
            elif r.uniform() < .6: s.slab(wx + dx - 7, wy, wx + dx - 1, wy + h, 2, PLKV, z)
    for (x0, x1, y0, y1) in ((8850, 8893, 640, 676), (9118, 9150, 628, 660), (9222, 9258, 668, 700)):      # 从墙上挑出来的木头盒子
        s.put(9, (s.X > x0) & (s.X < x1) & (s.Y > y0) & (s.Y < y1), PLKV); s.slab(x0 - 3, y0 - 4, x1 + 3, y0, 4, PLK, 9); s.slab(x0 - 2, y1, x1 + 2, y1 + 3, 3, OAK.new(tex=None), 9); s.dig((s.X > x0 + 9) & (s.X < x0 + 21) & (s.Y > y0 + 9) & (s.Y < y0 + 23), 4, DARKI, .6); [s.rod(q, y1 + 13, q + g, y1 + 2, 2.6, POLE, 5) for q, g in ((x0 + 4, -3), (x1 - 4, 3))]
    s.cloth(8898, 8912, 654, 26, WASH, 7, 4); s.cloth(9190, 9206, 640, 24, OCHR, 9, 5); s.rope([(8890, 656), (8960, 640)], 5, 1.2, z=12); [s.cloth(x, x + w, y, l, m, 12, x, amp=1.2, sag=.4) for x, w, y, l, m in ((8903, 10, 659, 15, RAW), (8917, 9, 658, 12, DROSE), (8931, 12, 656, 17, WASH))]
    s.post(9164, 660, 9166, 612, 2.4, z=8); s.post(9240, 654, 9240, 632, 2, z=8); s.rope([(9165, 614), (9240, 634)], 6, 1.2, z=12); [s.cloth(x, x + w, y, l, m, 12, x, amp=1.2, sag=.4) for x, w, y, l, m in ((9178, 11, 623, 14, DROSE), (9193, 9, 630, 16, RAW), (9207, 13, 634, 12, SAGE))]
    a = s.finish(); P.lay(remap(a, toward(.80, .050, 74, .42)))
# ------------------------------------------------ 布庄
def buzhuang(s):
    X, Y = s.X, s.Y; wall = GREYW.new(tex=vt(t_lime(.58, 12, 11))); up = GREYW.new(L=.715, C=.026, h=72, tex=vt(t_lime(.66, 0, 70))); L_ = 8961 + .8 * wave(Y, 31, 4); Y0 = s.Y; s.Y = Y = Y0 + .030 * (X - 9030)      # 二楼整个往左边歪下去一点；屋顶的线还是平的
    s.put(4 + .5 * bnoise(X, Y, 16, 11, 5), (X > 8960) & (X < 9099 + .7 * wave(Y, 27, 6)) & (Y > 690) & (Y0 < D(X) + 1), wall); s.put(9 + .5 * bnoise(X, Y, 16, 11, 8), (X > L_ - 3 - .03 * (700 - Y)) & (X < 9101 + .02 * (700 - Y)) & (Y0 > 633) & (Y < 700 + .5 * wave(X, 9, 3)), up); s.put(11 + .3 * wave(X, 5, 2), (X > L_ - 4) & (X < 8972 + 1.5 * wave(np.floor(Y / 7), 1.4, 3)) & (Y > 652) & (Y < 701), PLKV, -.1)
    Y1 = Y; Y = s.Y = Y0; rf = 630 + 1.5 * np.sin((X - 8955) / 150 * math.pi); s.put(14 - .5 * np.clip(Y - rf - 3, 0, 9), (X > 8955) & (X < 9105) & (Y > rf) & (Y < rf + 6 + .9 * wave(X, 9, 3)), ST3, .2 + .4 * wave(X, 14, 6)); Y = s.Y = Y1; s.rod(8953, 701.5, 9107, 702.5, 5, OAK.new(tex=None), 9, .2, seed=5, wob=.5)
    s.put(15, (X > 9040) & (X < 9101 + .02 * (700 - Y)) & (Y > 636) & (Y < 646) & False, PLKV)
    for n, x in enumerate((8963, 8984, 9004, 9026, 9048, 9072, 9095)): s.put(12.5, (np.abs(X - x) < 2.6 + .3 * (n % 3)) & (np.abs(Y - 706.5) < 2.6), OAK.new(tex=None), .5)
    [s.rod(x, 718, x + g, 705, 3, POLE, 7) for x, g in ((8967, -5), (9094, 5))]
    for x, w, y, h in ((8975, 20, 650, 32), (9010, 26, 646, 38), (9062, 17, 652, 26)):      # 楼上的窗：木头框，里头黑，窗台搁着布卷
        s.put(11, (X > x - 3) & (X < x + w + 3) & (Y > y - 4) & (Y < y + h + 3), POLE); s.put(3, (X > x) & (X < x + w) & (Y > y) & (Y < y + h), DARKI, .3 + .8 * (Y > y + h * .6), over=True); s.slab(x - 5, y + h, x + w + 5, y + h + 3.4, 5, PLK, 9)
    s.put(4.5, (np.abs(X - 9023) < .9) & (Y > 646) & (Y < 684), POLE)
    s.put(10.5, (X > 9066) & (X < 9075) & (Y > 666) & (Y < 678), PLKV, .4)
    s.cloth(8977, 8994, 679, 26, RAW, 14, 3, hem=DROSE); s.cloth(9012, 9036, 681, 53, GREENC, 14.5, 8, stripes=(CREAM, lambda u, v: (v > 44) & (v < 47)), amp=2.8, fold=6, lit=.3); s.cloth(9064, 9078, 676, 18, OCHR, 14, 5, stripes=(RUST, lambda u, v: np.mod(u, 6) < 2)); s.cloth(9087, 9097, 641, 40, DROSE.new(L=.73, C=.035), 10.5, 6)
    Y = s.Y = Y0
    # 底下的铺面：一个大开口，板子掀起来当檐，里头一架子布；门在右边
    s.put(-1, (X > 8974) & (X < 9042) & (Y > 714) & (Y < 762), DARKI, .4 + .5 * bnoise(X, Y, 20, 14, 2), over=True); r = np.random.default_rng(3)
    for y in (728, 742):
        s.slab(8974, y, 9042, y + 2.2, 3, POLE, -1); x = 8976
        while x < 9036: w, h = r.uniform(5, 9), r.uniform(7, 11.5); s.put(1 + np.sqrt(np.clip(1 - ((X - x - w / 2) / (w / 2 + .1)) ** 2, 0, 1)) * 2, (X > x) & (X < x + w) & (Y > y - h) & (Y < y), (OCHR, RAW, DROSE, SAGE, RUST, WASH, SLATE)[r.integers(0, 7)], .4); x += w + r.uniform(.3, 1.6)
    s.slab(8972, 711, 9044, 715, 4, POLE, 4); s.slab(8970, 745, 9042, 749, 6, PLK, 3, .3); s.put(5.5, (X > 8972) & (X < 9040) & (Y > 749) & (Y < D(X)), PLKV, -.2)
    s.put(6.5, (X > 9053) & (X < 9087) & (Y > 701) & (Y < D(X)), POLE, -.1); s.put(3, (X > 9056) & (X < 9084) & (Y > 705) & (Y < D(X)), Mat(.545, .040, 48, .4, (4, 12), t_wood), over=True); [s.slab(9057, y, 9083, y + 3, 1.6, POLE, 3, -.3) for y in (714, 748)]; s.dome(9079, 735, 1.6, 1.6, 2, IRONJ, 4)
IRONJ = Mat(.44, .015, 60, 0)
# ------------------------------------------------ 卖罐子的棚、晾布架
def stalls(s):
    s.put(-3 + 0 * s.X, (s.X > 8843) & (s.X < 8948) & (s.Y > 690) & (s.Y < D(s.X)) & False, DARKI)
    s.post(8847, D(8847), 8845, 664, 4.4, seed=3, z=5); s.post(8929, D(8929), 8931, 666, 4, seed=5, z=5); s.post(8886, 762, 8888, 668, 3, seed=6, z=0); s.post(8838, 667, 8953, 665.6, 4, seed=8, z=8, wob=.8); s.rod(8847, 684, 8860, 668, 2.6, POLE, 5); s.rod(8930, 684, 8918, 668, 2.6, POLE, 5)
    s.awning(8841, 8934, 667, 22, (SAFF, CREAM), 9, 14, 8, seed=2, w=10.4, sag=3.4, sagx=2, lit=.25)
    s.post(8842, 700, 8932, 701, 2.2, seed=9, z=6)
    # 台子：两只旧木箱搭一块板，一头垫高
    s.slab(8834, 741, 8918, 745, 7, PLK, 6, .4, seed=3); [s.slab(a, 745, b, D((a + b) / 2), 5, PLKV, 5, seed=a) for a, b in ((8866, 8884), (8894, 8915))]; s.slab(8850, 722, 8912, 725, 5, PLK, 2, .2, seed=6); [s.rod(x, 741, x, 723, 2.4, POLE, 2) for x in (8854, 8908)]
    # 晾布架：两根柱子不一样粗，横杆中间往下坠；布一匹一匹，长短宽窄都不同
    s.post(9137, D(9137), 9134, 653, 4.6, seed=12, z=6); s.post(9236, D(9236), 9239, 654, 3.8, seed=13, z=6); s.post(9188, D(9188), 9190, 657, 3, seed=14, z=3); s.post(9129, 656, 9245, 656.6, 4.4, seed=15, z=9, wob=1.); s.rod(9135, 676, 9150, 659, 2.6, POLE, 6); s.post(9134, 690, 9240, 688, 2.6, seed=16, z=4)
    for n, (a, b, l, M, st, h) in enumerate(((9141, 9157, 62, OCHR, None, None), (9159, 9168, 40, RAW, (DROSE, lambda u, v: np.mod(v, 9) < 2.4), None), (9170, 9193, 70, DROSE, None, RAW), (9195, 9207, 47, WASH, None, None), (9210, 9232, 58, SAGE, (RAW, lambda u, v: np.mod(u, 7.3) < 1.8), None))): s.cloth(a, b, 657, l, M, 10 - n % 2, n * 7 + 1, stripes=st, hem=h, amp=2.6, sag=.6)
def main():
    s = P.board(); d, body = bridge(s); X, Y = s.X, s.Y
    buzhuang(s)
    # 桥沿上搭着晒的毯子、绳子吊下去的桶、草
    s.cloth(9150, 9181, D(9165) + 1, 25, OCHR.new(L=.70), 11, 31, stripes=(RUST, lambda u, v: (np.mod(v, 9) < 2.5)), amp=1.2, sag=0, hem=RAW); s.cloth(9184, 9200, D(9190) + 1, 17, SLATE.new(L=.66), 11, 33, amp=1.2, sag=0)
    weeds(s, ((8872, D(8872) + 9, 9), (9060, D(9060) + 8, 12), (9108, 812, 7), (9244, D(9244) + 8, 10), (8935, 806, 6)))
    # 活板：桥沿掀开一块，木头框，梯子从里头通下去
    s.put(-2, (X > 8989) & (X < 9011) & (Y > D(X) + .5) & (Y < D(X) + 11), DARKI, over=True); s.slab(8986, D(8986) + 9, 9014, D(9014) + 14, 6, POLE, 3); [s.slab(a, 763, a + 4, 776, 6, POLE, 4) for a in (8986, 9010)]
    s.ladder(9000, D(9000) - 3, 905, 14, z=9, seed=3)
    haze = np.clip((Y - 790) / 70, 0, 1); s.lift -= 1.1 * haze; s.lift += .45 * (Y < D(X))
    P.lay(s.finish(gain=1.1))
def stand():
    s = P.board(); stalls(s); X, Y = s.X, s.Y
    # 右边：台阶口的横梁和上棚顶的梯子，挂一张草席
    s.post(9274, D(9274), 9275, 668, 4.4, seed=21, z=4); s.post(9268, 670, 9344, 670, 4.6, seed=22, z=8, wob=.8); s.cloth(9296, 9330, 671, 34, STRAWM, 8, 9, stripes=(OCHR, lambda u, v: np.mod(v, 7) < 1.5), amp=1., sag=1)
    P.lay(s.finish(amb=.15, gain=1.12)); f = P.board(); f.ladder(8942, 663, D(8942) + 1, 13, seed=7, lean=0, z=10); f.ladder(9284, 667, D(9284) + 1, 13, seed=11, z=10); f.lift += .8; f.slab(8978, D(8986) - 13, 8991, D(8986) + 1, 3, PLKV, 0, .5, seed=8); P.lay(f.finish())
