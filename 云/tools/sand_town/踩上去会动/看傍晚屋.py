"""凉沟三家屋里的傍晚：抠过的整间图 + 吊着的傍晚那份。python3 -B 看傍晚屋.py 出.gif
先核：都停着的时候叠起来，要和 凉沟/傍晚/屋_*.png 一格不差。人从左走到右再走回来。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
H_ = Path(__file__).resolve().parent; sys.path[:0] = [str(H_), str(H_.parents[3] / 'cloud_steam/tools')]
出 = sys.argv[1]; sys.argv = ['x']
from 件具 import *; import fresh; from 看吊着 import 画, 摆
from PIL import ImageDraw
盒 = ART_ / '踩上去会动/屋里'; 图 = 读(盒 / '图.png'); 角 = {b['id']: b['at'] for b in fresh.blocks(True)}; 家 = []
for d in json.loads((盒 / '件.json').read_text())['things']:
    if not d['layer'].startswith('in@sand_lg'): continue
    b, h = d['layer'][3:].split('/'); w = next(q for q in fresh.walk(b, True)['houses'] if q['id'] == h); X, Y = 角[b][0] + w['at'][0], 角[b][1] + w['at'][1]
    底, 原 = 读(ART_ / f'凉沟/踩上去会动/抠好的/傍晚_屋_{h}.png'), 读(ART_ / f'凉沟/傍晚/屋_{h}.png'); 件 = [摆(dict(q, cell=q['eve'])) for q in d['bits']]; o = 底.copy(); [画(o, 图, m.q, 0, 0, X, Y) for m in 件]
    print(d['name'], len(件), '件，停着差', int((o != 原)[原[..., 3] > 0].any(-1).sum()), '格'); 家.append((底, 件, X, Y, min(m.q['at'][1] for m in 件) + 70))
宽, 高 = max(q[0].shape[1] for q in 家), sum(q[0].shape[0] + 4 for q in 家); F = []
for n in range(330):
    t = n / 60; 片 = Image.new('RGB', (宽, 高), (16, 12, 14)); y = 0
    for 底, 件, X, Y, 脚 in 家:
        x, vx = (-10 + 底.shape[1] * t / 2.4, 120) if t < 2.7 else (底.shape[1] + 10 - 底.shape[1] * (t - 2.7) / 2.4, -120); [m.step(X + x, 脚, vx, 1 / 60) for m in 件]
        if n % 6 == 0: o = 底.copy(); [画(o, 图, m.q, m.a, m.b if m.q['kind'] == '布' else m.a, X, Y) for m in 件]; i = Image.fromarray(o[..., :3]); ImageDraw.Draw(i).line((x, 0, x, 3), fill=(230, 80, 60)); 片.paste(i, (0, y)); y += 底.shape[0] + 4
    if n % 6 == 0: F.append(片.resize((宽 * 3, 高 * 3), 0))
F[0].save(出, save_all=True, append_images=F[1:], duration=100, loop=0)
