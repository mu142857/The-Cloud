"""擦过去的，看样子和查数。python3 -B 看.py 场 出哪儿 [--傍晚]；场 = 葱 菜台上 菜台中 菜台下 晾衣 桥边 高粱西 高粱东 井边 旗 坑 花布 枯井一 枯井二 枯井三 窑拱 暗井（第三批，加 --落地 = 她在当中跳一下）；第二批 = 大叶子 老根 码头 香蒲 姐妹灯 姥姥灯 闸门 缸顶 地道 粮窖
后头是真的那一屏（大图换成抠过的），零件照 tools/hang_sim.py 动（和 scripts/hang.gd 同一套数），主角是 hero_body.gd 的那份。
走过去 → 等 → 跑回来 → 等 → 跑到当中变成罐子。出 <场>.gif，再念每样东西走和跑各荡多少格、多久停、变成东西以后多久停。"""
import sys, os, json, math, subprocess, tempfile; sys.dont_write_bytecode = True
from pathlib import Path
H = Path(__file__).resolve(); C = H.parents[4]; R = C / '云/planets'; O = C / '云/art/sand_town/擦过去'; sys.path[:0] = [str(R / 'tools'), str(H.parents[1] / '门/主角推算')]
A = sys.argv[1:]; 出 = Path(A[1]).resolve(); os.chdir(R)
import numpy as np; from PIL import Image; import fresh, emu as E, hang_sim as S; from gd2py import V2, L as GL
AX, AY = 5440, -3445; f = 1 / 60; rd = lambda v: math.floor(v + .5); 几成 = float(A[A.index('--晚') + 1]) if '--晚' in A else 1.; 晚 = '--傍晚' in A or '--晚' in A      # --晚 .5 = 天正在变黑，变到一半
场 = {'葱': (AX + 2285, AX + 2490, AY + 930), '菜台上': (AX + 1215, AX + 1390, AY + 930), '菜台中': (AX + 1110, AX + 1290, AY + 1082), '菜台下': (AX + 1230, AX + 1440, AY + 1240), '晾衣': (AX + 1970, AX + 2150, AY + 1790), '桥边': (AX + 1680, AX + 1810, AY + 1692),
      '高粱西': (670, 790, -1530), '高粱东': (1200, 1290, -1530), '井边': (3600, 3700, -1560), '钩子': (4030, 4130, -1560), '旗': (-1225, -1005, 400), '坑': (-190, -90, 548)}
场二 = {'大叶子': (AX + 1530, AX + 1690, AY + 2246), '老根': (AX + 2080, AX + 2150, AY + 2240), '码头': (AX + 2390, AX + 2460, AY + 2240), '香蒲': (AX + 1260, AX + 1330, AY + 2236), '姐妹灯': (AX + 2150, AX + 2230, AY + 1180), '姥姥灯': (AX + 1350, AX + 1430, AY + 1770),
       '闸门': (5350, 5440, -1210), '缸顶': (1960, 2030, -1830), '地道': (520, 610, 508), '粮窖': (10470, 10690, 570)}
场三 = {'花布': (8176, 8214, 178), '枯井一': (6516, 6604, -1075), '枯井二': (6590, 6655, -945), '枯井三': (6640, 6730, -785), '窑拱': (1932, 2090, 606), '暗井': (5170, 5260, -1195)}
场四 = {'洞根': (5640, 5775, -1522), '窖水路': (1950, 2125, -990), '塌井': (4440, 4640, -1456), '东坡': (9340, 9480, 880), '沙堆': (3425, 3540, 740), '渠尾': (1130, 1300, -1123), '下西口': (690, 860, -1119), '岔渠': (3600, 3760, -1168),
       '窖水路坡': (2420, 2570, -1040), '岔渠口': (3760, 3860, -1009), '牲口': (7120, 7230, 961), '水草': (6610, 6740, -1415), '姥姥西': (6640, 6750, -1600), '台东': (3640, 3760, 405), '窖水路口': (1760, 1930, -980), '驴': (8300, 8400, 958), '塌东': (4900, 5030, -1550), '水管': (300, 440, 509), '上洞': (6440, 6560, -1545)}      # 走着都会动：补的八屏，掉渣照 走着都会动/渣算.py
二 = A[0] in 场二; 三 = A[0] in 场三; 四 = A[0] in 场四; 场 = (场四 if 四 else 场三 if 三 else 场二 if 二 else 场)[A[0]]
if 二 or 三 or 四: O = O.parent / ('擦过去四' if 四 else '擦过去三' if 三 else '擦过去二')
粒 = None
if 四: sys.path.insert(0, str(H.parents[1] / '走着都会动')); import 渣算, 小动物; 粒 = 渣算.渣()
x0, x1, 近 = 场; mid = (x0 + x1) // 2; 沟 = x0 > AX - 60 and 近 < 0 and x0 < 9000; 路 = []
GN = json.loads((R / 'data/ground_new.json').read_text())['paths']
for b_ in fresh.blocks(True) + json.loads((R / 'data/maps/sand_lg.json').read_text())['blocks']:
    for i, p in enumerate(fresh.walk(b_['id'], True)['paths']):
        if p['kind'] in ('lift', 'ladder'): continue
        q = sorted(p['points']); 路.append((b_['at'], [a for a, _ in q], [c for _, c in q], GN.get(f"{b_['id']}#{i}")))
def 地(x, near):
    best = 1e9
    for (ax, ay), xs, ys, t in 路:
        u = x - ax
        if xs[0] <= u <= xs[-1]:
            v = float(np.interp(u, xs, ys)); i = int(u - t['x']) if t else -1; v = round(v) + ay + (t['d'][i] if t and 0 <= i < len(t['d']) else 0)
            if abs(v - near) < abs(best - near): best = v
    return best
Y0 = 地(mid, 近); print('脚', Y0 - (AY if 沟 else 0)); X, Y = mid - 240, int(Y0) - 185
if 四 and not 沟 and Y < -840: X = max(X, 640)                      # 暗渠西头：镜头到这儿为止，再往西没有画
壳 = '''
import sys, runpy; from pathlib import Path; import PIL.Image as I
o = I.open; D = Path(%r)
def g(p, *a, **k):
    q = Path(p) if isinstance(p, (str, Path)) else None
    s = str(q)
    if 'newlook/areas/' in s and (D / s.split('newlook/areas/')[1].replace('/', '_')).exists(): p = D / s.split('newlook/areas/')[1].replace('/', '_')
    if 'newlook/lianggou/倒影5' in s and (D / q.name).exists(): p = D / q.name
    if D.name == '抠' and D.parent.name == '擦过去二' and q is not None and q.name == '沟底的大叶子.png': return I.new('RGBA', (40, 38))
    return o(p, *a, **k)
if D.name == '抠' and D.parent.name == '擦过去二':      # 装上以后表里去掉的两盏灯
    import json; r = Path.read_text
    def h(s, *a, **k):
        t = r(s, *a, **k)
        if s.name == 'sand_lg.json': d = json.loads(t); d['gou']['anim'] = [i for i in d['gou']['anim'] if i['n'][:2] != '吊灯']; return json.dumps(d)
        if s.name == 'sand_lg_dusk.json': d = json.loads(t); d['lamps'] = [i for i in d['lamps'] if '灯笼' not in i['n'] and '码头' not in i['n']]; return json.dumps(d)
        return t
    Path.read_text = h
I.open = g; sys.argv = sys.argv[1:]; sys.path.insert(0, 'tools'); import hang_rest; hang_rest.FOLDERS.pop(D.parent.name, None); runpy.run_path(sys.argv[0], run_name='__main__')
'''
def 屏(夹, 秒=1.):
    with tempfile.TemporaryDirectory() as t:
        Path(t + '/w.py').write_text(壳 % str(O / 夹)); 尾 = ['--晚', str(几成)] if 几成 < 1 else ['--时段', 'evening'] if 晚 else []
        c = [sys.executable, '-B', t + '/w.py'] + (['tools/lianggou_look.py', t + '/a.png', str(X - AX), str(Y - AY), '--秒', str(秒)] if 沟 else ['tools/town_map.py', '屏', str(X), str(Y), t + '/a.png', '--newlook']) + 尾
        subprocess.run(c, check=True, stdout=subprocess.DEVNULL); return np.array(Image.open(t + '/a.png').convert('RGB'))
拍数 = 8 if A[0] == '香蒲' else 1; 底们, 整们 = [屏('抠', k * .2 + .01) for k in range(拍数)], [屏('原', k * .2 + .01) for k in range(拍数)]
if A[0] == '花布':                                                   # 棚顶那张还没装进游戏：看的时候贴上去，颜色照旁边棚架在这一屏里给染成的比例
    _t = C / '云/art/sand_town/棚顶上'; _k = np.array(Image.open(R / 'art/jing/新/集/棚架_花布棚.png').convert('RGBA')); _r = [底们[0][178 + v - Y, 8164 + u - X] / np.maximum(_k[v, u, :3], 1) for v in range(8, 60) for u in range(131) if _k[v, u, 3]]; _r = np.median(np.array(_r), 0)
    for a_, f_ in ((底们[0], '花布拆开/棚顶_花布_身.png'), (整们[0], '棚顶_花布.png')):
        g_ = np.array(Image.open(_t / f_).convert('RGBA')); m_ = g_[..., 3] > 0; a_[169 - Y:169 - Y + g_.shape[0], 8172 - X:8172 - X + g_.shape[1]][m_] = np.clip(g_[m_][:, :3] * _r, 0, 255).astype(np.uint8)
底, 整 = 底们[0], 整们[0]; S.ATLAS = np.array(Image.open(O / '图.png').convert('RGBA')); 件 = [d for d in json.loads((O / '件.json').read_text())['things'] if any(X - 40 < g['at'][0] < X + 520 and Y - 60 < g['at'][1] < Y + 270 for g in d['bits'])]
虫鸟 = 小动物.群(X - 60, X + 540, Y - 20, Y + 270) if 四 else []; 静 = 0.
host = S.Host(); 会动 = [S.MAKE[d['type']](d, host) for d in 件]; S.TOWN_X = 0
def 零件(P, 拍=0):
    a, b = S.Ops(), S.Ops(); [t.paint(a, b) for t in 会动]; a.play(P); b.play(P)
    for t in 会动:
        if 'dips' not in t.d: continue
        q = t.d['dips']['倒影5_满']; c = q['cells'][拍]; o = t.off[0]                    # 和 hang.gd 的 _draw_dip 一样。水面图左上 = 沟 (940, 2227)
        for i in range(c[3]): P.cell([c[0], c[1] + i, c[2], 1], AX + 940 + q['at'][0] + o[min(max(len(o) - 1 - int(i * q['tall']), 0), len(o) - 1)], AY + 2227 + q['at'][1] + i)
def 第几(ms, t):
    t = t * 1000 % sum(ms)
    for k, m in enumerate(ms):
        t -= m
        if t < 0: return k
def 点灯(im, t):
    """和 hang.gd 的 _glow、_fire 一样：傍晚盖墙上的光和照亮的灯，火苗最上头。原色，不再染"""
    P = S.Paper(X, Y); 前 = im
    if 几成 < 1:                                                      # 白天那簇火苗一直在，傍晚那一层按几成盖上去
        for d in 会动:
            for i, g in enumerate(d.d['bits']):
                if 'lamp' in g and g['lamp'].get('fire'): f_ = g['lamp']['fire']; S.rows(P, f_['cells'][第几(f_['ms'], t)], *f_['at'], d.off[i][f_['at'][1] - g['at'][1]:][:f_['cells'][0][3]])
        im[P.ok] = P.a[P.ok]; P = S.Paper(X, Y); 前 = im.copy()
    for d in 会动:
        for i, g in enumerate(d.d['bits']):
            if 'lamp' not in g: continue
            dx = d.off[i][-1]; f_, w_ = g['lamp'].get('fire'), g['lamp']['glow']
            if 晚: v = w_['level'][第几(w_['ms'], t)]; c = w_['cells'][min(max(dx + w_['zero'], 0), len(w_['cells']) - 1)][v]; P.cell(c, *w_['at']); 档 = v
            if 晚 and f_: S.rows(P, w_['body'][v], *g['at'], d.off[i])
            if f_: k_ = f_['at'][1] - g['at'][1]; c = f_['cells'][第几(f_['ms'], t)]; S.rows(P, c, *f_['at'], d.off[i][k_:k_ + c[3]])
    if 晚:
        for d in 会动:
            for i, g in enumerate(d.d['bits']):
                if 'eve' in g: S.rows(P, g['eve'][档], *g['at'], d.off[i])
    im[P.ok] = P.a[P.ok]
    if 晚 and 二:                                                       # 窗子的光（lianggou.gd 画的，同一层、后加）盖在灯的光上头
        for q in json.loads((R / 'data/maps/sand_lg_dusk.json').read_text())['lamps']:
            if '窗' not in q['n'] or q.get('room') or not any('lamp' in g and abs(q['at'][0] + AX - g['at'][0]) < 90 and abs(q['at'][1] + AY - g['at'][1]) < 90 for d in 会动 for g in d.d['bits']): continue
            a = np.array(Image.open(R / q['pic'].replace('res://planets/', '')).convert('RGBA'))[:q['size'][1]]; W_ = S.Paper(X, Y); W_.img(a, q['at'][0] + AX, q['at'][1] + AY); im[W_.ok] = W_.a[W_.ok]
    if 几成 < 1: im = np.floor(前 * (1 - 几成) + im.astype(float) * 几成 + .5).astype(np.uint8)
    return im
# 染色：停着的时候零件该和整张那一屏一样。每种颜色在这一屏变成了什么，从整张上学过来（傍晚、沟里的暗都在里头）
表 = {}; 挡们 = []
for 拍, (底, 整) in enumerate(zip(底们, 整们)):
  P = S.Paper(X, Y); 零件(P, 拍); 露 = P.ok & (底 != 整).any(-1); 挡 = P.ok & ~露
  for _ in range(4): 挡[:, 1:] |= 挡[:, :-1] & (底 == 整).all(-1)[:, 1:] & ~露[:, 1:]; 挡[:, :-1] |= 挡[:, 1:] & (底 == 整).all(-1)[:, :-1] & ~露[:, :-1]
  挡们.append(挡 & (A[0] not in ('姐妹灯', '姥姥灯')))      # 灯挂在最前头，没有东西挡它
  for c, k in zip(map(tuple, P.a[露].tolist()), map(tuple, 整[露].tolist())): 表.setdefault(c, []).append(k)
表 = {c: np.median(np.array(k), 0).astype(np.uint8) for c, k in 表.items()}
def 加(拍):
    im = 底们[拍].copy(); P = S.Paper(X, Y); 零件(P, 拍); P.ok &= ~挡们[拍]; c = P.a[P.ok]; im[P.ok] = np.array([表.get(tuple(q), q) for q in c.tolist()], np.uint8).reshape(-1, 3); return im
b = E.g['Body'](); b.ground_x = int(x0) - 400; col = [Y0] * 1100                    # 从当中往两头找，上下两层的地方才不会认错路
for 列 in (range(mid - b.ground_x, 1100), range(mid - b.ground_x, -1, -1)):
    near = Y0
    for i in 列: v = 地(b.ground_x + i, near); near = v if v < 1e8 and abs(v - near) < 14 else near; col[i] = near
b.ground = GL(col); 高 = lambda x: col[int(min(max(rd(x) - b.ground_x, 0), 1099))]
罐图 = np.array(Image.open(R / 'art/newlook/areas/sand_huaishu/props/水缸_细高.png').convert('RGBA'))
x, vx, y = float(x0 - 50), 0., 高(x0 - 50) - 1.; b.facing = 1; b.put(V2(x, y)); F, n, anim, 变 = [], 0, 0., False; 记 = {}; 段 = '走'; 停在 = {}
戏 = [('走', x1 + 45, 1.), ('等', 1.8, 0), ('跑', x0 - 50, 1.5), ('等', 1.8, 0), ('变', mid, 1.5), ('等', 2.2, 0)]
for 做, 到, 快 in 戏:
    if 做 != '等': 段 = 做; 向0 = 1 if 到 > x else -1
    t = 0.
    while True:
        向 = 0 if 做 == '等' else 向0; t += f
        if 做 == '等' and t > 到: break
        if 做 != '等' and ((到 - x) * 向0 <= vx * vx * .2 / 300 or t > 6): break
        rate = 150 / (.3 if 向 else .2) * f * max(快, 1); vx += max(-rate, min(rate, 向 * 150. * 快 - vx)); 变 = 变 or 段 == '变' and 做 == '等' and abs(vx) < 1
        if 变: vx = 0.
        x += vx * f; b.facing = 向 or b.facing; y = 高(x) - 1.; b.walk(f, V2(x, y), vx, 向, False); anim += f
        host.me.update(x=x, y=y + 1, vx=vx, vy=0., ground=True, hidden=变, hit=300. if '--落地' in A and 段 == '走' and 做 != '等' and x - vx * f < mid <= x else 0.); [q.step(f) for q in 会动]
        静 = 0. if abs(vx) > 5 and not 变 else 静 + f
        for q in 虫鸟: q.步(f, x, y + 1, vx, 99 if 变 else 静, (X, Y))
        if 粒 and not 变: 粒.步(x, y + 1, vx, f, [(p.x, p.y + 1) for p in b.landed])
        elif 粒: 粒.走(f)
        for q in 会动:
            for i, a in enumerate(q.a):
                k = (q.d['name'], i, 段); m = abs(a[0]); 记[k] = max(记.get(k, 0), m); 停在.setdefault(k, 0.)
                if m > .5: 停在[k] = n * f
                if 做 != '等': 停在[k, '过'] = n * f if min(abs(x - q.d['bits'][i]['at'][0]), abs(x - q.d['bits'][i]['at'][0] - q.d['bits'][i]['cell'][2])) < 9 else 停在.get((k, '过'), n * f)
                if 变 and (k, '变') not in 停在: 停在[k, '变'] = n * f
        if n % 6 == 0:
            im = 点灯(加(int(n * f / .2) % 拍数), n * f)
            if 粒: 粒.画(im, X, Y, True)
            for q in 虫鸟: q.画(im, X, Y)
            if 变: o, l, u = 罐图, rd(x) - 罐图.shape[1] // 2, int(y) + 1 - 罐图.shape[0]
            else: o, l, u = E.frame(b, anim), b.px - 92, b.py - 100
            j, i = np.nonzero(o[..., 3] > 127); jj, ii = j + u - Y, i + l - X; k = (ii >= 0) & (ii < 480) & (jj >= 0) & (jj < 270); im[jj[k].astype(int), ii[k].astype(int)] = o[j[k], i[k], :3]; 粒 and (粒.画(im, X, Y), 粒.数.setdefault('每张', []).append(len(粒.b))); F.append(im)
        n += 1
名 = A[0] + (f'_晚{几成:g}' if 几成 < 1 else '_傍晚' if 晚 else ''); 出.mkdir(parents=True, exist_ok=True); l = max(mid - X - 160, 0); r = l + 320
big = [Image.fromarray(a[70:250, l:r]).resize((960, 540), 0) for a in F]; pal = big[len(big) // 2].quantize(255); q = [i.quantize(palette=pal, dither=0) for i in big]; q[0].save(出 / f'{名}.gif', save_all=True, append_images=q[1:], duration=100, loop=0)
W = Image.new('RGB', (2 * 965, 2 * 545)); [W.paste(i, (k % 2 * 965, k // 2 * 545)) for k, i in enumerate([Image.fromarray(整[70:250, l:r]).resize((960, 540), 0), *(big[int(len(big) * u)] for u in (.13, .5, .95))])]; W.save(出 / f'{名}_格.png')
for d in 件:
    for i in range(len(d['bits'])):
        k = [(d['name'], i, s) for s in '走跑变']; print(d['name'], i, '走 %.1f 跑 %.1f 格' % (记[k[0]], 记[k[1]]), '走完 %.1f 秒停' % max(停在[k[0]] - 停在.get((k[0], '过'), 0), 0), '变完 %.1f 秒停' % max(停在[k[2]] - 停在.get((k[2], '变'), 1e9), 0))
if 粒: print('掉了几粒', 粒.数)
for q in 虫鸟: print(q.d['key'], '她离多远的时候动的', q.惊)
