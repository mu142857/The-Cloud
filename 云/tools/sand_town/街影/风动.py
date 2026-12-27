"""一屏里一阵风吹过去的动图，上半改前、下半改后。不开 Godot。在 云/planets 下 python3 -B 风动.py 名字 镜头x 镜头y 段 [她站的x]。草、布、烟、沙会动，她的大衣这里不会动（那是 hero_body.gd 现画的）"""
import sys, json, math, types, glob; from pathlib import Path; import numpy as np; from PIL import Image
名, cx, cy, 段 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; 她 = int(sys.argv[5]) if len(sys.argv) > 5 else None; 出 = Path('../art/sand_town/风'); 张 = int(sys.argv[6]) if len(sys.argv) > 6 else 64
sys.path[:0] = [str(Path(__file__).parent), 'tools']; import 风, 风表, 人影 as Y, swing; 原 = swing.wave, swing.big_wave; 早 = float(段 == 'morning'); 风.今['早'] = 早
sys.argv = ['town_map.py', '屏', str(cx), str(cy), '--newlook', '--时段', 段]; 源 = Path('tools/town_map.py').read_text(); a = '            if PART == "morning" and w.get("layer") == "烟":'; assert 源.count(a) == 1
源 = 源.replace(a, '            if w.get("layer") == "烟": t, x = LEAN(w, t, x)\n            if False:'); T = types.ModuleType('town_map'); T.__file__ = str(Path('tools/town_map.py').resolve()); sys.modules['town_map'] = T; exec(compile(源, T.__file__, 'exec'), T.__dict__); Y.T = T
近 = [b for b in T.B if b['x'] < cx + 900 and b['x'] + b['w']['size'][0] > cx - 420]; 全 = T.B
新烟 = {q['pic']: q for q in json.loads(Path('../art/sand_town/会动/烟/烟.json').read_text())}; 扳 = json.loads(Path('data/day.json').read_text())['早上的烟']['扳直']; 态 = {}
def 歪(w, t, x):
    n = w['pic'].split('/')[-1]; e = next(v for k, v in (扳 if 态['新'] else [['大烟囱', .8], ['', .35]]) if n.startswith(k)) if 早 else 0
    if 态['新']: e -= 风.烟歪(math.floor(T.CLOCK * 10 + 1e-4) / 10, 2498 if n.startswith('大烟囱') else w['at'][0], 早)
    h = t.height; f = math.ceil(abs(e) * h); o = Image.new('RGBA', (t.width + 2 * f, h))
    for r in range(h): o.paste(t.crop((0, r, t.width, r + 1)), (f - round(e * (h - .5 - r)), r))
    return o, x - f
_存 = {}; _开 = Image.open
def 开(f, *r, **k):
    f = str(f)
    if f not in _存: _存[f] = _开(f, *r, **k); _存[f].load()
    return _存[f]
Image.open = 开                                                              # 一帧帧重拼，图只读一回
T.LEAN = 歪; T.person = lambda s: (Image.new('RGBA', (1, 1)), 0, 0); 旧wide = T.J['wide']; 新wide = [w | {'pic': 'res://planets/../art/sand_town/会动/烟/' + w['pic'].split('/')[-1], 'at': 新烟[w['pic'].split('/')[-1]]['at'], 'size': 新烟[w['pic'].split('/')[-1]]['size']} if w.get('layer') == '烟' else w for w in 旧wide]
草们 = []; 规 = json.loads(Path('data/touch.json').read_text())
for f in glob.glob('data/maps/touch_草_*.json'):
    d = json.loads(Path(f).read_text()); at = 风表.块[d['block']]; 图 = Image.open(d['pic'].removeprefix('res://planets/')).convert('RGBA')
    for q in d['things']:
        if 规[q['kind']]['type'] == 'bend' and cx - 20 < at[0] + q['x'] < cx + 500: p = d['pics'][q['pic']]; 草们.append(dict(x=at[0] + q['x'], 自=q['x'], y=at[1] + q['y'], p=p, r=规[q['kind']], 图=图, a=0., v=0., lv=0, flip=q.get('flip')))
书 = Y.书; 处 = [s for s in 书['处'] if s.get('沙尘') and s['框'][0] <= cx + 240 < s['框'][0] + s['框'][2] and s['框'][1] <= cy + 135 < s['框'][1] + s['框'][3]]; 沙图 = np.array(Image.open('art/sun/dust.png').convert('RGB')).astype(float) / 255; hexc = lambda c: np.array(c, float)
日, _ = Y.太阳((cx, cy), 段); 日 = 日 - np.array([cx, cy]); 地行 = None
if 处:
    q = 处[0].get('脚'); 地行 = np.floor(np.interp(np.arange(480) + cx, *zip(*q)) - cy + .5) if q else np.array([(Y.地们(cx + i) or [cy + 200])[0] - cy for i in range(480)])
def 沙(o, 秒, 走, 浓):
    for i, n in enumerate(('后', '前')):
        s = Y.SUN['沙尘'][n]; yy, xx = np.mgrid[:270, :480]; g = 地行[None]; px = xx + int(math.floor(cx * (.85 if i == 0 else 1.12))); py = (yy - g).astype(int) + 512; k = (yy - g - s['行'][0]) / (s['行'][1] - s['行'][0]); 亮 = np.exp(-np.hypot(xx - 日[0], (yy - 日[1]) * .54) / s['宽'])
        r = [math.floor(v * 走) for v in s['风']]; a = 沙图[py % 128, (px - r[0]) % 512, 0]; b = 沙图[(py + 40) % 128, (px - r[1]) % 512, 1]; ss = lambda e0, e1, v: (lambda u: u * u * (3 - 2 * u))(np.clip((v - e0) / (e1 - e0), 0, 1)); 多 = 处[0]['沙尘'] * (Y.数(段, '尘浓') or 1) * 浓
        v = (a * .8 + b * .35 - .5) * 2.4 * ss(0, .35, k) * (1 - ss(.55, 1, k)) * s['浓'] * 多 * (.45 + .9 * 亮); al = np.where((k > 0) & (k < 1), np.floor(np.clip(v, 0, 1) * 4) * .12, 0); 色 = hexc(Y.数(段, '尘')) + (hexc(Y.数(段, '亮尘')) - hexc(Y.数(段, '尘'))) * (np.floor(亮 * 5 + .5) / 5)[..., None]
        if '粒从' in s:
            for j, f in enumerate((1., 1.7)):
                gx = px - math.floor(s['风'][1] * 走 * f); gy = py + np.floor(3 * np.sin(秒 * .9 * f + (gx % 512) // 32 * 1.3)).astype(int) + 57 * j; G = 沙图[gy % 128, gx % 512, 2]; m = (G > .3) & (yy - g > s['粒从']); al = np.where(m, np.maximum(al, np.floor(G * 多 * (.25 + 1.2 * 亮) * 4) / 4), al); 色 = np.where(m[..., None], hexc(Y.数(段, '亮尘')), 色)
        al = np.clip(al, 0, 1)[..., None]; o[:] = o * (1 - al) + 色 * al
起 = next(a / 10 for a in range(200, 2000) if 风.阵(a / 10 + 1.4, cx + 240, 0) == 0 < 风.阵(a / 10 + 1.5, cx + 240, 0) and 风.阵(a / 10 + 3.1, cx + 240, 0) > .75)      # 一阵大的来之前一秒半
print(名, '从第', 起, '秒起；草', len(草们), '丛；沙', bool(处), flush=True)
def 一帧(秒, 新, 走):
    态['新'] = 新; T.CLOCK = 秒; T.J['wide'] = 新wide if 新 else 旧wide; swing.wave, swing.big_wave = ((lambda u, p: 风.布(u, p)), (lambda u, p, b: 风.布(u, p, b))) if 新 else 原; T.B = 近
    T.X0, T.Y0, T.W, T.H = cx - 300, cy - 300, 1080, 870; u, v = 300, 300; im = T.whole(False).crop((u, v, u + 480, v + 270)).convert('RGBA')
    for g in 草们:
        for _ in range(6):
            to = (风.草(秒, g['x'], 早) if 新 else 风表.旧草(秒, g['自'])) * g['r']['wind']; w = g['r']['freq'] * math.tau; g['v'] += (-w * w * (g['a'] - to) - 2 * g['r']['damp'] * w * g['v']) / 60; g['a'] = max(-1.3, min(1.3, g['a'] + g['v'] / 60))
        c = g['p']['cells']; m = g['p']['mid']; s = g['a'] * max(m, len(c) - 1 - m); g['lv'] = g['lv'] if abs(s - g['lv']) < .62 else max(-m, min(len(c) - 1 - m, round(s))); q = c[m + g['lv']]; t = g['图'].crop((q[0], q[1], q[0] + q[2], q[1] + q[3])); 乘 = np.array(Y.数(段, '亮')); a = np.array(t).astype(float); a[..., :3] *= 乘; im.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (max(0, min(479 - q[2], g['x'] - q[4] - cx)), max(0, min(269 - q[3], g['y'] - q[5] - cy))))
    o = np.array(im.convert('RGB')).astype(float)
    if 她: T.B = 全; o = Y.画(o, (cx, cy), 段, [('主角', 她, 1, 'idle')], True)
    if 处: 沙(o, 秒, 走, 1 + (.3 * 风.阵(秒, cx + 240, 早) if 新 else 0))
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
if __name__ == '__main__':
    组 = []
    for 新 in (False, True):
        for g in 草们: g.update(a=0., v=0., lv=0)
        走 = 起; F = []
        for n in range(张): 秒 = 起 + n * .1; 走 += .1 * (风.沙快(秒, cx + 240, 早) if 新 else 1); F.append(一帧(秒, 新, 走))
        组.append(F)
    L = []
    for a, b in zip(*组): W = Image.new('RGB', (480, 544), (12, 8, 8)); W.paste(a, (0, 0)); W.paste(b, (0, 274)); L.append(W)
    调 = Image.new('RGB', (480, 544 * 3)); [调.paste(L[i], (0, 544 * j)) for j, i in enumerate((0, 张 // 3, 2 * 张 // 3))]; 调 = 调.quantize(255, dither=0); P = [f.quantize(palette=调, dither=0) for f in L]
    P[0].save(出 / f'{名}_上改前下改后.gif', save_all=True, append_images=P[1:], duration=100, loop=0, optimize=False); L[张 * 3 // 10].save(出 / f'{名}_第{张 * 3 // 10}格.png'); print('好', (出 / f'{名}_上改前下改后.gif').stat().st_size // 1024, 'KB')
