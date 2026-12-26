"""屋里吊着的拆走以后，背后真正的墙（sand-touch，12-25，办法是 sand-air 的，见 打磨/规矩.md）：叫原来画这间屋子的脚本画两遍，一遍带、一遍不带吊着的那几件。
两遍不一样的格子换成不带的那遍，别处照成品一格不动。它落在墙上的影子也在里头，由吊着.py 交给那一件自己带着晃。吊着.py 叫 换()；单独跑 = 出对照图：python3 -B 真墙.py 图.png
哪几句画的是吊着的 → 表。那几句照样跑（后头的花纹靠它排号），跑完把画布放回去。脚本改过、那几句对不上就停。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import re; import numpy as np; from PIL import Image
H = Path(__file__).resolve().parent; T = H.parent; A = T.parents[1] / 'art/sand_town'; 房 = T / '沙漠房子'
#                脚本、叫哪个、画布叫什么、[(那几句的头, 尾)]。尾是字 = 到那几个字为止；是数 = 从这行起共几行；再跟一个数 = 这个 for 里只有头几件是拆走的，后头的照画
表 = {
    'sand_ji_s2/tang': ('集市_街.py', '糖铺里', 'r', [('    for x,w,L in((8767,7,18)', 1)]),
    'sand_ji_s4/cai': ('集市_东.py', '菜铺里', 'r', [("    for x,L,w,k,v in((10800,17,6,'米',.36)", 1, 3)]),
    'sand_ji_x3/bie': ('集市_尾.py', '老瘪里', 'r', [("d=np.hypot(X-10414,Y-1364)", "'灰',.36,True,True)")]),
    'sand_huaishu/piao': ('细_上街.py', 'piao', 'r', [("幅(r,253,264,135,21", "3,23,1,0)")]),
    'sand_qu_s2/gang': ('细_茶铺.py', '茶铺_gang', 'r', [("    for x,L,w,k in((1306,30,13,'席')", 2, 1), ("    r.杆([(1340,236),(1340,243)]", 1), ('    r.杆([(1470,237),(1470,268)]', 1), ('q=r.poly([(1332,303)', "9,'y'))"), ('r.布([(1372,367)', "'布麻',.33)")]),
    # 第二批（放大三倍看过，背后有整块印子的）
    'sand_huaishu/bank': ('细_上街.py', 'bank', 'r', [('r.布([(544,64)', 'r.dv(r.box(550,66,550,90)&r.C,-.08)')]),
    'sand_huaishu/shu': ('细_上街.py', 'shu', 'r', [('q=r.poly([(1172,114)', "(1174,161)],'布麻',.32)")]),
    'sand_huaishu/liang': ('细_上街.py', 'liang', 'r', [('r.杆([(692,140),(689,150)]', "r.put(q,'灰',.34)"), ('r.杆([(712,138),(712,144)]', "r.put(q,'灰',.28)")]),
    'sand_zhenxi/che': ('细_车马.py', 'che', 'r', [('    for a,b,L,k,v in((-822,-812,40', 1), ('r.布([(-857,300)', 'r.dv(r.box(-850,302,-847,326)&r.C,-.07)'), ('r.杆([(-749,350)', 'r.dv(q&(x_<-751),.07)')]),
    'sand_yaopo/pu': ('细_下街二.py', 'pu', 'r', [("r.布([(1482,347)", "'布麻',.30)"), ("r.布([(1521,348)", "'布麻',.25)"), ("r.布([(1558,347)", "'布粉',.24)")]),
    'sand_ji_s3/gu': ('集市_街.py', '鼓家里', 'r', [('q=r.poly([(9848,617)', 'r.dv(q&(np.abs(X-9852)<.6),-.07)')]),
    'sand_ji_x3/yao': ('集市_尾.py', '药铺里', 'r', [('[把(r,x,997,L,w,k,v) for x,L,w,k,v in((9832', "'叶',.27))]"), ('右=9981+1.2*np.sin(Y*.10)', 'r.dv(m&(Y>1050),-.04)')]),
    'sand_ji_x4/cha': ('集市_尾.py', '茶馆里', 'r', [("r.杆([(11070,996)", "'席',.34,True,True)")]),
    'sand_qu_s3/xie': ('细_暗渠.py', 'xie', 'r', [('q=r.poly([(2467,378)', "r.杆([(2470,374),(2475,378)],'席',.28)")]),
    'sand_qu_x2/tao': ('细_暗渠.py', 'tao', 'r', [('q=r.poly([(2012,771)', "'布灰',.20)")]),
}
# 屋里的木梯：拆屋里.py 用，只换两根杆和横档那几格，梯子落在墙上的影子留在墙上。拉坯铺的成品后来整间调过光，和脚本对不上，不在这儿，还是照左右填
def _梯(文, f, 句): return 文, f, 'r', [(句, 句)]
梯表 = {
    'sand_huaishu/yan': ('细_下街二.py', 'yan', 'r', [('        for x in(929,939)', 2)]),
    'sand_huaishu/piao': _梯('细_上街.py', 'piao', '梯(r,382,104,181)'), 'sand_huaishu/bank': _梯('细_上街.py', 'bank', '梯(r,576,104,181)'), 'sand_zhenxi/che': _梯('细_车马.py', 'che', '梯(r,-832,330,408)'),
    'sand_ji_s2/bu': _梯('集市_街.py', '布庄里', '梯(r,8990,692,F+1,.33)'), 'sand_ji_s3/gu': _梯('集市_街.py', '鼓家里', '梯(r,9828,661,F+1,.33)'), 'sand_ji_s3/zhan': _梯('集市_东.py', '客栈里', '梯(r,10520,676,F+1,.33)'),
    'sand_ji_s4/liang2': _梯('集市_东.py', '粮行里', '梯(r,11100,694,F+1,.33)'), 'sand_ji_x4/cha': _梯('集市_尾.py', '茶馆里', '梯(r,11080,1058,F+1,.33)'), 'sand_qu_x2/tao': _梯('细_暗渠.py', 'tao', '梯(r,2090,744,F+1,.40)'),
}
def 存(r): return {k: v.copy() for k, v in vars(r).items() if isinstance(v, np.ndarray)}
def 还(r, s):
    for k, v in s.items(): getattr(r, k)[...] = v
def 拆开(段, 几, 前):
    m = re.match(r'(.*? in ?\()(\(.*?\))(\):.*)', 段, re.S); 件 = [f'({q}),' for q in m[2][1:-1].split('),(')]; return m[1] + ''.join(件[:几] if 前 else 件[几:]) + m[3]
def 画(名, 不带, 表=表):
    文, f, r, 句 = 表[名]; t = (房 / 文).read_text()
    if 不带:
        for 头, 尾, *几 in 句:
            assert t.count(头) == 1, (名, 头, t.count(头)); i = t.index(头)
            if isinstance(尾, int):                        # 从这行起，到第几行为止
                j = i
                for _ in range(尾): j = t.index('\n', j) + 1
                段 = t[i:j]; 空 = 段[:len(段) - len(段.lstrip())]; t = t[:i] + f'{空}_s=_存({r})\n' + (拆开(段, 几[0], True) if 几 else 段) + f'{空}_还({r},_s)\n' + (拆开(段, 几[0], False) if 几 else '') + t[j:]
            else: j = t.index(尾, i) + len(尾); t = t[:i] + f'_s=_存({r}); ' + t[i:j] + f'; _还({r},_s)' + t[j:]
    sys.path[:0] = [str(房)]; g = {'__name__': '借', '__file__': str(房 / 文), '_存': 存, '_还': 还}; exec(compile(t, 文, 'exec'), g)
    return g[f]() if f in g else g['ALL'][f]()[0]['室内']
def 对齐(a, 旧):
    """画布多大都行：照成品的轮廓挪到哪儿对得最齐"""
    if a.shape == 旧.shape: return a
    h, w = 旧.shape[:2]; 好 = max(((int(((a[y:y + h, x:x + w] == 旧).all(-1)).sum()), y, x) for y in range(a.shape[0] - h + 1) for x in range(a.shape[1] - w + 1)), default=None); return a[好[1]:好[1] + h, 好[2]:好[2] + w]
def 换(名, 成品, 表=表):
    """→ (不带吊着的那张, 哪几格是吊着的和它的影子)；脚本画的和成品对不上的格子不碰"""
    带, 净 = (对齐(np.asarray(画(名, k, 表)), 成品) for k in (False, True)); D = (带 != 净).any(-1) & (成品[..., 3] > 0); 同 = (带 == 成品).all(-1); o = 成品.copy(); o[D] = 净[D]
    print('梯后的墙' if 表 is 梯表 else '真墙', 名, '换', int(D.sum()), '格，里头和成品本来就不一样的', int((D & ~同).sum()), '；整间不一样的', int((~同 & (成品[..., 3] > 0)).sum())); return o, D
def 梯后(名, 成品, X):
    """→ (墙, 哪几格信得过, 横档在哪几行)。梯子正中在第 X 列。成品后来改过、旁边和脚本对不上的地方（换过的窗）不信，还是照左右填"""
    from scipy import ndimage as nd
    带, 净 = (对齐(np.asarray(画(名, k, 梯表)), 成品) for k in (False, True)); D = (带 != 净).any(-1) & (成品[..., 3] > 0); 异 = (带 != 成品).any(-1) & ~D
    亮 = lambda a: a[..., :3].astype(int).sum(-1)[:, X - 3:X + 4]; 高 = (亮(带) - 亮(净)) > 0; 行 = np.flatnonzero(高.sum(1) >= 6); 横 = [int(r) for r in 行 if r - 1 not in 行]
    return 净, D & ~nd.binary_dilation(异, np.ones((5, 9), bool)), 横
if __name__ == '__main__':
    sys.path[:0] = [str(H), str(T.parents[2] / 'cloud_steam/tools')]; import fresh; k = 4; 行 = []
    for 名 in 表:
        b, h = 名.split('/'); p = f'沙漠房子/成品/{fresh.FOLDER.get((b, h), h)}/室内.png'; 读 = lambda q: np.array(Image.open(q).convert('RGBA')); a = 读(A / p); n, D = 换(名, a); y, x = np.nonzero(D); s = np.s_[max(y.min() - 8, 0):y.max() + 9, max(x.min() - 8, 0):x.max() + 9]
        行.append([Image.fromarray(z[s]).resize((z[s].shape[1] * k, z[s].shape[0] * k), 0) for z in (a, 读(A / '踩上去会动/屋里/抠好的' / p), n)])
    W = Image.new('RGB', (max(sum(i.width + 8 for i in r) for r in 行), sum(r[0].height + 8 for r in 行)), (90, 90, 200)); y = 0
    for r in 行:
        x = 0
        for i in r: W.paste(i, (x, y), i); x += i.width + 8
        y += r[0].height + 8
    W.save(sys.argv[1]); print(W.size)
