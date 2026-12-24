"""把九栋放回「槐树下」整块里看：外面一张、前墙淡掉一张、黑影对照一张。位置和人读 cloud_steam 的 walk.json / world.json。
底图优先用 sand-land 画的 art/sand_town/槐树下/，还没有的层先用 cloud_steam 里的色块。没画完的房子也先用色块。"""
import json, sys; from PIL import Image, ImageDraw; from pathlib import Path
from 看 import put
R = Path(__file__).resolve().parents[3]; ART = R / '云/art'; ST = ART / 'sand_town'; PH = R / 'cloud_steam/art/areas/sand_huaishu'; NEW = ST / '槐树下'; PRE = ST / '_preview'
WK = json.loads((PH / 'walk.json').read_text()); FOLK = [p for p in json.loads((R / 'cloud_steam/data/world.json').read_text())['people'] if p.get('area') == 'sand_huaishu'] if 'people' in json.loads((R / 'cloud_steam/data/world.json').read_text()) else []
def walk_(o):
    if isinstance(o, dict):
        if o.get('area') == 'sand_huaishu' and 'who' in o: yield o
        for v in o.values(): yield from walk_(v)
    elif isinstance(o, list):
        for v in o: yield from walk_(v)
FOLK = list(walk_(json.loads((R / 'cloud_steam/data/world.json').read_text()))); IDS = [h['id'] for h in WK['houses']]
def lay(n): p = NEW / f'{n}.png'; return Image.open(p if p.exists() else PH / f'{n}.png').convert('RGBA')
def hs(id, n):
    d = ST / id if (ST / id / f'{id}.json').exists() else PH / 'houses' / id; p = d / f'{n}.png'; return Image.open(p).convert('RGBA') if p.exists() else None
def prop(n):
    for p in (ST / '小物件' / f'{n}.png', NEW / 'props' / f'{n}.png', PH / 'props' / f'{n}.png'):
        if p.exists(): return Image.open(p).convert('RGBA')
def man(im, f, dy=0):
    d = ART / 'characters' / f['who']; J = json.loads((d / f"{f['who']}.json").read_text()); w, h = J['frame']; ax, ay = J['anchor']; q = Image.open(d / f"{f['who']}.png").convert('RGBA').crop((0, 0, w, h))
    if f.get('facing', 1) < 0: q = q.transpose(Image.FLIP_LEFT_RIGHT); ax = w - 1 - ax
    put(im, q, f['at'] - ax, f['y'] - ay + dy)
def octo(im, x, y, dy=0): q = Image.open(ART / 'characters/octo/octo.png').convert('RGBA').crop((0, 0, 96, 80)); put(im, q, x - 48, y - 60 + dy)
def street(wall=True, folk=True, octos=(), up=34):       # up：上街的屋顶伸出 540 的上沿，往上多留一截
    W, H = WK['size']; im = Image.new('RGBA', (W, H + up)); sky = lay('sky'); [put(im, sky.crop((0, 0, 1, sky.height)).resize((W, 270)), 0, 0)]; im.paste(sky.crop((0, sky.height - 1, 1, sky.height)).resize((W, H + up - 270)), (0, 270)); pl = lay('plain'); [put(im, pl, x, up) for x in range(0, W, pl.width)]
    for n in ('cliff', 'upper', 'lower', 'main'): put(im, lay(n), 0, up)
    at = lambda h: (h['at'][0], h['at'][1] + up); P = {p['id']: p for p in WK['props']}; ph = lambda p: put(im, prop(p['id']), p['at'][0], foot(p) - prop(p['id']).height + up)
    for h in WK['houses']: [put(im, hs(h['id'], n), *at(h)) for n in ('屋身', '室内')]; L = hs(h['id'], '漏光'); L and put(im, L, *at(h))
    for p in WK['props']:
        if p.get('house'): ph(p)
    for f in FOLK if folk else (): f.get('house') and man(im, f, up)
    if wall: [put(im, hs(h['id'], '前墙'), *at(h)) for h in WK['houses']]
    for p in WK['props']:
        if not p.get('house') and (wall or not p.get('fades')): ph(p)
    for f in FOLK if folk else (): (not f.get('house') and (wall or not f.get('fades'))) and man(im, f, up)
    for x, y in octos: octo(im, x, y, up)
    if wall: [put(im, hs(h['id'], '前景'), *at(h)) for h in WK['houses'] if hs(h['id'], '前景')]
    return im
D_ = {p['id']: p for p in json.loads((R / '云/docs/砂岩星球/槐树下.json').read_text())['props']}
def foot(p): return round(D_[p['id']]['foot']) if p['id'] in D_ else p['at'][1] + Image.open(PH / 'props' / f"{p['id']}.png").height
def shades():                                            # 黑影：九栋排一排，同一条地面线
    q = [(i, hs(i, '屋身'), hs(i, '前墙'), hs(i, '前景')) for i in IDS]; W = sum(a.width + 6 for _, a, *_ in q); H = max(a.height for _, a, *_ in q); im = Image.new('RGBA', (W, H * 2 + 12), (222, 214, 204, 255)); x = 3
    for i, *ls in q:
        t = Image.new('RGBA', ls[0].size); [t.alpha_composite(l) for l in [ls[0], hs(i, '室内'), *ls[1:]] if l]; k = Image.new('RGBA', t.size, (58, 44, 50, 255)); k.putalpha(t.getchannel('A')); im.alpha_composite(k, (x, H - t.height)); im.alpha_composite(t, (x, H * 2 + 6 - t.height)); x += t.width + 6
    return im
def save(im, n, k=2): im.save(PRE / f'{n}.png'); im.resize((im.width * k, im.height * k), 0).save(PRE / f'{n}_{k}倍.png')
if __name__ == '__main__':
    OC = [(120, 306), (400, 284), (690, 272), (972, 240)]; save(street(octos=OC if '章鱼' in sys.argv else ()), '槐树下_外面'); save(street(False), '槐树下_屋里'); save(shades(), '九栋黑影')
