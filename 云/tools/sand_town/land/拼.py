"""把所有层、已有的房子、人、章鱼按游戏里的顺序叠起来看。拼.py → _preview/ 的 整图.png、定调图_4倍.png …
房子：art/sand_town/<id>/ 有正式图就用，没有就用 cloud_steam 里现在的色块。"""
import sys; from 浮雕 import *; from 看 import put
AREA = CLOUD.parent / 'cloud_steam' / 'art' / 'areas' / 'sand_huaishu'; WALK = json.loads((AREA / 'walk.json').read_text()); L_ = {}
def lay(n): return L_.setdefault(n, Image.open(LAND / f'{n}.png').convert('RGBA'))
MINE = {p['id'] for p in D_['props'] if p.get('front_of') is None and p['at'] in ('street', 'roof', 'under', 'upper')}
FR = dict(octo=(96, 80, 48, 60), sand_niu=(100, 68, 50, 63)); SH = {}
def person(im, n, x, y, fr=0, flip=False, sh=True):
    w, h, ax, ay = FR.get(n, (80, 68, 36, 63)); a = SH.setdefault(n, Image.open(CLOUD / 'art' / 'characters' / n / f'{n}.png').convert('RGBA')); c = a.width // w; q = a.crop((fr % c * w, fr // c * h, fr % c * w + w, fr // c * h + h)); ax = w - 1 - ax if flip else ax; q = q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q; bb = q.getbbox()
    if sh: put(im, shadow(np.array(q.crop((bb[0], bb[1], bb[2], ay + 1)))), round(x) - ax + bb[0], round(y))
    put(im, q, round(x) - ax, round(y) - ay)
FOLK = [('sand_piaojie', 104, 180, 0, True), ('sand_yange', 358, 284, 0, False), ('sand_dakeng', 280, 400, 0, False), ('sand_erkeng', 340, 400, 0, True), ('sand_porter', 464, 400, 0, False), ('sand_counter', 516, 398, 0, True), ('sand_kid', 896, 399, 0, False), ('sand_niu', 1144, 399, 0, False), ('sand_dunzi', 1224, 400, 0, True)]
def house(im, h, wall=True, only=None):
    i = h['id']; r = next(q for q in D_['rooms'] if q['id'] == i); d = OUT / i; jf = d / f'{i}.json'
    J = json.loads(jf.read_text()) if jf.exists() and (d / '前墙.png').exists() else None
    if J: x, y = r['rect'][0] - J['x0'], r['rect'][1] + r['rect'][3] - J['base']; o = lambda n: Image.open(d / f'{n}.png').convert('RGBA')
    else: x, y = h['at']; o = lambda n: Image.open(AREA / 'houses' / i / f'{n}.png').convert('RGBA')
    for n in (('前景',) if only and (d / '前景.png').exists() else () if only else ('屋身', '室内') + (('前墙',) if wall else ())): put(im, o(n), x, y)
def props(im, zone=None):
    for p in WALK['props']:
        if p.get('house'): continue
        n = p['id']; mine = n in MINE and (PROPS / f'{n}.png').exists(); f = PROPS if mine else HP if (HP := OUT / '小物件', (HP / f'{n}.png').exists())[1] else AREA / 'props'; q = Image.open(f / f'{n}.png').convert('RGBA'); x, y = p['at']; w = next((k['w'], k['h'], k['x'], k['foot']) for k in D_['props'] if k['id'] == n) if n in MINE else None
        if mine and w: y = y + w[1] - q.height; x = round(x + (w[0] - q.width) / 2)
        if (f / f'{n}_影.png').exists(): put(im, Image.open(f / f'{n}_影.png').convert('RGBA'), x, y + (0 if not mine else 0))
        put(im, q, x, y)
def world(folk=FOLK, octo=(), walls=True, houses=True, bg=True, prop=True):
    im = Image.new('RGBA', (GW, GH))
    for n in ('cliff', 'upper', 'lower', 'main'):
        if (LAND / f'{n}.png').exists(): im.alpha_composite(lay(n))
    if houses: [house(im, h, walls) for h in WALK['houses']]
    if prop: props(im)
    [person(im, *f) for f in folk]; [person(im, 'octo', *o) for o in octo]
    if houses and walls: [house(im, h, only='前景') for h in WALK['houses']]
    return im
def view(cx, cy, w, frontlay=True):
    im = Image.new('RGBA', (480, 270)); im.alpha_composite(lay('sky')); p = lay('plain'); ox = -round(cx * .12) % p.width - p.width
    for k in range(3): put(im, p, ox + k * p.width, -cy)
    put(im, w, -cx, -cy)
    if frontlay and cy < 215: put(im, lay('front'), -round(cx * 1.25), -cy)
    return im
def big(w):                                             # 整块一张：天和远处按中间的镜头铺
    im = Image.new('RGBA', (GW, GH)); s = lay('sky'); [im.paste(s if k != 1 else s.transpose(Image.FLIP_LEFT_RIGHT), (480 * k, 0)) for k in range(3)]; p = lay('plain'); [put(im, p, 640 * k - 60, 0) for k in range(3)]; im.alpha_composite(w); return im
def up(im, k, n): im.resize((im.width * k, im.height * k), 0).save(PREV / f'{n}.png')
OCTO = [(700, 272, 0, True, False), (1106, 399, 0, True, True), (520, 180, 0, False, True), (690, 507, 1, False, True), (300, 512, 0, False, True), (1290, 511, 0, True, True)]
if __name__ == '__main__':
    w = world(octo=OCTO); b = big(w); b.save(PREV / '整图.png')
    for n, cx, cy in (('1街西', 0, 197), ('2树下', 330, 197), ('3泥场', 940, 197), ('4上街', 170, 0), ('5晒场', 930, 0), ('6水道', 60, 270), ('7泥窖', 560, 270), ('8旧土洞', 960, 270)): up(view(cx, cy, w), 4, f'屏_{n}')
    up(view(330, 197, w), 4, '定调图_4倍')
