"""凉沟前景的看图：拍(镇x,镇y,晚,模) 模= '全' | '只'（只有前景，透明底）| '无'（拿掉前景）。待画的新前景在 前景新/位置.json，有就摆进去（新=False 不摆）。
  python3 -W ignore -B 看前景.py 普查 [新] [起 止]      48 屏前景单独排一张，量每屏。一次跑十几屏（0 16、16 32、32 48），接着上一段画"""
import sys; from pathlib import Path; 命 = sys.argv[1:]; sys.argv = ['x']; import 看黑道 as K, builtins, json, numpy as np; from PIL import Image, ImageDraw, ImageFont
S = K.K; D = K.D; R = S.R; 夹 = D.SRC / '前景新'; 站 = [tuple(p) for p in json.loads((D.SRC / '重复的/站.json').read_text())]; 字 = lambda n: ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', n)
改 = [('_c = {}\n', '_c = {}\nclass _图:\n    def open(p):\n        for k, v in _换.items():\n            if str(p).endswith(k[6:]): return v.copy()\n        if str(p).endswith("近岸_沟底.png") and _换: return _岸.copy()\n        return _真.open(p)\n_真, Image_ = Image, Image\n'),
     ('FRONT = {', '_改前(G)\nFRONT = {'), ('add(501, lambda im: eyes(im, True))', 'add(502, lambda im: eyes(im, True))'),
     ('    for z in sorted(L):\n        for f in L[z]: f(im)\n    return im.convert("RGB")', '    if _模 == "只": im = new()\n    for z in sorted(L):\n        if (_模 == "只" and not 500 <= z < 502) or (_模 == "无" and 500 <= z < 502): continue\n        for f in L[z]: f(im)\n    return im if _模 == "只" else im.convert("RGB")')]
def 拍(x, y, 晚=False, 模='全', 新=True, 净=False, **k):
    if S._新 is None: K.备()
    def 码(t):
        s = t.read_text()
        for a, b in 改[1:]: assert s.count(a) == 1, a; s = s.replace(a, b)
        a = '_c = {}\n'; assert s.count(a) == 1; s = s.replace(a, 改[0][1]).replace('Image.open(ROOT /', '_图.open(ROOT /'); return compile(s, str(t), 'exec')
    岸 = Image.open(D.OUT / '沟底/8c_近岸.png'); g = Image.open(R / 'art/newlook/lianggou/近岸_沟底.png').convert('RGBA'); builtins._岸 = 岸.crop((0, 2248 - 2080, g.width, 2248 - 2080 + g.height)).convert('RGBA'); builtins._换 = S._新; builtins._模 = 模; builtins._改前 = lambda G: 摆(G) if 新 else None
    if x - 5440 < 940 and y < -1300: k['多'] = ('--掀', '0')
    原, S.K.W.码 = S.K.W.码, 码; 转, Image.Image.convert = Image.Image.convert, (lambda s, m='RGB', *a, _o=Image.Image.convert, **q: s.copy() if 模 == '只' and m == 'RGB' and s.mode == 'RGBA' and s.size == (480, 270) else _o(s, m, *a, **q))
    try: return S.K.拍(x, y, 晚=晚, 旧=True, 净=净 or 模 == '只', **k)
    finally: S.K.W.码 = 原; Image.Image.convert = 转
def 摆(G):
    f = 夹 / '位置.json'
    if not f.exists(): return
    J = json.loads(f.read_text()); G['front'][:] = [q for q in G['front'] if q['n'] not in J.get('撤', [])]
    for q in J['件']: G['front'].append(dict(q, pic='res://planets/../art/sand_town/凉沟/前景新/' + q['图']))
人形 = None
def 量(p, 晚=False, 新=True):
    a = np.array(拍(*p, 晚=晚, 模='只', 新=新)); m = a[..., 3] > 127; n = int(m.sum()); 全, 无 = (np.array(拍(*p, 晚=晚, 模=t, 新=新)).astype(int) for t in ('无', '无')); 净 = np.array(拍(*p, 晚=晚, 模='无', 新=新, 净=True)).astype(int); 人 = (无 != 净).any(-1)
    return a, m, 人, dict(占=n / m.size, 挡人=float((m & 人).sum() / max(人.sum(), 1)))
if __name__ == '__main__' and '普查' in 命:
    from scipy import ndimage as ND
    新 = '新' in 命; 段 = [int(k) for k in 命 if k.isdigit()] or [0, 48]; 出 = 夹 / '看'; 出.mkdir(parents=True, exist_ok=True); 名 = 出 / f"普查_{'改后' if 新 else '改前'}"; 接 = 段[0] > 0; o = Image.open(f'{名}.png') if 接 else Image.new('RGB', (6 * 324, 8 * 202), (30, 26, 22)); d = ImageDraw.Draw(o); 表 = json.loads(Path(f'{名}.json').read_text())[:段[0]] if 接 else []
    for i, p in list(enumerate(站))[slice(*段)]:
        a, m, 人, q = 量(p, 新=新); b = np.full((270, 480, 3), (196, 180, 158), np.uint8); b[人] = (214, 96, 70); b[m] = a[m][:, :3]; 边 = 人 & ~ND.binary_erosion(人); b[边 & m] = (255, 60, 60)
        L = a[..., :3].astype(float) @ (.299, .587, .114); 平 = 0.
        if m.sum() > 400: s = ND.uniform_filter(L, 9); v = ND.uniform_filter(L * L, 9) - s * s; 内 = ND.binary_erosion(m, iterations=5); 平 = float((v[内] < 6).mean()) if 内.sum() > 300 else 0.
        lab, k = ND.label(m); 高 = max([s[0].stop - s[0].start for s in ND.find_objects(lab)] or [0]); q |= dict(平=平, 高=高); 表.append(q)
        im = Image.fromarray(b).resize((320, 180), Image.BOX); x, y = i % 6 * 324, i // 6 * 202; o.paste(im, (x, y + 18)); d.text((x + 3, y + 2), f"{i}  占{q['占']:.0%} 平{平:.0%} 高{高} 挡{q['挡人']:.0%}", font=字(12), fill='white')
    o.save(f'{名}.png'); Path(f'{名}.json').write_text(json.dumps(表, ensure_ascii=False)); print(o.size)
    for i, q in enumerate(表): print(i, 站[i], {k: round(v, 2) for k, v in q.items()})
