"""凉沟的傍晚样张。python3 -B 傍晚.py [--工程 cloud_steam在哪]。只出样张，不出正式图。
一层一层换颜色，不是整屏乘一个色：崖缝里的光是橘金的、太阳落低了；远的崖蒙一层暖灰；绿往橄榄收，色相最多到 132，所以不会发蓝；近的崖和地沉下去，只有原来就亮的边还亮着。灯和灯照着的地方不动。"""
import sys, types; from pathlib import Path; from 件 import *; import 远, 远沟口, 灌光
工程 = Path(sys.argv[sys.argv.index('--工程') + 1]) if '--工程' in sys.argv else ROOT.parent / 'cloud_steam'; O = ROOT / 'art/sand_town/凉沟/傍晚样张'
#        明暗：原来多亮 → 傍晚多亮                                             彩度乘  亮处加多少橘
档 = {'缝': (((0, 0), (.20, .20), (.45, .40), (.70, .60), (.85, .73), (.93, .825), (1, .955)), 1.10, .060),
     '远': (((0, 0), (.20, .17), (.45, .37), (.70, .57), (.86, .71), (1, .86)), 1.04, .034),
     '近': (((0, 0), (.15, .145), (.30, .245), (.50, .39), (.70, .56), (.88, .77), (1, .90)), 1.02, .030),
     '前': (((0, 0), (.15, .14), (.30, .235), (.50, .37), (.70, .53), (1, .82)), .95, .015)}
def 暮(a, 类):
    点, 乘, 橘 = 档[类]; o = a.copy(); m = a[..., 3] > 0
    if not m.any(): return o
    u, i = np.unique(a[m][:, :3], axis=0, return_inverse=True); q = rgb2lab(u.astype(float)); L, C = q[:, 0], np.hypot(q[:, 1], q[:, 2]); h = np.degrees(np.arctan2(q[:, 2], q[:, 1])) % 360; h = np.where(h > 250, h - 360, h)
    亮 = np.clip((L - .60) / .35, 0, 1); h2 = np.interp(h, [-60, 20, 50, 80, 105, 130, 170, 250], [10, 22, 44, 62, 82, 108, 132, 132]); h2 = h2 + (np.interp(L, [.6, .8, .93, 1], [48, 56, 68, 82]) - h2) * 亮 * np.clip((118 - h) / 30, .35, 1); L2 = np.interp(L, *zip(*点)); C2 = C * 乘 + 橘 * np.sin(np.pi * np.clip((L - .45) / .62, 0, 1)); C2 = np.where((h2 > 74) & (h2 < 122), np.minimum(C2, .050 + .030 * np.clip((L2 - .35) / .4, 0, 1) + .03 * np.clip((82 - h2) / 8, 0, 1)), np.minimum(C2, .112)); r = np.radians(h2)      # 黄绿那一段收住，不然是芥末色
    o[m, :3] = lab2rgb(np.stack([L2, C2 * np.cos(r), C2 * np.sin(r)], -1))[np.ravel(i)]; return o
def 缝晚():
    """太阳往下落 46 行，光重新灌一遍，再换傍晚的颜色。"""
    旧 = 灌光.日; 灌光.日 = (旧[0] + 6, 旧[1] + 46)
    try: l = 灌光.缝(远沟口.缝暖(远.取()[0]), 5)
    finally: 灌光.日 = 旧
    return 暮(l.a, '缝')
def 屏(cx, cy, 脚, 晚=True, 多=()):
    """借 lianggou_look.py 来拼，它读每张图的时候换颜色。"""
    f = 工程 / 'tools/lianggou_look.py'; M = types.ModuleType('look'); M.__file__ = str(f); 旧 = sys.argv; out = '/private/tmp/claude-501/s/787021551016/scratchpad/wan.png'; sys.argv = ['x', out, str(cx), str(cy), '--脚', str(脚[0]), str(脚[1]), *多]; 源 = f.read_text()
    try:
        if not 晚: exec(compile(源, str(f), 'exec'), {'__name__': '__main__', '__file__': str(f)}); return np.array(Image.open(out).convert('RGB'))
        g = {'__name__': 'look', '__file__': str(f)}; 换 = '''
_旧 = load; _晚 = {}
def load(p, k=0, cells=1):
    n = p.split('/')[-1]
    if p not in _晚: _晚[p] = Image.fromarray(_换色(n, np.array(_旧(p))))
    im = _晚[p]; h = im.height // cells
    return im.crop((0, k * h, im.width, k * h + h)) if cells > 1 else im
_人 = person
def person(): c, x, y = _人(); return Image.fromarray(_换人(np.array(c))), x, y
'''
        i = 源.index('\ndef shot('); g['_换色'] = 换色; g['_换人'] = lambda a: 暮(a, '近'); exec(compile(源[:i] + 换 + 源[i:], str(f), 'exec'), {**g, '__name__': '__main__'}); return np.array(Image.open(out).convert('RGB'))
    finally: sys.argv = 旧
_缝 = []
def 换色(n, a):
    if '1_亮缝' in n: _缝 or _缝.append(缝晚()); return _缝[0]
    if '2_远崖' in n or '3_中崖' in n: return 暮(a, '远')
    if '灯' in n: return a
    return 暮(a, '前' if '前景' in n else '近')
if __name__ == '__main__':
    O.mkdir(exist_ok=True)
    for n, *k in (('沟口', 1630, 279, (1830, 482)), ('泉眼', 1100, 2032, (1340, 2235))):
        a, b = 屏(*k, 晚=False), 屏(*k); im = np.zeros((270, 968, 3), np.uint8); im[:, :480] = a; im[:, 488:] = b; save(im, O / f'{n}_白天和傍晚.png', 2); save(b, O / f'{n}_傍晚.png', 1); q = rgb2lab(b.reshape(-1, 3).astype(float)); C = np.hypot(q[:, 1], q[:, 2]); h = np.degrees(np.arctan2(q[:, 2], q[:, 1])) % 360; print(n, '偏蓝紫的格子', int(((h > 170) & (h < 345) & (C > .012)).sum()), '露空', int((b == (255, 0, 255)).all(-1).sum()))
