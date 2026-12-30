"""拼缝_水闸水面.py  7 号水闸开闸那两秒半：涨水、退水、浪头三张水图的右头。
python3 -B 拼缝_水闸水面.py    从 docs/连接处/旧图/8_砂岩星拼缝/水闸水面/ 的存样读，改完写回原稿和游戏的图、两份位置。跑几遍都一样。
涨起来的水漫在浅石头正面上，原来到世界 x 5477 一刀切直，离石头右端还差 10 格。现在一直铺到石头右端 5487，水面从那头开始一格一格矮下去，最后贴着石头脚收掉。
喷出来的白沫有两三拍右边也是直的，削成斜的。
开闸那 0.9 秒，凉沟这边闸前还放着关闸的那张（板缝漏下来的水砸在木头上，木头在 5440 齐刷刷断掉）：另出一张 水道_闸前_落，和开着的时候同一片水，开闸第 0 拍就换上（sand_lg.json 的 turning）。
水线底下的那一截，原来在 x 5440 让凉沟的水面盖住、切成一条竖边。现在在 5440 往左就一缕一缕收掉，底下露的是平时的水，和右边本来就接着。
石头在哪由 sand_lg_an/main.png 上那条缝（拼缝_石沿右端.py 画的）定。渠闸.py 交 以后删掉存样，再跑这个。
别跑 planets/tools/anqu_new.py：它会把 anqu/ 里不归它管的 浅滩、白鱼 删掉。尺寸这里直接写进 sand_qu_new.json。"""
import json, math, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
from 拼缝_石沿右端 import 根, 低
旧 = 根 / 'docs/连接处/旧图/8_砂岩星拼缝/水闸水面'; 稿 = 'art/sand_town/逆光/暗渠/水闸/'; 游 = 'planets/art/newlook/anqu/'; 位 = 稿 + '位置.json'; 表 = 'planets/data/maps/sand_qu_new.json'
DX, DY = 640, -1960                                                           # 整张暗渠 → 世界
左, 右 = 5440, 5488                                                           # 凉沟的水从哪起；石头右端外头第一格（那条缝）
脚 = -1198                                                                    # 石头脚下的水线

def 存样(p):
    q = 旧 / p
    if not q.exists(): q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(根 / p, q)
    return np.array(Image.open(q).convert('RGBA'))
def 写(p, a):
    now = np.array(Image.open(根 / p).convert('RGBA'))
    if now.shape != a.shape or not np.array_equal(now, a): Image.fromarray(a).save(根 / p)
def 噪(v, s): i = math.floor(v); f = v - i; f = f * f * (3 - 2 * f); r = lambda n: math.sin(n * 127.1 + s * 311.7) * 43758.5453 % 1; return r(i) * (1 - f) + r(i + 1) * f

def 收左(a, x0, y0, k):
    """水线底下：5440 往左几格起，一行一行长短不一地收掉。两三行一缕，跟着拍子慢慢挪"""
    for j in range(max(脚 - y0, 0), a.shape[0]):
        行 = j + y0 - 脚; n = max(2 + 26 * 噪(行 / 2.3 + 5, 3) ** 1.3, (5, 9, 14, 18, 23, 21, 25, 20, 14, 8)[行] if 行 < 10 else 0) + 3 * math.sin(2 * math.pi * k / 8 + 行 * .9)
        a[j, max(0, round(左 - max(n, 1)) - x0):max(0, min(左 - x0, a.shape[1])) , 3] = 0
    a[a[..., 3] == 0] = 0

def 收右(a, x0, y0, k):
    """石头正面那几行：铺到石头右端，水面从那头矮下去。a 已经加宽"""
    n = 脚 - y0; w = 右 - 左; 源 = a[:n, 左 - x0:].copy(); 宽 = 5478 - 左      # 原来画到 5477
    for x in range(w):
        c = 源[:, min(int(x * 宽 / w), 宽 - 1)]; 高 = next((n - j for j in range(n) if c[j, 3]), 0)
        到 = [w - 8 - 1.6 * math.sin(2 * math.pi * k / 8), w - 18 - 2.4 * math.sin(2 * math.pi * k / 8 + 1.1), w - 31 - 3 * math.sin(2 * math.pi * k / 8 + 2.3)]      # 高 2、3、4 格的水各到哪一列
        限 = 1 + sum(x < v for v in 到); 沉 = max(高 - 限, 0); a[:n, 左 - x0 + x] = 0; a[沉:n, 左 - x0 + x] = c[:n - 沉]
        if x >= w - 11:                                                        # 挨着石头角，白沫压成水面那条线的颜色，不留一截亮头
            v = a[:n, 左 - x0 + x]; 亮 = v[..., :3].astype(float) @ [.3, .59, .11]; m = (v[..., 3] > 0) & (亮 > 78); t = .75 if x < w - 8 else .5 if x < w - 4 else .3
            v[m, :3] = np.round(v[m, :3] * t + np.array([38, 61, 39]) * (1 - t))

def 水(a, x0, y0, k):
    b = np.zeros((a.shape[0], 右 - x0, 4), np.uint8); b[:, :a.shape[1]] = a; 收右(b, x0, y0, k); b[脚 - y0:, 左 - x0:] = 0; 收左(b, x0, y0, k); return b

def 斜(a, x0, y0, 每行):
    """右边是直的那几拍，从水线往上一行让一点"""
    for j in range(max(脚 - y0, 0)):
        上 = 脚 - 1 - y0 - j; r = 每行(上)
        if r is not None: a[j, max(round(r) + 1 - x0, 0):] = 0
def 直(a, x0, y0):
    e = [np.flatnonzero(a[脚 - 1 - y0 - u, :, 3])[-1] if 0 <= 脚 - 1 - y0 - u < a.shape[0] and a[脚 - 1 - y0 - u, :, 3].any() else -99 - 9 * u for u in range(8)]
    return e[0] + x0 > 5464 and max(e[:7]) - min(e[:7]) <= 3

if __name__ == '__main__':
    J = json.loads((旧 / 位).read_text()) if (存样位 := 旧 / 位).exists() else None
    if J is None: 存样位.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(根 / 位, 存样位); J = json.loads(存样位.read_text())
    今 = json.loads((根 / 位).read_text()); D = json.loads((根 / 表).read_text())
    for 名 in ('涨水', '退水'):
        q = J[名]; x0, y0 = q['x'] + DX, q['y'] + DY; 组 = [水(存样(f'{稿}{名}_{k:02d}.png'), x0, y0, k) for k in range(q['帧'])]
        for k, a in enumerate(组): 写(f'{稿}{名}_{k:02d}.png', a)
        存样(f'{游}{名}.png'); 写(f'{游}{名}.png', np.vstack(组)); 今[名]['宽'] = D['sluice']['pics'][名]['size'][0] = 组[0].shape[1]
    组 = []
    for k, (x, y) in enumerate(J['浪头']['左上角']):
        a = 存样(f'{稿}浪头_{k:02d}.png').copy(); 收左(a, x + DX, y + DY, k)
        if k in (0, 1): 斜(a, x + DX, y + DY, lambda u: (5477, 5473, 5467)[u] if u < 3 - (k == 0) else None)      # 浪头后头那截深水，原来也停在 5477
        a[max(脚 - y - DY, 0):, max(左 - x - DX, 0):] = 0; 写(f'{稿}浪头_{k:02d}.png', a); 组.append(a)
    存样(f'{游}浪头.png'); 写(f'{游}浪头.png', np.vstack(组))
    q = J['喷']; 组 = []; 削 = []
    for k in range(q['帧']):
        a = 存样(f'{稿}喷_{k:02d}.png').copy()
        收左(a, q['x'] + DX, q['y'] + DY, k); a[max(脚 - q['y'] - DY, 0):, 左 - q['x'] - DX:] = 0
        if k == 0 or 直(a, q['x'] + DX, q['y'] + DY): 斜(a, q['x'] + DX, q['y'] + DY, lambda u: 5470 - 2.4 * u if k == 0 else 5473 - .22 * u - .16 * u * u + 1.2 * math.sin(u * 1.3 + k) if u < 9 else None); 削.append(k + 1)
        写(f'{稿}喷_{k:02d}.png', a); 组.append(a)
    存样(f'{游}喷.png'); 写(f'{游}喷.png', np.vstack(组))
    # 开闸时闸前那一条
    面 = np.array(Image.open(根 / 'planets/art/newlook/lianggou/水道_水面.png').convert('RGBA')); 组 = []
    for k in range(8):
        a = np.zeros((55, 48, 4), np.uint8); c = 面[55 * k:55 * k + 55]; a[:, :40] = c[:, :40]
        for i, r in enumerate(低): a[5 + i, 40:r] = c[5 + i, 40:r]
        组.append(a); Image.fromarray(a).save(根 / f'art/sand_town/凉沟/细缝/水道/水道_闸前_落_{k}.png')
    Image.fromarray(np.vstack(组)).save(根 / 'planets/art/newlook/lianggou/水道_闸前_落.png')
    文 = json.dumps(今, ensure_ascii=False, indent=1)
    if 文 != (根 / 位).read_text(): (根 / 位).write_text(文)
    文 = json.dumps(D, ensure_ascii=False, indent=1) + '\n'
    if 文 != (根 / 表).read_text(): (根 / 表).write_text(文)
    print('涨水、退水宽', 今['涨水']['宽'], 今['退水']['宽'], '；喷削斜的几拍', 削)
