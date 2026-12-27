"""轻重：几件东西她走过去碰一下，旧、新各荡一遍，合成动图（100 毫秒一格，只有碰的那一下，没有风）。算法照 sway.gd 的 _feel、_shift。
  python3 -B 重_图.py 出到哪.gif"""
import json, math, sys; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
S = Path(__file__).resolve().parents[4] / '云/planets'; 重 = json.loads((Path(__file__).resolve().parent / '重.json').read_text())
def 找(v):
    if isinstance(v, dict):
        if isinstance(v.get('hang'), dict) and 'pic' in v: yield v
        for u in v.values(): yield from 找(u)
    elif isinstance(v, list):
        for u in v: yield from 找(u)
有 = {Path(v['pic']).stem: v for f in ('sand_jing', 'sand_ji', 'sand_lg', 'sand_new') for v in 找(json.loads((S / f'data/maps/{f}.json').read_text()))}
def 荡(b, P, 新):
    软 = b['kind'] in ('布', '草'); w = math.tau / (P * (.55 if 软 else .7)); m = min(max(b['long'] * (.14 if 软 else .09), 1.5), 7 if 软 else 5); z = .2 if 软 else .11; 起 = 0
    if '期' in 新: w = math.tau / 新['期']; m = 新['碰']; z = 新['阻']; 起 = 新['起']
    x = v = 0.; 欠 = m * w; 剩 = max(起 * 2, 1 / 60); 出 = []
    for i in range(60 * 9):
        if i >= 30 and 剩 > 0: k = min(1 / 60 / 剩, 1); v += 欠 * k; 欠 *= 1 - k; 剩 -= 1 / 60
        v -= (w * w * x + 2 * z * w * v) / 60; x += v / 60
        if i >= 40 and 剩 <= 0 and abs(x) < .15 and abs(v) < .15 * w: x = v = 0.
        if i % 6 == 0: 出.append(x)
    return 出
要 = [('秋千_动', 0), ('摊_伞_大_动', 0), ('面铺布幌_动', 0), ('皮货棚_动', 2), ('摊_卖罐子的_货_动', 0), ('摊_伞_小_动', 2), ('窖拱_动', 1), ('摊_灯笼_动', 6)]
字 = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 13); 列 = []; X = 10
for n, i in 要:
    v = 有[n]; b = v['hang']['bits'][i]; im = Image.open(S / v['pic'].replace('res://planets/', '')).convert('RGBA'); c = b['cell']; p = im.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])); P = b.get('period', v['hang']['period'])
    新 = {**重.get(n, {}).get('全', {}), **重.get(n, {}).get(str(i), {})}; 列.append((n, X, p, b, 荡(b, P, {}), 荡(b, P, 新), 新)); X += max(c[2], 40) + 24
张 = []
for f in range(90):
    画 = Image.new('RGB', (X * 2, 480), (150, 104, 82)); d = ImageDraw.Draw(画)
    for n, x, p, b, 旧, 新, q in 列:
        for r, a in enumerate((旧[f], 新[f])):
            小 = Image.new('RGBA', (p.width + 16, p.height)); 软 = b['kind'] in ('布', '草')
            for j in range(p.height):
                w = min(max((j - b['hold']) / max(b['long'], 1), 0), 1); 小.paste(p.crop((0, j, p.width, j + 1)), (8 + math.floor(a * (w ** 1.3 if 软 else w) + .5), j))
            小 = 小.resize((小.width * 2, 小.height * 2), 0); 画.paste(小, (x * 2 - 16, 24 + r * 230), 小)
        d.text((x * 2 - 10, 4), n.replace('_动', '').replace('摊_', '') + ' ' + q.get('料', ''), fill='white', font=字)
    d.text((4, 214), '上：现在　下：改后　　第 %.1f 秒（0.5 秒时碰一下）' % (f / 10), fill='white', font=字); 张.append(画)
张[0].save(sys.argv[1], save_all=True, append_images=张[1:], duration=100, loop=0); 张[int(sys.argv[2]) if len(sys.argv) > 2 else 12].save(sys.argv[1].replace('.gif', '_一格.png'))
