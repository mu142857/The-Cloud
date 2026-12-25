"""渠尾涨水第二回：石墩二倒了，水往回吸的时候往东拉。水面照 flood.gd 的 level() 算。python3 -B 涨水_第二回_核.py（sand-lift）
一口气 9.5 秒，0 = 大喝水的开始吸；w = 浪头过梯脚几秒。数在 cloud_steam/data/flood.json 的 again。"""
import json, os, random, statistics as S
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../cloud_steam/data/flood.json')))
A = D.get('again', {'pull': 330, 'turn': [2.35, 2.85], 'deep': 8}); T = 9.5
墩 = [tuple(q) for i, q in enumerate(D['stones']) if i != 1]
def 路(x):
    q = D['road']
    for a, b in zip(q, q[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * max((x - a[0]) / (b[0] - a[0]), 0)
    return q[-1][1]
def 缓(a, b, v): k = min(max((v - a) / (b - a), 0), 1); return k * k * (3 - 2 * k)
def 深(x, w):
    d = w * D['speed'] - (D['east'] - x)
    if w < -1 or d < 0: return -12
    top = 路(x) + 1; flat = -1133 + 23 * min(max((w - 3.3) / 3.1, 0), 1.15) ** 1.25; up = min(max(d / 42, 0), 1)
    return 路(x) - min(top - (top - flat) * up * up * (3 - 2 * up), 路(x) + 12)
def 往哪(w): return -1 + 2 * 缓(*A['turn'], w)
def 稳(x): return next((i for i, (a, b) in enumerate(墩) if a <= x <= b), None)
def 走(人, r, 速, dt=1 / 60):
    x = 墩[0][1] - 4; t = r.uniform(0, T); t0 = t; st = '走'; 等 = 0; 冲 = 0; 连 = 0; 记 = []; 学会 = False
    while t - t0 < 300:
        t += dt; u = t % T; w = u - 7 if u >= 6.55 else u + T - 7
        if w > 6.8: w = -9
        i = 稳(x)
        if st == '走' and x >= 墩[-1][0]: return t - t0, 冲, 记
        if st == '等':
            if t >= 等: st = '走'
            continue
        if st == '西':
            x = max(x - D['carry'] * dt, 712 if 送 else 0)
            if 送:
                if 往哪(w) > 0: st = '东'; 记.append('水转过来送回来')
                continue
            k = max((q for q in range(3) if 墩[q][0] <= x + 40), default=0)
            if x <= 墩[到][1] + 8: x = sum(墩[到]) / 2; st = '等'; 等 = t + .32 + ((.8 + r.uniform(.1, .6) + 1.0) if 趴 else 0)
            continue
        if st == '东':
            v = A['pull'] * max(往哪(w), 0) * min(max((深(x, w) - 2) / 6, 0), 1); x += v * dt
            k = next((q for q in range(3) if 墩[q][0] > x - 8), 2)
            if x >= 墩[k][0] - 8: x = sum(墩[k]) / 2; st = '等'; 等 = t + .32; 记.append('漂到石墩%d' % (k + 1))
            elif 深(x, w) < 2.6: st = '等'; 等 = t + 1.0; 记.append('半路搁下 %d' % x)
            continue
        dp = 深(x, w); 东向 = 往哪(w) > 0
        if i is None and dp > (A['deep'] if 东向 else 4):
            if 东向 and x < D['stones'][-1][0]: st = '东'; continue
            if not 东向:
                到 = max(q for q in range(3) if 墩[q][0] <= x or q == 0); 趴 = not (x - 墩[到][1] < 20 and w * 420 - (1524 - x) > 160); 送 = False
                if 趴: 冲 += 1; 连 += 1; 送 = 连 % 3 == 0 and 到 == 0
                st = '西'; 学会 = 连 >= 2; continue
        走吗 = True
        if i is not None:
            if 人 == '等退干的': 走吗 = 3.9 + .25 <= u < 5.5
            elif 人 == '等退干的，冲两回改了主意': 走吗 = (.3 <= u < 2.2) if 学会 else 3.9 + .25 <= u < 5.5
            elif 人 == '看着水草的': 走吗 = .55 <= u < 2.0
            elif 人 == '下得晚的': 走吗 = 1.6 <= u < 2.6
            elif 人 == '下得早的': 走吗 = w >= 1.9 and u < 7 or u > 9.2
        if 走吗: x += 速 * dt
    return None, 冲, 记
if __name__ == '__main__':
    print('水多深（x 700 / 1000 / 1240）'); [print('  吸了 %.1f 秒' % u, [round(深(x, u + 2.5), 1) for x in (720, 1000, 1240)], '往东 %.2f' % 往哪(u + 2.5)) for u in (0, .3, .6, 1, 1.5, 2, 2.5, 3)]
    for 人, 速 in (('闷头跑', 150), ('闷头快跑', 225), ('看着水草的', 150), ('下得早的', 150), ('下得晚的', 150), ('等退干的', 150), ('等退干的', 225), ('等退干的，冲两回改了主意', 150)):
        r = random.Random(5); L = [走(人, r, 速) for _ in range(300)]; ok = [a for a, _, _ in L if a]
        print(人, 速, '走得到 %.0f%%' % (len(ok) / 3), '中位 %.1f 最长 %.1f' % (S.median(ok), max(ok)) if ok else '', '平均冲 %.1f 回' % S.mean(c for _, c, _ in L), L[0][2])
