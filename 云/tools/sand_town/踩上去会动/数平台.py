"""能站的平台里哪些踩上去是死的，逐块数：python3 -B 数平台.py [装]      装 = 照游戏里已经装好的零件数，不写就照 云/ 里刚拆出来的数
会动的算四种来源：hang.gd 的板、棚、树枝、吊桥（件.json），touch.gd 的瓦、土屋顶、筐、车、长凳（data/maps/touch_*.json），lift.gd 的草席兜，slider.gd 的滑索。
一段路分两头，连着的几段（同一高、头碰头）合成一样东西。每一列上下差 7 格以内有会动的才算，一样东西一半以上的列会动就算会动。"""
import json, sys; sys.dont_write_bytecode = True
from pathlib import Path
H = Path(__file__).resolve(); 云 = H.parents[3]; R = 云.parent / 'cloud_steam'; sys.path.insert(0, str(R / 'tools')); import fresh
装 = '装' in sys.argv; AT = {b['id']: b['at'] for b in fresh.blocks(True)}; 会 = []
def 线高(q, x):
    for a, b in zip(q, q[1:]):
        if min(a[0], b[0]) <= x <= max(a[0], b[0]) and a[0] != b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
def 收(f, ox, oy):
    for t in json.loads(f.read_text())['things']:
        if t['type'] in ('deck', 'shed', 'bough', 'bridge'): l = t.get('line') or [[t['x0'], t['y']], [t['x1'], t['y']]]; 会.append((t['x0'] + ox, t['x1'] + ox, [[a + ox, b + oy] for a, b in l], t['name']))
for q, ox, oy in (('陶瓦镇', 0, 0), ('屋里', 0, 0), ('集市', -1960, -460), ('暗渠', 640, -1960)): 收((R / 'art/newlook/踩上去会动' if 装 else 云 / 'art/sand_town/踩上去会动') / q / '件.json', ox, oy)
收(R / 'art/newlook/lianggou/踩上去会动/件.json' if 装 and (R / 'art/newlook/lianggou/踩上去会动/件.json').exists() else 云 / 'art/sand_town/凉沟/踩上去会动/件.json', 5440, -3445)
for f in (R / 'data/maps').glob('touch_*.json'):
    if f.with_name(f.stem + '_new.json').exists(): continue
    d = json.loads(f.read_text()); o = AT.get(d.get('block'), [0, 0])
    for t in d.get('things', []):
        if str(t.get('kind', '')).startswith('踩_') or t.get('kind') in ('松瓦', '长凳'): w = t.get('w', 16); a, b = t.get('x0', t['x'] - w / 2), t.get('x1', t['x'] + w / 2); 会.append((a + o[0] - 2, b + o[0] + 2, [[a + o[0] - 2, t['y'] + o[1]], [b + o[0] + 2, t['y'] + o[1]]], t['kind']))
块 = []
for b in fresh.blocks(True):
    ax, ay = AT[b['id']]
    for i, p in enumerate(fresh.walk(b['id'], True)['paths']):
        if p['kind'] != 'platform': continue
        q = sorted([x + ax, y + ay] for x, y in p['points'])
        if q[-1][0] - q[0][0] < 2: continue
        会动 = {}
        for x in range(int(q[0][0]), int(q[-1][0])):
            y = 线高(q, x + .5); g = next((g[3] for g in 会 if g[0] <= x <= g[1] and (z := 线高(g[2], min(max(x + .5, g[2][0][0]), g[2][-1][0]))) is not None and abs(z - y) <= 7), None); 会动[x] = g
        名 = [str(p.get('a')), str(p.get('b'))]; 块.append(dict(b=b['id'][5:], ids=[i], q=q, 名=名, 会=会动, y=q[0][1], 屋=bool(p.get('house'))))
合 = []
for k in sorted(块, key=lambda k: (k['b'], k['q'][0][0])):
    m = next((m for m in 合 if m['b'] == k['b'] and abs(m['q'][-1][0] - k['q'][0][0]) < 2 and abs(m['q'][-1][1] - k['q'][0][1]) < 2), None)
    if m and not (m['q'][0][1] == m['q'][-1][1]) != (k['q'][0][1] == k['q'][-1][1]): m['ids'] += k['ids']; m['q'] += k['q'][1:]; m['名'][1] = k['名'][1]; m['会'].update(k['会'])
    else: 合.append(k)
死 = []; 索 = ('鼓楼顶右',); 兜 = ('草席左头',)
for k in 合: k['长'] = len(k['会']); k['几成'] = sum(v is not None for v in k['会'].values()) / k['长']; k['活'] = k['几成'] >= .5 or k['名'][0] in 索 + 兜
死 = [k for k in 合 if not k['活']]
if __name__ == '__main__':
    print(f"一共 {len(合)} 样，长 {sum(k['长'] for k in 合)}；会动 {len(合) - len(死)} 样；死的 {len(死)} 样，长 {sum(k['长'] for k in 死)}")
    for k in sorted(死, key=lambda k: -k['长']): print(k['b'], '#' + ','.join(map(str, k['ids'])), k['名'][0], '→', k['名'][1], f"x {k['q'][0][0] - AT['sand_' + k['b']][0]:.0f}–{k['q'][-1][0] - AT['sand_' + k['b']][0]:.0f} y {k['y'] - AT['sand_' + k['b']][1]:.0f}", '长', k['长'], f"{k['几成']:.0%}" if k['几成'] else '')
