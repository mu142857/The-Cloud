"""照走路图把每一屏过一遍，数她走过去有几样东西会应（踩沉、碰晃、惊飞、水纹）。脚印和扬土到处都有，另算，不当一样。
  python3 -B 数.py            一屏一行，写到 数.json；一样都没有的，按走得多少排
一屏 = 沿着路 480 格一段（上下 270），只看她脚走得到的地方，不管画面里还有什么。走得多少 = 从头到尾_核.py 甲的那趟（三台清完、睡一觉、再走一天）经过几回，和她在那儿走了多长。
已经装进游戏的、审过等着装的（擦过去二、三，老藤）都算有。屋里不算。"""
import collections, glob, io, json, math, sys, contextlib; from pathlib import Path; sys.dont_write_bytecode = True
C = Path(__file__).resolve().parents[4]; S = C / 'cloud_steam'; sys.path.insert(0, str(C / '云/docs/砂岩星球/打通路')); sys.argv = ['x']
with contextlib.redirect_stdout(io.StringIO()):
    import 从头到尾_核 as 核, 路
AT = 核.AT; G = (5440, -3445); 读 = lambda p: json.loads(Path(p).read_text())
物 = []                                   # (名, 哪种, x0, y0, x1, y1)：身子（宽 18、高 40）碰着这个框就应
def 件表(p, dx, dy, 前=''):
    for t in 读(p)['things']:
        y = t['type']
        if 'in@' in t.get('layer', '') or t.get('house'): continue
        if y == 'deck': 物.append((前 + t['name'], '踩沉', t['x0'] + dx, t['y'] - 1 + dy, t['x1'] + dx, t['y'] + 1 + dy))
        elif y == 'bridge':
            for (a, b), (c, d) in zip(t['line'], t['line'][1:]): 物.append((前 + t['name'], '踩沉', a + dx, min(b, d) - 3 + dy, c + dx, max(b, d) + 3 + dy))
        elif y == 'shed': 物.append((前 + t['name'], '踩沉', t['x0'] + dx, t['y'] - 1 + dy, t['x1'] + dx, t['y'] + 1 + dy))
        elif y == 'bough': 物.append((前 + t['name'], '踩沉', t['x0'] + dx, t['y'] - 1 + dy, t['x1'] + dx, t['y'] + 1 + dy))
        elif y in ('lean', 'ropeladder'): 物.append((前 + t['name'], '梯子', t['x'] - 3 + dx, t['y0'] + dy, t['x'] + 3 + dx, t['y1'] + dy))
        else:
            for g in t['bits']:
                w, h = g['cell'][2:]
                if not g.get('most', 3): continue
                物.append((前 + t['name'], '碰晃', g['at'][0] + dx, g['at'][1] + dy, g['at'][0] + w + dx, g['at'][1] + h + dy + (30 if y == 'dangle' else 0)))      # 吊着的离头顶 30 格以内，走过也带得动一两格
for r in ('陶瓦镇', '集市', '暗渠', '擦过去'): p = S / f'art/newlook/踩上去会动/{r}/件.json'; c = 读(p)['corner']; 件表(p, -c[0], -c[1])
件表(S / 'art/newlook/lianggou/踩上去会动/件.json', *G)
新的 = ['擦过去四']                    # 这一轮补的八屏
for r in ['擦过去二', '擦过去三'] + 新的: p = C / f'云/art/sand_town/{r}/件.json'; c = 读(p)['corner']; 件表(p, -c[0], -c[1])
大 = {}                                   # 跨块大图：名字 → (x, y, 宽, 高)
def 图们(v):
    if isinstance(v, dict):
        if 'pic' in v and isinstance(v.get('at'), list) and len(v['at']) == 2 and v.get('look') != 'old': yield v
        for u in v.values(): yield from 图们(u)
    elif isinstance(v, list):
        for u in v: yield from 图们(u)
for f in ('sand_jing', 'sand_ji', 'sand_new', 'sand_qu_new'):
    for v in 图们(读(S / f'data/maps/{f}.json')): 大.setdefault(Path(v['pic']).stem, (*v['at'], *v.get('size', (30, 30))))
漏表 = collections.Counter()
for p in sorted((S / 'data/maps').glob('touch_*.json')) + sorted(q for q in (C / '云/art/sand_town/走着都会动/小动物').glob('touch_*.json') if not (S / 'data/maps' / q.name).exists()):
    if p.name == 'touch_suiwapo.json': continue                          # 有 _new 的那份
    q = 读(p); ox, oy = AT[q['block']]; 物件 = {k['id']: k['at'] for k in 路.fresh.walk(q['block'], True).get('props', []) if 'at' in k}
    for t in q['things']:
        k = t['kind']; c = q['pics'].get(t.get('pic', ''), {}).get('cells', [[0, 0, 10, 10]]); w, h = c[0][2:4]; 种 = '惊飞' if k in ('鸟', '小虫') else '踩沉' if '踩' in k or k in ('松瓦', '长凳') else '碰晃'; 名 = t.get('prop') or t.get('wide') or t.get('key') or k
        if 'x0' in t: 物.append((名, '踩沉', t['x0'] + ox, t.get('y', t.get('y0', 0)) - 3 + oy, t['x1'] + ox, t.get('y', t.get('y0', 0)) + 3 + oy)); continue
        if t.get('wide') in 大: x, y, w, h = 大[t['wide']]; 物.append((名, '踩沉', x, y - 2, x + w, y + h)); continue
        if t.get('prop') in 物件: x, y = 物件[t['prop']]; x += w / 2; y += h      # 小物件写的是左上角
        elif 'x' in t: x, y = t['x'], t['y']
        else: 漏表[k] += 1; continue
        近 = {'鸟': 44, '小虫': 30}.get(k, 0); 物.append((名, 种, x - w / 2 - 近 + ox, y - h + oy, x + w / 2 + 近 + ox, y + 2 + oy))
if 漏表: print('不知道在哪的', 漏表)
for f in ('sand_jing.json', 'sand_ji.json', 'sand_lg.json', 'sand_new.json', 'sand_qu_new.json'):
    d = 读(S / 'data/maps' / f)
    def 找(v):
        if isinstance(v, dict):
            if 'hang' in v and 'pic' in v and 'at' in v and v.get('look') != 'old': yield v
            for u in v.values(): yield from 找(u)
        elif isinstance(v, list):
            for u in v: yield from 找(u)
    for q in 找(d):
        if q.get('speed', 1) not in (1, [1, 1]) or not isinstance(q['hang'], dict) or 'bits' not in q['hang']: continue
        for b in q['hang']['bits']:
            if b['kind'] != '兜' and b['kind'] != '杠': 物.append((Path(q['pic']).stem, '碰晃', q['at'][0] + b['at'][0], q['at'][1] + b['at'][1], q['at'][0] + b['at'][0] + b['cell'][2], q['at'][1] + b['at'][1] + b['cell'][3]))
if 新的:
    渣 = 读(C / '云/art/sand_town/走着都会动/grit.json')
    for q in [q for q in 渣['spots'] if q['kind'] != '漏水']: x1 = q.get('x1', q['x0'] + len(q.get('tops', []))); ys = q.get('tops', [q.get('y', 0), q.get('foot', 0)]); 物.append((q['name'] + '掉渣', '掉渣', q['x0'], min(ys) - 4, x1, max(ys) + 4))
    for w in 读(S / 'data/wet.json')['水面']:
        if w['名'] == '暗渠': [物.append(('渠沿掉渣', '水纹', a[0], min(a[1], b[1]) - 14, b[0], max(a[1], b[1]))) for a, b in zip(w['线'], w['线'][1:])]
稻 = 读(C / '云/art/sand_town/主次再看/稻草人/件.json')[0]; 物.append(('新稻草人和帽子上的鸟', '惊飞', 1877, 稻['at'][1], 2021, 14))      # 等着装的
# 走的路：每条路切成 8 格一点
线 = {}
真 = {(b['id'] + '/' + p['a'], b['id'] + '/' + p['b']) for b in 路.M['blocks'] + 路.L['blocks'] for p in 路.fresh.walk(b['id'], True)['paths']} | {(g['a'], g['b']) for g in 路.M['bridges'] + 路.L['bridges'] if 'points' in g or g.get('kind') == 'walk'}      # 跳、落、跨区的不算：没有路，中间那段她不走
for a, b, P, half in 路.LINES: 线.update({(a, b): P} if (a, b) in 真 else {})
def 点们(a, b):
    P = 线.get((a, b)) or (线.get((b, a)) or [])[::-1]; o = []
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = max(int(max(abs(x1 - x0), abs(y1 - y0)) // 8), 1); o += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]
    return o
走 = collections.Counter(); here = 'sand_zhenxi/飞船'; have = set(); 不通 = []
for 地, 做, *_ in 核.甲 + 核.SECOND:
    if isinstance(地, dict): 地 = 地['afternoon']
    记 = _[-1] if _ else ''; to = 'sand_' + 地; r = 核.walk(here, to, have | set(sum([list(s) for s in ()], [])))
    if r is None: 全 = set(核.SHUT.values()) | {t for v in 核.E.values() for *_x, t in v if t}; r = 核.walk(here, to, 全); 不通.append(地)
    for (a, _a), (b, _b) in zip(r, r[1:]):
        for x, y in 点们(a, b): 走[round(x), round(y)] += 1
    have |= set(str(记).split()); here = to
# 走得到、那趟没走的也列上
全点 = {(round(x), round(y)) for (a, b) in 线 for x, y in 点们(a, b)}
def 屏(x, y):
    return (math.floor(x / 480), math.floor((y + 40) / 200))
桶 = collections.defaultdict(list)
for x, y in 全点 | set(走): 桶[屏(x, y)].append((x, y))
出 = []
for k, P in 桶.items():
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); 有 = {}
    for n, 种, a, b, c, d in 物:
        if a > x1 + 9 or c < x0 - 9 or b > y1 or d < y0 - 40 or n in 有: continue
        if any(a - 9 < x < c + 9 and ((b <= y <= d) if 种 == '踩沉' else (b < y and d > y - 40)) for x, y in P): 有[n] = 种
    块 = collections.Counter(min((i for i in AT if i.startswith('sand')), key=lambda i: math.hypot(max(AT[i][0] - x, 0), max(AT[i][1] - y, 0)) + (x - AT[i][0]) * .001 + (y - AT[i][1]) * .001) for x, y in P[::7]).most_common(1)[0][0]
    近 = min(((n, q) for n, q in 核.N.items()), key=lambda t: abs(t[1][0] - (x0 + x1) / 2) + abs(t[1][1] - (y0 + y1) / 2))[0]
    出.append(dict(屏=k, 近=近.replace('sand_', ''), 框=[x0, y0, x1, y1], 走=round(sum(走[p] for p in P if p in 走) * 8 / 480, 2), 有=有))
出.sort(key=lambda q: -q['走']); Path(__file__).with_name('数.json').write_text(json.dumps(出, ensure_ascii=False, indent=0))
if __name__ == '__main__':
    print('没走通', 不通); print(len(出), '屏；走到的', sum(q['走'] > 0 for q in 出), '；一样没有的', sum(not q['有'] for q in 出), '，其中走到的', sum(not q['有'] and q['走'] > 0 for q in 出), '；只有一样的', sum(len(q['有']) == 1 and q['走'] > 0 for q in 出)); print('--- 没有的')
    for q in 出:
        if not q['有'] and q['走'] > 0: print(q['走'], q['近'], q['框'])
    print('--- 只有一样的（梯子要爬才晃，不算；木板踩沉的时候也掉渣，算两样）')
    for q in 出:
        k = sum(2 if v == '踩沉' else 1 for v in q['有'].values() if v != '梯子')
        if q['有'] and k < 2 and q['走'] > .3: print(q['走'], q['近'], q['框'], q['有'])
