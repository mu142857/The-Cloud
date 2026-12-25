"""地上通地下的口子，第 2 轮：水窖坡口的沿和掀开的盖板、岔渠井筒插在水里的边、凉沟近岸断头和它底下那道岩层。
出：云/art/sand_town/地上地下二/*.png + 件.json；近岸整张放 凉沟/地上地下二/沟底/8c_近岸.png。
python3 -B 地上地下二.py 凉沟/重复的/沟底/8c_近岸.png     （在项目根跑；先跑过 地上地下.py，近岸接着它那张改）"""
import ast, json, random, sys
from pathlib import Path
import numpy as np
from PIL import Image
源 = Path(__file__).with_name('地上地下.py').read_text(); 树 = ast.parse(源); 树.body = [b for b in 树.body if isinstance(b, (ast.ClassDef, ast.FunctionDef))]      # 只借画法，不重出第 1 轮的件
出 = Path('云/art/sand_town/地上地下二'); 件 = []; 出.mkdir(parents=True, exist_ok=True); exec(compile(树, '地上地下.py', 'exec'))
路 = ((206, 160, 116), (160, 112, 80), (112, 70, 53), (66, 33, 27)); 木 = ((150, 100, 66), (108, 66, 44), (74, 41, 29), (42, 19, 15)); 旧木 = ((126, 82, 58), (92, 56, 40), (66, 37, 28), (40, 18, 15))

# ── 一、水窖坡口：近处一道沿，她从后头下去；盖板掀开，靠在口子后边 ──
地 = lambda x: 962 + (x > 8596) + (x > 8622)
r = random.Random(12); p = 纸(8555, 955, 95, 45)
for a, b, h, c in ((8566, 8585, (12, 8), 路), (8585, 8593, (6, 7), 路), (8593, 8619, (5, 5), 旧木), (8619, 8630, (7, 9), 路), (8630, 8638, (10, 13), 路)): 石(p, 地, a, b, h, c, r)
for x in (8597, 8614): p.点(x, 966, 旧木[3]); p.点(x + 1, 966, 旧木[0])                       # 木梁上两颗钉
须(p, 8584, 971, 7, (木[2], 木[3]), r); 须(p, 8627, 973, 5, (木[2], 木[3]), r)
p.存('口沿_水窖坡', ['main', 10], '水窖坡口近处的沿：石头夹一根旧木梁，她从后头下去')
p = 纸(8600, 925, 50, 45); r = random.Random(5); 底 = 963; 块 = [0, 6, 10, 17, 22, 26]
for i in range(26):                                          # 盖板：五块宽窄不一的厚板拼的一整扇，往后靠着，顶上磨圆了
    n = max(j for j in range(5) if 块[j] <= i); k = i - 块[n]; 顶 = 底 - 30 + (n in (1, 4)) + 2 * (n == 3) + (i == 25)
    for y in range(顶, 底 + 1):
        c = 旧木[1]
        if k == 0 and n: c = 旧木[3] if (y + n * 5) % 9 else 旧木[2]            # 板缝
        elif y == 顶: c = 路[1] if n < 3 else 旧木[0]                       # 顶上那条厚边接着光
        elif y == 顶 + 1: c = 旧木[0]
        elif n == 3 or (n == 1 and y > 底 - 9): c = 旧木[2]
        elif (i * 5 + n * 3) % 7 == 0 and (y // 4 + i) % 3: c = 旧木[2]          # 木纹
        if y > 底 - 3 or i == 25: c = 旧木[2] if y < 底 else 旧木[3]
        p.点(8609 + i, y, c)
for i in range(2, 24):                                       # 斜撑
    y0 = 底 - 7 - round((i - 2) * .75); [p.点(8609 + i, y0 + k, 旧木[(0, 1, 1, 3)[k]]) for k in range(4)]
for y0, 左 in ((底 - 26, 1), (底 - 6, 0)):                       # 两道横档
    for i in range(左, 25): p.点(8609 + i, y0, 旧木[0]); p.点(8609 + i, y0 + 1, 旧木[1]); p.点(8609 + i, y0 + 2, 旧木[3])
for k, (dx, dy) in enumerate(((0, 0), (-1, 1), (1, 1), (-2, 2), (2, 2), (-2, 3), (2, 3), (-1, 4), (0, 4), (1, 4))): p.点(8615 + dx, 942 + dy, 路[0] if k < 3 else 路[2])      # 拉手的绳圈
p.存('盖板_水窖坡', ['main', 1], '水窖坡掀开的盖板，靠在口子后边')

# ── 二、岔渠：井筒插在水里 ──
r = random.Random(41); p = 纸(3695, -1170, 92, 70)
藓 = ((104, 104, 54), (70, 78, 40), (46, 56, 32), (24, 32, 22)); 湿 = ((110, 58, 44), (78, 40, 33), (52, 26, 24), (30, 15, 16)); 水暗 = (13, 23, 18); 水中 = (46, 62, 48); 水亮 = (96, 108, 78)
顶, 根 = -1163, -1119
土 = ((86, 42, 33), (68, 32, 27), (62, 28, 24), (42, 17, 15))
两边 = {-1: dict(边=3719, 层=[(5, 1), (4, 0), (6, 3), (5, 2), (4, 0), (6, 4), (5, 1), (5, 5), (5, 3)], 堆=(24, 13), 砖=((4, -12, 8, 5), (13, -5, 7, 4), (22, -2, 5, 3)), 藓=((2, 4, 6, 7), (4, 23, 4, 5)), 纹=((3, 6, 15, 1), (4, 16, 9, 0), (13, 8, 20, 0), (19, 7, 9, 1), (26, 12, 14, 0))),
      1: dict(边=3761, 层=[(4, 0), (6, 2), (5, 0), (5, 1), (6, 0), (5, 3), (4, 1), (5, 0), (5, 2)], 堆=(13, 6), 砖=((3, -7, 9, 5),), 藓=((2, 10, 4, 4), (3, 17, 6, 9), (1, 33, 4, 4)), 纹=((5, 5, 8, 0), (6, 11, 13, 0), (12, 7, 6, 1), (21, 5, 18, 0), (22, 11, 7, 1), (29, 6, 10, 0)))}
for 向, q in 两边.items():                                     # 向 = 往水里
    边 = q['边']; y = 顶; 宽们 = []
    for n, (h, 探) in enumerate(q['层']):                        # 一层一层的砖，往水里探得不一样多，有的缩进去
        for k in range(h):
            if y + k > 根: break
            t = 探 - (k == h - 1 and 探 > 0); 宽们.append(t)
            for j in range(-1, t + 1): p.点(边 + 向 * j, y + k, (湿[0] if 向 < 0 or n % 3 == 0 else 湿[1]) if k == 0 else 湿[3] if k == h - 1 else 湿[2] if j == t else 湿[1])
            for j in range(t + 1, t + 3 + (n % 2) + (k > 2)): p.点(边 + 向 * j, y + k, 水暗)              # 贴着砖那条最暗的水
        y += h
    宽, 高 = q['堆']
    for j in range(宽):                                       # 根上一堆淤泥，和渠底的土是一种颜色，顺着井筒坡下来
        a = 根 + 2 - round(高 * (1 - j / 宽) ** 1.7 + .8 * np.sin(j * 1.1))
        for y in range(a, 根 + 5): p.点(边 + 向 * j, y, 土[0] if y == a and j % 6 < 4 else 土[1] if y < a + 3 else 土[2])
    for x0, y0, w, h in q['砖']:                                # 掉下来的砖，半截陷在泥里
        for a in range(w):
            for b in range(h):
                if not (a in (0, w - 1) and b == 0): p.点(边 + 向 * (x0 + a), 根 + y0 + b, 湿[0] if b == 0 else 湿[2] if b == h - 1 or a == w - 1 else 湿[1])
    for dx, dy, n, l in q['藓']:                                # 砖缝里挂出来的藓，梢子落在水里
        for a in range(n):
            for b in range(max(1, l - abs(a - n // 2) * 2 + r.randint(-1, 1))): p.点(边 + 向 * (dx + a - 1), 顶 + dy + b, 藓[0] if b == 0 and a == n // 2 else 藓[1] if b < 2 else 藓[2] if a % 2 else 藓[3])
    for dy, s0, l, 亮 in q['纹']:                                # 水绕过去的纹
        for a in range(l):
            if a % 8 != 6: p.点(边 + 向 * (s0 + a), 顶 + dy + (a > l * .6), 水亮 if 亮 else 水中)
p.存('水边_岔渠井', ['main', 8], '岔渠井筒插在水里：砖一层层探出来，贴着一条暗水，根上堆着淤泥和掉下来的砖')

# ── 三、凉沟近岸：断头底下一坨一坨收上去，根从土里垂下来（沟坐标 - (1000, 2080)）──
原 = np.array(Image.open(sys.argv[1]).convert('RGBA')); 岸 = np.array(Image.open('云/art/sand_town/凉沟/地上地下/沟底/8c_近岸.png').convert('RGBA')); X0, Y0 = 1000, 2080; r = random.Random(7)
线 = [(2212, 2319), (2224, 2321), (2234, 2319), (2240, 2312), (2247, 2309), (2262, 2311), (2269, 2308), (2273, 2302), (2286, 2300), (2297, 2302), (2302, 2297), (2306, 2293), (2316, 2294), (2321, 2291), (2325, 2288)]
for x in range(2212, 2345):
    岸[2284 - Y0:2330 - Y0, x - X0] = 原[2284 - Y0:2330 - Y0, x - X0]; b = round(np.interp(x, *zip(*线))) + (x % 7 == 3) - (x % 11 == 6) if x <= 2325 else 0; 岸[max(b, 2280) + 1 - Y0:2330 - Y0, x - X0] = 0
    if x <= 2325 and b > 2290:
        岸[b - Y0, x - X0, :3] = (22, 16, 10)
        if x % 13 in (2, 3, 4, 5, 6): 岸[b - 2 - Y0, x - X0, :3] = (40, 34, 20)
        if x % 17 in (6, 7, 8, 9): 岸[b - 6 - Y0, x - X0, :3] = (30, 27, 16)
for x, y, l in ((2243, 2309, 8), (2266, 2308, 13), (2270, 2305, 6), (2294, 2301, 10), (2313, 2292, 7)):
    for k in range(l):
        x += r.choice((0, 0, 1, -1)) if k % 3 == 2 else 0; 岸[y + k - Y0, x - X0] = (52, 38, 24, 255) if k < l - 3 else (36, 26, 18, 255)
d = Path('云/art/sand_town/凉沟/地上地下二/沟底'); d.mkdir(parents=True, exist_ok=True); Image.fromarray(岸).save(d / '8c_近岸.png')
# 断头让出来的那道岩层：原来一小块一小块颜色跳来跳去，换成三道长的层，里头往下暗
r = random.Random(23); p = 纸(2262 + 5440, 2288 - 3445, 150, 34); 层 = ((74, 52, 40), (88, 62, 47), (62, 42, 34), (44, 29, 25), (104, 76, 56))
上 = lambda x: 2290 + round(1.6 * np.sin(x / 13) + 1.2 * np.sin(x / 5.3)); 下 = lambda x: round(np.interp(x, (2262, 2300, 2345, 2408), (2310, 2312, 2313, 2314)))
右 = lambda y: 2408 - max(0, y - 2288) // 3
for x in range(2262, 2409):
    a, b = 上(x), 下(x); m1 = 2297 + round(1.5 * np.sin(x / 17 + 1)); m2 = 2305 + round(1.6 * np.sin(x / 21 + 2.4))
    for y in range(a, b + 1):
        if x > 右(y): continue
        c = 层[2] if y < m1 else 层[0] if y < m2 else 层[2]
        if y <= a + 2: c = 层[3]                             # 草根压下来的影子
        if y in (m1, m2) and (x // 9 + y) % 4: c = 层[1]       # 层的上沿接一点光，断断续续
        if y == m1 - 1 and (x // 14) % 3 or y == m2 - 1 and (x // 19 + 1) % 3: c = 层[3]
        elif 0 < y - m1 < 5 and (x // 23) % 3 == 1: c = 层[1]      # 有的地方石头鼓出来
        elif y > m2 + 1 and (x // 16) % 4 == 2: c = 层[0]
        if y >= b - 1: c = 层[3]
        p.点(x + 5440, y - 3445, c)
for x, y, w in ((2288, 2300, 9), (2316, 2307, 12), (2337, 2300, 7), (2362, 2299, 14), (2379, 2308, 10)):
    for k in range(w): p.点(x + k + 5440, y - 3445, 层[1]); p.点(x + k + 5441, y + 1 - 3445, 层[2])
for x, y, l in ((2303, 2298, 8), (2351, 2306, 7), (2386, 2298, 6)):      # 竖的裂
    for k in range(l): p.点(x + k // 4 + 5440, y + k - 3445, 层[3])
p.存('岩层_瀑布梯', ['cliff', 2], '近岸断开以后露出来的那道岩层，理成三道长层', 凉沟=True)
# ── 四、闸口底下的土断面：5440～5488 是另一种花纹，两头直直切开。左边接着暗渠那块土画过来，和右边的土一口一口咬进去 ──
层表 = json.loads(next(Path('云/art/sand_town/凉沟/水道').glob('*.json')).read_text()); oy = next(q for q in 层表['从后往前'] if q['名'] == '8c_近岸')['左上'][1]
土图 = Path('云/art/sand_town/凉沟/水道/水道_8c_近岸.png'); 岸 = np.array(Image.open(土图).convert('RGBA')); 旧 = 岸.copy(); 左土 = np.array(Image.open('cloud_steam/art/jing/新/渠/渠底土_x4.png').convert('RGBA')); r = random.Random(17)
def 左取(x, y):                                               # 世界 x < 5440 的土；过了 5440 就折回来取
    d = x - 5440; X = 5439 - int(d * 1.35); Y = y; return 左土[min(max(Y + 1180, 0), 左土.shape[0] - 1), X - 4240]
咬 = [round(58 + 13 * np.sin(k / 5.1) + 7 * np.sin(k / 2.3 + 1) + 4 * np.sin(k / 9.7)) for k in range(400)]      # 每一行左边的土伸到哪一列
底行 = max(y for y in range(岸.shape[0]) if 旧[y, 60, 3])           # 右边那块土画到这一行
for x in range(0, 88):
    ys = np.nonzero(旧[:, x, 3])[0]; ys = ys[ys > ys.max() - 400]
    顶 = int(next(y for y in range(旧.shape[0]) if 旧[y, x, 3])) if x < 48 else int(np.nonzero(旧[:, x, 3])[0][0])
    if x < 48: 顶 = round(np.interp(x, (0, 48), (-1180 + int(np.nonzero(左土[:, 5439 - 4240, 3])[0][0]) + 3445 - oy, int(np.nonzero(旧[:, 50, 3])[0][0])))) + (x % 9 == 4) - (x % 13 == 6)
    if x < 48: 岸[:, x] = 0
    for y in range(顶, 旧.shape[0]):
        if x >= 48 and (not 旧[y, x, 3] or x > 咬[y % 400]): continue
        if x < 48 and not 旧[y, x, 3] and y > 顶 + 12: continue
        c = 左取(x + 5440, y + oy - 3445)
        if c[3] <= 127: c = (62, 24, 22, 255)
        if x >= 咬[y % 400] - 2: c = tuple(int((int(c[i]) + int(旧[min(y, 底行), 90, i])) / 2) for i in range(3)) + (255,)      # 咬口上过渡一档
        m = min(3, max(0, x + round(5 * np.sin(y / 3.1)) - 20) // 12) / 4; c = tuple(int(c[i] * (1 - m) + int(旧[min(y, 底行), 90, i]) * m) for i in range(3)) + (255,)      # 越往右越像右边那块土，分四档
        k = 1 if y > 顶 else .8; g = max(0, 1 - (x + 6 * np.sin(y / 4)) / 56) if x > 1 else 1      # 傍晚两边染的办法不一样，差四档：左头先提两档，中午傍晚各让一半
        岸[y, x] = (*(int(v * k + g * e + .5) for v, e in zip(c[:3], (2, 1.5, 2.2))), 255)
d = Path('云/art/sand_town/凉沟/地上地下二/水道'); d.mkdir(parents=True, exist_ok=True); Image.fromarray(岸).save(d / '水道_8c_近岸.png'); print('闸口的土 左上', oy, 岸.shape)
(出 / '件.json').write_text(json.dumps(件, ensure_ascii=False, indent=1)); print(len(件), '件')
