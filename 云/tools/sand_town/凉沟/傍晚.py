"""凉沟的傍晚。绝大部分靠乘色：一层一个颜色，按镜头高低慢慢变；整张换的只有崖缝那张天，另加几小块点亮的灯和窗。
python3 -B 傍晚.py                      出图和数到 art/sand_town/凉沟/傍晚/
python3 -B 傍晚.py 屋里                 只重出三家屋里（平时用这句；上头那句会冲掉后来盖在亮缝和天上的东西）
python3 -B 傍晚.py 看 出图.png x y [lianggou_look.py 的参数…] [--工程 cloud_steam在哪]      看傍晚的一屏，x y 是镜头左上角，沟坐标"""
import sys, types; from pathlib import Path; from 件 import *
O = ROOT / 'art/sand_town/凉沟/傍晚'
# 镜头左上角的 y（沟坐标） → 每一层乘什么。没写到的高度照上下两行匀着来
层名 = ('近', '前', '远', '近崖', '外', '缝影')      # 缝影 = 水里映着的亮缝（倒影1）；倒影2、3 跟「远」，倒影4 跟「近崖」； 近 = 崖、台子、房子、小东西、人、水；前 = 快的前景；远 = 2_远崖 3_中崖；近崖 = 4_近崖；外 = 码头外头的集市
表 = {250: ((.84, .69, .58), (.70, .58, .44), (.79, .65, .53), (.84, .67, .53), (.98, .74, .56), (.88, .68, .47)),
      700: ((.82, .67, .56), (.72, .58, .42), (.76, .64, .52), (.81, .66, .52), (.98, .74, .56), (.88, .68, .47)),
      1250: ((.79, .65, .55), (.74, .59, .40), (.76, .64, .52), (.78, .65, .49), (.98, .74, .56), (.88, .68, .47)),
      1750: ((.78, .64, .55), (.76, .60, .38), (.77, .65, .52), (.78, .65, .47), (.98, .74, .56), (.88, .68, .47)),
      2030: ((.79, .65, .55), (.78, .61, .38), (.84, .69, .53), (.80, .66, .46), (.98, .74, .56), (.88, .68, .47)),
      2600: ((.74, .60, .53), (.74, .58, .38), (.80, .65, .51), (.76, .62, .45), (.94, .70, .54), (.84, .64, .44))}
地底 = (.93, .85, .77)      # 地底下天黑不黑差不多，「近」「前」慢慢换成这个。两块地方，取大的那个：
夹 = lambda v: float(np.clip(v, 0, 1))
def 地底几成(cx, cy): return max(夹((880 - cx) / 400) * (cy > 1400), 夹((1400 - cx) / 340) * 夹((cy - 2060) / 140))      # 黑道和水道（镜头 x 880 → 480）；泉眼底下的石头缝和空洞（x 1400 → 1060，y 2060 → 2200）
def 乘(cy, 类, cx=2000): i = 层名.index(类); ys = sorted(表); v = np.array([np.interp(cy, ys, [表[y][i][c] for y in ys]) for c in range(3)]); k = 地底几成(cx, cy) * (类 in ('近', '前')); return v * (1 - k) + np.array(地底) * k
def 缝晚():
    """太阳落低 46 行，光重新灌一遍。亮的地方橘金，背着光的崖留着绿、沉下去；越往下越暗。"""
    import 远, 远沟口, 灌光
    旧 = 灌光.日; 灌光.日 = (旧[0] + 6, 旧[1] + 46)
    try: l = 灌光.缝(远沟口.缝暖(远.取()[0]), 5)
    finally: 灌光.日 = 旧
    a = l.a; o = a.copy(); q = rgb2lab(a[..., :3].reshape(-1, 3).astype(float)).reshape(*a.shape[:2], 3); L = q[..., 0]; C = np.hypot(q[..., 1], q[..., 2]); h = np.degrees(np.arctan2(q[..., 2], q[..., 1])) % 360; h = np.where(h > 250, h - 360, h)
    y = np.arange(a.shape[0])[:, None] - 20.; 深 = np.clip((y - 200) / 500, 0, 1)                      # 0 沟口，1 泉眼
    L2 = np.interp(L, [0, .2, .4, .55, .68, .78, .86, .93, 1], [0, .16, .30, .40, .49, .60, .735, .835, .95]) * (1 - .10 * 深 - .05 * 深 * np.clip((L - .8) / .15, 0, 1))
    亮 = np.clip((L - .74) / .16, 0, 1); 亮 = 亮 * 亮 * (3 - 2 * 亮)
    阴h = np.interp(h, [-60, 30, 60, 85, 100, 125, 170], [24, 34, 50, 80, 98, 112, 122]); 阴C = np.clip(C * .92, .022, .062)
    亮h = np.interp(L, [.74, .82, .90, .96, 1], [48, 54, 63, 74, 86]); 亮C = np.interp(L, [.74, .84, .92, .97, 1], [.092, .114, .110, .080, .052]) + .032 * 深 * np.clip((L - .88) / .08, 0, 1)
    A = (1 - 亮) * 阴C * np.cos(np.radians(阴h)) + 亮 * 亮C * np.cos(np.radians(亮h)); B = (1 - 亮) * 阴C * np.sin(np.radians(阴h)) + 亮 * 亮C * np.sin(np.radians(亮h)); o[..., :3] = lab2rgb(np.stack([np.round(L2 / .008) * .008, A, B], -1).reshape(-1, 3)).reshape(*a.shape[:2], 3); return o
def 外天晚():
    """码头外头的天，换成镇上傍晚那张，太阳放在原来的地方偏低一点。"""
    import 瀑布; return 瀑布.外天(True, 落=20)
# 点起来的灯和窗。(名字, 哪间屋的墙, 灯芯 x, y, 照多远, 照多亮, 玻璃的框 [左, 上, 右, 下] 或 None, 玻璃 = 窗里黑的点亮 / 灯 = 原来就亮的留着)
灯们 = [('葱家的窗', 'cong', 2336, 977, 30, .55, (2329, 968, 2344, 985), '窗'), ('姐妹家的灯笼', 'jie', 2190, 1131, 40, .80, (2185, 1123, 2196, 1139), '灯'), ('姐妹家的窗', 'jie', 2227, 1142, 22, .42, (2219, 1131, 2236, 1152), '窗'),
        ('姥姥家的灯笼', 'lao', 1386, 1717, 40, .80, (1381, 1709, 1392, 1724), '灯'), ('姥姥家的圆窗', 'lao', 1432, 1718, 26, .55, (1423, 1710, 1442, 1727), '灯'), ('茶灶', '', 1846, 1246, 42, .85, (1834, 1238, 1858, 1254), '灯'),
        ('别人家的窗_一', '', 2519, 1124, 17, .55, (2516, 1119, 2523, 1130), '灯'), ('别人家的窗_二', '', 2639, 1146, 17, .50, (2636, 1141, 2643, 1152), '灯'), ('别人家的窗_三', '', 2535, 1357, 17, .55, (2532, 1352, 2539, 1363), '灯'), ('码头的灯', '', 2462, 2219, 46, .85, (2457, 2212, 2468, 2226), '罩')]
def 底图(x0, y0, x1, y1, 工程):
    """这一块崖和台子本来的样子（白天的图）。"""
    o = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    for f, X, Y in (('sand_lg_di/cliff', 1000, 2080), ('sand_lg_kou/main', 1000, 0), ('sand_lg_yao/main', 1000, 1040), ('sand_lg_di/main', 1000, 2080)):
        J = __import__('json').loads((工程 / 'art/areas' / f.split('/')[0] / 'walk.json').read_text()); at = next(l['at'] for l in J['layers'] if l['name'] == f.split('/')[1]); im = Image.open(工程 / f'art/newlook/areas/{f}.png').convert('RGBA').crop((x0 - X - at[0], y0 - Y - at[1], x1 - X - at[0], y1 - Y - at[1])); a = np.array(im); m = a[..., 3] > 0; o[m] = a[m]
    return o
def 点灯(灯, 工程):
    n, 屋, x, y, R, 力, 框, 样 = 灯; x0, y0, x1, y1 = x - R - 4, y - R - 4, x + R + 5, y + R + 5; a = 底图(x0, y0, x1, y1, 工程); m = a[..., 3] > 0; Y, X = np.mgrid[y0:y1, x0:x1]; c = a[..., :3] / 255.
    r_ = np.random.RandomState(x * 7 + y); 毛 = np.array(Image.fromarray(r_.rand((y1 - y0) // 4 + 2, (x1 - x0) // 6 + 2).astype(np.float32)).resize((x1 - x0, y1 - y0), 3)) - .5
    d = np.hypot(X - x, (Y - y) * 1.08) / R + 毛 * .26; k = np.select([d < .30, d < .52, d < .76, d < 1.], [1., .68, .36, .15], 0.) * 力      # 一圈一圈暗下去，边是毛的
    暗 = c * 乘(y - 160, '近'); 亮 = np.clip(c * (1.42, 1.02, .60) + np.array((.115, .052, .008)), 0, 1); o = 暗 * (1 - k[..., None]) + 亮 * k[..., None]; 出 = (k > 0) & m
    if 框:
        里 = (X >= 框[0]) & (X < 框[2]) & (Y >= 框[1]) & (Y < 框[3]) & m; L = lum(a)
        if 样 == '窗': g = 里 & (L < 52); v = (Y - 框[1]) / (框[3] - 框[1]); o[g] = np.where((v < .45)[..., None], np.array((255, 206, 128)) / 255., np.array((243, 164, 78)) / 255.)[g]
        elif 样 == '灯': g = 里 & (c[..., 0] - c[..., 2] > .36) & (L > 120); o[g] = np.clip(c[g] * (1.06, 1.02, .92), 0, 1)
        else: g = 里 & (L > 40); o[g] = np.where((np.abs(Y - y) < 4)[..., None], np.array((255, 222, 150)) / 255., np.array((246, 172, 88)) / 255.)[g]
        出 |= g
    q = np.zeros_like(a); q[..., :3] = np.round(np.clip(o, 0, 1) * 255); q[..., 3] = 255; q[~出] = 0; return q, (x0, y0)
def 类(n):
    if '1_亮缝' in n: return '缝'
    if n.startswith('倒影1'): return '缝影'
    if n.startswith('倒影4'): return '近崖'
    if n.startswith('倒影'): return '远'
    if '2_远崖' in n or '3_中崖' in n: return '远'
    if '4_近崖' in n: return '近崖'
    if '外_天' in n: return '外天'
    if n.startswith('外_'): return '外'
    if '前景' in n: return '前'
    if '罩' in n or n.startswith('火苗'): return ''
    return '近'
def 屏(cx, cy, 多=(), 工程=None, 晚=True, 灯=True):
    """借 lianggou_look.py 来拼：它读每张图的时候乘上颜色。"""
    f = (工程 or ROOT.parent / 'cloud_steam') / 'tools/lianggou_look.py'; 旧 = sys.argv; sys.argv = ['x', 'x', str(cx), str(cy), *map(str, 多)]; g = {'__name__': 'look', '__file__': str(f)}
    try:
        exec(compile(f.read_text(), str(f), 'exec'), g)
        if 晚:
            原, 人, 存 = g['load'], g['person'], {}
            def 染(im, k): a = np.array(im); a[..., :3] = np.round(a[..., :3] * 乘(cy, k, cx)); return Image.fromarray(a)
            def load(p, k=0, cells=1):
                n = p.split('/')[-1]; c = 类(n)
                if p.startswith('晚/'): return Image.open(O / p[2:]).convert('RGBA')
                if p not in 存: 存[p] = Image.open(O / ('1_亮缝.png' if c == '缝' else '外_天.png')).convert('RGBA') if c in ('缝', '外天') else 染(原(p), c) if c else 原(p)
                im = 存[p]; h = im.height // cells; return im.crop((0, k * h, im.width, k * h + h)) if cells > 1 else im
            g['load'] = load; g['person'] = lambda: (lambda c, x, y: (染(c, '近'), x, y))(*人())
            if 灯: g['G']['still'] += [dict(n=q['n'], pic='晚/' + q['图'], size=q['size'], cells=1, at=q['at'], z=['main', 1]) for q in __import__('json').loads((O / '傍晚.json').read_text())['灯']]
        return np.array(g['shot']())
    finally: sys.argv = 旧
def 苗(种, W=9, H=10, N=12):
    """一盏小油灯的火苗，十二格竖着排，底下那行坐在碗沿上"""
    o = []; Y, X = np.mgrid[0:H, 0:W]
    for f in range(N):
        w = 2 * np.pi * f / N; h = 8.4 * (.86 + .10 * np.sin(w + 种) + .04 * np.sin(3 * w + 种 * 2)); v = np.clip((H - 1 - Y) / h, 0, 1.2); c = W / 2 + (.9 * np.sin(w + 种 * 1.7) + .4 * np.sin(2 * w)) * v * v
        g = 2.5 * np.where(v < .22, .62 + v * 1.7, np.clip(1 - (v - .22) / .8, 0, 1) ** .8); a = np.zeros((H, W, 4), np.uint8)
        for k, q in ((1, (222, 92, 32)), (.66, (252, 170, 64)), (.34, (255, 238, 178))): a[(np.abs(X + .5 - c) < g * k) & (v < .62 + .38 * k)] = (*q, 255)
        o.append(a)
    return np.vstack(o)
def 屋晚():
    """三家屋里的傍晚：整间一张 + 几样小东西，都画好了颜色。只在人进了那间屋才看得见。返回要写进 傍晚.json 的表，和自查用的拼图。"""
    import 屋里; 屋里.晚 = True; 表_ = []; 看_ = []
    for f in (屋里.葱, 屋里.姐, 屋里.姥):
        s, _ = f(); 室, 墙, 件 = s.收(None); n = f'屋_{s.id}.png'; Image.fromarray(室).save(O / n, optimize=True); 表_.append(dict(屋=s.id, 顶掉='室内', 图=n, at=[int(s.x0), int(s.y0)], size=[int(s.W), int(s.H)])); p = 室.copy()
        if hasattr(s, '加件'): z = s.加件 & s.内; ys, xs = np.nonzero(z); w = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); q = s.色()[w].copy(); q[~z[w]] = 0; 件['桌上的葱'] = (q, (int(xs.min() + s.x0), int(ys.min() + s.y0)))
        x, y = s.火; Image.fromarray(苗(x)).save(O / f'屋_{s.id}_火苗.png'); 表_.append(dict(屋=s.id, 顶掉='火苗', 图=f'屋_{s.id}_火苗.png', at=[x - 4, y - 10], size=[9, 10], cells=12, ms=100))      # 新加的，不顶掉白天的什么
        for k, (a, at) in 件.items():
            白 = Image.open(ROOT / f'art/sand_town/凉沟/屋里/{s.id}/件_{k}.png'); assert 白.size == (a.shape[1], a.shape[0]) and (np.array(白.convert('RGBA'))[..., 3] == a[..., 3]).all(), k      # 跟白天那件一个轮廓，直接换
            n = f'屋_{s.id}_{k}.png'; Image.fromarray(a).save(O / n, optimize=True); 表_.append(dict(屋=s.id, 顶掉='件_' + k, 图=n, at=list(at), size=[a.shape[1], a.shape[0]])); x, y = at[0] - s.x0, at[1] - s.y0; m = a[..., 3] > 0; p[y:y + a.shape[0], x:x + a.shape[1]][m] = a[m]
        看_.append((s, p))
    屋里.晚 = False; return 表_, 看_
if __name__ == '__main__':
    A = sys.argv[1:]; 工程 = None
    if '--工程' in A: i = A.index('--工程'); 工程 = Path(A[i + 1]); del A[i:i + 2]
    if A and A[0] == '看': save(屏(int(A[2]), int(A[3]), A[4:], 工程), Path(A[1]), 1); sys.exit()
    O.mkdir(exist_ok=True); 工程 = 工程 or ROOT.parent / 'cloud_steam'; import json
    if '屋里' in A:                                      # 只重出三家屋里，别的图后来有人盖过东西，不碰
        q = json.loads((O / '傍晚.json').read_text()); q['屋里'] = 屋晚()[0]; (O / '傍晚.json').write_text(json.dumps(q, ensure_ascii=False, indent=1)); print('三家屋里出好了'); sys.exit()
    if '灯' not in A: Image.fromarray(缝晚()).save(O / '1_亮缝.png', optimize=True); Image.fromarray(外天晚()).save(O / '外_天.png', optimize=True)
    灯表 = []
    for q in 灯们: a, at = 点灯(q, 工程); n = f'灯_{q[0]}.png'; Image.fromarray(a).save(O / n, optimize=True); 灯表.append(dict(n=q[0], 图=n, at=list(at), size=[a.shape[1], a.shape[0]], 屋=q[1]))
    (O / '傍晚.json').write_text(json.dumps(dict(乘色={'层名': 层名, '表': [[y, *map(list, v)] for y, v in sorted(表.items())], '地底': list(地底), '地底几成': 'max(夹((880-x)/400) 且 y>1400, 夹((1400-x)/340) × 夹((y-2060)/140))，x y = 镜头左上角，夹 = 收到 0～1'}, 灯=灯表, 屋里=屋晚()[0]), ensure_ascii=False, indent=1)); print('出好了', len(灯表), '盏')
