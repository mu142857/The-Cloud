# 认得出能碰 第 1 轮：菜筐和姐妹的箱子重做；前十五分钟路上添三件（车轮、扎着布的罐、泥桶）；十二件她走近时自己有点小动静（peek）。
# 碰一下.py 里 exec 进来，在第三轮后头。用它的 格、出、开、有、箱格、移、灰、再。
import math

# ---- 沟口的菜筐：碰一下，当中那棵翻出筐沿，滚到她脚边；她捡起来扔回去。底子是 改/ 里装满菜的那张
原 = Image.open(O / '改' / '沟口的菜筐.png').convert('RGBA'); 空筐 = 开('sand_lg_kou', '沟口的菜筐')
def 菜们(g, 哪些):
    """和第二轮画菜的那段一样，多一个上下左右挪。哪些 = [(cx, 顶, 半, 垂, dx, dy)]"""
    for x in range(27): [g.点(x, y, 空) for y in (0, 1)]
    for x in range(2, 25): [g.点(x, y, '1c1608') for y in range(2, 5)]
    for cx, 顶, 半, 垂, dx, dy in 哪些:
        for y in range(顶, 垂 + 1):
            宽 = 半 if y < 6 else max(1, 半 - (y - 5) - (y % 2)); 宽 -= (y == 顶) * 2 + (y == 顶 + 1)
            for x in range(cx - 宽, cx + 宽 + 1):
                if not 0 <= x < 27 or (y >= 6 and (x - cx + 9) % 4 == 0): continue
                u = (x - cx) / 半; k = '深' if u > .55 or y > 6 else '亮' if u < -.2 and y < 5 else '中'
                if x == cx and 顶 + 1 < y < 6: k = '梗'
                elif abs(x - cx) == y - 顶 - 1 and y < 6: k = '深' if x > cx else '中'
                if y == 顶 or (宽 and abs(x - cx) == 宽 and y < 4 and x < cx): k = '尖'
                g.点(x + dx, y + dy, 菜[k])
def 球(g, cx, cy, 转=0, 扁=0):
    """整棵菜，圆的，直径十一。转 = 叶脉转到哪（0～7），看得出在滚；光总在左上"""
    for y in range(-5 + 扁, 6):
        for x in range(-5, 6):
            r = math.hypot(x, (y - 扁 / 2) * (1 + 扁 * .1))
            if r > 5.4: continue
            a = math.atan2(y, x) - 转 * math.pi / 4; 脉 = abs(math.sin(a * 1.5)) < .2 and r > 1.2; u = (x + y) / 7.5
            k = '尖' if r > 4.4 and u < -.55 else '深' if r > 4.4 or u > .55 else '梗' if 脉 else '亮' if u < -.1 else '中'
            g.点(round(cx + x), round(cy + y), 菜[k])
左棵, 右棵, 中棵 = (5, 1, 4, 9), (21, 1, 4, 8), (13, 0, 5, 7)
def 筐(中=(0, 0), 边=0, 滚=None):
    g = 格(空筐, 30, 14, 4, 0); 菜们(g, [(*右棵, 0, -边), (*左棵, 0, -边)] + ([(*中棵, *中)] if 中 else []))
    if not 中:                                               # 当中空出一个窝，看得见里头黑的
        for y in range(2, 6): [g.点(x, y, '1c1608') for x in range(10, 17)]
        [g.点(x, 5, '3a4220') for x in range(9, 18)]
    if 滚: 球(g, *滚)
    return g
assert 筐().im.crop((30, 14, 57, 41)).tobytes() == 原.tobytes(), '菜筐头一格和换上去的那张不一样'
K = [筐(), 筐((0, -1), 1), 筐((-1, -4)), 筐((-4, -5)), 筐(None, 0, (0, -3, 7)), 筐(None, 0, (-6, 6, 6)), 筐(None, 0, (-9, 22, 5, 2)), 筐(None, 0, (-12, 16, 4)), 筐(None, 0, (-15, 21, 3)), 筐(None, 0, (-18, 21, 2)), 筐(None, 0, (-17, 21, 2)),
     筐(None), 筐(None, 0, (-9, 4, 4)), 筐(None, 0, (0, -7, 5)), 筐(None, 0, (8, -6, 6)), 筐((0, 1), -1)]
出('沟口的菜筐', 'sand_lg_kou', None, [0, 0], [-46, 30], 27, [4, 3], K, [[0, .45], [1, .08], [2, .1], [3, .22], [4, .08], [5, .07], [6, .06], [7, .08], [8, .08], [9, .1], [10, .7], [10, .25], [11, .16], [12, .06], [13, .07], [14, .06], [15, .1], [0, .1]],
   {'1': 'basket_rub', '6': 'pat', '8': 'cap_roll', '12': 'pickup', '16': 'basket_rub'}, (30, 14))
q = 表['sand_lg_kou/沟口的菜筐']; q['again'] = 11; q['again_at'] = [-17, 20]
# 第二回：又翻到筐沿上，她手快按住了。第三回只抖一下
再('沟口的菜筐', 'sand_lg_kou', ([[0, .45], [1, .08], [2, .1], [3, .3], [2, .08], [15, .1], [0, .3]], {'1': 'basket_rub', '5': 'pat'}, 4), ([[0, .4], [1, .1], [0, .1]], {'1': 'basket_rub'}))

# ---- 姐妹的箱子：盖子抬到原来的两倍高，左边露出姐姐的浅布，右边露出妹妹的红带子
a = 开('sand_lg_yao', '姐妹的箱子'); w = a.width
def 抬(左, 右): return lambda x: min(8, round(max(0, 左 * (1 - x / (w * .62))) + max(0, 右 * (1 - (w - 1 - x) / (w * .62)))))
def 里(左, 右):
    f = 抬(左, 右)
    def 画(g):
        for x in range(2, w - 2):
            布, 高 = (('b8986c', '8c6e4c'), f(x) - 2) if x < w * .45 else (('b04c34', '7c3022'), f(x) - 2)
            if (左 if x < w * .45 else 右) < 3: continue
            for y in range(max(0, 高 - (x % 5 == 0))): g.点(x, 6 - y, 布[(x // 3 + y) % 3 == 0 or y == 0])
    return 画
K = [箱格(a, 7, 抬(左, 右), (15, 6, 18, 12), 灰=灰, 加=里(左, 右)) for 左, 右, 灰 in ((0, 0, 0), (4, 0, 0), (9, 0, 0), (0, 4, 0), (0, 9, 0), (7, 7, 0), (0, 0, 1), (0, 0, 2))]
表.pop('sand_lg_yao/姐妹的箱子')
箱('姐妹的箱子', 'sand_lg_yao', 'jie', [7744, -2291], [7722, 7784], -2265, 7, K, [[0, .5], [1, .06], [2, .42], [1, .05], [0, .08], [3, .06], [4, .42], [3, .05], [0, .08], [5, .4], [6, .08], [7, .12], [0, .1]], {'1': 'chair_drag', '5': 'chair_drag', '9': 'small_click', '10': 'wood_knock'}, a)

# ---- 车马店外头卸下来的车轮：推得动，滚不走，两头都垫住了
a = 开('sand_zhenxi', '卸下来的车轮'); 心 = (17.7, 18.3)
垫 = lambda x, y: (y >= 34 and x <= 14) or (y >= 31 and x >= 28)
def 轮(度, 石=0, 尘=()):
    dx = round(17 * math.radians(度)); g = 格(a, 6, 3, 6, 0); g.im = Image.new('RGBA', g.im.size); 圆 = {}
    for y in range(36):
        for x in range(38):
            if 垫(x, y) or a.getpixel((x, y))[3] < 128: continue
            圆[x, y] = a.getpixel((x, y))
    c, s = math.cos(math.radians(度)), math.sin(math.radians(度))
    for y in range(36):
        for x in range(38):
            X, Y = x - 心[0], y - 心[1]; r = math.hypot(X, Y)
            if r > 17.6: continue
            if r > 12.6 or r < 2: v = 圆.get((x, y))                  # 轮圈的光不跟着转
            else: v = 圆.get((round(心[0] + X * c + Y * s), round(心[1] - X * s + Y * c)))
            if v: g.点(x + dx, y, v)
    for y in range(31, 36):
        for x in range(38):
            if 垫(x, y) and a.getpixel((x, y))[3] > 127:
                往 = 石 if (x >= 28) == (石 > 0) else 0; g.点(x + 往, y, a.getpixel((x, y)))
    灰(尘)(g); return g
K = [轮(0), 轮(6), 轮(14), 轮(17, 1, ((36, 29), (40, 31), (38, 27))), 轮(8), 轮(-5), 轮(-9, -1, ((2, 32), (-1, 31))), 轮(-3), 轮(3)]
K[0] = 格(a, 6, 3, 6, 0)
出('卸下来的车轮', 'sand_zhenxi', None, [0, 0], [-16, 50], 36, [6, 14], K, [[0, .5], [1, .08], [2, .08], [3, .16], [4, .1], [5, .1], [6, .12], [7, .1], [8, .12], [7, .14], [0, .1]], {'1': 'lift_wheel', '3': 'wood_knock', '6': 'wood_knock'}, (6, 3))

# ---- 拉坯铺门口扎着布的罐：拍一下没动静，过一会儿里头有东西往上顶那块布，左顶右顶，罐子自己跳了一下
a = 开('sand_huaishu', '拉坯铺门口的罐')
def 顶布(k, 歪=0, 跳=0, 尘=()):
    def 画(g):
        for y in range(-k, 12):
            源 = 11 - round((11 - y) * 11 / (11 + k)); 鼓 = 1 if k > 2 and 0 <= y + k <= 5 else 0; d = round(歪 * (11 - y) / (11 + k))
            行 = [x for x in range(16) if a.getpixel((x, max(0, 源)))[3] > 127]
            for x in 行: g.点(x + d, y - 跳, a.getpixel((x, max(0, 源))))
            if 鼓 and 行: g.点(行[0] - 1 + d, y - 跳, a.getpixel((行[0], max(0, 源)))); g.点(行[-1] + 1 + d, y - 跳, a.getpixel((行[-1], max(0, 源))))
        灰(尘)(g)
    return 移(a, lambda x, y: (0, -跳) if y >= 12 else None, (6, 10, 6, 0), 前=画)
K = [格(a, 6, 10, 6, 0), 顶布(-1), 顶布(2), 顶布(5), 顶布(6, -3), 顶布(6, 3), 顶布(3, 0, 3), 顶布(-1, 0, 0, ((-2, 20), (17, 20), (-4, 19), (19, 19)))]
出('拉坯铺门口的罐', 'sand_huaishu', None, [0, 0], [-14, 30], 22, [8, 3], K, [[0, .5], [1, .08], [0, .55], [2, .08], [3, .1], [4, .13], [5, .13], [4, .11], [3, .08], [6, .1], [7, .1], [0, .1]], {'1': 'pat', '3': 'clay_rub', '6': 'clay_rub', '10': 'jar_thump'}, (6, 10))

# ---- 通铺门口的泥桶：提不动，提起来三格又墩回去，泥溅出来，还慢慢鼓了个泡
a = 开('sand_yaopo', '通铺门口的泥桶')
def 桶(高=0, 点们=(), 泡=0, 破=0):
    def 画(g):
        for x, y in 点们: g.点(x, y, 'be825d'); g.点(x + 1, y, '7d3e21')
        if 泡:
            for x in range(-泡, 泡 + 1):
                t = round(math.sqrt(max(0, 泡 * 泡 - x * x)))
                for y in range(t + 1): g.点(9 + x, 1 - y - 高, 'ffefcb' if y == t and x < 1 else 'd89a6c' if x < 泡 // 2 else '9c5a38')
            泡 > 3 and [g.点(9 - 泡 // 2 + i, 1 - 泡 // 2 - i, 'fff6dc') for i in (0, 1)]
        if 破: [g.点(9 + x, y, c) for x, y, c in ((-6, -4, 'be825d'), (-3, -7, 'ffefcb'), (1, -8, 'be825d'), (5, -6, 'be825d'), (7, -3, '9c5a38'), (-4, 0, 'ffefcb'), (4, 0, '9c5a38'))]
    return 移(a, lambda x, y: (0, -高), (6, 12, 6, 0), 前=画)
K = [格(a, 6, 12, 6, 0), 桶(1), 桶(3), 桶(0, ((1, -3), (6, -5), (13, -4), (18, -2))), 桶(0, ((-3, -2), (4, -9), (15, -8), (21, -1))), 桶(0, 泡=2), 桶(0, 泡=5), 桶(0, 破=1)]
出('通铺门口的泥桶', 'sand_yaopo', None, [0, 0], [-14, 36], 22, [11, 1], K, [[0, .5], [1, .12], [2, .4], [1, .05], [3, .08], [4, .09], [0, .35], [5, .16], [6, .4], [7, .1], [0, .1]], {'1': 'chair_drag', '4': 'clay_flop', '9': 'water_drop'}, (6, 12))

# ================================================================ 十二件的小动静：她走近了自己动一下，隔几秒一回，走开就停；当天碰过就不再动
# near = 多近（左右几格）；every = 隔几秒，两个数里挑
def 动静(k, 几, 响, every=(5, 8), near=90, 添=()):
    q = 表[k]
    if 添: 再(k.split('/')[1], k.split('/')[0], (q.get('two') or q)['steps'] and ((q.get('two') or q)['steps'], (q.get('two') or q)['sfx'], *([(q.get('two') or q)['again']] if 'again' in (q.get('two') or q) else [])), ((q.get('three') or q)['steps'], (q.get('three') or q)['sfx']), 添)
    n = Image.open(O / '碰' / f"{k.split('/')[1]}.png").width // q['cell'][0]; assert all(i < n for i, _ in 几), k
    q['peek'] = dict(steps=几, sfx=响, every=list(every), near=near)
动静('sand_zhenxi/卸下来的车轮', [[1, .16], [0, .14], [7, .16], [8, .14]], {'0': 'lift_wheel'})
动静('sand_huaishu/拉坯铺门口的罐', [[2, .1], [3, .16], [2, .08], [0, .22], [2, .1], [3, .1]], {'0': 'clay_rub'})
动静('sand_yaopo/通铺门口的泥桶', [[5, .2], [6, .5], [7, .1]], {'2': 'water_drop'})
动静('sand_qu_s1/绳盘', [[1, .1], [2, .1], [3, .14], [2, .1], [1, .1]], {'0': 'lift_rope'})
动静('sand_qu_s2/茶铺_长嘴壶', [[1, .1], [2, .25], [1, .08], [0, .12], [8, .1], [9, .07], [10, .06], [11, .07]], {'0': 'tools_clink', '7': 'water_drop'}, (3, 5))
动静('sand_qu_x2/淘渠_捞上来的鞋', [[1, .08], [2, .16], [1, .08], [0, .14], [5, .16], [0, .1]], {'0': 'basket_rub'})
动静('sand_qu_s3/歇脚屋_落下的包袱', [[1, .08], [2, .08], [1, .08], [0, .3], [2, .08]], {'0': 'crab_walk'})
动静('sand_lg_kou/沟口的菜筐', [[2, .1], [3, .45], [2, .1]], {'0': 'basket_rub'})
动静('sand_lg_di/倒扣的旧船', [[1, .08], [2, .1], [3, .5], [5, .06]], {'0': 'lift_creak'}, (6, 9), 120)
动静('sand_ji_x3/旧货一堆', [[1, .1], [0, .1], [3, .16], [0, .1]], {'0': 'clay_rub'})
动静('sand_ji_x3/药柜', [[2, .4], [1, .1], [3, .3], [4, .1], [5, .4], [1, .1]], {'0': 'chair_drag', '1': 'wood_knock', '4': 'chair_drag', '5': 'wood_knock'})
a = 开('sand_ji_x3', '窖里的冰砖')
def 影(dx):                                                  # 霜后头有一团暗的慢慢游过去，看不清是什么
    def f(g):
        for y, (l, r) in {20: (10, 13), 21: (7, 15), 22: (6, 17), 23: (8, 14)}.items():
            for x in range(l + dx, r + dx + 1):
                if 5 <= x <= 18: c = a.getpixel((x, y)); g.点(x, y, tuple(round(v * .25 + u * .75) for v, u in zip(c[:3], (24, 32, 32))) + (255,))
    return f
动静('sand_ji_x3/窖里的冰砖', [[10, .16], [11, .16], [12, .2], [13, .16]], {}, (5, 8), 90, [移(a, lambda x, y: (0, 0), (0, 0, 0, 0), 前=影(d)) for d in (-8, -3, 1, 7)])
assert sum('peek' in q for q in 表.values()) == 12
