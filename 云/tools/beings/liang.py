"""查边光把细东西刷成亮点（12-25，从满姨的苍蝇来的）。游戏里 sun_body.gdshader：露着顶的像素、朝太阳的竖边，整格换成亮边色；一两像素粗的东西没有里子，就整根变白。
  python3 -B liang.py 查 [谁…]        每人每格：整根都被刷亮的细东西有几处、多大、在哪
  python3 -B liang.py 看 图.png 倍 谁:格 …   上原图，中 太阳底下，下 标出来"""
import sys, os, json; _Q = sys.argv[:]; sys.argv = ['x', 'no']
import place as PL, numpy as np; from PIL import Image; from scipy import ndimage as ndi
Z = '../../art/characters/_新设计/正式/'; G = '../../../cloud_steam/art/patrol/'; ORD = ('边光', '平时动作3', '平时动作2', '苍蝇', '说话', '平时动作')      # 新的优先；都没有就是装着的
def path(w, skip=()):
    for d in ORD:
        if d not in skip and os.path.exists(f'{Z}{d}/{w}/{w}.json'): return f'{Z}{d}/{w}/{w}', d
    return f'{G}{w}/{w}', '装着'
def load(w, skip=()):
    p, d = path(w, skip); j = json.load(open(p+'.json')); im = Image.open(p+('_素' if os.path.exists(p+'_素.png') else '')+'.png').convert('RGBA'); c = j['cols']; W, H = j.get('frame', [80, 68]); return j, d, [np.array(im.crop((k % c*W, k//c*H, k % c*W+W, k//c*H+H))) for k in range(j['count'])]
def rim(a, foot, to=1):
    """(刷亮的, 其中最亮的)。to = 太阳在哪边"""
    al = np.pad(a[..., 3] > 127, 1); m = al[1:-1, 1:-1]; up = foot-np.arange(a.shape[0])[:, None]; top = ~al[:-2, 1:-1]; side = ~al[1:-1, 2:] if to > 0 else ~al[1:-1, :-2]; r = m & (top | side & (up > 8)); return r, r & top & (up > 30)
T = PL.SUN['时段']['noon']; K_ = PL.SUN['种类']['人']
def sunlit(a, foot, to=1):
    r, t = rim(a, foot, to); o = a.copy(); o[..., :3] = np.round(PL.to_rgb(PL.tone(PL.to_lab(a[..., :3]/255.), K_['晒']))*255); o[r, :3] = T['侧边']; o[t, :3] = T['亮边']; return o
LUM = lambda c: c[..., :3] @ np.array([.3, .59, .11])
def specks(a, foot):
    """整处都亮、挨不着暗里子的：两边太阳都算，取多的。[(几格, x, y, 比原来亮多少)]"""
    best = []
    for to in (1, -1):
        r, _ = rim(a, foot, to); m = a[..., 3] > 127; core = m & ~r; far = r & ~ndi.binary_dilation(core, np.ones((3, 3))); L, n = ndi.label(far, np.ones((3, 3))); s = sunlit(a, foot, to); o = []
        for i in range(1, n+1): y, x = np.nonzero(L == i); d = float((LUM(s[y, x])-LUM(a[y, x])).mean()); d > 60 and o.append((len(x), int(x.mean()), int(y.mean()), round(d)))
        if sum(q[0] for q in o) > sum(q[0] for q in best): best = o
    return best
if __name__ == '__main__':
    if _Q[1] == '查':
        R = []
        for w in _Q[2:] or sorted(q for q in os.listdir(G) if os.path.isdir(G+q) and not q.endswith('_old')):
            j, d, C = load(w); foot = j.get('foot', [36, 63])[1]; used = sorted({k for v in j['anims'].values() for k in v['frames']}); q = {k: specks(C[k], foot) for k in used}; n = {k: sum(z[0] for z in v) for k, v in q.items()}; k = max(n, key=n.get)
            R.append((n[k], w, d, k, sum(v > 0 for v in n.values()), len(used), sorted(q[k], reverse=True)[:5], [a for a, v in j['anims'].items() if k in v['frames']]))
        for r in sorted(R, reverse=True): print(*r)
    if _Q[1] == '看':
        z = int(_Q[3]); L = [q.split(':') for q in _Q[4:]]; o = Image.new('RGB', (len(L)*80*z, 3*68*z), '#a57f66')
        for i, (w, k) in enumerate(L):
            j, d, C = load(w); a = C[int(k)]; foot = j.get('foot', [36, 63])[1]; s = sunlit(a, foot); e = a.copy(); e[..., :3] = e[..., :3]//3; e[rim(a, foot)[0], :3] = (200, 150, 110)
            for n, x, y, _ in specks(a, foot): e[y, x, :3] = (0, 255, 120)
            for r, q in enumerate((a, s, e)): p = Image.fromarray(q).resize((q.shape[1]*z, q.shape[0]*z), 0); o.paste(p, (i*80*z, r*68*z), p)
        o.save(_Q[2])
