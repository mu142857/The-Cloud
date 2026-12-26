"""平时动作第 3 轮的看图：python3 -B huang3.py 文件夹。左第 2 轮、右第 3 轮；街上那张上旧下新、真实大小"""
import sys, os, json; _Q = sys.argv[:]; sys.argv = ['x', 'no']
import huang as H, huang_gif as G, crowd_place as CP, numpy as np; from PIL import Image
Z = '../../art/characters/_新设计/正式/'; D = _Q[1]; M = H.E8.mir; os.makedirs(D, exist_ok=True); NM = dict(bei='02', wo='04', gui='06', hu='17', mo='03', guo='07', lin='18')
def sh(d, n):
    p = f'{Z}{d}/{H.W[n]}/{H.W[n]}'; j = json.load(open(p+'.json')); im = Image.open(p+'.png').convert('RGBA'); c = j['cols']; return j['anims'], [np.array(im.crop((k % c*80, k//c*68, k % c*80+80, k//c*68+68))) for k in range(j['count'])]
S = {n: (sh('平时动作2', n), sh('平时动作3', n)) for n in NM}
def seq(n, r):
    """讨价还价一遍 → 站 → 转过去 → 站 → 转回来"""
    A, C = S[n][r]; t = [C[i] for i in A['turn']['frames']]; h = [C[i] for i in A['haggle']['frames']]; T = len(t); return h+[C[0]]*4+t+[M(C[0])]*5+[M(q) for q in t]+[C[0]]*3
pic = lambda q, z: (lambda i: i.resize((i.width*z, i.height*z), 0))(Image.fromarray(q.copy()))
for n in NM:
    F = []
    for a, b in zip(seq(n, 0), seq(n, 1)):
        c = Image.new('RGB', (640, 272), '#b98f73')
        for x, q in ((0, a), (320, b)): p = pic(q, 4); c.paste(p, (x, 0), p)
        F.append(c)
    F[0].save(f'{D}/左第2轮右第3轮_{NM[n]}.gif', save_all=True, append_images=F[1:], duration=100, loop=0)
def board(L, z, f):
    o = Image.new('RGB', (max(map(len, L))*66*z, len(L)*66*z), '#b98f73')
    for r, R in enumerate(L):
        for k, q in enumerate(R): p = pic(q[2:, 7:73], z); o.paste(p, (k*66*z, r*66*z), p)
    o.save(f); return o
L = []
for n in ('bei', 'wo', 'gui', 'hu', 'mo'):
    A, C = S[n][1]; t = A['turn']['frames']; L.append([C[i] for i in ([0]+t[:4] if n != 'wo' else [t[0], t[1], t[2], t[4], t[5]])])
o = board(L, 5, f'{D}/条子_五位正面_前后各两格.png'); o.resize((o.width//5, o.height//5), 0).convert('L').save(f'{D}/条子_五位正面_真实大小去色.png')
board([[S[n][1][1][i] for i in dict.fromkeys(S[n][1][0]['haggle']['frames'])] for n in ('guo', 'hu', 'lin')]+[[S['bei'][1][1][i] for i in dict.fromkeys(S['bei'][1][0]['haggle']['frames'])]], 4, f'{D}/条子_讨价还价_07_17_18_02.png')
bg = Image.fromarray(np.array(CP.shot([4120, 220], 'noon', lambda i, q: np.zeros((68, 80, 4), np.uint8))[1])[88:214, :480, :3]); F = []; P = {n: (seq(n, 0), seq(n, 1)) for n in NM}
for t in range(80):
    c = Image.new('RGB', (480, 254))
    for r in (0, 1):
        im = bg.copy()
        for k, n in enumerate(('hu', 'gui', 'bei', 'lin', 'wo', 'guo', 'mo')): q = P[n][r]; p = pic(q[(t+k*7) % len(q)], 1); im.paste(p, (k*66-6, 33), p)
        c.paste(im, (0, r*128))
    F.append(c)
F[0].convert('L').convert('RGB').save(f'{D}/街上_上旧下新_真实大小去色.gif', save_all=True, append_images=[q.convert('L').convert('RGB') for q in F[1:]], duration=100, loop=0); F = [q.resize((960, 508), 0) for q in F]; F[0].save(f'{D}/街上_上旧下新_2倍.gif', save_all=True, append_images=F[1:], duration=100, loop=0)
o = Image.new('RGB', (1920, 1016)); [o.paste(F[i], (k % 2*960, k//2*508)) for k, i in enumerate((8, 17, 24, 27))]; o.save(os.environ['TMPDIR']+'/st.png')
