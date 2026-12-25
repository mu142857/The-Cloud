"""早饭锅灶、烤饼炉的火和热气：炉口里的火 8 格、热气 16 格，每格 0.1 秒，头尾接得上。整图（摊子近看.py）里炉口是灭的，这几条叠上去才有火，摊子收了一起收。
火用 会动/火.py 的柴火，热气用 会动/底.py 的汽，和木廊面摊是一支笔。热气写 layer 烟，跟全星球那阵风歪。python3 -B 摊子的火.py → 摊子近看/火/*.png + 火.json"""
import sys, json; from pathlib import Path; import numpy as np; from PIL import Image
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / '会动')]
from 火 import 柴火, 拍, 碎; from 底 import 汽, 存, 块; from 摊子近看 import 出, 哪, 亮度, 读, 格
FO = 出 / '火'; 暗 = np.array([.70, .50, .48])          # 傍晚摊子本身乘的大概就是这么多，光圈照着它往上加
def 口在(o, 顶, 深, 亮从):
    """原图里黑的那块加黄的那块 = 炉口"""
    L = 亮度(o)[..., 0]; Y, _ = 格(o); 全 = o[..., 3] > 0; return 全 & (Y > 顶) & ((L < 深) | (L > .74) & (Y > 亮从))
def 火条(名, 图, 口, at, sd, 沿=None, **k):
    """白天一条、傍晚一条：炉口里火舌窜，炉口边上那圈砖跟着火大小亮一下。傍晚那条的光圈大一些"""
    a = 读(出 / f'{图}.png'); Y, X = 格(a); N = 8; v = 拍(N, sd); ys, xs = np.nonzero(口); cx, cy = xs.mean(), ys.max() - 1; 乱 = 碎(*口.shape, sd + 40, 6, 2); 出条 = []
    for 晚, when in ((0, k['白']), (1, k['晚'])):
        if not when: continue
        底图 = a.copy(); 底图[..., :3] = (a[..., :3] * (暗 if 晚 else 1)).astype(np.uint8); F = []
        for n in range(N):
            t = a.copy(); 柴火(t, 口, n, N, sd, v[n], 1, 晚); f = np.zeros_like(a); r = (13 if 晚 else 8) * (1 + .12 * v[n]); d = np.hypot(X - cx, (Y - cy) * 1.05) / r; g = np.floor(np.clip(1.35 - d + .12 * 乱, 0, 1) * 4 + .5) / 4 * (.80 if 晚 else .38) * (1 + .3 * v[n])
            z = (a[..., 3] > 0) & (g > .04) & ~口; q = 底图[..., :3] * (1 + .35 * g[..., None]) + np.array((92, 40, 8)) * g[..., None]; f[z, :3] = q.clip(0, 255)[z]; f[z, 3] = 255; f[口] = t[口]
            if 沿 is not None:          # 炉子顶上那道口：底下的火映上来，一截亮一截暗，来回走
                w = X - xs.min(); 热 = .5 + .5 * np.sin(w * .8 + n / N * 2 * np.pi) * np.cos(w * .37 - n / N * 2 * np.pi) + .25 * v[n]; 色 = np.array(((206, 112, 44), (240, 176, 84), (252, 226, 150)))[np.digitize(热, (.38, .66))]; 色 = np.where((Y < 1)[..., None], 色 * .82, 色); f[沿, :3] = 色[沿]; f[沿, 3] = 255
            F.append(f)
        出条.append(存(名 + ('_晚' if 晚 else ''), F, at, FO, layer='火', look='new', over=k['over'], when=when, sway=list(range(N)), start=0, **({'dusk': [1, 1, 1]} if 晚 else {})))
    return 出条
def 气条(名, at, 源, 大, 命, 粗, 盖, **k):
    """一缕缕热气，越高越散。只有两三档平色，不糊"""
    N = 16; W, HH = 大; D = [汽(n, N, HH, W, 源, 命, 粗) for n in range(N)]; Y = np.arange(HH)[:, None]; 高 = np.clip((盖 - Y) / 26, 0, 1); 条 = []
    for 晚, when in ((0, k['白']), (1, k['晚'])):
        if not when: continue
        F = []
        for d in D:
            f = np.zeros((HH, W, 4), np.uint8)
            for 阈, 色, 力 in ((.10, (232, 214, 194), 62), (.22, (240, 224, 204), 104), (.50 + .3 * 高, (250, 240, 222), 150)):
                z = (d > 阈) & (Y < 盖); f[z, :3] = np.array(色) * ((.90, .72, .66) if 晚 else (1, 1, 1)); f[z, 3] = 力 * (.85 if 晚 else 1)
            体 = f[..., 3] > 0; 孤 = 体 & ~(np.roll(体, 1, 0) | np.roll(体, -1, 0) | np.roll(体, 1, 1) | np.roll(体, -1, 1)); f[孤] = 0; F.append(f)
        条.append(存(名 + ('_晚' if 晚 else ''), F, at, FO, layer='烟', look='new', over=k['over'], when=when, sway=list(range(N)), start=0, **({'dusk': [1, 1, 1]} if 晚 else {})))
    return 条
if __name__ == '__main__':
    饭, 炉 = 读(哪('摊_桥头早饭_货')), 读(哪('烤饼的炉子')); 饭在 = (6210, 343); b = 块['sand_ji_s4']; 炉在 = (b[0] + 421, b[1] + 574); 层 = dict(over=['main', 7]); print('炉子在', 炉在); Y, X = 格(炉); J = []
    J += 火条('面摊_早饭灶火', '摊_桥头早饭_货', 口在(饭, 30, .27, 36), 饭在, 4, 白=['morning'], 晚=None, over=['main', 5])
    J += 火条('面摊_烤饼炉火', '烤饼的炉子', 口在(炉, 12, .18, 15), 炉在, 9, 沿=(炉[..., 3] > 0) & (亮度(炉)[..., 0] > .74) & (Y < 4), 白=['noon', 'afternoon'], 晚=['evening'], **层)
    # 锅口在图里第 14 行，三缕一大两小；炉口上只有薄薄两缕
    J += 气条('面摊_早饭热气', (饭在[0] - 12, 饭在[1] - 30), ((19.5, 43.6, 0., .95, 1.8), (26.5, 43.6, 2.6, .42, 3.0), (37., 43.6, 4.3, .62, 2.4)), (64, 45), 1.9, 1.1, 44, 白=['morning'], 晚=None, over=['main', 5])
    J += 气条('面摊_烤饼热气', (炉在[0] - 8, 炉在[1] - 26), ((17., 25.6, 1.0, .52, 1.8), (25.5, 25.6, 3.4, .30, 2.4)), (46, 27), 1.5, 1.05, 26, 白=['noon', 'afternoon'], 晚=['evening'], **层)
    (FO / '火.json').write_text(json.dumps(J, ensure_ascii=False, indent=1) + '\n'); [print(q['pic'], q['at'], q['size'], q['cells'], q['when']) for q in J]
