"""粗绳上的疙瘩：滑子滑到跟前撞上、掉头（sand-things 画，sand-police 用）。葡萄桥粗绳两头、老吊桥上头那根，三处同一张。
  python3 -B 绳结.py 看 → 草稿   |  交 → art/sand_town/滑子/绳结.png、绳结.json
三格横排，每格 100 毫秒：平时；被从左边顶扁；弹回来、绳头甩一下。颜色取自 沟口_12_前景近 那根绳，亮的朝上。"""
import sys, math, json; from pathlib import Path; import numpy as np; from PIL import Image
G = Path(__file__).resolve().parents[4]; 存 = G / '云/art/sand_town/滑子'; 试 = Path('/private/tmp/claude-501/s/328603083960/scratchpad/秤')
W, H, CX, CY = 28, 26, 14, 10          # 一格多大；绳子的中线从 (14, 10) 穿过去
色 = np.array([(18, 9, 4), (26, 15, 6), (35, 22, 10), (47, 31, 15), (84, 68, 38), (133, 114, 68)])
def 曲(P, n=10):
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]; o = []
    for i in range(1, len(Q) - 2):
        for k in range(n): t = k / n; a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array([*o, P[-1]])
def 结(宽=1., 高=1., 挪=0., 尾=((2, 4), (3, 7), (2.4, 10)), 她=False):
    a = np.zeros((H, W, 4), np.uint8); Y, X = np.mgrid[:H, :W].astype(float); X += .5; Y += .5
    def 股(P, r, 收=0.):
        """一股绳：先留一圈最深的缝，再照上亮下暗铺，一道一道拧的纹"""
        C = 曲(P); C = np.stack([CX + 挪 + C[:, 0] * 宽, CY + C[:, 1] * 高], 1); d = np.hypot(X[..., None] - C[:, 0], Y[..., None] - C[:, 1]); i = d.argmin(-1); d = d.min(-1); 几 = i / len(C); R_ = r - 收 * 几; T = np.gradient(C, axis=0)[i]; n = np.hypot(T[..., 0], T[..., 1]) + 1e-6
        缝 = (d <= R_ + 1.0) & (a[..., 3] > 0); a[缝, :3] = 色[0]; m = d <= R_; 上 = (Y - C[i][..., 1]) / R_; 左 = (X - C[i][..., 0]) / R_; 光 = -.85 * 上 - .4 * 左
        走 = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))][i]; 横 = ((X - C[i][..., 0]) * -T[..., 1] + (Y - C[i][..., 1]) * T[..., 0]) / n; 纹 = np.floor((走 + 横 * .9) / 1.5) % 2
        光 = 光 - .055 * (Y - CY + 2); v = 1.6 + 1.5 * 光 + .5 * (纹 - .5); v = np.where(光 > .78, 5, np.where(光 > .5, 4, np.minimum(v, 3))); a[m, :3] = 色[np.clip(np.round(v), 0, 5).astype(int)][m]; a[m, 3] = 255
    股([(3, -2) if 她 else (3, 2), *尾], 1.7, .5)                                            # 垂下来的绳头
    q = np.array(尾[-1]) * (宽, 高) + (CX + 挪, CY); m = np.hypot(X - q[0], Y - q[1] - .4) < 1.5; a[m, :3] = 色[1]; a[m, 3] = 255; [a.__setitem__((min(H - 1, int(q[1] + k)), int(q[0] + e)), (*色[c], 255)) for e, k, c in ((-1, 2, 3), (1, 2, 1), (0, 1, 4)) if not 她]      # 头上散开的几根毛
    if 她:      # 她自己打的：松松垮垮，一个圈没收紧，耷拉在底下，两股乱压
        [a.__setitem__((int(q[1] + y), int(q[0] + x)), (*色[c], 255)) for x, y, c in ((-1, -2, 4), (1, -2, 5), (2, 0, 3))]
        股([(-3, 1), (-6.4, 4), (-5.4, 7.6), (-1.6, 7.4), (.6, 3)], 1.45)
        垫 = np.hypot((X - CX - 挪) / (4.4 * 宽), (Y - CY) / (2.8 * 高)) < 1; a[垫, :3] = 色[0]; a[垫, 3] = 255
        股([(-6.6, .6), (-4.4, -2.8), (-.4, -2.2)], 1.7); 股([(1.6, 2.6), (5, 2.2), (6.2, -.6)], 1.6)
        股([(-4.2, 2.6), (-.4, .6), (3.6, -3.2)], 1.8); 股([(-1.6, -3.4), (.8, .2), (.6, 3.8)], 1.8)
        return a
    垫 = np.hypot((X - CX - 挪) / (5.2 * 宽), (Y - CY - .4) / (3.4 * 高)) < 1; a[垫, :3] = 色[0]; a[垫, 3] = 255
    股([(-7.6, .2), (-6, -2.4), (-3.4, -2.6)], 1.8); 股([(-7.4, .8), (-5.4, 2.6), (-2, 2.8)], 1.6)      # 左边鼓出来的一圈
    股([(3, -2.2), (6, -2), (7.4, .4)], 1.7); 股([(7.2, .6), (5.4, 2.8), (2.4, 3)], 1.7)      # 右边的一圈
    股([(-4.6, 3.6), (-3.2, 0), (-.6, -4.3)], 2.)                       # 正面压着的两道，上下都冒出头
    股([(.2, 4.4), (1.8, .4), (4.2, -3.9)], 2.)
    a[(a[..., 3] > 0) & (Y < 0)] = 0; return a
格 = [lambda: 结(), lambda: 结(.74, 1.14, 1.6, ((2, 4), (.6, 7), (-2.2, 9))), lambda: 结(1.06, .95, -.6, ((2, 4), (4.6, 6.8), (8, 8)))]
她的 = [lambda: 结(她=True, 尾=((4.4, -4), (6.4, -6), (9, -6.6))), lambda: 结(.76, 1.12, 1.6, ((3.4, -4), (3.4, -6.4), (1.6, -7.6)), True), lambda: 结(1.06, .95, -.6, ((5, -3.6), (8, -4), (10.4, -2.4)), True)]
if __name__ == '__main__':
    自己 = '她' in sys.argv; F = [Image.fromarray(f()) for f in (她的 if 自己 else 格)]
    if sys.argv[1] == '看':
        r = Image.open(G / 'cloud_steam/art/newlook/lianggou/沟口_12_前景近.png').convert('RGBA'); o = Image.new('RGB', (1200, 640), (236, 196, 160)); s = Image.new('RGBA', (100, 40), (214, 178, 146, 255)); s.alpha_composite(r.crop((150, 0, 250, 30)), (0, 8)); y = 8 + 7 + 2      # 图里第 200 列，上沿第 7 行，厚 4
        for i, f in enumerate(F): q = s.copy(); q.alpha_composite(f, (50 - CX, y - CY)); o.paste(q.crop((20, 0, 80, 36)).resize((396, 238), 0).convert('RGB'), (i * 400, 0)); o.paste(q.convert('RGB').resize((200, 80), 0), (i * 220, 260)); o.paste(q.convert('RGB'), (i * 120 + 700, 260)); g = f.resize((W * 12, H * 11), 0); o.paste(g, (i * 380 + 10, 350), g)
        o.save(试 / '结.png'); print([f.getbbox() for f in F])
    if sys.argv[1] == '交':
        S = Image.new('RGBA', (W * 3, H)); [S.paste(f, (W * i, 0)) for i, f in enumerate(F)]; S.save(存 / ('绳结_她打的.png' if 自己 else '绳结.png')); 自己 or (存 / '绳结.json').write_text(json.dumps({'_说明': '大秤/绳结.py 交 生成，别手改', '图': '绳结.png', '格': [W, H], '心': [CX, CY], '顺序': ['平时', '被从左边顶扁', '弹回来'], '说明': '心 = 绳子中线从这一点穿过去；绳子上沿在它上面 2 行。从右边撞的整张翻。绳结_她打的.png 一样大、一样的心'}, ensure_ascii=False, indent=1)); print('好了')
