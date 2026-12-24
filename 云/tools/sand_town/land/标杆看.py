"""按镜头一屏一屏拼。标杆看.py → 标杆_碎瓦坡/_preview/看_<n>.png"""
import 拼镇 as T; from 标杆 import *
PX = [2520, 2644, 2768, 2892, 3016, 3140]; ORDER_B = ['后二', '后一']      # 再远的归 背景/（sand-far），用它的 back_new
import importlib.util as _u; _s = _u.spec_from_file_location('背景_看', Path(__file__).resolve().parents[1] / '背景' / '看.py'); _m = _u.module_from_spec(_s); _s.loader.exec_module(_m); back_new = _m.back_new      # 上一级还有个同名的 看.py，只能按路径找
def gy(x): return float(ground(np.array([float(x)]))[0]) if x < 3119 else 398.
def layer(n): return (Image.open(BL / f'{n}.png').convert('RGBA'), *json.loads((BL / f'{n}.json').read_text())) if (BL / f'{n}.png').exists() else None
def put_layer(im, L, n, cx, cy):
    if not L or not (k := seen(n, cy)): return
    a, x0, y0 = L; s = SPEED.get(n, 1.)
    if k < 1: a = a.copy(); a.putalpha(a.getchannel('A').point(lambda v: round(v * k)))
    put_(im, a, round(x0 - CAM0 - (cx - CAM0) * s), y0 - cy)
def put_(im, a, x, y): T.put(im, a, int(x), int(y))
def strip(new=True): return T.town((), True) if not new else NEW()
def NEW():
    im = T.town((), True); L = layer('坡')
    if L: m = Image.open(BL / '坡_去.png').convert('L') if (BL / '坡_去.png').exists() else None; 0 if m is None else im.paste((0, 0, 0, 0), (L[1] + T.X0, L[2] + T.Y0), m); T.put(im, L[0], L[1] + T.X0, L[2] + T.Y0)
    return im
def cam(px): return int(round(px - FOOT[0])), int(round(gy(px) - FOOT[1]))
def pose(px, k=None):      # 坡上用下坡的姿势；k = 走路的第几格
    dn = 2606 < px < 3040; return (109 if dn else 0) if k is None else (117 if dn else 8) + k % 6
def shot(st, px, LS, items=(), octo=True, fr=None, cxy=None):
    cx, cy = cxy or cam(px); s = back_new(cx, cy) if LS else T.back(cx, cy); [put_layer(s, LS.get(n), n, cx, cy) for n in ORDER_B]; [put_(s, a, round(x - CAM0 - (cx - CAM0) * SPEED[z]), y - cy) for a, x, y, z in items if z in SPEED]; s.alpha_composite(st.crop((cx + T.X0, cy + T.Y0, cx + T.X0 + 480, cy + T.Y0 + 270)))
    [put_(s, a, x - cx, y - cy) for a, x, y, z in items if z == '后']
    if octo: T.PI.person(s, 'octo', px - cx, gy(px) - cy, pose(px, fr), False)
    [put_(s, a, x - cx, y - cy) for a, x, y, z in items if z == '前']; put_layer(s, LS.get('脚边'), '脚边', cx, cy); put_layer(s, LS.get('最前'), '最前', cx, cy); return s
def sheet(shots, k, name): W = 480 * k; im = Image.new('RGB', (W * 2 + 10, (270 * k + 10) * ((len(shots) + 1) // 2)), (20, 20, 20)); [im.paste(s.convert('RGB').resize((W, 270 * k), 0), ((W + 10) * (i % 2), (270 * k + 10) * (i // 2))) for i, s in enumerate(shots)]; im.save(name)
def items(t=0):
    f = BG / '件.json'
    if not f.exists(): return []
    return [(Image.open(BG / '件' / f"{d['名']}.png").convert('RGBA').crop(((k := (d['格0'][0] // d['宽'] + (t * 100 // d['毫秒'] if d['毫秒'] else 0)) % d['格']) * d['宽'], 0, (k + 1) * d['宽'], d['高'])), d['x'], d['y'], d['层']) for d in json.loads(f.read_text())['件']]
if __name__ == '__main__':
    st = T.town((), True) if '改之前' in sys.argv else NEW(); LS = {} if '改之前' in sys.argv else {n: layer(n) for n in (*SPEED, '脚边')}; it = [] if '改之前' in sys.argv else items(); S_ = [shot(st, p, LS, it) for p in PX]; tag = sys.argv[2] if len(sys.argv) > 2 else ''; d = BG / '_preview' / tag; d.mkdir(parents=True, exist_ok=True); [q.convert('RGB').resize((1920, 1080), 0).save(d / f'{i + 1}.png') for i, q in enumerate(S_)] if tag else 0; sheet(S_, 2, sys.argv[1] if len(sys.argv) > 1 else '/private/tmp/claude-501/s/078176767025/scratchpad/a.png')
