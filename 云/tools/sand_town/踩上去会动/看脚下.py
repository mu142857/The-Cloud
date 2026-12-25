"""脚下的沙、土、石，看样子：后头是真的那一屏（tools/town_map.py），主角的身子和触手跑的是真的 hero_body.gd（门/主角推算/emu.py），脚印和沙粒照抄 cloud_steam/scripts/underfoot.gd，改一边要改另一边。
python3 -B 看脚下.py 沙|土|石|坡 出哪儿 [--时段 evening]      出 <哪种>.gif（3 倍）和 <哪种>_格.png（挑几格并排，5 倍，只看脚边）"""
import sys, os, json, math, random, subprocess, tempfile; sys.dont_write_bytecode = True
from pathlib import Path
H = Path(__file__).resolve(); R = H.parents[4] / 'cloud_steam'; sys.path[:0] = [str(R / 'tools'), str(H.parents[1] / '门/主角推算')]
A = sys.argv[1:]; 出 = Path(A[1]).resolve(); 时 = A[A.index('--时段') + 1] if '--时段' in A else 'noon'; os.chdir(R)
import numpy as np; from PIL import Image; import fresh, emu as E; from gd2py import V2, L as GL
场 = {'沙': ('sand_ganji', 0, 60, '沙'), '土': ('sand_huaishu', 1, 20, '土'), '石': ('sand_ji_s2', 4, 40, '石'), '坡': ('sand_qu_s2', 2, 30, '沙')}[A[0]]
块, 第几, 起, 料 = 场; 岸 = next(b['at'] for b in fresh.blocks(True) if b['id'] == 块); 路 = fresh.walk(块, True)['paths'][第几]; T = json.loads((R / 'data/ground_new.json').read_text())['paths'][f'{块}#{第几}']
pts = sorted(路['points']); INF = 1e9; f = 1 / 60
def 地(x):                                                       # ground.gd：路 + 每一列差几格（世界坐标）
    u = x - 岸[0]; i = int(u - T['x'])
    return round(float(np.interp(u, [p[0] for p in pts], [p[1] for p in pts]))) + (T['d'][i] if 0 <= i < len(T['d']) else 0) + 岸[1]
def 土色(x): i = int(x - 岸[0] - T['x']) >> 3; c = T['c'][i] if 0 <= i < len(T['c']) else ''; return np.array([int(c[k:k + 2], 16) for k in (0, 2, 4)], float) if c else np.array((204, 158, 117.))
暗, 雾 = np.array((.25, .10, .09)) * 255, np.array((.96, .86, .72)) * 255; 掺 = lambda a, b, k: a + (b - a) * k
HALF, 命, APART, G = 2, (1.5, 3., 4.4), 11, 420.
X0 = 岸[0] + pts[0][0] + 起; X, Y = int(X0 - 60), int(地(X0) - 190)
with tempfile.TemporaryDirectory() as t: subprocess.run([sys.executable, '-B', 'tools/town_map.py', '屏', str(X), str(Y), t + '/a.png', '--newlook', '--时段', 时], stdout=subprocess.DEVNULL, check=True); 底 = np.array(Image.open(t + '/a.png').convert('RGB')).astype(float)
print('屏', 底.shape)
b = E.g['Body'](); b.ground_x = int(X0) - 300; b.ground = GL([地(b.ground_x + i) for i in range(1100)]); b.facing = 1; b.put(V2(X0, 地(X0) - 1)); rng = random.Random(3)
x, y, vx, vy, 空, 蓄 = float(X0), 地(X0) - 1., 0., 0., False, 0.; 印, 粒 = [], []; 陷 = 深 = 静 = 0; 转 = 0; anim = 0.; F, 数 = [], []
# 做什么：[几秒, 往哪边, 跳不跳]
戏 = [(.8, 0, 0), (1.0, 1, 0), (.6, 0, 0), (.3, 1, 0), (.1, 1, 1), (.65, 1, 0), (2.2, 0, 0), (.7, -1, 0), (4.2, 0, 0)]
def 扬(px0, n, dir, speed):
    if 料 == '石' and dir: return
    c = 土色(round(px0))
    for i in range(n):
        side = dir or (1 if i % 2 == 0 else -1); px = px0 + side * rng.uniform(0, 3 if dir else 7); top = 地(round(px)); l = rng.uniform(.28, .55)
        if len(粒) < 40: 粒.append([px, top - 1., side * speed * rng.uniform(.3, 1), -rng.uniform(26, 62) * (1.25 if 料 == '石' else 1), l, 1 if 料 == '石' or i % 3 else 2, 掺(c, 雾, rng.uniform(.15, .45)), top])
def 踩(px):
    for p in 印:
        d = abs(p['x'] - px)
        if d <= HALF + 1: p['t'] = min(p['t'], .2)
        if d < APART: return
    印.append(dict(x=px, ys=[地(px + i) for i in range(-HALF - 1, HALF + 2)], t=0., more=.8 + .4 * abs(math.sin(px * 12.9898))))
def 画():
    im = 底.copy()
    def 点(px, py, c, s=1, k=1.):
        i, j = int(px - X), int(py - Y)
        if 0 <= i < 480 - s and 0 <= j < 270 - s: im[j:j + s, i:i + s] = 掺(im[j:j + s, i:i + s], c, k)
    for p in 印:
        age = p['t'] / p['more']; w = HALF if age < 命[1] else HALF - 1; k = .34 if age < 命[0] else .24 if age < 命[1] else .13
        for i in range(-w, w + 1):
            点(p['x'] + i, p['ys'][i + HALF + 1], 暗, 1, k * (.6 if abs(i) == w else 1))
            if age < 命[0] and abs(i) < w: 点(p['x'] + i, p['ys'][i + HALF + 1] + 1, 暗, 1, k * .55)
        if age < 命[0]: 点(p['x'] - w - 1, p['ys'][0] - 1, 雾, 1, .30); 点(p['x'] + w + 1, p['ys'][-1] - 1, 暗, 1, .15)
    for g in 粒: 点(E.rt(g[0]), E.rt(g[1]) - g[5], g[6], g[5])
    o = E.frame(b, anim); q = np.argwhere(o[..., 3] > 127); jj = q[:, 0] + b.py - 100 + 陷 - Y; ii = q[:, 1] + b.px - 92 - X; ok = (ii >= 0) & (ii < 480) & (jj >= 0) & (jj < 270); im[jj[ok].astype(int), ii[ok].astype(int)] = o[q[ok][:, 0], q[ok][:, 1], :3]
    if 陷:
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
        for p in 印: p['t'] += f
        印 = [p for p in 印 if p['t'] < 命[2] * p['more']]
        for q in 粒: q[4] -= f; q[3] += G * f; q[2] -= q[2] * 2.5 * f; q[0] += q[2] * f; q[1] += q[3] * f
        粒 = [q for q in 粒 if q[4] > 0 and q[1] <= q[7]]
        if not 空:
            for p in b.landed:
                if 料 == '沙': 踩(E.rt(p.x))
            if 落:
                if 料 == '沙': 深 = .28; [踩(E.rt(l.tip.x)) for l in b.legs if l.i % 2 == 0]
                if 料 != '石' or was_v >= 200: 扬(x, round(max(2, min(7, was_v / 60)) * (.45 if 料 == '石' else 1)), 0, 24 + was_v * .08)
            elif abs(was) < 12 <= abs(vx): 扬(x - math.copysign(7, vx), 3, -math.copysign(1, vx), 26)
            elif abs(was) > 120 and abs(vx) < abs(was) - 6:
                转 += 1
                if 转 % 3 == 0: 扬(x + math.copysign(11, was), 1, math.copysign(1, was), 34)
        静 = 静 + f if abs(vx) < 4 else 0; 深 = max(深 - f, 0); 陷 = 0 if 料 != '沙' or 空 else 2 if 深 > 0 or 静 > 1.4 else 1
        if n % 6 == 0: F.append(画()); 数.append((x, len(印), len(粒), 落))
        n += 1
出.mkdir(parents=True, exist_ok=True); im = [Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).crop((0, 70, 480, 230)).resize((1440, 480), 0) for a in F]
pal = im[len(im) // 2].quantize(255); q = [i.quantize(palette=pal, dither=0) for i in im]; 名 = A[0] + ('' if 时 == 'noon' else '_晚'); q[0].save(出 / f'{名}.gif', save_all=True, append_images=q[1:], duration=100, loop=0)
挑 = [4, 14, 22, 34, 35, 44, 66, 95]; W = Image.new('RGB', (4 * 455, 2 * 305), (20, 20, 20))
for k, i in enumerate(挑):
    i = min(i, len(F) - 1); cx = int(数[i][0] - X); l = max(0, min(390, cx - 45)); c = Image.fromarray(np.clip(F[i], 0, 255).astype(np.uint8)).crop((l, 145, l + 90, 205)).resize((450, 300), 0); W.paste(c, (k % 4 * 455, k // 4 * 305))
W.save(出 / f'{名}_格.png')
if 料 == '沙':                                                  # 身后那一串：刚停下、停两秒、快平了
    W = Image.new('RGB', (1210, 3 * 205), (20, 20, 20)); cx = int(X0 - X)
    for k, i in enumerate((17, 50, 70)): W.paste(Image.fromarray(np.clip(F[i], 0, 255).astype(np.uint8)).crop((cx - 20, 170, cx + 222, 211)).resize((1210, 205), 0), (0, k * 205))
    W.save(出 / f'{名}_脚印.png')
print(len(F), '格；脚印最多', max(k[1] for k in 数), '沙粒最多', max(k[2] for k in 数), '停住 3 秒以后还有', 数[-1][1:3])
