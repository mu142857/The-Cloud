"""面铺一屏分主次的样张：python3 主次_面铺.py [出图.png]。只读各家的图，一层一层压好再叠，不改原图。
主角：面铺棚子底下那口锅，热气和灶火的光。压的参数在 表 里，算法在 主次压.py。"""
import sys, os; from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; os.environ['前景'] = str(ROOT / 'art/sand_town/前景/样张/件.json'); ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
sys.path[:0] = [str(HERE.parent / '把关'), str(HERE)]; import 拼屏 as Q, 主次压 as Y, numpy as np; from PIL import Image
OUT = ROOT / 'art/sand_town/定调一屏/主次'; 退色 = (124, 84, 72)          # 背阴街里的空气：灰红褐
远 = dict(合=16, 块=2, 拢=.45, 留=.16, 顶=.012, 底=.03, 彩=.85, 杂=.3)
表 = [  # (路径里有这几个字, 参数)。从上往下找，先对上的算
    ('/_层/后', dict(远, 往=退色, 掺=.25)),
    ('/槐树下/cliff', dict(合=22, 块=3, 拢=.70, 留=.40, 顶=.05, 底=.055, 彩=.92, 杂=.6, 亮=-.01)),
    ('/后排/叠顶', dict(合=14, 块=3, 拢=.62, 留=.32, 顶=.03, 底=.08, 彩=.85, 杂=.45, 往=退色, 掺=.12, 亮=-.01)),
    ('/槐树下/lower', dict(合=9, 块=3, 拢=.70, 留=.32, 顶=.03, 底=.045, 彩=.80, 杂=.8, 亮=-.01)),
    ('/槐树下/upper', dict(合=9, 块=2, 拢=.45, 留=.20, 顶=.015, 底=.03, 彩=.72, 杂=.7)),
    ('/槐树下/main', dict(合=10, 块=3, 拢=.75, 留=.42, 顶=.05, 底=.045, 彩=.95, 杂=.7, 不低于=.29, 只='土里')),
    ('/mian/前景', dict(合=9, 块=3, 拢=.85, 留=.55, 顶=.05, 底=.08, 彩=.95, 杂=.45, 亮=-.05, 往=(190, 130, 84), 掺=.18)), ('/mian/室内', None), ('/mian/漏光', None),
    ('/mian/', dict(合=16, 块=3, 拢=.70, 留=.36, 顶=.035, 底=.08, 彩=.95, 杂=.5, 亮=-.03)),
    ('沙漠房子/', dict(合=14, 块=2, 拢=.45, 留=.20, 顶=.015, 底=.05, 彩=.8, 杂=.4, 亮=-.04)),
    ('缸婆_后', dict(合=10, 块=2, 拢=.5, 留=.2, 顶=.015, 底=.03, 彩=.6, 杂=.5, 往=退色, 掺=.25)),
    ('/件/晾面', dict(合=6, 块=1, 留=.35, 顶=.03, 底=.05, 彩=.7, 亮=-.27)),
    ('/件/面铺布幌', dict(合=5, 块=1, 留=.7, 顶=.12, 底=.08, 彩=.6, 亮=-.07)),
    ('落叶', dict(合=4, 块=1, 留=.4, 顶=.04, 底=.05, 彩=.7)),
    ('小物件/面缸', None), ('面铺桌子', None), ('小职员', None), ('坑的凳子', None),
    ('/件/', dict(合=5, 块=1, 留=.3, 顶=.02, 底=.05, 彩=.65, 亮=-.08)),
    ('小', dict(合=6, 块=2, 拢=.6, 留=.3, 顶=.025, 底=.06, 彩=.75, 杂=.5, 亮=-.07))]
前景表 = dict(合=12, 块=2, 拢=.65, 留=.40, 顶=.10, 底=.03, 彩=.8, 杂=.4, 不低于=.21)
不画 = ('最前_树下', 'sand_huaishu/front', '横过来的瓦')      # 前两张是旧的最前剪影，新前景接上就该去掉
晒面 = lambda t: np.array(Q._old_pic(ROOT / 'art/sand_town/逆光/槐树下/平地.png'))[..., 3] > 0      # 地面最上头能落影子的那一条：晒着的光斑和长影子都在这儿，一点不压
_c = {}; _put = Q.put; 灶 = (137, 176)
def put(im, t, x, y):
    if im.size != (480, 270) or t is None: return _put(im, t, x, y)
    K = Q.KEY.get(id(t), ('别的', False, '')); p = str(K[2])
    if any(n in p for n in 不画): return
    if K[0] not in ('背景', '章鱼') and p and t.size[0] > 1:
        if id(t) not in _c:
            c = next((v for n, v in 表 if n in p), None); r = t if c is None else Image.fromarray(Y.压(np.array(t), **{**c, **(dict(只=~晒面(t)) if c.get('只') else {})})); _c[id(t)] = (r, t); Q.KEY[id(r)] = K; id(t) in Q.SHIFT and Q.SHIFT.__setitem__(id(r), Q.SHIFT[id(t)])
        t = _c[id(t)][0]
    _put(im, t, x, y)
    if '/mian/前景' in p: 热气(im)
    if '/mian/前墙' in p: 灶光(im)
def 灶光(im):
    """棚下：灶火从锅后头照出来，一圈一圈硬边，越远越红。画在墙后、家什前，桌子和罐就成了剪影。"""
    A = np.array(im); ids = Q.S.ids; nm = [str(k[2]) for k in Q.S.names]; ok = np.isin(ids, [i + 1 for i, n in enumerate(nm) if '/mian/' in n]); yy, xx = np.mgrid[0:270, 0:480]; 口 = ok & (xx > 113) & (xx < 211) & (yy > 134) & (yy < 203); fw = np.isin(ids, [i + 1 for i, n in enumerate(nm) if '/mian/前墙' in n]); 口 &= ~fw
    r = np.random.RandomState(3); w = np.interp(np.arange(480), np.arange(0, 486, 6), r.uniform(-1.6, 1.6, 81))[None] + np.interp(np.arange(270), np.arange(0, 276, 5), r.uniform(-1.4, 1.4, 56))[:, None]
    d = np.hypot((xx - 灶[0]) * .82, (yy - 灶[1]) * 1.15) + w; z = Y.lab(A[..., :3])
    for R, L, a, b, k in ((84, .37, .058, .048, .6), (62, .43, .072, .065, .8), (44, .51, .082, .088, .9), (29, .61, .074, .110, .95), (17, .73, .050, .122, 1.), (10, .85, .022, .110, 1.)):
        m = 口 & (d < R); z[m] = z[m] * (1 - k) + (np.array([L, a, b]) + np.stack([(z[m][:, 0] - .33) * .55, 0 * z[m][:, 0], 0 * z[m][:, 0]], -1)) * k
    A[口, :3] = Y.rgb(z)[口]
    # 灶台沿、柴头、门前地上接到的一点火光：只往暖里推，离灶越远越少
    q = np.isin(ids, [i + 1 for i, n in enumerate(nm) if '/mian/' in n or '/槐树下/main' in n or n == '']); z = Y.lab(A[..., :3])
    for m, dl in ((q & (yy >= 180) & (yy < 184) & (d < 60), .10), (q & (yy >= 184) & (yy < 203) & (d < 52) & (xx > 106) & (xx < 212), .03), (q & (yy >= 184) & (yy < 203) & (d < 34) & (xx > 106), .03), (q & (yy >= 205) & (yy < 212) & (np.abs(xx - 146) < 48 - (yy - 205) * 2.4), .075), (q & (yy >= 205) & (yy < 209) & (np.abs(xx - 142) < 28 - (yy - 205) * 3), .05)): z[m] += np.array([dl, .006, .010])
    A[..., :3] = Y.rgb(z); im.paste(Image.fromarray(A)); 锅(im, 口)
def 锅(im, 口):
    """灶上一口圆底大锅，架着三屉笼屉和一个尖盖子，背着火，剪影，左边接一点光。"""
    A = np.array(im); yy, xx = np.mgrid[0:270, 0:480]; x = np.abs(xx - 灶[0] + .5)
    锅底 = (yy >= 174) & (yy <= 179) & (x <= 15 - (yy - 174) * .9); 沿 = (yy == 173) & (x <= 17); 屉 = (yy >= 160) & (yy <= 172) & (x <= 11 - ((yy - 160) % 4 == 3)); 盖 = (yy >= 154) & (yy < 160) & (x <= 2 + (yy - 154) * 1.7); 钮 = (yy >= 152) & (yy < 154) & (x <= 1)
    for m, c in ((锅底, (52, 24, 20)), (沿, (96, 44, 28)), (屉, (96, 50, 30)), (屉 & ((yy - 160) % 4 == 3), (56, 27, 20)), (屉 & ((yy - 160) % 4 == 0), (150, 86, 46)), (盖, (118, 64, 36)), (盖 & ((yy + xx) % 4 == 0), (92, 48, 29)), (钮, (70, 34, 24))): A[m & 口, :3] = c
    L_ = (屉 | 盖 | 沿) & (np.roll(~(屉 | 盖 | 沿), 1, 1)); A[L_ & 口, :3] = (224, 148, 82); im.paste(Image.fromarray(A))
def 噪(w, h, s, seed):
    r = np.random.RandomState(seed); g = r.uniform(-1, 1, (h // s + 3, w // s + 3)); y, x = np.mgrid[0:h, 0:w] / s; i, j = y.astype(int), x.astype(int); f = lambda t: t * t * (3 - 2 * t); u, v = f(y - i), f(x - j); return (g[i, j] * (1 - v) + g[i, j + 1] * v) * (1 - u) + (g[i + 1, j] * (1 - v) + g[i + 1, j + 1] * v) * u
def 热气(im):
    """从笼屉缝里冒上来，在棚檐底下摊开，从布棚前头翻出来，拧着往上走，越高越碎。两档，硬边。"""
    A = np.array(im); yy, xx = np.mgrid[0:270, 0:480].astype(float); t = np.clip((164 - yy) / 92, 0, 1); on = (yy < 164) & (yy > 72)
    c = 灶[0] - 1 - 10 * t + 5.5 * np.sin(t * 8.4 + .6) * (.35 + t) + 3 * 噪(480, 270, 13, 5); w = 3.5 + 16 * np.exp(-((t - .22) / .13) ** 2) + 7.5 * np.exp(-((t - .52) / .26) ** 2) - 2.5 * t
    H = 1 - np.abs(xx - c) / np.maximum(w, .5) + .42 * 噪(480, 270, 7, 6) + .26 * 噪(480, 270, 4, 7) - 1.15 * np.clip(t - .45, 0, 1); z = Y.lab(A[..., :3])
    for h, k in ((.10, .34), (.52, .36)): m = on & (H > h); q = (k * (1 - .5 * np.round(t * 4) / 4))[m][:, None]; z[m] = z[m] * (1 - q) + np.array([.90, .020, .055]) * q
    m = on & (H > .10); A[m, :3] = Y.rgb(z)[m]; im.paste(Image.fromarray(A))
for v in (Q, Q.P): v.put = put
Q._fore, Q.fore = Q.fore, lambda im, cx, cy: (np.zeros((270, 480), bool), [])
def 暖影(A, M):
    q = np.isin(Q.S.ids, [i + 1 for i, k in enumerate(Q.S.names) if '/槐树下/main' in str(k[2]) or str(k[2]) == '']) & ~M; q[:200] = False; yy = np.mgrid[0:270, 0:480][0]; z = Y.lab(A[..., :3])
    m = q & (z[..., 0] < .47) & (yy < 216); k = .8; z[m, 1] = z[m, 1] * (1 - k) + .036 * k; z[m, 2] = z[m, 2] * (1 - k) + .036 * k; z[m, 0] = np.maximum(z[m, 0] + .015, .30)      # 房子的影子：灰绿 → 暖褐
    m = q & (z[..., 0] < .42) & (yy >= 216); z[m, 0] = .345 + (z[m, 0] - .31) * 1.0; z[m, 1] = z[m, 1] * .6 + .044 * .4; z[m, 2] = z[m, 2] * .6 + .038 * .4; A[q, :3] = Y.rgb(z)[q]; return A
def 一屏():
    s = next(q for q in Q.SHOTS if q[0] == '07'); return Q.shot(*s[2], s[3], s[4])[0]
if __name__ == '__main__':
    a = 一屏(); im = Image.fromarray(a).convert('RGBA'); base = np.array(im)
    f = Image.new('RGBA', (480, 270)); _op = Q._old_pic; Q._old_pic = lambda p: Image.fromarray(Y.压(np.array(_op(p)), **前景表)); M, N = Q._fore(im, Q.S.cx, Q.S.cy); print(N, '占屏', round(M.mean() * 100, 1))
    # 街面背阴的那条：原来发灰绿、快到黑，提一档拉回暖褐。晒着的光斑和影子的形状不动
    im = Image.fromarray(暖影(np.array(im), M)); im.convert('RGB').save(ARG[0] if ARG else OUT / '面铺.png')
