"""吊着的东西后头没有墙，拆下来会露一个洞。这里把墙补出来：从旁边挑一块花纹对得上的墙，整块搬过来（不抹、不拉长），边上接不上的那几格再挑。
读游戏里的大图，出 云/art/sand_town/补墙/<名>/：墙_N.png（只有补的那几格）、件_N.png（原来画着的那条，抠下来的）、位置.json（镇坐标，拴着的是哪一行）。
补的只有吊着的东西盖住的格子，别的一格不动。大图重出了，再跑一次。
python3 -B 补墙.py [只补哪处]       在项目根跑"""
import json, sys
import numpy as np
from pathlib import Path
from PIL import Image
G = Path('cloud_steam/art/newlook/areas'); 出 = Path('云/art/sand_town/补墙')
单 = dict(老窑井拱=dict(块='sand_yaopo', 层='cliff', at=(1440, -270), 条=[(1934, 508, 1943, 545), (1944, 503, 1952, 523), (1959, 495, 1973, 561), (2068, 508, 2077, 536), (2078, 517, 2089, 571)]))


def 是墙(c, 盘): return tuple(int(v) for v in c[:3]) in 盘
def 干(名, q):
    a = np.array(Image.open(G / q['块'] / f"{q['层']}.png").convert('RGBA')); X, Y = q['at']; H, W = a.shape[:2]; 遮 = np.zeros((H, W), bool); 框 = [(x0 - X, y0 - Y, x1 - X, y1 - Y) for x0, y0, x1, y1 in q['条']]
    近 = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in 框: 近[y0 - 20:y1 + 20, x0 - 30:x1 + 30] = True
    for x0, y0, x1, y1 in 框: 近[y0:y1, x0:x1] = False
    盘 = {tuple(int(v) for v in c) for c in a[近 & (a[..., 3] > 0)][:, :3]}
    每 = []
    for x0, y0, x1, y1 in 框:
        m = np.zeros((H, W), bool)
        for y in range(y0, y1):
            for x in range(x0, x1): m[y, x] = a[y, x, 3] > 0 and not 是墙(a[y, x], 盘)
        每.append(m); 遮 |= m
    b = a.copy(); d = 出 / 名; d.mkdir(parents=True, exist_ok=True); 表 = []
    for n, (m, (x0, y0, x1, y1)) in enumerate(zip(每, 框), 1):
        for ya in range(y0, y1, 16):                            # 一段一段搬，长的一条才跟得上墙上的明暗
            s = m.copy(); s[:ya] = False; s[ya + 16:] = False; ys, xs = np.nonzero(s)
            if not len(ys): continue
            边 = [(y + v, x + u) for y, x in zip(ys, xs) for v, u in ((0, 1), (0, -1), (1, 0), (-1, 0)) if not 遮[y + v, x + u] and a[y + v, x + u, 3]]; 边 = np.array(边); 好 = None
            for dy in range(-10, 11):
                for dx in range(-46, 47):
                    if abs(dx) < 5 and abs(dy) < 5: continue
                    v, u = ys + dy, xs + dx
                    if 遮[v, u].any() or not a[v, u, 3].all(): continue
                    e = 边 + (dy, dx)
                    if not a[e[:, 0], e[:, 1], 3].all(): continue
                    差 = np.abs(a[e[:, 0], e[:, 1], :3].astype(int) - a[边[:, 0], 边[:, 1], :3]).sum(1).mean() + (abs(dx) + abs(dy)) * .05
                    if 遮[e[:, 0], e[:, 1]].any(): 差 += 8
                    心 = a[v, u, :3].astype(int).sum(1); 差 += max(0, 心.max() - a[边[:, 0], 边[:, 1], :3].astype(int).sum(1).max()) * .3      # 别搬来一道比四周都亮的线
                    if 好 is None or 差 < 好[0]: 好 = (差, dy, dx)
            assert 好, (名, n, ya); b[ys, xs] = a[ys + 好[1], xs + 好[2]]; print(名, n, '段', ya + Y, '差 %.1f 搬自 %d,%d' % (好[0], 好[2], 好[1]))
        for y, x in zip(*np.nonzero(m)):                        # 搬来的两段接口上只有一格高的亮线、暗线，跟下头那格
            上, 中, 下 = (int(b[y + k, x, :3].sum()) for k in (-1, 0, 1))
            if b[y - 1, x, 3] and b[y + 1, x, 3] and (中 - 上 > 14 and 中 - 下 > 14): b[y, x] = b[y + 1, x]
        ys, xs = np.nonzero(m); l, t, r, u = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        for 头, 源 in (('墙', b), ('件', a)):
            o = np.zeros((u - t, r - l, 4), np.uint8); k = m[t:u, l:r]; o[k] = 源[t:u, l:r][k]; o[k, 3] = 255; Image.fromarray(o).save(d / f'{头}_{n}.png')
        表.append(dict(n=n, 墙=f'墙_{n}.png', 件=f'件_{n}.png', at=[int(l + X), int(t + Y)], size=[int(r - l), int(u - t)], 拴着的行=int(t + Y)))
    (d / '位置.json').write_text(json.dumps(dict(块=q['块'], 层=q['层'], 条=表), ensure_ascii=False, indent=1)); return a, b
# 又细又多、互相叉着的（一把根须）：按颜色抠，后头的墙每格跟最近的一格墙走（墙是横着一层层的，左右比上下近）
根色 = [(31, 2, 1), (44, 10, 6), (49, 15, 9), (50, 16, 10), (60, 25, 18), (63, 28, 20), (64, 29, 21), (67, 31, 23), (68, 32, 25), (77, 40, 31), (80, 43, 34), (82, 45, 35), (86, 48, 38), (87, 50, 40), (124, 83, 70), (127, 86, 73)]
须 = dict(暗渠枯树井=dict(块='sand_qu_x4', 层='cliff', at=(4240, -1400), 框=(5185, -1317, 5245, -1231)))
def 抠须(名, q):
    a = np.array(Image.open(G / q['块'] / f"{q['层']}.png").convert('RGBA')); X, Y = q['at']; x0, y0, x1, y1 = q['框']; x0 -= X; x1 -= X; y0 -= Y; y1 -= Y; c = a.astype(int); m = np.zeros(a.shape[:2], bool)
    for k in 根色: m |= np.abs(c[..., :3] - k).max(-1) <= 1
    m |= c[..., :3].sum(-1) < 40; m &= a[..., 3] > 0; 里 = np.zeros_like(m); 里[y0:y1, x0:x1] = True; m &= 里
    邻 = sum(np.roll(np.roll(m, v, 0), u, 1).astype(int) for v in (-1, 0, 1) for u in (-1, 0, 1)) - 1; m &= 邻 > 0      # 单独一格的是墙自己的花
    胀 = lambda z, n: 胀(z | np.roll(z, 1, 0) | np.roll(z, -1, 0) | np.roll(z, 1, 1) | np.roll(z, -1, 1), n - 1) if n else z
    for _ in range(3):                                         # 根边上染出来的亮边、黑点：挨着根，又和周围干净的墙差得多
        远 = (a[..., 3] > 0) & ~胀(m, 1); 加 = np.zeros_like(m)
        for y, x in zip(*np.nonzero(胀(m, 2) & 里 & ~m & (a[..., 3] > 0))):
            v = c[y - 2:y + 3, x - 7:x + 8, :3][远[y - 2:y + 3, x - 7:x + 8]]
            if len(v) > 8 and np.abs(c[y, x, :3] - v).sum(-1).min() > 16: 加[y, x] = True
        m |= 加
    m |= 胀(m, 3) & 里 & (c[..., :3].sum(-1) < 100) & (a[..., 3] > 0)              # 漏下的单个黑点
    for y, x in zip(*np.nonzero(m)):                             # 离大把远的零星几格不是根
        if m[y - 3:y + 4, x - 3:x + 4].sum() < 2: m[y, x] = False
    b = a.copy(); 净 = (a[..., 3] > 0) & ~m; 净[:y0, x0:x1] = False                    # 不从树干上借颜色
    for y, x in zip(*np.nonzero(m)):
        好 = min(((abs(u) + abs(v) * 1.9 + (.3 if u < 0 else 0), v, u) for v in range(-5, 6) for u in range(-12, 13) if 净[y + v, x + u])); b[y, x] = a[y + 好[1], x + 好[2]]
    m[:y0 + 30, x1 - 6:] = False                                # 右上角两格是墙，不是根
    ys, xs = np.nonzero(m); l, t, r, d_ = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1; d = 出 / 名; d.mkdir(parents=True, exist_ok=True)
    for 头, 源 in (('墙', b), ('件', a)): o = np.zeros((d_ - t, r - l, 4), np.uint8); k = m[t:d_, l:r]; o[k] = 源[t:d_, l:r][k]; Image.fromarray(o).save(d / f'{头}_1.png')
    (d / '位置.json').write_text(json.dumps(dict(块=q['块'], 层=q['层'], 条=[dict(n=1, 墙='墙_1.png', 件='件_1.png', at=[int(l + X), int(t + Y)], size=[int(r - l), int(d_ - t)], 拴着的行=int(t + Y))]), ensure_ascii=False, indent=1)); print(名, int(m.sum()), '格', int(l + X), int(t + Y), int(r - l), int(d_ - t)); return a, b
if __name__ == '__main__':
    要 = sys.argv[1:]
    for 名, q in 单.items():
        if not 要 or 名 in 要: 干(名, q)
    for 名, q in 须.items():
        if not 要 or 名 in 要: 抠须(名, q)
