"""土坑后头那张「后二」：左边的坡和碎瓦山原来一个深浅，坡上一大片平的。碎瓦山压出暗面、在坡上落影，坡切出断坎，坎上几座塌了的旧小窑。
颜色都从原图同一处取，只加减深浅。   python3 -B 碎瓦山加.py → art/sand_town/远景层次/后二.png（大小和 逆光/标杆_碎瓦坡/后二.png 一样）    下面的坐标是去掉头上 35 行以后的"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw; from scipy.ndimage import gaussian_filter, distance_transform_edt as 远近
H = Path(__file__).resolve().parent; 云 = H.parents[2]; sys.path.insert(0, str(H.parent / '凉沟')); from 铺 import rgb2lab, lab2rgb
A = np.asarray(Image.open(云 / 'art/sand_town/逆光/标杆_碎瓦坡/后二.png').convert('RGBA')).copy(); B = A[35:]; h, w = B.shape[:2]; 原 = rgb2lab(B[..., :3].reshape(-1, 3)).reshape(h, w, 3); 画 = 原.copy(); 有 = B[..., 3] > 0; Y, X = np.mgrid[0:h, 0:w].astype(float)
def 噪(n, 格, sd): r = np.random.default_rng(sd); k = np.r_[-格, np.cumsum(r.uniform(.4, 1.6, int(n / 格 * 3) + 9) * 格)]; return np.interp(np.arange(n), k, r.uniform(-1, 1, len(k)))
def 形(点): m = Image.new('1', (w, h)); ImageDraw.Draw(m).polygon([tuple(p) for p in 点], fill=1); return np.asarray(m)
底色 = np.stack([gaussian_filter(原[..., i] * 有, 9) / (gaussian_filter(有.astype(float), 9) + 1e-6) for i in range(3)], 2)      # 坡本来的颜色，小东西照它取
# 碎瓦山
山 = 形([(566, 62), (582, 68), (640, 140), (700, 202), (764, 240), (700, 236), (672, 226), (650, 214), (622, 216), (590, 208), (566, 195), (550, 176), (524, 164), (508, 146), (498, 118), (490, 100), (512, 95), (530, 82), (546, 68)]) & 有
脊 = np.interp(Y[:, 0], [62, 90, 130, 170, 216, 240], [568, 572, 578, 590, 640, 700])[:, None] + 3 * 噪(h, 9, 1)[:, None]      # 山脊：左边背光，右边朝太阳
顶 = 远近(有)
落 = np.zeros((h, w), bool)
for k in range(1, 23): 落 |= np.roll(np.roll(山, -k, 1), k // 3, 0)
碎边 = 4 * 噪(h, 7, 2)[:, None] + 3 * 噪(w, 9, 3)[None]; 距山 = 远近(~山); 画[..., 0] -= np.where(落 & ~山 & 有 & (距山 < 15 + 碎边) & (Y > 100), .040, 0) + np.where(落 & ~山 & 有 & (距山 < 6 + 碎边 / 2) & (Y > 100), .022, 0)
面 = np.where(X < 脊, -.062, np.where(X < 脊 + 26 + 5 * 噪(h, 13, 4)[:, None], -.038, -.012)); 细 = 原[..., 0] - 底色[..., 0]; 画[山, 0] += (面 + 细 * .35)[山]; 画[山 & (顶 < 2.5) & (X > 566), 0] += .03
def 坎(点, 高, sd):
    """坡上切出来的一道土坎：沿上一线光，立面暗、竖着分几块，脚下一片影和掉下来的土块。两头收进坡里"""
    r = np.random.default_rng(sd); xs = np.arange(点[0][0], 点[-1][0]); n = len(xs); u = np.arange(n) / n; 级 = np.searchsorted(np.cumsum(r.uniform(.4, 1.8, 99) * 13), np.arange(n)); y = np.interp(xs, *zip(*点)) + r.uniform(-1.8, 1.8, 100)[级] + .8 * 噪(n, 6, sd + 1)
    k = 高 * np.clip(np.minimum(u, 1 - u) * 6, 0, 1) * (.75 + .5 * r.random(100)[级]) + 噪(n, 5, sd + 2); 块 = r.choice((-.012, 0, .014, .026), 100)[np.searchsorted(np.cumsum(r.uniform(.4, 1.8, 199) * 7), np.arange(n))]
    for i, x in enumerate(xs):
        a, b = int(round(y[i])), int(round(y[i] + k[i]))
        if b - a < 2: continue
        画[a:b, x] = 底色[a:b, x]; 画[a:b, x, 0] -= .062 - 块[i]; 画[b - max(1, (b - a) // 3):b, x, 0] -= .018; 画[a, x, 0] += .115; 画[b:b + 2 + int(k[i] * .5), x, 0] -= .024
    for _ in range(n // 16):      # 掉下来的土块
        i = r.integers(8, n - 8); s = r.integers(2, 5); x, e = xs[i], int(y[i] + k[i] + r.uniform(1, 9)); 画[e - s + 1:e + 1, x:x + s + 1, 0] = 底色[e, x, 0] - .055; 画[e - s + 1, x:x + s, 0] += .085; 画[e + 1, x - 1:x + s + 1, 0] -= .03
def 窑(x, y, 宽, 高, sd, 塌=0., 囱=0):
    """废掉的小窑：一个土包，朝太阳（右）的一侧一线光，背面暗，前头一个黑口，口上一圈砖。塌 = 顶上缺掉几成"""
    r = np.random.default_rng(sd); yy, xx = np.mgrid[y - 高 - 囱 - 2:y + 1, x - 2:x + 宽 + 3]; u = (xx - x) / 宽; 顶线 = y - 高 * (1 - np.abs(2 * u - 1) ** 2.7) ** .62 if False else y - 高 * np.sqrt(np.clip(1 - np.abs(2 * u - 1) ** 2.6, 0, 1)); 缺 = np.interp(u, [0, .3, .42, .55, .7, .78, 1], [0, 0, .5, 1, .8, .1, 0]) * 塌 * 高 + 1.2 * r.uniform(-1, 1, 200)[(xx - x) // 3]; m = (yy >= 顶线 + 缺) & (u >= 0) & (u <= 1) & (yy <= y)
    if 囱: m |= (np.abs(xx - x - 宽 * .28) <= 2.5) & (yy >= y - 高 - 囱) & (yy <= y)
    t = np.select([u < .22, u < .60, u < .85], [-.085, -.062, -.040], -.015); 层 = ((yy - y) % 5 == 0) & (r.random(400)[(xx - x) // 4 + (y - yy) * 7 % 200] < .45); t = t - .022 * 层
    c = 底色[y, x + 宽 // 2]; q = 画[yy[0, 0]:y + 1, x - 2:x + 宽 + 3]; q[m] = c; q[m, 0] += t[m]; 上 = m & ~np.roll(m, 1, 0); q[上 & (u > .3), 0] += .10; q[m & ~np.roll(m, -1, 1) & (u > .5), 0] += .07
    口宽, 口高 = max(5, 宽 // 4), max(5, 高 // 2); cx = x + 宽 * .5; 口 = lambda e: (((xx - cx) / (口宽 / 2 + e)) ** 2 + (np.minimum(0, yy - (y - 口高 * .5)) / (口高 * .5 + e)) ** 2 <= 1); q[口(1.3) & m, 0] = c[0] - .012; q[口(0) & m, 0] = c[0] - .20; 画[y + 1:y + 4, x - 3:x + 宽 - 2, 0] -= .035
def 草(x, y, n, sd):
    r = np.random.default_rng(sd); g = 原[88, 336]
    for i in range(n): a, k = x + int(r.integers(-5, 6)), int(r.integers(2, 5)); 画[y - k:y + 1, a] = g; 画[y - k:y + 1, a, 0] -= .03 * r.random() + .02; 画[y - k, a, 0] += .07
def 片(x, y, sd):      # 山脚散出来的碎瓦
    r = np.random.default_rng(sd); a, b = r.integers(3, 6), r.integers(1, 3); 画[y:y + b, x:x + a] = 底色[y, x]; 画[y:y + b, x:x + a, 0] += r.choice((-.05, -.03, .02)); 画[y, x:x + a, 0] += .045; 画[y + b, x:x + a, 0] -= .035
def 全():
    坎([(268, 149), (330, 139), (392, 143), (424, 150)], 7, 5); 坎([(150, 205), (240, 187), (330, 176), (420, 181), (466, 190)], 12, 11); 坎([(318, 219), (400, 211), (486, 214)], 10, 23); 坎([(494, 172), (520, 183), (556, 199)], 7, 31)
    窑(296, 177, 40, 23, 3, 0, 9); 窑(372, 176, 31, 17, 8, .75); 窑(206, 190, 25, 14, 13, .3)
    草(350, 178, 7, 1); 草(262, 183, 5, 2); 草(436, 183, 6, 3); 草(342, 138, 5, 4); 草(508, 176, 4, 5); 草(412, 210, 6, 6); 草(180, 199, 5, 7)
    r = np.random.default_rng(77)
    for i in range(46):
        k = r.random() ** 1.7; x = int(np.interp(r.random(), [0, .4, 1], [500, 552, 690])); y0 = np.interp(x, [498, 508, 524, 550, 566, 590, 622, 650, 690], [118, 146, 164, 176, 195, 208, 216, 214, 234]); 片(int(x - 16 * k), int(y0 + 2 + 15 * k), 100 + i)
if __name__ == '__main__':
    全(); 新 = np.asarray(lab2rgb(画.reshape(-1, 3))).reshape(h, w, 3); 改 = 有 & (np.abs(画 - 原).max(2) > 1e-6); B[改, :3] = 新[改]; Image.fromarray(A).save(云 / 'art/sand_town/远景层次/后二.png', optimize=True); print('改了', 改.sum(), '格')
