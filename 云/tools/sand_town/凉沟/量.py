"""照 sand-key 的量法量几处。"""
from 叶 import *
O = ROOT / 'art/sand_town/凉沟/样张'
def q_(f): a = np.array(Image.open(f).convert('RGB')); a = a[::4, ::4] if a.shape[0] > 300 else a; return a, rgb2lab(a)
def go(j, d):
    a, q = q_(j); C = np.hypot(q[..., 1], q[..., 2]); h = np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360; L = lum(a); r = (slice(110, 200), slice(100, 160)); k = (C[r] > .02) & (h[r] > 90) & (h[r] < 150) & (q[..., 0][r] < .84); r2 = (slice(140, 195), slice(258, 288))
    print('甲8 中间崖 色相', np.percentile(h[r][k], [10, 50, 90]).round(), '右一点', np.percentile(h[r2], [10, 50, 90]).round(), '顶叶上下差 %.1f' % np.abs(np.diff(L[0:90, 110:300], axis=0)).mean())
    a, q = q_(d); C = np.hypot(q[..., 1], q[..., 2]); L = lum(a); r = (slice(220, 270), slice(310, 480)); print('丁9 远坡 彩度中位 %.3f' % np.median(C[r]), '反差(亮度标准差) %.1f' % L[r].std())
    for n, x in (('甲8', q_(j)[1]), ('丁9沟里', q[:, :165])):
        C = np.hypot(x[..., 1], x[..., 2]); h = np.degrees(np.arctan2(x[..., 2], x[..., 1])) % 360; g = (C > .02) & (x[..., 0] < .86); f = lambda a, b: round(((h >= a) & (h < b) & g).mean() * 100); print(n, '绿', f(105, 172), '｜105-125', f(105, 125), '125-150', f(125, 150), '150-170', f(150, 172), '｜绿彩度95%% %.3f' % np.percentile(C[(h > 105) & (h < 172) & g], 95))
if __name__ == '__main__': go(*(sys.argv[1:] or (O / '甲8_1倍.png', O / '丁9_1倍.png')))
