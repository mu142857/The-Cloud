"""渠尾涨水：浪头从东往西推，只往西冲。三种人各走 400 回，来回都算。python3 -B 涨水_核.py（sand-things）
一口气 9.5 秒，0 = 大喝水的开始吸：3 秒吸、2.5 秒停、4 秒吐。"""
import random
T, 干, 到, 浪, 冲, 跑 = 9.5, 3.9, 7.0, 420, 260, 150      # 干 = 台面露出来；到 = 浪头过梯脚；浪、冲、跑 都是像素每秒
顶回 = 20; 抖水 = 1.0      # 被浪冲回去的：趴着等水退干，再过这么久才站起来，抢不到下一口气的头
起身 = 1.6      # 冲回石墩上，趴着、抖水、站起来
西, 东 = 700, 1524; 墩 = [(664, 700), (940, 970), (1250, 1284), (1524, 1560)]
def 淹(x, t): u = t % T; a = 到 + (东 - x) / 浪; return u >= a or u < 干 or a >= T and u < a - T      # 淹着的时候：浪头过了以后到退干
def 稳(x): return next((i for i, (a, b) in enumerate(墩) if a <= x <= b), None)
def 走(向, 人, r, 速=跑):
    回到 = 0; 连 = 0; 趴 = False
    # 往东被浪赶上：越过身后那块，冲回再往西一块（梯脚前那段 → 石墩一，中段、西段 → 渠口高处）。连着冲了三回，第四回只冲到身后那块，再从头数。
    # 水满着的时候从石墩上迈下去，离石墩不到 顶回 像素：只是被顶回原来这块，不算冲
    x = 墩[0][1] if 向 > 0 else 墩[3][0]; t = r.uniform(0, T); 冲过 = 0; t0 = t; 冲着 = False; 等 = 0; dt = .02
    while t - t0 < 240:
        i = 稳(x); u = t % T
        if (x >= 东 if 向 > 0 else x <= 西): return t - t0, 冲过
        if 冲着:
            x -= 冲 * dt; j = 稳(x)
            if j is not None and (向 < 0 or j <= 回到):
                冲着 = False; 等 = t + (起身 if 向 > 0 else .8)      # 往西是顺着水漂，脚一沾石墩就接着走
                if 趴: 等 = max(等, t + (干 - t) % T + 抖水)
                等 += r.uniform(0, .5) * (向 > 0)      # 人的手没那么准
            t += dt; continue
        if i is None and 淹(x, t):
            冲着 = True; 冲过 += 1; 身后 = max(q for q, (a, b) in enumerate(墩) if a <= x) if 向 > 0 else 0
            if 向 > 0 and x - 墩[身后][1] < 顶回: 回到 = 身后; 冲过 -= 1; 趴 = False
            elif 向 > 0: 趴 = True; 连 += 1; 回到 = 身后 if 连 % 4 == 0 else max(0, 身后 - 1)
            t += dt; continue
        走吗 = True
        if t < 等: 走吗 = False
        elif i is not None:
            if 人 == '看懂了的': 走吗 = 干 + .25 <= u < 到 - 1.5 + (.6 if 向 < 0 else 0)      # 退干了才下来，听见吼就不下了
            elif 人 == '慢半拍的': 走吗 = 干 + .9 <= u < 到 - 1.2
            elif 人 == '熟了的':      # 算得出跑不跑得到下一块，跑得到就不停
                b = 墩[i + 1][0] if 向 > 0 else 墩[i - 1][1]; 走吗 = u >= 干 + .1 and u + abs(b - x) / 速 < 到 + (东 - (b if 向 > 0 else x)) / 浪 - .1
            elif 人 == '回来顺着水的': 走吗 = u >= 到 - .2 or u < 2.
        if 走吗: x += 向 * 速 * dt
        t += dt
    return None, 冲过
if __name__ == '__main__':
    import statistics as S
    for 向, 名 in ((1, '往东'), (-1, '往西')):
        for 人, v in (('闷头跑', 150), ('闷头快跑', 225), ('看懂了的', 150), ('慢半拍的', 150), ('熟了的', 225)) + ((('回来顺着水的', 150),) if 向 < 0 else ()):
            r = random.Random(5); L = [走(向, 人, r, v) for _ in range(400)]; ok = [a for a, _ in L if a is not None]
            print(名, 人, f'走得到 {len(ok) / 4:.0f}%', f'中位 {S.median(ok):.1f} 秒，最长 {max(ok):.1f}' if ok else '', f'一次没被冲 {sum(1 for a, c in L if c == 0 and a) / 4:.0f}%', f'平均冲 {S.mean(c for _, c in L):.1f} 回')
    for a, b in ((700, 940), (970, 1250), (1284, 1524)): print('往东', a, b, '最晚能等', round(max(q / 100 for q in range(0, 500) if all(干 + q / 100 + (x - a) / 跑 < 到 + (东 - x) / 浪 for x in range(a, b + 1, 4))), 2))
    for a, b in ((1524, 1284), (1250, 970), (940, 700)): print('往西', a, b, '最晚能等', round(max(q / 100 for q in range(0, 700) if all(干 + q / 100 + (a - x) / 跑 < 到 + (东 - x) / 浪 for x in range(b, a + 1, 4))), 2))
