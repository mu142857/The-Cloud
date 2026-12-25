"""走斜绳时的大衣，八格：0～4 两只胳膊张开找平衡，从往后歪到往前歪；5～7 绳子在晃，蹲低，胳膊肘架着、手压低。
胳膊肘永远弯着。cells() 给 cloud_steam/tools/hero_make.py 用，放在 hero.png 第 6 行第 3～10 格。"""
import numpy as np, math
import hero_sim as S, climb_sim as M, caught_sim as K
def body():
    o = K.blank(); t = M.TORSO; m = t[..., 3] > 127; o[m] = t[m]; h = M.HEADS[0]; m = h[..., 3] > 127; o[m] = h[m]
    c = S.SHEET[:, :80]; m = (c[..., 3] > 127) & (c[..., 1] > c[..., 0]); m[:26] = m[33:] = False; o[m] = c[m]      # 领子盖在下巴前头
    hat = np.zeros((72, 80), bool); hat[:19] = S.HATS[0]; return o, hat
def arm(o, sh, el, hd, far):
    """上臂到肘、肘到手各一段，拐弯只圆一点点"""
    sh, el, hd = map(np.array, (sh, el, hd)); a, b = el + (sh - el) * .28, el + (hd - el) * .28
    ps = [tuple(sh + (a - sh) * t) for t in (0, .5)] + [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * el + t * t * b) for t in np.linspace(0, 1, 6)] + [tuple(b + (hd - b) * t) for t in (.5, 1)]
    K.tube(o, ps, 2.8, 2.2, M.FAR_ if far else M.NEAR)
def pose(t, low=0., wob=0.):
    """t：-1 往后歪（后手低前手高）～ 1 往前歪。low：蹲低几成"""
    o = K.blank(); L = lambda a, b: a + (b - a) * low
    e = (L(56., 55.5), L(45.5 + 2.2 * t, 44.5 + wob)); h = (L(60.5, 57.5), L(37.5 + 6.5 * t, 51. + wob)); arm(o, (46.5, 38.5), e, h, True); K.glove(o, M.OPEN if low < .5 else M.OPEN[::-1], K.rnd(h[0]) - 2, K.rnd(h[1]) - (4 if low < .5 else 0), 1)
    b, hat = body(); m = b[..., 3] > 127; o[m] = b[m]
    e = (L(23.5, 24.), L(45.5 - 2.2 * t, 44.5 - wob)); h = (L(19., 21.5), L(37.5 - 6.5 * t, 51. - wob)); arm(o, (33.5, 38.), e, h, False); K.glove(o, M.OPEN if low < .5 else M.OPEN[::-1], K.rnd(h[0]) - 3, K.rnd(h[1]) - (4 if low < .5 else 0), 0, True)
    return o, hat
def cells(): return [pose(t) for t in (-1., -.5, 0., .5, 1.)] + [pose(0., 1., w) for w in (-1., 0., 1.)]
