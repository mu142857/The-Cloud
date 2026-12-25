"""十屏里每样会被风吹的东西：往哪边、隔几秒一阵、和别的差多久。在 cloud_steam 下 python3 -B 风表.py → 打印；云/art/sand_town/风/十屏.txt。改前 = 12-25 这一轮以前的算法，留着比"""
import sys, json, math, glob; from pathlib import Path; import numpy as np; sys.path.insert(0, str(Path(__file__).parent)); import 风
块 = {b['id']: b['at'] for b in json.loads(Path('data/maps/sand.json').read_text())['blocks']}; J = json.loads(Path('data/maps/sand_jing.json').read_text()); 书 = json.loads(Path('data/sun/taowa.json').read_text()); 规 = json.loads(Path('data/touch.json').read_text())
屏 = [('面铺门口', 60, 170), ('染布架子', 1000, -170), ('鸽子房和竹架', 1210, 130), ('龙窑大烟囱', 2360, -170), ('土坑边', 3330, 190), ('赶集路，漫天沙', 4640, 170), ('牌坊', 5900, 170), ('糖铺和头一顶帐篷', 6440, 130), ('布庄大篷', 7190, 100), ('鼓楼东边', 8160, 80)]
t = np.arange(0, 260, .1); 旧怪 = 风.怪
def 旧阵(u, k): s = u - k * 6.5 - 旧怪(k) * 3; return s, .55 + .45 * 旧怪(k)
def 旧草(秒, x):
    u = 秒 - x / 95 + 50; k = math.floor(u / 6.5); s, h = 旧阵(u, k); a = s / 3.2; g = math.sin(a * math.pi) ** 2 * h if 0 < a < 1 else 0; return .13 * math.sin(u * 1.6 + x * .043) + .07 * math.sin(u * 2.9 + x * .11) + g * (.85 + .2 * math.sin(u * 8 + x * .2))
def 旧布(u, p):
    k = math.floor(u / 13) * 2; s, h = 旧阵(u, k); v = 0
    if s > 0: r = min(s / .8, 1); v = h * (.5 * (math.sin(s * math.pi / 3.2) ** 2 if s < 3.2 else 0) + .95 * r * r * (3 - 2 * r) * math.exp(-max(s - 2, 0) / 1.6) * math.sin(math.tau * s / p))
    return max(-1.1, min(1.1, v + .2 * math.sin(math.tau * u / (p * 1.7))))
def 列(x, y):
    o = []
    for w in J['wide']:
        if w.get('look') != 'new' or w['layer'].endswith('_晚') or w['layer'].startswith(('收摊', '不出摊')): continue
        s = w.get('speed', 1); X = w['at'][0] if s == 1 else w['at'][0] + (x - w['ref']) - math.floor((x - w['ref']) * s); Y = w['at'][1]
        if X > x + 470 or X + w['size'][0] < x + 10 or Y > y + 262 or Y + w['size'][1] < y + 8 or 'fade_y' in w and not w['fade_y'][0] < y < w['fade_y'][3]: continue
        if w['layer'] == '烟': o.append(('烟', w['pic'].split('/')[-1][:-4], w['at'][0], 0))
        elif 'hang' in w: b = w['hang']['bits'][0]; o.append(('布和吊着的' if s == 1 else '最前面的', w['layer'], X + b['at'][0] + b['cell'][2] / 2, b.get('period', w['hang']['period'])))
        elif 'wind' in w: o.append(('叶子和帆', w['pic'].split('/')[-1][:-4], X + w['size'][0] / 2, 1.8))
    for f in glob.glob('data/maps/touch_*.json'):
        d = json.loads(Path(f).read_text()); a = 块.get(d.get('block'))
        if a is None: continue
        for q in d.get('things', []):
            r = 规.get(q.get('kind'), {})
            if r.get('type') in ('bend', 'cloth', 'rope') and x < a[0] + q['x'] < x + 480 and y < a[1] + q.get('y', q.get('y1', 0)) < y + 270: o.append(('草和枯枝' if r['type'] == 'bend' else '绳子和串', q['kind'], a[0] + q['x'], (q['x'], )))
    沙 = max([s.get('沙尘', 0) for s in 书['处'] if s['框'][0] <= x + 240 < s['框'][0] + s['框'][2] and s['框'][1] <= y + 135 < s['框'][1] + s['框'][3]] + [0])
    if 沙: o.append(('贴地的沙', '', x + 240, 0))
    return o + [('草籽', '', x + 240, 0), ('她的大衣和牌子', '', x + 240, (x + 240 - max((b[0] for i, b in 块.items() if b[0] <= x + 240 and 'lan' not in i and 'qu' not in i and 'tu_' not in i)), ))]
def 线(类, x, p, 新, 早=0.):
    f = {'草和枯枝': 0, '绳子和串': 0, '她的大衣和牌子': 0, '布和吊着的': 1, '最前面的': 1, '叶子和帆': 1, '烟': 2, '贴地的沙': 3, '草籽': 3}[类]
    if 新: return np.array([风.草(a, x, 早) if f == 0 else 风.布(math.floor(a * 10 + 1e-6) / 10 - x / 95 + 50, p, 0, 早) if f == 1 else 风.烟歪(a, x, 早) / .3 if f == 2 else 风.阵(a, x, 早) for a in t])
    return np.array([旧草(a, p[0]) if f == 0 else 旧布(a - x / 95 + 50, p) if f == 1 else 0. for a in t])
def 峰(v, 门=.4):
    o = []
    for i in range(1, len(v) - 1):
        if v[i] > 门 and v[i] >= v[max(i - 25, 0):i + 26].max() and (not o or t[i] - o[-1] > 2.5): o.append(t[i])
    return o
def 说(v, 门=.25): 大 = np.abs(v) > 门; return f"往右 {100 * (v[大] > 0).mean():.0f}%" if 大.any() else '不动'
if __name__ == '__main__':
    出 = []; 总 = []
    for 名, x, y in 屏:
        L = 列(x, y); 出.append(f'\n【{名}】镜头 {x},{y}'); 类们 = dict.fromkeys(q[0] for q in L); 准 = 峰(线('草籽', x + 240, 0, True), .3)
        for 类 in 类们:
            Q = [q for q in L if q[0] == 类]; 名们 = '、'.join(dict.fromkeys(q[1] for q in Q if q[1])); r = []
            for 新 in (False, True):
                V = [线(类, q[2], q[3], 新) for q in Q]; P = [峰(v) for v in V]; 隔 = np.mean(np.concatenate([np.diff(p) for p in P if len(p) > 1] or [[0]])); 差 = [min(abs(a - (q[2] - x - 240) / 95 - b) for b in 准) for q, p in zip(Q, P) for a in p]
                r.append(f"{说(np.concatenate(V))}，{f'平均 {隔:.1f} 秒一阵，离这一阵风差 {np.mean(差):.1f} 秒' if 隔 else '一直一个快慢，没有阵' if 类 in ('烟', '贴地的沙', '草籽') else '没有阵'}"); 总.append((新, 类, np.mean(差) if 差 else None))
            if 类 in ('烟', '贴地的沙', '草籽'): r[0] = '往右，一直一个快慢，没有阵'
            早 = np.concatenate([线(类, q[2], q[3], True, 1.) for q in Q]); 昼 = np.concatenate([线(类, q[2], q[3], True, 0.) for q in Q]); 早句 = f"早上 {说(早)}，最大一下是白天的 {100 * np.abs(早).max() / np.abs(昼).max():.0f}%"
            出.append(f"  {类}{'（' + 名们[:60] + '）' if 名们 else ''} {len(Q)} 件\n      改前 {r[0]}\n      改后 {r[1]}\n      {早句}")
    文 = '\n'.join(出); print(文); Path('../云/art/sand_town/风/十屏.txt').write_text('一阵风 = 从左往右，每秒走 95 像素。早上每一阵只有平常的 45%，中午、下午、傍晚、起沙那段一样大。大的一阵平均 13 秒一回，中间夹一小阵。\n' + 文 + '\n')
