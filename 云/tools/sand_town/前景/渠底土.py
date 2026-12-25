"""暗渠下层屏底的土（2026-12-25 前景第 5 轮，主会话：「一大块平红，只有几个方块印」）。
盖在 sand-land 的 main.png 上面的单独一层：水面下沿往下、矿道地面石沿往下，各六七十格。它的图一格不动。
  python3 -B 渠底土.py      → art/sand_town/前景/重画/渠底土_x1～x4.png、渠底土.json（照 sand_jing.json 里 wide 的写法，可以直接加进去）
上沿从游戏里的 main.png 和水的位置量出来，main 的上沿改了要重跑。坐标：x = 四块连起来 0～4800，y = 块里的 0～560。"""
import json; from scipy.ndimage import label, median_filter, gaussian_filter1d; from 重画 import *; from 重画 import _b
GAME = CLOUD.parent / 'cloud_steam'; W, H = 4800, 560; OX, OY = 640, -1400
渠换 = {**木褐, id(土): ramp9([(.150, .036, 20), (.185, .046, 21), (.222, .054, 23), (.262, .060, 26), (.312, .064, 31)]), id(砖): ramp9([(.150, .040, 19), (.190, .052, 20), (.230, .062, 22), (.274, .070, 25), (.325, .074, 30)]),
        id(石): ramp9([(.165, .036, 26), (.210, .044, 29), (.258, .051, 32), (.310, .056, 36), (.365, .058, 41)]), id(陶): ramp9([(.170, .044, 20), (.220, .062, 25), (.275, .078, 29), (.330, .086, 34), (.385, .088, 40)])}
def 量():
    """每一列从哪儿开始是土、往下盖到哪儿：水底一条，最底下的地面一条（没有下层的地方两条是同一条）。盖到镜头最低能照到的地方。"""
    图 = np.hstack([np.array(Image.open(GAME / f'art/newlook/areas/sand_qu_x{k}/main.png').convert('RGBA')) for k in (1, 2, 3, 4)]); A = 图[..., 3] > 0; 水 = np.zeros((H, W), bool)
    for w in json.loads((GAME / 'data/maps/sand_jing.json').read_text())['wide']:
        if '/渠/水_x' not in w.get('pic', ''): continue
        a = np.array(Image.open(GAME / w['pic'][6:]).convert('RGBA'))[..., 3] > 0; x, y, (n, h) = w['at'][0] - OX, w['at'][1] - OY, w['size']; 水[y:y + h, x:x + n] |= a[:h, :n]
    底 = np.where(A[-1], H - np.argmax(~A[::-1], 0), H).astype(int); 沾水 = 水[np.clip(底[None] + np.arange(-6, 5)[:, None], 0, H - 1), np.arange(W)].any(0)
    低 = np.array([底[max(0, x - 250):x + 251].max() for x in range(W)]) + 78; 上 = np.full(W, 9999.); 到 = np.zeros(W)
    for x in np.flatnonzero(水.any(0)):
        c = np.flatnonzero(水[:, x])[-1]; q = np.flatnonzero(A[c - 4:, x])
        if len(q): t = c - 4 + q[0]; e = np.flatnonzero(~A[t:, x]); 上[x], 到[x] = t, (t + e[0] - 13 if len(e) else 低[x])
    # 地面那条：台阶一级一级的，取每一小段最低的，土从台阶石底下开始，不跟着锯齿走
    地 = np.array([底[max(0, x - 9):x + 10].max() for x in range(W)]).astype(float); 地 = np.where(地 - 底 > 34, 底, 地); 地 = np.convolve(np.pad(地, 6, 'edge'), np.ones(13) / 13, 'same')[6:-6] + 11; 地 = np.maximum(地, 底 + 9); 顶棚 = 到 < 低 - 1; 沾水 = 沾水 & (上 < H)
    合 = np.where(沾水, 上, 地); 合 = np.where(np.abs(median_filter(合, 41) - 合) < 60, np.maximum(median_filter(合, 41), np.where(沾水, 上, 底 + 9)), 合); R = [(np.where(顶棚, 上, 9999.), 到, 0), (合, 低, 1)]      # 石头护脚底下水和地面来回切换的几列，抹成一条
    # 埋着的贝壳、石头、水车：土用的颜色就那几十种，别的颜色就是它们，照样露着
    C = 图[..., 0].astype(int) << 16 | 图[..., 1].astype(int) << 8 | 图[..., 2]; 土色 = np.concatenate([C[y0:y1, x0:x1][A[y0:y1, x0:x1]] for x0, y0, x1, y1 in ((100, 350, 900, 560), (1270, 436, 1372, 500), (1512, 440, 1556, 500), (2000, 420, 2900, 560), (3700, 300, 4700, 560))]); v, n = np.unique(土色, return_counts=True); 避 = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in ((1136, 410, 1256, 510), (1375, 440, 1510, 510), (1560, 430, 1740, 560), (3000, 418, 3160, 495), (3300, 340, 3480, 470)): 避[y0:y1, x0:x1] = ~np.isin(C[y0:y1, x0:x1], v[n > 25])
    块_, k = label(避); 避 = np.isin(块_, 1 + np.flatnonzero(np.bincount(块_.ravel())[1:] >= 40)); return A, R, 避
def clod(s, x, y, rx, ry, h, mat, z, t, sq, rough, sd, ok):
    """一块坷垃在自己的小画布上画好再贴进长图：不慢，也没有接缝。"""
    a, b = int(x - rx * 1.5) - 2, int(y - ry * 1.5) - 2; w, k = int(rx * 3) + 5, int(ry * 3) + 5; i0, j0, i1, j1 = max(a, 0), max(b, 0), min(a + w, s.w), min(b + k, s.h)
    if i1 <= i0 or j1 <= j0: return
    p = F(w, k, sd % 9973 + 1); p.stone(x - a, y - b, rx, ry, h, mat, z, t, sq, rough); q = (slice(j0 - b, j1 - b), slice(i0 - a, i1 - a)); g = (slice(j0, j1), slice(i0, i1)); m = (p.M[q] >= 0) & (p.Z[q] > s.Z[g]) & ok[g]
    for u in 'ZMT': getattr(s, u)[g][m] = getattr(p, u)[q][m]
    s.E[g][m] = .7
def 画():
    A, R, 避 = 量(); s = F(W, H, 911); X, Y = s.X, s.Y; g = np.random.default_rng(911); 全 = np.zeros((H, W), bool)
    for 上, 到, 类 in R:
        有 = 上 < H; d = Y - 上[None]; 下 = 到 + 9 * (line1(W, 6, 47 + 类) - .5) + 12 * (line1(W, 33, 43 + 类) - .5); ok = A & (d > 0) & (Y < 下[None]) & ~避 & 有[None] & (到 - 上 > 5)[None]; ok &= Y < H; 全 |= ok
        dd = Y - gaussian_filter1d(np.where(有, 上, np.median(上[有])), 24)[None]; s.put(ok, -14 + .05 * np.clip(dd, 0, 90), 土, -.05 + .16 * s.nz(46, 5, 5 + 类) - .10 * np.clip(dd / 74, 0, 1), .7)
        # 坷垃成群，群和群之间留淤泥：一层一层压扁的，安静。越往下坷垃越少
        群 = .65 * noise(W, H, 74, 26, 53 + 类) + .35 * noise(W, H, 24, 13, 59 + 类); 厚 = np.where(有, np.clip(np.minimum(下, H + 6) - 上, 0, None), 0); 份 = np.cumsum(厚); N = int(份[-1] / 26)
        for i in range(N):
            x = int(np.searchsorted(份, g.uniform(0, 份[-1]))); q = g.uniform(); y = 上[x] + 1 + q * 厚[x]; f = min((y - 上[x]) / 74, 1.6); 密 = 群[min(int(y), H - 1), x] > .44 + .10 * f
            if 密: r = g.uniform(3, 7.5) * (1 + .3 * f); a, b, sq = r * 1.35, r * .85, 2.5
            elif i % 2: continue
            else: a = g.uniform(9, 26); b = g.uniform(2.2, 4.8); sq = 2.2
            clod(s, x, y, a, b, b * (.8 if 密 else .5), 土 if g.uniform() < .72 else 砖, -12 + 4 * min(f, 1) + i * 1e-4, g.uniform(-.09, .09) - .08 * min(f, 1), sq, .30 if 密 else .2, i * 7 + 类, ok)
        x = 0
        while x < W:                                      # 压在土里的石头、陶片：远远近近，不排队
            x += g.uniform(16, 120); xi = int(x)
            if xi >= W or 厚[xi] < 14: continue
            y = 上[xi] + g.uniform(4, .85 * 厚[xi]); k = g.uniform()
            if k < .66: [clod(s, x + u, y + v, r * 1.3, r * .9, r * .9, 石, 4 + v * .1, g.uniform(-.06, .06), 2.6, .22, int(x) + int(u) + 99, ok) for u, v, r in ((0, 0, g.uniform(4.5, 10)), (g.uniform(9, 15), g.uniform(-2, 5), g.uniform(3, 5)))[:1 + (k < .3)]]
            else: clod(s, x, y, g.uniform(5, 8), g.uniform(3, 4.5), 1.6, 陶, 5, g.uniform(-.06, .06), 4., .34, int(x) + 7, ok)
    s.cut(~全); return s, lit(s, (-.25, -.88, .40), 底=.27, 亮=.50, 沉=0, 边=.55, 换=渠换, 缘='灯')
if __name__ == '__main__':
    s, o = 画(); J = []; OUT.mkdir(exist_ok=True)
    for k in range(4):
        a = Image.fromarray(o[:, k * 1200:k * 1200 + 1200]); b = a.getbbox(); a.crop(b).save(OUT / f'渠底土_x{k + 1}.png'); J.append(dict(layer='渠底土', pic=f'res://art/jing/新/渠/渠底土_x{k + 1}.png', at=[OX + k * 1200 + b[0], OY + b[1]], size=[b[2] - b[0], b[3] - b[1]], over=['main', 8], look='new'))
    (OUT / '渠底土.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); print(J)
