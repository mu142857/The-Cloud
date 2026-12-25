"""整群查一遍（12-25，第 5 轮）：谁跟谁像、哪一屏全是矮胖的、有名字的和路人一眼分不分得出。只读，不改图。
  python3 -B qun.py     数字打在屏幕上，总表写到 正式/全体再排一遍/整群_原大和去色.png"""
import sys, itertools, collections; sys.argv = ['x']; sys.dont_write_bytecode = True
from crowd_place import *
import all_look as AL
sys.path.insert(0, str(游 / 'tools')); import fresh; sys.path.pop(0)
D = 正 / '全体再排一遍'; W5 = {'sand_crowd_02', 'sand_crowd_03', 'sand_crowd_06', 'sand_crowd_18'}; WHO = AL.WHO; P_ = J(游 / 'data/world.json')['planets']['sand']
named = [w for w in AL.NAMES if 'crowd' not in w or w == 'sand_crowd_08']; street = [w for w in AL.NAMES if w not in named]
def idle(w):
    if w in W5: return cellof(D, w, 0)
    return AL.two(w)[0]
ART = {w: idle(w) for w in AL.NAMES}
def norm(q):
    """脚底对齐、身子中线对齐，放进 90×80 的格子"""
    m = q[..., 3] > 0; ys, xs = np.nonzero(m); o = np.zeros((80, 90), bool); X = xs-int(round((xs.min()+xs.max())/2))+45; Y = ys-ys.max()+79; k = (X >= 0) & (X < 90) & (Y >= 0); o[Y[k], X[k]] = True; return o
M = {w: norm(q) for w, q in ART.items()}; LAB = {w: to_lab(q[q[..., 3] > 0][:, :3]/255.) for w, q in ART.items()}
def hist(l):
    """颜色分布：亮度 6 档 × a 5 档 × b 5 档"""
    h, _ = np.histogramdd(l, bins=(np.linspace(.2, .95, 7), np.linspace(-.1, .15, 6), np.linspace(-.05, .16, 6))); return h/h.sum()
H = {w: hist(l) for w, l in LAB.items()}
def like(a, b):
    s = max((M[a] & x).sum()/(M[a] | x).sum() for x in (M[b], M[b][:, ::-1])); return s, np.minimum(H[a], H[b]).sum()
def size(w): ys, xs = np.nonzero(M[w]); return xs.max()-xs.min()+1, ys.max()-ys.min()+1
def pop(w): l = LAB[w]; return np.percentile(l[:, 0], 95)-np.percentile(l[:, 0], 5), np.hypot(l[:, 1], l[:, 2]).mean(), np.percentile(l[:, 0], 95)
if __name__ == '__main__':
    print('有名字', len(named), '路人', len(street)); R = sorted(((*like(a, b), a, b) for a, b in itertools.combinations(AL.NAMES, 2) if 'niu' not in a+b), key=lambda t: -(t[0]*.6+t[1]*.4))
    print('—— 最像的一对对（轮廓重合、颜色重合）'); [print(f'{s:.2f} {c:.2f}  {WHO[a]} × {WHO[b]}  {size(a)} {size(b)}') for s, c, a, b in R[:22]]
    q = {w: pop(w) for w in AL.NAMES}; print('—— 明暗跨度、彩度、最亮'); 
    for t, g in (('有名字', named), ('路人', street)): z = np.array([q[w] for w in g]); print(t, '中位', z.mean(0).round(3), np.median(z, 0).round(3))
    print('有名字里最不显的', [(WHO[w], *np.round(q[w], 2)) for w in sorted(named, key=lambda w: q[w][0]+q[w][1]*2)[:12]]); print('路人里最显的', [(WHO[w], *np.round(q[w], 2)) for w in sorted(street, key=lambda w: -q[w][0]-q[w][1]*2)[:10]])
    print('高矮', sorted([(size(w)[1], size(w)[0], WHO[w]) for w in AL.NAMES if 'niu' not in w]))
    O = {b['id']: b['at'] for b in fresh.blocks(True)}; at = O[J(游 / 'data/maps/sand_ji.json')['block']]; out = []; both = collections.Counter()
    for part in ('morning', 'noon', 'afternoon', 'evening'):
        L = []
        for r in P_['residents']+P_['patrols']:
            if part in r.get('when', [part]) and r['area'] in O and 'only' not in r: L.append((r['who'], O[r['area']][0]+r['at'], O[r['area']][1]+r['y']))
        for p in spots.people(part): n, _, _, x, y = spots.now(p, 20.); L.append((n, at[0]+x, at[1]+y))
        for c in J(云 / 'docs/砂岩星球/打磨/镜头.json')['镜头']:
            if c['号'][0] in '屋晚' or '多' in c: continue
            X, Y = c['镜头']; v_ = [w for w, x, y in L if X-10 < x < X+490 and Y+10 < y < Y+290 and 'niu' not in w]
            for a, b in itertools.combinations(sorted(set(v_)), 2): both[a, b] += 1
            if len(v_) >= 3: sq = [w for w in v_ if size(w)[1] < 40 and size(w)[0] >= size(w)[1]*.85]; out.append((len(sq)/len(v_), len(v_), c['号'], part, [WHO[w]+('*' if w in sq else '') for w in v_]))
    print('—— 三个人以上的屏', len(out), '矮胖占多数的（带星的是矮胖）'); [print(f'{a:.2f}', *z) for a, *z in sorted(out, key=lambda t: (-t[0], -t[1]))[:22]]
    print('—— 会同屏又像的'); [print(f'{s:.2f} {c:.2f} 同屏 {both[tuple(sorted((a, b)))]}  {WHO[a]} × {WHO[b]}') for s, c, a, b in R[:120] if both[tuple(sorted((a, b)))]][:1]
    f = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 12); bg = (185, 143, 115); rows = [(named[i:i+15], '有名字') for i in range(0, len(named), 15)]+[(street[i:i+15], '路人') for i in range(0, len(street), 15)]; o = I.new('RGB', (16*88, len(rows)*92*2), bg); d = ImageDraw.Draw(o)
    for r, (g, t) in enumerate(rows):
        h = I.fromarray(hero()); o.paste(h, (44-92, r*92+72-100), h); d.text((4, r*92+76), '主角', font=f, fill='#2a1a14')
        for k, w in enumerate(g): a = I.fromarray(ART[w]); o.paste(a, ((k+1)*88+(88-a.width)//2, r*92+72-a.height), a); d.text(((k+1)*88+22, r*92+76), WHO[w], font=f, fill='#2a1a14')
    o.paste(o.crop((0, 0, o.width, len(rows)*92)).convert('L').convert('RGB'), (0, len(rows)*92)); o.save(D / '整群_原大和去色.png'); print(o.size)
