"""下街沉影：崖面整条压暗，留几道斜着照进来的太阳。只加影子，不改谁的颜色。
下街_沉 = 崖和屋后的东西上（房子下面）；<地>_沉 = 落在房子上的，进屋跟前墙一起淡掉。"""
from 过日子 import *
SL = .62; AL = (0, 44, 84, 116); AB = (0, 56, 106, 142)
SUN = ((36, 126, 190, 400), (818, 948, 190, 400), (1112, 1216, 286, 400), (1262, 1322, 190, 284), (1470, 1560, 190, 400))      # 每道光：在 y=190 处的左右、上下范围
def shaft(X, Y, seed=0):                                # 到最近一道光的距离（光里是负的）
    u = X - (Y - 190) * SL + 5 * bnoise(X, Y, 29, 17, 201) + 2 * bnoise(X, Y, 7, 5, 202) + 1.6 * wave(Y, 23, 203); d = np.full(X.shape, 999.)
    for a, b, y0, y1 in SUN: d = np.minimum(d, np.where((Y > y0) & (Y < y1), np.maximum(a - u, u - b), 999))
    return d
def back_():
    x0, y0, w, h = -40, 184, 1900, 216; Y, X = np.mgrid[0:h, 0:w].astype(float); X += x0 + .5; Y += y0 + .5; d = shaft(X, Y); lv = np.where(d < 0, 0, np.where(d < 9, 1, 2)); top = 207 + 4 * wave(X, 57, 204) + 2 * wave(X, 15, 205); lv[Y < top] = 0
    lv[(X > 1037) & (X < 1432) & (Y > 288) & (Y < 322 + 3 * wave(X, 31, 206)) & (d > 0)] = 3; lv[(X < 0)] = np.minimum(lv[X < 0], 1); r = 1640 + (Y - 190) * .75; lv[(X > r + 60) & (lv == 2)] = 1; lv[X > 1800] = np.minimum(lv[X > 1800], 1); fade = X > 1830 - 6 * bnoise(X, Y, 19, 13, 207); lv[fade] = 0
    a = shimg(lv.astype(int), AB); lo = np.array(Image.open(PI.LAND / 'lower.png').convert('RGBA')).astype(int); g = (lo[..., 3] > 0) & (lo[..., 0] - lo[..., 1] < 13) & (np.arange(lo.shape[1])[None, :] > 400) & (np.arange(lo.shape[1])[None, :] < 700); k = np.zeros(a.shape[:2], bool); H = min(h, lo.shape[0] - y0); k[:H, 40:40 + 1440] = g[y0:y0 + H]; a[k] = 0
    st = strip(False).crop((x0 + T.X0, y0 + T.Y0, x0 + w + T.X0, y0 + h + T.Y0)); a[np.array(st)[..., 3] == 0] = 0; msave(a, x0, y0, '下街_沉')
def roomcut(a, x0, y0, ids):
    im = Image.new('RGBA', (2300, 540)); [PI.house(im, h) for h in PI.WALK['houses'] if h['id'] in ids]
    if 'pu' in ids:
        for k, n, x, y in (('sand_yaopo', 'pu', -28, 564),): [T.put(im, Image.open(OUT / n / f'{q}.png').convert('RGBA'), x + RECT[k][0], y + RECT[k][1]) for q in ('屋身', '前墙')]
        lo = Image.open(TOWN / 'sand_yaopo' / 'lower.png').convert('RGBA'); T.put(im, lo, *RECT['sand_yaopo'][:2])
    H, W = a.shape[:2]; a[np.array(im)[y0:y0 + H, x0:x0 + W, 3] == 0] = 0; return a
def on_():
    def f(X, Y):                                        # 缸婆：右半边在崖的影子里；面铺：右边树荫压过来，左边灶台亮着
        lv = np.zeros(X.shape); w = leafy(X, Y, 211, 7, 3); lv[(X > 20) & (X < 170) & (X < 92 - .62 * (400 - Y) * .5 + w)] = 1; lv[(X > 224) & (X < 440) & (X > 352 - .5 * (Y - 322) + 2 * w)] = 1; lv[(X > 224) & (X < 440) & (X > 398 - .5 * (Y - 322) + 2 * w)] = 2; lv[(X > 230) & (X < 356) & (Y > 338) & (Y < 366) & (X > 236)] += 1; return lv
    msave(roomcut(shade(20, 270, 430, 130, f, AL), 20, 270, ('gang', 'mian')), 20, 270, '缸婆_沉')
    def f(X, Y):                                        # 拉坯铺：二楼左边树荫，楼下整间再沉一档；瓦匠家亮着，只有楼下暗
        lv = np.zeros(X.shape); w = leafy(X, Y, 212, 8, 3); lv[(X < 868) & (Y > 276) & (Y < 341) & (X < 676 + w * 2 - .3 * (Y - 276))] = 1; k = (X > 634) & (X < 852) & (Y > 344) & ~((X < 706) & (Y < 355)); lv[k] = 1; lv[k & (Y < 372 + 2 * wave(X, 23, 213))] = 2; lv[(X > 905) & (Y > 346)] = 1; return lv
    msave(roomcut(shade(610, 262, 430, 138, f, AL), 610, 262, ('pi', 'yan')), 610, 262, '拉坯铺_沉')
    def f(X, Y):                                        # 通铺右半、窑棚里
        lv = np.zeros(X.shape); w = leafy(X, Y, 214, 5, 2); lv[(X > 1424) & (X < 1622) & (X > 1572 - .4 * (Y - 300) + w) & (Y > 304)] = 1; k = (X > 1640) & (X < 1784) & (Y > 341); lv[k] = 2; lv[k & (Y > 384 + 2 * wave(X, 19, 215))] = 1; lv[(X > 1628) & (X < 1804) & (Y > 304) & (Y < 340) & (X > 1720 - .5 * (Y - 304) + w)] = 1; return lv
    a = shade(1410, 296, 400, 104, f, AL); a[(np.mgrid[0:104, 0:400][0] + 296.5) > ground(np.arange(1410, 1810) + .5)[None, :] - .5] = 0; msave(a, 1410, 296, '通铺_沉')
def clean():                                            # 竹架底下那道光里，旧的架影让开
    q, x0, y0 = mload('竹架_影'); a = np.array(q); h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(float); X += x0 + .5; Y += y0 + .5; a[(shaft(X, Y) < 0) & (Y > 296 + 2 * wave(X, 15, 216))] = 0; msave(a, x0, y0, '竹架_影')
if __name__ == '__main__': back_(); on_(); clean()
