"""暗渠下层屏底的土（2026-12-25 前景第 5 轮，主会话：「一大块平红，只有几个方块印」）。
盖在 sand-land 的 main.png 上面的单独一层：水面下沿往下、矿道地面石沿往下，各六七十格。它的图一格不动。
  python3 -B 渠底土.py      → art/sand_town/前景/重画/渠底土_x1～x4.png、渠底土.json（照 sand_jing.json 里 wide 的写法，可以直接加进去）
上沿从游戏里的 main.png 和水的位置量出来，main 的上沿改了要重跑。坐标：x = 四块连起来 0～4800，y = 块里的 0～560。"""
import json, sys, math; from pathlib import Path; from scipy.ndimage import label, median_filter, gaussian_filter1d; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'land')); import 沟土 as T; from 沟土 import *; from 重画 import OUT, CLOUD; import numpy as np; from PIL import Image
GAME = CLOUD.parent / '云/planets'; W, H = 4800, 560; OX, OY = 640, -1400
def 量():
    """每一列从哪儿开始是土、往下盖到哪儿：水底一条，最底下的地面一条（没有下层的地方两条是同一条）。盖到镜头最低能照到的地方。"""
    图 = np.hstack([np.array(Image.open(GAME / f'art/newlook/areas/sand_qu_x{k}/main.png').convert('RGBA')) for k in (1, 2, 3, 4)]); A = 图[..., 3] > 0; 水 = np.zeros((H, W), bool)
    for w in json.loads((GAME / 'data/maps/sand_jing.json').read_text())['wide']:
        if '/渠/水_x' not in w.get('pic', ''): continue
        a = np.array(Image.open(GAME / w['pic'].removeprefix('res://planets/')).convert('RGBA'))[..., 3] > 0; x, y, (n, h) = w['at'][0] - OX, w['at'][1] - OY, w['size']; 水[y:y + h, x:x + n] |= a[:h, :n]
    底 = np.where(A[-1], H - np.argmax(~A[::-1], 0), H).astype(int); 沾水 = 水[np.clip(底[None] + np.arange(-6, 5)[:, None], 0, H - 1), np.arange(W)].any(0)
    低 = np.array([底[max(0, x - 250):x + 251].max() for x in range(W)]) + 78; 上 = np.full(W, 9999.); 到 = np.zeros(W)
    for x in np.flatnonzero(水.any(0)):
        c = np.flatnonzero(水[:, x])[-1]; q = np.flatnonzero(A[c - 4:, x])
        if len(q): t = c - 4 + q[0]; e = np.flatnonzero(~A[t:, x]); 上[x], 到[x] = t, (t + e[0] - 13 if len(e) else 低[x])
    # 地面那条：台阶一级一级的，取每一小段最低的，土从台阶石底下开始，不跟着锯齿走
    地 = np.array([底[max(0, x - 9):x + 10].max() for x in range(W)]).astype(float); 地 = np.where(地 - 底 > 34, 底, 地); 地 = np.convolve(np.pad(地, 6, 'edge'), np.ones(13) / 13, 'same')[6:-6] + 11; 地 = np.maximum(地, 底 + 9); 顶棚 = 到 < 低 - 1; 沾水 = 沾水 & (上 < H)
    到 = np.where(到 >= 低 - 1, H, 到); 地 = np.array([底[max(0, x - 1):x + 2].min() for x in range(W)]).astype(float) + 5
    合 = np.where(沾水, 上, 地); 合 = np.where(沾水 != (median_filter(沾水.astype(int), 41) > 0), np.maximum(median_filter(合, 41), np.where(沾水, 上, 底 + 5)), 合); 上 = np.where(顶棚, 上, 9999.)      # 石头护脚底下水和地面来回切换的几列，抹成一条
    # 埋着的贝壳、石头、水车：土用的颜色就那几十种，别的颜色就是它们，照样露着
    C = 图[..., 0].astype(int) << 16 | 图[..., 1].astype(int) << 8 | 图[..., 2]; 土色 = np.concatenate([C[y0:y1, x0:x1][A[y0:y1, x0:x1]] for x0, y0, x1, y1 in ((100, 350, 900, 560), (1270, 436, 1372, 500), (1512, 440, 1556, 500), (2000, 420, 2900, 560), (3700, 300, 4700, 560))]); v, n = np.unique(土色, return_counts=True); 避 = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in ((1136, 410, 1256, 510), (1375, 440, 1510, 510), (1560, 430, 1740, 560), (3000, 418, 3160, 495), (3300, 340, 3480, 470), (972, 382, 1007, 433)): 避[y0:y1, x0:x1] = ~np.isin(C[y0:y1, x0:x1], v[n > 25])
    避[:332, 1970:1987] = True; 避[:299, 3288:3307] = True          # 水边两根砖柱
    块_, k = label(避); 避 = np.isin(块_, 1 + np.flatnonzero(np.bincount(块_.ravel())[1:] >= 40)); return A, 合, 上, 到, 避, 图
def 画():
    """第 6 轮重来：不铺碎石了。和 sand-land 的沟土一套土层（斜一点走、大块错开），七成是压暗的安静大块；一路盖到图底，不留自己的下边和两头。"""
    A, 合, 上, 到, 避, 图 = 量(); B = Board(0, 0, W, H); X, Y = B.X, B.Y; lab0 = KG.rgb2lab(图[..., :3]); 亮石 = A & (lab0[..., 0] > .335) & (Y < 合[None] + 12); 亮石 = 胀(亮石, 1) | np.roll(亮石, 3, 0) | np.roll(亮石, 2, 0)
    ok = A & (((Y >= 上[None]) & (Y < 到[None])) | (Y >= 合[None])) & ~避 & ~(亮石 & (Y >= 合[None] - 4) & (Y < 合[None] + 16)); 顺沿 = gaussian_filter1d(np.minimum(合, np.where(上 < H, 上, 合)), 90); 深 = np.clip((Y - 顺沿[None]) / 130., 0, 1)
    dv, dh = T.土(X + 2310, Y + 1640); 坡 = Y + .11 * X + 13 * wave(X, 530, 611) + 5 * wave(X, 140, 612)
    厚层 = bn(X * .22 + 9 * wave(Y, 40, 613), 坡, 60, 34, 614); 大 = np.where(厚层 > .24, .030, np.where(厚层 > .05, .013, np.where(厚层 < -.26, -.032, np.where(厚层 < -.08, -.015, 0.))))
    静 = .45 + .55 * np.clip(.5 + 1.5 * bn(X, Y, 210, 90, 615), 0, 1)                 # 一半以上的地方几乎没有花纹
    q = np.zeros((H, W, 3)); q[..., 0] = .252 + dv * .80 * 静 + 大 * (.6 + .4 * 静) - .030 * 深; q[..., 1] = .046 - .0010 * dh + .005 * (厚层 > .05); q[..., 2] = .023 + .0012 * dh
    沿 = Y - np.where(Y >= 合[None], 合[None], 上[None]); q[..., 0] -= .022 * (沿 < 5 + 5 * bn(X, 0 * Y, 23, 9, 616)) * ok          # 水和石板底下潮的一道，毛边
    涂(B, ok, q, .135); B.a[ok, 3] = 255; 底色 = q.copy()
    g = np.random.default_rng(617)
    # 石头带：三四条，断断续续，跟着土层斜；带子里石头大小差得多，带子外头几乎没有
    for x0, x1, dy, 密 in ((90, 560, 46, 15), (1190, 1660, 64, 17), (2030, 2470, 38, 15), (3330, 3790, 62, 16), (4090, 4620, 104, 17)):
        x = x0
        while x < x1:
            x += g.uniform(5, 2 * 密) * (1 if g.uniform() < .8 else 3); k = int(min(x, W - 1)); w = g.choice([5, 7, 9, 13, 18], p=[.3, .28, .22, .14, .06]) * g.uniform(.85, 1.15); y = 合[k] + dy + 8 * float(wave(np.array([x]), 90, 618)[0]) + g.normal(0, 4)
            if y < H - 3: 石头(B, ok, 底色, x, y, w, w * g.uniform(.55, .8), int(x) + 7)
    # 大石成堆：一块大的，两边挨着几块小的，露出土的只有一半；堆和堆隔得远
    for x, dy, w, h in ((364, 80, 58, 40), (850, 60, 72, 46), (1612, 98, 50, 34), (2224, 86, 84, 48), (2726, 60, 50, 34), (3606, 92, 66, 42), (4240, 56, 56, 38), (4512, 134, 80, 48)):
        for u, v, k in ((.62, -.10, .5), (-.58, .02, .42), (0, 0, 1), (.34, .10, .40), (.98, .06, .26), (-.95, .10, .2)): g.uniform() < (1.1 if k > .4 else .6) and 石头(B, ok, 底色, x + u * w * g.uniform(.9, 1.15), 合[min(int(x), W - 1)] + dy + v * h, w * k * g.uniform(.85, 1.1), h * k * g.uniform(.8, 1.15), int(x * 3 + 97 * k))
    洞边(B, ok, 底色, A, g); return B.a
def 石头(B, clip, 底, x, yb, w, h, sd, 亮=.020):
    """压在土里的石头：外形缺棱少角，三个大面，底下一截埋着。"""
    x0, x1, y0, y1 = [int(v) for v in (max(0, x - w), min(W, x + w + 1), max(0, yb - h * 1.5), min(H, yb + h * .5 + 2))]
    if x1 <= x0 or y1 <= y0: return
    z = (slice(y0, y1), slice(x0, x1)); X, Y = B.X[z], B.Y[z]; r_ = np.random.default_rng(sd); K = 7; 角 = [2 * math.pi * (k + r_.uniform(-.32, .32)) / K + r_.uniform(0, .5) for k in range(K)]; 长 = r_.uniform(.70, 1.04, K); ux, uy = (X - x) / w * 2, (Y - yb + h * .45) / h * 1.9; 面 = np.stack([(ux * math.cos(c) + uy * math.sin(c)) / d for c, d in zip(角, 长)]); r = 面.max(0); 向 = 面.argmax(0)      # 多边形：七个切面，靠哪面近就算哪面
   
    里 = (r < 1 + .04 * wave(X + Y, 5, sd)) & clip[z] & (Y < yb - .10 * h + 1.5 * wave(X, 11, sd + 1)); u, v = (X - x) / w, (Y - yb + h * .45) / h; n = np.where(r > .52, np.array([-.40 * math.sin(c) - .17 * math.cos(c) for c in 角])[向], .10 - .25 * v) + .09 * bn(X, Y, max(5, w * .3), max(4, h * .3), sd + 2)
    q = 底[z].copy(); q[..., 0] = .236 + 亮 + np.where(n > .24, .040, np.where(n > .02, .016, np.where(n > -.2, -.008, -.034))); q[..., 1] = q[..., 1] * .98 + .002; q[..., 2] = q[..., 2] * .86 + .003; C = B.a[z]; q[..., 0] = np.clip(np.round(q[..., 0] / .0125) * .0125, .135, .8); C[里, :3] = KG.lab2rgb(q[里]); C[里, 3] = 255
    影 = clip[z] & ~里 & (np.roll(里, 2, 0) | np.roll(里, 1, 0) | np.roll(里, 1, 1)); q = 底[z].copy(); q[..., 0] = np.clip(q[..., 0] - .035, .135, 1); C[影, :3] = KG.lab2rgb(q[影]); B.a[z] = C
def 洞边(B, ok, 底, A, g):
    """三个洞口的竖边：参差的石头、垮下来的土舌头、挂过来的根和藤。画到洞里头几格，把那条直边盖掉。"""
    全 = np.ones((H, W), bool); X, Y = B.X, B.Y
    for 边, 朝, y0, y1, sd in ((995, 1, 330, 380, 71), (3048, 1, 330, 394, 73), (3277, -1, 300, 398, 77)):      # 朝：洞在哪边
        伸 = 朝 * (X - 边); 土边 = 5 + 6 * bn(0 * X, Y, 9, 17, sd) + 3.4 * wave(Y, 9, sd + 1) + 1.5 * wave(Y, 4, sd + 2) + 9 * np.clip((Y - y1 + 20) / 20, 0, 1) ** 2 + 7 * np.clip((y0 + 12 - Y) / 14, 0, 1) ** 2; 舌 = (伸 > -14) & (伸 < 土边) & (Y >= y0) & (Y < y1)
        q = 底.copy(); q[..., 0] += -.006 - .024 * (伸 > 土边 - 3) + .010 * (bn(X, Y, 11, 7, sd + 3) > .2); 涂(B, 舌, q, .135); B.a[舌, 3] = 255; y = y0 + 6
        while y < y1 + 1:
            w = g.choice([9, 13, 18, 24], p=[.3, .3, .25, .15]); 石头(B, 全, 底, 边 + 朝 * g.uniform(-3, 7), y + w * .5, w * 1.15, w * .8, sd * 100 + int(y), .028); B.a[..., 3] = np.where(B.a[..., 3] > 0, 255, 0); y += w * g.uniform(.62, 1.5)
        for k in range(7):                                       # 根：从土里钻出来，往洞里弯着垂
            x_, y_ = 边 - 朝 * g.uniform(0, 5), y0 + (y1 - y0) * g.uniform(-.05, .5); L_ = g.uniform(14, 40); u = np.clip((Y - y_) / L_, 0, 1); c = x_ + 朝 * (13 * np.sqrt(u) * g.uniform(.6, 1.2)) + 1.6 * wave(Y, 9, sd + 20 + k); 根 = (np.abs(X - c) < 1.4 - .9 * u) & (Y >= y_) & (Y < y_ + L_) & (Y < y1)
            q = 底.copy(); q[..., 0] = .19 + .05 * (k % 3 == 0) + .035 * (X < c - .3) * (k % 2); q[..., 1], q[..., 2] = .022, .030; 涂(B, 根, q, .135); B.a[根, 3] = 255
            if k % 3 == 1:                                       # 有的根上带几片小叶
                for f in (.35, .55, .75, .95): cy = y_ + L_ * f; cx = x_ + 朝 * 13 * math.sqrt(f) * .9; 叶 = (np.hypot((X - cx - 朝 * 2 * (-1) ** int(f * 20)) * .7, Y - cy) < 1.9) & (Y < y1); q[..., 0] = .29 + .05 * (Y < cy); q[..., 1], q[..., 2] = -.026, .052; 涂(B, 叶, q, .135); B.a[叶, 3] = 255
if __name__ == '__main__':
    o = 画(); J = []; OUT.mkdir(exist_ok=True)
    for k in range(4):
        a = Image.fromarray(o[:, k * 1200:k * 1200 + 1200]); b = a.getbbox(); a.crop(b).save(OUT / f'渠底土_x{k + 1}.png'); J.append(dict(layer='渠底土', pic=f'res://planets/art/jing/新/渠/渠底土_x{k + 1}.png', at=[OX + k * 1200 + b[0], OY + b[1]], size=[b[2] - b[0], b[3] - b[1]], over=['main', 8], look='new'))
    (OUT / '渠底土.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); print(J)
