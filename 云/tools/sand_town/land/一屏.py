"""只拼一屏。一屏.py <第几屏> [存成的 png（原大）]"""
from 标杆看 import *
st = NEW(); LS = {n: layer(n) for n in (*SPEED, '脚边')}; s = shot(st, PX[int(sys.argv[1]) - 1], LS, items()).convert('RGB'); s.resize((1920, 1080), 0).save('/private/tmp/claude-501/s/078176767025/scratchpad/s.png')
if len(sys.argv) > 2: s.save(CLOUD / 'docs' / '一百遍' / f'{sys.argv[2]}.png')
