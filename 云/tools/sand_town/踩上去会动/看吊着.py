"""屋里吊着的，看样子。python3 -B 看吊着.py 出哪儿 → 屋里吊着_对照.png（每间：原来、抠掉以后、摆回去歪到头）、屋里吊着_走过去.gif（平时看的是待审里的新图，后头加「成品」就看成品；后头加「动」：人从左走到右再走回来）；加「记」= 看过了，把现在这版图记进 吊着_核过.json。照 hang.gd 的 Dangle 抄的，改一边要改另一边"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
H_ = Path(__file__).resolve().parent; sys.path[:0] = [str(H_)]
from 件具 import *
import 吊着
from PIL import ImageDraw
def 画(o, 图, q, a, 尾, X, Y):
    x, y, w, h = q['cell']
    for r in range(h):
        k = min(max((r + q['at'][1] - q['hold']) / q['long'], 0), 1); d = round((a + (尾 - a) * k) * k ** 1.3) if q['kind'] == '布' else round(a * k)
        for c in np.flatnonzero(图[y + r, x:x + w, 3]):
            u, v = q['at'][0] + c + d - X, q['at'][1] + r - Y
            if 0 <= u < o.shape[1] and 0 <= v < o.shape[0]: o[v, u] = 图[y + r, x + c]
class 摆:
    def __init__(s, q): s.q, s.a, s.v, s.b, s.w, s.on = q, 0., 0., 0., 0., False
    def step(s, x, y, vx, dt):
        q = s.q; l, t, w, h = q['at'][0], q['at'][1], *q['cell'][2:]; on = l - 9 < x < l + w + 9 and t - 6 < y < t + h + 72
        if on and not s.on and abs(vx) > 15: s.v += np.sign(vx) * q['most'] * 6.283 / q['period'] * min(max(abs(vx) / 150, .4), 1) * (1 if t + h > y - 40 else .6)
        s.on = on; f = 6.283 / q['period']; z = .2 if q['kind'] == '布' else .11; s.v -= (f * f * s.a + 2 * z * f * s.v) * dt; s.a = min(max(s.a + s.v * dt, -q['most']), q['most']); g = f * 1.3; s.w -= (g * g * (s.b - s.a) + 1.0 * g * s.w) * dt; s.b = min(max(s.b + s.w * dt, -q['most'] * 1.3), q['most'] * 1.3)
if __name__ == '__main__':
    出 = Path(sys.argv[1]); T, 件, 抠 = 图集(), [], {}; 沟 = 吊着.拆(T, 件, 抠, None, 试=True); 图 = T.图(); import fresh; 角 = {b['id']: b['at'] for b in fresh.blocks(True)}; 页, Z = [], 2
    for d in 件:
        b, h = d['layer'][3:].split('/'); 屋 = fresh.FOLDER.get((b, h), h); w = next(q for q in fresh.walk(b, True)['houses'] if q['id'] == h); X, Y = 角[b][0] + w['at'][0], 角[b][1] + w['at'][1]
        后 = 沟[f'屋里_{h}_室内.png'] if b.startswith('sand_lg') else 抠[f'沙漠房子/成品/{屋}/室内.png']; 新 = ART_ / f'沙漠房子/待审/屋里/{屋}/室内.png'; 原 = 读(ART_ / f'凉沟/屋里/{h}/室内.png' if b.startswith('sand_lg') else 新 if 新.exists() and '成品' not in sys.argv else ART_ / f'沙漠房子/成品/{屋}/室内.png'); 歪 = 后.copy(); [画(歪, 图, q, q['most'], q['most'] * 1.3, X, Y) for q in d['bits']]
        l = max(min(q['at'][0] for q in d['bits']) - X - 14, 0); r = max(q['at'][0] + q['cell'][2] for q in d['bits']) - X + 14; t = max(min(q['at'][1] for q in d['bits']) - Y - 10, 0); u = max(q['at'][1] + q['cell'][3] for q in d['bits']) - Y + 10
        页.append((f'{b[5:]}/{h}', [Image.fromarray(np.dstack([q[t:u, l:r, :3]])) for q in (原, 后, 歪)]))
    P = Image.new('RGB', (2560, 2560), (30, 20, 24)); D_ = ImageDraw.Draw(P); x = y = hh = 0; k = 0
    for n, 三 in 页:
        z = 3 if 三[0].width < 130 else 2; W = 三[0].width * z * 3 + 16; H = 三[0].height * z + 16
        if x + W > 2560: x, y, hh = 0, y + hh, 0
        D_.text((x + 2, y), n, fill=(255, 255, 120)); [P.paste(i.resize((i.width * z, i.height * z), 0), (x + j * (i.width * z + 3), y + 12)) for j, i in enumerate(三)]; x += W; hh = max(hh, H)
    P.crop((0, 0, 2560, y + hh)).save(出 / '屋里吊着_对照.png'); print(y + hh)
    if '动' in sys.argv:                                                                                # 几间一起：人从左走到右，再走回来
        Q = [d for d in 件 if d['house'] in ('cha', 'mian', 'bu', 'gang', 'jie', 'che')]; F = []; 走 = []
        for d in Q:
            b, h = d['layer'][3:].split('/'); 屋 = fresh.FOLDER.get((b, h), h); w = next(q for q in fresh.walk(b, True)['houses'] if q['id'] == h); X, Y = 角[b][0] + w['at'][0], 角[b][1] + w['at'][1]
            后 = 沟[f'屋里_{h}_室内.png'] if b.startswith('sand_lg') else 抠[f'沙漠房子/成品/{屋}/室内.png']; q = max(d['bits'], key=lambda q: q['cell'][2] * q['cell'][3]); 间 = min((r for r in w['rooms'] if r[1] <= q['at'][1] - 角[b][1] < r[3]), key=lambda r: abs(r[0] - q['at'][0] + 角[b][0]), default=w['rooms'][-1])
            中 = q['at'][0] - X + q['cell'][2] // 2; 底 = round(间[3]) + 角[b][1] - Y; l, u = min(max(中 - 80, 0), max(后.shape[1] - 160, 0)), max(底 - 96, 0); 走.append((后, d, X, Y, l, u, 底, [摆(q) for q in d['bits']]))
        for n in range(330):
            t = n / 60; 右 = t < 2.7; x = -20 + 200 * t / 2.2 if 右 else 180 - 200 * (t - 2.7) / 2.2; vx = 91 if 右 else -91; 片 = []
            for 后, d, X, Y, l, u, 底, 们 in 走:
                [m.step(X + l + x, Y + 底, vx, 1 / 60) for m in 们]
                if n % 6 == 0:
                    o = 后.copy(); [画(o, 图, m.q, m.a, m.b if m.q['kind'] == '布' else m.a, X, Y) for m in 们]; o = o[u:u + 100, l:l + 160, :3]; i = Image.new('RGB', (160, 100), (30, 20, 24)); i.paste(Image.fromarray(o)); ImageDraw.Draw(i).rectangle((x - 6, 底 - u - 40, x + 6, 底 - u - 1), fill=(22, 60, 62)); 片.append(i)
            if 片: g = Image.new('RGB', (488, 204), (30, 20, 24)); [g.paste(i, (k % 3 * 164, k // 3 * 104)) for k, i in enumerate(片)]; F.append(g.resize((1464, 612), 0))
        F[0].save(出 / '屋里吊着_走过去.gif', save_all=True, append_images=F[1:], duration=100, loop=0)
    if '记' in sys.argv:
        import json; 旧 = json.loads(吊着.核.read_text()) if 吊着.核.exists() else {}
        for k, v in 吊着.看过.items(): 旧[k] = sorted({*旧.get(k, []), v})
        吊着.核.write_text(json.dumps(旧, ensure_ascii=False, indent=1)); print('记下了', len(旧), '间')
