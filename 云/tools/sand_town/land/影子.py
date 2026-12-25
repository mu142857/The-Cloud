"""物件的影子，单独一层，不画进地面图。形状全由 ../定调一屏/定稿.py 的 cast() 算（只引用），这里只做三件事：
把我这张地的裂缝、泥块、车辙交给它打断影子的边；影子到平地的断口就停；把浓淡换成一层只有全透明和不透明的图。
房子和小东西挪了以后，重跑一遍就行，地面图不用动。"""
from 新土 import *; import 定稿 as DG
DX, DY = -1810, 181                                     # 定稿画布 → 本地坐标：x 加 DX，y 加 DY（脚底 224 对 405）
ZERO = lambda l, wl: dict(缝=np.zeros((l.h, l.w), bool), 块=np.zeros((l.h, l.w)), 辙=np.zeros((l.h, l.w), bool), 辙边=np.zeros((l.h, l.w), bool))
def lend(B, ox, oy):                                    # 我这张地的起伏，搬到定稿的画布上。(ox, oy)：画布左上角的本地坐标
    def rel(l, wl):
        o = ZERO(l, wl); x, y = int(B.x0 - ox), int(B.y0 - oy); a, b, c, d = max(x, 0), max(y, 0), min(x + B.w, l.w), min(y + B.h, l.h)
        for k in o: o[k][b:d, a:c] = B.rel[k][b - y:d - y, a - x:c - x]
        return o
    return rel
def back(B, S, ox, oy):                                 # 定稿画布上的浓淡，搬回我的板子
    o = np.zeros((B.h, B.w)); x, y = int(ox - B.x0), int(oy - B.y0); a, b, c, d = max(x, 0), max(y, 0), min(x + S.shape[1], B.w), min(y + S.shape[0], B.h); o[b:d, a:c] = S[b - y:d - y, a - x:c - x]; return o
def west(B):                                            # 飞船、枯树、装车台、车马店、石柱：位置和斜度就用定稿 near() 里那张表
    keep, DG.relief = DG.relief, lend(B, DX - 480, DY); DG.near(who=False); DG.relief = keep; return back(B, DG.near.S, DX - 480, DY)
def octo_west(B, px, foot, cx):                         # 章鱼的影子只在拼图里看：游戏里它会走，不能画在图上
    l = DG.Lay(0); wl = surf(np.arange(480) + cx + 0.) - (foot - 224); l.paste(DG.OCT(), px - cx - 48, 164); keep, DG.relief = DG.relief, lend(B, cx, foot - 224); S = DG.cast(l, l.a[..., 3] > 0, wl, px - cx); DG.relief = keep; return back(B, S, cx, foot - 224)
def layer(B, S, deep=None):                                        # 平地上的影子：影子里泥块和裂缝还看得见，算法和 定稿.ground() 一样
    m = B.pm & (S > .03); q = B.q; far = 0 if deep is None else deep;      # deep：离脚多远，0～1。贴着脚最暗，往外慢慢透出地的颜色
    s = .135 + .10 * B.n + (B.hot - .24) * .1 - .13 * B.rel['缝'] + .11 * B.rel['块'] - .04 * B.rel['辙'] + .08 * B.rel['辙边'] + (0 if deep is None else -.035 + .30 * far + .20 * B.n * (.3 + far)); v = q * (1 - S) + np.minimum(q, s) * S; o = np.zeros_like(B.a); g = m & B.flat
    c = np.asarray(G)[clean(tone(np.clip(v, 0, .965), len(G)), 2, g)]; st = g & (np.abs(B.a[..., :3].astype(int) - B.bare[..., :3]).sum(-1) > 0); o[g, :3] = c[g]; o[g, 3] = 255; q_ = dim(B, S, .62); k = m & (st | ~B.flat); o[k] = q_[k]; return o      # 石子、露出来的船头：原来的颜色压暗
GL = KG.rgb2lab(np.asarray(G, np.uint8)[None])[0]; _t = np.linspace(0, 1, 64); GF = np.stack([np.interp(_t, np.linspace(0, 1, len(G)), GL[:, c]) for c in range(3)], 1)
def dim(B, S, k=.88):                                   # 别的地方（街沿、洞地）：顺着地面那条色阶往深处走，不混灰
    m = (S > .08) & (B.a[..., 3] > 0); o = np.zeros_like(B.a); lab = KG.rgb2lab(B.a[m][:, :3]); a = np.round(S[m] * 5) / 5 * k; L = lab[:, 0] * (1 - a) + .19 * a; w = np.interp(L, GF[:, 0], np.arange(64)).round().astype(int); q = GF[w]; own = lab * (L / np.maximum(lab[:, 0], .01))[:, None]; t = np.clip(a * 1.6, 0, 1)[:, None]; o[m, :3] = KG.lab2rgb(own * (1 - t) + q * t); o[m, 3] = 255; return o
def puddle(B, x, y, r, h=3.4, a=1., lean=0.):           # 街上脚下一片扁影：底下就是崖，铺不出长影
    X, Y = B.X, B.Y; return a * ((((X - x - lean * (Y - y)) / (r + 3 * bn(X, Y, 9, 1.6, 301))) ** 2 + ((Y - y - .5) / h) ** 2 < 1) & (Y >= y))
def street(B):
    S = np.zeros((B.h, B.w)); sun = 200 + DG.SX2
    for p in DG.J.WK['props']:
        if p['id'] in ('洗衣盆', '银行门口的花缸'): im = DG.J.prop(p['id']); x = p['at'][0] + im.width / 2; S = np.maximum(S, puddle(B, x + np.sign(x - sun) * 2, 180, im.width / 2 + 2, 4.2, 1., np.sign(x - sun) * 1.2))
    for x0, x1 in ((246, 395), (486, 591)):             # 两栋房子：墙脚前一条，两头往外斜，太阳从房子中间的空当照出来
        X, Y = B.X, B.Y; d = Y - 180; S = np.maximum(S, .62 * ((d >= 1) & (d < 4 + 1.2 * wave(X, 13, 302)) & (X > x0 + (x0 - sun) / 60 * d) & (X < x1 + (x1 - sun) / 60 * d)))
    return S
def cave(B, K, SL):                                     # 洞里：光从左上来，影子都往右，短。只有光照得到的那一片才有
    X, Y = B.X, B.Y; S = np.zeros((B.h, B.w)); F = K['F']
    for x, r, a in ((3158, 21, .9), (3132, 4, .7), (3237, 7, .5)): S = np.maximum(S, puddle(B, x + 4, int(F[0, x - B.x0]), r, 4, a, 1.2))
    return S * (Y >= F)
def octo_cave(B, K, px, foot, cx, cy):                  # 光很陡，影子比外头短一半，往右斜
    l = DG.Lay(0); wl = K['F'][0][int(cx - B.x0):][:480] - cy; l.paste(DG.OCT(), px - cx - 48, foot - cy - 60); keep, DG.relief = DG.relief, ZERO; S = DG.cast(l, l.a[..., 3] > 0, wl, px - cx, 1.3, 4.6); DG.relief = keep; return back(B, S, cx, cy) * (B.Y >= K['F'])
def save(p, a): assert set(np.unique(a[..., 3])) <= {0, 255}; Image.fromarray(a).save(p)
