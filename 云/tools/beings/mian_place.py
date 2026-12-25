"""面铺和拉坯铺的四位放进真画面里看（不开 Godot）：python3 -B mian_place.py 旧 | 新 | 动。打光照 air.gd 的算法"""
import sys; WH = sys.argv[1]; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as T, crowd_place
from tou_place import *
WHO = {'keng': ('sand_dakeng', None, '大坑'), 'er': ('sand_erkeng', None, '二坑'), 'yuan': ('sand_zhiyuan', 'mian', '小职员'), 'man': ('sand_manyi', 'pi', '满姨')}
SPOT = {'mo': (('sand_ji_x2', 'morning', [6700, 370], (7010, 508)), ('sand_ji_x4', 'evening', [8900, 390], (9240, 528))), 'bie': (('sand_ji_x3', 'afternoon', [7850, 790], (8150, 948)), ('sand_ji_x3', 'evening', [8250, 800], (8380, 958)))}; WHO2 = {'mo': 'sand_scribe', 'bie': 'sand_junkman'}
RES = {r['who']: r for r in J(游 / 'data/world.json')['planets']['sand']['residents'] if r['who'].startswith('sand_')and 'noon' in r['when']}
def scene(n, cam, hero):
    who, house, name = WHO[n]; crowd_place.INSIDE = bool(house); T.WHERE = 'sand_huaishu'; draw, X, Y = stage(cam, who, hero, 'noon'); f = RES[who]['facing']
    def d(cells):                                                                                     # cells = [(谁, 素图或 None)]
        o = []
        for m, q in cells:
            r = RES[WHO[m][0]]; g = r['facing']; h = WHO[m][1]; x, y = r['at'], round(r['y'])+1
            if q is None: q = cellof(游 / 'art/patrol', WHO[m][0], 0)
            q, ox, oy, _ = shine(q, x, y-1, g < 0, cam, 'sand_huaishu', 0., f'sand_huaishu/{h}' if h else None); o.append((q, int(ox), int(oy)))
        return draw([], o)
    return d
if WH == '旧':
    a = scene('keng', [90, 215], (216, 400)); b = scene('yuan', [150, 215], (460, 400)); c = scene('man', [470, 215], (800, 400)); w = I.new('RGB', (960, 810)); q = [a([('keng', None), ('er', None)]), b([('yuan', None)]), c([('man', None)])]
    for i, z in enumerate(q): w.paste(z.resize((960, 540), 0).crop((0, 200, 960, 470)), (0, 270*i))
    w.save('/private/tmp/claude-501/s/784925851940/scratchpad/w.png')

if WH == '新':
    import mian
    C = {n: tou.cells(n) for n in mian.MINE}; q = lambda n, i: (n, C[n][i][0]); P = []
    a = scene('keng', [70, 200], (216, 400)); b = scene('yuan', [170, 200], (490, 400)); c = scene('man', [470, 200], (850, 400))
    P = [('大坑 二坑：现在的', a([('keng', None), ('er', None)])), ('换上新的', a([q('keng', 0), q('er', 0)])), ('一碗倒进嘴里；面挑得老高', a([q('keng', 7), q('er', 6)])), ('小职员：现在的', b([('yuan', None)])), ('换上新的', b([q('yuan', 0)])), ('只挑一根', b([q('yuan', 6)])), ('满姨：现在的', c([('man', None)])), ('换上新的', c([q('man', 0)])), ('闭着眼赶苍蝇', c([q('man', 8)]))]
    bx = [(130, 110, 330, 215)]*3+[(140, 110, 340, 215)]*3+[(150, 110, 350, 215)]*3; board([(t, z.crop(k)) for (t, z), k in zip(P, bx)], D / '面铺四位_静图_4倍.png')
    w = I.new('RGB', (1440, 540)); [(w.paste(P[k][1], (480*i, 0)), w.paste(P[k][1].convert('L').convert('RGB'), (480*i, 270))) for i, k in enumerate((1, 4, 7))]; w.save(D / '面铺四位_静图_原大和去色.png')

if WH in SPOT:                                                                                        # 墨哥、老瘪：两个地方都放一遍
    import mian; real = Path.read_text; Path.read_text = lambda s, *a, **k: real(s, *a, **k).replace('"seat": 1, ', '') if s.name == 'world.json' else real(s, *a, **k)      # 凳子下面自己画在人后头
    st = np.zeros((11, 13, 4), np.uint8); st[0] = (176, 141, 112, 255); st[1:3] = (143, 111, 88, 255); st[3:, [0, 1, 9, 10]] = (111, 84, 69, 255); C = tou.cells(WH); who = WHO2[WH]; P = []; Q = []
    T0 = {'mo': (('写着', 0), ('咬着笔杆想', 5), ('从背上拔一根', 11)), 'bie': (('理货', 0), ('停下来竖着听', 12), ('把铃抱进怀里', 23), ('挨个摇一遍', 28))}[WH]
    for k, (area, part, cam, hero) in enumerate(SPOT[WH]):
        r_ = next(x for x in J(游 / 'data/world.json')['planets']['sand']['residents'] if x['who'] == who and part in x['when']); crowd_place.INSIDE = bool(r_.get('house')); T.WHERE = area; draw, X, Y = stage(cam, who, hero, part); f = r_['facing']; print(part, X, Y, f, r_)
        lit = lambda q: shine(q, X, Y-1, f < 0, cam, area, 0., f"{area}/{r_['house']}" if r_.get('house') else None); d = lambda q: draw([(np.zeros((68, 80, 4), np.uint8), f, 0)], ([(st if f > 0 else st[:, ::-1], X+(-10 if f > 0 else -3), Y-11)] if WH == 'mo' else [])+[(lambda z: (z[0], int(z[1]), int(z[2])))(lit(q))]); old = cellof(游 / 'art/patrol', who, 0)
        bx = X-cam[0]; by = Y-cam[1]; box = (bx-90, by-82, bx+90, by+18); z = [('现在的', d(old))]+[(t, d(C[i][0])) for t, i in T0]; P += [((('早上 ', '傍晚 ')[k] if WH == 'mo' else ('下午 ', '傍晚 ')[k])+t, q.crop(box)) for t, q in z]; Q += [z[0][1], z[1][1]]
    nm = {'mo': '墨哥', 'bie': '老瘪'}[WH]; board(P, D / f'{nm}_静图_4倍.png', cols=len(T0)+1); w = I.new('RGB', (1920, 540)); [(w.paste(q, (480*i, 0)), w.paste(q.convert('L').convert('RGB'), (480*i, 270))) for i, q in enumerate(Q)]; w.save(D / f'{nm}_静图_原大和去色.png')

if WH == '动':                                                                                        # 四位的动作：平时放一遍，接招牌动作，每格 100 毫秒
    import mian
    C = {n: tou.cells(n) for n in mian.DO}; q = lambda n, i: (n, C[n][i][0]); a = scene('keng', [70, 200], (216, 400)); b = scene('yuan', [170, 200], (490, 400)); c = scene('man', [470, 200], (850, 400))
    BX = dict(a=(130, 110, 330, 215), b=(140, 110, 340, 215), c=(150, 110, 350, 215)); A = {n: mian.DO[n][2] for n in mian.DO}; fr = lambda n, *k: sum(([i for i in A[n][x]['frames'] for _ in range(1+(x == 'idle' and A[n][x]['frames'][0] != A[n][x]['frames'][1]))] for x in k), [])
    P = [('河马瞟一下', a([q('keng', 3), q('er', 2)]), 'a'), ('端起来；筷子伸进碗', a([q('keng', 5), q('er', 4)]), 'a'), ('整个倒进嘴里；挑到顶', a([q('keng', 7), q('er', 6)]), 'a'), ('鼓着腮帮子嚼；张嘴', a([q('keng', 9), q('er', 8)]), 'a'), ('手背抹嘴；嘴袋一沉', a([q('keng', 12), q('er', 11)]), 'a'),
         ('伸长脖子张望', b([q('yuan', 2)]), 'b'), ('挑起一根', b([q('yuan', 6)]), 'b'), ('一点一点吸', b([q('yuan', 8)]), 'b'), ('按按嘴角', b([q('yuan', 10)]), 'b'), ('看有没有人看他', b([q('yuan', 12)]), 'b'),
         ('睡着，背一起一伏', c([q('man', 2)]), 'c'), ('苍蝇落在鼻子上', c([q('man', 4)]), 'c'), ('闭着眼挥', c([q('man', 8)]), 'c'), ('垂下去', c([q('man', 11)]), 'c'), ('睁一只眼', c([q('man', 12)]), 'c')]
    board([(t, z.crop(BX[k])) for t, z, k in P], D / '面铺四位_动作_4倍.png', cols=5)
    c3 = lambda z, k: z.crop(BX[k])
    k = fr('keng', 'idle', 'eat'); e = fr('er', 'idle', 'idle', 'eat'); n = max(len(k), len(e)); k += [0]*(n-len(k)); e += [0]*(n-len(e)); m = {}; film([m.setdefault((i, j), c3(a([q('keng', i), q('er', j)]), 'a')) for i, j in zip(k, e)], D / '动图_大坑二坑.gif')
    for z, sc, kk, nm in (('yuan', b, 'b', '小职员'), ('man', c, 'c', '满姨')): x = fr(z, 'idle', 'eat' if z == 'yuan' else 'shoo'); m = {i: c3(sc([q(z, i)]), kk) for i in sorted(set(x))}; film([m[i] for i in x], D / f'动图_{nm}.gif')

if WH == '老瘪动':                                                                                     # 傍晚棚里，铃和锅按 junk_bell.gd 的位置挂上
    import mian
    C = tou.cells('bie'); A = mian.DO['bie'][2]; area, part, cam, hero = SPOT['bie'][1]; crowd_place.INSIDE = True; T.WHERE = area; draw, X, Y = stage(cam, 'sand_junkman', hero, part); print(X, Y)
    pic = lambda n: np.array(I.open(游 / f'art/newlook/junk/{n}.png').convert('RGBA')); cord = lambda h: np.full((h, 1, 4), (132, 98, 72, 255), np.uint8); has = lambda i: 19 <= i <= 23; memo = {}
    def d(i, f, off=0, gone=False):
        if (i, f, off, gone) not in memo:
            z = shine(C[i][0], X, Y-1, f < 0, cam, area, 0., f'{area}/bie'); o = [(cord(6), X+5, Y-80), (pic('锅'), X+5-6+off, Y-74), (cord(18 if not (gone or has(i)) else 13), X+27, Y-80)]+([] if gone or has(i) else [(pic('铜铃'), X+22, Y-62)])
            memo[i, f, off, gone] = draw([(np.zeros((68, 80, 4), np.uint8), f, 0)], o+[(z[0], int(z[1]), int(z[2]))])
        return memo[i, f, off, gone]
    b = (X-cam[0]-80, Y-cam[1]-86, X-cam[0]+80, Y-cam[1]+14); c = lambda q: q.crop(b); P = [('理货', 1, -1), ('捡起来', 4, -1), ('凑近看', 5, -1), ('藏进锅底下', 7, -1), ('拍两下', 9, -1), ('听：弹开一半', 11, -1), ('听：全打开', 12, -1), ('一把往后转', 13, -1), ('一把往前转', 14, -1), ('抬头', 16, 1), ('跪直了去够', 18, 1), ('摘下来', 20, 1), ('抱住', 22, 1), ('下巴压上去', 23, 1), ('拨头上的锅', 25, -1), ('摇齿轮', 28, -1), ('摇罐子', 30, -1), ('看墙上', 31, -1), ('头垂下来', 32, -1)]
    board([(t, c(d(i, f, 0, i >= 24))) for t, i, f in P], D / '老瘪_动作_4倍.png', cols=5)
    F = [(i, -1) for i in A['idle']['frames']+A['stash']['frames']+A['listen']['frames']]+[(i, 1) for i in A['grab']['frames']+[23]*8]; film([c(d(*q)) for q in F], D / '动图_老瘪_听和摘铃.gif'); K = A['check']['frames']; film([c(d(0, -1, 0, True))]*10+[c(d(i, -1, (0, 1, 2, 1, 0, -1, -1, 0)[k-3] if 3 <= k < 11 else 0, True)) for k, i in enumerate(K)], D / '动图_老瘪_挨个摇.gif')
    q = [d(1, -1), d(12, -1), d(19, 1), d(28, -1, 0, True)]; w = I.new('RGB', (1920, 540)); [(w.paste(z, (480*i, 0)), w.paste(z.convert('L').convert('RGB'), (480*i, 270))) for i, z in enumerate(q)]; w.save(D / '老瘪_动作_原大和去色.png')

if WH == '墨哥动':                                                                                     # 早上屋里、傍晚外头各一遍
    import mian; real = Path.read_text; Path.read_text = lambda s, *a, **k: real(s, *a, **k).replace('"seat": 1, ', '') if s.name == 'world.json' else real(s, *a, **k)
    st = np.zeros((11, 13, 4), np.uint8); st[0] = (176, 141, 112, 255); st[1:3] = (143, 111, 88, 255); st[3:, [0, 1, 9, 10]] = (111, 84, 69, 255); C = tou.cells('mo'); A = mian.DO['mo'][2]; P = []; w = I.new('RGB', (1920, 1080))
    for k, (area, part, cam, hero) in enumerate(SPOT['mo']):
        crowd_place.INSIDE = k == 0; T.WHERE = area; draw, X, Y = stage(cam, 'sand_scribe', hero, part); memo = {}
        def d(i):
            if i not in memo: z = shine(C[i][0], X, Y-1, True, cam, area, 0., f'{area}/xin' if k == 0 else None); memo[i] = draw([(np.zeros((68, 80, 4), np.uint8), -1, 0)], [(st[:, ::-1], X-3, Y-11), (z[0], int(z[1]), int(z[2]))])
            return memo[i]
        b = (X-cam[0]-80, Y-cam[1]-80, X-cam[0]+80, Y-cam[1]+14); P += [(('早上 ', '傍晚 ')[k]+t, d(i).crop(b)) for t, i in (('写', 2), ('咬着笔杆想', 5), ('手伸到背后', 9), ('一拽', 10), ('一哆嗦', 11), ('写完，纸拖出去', 17))]
        F = A['idle']['frames']+A['ponder']['frames']; film([d(i).crop(b) for i in F], D / f"动图_墨哥_{('早上', '傍晚')[k]}.gif"); [(w.paste(d(i), (480*(2*k+j), 0)), w.paste(d(i).convert('L').convert('RGB'), (480*(2*k+j), 270))) for j, i in enumerate((2, 11))]
    board(P, D / '墨哥_动作_4倍.png', cols=6); w.crop((0, 0, 1920, 540)).save(D / '墨哥_动作_原大和去色.png')

if WH == '量光':                                                                                       # 屋里傍晚的光把颜色压成什么样：喂一张灰阶，看出来多少
    area, part, cam, hero = SPOT['bie'][1]; crowd_place.INSIDE = True; T.WHERE = area; draw, X, Y = stage(cam, 'sand_junkman', hero, part)
    v = np.linspace(40, 255, 17).round().astype(int); G = np.array([(a, b, c) for a in v for b in v for c in v]); q = np.zeros((68, 80, 4), np.uint8); q[:, :, 3] = 255; q[2:66, 2:79, :3] = 90; O = np.zeros_like(G)      # 铃在他手里要和挂着的一个颜色：反查每个颜色该画成什么
    yx = [(y, x) for y in range(4, 64) for x in range(4, 76)]
    for k in range(0, len(G), len(yx)):
        n = G[k:k+len(yx)]
        for (y, x), c in zip(yx, n): q[y, x, :3] = c
        z = shine(q, X, Y-1, False, cam, area, 0., f'{area}/bie')[0]; O[k:k+len(n)] = [z[y, x, :3] for (y, x), _ in zip(yx, n)]
    b = np.array(I.open(游 / 'art/newlook/junk/铜铃.png').convert('RGBA')); print({'#%02x%02x%02x' % tuple(c): ('#%02x%02x%02x' % tuple(G[j]), '→ #%02x%02x%02x' % tuple(O[j])) for c in np.unique(b[b[..., 3] > 0][:, :3], axis=0) for j in [np.abs((O-c)*(3, 4, 2)).sum(1).argmin()]}, O.max(0))
