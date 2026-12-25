"""动起来看（12-25）：所有会走、会干活的居民，一位一行，只看动作。读的是装着的那份（cloud_steam/art/patrol），不改图。
  python3 -B dong.py 量                 每位走路：脚滑几像素、身子起伏几像素、上半身是不是整块平移
  python3 -B dong.py 条 图.png 倍 who:动作 …      一位一行，把这个动作里不一样的格子按先后摊开
  （任何一条后面加 --新：先读 _新设计/正式/动起来 里还没装的）
  python3 -B dong.py 动 图.gif 倍 who:动作 …      同一批，一位一行，走路的地面照游戏里的速度往后退"""
import sys, json, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
sys.dont_write_bytecode = True; R = Path(__file__).resolve().parents[3]; P = [R/'云/art/characters/_新设计/正式/动起来']*('--新' in sys.argv)+[R/'cloud_steam/art/patrol']; sys.argv = [q for q in sys.argv if q != '--新']; BG, F = (185, 143, 115), ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 15)
def load(w):
    for d in P:
        if (d/w/f'{w}.json').exists(): break
    j = json.load(open(d/w/f'{w}.json')); im = Image.open(d/w/f'{w}.png').convert('RGBA'); n = j['cols']; fw, fh = j.get('frame', [80, 68]); return j, [im.crop((k%n*fw, k//n*fh, k%n*fw+fw, k//n*fh+fh)) for k in range(j['count'])]
def name(w, j): return j.get('note', w)[:6].split('：')[-1 if j.get('note', '').startswith('路人') else 0]
def uniq(f):
    o = []
    for k in f:
        if not o or o[-1] != k: o.append(k)
    return o
def speed(j, a): return 50. if a == 'push' else -50. if a == 'pull' else float(j.get(a, j.get('walk', 16) if a in ('walk', 'walk_bare') else 0) if not isinstance(j.get(a), (dict, list)) else 0)
def ys(j): return j['anchor'][1] if 'anchor' in j else 63
def slip(a, b, g):
    """两格贴地那几行：脚印往后挪了几像素（0 = 画里没挪）"""
    A, B = (np.array(q)[g-3:g+1, :, 3] > 0 for q in (a, b)); best = []
    for s in range(-7, 4):
        S = np.roll(B, -s, 1); best.append(((A & S)[-2:].sum()*2+(A & S).sum(), -abs(s), s))
    return max(best)[2]
def still(a, b, g):
    """上半身：挪到最合得上以后还剩几成不一样。0 = 一张纸片在平移"""
    A, B = (np.array(q).astype(int) for q in (a, b)); h = np.nonzero(A[..., 3].any(1))[0]; t = h[0]; c = int(t+(g-t)*.6); A = A[max(0, t-3):c]; r = []
    for dy in range(-3, 4):
        for dx in range(-3, 4): S = np.roll(B, (-dy, -dx), (0, 1))[max(0, t-3):c]; d = (np.abs(A-S).sum(-1) > 30); r.append((d.sum()/max(1, (A[..., 3] > 0).sum()), dx, dy))
    return min(r)
def ground(o, x0, y0, st, h, z):
    d = ImageDraw.Draw(o); d.rectangle([x0, y0, x0+80*z-1, y0+h], fill=(120, 78, 60))
    for i, x in enumerate(range(-20, 100, 20)): u = x-st % 20; d.rectangle([x0+max(0, int(round(u*z))), y0+z*(2+i % 2*2), x0+max(0, int(round((u+6)*z))), y0+z*(2+i % 2*2)+z-1], fill=(88, 54, 44))
def gif(out, z, L, act, n=96):
    """L = [(名字, json, 格子)]，act 一个动作名或一人一个"""
    A = [act]*len(L) if isinstance(act, str) else act; c = min(4, len(L)); row = -(-len(L)//c); O = []
    for t in range(n):
        o = Image.new('RGB', (c*80*z, row*76*z), BG); d = ImageDraw.Draw(o)
        for i, ((m, j, C), a) in enumerate(zip(L, A)):
            f = j['anims'][a]['frames']; x, y = i % c*80*z, i//c*76*z; g = ys(j); ground(o, x, y+(g+1)*z, t*speed(j, a)/10, 76*z-(g+1)*z-1, z); q = C[f[t % len(f)]]; q = q.crop((max(0, q.width-80)//2, 0, max(0, q.width-80)//2+80, q.height)); q = q.resize((80*z, q.height*z), 0); o.paste(q, (x, y), q); d.text((x+4, y+2), m, font=F, fill='#2a1a14')
        O.append(o)
    p = O[0].quantize(255, dither=0); O = [q.quantize(palette=p, dither=0) for q in O]; O[0].save(out, save_all=True, append_images=O[1:], duration=100, loop=0); print(out)
if __name__ == '__main__':
    k = sys.argv[1]
    if k == '量':
        Z = []
        for d in sorted(q for q in P[0].glob('sand_*') if q.is_dir()):
            j, C = load(d.name); g = ys(j)
            for a in ('walk', 'walk_bare', 'run', 'push', 'pull'):
                if a not in j['anims']: continue
                f = j['anims'][a]['frames']; v = speed(j, a)/10; q = list(zip(f, f[1:]+f[:1])); s = [slip(C[x], C[y], g)+v for x, y in q]; tops = [np.nonzero(np.array(C[x])[..., 3].any(1))[0][0] for x in f]; st = [still(C[x], C[y], g)[0] for x, y in q]
                Z.append((float(np.mean(np.abs(s))), d.name, name(d.name, j), a, v, [round(x, 1) for x in s], tops, float(np.mean(st))))
        for m, w, n, a, v, s, t, st in sorted(Z, reverse=True): print(f'{n:<6}{w[5:]:<14}{a:<9} 每格走 {v:.1f}  滑 {m:.2f} {s}  头顶 {max(t)-min(t)} {[int(x) for x in t]}  上半身在变 {st:.2f}')
    else:
        out, z, W = sys.argv[2], int(sys.argv[3]), [q.split(':') for q in sys.argv[4:]]; L = [(w, a, *load(w)) for w, a in W]
        if k == '条':
            n = min(14, max(len(uniq(j['anims'][a]['frames'])) for w, a, j, C in L)); cw = max(64, max((C[0].width-16 if C[0].width > 80 else 64) for *_, C in L)); H = 64*z+6; o = Image.new('RGB', (n*cw*z, H*len(L)), BG); d = ImageDraw.Draw(o)
            for r, (w, a, j, C) in enumerate(L):
                f = uniq(j['anims'][a]['frames']); f = f if len(f) <= n else [f[i*len(f)//n] for i in range(n)]; g = ys(j)
                for i, q in enumerate(f): c = C[q].crop((8, g-62, 8+cw, g+2)).resize((cw*z, 64*z), 0); o.paste(c, (i*cw*z, r*H), c)
                d.text((4, r*H+2), f'{name(w, j)} {a}', font=F, fill='#2a1a14'); d.line([0, r*H+H-1, o.width, r*H+H-1], fill=(150, 108, 86))
            o.save(out); print(out, o.size)
        else: gif(out, z, [(name(w, j), j, C) for w, a, j, C in L], [a for w, a, j, C in L])
