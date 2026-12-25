"""四样东西加鱼干的动图。和 give.gd 一套算法、同一份 give.json。底图是拼好的五屏（没有人）。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/每样东西谁要/动图.py 底图文件夹 副本文件夹 出.gif [出静图.png]"""
import json, math, sys
from pathlib import Path
from PIL import Image
S, D = Path(sys.argv[1]), Path(sys.argv[2]); G = json.load(open(D / 'data/give.json')); 幅 = G['幅']
FPS, SQUAT, UP, DOWN, 每 = 16, .16, 1.5, 1.25, .07
def 表(w, 夹='art/patrol'): d = json.load(open(f'{夹}/{w}/{w}.json')); return d, Image.open(f'{夹}/{w}/{w}.png').convert('RGBA')
def 人(im, b, a, t, x, y, 朝):
    d, p = b; f = d['anims'][a]['frames']; i = f[int(t * 10) % len(f)]; W, H = d['frame']; c = d['cols']; ax, ay = d['anchor']
    q = p.crop((i % c * W, i // c * H, i % c * W + W, i // c * H + H))
    if 朝 < 0: q = q.transpose(Image.FLIP_LEFT_RIGHT); ax = W - ax
    贴(im, q, x - ax, y - ay)
def 贴(im, q, x, y):
    x, y = round(x), round(y); l, u = max(-x, 0), max(-y, 0)
    if l < q.width and u < q.height and x < im.width and y < im.height: im.alpha_composite(q.crop((l, u, q.width, q.height)), (max(x, 0), max(y, 0)))
def 绳(im, ps, t, o):                               # give.gd 的 _cord()，风那一点没算
    拽 = 0 if t < 0 else 7 * (lambda k: k * k * (3 - 2 * k))(min(t / .1, 1)) * (.55 + .45 * math.exp(-t * 3) * math.cos(t * 13))
    for i in range(1, len(ps)):
        (x0, y0), (x1, y1) = ps[i - 1], ps[i]; 末 = i == len(ps) - 1; y1 += 拽 if 末 else 0; n = int(max(abs(x1 - x0), abs(y1 - y0)))
        for j in range(n + 1):
            u = j / max(n, 1); im.putpixel((round(x0 + (x1 - x0) * u - o[0]), round(y0 + (y1 - y0) * u + (0 if 末 else 2 * math.sin(u * math.pi) * (1 - 拽 / 9)) - o[1])), (150, 104, 66, 255) if j % 4 else (92, 54, 38, 255))
        if 末: im.paste((122, 78, 50, 255), (round(x1 - 1 - o[0]), round(y1 - o[1]), round(x1 - 1 - o[0]) + 3, round(y1 - o[1]) + 3))
def 帘(im, n, t, o, 风=0.):
    q = 幅[n]
    if 'hole' in q: 贴(im, Image.open(D / f"art/newlook/gifts/{q['hole'][0]}.png").convert('RGBA'), q['hole'][1] - o[0], q['hole'][2] - o[1]); 绳(im, q['cord'], t, o)
    p = Image.open(D / f'art/newlook/gifts/{n}.png').convert('RGBA'); w, h = q['cell']
    if t < 0:
        if not q.get('rolled'): return
        i = 0
    else: i = int(t * FPS) if t * FPS < q['drop'] else q['drop'] + 4 + max(-4, min(4, round(风 * 4 * min((t - q['drop'] / FPS) / 1.5, 1))))
    贴(im, p.crop((i % q['cols'] * w, i // q['cols'] * h, i % q['cols'] * w + w, i // q['cols'] * h + h)), q['at'][0] - o[0], q['at'][1] - o[1])
sys.path.insert(0, '.')
def 风(u, per):                                      # wind.gd 的 cloth()，数从 data/wind.json 读
    W = json.load(open('data/wind.json')); e = W['隔']
    odd = lambda k: (lambda h: h - math.floor(h))(abs(math.sin(k * 78.233 + 1.3)) * 43758.5); st = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(max(0, min(1, (x - a) / (b - a))))
    k = math.floor(u / (e * 2)) * 2; s = u - k * e - odd(k) * W['晚']; b = W['布']; 哼 = b['平时'] * math.sin(math.tau * u / (per * 1.7))
    if s <= 0: return max(-1.1, min(1.1, 哼))
    p = math.sin(s * math.pi / W['长']) ** 2 if s < W['长'] else 0
    return max(-1.1, min(1.1, 哼 + (.55 + .45 * odd(k)) * (b['推'] * p + b['荡'] * st(0, .8, s) * math.exp(-max(s - 2, 0) / b['停']) * math.sin(math.tau * s / per))))
物 = {n: (lambda p: p.crop(p.getbbox()))(Image.open(f'art/items/{n}.png').convert('RGBA')) for n in ('melon_strip', 'wooden_spoon', 'clay_bowl', 'pickle', 'dried_fish')}
鸽 = Image.open('art/newlook/nooks/鸽子.png').convert('RGBA')
def 盖(im, at, c, r, f, 坐, a=1.):
    p = 鸽.crop((c * 24, r * 20, c * 24 + 24, r * 20 + 20))
    if f < 0: p = p.transpose(Image.FLIP_LEFT_RIGHT)
    if a < 1: p.putalpha(p.getchannel('A').point(lambda v: round(v * a)))
    贴(im, p, at[0] - 12, at[1] - (18 if 坐 else 12))
def up(g, w): return g[0] * w * (.45 + .55 * min(w, 1)), -g[1] * w * (.8 + .5 * w) - 14 * math.sin(min(w / .3, 1) * math.pi)
def dn(g, u): k = 1 - u; return g[0] * 1.5 * k * k, -210 * k * k * (.55 + .45 * k) - 9 * math.sin(max(0, min(1, (u - .72) / .28)) * math.pi)
class 群:
    LEG, HOLD, WARN = 2.05, 5.1, .5
    def __init__(s): s.q = [dict(b=b, st='sit', t=1.) for b in G['鸽子']['birds']]; s.记 = []
    def 眼(s, t): lap = 2 * (s.LEG + s.HOLD); to = (s.LEG + s.WARN - t) % lap; return to, -1 if to > lap - s.HOLD + s.WARN else (t - s.LEG - s.HOLD) % lap
    def 走(s, T, dt):
        ex, ey = s.眼(T); A = G['鸽子']['ahead']
        for i, q in enumerate(s.q):
            q['t'] += dt; b = q['b']; st = q['st']; new = None
            if st == 'off' and ex > A + DOWN + 1 and ey >= b['back']: new = 'down'
            elif st == 'down' and q['t'] >= DOWN: new = 'sit'
            elif st == 'sit' and ex < A - b['wait']: new = 'up'
            elif st == 'up' and q['t'] >= SQUAT + UP: new = 'off'
            if new: q['st'], q['t'] = new, 0.; s.记.append((round(T, 2), i, new))
    def 画(s, im, T, o):
        x0, y0 = G['陶碗']['bowl']
        for q in s.q:
            b = q['b']; at = (x0 + b['off'] - o[0], y0 - o[1]); r = b['row']; t = q['t']; 向 = 1 if b['go'][0] > 0 else -1
            if q['st'] == 'sit':
                u = (T + r * 1.13) % b['beat']; c = 2 + int(u * 9) % 2 if u < .9 else 1 if u < 1.15 else 0
                盖(im, at, *((3, r + 3) if t < .14 else (c, r)), b['face'], True)
            elif q['st'] == 'up':
                if t < SQUAT: 盖(im, at, 3, r + 3, b['face'], True); continue
                w = t - SQUAT; d = up(b['go'], w); 盖(im, (at[0] + d[0], at[1] - 8 + d[1]), (4 if w < 1 else 8) + int(w * (15 if w < .5 else 10) + r * 1.4) % 4, r, 向, False, 1 - max(0, min(1, (w - UP + .3) / .3)))
            elif q['st'] == 'down':
                u = t / DOWN; d = dn(b['go'], u); 盖(im, (at[0] + d[0], at[1] - 8 + d[1]), 5 if u < .45 else 4 + int(t * 16 + r) % 4, r, -向, False, min(u / .15, 1))
def 递(im, n, t, a, b):
    if 0 <= t < .35: u = t / .35; u = u * u * (3 - 2 * u); p = 物[n]; 贴(im, p, a[0] + (b[0] - a[0]) * u - p.width / 2, a[1] + (b[1] - a[1]) * u - p.height / 2 - 6 * math.sin(u * math.pi))
底 = lambda n: Image.open(S / f'{n}.png').convert('RGBA')
def 帧():
    罐, 嫂, 壳, 书, 漂 = 表('sand_potseller'), 表('sand_diansao'), 表('sand_crowd_14'), 表('sand_teller'), 表('sand_piaojie', D / 'art/patrol')
    B = {n: 底(n) for n in ('西街', '车马店', '粮行街', '茶馆', '漂姐')}; q = 群(); T0 = 12.9; T = T0
    for k in range(int(14.3 / 每)):
        t = k * 每; g = t - 1.; 格 = []
        im = B['西街'].copy(); o = (6750, 106); 帘(im, '棚布', g - .6, o, 风(t + 16, 2.6)); 人(im, 罐, 'startle' if 0 <= g < 2 else 'idle', g if 0 <= g < 2 else t, 6914 - o[0], 309 - o[1], 1); 递(im, 'melon_strip', g, (141, 175), (181, 180)); 格.append(im.crop((90, 85, 270, 215)))
        im = B['车马店'].copy(); o = (-870, 202); 帘(im, '草帘', g - .45, o, 风(t + 16, 3.4)); 人(im, 嫂, 'peek' if 0 <= g < 1.5 else 'idle', g if 0 <= g < 1.5 else t, -654 - o[0], 407 - o[1], 1); 递(im, 'wooden_spoon', g, (250, 185), (230, 185)); 格.append(im.crop((48, 100, 228, 230)))
        im = B['粮行街'].copy(); o = (8950, 102)
        for _ in range(7): q.走(T % 14.3, 每 / 7); T += 每 / 7
        人(im, 壳, 'haggle' if 0 <= g < .9 else 'idle', g if 0 <= g < .9 else t, 140, 203, -1); b = 物['clay_bowl']; 贴(im, b, 164 - b.width / 2, 204 - b.height); q.画(im, t, o); ex, ey = q.眼(T % 14.3)
        if ey < 0:       # 眼睁着：只标一道灯，好对时候
            l = Image.new('RGBA', im.size)
            for y in range(60, 204):
                for x in range(200 - (y - 60) // 5, 201 + (y - 60) // 5): l.putpixel((x, y), (255, 232, 170, 70))
            im = Image.alpha_composite(im, l)
        格.append(im.crop((70, 85, 250, 215)))
        im = B['茶馆'].copy(); o = (8810, 400); 人(im, 书, 'suspense' if 0 <= g < 2.4 else 'idle', g if 0 <= g < 2.4 else t, 200, 206, 1); 递(im, 'pickle', g, (240, 184), (218, 186)); 格.append(im.crop((110, 90, 290, 220)))
        im = B['漂姐'].copy(); f = 漂[0]['anims']['gulp']['frames']; on = 0 <= g < len(f) / 10; 人(im, 漂, 'gulp' if on else 'idle', g if on else t, 200, 203, -1); 递(im, 'dried_fish', g, (222, 180), (208, 157)); 格.append(im.crop((110, 90, 290, 220)))
        r = Image.new('RGB', (3 * 362, 2 * 262), (100, 68, 58))
        for i, c in enumerate(格): r.paste(c.resize((360, 260), 0).convert('RGB'), (i % 3 * 362, i // 3 * 262))
        yield r
    print('鸽子', q.记)
if __name__ == '__main__':
    fs = list(帧()); 色 = Image.new('RGB', (fs[0].width, fs[0].height * 3)); [色.paste(fs[j], (0, i * fs[0].height)) for i, j in enumerate((5, 40, 70))]; 色 = 色.quantize(128); 大 = fs; fs = [f.quantize(palette=色, dither=0) for f in fs]
    fs[0].save(sys.argv[3], save_all=True, append_images=fs[1:], duration=round(每 * 1000), loop=0, disposal=1); print(len(fs), '格', Path(sys.argv[3]).stat().st_size // 1024, 'KB')
    if len(sys.argv) > 4:
        k = [12, 20, 23, 27, 32, 50, 128, 160]; w, h = fs[0].size; o = Image.new('RGB', (w * 2, h * 4))
        for i, j in enumerate(k): o.paste(大[min(j, len(fs) - 1)], (i % 2 * w, i // 2 * h))
        o.save(sys.argv[4])
