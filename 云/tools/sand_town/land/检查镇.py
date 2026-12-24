"""陶瓦镇其余部分的检查：尺寸、半透明、接缝、能走的线逐列量、章鱼看不看得清、小物件。有不过的就退出码 1。"""
import subprocess, tempfile; from 镇 import *; from PIL import Image
BAD = []; A = {}
def ok(c, t, d=''): print('  好' if c else '  坏', t, '' if c else d); c or BAD.append(t)
def lay(k, n): return A.setdefault((k, n), np.array(Image.open((LAND if k == '槐树下' else TOWN / k) / f'{n}.png').convert('RGBA')))
NEED = dict(sand_zhenxi='cliff upper lower main front', sand_yaopo='cliff lower main', sand_tukeng='cliff lower main front', sand_tu_xi='main', sand_tu_zhong='main', sand_tu_dong='main', sand_lan_xi='lower main', sand_lan_dong='lower main')
print('一、尺寸和透明度')
for k, ns in NEED.items():
    e = []
    for n in ns.split():
        a = lay(k, n); w, h = RECT[k][2:]; w = {'sand_zhenxi': 2450, 'sand_tukeng': 1175}[k] if n == 'front' else w
        if a.shape[:2] != (h, w): e.append(f'{n} 尺寸 {a.shape[1]}x{a.shape[0]}')
        if set(np.unique(a[..., 3])) - {0, 255}: e.append(f'{n} 有半透明')
        if n == 'front' and (a[:, :20, 3].any() or a[:, -20:, 3].any()): e.append('front 两头没空出来')
    ok(not e, k, '；'.join(e))
print('二、整条拼起来：地面以下不许漏天')
full = {n: np.zeros((1050, 6200, 4), np.uint8) for n in ('cliff', 'upper', 'lower', 'main')}
def pastein(a, k, n): x, y, w, h = RECT.get(k, (0, 0, 1440, 540)); v = full[n][y + 270:y + 270 + h, x + 2060:x + 2060 + w]; m = a[..., 3] > 0; v[m] = a[m]
for k, ns in NEED.items(): [pastein(lay(k, n), k, n) for n in ns.split() if n != 'front']
[pastein(lay('槐树下', n), '槐树下', n) for n in full]; al = np.any([f[..., 3] > 0 for f in full.values()], 0); xs = np.arange(6200) - 2060. ; g = ground(xs + .5); yy = np.arange(1050)[:, None] - 270; hole = ~al & (yy >= g[None] + 2) ; hole[:, (xs > 40) & (xs < 1400)] &= (yy[:, 0] > 545)[:, None] * True; ok(hole.sum() == 0, '地面以下全填满', f'{hole.sum()} 个像素漏了，x {xs[hole.any(0)][:6]} y {yy[hole.any(1)][:6, 0]}')
print('三、块和块的接缝：缝两边一列的色差，和旁边相邻两列的平常色差比')
def seam(x, y0, y1, n='main'):
    f = full[n][y0 + 270:y1 + 270].astype(float); c = lambda q: f[:, q + 2060]; d = lambda a, b: np.abs(c(a) - c(b))[(c(a)[:, 3] > 0) & (c(b)[:, 3] > 0)][:, :3].mean(); near = np.mean([d(x + i, x + i + 1) for i in (-9, -7, -5, 4, 6, 8)]); s = d(x - 1, x); ok(s < near * 2.2 + 2.6, f'{n} x={x}：缝 {s:.1f}，旁边 {near:.1f}')
for x in (-1960, 0, 1440, 3100, 4040): seam(x, 420, 778)
seam(0, 430, 512, 'cliff'); seam(1440, 14, 178, 'cliff'); seam(1440, 445, 512, 'cliff'); seam(3100, 530, 620, 'cliff')
v = full['main'][:, 2060:3500]; d = np.abs(v[809, :, :3].astype(float) - v[810, :, :3]).mean(); ok(d < 6, f'main y=540 上下接缝 {d:.1f}')
print('四、能走的线：逐列量第一行不透明像素离线多远（台阶一级最多半级）')
def line(nm, P, layers, lim, x0=None, x1=None):         # 地面不许比线低；比线高的只许是草、桩子这种窄东西
    X = np.arange(int(max(P[0][0], x0 or -9e9)) + 1, int(min(P[-1][0], x1 or 9e9))); m = np.any([full[n][..., 3] > 0 for n in layers], 0); D = []
    for x in X:
        y = float(line_at(P, x + .5)); q0 = round(y - lim - .5) + 270; col = m[:, x + 2060]; up = 0
        while up < 60 and col[q0 - 1 - up]: up += 1
        dn = 0
        while dn < 30 and not col[q0 + dn]: dn += 1
        D.append(-99 if up else q0 - 270 + dn - y)
    D = np.array(D); hi = D == -99; runs = np.diff(np.flatnonzero(np.diff(np.concatenate([[0], hi.astype(int), [0]])))) [::2]; low = D[~hi]; w = int(runs.max()) if len(runs) else 0
    ok(len(low) and np.abs(low).max() <= lim + 1 and w <= 22 and hi.mean() < .22, f'{nm}：{low.min():+.1f} ~ {low.max():+.1f}（{len(X)} 列，长草立桩的 {int(hi.sum())} 列，最宽 {w}）', f'超出 {[int(x) for x, q in zip(X, D) if q != -99 and abs(q) > lim + 1][:8]}')
def treads(nm, a, b, n, step):                          # 画在崖面上的台阶：背后也是崖，量不到天，就找每级踏面上沿那条突然变亮的线
    G = full['cliff'][..., :3].astype(float).sum(-1); D = []
    for i in range(n):
        x = a[0] + (b[0] - a[0]) * (i + .5) / n; y = round(a[1] + (b[1] - a[1]) * (i + .5) / n); c = G[y + 270 - 5:y + 270 + 6, int(x) + 2060]; D.append(int(np.argmax(np.diff(c))) + 1 - 5)
    D = np.array(D); ok((np.abs(D) <= 1).mean() > .8, f'{nm}：{n} 级，踏面上沿和该在的行差 {sorted(D.tolist())}')
line('西边到桥西头', [(-2060, SURF[1][1])] + WEST[1:7], ['main'], 1.2, -1959, -482); line('桥西头下沟', pth('桥西头', '沟里'), ['main'], 1.6); line('沟底', pth('沟里', '绳梯脚') + pth('绳梯脚', '沟东脚')[1:], ['main'], 1.2); line('沟东石阶', pth('沟东脚', '桥东头'), ['main'], 6.5); line('去水洞', CAVE_W, ['main'], 1.2, -112)
line('木桥', [(-480, 400.4), (-460, 396), (-20, 396), (-10, 402)], ['lower'], 1.2); line('装车台', [(-1260, 382), (-1040, 382)], ['lower'], .6); line('吊水架西半截', [(-170, 180), (0, 180)], ['upper'], .6)
for a, b in (('下街东口', '窑口'), ('窑口', '通风井口'), ('通风井口', '坡顶'), ('坡顶', '坑西沿')): line(f'{a}到{b}', pth(a, b), ['main'], 1.6)
line('旧土洞', CAVE_E, ['main'], 1.4, 1440); 
for a, b in (('坑西沿', '坑里洞口'), ('坑里洞口', '坑底'), ('坑底', '坑东沿'), ('坑东沿', '瓜棚梯脚'), ('瓜棚梯脚', '瓜地口'), ('瓜地口', '东边')): line(f'{a}到{b}', pth(a, b), ['main'], 6.8 if '坑' in a else 1.2)
line('坑上窄板', [(3100, 401), (3116, 398), (3758, 398), (3768, 406.1)], ['lower'], 1.2); line('瓜棚', [(3836, 328), (3930, 328)], ['lower'], .6); treads('街尾土台阶', *STAIR[-2:], 26, 0); line('晒场坡沿', SHAI, ['cliff'], 1.6, 1441); e_ = np.abs(full['cliff'][449, 3501:3658, :3].astype(int) - full['cliff'][450, 3501:3658, :3]).max(1); ok((e_ > 5).mean() > .9, f'台地沿：y=180 这一行和上一行颜色分得开的列占 {(e_ > 5).mean():.2f}')
treads('晒场台阶上半截', (1367, 64), (1430, 10), 7, 0)
print('五、章鱼看不看得清')
def okL(c): c = c.astype(float) / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); l = np.cbrt(c @ np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]).T); return l @ np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .4072456, -.8086757660]]).T
oc = np.array(Image.open(CLOUD / 'art/characters/octo/octo.png').convert('RGBA').crop((0, 0, 96, 80))); O = okL(oc[oc[..., 3] > 0][:, :3]); O = np.median(O, 0)
for nm, x, y in (('沟底', -290, 540), ('沟西坡', -420, 470), ('旧土洞', 2700, 610), ('老窑', 1975, 580), ('坑里洞口', 3210, 620), ('坑中层', 3340, 625), ('坑底', 3460, 735), ('晒场坡', 1760, 170), ('坑上层', 3180, 500)):
    p = full['cliff'][y - 45 + 270:y + 270, x - 25 + 2060:x + 25 + 2060]; q = okL(p[p[..., 3] > 0][:, :3]); d = np.hypot(np.hypot(*(np.median(q, 0) - O)[1:]), (np.median(q[:, 0]) - O[0])); ok(d > .08, f'{nm}：离章鱼的颜色距离 {d:.2f}')
print('六、小物件')
from 小件二 import INFO, block, SZ; n = 0
with tempfile.TemporaryDirectory() as t:
    for f in sorted(TOWN.glob('*/props/*.png')):
        if f.stem.endswith('_影'): continue
        n += 1; NM = globals().setdefault('NM_', {}); NM[n] = f.stem; a = np.array(Image.open(f)); e = []; e += [f'宽高 {a.shape[1]}x{a.shape[0]}'] if (a.shape[1], a.shape[0]) != SZ[f.stem] else []; e += ['半透明'] if set(np.unique(a[..., 3])) - {0, 255} else []; e += ['没裁到刚好'] if not (a[0, :, 3].any() and a[-1, :, 3].any() and a[:, 0, 3].any() and a[:, -1, 3].any()) else []; e += ['没有影子图'] if not f.with_name(f'{f.stem}_影.png').exists() else []; e += ['放错块'] if f.parts[-3] != block(INFO[f.stem]) else []; e and ok(False, f.stem, '；'.join(e)); Image.fromarray(a).save(f'{t}/{n}.png')
    ok(n == 29, f'{n} 件，宽高同 json、有影子')
    OK = CLOUD.parents[2] / 'AI Oscar'; r = subprocess.run([str(OK / '.venv/bin/python'), '-m', 'oscarkit.checks', *[f'{t}/{i}.png' for i in range(1, n + 1)], '--school', 'block'], cwd=OK, capture_output=True, text=True); o = r.stdout + r.stderr; print('   ', {k: v for k, v in NM.items() if f'/{k}.png' in o and 'dark_rim' in o.split(f'/{k}.png')[1].split('.png')[0]}); ok('dark_rim' not in o and 'Traceback' not in o, 'oscarkit：没有黑边', o[-1500:])
print(f'\n{len(BAD)} 处没过' if BAD else '\n全过'); sys.exit(bool(BAD))
