"""配「头顶有实的顶灯就照不穿」的另外两处（前三处在 遮挡三样.py，罐子摊在 罐子摊的布.py）
  python3 -B 棚子.py   → art/sand_town/集市街上/棚子/   源图只读
伞棚的草席.png    74×30，左上角 镇坐标 (8411, 200)。两张草席搭在卖伞的矮梁上，整天都在，早上和傍晚伞收了头顶也是实的
摊_卖布的.png、收摊_晾布架.png    跟现在的一样大、一样的位置。布不再顶着横杆，用绳扣吊着，扣和扣之间垂下来一截，露空"""
import math; from pathlib import Path; import numpy as np; from PIL import Image
S = Path(__file__).resolve().parents[3] / 'art/sand_town/集市街上'; 出 = S / '棚子'; 出.mkdir(parents=True, exist_ok=True)
读 = lambda p: np.array(Image.open(S / p).convert('RGBA')); 存 = lambda a, n: Image.fromarray(np.where(a[..., 3:] > 0, a, 0).astype(np.uint8)).save(出 / f'{n}.png', optimize=True)
绳 = ((222, 186, 136), (176, 132, 92), (120, 82, 60)); 草 = ((222, 188, 132), (192, 152, 100), (164, 122, 80), (134, 96, 66), (102, 70, 52), (74, 48, 40))
def 草席():
    a = np.zeros((30, 74, 4), np.uint8)
    for x0, x1, 底, 顶, 斜, 种 in ((35, 72, 17, 5, .07, 3), (1, 41, 21, 4, -.06, 11)):                      # 右边那张在后头、短一点；左边那张压着它
        r = np.random.default_rng(种); 束 = []; x = x0
        while x < x1: w = int(r.choice([3, 4, 5, 6])); 束.append((x, min(x + w, x1), r.uniform(-1, 1), int(r.integers(0, 4)))); x += w        # 一束一束的草，宽窄、深浅、长短都不一样
        for n, (l, q, 深, 须) in enumerate(束):
            for x in range(l, q):
                坠 = 1.8 * math.sin((x - x0) / (x1 - x0) * math.pi); 边 = 底 + 斜 * (x - x0) + 坠; t = 顶 - round(.9 * math.sin((x - x0) / (x1 - x0) * math.pi)); 完 = round(边 + 须 - (x in (l, q - 1)) * (1 + (n % 2)))
                for y in range(t, 完 + 1):
                    v = (y - t) / (边 - t); k = 0 if y == t else 1 if v < .16 else 2 if v < .52 + .10 * 深 else 3 if v < .88 else 4
                    if x == q - 1 and v > .2: k += 1                                                      # 束和束之间压下去的那道
                    if x == l and .2 < v < .7 and 深 > .2: k -= 1
                    扎 = y - round(t + (边 - t) * .60 + 坠 * .3)                                          # 一道编绳，绕过每一束，束中间鼓出来接着光
                    if 扎 == 0: k = 1 if l < x < q - 1 else 3
                    elif 扎 == 1: k = max(k, 3) + 1
                    a[y, x] = (*草[min(max(k, 0), 5)], 255)
        if x0 < 10:                                                                                 # 左边那张压在右边那张上的影子
            for y in range(5, 25):
                for x in (41, 42):
                    if a[y, x, 3]: a[y, x, :3] = (a[y, x, :3] * (.66 if x == 41 else .8)).astype(int)
    for x, 长 in ((8, 4), (32, 3), (61, 5)):                                                        # 绑在梁上的三道绳
        for y in range(2, 13):
            for dx in (0, 1): a[y, x + dx] = (*绳[min((0 if y < 5 else 1 if y < 9 else 2) + dx, 2)], 255)
        for j in range(长): a[13 + j, x + (j > 1)] = (*绳[1 + j % 2], 255)
    存(a, '伞棚的草席')
def 露空(p, 名, 扣, 深, x0, x1, 杆底=3, 低=2):
    """扣 = 绳扣在哪几列；深 = 中间最多垂几格。布脚不动，只把上沿削成一兜一兜"""
    a = 读(p); o = a.copy(); 扣 = sorted(扣)
    for x in range(x0, x1):
        if not a[杆底 + 1, x, 3] and not a[杆底 + 8, x, 3]: continue
        i = min(max(np.searchsorted(扣, x, 'right') - 1, 0), len(扣) - 2); l, r = 扣[i], 扣[i + 1]; s = min(max((x - l) / (r - l), 0), 1); g = 低 + round((深 + (i % 3 - 1) * .8) * (4 * s * (1 - s)) ** .8); t = 杆底 + g; o[杆底:t, x] = 0
        if not a[t, x, 3]: continue
        c = a[t:t + 9, x, :3].astype(float); o[t, x, :3] = np.minimum(c[0] * 1.13 + 6, 255); o[t + 1, x, :3] = c[1] * .84                      # 折回来的上边：一线亮，底下压一道影
        d = min(x - l, r - x); 褶 = [t + 2 + j for j in range(7) if abs(d - 1 - j * .9) < .6]                                                # 从扣上斜着散开的褶
        for y in 褶: o[y, x, :3] = a[y, x, :3] * .88
    for n, x in enumerate(扣):
        for y in range(杆底 - 3, 杆底 + 低 + 2): 
            for dx in (0, 1): o[y, x + dx] = (*绳[(0 if y < 杆底 else 1) + dx * (y >= 杆底 - 1)], 255)
        o[杆底 + 低 + 1, x - 1 + 2 * (n % 2) + (n % 2)] = (*绳[1], 255); o[杆底 + 低 + 2, x + n % 2] = (*绳[2], 255)
    存(o, 名)
if __name__ == '__main__':
    草席(); 露空('摊子近看/摊_卖布的.png', '摊_卖布的', [5, 18, 33, 45, 61, 73, 82], 4.2, 3, 86); 露空('布庄/收摊_晾布架.png', '收摊_晾布架', [2, 15, 29, 41], 3.4, 0, 45)
