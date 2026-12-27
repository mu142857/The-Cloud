"""第 8 轮：渠下06 铜盘把那道窄光反出去（sand-key，12-25，主对话定的「窄光落水」）。网脚后头的墙上映一片晃着的亮斑，网的下沿就分出来了；水面上从盘子底下往右下散一路碎光，八帧。
颜色、画法照 sand-light 的 街影/暗渠窄光.py，都是叠亮的；窄光本身（照到盘子上那道、盘子底下那个圆斑）是他的，不动。墙和水一格没提亮。
python3 -B 第八轮_反光.py      写 第8轮/墙上反光_动.png、水路碎光_动.png（八格横排）、位置.json 的「渠下06」"""
import sys, json; from pathlib import Path; sys.dont_write_bytecode = True
这 = Path(__file__).resolve(); 根 = 这.parents[4]; 出 = 根 / '云/art/sand_town/最不像壁纸/第8轮'
import numpy as np; from PIL import Image
级 = np.array([(0, 0, 0), (26, 18, 10), (46, 34, 19), (66, 49, 27), (86, 64, 35), (128, 98, 56), (176, 142, 88)], np.uint8); 格数 = 8
墙框, 水框 = (2076, -1248, 236, 66), (2008, -1112, 196, 34)
def 墙上():      # 一条条分开的亮斑，像水光映在墙上：缝里露出原来的墙，离盘子越远越短越稀，四边参差着淡掉（sand-light 看过第一版提的）
    x, y, w, h = 墙框; Y, X = np.mgrid[y:y + h, x:x + w].astype(float); g = np.random.default_rng(8812); 条 = []
    for 行 in range(9):
        t = -.12 + g.uniform(0, .14)
        while t < 1:
            长 = (30 - 17 * t) * g.uniform(.6, 1.25); 高 = (行 - 4) * (4.3 - 1.0 * t) + g.uniform(-1.1, 1.1); 心 = 1.05 - abs(行 - 4) / 4.6 - .40 * t
            if t > 0 and g.random() < .62 + .6 * 心: 条.append((2098 + 176 * t, 高, 长, max(1.2, (2.6 - 1.0 * t) * g.uniform(.75, 1.15)), 心, g.uniform(0, 6.283), g.uniform(-.10, .10)))
            t += (长 + g.uniform(3, 9) + 9 * t) / 176
    帧 = []
    for f in range(格数):
        p = 2 * np.pi * f / 格数; L = np.zeros(X.shape, int)
        for cx, 高, 长, 厚, 心, 相, 歪 in 条:
            s = np.sin(p + 相); 半 = 长 / 2 * (.82 + .26 * s); dx = X - cx - 2.2 * np.sin(p + 相 + 1.1); u = dx / 半; u0 = (X - 2192) / 108; 脊 = -1216 - 9 * u0 + 高 + 歪 * dx + 1.5 * np.sin(dx * .17 + 相 + .6 * s) ; r = np.abs(u) ** 2.2 + ((Y - 脊) / 厚) ** 2 + .22 * np.sin(X * .9 + 相)
            级_ = 1 + (心 > .14) + (心 > .42); L = np.maximum(L, np.where(r < 1, 级_, 0))
            if 心 > .56: L = np.maximum(L, np.where((np.abs(u + .1) < .55) & (np.abs(Y - 脊) < .6), 4 + (心 > .82 and s > -.2), 0))
        帧.append(L)
    return 帧
def 水路():      # 碎光：近盘子的长而密，越往右下越短越稀
    x, y, w, h = 水框; g = np.random.default_rng(8801); 点 = []
    for i in range(34):
        t = (i / 33) ** .85; 点.append((14 + 160 * t + g.uniform(-9, 9), 1 + 26 * t + g.uniform(-2.4, 2.4), 13 - 8.5 * t + g.uniform(-2, 2.5), 5 - 2.2 * t + g.uniform(-.7, .6), g.uniform(0, 6.283)))
    帧 = []
    for f in range(格数):
        L = np.zeros((h, w), int); p = 2 * np.pi * f / 格数
        for cx, cy, 长, 亮, 相 in 点:
            s = np.sin(p + 相); n = int(round(长 * (.62 + .42 * s))); yy = int(round(cy)); x0 = int(round(cx + 1.8 * np.sin(p + 相 + 1.2) - n / 2))
            if n < 2 or not 0 <= yy < h - 1: continue
            a, b = max(x0, 0), min(x0 + n, w); c = int(np.clip(round(亮 + .5 * s), 2, 5)); L[yy, a:b] = np.maximum(L[yy, a:b], c)
            if n > 8 and s > .1: L[yy, a + n // 3:a + n // 3 + 2] = 0
            if n > 6: L[yy + 1, a + n // 2:min(a + n // 2 + 3, w)] = max(c - 2, 1)
        帧.append(L)
    return 帧
if __name__ == '__main__':
    出.mkdir(exist_ok=True); 条 = []
    for 名, 框, 帧 in (('墙上反光_动', 墙框, 墙上()), ('水路碎光_动', 水框, 水路())):
        a = 级[np.concatenate(帧, 1)]; Image.fromarray(np.dstack([a, np.where(a.any(-1), 255, 0).astype(np.uint8)])).save(出 / f'{名}.png', optimize=True)
        条.append({'layer': '波光', 'pic': f'res://planets/art/jing/新/渠/{名}.png', 'at': list(框[:2]), 'size': list(框[2:]), 'cells': 格数, 'over': ['cliff', 1] if '墙' in 名 else ['main', 7], 'look': 'new', 'sway': list(range(格数)), 'start': 0, 'add': True, 'keep': True}); print(名, a.shape, '动', [int((帧[i] != 帧[i - 1]).sum()) for i in range(3)])
    位 = 出 / '位置.json'; J = json.loads(位.read_text()) if 位.exists() else {}; J['渠下06'] = 条; 位.write_text(json.dumps(J, ensure_ascii=False, indent=1))
