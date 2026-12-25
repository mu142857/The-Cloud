"""把沟口出成图并自查。python3 -B 出沟口.py。先跑 远.py、半腰.py、半腰前景.py、远沟口.py、沟口.py、沟口前景.py。
远景四张整条沟共用，这里会重写它们（上半截减过）。"""
from 前景 import *; import 看沟口 as K_, 半腰 as B
O = ROOT / 'art/sand_town/凉沟'; D1, D2 = O / '远景', O / '沟口'; BX, BY, BW, BH = 1000, 0, 1760, 1040
屏们 = [('甲2_西沟口', 1000, 217, (1064, 420)), ('乙2_缺板', 1314, 268, (1500, 470)), ('丙2_干辣椒', 1860, 270, (2100, 472)), ('丁2_东沟口', 2280, 217, (2620, 420)), ('甲3_西台阶', 1000, 440, (1150, 680)), ('丁3_东台阶', 2280, 440, (2600, 680)), ('乙4_葡萄桥', 1427, 633, (1620, 829)), ('甲4_菜台一', 1000, 700, (1300, 930)), ('丙4_桥右', 1940, 625, (2180, 819)), ('丁4_葱家', 2220, 737, (2470, 940))]
def 主程():
    D2.mkdir(parents=True, exist_ok=True); [f.unlink() for f in D2.glob('*.png')]; T = K_.取(); J = []; R = []
    def 出(l, d, f, x0, y0, w, h):
        x, y = x0 - l.x0, y0 - l.y0; a = np.zeros((h, w, 4), np.uint8); s = l.a[max(y, 0):y + h, max(x, 0):x + w]; a[max(-y, 0):max(-y, 0) + s.shape[0], max(-x, 0):max(-x, 0) + s.shape[1]] = s; Image.fromarray(a).save(d / f, optimize=True); J.append(dict(图=f'{d.name}/{f}', 横速=l.v, 竖速=l.vy, 左上=[int(x0), int(y0)], 宽高=[int(w), int(h)])); n = 层(l.n, l.v, l.vy, x0, y0, w, h); n.a = np.array(Image.open(d / f).convert('RGBA')); return n
    F = [出(l, D1, f'{l.n}.png', l.x0, l.y0, l.w, l.h) for l in T['F']]; M = {n: 出(T['R'][n], D2, f'{n}.png', BX, BY, BW, BH) for n in K_.次序}; G = [出(l, D2, f'{l.n}.png', l.x0, BY, l.w, BH) for l in T['前']]
    (D2 / '层.json').write_text(json.dumps(dict(_说明='从后往前。屏幕 x = 图左上x + 图里x - 横速×(镜头x-1000)（横速 1 的层直接减镜头x），屏幕 y = 图左上y + 图里y - 竖速×镜头y。人站在 8b_小东西 和 10_前景远 之间。镜头 x 1000～2280，y 最小 168。', 块=[BX, BY, BW, BH], 从后往前=J), ensure_ascii=False, indent=1))
    N = dict(F=F, R=M, Y=T['Y'], 前=[]); 下 = [l for l in B.读('fg.npz') if l.n.split('_')[-1] not in 段]
    for g, u in zip(G, 下): l = 层(g.n, g.v, g.vy, g.x0, 0, g.w, 1300); l.a[:1040] = g.a; q = u.a[1040 - u.y0:1300 - u.y0]; l.a[1040:1040 + q.shape[0], :q.shape[1]] = q; N['前'].append(l)
    al = all(set(np.unique(l.a[..., 3])) <= {0, 255} for l in F + list(M.values()) + G); hole = 0; Z = []; V = [c for c in 镜头们(0, 1040) if c[1] >= 0]; V += [(cx, 168) for cx in range(1100, 2200, 60)]
    for cx, cy in V:
        a = K_.画(N, cx, cy); hole += ((a == (255, 0, 255)).all(-1)).any(); s = a[::3, ::3]; q = rgb2lab(s); L = lum(s); C = np.hypot(q[..., 1], q[..., 2]); h = np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360; Z.append(((L < 45).mean() * 100, (L > 220).mean() * 100, np.median(L), ((h > 105) & (h < 172) & (C > .02) & (q[..., 0] < .86)).mean() * 100, ((h > 170.5) & (h < 330) & (C > .012)).mean() * 100, cy))
    Z = np.array(Z); print('没有半透明' if al else '!! 有半透明', f'{len(V)} 个镜头 露洞 {hole} 冷过170 最多 {Z[:, 4].max():.2f}%')
    for n, a, b in (('老吊桥', 0, 330), ('台阶', 330, 570), ('葡萄桥和葱家', 570, 840)): z = Z[(Z[:, 5] >= a) & (Z[:, 5] < b)]; print(f'  {n} {len(z)}：暗<45 {np.percentile(z[:, 0], [10, 50, 90]).round()}，亮>220 {np.percentile(z[:, 1], [10, 50, 90]).round()}，中间 {np.percentile(z[:, 2], [10, 50, 90]).round()}，绿 {np.percentile(z[:, 3], [10, 50, 90]).round()}')
    for n, cx, cy, at in 屏们: save(K_.画(N, cx, cy, at), D2 / f'{n}_4倍.png', 4); save(K_.画(N, cx, cy, at), K_.S_ / f'{n}.png', 1)
    o = [np.concatenate([K_.画(N, x, y) for x in (1000, 1427, 1853, 2280)], 1) for y in (168, 430, 633, 813)]; save(np.concatenate(o, 0), D2 / '整块_1倍.png', 1)
    bad = 查(T['前'], 0, 1040) + 查飘(T['前'], 0, 1040) + hole + (not al) + (Z[:, 4].max() > .5); print('PASS' if not bad else 'FAIL')
主程()
