"""姐妹家、姥姥家拆走衣服草药以后背后的墙：不补，直接叫 凉沟/屋里.py 不画挂着的东西重画一遍，得到真的墙（sand-air，12-25）。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/街影/凉沟真墙.py [对照.png]
出 云/art/sand_town/补墙/真墙/屋里_<jie|lao>_室内.png、傍晚_屋_<jie|lao>.png（名字和 抠好的/ 一样）。
每张都核：会晃的件停着叠回去，和带衣服的原画比，只许差衣服旁边那条一格宽的细影子（姐妹家 70 格、姥姥家 4 格）；影子留在墙上的话，衣服一晃就剩一根孤零零的竖线，所以不要。葱家不出：葱辫子背后换成了石头，不是原来的墙。"""
import sys; sys.dont_write_bytecode = True
import json; from pathlib import Path
这 = Path(__file__).resolve().parent; T = 这.parent; A = T.parents[1] / 'art/sand_town'; 看 = sys.argv[1] if len(sys.argv) > 1 else None; sys.argv = ['x']
sys.path[:0] = [str(这), str(T / '踩上去会动'), str(T / '凉沟'), str(T.parents[2] / 'cloud_steam/tools')]
import numpy as np; from PIL import Image; import 凉沟早上 as Z, fresh; from 看吊着 import 画, 摆
读 = lambda p: np.array(Image.open(p).convert('RGBA')); 抠 = A / '凉沟/踩上去会动/抠好的'; 盒 = A / '踩上去会动/屋里'; 出 = A / '补墙/真墙'; 出.mkdir(parents=True, exist_ok=True)
t = (T / '凉沟/屋里.py').read_text()
for a in Z.挂着: assert t.count(a) == 1, a[:30]; t = t.replace(a, 'pass')
g = {'__name__': '借', '__file__': str(T / '凉沟/屋里.py')}; exec(compile(t, '屋里', 'exec'), g)
图 = 读(盒 / '图.png'); 件们 = json.loads((盒 / '件.json').read_text())['things']; 角 = {b['id']: b['at'] for b in fresh.blocks(True)}; 坏 = 0; 排 = []
for h, f in (('jie', '姐'), ('lao', '姥')):
    d = next(q for q in 件们 if q['layer'] == f'in@sand_lg_yao/{h}'); w = next(q for q in fresh.walk('sand_lg_yao', True)['houses'] if q['id'] == h); X, Y = [角['sand_lg_yao'][i] + w['at'][i] for i in (0, 1)]
    for 晚 in (False, True):
        g['晚'] = 晚; 新 = np.array(g[f]()[0].收(None)[0]); n = f'傍晚_屋_{h}.png' if 晚 else f'屋里_{h}_室内.png'; 旧 = 读(抠 / n); 原 = 读(A / (f'凉沟/傍晚/屋_{h}.png' if 晚 else f'凉沟/屋里/{h}/室内.png')); assert 新.shape == 旧.shape == 原.shape
        件 = [摆(dict(q, cell=q['eve']) if 晚 else q) for q in d['bits']]
        def 叠(底):
            o = 底.copy(); [画(o, 图, m.q, 0, 0, X, Y) for m in 件]; return o
        o = 叠(新); 差 = (o != 原).any(-1) & (原[..., 3] > 0)
        坏 += 差.sum() > (70 if h == 'jie' else 4)
        print(n, '叠回去差', int(差.sum()), '和现在那张不同', int(((新 != 旧).any(-1) & (旧[..., 3] > 0)).sum()))
        Image.fromarray(新).save(出 / n, optimize=True); 排.append((旧, 新, 叠(新)))
assert not 坏
if 看:
    k = 3; W = Image.new('RGB', (3 * 216 * k, 4 * 108 * k), (20, 14, 14))
    for j, 行 in enumerate(排):
        for i, a in enumerate(行): W.paste(Image.fromarray(a[..., :3]).resize((a.shape[1] * k, a.shape[0] * k), 0), (i * 216 * k, j * 108 * k))
    W.save(看)
