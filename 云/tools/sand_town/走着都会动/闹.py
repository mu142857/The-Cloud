"""数同一秒里有几样在动：有人走的每一屏，她按走的快慢（150）从这头走到那头，镜头跟着她（480×270），每一秒数画面里在动的有几样。
  python3 -B 闹.py            一屏一行，写到 闹.json；超过三样的列出来
动 = 这一秒里最歪和最不歪差一格以上；明显 = 差两格以上。风吹的、她碰的、她踩的都算；草算一样；烟、水、人、光不算（一直都在，另有人管）。
轻重 = 副本里的表（重.json）；没有就照现在工程里的数。"""
import os, sys, math, json, collections; from pathlib import Path; sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; C = H.parents[3]; S = C / 'cloud_steam'; sys.path[:0] = [str(H), str(H.parent / '街影')]
os.chdir(S); 旧 = '--旧' in sys.argv; import 风, 数
读 = 数.读; G = 数.G; 重 = 读(H / '重.json') if (H / '重.json').exists() and not 旧 else {}
W = 480; TALL = 270; V = 150
原名 = None                                # 数「现在」的时候记下：这一屏看得见哪几样吊着的
件 = []                                   # dict(名, 组, 块=[(x0,y0,x1,y1,期,最多,晚,种,碰最多,阻)], 风=bool)
def 轻(kind): return kind in ('布', '草')
def 查重(名, i, b, 默):
    q = {**重.get(名, {}).get('全', {}), **重.get(名, {}).get(str(i), {})}; d = {**默, **{k: v for k, v in q.items() if k in ('期', '碰', '阻')}}
    if '期' in q: d['比'] = 1; d['碰期'] = q['期']; d['期'] = 默['期']
    d['风'] = 默.get('风', 0) * q.get('风', 1); d['晚'] = 默.get('晚', 0) + q.get('晚', 0); d['期'] = q.get('风期', d['期']); return d
def 加吊(p, dx, dy):
    for t in 读(p)['things']:
        if t['type'] != 'dangle' or 'in@' in t.get('layer', '') or t.get('house'): continue
        k = []; 露天 = not t.get('house')
        for i, g in enumerate(t['bits']):
            if not g.get('most') or 'period' not in g: continue
            X, Y = g['at'][0] + dx, g['at'][1] + dy; w, h = g['cell'][2:]; 软 = g['kind'] != '摆'
            d = 查重(t['name'], i, g, dict(期=g['period'], 碰=g['most'], 阻=.2 if 软 else .11, 风=g.get('blow', g['most']) if 露天 else 0, 晚=g.get('late', 0))); k.append((X, Y, X + w, Y + h, d['期'], d['风'], d['晚'], g['kind'], d['碰'], d['阻'], 1, 0, d.get('碰期', d['期']), 30))
        if k: 件.append(dict(名=t['name'], 块=k))
for r in ('陶瓦镇', '集市', '暗渠', '擦过去'): p = S / f'art/newlook/踩上去会动/{r}/件.json'; c = 读(p)['corner']; 加吊(p, -c[0], -c[1])
加吊(S / 'art/newlook/lianggou/踩上去会动/件.json', *G)
for r in ('擦过去二', '擦过去三', '擦过去四', '擦过去五', '擦过去六'): p = C / f'云/art/sand_town/{r}/件.json'; c = 读(p)['corner']; 加吊(p, -c[0], -c[1])
看 = set()
for f in ('sand_jing', 'sand_ji', 'sand_lg', 'sand_new', 'sand_qu_new'):
    for q in 数.图们(读(S / f'data/maps/{f}.json')):
        if not isinstance(q.get('hang'), dict) or 'bits' not in q['hang'] or (n := Path(q['pic']).stem) in 看 or '点着' in n or n.startswith('收摊') or n.startswith('不出摊'): continue      # 收了摊的和出摊的不会一起在
        sp = q.get('speed', 1); sp = sp[0] if isinstance(sp, list) else sp; 看.add(n); k = []
        dx, dy = G if f == 'sand_lg' else (0, 0)
        for i, b in enumerate(q['hang']['bits']):
            if b['kind'] == '杠': continue
            X, Y = q['at'][0] + b['at'][0] + dx, q['at'][1] + b['at'][1] + dy; w, h = b['cell'][2:]; P = b.get('period', q['hang']['period']); 软 = 轻(b['kind'])
            碰 = 0 if sp != 1 or b['kind'] == '兜' else min(max(b['long'] * (.14 if 软 else .09), 1.5), 7 if 软 else 5)
            d = 查重(n, i, b, dict(期=P, 风=b['most'], 碰=碰, 阻=.2 if 软 else .11, 比=.55 if 软 else .7, 晚=b['late'])); k.append((X, Y, X + w, Y + h, d['期'], d['风'], d['晚'], b['kind'], 0 if not 碰 else d['碰'], d['阻'], d['比'], b.get('gust', 0), d.get('碰期', d['期'])))
        if k: 件.append(dict(名=n, 块=k, 前=sp > 1))
def 会让(n): return bool(重.get(n, {}).get('全', {}).get('让'))
def 风歪(k, 秒): return k[5] * 风.布(math.floor(秒 * 10) / 10 - (k[0] + k[2]) / 2 / 95 + 50 - k[6], k[4], k[11]) if len(k) > 11 and k[5] else 0.
def 一屏(q, 起=0.):
    x0, y0, x1, y1 = q['框']; 路 = max(x1 - x0, y1 - y0); n = max(int(路 / V), 1); 每秒 = []
    桶 = 数.桶[tuple(q['屏'])]; 层 = collections.Counter()
    for x, y in 桶: 层[y // 24] += 数.走[x, y]
    横 = {}
    for x, y in 桶:
        if x1 - x0 >= y1 - y0 and (x // 8 not in 横 or 层[y // 24] > 层[横[x // 8][1] // 24]): 横[x // 8] = (x, y)
    点 = sorted(横.values()) if x1 - x0 >= y1 - y0 else sorted(数.桶[tuple(q['屏'])], key=lambda p: p[1]); 碰过 = {}; 让 = 1.; 都 = set()
    for s in range(n + 2):                                                    # 走到头再站两秒
        动 = {}; T = 起 + s
        a = 点[min(int(s / n * (len(点) - 1)), len(点) - 1)] if s <= n else 点[-1]; b = 点[min(int((s + 1) / n * (len(点) - 1)), len(点) - 1)] if s < n else 点[-1]
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; L, R, U, D = cx - W / 2, cx + W / 2, cy - 190, cy + 80
        for e in 件:
            for j, k in enumerate(e['块']):
                if k[2] < L or k[0] > R or k[3] < U or k[1] > D: continue
                if 原名 is not None: 原名.add(e['名'])
                w = [风歪(k, T + i / 10) * (让 if 会让(e['名']) and e['名'] not in {n for n, _ in 碰过} else 1) for i in range(11)]; 幅 = max(map(round, w)) - min(map(round, w)); 因 = '风'
                if s < n and k[8] and k[0] - 9 < max(a[0], b[0]) and k[2] + 9 > min(a[0], b[0]) and k[1] < max(a[1], b[1]) and k[3] + (k[13] if len(k) > 13 else 0) > min(a[1], b[1]) - 62: 碰过.setdefault((e['名'], j), T)
                if (e['名'], j) in 碰过:
                    t = T - 碰过[e['名'], j]; om = math.tau / (k[12] * k[10] if len(k) > 10 else k[4]); A = k[8] * math.exp(-k[9] * om * t) * 2
                    if A > 幅 and A >= 1.5: 幅, 因 = A, '碰'
                if 幅 >= 1 and 幅 > 动.get(名 := '绳桥的布' if e['名'].startswith('绳桥') else '晾面' if e['名'].startswith('晾面') else e['名'], (0,))[0]: 动[名] = (round(幅, 1), 因)
        for m, 种, *r in 数.物:
            if 种 == '碰晃' and not m.startswith(('草', '高草')) or 种 == '梯子' or s >= n: continue
            近 = min(a[0], b[0]) - 9 < r[2] and max(a[0], b[0]) + 9 > r[0] and r[1] <= max(a[1], b[1]) + 1 and r[3] >= min(a[1], b[1]) - 40
            if 近: 动['草' if m.startswith(('草', '高草')) else '脚下' if 种 == '踩沉' else m] = (2 if m.startswith(('草', '高草')) else 1, '踩' if 种 == '踩沉' else 种)
        每秒.append(动); 让 = .35 if 重 and any(v[1] == '碰' and v[0] >= 2 and 会让(n) for n, v in 动.items()) else 1.
    return 每秒
if __name__ == '__main__':
    出 = []
    for q in 数.出:
        if q['走'] <= 0: continue
        原名 = set(); 最 = []                                                                # 风一阵 6.5 秒，挑四个时候进来，都数一遍
        for 起 in (3., 6., 9.5, 13.): 最 += 一屏(q, 起)
        多 = max(最, key=lambda d: (len(d), sum(v[0] for v in d.values()))); 出.append(dict(近=q['近'], 框=q['框'], 走=q['走'], 最多=len(多), 明显=max(sum(v[0] >= 2 for v in d.values()) for d in 最), 超三=round(sum(len(d) > 3 for d in 最) / len(最), 2), 静=round(sum(len(d) <= 1 for d in 最) / len(最), 2), 哪几样=多, 看得见=sorted(原名)))
    出.sort(key=lambda q: (-q['超三'], -q['最多'])); (H / ('闹_旧.json' if 旧 or not 重 else '闹.json')).write_text(json.dumps(出, ensure_ascii=False, indent=0))
    print(len(出), '屏；有哪一秒超过三样的', sum(q['最多'] > 3 for q in 出), '；一半以上的时候都超的', sum(q['超三'] >= .5 for q in 出), '；大半时候安静的（不过一样）', sum(q['静'] >= .5 for q in 出))
    for q in 出[:40]: print(q['近'], q['框'], '最多', q['最多'], '明显', q['明显'], '超三', q['超三'], '静', q['静'], ' '.join(f"{n}{v[0]}{v[1][0]}" for n, v in sorted(q['哪几样'].items(), key=lambda t: -t[1][0])[:9]))
