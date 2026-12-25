"""斜路上平底的东西（桌子、箱子、垛子、水缸）低的那头垫的石头和土。每件一张小图，宽 = 底宽 + 6，放在东西前面、贴着它的底。
地面高低照 cloud_steam/data/maps/sand_sink.json 量好的（cut 到顶了的几列照斜度接着往外推）。每件垫的不一样：扁石头、碎砖、碎瓦、一把土、半截陶片。
写 云/art/sand_town/垫石/*.png 和 垫石.json：at 是镇坐标左上角；sink 是东西抬回原来的高度以后该写进 sand_sink.json 的 down / cut。"""
from 埋物 import *; from 沟土 import 涂; from pathlib import Path
R = Path(__file__).resolve().parents[4]; OUT = R / '云/art/sand_town/垫石'; 沉 = json.loads((R / 'cloud_steam/data/maps/sand_sink.json').read_text())
#      块            件              原来的左上角（镇）  宽 高 低头  落差  样 (每块料：从低头往里多远、宽、料)
表 = [('sand_ji_s4', '桥尾的瓦垛', 9678, 330.4, 44, 30, '右', 7, ((-1, 15, '石'), (13, 9, '瓦'), (21, 11, '石'))),
     ('sand_ji_s1', '陶碗摊的碗架', 6558, 296.0, 44, 34, '左', 7, ((0, 11, '石'), (10, 8, '砖'), (19, 13, '石'))),
     ('sand_ji_s1', '早饭的矮桌', 6220, 366.3, 40, 18, '左', 5, ((1, 10, '砖'),)),
     ('sand_ji_s1', '皮货的木箱', 6429, 326.3, 34, 26, '左', 6, ((-1, 17, '石'), (15, 8, '石'))),
     ('sand_yaopo', '窑里没搬完的瓦一', 1956, 300.9, 28, 24, '左', 10, ((0, 12, '瓦'), (10, 10, '瓦'), (2, 9, '底'))),
     ('sand_yaopo', '窑里没搬完的瓦二', 2146, 233.9, 28, 24, '左', 10, ((-1, 14, '石'), (12, 8, '瓦'))),
     ('sand_qu_s1', '干了的泥一', 953, -1555.8, 34, 30, '左', 6, ((-2, 22, '土'),)),
     ('sand_qu_s1', '干了的泥二', 990, -1562.2, 28, 24, '左', 9, ((-2, 20, '土'), (3, 8, '石'))),
     ('sand_qu_s2', '茶铺的水缸', 2338, -1577.4, 28, 38, '左', 9, ((1, 10, '石'), (10, 7, '石'), (3, 7, '底'))),
     ('sand_qu_s2', '泥筐一', 2981, -1593.9, 22, 24, '右', 9, ((0, 9, '石'), (8, 7, '砖')))]
色 = dict(石=(.50, .040, .040), 砖=(.44, .066, .052), 瓦=(.42, .064, .046), 土=(.43, .050, .044), 底=(.44, .026, .040))
def 地线(k, n, w, h, 落差, 低):
    q = 沉[k][n]; c = np.array(q['cut'], float); c = np.r_[c, np.full(max(0, w - len(c)), c[-1])][:w] + q['down']; x = np.arange(w); 顶 = c.max(); 活 = c < 顶 - .5; s = 落差 / (w - 1.) * (-1 if 低 == '左' else 1)
    if 活.sum() > 3: s = np.polyfit(x[活], c[活], 1)[0]
    e = np.nonzero(活)[0]; a = (e.min() if 低 == '左' else e.max()) if len(e) else w // 2; g = np.where((x < a) if 低 == '左' else (x > a), c[a] + s * (x - a), c); return g, q['down']
def 画(i, 行):
    k, n, L0, T0, w, h, 低, 差, 料 = 行; g, down = 地线(k, n, w, h, 差, 低); 高 = int(math.ceil(max(g.max() - h, 1))) + 7; B = Board(0, 0, w + 6, 高); X, Y = B.X, B.Y; gx = np.interp(X - 3, np.arange(w), g) - h + 2 + (np.where(X < 3, (3 - X) * .15, 0) if 低 == '左' else np.where(X > w + 2, (X - w - 2) * .15, 0)); sd = 8100 + 37 * i; r = np.random.default_rng(sd); u = X - 3 if 低 == '左' else w + 2 - X          # u：从低的那头往里；第 0、1 行藏在东西底下
    B.a[...] = 0; 暗 = {'sand_yaopo': .07, 'sand_qu_s1': .03, 'sand_qu_s2': .03}.get(k, 0.); al = np.zeros(X.shape, bool); o = np.zeros(X.shape + (3,)); 地 = gx + 1.2 + .8 * wave(X, 5, sd)
    # 先铺一把塞缝的土，边上散开
    里 = max(a + b for a, b, _ in 料) + 3; 坡 = np.interp(u, [-3, 1, 里 - 7, 里], [gx.max() * .85, 2.4, 1.6, gx.max()]) ; 土 = (Y > 坡 + .8 * wave(X, 4, sd + 1)) & (Y < 地) & (u > -3) & (u < 里) & (gx > 1.6); l, a_, b_ = 色['土']; o[土] = np.stack([l - 暗 - .05 - .03 * (Y > 地 - 2) + .035 * (Y < 坡 + 1.5) + .02 * (bn(X, Y, 4, 3, sd + 2) > .3), np.full(X.shape, a_), np.full(X.shape, b_)], -1)[土]; al |= 土
    for j, (a, b, t) in enumerate(sorted(料, key=lambda q: q[2] == '底', reverse=True)):
        c = a + b / 2; ht = float(np.interp(c, u[0] if 低 == '右' else u[0], gx[0])) if False else float(gx[0, int(np.clip(3 + c if 低 == '左' else w + 2 - c, 0, w + 5))]); 
        if ht < 1.8: continue
        if t == '底': 上, 下 = ht * .55, ht + 1.5
        elif any(q[2] == '底' and q[0] <= c <= q[0] + q[1] + 3 for q in 料): 上, 下 = .2, ht * .62
        else: 上, 下 = .2, ht + 1.2
        if t == '土': 上 = .6
        tl = r.uniform(-.06, .06); v = (u - c) / (b / 2); yy = Y - tl * (u - c); 圆 = np.abs(v) ** 5 + np.abs((yy - (上 + 下) / 2) / max((下 - 上) / 2, .8)) ** 4; q = (圆 < 1 + .22 * bn(X, Y, 3, 3, sd + 9 * j)) & (Y < 地 + .5)
        l, a_, b_ = 色[t]; l = l - 暗 + r.uniform(-.03, .03); 迎 = v * (1 if 低 == '左' else -1); ln = l + .055 * (yy < 上 + 1.4) - .045 * (yy > 下 - 1.4) - .035 * (迎 > .55) + .025 * (迎 < -.6) - .02 * (bn(X, Y, 5, 2.5, sd + 5 + j) > .35)
        if t == '瓦': ln = ln - .05 * (np.mod(np.floor(Y - tl * u), 3) == 2)
        o[q] = np.stack([ln, np.full(X.shape, a_), np.full(X.shape, b_)], -1)[q]; 圈 = al & ~q & (np.roll(q, 1, 0) | np.roll(q, 1, 1) | np.roll(q, -1, 1)); o[圈, 0] -= .05; al |= q
    涂(B, al, o, .16); B.a[..., 3] = np.where(al, 255, 0); im = Image.fromarray(B.a); im.save(OUT / f'{n}.png'); ys = al.any(1); return dict(id=n, block=k, pic=f'云/art/sand_town/垫石/{n}.png', at=[L0 - 3, round(T0) + h - 2], size=[w + 6, 高], over='这件东西前面，贴着它', sink=dict(down=0, cut=[int(min(h, max(0, math.ceil(v)))) for v in g]))
if __name__ == '__main__':
    OUT.mkdir(exist_ok=True); J = [画(i, q) for i, q in enumerate(表)]; (OUT / '垫石.json').write_text('[\n' + ',\n'.join(' ' + json.dumps(j, ensure_ascii=False) for j in J) + '\n]\n'); print(len(J), [(j['id'], j['at'], j['size']) for j in J])
