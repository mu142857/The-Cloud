"""数哪些屏站着不动也什么都不动：每一屏沿着她走的线，每 60 格站一次，站十秒，数画面里有几样自己在动。
  python3 -B 静.py [--前] [morning|noon|afternoon|evening]  一屏一行，写到 静.json；最静的排前头
算进去的：吊着的（风里最歪和最不歪差一格以上）、草、麻雀和小虫、站着走着的人（中午）、水、烟、火苗、画好会动的图、掉的水珠和光里的灰。
不算：她自己、她碰出来的、云影、天边的车和鸟（房子一挡就看不见）、屋里的人。全不动 = 站在那儿十秒，这些一样都没有。"""
import sys, json, math, collections; from pathlib import Path
段 = next((v for v in sys.argv if v in ('morning', 'noon', 'afternoon', 'evening')), 'noon'); 前 = '--前' in sys.argv      # 数.py 会改 sys.argv，先记下
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / '把关')); 留 = sys.argv; sys.argv = ['x']; import 打磨 as M; VP, _, GP = M.book(); sys.argv = 留
import 闹 as N; 数 = N.数; 风 = N.风; 读 = N.读; S = N.S; C = N.C; G = N.G; H = N.H; AT = 数.AT
动 = []                                      # (名, 类, x0, y0, x1, y1, 视差, 参照x)
def 加(名, 类, x, y, w, h, sp=1, ref=0): 动.append((名, 类, x, y, x + w, y + h, sp, ref))
for q in 数.图们(读(S / 'data/maps/sand_jing.json')):
    if 'sway' in q or 'wind' in q:
        if q.get('when') and 段 not in q['when'] or ('晚' in str(q.get('layer'))) != (段 == 'evening') and '晚' in str(q.get('layer')): continue
        n = Path(q['pic']).stem; 加(n, next((k for k in ('水', '波光', '烟', '灯火') if k in n), '水' if n.startswith('渠_') else '画好会动的'), *q['at'], *q['size'], q.get('speed', 1), q.get('ref', 0))
g = 读(S / 'data/maps/sand_lg.json')['gou']
for q in g['anim'] + [v for v in g['front'] if 'ms' in v]:
    if q.get('cells', 1) > 1 and isinstance(q.get('at'), list): sp = q.get('speed', 1); sp = sp[0] if isinstance(sp, list) else sp; 加(q['n'], '水' if any(k in q['n'] for k in '水瀑波泉滴') else '画好会动的', q['at'][0] + G[0], q['at'][1] + G[1], *q['size'], sp, G[0])
q = g['wheel']; print('水车', {k: v for k, v in q.items() if len(str(v)) < 60}); 加('水车', '画好会动的', q['at'][0] + G[0], q['at'][1] + G[1], *q.get('size', (80, 80)))
for w in 读(S / 'data/wet.json')['水面']:
    for a, b in zip(w['线'], w['线'][1:]): 加(w['名'], '水', min(a[0], b[0]), min(a[1], b[1]), abs(b[0] - a[0]), 10)
for q in 读(S / 'data/wet.json')['淋']: 加(q['名'], '水', min(q['列']), q['上'], max(q['列']) - min(q['列']), q['下'] - q['上'])
for q in 读(S / 'data/air.json')['烟']: 加(q['名'], '烟', q['在'][0] - 8, q['在'][1] - q['升'], 40, q['升'], .5 if q.get('远') else 1, q['在'][0] - 240) if not q.get('远') else None
for q in 读(S / 'data/air.json').get('灯', []): b = AT[q['块']]; 0 and 加('灯', '灯', q['在'][0] + b[0], q['在'][1] + b[1], 4, 4)      # 灯只有一圈光，不跳，不算
for s in 读(S / 'data/world.json')['planets']['sand']['residents']:
    if 段 in s['when'] and s['area'] in AT and not s.get('house') and not s.get('if'): b = AT[s['area']]; a, c = min(s['at'], s.get('from', s['at'])), max(s['at'], s.get('to', s['at'])); 加(s['name'], '人', a + b[0] - 9, s['y'] + b[1] - 40, c - a + 18, 40)
import io, contextlib
sys.path.insert(0, str(S / 'tools')); 留 = sys.argv; sys.argv = ['x']
with contextlib.redirect_stdout(io.StringIO()): import crowd_spots as K; 人 = K.people(段)
sys.argv = 留
ji = 读(S / 'data/maps/sand_ji.json'); o = AT[ji['block']]
for q in (人[0] if isinstance(人, tuple) else 人):
    if isinstance(q, dict) and q.get('line') and not q.get('home'): xs = [p[0] for p in q['line']]; ys = [p[1] for p in q['line']]; x = q.get('x', (q['x0'] + q['x1']) / 2); y = min(ys, key=lambda v: abs(v - q.get('y', ys[0]))); 加('路人%d' % q['who'], '人', x + o[0] - 9, y + o[1] - 40, 18, 40)
规 = 读(S / 'data/touch.json')
for p in sorted((S / 'data/maps').glob('touch_*.json')) + sorted((C / '云/art/sand_town/走着都会动/小动物').glob('touch_*.json')):
    if p.name == 'touch_suiwapo.json': continue
    q = 读(p); b = AT.get(q['block'], G)
    for t in q['things']:
        if 'x' not in t: continue
        k = t['kind']; r = 规.get(k, {})
        if k in ('鸟', '小虫'): 加(k, k, t['x'] + b[0] - 6, t['y'] + b[1] - 9, 12, 9)
        elif k in ('草', '高草') and r.get('wind'): 加(k, '草', t['x'] + b[0] - 5, t['y'] + b[1] - 14, 10, 14)
        elif k in ('布', '绳', '串', '吊筐') and r.get('wind'): 加(k, '吊着的', t['x'] + b[0] - 8, t.get('y', 0) + b[1] - 20, 16, 20)
for q in 读(C / '云/art/sand_town/走着都会动/grit.json')['spots']:
    if q['kind'] in ('飘', '漏水', '掉灰'): 加(q['name'], '灰和水珠', min(q['x0'], q['x1']), q['y'], abs(q['x1'] - q['x0']) + 1, min(q['foot'] - q['y'], 90))
for q in 读(C / '云/art/sand_town/漏沙/件.json'):
    if '动' in q['名']: 加(q['名'], '画好会动的', *q['at'], *q['size'])
规2 = 读(S / 'data/hang.json')['扎根的']; 扎 = []
for p, o in [(S / 'art/newlook/lianggou/踩上去会动/件.json', G)] + [(S / f'art/newlook/踩上去会动/{r}/件.json', None) for r in ('陶瓦镇', '集市', '暗渠', '擦过去')] + [(C / f'云/art/sand_town/{r}/件.json', None) for r in ('擦过去二', '擦过去三', '擦过去四', '擦过去五', '擦过去六')]:
    d = 读(p); o = o or (-d['corner'][0], -d['corner'][1])
    for t in d['things']:
        if t['type'] != 'rooted': continue
        for g in t['bits']: X, Y = g['at'][0] + o[0], g['at'][1] + o[1]; w, h = g['cell'][2:]; 扎.append(dict(名=t['name'], 块=[(X, Y, X + w, Y + h, 2.4, float(g.get('blow', 规2['most'])), 0, '草', 0, 0, 1, 0)]))
藤 = C / '云/art/sand_town/吊桥藤_第2版/前藤.json'; 藤 = 藤 if 藤.exists() else C / '云/art/sand_town/凉沟/前藤/前藤.json'; 藤 = 藤 if 藤.exists() else next(iter(sorted((C / '云/art/sand_town').rglob('前藤.json'))), None)
if 藤:
    d = 读(藤)
    for v in d['vines']: l = d['layers'][v['layer']]; sp = l['speed'][0]; 加('藤_' + v['name'], '吊着的', v['at'][0] + l['at'][0] + G[0], v['at'][1] + l['at'][1] + G[1], *v['cell'][2:], sp, G[0])
if 前:                          # 这一轮补之前的样子：后来加的鸟和虫、掉灰、藤和小布都不算
    后来 = {5178, 5241, 4575, 6704, 6633, 7738, 10506, 8107, 9132}; 动 = [q for q in 动 if not (q[1] in ('鸟', '小虫') and round(q[2] + 6) in 后来) and q[0] not in ('东崖二台的台沿', '东坡底下缺了的砖')]
    N.件[:] = [e for e in N.件 if e['名'] not in ('吊床台底下的藤', '崖上小窗晾的布')]
def 站(x, y, T0s=(0., 3.5, 7., 10.5)):
    """脚在 (x, y)，站十秒：{类: {名}}。吊着的四个时候进来，三个以上看得出动才算"""
    L, U = M.cam(VP, GP, x, y); 有 = collections.defaultdict(set)
    for n, k, a, b, c, d, sp, ref in 动:
        dx = (L - ref) - math.floor((L - ref) * sp + .5) if sp != 1 else 0
        if a + dx < L + 476 and c + dx > L + 4 and b < U + 266 and d > U + 4: 有[k].add(n)
    for e in N.件 + 扎:
        for k in e['块']:
            if k[0] > L + 476 or k[2] < L + 4 or k[1] > U + 266 or k[3] < U + 4: continue
            if (e['名'] in 有['吊着的']): break
            次 = 0
            for t0 in T0s: w = [round(N.风歪(k, t0 + i / 10)) for i in range(101)]; 次 += max(w) - min(w) >= 1
            if 次 >= 3: 有['吊着的'].add(e['名'])
    return {k: v for k, v in 有.items() if v}
if __name__ == '__main__':
    出 = []
    for q in 数.出:
        if q['走'] <= 0: continue
        点 = sorted(数.桶[tuple(q['屏'])]); 选 = []
        for p in sorted(点, key=lambda p: -数.走[p]):
            if all(abs(p[0] - r[0]) + abs(p[1] - r[1]) >= 60 for r in 选): 选.append(p)
        各 = [(p, 站(*p)) for p in 选]; 数目 = [sum(len(v) for v in d.values()) for _, d in 各]
        全 = collections.Counter(f'{k}:{n}' for _, d in 各 for k, v in d.items() for n in v)
        出.append(dict(近=q['近'], 框=q['框'], 走=round(q['走'], 2), 站=len(各), 全静=sum(n == 0 for n in 数目), 静的地方=[p for (p, _), n in zip(各, 数目) if n == 0], 最少=min(数目), 平均=round(sum(数目) / len(数目), 1), 有=dict(全.most_common(12))))
    出.sort(key=lambda q: (-q['全静'] / q['站'], q['平均'])); 前 or 段 != 'noon' or (H / '静.json').write_text(json.dumps(出, ensure_ascii=False, indent=0))
    print(len(出), '屏；站哪儿都全静的', sum(q['全静'] == q['站'] for q in 出), '；有一处全静的', sum(q['全静'] > 0 for q in 出), '；站着的地方', sum(q['站'] for q in 出), '其中全静', sum(q['全静'] for q in 出))
    for q in 出[:45]: print(q['近'], q['框'], '走', q['走'], f"全静 {q['全静']}/{q['站']} 平均 {q['平均']}", q['静的地方'][:4], ' '.join(f'{k}×{v}' for k, v in list(q['有'].items())[:5]))
