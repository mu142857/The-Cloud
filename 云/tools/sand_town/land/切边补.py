"""前景里真被图边切掉、画面上又露得出来的四件，把轮廓画完整（不羽化）。名单从 前景切边.py 来。
读原图（别的对话画的，不动），补好的存 云/art/sand_town/前景/切边补/，同名直接换上，大小和位置不变。"""
import numpy as np, sys
from pathlib import Path
from PIL import Image
A = Path(__file__).resolve().parents[4] / '云/art/sand_town'; 出 = A / '前景/切边补'
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def 开(p): return np.array(Image.open(A / p).convert('RGBA'))
def 存(a, n, o): 出.mkdir(parents=True, exist_ok=True); assert a.shape == o.shape and set(np.unique(a[..., 3])) <= {0, 255}; Image.fromarray(a).save(出 / f'{n}.png'); print(n, '改', int((a != o).any(-1).sum()))
def 削顶(a, 点, 亮, 暗, 亮段):
    """把顶削成 点 连起来的样子：点 是 (x, 顶在第几行)，台阶是实的。亮段里的顶上一格受光，台阶根下压暗"""
    H, W = a.shape[:2]; xs = [p[0] for p in 点]; 顶 = [点[max(i for i, x in enumerate(xs) if x <= k)][1] if k >= xs[0] else None for k in range(W)]
    for x, t in enumerate(顶):
        if t is None: continue
        a[:t, x] = 0
        if a[t, x, 3]:
            a[t, x, :3] = 亮 if any(l <= x < r for l, r in 亮段) else a[min(t + 2, H - 1), x, :3]
            if x and 顶[x - 1] is not None and 顶[x - 1] > t:                    # 朝左的小断面
                for y in range(t, min(顶[x - 1], H)): a[y, x, :3] = 亮 if y == t else 暗
def main():
    # 1 沟底石头缝右边那块石头：顶是一刀平的，47 格长，还压着一条亮线
    整 = 开('前景/重画/凉沟/沟底/10_前景远_石头缝.png'); l, t = Image.fromarray(整).getbbox()[:2]; o = 整[t:t + 252, l:l + 151].copy(); a = o.copy(); 亮, 暗 = C('b9825a'), C('1d1008')      # 整张大图，只动装图时裁出来的那块
    a[0:2] = np.where(a[0:2, :, 3:] > 0, np.roll(a, -3, 0)[0:2], a[0:2])                           # 先去掉那条直的亮线
    削顶(a, [(22, 26), (25, 23), (29, 21), (31, 17), (38, 18), (43, 14), (45, 13), (56, 14), (61, 10), (63, 9), (72, 10), (79, 8), (82, 5), (84, 4), (99, 5), (106, 3), (116, 4), (123, 2), (140, 3), (146, 1)], 亮, 暗, ((31, 35), (45, 51), (63, 67), (84, 93), (106, 109), (123, 131)))
    新 = 整.copy(); 新[t:t + 252, l:l + 151] = a; 存(新, '10_前景远_石头缝', 整)
    # 2 水底沉石左脚：竖着切的，改成斜着没进水底的坡
    o = 开('前景/重画/新件/沉石.png'); a = o.copy(); 坡 = [10, 10, 9, 8, 7, 7, 5, 4, 4, 2, 1, 1, 0]
    for i, n in enumerate(坡): a[37 + i, :n] = 0
    for i, n in enumerate(坡[5:11], 5):
        if a[37 + i, n, 3]: a[37 + i, n, :3] = C('2a1418')
    存(a, '沉石', o)
    # 3 石榴最上头那只的萼：顶上齐平，开成几个尖
    o = 开('前景/重画/前景_石榴.png'); a = o.copy()
    for x, k in zip(range(104, 118), (1, 0, 0, 2, 4, 3, 0, 0, 1, 4, 4, 2, 0, 1)): a[:k, x] = 0      # 三个尖，当中是口
    for x in (105, 110, 116): a[0, x, :3] = C('d09a6a')
    存(a, '前景_石榴', o)
    # 4 瓜的把：顶到图边没了，改成耷拉在瓜上
    o = 开('前景/重画/前景_一筐瓜.png'); a = o.copy(); 深, 沿 = C('1c0f0c'), C('8a5a3a')
    for x, y in ((79, 0), (80, 0), (78, 1), (79, 1), (77, 2), (78, 2), (76, 3), (77, 3), (75, 4), (76, 4), (75, 5), (76, 5), (75, 6), (76, 6), (74, 7), (75, 7), (76, 7)): a[y, x, :3] = 深
    for x, y in ((77, 1), (76, 2), (75, 3), (74, 4), (74, 5)): a[y, x, :3] = 沿
    for x, y in ((77, 4), (77, 5), (77, 6), (77, 7), (76, 8), (75, 8)): a[y, x, :3] = (a[y, x, :3] * .72).astype(np.uint8)
    存(a, '前景_一筐瓜', o)
if __name__ == '__main__': main()
