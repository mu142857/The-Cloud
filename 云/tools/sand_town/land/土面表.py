"""量露在外面的墙和土面：一块 100×80 的窗里，前三种颜色（每 8 个数并一档）占七成以上就算，挨着的窗并成一块。
土面表.py 拍好的夹子 [输出.png]　天（亮度 .68 以上）占一成以上的窗、章鱼那一格不算。按 块多大 × 占多少 排。只报数，好不好看还得自己看。"""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
def lum(a): c = a / 255.; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); return np.cbrt(c @ [.2126, .7152, .0722])
R = []
for f in sorted(Path(sys.argv[1]).glob('*.png')):
    a = np.asarray(Image.open(f).convert('RGB')).astype(int)
    if a.shape[:2] != (270, 480): continue
    天 = lum(a.astype(float)) > .68; q = (a >> 3) @ [1024, 32, 1]; 值, k = np.unique(q, return_inverse=True); k = k.reshape(q.shape); n = np.bincount(k.ravel()); 多 = np.argsort(-n)[:40]; 积 = np.stack([np.pad((k == i).astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1) for i in 多]); 天积 = np.pad(天.astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    窗 = lambda S: S[..., 80::10, 100::10] - S[..., :-80:10, 100::10] - S[..., 80::10, :-100:10] + S[..., :-80:10, :-100:10]
    占 = np.sort(窗(积), 0)[-3:].sum(0) / 8000.; 占 = np.where(窗(天积) > 800, 0, 占); m = 占 >= .70
    if not m.any(): continue
    y, x = np.nonzero(m); 盖 = np.zeros((270, 480), bool)
    for v, u in zip(y, x): 盖[v * 10:v * 10 + 80, u * 10:u * 10 + 100] = 1
    R.append((盖.mean(), 占.max(), f.stem, (int(x.min() * 10), int(y.min() * 10), int(x.max() * 10 + 100), int(y.max() * 10 + 80))))
R.sort(reverse=True); print('一共', len(R), '屏')
for s, t, n, b in R: print(f'{n}\t盖住 {s:.0%}\t最平处前三色 {t:.0%}\t{b}')
if len(sys.argv) > 2:
    W = Image.new('RGB', (5 * 388, 6 * 220))
    for i, (_, _, n, b) in enumerate(R[:30]): j = Image.open(Path(sys.argv[1]) / f'{n}.png').convert('RGB'); ImageDraw.Draw(j).rectangle(b, outline=(255, 255, 255)); W.paste(j.resize((384, 216), Image.LANCZOS), (i % 5 * 388, i // 5 * 220))
    W.save(sys.argv[2])
