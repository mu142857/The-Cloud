"""把 逆光/ 的几层和定稿的主层拼成一屏。python3 逆光看.py [西|船|上街 …|cx,cy] [--倍 2] [--列 1] [--out 文件] [--只背景]
飞船一带用定稿 near() 那层和它的前景；上街用 street()、town_mid()、town_front()。章鱼不过彩度。"""
import sys; from pathlib import Path; sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent)); import pickle, 逆光 as N; from 逆光 import *
TMP = Path('/private/tmp/claude-501/s/787021551016/scratchpad'); V = dict(西=(-2060, 181), 船=(-1810, 181), 上街=(200, -44))
def cache(n, f):
    p = TMP / f'主层_{n}.pkl'
    if not p.exists(): p.write_bytes(pickle.dumps(f()))
    return pickle.loads(p.read_bytes())
def over(im, a, x, y, add=False):
    x, y = int(x), int(y); h, w = a.shape[:2]; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, 480), min(y + h, 270)
    if x1 <= x0 or y1 <= y0: return
    c = a[y0 - y:y1 - y, x0 - x:x1 - x]; m = c[..., 3] > 127; t = im[y0:y1, x0:x1]; t[m] = np.minimum(255, t[m].astype(int) + c[m][:, :3]) if add else c[m][:, :3]
_R = {}
def rdp(p): return _R.setdefault(str(p), np.array(Image.open(p).convert('RGBA')))
def pieces(im, q, cx, cy, f, back=False):
    J_ = json.loads((OUT_ / '件.json').read_text())
    for j in J_['件'] + J_['件_跟着淡']:
        if j['层'] != q['名']: continue
        t = 2 * np.pi * (j['绕']['起点'] + f * .15 / j['绕']['几秒一圈']) if '绕' in j else 0
        if ('绕' in j and np.sin(t) < 0) != back: continue
        a = rdp(OUT_ / f"{j['名']}.png"); n = (f + j.get('开始帧', 0)) % j['帧数']; a = a[:, n * j['帧宽']:(n + 1) * j['帧宽']]; v = j.get('速', q['速'])
        if j.get('翻') or '绕' in j and np.sin(t) > 0: a = a[:, ::-1]
        if '例x' in j: R = json.loads((OUT_ / '路.json').read_text())[j['走']]; x = j['例x'] + j.get('差x', 0); y = round(np.interp(j['例x'] + (26 if j['走'] == '路' else j['帧宽'] // 2), *zip(*R))) + 1 - j['帧高']
        elif '绕' in j: x, y = round(j['绕']['心'][0] + j['绕']['半径'][0] * np.cos(t)) - 3, round(j['绕']['心'][1] + j['绕']['半径'][1] * np.sin(t)) - 2
        else: x, y = j['x'], j['y']
        over(im, a, x - round((cx - CX0) * v[0]), y - round((cy - CY0) * v[1]))
def town(im, cx, cy):
    """别处的镇子还是旧光，这里粗粗压成逆光只为了看背景配不配，不是成品。"""
    q = rdp(TMP / '镇子.png')[cy + 270:cy + 540, cx + 2060:cx + 2540]; m = q[..., 3] > 127; lab = rgb2lab(q[..., :3]); d = np.arange(270)[:, None]; b = np.stack([np.clip(.12 + (lab[..., 0] - .30) * .74, .12, .9), lab[..., 1] * .95 + .02, np.maximum(lab[..., 2], -.004) * .98 + .024], -1); c = lab2rgb(b); e = edge(m); c[e] = RIM2; im[m] = c[m]; over(im, octo_lit(), 152, 143)
def shot(cx, cy, only=False, me=None, f=0):
    im = np.zeros((270, 480, 3), np.uint8); im[:] = (255, 0, 255); up = cy < 60
    for q in json.loads((OUT_ / '层.json').read_text())['层']: pieces(im, q, cx, cy, f, True); over(im, rdp(OUT_ / f"{q['名']}.png"), q['x'] - round((cx - CX0) * q['速'][0]), q['y'] - round((cy - CY0) * q['速'][1]), q.get('叠亮')); pieces(im, q, cx, cy, f)
    if only: return im
    if not (cx < -1700 or up and cx == 200): town(im, cx, cy); return im
    if up:
        for a in cache('上街', lambda: [t.a for t in town_mid() + [street()]]): over(im, a, 0, 0)
        over(im, octo_lit(), 238 - 48, 224 - 60); over(im, cache('上街前', lambda: town_front().a), 0, 0)
    else:
        rd = lambda n: np.array(Image.open(ROOT / 'art/sand_town/定调一屏/分层/定稿' / n)); dx = cx + 1810; x0 = 480 + dx; over(im, rd('6_主层_没有章鱼.png'), -x0, 0); ox = me or (200 if cx < -1900 else 312); fy = int(round(walk(ox + dx + WX)))
        # 章鱼的影子：压扁、往离太阳的一边斜，从整片影子的那张地上抠
        X, Y = np.meshgrid(np.arange(480), np.arange(270)); d = Y - fy; ln = (ox - sun(0, cx)) / 160; s = (np.abs(X - ox - ln * d + (noise(480, 270, 11, 2.6, 41) - .5) * 5) < 42 * np.sqrt(np.clip(1 - (d / 27) ** 2, 0, 1)) + (noise(480, 270, 26, 2.2, 5) - .5) * 14) & (d > -2) & (d < 27); im[s] = rd('主层_地_影.png')[:, x0:x0 + 480, :3][s]
        over(im, octo_lit(), ox - 48, fy - 60); over(im, rd('7_前景.png'), -round(1.35 * x0), 0)
    return im
if __name__ == '__main__':
    A = sys.argv[1:]; opt = lambda n, d: A.pop(A.index(n) + 1) if n in A else d; k, cols, out = int(opt('--倍', 2)), int(opt('--列', 1)), opt('--out', str(TMP / 'g.png')); names = [a for a in A if not a.startswith('--')] or ['西', '上街']; R = []
    for n in names: c = V[n] if n in V else tuple(int(t) for t in n.split(',')); a = shot(*c, only='--只背景' in A); R.append(a); nums(n, a); print('   漏底', int((a == (255, 0, 255)).all(-1).sum()))
    while len(R) % cols: R.append(np.zeros_like(R[0]))
    save(np.concatenate([np.concatenate(R[i:i + cols], 1) for i in range(0, len(R), cols)], 0), out, k)
