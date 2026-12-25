"""凉沟两屏样张：重出一遍并自查。python3 云/tools/sand_town/凉沟/出.py"""
from 叶 import *; import json, 甲八, 丁九
O = ROOT / 'art/sand_town/凉沟/样张'; F = {'镇上': ROOT / 'art/sand_town/把关/最新/20_晒场.png'}; A = {}; bad = 0
for n, M, at in (('甲8', 甲八, (970, 1697)), ('丁9', 丁九, (2280, 2059))):
    L = M.screen(); a = flat_(L); A[n] = a; save(a, O / f'{n}_1倍.png'); save(a, O / f'{n}_4倍.png', 4); T = []; d = O / f'{n}_层'; d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('*.png'): f.unlink()
    for i, l in enumerate(L): Image.fromarray(l.a).save(d / f'{i:02d}_{l.n}.png'); T.append(dict(图=f'{i:02d}_{l.n}.png', 横速=l.v, 竖速=l.vy, 加法=l.add))
    (d / '层.json').write_text(json.dumps(dict(镜头左上=at, 每张宽高=[CW, CH], 屏幕左上在图里=[MX, MY], 从后往前=T), ensure_ascii=False, indent=1))
    class Z: pass
    R = []
    for t in T: z = Z(); z.a = np.array(Image.open(d / t['图']).convert('RGBA')); z.v, z.vy, z.add = t['横速'], t['竖速'], t['加法']; R.append(z)
    same = (flat_(R) == a).all(); al = all(set(np.unique(z.a[..., 3])) <= {0, 255} for z in R); hole = [(dx, dy) for dx in (-48, 0, 48) for dy in (-28, 0, 28) if not (np.any([np.roll(z.a, 0)[int(round(MY + dy * z.vy)):][:270, int(round(MX + dx * z.v)):][:, :480, 3] > 0 for z in R], axis=0)).all()]
    nums(n, a); print('  层拼回去一样' if same else '  !! 拼回去不一样', '没有半透明' if al else '!! 有半透明', '镜头挪 48/28 不露洞' if not hole else f'!! 露洞 {hole}'); bad += not same or not al or bool(hole)
A['镇上'] = np.array(Image.open(F['镇上']).convert('RGB').resize((480, 270), 0)); nums('镇上', A['镇上'])
o = np.zeros((270, 480 * 3 + 16, 3), np.uint8) + np.array(lch(.24, .035, 24), np.uint8)
for i, n in enumerate(('镇上', '甲8', '丁9')): o[:, i * 488:i * 488 + 480] = A[n]
save(o, O / '并排_镇上_甲8_丁9.png'); save(o, O / '并排_镇上_甲8_丁9_2倍.png', 2); print('PASS' if not bad else 'FAIL')
