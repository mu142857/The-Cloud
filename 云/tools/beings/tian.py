"""天黑了她还站在摊子跟前（12-25）：抬头看天那几格。鼾叔、糖嫂原来的图里没有真仰着头的，各添几格，接在最后面，别的格子一个像素不动。尺叔有指天那一格，够用。
  python3 -B tian.py 看 图.png 倍 / 查 / 出      写到 art/characters/_新设计/正式/看天/<谁>/"""
import sys, json, numpy as np; from pathlib import Path; from PIL import Image
_V = sys.argv[:]; sys.argv = _V[:1]
import dong as D, tou as T, shou as SH; from kit import *; from formal import rot; from scipy import ndimage as ndi
OUT = Path(__file__).resolve().parents[2]/'art/characters/_新设计/正式/看天'; W = dict(han='sand_potseller', tang='sand_candy'); BASE = dict(han=34, tang=40); FROM = dict(han=D.P[0], tang=OUT.parent/'说话')      # 糖嫂接在「说话」那份后头（第 24 趟要装的）
UP = {'w': '#f6e8c8', 'd': '#241614', 'l': T.SKIN[1]}
P_ = dict(
 han=[dict(head=(44.8, 32.6), hat=.2, eyes='s', tilt=-6, breath=-.2), dict(head=(45.6, 28.4), hat=-1.2, eyes='u', tilt=-24, breath=-.5), dict(head=(46, 24.6), hat=-2.2, eyes='u', tilt=-36, breath=-.8, mouth=1), dict(head=(45.6, 25.8), hat=-2.9, eyes='u', tilt=-33, breath=-.4, mouth=1)],
 tang=[dict(near=(45, 47.4), far=(51, 45.6), pull=.7, head=(40.4, 27), tilt=-12, lean=-.6, gaze=2, tail=.6), dict(near=(44.6, 48), far=(50.4, 47), pull=.6, head=(40, 25), tilt=-32, lean=-1.2, gaze=2, tail=1.2, snout=1.6, sway=-.4), dict(near=(44.4, 48.6), far=(50, 47.8), pull=.5, head=(39.4, 24.4), tilt=-40, lean=-1.6, gaze=2, tail=1.8, snout=1.6, mouth=.7, sway=-.6)])
def seat(n):
    o = []
    for p in P_[n]:
        L = getattr(T, dict(han='han', tang='gek')[n])(dict(p))
        if n == 'han' and p['eyes'] == 'u':              # 眼珠子翻到上头，眼白在底下
            X, Y = p['head']; h = L[-3]; u, w = (int(float(k)) for k in rot(f'{X+1.4},{Y-2}', p['tilt'], X, Y).split(',')); h.px(u-1, w-1, 'wdd/wwd/.ww', UP)
        o.append(tuple(T.bake(L)))
    return o
def new(n):
    w = W[n]; d = FROM[n]/w; j = json.load(open(d/f'{w}.json')); c = j['cols']; p = d/f'{w}_素.png'
    grab = lambda f: [np.array(f.crop((k % c*80, k//c*68, k % c*80+80, k//c*68+68))) for k in range(j['count'])]; C = grab(Image.open(d/f'{w}.png').convert('RGBA')); raw = grab(Image.open(p).convert('RGBA')) if p.exists() else C
    b = BASE[n]; raw, C = raw[:b], C[:b]; assert len(C) == b; L = list(zip(raw, C))+seat(n); A = j['anims']
    if n == 'han': A['sky'] = dict(frames=[12, b, b+1, b+2, b+2, b+2, b+3, b+3, b+3, b+3, b+3, b+2, b+2, b+1, b, 12], loop=False, note='天黑了：脖子从壳里伸长，脸朝天，帽子往后滑。拴线的手不动')
    if n == 'tang': A['sky'] = dict(frames=[0, b, b+1, b+1, b+2, b+2, b+2, b+2, b+2, b+2, b+2, b+1, b+1, b, 0], loop=False, note='天黑了：仰起头，两个眼珠子往上')
    j['count'] = len(L); [j.__setitem__(k, (j[k]+[z]*len(L))[:len(L)]) for k, z in (('eyes', None), ('look', 0)) if k in j]
    if 'tops' in j: j['tops'] = [int(np.where(q[1][..., 3].any(1))[0][0]) for q in L]
    return w, j, L, p.exists(), b
def check(n):
    w, j, L, _, b = new(n); bad = 0
    for i in range(b, len(L)):
        a, q = L[i]; m = q[..., 3] > 0; ys, xs = np.where(m); r = []; lab, c = ndi.label(m, np.ones((3, 3))); z = sorted(int(k) for k in ndi.sum(m, lab, range(1, c+1)))[:-1]
        if set(np.unique(q[..., 3]))-{0, 255}: r.append('半透明')
        if ys.min() < 1 or xs.min() < 1 or xs.max() > 78: r.append(f'碰边 {xs.min()} {xs.max()}')
        if ys.max() != 63: r.append(f'脚底 {ys.max()}')
        if z: r.append(f'碎块 {z}')
        if ((a[..., 3] > 0) != m).any(): r.append('素的和带光的轮廓不一样')
        if r: print(w, i, r); bad += 1
    print(w, b, '→', len(L), '格，毛病', bad); return bad
def out(n):
    w, j, L, two, b = new(n); d = OUT/w; d.mkdir(parents=True, exist_ok=True); c = j['cols']
    for k, x in ((1, ''), (0, '_素'))[:1+two]: o = Image.new('RGBA', (c*80, 68*-(-len(L)//c))); [o.paste(Image.fromarray(q[k]), (i % c*80, i//c*68)) for i, q in enumerate(L)]; o.save(d/f'{w}{x}.png')
    json.dump(j, open(d/f'{w}.json', 'w'), ensure_ascii=False, indent=1); print(w, len(L))
if __name__ == '__main__':
    if _V[1] == '看':
        z = int(_V[3]); o = Image.new('RGB', (6*76*z, 2*66*z), '#8a5a48')
        for r, n in enumerate(W):
            _, j, L, _, b = new(n)
            for i, k in enumerate([dict(han=12, tang=0)[n], *range(b, len(L))]): c = Image.fromarray(L[k][1]).crop((2, 0, 78, 66)).resize((76*z, 66*z), 0); o.paste(c, (i*76*z, r*66*z), c)
        o.save(_V[2])
    if _V[1] in ('查', '出'): assert not sum(check(n) for n in W)
    if _V[1] == '出': [out(n) for n in W]
