"""把半腰出成图并自查。python3 -B 出半腰.py。先跑 远.py、半腰.py、沟底.py、瀑布.py、沟底前景.py（沟底和码头有几样东西的上头伸进半腰，所以用 瀑布.py 画完以后的那几张层 pu.npz；用 di.npz 的话 y 2080 会断一刀）。"""
from 前景 import *; import 半腰 as B, 远沟口, 半腰前景 as G
O = ROOT / 'art/sand_town/凉沟'; D1, D2 = O / '远景', O / '半腰'; BX, BY, BW, BH = B.BX, B.BY, B.BW, B.BH
def 主程():
    for d in (D1, D2): d.mkdir(parents=True, exist_ok=True); [f.unlink() for f in d.glob('*.png')]
    Y, M, F = 远沟口.取2(), [l for l in B.读('di.npz') if l.n == '4b_湿沿'] + [l for l in B.读('pu.npz') if l.n not in ('8c_近岸', '6c_满筐', '6d_秤砣绳')], [l for l in B.读('fg.npz') if l.n.split('_')[-1] not in 段]; T = []
    def 出(l, d, f, x0, y0, w, h): x, y = x0 - l.x0, y0 - l.y0; a = np.zeros((h, w, 4), np.uint8); s = l.a[max(y, 0):y + h, max(x, 0):x + w]; a[max(-y, 0):max(-y, 0) + s.shape[0], max(-x, 0):max(-x, 0) + s.shape[1]] = s; Image.fromarray(a).save(d / f, optimize=True); T.append(dict(图=f'{d.name}/{f}', 横速=l.v, 竖速=l.vy, 左上=[int(x0), int(y0)], 宽高=[int(w), int(h)]))
    for l in Y: 出(l, D1, f'{l.n}.png', l.x0, l.y0, l.w, l.h)
    for l in M: 出(l, D2, f'{l.n}.png', BX, BY, BW, BH)
    fx = B.飞絮(); 出(fx, D2, f'{fx.n}.png', 0, BY - 110, fx.w, BH + 0)
    for l in F: 出(l, D2, f'{l.n}.png', l.x0, BY, l.w, BH)
    (D2 / '层.json').write_text(json.dumps(dict(_说明='从后往前。屏幕 x = 图左上x + 图里x - 横速×(镜头x-1000)（横速 1 的层直接减镜头x），屏幕 y = 图左上y + 图里y - 竖速×镜头y。人站在 8b_小东西 和 11_飞絮 之间。8b 以后是单张的东西，会动的是 6b。', 块=[BX, BY, BW, BH], 从后往前=T), ensure_ascii=False, indent=1))
    R = []
    for t in T: a = np.array(Image.open(O / t['图']).convert('RGBA')); l = 层(t['图'], t['横速'], t['竖速'], *t['左上'], *t['宽高']); l.a = a; R.append(l)
    al = all(set(np.unique(l.a[..., 3])) <= {0, 255} for l in R); print('没有半透明' if al else '!! 有半透明'); V = [c for c in 镜头们(BY, BY + BH) if BY <= c[1] <= BY + BH - 270]; full = Y + M + [fx] + F; hole = diff = 0; N_ = []
    for i, (cx, cy) in enumerate(V):
        a, h = 拼(R, cx, cy, True); hole += h.any(); q = rgb2lab(a[::3, ::3]); L = lum(a[::3, ::3]); C = np.hypot(q[..., 1], q[..., 2]); hh = np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360; N_.append(((L < 45).mean() * 100, (L > 220).mean() * 100, np.median(L), ((hh > 105) & (hh < 172) & (C > .02) & (q[..., 0] < .86)).mean() * 100, ((hh > 170.5) & (hh < 330) & (C > .012)).mean() * 100, cy))
        if i % 9 == 0: diff += (拼(full, cx, cy) != a).any()
    N_ = np.array(N_); print(f'{len(V)} 个走得到的镜头：露洞 {hole}，拼回去不一样 {diff}，冷过 170 的最多 {N_[:, 4].max():.2f}%'); bad = hole + diff + (not al)
    for n, a, b in (('菜和人家', 0, 1165), ('睡觉的地方', 1165, 1720), ('往沟底', 1720, 3000)):
        z = N_[(N_[:, 5] >= a) & (N_[:, 5] < b)]
        if len(z): print(f'  {n} {len(z)} 个：暗<45 {np.percentile(z[:, 0], [10, 50, 90]).round()}，亮>220 {np.percentile(z[:, 1], [10, 50, 90]).round()}，中间 {np.percentile(z[:, 2], [10, 50, 90]).round()}，绿 {np.percentile(z[:, 3], [10, 50, 90]).round()}')
    bad += 查(F) + 查飘(F); A = 表(R, (1000, 1427, 1853, 2210), (1040, 1297, 1557, 1807)); save(A, D2 / '整块_1倍.png')
    for n, cx, cy, at in (('丙5_茶棚', 1560, 1047, (1800, 1250)), ('丙7_洗衣台', 1850, 1587, (2090, 1790)), ('甲7_姥姥家', 1300, 1557, (1540, 1760)), ('丁5_姐妹家', 2160, 1040, (2400, 1180))): save(B.章鱼(拼(R, cx, cy), cx, cy, at), D2 / f'{n}_4倍.png', 4)
    print('PASS' if not bad else 'FAIL')
主程()
