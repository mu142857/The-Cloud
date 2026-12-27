"""查视差.py：全星球的远近层，后头的不许比前头的快，横着竖着都查；再查每次硬换（until、from、换天）那一下屏上变没变。
只读 云/planets 里的数和图，几秒钟。改了哪一层的速度、换图的位置，跑一遍。"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[4] / '云/planets'
if len(sys.argv) > 1: R = Path(sys.argv[1])
J, G, SK = (json.loads((R / f'data/{n}.json').read_text()) for n in ('maps/sand_jing', 'maps/sand_lg', 'sky'))
W = SK['走法']['地上']; at = lambda t, x: float(np.interp(x, *zip(*t))); r0 = lambda v: int(np.floor(v + .5)); bad = 0
FAR = J['far_new']['layers']; reach = lambda l: (l.get('from', SK['图'].get(l['name'], {}).get('从', -9e9)), l.get('until', SK['图'].get(l['name'], {}).get('地上到', 9e9)))
reach_sand = {'尘河': (-9e9, W['散'][-1][0])}
def beyond(l, x):
    """和 sky.gd 的 beyond 一样：两头照头一段、末一段的斜度接着走"""
    p, q = l[:2] if x < l[0][0] else l[-2:] if x > l[-1][0] else next(z for z in zip(l, l[1:]) if x <= z[1][0])
    return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])
def order(name, rows):
    """rows 从后到前 (名, 横, 竖, 从, 到)：同时在画面里的两层才比"""
    global bad; print(name)
    for i, a in enumerate(rows):
        print('  %-14s 横 %-5s 竖 %s' % (a[0], a[1], a[2]))
        for b in rows[i + 1:]:
            if max(a[3], b[3]) < min(a[4], b[4]) and (a[1] > b[1] or a[2] > b[2]): bad += 1; print('    ✗ 比前面的 %s 快（%s %s）' % b[:3])
wide = lambda n: next((w['speed'], w['speed_y']) for w in J['wide'] if w['over'] == [n, 0] and w.get('look') == 'new')
def span(l): a, b = reach(l); c, d = reach_sand.get(l['name'], (a, b)); return max(a, c), min(b, d)
order('镇上、赶集路、集市', [(l['name'], *l['speed'], *span(l)) for l in FAR] + [(n, *wide(n), -9e9, 9e9) for n in ('后二', '后一')] + [('地面', 1, 1, -9e9, 9e9)] + [('最前 %s' % s, s, 1, -9e9, 9e9) for s in sorted({w['speed'] for w in J['wide'] if w['over'][0] == '最前' and 'speed' in w and w.get('look') != 'old'})])
g = G['gou']; row = lambda q: (q['n'], *q['speed'], -9e9, 9e9); air = [q for q in g['front'] if q.get('z', [''])[0] == '后一']; rest = [q for q in g['front'] if q not in air]
order('凉沟里', [row(q) for q in g['far'] + air] + [('地面', 1, 1, -9e9, 9e9)] + [row(q) for q in sorted(rest, key=lambda q: q['speed'][0])]); order('凉沟码头外头', [row(q) for q in g['out']])
pic = {l['name']: np.array(Image.open(R / l['pic'].removeprefix('res://planets/')).convert('RGBA')) for l in FAR}
def screen(x, y):
    im = np.zeros((270, 480, 4), np.uint8); y = min(max(y + at(W['抬'], x), -290), 480)
    for l in FAR:
        n = l['name']; q = SK['图'].get(n); a, b = span(l)
        if not a <= x < b or n == '尘河' : continue
        d = r0(beyond(W['沙高' if n == '沙墙' else '近沙高'], x)) if n in ('沙墙', '近沙') else 0
        px, py = (-r0((x - q['起']) * q['速'][0]), d - q['上'] - r0((y - 181) * q['速'][1])) if q else (l['at'][0] - r0((x + 2060) * l['speed'][0]), l['at'][1] - r0((y - 181) * l['speed'][1]))
        a = pic[n]; h, w = a.shape[:2]; x0, x1, y0, y1 = max(px, 0), min(px + w, 480), max(py, 0), min(py + h, 270)
        if x1 > x0 and y1 > y0:
            s = a[y0 - py:y1 - py, x0 - px:x1 - px]; k = s[..., 3] > 0
            if 'fade_x' in l and x > l['fade_x'][1]: continue
            im[y0:y1, x0:x1][k] = s[k]
    return im
print('硬换那一下（镜头挪 1 格，屏上多变了几格；平常挪 1 格变多少在后头）')
for x in sorted({int(v) for l in FAR for v in span(l) if -2060 < v < 10360} - {W['散'][-1][0]}):
    for y in (60, 140, 208):
        d = lambda p: int((screen(p - 1, y) != screen(p, y)).any(-1).sum()); a, usual = d(x), max(d(x + k) for k in range(-45, 46, 6) if k); worse = a > usual * 1.5 + 200; bad += worse; print('  镜头 (%d, %d)：%d，平常 %d%s' % (x, y, a, usual, '  ✗' if worse else ''))
print('没毛病' if not bad else f'{bad} 处不对')
