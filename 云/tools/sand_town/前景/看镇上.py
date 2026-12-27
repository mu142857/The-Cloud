"""镇西到集市东头 53 格（格号照 把关/横着走.py：脚 x = -1820 + 240×i）的前景普查和看图。只读 云/planets，不开 Godot。
  python3 -W ignore -B 看镇上.py 普查 [新] [起 止]     前景单独排一张 + 每格的数。一次十来格，接着上一段画
  屏(i 或 (x, y), 时段, 新) → dict(全, 只, 无, 人, 件)    全 = 成品；只 = 前景（透明底）；无 = 没有前景；人 = 她占的格；件 = 这屏有哪几件、在屏幕哪儿
待画的新前景在 art/sand_town/前景/镇上新/位置.json：撤 = 去掉哪几张图（文件名），挪 = 旧图往右挪几格，件 = 照 sand_jing.json 的 wide 写，图写文件名，有 傍晚 就再叠一张。"""
import sys, json, types; from pathlib import Path; 命 = sys.argv[1:]; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / '把关')]; sys.argv = ['x']
import 横着走 as Z; from 横着走 import M, L, np; from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ND
夹 = H.parents[2] / 'art/sand_town/前景/镇上新'; 本 = M.book(); 字 = lambda n: ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', n)
def 摆(J):
    f = 夹 / '位置.json'
    if not f.exists(): return
    K = json.loads(f.read_text()); 撤 = set(K.get('撤', [])); 名 = lambda q: q.get('pic', '').split('/')[-1]; J['wide'][:] = [q for q in J['wide'] if 名(q) not in 撤 and not (q.get('with', '').split('/')[-1] in 撤)]
    for q in J['wide']:
        if K.get('挪', {}).get(名(q)): q['at'] = [q['at'][0] + K['挪'][名(q)], q['at'][1]]      # 旧件只挪左右
    for q in K['件']:
        p = 'res://planets/../art/sand_town/前景/镇上新/'; e = {k: v for k, v in q.items() if k not in ('图', '傍晚')} | dict(pic=p + q['图'], look='new'); J['wide'].append(e)
        if q.get('傍晚'): J['wide'].append(dict(layer=q['layer'] + '_晚', pic=p + q['傍晚'], at=q['at'], size=q['size'], over=q['over'], look='new', eve=True, **{'with': e['pic']}))
def 屏(i, 时段='noon', 新=False, 镜=None):
    x, y = Z.路[i] if isinstance(i, int) else i; V, P, G = 本
    try: y = M.snap(P, x, y)
    except AssertionError: y = round(y)
    q = dict(脚=[x, y], 时段=时段); cx, cy = 镜 or L.镜(V, G, x, y); old = sys.argv; sys.argv = ['town_map.py', '屏', str(cx), str(cy), '/dev/null', '--newlook', '--时段', 时段]
    try:
        t = L.R / 'tools/town_map.py'; m = types.ModuleType('镇图'); m.__file__ = str(t); exec(L.码(t), m.__dict__); 新 and 摆(m.J); 天光 = m.world; m.world = lambda t, x_, y_: 天光(t, x_, y_) if x_ < cx + 500 and x_ + t.width > cx - 20 and y_ < cy + 290 and y_ + t.height > cy - 20 else t; 原, 贴 = m.wides, m.put; r = {}; 件 = []
        def 前(im, slots, open_):
            if not slots or slots[0][0] != '最前': return 原(im, slots, open_)
            if slots == [['最前', 0]]: r['空'] = im.copy(); a, u, v = L.人(m, q, P); c = Image.fromarray(a); c = m.dim(c, m.WORLD) if 时段 == 'evening' else c; im.alpha_composite(c, (int(u - m.X0), int(v - m.Y0))); r['无'] = im.copy(); r['只'] = Image.new('RGBA', im.size)
            原图 = Image.open
            def 开(p, *a, **k): 件.append([Path(str(p)).name, None]); return 原图(p, *a, **k)
            def 放(im_, t, x_, y_, add=False): 件 and 件[-1].__setitem__(1, [x_ + m.X0 - cx, y_ + m.Y0 - cy, *t.size]); 贴(r['只'], t, x_, y_, add); return 贴(im_, t, x_, y_, add)
            Image.open, m.put = 开, 放
            try: 原(im, slots, open_)
            finally: Image.open, m.put = 原图, 贴
        m.wides = 前; dx, dy = cx - m.X0, cy - m.Y0; 切 = lambda a: a.crop((dx, dy, dx + 480, dy + 270)); 全 = 切(m.whole(False)).convert('RGB')
        o = {k: np.array(切(v)) for k, v in r.items()}; 人 = (o['空'] != o['无']).any(-1); 件 = [(n, b) for n, b in 件 if b and b[0] < 480 and b[0] + b[2] > 0 and b[1] < 270 and b[1] + b[3] > 0]
        return dict(全=全, 只=o['只'], 无=o['无'], 人=人, 件=件, 镜=(cx, cy), 脚=(x, y))
    finally: sys.argv = old
def 量(r):
    a = r['只']; m = a[..., 3] > 127; n = int(m.sum()); l = a[..., :3].astype(float) @ (.299, .587, .114); 平 = 0.
    if n > 400: s = ND.uniform_filter(l, 9); v = ND.uniform_filter(l * l, 9) - s * s; 内 = ND.binary_erosion(m, iterations=5); 平 = float((v[内] < 6).mean()) if 内.sum() > 300 else 0.
    b, k = ND.label(m); 高 = max([s[0].stop - s[0].start for s in ND.find_objects(b)] or [0]); return m, dict(占=n / m.size, 平=平, 高=高, 挡人=float((m & r['人']).sum() / max(r['人'].sum(), 1)), 件=[x for x, _ in r['件'] if '傍晚' not in x])
if __name__ == '__main__' and '普查' in 命:
    新 = '新' in 命; 段 = [int(k) for k in 命 if k.isdigit()] or [0, 53]; 出 = 夹 / '看'; 出.mkdir(parents=True, exist_ok=True); 名 = 出 / f"普查_{'改后' if 新 else '改前'}"; 接 = 段[0] > 0; o = Image.open(f'{名}.png') if 接 else Image.new('RGB', (6 * 324, 9 * 202), (30, 26, 22)); d = ImageDraw.Draw(o); 表 = json.loads(Path(f'{名}.json').read_text())[:段[0]] if 接 else []
    for i in range(段[0], min(段[1], 53)):
        r = 屏(i, 新=新); m, q = 量(r); 表.append(q | dict(脚=list(r['脚']), 镜=list(r['镜']))); b = np.full((270, 480, 3), (196, 180, 158), np.uint8); 人 = r['人']; b[人] = (214, 96, 70); b[m] = r['只'][m][:, :3]; 边 = 人 & ~ND.binary_erosion(人); b[边 & m] = (255, 60, 60); im = Image.fromarray(b).resize((320, 180), Image.BOX); x, y = i % 6 * 324, i // 6 * 202
        o.paste(im, (x, y + 18)); d.text((x + 3, y + 2), f"{i}  占{q['占']:.0%} 平{q['平']:.0%} 高{q['高']} 挡{q['挡人']:.0%}", font=字(12), fill='white'); r['全'].save(出.parent / '看' / f"_{'新' if 新 else '旧'}_{i:02}.png")
    o.save(f'{名}.png'); Path(f'{名}.json').write_text(json.dumps(表, ensure_ascii=False)); [print(i, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in 表[i].items() if k != '镜'}) for i in range(段[0], len(表))]
