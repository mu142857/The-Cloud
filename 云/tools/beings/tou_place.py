"""三处偷的人放进集市里看（不开 Godot）：python3 -B tou_place.py 布 | 罐 | 菜。对比图、六屏、动图写进 正式/三处偷/。算法同 crowd_place.py。"""
import sys; which = sys.argv[1]; sys.argv0 = list(sys.argv); sys.argv = ['x']; sys.dont_write_bytecode = True
from crowd_place import *
import tou
D = Path(tou.DST3); WHERE = ''                                # WHERE：一个人有几个去处时，指明哪一块
def stage(cam, who, octo_at, part='afternoon'):
    """底图、章鱼那一层、谁站哪。返回 draw(格, 朝向, 影子?, 别的东西) → 480×270"""
    e = np.zeros((68, 80, 4), np.uint8); base, clean, _ = shot(cam, part, crowd_new, {who: (e, 1)}, octo_at); base = np.array(base); o = (base != clean).any(-1)
    r = next(x for k in ('residents', 'patrols') for x in J(游 / 'data/world.json')['planets']['sand'][k] if x['who'] == who and part in x['when'] and WHERE in ('', x['area'])); b = next(x for x in J(游 / 'data/maps/sand.json')['blocks'] if x['id'] == r['area'])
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
if which == '鼾':
    C, K = tou.out('han'); L = lambda i: C[i][1]; who = 'sand_potseller'; jr = tou.jar()[0]
    r = next(x for x in J(游 / 'data/world.json')['planets']['sand']['residents'] if x['who'] == who); cam = [6670+int(r['at'])-250, 110]; draw, X, Y = stage(cam, who, (6670+int(r['at'])+84, 312)); old = cellof(游 / 'art/patrol', who, 0); bx = X-cam[0]; by = Y-cam[1]; box = (bx-72, by-78, bx+112, by+17)
    def tie(q):                                                                                         # 照 pickings.gd 的 string：线从手指 (13,-17) 垂到罐口 (21,-17)
        q = q.convert('RGBA'); q.alpha_composite(I.fromarray(jr), (bx+21-10, by-17)); a, z = np.array([13, -17.]), np.array([21, -17.])
        for i in range(13): k = i/12; u = a+(z-a)*k+[0, 3*np.sin(k*np.pi)]; q.putpixel((bx+round(u[0]), by+round(u[1])), (226, 200, 160, 255))
        for i in range(-4, 5): q.putpixel((bx+21+i, by-17), (204, 172, 130, 255))
        return q.convert('RGB')
    d = lambda i: draw([(L(i), 1, 0)]); P = [('现在的', draw([(old, 1, 0)])), ('换上新的，打盹', d(0)), ('头往下沉', d(2)), ('startle 猛一沉', d(5)), ('startle 惊醒', d(6)), ('startle 回头看', d(7)), ('startle 看前面', d(8)), ('数第一只', d(9)), ('数第二只', d(10)), ('数到第三只，眼皮沉了', d(11)), ('又睡着了', d(12)), ('偷过以后，线拴在手指上', tie(d(1)))]
    ctr = lambda q: q.crop(box); board([(t, ctr(q)) for t, q in P], D / '鼾叔_街上_4倍.png'); w = I.new('RGB', (480*4, 270), (34, 22, 24)); [w.paste(q, (480*i, 0)) for i, q in enumerate((P[0][1], P[1][1], P[4][1], P[11][1]))]; w.save(D / '鼾叔_四屏_原大.png'); w.convert('L').resize((960, 135), 1).save(D / '鼾叔_四屏_去色缩小.png')
    F = []
    for n, (i, f, a) in enumerate(seq(K, [('idle', 3, 1), ('startle', 2, 1), ('idle', 3, 1), ('startle', 2, 1)])): q = d(i); F.append(ctr(tie(q) if n >= 50 else q))
    film(F, D / '动图_鼾叔.gif'); tou.look('han', str(D / '鼾叔_每一格_5倍.png'))
if which == '淘':
    C, K = tou.out('tao'); L = lambda i: C[i][1]; who = 'sand_dredger'; cam = [2850, -1330]; draw, X, Y = stage(cam, who, (2960, -1141)); old = cellof(游 / 'art/patrol', who, 0); bx = X-cam[0]; by = Y-cam[1]; box = (bx-92, by-78, bx+92, by+17); ctr = lambda q: q.crop(box); d = lambda i: draw([(L(i), -1, 0)])
    P = [('现在的', draw([(old, -1, 0)])), ('换上新的，拄着歇', d(0)), ('dredge 下铲', d(4)), ('dredge 舀上来', d(6)), ('dredge 抡起来', d(7)), ('dredge 往身后甩', d(8)), ('dredge 掉了一坨在头上', d(10)), ('dredge 愣着', d(11)), ('dredge 抹脸', d(13)), ('listen 停下来听', d(21)), ('listen 掏出一团布', d(22)), ('look 抬头', d(24))]
    board([(t, ctr(q)) for t, q in P], D / '淘叔_渠边_4倍.png'); w = I.new('RGB', (480*4, 270), (34, 22, 24)); [w.paste(q, (480*i, 0)) for i, q in enumerate((P[0][1], P[1][1], P[5][1], P[11][1]))]; w.save(D / '淘叔_四屏_原大.png'); w.convert('L').resize((960, 135), 1).save(D / '淘叔_四屏_去色缩小.png')
    film([ctr(d(i)) for i, f, a in seq(K, [('dredge', 2.1, -1), ('idle', 7.6, -1)])], D / '动图_淘叔.gif'); tou.look('tao', str(D / '淘叔_每一格_5倍.png'))
    tou.PLUGS = False; q = tou.cells('tao'); c = K['cols']; w = I.new('RGBA', (c*80, -(-len(q)//c)*68)); [w.paste(I.fromarray(a[1]), (i % c*80, i//c*68)) for i, a in enumerate(q)]; w.save(D / 'sand_dredger/sand_dredger_没塞布.png'); tou.PLUGS = True
if which == '嫂':                                                                                      # 她还没有位置：先站到凉沟第一层菜台的图上，旁边放脆哥比一比
    C, K = tou.out('sao'); q = tou.cells('cui'); L = lambda i: C[i][1]; who = 'sand_greens'; cam = [8700, 130]; draw, X, Y = stage(cam, who, (8924-74, 300)); bx = X-cam[0]; by = Y-cam[1]; box = (bx-122, by-78, bx+62, by+17); ctr = lambda z: z.crop(box)
    d = lambda i, dx=-36: draw([(q[0][1], -1, 0), (L(i), -1, dx)]); P = [('和脆哥站一起', d(0)), ('慢吞吞眨眼', d(2)), ('往边上瞟', d(3)), ('把筐往上推', d(4)), ('走 1', d(6)), ('走 3', d(8)), ('走 5', d(10)), ('走 7', d(12))]
    board([(t, ctr(z)) for t, z in P], D / '菜嫂_街上_4倍.png'); w = I.new('RGB', (960, 270)); w.paste(P[0][1], (0, 0)); w.paste(P[0][1].convert('L').convert('RGB'), (480, 0)); w.save(D / '菜嫂_原大和去色.png')
    F = [ctr(draw([(q[0][1], -1, 0), (L(i), -1, -10-round(1.6*n))])) for n, (i, f, a) in enumerate(seq(K, [('walk', 2.4, -1)]))]; F += [ctr(draw([(q[0][1], -1, 0), (L(i), -1, -48)])) for i, f, a in seq(K, [('idle', 4.8, -1)])]; film(F, D / '动图_菜嫂.gif'); tou.look('sao', str(D / '菜嫂_每一格_5倍.png'))
if which == '漂':
    C, K = tou.out('piao'); L = lambda i: C[i][1]; who = 'sand_piaojie'; cam = [-120, -10]; draw, X, Y = stage(cam, who, (190, 180), 'noon'); old = cellof(游 / 'art/patrol', who, 0); bx = X-cam[0]; by = Y-cam[1]; box = (bx-92, by-100, bx+112, by+17); ctr = lambda q: q.crop(box); d = lambda i: draw([(L(i), -1, 0)])
    P = [('现在的', draw([(old, -1, 0)])), ('叼着绳子歇口气', d(0)), ('haul 叼住', d(2)), ('haul 往下拽', d(4)), ('haul 拽到底，脚踩住', d(6)), ('haul 松嘴', d(7)), ('haul 伸上去叼', d(9)), ('扭头往下看', d(10)), ('念叨', d(11))]
    board([(t, ctr(q)) for t, q in P], D / '漂姐_木架上_4倍.png'); w = I.new('RGB', (480*4, 270), (34, 22, 24)); [w.paste(q, (480*i, 0)) for i, q in enumerate((P[0][1], P[1][1], P[4][1], P[7][1]))]; w.save(D / '漂姐_四屏_原大.png'); w.convert('L').resize((960, 135), 1).save(D / '漂姐_四屏_去色缩小.png')
    film([ctr(d(i)) for i, f, a in seq(K, [('haul', 2.4, -1), ('idle', 3.6, -1)])], D / '动图_漂姐.gif'); tou.look('piao', str(D / '漂姐_每一格_5倍.png'))
if which == '糖':
    C, K = tou.out('tang'); L = lambda i: C[i][1]; who = 'sand_candy'; cam = [6800-250, 110]; draw, X, Y = stage(cam, who, (6884, 314)); old = cellof(游 / 'art/patrol', who, 0); bx = X-cam[0]; by = Y-cam[1]; box = (bx-72, by-78, bx+112, by+17); ctr = lambda q: q.crop(box); d = lambda i: draw([(L(i), 1, 0)])
    P = [('现在的', draw([(old, 1, 0)])), ('拉糖', d(0)), ('拉开', d(1)), ('扭头看另一头', d(2)), ('shout 吸气', d(3)), ('shout 鼓足了', d(4)), ('shout 喊', d(5)), ('shout 喊 2', d(6)), ('舔眼睛', d(9))]
    board([(t, ctr(q)) for t, q in P], D / '糖嫂_街上_4倍.png'); w = I.new('RGB', (480*4, 270), (34, 22, 24)); [w.paste(q, (480*i, 0)) for i, q in enumerate((P[0][1], P[1][1], P[6][1], P[8][1]))]; w.save(D / '糖嫂_四屏_原大.png'); w.convert('L').resize((960, 135), 1).save(D / '糖嫂_四屏_去色缩小.png')
    film([ctr(d(i)) for i, f, a in seq(K, [('idle', 4.6, 1), ('shout', 1.5, 1)])], D / '动图_糖嫂.gif'); tou.look('tang', str(D / '糖嫂_每一格_5倍.png'))
if which in ('店', '鞭'):
    n, who, cam, at_, name, o_ = {'店': ('dian', 'sand_diansao', [-1050, 205], None, '店嫂_店里', None), '鞭': ('bian', 'sand_bianshu', [-790, 200], None, '鞭叔_街上', None)}[which]
    import crowd_place; crowd_place.INSIDE = which == '店'; C, K = tou.out(n); L = lambda i: C[i][1]; r_ = next(x for x in J(游 / 'data/world.json')['planets']['sand']['residents'] if x['who'] == who); f_ = r_['facing']
    draw, X, Y = stage(cam, who, (X_ if (X_ := -1960+r_['at']+(-66 if which == '店' else -84)) else 0, Y_) if (Y_ := round(r_['y'])) else None, 'noon'); old = cellof(游 / 'art/patrol', who, 0); bx = X-cam[0]; by = Y-cam[1]; box = (bx-(92 if which == '店' else 112), by-78, bx+(92 if which == '店' else 72), by+17); ctr = lambda q: q.crop(box); d = lambda i: draw([(L(i), f_, 0)])
    T = {'店': [('叉腰，嚼着', 0), ('扭头看店里', 3), ('feed 弯腰抓', 6), ('feed 抱起来', 7), ('feed 往后收', 8), ('feed 撒出去', 9), ('feed 落下来', 10), ('feed 拍拍手', 12)], '鞭': [('坐着', 0), ('伸一下舌头', 3), ('crack 往后收', 5), ('crack 甩过头顶', 7), ('crack 啪', 8), ('crack 绳梢弹回来', 9), ('走', 17), ('掉头，缩成一团', 29)]}[which]
    P = [('现在的', draw([(old, f_, 0)]))]+[(t, d(i)) for t, i in T]; board([(t, ctr(q)) for t, q in P], D / f'{name}_4倍.png'); w = I.new('RGB', (480*4, 270), (34, 22, 24)); [w.paste(q, (480*i, 0)) for i, q in enumerate((P[0][1], P[1][1], P[5][1], P[7][1]))]; w.save(D / f'{name[:2]}_四屏_原大.png'); w.convert('L').resize((960, 135), 1).save(D / f'{name[:2]}_四屏_去色缩小.png')
    film([ctr(d(i)) for i, f, a in seq(K, {'店': [('idle', 4.6, 1), ('feed', 1.4, 1)], '鞭': [('idle', 3.2, 1), ('crack', 1.4, 1), ('idle', 1.6, 1)]}[which])], D / f'动图_{name[:2]}.gif'); tou.look(n, str(D / f'{name[:2]}_每一格_5倍.png'))
if which == '动':                                                                                      # 大个、绳姨的动作：各人待的地方，对比图、每一格、原大、动图
    import crowd_place
    for n, who, area, part, name, W_ in (('daz', 'sand_sentry', 'sand_huaishu', 'noon', '大个', (132, 100)), ('shen', 'sand_roper', 'sand_qu_s2', 'afternoon', '绳姨', (100, 120))):
        WHERE = area; crowd_place.INSIDE = n == 'daz'; r = next(x for k in ('residents', 'patrols') for x in J(游 / 'data/world.json')['planets']['sand'][k] if x['who'] == who and part in x['when'] and x['area'] == area); b = next(x for x in J(游 / 'data/maps/sand.json')['blocks'] if x['id'] == area); f_ = r['facing']
        X = b['at'][0]+r['at']; Y = b['at'][1]+round(r['y'])+1; cam = [X-240, Y-190]; draw, X, Y = stage(cam, who, (X-f_*70, Y-1), part); old = cellof(游 / 'art/patrol', who, 0); C, K = tou.out(n); L = lambda i: C[i][1]; by = Y-cam[1]; box = (240-W_[0], by-82, 240+W_[1], by+17); ctr = lambda q: q.crop(box)
        house = f"{area}/{r['house']}" if r.get('house') else None
        def d(i, f=f_, dx=0, t=()): q, ox, oy, _ = shine(C[i][0], X+dx, Y-1, f < 0, cam, area, 0., house); return draw([], [*t, (q, int(ox), int(oy))])                   # 照游戏的算法打光，用素图
        if n == 'daz':
            P = [('现在的', draw([(old, f_, 0)]))]+[(t, d(i, f, dx)) for t, i, f, dx in (('站着', 0, -1, 0), ('头先转', 2, -1, 0), ('再看背后', 3, -1, 0), ('走，落脚一沉', 16, -1, 0), ('摸缸', 38, 1, 7), ('摸到浅的，皱眉', 40, 1, 7), ('捏着绳结记数', 43, 1, 7), ('耳朵一动', 46, 1, 7), ('直起腰，看得见了', 48, 1, 7), ('捞', 24, -1, 0), ('发晕', 31, -1, 0))]
            F = [(i, f, 0) for i, f, a in seq(K, [('idle', 1.6, -1), ('about', .5, -1)])]; x = 0.
            for i in range(5): x += 2.6*(i < 3); F.append((K['anims']['walk']['frames'][i], 1, round(x)))
            F += [(i, 1, 7) for i, f, a in seq(K, [('count', 3.7, 1), ('idle', .6, 1), ('about', .5, 1)])]; x = 7.
            for i in range(24): x -= 2.6*(1 if i < 24 else 0); F.append((K['anims']['walk']['frames'][i % 8], -1, round(x)))
            F = [d(*q) for q in F]
        else:
            rp_ = np.zeros((35, 2, 4), np.uint8); rp_[:, 0] = (*tou.v0(tou.ROPE[3]), 255); rp_[:, 1] = (*tou.v0(tou.ROPE[1]), 255); T = [(rp_, X-18, Y-35)]                                   # 她走开的时候，井口那根绳子得由场景画着
            P = [('现在的', draw([(old, f_, 0)]))]+[(t, d(i, f, dx, T if dx else ())) for t, i, f, dx in (('攥着绳子', 0, -1, 0), ('往上够', 3, -1, 0), ('拽', 4, -1, 0), ('弯腰等', 6, -1, 0), ('底下动了', 7, -1, 0), ('走去泥袋那边', 18, 1, 12), ('停下抖绳子', 27, 1, 24), ('抖下去', 28, 1, 24), ('掉头', 38, 1, 24), ('跑回来', 32, -1, 12), ('点头', 8, -1, 0))]
            F = [(i, -1, 0, ()) for i, f, a in seq(K, [('tug', 2.2, -1), ('idle', 1.2, -1)])]+[(i, -1, 0, T) for i, f, a in seq(K, [('turn', .4, -1)])]; x = 0.
            for i in range(15): x += 1.6; F.append((16+i % 10, 1, round(x), T))
            F += [(i, 1, 24, T) for i, f, a in seq(K, [('shake', 1.1, 1), ('turn', .4, 1)])]; x = 24.
            for i in range(5): x -= 4.6; F.append((31+i, -1, max(0, round(x)), T))
            F += [(i, -1, 0, ()) for i, f, a in seq(K, [('tug', 2.2, -1)])]; F = [d(*q) for q in F]
        board([(t, ctr(q)) for t, q in P], D / f'{name}_动作_4倍.png'); w = I.new('RGB', (1920, 540)); [(w.paste(P[k][1], (480*i, 0)), w.paste(P[k][1].convert('L').convert('RGB'), (480*i, 270))) for i, k in enumerate((0, 1, 5, 7))]; w.save(D / f'{name}_四屏_原大和去色.png'); film([ctr(q) for q in F], D / f'动图_{name}.gif'); tou.look(n, str(D / f'{name}_每一格_5倍.png'))
if which == '葱':                                                                                      # 葱爷：老吊桥东头，葱家门口。背景 lianggou_look.py 拼（凉沟的），绳子和木桩是 9_老吊桥 的
    import subprocess, tempfile, crowd_place
    x0, y0 = 7871-240, -2429-190; f = tempfile.mktemp(suffix='.png'); src = (游 / 'tools/lianggou_look.py').read_text(); k_ = 'for l, q in zip(book["layers"], book["frames"][now])'; assert src.count(k_) == 1; src = src.replace(k_, 'for l, q in () if one["flag"] == "top_bridge" else zip(book["layers"], book["frames"][now])')      # 旧绞盘先不画，换成木桩和绳子
    subprocess.run([sys.executable, '-B', '-c', f"import sys; sys.path.insert(0, {str(游 / 'tools')!r}); __file__ = {str(游 / 'tools/lianggou_look.py')!r}\n"+'exec(compile(sys.stdin.read(), __file__, "exec"))', f, str(x0-5440), str(y0+3445)], input=src, text=True, check=True, cwd=游, capture_output=True); bg = I.open(f).convert('RGBA'); Path(f).unlink()
    桥 = 云 / 'art/sand_town/沙漠房子/待审/堵路/9_老吊桥'; B_ = J(桥 / '件.json')['拍']; C = tou.cells('cong'); crowd = cellof(正 / '路人', 'sand_crowd_09', 0)
    def d(i, beat, who=None, hx=7960):
        im = bg.copy(); top = [q for q in B_[beat] if q['层'] == 'top']; pic = lambda q: im.alpha_composite((z := I.open(桥 / q['图']).convert('RGBA')).crop((a_ := max(0, x0-q['at'][0]), b_ := max(0, y0-q['at'][1]), min(z.width, a_+480), min(z.height, b_+270))), (max(0, q['at'][0]-x0), max(0, q['at'][1]-y0)))
        [pic(q) for q in B_[beat] if q not in top]; im.alpha_composite(I.fromarray(C[i][1] if who is None else who), (7861-36-x0, -2429-63-y0)); [pic(q) for q in top]
        im.alpha_composite(I.fromarray(crowd_place.hero()), (hx-92-x0, -2429-100-y0)); return im.convert('RGB')
    A = tou.CONGA; R = lambda i: tou.ROPE_AT.get(i, '5_留下的'); box = (150, 85, 390, 220); c4 = lambda q: q.crop(box)
    P = [(t, d(i, R(i))) for t, i in (('平时，拽着绳', 0), ('桥一沉，被拖过去', 2), ('一屁股坐回来', 4), ('愣住', 7), ('葱叶竖起来，抬头看', 8), ('手一松', 11), ('往后倒', 12), ('坐倒', 13), ('抬头看桥', 16), ('卡住那一下，一缩', 17), ('撑着起来', 21), ('拍土', 24), ('往后退', 25), ('坐回小凳', 28), ('低头歇着', 30))]
    Q = [(t, c4(d(i, R(i), hx=7930))) for t, i in (('平时', 0), ('脸往后一甩', 33), ('甩回来', 34), ('胳膊肘抬起来', 36), ('反手指对岸', 37), ('又点一下', 38), ('直起来', 40), ('往后瞅绳上的结', 41), ('点头', 43))]
    board(Q, D / '葱爷_不肯放和看结_4倍.png'); w = I.new('RGB', (240*5, 270)); [(w.paste(Q[k][1], (240*i, 0)), w.paste(Q[k][1].convert('L').convert('RGB'), (240*i, 135))) for i, k in enumerate((0, 1, 2, 4, 7))]; w.save(D / '葱爷_不肯放和看结_原大和去色.png')
    F = [0]*8+A['refuse']['frames']+[0]*10+A['peek']['frames']+A['see']['frames'][:6]; M = {i: c4(d(i, R(i), hx=7930)) for i in sorted(set(F))}; film([M[i] for i in F], D / '动图_葱爷_不肯放和看结.gif')
    board([(t, c4(q)) for t, q in P], D / '葱爷_动作_4倍.png'); w = I.new('RGB', (1920, 540)); [(w.paste(P[k][1], (480*i, 0)), w.paste(P[k][1].convert('L').convert('RGB'), (480*i, 270))) for i, k in enumerate((0, 4, 8, 13))]; w.save(D / '葱爷_四屏_原大和去色.png')
    F = A['idle']['frames'][:40]+A['see']['frames']+A['let_go']['frames']+A['stool']['frames'][:30]; M = {i: c4(d(i, R(i))) for i in sorted(set(F))}; film([M[i] for i in F], D / '动图_葱爷.gif'); tou.look('cong', str(D / '葱爷_每一格_5倍.png'))
