"""竹架和架下的崖脚：上面一层住着看窑的老人家，门开在架板上；下面是瓦匠摆开的晾棚——半筒模子、拍瓦的矮凳、挡灰的布帘。"""
from 过日子 import *; from 地_通铺 import cave, beam
def bam():                                              # 竹架本身的像素（在 lower 里），后面的东西要让开它
    q = np.array(Image.open(PI.LAND / 'lower.png').convert('RGBA'))[T.Y0:, T.X0:] if Image.open(PI.LAND / 'lower.png').size[0] > GW else np.array(Image.open(PI.LAND / 'lower.png').convert('RGBA')); return q[..., 3] > 0
def cut(name, floor=399):
    f = ML / f'{name}.png'; a = np.array(Image.open(f)); x0, y0 = json.loads(f.with_suffix('.json').read_text()); B = bam(); H, W = a.shape[:2]; k = B[max(y0, 0):y0 + H, x0:x0 + W]; a[:k.shape[0], :k.shape[1]][k] = 0; Image.fromarray(a).save(f)
def back_():
    S = board(1030, 188, 410, 213); X, Y = S.X, S.Y
    # 架板上那一户：抹白的门洞、两级石阶、门边的小窗，门口一把矮椅
    cave(S, 1300, 232, 23, 49, 41, door=True); S.slab(1284, 277.5, 1317, 281, 5, LIM.new(L=.68), z=6, seed=3)
    # 门上一片小瓦檐
    roof(S, 1280, 1321, 219, 228, 2, 0, 44, cw=5, rw=5, z=12, pal=TL[:4], sag=.3); [S.rod(x, 228, x + 3, 235, 2, WD, z=9, seed=x) for x in (1285, 1312)]
    # 竹椅
    S.rod(1272, 262, 1273, 281, 1.6, BAMB, z=10); S.rod(1282, 271, 1282, 281, 1.6, BAMB, z=10); S.rod(1271, 271, 1283, 271, 2, BAMB, z=12); S.rod(1272, 265, 1272.4, 271, 2.2, BAMB, z=11)
    # 从门边拉到架柱的晾绳
    beam(S, 1281, 238, -9, 5); beam(S, 1211, 247, 7, 6); line(S, (1272, 238), (1217, 246), 5, [(1222, 1232, 17, LIN, [(12, 1., BLU)], None), (1234, 1245, 15, Mat(.60, .060, 24, .3), [], SHIRT), (1259, 1267, 16, BLU.new(L=.57), [], PANTS)], z=8)
    # 架下左边：靠崖一排木架，一层层半筒瓦模；一块蓝灰布帘挡灰
    for x in (1064, 1096, 1128): post(S, x, 340, 400, 2.6, WD, z=6)
    for y in (350, 367, 384):
        S.rod(1059, y, 1133, y - .5, 2.4, OLDP, z=9, seed=y); r = np.random.default_rng(y); [S.dome(x, y - 3.6, 3.6, 3.7, 3, (WET if y > 380 else Mat(*TL[int(x) % 4], .3, (4, 3))).new(), z=7, seed=int(x), sq=2.6) for x in np.arange(1066, 1130, 7.8) if r.uniform() > .18]
    # 架下中间：矮凳、拍板、一坨泥、一叠竹筛
    S.slab(1150, 385, 1184, 389, 4, OLDP, z=12, seed=6); [post(S, x, 388, 400, 2.6, OLDP, z=11) for x in (1154, 1180)]; S.dome(1162, 382, 7, 4.6, 5, WET, z=13, seed=5, rough=.25); [S.rod(1173, 383 - 2.2 * i, 1183, 383 - 2.2 * i, 2, BAMB, z=13, seed=i, grain=False) for i in range(3)]
    pot(S, 1196, 400, 7, 16, CLAY.new(L=.57), z=12, seed=7)
    # 崖上挂着的家什：竹筛、绳圈、一串蒜、灯笼一样的陶罩
    q = np.hypot((X - 1158) / 8, (Y - 326) / 8); S.put(8 + 2 * (q > .82), q < 1, STRW, .35 * np.sign(np.sin(X * 1.6)) * np.sign(np.sin(Y * 1.6)), over=True); q = np.hypot((X - 1190) / 6, (Y - 327) / 7); S.put(8, (q < 1) & (q > .62), HEMP, .3 * np.sin(np.arctan2(Y - 327, X - 1190) * 9), over=True)
    # 老窑门边：熏黑、一把钩、右边一堆柴
    [S.rod(1297 + 4.2 * (i % 5) + (i // 5) * 2, 398 - 3.8 * (i // 5), 1304 + 4.2 * (i % 5) + (i // 5) * 2, 397 - 3.8 * (i // 5), 3.4, LOG.new(L=.50 + .03 * (i % 3)), z=6 + i * .1, seed=i) for i in range(0)]
    # 崖面上的草和石缝里的一丛
    [S.grass(x, y, h, 7, M, x, z=8) for x, y, h, M in ((1141, 250, 8, GR), (1396, 236, 9, GR), (1207, 400, 7, GR), (1141, 400, 7, DRYG))]
    done(S, '竹架_后', T=16); cut('竹架_后')
def face_():
    S = board(1030, 270, 410, 134); X, Y = S.X, S.Y
    # 架板下吊着的：一盏灯、一捆绳、几只吊着晾的小碗；挂在板沿的一席
    for x, L_ in ((1206, 17), (1310, 13)): S.rod(x, 288, x, 288 + L_, 1.2, HEMP, z=8, grain=False)
    S.dome(1206, 309, 4.2, 5, 4, YEL.new(L=.74), z=9, seed=4, sq=2.6); S.slab(1202, 303, 1210, 305, 2, CLAY.new(L=.50), z=13); S.slab(1202.4, 312.6, 1209.6, 314.4, 2, CLAY.new(L=.50), z=13)
    bask(S, 1310, 312, 7, 10, z=9, seed=6, fill=YEL.new(L=.66))
    drape(S, 1219, 1240, lambda x: 288.4, 21, Mat(.55, .034, 250, .3, (6, 6)), [(16, 1.2, LIN)], z=10, seed=8); drape(S, 1345, 1366, lambda x: 288.4, 17, ROSEC, [(4, 1., LIN), (12, 1., LIN)], z=10, seed=9)
    r = np.random.default_rng(4); [S.dome(x, 399.6, r.uniform(1.3, 2.4), 1.2, 1.4, Mat(*TL[int(x) % 6], .2, (3, 3)), z=5, seed=int(x)) for x in r.uniform(1062, 1190, 15)]
    done(S, '竹架_墙', T=7)
def shadow_():
    g = ground(np.arange(1030, 1440) + .5); B = bam()
    def f(X, Y):
        lv = np.zeros(X.shape); e = 2.2 * wave(X, 37, 2) + 1.2 * wave(X, 11, 3); lv[(X > 1037) & (Y > 288) & (Y < 344 + e + .05 * (X - 1037))] = 1; lv[(X > 1037) & (Y > 288) & (Y < 311 + e)] = 2; k = (X > 1052) & (X < 1142) & (Y > 343 - .10 * (X - 1052)); lv[k] = np.maximum(lv[k], 1); return lv
    a = shade(1030, 270, 410, 134, f, (0, 50, 88)); Y = np.mgrid[0:134, 0:410][0] + 270.5; a[Y > g[None, :] - .5] = 0; a[B[270:404, 1030:1440]] = 0
    st = Image.new('RGBA', (GW, GH)); PI.props(st); [PI.house(st, h) for h in PI.WALK['houses']]; a[np.array(st)[270:404, 1030:1440, 3] > 0] = 0; msave(a, 1030, 270, '竹架_影')
def front_(): S = board(1030, 380, 410, 24); [S.grass(x, 401.5, h, 7, M, x, z=5) for x, h, M in ((1056, 6, DRYG), (1146, 6, GR), (1214, 7, DRYG), (1392, 6, GR))]; done(S, '竹架_前', T=4)
if __name__ == '__main__':
    b = bam(); print(b.shape, '架区不透明占', b[290:395, 1040:1430].mean().round(3)); back_(); face_(); shadow_(); front_()
