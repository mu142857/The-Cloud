"""棚子第 2 轮，照审图的话改的，第 1 轮的图不动
  python3 -B 棚子二.py   → art/sand_town/集市街上/棚子二/
棚布卷.png                六格 124×28，位置跟第 1 轮一样；改细到八格，压暗一档
摊_卖布的.png、收摊_晾布架.png    布又往下挪了两格，跟横杆之间的空更大
摊_烤饼_布_早.png          93×22，跟 摊_烤饼_布 同一个位置。早上：下半截卷上来，拿绳子兜住
伞棚的伞捆.png             66×16，左上角 镇坐标 (8414, 189)。早上和傍晚：收起来的伞捆成一捆，搁在草席上"""
import math, sys; import numpy as np; from pathlib import Path; from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); import 棚子 as 棚, 罐子摊的布 as 罐
出 = 棚.S / '棚子二'; 出.mkdir(exist_ok=True); 棚.出 = 罐.出 = 出; 绳 = 棚.绳
def 烤饼布():
    a = 棚.读('街上的棚子/摊_烤饼_布.png'); H, W = a.shape[:2]; o = np.zeros_like(a); C = ((196, 152, 114), (178, 132, 100), (160, 112, 86), (141, 92, 73), (118, 72, 58), (92, 54, 46)); 扣 = [3, 25, 45, 68, 89]
    for x in range(W):
        i = min(max(np.searchsorted(扣, x, 'right') - 1, 0), 3); s = min(max((x - 扣[i]) / (扣[i + 1] - 扣[i]), 0), 1); 兜 = 4 * s * (1 - s); d = min(abs(x - q) for q in 扣)
        上 = round(6.2 + (1.6, 2.6, 1.8, 2.4)[i] * 兜); 粗 = 6.2 + .6 * math.sin(x * .19) - 1.7 * math.exp(-(d / 1.8) ** 2) - (1.5 if x in (0, W - 1) else 0); 下 = round(上 + 粗)
        o[:上 + 1, x] = a[:上 + 1, x]; o[上 - 1, x, :3] = o[上 - 1, x, :3] * .84                                       # 卷压在布上的一道影
        for y in range(上, 下 + 1):
            v = (y - 上) / (下 - 上); k = 0 if v < .12 and d > 1 else 1 if v < .38 else 2 if v < .62 else 3 if v < .86 else 4; 口 = .50 + .09 * math.sin(x * .15 + 1)
            if abs(v - 口) < .09: k = min(k + 1, 5)
            if d in (2, 3) and .2 < v < .6: k += 1
            o[y, x] = (*C[k], 255)
        if 78 <= x < 88: [o.__setitem__((y, x), (*C[2 if y < 下 + 2 else 3 if x % 4 else 4], 255)) for y in range(下, min(下 + 1 + round(4 * math.sin((x - 77) / 11 * math.pi)), H))]      # 有一角没卷紧，耷拉出来
    for n, x in enumerate(扣):
        下 = np.flatnonzero(o[:, x, 3])[-1]
        for y in range(0, 下 + 2):
            for dx in (0, 1): o[y, min(x + dx, W - 1)] = (*绳[min((0 if 5 <= y < 9 else 1 if y < 下 - 1 else 2) + dx, 2)], 255)
        for j in range((3, 2, 4, 2, 3)[n]): o[min(下 + 1 + j, H - 1), min(x + (j > 1) * (1 if n % 2 else -1), W - 1)] = (*绳[1 + j % 2], 255)
    棚.存(o, '摊_烤饼_布_早')
def 伞捆():
    o = np.zeros((16, 66, 4), np.uint8); 粉 = ((226, 156, 138), (200, 124, 112), (166, 92, 86), (122, 64, 62)); 褐 = ((178, 126, 90), (142, 92, 70), (110, 66, 54), (74, 42, 38)); 米 = ((214, 174, 124), (184, 140, 100), (148, 106, 78), (104, 70, 56)); 柄 = ((128, 84, 64), (76, 44, 38))
    def 伞(头, 向, 中, 长, C):
        """一把收起来的伞，横着放。头 = 伞面粗的那头在哪一列，往 向 那边收成尖；粗头外面是伞柄，末了一个弯钩"""
        for i in range(1, 11):
            for dy in (0, 1): o[中 + dy, 头 - 向 * i] = (*柄[dy], 255)
        x = 头 - 向 * 11; o[中 - 2:中 + 2, x] = (*柄[0], 255); o[中 - 3, x + 向] = (*柄[0], 255); o[中 - 3, x + 2 * 向] = (*柄[1], 255); o[中 - 2, x + 3 * 向] = (*柄[1], 255); o[中 + 1, x] = 0
        for i in range(长):
            u = i / 长; 上 = 2 if u < .66 else 1 if u < .9 else 0; 下 = 3 if .06 < u < .42 else 2 if u < .74 else 1; x = 头 + 向 * i
            for y in range(中 - 上, 中 + 下 + 1):
                k = 0 if y == 中 - 上 else 3 if y == 中 + 下 else 1 if y < 中 + (u < .5) else 2
                if i < 2 and y in (中 - 上, 中 + 下): continue
                o[y, x] = (*C[k], 255)
            if .1 < u < .8 and i % 9 < 7: o[中 + 1 - (i % 9 > 3), x] = (*C[2], 255)                       # 收拢的褶，顺着伞身斜一道
            if i in (13, 14): o[中 - 上:中 + 下 + 1, x] = (*C[3 if i == 14 else 2], 255)                    # 系伞的带子
        for i in range(3): o[中, 头 + 向 * (长 + i)] = (*柄[1], 255)
    伞(50, -1, 4, 37, 米); 伞(15, 1, 12, 39, 褐); 伞(13, 1, 8, 40, 粉)
    for x in (21, 41):
        列 = np.flatnonzero(o[:, x, 3]); t, b = 列[0], 列[-1]
        for y in range(max(t - 1, 0), min(b + 1, 16)):
            for dx in (0, 1): o[y, x + dx + (y > 8)] = (*绳[min((0 if y < t + 3 else 1 if y < b - 2 else 2) + dx, 2)], 255)
    棚.存(o, '伞棚的伞捆')
if __name__ == '__main__':
    罐.粗细, 罐.压暗, 罐.勒进 = [6.4, 8, 8, 6.8, 6.6, 5.6], 1, 1.6; 罐.存(np.concatenate([罐.卷(v) for v in (0, 22, 44, 66, 88, 108)], 1), '棚布卷')
    棚.露空('摊子近看/摊_卖布的.png', '摊_卖布的', [5, 18, 33, 45, 61, 73, 82], 4.6, 3, 86, 低=4); 棚.露空('布庄/收摊_晾布架.png', '收摊_晾布架', [2, 15, 29, 41], 3.8, 0, 45, 低=4); 烤饼布(); 伞捆()
