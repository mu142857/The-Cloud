"""前景疏密：沿着能走的路每 40 格停一下，照游戏的镜头高度和前景速度算，前景露出屏幕一成左右才算看得见。画成一张横轴图。
每加一件前景就重跑一次。还没装进游戏、摆在 重画/新件/会动/会动.json 里的也算进去（名字后面带「新」）。
python3 -B 疏密.py   → 重画/疏密/疏密_横轴.png"""
import json, sys, os; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw, ImageFont
根 = Path(__file__).resolve().parents[4]; C = 根 / 'cloud_steam'; N = 根 / '云/art/sand_town/前景/重画'; os.chdir(C); sys.path.insert(0, str(C / 'tools')); import fresh
M = json.load(open('data/maps/sand.json')); J = [q for q in json.load(open('data/maps/sand_jing.json'))['wide'] if 'ref' in q and not q.get('eve')]
新位 = json.loads((N / '新件/会动/会动.json').read_text())      # 改过、还没重跑装图的，按新位置算
for q in J:
    k = q['pic'].split('/')[-1][:-4]
    if k in 新位: q.update(at=新位[k]['at'], fade_y=新位[k]['fade_y'])
有 = {q['pic'].split('/')[-1][:-4] for q in J}; J += [dict(q, pic=f'/{n}新.png', layer='最前') for n, q in json.loads((N / '新件/会动/会动.json').read_text()).items() if n not in 有 and n != '燕子_动']
def 件(q, cx, cy):
    f = q.get('fade_y'); w, h = q['size']; x = q['at'][0] - cx - (cx - q['ref']) * (q['speed'] - 1); y = q['at'][1] - cy
    if f and not f[0] < cy < f[3]: return 0
    if f and q.get('flat', [0, 0])[1]: y = max(y, 270 - h)
    if f and q.get('flat', [0, 0])[0]: y = min(y, 0)
    return max(0, min(480, x + w) - max(0, x)) * max(0, min(270, y + h) - max(0, y))
L = []
for b in M['blocks']:
    for p in fresh.walk(b['id'], True)['paths']:
        if p['kind'] == 'ladder': continue
        for (x0, y0), (x1, y1) in zip(p['points'], p['points'][1:]):
            for x in np.arange(min(x0, x1), max(x0, x1) + 1, 40): L.append((b['id'], b['at'][0] + x, b['at'][1] + (y0 + (y1 - y0) * (x - x0) / (x1 - x0) if x1 != x0 else y0)))
def 带(块, lo, hi, x0, x1, 看):
    行 = []
    for X in range(x0, x1, 40):
        ys = sorted(y for i, x, y in L if i.startswith(块) and abs(x - X) <= 40 and lo <= y <= hi)
        if not ys: 行.append((X, None, [])); continue
        y = ys[len(ys) // 2]; v = [(件(q, X - 240, y - 看), q['pic'].split('/')[-1][:-4].replace('_动', '').replace('前景_', '')) for q in J if 'fade_y' in q or q['layer'].startswith('最前')]; 行.append((X, round(y), [(a, n) for a, n in v if a > 5000]))
    return 行
R = (('镇上·街面', 'sand_', 280, 440, -1952, 4040), ('镇上·上街和屋顶', 'sand_', -20, 275, 0, 3100), ('镇上·地下（老窑、地窖）', 'sand_', 470, 760, -1952, 4040), ('赶集路和集市·街面', 'sand_', 120, 440, 4040, 10840), ('集市·上层', 'sand_ji', -140, 119, 6600, 9000), ('集市·桥腰', 'sand_ji_x', 560, 700, 6500, 10800), ('集市·桥底', 'sand_ji_x', 820, 1160, 6500, 9700), ('暗渠上头', 'sand_qu_s', -1700, -1480, 664, 5404), ('暗渠底下', 'sand_qu_x', -1260, -1060, 664, 5380))
def 算(门=12000):
    o = []
    for 名, k, a, b, x0, x1 in R:
        k = tuple(i for i in {b['id'] for b in M['blocks']} if i.startswith(k) and not (k == 'sand_' and x1 <= 4100 and i.startswith(('sand_qu', 'sand_ji', 'sand_ganji')))); v = 带(k, a, b, x0, x1, 224 if 名 == '镇上·街面' else 203); 空 = []; s = None; 件们 = {}; 没 = 0
        for X, y, l in v:
            for A, n in l:
                if A >= 门: 件们.setdefault(n, [X, X])[1] = X
        for X, y, l in v + [(x1, 0, [(9e9, '')])]:
            没 = 没 + 1 if y is None else 0
            if 没 == 10 and s is not None: X - 360 - s >= 480 and 空.append((s, X - 360)); s = None; continue
            h = s is None if y is None else any(A >= 门 for A, _ in l)
            if not h and s is None: s = X
            if h and s is not None: X - s >= 480 and 空.append((s, X)); s = None
        o.append((名, v, 件们, 空))
    return o
if __name__ == '__main__':
    ft = next(p for p in ('/System/Library/Fonts/Hiragino Sans GB.ttc', '/System/Library/Fonts/STHeiti Medium.ttc', '/System/Library/Fonts/PingFang.ttc') if os.path.exists(p)); f1, f2 = ImageFont.truetype(ft, 17), ImageFont.truetype(ft, 12); A = 算(); H = 118; W = Image.new('RGB', (1500, 40 + H * len(A)), (244, 232, 214)); d = ImageDraw.Draw(W)
    d.text((16, 10), '横条：走到这儿时屏幕上看得见这件前景（露出屏幕的一成左右才算），深色的是第四轮新画的　红：连着三屏以上没有　浅橙：空一屏到三屏　灰：站不了人', font=f2, fill=(80, 50, 40))
    for r, (名, v, 件们, 空) in enumerate(A):
        y = 40 + r * H; x0, x1 = v[0][0], v[-1][0] + 40; sx = lambda X: 16 + (X - x0) * min(1460 / (x1 - x0), .27); d.text((16, y), 名, font=f1, fill=(60, 34, 28)); d.rectangle((sx(x0), y + 88, sx(x1), y + 96), fill=(206, 186, 164))
        [d.rectangle((sx(X), y + 88, sx(X + 40), y + 96), fill=(120, 84, 64)) for X, Y, l in v if Y is not None]
        for a, b in 空:
            z = [X for X, Y, _ in v if a <= X < b and Y is not None]
            if not z or z[-1] + 40 - z[0] < 480: continue
            a, b = z[0], z[-1] + 40; n = (b - a) / 480; d.rectangle((sx(a), y + 84, sx(b), y + 100), fill=(206, 60, 44) if n >= 3 else (240, 170, 96)); d.text((sx(a) + 4, y + 101), f'{a}–{b}　{n:.1f} 屏', font=f2, fill=(120, 30, 24)); print(名, a, b, round(n, 1))
        for k, (n, (a, b)) in enumerate(sorted(件们.items(), key=lambda q: q[1])): yy = y + 26 + k % 4 * 14; d.rectangle((sx(a), yy + 3, max(sx(b + 40), sx(a) + 4), yy + 11), fill=(196, 120, 60) if n.endswith('新') else (168, 134, 92)); d.text((sx(a) + 2, yy), n.replace('新', ''), font=f2, fill=(30, 16, 12))
        [d.line((sx(X), y + 80, sx(X), y + 100), fill=(90, 60, 50)) for X in range(-2000, 11001, 480) if x0 <= X <= x1]
    W.save(N / '疏密/疏密_横轴.png')
