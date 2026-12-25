"""三处偷的人放进集市里看（不开 Godot）：python3 -B tou_place.py 布 | 罐 | 菜。对比图、六屏、动图写进 正式/三处偷/。算法同 crowd_place.py。"""
import sys; which = sys.argv[1]; sys.argv0 = list(sys.argv); sys.argv = ['x']; sys.dont_write_bytecode = True
from crowd_place import *
import tou
D = Path(tou.DST3)
def stage(cam, who, octo_at, part='afternoon'):
    """底图、章鱼那一层、谁站哪。返回 draw(格, 朝向, 影子?, 别的东西) → 480×270"""
    e = np.zeros((68, 80, 4), np.uint8); base, clean, _ = shot(cam, part, crowd_new, {who: (e, 1)}, octo_at); base = np.array(base); o = (base != clean).any(-1)
    r = next(x for x in J(游 / 'data/world.json')['planets']['sand']['residents'] if x['who'] == who and part in x['when']); b = next(x for x in J(游 / 'data/maps/sand.json')['blocks'] if x['id'] == r['area'])
    X, Y = b['at'][0]+r['at'], b['at'][1]+round(r['y'])+1; seat = r.get('seat')
    def draw(cells, things=()):
        im = I.fromarray(clean).convert('RGBA')
        for t, x, y in things: im.alpha_composite(I.fromarray(t), (x-cam[0], y-cam[1]))
        for c, f, dx in cells:
            if seat:
                g = ImageDraw.Draw(im); bx = X-cam[0]; by = Y-cam[1]; R = lambda x, y, w, h, k: g.rectangle([bx+(x if f > 0 else -x-w), by+y, bx+(x if f > 0 else -x-w)+w-1, by+y+h-1], fill=k)
                R(-10, -11, 13, 3, '#8f6f58'); R(-10, -11, 13, 1, '#b08d70'); [R(x, -8, 2, 8, '#6f5445') for x in (-9, 0)]
            im.alpha_composite(I.fromarray(c[:, ::-1] if f < 0 else c), (X+dx-cam[0]-(43 if f < 0 else 36), Y-64-cam[1]))
        q = np.array(im.convert('RGB')); q[o] = base[o]; return I.fromarray(q)
    return draw, X, Y
def film(F, f, sc=4):
    F = [q.resize((q.width*sc, q.height*sc), 0) for q in F]; pick = F[::max(1, len(F)//12)]; w = I.new('RGB', (F[0].width, F[0].height*len(pick))); [w.paste(q, (0, i*q.height)) for i, q in enumerate(pick)]; pal = w.quantize(255, dither=0)
    F = [q.quantize(palette=pal, dither=0) for q in F]; F[0].save(f, save_all=True, append_images=F[1:], duration=100, loop=0, disposal=1)
def seq(J, plan):
    """plan = [(动作, 秒, 朝向)] → 每 0.1 秒一格 (格号, 朝向)；idle 一格放两拍，和 patrol_look.gd 一样"""
    o = []
    for a, sec, f in plan: q = J['anims'][a]; b = 2 if a == 'idle' and q['frames'][0] != q['frames'][1] else 1; n = len(q['frames']); o += [(q['frames'][(t//b) % n if q['loop'] else min(t//b, n-1)], f, a) for t in range(round(sec*10))]
    return o
ft = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 26)
def board(P, f, cols=3, box=None, sc=4):
    w, h = P[0][1].size; o = I.new('RGB', (cols*(w*sc+8)+8, -(-len(P)//cols)*(h*sc+46)+8), (34, 22, 24)); d = ImageDraw.Draw(o)
    for i, (t, q) in enumerate(P): x, y = 8+i % cols*(w*sc+8), i//cols*(h*sc+46); d.text((x, y+8), t, font=ft, fill=(255, 214, 150)); o.paste(q.resize((w*sc, h*sc), 0), (x, y+42))
    o.save(f)
if which == '布':
    C, K = tou.out('chi'); (D / '布叠').mkdir(exist_ok=True); st = [tou.stack(n) for n in (3, 2, 1)]
    for t, q in zip(('三块', '两块', '一块'), st): i = I.fromarray(q); i.crop(i.getbbox()).save(D / '布叠' / f'布叠_{t}.png')
    cam = [7030, 94]; draw, X, Y = stage(cam, 'sand_clothseller', (7290, 295)); box = (140, 120, 324, 215); T = lambda n: [(st[n], X-38-36, Y-64+1)]; old = cellof(游 / 'art/patrol', 'sand_clothseller', 0); L = lambda i: C[i][1]
    tint = lambda i, low=0: tou.tinted(L(i), 46, low)[0]
    P = [('现在的', draw([(old, -1, 0)])), ('换上新的，叠布', draw([(L(0), -1, 0)], T(0))), ('往外一抖', draw([(L(5), 1, 0)], T(0))), ('raise 往上提', draw([(L(11), 1, 0)], T(0))), ('raise 到顶，布角还在底下', draw([(L(12), 1, 0)], T(0))), ('raise 布角跟上来', draw([(L(13), 1, 0)], T(0))), ('raise 停住，早上下午影子在布上', draw([(tint(14), 1, 0)], T(0))), ('同一格，她蹲下了', draw([(tint(14, 1), 1, 0)], T(0))), ('peek 看着她', draw([(L(19), 1, 0)], T(1))), ('peek 眨眼', draw([(L(20), 1, 0)], T(1))), ('peek 往回瞟', draw([(L(21), 1, 0)], T(1))), ('只剩一块', draw([(L(2), -1, 0)], T(2)))]
    board([(t, q.crop(box)) for t, q in P], D / '尺叔_街上_4倍.png'); draw([(tint(14), 1, 0)], T(0)).resize((1920, 1080), 0).save(D / '尺叔_整屏_4倍.png')
    w = I.new('RGB', (480*4, 270), (34, 22, 24)); [w.paste(q, (480*i, 0)) for i, q in enumerate((P[0][1], P[1][1], P[6][1], P[8][1]))]; w.save(D / '尺叔_四屏_原大.png'); w.convert('L').resize((960, 135), 1).save(D / '尺叔_四屏_去色缩小.png')
    F = []
    for i, f, a in seq(K, [('idle', 2.8, -1), ('raise', 1.6, 1), ('raise', 1.6, 1), ('idle', 2.8, -1), ('peek', 1.6, 1), ('peek', 1.6, 1)]): F.append(draw([(tint(i) if a == 'raise' else L(i), f, 0)], T(0 if len(F) < 60 else 1)).crop(box))
    film(F, D / '动图_尺叔.gif'); tou.look('chi', str(D / '尺叔_每一格_5倍.png'))
if which == '罐':
    C, K = tou.out('ding'); jr = tou.jar()[0]; I.fromarray(jr).save(D / '顶罐子的罐.png'); L = lambda i: C[i][1]; who = 'sand_crowd_08'
    r = next(x for x in J(游 / 'data/world.json')['planets']['sand']['residents'] if x['who'] == who); print(r)
    S_ = 48; cam = [6670+int(r['at'])-202, 110]; draw, X, Y = stage(cam, who, (6670+int(r['at'])+S_+72, 317)); old = cellof(游 / 'art/patrol', who, 0); X += S_; g = lambda dx=0: [(jr, X+dx+4, Y-17)]; draw0 = draw; draw = lambda c, t=(): draw0([(a, f, dx+S_) for a, f, dx in c], t); bx = X-cam[0]; by = Y-cam[1]; box = (bx-92, by-78, bx+92, by+17); ctr = lambda q: q.crop(box)
    P = [('现在的', draw([(old, 1, 0)])), ('换上新的，走着', draw([(L(13), 1, 0)])), ('put 扶住', draw([(L(19), 1, 0)])), ('put 端离头顶', draw([(L(20), 1, 0)])), ('put 过脸，人往后仰', draw([(L(21), 1, 0)])), ('put 弯腰', draw([(L(22), 1, 0)])), ('put 差一点着地', draw([(L(24), 1, 0)])), ('put 着地，身子一沉', draw([(L(25), 1, 0)], g())), ('put 松手喘口气', draw([(L(26), 1, 0)], g())), ('put 直起来捶腰', draw([(L(28), 1, 0)], g())), ('pick 抱住往上挣', draw([(L(29), 1, 0)], g())), ('空着头往回走', draw([(L(38), -1, -30)], g()))]
    board([(t, ctr(q)) for t, q in P], D / '顶姐_街上_4倍.png')
    w = I.new('RGB', (480*4, 270), (34, 22, 24)); [w.paste(q, (480*i, 0)) for i, q in enumerate((P[0][1], P[1][1], P[5][1], P[11][1]))]; w.save(D / '顶姐_四屏_原大.png'); w.convert('L').resize((960, 135), 1).save(D / '顶姐_四屏_去色缩小.png')
    F = []; x = -48.
    for i, f, a in seq(K, [('walk', 3, 1), ('put', 1.7, 1), ('idle_bare', 1.2, 1), ('walk_bare', 2, -1), ('walk_bare', 2, 1), ('pick', 1.7, 1), ('walk', 2, -1)]):
        n = len(F); x += 1.6*f*(a.startswith('walk')); at = 30 <= n+0; F.append(ctr(draw([(L(i), f, round(x))], g() if 36 <= n < 110 else ())))
    film(F, D / '动图_顶姐.gif'); tou.look('ding', str(D / '顶姐_每一格_5倍.png'))
if which == '菜':
    C, K = tou.out('cui'); T = tou.table(); [I.fromarray(q).save(D / f'菜摊矮桌_{n}.png') for q, n in zip(T, ('满', '少一把', '空'))]; L = lambda i: C[i][1]; who = 'sand_greens'
    SKIP.append('菜摊矮桌'); old_t = np.array(I.open(游 / 'art/newlook/areas/sand_ji_s4/props/菜摊矮桌.png').convert('RGBA'))
    cam = [8700, 130]; draw, X, Y = stage(cam, who, (X_ := 8924-74, 300)); old = cellof(游 / 'art/patrol', who, 0); bx = X-cam[0]; by = Y-cam[1]; box = (bx-122, by-78, bx+62, by+17); ctr = lambda q: q.crop(box); tb = lambda n: [(old_t if n < 0 else T[n], 8780+92, -292+571)]
    P = [('现在的', draw([(old, -1, 0)], tb(-1))), ('换上新的，啃菜叶', draw([(L(0), -1, 0)], tb(0))), ('咬一口', draw([(L(1), -1, 0)], tb(0))), ('spray 喝水', draw([(L(6), -1, 0)], tb(0))), ('spray 鼓足了', draw([(L(7), -1, 0)], tb(0))), ('spray 噗', draw([(L(9), -1, 0)], tb(0))), ('spray 散开', draw([(L(10), -1, 0)], tb(0))), ('spray 抹嘴', draw([(L(11), -1, 0)], tb(0))), ('turn 1', draw([(L(12), -1, 0)], tb(1))), ('turn 2', draw([(L(13), -1, 0)], tb(1))), ('少一把', draw([(L(2), -1, 0)], tb(1))), ('全空了', draw([(L(4), -1, 0)], tb(2)))]
    board([(t, ctr(q)) for t, q in P], D / '脆哥_街上_4倍.png'); w = I.new('RGB', (480*4, 270), (34, 22, 24)); [w.paste(q, (480*i, 0)) for i, q in enumerate((P[0][1], P[1][1], P[5][1], P[11][1]))]; w.save(D / '脆哥_四屏_原大.png'); w.convert('L').resize((960, 135), 1).save(D / '脆哥_四屏_去色缩小.png')
    F = [ctr(draw([(L(i), f, 0)], tb(0 if n < 60 else 1))) for n, (i, f, a) in enumerate(seq(K, [('idle', 2.4, -1), ('spray', 1.7, -1), ('idle', 2.4, -1), ('turn', .2, -1), ('idle', 1.2, 1), ('turn', .2, 1), ('idle', 1.2, -1)]))]
    film(F, D / '动图_脆哥.gif'); tou.look('cui', str(D / '脆哥_每一格_5倍.png'))
if which == '鼠':
    import shu
    D2 = Path(shu.DST); C = shu.cells(); hx, hy, gx, gy = map(int, sys.argv0[2:6]); cam = [hx+gx-240, hy+gy-200]; e = np.zeros((68, 80, 4), np.uint8); base, _, _ = shot(cam, 'afternoon', None, None, (hx+gx-90, hy+gy)); base = base.convert('RGBA')
    def at(L):
        im = base.copy(); [im.alpha_composite(I.fromarray(a[:, ::-1] if f < 0 else a), (240+dx-14, 200-15)) for a, dx, f in L]; return im.convert('RGB')
    q = at([(C['wait'][0], -60, 1), (C['run'][0], -26, 1), (C['blown'][3], 8, 1), (C['shiver'][0], 42, 1), (C['sit'][2], 76, 1)]); q.resize((1920, 1080), 0).save(D2 / '老鼠_在暗渠里_4倍.png'); q.save(D2 / '老鼠_在暗渠里_原大.png')
    F = []; x = -60.
    for a, n, dx in (('wait', 18, 0), ('run', 8, 4), ('blown', 6, -5.4), ('shiver', 12, 0), ('wait', 6, 0), ('run', 24, 5), ('sit', 24, 0)):
        for i in range(n): x += dx; F.append(at([(C[a][i % len(C[a])], round(x), 1)]).crop((130, 130, 370, 220)))
    film(F, D2 / '动图_老鼠.gif')
