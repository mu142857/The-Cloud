"""赶鸟人家和旁边的崖脚：屋檐外搭一间鸟笼棚，长竹竿、破布条的赶鸟旗；崖脚凿的小神龛一样的碗橱、晒着的种子席；台阶脚的歇脚石和水。"""
from 过日子 import *; from 地_通铺 import cave
def pigeon(S, x, y, f=1, L=.62, z=20): S.dome(x, y - 3, 4, 2.7, 3, Mat(L, .016, 250, .3, (3, 3)), z=z, seed=int(x)); S.dome(x + f * 3.4, y - 6, 1.9, 1.8, 3, Mat(L - .06, .024, 230), z=z + 1, seed=int(x) + 1); S.rod(x - f * 2.6, y - 2.8, x - f * 7, y - 2, 2, Mat(L - .08, .016, 260), z=z, grain=False); S.rod(x + f * 5, y - 5.8, x + f * 6.8, y - 5.3, 1.1, Mat(.70, .06, 60), z=z, grain=False); S.rod(x, y - 1, x, y + .4, 1, RED.new(L=.55), z=z, grain=False)
def back_():
    S = board(990, -10, 450, 192); X, Y = S.X, S.Y
    # 溜泥的滑槽脚下：漏出来的泥堆、挡泥的木板、铲子
    S.dome(1058, 181, 17, 11, 7, EARTH.new(L=.60), z=6, seed=2, rough=.22); S.dome(1070, 181, 9, 6, 5, EARTH.new(L=.57), z=7, seed=3, rough=.25); S.slab(1036, 168, 1041, 181, 4, OLDP, z=12, seed=1); S.rod(1061, 174, 1049, 143, 2, WD.new(L=.58), z=14, seed=5); S.poly([(1057, 170), (1066, 172), (1064, 182), (1058, 180)], 15, ROCKG.new(L=.53), 0, over=True)
    # 屋右边接出来的一间鸟笼：竹条、草顶
    for x in (1222, 1247): post(S, x, 128, 181, 3, BAMB, z=12)
    S.slab(1220, 131, 1250, 180, 1.5, MATW.new(L=.50), z=2, seed=7); [S.rod(x, 133, x, 180, 1.1, BAMB, z=11, grain=False) for x in np.arange(1226, 1246, 3.4)]; [S.rod(1220, y, 1249, y, 1.8, BAMB, z=13) for y in (134, 156, 178)]; [pigeon(S, x, y, f, L, 7) for x, y, f, L in ((1230, 155, 1, .66), (1240, 155, -1, .56), (1234, 178, 1, .60))]
    thatch(S, 1216, 1254, 122, 128, 8, STRW.new(L=.665, C=.058), z=20, seed=9); pigeon(S, 1232, 123.6, -1, .70, 26)
    # 崖上开的两个透气窗：里面是他家存种子的窑，窗口搁着罐子
    cave(S, 1262, 96, 13, 13, 21); [pot(S, x, 109, r, h, M, z=8, seed=int(x)) for x, r, h, M in ((1259, 3, 7, CLAY), (1265.5, 2.6, 5.5, BISQ))]; cave(S, 1168, 14, 11, 11, 22, shut=Mat(.57, .040, 96, .3, (4, 8)))
    S.rod(1246, 88, 1262, 84, 2.4, WD, z=8, seed=3); S.rod(1258, 85, 1282, 81, 1.8, BAMB, z=9); [drape(S, a, a + 3.4, lambda x: 83.5 - .16 * (x - 1262), l, M, z=10, seed=int(a)) for a, l, M in ((1264, 15, RED), (1269.5, 11, LIN), (1275, 17, YEL.new(L=.68)))]
    # 台阶脚：歇脚的长石、水罐、一根忘在这儿的扁担
    S.slab(1376, 171, 1412, 176, 6, ROCKG.new(L=.66), z=9, seed=4, rough=1.); [S.slab(x, 175, x + 7, 181, 5, ROCKG.new(L=.60), z=7, seed=x) for x in (1379, 1403)]; pot(S, 1407, 171, 4.6, 11, CLAY, z=14, seed=8); S.rod(1370, 181, 1384, 132, 2.2, BAMB.new(L=.62), z=6, seed=3)
    cave(S, 1408, 126, 9, 9, 24); S.dome(1408, 132, 2.6, 3, 2, YEL, z=4, seed=1)
    [S.grass(x, 181, h, 8, M, x, z=16) for x, h, M in ((1032, 9, DRYG), (1078, 8, GR), (1256, 9, DRYG), (1372, 9, GR), (1417, 8, DRYG), (1300, 7, DRYG))]; done(S, '鸽子房_后', T=16)
def face_():
    S = board(1066, 60, 170, 122); X, Y = S.X, S.Y
    [string_(S, x, 116, n, M, z=9, seed=int(x)) for x, n, M in ((1122, 6, YEL), (1128, 5, YEL.new(L=.66)))]
    drape(S, 1086, 1096, lambda x: 101., 9, LIN, [(6, .9, BLU)], z=9, seed=2); S.poly([(1096, 88), (1124, 88), (1128, 98), (1093, 98)], 8, MATW, 0, over=True); r = np.random.default_rng(5); [S.dome(x, y, 1.6, 1.2, 1.5, Mat(.45, .04, 50, .3), z=10, seed=i) for i, (x, y) in enumerate(zip(r.uniform(1098, 1123, 46), r.uniform(89.5, 96.5, 46)))]
    # 门上挂着赶鸟的木夹板；墙上几道量孩子个头的线旁边挂着小衣裳；一架小梯子靠着墙
    S.rod(1134, 181, 1129, 122, 0, WD, z=1) if False else None
    [S.slab(1138 + a, 141, 1142 + a, 154, 1.6, WD.new(L=.55 - .03 * a), z=9, seed=a) for a in (0, 3)]; S.rod(1141, 137, 1141, 142, 1.1, HEMP, z=9, grain=False)
    r = np.random.default_rng(8); [S.dome(x, 180.8 - .4 * abs(r.normal()), 1.2, .9, 1, YEL.new(L=.72), z=9, seed=i) for i, x in enumerate(1176 + 15 * r.normal(size=36))]; pigeon(S, 1168, 181, 1, .60); pigeon(S, 1184, 181, -1, .72); S.dome(1180, 178, .1, .1, 0, LIN, z=0)
    [S.grass(x, 181, h, 7, M, x, z=12) for x, h, M in ((1092, 6, DRYG), (1126, 6, GR), (1212, 8, GR))]; done(S, '鸽子房_墙', T=7)
def shadow_():
    def f(X, Y):
        lv = np.zeros(X.shape); lv[(X > 1080) & (X < 1214) & (Y > 107) & (Y < 120 + 1.4 * np.floor((X % 8) / 4) + wave(X, 19, 1))] = 1; return lv
    a = shade(1066, 90, 170, 91, f); im = Image.new('RGBA', (GW, GH)); [PI.house(im, h) for h in PI.WALK['houses'] if h['id'] == 'shu']; a[np.array(im)[90:181, 1066:1236, 3] == 0] = 0
    msave(a, 1066, 90, '鸽子房_影')
def front_(): S = board(990, 170, 450, 16); [S.grass(x, 182.4, h, 8, M, x, z=5) for x, h, M in ((1088, 6, GR), (1218, 7, DRYG), (1336, 6, DRYG))]; done(S, '鸽子房_前', T=4)
if __name__ == '__main__': back_(); face_(); shadow_(); front_()
