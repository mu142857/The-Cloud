"""查两张定调图：尺寸、紫色只在警察身上、章鱼和身后差多少、颜色数。"""
from 集库 import *
for n in ('定调一_主街', '定调二_桥洞后巷'):
    a = np.array(Image.open(OUTJ / '_preview' / f'{n}.png')); L_, A, B = lch(a.reshape(-1, 3)); h = np.degrees(np.arctan2(B, A)) % 360; C = np.hypot(A, B); z = ((h > 272) & (h < 335) & (C > .035)).reshape(270, 480); cols_ = np.flatnonzero(z.any(0)); yy, xx = np.nonzero(z); red = ((h > 22) & (h < 48) & (C > .10) & (L_ < .62)).reshape(270, 480)
    print(n, a.shape, '颜色', len(np.unique(a.reshape(-1, 3), axis=0)), '紫色像素', z.sum(), '在 x', sorted({int(x) // 20 * 20 for x in xx}), '砖红像素在 x', {int(k): int(v) for k, v in zip(*np.unique(np.nonzero(red)[1] // 40 * 40, return_counts=True))}, '亮度中位', round(float(np.median(L_)), 3))
