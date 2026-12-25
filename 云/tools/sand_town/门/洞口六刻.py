"""钻洞换地方（mouth.gd）：三对洞口（窖水 = 水窖后门）来回各六刻，用穿大衣的主角。python3 -B 洞口六刻.py 出图.png"""
import sys, math
from pathlib import Path
OUT = sys.argv[1]; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.argv = ["x"]
import 六刻 as S, 重放洞 as D
import numpy as np
from PIL import Image
def 她(c, f):
    b = S.E.g["Body"](); b.ground_x = -200; b.ground = S.GL([1.] * 401); b.facing = -1 if f else 1; b.put(S.V2(0, 0))
    for _ in range(30): b.tuck = -float(S.SQUASH[c]); b.walk(1 / 60, S.V2(0, 0), 0., 0, False)
    return S.draw_her(dict(body=b, i=c, anim=0., touch=False)).astype(np.uint8)
_m = {}
def 她_(c, f, 高):
    c = S.stoop(高) if c else 0      # 洞口多高就弯到多高
    if (c, f) not in _m: _m[c, f] = 她(c, f)
    return _m[c, f]
def 贴图(a, t, x, y, cam, f, mul):
    X, Y = int(round(x)) - 92 - int(cam[0]), int(round(y)) - 1 - 100 - int(cam[1]); ys, xs = np.nonzero(t[..., 3] > 127); v, u = ys + Y, xs + X; ok = (v >= 0) & (v < 270) & (u >= 0) & (u < 480); a[v[ok], u[ok]] = t[ys[ok], xs[ok], :3] * mul
D.她_, D.贴图 = 她_, 贴图; rows = []
for n in ("沟里", "窖水", "车马店"):
    for 甲, 乙 in (D.对[n], D.对[n][::-1]):
        w, s = D.走(甲, 乙); g, to = D.点(甲), D.点(乙) + np.array(D.J[乙]["land"], float); r = []
        for i in (-1, 6, 10, 21, 25, 36):
            q = g if i * .04 < D.IN else to; x = int(min(220, max(0, q[0] - D.镜(q)[0] - 130))); r.append(Image.fromarray(w[4 + i].clip(0, 255).astype(np.uint8)).crop((x, 60, x + 260, 220)))      # 洞口贴着地图边的，截图跟着她
        rows.append(r)
W = Image.new("RGB", (6 * 263, len(rows) * 163)); [W.paste(im, (i * 263, j * 163)) for j, r in enumerate(rows) for i, im in enumerate(r)]; W.resize((W.width * 2, W.height * 2), 0).save(OUT)
