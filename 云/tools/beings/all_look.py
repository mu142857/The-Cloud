"""全体居民排一张总图：游戏里真在用的每一位，站着一格、动得最大的一格（读 cloud_steam/art/patrol，只读）。
  python3 -B all_look.py     写到 art/characters/_新设计/正式/全体再排一遍/"""
import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
G = '../../../cloud_steam/'; O = '../../art/characters/_新设计/正式/全体再排一遍/'
F = [ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', n) for n in (18, 13)]
W = json.load(open(G+'data/world.json'))['planets']['sand']; WHO = {}
for x in W['residents']+W['patrols']: WHO.setdefault(x['who'], x['name'])
for i in range(1, 19): WHO.setdefault(f'sand_crowd_{i:02d}', f'路人 {i:02d}')
WHO.update(sand_gunshu='滚叔', sand_guanxie='罐蟹', sand_drummer='咚伯', sand_potseller='鼾叔', sand_clothseller='尺叔', sand_greens='脆哥', sand_crowd_08='顶姐', sand_healer='郎中')
WHO.update({f'sand_crowd_{i}': f'茶客 {i}' for i in (10, 12, 16)}); NAMES = sorted(WHO, key=lambda w: ('crowd' in w, w))
def cells(w):
    j = json.load(open(G+f'art/patrol/{w}/{w}.json')); a = np.array(Image.open(G+f'art/patrol/{w}/{w}.png').convert('RGBA')); fw, fh = j.get('fw', j.get('w', 80)), j.get('fh', j.get('h', 68))
    if 'cols' in j and a.shape[1] % j['cols'] == 0: fw = a.shape[1]//j['cols']
    n = j.get('count', a.shape[1]//fw*(a.shape[0]//fh)); k = a.shape[1]//fw; return j, [a[i//k*fh:i//k*fh+fh, i % k*fw:i % k*fw+fw] for i in range(n)]
def two(w):
    j, c = cells(w); an = j['anims']; f0 = (an.get('idle') or next(iter(an.values())))['frames'][0]; use = sorted({q for v in an.values() for q in v['frames'] if q < len(c)})
    d = {q: int((c[q] != c[f0]).any(-1).sum()) for q in use}; q = max(d, key=d.get); return c[f0], c[q], next(k for k, v in an.items() if q in v['frames']), len(use)
if __name__ == '__main__':
    T = {w: two(w) for w in NAMES}; print(len(NAMES)); per = 15
    for p in range(0, len(NAMES), per):
        o = Image.new('RGB', (5*380, 3*300), '#b98f73'); d = ImageDraw.Draw(o)
        for k, w in enumerate(NAMES[p:p+per]):
            x, y = k % 5*380, k//5*300
            for h, a in enumerate(T[w][:2]):
                m = a[..., 3] > 0; ys, xs = np.nonzero(m); im = Image.fromarray(a).crop((xs.min(), ys.min(), xs.max()+1, ys.max()+1)); z = 4 if im.width*8 <= 372 or im.width <= 46 else 4
                im = im.resize((im.width*z, im.height*z), 0); im.thumbnail((188, 262), 0); o.paste(im, (x+h*190+(188-im.width)//2, y+270-im.height), im)
            d.text((x+6, y+274), f'{p+k+1} {WHO[w]}  {w[5:]}  动：{T[w][2]}', font=F[0], fill='#2a1a14')
        o.save(O+f'总图_4倍_{p//per+1}.png')
    o = Image.new('RGB', (80*20, 84*2*3), '#b98f73'); d = ImageDraw.Draw(o)
    for k, w in enumerate(NAMES):
        a = Image.fromarray(T[w][0]); x, y = k % 20*80, k//20*84; o.paste(a, (x+(80-a.width)//2, y+68-a.height), a); d.text((x+30, y+69), str(k+1), font=F[1], fill='#2a1a14')
    g = o.crop((0, 0, 1600, 252)).convert('L').convert('RGB'); o.paste(g, (0, 252)); o.save(O+'原大和去色.png')
