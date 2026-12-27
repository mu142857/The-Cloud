"""街后头那几层（["cliff",1]，跟着地走的）按世界坐标连成一条，看新旧房子像不像一拨人画的。 python3 -B 连图.py 输出.png [晚] [原来]"""
from 看后排 import *
def 连(新=True, 晚=False, x0=6220, x1=9640, y0=60, y1=360):
    J = json.loads((K.W.R / 'data/maps/sand_jing.json').read_text())['wide']; 新 and 换新(J); o = Image.new('RGBA', (x1 - x0, y1 - y0), (196, 112, 92, 255) if 晚 else (240, 200, 174, 255))
    for w in J:
        if w.get('over') != ['cliff', 1] or '/新/集/' not in w['pic'] and '待审' not in w['pic'] or w.get('cells') or not x0 - 700 < w['at'][0] < x1: continue
        if w.get('when') and ('evening' if 晚 else 'noon') not in str(w['when']): continue
        p = w['pic'].replace('res://planets/', ''); p = (K.W.R / p).resolve() if not p.startswith('../') else (K.W.R / p).resolve(); a = np.array(Image.open(p).convert('RGBA')).astype(float)
        if 晚: a[..., :3] *= w.get('dusk', [1, 1, 1])
        a = Image.fromarray(a.astype(np.uint8)); t = Image.new('RGBA', o.size); t.paste(a, (w['at'][0] - x0, w['at'][1] - y0)); o = Image.alpha_composite(o, t)
    return o.convert('RGB')
if __name__ == '__main__':
    a = 连('原来' not in B, '晚' in B); n = 4; w = -(-a.width // n); o = Image.new('RGB', (w * 2, n * (a.height * 2 + 8)), (60, 30, 30))
    for i in range(n): c = a.crop((i * w, 0, min((i + 1) * w, a.width), a.height)); o.paste(c.resize((c.width * 2, c.height * 2), 0), (0, i * (a.height * 2 + 8)))
    o.save(B[0])
