"""第 8 轮补：渠下06 网左头垂下来的那截绳收短 15 格，不再盖着她的帽子。绳结、网、木漂一格不动，只抽掉绳结底下的一段，梢头原样接上去。
  python3 -B 第八轮_网绳.py  → 第8轮/渔网_动.png（同名同尺寸换 art/jing/前/渔网_动.png），位置.json 里换 solid"""
import json; from pathlib import Path; from PIL import Image; import numpy as np
根 = Path(__file__).resolve().parents[4]; 出 = 根 / '云/art/sand_town/最不像壁纸/第8轮'
a = np.array(Image.open(根 / 'cloud_steam/art/jing/前/渔网_动.png').convert('RGBA')); assert a.shape == (204, 318, 4)
b = a.copy(); 段 = np.s_[118:142, 0:30]; t = a[段].copy()
n = np.zeros_like(t); n[:4] = t[:4]; n[4:9] = t[19:24]; b[段] = n      # 118…121 留着，137…141 接上来
assert set(np.unique(b[..., 3])) <= {0, 255}
Image.fromarray(b).save(出 / '渔网_动.png')
w = next(w for w in json.loads((根 / 'cloud_steam/data/maps/sand_jing.json').read_text())['wide'] if w['pic'].endswith('/前/渔网_动.png'))
solid = [r if y < 23 else '.' * len(r) for y, r in enumerate(w['solid'])]      # 绳头现在到 62+127=189，第 23 行往下空了
J = json.loads((出 / '位置.json').read_text()); J['换图'] = [q for q in J['换图'] if '渔网' not in q['图']] + [{'图': '渔网_动.png', '换掉': 'art/jing/前/渔网_动.png', '注': '左头垂绳收短 15 格；solid 换成这里的，别的不动', 'solid': solid}]
(出 / '位置.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); print('\n'.join(solid[16:]))
