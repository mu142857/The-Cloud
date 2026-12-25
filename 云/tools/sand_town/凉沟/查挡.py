"""沿着走线一步步走，看前景盖住章鱼多少、盖住门和东西多少。读 lianggou_make.py 出好的游戏图。
python3 -B 查挡.py [出图_%s.png] [--工程 别处的cloud_steam]：列出盖住身子三成以上、或者盖住脸的每一段。"""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; O = ROOT / 'art/sand_town/凉沟'; D = json.load(open(ROOT / 'docs/砂岩星球/凉沟.json')); 工程 = Path(sys.argv[sys.argv.index('--工程') + 1]) if '--工程' in sys.argv else ROOT.parent / 'cloud_steam'; G = json.load(open(工程 / 'data/maps/sand_lg.json'))['gou']['front']
J = json.loads((ROOT.parent / 'cloud_steam/art/octo/octo.json').read_text()); W, H = J['frame']; AX, AY = J['anchor']; 人 = np.array(Image.open(ROOT.parent / 'cloud_steam/art/octo/octo.png').convert('RGBA').crop((0, 0, W, H)))[..., 3] > 0; ys, xs = np.nonzero(人); 顶 = ys.min(); 脸 = 人.copy(); 脸[顶 + (AY - 顶) * 3 // 4:] = False
L = [(q, np.array(Image.open(工程 / q['pic'].replace('res://', '')).convert('RGBA'))[..., 3] > 0) for q in G if '飞絮' not in q['n']]
def 遮(cx, cy, x0, y0, w, h):
    """屏幕上这一块里，前景盖住了哪些格子。"""
    m = np.zeros((h, w), bool)
    for q, a in L:
        if any(k in q and not q[k][0] <= v <= q[k][1] for k, v in (('cam_x', cx), ('cam_y', cy))): continue
        if 'edge' in q and cx < q['edge'][0]: continue
        ox = x0 - (q['at'][0] - int(np.floor((cx - q['ref']) * q['speed'][0] + .5))); oy = y0 - (q['at'][1] - int(np.floor(cy * q['speed'][1] + .5)))
        a0, b0 = max(oy, 0), max(ox, 0); a1, b1 = min(oy + h, a.shape[0]), min(ox + w, a.shape[1])
        if a1 > a0 and b1 > b0: m[a0 - oy:a1 - oy, b0 - ox:b1 - ox] |= a[a0:a1, b0:b1]
    return m
def 镜(x, y): return int(np.clip(x - 240, 1000, 2280)), int(np.clip(y - 203, 0, 2883))
def 走():
    nd = D['nodes']
    for p in D['paths']:
        P = p.get('pts') or [nd[p['a']], nd[p['b']]]
        for (xa, ya), (xb, yb) in zip(P, P[1:]):
            n = int(max(abs(xb - xa), abs(yb - ya)) / 6) + 1
            for t in np.linspace(0, 1, n + 1):
                x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
                if x > 1000: yield p.get('id', p['kind']), p['kind'], round(x), round(y)
def 查(限=.30, 限脸=.35):
    段, 上 = [], None
    for id, k, x, y in 走():
        cx, cy = 镜(x, y); m = 遮(cx, cy, x - AX - cx, y - AY - cy, W, H); s, f = (m & 人).sum() / 人.sum(), (m & 脸).sum() / 脸.sum()
        if s > 限 or f > 限脸:
            if 上 and 上[0] == id and abs(上[2][0] - x) + abs(上[2][1] - y) < 30: 上[2] = (x, y); 上[3] = max(上[3], s); 上[4] = max(上[4], f); 上[5] += 1
            else: 上 = [id, (x, y), (x, y), s, f, 1]; 段.append(上)
    for id, a, b, s, f, n in 段: print(f'{id} {a}→{b} {n} 步，身子最多盖 {s:.0%}，头 {f:.0%}')
    print(f'走线上 {len(段)} 段、{sum(s[5] for s in 段)} 步挡人'); return 段
def 物():
    for 名, x, f, w, h in [(q['id'], q['x'], q['foot'], q['w'], q['h']) for q in D['props'] if q['at'] == 'street' and q['x'] > 1000] + [(r['id'] + '的门', r['door']['center'], r['floor'], 26, 46) for r in D['rooms'] if 'door' in r and r['door']['center'] > 1000]:
        cx, cy = 镜(x, f); z = 遮(cx, cy, round(x - w / 2) - cx, int(f - h) - cy, int(w), int(h)).mean()
        if z > .15: print(f'  {名} ({x},{f}) 走到跟前时盖住 {z:.0%}')
def 图(out, y0=640, y1=2340):
    """两档前景各一张：红 = 章鱼走过时会压到的地方，越红停得越久；绿 = 现在摆着的前景。空白处随便摆。"""
    for v in (1.25, 1.6):
        w = int(620 + v * 1280); n = np.zeros((y1 - y0, w), int)
        for _, _, x, y in 走():
            cx, _c = 镜(x, y); X = int(round(x - cx + v * (cx - 1000))) - AX + 60; Y = y - AY - y0
            if Y < 0 or Y + H > y1 - y0 or X < 0 or X + W > w: continue
            n[Y:Y + H, X:X + W] += 人
        im = np.full(n.shape + (3,), 245, np.uint8); im[n > 0] = (255, 205, 190); im[n > 5] = (245, 120, 100)
        for q, a in L:
            if q['speed'][0] != v or 'cam_y' in q: continue
            oy, ox = q['at'][1] - y0, q['at'][0] + 60; a0, b0 = max(-oy, 0), max(-ox, 0); s = a[a0:a0 + (y1 - y0) - max(oy, 0), b0:b0 + w - max(ox, 0)]; d = im[max(oy, 0):max(oy, 0) + s.shape[0], max(ox, 0):max(ox, 0) + s.shape[1]]; d[s] = d[s] // 2 + np.array((0, 60, 20), np.uint8)
        im[:, 60::200] = (120, 120, 200); im[(-y0) % 100::100] = (180, 180, 220); Image.fromarray(im).save(out % v)
if __name__ == '__main__':
    if len(sys.argv) > 1 and '%s' in sys.argv[1]: 图(sys.argv[1])
    查(); 物()
