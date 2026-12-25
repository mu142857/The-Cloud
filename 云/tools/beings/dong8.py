"""动起来第 1 轮：最差的八位，旧的一行、新的一行。python3 -B dong8.py 条 图.png 倍 [谁…] ／ 动 图.gif 倍 [谁…]"""
import sys, numpy as np; from PIL import Image, ImageDraw
_V = sys.argv[:]; sys.argv = _V[:1]
import dong as D
EIGHT = dict(gai=('pai3', 'sand_gaigai'), shi=('pai3', 'sand_crowd_01'), bei=('pai5', 'sand_crowd_02'), mu=('pai', 'sand_crowd_05'), guo=('pai3', 'sand_crowd_07'), ding=('tou', 'sand_crowd_08'), lei=('pai3', 'sand_crowd_15'), dai=('pai4', 'sand_crowd_16'), gun=('gun', 'sand_gunshu'), mo=('pai5', 'sand_crowd_03'), duo=('pai4', 'sand_crowd_13'), xie=('guan', 'sand_guanxie'))
R2 = ('shi', 'mo', 'duo', 'xie')                          # 第 2 轮：四位偏硬的
import pai; STREET0 = dict(pai.STREET)
def new(n):
    m = __import__(EIGHT[n][0])
    if n == 'ding': return [np.array(q[1]) for q in m.cells('ding')]
    if n == 'xie': return [np.array(q) for q in m.cells()]
    if n == 'gun': return [np.array(q[1]) for q in m.tou.cells('gun')]
    if n == 'mu': pai.STREET.update(STREET0); return pai.street('mu')
    return getattr(m, {'pai3': 'bake3', 'pai4': 'bake4', 'pai5': 'bake5'}[EIGHT[n][0]])(n)[1]
import shutil, json; from pathlib import Path
OUT = Path(__file__).resolve().parents[2]/'art/characters/_新设计/正式/动起来'
def mir(a):
    """照镜子，脚底 x=36 不动。跟游戏里翻面（flip_h）落在同一格上"""
    o = np.zeros_like(a); o[:, :73] = a[:, 72::-1]; return o
def pose(n, *Q):
    """盖盖、慢伯、菜嫂另外几个姿势，回来 [(素, 带光)]"""
    import crowd as K, tou as T
    if n == 'gai':
        import pai3 as m; g = m.gai_ns(); o = []
        for q in Q: s = g['B'](q, {**K.SAMPLE[13][1], 'R': m.GNU}); g['nut'](s); a = np.array(s.tidy().im()); o.append((a, T.lit(a, 1, a[..., 3] > 0)))
        return o
    if n == 'sao': import ke; return [tuple(T.bake(ke.sao(q))) for q in Q]
def turn(n, C):
    """转身的格子（接在最后面）：回来 [(素, 带光)] 和放的次序。最后一格已经朝左，放完游戏再翻面"""
    b = len(C); M = lambda q: tuple(mir(np.array(a)) for a in q)
    if n == 'gai': A = pose('gai', dict(le=-1.4, dy=1.4, bk=.5, e='-'), dict(le=.4, dy=.4, bk=1), dict(le=2, dy=1.6, e='-')); return [A[0], A[1], M(A[2]), M(C[0])], [b, b+1, b+2, b+2, b+3], '一屁股往后一让，转到背对着你，再从那边探出脸来'
    if n == 'wo': return [M(C[20]), M(C[19]), M(C[0])], [19, 20, 20, b, b, b+1, b+2], '懒得挪：头缩进壳里，再从那一头伸出来'
    if n == 'sao': A = pose('sao', dict(dy=1.8, sx=-1.4, hat=-5, eyes='-', gaze=0, swing=-1), dict(dy=2.2, sx=-2.4, hat=6, eyes='-', hd=(1, 1)), dict(dy=.4, hat=-4, eyes='s')); return [A[0], M(A[1]), M(A[2])], [b, b, b+1, b+1, b+2], '往下一蹲，两只脚换个边，筐帽晚一拍才跟过来'
MORE = dict(wo=('pai4', 'sand_crowd_04'), sao=('ke', 'sand_caisao'))
def pair(n):
    """装着的那份全部格子，走路那 8 格换成新的，转身接在后面。别的格子一个像素不动"""
    w = {**EIGHT, **MORE}[n][1]; j, C = D.load(w); C = [np.array(q) for q in C]; p = D.P[0]/w/f'{w}_素.png'; raw = C
    if p.exists(): im = Image.open(p).convert('RGBA'); c = j['cols']; raw = [np.array(im.crop((k % c*80, k//c*68, k % c*80+80, k//c*68+68))) for k in range(j['count'])]
    L = [list(q) for q in zip(raw, C)]; F = [k for a in ('push', 'pull') for k in j['anims'][a]['frames']] if n == 'gun' else j['anims']['walk']['frames']
    if n in EIGHT:
        m = __import__(EIGHT[n][0]); N = [new(n)]*2 if not p.exists() else list(m.gais()) if n == 'gai' else [[np.array(q[k]) for q in (m.tou if n == 'gun' else m).cells(n)] for k in (0, 1)]
        for k in sorted(set(F+(j['anims']['walk_bare']['frames'] if n == 'ding' else []))): L[k] = [N[0][k], N[1][k]]
        for a in ('walk', 'walk_bare'):
            if a in j['anims'] and n not in R2: f = sorted(j['anims'][a]['frames']); j['anims'][a]['frames'] = f[2:]+f[:2]                          # 从两脚并着那格起步，站着接过去不劈叉
    t = turn(n, L)
    if t: L += [list(q) for q in t[0]]; j['anims']['turn'] = dict(frames=t[1], loop=False, note=t[2]+'。最后一格已经朝左：放完再翻面')
    j['count'] = len(L); [j.__setitem__(k, (j[k]+[z]*len(L))[:len(L)]) for k, z in (('eyes', None), ('look', 0)) if k in j]
    if 'tops' in j: j['tops'] = [int(np.where(q[1][..., 3].any(1))[0][0]) for q in L]
    return w, j, L, p.exists()
def check(n):
    w, j, L, _ = pair(n); o, C = D.load(w); bad = 0; from scipy import ndimage as ndi; pc = lambda m: sorted(int(k) for k in ndi.sum(m, *(lambda t: (t[0], range(1, t[1]+1)))(ndi.label(m, np.ones((3, 3))))))[:-1]
    for i, (a, b) in enumerate(L):
        m = b[..., 3] > 0; ys, xs = np.where(m); r = []; was = i < len(C) and (np.array(C[i]) == b).all()
        if was: continue
        if set(np.unique(b[..., 3]))-{0, 255}: r.append('半透明')
        if ys.min() < 1 or xs.min() < 1 or xs.max() > 78: r.append('碰边')
        if ys.max() != 63: r.append(f'脚底 {ys.max()}')
        if pc(m): r.append(f'碎块 {pc(m)}')
        if ((a[..., 3] > 0) != m).any(): r.append('素的和带光的轮廓不一样')
        if r: print(w, i, r); bad += 1
    print(w, len(C), '→', len(L), '格，毛病', bad); return bad
def out(n):
    w, j, L, two = pair(n); d = OUT/w; d.mkdir(parents=True, exist_ok=True); c = j['cols']
    for k, x in ((1, ''), (0, '_素'))[:1+two]: o = Image.new('RGBA', (c*80, 68*-(-len(L)//c))); [o.paste(Image.fromarray(q[k]), (i % c*80, i//c*68)) for i, q in enumerate(L)]; o.save(d/f'{w}{x}.png')
    json.dump(j, open(d/f'{w}.json', 'w'), ensure_ascii=False, indent=1); print(w, len(L))
if __name__ == '__main__' and _V[1] in ('查', '出'):
    W = _V[2:] or [*EIGHT, *MORE]; assert not sum(check(n) for n in W)
    if _V[1] == '出': [out(n) for n in W]
    sys.exit()
if __name__ == '__main__':
    k = _V[1]; z = int(_V[3]); W = _V[4:] or list(EIGHT); act = 'walk'
    if ':' in W[0]: act = W[0].split(':')[1]; W = [q.split(':')[0] for q in W]
    N = {n: [Image.fromarray(q) for q in new(n)] for n in W}; O = {n: D.load(EIGHT[n][1]) for n in W}
    if k == '条':
        H = 62*z+4; o = Image.new('RGB', (9*62*z, H*2*len(W)), D.BG); d = ImageDraw.Draw(o)
        for r, n in enumerate(W):
            f = O[n][0]['anims']['push' if n == 'gun' else act]['frames']
            for u, C in enumerate((O[n][1], N[n])):
                for i, q in enumerate([0]+f): c = C[q].crop((6, 3, 68, 65)).resize((62*z, 62*z), 0); o.paste(c, (i*62*z, (r*2+u)*H), c)
                d.text((4, (r*2+u)*H+2), f"{D.name(EIGHT[n][1], O[n][0])} {'新' if u else '旧'}", font=D.F, fill='#2a1a14')
            d.line([0, (r*2+2)*H-2, o.width, (r*2+2)*H-2], fill=(110, 70, 55), width=2)
        o.save(_V[2]); print(o.size)
    else:
        L = [(f"{D.name(EIGHT[n][1], O[n][0])} {u}", O[n][0], C) for n in W for u, C in (('旧', O[n][1]), ('新', N[n]))]; D.gif(_V[2], z, L, [{'gun': 'push'}.get(n, act) for n in W for _ in 'ab'])
