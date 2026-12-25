"""糖嫂偷糖那几套动作放进糖铺门口看（不开 Godot）：python3 -B tang_place.py"""
import sys; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as T, crowd_place, crowd_spots
from tou_place import *
a0 = next(b['at'] for b in crowd_spots.fresh.blocks(True) if b['id'] == 'sand_ji_s2'); W = np.array(tou.pole()); C = tou.cells('tang'); A = tou.NAME['tang'][2]; crowd_place.INSIDE = False; T.WHERE = 'sand_ji_s2'; P = {}
cam = [a0[0]-90, a0[1]+430]; draw, X, Y = stage(cam, 'sand_candy', (a0[0]+150, a0[1]+607), 'afternoon'); print(X, Y, a0)
def sun(k, part):                                                                                     # 把子在游戏里是代码直接贴的，不过太阳光。所以图里先照好，和她身上、竖着的那根一个亮
    o = np.zeros((68, 120, 4), np.uint8)
    for x0 in (0, 40):
        q = W[:, k*120+x0:k*120+x0+80]; z, x, y, _ = shine(q, X+x0, Y-1, False, cam, 'sand_ji_s2', 0., None); u = np.array(z); m = np.zeros((68, 200, 4), np.uint8); dx, dy = int(x)-(X-36), int(y)-(Y-64); h = u[max(0, -dy):68-max(0, dy)]; m[max(0, dy):max(0, dy)+len(h), dx:dx+u.shape[1]] = h; o[:, x0:x0+80] = np.where(m[:, x0:x0+80, 3:] > 0, m[:, x0:x0+80], o[:, x0:x0+80])
    if True:                                                                                          # 细杆子整根勾亮像烧红的铁丝：糖那头以外，只留两段亮，别的压回木头色
        for yy, xx in zip(*np.where((o[..., 3] > 0) & (np.arange(120)[None] < (50 if k == 0 else 84)))): on = (xx-(18 if k == 0 else 46)) % 29 in range(6, 15) and (yy == 0 or o[yy-1, xx, 3] == 0); o[yy, xx, :3] = (196, 128, 84) if on else (134, 84, 60) if yy == 0 or o[yy-1, xx, 3] == 0 else (98, 60, 48)
    return o
LIT = np.concatenate([sun(k, 'afternoon') for k in range(3)], 1); I.fromarray(LIT).save(D / '糖把子_横.png'); print(LIT.shape, set(np.unique(LIT[..., 3])))
def d(i, k=None):
    if (i, k) not in P:
        q, x, y, _ = shine(C[i][0], X, Y-1, False, cam, 'sand_ji_s2', 0., None); o = [(q, int(x), int(y))]
        if k is not None: o.append((LIT[:, k*120:k*120+120], X-36, Y-64))
        P[i, k] = draw([(np.zeros((68, 80, 4), np.uint8), 1, 0)], o).crop((50, 85, 290, 200))
    return P[i, k]
L = [('朝右看着街', d(26)), ('偏右', d(10)), ('正对着', d(11)), ('偏左', d(12)), ('朝左，这时候能拿', d(27)), ('朝右', d(26)), ('眼睛先回来', d(13)), ('眼睛先回来', d(14)), ('眼睛先回来', d(15)), ('要回头了', d(16)), ('尾巴一甩', d(17, 0)), ('接住，横过来', d(18, 1)), ('往下一压', d(19, 2)), ('一颗一颗点', d(22)), ('愣住', d(25))]
board(L, D / '糖嫂_偷糖_4倍.png', cols=5); w = I.new('RGB', (960, 460)); [(w.paste(d(*k), (240*i, 0)), w.paste(d(*k).convert('L').convert('RGB'), (240*i, 115)), w.paste(d(*m), (240*i, 230)), w.paste(d(*m).convert('L').convert('RGB'), (240*i, 345))) for i, (k, m) in enumerate((((26,), (18, 1)), ((27,), (20, 2)), ((16,), (22,)), ((11,), (25,))))]; w.save(D / '糖嫂_偷糖_原大和去色.png')
LK, LB = A['look']['frames'], A['look_back']['frames']; w = I.new('RGB', (5*240, 460)); [(w.paste(d(i), (240*k, 230*r)), w.paste(d(i).convert('L').convert('RGB'), (240*k, 230*r+115))) for r, q in enumerate((LK, LB)) for k, i in enumerate(q)]; w.save(D / '糖嫂_转头_原大和去色.png')
F = [d(0)]*4+[d(LK[0])]*4+[d(i) for i in LK[1:4] for _ in (0, 1)]+[d(LK[4])]*10+[d(LB[4])]*5+[d(i) for i in LK[3:0:-1]]+[d(LK[0])]*4+[d(i, min(k, 2)) for k, i in enumerate(A['bar']['frames'])]+[d(20, 2)]*8+[d(0)]*4+[d(i) for i in A['count']['frames']]+[d(25)]*4
film(F, D / '动图_糖嫂_偷糖.gif')
