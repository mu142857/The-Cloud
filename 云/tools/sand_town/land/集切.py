"""集市老桥：整张切成 sand_ji_ 十块，写 位置.json，再拿走线核一遍。  集切.py 切   集切.py 查"""
import shutil; from 集桥 import *
ROOT = CLOUD / 'art/sand_town/逆光/集市'; BLK = {b['id']: b['rect'] for b in J['blocks']}; LAY = ('cliff', 'main', 'lower'); HOUSE = ('车棚', '仓棚', '草垛', '板车')
def cut():
    P = {n: np.array(Image.open(SC / f'{n}.png').convert('RGBA')) for n in LAY}
    for k, (x, y, w, h) in BLK.items():
        d = ROOT / k; d.mkdir(parents=True, exist_ok=True); [f.unlink() for f in d.glob('*.png') if f.stem in LAY]
        for n in LAY:
            a = np.zeros((h, w, 4), np.uint8); y0 = max(y, Y0); q = P[n][y0 - Y0:y + h - Y0, x - X0:x + w - X0]; a[y0 - y:] = q
            if (a[..., 3] > 0).any(): Image.fromarray(a).save(d / f'{n}.png')
    b = ROOT / '背景'; b.mkdir(exist_ok=True); shutil.copy2(SC / '河谷.png', b / '河谷.png'); F = CLOUD / 'art/sand_town/背景/天/接集市'; O = {}
    for q in json.loads((F / '层.json').read_text())['层']:
        if q['名'] in CUT: Image.fromarray(cutslope(q['名'], np.array(Image.open(F / f"{q['名']}.png").convert('RGBA')), q['x'])).save(b / f"{q['名']}.png"); O[q['名']] = dict(替换='背景/天/接集市/' + q['名'] + '.png', 位置和速='照 接集市/层.json，没变')
    (ROOT / '位置.json').write_text(json.dumps(dict(说明='集市老桥整座。每块一个文件夹，图和块一样大，贴在块的左上角；没有的图就是那一层没东西。从后往前：天、远山、沙尘、河谷、远坡、近坡、cliff、（房子和后排）、main、lower、（摊子、小物件、人）。没有半透明的格子', 块={k: v for k, v in BLK.items()}, 背景=dict(河谷=dict(图='背景/河谷.png', 速=FAR['v'], 屏=FAR['at'], 镜头0=FAR['cam'], 算法='屏幕 x = 屏x - round((镜头x - 镜头0x) * .25)；屏幕 y = 屏y - round((min(镜头y, 857) - 857) * .06)。镜头用集市.json 的坐标', 什么时候画='镜头左边 x 7200 起，一直到 12320'), **O)), ensure_ascii=False, indent=1))
def check():
    bad = []; W = {n: np.zeros((1640, 5600, 4), np.uint8) for n in LAY}
    for k, (x, y, w, h) in BLK.items():
        for n in LAY:
            f = ROOT / k / f'{n}.png'
            if not f.exists(): print(' ', k, '没有', n); continue
            a = np.array(Image.open(f)); a.shape == (h, w, 4) or bad.append(f'{k}/{n} 尺寸 {a.shape}'); set(np.unique(a[..., 3])) - {0, 255} and bad.append(f'{k}/{n} 半透明'); W[n][y - 168:y - 168 + h, x - 7200:x - 7200 + w] = a; c = a[a[..., 3] > 0][:, :3].astype(int); (((c[:, 2] > c[:, 0] + 6) & (c[:, 2] > c[:, 1] + 6)).mean() > .0005) and bad.append(f'{k}/{n} 蓝')
    M, LO = W['main'][..., 3] > 0, W['lower'][..., 3] > 0; n = 0
    for p in J['paths']:                                 # 走的线：脚底那一格是实的
        q = sorted(p['points']); xs = np.arange(math.ceil(q[0][0]), math.floor(q[-1][0]) + 1)
        if p['kind'] == 'ladder' or len(xs) < 3 or min(a[1] for a in q) < 700 or p['a'].startswith(HOUSE) or p['kind'] == 'platform' and max(a[1] for a in q) < 750: continue
        n += 1; tol = 8 if p['kind'] == 'stairs' else 1; G_ = M | LO if p['kind'] != 'platform' else LO; up = LO if p['kind'] == 'platform' else M; off = 0; buried = 0
        for x, v in zip(xs, np.interp(xs, *zip(*q))):
            r = round(v) - 168; off += not G_[r - tol:r + tol + 1, x - 7200].any(); buried += p['kind'] == 'walk' and v < 900 and M[r - 6, x - 7200]
        if off or buried: bad.append(f"{p['a']}~{p['b']} {p['kind']} 没踩着 {off} 列，埋住 {buried} 列")
    U = M | LO; g = np.round(ground(np.arange(7200, 12800.))) - 168; hole_ = ~U & (np.arange(1640)[:, None] > g[None] + 2); print('走线查了', n, '条；地底下漏空', int(hole_.sum())); print('不过', len(bad)); [print(' ', b) for b in bad] if bad else print('全过')
if __name__ == '__main__': A = sys.argv[1]; A == '切' and cut(); check()
def 东栏():
    """最东头那 100 格（sand_lan_dong，左上角 = 集市坐标 (12800, 678)）：本来是老土坑的土，接过来有一条竖缝。用集市自己的土往东多画一截；哪儿是实的照旧。"""
    f = CLOUD / 'art/sand_town/逆光/陶瓦镇/sand_lan_dong/main.png'; o = CLOUD / 'art/sand_town/地面_新/打磨前/陶瓦镇/sand_lan_dong/main.png'
    if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
    a = np.array(Image.open(o).convert('RGBA')); B = Board(12740, Y0, 240, Y1 - Y0); land(B); q = B.a[678 - Y0:678 - Y0 + a.shape[0], 60:160]; k = (a[..., 3] > 0) & (q[..., 3] > 0); print('东栏：没补上的格', int(((a[..., 3] > 0) & ~k).sum())); a[k, :3] = q[k][:, :3]; Image.fromarray(a).save(f)
if __name__ == '__main__' and sys.argv[1] == '东栏': 东栏()
