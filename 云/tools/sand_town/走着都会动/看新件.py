"""铜盘上的影子、地窖细根、水窖坡扶手绳、岩缝的蕨，看样子（sand-touch，12-25）。python3 -B 看新件.py 盘|根|绳|蕨 出.gif
底是 town_map.py 的真屏幕，动法照抄 sway.gd、grit.gd 的 Shade、hang.gd 的 rooted，她是 emu 推的"""
import json, math, os, sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np; from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); 哪, 出 = sys.argv[1], os.path.abspath(sys.argv[2]); import 皮子 as P; C, S = P.C, P.S; os.chdir(S)
A = C / '云/art/sand_town'; 读 = lambda p: Image.open(p).convert('RGBA'); 副 = os.environ.get('SWING', '')
# 名: 屏左上角, 她从哪走到哪（x, 地面 y 的折线）, [图, 左上角, 会晃吗], 染色照哪一块学
场 = {'盘': ((1790, -1290), [(1840, -1128.6), (2000, -1130), (2600, -1140)], (1905, 2085), [('最不像壁纸/第2轮/铜盘', (1986, -1191), 0)], 'sand_qu_x2'),
      '根': ((330, 330), [(8, 515.9), (320, 512), (600, 506), (830, 506.7)], (440, 670), [('会动的底/根_槐树_地窖里_去细根', (494, 433), 0), ('会动的底/细根一', (494, 436), 1), ('会动的底/细根二', (533, 437), 1), ('会动的底/细根三', (616, 434), 1)], 'sand_huaishu'),
      '绳': ((8290, 930), [(8370, 1192), (8640, 964)], (8400, 8600), [('爬上爬下/水窖坡_大石头', (8495, 1057), 0), ('爬上爬下/水窖坡_扶手绳', (8413, 962), 1)], 'sand_ji_x3'),
      '蕨': ((6440, -940), [(6560, -785), (6800, -785)], (6625, 6735), [('爬上爬下/岩缝_一线光', (6659, -828), 0)], 'sand_lg_di')}
(X, Y), 线, (甲, 乙), 件, 块 = 场[哪]; 地 = lambda x: float(np.interp(x, *zip(*线)))
if 哪 == '蕨':
    import subprocess, tempfile; t_ = tempfile.mkdtemp(); subprocess.run([sys.executable, '-B', 'tools/lianggou_look.py', t_ + '/a.png', str(X - 5440), str(Y + 3445)], check=True, stdout=subprocess.DEVNULL); 空 = np.array(Image.open(t_ + '/a.png').convert('RGB'))
else:                                                       # 已经装进去的先抠空，不然晃开了底下还有一份
    名们 = [n.split('/')[1] for n, *_ in 件] + (['根_槐树_地窖里'] if 哪 == '根' else []); _r = Path.write_text; Path.write_text = lambda q, t, *a, **k: _r(q, t.replace("('皮货棚.png', '皮货棚_动.png')", repr(tuple(n + e for n in 名们 for e in ('.png', '_动.png')))), *a, **k); 空 = P.底(X, Y, False); Path.write_text = _r
import fresh; at = {b['id']: b['at'] for b in json.loads((S / 'data/maps/sand_lg.json').read_text())['blocks'] + fresh.blocks(True)}[块]; m = np.array(读(S / f'art/newlook/areas/{块}/main.png')).astype(float); v, u = Y - at[1], X - at[0]; a = np.zeros((270, 480, 4)); y0, x0 = max(v, 0), max(u, 0); s = m[y0:v + 270, x0:u + 480]; a[y0 - v:y0 - v + s.shape[0], x0 - u:x0 - u + s.shape[1]] = s
k = (a[..., 3] > 0) & (a[..., :3].min(-1) > 20); 比 = np.median(空[k] / a[k][:, :3], 0) if k.sum() > 500 else np.ones(3); print('染', 比.round(2), int(k.sum()))
染 = lambda im: Image.fromarray(np.dstack([np.clip(np.array(im)[..., :3] * 比, 0, 255).astype(np.uint8), np.array(im)[..., 3]]))
g = {'__name__': 'swing'}; exec(compile(Path(副).read_text().replace('Path(__file__).resolve()', f'Path({str(S / "tools/swing.py")!r})'), 'swing', 'exec'), g); 固, 动 = [], []
for n, o, 晃 in 件:
    im = 读(A / f'{n}.png')
    if not 晃: 固.append((染(im), o)); continue
    留, [(片, 在, 大, 数)] = g['strips'](n.split('/')[1], im); 动.append([染(留) if 留 else None, 染(片), 在, 大, 数, o, [[0., 0.] for _ in 数['bits']], [False] * 9, [0.] * 9])
影 = json.loads((A / '走着都会动/grit.json').read_text())['shades'][0]; 暗 = np.array([.09, .02, .03]) * 255
手 = {}
def 扶(d, n, b, x, 脚, f):                                       # 照抄 sway.gd 的 _hold()
    l = d[5][0] + d[2][0] + b['at'][0]; W_ = b['cell'][2]; p = d[6][n]; on = l <= x < l + W_; w = math.tau / (.65 * math.sqrt(W_ / 35))
    if on:
        u = (x - l) / W_; p[0] += (1 + 2.3 * math.sin(math.pi * u) - p[0]) * (1 - math.exp(-f * 30)); p[1] = 0.; 手[n] = 手[n] + (u - 手[n]) * (1 - math.exp(-f * 20)) if n in 手 else u
    else:
        if d[7][n]: p[1] = -2.6 * w
        拉 = 0.
        for k in (n - 1, n + 1):
            if 0 <= k < len(d[4]['bits']) and d[7][k] and d[4]['bits'][k]['kind'] == '绳': 拉 = -min(max((d[6][k][0] - 1) / 1.5, 0), 1)
        p[1] -= (w * w * (p[0] - 拉) + .36 * w * p[1]) * f; p[0] += p[1] * f
        if n in 手: 手[n] += (.5 - 手[n]) * (1 - math.exp(-f * 6))
        if 拉 == 0 and abs(p[0]) < .45 and abs(p[1]) < .45 * w: p[:] = [0., 0.]
    if p == [0., 0.]: 手.pop(n, 0)
    d[7][n] = on; d[8][n] = max(d[8][n], abs(p[0]))
if 哪 == '蕨': _d = json.loads((A / '擦过去五/件.json').read_text())['things'][0]; _g = np.array(读(A / '擦过去五/图.png')); import hang_sim as HS; HS.ATLAS = _g; HS.TOWN_X = 0; host = HS.Host(); 蕨 = HS.MAKE['rooted'](_d, host)
import emu as E; from gd2py import V2, L as GL
她 = E.g['Body'](); 她.ground_x = 甲 - 300; 她.ground = GL([地(甲 - 300 + i) for i in range(乙 - 甲 + 700)]); 她.facing = 1; 她.put(V2(float(甲), 地(甲) - 1.)); x, vx, t, 走, f, F = float(甲), 0., 0., 0., 1 / 60, []; 程 = (乙 - 甲) / 150; 影k = 0.; 歪 = 0.
for i in range(int(60 * (程 * 2 + 5.6))):
    t += f; 向 = 1 if .4 < t < .4 + 程 else -1 if 程 + 3 < t < 2 * 程 + 3 else 0; vx += max(-9., min(9., 向 * 150 - vx)); x += vx * f; 脚 = 地(x); 她.facing = 向 or 她.facing; 她.walk(f, V2(x, 脚 - 1.), vx, 向, False); 走 += f
    for d in 动:
        for n, b in enumerate(d[4]['bits']):
            if b['kind'] == '绳': 扶(d, n, b, x, 脚, f); continue
            绳, 软 = b['kind'] == '绳', b['kind'] in '布草'; w = math.tau / (b.get('period', d[4]['period']) * (.55 if 软 else .7)); 多 = 1.7 if 绳 else min(max(b['long'] * (.14 if 软 else .09), 1.5), 7. if 软 else 5.); 多 = min(多, b['cap'] / 1.5) if 'cap' in b else 多
            l, tt = d[5][0] + d[2][0] + b['at'][0], d[5][1] + d[2][1] + b['at'][1]; on = l < x + 9 and l + b['cell'][2] > x - 9 and tt < 脚 and tt + b['cell'][3] > 脚 - 62; p = d[6][n]
            if on and not d[7][n] and abs(vx) > 15: p[1] += 多 * w * min(max(abs(vx) / 150, .4), 1.3) * (1 if 绳 else math.copysign(1, vx))
            d[7][n] = on; p[1] -= (w * w * p[0] + 2 * (.2 if 软 else .11) * w * p[1]) * f; p[0] = max(min(p[0] + p[1] * f, 多 * 1.5), -多 * 1.5); d[8][n] = max(d[8][n], abs(p[0]))
            if abs(p[0]) < .15 and abs(p[1]) < .15 * w: p[:] = [0., 0.]
    if 哪 == '蕨': host.me.update(x=x, y=脚, vx=vx, ground=True); host.t = t; 蕨.step(f); 歪 = max(歪, *(abs(q.x if hasattr(q, 'x') else q[0]) for q in 蕨.a))
    ux = round(x + 影['aside'] - 影['at'][0]); 近 = -20 < ux < 影['wide'] + 20; 影k = min(max(影k + (f / .25 if 近 else -f / .25), 0), 1)
    if 近: 影x = ux
    if i % 6: continue
    im = Image.fromarray(空).convert('RGBA'); [im.alpha_composite(q, (o[0] - X, o[1] - Y)) for q, o in 固]
    if 哪 == '盘' and 影k > 0:
        z = np.array(im).astype(float); top = round(脚 - 62 * 影['high'] - 影['at'][1])
        for r, (l, e) in enumerate(影['rows']):
            q = r - top
            if q < 0: continue
            半 = round(min(math.sqrt(q * 11), 5.5) if q < 11 else 4. if q < 13 else 7.); 中 = 影x + round((r - len(影['rows']) / 2) * 影['tilt'])
            for 边, 深 in ((1, .22), (0, .34)):
                c0, c1 = max(中 - 半 - 边, l), min(中 + 半 + 边, e); yy = 影['at'][1] + r - Y; xx = 影['at'][0] - X
                if c0 < c1: z[yy, xx + c0:xx + c1, :3] = z[yy, xx + c0:xx + c1, :3] * (1 - 深 * 影k) + 暗 * 深 * 影k
        im = Image.fromarray(z.astype(np.uint8))
    for 留, 片, 在, 大, 数, o, ps, *_ in 动:
        if 留: im.alpha_composite(留, (o[0] - X, o[1] - Y))
        for b, p in zip(数['bits'], ps): b['kick'] = p[0]
        q = {**数, 'bits': [b for b in 数['bits'] if b['kind'] != '绳']}; q['bits'] and im.alpha_composite(g['pose'](片, 大, q, t + 20, o[0] + 在[0], None, 1.), (o[0] + 在[0] - X, o[1] + 在[1] - Y)); 纸 = np.array(片)
        for n, (b, p) in enumerate(zip(数['bits'], ps)):
            if b['kind'] != '绳': continue
            cx, cy, w, h = b['cell']; hh = min(max(手.get(n, .5), .12), .88)
            for c in range(w): col = Image.fromarray(纸[cy:cy + h, cx + c:cx + c + 1]); im.alpha_composite(col, (o[0] + 在[0] - X + b['at'][0] + c, o[1] + 在[1] - Y + b['at'][1] + math.floor(math.sin(math.pi / 2 * ((c + .5) / w / hh if (c + .5) / w < hh else (1 - (c + .5) / w) / (1 - hh))) * p[0] + .5)))
    if 哪 == '蕨':
        pa = HS.Paper(X, Y); a_, b_ = HS.Ops(), HS.Ops(); 蕨.paint(a_, b_); a_.play(pa); b_.play(pa); z = np.array(im); z[pa.ok, :3] = np.clip(pa.a[pa.ok][:, :3] * 比, 0, 255); im = Image.fromarray(z)
    o = E.frame(她, 走); im.alpha_composite(Image.fromarray(np.where(o[..., 3:] > 127, o, 0).astype(np.uint8)), (int(她.px) - 92 - X, int(她.py) - 100 - Y)); F.append(im)
G = [i.convert('RGB').crop((70, 30, 390, 260)).resize((960, 690), 0) for i in F]; pal = G[0].quantize(255); q = [i.quantize(palette=pal, dither=0) for i in G]; q[0].save(出, save_all=True, append_images=q[1:], duration=100, loop=0)
print('最歪', [[round(v, 1) for v in d[8][:len(d[4]['bits'])]] for d in 动], 歪 and round(歪, 1)); 列 = [G[int(len(G) * k)] for k in (.12, .2, .28, .36)]; W = Image.new('RGB', (1920, 1380)); [W.paste(i, ((n % 2) * 960, n // 2 * 690)) for n, i in enumerate(列)]; W.save(出[:-4] + '_四格.png')
