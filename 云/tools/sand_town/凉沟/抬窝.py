"""姥姥家桥头那根藤的鸟窝抬高 40 格，不盖她的帽子和脸；连同 sand-air 的「沟顶长叶」并成一份。python3 -B 抬窝.py 出到哪儿（出 前藤.png、前藤.json）
从藤中间一段光杆子里剪掉 40 行，剪口挑接得最顺的一处。图照 主次再看/沟/前藤.png，表照同一个夹里的底稿 前藤_底.json（两根老藤的 most、fan 是我调的）。— sand-touch"""
import sys, json, numpy as np; from pathlib import Path; from PIL import Image
S = Path(__file__).resolve().parents[3] / 'art/sand_town/主次再看/沟'; 出 = Path(sys.argv[1]); 抬 = 40
a = np.array(Image.open(S / '前藤.png').convert('RGBA')); d = json.loads((出 / '前藤_底.json').read_text())
v = next(q for q in d['vines'] if q['name'] == '鸟窝'); x, y, w, h = v['cell']; c = a[y:y + h, x:x + w]
def 差(r):                                                          # 上头第 r-1 行后面接第 r+抬 行：和原来接的那行比，差多少
    p, q = c[r - 1].astype(int), c[r + 抬 - 1].astype(int)
    if (c[r - 12:r + 抬 + 12, :, 3] > 0).sum(1).max() > 9: return 1e9      # 有叶子的地方不剪
    return np.abs(p - q).sum()
r = min(range(140, 700), key=差); print('剪第', r, '行起，接口差', 差(r)); n = np.zeros_like(c); n[:h - 抬] = np.concatenate([c[:r], c[r + 抬:]]); a[y:y + h, x:x + w] = n
v['cell'] = [x, y, w, h - 抬]; 顶 = v['at'][1] - v['hold']; mid, half = [], []
for i in range((h - 抬 + 顶) // 24 + 1):
    k = min(max(i * 24 - 顶, 0), h - 抬 - 1); s = np.nonzero(n[max(k - 12, 0):k + 12, :, 3].any(0))[0]; mid.append(int(round((s.min() + s.max()) / 2)) + v['at'][0] if len(s) else mid[-1]); half.append(int(round((s.max() - s.min()) / 2)) if len(s) else half[-1])
v['mid'], v['half'] = mid, half; v['tall'] = 72; v['straw'] = [[52, h - 抬 - 16], [84, h - 抬 - 15]]      # tall：窝底到不了她身上，帽子顶擦着细草梢就算碰着；straw：荡开的时候从窝沿掉下来的两根细草，从格子里这两点出来
叶 = json.loads((S / '件_沟顶长叶.json').read_text())
if not any(q['name'] == 叶['name'] for q in d['vines']): d['vines'].append(叶)
Image.fromarray(a).save(出 / '前藤.png'); (出 / '前藤.json').write_text(json.dumps(d, ensure_ascii=False)); print(len(mid), len(d['vines']), v['at'], v['cell'])
