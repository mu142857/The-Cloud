"""傍晚收摊四张小图（sand-things，做法见 docs/砂岩星球/做法_收摊三样.md）：桌上倒扣两张凳子、大缸小缸各盖一顶草盖、坯收成一垛盖草席。
  python3 -B 收摊三样.py 画        → 云/planets/art/newlook/areas/<块>/props/*_收.png，在原来那张上头改的，底边对齐
  python3 -B 收摊三样.py 拍 夹 时段  → 夹/收_街_时段.png、收_晒_时段.png，要拍的数在内存里加，不动 sand_new.json"""
import sys, json, random, runpy, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
T = Path(__file__).resolve().parents[5] / '云/planets/tools' if (Path(__file__).resolve().parents[5] / '云/planets').exists() else Path(__file__).resolve().parents[4] / '云/planets/tools'
件 = T.parent / 'art/newlook/areas'; 街, 晒 = 件 / 'sand_huaishu/props', 件 / 'sand_shaichang/props'
光, 草亮, 草, 草暗, 草深 = (255, 236, 200), (206, 164, 108), (166, 122, 76), (128, 88, 56), (92, 58, 42)
盖光 = (210, 168, 112)      # 缸上草盖的亮边：傍晚那屏里不许比主角还亮
读 = lambda p: np.asarray(Image.open(p).convert('RGBA')).copy()
def 垫高(a, 宽, 高):      # 原图放到大一圈的空图里，左右居中，底边对齐
    o = np.zeros((高, 宽, 4), np.uint8); x = (宽 - a.shape[1]) // 2; o[高 - a.shape[0]:, x:x + a.shape[1]] = a; return o
def 点(o, x, y, c):
    if 0 <= x < o.shape[1] and 0 <= y < o.shape[0]: o[y, x] = (*c[:3], 255)
def 桌子():
    a = 读(街 / '面铺桌子.png'); a[:5] = 0; 顶, 下 = a[5, 2].copy(), a[6, 2].copy(); a[5, :] = 顶; a[6, :] = 下; a[6, 12:20] = a[7, 12]; a[5, 0] = a[5, 35] = 下; o = 垫高(a, 36, 30)
    凳 = 读(街 / '大坑的凳子.png'); 沿, 木, 腿亮, 腿暗 = tuple(凳[1, 2]), tuple(凳[2, 4]), tuple(凳[5, 2]), tuple(凳[5, 9])
    def 倒(x0, 底, 斜):      # 座面朝下贴着桌子，腿朝天；斜 = 每往右一格低多少
        落 = lambda x: 底 + round(斜 * x)
        for x in range(11): 点(o, x0 + x, 落(x), 木); 点(o, x0 + x, 落(x) - 1, 木 if x % 5 else 腿暗); 点(o, x0 + x, 落(x) - 2, 沿 if x not in (1, 2, 8, 9) else 腿亮)
        for k in range(7):      # 腿往外撇，迎着光的头上亮一点
            for x, c in ((1 - k // 4, 腿亮), (2 - k // 4, 腿暗), (8 + k // 4, 腿亮), (9 + k // 4, 腿暗)): 点(o, x0 + x - round(斜 * k), 落(x) - 3 - k, 光 if k == 6 else c)
        for x in range(3, 8): 点(o, x0 + x - round(斜 * 3), 落(x) - 5, 腿暗)      # 两条腿中间那根横撑
    倒(4, 14, 0); 倒(19, 12, .22); 点(o, 18, 14, 腿暗); 点(o, 19, 14, 腿暗); 点(o, 19, 13, 腿亮); 点(o, 18, 13, 腿亮); return o      # 歪的那张一头垫着块木楔
def 大缸():
    o = 垫高(读(街 / '大缸.png'), 30, 41); r = random.Random(4)
    for y, 半 in ((2, 5), (3, 9), (4, 12), (5, 14), (6, 15), (7, 15)):      # 一圈一圈编的草盖，中间鼓，沿上扎出草茬
        for x in range(15 - 半, 15 + 半):
            外 = abs(x - 14.5) / 15; c = 盖光 if y < 6 and (x < 15 - 半 + 3 or x >= 15 + 半 - 3 or y == 2) else 草亮 if (x * 3 + y * 5) % 7 < 2 else 草 if 外 < .55 else 草暗
            if y == 6: c = 草暗 if x % 4 else 草深
            if y == 7 and r.random() < .42: continue
            if y == 7: c = 草深 if x % 3 else 草暗
            点(o, x, y, c)
    for x in range(3, 27): o[8, x, :3] = (o[8, x, :3] * .72).astype(np.uint8)      # 盖沿压下来的影
    陶 = ((178, 92, 62), (132, 58, 42))
    for x, y, c in [(x, 1, 陶[0]) for x in range(10, 18)] + [(x, 2, 陶[1]) for x in range(11, 17)] + [(x, 0, 盖光) for x in range(12, 17)] + [(10, 0, 陶[0]), (17, 1, 陶[1])]: 点(o, x, y, c)
    return o
def 小缸():
    o = 垫高(读(街 / '小缸.png'), 26, 32); 口 = [x for x in range(26) if o[4, x, 3]]; 左, 右 = 口[0], 口[-1]
    for x in range(左 + 1, 右): 点(o, x, 4, (58, 32, 28))      # 盖子没盖严，缝里黑
    for x in range(左 - 2, 右 + 3):
        y = 5 - round((x - 左 + 2) * .24); 点(o, x, y - 1, 盖光 if (x + 1) % 6 else 草亮); 点(o, x, y, 草 if x % 3 else 草亮); 点(o, x, y + 1, 草深 if x % 2 else 草暗)
    点(o, 左 - 3, 6, 草暗); 点(o, 右 + 3, 2, 草亮); c = (左 + 右) // 2
    for x, y in ((c - 2, 0), (c - 1, 0), (c, 0), (c + 1, 0), (c - 2, 1), (c + 2, 1)): 点(o, x, y, 盖光 if y == 0 else 草)      # 提着的草圈
    return o
def 坯垛():
    原 = 读(晒 / '晒着的瓦坯一.png'); 色 = [tuple(int(v) for v in 原[6, 8, :3])]; o = np.zeros((26, 40, 4), np.uint8); 暗 = lambda c, k: tuple(int(v * k) for v in c)
    for 源, x0, y0, 宽, k0 in ((1, 2, 14, 35, 1.), (56, 5, 6, 30, .9)):      # 两层，都是原来那排斜靠着的坯，挤紧了
        片 = 原[2:12, 源:源 + 宽]
        for y in range(10):
            for x in range(宽):
                if 片[y, x, 3] and 片[y, x, :3].sum() < 560: 点(o, x0 + x, y0 + y, 暗(片[y, x], k0 * (1 - .22 * x / 宽) * (.72 if (x + y // 2) % 5 == 0 else .62 if y == 9 else 1)))
                elif y > 2: 点(o, x0 + x, y0 + y, 暗(色[0], .55))
    for x in range(1, 39): 点(o, x, 24, 暗(色[0], .82)); 点(o, x, 25, 暗(色[0], .6))      # 垫底的木板，整条压在地上；别改回一截一截的小脚，衬着亮天像点线
    for x, y in ((4, 14), (3, 15), (4, 15), (2, 16), (3, 16)): 点(o, x, y, 暗(色[0], .55))      # 下层左头那块坯的背面，不补的话草席底下漏一口天
    垂 = [7, 8, 8, 7, 6, 6, 5, 5, 5, 4, 5, 5, 4, 4, 5, 4, 5, 5, 4, 5, 5, 5, 6, 5, 6, 6, 7, 6, 7, 7, 8, 9, 9, 10]
    for i, 长 in enumerate(垂):      # 草席：搭在顶上，前沿耷拉下来，右边垂得长，两头扎着草茬
        x = 3 + i; 顶 = 5 + (2 if i < 1 or i > 32 else 1 if i < 4 or i > 28 or i in (12, 13, 14, 21) else 0)
        for k in range(长): c = 光 if k == 0 else 草暗 if (k + i // 6) % 3 == 0 else 草亮 if (i * 3 + k) % 7 == 0 else 草; 点(o, x, 顶 + k, 暗(c, 1 - .28 * i / 34) if k else c)
        点(o, x, 顶 + 长, 草深 if i % 3 else 草暗) if i % 4 != 1 else None
    for y, a, b in ((1, 28, 32), (2, 26, 34), (3, 25, 35), (4, 25, 36), (5, 25, 36), (6, 26, 35)):      # 压角的石头
        for x in range(a, b): 点(o, x, y, 光 if y == 1 or (y == 2 and x in (26, 27, 32, 33)) else (148, 122, 108) if x < 31 and y < 5 else (108, 84, 78))
    return o
全 = {'sand_huaishu': {'props': {n: {'when': ['morning', 'noon', 'afternoon']} for n in ('面铺桌子', '大坑的凳子', '二坑的凳子', '大缸', '小缸')}, 'more': [
    {'after': '面铺桌子', 'id': '面铺桌子_收', 'at': [292, 371], 'zone': 'street', 'carry': False, 'fades': 'mian', 'when': ['evening']}, {'after': '大缸', 'id': '大缸_收', 'at': [105, 360], 'zone': 'street', 'carry': False, 'fades': 'gang', 'when': ['evening']}, {'after': '小缸', 'id': '小缸_收', 'at': [137, 369], 'zone': 'street', 'carry': False, 'fades': 'gang', 'when': ['evening']}]},
    'sand_shaichang': {'props': {n: {'when': ['morning', 'noon', 'afternoon']} for n in ('晒着的瓦坯一', '晒着的瓦坯二')}, 'more': [{'after': '晒着的瓦坯二', 'id': '晒着的瓦坯_收', 'at': [1085, 254], 'zone': 'street', 'carry': False, 'when': ['evening']}]}}
def 叠(书):      # 加进 blocks；已经有的不重复加
    for b, f in 全.items():
        g = 书.setdefault(b, {}); [g.setdefault('props', {}).setdefault(n, {}).update(q) for n, q in f['props'].items()]; 有 = {m['id'] for m in g.get('more', [])}; g.setdefault('more', []).extend(m for m in f['more'] if m['id'] not in 有)
if __name__ == '__main__':
    if sys.argv[1] == '画':
        for p, a in ((街 / '面铺桌子_收.png', 桌子()), (街 / '大缸_收.png', 大缸()), (街 / '小缸_收.png', 小缸()), (晒 / '晒着的瓦坯_收.png', 坯垛())): Image.fromarray(a).save(p); print(p.name, a.shape[1::-1])
    elif len(sys.argv) == 4: [subprocess.run([sys.executable, '-B', __file__, *sys.argv[1:], n], check=True) for n in ('街', '晒')]
    else:
        夹, 时, n = sys.argv[2:]; sys.path.insert(0, str(T)); import fresh; 叠(fresh.FRESH); x, y = {'街': (20, 200), '晒': (960, -150)}[n]
        sys.argv = ['town_map.py', '屏', str(x), str(y), str(Path(夹) / f'收_{n}_{时}.png'), '--newlook', '--时段', 时]; runpy.run_path(str(T / 'town_map.py'), run_name='__main__')
