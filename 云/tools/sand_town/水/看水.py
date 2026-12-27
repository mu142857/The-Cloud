"""她和水，看样子：后头是真的那一屏，主角跑的是真的 hero_body.gd（门/主角推算/emu.py），水珠、湿脚印、水圈、倒影照抄 云/planets/scripts/wet.gd 和 sun_dip.gdshader，改一边要改另一边。
python3 -B 看水.py 水帘|水帘_罐|渠_窄|泉眼|旧渠口|水窖|暗渠|出盆 出哪儿      出 <名>.gif（2 倍）和 <名>_格.png（挑六格，4 倍，跟着她）；加 --改前 = 没有这些的时候。后头的水照十拍一换；水窖、暗渠后头是定的"""
import sys, os, json, math, random, subprocess, tempfile; sys.dont_write_bytecode = True
from pathlib import Path
H = Path(__file__).resolve(); R = H.parents[4] / '云/planets'; sys.path[:0] = [str(R / 'tools'), str(H.parents[1] / '门/主角推算')]
A = sys.argv[1:]; 出 = Path(A[1]).resolve(); os.chdir(R)
import numpy as np; from PIL import Image; import fresh, emu as E; from gd2py import V2, L as GL
D = json.loads((R / 'data/wet.json').read_text()); 线 = D['水面'][0]['线']; 渠高 = lambda x: int(np.interp(x, [p[0] for p in 线], [p[1] for p in 线])) - 10; AX, AY = 5440, -3445; f = 1 / 60; rng = random.Random(5); INF = 1e9; rd = lambda v: math.floor(v + .5)
# 从哪起（世界坐标）、镜头左上角、做什么 [几秒, 往哪边, 跳不跳]、一上来多湿
场 = {'水帘': (AX + 1090, AY + 2026, AX + 940, AY + 1830, [(.3, 0, 0), (.55, 1, 0), (1.6, 0, 0), (.75, -1, 0), (2.2, 0, 0)], 0.),
      '泉眼': (AX + 1010, AY + 2231, AX + 930, AY + 2070, [(.2, 0, 0), (1.25, 1, 0), (.3, 0, 0), (.6, 1, 0), (2.4, 0, 0)], 0.),
      '旧渠口': (AX + 660, AY + 2235, AX + 540, AY + 2070, [(.3, 0, 0), (.7, 1, 0), (.8, 0, 0), (.9, 1, 0), (1.8, 0, 0)], 0.),
      '水窖': (7660, 1189, 7590, 1010, [(.6, 0, 0), (.8, 1, 0), (.1, 1, 1), (.6, 1, 0), (1.6, 0, 0), (.6, 1, 0), (.8, 0, 0)], 0.),
      '暗渠': (1500, -1125, 1400, -1290, [(.4, 0, 0), (.4, 1, 0), (.1, 1, 1), (.55, 1, 0), (1.6, 0, 0)], 0.),
      '水帘_罐': (AX + 1166, AY + 2026, AX + 940, AY + 1830, [(3.2, 0, 0)], 0.),
      '渠_窄': (int(os.environ.get('AT', 3120)), 0, 0, 0, [(.4, 0, 0), (1.2, 1, 0), (.1, 1, 1), (.6, 1, 0), (.8, 0, 0)], 0.),
      '出盆': (2010, -1130, 1880, -1290, [(.4, 0, 0), (1.1, 1, 0), (2.6, 0, 0)], .7)}[A[0]]
旧 = '--改前' in A; X0, Y0, X, Y, 戏, wet = 场; Y0 = Y0 or 渠高(X0); X = X or X0 - 90; Y = Y or Y0 - 165; 变 = A[0] == '水帘_罐'; above = 0.; 沟 = X0 > AX and Y0 < 0; DARK, INK = np.array((.10, .06, .05)) * 255, [np.array((150, 190, 168.)), np.array((226, 236, 206.))]
路 = []                                                          # 每一列地面（和 underfoot.gd 的 _top 一样：路 + ground 那几格）
GN = json.loads((R / 'data/ground_new.json').read_text())['paths']
for b_ in fresh.blocks(True):
    for i, p in enumerate(fresh.walk(b_['id'], True)['paths']):
        if p['kind'] in ('lift', 'ladder'): continue
        q = sorted(p['points']); 路.append((b_['at'], [a for a, _ in q], [c for _, c in q], GN.get(f"{b_['id']}#{i}")))
def 地(x, near):
    best = INF
    for (ax, ay), xs, ys, t in 路:
        u = x - ax
        if xs[0] <= u <= xs[-1]:
            v = float(np.interp(u, xs, ys)); i = int(u - t['x']) if t else -1; v = round(v) + ay + (t['d'][i] if t and 0 <= i < len(t['d']) else 0)
            if abs(v - near) < abs(best - near): best = v
    return best
def 水面(x, y):
    for w in D['水面']:
        l = w['线']
        if l[0][0] <= x <= l[-1][0]:
            v = float(np.interp(x, [p[0] for p in l], [p[1] for p in l])) - w.get('高', 0)
            if -4 < v - y < 18: return v
    return INF
def 屏(k):
    with tempfile.TemporaryDirectory() as t:
        c = [sys.executable, '-B', 'tools/lianggou_look.py', t + '/a.png', str(X - AX), str(Y - AY), '--秒', str(k / 10)] if 沟 else [sys.executable, '-B', 'tools/town_map.py', '屏', str(X), str(Y), t + '/a.png', '--newlook']
        subprocess.run(c, check=True, stdout=subprocess.DEVNULL); return np.array(Image.open(t + '/a.png').convert('RGB')).astype(float)
底们 = [屏(k) for k in range(12 if 沟 else 1)]
圈 = np.array(Image.open(R / 'art/newlook/lianggou/水圈.png').convert('RGBA')).astype(float)
# ---------------- 倒影：sun_dip.gdshader
fr = lambda v: v - np.floor(v)
def spot(ix, iy, s): return fr(np.sin((ix % 64) * 12.9898 + (iy % 64) * 78.233 + s) * 43758.5453) * 2 - 1
def blob(x, y, sx, sy, s):
    gx, gy = x / sx, y / sy; ix, iy = np.floor(gx), np.floor(gy); u, v = gx - ix, gy - iy; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (spot(ix, iy, s) * (1 - u) + spot(ix + 1, iy, s) * u) * (1 - v) + (spot(ix, iy + 1, s) * (1 - u) + spot(ix + 1, iy + 1, s) * u) * v
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
def 水色(c, k):
    c = c / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92); q = np.cbrt(c @ M1.T) @ M2.T
    q[:, 0] = .165 + np.maximum(np.minimum(q[:, 0], .8) * .92 - .17, 0) * (.70 - .004 * k); q[:, 1] = q[:, 1] * .72 - .039 * .28; q[:, 2] = q[:, 2] * .72 + .008 * .28
    l = (q @ np.linalg.inv(M2).T) ** 3; c = np.clip(l @ np.linalg.inv(M1).T, 0, 1); return np.where(c > .0031308, 1.055 * c ** (1 / 2.4) - .055, c * 12.92) * 255
镜 = D['倒影']['窖'] if A[0] == '水窖' else D['倒影']['道']['shut'] if A[0] == '旧渠口' else None
暗 = [dict(图=[f'art/sun/taowa_sand_qu_x{k}_水.png'], 框=json.loads((R / 'art/sun/sheets.json').read_text())[f'taowa_sand_qu_x{k}_水'], 毫秒=100) for k in (1, 2, 3, 4)] if A[0] in ('暗渠', '出盆', '渠_窄') else []      # 渠水的归 sun.gd：同一个着色器，一块一张遮罩
罩 = [np.array(Image.open(R / p.replace('res://planets/', ''))) for p in 镜['图']] if 镜 else []
def 照(im, o, px, py, up, beat, 镜=镜, 罩=罩):
    if not 镜:
        for q in 暗: 照(im, o, px, py, up, beat, q, [np.array(Image.open(R / q['图'][0]))])
        return
    if 旧 and not 暗: return
    beat = 镜['格'][beat % len(镜['格'])] if '格' in 镜 else int(beat * 100 / 镜['毫秒']) % 8
    top = 水面(px, py)
    if top == INF: return
    bx, by, bw, bh = 镜['框']; m = 罩[beat // 8]; half = 104; fr_ = beat % 8
    gx, gy = np.meshgrid(np.arange(X, X + 480), np.arange(Y, Y + 270)); ux = gx - px; k = np.floor(gy + .5 - top + .01)
    ok = (np.abs(ux) < half) & (k >= 1) & (k < 48) & (gx >= bx) & (gx < bx + bw) & (gy >= by) & (gy < by + bh)
    j, i = np.nonzero(ok); g, h, k, ux = gx[j, i], gy[j, i], k[j, i], ux[j, i]; w = (m[h - by, g - bx] >> fr_) & 1; s = w == 1; j, i, g, h, k, ux = (v[s] for v in (j, i, g, h, k, ux))
    nx, ny = g + 2. * fr_, np.floor(np.sqrt(k * 5)) * 7.3; amp = .6 + k * .075
    xx = ux + np.floor(amp * 2 * blob(nx, ny, 26, 5, 1) + amp * blob(nx, ny, 9, 5, 2) + .5); qx = (92 + xx).astype(int); qy = (99 + up - np.floor(k * 1.95 - 1.2 * blob(nx, ny, 15, 5, 3) + .5)).astype(int)
    s = (qx >= 0) & (qy >= 0) & (qx < o.shape[1]) & (qy < o.shape[0]); s[s] &= o[qy[s], qx[s], 3] > 127
    if s.any(): im[j[s], i[s]] = 水色(o[qy[s], qx[s], :3], k[s][:, None][:, 0])
# ---------------- wet.gd
珠, 环, 印, 盆 = [], [], [], []; 该 = {}; 下回 = 0.; 数 = dict(珠=0, 环=0, 印=0)
def 抛(x, y, vx, vy, low, on='地', c=INK[0]):
    global 珠
    if len(珠) >= 48: return
    if low == INF:
        w = 水面(px, py) if not 空 else INF
        if w != INF and rng.random() < .36: low, on = w + rng.uniform(5, 11), '水'
        else: low = 地(x, y + 8)
    珠.append([x, y, vx, vy, low, on, c])
def 记(x, half, k, life):
    if 空: return
    ys = [地(x + i, py) for i in range(-half, half + 1)]
    if max(ys) > 1e8: return
    同 = [m for m in 印 if (m['half'] == 0) == (half == 0)]
    if len(同) >= (12 if half == 0 else 16): 印.remove(同[0])
    印.append(dict(x=x, ys=ys, half=half, t=0., life=life, k=k))
def 踩(x):
    if wet < .08: return
    for m in 印:
        if m['half'] == 0 or abs(m['x'] - x) >= 9: continue
        if abs(m['x'] - x) < 3: m['t'] = min(m['t'], .3)
        return
    记(x, 4 if wet > .45 else 3, min(max(.4 + wet * .5, 0), .75), 2.6 + 4 * wet)
罐 = np.zeros((150, 184, 4)); 顶 = [INF] * 184
if 变:
    c = np.array(Image.open(R / 'art/newlook/areas/sand_huaishu/props/水缸_细高.png').convert('RGBA')); h, w = c.shape[:2]; 罐[100 - h:100, 92 - w // 2:92 - w // 2 + w] = c; 顶 = [int(np.argmax(v)) if v.any() else INF for v in (罐[..., 3] > 127).T]
def 走水(dt):
    global wet, above, 下回, 珠, 环, 印, 盆
    for i, q in enumerate(D['淋']):
        if py < q['上'] + 8 or py - 62 > q['下']: continue
        for x in q['列']:
            dx = x - px
            if abs(dx) > (48 if 变 else 16): continue
            打 = py - 100 + 顶[rd(dx) + 92] if 变 else py - 62 + (0 if abs(dx) <= 8 else 11)
            if 打 > 1e8: continue
            该[i, x] = 该.get((i, x), 0) - dt
            if 该[i, x] > 0: continue
            该[i, x] = q['隔'] * rng.uniform(.6, 1.4); top = max(打, q['上'])
            for _ in range(rng.randint(2, 3)): 抛(x, top, rng.uniform(-1, 1) * 34 + min(max(dx, -16), 16) * 1.2, -rng.uniform(18, 52), py)
            wet = min(wet + q['湿'], 1); above = min(above + .25, 1)
    wet = max(wet - dt / 14, 0); above = max(above - dt / 5, 0); 下回 -= dt
    if wet >= .05 and 下回 <= 0 and not 变:
        下回 = (.85 + (.10 - .85) * math.sqrt(wet)) * rng.uniform(.6, 1.4)
        if above > .1 and rng.random() < .4: 抛(px + rng.choice((-1, 1)) * rng.uniform(13, 16), py - 49, vx * .25, 0, INF)
        else: 抛(px + rng.uniform(-15, 15), py - rng.uniform(5, 15), vx * .3, 0, INF)
    for q in 珠:
        q[3] += 420 * dt; q[2] -= q[2] * 1.6 * dt; q[0] += q[2] * dt; q[1] += q[3] * dt
        if q[1] < q[4]: continue
        if q[5] == '地':
            if not any(abs(m['x'] - round(q[0])) <= m['half'] and abs(m['ys'][0] - q[4]) < 6 for m in 印): 记(round(q[0]), 0, .5, 2.4)
        elif len(环) < 14: 环.append([q[0], q[4], 0., 5 if q[5] == '渣' else 4, .8])
    珠 = [q for q in 珠 if q[1] < q[4]]
    for r in 环: r[2] += dt
    环 = [r for r in 环 if r[2] < (r[3] + 1) * .09]
    for m in 印: m['t'] += dt
    印 = [m for m in 印 if m['t'] < m['life']]
    for q in 盆: q[1] += dt
    盆 = [q for q in 盆 if q[1] < 1.6]; 数.update(珠=max(数['珠'], len(珠)), 环=max(数['环'], len(环)), 印=max(数['印'], len(印)))
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(max((v - a) / (b - a), 0), 1))
def 画(拍):
    im = 底们[拍 % len(底们)].copy(); o = 罐 if 变 else E.frame(b, anim).astype(float)
    def 点(x, y, c, k=1., w=1, h=1):
        i, j = int(x) - X, int(y) - Y; a = im[max(j, 0):max(j + h, 0), max(i, 0):max(i + w, 0)]; a[:] = a + (c - a) * k
    g = 地(b.px, py); up = max(rd(g) - b.py, 0) if g < 1e8 else 0; 照(im, o, b.px, b.py + up, up, 拍)
    w = next(w for w in D['水面'] if (w['名'] == '凉沟') == 沟 and w['线'][0][0] <= px <= w["线"][-1][0])
    for r in 环:
        色调 = np.ones(3) if r[0] > w.get('亮从', INF) else np.array(w['圈']); c = int(r[2] / .09); left = 1 - r[2] / ((r[3] + 1) * .09); a = 圈[c * 16:c * 16 + 16]
        for j, i in np.argwhere(a[..., 3] > 0): 点(rd(r[0] - 26) + i, rd(r[1] - 7) + j, a[j, i, :3] * 色调, r[4] * min(left * 2.5, 1) * a[j, i, 3] / 255)
    for m in 印:
        u = m['t'] / m['life']; wide = m['half'] * (1 - ss(.45, 1, u)) + .5; k = m['k'] * (1 - ss(.35, 1, u))
        for i in range(-m['half'], m['half'] + 1):
            inn = wide - abs(i) + .4 - abs(math.sin((m['x'] + i) * 5.7)) * .9
            if inn < 0: continue
            点(m['x'] + i, m['ys'][i + m['half']], DARK, k)
            if inn > 1.2: 点(m['x'] + i, m['ys'][i + m['half']] + 1, DARK, k * .7)
    for q in 盆:
        B = D['盆'][0]; mid, half = (B[0] + B[1]) / 2, (B[1] - B[0]) / 2 - 1; z = q[1] * 26 % (2 * half); far = min(z, 2 * half - z); k = q[2] * math.exp(-q[1] * 2.2)
        for s in (-1, 1): 点(rd(mid + s * far) - 1, B[2] - (1 if k > .45 else 0), INK[1], k, 3)
    q = np.argwhere(o[..., 3] > 127); jj, ii = q[:, 0] + b.py - 100 - Y, q[:, 1] + b.px - 92 - X; ok = (ii >= 0) & (ii < 480) & (jj >= 0) & (jj < 270); im[jj[ok].astype(int), ii[ok].astype(int)] = o[q[ok][:, 0], q[ok][:, 1], :3]
    for q in 珠:
        if q[5] == '渣': 点(rd(q[0]), rd(q[1]) - 1, q[6]); continue
        h = int(min(max(rd(q[3] * .016), 1), 4)); 点(rd(q[0]), rd(q[1]) - h, q[6], .85, 1, h); 点(rd(q[0]), rd(q[1]) - 1, INK[1])
    return im
b = E.g['Body'](); b.ground_x = int(X0) - 400; near = Y0; col = []
for i in range(1100): v = 地(b.ground_x + i, near); near = v if v < 1e8 and abs(v - near) < 14 else near; col.append(near)
b.ground = GL(col); 高 = lambda x: col[int(min(max(rd(x) - b.ground_x, 0), 1099))]
x, y, vx, vy, 空 = float(X0), 高(X0) - 1., 0., 0., False; b.facing = 1; b.put(V2(x, y)); px, py, anim, n, F, 位 = x, y + 1, 0., 0, [], []
for 秒, 向, 跳 in 戏:
    for _ in range(round(秒 * 60)):
        v0 = vy; rate = 150 / (.3 if 向 else .2) * f; vx += max(-rate, min(rate, 向 * 150. - vx)); x += vx * f; b.facing = 向 or b.facing; 落 = False; g = 高(x) - 1.
        if 跳 and not 空: 空 = True; vy = -310.
        if 空:
            vy += 980 * f; y += vy * f
            if y >= g and vy > 0: 空, 落, y = False, True, g
        else: y = g
        if 空: b.fly(f, V2(x, y), vy)
        else:
            if 落: b.pos = V2(x, y); b.land(v0)
            b.walk(f, V2(x, y), vx, 向, False)
        px, py = x, y + 1; anim += f
        if not 空:
            for p in b.landed: 踩(E.rt(p.x))
        if 落 and v0 > 130:
            w = 水面(px, py)
            if w != INF and w > py - 1:
                for i in range(max(1, min(3, int(v0 / 110)))): s = 1 if i % 2 == 0 else -1; 抛(px + s * rng.uniform(4, 14), py + 1, s * rng.uniform(4, 16), -rng.uniform(12, 34), w + rng.uniform(4, 9), '渣', np.array((120, 84, 66.)))
            if abs((D['盆'][0][0] + D['盆'][0][1]) / 2 - px) < 60 and abs(D['盆'][0][2] - py) < 40: 盆.append([0, 0., min(max(v0 / 260, .4), 1)])
        if not 旧: 走水(f)
        if n % 6 == 0: F.append(画(n // 6)); 位.append((px, py))
        n += 1
A[0] += '_改前' if 旧 else ''; 出.mkdir(parents=True, exist_ok=True); im = [Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)) for a in F]; big = [i.resize((960, 540), 0) for i in im]
pal = big[len(big) // 2].quantize(255); q = [i.quantize(palette=pal, dither=0) for i in big]; q[0].save(出 / f'{A[0]}.gif', save_all=True, append_images=q[1:], duration=100, loop=0)
W = Image.new('RGB', (3 * 485, 2 * 445), (20, 20, 20))
for k in range(6):
    i = min(int((k + .7) * len(F) / 6), len(F) - 1); l, t = max(0, min(360, int(位[i][0] - X) - 60)), max(0, min(160, int(位[i][1] - Y) - 74)); W.paste(im[i].crop((l, t, l + 120, t + 110)).resize((480, 440), 0), (k % 3 * 485, k // 3 * 445))
W.save(出 / f'{A[0]}_格.png'); print(A[0], len(F), '格', 数, '最后还湿', round(wet, 2))
