"""两张定调图的检查：能走的线、没有半透明、暗处不发蓝、章鱼和梯子分得开。"""
from 暗渠 import *
BAD = []
def ok(c, s): print('  好' if c else '  坏', s); c or BAD.append(s)
def lab(a): c = np.asarray(a, float)[..., :3] / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); l = np.cbrt(c @ np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]).T); return l @ np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]]).T
w, j = np.array(Image.open(AP / '_井_空.png')), np.array(Image.open(AP / '_缸_空.png'))
ok(set(np.unique(w[..., 3])) <= {0, 255} and set(np.unique(j[..., 3])) <= {0, 255}, '只有全透明和不透明')
L = lab(w); F = np.round(line_at(LOW, np.arange(690, 1170) + .5)).astype(int) - 640; up = np.array([L[F[x], x, 0] - L[F[x] - 2, x, 0] for x in range(480)]); act = np.array([not (145 <= x <= 285) for x in range(480)])
ok((up[act] > .06).mean() > .9, f'水边的路：沿比墙亮的列 {(up[act] > .06).mean():.2f}，差的中位 {np.median(up[act]):.2f}')
C = np.hypot(L[..., 1], L[..., 2]); H = np.degrees(np.arctan2(L[..., 2], L[..., 1])) % 360; ok(((C > .012) & (H > 185) & (H < 330)).mean() < .005, f'偏蓝偏紫的像素占 {((C > .012) & (H > 185) & (H < 330)).mean():.4f}')
o = lab(np.array(Image.open(CLOUD / 'art/characters/octo/octo.png').convert('RGBA').crop((20, 10, 76, 60)))[..., :3]); oa = np.array(Image.open(CLOUD / 'art/characters/octo/octo.png').convert('RGBA').crop((20, 10, 76, 60)))[..., 3] > 0; om = np.median(o[oa], 0)
for n, a, x, y in (('最暗的墙', w, 60, 150), ('光里', w, 192, 170), ('石头墙', w, 380, 150), ('缸脚', j, 130, 310), ('豁口里', j, 200, 290), ('缸的暗面', j, 370, 300)): b = np.median(lab(a[y - 16:y + 16, x - 16:x + 16]).reshape(-1, 3), 0); d = float(np.linalg.norm(b - om)); ok(d > .08, f'章鱼在{n}：颜色距离 {d:.2f}')
lad = np.isin(np.arange(480), [203, 204, 216]); g = [np.abs(L[y, 204 - 0, 0] - L[y, 196, 0]) for y in range(20, 190)]; ok(np.median(g) > .05, f'梯子和后面：明度差中位 {np.median(g):.2f}')
A = j[..., 3] > 0; G = np.round(line_at(TOP_, np.arange(1200, 1760) + .5)).astype(int) - 84; lj = lab(j); ed = np.array([lj[G[x], x, 0] - lj[G[x] + 5, x, 0] for x in range(560)]); ok((ed > .02).mean() > .9, f'井口边的路：地面第一行比土亮的列 {(ed > .02).mean():.2f}')
for n, y, a, b in (('缸腰板', 300, 1602, 1699), ('缸沿', 128, 1354, 1629)): q = [int(np.argmax(A[y - 90:, x - 1200])) + y - 6 if False else (A[y - 84, x - 1200], ) for x in range(a, b)]; ok(all(v[0] for v in q) and np.mean([not A[y - 85, x - 1200] for x in range(a, b)]) > (.0 if y == 300 else .8), f'{n}在 y {y}')
print('全过' if not BAD else f'{len(BAD)} 处没过'); sys.exit(bool(BAD))
