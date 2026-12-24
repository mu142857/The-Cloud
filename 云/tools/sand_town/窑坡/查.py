"""量窑坡、车马店、通铺、坯棚：画布和占位图一样大、没有半透明；窑背、座面、棚顶、三个屋顶能走的线脚下有没有东西；17 件小物件宽高。"""
import sys, importlib.util; from pathlib import Path; HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent), '/Users/jiamulin/Desktop/程序programs/AI Oscar']
from 坡拼 import *; import numpy as np; from oscarkit.palette import srgb_to_oklab
T = json.loads((R / '云/docs/砂岩星球/陶瓦镇其余部分.json').read_text()); bad = 0; full = np.zeros((1400, 6400), bool); oc = np.array(Image.open(CH / 'octo/octo.png').convert('RGBA').crop((0, 0, 96, 80))); med = lambda a: np.median(srgb_to_oklab(a[a[..., 3] > 0][:, :3])[:, 0]); OL = med(oc)
def add(a, x, y): h, w = a.shape[:2]; full[y:y + h, x:x + w] |= a[..., 3] > 0
for b in BL:
    for h in WALK[b]['houses']:
        i = h['id']
        if not (ST / i / f'{i}.json').exists() or b == 'sand_huaishu': continue
        ph = Image.open(AR / b / 'houses' / i / '屋身.png').size
        for n in ('屋身', '室内', '前墙'): a = np.array(Image.open(ST / i / f'{n}.png').convert('RGBA')); semi = int(((a[..., 3] > 0) & (a[..., 3] < 255)).sum()); ok = a.shape[1::-1] == ph and not semi; bad += not ok; add(a, AT[b][0] + round(h['at'][0]), AT[b][1] + round(h['at'][1])); print(f'{i:5s}{n} {a.shape[1]}×{a.shape[0]} 占位 {ph[0]}×{ph[1]} 半透明 {semi} 明度 {med(a):.3f}（比章鱼 {med(a) - OL:+.3f}）', '' if ok else '← 不对')
a = np.array(Image.open(ST / '窑坡/lower.png')); ph = Image.open(AR / 'sand_yaopo/lower.png').size; bad += a.shape[1::-1] != ph; add(a, *AT['sand_yaopo']); print('lower', a.shape[1::-1], '占位', ph, '半透明', int(((a[..., 3] > 0) & (a[..., 3] < 255)).sum()))
for l in T['lines']:
    P = l['points']; hit = n = 0; miss = []
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        for x in np.arange(min(x0, x1), max(x0, x1), 3) if x1 != x0 else ():
            y = y0 + (y1 - y0) * (x - x0) / (x1 - x0); c = full[max(0, int(y) - 2):int(y) + 4, int(x)]; n += 1; hit += bool(c.any()); c.any() or miss.append(int(x))
    if n and any(k in l['id'] for k in ('窑背', '座', '棚顶', '脊', '车马店', '通铺', '坯棚', '窑棚')): print(l['id'], f'脚下有东西 {hit}/{n}', miss[:6])
n = 0
for p in T['props']:
    f = ST / '小物件' / f"{p['id']}.png"
    if f.exists(): a = np.array(Image.open(f).convert('RGBA')); ok = a.shape[1::-1] == (p['w'], p['h']) and not ((a[..., 3] > 0) & (a[..., 3] < 255)).any(); n += 1; bad += not ok; ok or print('小物件不对', p['id'], a.shape)
print('小物件', n, '件；', '全对' if not bad else f'{bad} 处不对')
