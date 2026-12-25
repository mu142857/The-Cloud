"""左旧右新的动图：走过来、站住、把平时那段放一遍、再走。地在底下往后退，看得出脚滑不滑。  python3 -B huang_gif.py 出处文件夹 [谁…]"""
import sys; _Q = sys.argv[:]; sys.argv = ['x', 'no']
import huang as H, all_look as A, numpy as np, os; from PIL import Image, ImageDraw
STEP = dict(daz=2.6, tuo=1.8, mo=2., ding=1.6, mu=1.6, duo=2., dai=1.8, gai=2.2, shi=1.8, shu=2.6, niao=1.8, gen=2., lei=2., hu=1.4, guo=2.2)
OLD1 = '../../art/characters/_新设计/正式/平时动作/'
def olds(n):
    """旧的那一边：第 1 轮审过的有就用它，没有就是装着的"""
    w = H.W[n]; p = OLD1+w+'/'+w
    if not os.path.exists(p+'.json'): j, O = H.OLD(n); return j, [H.si.clean(q) for q in O]
    import json; j = json.load(open(p+'.json')); im = Image.open(p+'.png').convert('RGBA'); c = j['cols']; return j, [np.array(im.crop((k % c*80, k//c*68, k % c*80+80, k//c*68+68))) for k in range(j['count'])]
def reel(n):
    """[(旧的一格, 新的一格, 走了几像素)]：走两圈 → 站住 → 平时那段 → 讨价还价（改过的才放）→ 转身"""
    j, _, C = H.make(n); C = [q[1] for q in C]; j0, O = olds(n); A, A0 = j['anims'], j0['anims']; w = A['walk']['frames']; step = j.get('walk', 20)/10; o = []
    if n in H.R2+H.R1: o += [(O[f], C[f], step) for f in w*2]; t = A.get('settle', {}).get('frames', []); t0 = A0.get('settle', {}).get('frames', []); a, a0 = t+A['idle']['frames'], t0+A0['idle']['frames']; L = max(len(a), len(a0)); a = (a+A['idle']['frames'])[:L]; a0 = (a0+A0['idle']['frames'])[:L]; o += [(O[x], C[y], 0) for x, y in zip(a0, a)]
    if n in H.FR: o += [(O[x], C[y], 0) for x, y in list(zip(A0['haggle']['frames'], A['haggle']['frames']))*(1 if n in H.R1 else 2)]
    if '转1' in H.cells(n)[1]: M = H.E8.mir; o += [(q, C[y], 0) for q, y in zip([O[0]]*4+[M(O[0])]*7, [0]+A['turn']['frames']+[A['turn']['frames'][-1]]*5)]
    return o
def film(n, z=4, bw=0):
    st = 0; o = []
    for a, b, d in reel(n):
        st += d; c = Image.new('RGB', (150, 74), '#b98f73'); g = ImageDraw.Draw(c); g.rectangle([0, 64, 150, 74], fill='#784e3c')
        for x in range(-20, 170, 20): u = int(round(x-st % 20)); g.rectangle([u, 67+(x//20) % 2*3, u+5, 68+(x//20) % 2*3], fill='#623e32')
        for x, q in ((-4, a), (72, b)): q = Image.fromarray(np.asarray(q)); c.paste(q, (x, 0), q)
        o.append(c.convert('L').convert('RGB') if bw else c)
    return [q.resize((150*z, 74*z), 0) for q in o]
CAST = [[('shi', 20, 1), ('lei', 150, 1), ('niao', 290, 1), ('gen', 420, 1), ('bei', 92, 0), ('wo', 370, 0)], [('hu', 30, 1), ('guo', 170, 1), ('shu', 300, -1), ('ding', 440, -1), ('dai', 100, 0), ('ke', 236, 0)]]      # 1 往右走，-1 往左走，0 站着讨价还价
def street(which, T=72):
    """混在街上：上面旧的，下面新的，真实大小。底是现在镇上那张图，路人先不画"""
    import crowd_place as CP; blank = np.zeros((68, 80, 4), np.uint8); bg = np.array(CP.shot([4120, 220], 'noon', lambda i, q: blank)[1])[..., :3]; Y = 184; bg = Image.fromarray(bg).crop((0, Y-96, 480, Y+30)); F = []
    S = {n: (H.make(n), olds(n)) for n, _, _ in CAST[which]}
    for t in range(T):
        c = Image.new('RGB', (480, 126*2+2))
        for row in (0, 1):
            im = bg.copy()
            for n, x, d in sorted(CAST[which], key=lambda q: abs(q[2])):
                (j, _, C), (j0, O) = S[n]; A = (j if row else j0)['anims']; h = (sum(map(ord, n))*7) % 20
                if not d: f = A['haggle']['frames']; k = f[(t+h) % len(f)]
                else: f = A['walk']['frames']; k = f[(t+h) % len(f)]; x = (x+d*j.get('walk', 20)/10*t+40) % 560-40
                q = np.asarray(C[k][1] if row else O[k]); q = q if d >= 0 else H.E8.mir(q); p = Image.fromarray(q.copy()); im.paste(p, (int(round(x))-36, 96-63), p)
            c.paste(im, (0, row*128))
        F.append(c)
    return F
def save(o, f):
    p = Image.new('RGB', (o[0].width, o[0].height*6)); [p.paste(o[i*len(o)//6], (0, o[0].height*i)) for i in range(6)]; p = p.quantize(255, dither=0); o = [q.quantize(palette=p, dither=0) for q in o]; o[0].save(f, save_all=True, append_images=o[1:], duration=100, loop=0, disposal=1)
if __name__ == '__main__':
    d = _Q[1]; os.makedirs(d, exist_ok=True)
    if _Q[2:] == ['街']: 
        for i in (0, 1): F = street(i); save([q.resize((960, 508), 0) for q in F], f'{d}/街上{i+1}_上旧下新_2倍.gif'); save([q.convert('L').convert('RGB') for q in F], f'{d}/街上{i+1}_上旧下新_1倍去色.gif'); F[10].save(f'{d}/街上{i+1}_上旧下新_1倍.png')
    else:
        for n in _Q[2:] or H.W: save(film(n), f'{d}/左旧右新_{A.WHO[H.W[n]]}.gif'); print(n)
