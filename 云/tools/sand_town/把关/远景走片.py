"""远景走片：沿着路每 60 像素一张，只留天、远景、中远景（后二、后一），前头的地面、房子、崖压成一片暗色，看得出玩家到底看得见哪些。查交界处换掉、重复、露边、错位用。
  python3 -B 远景走片.py 拍 夹 路 时段 [从 到 [步]]     路 = 街 凉沟 暗渠 老窑 崖上；存 路_时段_序号.png 和 路_时段.json（每张脚在哪、镜头在哪）
  python3 -B 远景走片.py 条 夹 路 时段 出.png [从 到 [一行几张 [隔几张取一张]]]    一行八张缩一半，一行四张以下原大
  python3 -B 远景走片.py 动 夹 路 时段 出.gif [从 到]    超过 70 张就缩一半
  加 --全 = 不压暗，前头什么都不画。加 --新 夹 = 那个夹里有同名图就用它（试改用），夹里有 sand_jing.json / sky.json 也用它
读的是 cloud_steam 里装着的图和数，只读。"""
import sys, json, types; from pathlib import Path; H = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(H))
A = sys.argv[1:]; 全 = '--全' in A; 全 and A.remove('--全'); 新 = None
if '--新' in A: k = A.index('--新'); 新 = Path(A[k + 1]).resolve(); del A[k:k + 2]
sys.argv = ['x']
import numpy as np, 打磨 as M, 连着走 as L; from PIL import Image; R = M.R
_开, _读 = Image.open, Path.read_text; _存 = {}
def 开(p, *a, **k):
    s = str(p)
    if 'cloud_steam/art/' not in s and str(R / 'art') not in s: return _开(p, *a, **k)
    if s not in _存: q = 新 and next((f for f in (新 / Path(s).relative_to(R / 'art') if Path(s).is_relative_to(R / 'art') else 新 / Path(s).name, 新 / Path(s).name) if f.exists()), None); i = _开(q or p); i.load(); _存[s] = i
    return _存[s].copy() if _存[s].width < 3000 else _存[s]
def 读(self, *a, **k): return _读(新 / self.name if 新 and self.name in ('sand_jing.json', 'sky.json', 'sand_lg.json') and (新 / self.name).exists() else self, *a, **k)
Image.open, Path.read_text = 开, 读
线 = {'街': [(q if isinstance(q, tuple) else (q, y)) for a, 层, xs, y in M.站 if 层 in ('街面', '窑坡到土坑', '赶集路', '街上') for q in xs],
      '崖上': [(-100, 180), (260, 180), (620, 180), (980, 180), (1000, 10), (1360, 10), (1720, 10), (2080, 21), (2400, 108)],
      '老窑': [(1780, 392), (1834, 373), (1836, 328), (2080, 288), (2440, 160), (2432, 104), (2400, 108), (2440, 160), (2760, 220), (3040, 398)],
      '暗渠': [(880, -1540), (1540, -1559), (1540, -1126), (2320, -1150), (2940, -1140), (2940, -1575), (3400, -1540), (4120, -1540), (4540, -1454), (5200, -1540)],
      '凉沟': [(5700, -1518), (6100, -1520), (6500, -1515), (6620, -1545), (6700, -2045), (6700, -2365), (6620, -3011), (7270, -2963), (7900, -3006), (8000, -2765), (7760, -2429), (7760, -2075), (7600, -1885), (7500, -1655), (7530, -1435), (7460, -1192), (8040, -1183), (8099, -1183), (8099, -88)]}
def 点(路, 步=60):
    """照拐点一路走，每 60 像素一个点。横着走的贴着地，竖着的（梯子、吊篮）照直线"""
    o = []; p = 线[路]; 剩 = 0.
    for a, b in zip(p, p[1:]):
        d = np.hypot(b[0] - a[0], b[1] - a[1]); t = 剩
        while t < d: o.append((a[0] + (b[0] - a[0]) * t / d, a[1] + (b[1] - a[1]) * t / d, abs(b[0] - a[0]) > abs(b[1] - a[1]))); t += 步
        剩 = t - d
    return o
def 镇屏(x, y, 段):
    old = sys.argv; sys.argv = ['town_map.py', '屏', str(x), str(y), 'x.png', '--newlook', '--时段', 段]
    try: t = R / 'tools/town_map.py'; m = types.ModuleType('镇图'); m.__file__ = str(t); exec(L.码(t), m.__dict__)
    finally: sys.argv = old
    m.X0, m.Y0, m.W, m.H = x, y, 480, 270; im = Image.new('RGBA', (480, 270)); m.backdrop(im); m.wides(im, [['后二', 0]], False); m.wides(im, [['后一', 0], ['后一', 1]], False); 挡 = Image.new('RGBA', (480, 270))
    if not 全:
        for b in m.B:
            if b['x'] >= x + 480 or b['x'] + b['w']['size'][0] <= x: continue
            for n in ('cliff', 'upper', 'lower', 'main'):
                for l in b['w']['layers']:
                    f = R / f"art/newlook/areas/{b['id']}/{n}.png"
                    if l['name'] == n and f.exists(): at = l.get('at', (0, 0)); m.put(挡, Image.open(f).convert('RGBA'), b['x'] + round(at[0]) - x, b['y'] + round(at[1]) - y)
            for h in b['w'].get('houses', []):
                f = R / f"art/newlook/areas/{b['id']}/houses/{h['id']}/前墙.png"
                if f.exists(): m.put(挡, Image.open(f).convert('RGBA'), b['x'] + round(h['at'][0]) - x, b['y'] + round(h['at'][1]) - y)
    return im, 挡
_沟码 = None
def 沟屏(x, y, fx, fy, 段):
    global _沟码
    t = R / 'tools/lianggou_look.py'
    if _沟码 is None: s = _读(t); 找 = [l for l in s.split('\n') if 'sorted(L' in l]; assert len(找) == 1, 找; _沟码 = {k: compile(s.replace('sorted(L)', f'sorted(z for z in L if {c})'), str(t), 'exec') for k, c in (('远', 'z < 200'), ('近', '200 <= z < 500'))}
    出 = []; dark = fx < 6428 and -1645 < fy < -1485; 参 = ['x.png', x - 5440, y + 3445, '--脚', int(fx - 5440), int(fy + 3445), *(['--掀', 0] if dark else []), *(['--镇'] if fy > -900 else []), '--时段', 段]
    for k in ('远',) if 全 else ('远', '近'):
        if k == '近' and '--镇' in 参: 参.remove('--镇')
        old = sys.argv; sys.argv = [str(t), *map(str, 参)]
        try: m = types.ModuleType('沟图'); m.__file__ = str(t); exec(_沟码[k], m.__dict__); m.person = lambda: (Image.new('RGBA', (1, 1)), 0, 0); 出.append(m.shot().convert('RGBA'))
        finally: sys.argv = old
    if len(出) < 2: return 出[0], Image.new('RGBA', (480, 270))
    近 = np.array(出[1]); 近[..., 3] = np.where((近[..., :3] == (255, 0, 255)).all(-1), 0, 255); return 出[0], Image.fromarray(近)          # 看图工具拿品红垫底，没画到的地方要当成透的
def 屏(路, x, y, fx, fy, 段):
    im, 挡 = 沟屏(x, y, fx, fy, 段) if 路 == '凉沟' and y < -500 and x + 480 > 5440 else 镇屏(x, y, 段); 底 = Image.new('RGBA', (480, 270), (255, 0, 255, 255)); 底.alpha_composite(im); a = np.array(底)[..., :3].astype(float); k = np.array(挡)[..., 3:] / 255 * .86          # 品红 = 后头什么都没有，漏底了
    return Image.fromarray((a * (1 - k) + np.array((46, 34, 34)) * k).astype(np.uint8))
if __name__ == '__main__':
    做, 夹, 路, 段, *B = A; 夹 = Path(夹).resolve(); 夹.mkdir(parents=True, exist_ok=True)
    if 做 == "拍":
        import os; os.chdir(R)
        V, P, G = M.book(); a, b, 步 = (int(v) for v in (B + ['0', '9999', '60'][len(B):])[:3]); q = 点(路, 步); 表 = []
        for i, (x, y, 横) in enumerate(q):
            if 横:
                try: y = M.snap(P, round(x), y)
                except AssertionError: y = round(y)
            c = L.镜(V, G, round(x), round(y)); 表.append([i, round(x), round(y), *c])
            if a <= i < b: 屏(路, int(c[0]), int(c[1]), x, y, 段).save(夹 / f'{路}_{段}_{i:03}.png')
        (夹 / f'{路}_{段}.json').write_text(json.dumps(表)); print(路, 段, len(q), '张')
    else:
        出, *B = B; a, b, 行, 隔 = [int(v) for v in B] + [0, 9999, 8, 1][len(B):]; F = [(int(f.stem.split('_')[-1]), f) for f in sorted(夹.glob(f'{路}_{段}_[0-9][0-9][0-9]*.png'))]; F = [f for f in F if a <= f[0] < b][::隔]
        if 做 == '动': 缩 = 2 if len(F) > 70 else 1; I = [Image.open(f).convert('RGB').resize((480 // 缩, 270 // 缩), Image.BOX).quantize(128, dither=0) for _, f in F]; I[0].save(出, save_all=True, append_images=I[1:], duration=160, loop=0)
        if 做 == '条':
            from PIL import ImageDraw
            T = {i: (x, y) for i, x, y, *_ in json.loads((夹 / f'{路}_{段}.json').read_text())}; 小 = 2 if 行 > 4 else 1; w, h = 480 // 小, 270 // 小; W = Image.new('RGB', (行 * (w + 2), -(-len(F) // 行) * (h + 13)), (20, 20, 20)); D = ImageDraw.Draw(W)
            for k, (i, f) in enumerate(F): W.paste(Image.open(f).convert('RGB').resize((w, h), Image.BOX), (k % 行 * (w + 2), k // 行 * (h + 13) + 12)); D.text((k % 行 * (w + 2) + 2, k // 行 * (h + 13)), f'{i}  {T[i][0]},{T[i][1]}', fill=(255, 220, 120))
            W.save(出)
