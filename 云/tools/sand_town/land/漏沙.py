"""渠下13 垂根西边的漏沙，第 2 轮。沙是一粒一粒推出来的：从头顶裂缝漏下来，砸在缝里的小石台上，堆满了从台沿漫下来，再散着掉到底。
堆是软的：两边缓缓摊开、坡面往里凹、坡脚薄薄一片；尖上砸出个小坑，沙从坑沿一小股一小股往下溜。亮的只有右边那道光照得到的下半截。
出 云/art/sand_town/漏沙/：裂缝、沙堆（不动的底），沙流_动、沙堆_动（32 格一圈，每格 0.1 秒，头尾接得上）+ 件.json。在项目根跑"""
import sys, json, math
from pathlib import Path
sys.dont_write_bytecode = True; sys.path[:0] = [str(Path(__file__).resolve().parent)]
import numpy as np
from PIL import Image
import 脚底下的土 as T
from 脚底下的土 import 底, 涂, 移, bn, lab_
T.出 = Path('云/art/sand_town/漏沙'); T.出.mkdir(parents=True, exist_ok=True)
T.位.update({'qu_x3/main': (3040, -1400), 'qu_x3/cliff': (3040, -1400)})
阶 = np.array([(60, 27, 23), (78, 38, 30), (100, 52, 38), (126, 70, 48), (154, 92, 61), (184, 118, 78), (212, 146, 98), (236, 178, 122)], float)
傍晚 = [.98, .74, .52]      # 傍晚跟着右边那道光往橙里走
格, 秒 = 32, .1; 圈 = 格 * 秒
尖, 地 = 3633, -1171; 坑深 = 2.8
def 面(d):
    """沙堆的高：坡面往里凹，坡脚摊得很薄；尖上一个小坑"""
    e = np.abs(d); 高 = 25.5 * np.where(d < 0, np.exp(-(e / 22.) ** .98), np.exp(-(e / 18.5) ** .98)); 高 = 高 * np.clip((np.where(d < 0, 58, 50) - e) / 10., 0, 1) + .6 * np.clip((np.where(d < 0, 58, 50) - e) / 22., 0, 1)
    return np.minimum(高, np.where(e < 5.5, 19.6, 99)) - 坑深 * np.clip(1 - (e / 4.4) ** 2, 0, 1)
通 = lambda t: np.interp(np.mod(t, 圈), [0, .7, 1.0, 1.25, 1.45, 1.7, 2.3, 3.2], [1, .9, .35, .12, .5, 1.5, 1.1, 1])      # 上头口子堵了一下，又一下子通了

def 裂缝():
    B = 底(3580, -1400, 130, 170, ['qu_x3/cliff', 'qu_x3/main']); X, Y = B.X, B.Y; L = lab_(B); 土在 = np.array(Image.open('cloud_steam/art/newlook/areas/sand_qu_x3/main.png').convert('RGBA').crop((540, 0, 670, 170)))[..., 3] > 0; 土在 &= Y < -1240
    表 = [(-1396, 0, 0), (-1388, 1, 1), (-1372, 3, 2), (-1356, 4, 5), (-1340, 5, 7), (-1331, 13, 7), (-1322, 18, 7), (-1310, 17, 8), (-1296, 19, 11), (-1280, 24, 13), (-1264, 30, 20), (-1250, 38, 26)]; ys, a, b_ = zip(*表)
    左 = 3644 - np.interp(Y, ys, a) - 3 * bn(X, Y, 90, 5, 2) * (Y > -1376); 右 = 3644 + np.interp(Y, ys, b_) + 3 * bn(X, Y, 90, 6, 3) * (Y > -1376); 缝 = 土在 & (X > 左) & (X < 右); 低 = np.clip((Y + 1375) / 120., 0, 1)      # 越往下越接得到右边的光
    层 = np.floor((Y + .5 * (X - 3644) + 3 * bn(X, Y, 12, 5, 4)) / 7.); 涂(B, 缝, .190 + .012 * np.sin(层 * 2.1), .044, .025)
    左壁 = 缝 & (X < 左 + 5 + 3 * bn(X, Y, 90, 9, 5) + .10 * (Y + 1320).clip(0)); 涂(B, 左壁, .215 + .075 * 低 + .018 * np.sin(层 * 2.1), .052, .032); 涂(B, 左壁 & 移(~缝, 1, 0) & (bn(X, Y, 4, 8, 7) > -.2), .25 + .11 * 低, .056, .042)      # 光从右下来，照在左边那面壁上
    台面 = -1318 + .8 * bn(X, 0 * Y, 9, 5, 21); 台 = 缝 & (X > 3634.5 + 1.2 * bn(0 * X, Y, 9, 4, 22)) & (Y > 台面) & (Y < -1306 - .5 * (X - 3650) + 2 * bn(X, Y, 7, 5, 23)); 涂(B, 台, .235, .050, .032); 涂(B, 台 & 移(~台, -1, 0) , .20, .046, .028); 涂(B, 台 & (Y > 台面 + 6), .205, .046, .028)      # 一块从右壁伸出来的石头
    外 = 土在 & ~缝; 涂(B, 外 & (移(缝, 1, 0)) & (Y > -1370) & (bn(X, Y, 5, 7, 6) > -.1), L[..., 0] + .030, L[..., 1] + .005, L[..., 2] + .008); 涂(B, 外 & 移(缝, -1, 0), L[..., 0] - .03)
    for P in ([(3650, -1346), (3660, -1340), (3666, -1329), (3678, -1324)], [(3622, -1290), (3614, -1285), (3610, -1274), (3600, -1269)]):
        for (x0, y0), (x1, y1) in zip(P, P[1:]): t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); q = 外 & (np.hypot(X - x0 - t * (x1 - x0), Y - y0 - t * (y1 - y0)) < .8); 涂(B, q, L[..., 0] - .06); 涂(B, 移(q, 0, 1) & 外 & ~q, L[..., 0] + .03)
    T.存(B, '漏沙2_裂缝', ['main', 1], '头顶深土裂开的缝，里头一块石头接着沙')
    B.o = B.a.copy()
    堆 = 缝 & (X > 3633.5) & (Y <= 台面 + 1) & (Y > 台面 - 7.4 * np.exp(-(np.abs(X - 3645) / 7.) ** 1.5) - .6); v = np.clip(np.round(2.1 - .10 * np.abs(X - 3643) + .7 * bn(X, Y, 5, 3, 24) + .8 * (移(~堆, 0, 1))), 0, 3).astype(int); B.a[堆, :3] = 阶[v][堆]      # 台子上早就堆满了
    T.存(B, '漏沙2_台上沙', ['main', 1], '石台上早就堆满的沙', dusk=傍晚)

堆X, 堆Y, 堆W, 堆H = 3570, -1206, 118, 36
def 坡色(X, Y):
    """沙堆每一格几档。明暗顺着坡慢慢走，不分面：右边接光，左边沉，越到坡脚越薄越像底下的土"""
    d = X - 尖; 高 = 面(d); 深 = Y - (地 - 高); 往下 = np.clip(深 / np.maximum(高, 1), 0, 1); 界 = -3 + 9 * np.sin(往下 * 2.6) - 7 * 往下 + 5 * bn(X, Y, 26, 7, 31)      # 亮暗的界从坑沿歪歪地淌下来
    亮 = 1 / (1 + np.exp(-(d - 界) / 4.5)); v = 2.75 + 2.15 * 亮 - .030 * np.maximum(np.abs(d) - 8, 0) - .55 * 往下 + .55 * bn(X + np.sign(d) * 深 * -1.4, Y, 5, 26, 32) + .35 * bn(X, Y, 2.2, 1.6, 33); 坑 = (np.abs(d) < 4.4) & (深 < 2.6); return np.where(坑, v - 1.5 + .35 * (d < 0), v), 高, 深
def 沙堆():
    X, Y = np.meshgrid(np.arange(堆W) + float(堆X), np.arange(堆H) + float(堆Y)); v, 高, 深 = 坡色(X, Y); 沙 = (深 >= 0) & (Y <= 地) & (高 > .5); d = X - 尖
    薄 = (高 < 2.2) & (bn(X, Y, 3.5, 3, 34) < -.10 - .10 * (2.2 - 高)); 沙 &= ~薄; o = np.zeros((堆H, 堆W, 4), np.uint8); o[沙, :3] = 阶[np.clip(np.round(v), 1, 6).astype(int)][沙]; o[沙, 3] = 255
    沿 = 沙 & (深 < 1) & (d > 3) & (d < 30) & (bn(X, 0 * Y, 6, 5, 35) > -.15); o[沿, :3] = 阶[6]
    r = np.random.RandomState(5)
    for i in range(44):
        x = int(round(尖 - 4 + r.normal(0, 36))) - 堆X
        if 0 <= x < 堆W: y = 堆H - 1 - r.randint(0, 2); o[y, x] = (*阶[r.randint(2, 5)].astype(int), 255) if o[y, x, 3] == 0 else o[y, x]      # 坡脚散开的
    T.件.append(dict(名='漏沙2_沙堆', at=[堆X, 堆Y], size=[堆W, 堆H], over=['main', 1], dusk=傍晚, 说='沙堆，不动的底')); Image.fromarray(o).save(T.出 / '漏沙2_沙堆.png'); print('沙堆', 沙.sum()); return o

def 沙流():
    """一粒一粒推：每粒什么时候漏下来、偏多少都定死，过了一圈原样再来。上头挤着，掉得越快隔得越开"""
    r = np.random.RandomState(17); x0, y0, w, h = 3620, -1388, 34, 200; 张 = np.zeros((h, w * 格, 4), np.uint8); Z = np.full((h, w * 格), -1.)
    def 点(f, x, y, 档, z=1.):
        i, j = int(math.floor(y - y0)), int(math.floor(x - x0))
        if 0 <= i < h and 0 <= j < w and z >= Z[i, f * w + j]: 张[i, f * w + j] = (*阶[int(np.clip(round(档), 0, 7))].astype(int), 255); Z[i, f * w + j] = z
    光 = lambda y: np.interp(y, [-1386, -1345, -1318, -1290, -1255, -1225, -1195], [.6, 1.3, 1.9, 2.4, 3.3, 5.0, 6.0])      # 上头压在暗里，下半截才照到
    def 落(f, x, 上, 下, 档, z):      # 一粒沙这一格从「上」掉到「下」，整段画成一条竖线，下一格正好从「下」接着画
        a, b = int(math.floor(上)), int(math.floor(下)); [点(f, x, y, 档 - .55 * (b - y) / max(b - a, 1), z) for y in range(a + 1, max(b, a + 1) + 1)]
    时 = []; t = 0.
    while t < 圈: t += r.exponential(1 / (62 * 通(t))); 时.append(t)
    高 = lambda y0, v0, g, a: y0 + v0 * a + g * a * a / 2
    for i, t0 in enumerate(时):      # 第一段：裂缝顶上到石台
        dx, 深 = r.normal(0, .55), r.uniform(-.6, .5); v0, g = 22, 5
        for f in range(格):
            a = (f * 秒 - t0) % 圈; y = 高(-1386, v0, g, a); 前 = 高(-1386, v0, g, max(a - 秒, 0))
            if 前 > -1326: continue
            落(f, 3645.5 + dx * (.7 + (y + 1386) * .012), 前, min(y, -1325), 光(y) + 深, 2)
    时 = []; t = 0.; 晚到 = .42
    while t < 圈: t += r.exponential(1 / (205 * (.25 + .75 * 通(t - 晚到)))); 时.append(t)
    for i, t0 in enumerate(时):      # 第二段：在石台的堆上砸开，漫过台沿
        dx = r.uniform(0, 1); 深 = r.uniform(-.5, .9)
        for f in range(格):
            a = (f * 秒 - t0) % 圈
            if a > .34: continue
            u = a / .34; x = 3644 - 10.2 * u ** 1.15; y = -1325.4 + 5.6 * u ** 1.7 + dx * 2.4 * (.4 + .6 * u); 点(f, x, y, 光(y) + .5 + 深, 3)
    n = len(时)
    for i in range(int(n * .62)):      # 第三段：从台沿掉到底，越快线越长、隔得越开。一格掉多远就画多长：上头两格，底下五六格
        t0 = 时[int(i / .62)] + r.uniform(-.05, .05) + .34; s = r.normal(0, 1.); 深 = r.uniform(-1.0, .9); v0 = r.uniform(22, 26); g = (r.uniform(56, 62) ** 2 - v0 ** 2) / 260; 停 = r.uniform(.25, 1.75); 起 = r.uniform(-1, 1.5)
        for f in range(格):
            a = (f * 秒 - t0) % 圈; y = 高(-1319 + 起, v0, g, a); 前 = 高(-1319 + 起, v0, g, max(a - 秒, 0)); 走 = (前 + 1320) / 130.
            if 前 > -1193 or 走 > 停: continue
            落(f, 3634 - 1.4 * min(1, a * 4) + s * (.70 + 走 * 1.7) - .6 * 走, 前, min(y, -1190), 光(y) + 深, 4)
    Image.fromarray(张).save(T.出 / '漏沙2_沙流_动.png'); T.件.append(dict(名='漏沙2_沙流_动', at=[x0, y0], size=[w, h], over=['main', 2], 格=格, dusk=傍晚, 说='往下漏的沙，32 格一圈，每格 0.1 秒，头尾接得上')); print('沙流', n)

def 沙堆动():
    """只画动的：坑里砸着的、溅起来的三四粒灰、从坑沿往下溜的一小股一小股"""
    r = np.random.RandomState(23); X, Y = np.meshgrid(np.arange(堆W) + float(堆X), np.arange(堆H) + float(堆Y)); v, 高, 深 = 坡色(X, Y); 沙 = (深 >= 0) & (Y <= 地) & (高 > 1.2); 张 = np.zeros((堆H, 堆W * 格, 4), np.uint8)
    股 = [(.15, 1.5, 25, 1.00), (1.05, 1.3, -20, .52), (1.75, 1.5, -38, 1.0), (2.05, 1.2, 17, .45), (2.6, 1.3, -9, .22)]      # (几秒起, 溜多久, 往旁边到哪, 贴着坡边 1 还是从正面下来 0)
    for f in range(格):
        F = np.zeros((堆H, 堆W, 4), np.uint8); t = f * 秒
        def 点(x, y, 档):
            i, j = int(math.floor(y - 堆Y + .5)), int(math.floor(x - 堆X + .5))
            if 0 <= i < 堆H and 0 <= j < 堆W: F[i, j] = (*阶[int(np.clip(round(档), 0, 7))].astype(int), 255)
        for k, (t0, 久, 到, 边) in enumerate(股):
            a = (t - t0) % 圈
            if a > 久: continue
            u = a / 久; 头 = u ** .8; rr = np.random.RandomState(100 + k)
            for q in range(46):
                s = 头 - rr.uniform(0, 1) ** 1.4 * .34; 横 = rr.normal(0, .8) * (1 + 1.2 * s)
                if s < .06 or s > .98 or rr.uniform() < np.clip((u - .7) / .3, 0, 1): continue
                d = np.sign(到) * 3 + (到 - np.sign(到) * 3) * s; 顶 = 地 - float(面(np.array(d))); y = 顶 + (1 - 边) * (地 - 顶) * s * .92 + max(0, 横) + (1.2 if 边 == 1 else 0) * abs(横); x = 尖 + d + 横 * (1 - 边) * 1.2; i, j = int(math.floor(y - 堆Y + .5)), int(math.floor(x - 堆X + .5))
                if 0 <= i < 堆H and 0 <= j < 堆W and 沙[i, j]: 点(x, y, v[i, j] + (1.25 if s > 头 - .10 else .75 if q % 3 else -.8))
        劲 = float(通(t - .95))
        for q in range(int(3 + 5 * 劲)): d = r.normal(0, 1.7); 点(尖 + d, 地 - float(面(np.array(d))) + r.uniform(-1, .8), r.uniform(3.4, 6.2))
        for k in range(9):      # 溅起来的，一圈里九粒，同时看得见三四粒
            rr = np.random.RandomState(300 + k); a = (t - k * 圈 / 9 - rr.uniform(0, .15)) % 圈
            if a > .95: continue
            向 = rr.choice([-1, 1]); x = 尖 + 向 * (2 + rr.uniform(9, 17) * (1 - math.exp(-a * 2.4))); y = 地 - 20 - rr.uniform(17, 30) * a + 17 * a * a; a < .8 and 点(x, y, (4.2 if 向 > 0 else 3.2) - 1.6 * a)
        张[:, f * 堆W:(f + 1) * 堆W] = F
    Image.fromarray(张).save(T.出 / '漏沙2_沙堆_动.png'); T.件.append(dict(名='漏沙2_沙堆_动', at=[堆X, 堆Y], size=[堆W, 堆H], over=['main', 3], 格=格, dusk=傍晚, 说='坑里砸着的沙、坡上溜的、溅起来的三四粒，32 格一圈'))

if __name__ == '__main__':
    裂缝(); 沙堆(); 沙流(); 沙堆动(); (T.出 / '件.json').write_text(json.dumps(T.件, ensure_ascii=False, indent=1))
