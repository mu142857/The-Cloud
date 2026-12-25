"""把 会动.json 里还没装进游戏的前景放回画面看，上面没有、下面有。不开 Godot。
python3 -B 放回看.py 图.png 镜头x,镜头y[,晚] …      也可以 from 放回看 import 屏"""
import ast, json, subprocess, sys, tempfile; import numpy as np; from pathlib import Path; from PIL import Image
根 = Path(__file__).resolve().parents[4]; C = 根 / 'cloud_steam'; 件夹 = 根 / '云/art/sand_town/前景/重画/新件'; sys.path.insert(0, str(C / 'tools')); import swing
A = json.loads((件夹 / '会动/会动.json').read_text()); 存 = {}
_会晃 = json.loads((件夹.parent / '会晃/会晃.json').read_text()); _挪 = next(ast.literal_eval(n.value) for n in ast.parse((C / 'tools/jing_make.py').read_text()).body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'MOVE')
def 新位(k):
    """这件前景改过、游戏数据里可能还没重跑的位置：会动.json 的，和 jing_make.py 里 MOVE 的。没改过给 {}"""
    if k in A: return {i: A[k][i] for i in ('at', 'fade_y')}
    m = dict(_挪.get(k.removesuffix('_动'), {})); 边 = _会晃[k]['左边多出'] if k in _会晃 else 0
    if 'at' in m: m['at'] = [m['at'][0] - 边, m['at'][1]]
    return m
def 底(cx, cy, 晚=False):
    if (cx, cy, 晚) not in 存:
        with tempfile.NamedTemporaryFile(suffix='.png') as f:
            r = subprocess.run(['python3', '-B', 'tools/town_map.py', '屏', str(cx), str(cy), f.name, '--newlook'] + (['--傍晚', '--时段', 'evening'] if 晚 else ['--时段', 'afternoon']), cwd=C, capture_output=True, text=True); assert not r.returncode, r.stderr[-600:]
            存[cx, cy, 晚] = Image.open(f.name).convert('RGBA')
    return 存[cx, cy, 晚].copy()
def 图(n, 晚=False, t=None, 格=None, shove=0.):
    q = A[n]; p = 件夹 / f'{"会动/" if n.endswith("_动") else ""}{n}.png'; k = (3 if n == '芦苇_动' else 0) if 格 is None else 格
    def 一(p): im = Image.open(p).convert('RGBA'); return swing.pose(im, q['size'], q['hang'], t, q['at'][0], shove=shove) if 'hang' in q else im.crop((k * q['size'][0], 0, (k + 1) * q['size'][0], q['size'][1])) if 'cells' in q else im
    im = 一(p); e = p.with_name(p.stem + '_傍晚.png')
    if 晚: a = np.array(im).astype(float); a[..., :3] *= [1, .8, .66]; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); e.exists() and im.alpha_composite(一(e))
    return im
def 哪(q, cx, cy):      # 屏幕上的左上角；看不见的给 None
    f = q['fade_y']; X = round(q['at'][0] - cx - (cx - q['ref']) * (q['speed'] - 1)); Y = round(q['at'][1] - cy); w, h = q['size']
    if not f[0] < cy < f[3] or X >= 480 or X + w <= 0: return None
    return X, min(max(Y, 270 - h) if q['flat'][1] else Y, 0) if q['flat'][0] else max(Y, 270 - h) if q['flat'][1] else Y
def 屏(cx, cy, 晚=False, 有=True, **k):
    o = 底(cx, cy, 晚)
    for n, q in A.items():
        p = 哪(q, cx, cy)
        if 有 and p and p[1] < 270: im = 图(n, 晚, **k); o.alpha_composite(im.crop((max(-p[0], 0), max(-p[1], 0), im.width, im.height)).crop((0, 0, 480 - max(p[0], 0), 270 - max(p[1], 0))), (max(p[0], 0), max(p[1], 0)))
    return o.convert('RGB')
if __name__ == '__main__':
    L = [(int(a[0]), int(a[1]), len(a) > 2) for a in (s.split(',') for s in sys.argv[2:])]; 列 = min(4, len(L)); W = Image.new('RGB', (列 * 484, -(-len(L) // 列) * 548))
    for i, (x, y, e) in enumerate(L): [W.paste(屏(x, y, e, 有), (i % 列 * 484, i // 列 * 548 + 274 * 有)) for 有 in (False, True)]
    W.save(sys.argv[1])
