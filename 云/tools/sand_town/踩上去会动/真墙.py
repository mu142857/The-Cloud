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
}
def 存(r): return {k: v.copy() for k, v in vars(r).items() if isinstance(v, np.ndarray)}
def 还(r, s):
    for k, v in s.items(): getattr(r, k)[...] = v
def 拆开(段, 几, 前):
    m = re.match(r'(.*? in ?\()(\(.*?\))(\):.*)', 段, re.S); 件 = [f'({q}),' for q in m[2][1:-1].split('),(')]; return m[1] + ''.join(件[:几] if 前 else 件[几:]) + m[3]
def 画(名, 不带):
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
def 换(名, 成品):
    """→ (不带吊着的那张, 哪几格是吊着的和它的影子)；脚本画的和成品对不上的格子不碰"""
    带, 净 = (对齐(np.asarray(画(名, k)), 成品) for k in (False, True)); D = (带 != 净).any(-1) & (成品[..., 3] > 0); 同 = (带 == 成品).all(-1); o = 成品.copy(); o[D] = 净[D]
    print('真墙', 名, '换', int(D.sum()), '格，里头和成品本来就不一样的', int((D & ~同).sum()), '；整间不一样的', int((~同 & (成品[..., 3] > 0)).sum())); return o, D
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
