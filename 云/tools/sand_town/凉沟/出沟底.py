"""把沟底和泉眼出成图并自查。python3 -B 出沟底.py。先跑 远.py、半腰.py、沟底.py、沟底前景.py。"""
from 前景 import *; from 水 import *
O = ROOT / 'art/sand_town/凉沟'; D3 = O / '沟底'; X0, Y1, W1, H1 = 1000, 2080, 1760, 360                 # 往下的石头缝和空洞是下一块的
def 主程():
    D3.mkdir(parents=True, exist_ok=True); [f.unlink() for f in D3.glob('*.png')]; [f.unlink() for f in D3.glob('*.gif')]
    F, L, G = 远.取(), B.读('di.npz'), B.读('fg.npz'); 组, 光 = 全(L, F); T = []; 开, 关 = 排好(F, L, 组, 光, G), 排好(F, L, 组, 光, G, 7)
    def 出(l, x0, y0, w, h, 说=''):
        fs = getattr(l, 'fs', None) or [l.a]; x, y = x0 - l.x0, y0 - l.y0; 名 = []; t = dict(名=l.n, 横速=l.v, 竖速=l.vy, 左上=[int(x0), int(y0)], 宽高=[int(w), int(h)])
        for i, a in enumerate(fs): c = np.zeros((h, w, 4), np.uint8); s = a[max(y, 0):y + h, max(x, 0):x + w]; c[max(-y, 0):max(-y, 0) + s.shape[0], max(-x, 0):max(-x, 0) + s.shape[1]] = s; n = l.n + (f'_{i}' if len(fs) > 1 else '') + '.png'; Image.fromarray(c).save(D3 / n, optimize=True); 名.append(n)
        t['图'] = 名 if len(fs) > 1 else 名[0]; len(fs) > 1 and t.update(毫秒=100)
        if getattr(l, '罩', None): t['镜头x'] = [1000, 1480]; t['罩'] = '水罩_满.png' if l.n.endswith('_满') else '水罩.png'
        if 说: t['说明'] = 说
        T.append(t)
    for l in 开:
        if isinstance(l, str): T.append(dict(名='人', 说明='人站这儿')); continue
        if l in F: T.append(dict(名=l.n, 图=f'../远景/{l.n}.png', 横速=l.v, 竖速=l.vy, 左上=[int(l.x0), int(l.y0)], 宽高=[int(l.w), int(l.h)])); continue
        if l.n in ('4b_湿沿', '5_崖身', '6_后排', '7_前排', '7b_叶', '6b_气和水', '8_脚下', '8b_小东西', '8c_近岸'):
            if l.a[Y1 - l.y0:Y1 - l.y0 + H1, X0 - l.x0:X0 - l.x0 + W1, 3].any(): 出(l, X0, Y1, W1, H1, '石沿下半截七行。闸关着时淹在水里，水一落就露出来，顶上一道湿印子' if l.n == '4b_湿沿' else '')
        elif l.v > 1: 出(l, l.x0, Y1, l.w, H1)
        else: 出(l, l.x0, l.y0, l.w, l.h, {'浮盆': '停在泉眼的样子。能坐的那只跟它一样大：水线在图里第 22 行', '泉水': '闸开了放这组'}.get(l.n, ''))
    XX, YY = np.meshgrid(np.arange(560) + 940, np.arange(80) + 2226)
    for n, 高 in (('水罩', 0), ('水罩_满', 7)): z = 水面处(XX, YY, 高); im = np.zeros((80, 560, 4), np.uint8); im[z] = (255, 255, 255, 255); Image.fromarray(im).save(D3 / f'{n}.png')
    T2, T = T, []
    for l in 关:
        if not isinstance(l, str) and l.n.endswith('_满'): 出(l, l.x0, l.y0, l.w, l.h)
    关着 = dict(说明='闸关着：水高 7。远处四张倒影、碎光、浮盆用同一套图，整张往上 7（左上 y 减 7）；倒影5、水面、泉水换成下面三组；罩换成 水罩_满。', 换成=T, 开闸='摇起来的头 0.9 秒：关着的这一整组（连罩）往下滑 7 像素，湿沿自己露出来；滑到底换成开着的那组。水几乎不动，这几组帧放慢到 200 毫秒一帧。'); T = T2
    [Image.fromarray(g).save(D3 / f'水圈_{i}.png') for i, g in enumerate(圈图())]
    水珠 = dict(说明='每一滴：从 起 落到 落，0.48 秒，越落越快，是一条 1 像素宽、2～7 像素长的亮线，颜色 f7efc9 上下；落到就在 落 那儿放一遍 水圈（圈心是图里的 26,7），画在 水面 后面，也让 罩 罩住', 圈毫秒=90, 滴=[dict(x=x, 起=y, 落=落点(x, i), 隔几秒=per, 头一滴=round(ph * per, 2)) for i, (x, y, per, ph) in enumerate(滴)])
    人影 = dict(说明='人的倒影：人的图上下翻，竖着压到 0.8，贴着水线往下画。第 k 行（k 从水面图的顶 2234 算）左右挪 错位[帧][k] 像素，亮度 × (0.76 - 0.20k/72)，彩度 × 0.56 再往绿里偏一点（OKLab 的 a -0.016、b +0.010），比岸上的章鱼暗一档。让 罩 罩住，次序在 水面 后面、水圈 前面。闸关着时整个往上 7', 水线=[[1000, 2242], [1150, 2240], [1320, 2246], [1474, 2250]], 错位=[错位(f).tolist() for f in range(NF)])
    (D3 / '层.json').write_text(json.dumps(dict(_说明='从后往前。屏幕 x = 左上x + 图里x - 横速×(镜头x-1000)（横速 1 的直接减镜头x），屏幕 y = 左上y + 图里y - 竖速×镜头y。写了 镜头x 的只在镜头走到那一段才放；写了 罩 的让那张图罩住（罩在沟坐标 940,2226，横速 1；Godot 里罩做父节点，clip_children 选只剪不画），不然会从路上头和右边的路后头露出来。', 块=[X0, Y1, W1, H1], 从后往前=T, 闸关着=关着, 水珠=水珠, 人的倒影=人影), ensure_ascii=False, indent=1))
    al = all(set(np.unique(np.array(Image.open(f).convert('RGBA'))[..., 3])) <= {0, 255} for f in D3.glob('*.png')); print('没有半透明' if al else '!! 有半透明'); V = [c for c in 镜头们(1790, 2300) if 1790 <= c[1] <= Y1 + H1 - 270]; hole = 0; N_ = []; 只画 = [l for l in 开 if not isinstance(l, str)]
    for l in 只画: hasattr(l, 'fs') and setattr(l, 'a', l.fs[0])
    关画 = [l for l in 关 if not isinstance(l, str)]; [hasattr(l, 'fs') and setattr(l, 'a', l.fs[0]) for l in 关画]; 漏 = 0
    for cx, cy in V[::3]: 漏 += bool(拼(关画, cx, cy, True)[1].any())
    XX, YY = np.meshgrid(np.arange(560) + 940, np.arange(80) + 2226)                          # 水面的形状里，每一处都得有不透明的水
    for z, 组_ in ((水面处(XX, YY), 组[0]), (水面处(XX, YY, 7), 组[7])): y0 = int(组_[4].y0); a = 组_[4].fs[0][..., 3] > 0; 漏 += int((z.any(1).nonzero()[0].max() + 2226) >= y0 + a.shape[0])
    print('闸关着露洞', 漏)
    for cx, cy in V: a, h = 拼(只画, cx, cy, True); hole += bool(h.any()); q = rgb2lab(a[::3, ::3]); Lm = lum(a[::3, ::3]); C = np.hypot(q[..., 1], q[..., 2]); hh = np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360; N_.append(((Lm < 45).mean() * 100, (Lm > 220).mean() * 100, np.median(Lm), ((hh > 105) & (hh < 172) & (C > .02) & (q[..., 0] < .86)).mean() * 100, ((hh > 170.5) & (hh < 330) & (C > .012)).mean() * 100, cx, cy))
    N_ = np.array(N_); print(f'{len(V)} 个走得到的镜头：露洞 {hole}，冷过 170 的最多 {N_[:, 4].max():.2f}%')
    for n, k in (('泉眼', (N_[:, 6] > 2020) & (N_[:, 5] < 1230)), ('石柱和沟底', (N_[:, 6] > 2020) & (N_[:, 5] >= 1230) & (N_[:, 5] < 1700)), ('根台到旧船', (N_[:, 6] > 2020) & (N_[:, 5] >= 1700)), ('上下的梯子和石级', N_[:, 6] <= 2020)):
        z = N_[k]; print(f'  {n} {len(z)} 个：暗<45 {np.percentile(z[:, 0], [10, 50, 90]).round()}，亮>220 {np.percentile(z[:, 1], [10, 50, 90]).round()}，中间 {np.percentile(z[:, 2], [10, 50, 90]).round()}，绿 {np.percentile(z[:, 3], [10, 50, 90]).round()}')
    bad = 漏 + hole + (not al) + 查(G, 1040, 2330) + 查飘(G, 1040, 2290)
    save(np.concatenate([np.concatenate([帧(开, cx, cy, 0, None, .9) for cx in (1000, 1427, 1853, 2210)], 1) for cy in (1810, 2045)], 0), D3 / '整块_1倍.png')
    for n, cx, cy, at in (('甲9_泉眼', 1012, 2028, (1262, 2234)), ('丙9_沟底', 1500, 2044, (1740, 2248)), ('丁9_旧船', 1840, 2052, (2060, 2254))): save(帧(开, cx, cy, 3, at, .9), D3 / f'{n}_4倍.png', 4)
    save(帧(关, 1012, 2028, 3, (1262, 2234), .9), D3 / '甲9_泉眼_闸关着_4倍.png', 4); print('PASS' if not bad else 'FAIL')
    for 名, Z in (('泉眼_动图', 关), ('泉眼_闸开了_动图', 开)):                                  # 玩家头一回来看到的是水满的，所以主要看这张
        g = [帧(Z, 1012, 2028, f, (1262, 2234), f * .12) for f in range(64)]; pal = Image.fromarray(np.concatenate(g[::16], 0)).quantize(200, dither=0); g = [Image.fromarray(a).quantize(palette=pal, dither=0).resize((960, 540), 0) for a in g]; g[0].save(D3 / f'{名}.gif', save_all=True, append_images=g[1:], duration=120, loop=0, optimize=False, disposal=1); print(名, (D3 / f'{名}.gif').stat().st_size // 1024, 'KB')
主程()
