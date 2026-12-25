"""只重出屋里的图，外墙一张不碰。
python 屋里_出.py 看        只比，不写：列出和 成品/ 不一样的
python 屋里_出.py 写        写进 成品/（室内、漏光、说明.json，还有 屋里的东西/）
面铺和拉坯铺的原图同时更新到 磨前/，再过 磨_街.压里 和 灶、斜光。第一轮以前的在 ../磨前_屋里/。"""
import sys, shutil, json, subprocess, tempfile; sys.dont_write_bytecode = True
from pathlib import Path; import numpy as np; from PIL import Image as I; import 磨_街 as J
here = Path(__file__).resolve().parent; 写 = sys.argv[1:] == ['写']; T = Path(tempfile.mkdtemp())
for a in (['出细.py', str(T)], ['屋里的东西.py', str(T / '屋里的东西')]): subprocess.run([sys.executable, '-B', *a], cwd=here, check=True, stdout=subprocess.DEVNULL)
for h, f in (('mian', J.灶), ('pi', J.斜光)):
    if 写: shutil.copyfile(T / h / '室内.png', J.前 / h / '室内.png')
    I.fromarray(f(J.压里(h, J.读(T / h / '室内.png')))).save(T / h / '室内.png')
for f in sorted(T.glob('*/*')):
    d, n = f.parent.name, f.name; o = J.成 / d / n
    if d != '屋里的东西' and n not in ('室内.png', '漏光.png', '说明.json'): continue
    同 = o.exists() and (json.loads(f.read_text()) == json.loads(o.read_text()) if n.endswith('json') else np.array_equal(J.读(f), J.读(o)))
    if not 同:
        print(('写了 ' if 写 else '不一样 ') + f'{d}/{n}')
        if 写: o.parent.mkdir(exist_ok=True); shutil.copyfile(f, o)
shutil.rmtree(T); print('好了')
