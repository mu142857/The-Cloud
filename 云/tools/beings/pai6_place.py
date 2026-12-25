"""第 6 轮六位站在街上看（不开 Godot）：python3 -B pai6_place.py    写到 正式/全体再排一遍/第6轮_站在街上*.png
排人照 town_map.py，和 crowd_place.py 一样；读到 cloud_steam/art/patrol/<谁> 的图时，正式/ 里有新的就换成新的。"""
import sys; sys.argv = ['x']; sys.dont_write_bytecode = True
import crowd_place as Q
from crowd_place import *
D = Path(__file__).resolve().parents[2] / 'art/characters/_新设计/正式/全体再排一遍'; NEW = {'sand_sentry', 'sand_goose', 'sand_greens', 'sand_zhengyi', 'sand_bianshu', 'sand_crowd_14', 'sand_crowd_02', 'sand_crowd_03', 'sand_crowd_06', 'sand_crowd_18'}
from PIL import Image
real = Image.open
def opened(f, *a, **k):
    if isinstance(f, (str, Path)) and Path(f).parent.name in NEW and '全体再排一遍' not in str(f) and Path(f).suffix == '.png': f = D / Path(f).parent.name / Path(f).name
    return real(f, *a, **k)
Image.open = opened
W0 = J(游 / 'data/world.json')['planets']['sand']; BL = {b['id']: b['at'] for b in J(游 / 'data/maps/sand.json')['blocks']}
def where(who, part): r = next(x for x in W0['residents']+W0['patrols'] if x['who'] == who and part in x['when'] and x['area'] != 'canyon'); return BL[r['area']][0]+r['at'], BL[r['area']][1]+round(r.get('y', 400))
V_ = [('大个　粮水铺', 'sand_sentry', 'noon', -80, 1), ('脆哥　卖菜的摊子', 'sand_greens', 'afternoon', -90, 0), ('蒸姨　面铺', 'sand_zhengyi', 'noon', 110, 1), ('鞭叔　镇西', 'sand_bianshu', 'afternoon', -80, 0), ('鹅', 'sand_goose', 'afternoon', -80, 0)]; L = {q['号']: q for q in J(云 / 'docs/砂岩星球/打磨/镜头.json')['镜头']}; O = []
for t, who, part, dx, inn in V_:
    x, y = where(who, part); Q.INSIDE = bool(inn); im, _, seen = shot([int(x-240+dx*.4), int(y-200)], part, crowd_new, None, (int(x+dx), int(y))); O.append((t, im)); print(t, part, x, y, flush=True)
Q.INSIDE = False; im, _, seen = shot(L['集05']['镜头'], 'noon', crowd_new, None, tuple(L['集05']['脚'])); O.append(('小果壳和盖盖', im))
o = I.new('RGB', (1930, 1640)); g = I.new('RGB', (3*484, 2*274))
for i, (t, q) in enumerate(O): o.paste(q.resize((960, 540), 0), (i % 2*970, i//2*550)); g.paste(q.convert('L').convert('RGB'), (i % 3*484, i//3*274))
o.save(D / '第6轮_站在街上.png'); g.save(D / '第6轮_站在街上_去色.png')
