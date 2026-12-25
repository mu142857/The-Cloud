"""脚下的沙、土、石，看样子：后头是真的那一屏（tools/town_map.py），主角的身子和触手跑的是真的 hero_body.gd（门/主角推算/emu.py），脚印和沙粒照抄 cloud_steam/scripts/underfoot.gd，改一边要改另一边。
python3 -B 看脚下.py 沙|土|石|坡|湿|苔|晒场|土顶|通铺|歇脚|缸沿|藤台|洗衣台 出哪儿 [--时段 evening]      出 <哪种>.gif（3 倍）和 <哪种>_格.png（挑几格并排，5 倍，只看脚边）"""
import re, sys, os, json, math, random, subprocess, tempfile; sys.dont_write_bytecode = True
from pathlib import Path
H = Path(__file__).resolve(); R = H.parents[4] / 'cloud_steam'; sys.path[:0] = [str(R / 'tools'), str(H.parents[1] / '门/主角推算')]
A = sys.argv[1:]; 出 = Path(A[1]).resolve(); 时 = A[A.index('--时段') + 1] if '--时段' in A else 'noon'; os.chdir(R)
import numpy as np; from PIL import Image; import fresh, emu as E; from gd2py import V2, L as GL
场 = {'沙': ('sand_ganji', 0, 60, '沙'), '土': ('sand_huaishu', 1, 20, '土'), '石': ('sand_ji_s2', 4, 40, '石'), '坡': ('sand_qu_s2', 2, 30, '沙'), '湿': ('sand_lg_di', 3, 90, '湿'), '苔': ('sand_lg_di', 2, 70, '湿'), '晒场': ('sand_shaichang', 1, 150, '土'), '土顶': ('sand_yaopo', 8, 190, '土'), '通铺': ('sand_yaopo', 6, 40, '土'), '歇脚': ('sand_qu_s3', 3, 30, '土'), '缸沿': ('sand_qu_s2', 7, 130, '石'), '藤台': ('sand_lg_yao', 29, 20, '板'), '洗衣台': ('sand_lg_yao', 45, 20, '板')}[A[0]]
块, 第几, 起, 料 = 场; 岸 = next(b['at'] for b in fresh.blocks(True) if b['id'] == 块); 路 = fresh.walk(块, True)['paths'][第几]; T = json.loads((R / 'data/ground_new.json').read_text())['paths'][f'{块}#{第几}']
pts = sorted(路['points']); INF = 1e9; f = 1 / 60
def 地(x):                                                       # ground.gd：路 + 每一列差几格（世界坐标）
    u = x - 岸[0]; i = int(u - T['x'])
    return round(float(np.interp(u, [p[0] for p in pts], [p[1] for p in pts]))) + (T['d'][i] if 0 <= i < len(T['d']) else 0) + 岸[1]
def 土色(x): i = int(x - 岸[0] - T['x']) >> 3; c = T['c'][i] if 0 <= i < len(T['c']) else ''; return np.array([int(c[k:k + 2], 16) for k in (0, 2, 4)], float) if c else np.array((204, 158, 117.))
暗, 雾 = np.array((.25, .10, .09)) * 255, np.array((.96, .86, .72)) * 255; 掺 = lambda a, b, k: a + (b - a) * k
HALF, 命, APART, G = 2, (1.5, 3., 3.7, 4.4), 11, 420.
亮沿, 湿色, 干, 起来 = np.array((1., .95, .8)) * 255, np.array((.13, .08, .03)) * 255, 2.6, (.35, .5, .95, 1.3)
坑 = {k: json.loads(re.search(r'const PIT_' + k + r' := (\[\[.*\]\])', (R / 'scripts/underfoot.gd').read_text()).group(1)) for k in ('DARK', 'LOW', 'LIT', 'TOP')}      # 直接读 gd 里的，不抄两份
低 = {'morning': .62, 'noon': 0., 'afternoon': .4, 'evening': 1.}[时]
天 = json.loads((R / 'data/sky.json').read_text()); 槐 = next(b['at'] for b in fresh.blocks(True) if b['id'] == 'sand_huaishu')
def 晒(px, py):                                                   # underfoot.gd 的 _sun()：太阳在它哪边、晒得着几成。镜头 = 这张底图
    cam, 深 = [X - 槐[0], Y - 槐[1]], False
    本 = json.loads((R / 'data/sun/taowa.json').read_text())
    for q in 本.get('另起', []):
        k = q['框']
        if k[0] <= cam[0] + 240 < k[0] + k[2] and k[1] <= cam[1] + 135 < k[1] + k[3]: cam = [cam[0] + q['挪'][0], cam[1] + q['挪'][1]]; 深 = True
    t = 本.get('天到'); u = min(max(cam[0], t[0]), t[1]) if t else cam[0]; w = 天['走法']['暗渠地上' if 深 else '地上']['段']; 段 = next((q for q in w if u < q['到']), w[-1]); sx = 段['日'][0] - round((u - 段['起']) * 天['图']['天']['速'][0])
    dx = sx - (px - X); f_ = R / f'art/sun/taowa_{块}.png'; 影 = 0.
    if f_.exists():
        k = 本['块'][块]['框']; a = np.array(Image.open(f_).convert('RGBA')); i, j = int(px - 槐[0] - k[0]), int(py - 槐[1] - 2 - k[1])
        if 0 <= i < k[2] and 0 <= j < k[3]: 影 = a[j, i, 2] / 255
    z = min(max((float(土色(px) @ np.array((.2126, .7152, .0722))) / 255 - .35) / .3, 0), 1)
    return 0 if abs(dx) < 10 else 1 if dx > 0 else -1, (1 - 影) * z * z * (3 - 2 * z)
X0 = 岸[0] + pts[0][0] + 起; X, Y = int(X0 - 60), int(地(X0) - 190)
with tempfile.TemporaryDirectory() as t: subprocess.run([sys.executable, '-B', 'tools/town_map.py', '屏', str(X), str(Y), t + '/a.png', '--newlook', '--时段', 时] if 'lg' not in 块 else [sys.executable, '-B', 'tools/lianggou_look.py', t + '/a.png', str(X - 5440), str(Y + 3445)] + (['--晚', '1'] if 时 == 'evening' else []), stdout=subprocess.DEVNULL, check=True); 底 = np.array(Image.open(t + '/a.png').convert('RGB')).astype(float)
print('屏', 底.shape)
主 = np.zeros((270, 480)); k = np.array(Image.open(R / f'art/newlook/areas/{块}/main.png').convert('RGBA')).astype(float) if (R / f'art/newlook/areas/{块}/main.png').exists() and 'lg' not in 块 else np.zeros((1, 1, 4)); j0, i0 = Y - 岸[1], X - 岸[0]      # 地面那一层本来多亮：底图比它暗一大截，就是前景挡着，那儿不画
for j in range(max(0, -j0), min(270, k.shape[0] - j0)):
    a_, b_ = max(0, -i0), min(480, k.shape[1] - i0)
    if b_ > a_: 主[j, a_:b_] = k[j + j0, i0 + a_:i0 + b_, :3].mean(-1) * (k[j + j0, i0 + a_:i0 + b_, 3] > 0)
挡 = (底.mean(-1) < 主 * .62) if 时 == 'noon' else 底.mean(-1) < 主 * .42
b = E.g['Body'](); b.ground_x = int(X0) - 300; b.ground = GL([地(b.ground_x + i) for i in range(1100)]); b.facing = 1; b.put(V2(X0, 地(X0) - 1)); rng = random.Random(3)
x, y, vx, vy, 空, 蓄 = float(X0), 地(X0) - 1., 0., 0., False, 0.; 印, 粒, 压着, 苔们 = [], [], [], []; 陷 = 深 = 静 = 0; 转 = 0; anim = 0.; F, 数 = [], []
# 做什么：[几秒, 往哪边, 跳不跳]
戏 = [(.8, 0, 0), (1.0, 1, 0), (.6, 0, 0), (.3, 1, 0), (.1, 1, 1), (.65, 1, 0), (2.2, 0, 0), (.7, -1, 0), (4.2, 0, 0)]
if A[0] in ('通铺', '歇脚', '缸沿', '藤台', '洗衣台'): 戏 = [(.8, 0, 0), (.45, 1, 0), (.5, 0, 0), (.1, 0, 1), (1.7, 0, 0), (.35, -1, 0), (.1, 0, 1), (2.2, 0, 0)]
# 屋檐掉土、顶上的东西跳一下：照抄 cloud_steam/scripts/touch_tread.gd 的 Eave
顶 = {'通铺': '通铺顶', '歇脚': '歇脚屋檐', '缸沿': '缸沿'}.get(A[0]); 掉 = json.loads((R.parent / '云/art/sand_town/踩得动/件.json').read_text())['土顶'].get(顶) if 顶 else None; 集 = np.array(Image.open(R.parent / '云/art/sand_town/踩得动/图.png').convert('RGBA')).astype(float) if 掉 else None; 掉t, 狠 = 9., 0.
土们 = [np.array([int(q[k:k + 2], 16) for k in (1, 3, 5)], float) for q in json.loads((R / 'data/touch.json').read_text())['踩_缸沿' if A[0] == '缸沿' else '踩_土顶' if '踩_土顶' in json.loads((R / 'data/touch.json').read_text()) else 'x']['soil']] if 掉 and '踩_土顶' in json.loads((R / 'data/touch.json').read_text()) else [np.array(q, float) for q in ((176, 122, 88), (138, 91, 67), (111, 68, 51))]
def 扬(px0, n, dir, speed):
    if 料 == '湿' or 料 == '石' and dir: return
    c = 土色(round(px0))
    for i in range(n):
        side = dir or (1 if i % 2 == 0 else -1); px = px0 + side * rng.uniform(0, 3 if dir else 7); top = 地(round(px)); l = rng.uniform(.28, .55)
        if len(粒) < 40: 粒.append([px, top - 1., side * speed * rng.uniform(.3, 1), -rng.uniform(26, 62) * (1.25 if 料 == '石' else 1), l, 1 if 料 == '石' or i % 3 else 2, 掺(c, 雾, rng.uniform(.15, .45)), top])
台 = None                                                         # 凉沟会沉的台子（藤台一、洗衣台）：真的那套弹簧，苔长在上头跟着沉
if 料 == '板':
    import hang_sim as HS
    d_ = next(q for q in json.loads((R.parent / '云/art/sand_town/凉沟/踩上去会动/件.json').read_text())['things'] if q['name'] == {'藤台': '藤台一'}.get(A[0], A[0])); 主人 = HS.Host(); 台 = HS.Deck(d_, 主人)
def 沉(px): return HS.rnd(台.sag(px + -5440)) if 台 else 0
def 弯(px, n):
    for i in range(-n, n + 1):
        if not i: continue
        at = round(px + i * 2.2 + math.sin((px + i) * 3.7) * 1.2); j = int(at - 岸[0] - T['x']) >> 3; h = T['c'][j] if 0 <= j < len(T['c']) else ''
        if not h: continue
        c = 土色(at)
        if c[1] < c[0] * .97: continue
        old = [p for p in 苔们 if abs(p['x'] - at) < 2]
        if old:
            if old[0]['t'] > 起来[0]: old[0]['t'] = 0.
            continue
        if len(苔们) < 28: 苔们.append(dict(x=at, y=地(at), side=1 if i > 0 else -1, tall=1 + int(abs(math.sin(at * 2.31)) * 2.6), t=0., more=.8 + .5 * abs(math.sin(at * 7.13)), c=掺(c, np.array((.62, .70, .30)) * 255, .35 + .35 * abs(math.sin(at * 4.9)))))
def 压(px, v):
    弯(px, 4)
    for p in 压着:
        if abs(p['x'] - px) <= 5: p['t'] = 0.; return
    h = max(4, min(7, round(v / 45))); 压着.append(dict(x=px, half=h, ys=[地(px + i) for i in range(-h, h + 1)], t=0.))
出过 = []
def 踩(px):
    for p in 印:
        d = abs(p['x'] - px)
        if d <= HALF + 1: p['t'] = min(p['t'], .2)
        if d < APART: return
    s, l = 晒(px, 地(px)); 印.append(dict(sun=s, lit=l, x=px, ys=[地(px + i) for i in range(-HALF - 1, HALF + 2)], t=0., more=.8 + .4 * abs(math.sin(px * 12.9898)), 生=n)); 出过.append(印[-1])
def 画():
    im = 底.copy()
    def 点(px, py, c, s=1, k=1.):
        i, j = int(px - X), int(py - Y)
        if 0 <= i < 480 - s and 0 <= j < 270 - s and not 挡[j, i]: im[j:j + s, i:i + s] = 掺(im[j:j + s, i:i + s], c, k)
    if 台:
        for i in range(max(d_['x0'] + 5440 - X, 0), min(d_['x1'] + 5440 - X, 480)):
            k = 沉(i + X); j = d_['y'] - 3445 - Y
            if k > 0: im[j + k:j + k + d_['deck'][3], i] = 底[j:j + d_['deck'][3], i]; im[j:j + k, i] = 底[j - 1, i]
    for p in 印:
        age = p['t'] / p['more']; 边 = p['sun'] or 1
        if age >= 命[2]:
            for i in (-1, 0, 1): 点(p['x'] + i, p['ys'][i + HALF + 1], 暗, 1, .2)
            continue
        k = 1. if age < 命[0] else .72 if age < 命[1] else .45; lit = p['lit'] * (1. if age < 命[0] else .55 if age < 命[1] else 0.)
        for i in range(-HALF - 1, HALF + 2):
            at = i * 边 + HALF + 1
            for j in range(3):
                d, l = (坑['DARK'][j][at] + 坑['LOW'][j][at] * 低, 坑['LIT'][j][at] * lit) if p['sun'] else (坑['TOP'][j][at], 0)
                if d: 点(p['x'] + i, p['ys'][i + HALF + 1] + j, 暗, 1, min(d, .8) * k)
                if l: 点(p['x'] + i, p['ys'][i + HALF + 1] + j, 亮沿, 1, l)
    for p in 压着:
        u = p['t'] / 干; z = min(max((u - .3) / .7, 0), 1); 宽 = p['half'] * (1 - z * z * (3 - 2 * z)) + .5; k = .78 - .40 * u
        for i in range(-p['half'], p['half'] + 1):
            y_ = p['ys'][i + p['half']]; 里 = 宽 - abs(i) - abs(math.sin((p['x'] + i) * 5.7)) * 1.4
            if 里 < 0: continue
            点(p['x'] + i, y_, 湿色, 1, k * (.55 if 里 < 1 else 1))
            if 里 > 2.2: 点(p['x'] + i, y_ + 1, 湿色, 1, k * .8)
            if 里 > 4: 点(p['x'] + i, y_ + 2, 湿色, 1, k * .5)
    for p in 苔们:
        age = p['t'] / p['more']; p = {**p, 'y': p['y'] + 沉(p['x'])}
        n_ = p['tall']
        if age < 起来[0]: [点(p['x'] + j * p['side'], p['y'] - 1, p['c'] * .85) for j in range(n_)]
        elif age < 起来[2]:
            for j in range(1, max(n_ - 1, 1) + 1): 点(p['x'], p['y'] - j, p['c'] * .88)
            if n_ > 1: 点(p['x'] - (p['side'] if age < 起来[1] else 0), p['y'] - n_, p['c'])
        else: 点(p['x'], p['y'] - 1, p['c'] * .88)
    for q in 掉['hops'] if 掉 else ():
        z = (掉t - q['hop'] * .045) / (.16 + .05 * q['hop']); h = min(round(q['hop'] * min(狠, 1.3) * max(4 * z * (1 - z), 0)), q['hop']) if 0 < z < 1 else 0
        if h:
            c = q['cell']; g_ = 集[c[1]:c[1] + c[3], c[0]:c[0] + c[2]]
            for j, i in np.argwhere(g_[..., 3] > 0): 点(q['at'][0] + i, q['at'][1] + j - h, g_[j, i, :3])
    for g in 粒: 点(E.rt(g[0]), E.rt(g[1]) - g[5], g[6], g[5])
    o = E.frame(b, anim); q = np.argwhere(o[..., 3] > 127); jj = q[:, 0] + b.py - 100 + 陷 - Y; ii = q[:, 1] + b.px - 92 - X; ok = (ii >= 0) & (ii < 480) & (jj >= 0) & (jj < 270); im[jj[ok].astype(int), ii[ok].astype(int)] = o[q[ok][:, 0], q[ok][:, 1], :3]
    if 陷 and not 台:
        for l in b.legs:
            if l.st: continue
            lx = E.rt(l.tip.x)
            for i in range(-HALF, HALF + 1):
                top = 地(lx + i)
                if abs(top - l.tip.y) < 5:
                    for k in range(陷): 点(lx + i, top + k, 暗, 1, .35 if abs(i) == HALF else .6)
    return im
n = 0
for 秒, 向, 跳 in 戏:
    for _ in range(round(秒 * 60)):
        was, was_v = vx, vy; rate = 150 / (.3 if 向 else .2) * f; go = 向 * 150.; vx += max(-rate, min(rate, go - vx)); x += vx * f; b.facing = 向 or b.facing
        if 跳 and not 空: 空 = True; vy = -310.
        落 = False; g = 地(round(x)) - 1.
        if 空:
            vy += 980 * f; y += vy * f
            if y >= g and vy > 0: 空, 落, y = False, True, g
        else: y = g
        if 空: b.fly(f, V2(x, y), vy)
        else:
            if 落: b.pos = V2(x, y); b.land(was_v)
            b.walk(f, V2(x, y), vx, 向, False)
        anim += f
        掉t += f
        for p in 印: p['t'] += f
        印 = [p for p in 印 if p['t'] < 命[3] * p['more']]
        for p in 压着 + 苔们: p['t'] += f
        压着 = [p for p in 压着 if p['t'] < 干]; 苔们 = [p for p in 苔们 if p['t'] < 起来[3] * p['more']]
        for q in 粒: q[4] -= f; q[3] += G * f; q[2] -= q[2] * 2.5 * f; q[0] += q[2] * f; q[1] += q[3] * f
        粒 = [q for q in 粒 if q[4] > 0 and q[1] <= q[7]]
        if not 空:
            for p in b.landed:
                if 料 == '沙': 踩(E.rt(p.x))
                if 料 in '湿板': 弯(E.rt(p.x), 1)
            if 落 and 掉:
                掉t, 狠 = 0., min(max(was_v / 260, .25), 1.3)
                for i in range(round((7 if A[0] == '缸沿' else 14) * 狠)): 粒.append([min(max(x + rng.uniform(-22, 22), 掉['x0'] + 1), 掉['x1'] - 1), 掉['y'] + 5., rng.uniform(-3, 3), rng.uniform(0, 34), 1.1, 2 if i % 5 == 0 else 1, 土们[i % 3], 掉['y'] + 120.])
            if 落:
                if 料 == '沙': 深 = .28; [踩(E.rt(l.tip.x)) for l in b.legs if l.i % 2 == 0]
                if 料 == '湿': 压(E.rt(x), was_v)
                elif 料 == '板': 弯(E.rt(x), 4)
                elif 料 != '石' or was_v >= 200: 扬(x, round(max(2, min(7, was_v / 60)) * (.45 if 料 == '石' else 1)), 0, 24 + was_v * .08)
            elif abs(was) < 12 <= abs(vx): 扬(x - math.copysign(7, vx), 3, -math.copysign(1, vx), 26)
            elif abs(was) > 120 and abs(vx) < abs(was) - 6:
                转 += 1
                if 转 % 3 == 0: 扬(x + math.copysign(11, was), 1, math.copysign(1, was), 34)
        静 = 静 + f if abs(vx) < 4 else 0; 深 = max(深 - f, 0); 陷 = 0 if 料 != '沙' or 空 else 2 if 深 > 0 or 静 > 1.4 else 1
        if 台: 主人.me.update(x=x - 5440, y=y + 1 + 3445, vx=vx, vy=vy, ground=not 空, on=台 if not 空 else None, hit=was_v if 落 else 0., jumped=bool(跳) and 空 and vy < -290); 台.step(f); 陷 = 沉(x) if not 空 else 0
        if n % 6 == 0: F.append(画()); 数.append((x, len(印), len(粒), 落))
        n += 1
出.mkdir(parents=True, exist_ok=True); im = [Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).crop((0, 70, 480, 230)).resize((1440, 480), 0) for a in F]
pal = im[len(im) // 2].quantize(255); q = [i.quantize(palette=pal, dither=0) for i in im]; 名 = A[0] + {'noon': '', 'evening': '_晚', 'morning': '_早', 'afternoon': '_午后'}[时]; q[0].save(出 / f'{名}.gif', save_all=True, append_images=q[1:], duration=100, loop=0)
挑 = [4, 14, 22, 34, 35, 44, 66, 95]; W = Image.new('RGB', (4 * 455, 2 * 305), (20, 20, 20))
for k, i in enumerate(挑):
    i = min(i, len(F) - 1); cx = int(数[i][0] - X); l = max(0, min(390, cx - 45)); c = Image.fromarray(np.clip(F[i], 0, 255).astype(np.uint8)).crop((l, 145, l + 90, 205)).resize((450, 300), 0); W.paste(c, (k % 4 * 455, k // 4 * 305))
W.save(出 / f'{名}_格.png')
if 料 == '沙':                                                  # 身后那一串：正在走、停下、快平了、平了
    W = Image.new('RGB', (1200, 4 * 205), (20, 20, 20)); 高 = 地(X0 + 70) - Y
    for k, i in enumerate((19, 30, 50, 70)): W.paste(Image.fromarray(np.clip(F[i], 0, 255).astype(np.uint8)).crop((60, 高 - 14, 210, 高 + 11)).resize((1200, 200), 0), (0, k * 205))
    W.save(出 / f'{名}_脚印.png')
    龄 = (.2, 1., 2., 2.8, 3.3, 3.6, 4., 4.7); W = Image.new('RGB', (4 * 246, 4 * 126), (20, 20, 20))      # 坑放大 6 倍，同一个坑从新到没：上两行太阳在右，下两行在左
    for r_, 向 in enumerate((1, -1)):
        能 = [p for p in 出过 if p['sun'] == 向 and p['生'] / 6 + 5 * p['more'] * 10 < len(F) + 8 and 25 < p['x'] - X < 450]; 看坑 = max(能, key=lambda p: p['lit'] * (1 + 土色(p['x']).sum() / 765), default=None)
        if not 看坑: continue
        for n_, 秒 in enumerate(龄): k = min(int((看坑['生'] + 秒 * 看坑['more'] * 60) / 6) + 1, len(F) - 1); W.paste(Image.fromarray(np.clip(F[k], 0, 255).astype(np.uint8)).crop((int(看坑['x'] - X) - 20, int(看坑['ys'][3]) - Y - 10, int(看坑['x'] - X) + 20, int(看坑['ys'][3]) - Y + 10)).resize((240, 120), 0), (n_ % 4 * 246, (r_ * 2 + n_ // 4) * 126))
    W.save(出 / f'{名}_坑6倍.png')
print(len(F), '格；脚印最多', max(k[1] for k in 数), '沙粒最多', max(k[2] for k in 数), '停住 3 秒以后还有', 数[-1][1:3])
