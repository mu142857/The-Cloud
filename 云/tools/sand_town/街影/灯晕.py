"""不挪地方的灯和井光，照着岩壁的真图算它落成什么样（算法在 光落下.py）：矿道三盏油灯的圆晕和会闪的那三条，x1 水井落下来的那道光。
油灯总光量和原来相等，颜色还是原来的，只换形状；井光那根柱子的边和亮度不动，只加岩层的深浅和石台上一摊。出到 云/art/sand_town/光落下/：光柱_yaopo.png、光柱_x1.png（换 逆光/ 里同名那两张 光柱.png）、火/矿道油灯1～3_光.png（大小位置格数不变）。
从 光落下/原样/ 里的老图算起，重跑几遍都一样。在 云/planets 下：python3 -B ../tools/sand_town/街影/灯晕.py [灯笼 临时夹 | 灶火 临时夹]"""
import sys; from pathlib import Path; 这 = Path(__file__).resolve().parent; sys.path[:0] = [str(这), str(这.parent / '会动')]
from 底 import *; import 光落下 as 光; import shutil
出 = R / '云/art/sand_town/光落下'; 源 = R / '云/art/sand_town/逆光'; 图 = {'yaopo': (源 / '陶瓦镇/sand_yaopo/光柱.png', (1440, -270)), 'x1': (源 / '暗渠/sand_qu_x1/光柱.png', (640, -1400))}
灯 = ((1671, 538), (2361, 584), (2716, 598)); 井 = (1024, -1290, 96, 178)      # 井：x 从、y 从、宽、到台沿多高
def 原(p, 名):
    q = 出 / '原样' / 名; q.parent.mkdir(parents=True, exist_ok=True)
    if not q.exists(): shutil.copy(p, q)
    return np.array(Image.open(q).convert('RGBA'))
def 实(x, y, w, h):
    a = 取(x, y, w, h).astype(float); return a[..., :3] / 255 * (a[..., 3:] / 255), a[..., 3] > 0
def 配平(新, 老, 顶=1.25):
    """总光量和原来一样；最亮的不超过原来最亮的 顶 倍"""
    m = 光.亮(老).max() * 顶; k = 1.
    for _ in range(12): z = np.minimum(光.亮(新) * k, m); k *= 光.亮(老).sum() / max(z.sum(), 1e-6)
    L = 光.亮(新) * k; return 新 * k * np.minimum(1, m / np.maximum(L, 1e-6))[..., None]
def 圆晕(x, y, 远=64):
    """这盏灯的新形状（配平过），和它那一框"""
    b = (x - 70, y - 60, 140, 116); c, 有 = 实(*b); A = 原(图['yaopo'][0], '光柱_yaopo.png'); u, v = b[0] - 图['yaopo'][1][0], b[1] - 图['yaopo'][1][1]; g = A[v:v + b[3], u:u + b[2]].astype(float); 老 = g[..., :3] / 255 * (g[..., 3:] > 0)
    心 = 老 * np.clip(1.35 - np.hypot(*(np.mgrid[:b[3], :b[2]][::-1] - np.array([70, 60])[:, None, None])) / 17, 0, .8)[..., None]      # 灯跟前那一小团金黄留着
    新 = 光.点灯(c, 老, (70, 60), 远=远, 色=(1., .60, .24), 心=1, 地=34, 角=b[:2]) * 有[..., None]; 亮和 = lambda q: 光.亮(q).sum(); 新 = 配平(新, 老 * (1 - 亮和(心) / 亮和(老)), 1.15); return np.maximum(新, 心 + 新 * .35), 老, b
def 写进(A, 新, 老, u, v, 透):
    z = A[v:v + 新.shape[0], u:u + 新.shape[1]]; 碰 = (光.亮(新) > .008) | (光.亮(老) > 0); q = np.minimum(np.round(np.clip(新, 0, 1) * 255 / 4) * 4, 255); z[碰, :3] = q[碰]; z[碰, 3] = 透; z[碰 & (q.max(-1) < 3)] = 0
def 井光(A):
    """原来那根柱子，边和亮度都不动，只加两样：里头跟着岩层一条条有深浅（每一段的平均还是原来的），到石台面上落一摊，石头一块块的顶面亮"""
    x, y, w, h = 井; X0, Y0 = 图['x1'][1]; g = A[y - Y0:y - Y0 + h, x - X0:x - X0 + w].astype(float); 老 = g[..., :3] / 255 * (g[..., 3:] > 0); c, 有 = 实(x, y, w, h); L = 光.亮(c); Y, X = np.mgrid[:h, :w]; 台 = 169; 心 = 46.5
    柱 = (光.亮(老) > .004) & (np.abs(X - 心) < 26) & (Y < 台)
    横 = lambda q, n: np.stack([np.roll(q, k, 0) for k in range(-n, n + 1)]).mean(0); 细 = np.stack([np.roll(L, k, 1) for k in range(-2, 3)]).mean(0); 层 = 细 - 横(细, 9)      # 比上下九格亮多少：岩层一条条的
    m = np.clip(1 + 13. * 层 + .26 * 光.折(c, 0., -1.), .62, 1.5)
    for k in range(h):      # 每一段柱子的平均不变
        z = 柱[max(0, k - 9):k + 10]
        if z.any(): m[k] = np.where(柱[k], m[k], 1)
    W_ = 光.亮(老) * 柱; 平 = 横((W_ * m).sum(1, keepdims=True), 9) / np.maximum(横(W_.sum(1, keepdims=True), 9), 1e-6); 尘 = 光.亮(老) > .5; m = np.where(柱 & ~尘, m / np.maximum(平, .5), 1)      # 飘着的灰尘不动
    新 = 老 * m[..., None]
    面 = np.clip(1 + 1.1 * 光.折(c, 0., -1.), .2, 2.2); q = np.abs(X - 心) / 22; v = (Y - 台) / np.maximum(7 * np.sqrt(np.clip(1 - q * q, 0, 1)), .01); 摊 = np.where((q < 1) & (v >= 0) & (v < 1), (1 - .7 * v) * (1 - q ** 2), 0); 摊 = np.ceil(摊 * 5) / 5 * (.03 + .42 * L * 面)
    色 = 老[柱].mean(0); 色 = 色 / 色.max(); return np.where((Y >= 台)[..., None], np.maximum(老, (摊[..., None] * 色 * 有[..., None])), 新), 老
def 主():
    (出 / '火').mkdir(parents=True, exist_ok=True); A = 原(图['yaopo'][0], '光柱_yaopo.png').copy(); X0, Y0 = 图['yaopo'][1]
    J = json.loads((G / 'data/maps/sand_jing.json').read_text())['wide']
    for i, (x, y) in enumerate(灯):
        新, 老, b = 圆晕(x, y); 透 = np.bincount(A[y - Y0 - 20:y - Y0 + 20, x - X0 - 20:x - X0 + 20, 3].ravel()).argmax(); 写进(A, 新, 老, b[0] - X0, b[1] - Y0, 透); print('油灯', i + 1, '光量 老/新', round(光.亮(老).sum(), 1), round(光.亮(新).sum(), 1), '透', 透)
        n = f'矿道油灯{i + 1}_光.png'; w = next(q for q in J if q['pic'].endswith('/' + n)); F = 原(G / 'art/jing/新/火' / n, n); W_ = w['size'][0]; N = w['cells']; o = np.zeros_like(F); dx, dy = w['at'][0] - b[0], w['at'][1] - b[1]
        形 = np.zeros((w['size'][1], W_, 3)); ys, xs = np.mgrid[:w['size'][1], :W_]; 在 = (ys + dy >= 0) & (ys + dy < b[3]) & (xs + dx >= 0) & (xs + dx < b[2]); 形[在] = 新[(ys + dy)[在], (xs + dx)[在]]
        for k in range(N):
            f = F[:, k * W_:(k + 1) * W_].astype(float) / 255 * (F[:, k * W_:(k + 1) * W_, 3:] > 0); f = f[..., :3]; m = 光.亮(f).sum(); q = 形 * (m / max(光.亮(形).sum(), 1e-6)); q = np.round(q * 255 / 4) * 4; o[:, k * W_:(k + 1) * W_, :3] = np.clip(q, 0, 255); o[:, k * W_:(k + 1) * W_, 3] = (q.max(-1) > 0) * 255
        Image.fromarray(o).save(出 / '火' / n, optimize=True)
    Image.fromarray(A).save(出 / '光柱_yaopo.png', optimize=True)
    A = 原(图['x1'][0], '光柱_x1.png').copy(); X0, Y0 = 图['x1'][1]; x, y, w, h = 井; 新, 老 = 井光(A); 写进(A, 新, 老, x - X0, y - Y0, 255); print('井光', round(光.亮(老).sum(), 1), round(光.亮(新).sum(), 1))
    Image.fromarray(A).save(出 / '光柱_x1.png', optimize=True)
def 近处(x, y, w, h, 不要=()):
    """这一框里哪些格子是近处的实东西：路和崖、房子、跨块大图里画在街上那一层的"""
    m = 取(x, y, w, h, ('lower', 'main'))[..., 3] > 0; J = json.loads((G / 'data/maps/sand_jing.json').read_text())['wide']
    def 盖(im, ax, ay):
        a = np.zeros((h, w), bool); q = np.array(im.convert('RGBA'))[..., 3] > 128; x0, y0 = max(ax - x, 0), max(ay - y, 0); s = q[max(y - ay, 0):max(y - ay, 0) + h - y0, max(x - ax, 0):max(x - ax, 0) + w - x0] if ax < x + w and ay < y + h else q[:0, :0]; a[y0:y0 + s.shape[0], x0:x0 + s.shape[1]] = s; return a
    for b in 块:
        if b.startswith('sand_lg'): continue
        for q in fresh.walk(b, True).get('houses', []):
            for n in ('屋身', '前墙', '外墙'):
                f = G / f"art/newlook/areas/{b}/houses/{q['id']}/{n}.png"
                if f.exists(): m |= 盖(Image.open(f), 块[b][0] + q['at'][0], 块[b][1] + q['at'][1])
    for q in J:
        f = G / q['pic'].replace('res://planets/', '')
        if q.get('over', [''])[0] == 'main' and 1 < q['over'][1] < 8 and not q.get('add') and not q.get('cells') and not q.get('hang') and 'when' not in q and f.exists() and not any(n in q['pic'] for n in 不要) and q['at'][0] < x + w and q['at'][1] < y + h and q['at'][0] + q['size'][0] > x and q['at'][1] + q['size'][1] > y: m |= 盖(Image.open(f), *q['at']); print('  近处', q['pic'][-24:], q['over'])
    return m
def 灯笼棚(夹):
    """灯笼棚七只灯笼点着以后，光落在棚架、底下的罐子、墙和路面上。灯笼一晃，光跟着挪。24 格一圈（2.4 秒，和灯笼晃的快慢一样），叠亮，傍晚才有"""
    import importlib; H = importlib.import_module('换段'); J = json.loads((G / 'data/maps/sand_jing.json').read_text())['wide']; w = next(q for q in J if q['pic'].endswith('摊_灯笼_点着_动.png')); X0, Y0 = 8682, 178; W, HH = 170, 122
    p = Path(夹) / '灯笼棚底.png'
    if not p.exists(): Image.fromarray(H.一格(H.开(8540, 60), 8540, 60, 'evening', 'evening', 1, True, 8560)).save(p)
    屏 = np.array(Image.open(p).convert('RGB')).astype(float) / 255; c = 屏[Y0 - 60:Y0 - 60 + HH, X0 - 8540:X0 - 8540 + W]; L = 光.亮(c); F = []
    点 = [(w['at'][0] + b['at'][0] + b['cell'][2] / 2 - X0, w['at'][1] + b['at'][1] + b['cell'][3] * .68 - Y0, b['cell'][2] * b['cell'][3], b['most'], b['late']) for b in w['hang']['bits']]; 天 = 近处(X0, Y0, W, HH)
    for x0, y0, x1, y1, 挑 in ((8706, 184, 8828, 189, 0), (8722, 269, 8759, 296, 0), (8787, 180, 8803, 296, 1)): z = np.s_[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]; 天[z] |= (c[z][..., 1] > c[z][..., 2] * 1.32) | (not 挑)      # 横梁、箱子、梯子（梯子只要木头那几格）
    for b in w['hang']['bits']: x0, y0 = w['at'][0] + b['at'][0] - X0 - 2, w['at'][1] + b['at'][1] - Y0; z = np.s_[y0 + 4:y0 + b['cell'][3] + 1, x0:x0 + b['cell'][2] + 4]; 天[z] &= L[z] < .5      # 灯笼自己不再加
    天 = 天.astype(float)
    Y, X = np.mgrid[:HH, :W]
    for n in range(24):
        o = np.zeros((HH, W))
        for i, (x, y, 大, 幅, 晚) in enumerate(点):
            x = x + 幅 * np.sin(2 * np.pi * (n / 24 - 晚)); vx, vy = x - X, y - Y; r = np.hypot(vx, vy); m = np.maximum(r, 1); 远 = 34 + 大 ** .5 * 1.5; k = np.clip(1 - r / 远 + (光.起伏(X, Y, 9., 4.) - .5) * .25, 0, 1) ** 1.4 * (大 / 620) ** .45 * (1 + .05 * np.sin(2 * np.pi * (n / 24 * 3 + i * .37)))
            面 = np.clip(1 + 1.1 * 光.折(c, vx / m, vy / m), .1, 2.2); o += k * ((L * 1.1 * 面 + .02) + 光.沿(c, vx / m, vy / m) * .24)
        o = np.floor(np.clip(o * 天, 0, .42) * 24 + .5) / 24; q = np.round(o[..., None] * np.array([1., .62, .26]) * 255 / 4) * 4; F.append(np.dstack([q, (q.max(-1) > 0) * 255]).astype(np.uint8))
    e = 存('摊_灯笼_落光', F, (X0, Y0), 出 / '灯笼棚', over=['main', 6], look='new', add=True, keep=True, when=['evening'], sway=list(range(24)), start=0); (出 / '灯笼棚/落光.json').write_text(json.dumps(e, ensure_ascii=False)); print(e['at'], e['size'], e['cells'])
    a = np.zeros_like(屏); f = np.array(F[0]).astype(float) / 255; a[Y0 - 60:Y0 - 60 + HH, X0 - 8540:X0 - 8540 + W] = f[..., :3]; z = lambda q: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)); b = (130, 110, 330, 235); I = Image.new('RGB', (1204, 375)); I.paste(z(屏).crop(b).resize((600, 375), 0), (0, 0)); I.paste(z(屏 + a).crop(b).resize((600, 375), 0), (604, 0)); I.save(Path(夹) / 'z.png'); Image.fromarray((天 * 255).astype(np.uint8)).resize((W * 3, HH * 3), 0).save(Path(夹) / '天.png')
灶们 = (('早饭火_光', (52, 50), 46, 9, 1.2), ('灶_崖里1_光', (27, 36), 34, 5, .9), ('灶_崖里2_光', (28, 34), 34, 5, .9), ('灶_瓦匠家_光', (26, 28), 30, 6, 1.2))      # 名字、火在图里哪一格、照多远、火跟前留多大一团、背光的黑洞里接多少
def 灶火(夹):
    """早上四处灶火照在墙、柱子、缸、窝壁上的光。早上的真图上算，每一格的总光量跟着原来那一格，大小位置格数不变。出 云/art/sand_town/光落下/早上/"""
    import importlib; H = importlib.import_module('换段'); 件 = {q['图']: q for q in json.loads((G / 'art/newlook/morning/件.json').read_text())}; CX, CY = 1170, 140; p = Path(夹) / '灶底_无.png'
    if not p.exists():
        a = 'q in json.loads((S / n / "件.json").read_text())'; 源 = H.开(CX, CY); assert 源.count(a) == 1; Image.fromarray(H.一格(源.replace(a, a + f' if q["图"] not in {tuple(q[0] for q in 灶们[:3])}'), CX, CY, 'morning', 'morning', 0, True, 1420)).save(p)
    屏 = np.array(Image.open(p).convert('RGB')).astype(float) / 255; (出 / '早上').mkdir(exist_ok=True)
    for 名, (fx, fy), 远, 心, 黑 in 灶们:
        F = 原(G / f'art/newlook/morning/{名}.png', 名 + '.png'); N = 件[名]['格']; W = F.shape[1] // N; HH = F.shape[0]; x, y = 件[名]['在']; c = np.zeros((HH, W, 3)); z = 屏[y - CY:y - CY + HH, x - CX:x - CX + W]; 屋 = 名 == '灶_瓦匠家_光'
        if 屋: a = np.array(Image.open(G / 'art/newlook/areas/sand_huaishu/houses/yan/室内.png').convert('RGBA')).astype(float) / 255; z = (a[..., :3] * a[..., 3:])[y - 196:y - 196 + HH, x - 886:x - 886 + W]; 有 = a[y - 196:y - 196 + HH, x - 886:x - 886 + W, 3] > 0      # 屋里那只：底是室内那张，左上角 (886, 196)
        c[:z.shape[0], :z.shape[1]] = z; L = 光.亮(c); Y, X = np.mgrid[:HH, :W]
        f = F.reshape(HH, N, W, 4).astype(float) / 255; f = f[..., :3] * (f[..., 3:] > 0); 老 = f.mean(1); vx, vy = fx - X, fy - Y; r = np.hypot(vx, vy); m = np.maximum(r, 1); 面 = np.clip(1 + 1.25 * 光.折(c, vx / m, vy / m), .08, 2.3)
        k = np.clip(1 - r / 远 + (光.起伏(X + x, Y + y, 8., 4.) - .5) * .22, 0, 1) ** 1.25; 火苗 = L > .62      # 火苗、晒亮的边自己不再加
        o = k * (L * 1.5 * 面 + .06 * 黑 * (L < .12) + .02) + k * 光.沿(c, vx / m, vy / m) * .30; o = np.where(火苗, o * .3, o); 近 = 老 * np.clip(1.6 - r / 心, 0, .8)[..., None]; 色 = np.array([1., .47, .145])
        亮和 = lambda q: 光.亮(q).sum(); 形 = 配平(o[..., None] * 色, 老 * max(.86 - 亮和(近) / 亮和(老), .2), .62) ; 形 = np.maximum(形, 近 + 形 * .3)
        if 黑 < 1:      # 崖里的窝：窝壁是黑的，乘不出光。用原来窝里那片暖光，贴着火的那边和火顶上亮，往里一档档暗，壁上有深浅
            r2 = np.hypot(vx * .85, np.where(vy > 0, vy * .8, vy * 1.3)); v = np.clip(1.32 - r2 / 19 + (光.起伏(X + x, Y + y, 5., 3.) - .5) * .5, .22, 1.12); v = np.floor(v * 6 + .5) / 6; 窝 = (L < .17) & (光.亮(老) > .07); 形 = np.where(窝[..., None], 老 * v[..., None], 形)
        O = np.zeros_like(F)
        if 屋: 形[:有.shape[0], :有.shape[1]] *= 有[..., None]; 形[有.shape[0]:] = 0; 形[:, 有.shape[1]:] = 0      # 不往屋外漏
        for n in range(N):
            g = 形 * (亮和(f[:, n]) / 亮和(老)); q = np.minimum(np.round(np.floor(g * 40 + .5) / 40 * 255), 255); O[:, n * W:(n + 1) * W, :3] = q; O[:, n * W:(n + 1) * W, 3] = 255
        Image.fromarray(O).save(出 / '早上' / (名 + '.png'), optimize=True); print(名, '光量 老/新', round(亮和(老), 1), round(亮和(形), 1), '最亮', round(光.亮(老).max(), 2), round(光.亮(形).max(), 2))
if __name__ == '__main__': 灯笼棚(sys.argv[2]) if '灯笼' in sys.argv else 灶火(sys.argv[2]) if '灶火' in sys.argv else 主()
