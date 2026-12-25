"""赶集路尽头，近处起的那道沙：就是「沙墙」那张，右边照着翻过去接宽 100 格。
它画在远坡前面，得走得比远坡快（.5 对 .42），原来 800 宽不够铺到落完。接出来那截只在它落下去的时候才进画面。重跑过 天.py 要接着跑这个。"""
import json, numpy as np
from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parents[3] / 'art/sand_town/背景/天'; MORE = 100
for f in (D, D / '傍晚'):
    a = np.array(Image.open(f / '沙墙.png').convert('RGBA')); Image.fromarray(np.concatenate([a, a[:, :-MORE - 1:-1]], 1)).save(f / '近沙.png', optimize=True)
j = json.loads((D / '天.json').read_text()); w = next(l for l in j['层'] if l['名'] == '沙墙')
j['层'] = [l for l in j['层'] if l['名'] != '近沙'] + [w | {'名': '近沙', '速': [.5, .3], '起': 4540, '宽': w['宽'] + MORE}]
(D / '天.json').write_text(json.dumps(j, ensure_ascii=False, indent=1))
