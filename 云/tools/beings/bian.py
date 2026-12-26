"""细东西在游戏里给边光刷成白点的，收一遍（12-25）。python3 -B bian.py 出 → 正式/边光/ 七位。
五位改在画法里（pai pai3 pai4 ju），这里重出；焦叔的头皮屑、咚伯的筷子只补那几格的像素"""
import sys, os, json; _Q = sys.argv[:]; sys.argv = ['x', 'no']
import liang as L, huang as H, numpy as np; from PIL import Image; from scipy import ndimage as ndi
Z = '../../art/characters/_新设计/正式/'; D = Z+'边光'; FIVE = ('shi', 'lei', 'chong', 'dai', 'shu')
rgb = lambda h: [int(h[i:i+2], 16) for i in (1, 3, 5)]
def jiao(k, a):
    """头皮屑：不飘在半空，先落在眉头，再落在衣襟上"""
    if k not in (8, 9, 10): return a
    l, n = ndi.label(a[..., 3] > 0, np.ones((3, 3)))
    for i in range(1, n+1):
        if (l == i).sum() < 6: a[l == i] = 0
    for x, y, r in {8: ((41, 19, 'ab'), (43, 21, 'b')), 9: ((29, 32, 'aab'), (32, 34, 'ab'), (27, 35, 'ab')), 10: ((26, 37, 'aab'), (29, 39, 'ab'), (25, 41, 'ab'))}[k]:      # 落在身上的不挨着外头，边光刷不到
        for i, c in enumerate(r):
            if a[y-1:y+2, x+i-1:x+i+2, 3].all(): a[y, x+i, :3] = rgb({'a': '#c3b5a2', 'b': '#8d7d72'}[c])
    return a
def dong(k, a, ref):
    """两根筷子并拢，当中不留缝，底下压一条暗的"""
    if k not in (16, 17, 18, 38, 39): return a
    al = ref[..., 3] > 0; r = ref.astype(int); thin = al & ~ndi.binary_opening(al, np.ones((4, 4))); red = thin & (r[..., 0] > r[..., 1]+38) & (r[..., 0]+r[..., 1]+r[..., 2] < 420) & (np.arange(80)[None] > 44); l, n = ndi.label(red, np.ones((3, 3)))
    if not n: return a
    y0 = {16: 36, 17: 26, 18: 16, 38: 44, 39: 38}[k]; red &= np.abs(np.arange(68)[:, None]-y0) < 9; m = ndi.binary_closing(np.pad(red, 3), np.ones((3, 3)))[3:-3, 3:-3]; m |= np.roll(m, 1, 0) if k != 18 else np.roll(m, 1, 1); new = m & (a[..., 3] == 0); a[new] = rgb('#5a2a22')+[255]; return a
def out(w, j, S):
    d = f'{D}/{w}'; os.makedirs(d, exist_ok=True); c = j['cols']
    for x, C in S.items():
        o = Image.new('RGBA', (c*80, 68*-(-len(C)//c))); [o.paste(Image.fromarray(q), (i % c*80, i//c*68)) for i, q in enumerate(C)]; o.save(f'{d}/{w}{x}.png')
    json.dump(j, open(f'{d}/{w}.json', 'w'), ensure_ascii=False, indent=1)
def raw(w, x, skip=('边光',)):
    p, _ = L.path(w, skip); j = json.load(open(p+'.json')); c = j['cols']; im = Image.open(f'{p}{x}.png').convert('RGBA'); return j, [np.array(im.crop((k % c*80, k//c*68, k % c*80+80, k//c*68+68))) for k in range(j['count'])]
if __name__ == '__main__':
    for n in _Q[2:] or FIVE+('jiao', 'dong'):
        w = {**H.W, 'jiao': 'sand_jiaoshu', 'dong': 'sand_drummer'}[n]; xs = [x for x in ('', '_素') if os.path.exists(L.path(w, ('边光',))[0]+x+'.png')]
        if n in FIVE:
            j, O, C = H.make(n); S = {x: [np.asarray(q[1 if x == '' else 0]) for q in C] for x in xs}
        else:
            S = {}
            for x in xs: j, C = raw(w, x); base = raw(w, xs[-1])[1]; S[x] = [jiao(k, a.copy()) if n == 'jiao' else dong(k, a.copy(), base[k]) for k, a in enumerate(C)]
            if 'tops' in j: j['tops'] = [int(np.where(q[..., 3].any(1))[0][0]) for q in S['']]
        out(w, j, S)
        for x in xs:
            J, O = raw(w, x); df = [(k, [int(v) for v in (lambda yy, xx: (xx.min(), yy.min(), xx.max(), yy.max()))(*np.nonzero((a != b).any(-1) & ((a[..., 3] > 0) | (b[..., 3] > 0))))]) if ((a != b).any(-1) & ((a[..., 3] > 0) | (b[..., 3] > 0))).any() else None for k, (a, b) in enumerate(zip(O, S[x]))]; df = [q for q in df if q]
            foot = [k for k, (a, b) in enumerate(zip(O, S[x])) if np.nonzero(a[..., 3])[0].max() != np.nonzero(b[..., 3])[0].max()]; half = [k for k, b in enumerate(S[x]) if set(np.unique(b[..., 3]))-{0, 255}]
            print(n, w, x or '图', len(O), len(S[x]), '改了', len(df), '范围', [min(q[1][0] for q in df), min(q[1][1] for q in df), max(q[1][2] for q in df), max(q[1][3] for q in df)] if df else '', '脚变', foot, '半透明', half, 'json变', [k for k in J if J[k] != j.get(k)])
