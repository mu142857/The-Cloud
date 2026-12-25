"""缸婆家的吊桶，看样子：后头是真的那一屏（tools/town_map.py 出的，把桶抹掉），她从屋顶上走过去，头碰着桶。python3 -B 看吊桶.py 出哪儿"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
R = Path(__file__).resolve().parents[4] / 'cloud_steam'; sys.path[:0] = [str(Path(__file__).resolve().parent), str(R / 'tools')]
import os, runpy, tempfile, numpy as np; from PIL import Image
import hang_sim as H; from 件具 import 读, 剪, 图集, ART_
X, Y = -60, 130; 框 = (73, 191, 89, 292); 出 = Path(sys.argv[1]).resolve(); 出.mkdir(parents=True, exist_ok=True)
开 = Image.open
def 换(f, *a, **k):
    im = 开(f, *a, **k)
    if str(f).endswith('sand_huaishu/upper.png'): q = np.array(im.convert('RGBA')); q[框[1]:框[3], 框[0]:框[2]] = 0; return Image.fromarray(q)
    return im
with tempfile.TemporaryDirectory() as t:
    f = f'{t}/a.png'; 旧 = os.getcwd(); os.chdir(R); 参 = sys.argv; sys.argv = ['town_map.py', '屏', str(X), str(Y), f, '--newlook']; Image.open = 换
    try: runpy.run_path(str(R / 'tools/town_map.py'), run_name='__main__')
    except SystemExit: pass
    finally: Image.open = 开; sys.argv = 参; os.chdir(旧)
    底 = np.array(开(f).convert('RGB')).astype(float)
u = 读(ART_ / '逆光/槐树下/upper.png'); m = np.zeros(u.shape[:2], bool); m[框[1]:框[3], 框[0]:框[2]] = True; m &= u[..., 3] > 0; T = 图集(); g, at = 剪(u, m, 0, 0)
d = dict(type='dangle', name='缸婆家的吊桶', bits=[dict(kind='摆', cell=T.放(g), at=at, hold=191, long=at[1] + len(g) - 1 - 191, most=2.6, period=2.6, late=0.)], layer='upper'); H.ATLAS = T.图()
host = H.Host(); her = H.Her(host, [[[20, 325], [175, 325]]], 28, (), [('等', 1.), ('走', 165), ('等', 1.4), ('跑', 30), ('等', 2.5)]); 晃 = H.MAKE['dangle'](d, host); 晃.clock = 40.; F = []
while her.todo and len(F) < 140:
    for _ in range(6): her.step(1 / 60); 晃.step(1 / 60)
    P = H.Paper(X, Y, 480, 270); P.a[:] = 底; P.ok[:] = True; q = H.Ops(); 晃.paint(q, q); q.play(P); i, ax, ay = her.frame(); P.img(i, H.rnd(her.x) - ax, H.rnd(her.y) - ay); F.append(Image.fromarray(P.a.astype(np.uint8)).crop((40, 20, 290, 240)).resize((750, 660), 0))
pal = F[0].quantize(255); F = [i.quantize(palette=pal, dither=0) for i in F]; F[0].save(出 / '吊桶.gif', save_all=True, append_images=F[1:], duration=100, loop=0); print(len(F), '格')
