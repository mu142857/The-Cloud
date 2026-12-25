"""第四轮那几件里会动的，出成游戏能用的：
  染线 六绞各晃各的，长的慢、短的快，她从底下跑过去最长那绞跟着摆；吊板 整块荡，灰桶晚半拍；芦苇 七格，跟着风弯；燕子 飞出去、飞回来，别的时候空着
python3 -B 会动.py 出   → 重画/新件/会动/{名}_动.png、_傍晚.png、会动.json（hang 那几件和 会晃.json 一个写法；芦苇、燕子是一格格的）
会动.json 里的「摆」= 在游戏里的位置，接的时候照抄"""
import json, sys, math; import numpy as np; from PIL import Image
import 会晃 as 晃, 新三件 as 新, 桥底五件 as 桥; from 重画 import OUT, 末
D = OUT / '新件/会动'; R0 = 6830
def 图(f, *a): p = f(*a); return p, 末[0].copy()
def 拼(名, 件, 拍):
    q = 晃.合(名, 件, 拍); [(晃.出处 / f'{名}{k}.png').replace(D / f'{名}{k}.png') for k in ('', '_傍晚') if (晃.出处 / f'{名}{k}.png').exists()]; return q
def 染线():
    a, e = 图(新.染线, '竿'); 件 = [(a, e, 晃.全(a), '摆', 0, 0, 0, 0)]; 长 = (126, 98, 158, 112, 84, 134); 顶 = (8, 10, 10, 10, 9, 6)
    for i in range(6): b, f = 图(新.染线, i); 件.append((b, f, 晃.全(b), '布', 56 + 顶[i], round(长[i] / 26, 1), (.0, .28, .10, .36, .22, .05)[i], 0))
    q = 拼('染线_动', 件, 28); 位 = {round(x): i for i, x in enumerate((56, 94, 133, 176, 209, 253))}
    for i, b in enumerate(q['hang']['bits'][1:]): b['period'] = round(.225 * math.sqrt(长[i]), 2); b.update(kick=9 if i == 2 else 3 if i in (1, 3) else 0)      # 摆的快慢跟长短的平方根走
    return q
def 吊板(): (a, e), (b, f) = 图(桥.吊板, '板'), 图(桥.吊板, '桶'); return 拼('吊板_动', [(a, e, 晃.全(a), '摆', 0, 3.2, 0, 0), (b, f, 晃.全(b), '摆', 64 + 127, 2.6, .16, 2.4)], 36)
def 芦苇():
    F = [图(桥.芦苇, (i - 3) / 3) for i in range(7)]; [Image.fromarray(np.hstack([f[k] for f in F])).save(D / f'芦苇_动{n}.png') for k, n in ((0, ''), (1, '_傍晚'))]; h, w = F[0][0].shape[:2]; return dict(cells=7, wind=.3, size=[w, h])
def 鸟(o, x, y, 朝, 拍, 斜=0.):
    """一只在飞的燕子，十来格宽：翅膀三个样子（扬、平、压），叉尾巴。拿细分的点子描，不抗锯齿"""
    背, 肚 = (44, 30, 30, 255), (150, 112, 86, 255); 翅 = (-1., -.15, .75, -.15)[拍 % 4]; 点 = {}
    c, s = math.cos(斜), math.sin(斜)
    def 放(u, v, col): X, Y = x + 朝 * (u * c - v * s), y + u * s + v * c; 点[int(round(Y)), int(round(X))] = col
    for t in np.linspace(0, 1, 26):
        for d in (-1, 1): 放(-2.5 - 7 * t, d * 2.3 * t ** 1.3, 背)                                  # 尾巴
        for k, 长 in ((1, 9.5), (.72, 7.5)): 放(1 - 5.2 * t ** 1.5 * (1 if k == 1 else .6), 翅 * 长 * t + (.8 if 翅 > 0 else -.4) * math.sin(math.pi * t), 背); 放(2.2 - 5.2 * t ** 1.5, 翅 * 长 * t * .9, 背)
    for u in np.arange(-3.4, 5.2, .5): r = 1.7 * math.sqrt(max(0, 1 - ((u - .6) / 4.8) ** 2)); [放(u, v, 肚 if v > .7 and u < 4 else 背) for v in np.arange(-r, r + .1, .5)]
    for (j, i), col in 点.items():
        if 0 <= j < o.shape[0] and 0 <= i < o.shape[1]: o[j, i] = col
def 燕子():
    """画布套在 泥燕窝 上：从图里 (170, 0) 起 206×190。出窝：先往下一沉再兜上去，从右上角飞出屏幕；回窝：从上头扎下来，到窝口扬翅刹住。"""
    x0, w, h = 170, 206, 190; 出路, 回路 = [], []; 沿 = lambda P, n: [tuple(np.array(P)[[max(0, min(len(P) - 1, k)) for k in (i - 1, i, i + 1, i + 2)]].T @ (.5 * np.array([-f + 2 * f * f - f ** 3, 2 - 5 * f * f + 3 * f ** 3, f + 4 * f * f - 3 * f ** 3, -f * f + f ** 3]))) for u in np.linspace(0, len(P) - 1, n) for i in [min(int(u), len(P) - 2)] for f in [u - i]]
    去, 来 = 沿([(24, 142), (52, 164), (104, 158), (146, 104), (172, 48), (198, -14)], 11), 沿([(120, -14), (128, 46), (112, 112), (70, 154), (40, 152), (24, 142)], 10); 格 = [np.zeros((h, w, 4), np.uint8)]
    for P in (去, 来):
        for i, (x, y) in enumerate(P): b = P[min(i + 1, len(P) - 1)]; a = P[max(i - 1, 0)]; o = np.zeros((h, w, 4), np.uint8); dx, dy = b[0] - a[0], b[1] - a[1]; 鸟(o, x, y, 1 if dx >= 0 else -1, i + 1 if not (P is 来 and i > 7) else 0, float(np.clip(math.atan2(dy, abs(dx) + 6), -1., 1.))); 格.append(o)
    Image.fromarray(np.hstack(格)).save(D / '燕子_动.png'); 出, 回 = list(range(1, 12)), list(range(12, 22)); return dict(cells=22, size=[w, h], sway=[0] * 64 + 出 + [0] * 47 + 回 + [0] * 90 + 出 + [0] * 71 + 回, start=0)
#  名: (人站在 x 时它在屏幕正中, 左上角 y, fade_y, 平边 [上, 下], leave)。桥腰的镜头停在 400～480，河床 740～760，中间的平台 580～600 要收干净
位 = dict(泥燕窝=(7350, 352, [316, 352, 500, 540], [True, False], -1), 吊板_动=(8070, 270, [320, 356, 500, 540], [True, False], -1), 染线_动=(8665, 370, [326, 362, 500, 540], [True, False], -1),
         芦苇_动=(6790, 1040, [630, 670, 850, 890], [False, True], 1), 石柱=(7650, 1072, [630, 670, 850, 890], [False, True], 1), 鱼篓=(8300, 1084, [630, 670, 850, 890], [False, True], 1), 石锚=(8900, 1042, [630, 670, 850, 890], [False, True], 1),
         棚杆=(10800, 492, [-9999, -9998, 246, 286], [False, True], 1), 线轴=(3570, -1405, [-9999, -9998, -1640, -1600], [False, True], 1), 锔钉=(1700, -1365, [-9999, -9998, -1640, -1600], [False, True], 1),
         沉石=(1202, -1050, [-1409, -1369, -1279, -1239], [False, True], 1))
基 = dict(线轴=1040, 锔钉=1040, 沉石=1000)      # 横着从哪儿算起（ref）；别的都是 6830
if __name__ == '__main__':
    D.mkdir(exist_ok=True); 账 = {n: f() for n, f in (('染线_动', 染线), ('吊板_动', 吊板), ('芦苇_动', 芦苇), ('燕子_动', 燕子))}
    for n, (x, y, fy, flat, lv) in 位.items():
        q = 账.setdefault(n, {}); 'size' in q or q.update(size=list(Image.open(OUT / f'新件/{n}.png').size)); w, h = q['size']; r0 = 基.get(n, R0); q.update(ref=r0, speed=1.25, at=[round(x - 240 + (x - 240 - r0) * .25 + 240 - w / 2), y if flat[0] else y - h], fade_y=fy, flat=flat, leave=lv)      # 立着的写的是底边
    z = 账['泥燕窝']; 账['燕子_动'].update(ref=R0, speed=1.25, at=[z['at'][0] + 170, z['at'][1]], fade_y=z['fade_y'], flat=z['flat'], leave=-1)
    (D / '会动.json').write_text(json.dumps(账, ensure_ascii=False, indent=1)); print({n: (q['at'], q['size']) for n, q in 账.items()})
