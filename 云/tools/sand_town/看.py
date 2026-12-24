"""看.py <id> [倍数]：把一栋的几层叠起来出放大检查图到 _preview/看_<id>.png（上：前墙在；下：前墙淡掉）。"""
import json, sys; from PIL import Image; from pathlib import Path
OUT = Path(__file__).resolve().parents[2] / 'art' / 'sand_town'
def put(im, s, x, y):
    x, y = int(x), int(y)
    if x >= im.width or y >= im.height or x + s.width <= 0 or y + s.height <= 0: return
    c = s.crop((max(0, -x), max(0, -y), min(s.width, im.width - x), min(s.height, im.height - y)))
    if c.width > 0 and c.height > 0: im.alpha_composite(c, (max(0, x), max(0, y)))
def draw(im, id, ox, oy, wall=True, props=True, mid=None):      # (ox, oy) = 图左上角放哪；mid() 在小件之前画（屋里的人）
    d = OUT / id; J = json.loads((d / f'{id}.json').read_text()); o = lambda n: Image.open(d / f'{n}.png')
    [put(im, o(n), ox, oy) for n in ('屋身', '室内') + (('前墙',) if wall else ())]
    if mid: mid()
    P = [p for p in J['props'] if props and (wall or not p['fade'])]
    for p in P:
        if 'wall' in p and wall: put(im, o(f"小件/{p['id']}_墙影"), ox + p['wall'][0], oy + p['wall'][1])
    for p in P:
        if (d / '小件' / f"{p['id']}_影.png").exists(): put(im, o(f"小件/{p['id']}_影"), ox + p['x'], oy + p['foot'])
        put(im, o(f"小件/{p['id']}"), ox + p['x'], oy + p['y'])
    if (d / '前景.png').exists(): put(im, o('前景'), ox, oy)
    return J
if __name__ == '__main__':
    id = sys.argv[1]; k = int(sys.argv[2]) if len(sys.argv) > 2 else 4; J = json.loads((OUT / id / f'{id}.json').read_text()); m = 24; w, h = J['w'] + 2 * m, J['h'] + 44; im = Image.new('RGBA', (w, h * 2), (226, 224, 218, 255))
    for i, wl in enumerate((True, False)): im.paste((176, 122, 98, 255), (0, h * i + 38 + J['base'], w, h * (i + 1))); draw(im, id, m, h * i + 38, wl)
    im.resize((w * k, h * 2 * k), 0).save(OUT / '_preview' / f'看_{id}.png')
