"""按镜头一屏一屏拼。标杆看.py → 标杆_碎瓦坡/_preview/看_<n>.png"""
import 拼镇 as T; from 标杆 import *
PX = [2520, 2644, 2768, 2892, 3016, 3140]; ORDER_B = ['远一', '远二', '后二', '后一']
def gy(x): return float(ground(np.array([float(x)]))[0]) if x < 3119 else 398.
def layer(n): return (Image.open(BL / f'{n}.png').convert('RGBA'), *json.loads((BL / f'{n}.json').read_text())) if (BL / f'{n}.png').exists() else None
def put_layer(im, L, n, cx, cy):
    if L: a, x0, y0 = L; s = SPEED.get(n, 1.); put_(im, a, round(x0 - CAM0 - (cx - CAM0) * s), y0 - cy)
def put_(im, a, x, y): T.put(im, a, int(x), int(y))
def strip(new=True): return T.town((), True) if not new else NEW()
def NEW():
    im = T.town((), True); L = layer('坡')
    if L: m = Image.open(BL / '坡_去.png').convert('L') if (BL / '坡_去.png').exists() else None; 0 if m is None else im.paste((0, 0, 0, 0), (L[1] + T.X0, L[2] + T.Y0), m); T.put(im, L[0], L[1] + T.X0, L[2] + T.Y0)
    return im
def cam(px): return int(round(px - FOOT[0])), int(round(gy(px) - FOOT[1]))
def shot(st, px, LS, items=(), octo=True, fr=0, cxy=None):
    cx, cy = cxy or cam(px); s = T.back(cx, cy); [put_layer(s, LS.get(n), n, cx, cy) for n in ORDER_B]; s.alpha_composite(st.crop((cx + T.X0, cy + T.Y0, cx + T.X0 + 480, cy + T.Y0 + 270)))
    [put_(s, a, x - cx, y - cy) for a, x, y, z in items if z == '后']
    if octo: T.PI.person(s, 'octo', px - cx, gy(px) - cy, fr, False)
    [put_(s, a, x - cx, y - cy) for a, x, y, z in items if z == '前']; put_layer(s, LS.get('最前'), '最前', cx, cy); return s
def sheet(shots, k, name): W = 480 * k; im = Image.new('RGB', (W * 2 + 10, (270 * k + 10) * ((len(shots) + 1) // 2)), (20, 20, 20)); [im.paste(s.convert('RGB').resize((W, 270 * k), 0), ((W + 10) * (i % 2), (270 * k + 10) * (i // 2))) for i, s in enumerate(shots)]; im.save(name)
def items():
    f = BG / '件.json'
    if not f.exists(): return []
    return [(Image.open(BG / '件' / (d['静'] if '静' in d else f"{d['名']}.png")).convert('RGBA').crop(tuple(d['格0'])), d['x'], d['y'], d['层']) for d in json.loads(f.read_text())['件']]
if __name__ == '__main__':
    st = NEW(); LS = {n: layer(n) for n in SPEED}; it = items(); S_ = [shot(st, p, LS, it) for p in PX]; sheet(S_, 2, sys.argv[1] if len(sys.argv) > 1 else '/private/tmp/claude-501/s/078176767025/scratchpad/a.png')
