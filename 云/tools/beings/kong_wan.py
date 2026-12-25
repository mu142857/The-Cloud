"""空碗（咚伯脚边那只）：横着三格，每格 26×18，碗底正中 (12, 17)。0 放着 1 被槌头压住，朝右歪 2 松手，往左晃一下。python3 -B kong_wan.py"""
import numpy as np, os
from PIL import Image
W = os.path.dirname(os.path.abspath(__file__))+'/../../art/sand_town/热面/'; H = lambda c: tuple(int(c[i:i+2], 16) for i in (0, 2, 4))+(255,)
def make():
    src = np.array(Image.open(W+'碗.png').convert('RGBA')); o = np.zeros((18, 26, 4), np.uint8); o[:, 3:25] = src[:, 22:44]; full = [tuple(int(v) for v in c) for c in np.unique(src[:, :22].reshape(-1, 4), axis=0)]
    N = {'a': H('ffefbd'), 'b': H('ecc068'), 'c': H('a46228')}
    put = lambda q: [o.__setitem__((y, x), N[k] if k in N else H(k)) for x, y, k in q]
    # 碗里剩的汤底子，粘在碗沿上的一根干面条，挂到碗肚子上打个弯
    put([(x, 10, '6a3428') for x in range(9, 15)]+[(8, 9, 'b'), (7, 10, 'a'), (8, 10, 'b'), (7, 11, 'a'), (7, 12, 'b'), (8, 12, 'c'), (7, 13, 'b'), (8, 14, 'b'), (9, 14, 'a'), (10, 13, 'a'), (10, 14, 'c')])
    # 一双筷子横搁在碗口上，右头搭出去
    put([(x, 8 if x < 13 else 7, 'a85f42') for x in range(3, 24)]+[(x, 8 if x > 17 else 9, '6a3428') for x in range(9, 25)])
    # 碗沿提亮一档：早上背着光，别跟台子糊在一起
    for f, g in (('f4dcb0', 'fff3d2'), ('d9a878', 'f0cc9a'), ('c98a66', 'dea07a')): o[np.all(o == H(f), -1)] = H(g)
    def tilt(a, cx):
        big = Image.fromarray(np.kron(o, np.ones((4, 4, 1), np.uint8))); q = np.array(big.rotate(-a, resample=0, center=(cx*4+2, 17*4+2)))[1::4, 1::4]; q[q[..., 3] < 128] = 0; low = np.where(q[..., 3].any(1))[0].max(); return np.roll(q, 17-low, 0)
    return [o, tilt(17, 15), tilt(-9, 9)]
if __name__ == '__main__':
    C = make(); Image.fromarray(np.concatenate(C, 1)).save(W+'空碗.png'); print('空碗.png', [int((c[..., 3] > 0).sum()) for c in C])
