"""暗渠：把 渠铺.py 铺好的整张切成 8 块，写 位置.json，再查一遍。  渠切.py [--交]   渠切.py 查"""
import shutil; from 渠铺 import *
ROOT = CLOUD / 'art/sand_town/逆光/暗渠'; BLK = {b['id']: b['rect'] for b in J['blocks']}; STILL = ['cliff', 'main', 'lower', '影', '平地', '近岸', '光柱']
def box(m): ys, xs = np.nonzero(m); return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1) if len(ys) else None
def cut(dst):
    L = {k: np.load(OUT / f'{k}.npy', mmap_mode='r') for k in STILL + ['件'] + [f'{n}_{i}' for n in ('水', '波光', '灯火') for i in range(NF)]}
    for k, (x, y, w, h) in BLK.items():
        d = dst / k; (d / 'props').mkdir(parents=True, exist_ok=True); P = dict(说明='坐标都是块里的，左上角 0,0。没写的图和块一样大，贴在 0,0', 块=[x, y, w, h], 动画={}, props={})
        for n in STILL:
            a = np.array(L[n][y:y + h, x:x + w]); on = a.sum(-1) > 0 if a.shape[2] == 3 else a[..., 3] > 0
            if on.any(): Image.fromarray(a).save(d / f'{n}.png')
        for n in ('水', '波光', '灯火'):
            F = [np.array(L[f'{n}_{i}'][y:y + h, x:x + w]) for i in range(NF)]; b = box(np.any([(f.sum(-1) > 0) if n == '波光' else f[..., 3] > 0 for f in F], 0))
            if b: [Image.fromarray(f[b[1]:b[3], b[0]:b[2]]).save(d / f'{n}_{i}.png') for i, f in enumerate(F)]; P['动画'][n] = dict(x=b[0], y=b[1], 宽=b[2] - b[0], 高=b[3] - b[1], 帧=NF, 毫秒=100, 循环=True, 叠亮=n == '波光')
        for p in J['props']:
            if p['inside'] or not (x <= p['x'] < x + w and y <= p['foot'] - 1 < y + h): continue
            X0, Y0 = round(p['left']), round(p['top']); a = np.array(L['件'][Y0:round(p['foot']) + 1, X0:X0 + int(p['w'])]); Image.fromarray(a).save(d / f"props/{p['id']}.png"); P['props'][p['id']] = [X0 - x, Y0 - y]
        (d / '位置.json').write_text(json.dumps(P, ensure_ascii=False, indent=1))
    e = dst / '东头_接长'; e.mkdir(exist_ok=True)
    for n in ('cliff', 'main', '影', '近岸'): a = np.array(L[n][:, 4800:]); (a[..., 3] > 0).any() and Image.fromarray(a).save(e / f'{n}.png')
    for i in range(NF): a = np.array(L[f'水_{i}'][:, 4800:]); b = box(a[..., 3] > 0); Image.fromarray(a[b[1]:b[3], b[0]:b[2]]).save(e / f'水_{i}.png')
    (e / '位置.json').write_text(json.dumps(dict(说明='暗渠 x 4800～5060，整张高 1120，贴在 (4800,0)。凉沟没接上、或者人站在缝外头的时候垫在这儿；人钻进缝里（x>4786）就淡掉', 水=[b[0], b[1]]), ensure_ascii=False))
    # 7 号水闸：横跨 x4 和凉沟，单独一个文件夹，坐标是整张暗渠的
    z = dst / '水闸'; z.mkdir(exist_ok=True); Z = {}; ld = lambda n: np.load(OUT / f'{n}.npy', mmap_mode='r')[560:, 4400:5060]
    a = np.array(np.load(OUT / '闸.npy', mmap_mode='r')[:, 4400:5060]); b = box(a[..., 3] > 0); Image.fromarray(a[b[1]:b[3], b[0]:b[2]]).save(z / '闸板.png'); Z['闸板'] = dict(x=b[0] + 4400, y=b[1], 宽=b[2] - b[0], 高=b[3] - b[1], 次序='cliff、lower 之后，main 之前', 往上提=92, 说明='闸板和绳子是一整张，只改 y：关着 0，提到一半 -46，开了 -92。绳子提上去的部分会让 main 盖住')
    for n, m, w in (('漏水', '关着', '一直循环'), ('冲', '往上提的时候，和提到顶以后再放一到两遍', '循环'), ('平', '冲完以后', '只放一遍，放完就什么都不叠')):
        F = [np.array(ld(f'{n}_{i}')) for i in range(NF)]; b = box(np.any([f[..., 3] > 0 for f in F], 0)); [Image.fromarray(f[b[1]:b[3], b[0]:b[2]]).save(z / f'{n}_{i}.png') for i, f in enumerate(F)]; Z[n] = dict(x=b[0] + 4400, y=b[1] + 560, 宽=b[2] - b[0], 高=b[3] - b[1], 帧=NF, 毫秒=100, 什么时候=m, 放法=w, 次序='紧跟在 水 后面，人之前')
    a = np.array(ld('开闸亮')); b = box(a.sum(-1) > 0); Image.fromarray(a[b[1]:b[3], b[0]:b[2]]).save(z / '开闸亮.png'); Z['开闸亮'] = dict(x=b[0] + 4400, y=b[1] + 560, 叠亮=True, 什么时候='闸提起来的时候慢慢加上，开了以后一直在')
    (z / '位置.json').write_text(json.dumps(dict(说明='坐标是整张暗渠的（4800×1120），x 超过 4800 就是凉沟那边', **Z), ensure_ascii=False, indent=1))
def check(D):
    bad = []; g = lambda k, n: np.array(Image.open(D / k / f'{n}.png'))
    for k in [*BLK, '水闸', '东头_接长']:
        for f in (D / k).rglob('*.png'):
            a = np.array(Image.open(f))
            if a.shape[2] == 4 and set(np.unique(a[..., 3])) - {0, 255}: bad.append(f'{k}/{f.name} 半透明')
            if f.parent.name == k and '_' not in f.stem and k in BLK and a.shape[:2] != (560, 1200): bad.append(f'{k}/{f.name} 尺寸 {a.shape}')
            if f.stem != '平地': c = a[a[..., 3] > 0][:, :3] if a.shape[2] == 4 else a.reshape(-1, 3); c = c.astype(int); n = ((c[:, 2] > c[:, 0] + 6) & (c[:, 2] > c[:, 1] + 6)).mean() if len(c) else 0; n > .0005 and bad.append(f'{k}/{f.name} 蓝 {n:.2%}')
    # 能走的线：main 每一列第一行实的和 json 比
    M = np.zeros((1120, 4800), bool); LO = M.copy(); W_all = M.copy()
    for k, (x, y, w, h) in BLK.items(): M[y:y + h, x:x + w] = g(k, 'main')[..., 3] > 0; LO[y:y + h, x:x + w] = g(k, 'lower')[..., 3] > 0 if (D / k / 'lower.png').exists() else False
    屋 = []; n = 0
    for p in J['paths']:
        if p['kind'] not in ('walk', 'stairs', 'platform', 'roof') : continue
        P = p['points'] if 'points' in p else None
        if not P or abs(P[0][0] - P[-1][0]) < 4: continue
        a_, b_ = P[0], P[-1]; xs = np.arange(int(min(a_[0], b_[0])) + 1, int(max(a_[0], b_[0]))); Q = sorted(P); ys = np.interp(xs, [q[0] for q in Q], [q[1] for q in Q]); df = []
        for x, y in zip(xs, ys):
            r = int(round(y)); E = [np.nonzero(c & ~np.r_[False, c[:-1]])[0] for c in (M[r - 14:r + 15, x], LO[r - 14:r + 15, x])]; e = np.concatenate(E); v = min(abs(e - 14)) if len(e) else 99; df.append(v)
        df = np.array(df); n += 1
        if {p['a'], p['b']} & {'缸腰板左', '缸腰板梯顶', '缸腰板右', '缸沿左', '缸沿右', '缸沿梯顶', '歇脚屋檐左', '晾泥架左'}: 屋.append(f"{p['a']}~{p['b']}"); continue      # 跟着房子走的；晾泥架画在 cliff 里
        if {p['a'], p['b']} in ({'旧渠西头', '旧渠坡脚'}, {'塌井底', '塌井坡脚'}): t_ = stair(S1, xs + .5, 25, 11) if '旧渠西头' in (p['a'], p['b']) else stair(S2, xs + .5, 40, 12); df = np.abs(t_ - ys)      # 这两道坡画在 cliff，拿形状比
        for q_, t_ in (({'水塘西', '水塘边左'}, lambda: stair(POND[:2], xs + .5, 17, 29)), ({'水塘边右', '水塘东'}, lambda: stair(POND[-2:], xs + .5, 21, 57))):      # 石磴后头就是实的石槽，没有透明边可量：拿台阶的形状比，再确认那一格真画了石头
            if {p['a'], p['b']} == q_: t_ = t_(); fl_ = np.round(at(MAIN, xs + .5)); df = np.where(M[t_.astype(int) + 1, xs] | M[t_.astype(int) + 1, xs - 1] | M[t_.astype(int) + 1, xs + 1] | (t_ - fl_ <= 3), np.abs(t_ - ys), 99)
        wx = np.min(np.abs(xs[:, None] - np.array([*WELL, 3100])[None]), 1) < 17; df = np.where(wx, 0, df)      # 井口上的板，板缝不算
        lim = 4 if p['kind'] == 'walk' else 6
        if (df > lim).any(): bad.append(f"线 {p['a']}~{p['b']} {p['kind']}：差超过 {lim} 的 {int((df > lim).sum())} 列，x {xs[df > lim][0]}～{xs[df > lim][-1]}，最多 {df.max()}")
    # 漏天：地底下每个像素都要有东西
    U = np.zeros((1120, 4800), bool)
    for k, (x, y, w, h) in BLK.items():
        for q in ('cliff', 'main', 'lower'): (D / k / f'{q}.png').exists() and np.logical_or(U[y:y + h, x:x + w], g(k, q)[..., 3] > 0, out=U[y:y + h, x:x + w])
        A = json.loads((D / k / '位置.json').read_text())['动画'].get('水')
        if A: q = g(k, '水_0')[..., 3] > 0; U[y + A['y']:y + A['y'] + A['高'], x + A['x']:x + A['x'] + A['宽']] |= q
    xs = np.arange(4800.); G_ = np.where((xs > 3700) & (xs < 4100), 424, np.where(xs < 3900, at(TOP, xs), at(TOP2, xs))); hole = ~U & (np.arange(1120)[:, None] > G_[None] + 3); print('查过能走的线', n, '条；地下漏空的像素', int(hole.sum()), box(hole))
    # 水的八帧：相邻两帧变多少，头尾接得上
    for k in ('sand_qu_x1', 'sand_qu_x4'): F = [g(k, f'水_{i}').astype(int)[..., :3] for i in range(NF)]; print(k, '相邻两帧变了的像素', [round(float((np.abs(F[i] - F[(i + 1) % NF]).sum(-1) > 30).mean()), 3) for i in range(NF)])
    # 最后两屏的地面不许有绿
    a = g('sand_qu_s4', 'main')[:500, 240:]; c = g('sand_qu_s4', 'cliff')[:500, 240:]; gr = lambda q: int(((q[..., 3] > 0) & (q[..., 1].astype(int) > q[..., 0].astype(int))).sum()); print('塌井以东地面上绿过红的像素', gr(a), gr(c)); print('跟着房子画的线，没查', 屋); print('不过', len(bad)); [print(' ', b) for b in bad]
if __name__ == '__main__':
    A = sys.argv[1:]; D = ROOT if '--交' in A or '交了' in A else SC / 'new/暗渠'
    if '查' not in A: shutil.rmtree(SC / 'new/暗渠', ignore_errors=True); cut(D)
    check(D)
