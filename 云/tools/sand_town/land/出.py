"""铺全镇：分块并行画，拼成整张，切成 把关/拼屏.py 要的块。  出.py 崖 [下 地 …] [--交]
不带 --交 只写到草稿区 new/；带 --交 写进 art/sand_town/逆光/。每一层整张存在草稿区 _全/<层>.npy，坐标左上角 (-2060,-270)。"""
import sys; from concurrent.futures import ProcessPoolExecutor
from 试三屏 import *
X0, Y0, WW_, HH = -2060, -270, 6200, 1050; FULL = SC / '_全'; BLK = dict(RECT, sand_huaishu=(0, 0, 1440, 540)); PAD = 40
JOB = dict(崖=('铺崖', 'wall', 'cliff', [(x, 0, 420, 412) for x in range(120, 2540, 420)]),
           地=('铺地', 'soil', 'main', [(x, max(-270, y), 400, 780 - max(-270, y)) for x, y in [(-2060 + 400 * i, 360) for i in range(5)] + [(-60 + 400 * i, 370) for i in range(4)] + [(1540, 270), (1940, 100), (2340, 100), (2740, 100), (3140, 380), (3540, 380), (3940, 380)]]))      # 名字: (脚本, 函数, 进哪一层, 块 (x,y,宽,高))
def one(a):
    mod, fn, x, y, w, h = a; M = __import__(mod); B = Board(x - PAD, y - PAD, w + 2 * PAD, h + 2 * PAD); r = getattr(M, fn)(B); return x, y, {k: v[PAD:-PAD, PAD:-PAD] for k, v in (r or {'': B.a}).items()}
def run(n):
    mod, fn, lay, L = JOB[n]; FULL.mkdir(exist_ok=True); O = {}
    with ProcessPoolExecutor(8) as ex:
        for x, y, r in ex.map(one, [(mod, fn, *q) for q in L]):
            for k, v in r.items(): o = O.setdefault(k or lay, np.zeros((HH, WW_, 4), np.uint8)); a, b = max(0, y - Y0), max(0, x - X0); c = v[a - (y - Y0):, b - (x - X0):][:HH - a, :WW_ - b]; o[a:a + c.shape[0], b:b + c.shape[1]] = c
    for k, v in O.items(): np.save(FULL / f'{n}_{k}.npy', v)
def cut(dst, skip=()):
    for lay in ('cliff', 'main', '平地', '影', '光柱'):
        fs = sorted(FULL.glob(f'*_{lay}.npy'), key=lambda p: ORDER.index(p.stem.split('_')[0]) if p.stem.split('_')[0] in ORDER else 9); T = np.zeros((HH, WW_, 4), np.uint8)
        for f in fs: a = np.load(f); m = a[..., 3] > 0; T[m] = a[m]
        if not fs: continue
        for k, (x, y, w, h) in BLK.items():
            c = T[max(0, y - Y0):max(0, y - Y0) + h, x - X0:x - X0 + w]
            if k in skip or not c[..., 3].any(): continue
            d = dst / ('槐树下' if k == 'sand_huaishu' else f'陶瓦镇/{k}'); d.mkdir(parents=True, exist_ok=True); Image.fromarray(c).save(d / f'{lay}.png')
ORDER = ['崖', '地']
if __name__ == '__main__':
    A = sys.argv[1:]; [run(a) for a in A if a in JOB]; cut(SC / 'new'); q = np.load(FULL / '地_main.npy')[380 - Y0:780 - Y0, 4040 - X0:4140 - X0]; Image.fromarray(q).save(CLOUD / 'art/sand_town/地面_新/瓜地东头_接长.png'); '--交' in A and cut(CLOUD / 'art/sand_town/逆光', [a[2:] for a in A if a.startswith('缓:')])      # 缓:sand_zhenxi = 这一块先不交
