"""盖盖帽子掉了那几套，放进街上看（不开 Godot）：python3 -B lid_place.py"""
import sys; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as T, crowd_place, crowd_spots, crowd
from tou_place import *
B0 = {b['id']: b['at'] for b in crowd_spots.fresh.blocks(True)}; F, J = crowd.kid_out(); A = J['anims']; crowd_place.INSIDE = False; T.WHERE = 'sand_ji_s2'; o = B0['sand_ji_s2']; w0 = B0['sand_ji_s1']; HAT = np.array(I.open(游 / 'art/newlook/candy/果壳帽.png').convert('RGBA'))
WHO = next(x['who'] for x in json.loads((游 / 'data/world.json').read_text())['planets']['sand']['residents'] if x['name'] == '盖盖')
S = {}
for nm, cam, me in (('家', [o[0]+260, o[1]+430], (o[0]+340, o[1]+596)), ('棚', [w0[0]+1080, None], (w0[0]+1190, None))):
    if cam[1] is None: cam[1] = o[1]+430; me = (me[0], S['家'][2]+14)
    S[nm] = (cam, )+stage(cam, WHO, me, 'afternoon')[::2]; S[nm] = (cam, stage(cam, WHO, me, 'afternoon')[0], S[nm][2])
_, X, Y = stage(S['家'][0], WHO, (o[0]+340, o[1]+596), 'afternoon'); print(X, Y)
ROADY = json.loads((游 / 'data/maps/sand_ji.json').read_text())['flow'][0]['line'] if False else None
def d(i, f=-1, x=0, hat=None, seen={}):
    k = (i, f, x, hat)
    if k not in seen:
        cam, draw = S['家'][0], S['家'][1]; q, a, b, _ = shine(F[i][0], X+x, Y-1, f < 0, cam, 'sand_ji_s2', 0., None, '人'); t = [(q, int(a), int(b))]
        if hat is not None: t.insert(0, (HAT[30:60, 270:300] if HAT.shape[0] >= 60 else HAT[:30, :30], X+hat-15, Y-30))
        seen[k] = draw([(np.zeros((68, 80, 4), np.uint8), 1, 0)], t).crop((40, 95, 240, 190))
    return seen[k]
L = [('现在的', d(0)), ('帽子掉了，愣住', d(20)), ('往头上一摸', d(21)), ('没有', d(23)), ('扑出去', d(24)), ('光头追', d(25)), ('腾空', d(27)), ('蹲着看天上的灯', d(31)), ('弯腰', d(36, hat=-17)), ('捡起来', d(37)), ('拍一下', d(39)), ('举过头', d(40)), ('扣上', d(41)), ('扶着跑回来', d(43, 1)), ('捂紧，扭头', d(49, 1))]
board(L, D / '盖盖_动作_4倍.png', cols=5); w = I.new('RGB', (1000, 380)); [(w.paste(d(*k), (200*i, 0)), w.paste(d(*k).convert('L').convert('RGB'), (200*i, 95)), w.paste(d(*m), (200*i, 190)), w.paste(d(*m).convert('L').convert('RGB'), (200*i, 285))) for i, (k, m) in enumerate((((0,), (31,)), ((21,), (37,)), ((24,), (40,)), ((25,), (43, 1)), ((27,), (49, 1))))]; w.save(D / '盖盖_动作_原大和去色.png')
fr = A['idle']['frames']; Q = [d(i) for i in fr[:8]]+[d(i) for i in A['lost']['frames']]
Q += [d(A['run_bare']['frames'][k % 6], -1, -9*(k+1)) for k in range(11)]; x = -99
Q += [d(A['crouch_bare']['frames'][k//2 % 4], -1, x, x-17) for k in range(14)]+[d(i, -1, x, x-17 if n < 2 else None) for n, i in enumerate(A['pick']['frames'])]
Q += [d(A['run']['frames'][k % 6], 1, x+7*(k+1)) for k in range(14)]+[d(A['guard']['frames'][k//2 % 6], 1) for k in range(18)]
film(Q, D / '动图_盖盖_捡帽子.gif')
