"""磨土.py 改完查一遍：走的线上下 3 格的有没有一格没动，尺寸、半透明、最暗、冷色。"""
import sys; from 磨土 import *; sys.path.insert(0, str(CLOUD.parent / 'cloud_steam/tools')); import fresh
bad = 0
for bl in (镇块, 渠块):
    for d, (b, x, y) in bl.items():
        P = [p for p in fresh.walk(b, True)['paths']]
        for o in sorted((OLD / d).glob('*.png')):
            a, n = (np.array(Image.open(q).convert('RGBA')) for q in (o, LIT / d / o.name)); assert a.shape == n.shape; A, N = a[..., 3] > 0, n[..., 3] > 0; semi = int(((n[..., 3] > 0) & (n[..., 3] < 255)).sum()); ch = (a != n).any(-1) & N; lab = KG.rgb2lab(n[ch][:, :3]) if ch.any() else np.zeros((1, 3)); mv = 0; where = set()
            for p in P:
                if p['kind'] == 'ladder' or o.stem not in ('main',): continue
                for (x0, y0), (x1, y1) in zip(p['points'], p['points'][1:]):
                    k = max(abs(x1 - x0), abs(y1 - y0), 1)
                    for t in np.arange(0, k + 1) / k:
                        i, j = int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))
                        if 0 <= i < A.shape[1] and 3 <= j < A.shape[0] - 3:
                            q = int((A[j - 3:j + 4, i] != N[j - 3:j + 4, i]).sum()); mv += q
                            if q: where.add((i // 40 * 40, p['kind']))
            bad += semi + mv; print(d, o.stem, '走线动了', mv, sorted(where)[:6], '半透明', semi, '最暗 %.3f' % lab[:, 0].min(), '冷 %.2f%%' % (100 * (lab[:, 2] < -.005).mean()), '和游戏里一样', (GAME / b / o.name).exists() and (GAME / b / o.name).read_bytes() == (LIT / d / o.name).read_bytes())
print('有问题' if bad else '全过')
