"""全体再排一遍那六位放进镇里看（不开 Godot）：python3 -B pai_place.py    写到 正式/全体再排一遍/放进镇里_*.png。算法同 place.py、crowd_place.py"""
import sys; sys.argv = ['x']; sys.dont_write_bytecode = True
from crowd_place import *
import place
D = Path(__file__).resolve().parents[2] / 'art/characters/_新设计/正式/全体再排一遍'; place.正 = D
W = I.new('RGB', (1930, 3*550))
for r, (n, i, no, ox) in enumerate((('sand_counter', 0, '镇07', (430, 400)), ('sand_kid', 5, '镇08', (820, 400)), ('sand_jiaoshu', 0, '镇11', (1790, 392)))):
    cam = SHOTS[no]['镜头']; b = WHERE[n][0]
    for c, (part, night) in enumerate((('noon', 0.), ('evening', 1.))): W.paste(octo(world(cam, part, [spot(n, i, night)]), cam, *ox, b, night).resize((960, 540), 0), (c*970, r*550))
W.save(D / '放进镇里_焦叔缸婆豆子_左晌午右傍晚.png')
NEW = {5, 10, 12}; seen_ = []
def sheet(i, q): seen_.append(i); return cellof(D if i in NEW else 旧, f'sand_crowd_{i:02d}', q)
W = I.new('RGB', (1930, 2*550)); V_ = [v_ for v_ in VIEW if v_[1] in ('集05', '集16')]
for r, (t, c, o, p) in enumerate(V_):
    cam = SH[c]
    for k, part in enumerate((p, 'evening')): seen_.clear(); im = shot(cam, part, sheet, None, o)[0]; print(t, part, '这一屏的路人', sorted(set(seen_))); W.paste(im.convert('RGB').resize((960, 540), 0), (k*970, r*550))
W.save(D / '放进镇里_路人_左下午右傍晚.png')
