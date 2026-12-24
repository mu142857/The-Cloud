"""碎瓦坡标杆：出成品、检查、动图、对比。标杆出.py 成品 | 检查 | 动图 | 对比"""
from 标杆看 import *
PV = BG / '_preview'; R0 = RECT['sand_yaopo']; Z_ = dict(后二='背景/ 的「近坡」之后', 后一='后二之后，崖（cliff）之前', 最前='章鱼和脚边之前，最上面')
def fade_(n): return dict(只在=f'镜头 y 小于 {FADE[n][1]}', 淡=dict(淡出从=FADE[n][0], 淡出到=FADE[n][1]), 为什么='大缸的平底在 y 519，镜头 y 250 起会露出来；走到下面的洞里草也悬着') if n in FADE else {}
FADE_HOW = '镜头 y = 屏幕上沿的本地坐标（块内坐标另减块左上角）。t 从 0 到 1，不透明度 = t*t*(3-2*t)，跟着镜头位置走，不跟时间走'
def final():
    m = Image.open(TOWN / 'sand_yaopo' / 'main.png').convert('RGBA'); b = np.array(m)      # 画死在底图上的草拿掉，换成能碰的
    for xa, xb in ((2506, 2594), (3062, 3100)):
        for x in range(xa, xb): g = int(surf(np.array(x + .5))); b[g - 22 - R0[1]:g - R0[1], x - R0[0]] = 0
    m = Image.fromarray(b); a, x0, y0 = layer('坡'); T.put(m, a, x0 - R0[0], y0 - R0[1]); m.save(BG / 'main.png'); L = []
    R1 = RECT['sand_tukeng']; k = Image.open(TOWN / 'sand_tukeng' / 'main.png').convert('RGBA'); T.put(k, a, x0 - R1[0], y0 - R1[1]); k.save(BG / 'main_土坑.png')      # 坑西边那道台阶落在土坑这一块里
    for n, v in SPEED.items():
        a, x0, y0 = layer(n); a.save(BG / f'{n}.png'); L.append(dict(文件=f'{n}.png', 宽高=list(a.size), speed=[v, 1], at=[round(x0 - R0[0] + (R0[0] - CAM0) * (1 - v)), y0 - R0[1]], 次序=Z_[n], **fade_(n)))
    (BG / '层.json').write_text(json.dumps(dict(说明='at 是 sand_yaopo 这一块里 stream.gd 的 spec.at（块左上角 + at，再按 speed 挪）；这几层比块宽，走到土坑那边还看得见，块卸掉时不能跟着没', 淡的算法=FADE_HOW, 层=L), ensure_ascii=False, indent=1)); print(json.dumps(L, ensure_ascii=False))
def check():
    bad = []; pics = [BG / f for f in ('main.png', 'main_土坑.png', 'feet.png', *(f'{n}.png' for n in SPEED))] + sorted((BG / '件').glob('*.png'))
    for f in pics:
        al = np.array(Image.open(f).convert('RGBA'))[..., 3]
        if ((al > 0) & (al < 255)).any(): bad.append(f'{f.name} 有半透明')
    if Image.open(BG / 'main.png').size != (R0[2], R0[3]) or Image.open(BG / 'feet.png').size != (R0[2], R0[3]): bad.append('main / feet 大小不对')
    J = json.loads((BG / '件.json').read_text())['件']; LS = {n: layer(n) for n in (*SPEED, '脚边')}; IT = items(); st = NEW()
    for d in J:
        im = Image.open(BG / '件' / f"{d['名']}.png")
        if im.size != (d['宽'] * d['格'], d['高']): bad.append(d['名'] + ' 宽高不对')
        if d['种类'] == '草' and d['格'] == 5: q = np.array(im).reshape(d['高'], 5, d['宽'], 4)[-2:]; 0 if (q == q[:, 2:3]).all() else bad.append(d['名'] + ' 根在动')
    old, new = (np.array(q)[..., 3] > 0 for q in (T.town((), True), st)); a, b = (2520 + T.X0, 3240 + T.X0); fo, fn = (np.where(q[:, a:b].any(0), q[:, a:b].argmax(0), 9999) for q in (old, new)); dd = np.abs(fo - fn); print('脚下第一行和镇里原图差 >3 的列：', int((dd > 3).sum()), (np.where(dd > 3)[0] + 2520).tolist()[:60])
    worst = (0, 0)                                       # 章鱼被挡住多少：一路走过去每 6 像素量一次
    for px in range(2460, 3190, 6):
        cx, cy = cam(px); o = Image.new('RGBA', (480, 270)); T.PI.person(o, 'octo', px - cx, gy(px) - cy, pose(px), False, False); f = Image.new('RGBA', (480, 270)); [put_(f, a, x - cx, y - cy) for a, x, y, z in IT if z == '前']; [put_layer(f, LS[n], n, cx, cy) for n in ('脚边', '最前')]; o, f = (np.array(i)[..., 3] > 0 for i in (o, f)); worst = max(worst, (float((o & f).sum() / o.sum()), px))
    print('章鱼最多被挡住 %.0f%%（本地 x %d）' % (worst[0] * 100, worst[1])); 0 if worst[0] < .2 else bad.append('章鱼被挡太多')
    ends = {}                                            # 慢层的图边露没露出来：图边涂上记号色，走一遍看见没有
    for n in SPEED:
        a, x0, y0 = LS[n]; a = np.array(a); e = np.zeros(a.shape[:2], bool); e[0] = e[-1] = e[:, 0] = e[:, -1] = True; a[e & (a[..., 3] > 0)] = (255, 0, 255, 255); LS[n] = (Image.fromarray(a), x0, y0)
    for px in range(1500, 3860, 8):      # 再往东镜头右边超过 4140，拼图的长条到头了，不算
        s = np.array(shot(st, px, LS, (), False))[..., :3]; k = int((s == (255, 0, 255)).all(-1).sum())
        if k: ends[px] = k
    print('露出图边的地方：', ends or '没有'); 0 if not ends else bad.append('慢层露边'); print('过' if not bad else bad)
def gif():
    st = NEW(); LS = {n: layer(n) for n in (*SPEED, '脚边')}; F = []; P = list(range(2470, 3180, 4))
    for i, px in enumerate(P): F.append(shot(st, px, LS, items(i / 2), True, i // 2).convert('RGB').resize((960, 540), 0))
    pal = Image.new('RGB', (960, 540 * 6)); [pal.paste(F[int(k)], (0, 540 * i)) for i, k in enumerate(np.linspace(0, len(F) - 1, 6))]; pal = pal.quantize(255, dither=0); Q = [f.quantize(palette=pal, dither=0) for f in F]; Q[0].save(PV / '平移.gif', save_all=True, append_images=Q[1:], duration=50, loop=0, optimize=False); print((PV / '平移.gif').stat().st_size >> 20, 'MB', len(Q), '格'); [F[k].save(f'/private/tmp/claude-501/s/078176767025/scratchpad/g{i}.png') for i, k in enumerate((40, 100))]
def pair():
    from PIL import ImageFont, ImageDraw
    ft = ImageFont.truetype('/System/Library/Fonts/PingFang.ttc', 30) if Path('/System/Library/Fonts/PingFang.ttc').exists() else ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 30); im = Image.new('RGB', (1940, 60 + 550 * 6), (24, 22, 22)); d = ImageDraw.Draw(im); d.text((20, 12), '改之前', font=ft, fill=(230, 220, 210)); d.text((1000, 12), '改之后', font=ft, fill=(230, 220, 210))
    for i in range(6): [im.paste(Image.open(PV / k / f'{i + 1}.png').resize((960, 540), 0), (980 * j, 60 + 550 * i)) for j, k in enumerate(('改之前', '成品'))]
    im.save(PV / '前后对比.png')
    [Image.fromarray(np.concatenate([np.array(Image.open(PV / k / f'{i}.png').resize((960, 540), 0)) for k in ('改之前', '成品')], 1)).save(PV / f'对比_{i}.png') for i in (4,)]
if __name__ == '__main__': [dict(成品=final, 检查=check, 动图=gif, 对比=pair)[k]() for k in sys.argv[1:]]
