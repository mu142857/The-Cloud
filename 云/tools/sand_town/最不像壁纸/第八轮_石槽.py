"""第 8 轮：风蚀石的石身加五道横着的风蚀槽（sand-key，12-25，主对话定的）。照彩石头的层理，顺着石头鼓的弧往下弯；槽口上沿一线亮，底下一线暗，当中凹进去。颜色都从石头自己身上取，外形一格不动。
python3 -W ignore -B 第八轮_石槽.py     底是 第7轮/ 审过的两张，写 第8轮/风蚀石.png、晚/风蚀石.png"""
import sys; from pathlib import Path; sys.dont_write_bytecode = True
这 = Path(__file__).resolve(); 根 = 这.parents[4]; sys.path[:0] = [str(这.parents[1] / '前景')]
import numpy as np; from PIL import Image; from scipy import ndimage as ND; import 重画 as R
夹 = 根 / '云/art/sand_town/最不像壁纸'; 读 = lambda p: np.array(Image.open(p).convert('RGBA'))
梯 = [(17, 4, 3), (25, 9, 7), (34, 15, 10), (54, 28, 19), (64, 35, 24), (75, 44, 30), (102, 68, 46), (118, 82, 56), (150, 98, 65), (204, 152, 110)]      # 石头身上现有的颜色，从暗到亮
#   当中的高, 往右下斜几格, 弧, 最厚, 到身宽几成收尖
槽 = [(47, 6, 6, 6, .80), (113, -5, 9, 11, 1.), (182, 7, 7, 9, 1.), (217, 5, 5, 5, .70), (346, 9, 8, 12, 1.)]
def 画():
    a = 读(夹 / '第7轮/风蚀石.png'); o = a.copy(); 有 = a[..., 3] > 0; h, w = 有.shape; 级 = np.abs(a[..., None, :3].astype(int) - np.array(梯)).sum(-1).argmin(-1); 级 = np.where(有, 级, 0); 新 = 级.copy()
    粗, 层, 抖, 碎 = R.noise(w, h, 52, 60, 8101), R.noise(w, h, 40, 4, 8102), R.noise(w, h, 9, 2, 8103), R.noise(w, h, 6, 6, 8104); 近洞 = ND.binary_dilation(ND.binary_opening(~有, np.ones((3, 3))), np.ones((3, 3)), 4); 身 = 有 & (np.arange(h)[:, None] < 404)
    yy, xx = np.mgrid[:h, :w]; 中 = 140.; 线 = [y0 + 斜 * (xx - 中) / 90 + 弧 * (1 - ((xx - 中) / 95) ** 2) + 7 * (R.noise(w, h, 38, 500, 8110 + i) - .5) for i, (y0, 斜, 弧, 厚, 右) in enumerate(槽)]
    左沿 = np.array([np.nonzero(r)[0][0] if r.any() else 0 for r in 有]); 右沿 = np.array([np.nonzero(r)[0][-1] if r.any() else 1 for r in 有]); q = (xx - 左沿[:, None]) / np.maximum(右沿 - 左沿, 1)[:, None]
    亮口, 鼓面 = np.zeros((h, w), bool), np.zeros((h, w), bool)
    for i, ((y0, 斜, 弧, 厚, 右), L) in enumerate(zip(槽, 线)):
        宽窄 = R.noise(w, h, 34, 500, 8130 + i)[0]
        for x in range(w):
            y = int(L[0, x]); u = q[min(max(y, 0), h - 1), x]
            if not 0 <= y < h or u > 右 or u < 0: continue
            n = int(round(厚 * (.30 + 1.0 * 宽窄[x]) * min(1, (右 - u) / .34 + (.45 if 右 == 1. else 0)))); n = max(n, 1); 咬 = int(round(3.2 * (碎[(i * 31) % h, x] - .5))) if n > 3 else 0; 上 = y - n // 2 + 咬; n = max(1, n - 咬 + int(round(3 * (碎[(i * 31 + 13) % h, x] - .5))) * (n > 3))
            鼓 = int(round((8 + 13 * 宽窄[x]) * max(0, 1 - u * 1.15)))
            for k in range(-2, n + 鼓):
                v = 上 + k
                if not (0 <= v < h and 身[v, x]) or 近洞[v, x]: continue
                if k == -2:                                                       # 上沿上头再托一线，不让亮线凭空一条
                    if n > 3 and u < .5: 新[v, x] = max(新[v, x], 5)
                elif k == -1:                                                     # 槽口上沿一线亮：左边迎着日头最亮，往右收暗，风化处断一断
                    s = 9.0 - 5.2 * u - 1.2 * (n < 3) - 2.2 * (抖[v, x] < .30); 新[v, x] = max(新[v, x], int(np.clip(round(s), 4, 8))); 亮口[v, x] = s >= 6.5
                elif k == n - 1: 新[v, x] = 0 if n > 2 else 1                      # 槽底一线暗
                elif k < n - 1: 新[v, x] = 1 if k < n * .45 or u > .62 else 2      # 槽里上半最深，底下的坡面托一点光
                elif k < n + 鼓:                                                  # 槽底下的石头往外鼓，接到光，往下慢慢收掉
                    f = (k - n) / max(鼓, 1); d = 3 if f < .3 and u < .34 and n > 3 else 2 if f < .55 and u < .55 else 1
                    if 层[v, x] > .18 + f * .55: 新[v, x] = min(max(新[v, x], max(min(级[v, x], 4), 3) + d), 6); 鼓面[v, x] = 新[v, x] >= 5
    for i, L in enumerate(线):                                                    # 每道槽上头、下头各跟一两道细纹，断断续续，和槽一个走向
        for d in ((-9, 13), (-7, 19), (-12, 16), (10, -10), (-8, 22))[i]:
            for x in range(w):
                y = int(L[0, x] + d + 2 * 粗[min(h - 1, 40 * i), x])
                if 0 <= y < h - 1 and 身[y, x] and not 近洞[y, x] and 层[(y0 := 60 * i + abs(d)) % h, x] > .50 and 新[y, x] in (2, 3, 4, 5): 新[y, x] = 1 if q[y, x] > .5 else 2; 新[y + 1, x] = min(新[y + 1, x] + 1, 6) if 身[y + 1, x] and q[y, x] < .6 else 新[y + 1, x]
    改 = (新 != 级) & 有 & ~((级 >= 8) & (新 > 2)); o[改, :3] = np.array(梯, np.uint8)[新[改]]
    return a, o, 亮口 & 改, 鼓面 & 改
if __name__ == '__main__':
    出 = 夹 / '第8轮'; (出 / '晚').mkdir(parents=True, exist_ok=True); a, o, 亮, 鼓 = 画(); assert (a[..., 3] == o[..., 3]).all(); Image.fromarray(o).save(出 / '风蚀石.png')
    e = 读(夹 / '第7轮/晚/风蚀石.png'); dx, dy = 32, 8; h, w = e.shape[:2]; 暗 = ((a[..., :3].astype(int).sum(-1) - o[..., :3].sum(-1)) > 40)[dy:dy + h, dx:dx + w]; e[暗] = 0; m = 亮[dy:dy + h, dx:dx + w]; e[m] = (196, 138, 92, 120); m = 鼓[dy:dy + h, dx:dx + w] & ~m; e[m] = (176, 124, 92, 56); Image.fromarray(e).save(出 / '晚/风蚀石.png')
    print('改', int((a != o).any(-1).sum()), '颜色', len(np.unique(o[o[..., 3] > 0], axis=0)), '半透明', int(((o[..., 3] > 0) & (o[..., 3] < 255)).sum()))
