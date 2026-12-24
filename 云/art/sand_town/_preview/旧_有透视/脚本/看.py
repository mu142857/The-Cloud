"""看.py <id> [倍数]：把一栋的几层叠起来出放大检查图到 _preview/看_<id>.png（左：前墙在；右：前墙淡掉）。"""
import json, sys; from PIL import Image; from pathlib import Path
OUT = Path(__file__).resolve().parents[2] / 'art' / 'sand_town'
def stack(id, wall=True, props=True, front=True, ground=True, bg=(190, 120, 92, 255)):
    d = OUT / id; J = json.loads((d / f'{id}.json').read_text()); im = Image.new('RGBA', (J['w'], J['h']), (0, 0, 0, 0)); o = lambda n: Image.open(d / f'{n}.png')
    if ground: im.alpha_composite(o('地面'))
    for n in ('屋身', '室内') + (('前墙',) if wall else ()): im.alpha_composite(o(n))
    if props:
        for p in J['props']:
            s = Image.open(d / '小件' / f"{p['id']}_影.png"); put(im, s, p['x'], p['foot'] - 11); put(im, Image.open(d / '小件' / f"{p['id']}.png"), p['x'], p['y'])
    if front and (d / '前景.png').exists() and '前景' in [q.stem for q in d.glob('*.png')]: im.alpha_composite(o('前景'))
    return im, J
def put(im, s, x, y):
    x, y = int(x), int(y); c = s.crop((max(0, -x), max(0, -y), min(s.width, im.width - x), min(s.height, im.height - y)))
    if c.width > 0 and c.height > 0: im.alpha_composite(c, (max(0, x), max(0, y)))
if __name__ == '__main__':
    id = sys.argv[1]; k = int(sys.argv[2]) if len(sys.argv) > 2 else 3; a, J = stack(id); b, _ = stack(id, wall=False, props=False, front=False); W = a.width + b.width + 6
    im = Image.new('RGBA', (W, a.height), (226, 214, 200, 255)); im.paste((190, 120, 92, 255), (0, J['base'] - 14, W, a.height)); im.alpha_composite(a); im.alpha_composite(b, (a.width + 6, 0)); im.resize((W * k, a.height * k), 0).save(OUT / '_preview' / f'看_{id}.png')
