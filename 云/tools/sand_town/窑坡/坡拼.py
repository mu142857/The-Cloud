"""把陶瓦镇的几块拼起来看（镇子坐标）。谁有正式图用谁的：我的 → sand-land 的 art/sand_town/<块名>/ → cloud_steam 里现在的图。
坡拼.py → _preview/ 的 窑坡_外面、窑坡_屋里（各带 2 倍）、窑坡_定调_4倍、车马店_外面/屋里。"""
import json, sys; from pathlib import Path; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
from PIL import Image; from 看 import put
R = HERE.parents[3]; ST = R / '云/art/sand_town'; AR = R / 'cloud_steam/art/areas'; CH = R / '云/art/characters'; PRE = ST / '_preview'; LANDN = {'sand_huaishu': '槐树下'}; AT = dict(sand_zhenxi=(0, 460), sand_huaishu=(1960, 460), sand_yaopo=(3400, 190), sand_shaichang=(1960, 190), sand_tukeng=(5060, 680), sand_tu_zhong=(1960, 1000), sand_tu_dong=(3400, 1140)); BL = ['sand_zhenxi', 'sand_huaishu', 'sand_shaichang', 'sand_yaopo', 'sand_tukeng']
WALK = {b: json.loads((AR / b / 'walk.json').read_text()) for b in BL}; FOLK = [f for v in json.loads((R / 'cloud_steam/data/world.json').read_text())['planets']['sand'].items() if v[0] in ('residents', 'patrols') for f in v[1]]
USED = set()
def first(*ps):
    for p in ps:
        if p.exists(): USED.add(str(p.relative_to(R))); return Image.open(p).convert('RGBA')
def layer(b, n):
    if b == 'sand_yaopo' and n == 'lower': return first(ST / '窑坡/lower.png')
    return first(ST / LANDN.get(b, b) / f'{n}.png', ST / '陶瓦镇' / b / f'{n}.png', ST / b / f'{n}.png', AR / b / f'{n}.png')
house = lambda b, i, n: first(ST / i / f'{n}.png') if (ST / i / f'{i}.json').exists() else first(AR / b / 'houses' / i / f'{n}.png')
prop = lambda b, n: first(ST / '小物件' / f'{n}.png', ST / LANDN.get(b, b) / 'props' / f'{n}.png', ST / '陶瓦镇' / b / 'props' / f'{n}.png', ST / '陶瓦镇' / 'props' / f'{n}.png', ST / b / 'props' / f'{n}.png', AR / b / 'props' / f'{n}.png')
def man(im, f, ox, oy):
    d = CH / f['who']; d = d if d.exists() else R / 'cloud_steam/art/patrol' / f['who']; J = json.loads((d / f"{f['who']}.json").read_text()); w, h = J['frame']; ax, ay = J['anchor']; A = J.get('anims', {}); fr = (A.get(f.get('act') or ('sleep' if f.get('kind') == 'rest' else 'idle')) or A.get('idle') or {'frames': [0]})['frames'][0]; S = Image.open(d / f"{f['who']}.png").convert('RGBA'); c = S.width // w; q = S.crop((fr % c * w, fr // c * h, fr % c * w + w, fr // c * h + h))
    if f.get('facing', 1) < 0: q = q.transpose(Image.FLIP_LEFT_RIGHT); ax = w - 1 - ax
    put(im, q, ox + f['at'] - ax, oy + round(f['y']) + 1 - f.get('lift', 0) - ay)
def octo(im, x, y): put(im, Image.open(CH / 'octo/octo.png').convert('RGBA').crop((0, 0, 96, 80)), x - 48, y - 60)
def scene(x0, y0, x1, y1, wall=True, octos=(), folk=True, extra=(), sky=None):
    W, H = x1 - x0, y1 - y0; im = Image.new('RGBA', (W, H)); s = layer('sand_huaishu', 'sky'); im.paste(s.crop((0, 0, 1, 270)).resize((W, H)), (0, 0)); [im.paste(s if k % 2 == 0 else s.transpose(Image.FLIP_LEFT_RIGHT), (480 * k, 0 if sky is None else sky)) for k in range(W // 480 + 1)]; pl = layer('sand_huaishu', 'plain'); [put(im, pl, x, 460 - y0) for x in range(-(x0 % 640), W, 640)]; at = lambda b, p=(0, 0): (AT[b][0] - x0 + round(p[0]), AT[b][1] - y0 + round(p[1]))
    for n in ('cliff', 'upper', 'lower', 'main'):
        for b in [*BL, 'sand_tu_zhong', 'sand_tu_dong']: L = layer(b, n); L and put(im, L, *at(b))
    hs = [(b, h) for b in BL for h in WALK[b]['houses']]; ps = [(b, p) for b in BL for p in WALK[b]['props']]
    for b, h in hs: [put(im, L, *at(b, h['at'])) for n in ('屋身', '室内', '漏光') if (L := house(b, h['id'], n))]
    [put(im, prop(b, p.get('file', p['id'])), *at(b, p['at'])) for b, p in ps if p.get('house')]; [man(im, f, *at(f['area'])) for f in FOLK if folk and f.get('house') and f.get('area') in AT]; [put(im, q, x - x0, y - y0) for q, x, y in extra]
    if wall: [put(im, house(b, h['id'], '前墙'), *at(b, h['at'])) for b, h in hs]
    for b, p in ps:
        if not p.get('house') and (wall or not p.get('fades')): q = prop(b, p.get('file', p['id'])); put(im, q, *at(b, p['at']))
    [man(im, f, *at(f['area'])) for f in FOLK if folk and not f.get('house') and f.get('area') in AT and (wall or not f.get('fades'))]; [octo(im, x - x0, y - y0) for x, y in octos]
    if wall: [put(im, L, *at(b, h['at'])) for b, h in hs if (L := house(b, h['id'], '前景'))]
    return im
def save(im, n, k=2): im.save(PRE / f'{n}.png'); im.resize((im.width * k, im.height * k), 0).save(PRE / f'{n}_{k}倍.png')
if __name__ == '__main__':
    if len(sys.argv) > 5: a = [int(v) for v in sys.argv[1:6]]; q = scene(*a[:4], wall='屋里' not in sys.argv, octos=[(3700, 764), (4060, 689), (4300, 599)] if '章鱼' in sys.argv else ()); q.resize((q.width * a[4], q.height * a[4]), 0).save(sys.argv[-1]); print(*sorted(u for u in USED if 'cloud_steam' in u and 'props' not in u), sep='\n')
    else:
        save(scene(3360, 380, 4560, 920), '窑坡_外面'); save(scene(3360, 380, 4560, 920, wall=False), '窑坡_屋里'); save(scene(4030, 440, 4510, 710), '窑坡_定调', 4); save(scene(990, 690, 1470, 960), '车马店_外面', 4); save(scene(990, 690, 1470, 960, wall=False), '车马店_屋里', 4); print('还在用色块的：', *sorted({u.split('/')[3] + '/' + u.split('/')[-1] for u in USED if 'cloud_steam' in u and 'patrol' not in u}))
