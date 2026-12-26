"""动起来第 1 轮（12-25）：平时站着、走着，让身上挂的东西晚一格到两格跟上，停下时再荡一下。大个、驼叔、路人03、顶姐、枯木、路人13、茶客16、盖盖。
原来的格号、动作名、格子大小、脚的位置不动。走路那 8 格原地重画；站着的过渡格接在图的最后面，只把 idle（大个还有 watch）里每次换姿势的头一格换成过渡格，总长不变。
  python3 -B huang.py 比 [谁…]                 和现在的（装着的，或审过等着装的）比：哪几格变了、脚对不对、有没有掉渣
  python3 -B huang.py 看 图.png 倍 谁 [格…]    旧的在上，新的在下
第 2 轮（R2、HG、TURN）接着加：七位路人和数哥、讨价还价四位、转身。
  python3 -B huang.py 出 [谁…]                 写到 art/characters/_新设计/正式/平时动作3/<谁>/（第 3 轮：五位真正面在 zheng.py，07 17 18 讨价还价）"""
import sys, json, os, numpy as np; from PIL import Image; from scipy import ndimage as ndi
_Q = sys.argv[:]; sys.argv = ['x', 'no']
import si, zheng, lian, ping, pai3 as P3, pai4 as P4, pai5 as P5, pai as PA, tou as T, ju as J, crowd as K, dong8 as E8
W = dict(daz='sand_sentry', tuo='sand_porter', mo='sand_crowd_03', ding='sand_crowd_08', mu='sand_crowd_05', duo='sand_crowd_13', dai='sand_crowd_16', gai='sand_gaigai',
         shi='sand_crowd_01', shu='sand_pacer', niao='sand_crowd_10', gen='sand_crowd_09', lei='sand_crowd_15', hu='sand_crowd_17', guo='sand_crowd_07',      # 第二行是第 2 轮
         bei='sand_crowd_02', wo='sand_crowd_04', gui='sand_crowd_06', xie='sand_crowd_11', chong='sand_crowd_12', ke='sand_crowd_14', lin='sand_crowd_18')      # 第三行只加讨价还价、转身
PIN = dict(shi=(True, True), lei=(False, False), chong=(True, False), dai=(False, False))      # 收过边光的几位（bian.py）：画出来跟装着的本来就不一样了，底子接哪种在这儿写死，不拿第 0 格去比
R2 = ('shi', 'shu', 'niao', 'gen', 'lei', 'hu', 'guo', 'ding', 'gai')      # 第 2 轮走路重画的
Z = '../../art/characters/_新设计/正式/平时动作3'      # 第 1 轮审过的在 平时动作/，不动它；这里是在它后头接着加的，格号一样
def P(le=0, dy=0, was=None, sw=(0, 0), **k): return dict(le=le, dy=dy, was=was or (le, dy), swing=sw, **k)
# 路人共用的过渡格。was = 上一格身子在哪，挂着的东西还留在那儿；sw = 荡出去几像素；hl hd = 头比身子早到、晚到
CROWD = dict(停1=P(.8, 1.3, (2, .2), (2.2, .9), hl=.5, hd=.4), 停2=P(-.3, .4, (.4, .8), (-1.5, -.4), hl=-.4), 沉=P(0, .5, (0, 0), (0, -.3), hd=-.5), 起=P(0, .3, (0, .8), (0, .6), hd=.5),
             探=P(1.8, .7, (0, 0), (-1.4, 0), hl=1.3), 收=P(1.6, .6, (4, 1.4), (1.5, 0), hl=-.8, e='-'), 回头=P(-.7, .2, (0, .6), (.9, 0), bk=.5), 转回=P(.4, .3, (-1.4, 0), (-1.5, .2), hl=.4))
NOTE = '走过来刚站住放一遍：挂着的东西晚一格荡过去，再荡回来。站着的人会反复放 idle，所以不放进 idle 里，要接在 walk 后头；不接也不影响'
def trans(F, n):
    """[0,0,2,2,2,…] → 每次换姿势，新姿势的头一格换成过渡格。n = {名字: 格号}。只有一格的不换；总长不变"""
    o = list(F)
    for i in range(1, len(F)):
        a, b = F[i-1], F[i]
        if a == b or i+1 >= len(F) or F[i+1] != b: continue
        k = {(0, 1): '沉', (4, 1): '沉', (1, 0): '起', (0, 2): '探', (1, 2): '探', (3, 0): '收', (2, 0): '收', (0, 4): '回头', (1, 4): '回头', (4, 0): '转回'}.get((a, b))
        if k: o[i] = n[k]
    return o
HD = dict(jar='head')
DING = dict(停1=dict(HD, hip=(34.6, 50.9), neck=(36.4, 39.4), skirt=-1.7, leaf=1.6), 停2=dict(HD, hip=(34.2, 50.3), neck=(35.2, 38.7), skirt=1.4, leaf=-1.2), 沉=dict(HD, hip=(34.4, 50.1), neck=(35.6, 38.9), leaf=-.6, skirt=.3), 起=dict(HD, hip=(34.4, 50.4), neck=(35.6, 38.5), leaf=.8, skirt=-.3),
            探=dict(HD, neck=(36.9, 38.6), skirt=1.2, leaf=-1.4, eyes='s'), 收=dict(HD, neck=(36.4, 39), skirt=-1.3, leaf=1.4, eyes='-'), 回头=dict(HD, neck=(35, 38.5), skirt=-1, leaf=1, eyes='-'), 转回=dict(HD, neck=(35.4, 38.5), skirt=1, leaf=-1))
N1 = ((30, 27.6), (26.4, 38.8), (37, 41.8))
DAZ = dict(停1=dict(dy=1.2, sag=-.6, sway=-1.9, tail=-2.2, head=(44.6, 20.8), tilt=8, near=((30, 27.6), (26, 39), (37, 42.2)), ear=-6), 停2=dict(dy=.7, sag=1.5, sway=1.4, tail=.4, head=(44, 21), tilt=7, near=((30, 27.6), (26.2, 38.8), (37, 42)), ear=12), 停3=dict(dy=.1, sag=.2, sway=-.7, tail=1.4, tilt=6),
           沉=dict(dy=.5, sag=-.3, head=(44, 20.1), near=((30, 27.6), (26.5, 38.4), (37, 41.4)), sway=.4), 起=dict(dy=.4, sag=.9, head=(44, 20.8), near=((30, 27.6), (26.4, 38.4), (37, 41.4)), sway=-.4),
           甩=dict(tail=2.6, ear=-30, sway=.3), 甩2=dict(tail=-1.8, ear=16, dy=.2, shut=1))
TUO = dict(停1=dict(dy=1.2, k=.7, head=(57.8, 27.6), tilt=7, bask=(.6, -1.4, 2.6), hop=.9, sway=-1.6, tail=-1.6, near=((39.8, 46.6), (47.8, 43))), 停2=dict(dy=2.1, k=1.2, head=(57, 29.4), tilt=9, shut=1, lip=1, bask=(0, 1, -1.8), sway=1.3, tail=.6, near=((39.4, 47.4), (47.4, 42.6)), far=((49, 46.4), (53, 41.6))), 停3=dict(dy=.9, k=.4, head=(56.8, 28.2), tilt=6, lip=.3, bask=(0, .3, 1), sway=-.6, tail=1.5),
           沉=dict(dy=.6, head=(57, 27.2), tilt=6, bask=(0, -.6, -.3), lip=.4, sway=.3), 起=dict(dy=.5, head=(56.7, 28.4), tilt=8, bask=(0, .7, .6), lip=.2, sway=-.3), 甩=dict(ear=-26, tail=2.6, dy=.2), 甩2=dict(ear=14, tail=-1.6, shut=1))
SHU = dict(停1=dict(J.cnt(0, 0, .9), dy=1.4, lean=.8, head=(46.8, 20.6), tilt=9, sway=1.8, hem=-.6, sc=2.2, tl=-1.6, ant=-.6, ant2=1.4), 停2=dict(J.cnt(0, 0, .4), dy=.6, head=(46, 20), tilt=8, sway=-1.4, hem=1.2, sc=.6, tl=1.4, ant=-1.4, ant2=-2), 停3=dict(J.cnt(0), head=(46, 19), sway=.5, sc=-1.2, tl=.6, ant=.4, ant2=1))
SW = dict(shi=.6, hu=.8)      # 石头、螺壳是硬东西，荡得小
# 讨价还价重演的四位：一个人一个法子。名字: 姿势；FR 是放的次序，总长跟原来一样
HG = dict(
    bei=dict(掂=P(.2, 1.4, arm=1, hg=dict(g=2.5, b=(0, 1.8))), 递=P(2.4, .2, arm=1, hg=dict(g=-4, b=(4.4, -4.4), m=1)), 递稳=P(2.6, .7, arm=1, hg=dict(g=1.5, b=(4.4, -2.8))), 缩=P(-.4, 1., arm=1, e='-', hg=dict(g=8, b=(-1.4, .6))),
             合=P(-1.2, 1.9, arm=1, e='-', hg=dict(g=15, b=(-3.4, 1.4))), 开=P(.6, -.7, arm=1, e='O', hg=dict(g=-7, b=(-1, -.4), m=2)), 落=P(0, .8, arm=1, hg=dict(g=2.5, b=(0, 1.2)))),
    wo=dict(吸=P(-.4, .9, arm=1, hg=dict(hd=(-2.4, .8), up=.7, s=(-1.5, 30, 54), h=(5, 4))), 探=P(1., 0, arm=2, hg=dict(hd=(3.6, -1.6), up=1.2, s=(0, 30, 54), h=(9.6, 1))), 壳到=P(1., .5, arm=2, hg=dict(hd=(3, -.4), up=1.05, s=(4.5, 40, 55, 1.4, .3), h=(10.4, 2.4))),
            一只眼=P(1., .4, arm=2, do=1, hg=dict(hd=(3.2, .2), up=1.05, s=(2.5, 40, 55, 1, 0), h=(9.8, 2.8))), 缩头=P(-.8, 1.1, arm=0, e='-', hg=dict(hd=(-5.4, 1.4), up=.35, s=(-3, 26, 54, -.8, .4))), 冒=P(-.4, .5, arm=0, e='O', hg=dict(hd=(-3.4, .4), up=1.25, s=(-.6, 30, 54))), 磨=P(.6, .6, arm=1, hg=dict(hd=(1, .4), up=.9, s=(1, 40, 55), h=(8, 3.4)))),
    ke=dict(蹲=P(0, .6, arm=1, e='-', hg=dict(y=1.6, cap=(3, 0, 1.6), h=(5, 4.4), tail=2)), 踮=P(.4, -.4, arm=3, e='O', hg=dict(y=-2.4, cap=(-2, 0, 1.4), h=(6, -5.4), tail=0)), 帽起=P(.6, 0, arm=3, e='O', hg=dict(y=-1.8, cap=(-10, -1, -3.2), h=(7, -6), m=1, tail=6)), 落=P(.6, .4, arm=1, hg=dict(y=1., cap=(-3, 0, -3.4), h=(8, 2), tail=6)),
            砸=P(.6, .8, arm=1, e='-', hg=dict(y=1.8, cap=(8, .8, 2.6), h=(7, 4), tail=2)), 左=P(-.8, .4, bk=.4, arm=0, e='-', hg=dict(y=.4, cap=(-7, -.6, 0), tail=1)), 右=P(1.2, .4, arm=0, e='-', hg=dict(y=.4, cap=(6, .8, .2), tail=4)), 凑=P(3.4, 1, arm=1, hg=dict(y=.4, cap=(4, .4, .2), h=(9.6, 1), tail=5))),
    dai=dict(吸=P(-1., -.2, (0, .4), (.8, -.6), arm=1, hg=dict(n=-12, sn=.7, h=(4.6, 4.4))), 甩=P(2.6, .6, (-1, 0), (-2., -.3), arm=2, hg=dict(n=9, nd=1.4, h=(11, .6))), 袋到=P(2.4, 1., (2.6, .6), (2.4, 1.2), arm=2, hg=dict(n=3, nd=.6, h=(10.4, 2))), 稳=P(2.4, .7, (2.4, .8), (-.7, .1), arm=2, hg=dict(n=0, h=(9.8, 2.8))),
             闻=P(1.8, .5, (2.4, .7), (0, 0), arm=1, hg=dict(n=-8, sn=1.1, h=(8, 4))), 摇=P(-1.6, .6, (1.8, .5), (2., 0), bk=.35, arm=0, e='-', hg=dict(n=8)), 袋回=P(-1.4, .9, (-1.6, .6), (-1.8, .8), arm=0, e='-', hg=dict(n=5, nd=-1.4))))
HG.update(
    guo=dict(托=P(.2, .5, arm=1, hg=dict(h=(6, 1.4), fl=1)), 递=P(1.6, -.2, arm=1, e='O', hg=dict(h=(9, -1.2), p=.6, m=1, fl=-1.4)), 递稳=P(1.4, .3, arm=1, hg=dict(h=(9, -.2), p=0, fl=1)), 吸=P(-.6, .1, arm=1, e='O', hg=dict(h=(6, 2), p=.8, b=(-.6, -.6), m=1, fl=-1)),
             鼓=P(-.4, 0, arm=1, e='-', hg=dict(h=(6.4, 3), p=2.6, b=(0, -.8), lf=1)), 鼓满=P(-.2, 0, arm=1, e='-', hg=dict(h=(6.8, 3.2), p=4.6, b=(0, -1.4), lf=2)), 鼓颤=P(.2, 0, arm=1, e='-', hg=dict(h=(6.8, 2.6), p=4, b=(.6, -1.2), lf=2)), 漏=P(.8, .4, arm=1, e='O', hg=dict(h=(7.4, 1.6), p=-1, b=(.6, .4), m=3, lf=1)),
             瘪=P(.4, .8, arm=1, e='-', hg=dict(h=(5, 4), p=-3.6, b=(-.2, 1.4), fl=3)), 弹=P(0, 0, arm=1, hg=dict(h=(5.6, 2), p=1, b=(0, -.4), fl=-1.6))),
    hu=dict(蹲=P(-.4, .6, arm=1, hg=dict(g=(-4, 36, 54, 0, .4), hd=(-1, .8), h=(5, 6))), 压=P(.8, .4, arm=1, hg=dict(g=(17, 37, 55, .6, 0), hd=(0, 1.6), h=(9, 5))), 压到=P(1, .9, arm=1, e='O', hg=dict(g=(45, 35, 53, .6, -.4), hd=(1.4, 4), h=(10, 4.4))), 压稳=P(1, .7, arm=1, hg=dict(g=(40, 35, 53, .6, -.4), hd=(1.4, 3.4), h=(10, 5))),
            眨=P(1, .7, arm=1, e='-', hg=dict(g=(41, 35, 53, .6, -.4), hd=(1.4, 3.6), h=(10, 5))), 仰=P(.2, .2, arm=1, hg=dict(g=(12, 36, 54), hd=(-.6, .4), h=(7, 5.4))), 仰到=P(-.6, 0, arm=1, e='O', hg=dict(g=(-7, 35, 55), hd=(-1.6, -2), h=(8, 1))), 落=P(-.2, .5, arm=1, hg=dict(g=(1.6, 36, 54), hd=(-.6, .2), h=(8, 4)))),
    lin=dict(竖一=P(.4, .3, arm=1, hg=dict(n=1, h=(10.4, .4), tl=-13, t=.6)), 一稳=P(.6, .5, arm=1, hg=dict(n=1, h=(10.6, 1.4), tl=-10, t=-.4)), 竖二=P(1.4, .2, arm=1, e='O', hg=dict(n=2, h=(11, -.4), tl=-17, t=1)), 二稳=P(1.6, .5, arm=1, hg=dict(n=2, h=(11, .8), tl=-13, t=-.6)), 缩=P(-.6, .9, arm=1, e='-', hg=dict(h=(2.6, 5), tl=5, fl=.2, t=-1)),
             炸=P(-.8, -.3, arm=1, e='O', hg=dict(h=(4, 3), tl=-3, fl=1.15, t=2.6)), 炸满=P(-.7, .1, arm=1, e='O', hg=dict(h=(4, 3.6), tl=-1, fl=.95, t=1.6)), 收=P(-.4, .5, arm=1, e='-', hg=dict(h=(3.4, 4.4), tl=2, fl=.4, t=-.8)), 抖=P(0, .3, arm=1, e='-', hg=dict(h=(3.6, 4), fl=-.1, t=.6))))
FR = dict(guo='5 5 托 递 递稳 递稳 递稳 吸 鼓 鼓满 鼓颤 鼓满 鼓颤 漏 瘪 瘪 瘪 弹 5 5', hu='5 5 蹲 压 压到 压稳 压稳 压稳 眨 压稳 压稳 仰 仰到 仰到 仰到 落 5', lin='5 5 竖一 一稳 一稳 竖二 二稳 二稳 二稳 缩 炸 炸满 炸满 炸满 收 抖 5 5',
          bei='5 5 掂 递 递稳 递稳 递稳 缩 合 合 合 合 开 开 落 0 0', wo='5 5 吸 探 壳到 壳到 壳到 一只眼 一只眼 壳到 缩头 缩头 缩头 冒 冒 冒 磨 磨 吸 0', ke='5 5 蹲 踮 帽起 帽起 落 砸 砸 左 右 左 右 凑 凑 凑 0', dai='5 5 吸 吸 甩 袋到 稳 稳 闻 稳 闻 稳 摇 袋回 袋回 吸 甩 袋到 稳 0')
# 转身：头先回过去、身子沉一下；身子转到一半，看着最窄；再从那一边展开，挂着的东西最后荡过来。一共半秒，跟原来「站三格翻过来再站两格」一样长
TURN = dict(转1=P(-.5, 1., (0, 0), (-1., 0), bk=.5, nx=.88), 转2=P(0, .4, (-.5, 1), (1.6, .4), bk=1, nx=.62), 转3=P(.5, 1.1, (-1.2, .4), (-2.2, .4), nx=.7), 转4=P(-.2, .4, (.6, 1), (1.4, -.3), nx=.93))
TNOTE = '转身：头先回过去，身子沉一下转过来，挂着的东西最后荡到。最后一格已经朝左：放完再翻面'
DTURN = dict(转1=dict(HD, hip=(34.4, 51), neck=(35.2, 39.4), skirt=1.2, leaf=-1, eyes='-'), 转2=dict(HD, turn=1, hip=(35, 50.6), neck=(35.4, 39), skirt=-2.4, leaf=1.4, feet=((34, 0), (38, 0)), eyes='-'), 转3=dict(HD, hip=(34.8, 51.2), neck=(36.2, 39.6), skirt=2.8, leaf=1.6, feet=((33.4, 0), (38.4, 0)), jy=-.6), 转4=dict(HD, hip=(34.4, 50.4), neck=(35.4, 38.8), skirt=-1.4, leaf=-1.2))      # 顶姐头上有罐子：慢慢转，罐子不离手
TF = dict(转1=P(-.7, 1.1, (.4, 0), (-1.2, .2), bk=.5, hl=-.6), 正面=dict(front=1), 转3=P(.8, 1.2, (-1.4, .4), (-2.4, .4), hl=.5), 转4=P(-.2, .4, (.6, 1), (1.4, -.3)))      # 这五位身子大：当中是真正面（zheng.py），前后都不压窄
CELLS = {}; R1 = ('mo', 'ding', 'mu', 'duo', 'dai', 'gai'); ROUND = ('mo', 'mu', 'duo', 'dai', 'shi', 'niao', 'gen', 'lei', 'hu', 'guo')      # 有停下那一荡和换姿势过渡格的
def cells(n):
    """[(素, 带光)]，过渡格在后头；和过渡格的 {名字: 第几格}"""
    if n in CELLS: return CELLS[n]
    c = si.clean
    if n in ('daz', 'tuo', 'ding', 'shu'):
        f, Q, X = {'shu': (J.shuge, J.SHU0, SHU), 'daz': (T.daz, T.DAZ, DAZ), 'tuo': (J.tuo, J.TUO, TUO), 'ding': (T.ding, None, {**DING, **DTURN})}[n]; A = [T.bake(f(q)) for q in Q] if Q else list(T.cells('ding')); B_ = [T.bake(f(q)) for q in X.values()]
        if n == 'ding': M2 = lambda q: tuple(E8.mir(np.array(a)) for a in q); B_[-2:] = [M2(q) for q in B_[-2:]]; B_.append(M2(A[0])); X = {**X, '转5': 0}
    elif n == 'gai':
        R, L = si.cells('gai'); A = list(zip(R, L)); g = P3.gai_ns(); _, v_ = K.SAMPLE[13]; X = {**CROWD, '回头': P(-.7, .2, (0, .6), (.9, 0), e='-')}; B_ = []
        for q in X.values(): s = g['B'](q, {**v_, 'R': P3.GNU, 'mv': K.MV_GAI}); g['nut'](s); a = np.array(s.tidy().im()); B_.append((a, T.lit(a, 1, a[..., 3] > 0)))
    else:
        f, _h, i = (P5.ST5 if n in P5.ST5 else P4.ST4 if n in P4.ST4 else P3.ST3 if n in P3.ST3 else si.STR)[n][1:4]; M = P5 if n in P5.ST5 else P4 if n in P4.ST4 else P3 if n in P3.ST3 else PA; X = {}
        V = {**K.SAMPLE[i][1], **(dict(sx=1, sy=1) if M is P5 else {})}; w_ = lambda q: {**q, 'swing': tuple(z*SW.get(n, 1) for z in q['swing'])}
        if n in ROUND: X.update({k: w_(q) for k, q in CROWD.items()})
        X.update(HG.get(n, {})); X.update({k: w_(q) if 'swing' in q else q for k, q in (TF if n in zheng.ZF else TURN).items() if n != 'wo' or k == '正面'})
        A = si.cells(n)[0] if M is PA or n == 'lin' else (P5.bake5 if M is P5 else P4.bake4 if M is P4 else P3.bake3)(n)[0]; O = [c(q) for q in OLD(n)[1]]
        def draw(q):
            s = M.B(dict(q), V); (zheng.ZF[n] if q.get('front') else f)(s); s.a[64:] = False; return c(M.rim(np.array(s.tidy().im())))
        a0 = draw({}); num = W[n][-2:]; plain = (c(A[0]) == O[0]).all(); fix = (lambda L: L) if (a0 == O[0]).all() else lambda L: lian.FIX(num, L)
        if n == 'bei':                                                                                     # 02 的篮子后来单独调过颜色：从装着的图里把那几个颜色的对照抄过来
            m_ = {}; fx = fix
            for p, q in zip(fx([*map(c, A)]), O):
                e_ = (p != q).any(-1)
                for u, z in zip(p[e_], q[e_]): m_[tuple(u)] = z
            def fix(L):
                L = [q.copy() for q in fx(L)]
                for q in L:
                    y_ = {k: (q == np.array(k)).all(-1) for k in m_}
                    for k, e_ in y_.items(): q[e_] = m_[k]
                return L
        if n in PIN: plain, k_ = PIN[n]; fix = (lambda L: L) if k_ else lambda L: lian.FIX(num, L)
        else: assert (fix([a0])[0] == O[0]).all(), '第 0 格画得跟原来不一样，底子没接对'
        A = [*map(c, A)] if plain else fix([*map(c, A)])
        if n not in R2+R1 and n not in PIN: A = O+A[len(O):]                                                                # 只加新格的，原来的一个像素不动
        B_ = fix([a0]+[draw(q) for q in X.values()])[1:]
        for k, i in {k: i for i, k in enumerate(X)}.items():
            if k in ('转3', '转4'): B_[i] = E8.mir(B_[i])
        if n != 'wo': X['转5'] = 0; B_.append(E8.mir(A[0]))
        A = [(a, a) for a in A[:len(O)]]; B_ = [(a, a) for a in B_]
    CELLS[n] = [(c(a), c(b)) for a, b in A+B_], {k: len(A)+i for i, k in enumerate(X)}; return CELLS[n]
def anims(n, j, N):
    A = j['anims']; F = A['idle']['frames']
    if n == 'shu': A['settle'] = dict(frames=[N[k] for k in SHU], loop=False, note=NOTE); return
    if n == 'daz':
        a, b, c, d, e, x, y = (N[k] for k in DAZ); A['idle']['frames'] = [0, 0, d, 1, 1, 1, 1, e, 0, 0, 0, 0]      # 站着喘：原来两格来回，一共还是 1.2 秒
        w = A['watch']['frames']; w[:18] = [0, 0, d, 1, 1, 1, 1, e, 0, 0, x, y, 0, d, 1, 1, e, 0]; A['settle'] = dict(frames=[a, b, c], loop=False, note=NOTE)
    elif n == 'tuo':
        a, b, c, d, e, x, y = (N[k] for k in TUO); A['idle']['frames'] = [0, 0, 0, d, 1, 1, 1, 1, e, 0]; A['settle'] = dict(frames=[a, b, c, 0, 0, x, y, 0], loop=False, note=NOTE)
    elif '停1' in N: A['idle']['frames'] = trans(F, N); A['settle'] = dict(frames=[N['停1'], N['停2']], loop=False, note=NOTE)
    if '停1' in N: A['idle']['note'] += '。换姿势那一格，挂着的东西晚一格跟上'
    if n in FR: q = [int(k) if k.isdigit() else N[k] for k in FR[n].split()]; assert len(q) == len(A['haggle']['frames']), (n, len(q)); A['haggle']['frames'] = q
    if n == 'wo': q = A['turn']['frames']; assert q == [19, 20, 20, 23, 23, 24, 25]; A['turn']['frames'] = [19, 20, N['正面'], N['正面'], 23, 24, 25]; A['turn']['note'] = '头缩进壳里，壳转过来口朝着人，探出来看一眼，再缩回去从那一头伸出来。最后一格已经朝左：放完再翻面'
    if '转1' in N: A['turn'] = dict(frames=[N['正面' if i == 2 and '正面' in N else f'转{i}'] for i in range(1, 6)], loop=False, note=TNOTE)
def make(n):
    w = W[n]; j, O = ping.load(w, 1 if n == 'gai' else True) if 0 else OLD(n); C, N = cells(n); j = json.loads(json.dumps(j)); k0 = j['count']; assert len(C) == k0+len(N), (len(C), k0); anims(n, j, N); j['count'] = len(C)
    for k, z in (('eyes', None), ('look', 0)):
        if k in j: j[k] = j[k]+[z]*len(N)
    if n == 'daz': T.EYE.clear(); [T.daz(q) for q in DAZ.values()]; j['eyes'][k0:] = list(T.EYE); T.EYE.clear(); [T.daz(q) for q in T.DAZ[15:23]]; j['eyes'][15:23] = list(T.EYE)
    if n == 'shu':
        for q, k in [(J.SHU0[i], i) for i in range(6, 14)]+[(q, k0+i) for i, q in enumerate(SHU.values())]: J.EYE.clear(); J.shuge(q); j['eyes'][k] = J.EYE[-1]      # 走路时头动了，眼睛在哪也跟着改
    if 'tops' in j: j['tops'] = [int(np.where(q[1][..., 3].any(1))[0][0]) for q in C]
    return j, O, C
def OLD(n):
    """拿来比的旧图：审过等着装的优先，再是装着的；不看这轮自己出的"""
    return ping.load(W[n], False if not os.path.exists(f'../../art/characters/_新设计/正式/重画/{W[n]}') else 2)
foot = lambda a: (lambda y, x: (int(y.max()), int(x[y == y.max()].min()), int(x[y == y.max()].max())))(*np.nonzero(a[..., 3]))
def crumbs(a): l, c = ndi.label(a[..., 3] > 0, np.ones((3, 3))); return sorted(int(z) for z in ndi.sum(a[..., 3] > 0, l, range(1, c+1)))[:-1]
def cmp(n):
    j, O, C = make(n); d = [i for i, a in enumerate(O) if (si.clean(a) != C[i][1]).any()]; bad = []
    for i, (_, b) in enumerate(C):
        p = foot(O[i] if i < len(O) else O[0]); q = foot(b); xs = np.nonzero(b[..., 3])[1]
        t_ = i in j['anims'].get('turn', {}).get('frames', []) and i >= len(O)                          # 转身时脚本来就要换边，只查踩没踩在地上
        if p[0] != q[0] or not t_ and (abs(p[1]-q[1]) > 2 or abs(p[2]-q[2]) > 2): bad.append((i, '脚', p, q))
        if set(np.unique(b[..., 3]))-{0, 255} or xs.min() < 1 or xs.max() > 78 or b[0, :, 3].any(): bad.append((i, '半透明或碰边'))
        if len(crumbs(b)) > len(crumbs(O[i] if i < len(O) else O[0])): bad.append((i, '掉渣', crumbs(b)))
    print(n, W[n], len(O), '→', len(C), '变了的旧格', d, '毛病', bad); return bad
if __name__ == '__main__':
    if _Q[1] == '比': [cmp(n) for n in _Q[2:] or W]
    if _Q[1] == '看':
        z, n = int(_Q[3]), _Q[4]; j, O, C = make(n); F = [int(k) for k in _Q[5:]] or [15+i for i in range(8)]; A0 = OLD(n)[0]['anims']
        rows = [[O[i] for i in F], [C[i][1] for i in F]] if not _Q[5:] or _Q[5].isdigit() else 0; o = Image.new('RGB', (len(F)*62*z, 2*68*z), '#b98f73')
        for h, r in enumerate(rows):
            for k, a in enumerate(r): q = Image.fromarray(a[:, 9:71].copy()).resize((62*z, 68*z), 0); o.paste(q, (k*62*z, h*68*z), q)
        o.save(_Q[2])
    if _Q[1] == '出':
        for n in _Q[2:] or W:
            assert not cmp(n), n; j, O, C = make(n); w = W[n]; c = j['cols']; d = f'{Z}/{w}'; os.makedirs(d, exist_ok=True)
            for k, x in ((1, ''), (0, '_素')):
                if not os.path.exists(f'{si.G}{w}/{w}{x}.png'): continue
                o = Image.new('RGBA', (c*80, 68*-(-len(C)//c))); [o.paste(Image.fromarray(q[k]), (i % c*80, i//c*68)) for i, q in enumerate(C)]; o.save(f'{d}/{w}{x}.png')
            json.dump(j, open(f'{d}/{w}.json', 'w'), ensure_ascii=False, indent=1); print('写了', d)
