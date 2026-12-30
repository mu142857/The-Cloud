"""拼缝_开闸第一拍.py  把「漏水」那一张拆开，开闸的头一秒各有各的去处（scripts/sluice.gd 的 _ebb 画）。
python3 -B 拼缝_开闸第一拍.py    只读 漏水、水道_闸前、水道_闸前_落，写两张新的：
  余_水  八格循环，漏下来的水和水花，和「漏水」同一拍。开闸时从上往下断，水花一行行收短
  余_石  板前露出来的泥和石头，开闸时一格 50 毫秒，从底下一行一行没进水里，水边带一点亮
两张叠起来和关着闸的画面一格不差（底下自己核对）。x 5440 往左是 漏水 里的，往右水线底下是凉沟 水道_闸前 里的，两边本来就差四行，不动它。
漏水、水道_闸前 重画过就再跑一遍；跑在 拼缝_石沿右端.py、拼缝_水闸水面.py 后头。"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
from 拼缝_石沿右端 import 根
稿 = 'art/sand_town/逆光/暗渠/水闸/'; 游 = 'planets/art/newlook/'; 位 = 稿 + '位置.json'; 表 = 'planets/data/maps/sand_qu_new.json'
DX, DY = 640, -1960; X0, X1, Y0, Y1 = 5366, 5478, -1255, -1180; W, H = X1 - X0, Y1 - Y0; 界, 脚 = 5440, -1198
格 = 14                                                                       # 余_石 几格，一格 50 毫秒
读 = lambda p: np.array(Image.open(根 / p).convert('RGBA')).astype(int)

def 关着():
    """这一块关着闸时八拍的样子，去掉岸上那两丛叶子"""
    漏 = 读(游 + 'anqu/漏水.png').reshape(8, 96, 440, 4); 前 = 读(游 + 'lianggou/水道_闸前.png').reshape(8, 55, 48, 4); 落 = 读(游 + 'lianggou/水道_闸前_落.png').reshape(8, 55, 48, 4)
    F = np.zeros((8, H, W, 4), int)
    for k in range(8):
        F[k] = 漏[k, Y0 + 1255:Y1 + 1255, X0 - 5260:X1 - 5260]
        F[k, -1215 - Y0:-1208 - Y0, 5445 - X0:] = 0                          # 岸上的叶子另外画
        F[k, 脚 - Y0:, 界 - X0:] = 0; q = 前[k].copy(); q[(前[k] == 落[k]).all(-1)] = 0
        n = X1 - 界; F[k, 脚 - Y0:, 界 - X0:] = q[脚 + 1203:Y1 + 1203, :n]
    return F

def 分(F):
    """石头 = 泥和石头的颜色。水花老盖着的地方，照同一行左右最近的石头补上"""
    红 = (F[..., 3] > 0) & (F[..., 0] > F[..., 1] * 1.3) & (F[..., 0] > 25); 石 = np.zeros((H, W, 4), int)
    for y in range(-1196 - Y0, H):
        for x in range(5405 - X0, W):
            c = [tuple(F[k, y, x]) for k in range(8) if 红[k, y, x]]
            if c: 石[y, x] = max(set(c), key=c.count)
    for a, b in ((0, 界 - X0), (界 - X0, W)):                                  # 两边各补各的
        for y in range(H):
            xs = np.flatnonzero(石[y, a:b, 3]) + a
            if len(xs) < 2: continue
            for x in range(xs[0], xs[-1]):
                if not 石[y, x, 3]: 石[y, x] = 石[y, xs[np.argmin(abs(xs - x))]]
    水 = F.copy(); 水[(F == 石).all(-1)] = 0
    有 = F[..., 3] > 0
    露 = (石[..., 3] > 0) & ~有.all(0)                                         # 补出来的不许比关着的时候多
    石[露] = 0; 水 = F.copy(); 水[(F == 石).all(-1)] = 0
    for k in range(8): z = 石.copy(); m = 水[k, ..., 3] > 0; z[m] = 水[k][m]; assert (z == F[k]).all(), ('拆开叠回去不一样', k)
    return 石, 水

def 没(石):
    """从底下往上没。两边各从自己的底起，同一时候没完"""
    out = [石.copy()]
    for c in range(1, 格):
        a = np.zeros_like(石)
        for l, r in ((0, 界 - X0), (界 - X0, W)):
            ys = np.flatnonzero(石[:, l:r, 3].any(1)); 顶, 底 = ys[0], ys[-1]; 高 = 底 + 1 - (底 + 1 - 顶) * c / (格 - 2)
            for x in range(l, r):
                L = round(高 + .7 * math.sin((x + X0) * .43 + c * 1.1)); 列 = 石[:, x].copy(); 有 = np.flatnonzero(列[:, 3])
                if not len(有): continue
                a[:max(L, 0), x] = 列[:max(L, 0)]
                if 有[0] < L <= 有[-1] + 1 and L < H:                              # 水碰到石头的地方：上头一格湿了暗一点，水边一格亮
                    if a[L - 1, x, 3]: a[L - 1, x, :3] = np.round(a[L - 1, x, :3] * .8)
                    n = math.sin((x + X0) * .31 - c * .9) + .5 * math.sin((x + X0) * .83 + c * 1.7)
                    a[L, x] = (*((150, 152, 124) if n > .75 else (84, 104, 78) if n > -.5 else (38, 61, 39)), 255)
                elif L <= 有[0] and 有[0] - L <= 1 and c < 格 - 1:                 # 刚没过顶，水面上还留一道，跟着断开
                    n = math.sin((x + X0) * .31 - c * .9)
                    if n > .1: a[有[0], x] = (*((84, 104, 78) if n > .7 else (38, 61, 39)), 255)
        out.append(a)
    out[-1][:] = 0
    return out

if __name__ == '__main__':
    石, 水 = 分(关着()); 组 = {'余_水': list(水), '余_石': 没(石)}
    今 = json.loads((根 / 位).read_text()); D = json.loads((根 / 表).read_text())
    for 名, fs in 组.items():
        for k, a in enumerate(fs): Image.fromarray(a.astype(np.uint8)).save(根 / f'{稿}{名}_{k:02d}.png')
        Image.fromarray(np.vstack(fs).astype(np.uint8)).save(根 / f'{游}anqu/{名}.png')
        今[名] = dict(x=X0 - DX, y=Y0 - DY, 宽=W, 高=H, 帧=len(fs), 毫秒=100 if 名 == '余_水' else 50, 放法='sluice.gd 的 _ebb 画', 什么时候='开闸的头一秒，漏水整张藏掉以后')
        D['sluice']['pics'][名] = dict(pic=f'res://planets/art/newlook/anqu/{名}.png', cells=len(fs), size=[W, H], at=[X0 - DX, Y0 - DY])
    for p, t in ((位, json.dumps(今, ensure_ascii=False, indent=1)), (表, json.dumps(D, ensure_ascii=False, indent=1) + '\n')):
        if t != (根 / p).read_text(): (根 / p).write_text(t)
    print('石头', int((石[..., 3] > 0).sum()), '格；每格剩', [int((a[..., 3] > 0).sum()) for a in 组['余_石']])
