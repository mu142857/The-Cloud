"""暗渠 x 3994～4604 那段水面只露五行，她的倒影看不见。近处那道岸沿整条往下让 4 行（两头一格一格收回去），水跟着往下画 4 行；走路的高度、远处那边的岸都不动。
读 暗渠水/原样/sand_qu_x3、x4 的 水_0～7（逆光/暗渠/ 里那 16 张 12-25 已经换成这儿出的，换以前的留在 原样；游戏里的条图、傍晚的水光、倒影的遮罩都从这几张出，所以改在这儿）和游戏里的 main；
出 地上地下二/暗渠水/sand_qu_x3、x4/水_0～7.png（和原来一样大，换掉用）+ 地上地下二/近沿_暗渠.png（垫在 main 8 上头）。
python3 -B 暗渠水面.py      在项目根跑，要在 地上地下二.py 后面跑（往它的 件.json 里添一条）。原来那 16 张要是重出了，先盖进 原样/，跑这个，再拷回 逆光/暗渠/。"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path('cloud_steam/art'); 出 = Path('云/art/sand_town/地上地下二'); 源 = 出 / '暗渠水/原样'; 让 = 4; 甲, 乙 = 3994, 4604
块 = {3040: np.array(Image.open(R / 'newlook/areas/sand_qu_x3/main.png').convert('RGBA')), 4240: np.array(Image.open(R / 'newlook/areas/sand_qu_x4/main.png').convert('RGBA'))}
def 主(x, y): b = 3040 if x < 4240 else 4240; return 块[b][y + 1400, x - b]
路 = lambda x: np.interp(x, (3940, 4240, 4640), (-1174, -1180, -1188))
def d(x): return int(max(0, min(让, (x - 甲) // 9, (乙 - x) // 9)))
沿 = {}
for x in range(甲, 乙):
    y = int(路(x)) + 7
    while 主(x, y)[3] > 127: y += 1                           # 远岸的底
    t = y
    while 主(x, t)[3] <= 127 and t < y + 12: t += 1            # 近沿的顶
    沿[x] = t if t < y + 12 else None
print('近沿找不到的列', [x for x in 沿 if 沿[x] is None][:9], '水露几行', min(沿[x] - int(路(x)) - 10 for x in 沿 if 沿[x]), max(沿[x] - int(路(x)) - 10 for x in 沿 if 沿[x]))
# 岸沿
件 = np.zeros((60, 乙 - 甲, 4), np.uint8); Y0 = -1190
for x, t in 沿.items():
    k = d(x)
    if not t or not k: continue
    for y in range(t, t + 14):
        c = 主(x, y)
        if c[3] <= 127: break
        if y > t + 9 and (c[0] > 60 or c[0] > c[1] * 1.6): break      # 到柱子、到台阶了
        件[y + k - Y0, x - 甲] = c
ys, xs = np.nonzero(件[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; Image.fromarray(件[y0:y1, x0:x1]).save(出 / '近沿_暗渠.png')
J = [q for q in json.loads((出 / '件.json').read_text()) if q['名'] != '近沿_暗渠'] + [dict(名='近沿_暗渠', at=[int(甲 + x0), int(Y0 + y0)], size=[int(x1 - x0), int(y1 - y0)], over=['main', 8], 说='暗渠 3990～4610 近处的岸沿往下让 4 行，水面多露出来')]; (出 / '件.json').write_text(json.dumps(J, ensure_ascii=False, indent=1))
水纹 = [(4012, 15, 4), (4041, 34, 5), (4078, 11, 3), (4116, 47, 4), (4139, 13, 6), (4186, 25, 5), (4243, 19, 3), (4270, 56, 5), (4322, 12, 4), (4361, 31, 6), (4378, 17, 3), (4437, 42, 4), (4469, 14, 6), (4508, 22, 3), (4551, 37, 5), (4583, 13, 4)]      # 中间那列、多长、离远岸第几行；有疏有密
# 水：每一格都往下接，接的是旁边 41 列外同样深的水，不会拉成竖条
for b, (ax, ay) in (('sand_qu_x3', (3040, -1170)), ('sand_qu_x4', (4240, -1198))):
    (出 / '暗渠水' / b).mkdir(parents=True, exist_ok=True)
    for f in range(8):
        a = np.array(Image.open(源 / b / f'水_{f}.png').convert('RGBA')); o = a.copy(); 左, 右 = max(甲, ax), min(乙, ax + a.shape[1])
        for x in range(左, 右):
            t, k = 沿[x], d(x)
            if not t or not k: continue
            u = x + 41 if x + 41 < 右 - 36 else x - 41
            for i in range(-1, k + 1):                         # 原来贴着岸沿那行也换掉：它是岸沿的影子
                y = t + i; v = 沿[u] - 1 - (3, 1, 2, 0, 2, 1)[(i + 1) % 6] if 沿.get(u) else y - 4; c = a[v - ay, u - ax]
                if c[3] <= 127: c = a[t - 3 - ay, x - ax]
                o[y - ay, x - ax] = (*((c[:3] * .62).astype(int) if i == k else c[:3]), 255)      # 最底下一行是岸沿压在水上的影子
        for x in range(左, 右):                                 # 远岸压在水上的影子，一段深一段浅；水纹长短不一，八帧里左右慢慢挪一两格
            t, k = 沿[x], d(x)
            if not t: continue
            y = int(路(x)) + 7
            while 主(x, y)[3] > 127: y += 1
            底 = t + k - 1; 深 = 1 + (np.sin(x / 13.) + .7 * np.sin(x / 5.1 + 2) > .3); 挪 = 1.4 * np.sin(f / 8 * 2 * np.pi)
            for yy in range(y, 底 + 1):
                if a.shape[0] <= yy - ay or o[yy - ay, x - ax, 3] <= 127: continue
                z = (.56 if yy == y else .72) if yy < y + 深 else 1
                for cx, 长, 行 in 水纹:
                    if yy == y + 行 + (abs(x - cx) > 长 * .32) and abs(x - cx - 挪 * (1 if 行 % 2 else -1)) < 长 / 2: z = min(z, .58)
                if z < 1: o[yy - ay, x - ax, :3] = (o[yy - ay, x - ax, :3] * z).astype(int)
        Image.fromarray(o).save(出 / '暗渠水' / b / f'水_{f}.png')
    print(b, a.shape, '改了', int((a != o).any(-1).sum()), '格每帧')
