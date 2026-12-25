"""擦过去的十二处，看样子和查数。python3 -B 看.py 场 出哪儿 [--傍晚]；场 = 葱 菜台上 菜台中 菜台下 晾衣 桥边 高粱西 高粱东 井边 旗 坑
后头是真的那一屏（大图换成抠过的），零件照 tools/hang_sim.py 动（和 scripts/hang.gd 同一套数），主角是 hero_body.gd 的那份。
走过去 → 等 → 跑回来 → 等 → 跑到当中变成罐子。出 <场>.gif，再念每样东西走和跑各荡多少格、多久停、变成东西以后多久停。"""
import sys, os, json, math, subprocess, tempfile; sys.dont_write_bytecode = True
from pathlib import Path
H = Path(__file__).resolve(); C = H.parents[4]; R = C / 'cloud_steam'; O = C / '云/art/sand_town/擦过去'; sys.path[:0] = [str(R / 'tools'), str(H.parents[1] / '门/主角推算')]
A = sys.argv[1:]; 出 = Path(A[1]).resolve(); os.chdir(R)
import numpy as np; from PIL import Image; import fresh, emu as E, hang_sim as S; from gd2py import V2, L as GL
AX, AY = 5440, -3445; f = 1 / 60; rd = lambda v: math.floor(v + .5); 晚 = '--傍晚' in A
场 = {'葱': (AX + 2285, AX + 2490, AY + 930), '菜台上': (AX + 1215, AX + 1390, AY + 930), '菜台中': (AX + 1110, AX + 1290, AY + 1082), '菜台下': (AX + 1230, AX + 1440, AY + 1240), '晾衣': (AX + 1970, AX + 2150, AY + 1790), '桥边': (AX + 1680, AX + 1810, AY + 1692),
      '高粱西': (670, 790, -1530), '高粱东': (1200, 1290, -1530), '井边': (3600, 3700, -1560), '钩子': (4030, 4130, -1560), '旗': (-1225, -1005, 400), '坑': (-190, -90, 548)}[A[0]]
x0, x1, 近 = 场; mid = (x0 + x1) // 2; 沟 = x0 > AX and 近 < 0; 路 = []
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
壳 = '''
import sys, runpy; from pathlib import Path; import PIL.Image as I
o = I.open; D = Path(%r)
def g(p, *a, **k):
    q = Path(p) if isinstance(p, (str, Path)) else None
    if q is not None and 'newlook/areas' in str(q) and (D / (q.parent.name + '_' + q.name)).exists(): p = D / (q.parent.name + '_' + q.name)
    return o(p, *a, **k)
I.open = g; sys.argv = sys.argv[1:]; sys.path.insert(0, 'tools'); runpy.run_path(sys.argv[0], run_name='__main__')
'''
def 屏(夹):
    with tempfile.TemporaryDirectory() as t:
        Path(t + '/w.py').write_text(壳 % str(O / 夹)); 尾 = ['--时段', 'evening'] if 晚 else []
        c = [sys.executable, '-B', t + '/w.py'] + (['tools/lianggou_look.py', t + '/a.png', str(X - AX), str(Y - AY)] if 沟 else ['tools/town_map.py', '屏', str(X), str(Y), t + '/a.png', '--newlook']) + 尾
        subprocess.run(c, check=True, stdout=subprocess.DEVNULL); return np.array(Image.open(t + '/a.png').convert('RGB'))
底, 整 = 屏('抠'), 屏('原'); S.ATLAS = np.array(Image.open(O / '图.png').convert('RGBA')); 件 = [d for d in json.loads((O / '件.json').read_text())['things'] if any(X - 40 < g['at'][0] < X + 520 and Y - 60 < g['at'][1] < Y + 270 for g in d['bits'])]
host = S.Host(); 会动 = [S.MAKE[d['type']](d, host) for d in 件]; S.TOWN_X = 0
def 零件(P):
    a, b = S.Ops(), S.Ops(); [t.paint(a, b) for t in 会动]; a.play(P); b.play(P)
# 染色：停着的时候零件该和整张那一屏一样。每种颜色在这一屏变成了什么，从整张上学过来（傍晚、沟里的暗都在里头）
P = S.Paper(X, Y); 零件(P); 表 = {}
露 = P.ok & (底 != 整).any(-1); 挡 = P.ok & ~露
for _ in range(4): 挡[:, 1:] |= 挡[:, :-1] & (底 == 整).all(-1)[:, 1:] & ~露[:, 1:]; 挡[:, :-1] |= 挡[:, 1:] & (底 == 整).all(-1)[:, :-1] & ~露[:, :-1]
for c, k in zip(map(tuple, P.a[露].tolist()), map(tuple, 整[露].tolist())): 表.setdefault(c, []).append(k)
表 = {c: np.median(np.array(k), 0).astype(np.uint8) for c, k in 表.items()}
def 加(im):
    P = S.Paper(X, Y); 零件(P); P.ok &= ~挡; c = P.a[P.ok]; im[P.ok] = np.array([表.get(tuple(q), q) for q in c.tolist()], np.uint8).reshape(-1, 3); return im
b = E.g['Body'](); b.ground_x = int(x0) - 400; near = Y0; col = []
for i in range(1100): v = 地(b.ground_x + i, near); near = v if v < 1e8 and abs(v - near) < 14 else near; col.append(near)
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
        host.me.update(x=x, y=y + 1, vx=vx, vy=0., ground=True, hidden=变); [q.step(f) for q in 会动]
        for q in 会动:
            for i, a in enumerate(q.a):
                k = (q.d['name'], i, 段); m = abs(a[0]); 记[k] = max(记.get(k, 0), m); 停在.setdefault(k, 0.)
                if m > .5: 停在[k] = n * f
                if 做 != '等': 停在[k, '过'] = n * f if min(abs(x - q.d['bits'][i]['at'][0]), abs(x - q.d['bits'][i]['at'][0] - q.d['bits'][i]['cell'][2])) < 9 else 停在.get((k, '过'), n * f)
                if 变 and (k, '变') not in 停在: 停在[k, '变'] = n * f
        if n % 6 == 0:
            im = 加(底.copy())
            if 变: o, l, u = 罐图, rd(x) - 罐图.shape[1] // 2, int(y) + 1 - 罐图.shape[0]
            else: o, l, u = E.frame(b, anim), b.px - 92, b.py - 100
            j, i = np.nonzero(o[..., 3] > 127); jj, ii = j + u - Y, i + l - X; k = (ii >= 0) & (ii < 480) & (jj >= 0) & (jj < 270); im[jj[k].astype(int), ii[k].astype(int)] = o[j[k], i[k], :3]; F.append(im)
        n += 1
名 = A[0] + ('_傍晚' if 晚 else ''); 出.mkdir(parents=True, exist_ok=True); l, r = max(mid - X - 160, 0), mid - X + 160
big = [Image.fromarray(a[70:250, l:r]).resize((960, 540), 0) for a in F]; pal = big[len(big) // 2].quantize(255); q = [i.quantize(palette=pal, dither=0) for i in big]; q[0].save(出 / f'{名}.gif', save_all=True, append_images=q[1:], duration=100, loop=0)
W = Image.new('RGB', (2 * 965, 2 * 545)); [W.paste(i, (k % 2 * 965, k // 2 * 545)) for k, i in enumerate([Image.fromarray(整[70:250, l:r]).resize((960, 540), 0), *(big[int(len(big) * u)] for u in (.13, .5, .95))])]; W.save(出 / f'{名}_格.png')
for d in 件:
    for i in range(len(d['bits'])):
        k = [(d['name'], i, s) for s in '走跑变']; print(d['name'], i, '走 %.1f 跑 %.1f 格' % (记[k[0]], 记[k[1]]), '走完 %.1f 秒停' % max(停在[k[0]] - 停在.get((k[0], '过'), 0), 0), '变完 %.1f 秒停' % max(停在[k[2]] - 停在.get((k[2], '变'), 1e9), 0))
