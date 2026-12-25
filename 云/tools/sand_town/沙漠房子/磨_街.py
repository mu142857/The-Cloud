"""第一轮打磨第 4 件：街里分主次。把下街几栋和后排压成几大块，只留主角。算法是 定调一屏/主次压.py。
  python 磨_街.py 出              从 沙漠房子/磨前/ 的原图压好，写回 成品/（第一次跑会先把原图存进 磨前/，以后只从那里读，重跑不会越压越灰）
  python 磨_街.py 看 文件夹 [号…]   每屏存三张：号_前（房子换回 磨前/ 的原图）、号_房（只换我的图）、号_配（别家也照 别家 表压，只是样子，不写他们的文件）
重出房子（出细.py）以后：先把 磨前/ 里那栋删掉，再跑一次 出。"""
import sys, shutil; sys.dont_write_bytecode = True
from pathlib import Path; import numpy as np; from PIL import Image as I
here = Path(__file__).resolve().parent; sys.path[:0] = [str(here), str(here.parent / '定调一屏')]; import 主次压 as Y, 磨_拼 as M
家 = M.云 / 'art/sand_town/沙漠房子'; 成 = 家 / '成品'; 前 = 家 / '磨前'; 层 = M.云 / 'art/sand_town/逆光/标杆_镇里/_层'; 暖 = (136, 84, 62)      # 街里背阴的空气。样张用的 (124,84,72) 偏灰
读 = lambda p: np.array(I.open(p).convert('RGBA'))
# ---------------------------------------------------------------- 压多少。留 = 细节留几成，顶 / 底 = 细节最多亮、暗多少
上街 = dict(合=16, 块=0, 拢=.90, 留=.74, 顶=.07, 底=.12, 洞=.30, 沿=.20, 彩=1.0, 杂=.85, 亮=0.)      # 上街在天光底下，自己那几屏本来就好：只收砖缝和窗台的白边
房 = {'mian': (dict(合=16, 块=3, 拢=.60, 留=.50, 顶=.045, 底=.085, 彩=1.0, 杂=.6, 亮=-.025), dict(合=14, 块=2, 拢=.5, 留=.45, 顶=.04, 底=.05, 彩=1.0, 杂=.6, 亮=-.01)),
     'gang': (dict(合=14, 块=3, 拢=.65, 留=.52, 顶=.045, 底=.085, 洞=.18, 沿=.12, 彩=1.0, 杂=.65, 亮=-.015), None),
     'pi': (dict(合=22, 块=3, 拢=.60, 留=.54, 顶=.05, 底=.09, 洞=.18, 彩=1.0, 杂=.6, 亮=-.03), dict(合=18, 块=2, 拢=.5, 留=.4, 顶=.035, 底=.045, 彩=1.0, 杂=.55, 亮=-.035)),
     'yan': (dict(合=18, 块=3, 拢=.85, 留=.55, 顶=.055, 底=.11, 洞=.24, 沿=.12, 彩=1.0, 杂=.75, 亮=0.), None),
     'piao': (上街, None), 'bank': (上街, None)}
棚 = dict(合=9, 块=3, 拢=.80, 留=.55, 顶=.05, 底=.08, 彩=.95, 杂=.5, 亮=-.05, 往=(196, 132, 84), 掺=.18)
后 = {'叠顶': dict(合=16, 块=3, 拢=.55, 留=.36, 顶=.03, 底=.06, 彩=1.0, 杂=.5, 往=暖, 掺=.12, 亮=-.01), '街后': dict(合=14, 块=2, 拢=.5, 留=.36, 顶=.03, 底=.05, 彩=.95, 杂=.5, 往=暖, 掺=.12),
     '缸婆_后': dict(合=10, 块=2, 拢=.6, 留=.42, 顶=.035, 底=.06, 彩=.88, 杂=.6, 往=暖, 掺=.12), '拉坯铺_后': dict(合=10, 块=3, 拢=.8, 留=.55, 顶=.045, 底=.10, 彩=1.0, 杂=.6, 往=暖, 掺=.06), '竹架_后': dict(合=10, 块=2, 拢=.55, 留=.36, 顶=.03, 底=.06, 彩=.95, 杂=.5, 往=暖, 掺=.12, 亮=-.02)}
def 原(p, 从=None):
    """第一次先存原图。p 是 成品/ 里的，从 = 成品里还没有的，原图在别处"""
    q = 前 / p
    if not q.exists(): q.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(从 or 成 / p, q)
    return 读(q)
def 压(a, 洞=.15, 沿=.09, 留=None, **k):
    """主次压 之外多留两样：洞 = 门窗洞这种成块的暗处，最多比墙暗这么多（砖缝、裂纹还是照 底 收）；沿 = 朝上朝左的轮廓最外一圈，逆光的亮边留到这么亮"""
    if 留 is not None: k['留'] = 留
    N = Y.压(a, **k); m = a[..., 3] > 0; q = k.get('只'); q = m if q is None else m & q
    if not q.any(): return N
    z, n = Y.lab(a[..., :3]), Y.lab(N[..., :3]); L = z[..., 0]; b = Y.糊(L, m, 12); D = L - b; 块 = q & (Y.糊(D, m, 1) < -.085) & (D < -.05); 块 &= Y.糊(块.astype(float), m, 1) > .30
    if 洞: v = np.maximum(D * .95, -洞); e = 块 & (n[..., 0] > Y.糊(n[..., 0], m, 12) + v); n[e, 0] = (Y.糊(n[..., 0], m, 12) + v)[e]; n[e, 1:] = np.maximum(z[e, 1:], [.034, .026])
    p = np.pad(m, 1); 边 = q & ~(p[:-2, 1:-1] & p[1:-1, :-2]) & (D > .04)
    if 沿: v = Y.糊(n[..., 0], m, 6) + np.minimum(D * .8, 沿); n[边, 0] = np.maximum(n[..., 0], v)[边]; n[边, 1:] = n[边, 1:] * .5 + z[边, 1:] * .5
    n[..., 0] = np.round(n[..., 0] * 80) / 80; N[q & (块 | 边), :3] = Y.rgb(n)[q & (块 | 边)]; return N
def 分(a, b, k):
    """屋身 a 和前墙 b 先叠成一张再压，接缝不跳色；前墙底下压住的屋身单独压"""
    m = b[..., 3] > 0; c = a.copy(); c[m] = b[m]; c = 压(c, **k); A = 压(a, **k); A[~m] = c[~m]; B = b.copy(); B[m] = c[m]; return A, B
def 掺(a, m, L, A, B, k): z = Y.lab(a[..., :3]); z[m] = z[m] * (1 - k) + np.array([L, A, B]) * k; a[m, :3] = Y.rgb(z)[m]
def 噪(h, w, s, seed): return np.asarray(I.fromarray((np.random.RandomState(seed).rand(h // s + 2, w // s + 2) * 255).astype(np.uint8)).resize(((w // s + 2) * s, (h // s + 2) * s), I.BICUBIC))[:h, :w] / 127.5 - 1
# ---------------------------------------------------------------- 主角
def 灶(a):
    """面铺屋里：灶台上头让火照亮，一圈一圈硬边，越远越红；锅上架三屉笼屉，剪影。"""
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; cx, cy = 58, 134; d = np.hypot((xx - cx) * .80, (yy - cy) * 1.1) + 2.2 * 噪(h, w, 6, 3); q = (yy < 139) & (yy > 82) & (xx > 20) & (xx < 134) & (a[..., 3] > 0)
    for R, L, A, B, k in ((48, .36, .056, .044, .50), (38, .43, .072, .064, .75), (31, .51, .084, .086, .88), (22, .61, .076, .110, .95), (13, .74, .050, .122, 1.)): 掺(a, q & (d < R), L, A, B, k)
    x = np.abs(xx - cx + .5)
    for m, c in (((yy >= 134) & (yy < 139) & (x <= 14 - (yy - 134) * .8), (58, 27, 22)), ((yy == 133) & (x <= 16), (110, 52, 32)), ((yy >= 121) & (yy < 133) & (x <= 11), (104, 55, 33)), ((yy >= 121) & (yy < 133) & ((yy - 121) % 4 == 3) & (x <= 11), (62, 30, 22)), ((yy >= 115) & (yy < 121) & (x <= 2 + (yy - 115) * 1.7), (122, 66, 38)), ((yy >= 113) & (yy < 115) & (x <= 1), (74, 36, 25))): a[m, :3] = c
    e = (yy >= 115) & (yy < 133) & (xx - cx < 0) & (x > np.where(yy < 121, 2 + (yy - 115) * 1.7, 11) - 1) & (x <= np.where(yy < 121, 2 + (yy - 115) * 1.7, 11)); a[e, :3] = (228, 152, 86)
    return a
def 热气(n=8):
    """单独一层，八帧循环：从笼屉缝里冒上来，在棚檐底下摊开，从棚前头拧着往上走，越高越碎。返回 [n 张 256×166]"""
    out = []; h, w = 166, 256; yy, xx = np.mgrid[0:h, 0:w].astype(float); r = np.random.RandomState(6); g = r.uniform(-1, 1, (24, 40))
    def 走(s, f, k):                                                          # 往上飘的噪声，n 帧走完一个周期，头尾接得上
        v = (yy + f / n * s * k) / s; u = xx / s; i, j = np.floor(v).astype(int), np.floor(u).astype(int); q = lambda t: t * t * (3 - 2 * t); a, b = q(v - i), q(u - j); G = lambda i, j: g[i % k, j % 40]; return (G(i, j) * (1 - b) + G(i, j + 1) * b) * (1 - a) + (G(i + 1, j) * (1 - b) + G(i + 1, j + 1) * b) * a
    for f in range(n):
        t = np.clip((120 - yy) / 88, 0, 1); on = (yy < 119) & (yy > 33); c = 57 - 9 * t + 5 * np.sin(t * 8 + .6 + 2 * np.pi * f / n * -1) * (.25 + t); W = 3.5 + 15 * np.exp(-((t - .20) / .13) ** 2) + 7 * np.exp(-((t - .52) / .26) ** 2) - 2.5 * t
        H = 1 - np.abs(xx - c) / np.maximum(W, .5) + .42 * 走(7, f, 6) + .26 * 走(4, f, 6) - 1.15 * np.clip(t - .45, 0, 1); a = np.zeros((h, w, 4), np.uint8); 
        for v, k in ((.10, .32), (.52, .54)): m = on & (H > v); a[m] = np.concatenate([np.broadcast_to(np.array([240, 214, 184]), (m.sum(), 3)), (255 * (k * (1 - .5 * np.round(t * 4) / 4))[m]).astype(np.uint8)[:, None]], 1)
        out.append(a)
    return out
def 斜光(a):
    """拉坯铺右边敞口：那三道斜光原样，光后头的墙让灰尘照亮两圈，暗的地方更静"""
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; z = Y.lab(a[..., :3]); 中 = 209 + (yy - 135) * .60; d = np.abs(xx - 中) + 2.4 * 噪(h, w, 7, 5); q = (yy >= 136) & (yy < 193) & (a[..., 3] > 0) & (z[..., 0] < .50) & (xx < 262)
    for R, L, A, B, k in ((25, .40, .050, .048, .55), (15, .50, .056, .070, .72), (8, .63, .044, .088, .80)): 掺(a, q & (d < R), L, A, B, k)
    return a
def 压里(h, a):
    """屋里也压一道，但只压从街上看得见的那几块；看不见的地方压轻些，进屋以后要看得清（12-25）"""
    里 = 房[h][1]; z = Y.lab(a[..., :3])[..., 0]; b = Y.压(a, 只=z < .50, **里); 轻 = Y.压(a, 只=z < .50, **{**里, '块': 1, '留': .72, '顶': .075, '底': .09, '彩': 1., '杂': .9, '亮': -.005}); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    q = (yy < 134) | (xx < 164) if h == 'pi' else (xx > 82) & (yy < 118); b[q] = 轻[q]; return b
def 做():
    """{成品里的路径: 新数组}"""
    R = {}
    for h, (k, 里) in 房.items():
        A, B = 分(原(f'{h}/屋身.png'), 原(f'{h}/前墙.png'), k); R[f'{h}/屋身.png'], R[f'{h}/前墙.png'] = A, B
        if 里: R[f'{h}/室内.png'] = 压里(h, 原(f'{h}/室内.png'))
    for s in ('屋身', '前墙'):                                                  # 洗衣房晾着的布一块不压：镇18、镇23 的主角都是它
        a, n = 原(f'piao/{s}.png'), R[f'piao/{s}.png']; z = Y.lab(a[..., :3]); m = a[..., 3] > 0; q = m & ((z[..., 2] < .012) & (z[..., 0] > .46) | (z[..., 0] > .62) & (z[..., 2] < .075)); q &= Y.糊(q.astype(float), m, 2) > .3; q[:62] = m[:62]; n[q] = a[q]
    R['mian/室内.png'] = 灶(R['mian/室内.png']); R['pi/室内.png'] = 斜光(R['pi/室内.png']); R['mian/前景.png'] = Y.压(原('mian/前景.png'), **棚)
    R['后排/叠顶.png'] = 压(原('后排/叠顶.png'), 洞=.08, 沿=.06, **后['叠顶'])
    for n in ('街后', '缸婆_后', '拉坯铺_后', '竹架_后'): p = f'后层/{n}.png'; R[p] = Y.压(原(p, None if (成 / p).exists() else 层 / f'{n}.png'), **后[n])
    return R
# ---------------------------------------------------------------- 给别家的单子（看样子用，写进共享笔记）
别家 = [('sand_huaishu/cliff', dict(合=22, 块=3, 拢=.62, 留=.42, 顶=.04, 底=.055, 彩=.98, 杂=.6, 亮=-.01)), ('sand_huaishu/lower', dict(合=10, 块=3, 拢=.80, 留=.52, 顶=.055, 底=.07, 彩=.92, 杂=.8, 亮=-.01)), ('sand_huaishu/upper', dict(合=9, 块=2, 拢=.30, 留=.30, 顶=.03, 底=.04, 彩=.9, 杂=.3)),
      ('sand_huaishu/main', dict(合=10, 块=3, 拢=.75, 留=.42, 顶=.05, 底=.045, 彩=.95, 杂=.7, 不低于=.29, 只='土里')),
      ('件/晾面', dict(合=6, 块=1, 留=.35, 顶=.03, 底=.05, 彩=.75, 亮=-.25)), ('件/面铺布幌', dict(合=5, 块=1, 留=.7, 顶=.12, 底=.08, 彩=.6, 亮=-.07)), ('件/', dict(合=5, 块=1, 留=.35, 顶=.025, 底=.05, 彩=.8, 亮=-.06)), ('横过来的瓦', 0), ('面铺桌子', None), ('洗衣盆', None), ('转盘', None), ('揉泥台', None),
      ('props/', dict(合=5, 块=2, 拢=.6, 留=.40, 顶=.035, 底=.06, 彩=.9, 杂=.6, 亮=-.05)), ('jing/镇/竹架_墙', dict(合=5, 块=1, 留=.4, 顶=.03, 底=.05, 彩=.8, 亮=-.08)), ('jing/前/', dict(合=12, 块=2, 拢=.75, 留=.45, 顶=.09, 底=.04, 彩=1.0, 杂=.6, 不低于=.21))]
def 换法(R, 配):
    对 = {}
    for p, a in R.items():
        d, n = p.split('/'); 对[('areas/sand_huaishu/houses/' + p) if d not in ('后层', '后排') else 'jing/新/镇/' + n] = a
    def f(p, a):
        for k, b in 对.items():
            if p.endswith(k):
                if a.shape != b.shape: y, x = np.nonzero(b[..., 3]); b = b[y.min():y.max() + 1, x.min():x.max() + 1]
                return b if b.shape == a.shape else a
        if 配 and 'patrol' not in p:
            for k, c in 别家:
                if k in p:
                    if c is None: return a
                    if c == 0: return None
                    c = dict(c)
                    if c.pop('只', 0): t = 读(M.云 / 'art/sand_town/逆光/槐树下/平地.png'); assert t.shape == a.shape, (t.shape, a.shape); return Y.压(a, 只=t[..., 3] == 0, **c)
                    return Y.压(a, **c)
        return a
    return f
def 上气(im, 号, 气):
    x, y = M.镜[号]['镜头']; b = im.convert('RGBA'); t = I.fromarray(气); q = I.new('RGBA', im.size); q.paste(t, (206 - x, 238 - y)); b.alpha_composite(q); return b.convert('RGB')
def 拿环(p, a):
    """镇02：船壳圈那张右半是竖着的铁环，只留左上的断梁"""
    if '船壳圈' in p: a = a.copy(); a[:, 392:] = 0
    return a
def 看(出, 号们):
    R = 做(); 旧 = {p: 原(p) for p in R}; 气 = 热气()[0]
    for n in 号们:
        if n == '镇02': t = {'前': M.拼(n)[0], '配': M.拼(n, 拿环)[0]}
        else: t = {'前': M.拼(n, 换法(旧, 0))[0], '房': 上气(M.拼(n, 换法(R, 0))[0], n, 气), '配': 上气(M.拼(n, 换法(R, 1))[0], n, 气)}
        [v.save(f'{出}/{n}_{k}.png') for k, v in t.items()]; print(n, *('%s 闹%d 静%d' % (k, *M.量(v)) for k, v in t.items()))
if __name__ == '__main__':
    if sys.argv[1] == '看': 看(sys.argv[2], sys.argv[3:] or ['镇07', '镇08', '镇09', '镇18'])
    if sys.argv[1] == '出':
        for p, a in 做().items(): I.fromarray(a).save(成 / p)
        t = 热气(); I.fromarray(np.concatenate(t, 1)).save(成 / 'mian/热气_动.png'); print('写好了')
