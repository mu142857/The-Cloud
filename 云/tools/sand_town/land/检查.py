"""检查.py：透明度、尺寸、plain 左右接缝、能走的线、梯子、小物件宽高、章鱼看不看得清、黑边检查器。只读，不改图；半分钟内跑完。"""
import sys, subprocess; from concurrent.futures import ThreadPoolExecutor; from 浮雕 import *
BAD = []; OSC = Path('/Users/jiamulin/Desktop/程序programs/AI Oscar')
def say(ok, s):
    print(('  好 ' if ok else '  坏 ') + s)
    if not ok: BAD.append(s)
A = {n: np.array(Image.open(LAND / f'{n}.png').convert('RGBA')) for n in ('sky', 'plain', 'cliff', 'upper', 'lower', 'main', 'front')}
def lum(a):                                             # OKLCh 的 L
    c = a[..., :3] / 255.; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); m = np.cbrt(c @ np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376], [.0514459929, .1073969566, .6299787005]])); return m @ np.array([.2104542553, .7936177850, -.0040720468])
print('一、尺寸和透明度')
want = dict(sky=(480, 270), plain=(None, 540), cliff=(1440, 540), upper=(1440, 540), lower=(1440, 540), main=(1440, 540), front=(1800, 540))
for n, a in A.items(): w, h = want[n]; say((w in (None, a.shape[1])) and h == a.shape[0], f'{n} {a.shape[1]}x{a.shape[0]}'); say(set(np.unique(a[..., 3])) <= {0, 255}, f'{n} 只有全透明和不透明')
fa = A['front'][..., 3] > 0; say(not fa[:, :20].any() and not fa[:, -20:].any(), 'front 两头各空 20 像素'); fy = np.nonzero(fa.any(1))[0]; say(fy.min() >= 440 and fy.max() <= 472, f'front 只占 y {fy.min()}~{fy.max()}')
for n, y0 in (('main', 420), ('cliff', 520)): e = A[n][..., 3] > 0; say(all(e[y, x] for x in (0, 1439) for y in (([y0, 530] if n == 'main' else [470, 500]))), f'{n} 左右画到图边')
e = A['cliff'][..., 3] > 0; say(e[190:390, 1439].all() and e[30:180, 1439].all(), 'cliff 右边的崖和坡画到图边')
MINE = sorted(p.name for p in PROPS.glob('*.png') if not p.stem.endswith('_影')); SZ = {p['id']: (p['w'], p['h']) for p in D_['props']}
print(f'二、小物件 {len(MINE)} 件'); bad = []
for f in MINE:
    n = f[:-4]; a = np.array(Image.open(PROPS / f).convert('RGBA')); s = np.array(Image.open(PROPS / f'{n}_影.png').convert('RGBA')); al = a[..., 3] > 0
    if a.shape[1::-1] != SZ[n]: bad.append(f'{n} 宽高 {a.shape[1::-1]} 应为 {SZ[n]}')
    if not (al[0].any() and al[-1].any() and al[:, 0].any() and al[:, -1].any()): bad.append(f'{n} 四边没裁到刚好')
    if not (set(np.unique(a[..., 3])) | set(np.unique(s[..., 3]))) <= {0, 255}: bad.append(f'{n} 半透明')
    if (s[:a.shape[0], :a.shape[1], 3] > 0)[al].any(): bad.append(f'{n} 影子压在本体上')
EXP = {'等着补的缸', '拉坯铺门口的罐', '软瓦坯', '水桶', '一堆泥', '烧好的瓦垛', '银行门口的花缸', '屋顶晾坯架', '屋顶湿罐', '竹架上的罐一', '竹架上的罐二', '竹架上的罐三', '竹架上的瓦坯', '横过来的瓦', '水洞里的破罐', '泥桶', *(f'泥块{i}' for i in range(1, 11))}; say({f[:-4] for f in MINE} == EXP and not bad, f'{len(EXP)} 件齐，宽高同 json、裁到刚好、没有半透明、影子不压本体 ' + '；'.join(bad))
print('三、plain 左右接缝'); p = A['plain'].astype(float); d = np.abs(p[:, 0] - p[:, -1]).max(1); inn = np.abs(p[:, 1:] - p[:, :-1]).max(2)
say(d.mean() <= inn.mean(0).max() and (d > 24).sum() <= (inn > 24).sum(0).max(), f'接缝平均差 {d.mean():.2f}（图内相邻两列最大 {inn.mean(0).max():.2f}），差得多的行 {int((d > 24).sum())}（图内最多 {int((inn > 24).sum(0).max())}）')
print('四、能走的线（第一行不透明像素比线高低几像素）')
GRASS = (4, 180, 197, 214, 442, 536, 584, 604, 874, 906, 1040, 1052, 1166, 1256, 1312, 1352, 1412)      # 路.py 里种草的 x
def top(a, x, y, r=14):                                 # 线附近、上面是空的那一行
    al = a[:, x, 3] > 0; q = [k for k in range(max(1, int(y) - r), int(y) + r) if al[k] and not al[k - 1]]; return min(q, key=lambda k: abs(k - y)) if q else None
def line(name, lay, pts, x0, x1, tol=1.01, skip=(), things=()):
    o = []; miss = []; deco = []
    for x in range(x0, x1):
        if any(a <= x < b for a, b in skip): continue
        y = float(line_at(pts, x + .5)); t = top(A[lay], x, y); miss.append(x) if t is None else (deco if t - y < -tol and any(a <= x < b for a, b in things) else o).append(t - y)
    deco = np.array(deco); o = np.array(o) if o else np.array([99.]); say(np.abs(o).max() <= tol and not miss and all(-6 <= t <= 0 for t in deco), f'{name}：{o.min():+.1f} ~ {o.max():+.1f}{f"，另有 {len(deco)} 列是长在路边的草、压席子的石头" if len(deco) else str()}，没找到 {len(miss)} 列 {miss[:6]}')
line('下街', 'main', STREET, 0, 1440, skip=((818, 843), (1317, 1343)), things=[(g - 9, g + 10) for g in GRASS]); line('地窖地面', 'main', CAVE, 0, 1440); line('上街（崖）', 'cliff', [[0, 180], [1440, 180]], 196, 930, things=((299, 305), (323, 329))); line('吊水架木台', 'upper', [[0, 180], [1440, 180]], 0, 192, skip=((56, 132),))
line('竹架', 'lower', [[0, 280], [1440, 280]], 1036, 1428); line('横板', 'lower', [[0, 312], [1440, 312]], 159, 240); line('斜板', 'lower', path('拉坯铺顶左', '屋顶梯脚')[1:] + [NODE['瓦匠檐左']], 864, 909, 1.6, ((876, 897),)); line('矮墙', 'lower', [[0, 364], [1440, 364]], 0, 26); line('通铺脊', 'lower', [[0, 304], [1440, 304]], 1426, 1440, 3.01)
C, LW = lum(A['cliff']), lum(A['lower'])
wd = A['lower'][..., :3].astype(int); wd = (wd[..., 0] - wd[..., 1] > 8) & (A['lower'][..., 3] > 0); o = []      # 树枝逐列量：从枝身（y=284）往上数，木头色到哪一行为止。只看中位数会漏掉弯下去的那头
for x in range(465, 536):
    k = 284
    while not wd[k, x] and k < 300: k += 1
    while wd[k - 1, x] and k > 268: k -= 1
    o.append((k - 280, x))
say(max(abs(t) for t, _ in o) <= 1, f'树枝 x465~535：{min(o)[0]:+d} ~ {max(o)[0]:+d}，超出的列 {[x for t, x in o if abs(t) > 1]}')
def stairs(name, a, b, n):                              # 每级踏面中间，亮边离斜线不超过一级
    (xa, ya), (xb, yb) = NODE[a], NODE[b]; o = []; rise = (ya - yb) / n
    for k in range(n): x = int(xa + (xb - xa) * (k + .5) / n); ln = ya + (yb - ya) * (k + .5) / n; r = range(int(ln - rise), int(ln + rise) + 1); o.append(r[int(np.argmax([C[q, x] - C[q - 1, x] for q in r]))] - ln)
    o = np.array(o); say(np.abs(o).max() <= rise, f'{name}：{n} 级，踏面离斜线 {o.min():+.1f} ~ {o.max():+.1f}（一级高 {rise:.1f}）')
stairs('大台阶下半', '大台阶脚', '大台阶中段', 16); stairs('大台阶上半', '大台阶中段', '大台阶顶', 12); stairs('晒场台阶', '晒场台阶脚', '晒场台阶口', 14)
a = A['lower'][196:262, 872:900, 3] > 0; c = np.nonzero(a.mean(0) > .8)[0] + 872; say(len(c) > 1 and abs((c.min() + c.max() + 1) / 2 - 886) <= 1.5, f'上街梯子中线 {(c.min() + c.max() + 1) / 2:.1f}（886）')
for x in (830, 1330):                                   # 竖井里的梯子：两根竖梁是最亮的两列
    v = C[430:500, x - 11:x + 12].mean(0); l = int(np.argmax(v[:11])); r = int(np.argmax(v[12:])) + 12; m = x - 11 + (l + r + 1) / 2; say(abs(m - x) <= 1.6, f'竖井梯子 x={x}：中线 {m:.1f}')
print('五、章鱼看不看得清（明度差）'); o = np.array(Image.open(CLOUD / 'art' / 'characters' / 'octo' / 'octo.png').convert('RGBA'))[:80, :96]; ol = float(np.median(lum(o)[o[..., 3] > 0])); W = Image.new('RGBA', (GW, GH)); [W.alpha_composite(Image.fromarray(A[n])) for n in ('cliff', 'upper', 'lower', 'main')]; w = np.array(W); wl = lum(w)
for n, x0, y0, x1, y1 in (('崖面', 1040, 210, 1420, 275), ('下街背后', 1040, 330, 1420, 395), ('大台阶', 470, 330, 600, 395), ('晒场坡', 1000, 60, 1230, 175), ('水道', 20, 470, 340, 508), ('泥窖', 620, 460, 1180, 503), ('旧土洞', 1230, 465, 1430, 508)): q = wl[y0:y1, x0:x1][w[y0:y1, x0:x1, 3] > 0]; say(abs(np.median(q) - ol) >= .05, f'{n} L {np.median(q):.2f}±{q.std():.2f}，章鱼 {ol:.2f}')
print('六、oscarkit 检查器')
def osc(f): r = subprocess.run([str(OSC / '.venv/bin/python'), '-B', '-m', 'oscarkit.checks', str(f), '--school', 'block'], cwd=OSC, capture_output=True, text=True); return f.stem, r.returncode, r.stdout + r.stderr
with ThreadPoolExecutor(5) as ex: R = list(ex.map(osc, [LAND / f'{n}.png' for n in A] + [PROPS / f for f in MINE]))
for n, rc, t in R:
    rim = [l.strip() for l in t.splitlines() if 'rim' in l]; f = [l.strip() for l in t.splitlines() if l.strip().startswith('FAIL')]
    if '->' not in t: say(False, f'{n} 检查器没跑成：{t[-200:]}')
    elif rim or f: say(False, f'{n}：' + '；'.join(dict.fromkeys(rim + f)))
say(True, f'跑了 {len(R)} 张'); print('\n全过' if not BAD else f'\n{len(BAD)} 处没过')
sys.exit(bool(BAD))
