"""东崖风筝：按住放线、松手。和 副本_难处改三处/nook.gd 一套算法，数从脚本里读。底图是拼好的一屏（没有人）。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/每样东西谁要/风筝动图.py 底图.png nook.gd 出.gif 出静图.png"""
import json, math, re, sys
from pathlib import Path
from PIL import Image
底, src = Image.open(sys.argv[1]).convert('RGBA'), Path(sys.argv[2]).read_text(); O = (7630, -2950)
数 = lambda n: float(re.search(rf'const {n} := ([\d.]+)', src)[1]); 对 = lambda n: json.loads(re.search(rf'const {n} := (\[.*?\])', src)[1])
GO, PACE, LOSE, HOP = map(数, ('GO', 'PACE', 'LOSE', 'HOP')); TAUT, HARD, EASY = (对(n)[0] for n in ('TAUT', 'HARD', 'EASY'))
Q = json.load(open('data/nooks.json'))['kite']; W = json.load(open('data/wind.json')); LINE = (150, 112, 72); BELLY, SAG = (1.7, .6), (.55, 1.)
图 = {n: Image.open(f'art/newlook/nooks/风筝_{n}.png').convert('RGBA') for n in ('桩', '叶子', '起来', '飞')}
st = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(max(0, min(1, (x - a) / (b - a))))
def gust(c):
    odd = lambda k: (lambda h: h - math.floor(h))(abs(math.sin(k * 78.233 + 1.3)) * 43758.5); u = c + 50; k = math.floor(u / W['隔']); a = (u - k * W['隔'] - odd(k) * W['晚']) / W['长']
    return 0 if a <= 0 or a >= 1 else math.sin(a * math.pi) ** 2 * (.55 + .45 * odd(k)) * (1 if k % 2 == 0 else W['小阵'])
def 点(im, x, y, c, w=1, h=1):
    x, y = round(x) - O[0], round(y) - O[1]
    if 0 <= x < 480 and 0 <= y < 270: im.paste((*c, 255), (x, y, x + w, y + h))
def 贴(im, q, x, y): im.paste(q, (round(x) - O[0], round(y) - O[1]), q)
def 线(im, a, b, s, keep=lambda y: True):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 1.15) + 2
    for i in range(n + 1):
        u = i / n; x, y = (a[j] + (b[j] - a[j]) * u + s[j] * 4 * u * (1 - u) for j in (0, 1))
        if keep(y): 点(im, x, y, LINE)
def 帧():
    """按法：头一阵按到底松手；第二阵按住，风最大的时候松早了，掉一截，再按"""
    out, hop, hv, stir, notch, lull, rise, grip = 0., 0., 0., 9., 9., 0., -1., False; dt = 1 / 60; 帧数 = 0; t = 0.; 起 = None; 阵 = 0; 上 = 0; 掉过 = False; 早 = 0.
    while t < 24:
        G = gust(t + 9.5); blow = G >= TAUT
        if blow and not 上: 阵 += 1; stir = 0
        上 = blow; want = blow and rise < 0
        if 阵 == 2 and G > HARD and not 掉过 and out > 5.2: 掉过 = True; 早 = .5
        if 早 > 0: want = False; 早 -= dt
        if grip and not want and G > EASY and out > 0 and rise < 0: out = max(math.floor(out) - 1, 0); stir = 0
        grip = want; lull = 0 if blow else lull + dt; was = int(out)
        if grip and blow: out += dt / PACE * (1.33 if G > HARD else 1)
        if int(out) > was: notch = 0; stir = 0
        if out >= GO and rise < 0: rise = 0.
        hv += ((math.floor(out) - hop) * 260 - 15 * hv) * dt; hop += hv * dt; stir += dt; notch += dt; t += dt
        if rise >= 0: rise += dt
        if round(t * 60) % 5 == 0: yield t, out, hop, stir, notch, rise, grip, G
        if rise > 2.8: return
def 画(t, out, hop, stir, notch, rise, grip, G):
    im = 底.copy(); d, tie = Q['down'], Q['tie']; 姿 = max(0, min(2, int(hop / 3 + .1))); up = -round(hop * HOP); cut = Q['leaf_line']; 绷 = min(1, G / TAUT) ** 2
    if rise < 0:
        b = (d[0] + Q['down_tie'][姿][0], d[1] + Q['down_tie'][姿][1] + up); sl = 15 * (1 - 绷) + 1; s = [sl * BELLY[0], sl * BELLY[1]]
        if grip and G > HARD: s[0] += .9 if int(t * 30) % 2 == 0 else -.9
        贴(im, 图['起来'].crop((200 * 姿, 0, 200 * 姿 + 200, 128)), d[0], d[1] + up); 线(im, tie, b, s, lambda y: y >= cut)
    贴(im, 图['叶子'].crop((116 * (1 + int(stir / .1)) if stir < .3 else 0, 0, 116 * (1 + int(stir / .1)) + 116 if stir < .3 else 116, 66)), *Q['leaf'])
    贴(im, 图['桩'], *Q['stake'])
    if rise < 0:
        线(im, tie, b, s, lambda y: y < cut)
        for i in range(math.ceil((GO - out) / 2)): 点(im, tie[0] - 5 + i % 2, Q['y'] - 1 - i, LINE if i % 2 == 0 else tuple(int(v * .7) for v in LINE), 10 - i % 2 * 2)
        if notch < .45:
            u = notch / .45; x, y = (round(tie[j] + (b[j] - tie[j]) * u + s[j] * 4 * u * (1 - u)) for j in (0, 1))
            if y < cut: 点(im, x - 1, y - 1, tuple(int(v + (255 - v) * .25) for v in LINE), 3, 3)
    else:
        last = (d[0] + Q['down_tie'][3][0], d[1] + Q['down_tie'][3][1] - round(GO * HOP)); k = st(0, 1, max(0, min(1, (rise - .16) / Q['rise']))); by = Q['by']; w = math.tau * t / Q['swing'][2]
        ho = (Q['fly'][0] + Q['swing'][0] * math.sin(w), Q['fly'][1] + Q['swing'][1] * math.sin(2 * w)); m = lambda a, b, k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); at = m(m(last, by, k), m(by, ho, k), k)
        线(im, tie, at, (2 * SAG[0], 2 * SAG[1]))
        if rise < .16: 贴(im, 图['起来'].crop((600, 0, 800, 128)), d[0], d[1] - round(GO * HOP))
        else: c = int(t / (.13 if rise > 3 else .08)) % 8; 贴(im, 图['飞'].crop((150 * c, 0, 150 * c + 150, 112)), at[0] - Q['fly_tie'][0], at[1] - Q['fly_tie'][1])
    # 她不画，桩边上标一下按着没有
    if grip: 点(im, Q['stand'] - 1, Q['y'] - 36, (240, 214, 150), 4, 4)
    return im.convert('RGB')
if __name__ == '__main__':
    F = list(帧()); fs = [画(*q) for q in F]; 切 = [f.crop((90, 0, 400, 270)).resize((620, 540), 0) for f in fs]; print(len(F), '格', round(F[-1][0], 1), '秒')
    色 = Image.new('RGB', (620, 1620)); [色.paste(切[j], (0, i * 540)) for i, j in enumerate((3, len(切) // 2, len(切) - 5))]; 色 = 色.quantize(96); g = [f.quantize(palette=色, dither=0) for f in 切]
    g[0].save(sys.argv[3], save_all=True, append_images=g[1:], duration=83, loop=0, disposal=1); print(Path(sys.argv[3]).stat().st_size // 1024, 'KB')
    pick = [next(i for i, q in enumerate(F) if q[1] >= n) for n in (0, 1.1, 3.2, 5.2)]; pick += [next(i for i in range(1, len(F)) if F[i][1] < F[i - 1][1]) + 1, next(i for i, q in enumerate(F) if q[5] > .1), next(i for i, q in enumerate(F) if q[5] > 1.6), len(F) - 1]
    o = Image.new('RGB', (4 * 372, 2 * 326)); [o.paste(fs[i].crop((90, 0, 400, 270)).resize((370, 322), 0), (k % 4 * 372, k // 4 * 326)) for k, i in enumerate(pick)]; o.save(sys.argv[4])
