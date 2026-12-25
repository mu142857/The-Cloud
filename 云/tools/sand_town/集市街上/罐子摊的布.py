"""罐子摊平时那样：布片之间留出见天的缝，杆子上绑着卷起来的一大卷。放下来的整幅归 sand-things（每样东西谁要/帘子.py），条纹、宽窄照它的数，两边接得上。
python3 -B 罐子摊的布.py  → art/sand_town/集市街上/罐子摊的布/
摊_卖罐子的_布.png  112×37，跟原来那张一样大、一样的位置；只在三个系点底下把布削开，留下的布一格颜色没动，缝边上压一道卷边
摊_卖罐子的_货.png  100×102，架子顶上那块黑底打开，剩一溜高高低低的后挡板；罐子一格没动
棚布卷.png          六格 124×28，左上角 镇坐标 (6874, 189)。第 0 格是平时；1～5 格是松手以后，从西往东一道一道松开，跟 帘子.搭 的 22 格一步对着"""
import math, os, sys; from pathlib import Path; import numpy as np; from PIL import Image
云 = Path(__file__).resolve().parents[3]; 件 = 云 / 'art/sand_town/沙漠房子/成品/集市'; 出 = 云 / 'art/sand_town/集市街上/罐子摊的布'; 出.mkdir(parents=True, exist_ok=True); os.chdir(云.parent / 'cloud_steam')
sys.path.insert(0, str(云 / 'tools/sand_town/每样东西谁要')); import 帘子 as 帘
开 = lambda n: np.array(Image.open(件 / f'{n}.png').convert('RGBA')); 存 = lambda a, n: Image.fromarray(np.where(a[..., 3:] > 0, a, 0).astype(np.uint8)).save(出 / f'{n}.png', optimize=True)
黄 = [(248, 224, 167), (238, 200, 126), (223, 172, 91), (202, 143, 65), (172, 112, 48), (135, 80, 38)]; 灰 = [(239, 225, 201), (218, 199, 174), (196, 172, 149), (169, 140, 121), (134, 103, 90), (91, 64, 59)]
def 压(c, k):
    """照这块布自己的那一溜颜色，往暗里或者亮里挪 k 档"""
    q = min((sum((int(a) - b) ** 2 for a, b in zip(c, v)), n, i) for n, L in enumerate((黄, 灰)) for i, v in enumerate(L)); L = (黄, 灰)[q[1]]; return L[min(max(q[2] + k, 0), 5)]
# ------------------------------------------------ 布：三道缝，各歪各的，越往下越宽
缝 = [(25, [(5, .8), (12, 1.6), (22, 2.4), (37, 4.0)], .06), (52, [(5, .6), (12, 2.0), (25, 2.5), (37, 4.0)], -.05), (76, [(5, .8), (12, 2.0), (24, 3.0), (37, 4.2)], .04)]
def 布():
    a = 开('摊_卖罐子的_布'); o = a.copy()
    for n, (中, 宽, 斜) in enumerate(缝):
        边 = []
        for y in range(5, a.shape[0]):
            w = np.interp(y, *zip(*宽)); c = 中 + 斜 * (y - 5) + .3 * math.sin(y * .3 + n * 2); l, r = round(c - w), round(c + w); o[y, l:r + 1] = 0; 边.append((y, l - 1, r + 1))
        for i, (y, l, r) in enumerate(边):                       # 卷边：左边那片的边背光，右边那片的边挨着天，亮一点（头一道缝后头是墙不是天，也压暗，才看得出是缝）
            if o[y, l, 3]: o[y, l, :3] = 压(o[y, l, :3], 1)
            if o[y, r, 3]: o[y, r, :3] = 压(o[y, r, :3], 1 if n == 0 else -1)
    存(o, '摊_卖罐子的_布'); print('布 缝', [int((o[24, c - 7:c + 8, 3] == 0).sum()) for c, _, _ in 缝])
# ------------------------------------------------ 货：黑底打开，剩一溜后挡板
def 货():
    a = 开('摊_卖罐子的_货'); o = a.copy(); 暗 = a[..., :3].astype(int).sum(-1) < 140; 板 = [(10, 19, 29), (19, 27, 27), (27, 38, 30), (38, 46, 28), (46, 57, 26), (57, 66, 29), (66, 75, 27), (75, 84, 30), (84, 92, 28)]
    for n, (x0, x1, 顶) in enumerate(板):
        for x in range(x0, x1):
            t = 顶 + (x == x0) + (n % 3 == 1 and x >= x1 - 3) + (n % 4 == 2 and x < x0 + 3); y = np.arange(44); m = 暗[:44, x] & (a[:44, x, 3] > 0); o[:44, x][m & (y < t)] = 0
            for d, c in ((0, (150, 92, 62)), (1, (86, 46, 36))):                       # 板头挨着天的那一线
                if m[t + d]: o[t + d, x, :3] = c
            if x == x0 and n: 
                for yy in range(t + 2, 44): o[yy, x, :3] = (22, 5, 5) if m[yy] else o[yy, x, :3]
            elif (x + n) % 4 == 1:
                for yy in range(t + 3, 42): o[yy, x, :3] = (58, 27, 23) if m[yy] and (yy * 3 + n) % 13 > 4 else o[yy, x, :3]
    存(o, '摊_卖罐子的_货')
# ------------------------------------------------ 卷：搁在横杆上头，西半截厚（布长），东半截薄；绳子连杆子一起勒住
CW, CH, OX, OY = 124, 28, 6874, 189; 头 = 6882 - OX; 杆 = 206 - OY
绳 = [(5, 0), (24, 1), (46, 0), (60, 1), (82, 0), (103, 1)]
粗细, 压暗, 勒进 = [10.5, 13, 13, 10.4, 10, 8.5], 0, 2.6      # 棚子二.py 会改细、压暗再出一张
def 卷(松=0):
    """松 = 从西头起松开了多少格"""
    o = np.zeros((CH, CW, 4), np.uint8); 剩 = [x for x, _ in 绳 if x >= 松] or [999]
    for u in range(min(松, 108), 108):
        西 = u < 50; c = next(c for a, b, c in (帘.条 if 西 else 帘.东条) if a <= u - (0 if 西 else 50) < b); L = 黄 if c is 帘.Y else 灰
        近 = min(剩, key=lambda x: abs(x - u)); d = abs(u - 近); 粗 = np.interp(u, [0, 1.5, 47, 53, 106, 107], 粗细) + .5 * math.sin(u * .23 + 1) - 勒进 * math.exp(-(d / 2.4) ** 2)
        散 = max(0, 1 - (u - 松) / 16) if 松 else 0; 底 = 杆 + round(散 * 散 * 5); 顶 = round(杆 + 1 - 粗 + 散 * 3); 高 = 底 - 顶
        for y in range(顶, 底 + 1):
            v = (y - 顶) / 高
            k = 0 if v < .10 or y == 顶 else 1 if v < .34 else 2 if v < .60 else 3 if v < .84 else 4
            褶 = d in (2, 3, 4, 5) and u - 近 != 1 and ((.16 + .10 * (d - 2) < v < .34 + .08 * (d - 2)) or (d < 4 and .62 < v < .80)); k += bool(褶)      # 绳子勒出来的两道褶，从绳边斜着散开
            口 = .47 + .045 * math.sin(u * .17) + .03 * math.sin(u * .49)                                    # 布头压在外头那道边：上头一线亮，底下一线影
            if 0 <= v - 口 < 1.3 / 高: k = min(k + 2, 4) if not 褶 else 4
            elif not 压暗 and -1.2 / 高 < v - 口 < 0: k = max(k - 1, 0)
            里 = .72 + .03 * math.sin(u * .27 + 2)
            if u % 50 < 9 and 0 <= v - 里 < 1.1 / 高: k = min(k + 1, 5)                                     # 两头看得见里头又一层
            o[y, 头 + u] = (*L[min(k + 压暗 * (y > 顶), 5)], 255)
    for i, (u, s) in enumerate(绳):
        if u < 松: continue
        t = np.flatnonzero(o[:, 头 + u, 3])[0]; b = 杆 + 4; f = 1 if s else -1                                # 从卷上头绕到杆子底下
        for y in range(t - 1, b + 1):
            v = (y - t) / (b - t); x = 头 + u + round((v - .5) * 2 * f); C = ((230, 200, 150), (198, 158, 110)) if v < .25 else ((188, 148, 100), (138, 98, 68)) if v < .7 else ((128, 90, 64), (92, 60, 46)); o[y, x] = (*C[0], 255); o[y, x + 1] = (*C[1], 255)
        x = 头 + u + (1 if f > 0 else -1); y = 杆 - 1
        for dx, dy, c in ((0, 0, (236, 208, 160)), (1, 0, (196, 156, 108)), (0, 1, (170, 128, 88)), (1, 1, (118, 80, 58)), (-1, 1, (170, 128, 88)), (2, 0, (138, 98, 68))): o[y + dy, x + dx] = (*c, 255)      # 疙瘩
        for j in range((5, 3, 6, 4, 3, 5)[i]): o[min(y + 2 + j, CH - 1), x + (j > 1) * f + (j > 3) * f] = (*((206, 166, 116) if j % 2 else (170, 128, 88)), 255)
    for x, y in 梯:
        X, Y = x + 6872 - OX, y + 204 - OY
        if 0 <= X < CW and 0 <= Y < CH: o[Y, X] = 0
    return o
梯 = set(帘.梯子())
if __name__ == '__main__':
    布(); 货(); 存(np.concatenate([卷(v) for v in (0, 22, 44, 66, 88, 108)], 1), '棚布卷')
