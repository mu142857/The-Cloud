"""暗渠两道窄光（配 sand-key 的铜盘、老窖）：岩檐裂缝漏下来打在铜盘上的一道、老窖洞口往外漏的一小片，叠亮的；还有铜盘底下水里的碎光，八帧。
python3 -B 暗渠窄光.py      出 云/art/sand_town/暗渠窄光/ 窄光_x2.png、窄光_x3.png、铜盘碎光_动.png、件.json；坐标是世界坐标。给 sand-key 的图拼看样：看.py 在同一个函数里"""
import json; from pathlib import Path; import numpy as np; from PIL import Image
出 = Path(__file__).resolve().parents[3] / 'art/sand_town/暗渠窄光'; 盘 = np.array([2008., -1165.]); 缝 = np.array([1960., -1268.]); 地 = -1127; 水 = -1119
级 = np.array([(0, 0, 0), (26, 18, 10), (46, 34, 19), (66, 49, 27), (86, 64, 35), (128, 98, 56), (176, 142, 88)])      # 和暗渠别的光柱一套颜色
毛 = lambda X, Y, s: 1.3 * np.sin(X * .31 + Y * .13 + s) + 1.1 * np.sin(Y * .37 - X * .09 + s * 2) + .7 * np.sin(X * .9 + s)
def 格(box): x, y, w, h = box; Y, X = np.mgrid[y:y + h, x:x + w]; return X.astype(float), Y.astype(float)
def 一道():
    box = (1936, -1286, 112, 166); X, Y = 格(box); 向 = 盘 - 缝; 长 = np.hypot(*向); u = 向 / 长; t = ((X - 缝[0]) * u[0] + (Y - 缝[1]) * u[1]) / 长; d = -(X - 缝[0]) * u[1] + (Y - 缝[1]) * u[0]
    宽 = 1.6 + 7.4 * np.clip(t, 0, 1.2); 边 = np.abs(d) + .28 * 毛(X * 0 + Y * .35, Y, 1.); L = np.zeros(X.shape, int); 在 = (t > .0) & (t < 1.02) & (Y > 缝[1] - 2)
    L[在 & (边 < 宽 + 4)] = 1; L[在 & (边 < 宽)] = 2; L[在 & (边 < 宽 * .72)] = 3; L[在 & (np.abs(d + 宽 * .12) < 宽 * .3)] = 4
    折 = 缝[1] - 3 + np.interp(X, [1949, 1953, 1957, 1960, 1964, 1968, 1973], [-5, -1, -3, 1, 2, 6, 5]); 粗 = np.interp(X, [1949, 1956, 1961, 1966, 1973], [.4, 1.1, 1.9, 1.2, .4]); 离 = np.abs(Y - 折)
    L[(离 < 粗 + 2.6) & (X > 1950) & (X < 1972) & (L < 2)] = 1; L[(离 < 粗) & (X >= 1949) & (X <= 1973)] = 4; L[(离 < 粗 * .55) & (X > 1955) & (X < 1967)] = 5      # 裂缝自己：横着歪歪扭扭一条，当中宽两头细，石头沿上沾一点
    r = ((X - 盘[0] - 9) / (15 + .8 * 毛(X, Y, 2))) ** 2 + ((Y - 地 - .5) / 2.6) ** 2; 斑 = (Y >= 地 - 1) & (Y <= 地 + 3); L[斑 & (r < 1)] = 5; L[斑 & (r < .35)] = 6; L[(r < 2.6) & (r >= 1) & (Y >= 地 - 2) & (Y <= 地 + 4)] = 2
    return box, 级[L].astype(np.uint8)
def 一片():
    box = (3104, -1204, 92, 72); X, Y = 格(box); 口 = np.array([3149., -1149.]); k = np.clip((Y - 口[1]) / 14, 0, 1); 半 = 17 + 13 * k; 断 = np.sin(X * .21 + np.floor(Y / 2) * 2.3) + .7 * np.sin(X * .47 - np.floor(Y / 2) * 1.1); d = np.abs(X - 口[0] - 3 * k) - 半
    L = np.zeros(X.shape, int); 下 = (Y >= 口[1] - 1) & (Y <= -1133); L[下 & (d < 6 + 断 * 3)] = 1; L[下 & (d < 断 * 3)] = 2; L[下 & (d < -7 + 断 * 3)] = 3; L[下 & (d < -13 + 断 * 3) & (k < .75)] = 4
    r = np.hypot((X - 3149) / 1.05, Y + 1170) + 毛(X, Y, 5); L[(L == 0) & (Y < 口[1]) & (r > 21) & (r < 27)] = 1                                        # 洞口一圈砖沾上一点
    return box, 级[L].astype(np.uint8)
def 碎光():
    W, H = 64, 22; 帧 = []
    for f in range(8):
        a = np.zeros((H, W, 3), np.uint8)
        for i, (y, x, w, c) in enumerate(((1, 30, 17, 5), (3, 25, 11, 4), (5, 35, 13, 5), (8, 27, 9, 4), (11, 37, 11, 3), (14, 31, 7, 3), (18, 35, 6, 2))):
            p = 2 * np.pi * (f / 8 + i * .37); 长 = max(0, round(w * (.62 + .38 * np.sin(p)))); x0 = round(x + 2.4 * np.sin(p + 1.1) - 长 / 2); a[y, max(0, x0):x0 + 长] = 级[c]
            if 长 > 8 and np.sin(p) > .2: a[y, x0 + 长 // 3:x0 + 长 // 3 + 2] = 0; a[y + 1, x0 + 长 // 2:x0 + 长 // 2 + 3] = 级[max(c - 2, 1)]
        帧.append(a)
    return (1984, 水, W, H), 帧
if __name__ == '__main__':
    出.mkdir(parents=True, exist_ok=True); 件 = {'_说明': '街影/暗渠窄光.py 出的。光柱 = 加进 taowa.json 那一块的「光柱」里；波光 = 加进 sand_jing.json 的 wide，跟在「水_x2_0」后面。原图八格竖着摞，游戏按横排切：jing_make.py 会转成横排、裁紧，图名 铜盘碎光_动_0.png。keep 不能少，不写会被当成光柱，太阳光一接手就不画', '光柱': {}, '波光': []}
    for n, (b, a) in (('x2', 一道()), ('x3', 一片())): Image.fromarray(np.dstack([a, np.where(a.any(-1), 255, 0).astype(np.uint8)])).save(出 / f'窄光_{n}.png', optimize=True); 件['光柱'][f'sand_qu_{n}'] = {'图': f'云/art/sand_town/暗渠窄光/窄光_{n}.png', '在': list(b[:2])}
    b, z = 碎光(); a = np.concatenate(z); Image.fromarray(np.dstack([a, np.where(a.any(-1), 255, 0).astype(np.uint8)])).save(出 / '铜盘碎光_动.png', optimize=True)
    件['波光'].append({'layer': '波光', 'pic': 'res://planets/art/jing/新/渠/铜盘碎光_动.png', 'at': list(b[:2]), 'size': list(b[2:]), 'cells': 8, 'over': ['main', 7], 'look': 'new', 'add': True, 'keep': True}); (出 / '件.json').write_text(json.dumps(件, ensure_ascii=False, indent=1))
