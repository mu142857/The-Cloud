"""暗渠两栋屋里的家具（歇脚屋两件、淘渠人家五件）。原图只是几块平色，照原来的轮廓把里面重画，存到 art/sand_town/逆光/小物件/：
  <名>.png      平常的：整件待在暗处。章鱼变成它就用这张
  <名>_光.png   站在原位用：接到一点灯光（淘家）或光柱边上的散光（歇脚屋）。轮廓一样；没接到光的没有这张
  暗渠屋里.py [看 文件夹]     出图；看 = 两间屋整屏的图和放大
主次（定调一屏/主次.md）：淘家的主角是灯，歇脚屋的主角是那束光。家具只比墙亮一点点，里面的花纹只差一档。"""
import sys, json; from pathlib import Path; 我_ = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
sys.path[:0] = [str(我_.parent / '定调一屏')]; import numpy as np; from PIL import Image; from 底子 import noise, shift
ROOT = 我_.parents[2]; OUT = ROOT / 'art/sand_town/逆光/小物件'; AR = ROOT.parent / 'cloud_steam/art/areas'
MINE = {p['id']: dict(p, 块=b) for b in ('sand_qu_s3', 'sand_qu_x2') for p in json.loads((AR / b / 'walk.json').read_text())['props'] if p.get('house') in ('xie', 'tao')}
hx = lambda s: np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()], float)
#      一档比一档亮，头三四档平时用，后面几档只给接到光的地方
木 = hx('2c1412 3a1c17 4a261d 5a3024 6b3b2a 7e4a32 9a6040 bd8152 dda86c'); 陶 = hx('30130f 421a15 55231a 682d20 7c3828 924631 ac5b3d cb7e52 e6a972'); 泥 = hx('321a17 432420 543029 653c32 77493b 8b5946 a67054 c79168 e4ba86')
布 = hx('351a1b 482526 5a3130 6b3d39 7c4a43 905b4e aa7560 c99776 e4be94'); 条 = hx('2e1216 40181b 521f21 642827 76332d 8a4236 a35b45 c17f5a dba877'); 铁 = hx('261613 33201b 412b24 50382e 60463a 745747 90705a b39474 d6bd95')
P_ = [木, 陶, 泥, 布, 条, 铁]
class 板:
    """一张和原图一样大的小图。T 是第几档（可以有小数），M 是哪种颜色，最后取整上色。"""
    def __init__(s, n):
        p = MINE[n]; a = np.array(Image.open(AR / p['块'] / f'props/{n}.png').convert('RGBA')); s.n, s.p, s.a = n, p, a; s.m = a[..., 3] > 127; s.h, s.w = s.m.shape; s.Y, s.X = np.mgrid[:s.h, :s.w]; s.T = np.full(s.m.shape, 2.); s.M = np.zeros(s.m.shape, int); s.top = s.m & ~shift(s.m, 0, 1, False)
        s.L = np.zeros(s.m.shape)       # 光照到了加几档
    def nz(s, cx, cy, k=0): return noise(s.w, s.h, cx, cy, sum(map(ord, s.n)) + k) - .5
    def box(s, x0, y0, x1, y1, t=None, mat=None, add=0.):      # 两头都算在内
        q = s.m & (s.X >= x0) & (s.X <= x1) & (s.Y >= y0) & (s.Y <= y1); s.T[q] = s.T[q] + add if t is None else t
        if mat is not None: s.M[q] = mat
        return q
    def dot(s, L, t, mat=None): [s.box(x, y, x, y, t, mat) for x, y in L]
    def grain(s, q, k=0, a=1.1): v = s.nz(9, 1.6, k); s.T[q] += (np.where(v > .2, .6, 0) + np.where(v < -.2, -.7, 0))[q] * a                    # 顺着木头的纹
    def out(s, 光=False):
        t = np.clip(np.round(s.T + (s.L if 光 else 0) - .01), 0, 8).astype(int); o = np.zeros((s.h, s.w, 4), np.uint8)
        for j, r in enumerate(P_): q = s.m & (s.M == j); o[q, :3] = r[t[q]]
        o[s.m, 3] = 255; return o
def 罐(s, mat, rim, 水线):
    """圆肚子的罐和缸：中间偏右鼓出来，两边转暗，拉坯的横圈只差一点，底下返潮。"""
    s.M[:] = mat; X0 = np.array([np.flatnonzero(r)[0] if r.any() else 0 for r in s.m])[:, None]; X1 = np.array([np.flatnonzero(r)[-1] if r.any() else 1 for r in s.m])[:, None]; u = (s.X - (X0 + X1) / 2) / np.maximum((X1 - X0) / 2, 1); s.u = u
    s.T = 3.1 - 1.9 * np.abs(u - .12) ** 1.7 - .9 * (s.Y / s.h - .35).clip(0) + .4 * s.nz(9, 8, 1); r = np.mod(s.Y + np.round(1.4 * (1 - u * u)), 6) == 0; s.T[r & (s.Y > rim + 3) & (s.nz(5, 3, 8) > -.05)] -= .35
    s.T[s.Y < rim] = 3.0 - .9 * np.abs(u[s.Y < rim]); s.T[s.Y == 0] += .5; s.T[(s.Y >= rim) & (s.Y < rim + 2)] = 1.2; w = s.Y > 水线 + 1.6 * s.nz(6, 9, 3) * 2; s.T[w] -= .7; return u
def 淘家的水缸():
    s = 板('淘家的水缸'); u = 罐(s, 2, 3, 27); d = (s.X > 5) & (s.Y >= 5) & (s.Y < 9 + 5 * (s.nz(3, 40, 7) + .5)) & (np.abs(u) < .86); s.T[d] += .55                       # 缸口淌下来的釉
    c = [(9, 14), (10, 15), (10, 16), (11, 17), (11, 18), (10, 19), (11, 20), (12, 21), (12, 22)]; s.dot(c, .6); s.dot([(9, 16), (11, 16), (10, 20), (12, 20)], 3.6, 5)                          # 一道旧裂，钉过两个锔子
    f = np.clip((u - .35) / .6, 0, 1) * np.clip(1 - np.abs(s.Y - 12) / 15, 0, 1); s.L = np.round(1.5 * f); return s                                                                             # 灯远，只右肩沾一点
def 木面(s, y0, y1, k):                                    # 一块横着的厚板：上沿一线亮，底沿一线暗，板头两圈年轮
    q = s.box(0, y0, s.w, y1, 3., 0); s.grain(q, k); s.box(0, y0, s.w, y0, 4.); s.box(0, y1, s.w, y1, 1.6); return q
def 淘家的饭桌():
    s = 板('淘家的饭桌'); s.M[:] = 0; 木面(s, 0, 3, 1); s.dot([(13, 1), (13, 2), (29, 2)], 1.); s.dot([(20, 0), (21, 0), (35, 0)], 3.)                                                            # 桌面：拼缝、磕掉的口子
    q = s.box(3, 4, 40, 8, 1.7); s.grain(q, 2, .8); s.box(3, 4, 40, 4, .4); [s.box(a, 4, a + 3, 19, 2.2) for a in (3, 37)]; [s.box(a, 4, a, 19, 2.9) for a in (6, 40)]; [s.box(a, 4, a, 19, 1.2) for a in (3, 37)]; s.dot([(5, 6), (38, 6)], .5)
    q = s.box(7, 15, 36, 17, 1.7); s.grain(q, 4, .8); s.box(7, 15, 36, 15, 2.5); s.box(3, 18, 40, 19, add=-.8); s.box(17, 15, 26, 15, 3.2)                                                         # 踩亮了的横档
    f = np.clip((s.X - 14) / 30, 0, 1); s.L = np.where(s.Y == 0, np.round(2.4 * f), np.where((s.Y < 3), np.round(1.2 * f), 0)); s.L[(s.X >= 40) & (s.Y > 3) & (s.Y < 16)] = 1; return s
def 淘家的灶():
    s = 板('淘家的灶'); s.M[:] = 2; s.T = 2.7 + .9 * s.nz(8, 6, 1) - .5 * (s.Y / 30); q = s.box(0, 0, 31, 2, 3.2, 2); s.T[q] += .8 * s.nz(7, 3, 2)[q]; s.box(0, 0, 31, 0, 3.9); s.box(0, 3, 31, 3, 1.)                                    # 抹平的灶台
    cx, cy = 13.5, 18.; d = np.hypot((s.X - cx) / 6.2, (s.Y - cy) / 6.4); hole = np.where(s.Y > cy, np.abs(s.X - cx) < 6.2, d < 1) & (s.Y < 27); ring = np.where(s.Y > cy, np.abs(s.X - cx) < 8.2, np.hypot((s.X - cx) / 8.2, (s.Y - cy) / 8.6) < 1) & (s.Y < 27) & ~hole; s.T[ring] = 2.1; s.M[ring] = 1; an = np.arctan2(s.Y - cy, s.X - cx); s.T[ring & (np.abs(np.sin(an * 4.5)) < .22)] = 1.       # 灶门一圈砖
    s.T[hole] = 0; s.M[hole] = 0; soot = (np.abs(s.X - cx) < 5 - .45 * (s.Y - 10) * (s.Y < 10) + 3 * s.nz(4, 4, 5)) & (s.Y > 3) & (s.Y < 12) & ~ring & ~hole; s.T[soot] -= 1.1                       # 烟熏黑的一片
    s.box(8, 25, 19, 26, 1.2, 5); s.dot([(10, 25), (13, 25), (14, 25), (17, 25)], 3., 1); s.dot([(12, 24), (15, 24)], 1.6, 1)                                                                     # 一把灰，火早灭了
    s.dot([(25, 9), (25, 10), (26, 11), (26, 12), (27, 13), (27, 14), (28, 15)], 1.2); s.box(24, 20, 28, 21, 1.9, 1); s.box(26, 23, 30, 24, 1.7, 1); s.box(24, 22, 30, 22, 1.2); s.box(0, 27, 31, 29, add=-.9)                                # 裂缝，泥皮掉了露出两块砖
    f = np.clip((s.X - 2) / 26, 0, 1); g = np.clip(1 - (s.Y - 3) / 20, 0, 1); s.L = np.where(s.Y == 0, np.round(1.2 + 3.0 * f), np.where(s.Y < 3, np.round(.5 + 2.3 * f), np.round(1.9 * f ** 1.6 * g))); s.L[(s.X >= 30) & (s.Y > 2)] = np.round(3.2 * np.clip(1 - s.Y / 30, 0, 1))[(s.X >= 30) & (s.Y > 2)]; s.L[hole | (s.Y == 3)] = 0; return s
def 上铺的被卷():
    s = 板('上铺的被卷'); s.M[:] = 3; bag = np.minimum(np.abs(s.X - 11.5), np.abs(s.X - 28.5)); v = (s.Y - 6 + 1.6 * np.exp(-(bag / 3.) ** 2)) / 13.; s.T = 3.0 - 1.7 * np.clip(v, -.4, 1) ** 2 - 1.1 * np.exp(-(bag / 2.2) ** 2) + .35 * np.cos((s.X - 20) / 5.); s.T[s.top] += .5                    # 软的一筒，绳子勒的地方陷下去，中间鼓着
    for x, y, dx, n in ((9, 5, -1, 4), (14, 4, 1, 5), (15, 11, 1, 4), (26, 4, -1, 5), (25, 10, -1, 3), (31, 6, 1, 3), (8, 11, -1, 3)):                                                             # 从绳子底下撑开的褶
        for k in range(n): s.box(x + dx * k, y + k // 2, x + dx * k, y + k // 2, add=-.9); s.box(x + dx * k, y + k // 2 + 1, x + dx * k, y + k // 2 + 1, add=.5)
    f = np.round(14 + 1.2 * np.sin(s.X / 5.) + (s.X > 20)); s.T[(s.Y == f) & (s.X > 1) & (s.X < 34)] = .7; s.T[(s.Y == f - 1) & (s.X > 1) & (s.X < 34)] += .8; q = (s.Y > f) & s.m; s.M[q & (s.X < 34)] = 4; s.T[q] -= .1                                      # 被边：里子是暗红的，翻出来一条
    s.box(18, 6, 22, 9, None, 4); s.dot([(17, 6), (17, 8), (23, 7), (23, 9), (19, 5), (21, 10)], 3.6)                                                                                                    # 一块补丁，针脚
    for a in (11, 28): s.box(a, 1, a, 19, 3., 0); s.box(a + 1, 1, a + 1, 19, 1.3, 0); s.dot([(a, y) for y in range(3, 19, 4)], 1.8)
    s.dot([(10, 5), (12, 5), (13, 6), (10, 7), (12, 7), (13, 8), (13, 9)], 3.2, 0); e = np.hypot((s.X - 36.5) / 3.2, (s.Y - 9.5) / 7.); s.T[(e < 1) & s.m] = 1.6; s.T[(np.abs(e - .66) < .15) & s.m] = 2.7; s.T[(e < .28) & s.m] = .8; s.box(0, 19, 39, 19, add=-.9); return s      # 绳结；右头看得见一圈圈卷进去
def 上铺的木箱():
    s = 板('上铺的木箱'); s.M[:] = 0; 木面(s, 0, 3, 1); s.box(0, 4, 33, 4, .4); q = s.box(0, 5, 33, 25, 2.1); s.grain(q, 2, .7)
    for y in (11, 18): s.box(0, y, 33, y, .9); s.box(0, y + 1, 33, y + 1, add=.4)
    for a in (4, 27): q = s.box(a, 0, a + 2, 25, 1.9, 5); s.box(a, 0, a, 25, 2.6); s.box(a + 2, 0, a + 2, 25, 1.); s.dot([(a + 1, 2), (a + 1, 7), (a + 1, 14), (a + 1, 22)], 3.6)                       # 两道铁箍，钉子
    s.box(14, 3, 19, 8, 2., 5); s.box(14, 3, 19, 3, 3.); s.dot([(16, 6), (17, 6), (16, 7)], 0); s.box(12, 13, 21, 13, 1.2, 5); s.dot([(12, 14), (21, 14)], 1.2, 5); s.box(13, 14, 20, 14, .5); s.box(31, 4, 33, 25, add=-.6); s.box(0, 24, 33, 25, add=-.8)      # 锁片、提手
    return s
def 歇脚屋的水罐():
    s = 板('歇脚屋的水罐'); u = 罐(s, 1, 3, 20); s.box(0, 8, 17, 8, add=.7); s.box(0, 9, 17, 9, add=-.6)                                                 # 肩上一道弦纹
    s.dot([(5, 0), (6, 0), (6, 1)], 1.); f = np.clip((u - .15) / .75, 0, 1); k = np.clip(1 - np.abs(s.Y - 16) / 17, .3, 1); s.L = np.round(2.3 * f * k); s.L[(s.Y >= 3) & (s.Y < 5)] = 0; return s                 # 右边朝着光柱
def 歇脚屋的长凳():
    s = 板('歇脚屋的长凳'); s.M[:] = 0; 木面(s, 0, 3, 1); s.dot([(9, 0), (10, 0), (18, 0)], 3.); s.dot([(20, 2), (21, 2)], 1.); s.box(3, 4, 24, 4, .4); s.box(3, 5, 24, 6, 1.6)
    [s.box(a, 4, a + 3, 15, 2.1) for a in (3, 21)]; [s.box(a, 5, a, 15, 2.8) for a in (3, 21)]; [s.box(a + 3, 5, a + 3, 15, 1.2) for a in (3, 21)]; q = s.box(7, 12, 20, 14, 1.7); s.box(7, 12, 20, 12, 2.5); s.box(3, 15, 24, 15, add=-.6)
    f = np.clip(1 - s.X / 17, 0, 1); s.L = np.where(s.Y == 0, np.round(3.4 * f), np.where(s.Y < 3, np.round(2. * f), 0)); s.L[(s.X <= 3) & (s.Y > 4)] = 2; s.L[(s.X >= 21) & (s.X <= 21) & (s.Y > 10)] = 1; return s      # 左头朝着光柱
def run():
    R = {}
    for n in MINE:
        s = globals()[n](); b, o = s.out(), s.out(True); assert ((b[..., 3] > 0) == s.m).all() and ((o[..., 3] > 0) == s.m).all() and b.shape == s.a.shape; Image.fromarray(b).save(OUT / f'{n}.png'); f = OUT / f'{n}_光.png'; ch = int((b != o).any(-1).sum())
        Image.fromarray(o).save(f) if ch > 6 else f.unlink(missing_ok=True); R[n] = (b, o, ch)
    return R
def look(R, D):
    D = Path(D); A = sys.argv; sys.argv = ['x']; sys.path.insert(0, str(我_.parent / '沙漠房子')); import 看暗渠 as V; sys.argv = A; op = V.op; H = ROOT / 'art/sand_town/沙漠房子/成品'; T = []
    V.op = lambda p: Image.fromarray(R[Path(p).stem][1]) if Path(p).stem in R else op(p)
    for hs, 名, cx, cy, 章, (x0, y0, x1, y1) in (('tao', '淘渠人家', 1874, 604, (2188, 819), (70, 65, 382, 220)), ('xie', '歇脚屋', 2262, 184, (2478, 424), (160, 155, 300, 250))):
        for 有, 尾 in ((章, ''), (None, '_没章鱼')): im = V.屏(H / hs, cx, cy, True, 有); im.save(D / f'屋里_{名}{尾}.png'); T.append(im.crop((x0, y0, x1, y1)))
    W = Image.new('RGB', (1568, 5 * (155 + 95) + 8 + 775 + 8), (20, 16, 18)); W.paste(T[1].resize((1560, 775), 0), (0, 0)); W.paste(T[0].resize((1560, 775), 0), (0, 783)); [W.paste(t.resize((700, 475), 0), (i * 710, 1566)) for i, t in enumerate(T[2:])]; W.save(D / '放大.png')
if __name__ == '__main__':
    R = run(); print({n: q[2] for n, q in R.items()}); len(sys.argv) > 2 and look(R, sys.argv[2])
