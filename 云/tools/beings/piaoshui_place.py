"""阿瓢放进水铺门口看（不开 Godot）：python3 -B piaoshui_place.py。罐子是照 顶罐子的罐 摆的样子，正式的归 sand-lift"""
import sys; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as T, crowd_place, piaoshui as A
from tou_place import *
C = tou.cells('pia'); H = A.holds(); hd = np.array(A.handle()); AN = A.A_; jl, js = tou.jar(); jw = jl.shape[1]; jh = jl.shape[0]
BL = {b['id']: b['at'] for b in J(游 / 'data/maps/sand.json')['blocks']}; at, part = 614, 'afternoon'
X0, Y0 = BL['sand_ji_s1'][0]+at, BL['sand_ji_s1'][1]+692; cam = [X0-190, Y0-168]; T.WHERE = 'sand_ji_s1'; crowd_place.INSIDE = False
base, clean, _ = shot(cam, part, crowd_new, {}, (X0+94, Y0)); full = np.array(base); bare = np.array(clean); her = (full != bare).any(-1)
def d(i, jars=(0, 1, 2), dx=0, h=1, octo=0, face=1):
    im = I.fromarray(bare).convert('RGBA'); z = shine(C[i][0], X0, Y0, face < 0, cam, 'sand_ji_s1', 0., None); jx = X0+65-36-jw//2
    im.alpha_composite(I.fromarray(z[0]), (int(z[1])-cam[0], int(z[2])-cam[1]))
    if h: im.alpha_composite(I.fromarray(hd), (int(z[1])-cam[0]+H[i][0], int(z[2])-cam[1]+H[i][1]))
    for k in jars: im.alpha_composite(I.fromarray(jl), (jx+k*24+dx-cam[0], Y0-jh+1-cam[1]))
    q = np.array(im.convert('RGB'))
    if octo: q[her] = full[her]
    return I.fromarray(q)
by = Y0-cam[1]; b = (130, by-80, 320, by+20); P = [(t, d(i, h=h).crop(b)) for t, i, h in (('站着', 0, 1), ('舀', 5, 1), ('倒', 8, 1), ('轮到她，弯下来', 12, 1), ('眯着眼往罐口里瞧', 13, 1), ('把手拿走了', 14, 0), ('敲', 16, 1), ('竖着耳朵听', 17, 1), ('抬头看看', 19, 1))]
board(P, D / '阿瓢_4倍.png', cols=3); Q = [d(0, octo=1, jars=(0, 1)), d(12, octo=1, jars=(0, 1))]; w = I.new('RGB', (960, 540)); [(w.paste(q, (480*i, 0)), w.paste(q.convert('L').convert('RGB'), (480*i, 270))) for i, q in enumerate(Q)]; w.save(D / '阿瓢_原大和去色.png')
F = []; put = lambda n, **k: [F.append(d(i, **k).crop(b)) for i in AN[n]['frames']]; put('idle'); put('scoop'); put('scoop')
for n, i in enumerate(AN['push']['frames']): F.append(d(i, dx=[0, 0, 0, 4, 6, 6][n]).crop(b))
put('look'); put('bend'); put('idle', h=0); put('knock', h=0); film(F, D / '动图_阿瓢.gif'); print(len(F), '格')
