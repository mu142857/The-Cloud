"""按玩家的镜头拼一屏（480×270）。坐标一律用「镇子坐标」：槐树下那块的左上角 = (0,0)，和 cloud_steam/data/maps/sand.json 一样。
  from 屏 import *；shot(px, py, new=清单).save(...)。new=清单.json 里的条目；没有就是现在游戏里的样子。只读 cloud_steam 的图。"""
import json, sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; ST = ROOT / 'cloud_steam'; AR = ST / 'art/areas'
OUT = ROOT / '云/art/sand_town/小东西'; LOG = ROOT / '云/docs/一百遍'
M = json.loads((ST / 'data/maps/sand.json').read_text()); PL = json.loads((ST / 'data/world.json').read_text())['planets']['sand']
B = {b['id']: dict(id=b['id'], x=b['at'][0], y=b['at'][1], w=json.loads((AR / b['id'] / 'walk.json').read_text())) for b in M['blocks'] if not b['id'].startswith(('sand_qu', 'sand_ji', 'sand_ganji'))}
FOOT = (200, 203); _c = {}
def pic(p):
    if p not in _c: _c[p] = Image.open(p).convert('RGBA') if Path(p).exists() else None
    return _c[p]
def newest(b, n):                                        # 地形会话交了新图、还没接进游戏的，用新的那张
    a, q = AR / b / f'{n}.png', ROOT / '云/art/sand_town' / ('槐树下' if b == 'sand_huaishu' else f'陶瓦镇/{b}') / f'{n}.png'
    return q if q.exists() and pic(q) is not None and (not a.exists() or q.stat().st_mtime > a.stat().st_mtime) and (pic(a) is None or pic(a).size == pic(q).size) else a
def put(im, t, x, y):
    x, y = int(x), int(y)
    if t is None or x >= im.width or y >= im.height or x + t.width <= 0 or y + t.height <= 0: return
    im.alpha_composite(t.crop((max(0, -x), max(0, -y), t.width, t.height)), (max(0, x), max(0, y)))
def person(s):
    f = ST / 'art/patrol' / s['who'] / s['who']; k = json.loads(f.with_suffix('.json').read_text()); (fw, fh), (ax, ay), n = k['frame'], k['anchor'], k['cols']
    q = (k['anims'].get(s.get('act') or ('sleep' if s.get('kind') == 'rest' else 'idle')) or k['anims']['idle'])['frames'][0]; c = pic(f.with_suffix('.png')).crop((q % n * fw, q // n * fh, q % n * fw + fw, q // n * fh + fh))
    if s.get('facing', 1) < 0: c, ax = c.transpose(Image.FLIP_LEFT_RIGHT), fw - 1 - ax
    b = B[s['area']]; return c, b['x'] + s['at'] - ax, b['y'] + round(floor(b['x'] + s['at'], b['y'] + s['y'])) - b['y'] + 1 - s.get('lift', 0) - ay
SEG = [(b['x'] + p[0], b['y'] + p[1], b['x'] + q[0], b['y'] + q[1], P.get('house', '')) for b in B.values() for P in b['w'].get('paths', []) if P['kind'] != 'ladder' for p, q in zip(P['points'], P['points'][1:]) if p[0] != q[0]]
def floors(x, house=''): return sorted({round(y0 + (y1 - y0) * (x - x0) / (x1 - x0), 1) for x0, y0, x1, y1, h in SEG if min(x0, x1) <= x <= max(x0, x1) and h == house})
def floor(x, y): return min([y0 + (y1 - y0) * (x - x0) / (x1 - x0) for x0, y0, x1, y1, h in SEG if min(x0, x1) <= x <= max(x0, x1)] or [y], key=lambda v: abs(v - y))
def oldprops(): return [dict(p, bx=b['x'], by=b['y'], block=b['id'], f=AR / b['id'] / 'props' / (p.get('file', p['id']))) for b in B.values() for p in b['w'].get('props', [])]
def octo(k=0):
    o = json.loads((ST / 'art/octo/octo.json').read_text()); fw, fh = o['frame']; t = pic(ST / 'art/octo/octo.png'); n = t.width // fw; return t.crop((k % n * fw, k // n * fh, k % n * fw + fw, k // n * fh + fh)), o['anchor']
def newlist(): f = OUT / '清单.json'; return json.loads(f.read_text())['件'] if f.exists() else []
BGD = ROOT / '云/art/sand_town/背景'; TN = ROOT / '云/art/sand_town/标杆_镇里'; BP = ROOT / '云/art/sand_town/标杆_碎瓦坡/_层'
SP = {'后二': .60, '后一': .82, '脚边': 1, '最前': 1.35, '最前_上街': 1.35, '最前_树下': 1.35}
PLACE = ('坡顶', '车马店', '通铺', '粮仓', '鸽子房', '竹架', '缸婆', '面铺', '拉坯铺', '龙窑', '晒场')
def at(p): p = Path(p); return json.loads(p.with_suffix('.json').read_text()) if p.exists() else None
def backdrop(im, cx, cy):                                # sand-far 的新背景，公式照 背景/接入说明.md；牛车也放上
    road = json.loads((BGD / '路.json').read_text()); carts = json.loads((BGD / '件.json').read_text())['件']
    for L in json.loads((BGD / '层.json').read_text())['层']:
        t = pic(BGD / f"{L['名']}.png"); ox, oy = round((cx + 2060) * L['速'][0]), round((cy - 199) * L['速'][1])
        for k in range(-1, 6) if L.get('左右循环') else (0,): put(im, t, L['x'] - ox + k * t.width, L['y'] - oy)
        for q in carts:
            if q['层'] != L['名']: continue
            f = q['例x'] // 3 % q['帧数']; m = pic(BGD / f"{q['名']}.png").crop((f * q['帧宽'], 0, (f + 1) * q['帧宽'], q['帧高'])); m = m.transpose(Image.FLIP_LEFT_RIGHT) if q['翻'] else m
            put(im, m, q['例x'] - ox, min(road['西' if q['例x'] < 1200 else '东'], key=lambda p: abs(p[0] - q['例x'] - 26))[1] + 1 - q['帧高'] - oy)
def slow(im, d, n, cx, cy): (q := at(d / f'{n}.png')) and put(im, pic(d / f'{n}.png'), round(q[0] - 2590 - (cx - 2590) * SP[n]), q[1] - cy)
def shot(px, py=None, new=None, old=True, folk=True, me=True, cam=None, indoor=False, front=True, drop=(), town=True):
    """px, py = 章鱼脚底；indoor=True 屋里（前墙去掉）；drop = 拿掉哪些旧东西；town = 叠上 sand-buildings 的 标杆_镇里"""
    if py is None: py = floors(px)[-1]
    cx, cy = cam or (max(-2060, min(4140 - 480, round(px - FOOT[0]))), max(-270, min(780 - 270, round(py - FOOT[1])))); im = Image.new('RGBA', (480, 270), (60, 40, 40, 255))
    backdrop(im, cx, cy)
    if town: [slow(im, d, n, cx, cy) for n in ('后二', '后一') for d in (BP, TN / '_层')]
    def P(p, x, y): put(im, pic(p), round(x) - cx, round(y) - cy)
    def T(n): town and (q := at(TN / '_层' / f'{n}.png')) and P(TN / '_层' / f'{n}.png', *q)
    IT = json.loads((TN / '件.json').read_text()) if town else {}
    def bits(z): [P(TN / '件' / f'{n}.png', d['x'], d['y']) for n, d in IT.items() if d['层'] == z]
    for n in ('cliff', 'upper', 'lower', 'main'):
        for b in B.values(): P(newest(b['id'], n), b['x'], b['y'])
        if n == 'upper': T('崖影'); T('街后')
        if n == 'lower': T('树影'); [T(f'{p}_后') for p in PLACE]; bits('屋后'); [T(q) for q in ('下街_沉', '叠顶', '叠顶_沉')]; back(im, new, cx, cy)
        if n == 'main': T('剖影')
    HS = [(b, h) for b in B.values() for h in b['w'].get('houses', [])]
    def houses(*parts): [P(AR / b['id'] / 'houses' / h['id'] / f'{p}.png', b['x'] + h['at'][0], b['y'] + h['at'][1]) for p in parts for b, h in HS]
    def props(ins):
        for p in oldprops() if old else ():
            if p['id'] in drop or bool(p.get('house')) != ins or (indoor and p.get('fades')): continue
            [P(Path(str(p['f']) + t), p['bx'] + p['at'][0], p['by'] + p['at'][1]) for t in ('_影.png', '.png')]
        for p in new or ():
            if p.get('层') or bool(p.get('house')) != ins or (indoor and p.get('fades')): continue
            b = B[p['块']]; [P(OUT / f"{p['名']}{t}", b['x'] + p['at'][0], b['y'] + p['at'][1]) for t in ('_影.png', '.png')]
    def people(ins):
        for s in PL['residents'] + PL['patrols'] if folk else ():
            if s['area'] in B and 'noon' in s.get('when', ['noon']) and bool(s.get('house')) == ins and not (indoor and s.get('fades')): c, x, y = person(s); put(im, c, round(x) - cx, round(y) - cy)
    houses('屋身', '室内', '漏光'); props(True); people(True)
    if not indoor: houses('前墙')
    props(False); bits('影下'); T('墙根')                # 小物件在墙根、影、沉、墙的下面：照 标杆_镇里/_层/说明.json
    if not indoor: T('屋影_面铺'); T('屋影_拉坯铺')
    [T(f'{p}_{q}') for p in PLACE for q in (('影', '沉', '墙') if not indoor else ())]; bits('人后'); people(False)
    if me: c, (ax, ay) = octo(0 if me is True else me); put(im, c, round(px) - cx - ax, round(py) - cy + 1 - ay)
    if not indoor: houses('前景')
    bits('人前')
    if front:
        if town: slow(im, BP, '脚边', cx, cy); [T(f'{p}_前') for p in PLACE]; slow(im, TN / '_层', '最前_上街', cx, cy) if cy <= 30 else slow(im, TN / '_层', '最前_树下', cx, cy) if 165 <= cy < 240 else None      # 再往下是地窖，那几口缸会悬在半空
        for b in B.values():
            for l in b['w']['layers']:
                if l['name'] == 'front' and py - b['y'] <= l.get('fade_below', 9e9): put(im, pic(AR / b['id'] / 'front.png'), -int((cx - b['x']) * 1.25 + .5), b['y'] - cy)
    return im
def back(im, new, cx, cy):                               # 「层」= 后：靠在崖上、房子后面的
    for p in new or ():
        if p.get('层') == '后': b = B[p['块']]; [put(im, pic(OUT / f"{p['名']}{t}"), b['x'] + p['at'][0] - cx, b['y'] + p['at'][1] - cy) for t in ('_影.png', '.png')]
def sheet(ims, name, k=2, cols=2):
    W, H = 480 * k + 8, 270 * k + 8; s = Image.new('RGB', (W * cols, H * -(-len(ims) // cols)), (20, 20, 20)); [s.paste(i.convert('RGB').resize((480 * k, 270 * k), 0), (W * (j % cols), H * (j // cols))) for j, i in enumerate(ims)]; s.save(name)
