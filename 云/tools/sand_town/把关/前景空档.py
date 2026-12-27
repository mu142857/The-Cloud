"""走到底，前景连着空多长。沿 打磨.py 的每一条路，每 24 格算一次屏上看得见多少前景（按图的真像素，淡入淡出、视差、贴边都照 stream.gd / lianggou.gd）。只读，不改东西。
在 云/planets 下：python3 -B ../tools/sand_town/把关/前景空档.py [挪位置.json] [全]
挪位置.json：{"挪": {件名: [右, 下]}, "拿掉": [件名], "加新": [整条，加 "图" = 图在哪]}。屏上露出不到 1500 格（一屏的百分之一多点）算没有。「全」= 每条路每一屏都写有什么。"""
import sys, json; from pathlib import Path; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); A = sys.argv[1:]; sys.argv = ['x']
import numpy as np; from PIL import Image; import 打磨 as M, 连着走 as L
步, 少, 长 = 24, 1500, 720; 改 = json.load(open(next((a for a in A if a.endswith('.json')), '/dev/null'))) if any(a.endswith('.json') for a in A) else {}
g = lambda v: v * v * (3 - 2 * v); u = lambda c, a, b: min(1, max(0, (c - a) / (b - a) if b != a else float(c >= a)))
def 积(p, w, h, cells=1): a = np.array(Image.open(p).convert('RGBA'))[:h, :w, 3] > 60; return np.pad(a.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
def 数(S, x, y):      # 这张图摆在屏上 (x,y)，露出几格
    h, w = S.shape[0] - 1, S.shape[1] - 1; a, b, c, d = (int(min(max(v, 0), m)) for v, m in ((-x, w), (480 - x, w), (-y, h), (270 - y, h))); return int(S[d, b] - S[c, b] - S[d, a] + S[c, a])
件 = []
for w in json.load(open('data/maps/sand_jing.json'))['wide'] + 改.get('加新', []):
    n = w['pic'].split('/')[-1][:-4]
    if w['over'][0] != '最前' or w.get('look') == 'old' or w.get('eve') or '/晚/' in w['pic'] or n in 改.get('拿掉', []): continue
    dx, dy = 改.get('挪', {}).get(n, (0, 0)); p = w.get('图') or w['pic'].replace('res://planets/', '')
    if w.get('hang'):
        sys.path.insert(0, 'tools'); import swing; im = swing.pose(Image.open(p), w['size'], w['hang'], clock=0, x=w['at'][0]); S = np.pad((np.array(im.convert('RGBA'))[..., 3] > 60).astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    else: S = 积(p, *w['size'])
    件.append((n, S, {**w, 'at': [w['at'][0] + dx, w['at'][1] + dy]}))
沟 = json.load(open('data/maps/sand_lg.json'))['gou']; 沟件 = [(q['n'] if 'n' in q else q['pic'].split('/')[-1][:-4], 积(q['pic'].replace('res://planets/', ''), *q['size']), q) for q in 沟['front'] if q['speed'][0] > 1]
藤夹 = 改.get('沟藤', 'art/newlook/lianggou/踩上去会动'); 沟件 = [q for q in 沟件 if q[0] not in 改.get('拿掉', [])]; 藤 = json.load(open(藤夹 + '/前藤.json')); z = np.array(Image.open(藤夹 + '/前藤.png').convert('RGBA'))[..., 3] > 60
for v in 藤['vines']:
    l = 藤['layers'][v['layer']]; x, y, w, h = v['cell']
    if l['speed'][0] > 1: 沟件.append(('藤_' + v['name'], np.pad(z[y:y + h, x:x + w].astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0))), dict(at=[l['at'][0] + v['at'][0], l['at'][1] + v['at'][1]], speed=l['speed'], ref=1000, edge=[952, 1000])))
def 看(cx, cy):
    o = {}
    if cy < -500 and cx + 480 > 5440 or cy < -2000:
        X, Y = cx - 5440, cy + 3445
        for n, S, q in 沟件:
            if 'edge' in q and X < sum(q['edge']) / 2: continue
            c = 数(S, q['at'][0] - int(np.floor((X - q.get('ref', 1000)) * q['speed'][0] + .5)), q['at'][1] - Y)
            if c: o[n] = c
        return o
    for n, S, w in 件:
        f = w.get('fade_y')
        k = g(u(cy, *f[:2])) * (1 - g(u(cy, *f[2:]))) if f else 1
        if k <= 0: continue
        d = cx - w['ref']; x = w['at'][0] + d - int(d * w['speed']) - cx; y = w['at'][1]; h = w['size'][1]; a = w.get('flat', [0, 0])
        if a[0]: y = min(y, cy)
        if a[1]: y = max(y, cy + 270 - h)
        if w.get('leave'): y += (1 - k) * w['leave'] * max(y + h - cy if w['leave'] < 0 else cy + 270 - y, 0)
        elif k < .4: continue
        c = 数(S, int(x), int(y - cy))
        if c: o[n] = c
    return o
def 走(V, P, G, a, 层, p, 总, 空总):
    路 = []
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        m = max(int(np.hypot(x1 - x0, y1 - y0) // 步), 1); 路 += [(x0 + (x1 - x0) * t / m, y0 + (y1 - y0) * t / m) for t in range(m)]
    路 = 路 or p; 行 = []
    for x, y_ in 路:
        try: py = M.snap(P, x, y_)
        except AssertionError: 行.append(None); continue      # 站点之间这一截没有地，断开
        cx, cy = L.镜(V, G, x, py); o = 看(cx, cy); 行.append((round(x), round(py), sum(o.values()) if max(o.values(), default=0) >= 少 else 0, max(o, key=o.get) if o else ''))
    有 = np.array([r is None or r[2] > 0 for r in 行]); 总 += sum(r is not None for r in 行); 空总 += (~有).sum(); i = 0; print(f'{a}_{层}  长 {sum(r is not None for r in 行) * 步}  有前景的占 {1 - (~有).sum() / max(sum(r is not None for r in 行), 1):.0%}')
    while i < len(行):
        j = i
        while j < len(行) and not 有[j]: j += 1
        if (j - i) * 步 >= (长 if '全' not in A else 240): print(f'   空 {(j - i) * 步:5d} 格（{(j - i) * 步 / 480:.1f} 屏） 从 {行[i][:2]} 到 {行[j - 1][:2]}')
        i = max(j, i + 1)
    return 总, 空总
if __name__ == '__main__':
    V, P, G = M.book(); 总 = 空总 = 0
    for a, 层, xs, y in M.站:
        p = [q if isinstance(q, tuple) else (q, y) for q in xs]
        if a == '沟' and 层 in ('沟口', '半腰', '石头缝和干瀑布'): 分 = sorted({round(q[1] / 170) for q in p}); 段 = [(f'{层}_高{b * 170}', sorted(q for q in p if round(q[1] / 170) == b)) for b in 分]
        else: 段 = [(层, p)]
        for 层, p in 段: 总, 空总 = 走(V, P, G, a, 层, p, 总, 空总)
    print('合计', 总 * 步, '格，空的', 空总 * 步)
