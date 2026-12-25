"""量每个人站着时脚从哪到哪，写进 cloud_steam/data/sun.json 的「脚宽」：脚下那条短影子照它铺多宽（四条腿的、坐着的不能用一样宽的一小块）。人的站姿重画了就跑一遍。在 cloud_steam 下跑"""
import json, re, numpy as np; from pathlib import Path; from PIL import Image
o = {'说明': '朝右站着时脚从哪到哪，离脚心几格；脚下那条短影子照它铺。没写的就用「宽」。云/tools/sand_town/街影/脚宽.py 量的'}
for j in sorted(Path('art/patrol').glob('*/*.json')):
    n = j.stem; p = j.with_suffix('.png')
    if n != j.parent.name or not p.exists() or n == 'empire_flag': continue
    b = json.loads(j.read_text()); f = b['anims'].get('idle', next(iter(b['anims'].values())))['frames'][0]; (w, h), (ax, ay), c = b['frame'], b['anchor'], int(b['cols'])
    a = np.array(Image.open(p).convert('RGBA'))[f // c * h:f // c * h + h, f % c * w:f % c * w + w, 3] > 127; r = np.flatnonzero(a[max(ay - 4, 0):ay + 2].any(0))
    if len(r) and ((r[-1] - r[0]) / 2 > 14 or abs(r[0] + r[-1] - 2 * ax) > 10 or r[-1] - r[0] < 14): o[n] = [int(r[0] - ax), int(r[-1] - ax)]
s = Path('data/sun.json'); t = s.read_text(); 新 = re.sub(r'"脚宽": \{.*?\}', lambda _: '"脚宽": ' + json.dumps(o, ensure_ascii=False), t, count=1, flags=re.S); 旧 = json.loads(t)['脚宽']; json.loads(新); s.write_text(新)
print(len(o) - 1, '个人；变了的', {k: (旧.get(k), o.get(k)) for k in 旧.keys() | o.keys() if 旧.get(k) != o.get(k) and k != '说明'})
