"""渠尾涨水的草图（sand-things）。四个时刻各一长条，镇坐标 660～1720。先用 暗渠整段/看.py --净 拍 700、1100、1400 三屏放进临时文件夹。
  python3 -B 渠尾涨水.py 底图夹"""
import sys, math; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont; import numpy as np
C = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(C / 'art/sand_town/主角/_design')); import hide_sim as HS
夹 = Path(sys.argv[1]); 存 = C / 'art/sand_town/大秤_小件/渠尾涨水'; 存.mkdir(parents=True, exist_ok=True)
左, 右, 上, 下 = 660, 1720, -1262, -1062; 东, 浪, 到 = 1524, 420, 7.0; 满 = -1133
底 = Image.new('RGBA', (右 - 左, 下 - 上))
for f, x, y in (('渠_660', 660, -1280), ('看_1600', 1400, -1330), ('看_1300', 1100, -1326), ('看_900', 700, -1323)): 底.paste(Image.open(夹 / f'{f}.png').convert('RGBA'), (x - 左, y - 上))
底 = np.array(底); 地 = lambda x: round(float(np.interp(x, [664, 1200, 1540, 1840], [-1118, -1122, -1126, -1129])))
r = np.random.default_rng(8); 水色 = [(22, 43, 38), (28, 53, 46), (38, 68, 58), (92, 118, 98), (196, 186, 150)]
石色 = [(38, 20, 20), (62, 34, 30), (84, 50, 41), (110, 70, 54), (150, 104, 76)]
def 墩(a, x0, x1, 高=22, 种=0):
    """旧的系船墩：两三层石头，一层比一层窄一点，顶上磨平了，水线底下长青苔"""
    q = np.random.default_rng(种); g = 地((x0 + x1) / 2) - 上 + 2; 顶 = g - 高 - 2
    for y in range(顶, g):
        层 = (y - 顶) * 3 // (g - 顶); 出 = [0, 2, 5][层] + (1 if q.random() < .3 else 0)
        for x in range(x0 - 出, x1 + 出):
            u = (x - x0 + 层 * 11) % 17; 缝 = u == 0 or (y - 顶) % ((g - 顶) // 3) == 0 and y > 顶 + 2; c = 石色[1 if 缝 else 4 if y == 顶 else 3 if y == 顶 + 1 else 2 if q.random() < .85 else 1]
            if y > g - 13 and not 缝 and q.random() < .55: c = (58, 62, 40) if q.random() < .7 else (78, 80, 48)
            a[y, x - 左] = (*c, 255)
def 水(a, 头, 抖=False, 满到=满):
    """头 = 浪头在哪（镇 x）；它东边的淹了"""
    H, W = a.shape[:2]
    for x in range(W):
        X = x + 左; g = 地(X) - 上
        if 头 is not None and X >= 头:
            d = X - 头; 顶 = 满到 - 上 - round(7 * math.exp(-d / 9)) + (1 if math.sin(X * .21) > .3 else 0)
            for y in range(顶, g + 44):
                k = y - 顶; c = 水色[4 if k == 0 and (d < 26 or r.random() < .2) else 3 if k <= 1 else 2 if r.random() < .12 else 1 if k < 8 else 0]; 透 = 1 if k <= 1 else .82 * min(1, max(0, (g + 44 - y) / 32))
                if d < 10 and k < 7 and r.random() < .5: c = 水色[4]
                a[y, x, :3] = a[y, x, :3] * (1 - 透) + np.array(c) * 透
        elif 抖:
            for y in range(g + 11, g + 38):
                if math.sin(y * 1.35 + math.sin(X * .13) * 1.2 + math.sin(X * .031 + y * .4) * 2) > .8 and math.sin(X * .09 + y * 2.3) + math.sin(X * .037 - y * 1.1) > .35: a[y, x, :3] = 水色[3 if r.random() < .75 else 4]
def 人(a, x, y, 朝=1, 跑=0, 斜=0):
    h = HS.Hero(lambda X, Y: Y >= y, x - 跑 * 60, y - 1, 朝); h.dir = 朝 if 跑 else 0
    for _ in range(24 if 跑 else 40): h.step(1 / 60)
    q = Image.fromarray(h.paint(.1))
    if 斜: q = q.rotate(斜, Image.NEAREST, center=(92, 88))
    im = Image.fromarray(a); X, Y = round(x - 92 - 左), y - 1 - 100 - 上; sx, sy = max(0, -X), max(0, -Y); im.alpha_composite(q.crop((sx, sy, q.width, q.height)), (max(X, 0), max(Y, 0))); a[:] = np.array(im)
def 蟹(a, x, y):
    for dx, dy, c in ((-2, 0, 2), (-1, -1, 3), (0, -1, 4), (1, -1, 3), (2, 0, 2), (0, 0, 2), (-1, 0, 2), (1, 0, 2), (-3, 1, 1), (3, 1, 1), (-3, -1, 3), (3, -1, 3)): a[y - 上 + dy - 1, x - 左 + dx, :3] = [(60, 24, 18), (112, 44, 28), (164, 68, 38), (206, 104, 58), (240, 160, 96)][c]
def 滴(a):
    for x in (742, 868, 1010, 1106, 1226, 1390, 1462, 1500):
        y = -1245 + (x * 7) % 70; a[y - 上:y - 上 + 4, x - 左, :3] = 水色[4]; a[y - 上 + 22:y - 上 + 24, x - 左, :3] = 水色[3]
def 幕(k):
    a = 底.copy(); 墩(a, 960, 990, 种=1); 墩(a, 1250, 1284, 种=2); 墩(a, 1524, 1560, 种=3); 墩(a, 662, 700, 种=4); 台 = lambda x: 地(x) - 22
    if k == 0: 人(a, 682, 台(680)); [蟹(a, x, 地(x)) for x in (884, 906, 1120, 1330)]
    if k == 1: 滴(a); 水(a, None, True); 人(a, 905, 地(905), 1, 1); [蟹(a, x, 台(x)) for x in (966, 985, 1254, 1278)]; 蟹(a, 941, 地(941))
    if k == 2: 人(a, 975, 台(975)); 人(a, 1156, 地(1156) - 6, -1, 0, 38); 水(a, 1168); [蟹(a, x, 台(x)) for x in (964, 1254, 1278)]
    if k == 3: 水(a, 640); 人(a, 1267, 台(1267)); [蟹(a, x, 台(x)) for x in (964, 985, 1281)]
    return a
字 = lambda n: ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', n)
话 = ['一  水平着，能走（一口气里第 3.9～7 秒，越往西越长）。她站在渠口高处，淹不到，先看它涨一回。',
     '二  远处一吼（第 5.5 秒）：水面起细纹，顶上滴水，螃蟹全往石墩上爬。1.5 秒以后浪才到梯脚，再两秒推到渠口。',
     '三  浪头从东往西推。来得及上石墩的没事；在路上的被推着往西滑，搁在下一块石墩上，爬起来。',
     '四  淹满。石墩露出 8、9 格。之后水一格一格退，螃蟹先下去，螃蟹下了就能走。']
if __name__ == '__main__':
    W, H = 底.shape[1], 底.shape[0]; o = Image.new('RGB', (W * 2, (H * 2 + 44) * 4), (24, 18, 18)); d = ImageDraw.Draw(o)
    for k in range(4):
        y = k * (H * 2 + 44); q = Image.fromarray(幕(k)).convert('RGB'); q.save(存 / f'草图_{k + 1}.png'); o.paste(q.resize((W * 2, H * 2), 0), (0, y + 44)); d.text((12, y + 9), 话[k], font=字(24), fill=(236, 214, 180))
        if k == 0:
            for n, a, b in (('渠口高处', 662, 700), ('石墩一', 960, 990), ('石墩二', 1250, 1284), ('梯脚石台', 1524, 1560)): X = (a + b) - 左 * 2; d.text((X, y + 50 + 30), n, font=字(20), fill=(250, 232, 190), anchor='ma' if a > 700 else 'la'); d.line([(X, y + 110), (X, y + 44 + (地(a) - 22 - 上) * 2 - (74 if a < 700 else 6))], fill=(250, 232, 190))
    o.save(存 / '草图_四个时刻.png'); print(o.size)
