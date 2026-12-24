"""拉坯铺和瓦匠家：铺子里正在拉一只坯，长凳上晾着一排湿碗；两家夹缝里码着土砖、接雨的缸；瓦匠家檐上养花，墙上挂着拍板。"""
from 过日子 import *; from 地_通铺 import cave, beam; from 地_竹架 import cut
def back_():
    S = board(800, 190, 230, 211); X, Y = S.X, S.Y
    # 崖上两户的窗，晾着东西
    cave(S, 846, 214, 13, 15, 51, shut=Mat(.57, .040, 96, .3, (4, 8))); [S.dome(846 + d, 227.5, 2.8, 2.4, 2, GR.new(L=.56), z=8, seed=int(d + 9), rough=.5) for d in (-4, 0, 4)]
    beam(S, 857, 214, 10, 3); drape(S, 860, 867, lambda x: 214., 15, ROSEC, [(11, 1., LIN)], z=9, seed=3)
    # 夹缝：土砖码成半人高，盖着旧席；接雨的缸；斜靠的长木板；爬上崖的藤
    for j in range(5):
        for i in range(4 - (j > 3)): S.slab(878 + i * 8.6 + (j % 2) * 2.2, 394 - 6.4 * j, 885.6 + i * 8.6 + (j % 2) * 2.2, 400 - 6.4 * j, 3, ADB.new(L=.60 + .025 * ((i * 3 + j) % 3)), z=8, seed=i + 7 * j, rough=.6)
    S.poly([(876, 366), (912, 367), (914, 373), (874, 372)], 14, MATW, 0, over=True); [S.dome(x, 366, 3.4, 2.4, 3, ROCKG, z=17, seed=x, rough=.3) for x in (883, 906)]
    S.rod(868, 400, 876, 322, 4, OLDP, z=5, seed=4); S.rod(873, 400, 884, 334, 3, OLDP.new(L=.53), z=6, seed=5)
    V_ = lambda y: 903 + 2.4 * math.sin(y / 11); [S.rod(V_(y), y, V_(y + 6), y + 6, 1.5, LOG.new(L=.45), z=4, grain=False) for y in range(296, 366, 6)]; [crown(S, V_(y) + (-2 if k % 2 else 2), y, 9 - k * .3, 6, 0, 120 + k, 8, z=6, sz=(2.4, 4)) for k, y in enumerate(range(298, 346, 8))]
    [S.grass(x, 401, h, 7, M, x, z=16) for x, h, M in ((872, 7, GR), (912, 8, DRYG))]; done(S, '拉坯铺_后', T=16); cut('拉坯铺_后')
def face_():
    S = board(610, 230, 430, 172); X, Y = S.X, S.Y
    # 拉坯的转盘：石头飞轮、木轴、盘上一只正在往上长的坯；旁边小凳、水钵
    S.dome(666, 399, 12, 4, 4, ROCKG.new(L=.60), z=9, seed=3, sq=3); S.rod(666, 396, 666, 379, 3, WD, z=10); S.slab(656, 376, 676, 379.4, 4, OLDP, z=13, seed=2); jar(S, 666, 360, [(0, 4.6), (2, 4.4), (5, 5.8), (11, 7.4), (16, 5)], WET.new(amp=.3), 0, 13, seed=5, rim=1.6)
    # 长凳上晾着一排湿碗；墙角堆着的泥、湿布盖着
    r = np.random.default_rng(2); [(S.poly([(x - 4.2, 380), (x + 4.2, 380), (x + 2.2, 386.4), (x - 2.2, 386.4)], 13, (WET if i < 3 else BISQ).new(), 0, over=True), S.stain((np.abs(X - x) < 3.4) & (np.abs(Y - 380.6) < .7), None, -.8)) for i, x in enumerate((691, 701, 711))]
    # 檐口挂的：围裙、葫芦瓢
    drape(S, 756, 765, lambda x: 343., 19, LIN.new(L=.70), [(13, 1.6, WET)], z=9, seed=6)
    # 瓦匠家：檐上三盆花，墙上拍板和泥抹子，檐下玉米
    for i, x in enumerate((921, 929, 1009)): pot(S, x, 327, 3.6, 6.6, CLAY, z=13, seed=x); [S.dome(x + d, 319.4 - (d == 0) * 1.6, 2.4, 2, 2, GR.new(L=.56), z=15, seed=x + d, rough=.5) for d in (-3, 0, 3)]; [S.dome(x + d, 317.6 - (d == 0) * 1.4, 1.2, 1.1, 1.5, RED.new(L=.60), z=19, seed=x + d + 40) for d in (-3, .5, 3)]
    string_(S, 961, 345, 6, YEL, z=12, seed=4); string_(S, 966, 345, 4, RED, z=12, seed=5)
    S.slab(1009, 352, 1015, 364, 1.6, WD.new(L=.56), z=10, seed=3); S.rod(1012, 363, 1012, 370, 1.8, WD, z=10)
    [S.dome(x, 399.6, r.uniform(1.3, 2.3), 1.2, 1.4, Mat(*TL[int(x) % 6], .2, (3, 3)), z=5, seed=int(x)) for x in r.uniform(960, 1016, 9)]
    done(S, '拉坯铺_墙', T=7)
def shadow_():
    def f(X, Y):
        lv = np.zeros(X.shape); k = (X > 912) & (X < 1030) & (Y > 344); e = 1.6 * np.abs(np.sin((X - 912) * math.pi / 5.6)); lv[k & (Y < 358 + e + 1.4 * wave(X, 19, 1))] = 1; lv[k & (Y < 350 + e)] = 2; ey = 240 + np.abs(X - 972) * .60; lv[(X > 918) & (X < 1026) & (Y > ey) & (Y < ey + 9 + 1.2 * wave(X, 7, 2)) & (Y < 322)] = 1; return lv
    a = shade(905, 235, 130, 165, f, (0, 46, 84)); im = Image.new('RGBA', (GW, GH)); [PI.house(im, h) for h in PI.WALK['houses'] if h['id'] == 'yan']; a[np.array(im)[235:400, 905:1035, 3] == 0] = 0; pr = Image.new('RGBA', (GW, GH)); PI.props(pr); a[np.array(pr)[235:400, 905:1035, 3] > 0] = 0; msave(a, 905, 235, '拉坯铺_影')
def front_(): S = board(610, 384, 430, 20); [S.grass(x, 401.6, h, 7, M, x, z=5) for x, h, M in ((628, 6, DRYG), (800, 6, GR), (866, 6, GR), (962, 5, DRYG))]; done(S, '拉坯铺_前', T=4)
if __name__ == '__main__': back_(); face_(); shadow_(); front_()
