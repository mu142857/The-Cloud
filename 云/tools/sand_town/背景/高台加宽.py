"""集市天边那排粉色平顶山接宽（sand-far，横着走一整趟）。
原来 720 宽、横速 .036，从赶集路走到集市东头五千多格只挪 190，二十几屏都是同两座山夹着太阳。现在 960 宽、横速 .07：进集市是左边那座，中间是豁口，往东是右边那座。
照游戏里那版（远景层次/ 三张，2026-12-25 审过的）接，原来的 720 格一格不动：从豁口里 318、319 两列当中剖开（那两列颜色一模一样），右半边整块往右挪 240，新画的只有当中 240 格。
为什么接在当中、不接两头：太阳横速 .03，在这张图里要从 331 走到 569。接两头的话 385 往后就是右边那座山，太阳半路就走到山后头去了。
新画的 240 格不自己配颜色，每一格都是从原图某一格抄来的，中午、傍晚、抄的是同一格，所以两张对得上。
python3 -B 高台加宽.py 试 夹   → 只写到夹里
python3 -B 高台加宽.py 出     → 天/高台_高台.png、天/傍晚/高台_高台.png、天/沙影.png、天/沙墙.png、天/傍晚/沙墙.png、天.json 里的速和宽"""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image
云 = Path(__file__).resolve().parents[3]; 图 = 云 / 'art/sand_town'; D = 图 / '背景/天'; 原 = 图 / '远景层次'; 缝, 加, UP, 速, 左多 = 319, 240, 44, .07, 40; 宽 = 720 + 加
def 读(p): return np.array(Image.open(p).convert('RGBA'))
def 线(n, 格, sd): r = np.random.default_rng(sd); k = np.r_[-格, np.cumsum(r.uniform(.5, 1.5, int(n / 格 * 3) + 9) * 格)]; return np.interp(np.arange(n), k, r.uniform(-1, 1, len(k)))
def 当中(a):
    """当中 240 格各从原图哪一格抄：回 (行, 列)。地是接缝那一列的一条条颜色往里铺，条与条的界线自己起伏，到两头收回原位，所以接缝看不出。行 -1 = 透明。"""
    h = a.shape[0]; 列 = a[:, 缝].astype(int); 顶 = int((列[:, 3] > 0).argmax()); 界 = [y for y in range(顶, h) if y == 顶 or (列[y] != 列[y - 1]).any()]; r = np.random.default_rng(5); xs = np.arange(加); 收 = np.clip(np.minimum(xs, 加 - 1 - xs) / 26, 0, 1)
    行 = np.full((h, 加), -1); 列_ = np.full((h, 加), 缝); 上 = np.full(加, -1); 带 = np.full((h, 加), -1); Y = np.arange(h)[:, None]
    for k, y0 in enumerate(界): 起 = np.maximum(y0 + np.round((1.2 if k == 0 else 3.4) * 线(加, 26, 50 + k) * 收), 上 + 1); 上 = 起; m = Y >= 起[None]; 行[m] = y0; 带[m] = k
    def 笔(x, y, 长, 厚, k):                                             # 横着一缕，两头尖，不出这 240 格
        for t in range(int(长)):
            q = int(x + t)
            if 2 <= q < 加 - 2:
                e = 厚 * min(1, min(t, 长 - t) / (长 * .3)); y1 = int(round(y + .6 * np.sin(t / 17))); m = slice(y1, y1 + max(1, int(round(e)))); ok = 行[m, q] >= 0; 行[m, q] = np.where(ok, 界[k], 行[m, q])
    for x, dy, 长, 厚, 差 in ((10, 5, 74, 3, 1), (30, 13, 92, 3, -1), (62, 3, 60, 2, 1), (88, 8, 104, 4, 1), (96, 19, 88, 3, 1), (140, 4, 52, 2, 1), (158, 15, 74, 3, -1), (170, 9, 62, 3, 1), (120, 28, 96, 3, -1)):
        y = 顶 + dy; k = int(带[y, x + 长 // 2]); 笔(x, y, 长, 厚, int(np.clip(k + 差, 0, len(界) - 1)))      # 地上少而宽的几笔，和原图那几条差不多粗
    亮, 中, 暗 = (UP + 127, 346), (UP + 133, 380), (UP + 129, 393)          # 小平顶山的三档颜色，抄原图里那座小的、它右边的地、右边山脚
    def 山(顶线, 褶=()):
        """褶 = (顶上的 x, 宽, 往下多深, 往下歪几格, 哪一档)：从顶上往下收窄的一道，不到底"""
        x0, x1 = 顶线[0][0], 顶线[-1][0]; 顶_ = {q: int(round(np.interp(q, *zip(*顶线)))) + UP for q in range(x0, x1 + 1)}; 底 = {q: int((行[:, q] >= 0).argmax()) for q in 顶_}
        for q, y in 顶_.items(): 行[y:底[q] + 1, q], 列_[y:底[q] + 1, q] = 亮
        for x, w, 深, 歪, c in 褶:
            for t in range(深):
                for q in range(int(round(x + 歪 * t / 深)), int(round(x + 歪 * t / 深 + w * (1 - t / 深)**.5 + .5))):
                    y = 顶_.get(q, 999) + 1 + t
                    if q in 顶_ and y <= 底[q]: 行[y, q], 列_[y, q] = c
    # 三座矮的，高矮宽窄都不一样，都在太阳底下；暗面背着豁口当中
    山([(48, 132), (54, 129), (56, 127), (66, 126), (69, 128), (76, 132)], [(56, 3, 4, -3, 中)])
    山([(96, 132), (106, 129), (113, 127), (116, 122), (119, 120), (138, 119), (141, 121), (149, 122), (152, 126), (160, 129), (172, 132)], [(117, 5, 9, -5, 暗), (133, 2, 6, 2, 中), (143, 3, 5, 1, 中)])
    山([(200, 132), (207, 129), (210, 124), (214, 123), (217, 128), (226, 132)], [(214, 3, 6, 4, 中)])
    return 行, 列_
def 接(a, 行, 列_): n = a[np.maximum(行, 0), 列_].copy(); n[行 < 0] = 0; return np.concatenate([a[:, :缝], n, a[:, 缝:]], 1)
def 接影(s):
    """沙后头的影子跟着山接宽，原来的 760 格也一格不动。当中没有山，只让接缝上那几缕各自收尖，不齐刷刷断掉。"""
    c = 缝 + 左多; n = np.zeros((s.shape[0], 加, 4), np.uint8); r = np.random.default_rng(3)
    for 边, 列 in ((0, s[:, c - 1]), (1, s[:, c])):
        ys = np.nonzero(列[:, 3])[0]
        for g in np.split(ys, np.nonzero(np.diff(ys) > 1)[0] + 1) if len(ys) else []:
            长 = int(r.uniform(24, 90))
            for t in range(长): k = max(1, int(round(len(g) * (1 - t / 长)**.6))); u = g[(len(g) - k) // 2:][:k]; n[u, 加 - 1 - t if 边 else t] = 列[u]
    return np.concatenate([s[:, :c], n, s[:, c:]], 1)
def 沙边(a, 连=(277, 426)):
    """沙墙顶上靠太阳那道亮边：当中这一段接成一条，两头各一小截单独的收掉；身子里几格几格的深点子并进旁边。中午、傍晚各跑一遍，跑几遍都一样。"""
    a = a.copy(); c = a.astype(int); h, w = a.shape[:2]; m = a[..., 3] > 0; 顶 = m.argmax(0); 亮色 = None
    是 = lambda y, x: c[y, x, :3].sum() - c[min(顶[x] + 5, h - 1), x, :3].sum() > 40
    for x in range(连[0], 连[1]):
        if c[顶[x], x, :3].sum() - c[顶[x] + 5, x, :3].sum() > 60: 亮色 = a[顶[x], x].copy(); break
    for x in range(200, 480):
        if 连[0] <= x < 连[1]:
            if not 是(顶[x], x): a[顶[x], x] = 亮色
            if x and abs(顶[x] - 顶[x - 1]) > 1 and x > 连[0]:                     # 陡的地方竖着接上，不留缺口
                y0, y1 = sorted((顶[x], 顶[x - 1])); xx = x if 顶[x] < 顶[x - 1] else x - 1; a[y0:y1, xx] = np.where(m[y0:y1, xx][:, None], 亮色, a[y0:y1, xx])
        else:
            for y in range(顶[x], 顶[x] + 4):
                if 是(y, x): a[y, x] = a[顶[x] + 5, x]
    from scipy.ndimage import label
    u, z = np.unique(a[m][:, :3], axis=0, return_inverse=True); g = np.full((h, w), -1); g[m] = z.ravel(); L = u.sum(-1)
    for q in range(len(u)):
        b, n = label(g == q); 大 = np.bincount(b.ravel())
        for t in np.nonzero((大 < 12) & (大 > 0))[0]:
            if not t: continue
            ys, xs = np.nonzero(b == t)
            if ys.min() - 顶[xs].max() < 4: continue
            旁 = [g[yy, xx] for y, x in zip(ys, xs) for yy, xx in ((y - 1, x), (y + 1, x)) if 0 <= yy < h and g[yy, xx] not in (q, -1)]
            if 旁 and L[q] < min(L[v] for v in 旁) - 12: a[ys, xs, :3] = u[max(set(旁), key=旁.count)]
    return a
def 抬山(b, 几成=.10):
    """傍晚只把两座山身抬亮一点，好让前头后排楼的亮墙从山上分出来（横着走 35 格）。沟和暗面几乎不动，山顶那一线也不动，所以还是原来的褶子，不是蒙一层。地、豁口里的矮山不碰。"""
    o = b.astype(float); h, w = b.shape[:2]; 顶 = (b[..., 3] > 0).argmax(0); Y = np.arange(h)[:, None]; L = o[..., :3] @ (.299, .587, .114); 列 = np.arange(w); 在 = ((列 < 286) | (列 >= 385 + 加)) & (顶 < UP + 128)
    m = (b[..., 3] > 0) & 在[None] & (Y > 顶[None]) & (Y < UP + 131); 亮 = np.clip((L - 76) / 22, .1, 1); 脚 = np.clip((UP + 131 - Y) / 22, 0, 1); k = 几成 * np.round(亮 * 4) / 4 * np.ceil(脚 * 4) / 4
    o[..., :3] *= 1 + np.where(m, k, 0)[..., None]; o[..., :3] = np.clip(o[..., :3].round(), 0, 255); return o.astype(np.uint8)
if __name__ == '__main__':
    A, B, S = 读(原 / '高台_高台.png'), 读(原 / '高台_高台_傍晚.png'), 读(原 / '沙影.png'); 行, 列_ = 当中(A); a, b, c = 接(A, 行, 列_), 接(B, 行, 列_), 接影(S)
    for 旧, 新, k in ((A, a, 缝), (B, b, 缝), (S, c, 缝 + 左多)): assert (新[:, :k] == 旧[:, :k]).all() and (新[:, k + 加:] == 旧[:, k:]).all()      # 原来的一格没动
    b = 抬山(b)
    墙 = [沙边(读(图 / f'傍晚走一遍/{n}.png')) for n in ('沙墙', '傍晚_沙墙')]                # 沙墙从游戏里用的那两张起，不是 天/ 里的底稿
    出 = {'高台_高台': a, '傍晚/高台_高台': b, '沙影': c, '沙墙': 墙[0], '傍晚/沙墙': 墙[1]}
    for n, v in 出.items(): print(n, v.shape[1], '×', v.shape[0])
    if sys.argv[1] == '试':
        P = Path(sys.argv[2]); [Image.fromarray(v).save(P / f'{k}.png') for k, v in zip(('高台', '高台晚', '沙影', '沙墙', '沙墙晚'), 出.values())]
    else:
        for n, v in 出.items(): Image.fromarray(v).save(D / f'{n}.png', optimize=True)
        J = json.loads((D / '天.json').read_text())
        for l in J['层']:
            if l['名'] == '高台_高台': l['速'] = [速, .06]; l['宽'] = 宽
        (D / '天.json').write_text(json.dumps(J, ensure_ascii=False, indent=1))
