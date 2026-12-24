"""缸婆家和面铺：缸婆把补不好的缸拿来种菜，屋后坡上一溜；两家中间是面铺晾面的架子；面铺檐下挑一面画着碗的布幌。"""
from 过日子 import *; from 地_竹架 import cut
def shardpot(S, x, y, r, h, M, seed, plant):             # 半截缸：口是破的，里头种着东西
    X, Y = S.X, S.Y; v = (y - Y) / h; R_ = r * np.interp(v, [0, .5, 1], [.62, 1., .92]); br = 1 + .16 * wave(X, 5, seed) + .12 * wave(X, 11, seed + 1); m = (np.abs(X - x) < R_) & (v > 0) & (v < br); plant and [S.dome(x + (i - 2) * r * .42, y - h - 1.5 + abs(i - 2) * .9 - (i % 2) * 1.8, r * .42, r * .42, 3, plant.new(L=plant.L + .03 * (i % 3 - 1)), z=5, seed=seed + i, rough=.45) for i in range(5)]
    S.put(8 + .6 * np.sqrt(np.clip(R_ ** 2 - (X - x) ** 2, 0, None)), m, M, 0, over=True); S.stain(m & (np.abs(X - x + r * .2 - 1.2 * wave(Y, 7, seed)) < .5), None, -.9)
VEG = GR.new(L=.56); CAB = Mat(.64, .062, 128, .4, (4, 4))
def noodles(S, x0, x1, y, ln, seed):                     # 一杆面：一缕一缕垂着，长短不齐
    r = np.random.default_rng(seed); X, Y = S.X, S.Y; S.rod(x0 - 4, y, x1 + 4, y, 2, BAMB, z=14, seed=seed); m = (X > x0) & (X < x1) & (Y > y) & (Y < y + ln + 1.6 * wave(X, 5, seed) + 1.2 * wave(X, 13, seed + 1)) & (np.abs(X - (x0 + x1) / 2 - .6 * wave(Y, 21, seed)) > .6); S.put(10 + 1.2 * np.cos((X + .5 * wave(Y, 17, seed)) * 2 * math.pi / 4.2), m, Mat(.80, .042, 84, .2, (3, 9)), .25 * wave(X, 6, seed + 2), over=True)
def flag(S):                                            # 布幌：画一只冒热气的碗
    X, Y = S.X, S.Y; drape(S, 204, 219, lambda x: 327.4, 25, BLU.new(L=.50), z=13, seed=5); q = ((np.hypot((X - 211.5) / 5, (Y - 340) / 5) < 1) & (Y > 340)) | ((np.abs(X - 211.5) < 2.4) & (np.abs(Y - 345.4) < .9)); S.stain(q & (S.Z > 8), LIN, .1); [S.stain((np.abs(X - x - .7 * np.sin(Y * 1.2)) < .6) & (Y > 333) & (Y < 338.4) & (S.Z > 8), LIN, .1) for x in (209.5, 213.5)]
def back_():
    S = board(-40, 190, 280, 211); X, Y = S.X, S.Y
    # 屋后坡上：石头垒的一道坎，上面一溜破缸种的菜
    slope_wall(S, 96, 188, [(96, 302), (106, 291), (116, 284), (150, 283), (188, 283.5)], 307, 7, ADB.new(L=.615, C=.050)); r = np.random.default_rng(5); [S.dome(x, y, r.uniform(3.4, 5.6), r.uniform(2.2, 3.2), 2.6, EARTH.new(L=.60 + .03 * r.normal(), C=.034), z=6, seed=int(x), rough=.25, sq=2.8) for x, y in ((112, 294), (121, 289.5), (131, 296), (160, 290), (168, 297), (180, 289), (176, 301), (120, 302))]
    for k, (x, r, h, M, P) in enumerate(((112, 6, 11, CLAY, VEG), (126.5, 5, 8, BISQ, CAB), (167, 5.4, 9, CLAY.new(L=.55), VEG), (180, 6.4, 13, BISQ, CAB))): shardpot(S, x, 284, r, h, M, 60 + k, P)
    # 豆架：三根棍扎成的，藤爬满
    for a in (-6, 0, 6): S.rod(15 + a, 370, 15 + a * .15, 326, 1.6, BAMB, z=6, seed=int(a + 9))
    [S.dome(15 + 6 * math.sin(k * 1.9) * (1 - k / 16), 365 - k * 3.2, 3.2, 2.7, 3, VEG.new(L=.55 + .035 * (k % 3)), z=8, seed=k, rough=.5) for k in range(12)]; [S.rod(15 + d, y, 15 + d + .4, y + 5, 1.2, RED.new(L=.55), z=13, grain=False) for d, y in ((-4, 346), (3, 338), (4, 354))]
    # 坡和崖交界的地方：一挂野藤
    V_ = lambda y: 190 + 2.6 * math.sin(y / 13) + 1.2 * math.sin(y / 5); [S.rod(V_(y), y, V_(y + 6), y + 6, 1.6, LOG.new(L=.45), z=6, grain=False) for y in range(192, 276, 6)]
    for k, y in enumerate(range(194, 272, 7)): crown(S, V_(y) + (-2 if k % 2 else 2), y, 11.5 - k * .6, 7.2 - k * .2, 0, 80 + k, 11 - k // 2, z=8, sz=(2.6, 4.4))
    # 两家中间：晾面的架子
    for x in (173, 217): post(S, x, 334, 401, 2.8, BAMB, z=9)
    S.rod(172, 339, 218, 339, 2, BAMB, z=14, seed=3); [piece(f'晾面{i + 1}', 165, 330, 60, 60, lambda S: noodles(S, *q), '屋后', '搭在 y 339 的竹竿上（竿子也在图里），上沿不动，一缕一缕晃') for i, q in enumerate(((177, 193, 339, 33, 3), (196, 214, 339, 29, 4)))]; S.rod(170, 384, 220, 384, 2, BAMB, z=8); bask(S, 212, 401, 7, 8, z=16, seed=4, fill=Mat(.80, .040, 84, .2))
    # 院墙头上：两只小罐、一棵多肉
    for x, r, h, M in ((3, 4, 8, CLAY),): pot(S, x, 366, r, h, M, z=10, seed=int(x))
    [S.grass(x, y, h, 7, M, x, z=16) for x, y, h, M in ((-20, 401, 9, DRYG), (168, 401, 7, GR), (223, 401, 8, DRYG), (146, 284, 6, DRYG))]; done(S, '缸婆_后', T=16); cut('缸婆_后')
def face_():
    S = board(20, 280, 440, 124); X, Y = S.X, S.Y
    # 缸婆屋顶：几个晒着的瓜；檐下红辣椒和蒜；门边一把笤帚
    for x, y, r, M in ((56, 330, 5.4, YEL.new(L=.66, h=62, C=.105)), (68, 332, 4.2, YEL.new(L=.70, h=70, C=.095)), (78.5, 331, 4.8, Mat(.62, .070, 112, .3))): S.dome(x, y, r, r * .78, 4, M, z=9, seed=int(x)); [S.stain((np.abs(X - x - d * r * .42 * np.sqrt(np.clip(1 - ((Y - y) / (r * .78)) ** 2, 0, 1))) < .45) & (np.hypot((X - x) / r, (Y - y) / r / .78) < .95), None, -.7) for d in (-1, 0, 1)]; S.rod(x, y - r * .7, x + 1, y - r * .7 - 2.4, 1.3, GR.new(L=.48), z=14, grain=False)
    string_(S, 88, 344, 6, RED, z=9, seed=1); string_(S, 94, 344, 4, LIN, z=9, seed=2)
    S.rod(47, 372, 49, 390, 1.6, WD, z=8); [S.rod(49, 389, 49 + d, 399.4, 1.7, STRW.new(L=.62), z=9, grain=False) for d in (-3, -1.4, 0, 1.6, 3)]
    # 面铺：挑出去的布幌，画一只冒热气的碗；屋顶一席辣椒；檐下灯
    S.rod(226, 327, 203, 325, 2, WD, z=12); piece('面铺布幌', 196, 318, 32, 44, flag, '人后', '挂在 y 327 的挑杆上，上沿不动，往右飘', T=7)
    S.poly([(372, 299), (402, 299), (408, 312), (368, 312)], 8, MATW, 0, over=True); r = np.random.default_rng(9); [S.dome(x, y, 2.4, 1.6, 2, RED.new(L=.57 + .03 * r.normal()), z=10, seed=i) for i, (x, y) in enumerate(zip(r.uniform(374, 403, 34), r.uniform(301, 310, 34)))]
    done(S, '缸婆_墙', T=7)
def shadow_():
    def f(X, Y):
        lv = np.zeros(X.shape); e = 1.7 * np.abs(np.sin((X - 28) * math.pi / 6)); lv[(X > 30) & (X < 166) & (Y > 339) & (Y < 351 + e + 1.2 * wave(X, 21, 1))] = 1; lv[(X > 30) & (X < 166) & (Y > 339) & (Y < 344 + e)] = 2; lv[(X > 30) & (X < 166) & (Y > 394 + 1.4 * wave(X, 13, 4)) & (Y < 400)] = 1; return lv
    a = shade(20, 330, 160, 71, f, (0, 50, 88)); im = Image.new('RGBA', (GW, GH)); [PI.house(im, h) for h in PI.WALK['houses'] if h['id'] == 'gang']; a[np.array(im)[330:401, 20:180, 3] == 0] = 0; pr = Image.new('RGBA', (GW, GH)); PI.props(pr); a[np.array(pr)[330:401, 20:180, 3] > 0] = 0; msave(a, 20, 330, '缸婆_影')
def front_(): S = board(-40, 384, 500, 20); [S.grass(x, 401.6, h, 7, M, x, z=5) for x, h, M in ((36, 6, GR), (104, 5, DRYG), (176, 6, DRYG), (230, 6, GR))]; done(S, '缸婆_前', T=4)
if __name__ == '__main__': back_(); face_(); shadow_(); front_()
