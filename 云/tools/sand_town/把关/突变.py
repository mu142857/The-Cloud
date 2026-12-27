"""背景突然变（sand-far）：沿着真走得到的路，镜头每挪 8 格画一张，只画天和远景（连坡后头、镇后头那几层），前后两张比，跳得比旁边大的抓出来。
作者骂过两回「为什么还有地方突然变化」。换了远景、换了房间的框、改了淡入的数，跑一遍。
  python3 -B 突变.py 走 出.json 时段 [镇|沟]      时段 = morning noon afternoon evening。镇 = 地面、桥洞、河床、暗渠；沟 = 凉沟里头
  python3 -B 突变.py 单 出.json                   从重到轻列出来
镜头照 area.gd 的 cam_at 和 lianggou.gd 的 cam()，房间、露几成照 rooms_at，天照 sky.gd，远景照 backdrop.gd。凉沟里头借 lianggou_look.py，只留远处那几层。
会自己动的（牛车、烟、鸟、布）不画，它们动不是突变。"""
import sys, json, math, types; from pathlib import Path; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); A = sys.argv[1:]; sys.argv = ['x']
import numpy as np, 打磨 as M, 连着走 as L; from PIL import Image
R = Path(A.pop()).resolve() if A and (Path(A[-1]) / 'data/maps/sand.json').exists() else M.R; M.R = L.R = R; import os; 出处 = os.getcwd(); os.chdir(R)      # 街影/风.py 从 云/planets 里读数
r0 = lambda v: math.copysign(math.floor(abs(v) + .5), v); 滑 = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))
def 折(l, x): return float(np.interp(x, [p[0] for p in l], [p[1] for p in l]))
def 过(l, x):
    p, q = l[:2] if x < l[0][0] else l[-2:] if x > l[-1][0] else next(z for z in zip(l, l[1:]) if x <= z[1][0]); return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])
_图 = {}
def 图(p):
    if p not in _图: _图[p] = np.array(Image.open(R / p.removeprefix('res://planets/')).convert('RGBA')).astype(np.float32)
    return _图[p]
def 房():
    """人在这间算哪一间：框、露几成镇上的背景、远景照哪一块的高低。和 area.gd 一样，没写 back 的是 1"""
    m = json.loads((R / 'data/maps/sand.json').read_text()); g = json.loads((R / 'data/maps/sand_lg.json').read_text()); at = {b['id']: b['at'] for b in m['blocks']}; o = []
    for v in [dict(v) for v in m['views']] + g['views']:
        v.update(g['view_patch'].get(v['name'], {}))
        if 'frame' in v: o.append(dict(名=v['name'], 框=v['rect'], back=v.get('back', 1), home=at[v.get('home', m['home'])], 深=v.get('home', m['home']) != m['home'], drop=v.get('drop', 0)))
    return o
class 镇:
    """一个时段的天和远景"""
    def __init__(s, 时段):
        t = R / 'tools/town_map.py'; old = sys.argv; sys.argv = ['town_map.py', '屏', '4000', '180', '_', '--newlook', '--时段', 时段]; m = types.ModuleType('镇图'); m.__file__ = str(t)
        try: exec(L.码(t), m.__dict__)
        finally: sys.argv = old
        s.m = m; s.光 = m.LIGHT; s.K = m.LIGHT['几成']; s.S = json.loads((R / 'data/sky.json').read_text()); s.F = m.J['far_new']; s.房 = 房(); s.后 = [w for w in m.J['wide'] if w.get('look') == 'new' and w['over'][0] in ('后二', '后一') and 'speed' in w]
        s.后.sort(key=lambda w: (w['over'][0] != '后二', w['over'][1])); g = json.loads((R / 'data/maps/sand_lg.json').read_text())['gou']; s.斜 = (g['way']['sun'], g['at'][0] + g['way']['ref'][0]); s.存 = {}
    def 低(s, x): l = s.光; a = l.get('日低', l['几成']); u = 滑((x - 4420) / 320); return a + (l.get('日低集', l['几成']) - a) * u
    def 在哪(s, cx, cy):
        """→ (远景的 x, y, 露几成, 深不深)"""
        px, py = cx + 240, cy + 135; q = []
        for r in s.房: b = r['框']; k = 滑(1 - max(b[0] - px, 0, px - b[0] - b[2]) / 240) * 滑(1 - max(b[1] - py, 0, py - b[1] - b[3]) / 90); k > 0 and q.append((r, k))
        if not q: return cx, cy, 1, False
        n = sum(k for _, k in q); r = max(q, key=lambda v: v[1])[0]; x, y = (cx - r['home'][0], cy - r['home'][1] - r['drop']) if r['深'] else (cx, cy); y += 0 if r['深'] else 折(s.S['走法']['地上']['抬'], x); e = s.F['reach']
        return min(max(x, e[0]), e[1]), min(max(y, e[2]), e[3]), sum(v['back'] * k for v, k in q) / n, r['深']
    def 贴(s, o, a, px, py, k=1.0, 名=None, 记=None):
        h, w = a.shape[:2]; px, py = int(px), int(py); x0, x1, y0, y1 = max(px, 0), min(px + w, 480), max(py, 0), min(py + h, 270)
        if x1 <= x0 or y1 <= y0 or k <= 0: return
        c = a[y0 - py:y1 - py, x0 - px:x1 - px]; f = c[..., 3:] / 255 * k; t = o[y0:y1, x0:x1]; t += (c[..., :3] - t) * f
        if 记 is not None and f.max() > 0: 记[名] = (px, py, round(k, 3), int((f > .5).sum()))
    def 染(s, 键, a, c):
        if 键 not in s.存: b = a.copy(); b[..., :3] = np.minimum(np.round(b[..., :3] * np.array(c, np.float32)), 255); s.存[键] = b
        return s.存[键]
    def 天(s, o, n, x, y, 深, lean, 记):
        S, q = s.S, s.S['图'][n]; W = S['走法']['暗渠地上' if 深 else '地上']; v = q['速']; low = s.低(x); K = s.K
        if 深 and '只在' in q or x < q.get('从', -9e9) or not 深 and x >= q.get('地上到', 9e9): return
        sink = min(折(W['傍晚沉'], x), 50 + r0((y - 181) * .06)) * 滑((low - .62) / .38) if '傍晚沉' in W else 0; down = gone = 0
        if '下移' in q: down = (q['下移'] + sink) * low
        elif n == '沙墙': down = 过(W['沙高'], x)
        elif n == '近沙': down = 过(W['近沙高'], x)
        elif n == '尘河':
            gone = 折(W['散'], x)
            if gone >= 1: return
        px, py = -r0((x - q['起']) * v[0]) + lean, r0(down) - q['上'] - r0((y - 181) * v[1])
        if py >= 270: return
        if n not in s.存:
            a = 图(q['图']).copy(); a[..., :3] = a[..., :3] * (1 - K) + 图(q['晚'])[..., :3] * K if K else a[..., :3]; a = np.round(a); a[..., :3] = np.where(图(q['图'])[..., 2:3] >= 237, a[..., :3], np.round(a[..., :3] * np.array(s.m.WASH, np.float32)))
            if q.get('翻'): a = a[:, ::-1].copy()
            s.存[n] = a
        a = s.存[n]; h, w = a.shape[:2]; x0, x1, y0, y1 = max(int(-px), 0), min(int(480 - px), w), max(int(-py), 0), min(int(270 - py), h)
        if x1 <= x0 or y1 <= y0: return
        a = a[y0:y1, x0:x1].copy()
        if gone > 0: a[图(q['另']['order'])[y0:y1, x0:x1, 0] <= gone * 225] = 0
        if n == '沙墙':
            def 叠(t, u, z, k):
                u, z = int(u) - x0, int(z) - y0; hh, ww = t.shape[:2]; b0, b1, a0, a1 = max(z, 0), min(z + hh, a.shape[0]), max(u, 0), min(u + ww, a.shape[1])
                if b1 > b0 and a1 > a0: g = t[b0 - z:b1 - z, a0 - u:a1 - u]; a[b0:b1, a0:a1, :3] = np.clip(a[b0:b1, a0:a1, :3] + g[..., :3] * (g[..., 3:] > 0) * k, 0, 255)
            seg = next(z for z in W['段'] if x < z['到']); sv = S['图']['天']['速']; dx, dy = seg['日'][0] - r0((x - seg['起']) * sv[0]), seg['日'][1] + r0((S['傍晚下移'] + sink) * low) - r0((y - 181) * sv[1]); bx, by = px - lean, py
            g = S['图']['高台']; dark = 折(W['影子'], x) * (1 + (S['沙影']['傍晚乘'] - 1) * K) if '影子' in W else 0
            if dark > 0: 叠(图(q['另']['shade']), -r0((x - g['起']) * g['速'][0]) - S['沙影']['左多'] - bx, -g['上'] - r0((y - 181) * g['速'][1]) - by, -dark)
            deep = dy - by - q['上'] - S['沙顶'][int(min(max(dx - bx, 0), len(S['沙顶']) - 1))]; lit = 1 + (np.array(S['光_傍晚乘']) - 1) * K; soft = 折(W['大光'], x) if '大光' in W else 0; B = (折(W['光三位'], x), 84 + r0(70 * low) - r0((y - 181) * .06)) if soft > 0 else (dx, dy)
            for i, e in enumerate(S['沙光']):
                k = soft if i == 2 else 0 if deep <= -30 else 折(S['沙光按深'][e['图']], deep); mx, my = B if i == 2 and k > 0 else (dx, dy)
                if i == 0: k = max(k, soft * K); mx, my = dx + (B[0] - dx) * soft * K, dy + (B[1] - dy) * soft * K
                if k > 0: 叠(图(q['另'][f'glow{i + 1}']), r0(mx - e['宽'] / 2) - bx, r0(my - e['高'] / 2) - by, k * lit)
        s.贴(o, a, max(px, 0) if px > 0 else 0, max(py, 0) if py > 0 else 0)
        if (a[..., 3] > 127).any(): 记[n] = (int(px), int(py), 1.0, int((a[..., 3] > 127).sum()))
    def 画(s, cx, cy, 后=True, 底=None):
        """→ (480×270 的图, {层: (x, y, 几成, 占多少格)})"""
        x, y, back, 深 = s.在哪(cx, cy); o = np.zeros((270, 480, 3), np.float32) + ((96, 70, 62) if 底 is None else 底); 记 = {}; w, 中 = s.斜; lean = 0 if 深 else r0(w['town'] * max(0, 1 - abs(cx - 中) / w['far']))
        if back > 0:
            u = o.copy() if back < 1 else o
            for l in s.F['layers']:
                n = l['name']
                if l.get('sky'): s.天(u, n, x, y, 深, lean, 记); continue
                if not l.get('from', -9e9) <= x < l.get('until', 9e9) or l.get('ground') and 深: continue
                k = 1 - 滑((x - l['fade_x'][0]) / (l['fade_x'][1] - l['fade_x'][0])) if 'fade_x' in l else 1
                if 'fade_y' in l: k *= 滑((l['fade_y'][0] - y) / (l['fade_y'][0] - l['fade_y'][1]))
                a = s.染(n, 图(l['pic']), s.m.far_tone(l)) if s.m.TINT else 图(l['pic']); s.贴(u, a, l['at'][0] - r0((x + 2060) * l['speed'][0]) + (lean if n in ('远山', '远山_东', '远山_集') else 0), l['at'][1] - r0((y - 181) * l['speed'][1]), k, n, 记)
            if back < 1: o += (u - o) * back
        记['露'] = (0, 0, round(back, 3), 129600)
        for w in s.后 if 后 else ():
            k = (滑((cy - w['fade_y'][0]) / (w['fade_y'][1] - w['fade_y'][0])) * (1 - 滑((cy - w['fade_y'][2]) / (w['fade_y'][3] - w['fade_y'][2])))) if 'fade_y' in w else 1
            if w.get('eve'): k *= s.光.get('晚图', s.K) if '/晚/坡_' in w['pic'] else s.K
            dx, dy = cx - w['ref'], cy - w.get('ref_y', 0); f = lambda d, v: d - math.floor(d * v + .5); X = w['at'][0] + f(dx, w['speed']) - cx; Y = w['at'][1] + (f(dy, w['speed_y']) if 'speed_y' in w else 0) - cy
            a = 图(w['pic']); a = a[:, :a.shape[1] // w['cells']] if 'cells' in w else a; a = s.染(w['pic'], a, s.m.far_tone(w) if 'dusk' in w else s.m.SUN['景']) if s.m.TINT else a; s.贴(o, a, X, Y, k, w['layer'] + '_' + Path(w['pic']).stem, 记)
        return o, 记
def 路们(哪):
    """每条真走得到的路，一格一格：站着走的、梯子、吊篮、滑绳、跳下去的（上下走.py 那张表）"""
    import fresh, 上下走 as U; V, P, G = M.book(); o = [('走', [tuple(q) for q in p]) for p in P]
    for b in fresh.blocks(True):
        for p in fresh.walk(b['id'], True)['paths']:
            if p['kind'] == 'ladder': o.append(('梯', [(x + b['at'][0], y + b['at'][1]) for x, y in p['points']]))
    o += [(名, 点) for 名, 点, *_ in U.处.values()]; return V, G, [(k, p) for k, p in o if (min(y for _, y in p) < -500 and max(x for x, _ in p) > 5440) == (哪 == '沟')]
def 走一条(V, G, p, 步=8):
    """→ 每挪够 8 格的 (脚, 镜头)"""
    o = []; 上 = None
    for (ax, ay), (bx, by) in zip(p, p[1:]):
        n = max(int(max(abs(bx - ax), abs(by - ay))), 1)
        for t in range(n + 1):
            x, y = ax + (bx - ax) * t / n, ay + (by - ay) * t / n; c = L.镜(V, G, x, y)
            if 上 is None or max(abs(c[0] - 上[0]), abs(c[1] - 上[1])) >= 步: o.append(((round(x), round(y)), c)); 上 = c
    return o
class 沟(镇):
    """凉沟里头：远崖、码头外头的天、半路那几层（lianggou_look.py 里 z 200 以下的），底下垫镇上的背景"""
    def __init__(s, 时段):
        super().__init__(时段); s.段 = 时段; t = R / 'tools/lianggou_look.py'; c = t.read_text(); a = '    for z in sorted(L):\n        for f in L[z]: f(im)\n'; assert c.count(a) == 1
        c = c.replace(a, '    im.paste(TOWN); SEEN.update({z: len(L[z]) for z in L})\n    for z in sorted(L):\n        for f in L[z] if z < 200 else (): f(im)\n'); s.码 = compile(c, str(t), 'exec'); s.开 = Image.open; s.有 = {}
        s.at = json.loads((R / 'data/maps/sand_lg.json').read_text())['gou']['at']
    def 图开(s, p, *a, **k):
        p = str(p)
        if p not in s.有: s.有[p] = s.开(p).convert('RGBA'); s.有[p].load()
        return s.有[p]
    def 快(s, m):
        """大图乘颜色很慢：乘得一样的（差不到百分之一）留着下一张接着用"""
        原 = m.load; r = m.DUSK['reach']; w = m.smooth(*r['west'], m.CX) * (1 - m.smooth(*r['down'], m.CY)) * (1 - m.smooth(*r['east'], m.CX)) if m.PART else 0; 头 = (round(w, 2), *(round(float(v), 2) for t in m.TONE.values() for v in t)); 存 = s.__dict__.setdefault('乘过', {})
        def load(p, k=0, cells=1):
            if p not in m._c:
                if (p, 头) in 存: m._c[p] = 存[p, 头]
                else:
                    原(p); 存[p, 头] = m._c[p]
                    if len(存) > 160: 存.pop(next(iter(存)))
            return 原(p, k, cells)
        m.load = load
    def 画(s, cx, cy, 后=True, 底=None):
        o, 记 = super().画(cx, cy, 后, (30, 20, 18)); t = R / 'tools/lianggou_look.py'; old = sys.argv; sys.argv = [str(t), '_', str(cx - s.at[0]), str(cy - s.at[1]), '--时段', s.段]; Image.open = s.图开
        try:
            m = types.ModuleType('沟图'); m.__file__ = str(t); exec(s.码, m.__dict__); m.TOWN = Image.fromarray(np.dstack([np.round(o), np.full((270, 480), 255)]).astype(np.uint8)); m.SEEN = {}; s.快(m); im = m.shot()
        finally: sys.argv = old; Image.open = s.开
        return np.array(im).astype(np.float32), 记
def 块(a, b):
    """糊成 16×9 大块再比，最大的那块差多少：远景平着挪糊了以后几乎不变，整片换色、冒出一大块才变得多"""
    f = lambda v: v.reshape(9, 30, 16, 30, 3).mean((1, 3)); return round(float(np.abs(f(a) - f(b)).max()), 1)
def 走(出, 时段, 哪):
    """→ 每一步：在哪条路、脚、镜头、挪了几格、画面平均差、哪层没了/冒出来/变淡/挪得不对"""
    z = (镇 if 哪 == '镇' else 沟)(时段); V, G, Q = 路们(哪); 速 = {l['name']: l['speed'] for l in z.F['layers']} | {w['layer'] + '_' + Path(w['pic']).stem: [w['speed'], w.get('speed_y', 1)] for w in z.后}; o = []; 过了 = {}; 存 = {}; Q.sort(key=lambda q: -len(q[1]))
    def 帧(c):
        c = tuple(c)
        if c not in 存:
            if len(存) > 40: 存.pop(next(iter(存)))
            存[c] = z.画(*c)
        return 存[c]
    for i, (名, p) in enumerate(Q):
        步 = 走一条(V, G, p); 上 = None
        for 脚, c in 步:
            if 上 is not None:
                k = tuple(sorted((v[0] // 6, v[1] // 6) for v in (上[1], c)))      # 几条路挨着走的只算一遍
                if k not in 过了:
                    (a, u), (b, v) = 帧(上[1]), 帧(c); d = np.abs(a - b).max(-1); dx, dy = c[0] - 上[1][0], c[1] - 上[1][1]; e = []
                    for n in set(u) | set(v):
                        if n not in u or n not in v: q = u.get(n) or v[n]; q[3] * q[2] > 400 and e.append([n, '冒出来' if n in v else '没了', q[2], q[3]]); continue
                        if abs(u[n][2] - v[n][2]) > .12: e.append([n, '变淡变浓', u[n][2], v[n][2]])
                        if n in 速 and n not in ('露',): ex, ey = u[n][0] - v[n][0] - dx * 速[n][0], u[n][1] - v[n][1] - dy * 速[n][1]; max(abs(ex), abs(ey)) > 2.6 and e.append([n, '挪得不对', round(ex, 1), round(ey, 1)])
                    过了[k] = [i, 名, 脚, 上[1], c, round(float(d.mean()), 2), int((d > 24).sum()), e, 块(a, b)]
                o.append(过了[k] + [i])
            上 = (脚, c)
        if i % 20 == 0: print(时段, 哪, i, len(Q), len(o), flush=True); Path(出).write_text(json.dumps(o, ensure_ascii=False))
    Path(出).write_text(json.dumps(o, ensure_ascii=False)); print('完', len(o))
def 单(f):
    """和前后十二步比（取八成五那个数），差得多的；相邻的并成一处，从重到轻"""
    o = json.loads(Path(f).read_text()); 处 = {}
    路 = {}
    for q in o: 路.setdefault(q[-1], []).append(q)
    for L_ in 路.values():
        m = [q[5] for q in L_]; 大 = [q[8] for q in L_]
        for j, q in enumerate(L_):
            近 = float(np.percentile(m[max(0, j - 12):j] + m[j + 1:j + 13] or [0], 85)); 多 = q[5] - 近; 重 = 多 if q[5] > 近 * 1.35 + .8 else 0      # 竖着走远处两步才挪一格，照中位数比会全是
            旁 = float(np.percentile(大[max(0, j - 12):j] + 大[j + 1:j + 13] or [0], 85)); 重 = max(重, q[8] - 旁 if q[8] > 旁 * 1.6 + 5 else 0)
            if 重 or q[7]:
                键 = (round(q[4][0] / 48), round(q[4][1] / 48)); w = 处.get(键)
                if w is None or 重 > w[0]: 处[键] = [round(重, 2), q, round(近, 2), round(旁, 1)]
    for 重, q, 近, 旁 in sorted(处.values(), key=lambda v: -v[0]): print(重, '| 差', q[5], '平常', 近, '大块', q[8], '平常', 旁, '变了', q[6], '格 | 脚', q[2], '镜头', q[3], '→', q[4], q[1], q[7])
if __name__ == '__main__' and A:
    A[1] = os.path.join(出处, A[1]); 走(A[1], A[2], A[3] if len(A) > 3 else '镇') if A[0] == '走' else 单(A[1])
