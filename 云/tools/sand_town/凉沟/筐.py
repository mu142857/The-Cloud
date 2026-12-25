"""菜筐的几张：满筐缺口改浅的、章鱼坐的空筐（后壁一张、前沿一张，章鱼夹中间）、往码头歪的、倒在板上的菜。中线 2650，照 凉沟.json。"""
from 件 import *; import 丁九 as J; import 定稿 as D
O = ROOT / 'art/sand_town/凉沟/筐'; CX, BOT = 2650, 2266; WD = J.WD
def 编(q, K, m, y0, c=3):
    X, Y = K.XX, K.YY; a = np.arcsin(np.clip((X - CX) / 24, -1, 1)) * 9.5 + 60; col = np.floor(a / 1.35).astype(int); row = np.floor((Y - y0) / 2 + 100).astype(int); u = (row + col) % 2; q.put(m, WD[c]); q.put(m & (u == 1), WD[c - 1]); q.put(m & (u == 0) & ((Y - y0) % 2 < 1), WD[c + 1]); q.put(m & (row % 6 == 0), WD[c - 1])
def 形(K, y0, deep):
    """y0 筐口，deep 朝码头那边低下去几格。"""
    X, Y = K.XX, K.YY; t = np.clip((Y - y0) / (BOT - y0), 0, 1); w = 22 - 3.6 * t**1.6; u = np.clip((CX - 3 - X) / 14, 0, 1); lip = y0 + deep * u * u * (3 - 2 * u); return lip, w
def 空筐(y0=2242, deep=5):
    K = 布(CX - 40, 2170, 80, 104); X, Y = K.XX, K.YY; lip, w = 形(K, y0, deep); b = K.Q('后'); z = ((X - CX) / 22.5)**2 + ((Y - y0 - deep * .5) / 5.2)**2 < 1; z |= (np.abs(X - CX) < 21) & (Y >= y0 + deep * .5) & (Y < y0 + 12); z &= Y >= lip - 5 * np.sqrt(np.clip(1 - ((X - CX) / 22.5)**2, 0, 1)); b.put(z, WD[1]); b.put(z & ((np.floor((X - CX) / 2.4) + np.floor(Y / 2)) % 2 > 0), WD[0]); e = z & ~shift(z, 0, 1, False); b.put(e, WD[5]); b.put(shift(e, 0, 1, False) & z, WD[3])
    f = K.Q('前'); m = (Y >= lip) & (Y < BOT) & (np.abs(X - CX) < w) & ~((Y > BOT - 2) & (np.abs(X - CX) > w - 3)); 编(f, K, m, y0); f.put(m & ~shift(m, -1, 0, False) & (X > CX), WD[6]); f.put(m & ~shift(m, 1, 0, False) & (X < CX), WD[5]); r = (Y >= lip - 1.5) & (Y < lip + 2) & (np.abs(X - CX) < 23.5); f.put(r, WD[4]); f.put(r & (Y < lip - .5), WD[6]); f.put(r & (Y >= lip + 1), WD[1])
    绳_ = lch(.46, .062, 52)
    for x in (CX - 21, CX + 21): b.put(K.line([(x, y0 + (deep if x < CX else 0) - 2), (CX, 2200)]), 绳_)
    b.put(K.line([(CX, 2170), (CX, 2200)]), 绳_); d = np.hypot(X - CX, Y - 2200); b.put((d < 3) & (d > 1.4), WD[5]); return K, b, f
def 坐(K, b, f):
    """拼一张看：章鱼坐进去，露出头和眼睛，两条触手搭在筐沿上。触手用章鱼自己的颜色画，进游戏由动画那边出。"""
    a = D.octo_lit(1); im = np.zeros(b.a.shape, np.uint8); im[:] = b.a; x, y = CX - 46 - K.x0, 2255 - 60 - K.y0
    for j in range(a.shape[0]):
        for i in range(a.shape[1]):
            if a[j, i, 3] > 127 and 0 <= y + j < K.CH and 0 <= x + i < K.CW and y + j + K.y0 < 2252 and abs(x + i + K.x0 - CX) < 20: im[y + j, x + i] = a[j, i]
    m = f.a[..., 3] > 0; im[m] = f.a[m]; q = K.Q('手'); C = [lch(*c) for c in ((.38, .13, 30), (.50, .16, 34), (.60, .16, 40), (.88, .08, 70))]
    for x0, s, n in ((CX - 13, -1, 9), (CX + 12, 1, 12)):
        y0 = 2245 if s < 0 else 2241; p = [(x0 - s * 4, y0 + 3), (x0 - s, y0 - 2), (x0 + s * 3, y0 - 2), (x0 + s * 5, y0 + 2), (x0 + s * 5, y0 + n * .7), (x0 + s * 3, y0 + n)]; w = K.line(p, 4); q.put(w, C[1]); q.put(w & ~shift(w, 0, -1, False), C[0]); q.put(w & ~shift(w, -s, 0, False), C[2]); q.put(w & ~shift(w, 0, 1, False), C[3])
    m = q.a[..., 3] > 0; im[m] = q.a[m]; return im
def 歪(im, deg):
    """最近邻转：以吊绳的环为轴，往码头那边（左）歪。"""
    return np.array(Image.fromarray(im).rotate(deg, 0, center=(40, 30)))
def 倒菜():
    K = 布(2570, 2240, 44, 26); q = K.Q(''); y = K.Ye(5); r = y.r; X, Y = K.XX, K.YY; [y.leaf(2590 + a, 2260 - 5 * r.rand() * (1 - (a / 12)**2), r.uniform(3.4, 5.6), r.uniform(1.2, 5), r.choice([0, 1, 2]), LONG if i % 2 else IVY, r.uniform(-.05, .05)) for i, a in enumerate(r.uniform(-11, 11, 24))]; y.out(q, np.full_like(X, .6), sun=2650, rim=.18, hi=.86)
    for x, yy, z, c in ((2582, 2259, 4.4, 0), (2598, 2259, 4, 0), (2591, 2256, 4.6, 1), (2604, 2261, 2.6, 0)): C_ = (((.36, .13, 32), (.50, .15, 38), (.78, .11, 60)), ((.60, .11, 78), (.74, .11, 84), (.93, .07, 94)))[c]; d = np.hypot(X - x, Y - yy); q.put(d < z, lch(*C_[0])); q.put((d < z) & (Y < yy), lch(*C_[1])); q.put((d < z) & (d > z - 1.3) & (Y < yy - 1), lch(*C_[2]))
    q.a[Y > 2262] = 0; return q.a
if __name__ == '__main__':
    O.mkdir(parents=True, exist_ok=True); K, b, f = 空筐(); s = 坐(K, b, f); al = b.a.copy(); m = f.a[..., 3] > 0; al[m] = f.a[m]; Q_ = dict(空筐_后壁=b.a, 空筐_前沿=f.a, 空筐=al, 空筐_歪=歪(al, 13), 倒出的菜=倒菜()); [Image.fromarray(v).save(O / f'{k}.png') for k, v in Q_.items()]
    bg = np.zeros((104, 80 * 4 + 44, 3), np.uint8) + np.array(lch(.80, .06, 66), np.uint8)
    for i, v in enumerate((al, s, 歪(s, 13), 歪(al, 13))): m = v[..., 3] > 0; bg[:, i * 80:i * 80 + 80][m] = v[m][:, :3]
    v = Q_['倒出的菜']; m = v[..., 3] > 0; bg[70:96, 320:364][m] = v[m][:, :3]; save(bg, O / '看_4倍.png', 4)
