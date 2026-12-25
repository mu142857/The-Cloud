"""yu.py 里的人放进真画面看（不开 Godot）：python3 -B yu_place.py <谁>。打光照 air.gd 的算法"""
import sys; WH = sys.argv[1]; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as T, crowd_place, yu, liu
from tou_place import *
# 每人几处：(哪一片, 时段, 主角离他多远)；要看的几格；动图放什么
SPOT = {'yan': ([('sand_huaishu', 'noon', 62)], (('瓦盖着脸', 0), ('脚丫子晃', 2), ('抬手', 4), ('掀下来', 5), ('翻身', 6), ('枕着睡', 8)), ('idle', 'roll', 'idle')),
        'hea': ([('sand_ji_x3', 'morning', -70), ('sand_ji_x3', 'noon', 62), ('sand_ji_x3', 'afternoon', 66), ('sand_ji_x2', 'evening', 70)], (), ('idle', 'pulse', 'idle'))}
def under(q):
    """绳姨晌午坐着的那只袋子，在她底下。游戏里是 mud_bag.gd 画的，偏后 4 格"""
    b = np.array(I.open(游 / 'art/newlook/drinker/小件.png').convert('RGBA').crop((40, 0, 80, 32)))[:, ::-1]; o = np.zeros_like(q); o[32:64, 12:52] = b; return np.where(q[..., 3:] > 0, q, o)
SPOT.update(liu.SPOT); who = yu.DO[WH][0]; C = tou.cells(WH); A = {**J(游 / f'art/patrol/{who}/{who}.json')['anims'], **yu.DO[WH][2]}; places, SHOW, FILM = SPOT[WH]; C = [(under(q[0]), q[1]) if WH == 'shen' and (10 <= i < 16 or i >= 40) else q for i, q in enumerate(C)]; W0 = J(游 / 'data/world.json')['planets']['sand']; BL = {b['id']: b['at'] for b in J(游 / 'data/maps/sand.json')['blocks']}; P = []; Q = []; ds = []
for area, part, dx in places:
    r_ = next(x for x in W0['residents']+W0['patrols'] if x['who'] == who and part in x['when'] and x['area'] == area); crowd_place.INSIDE = bool(r_.get('house')); T.WHERE = area; X0, Y0 = BL[area][0]+r_['at'], BL[area][1]+round(r_['y']); cam = [int(X0-230+dx*.4), int(Y0-168)]
    draw, X, Y = stage(cam, who, (X0+dx, Y0), part); f = r_['facing']; room = f"{area}/{r_['house']}" if r_.get('house') else None
    def d(q, draw=draw, X=X, Y=Y, f=f, cam=cam, area=area, room=room): z = shine(q, X, Y-1, f < 0, cam, area, 0., room); return draw([(np.zeros((68, 80, 4), np.uint8), f, 0)], [(z[0], int(z[1]), int(z[2]))])
    old = cellof(游 / 'art/patrol', who, J(游 / f'art/patrol/{who}/{who}.json')['anims'][r_.get('base', 'idle')]['frames'][0]); ds.append((d, cam, part, r_)); i0 = A[r_.get('base', 'idle')]['frames'][0]; Q += [d(old), d(C[i0][0])]
    bx = X-cam[0]; by = Y-cam[1]; box = (max(0, bx-90), by-84, max(0, bx-90)+180, by+20)
    show = SHOW if len(places) == 1 else tuple((yu.LOOK[WH][part]))
    P += [(part+' 现在的', Q[-2].crop(box))]+[(t, d(C[i][0]).crop(box)) for t, i in show]
nm = yu.DO[WH][1].split('：')[0]; board(P, D / f'{nm}_4倍.png', cols=4 if len(places) == 1 else len(show)+1); w = I.new('RGB', (480*len(Q), 540)); [(w.paste(q, (480*i, 0)), w.paste(q.convert('L').convert('RGB'), (480*i, 270))) for i, q in enumerate(Q)]; w.save(D / f'{nm}_原大和去色.png')
F = []
for d, cam, part, r_ in ds[:1]+[z for z in ds[1:] if z[3].get('act') or z[3].get('base')]:
    Y_ = BL[r_['area']][1]+round(r_['y'])-cam[1]; X_ = BL[r_['area']][0]+r_['at']-cam[0]; b = (max(0, X_-100), Y_-100, max(0, X_-100)+210, Y_+24); s = {}
    for a in FILM if WH == 'shen' else ((r_['base'], )*2 if r_.get('base') else ('idle', r_['act'], 'idle') if r_.get('act') else ('idle', )*2):
        for i in A[a]['frames']: s[i] = s.get(i) or d(C[i][0]).crop(b); F.append(s[i])
film(F, D / f'动图_{nm}.gif'); print(nm, len(F), '格')
