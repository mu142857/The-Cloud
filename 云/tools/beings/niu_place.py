"""牛放进真画面看（不开 Godot）：python3 -B niu_place.py。店里、集市牲口市；门后那处见 云/tools/sand_town/门/车马店后门_看.py"""
import sys; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as T, crowd_place, niu
from tou_place import *
C = niu.cells('站'); A = J(游 / 'art/patrol/sand_niu/sand_niu.json')['anims']; W0 = J(游 / 'data/world.json')['planets']['sand']; BL = {b['id']: b['at'] for b in J(游 / 'data/maps/sand.json')['blocks']}; OLD = I.open(PAT / 'sand_niu/sand_niu.png').convert('RGBA') if 'PAT' in globals() and not isinstance(PAT, str) else I.open(游 / 'art/patrol/sand_niu/sand_niu.png').convert('RGBA'); P = []; Q = []; F = None
import tou_place
for area, part, at, dx in (('sand_zhenxi', 'noon', 1228, -74), ('sand_ji_x2', 'morning', 330, 96), ('sand_ji_x2', 'afternoon', 756, 84)):
    rs = [x for x in W0['residents'] if x['who'] == 'sand_niu' and part in x['when'] and x['area'] == area]; r_ = next(x for x in rs if x['at'] == at); crowd_place.INSIDE = bool(r_.get('house')); T.WHERE = area; X0, Y0 = BL[area][0]+r_['at'], BL[area][1]+round(r_['y']); cam = [int(X0-240+dx*.3), int(Y0-170)]
    # 台上只摆这一头：别的时段同一片可能还有一头，stage 按第一条算位置，所以自己补偏移
    draw, X, Y = stage(cam, 'sand_niu', (X0+dx, Y0), part); f = r_['facing']; room = f"{area}/{r_['house']}" if r_.get('house') else None; X, Y = X0, Y0+1
    def d(q, draw=draw, X=X, Y=Y, f=f, cam=cam, area=area, room=room): z = shine(q, X-(14 if f > 0 else -14), Y-1, f < 0, cam, area, 0., room); return draw([(np.zeros((68, 80, 4), np.uint8), f, 0)], [(z[0], int(z[1]), int(z[2]))])
    o = np.array(OLD.crop((0, 0, 100, 68))); by = Y-cam[1]; bx = X-cam[0]; b = (max(0, bx-105), by-86, max(0, bx-105)+210, by+20); q = [d(o), d(C[0][0]), d(C[8][0])]; Q += q[:2]; P += [(t, z.crop(b)) for t, z in zip((('店里 ' if room else '牲口市 ')+'现在的', '换上', '尾巴甩起来'), q)]
    if F is None: F = [d(C[i][0]).crop(b) for i in A['idle']['frames']+A['swish']['frames']+A['idle']['frames']]
board(P, D / '牛_4倍.png', cols=3); w = I.new('RGB', (480*len(Q), 540)); [(w.paste(q, (480*i, 0)), w.paste(q.convert('L').convert('RGB'), (480*i, 270))) for i, q in enumerate(Q)]; w.save(D / '牛_原大和去色.png'); film(F, D / '动图_牛_店里.gif')
G = niu.cells('卧'); K = niu.cells('走'); bg = I.new('RGB', (300, 100), (92, 62, 50)); fr = []
def z(q, x): i = bg.copy(); i.paste(I.new('RGB', (300, 14), (120, 84, 62)), (0, 86)); u = I.fromarray(q[1]); i.paste(u, (x, 23), u); return i
fr += [z(G[i], 20) for i in (0, 0, 0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0, 3, 3, 0, 4, 5, 4, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 11)]+[z(K[i % 12], 20+round((i+1)*1.4)) for i in range(48)]+[z(G[i], 20+67) for i in (11, 12, 12, 13, 14, 13, 14, 13, 14, 15, 15, 15, 12, 12, 11, 11)]
film(fr, D / '动图_牛_起身走过去吃.gif')
# 门后那处：借 车马店后门_看.py 的拼法，图换成新的
src = open(云 / 'tools/sand_town/门/车马店后门_看.py').read() if '云' in globals() else open(游.parent / '云/tools/sand_town/门/车马店后门_看.py').read()
F_ = 游.parent / '云/tools/sand_town/门/车马店后门_看.py'; src = src.replace('Image.open(S.R / "art/newlook/stable_door.png")', f'Image.open({str(D / "sand_niu/stable_door.png")!r})'); assert 'sand_niu/stable_door' in src
import tempfile, shutil; tmp = tempfile.mkdtemp(); sys.argv = ['x', tmp]; exec(compile(src, str(F_), 'exec'), {'__file__': str(F_), '__name__': 'x'})
for a in ('镇上推一下', '暗渠喂牛'): shutil.copy(f'{tmp}/{a}.png', D / f'牛_{a}.png')
shutil.rmtree(tmp)
