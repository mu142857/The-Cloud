"""扫一遍拍好的屏，找大块平色。  平色.py 拍好的夹子 [输出.png]
一格算「平」：周围 13×13 里除了 2% 的杂点，亮度差不到 .022（差不多就是一档）；天（亮度 .68 以上）和章鱼那一块不算。
按「平的占多大 + 最大一整块多大」排。只报数，好不好看还得自己看。"""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageFilter as F_
def lum(a): c = (a / 255.) ; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); return np.cbrt(c @ [.2126, .7152, .0722])
R = []
for f in sorted(Path(sys.argv[1]).glob('*.png')):
    a = np.asarray(Image.open(f).convert('RGB')).astype(float)
    if a.shape[:2] != (270, 480): continue
    g = Image.fromarray((lum(a) * 255).astype(np.uint8)).filter(F_.MedianFilter(3)); l = np.asarray(g) / 255.; flat = (np.asarray(g.filter(F_.MaxFilter(13))).astype(int) - np.asarray(g.filter(F_.MinFilter(13))) < 6) & (l < .62); q = flat[1:-1:4, ::4].copy(); best = (0, (0, 0, 0, 0))
    while q.any():                                       # 四分之一大小上数连成一片的
        y, x = np.argwhere(q)[0]; S = [(y, x)]; q[y, x] = 0; n = 0; x0 = x1 = x; y0 = y1 = y
        while S:
            y, x = S.pop(); n += 1; x0, x1, y0, y1 = min(x0, x), max(x1, x), min(y0, y), max(y1, y)
            for v, u in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= v < q.shape[0] and 0 <= u < q.shape[1] and q[v, u]: q[v, u] = 0; S.append((v, u))
        best = max(best, (n * 16 / flat.size, (x0 * 4, y0 * 4, x1 * 4 + 4, y1 * 4 + 4)))
    R.append((flat.mean() + best[0], best[0], f.stem, best[1]))
R.sort(reverse=True)
for t, m, n, b in R[:45]: print(f'{n}\t{t - m:.0%}\t{m:.0%}\t{b}')
if len(sys.argv) > 2:
    W = Image.new('RGB', (5 * 388, 6 * 220))
    for i, (_, _, n, _) in enumerate(R[:30]): W.paste(Image.open(Path(sys.argv[1]) / f'{n}.png').convert('RGB').resize((384, 216), Image.LANCZOS), (i % 5 * 388, i // 5 * 220))
    W.save(sys.argv[2])
