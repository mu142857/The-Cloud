"""全员一排重画（12-25）：第 1 轮啃饼的、铺盖卷、枯木、顶姐；第 2 轮加石摞、长腿鸟、罐里的戴胜（换掉那只蟹）、哞叔；第 3 轮加檐哥、缸掌柜、盖盖、数哥、焦叔、路人09、路人18、漂姐的腿。格数、格号、脚底、动作全照旧，只换画。
  python3 -B si.py 比 [谁…]                和装着的逐格比：格数、脚底行、脚印的左右边
  python3 -B si.py 看 图.png 倍 谁 [格…]   旧的在上，新的在下
  python3 -B si.py 出 [谁…]                写到 art/characters/_新设计/正式/重画/<谁>/"""
import sys, json, os, numpy as np; from PIL import Image
_Q = sys.argv[:]; sys.argv = ['x', 'no']
import pai as PA; _b6 = PA.bake6
STR = dict(PA.STREET)
import pai3 as P3; _b3 = PA.bake6
import pai4 as P4, tou as T, liu as LI
G = '../../../cloud_steam/art/patrol/'; W = dict(guo='sand_crowd_07', chong='sand_crowd_12', mu='sand_crowd_05', ding='sand_crowd_08', shi='sand_crowd_01', niao='sand_crowd_10', xie='sand_crowd_11', mou='sand_cowman',
         yan='sand_yange', gang='sand_jarkeeper', gai='sand_gaigai', shu='sand_pacer', jiao='sand_jiaoshu', gen='sand_crowd_09', lin='sand_crowd_18', piao='sand_piaojie')
def cells(n):
    if n == 'ding': C = T.cells('ding'); return [c[0] for c in C], [c[1] for c in C]
    if n == 'mou': C = [T.bake(LI.mou(q)) for q in LI.MOU]; return [c[0] for c in C], [c[1] for c in C]
    if n in ('yan', 'gang', 'shu', 'piao'):                                                            # 第 3 轮：有名字的几位
        import yu, ju; f, Q = {'yan': (yu.yange, yu.YAN), 'gang': (LI.gang, LI.GANG), 'shu': (ju.shuge, ju.SHU0), 'piao': (T.piao, T.PIAO)}[n]; C = [T.bake(f(q)) for q in Q]; return [c[0] for c in C], [c[1] for c in C]
    if n == 'jiao': return _b6('jiao')
    if n == 'gai': import dong8 as E8; A, L = P3.gais(); X, *_ = E8.turn('gai', list(zip(A, L))); return A+[q[0] for q in X], L+[q[1] for q in X]                                       # 最后四格是转身
    if n == 'gen': A, _ = P4.bake4(n); return A, A
    if n == 'lin': import pai5 as P5, shou; A = P5.bake5('lin')[0]+[q[0] for q in shou.lin()]; return A, A
    if n == 'xie': A, _ = P4.bake4(n); return A, A
    if n in ('guo', 'shi'): A, _ = P3.bake3(n); return A, A
    PA.STREET.clear(); PA.STREET.update(STR); A = PA.street(n)
    if n in ('mu', 'chong'): import lian; A = lian.FIX(W[n][-2:], [clean(q) for q in A])      # 第 2 轮：脸上留一处最亮
    return A, A
def old(w, x=''):
    f = f'{G}{w}/{w}{x}.png'
    if not os.path.exists(f): return None
    j = json.load(open(f'{G}{w}/{w}.json')); a = np.array(Image.open(f).convert('RGBA')); a[a[..., 3] == 0] = 0; c = j['cols']; return [a[i//c*68:i//c*68+68, i % c*80:i % c*80+80] for i in range(j['count'])]
def clean(a): a = np.array(a).copy(); a[a[..., 3] == 0] = 0; return a
FREE = {'xie', 'yan', 'lin'}                # 落地的左右边本来就要变：11 换了住户；檐哥胳膊肘支在外头；18 的尾巴不拖地了。盖盖 37 是弯腰够帽子，手背碰着地；漂姐的绳子本来就顶到上沿
def cmp(n):
    w = W[n]; O = old(w); R, L = cells(n); bad = []; d = 0; f = lambda a: (lambda y, x: (int(y.max()), int(x[y == y.max()].min()), int(x[y == y.max()].max())))(*np.nonzero(a[..., 3]))
    for i, (a, b) in enumerate(zip(O, map(clean, L))):
        d += (a != b).any(); p, q = f(a), f(b); xs = np.nonzero(b[..., 3])[1]
        if p[0] != q[0] or n not in FREE and (n, i) != ('gai', 37) and (abs(p[1]-q[1]) > 2 or abs(p[2]-q[2]) > 2):      # 11 换了住户，六条腿变两条，只核对落地那一行
            bad.append((i, p, q))
        if set(np.unique(b[..., 3]))-{0, 255} or xs.min() < 1 or xs.max() > 78 or n != 'piao' and b[0, :, 3].any(): bad.append((i, '半透明或碰边'))
    print(n, w, '格数', len(O), len(L), '换了画的格', d, '脚位对不上', bad); return bad
if __name__ == '__main__':
    if _Q[1] == '比': [cmp(n) for n in _Q[2:] or W]
    if _Q[1] == '看':
        z, n = int(_Q[3]), _Q[4]; O = old(W[n]); L = [clean(q) for q in cells(n)[1]]; I = [int(k) for k in _Q[5:]] or list(range(len(O))); c = min(len(I), 1900//(80*z)); r = -(-len(I)//c); o = Image.new('RGB', (c*80*z, r*2*68*z), '#b98f73')
        for k, i in enumerate(I):
            for h, a in enumerate((O[i], L[i])): q = Image.fromarray(a).resize((80*z, 68*z), 0); o.paste(q, (k % c*80*z, (k//c*2+h)*68*z), q)
        o.save(_Q[2])
    if _Q[1] == '出':
        for n in _Q[2:] or W:
            assert not cmp(n), n
            w = W[n]; R, L = cells(n); j = json.load(open(f'{G}{w}/{w}.json')); c = j['cols']; d = f'../../art/characters/_新设计/正式/重画/{w}'; os.makedirs(d, exist_ok=True)
            for x, A in (('', L), ('_素', R)):
                if not os.path.exists(f'{G}{w}/{w}{x}.png'): continue
                o = Image.new('RGBA', (c*80, 68*-(-len(A)//c))); [o.paste(Image.fromarray(clean(q)), (i % c*80, i//c*68)) for i, q in enumerate(A)]; assert o.size == Image.open(f'{G}{w}/{w}{x}.png').size; o.save(f'{d}/{w}{x}.png')
            if 'tops' in j: j['tops'] = [int(np.where(clean(q)[..., 3].any(1))[0][0]) for q in L]
            if n == 'xie': j['note'] = '路人：住在罐里的戴胜，胖，背着一只豁了的陶罐走。不挡路，不抓人'; q = j['anims']['idle']; q['note'] = q['note'].replace('一只眼缩回罐子里躲一会儿', '头缩回罐子里躲一会儿，只露一截嘴尖')
            json.dump(j, open(f'{d}/{w}.json', 'w'), ensure_ascii=False, indent=1); print('写了', d)
