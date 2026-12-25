"""前景里会晃的几件：染布、大风筝、稻草人、两幅根帘。一件件拆开，拼成零件图，怎么晃交给游戏里那套风（cloud_steam/scripts/sway.gd）。
原来是整件画好七格换着放：上头和下摆一齐歪、一齐回，三块布也一齐动。现在拴着的那一行不动，越往下动得越多、越晚；每件自己有自己的快慢。
python3 -B 会晃.py 出        → 重画/会晃/{名}.png、{名}_傍晚.png、会晃.json
会晃.json 里一件 = {多大, 往左多出几格, 数}，和 cloud_steam/tools/swing.py 的 _near() 交回来的是同一套。"""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image
import 重画 as 重
from 重画 import OUT, F, 酒, 布橙, 布米, 席, 陶, 铁, 黑洞, MATS
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'cloud_steam/tools')); import swing
出处 = OUT / '会晃'; 号 = lambda *q: [next(i for i, k in enumerate(MATS) if k is m) for m in q]
抓, 跳 = {}, set()                                        # 抓：每一样东西画下去以后占着哪些格；跳：这一遍哪些不画
_幅, _lit, _cloth, _根, _藤 = 重.幅, 重.lit, F.cloth, 重.根, 重.藤; 数 = [0]
def 白画(s, f, *a, **k):                                   # 照画一遍再擦掉：后头的疙瘩、纹路是按画了几笔排的，跳过不画就全变样了
    留 = {q: getattr(s, q).copy() for q in ('M', 'Z', 'T', 'E')}; f(s, *a, **k); [setattr(s, q, v) for q, v in 留.items()]; return np.zeros(s.X.shape, bool)
def 幅(s, x0, w, 顶, h, mat, *a, **k):
    n = 号(mat)[0]
    if n in 跳: return 白画(s, _幅, x0, w, 顶, h, mat, *a, **k), s.X * 0, s.X * 0
    r = _幅(s, x0, w, 顶, h, mat, *a, **k); 抓[n] = r[0]; return r
def lit(s, *a, **k): 抓['s'] = s; return _lit(s, *a, **k)
def cloth(s, *a, **k):
    n = 数[0]; 数[0] += 1; return 白画(s, _cloth, *a, **k) if n in 跳 else _cloth(s, *a, **k)
def 须(f):
    def g(s, *a, **k):
        n = 数[0]; 数[0] += 1
        if n in 跳: 白画(s, f, *a, **k); return
        M, Z = s.M.copy(), s.Z.copy(); f(s, *a, **k); 抓[n] = (s.M != M) | (s.Z != Z)
    return g
重.幅, 重.lit, F.cloth, 重.根, 重.藤 = 幅, lit, cloth, 须(_根), 须(_藤)
def 画(n, *不画):
    跳.clear(); 跳.update(不画); 抓.clear(); 数[0] = 0; a = 重.ALL[n](); e = 重.末[0] if 重.末[0] is not None and 重.末[0].shape == a.shape else np.zeros_like(a); return a, e.copy(), dict(抓)
def 合(名, 件, 拍):
    """件 = [(白天图, 傍晚图, 占哪些格, 画法, 拴在第几行, 最多挪几格, 晚一个来回的几成, 跟着横杆荡几格)]，先写的在后头"""
    P = 拍 * .1; H, W = 件[0][2].shape; bits = []
    for a, e, m, 法, 顶, 多, 晚, 底 in 件: bits.append(swing._bit(a, m & (a[..., 3] > 0), 法, 顶, 多, 晚 * P, **({'base': 底} if 底 else {})))
    for (_, q), 原 in zip(bits, 件): q.update({'gust': 大风[原[3]]} if 原[5] + 原[7] else {})
    pad = math.ceil(max((q[5] + q[7]) * (1 + 大风[q[3]]) for q in 件) * 1.1) + 1; sheet, at, size, q = swing._pack(bits, (W, H), pad, P); assert at == (-pad, 0)
    夜 = np.zeros((sheet.height, sheet.width, 4), np.uint8)
    for (a, e, m, *_), (im, b) in zip(件, bits): x, y, w, h = b['cell']; X, Y = b['at'][0] - pad, b['at'][1]; 夜[y:y + h, x:x + w] = np.where((m & (a[..., 3] > 0))[..., None], e, 0)[Y:Y + h, X:X + w]
    出处.mkdir(exist_ok=True); sheet.save(出处 / f'{名}.png'); 夜[..., 3].any() and Image.fromarray(夜).save(出处 / f'{名}_傍晚.png'); return {'左边多出': pad, 'size': list(size), 'sheet': list(sheet.size), 'hang': q}
全 = lambda a: np.ones(a.shape[:2], bool)
大风 = {'布': 1.5, '摆': .8}                              # 十三秒一阵的大风多推几倍：布的下摆多动一倍半，筐、笼、灯、钩沉，只多八成
def 染布():
    o, r, w = 号(布橙, 酒, 布米); a, e, z = 画('染布'); b, f, y = 画('染布', r); c, g, _ = 画('染布', o, r, w); s = z['s']; 橙, 红 = y[o], z[r]; 露 = z[o]; b[露], f[露] = a[露], e[露]      # 后头那幅让前头挡着的地方照没有前头那幅时画
    米 = z[w] | ((a[..., 3] > 0) & (c[..., 3] == 0) & (s.X > 168) & (s.Y > 40) & ~橙 & ~露); 顶 = 46 + 17
    return 合('染布_动', [(c, g, 全(c), '摆', 0, 0, 0, 0), (b, f, 橙, '布', 顶, 6.5, .10, 0), (a, e, 红, '布', 顶, 5.5, .24, 0), (a, e, 米, '布', 顶, 6, .02, 0)], 30)      # 橙的最长还湿着，荡得慢、跟得晚；粗布又轻又短，先动
def 大风筝():
    a, e, z = 画('大风筝'); s = z['s']; 行 = np.arange(a.shape[0])[:, None]; 尾 = (行 > 178) & (a[..., 3] > 0) & (s.X < 184 - (行 - 180) * .042); return 合('大风筝_动', [(a, e, ~尾, '摆', 0, 0, 0, 0), (a, e, 尾, '布', 178, 9, .05, 0)], 26)      # 绑在竿上的那一角不动，往下一点点让风推开，尾巴最晚
def 稻草人():
    a, e, z = 画('稻草人'); s = z['s']; X, Y = s.X, s.Y; b, f, y = 画('稻草人', 1, 2); c, g, x = 画('稻草人', 0, 1, 2, 3); 布 = 号(酒, 布橙); 起 = int(s.up)
    袖 = lambda 边: 边 & (Y > 108) & (a[..., 3] > 0) & (np.isin(s.M, 布) | (Y > 178)); 左, 右 = 袖(X < 90), 袖(X > 178); 褂 = np.isin(y['s'].M, 布) & (X > 88) & (X < 176) & (Y > 98)
    头 = (Y < 100) & (s.Z > 20) & ~np.isin(s.M, 号(布米)); 架 = ~((Y < 100) & (x['s'].Z > 20) & ~np.isin(x['s'].M, 号(布米))) & ~(((X < 90) | (X > 178)) & (Y > 130)); 围 = (s.M == 号(布米)[0]) & (Y > 80)
    return 合('稻草人_动', [(c, g, 架, '摆', 0, 0, 0, 0), (b, f, 褂, '布', 起 + 118, 5, .12, 0), (a, e, 左, '布', 起 + 122, 5, .0, 0), (a, e, 右, '布', 起 + 118, 6, .22, 0), (a, e, 头, '摆', 0, 0, 0, 1.2), (a, e, 围, '摆', 0, 0, 0, 0)], 24)
def 帘(n, 伙, 拍):
    """伙 = [(哪几条根绑在一起动, 最多挪几格, 晚几成)]。根从土里出来的那一行起才动"""
    N = 0; a, _, z = 画(n); N = 数[0]; assert sorted(i for g, *_ in 伙 for i in g) == list(range(N)), (n, N); 土, e, _ = 画(n, *range(N)); 件 = [(土, e, 全(土), '摆', 0, 0, 0, 0)]
    for g, 多, 晚 in 伙:
        b, _, y = 画(n, *(i for i in range(N) if i not in g)); m = np.any([y[i] for i in g], 0); 出头 = m & (土[..., 3] == 0); 顶 = int(np.flatnonzero(出头.any(1))[0]); 件.append((b, e, m, '布', 顶, 多, 晚, 0))
    return 合(n + '_动', 件, 拍)
def 根帘(): return 帘('根帘', [((5,), 2, .30), ((6,), 2.4, .12), ((0,), 4, .0), ((3,), 4, .20), ((4,), 3, .33), ((1, 2), 3.4, .08), ((7,), 4, .16), ((8,), 5, .04), ((9,), 4.4, .26), ((10,), 2.6, .38)], 32)      # 粗的两条绞在一起，一块儿动；细藤最轻，荡得最大
def 根帘_翻(): return 帘('根帘_翻', [((5,), 1.8, .10), ((6,), 3, .28), ((0,), 4, .30), ((3,), 2.4, .06), ((4,), 3.4, .18), ((1, 2), 3.4, .22), ((7,), 5, .34), ((8,), 4, .02), ((9,), 3.6, .14), ((10,), 2.6, .26)], 32)
# ---------------------------------------------------------------- 别的吊着的：图不重画，拿现在的图按框拆。名: (一个来回几拍, [(画法, 框 [左, 上, 右, 下, …], 拴在第几行, 最多挪几格, 晚几成, 跟着上头那截荡几格)])
框 = {
    '晾绳': (24, [('布', [0, 62, 117, 180, 117, 62, 118, 113], 62, 4, .16, 0), ('布', [117, 73, 168, 180], 73, 3.4, .0, 0), ('布', [200, 72, 312, 180], 72, 3.6, .28, 0)]),
    '吊筐': (34, [('摆', [0, 0, 109, 293], 0, 6, 0, 0)]),
    '席檐': (22, [('布', [0, 72, 95, 154], 70, 1.8, .0, 0), ('布', [95, 72, 200, 154], 70, 1.8, .14, 0), ('布', [200, 72, 276, 154, 276, 72, 330, 104], 70, 1.8, .28, 0), ('摆', [276, 104, 330, 154], 72, 3, .28, 0)]),
    '陶铃': (24, [('摆', [90, 62, 130, 180], 60, 3.4, .30, 0), ('摆', [134, 70, 202, 200], 68, 3, .0, 0), ('摆', [236, 58, 290, 180], 56, 3.6, .17, 0)]),
    '滑轮架': (30, [('摆', [0, 140, 56, 300, 56, 147, 100, 300], 138, 3, .10, 0), ('布', [122, 114, 176, 472], 112, 9, .0, 0)]),
    '鸟笼': (26, [('摆', [26, 54, 104, 180], 52, 5, .0, 0), ('摆', [118, 54, 226, 250], 52, 6, .26, 0)]),
    '土根': (32, [('布', [0, 0, 90, 266], 10, 3, .22, 0), ('布', [90, 0, 200, 266], 6, 4, .0, 0), ('布', [200, 0, 330, 266], 14, 3, .12, 0)]),
    '吊钩': (30, [('摆', [0, 0, 106, 150], 0, 2, 0, 0), ('摆', [0, 150, 106, 312], 150, 4, .10, 2)]),
    '挂绳_翻': (28, [('摆', [0, 0, 62, 256], 0, 5, .0, 0), ('布', [62, 0, 110, 256], 0, 7, .20, 0)]),
    '渔网': (30, [('布', [0, 62, 330, 216], 60, 5, 0, 0)]),
    '吊灯': (28, [('摆', [0, 0, 88, 216], 0, 4, .12, 0), ('摆', [88, 0, 150, 216], 0, 5, .0, 0)]),
    '撑木': (24, [('摆', [344, 90, 390, 236], 88, 3, 0, 0)]),
}
撤 = {'陶铃': (0, 2)}                                    # 框里第几件不要了（崖里 12～16 格减件，12-25 主会话准的：三只留最大的一只）
def 中(n):
    """七格图「不歪」的那一格，和它傍晚那一层。从画的人那边读，不读游戏里的：接进去以后游戏里就是零件图了"""
    p = next(p for p in (OUT / f'{n}_动.png', OUT / '补头尾' / f'{n}_动.png', OUT.parent / '样张/件' / f'{n}_动.png') if p.exists() and (p.parent == OUT or p.parent.name != '补头尾' or n in ('滑轮架', '大风筝'))); im = Image.open(p).convert('RGBA'); w = im.width // 7; a = np.array(im)[:, 3 * w:4 * w]; e = np.zeros_like(a); f = p.with_name(f'{n}_动_傍晚.png')
    if p.parent == OUT and f.exists(): e = np.array(Image.open(f).convert('RGBA'))[:, 3 * w:4 * w]
    return a, e
def 拆(n):
    a, e = 中(n); 拍, 件 = 框[n]; 剩 = a[..., 3] > 0; 出, 丢 = [], []
    for 法, B, *数_ in 件:
        m = np.zeros_like(剩)
        for l, t, r, b in zip(*[iter(B)] * 4): m[t:b, l:r] = 剩[t:b, l:r]
        assert m.any(), (n, B); 剩 = 剩 & ~m
        if len(出) + len(丢) in 撤.get(n, ()):              # 连枝子底下露着的那点线头一起抹掉：左右三格外都是空的才算线头
            丢.append(m); x = int(np.median(np.nonzero(m[B[1] + 12])[0])); 枝 = np.zeros_like(剩)      # 框里压着的那截枝子要还回去：从框顶上接下来、没断开的才是枝子
            for u in range(B[0], B[2]):
                v = next((k for k in range(B[1], B[1] + 5) if m[k, u]), B[3])                      # 枝子上沿有几列就在框里
                while abs(u - x) > 2 and v < B[3] and m[v, u]: 枝[v, u] = True; v += 1
            for u in range(x - 2, x + 3): 枝[:, u] = 枝[:, x - 3] & 枝[:, x + 3] & m[:, u]                # 线那几列照两边的枝子底
            空 = ~(剩 | 枝); q = np.zeros_like(剩); q[B[1] - 8:B[1], x - 2:x + 3] = True; 剩 = (剩 & ~(q & np.roll(空, 4, 1) & np.roll(空, -4, 1))) | 枝; continue
        出.append((a, e, m, 法, *数_))
    return 合(n + '_动', ([(a, e, 剩, '摆', 0, 0, 0, 0)] if 剩.any() else []) + 出, 拍)
做 = dict(染布_动=染布, 大风筝_动=大风筝, 稻草人_动=稻草人, 根帘_动=根帘, 根帘_翻_动=根帘_翻)
if __name__ == '__main__':
    账 = json.loads((出处 / '会晃.json').read_text()) if len(sys.argv) > 2 else {}; 要 = sys.argv[2:]      # 会晃.py 出 陶铃 = 只重出这几件
    账 |= {n: f() for n, f in 做.items() if not 要 or n[:-2] in 要} | {n + '_动': 拆(n) for n in 框 if not 要 or n in 要}
    for n, q in ((n, q) for n, q in 账.items() if not 要 or n[:-2] in 要):                               # 没风的时候要和原来「不歪」的那一格对得上
        p = np.array(swing.pose(Image.open(出处 / f'{n}.png'), q['size'], q['hang'])); 旧 = 中(n[:-2])[0]; w = 旧.shape[1]; p = p[:, q['左边多出']:q['左边多出'] + w]
        print(n, q['size'], q['sheet'], '不动时颜色不一样的', int((p != 旧).any(-1).sum()), '形状对不上的', int(((p[..., 3] > 0) != (旧[..., 3] > 0)).sum()))
    (出处 / '会晃.json').write_text(json.dumps(账, ensure_ascii=False, indent=1))
