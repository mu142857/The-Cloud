"""远处会动的东西装进游戏以前先看：谷中、远镇、老窑、天边平顶山都换成 云/ 里最新的，轮值表照 远景层次/活气.json。只在内存里换，不动 云/planets。
  活气看.py 数 夹 [从 到]           每一屏远处哪些件露得出来，写 夹/露_从.json（只拍中午，走着的按路上三处各拍一次）
  活气看.py 查 夹                  照 露_*.json 和轮值表一秒十格地走完一整圈：每屏最多几样同时动、起步最近隔几秒
  活气看.py 动 夹 名 时段 脚x 脚y 从秒 到秒 [隔毫秒 200]     出 名_时段.gif 和第一格 png
  活气看.py 拍 夹 名 时段 脚x 脚y [第几秒 0] [跳] [旧]      拍一格真的；旧 = 游戏里现在的样子；跳 = 人离地 49 格、镜头跟着抬
会动的怎么贴：每一层先拍一张全黑、一张全白，算出那层的颜色到屏幕上变成什么，再把每一格的小图照样变了贴上去，早晚的颜色和前头挡着的都在里面。"""
import sys, json, copy; sys.dont_write_bytecode = True; from pathlib import Path; A = sys.argv[1:]; sys.argv = ['x']
import 横着走 as W, 上下走; import numpy as np; from PIL import Image; L, M = W.L, W.M; C = L.R; 云图 = W.H.parents[2] / 'art/sand_town'; 层夹 = 云图 / '远景层次'
_开, _读 = Image.open, Path.read_text; 活 = json.loads(_读(层夹 / '活气.json')); 谷 = json.loads(_读(层夹 / '谷中.json')); 改 = {'旧': False, '件': None, '布': None}; 存 = {}
def 新表():
    J = json.loads(_读(C / 'data/maps/sand_jing.json')); F = J['far_new']; i = next(k for k, l in enumerate(F['layers']) if l['name'] == '河谷')
    if not any(l['name'] == '谷中' for l in F['layers']): F['layers'].insert(i + 1, 谷['layer'])
    镇 = {q['pic'].split('/')[-1]: q['at'] for q in json.loads(_读(云图 / '前景/重画/新件/远镇.json'))['things']} if 镇表 else {}
    T = [q for q in F['things'] if Path(q['pic']).stem not in 活['去'] + [Path(k['pic']).stem for k in 活['加']] and not Path(q['pic']).stem.startswith(('羊_', '吊杆井'))] + 谷['things'] + 活['加']; 数 = {}
    for q in T:
        n = Path(q['pic']).stem; q['at'] = 镇.get(n + '.png', q['at']) if 'at' in q else None; q['at'] is None and q.pop('at'); k = 数[n] = 数.get(n, -1) + 1; q['号'] = f'{n}{k}' if k else n
        if n in 活['轮值']: q.update(活['轮值'][n][k])
    F['things'] = T; return J
镇表 = (云图 / '前景/重画/新件/远镇.json').exists()
def 钟(q, t):
    """第 t 秒：自己的钟走到几秒、露几成、是不是在动"""
    if 'when' not in q: return t, 1., True
    起, 长, 圈 = q['when']; u = (t - 起) % 圈; 圈数 = (t - 起) // 圈; 动 = u < 长; p = q.get('puff', 0); return 圈数 * 长 + min(u, 长), (max(0, min(1, u / p, (长 - u) / p)) if p else 1.), 动
def 在(q, t, F):
    """[x, y, 第几格, 翻, 露几成, 在后头]，层坐标，和 backdrop.gd 的 place 一样"""
    s, 露, _ = 钟(q, t); f = int((q.get('start', 0) + int(np.floor(s * 1000 / q['ms'] + 1e-6))) % q['cells']); 翻 = bool(q['flip'])
    if 'road' in q:
        长 = q['to'] - q['from']; x = (q['x'] - q['from'] + (1 if 翻 else -1) * q['speed'] * s) % 长; a = int(np.floor(q['from'] + x)); R = F['roads'][q['road']]
        return a + q['dx'], int(round(float(np.interp(a + q['mid'], *zip(*R))))) + q['foot'] - q['h'], f, 翻, 露 * min(1, max(0, min(x, 长 - x) / 40)), False
    if 'orbit' in q: o = q['orbit']; k = 2 * np.pi * (o['start'] + s / o['sec']); return int(np.floor(o['at'][0] + o['r'][0] * np.cos(k) + .5)) - q['w'] // 2, int(np.floor(o['at'][1] + o['r'][1] * np.sin(k) + .5)) - q['h'] // 2, f, np.sin(k) > 0, 露, np.sin(k) < 0
    return q['at'][0], q['at'][1], f, 翻, 露, False
def 读(self, *a, **k):
    if self.name != 'sand_jing.json' or 改['旧']: return _读(self, *a, **k)
    J = 新表(); F = J['far_new']
    if 改['件'] is not None: F['things'] = 改['件'](F)
    return json.dumps(J, ensure_ascii=False)
换 = {'art/jing/新/晚/坡_后二.png': 云图 / '傍晚走一遍/后二_晚.png', 'art/jing/远新/远镇.png': 云图 / '傍晚走一遍/远镇.png'}
def 开(p, *a, **k):
    s = str(p)
    if 改['旧'] or 'art/' not in s: return _开2(p, *a, **k)
    if s.endswith('远新/布.png'): return 改['布'].copy()
    if s.endswith('art/jing/新/坡/后二.png'): im = _开(层夹 / '后二.png').convert('RGBA'); return im.crop((0, 35, *im.size))
    for q, v in 换.items():
        if s.endswith(q): return _开(v)
    f = 层夹 / Path(s).name
    return _开(f if '/远新/' in s and f.exists() and Path(s).stem not in ('路东', '谷东') else p, *a, **k) if '/远新/' in s and f.exists() else _开2(p, *a, **k)
_开2 = Image.open; Image.open = 开; _读2 = Path.read_text
def 读全(self, *a, **k): return 读(self, *a, **k) if self.name == 'sand_jing.json' else _读2(self, *a, **k)
Path.read_text = 读全
_码, _改码 = L.码, {}
def 码(t):
    # town_map.py 给左边不是 0 的层（远镇、谷中、谷东）加件时把层的左边多加了一遍，件都画到屏幕外头去了；游戏里（backdrop.gd 的 _thing）是对的。改好以后这一段自己不起作用
    if t.name != 'town_map.py': return _码(t)
    if t not in _改码: _改码[t] = compile(_读(t).replace('things(im, f, l, y - l["at"][1], x, ', 'things(im, f, l, y - l["at"][1], x - l["at"][0], '), str(t), 'exec')
    return _改码[t]
L.码 = 码
def 屏(脚, 段, f, P, V, G, 跳=0):
    x, y = 脚; c = L.镜(V, G, x, y); c = [c[0], c[1] - 跳]; L.拍(dict(脚=[x, y - 跳], 镜头=c, 时段=段), str(f), P); return c, np.array(_开(f).convert('RGB')).astype(float)
def 层位(c, l, F):
    """这一层的 (0, 0) 在屏幕哪儿"""
    抬 = float(np.interp(c[0], *zip(*json.loads(_读(C / 'data/sky.json'))['走法']['地上'].get('抬', [[0, 0]])))); a, b, d, e = F['reach']; cx = min(max(c[0], a), b); cy = min(max(c[1] + 抬, d), e); r = lambda v: int(np.floor(abs(v) + .5) * (1 if v >= 0 else -1))
    return -round((cx - F['zero'][0]) * l['speed'][0]), -round((cy - F['zero'][1]) * l['speed'][1])
def 布件(层, 色, F, c):
    l = next(l for l in F['layers'] if l['name'] == 层); u, v = 层位(c, l, F); 改['布'] = Image.new('RGBA', (560, 350), (*色, 255)); return [dict(layer=层, pic='res://planets/art/jing/远新/布.png', w=560, h=350, cells=1, ms=100, start=0, flip=False, at=[-u - 40, -v - 40])]
点 = [(x, None) for x, _ in W.路] + [(1013, 10), (1697, 10), (2432, 104), (3930, 328), (5880, 274), (6132, 242), (7958, -88), (8528, 150), (9102, 54), (9532, 286), (10240, 304), (7840, 608), (8270, 608)]
if __name__ == '__main__':
    做, 夹, *A = A; 夹 = Path(夹).resolve(); 夹.mkdir(parents=True, exist_ok=True); V, P, G = M.book(); F = 新表()['far_new']; 号 = [q['号'] for q in F['things']]
    if 做 == '拍':
        名, 段, x, y, *A = A; t = float(A[0]) if A else 0
        def 定(F):
            for q in F['things']:
                a, b, f, 翻, 露, _ = 在(q, t, F); q['start'] = f; q['ms'] = 1e9
                if 'road' in q: q.pop('road'); q.update(at=[a, b], flip=翻)
                q['露'] = 露
            return [q for q in F['things'] if q['露'] > .5]
        改['旧'] = '旧' in A; 改['件'] = 定; 屏((int(x), int(y)), 段, 夹 / f'{名}_{段}.png', P, V, G, 49 if '跳' in A else 0)
    if 做 == '数':
        a, b = map(int, A[:2]) if A else (0, len(点)); o = {}
        for i, (x, y) in list(enumerate(点))[a:b]:
            if y is None:
                try: y = M.snap(P, x, W.路[i][1])
                except AssertionError: continue
            c = L.镜(V, G, x, y); 露 = {}
            for l in F['layers']:
                T = [q for q in F['things'] if q['layer'] == l['name']]
                if not T or 'until' in l and c[0] >= l['until'] or 'from' in l and c[0] < l['from']: continue
                u, v = 层位(c, l, F); 框 = lambda q: (*在(q, 0, F)[:2], q['w'], q['h'])
                def 范围(q):
                    if 'road' in q: R = F['roads'][q['road']]; g = [p[1] for p in R if q['from'] <= p[0] <= q['to']] or [R[0][1]]; return q['from'] + 40, min(g) - q['h'], q['to'] - 20, max(g)
                    if 'orbit' in q: o_ = q['orbit']; return o_['at'][0] - o_['r'][0], o_['at'][1] - o_['r'][1], o_['at'][0] + o_['r'][0], o_['at'][1] + o_['r'][1]
                    return q['at'][0], q['at'][1], q['at'][0] + q['w'], q['at'][1] + q['h']
                T = [(q, r) for q in T for r in [tuple(int(n) for n in 范围(q))] if r[2] + u > 0 and r[0] + u < 480 and r[3] + v > 0 and r[1] + v < 270]
                if not T: continue
                改['件'] = lambda F_, 层=l['name']: 布件(层, (255, 0, 255), F_, c); _, p = 屏((x, y), 'noon', 夹 / f'数_{a}.png', P, V, G); 见 = (p == (255, 0, 255)).all(-1)
                for q, r in T:
                    m = np.zeros((270, 480), bool)
                    if 'at' in q:      # 只算真有颜色的格子（所有帧叠起来）
                        s = np.array(开(f"{C}/{q['pic'].removeprefix('res://planets/')}").convert('RGBA'))[..., 3] > 60; s = s[:q['h']].reshape(q['h'], q['cells'], q['w']).any(1); yy, xx = np.nonzero(s); xx = xx + r[0] + u; yy = yy + r[1] + v; k = (xx >= 0) & (xx < 480) & (yy >= 0) & (yy < 270); m[yy[k], xx[k]] = True
                    else: m[max(0, r[1] + v):max(0, r[3] + v), max(0, r[0] + u):max(0, r[2] + u)] = True
                    n = int((m & 见).sum()); n > 3 and 露.__setitem__(q['号'], n)
            o[i] = dict(脚=[x, y], 露=露); print(i, x, y, 露, flush=True)
        (夹 / f'露_{a}.json').write_text(json.dumps(o, ensure_ascii=False))
    if 做 == '查':
        表 = {}; [表.update(json.loads(_读(f))) for f in 夹.glob('露_*.json')]; Q = {q['号']: q for q in F['things']}; 族 = lambda n: '鸟群' if n.startswith('远鸟') else '风筝' if n.startswith('风筝') else '牛车_沙随车' if n == '牛车_沙' else n
        族 = lambda n, 旧=族: '牛车一' if n == '牛车_沙' else '牛车三' if n == '牛车_沙1' else 旧(n); 总 = 0
        for i, r in sorted(表.items(), key=lambda z: int(z[0])):
            件 = {族(n): Q[n] for n in r['露']}
            if not 件: continue
            圈 = 1
            for q in 件.values(): 圈 = np.lcm(圈, int(q['when'][2])) if 'when' in q else 圈
            t = np.arange(0, 圈, .1); 动 = np.array([[钟(q, v)[2] for v in t] for q in 件.values()]); 起 = sorted((q['when'][0] + k * q['when'][2], n) for n, q in 件.items() if 'when' in q for k in range(圈 // int(q['when'][2]))); 隔 = min([b[0] - a[0] for a, b in zip(起, 起[1:])] + [起[0][0] + 圈 - 起[-1][0]]) if len(起) > 1 else 99; 最多 = int(动.sum(0).max()); 总 = max(总, 最多)
            print(i, r['脚'], '最多同时', 最多, '静着的时候', f'{(动.sum(0) == 0).mean():.0%}', '起步最近隔', round(隔, 2), '秒', *件)
        print('全程最多', 总)
    if 做 == '动':
        名, 段, x, y, 从, 到, *A = A; 隔 = int(A[0]) if A else 200; 脚 = (int(x), int(y)); 从, 到 = float(从), float(到); f = 夹 / f'_{名}_{段}.png'; 改['件'] = lambda F_: []; c, 底 = 屏(脚, 段, f, P, V, G); 层 = {}
        for l in F['layers']:
            if 'until' in l and c[0] >= l['until'] or 'from' in l and c[0] < l['from'] or not any(q['layer'] == l['name'] for q in F['things']): continue
            改['件'] = lambda F_, 层名=l['name']: 布件(层名, (0, 0, 0), F_, c); 黑 = 屏(脚, 段, f, P, V, G)[1]; 改['件'] = lambda F_, 层名=l['name']: 布件(层名, (255, 255, 255), F_, c); 白 = 屏(脚, 段, f, P, V, G)[1]; 层[l['name']] = (黑, (白 - 黑) / 255, 层位(c, l, F))
        图 = {q['号']: np.array(开(f"{C}/{q['pic'].removeprefix('res://planets/')}").convert('RGBA')) for q in F['things'] if q['layer'] in 层}; 帧 = []; 全 = []
        for t in np.arange(从, 到, 隔 / 1000):
            o = 底.copy(); 动着 = []
            for q in F['things']:
                if q['layer'] not in 层: continue
                a, b, g, 翻, 露, 后 = 在(q, t, F); 黑, 乘, (u, v) = 层[q['layer']]; s = 图[q['号']][:, g * q['w']:(g + 1) * q['w']]; s = s[:, ::-1] if 翻 else s
                if 露 <= 0 or 后: continue
                yy, xx = np.nonzero(s[..., 3] > 0); X, Y = xx + a + u, yy + b + v; k = (X >= 0) & (X < 480) & (Y >= 0) & (Y < 270); yy, xx, X, Y = yy[k], xx[k], X[k], Y[k]; 透 = (乘[Y, X].max(-1) > .05)[:, None] * 露 * s[yy, xx, 3:4] / 255
                o[Y, X] = o[Y, X] * (1 - 透) + (黑[Y, X] + 乘[Y, X] * s[yy, xx, :3]) * 透
            帧.append(Image.fromarray(np.round(o).clip(0, 255).astype(np.uint8)))
        大 = [g.resize((960, 540), 0) for g in 帧]; 盘 = 大[0].quantize(255, method=Image.Quantize.MEDIANCUT, dither=0); 大 = [g.quantize(palette=盘, dither=0) for g in 大]; 大[0].save(夹 / f'{名}_{段}.gif', save_all=True, append_images=大[1:], duration=隔, loop=0, optimize=False); 帧[0].save(夹 / f'{名}_{段}_第一格.png'); f.unlink(); print(len(帧), '格', c)
