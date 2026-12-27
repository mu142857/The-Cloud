#!/usr/bin/env python3
"""tools/touch_make.py：把画好的切件变成场景互动用的一张小图和一份摆放。换了图就重跑，再 --import。
读  ../art/sand_town/标杆_碎瓦坡/件.json 和 件/*.png（sand-land 出的），陶瓦镇/sand_yaopo/touch/ 里滚的 8 格、罐底、小虫、鸟，加上碎瓦坡上原来就有的两只罐子
写  art/touch/<地方>/图.png              所有会动的样子拼在一起
    art/touch/<地方>/props/<名字>.png    能变身的新罐子，单独一张，town.gd 按小物件加载
    data/maps/touch_<地方>.json          每样东西有哪几格、摆在哪，脚下每段土是什么颜色
画上的一个像素都不新造：斜着晃是一行一行整格错开，滚是正好转 90 度（有 <名字>_滚.png 就用画好的 8 格），碎片是从罐子自己身上切下来的。
加 --逆光 出新样子（main.newlook）用的那份：图读 ../art/sand_town/逆光/ 里同名的，写到 art/newlook/touch/ 和 touch_<地方>_new.json，两份都留着。
以后别的地方要做，照 suiwapo() 再写一个函数。
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT.parent / 'art/sand_town'
AREAS = ROOT / 'art/areas'
LIT = '--逆光' in sys.argv


def load(f):
    """读 云/art/sand_town 里的一张图。--逆光：有逆光版的读逆光版，没有的说一声"""
    if LIT:
        q = ART / '逆光' / f.relative_to(ART)
        if q.exists(): f = q
        else: print('没有逆光版，还用原来的：', f.relative_to(ART))
    return Image.open(f).convert('RGBA')


class Sheet:
    """往一张图上摆小格。同样的格只存一份"""
    W = 512

    def __init__(self): self.items, self.seen = [], {}

    def add(self, im, ax, ay):
        """ax, ay = 这一格的脚底中心在哪。四周空的裁掉。返回格子的编号，pack() 以后换成坐标"""
        box = im.getbbox()
        im = im.crop(box)
        k = (im.size, im.tobytes())
        if k not in self.seen:
            self.seen[k] = len(self.items)
            self.items.append(im)
        return [self.seen[k], ax - box[0], ay - box[1]]

    def pack(self):
        at, x, y, h = {}, 1, 1, 0
        for i in sorted(range(len(self.items)), key=lambda i: -self.items[i].height):
            im = self.items[i]
            if x + im.width + 1 > self.W: x, y, h = 1, y + h + 1, 0
            at[i] = (x, y); x += im.width + 1; h = max(h, im.height)
        out = Image.new('RGBA', (self.W, y + h + 1))
        for i, p in at.items(): out.paste(self.items[i], p)
        self.at = at
        return out

    def cell(self, c):
        i, ax, ay = c
        return [*self.at[i], *self.items[i].size, ax, ay]


def frames(im, w): return [im.crop((i * w, 0, (i + 1) * w, im.height)) for i in range(im.width // w)]


def lean(im, k):
    """往右斜 k 像素：底下不动，越往上错得越多"""
    a = np.array(im); h, w = a.shape[:2]; pad = abs(k) + 1
    out = np.zeros((h, w + pad * 2, 4), np.uint8)
    for y in range(h):
        d = round(k * (1 - y / max(h - 1, 1)))
        out[y, pad + d:pad + d + w] = a[y]
    return Image.fromarray(out), pad


def shatter(im, n, seed):
    """照着离哪个点最近切成 n 片，太小的并进旁边"""
    r = np.random.default_rng(seed); a = np.array(im); ys, xs = np.nonzero(a[..., 3])
    pts = np.stack([xs, ys], 1).astype(float); c = pts[r.choice(len(pts), 1)]
    while len(c) < n:                                   # 点离得开一点，大小才匀
        d = np.min(((pts[:, None] - c[None]) ** 2).sum(-1), 1); p = d * r.uniform(.3, 1, len(d)); c = np.vstack([c, pts[p.argmax()]])
    who = (((pts[:, None] - c[None]) * [1, 1.15]) ** 2).sum(-1).argmin(1)
    for i in range(n):
        if 0 < (who == i).sum() < 7: j = np.nonzero(who == i)[0]; rest = [k for k in range(n) if (who == k).sum() >= 7]; who[j] = rest[int(((c[rest] - c[i]) ** 2).sum(1).argmin())]
    out = []
    for i in range(n):
        m = who == i
        if not m.any(): continue
        b = np.zeros_like(a); b[ys[m], xs[m]] = a[ys[m], xs[m]]; out.append(Image.fromarray(b))
    return out


def turns(im):
    """正好转 90 度的四格，顺时针。脚底中心在最下一行的中间"""
    im = im.crop(im.getbbox())
    return [im if k == 0 else im.transpose([None, Image.ROTATE_270, Image.ROTATE_180, Image.ROTATE_90][k]) for k in range(4)]


class Place:
    def __init__(self, name, block, zero):
        self.name, self.block, self.zero = name, block, zero       # zero：切件坐标减去它 = 这一块自己的坐标
        self.dir = ROOT / ('art/newlook/touch' if LIT else 'art/touch') / name; (self.dir / 'props').mkdir(parents=True, exist_ok=True)
        self.sheet, self.pics, self.things = Sheet(), {}, []
        self.walk = json.loads((AREAS / block / 'walk.json').read_text())

    def ground(self, x):
        """街面在 x 处多高。取最上面那层走得通的路"""
        ys = []
        for p in self.walk['paths']:
            if p['kind'] in ('ladder', 'lift') or p.get('house'): continue
            for (x0, y0), (x1, y1) in zip(p['points'], p['points'][1:]):
                if min(x0, x1) <= x <= max(x0, x1) and x0 != x1: ys.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
        return min(ys) if ys else None

    def still(self, name, ims, ax, ay, **more):
        self.pics[name] = {'cells': [self.sheet.add(im, ax, ay) for im in ims], 'tight': ims[len(ims) // 2].getbbox()[2] - ims[len(ims) // 2].getbbox()[0], **more}

    def jar(self, name, im, most, n, roll=None, base=None):
        """罐子：晃的 2×most+1 格（正中间是直立），后面是滚的，再加 n 片碎片。base = 碎了以后还立在原地的罐底，碎片只从它上面那截切"""
        box = im.getbbox(); body = im.crop(box); ax = body.width // 2; ay = body.height; cells = []
        for k in range(-most, most + 1): f, pad = lean(body, k); cells.append(self.sheet.add(f, ax + pad, ay))
        strip = roll or turns(body); first = len(cells)
        for f in strip: f = f.crop(f.getbbox()); cells.append(self.sheet.add(f, f.width // 2, f.height))
        shards = []; top = body
        if base:
            f = base.crop(base.getbbox()); key = f'{name}_碎底'; self.pics[key] = {'cells': [self.sheet.add(f, f.width // 2, f.height)], 'tight': f.width}
            shards.append({'pic': key, 'x': 0, 'y': 0, 'base': True}); a = np.array(body); a[body.height - f.height * 2 // 3:] = 0; top = Image.fromarray(a)
        for i, s in enumerate(shatter(top, n, sum(map(ord, name)))):
            b = s.getbbox(); key = f'{name}_碎{i}'; q = turns(s)
            self.pics[key] = {'cells': [self.sheet.add(f, f.width // 2, f.height) for f in q], 'tight': b[2] - b[0]}
            shards.append({'pic': key, 'x': b[0] + (b[2] - b[0]) // 2 - ax, 'y': b[3] - ay})
        self.pics[name] = {'cells': cells, 'mid': most, 'roll': first, 'turns': len(strip), 'tight': body.width, 'high': body.height, 'stand': [box[0] and ax + box[0] or ax, ay + box[1]], 'shards': shards}

    def put(self, kind, pic, x, y, **more): self.things.append({'kind': kind, 'pic': pic, 'x': round(x), 'y': round(y), **more})

    def soil(self, x0, x1, layers):
        """每 40 像素取一次脚下 2～9 像素那几行的颜色：[x, 亮, 中, 暗]"""
        out = []
        for x in range(x0, x1 + 1, 40):
            g = self.ground(x)
            if g is None: continue
            got = []
            for im, (ox, oy) in layers:
                for dx in range(-14, 15, 2):
                    h = self.ground(x + dx)
                    if h is None: continue
                    for dy in range(2, 10):
                        q = (int(x + dx - ox), int(h + dy - oy))
                        if 0 <= q[0] < im.width and 0 <= q[1] < im.height and im.getpixel(q)[3] > 128: got.append(im.getpixel(q)[:3])
                if got: break
            if not got: continue
            got.sort(key=lambda c: c[0] * .3 + c[1] * .59 + c[2] * .11)
            out.append([x] + ['#%02x%02x%02x' % got[int(len(got) * k)] for k in (.93, .72, .45)])
        return out

    def save(self, soil):
        self.sheet.pack().save(self.dir / '图.png')
        for p in self.pics.values(): p['cells'] = [self.sheet.cell(c) for c in p['cells']]
        xs = [t['x'] for t in self.things]; ys = [t['y'] for t in self.things]
        rect = [min(xs) - 60, min(ys) - 80, max(xs) - min(xs) + 120, max(ys) - min(ys) + 160]
        j = {'_comment': 'tools/touch_make.py 生成，不要手改。写法看 scripts/touch.gd', 'id': self.name, 'block': self.block, 'pic': f'res://planets/{self.dir.relative_to(ROOT)}/图.png', 'props': f'res://planets/art/touch/{self.name}/', 'rect': rect, 'soil': soil}
        s = json.dumps(j, ensure_ascii=False, indent=1)[:-2]
        s += ',\n "pics": {\n' + ',\n'.join('  %s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in self.pics.items())
        s += '\n },\n "things": [\n' + ',\n'.join('  ' + json.dumps(t, ensure_ascii=False) for t in self.things) + '\n ]\n}\n'
        (ROOT / f'data/maps/touch_{self.name}{"_new" if LIT else ""}.json').write_text(s)
        print(f'{self.name}：{len(self.things)} 件，{len(self.pics)} 种样子，图 {Image.open(self.dir / "图.png").size}')


JARS = {'会晃的罐': '晃罐', '矮罐': '轻罐', '浇水的小碗': '小碗', '口朝下的罐': '轻罐', '坡顶的小罐': '轻罐', '小孩搭的房子': '摆设'}


def suiwapo():
    src = ART / '标杆_碎瓦坡'; new = ART / '陶瓦镇/sand_yaopo/touch'; p = Place('suiwapo', 'sand_yaopo', (1440, -270)); book = json.loads((src / '件.json').read_text())
    rules = json.loads((ROOT / 'data/touch.json').read_text()); rope = None
    for d in book['件']:
        n, kind = d['名'], d['种类']; im = load(src / '件' / f'{n}.png'); fs = frames(im, d['宽']); x, y = d['x'] - p.zero[0], d['y'] - p.zero[1]
        more = {'front': True} if d['层'] == '前' else {}
        ax, ay = round(d['转轴'][0]), round(d['转轴'][1])
        if kind in ('草', '枯枝'):
            if kind == '枯枝': fs = [fs[1], fs[0], fs[2]]                  # 画的次序是 不动、往左、往右
            p.still(n, fs, ax, ay, mid=1 if kind == '枯枝' else d['静止格'])
            p.put('高草' if n == '瓜苗' or d['高'] >= 14 and kind == '草' else kind, n, x + ax, y + ay, **more)
        elif kind == '松瓦':
            b = fs[0].getbbox(); ax = (b[0] + b[2]) // 2; g = p.ground(x + ax); p.still(n, fs, ax, ay); p.put(kind, n, x + ax, y + ay, foot=round(g), **more)
        elif kind == '绳':
            a = np.array(im); ys = [int(np.nonzero(a[:, i, 3])[0].mean()) for i in range(im.width)]; ink = ['#%02x%02x%02x' % tuple(a[ys[i], i][:3]) for i in range(im.width)]
            p.pics[n] = {'cells': [p.sheet.add(im, 0, 0)], 'tight': im.width}; rope = '绳'
            p.put('绳', n, x, y, key=rope, x1=x + im.width - 1, line=ys, ink=max(set(ink), key=ink.count), **more)
        elif kind in ('布', '串', '吊筐'):
            p.still(n, fs[:1], ax, max(ay, 0))
            if kind == '布': more['on'] = rope
            if d['层'] == '后一': more['deep'] = [1150, .88, 330, .7] if LIT else [book['视差']['镜头基准x'] - 1960 - p.zero[0], book['视差']['速度']['后一']]      # 新样子：tools/jing_make.py 的 NEAR、SPOT，减掉这一块的左上角 (1440, -270)
            p.put(kind, n, x + ax, y + max(ay, 0), **more)
        elif kind in ('罐', '小摆设'):
            k = JARS.get(n, '轻罐'); roll, base = (load(f) if (f := new / f'{n}_{w}.png').exists() else None for w in ('滚', '碎底'))
            p.jar(n, im, int(rules[k]['most']), 5 if im.width < 14 else 7, frames(roll, roll.width // 8) if roll else None, base)
            im.crop(im.getbbox()).save(p.dir / 'props' / f'{n}.png'); b = im.getbbox(); p.pics[n]['stand'] = [(b[2] - b[0]) // 2, b[3] - b[1]]
            mid = x + b[0] + (b[2] - b[0]) // 2; p.put(k, n, mid, y + b[3], prop=n, add=True, **more)
        else: print('没登记的种类，没接：', n, kind)
    # 碎瓦坡上本来就有的两只，还是 town 里原来那件
    for n, k in (('坡顶裂了的大罐', '重罐'), ('坡顶的歪罐', '重罐')):
        q = next(q for q in p.walk['props'] if q['id'] == n); im = Image.open((ROOT / 'art/newlook/areas' if LIT else AREAS) / p.block / 'props' / f'{n}.png').convert('RGBA'); b = im.getbbox()
        p.jar(n, im, int(rules[k]['most']), 9); p.pics[n]['stand'] = [b[0] + (b[2] - b[0]) // 2, b[3]]; p.put(k, n, q['at'][0] + b[0] + (b[2] - b[0]) // 2, q['at'][1] + b[3], prop=n)
    # 小虫和鸟：摆放.json 写了站在哪。小虫钻进最近的那片大松瓦底下
    tiles = [t['x'] for t in p.things if t['kind'] == '松瓦']; live = [q for q in json.loads((new / '摆放.json').read_text()) if q['kind'] == '小活物']
    for n, w, parts in (('小虫', 7, (('idle', '停'), ('run', '跑'))), ('鸟', 14, (('idle', '停'), ('peck', '啄'), ('fly', '飞')))):
        fs = {k: frames(load(new / f'{n}_{f}.png'), w) for k, f in parts}
        p.still(n, [f for k in fs for f in fs[k]], w // 2, fs['idle'][0].height, **{k: len(v) for k, v in fs.items()})
        for i, q in enumerate(q for q in live if q['pic'] == n):
            x = round(q['x']); more = {'hole': min(tiles, key=lambda t: abs(t - x))} if n == '小虫' else {}
            p.put(n, n, x, p.ground(x), key=f'{n}#{i}', **more, **({'front': True} if q['layer'] == 'front' else {}), **({'flip': True} if q['flip'] else {}))
    # 散在坡上的小碎瓦：坡面上疏密不匀，坡脚攒着几片
    r = np.random.default_rng(7); bits = frames(load(src / '件/碎片.png'), 9)
    for i, f in enumerate(bits): p.pics[f'碎瓦{i}'] = {'cells': [p.sheet.add(q, q.width // 2, q.height) for q in turns(f)], 'tight': f.getbbox()[2] - f.getbbox()[0]}
    x = 1172.; n = 0
    while x < 1640:
        i = int(r.integers(8)); p.put('碎瓦', f'碎瓦{i}', x, p.ground(round(x)), turn=int(r.integers(4)), key=f'碎瓦#{n}', **({'front': True} if n % 3 == 0 else {}))
        n += 1; x += r.choice([4, 6, 9, 17, 26, 38], p=[.14, .16, .22, .22, .16, .1]) + (0 if x < 1590 else 6)
    x0, y0 = json.loads((src / '_层/坡.json').read_text())
    p.save(p.soil(960, 1660, [(load(src / '_层/坡.png'), (x0 - p.zero[0], y0 - p.zero[1])), (Image.open((ROOT / 'art/newlook/areas' if LIT else AREAS) / p.block / 'main.png').convert('RGBA'), (0, 0))]))


if __name__ == '__main__': suiwapo()
