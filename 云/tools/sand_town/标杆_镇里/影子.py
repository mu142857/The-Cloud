"""画死的影子：崖影（房子和树后面的崖、台阶）、各家的屋影。只有几档平的深浅，边顺着叶子、瓦、墙的形状走。"""
from 镇里库 import *
def cliff_():                                           # 太阳从左上来：硬层挑出来，底下整片在影子里；右边有一道斜着的口子，太阳漏进去
    Y, X = np.mgrid[0:240, 0:1240].astype(float); X += .5 + 180; Y += 184.5; f = 3.2 * wave(X, 47, 71) + 1.6 * wave(X, 13, 72) + .8 * wave(X, 5, 73); w = 5 * bnoise(X, Y, 31, 17, 74) + 2 * bnoise(X, Y, 9, 6, 75)
    lv = np.zeros(X.shape, int); m = Y > 223 + f; lv[m] = 1; right = X - (Y - 222) * .86 > 868 + w; lv[right] = 0; lv[(Y > 214 + f) & ~right & (X > 440) & (X < 700)] = 1
    trunk = np.hypot((X - 520) / 128, (Y - 318) / 96) + .05 * bnoise(X, Y, 21, 15, 76) + .03 * bnoise(X, Y, 6, 5, 77) < 1; lv[m & trunk & ~right] = 2
    a = shimg(lv, (0, 58, 104, 140)); c = np.array(Image.open(PI.LAND / 'cliff.png').convert('RGBA'))[184:424, 180:1420]; up = np.array(Image.open(PI.LAND / 'upper.png').convert('RGBA'))[184:424, 180:1420]; a[(c[..., 3] == 0) & (up[..., 3] == 0)] = 0; a[Y > 398] = 0; msave(a, 180, 184, '崖影')
def houses_():                                          # 各家自己一张：进屋时跟着前墙一起淡掉
    Y, X = np.mgrid[0:140, 0:760].astype(float); X += .5 + 210; Y += 270.5
    def cut(lv, ids):                                   # 只落在这家的墙上，不落到旁边
        a = shimg(lv, (0, 52, 92, 128)); im = Image.new('RGBA', (GW, GH)); [PI.house(im, h) for h in PI.WALK['houses'] if h['id'] in ids]; a[np.array(im)[270:410, 210:970, 3] == 0] = 0; return a
    # 面铺：檐口一道影子，瓦头的波浪往右下挪；窗口里、门帘后面深一档
    e = 349 + 7 * np.clip((X - 330) / 100, 0, 1) + 2.0 * np.abs(np.sin((X - 226) * math.pi / 5.2)) + 1.2 * wave(X, 23, 81); lv = np.zeros(X.shape, int); lv[(Y > 321) & (Y < e)] = 1; lv[(X > 355) & (X < 385) & (Y > 341) & (Y < 392 + 2 * wave(X, 9, 88))] = 1; lv[(X > 357) & (X < 383) & (Y > 341) & (Y < 352 + 1.5 * wave(X, 7, 89))] = 2; lv[(X > 233 + .5 * (Y - 334)) & (X < 339) & (Y > 338) & (Y < 380 - 4 * bnoise(X, Y, 19, 9, 82))] = 1; lv[(X > 240 + .5 * (Y - 334)) & (X < 337) & (Y > 340) & (Y < 357 + 2 * wave(X, 9, 83))] = 2; msave(cut(lv, ['mian']), 210, 270, '屋影_面铺')
    # 拉坯铺：楼底下整间沉下去，越往里越深，脚边太阳斜着扫进来一截；白棚布、二楼不动
    aw = (X > 628) & (X < 705) & (Y < 354.5); lv = np.zeros(X.shape, int); m = (X > 626) & (Y > 340) & ~aw; lv[m] = 1; lv[m & (Y > 343) & (Y < 381 - .16 * np.abs(X - 740) + 2.4 * wave(X, 27, 84) + 1.2 * wave(X, 7, 85)) & (X > 634)] = 2; lv[m & (Y > 390.5 - .10 * ((X - 640) % 88) + 1.2 * wave(X, 17, 86))] = 0; e2 = 288 + .8 * wave(X, 11, 87); lv[(X > 622) & (Y > 274.5) & (Y < e2)] = 0; msave(cut(lv, ['pi']), 210, 270, '屋影_拉坯铺')
def tree_():                                            # 树冠底下：粗枝和树干的上半截、街面、街边的石头；剖面的土在路沿底下
    lo = np.array(Image.open(PI.LAND / 'lower.png').convert('RGBA'))[190:420, 420:700].astype(int); Y, X = np.mgrid[0:230, 0:280].astype(float); X += 420.5; Y += 190.5; w = leafy(X, Y, 91); green = lo[..., 0] - lo[..., 1] < 13; wood = (lo[..., 3] > 0) & ~green; lv = np.zeros(X.shape, int); lv[wood & (Y < 322 + w - .25 * (X - 520))] = 1; lv[wood & (Y < 297 + w * .7)] = 2; lv[wood & (X > 566 + .8 * wave(Y, 13, 92) + (Y - 340) * .06) & (Y > 300)] = np.maximum(lv[wood & (X > 566 + .8 * wave(Y, 13, 92) + (Y - 340) * .06) & (Y > 300)], 1)
    msave(shimg(lv, (0, 52, 92, 128)), 420, 190, '树影')
    Y, X = np.mgrid[0:60, 0:1440].astype(float); X += .5; Y += 398.5; mn = np.array(Image.open(PI.LAND / 'main.png').convert('RGBA'))[398:458]; ed = 62 * (1 - sm(0, 120, X)) ** 1.5 + 62 * sm(1300, 1440, X) ** 1.5; lv = np.zeros(X.shape, int); lv[Y > ed + 407.5 + 1.2 * wave(X, 53, 93) + 1.2 * wave(X, 17, 94)] = 1; lv[Y > ed + 421 + 2 * wave(X, 41, 95) + 1.2 * wave(X, 13, 96)] = 2; sh = (X > 436 + 3 * wave(Y, 5, 97)) & (X < 628) & (Y > 399) & (Y < 405) & (wave(X, 17, 98) + .5 * wave(X, 6, 99) < .55); lv[sh] = 2; a = shimg(lv, (0, 48, 92, 128)); a[mn[..., 3] == 0] = 0; msave(a, 0, 398, '剖影')
if __name__ == '__main__': cliff_(); houses_(); tree_()
