"""平时动作排条子、量哪里在动（12-25）。只读 cloud_steam/art/patrol 和 云/ 里审过等着装的新图。
  python3 -B ping.py 量              五十七位每位平时用的动作：几格、整个人平移占多少、哪几块在动
  python3 -B ping.py 条 图.png 谁…    每 100 毫秒一格排成条子，下面一行标出跟上一格不同的地方"""
import sys, json, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
import all_look as A
from quan import NAMES
Z = Path('../../art/characters/_新设计/正式'); NEW = [Z/'平时动作', Z/'重画', Z/'睡沉量布']; G = Path('../../../cloud_steam')
W = json.load(open(G/'data/world.json'))['planets']['sand']; PEO = W['residents']+W['patrols']
def load(w, new=True):
    """审过等着装的优先，其次游戏里装着的"""
    d = next((d for d in (NEW if new is True else NEW[1:]) if new and (d/w/f'{w}.png').exists()), G/'art/patrol')/w; j = json.load(open(d/f'{w}.json')); a = np.array(Image.open(d/f'{w}.png').convert('RGBA')); c = j['cols']; H, Wd = j['frame'][1], j['frame'][0]
    return j, [a[i//c*H:i//c*H+H, i % c*Wd:i % c*Wd+Wd] for i in range(j['count'])]
def usual(w, j):
    """平时放的：站着坐着的那段、偶尔来一下的那段；会走的加走路"""
    K = []
    for r in PEO:
        if r['who'] == w: K += [r.get('base', 'idle'), r.get('act'), 'walk' if 'from' in r else None]+([] if not isinstance(r.get('acts'), list) else r['acts'])
    if 'crowd' in w: K += ['idle', 'walk']
    o = []
    for k in K:
        if isinstance(k, str) and k in j['anims'] and k not in o: o.append(k)
    return o or ['idle']
def shift(a, dx, dy): return np.roll(np.roll(a, dy, 0), dx, 1)
def step(a, b):
    """两格之间：变了多少像素；整个人平移一下能解释掉多少；每一块往哪挪"""
    m = (a[..., 3] > 0) | (b[..., 3] > 0); d = (a != b).any(-1) & m; n = int(d.sum())
    if not n: return 0, 0., (0, 0), {}
    ys, xs = np.nonzero(a[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); foot = y1-7; best = (n, 0, 0); dt = d.copy(); dt[foot:] = 0; base = max(1, int(dt.sum()))
    for dx in (-1, 0, 1):
        for dy in (-2, -1, 1, 2):
            e = ((shift(a, dx, dy) != b).any(-1) & m); e[foot:] = 0; best = min(best, (int(e.sum()), dx, dy))
    B = {}
    for i in range(4):
        for k in range(3):
            s = np.s_[y0+(y1-y0+1)*i//4:y0+(y1-y0+1)*(i+1)//4, x0+(x1-x0+1)*k//3:x0+(x1-x0+1)*(k+1)//3]
            if d[s].sum() > 3: B[i, k] = min(((shift(a, dx, dy)[s] != b[s]).any(-1).sum()+.3*(abs(dx)+abs(dy)), dx, dy) for dx in range(-3, 4) for dy in range(-3, 4))[1:]
    return n, max(0, 1-best[0]/base) if best[1:] != (0, 0) else 0., best[1:], B
def score(j, C, k):
    F = j['anims'][k]['frames']; L = [step(C[F[i-1]], C[F[i]]) for i in range(0 if j['anims'][k].get('loop', True) else 1, len(F))]; M = [l for l in L if l[0]]; area = int(np.mean([(C[f][..., 3] > 0).sum() for f in F]))
    if not M: return dict(k=k, n=len(F), u=len(set(F)), mv=0, rigid=0, same=0, amt=0)
    same = [max(v.count(x) for x in v)/12 for l in M for v in [[q for q in l[3].values() if q != (0, 0)]] if v]
    return dict(k=k, n=len(F), u=len(set(F)), mv=len(M), rigid=round(float(np.mean([l[1] for l in M])), 2), same=round(float(np.mean(same or [0])), 2), amt=round(float(np.mean([l[0] for l in M]))/area, 2))
def strip(w, k, new=True, z=2, mx=16):
    j, C = load(w, new); F = j['anims'][k]['frames'][:mx]; H, Wd = C[0].shape[:2]; o = Image.new('RGB', (mx*62*z, H*2*z), '#b98f73')
    for i, f in enumerate(F):
        q = Image.fromarray(C[f]).crop((Wd//2-31, 0, Wd//2+31, H)).resize((62*z, H*z), 0); o.paste(q, (i*62*z, 0), q); p = C[F[i-1]] if i else C[f]; d = (p != C[f]).any(-1); r = np.zeros((H, Wd, 3), np.uint8)+np.array([150, 140, 130], np.uint8); r[C[f][..., 3] > 0] = (95, 85, 80); r[d] = (255, 214, 90); o.paste(Image.fromarray(r).crop((Wd//2-31, 0, Wd//2+31, H)).resize((62*z, H*z), 0), (i*62*z, H*z))
    ImageDraw.Draw(o).text((4, 2), f'{A.WHO[w]} {k}', font=A.F[0], fill='#1c100c'); return o
if __name__ == '__main__':
    if sys.argv[1] == '量':
        for w in NAMES:
            j, C = load(w)
            for k in usual(w, j): r = score(j, C, k); print(f"{A.WHO[w]:6}{w[5:]:14}{r['k']:12}格{r['n']:3} 不同{r['u']:3} 动{r['mv']:3}  平移{r['rigid']:.2f} 一起{r['same']:.2f} 幅度{r['amt']:.2f}")
    if sys.argv[1] == '条':
        L = [strip(w, k) for q in sys.argv[3:] for w in [q.split(':')[0]] for k in (q.split(':')[1:] or usual(w, load(w)[0]))]; o = Image.new('RGB', (L[0].width, sum(l.height for l in L))); y = 0
        for l in L: o.paste(l, (0, y)); y += l.height
        o.save(sys.argv[2]); print(o.size)
