"""拼沟口的一屏。取()、画(T, cx, cy, at)。y 1040 往下接 半腰。"""
from 沟口 import *; import 远沟口, os
次序 = ('5_崖身', '6_后排', '7_前排', '7b_叶', '8_脚下', '8b_小东西')
def 取():
    R = {l.n: l for l in B.读('kou.npz')}; Y_ = {l.n: l for l in B.读('yao.npz')}
    for l in Y_.values(): l.a[:1040 - l.y0] = 0
    for l in R.values(): l.a[1040 - l.y0:] = 0
    return dict(F=远沟口.取2(), R=R, Y=Y_, 前=B.读('kou_fg.npz') if (S_ / 'kou_fg.npz').exists() else [])
def 画(T, cx, cy, at=None, 前=True):
    im = np.zeros((270, 480, 3), np.uint8); im[:] = (255, 0, 255); Z = list(T['F'])
    for n in 次序:
        Z.append(T['R'][n]); n in T['Y'] and Z.append(T['Y'][n]); n == '7b_叶' and Z.append(T['Y']['6b_气和水'])
    for l in Z: c = l.屏(cx, cy); k = c[..., 3] > 0; im[k] = c[k][:, :3]
    if at: im = B.章鱼(im, cx, cy, at)
    for l in T['前'] if 前 else []: c = l.屏(cx, cy); k = c[..., 3] > 0; im[k] = c[k][:, :3]
    return im
