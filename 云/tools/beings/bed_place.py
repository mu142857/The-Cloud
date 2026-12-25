"""咚伯晌午闻着面味起来、摆手不要（鼓楼里），老瘪抱着货往棚里跑（底下街上）。不开 Godot：python3 -B bed_place.py 床 | 跑 | 碗"""
import sys; WH = sys.argv[1]; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as T, crowd_place, liu, mian
from tou_place import *
tou.NAME.update(liu.DO); W0 = J(游 / 'data/world.json')['planets']['sand']; BL = {b['id']: b['at'] for b in J(游 / 'data/maps/sand.json')['blocks']}
def pair(P, f): w = I.new('RGB', (480*len(P), 540)); [(w.paste(q, (480*j, 0)), w.paste(q.convert('L').convert('RGB'), (480*j, 270))) for j, q in enumerate(P)]; w.save(f)
if WH == '床':
    C = tou.cells('dong'); A = tou.NAME['dong'][2]; r_ = next(x for x in W0['residents'] if x['who'] == 'sand_drummer' and 'noon' in x['when']); T.WHERE = r_['area']; crowd_place.INSIDE = True; X0, Y0 = BL[r_['area']][0]+r_['at'], BL[r_['area']][1]+round(r_['y']); cam = [X0-250, Y0-190]
    draw, X, Y = stage(cam, 'sand_drummer', (X0+76, Y0), 'noon'); f = r_['facing']; bw = [np.array(I.fromarray(liu.BWLS[:, k*22:k*22+22])) for k in (0, 1)]; S_ = {}
    def d(i, b=None):
        if (i, b) not in S_:
            z = shine(C[i][0], X, Y-1, f < 0, cam, r_['area'], 0., f"{r_['area']}/{r_['house']}"); S_[i, b] = draw([(np.zeros((68, 80, 4), np.uint8), f, 0)], ([] if b is None else [(bw[b], X+30-9, Y-1-17)])+[(z[0], int(z[1]), int(z[2]))])
        return S_[i, b]
    bx = X-cam[0]; by = Y-cam[1]; box = (bx-60, by-84, bx+110, by+16); print(X, Y, cam)
    P = [('睡着，面搁下了', d(11, 0)), ('鼻子一动', d(31, 0)), ('抬头', d(32, 0)), ('前爪撑直（新加）', d(56, 0)), ('坐起来', d(33, 0)), ('瞪圆了', d(34, 0)), ('往前探', d(35, 0)), ('起身', d(36, 0)), ('端碗', d(38)), ('端起来', d(39)), ('放回去', d(41)), ('摸肚子', d(40, 1)), ('凉的：闻一下', d(42)), ('摆手', d(43)), ('摆过去', d(44)), ('往底下指', d(45))]
    board([(t, q.crop(box)) for t, q in P], D / '咚伯晌午_4倍.png', cols=5); pair([P[k][1] for k in (0, 3, 8, 13)], D / '咚伯晌午_原大和去色.png'); nb = A['noodle_hot_bed']; L = [11]*4+[12]*2+[13]*3+[14, 13, 12, 12]
    F = [d(i) for i in L]+[d(i, 0) for i in L[:8]+A['get_up']['frames']]+[d(i, 0 if k < nb['take'] else None) for k, i in enumerate(nb['frames'])]+[d(i, 1) for i in A['lie_down']['frames']+L]+[d(0)]*4+[d(i) for i in A['refuse']['frames']]
    film([q.crop(box) for q in F], D / '动图_咚伯晌午.gif', sc=4)
elif WH == '碗':
    import kong_wan; K = [np.array(q) for q in kong_wan.make()]; C = tou.cells('dong'); A = tou.NAME['dong'][2]; r_ = next(x for x in W0['residents'] if x['who'] == 'sand_drummer' and 'morning' in x['when']); T.WHERE = r_['area']; crowd_place.INSIDE = False; X0, Y0 = BL[r_['area']][0]+r_['at'], BL[r_['area']][1]+round(r_['y']); cam = [X0-250, Y0-190]; f = r_['facing']
    draw, X, Y = stage(cam, 'sand_drummer', (X0+90, Y0), 'morning')
    def d(i, b=0): z = shine(C[i][0], X, Y-1, f < 0, cam, r_['area'], 0., None); q = K[b]; return draw([(np.zeros((68, 80, 4), np.uint8), f, 0)], [(q[:, ::-1] if f < 0 else q, X-22*f-(13 if f < 0 else 12), Y-1-17), (z[0], int(z[1]), int(z[2]))])
    bx = X-cam[0]; by = Y-cam[1]; box = (bx-60, by-84, bx+110, by+16); lb, sn = A['look_bowl'], A['sniff']; print(X0, Y0, f)
    board([(t, d(i, b).crop(box)) for t, i, b in (('平时', 0, 0), ('回头', 46, 0), ('压住碗沿', 47, 1), ('往里瞧', 48, 1), ('空的', 49, 1), ('松手', 50, 2), ('耳朵转过来', 51, 0), ('折的也抬起来', 52, 0), ('探头', 53, 0), ('鼻子一抽', 54, 0))], D / '咚伯看碗闻面_4倍.png', cols=5); pair([d(0), d(48, 1), d(52), d(54)], D / '咚伯看碗闻面_原大和去色.png')
    F = [d(i) for i in (0, 0, 0, 1, 1, 1, 2, 0)]+[d(i, b) for i, b in zip(lb['frames'], lb['dish'])]+[d(i) for i in (0, 0, 0, 1, 1, 1, 2, 0)]+[d(i) for i in sn['frames']]; film([q.crop(box) for q in F], D / '动图_咚伯看碗闻面.gif', sc=4)
else:
    C = tou.cells('bie'); r_ = next(x for x in W0['residents'] if x['who'] == 'sand_junkman' and 'noon' in x['when'] and x['area'] == 'sand_ji_x3'); T.WHERE = r_['area']; crowd_place.INSIDE = False; X0, Y0 = BL[r_['area']][0]+r_['at'], BL[r_['area']][1]+round(r_['y']); cam = [X0-70, Y0-196]
    draw, X, Y = stage(cam, 'sand_junkman', (X0+250, Y0), 'noon')
    def d(i, x, f): z = shine(C[i][0], X+x, Y-1, f < 0, cam, r_['area'], 0., None); return draw([(np.zeros((68, 80, 4), np.uint8), f, 0)], [(z[0], int(z[1]), int(z[2]))])
    A = tou.NAME['bie'][2]; F = [d(i, 0, -1) for i in [0, 0, 1, 1, 0, 1]+[11, 12, 12, 12, 12, 12]]+[d(41, 0, 1)]+[d(33+k % 8, 9*k, 1) for k in range(34)]; film([q.crop((20, 80, 440, 220)) for q in F], D / '动图_老瘪_跑.gif', sc=3); by = Y-cam[1]
    board([(t, q.crop((70+a-60, by-78, 70+a+60, by+12))) for t, q, a in [('坐着', F[0], 0), ('听见了', F[8], 0), ('转身', F[12], 0)]+[(f'跑 {k+1}', F[13+k], 9*k) for k in range(2, 9)]], D / '老瘪_跑_4倍.png', cols=5); pair([F[0], F[8], F[22], F[32]], D / '老瘪_跑_原大和去色.png')
