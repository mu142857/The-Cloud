"""全员一排（12-25）：砂岩星球上出现的居民和路人，同一个比例。只读 cloud_steam/art/patrol 和 云/ 里等着装的新图。
  python3 -B quan.py 排 文件夹      原大、3 倍、去色各一张
  python3 -B quan.py 大 图.png 谁…  站着一格 + 动得最大的一格，7 倍，看脸和关节"""
import sys, json, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
import all_look as A
SKIP = lambda w: w.startswith('empire') or w.startswith('sand_niu') or w.endswith('_old')
NAMES = [w for w in A.NAMES if not SKIP(w)]; BG = '#b98f73'
A.WHO.update(sand_scribe='墨哥', sand_teller='且慢', sand_goose='鹅', sand_crowd_04='慢伯', sand_crowd_05='枯木', sand_crowd_06='席子')
def crop(a): ys, xs = np.nonzero(a[..., 3]); return Image.fromarray(a).crop((xs.min(), 0, xs.max()+1, 68))
NEW = Path('../../art/characters/_新设计/正式/重画')
def first(w):
    """站着那一格：等着装的新图有就用新图"""
    if not (NEW/w/f'{w}.png').exists(): return A.two(w)[0]
    j = json.load(open(NEW/w/f'{w}.json')); a = np.array(Image.open(NEW/w/f'{w}.png').convert('RGBA')); i = (j['anims'].get('idle') or next(iter(j['anims'].values())))['frames'][0]; c = j['cols']; return a[i//c*68:i//c*68+68, i % c*80:i % c*80+80]
if __name__ == '__main__':
    if sys.argv[1] == '排':
        D = Path(sys.argv[2]); D.mkdir(parents=True, exist_ok=True); T = [(w, crop(first(w))) for w in NAMES]; W = 640; x = y = 0; P = []
        for k, (w, c) in enumerate(T):
            if x+c.width+8 > W: x = 0; y += 82
            P.append((x+4, y, k, w, c)); x += c.width+8
        H = y+82; o = Image.new('RGB', (W, H), BG)
        for x, y, k, w, c in P: o.paste(c, (x, y+2), c)
        d1 = o.copy(); q = ImageDraw.Draw(d1); [q.text((x+c.width//2-6, y+70), str(k+1), font=A.F[1].font_variant(size=9), fill='#2a1a14') for x, y, k, w, c in P]; d1.save(D/'全员_1倍.png')
        for nm, i in (('全员_3倍', o), ('全员_去色_3倍', o.convert('L').convert('RGB'))):
            b = i.resize((W*3, H*3), 0); q = ImageDraw.Draw(b); [q.text((x*3, y*3+212), f'{k+1} {A.WHO[w]}', font=A.F[0].font_variant(size=20), fill='#1c100c') for x, y, k, w, c in P]; b.save(D/f'{nm}.png')
        m = Image.new('RGB', (W, H), '#e8e0d0'); [m.paste(Image.new('RGB', c.size, '#2a1a14'), (x, y+2), c) for x, y, k, w, c in P]; m.resize((W*2, H*2), 0).save(D/'全员_剪影_2倍.png'); print(len(P), {k+1: A.WHO[w] for x, y, k, w, c in P})
    if sys.argv[1] == '大':
        N = sys.argv[3:]; n = 3; o = Image.new('RGB', (n*2*80*4, -(-len(N)//n)*66*4), BG)
        for i, w in enumerate(N):
            for h, a in enumerate(A.two(w)[:2]): c = Image.fromarray(a[:, :80]).crop((0, 2, 80, 68)).resize((320, 264), 0); o.paste(c, ((i % n*2+h)*320, i//n*264), c)
        o.save(sys.argv[2])
