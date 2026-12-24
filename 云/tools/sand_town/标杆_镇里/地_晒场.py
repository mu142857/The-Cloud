"""晒场：风大太阳足。漂姐把染好的长布挂在高杆上晾；守坯的人搭了个布棚歇凉，席子、枕头、水罐都在；晒坯板一摞摞码着。"""
from 过日子 import *
def back_():
    S = board(1000, -120, 440, 132); X, Y = S.X, S.Y
    # 晾染布的高架：四根杆，两层横杆，风从左边来
    for x, y in ((1040, -97), (1084, -99), (1128, -97), (1172, -98)): post(S, x, y, 11, 3.2, WD.new(L=.55), z=5)
    S.rod(1033, -91, 1179, -92, 2.4, BAMB, z=8, seed=2)
    D = ((1046, 1062, 80, ROSEC.new(L=.64, C=.075), []), (1066, 1081, 73, YEL.new(L=.74, C=.075), []), (1088, 1105, 83, LIN.new(L=.80), [(70, 1.6, RED), (74, 1., RED)]), (1109, 1124, 69, RED.new(L=.57, C=.085), []), (1133, 1149, 79, BLU.new(L=.58), [(66, 1.6, LIN)]), (1153, 1167, 72, YEL.new(L=.68, C=.07, h=62), []))
    for i, (a, b, l, M, st) in enumerate(D): piece(f'染布{i + 1}', 1030, -100, 160, 108, lambda S: drape(S, a, b, lambda x: -91.4, l, M, st, z=9, seed=20 + i, slant=.05 + .025 * (i % 3)), '屋后', '挂在 y -91 的横杆上，上沿不动，下摆往右飘；左右两边会叠到旁边的杆子')
    # 守坯人的布棚：四根棍，补过的布，中间压得往下坠
    for x, y in ((1300, -44), (1326, -49), (1374, -47), (1392, -39)): post(S, x, y, 11, 2.8, BAMB, z=5)
    L = lambda x: -45 + 7 * math.sin((x - 1294) / 104 * math.pi) * .5 - 5 * math.sin((x - 1294) / 34) * .5; drape(S, 1294, 1398, L, 13, LIN.new(L=.74, C=.030), [(10.5, .9, ROSEC)], z=12, seed=33); m = (S.Z > 9) & (Y < -26); S.stain(m & (np.abs(X - 1329 - .5 * wave(Y, 7, 2)) < 7) & (np.abs(Y + 38) < 5), ROSEC, .1); S.stain(m & (np.abs(X - 1372) < 5) & (np.abs(Y + 36 - .4 * wave(X, 6, 2)) < 4.4), BLU.new(L=.62), .1)
    S.slab(1312, 6.6, 1372, 10, 3, MATW, z=9, seed=3, rough=.6); S.dome(1323, 3.4, 8, 3.6, 4, ROSEC, z=12, seed=4, sq=3); S.dome(1350, 4.2, 14, 3.4, 4, BLU.new(L=.60), z=12, seed=8, rough=.22, sq=2.4); S.stain((np.abs(X - 1358 - .8 * wave(Y, 5, 2)) < 1.1) & (Y < 7.6) & (Y > -1) & (S.Z > 12), LIN, 0); pot(S, 1384, 11, 6.4, 16, CLAY, z=12, seed=9); S.dome(1384, -5.8, 3.6, 1.6, 2, BISQ, z=16)
    S.rod(1350, -40, 1350, -29, 1.1, HEMP, z=9, grain=False); bask(S, 1350, -20, 6, 8, z=10, seed=6, fill=YEL)
    # 一摞摞晒坯板、靠着的长耙
    [S.slab(1186 + d, 8 - 3.6 * i, 1222 + d, 11 - 3.6 * i, 4, OLDP.new(L=.58 + .02 * (i % 3)), z=6, seed=i) for i, d in enumerate((0, 1, -2, 1, 0, 2, -1))]; S.rod(1258, 11, 1268, -44, 2, WD, z=5); S.rod(1262, -44, 1275, -42.6, 2.4, WD, z=6); [S.rod(1263 + 2.7 * i, -43, 1262.6 + 2.7 * i, -38, 1.2, WD, z=6, grain=False) for i in range(5)]
    # 崖沿：矮灌木和干草，压住一条平线
    [S.dome(x + d, 9 - abs(d) * -.12, 5, 4.4, 4, GR.new(L=.55 + .03 * (i % 2)), z=7, seed=x + d, rough=.5) for x in (1240, 1414) for i, d in enumerate((-6, 0, 6))]
    [S.grass(x, 11, h, 8, M, x, z=16) for x, h, M in ((1012, 9, DRYG), (1146, 8, DRYG), (1180, 7, GR), (1228, 9, DRYG), (1286, 9, GR), (1402, 8, DRYG), (1425, 9, DRYG))]
    S.lift = -1.5 * ((X > 1296) & (X < 1396) & (Y > -30) & (Y < 2)); done(S, '晒场_后', T=16)
def front_(): S = board(1000, -4, 440, 24); [S.grass(x, 12.5, h, 8, M, x, z=5) for x, h, M in ((1022, 6, DRYG), (1150, 5, DRYG), (1290, 6, GR), (1356, 5, DRYG))]; r = np.random.default_rng(7); [S.dome(x, 11.4, r.uniform(1.4, 2.6), 1.4, 1.5, Mat(*TL[int(x) % 6], .2, (3, 3)), z=5, seed=int(x)) for x in r.uniform(1020, 1290, 14)]; done(S, '晒场_前', T=4)
if __name__ == '__main__': back_(); front_()
