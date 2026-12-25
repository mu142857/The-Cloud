"""把 x 0～1000 的水道和绞盘出成图并自查。python3 -B 出水道.py。先跑 水道.py（它要 瀑布.py、瀑布前景.py 的中间文件）。不动沟底那个文件夹。"""
from 看水道 import *
O = ROOT / 'art/sand_town/凉沟/水道'
def 主程():
    O.mkdir(parents=True, exist_ok=True); [f.unlink() for f in list(O.glob('*.png')) + list(O.glob('*.gif'))]
    T = 取(); R, D = T['R'], T['D']; J = []; bad = 0
    def 出(名, fs, x, y, v=1., 毫秒=100, **k):
        fs = list(fs); a = np.stack(fs)[..., 3].any(0); yy, xx = np.nonzero(a); y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1; 图 = []
        for i, f in enumerate(fs): n = f'水道_{名}' + (f'_{i}' if len(fs) > 1 else '') + '.png'; Image.fromarray(f[y0:y1, x0:x1]).save(O / n, optimize=True); 图.append(n)
        t = dict(名=名, 横速=v, 竖速=1, 左上=[int(x + x0), int(y + y0)], 宽高=[int(x1 - x0), int(y1 - y0)], 图=图 if len(图) > 1 else 图[0]); len(图) > 1 and t.update(毫秒=毫秒); t.update(k); return t
    J += [出('5_崖身', [R['5_崖身'].a], AX, AY), 出('波光', D['波'], *D['波位']), 出('7b_叶', [R['7b_叶'].a], AX, AY), 出('8_脚下', [R['8_脚下'].a], AX, AY), 出('8b_小东西', [R['8b_小东西'].a], AX, AY), 出('9_绞盘架', [R['9_绞盘架'].a], AX, AY)]
    J.append(出('绞盘轮', D['轮'], 盘[0] - 32, 盘[1] - 32, 说明='平时停在第 0 张。开闸时从 0 往后放，8 张转 45 度，放完接着从 0 放；关回去倒着放'))
    J.append(出('水面', D['开'], 0, W0, 说明='闸开了、水落定以后放这组')); 关_ = 出('水面_满', D['关'], 0, W0 - 7, 说明='闸关着放这组')
    叶_ = [出(f'漂叶{k + 1}', D['叶'][k], 0, 0, 毫秒=400) for k in range(3)] + [出(f'漂叶{k + 1}_暗', D['叶暗'][k], 0, 0, 毫秒=400) for k in range(3)]
    for t in 叶_: t['中心在图里'] = [14 - t['左上'][0], 8 - t['左上'][1]]; del t['左上']; del t['横速']; del t['竖速']
    J += [dict(名='漂叶', 说明='画在这儿，见下面 漂叶'), dict(名='人', 说明='人站这儿；倒影画在 水面 后面、漂叶 前面'), 出('8c_近岸', [R['8c_近岸'].a], AX, AY)] + [出(l.n.replace('_水道', ''), [l.a], l.x0, l.y0, l.v) for l in T['前']]
    (O / '水道_层.json').write_text(json.dumps(dict(
        _说明='从后往前。坐标是沟坐标，左上角是图的左上角。横速 1 的直接减镜头；前景：屏幕 x = 左上x + 图里x - 横速×(镜头x-1000)，屏幕 y = 左上y + 图里y - 镜头y。暗渠坐标 = (4800+x, y-1485)。右边 x 1000 起接 沟底/层.json；水面右头一行一行化进沟底的 水面，所以沟底的倒影1～5、碎光、水面、波光要从镜头 x 520 就开始放（原来写 1000），并且画在 水道_5_崖身 前面（后面）。',
        从后往前=J, 闸关着=dict(换成=[关_]),
        开闸=dict(一拍毫秒=100, 每拍水面一共落了=list(落), 说明='第 0 拍起把 水面_满 整张往下挪这么多格（漂叶、木盆、人的倒影一起挪），第 9 拍落满 7 格，换成 水面。数照 sand-land 的 沟落_00～08，它那 9 张只在人还在闸左边、露着 东头_接长 的时候放；人钻过闸、换成这一套以后不放，放了会盖掉绞盘和灯的倒影，右头断在 x 260。两边每一拍的水面一样高。沟底那组照同一张表滑。绞盘轮在第 0～9 拍转，一拍一张，然后停。'),
        闸板=dict(次序='水道_5_崖身 后面、水道_7b_叶 前面', 说明='sand-land 的 水闸/闸板.png，左上角 (20, 2049)，往上提多少照它的 位置.json'),
        漂叶=dict(图=叶_, 群=[dict(种=k + 1, 往右=dx, 水线下=dy) for k, dx, dy in 群], 隔几格一组=隔, 四组=[dict(出发=a, 片=[dict(种=k + 1, 往右=dx, 水线下=dy) for k, dx, dy in b]) for a, b in 群们], 每秒往左=速, 从=985, 到=30, 说明='一组三片，一直往左漂；每片再加 3×sin(0.7×秒+2×种+组) 格的左右晃。x 340 往左换 暗 的那套，不跟绞盘抢。'),
        水线=[[int(x), int(水二(x))] for x in (0, 140, 150, 262, 300, 560, 800, 1000)], 绞盘轴心=list(盘), 灯芯=[灯位[0] - 2, 灯位[1] - 2]), ensure_ascii=False, indent=1))
    al = all(set(np.unique(np.array(Image.open(f).convert('RGBA'))[..., 3])) <= {0, 255} for f in O.glob('*.png')); print('没有半透明' if al else '!! 有半透明'); bad += not al
    # 露洞：不透明的几张并起来，镜头里每一处都得有东西。x 1000 右边交给沟底，这里只看水道
    for 名, a, 降 in (('开着', D['开'][0], 0), ('关着', D['关'][0], -7)) + tuple((f'落 {d} 格', D['关'][0], d - 7) for d in sorted(set(落))):
        m = np.zeros((AH, AW), bool)
        for l in R.values(): m |= l.a[..., 3] > 0
        y = W0 + 降 - AY; m[y:y + H0] |= a[..., 3] > 0; z = ~m[2025 - AY:2312 - AY, :940]; print(名, '露洞', int(z.sum())) if z.any() else None; bad += bool(z.any())
    挡 = [(l.n, int((l.a[2178 - AY:2247 - AY, :, 3] > 0).sum())) for l in T['前']]; print('前景压到人走的那一条', 挡); bad += any(n for _, n in 挡)
    冷 = 0; N_ = []
    for cx in range(0, 1000, 40):
        for 高 in (0, 7):
            im = 画(T, cx, 2030, .5, None, 高); q = rgb2lab(im); h = np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360; C = np.hypot(q[..., 1], q[..., 2]); w = im.astype(float) @ [.299, .587, .114]; N_.append((cx, 高, (w < 45).mean() * 100, np.median(w), ((h > 170.5) & (h < 330) & (C > .012)).mean() * 100, (im.sum(-1) == 0).sum()))
    N_ = np.array(N_); z = N_[:, 0] <= 520; print(f'{len(N_)} 个镜头：暗<45 最多 {N_[:, 2].max():.0f}%（看不见洞口的屏上限 75），中间值最低 {N_[:, 3].min():.0f}（下限 28），冷过 170 最多 {N_[:, 4].max():.2f}%，纯黑像素最多 {int(N_[:, 5].max())}'); bad += bool(N_[z, 2].max() > 75 or N_[z, 3].min() < 28 or N_[:, 5].max() > 0)
    for n, cx, cy, at, 高 in (('一_绞盘_闸关着', 0, 2033, (190, 2235), 7), ('一_绞盘_闸开了', 0, 2033, (190, 2235), 0), ('二_漂叶', 250, 2031, (490, 2237), 7), ('三_木尺', 560, 2029, (800, 2232), 0)): save(画(T, cx, cy, 1., at, 高), O / f'水道{n}_4倍.png', 4)
    save(np.concatenate([画(T, cx, 2031, 1.) for cx in (0, 480)], 1), O / '水道_整段_1倍.png')
    g = []
    for k in range(50):                                                                   # 关着 1 秒，开闸，再看 3 秒
        b = k - 10; d = 0 if b < 0 else 落[min(b, 9)]; g.append(画(T, 0, 2033, k * .1, (190, 2235), 0 if b >= 9 else 7, 0 if b >= 9 else d, np.clip(b, 0, 9), 提起=0 if b < 0 else 提[min(b, 24)]))
    pal = Image.fromarray(np.concatenate(g[::12], 0)).quantize(256, method=Image.Quantize.MAXCOVERAGE, kmeans=3, dither=0); g = [Image.fromarray(a).quantize(palette=pal, dither=0).resize((960, 540), 0) for a in g]; g[0].save(O / '水道_开闸_动图.gif', save_all=True, append_images=g[1:], duration=100, loop=0, optimize=False, disposal=1); print('开闸动图', (O / '水道_开闸_动图.gif').stat().st_size // 1024, 'KB'); print('PASS' if not bad else 'FAIL')
if __name__ == '__main__': 主程()
