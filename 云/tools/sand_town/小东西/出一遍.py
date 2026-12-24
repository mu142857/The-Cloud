"""一遍的图：出一遍.py 遍号 地名 x y [存]。不写「存」只放到草稿里看：上面是第 56～65 遍的摆法，下面是现在的"""
import sys; from 屏 import *; import 摆
no, name, x, y = int(sys.argv[1]), sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); fy = min(floors(x), key=lambda v: abs(v - y)); new = 摆.build(); q = json.loads(Path('/private/tmp/claude-501/s/328603083960/scratchpad/旧清单.json').read_text())['件']; a = shot(x, fy, q, drop=摆.dropped(q)); b = shot(x, fy, new, drop=摆.dropped(new))
sheet([a, b], '/private/tmp/claude-501/s/328603083960/scratchpad/屏.png', 2, 1)
if '存' in sys.argv: b.convert('RGB').save(LOG / f'{no:03d}_{name}.png'); print('存了', f'{no:03d}_{name}.png')
