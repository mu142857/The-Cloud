"""集市上七处空着的棚顶、檐、台：她站得上去，各家把自己的东西晾在、堆在上头。一处一张，紧裁，像素全不透明。
出：云/art/sand_town/棚顶上/*.png + 件.json（at = 镇坐标；跟着 = 集市 件.json 里哪块棚顶的 hold，踩上去一起沉）。东西都不高过 17 格，梯子口让开。"""
import json, random
from pathlib import Path
import numpy as np
from PIL import Image
出 = Path('云/art/sand_town/棚顶上'); 出.mkdir(parents=True, exist_ok=True); 件 = []
class 纸:
    def __init__(s): s.d = {}
    def 点(s, x, y, c): s.d[int(x), int(y)] = c
    def 存(s, 名, 跟, 说, over=('main', 7)):
        xs, ys = [k[0] for k in s.d], [k[1] for k in s.d]; x0, y0 = min(xs), min(ys); a = np.zeros((max(ys) - y0 + 1, max(xs) - x0 + 1, 4), np.uint8)
        for (x, y), c in s.d.items(): a[y - y0, x - x0] = (*c, 255)
        Image.fromarray(a).save(出 / f'{名}.png'); 件.append(dict(名=名, at=[x0, y0], size=[a.shape[1], a.shape[0]], over=list(over), 跟着=跟, 说=说))
    def 画(s, x, 底, 行, 色):                                # 字画：最后一行落在 底-1
        for j, l in enumerate(行):
            for i, k in enumerate(l):
                if k in 色: s.点(x + i, 底 - len(行) + j, 色[k])
    def 柴(s, x, y, 长, 色, 端=True):                         # 一根劈柴，三格粗，左头露着茬
        for i in range(长):
            s.点(x + i, y - 3, 色[0] if i % 11 not in (4, 5) else 色[1]); s.点(x + i, y - 2, 色[1] if (i + x) % 9 != 3 else 色[2]); s.点(x + i, y - 1, 色[2])
        if 端: [s.点(x + k // 3, y - 3 + k % 3, c) for k, c in enumerate(((226, 178, 124), (204, 150, 100), (140, 92, 64), (204, 150, 100), (178, 124, 82), (120, 78, 56)))]
木 = ((168, 118, 82), (122, 78, 58), (82, 48, 40)); 草 = ((226, 190, 128), (186, 144, 92), (142, 102, 68), (96, 64, 48)); 陶 = ((214, 144, 102), (170, 98, 70), (122, 64, 50), (82, 42, 38))

def 席(p, x0, x1, y, 垂, 色, r):                             # 一张旧席：平铺一层，前沿耷下来，边是烂的
    for x in range(x0, x1):
        p.点(x, y - 1, 色[0] if x % 5 != 2 else 色[1]); d = 垂[min(len(垂) - 1, (x - x0) * len(垂) // (x1 - x0))]
        for k in range(d): p.点(x, y + k, 色[3] if k == d - 1 and x % 3 == 0 else 色[2] if (k + x // 9) % 3 == 2 or (x * 7 + k * 5) % 23 == 0 else 色[1])
        if x % 4 == 1 and d > 1: p.点(x, y + d, 色[2])

# 一、桥头棚（卖早饭的）：半捆劈柴、两只倒扣的碗、一张旧席
p = 纸(); r = random.Random(1); y = 268; 席(p, 6170, 6193, y, [3, 5, 7, 7, 6, 4, 3, 5, 4], 草, r)
for x, d, l in ((6236, 0, 25), (6233, 3, 27), (6240, 6, 19)): p.柴(x, y - d, l, 木)
p.柴(6266, y, 9, 木)
for k in range(9): p.点(6254, y - 1 - k, 草[0] if k % 3 == 0 else 草[2]); p.点(6255, y - 1 - k, 草[2])
p.画(6282, y, ['...aaaa...', '..abbbbc..', '...aaaa...', '..abbbbc..', '.abbbbbcc.', '.bbbbbbccd'], dict(a=陶[0], b=陶[1], c=陶[2], d=陶[3]))
p.存('棚顶_桥头', '桥头棚', '卖早饭的：烧剩的半捆劈柴、两只倒扣的碗、耷下来的旧席')

# 二、花布棚：染好的布摊在顶上晾，石头压着，前头垂下来一截；叠好的几块在右头
p = 纸(); y = 178; 红布 = ((214, 142, 116), (178, 104, 86), (138, 76, 66), (100, 54, 50)); 黄布 = ((236, 196, 124), (208, 158, 92), (164, 116, 72), (120, 80, 56))
for x0, x1, c, 垂 in ((8172, 8196, 红布, (9, 10, 12, 13, 13, 12, 14, 15, 14, 12)), (8198, 8216, 黄布, (6, 8, 9, 9, 7, 6, 7, 8))):
    n = x1 - x0
    for i in range(n):
        褶 = np.sin(i * .9 + .02 * i * i); d = round(np.interp(i / n * (len(垂) - 1), range(len(垂)), 垂)); 起 = 1 + (np.sin(i * .5) > .3)
        for k in range(-起, d):
            v = 0 if k == -起 else (1 if 褶 > .1 else 2) if k < d - 2 else 2; v = 3 if 褶 < -.75 and k > 2 else v; p.点(x0 + i, y + k, c[v])
for x, w in ((8176, 6), (8190, 5), (8204, 7)):                # 压布的石头
    for i in range(w): [p.点(x + i, y - 3 - k, ((198, 156, 124), (148, 106, 88), (106, 70, 62))[2 - k if k < 2 else 0]) for k in range(3 if 0 < i < w - 1 else 2)]
for j, (c, a, b) in enumerate(((红布, 8261, 8284), (黄布, 8263, 8285), (((206, 170, 142), (172, 132, 108), (132, 94, 80), (96, 64, 58)), 8262, 8281))):
    for x in range(a, b): p.点(x, y - 1 - 3 * j, c[2]); p.点(x, y - 2 - 3 * j, c[1]); p.点(x, y - 3 - 3 * j, c[0] if x < b - 5 else c[1])
    p.点(b, y - 2 - 3 * j, c[2])
p.存('棚顶_花布', '花布棚', '布摊：两块刚染的布压着石头晾，右头叠着三块')

# 三、灯笼棚：一捆竹篾、一只没糊纸的骨架、糨糊罐
p = 纸(); y = 184
for j, (x, l) in enumerate(((8715, 40), (8718, 41), (8714, 38), (8720, 34), (8717, 33))):
    for i in range(l): p.点(x + i, y - 1 - j, 草[(0, 1, 2)[(i // 7 + j) % 3]] if j < 4 else 草[0])
for x in (8724, 8743): [p.点(x + d, y - 1 - k, 木[2] if d else 木[1]) for k in range(5) for d in (0, 1)]
for i in range(9): p.点(8757 - (i // 3), y - 2 - i // 2, 草[1])   # 翘出来的一根
cx, w, h = 8779, 7, 13                                        # 骨架：几道弯篾，中间空的
for k in range(h):
    t = (k - (h - 1) / 2) / (h / 2)
    for f in (-1, -.45, .3, 1): p.点(round(cx + f * w * (1 - t * t) ** .5), y - 1 - k, 草[0] if f in (-1, -.45) else 草[2])
for k in (0, 4, 9, h - 1):
    t = (k - (h - 1) / 2) / (h / 2); q = round(w * (1 - t * t) ** .5); [p.点(cx + i, y - 1 - k, 木[1] if k in (0, h - 1) else 草[1]) for i in range(-q, q + 1)]
p.画(8808, y, ['.aaaa..', '..bc...', '.abbc..', 'abbbcd.', 'abbbcd.', '.bbcd..'], dict(a=陶[0], b=陶[1], c=陶[2], d=陶[3])); p.点(8812, y - 7, 木[0]); p.点(8813, y - 8, 木[0]); p.点(8814, y - 9, 木[1])
p.存('棚顶_灯笼', '灯笼棚', '灯笼摊：一捆竹篾、一只没糊的骨架、糨糊罐')

# 四、旧帽子棚：三顶摞着的旧草帽、破了口的筐
p = 纸(); y = 248; 帽 = dict(a=草[0], b=草[1], c=草[2], d=草[3], r=(168, 82, 66), s=(120, 56, 50))
p.画(9331, y, ['.......aaaa........', '......abbbbc.......', '......rrrrrs.......', '..aaaabbbbbbccc....', '.....aabbbbcc......', '....rrrrrrrrss.....', 'aaaaabbbbbbbbcccc..', '....abbbbbbbccd....', '..aaaaabbbbbbcccccd', '.bbcccccddddddddd..'], 帽)
p.画(9384, y, ['...aaa.a..b.....', '..ab.bcb.cb.a...', '.abbbbbbbbbccb..', '.bacbacbacbccd..', '.abbabbabbaccd..', '..cbacbacbacd...', '..bacbacbaccd...', '...bbbbccccd....'], 帽)
p.点(9379, y - 1, 草[1]); p.点(9380, y - 1, 草[0]); p.点(9381, y - 1, 草[1]); p.点(9378, y - 2, 草[0])
p.存('棚顶_旧帽子', '帽子棚', '旧帽子摊：摞着卖不掉的草帽、一只破口的筐')

# 五、鼓楼东檐：坐扁的垫子、葫芦、喂鸽子的碗
p = 纸(); y = 70; 毯 = ((206, 132, 98), (164, 88, 70), (118, 58, 52))
for i in range(24):
    h = 3 + (3 < i < 9) - (11 < i < 18)                         # 当中坐塌了
    for k in range(h): p.点(8150 + i, y - 1 - k, 毯[0] if k == h - 1 else 毯[2] if k == 0 or i in (7, 15) else 毯[1])
for i, d in enumerate((4, 5, 5, 4, 2)): [p.点(8151 + i, y + k, 毯[1] if (i + k) % 3 else 毯[2]) for k in range(d)]
p.画(8178, y, ['..a..', '..b..', '.abc.', '.abc.', '..c..', '.abc.', 'abbcd', 'abbcd', '.ccd.'], dict(a=草[0], b=草[1], c=草[2], d=草[3]))
p.画(8188, y, ['aaaaaaa', '.bbbcd.', '..ccd..'], dict(a=陶[0], b=陶[1], c=陶[2], d=陶[3]))
for x in (8186, 8196, 8198, 8185): p.点(x, y - 1, 草[0])
p.存('檐上_鼓楼东', '鼓楼东檐', '打鼓的歇脚处：坐塌的垫子、葫芦、喂鸽子的碗和掉的谷粒')

# 六、鼓楼西檐：一盘换下来的鼓绳、绷在圈上晾的旧鼓皮
p = 纸(); y = 104
for j, (a, b) in enumerate(((7892, 7912), (7893, 7911), (7892, 7910), (7895, 7909), (7896, 7906))):
    for x in range(a, b): p.点(x, y - 1 - j, 草[(1, 0, 2)[(x + j * 2) % 3]] if a + 1 < x < b - 2 else 草[2 if x < b - 2 else 3])
for i in range(4): p.点(7899 + i, y - 4, 木[2])
for i, d in enumerate((0, 1, 2, 4, 6, 9)): p.点(7891 - i // 2, y + d - 1, 草[1]); p.点(7891 - i // 2, y + d, 草[2])
cx = 7970
for k in range(18):                                           # 鼓皮绷在木圈上，斜靠着塔墙：皮晾得往里塌，圈上一道道皮绳，下半截还潮着
    t = (k - 8.5) / 9; q = 7.6 * (1 - t * t) ** .5; o = cx + k * .28; l, rr = round(o - q), round(o + q)
    for x in range(l, rr + 1):
        边 = x < l + 2 or x > rr - 2 or k in (0, 1, 16, 17); 潮 = k < 7 + 2 * np.sin(x * .8) + (x - o) * .4
        p.点(x, y - 1 - k, ((178, 124, 86) if x < o and k > 5 else (124, 80, 60) if x < o + 4 else (92, 54, 46)) if 边 else (150, 106, 82) if 潮 else (192, 146, 108) if x < o + 2 else (170, 124, 94))
    if k % 3 == 1 and 1 < k < 16: p.点(l + 2, y - 1 - k, 草[0]); p.点(l + 3, y - 1 - k, 草[2]); p.点(rr - 2, y - 1 - k, 草[2])
for i in range(7): p.点(7966 + i, y - 1, 木[2])
p.存('檐上_鼓楼西', '鼓楼西檐', '换下来的鼓绳、绷在圈上晾的旧鼓皮，补过一道')

# 七、晒药台：三摊药，颜色和厚薄都不一样，一把小耙，台沿吊两把根
p = 纸(); y = 778; r = random.Random(7)
for x0, x1, 高, c in ((8038, 8061, (1, 2, 3, 3, 4, 3, 3, 2, 2, 1), ((178, 170, 104), (130, 126, 72), (88, 84, 52))), (8083, 8095, (1, 3, 4, 3, 1), ((222, 150, 92), (182, 100, 62), (128, 64, 46))), (8105, 8120, (2, 2, 3, 2, 1, 1), ((206, 176, 140), (160, 124, 96), (114, 80, 66)))):
    for x in range(x0, x1): p.点(x, y - 1, 草[1] if x % 4 else 草[2])
    p.点(x0 - 1, y - 2, 草[0]); p.点(x1, y - 2, 草[1])
    for x in range(x0 + 1, x1 - 1):
        h = 高[(x - x0) * len(高) // (x1 - x0)] + (r.random() < .3)
        for k in range(h): p.点(x, y - 2 - k, c[0] if k == h - 1 and r.random() < .75 else c[1] if r.random() < .65 else c[2])
for i in range(15): p.点(8045 + i, y - 4 - round(i * .75), 木[0] if i % 5 else 木[1]); p.点(8045 + i, y - 3 - round(i * .75), 木[2])
for x, l in ((8112, 15), (8052, 9)):
    for d, m in ((-2, .6), (-1, .9), (0, 1), (1, .8), (2, .5)):
        for k in range(round(l * m)): p.点(x + (d if k > 2 else d // 2), y + 5 + k, ((176, 120, 84), (128, 80, 60), (90, 52, 44))[(d + 2 + k // 4) % 3])
p.存('台上_晒药', '晒药台', '三摊药、一把耙子，台沿底下吊着两把根')
json.dump(件, open(出 / '件.json', 'w'), ensure_ascii=False, indent=1); print([(q['名'], q['at'], q['size']) for q in 件])
