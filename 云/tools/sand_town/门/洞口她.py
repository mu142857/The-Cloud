"""站着、弯着腰的她（穿大衣的），洞口六刻.py 和 车马店后门_看.py 用"""
import numpy as np
import 六刻 as S
def 她(c, f):
    b = S.E.g["Body"](); b.ground_x = -200; b.ground = S.GL([1.] * 401); b.facing = -1 if f else 1; b.put(S.V2(0, 0))
    for _ in range(30): b.tuck = -float(S.SQUASH[c]); b.walk(1 / 60, S.V2(0, 0), 0., 0, False)
    return S.draw_her(dict(body=b, i=c, anim=0., touch=False)).astype(np.uint8)
