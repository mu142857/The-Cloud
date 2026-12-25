"""粮仓和驼叔家：前院是全镇分粮分水的地方。仓后接出一间小库房和水塔；仓门口漏了一地谷子，麻雀来捡；驼叔门口修背筐，晾着绑腿。"""
from 过日子 import *
def sparrow(S, x, y, f=1, up=False): S.dome(x, y - 2.2, 2.5, 1.8, 2, Mat(.50, .045, 50, .3), z=20, seed=int(x)); S.dome(x + f * 1.9, y - (4.2 if up else 2.6), 1.4, 1.3, 2, Mat(.47, .050, 40), z=21, seed=int(x) + 1); S.stain(np.hypot(S.X - x + f * .4, S.Y - y + 1.4) < 1.2, LINEN, 0); S.rod(x - f * 2, y - 2.2, x - f * 4.4, y - 2.9, 1.2, Mat(.43, .04, 40), z=20, grain=False)
def back_():
    S = board(600, -40, 420, 221); X, Y = S.X, S.Y
    # 仓右边：木架高高顶着一只大水缸，陶管把水引到仓里；底下一间平顶小库房
    for x, l in ((845, 5), (882, -5)): post(S, x, 72, 181, 4, z=5, lean=l)
    S.rod(846, 126, 881, 98, 2.4, WD, z=4); S.rod(847, 98, 880, 126, 2.4, WD, z=4); S.slab(838, 69, 888, 74, 5, OLDP, z=8, seed=2); jar(S, 863, 32, [(0, 13), (3.6, 13), (6, 11), (14, 18), (24, 19), (37, 12)], CLAY.new(L=.60, C=.085), 0, 8, seed=5, rim=3.4); S.stain((np.abs(X - 863) < 18) & (np.abs(Y - 49 - .5 * wave(X, 9, 3)) < 1.4), LIN, .1); S.slab(849, 28.6, 877, 32.6, 3, OLDP.new(L=.53), z=20, seed=4); S.dome(863, 28, 3, 2, 2, ROCKG, z=22)
    S.rod(850, 66, 834, 84, 3, CLAY.new(L=.63), z=12); S.rod(834, 84, 829, 104, 3, CLAY.new(L=.60), z=12)
    wall(S, 843, 902, 140, 182, OCH.new(L=.68), 0, z=6, seed=11); flat(S, 843, 902, 140, 0, OCH, 12); hole(S, 860, 154, 10, 12, 0); [S.rod(x, 154, x, 166, 1, WD.new(L=.42), z=6, grain=False) for x in (857.5, 862.5)]; S.slab(877, 154, 891, 181, 2, OLDP.new(L=.55), z=8, seed=5); S.stain((np.abs(np.mod(X - 877, 4.8) - 2.4) < .5) & (X > 878) & (X < 890) & (Y > 156), None, -.8)
    [pot(S, x, 136.6, r, h, M, z=12, seed=int(x)) for x, r, h, M in ((851, 5, 10, BISQ), (893, 5.4, 11, CLAY))]; S.poly([(862, 132.6), (884, 132.6), (886, 137), (860, 137)], 12, MATW, 0, over=True); r = np.random.default_rng(3); [S.dome(x, 133.4 + .6 * (i % 2), 2.6, 1.8, 2, YEL.new(L=.70 + .03 * r.normal()), z=13, seed=i) for i, x in enumerate(np.arange(864, 884, 3.1))]
    # 仓左边：堆着的麻袋一直码到墙头，盖了块旧布
    for j, row in enumerate(((634, 652, 670), (643, 661), (651, 668), (657,))): [pillow(S, x + (j % 2), 181 - 8.6 * j, 18.5, 10, SK.new(L=.70 + .025 * ((i + j) % 3), h=58 + 7 * ((i + 2 * j) % 2)), z=9 + j, seed=20 + i + 5 * j) for i, x in enumerate(row)]
    drape(S, 646, 668, lambda x: 146.6 + .02 * (x - 657) ** 2, 9, ROSEC.new(L=.62, C=.045), [(6, 1., LIN)], z=17, seed=4)
    [S.grass(x, 181, h, 7, M, x, z=16) for x, h, M in ((632, 9, DRYG), (838, 9, GR), (906, 8, DRYG), (1003, 9, GR))]; done(S, '粮仓_后', T=18)
def face_():
    S = board(660, 20, 380, 162); X, Y = S.X, S.Y
    # 仓：阁楼口伸出来的吊杆、滑轮，正吊着一袋粮；檐下一溜燕子窝；晒谷的席卷靠在墙上
    S.rod(751, 84, 751, 79, 3, WD, z=12); S.rod(748, 78, 780, 76.4, 3.4, WD.new(L=.49), z=14, seed=2); S.dome(777, 80.6, 3.4, 3.4, 3, ROCKG.new(L=.50), z=16); S.stain(np.hypot(X - 777, Y - 80.6) < 1.1, HOL, 0); S.rod(777, 83, 777, 104, 1.3, HEMP, z=13, grain=False); sack(S, 777, 119, 14, 16, SK, z=14, seed=9)
    for x in (709, 797): S.dome(x, 118.6, 4, 3.6, 4, EARTH.new(L=.54), z=9, seed=x, rough=.25); S.stain(np.hypot((X - x - .8) / 2, (Y - 116.6) / 1.3) < 1, HOL, 0)
    for x, h in ((835, 44), (829, 38)): S.rod(x, 181 - h, x - 2, 181, 5.4, STRW.new(L=.66, C=.055), z=8, seed=x, flat=.5); S.stain((np.hypot(X - x, Y - 181 + h) < 2.7) & (Y < 184 - h), None, -.6); S.rod(x - 3.4, 181 - h * .55, x + 2, 181 - h * .55, 1.2, HEMP, z=13, grain=False)
    # 漏了一地的谷子和麻雀
    r = np.random.default_rng(6); [S.dome(x, 180.6 - .5 * abs(r.normal()), 1.2, .9, 1, YEL.new(L=.72), z=15, seed=i) for i, x in enumerate(735 + 21 * r.normal(size=52))]; S.dome(735, 180, 9, 3.4, 3, YEL.new(L=.70), z=14, seed=3, rough=.3); sparrow(S, 722, 181, 1); sparrow(S, 757, 181, -1); sparrow(S, 765, 181, -1, True)
    # 驼叔家：绑腿和汗巾晾在檐下的杆上，门边挂着歇肩的丁字棍、草鞋，墙根半只没编完的筐
    S.rod(938, 109, 990, 100, 1.6, BAMB, z=16); L = ln_((938, 109), (990, 100), 0); [drape(S, a, b, L, l, M, st, z=17, seed=int(a)) for a, b, l, M, st in ((944, 948, 21, LIN, []), (950, 954, 18, LIN, [(9, .9, RED)]), (977, 987, 11, ROSEC, [(3, .8, LIN)]))]
    S.rod(984, 140, 985, 181, 2, WD, z=9); S.rod(978, 140, 990, 139.4, 2.4, WD.new(L=.48), z=10)
    [S.rod(1022 + d, 181, 1022 + d * 1.5, 160 - abs(d) * .3, 1.2, TWIG, z=9, grain=False) for d in (-8, -5, -2, 1, 4, 7)]; bask(S, 1022, 181, 11, 11, z=11, seed=5)
    [S.grass(x, 181, h, 7, M, x, z=18) for x, h, M in ((671, 7, DRYG), (818, 6, GR), (945, 6, DRYG), (1009, 7, DRYG))]; done(S, '粮仓_墙', T=8)
def shadow_():
    def f(X, Y):
        lv = np.zeros(X.shape); ey = 62 + np.abs(X - 751) * .545; lv[(X > 676) & (X < 826) & (Y > ey) & (Y < ey + 11 + 1.6 * wave(X, 7, 1)) & (Y < 180)] = 1; lv[(X > 712) & (X < 790) & (Y > 116) & (Y < 168 - .16 * (X - 712) + 2 * wave(X, 9, 2)) & (X > 724) & (X < 776)] = 1; lv[(X > 724) & (X < 776) & (Y > 118) & (Y < 131 + 2 * wave(X, 8, 3))] = 2; lv[(X > 772) & (X < 792) & (Y > 122 + .5 * (X - 772)) & (Y < 136 + .4 * (X - 772))] = 1; lv[(X > 908) & (X < 992) & (Y > 108 - .24 * (X - 906)) & (Y < 128 - .24 * (X - 906) + 1.8 * wave(X, 5, 5))] = 1; return lv
    a = shade(660, 40, 340, 141, f); im = Image.new('RGBA', (GW, GH)); [PI.house(im, h) for h in PI.WALK['houses'] if h['id'] in ('liang', 'tuo')]; a[np.array(im)[40:181, 660:1000, 3] == 0] = 0; msave(a, 660, 40, '粮仓_影')
def front_(): S = board(600, 170, 460, 16); [S.grass(x, 182.4, h, 8, M, x, z=5) for x, h, M in ((676, 6, GR), (826, 7, DRYG), (898, 7, GR), (1010, 6, DRYG))]; done(S, '粮仓_前', T=4)
if __name__ == '__main__': back_(); face_(); shadow_(); front_()
